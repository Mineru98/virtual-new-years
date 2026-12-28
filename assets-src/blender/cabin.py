"""여객기 객실 안, 기내식 카트, 쟁반, 창 덮개, 펼친 식탁. 사용법: python3 cabin.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vehiclekit import *

reset()
CREAM, NAVY, ORANGE, SAND = '#efe6d5', '#23395d', '#e4702f', '#f3bd68'
def shell_out(c, n):
    """안쪽에서만 보므로 바깥 껍질과 앞뒤 끝 면은 지운다."""
    if abs(n.y) > 0.9 and abs(c.y) > 4.19: return True
    if abs(c.x) > 1.70 and abs(n.y) < 0.1 and abs(c.x) > 1.76 and n.x * c.x > 0.05: return True
    return c.z > 2.36 or (c.z < -0.05) or (n.z > 0.2 and c.z > 1.6) or (n.x * c.x > 0.3 and abs(c.x) > 1.6)
def wall(c, n):
    if n.z > 0.95 and c.z < 0.02: return dict(hex_='#2f4358', rough=0.95, layer='fabric')
    if abs(c.x) > 1.701 or abs(n.y) > 0.05: return dict(hex_='#f8f4ea', rough=0.5)
    if c.z < 0.62: return dict(hex_='#cfc4b2', rough=0.7, layer='fabric')
    if 0.84 < abs(c.x) < 1.05 and c.z > 2.2: return dict(hex_='#ffe6bf', glow=0.7, rough=0.5)
    if c.z > 2.2: return '#f6efe1'
    return None
L = {}
L['wall'] = Look(CREAM, 0.55, angle=50, planar=0.6, drop=shell_out, paint=wall)
L['window_trim'] = Look('#fbf8f0', 0.35, angle=40, drop=lambda c, n: side(c, n) > 0.5)
L['stripe'] = Look(ORANGE, 0.45, drop=lambda c, n: side(c, n) > 0.5 or abs(n.y) > 0.5); L['skirting'] = Look('#a7a297', 0.4, 0.5, drop=lambda c, n: abs(n.y) > 0.5 or n.z < -0.5 or side(c, n) > 0.5)
L['runner'] = Look('#8a6f5a', 0.95, layer='fabric', drop=lambda c, n: n.z < 0.5); L['path_light'] = Look('#ffd890', 0.3, 0, 0.55, drop=lambda c, n: n.z < -0.5 or abs(n.y) > 0.5)
L['bin'] = Look('#f7f1e4', 0.4, angle=35, drop=lambda c, n: side(c, n) > 0.5); L['bin_handle'] = Look('#aeb3b6', 0.3, 0.9, drop=lambda c, n: side(c, n) > 0.5); L['bin_rail'] = Look(ORANGE, 0.4, drop=lambda c, n: abs(n.y) > 0.5)
L['service'] = Look('#dcd6c9', 0.5, drop=lambda c, n: n.z > 0.5); L['read_light'] = Look('#fff1d2', 0.2, 0, 0.9, drop=lambda c, n: n.z > 0.5); L['vent'] = Look('#7d8286', 0.5, 0.4, drop=lambda c, n: n.z > 0.5)
L['ceiling_rib'] = Look('#d6ccba', 0.6, drop=lambda c, n: n.z > 0.5)
SEAT, SEAT2 = '#2c4c6c', '#4d7a9a'
centre = lambda c, n: SEAT2 if abs(c.x) < 0.17 and (n.y < -0.3 or n.z > 0.5) else None
L['seat_back'] = Look(SEAT, 0.85, layer='fabric', angle=60, paint=centre); L['seat_cushion'] = Look(SEAT, 0.85, layer='fabric', angle=60, paint=centre)
L['head_cover'] = Look('#f3e8d2', 0.9, layer='fabric', angle=60, drop=lambda c, n: n.z < -0.6, paint=lambda c, n: ORANGE if c.z < 0.965 else None)
L['seat_table'] = Look('#d3cdc0', 0.5, drop=lambda c, n: n.y < -0.5); L['seat_pocket'] = Look('#223a50', 0.9, layer='fabric', drop=lambda c, n: n.y < -0.5 or n.z < -0.5); L['magazine'] = Look('#f0b25a', 0.4, each=0.12, warm=0.1, drop=lambda c, n: n.y < -0.5 or n.z < -0.5)
L['arm'] = Look('#77736f', 0.55, angle=50); L['seat_frame'] = Look('#aab0b4', 0.35, 0.8, angle=30, drop=lambda c, n: n.z < -0.9 and c.z < 0.01)
L['front_wall'] = Look(CREAM, 0.6, drop=lambda c, n: abs(n.y) < 0.9)
L['wood_panel'] = Look('#a5744a', 0.5, layer='wood', drop=lambda c, n: n.y < -0.5); L['closet'] = Look('#8f6340', 0.55, layer='wood', drop=lambda c, n: n.y > 0.5 or n.z < -0.5 or n.x > 0.5); L['closet_door'] = Look('#b98a5e', 0.5, layer='wood', drop=lambda c, n: n.y > 0.5 or n.x > 0.5)
for k, col in (('sand', SAND), ('orange', ORANGE), ('navy', NAVY)): L[f'wave_{k}'] = Look(col, 0.5, drop=lambda c, n: n.y < 0.5 and abs(n.z) < 0.5 or n.y < -0.5)
L['screen_frame'] = Look('#cfcabd', 0.4, 0.2, drop=lambda c, n: n.y < -0.5); L['screen'] = Look('#0b131f', 0.12, 0.0, drop=lambda c, n: n.y < 0.5)
L['rear_door'] = Look('#e8dfcd', 0.5, drop=lambda c, n: n.y > 0.5); L['rear_frame'] = Look('#aab0b4', 0.35, 0.8, drop=lambda c, n: n.y > 0.5); L['door_light'] = Look('#7fd8a4', 0.3, 0, 0.7, drop=lambda c, n: n.y > 0.5)
L['galley'] = Look('#b4babd', 0.35, 0.9, drop=lambda c, n: abs(n.z) > 0.5 or n.y > 0.5 or n.x < -0.5); L['galley_door'] = Look('#dadddf', 0.3, 0.8, drop=lambda c, n: n.y > 0.5 or n.x < -0.5 and c.x > -0.52); L['galley_top'] = Look('#8b5f3c', 0.4, layer='wood', drop=lambda c, n: n.y > 0.5 or n.z < -0.5)
L['coffee'] = Look('#d4d7d9', 0.22, 1.0, angle=60, drop=lambda c, n: n.z < -0.9); L['galley_cup'] = Look('#f4f0e6', 0.7, angle=50, drop=lambda c, n: n.z < -0.9)
L['closet_knob'] = Look('#cfd2d4', 0.3, 0.9, drop=lambda c, n: n.y > 0.5); L['blankets'] = Look('#c85a44', 0.95, layer='fabric', vary=0.12, warm=0.05, drop=lambda c, n: n.z < -0.9)
low = lambda c, n: n.z < -0.9
L['cart_body'] = Look('#dcdfe0', 0.32, 0.85); L['cart_door'] = Look('#c2c8cb', 0.3, 0.9, drop=lambda c, n: abs(n.y) > 0.5 and abs(c.y) < 0.36); L['cart_stripe'] = Look(ORANGE, 0.4, drop=lambda c, n: abs(n.x) > 0.5 and abs(c.x) < 0.19); L['cart_navy'] = Look(NAVY, 0.4, drop=lambda c, n: abs(n.x) > 0.5 and abs(c.x) < 0.19)
L['cart_top'] = Look('#f1ece0', 0.5); L['cart_handle'] = Look('#3a4046', 0.5, 0.3, angle=60); L['cart_caster'] = Look('#2a2a2d', 0.8, angle=50, drop=lambda c, n: abs(c.z) < 0.002)
L['cart_pot'] = Look('#d4d7d9', 0.22, 1.0, angle=60, drop=low); L['juice'] = Look('#f0932e', 0.12, angle=60, drop=low); L['juice2'] = Look('#a83248', 0.12, angle=60, drop=low); L['cart_cups'] = Look('#f4f0e6', 0.7, angle=50, drop=low); L['bread_box'] = Look('#a87648', 0.8, layer='fabric', drop=low); L['roll'] = Look('#cf9145', 0.6, angle=70, each=0.08, drop=low)
L['tray_base'] = Look('#d98f4e', 0.5, layer='wood', angle=50); L['mat'] = Look('#f7f1e2', 0.85, drop=lambda c, n: n.z < 0.5)
L['rice_bowl'] = Look('#2e3338', 0.25, angle=60, drop=low); 
for i, col in enumerate(['#faf6ea', '#ee8527', '#4a8436', '#f1e3b4', '#744527', '#8aae44']): L[f'topping{i}'] = Look(col, 0.6, layer='concrete', drop=lambda c, n: n.z < 0.5)
L['egg_white'] = Look('#fffaf0', 0.3, angle=50, drop=low); L['yolk'] = Look('#f7b22a', 0.2, angle=70, drop=low); L['fruit_dish'] = Look('#f6f2e8', 0.25, angle=50, drop=low)
L['orange'] = Look('#f0862a', 0.4, drop=low); L['berry'] = Look('#cf2f35', 0.3, angle=70, drop=low, paint=lambda c, n: '#5a9a3a' if c.z < 0.012 and False else None); L['cup'] = Look('#f6f2e8', 0.25, angle=50, drop=low); L['tea'] = Look('#b9a040', 0.08, drop=lambda c, n: n.z < 0.5)
L['kimchi_dish'] = Look('#f6f2e8', 0.25, drop=low); L['kimchi'] = Look('#c8402a', 0.35, drop=low); L['spoon'] = Look('#cfd2d4', 0.22, 1.0, drop=low)
L['shade_panel'] = Look('#f1ebdc', 0.55); L['table_top'] = Look('#dad4c7', 0.45, angle=30); L['table_arm'] = Look('#8d9296', 0.4, 0.8)
run(sys.argv[1], sys.argv[2], L, dict(cabin=(0, 0, 0), cart=(6, 0, 0), tray=(7.5, 0, 0), shade=(8.5, 0, 0), table=(9.5, 0, 0)),
    dict(cabin='cabin', cart='cabin-cart', tray='tray', shade='cabin-shade', table='cabin-table'), dict(cabin=0.45, cart=0.12, tray=0.04, shade=0.12, table=0.12))
