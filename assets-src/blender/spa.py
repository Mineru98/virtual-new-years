"""겨울 온천: 노천 족욕탕, 돌 등롱, 군밤 화로. 사용법: python3 spa.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from villagekit import *

reset()
wood = lambda hex_, **k: Look(hex_, k.pop('rough', 0.6), layer=k.pop('layer', 'plaster'), **k)
L = {}
def wet(c, n):
    """물가 아래쪽은 젖어서 어둡고 위는 볕에 바래 밝다."""
    t = min(1, max(0, (c.z - 0.02) / 0.22)); t = round(t * 4) / 4
    return dict(hex_='#' + ''.join(f'{round(a + (b - a) * t):02x}' for a, b in ((0x5b, 0x9a), (0x5c, 0x93), (0x5a, 0x89))), rough=0.45 + 0.45 * t)
for k, t in dict(rock_a=190, rock_b=160, rock_c=210, rock_d=120, rock_e=70).items():
    L[k] = Look('#918a81', 0.9, layer='rock', tris=t, paint=wet, angle=32, each=0.10, warm=0.03, drop=lambda c, n: n.z < -0.8 and c.z < -0.1)
    L[k + '_snow'] = Look('#f1f5fa', 0.85, layer='snow', tris=t // 2, angle=80, drop=lambda c, n: n.z < -0.75)
L['pool_floor'] = Look('#4f5a58', 0.5, layer='stone', drop=lambda c, n: n.z < 0.5)
L['pool_rim'] = Look('#7a776f', 0.6, layer='rock', angle=30, drop=lambda c, n: n.z < -0.5)
L['deck_board'] = Look('#b0855c', 0.55, layer='plaster', vary=0.10, warm=0.03, drop=lambda c, n: n.z < -0.9); L['deck_frame'] = wood('#6f4f3a', drop=lambda c, n: n.z < -0.9 and c.z < 0)
L['bamboo_spout'] = Look('#98a864', 0.4, layer='plaster', angle=50, vary=0.05); L['spout_hole'] = Look('#1d2016', 0.9, angle=50)
L['bucket'] = wood('#c8a172', angle=50); L['bucket_band'] = Look('#bd9049', 0.3, 0.95, angle=50, drop=lambda c, n: abs(n.z) > 0.9)
L['towel'] = Look('#f3eee5', 0.95, layer='fabric', tris=90, angle=80, drop=lambda c, n: n.z < -0.8); L['towel_top'] = Look('#dc8d6c', 0.95, layer='fabric', tris=90, angle=80, drop=lambda c, n: n.z < -0.8)
stone = lambda hex_, **k: Look(hex_, 0.9, layer='concrete', angle=30, **k)
L['stone_base'] = stone('#aca69c', drop=lambda c, n: n.z < -0.9 and c.z < 0); L['stone_roof'] = stone('#9f998f')
L['lantern_glow'] = Look('#ffc46c', 0.9, 0, 0.8, drop=lambda c, n: abs(n.z) > 0.9)
L['roof_snow'] = Look('#f1f5fa', 0.85, layer='snow', angle=70, drop=lambda c, n: n.z < -0.8)
iron = lambda hex_, **k: Look(hex_, k.pop('rough', 0.55), k.pop('metal', 0.6), layer='metal', **k)
L['fire_pot'] = iron('#3f3b39', angle=45, paint=lambda c, n: dict(hex_='#a3482a', glow=0.35, metal=0.0) if c.x ** 2 + c.y ** 2 < 0.056 and n.z > 0.2 and 0.24 < c.z < 0.36 and n.x * c.x + n.y * c.y < 0 else None)
L['ember_bed'] = Look('#ff6a1e', 0.9, 0, 1.0, layer='rock', angle=20, drop=lambda c, n: n.z < 0.2)
L['coal'] = Look('#3d3835', 0.95, layer='rock', each=0.2, paint=lambda c, n: dict(hex_='#ff8a35', glow=1.0) if n.z < -0.2 else (dict(hex_='#8d8680') if abs(n.x) > 0.9 else None))
L['roast_pan'] = iron('#6f7174', rough=0.4, metal=0.9, angle=40); L['grill_wire'] = iron('#6f7174', rough=0.4, metal=0.9, drop=lambda c, n: n.z < -0.5 or abs(n.x) > 0.9); L['pan_grip'] = wood('#8a5f3e', angle=60)
L['chestnut'] = Look('#6b3a20', 0.35, each=0.14, warm=0.05, angle=75, drop=lambda c, n: n.z < -0.9); L['chestnut_open'] = Look('#ecc870', 0.7, drop=lambda c, n: n.z < 0.5)

names = dict(onsen='onsen', lantern='snow-lantern', brazier='brazier')
G = assemble(sys.argv[1], L, dict(onsen=(0, 0, 0), lantern=(4.0, 0, 0), brazier=(5.4, 0, 0)))
for o in G.values(): o.hide_render = True
for k, o in G.items(): o.hide_render = False; bake([o], dict(onsen=0.5, lantern=0.25, brazier=0.12)[k], 64); o.hide_render = True
for k, o in G.items(): o.hide_render = False; o.name = names[k]
export(sys.argv[2], [dict(name=names[k], object=G[k]) for k in names])
