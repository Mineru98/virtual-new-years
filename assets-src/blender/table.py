"""새해 상차림과 놀이: 소반, 멍석과 말판, 윷가락, 카페 탁자, 떡국, 붕어빵, 어묵 꼬치. 사용법: python3 table.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from villagekit import *

reset()
wood = lambda hex_, **k: Look(hex_, k.pop('rough', 0.42), layer=k.pop('layer', 'plaster'), **k)
china = lambda hex_, **k: Look(hex_, k.pop('rough', 0.16), angle=k.pop('angle', 50), drop=k.pop('drop', lambda c, n: n.z < -0.95 and c.z < 0.002), **k)
up = lambda c, n: n.z < 0.5
food = lambda hex_, **k: Look(hex_, k.pop('rough', 0.55), **k)
L = {}
L['soup_bowl'] = china('#f4f1ea'); L['soup_broth'] = food('#f0e1ba', rough=0.08, drop=up)
L['soup_cake'] = food('#fefcf6', rough=0.3, drop=lambda c, n: n.z < -0.5, each=0.03); L['soup_egg'] = food('#f3c548', drop=lambda c, n: n.z < -0.5, each=0.08); L['soup_leek'] = food('#6fa84a', drop=lambda c, n: n.z < -0.5, each=0.18)
L['soup_seaweed'] = food('#1c2a24', drop=lambda c, n: n.z < -0.5); L['soup_beef'] = food('#74452f', drop=lambda c, n: n.z < -0.5)
L['soban_top'] = wood('#6d3d26', rough=0.26, angle=30, paint=lambda c, n: '#7d4a2e' if n.z > 0.9 and c.z < 0.31 else None); L['soban_apron'] = wood('#5c321f', rough=0.35, drop=lambda c, n: n.z > 0.9); L['soban_leg'] = wood('#653722', rough=0.3, angle=50); L['soban_rail'] = wood('#5c321f', rough=0.35)
L['spoon'] = Look('#cfa254', 0.25, 1.0, angle=60, drop=lambda c, n: n.z < -0.9); L['chopstick'] = Look('#cfa254', 0.25, 1.0, drop=lambda c, n: n.z < -0.9)
L['plate'] = china('#eff2ec'); L['small_dish'] = china('#e8efeb', each=0.04)
L['jeon'] = food('#eec55f', angle=60, each=0.07, warm=0.03, paint=lambda c, n: '#d99d3e' if n.z < 0.6 else None, drop=lambda c, n: n.z < -0.9); L['jeon_green'] = food('#a9c06a', drop=lambda c, n: n.z < 0.5); L['jeon_red'] = food('#c8392a', drop=lambda c, n: n.z < 0.5)
L['kimchi'] = food('#cc4429', rough=0.3, each=0.12, paint=lambda c, n: '#f0d3b0' if n.x > 0.7 else None, drop=lambda c, n: n.z < -0.9)
L['soy'] = food('#2f1810', rough=0.06, drop=up); L['punch_cup'] = china('#e7eae4'); L['punch'] = food('#7d2c15', rough=0.06, drop=up); L['pine_nut'] = food('#f3e2b6', drop=lambda c, n: n.z < -0.5)
def baked(c, n):
    """배와 등은 노릇하고 옆 이음매로 갈수록 밝다. 네 단계로 나눈다."""
    t = round(min(1, max(0, (abs(n.z) - 0.1) / 0.75)) * 4) / 4
    return '#' + ''.join(f'{round(a + (b - a) * t):02x}' for a, b in ((0xe6, 0xbf), (0xbd, 0x7c), (0x7c, 0x39)))
L['mat_rows'] = Look('#dcc48f', 0.92, layer='fabric', vary=0.12, warm=0.03, angle=50, drop=lambda c, n: n.z < 0.05 and abs(n.y) < 0.5)
L['mat_ties'] = Look('#b8975a', 0.92, layer='fabric', drop=lambda c, n: n.z < 0.5); L['mat_border'] = Look('#b8925a', 0.92, layer='fabric', angle=60, drop=lambda c, n: n.z < -0.5)
L['yut_board'] = Look('#f1e6cb', 0.9, layer='fabric', drop=lambda c, n: n.z < 0.3); L['yut_edge'] = Look('#8f3a2c', 0.85, layer='fabric', drop=lambda c, n: n.z < -0.5)
L['yut_line'] = Look('#7d5a3c', 0.8, drop=up); L['yut_dot'] = Look('#2b4c78', 0.6, drop=up); L['yut_big'] = Look('#c5402f', 0.6, drop=up)
L['yut_wood'] = wood('#d7aa70', rough=0.45, angle=50, paint=lambda c, n: '#efd6a4' if n.z < -0.9 else ('#c08d52' if abs(n.x) > 0.8 else None)); L['yut_mark'] = Look('#4a2a18', 0.7, drop=lambda c, n: n.dot(Vector((0, c.y, c.z + 0.0075)).normalized()) < -0.3 or abs(c.y) > 0.0130, angle=60)
L['cafe_table'] = Look('#a97a52', 0.4, layer='wood', angle=30); L['cafe_foot'] = Look('#33393c', 0.45, 0.7, layer='metal', angle=40)
L['chair_seat'] = wood('#a57a53', angle=40); L['chair_pad'] = Look('#c45b4b', 0.92, layer='fabric', angle=70, drop=lambda c, n: n.z < -0.9); L['chair_frame'] = wood('#74492f', angle=65)
L['saucer'] = china('#f3efe7'); L['teacup'] = china('#f3efe7', drop=lambda c, n: n.z < -0.95 and c.z < 0.01); L['tea'] = food('#a85426', rough=0.06, drop=up)
L['cake_plate'] = china('#e9eeeb')
def layer(c, n):
    """겉은 크림, 자른 면에는 카스텔라가 보인다."""
    return '#fdf7ec' if abs(n.z) < 0.5 and c.x * c.x + c.y * c.y > 0.0045 else None
L['cake_cream'] = food('#fdf7ec', rough=0.6, angle=30); L['cake_sponge'] = food('#edc67f', rough=0.8, paint=layer, angle=30, drop=lambda c, n: abs(n.z) > 0.9)
L['strawberry'] = food('#d92f2d', rough=0.25, angle=80, each=0.08, drop=lambda c, n: n.z < -0.9); L['dollop'] = food('#fffaf0', angle=80, drop=lambda c, n: n.z < -0.9)
L['fork'] = Look('#d9dcde', 0.2, 1.0, drop=lambda c, n: n.z < -0.9); L['vase'] = china('#8fb2a8', rough=0.3, angle=60); L['camellia'] = food('#d23c41', angle=40); L['leaf'] = food('#3f7348', rough=0.35)
L['fish_bun'] = food('#c6853f', rough=0.62, tris=600, angle=75, paint=baked)
L['skewer_cake'] = food('#dcae6e', rough=0.6, angle=50, paint=lambda c, n: '#efcf9a' if abs(n.y) > 0.8 else None); L['skewer_stick'] = food('#e3c78f', rough=0.7, angle=70, drop=lambda c, n: n.z < -0.9)

names = dict(soban='soban', mat='yut-mat', stick='yut-stick', tea='tea-table', bowl='bowl', bun='bun', skewer='skewer')
G = assemble(sys.argv[1], L, dict(soban=(0, 0, 0), mat=(2.2, 0, 0), stick=(3.6, 0, 0), tea=(5.0, 0, 0), bowl=(6.8, 0, 0), bun=(7.4, 0, 0), skewer=(7.9, 0, 0)))
far = dict(soban=0.10, mat=0.03, stick=0.01, tea=0.14, bowl=0.05, bun=0.02, skewer=0.02)
for o in G.values(): o.hide_render = True
for k, o in G.items(): o.hide_render = False; bake([o], far[k], 64); o.hide_render = True
for k, o in G.items(): o.hide_render = False; o.name = names[k]
export(sys.argv[2], [dict(name=names[k], object=G[k]) for k in names])
