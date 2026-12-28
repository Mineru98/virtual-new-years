"""나라 (1) 모델들의 변환 도구: villagekit 위에 안 보이는 면 지우기, 자주 쓰는 겉모습, 노드 묶어 내보내기를 더한다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from villagekit import *
from mathutils.bvhtree import BVHTree

import villagekit
def reduce_clean(o, count, gap=0.006):
    """삼각형 수를 줄인다. 이어 붙인 면(loft)은 틈새의 가는 삼각형 때문에 잘 줄지 않으므로 가까운 점을 먼저 합친다."""
    size = max(o.dimensions) if max(o.dimensions) > 0 else 1.0; weld(o, min(gap, size * 0.004)); tidy(o, 0.6)
    for _ in range(4):
        have = tris(o)
        if have <= count * 1.05: break
        mod = o.modifiers.new('d', 'DECIMATE'); mod.ratio = count / have; apply(o)
villagekit.reduce = reduce_clean

_dress = villagekit.dress_part
def dress_thin(o, look, rng):
    """얇은 판(잎, 꽃잎)은 옆 테두리를 지우고 앞뒤 면만 남긴다."""
    _dress(o, look, rng); thin = getattr(look, 'thin', 0)
    if thin:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bad = [f for f in bm.faces if 2 * f.calc_area() / max(e.calc_length() for e in f.edges) < thin]
        bmesh.ops.delete(bm, geom=bad, context='FACES'); bm.to_mesh(o.data); bm.free()
    return o
villagekit.dress_part = dress_thin
def thin(look, t=0.007): look.thin = t; return look

wood = lambda hex_, **k: Look(hex_, k.pop('rough', 0.62), layer=k.pop('layer', 'plaster'), **k)
plank = lambda hex_, **k: Look(hex_, k.pop('rough', 0.6), layer='wood', **k)
paint = lambda hex_, **k: Look(hex_, k.pop('rough', 0.5), layer=k.pop('layer', 'plaster'), **k)
plaster = lambda hex_, **k: Look(hex_, k.pop('rough', 0.92), layer='plaster', **k)
stone = lambda hex_, **k: Look(hex_, k.pop('rough', 0.88), layer=k.pop('layer', 'concrete'), **k)
iron = lambda hex_='#34383b', **k: Look(hex_, k.pop('rough', 0.45), k.pop('metal', 0.75), layer='metal', **k)
gold = lambda hex_='#d9a441', **k: Look(hex_, k.pop('rough', 0.32), k.pop('metal', 0.9), **k)
cloth = lambda hex_, **k: Look(hex_, k.pop('rough', 0.88), layer='fabric', angle=k.pop('angle', 60), **k)
light = lambda hex_='#ffd890', glow=1.0, **k: Look(hex_, k.pop('rough', 0.4), 0, glow, angle=k.pop('angle', 60), **k)
snow = lambda hex_='#eef3f8', **k: Look(hex_, k.pop('rough', 0.9), layer='snow', angle=k.pop('angle', 70), **k)
leaf = lambda hex_, **k: thin(Look(hex_, k.pop('rough', 0.6), angle=k.pop('angle', 40), **k))
front = lambda c, n: n.y > -0.5   # 앞(-Y)만 남긴다
top = lambda c, n: n.z < 0.5      # 윗면만 남긴다

def cull(o, reach=0.8, ground=0.0, rays=44):
    """다른 부품 속이나 땅에 묻혀 보이지 않는 면을 지운다. 면마다 여러 자리에서 광선을 쏘아 reach만큼 트인 곳이 하나도 없으면 지운다."""
    me = o.data; tree = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons], epsilon=0.0)
    dirs = []
    for k in range(rays):
        r, t = math.sqrt((k + 0.5) / rays), k * 2.39996; dirs.append((r * math.cos(t), r * math.sin(t), math.sqrt(1 - r * r)))
    order = sorted(range(rays), key=lambda k: (k * 7) % rays); bad = []
    for p in me.polygons:
        z = p.normal; x = z.orthogonal().normalized(); y = z.cross(x); cs = [me.vertices[i].co for i in p.vertices]; seen = False
        spots = [p.center] + [c.lerp(p.center, 0.12) for c in cs] + [cs[i].lerp(cs[(i + 1) % len(cs)], 0.5).lerp(p.center, 0.1) for i in range(len(cs))]
        if len(cs) == 3:   # 긴 삼각형은 더 촘촘히 살핀다
            g = min(9, int(max((cs[i] - cs[i - 1]).length for i in range(3)) / (reach * 0.45)) + 1)
            if g > 2: spots += [(cs[0] * (i + 0.33) + cs[1] * (j + 0.33) + cs[2] * (g - i - j - 0.66)) / g for i in range(g) for j in range(g - i)]
        for s in spots:
            q = s + z * 0.002
            if ground is not None and q.z < ground: continue
            for k in order:
                a, b, c = dirs[k]; d = x * a + y * b + z * c
                if ground is not None and d.z < -1e-4 and (q.z - ground) / -d.z < reach: continue
                if tree.ray_cast(q, d, reach)[3] is None: seen = True; break
            if seen: break
        if not seen: bad.append(p.index)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES'); bm.to_mesh(me); bm.free(); me.update()
    return len(bad)

def reweave(built):
    """nets.json에 적힌 휜 판을 그 점으로만 다시 짠 built 파일을 만든다. 윗면은 격자 그대로, 아랫면은 한 번에 잇는다."""
    folder = os.path.dirname(os.path.abspath(built)); path = os.path.join(folder, 'nets.json')
    if not os.path.exists(path): return built
    nets = json.load(open(path)); data = json.load(open(built)); enc = lambda a, t: base64.b64encode(np.array(a, t).tobytes()).decode()
    for body in data['bodies']:
        part = body['file'].split('/')[-1].replace('.part', '')
        if part not in nets: continue
        flip = next((m for m in ('yz', 'xz') if body['id'].split('[')[0].endswith('_' + m)), None); key = part + '~net' + (flip or '')
        def place(V): V = np.array(V, float) * 1000; V[:, 0] *= -1 if flip == 'yz' else 1; V[:, 1] *= -1 if flip == 'xz' else 1; return V
        if 'sections' in nets[part]:
            from mathutils.geometry import tessellate_polygon
            S = nets[part]['sections']; m = len(S[0]); V = [q for r in S for q in r]; F = []
            for i in range(len(S) - 1):
                for j in range(m): a, b, c, d = i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j; F += [[a, b, c], [a, c, d]]
            for i in (0, len(S) - 1): F += [[i * m + k for k in t] for t in tessellate_polygon([[Vector(q) for q in S[i]]])]
            body['shape'] = key; data['shapes'][key] = dict(positions=enc(place(V), '<f4'), indices=enc(F, '<u4')); continue
        rows, h = nets[part]['rows'], nets[part]['thick']; m = len(rows[0]); V = [q for r in rows for q in r]; F = []
        def quad(a, b, c, d): F.extend([[a, b, c], [a, c, d]])
        for i in range(len(rows) - 1):
            for j in range(m - 1): quad(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j)
        lo = len(V); V += [[x, y, z - h] for x, y, z in rows[0]]; sag = max([0] + [rows[0][j][2] + (rows[-1][j][2] - rows[0][j][2]) * i / (len(rows) - 1) - rows[i][j][2] for i in range(1, len(rows) - 1) for j in range(m)])
        hi = len(V); V += [[x, y, z - h - 2 * max(0, sag - h + 0.03)] for x, y, z in rows[-1]]
        for j in range(m - 1): quad(lo + j + 1, lo + j, hi + j, hi + j + 1); quad(lo + j, lo + j + 1, j + 1, j)
        last = (len(rows) - 1) * m
        for j in range(m - 1): quad(last + j, last + j + 1, hi + j + 1, hi + j)
        for s_, a in ((0, 0), (1, m - 1)):
            for i in range(len(rows) - 1):
                p, q = i * m + a, (i + 1) * m + a; w = lo + a
                if i == 0: F.append([w, p, q] if s_ else [w, q, p])
                else: F.append([w, p, q] if s_ else [w, q, p])
            F.append([lo + a, last + a, hi + a] if s_ else [lo + a, hi + a, last + a])
        body['shape'] = key; data['shapes'][key] = dict(positions=enc(place(V), '<f4'), indices=enc(F, '<u4'))
    out = os.path.join(folder, 'built-net.json'); json.dump(data, open(out, 'w')); return out

def finish_nodes(built, out, looks, nodes, seed=7):
    """nodes: 묶음 이름 -> dict(name, off, ao, reach, ground, budget, cull, edit). 하나씩 숨은 면을 지우고 가려짐을 구워 GLB로 쓴다."""
    G = assemble(reweave(built), looks, {k: v['off'] for k, v in nodes.items()}, seed=seed)
    for o in G.values(): o.hide_render = True
    for k, o in G.items():
        v = nodes[k]; o.hide_render = False; before = tris(o)
        if v.get('cull', True): cull(o, v.get('reach', 0.8), v.get('ground', 0.0))
        if 'edit' in v: v['edit'](o)
        bake([o], v.get('ao', 0.6), 48); o.hide_render = True
        print(f"  == {v['name']}: {before} -> {tris(o)} / {v.get('budget', '?')}")
    for k, o in G.items(): o.hide_render = False; o.name = nodes[k]['name']
    export(out, [dict(name=v['name'], object=G[k]) for k, v in nodes.items()])
