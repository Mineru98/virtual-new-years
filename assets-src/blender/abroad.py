"""세계의 새해 광장: 붉은 문, 운세 틀, 얼음 성, 얼음 의자, 벚나무 줄기, 왈츠 정자, 포도 탁자. 사용법: python3 abroad.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from villagekit import *

reset()
wood = lambda hex_, **k: Look(hex_, k.pop('rough', 0.6), layer=k.pop('layer', 'plaster'), **k)
buried = lambda c, n: n.z < -0.9 and c.z < 0
L = {}
L['gate_post'] = wood('#cf4a30', rough=0.42, angle=45, drop=buried); L['gate_lintel'] = wood('#cf4a30', rough=0.42); L['gate_cap'] = wood('#322d2d', rough=0.45); L['gate_foot'] = wood('#322d2d', rough=0.5, angle=45)
L['gate_stone'] = Look('#aca497', 0.9, layer='concrete', drop=buried, angle=30); L['gate_plaque'] = wood('#e0bf74', rough=0.35, drop=lambda c, n: n.y > 0.5)
L['gate_rope'] = Look('#dcc28a', 0.95, layer='fabric', angle=70); L['gate_paper'] = Look('#fdfaf3', 0.9)
L['rack_frame'] = wood('#8b6142', drop=buried); L['rack_wire'] = Look('#c5b28a', 0.9, angle=95)
L['fortune'] = Look('#fdf9ef', 0.9, each=0.05, warm=0.02, drop=lambda c, n: abs(n.y) < 0.5); L['fortune_knot'] = Look('#ffffff', 0.9, each=0.04, drop=lambda c, n: n.z < -0.9)
L['fortune_box'] = wood('#a5432f', rough=0.4, drop=buried); L['drawer'] = wood('#dcb680', rough=0.5, each=0.07, warm=0.03, drop=lambda c, n: n.y > 0.5); L['knob'] = Look('#cda052', 0.3, 1.0, drop=lambda c, n: n.y > 0.5); L['stick_box'] = wood('#8b6142', rough=0.45)

ice = lambda hex_, **k: Look(hex_, k.pop('rough', 0.12), 0.0, k.pop('glow', 0.022), layer=k.pop('layer', 'none'), **k)
seam = lambda **k: ice('#5db4e2', rough=0.3, glow=0.10, drop=buried, **k)
def passage(c, n):
    """아치 안쪽 벽은 밝은 얼음 벽돌 무늬로 보인다."""
    if abs(c.x) < 1.42 and abs(n.y) < 0.5 and c.z < 4.0: return dict(hex_='#93cfec', layer='stone', glow=0.05, rough=0.22)
L['ice_core'] = seam(angle=40, paint=passage); L['tower_front'] = seam(); L['tower_back'] = seam()
for k in ('block_long', 'block_half', 'block_3q', 'block_front', 'block_back', 'block_front_half', 'block_back_half'): L[k] = ice('#a3d6ef', each=0.16, warm=0.05, angle=20, drop=lambda c, n: n.y > 0.5)
L['arch_stone'] = ice('#c9ebf9', vary=0.06); L['merlon'] = ice('#c3e7f7', each=0.06, drop=lambda c, n: n.z < -0.5); L['parapet'] = ice('#cdebf8', drop=lambda c, n: False)
for k in ('crown_front', 'crown_back'): L[k] = ice('#b9e2f5', angle=20, paint=lambda c, n: dict(hex_='#f3f8fc', rough=0.7, layer='snow') if 0.75 < n.z else None)
L['tower_glow'] = Look('#ffd99a', 0.2, 0, 0.7, drop=lambda c, n: n.y > -0.5); L['tower_frame'] = ice('#dff4fd', drop=lambda c, n: n.y > 0.5)
L['year'] = ice('#fbffff', rough=0.18, glow=0.22, planar=16, drop=lambda c, n: n.y > 0.5); L['snow_drift'] = Look('#f1f5fa', 0.85, layer='snow', angle=70, drop=lambda c, n: n.z < -0.5)
L['ice_seat'] = ice('#a6d8f0', drop=buried, paint=lambda c, n: '#dff2fa' if abs(n.x) < 0.9 and abs(n.y) < 0.9 and abs(n.z) < 0.9 else None)
L['seat_throw'] = Look('#ecdfc8', 0.95, layer='fabric', angle=60, drop=lambda c, n: n.z < -0.9); L['throw_band'] = Look('#bb4a3d', 0.95, layer='fabric', angle=60, drop=lambda c, n: n.z < -0.9)

def bark(c, n):
    """줄기 아래는 어둡고 가지 끝으로 갈수록 붉은 기가 돈다."""
    t = round(min(1, max(0, c.z / 3.6)) * 5) / 5
    return '#' + ''.join(f'{round(a + (b - a) * t):02x}' for a, b in ((0x54, 0x7a), (0x42, 0x58), (0x3a, 0x4a)))
L['tree_wood'] = Look('#5f483e', 0.9, layer='bark', tris=3150, paint=bark, angle=80, drop=lambda c, n: c.z < -0.36); L['tree_twig'] = Look('#785648', 0.85, angle=95)

white = lambda hex_='#f3eee5', **k: Look(hex_, k.pop('rough', 0.5), layer=k.pop('layer', 'plaster'), **k)
L['gz_floor'] = white('#ebe5da', angle=30, drop=buried); L['gz_inlay'] = white('#c9b594', rough=0.35, drop=lambda c, n: n.z < 0.5)
L['gz_column'] = white('#f7f3eb', angle=45, drop=lambda c, n: n.z < -0.9 and c.z < 0.3); L['gz_beam'] = white('#f5f0e7', angle=30)
L['gz_dome'] = Look('#cddfe8', 0.62, 0.0, angle=30, drop=lambda c, n: n.z < -0.9 and c.z < 3.4, paint=lambda c, n: dict(hex_='#dcb968', rough=0.3, metal=0.95) if c.z > 4.46 and c.x ** 2 + c.y ** 2 < 0.07 else None)
L['gz_ceiling'] = white('#a7c4da', rough=0.8, angle=40, drop=lambda c, n: not (n.z < -0.05 and c.z > 3.27) or (abs(n.z) > 0.99 and c.z < 3.3 and False)); L['gz_rib'] = Look('#dcb968', 0.3, 0.95, angle=50)
L['gz_rail'] = white('#f5f0e7', angle=65, drop=lambda c, n: n.z < -0.9 and c.z < 0.3)
L['gz_bulb'] = Look('#ffdc98', 0.3, 0, 1.0, angle=80); L['gz_wire'] = Look('#3a3a3d', 0.6, angle=90)

L['st_foot'] = Look('#cda75a', 0.28, 1.0, angle=45); L['st_top'] = wood('#8b6142', angle=30, drop=lambda c, n: n.z > -0.5); L['st_cloth'] = Look('#f7f2e8', 0.92, layer='fabric', angle=80, tris=230, drop=lambda c, n: n.z < -0.9)
china = lambda hex_: Look(hex_, 0.16, angle=50, drop=lambda c, n: n.z < -0.95 and c.z < 0.002)
L['st_plate'] = china('#eff1ef'); L['grape'] = Look('#93b24d', 0.18, each=0.13, warm=0.05, angle=80, drop=lambda c, n: n.z < -0.9)
L['clock_body'] = Look('#bd4a3d', 0.3, angle=30); L['clock_trim'] = Look('#d8b05c', 0.25, 1.0, angle=50); L['clock_face'] = Look('#fcf7ec', 0.5, drop=lambda c, n: n.y > -0.5); L['clock_hand'] = Look('#2b303c', 0.4, drop=lambda c, n: n.y > -0.5)

names = dict(gate='gate', rack='fortune-rack', palace='ice-palace', seat='ice-block', tree='blossom-tree', gazebo='gazebo', table='grape-table')
G = assemble(sys.argv[1], L, dict(gate=(0, 0, 0), rack=(4.2, 0, 0), palace=(13.0, 0, 0), seat=(20.5, 0, 0), tree=(25.0, 0, 0), gazebo=(32.0, 0, 0), table=(38.0, 0, 0)))
for o in G.values(): o.hide_render = True
for k, o in G.items(): o.hide_render = False; bake([o], dict(gate=0.4, rack=0.12, palace=0.9, seat=0.25, tree=0.35, gazebo=0.7, table=0.12)[k], 64); o.hide_render = True
for k, o in G.items(): o.hide_render = False; o.name = names[k]
export(sys.argv[2], [dict(name=names[k], object=G[k]) for k in names])
