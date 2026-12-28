"""오층 목탑, 빛 아치, 두 아치 돌다리, 정월 가게, 둥근 종이등. 사용법: python3 japan-city.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1look import *

reset(); L = {}
RED = '#b04630'
for k in range(5):
    t = f'pg{k}_'
    L[t + 'rows'] = Look('#6f7b86', 0.62, layer='concrete', vary=0.13, warm=0.03, angle=80, drop=lambda c, n: n.z < -0.4 and n.y > -0.05)
    L[t + 'bed'] = Look('#4d565f', 0.75, planar=0, paint=lambda c, n: dict(hex_='#c9b496', layer='plaster', rough=0.9, glow=0.05) if n.z < -0.4 else dict(layer='shingle') if n.z > 0.5 else dict(hex_='#5a656f', layer='concrete'))
    L[t + 'hip'] = Look('#828d98', 0.6, layer='concrete')
    L[t + 'rafters'] = wood(RED, drop=lambda c, n: n.z > 0.7, paint=lambda c, n: dict(hex_='#e6bb5c', glow=0.12) if n.y < -0.8 else dict(glow=0.05))
    L[t + 'wall'] = plaster('#f1e8d9', glow=0.10, drop=lambda c, n: abs(n.z) > 0.9)
    
    for q in ('pillar', 'beam', 'bracket', 'rail', 'post', 'floor'): L[t + q] = wood(RED if q in ('pillar', 'beam', 'bracket') else '#b84a33', glow=0.05)
    L[t + 'door'] = wood('#7d3324', glow=0.03, drop=front)
    L[t + 'glow'] = light('#ffc67c', 0.45, drop=front); L[t + 'lattice'] = wood('#4d7a5c', drop=front); L[t + 'sill'] = wood('#4d7a5c', drop=lambda c, n: n.y > 0.5 or abs(n.x) > 0.5 or n.z < -0.5)
L['pg_base'] = stone('#aca295', drop=lambda c, n: n.z < -0.5, paint=lambda c, n: dict(layer='stone') if abs(n.z) < 0.4 and abs(c.x) > 1 else None)
L['pg_bell'] = gold('#b98f48', rough=0.4); 
for q in ('spire', 'cup', 'shaft', 'ring0', 'ring1', 'ring2'): L['pg_' + q] = Look('#8f9478', 0.42, 0.75, angle=40)
for q in ('flame', 'jewel'): L['pg_' + q] = gold('#c9a24e', rough=0.4)
L['la_frame'] = Look('#ece7de', 0.4, 0.1, planar=1)
for k, h in dict(gold='#ffae38', rose='#ff5c5e', mint='#4bd6b0', white='#ffe9b8').items(): L[f'la_{k}'] = light(h, 1.0, drop=lambda c, n: abs(n.y) < 0.5)
L['la_bulb'] = light('#fff0c8', 1.0, angle=70, drop=lambda c, n: abs(n.z) > 0.95)
def mossy(c, n):
    if n.z > 0.6: return dict(hex_='#b5ac9d', layer='concrete')
    if n.z < -0.2 or (abs(n.y) < 0.5 and c.z < 1.55): return dict(hex_='#8f887a', layer='stone')
    return dict(hex_='#8d9079', layer='stone') if c.z < 0.35 else None
L['br_body'] = stone('#a69c8c', layer='stone', paint=mossy); L['br_ring'] = stone('#bdb4a5', glow=0.05, vary=0.09, warm=0.03)
L['br_pier'] = stone('#a39b8a', layer='stone', drop=lambda c, n: n.z < -0.5); L['br_piercap'] = stone('#aca393'); L['br_rail'] = stone('#b6ad9e', vary=0.05); L['br_baluster'] = stone('#a79e8f', vary=0.06); L['br_post'] = stone('#c2b9aa', each=0.06, drop=lambda c, n: n.z < -0.5); L['br_bud'] = stone('#c8bfb0', each=0.06)
L['sh_floor'] = stone('#958c80', drop=lambda c, n: n.z < -0.5); L['sh_frame'] = wood('#5a4032')
L['sh_wall'] = plaster('#ecd9b4', glow=0.09, drop=lambda c, n: abs(n.z) > 0.9); L['sh_ceiling'] = light('#ffdca0', 0.7, drop=lambda c, n: n.z > -0.5); L['sh_ceil'] = plank('#7d5d45', glow=0.04)
L['sh_upper'] = plaster('#efe5d3', drop=front); L['sh_sign'] = cloth('#c23a2c', glow=0.12, drop=lambda c, n: n.y > 0.5); L['sh_sign_rim'] = gold(drop=lambda c, n: n.y > 0.5)
for t in ('shr', 'sht'):
    L[t + '_bed'] = Look('#4d565f', 0.75, planar=0, paint=lambda c, n: dict(hex_='#8a6a50', layer='plaster') if n.z < -0.4 else dict(layer='shingle') if n.z > 0.5 else None)
    L[t + '_rows'] = Look('#6f7b86', 0.62, layer='concrete', vary=0.13, warm=0.03, angle=80, drop=lambda c, n: n.z < -0.4 and n.y > -0.05)
L['sh_ridge'] = Look('#828d98', 0.6, layer='concrete')
L['sh_noren'] = cloth('#c5402f', glow=0.10); L['sh_noren_dot'] = cloth('#f6ecda', glow=0.10, drop=front)
L['sh_table'] = wood('#a37347', layer='wood'); L['sh_cloth'] = cloth('#f4ecdc', drop=front); L['sh_stripe'] = cloth('#c5402f', drop=front)
bagdrop = lambda c, n: n.z < -0.9
L['sh_bag_red'] = Look('#c93a2e', 0.7, drop=bagdrop, each=0.06); L['sh_bag_white'] = Look('#f5eee0', 0.8, drop=bagdrop, each=0.05); L['sh_bag_band'] = gold(rough=0.4, drop=lambda c, n: abs(n.z) > 0.5); L['sh_bag_rope'] = Look('#e8c06a', 0.8, angle=80)
L['sh_shelf'] = wood('#7a5438'); L['sh_box'] = Look('#e6d3ac', 0.8, vary=0.25, warm=0.12, glow=0.05, drop=lambda c, n: n.y > 0.5 or n.z < -0.5)
L['sh_pine_bamboo'] = Look('#86a95f', 0.45, vary=0.06, paint=lambda c, n: '#efe6bf' if n.z > 0.5 else None); L['sh_pine'] = leaf('#3f6b43', vary=0.15); L['sh_pot'] = Look('#cba868', 0.95, layer='fabric'); L['sh_pot_rope'] = cloth('#c23a2c', drop=lambda c, n: abs(n.z) > 0.8)
L['pl_paper'] = light('#ffdca6', 0.9, rough=0.85, angle=30, drop=lambda c, n: abs(n.z) > 0.95); L['pl_rim'] = wood('#352820', drop=lambda c, n: False)
finish_nodes(sys.argv[1], sys.argv[2], L, dict(
    pagoda=dict(name='pagoda', off=(0, 0, 0), ao=1.0, reach=0.7, budget=9000), arch=dict(name='light-arch', off=(12, 0, 0), ao=0.2, reach=0.25, budget=3500),
    bridge=dict(name='stone-bridge', off=(24, 0, 0), ao=0.8, reach=0.5, ground=-0.35, budget=1800), shop=dict(name='shop-front', off=(35, 0, 0), ao=0.6, reach=0.35, budget=2800),
    lamp=dict(name='paper-lantern', off=(42, 0, 0), ao=0.2, reach=0.1, ground=None, budget=200)))
