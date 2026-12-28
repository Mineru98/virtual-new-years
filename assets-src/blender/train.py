"""해안 열차 한 량, 선로 한 토막, 간이역, 철길 자전거. 사용법: python3 train.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vehiclekit import *

reset()
CREAM, TEAL, ORANGE, WHITE = '#f1e6cf', '#458682', '#e2702f', '#f8f2e4'
wood = lambda hex_, **k: Look(hex_, k.pop('rough', 0.5), layer='wood', **k)
paint_ = lambda hex_, **k: Look(hex_, k.pop('rough', 0.35), **k)
glow = lambda hex_, g, **k: Look(hex_, 0.15, 0, g, **k)
steel = lambda hex_='#c3c8cb', **k: Look(hex_, k.pop('rough', 0.32), 0.9, **k)
brass = lambda **k: Look('#d7b765', k.pop('rough', 0.28), 0.95, **k)
cloth = lambda hex_, **k: Look(hex_, 0.88, layer='fabric', angle=k.pop('angle', 60), **k)
low = lambda c, n: n.z < -0.9; caps = lambda c, n: abs(n.z) > 0.9; ends = lambda c, n: abs(n.y) > 0.9
def shell(c, n):
    """바깥은 크림과 청록, 안은 나무 바닥과 크림색 벽, 흰 천장."""
    if n.z > 0.9 and c.z < 0.75: return dict(hex_='#b08258', rough=0.55, layer='wood')
    x = abs(c.x); inside = side(c, n) < -0.02 and x < 1.36 and c.z > 0.7 or n.z < -0.2 and c.z > 2.6
    if abs(n.y) > 0.3 or (c.z > 1.3 and c.z < 2.7 and abs(n.z) > 0.3 and 1.33 < x < 1.46): return dict(hex_=WHITE, rough=0.5)
    if inside: return dict(hex_='#fbf6ea', rough=0.6) if c.z > 2.62 else dict(hex_='#f1e4c8', rough=0.6)
    if c.z < 1.275: return dict(hex_=TEAL) if c.z > 0.5 else dict(hex_='#3a4046', rough=0.6)
    if c.z > 2.85: return dict(hex_='#c5c2b8', rough=0.5)
    return None
def front(c, n):
    if n.y > 0.5 or abs(c.y) < 4.89 and (side(c, n) < -0.3 or n.z < -0.3 and c.z > 2.5): return dict(hex_='#e9dcc0', rough=0.6)
    if n.z > 0.9 and c.z < 0.85: return dict(hex_='#6d5a48', rough=0.7)
    if n.z > 0.33 and c.z > 2.6: return dict(hex_='#c5c2b8', rough=0.5)
    return None
L = {}
def reveal(c, n):
    """창 구멍의 옆면은 창 테가 덮으므로 지운다. 문 구멍은 남긴다."""
    if abs(n.y) > 0.9 and abs(c.y) > 4.5: return True
    return 1.335 < abs(c.x) < 1.452 and abs(n.x) < 0.2 and 1.3 < c.z < 2.6 and not (c.x < 0 and abs(c.y) < 0.62)
L['shell'] = paint_(CREAM, angle=30, planar=0.6, paint=shell, drop=reveal); L['front_up'] = paint_(CREAM, angle=42, planar=0.6, paint=front, drop=lambda c, n: n.z < -0.9 and 1.26 < c.z < 1.28); L['front_low'] = paint_(TEAL, angle=42, planar=0.6, paint=front, drop=lambda c, n: n.z > 0.9 and c.z > 1.26)
frame_drop = lambda c, n: False
L['sea_frame'] = steel('#d5d9db', angle=40); L['land_frame'] = steel('#d5d9db', angle=40); L['sea_bar'] = steel('#d5d9db', drop=ends); L['belt'] = paint_(ORANGE, drop=lambda c, n: side(c, n) < -0.9); L['gutter'] = steel('#9aa1a5', rough=0.5)
L['front_trim'] = steel('#d5d9db', angle=40); L['chevron'] = paint_(CREAM, drop=lambda c, n: n.y > 0.9); L['front_belt'] = paint_(ORANGE); L['dest'] = Look('#16202b', 0.15, 0, 0.0, drop=lambda c, n: n.y > 0.9)
L['lamp_case'] = steel(angle=40, drop=lambda c, n: n.y > 0.9); L['head_lamp'] = glow('#fff1cf', 1.0, drop=lambda c, n: abs(n.y) < 0.9 or n.y > 0); L['tail_lamp'] = glow('#e03a2c', 0.9, drop=lambda c, n: abs(n.y) < 0.9 or n.y > 0)
L['bumper'] = Look('#33393f', 0.6, 0.4); L['roof_box'] = paint_('#cfcabd', rough=0.5, drop=low); L['bogie'] = Look('#33393f', 0.65, 0.4); L['wheel'] = Look('#6b7074', 0.4, 0.9, angle=35)
L['floor_strip'] = Look('#7d9d96', 0.55, layer='concrete', drop=lambda c, n: n.z < 0.5); L['step'] = Look('#cfd3d5', 0.5, 0.7, layer='metal'); L['door_leaf'] = paint_(TEAL); L['door_frame'] = paint_(TEAL)
L['shelf'] = wood('#a5744a', drop=lambda c, n: n.x > 0.9); L['wainscot'] = wood('#b98a5e', drop=lambda c, n: side(c, n) > 0.9 or n.z < -0.9 or abs(n.y) > 0.9 and abs(c.y) > 3.9); L['heater'] = Look('#8f979b', 0.45, 0.7, drop=lambda c, n: n.x > 0.9 or n.z < -0.9)
L['bench_pad'] = cloth('#3b807b'); L['bench_wood'] = wood('#a5744a', drop=lambda c, n: n.z < -0.9 and c.z < 0.01); L['bench_piping'] = cloth('#f5ecd9', drop=low)
L['curtain'] = cloth('#f0bb82', angle=50, tris=130, drop=caps); L['curtain_rod'] = brass(angle=60); L['grab'] = brass(angle=60); L['strap'] = Look('#9a6a42', 0.7, angle=30)
L['ceiling_lamp'] = glow('#fff0cf', 0.9, angle=70, drop=lambda c, n: n.z > 0.9); L['ceiling_ring'] = brass(angle=40, drop=lambda c, n: n.z > 0.9); L['cab_wall'] = paint_('#f1e4c8', rough=0.55); L['cab_boards'] = wood('#b98a5e'); L['console'] = paint_(TEAL, paint=lambda c, n: dict(hex_='#2b3138', rough=0.4) if n.z > 0.5 else None); L['poster'] = paint_('#fbf6ea', rough=0.7, drop=lambda c, n: n.x < -0.9)
L['ballast'] = Look('#8f867a', 0.95, layer='rock', drop=low); L['sleeper'] = wood('#6e5139', rough=0.85, drop=low, vary=0.08); L['rail_bar'] = Look('#8b7f75', 0.4, 0.85, drop=low, paint=lambda c, n: dict(hex_='#c9ccce', rough=0.2, metal=1.0) if n.z > 0.9 and c.z > 0.21 else None); L['spike'] = Look('#4a4038', 0.7, 0.5, drop=low)
L['plat'] = Look('#b3a898', 0.9, layer='stone', drop=low); L['plat_top'] = Look('#cfc5b4', 0.85, layer='stone'); L['plat_edge'] = Look('#efb04c', 0.7, drop=lambda c, n: n.z < 0.5); L['plat_steps'] = Look('#b3a898', 0.9, layer='concrete', drop=low)
L['post'] = wood('#7d5a3d'); L['roof'] = Look(TEAL, 0.45, 0.1, paint=lambda c, n: dict(hex_='#c69a6a', layer='wood', rough=0.6) if n.z < -0.3 else None); L['roof_seam'] = Look('#3c7571', 0.45, 0.1); L['fascia'] = paint_(CREAM, rough=0.5); L['back_wall'] = Look('#f1e4c8', 0.7, layer='wood'); L['back_low'] = Look(TEAL, 0.6, layer='wood', drop=low)
L['bench'] = wood('#b98a5e', vary=0.07, warm=0.02); L['bench_leg'] = Look('#33393f', 0.5, 0.5); L['name_board'] = paint_('#fbf6ea', rough=0.5); L['name_band'] = paint_(TEAL); L['lamp_post'] = Look('#2f4f50', 0.45, 0.4, angle=50); L['lamp_glass'] = glow('#ffe0a4', 1.0, angle=70)
L['fence'] = wood('#7d5a3d', drop=low); L['pot'] = wood('#a5744a', drop=low); L['bush'] = Look('#4d7646', 0.9, layer='grass', angle=80, each=0.1, drop=low); L['bloom'] = Look('#d2413c', 0.6, angle=60, vary=0.12)
L['bike_frame'] = paint_(TEAL, angle=50); L['bike_floor'] = wood('#a5744a'); L['bike_wheel'] = Look('#6b7074', 0.4, 0.9, angle=35); L['bike_seat'] = Look(ORANGE, 0.55, angle=60); L['bike_back'] = steel(angle=60); L['handle'] = steel(angle=60); L['grip'] = Look('#3a3330', 0.8, angle=50); L['crank'] = steel('#aab0b4', angle=40); L['pedal'] = Look('#3a3330', 0.8)
L['canopy_pole'] = steel(angle=60); L['canopy_a'] = cloth(TEAL, angle=40); L['canopy_b'] = cloth('#f4ead6', angle=40); L['bike_lamp'] = glow('#fff0cf', 1.0, drop=lambda c, n: n.y > 0.9); L['bike_lamp_case'] = brass(angle=40); L['basket'] = Look('#b98a5e', 0.8, layer='fabric', drop=low)
off = dict(train=(0, 0, 0), rail=(6, 0, 0), station=(16, 0, 0), bike=(28, 0, 0))
run(sys.argv[1], sys.argv[2], L, off, dict(train='train', rail='rail', station='station', bike='railbike'), dict(train=0.55, rail=0.2, station=0.6, bike=0.3))
