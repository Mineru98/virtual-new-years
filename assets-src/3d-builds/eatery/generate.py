"""항구 밥집의 대표 물건(대게, 대게 찜통, 굴)을 3D Builds 파일로 쓴다. 사용법: python3 generate.py <만들 폴더>
폴더 안에 crab, steamer, oyster 세 가지가 생긴다. 앞이 -Y, 위가 +Z."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pd import *
OUT = sys.argv[1]
SHELL = '"Shell" (density: 1400 kg/m3)'; STEEL = '"Aluminium" (density: 2700 kg/m3)'; WOOD = '"Cypress" (density: 450 kg/m3)'; FOOD = '"Food" (density: 1000 kg/m3)'

# ───────── 대게 ─────────
D = Design(f'{OUT}/crab', '쪄 낸 대게', '긴 다리 여덟 개와 집게발 두 개를 펼친 대게')
D.group('crab', (0, 0, 0))
p = D.part('shell', 'Crab shell', '#d9542b', SHELL, '"growing"').note('등딱지: 앞이 좁고 뒤가 넓은 둥근 세모. 등에 오톨도톨한 돌기.')
p.raw('''  shell = sculpt([
    slab(spline([[0, -92 mm], [38 mm, -78 mm], [76 mm, -30 mm], [84 mm, 26 mm], [56 mm, 70 mm], [0, 82 mm], [-56 mm, 70 mm], [-84 mm, 26 mm], [-76 mm, -30 mm], [-38 mm, -78 mm]]), 44 mm, on: xy, round: 40 mm, at: [0, 0, 48 mm]),
    ball([0, 6 mm, 54 mm], d: [138 mm, 140 mm, 48 mm], blend: 20 mm),
    ball([[0, -30 mm, 76 mm], [-36 mm, -14 mm, 74 mm], [36 mm, -14 mm, 74 mm], [-20 mm, 18 mm, 78 mm], [20 mm, 18 mm, 78 mm], [-50 mm, 26 mm, 71 mm], [50 mm, 26 mm, 71 mm], [0, 48 mm, 75 mm]], d: 15 mm, blend: 8 mm),
    limb([[13 mm, -88 mm, 52 mm], [17 mm, -106 mm, 58 mm]], d: [12 mm, 10 mm], pair: true, blend: 6 mm)
  ], blend: 16 mm, detail: 2.6 mm)'''); D.put('shell')
p = D.part('belly', 'Crab belly', '#f0c9a4', SHELL, '"growing"').note('배딱지: 옅은 살구색.')
p.raw('  belly = sculpt([ball([0, 4 mm, 34 mm], d: [138 mm, 140 mm, 36 mm])], detail: 4 mm)'); D.put('belly')
legs = []
for i, (y, turn, reach) in enumerate([(-34, -30, 262), (-6, -6, 292), (22, 18, 284), (46, 42, 236)]):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); at = lambda d, z: f'[{58 + (d * c):.1f} mm, {y + d * s:.1f} mm, {z:.1f} mm]'
    legs.append(f'limb([{at(0, 40)}, {at(reach * 0.30, 72)}, {at(reach * 0.44, 80)}], d: [[26 mm, 24 mm, 15 mm], [22 mm, 20 mm, 14 mm], [17 mm, 17 mm, 14 mm]], pair: true)')
    legs.append(f'limb([{at(reach * 0.44, 80)}, {at(reach * 0.74, 38)}], d: [[18 mm, 17 mm, 14 mm], [13 mm, 13 mm, 12 mm]], pair: true, blend: 3 mm)')
    legs.append(f'limb([{at(reach * 0.74, 38)}, {at(reach, 6)}], d: [12 mm, 4 mm], pair: true, blend: 2 mm)')
claw = '''limb([[44 mm, -66 mm, 42 mm], [92 mm, -118 mm, 58 mm]], d: [24 mm, 21 mm], pair: true),
    limb([[92 mm, -118 mm, 58 mm], [70 mm, -164 mm, 44 mm]], d: [22 mm, 26 mm], pair: true, blend: 3 mm),
    limb([[70 mm, -164 mm, 44 mm], [44 mm, -206 mm, 40 mm], [22 mm, -226 mm, 38 mm]], d: [[28 mm, 26 mm, 22 mm], [15 mm, 15 mm, 15 mm], 5 mm], pair: true, blend: 3 mm),
    limb([[64 mm, -178 mm, 42 mm], [26 mm, -190 mm, 38 mm], [12 mm, -212 mm, 37 mm]], d: [16 mm, 12 mm, 4 mm], pair: true, blend: 3 mm)'''
p = D.part('legs', 'Crab legs', '#e0683a', SHELL, '"growing"').note('다리: 몸에서 위로 솟았다가 마디에서 꺾여 바닥으로 뻗는다. 앞의 두 개는 집게발.')
p.raw('  legs = sculpt([\n    ' + ',\n    '.join(legs) + ',\n    ' + claw + '\n  ], blend: 4 mm, detail: 2.6 mm)'); D.put('legs')
p = D.part('eye', 'Crab eye', '#1d1512', SHELL, '"growing"').note('까만 눈.'); p.raw('  eye = sculpt([ball([0, 0, 0], d: 12 mm)], detail: 1.6 mm)')
for sx in (-1, 1): D.put('eye', (sx * 0.0175, -0.109, 0.062))
D.save()

# ───────── 대게 찜통 ─────────
D = Design(f'{OUT}/steamer', '대게 찜통', '물솥, 나무 찜틀 두 단, 둥근 뚜껑')
D.group('pot', (0, 0, 0))
p = D.part('pot', 'Water pot', '#b9bdc0', STEEL, 'spin').note('물솥: 두꺼운 양은 솥. 테를 말고 양쪽에 손잡이.')
p.lathe([(0.36, 0.0), (0.42, 0.03), (0.44, 0.24), (0.455, 0.25), (0.455, 0.275), (0.43, 0.28)], 28)
for sx in (-1, 1): p.sweep([[sx * 0.435, -0.10, 0.19], [sx * 0.52, -0.085, 0.205], [sx * 0.52, 0.085, 0.205], [sx * 0.435, 0.10, 0.19]], ngon(0.014, 7))
D.put('pot')
p = D.part('tier', 'Steaming tier', '#c79a63', WOOD, 'bend then "weaving"').note('나무 찜틀: 얇은 편백을 둥글게 말아 겹쳤다. 바닥은 대나무 살.')
p.lathe([(0.425, 0.0), (0.425, 0.17)], 28); p.bowl([(0.395, 0.03), (0.395, 0.18)], 28)
p = D.part('tier_band', 'Tier bands', '#8c5f36', WOOD, 'bend').note('찜틀을 묶은 띠.')
for z in (0.012, 0.128): p.prism(ngon(0.433, 28), 'xy', z, 0.03, holes=f'polygon({pts(ngon(0.424, 28))})')
for k in range(2): D.put('tier', (0, 0, 0.27 + k * 0.172)); D.put('tier_band', (0, 0, 0.27 + k * 0.172))
p = D.part('slats', 'Bamboo slats', '#d8b67c', WOOD, 'split').note('찜틀 바닥의 대나무 살.')
for k in range(-6, 7):
    w = math.sqrt(0.39 ** 2 - (k * 0.06) ** 2); p.box(-w, w, k * 0.06 - 0.018, k * 0.06 + 0.018, 0.0, 0.014)
D.put('slats', (0, 0, 0.27 + 0.172 + 0.075))
D.group('lid', (1.4, 0, 0))
p = D.part('dome', 'Steamer lid', '#c3c7ca', STEEL, 'spin').note('둥근 뚜껑: 가운데가 부풀고 테가 있다.')
p.lathe([(0.445, 0.0), (0.45, 0.022), (0.425, 0.045), (0.34, 0.115), (0.20, 0.17), (0.07, 0.19), (0.05, 0.192)], 28); p.bowl([(0.42, -0.005), (0.39, 0.04), (0.26, 0.115)], 28); D.put('dome')
p = D.part('knob', 'Lid knob', '#6b4428', WOOD, 'turn').note('나무 꼭지.'); p.lathe([(0.032, 0.185), (0.024, 0.205), (0.052, 0.225), (0.056, 0.245), (0.038, 0.262)], 14); D.put('knob')
D.save()

# ───────── 굴 ─────────
D = Design(f'{OUT}/oyster', '석쇠 위의 굴', '아래 껍데기, 위 껍데기, 뽀얀 굴')
D.group('oyster', (0, 0, 0))
outline = 'spline([[-52 mm, -10 mm], [-38 mm, -34 mm], [0, -40 mm], [40 mm, -30 mm], [62 mm, -4 mm], [48 mm, 26 mm], [8 mm, 38 mm], [-34 mm, 30 mm]])'
p = D.part('low', 'Oyster shell', '#8b857d', SHELL, '"growing"').note('아래 껍데기: 겹겹이 자란 거친 겉면, 안쪽은 오목하고 희다.')
p.raw(f'''  low = sculpt([
    slab({outline}, 30 mm, on: xy, round: 26 mm, at: [0, 0, 15 mm]),
    raise(ball([0, 0, 8 mm], d: [160 mm, 120 mm, 40 mm]), by: 3 mm, rough: 14 mm),
    cut(ball([4 mm, 0, 34 mm], d: [98 mm, 62 mm, 42 mm]), blend: 3 mm)
  ], blend: 6 mm, detail: 2.2 mm)'''); D.put('low')
p = D.part('meat', 'Oyster', '#e9e2d2', FOOD, '"growing"').note('뽀얗고 통통한 굴. 가장자리는 주름진 짙은 빛.')
p.raw('''  meat = sculpt([
    ball([2 mm, 0, 19 mm], d: [74 mm, 44 mm, 16 mm]), ball([22 mm, 4 mm, 22 mm], d: [34 mm, 28 mm, 15 mm]), ball([-18 mm, -3 mm, 21 mm], d: [36 mm, 26 mm, 13 mm]),
    raise(ball([0, 0, 20 mm], d: [100 mm, 70 mm, 30 mm]), by: 1.6 mm, rough: 9 mm)
  ], blend: 6 mm, detail: 2 mm)'''); D.put('meat')
D.group('cap', (0.25, 0, 0))
p = D.part('top', 'Oyster cap', '#8f8981', SHELL, '"growing"').note('위 껍데기: 납작하고 층이 진다.')
p.raw(f'''  top = sculpt([
    slab({outline}, 15 mm, on: xy, round: 12 mm, at: [0, 0, 6 mm]),
    ball([-6 mm, 0, 11 mm], d: [78 mm, 50 mm, 16 mm], blend: 8 mm),
    raise(ball([0, 0, 12 mm], d: [160 mm, 120 mm, 40 mm]), by: 3 mm, rough: 13 mm)
  ], blend: 6 mm, detail: 2.2 mm)'''); D.put('top')
D.save()
