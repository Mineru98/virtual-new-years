"""프라하: 석상 돌다리, 고딕 다리 탑, 쌍둥이 뾰족탑 성당, 겨울 장터 오두막, 파스텔 박공집."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'venice'))
from nationkit import *
D = Place(sys.argv[1], '프라하의 새해', '석상이 늘어선 돌다리 한 구간, 다리 탑, 성당, 뱅쇼 오두막, 박공집')
SAND = '#a99a80'
def gild(name, title, note=None): return D.new(name, title, '#d3a648', BRASS, '"gilding"', note)

# ═════════ 돌다리 한 구간 (x축 방향으로 건넌다, 길이 24, 폭 7, 바닥 0.6) ═════════
D.group('old-bridge')
b = D.new('br_body', 'Bridge body', SAND, STONE, 'carve', '세 칸 아치가 이어지는 돌다리. 양 끝을 이어 붙일 수 있다.')
ar = []
for i in range(3):
    c = -8 + 8 * i; ar.append(poly([[c - 3.0, -4], [c + 3.0, -4]] + [[c + 3.0 * math.cos(math.pi * k / 10), -2.55 + 2.55 * math.sin(math.pi * k / 10)] for k in range(11)]))
b.prism([[-12, -3.2], [12, -3.2], [12, 0.52], [-12, 0.52]], 'xz', -3.42, 6.84, holes=both(ar)); D.put('br_body')
b = D.new('br_deck', 'Cobbled deck', '#8d8375', STONE, '"paving"', '돌을 깐 걷는 길과 가운데 밝은 줄.'); b.box(-12, 12, -3.05, 3.05, 0.45, 0.60); D.put('br_deck')
b = D.new('br_line', 'Gutter stones', '#b7ab95', STONE, '"paving"'); [b.box(-12, 12, y - 0.13, y + 0.13, 0.5, 0.612) for y in (-1.75, 1.75)]; D.put('br_line')
b = D.new('br_ring', 'Arch stones', '#c2b397', STONE, 'carve', '아치를 두른 돌과 난간 아래 띠.')
for i in range(3):
    c = -8 + 8 * i; a_ = [[c + 3.0 * math.cos(math.pi * k / 10), -2.55 + 2.55 * math.sin(math.pi * k / 10)] for k in range(11)]; o_ = [[c + 3.38 * math.cos(math.pi * k / 10), -2.55 + 2.93 * math.sin(math.pi * k / 10)] for k in range(11)]
    for y in (3.42, -3.48): b.prism(o_ + a_[::-1], 'xz', y, 0.06)
b.box(-12, 12, -3.56, -3.40, 0.42, 0.62); b.box(-12, 12, 3.40, 3.56, 0.42, 0.62); D.put('br_ring')
b = D.new('br_wall', 'Parapets', '#b3a48a', STONE, 'carve', '양옆 돌 난간(높이 0.95). 위에 덮개돌이 있다.')
for s in (-1, 1): b.box(-12, 12, *sorted((s * 3.05, s * 3.45)), 0.5, 1.45); 
D.put('br_wall'); b = D.new('br_cap', 'Coping stones', '#cabb9f', STONE, 'carve')
for s in (-1, 1): b.box(-12, 12, *sorted((s * 2.98, s * 3.52)), 1.44, 1.58)
D.put('br_cap')
b = D.new('br_pier', 'Cutwater pier', '#a08f75', STONE, 'carve', '물살을 가르는 세모 교각과 위의 돌 지붕.')
b.prism([[-1.02, 0], [0, -1.25], [1.02, 0]], 'xy', -3.2, 2.75); s1 = b.id('ring'); s2 = b.id('ring')
b.raw(f'  sketch {s1} on xy({n(-0.45)}) {{ outline = {poly([[-1.10, 0], [0, -1.36], [1.10, 0]])} }}\n  sketch {s2} on xy({n(0.35)}) {{ outline = {poly([[-0.75, 0], [0, -0.10], [0.75, 0]])} }}\n  cap_roof = loft([{s1}, {s2}])')
for x in (-12, -4, 4, 12):
    if abs(x) < 10: D.put('br_pier', (x, -3.42, 0)); D.turn('br_pier', (x, 3.42, 0), 180)
b = D.new('br_ped', 'Statue pedestal', '#bfb094', STONE, 'carve', '석상 받침: 층이 진 바로크 받침대.')
b.box(-0.72, 0.72, -0.42, 0.42, 0.5, 1.66); b.box(-0.80, 0.80, -0.50, 0.50, 1.62, 1.78); b.box(-0.52, 0.52, -0.36, 0.36, 1.76, 2.36); b.box(-0.62, 0.62, -0.46, 0.46, 2.34, 2.50)
def figure(name, title, body):
    p = D.new(name, title, '#6d6557', STONE, 'carve', '오래된 사암 조각상. 옷자락이 흐르는 사람 모양이고 특정 인물이 아니다.'); p.raw(f"  body = sculpt([\n{body}\n  ], blend: 55 mm, detail: 42 mm)")
robe = 'limb([[0, 0, 0], [{a} mm, 0, 480 mm], [{b} mm, 10 mm, 980 mm], [0, 0, 1330 mm]], d: [520 mm, 400 mm, 300 mm, 360 mm])'
head = 'ball([{x} mm, -20 mm, 1610 mm], d: [185 mm, 205 mm, 240 mm], blend: 30 mm)'
figure('fig_a', 'Figure with a raised hand', ',\n'.join('    ' + q for q in (robe.format(a=30, b=-20), head.format(x=10), 'limb([[140 mm, 0, 1330 mm], [290 mm, -90 mm, 1080 mm], [120 mm, -270 mm, 1130 mm]], d: 105 mm)', 'limb([[-140 mm, 0, 1330 mm], [-330 mm, -60 mm, 1500 mm], [-360 mm, -100 mm, 1860 mm]], d: 95 mm)', 'limb([[180 mm, 60 mm, 1250 mm], [330 mm, 120 mm, 700 mm], [300 mm, 100 mm, 60 mm]], d: [160 mm, 220 mm, 260 mm])')))
figure('fig_b', 'Figure holding a book', ',\n'.join('    ' + q for q in (robe.format(a=-30, b=20), head.format(x=-15), 'limb([[140 mm, 0, 1330 mm], [270 mm, -90 mm, 1080 mm], [80 mm, -270 mm, 1150 mm]], d: 105 mm)', 'limb([[-140 mm, 0, 1330 mm], [-280 mm, -80 mm, 1060 mm], [-80 mm, -270 mm, 1080 mm]], d: 105 mm)', 'slab(rect(260 mm, 190 mm), 60 mm, on: xz, round: 15 mm, at: [0, -300 mm, 1190 mm], blend: 10 mm)')))
figure('fig_c', 'Two figures', ',\n'.join('    ' + q for q in ('limb([[-190 mm, 0, 0], [-200 mm, 0, 520 mm], [-180 mm, 0, 1000 mm], [-190 mm, 0, 1300 mm]], d: [440 mm, 350 mm, 280 mm, 330 mm])', 'ball([-185 mm, -20 mm, 1570 mm], d: [180 mm, 200 mm, 235 mm], blend: 30 mm)', 'limb([[230 mm, -40 mm, 0], [230 mm, -40 mm, 400 mm], [215 mm, -40 mm, 780 mm], [215 mm, -40 mm, 1000 mm]], d: [380 mm, 310 mm, 240 mm, 280 mm])', 'ball([210 mm, -60 mm, 1235 mm], d: [165 mm, 180 mm, 210 mm], blend: 26 mm)', 'limb([[-60 mm, -20 mm, 1290 mm], [90 mm, -110 mm, 1160 mm], [210 mm, -80 mm, 1010 mm]], d: 100 mm)', 'limb([[-320 mm, 0, 1290 mm], [-430 mm, -90 mm, 1040 mm], [-300 mm, -240 mm, 960 mm]], d: 100 mm)')))
for i, x in enumerate((-8, 0, 8)):
    for s, f in ((-1, ('fig_a', 'fig_c', 'fig_b')[i]), (1, ('fig_b', 'fig_a', 'fig_c')[i])): D.turn('br_ped', (x, s * 3.25, 0), 0 if s > 0 else 180); D.turn(f, (x, s * 3.25, 2.48), 0 if s > 0 else 180)
b = gild('halo', 'Star halo', '머리 뒤의 별 고리.')
for k in range(5):
    a = math.radians(-20 + 55 * k); cx, cz = 0.24 * math.cos(a), 1.62 + 0.24 * math.sin(a); st = [[cx + (0.055 if i % 2 == 0 else 0.024) * math.sin(math.pi * i / 5), cz + (0.055 if i % 2 == 0 else 0.024) * math.cos(math.pi * i / 5)] for i in range(10)]; b.prism(st[::-1], 'xz', -0.05, 0.015)
D.turn('halo', (0, 3.25, 2.48), 0)
b = D.new('gas_lamp', 'Gas lamp post', '#2c3032', IRON, 'cast', '난간 위 가스등: 기둥, 가로대, 등 지붕.'); b.lathe([(0.11, 0), (0.09, 0.12), (0.045, 0.24), (0.035, 1.75)], 6); b.box(-0.20, 0.20, -0.018, 0.018, 1.55, 1.585); b.lathe([(0.05, 1.74), (0.115, 1.82)], 6); b.lathe([(0.235, 2.20), (0.07, 2.36), (0.03, 2.46)], 6)
b = D.new('gas_lamp_g', 'Gas lamp light', '#ffe0a4', GLASS, 'mold'); b.lathe([(0.105, 1.81), (0.20, 2.21)], 6)
for x, s in ((-10, -1), (-4, 1), (4, -1), (10, 1), (-4, -1), (4, 1)): D.put('gas_lamp', (x, s * 3.25, 1.56)); D.put('gas_lamp_g', (x, s * 3.25, 1.56))

# ═════════ 고딕 다리 탑: 폭 8, 깊이 6.4, 높이 20 ═════════
D.group('bridge-tower', (30, 0, 0))
hx, hy = 3.7, 2.9
b = D.new('bt_body', 'Tower body', '#9a8a70', STONE, 'carve', '검게 그을린 사암 탑. 앞뒤로 뾰족 아치 문길이 뚫려 있다.')
b.box(-hx, hx, -hy, hy, -0.5, 13.0); b.raw(f'  sketch gate_plan on xz({n(4)}) {{ outline = {poly(arch(3.7, 5.3, "gothic", 8, 0, -0.0))} }}\n  gateway = cut(gate_plan, depth: {n(8)})'); D.put('bt_body')
b = D.new('bt_butt', 'Corner buttresses', '#a7977c', STONE, 'carve', '모서리 버팀기둥과 층 띠.')
for sx in (-1, 1):
    for sy in (-1, 1): x0, x1 = sorted((sx * (hx - 0.45), sx * (hx + 0.30))); y0, y1 = sorted((sy * (hy - 0.45), sy * (hy + 0.30))); b.box(x0, x1, y0, y1, -0.5, 6.4); x0, x1 = sorted((sx * (hx - 0.45), sx * (hx + 0.17))); y0, y1 = sorted((sy * (hy - 0.45), sy * (hy + 0.17))); b.box(x0, x1, y0, y1, 6.3, 12.9)
D.put('bt_butt')
b = D.new('bt_band', 'Stone bands and gallery', '#b8a88b', STONE, 'carve', '층을 나누는 띠와 톱니 난간이 있는 전망 회랑.')
for z in (6.2, 9.75): b.box(-hx - 0.24, hx + 0.24, -hy - 0.24, hy + 0.24, z, z + 0.22)
mass(b, -hx, hx, -hy, hy, [(0.1, 12.6), (0.45, 13.05), (0.45, 13.35)])
for s in (-1, 1): b.box(-hx - 0.45, hx + 0.45, *sorted((s * (hy + 0.45), s * (hy + 0.20))), 13.3, 14.0); b.box(*sorted((s * (hx + 0.45), s * (hx + 0.20))), -hy - 0.3, hy + 0.3, 13.3, 14.0)
D.put('bt_band')
b = D.new('merlon', 'Battlement block', '#b8a88b', STONE, 'carve', '난간 위 네모 돌.'); b.box(-0.32, 0.32, 0, 0.25, 0, 0.42)
for i in range(6): x = -3.35 + 1.34 * i; D.put('merlon', (x, -hy - 0.45, 13.98)); D.turn('merlon', (-x, hy + 0.45, 13.98), 180)
for i in range(5): y = -2.55 + 1.275 * i; D.turn('merlon', (hx + 0.45, y, 13.98), 90); D.turn('merlon', (-hx - 0.45, -y, 13.98), -90)
b = D.new('bt_roof', 'Slate wedge roof', '#3f454c', '"Slate" (density: 2700 kg/m3)', '"roofing"', '높은 쐐기 모양 석판 지붕.'); rings(b, [(-3.45, 3.45, -2.65, 2.65, 13.3), (-3.05, 3.05, -2.2, 2.2, 14.1), (-1.75, 1.75, -0.16, 0.16, 19.3)]); D.put('bt_roof')
b = gild('bt_finial', 'Gold finials', '용마루 양 끝과 작은 탑 꼭대기의 금 공.')
for x in (-1.72, 1.72): b.lathe([(0.03, 19.2), (0.03, 19.7), (0.12, 19.82), (0.03, 19.96), (0.01, 20.4)], 6, at=(x, 0, 0))
D.put('bt_finial')
b = D.new('turret', 'Corner turret', '#b8a88b', STONE, 'carve', '네 귀의 여덟모 작은 탑.'); b.lathe([(0.20, 12.3), (0.55, 13.1), (0.55, 15.2), (0.66, 15.28), (0.66, 15.4)], 8, start=math.pi / 8)
b = D.new('turret_roof', 'Turret cone', '#3f454c', '"Slate" (density: 2700 kg/m3)', '"roofing"'); b.lathe([(0.70, 15.38), (0.34, 16.6), (0.03, 18.1)], 8, start=math.pi / 8)
b = gild('turret_ball', 'Turret ball'); b.lathe([(0.02, 18.0), (0.10, 18.22), (0.02, 18.34), (0.01, 18.6)], 5)
b = D.new('turret_g', 'Turret slit', '#ffd998', GLASS, 'cast'); b.prism(arch(0.20, 0.80, 'gothic', 2), 'xz', 0.515, 0.02)
for sx in (-1, 1):
    for sy in (-1, 1): q = (sx * (hx + 0.12), sy * (hy + 0.12), 0); D.put('turret', q); D.put('turret_roof', q); D.put('turret_ball', q); D.turn('turret_g', (q[0], q[1], 13.95), 0 if sy < 0 else 180)
b = D.new('bt_arch', 'Gate moulding', '#c4b596', STONE, 'carve', '문길을 두른 돌테 두 겹.'); b.prism(arch(4.5, 5.85, 'gothic', 8), 'xz', 0, 0.22, holes=poly(arch(4.02, 5.7, 'gothic', 8, 0, -0.2))); b.prism(arch(4.05, 5.55, 'gothic', 8), 'xz', 0, 0.10, holes=poly(arch(3.7, 5.5, 'gothic', 8, 0, -0.2)))
b = D.new('bt_shield', 'Blank shield row', '#c9b98f', STONE, 'carve', '문 위에 늘어선 무늬 없는 방패 모양 돌판.'); b.prism([[-0.24, 0.62], [-0.24, 0.24], [0, 0], [0.24, 0.24], [0.24, 0.62]][::-1], 'xz', 0, 0.07)
b = D.new('bt_shield_b', 'Coloured plate', '#7e3b33', STONE, '"painting"'); b.prism([[-0.17, 0.55], [-0.17, 0.27], [0, 0.10], [0.17, 0.27], [0.17, 0.55]][::-1], 'xz', 0.065, 0.02)
b = D.new('niche', 'Canopied niche', '#c4b596', STONE, 'carve', '조각상을 넣는 뾰족 지붕 벽감.'); b.prism(arch(1.02, 2.55, 'gothic', 6), 'xz', 0, 0.16, holes=poly(arch(0.78, 2.45, 'gothic', 6, 0, -0.1))); b.prism([[-0.62, 1.85], [0, 2.95], [0.62, 1.85], [0.46, 1.85], [0, 2.62], [-0.46, 1.85]][::-1], 'xz', 0, 0.24); b.box(-0.45, 0.45, -0.42, 0, -0.32, 0)
b = D.new('niche_d', 'Niche shadow', '#5c5142', STONE, 'carve'); b.prism(arch(0.78, 2.35, 'gothic', 6), 'xz', 0, 0.02)
window(D, 'bt_win', 0.85, 1.95, 'gothic', 0.14, 0.12, bars=(1, 2), sill=0.08, color='#c4b596'); plain(D, 'bt_side', 0.75, 1.75, 'gothic', 0.13, n=4)
for sy, deg in ((-1, 0), (1, 180)):
    D.turn('bt_arch', (0, sy * hy, 0), deg)
    for i in range(7): x = -2.55 + 0.85 * i; D.turn('bt_shield', (x, sy * (hy + 0.0), 6.55), deg); D.turn('bt_shield_b', (x, sy * hy, 6.55), deg) if i % 2 == 0 else None
    for x in (-2.2, 0, 2.2): place(D, 'bt_win', (x, sy * hy, 10.25), deg, lit=x != 0)
    for x in (-1.55, 1.55): place(D, 'bt_win', (x, sy * hy, 7.35), deg, lit=False if x < 0 else True) if sy > 0 else None
for x in (-1.75, 0, 1.75): D.put('niche', (x, -hy, 6.75)); D.put('niche_d', (x, -hy, 6.75)); D.put({-1.75: 'fig_a', 0: 'fig_b', 1.75: 'fig_a'}[x], (x, -hy - 0.16, 6.75), mirror='yz' if x > 1 else 'none')
for sx, deg in ((1, 90), (-1, -90)):
    for z in (3.2, 7.4, 10.3):
        for y in (-1.1, 1.1): place(D, 'bt_side', (sx * hx, y, z), deg, chance=0.5)

# ═════════ 쌍둥이 뾰족탑 성당: 폭 17, 깊이 15, 높이 30 ═════════
D.group('twin-church', (50, 0, 0))
WALL = '#cdbf9f'
b = D.new('tc_body', 'Church body', WALL, STONE, 'carve', '두 탑 사이의 박공 앞면과 뒤쪽 신랑, 낮은 옆 통로.')
b.prism([[-3.4, -0.5], [3.4, -0.5], [3.4, 12.0], [0, 17.0], [-3.4, 12.0]], 'xz', 4.4, 0.9)
b.box(-3.6, 3.6, -3.6, 8.5, -0.5, 11.6); b.box(-7.2, 7.2, -2.0, 8.0, -0.5, 6.4); D.put('tc_body')
b = D.new('tc_tower', 'Tower', WALL, STONE, 'carve', '네모 탑: 모서리 버팀기둥과 층 띠.')
mass(b, -2.05, 2.05, -2.05, 2.05, [(0.16, -0.5), (0.16, 0.9), (0, 1.05), (0, 17.6), (0.22, 17.9), (0.30, 18.0), (0.30, 18.3)])
for sx in (-1, 1):
    for sy in (-1, 1): b.box(*sorted((sx * 1.55, sx * 2.28)), *sorted((sy * 1.55, sy * 2.28)), -0.5, 12.2)
for z in (6.4, 12.2): mass(b, -2.05, 2.05, -2.05, 2.05, [(0.02, z), (0.26, z + 0.10), (0.26, z + 0.28), (0.02, z + 0.40)])
b = D.new('tc_spire', 'Main spire', '#343a42', '"Slate" (density: 2700 kg/m3)', '"roofing"', '여덟모 뾰족 지붕.'); b.lathe([(2.15, 18.2), (1.55, 19.6), (0.95, 23.6), (0.06, 29.2)], 8, start=math.pi / 8)
b = D.new('tc_bart', 'Corner spirelet', '#cdbf9f', STONE, 'carve', '큰 뾰족탑을 둘러싼 작은 탑.'); b.lathe([(0.10, 17.2), (0.42, 18.1), (0.42, 19.7)], 6)
b = D.new('tc_bart_r', 'Spirelet roof', '#343a42', '"Slate" (density: 2700 kg/m3)', '"roofing"'); b.lathe([(0.52, 19.65), (0.26, 20.9), (0.02, 22.9)], 6)
b = D.new('tc_mid', 'Upper spirelet', '#343a42', '"Slate" (density: 2700 kg/m3)', '"roofing"', '큰 뾰족탑 중간의 작은 탑.'); b.lathe([(0.26, 22.4), (0.26, 23.4)], 5); b.lathe([(0.34, 23.38), (0.02, 25.3)], 5)
b = gild('tc_ball', 'Gold ball and star', '꼭대기의 금 공.'); b.lathe([(0.02, 0), (0.17, 0.22), (0.02, 0.42), (0.02, 1.0)], 6); st = [[(0.30 if i % 2 == 0 else 0.12) * math.sin(math.pi * i / 4), 1.1 + (0.30 if i % 2 == 0 else 0.12) * math.cos(math.pi * i / 4)] for i in range(8)]; b.prism(st[::-1], 'xz', -0.03, 0.06)
b = gild('tc_ball_s', 'Small gold ball'); b.lathe([(0.02, -0.05), (0.09, 0.12), (0.01, 0.42)], 4)
window(D, 'tc_long', 0.95, 3.6, 'gothic', 0.16, 0.14, n=6, bars=(1, 2), sill=0.08, color='#ddd0b3'); plain(D, 'tc_side', 0.95, 3.2, 'gothic', 0.16, n=4)
for sx in (-1, 1):
    X = sx * 5.35; Y = -2.6
    D.put('tc_tower', (X, Y, 0)); D.put('tc_spire', (X, Y, 0)); D.put('tc_ball', (X, Y, 29.0))
    for a in range(4): q = (X + 2.0 * math.cos(math.pi / 4 + a * math.pi / 2) * 1.12, Y + 2.0 * math.sin(math.pi / 4 + a * math.pi / 2) * 1.12, 0); D.put('tc_bart', q); D.put('tc_bart_r', q); D.put('tc_ball_s', (q[0], q[1], 22.8))
    for a in range(4): q = (X + 0.98 * math.cos(a * math.pi / 2), Y + 0.98 * math.sin(a * math.pi / 2), 0); D.put('tc_mid', q); D.put('tc_ball_s', (q[0], q[1], 25.2))
    for z, l in ((1.6, False), (7.4, True), (13.3, True)): place(D, 'tc_long', (X, Y - 2.05, z), lit=l)
    for z in (7.4, 13.3): place(D, 'tc_side', (X + sx * 2.05, Y, z), sx * 90, lit=z > 10); place(D, 'tc_side', (X, Y + 2.05, 13.3), 180, lit=True) if z > 10 else None
    for y in (1.0, 3.6, 6.2): place(D, 'tc_side', (sx * 7.2, y, 1.7), sx * 90, chance=0.6)
b = D.new('tc_roof', 'Nave roof', '#3d434b', '"Slate" (density: 2700 kg/m3)', '"roofing"', '가파른 신랑 지붕과 옆 통로 지붕.'); b.prism([[-3.85, 11.4], [3.85, 11.4], [0, 16.6]], 'xz', -8.7, 12.4)
for s in (-1, 1): b.prism([[s * 3.5, 6.3], [s * 7.5, 6.3], [s * 3.5, 9.0]][::s], 'xz', -8.2, 10.4)
D.put('tc_roof')
b = D.new('tc_gable', 'Gable stones', '#ddd0b3', STONE, 'carve', '박공 가장자리 돌과 작은 뾰족 장식.'); b.prism([[-3.6, 11.9], [0, 17.3], [3.6, 11.9], [3.25, 11.9], [0, 16.75], [-3.25, 11.9]][::-1], 'xz', 4.35, 1.0)
for i in range(5):
    t = (i + 0.5) / 5
    for s in (-1, 1): x, z = s * 3.5 * (1 - t), 12.0 + 5.2 * t; b.lathe([(0.13, z), (0.02, z + 0.65)], 4, at=(x, -4.85, 0))
b.lathe([(0.20, 17.0), (0.16, 17.6), (0.02, 18.8)], 6, at=(0, -4.85, 0)); D.put('tc_gable')
window(D, 'tc_rose', 2.5, 5.6, 'gothic', 0.24, 0.18, n=8, bars=(3, 2), sill=0.10, color='#ddd0b3', bar=0.07); place(D, 'tc_rose', (0, -5.3, 5.6), lit=True)
b = D.new('tc_tracery', 'Window tracery', '#ddd0b3', STONE, 'carve', '큰 창 위쪽의 둥근 돌 무늬.'); b.prism(ngon(0.62, 10, 0, 0, 4.25), 'xz', 0.0, 0.08, holes=poly(ngon(0.48, 10, 0, 0, 4.25))); b.prism(ngon(0.17, 6, 0, 0, 4.25), 'xz', 0.0, 0.08); D.put('tc_tracery', (0, -5.3, 5.6))
b = gild('tc_medal', 'Golden medallion', '박공의 금빛 해 무늬.'); b.prism([[(0.62 if i % 2 == 0 else 0.42) * math.cos(math.pi * i / 10), (0.62 if i % 2 == 0 else 0.42) * math.sin(math.pi * i / 10)] for i in range(20)], 'xz', 0, 0.08); D.put('tc_medal', (0, -5.3, 13.4))
window(D, 'tc_door', 1.9, 3.3, 'gothic', 0.42, 0.45, n=8, bars=(1, 0), door=True, color='#ddd0b3', title='Portal'); place(D, 'tc_door', (0, -5.3, 0.3), lit=True)
b = D.new('tc_gallery', 'Tower gallery', '#ddd0b3', STONE, 'carve', '탑 꼭대기를 두른 낮은 난간.')
for s in (-1, 1): b.box(-2.32, 2.32, *sorted((s * 2.32, s * 2.18)), 18.25, 18.85); b.box(*sorted((s * 2.32, s * 2.18)), -2.2, 2.2, 18.25, 18.85)
c = D.new('tc_eye', 'Tower clock', '#2f4a63', STONE, '"painting"', '탑의 파란 시계판.'); c.prism(ngon(0.62, 14), 'xz', 0.02, 0.05); g = gild('tc_eye_g', 'Clock ring and hands'); g.prism(ngon(0.74, 14), 'xz', 0, 0.10, holes=poly(ngon(0.62, 14))); g.prism([[-0.03, -0.05], [0.03, -0.05], [0.025, 0.50], [-0.025, 0.50]], 'xz', 0.06, 0.03); g.prism([[-0.05, 0.03], [-0.22, 0.30], [-0.16, 0.33], [0.03, 0.03]][::-1], 'xz', 0.06, 0.03)
for sx in (-1, 1): D.put('tc_gallery', (sx * 5.35, -2.6, 0)); D.put('tc_eye', (sx * 5.35, -4.65, 11.55)); D.put('tc_eye_g', (sx * 5.35, -4.65, 11.55))
b = D.new('tc_step', 'Church steps', '#b9ac92', STONE, 'carve'); [b.box(-2.2 - 0.3 * i, 2.2 + 0.3 * i, -6.2 - 0.35 * i, -5.2, -0.4, 0.30 - 0.15 * i) for i in range(2)]; D.put('tc_step')

# ═════════ 겨울 장터 오두막 (폭 3, 앞이 손님 쪽) ═════════
D.group('xmas-stall', (66, 0, 0))
b = D.new('xs_wall', 'Hut boards', '#8a5a38', WOOD, 'saw', '널벽 오두막: 뒤와 옆이 막히고 앞은 계산대 위로 트였다.')
b.box(-1.5, 1.5, 0.88, 0.95, -0.2, 2.15); [b.box(*sorted((s * 1.5, s * 1.43)), -0.85, 0.95, -0.2, 2.15) for s in (-1, 1)]; b.box(-1.5, 1.5, -0.92, -0.85, -0.2, 0.92); b.prism([[-1.5, 2.1], [1.5, 2.1], [0, 3.02]], 'xz', -0.95, 0.07); D.put('xs_wall')
b = D.new('xs_beam', 'Hut beams', '#5f3b24', WOOD, 'saw', '모서리 기둥, 가로대, 판때기 앞 X자 살.')
for x in (-1.46, 1.46): b.box(x - 0.06, x + 0.06, -0.97, -0.85, -0.2, 2.2)
b.box(-1.52, 1.52, -0.96, -0.86, 2.02, 2.16); b.box(-1.52, 1.52, -0.955, -0.88, -0.02, 0.10)
for x in (-0.95, 0, 0.95):
    for s in (-1, 1): b.prism([[x - s * 0.40 - 0.03, 0.12], [x - s * 0.40 + 0.03, 0.12], [x + s * 0.40 + 0.03, 0.80], [x + s * 0.40 - 0.03, 0.80]], 'xz', 0.92, 0.025)
D.put('xs_beam')
b = D.new('xs_glow', 'Lit back wall', '#ffce86', WOOD, 'saw', '불빛이 비치는 안쪽 벽.'); b.box(-1.42, 1.42, 0.85, 0.88, 0.95, 2.14); D.put('xs_glow')
b = D.new('xs_top', 'Counter', '#b98a5c', WOOD, 'saw', '계산대와 안쪽 선반.'); b.box(-1.62, 1.62, -1.16, -0.40, 0.92, 0.98, chamfer=0.012); b.box(-1.40, 1.40, 0.58, 0.86, 1.52, 1.56); D.put('xs_top')
b = D.new('xs_roof', 'Shingle roof', '#6a4630', WOOD, 'saw', '널 지붕.')
for s in (-1, 1): b.prism([[0, 3.02], [s * 1.86, 1.90], [s * 1.90, 1.97], [0, 3.12]][::-s], 'xz', -1.10, 2.36)
D.put('xs_roof')
b = D.new('xs_snow', 'Snow on the roof', '#f2f6fb', '"Snow" (density: 200 kg/m3)', '"falling"', '지붕에 소복이 쌓인 눈.')
wav = [[0, 3.14], [0.5, 2.80], [1.0, 2.50], [1.45, 2.23], [1.84, 2.01], [1.97, 2.02], [1.90, 2.16], [1.40, 2.45], [0.7, 2.88], [0.0, 3.30]]
for s in (-1, 1): b.prism([[s * x, z] for x, z in wav][::s], 'xz', -1.06, 2.28)
D.put('xs_snow')
b = D.new('xs_front', 'Scalloped fascia', '#b4352f', WOOD, 'saw', '앞 처마의 물결 장식판과 별.')
for s in (-1, 1):
    e = []
    for i in range(7): t = i / 6; x, z = s * 1.88 * t, 3.06 - 1.13 * t; e.append([x, z - (0.20 if i % 2 else 0.12)])
    b.prism((e + [[s * 1.90, 1.99], [0, 3.13]])[::s], 'xz', 1.27, 0.035)
D.put('xs_front')
b = gild('xs_star', 'Lit star'); st = [[(0.30 if i % 2 == 0 else 0.13) * math.sin(math.pi * i / 5), (0.30 if i % 2 == 0 else 0.13) * math.cos(math.pi * i / 5)] for i in range(10)]; b.prism(st[::-1], 'xz', 0, 0.05); D.put('xs_star', (0, -1.31, 3.24))
b = D.new('xs_fir', 'Fir garland', '#3f6b45', FLOWER, '"weaving"', '앞을 두른 전나무 가지 줄.')
for a_, c_ in (((-1.5, -0.99, 2.05), (0, -0.99, 2.05)), ((0, -0.99, 2.05), (1.5, -0.99, 2.05))): b.sweep(chain(a_, c_, 0.22, 6), ngon(0.065, 5), up=(0, 1, 0))
D.put('xs_fir'); tiny(D, 'xs_bulb', 0.045)
for a_, c_ in (((-1.5, -1.07, 2.03), (0, -1.07, 2.03)), ((0, -1.07, 2.03), (1.5, -1.07, 2.03))): [D.put('xs_bulb', q) for q in chain(a_, c_, 0.22, 6)[:-1]]
for i in range(6): t = (i + 0.5) / 6; [D.put('xs_bulb', (s * 1.88 * t, -1.32, 2.90 - 1.13 * t)) for s in (-1, 1)]
b = D.new('wine_pot', 'Mulled wine kettle', '#b9743f', '"Copper" (density: 8900 kg/m3)', 'spin', '뱅쇼를 데우는 구리 솥.'); b.lathe([(0.20, 0), (0.23, 0.06), (0.23, 0.30), (0.25, 0.31), (0.25, 0.33)], 12); b.bowl([(0.205, 0.26), (0.21, 0.35)], 12)
for s in (-1, 1): b.box(*sorted((s * 0.23, s * 0.30)), -0.05, 0.05, 0.22, 0.25)
b = D.new('wine', 'Mulled wine', '#6d1324', GLASS, 'cast'); b.prism(ngon(0.21, 12), 'xy', 0.26, 0.02)
b = D.new('orange', 'Orange slice', '#f0962e', FOOD, 'cut'); b.prism(ngon(0.055, 7), 'xy', 0.28, 0.012)
for x in (-0.95, -0.35): D.put('wine_pot', (x, -0.68, 0.98)); D.put('wine', (x, -0.68, 0.98)); [D.put('orange', (x + 0.10 * math.cos(a), -0.68 + 0.10 * math.sin(a), 0.98)) for a in (0.4, 2.5, 4.4)]
b = D.new('mug', 'Red mug', '#b8322f', '"Stoneware" (density: 2300 kg/m3)', 'mold', '뱅쇼 잔.'); b.lathe([(0.040, 0), (0.046, 0.10)], 8); b.prism([[0.044, 0.025], [0.080, 0.035], [0.080, 0.075], [0.044, 0.085], [0.044, 0.070], [0.066, 0.064], [0.066, 0.045], [0.044, 0.040]], 'xz', -0.008, 0.016)
b = D.new('mug_w', 'Wine in the mug', '#5c1020', GLASS, 'cast'); b.prism(ngon(0.040, 8), 'xy', 0.098, 0.004)
for x, y in ((-0.02, -1.02), (0.10, -0.92), (-0.65, -1.04), (0.02, -0.80)): D.put('mug', (x, y, 0.98)); D.put('mug_w', (x, y, 0.98))
for i in range(7): D.put('mug', (-1.25 + 0.16 * i, 0.72, 1.56))
b = D.new('roll', 'Chimney cake', '#c98a45', FOOD, '"baking"', '굴뚝 빵: 설탕을 묻혀 돌돌 말아 구운 빵.'); b.lathe([(0.055, 0), (0.062, 0.03), (0.054, 0.06), (0.062, 0.10), (0.052, 0.165)], 7); b.bowl([(0.036, 0.10), (0.036, 0.18)], 8)
for i, (x, y) in enumerate(((0.36, -0.62), (0.50, -0.70), (0.64, -0.62), (0.43, -0.80), (0.57, -0.88), (0.78, -0.72))): D.turn('roll', (x, y, 0.98), 25 * i)
b = D.new('heart', 'Gingerbread heart', '#9a5a2c', FOOD, '"baking"', '생강 과자 하트.'); hp = [[0, -0.085], [0.080, 0.005], [0.078, 0.055], [0.042, 0.078], [0, 0.050], [-0.042, 0.078], [-0.078, 0.055], [-0.080, 0.005]]; b.prism(hp, 'xz', 0, 0.018)
b = D.new('heart_i', 'Icing', '#fff4e8', FOOD, '"piping"'); b.prism([[x * 0.86, z * 0.86] for x, z in hp], 'xz', 0.014, 0.008, holes=poly([[x * 0.70, z * 0.70] for x, z in hp]))
for i in range(5): x = 0.35 + 0.22 * i; D.put('heart', (x, -0.94, 1.80 - 0.02 * (i % 2))); D.put('heart_i', (x, -0.94, 1.80 - 0.02 * (i % 2)))
b = D.new('cookie', 'Cookie tray', '#e3b672', FOOD, '"baking"', '과자 쟁반.'); [b.prism([[cx + 0.045 * math.cos(a), cy + 0.045 * math.sin(a)] for a in (0, 1.05, 2.09, 3.14, 4.19, 5.24)], 'xy', 0.02, 0.02) for cx in (-0.10, 0, 0.10) for cy in (-0.055, 0.055)]
b = D.new('cookie_t', 'Tray', '#cfd3d6', STEEL, 'stamp'); b.box(-0.17, 0.17, -0.12, 0.12, 0, 0.022); D.put('cookie', (1.22, -0.78, 0.98)); D.put('cookie_t', (1.22, -0.78, 0.98))
b = D.new('xs_lamp', 'Hanging lantern light', '#ffd890', GLASS, 'mold'); b.lathe([(0.05, 0), (0.085, 0.04), (0.085, 0.16), (0.05, 0.20)], 6); c = D.new('xs_lamp_f', 'Hanging lantern frame', '#2e3336', IRON, 'forge'); c.lathe([(0.10, 0.19), (0.02, 0.27)], 6); c.box(-0.008, 0.008, -0.008, 0.008, 0.26, 0.50)
for x in (-0.75, 0.75): D.put('xs_lamp', (x, -0.1, 1.82)); D.put('xs_lamp_f', (x, -0.1, 1.82))

# ═════════ 파스텔 박공집 (6x5x9) ═════════
def house(node, off, tag, gable):
    D.group(node, off)
    if f'{tag}_body' not in D.parts:
        b = D.new(f'{tag}_body', 'House body', '#e3a79a', PLASTER, '"plastering"', '앞벽 위가 물결 모양 박공인 집.'); b.box(-2.9, 2.9, -2.3, 2.5, -0.4, 6.4); b.prism([[-2.9, 6.3], [2.9, 6.3], [0, 9.0]], 'xz', -2.5, 4.5); b.prism(gable, 'xz', 2.10, 0.34)
        t = D.new(f'{tag}_trim', 'White trim', '#f3ecdf', PLASTER, 'cast', '흰 띠와 박공 테, 모서리 기둥.')
        t.box(-3.02, 3.02, -2.42, 2.6, 6.22, 6.46); t.box(-2.98, 2.98, -2.38, -2.2, 3.05, 3.22); big = [[x * 1.045, z + 0.10 if z > 6.5 else z] for x, z in gable]; t.prism(big, 'xz', 2.12, 0.36, holes=poly([[x * 0.95, 6.2 + (z - 6.2) * 0.96] for x, z in gable]))
        for s in (-1, 1): t.box(*sorted((s * 2.55, s * 2.96)), -2.37, -2.2, -0.4, 6.3)
        r = D.new(f'{tag}_roof', 'Tile roof', '#b5533c', TILE, 'mold then "firing"', '가파른 붉은 기와 지붕.')
        for s in (-1, 1): r.prism([[0, 9.0], [s * 3.12, 6.10], [s * 3.18, 6.24], [0, 9.16]][::-s], 'xz', -2.62, 4.72)
        r.box(-0.10, 0.10, -2.08, 2.62, 9.06, 9.20)
    for k in ('body', 'trim', 'roof'): D.put(f'{tag}_{k}')
    return tag
curve = [[-2.9, 6.3], [2.9, 6.3], [2.9, 6.75], [2.45, 6.85], [2.2, 7.35], [1.75, 7.75], [1.35, 7.85], [1.28, 8.45], [0.85, 8.95], [0.0, 9.35], [-0.85, 8.95], [-1.28, 8.45], [-1.35, 7.85], [-1.75, 7.75], [-2.2, 7.35], [-2.45, 6.85], [-2.9, 6.75]]
step = [[-2.9, 6.3], [2.9, 6.3], [2.9, 7.0], [2.25, 7.0], [2.25, 7.7], [1.6, 7.7], [1.6, 8.4], [0.95, 8.4], [0.95, 9.05], [0.45, 9.05], [0, 9.45], [-0.45, 9.05], [-0.95, 9.05], [-0.95, 8.4], [-1.6, 8.4], [-1.6, 7.7], [-2.25, 7.7], [-2.25, 7.0], [-2.9, 7.0]]
window(D, 'oh_win', 0.82, 1.45, 'flat', 0.13, 0.08, bars=(1, 1), sill=0.08, head=0.08, color='#f3ecdf'); window(D, 'oh_low', 1.35, 1.75, 'seg', 0.13, 0.09, n=4, bars=(2, 1), sill=0.08, color='#f3ecdf'); window(D, 'oh_door', 1.15, 2.25, 'round', 0.16, 0.12, n=6, bars=(1, 0), door=True, color='#e9dfcc', title='Door'); plain(D, 'oh_side', 0.82, 1.35, 'flat', 0.11); window(D, 'oh_attic', 0.60, 0.95, 'round', 0.11, 0.08, n=6, bars=(1, 0), sill=0.06, color='#f3ecdf')
b = D.new('oh_step', 'Door step', '#b9ac92', STONE, 'carve'); b.box(-0.95, 0.95, -0.75, 0.05, -0.3, 0.14)
b = D.new('chim', 'Chimney', '#b06a50', TILE, 'mold'); b.box(-0.28, 0.28, -0.28, 0.28, 0, 1.5); b.box(-0.35, 0.35, -0.35, 0.35, 1.45, 1.62)
b = D.new('oh_lamp', 'Wall lantern frame', '#2e3336', IRON, 'forge'); b.box(-0.02, 0.02, -0.34, 0.0, 0.30, 0.34); b.lathe([(0.12, 0.20), (0.02, 0.30)], 6, at=(0, -0.32, 0))
b = D.new('oh_lamp_g', 'Wall lantern light', '#ffe0a4', GLASS, 'mold'); b.lathe([(0.055, -0.15), (0.10, 0.21)], 6, at=(0, -0.32, 0))
def fill_house(door_x):
    for x in (-1.75, 0, 1.75): place(D, 'oh_win', (x, -2.3, 3.95), lit=None)
    place(D, 'oh_door', (door_x, -2.3, 0.14), lit=True); D.put('oh_step', (door_x, -2.3, 0)); place(D, 'oh_low', (-door_x * 0.62, -2.3, 0.85), lit=True)
    place(D, 'oh_attic', (0, -2.44, 7.15), lit=True); D.put('chim', (1.45, 1.1, 7.35))
    for s in (-1, 1):
        for y in (-0.9, 1.1): place(D, 'oh_side', (s * 2.9, y, 4.0), s * 90); place(D, 'oh_side', (s * 2.9, y, 1.0), s * 90)
    x = door_x + (0.95 if door_x < 0 else -0.95); D.put('oh_lamp', (x, -2.3, 2.15)); D.put('oh_lamp_g', (x, -2.3, 2.15))
house('old-house', (82, 0, 0), 'ha', curve); fill_house(-1.55)
house('old-house-b', (92, 0, 0), 'hb', step); fill_house(1.55)
D.save()
