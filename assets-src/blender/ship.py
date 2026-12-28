"""작은 여객선: 배, 옆문 둘, 빈 깃발. 사용법: python3 ship.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vehiclekit import *

reset()
WHITE, NAVY, ORANGE, SAND = '#f1ede2', '#223a5c', '#e2702f', '#f3bd68'
def hull(c, n):
    if n.z > 0.95 and c.z > 1.85: return dict(hex_='#b98f64', rough=0.7, layer='wood')
    if c.z < 0.62: return dict(hex_=NAVY, rough=0.45)
    if c.z < 0.88: return dict(hex_=ORANGE)
    return None
paint_ = lambda hex_, **k: Look(hex_, k.pop('rough', 0.38), **k)
steel = lambda **k: Look('#d3d7da', k.pop('rough', 0.28), 0.95, **k)
glow = lambda hex_, g, **k: Look(hex_, 0.15, 0, g, **k)
low = lambda c, n: n.z < -0.9
L = {}
L['hull'] = paint_(WHITE, paint=hull, angle=40, planar=0.8, drop=low); L['bulwark'] = paint_(WHITE, angle=40, planar=0.8, drop=lambda c, n: abs(n.z) > 0.9); L['cap'] = Look('#a5744a', 0.5, layer='wood', angle=50, drop=lambda c, n: n.z < -0.9 and False)
L['rail_post'] = paint_(WHITE, drop=lambda c, n: abs(n.z) > 0.9); L['rail'] = steel(angle=60)
L['port_ring'] = Look('#d7b765', 0.3, 0.9, angle=40, drop=lambda c, n: n.x < -0.5 or n.x < 0.5 and math.hypot(c.y, c.z) > 0.2 and False); L['port_glass'] = glow('#ffdfa6', 0.6, drop=lambda c, n: n.x < 0.5)
L['house'] = paint_(WHITE, angle=40, drop=lambda c, n: abs(n.z) > 0.9); L['house_base'] = paint_(NAVY, angle=40, drop=low); L['roof1'] = paint_('#d9cdb6', rough=0.7, angle=40, paint=lambda c, n: WHITE if n.z < 0.5 else None); L['roof1_edge'] = paint_(ORANGE, angle=40)
L['win_frame'] = Look('#b9bfc3', 0.35, 0.8, drop=lambda c, n: abs(c.x) > 3.3 and side(c, n) < -0.9 or abs(c.x) < 3.3 and n.y > 0.9); L['win_glass'] = glow('#ffdc9e', 0.55, drop=lambda c, n: abs(c.x) > 3.3 and side(c, n) < -0.9 or abs(c.x) < 3.3 and n.y > 0.9)
L['door'] = Look('#a5744a', 0.5, layer='wood', drop=lambda c, n: n.y > 0.5); L['door_trim'] = Look('#d7b765', 0.3, 0.9, drop=lambda c, n: n.y > 0.5); L['door_glass'] = glow('#ffdc9e', 0.6, drop=lambda c, n: n.y > -0.5); L['door_frame'] = paint_('#f7f3ea', drop=lambda c, n: n.y > 0.5); L['wall_lamp'] = glow('#ffe0a4', 1.0, angle=70)
L['bridge'] = paint_(WHITE, angle=35, drop=lambda c, n: abs(n.z) > 0.95); L['bridge_glass'] = Look('#1f2c3b', 0.1, 0.1, 0.12, drop=lambda c, n: abs(c.x) < 2.75 and abs(n.x) > 0.9 and abs(c.x) > 2.6 or abs(c.x) < 2.6 and n.y > 0.5)
L['bridge_roof'] = paint_(WHITE, angle=40); L['bridge_edge'] = paint_(ORANGE, angle=40)
L['mast'] = paint_(WHITE, angle=50); L['mast_lamp'] = glow('#fff0cf', 1.0, angle=80)
def fun(c, n):
    if c.z > 7.24: return dict(hex_='#2a2d31', rough=0.6)
L['funnel'] = paint_(NAVY, angle=50, planar=0.8, paint=fun, drop=low); L['funnel_sun'] = Look('#ffcb62', 0.4, 0, 0.2, drop=lambda c, n: abs(n.x) < 0.9)
for k, col in (('sand', SAND), ('orange', ORANGE)): L[f'funnel_{k}'] = paint_(col, angle=50, drop=lambda c, n: abs(n.z) > 0.9)
L['upper_rail'] = steel(angle=60); L['lifeboat'] = paint_(ORANGE, angle=50, planar=0.8); L['cradle'] = Look('#aab0b4', 0.5, 0.6, drop=low)
L['aft_stair'] = Look('#cfd3d5', 0.5, 0.5, layer='metal'); L['flag_pole'] = Look('#a5744a', 0.5, angle=60)
L['bench_seat'] = Look('#b98a5e', 0.5, layer='wood', vary=0.07, warm=0.03); L['bench_leg'] = Look(WHITE, 0.4, 0.2); L['bollard'] = Look(NAVY, 0.45, 0.3, angle=50, drop=low)
L['buoy_ring'] = Look(ORANGE, 0.55, angle=70, drop=lambda c, n: n.y > 0.9, paint=lambda c, n: '#f7f1e4' if int((math.degrees(math.atan2(c.z, c.x)) + 375) // 30) % 3 == 0 else None)
L['planks'] = Look('#6b4a30', 0.8, drop=lambda c, n: n.z < 0.5); L['wire'] = Look('#2b2c2f', 0.7, angle=80); L['bulb'] = glow('#ffd890', 1.0, angle=80); L['light_post'] = paint_(WHITE, angle=60)
for k in ('gate_l', 'gate_r'): L[k + '_panel'] = paint_(WHITE)
L['flag_cloth'] = Look('#fbf6ea', 0.85, layer='fabric', angle=60)
zero = (0, 0, 0)
run(sys.argv[1], sys.argv[2], L, dict(ship=zero, gate_l=zero, gate_r=zero, flag=zero), dict(ship='ship', gate_l='ship-gate-l', gate_r='ship-gate-r', flag='ship-flag'), dict(ship=0.9, gate_l=0.2, gate_r=0.2, flag=0.3),
    at=dict(gate_l=[4.4, 1.9, 4.35], gate_r=[-4.4, 1.9, 4.35], flag=[0, 4.45, -17.10]))
