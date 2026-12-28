"""항구 빌딩 셋, 붉은 돛배, 설 꽃시장, 연두색 저택, 딤섬 상. 사용법: python3 hongkong.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1look import *

reset(); L = {}
side = lambda c, n: n.y > -0.3
def win(tag, lit='#ffcf85', g=0.45): L[tag + '_lit'] = thin(light(lit, g, vary=0.18, warm=0.10, drop=side)); L[tag + '_dim'] = thin(Look('#33506a', 0.12, 0.5, glow=0.04, drop=side))
for t in ('ta', 'tas'): win(t)
for t in ('tbf', 'tbs', 'tbu'): win(t, '#e9f1ff', 0.40)
for t in ('tcw', 'tcv'): win(t, '#ffdca0', 0.42)
low = lambda c, n: n.z < -0.5
L['ta_core'] = plaster('#d8b69c', glow=0.03, drop=low); L['ta_top'] = plaster('#b98f7a', drop=low); L['ta_shop'] = thin(light('#ffc67c', 0.6, drop=side)); L['ta_neon'] = light('#ff4f7c', 1.0, drop=side)
L['tb_body'] = Look('#3d6f94', 0.18, 0.45, angle=20, glow=0.04, drop=low); L['tb_fin'] = Look('#e9e6de', 0.4, 0.1, glow=0.05); L['tb_neon'] = thin(light('#3fc4ff', 1.0)); L['tb_lobby'] = thin(light('#ffd592', 0.5))
L['tc_body'] = Look('#4f6f8c', 0.18, 0.45, angle=20, glow=0.05, drop=low); L['tc_ring'] = light('#ffb84e', 0.9, drop=lambda c, n: abs(n.z) > 0.9); L['tc_crown'] = Look('#e8edf0', 0.35, 0.3, glow=0.10); L['tc_beacon'] = light('#7fd4ff', 0.9)
def hull(c, n):
    if n.z > 0.5: return dict(hex_='#9a6b48')
    return dict(hex_='#5b3726') if c.z < 0.15 else None
L['jk_hull'] = plank('#86523a', planar=0, paint=hull); L['jk_trim'] = paint('#c43a2b'); L['jk_band'] = gold('#e0ab4a', rough=0.4); L['jk_cabin'] = plank('#8f5c3c'); L['jk_roof'] = paint('#5f8a78'); L['jk_glow'] = light('#ffc06c', 0.55, drop=lambda c, n: n.x * c.x < -0.3 or n.y > 0.5 or abs(n.z) > 0.9)
for t in ('s1', 's2', 's3'): L[t + '_cloth'] = thin(cloth('#c23228', glow=0.06, vary=0.06, angle=60)); L[t + '_batten'] = Look('#d6aa62', 0.5, angle=60); L[t + '_mast'] = wood('#6b4630', angle=50); L[t + '_top'] = gold('#e0ab4a')
for t in ('jl', 'fl'): L[t + '_red'] = light('#dc2a1c', 0.40, layer='fabric', rough=0.7, drop=lambda c, n: abs(n.z) > 0.95); L[t + '_gold'] = Look('#f0bb45', 0.45, 0.3, angle=50, glow=0.08)
L['jk_line'] = wood('#6b4630'); L['jk_eye'] = Look('#f4ead6', 0.6, drop=lambda c, n: n.x * c.x < 0.5); L['jk_pupil'] = Look('#2a2522', 0.5, drop=lambda c, n: n.x * c.x < 0.5)
L['fs_step'] = cloth('#bd4231'); L['fs_trim'] = Look('#e6b04a', 0.4, 0.5, drop=front); L['fs_pole'] = Look('#c9a968', 0.45, angle=40); L['fs_beam'] = Look('#c9a968', 0.45, angle=40); L['fs_awn_a'] = cloth('#d2422f', angle=30); L['fs_awn_b'] = cloth('#f3c65a', angle=30); L['fs_back'] = cloth('#f0d096', angle=20, glow=0.07, drop=front); L['fs_sign'] = Look('#e6b04a', 0.45, 0.3, glow=0.15)
L['kq_pot'] = Look('#3f7fa8', 0.25, angle=40, paint=lambda c, n: '#5b4636' if n.z > 0.9 else '#e8eef0' if c.z > 0.19 else None); L['kq_trunk'] = Look('#7a5c42', 0.9, angle=70); L['kq_leaf'] = Look('#417539', 0.8, layer='grass', angle=30); L['kumquat'] = Look('#f3952a', 0.4, each=0.10, warm=0.04, angle=80, drop=lambda c, n: abs(n.z) > 0.95)
L['pv_vase'] = Look('#e3eaee', 0.2, angle=50, paint=lambda c, n: '#3f6fa8' if 0.14 < c.z < 0.30 else None); L['pv_branch'] = Look('#5b4032', 0.9, angle=70); L['pv_bloom'] = leaf('#f5769f', vary=0.14, rough=0.7, glow=0.05)
L['nc_bowl'] = Look('#4f8a80', 0.25, angle=40, paint=lambda c, n: '#d8cdb8' if n.z > 0.9 else None); L['nc_leaf'] = leaf('#6fa657', vary=0.12)
def petals(z): return lambda c, n: (n.x * c.x + n.y * c.y + n.z * (c.z - z)) < 0
L['nc_white'] = leaf('#fdf8ea', vary=0.05, rough=0.7)
L['bk_pail'] = Look('#c9ced0', 0.35, 0.8, angle=40, drop=lambda c, n: abs(n.z) > 0.9); L['bk_leaf'] = Look('#4f8044', 0.8, layer='grass', angle=30, drop=lambda c, n: n.z < -0.9)
for k, h in dict(yellow='#f7bd2c', orange='#f0812a', red='#dd4230', pink='#f391b6').items(): L[f'bk_{k}'] = leaf(h, vary=0.16, warm=0.04, rough=0.7, glow=0.04, drop=petals(0.32))
L['fs_bulb'] = light('#ffd48a', 1.0)
L['ph_base'] = stone('#b0a89b', drop=lambda c, n: n.z < -0.5); L['ph_wall'] = plaster('#a7ceb0', glow=0.05); L['ph_white'] = plaster('#f7f2e8', glow=0.03); L['ph_glow'] = light('#ffc67c', 0.5, drop=lambda c, n: n.y > 0.5 or abs(n.z) > 0.9 or n.x * c.x < -0.5); L['ph_frame'] = paint('#f7f2e8', drop=lambda c, n: n.y > 0.5)
L['ph_upper'] = thin(light('#ffc67c', 0.45, drop=side)); L['ph_upper_rim'] = plaster('#f7f2e8', drop=lambda c, n: n.y > 0.5)
L['ph_shutter'] = paint('#4f8570', drop=lambda c, n: n.y > 0.5); L['ph_slat'] = paint('#6aa38c', drop=front); L['ph_col'] = plaster('#f7f2e8', angle=40); L['ph_veranda'] = plaster('#f7f2e8', glow=0.03, paint=lambda c, n: '#d8b98e' if n.z < -0.5 else None); L['ph_balus'] = plaster('#f7f2e8'); L['ph_bal'] = plaster('#fbf7ee', angle=50, drop=lambda c, n: abs(n.z) > 0.9)
for t in ('phf', 'phs'):
    L[t + '_bed'] = Look('#a85c3c', 0.85, planar=0, paint=lambda c, n: dict(layer='shingle') if n.z > 0.4 else dict(hex_='#e9e0cf', layer='plaster')); L[t + '_rows'] = Look('#c97650', 0.8, layer='concrete', vary=0.18, warm=0.05, angle=80, drop=lambda c, n: n.z < -0.3 and n.y > -0.05)
L['ph_ridge'] = Look('#d49068', 0.8, layer='concrete'); L['ph_lamp'] = light('#ffcf82', 1.0, drop=lambda c, n: abs(n.z) > 0.9); L['ph_lamp_iron'] = iron('#2c3134', angle=40)
lac = lambda h, **k: Look(h, k.pop('rough', 0.28), layer=k.pop('layer', 'none'), **k)
L['ds_top'] = lac('#7f412b', layer='wood', angle=40); L['ds_leg'] = lac('#5f2f20', angle=40); L['ds_susan'] = lac('#e3cfa8', angle=40, layer='wood'); L['ds_seat'] = lac('#93492f', angle=40, layer='wood'); L['ds_stool'] = lac('#5f2f20')
L['st_wall'] = Look('#dcb678', 0.7, layer='fabric', angle=40, drop=lambda c, n: n.z < -0.5); L['st_lid'] = Look('#d2a969', 0.7, layer='fabric', angle=40); L['st_band'] = Look('#a87b42', 0.6, angle=40, drop=lambda c, n: (n.x * c.x + n.y * c.y) < -0.01)
bottom = lambda c, n: n.z < -0.9
L['dm_shrimp'] = Look('#f8dccf', 0.25, angle=60, drop=bottom); L['dm_siu'] = Look('#f0c350', 0.4, angle=60, drop=bottom); L['dm_roe'] = Look('#ef8a35', 0.35, angle=60, drop=bottom); L['dm_bun'] = Look('#fcf6ea', 0.6, angle=60, drop=bottom)
L['ds_plate'] = Look('#f4f1ea', 0.2, angle=40, drop=bottom); L['ds_cup'] = Look('#e9eef0', 0.2, angle=40, drop=bottom); L['ds_tea'] = Look('#b5702e', 0.08, drop=top); L['ds_pot'] = Look('#d5e0e6', 0.2, angle=50, drop=bottom, paint=lambda c, n: '#4a78ae' if 0.04 < c.z < 0.10 and abs(c.x) < 0.09 else None); L['ds_stick'] = lac('#3c2a22')
finish_nodes(sys.argv[1], sys.argv[2], L, dict(
    ta=dict(name='tower-a', off=(0, 0, 0), ao=3.0, reach=2.0, budget=900), tb=dict(name='tower-b', off=(22, 0, 0), ao=3.0, reach=2.0, budget=900), tc=dict(name='tower-c', off=(44, 0, 0), ao=3.0, reach=1.5, budget=900),
    junk=dict(name='junk', off=(62, 0, 0), ao=0.7, reach=0.6, ground=-0.75, budget=3000), flower=dict(name='flower-stall', off=(78, 0, 0), ao=0.4, reach=0.3, budget=3000),
    house=dict(name='pastel-house', off=(88, 0, 0), ao=0.7, reach=0.5, budget=3500), dim=dict(name='dimsum', off=(98, 0, 0), ao=0.2, reach=0.3, budget=2200)))
