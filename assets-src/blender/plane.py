"""여객기: 동체, 바퀴, 탑승 계단, 엔진 팬. 사용법: python3 plane.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from villagekit import *

reset()
CREAM, NAVY, ORANGE, SAND = '#f1e7d2', '#23395d', '#e4702f', '#f3bd68'
def hull(c, n):
    """둥근 동체의 줄마다 색을 나눈다. 배는 회색, 옆은 남색과 주황 띠."""
    y, z = c.y, c.z
    if -0.6 < c.x < 1.3 and -6.73 < y < -5.71 and 2.19 < z < 3.99 and math.hypot(c.x, z - 3.05) < 1.42: return dict(hex_='#33291f' if n.z < 0.5 else '#5a4636', rough=0.9)
    if -6.74 < y < -5.71 and c.x > 1.0 and 2.19 < z < 3.99 and (abs(n.y) > 0.7 or abs(n.z) > 0.95): return '#c9c4b6'
    r = math.hypot(c.x, z - axis(y)); a = math.degrees(math.asin(max(-1, min(1, (z - axis(y)) / max(r, 0.01)))))
    if -12.5 < a < -5.5: return dict(hex_=SAND)
    if -20 < a <= -12.5: return dict(hex_=ORANGE)
    if -34 < a <= -20: return dict(hex_=NAVY)
    if a <= -34: return dict(hex_='#d5d1c5')
    return None
BODY = [(-10.46, 2.72), (-10.34, 2.73), (-10.02, 2.77), (-9.45, 2.85), (-8.70, 2.94), (-7.85, 3.01), (-6.95, 3.05), (3.0, 3.05), (4.6, 3.12), (6.2, 3.30), (7.8, 3.54), (9.3, 3.80), (10.25, 3.98), (10.46, 4.02)]
def axis(y):
    for (a, p), (b, q) in zip(BODY, BODY[1:]):
        if a <= y <= b: return p + (q - p) * (y - a) / (b - a)
    return BODY[0][1] if y < 0 else BODY[-1][1]
def inner(limit, k=0.35):
    """살갗 조각에서 바깥을 보는 면만 남긴다."""
    def f(c, n):
        z = c.z - axis(c.y); r = math.hypot(c.x, z); return n.x * c.x + n.z * z < k * r or r < limit
    return f
paint_ = lambda hex_, **k: Look(hex_, k.pop('rough', 0.32), **k)
L = {}
L['fuselage'] = paint_(CREAM, paint=hull, angle=32, planar=0.4)
L['window_ring'] = Look('#c4c9cc', 0.3, 0.9, drop=inner(1.0)); L['window'] = Look('#ffdfa6', 0.12, 0, 0.6, drop=inner(1.0))
L['door_seam'] = Look('#8b9196', 0.4, 0.5, drop=inner(1.0)); L['windshield'] = Look('#16202b', 0.08, 0.2, drop=inner(0.5, 0.1)); L['side_glass'] = Look('#16202b', 0.08, 0.2, drop=inner(0.5, 0.1))
L['open_door'] = paint_(CREAM, paint=lambda c, n: dict(hex_='#c9c4b6', rough=0.6) if n.x < -0.5 else dict(hex_='#16202b', rough=0.1) if math.hypot(c.x, c.z - 3.05) > 1.705 else None)
L['hinge'] = Look('#8d9499', 0.4, 0.8); L['entry_floor'] = Look('#7a5b42', 0.9, layer='fabric')
L['wing'] = paint_('#e6e3da', angle=40, planar=0.4, paint=lambda c, n: dict(hex_=ORANGE) if abs(c.x) > 9.9 else dict(hex_='#b9bfc4', rough=0.25, metal=0.8) if n.y < -0.80 else None)
L['flap'] = paint_('#cfcdc5', angle=70); L['tail_wing'] = paint_('#e6e3da', planar=0.4, paint=lambda c, n: dict(hex_='#b9bfc4', rough=0.25, metal=0.8) if n.y < -0.80 else None)
L['fin_low'] = paint_(CREAM, drop=lambda c, n: abs(n.z) > 0.95); L['fin_navy'] = paint_(NAVY, drop=lambda c, n: abs(n.z) > 0.95); L['fin_line'] = paint_(SAND, drop=lambda c, n: abs(n.z) > 0.95); L['fin_top'] = paint_(ORANGE, drop=lambda c, n: n.z < -0.95)
L['dorsal'] = paint_(CREAM); L['fin_sun'] = Look('#ffcb62', 0.35, 0, 0.25, drop=lambda c, n: abs(n.x) < 0.9)
L['belly'] = paint_('#d5d1c5', angle=50)
L['nacelle'] = paint_(NAVY, angle=50, paint=lambda c, n: dict(hex_='#2b2d30', rough=0.7, metal=0.4) if n.x * c.x + n.y * c.y < 0 or (n.z > 0.9 and math.hypot(c.x, c.y) < 0.6) else None)
L['nacelle_lip'] = Look('#dfe2e4', 0.16, 1.0, angle=70, drop=lambda c, n: n.z < -0.9); L['exhaust'] = Look('#77736e', 0.4, 0.9, angle=60, drop=lambda c, n: n.z > 0.9)
L['pylon'] = paint_('#d9d6cc'); L['fan_blades'] = Look('#9aa1a7', 0.3, 0.95, planar=2); L['spinner'] = Look('#d9d7d0', 0.35, 0.3, angle=60, drop=lambda c, n: n.z < -0.9); L['spinner_mark'] = Look(ORANGE, 0.4)
L['lamp_tip'] = Look('#fff0d2', 0.2, 0, 1.0); L['beacon'] = Look('#ff5a36', 0.2, 0, 1.0, angle=70, drop=lambda c, n: n.z < -0.9); L['antenna'] = paint_('#cfcdc5'); L['land_lamp'] = Look('#fff3da', 0.1, 0, 0.8)
for k in ('main', 'nose'): L[f'{k}_tire'] = Look('#26262a', 0.85, layer='asphalt', angle=50); L[f'{k}_hub'] = Look('#cfd2d4', 0.3, 0.9, angle=45, drop=lambda c, n: abs(n.z) < 0.2)
L['strut'] = Look('#c3c7ca', 0.3, 0.9, angle=50); L['gear_door'] = paint_('#d5d1c5')
L['steps'] = Look('#dedacf', 0.6, 0.2, layer='metal'); L['stair_tread'] = Look(ORANGE, 0.75, drop=lambda c, n: n.z < -0.5 or abs(n.y) > 0.5); L['stair_side'] = paint_(NAVY, rough=0.45); L['stair_rail'] = Look('#cfd2d4', 0.28, 1.0, angle=50); L['stair_base'] = Look('#3a4046', 0.6, 0.4); L['cart_wheel'] = Look('#26262a', 0.85, layer='asphalt', angle=40)
zero = (0, 0, 0); G = assemble(sys.argv[1], L, dict(plane=zero, fan=zero, gear=zero, stairs=zero))
names = dict(plane='plane', gear='plane-gear', stairs='plane-stairs', fan='plane-fan')
for o in G.values(): o.hide_render = True
for k, o in G.items(): o.hide_render = False; bake([o], 0.8 if k == 'plane' else 0.3, 48); o.hide_render = True
for k, o in G.items(): o.hide_render = False; o.name = names[k]
nodes = [dict(name='plane', object=G['plane']), dict(name='plane-gear', object=G['gear']), dict(name='plane-stairs', object=G['stairs']), dict(name='plane-fan', object=G['fan'], at=[3.55, 1.27, 3.25])]
export(sys.argv[2], nodes)
