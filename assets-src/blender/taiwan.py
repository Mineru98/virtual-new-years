"""여덟 단 탑, 산양 가족 종이등, 기찻길 옆 벽돌집, 야시장 노점. 사용법: python3 taiwan.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1look import *

reset(); L = {}
glassy = lambda h, **k: Look(h, k.pop('rough', 0.22), k.pop('metal', 0.35), angle=k.pop('angle', 25), **k)
L['tt_podium'] = glassy('#44736f', glow=0.03, drop=lambda c, n: abs(n.z) > 0.95); L['tt_body'] = glassy('#3e7a76', glow=0.05, drop=lambda c, n: abs(n.z) > 0.95); L['tt_crown'] = glassy('#3e7a76', glow=0.06, drop=lambda c, n: abs(n.z) > 0.95)
for k in ('tt_podium_band', 'tt_lip', 'tt_crown_lip', 'tt_rib'): L[k] = Look('#dcb468', 0.38, 0.55, angle=25, glow=0.05)
only = lambda c, n: n.y > -0.3
for t in 'ab': L['tt_lit' + t] = thin(light('#ffd389', 0.42, vary=0.14, warm=0.06, drop=only)); L['tt_dim' + t] = thin(Look('#2a5557', 0.12, 0.5, glow=0.05, drop=only))
L['tt_base_win'] = thin(light('#ffcf80', 0.42, vary=0.12, warm=0.05, drop=only)); L['tt_spire'] = Look('#e8e4d8', 0.35, 0.4, angle=50, glow=0.08); L['tt_light'] = light('#ffca70', 0.8, drop=lambda c, n: abs(n.z) > 0.9); L['tt_ball'] = light('#ffe2a8', 1.0)
paper = lambda h, g, **k: Look(h, 0.75, 0, g, angle=k.pop('angle', 28), **k)
for t, n1 in (('ga', 480), ('gb', 390), ('gc', 230)):
    L[t + '_body'] = paper({'ga': '#ffe9c0', 'gb': '#ffdcc2', 'gc': '#fff0cc'}[t], 0.26, tris=n1); L[t + '_horn'] = paper('#f0a224', 0.4, drop=lambda c, n: False); L[t + '_ear'] = thin(paper('#f79a90', 0.6)); L[t + '_beard'] = paper('#ffe2a8', 0.6)
    L[t + '_cloth'] = paper({'ga': '#de3520', 'gb': '#e2557c', 'gc': '#2f9a8a'}[t], 0.35); L[t + '_trim'] = paper('#ffb92a', 0.45); L[t + '_dark'] = Look('#4a2f2a', 0.5, drop=lambda c, n: n.z < -0.9)
L['gt_base'] = paint('#c43a2b', angle=30, glow=0.08); L['gt_band'] = light('#ffc95e', 0.9, drop=lambda c, n: abs(n.z) > 0.9); L['gt_petal'] = thin(paper('#f0607f', 0.35), 0.02)
L['ln_wall'] = Look('#ad5c43', 0.92, layer='concrete', glow=0.03)
for k, h in (('', '#96483a'), ('0', '#c1735a'), ('2', '#c1735a')): L['ln_brick' + k] = thin(Look(h, 0.92, layer='concrete', vary=0.12, warm=0.05, glow=0.03, drop=(lambda c, n: n.y > -0.5) if k == '' else (lambda c, n: n.x * c.x < 0)))
L['ln_trim'] = plaster('#e9deca'); L['ln_emblem'] = Look('#3f8a80', 0.25, drop=front); L['ln_glow'] = light('#ffc578', 0.5, drop=front); L['ln_frame'] = paint('#3d6f62', drop=lambda c, n: n.y > 0.5)
L['ln_floor'] = stone('#978f83', drop=lambda c, n: n.z < -0.5); L['ln_room'] = plaster('#f0ca8c', glow=0.12); L['ln_ceiling'] = light('#ffe0a4', 0.9); L['ln_shelf'] = wood('#8a5d3a')
for i, h in enumerate(('#e8b04a', '#d9573f', '#5a9a8c', '#e9dcc0')): L[f'ln_goods{i}'] = Look(h, 0.4, angle=40, glow=0.05, drop=lambda c, n: n.z < -0.9)
L['ln_awn_a'] = cloth('#2f8f7c', angle=40); L['ln_awn_b'] = cloth('#f4ead6', angle=40); L['ln_pole'] = iron('#5b6266'); L['ln_rail'] = iron('#3d6f62', metal=0.2); L['ln_bar'] = iron('#3d6f62', metal=0.2, drop=lambda c, n: abs(n.z) > 0.9)
L['ln_sign_a'] = Look('#d23320', 0.4, glow=0.22); L['ln_sign_b'] = Look('#f6e8c8', 0.5, glow=0.35, drop=lambda c, n: n.y > 0.5); L['ln_sign_arm'] = iron(); L['ln_hang'] = iron()
L['rl_red'] = light('#dc2a1c', 0.38, layer='fabric', rough=0.7, drop=lambda c, n: abs(n.z) > 0.95); L['rl_gold'] = Look('#f0bb45', 0.45, 0.3, angle=50, glow=0.08)
L['ln_pot'] = Look('#b96a45', 0.85, angle=40, drop=lambda c, n: n.z < -0.9, paint=lambda c, n: '#54402f' if n.z > 0.9 else None); L['ln_plant'] = leaf('#558f49', vary=0.18); L['ln_roof'] = Look('#87928f', 0.5, 0.3, layer='metal', angle=20, drop=lambda c, n: n.z < -0.3); L['ln_tank'] = Look('#c9ced0', 0.3, 0.8, angle=40)
L['ns_body'] = paint('#ecab37', drop=lambda c, n: n.z > 0.9); L['ns_panel'] = paint('#d2422f', drop=lambda c, n: n.y > 0.5, vary=0.05); L['ns_sign'] = light('#fff0cf', 0.3, drop=lambda c, n: n.y > 0.5); L['ns_sign_rim'] = paint('#d2422f')
steel = lambda **k: Look('#cfd4d6', k.pop('rough', 0.3), k.pop('metal', 0.9), **k)
L['ns_top'] = steel(); L['ns_pole'] = steel(rough=0.4); L['ns_awn_a'] = cloth('#d2422f', angle=30); L['ns_awn_b'] = cloth('#f6ecd6', angle=30); L['ns_wheel'] = Look('#3b3d40', 0.9, angle=40); L['ns_hub'] = steel()
L['tea_urn'] = steel(angle=40, drop=lambda c, n: n.z < -0.9); L['urn_band'] = Look('#7a4a30', 0.4, angle=40, drop=lambda c, n: abs(n.z) > 0.9)
L['cup_tea'] = Look('#cf9c6c', 0.15, angle=40, glow=0.03, drop=lambda c, n: abs(n.z) > 0.9); L['cup_pearl'] = Look('#2e1d18', 0.2, angle=40, drop=lambda c, n: abs(n.z) > 0.9); L['cup_dome'] = Look('#f4f1ea', 0.15, angle=60, drop=lambda c, n: n.z < -0.9); L['cup_straw'] = Look('#e2553f', 0.4, drop=lambda c, n: n.z < -0.8)
L['ns_grill'] = iron('#33363a', rough=0.55); L['ns_coal'] = light('#ff6a20', 1.0, drop=top, layer='rock')
for i, h in enumerate(('#b5562c', '#ecb44c', '#da432f')): L[f'sk{i}'] = Look(h, 0.45, angle=60, vary=0.12)
L['sk_stick'] = Look('#dfc28a', 0.7); L['sk_jar'] = Look('#e9dcc0', 0.5, angle=40, drop=lambda c, n: n.z < -0.9); L['ns_bulb'] = light('#ffd48a', 1.0)
finish_nodes(sys.argv[1], sys.argv[2], L, dict(
    tower=dict(name='tier-tower', off=(0, 0, 0), ao=2.5, reach=1.0, budget=6000), goats=dict(name='goat-lantern', off=(24, 0, 0), ao=0.4, reach=0.2, budget=2500),
    lane=dict(name='lane-house', off=(32, 0, 0), ao=0.6, reach=0.3, budget=3000), stall=dict(name='night-stall', off=(41, 0, 0), ao=0.4, reach=0.12, budget=2500)))
