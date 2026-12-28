"""케이블카: 캐빈, 지주, 승강장. 사용법: python3 cablecar.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vehiclekit import *

reset()
CREAM, NAVY, ORANGE, TEAL = '#f3eada', '#223a5c', '#e2702f', '#4e7d84'
wood = lambda hex_, **k: Look(hex_, k.pop('rough', 0.6), layer='wood', **k)
paint_ = lambda hex_, **k: Look(hex_, k.pop('rough', 0.35), **k)
glow = lambda hex_, g, **k: Look(hex_, 0.15, 0, g, **k)
steel = lambda hex_='#cfd3d5', **k: Look(hex_, k.pop('rough', 0.3), 0.9, **k)
low = lambda c, n: n.z < -0.9
def body(c, n):
    """안쪽 면은 밝은 회색."""
    r = max(abs(c.x), abs(c.y)); d = n.x * c.x + n.y * c.y
    if d < -0.05 or (n.z < -0.5 and c.z > 2.0): return dict(hex_='#e9e1d0', rough=0.6)
    if n.z > 0.9 and c.z < 0.1: return dict(hex_='#6b5442', rough=0.8)
    return None
L = {}
L['body_low'] = paint_(ORANGE, angle=35, planar=0.6, paint=body, drop=lambda c, n: n.z > 0.9 and c.z > 0.6); L['body_up'] = paint_(CREAM, angle=35, planar=0.6, paint=body, drop=lambda c, n: n.z < -0.9 and c.z < 0.7)
L['belt'] = paint_(NAVY, angle=35); L['win_trim'] = steel('#d5d9db', angle=30); L['door'] = steel(angle=30); L['floor'] = Look('#6b5442', 0.8, layer='concrete', drop=lambda c, n: n.z < 0.5)
L['seat'] = Look('#2c4c6c', 0.85, layer='fabric', angle=60); L['seat_box'] = paint_(CREAM, rough=0.5, drop=low); L['rail'] = steel(angle=60); L['lamp'] = glow('#fff0cf', 0.9, drop=lambda c, n: n.z > 0.9); L['roof_cap'] = paint_(NAVY, angle=35, drop=low); L['hanger'] = paint_('#d9dcdc', angle=30); L['grip'] = Look('#3a4046', 0.5, 0.5, angle=50)
L['foot'] = Look('#a59a8c', 0.9, layer='concrete', drop=low); L['shaft'] = paint_(CREAM, angle=50, drop=low); L['shaft_band'] = paint_(ORANGE, angle=50); L['arm'] = paint_(NAVY); L['sheave'] = Look('#3a4046', 0.6, 0.3, angle=40); L['ladder'] = steel('#aab0b4', drop=lambda c, n: abs(n.x) > 0.9 and abs(c.x) < 0.172 and abs(c.x) > 0.168); L['top_lamp'] = glow('#ff6238', 1.0, angle=80)
L['base'] = Look('#a59a8c', 0.9, layer='stone', drop=low); L['floor_boards'] = wood('#b18c66', drop=low); L['lane'] = Look('#e0b45a', 0.7, drop=lambda c, n: n.z < 0.5); L['steps'] = Look('#a59a8c', 0.9, layer='concrete', drop=low); L['posts'] = wood('#7d5a3d'); L['truss'] = wood('#7d5a3d')
L['roof'] = Look(CREAM, 0.5, angle=50, planar=0.5, paint=lambda c, n: dict(hex_='#bd9063', layer='wood', rough=0.6) if n.z < -0.3 else None, drop=lambda c, n: abs(n.y) > 0.9); L['roof_edge'] = paint_(ORANGE, angle=50, planar=0.5)
L['back_wall'] = Look('#f1e4c8', 0.7, layer='wood'); L['back_low'] = Look(TEAL, 0.6, layer='wood', drop=low); L['side_rail'] = wood('#a5744a')
L['bull_rim'] = paint_(ORANGE, angle=40); L['bull_spoke'] = paint_(CREAM, angle=40); L['drive'] = paint_(NAVY, rough=0.45, angle=40); L['rope'] = Look('#3f4246', 0.5, 0.6, angle=80); L['ceiling_lamp'] = glow('#ffe0a4', 1.0, angle=70); L['lamp_cap'] = paint_(NAVY, angle=50); L['sign'] = paint_(NAVY); L['panel'] = paint_('#e6dfd0', drop=low); L['panel_lamp'] = glow('#7fe0a8', 0.9); L['bench'] = wood('#b98a5e')
off = dict(cabin=(0, 0, 3.75), tower=(6, 0, 0), station=(16, 0, 0))
run(sys.argv[1], sys.argv[2], L, off, dict(cabin='cable-cabin', tower='cable-tower', station='cable-station'), dict(cabin=0.4, tower=0.5, station=0.8))
