"""따뜻한 나라의 바닷가(야자수 둘, 파라솔과 의자, 초가지붕 가게, 분홍 꽃 덤불)를 3D Builds 파일로 쓴다. 사용법: python3 generate.py <폴더>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'japan-city'))
from c1kit import *
D = Design(sys.argv[1], '따뜻한 바닷가', '왼쪽부터 코코야자, 부채야자, 파라솔과 의자 둘, 초가지붕 바닷가 가게, 분홍 꽃 덤불')
rng = random.Random(11); BARK = '"Palm wood" (density: 600 kg/m3)'

def trunk(tag, sizes, h, sides=6):
    for i, r in enumerate(sizes): p = D.part(f'{tag}{i}', 'Trunk ring', '#8d7a63', BARK, '"growing"').note('야자 줄기 마디: 위가 조금 벌어져 고리처럼 보인다.'); p.lathe([(r * 0.90, -0.02), (r * 1.07, h)], sides)
def frond(name, L, rise, droop, wide, segs, hang=0.35, title='Palm frond'):
    """깃 모양 잎: 휜 잎줄기 양쪽에 뾰족한 작은 잎이 줄지어 난다. 원점에서 +X로 뻗는다."""
    p = D.part(name, title, '#4f7f3e', LEAF, '"growing"').note('깃 모양 잎. 작은 잎마다 세모난 얇은 판이다.')
    sp = lambda t: [L * (t - 0.12 * t * t), 0, rise * t - droop * t ** 2.1]
    for i in range(segs):
        a, b = sp(i / segs), sp((i + 1) / segs); m = (i + 0.7) / segs; w = wide * (0.42 + 1.0 * math.sin(math.pi * min(1, 0.18 + m * 0.80)) ** 0.8)
        for s in (-1, 1): c = [b[0] + w * 0.62, s * w, b[2] - w * hang]; plate(p, [a, b, c] if s > 0 else [b, a, c])
    return p

# ───────── 코코야자 (높이 7) ─────────
D.group('coco', (0, 0, 0))
trunk('coco_t', (0.24, 0.185, 0.155, 0.135), 0.60)
S = lambda t: [1.05 * t ** 1.7, 0.10 * math.sin(3 * t), -0.35 + 6.35 * t]
N = 11
for i in range(N):
    a, b = S(i / N), S((i + 1) / N); z, x = aim(sub(b, a)); D.put(f'coco_t{0 if i < 1 else 1 if i < 4 else 2 if i < 8 else 3}', a, z, x)
T = S(1)
frond('coco_a', 2.75, 1.05, 1.75, 0.62, 8); frond('coco_b', 2.55, 0.35, 1.95, 0.60, 8, 0.45); frond('coco_c', 2.1, 1.15, 1.15, 0.46, 6)
for i in range(6): z, x = pose(60 * i + 8 + rng.uniform(-9, 9), rng.uniform(-8, 6), rng.uniform(-12, 12)); D.put('coco_a', [T[0], T[1], T[2] + 0.05], z, x)
for i in range(6): z, x = pose(60 * i + 38 + rng.uniform(-9, 9), rng.uniform(0, 16), rng.uniform(-12, 12)); D.put('coco_b', [T[0], T[1], T[2] - 0.02], z, x)
for i in range(2): z, x = pose(150 * i + 28, -6, 14); D.put('coco_c', [T[0], T[1], T[2] + 0.08], z, x)
p = D.part('coconut', 'Coconut', '#8a9a48', FOOD, '"growing"').note('코코넛.'); p.lathe([(0.03, -0.15), (0.115, -0.03), (0.03, 0.10)], 5)
for i in range(4): a = 1.57 * i + 0.4; D.put('coconut', [T[0] + 0.19 * math.cos(a), T[1] + 0.19 * math.sin(a), T[2] - 0.10])

# ───────── 부채야자 (높이 5) ─────────
D.group('fan', (9, 0, 0))
trunk('fan_t', (0.27, 0.21, 0.19), 0.52, 6)
for i in range(8): D.turn(f'fan_t{0 if i < 1 else 1 if i < 4 else 2}', (0.02 * math.sin(i), 0.015 * math.cos(2 * i), -0.35 + 0.51 * i), 26 * i)
p = D.part('fan_leaf', 'Fan leaf', '#5f8a4c', LEAF, '"growing"').note('부채 모양 잎: 잎자루 끝에서 뾰족한 갈래가 퍼진다.')
for i in range(5):
    a0, a1 = -80 + 160 * i / 5, -80 + 160 * (i + 1) / 5; m = (a0 + a1) / 2; q = lambda a, r, z: [0.72 + r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z]
    fold = 0.05 if i % 2 else -0.05; r = 0.98 - 0.0016 * abs(m) * 2
    plate(p, [q(a0, 0.52, 0.03 - fold), q(m, 0.02, 0.0), q(m, r, -0.12)]); plate(p, [q(m, 0.02, 0.0), q(a1, 0.52, 0.03 + fold), q(m, r, -0.12)])
s = D.part('fan_stem', 'Leaf stalk', '#8aa15a', LEAF, '"growing"').note('잎자루.'); s.beam([0, 0, 0], [0.74, 0, 0.0], [[-0.02, -0.012], [0.02, -0.012], [0, 0.022]])
top_ = [0, 0, 3.86]
for k, (cnt, pit, off) in enumerate(((5, 38, 0), (6, 8, 30), (5, -26, 10), (2, -58, 40))):
    for i in range(cnt):
        z, x = pose(360 * i / cnt + off + rng.uniform(-8, 8), pit + rng.uniform(-7, 7), rng.uniform(-10, 10))
        for q_ in ('fan_leaf', 'fan_stem'): D.put(q_, top_, z, x)
p = D.part('fan_skirt', 'Dry leaf skirt', '#a98f63', LEAF, '"growing"').note('마른 잎이 줄기를 감싼 치마.')
for i in range(7):
    a = 2 * math.pi * i / 7; b = a + 0.95; plate(p, [[0.20 * math.cos(b), 0.20 * math.sin(b), 3.82], [0.20 * math.cos(a), 0.20 * math.sin(a), 3.82], [0.40 * math.cos(a + 0.45), 0.40 * math.sin(a + 0.45), 3.02 + 0.10 * (i % 3)]])
D.put('fan_skirt')

# ───────── 파라솔과 의자 둘 ─────────
D.group('shade', (17, 0, 0))
p = D.part('sun_pole', 'Parasol pole', '#c69f70').note('파라솔 나무 기둥.'); p.lathe([(0.032, -0.4), (0.026, 2.60)], 5); p.lathe([(0.045, 2.57), (0.008, 2.74)], 5); D.put('sun_pole')
R0, Z0, Z1 = 1.42, 2.02, 2.56
for name, st, col in (('sun_a', 0, '#e4785a'), ('sun_b', 1, '#f6eedd')):
    p = D.part(name, 'Canopy gores', col, CLOTH, 'cut then sew').note('파라솔 천: 한 폭씩 색이 번갈아 나오고 끝에 짧은 자락이 있다.')
    for i in range(st, 10, 2):
        a, b = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10; q = lambda t, r, z: [r * math.cos(t), r * math.sin(t), z]; m = (a + b) / 2
        A, B, C, E_ = q(a, R0, Z0), q(b, R0, Z0), q(b, 0.62, Z0 + 0.38), q(a, 0.62, Z0 + 0.38)
        plate(p, [A, B, C, E_], 0.008); plate(p, [E_, C, [0.03 * math.cos(m), 0.03 * math.sin(m), Z1]], 0.008)
        plate(p, [q(a, R0, Z0 - 0.15), q((2 * a + b) / 3, R0 * 0.985, Z0 - 0.19), q((a + 2 * b) / 3, R0 * 0.985, Z0 - 0.19), q(b, R0, Z0 - 0.15), B, A], 0.008) if False else plate(p, [q(a, R0 - 0.004, Z0 - 0.16), q(b, R0 - 0.004, Z0 - 0.16), B, A], 0.008)
    D.put(name)
p = D.part('ribs', 'Parasol ribs', '#c69f70').note('우산살.')
for i in range(5): a = 2 * math.pi * i / 5; p.beam([0.03 * math.cos(a), 0.03 * math.sin(a), 2.12], [0.72 * math.cos(a), 0.72 * math.sin(a), 2.31], [[-0.01, -0.01], [0.01, -0.01], [0, 0.012]])
D.put('ribs')
p = D.part('chair_wood', 'Beach chair frame', '#b98a5c').note('바닷가 의자 뼈대: 다리, 팔걸이.')
for s in (-1, 1):
    x = 0.31 * s; sq = [[-0.025, -0.02], [0.025, -0.02], [0.025, 0.02], [-0.025, 0.02]]
    p.box(x - 0.022, x + 0.022, -0.33, -0.27, -0.05, 0.60); p.beam([x, 0.42, -0.05], [x, 0.22, 0.60], [[-0.022, -0.028], [0.022, -0.028], [0.022, 0.028], [-0.022, 0.028]], up=(0, 1, 0))
    p.box(x - 0.045, x + 0.045, -0.40, 0.30, 0.60, 0.63)
p = D.part('chair_slat', 'Beach chair slats', '#c69f70').note('앉는 널과 뒤로 젖힌 등받이 널.')
for i in range(4): y = -0.31 + 0.158 * i; z = 0.415 - 0.075 * (i / 3); p.prism([[y - 0.074, z + 0.006], [y + 0.074, z - 0.006], [y + 0.074, z - 0.026], [y - 0.074, z - 0.014]], 'yz', -0.30, 0.60)
for i in range(4): x = -0.216 + 0.144 * i; h = 0.62 + 0.05 * (1.5 - abs(i - 1.5)); p.prism([[x - 0.050, 0], [x + 0.050, 0], [x + 0.050, h - 0.03], [x, h], [x - 0.050, h - 0.03]], 'xz', 0, 0.02) if False else p.beam([x, 0.235, 0.33], [x, 0.235 + 0.42 * h, 0.33 + 0.90 * h], [[-0.066, -0.01], [0.066, -0.01], [0.066, 0.01], [-0.066, 0.01]], up=(0, 1, 0))
p = D.part('chair_towel', 'Folded towel', '#7fc0bd', CLOTH, 'sew').note('등받이에 걸친 수건.'); p.beam([0, 0.375, 0.74], [0, 0.52, 1.045], [[-0.20, -0.028], [0.20, -0.028], [0.20, -0.012], [-0.20, -0.012]], up=(0, 1, 0))
for x in (-0.62, 0.62):
    for q in ('chair_wood', 'chair_slat', 'chair_towel'): D.put(q, (x, 0.10, 0))
p = D.part('side_table', 'Small table', '#c69f70').note('가운데 작은 나무 탁자.'); p.lathe([(0.17, 0.42), (0.17, 0.45)], 7); p.lathe([(0.04, -0.1), (0.035, 0.43)], 4); D.put('side_table', (0, -0.18, 0))
p = D.part('coco_cup', 'Coconut drink', '#7c9a45', FOOD, 'cut').note('코코넛 음료.'); p.lathe([(0.03, 0), (0.07, 0.06), (0.045, 0.115)], 5); D.put('coco_cup', (-0.06, -0.20, 0.45)); D.put('coco_cup', (0.08, -0.14, 0.45))
p = D.part('straw', 'Straw', '#e4785a', PAPER, 'papercraft').note('빨대.'); p.beam([0, 0, 0.1], [0.035, 0, 0.20], ngon(0.006, 3), up=(0, 1, 0)); D.put('straw', (-0.06, -0.20, 0.45)); D.put('straw', (0.08, -0.14, 0.45))

# ───────── 초가지붕 바닷가 가게 ─────────
D.group('bar', (25, 0, 0))
p = D.part('bar_deck', 'Deck', '#a5825c').note('바닥 널. 땅 아래로 기초가 내려간다.')
for i in range(6): p.box(-2.1, 2.1, -1.6 + 0.547 * i, -1.6 + 0.547 * i + 0.53, -0.35, 0.12)
D.put('bar_deck')
p = D.part('bar_post', 'Bamboo posts', '#c5a463', BAMBOO, 'cut').note('대나무 기둥: 마디가 있다.'); p.lathe([(0.062, 0.1), (0.070, 0.85)], 6); p.lathe([(0.060, 0.84), (0.068, 1.70)], 6); p.lathe([(0.058, 1.69), (0.064, 2.62)], 6)
for x in (-1.75, 1.75):
    for y in (-1.15, 1.35): D.put('bar_post', (x, y, 0))
p = D.part('bar_beam', 'Bamboo beams', '#b8955a', BAMBOO, 'cut').note('지붕을 받치는 대나무 가로대.')
for y in (-1.15, 1.35): p.prism(ngon(0.05, 5, 0, y, 2.50), 'yz', -2.05, 4.1)
for x in (-1.75, 1.75): p.prism(ngon(0.05, 5, 0, x, 2.60), 'xz', -1.65, 3.1)
D.put('bar_beam')
def tier(name, x0, y0, z0, x1, y1, z1, title='Thatch layer'):
    p = D.part(name, title, '#b79a62', THATCH, '"thatching"').note('짚을 겹겹이 얹은 지붕 한 단.')
    p.raw(f'  sketch low on xy({n(z0)}) {{ outline = rect({n(2 * x0)}, {n(2 * y0)}) }}\n  sketch high on xy({n(z1)}) {{ outline = rect({n(2 * x1)}, {n(2 * y1)}) }}\n  layer = loft([low, high])'); D.put(name, (0, 0.1, 0))
    f = D.part(name + '_edge', 'Thatch fringe', '#c9ad74', THATCH, '"thatching"').note('짚단 끝이 들쭉날쭉한 자락.')
    for (ax, ay), (bx, by) in (((-x0, -y0), (x0, -y0)), ((x0, -y0), (x0, y0)), ((x0, y0), (-x0, y0)), ((-x0, y0), (-x0, -y0))):
        L = math.hypot(bx - ax, by - ay); k = round(L / 0.30); ox, oy = (by - ay) / L, -(bx - ax) / L; ds = [rng.uniform(0.10, 0.24) for _ in range(k + 1)]
        for i in range(k):
            t0, t1 = i / k - 0.003, (i + 1) / k + 0.003; e = 0.10 / k; q = lambda t, o, z: [lerp(ax, bx, t) + ox * o, lerp(ay, by, t) + oy * o, z]; d0, d1 = ds[i], ds[i] * rng.uniform(0.6, 1.3)
            o0, o1 = 0.02 + 0.03 * (i % 2), 0.02 + 0.03 * (i % 2); plate(f, [q(t0, o0, z0 + 0.05), q(t1, o1, z0 + 0.05), q(t1 - e, o1, z0 - d1), q(t0 + e, o0, z0 - d0)])
    D.put(name + '_edge', (0, 0.1, 0))
tier('thatch_a', 2.55, 2.10, 2.42, 1.55, 1.10, 3.06); tier('thatch_b', 1.82, 1.37, 2.98, 0.88, 0.43, 3.60); tier('thatch_c', 1.12, 0.67, 3.50, 0.50, 0.05, 3.95)
p = D.part('thatch_ridge', 'Ridge bundle', '#a88a52', THATCH, '"thatching"').note('용마루의 짚단.'); p.prism(ngon(0.10, 6, 0, 0.1, 3.97), 'yz', -0.62, 1.24); D.put('thatch_ridge')
p = D.part('bar_front', 'Bamboo counter front', '#cba866', BAMBOO, 'cut').note('대나무를 세워 만든 앞판.')
for i in range(14): x = -1.56 + 0.24 * i; p.prism([[x - 0.115, -1.08], [x - 0.06, -1.14], [x + 0.06, -1.14], [x + 0.115, -1.08]], 'xy', 0.12, 0.88)
D.put('bar_front')
p = D.part('bar_top', 'Counter top', '#9a6a40').note('두툼한 나무 상판.'); p.box(-1.95, 1.95, -1.42, -0.72, 1.00, 1.08, soft=0.02); p.box(-1.7, 1.7, 0.95, 1.30, 0.90, 0.95); p.box(-1.7, 1.7, 1.05, 1.30, 1.42, 1.46); D.put('bar_top')
p = D.part('bar_back', 'Woven back wall', '#c8ab72', BAMBOO, '"weaving"').note('뒤를 막은 엮은 벽.'); p.box(-1.72, 1.72, 1.32, 1.37, 0.12, 2.48); D.put('bar_back')
p = D.part('bar_sign', 'Blank board', '#8a5d3a').note('글자 없는 나무 간판.'); p.box(-0.85, 0.85, -0.02, 0.02, -0.20, 0.20, chamfer=0.01, edges='front'); D.put('bar_sign', (0, -1.24, 2.18))
p = D.part('bar_rope', 'Sign ropes', '#d9c08a', CLOTH, 'cut').note('간판을 매단 줄.')
for x in (-0.6, 0.6): p.box(x - 0.01, x + 0.01, -1.25, -1.23, 2.36, 2.52)
D.put('bar_rope')
p = D.part('stool', 'Stool', '#a5774c').note('높은 의자: 둥근 앉는 판과 다리 셋.'); p.lathe([(0.15, 0.66), (0.185, 0.72)], 8)
for i in range(3): a = 2 * math.pi * i / 3 + 0.5; p.beam([0.20 * math.cos(a), 0.20 * math.sin(a), -0.1], [0.10 * math.cos(a), 0.10 * math.sin(a), 0.67], ngon(0.024, 3), up=(math.cos(a), math.sin(a), 0))
for x in (-1.1, 0, 1.1): D.put('stool', (x, -1.92, 0))
for i, (c, r, h) in enumerate((('#4f9a8a', 0.045, 0.30), ('#d98a3a', 0.05, 0.24), ('#c8534a', 0.042, 0.32))):
    p = D.part(f'bottle{i}', 'Juice bottle', c, GLASS, 'mold').note('과일 주스 병.'); p.lathe([(r, 0), (r, h * 0.58), (r * 0.40, h * 0.74), (r * 0.40, h)], 5)
for i in range(10): D.put(f'bottle{(i * 2) % 3}', (-1.45 + 0.32 * i, 1.17, 1.46 if i % 4 != 1 else 0.95))
for i in range(5): D.put(f'bottle{(i + 1) % 3}', (-1.3 + 0.48 * i, 1.10, 0.95))
p = D.part('pineapple', 'Pineapple', '#c98f35', FOOD, '"growing"').note('파인애플.'); p.lathe([(0.05, 0), (0.085, 0.06), (0.08, 0.16), (0.04, 0.21)], 7)
q = D.part('pine_leaf', 'Pineapple crown', '#4f7f3e', LEAF, '"growing"').note('파인애플 잎.')
for i in range(5): a = 2 * math.pi * i / 5; b = a + 1.1; plate(q, [[0.035 * math.cos(a), 0.035 * math.sin(a), 0.2], [0.035 * math.cos(b), 0.035 * math.sin(b), 0.2], [0.09 * math.cos((a + b) / 2), 0.09 * math.sin((a + b) / 2), 0.36]])
for x, y in ((-1.62, -1.05), (-1.40, -0.92), (1.55, -0.98)): D.put('pineapple', (x, y, 1.08)); D.put('pine_leaf', (x, y, 1.08))
for x in (-0.75, 0.35): D.put('coco_cup', (x, -1.22, 1.08)); D.put('straw', (x, -1.22, 1.08))
p = D.part('bar_bulb', 'Bulb', '#ffd890', GLASS, 'mold').note('처마에 매단 전구.'); p.lathe([(0.012, -0.12), (0.048, -0.06), (0.012, 0.0)], 4)
for i in range(9): D.put('bar_bulb', (-2.3 + 0.575 * i, -1.95, 2.30 - 0.05 * (i % 2)))
for i in range(3):
    for s in (-1, 1): D.put('bar_bulb', (s * 2.5, -1.35 + 1.0 * i, 2.28))

# ───────── 분홍 꽃 덤불 ─────────
D.group('bush', (33, 0, 0))
BL = ((0, 0, 0.44, 0.50), (-0.46, 0.05, 0.30, 0.34), (0.45, -0.05, 0.33, 0.37))
for i, (x, y, z, r) in enumerate(BL): q = D.part(f'bush_core{i}', 'Bush', '#3f6b3a', LEAF, '"growing"').note('잎이 빽빽한 덤불 속.'); q.lathe([(r * 0.70, -r * 0.95), (r * 0.98, 0), (r * 0.68, r * 0.66), (r * 0.10, r * 0.96)], 6, at=(x, y, z), start=0.5 * i); D.put(f'bush_core{i}')
for name, c in (('bract_a', '#d94a8c'), ('bract_b', '#f07fb0')):
    p = D.part(name, 'Paper flower', c, LEAF, '"growing"').note('종이 같은 꽃잎 석 장이 모인 꽃.')
    for i in range(3): a = 2 * math.pi * i / 3; q = lambda t, r, z: [r * math.cos(t), r * math.sin(t), z]; plate(p, [q(a, 0.012, 0), q(a + 0.70, 0.115, 0.055), q(a - 0.70, 0.115, 0.055)] if False else [q(a - 0.80, 0.115, 0.05), q(a + 0.80, 0.115, 0.05), q(a, 0.012, 0)])
p = D.part('bush_leaf', 'Leaves', '#5c8f4a', LEAF, '"growing"').note('바깥으로 삐져나온 잎.'); plate(p, [[-0.055, 0, 0], [0.055, 0, 0], [0, 0.03, 0.18]])
def onbush(i, k, low):
    """해바라기 씨처럼 고르게 흩어 놓는다."""
    out = []
    for (x, y, z, r), w in zip(BL, (0.46, 0.25, 0.29)):
        m = round(k * w * 1.5)
        for j in range(m):
            e = math.asin(lerp(low, 1, (j + 0.5) / m)); a = 2.39996 * j + x * 3 + i; d = [math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]; q = add([x, y, z], mul(d, r * 0.99))
            if all(math.dist(q, c[:3]) > c[3] * 0.97 for c in BL if c[0] != x): out.append((q, d))
    return out
for i, (q, d) in enumerate(onbush(0, 108, -0.35)): z, x = aim(add(d, [rng.uniform(-0.35, 0.35) for _ in range(3)]), (rng.uniform(-1, 1), rng.uniform(-1, 1), 0.3)); D.put('bract_a' if i % 5 < 3 else 'bract_b', add(q, mul(d, rng.uniform(0, 0.03))), z, x)
for i, (q, d) in enumerate(onbush(1.3, 34, -0.5)): z, x = aim(add(d, [rng.uniform(-0.5, 0.5) for _ in range(3)]), (rng.uniform(-1, 1), rng.uniform(-1, 1), 0.3)); D.put('bush_leaf', mul(q, 0.98), z, x)
D.save()
