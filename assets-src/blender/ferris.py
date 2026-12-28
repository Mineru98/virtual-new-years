"""대관람차: 3D Builds 모델에 색과 표면을 입히고 전구를 늘어놓는다. 사용법: python3 ferris.py <built.json> <출력.glb>"""
import sys, os, random
sys.path.insert(0, os.path.dirname(__file__))
from propkit import *

random.seed(12)
HUB, PIN = 14.0, 11.2
def pivot(name, o, at, parent=None):
    """움직이는 부분은 빈 노드(이름, 회전축)와 그 아래 메시로 나눈다. 압축할 때 메시 노드의 위치가 바뀌어도 회전축은 그대로 남는다."""
    move(o, -at[0], at[2], -at[1]); root = dict(name=name, at=at)
    if parent: root['parent'] = parent
    return [root, dict(name=name + '-mesh', object=o, parent=name)]
def drop(o, test):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if test(f.calc_center_median(), f.normal)], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def tidy(o, angle=1.0):
    """한 평면에 있는 면을 합친다."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_limit(bm, angle_limit=np.radians(angle), verts=bm.verts, edges=bm.edges); bm.to_mesh(o.data); bm.free(); return o
def paint(o, pick):
    me = o.data
    for p in me.polygons:
        c = pick(p.center, p.normal)
        if c is None: continue
        c = c if isinstance(c, tuple) else (c,); me.attributes['rgb'].data[p.index].vector = srgb(c[0])
        if len(c) > 1: me.attributes['surf'].data[p.index].color = [c[1], c[2], c[3], LAYER[c[4]] / 255]
    return o
def copy(o, m=None):
    q = o.copy(); q.data = o.data.copy(); bpy.context.collection.objects.link(q)
    if m is not None:
        q.data.transform(m)
        if m.determinant() < 0: q.data.flip_normals()
    return q
def do(o, hex_, rough=0.45, metal=0.0, glow=0.0, layer='none', angle=30, tris=None):
    tidy(o)
    if tris: reduce(o, tris)
    return finish(o, hex_, rough, metal, glow, layer, angle)
count = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
FLIP = Matrix.Scale(-1, 4, (0, 1, 0))      # 앞뒤 대칭

reset()
parts = load_built(sys.argv[1]); g = lambda n: parts[n]
WHITE, CREAM, CORAL, APRICOT, GOLD = '#f3f0e8', '#ece5d6', '#e8764c', '#f0a566', '#e9b25a'

# ---- 받침대 ----
stand = [do(g(f'leg[{i}]'), WHITE, .42) for i in (0, 1)]
for i in range(4): stand.append(paint(do(drop(g(f'footing[{i}]'), lambda c, n: n.z < -.9), '#b6afa2', .88, layer='concrete'), lambda c, n: ('#8d9094', .45, .8, 0, 'none') if c.z > .305 else None))
stand.append(paint(do(drop(g('bearing'), lambda c, n: False), '#d9d4c8', .4, .1), lambda c, n: (GOLD, .35, .3, 0, 'none') if abs(c.y) > 2.29 else None))
deck = do(drop(g('deck'), lambda c, n: n.z < .5 and abs(c.y) < 1.6 and abs(c.x) < 3.85), '#a88a66', .8, layer='wood'); seen = {}
for p in deck.data.polygons:
    k = seen.setdefault(round(p.center.y / .1495), random.uniform(.84, 1.1)); d = deck.data.attributes['rgb'].data[p.index]; d.vector = [v * k for v in d.vector]
stand.append(deck)
stand.append(do(drop(g('deck_base'), lambda c, n: n.z < -.9), '#c9c3b7', .88, layer='concrete'))
stand.append(do(drop(g('fence'), lambda c, n: n.z < -.9 and c.z < 1.0), WHITE, .4))
print({o.name: count(o) for o in stand}); stand = join(stand, 'ferris-stand')

# ---- 바퀴 ----
wheel = []
rim = do(g('rim'), WHITE, .38, angle=20); spokes = do(g('spokes'), WHITE, .4, angle=20)
paint(rim, lambda c, n: APRICOT if (c.x ** 2 + (c.z - HUB) ** 2) ** .5 > 11.99 else None)
burst = paint(do(g('sunburst'), GOLD, .34, .35), lambda c, n: (CORAL, .36, .15, 0, 'none') if c.y < -1.2 else None)
lacing = do(g('lacing'), WHITE, .4, angle=20); mid = do(g('mid_ring'), WHITE, .4, angle=20); plates = do(g('gussets'), CORAL, .4, .1)
for o in (rim, lacing, spokes, mid, plates, burst): wheel += [o, copy(o, FLIP)]
wheel.append(do(g('axle_pins'), CREAM, .4, angle=30))
wheel.append(do(g('hub'), CREAM, .4, .1))
print({o.name: count(o) for o in wheel}); wheel = join(wheel, 'ferris-wheel')

# ---- 전구: 하나를 만들어 테와 살을 따라 늘어놓는다 ----
seed = drop(g('bulb'), lambda c, n: n.y > .9); move(seed, 0, 1.075, -(HUB + 11.85)); finish(seed, '#ffdf9c', .3, 0, 1.0, angle=80)
spots = [(11.85, 5 * k + 2.5, 1.078) for k in range(72)] + [(6.155, 10 * k + 5, 1.043) for k in range(36)]
spots += [(r, 30 * k, 1.058) for k in range(12) for r in (2.6, 3.7, 4.8, 5.9, 7.0, 8.1, 9.2, 10.3)]
bulbs = []
for r, a, y in spots:
    t = np.radians(a); q = copy(seed); move(q, r * np.sin(t), -y, HUB + r * np.cos(t)); bulbs.append(q); bulbs.append(copy(q, FLIP))
bpy.data.objects.remove(seed); lights = join(bulbs, 'ferris-lights')

# ---- 캐빈 ----
cab = [do(g('cab_floor'), CREAM, .5, tris=300), do(g('cab_wall'), CORAL, .34, tris=250, angle=40), do(g('cab_door'), '#f7e3c4', .4), do(g('cab_frame'), WHITE, .36), do(g('cab_roof'), APRICOT, .32, tris=560, angle=40), do(g('cab_bench'), '#7c4632', .7, layer='fabric', angle=40)]
z0 = HUB - PIN
paint(cab[2], lambda c, n: (GOLD, .4, .2, 0, 'none') if c.y < -.717 and c.z > z0 - 2.3 + .42 and c.x < .25 else (CORAL, .4, 0, 0, 'none') if c.y < -.717 and c.x < .25 else ('#8d8f92', .3, .9, 0, 'none') if c.x > .29 and c.y < -.715 else None)
paint(cab[4], lambda c, n: WHITE if c.z < z0 - .47 + .055 else None)
print({o.name: count(o) for o in cab}); cab = join(cab, 'ferris-gondola')

bake_ao([stand], .8, 48, hide=[wheel, lights, cab]); bake_ao([wheel], .5, 48, hide=[stand, lights, cab]); bake_ao([cab], .6, 64, hide=[stand, wheel, lights])
for o in (stand, wheel, cab):
    d = o.data.attributes['ao'].data; v = np.empty(len(d) * 4, np.float32); d.foreach_get('color', v); d.foreach_set('color', np.round(v * 24) / 24)
move(lights, 0, 0, -HUB)
write_glb(sys.argv[2], pivot('ferris-stand', stand, [0, 0, 0]) + pivot('ferris-wheel', wheel, [0, HUB, 0]) + [dict(name='ferris-lights', object=lights, parent='ferris-wheel')] + pivot('ferris-gondola', cab, [0, HUB - PIN, 0]))
