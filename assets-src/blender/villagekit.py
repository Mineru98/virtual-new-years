"""마을과 소품 모델(hanok, market, table, spa, farm, abroad)이 함께 쓰는 변환 도구.

3D Builds의 몸체 이름은 '노드__부품[번호]'이다. 부품마다 한 번만 다듬고(reduce, 숨은 면 지우기, 색) 놓인 자리마다 복사해 노드 하나로 합친다.
"""
import json, base64, math, random
import propkit
from propkit import *

def tint(hex_, k):
    """색을 밝게(k>1) 하거나 어둡게(k<1) 한다."""
    c = [int(hex_[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{max(0, min(255, round(v * k))):02x}' for v in c)

class Look:
    """부품의 겉모습. drop(중심, 법선)이 참인 면은 지우고, paint(중심, 법선)이 돌려준 dict로 그 면만 다르게 칠한다."""
    def __init__(self, hex_, rough=0.7, metal=0.0, glow=0.0, layer='none', tris=None, planar=1.0, angle=40, drop=None, paint=None, vary=0.0, each=0.0, warm=0.0):
        self.__dict__.update(locals())

def island_ids(me):
    """이어진 조각마다 번호를 준다."""
    parent = list(range(len(me.vertices)))
    def root(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for e in me.edges:
        a, b = root(e.vertices[0]), root(e.vertices[1])
        if a != b: parent[a] = b
    return [root(p.vertices[0]) for p in me.polygons]

def tidy(o, degrees):
    """한 평면에 놓인 삼각형을 합친 뒤 다시 나눠 쓸데없는 삼각형을 없앤다."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=np.radians(degrees), verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.update()

def dress_part(o, look, rng):
    if look.tris: reduce(o, look.tris)
    elif look.planar: tidy(o, look.planar)
    me = o.data
    if look.drop:
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
        bad = [f for f in bm.faces if look.drop(f.calc_center_median(), f.normal)]
        bmesh.ops.delete(bm, geom=bad, context='FACES'); bm.to_mesh(me); bm.free()
    finish(o, look.hex_, look.rough, look.metal, look.glow, look.layer, look.angle)
    rgb, surf = me.attributes['rgb'].data, me.attributes['surf'].data
    if look.paint:
        for k, p in enumerate(me.polygons):
            c = look.paint(p.center, p.normal)
            if not c: continue
            if isinstance(c, str): c = dict(hex_=c)
            rgb[k].vector = srgb(c.get('hex_', look.hex_))
            surf[k].color = [c.get('rough', look.rough), c.get('metal', look.metal), c.get('glow', look.glow), LAYER[c.get('layer', look.layer)] / 255]
    if look.vary:
        ids = island_ids(me); shade = {}
        for k, i in enumerate(ids):
            if i not in shade: shade[i] = shade_of(rng, look.vary, look.warm)
            rgb[k].vector = [a * b for a, b in zip(rgb[k].vector, shade[i])]
    return o

def shade_of(rng, amount, warm=0.0):
    a = 1 + rng.uniform(-amount, amount); b = rng.uniform(-warm, warm); return (a * (1 + b), a, a * (1 - b))

def assemble(path, looks, offsets, scale=0.001, seed=7):
    """built.json을 읽어 노드 이름 -> 합친 오브젝트로 돌려준다."""
    rng = random.Random(seed)
    data = json.load(open(path)); ready = {}; groups = {}
    arr = lambda s, t: np.frombuffer(base64.b64decode(s), dtype=t)
    for problem in data.get('problems', []): print('  !', str(problem)[:200])
    for body in data['bodies']:
        name = body['id'].split('#')[-1]; node, rest = name.split('__', 1)
        part = body['file'].split('/')[-1].replace('.part', ''); key = (body['shape'], part)
        look = looks.get(f'{node}/{part}') or looks[part]
        key = key + (id(look),)
        if key not in ready:
            shape = data['shapes'][body['shape']]
            me = bpy.data.meshes.new(part)
            me.from_pydata((arr(shape['positions'], '<f4').reshape(-1, 3) * scale).tolist(), [], arr(shape['indices'], '<u4').reshape(-1, 3).tolist()); me.update()
            o = bpy.data.objects.new(part, me); bpy.context.collection.objects.link(o); weld(o)
            dress_part(o, look, rng); ready[key] = o
            print(f'  part {node}/{part}: {sum(len(p.vertices) - 2 for p in o.data.polygons)} tris')
        src = ready[key]
        m = np.array(body['matrix'], float).reshape(4, 4).T
        mat = Matrix(m.tolist()); mat.translation = mat.translation * scale - Vector(offsets[node])
        me = src.data.copy(); me.transform(mat)
        if mat.determinant() < 0: me.flip_normals()
        if look.each:
            s = shade_of(rng, look.each, look.warm)
            for d in me.attributes['rgb'].data: d.vector = [a * b for a, b in zip(d.vector, s)]
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
        groups.setdefault(node, []).append(o)
    for o in ready.values(): bpy.data.objects.remove(o)
    return {node: join(obs, node) for node, obs in groups.items()}

def bake(objects, distance=0.6, samples=64):
    """가려짐을 굽고, 다른 부품 속에 묻힌 꼭짓점 때문에 넓은 면이 통째로 어두워지는 것을 고친다.

    어둡게 나온 꼭짓점은 그 면의 안쪽으로 조금 들어간 자리 세 곳에서 광선을 쏘아 다시 잰다."""
    from mathutils.bvhtree import BVHTree
    bake_ao(objects, distance, samples)
    rng = random.Random(9); rays = []
    for k in range(36):
        r, t = math.sqrt((k + 0.5) / 36), k * 2.39996; rays.append((r * math.cos(t), r * math.sin(t), math.sqrt(1 - r * r)))
    for o in objects:
        me = o.data; tree = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons], epsilon=0.0); ao = me.attributes['ao'].data
        for p in me.polygons:
            for l in p.loop_indices:
                old = ao[l].color[0]
                if old > 0.5: continue
                z = p.normal; x = z.orthogonal().normalized(); y = z.cross(x); v = me.vertices[me.loops[l].vertex_index].co; seen = []
                for pull in (0.12, 0.3, 0.5):
                    q = v.lerp(p.center, pull) + z * 0.0015; free = 0
                    for a, b, c in rays:
                        hit = tree.ray_cast(q, x * a + y * b + z * c, distance)[3]; free += 1 if hit is None else hit / distance * 0.5
                    seen.append(free / len(rays))
                new = max(old, 0.6 * max(seen) + 0.4 * sum(seen) / 3); ao[l].color = (new, new, new, 1)

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

def calm(o, raw=propkit.arrays):
    """가려짐을 스물네 단계로 맞춰 파일을 작게 한다. 눈으로는 구별되지 않는다."""
    p, n, c, s, i = raw(o); c[:, 3] = np.round(c[:, 3] * 24) / 24
    return p, n, c, s, i

def export(path, nodes, extras=None):
    """GLB를 쓰고 미리 보기용 .blend도 남긴다."""
    propkit.arrays = calm
    write_glb(path, nodes, extras)
    for node in nodes:
        o = node.get('object')
        if o is not None:
            v = np.array([q.co for q in o.data.vertices]); lo, hi = v.min(0), v.max(0)
            print(f"  size {node['name']}: x {lo[0]:.2f}..{hi[0]:.2f}  y(up) {lo[2]:.2f}..{hi[2]:.2f}  z {-hi[1]:.2f}..{-lo[1]:.2f}  tris {tris(o)}")
    bpy.ops.wm.save_as_mainfile(filepath=path.replace('.glb', '.blend'))
