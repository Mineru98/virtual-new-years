"""미국: 붉은 현수교, 행진 용(머리와 몸 마디), 언덕 케이블 전차, 색색의 목조 연립집, 작은 기타, 꽃목걸이."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'venice'))
from nationkit import *
D = Place(sys.argv[1], '샌프란시스코와 하와이의 새해', '붉은 현수교, 행진 용, 언덕 전차, 목조 집, 우쿨렐레, 꽃목걸이')
RED = '#b8452f'
def gild(name, title, note=None): return D.new(name, title, '#d3a648', BRASS, '"gilding"', note)
sq = lambda r: [[-r, -r], [r, -r], [r, r], [-r, r]]

# ═════════ 붉은 현수교 (x축 방향, 길이 90, 높이 30, 멀리서 봄) ═════════
D.group('red-bridge')
b = D.new('rb_tower', 'Bridge tower', RED, STEEL, 'weld', '탑: 위로 갈수록 가늘어지는 두 다리와 둥근 아치 가로보 세 개. 새로 디자인했다.')
for s in (-1, 1):
    y = s * 3.2; rings(b, [(-1.25, 1.25, y - 0.95, y + 0.95, -2), (-1.25, 1.25, y - 0.95, y + 0.95, 7), (-1.0, 1.0, y - 0.78, y + 0.78, 7.2), (-0.95, 0.95, y - 0.75, y + 0.75, 17.8), (-0.78, 0.78, y - 0.62, y + 0.62, 18), (-0.72, 0.72, y - 0.58, y + 0.58, 28.2), (-0.98, 0.98, y - 0.85, y + 0.85, 28.6), (-0.98, 0.98, y - 0.85, y + 0.85, 29.3), (-0.3, 0.3, y - 0.3, y + 0.3, 30)])
for z, h, r in ((25.2, 2.4, 2.35), (15.6, 2.6, 2.2), (3.6, 2.8, 2.05)):
    b.prism([[-2.7, z + h], [-2.7, z - 0.9]] + [[r * math.cos(math.pi - math.pi * k / 6), z - 0.9 + (r * 0.8) * math.sin(math.pi * k / 6)] for k in range(7)] + [[2.7, z - 0.9], [2.7, z + h]], 'yz', -0.55, 1.1)
TX = 24.0
for s in (-1, 1): D.put('rb_tower', (s * TX, 0, 0))
b = D.new('rb_pier', 'Concrete pier', '#a7a49b', STONE, 'cast', '물속 콘크리트 받침.'); rings(b, [(-3.6, 3.6, -5.6, 5.6, -4), (-3.2, 3.2, -5.2, 5.2, 0.6), (-2.2, 2.2, -4.6, 4.6, 1.4)])
for s in (-1, 1): D.put('rb_pier', (s * TX, 0, 0))
b = D.new('rb_deck', 'Road deck', '#5a5a5c', STEEL, 'weld', '차도(높이 8.0)와 붉은 보.'); b.box(-45, 45, -2.55, 2.55, 7.75, 8.0); D.put('rb_deck')
b = D.new('rb_girder', 'Side girders', RED, STEEL, 'weld', '양옆 보강보: 세모 살이 이어진다.')
for s in (-1, 1):
    b.box(-45, 45, *sorted((s * 2.50, s * 2.78)), 7.70, 8.35); b.box(-45, 45, *sorted((s * 2.50, s * 2.70)), 6.42, 6.62)
D.put('rb_girder')
b = D.new('rb_truss', 'Truss bay', RED, STEEL, 'weld', '보강보의 세모 살 한 칸.')
b.prism([[-1.5, 6.6], [-1.3, 6.6], [0.1, 7.75], [-0.1, 7.75]], 'xz', 2.52, 0.14); b.prism([[1.3, 6.6], [1.5, 6.6], [0.1, 7.75], [-0.1, 7.75]], 'xz', 2.52, 0.14)
for i in range(30): D.put('rb_truss', (-43.5 + 3 * i, 0, 0)); D.turn('rb_truss', (-43.5 + 3 * i, 0, 0), 180)
def cable(x):
    a = abs(x)
    if a <= TX: return 10.2 + 18.6 * (a / TX) ** 2
    t = (a - TX) / 21.0; return 28.8 + (8.4 - 28.8) * t - 2.6 * 4 * t * (1 - t) * 0.5
b = D.new('rb_cable', 'Main cables', '#a63d2a', STEEL, '"spinning"', '늘어진 큰 줄 두 가닥.')
xs = [-45 + 21 * k / 5 for k in range(5)] + [-TX + 2 * TX * k / 16 for k in range(17)] + [TX + 21 * (k + 1) / 5 for k in range(5)]
for s in (-1, 1): b.sweep([[x, s * 3.2, cable(x)] for x in xs], sq(0.17))
D.put('rb_cable')
b = D.new('rb_hang', 'Hanger ropes', '#a63d2a', STEEL, '"spinning"', '차도를 매단 가는 줄.')
for s in (-1, 1):
    for i in range(29):
        x = -42 + 3 * i
        if abs(abs(x) - TX) < 1.2: continue
        b.box(x - 0.05, x + 0.05, s * 3.0 - 0.05 + s * 0.1, s * 3.0 + 0.05 + s * 0.1, 8.2, cable(x) + 0.02)
D.put('rb_hang')
b = D.new('rb_lamp', 'Road lamp', '#fff0c8', GLASS, 'mold', '차도 등.'); b.box(-0.14, 0.14, -0.14, 0.14, 1.55, 1.85); c = D.new('rb_lamp_p', 'Lamp post', RED, STEEL, 'weld'); c.box(-0.05, 0.05, -0.05, 0.05, 0, 1.56)
for i in range(15):
    for s in (-1, 1): D.put('rb_lamp', (-42 + 6 * i, s * 2.62, 8.3)); D.put('rb_lamp_p', (-42 + 6 * i, s * 2.62, 8.3))
b = D.new('rb_top', 'Tower beacon', '#ff9a5c', GLASS, 'mold', '탑 꼭대기의 등.'); b.lathe([(0.35, 29.9), (0.35, 30.5), (0.1, 30.8)], 6)
for sx in (-1, 1):
    for sy in (-1, 1): D.put('rb_top', (sx * TX, sy * 3.2, 0))
b = D.new('rb_end', 'End abutment', '#a7a49b', STONE, 'cast', '양 끝의 콘크리트 받침 탑.'); b.box(-1.6, 1.6, -3.9, 3.9, -4, 7.7); [b.box(-1.2, 1.2, *sorted((s * 2.9, s * 3.9)), 7.6, 9.8) for s in (-1, 1)]
for s in (-1, 1): D.put('rb_end', (s * 43.6, 0, 0))

# ═════════ 행진 용 머리: 원점은 막대 바로 아래 땅, 머리 가운데 높이 2.0 ═════════
D.group('dragon-head', (0, 40, 0)); Z = 2.0
paper = '"Papier mache" (density: 400 kg/m3)'
def sculpt(name, title, color, items, blend, detail, note):
    p = D.new(name, title, color, paper, 'mold', note); p.raw('  body = sculpt([\n' + ',\n'.join('    ' + i for i in items) + f'\n  ], blend: {blend} mm, detail: {detail} mm)'); return p
v = lambda *a: '[' + ', '.join(f'{round(x * 1000, 1)} mm' for x in a) + ']'
ball = lambda c, d, bl=None: f'ball({v(*c)}, d: {v(*d)}' + (f', blend: {bl} mm)' if bl else ')')
limb = lambda ps, ds, bl=None: 'limb([' + ', '.join(v(*p) for p in ps) + '], d: [' + ', '.join(f'{round(d * 1000, 1)} mm' for d in ds) + ']' + (f', blend: {bl} mm)' if bl else ')')
face = [ball((0, 0.12, 0.10), (0.82, 0.86, 0.70)), limb([(0, -0.10, 0.10), (0, -0.40, 0.05), (0, -0.66, 0.06)], [0.60, 0.50, 0.40]), ball((0, -0.76, 0.12), (0.38, 0.24, 0.22), 40)]
for s in (-1, 1): face += [ball((s * 0.105, -0.83, 0.15), (0.14, 0.13, 0.12), 20), limb([(s * 0.10, -0.34, 0.36), (s * 0.24, -0.26, 0.46), (s * 0.40, -0.02, 0.44)], [0.12, 0.16, 0.10], 30), ball((s * 0.36, -0.02, -0.06), (0.28, 0.36, 0.30), 50), limb([(s * 0.20, -0.72, -0.02), (s * 0.27, -0.42, -0.10), (s * 0.36, -0.12, -0.16)], [0.11, 0.13, 0.13], 30)]
sculpt('dh_face', 'Dragon face', '#c62a22', face, 60, 26, '붉은 용 얼굴: 큰 코, 말린 입술, 굵은 눈썹, 볼.'); D.put('dh_face', (0, 0, Z))
sculpt('dh_jaw', 'Lower jaw', '#c62a22', [limb([(0, 0.10, -0.30), (0, -0.25, -0.38), (0, -0.60, -0.36)], [0.50, 0.42, 0.30]), ball((0, -0.66, -0.31), (0.30, 0.16, 0.13), 40)], 50, 30, '벌린 아래턱.'); D.put('dh_jaw', (0, 0, Z))
sculpt('dh_mouth', 'Mouth and tongue', '#7a1220', [ball((0, 0.02, -0.12), (0.62, 0.70, 0.36))], 30, 45, '어두운 입속.'); D.put('dh_mouth', (0, 0, Z))
sculpt('dh_tongue', 'Tongue', '#ef7a86', [limb([(0, -0.10, -0.20), (0, -0.45, -0.20), (0, -0.70, -0.16), (0, -0.82, -0.08)], [0.20, 0.17, 0.12, 0.06])], 20, 24, '말려 올라간 혀.'); D.put('dh_tongue', (0, 0, Z))
b = D.new('dh_tooth', 'Tooth', '#fff8e8', paper, 'cut', '둥근 끝의 이.'); b.lathe([(0.030, 0), (0.024, 0.045), (0.008, 0.085)], 5)
for i in range(7):
    a = math.radians(-66 + 22 * i); x, y = 0.24 * math.sin(a), -0.48 - 0.26 * math.cos(a); D.put('dh_tooth', (x, y, Z - 0.035), (0, 0, -1), (1, 0, 0)); D.put('dh_tooth', (x * 0.72, -0.44 - 0.24 * math.cos(a), Z - 0.29))
b = D.new('dh_eye', 'Eye', '#fffdf4', GLASS, 'mold', '커다란 눈.'); b.lathe([(0.02, -0.105), (0.095, -0.06), (0.115, 0), (0.095, 0.06), (0.05, 0.095)], 10); c = D.new('dh_pupil', 'Pupil', '#1a1416', GLASS, 'cut'); c.prism(ngon(0.052, 10), 'xy', 0.085, 0.022); g = gild('dh_lid', 'Eye ring'); g.lathe([(0.12, -0.03), (0.150, 0.0), (0.150, 0.03)], 12); g.bowl([(0.10, 0.0), (0.118, 0.032)], 12)
for s in (-1, 1): z_ = norm((s * 0.42, -0.86, 0.24)); x_ = norm(cross((0, 0, 1), z_)); [D.put(k, (s * 0.235, -0.335, Z + 0.255), z_, x_) for k in ('dh_eye', 'dh_pupil', 'dh_lid')]
sculpt('dh_horn', 'Golden horn', '#e2ab3a', [limb([(0.17, 0.12, 0.36), (0.27, 0.22, 0.60), (0.28, 0.36, 0.82), (0.22, 0.52, 0.98)], [0.13, 0.105, 0.08, 0.03]), limb([(0.27, 0.24, 0.62), (0.38, 0.26, 0.74), (0.42, 0.34, 0.86)], [0.08, 0.06, 0.03])], 20, 22, '가지가 난 금빛 뿔.'); D.put('dh_horn', (0, 0, Z)); D.put('dh_horn', (0, 0, Z), mirror='yz')
sculpt('dh_whisk', 'Golden whisker', '#e2ab3a', [limb([(0.16, -0.80, 0.06), (0.40, -0.92, 0.04), (0.58, -0.84, 0.20), (0.62, -0.68, 0.40)], [0.05, 0.04, 0.03, 0.02])], 10, 14, '휘어진 수염.'); D.put('dh_whisk', (0, 0, Z)); D.put('dh_whisk', (0, 0, Z), mirror='yz')
b = D.new('dh_ear', 'Ear fin', '#e8b23a', CLOTH, 'cut', '물결 모양 귀 지느러미.'); b.prism([[0, 0], [0.12, -0.10], [0.36, -0.06], [0.26, 0.04], [0.44, 0.14], [0.28, 0.18], [0.36, 0.34], [0.18, 0.28], [0.06, 0.20]], 'xz', -0.012, 0.024)
b2 = D.new('dh_ear_in', 'Ear lining', '#2f7f6b', CLOTH, 'cut'); b2.prism([[0.04, 0.02], [0.13, -0.05], [0.26, -0.03], [0.20, 0.05], [0.31, 0.13], [0.20, 0.15], [0.24, 0.25], [0.14, 0.21], [0.07, 0.15]], 'xz', 0.010, 0.012)
for k in ('dh_ear', 'dh_ear_in'): D.turn(k, (0.36, 0.05, Z + 0.10), -28); D.turn(k, (-0.36, 0.05, Z + 0.10), 28, mirror='yz')
b = D.new('dh_tuft', 'Mane tuft', '#f4e6cf', CLOTH, '"felting"', '갈기와 턱수염 털 뭉치.'); b.lathe([(0.075, 0), (0.085, 0.07), (0.060, 0.18), (0.020, 0.29)], 5)
for i in range(17):
    a = math.radians(-128 + 16 * i); c, s = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2); d = norm((c * 0.75, 0.75, s * 0.75 + 0.1)); D.put('dh_tuft', (0.36 * c, 0.34, Z + 0.10 + 0.32 * s), d, norm(cross((0, 1, 0.01), d)))
for x, y in ((-0.17, -0.36), (-0.12, -0.52), (0, -0.60), (0.12, -0.52), (0.17, -0.36), (-0.06, -0.38), (0.06, -0.38), (0, -0.20)): d = norm((x * 1.6, -0.1 + (y + 0.4) * 1.5, -1)); D.put('dh_tuft', (x, y, Z - 0.40), d, norm(cross((0, 1, 0), d)))
b = D.new('dh_gem', 'Forehead jewel', '#ffb24a', GLASS, 'mold', '이마의 빛나는 구슬.'); b.lathe([(0.03, 0), (0.085, 0.05), (0.085, 0.09), (0.03, 0.14)], 8); D.put('dh_gem', (0, -0.32, Z + 0.37), norm((0, -0.6, 0.8)), (1, 0, 0))
g = gild('dh_flame', 'Flame crest', '구슬을 받치는 불꽃 무늬.'); g.prism([[-0.16, 0], [0.16, 0], [0.22, 0.16], [0.12, 0.12], [0.10, 0.27], [0, 0.16], [-0.10, 0.27], [-0.12, 0.12], [-0.22, 0.16]], 'xz', 0, 0.03); D.put('dh_flame', (0, -0.20, Z + 0.40))
b = D.new('dh_pom', 'Red pompom', '#e23b34', CLOTH, '"felting"', '흔들리는 방울 술.'); b.lathe([(0.03, -0.055), (0.065, 0), (0.03, 0.055)], 6)
for s in (-1, 1): D.put('dh_pom', (s * 0.16, -0.06, Z + 0.66)); D.put('dh_pom', (s * 0.50, -0.20, Z + 0.36))
c = gild('dh_wire', 'Pompom wires'); [c.beam((s * 0.12, -0.10, 0.44), (s * 0.16, -0.06, 0.62), ngon(0.008, 3)) for s in (-1, 1)]; [c.beam((s * 0.36, -0.10, 0.32), (s * 0.48, -0.19, 0.35), ngon(0.008, 3)) for s in (-1, 1)]; D.put('dh_wire', (0, 0, Z))
b = D.new('dh_pole', 'Carrying pole', '#c8913f', WOOD, 'turn', '받쳐 드는 막대. 손잡이 높이 0.75~1.15.'); b.lathe([(0.026, 0.72), (0.026, 1.72)], 8); c = D.new('dh_grip', 'Cloth grip', '#b3282c', CLOTH, 'sew'); c.lathe([(0.032, 0.74), (0.032, 1.16)], 8); D.put('dh_pole'); D.put('dh_grip')

# ═════════ 용 몸통 한 마디: 길이 1.4 (z축), 이어 쓴다 ═════════
D.group('dragon-body', (3, 40, 0))
sec = [(0.0, 0.40), (0.24, 0.33), (0.37, 0.14), (0.38, -0.08), (0.30, -0.26)]
out = [[x, Z + z] for x, z in sec] + [[-x, Z + z] for x, z in reversed(sec[1:])]
b = D.new('db_cloth', 'Dragon body cloth', '#c62a22', CLOTH, 'sew', '붉은 비단 몸통: 마디 가운데가 살짝 부풀고 아래가 트였다.')
for k in range(4):
    y0, y1 = -0.70 + 0.35 * k, -0.35 + 0.35 * k; f = lambda y: 1.0 - 0.10 * (y / 0.7) ** 2
    names = []
    for y in (y0, y1): s = b.id('ring'); names.append(s); b.raw(f'  sketch {s} on xz({n(-y)}) {{ outline = {poly([[x * f(y), Z + (z - Z) * f(y)] for x, z in out])} }}')
    b.raw(f'  {b.id("band")} = loft([{names[0]}, {names[1]}])')
D.put('db_cloth')
b = D.new('db_fin', 'Back fin', '#e8b23a', CLOTH, 'cut', '등지느러미 불꽃.'); b.prism([[-0.16, 0], [0.16, 0], [0.24, 0.20], [0.06, 0.13], [0.02, 0.26], [-0.10, 0.12]], 'yz', -0.012, 0.024)
for y in (-0.52, -0.17, 0.18, 0.53): D.put('db_fin', (0, y, Z + 0.36 - 0.08 * abs(y)))
b = D.new('db_scale', 'Gold scale', '#e8b23a', CLOTH, 'cut', '금빛 비늘.'); b.prism([[-0.085, 0.06], [-0.05, -0.05], [0, -0.09], [0.05, -0.05], [0.085, 0.06]], 'xz', 0, 0.012)
for s in (-1, 1):
    for i in range(4):
        for j, (x, z, tilt) in enumerate(((0.315, 0.235, 52), (0.378, 0.03, 88), (0.350, -0.15, 106))):
            y = -0.52 + 0.35 * i + (0.17 if j == 1 else 0)
            if y > 0.62: continue
            a = math.radians(tilt); z_ = norm((-s * math.cos(a), 0, math.sin(a))); D.put('db_scale', (s * (x + 0.004), y, Z + z), z_, (0, s, 0))
b = D.new('db_fringe', 'Fringe', '#f4e6cf', CLOTH, 'sew', '아래 가장자리의 술.')
for s in (-1, 1): b.prism([[-0.70, Z - 0.20], [0.70, Z - 0.20]] + [[0.70 - 1.4 * i / 8, Z - (0.40 if i % 2 else 0.30)] for i in range(9)], 'yz', s * 0.31 - 0.006, 0.012)
D.put('db_fringe'); D.put('dh_pole'); D.put('dh_grip'); g = gild('db_hoop', 'Body hoop'); g.box(-0.30, 0.30, -0.015, 0.015, Z - 0.29, Z - 0.26); D.put('db_hoop')

# ═════════ 언덕 케이블 전차 (길이 6, z축 방향, 앞 -Y) ═════════
D.group('hill-tram', (8, 40, 0))
b = D.new('ht_base', 'Chassis', '#2a2c2f', IRON, 'weld', '바닥 틀과 완충 보.'); b.box(-0.82, 0.82, -2.85, 2.85, 0.24, 0.44); D.put('ht_base')
b = D.new('ht_wheel', 'Wheel', '#4a4c50', IRON, 'cast'); b.prism(ngon(0.21, 12), 'yz', -0.05, 0.10)
for y in (-1.95, -1.05, 1.05, 1.95):
    for x in (-0.72, 0.72): D.put('ht_wheel', (x, y, 0.21))
b = D.new('ht_wood', 'Floor and running boards', '#a77848', WOOD, 'saw', '객실 바닥(0.50)과 바깥에 서는 발판(0.40).'); b.box(-0.86, 0.86, -2.85, 2.85, 0.43, 0.50)
for s in (-1, 1): b.box(*sorted((s * 0.84, s * 1.20)), -2.55, 2.55, 0.35, 0.40)
D.put('ht_wood')
b = D.new('ht_red', 'Maroon panels', '#7d1f2a', WOOD, 'saw', '짙은 붉은 몸판: 뒤 객실 아랫벽, 앞 판, 등받이.')
b.box(-0.88, 0.88, 0.10, 2.10, 0.49, 1.12); b.box(-0.80, 0.80, -2.90, -2.80, 0.48, 1.18, chamfer=0.05); b.box(-0.80, 0.80, 2.80, 2.90, 0.48, 1.15, chamfer=0.05)
b.box(-0.06, 0.06, -2.45, 0.10, 0.50, 1.36); D.put('ht_red')
b = D.new('ht_cream', 'Cream frames', '#f0e4c8', WOOD, 'saw', '크림색 창틀과 위 띠.'); b.box(-0.87, 0.87, 0.11, 2.09, 1.12, 1.20)
for x in (-0.84, 0.84):
    for y in (0.14, 0.78, 1.42, 2.06): b.box(x - 0.035, x + 0.035, y - 0.04, y + 0.04, 1.12, 2.30)
b.box(-0.98, 0.98, -2.92, 2.92, 2.28, 2.40)
for x in (-0.30, 0.30):
    for y in (0.13, 2.07): b.box(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 1.12, 2.30)
D.put('ht_cream')
b = D.new('ht_glass', 'Lit cabin windows', '#ffd79a', GLASS, 'cast', '뒤 객실의 창.'); b.box(-0.83, 0.83, 0.13, 2.07, 1.18, 2.29); D.put('ht_glass')
b = D.new('ht_bench', 'Outward benches', '#a9794f', WOOD, 'saw', '바깥을 보고 앉는 나무 의자. 앉는 높이 0.86.')
for s in (-1, 1): 
    for i in range(4): x0, x1 = sorted((s * (0.24 + 0.125 * i), s * (0.24 + 0.125 * i + 0.11))); b.box(x0, x1, -2.40, 0.08, 0.82, 0.86)
    for i in range(3): b.box(*sorted((s * 0.06, s * (0.11))), -2.40, 0.08, 0.93 + 0.14 * i, 0.93 + 0.14 * i + 0.12)
D.put('ht_bench'); b = D.new('ht_bench_leg', 'Bench sides', '#7d1f2a', WOOD, 'saw')
for y in (-2.45, -1.20, 0.04): b.box(-0.72, 0.72, y - 0.025, y + 0.025, 0.50, 0.83)
D.put('ht_bench_leg')
g = gild('ht_pole', 'Brass poles', '바깥에 선 사람이 잡는 놋쇠 기둥과 손잡이.')
for s in (-1, 1):
    for y in (-2.62, -1.72, -0.82, 0.02, 2.62): g.prism(ngon(0.024, 6, 0, s * 0.90, y), 'xy', 0.42 if y < 2.5 else 0.50, 1.88)
    g.box(s * 0.89 - 0.008, s * 0.89 + 0.008, 0.10, 2.10, 0.98, 1.02)
g.box(-0.62, 0.62, -2.925, -2.90, 1.02, 1.05); g.box(-0.62, 0.62, -2.925, -2.90, 0.58, 0.61); D.put('ht_pole')
b = D.new('ht_roof', 'Roof', '#5f6b62', STEEL, 'bend', '지붕과 가운데 솟은 채광 지붕.'); rings(b, [(-1.06, 1.06, -3.0, 3.0, 2.39), (-1.06, 1.06, -3.0, 3.0, 2.44), (-0.62, 0.62, -2.75, 2.75, 2.56)]); rings(b, [(-0.62, 0.62, -2.35, 2.35, 2.76), (-0.62, 0.62, -2.35, 2.35, 2.80), (-0.25, 0.25, -2.1, 2.1, 2.90)]); D.put('ht_roof')
b = D.new('ht_cler', 'Clerestory', '#7d1f2a', WOOD, 'saw', '채광 지붕의 작은 창.'); b.box(-0.54, 0.54, -2.22, 2.22, 2.50, 2.77); D.put('ht_cler'); c = D.new('ht_cler_g', 'Clerestory lights', '#ffd79a', GLASS, 'cast')
for s in (-1, 1):
    for i in range(7): c.box(*sorted((s * 0.53, s * 0.552)), -2.08 + 0.61 * i, -2.08 + 0.61 * i + 0.48, 2.59, 2.73)
D.put('ht_cler_g')
b = D.new('ht_lamp', 'Headlamp', '#fff0cc', GLASS, 'mold'); b.prism(ngon(0.11, 10), 'xz', 0, 0.06); g = gild('ht_lamp_r', 'Headlamp ring'); g.prism(ngon(0.145, 10), 'xz', 0, 0.04)
for k in ('ht_lamp', 'ht_lamp_r'): D.put(k, (0, -2.90, 0.82)); D.turn(k, (0, 2.90, 0.82), 180)
g = gild('ht_bell', 'Bell', '지붕 앞의 종.'); g.lathe([(0.10, 2.52), (0.075, 2.58), (0.055, 2.68), (0.02, 2.71)], 8, at=(0, -2.62, 0)); g.box(-0.13, 0.13, -2.635, -2.605, 2.70, 2.73); g.box(-0.13, -0.10, -2.635, -2.605, 2.44, 2.72); g.box(0.10, 0.13, -2.635, -2.605, 2.44, 2.72); D.put('ht_bell')
b = D.new('ht_lever', 'Grip lever', '#3a3c40', IRON, 'forge', '운전 손잡이.'); b.beam((0.0, -2.60, 0.5), (0.0, -2.72, 1.35), sq(0.02), up=(1, 0, 0)); b.beam((0.18, -2.60, 0.5), (0.18, -2.66, 1.25), sq(0.018), up=(1, 0, 0)); D.put('ht_lever')
tiny(D, 'bulb_s', 0.035)
for s in (-1, 1):
    for i in range(13): D.put('bulb_s', (s * 1.05, -2.82 + 0.47 * i, 2.36 - (0.035 if i % 2 else 0)))
b = D.new('ht_fir', 'Fir garland', '#3f6b45', FLOWER, '"weaving"', '앞에 두른 초록 가지 줄.'); b.sweep(chain((-0.80, -2.95, 1.12), (0.80, -2.95, 1.12), 0.16, 6), ngon(0.05, 5), up=(0, 1, 0)); D.put('ht_fir')

# ═════════ 목조 연립집 (5x6x9) ═════════
D.group('victorian', (16, 40, 0))
b = D.new('vc_body', 'Painted boards', '#6f9fae', WOOD, 'saw', '칠한 나무 널벽: 몸체와 세모 박공, 앞으로 나온 창(베이).'); b.box(-2.45, 2.45, -2.5, 3.0, 0.9, 6.5); b.prism([[-2.45, 6.4], [2.45, 6.4], [0, 8.75]], 'xz', -3.0, 5.4)
bay = [[-2.2, -2.45], [-1.62, -3.25], [-0.22, -3.25], [0.36, -2.45]]; b.prism(bay, 'xy', 0.9, 5.35); D.put('vc_body')
b = D.new('vc_base', 'Stone base', '#a39a8c', STONE, 'carve', '돌 기단.'); b.box(-2.5, 2.5, -2.55, 3.0, -0.4, 0.92); big = lambda k: [[-0.92 + (x + 0.92) * k, -2.45 + (y + 2.45) * k] for x, y in bay]; b.prism(big(1.06), 'xy', -0.4, 1.36); D.put('vc_base')
b = D.new('vc_trim', 'Cream trim', '#f4ead4', WOOD, 'saw', '크림색 띠, 모서리 판, 처마, 박공 테.')
for z, k, t in ((3.35, 1.10, 0.22), (6.05, 1.14, 0.26), (0.9, 1.07, 0.12)): b.prism(big(k), 'xy', z, t)
b.box(-2.56, 2.56, -2.62, 3.05, 6.32, 6.60); b.box(-2.52, 2.52, -2.56, -2.3, 3.40, 3.54)
for x in (-2.46, 2.32): b.box(x, x + 0.14, -2.56, -2.4, 0.9, 6.4)
b.prism([[-2.90, 6.40], [-2.55, 6.40], [0, 8.82], [2.55, 6.40], [2.90, 6.40], [0, 9.16]], 'xz', 2.45, 0.40); D.put('vc_trim')
b = D.new('vc_roof', 'Roof', '#5b5f66', '"Slate" (density: 2700 kg/m3)', '"roofing"')
for s in (-1, 1): b.prism([[0, 9.00], [s * 2.86, 6.32], [s * 2.92, 6.44], [0, 9.18]][::-s], 'xz', -3.15, 5.7)
r0, r1 = big(1.10), big(0.35); s1, s2 = b.id('ring'), b.id('ring'); b.raw(f'  sketch {s1} on xy({n(6.30)}) {{ outline = {poly(r0)} }}\n  sketch {s2} on xy({n(6.72)}) {{ outline = {poly(r1)} }}\n  bay_roof = loft([{s1}, {s2}])'); D.put('vc_roof')
b = D.new('vc_scale', 'Fish-scale gable', '#c98a78', WOOD, 'cut', '박공의 물고기 비늘 널.'); b.prism([[-2.28, 6.62], [2.28, 6.62], [0, 8.80]], 'xz', 2.40, 0.12); D.put('vc_scale')
g = gild('vc_sun', 'Sunburst', '박공의 금빛 해돋이 무늬.')
for k in range(7): a0 = math.radians(12 + 23 * k); a1 = a0 + math.radians(13); g.prism([[0.42 * math.cos(a0), 0.42 * math.sin(a0)], [0.85 * math.cos(a0), 0.85 * math.sin(a0)], [0.85 * math.cos(a1), 0.85 * math.sin(a1)], [0.42 * math.cos(a1), 0.42 * math.sin(a1)]], 'xz', 0, 0.03)
D.put('vc_sun', (0, -2.52, 6.95))
b = D.new('vc_round', 'Round window', '#f4ead4', WOOD, 'saw'); b.prism(ngon(0.40, 12, 0), 'xz', 0, 0.08, holes=poly(ngon(0.28, 12))); c = D.new('vc_round_g', 'Round window light', '#ffd998', GLASS, 'cast'); c.prism(ngon(0.29, 12), 'xz', 0, 0.02)
for k in ('vc_round', 'vc_round_g'): D.put(k, (0, -2.52, 7.12))
b = D.new('vc_brk', 'Eave bracket', '#f4ead4', WOOD, 'saw', '처마를 받치는 곡선 까치발.'); b.prism([[0, 0], [0, 0.42], [-0.30, 0.42], [-0.26, 0.28], [-0.10, 0.16]], 'yz', -0.05, 0.10)
for x in (0.75, 1.30, 1.85, 2.30): D.put('vc_brk', (x, -2.5, 5.92))
window(D, 'vc_win', 0.86, 1.75, 'seg', 0.13, 0.09, n=4, bars=(0, 1), sill=0.08, color='#f4ead4'); window(D, 'vc_nar', 0.52, 1.75, 'seg', 0.10, 0.09, n=4, bars=(0, 1), sill=0.07, color='#f4ead4'); window(D, 'vc_door', 0.98, 2.15, 'seg', 0.16, 0.12, n=4, bars=(1, 1), door=True, color='#f4ead4', title='Door'); plain(D, 'vc_side', 0.75, 1.5, 'flat', 0.10)
for z in (1.35, 4.0):
    place(D, 'vc_win', (-0.92, -3.25, z), 0, lit=True)
    for s in (-1, 1): d = math.degrees(math.atan2(0.80, 0.58)); place(D, 'vc_nar', (-0.92 + s * 0.99, -2.85, z), s * d, lit=s < 0 or z > 3)
place(D, 'vc_win', (1.45, -2.5, 4.0), 0, lit=False); place(D, 'vc_door', (1.45, -2.5, 1.20), 0, lit=True)
for s in (-1, 1):
    for y in (-0.8, 1.4): [place(D, 'vc_side', (s * 2.45, y, z), s * 90) for z in (1.6, 4.2)]
b = D.new('vc_porch', 'Porch', '#f4ead4', WOOD, 'saw', '현관: 가는 기둥, 작은 박공 지붕, 난간.')
for x in (0.62, 2.28): b.box(x - 0.055, x + 0.055, -3.42, -3.31, 1.20, 3.55); b.box(x - 0.09, x + 0.09, -3.46, -3.27, 1.20, 1.42); b.box(x - 0.085, x + 0.085, -3.45, -3.28, 3.36, 3.56)
b.box(0.48, 2.45, -3.52, -2.45, 3.54, 3.74); b.prism([[0.42, 3.72], [2.50, 3.72], [1.46, 4.28]], 'xz', 2.45, 1.10)
for x in (0.62, 2.28): b.box(x - 0.03, x + 0.03, -3.36, -2.5, 1.92, 1.98); [b.box(x - 0.02, x + 0.02, -3.30 + 0.20 * i, -3.26 + 0.20 * i, 1.20, 1.93) for i in range(1, 4)]
D.put('vc_porch')
b = D.new('vc_step', 'Front stairs', '#b9ad9b', STONE, 'cast', '현관으로 오르는 계단 여섯 단(한 단 0.2).'); b.box(0.50, 2.42, -3.50, -2.4, -0.4, 1.20)
for i in range(5): b.box(0.62, 2.30, -3.50 - 0.28 * (i + 1), -3.45, -0.4, 1.0 - 0.2 * i)
D.put('vc_step'); b = D.new('vc_rail', 'Stair rails', '#f4ead4', WOOD, 'saw')
for x in (0.58, 2.34): b.prism([[-3.40, 1.92], [-3.40, 2.00], [-4.85, 0.98], [-4.85, 0.90]], 'yz', x - 0.03, 0.06); b.box(x - 0.06, x + 0.06, -4.90, -4.78, -0.3, 1.05); [b.prism([[-3.62 - 0.27 * i, 0.3], [-3.62 - 0.27 * i, 1.84 - 0.19 * i], [-3.66 - 0.27 * i, 1.81 - 0.19 * i], [-3.66 - 0.27 * i, 0.3]], 'yz', x - 0.02, 0.04) for i in range(4)]
D.put('vc_rail')
b = D.new('vc_lamp_g', 'Porch light', '#ffe0a4', GLASS, 'mold'); b.lathe([(0.05, 0), (0.09, 0.05), (0.07, 0.16)], 6); D.put('vc_lamp_g', (1.45, -3.0, 3.38))
b = D.new('vc_wreath', 'Door wreath', '#3f7048', FLOWER, '"weaving"'); b.prism(ngon(0.21, 9), 'xz', 0, 0.06, holes=poly(ngon(0.11, 9))); D.put('vc_wreath', (1.45, -2.55, 2.40))

# ═════════ 작은 기타(우쿨렐레): 원점은 몸통 가운데, 목이 위(+Z) ═════════
D.group('ukulele', (24, 40, 0))
half = [(0.0, -0.135), (0.055, -0.130), (0.092, -0.100), (0.100, -0.055), (0.084, -0.010), (0.066, 0.022), (0.064, 0.046), (0.074, 0.080), (0.068, 0.112), (0.040, 0.132), (0.0, 0.138)]
uo = [[x, z] for x, z in half] + [[-x, z] for x, z in reversed(half[1:-1])]
b = D.new('uk_side', 'Ukulele sides', '#7a4326', WOOD, 'bend', '구부린 옆판과 뒤판.'); b.prism(uo, 'xz', -0.028, 0.054); D.put('uk_side')
b = D.new('uk_top', 'Ukulele top', '#c98a4c', WOOD, 'saw', '밝은 앞판.'); b.prism([[x * 0.97, z * 0.97] for x, z in uo], 'xz', 0.024, 0.006); D.put('uk_top')
b = D.new('uk_dark', 'Sound hole, bridge, fingerboard', '#33201a', WOOD, 'saw'); b.prism(ngon(0.030, 12, 0, 0, 0.040), 'xz', 0.028, 0.004); b.box(-0.036, 0.036, -0.040, -0.028, -0.078, -0.062); b.box(-0.017, 0.017, -0.041, -0.030, 0.075, 0.345); D.put('uk_dark')
b = D.new('uk_neck', 'Neck and head', '#7a4326', WOOD, 'carve'); b.prism([[-0.016, 0.12], [0.016, 0.12], [0.018, 0.345], [0.034, 0.365], [0.030, 0.435], [0.012, 0.445], [-0.012, 0.445], [-0.030, 0.435], [-0.034, 0.365], [-0.018, 0.345]], 'xz', 0.008, 0.022); D.put('uk_neck')
b = D.new('uk_fret', 'Frets, strings and pegs', '#e6dcc4', STEEL, '"stringing"'); [b.box(-0.017, 0.017, -0.0425, -0.040, z, z + 0.003) for z in (0.30, 0.262, 0.228, 0.198, 0.171, 0.147)]; [b.box(x - 0.0008, x + 0.0008, -0.0455, -0.0440, -0.070, 0.350) for x in (-0.012, -0.004, 0.004, 0.012)]
for s in (-1, 1): [b.box(*sorted((s * 0.030, s * 0.050)), -0.024, -0.012, z, z + 0.014) for z in (0.380, 0.412)]
D.put('uk_fret')

# ═════════ 꽃목걸이: 원점은 목 가운데 ═════════
D.group('lei', (26, 40, 0))
for tag, col in (('lei_a', '#e0538a'), ('lei_b', '#fff3e4')):
    b = D.new(tag, 'Lei flower', col, FLOWER, '"growing"', '다섯 잎 꽃.'); b.prism([[(0.052 if i % 2 == 0 else 0.033) * math.cos(math.pi * i / 5), (0.052 if i % 2 == 0 else 0.033) * math.sin(math.pi * i / 5)] for i in range(10)], 'xy', 0.0, 0.004)
b = D.new('lei_c', 'Flower centre', '#f2b63c', FLOWER, '"growing"'); b.lathe([(0.015, 0.002), (0.006, 0.018)], 4)
b = D.new('lei_leaf', 'Leaf', '#4f8a4a', FLOWER, '"growing"'); b.prism([[0, 0.03], [0.03, 0.055], [0.075, 0.05], [0.04, 0.02]], 'xy', -0.004, 0.003)
N = 20
for i in range(N):
    a = 2 * math.pi * i / N; x, y = 0.185 * math.cos(a), 0.165 * math.sin(a); z = 0.0 + 0.10 * (y / 0.165) * 1.0 - 0.02; d = norm((x * 0.7, y * 0.9 - 0.02, 0.10)); q = (x, y - 0.03, z); xa = norm(cross((0, 0, 1), d)); D.put('lei_b' if i % 3 == 1 else 'lei_a', q, d, xa); D.put('lei_c', q, d, xa)
    if i % 3 == 0: D.put('lei_leaf', q, d, xa)
D.save()
