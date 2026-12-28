"""필리핀: 균형대가 달린 돛배, 축제 북, 깃털 머리 장식, 대나무 오두막."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'venice'))
from nationkit import *
D = Place(sys.argv[1], '보라카이의 새해', '돛배, 북, 깃털 머리 장식, 대나무 오두막')
rng = random.Random(3)
BAMBOO = '"Bamboo" (density: 700 kg/m3)'; LEAF = '"Palm leaf" (density: 200 kg/m3)'
def gild(name, title, note=None): return D.new(name, title, '#d3a648', BRASS, '"gilding"', note)

# ═════════ 돛배: 길이 8 (z축), 앞 -Y, 물 y 0 ═════════
D.group('outrigger')
b = D.new('ob_hull', 'Slim hull', '#f4efe2', WOOD, 'saw', '가늘고 긴 배 몸통: 앞뒤 끝이 들린다.')
sec = [(-4.0, 0.05, 0.42, 0.98), (-3.2, 0.20, 0.02, 0.76), (-1.6, 0.36, -0.22, 0.60), (0.6, 0.38, -0.24, 0.56), (2.6, 0.26, -0.10, 0.62), (3.9, 0.05, 0.34, 0.84)]
names = []
for y, w, z0, z1 in sec: s = b.id('ring'); names.append(s); b.raw(f'  sketch {s} on xz({n(-y)}) {{ outline = {poly([[-w * 0.35, z0], [w * 0.35, z0], [w, lerp(z0, z1, 0.55)], [w, z1], [-w, z1], [-w, lerp(z0, z1, 0.55)]])} }}')
for p, q in zip(names, names[1:]): b.raw(f'  {b.id("band")} = loft([{p}, {q}])')
D.put('ob_hull')
def ztop(y):
    for (ya, _, _, a), (yb, _, _, c) in zip(sec, sec[1:]):
        if ya <= y <= yb: return lerp(a, c, (y - ya) / (yb - ya))
def wtop(y):
    for (ya, a, _, _), (yb, c, _, _) in zip(sec, sec[1:]):
        if ya <= y <= yb: return lerp(a, c, (y - ya) / (yb - ya))
b = D.new('ob_gun', 'Coloured gunwale', '#2f86a8', WOOD, 'saw', '몸통 위 파란 테와 안쪽 바닥.')
for s in (-1, 1): ys = [-3.9, -3.2, -1.6, 0.6, 2.6, 3.8]; b.sweep([[s * wtop(y), y, ztop(y) + 0.02] for y in ys], [[-0.035, -0.05], [0.035, -0.05], [0.035, 0.05], [-0.035, 0.05]])
D.put('ob_gun')
b = D.new('ob_well', 'Hull deck', '#8a5f3e', WOOD, 'saw', '배 안쪽 바닥.'); b.prism([[-0.30, -1.6], [0.30, -1.6], [0.32, 0.6], [0.22, 2.4], [-0.22, 2.4], [-0.32, 0.6]], 'xy', 0.56, 0.045); D.put('ob_well')
b = D.new('ob_float', 'Bamboo float', '#d8b873', BAMBOO, 'cut', '양옆의 대나무 균형대: 앞이 들려 있다.'); b.sweep([[0, -3.3, 0.36], [0, -2.5, 0.06], [0, 2.6, 0.02], [0, 3.1, 0.10]], ngon(0.085, 7), up=(0, 0, 1)); [D.put('ob_float', (s * 2.0, 0, 0)) for s in (-1, 1)]
b = D.new('ob_arm', 'Outrigger arm', '#c9a45e', BAMBOO, 'bend', '몸통과 균형대를 잇는 굽은 대나무 팔.'); b.sweep([[-2.02, 0, 0.12], [-1.72, 0, 0.44], [-0.9, 0, 0.70], [0.9, 0, 0.70], [1.72, 0, 0.44], [2.02, 0, 0.12]], ngon(0.045, 5), up=(0, 1, 0)); [D.put('ob_arm', (0, y, 0)) for y in (-1.65, 0.45, 2.0)]
b = D.new('ob_net', 'Rope net seat', '#f0e4c6', CLOTH, '"knotting"', '사람이 앉는 그물 자리: 몸통과 균형대 사이. 높이 0.72.')
for s in (-1, 1):
    for i in range(8): x = s * (0.46 + 0.165 * i); z = 0.70 if abs(x) < 0.92 else 0.70 - (abs(x) - 0.92) * 0.32; b.box(x - 0.012, x + 0.012, -1.62, 0.44, z + 0.03, z + 0.048)
D.put('ob_net'); b = D.new('ob_net_x', 'Net cross ropes', '#f0e4c6', CLOTH, '"knotting"', '그물의 가로줄.')
for s in (-1, 1):
    for j in range(12): y = -1.55 + 0.175 * j; b.prism([[s * 0.42, 0.735], [s * 0.92, 0.735], [s * 1.64, 0.505], [s * 1.64, 0.518], [s * 0.92, 0.748], [s * 0.42, 0.748]][::s], 'xz', -y - 0.012, 0.024)
D.put('ob_net_x')
b = D.new('ob_mast', 'Bamboo mast and booms', '#c9a45e', BAMBOO, 'cut', '돛대와 비스듬한 활대.'); b.lathe([(0.07, 0.5), (0.04, 6.4)], 7, at=(0, -0.55, 0)); b.beam((0, -0.50, 1.25), (0, 3.1, 1.45), ngon(0.04, 5)); b.beam((0, -0.55, 6.25), (0, -3.75, 0.95), ngon(0.012, 3), up=(1, 0, 0)); [b.beam((0, -0.55, 6.0), (s * 1.95, 0.45, 0.25), ngon(0.010, 3), up=(0, 1, 0)) for s in (-1, 1)]; D.put('ob_mast')
for tag, col, sail in (('ob_sail', '#2f7fb4', [[-0.42, 1.42], [3.05, 1.56], [1.9, 2.95], [0.55, 4.9], [-0.48, 6.1]]), ('ob_jib', '#f7f2e6', [[-0.68, 5.55], [-3.55, 1.22], [-2.4, 1.35], [-0.72, 1.30]])):
    b = D.new(tag, 'Sail', col, CLOTH, 'sew', '세모 돛. 바람에 부푼 모양은 Blender에서 만든다.'); b.prism(sail, 'yz', -0.008, 0.016); D.put(tag)
b = D.new('ob_stripe', 'Sail stripes', '#f6b53c', CLOTH, 'sew', '돛의 노란 줄.'); b.prism([[-0.43, 2.05], [2.60, 2.12], [2.28, 2.50], [-0.44, 2.50]], 'yz', -0.012, 0.024); D.put('ob_stripe')
b = D.new('ob_seat', 'Bench plank', '#b98a5c', WOOD, 'saw', '몸통 위의 나무 자리. 앉는 높이 0.76.'); b.box(-0.46, 0.46, -0.16, 0.16, 0.72, 0.76); [D.put('ob_seat', (0, y, 0)) for y in (0.9, 1.6)]
tiny(D, 'ob_bulb', 0.04); [D.put('ob_bulb', q) for q in chain((0, -0.55, 6.2), (0, 3.6, 0.95), 0.35, 14)[1:-1]]

# ═════════ 축제 북 ═════════
D.group('drum', (8, 0, 0))
b = D.new('dr_body', 'Festival drum', '#b8412f', WOOD, 'saw', '축제 북 통: 가운데가 살짝 부른 통에 색 무늬.'); b.lathe([(0.225, 0.30), (0.265, 0.45), (0.265, 0.62), (0.225, 0.77)], 14); D.put('dr_body')
b = D.new('dr_head', 'Drum head', '#f3e6cb', '"Leather" (density: 900 kg/m3)', '"stretching"', '북 가죽. 윗면 높이 0.80.'); b.lathe([(0.232, 0.765), (0.225, 0.80)], 14); D.put('dr_head')
g = gild('dr_ring', 'Drum hoops'); [g.lathe([(0.240, z), (0.240, z + 0.03)], 14) for z in (0.30, 0.745)]; D.put('dr_ring')
b = D.new('dr_tri', 'Painted triangle', '#f2c040', WOOD, '"painting"', '통에 그린 세모 무늬.'); b.prism([[-0.055, -0.07], [0.055, -0.07], [0, 0.07]], 'xz', 0.262, 0.008); c = D.new('dr_tri_b', 'Painted triangle, teal', '#2f8f8a', WOOD, '"painting"'); c.prism([[-0.055, 0.07], [0, -0.07], [0.055, 0.07]], 'xz', 0.262, 0.008)
for i in range(14): D.turn('dr_tri' if i % 2 else 'dr_tri_b', (0, 0, 0.535), 360 / 14 * (i + 0.5))
b = D.new('dr_stand', 'Bamboo stand', '#c9a45e', BAMBOO, 'cut', '대나무 받침 다리.'); [b.beam((0.27 * math.cos(a), 0.27 * math.sin(a), 0), (-0.15 * math.cos(a), -0.15 * math.sin(a), 0.33), ngon(0.022, 5)) for a in (0.5, 2.6, 4.7)]; D.put('dr_stand')
b = D.new('dr_stick', 'Drum sticks', '#e6cf9f', WOOD, 'turn', '솜뭉치가 달린 북채 한 쌍.'); b.lathe([(0.010, 0), (0.008, 0.26)], 5); b.lathe([(0.012, 0.25), (0.028, 0.28), (0.014, 0.32)], 6); D.put('dr_stick', (-0.14, 0.05, 0.815), (0.9, -0.42, 0.06), (0, 0.1, 1)); D.put('dr_stick', (-0.10, 0.13, 0.815), (0.85, -0.50, 0.06), (0, 0.1, 1))

# ═════════ 깃털 머리 장식: 원점은 머리띠 가운데 ═════════
D.group('feather-crown', (10, 0, 0))
b = D.new('fc_band', 'Woven head band', '#c23b2e', CLOTH, '"weaving"', '머리띠: 안지름 0.60.'); b.prism(ngon(0.315, 16), 'xy', -0.045, 0.09, holes=poly(ngon(0.300, 16))); D.put('fc_band')
g = gild('fc_gold', 'Gold trims'); [g.prism(ngon(0.322, 16), 'xy', z, 0.016, holes=poly(ngon(0.312, 16))) for z in (-0.048, 0.034)]; D.put('fc_gold')
def feather(tag, col, L, w): p = D.new(tag, 'Feather', col, FLOWER, '"growing"', f'깃털 하나. 길이 {L} m.'); p.prism([[-0.008, 0], [0.008, 0], [w * 0.75, L * 0.30], [w, L * 0.60], [w * 0.72, L * 0.86], [0, L], [-w * 0.72, L * 0.86], [-w, L * 0.60], [-w * 0.75, L * 0.30]], 'xz', -0.004, 0.008)
feather('fc_long', '#2f8f9a', 0.54, 0.046); feather('fc_long2', '#3fa66a', 0.50, 0.046); feather('fc_mid', '#f0a63a', 0.40, 0.042); feather('fc_mid2', '#f7e3b0', 0.40, 0.042); feather('fc_low', '#d9475c', 0.24, 0.040)
def fan(tag, a_deg, tilt, r=0.318, up=0.0, back=0.18):
    """이마 앞에서 부채처럼 펼친다. a는 머리띠 둘레의 자리, tilt는 옆으로 눕는 각."""
    a, t = math.radians(a_deg), math.radians(tilt); z_ = norm((math.sin(t), back * math.cos(t), math.cos(t))); D.put(tag, (r * math.sin(a), -r * math.cos(a), up), z_, norm(cross((0, 1, -back), z_)))
for i in range(11): k = i - 5; fan('fc_long' if i % 2 == 0 else 'fc_long2', 13 * k, 12.5 * k, 0.312, 0.01, 0.22)
for i in range(10): k = i - 4.5; fan('fc_mid' if i % 2 else 'fc_mid2', 13 * k, 12.8 * k, 0.322, 0.0, 0.12)
for i in range(9): k = i - 4; fan('fc_low', 14 * k, 15 * k, 0.332, -0.01, 0.02)
b = D.new('fc_gem', 'Shell disc', '#fff3dc', '"Shell" (density: 2700 kg/m3)', 'cut', '가운데 조개 장식과 구슬.'); b.lathe([(0.062, 0), (0.055, 0.016), (0.02, 0.026)], 10); D.put('fc_gem', (0, -0.318, 0.0), (0, -1, 0), (1, 0, 0)); c = D.new('fc_bead', 'Turquoise bead', '#3fb5b0', GLASS, 'mold'); c.lathe([(0.022, 0), (0.012, 0.018)], 6); [D.put('fc_bead', (0.318 * math.sin(a), -0.318 * math.cos(a), 0), (math.sin(a), -math.cos(a), 0), (0, 0, 1)) for a in (math.radians(q) for q in (-75, -50, -25, 25, 50, 75))]

# ═════════ 대나무 오두막 4.6 x 4.8 x 4.8 ═════════
D.group('bamboo-hut', (14, 0, 0))
b = D.new('bh_post', 'Bamboo posts', '#b98f4e', BAMBOO, 'cut', '바닥을 받치는 대나무 기둥과 가로대. 바닥 높이 0.90.')
for x in (-1.9, 0, 1.9):
    for y in (-1.9, -0.5, 1.7): b.lathe([(0.085, -0.4), (0.075, 2.95 if (y != -0.5 or x) and (x or y != -1.9) else 0.86)], 7, at=(x, y, 0))
for y in (-1.9, 1.7): b.beam((-2.05, y, 2.92), (2.05, y, 2.92), ngon(0.06, 5)); b.beam((-2.05, y, 0.80), (2.05, y, 0.80), ngon(0.06, 5))
for x in (-1.9, 1.9): b.beam((x, -2.05, 0.80), (x, 1.85, 0.80), ngon(0.06, 5)); b.beam((x, -2.0, 1.55), (x, -0.5, 1.55), ngon(0.04, 5))
for s in (-1, 1): b.beam((s * 1.9, -1.9, 1.55), (s * 0.62, -1.9, 1.55), ngon(0.04, 5)); [b.beam((s * x, -1.9, 0.88), (s * x, -1.9, 1.55), ngon(0.028, 4), up=(0, 1, 0)) for x in (0.62, 1.05, 1.48)]
D.put('bh_post')
b = D.new('bh_floor', 'Split bamboo floor', '#d0ab68', BAMBOO, 'cut', '쪼갠 대나무 바닥 널.'); [b.box(-2.05, 2.05, -2.05 + 0.33 * i, -2.05 + 0.33 * i + 0.31, 0.84, 0.90) for i in range(12)]; D.put('bh_floor')
b = D.new('bh_wall', 'Woven palm walls', '#c9a868', LEAF, '"weaving"', '야자 잎을 엮은 벽. 창과 문이 뚫려 있다.')
b.prism([[-1.9, 0.9], [1.9, 0.9], [1.9, 2.9], [-1.9, 2.9]], 'xz', 0.46, 0.06, holes=both([poly([[-0.45, 0.8], [0.45, 0.8], [0.45, 2.55], [-0.45, 2.55]])] + [poly([[s * 1.45, 1.55], [s * 0.85, 1.55], [s * 0.85, 2.35], [s * 1.45, 2.35]][::-s]) for s in (-1, 1)]))
b.box(-1.93, 1.93, 1.66, 1.72, 0.9, 2.9); [b.box(x - 0.03, x + 0.03, -0.5, 1.7, 0.9, 2.9) for x in (-1.9, 1.9)]; D.put('bh_wall')
c = D.new('bh_glow', 'Warm light inside', '#ffcf8a', LEAF, '"weaving"', '안쪽 벽에 비치는 불빛.'); c.box(-1.86, 1.86, 1.60, 1.655, 0.92, 2.85); D.put('bh_glow')
b = D.new('bh_frame', 'Window and door frames', '#8f6a38', BAMBOO, 'cut'); [b.prism([[s * 1.52, 1.48], [s * 0.78, 1.48], [s * 0.78, 2.42], [s * 1.52, 2.42]][::-s], 'xz', 0.50, 0.05, holes=poly([[s * 1.45, 1.55], [s * 0.85, 1.55], [s * 0.85, 2.35], [s * 1.45, 2.35]][::-s])) for s in (-1, 1)]; [b.box(x - 0.035, x + 0.035, -0.56, -0.50, 0.9, 2.60) for x in (-0.48, 0.48)]; b.box(-0.52, 0.52, -0.56, -0.50, 2.55, 2.63); [b.prism([[s * 1.52, 2.42], [s * 0.78, 2.42], [s * 0.78, 2.46], [s * 1.52, 2.46]][::-s], 'xz', 0.50, 0.55) for s in (-1, 1)]; D.put('bh_frame')
b = D.new('bh_roof', 'Nipa thatch roof', '#a8875a', LEAF, '"thatching"', '니파 야자 지붕: 세 겹으로 층이 지고 처마 끝이 너덜너덜하다.')
def layer(z0, h0, z1, h1, seed):
    r = random.Random(seed)
    for s in (-1, 1):
        pass
    a, c_ = b.id('ring'), b.id('ring'); (x0, y0), (x1, y1) = h0, h1; b.raw(f'  sketch {a} on xy({n(z0)}) {{ outline = rect({n(2 * x0)}, {n(2 * y0)}, center: {pt([0, -0.1])}) }}\n  sketch {c_} on xy({n(z1)}) {{ outline = rect({n(2 * x1)}, {n(2 * y1)}, center: {pt([0, -0.1])}) }}\n  {b.id("band")} = loft([{a}, {c_}])')
layer(2.62, (2.75, 2.70), 3.45, (1.95, 1.85), 1); layer(3.25, (2.12, 2.02), 4.05, (1.40, 1.08), 2); layer(3.88, (1.55, 1.24), 4.72, (0.85, 0.10), 3); D.put('bh_roof')
b = D.new('bh_fringe', 'Thatch fringe', '#8f7046', LEAF, 'cut', '처마의 너덜한 잎 끝.')
def fringe(name, half, depth, cnt, seed):
    r = random.Random(seed); p = D.new(name, 'Thatch fringe', '#8f7046', LEAF, 'cut'); e = [[-half + 2 * half * i / cnt, -(depth * r.uniform(0.75, 1.1) if i % 2 else depth * 0.35)] for i in range(cnt + 1)]; p.prism(e + [[half, 0.05], [-half, 0.05]], 'xz', -0.03, 0.05); return name
D.parts.pop('bh_fringe'); 
for k, (hx, hy, z) in enumerate(((2.75, 2.70, 2.64), (2.12, 2.02, 3.27), (1.55, 1.24, 3.90))):
    A = fringe(f'fr_x{k}', hx, 0.26, 18 - 4 * k, 10 + k); B = fringe(f'fr_y{k}', hy, 0.26, 18 - 4 * k, 20 + k); D.turn(A, (0, -hy - 0.1, z), 0); D.turn(A, (0, hy - 0.1, z), 180); D.turn(B, (hx, -0.1, z), 90); D.turn(B, (-hx, -0.1, z), -90)
b = D.new('bh_ridge', 'Ridge bundle', '#8f7046', LEAF, '"tying"', '용마루를 묶은 잎 다발.'); b.beam((-1.0, -0.1, 4.74), (1.0, -0.1, 4.74), ngon(0.13, 6)); D.put('bh_ridge')
b = D.new('bh_ladder', 'Bamboo steps', '#c9a45e', BAMBOO, 'cut', '앞 계단: 다섯 단(한 단 0.18).'); [b.box(-0.55, 0.55, -2.22 - 0.26 * i, -1.98 - 0.26 * i, 0.68 - 0.18 * i, 0.73 - 0.18 * i) for i in range(4)]; [b.prism([[-2.0, 0.86], [-2.0, 0.70], [-3.18, -0.12], [-3.22, 0.02]][::-1], 'yz', x - 0.03, 0.06) for x in (-0.55, 0.55)]; D.put('bh_ladder')
tiny(D, 'bh_bulb', 0.05); [D.put('bh_bulb', q) for q in chain((-1.9, -2.0, 2.80), (1.9, -2.0, 2.80), 0.28, 10)]
b = D.new('bh_lamp', 'Capiz lantern', '#ffe6b8', '"Shell" (density: 2700 kg/m3)', 'glue', '조개껍데기 별등.'); st = [[(0.30 if i % 2 == 0 else 0.13) * math.sin(math.pi * i / 5), (0.30 if i % 2 == 0 else 0.13) * math.cos(math.pi * i / 5)] for i in range(10)]; b.prism(st[::-1], 'xz', -0.05, 0.10); c = D.new('bh_lamp_r', 'Lantern ring', '#e2548a', '"Shell" (density: 2700 kg/m3)', 'glue'); c.prism(ngon(0.36, 12), 'xz', -0.02, 0.04, holes=poly(ngon(0.31, 12))); [D.put(k, (0, -2.05, 2.28)) for k in ('bh_lamp', 'bh_lamp_r')]
b = D.new('bh_pot', 'Tropical plant', '#4f8f4a', FLOWER, '"growing"', '기둥 옆 화초.'); [b.prism([[0, 0], [0.10, 0.30], [0.07, 0.62], [0, 0.80], [-0.07, 0.62], [-0.10, 0.30]], 'xz', 0, 0.02) for _ in (0,)]
for x in (-1.75, 1.75):
    for k in range(6): a = k * 1.05; d = norm((math.cos(a) * 0.65, math.sin(a) * 0.65, 1)); D.put('bh_pot', (x + 0.05 * math.cos(a), -2.6 + 0.05 * math.sin(a), 0), d, (-math.sin(a), math.cos(a), 0))
D.save()
