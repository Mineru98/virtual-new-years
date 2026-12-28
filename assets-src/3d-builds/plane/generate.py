"""둥글둥글한 소형 여객기(동체, 바퀴, 탑승 계단, 엔진 팬)를 3D Builds 파일로 쓴다. 앞이 -Y, 왼쪽 문이 +X."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vkit import *
D = Design(sys.argv[1], '새해 여객기', '길이 21 m, 날개폭 21 m의 작은 여객기. 민간 여객용이다.')
D.group('plane')

# 동체 단면: 위에서 시작해 한 바퀴. 띠와 창 줄이 면의 경계와 맞도록 각도를 고른다.
HALF = [90, 74, 58, 42, 26, 10, -6, -13, -21, -34, -50, -66, -82]
ANG = HALF + [-98] + [180 - a for a in reversed(HALF[1:-1])]
BODY = [(-10.46, 0.10, 2.72), (-10.34, 0.34, 2.73), (-10.02, 0.66, 2.77), (-9.45, 1.00, 2.85), (-8.70, 1.28, 2.94), (-7.85, 1.47, 3.01), (-6.95, 1.55, 3.05), (3.0, 1.55, 3.05), (4.6, 1.47, 3.12), (6.2, 1.25, 3.30), (7.8, 0.93, 3.54), (9.3, 0.56, 3.80), (10.25, 0.27, 3.98), (10.46, 0.12, 4.02)]
def ring_at(y, r, z, grow=0.0): return [[(r + grow) * math.cos(math.radians(a)), y, z + (r + grow) * math.sin(math.radians(a))] for a in ANG]
def body_rings(grow=0.0, y0=-99, y1=99): return [ring_at(y, r, z, grow) for y, r, z in BODY if y0 <= y <= y1]
def near(y):
    for (a, r0, z0), (b, r1, z1) in zip(BODY, BODY[1:]):
        if a <= y <= b: t = (y - a) / (b - a); return lerp(r0, r1, t), lerp(z0, z1, t)

SILL, DOOR0, DOOR1, HEAD = 2.20, -6.72, -5.72, 3.98
b = D.part('fuselage', 'Fuselage', '#f3ead8', ALU, 'form then "riveting" then coat').note('둥근 동체: 크림색 몸통에 주황과 남색 띠가 앞뒤로 흐른다. 왼쪽(+X) 앞문이 열려 있다.')
skin(b, body_rings())
door = pill(DOOR1 - DOOR0, HEAD - SILL, 3, (DOOR0 + DOOR1) / 2, (SILL + HEAD) / 2, 0.16)
b.raw(f'  sketch door_plan on yz({n(2)}) {{ outline = polygon({pts(door)}) }}\n  doorway = cut(door_plan, depth: {n(2.55)})')
D.put('fuselage')

def patch(name, title, color, grow, shapes, y0, y1, plane='yz', keep=None, material=ALU, note=''):
    """동체 살갗을 조금 부풀린 뒤 도형 안쪽만 남긴 얇은 조각. 창, 문틈, 조종석 유리에 쓴다."""
    p = D.part(name, title, color, material, 'form').note(note); skin(p, body_rings(grow, y0, y1))
    p.raw('  sketch keep_plan on ' + plane + ' {\n' + '\n'.join(f'    s{i} = {s}' for i, s in enumerate(shapes)) + '\n    outline = ' + ' + '.join(f's{i}' for i in range(len(shapes))) + '\n  }\n  kept = cut(keep_plan, outside: true)')
    if keep: p.raw(keep)
    D.put(name); return p
poly = lambda q: f'polygon({pts(q)})'
WIN = [-5.05 + 0.80 * i for i in range(11)]
patch('window_ring', 'Window frames', '#c9ccce', 0.010, [poly(pill(0.40, 0.52, 3, y, 3.44)) for y in WIN], -7, 5, note='객실 창 둘레의 은빛 테.')
patch('window', 'Cabin windows', '#ffe3ae', 0.017, [poly(pill(0.30, 0.42, 3, y, 3.44)) for y in WIN], -7, 5, material=GLASS, note='객실 창: 밤에 빛난다.')
seam = lambda c, w, z0, z1, t=0.03: f'(polygon({pts(pill(w, z1 - z0, 2, c, (z0 + z1) / 2, 0.14))}) - polygon({pts(pill(w - 2 * t, z1 - z0 - 2 * t, 2, c, (z0 + z1) / 2, 0.12))}))'
patch('door_seam', 'Door outlines', '#8d9499', 0.008, [seam(4.05, 0.86, 2.28, 3.98), seam((DOOR0 + DOOR1) / 2, 1.12, 2.13, 4.05, 0.05)], -7, 7, note='뒷문과 앞문 둘레의 문틈.')
glass = [[[0.05, 3.18], [0.05, 3.66], [0.50, 3.62], [0.66, 3.20]], [[0.74, 3.20], [0.59, 3.60], [0.93, 3.50], [1.06, 3.22]]]
patch('windshield', 'Windshield', '#1b2733', 0.014, [poly(g) for g in glass] + [poly([[-x, z] for x, z in g]) for g in glass], -10.5, -7.0, 'xz', None, GLASS, '조종석 앞유리 네 장.')
D.parts['windshield'].raw(f'  sketch rear_plan on yz {{ rear = rect({n(4)}, {n(6)}, center: {pt([-10.65, 3])}) }}\n  nose_only = cut(rear_plan, outside: true)')
side = [[-8.42, 3.24], [-8.36, 3.62], [-7.92, 3.66], [-7.86, 3.27]]
patch('side_glass', 'Side cockpit windows', '#1b2733', 0.014, [poly(side)], -10.5, -6.9, material=GLASS, note='조종석 옆 창.')

b = D.part('open_door', 'Open door', '#f0e7d5', ALU, 'form').note('활짝 열려 동체 앞쪽에 붙은 문짝.')
def curved(y0, y1, r0, r1, z0, z1, cz, k=6):
    a0, a1 = math.asin((z0 - cz) / r1), math.asin((z1 - cz) / r1); aa = [lerp(a0, a1, i / k) for i in range(k + 1)]
    return [[r1 * math.cos(a), cz + r1 * math.sin(a)] for a in aa] + [[r0 * math.cos(a), cz + r0 * math.sin(a)] for a in reversed(aa)]
b.prism(curved(0, 0, 1.63, 1.70, 2.24, 3.94, 3.05), 'xz', 6.78, 0.94)
b.prism(curved(0, 0, 1.69, 1.712, 3.18, 3.62, 3.05, 2), 'xz', 7.09, 0.30)
D.put('open_door')
b = D.part('hinge', 'Door hinges', '#8d9499', STEEL).note('문짝을 잡는 경첩.')
for z in (2.55, 3.55): b.box(1.42, 1.66, -6.90, -6.76, z, z + 0.08)
D.put('hinge')
b = D.part('entry_floor', 'Entry floor', '#6d5a48', '"Carpet" (density: 400 kg/m3)', 'cut').note('문 안쪽 바닥과 문턱.'); b.box(-0.5, 1.30, DOOR0 + 0.02, DOOR1 - 0.02, SILL - 0.05, SILL + 0.005); D.put('entry_floor')

# 날개와 꼬리
FOIL = [[0, 0.0], [0.035, 0.45], [0.16, 0.86], [0.36, 1.0], [0.66, 0.66], [1.0, 0.06], [1.0, -0.06], [0.62, -0.42], [0.30, -0.62], [0.06, -0.38]]
def foil(x, y, z, chord, thick, tilt=0.0):
    """x 자리의 날개 단면. tilt는 날개 끝이 위로 꺾이는 각도."""
    c, s = math.cos(tilt), math.sin(tilt); return [[x - t * thick * s, y + u * chord, z + t * thick * c] for u, t in FOIL]
b = D.part('wing', 'Wing', '#e4e3dd', ALU, 'machine then "riveting" then coat').note('뒤로 젖혀지고 끝이 위로 말려 올라간 날개. 왼쪽 것을 만들고 거울로 뒤집어 쓴다.')
WING = [(0.4, -2.75, 1.98, 4.10, 0.27, 0), (1.5, -2.30, 2.04, 3.55, 0.25, 0.03), (3.6, -1.40, 2.20, 2.65, 0.20, 0.08), (7.2, 0.18, 2.52, 1.80, 0.13, 0.10), (9.55, 1.22, 2.78, 1.30, 0.085, 0.16), (10.10, 1.60, 2.95, 1.05, 0.07, 0.62), (10.36, 2.05, 3.32, 0.82, 0.055, 1.10), (10.50, 2.62, 4.02, 0.46, 0.035, 1.32)]
skin(b, [foil(*w) for w in WING], (1, 0, 0)); D.put('wing'); D.put('wing', mirror='yz')
b = D.part('flap', 'Flap fairings', '#cfd0cc', ALU, 'form').note('날개 아래 물방울 모양 덮개.')
for x, y, z in ((2.7, 0.55, 2.02), (5.2, 0.75, 2.26)):
    skin(b, [[[x + r * math.cos(a), y + dy, z + dz + r * math.sin(a)] for a in (math.pi * 2 * k / 6 for k in range(6))] for dy, r, dz in ((-0.75, 0.03, 0.06), (-0.35, 0.10, 0.0), (0.25, 0.10, 0.0), (0.95, 0.02, 0.08))], (0, 1, 0))
D.put('flap'); D.put('flap', mirror='yz')
b = D.part('tail_wing', 'Tail wing', '#e4e3dd', ALU, 'machine then "riveting" then coat').note('수평 꼬리날개.')
skin(b, [foil(*w) for w in [(0.2, 7.55, 3.84, 2.05, 0.15, 0), (2.2, 8.52, 4.05, 1.45, 0.10, 0.1), (3.75, 9.30, 4.22, 1.00, 0.065, 0.1), (3.92, 9.55, 4.24, 0.70, 0.03, 0.1)]], (1, 0, 0)); D.put('tail_wing'); D.put('tail_wing', mirror='yz')
def fin(z, y, chord, thick): return [[t * thick, y + u * chord, z] for u, t in [[0, 0], [0.05, 0.5], [0.22, 0.95], [0.42, 1.0], [0.72, 0.6], [1.0, 0.08], [1.0, -0.08], [0.72, -0.6], [0.42, -1.0], [0.22, -0.95], [0.05, -0.5]]]
FIN = [(3.75, 6.10, 4.05, 0.20), (4.55, 6.75, 3.50, 0.19), (5.25, 7.32, 3.03, 0.175), (5.60, 7.61, 2.80, 0.165), (7.30, 9.00, 1.66, 0.12), (7.62, 9.32, 1.30, 0.08)]
for name, i, j, color, title in (('fin_low', 0, 1, '#f3ead8', 'Fin root'), ('fin_navy', 1, 2, '#22395c', 'Fin navy band'), ('fin_line', 2, 3, '#f7d9a0', 'Fin pale band'), ('fin_top', 3, 5, '#e8743a', 'Fin top')):
    b = D.part(name, title, color, ALU, 'form then coat').note('수직 꼬리날개를 색 띠별로 나눈 조각.'); skin(b, [fin(*w) for w in FIN[i:j + 1]], (0, 0, 1)); D.put(name)
b = D.part('dorsal', 'Dorsal fillet', '#f3ead8', ALU, 'form').note('꼬리날개 앞의 부드러운 이음새.'); skin(b, [[[-0.02, 3.9, 4.58], [0.02, 3.9, 4.58], [0.02, 3.92, 4.60], [-0.02, 3.92, 4.60]], [[-0.13, 7.0, 4.0], [0.13, 7.0, 4.0], [0.06, 7.0, 4.95], [-0.06, 7.0, 4.95]]], (0, 1, 0)); D.put('dorsal')
b = D.part('fin_sun', 'Sun disc', '#ffc45c', ALU, 'form then coat').note('꼬리날개 양쪽의 둥근 해 그림.'); b.prism(ngon(0.46, 20, 0, 9.12, 6.32), 'yz', -0.19, 0.38); D.put('fin_sun')
b = D.part('belly', 'Belly fairing', '#d9d6cc', ALU, 'form').note('날개가 붙는 배 쪽 덮개.')
bel = lambda y, w, z0, z1: [[w * math.cos(a), y, (z0 + z1) / 2 + (z1 - z0) / 2 * math.sin(a)] for a in (math.radians(q) for q in (-90, -60, -30, 0, 30, 60, 90, 120, 150, 180, 210, 240))]
skin(b, [bel(-3.6, 0.5, 1.50, 1.9), bel(-2.7, 1.18, 1.34, 2.3), bel(-1.2, 1.42, 1.27, 2.5), bel(1.0, 1.42, 1.27, 2.5), bel(2.4, 1.15, 1.36, 2.3), bel(3.5, 0.45, 1.52, 1.9)], (0, 1, 0)); D.put('belly')

# 엔진
EX, EY, EZ = 3.55, -3.55, 1.27
b = D.part('nacelle', 'Engine cover', '#22395c', ALU, 'spin then coat').note('엔진 덮개: 앞이 둥글게 말린 통. 축은 앞뒤 방향, 앞이 +Z.')
b.lathe([(0.42, -2.75), (0.62, -2.10), (0.76, -1.20), (0.785, -0.55), (0.755, -0.16), (0.70, -0.02), (0.665, 0.0)], 20); b.bowl([(0.60, -0.50), (0.60, -0.10), (0.63, -0.02), (0.665, 0.004)], 20); D.put('nacelle', (EX, EY, EZ), (0, -1, 0)); D.put('nacelle', (-EX, EY, EZ), (0, -1, 0))
b = D.part('nacelle_lip', 'Engine lip', '#d7dadc', ALU, 'spin then grind').note('엔진 입구의 은빛 테.'); b.lathe([(0.762, -0.20), (0.762, -0.155), (0.712, -0.015), (0.668, 0.012)], 20); b.bowl([(0.60, -0.21), (0.60, -0.10), (0.628, -0.018), (0.660, 0.013)], 20); D.put('nacelle_lip', (EX, EY, EZ), (0, -1, 0)); D.put('nacelle_lip', (-EX, EY, EZ), (0, -1, 0))
b = D.part('exhaust', 'Exhaust cone', '#7d7a76', STEEL, 'spin').note('엔진 뒤 배기 노즐.'); b.lathe([(0.04, -3.30), (0.22, -2.95), (0.34, -2.70), (0.36, -2.60)], 12); D.put('exhaust', (EX, EY, EZ), (0, -1, 0)); D.put('exhaust', (-EX, EY, EZ), (0, -1, 0))
b = D.part('pylon', 'Engine pylon', '#e4e3dd', ALU, 'machine').note('엔진을 날개에 거는 다리.'); b.prism([[-3.0, 1.85], [-2.2, 2.02], [-1.1, 2.28], [0.6, 2.18], [0.5, 2.05], [-0.6, 1.80], [-1.0, 1.75]], 'yz', -0.09, 0.18); D.put('pylon', (EX, 0, 0)); D.put('pylon', (-EX, 0, 0))
D.group('fan', (0, 0, 0))
b = D.part('fan_blades', 'Fan blades', '#aeb4b9', '"Ti-6Al-4V" (density: 4430 kg/m3)', 'forge then machine').note('엔진 앞 팬 날개 14장: 비스듬히 비튼 판. 축은 앞뒤.')
for k in range(14):
    a = 2 * math.pi * k / 14; c, s = math.cos(a), math.sin(a)
    def q(r, half, tw): return [[r * c - s * half * math.cos(tw), -half * math.sin(tw), r * s + c * half * math.cos(tw)], [r * c + s * half * math.cos(tw), half * math.sin(tw), r * s - c * half * math.cos(tw)]]
    (a0, a1), (b0, b1) = q(0.15, 0.036, 0.5), q(0.585, 0.105, 0.5); d = [0.0, 0.012, 0.0]
    skin(b, [[a0, a1, add(a1, d), add(a0, d)], [b0, b1, add(b1, d), add(b0, d)]], (c, 0, s))
D.put('fan_blades', (EX, EY + 0.30, EZ))
b = D.part('spinner', 'Fan nose', '#e9e6de', ALU, 'spin').note('팬 가운데 원뿔.'); b.lathe([(0.17, -0.06), (0.17, 0.02), (0.12, 0.14), (0.02, 0.24)], 12); D.put('spinner', (EX, EY + 0.30, EZ), (0, -1, 0))
b = D.part('spinner_mark', 'Fan mark', '#e8743a', PLASTIC, 'cut').note('도는 것이 보이도록 원뿔에 칠한 쉼표 무늬.'); b.prism([[0.02, 0.05], [0.085, 0.03], [0.13, -0.03], [0.10, 0.07], [0.04, 0.10]], 'xz', 0.02, 0.16); D.put('spinner_mark', (EX, EY + 0.30, EZ))
D.group('plane')

# 등과 안테나
b = D.part('lamp_tip', 'Wing tip lamp', '#ffd9a0', GLASS, 'mold').note('날개 끝 등.'); b.box(-0.05, 0.05, -0.16, 0.16, -0.05, 0.05, chamfer=0.02); D.put('lamp_tip', (10.18, 1.66, 3.00)); D.put('lamp_tip', (-10.18, 1.66, 3.00))
b = D.part('beacon', 'Beacon', '#ff7a4a', GLASS, 'mold').note('등 위와 배 밑의 깜빡이는 등.'); b.lathe([(0.09, -0.06), (0.08, 0.05), (0.035, 0.11)], 8); D.put('beacon', (0, 0.8, 4.60)); D.put('beacon', (0, 10.42, 4.02), (0, 1, 0))
b = D.part('antenna', 'Antennas', '#d9d6cc', ALU, 'cut').note('등지느러미 안테나와 앞의 속도계 관.'); b.prism([[-2.6, 4.55], [-2.2, 4.55], [-2.2, 4.86], [-2.35, 4.88]], 'yz', -0.015, 0.03); b.prism([[-6.0, 4.55], [-5.6, 4.55], [-5.65, 4.80], [-5.78, 4.80]], 'yz', -0.015, 0.03); D.put('antenna')
b = D.part('land_lamp', 'Landing lamps', '#fff0cf', GLASS, 'mold').note('날개 뿌리의 착륙등.'); b.box(-0.13, 0.13, -0.06, 0.10, -0.07, 0.07, chamfer=0.03, edges='front'); D.put('land_lamp', (1.72, -2.22, 2.08)); D.put('land_lamp', (-1.72, -2.22, 2.08))

# 바퀴
D.group('gear')
def wheel(name, r, w):
    p = D.part(name + '_tire', 'Tire', '#2a2a2d', RUBBER, 'mold').note('고무 바퀴. 축은 X.'); p.lathe([(r * 0.62, -w * 0.52), (r * 0.93, -w * 0.48), (r, -w * 0.26), (r, w * 0.26), (r * 0.93, w * 0.48), (r * 0.62, w * 0.52)], 12)
    p = D.part(name + '_hub', 'Wheel hub', '#cfd2d4', ALU, 'cast').note('바퀴 가운데 은빛 허브.'); p.lathe([(r * 0.30, -w * 0.56), (r * 0.64, -w * 0.50), (r * 0.64, w * 0.50), (r * 0.30, w * 0.56)], 8)
wheel('main', 0.43, 0.30); wheel('nose', 0.31, 0.20)
MAIN, NOSE = (1.95, 0.55), (0, -7.55)
for sx in (-1, 1):
    for dx in (-0.23, 0.23):
        for k in ('main_tire', 'main_hub'): D.put(k, (sx * MAIN[0] + dx, MAIN[1], 0.43), (1, 0, 0), (0, 1, 0))
for dx in (-0.16, 0.16):
    for k in ('nose_tire', 'nose_hub'): D.put(k, (dx, NOSE[1], 0.31), (1, 0, 0), (0, 1, 0))
b = D.part('strut', 'Landing legs', '#c3c7ca', STEEL, 'forge then machine').note('바퀴 다리: 굵은 기둥, 버팀대, 축.')
for sx in (-1, 1):
    b.beam([sx * 1.95, 0.55, 0.40], [sx * 1.88, 0.55, 2.05], ngon(0.085, 8)); b.beam([sx * 1.92, 0.55, 1.15], [sx * 1.2, 0.55, 1.75], ngon(0.045, 6)); b.beam([sx * 1.92, 0.55, 0.85], [sx * 1.88, -0.35, 1.95], ngon(0.045, 6)); b.prism(ngon(0.05, 6, 0, 0.55, 0.43), 'yz', sx * 1.95 - 0.23, 0.46)
b.beam([0, -7.55, 0.29], [0, -7.45, 1.85], ngon(0.07, 8)); b.beam([0, -7.52, 0.85], [0, -6.75, 1.70], ngon(0.04, 6)); b.prism(ngon(0.04, 6, 0, -7.55, 0.31), 'yz', -0.16, 0.32); D.put('strut')
b = D.part('gear_door', 'Gear doors', '#d9d6cc', ALU, 'form').note('바퀴집 문짝.')
for x in (-0.32, 0.30): b.box(x, x + 0.02, -8.0, -7.0, 1.10, 1.72)
for sx in (-1, 1): b.box(sx * 2.20 - 0.012, sx * 2.20 + 0.012, 0.15, 0.95, 1.05, 2.02)
D.put('gear_door')

# 탑승 계단: 계단 꼭대기가 문턱과 같은 높이다.
D.group('stairs')
SY0, SY1, STEPS, RISE, RUN, TOPX = DOOR0 - 0.10, DOOR1 + 0.10, 11, 0.20, 0.27, 2.30
b = D.part('steps', 'Boarding steps', '#e9e6de', ALU, 'cut then weld').note('탑승 계단 11단: 한 단 높이 0.20, 디딤 0.27 m. 맨 위는 문턱(2.20)과 같은 평평한 단이다.')
saw = [[1.34, SILL - 0.14], [1.34, SILL], [TOPX, SILL]]
for i in range(1, STEPS): saw += [[TOPX + RUN * (i - 1), SILL - RISE * i], [TOPX + RUN * i, SILL - RISE * i]]
END = TOPX + RUN * (STEPS - 1)
saw += [[END, 0.03], [END - 0.10, 0.03], [TOPX + 0.02, SILL - RISE - 0.20], [TOPX - 0.06, SILL - 0.14]]
b.prism(saw, 'xz', -SY1, SY1 - SY0); D.put('steps')
b = D.part('stair_tread', 'Step edges', '#e8743a', RUBBER, 'mold').note('계단 끝의 주황 미끄럼막이.')
for i in range(STEPS): b.box(TOPX + RUN * i - 0.055, TOPX + RUN * i + 0.006, SY0 + 0.03, SY1 - 0.03, SILL - RISE * i - 0.02, SILL - RISE * i + 0.008)
D.put('stair_tread')
b = D.part('stair_side', 'Stair sides', '#22395c', STEEL, 'cut then weld then coat').note('계단 옆판.')
low = [[1.40, SILL - 0.18], [1.40, SILL + 0.05], [TOPX + 0.05, SILL + 0.05], [END + 0.06, 0.20], [END + 0.06, 0.03], [END - 0.16, 0.03], [TOPX - 0.05, SILL - 0.20]]
for y in (SY0 - 0.05, SY1): b.prism(low, 'xz', -y - 0.05, 0.05)
D.put('stair_side')
b = D.part('stair_rail', 'Hand rails', '#c9ccce', STEEL, 'bend then weld').note('난간: 단 위 0.72 m. 동체에 닿지 않게 바깥에서 시작한다.')
for y in (SY0 - 0.025, SY1 + 0.025):
    b.sweep([[1.74, y, SILL + 0.02], [1.74, y, SILL + 0.72], [TOPX + 0.02, y, SILL + 0.72], [END + 0.02, y, RISE + 0.72], [END + 0.02, y, 0.10]], ngon(0.024, 5), up=(0, 1, 0)); b.sweep([[1.74, y, SILL + 0.38], [TOPX + 0.02, y, SILL + 0.38], [END + 0.02, y, RISE + 0.38]], ngon(0.014, 4), up=(0, 1, 0))
    for i in (0, 3.4, 6.8): x = TOPX + 0.02 + RUN * i; b.box(x - 0.018, x + 0.018, y - 0.018, y + 0.018, SILL - RISE * i - 0.10, SILL - RISE * i + 0.71)
D.put('stair_rail')
b = D.part('stair_base', 'Stair cart', '#3a4046', STEEL, 'weld').note('계단을 받치는 다리와 바퀴 틀.')
for y in (SY0 + 0.06, SY1 - 0.06):
    b.box(1.62, 1.72, y - 0.05, y + 0.05, 0.22, SILL - 0.12); b.beam([1.67, y, 0.5], [3.4, y, 1.12], SQ(0.035)); b.box(1.58, END - 0.4, y - 0.05, y + 0.05, 0.16, 0.26)
b.box(1.62, 1.72, SY0 + 0.06, SY1 - 0.06, 1.0, 1.08); b.box(1.62, 1.72, SY0 + 0.06, SY1 - 0.06, 0.16, 0.26); D.put('stair_base')
b = D.part('cart_wheel', 'Cart wheel', '#2a2a2d', RUBBER, 'mold').note('계단차 바퀴.'); b.lathe([(0.17, -0.05), (0.17, 0.05)], 12); 
for x in (1.85, 4.2):
    for y in (SY0 - 0.02, SY1 + 0.02): D.put('cart_wheel', (x, y, 0.17), (0, 1, 0))
D.save(); print('stairs end x', END, 'z', -(SY0 + SY1) / 2)
