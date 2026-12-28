"""작은 여객선(배, 옆문 두 개, 빈 깃발)을 3D Builds 파일로 쓴다. 뱃머리가 -Y, 물에 뜨는 선이 z=0."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../plane'))
from vkit import *
D = Design(sys.argv[1], '새해 여객선', '길이 34 m, 폭 9 m. 앞 갑판이 넓고 평평하다. 민간 여객용이다.')
D.group('ship')
DECK = 1.90
TOP = [(0, -17.0), (0.80, -16.35), (1.80, -15.25), (2.78, -13.65), (3.56, -11.70), (4.10, -9.45), (4.40, -7.0), (4.50, -4.0), (4.50, 12.0), (4.34, 14.5), (3.85, 16.2), (2.55, 16.95)]
MID = [(0, -16.2), (0.52, -15.60), (1.32, -14.60), (2.25, -13.10), (3.14, -11.25), (3.82, -9.15), (4.22, -6.85), (4.38, -3.9), (4.40, 12.0), (4.22, 14.4), (3.72, 16.05), (2.45, 16.75)]
LOW = [(0, -14.6), (0.28, -14.0), (0.85, -13.0), (1.60, -11.75), (2.38, -10.2), (3.05, -8.45), (3.50, -6.5), (3.72, -3.7), (3.75, 11.5), (3.52, 13.6), (3.05, 15.0), (1.95, 15.5)]
LEVELS = [(-1.0, LOW), (0.95, MID), (DECK, [(lerp(a, c, 0.72), lerp(b, d, 0.72)) for (a, b), (c, d) in zip(MID, TOP)]), (2.38, TOP)]
def half(z):
    for (z0, p), (z1, q) in zip(LEVELS, LEVELS[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0); t = t ** 0.75 if z0 < 0 else t
            return [(lerp(a, c, t), lerp(b, d, t)) for (a, b), (c, d) in zip(p, q)]
def loop(pts_): return [[x, y] for x, y in pts_] + [[-x, y] for x, y in reversed(pts_[1:])]
def inset(poly, d):
    """바깥 윤곽을 안쪽으로 d만큼 줄인다."""
    out = []; m = len(poly)
    for i in range(m):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % m]
        e1 = norm([b[0] - a[0], b[1] - a[1]]); e2 = norm([c[0] - b[0], c[1] - b[1]]); n1, n2 = [-e1[1], e1[0]], [-e2[1], e2[0]]
        k = 1 + n1[0] * n2[0] + n1[1] * n2[1]; out.append([b[0] + d * (n1[0] + n2[0]) / k, b[1] + d * (n1[1] + n2[1]) / k])
    return out
flat = lambda poly, z: [[x, y, z] for x, y in poly]
def width(z, y):
    h = half(z)
    for (a, p), (b, q) in zip(h, h[1:]):
        if p <= y <= q: return lerp(a, b, (y - p) / (q - p))
b = D.part('hull', 'Hull', '#f4f0e6', STEEL, 'cut then weld then coat').note('선체: 아래는 남색, 그 위 주황 띠, 위는 흰색. 윗면이 갑판이다.')
skin(b, [flat(loop(half(z)), z) for z in (-1.0, -0.2, 0.62, 0.88, DECK)], (0, 0, 1)); D.put('hull')
GY0, GY1 = -4.35, -2.95      # 배 옆문
outer, inner = loop(half(2.38)), inset(loop(half(2.38)), 0.13)
deck_out, deck_in = loop(half(DECK)), inset(loop(half(DECK)), 0.13)
b = D.part('bulwark', 'Bulwark', '#f4f0e6', STEEL, 'cut then weld then coat').note('갑판 둘레의 낮은 벽. 양옆에 배에 오르는 문 자리가 비어 있다.')
skin(b, [flat(deck_out, DECK - 0.02), flat(outer, 2.38)], (0, 0, 1)); skin(b, [flat(deck_in, DECK - 0.03), flat(inner, 2.381)], (0, 0, 1), cut=True); b.cutbox(-6, 6, GY0, GY1, 1.85, 2.5); D.put('bulwark')
b = D.part('cap', 'Rail cap', '#a87648', WOOD, 'saw then grind').note('낮은 벽 위의 나무 덮개.')
b.prism(inset(outer, -0.03), 'xy', 2.375, 0.045, holes=f'polygon({pts(inset(outer, 0.17))})'); b.cutbox(-6, 6, GY0, GY1, 2.3, 2.5); D.put('cap')
# 난간
line = inset(outer, 0.065)
def walk(poly, step):
    """닫힌 줄을 따라 고르게 찍은 점."""
    out = []; left = 0.0
    for a, c in zip(poly, poly[1:] + poly[:1]):
        L = math.dist(a, c); t = left
        while t < L: out.append([lerp(a[0], c[0], t / L), lerp(a[1], c[1], t / L)]); t += step
        left = t - L
    return out
b = D.part('rail_post', 'Rail posts', '#f4f0e6', STEEL, 'cut then weld').note('난간 기둥: 갑판에서 0.92 m 높이.')
for x, y in walk(line, 1.42):
    if GY0 - 0.35 < y < GY1 + 0.35: continue
    b.box(x - 0.022, x + 0.022, y - 0.022, y + 0.022, 2.40, 2.81)
for sx in (-1, 1):
    for y in (GY0 - 0.04, GY1 + 0.04): x = sx * (width(2.38, y) - 0.065); b.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 1.9, 2.84)
D.put('rail_post')
b = D.part('rail', 'Hand rail', '#d9dcde', STEEL, 'bend then weld').note('난간 손잡이와 가운데 줄: 뱃머리를 도는 것과 뒤쪽을 도는 것.')
front = [p for p in line if p[1] < GY0]; k0 = min(range(len(front)), key=lambda i: front[i][1])
xf = width(2.38, GY0) - 0.065; xb = width(2.38, GY1) - 0.065
right = [p for p in line if p[1] < GY0 and p[0] >= -0.001]; right.sort(key=lambda p: -p[1])
fore = [[xf, GY0]] + right + [[-x, y] for x, y in reversed(right[:-1])] + [[-xf, GY0]]
rear = [p for p in line if p[1] > GY1 and p[0] > 0]; rear.sort(key=lambda p: p[1] - p[0] * 0.01)
aft = [[xb, GY1]] + rear + [[-x, y] for x, y in reversed(rear)] + [[-xb, GY1]]
for z, r in ((2.82, 0.030), (2.61, 0.014)):
    for path in (fore, aft): b.sweep([[x, y, z] for x, y in path], ngon(r, 5) if r > 0.02 else SQ(r))
D.put('rail')
# 둥근 창
b = D.part('port_ring', 'Porthole ring', '#cfd2d4', '"Brass" (density: 8500 kg/m3)', 'cast').note('둥근 창의 놋쇠 테.'); frame2(b, ngon(0.235, 12), ngon(0.165, 12), 'yz', -0.05, 0.075)
b = D.part('port_glass', 'Porthole glass', '#ffe3ae', GLASS, 'cut').note('둥근 창: 밤에 빛난다.'); b.prism(ngon(0.18, 12), 'yz', -0.05, 0.060)
for i in range(13):
    y = -6.6 + 1.65 * i; x = width(1.40, y); a = math.atan2(width(1.41, y) - width(1.39, y), 0.02); t = math.atan2(-(width(1.40, y + 0.1) - width(1.40, y - 0.1)), 0.2)
    nx = norm([math.cos(t) * math.cos(a), math.sin(t) * math.cos(a), -math.sin(a)])
    for part in ('port_ring', 'port_glass'):
        z = norm(cross(nx, [-math.sin(t), math.cos(t), 0]))
        D.put(part, (x, y, 1.40), z, nx); D.put(part, (-x, y, 1.40), (-z[0], z[1], z[2]), (-nx[0], nx[1], nx[2]))

# 선실
C0, C1, CW, CH = -1.5, 11.6, 3.5, 4.40
def house(w, y0, y1, r): return pill(2 * w, y1 - y0, 3, 0, (y0 + y1) / 2, r)
b = D.part('house', 'Deck house', '#f4f0e6', STEEL, 'cut then weld then coat').note('선실: 앞 모서리가 둥글다.'); b.prism(house(CW, C0, C1, 0.55), 'xy', DECK - 0.02, CH - DECK + 0.02); D.put('house')
b = D.part('house_base', 'House base', '#23395d', STEEL, 'cut then coat').note('선실 아래쪽 남색 띠.'); b.prism(house(CW + 0.02, C0 - 0.02, C1 + 0.02, 0.56), 'xy', DECK, 0.34); D.put('house_base')
b = D.part('roof1', 'Upper deck', '#efe6d2', STEEL, 'cut then weld then coat').note('선실 지붕이자 윗갑판.'); b.prism(house(CW + 0.28, C0 - 0.45, C1 + 0.6, 0.7), 'xy', CH, 0.13); D.put('roof1')
b = D.part('roof1_edge', 'Deck edge stripe', '#e4702f', STEEL, 'cut then coat').note('윗갑판 가장자리의 주황 띠.'); b.prism(house(CW + 0.31, C0 - 0.48, C1 + 0.63, 0.72), 'xy', CH + 0.03, 0.07); D.put('roof1_edge')
b = D.part('win_frame', 'Window frames', '#aab0b4', ALU, 'machine').note('선실의 큰 창 틀.'); b2 = D.part('win_glass', 'Cabin windows', '#ffe0a6', GLASS, 'cut').note('선실 창: 밤에 따뜻하게 빛난다.')
for i in range(7):
    y = -0.05 + 1.78 * i; o, q = pill(1.42, 1.02, 2, y, 3.28, 0.16), pill(1.30, 0.90, 2, y, 3.28, 0.12)
    for x in (-CW - 0.03, CW - 0.03): b.prism(o, 'yz', x, 0.06)
    for x in (-CW - 0.042, CW - 0.042): b2.prism(q, 'yz', x, 0.084)
for x in (-2.05, 2.05): b.prism(pill(1.62, 1.02, 2, x, 3.28, 0.16), 'xz', -C0 - 0.02, 0.05); b2.prism(pill(1.50, 0.90, 2, x, 3.28, 0.12), 'xz', -C0 - 0.02, 0.062)
D.put('win_frame'); D.put('win_glass')
b = D.part('door', 'Cabin door', '#a87648', WOOD, 'saw then grind').note('선실 앞 가운데의 나무 문. 닫혀 있다.')
b.box(-0.55, -0.01, C0 - 0.05, C0 + 0.05, DECK + 0.02, 3.95, chamfer=0.012, edges='front'); b.box(0.01, 0.55, C0 - 0.05, C0 + 0.05, DECK + 0.02, 3.95, chamfer=0.012, edges='front'); D.put('door')
b = D.part('door_trim', 'Door trim', '#d8b45c', '"Brass" (density: 8500 kg/m3)', 'cast').note('문의 둥근 창 테와 손잡이.')
for x in (-0.28, 0.28): frame2(b, ngon(0.17, 10, 0, x, 3.38), ngon(0.125, 10, 0, x, 3.38), 'xz', -C0 + 0.045, 0.03); b.box(x * 0.2 - 0.012, x * 0.2 + 0.012, C0 - 0.10, C0 - 0.05, 2.75, 3.0)
D.put('door_trim')
b = D.part('door_glass', 'Door glass', '#ffe0a6', GLASS, 'cut').note('문의 둥근 창.')
for x in (-0.28, 0.28): b.prism(ngon(0.13, 10, 0, x, 3.38), 'xz', -C0 + 0.045, 0.012)
D.put('door_glass')
b = D.part('door_frame', 'Door frame', '#f7f3ea', STEEL, 'cut').note('문틀.')
b.box(-0.68, -0.56, C0 - 0.08, C0 + 0.02, DECK, 4.08); b.box(0.56, 0.68, C0 - 0.08, C0 + 0.02, DECK, 4.08); b.box(-0.68, 0.68, C0 - 0.08, C0 + 0.02, 3.96, 4.08); D.put('door_frame')
b = D.part('wall_lamp', 'Wall lamps', '#ffe2a8', GLASS, 'mold').note('문 양옆 벽등.'); b.lathe([(0.03, -0.14), (0.075, -0.08), (0.075, 0.08), (0.03, 0.13)], 8)
for x in (-0.92, 0.92): D.put('wall_lamp', (x, C0 - 0.10, 3.55))
# 조타실
Z2 = CH + 0.13
b = D.part('bridge', 'Bridge', '#f4f0e6', STEEL, 'cut then weld then coat').note('조타실: 앞창이 앞으로 기울었다.')
BR = [(0.55, Z2), (0.40, 5.25), (0.02, 6.50), (0.02, 6.72), (5.6, 6.72), (5.6, Z2)]
soft(b, BR, -2.75, 2.75, 0.22, 0.05); D.put('bridge')
b = D.part('bridge_glass', 'Bridge windows', '#23303e', GLASS, 'cut').note('조타실 앞과 옆의 어두운 창.')
tilt = norm([0, 0.02 - 0.40, 6.50 - 5.25]); out_ = cross([1, 0, 0], tilt)
b.raw(f'  frame pane = place(origin: {pt([0, 0.21, 5.875])}, z: {unit(mul(out_, 1) if out_[1] < 0 else mul(out_, -1))}, x: [1, 0, 0])')
b.raw('  sketch pane_plan on pane {\n' + '\n'.join(f'    g{i} = polygon({pts(pill(0.92, 0.92, 2, x, 0.0, 0.08))})' for i, x in enumerate((-1.96, -0.98, 0, 0.98, 1.96))) + '\n    outline = g0 + g1 + g2 + g3 + g4\n  }\n' + f'  panes = extrude(pane_plan, {n(0.05)}, both: true)')
for x in (-2.785, 2.715):
    for y in (1.25, 2.45, 3.65, 4.80): b.prism(pill(1.02, 0.86, 2, y, 5.88, 0.08), 'yz', x, 0.07)
D.put('bridge_glass')
b = D.part('bridge_roof', 'Bridge roof', '#efe6d2', STEEL, 'cut then weld then coat').note('조타실 지붕과 챙.'); b.prism(pill(6.1, 6.55, 2, 0, 2.78, 0.35), 'xy', 6.70, 0.13); D.put('bridge_roof')
b = D.part('bridge_edge', 'Roof stripe', '#e4702f', STEEL, 'cut then coat').note('조타실 지붕의 주황 띠.'); b.prism(pill(6.15, 6.60, 2, 0, 2.78, 0.36), 'xy', 6.73, 0.06); D.put('bridge_edge')
b = D.part('mast', 'Mast', '#f4f0e6', STEEL, 'cut then weld').note('조타실 위 돛대와 가로대, 레이더 막대.')
b.beam([0, 3.6, 6.8], [0, 4.0, 9.6], ngon(0.085, 7)); b.beam([0, 5.0, 6.8], [0, 3.95, 9.0], ngon(0.045, 5)); b.box(-1.1, 1.1, 3.80, 3.88, 8.45, 8.52); b.box(-0.75, 0.75, 3.30, 3.46, 7.75, 7.86, chamfer=0.03); b.box(-0.10, 0.10, 3.28, 3.80, 7.60, 7.74); D.put('mast')
b = D.part('mast_lamp', 'Mast lamps', '#fff0cf', GLASS, 'mold').note('돛대 등.'); b.lathe([(0.05, -0.08), (0.09, 0), (0.05, 0.09)], 8); D.put('mast_lamp', (0, 4.02, 9.68)); D.put('mast_lamp', (-1.05, 3.84, 8.62)); D.put('mast_lamp', (1.05, 3.84, 8.62))
# 굴뚝
def oval(z, y, rx, ry, k=14): return [[rx * math.cos(2 * math.pi * i / k), y + ry * math.sin(2 * math.pi * i / k), z] for i in range(k)]
FUN = [(Z2, 8.60, 0.95, 1.45), (7.25, 9.00, 0.84, 1.24), (7.60, 9.05, 0.86, 1.27)]
b = D.part('funnel', 'Funnel', '#23395d', STEEL, 'form then weld then coat').note('굴뚝: 남색 바탕, 검은 테.'); skin(b, [oval(*w) for w in FUN], (0, 0, 1)); skin(b, [oval(7.35, 9.02, 0.72, 1.12), oval(7.61, 9.05, 0.76, 1.17)], (0, 0, 1), cut=True); D.put('funnel')
def fun_at(z, g): t = (z - Z2) / (7.25 - Z2); return oval(z, lerp(8.60, 9.00, t), lerp(0.95, 0.84, t) + g, lerp(1.45, 1.24, t) + g)
for name, z0, z1, col in (('funnel_sand', 5.95, 6.25, '#f3bd68'), ('funnel_orange', 6.25, 6.65, '#e4702f')):
    b = D.part(name, 'Funnel band', col, STEEL, 'form then coat').note('굴뚝의 색 띠.'); skin(b, [fun_at(z0, 0.012), fun_at(z1, 0.012)], (0, 0, 1)); D.put(name)
b = D.part('funnel_sun', 'Sun disc', '#ffc45c', STEEL, 'cut then coat').note('굴뚝 양옆의 둥근 해 그림.'); b.prism(ngon(0.36, 16, 0, 8.72, 5.38), 'yz', -0.955, 1.91); D.put('funnel_sun')
# 윗갑판 난간
b = D.part('upper_rail', 'Upper rail', '#d9dcde', STEEL, 'bend then weld').note('윗갑판 난간.')
U = [[-3.0, 0.4], [-3.55, 0.9], [-3.55, 11.8], [3.55, 11.8], [3.55, 0.9], [3.0, 0.4]]
for z, r in ((5.32, 0.024), (4.95, 0.013)): b.sweep([[x, y, z] for x, y in U], SQ(r))
for x, y in [(sx * 3.55, 0.9 + 1.82 * i) for sx in (-1, 1) for i in range(7)] + [(x, 11.8) for x in (-1.78, 0, 1.78)] + [(-3.0, 0.4), (3.0, 0.4)]: b.box(x - 0.018, x + 0.018, y - 0.018, y + 0.018, Z2 - 0.02, 5.32)
D.put('upper_rail')
# 구명정
b = D.part('lifeboat', 'Rescue boat', '#e4702f', '"Fiberglass" (density: 1850 kg/m3)', 'layup').note('윗갑판의 작은 구명정: 주황색 덮개.')
def pod(y, w, z0, z1): return [[w * c, y, lerp(z0, z1, 0.5) + (z1 - z0) / 2 * s] for c, s in ((0, -1), (0.6, -0.8), (0.95, -0.25), (1, 0.05), (0.8, 0.62), (0.4, 0.95), (-0.4, 0.95), (-0.8, 0.62), (-1, 0.05), (-0.95, -0.25), (-0.6, -0.8))]
skin(b, [pod(-1.7, 0.10, 0.45, 0.75), pod(-1.35, 0.38, 0.18, 0.92), pod(-0.7, 0.55, 0.02, 1.0), pod(0.9, 0.55, 0.02, 1.0), pod(1.45, 0.42, 0.12, 0.92), pod(1.65, 0.18, 0.35, 0.75)], (0, 1, 0))
for s in (-1, 1): D.put('lifeboat', (s * 2.75, 8.8, Z2 + 0.22))
b = D.part('cradle', 'Boat cradle', '#aab0b4', STEEL, 'cut then weld').note('구명정 받침대.')
for sx in (-1, 1):
    for y in (8.0, 9.6): b.box(sx * 2.75 - 0.42, sx * 2.75 + 0.42, y - 0.04, y + 0.04, Z2 - 0.02, Z2 + 0.34)
D.put('cradle')
# 뒤쪽 계단과 깃대
b = D.part('aft_stair', 'Aft stairs', '#d9dcde', STEEL, 'cut then weld').note('뒤 갑판에서 윗갑판으로 오르는 계단.')
saw = []
for i in range(11): saw += [[15.1 - 0.27 * i, DECK + 0.24 * i], [15.1 - 0.27 * i, DECK + 0.24 * (i + 1)]]
b.prism(saw + [[12.13, 4.30], [14.95, DECK]], 'yz', -2.9, 0.9)
D.put('aft_stair')
b = D.part('flag_pole', 'Flag poles', '#a87648', WOOD, 'turn').note('뒤 깃대와 뱃머리 기둥.'); b.beam([0, 16.72, 2.3], [0, 17.15, 5.1], ngon(0.040, 6)); b.beam([0, -16.45, 2.35], [0, -16.55, 5.6], ngon(0.050, 6)); D.put('flag_pole')
# 갑판 위
b = D.part('bench_seat', 'Deck bench', '#b98a5c', WOOD, 'saw then grind').note('나란히 앉는 긴 의자 둘: 폭 2.0, 앉는 높이 0.42. 뱃머리를 바라본다.')
BY = -5.6
for cx in (-1.75, 1.75):
    for i in range(4): b.box(cx - 1.0, cx + 1.0, BY - 0.25 + 0.125 * i, BY - 0.25 + 0.125 * i + 0.108, DECK + 0.385, DECK + 0.42)
    for i in range(3): z = DECK + 0.52 + 0.125 * i; y = BY + 0.225 + 0.033 * i; b.prism([[y, z], [y + 0.028, z], [y + 0.052, z + 0.105], [y + 0.024, z + 0.105]], 'yz', cx - 1.0, 2.0)
D.put('bench_seat')
b = D.part('bench_leg', 'Bench legs', '#f4f0e6', IRON, 'cast').note('의자 다리와 팔걸이.')
for cx in (-1.75, 1.75):
    for x in (cx - 0.92, cx, cx + 0.92):
        b.prism([[BY - 0.24, DECK + 0.385], [BY + 0.20, DECK + 0.385], [BY + 0.34, DECK + 0.89], [BY + 0.39, DECK + 0.89], [BY + 0.255, DECK + 0.36], [BY + 0.27, DECK], [BY + 0.21, DECK], [BY + 0.16, DECK + 0.32], [BY - 0.16, DECK + 0.32], [BY - 0.21, DECK], [BY - 0.27, DECK]], 'yz', x - 0.025, 0.05)
D.put('bench_leg')
b = D.part('bollard', 'Bollards', '#23395d', IRON, 'cast').note('밧줄을 매는 짧은 기둥 두 쌍.')
for x, y in ((3.15, -10.9), (2.75, -12.0)):
    for s in (-1, 1): b.lathe([(0.11, 0.0), (0.09, 0.05), (0.09, 0.28), (0.135, 0.31), (0.135, 0.36), (0.06, 0.39)], 8, (s * x, y, DECK))
D.put('bollard')
b = D.part('buoy_ring', 'Life rings', '#e4702f', FOAM, 'mold').note('선실 앞벽과 난간의 구명 튜브.'); skin(b, [[[r * math.cos(2 * math.pi * k / 12), y, r * math.sin(2 * math.pi * k / 12)] for k in range(12)] for r, y in ((0.27, 0.0), (0.325, -0.025), (0.325, -0.065), (0.27, -0.09))], (0, -1, 0)); skin(b, [[[r * math.cos(2 * math.pi * k / 12), y, r * math.sin(2 * math.pi * k / 12)] for k in range(12)] for r, y in ((0.23, 0.001), (0.175, -0.03), (0.175, -0.06), (0.23, -0.091))], (0, -1, 0), cut=True)
for x in (-1.0, 1.0): D.put('buoy_ring', (x, C0 - 0.005, 2.66))
b = D.part('planks', 'Deck seams', '#6e4a2e', RUBBER, 'cut').note('갑판 널 사이의 줄.')
for i in range(-8, 9):
    x = i * 0.46 + 0.23 if i >= 0 else i * 0.46 + 0.23
    y0 = next(y for y in [-16.6 + 0.05 * k for k in range(400)] if width(DECK, y) - 0.15 > abs(x)); b.box(x - 0.008, x + 0.008, y0, C0 + 0.1, DECK - 0.01, DECK + 0.004)
D.put('planks')
# 전구 줄
b = D.part('wire', 'Light wires', '#2b2c2f', RUBBER, 'cut').note('갑판 위로 늘어진 전구 줄.')
bulbs = []
bow, tl, tr = [0, -16.55, 5.55], [-3.0, -0.35, 6.66], [3.0, -0.35, 6.66]; pl, pr = [-3.98, -9.2, 5.0], [3.98, -9.2, 5.0]
for a, c, d, k in ((bow, tl, 0.85, 14), (bow, tr, 0.85, 14), (tl, pl, 0.40, 8), (tr, pr, 0.40, 8), (pl, bow, 0.40, 8), (pr, bow, 0.40, 8)):
    path = sag(a, c, d, k); b.sweep(path, SQ(0.008)); bulbs += [[x, y, z - 0.055] for x, y, z in path[1:-1]]
D.put('wire')
b = D.part('bulb', 'Bulb', '#ffe2a8', GLASS, 'mold').note('전구: 밤에 빛난다.'); b.lathe([(0.022, 0.05), (0.062, -0.01), (0.022, -0.065)], 5)
for p in bulbs: D.put('bulb', p)
b = D.part('light_post', 'Light posts', '#f4f0e6', STEEL, 'cut then weld').note('전구 줄을 거는 갑판 기둥 둘.')
for x in (-3.98, 3.98): b.beam([x, -9.2, 2.38], [x, -9.2, 5.05], ngon(0.040, 6), up=(0, 1, 0))
D.put('light_post')
# 옆문
for side_, s in (('gate_l', 1), ('gate_r', -1)):
    D.group(side_)
    b = D.part(side_ + '_panel', 'Side gate', '#f4f0e6', STEEL, 'cut then weld').note('배에 오르는 옆문. 뱃머리 쪽 기둥의 경첩으로 열린다.')
    x = s * (width(2.38, -3.65) - 0.065)
    for z in (DECK + 0.10, DECK + 0.52, DECK + 0.90): b.box(x - 0.018, x + 0.018, GY0, GY1 - 0.02, z - 0.018, z + 0.018)
    for i in range(8): y = GY0 + 0.02 + i * (GY1 - GY0 - 0.06) / 7; b.box(x - 0.012, x + 0.012, y - 0.012, y + 0.012, DECK + 0.10, DECK + 0.90)
    D.put(side_ + '_panel')
# 깃발
D.group('flag')
b = D.part('flag_cloth', 'Blank flag', '#fbf6ea', CLOTH, 'cut then sew').note('빈 깃발 천 1.6 x 1.05: 배 뒤로 물결치며 날린다.')
up = [[0.012 + 0.09 * math.sin(i * 0.85) * (i / 10) ** 0.6, 1.6 * i / 10] for i in range(11)]
b.prism([[x - 0.006, y] for x, y in up] + [[x + 0.006, y] for x, y in reversed(up)], 'xy', -0.525, 1.05); D.put('flag_cloth', (0, 17.10, 4.45))
D.save()
print('안쪽 반폭', [(round(-y, 1), round(width(DECK, y) - 0.15, 2)) for y in (-2, -4, -6, -8, -10, -11, -12, -13, -14, -15, -15.5)]); print('옆문 x', width(2.38, -3.65) - 0.065)
