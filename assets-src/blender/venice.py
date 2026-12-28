"""베네치아. 사용법: python3 venice.py <built.json> <출력.glb>. 가면은 평평하게 만들어 여기에서 얼굴에 맞게 구부린다."""
from placekit import *
reset(); L = {}
white = '#e6decd'
def body(top, stain):
    """물에 닿는 곳은 이끼 낀 돌, 그 위는 회벽."""
    def f(c, n):
        if c.z < 0.5: return dict(hex_='#6f7262' if c.z < 0 else '#b9ae9a', layer='stone', rough=0.7)
    return f
L['pa_body'] = plaster('#bd7560', drop=nobottom, paint=body(0, 0)); L['pb_body'] = plaster('#dcae68', drop=nobottom, paint=body(0, 0))
for k in ('pa_trim', 'pb_trim'): L[k] = stone(white)
L['pa_dentil'] = stone(white, drop=drops(noback, lambda c, n: n.z > 0.9)); L['pa_loggia'] = stone('#ebe4d5', drop=noback); L['pa_loggia_g'] = lit(0.5); L['pa_capital'] = stone('#f0eadd', drop=noback); L['pa_bal'] = stone(white, drop=noback); L['pb_bal'] = stone(white, drop=noback)
for k in ('pa_roof', 'pb_roof'): L[k] = tile('#b8644b')
for k in ('pa_chimney', 'pb_chimney'): L[k] = plaster('#c08a6c', drop=lambda c, n: abs(n.z) > 0.9); L[k + '_top'] = plaster('#e0d0b8', drop=nobottom, angle=30)
L['brick_patch'] = tile('#a3614b', drop=front)
for k in ('bal', 'cb_bal'): L[k] = stone('#ebe4d5', angle=60, drop=lambda c, n: abs(n.z) > 0.9)
for k in ('pa_rail', 'pa_rail_side', 'pb_rail'): L[k] = stone(white)
windows(L, ('pa_tall', 'pa_small', 'pa_low', 'pa_gate', 'pb_win', 'pb_top', 'pb_door', 'pb_low'), stone('#e9e1d1', drop=noback), 0.42)
plains(L, ('pa_side', 'pa_side_low', 'pb_side', 'pb_side_low'), '#e6decd', 0.42)
L['pa_step'] = L['pb_step'] = rock('#cfc6b4', drop=drops(nobottom, noback), paint=lambda c, n: '#7d806f' if c.z < 0.0 and n.z < 0.5 else None)
L['wall_lamp'] = iron(); L['wall_lamp_g'] = lamp(); L['cb_lamp'] = iron(); L['cb_lamp_g'] = lamp()
L['shutter'] = wood('#3f6b57', drop=drops(noback, lambda c, n: c.y < -0.05 and (n.z > 0.5 or abs(n.x) > 0.5))); L['flower_box'] = plaster('#a05f43', drop=noback); L['flower_leaf'] = Look('#4d7b46', 0.9, layer='grass', angle=60, each=0.15, drop=nobottom); L['flower_red'] = Look('#d8485c', 0.8, each=0.12, angle=80, drop=nobottom)
L['altana'] = wood('#8d6a4b', vary=0.08, warm=0.03); L['spark'] = lamp(angle=80)
L['cb_step'] = stone('#cdc3b1', drop=drops(nobottom, lambda c, n: abs(n.y) > 0.5), paint=lambda c, n: dict(hex_='#ece5d6') if abs(n.x) > 0.9 and c.z > 0.01 and abs(c.x) < 4.51 else dict(hex_='#a98f7c', layer='stone') if n.z < 0.2 else None)
L['cb_side'] = tile('#b0654f', drop=nobottom, paint=lambda c, n: dict(hex_='#74735f', layer='stone') if c.z < -0.9 and abs(n.y) > 0.5 else None); L['cb_ring'] = stone(white); L['cb_rail'] = stone(white)
import math
TURN = math.radians(118)
def twist(o):
    """곧은 육각 기둥을 비튼다."""
    slices(o, 2, [-1.0 + 4.16 * k / 11 for k in range(1, 11)])
    for v in o.data.vertices: a = TURN * (v.co.z + 1); x, y = v.co.x, v.co.y; v.co.x = x * math.cos(a) - y * math.sin(a); v.co.y = x * math.sin(a) + y * math.cos(a)
def stripes(c, n):
    a = math.atan2(c.y, c.x) - TURN * (c.z + 1); return '#24518a' if int(math.floor(a / (math.pi / 3))) % 2 else None
L['pole'] = wood('#f4eee2', rough=0.45, paint=stripes, planar=0, angle=70, drop=nobottom); L['pole'].shape = twist
L['pole_cap'] = gold(angle=50)

def curl(radius, nose, cuts=True):
    """가면을 얼굴 둘레로 말고 콧등을 세운다."""
    def f(o):
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.dissolve_limit(bm, angle_limit=0.02, verts=bm.verts, edges=bm.edges)
        for x in (-0.20, -0.13, -0.03, 0.03, 0.13, 0.20) if cuts else ():
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x * radius / 0.33, 0, 0), plane_no=(1, 0, 0))
        for v in bm.verts:
            x, y, z = v.co; a = x / radius; r = radius - y + nose * math.exp(-(x / 0.035) ** 2) * max(0, 1 - max(0, z + 0.02) / 0.10) * (1 if z < 0.07 else 0)
            v.co = (r * math.sin(a), radius - r * math.cos(a), z)
        bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return f
face = Look('#f3ead9', 0.42, planar=0, angle=60); face.shape = curl(0.33, 0.045); L['mk_face'] = face
rim = gold(planar=0, angle=60, drop=noback); rim.shape = curl(0.33, 0.045, False); L['mk_rim'] = rim
L['mk_gem'] = Look('#b3283a', 0.12, 0.1, 0.15, drop=nobottom)
def quill(o):
    """깃털 가운데를 앞으로 살짝 휘게 한다."""
    for v in o.data.vertices: v.co.y += -0.35 * v.co.z ** 2 + 0.25 * abs(v.co.x)
for k, h in (('plume_a', '#1f6a80'), ('plume_b', '#c5404f')): L[k] = Look(h, 0.7, layer='fabric', each=0.16, warm=0.05, drop=lambda c, n: abs(n.y) < 0.35); L[k].shape = quill
for k, h in (('m1', '#f3ead9'), ('m2', '#2f6480'), ('m3', '#cda44c')): f = Look(h, 0.4, 0.5 if k == 'm3' else 0, planar=0, angle=60); f.shape = curl(0.20, 0.03); L[f'{k}_face'] = f
L['mt_table'] = wood('#8d6546', layer='wood', drop=nobottom); L['mt_cloth'] = cloth('#7d2538'); L['mt_hem'] = gold(); L['mt_stand'] = wood('#5f4532', angle=50); L['mt_pot'] = Look('#ece5d7', 0.35, angle=60, drop=nobottom); L['mt_jar'] = Look('#b98a5c', 0.5, angle=60, drop=nobottom); L['mt_brush'] = wood('#dcbd8f')
for k, h in (('blue', '#2c72a2'), ('red', '#c43c3c'), ('gold', '#dfb047')): L[f'mt_{k}'] = Look(h, 0.2, drop=topside)
ship(L, {'palazzo-a': 0.9, 'palazzo-b': 0.9, 'canal-bridge': 0.6, 'striped-pole': 0.3, 'mask': 0.08, 'mask-table': 0.3})
