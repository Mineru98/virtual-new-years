"""숲속 찜질방의 대표 물건(황토 불가마, 안마의자)을 3D Builds 파일로 쓴다. 사용법: python3 generate.py <만들 폴더>
폴더 안에 kiln, chair가 생긴다. 앞이 -Y, 위가 +Z. 불가마의 원점은 뒷벽 아래 가운데이다."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pd import *
OUT = sys.argv[1]
CLAY = '"Yellow clay" (density: 1700 kg/m3)'; STONE = '"Granite" (density: 2650 kg/m3)'; WOOD = '"Cypress" (density: 450 kg/m3)'; IRON = '"Cast iron" (density: 7200 kg/m3)'; HIDE = '"Leather" (density: 900 kg/m3)'
mm = lambda v: f'{v * 1000:.0f} mm'
MOUTH = 0.86   # 가마 입구 가운데의 높이
R = 0.60       # 입구의 반지름

# ───────── 불가마 ─────────
D = Design(f'{OUT}/kiln', '황토 불가마', '둥근 입구에 돌을 두른 숯가마와 나무 문')
D.group('kiln', (0, 0, 0))
p = D.part('clay', 'Kiln body', '#c98a55', CLAY, '"plastering"').note('가마 몸: 황토를 손으로 바른 반구. 앞에 둥근 입구가 튀어나오고 밑에는 앉는 턱이 있다.')
p.raw(f'''  clay = sculpt([
    ball([0, 50 mm, 0], d: [3900 mm, 3300 mm, 5500 mm]),
    ball([0, -120 mm, {mm(MOUTH)}], d: [2500 mm, 3300 mm, 2300 mm], blend: 420 mm),
    limb([[0, -900 mm, {mm(MOUTH)}], [0, -1560 mm, {mm(MOUTH)}]], d: [[2050 mm, 500 mm, 1980 mm], [1880 mm, 320 mm, 1840 mm]], blend: 260 mm),
    slab(rect(4300 mm, 1500 mm, corner: 420 mm), 300 mm, on: xy, round: 120 mm, at: [0, -760 mm, 90 mm], blend: 160 mm),
    raise(ball([0, -500 mm, 900 mm], d: [5600 mm, 5600 mm, 5600 mm]), by: 22 mm, rough: 300 mm),
    cut(limb([[0, -2400 mm, {mm(MOUTH)}], [0, -700 mm, {mm(MOUTH)}]], d: [{mm(R * 2.04)}, {mm(R * 2.2)}]), blend: 60 mm),
    keep(slab(rect(6000 mm, 6000 mm), 6000 mm, on: xy, at: [0, -3000 mm, 3000 mm]), blend: 2 mm)
  ], blend: 120 mm, detail: 26 mm)'''); D.put('clay')
rng = random.Random(4)
for k, name in enumerate(('stone_a', 'stone_b', 'stone_c')):
    a, b, h = [(0.34, 0.27, 0.26), (0.29, 0.25, 0.24), (0.38, 0.24, 0.25)][k]
    p = D.part(name, 'Kiln stone', ['#8f867b', '#a3968a', '#7c746c'][k], STONE, '"weathering"').note('입구를 두른 냇돌.')
    cuts = []
    for i in range(6):
        t = 2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / 6; d = rng.uniform(0.84, 0.97); x, y = math.cos(t), math.sin(t); reach = d * (a * b / 4) / math.sqrt((b / 2 * x) ** 2 + (a / 2 * y) ** 2)
        cuts.append(f'cut(slab(rect(900 mm, 900 mm), 900 mm, on: yz, turn: [0, {-rng.uniform(2, 14):.1f} deg, {math.degrees(t):.1f} deg], at: [{mm(x * (reach + 0.45))}, {mm(y * (reach + 0.45))}, 0]), blend: 18 mm)')
    p.raw(f'  rock = sculpt([ball([0, 0, 0], d: [{mm(a)}, {mm(b)}, {mm(h)}]), ' + ', '.join(cuts) + f', raise(ball([0, 0, 0], d: 1200 mm), by: 7 mm, rough: 70 mm)], blend: 30 mm, detail: 6 mm)')
count = 17
for i in range(count):
    t = 2 * math.pi * (i + 0.5) / count + rng.uniform(-0.03, 0.03); r = R + 0.135
    c, s = math.cos(t), math.sin(t); D.put(('stone_a', 'stone_b', 'stone_c')[(i * 2) % 3], (r * c, -1.70 + rng.uniform(-0.03, 0.03), MOUTH + r * s), norm((0, -1, 0)), norm((-s, 0, c)))
for i in range(13):
    x = -2.02 + i * 0.337
    if abs(x) < 0.5: continue
    D.turn(('stone_b', 'stone_c', 'stone_a')[i % 3], (x, -1.50 + 0.16 * (x / 2) ** 2 + rng.uniform(-0.03, 0.03), 0.10), rng.uniform(0, 180))
D.group('door', (0, 0, 0))
p = D.part('disc', 'Kiln door', '#7a4f30', WOOD, 'saw').note('가마 문: 두꺼운 널을 이어 둥글게 오린 문. 옆으로 굴려서 연다. 원점은 문 가운데.')
for k in range(-4, 5):
    x0, x1 = k * 0.138 - 0.066, k * 0.138 + 0.066; q = max(abs(x0), abs(x1)); w = lambda x: math.sqrt(max(0.0004, 0.625 ** 2 - x * x))
    p.prism([[x0, -w(x0)], [x1, -w(x1)], [x1, w(x1)], [x0, w(x0)]], 'xz', -0.035 if k % 2 else -0.03, 0.07)
D.put('disc')
p = D.part('band', 'Door irons', '#3a3532', IRON, 'forge').note('널을 묶은 쇠띠와 고리 손잡이.')
for z in (-0.3, 0.3): w = math.sqrt(0.62 ** 2 - (abs(z) + 0.035) ** 2); p.box(-w, w, -0.062, -0.028, z - 0.035, z + 0.035)
ring = [[0.10 * math.cos(2 * math.pi * k / 12), -0.075, -0.05 + 0.10 * math.sin(2 * math.pi * k / 12)] for k in range(13)]; p.sweep(ring, ngon(0.013, 6), up=(0, 1, 0)); p.box(-0.03, 0.03, -0.09, -0.028, 0.03, 0.07); D.put('band')
D.save()

# ───────── 안마의자 ─────────
D = Design(f'{OUT}/chair', '안마의자', '둥글게 감싸는 옆판과 폭신한 등받이, 종아리 받침')
D.group('chair', (0, 0, 0))
p = D.part('shell', 'Chair shell', '#5b3b2e', HIDE, 'mold').note('바깥 껍데기: 양옆이 팔걸이로 이어지는 둥근 옆판과 뒤판.')
p.raw('''  shell = sculpt([
    slab(spline([[-430 mm, 90 mm], [-470 mm, 300 mm], [-400 mm, 560 mm], [-180 mm, 640 mm], [90 mm, 690 mm], [230 mm, 900 mm], [400 mm, 1120 mm], [560 mm, 1090 mm], [590 mm, 760 mm], [470 mm, 330 mm], [330 mm, 70 mm], [-60 mm, 30 mm]]), 130 mm, on: yz, round: 110 mm, at: [345 mm, 0, 0], pair: true),
    slab(spline([[330 mm, 120 mm], [440 mm, 90 mm], [620 mm, 1080 mm], [540 mm, 1160 mm], [440 mm, 1050 mm]]), 660 mm, on: yz, round: 90 mm),
    slab(rect(640 mm, 700 mm, corner: 60 mm), 180 mm, on: xy, round: 60 mm, at: [0, 0, 130 mm])
  ], blend: 50 mm, detail: 9 mm)'''); D.put('shell')
p = D.part('pad', 'Chair pads', '#d8b48c', HIDE, 'sew').note('폭신한 앉는 자리와 등받이. 가로로 누빈 골이 있다.')
p.raw('''  pad = sculpt([
    slab(rect(560 mm, 620 mm, corner: 80 mm), 160 mm, on: xy, round: 110 mm, at: [0, -40 mm, 360 mm]),
    group([
      slab(rect(560 mm, 860 mm, corner: 110 mm), 170 mm, on: xz, round: 120 mm),
      slab(rect(120 mm, 620 mm, corner: 50 mm), 120 mm, on: xz, round: 90 mm, at: [235 mm, -70 mm, -40 mm], pair: true, blend: 40 mm),
      ball([0, -95 mm, 330 mm], d: [400 mm, 130 mm, 190 mm], blend: 20 mm)
    ], at: [0, 350 mm, 770 mm], turn: [-15 deg, 0, 0], blend: 40 mm),
    group([
      slab(rect(560 mm, 420 mm, corner: 80 mm), 150 mm, on: xz, round: 100 mm),
      cut(limb([[130 mm, -110 mm, -260 mm], [130 mm, -110 mm, 260 mm]], d: 170 mm, pair: true), blend: 40 mm)
    ], at: [0, -420 mm, 240 mm], turn: [-14 deg, 0, 0], blend: 30 mm)
  ], blend: 40 mm, detail: 8 mm)'''); D.put('pad')
p = D.part('trim', 'Chair trim', '#b98a4a', '"Brass" (density: 8500 kg/m3)', 'bend').note('팔걸이의 조작판과 테.')
p.raw('  trim = sculpt([slab(rect(76 mm, 190 mm, corner: 24 mm), 14 mm, on: xy, round: 10 mm, at: [345 mm, -190 mm, 652 mm], turn: [6 deg, 0, 0])], detail: 4 mm)'); D.put('trim')
D.save()
