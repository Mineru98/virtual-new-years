"""장터: 붕어빵 수레, 어묵 포장마차, 전구 줄, 귤 상자, 벤치, 가로등, 표지판, 느린 우체통. 사용법: python3 market.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from villagekit import *

reset()
wood = lambda hex_, **k: Look(hex_, k.pop('rough', 0.62), layer=k.pop('layer', 'plaster'), **k)
paint = lambda hex_, **k: Look(hex_, k.pop('rough', 0.5), layer=k.pop('layer', 'plaster'), **k)
iron = lambda hex_, **k: Look(hex_, k.pop('rough', 0.45), k.pop('metal', 0.75), layer='metal', **k)
steel = lambda **k: Look('#cfd3d6', k.pop('rough', 0.28), 1.0, **k)
bread = lambda hex_, **k: Look(hex_, 0.75, each=0.10, warm=0.04, **k)
L = {}
def bun(c, n):
    """배와 등은 노릇하게, 옆 이음매는 밝게."""
    if abs(n.z) < 0.45: return '#e3b672'
    return '#c17f3c' if c.z > 0.022 else '#b9763a'
L['fish_bun'] = Look('#c6853f', 0.62, tris=150, paint=bun, each=0.10, warm=0.03, angle=75)
L['bulb'] = Look('#ffd890', 0.3, 0, 1.0, angle=70); L['bulb_cap'] = Look('#2c2f33', 0.5, angle=70, drop=lambda c, n: n.z < -0.9)
L['wheel_wood'] = wood('#8d6241'); L['wheel_tire'] = iron('#3d3f42', angle=30)
cloth = lambda hex_: Look(hex_, 0.88, layer='fabric', angle=50)
for k in ('bun', 'soup'): L[f'{k}_stripe_b'] = cloth('#f4ead8')
L['bun_stripe_a'] = cloth('#c9483c'); L['soup_stripe_a'] = cloth('#e0793c')
L['cart_frame'] = wood('#83593b'); L['cart_panel'] = paint('#7fada4', vary=0.07, warm=0.02, drop=lambda c, n: abs(n.z) > 0.9)
for k in ('cart_top', 'soup_shelf'): L[k] = Look('#bd9063', 0.5, layer='wood')
for k in ('cart_sign', 'soup_sign'): L[k] = paint('#f5ecd9', drop=lambda c, n: n.y > 0.5)
L['cart_pole'] = steel(rough=0.35); L['tent_pole'] = steel(rough=0.35)
L['bun_iron'] = iron('#38393c', rough=0.5, metal=0.6); L['pancake_plate'] = iron('#333436', rough=0.42, metal=0.6, angle=50); L['pan_foot'] = iron('#3a3b3e')
L['bun_rack'] = steel(); L['pancake'] = bread('#cc8d42', angle=50, paint=lambda c, n: '#e6bd7c' if n.z < 0.5 else None, drop=lambda c, n: n.z < -0.9)
L['bun_kettle'] = Look('#dcb95a', 0.3, 0.95, angle=60); L['bun_bowl'] = Look('#ece7dc', 0.3, angle=50); L['bean'] = Look('#53241f', 0.6, layer='concrete', angle=70, drop=lambda c, n: n.z < -0.9)
L['bun_bag'] = Look('#d9bc92', 0.9)
L['tent_back'] = Look('#d8703f', 0.9, layer='fabric', angle=80, drop=lambda c, n: abs(n.z) > 0.9)
L['soup_body'] = paint('#b04c39', vary=0.07, warm=0.02, drop=lambda c, n: n.z > 0.9); L['soup_frame'] = wood('#83593b'); L['soup_top'] = steel(rough=0.33)
L['soup_pot'] = steel(); L['rice_pan'] = steel()
L['broth'] = Look('#c99d5a', 0.08, drop=lambda c, n: n.z < 0.5); L['sauce'] = Look('#b02a14', 0.15, drop=lambda c, n: n.z < 0.5)
L['fishcake'] = bread('#dcae6e', angle=50); L['stick'] = Look('#dfc28a', 0.7, drop=lambda c, n: n.z < -0.9)
L['rice_cake'] = Look('#e25a30', 0.18, each=0.10, angle=70, drop=lambda c, n: n.z < -0.8); L['egg'] = Look('#fbf3df', 0.35, angle=70, drop=lambda c, n: n.z < -0.9); L['leek'] = Look('#6aa84c', 0.6, each=0.15, drop=lambda c, n: n.z < -0.5)
L['paper_cup'] = Look('#f5f1e8', 0.8, angle=60, drop=lambda c, n: n.z < -0.9 and c.z < 0.01); L['soup_kettle'] = steel(angle=50); L['ladle'] = steel(angle=60); L['soup_cup'] = Look('#e9e1d2', 0.35, angle=60, drop=lambda c, n: n.z < -0.9)
L['light_pole'] = wood('#78533b', angle=50); L['light_wire'] = Look('#2b2c2f', 0.6, angle=80)
def inside(c, n):
    """상자 안쪽을 보는 면은 귤에 가려진다."""
    return c.z < 0.19 and (0.178 < abs(c.y) < 0.184 and n.y * c.y < -0.05 or 0.258 < abs(c.x) < 0.264 and n.x * c.x < -0.05) or n.z < -0.9 and c.z < 0.01
L['crate_slats'] = wood('#c09767', vary=0.09, warm=0.03, drop=inside); L['crate_post'] = wood('#b38a5c', drop=lambda c, n: n.z < -0.9); L['crate_bottom'] = Look('#4a3320', 0.9, drop=lambda c, n: n.z < -0.5)
L['tangerine_whole'] = Look('#ee8a26', 0.42, layer='concrete', each=0.08, warm=0.04, angle=80)
L['tangerine'] = Look('#ee8a26', 0.42, layer='concrete', each=0.08, warm=0.04, angle=80, drop=lambda c, n: n.z < -0.5)
L['bench_slats'] = wood('#a9794f', rough=0.5, vary=0.09, warm=0.03); L['bench_leg'] = iron('#33383b')
L['lamp_pole'] = iron('#2f3c3d', angle=40, metal=0.5); L['lamp_cap'] = iron('#2f3c3d', metal=0.5); L['lamp_light'] = Look('#ffdc9c', 0.25, 0, 1.0, angle=30)
L['sign_pole'] = wood('#78533b', angle=50); L['sign_board'] = Look('#c69f70', 0.6, layer='wood', each=0.08, warm=0.03); L['sign_nail'] = iron('#3b3d40', drop=lambda c, n: n.y > 0.5)
L['post_body'] = Look('#c62f28', 0.28, 0.0, angle=30); L['post_base'] = Look('#3b3c3f', 0.6, 0.3, angle=30); L['post_slot'] = Look('#1c1c1e', 0.8, drop=lambda c, n: n.y > 0.5); L['post_trim'] = Look('#ead9b0', 0.35, 0.35, drop=lambda c, n: n.y > 0.5); L['post_door'] = Look('#cf3a31', 0.26, 0.0, drop=lambda c, n: n.y > 0.5)

names = dict(bunstall='stall-bun', soupstall='stall-soup', lights='string-lights', box='crate', seat='bench', lamp='lamp-post', sign='signpost', post='mailbox')
G = assemble(sys.argv[1], L, dict(bunstall=(0, 0, 0), soupstall=(4.2, 0, 0), lights=(8.6, 0, 0), box=(12.4, 0, 0), seat=(14.2, 0, 0), lamp=(16.4, 0, 0), sign=(18.2, 0, 0), post=(19.8, 0, 0)))
for o in G.values(): o.hide_render = True
for k, o in G.items(): o.hide_render = False; bake([o], 0.45 if k in ('bunstall', 'soupstall') else 0.2, 64); o.hide_render = True
for k, o in G.items(): o.hide_render = False; o.name = names[k]
export(sys.argv[2], [dict(name=names[k], object=G[k]) for k in names])
