"""노란 벽 기와집, 비단등, 꽃배, 노을 다리, 설 떡 싸는 상. 사용법: python3 vietnam.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1look import *

reset(); L = {}
WOOD = '#5f3e2c'
def wall(c, n):
    if n.z > 0.5 or n.z < -0.5: return None
    return dict(hex_='#d99a34') if c.z < 0.9 else None
L['hh_wall'] = plaster('#e6ad45', glow=0.05, paint=wall); L['hh_base'] = plaster('#b08a5e', layer='concrete') if False else stone('#b08a5e'); L['hh_step'] = stone('#a2988a', drop=lambda c, n: n.z < -0.5)
L['hh_room'] = plaster('#f0bd72', glow=0.13); L['hh_glow'] = light('#ffc06a', 0.5, drop=front); L['hh_wood'] = wood(WOOD); L['hh_post'] = wood(WOOD); L['hh_foot'] = stone('#b5ab9b'); L['hh_muntin'] = wood(WOOD, drop=lambda c, n: n.y > 0.5)
for k in ('sh_low', 'sh_up'): L[k] = paint('#3e7d76', drop=lambda c, n: n.y > 0.5); L[k + '_slat'] = paint('#4f938b', drop=lambda c, n: n.y > 0.3 or abs(n.x) > 0.5)
L['hh_door'] = wood('#70482f', vary=0.08); L['hh_shelf'] = wood('#8d6040')
for i, h in enumerate(('#d9573f', '#e8b04a', '#5a9a8c')): L[f'hh_goods{i}'] = Look(h, 0.55, layer='fabric', angle=50, glow=0.05)
for t in ('hhf', 'hhb', 'hhp'):
    L[t + '_bed'] = Look('#6d5a4a', 0.85, planar=0, paint=lambda c, n: dict(hex_='#8d6a4a', layer='plaster') if n.z < -0.4 else dict(layer='shingle') if n.z > 0.4 else None)
    L[t + '_rows'] = Look('#a0765a', 0.8, layer='concrete', vary=0.20, warm=0.06, angle=80, drop=lambda c, n: n.z < -0.3 and n.y > -0.05)
L['hh_ridge'] = plaster('#e2d8c6')
for k, h in dict(red='#e23420', yellow='#ffa820', teal='#25a08f', pink='#ea4f86').items(): L[f'hl_silk_{k}'] = light(h, 0.42, layer='fabric', rough=0.7, drop=lambda c, n: abs(n.z) > 0.95); L[f'hl_tassel_{k}'] = cloth(h, drop=lambda c, n: n.z > 0.9)
L['hl_cap'] = wood(WOOD, angle=50)
L['hh_vine'] = leaf('#5c8a48', vary=0.2); L['hh_vine_flower'] = leaf('#e4528f', vary=0.18, rough=0.7)
L['sl_silk'] = light('#ffffff', 0.8, layer='fabric', rough=0.7, angle=30, drop=lambda c, n: abs(n.z) > 0.95); L['sl_cap'] = wood(WOOD, angle=50); L['sl_tassel'] = cloth('#ffffff', glow=0.2, drop=lambda c, n: n.z > 0.9); L['sl_rib'] = Look('#cbb78e', 0.7, glow=0.1, angle=80)
def hullpaint(c, n):
    inner = n.x * c.x < -0.02 or n.z > 0.5
    return None if inner else dict(hex_='#3f7478', layer='plaster')
L['fb_hull'] = plank('#7a543a', planar=0, paint=hullpaint); L['fb_trim'] = paint('#c94c35'); L['fb_deck'] = plank('#a8815a'); L['fb_oar'] = plank('#a8815a')
L['fb_pot'] = cloth('#c79a5c', angle=40, drop=lambda c, n: n.z < -0.9, paint=lambda c, n: '#5b4636' if n.z > 0.9 else None); L['fb_leaf'] = Look('#4f8044', 0.8, layer='grass', angle=30, drop=lambda c, n: n.z < -0.9)
up = lambda c, n: (n.x * c.x + n.y * c.y + n.z * (c.z - 0.34)) < 0
for k, h in dict(yellow='#f7bd2c', orange='#f0812a', red='#dd4230', pink='#f391b6', white='#faf2e4').items(): L[f'fb_{k}'] = leaf(h, vary=0.16, warm=0.04, rough=0.7, drop=up)
L['fb_branch'] = Look('#5b4032', 0.9, angle=70); L['fb_peach'] = leaf('#f59dbb', vary=0.12, rough=0.7)
L['sb_deck'] = plank('#d2a379', planar=0, drop=lambda c, n: n.z < 0.5 and abs(n.x) < 0.9); L['sb_belly'] = Look('#d0704c', 0.45, 0.1, planar=0, angle=35, glow=0.04, paint=lambda c, n: '#e8a05c' if n.z > -0.3 else None); L['sb_light'] = light('#ffc870', 1.0)
L['sb_rail'] = Look('#f3e9da', 0.35, 0.3, angle=50); L['sb_rod'] = Look('#f3e9da', 0.35, 0.3, angle=80, drop=lambda c, n: abs(n.z) > 0.9); L['sb_pillar'] = stone('#e6d9c6', planar=0, angle=50, glow=0.04); L['sb_ramp'] = stone('#bcb09f', drop=lambda c, n: n.z < -0.5)
L['ct_mat'] = cloth('#d8c38c', drop=lambda c, n: n.z < -0.5); L['ct_mat_band'] = cloth('#bb4a3b', drop=top); L['ct_top'] = plank('#8f5c3a', rough=0.45)
L['ct_leaf'] = leaf('#5fa050', each=0.12, rough=0.4); L['ct_vein'] = Look('#b1cf80', 0.5, drop=top); L['ct_cake'] = Look('#4f8544', 0.5, each=0.10); L['ct_string'] = Look('#dccb92', 0.7, drop=lambda c, n: n.z < -0.5)
L['ct_string2'] = L['ct_string']; L['ct_open'] = Look('#f7f1e0', 0.6, layer='concrete'); L['ct_bean'] = Look('#ebc34e', 0.7, layer='concrete'); L['ct_bowl'] = Look('#dfe6ea', 0.25, angle=50, paint=lambda c, n: '#4f7fae' if n.z < 0.9 and c.z > 0.03 else None)
L['ct_rice'] = Look('#f9f4e6', 0.7, layer='concrete', angle=70, drop=lambda c, n: n.z < -0.5); L['ct_mung'] = Look('#edc752', 0.7, layer='concrete', angle=70, drop=lambda c, n: n.z < -0.5); L['ct_mould'] = plank('#b98a5c'); L['kq_pot'] = Look('#4f7fae', 0.25, angle=40, paint=lambda c, n: '#e8eef0' if c.z > 0.2 else None); L['kq_soil'] = Look('#5b4636', 0.95, drop=top); L['kq_trunk'] = Look('#7a5c42', 0.9, angle=70)
L['kq_leaf'] = Look('#3f7038', 0.8, layer='grass', angle=30); L['kq_tuft'] = leaf('#5fa04a', vary=0.15); L['kumquat'] = Look('#f3952a', 0.4, each=0.10, warm=0.04, angle=80)
L['ct_coil'] = Look('#dccb92', 0.7, angle=30); L['ct_cushion'] = cloth('#bb4a3b')
finish_nodes(sys.argv[1], sys.argv[2], L, dict(
    house=dict(name='hoian-house', off=(0, 0, 0), ao=0.8, reach=0.3, budget=3500), lamp=dict(name='silk-lantern', off=(8, 0, 0), ao=0.2, reach=0.08, ground=None, budget=300),
    boat=dict(name='flower-boat', off=(14, 0, 0), ao=0.35, reach=0.15, ground=-0.4, budget=2500), bridge=dict(name='sunset-bridge', off=(24, 0, 0), ao=0.6, reach=0.3, ground=-0.7, budget=2500),
    table=dict(name='craft-table', off=(38, 0, 0), ao=0.2, reach=0.08, budget=1500)))
