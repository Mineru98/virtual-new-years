"""코코야자, 부채야자, 파라솔과 의자, 초가지붕 가게, 분홍 꽃 덤불. 사용법: python3 palms.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1look import *

reset(); L = {}
bark = lambda h: Look(h, 0.9, layer='plaster', each=0.10, warm=0.03, angle=50, drop=lambda c, n: n.z < -0.6)
for i in range(4): L[f'coco_t{i}'] = bark('#9b8a74')
for i in range(3): L[f'fan_t{i}'] = bark('#8f7a60')
def tips(a, b, reach): return lambda c, n: a if abs(c.y) < 0.12 else b
L['coco_a'] = leaf('#5c8f45', vary=0.12, warm=0.05, each=0.10); L['coco_b'] = leaf('#4a7a3b', vary=0.12, warm=0.05, each=0.10); L['coco_c'] = leaf('#7dab55', vary=0.10, warm=0.05)
L['coconut'] = Look('#8f9a4a', 0.5, angle=70, each=0.15, warm=0.08)
L['fan_leaf'] = leaf('#5f8f52', vary=0.12, warm=0.04, each=0.14); L['fan_stem'] = Look('#92a65f', 0.6); L['fan_skirt'] = leaf('#a88f66', vary=0.12, rough=0.9)
L['sun_pole'] = plank('#c69f70'); L['ribs'] = wood('#c69f70', drop=lambda c, n: n.z > 0.5)
sheet = lambda h: thin(cloth(h), 0.007)
L['sun_a'] = sheet('#e2714f'); L['sun_b'] = sheet('#f6eedd')
L['chair_wood'] = plank('#b58759'); L['chair_slat'] = plank('#cfa877', drop=lambda c, n: abs(n.x) > 0.9 and abs(c.x) < 0.27, vary=0.08, warm=0.03); L['chair_towel'] = cloth('#7cc0bd', paint=lambda c, n: '#f3efe2' if 0.80 < c.z < 0.84 else None)
L['side_table'] = plank('#c69f70'); L['coco_cup'] = Look('#7f9d48', 0.5, angle=50, paint=lambda c, n: '#f6f0de' if n.z > 0.9 else None); L['straw'] = Look('#e2714f', 0.6)
L['bar_deck'] = plank('#a98760', vary=0.10, warm=0.03, drop=lambda c, n: n.z < -0.5)
L['bar_post'] = Look('#c9a968', 0.4, angle=50, each=0.05); L['bar_beam'] = Look('#b8955a', 0.45, angle=50)
straw = lambda h, **k: Look(h, 0.95, layer='fabric', **k)
for k, h in dict(a='#a98a55', b='#b59660', c='#bd9f69').items():
    L['thatch_' + k] = straw(h, paint=lambda c, n: dict(hex_='#6f5838') if n.z < -0.5 else None); L[f'thatch_{k}_edge'] = thin(straw(tint(h, 1.13), vary=0.16, warm=0.04), 0.01)
L['thatch_ridge'] = straw('#a38451', angle=50)
L['bar_front'] = Look('#cfae6e', 0.45, vary=0.10, warm=0.03, angle=65); L['bar_top'] = plank('#9b6a42', rough=0.4); L['bar_back'] = straw('#cdb27c', glow=0.05)
L['bar_sign'] = plank('#8a5d3c'); L['bar_rope'] = Look('#d9c08a', 0.9); L['stool'] = plank('#a87a50')
for i, h in enumerate(('#4f9a8a', '#d98a3a', '#c8534a')): L[f'bottle{i}'] = Look(h, 0.12, glow=0.05, angle=50, drop=lambda c, n: n.z < -0.9)
L['pineapple'] = Look('#cc9338', 0.6, layer='concrete', angle=40, drop=lambda c, n: n.z < -0.9); L['pine_leaf'] = leaf('#4f7f3e'); L['bar_bulb'] = light('#ffd48a')

for i in range(3): L[f'bush_core{i}'] = Look('#3c6a38', 0.85, layer='grass', angle=20, paint=lambda c, n: ('#35602f', '#44753c', '#4f8445')[int(abs(c.x * 37 + c.y * 61 + c.z * 23) * 10) % 3])
L['bush_leaf'] = leaf('#649a50', each=0.18)
up = lambda c, n: n.z < 0.05
L['bract_a'] = leaf('#e0408a', each=0.12, rough=0.7, drop=up); L['bract_b'] = leaf('#f77fb4', each=0.08, rough=0.7, drop=up)
finish_nodes(sys.argv[1], sys.argv[2], L, dict(
    coco=dict(name='palm-a', off=(0, 0, 0), ao=0.8, cull=False, budget=700), fan=dict(name='palm-b', off=(9, 0, 0), ao=0.5, cull=False, budget=600),
    shade=dict(name='parasol', off=(17, 0, 0), ao=0.5, reach=0.2, budget=900), bar=dict(name='beach-bar', off=(25, 0, 0), ao=0.6, reach=0.25, budget=2500),
    bush=dict(name='bougain', off=(33, 0, 0), ao=0.25, reach=0.12, budget=500)))
