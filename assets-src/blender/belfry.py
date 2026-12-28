"""종각, 범종, 당목: 3D Builds 모델의 처마를 휘고 단청 색을 입힌다. 사용법: python3 belfry.py <built.json> <출력.glb>"""
import sys, os, random
sys.path.insert(0, os.path.dirname(__file__))
from propkit import *

random.seed(27)
RED, GREEN, LIGHT, BLUE, ORANGE, WHITE, YELLOW, SKIN = '#8c3324', '#2c7260', '#86b99c', '#2b5a86', '#cf5f2c', '#efe7d6', '#dfae4c', '#e2a578'

def pivot(name, o, at, parent):
    """움직이는 부분은 빈 노드(이름, 회전축)와 그 아래 메시로 나눈다. 압축할 때 메시 노드의 위치가 바뀌어도 회전축은 그대로 남는다."""
    move(o, -at[0], at[2], -at[1])
    return [dict(name=name, at=at, parent=parent), dict(name=name + '-mesh', object=o, parent=name)]
def drop(o, test):
    """보이지 않는 면을 지운다."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if test(f.calc_center_median(), f.normal)], context='FACES')
    bm.to_mesh(o.data); bm.free(); return o
def slice_(o, axis, values):
    bm = bmesh.new(); bm.from_mesh(o.data); n = Vector((0, 0, 0)); n['xyz'.index(axis)] = 1
    for v in values: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * v, plane_no=n, dist=1e-5)
    bm.to_mesh(o.data); bm.free(); return o
def tidy(o, angle=1.0):
    """한 평면에 있는 면을 합친다. 삼각형으로 나누기 전에 잘라야 면이 늘지 않는다."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_limit(bm, angle_limit=np.radians(angle), verts=bm.verts, edges=bm.edges); bm.to_mesh(o.data); bm.free(); return o
def paint(o, pick):
    """pick(면 가운데, 법선)이 색(과 표면)을 돌려주면 그 면만 다시 칠한다."""
    me = o.data
    for p in me.polygons:
        c = pick(p.center, p.normal)
        if c is None: continue
        c = c if isinstance(c, tuple) else (c,)
        me.attributes['rgb'].data[p.index].vector = srgb(c[0])
        if len(c) > 1: me.attributes['surf'].data[p.index].color = [c[1], c[2], c[3], LAYER[c[4]] / 255]
    return o
def vary(o, amount, by):
    """돌이나 기와마다 밝기를 조금씩 다르게 한다. by(면 가운데)가 같은 면은 같은 밝기이다."""
    me = o.data; seen = {}
    for p in me.polygons:
        k = seen.setdefault(by(p.center), 1 + random.uniform(-amount, amount)); d = me.attributes['rgb'].data[p.index]; d.vector = [min(1, v * k) for v in d.vector]
    return o
E_, HI = 4.45, 0.43
def lift(o):
    """앙곡과 안허리: 귀로 갈수록 처마를 들어 올리고 바깥으로 내민다."""
    for v in o.data.vertices:
        x, y = v.co.x, v.co.y; a, b = max(abs(x), abs(y)), min(abs(x), abs(y))
        w = max(0, min(1.05, (a - 2.4) / (E_ - 2.4))) ** 1.3; k = (b / E_) ** 3 * w
        v.co.z += HI * k; out = 0.2 * k; side = out * (b / a) ** 8 if a else 0
        if abs(x) >= abs(y): v.co.x += np.sign(x) * out; v.co.y += np.sign(y) * side
        else: v.co.y += np.sign(y) * out; v.co.x += np.sign(x) * side
    o.data.update(); return o

reset()
parts = load_built(sys.argv[1])
def group(n): return [o for k, o in parts.items() if k == n or k.startswith(n + '[')]
def do(o, tris, hex_, rough=0.6, metal=0.0, glow=0.0, layer='none', angle=38, planar=1.0):
    reduce(o, tris, planar); return finish(o, hex_, rough, metal, glow, layer, angle)
done = []
r = lambda c: (c.x ** 2 + c.y ** 2) ** .5

# ---- 돌 ----
o = parts['footing']; do(drop(o, lambda c, n: abs(n.z) > .9 and (c.z < 0 or c.z > .5)), 80, '#9d9486', .92, layer='concrete', planar=None); done.append(tidy(o))
for i, o in enumerate(group('blocks')): done.append(vary(do(drop(o, lambda c, n: c.x * n.x + c.y * n.y < -.5 * max(abs(c.x), abs(c.y))), 160, '#b3a999', .9, layer='concrete'), .13, lambda c: (round(c.x / .594) if i % 2 == 0 else round(c.y / .594))))
for i, o in enumerate(group('coping')): done.append(vary(do(drop(o, lambda c, n: n.z < -.9 and max(abs(c.x), abs(c.y)) < 3.9 or (abs(n.z) < .5 and max(abs(c.x), abs(c.y)) < 4.2)), 130, '#c6bdac', .88, layer='concrete'), .07, lambda c: (round(c.x / 1.454), round(c.y / 1.454))))
o = parts['floor']; drop(o, lambda c, n: n.z < -.9 or (c.z < .855 and max(abs(c.x), abs(c.y)) > .87)); do(drop(o, lambda c, n: abs(n.z) < .3 and r(c) > 1.02), 1200, '#b1a898', .9, layer='concrete', angle=25)
vary(o, .1, lambda c: ('ring',) if r(c) < .99 else (round(c.x / .932 - .5), round(c.y / .932 - .5)))
paint(o, lambda c, n: ('#5d564c', .95, 0, 0, 'concrete') if (r(c) < .81 and c.z < .8) or (r(c) > 1 and c.z < .89) else (('#c9c0af', .85, 0, 0, 'concrete') if .78 < r(c) < .99 else None)); done.append(o)
o = parts['stairs']; do(drop(o, lambda c, n: n.y > .9 or n.z < -.9 or abs(n.x) > .9), 60, '#bdb3a2', .9, layer='concrete'); done.append(o)
o = parts['cheeks']; do(drop(o, lambda c, n: n.y > .9 or n.z < -.9), 230, '#c8bfae', .86, layer='concrete', angle=30); done.append(o)
for o in group('base_stone'): done.append(do(drop(o, lambda c, n: n.z < -.9 or (abs(n.z) > .9 and c.z > 1.04)), 42, '#c4baa9', .86, layer='concrete', angle=35))

# ---- 기둥과 보 ----
for o in group('column'):
    drop(o, lambda c, n: abs(n.z) > .9); do(slice_(tidy(o), 'z', [3.24, 3.28]), 400, RED, .5, angle=40, planar=None)
    done.append(paint(o, lambda c, n: WHITE if 3.24 < c.z < 3.28 else GREEN if c.z > 3.28 else None))
COLX = [-2.95, -1.3, 1.3, 2.95]
def ends(u):   # 기둥에서 떨어진 거리에 따라 머리초 띠를 칠한다.
    d = min(abs(abs(u) - c) for c in (2.95, 1.3))
    return ORANGE if d < .27 else WHITE if d < .30 else BLUE if d < .40 else WHITE if d < .425 else None
cuts = sorted({round(s * c + t * d, 4) for c in (1.3, 2.95) for s in (-1, 1) for t in (-1, 1) for d in (.27, .30, .40, .425)})
def cut_loose(o, test, name):
    """조건에 맞는 면을 다른 오브젝트로 떼어 낸다."""
    q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q); q.name = name
    drop(o, lambda c, n: test(c, n)); drop(q, lambda c, n: not test(c, n)); return q
for i, o in enumerate(group('lintel')):
    k = i % 2; drop(o, lambda c, n: n.z > .9); leaf = cut_loose(o, lambda c, n: c.z < 3.449, f'leaf[{i}]')
    do(slice_(tidy(o), 'xy'[k], [v for v in cuts if abs(v) < 2.94]), 9999, GREEN, .55, planar=None); done.append(paint(o, lambda c, n: ends(c[k])))
    do(leaf, 170, LIGHT, .55); done.append(paint(leaf, lambda c, n: ORANGE if abs(n.z) > .3 or abs(n[k]) > .5 else None))
for i, o in enumerate(group('plate')):
    drop(o, lambda c, n: n.z > .9); slice_(tidy(o), 'z', [3.775, 3.875]); do(o, 80, ORANGE, .55, planar=None); done.append(paint(o, lambda c, n: WHITE if (c.z > 3.875 or c.z < 3.775) and abs(n.z) < .5 else None))
o = parts['bell_beam']; drop(o, lambda c, n: n.z > .9); do(slice_(tidy(o), 'x', [s * v for s in (-1, 1) for v in (.42, .47, .62, .67)]), 9999, RED, .55, angle=50, planar=None)
done.append(paint(o, lambda c, n: (WHITE if .42 < abs(c.x) < .47 or .62 < abs(c.x) < .67 else GREEN if .47 < abs(c.x) < .62 else None) if abs(c.y) < .16 else None))
o = parts['ceiling']; do(drop(o, lambda c, n: n.z > .5 or (c.z > 4.32 and abs(n.z) < .5)), 900, '#a4472d', .6); paint(o, lambda c, n: '#2f6f63' if n.z < -.9 and c.z > 4.3 else None); done.append(o)
o = parts['bosses']; do(drop(o, lambda c, n: n.z > -.5), 900, YELLOW, .6); paint(o, lambda c, n: '#d9694a' if c.z < 4.303 else '#ead9b0'); done.append(o)
o = parts['hanger']; done.append(do(o, 130, '#34332f', .5, .8))

# ---- 공포 ----
for n, o in enumerate(group('bracket') + group('bracket_corner')):
    # 윗면, 벽 쪽 면, 벽 속에 묻힌 면은 보이지 않는다. 바깥 방향은 부품을 놓은 순서에서 안다.
    side, slot = divmod(n, 8) if n < 32 else (n - 32, 8); t = np.radians(90 * side + [0, 0, 0, 0, 0, 0, 0, 90, 45][slot]); away = Vector((np.sin(t), -np.cos(t), 0))
    drop(o, lambda c, n_: n_.z > .9 or max(abs(c.x), abs(c.y)) < 2.93 or (n_.z < -.9 and c.z < 3.91) or n_.dot(away) < -.9)
    do(o, 196 if slot < 6 else 178 if slot < 8 else 110, GREEN, .55, planar=2.0, angle=30)
    def dye(c, n_):
        k = int((c.z - 4.01) / .18)
        out = max(abs(c.x), abs(c.y)) - 2.95
        if c.z < 4.012: return BLUE
        if c.dot(away) - (2.95 * (2 ** .5 if slot == 8 else 1)) > (.72 if slot < 8 else .98) and abs(n_.z) < .5: return WHITE
        if n_.z < -.35: return ORANGE
        if abs(n_.z) > .25 and out > .25: return WHITE
        zz = (c.z - 4.01) % .18
        if zz > .115: return YELLOW if n_.z > -.5 else ORANGE
        return [GREEN, '#3f8a72', GREEN][min(2, max(0, k))]
    done.append(paint(o, dye))
for o in group('frieze'): done.append(paint(do(drop(o, lambda c, n: n.z != 0 and abs(n.z) > .5), 20, '#d9c39a', .8, layer='plaster'), lambda c, n: '#8c3324' if n.dot(Vector((c.x, c.y, 0))) < 0 else None))
S_ = [s * v for s in (-1, 1) for v in (1.6, 2.6, 3.2, 3.7, 4.1, 4.35)]
def bend(o, i=0): return lift(slice_(o, 'xy'[i % 2], S_))
for i, o in enumerate(group('purlin')): do(drop(o, lambda c, n: n.z > .8 or (c.x * n.x + c.y * n.y) < 0), 30, ORANGE, .55, planar=None); done.append(bend(tidy(o), i))

# ---- 처마 ----
flat = lambda c, n: abs(n.z) < .55 and abs(n.x * c.x + n.y * c.y) / (r(c) or 1) > .6   # 서까래 끝 마구리
for o in group('rafters'):
    drop(o, lambda c, n: n.z > .45 or (flat(c, n) and n.x * c.x + n.y * c.y < 0)); do(tidy(o), 9999, '#357866', .55, planar=None, angle=70)
    done.append(lift(paint(o, lambda c, n: '#f0dfb4' if flat(c, n) else None)))
for o in group('fliers'):
    drop(o, lambda c, n: n.z > .75 or (flat(c, n) and n.x * c.x + n.y * c.y < 0)); do(o, 330, '#357866', .55, planar=None)
    done.append(lift(paint(o, lambda c, n: '#e8c878' if flat(c, n) else (ORANGE if n.z < -.75 else None))))
for n in ('soffit_in', 'soffit_out'):
    for i, o in enumerate(group(n)): do(drop(o, lambda c, n_: n_.z > -.3), 30, '#a2482f', .7, planar=None); done.append(bend(tidy(o), i))
for n in ('edge_in', 'edge_out'):
    for i, o in enumerate(group(n)): do(drop(o, lambda c, n_: abs(n_.z) > .8 or n_.x * c.x + n_.y * c.y < 0), 30, '#b94c2a', .6, planar=None); done.append(bend(tidy(o), i))
for o in group('hip_beam'): done.append(lift(paint(do(slice_(slice_(drop(o, lambda c, n: n.z > .8), 'x', [s * v for s in (-1, 1) for v in (3.4, 3.9)]), 'z', []), 90, '#2f6f5e', .55, planar=None), lambda c, n: ORANGE if n.z < -.5 else (WHITE if max(abs(c.x), abs(c.y)) > 4.25 else None))))

# ---- 기와 ----
TILE, VALLEY = '#54585c', '#3d4145'
rows = E_ * 2 / 30
for n in ('tiles_front', 'tiles_side'):
    for i, o in enumerate(group(n)):
        drop(o, lambda c, n_: n_.z < .12); do(o, 9000, TILE, .6, layer='concrete', planar=None, angle=52)
        k = 1 if n == 'tiles_side' else 0
        vary(o, .12, lambda c: int((c[k] + 20) / rows))
        # 골(암키와)은 더 어둡게
        def low(c, n_):
            f = ((c[k] + E_) / rows) % 1; return (VALLEY, .72, 0, 0, 'concrete') if min(f, 1 - f) < .24 else None
        paint(o, low); done.append(lift(o))
for i, o in enumerate(group('makse')):
    a = np.radians(90 * i); away = Vector((np.sin(a), -np.cos(a), 0))
    drop(o, lambda c, n: n.dot(away) < -.3 or n.z > .5 or (abs(n.z) < .3 and abs(n.dot(away)) < .3 and abs(n.x * away.y + n.y * away.x) > .9 and ((c.x * away.y + c.y * away.x) / rows) % 1 < .3) or (abs(n.z) < .3 and abs(n.dot(away)) < .3 and ((c.x * away.y + c.y * away.x) / rows) % 1 > .7)); do(o, 9999, '#6a6e71', .6, layer='concrete', planar=1.0, angle=30)
    done.append(lift(paint(o, lambda c, n: ('#7c8083', .55, 0, 0, 'concrete') if n.dot(away) > .8 else None)))
def ridge(o, tris, up):
    do(drop(o, lambda c, n: n.z < -.6), tris, TILE, .62, layer='concrete', planar=2.0, angle=40)
    return o
o = ridge(parts['ridge_main'], 460, 1); done.append(o)
for o in group('ridge_down'): done.append(ridge(o, 190, 1))
for o in group('ridge_hip'): done.append(lift(ridge(o, 190, 1)))
for o in group('end_horn'): done.append(do(drop(o, lambda c, n: n.z < -.9), 150, '#4c5054', .6, layer='concrete', angle=40))
for o in group('end_tile'):
    do(drop(o, lambda c, n: n.z < -.9), 44, '#666a6d', .6, layer='concrete', planar=3.0); done.append(lift(o) if max(abs(v.co.y) for v in o.data.vertices) > 3 else o)
# 합각
for o in group('gable'): do(drop(o, lambda c, n: n.x * c.x < 0 or n.z < -.9), 170, '#93402b', .65, planar=1.0); done.append(paint(o, lambda c, n: '#7a2e20' if abs(c.x) > 2.41 else None))
for o in group('bargeboard'): do(drop(o, lambda c, n: n.z > .6), 80, GREEN, .55); done.append(paint(o, lambda c, n: ORANGE if n.z < -.4 else (YELLOW if abs(c.x) > 2.635 else None)))

import collections, re
count = collections.Counter()
for o in done: count[re.sub(r'\[.*', '', o.name)] += sum(len(p.vertices) - 2 for p in o.data.polygons)
print(dict(count))
body = join(done, 'belfry')
print('누각', sum(len(p.vertices) - 2 for p in body.data.polygons))

# ---- 종 ----
B = 12.0
bronze, bright = '#5c4d35', '#8c7449'
o = parts['bell']; do(o, 1500, bronze, .4, .9, planar=.5, angle=25)
paint(o, lambda c, n: ('#4a4632', .7, .6, 0, 'none') if ((c.x - B) * n.x + c.y * n.y) < 0 and n.z < .5 else None)
bell = [o, do(parts['petal_ring'], 560, bright, .36, .9), do(parts['loop'], 300, '#64543a', .42, .9, angle=50)]
for o in group('frame'): bell.append(do(o, 40, '#786441', .38, .9))
for o in group('knob'): bell.append(do(drop(o, lambda c, n: False), 34, bright, .32, .9, planar=None, angle=60))
for o in group('lotus'): bell.append(do(o, 280, bright, .33, .9, planar=1.0))
for o in group('sun'): bell.append(do(o, 999, '#806a44', .36, .9))
bell = join(bell, 'bell'); move(bell, -B, 0, 0)
# 푸른 녹은 어깨와 입술 쪽에 옅게 낀다.
striker = [paint(do(parts['log'], 120, '#97704c', .66, planar=None, angle=40), lambda c, n: ('#cfae84', .75, 0, 0, 'none') if abs(n.x) > .9 else None)]
ropes = do(parts['ropes'], 560, '#cdb687', .92, layer='fabric', planar=1.0, angle=40); striker = join(striker + [ropes], 'striker'); move(striker, -B - 4 + 2.1, 0, 0)

bake_ao([body], 0.8, 64, hide=[bell, striker]); bake_ao([bell, striker], 0.35, 64, hide=[body])
for o in (body, bell, striker):   # 가려짐을 24단계로 맞춰 파일을 줄인다.
    d = o.data.attributes['ao'].data; v = np.empty(len(d) * 4, np.float32); d.foreach_get('color', v); d.foreach_set('color', np.round(v * 24) / 24)
write_glb(sys.argv[2], [dict(name='belfry', object=body)] + pivot('bell', bell, [0, 3.54, 0], 'belfry') + pivot('striker', striker, [2.1, 3.74, 0], 'belfry'))
