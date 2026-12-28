"""천문대와 굴절 망원경: 3D Builds 모델에 색과 표면을 입힌다. 사용법: python3 observatory.py <built.json> <출력.glb>"""
import sys, os, random
sys.path.insert(0, os.path.dirname(__file__))
from propkit import *

random.seed(7)
def pivot(name, o, at, parent):
    """움직이는 부분은 빈 노드(이름, 회전축)와 그 아래 메시로 나눈다. 압축할 때 메시 노드의 위치가 바뀌어도 회전축은 그대로 남는다."""
    move(o, -at[0], at[2], -at[1]); return [dict(name=name, at=at, parent=parent), dict(name=name + '-mesh', object=o, parent=name)]
def drop(o, test):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if test(f.calc_center_median(), f.normal)], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def tidy(o, angle=.6):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_limit(bm, angle_limit=np.radians(angle), verts=bm.verts, edges=bm.edges); bm.to_mesh(o.data); bm.free(); return o
def paint(o, pick):
    me = o.data
    for p in me.polygons:
        c = pick(p.center, p.normal)
        if c is None: continue
        c = c if isinstance(c, tuple) else (c,); me.attributes['rgb'].data[p.index].vector = srgb(c[0])
        if len(c) > 1: me.attributes['surf'].data[p.index].color = [c[1], c[2], c[3], LAYER[c[4]] / 255]
    return o
def do(name, hex_, rough=0.45, metal=0.0, glow=0.0, layer='none', angle=30, cut=None):
    o = parts[name]
    if cut: drop(o, cut)
    return finish(tidy(o), hex_, rough, metal, glow, layer, angle)
count = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
reset(); parts = load_built(sys.argv[1])
WHITE, WARM, NAVY, BRASS = '#f4f1ea', '#d6cebf', '#2c4465', '#b8924c'
out = lambda c, n: n.x * c.x + n.y * c.y
h = [do('footing', '#b3ab9d', .88, layer='concrete', cut=lambda c, n: n.z < -.9), do('wall', WHITE, .74, layer='plaster', angle=20, cut=lambda c, n: abs(n.z) > .9 and (c.z < .5 or c.z > 2.8)),
     do('cap_band', WARM, .78, layer='concrete', angle=20, cut=lambda c, n: out(c, n) < -.3), do('rail', '#474d55', .45, .7, angle=20),
     do('door', WARM, .7), do('door_leaf', NAVY, .42), do('port_glass', '#ffd596', .15, 0, .5, cut=lambda c, n: abs(n.y) < .5),
     do('dome', '#f7f4ee', .36, .12, angle=24), do('slit_frame', '#cfcac0', .42, .25, angle=20), do('shutters', '#ece8df', .38, .15, angle=20), do('slit_gate', '#ece8df', .38, .15, angle=20),
     do('big_tube', '#e4e9ec', .35, .1, angle=25), do('big_mount', '#3d536f', .45, .3, angle=25),
     do('deck', '#a78a67', .8, layer='wood', cut=lambda c, n: n.z < .5 and abs(c.x) < 2.55 and c.y > -6.04), do('deck_frame', '#80694f', .82, layer='wood', cut=lambda c, n: n.z < -.9), do('fence', WHITE, .4, cut=lambda c, n: n.z < -.9 and c.z < .5), do('porch_light', '#ffe0a4', .3, 0, .9)]
paint(h[7], lambda c, n: ('#d9d7d2', .7, 0, 0, 'none') if out(c, n) + n.z * (c.z - 3) < 0 else None)      # 돔 안쪽
paint(h[1], lambda c, n: '#c4bfb4' if out(c, n) < -.5 else None)
paint(h[16], lambda c, n: ('#474d55', .45, .5, 0, 'none') if c.z > 2.868 else None)
paint(h[5], lambda c, n: (BRASS, .3, .9, 0, 'none') if (abs(c.x - .43) < .03 and c.y < -3.275) or (c.y < -3.272 and c.z > 1.6 and n.y < -.5) else None)
paint(h[12], lambda c, n: ('#6f86ad', .08, .4, 0, 'none') if (Vector((0, -.669, .743)).dot(n) > .97 and c.y < -1.4 and c.z > 4.5 and abs(c.x) < .2) else None)
seen = {}; d = h[13].data
for p in d.polygons:
    k = seen.setdefault(round(p.center.y / .15), random.uniform(.84, 1.1)); q = d.attributes['rgb'].data[p.index]; q.vector = [v * k for v in q.vector]
for n_ in [f'dome_ribs[{i}]' for i in range(9)] + ['short_ribs[0]', 'short_ribs[1]']: h.append(do(n_, '#d5d1c8', .42, .2, angle=30, cut=lambda c, n: out(c, n) + n.z * (c.z - 3) < -.5))
for i in range(4): h += [do(f'windows[{i}]', WARM, .75, layer='concrete'), do(f'panes[{i}]', '#ffcf8f', .15, 0, .5)]
print({o.name: count(o) for o in h}); house = join(h, 'observatory')
b = [do('tri_legs', '#96683e', .5, angle=30), do('tri_metal', BRASS, .3, .9, angle=40)]
paint(b[1], lambda c, n: ('#2d2f33', .6, 0, 0, 'none') if c.z < .05 else None)
print({o.name: count(o) for o in b}); base = join(b, 'telescope-base')
t = [do('tube', '#f5f1e6', .3, .05), do('tube_brass', '#c39a50', .24, .95, angle=40), do('dew_cap', NAVY, .35, .2), do('lens', '#7d95c4', .06, .5), do('eyepiece', '#25272b', .4, .2), do('finder', '#f5f1e6', .32, .05)]
paint(t[5], lambda c, n: ('#2a2c30', .3, .2, 0, 'none') if abs(n.y) > .9 else None)
print({o.name: count(o) for o in t}); tube = join(t, 'telescope-tube')
for o in (base, tube): move(o, -9, 0, 0)
far = [base, tube]
bake_ao([house], .9, 64, hide=far); bake_ao(far, .25, 64, hide=[house])
for o in (house, base, tube):
    d = o.data.attributes['ao'].data; v = np.empty(len(d) * 4, np.float32); d.foreach_get('color', v); d.foreach_set('color', np.round(v * 24) / 24)
write_glb(sys.argv[2], [dict(name='observatory'), dict(name='observatory-mesh', object=house, parent='observatory'), dict(name='telescope-base', object=base)] + pivot('telescope-tube', tube, [0, 1.4, 0], 'telescope-base'))
