"""겨울 온천(노천 족욕탕, 눈 덮인 돌 등롱, 군밤 화로)을 3D Builds 파일로 쓴다."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '/root/work/models/lib')
from pd import *
STONE = '"Granite" (density: 2650 kg/m3)'; SNOW = '"Snow" (density: 300 kg/m3)'; IRON = '"Cast iron" (density: 7200 kg/m3)'; CEDAR = '"Cedar" (density: 380 kg/m3)'
D = Design(sys.argv[1], '겨울 노천 족욕탕', '왼쪽부터 족욕탕, 돌 등롱, 군밤 화로')
rng = random.Random(21)

def rock(name, a, b, h, seed, cuts=7, snow=True):
    """바위: 둥근 덩어리를 여러 방향으로 비스듬히 깎고 거친 결을 준다. 바닥은 땅에 묻힌다."""
    r = random.Random(seed)
    p = D.part(name, 'Rock', '#8d8780', STONE, '"weathering"').note('바위: 둥근 덩어리를 여러 방향으로 깎은 모양.')
    m = lambda v: f'{v * 1000:.0f} mm'
    items = [f'ball([0, 0, {m(h * 0.36)}], d: [{m(a)}, {m(b)}, {m(h * 1.45)}])', f'ball([{m(a * 0.16)}, {m(-b * 0.10)}, {m(h * 0.28)}], d: [{m(a * 0.86)}, {m(b * 0.9)}, {m(h * 1.1)}])']
    for i in range(cuts):
        t = 2 * math.pi * (i + r.uniform(-0.3, 0.3)) / cuts; tilt = r.uniform(4, 20); reach = r.uniform(0.80, 0.95)
        x, y = math.cos(t), math.sin(t); d = reach * (a * b / 4) / math.sqrt((b / 2 * x) ** 2 + (a / 2 * y) ** 2); big = 2 * max(a, b)
        # 판을 세워 바깥쪽을 깎는다. z축을 돌린 뒤 안쪽으로 기울인다.
        items.append(f'cut(slab(rect({m(big)}, {m(big)}), {m(big)}, on: yz, turn: [0, {-tilt:.1f} deg, {math.degrees(t):.1f} deg], at: [{m(x * (d + big / 2))}, {m(y * (d + big / 2))}, {m(h * 0.35)}]), blend: {m(min(a, b) * 0.05)})')
    tx, ty = r.uniform(-9, 9), r.uniform(-9, 9); big = 3 * max(a, b)
    items.append(f'cut(slab(rect({m(big)}, {m(big)}), {m(h)}, on: xy, turn: [{tx:.1f} deg, {ty:.1f} deg, 0], at: [0, 0, {m(h * 1.47)}]), blend: {m(min(a, b) * 0.08)})')
    items.append(f'raise(ball([0, 0, {m(h * 0.4)}], d: {m(3 * max(a, b))}), by: {m(min(a, b) * 0.035)}, rough: {m(min(a, b) * 0.30)})')
    body = '  {} = sculpt([\n    ' + ',\n    '.join(items)
    tail = f'], blend: {m(min(a, b) * 0.2)}, detail: {max(a, b, h) * 1000 / 55:.1f} mm)'
    p.raw(body.format('rock') + '\n  ' + tail)
    if snow:
        q = D.part(name + '_snow', 'Snow on rock', '#f3f6fa', SNOW, '"snowfall"').note('바위 위에 소복이 쌓인 눈: 같은 바위 모양을 두껍게 부풀린 뒤 윗부분만 남겼다.')
        big = 3 * max(a, b); tx, ty = r.uniform(-14, 14), r.uniform(-14, 14)
        q.raw(body.format('snow') + f',\n    raise(ball([0, 0, {m(h * 0.95)}], d: {m(2 * max(a, b))}), by: {m(0.022 + h * 0.05)}),\n    cut(slab(rect({m(big)}, {m(big)}), {m(h * 2)}, on: xy, turn: [{tx:.1f} deg, {ty:.1f} deg, 0], at: [0, 0, {m(-h * 0.26)}]), blend: {m(0.03)})\n  ' + tail)
rock('rock_a', 0.66, 0.52, 0.38, 3); rock('rock_b', 0.56, 0.48, 0.30, 8); rock('rock_c', 0.80, 0.56, 0.48, 5); rock('rock_d', 0.44, 0.38, 0.24, 13); rock('rock_e', 0.30, 0.26, 0.16, 17, snow=False)

# ───────── 족욕탕 ─────────
D.group('onsen', (0, 0, 0))
p = D.part('pool_floor', 'Pool floor', '#5d6663', STONE, 'carve').note('탕 바닥: 물 아래 어두운 돌. 물은 게임에서 그린다(높이 0.18).')
p.box(-1.42, 1.42, -1.02, 1.05, -0.35, 0.03); D.put('pool_floor')
p = D.part('pool_rim', 'Pool rim', '#7f7c75', STONE, 'carve').note('물가 돌턱: 바위 사이로 물이 새어 보이지 않게 안쪽을 두른다. 안쪽 물 자리는 2.6 x 1.8.')
b = p.prism(f'rect(3040 mm, 2170 mm, center: [0, -35 mm])', 'xy', -0.35, 0.555, holes='rect(2600 mm, 1800 mm)'); p.raw(f'  soft = chamfer(edges({b}.top), 28 mm)')
D.put('pool_rim')
# 바위 테. 앞(+Z)은 낮아서 바다가 보인다. 물 자리 2.6 x 1.8은 비운다.
ring = [('rock_d', -1.02, -1.10, 10, 0), ('rock_b', -0.62, -1.15, 200, 1), ('rock_d', -0.24, -1.08, 80, 0), ('rock_b', 0.18, -1.16, 30, 1), ('rock_d', 0.60, -1.09, 150, 1), ('rock_b', 1.02, -1.14, 100, 0),
        ('rock_a', 1.48, -0.98, 60, 1), ('rock_b', 1.58, -0.50, 95, 0), ('rock_a', 1.62, 0.02, 80, 1), ('rock_c', 1.64, 0.62, 100, 1), ('rock_a', 1.70, 1.22, 40, 0),
        ('rock_a', -1.46, -0.96, 130, 1), ('rock_c', -1.64, -0.42, 85, 1), ('rock_b', -1.58, 0.16, 270, 0), ('rock_a', -1.63, 0.68, 100, 1), ('rock_c', -1.74, 1.26, 60, 1),
        ('rock_e', -1.30, -1.36, 0, 0), ('rock_e', 0.40, -1.40, 50, 0), ('rock_e', 1.28, -1.34, 20, 0), ('rock_e', -0.30, -1.42, 100, 0), ('rock_e', 1.98, -0.30, 70, 0), ('rock_e', -2.00, 0.10, 10, 0), ('rock_d', 2.00, 0.42, 0, 1), ('rock_d', -1.96, -0.86, 40, 0)]
for name, x, y, deg, snow in ring:
    D.turn(name, (x, y, 0), deg)
    if snow: D.turn(name + '_snow', (x, y, 0), deg)
p = D.part('deck_board', 'Deck boards', '#a9794f', CEDAR).note('나무 데크: 둘이 앉아 발을 담그는 자리. 앞 모서리를 둥글렸다.')
p.box(-1.38, 1.38, 0.90, 1.05, 0.375, 0.42, soft=0.012)
for i in range(5): p.box(-1.38, 1.38, 1.058 + 0.148 * i, 1.058 + 0.148 * i + 0.140, 0.38, 0.42)
D.put('deck_board')
p = D.part('deck_frame', 'Deck frame', '#6f4c36', CEDAR).note('데크 틀과 다리.')
p.box(-1.34, 1.34, 0.95, 1.02, 0.27, 0.38); p.box(-1.34, 1.34, 1.70, 1.77, 0.27, 0.38)
for x in (-1.30, 0.0, 1.30):
    p.box(x - 0.035, x + 0.035, 1.0, 1.72, 0.28, 0.378)
    for y in (0.985, 1.735): p.box(x - 0.045, x + 0.045, y - 0.045, y + 0.045, -0.35, 0.30)
p.box(-1.30, 1.30, 1.055, 1.075, 0.02, 0.30); D.put('deck_frame')
p = D.part('bamboo_spout', 'Bamboo spout', '#8fa35a', '"Bamboo" (density: 700 kg/m3)', 'cut').note('대나무 물길: 왼쪽 바위에서 탕으로 물이 떨어진다.')
c = (-1.60, -0.02, 0); p.sweep([[-1.86, -0.12, 0.70], [-1.10, -0.02, 0.545]], ngon(0.038, 8)); 
for t in (0.0, 0.33, 0.66, 0.97): q = [lerp(-1.86, -1.10, t), lerp(-0.12, -0.02, t), lerp(0.70, 0.545, t)]; q2 = [lerp(-1.86, -1.10, t + 0.025), lerp(-0.12, -0.02, t + 0.025), lerp(0.70, 0.545, t + 0.025)]; p.beam(q, q2, ngon(0.043, 8))
for x, y in ((-1.72, -0.20), (-1.68, -0.005)): p.beam([x, y, 0.2], [x + (-1.70 - x) * 0.4, y + (-0.10 - y) * 1.6, 0.78], ngon(0.018, 6), up=(1, 0, 0))
D.put('bamboo_spout')
p = D.part('spout_hole', 'Spout opening', '#23271a', '"Bamboo" (density: 700 kg/m3)', 'cut').note('대나무 끝의 어두운 구멍.'); p.sweep([[-1.112, -0.0216, 0.5474], [-1.097, -0.0196, 0.5444]], ngon(0.030, 8)); D.put('spout_hole')
p = D.part('bucket', 'Wooden bucket', '#c39a6b', CEDAR, 'saw then glue').note('나무 물통: 놋쇠 띠를 둘렀다.'); p.lathe([(0.088, 0), (0.105, 0.135)], 12); p.bowl([(0.078, 0.02), (0.094, 0.14)], 12); D.put('bucket', (1.08, 1.42, 0.42))
p = D.part('bucket_band', 'Bucket bands', '#b78b45', '"Brass" (density: 8500 kg/m3)', 'bend').note('물통 띠.')
for z, r in ((0.025, 0.0935), (0.10, 0.1025)): p.lathe([(r, z), (r + 0.0015, z + 0.014)], 12)
D.put('bucket_band', (1.08, 1.42, 0.42))
p = D.part('towel', 'Folded towels', '#f1ece2', '"Cotton" (density: 300 kg/m3)', 'sew then fold').note('개어 둔 수건 두 장.')
p.raw('  soft = sculpt([slab(rect(240 mm, 170 mm, corner: 20 mm), 38 mm, on: xy, round: 30 mm, at: [0, 0, 19 mm])], detail: 4 mm)'); D.turn('towel', (-1.08, 1.45, 0.42), 8)
p = D.part('towel_top', 'Folded towel', '#d98a6a', '"Cotton" (density: 300 kg/m3)', 'sew then fold').note('위 수건.')
p.raw('  soft = sculpt([slab(rect(225 mm, 160 mm, corner: 20 mm), 36 mm, on: xy, round: 30 mm, at: [0, 0, 18 mm])], detail: 4 mm)'); D.turn('towel_top', (-1.08, 1.45, 0.456), 3)

# ───────── 돌 등롱 ─────────
D.group('lantern', (4.0, 0, 0))
p = D.part('stone_base', 'Stone lantern', '#a8a299', STONE, 'carve').note('돌 등롱: 여덟 모 받침, 잘록한 기둥, 불집, 처마가 들린 지붕.')
s8 = math.pi / 8
p.lathe([(0.30, -0.35), (0.30, 0.06), (0.24, 0.10)], 8, start=s8); p.lathe([(0.20, 0.09), (0.21, 0.13), (0.115, 0.20), (0.095, 0.36), (0.115, 0.52), (0.21, 0.59), (0.235, 0.63), (0.235, 0.67), (0.20, 0.69)], 8, start=s8)
p.lathe([(0.165, 0.68), (0.165, 0.94)], 8, start=s8)
for k, plane in enumerate(('yz', 'xz')): p.raw(f'  sketch win{k} on {plane} {{ hole = rect(104 mm, 170 mm, center: [0, 812 mm], corner: [20 mm, 20 mm, 0, 0]) }}\n  open{k} = cut(win{k}, depth: 500 mm, both: true)')
D.put('stone_base')
p = D.part('stone_roof', 'Lantern roof', '#9d978e', STONE, 'carve').note('등롱 지붕과 꼭지.')
p.lathe([(0.20, 0.925), (0.315, 0.955), (0.325, 0.985), (0.20, 1.06), (0.085, 1.125)], 8, start=s8); p.lathe([(0.055, 1.11), (0.07, 1.15), (0.06, 1.20), (0.012, 1.25)], 8); D.put('stone_roof')
p = D.part('lantern_glow', 'Lantern light', '#ffc978', '"Paper" (density: 700 kg/m3)', 'cut').note('불집 안에서 비치는 불빛.'); p.lathe([(0.118, 0.70), (0.118, 0.93)], 8, start=s8); D.put('lantern_glow')
p = D.part('roof_snow', 'Snow on roof', '#f3f6fa', SNOW, '"snowfall"').note('지붕에 쌓인 눈.')
p.lathe([(0.285, 0.985), (0.292, 1.018), (0.268, 1.042), (0.19, 1.092), (0.095, 1.142), (0.06, 1.150)], 8, start=s8); D.put('roof_snow')

# ───────── 군밤 화로 ─────────
D.group('brazier', (5.4, 0, 0))
p = D.part('fire_pot', 'Brazier', '#3d3a38', IRON, 'cast').note('군밤 화로: 다리 셋 달린 둥근 무쇠 화로.')
p.lathe([(0.12, 0.14), (0.20, 0.18), (0.245, 0.28), (0.255, 0.38), (0.285, 0.395), (0.285, 0.42)], 12); p.bowl([(0.215, 0.32), (0.245, 0.43)], 12)
for k in range(3):
    a = math.radians(90 + 120 * k); c, s = math.cos(a), math.sin(a); p.sweep([[0.15 * c, 0.15 * s, 0.20], [0.24 * c, 0.24 * s, 0.10], [0.22 * c, 0.22 * s, -0.03]], [[-0.022, -0.016], [0.022, -0.016], [0.016, 0.018], [-0.016, 0.018]], up=(c, s, 0))
for sx in (-1, 1): p.sweep([[sx * 0.262, -0.06, 0.36], [sx * 0.325, -0.045, 0.36], [sx * 0.325, 0.045, 0.36], [sx * 0.262, 0.06, 0.36]], ngon(0.010, 5))
D.put('fire_pot')
p = D.part('ember_bed', 'Ember bed', '#ff7a2c', '"Charcoal" (density: 400 kg/m3)', '"burning"').note('빨갛게 달아오른 숯 바닥.'); p.lathe([(0.226, 0.322), (0.222, 0.335), (0.10, 0.352)], 12); D.put('ember_bed')
p = D.part('coal', 'Charcoal', '#4a4441', '"Charcoal" (density: 400 kg/m3)', 'saw').note('숯 덩이: 가장자리에 재가 앉았다.'); p.prism(ngon(0.024, 5), 'yz', -0.045, 0.09)
for i in range(10):
    t = 2 * math.pi * i / 8 if i < 8 else 2 * math.pi * i / 3; r = 0.155 if i < 8 else 0.06; D.turn('coal', (r * math.cos(t), r * math.sin(t), 0.352 + 0.006 * (i % 2)), rng.uniform(0, 180))
p = D.part('roast_pan', 'Chestnut grill', '#6b6d70', '"Steel" (density: 7850 kg/m3)', 'weld').note('군밤 석쇠: 테와 철망, 긴 손잡이.')
p.prism(ngon(0.215, 13), 'xy', 0.445, 0.028, holes=f'polygon({pts(ngon(0.205, 13))})')
p.sweep([[0.15, -0.150, 0.455], [0.30, -0.30, 0.475], [0.40, -0.40, 0.49]], ngon(0.009, 5)); D.put('roast_pan')
p = D.part('grill_wire', 'Grill wires', '#6b6d70', '"Steel" (density: 7850 kg/m3)', 'weld').note('석쇠 철사: 한 방향을 만들고 돌려서 겹친다.')
for i in range(-4, 5): y = 0.046 * i; w = math.sqrt(max(0.0, 0.208 ** 2 - y * y)); p.box(-w, w, y - 0.0025, y + 0.0025, 0.446, 0.450)
D.put('grill_wire'); D.turn('grill_wire', (0, 0, 0.003), 90)
p = D.part('pan_grip', 'Wood grip', '#8a5d3a', CEDAR, 'turn').note('석쇠의 나무 손잡이.'); p.sweep([[0.335, -0.335, 0.481], [0.445, -0.445, 0.4975]], ngon(0.016, 7)); D.put('pan_grip')
p = D.part('chestnut', 'Roasted chestnut', '#6a3a20', '"Food" (density: 1000 kg/m3)', '"roasting"').note('군밤: 아래가 납작하고 위가 뾰족하다.'); p.lathe([(0.0225, 0.004), (0.0205, 0.021), (0.003, 0.034)], 6, squash=0.82)
p = D.part('chestnut_open', 'Opened chestnut', '#e8c26a', '"Food" (density: 1000 kg/m3)', '"roasting"').note('껍질이 벌어져 보이는 노란 속.'); p.prism([[-0.006, -0.012], [0.006, -0.010], [0.003, 0.012], [-0.004, 0.010]], 'xy', 0.018, 0.0095)
k = 0
for r, m_ in ((0.0, 1), (0.070, 4), (0.143, 8)):
    for i in range(m_):
        t = 2 * math.pi * (i + 0.3 * (m_ % 3)) / m_ + rng.uniform(-0.08, 0.08); x, y = r * math.cos(t), r * math.sin(t); d = rng.uniform(0, 360); D.turn('chestnut', (x, y, 0.452), d)
        if k % 2 == 0: D.turn('chestnut_open', (x, y, 0.452), d)
        k += 1
D.save()
