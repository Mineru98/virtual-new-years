"""해돋이 호텔의 대표 물건을 3D Builds 파일로 쓴다: 프런트의 황동 종과 3단 딸기 디저트 탑. 앞이 -Y, 위가 +Z.
사용법: python3 generate.py <작업 폴더>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'market'))
from pd import *
BRASS = '"Brass" (density: 8500 kg/m3)'; WOOD = '"Walnut" (density: 620 kg/m3)'; CHINA = '"Porcelain" (density: 2400 kg/m3)'; FOOD = '"Cake" (density: 500 kg/m3)'
D = Design(sys.argv[1], '해돋이 호텔의 종과 딸기 디저트 탑', '왼쪽은 프런트의 종, 오른쪽은 3단 접시에 담은 딸기 디저트')

# ───────── 프런트의 종: 지름 0.17, 높이 0.135 ─────────
D.group('bell', (0, 0, 0))
p = D.part('foot', 'Walnut foot', '#5b3826', WOOD, 'turn').note('둥근 호두나무 받침. 두 단으로 깎았다.'); p.lathe([(0.088, 0), (0.092, 0.006), (0.092, 0.014), (0.080, 0.018), (0.078, 0.024), (0.066, 0.028)], 24); D.put('foot')
p = D.part('dome', 'Bell dome', '#d9a842', BRASS, 'spin').note('반구에 가까운 황동 종. 아래 테가 살짝 벌어진다.')
p.lathe([(0.079, 0.032), (0.081, 0.036), (0.076, 0.041), (0.073, 0.052), (0.067, 0.069), (0.055, 0.087), (0.037, 0.100), (0.016, 0.106)], 24); D.put('dome')
p = D.part('band', 'Engraved band', '#b98228', BRASS, 'engrave').note('종 허리의 가는 띠 두 줄.')
for z, r in ((0.0465, 0.0757), (0.0585, 0.0722)): p.lathe([(r, z - 0.0015), (r + 0.0012, z), (r - 0.0004, z + 0.0015)], 24)
D.put('band')
p = D.part('knob', 'Striker button', '#f0cf7a', BRASS, 'turn').note('손끝으로 누르는 단추.'); p.lathe([(0.0125, 0.104), (0.0105, 0.110), (0.0090, 0.121), (0.0155, 0.126), (0.0175, 0.131), (0.0135, 0.137), (0.0050, 0.139)], 14); D.put('knob')

# ───────── 3단 딸기 디저트 탑: 가장 큰 접시 지름 0.66, 높이 0.86 ─────────
D.group('tower', (1.2, 0, 0))
p = D.part('stem', 'Gold stem', '#d6a94c', BRASS, 'turn').note('접시를 꿰는 금빛 기둥. 마디마다 잘록하다.')
p.lathe([(0.085, 0), (0.088, 0.010), (0.050, 0.022), (0.020, 0.040), (0.013, 0.075), (0.022, 0.090)], 14); p.lathe([(0.020, 0.105), (0.011, 0.150), (0.016, 0.230), (0.011, 0.310), (0.021, 0.355)], 12); p.lathe([(0.018, 0.370), (0.010, 0.410), (0.014, 0.470), (0.010, 0.540), (0.018, 0.580)], 12); D.put('stem')
for k, (name, r, z) in enumerate((('low', 0.330, 0.086), ('mid', 0.245, 0.352), ('top', 0.160, 0.577))):
    p = D.part(f'plate_{name}', f'{name} plate', '#fbf6ee', CHINA, 'cast').note('가운데가 옴폭한 흰 접시.')
    p.lathe([(r * 0.40, z), (r * 0.80, z + 0.005), (r, z + 0.022), (r, z + 0.027)], 26); p.bowl([(r * 0.78, z + 0.012), (r * 0.975, z + 0.028)], 26); D.put(f'plate_{name}')
    p = D.part(f'rim_{name}', f'{name} gold rim', '#dcae52', BRASS, '"gilding"').note('접시의 금테.'); p.prism(ngon(r * 1.012, 26), 'xy', z + 0.0225, 0.0065, holes=f'polygon({pts(ngon(r * 0.972, 26))})'); D.put(f'rim_{name}')
p = D.part('berry', 'Strawberry', '#d8262f', FOOD, '"growing"').note('딸기: 어깨가 둥글고 끝이 뾰족하며, 씨 자리가 옴폭하다.')
p.raw('''  let seeds = plot(t, from: 0, to: 1, count: 34, at: [sin(t * 2340 deg) * 22 mm * sin(20 deg + t * 130 deg), cos(t * 2340 deg) * 22 mm * sin(20 deg + t * 130 deg), 4 mm + 44 mm * t])
  body = sculpt([
    limb([[0, 0, 11 mm], [0, 0, 28 mm], [0, 0, 41 mm]], d: [18 mm, 38 mm, 40 mm], blend: 12 mm),
    ball([[9 mm, 6 mm, 46 mm], [-9 mm, 5 mm, 46 mm], [0, -9 mm, 46 mm]], d: 22 mm, blend: 10 mm),
    raise(ball(seeds, d: 3.4 mm, on_surface: 0), by: -0.9 mm, blend: 1.4 mm)
  ], blend: 8 mm, detail: 0.9 mm)''')
p = D.part('leaf', 'Strawberry leaves', '#5f9a48', FOOD, '"growing"').note('꼭지의 잎 다섯과 줄기.')
star = []
for k in range(10): a = math.radians(36 * k); r = 0.024 if k % 2 == 0 else 0.0085; star.append([r * math.cos(a), r * math.sin(a)])
p.prism(star, 'xy', 0.0555, 0.0035); p.lathe([(0.004, 0.055), (0.0028, 0.070)], 6)
def berry(at, tip=(0, 0, 1), spin=0.0):
    t = norm(tip); x = norm(cross((math.cos(spin), math.sin(spin), 0.13), t)); D.put('berry', at, t, x); D.put('leaf', at, t, x)
p = D.part('tart', 'Tart shell', '#d49a58', FOOD, '"baking"').note('물결 테 타르트 껍질.')
wave = [[(0.044 + (0.003 if k % 2 else 0)) * math.cos(2 * math.pi * k / 24), (0.044 + (0.003 if k % 2 else 0)) * math.sin(2 * math.pi * k / 24)] for k in range(24)]
p.raw(f'  sketch low on xy(0 mm) {{ outline = polygon({pts([mul(q, 0.78) for q in wave])}) }}\n  sketch high on xy(24 mm) {{ outline = polygon({pts(wave)}) }}\n  shell_body = loft([low, high])')
p = D.part('cream', 'Custard cream', '#fff0cf', FOOD, '"whipping"').note('타르트 위의 크림.'); p.lathe([(0.040, 0.022), (0.040, 0.027), (0.028, 0.036), (0.008, 0.040)], 14)
p = D.part('cake', 'Sponge slice', '#f3d9a4', FOOD, '"baking"').note('세모난 케이크 시트 두 장.')
wedge = lambda s: [[-0.058 * s, -0.030], [0.058 * s, -0.030], [0.0, 0.085]]
for z in (0.0, 0.026): p.prism(wedge(1), 'xy', z, 0.020)
p = D.part('icing', 'Cream layers', '#fffaf2', FOOD, '"whipping"').note('케이크 사이와 위의 생크림.')
for z, h in ((0.0195, 0.007), (0.0455, 0.011)): p.prism([[-0.060, -0.032], [0.060, -0.032], [0.0, 0.089]], 'xy', z, h)
p = D.part('macaron', 'Macaron shells', '#f2a0ad', FOOD, '"baking"').note('딸기 마카롱의 위아래 껍질.'); p.lathe([(0.024, 0), (0.029, 0.004), (0.030, 0.010), (0.029, 0.012)], 16); p.lathe([(0.029, 0.019), (0.030, 0.021), (0.028, 0.028), (0.016, 0.034), (0.004, 0.035)], 16)
p = D.part('filling', 'Macaron filling', '#fff2e6', FOOD, '"whipping"').note('마카롱 크림.'); p.lathe([(0.0265, 0.011), (0.0275, 0.0155), (0.0265, 0.020)], 16)
z = 0.099
for k in range(10):
    a = 2 * math.pi * k / 10 + 0.2; x, y = 0.225 * math.cos(a), 0.225 * math.sin(a)
    if k % 2 == 0:
        deg = math.degrees(a) + 90
        for n_ in ('cake', 'icing'): D.turn(n_, (x, y, z), deg)
        berry((x - 0.012 * math.cos(a), y - 0.012 * math.sin(a), z + 0.050), (0.1 * math.cos(a), 0.1 * math.sin(a), 1), a)
    else:
        D.turn('tart', (x, y, z), 20 * k); D.turn('cream', (x, y, z), 0); berry((x, y, z + 0.030), (0.2 * math.cos(a), 0.2 * math.sin(a), 1), a)
z = 0.365
for k in range(10):
    a = 2 * math.pi * k / 10; x, y = 0.170 * math.cos(a), 0.170 * math.sin(a)
    if k % 2 == 0: D.turn('tart', (x, y, z), 11 * k); D.turn('cream', (x, y, z), 0); berry((x, y, z + 0.030), (0.15 * math.cos(a), 0.15 * math.sin(a), 1), a)
    else:
        for j, (dz, s) in enumerate(((0, 0.0), (0.0352, 0.006))): D.turn('macaron', (x + s, y - s, z + dz), 13 * k); D.turn('filling', (x + s, y - s, z + dz), 0)
z = 0.589
for k in range(8): a = 2 * math.pi * k / 8 + 0.3; berry((0.100 * math.cos(a), 0.100 * math.sin(a), z + 0.002), (0.25 * math.cos(a), 0.25 * math.sin(a), 1), a)
p = D.part('swirl', 'Whipped cream crown', '#fffaf2', FOOD, '"piping"').note('맨 위의 소용돌이 생크림.')
p.lathe([(0.042, 0), (0.050, 0.014), (0.038, 0.026)], 12); p.lathe([(0.040, 0.026), (0.042, 0.038), (0.028, 0.050)], 12); p.lathe([(0.030, 0.050), (0.031, 0.060), (0.016, 0.074)], 12); D.put('swirl', (0, 0, z)); berry((0, 0, z + 0.060), (0.05, -0.1, 1), 0.5)
D.save()
