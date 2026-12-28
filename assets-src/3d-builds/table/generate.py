"""새해 상차림과 놀이(소반, 윷놀이 멍석, 윷가락, 카페 탁자, 떡국, 붕어빵, 어묵 꼬치)를 3D Builds 파일로 쓴다."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '/root/work/models/lib')
from pd import *
CHINA = '"Porcelain" (density: 2400 kg/m3)'; FOOD = '"Food" (density: 1000 kg/m3)'; BRASS = '"Brass" (density: 8500 kg/m3)'; STRAW = '"Rice straw" (density: 200 kg/m3)'
D = Design(sys.argv[1], '새해 상차림과 윷놀이', '왼쪽부터 소반, 멍석, 윷가락, 카페 탁자, 떡국, 붕어빵, 어묵 꼬치')
rng = random.Random(11)
def ell(a, b, k, start=0, cx=0, cy=0): return ngon(a, k, start, cx, cy, b)

# ───────── 떡국 한 그릇 ─────────
p = D.part('soup_bowl', 'Rice cake soup bowl', '#f2efe8', CHINA, 'mold then "firing"').note('떡국 그릇: 굽이 있는 흰 사기그릇.')
p.lathe([(0.042, 0), (0.044, 0.010), (0.080, 0.036), (0.097, 0.070), (0.100, 0.076)], 18); p.bowl([(0.05, 0.030), (0.088, 0.058), (0.094, 0.078)], 18)
p = D.part('soup_broth', 'Clear broth', '#eadfc2', FOOD, 'cast').note('뽀얀 국물.'); p.lathe([(0.082, 0.050), (0.0885, 0.0605)], 18)
p = D.part('soup_cake', 'Sliced rice cake', '#fdfbf4', FOOD, 'cut').note('어슷하게 썬 흰 떡.'); p.prism(ell(0.022, 0.0145, 8), 'xy', -0.004, 0.0075)
p = D.part('soup_egg', 'Egg strip', '#f0c044', FOOD, 'cut').note('노란 지단.'); p.box(-0.017, 0.017, -0.003, 0.003, -0.002, 0.003)
p = D.part('soup_leek', 'Green onion ring', '#6fa84a', FOOD, 'cut').note('송송 썬 파.'); p.prism(ngon(0.0065, 5), 'xy', -0.002, 0.006)
p = D.part('soup_seaweed', 'Seaweed strip', '#1f2a24', FOOD, 'cut').note('김 가루.'); p.box(-0.013, 0.013, -0.0025, 0.0025, -0.001, 0.002)
p = D.part('soup_beef', 'Beef', '#7a4a34', FOOD, 'cut').note('볶은 고기 고명.'); p.box(-0.009, 0.009, -0.006, 0.006, -0.003, 0.006, chamfer=0.002)
def soup(at, deg=0):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    def put(name, x, y, z, a, tilt=0.0): D.put(name, (at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z), norm((tilt * math.cos(a), tilt * math.sin(a), 1)), norm(cross((0, 1, 0), norm((tilt * math.cos(a), tilt * math.sin(a), 1)))) if tilt else (math.cos(a), math.sin(a), 0))
    D.turn('soup_bowl', at, deg); D.turn('soup_broth', at, deg)
    for i, (x, y, a) in enumerate([(-0.052, 0.018, 0.4), (-0.030, -0.046, 1.9), (0.022, -0.056, 0.2), (0.057, -0.012, 1.3), (0.044, 0.040, -0.5), (-0.008, 0.058, 0.9), (-0.058, -0.022, 2.4), (0.026, 0.006, 2.0), (-0.020, 0.020, 0.0)]): put('soup_cake', x, y, 0.0625 + 0.0022 * (i % 3), a)
    for x, y, a in ((0.002, -0.014, 0.5), (0.010, -0.006, -0.3), (-0.004, 0.000, 1.2), (0.014, -0.018, 1.0)): put('soup_egg', x, y, 0.0715, a)
    for x, y, a in ((0.030, 0.020, 0), (-0.036, 0.002, 0), (-0.010, -0.040, 0), (0.040, -0.034, 0), (0.008, 0.036, 0)): put('soup_leek', x, y, 0.0705, a)
    for x, y, a in ((-0.018, -0.006, 2.2), (-0.012, 0.006, 0.4), (0.020, 0.012, 1.5)): put('soup_seaweed', x, y, 0.0735, a)
    for x, y, a in ((-0.006, -0.022, 0.3), (0.006, 0.014, 1.0)): put('soup_beef', x, y, 0.071, a)

# ───────── 소반 ─────────
D.group('soban', (0, 0, 0))
p = D.part('soban_top', 'Dining table top', '#6b3a22').note('소반 상판: 열두 모 둥근 판에 낮은 테가 둘렸다.')
p.lathe([(0.405, 0.270), (0.445, 0.284), (0.450, 0.320)], 24); p.bowl([(0.418, 0.302), (0.432, 0.322)], 24); D.put('soban_top')
p = D.part('soban_apron', 'Table apron', '#5d301c').note('운각: 상판 아래를 두른 물결 모양 널.')
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12; r = 0.355; t = (-math.sin(a), math.cos(a)); w = 0.0978
    for u in (0,):
        o = [[-w, 0.274], [-w, 0.235], [-w * 0.55, 0.248], [0, 0.222], [w * 0.55, 0.248], [w, 0.235], [w, 0.274]]
        f = p.id('spot'); q = p.id('cross'); b = p.id('leaf')
        p.raw(f'  frame {f} = place(origin: {pt([r * math.cos(a), r * math.sin(a), 0])}, z: {unit((math.cos(a), math.sin(a), 0))}, x: {unit((t[0], t[1], 0))})\n  sketch {q} on {f} {{ outline = polygon({pts([[x, z] for x, z in o])}) }}\n  {b} = extrude({q}, 12 mm)')
D.put('soban_apron')
p = D.part('soban_leg', 'Curved leg', '#6b3a22').note('호족 다리: 위는 불룩하고 아래로 갈수록 오므라들다 발끝이 살짝 밖을 본다.')
p.sweep([[0, -0.335, 0.285], [0, -0.372, 0.235], [0, -0.372, 0.170], [0, -0.340, 0.095], [0, -0.322, 0.045], [0, -0.340, 0.012], [0, -0.365, 0.0]], [[-0.022, -0.016], [0.022, -0.016], [0.016, 0.016], [-0.016, 0.016]], up=(0, -1, 0))
for k in range(4): D.turn('soban_leg', (0, 0, 0), 45 + 90 * k)
p = D.part('soban_rail', 'Leg stretcher', '#5d301c').note('족대: 다리를 서로 잇는 가로 나무.')
r = 0.322
for k in range(4):
    a, b = math.radians(-45 + 90 * k), math.radians(45 + 90 * k); p.beam([r * math.cos(a), r * math.sin(a), 0.055], [r * math.cos(b), r * math.sin(b), 0.055], [[-0.010, -0.012], [0.010, -0.012], [0.010, 0.012], [-0.010, 0.012]])
D.put('soban_rail')
T = 0.302
for x, d in ((-0.225, 10), (0.135, 140)): soup((x, -0.185, T), d)
p = D.part('spoon', 'Brass spoon', '#c79a4e', BRASS, 'forge').note('놋숟가락.')
p.lathe([(0.012, 0), (0.021, 0.005), (0.022, 0.0075)], 8, at=(0, 0.065, 0), squash=1.35); p.box(-0.0032, 0.0032, -0.10, 0.045, 0.002, 0.0062)
p = D.part('chopstick', 'Brass chopstick', '#c79a4e', BRASS, 'forge').note('놋젓가락.'); p.prism([[-0.0025, 0.095], [0.0025, 0.095], [0.0036, -0.10], [-0.0036, -0.10]], 'xy', 0, 0.005)
for x0 in (-0.225, 0.135):
    x = x0 + 0.125; D.turn('spoon', (x, -0.17, T), -4); D.turn('chopstick', (x + 0.030, -0.17, T), -3); D.turn('chopstick', (x + 0.040, -0.17, T), -5)
p = D.part('plate', 'Plate', '#eef0ea', CHINA, 'mold then "firing"').note('전 접시.'); p.lathe([(0.075, 0), (0.105, 0.014), (0.108, 0.018)], 16); p.bowl([(0.078, 0.007), (0.103, 0.020)], 16); D.put('plate', (-0.10, 0.135, T))
p = D.part('jeon', 'Zucchini pancake', '#ecc766', FOOD, 'fold then "frying"').note('애호박전: 달걀옷 속에 초록 호박이 비친다.'); p.lathe([(0.030, 0), (0.032, 0.005), (0.027, 0.010)], 9)
q = D.part('jeon_green', 'Zucchini slice', '#9dbb62', FOOD, 'cut').note('호박 조각.'); q.prism(ngon(0.019, 8), 'xy', 0.0085, 0.0028)
q = D.part('jeon_red', 'Chili slice', '#c23a2a', FOOD, 'cut').note('붉은 고추 고명.'); q.prism(ngon(0.0065, 5), 'xy', 0.0105, 0.002)
spots = [(-0.040, -0.028, 0), (0.024, -0.042, 0), (0.048, 0.016, 0), (0.002, 0.048, 0), (-0.050, 0.030, 0), (0.0, 0.0, 0.0095)]
for i, (x, y, z) in enumerate(spots):
    for name in ('jeon', 'jeon_green') + (('jeon_red',) if i % 2 else ()): D.turn(name, (-0.10 + x, 0.135 + y, T + 0.008 + z), 25 * i)
p = D.part('small_dish', 'Small dish', '#e9ece8', CHINA, 'mold then "firing"').note('김치 보시기와 간장 종지.'); p.lathe([(0.030, 0), (0.052, 0.022), (0.056, 0.030)], 12); p.bowl([(0.034, 0.012), (0.051, 0.032)], 12); D.put('small_dish', (0.115, 0.165, T)); D.put('small_dish', (0.0, 0.005, T))
p = D.part('kimchi', 'Kimchi', '#c8402a', FOOD, 'cut').note('썬 배추김치: 붉은 잎과 흰 줄기.'); p.box(-0.014, 0.014, -0.011, 0.011, 0, 0.012, chamfer=0.004)
for x, y, z, d, t in ((-0.020, -0.012, 0.016, 10, 0.15), (0.016, -0.018, 0.016, 50, -0.1), (0.018, 0.016, 0.016, -20, 0.1), (-0.014, 0.020, 0.016, 80, -0.2), (0.0, 0.0, 0.026, 30, 0.1)): a = math.radians(d); D.put('kimchi', (0.115 + x, 0.165 + y, T + z), norm((t * math.sin(a), t * math.cos(a), 1)), norm(cross((0, 1, 0), norm((t * math.sin(a), t * math.cos(a), 1)))))
p = D.part('soy', 'Soy sauce', '#3a1f14', FOOD, 'cast').note('초간장.'); p.lathe([(0.036, 0.014), (0.043, 0.020)], 12); D.put('soy', (0.0, 0.005, T))
p = D.part('punch_cup', 'Cinnamon punch cup', '#e6e8e2', CHINA, 'mold then "firing"').note('수정과 잔.'); p.lathe([(0.024, 0), (0.034, 0.018), (0.036, 0.046)], 12); p.bowl([(0.026, 0.024), (0.0335, 0.050)], 12)
p = D.part('punch', 'Cinnamon punch', '#7a2f1a', FOOD, 'cast').note('수정과.'); p.lathe([(0.027, 0.028), (0.0325, 0.038)], 12)
p = D.part('pine_nut', 'Pine nut', '#f1dfb0', FOOD, '"growing"').note('잣.'); p.prism(ell(0.0055, 0.003, 5), 'xy', 0.036, 0.004)
for x, y in ((0.275, 0.055), (-0.290, 0.030)):
    D.put('punch_cup', (x, y, T)); D.put('punch', (x, y, T))
    for u, v, d in ((0.006, 0.008, 20), (-0.010, 0.002, 80), (0.004, -0.010, 140)): D.turn('pine_nut', (x + u, y + v, T), d)

# ───────── 윷놀이 멍석 ─────────
D.group('mat', (2.2, 0, 0))
p = D.part('mat_rows', 'Straw mat rows', '#c9a868', STRAW, '"weaving"').note('멍석: 굵은 짚 새끼를 나란히 엮었다. 줄마다 살짝 볼록하다.')
R = 32; w = 1.52 / R
for i in range(R):
    x = -0.76 + w * i + w / 2; p.prism([[x - w / 2 - 0.0008, 0.0], [x - w / 2 + 0.004, 0.012], [x - w * 0.18, 0.020], [x + w * 0.18, 0.020], [x + w / 2 - 0.004, 0.012], [x + w / 2 + 0.0008, 0.0]], 'xz', -0.755, 1.51)
D.put('mat_rows')
p = D.part('mat_ties', 'Straw ties', '#b08d4e', STRAW, '"weaving"').note('멍석을 가로로 엮은 줄.')
for y in (-0.62, -0.44, 0.44, 0.62, -0.26, -0.08, 0.10, 0.27): p.box(-0.76, 0.76, y - 0.006, y + 0.006, 0.010, 0.0225)
D.put('mat_ties')
p = D.part('mat_border', 'Mat border', '#a98345', STRAW, '"braiding"').note('멍석 테두리: 땋은 새끼.')
o = [[-0.80, -0.80], [0.80, -0.80], [0.80, 0.80], [-0.80, 0.80]]
sec = [[-0.028, 0.0], [0.028, 0.0], [0.022, 0.024], [0.0, 0.033], [-0.022, 0.024]]
for a, b in (([-0.80, -0.775, 0], [0.80, -0.775, 0]), ([0.80, 0.775, 0], [-0.80, 0.775, 0]), ([0.775, -0.80, 0], [0.775, 0.80, 0]), ([-0.775, 0.80, 0], [-0.775, -0.80, 0])): p.beam(a, b, sec)
D.put('mat_border')
Y0 = 0.40; B = 0.021
p = D.part('yut_board', 'Yut board', '#efe3c6', '"Linen" (density: 600 kg/m3)', 'cut then sew').note('말판: 한지 색 네모 판. 칸은 바깥 스물, 대각선 여덟, 가운데 하나, 모두 스물아홉.')
p.box(-0.29, 0.29, Y0 - 0.29, Y0 + 0.29, B - 0.012, B + 0.006, chamfer=0.003); D.put('yut_board')
p = D.part('yut_edge', 'Board edge', '#8b3a2a', '"Linen" (density: 600 kg/m3)', 'sew').note('말판 테.'); p.prism(f'rect(600 mm, 600 mm, center: {pt([0, Y0])})', 'xy', B - 0.010, 0.0185, holes=f'rect(564 mm, 564 mm, center: {pt([0, Y0])})'); D.put('yut_edge')
S = 0.225; pts29 = []; big = []
C = [(S, -S), (S, S), (-S, S), (-S, -S)]
for i in range(4):
    a, b = C[i], C[(i + 1) % 4]
    for k in range(5): q = (a[0] + (b[0] - a[0]) * k / 5, a[1] + (b[1] - a[1]) * k / 5); (big if k == 0 else pts29).append(q)
for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
    for k in (1, 2): pts29.append((sx * S * k / 3, sy * S * k / 3))
big.append((0, 0))
p = D.part('yut_line', 'Board lines', '#7d5a3c', '"Ink" (density: 1000 kg/m3)', 'coat').note('말판의 길.')
for a, b in ((C[0], C[1]), (C[1], C[2]), (C[2], C[3]), (C[3], C[0]), (C[0], C[2]), (C[1], C[3])): p.beam([a[0], a[1] + Y0, B + 0.004], [b[0], b[1] + Y0, B + 0.004], [[-0.0028, 0], [0.0028, 0], [0.0028, 0.0035], [-0.0028, 0.0035]])
D.put('yut_line')
p = D.part('yut_dot', 'Board spots', '#2c4a72', '"Ink" (density: 1000 kg/m3)', 'coat').note('작은 칸.')
for x, y in pts29: p.prism(ngon(0.0145, 8, 0, x, y + Y0), 'xy', B + 0.004, 0.0050)
D.put('yut_dot')
p = D.part('yut_big', 'Corner spots', '#c2402f', '"Ink" (density: 1000 kg/m3)', 'coat').note('모서리와 가운데의 큰 칸.')
for x, y in big: p.prism(ngon(0.027, 10, 0, x, y + Y0), 'xy', B + 0.004, 0.0056)
D.put('yut_big')

# ───────── 윷가락 ─────────
D.group('stick', (3.6, 0, 0))
p = D.part('yut_wood', 'Yut stick', '#d2a56a', '"Birch" (density: 650 kg/m3)').note('윷가락: 둥근 나무를 반으로 가른 모양. 아래가 평평하고 끝이 조금 가늘다.')
r = 0.0165; z0 = -0.0075
half = lambda k: [[r * k * math.cos(math.pi * i / 5), z0 + r * k * math.sin(math.pi * i / 5)] for i in range(6)]
for name, x, k in (('a', -0.100, 0.72), ('b', -0.088, 0.95), ('c', 0.0, 1.0), ('d', 0.088, 0.95), ('e', 0.100, 0.72)): p.raw(f'  sketch cut_{name} on yz({n(x)}) {{ outline = polygon({pts(half(k))}) }}')
for a, b in ('ab', 'bc', 'cd', 'de'): p.raw(f'  part_{a} = loft([cut_{a}, cut_{b}])')
D.put('yut_wood')
p = D.part('yut_mark', 'Yut marks', '#4a2c1a', '"Ink" (density: 1000 kg/m3)', 'engrave').note('등에 새긴 가위표 셋.')
q = r + 0.0002
for cx in (-0.045, 0.0, 0.045):
    for s in (-1, 1): p.sweep([[cx + s * 0.013 * math.sin(t) , q * math.sin(t), z0 + q * math.cos(t)] for t in (-0.94, -0.31, 0.31, 0.94)], [[-0.0018, -0.0014], [0.0018, -0.0014], [0, 0.0007]])
D.put('yut_mark')

# ───────── 카페 탁자 ─────────
D.group('tea', (5.0, 0, 0))
p = D.part('cafe_table', 'Round table', '#9c6b45').note('둥근 카페 탁자: 나무 상판.'); p.lathe([(0.36, 0.565), (0.385, 0.575), (0.385, 0.592), (0.375, 0.600)], 24); D.put('cafe_table')
p = D.part('cafe_foot', 'Table foot', '#33383b', '"Cast iron" (density: 7200 kg/m3)', 'cast').note('탁자의 쇠 기둥과 받침.'); p.lathe([(0.21, -0.02), (0.21, 0.015), (0.06, 0.045), (0.026, 0.09), (0.026, 0.52), (0.10, 0.568)], 14); D.put('cafe_foot')
p = D.part('chair_seat', 'Chair seat', '#a87a50').note('의자 좌판과 푹신한 방석.'); p.lathe([(0.17, 0.375), (0.195, 0.385), (0.195, 0.405)], 16); D_ = p
p = D.part('chair_pad', 'Chair cushion', '#c25a4a', '"Wool" (density: 250 kg/m3)', 'sew').note('방석.'); p.lathe([(0.180, 0.402), (0.190, 0.415), (0.182, 0.428), (0.12, 0.436)], 16)
p = D.part('chair_frame', 'Bentwood frame', '#7a4d30').note('나무를 휘어 만든 의자 뼈대: 등받이 고리와 다리 넷. 등이 +Y 쪽이다.')
sq = ngon(0.014, 6)
p.sweep([[-0.155, 0.10, 0.36], [-0.165, 0.165, 0.55], [-0.15, 0.20, 0.72], [-0.09, 0.222, 0.82], [0.0, 0.23, 0.85], [0.09, 0.222, 0.82], [0.15, 0.20, 0.72], [0.165, 0.165, 0.55], [0.155, 0.10, 0.36]], sq, up=(0, 1, 0))
p.sweep([[-0.085, 0.145, 0.39], [-0.085, 0.178, 0.56], [-0.05, 0.198, 0.68], [0.0, 0.205, 0.72], [0.05, 0.198, 0.68], [0.085, 0.178, 0.56], [0.085, 0.145, 0.39]], ngon(0.010, 5), up=(0, 1, 0))
for sx in (-1, 1):
    for sy in (-1, 1): p.beam([sx * 0.125, sy * 0.115, 0.385], [sx * 0.165, sy * 0.16, -0.02], sq, up=(0, 1, 0))
for k in range(4):
    a, b = math.radians(45 + 90 * k), math.radians(135 + 90 * k); p.beam([0.198 * math.cos(a), 0.198 * math.sin(a), 0.16], [0.198 * math.cos(b), 0.198 * math.sin(b), 0.16], ngon(0.008, 5))
for sx in (-1, 1):
    for name in ('chair_seat', 'chair_pad', 'chair_frame'): D.turn(name, (sx * 0.62, 0, 0), -90 * sx)
T = 0.600
p = D.part('saucer', 'Saucer', '#f1ede4', CHINA, 'mold then "firing"').note('찻잔 받침.'); p.lathe([(0.030, 0), (0.058, 0.008), (0.060, 0.011)], 14)
p = D.part('teacup', 'Teacup', '#f1ede4', CHINA, 'mold then "firing"').note('찻잔과 손잡이.'); p.lathe([(0.018, 0.008), (0.032, 0.026), (0.037, 0.052)], 12); p.bowl([(0.022, 0.026), (0.0345, 0.055)], 12); p.sweep([[0.032, 0, 0.044], [0.052, 0, 0.045], [0.054, 0, 0.030], [0.028, 0, 0.022]], ngon(0.0035, 4), up=(0, 1, 0))
p = D.part('tea', 'Tea', '#a5562a', FOOD, 'cast').note('차.'); p.lathe([(0.026, 0.033), (0.0325, 0.044)], 12)
for x, y, d in ((-0.21, -0.03, 200), (0.21, -0.03, -20)):
    for name in ('saucer', 'teacup', 'tea'): D.turn(name, (x, y, T), d)
p = D.part('cake_plate', 'Cake plate', '#e8ece9', CHINA, 'mold then "firing"').note('케이크 접시.'); p.lathe([(0.05, 0), (0.108, 0.010), (0.112, 0.014)], 18); D.put('cake_plate', (0, 0.07, T))
def slab(name, title, color, z0, z1, text, r=0.082):
    p = D.parts.get(name) or D.part(name, title, color, FOOD, 'cast then cut').note(text)
    a0 = math.radians(-60); poly = [[0.0, 0.0]] + [[r * math.cos(a0 + math.radians(i * 20)), r * math.sin(a0 + math.radians(i * 20))] for i in range(16)]
    p.prism(poly, 'xy', z0, z1 - z0); return p
for z0, z1 in ((0.0, 0.004), (0.026, 0.034), (0.056, 0.066)): slab('cake_cream', 'Cake cream', '#fbf5ea', z0, z1, '생크림 층. 한 조각을 잘라 낸 딸기 케이크.')
for z0, z1 in ((0.004, 0.026), (0.034, 0.056)): slab('cake_sponge', 'Cake sponge', '#ecc987', z0, z1, '카스텔라 층.')
D.turn('cake_cream', (0, 0.07, T + 0.012), -80); D.turn('cake_sponge', (0, 0.07, T + 0.012), -80)
p = D.part('strawberry', 'Strawberry', '#d6302e', FOOD, '"growing"').note('딸기.'); p.lathe([(0.008, 0.0), (0.0155, 0.007), (0.0125, 0.020), (0.003, 0.030)], 8)
p = D.part('dollop', 'Cream dollop', '#fffaf0', FOOD, 'cast').note('짜 올린 크림.'); p.lathe([(0.013, 0.0), (0.012, 0.007), (0.002, 0.018)], 7)
for i in range(7):
    a = math.radians(-80 - 60 + 22 + 44 * i); D.put('strawberry' if i % 2 == 0 else 'dollop', (0.058 * math.cos(a), 0.07 + 0.058 * math.sin(a), T + 0.077))
D.put('strawberry', (0, 0.085, T + 0.077))
p = D.part('fork', 'Fork', '#d7dadc', '"Steel" (density: 7850 kg/m3)', 'stamp').note('작은 포크.'); p.box(-0.003, 0.003, -0.06, 0.02, 0, 0.0035); p.prism([[-0.004, 0.018], [0.004, 0.018], [0.009, 0.032], [0.009, 0.062], [0.005, 0.062], [0.005, 0.038], [-0.005, 0.038], [-0.005, 0.062], [-0.009, 0.062], [-0.009, 0.032]], 'xy', 0, 0.0035)
for x, d in ((-0.10, 12), (0.10, -12)): D.turn('fork', (x, -0.12, T), d)
p = D.part('vase', 'Small vase', '#8fb0a6', CHINA, 'mold then "firing"').note('작은 꽃병.'); p.lathe([(0.022, 0), (0.030, 0.02), (0.012, 0.055), (0.015, 0.066)], 9); D.put('vase', (0.03, 0.26, T))
p = D.part('camellia', 'Camellia', '#cf3b3f', FOOD, '"growing"').note('겨울 동백 한 송이와 잎.'); p.lathe([(0.008, 0.075), (0.024, 0.088), (0.018, 0.100)], 7); D.put('camellia', (0.03, 0.26, T))
p = D.part('leaf', 'Leaf', '#3f7046', FOOD, '"growing"').note('동백 잎.'); p.beam([0.0, 0, 0.066], [0.045, 0, 0.086], [[-0.010, 0], [0, -0.002], [0.010, 0], [0, 0.002]])
for d in (30, 170): D.turn('leaf', (0.03, 0.26, T), d)

# ───────── 하나씩 드는 음식 ─────────
D.group('bowl', (6.8, 0, 0)); soup((0, 0, 0))
D.group('bun', (7.4, 0, 0))
p = D.part('fish_bun', 'Fish-shaped bun', '#c98a45', '"Bread" (density: 350 kg/m3)', 'mold then "baking"').note('붕어빵: 납작하게 누워 있고 머리가 -X, 배가 -Y 쪽이다.')
p.raw('''  bun = sculpt([
    slab(spline([[-68 mm, 2 mm], [-52 mm, 24 mm], [-20 mm, 36 mm], [16 mm, 27 mm], [40 mm, 11 mm], [40 mm, -9 mm], [14 mm, -26 mm], [-22 mm, -34 mm], [-54 mm, -20 mm]]), 34 mm, on: xy, round: 30 mm, at: [0, 0, 17 mm]),
    slab(polygon([[30 mm, 6 mm], [72 mm, 33 mm], [60 mm, 1 mm], [70 mm, -31 mm], [30 mm, -6 mm]], corner: 6 mm), 22 mm, on: xy, round: 16 mm, at: [0, 0, 15 mm], blend: 12 mm),
    slab(polygon([[-22 mm, 30 mm], [2 mm, 45 mm], [16 mm, 24 mm]], corner: 5 mm), 14 mm, on: xy, round: 10 mm, at: [0, 0, 16 mm], blend: 8 mm),
    cut([limb([[-36 mm, 30 mm, 34 mm], [-28 mm, 0, 34 mm], [-38 mm, -28 mm, 34 mm]], d: 5 mm), limb([[-12 mm, 28 mm, 34 mm], [-4 mm, 0, 34 mm], [-12 mm, -26 mm, 34 mm]], d: 5 mm), limb([[12 mm, 24 mm, 34 mm], [20 mm, 0, 34 mm], [12 mm, -22 mm, 34 mm]], d: 5 mm), limb([[48 mm, 10 mm, 28 mm], [66 mm, 22 mm, 24 mm]], d: 4 mm), limb([[48 mm, -8 mm, 28 mm], [64 mm, -20 mm, 24 mm]], d: 4 mm)], on_surface: 0, blend: 4 mm),
    cut([limb([[-36 mm, 30 mm, 0], [-28 mm, 0, 0], [-38 mm, -28 mm, 0]], d: 5 mm), limb([[-12 mm, 28 mm, 0], [-4 mm, 0, 0], [-12 mm, -26 mm, 0]], d: 5 mm), limb([[12 mm, 24 mm, 0], [20 mm, 0, 0], [12 mm, -22 mm, 0]], d: 5 mm)], on_surface: 0, blend: 4 mm),
    ball([-50 mm, 8 mm, 27 mm], d: [11 mm, 11 mm, 8 mm], blend: 2 mm),
    ball([-50 mm, 8 mm, 7 mm], d: [11 mm, 11 mm, 8 mm], blend: 2 mm)
  ], blend: 8 mm, detail: 1 mm)''')
D.put('fish_bun')
D.group('skewer', (7.9, 0, 0))
p = D.part('skewer_cake', 'Folded fishcake', '#dcae6e', FOOD, 'fold').note('어묵 꼬치: 납작한 어묵을 물결로 접어 꿰었다.')
wave = []
for i in range(7):
    s = 1 if i % 2 == 0 else -1; z = 0.125 + 0.024 * i; wave += [[s * 0.024, z - 0.006], [s * 0.031, z - 0.002], [s * 0.033, z + 0.006], [s * 0.030, z + 0.013], [s * 0.022, z + 0.017]]
p.prism(f'stroke({pts(wave)}, width: 12 mm)', 'xz', -0.027, 0.054); D.put('skewer_cake')
p = D.part('skewer_stick', 'Bamboo stick', '#e2c58c', '"Bamboo" (density: 700 kg/m3)', 'cut').note('대나무 꼬치: 손잡이가 아래.'); p.lathe([(0.0042, 0.0), (0.0042, 0.290), (0.0015, 0.302)], 6); D.put('skewer_stick')
D.save()
import json
json.dump(dict(yut_spots=[[round(x, 4), round(B + 0.0096, 4), round(-(y + Y0), 4)] for x, y in big[:4] + pts29 + big[4:]]), open(sys.argv[1] + '/spots.json', 'w'))
