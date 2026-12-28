"""얼음 탑, 얼음 미끄럼틀, 강변 석조 건물, 유리 상자 안의 금관. 사용법: python3 china.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1look import *

reset(); L = {}
ice = lambda h, g=0.2, **k: Look(h, k.pop('rough', 0.16), 0, g, angle=k.pop('angle', 20), **k)
CORE = ('#2f9be8', '#e0559c', '#f0a92e'); BRICK = ('#8fd0f6', '#f5a8cb', '#fbdc8e')
for t in range(3):
    L[f'it_core{t}'] = ice(CORE[t], 0.45, drop=lambda c, n: abs(n.z) > 0.95)
    for v in '01': L[f'it_block{t}{v}'] = thin(ice(BRICK[t], 0.16, vary=0.13, drop=lambda c, n: n.y > 0.3), 0.056)
    L[f'it_rim{t}'] = ice('#dcf1fb', 0.13); L[f'it_merlon{t}'] = ice('#e6f5fc', 0.13, drop=lambda c, n: n.z < -0.5)
L['it_arch'] = light('#ffd98a', 0.6, drop=lambda c, n: n.y > -0.5); L['it_archrim'] = ice('#dcf1fb', 0.12, drop=lambda c, n: n.y > 0.5); L['it_window'] = light('#ffe19a', 0.6, drop=lambda c, n: n.y > -0.5); L['it_winrim'] = ice('#eaf7fd', 0.12, drop=lambda c, n: n.y > 0.5)
L['it_roof'] = ice('#7fdcc8', 0.25); L['it_star'] = light('#ffeab0', 0.7); L['it_snow'] = snow('#f3f7fb', glow=0.03, angle=50); L['it_buttress'] = ice('#bfe4f8', 0.18)
L['sl_bed'] = ice('#a6daf4', 0.16, rough=0.06, paint=lambda c, n: dict(hex_='#c3e8f8') if n.z > 0.3 else dict(hex_='#4fb2ea', glow=0.35)); L['sl_wall'] = ice('#4aaee8', 0.32, paint=lambda c, n: dict(hex_='#def2fb', glow=0.12) if n.z > 0.3 else None); L['sl_light'] = light('#58c8ff', 0.9, drop=lambda c, n: n.z < -0.5)
L['sl_seam'] = thin(ice('#9ad4f4', 0.15, vary=0.13, drop=lambda c, n: n.x * c.x < 0.3), 0.02)
L['sl_tower'] = ice('#8fcdf0', 0.18, drop=lambda c, n: n.z < -0.5, paint=lambda c, n: '#dff2fb' if n.z > 0.5 else None); L['sl_step'] = ice('#cfe9f8', 0.14, rough=0.3); L['sl_steprail'] = ice('#a9d9f3', 0.18); L['sl_rail'] = ice('#d8effa', 0.13)

for k, h in dict(rose='#ef7fb2', gold='#f6bf4e', mint='#5fd8b8').items(): L['sl_hoop_' + k] = ice(h, 0.34); L['sl_key_' + k] = light('#ffeab0', 0.7)
L['sl_gate'] = ice('#cc8fee', 0.32); L['sl_gatestar'] = light('#ffe08a', 0.8); L['sl_lamp'] = light('#ffc25e', 0.8, rough=0.2, drop=lambda c, n: abs(n.z) > 0.9); L['sl_lampcap'] = snow('#f3f7fb', angle=50); L['sl_snow'] = snow('#eff4f9', tris=230, angle=60, glow=0.03)
S = 0.075
L['bd_body'] = stone('#cdbfa6', glow=S, drop=lambda c, n: n.z < -0.5); L['bd_rustic'] = stone('#bcad94', glow=S, drop=lambda c, n: n.z < -0.5 and c.z < 0); L['bd_cornice'] = stone('#e0d5bf', glow=S); L['bd_parapet'] = stone('#d6cab3', glow=S); L['bd_urn'] = stone('#e0d5bf', glow=S, angle=50)
L['bd_archglow'] = light('#ffc67a', 0.5, drop=lambda c, n: n.y > -0.5); L['bd_archrim'] = stone('#e0d5bf', glow=S, drop=lambda c, n: n.y > 0.5); L['bd_archbar'] = wood('#5b4a3a', drop=front); L['bd_glow'] = light('#ffc67a', 0.5, drop=front); L['bd_dim'] = Look('#3d4a55', 0.12, 0.4, glow=0.03, drop=front); L['bd_frame'] = stone('#e0d5bf', glow=S, drop=lambda c, n: n.y > 0.5); L['bd_bar'] = wood('#5b4a3a', drop=front)
L['bd_col'] = stone('#e6dcc8', glow=S + 0.02, angle=35, layer='plaster'); L['bd_pediment'] = stone('#e0d5bf', glow=S); L['bd_tym'] = stone('#bcad94', glow=S, drop=lambda c, n: n.y > 0.5); L['bd_tower'] = stone('#d6cab3', glow=S + 0.03); L['bd_clock'] = light('#fff0c8', 0.7, drop=lambda c, n: n.y > 0.5); L['bd_clockrim'] = Look('#5f4c2c', 0.4, 0.6, drop=lambda c, n: n.y > 0.5)
L['bd_dome'] = Look('#76a893', 0.5, 0.2, angle=25, glow=0.05); L['bd_door'] = Look('#5b4028', 0.4, 0.6, drop=lambda c, n: n.y > 0.5); L['bd_step'] = stone('#aea18b', drop=lambda c, n: n.z < -0.5); L['bd_lamp'] = light('#ffdc9a', 1.0, drop=lambda c, n: abs(n.z) > 0.9); L['bd_lampiron'] = iron('#3a3530', angle=40)
L['cc_base'] = Look('#3a2c26', 0.3); L['cc_panel'] = plank('#5b443b', rough=0.35, drop=lambda c, n: n.y > 0.5); L['cc_frame'] = gold('#c9a155', rough=0.25, drop=lambda c, n: abs(n.z) > 0.9); L['cc_edge'] = gold('#c9a155', rough=0.25); L['cc_light'] = light('#fff0cc', 0.8, drop=lambda c, n: n.z > 0.5)
L['cc_cushion'] = cloth('#84243c', angle=70, glow=0.08, drop=lambda c, n: n.z < -0.9)
au = lambda h, **k: gold(h, rough=k.pop('rough', 0.22), metal=0.95, glow=k.pop('glow', 0.10), **k)
for k, h in dict(cr_band='#e9b33c', cr_trim='#f6cf6c', cr_trim2='#f6cf6c').items(): L[k] = au(h, angle=40)
for k in ('cr_tree', 'cr_side', 'cr_back'): L[k] = au('#ecb840'); L[k + '_leaf'] = au('#f8d470')
L['cr_disc'] = au('#ffe08a', glow=0.16, drop=lambda c, n: n.y > -0.5); L['cr_jade'] = Look('#3f9f74', 0.12, glow=0.08, angle=70, tris=26); L['cr_chain'] = au('#ecb840', angle=50, drop=lambda c, n: abs(n.z) > 0.9)
finish_nodes(sys.argv[1], sys.argv[2], L, dict(
    tower=dict(name='ice-tower', off=(0, 0, 0), ao=0.8, reach=0.4, budget=3000), slide=dict(name='ice-slide', off=(12, 0, 0), ao=0.8, reach=0.4, budget=2000),
    bund=dict(name='bund-house', off=(30, 0, 0), ao=1.2, reach=0.5, budget=5000), crown=dict(name='crown-case', off=(44, 0, 0), ao=0.05, reach=0.25, budget=3000)))
