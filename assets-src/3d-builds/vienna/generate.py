"""빈: 오페라 극장 앞면, 무도회장 안, 커피 탁자, 붉은 노면 전차."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'venice'))
from nationkit import *
D = Place(sys.argv[1], '빈의 새해', '무도회장 안, 오페라 극장 앞면, 커피 탁자, 노면 전차')
CREAM = '#f1e8d6'; GILT = '#d3a648'
def gild(name, title, note=None): return D.new(name, title, GILT, BRASS, '"gilding"', note)

# ═════════ 무도회장 안: x ±12, y ±8 (앞 -Y 벽에 입구), 높이 9 ═════════
D.group('ball-hall')
b = D.new('bh_shell', 'Hall walls and ceiling', CREAM, PLASTER, '"plastering"', '방의 안쪽 면: 걸레받이, 허리 띠, 처마 돌림띠, 둥글게 넘어가는 천장. 바깥 면은 Blender에서 지운다.')
b.box(-12.5, 12.5, -8.5, 8.5, -0.3, 9.4)
prof = [(0.07, 0), (0.07, 0.24), (0.03, 0.30), (0.03, 0.92), (0.11, 0.97), (0.11, 1.05), (0.0, 1.10), (0.0, 7.95), (0.14, 8.02), (0.18, 8.16), (0.42, 8.24), (0.46, 8.36), (0.62, 8.62), (0.98, 8.86), (1.50, 9.0)]
names = []
for o, z in prof:
    s = b.id('ring'); names.append(s); b.raw(f'  sketch {s} on xy({n(z)}) {{ outline = rect({n(24 - 2 * o)}, {n(16 - 2 * o)}) }}')
for p, q in zip(names, names[1:]): b.raw(f'  {b.id("hollow")} = cut(loft: [{p}, {q}])')
b.raw(f'  sketch door_plan on xz({n(9)}) {{ outline = {poly(arch(2.7, 3.7, "round", 10))} }}\n  doorway = cut(door_plan, depth: {n(1.4)})')
D.put('bh_shell')
def inner(side, u, z):
    return {'back': ((u, 8, z), 0), 'front': ((-u, -8, z), 180), 'left': ((-12, u, z), 90), 'right': ((12, -u, z), -90)}[side]
# 바닥: 두 가지 결의 마루 조각, 짙은 테, 가운데 별 무늬
for tag, k in (('bh_floor_a', 0), ('bh_floor_b', 1)):
    b = D.new(tag, 'Parquet panels', '#b07a48', WOOD, 'saw', '2 m 마루판을 바둑판처럼 번갈아 깐다.')
    for i in range(11):
        for j in range(7):
            if (i + j) % 2 == k: b.box(-11 + 2 * i, -11 + 2 * i + 1.996, -7 + 2 * j, -7 + 2 * j + 1.996, -0.05, 0)
    D.put(tag)
b = D.new('bh_border', 'Dark floor border', '#6b4027', WOOD, 'saw', '벽을 따라 도는 짙은 나무 테와 가운데 별 무늬.')
b.prism(f'rect({n(23.9)}, {n(15.9)})', 'xy', -0.05, 0.053, holes=f'rect({n(21.96)}, {n(13.96)})')
b.prism(ngon(3.25, 24), 'xy', -0.02, 0.026, holes=poly(ngon(3.02, 24))); b.prism(ngon(0.62, 16), 'xy', -0.02, 0.027)
star = [[(2.95 if i % 2 == 0 else 1.05) * math.cos(math.pi * i / 8), (2.95 if i % 2 == 0 else 1.05) * math.sin(math.pi * i / 8)] for i in range(16)]
b.prism(star, 'xy', -0.02, 0.0265); D.put('bh_border')
b = D.new('bh_inlay', 'Light star inlay', '#d9ac72', WOOD, 'saw', '별 가운데를 밝은 나무로 나눈 조각.')
for i in range(8):
    a0, a1 = math.pi * i / 4, math.pi * (i + 0.5) / 4; b.prism([[0.66 * math.cos(a0 + 0.04), 0.66 * math.sin(a0 + 0.04)], [2.80 * math.cos(a0 + 0.008), 2.80 * math.sin(a0 + 0.008)], [1.03 * math.cos(a1 - 0.02), 1.03 * math.sin(a1 - 0.02)]], 'xy', -0.02, 0.031)
D.put('bh_inlay')
b = D.new('bh_carpet', 'Red runner', '#8c2230', CLOTH, '"weaving"', '입구에서 들어오는 붉은 양탄자.'); b.box(-1.15, 1.15, -8.4, -5.3, 0, 0.018); D.put('bh_carpet')
b = gild('bh_carpet_edge', 'Runner edge'); b.box(-1.06, -1.0, -8.4, -5.36, 0.012, 0.022); b.box(1.0, 1.06, -8.4, -5.36, 0.012, 0.022); b.box(-1.0, 1.0, -5.42, -5.36, 0.012, 0.022); D.put('bh_carpet_edge')
# 발코니: 세 벽을 두르고 칸마다 앞이 볼록하다
cols = [(-10, -4.5), (-10, -1.0), (-10, 2.5), (-10, 6), (-6, 6), (-2, 6), (2, 6), (6, 6), (10, 6), (10, 2.5), (10, -1.0), (10, -4.5)]
knots = [(-10, -8.02)] + cols + [(10, -8.02)]; edge = []
for (ax, ay), (bx, by) in zip(knots, knots[1:]):
    L = math.hypot(bx - ax, by - ay); nx, ny = (by - ay) / L, -(bx - ax) / L
    for t in (0, 0.18, 0.5, 0.82): k = 0.34 * (4 * t * (1 - t)) ** 0.6 if t else 0; edge.append((ax + (bx - ax) * t + nx * k, ay + (by - ay) * t + ny * k))
edge.append(knots[-1])
b = D.new('bh_gallery', 'Gallery floor', CREAM, PLASTER, 'cast', '발코니 바닥: 세 벽을 두르고 칸마다 앞이 볼록하다. 높이 4.6 m.')
b.prism([[x, y] for x, y in edge] + [[12.1, -8.1], [12.1, 8.1], [-12.1, 8.1], [-12.1, -8.1]], 'xy', 4.36, 0.24); D.put('bh_gallery')
b = D.new('bh_parapet', 'Gallery front', CREAM, PLASTER, 'cast', '발코니 앞판: 금 띠 두 줄이 있는 배가 살짝 나온 난간.')
b.sweep([[x, y, 0] for x, y in edge], [[0.02, 4.28], [-0.12, 4.30], [-0.14, 4.44], [-0.13, 4.80], [-0.05, 5.22], [-0.10, 5.36], [0.10, 5.36], [0.10, 4.55]]); D.put('bh_parapet')
b = D.new('bh_velvet', 'Velvet rail', '#8f2030', CLOTH, 'sew', '손을 얹는 붉은 벨벳 난간.'); b.sweep([[x, y, 0] for x, y in edge], [[-0.12, 5.35], [-0.07, 5.43], [0.09, 5.43], [0.12, 5.35]]); D.put('bh_velvet')
b = gild('bh_swag', 'Gilded swag', '발코니 앞판 가운데의 금빛 꽃줄과 둥근 장식.')
b.prism(ngon(0.15, 8), 'xz', 0, 0.035)
for s in (-1, 1):
    for i in range(4): t0, t1 = i / 4, (i + 1) / 4; f = lambda t, k: [s * (0.17 + 0.95 * t), 0.13 - 0.26 * math.sin(math.pi * t) + k * (0.02 + 0.03 * math.sin(math.pi * t))]; q = [f(t0, -1), f(t1, -1), f(t1, 1), f(t0, 1)]; b.prism(q if s > 0 else q[::-1], 'xz', 0, 0.022)
bays = []
for (ax, ay), (bx, by) in zip(knots, knots[1:]):
    L = math.hypot(bx - ax, by - ay); nx, ny = (by - ay) / L, -(bx - ax) / L; ang = math.degrees(math.atan2(by - ay, bx - ax)); mx, my = (ax + bx) / 2, (ay + by) / 2; bays.append((mx, my, nx, ny, ang)); D.turn('bh_swag', (mx + nx * 0.443, my + ny * 0.443, 4.92), ang)
b = D.new('bh_column', 'Marble column', '#efe7da', STONE, 'turn', '발코니를 받치는 대리석 기둥.'); b.lathe([(0.17, 0.44), (0.175, 1.6), (0.145, 3.86)], 10)
b = D.new('bh_plinth', 'Column plinth', '#c9a98a', STONE, 'carve', '분홍빛 대리석 받침.'); b.box(-0.25, 0.25, -0.25, 0.25, 0, 0.34, chamfer=0.03)
b = gild('bh_capital', 'Gilded capital', '금빛 기둥머리와 발.'); b.lathe([(0.15, 3.86), (0.27, 4.20)], 6); b.box(-0.27, 0.27, -0.27, 0.27, 4.19, 4.40); b.lathe([(0.24, 0.33), (0.18, 0.45)], 6)
for x, y in cols:
    at = (x + (-0.12 if x == -10 else 0.12 if x == 10 else 0), y + (0.12 if y == 6 else 0), 0); D.put('bh_column', at); D.put('bh_plinth', at); D.put('bh_capital', at)
# 벽기둥, 거울, 촛대등
b = D.new('bh_pil', 'Wall pilaster', '#f6efe1', PLASTER, 'cast', '벽에 붙은 납작한 기둥(아래층).'); b.box(-0.24, 0.24, -0.09, 0, 1.08, 4.05); b.box(-0.29, 0.29, -0.13, 0, 0, 1.08)
b = gild('bh_pilcap', 'Pilaster capital'); b.prism([[-0.25, 0], [0.25, 0], [0.33, 0.26], [-0.33, 0.26]], 'xz', 0, 0.13)
b = D.new('bh_pil_up', 'Upper pilaster', '#f6efe1', PLASTER, 'cast', '위층 벽기둥.'); b.box(-0.22, 0.22, -0.08, 0, 4.60, 7.70)
b = gild('bh_mirror', 'Mirror frame', '둥근 머리의 금테 거울과 가는 살.'); outer, inn = arch(1.86, 3.02, 'round', 6, 0, -0.09), arch(1.68, 2.84, 'round', 6); b.prism(outer, 'xz', 0, 0.06, holes=poly(inn))
b.box(-0.012, 0.012, -0.03, 0, 0, 2.83); b.box(-0.85, 0.85, -0.03, 0, 1.35 - 0.012, 1.35 + 0.012); 
b = D.new('bh_mirror_g', 'Mirror glass', '#dfe6ea', GLASS, 'cast', '거울 면.'); b.prism(inn, 'xz', 0, 0.018)
b = gild('bh_sconce', 'Sconce', '벽 촛대: 판과 두 팔.'); b.prism([[-0.05, 0], [0, -0.16], [0.05, 0], [0, 0.16]], 'xz', 0, 0.03); b.prism([[-0.20, 0.065], [-0.12, -0.01], [0.12, -0.01], [0.20, 0.065], [0.10, 0.03], [-0.10, 0.03]], 'xz', 0.15, 0.04); b.box(-0.015, 0.015, -0.17, 0, -0.01, 0.02)
b = D.new('bh_candle', 'Candles', '#fff6e2', '"Wax" (density: 900 kg/m3)', 'cast')
for s in (-1, 1): b.lathe([(0.018, 0.06), (0.018, 0.17)], 4, at=(s * 0.15, -0.17, 0))
b = D.new('bh_flame', 'Candle flames', '#ffd890', GLASS, 'mold')
for s in (-1, 1): b.lathe([(0.026, 0.17), (0.008, 0.26)], 4, at=(s * 0.15, -0.17, 0))
def pil(side, u, up=True):
    at, deg = inner(side, u, 0); D.turn('bh_pil', at, deg); D.turn('bh_pilcap', (at[0], at[1], 4.05 if side != 'front' else 4.05), deg)
    at2 = (at[0], at[1], 2.35); a = math.radians(deg); off = (math.sin(a) * 0.09, -math.cos(a) * 0.09); q = (at2[0] + off[0], at2[1] + off[1], at2[2])
    for k in ('bh_sconce', 'bh_candle', 'bh_flame'): D.turn(k, q, deg)
    if up: D.turn('bh_pil_up', at, deg); D.turn('bh_pilcap', (at[0], at[1], 7.68), deg)
for u in (-6, -2, 2, 6): pil('back', u)
for u in (-4.5, -1.0, 2.5): pil('left', u); pil('right', -u)
for u in (-7.3, -2.6, 2.6, 7.3): pil('front', u)
def mirror(side, u): at, deg = inner(side, u, 1.18); D.turn('bh_mirror', at, deg); D.turn('bh_mirror_g', at, deg)
for u in (-8.3, -4, 0, 4, 8.3): mirror('back', u)
for u in (-6.35, -2.75, 0.75, 4.35): mirror('left', u); mirror('right', -u)
for u in (-9.2, -5.1, 5.1, 9.2): mirror('front', u)
# 위층: 붉은 커튼이 걸린 상자석 문, 앞벽에는 푸른 저녁빛 창
b = gild('bh_box', 'Box doorway frame', '발코니 안쪽의 둥근 문틀.'); b.prism(arch(1.72, 2.62, 'round', 6), 'xz', 0, 0.07, holes=poly(arch(1.54, 2.75, 'round', 6, 0, -0.22)))
b = D.new('bh_box_g', 'Lit passage', '#ffcf8a', GLASS, 'cast', '문 안쪽의 따뜻한 빛.'); b.prism(arch(1.54, 2.53, 'round', 6), 'xz', 0, 0.018)
def drape(name, w, h, side, folds=3):
    """옆으로 묶은 주름 커튼: 깊이가 다른 세 폭을 겹쳐 주름으로 보이게 한다. 앞면만 쓴다."""
    p = D.new(name, 'Velvet drape', '#8f2030', CLOTH, 'sew', '붉은 벨벳 커튼: 허리에서 묶여 옆으로 젖혀졌다.')
    rows = [(0.0, 0.40), (h * 0.38, 0.24), (h * 0.60, 0.50), (h * 0.80, 0.80), (h, 1.0)]; e = w / 2 + 0.08
    for k in range(folds):
        t0, t1 = k / folds, (k + 1) / folds
        ps = [[side * (e - w / 2 * c * t0), z] for z, c in rows] + [[side * (e - w / 2 * c * t1), z] for z, c in reversed(rows)]
        p.prism(ps if side < 0 else ps[::-1], 'xz', 0.0, (0.06, 0.12, 0.08)[k])
drape('bh_drape_l', 1.62, 2.28, -1, 3); drape('bh_drape_r', 1.62, 2.28, 1, 3)
b = D.new('bh_pelmet', 'Velvet pelmet', '#8f2030', CLOTH, 'sew', '커튼 위의 늘어진 천.')
sw = [[-0.92 + 1.84 * i / 12, 2.22 - (0.30 if i % 4 else 0)] for i in range(0, 13, 2)]; b.prism(sw + [[0.92, 2.62], [-0.92, 2.62]], 'xz', 0.06, 0.09)
def boxdoor(side, u): at, deg = inner(side, u, 4.6); [D.turn(k, at, deg) for k in ('bh_box', 'bh_box_g', 'bh_drape_l', 'bh_drape_r', 'bh_pelmet')]
for u in (-8.3, -4, 4, 8.3): boxdoor('back', u)
for u in (-6.35, -2.75, 0.75, 4.35): boxdoor('left', u); boxdoor('right', -u)
b = gild('bh_win', 'Tall window frame', '앞벽 위쪽의 높은 창.'); b.prism(arch(2.02, 3.02, 'round', 6, 0, -0.10), 'xz', 0, 0.08, holes=poly(arch(1.82, 2.83, 'round', 6)))
for x in (-0.3, 0.3): b.box(x - 0.02, x + 0.02, -0.035, 0, 0, 2.70)
for z in (0.95, 1.92): b.box(-0.92, 0.92, -0.034, 0, z - 0.02, z + 0.02)
b = D.new('bh_win_g', 'Evening window glass', '#5f7fb0', GLASS, 'cast', '창밖의 푸른 저녁빛.'); b.prism(arch(1.82, 2.83, 'round', 6), 'xz', 0, 0.018)
for u in (-9.2, -5.1, 0, 5.1, 9.2): at, deg = inner('front', u, 4.75); D.turn('bh_win', at, deg); D.turn('bh_win_g', at, deg)
# 입구 문틀과 열린 문짝
b = gild('bh_doorframe', 'Entrance frame', '입구의 금테와 위 장식.'); b.prism(arch(3.06, 3.90, 'round', 12), 'xz', 0, 0.12, holes=poly(arch(2.72, 3.93, 'round', 12, 0, -0.2))); b.prism([[-0.30, 3.80], [0.30, 3.80], [0.20, 4.32], [0, 4.44], [-0.20, 4.32]], 'xz', 0, 0.18); D.turn('bh_doorframe', (0, -8, 0), 180)
b = D.new('bh_leaf', 'Open door leaf', '#f6efe1', WOOD, 'saw', '활짝 열린 흰 문짝과 금 판.'); b.box(0, 1.25, -0.035, 0.035, 0.02, 2.62)
g = gild('bh_leaf_g', 'Door mouldings')
for z0, z1 in ((0.22, 1.02), (1.18, 2.46)):
    for y in (0.035, -0.047): g.prism(f'rect({n(0.95)}, {n(z1 - z0)}, center: {pt([0.625, (z0 + z1) / 2])})', 'xz', -y if y > 0 else -y - 0.012, 0.012, holes=f'rect({n(0.85)}, {n(z1 - z0 - 0.10)}, center: {pt([0.625, (z0 + z1) / 2])})')
for k in ('bh_leaf', 'bh_leaf_g'): D.turn(k, (-1.42, -7.86, 0), 118); D.turn(k, (1.42, -7.86, 0), 62)
# 천장: 하늘빛 그림판과 금테, 샹들리에 셋
b = D.new('bh_fresco', 'Sky panels', '#a9c2d3', PLASTER, '"painting"', '하늘빛 천장 그림판.'); g = gild('bh_ceil', 'Ceiling frames', '천장의 금테.')
for x in (-7, 0, 7):
    oc = [[x + a, c] for a, c in ((-2.2, -5.0), (2.2, -5.0), (3.05, -4.1), (3.05, 4.1), (2.2, 5.0), (-2.2, 5.0), (-3.05, 4.1), (-3.05, -4.1))]; big = [[x + (a - x) * 1.05, c * 1.035] for a, c in oc]
    b.prism(oc, 'xy', 8.985, 0.03); g.prism(big, 'xy', 8.955, 0.06, holes=poly(oc)); g.prism(ngon(1.55, 16, 0, x, 0), 'xy', 8.96, 0.04, holes=poly(ngon(1.40, 16, 0, x, 0)))
D.put('bh_fresco'); D.put('bh_ceil')
b = D.new('bh_rose', 'Ceiling rose', '#f3d9b8', PLASTER, 'cast', '샹들리에를 다는 꽃 무늬.'); b.prism([[(1.36 if i % 2 else 0.95) * math.cos(math.pi * i / 12), (1.36 if i % 2 else 0.95) * math.sin(math.pi * i / 12)] for i in range(24)], 'xy', -0.03, 0.04)
b = gild('ch_gold', 'Chandelier frame', '샹들리에 뼈대: 줄, 항아리 모양 기둥, 큰 테와 작은 테, 여덟 팔.')
b.lathe([(0.04, -0.22), (0.26, -0.02)], 8); b.box(-0.018, 0.018, -0.018, 0.018, -1.30, -0.1)
b.lathe([(0.12, -2.75), (0.05, -2.40), (0.14, -1.85), (0.05, -1.50), (0.17, -1.34), (0.02, -1.24)], 6)
r_ = gild('ch_ring', 'Chandelier rings', '큰 테와 작은 테.'); r_.prism(ngon(1.18, 16), 'xy', -2.36, 0.09, holes=poly(ngon(1.09, 16))); r_.prism(ngon(0.66, 10), 'xy', -1.76, 0.07, holes=poly(ngon(0.58, 10)))
for k in range(6):
    a = math.pi * k / 3 + math.pi / 16; c, s = math.cos(a), math.sin(a); b.sweep([[0.04 * c, 0.04 * s, -2.42], [0.55 * c, 0.55 * s, -2.64], [1.13 * c, 1.13 * s, -2.32]], [[-0.02, -0.018], [0.02, -0.018], [0, 0.022]])
b = D.new('ch_crystal', 'Crystal strands', '#fff1d6', GLASS, 'cut', '수정 줄: 위쪽 천막 모양과 아래쪽 그릇 모양. Blender에서 한 줄 걸러 지워 줄처럼 보이게 한다.')
b.lathe([(1.12, -2.29), (0.72, -2.06), (0.42, -1.72), (0.16, -1.36)], 24); b.lathe([(0.10, -3.18), (0.52, -3.02), (0.92, -2.72), (1.12, -2.37)], 24)
b = D.new('ch_drop', 'Crystal drop', '#fff6e4', GLASS, 'cut', '물방울 수정.'); b.lathe([(0.004, -0.26), (0.045, -0.06)], 3)
b = D.new('ch_candle', 'Chandelier candle', '#fff6e2', '"Wax" (density: 900 kg/m3)', 'cast'); b.lathe([(0.026, 0), (0.026, 0.17)], 4)
b = D.new('ch_flame', 'Chandelier flame', '#ffd890', GLASS, 'mold'); b.lathe([(0.040, 0.17), (0.010, 0.32)], 4)
for x in (-7, 0, 7):
    H = 8.97; D.put('bh_rose', (x, 0, H)); D.put('ch_gold', (x, 0, H)); D.put('ch_ring', (x, 0, H)); D.put('ch_crystal', (x, 0, H)); D.put('ch_drop', (x, 0, H - 3.15))
    for i in range(12): a = 2 * math.pi * (i + 0.5) / 12; D.put('ch_drop', (x + 1.135 * math.cos(a), 1.135 * math.sin(a), H - 2.36))
    for r, z, m in ((1.13, -2.28, 12), (0.62, -1.70, 6)):
        for i in range(m): a = 2 * math.pi * i / m; q = (x + r * math.cos(a), r * math.sin(a), H + z); D.put('ch_candle', q); D.put('ch_flame', q)
# 뒷벽 가운데 시계
b = gild('bh_clock', 'Wall clock', '뒷벽 가운데의 금빛 시계 테와 양옆 장식.'); b.prism(ngon(0.92, 20), 'xz', 0, 0.12, holes=poly(ngon(0.76, 20)))
b.prism([[-0.55, 0.80], [0.55, 0.80], [0.30, 1.22], [0, 1.40], [-0.30, 1.22]], 'xz', 0, 0.10); b.prism([[-0.70, -0.75], [0, -1.20], [0.70, -0.75], [0.40, -0.70], [-0.40, -0.70]], 'xz', 0, 0.10)
for s in (-1, 1): b.prism([[s * 0.85, -0.45], [s * 1.55, -0.20], [s * 1.75, 0.15], [s * 1.35, 0.10], [s * 1.45, 0.40], [s * 0.85, 0.35]][::s], 'xz', 0, 0.06)
b2 = D.new('bh_clock_g', 'Clock face', '#fff2d8', GLASS, 'cast', '밝은 시계판.'); b2.prism(ngon(0.77, 20), 'xz', 0, 0.05)
b3 = D.new('bh_clock_h', 'Clock hands', '#2b2422', IRON, 'forge', '자정 5분 전의 바늘과 눈금.')
for ang, L, w in ((-30 * 1 + 27.5, 0.40, 0.035), (30, 0.62, 0.025)): a = math.radians(ang); c, s = math.cos(a), math.sin(a); b3.prism([[-w * c - 0.08 * -s * 0, -w * s], [w * c, w * s], [-L * s + 0.3 * w * c, L * c + 0.3 * w * s], [-L * s - 0.3 * w * c, L * c - 0.3 * w * s]], 'xz', 0.045, 0.02)
for i in range(12): a = math.radians(30 * i); c, s = math.cos(a), math.sin(a); r0, r1, w = (0.60, 0.70, 0.022 if i % 3 == 0 else 0.012); b3.prism([[r0 * s - w * c, r0 * c + w * s], [r0 * s + w * c, r0 * c - w * s], [r1 * s + w * c, r1 * c - w * s], [r1 * s - w * c, r1 * c + w * s]][::-1], 'xz', 0.045, 0.01)
for k in ('bh_clock', 'bh_clock_g', 'bh_clock_h'): D.put(k, (0, 8, 6.62))
# 무대와 피아노, 악보대
b = D.new('bh_stage', 'Stage', '#7a2230', CLOTH, '"weaving"', '악단 자리: 높이 0.28 m의 단.'); st = [[-3.3, 7.9], [-3.3, 5.6]] + [[3.3 * math.sin(math.radians(q)), 5.6 - 1.15 * math.cos(math.radians(q))] for q in (-60, -30, 0, 30, 60)] + [[3.3, 5.6], [3.3, 7.9]]; b.prism(st, 'xy', 0, 0.28); D.put('bh_stage')
b = gild('bh_stage_e', 'Stage edge'); b.sweep([[x, y, 0.25] for x, y in st], [[-0.03, -0.05], [0.03, -0.05], [0.03, 0.045], [-0.03, 0.045]]); D.put('bh_stage_e')
b = D.new('piano', 'Grand piano', '#17161a', WOOD, 'saw', '검은 그랜드 피아노: 몸통, 다리, 열린 뚜껑.')
pl = [[-0.72, 0], [0.72, 0], [0.72, 0.62], [0.62, 0.98], [0.42, 1.24], [0.30, 1.62], [0.02, 1.88], [-0.42, 1.90], [-0.72, 1.70]]; b.prism(pl, 'xy', 0.62, 0.30)
for x, y in ((-0.58, 0.25), (0.58, 0.25), (-0.2, 1.55)): b.lathe([(0.04, 0), (0.07, 0.64)], 5, at=(x, y, 0))
b.box(-0.74, 0.74, -0.18, 0.02, 0.62, 0.72); b.box(-0.35, 0.35, 0.18, 0.20, 0.90, 1.12); b.box(-0.42, 0.42, -0.78, -0.46, 0.38, 0.45); b.box(-0.36, -0.30, -0.70, -0.54, 0, 0.40); b.box(0.30, 0.36, -0.70, -0.54, 0, 0.40)
b.raw(f'  frame lid_at = place(origin: {pt([-0.72, 0.30, 0.93])}, z: [-0.6, 0, 0.8], x: [0.8, 0, 0.6])\n  sketch lid_plan on lid_at {{ outline = {poly([[0, 0], [1.44, 0], [1.44, 0.32], [1.30, 0.72], [1.10, 1.0], [0.98, 1.34], [0.70, 1.56], [0.28, 1.58], [0, 1.40]])} }}\n  lid = extrude(lid_plan, {n(0.03)})')
D.turn('piano', (-0.9, 5.75, 0.28), -14); b = D.new('piano_k', 'Piano keys', '#fbf7ee', '"Ivory white resin" (density: 1200 kg/m3)', 'cut'); b.box(-0.64, 0.64, -0.17, -0.03, 0.72, 0.735); D.turn('piano_k', (-0.9, 5.75, 0.28), -14)
b = D.new('stand', 'Music stand', '#2c2a2b', IRON, 'forge', '악보대와 악보.'); b.lathe([(0.17, 0), (0.02, 0.05), (0.015, 0.86)], 4); b.prism([[0.06, 0.82], [0.08, 0.82], [0.26, 1.12], [0.24, 1.12]], 'yz', -0.22, 0.44)
b = D.new('stand_p', 'Sheet music', '#fffaf0', '"Paper" (density: 700 kg/m3)', 'cut'); b.prism([[0.055, 0.84], [0.062, 0.84], [0.232, 1.10], [0.225, 1.10]], 'yz', -0.18, 0.36)
for x, y, d in ((1.0, 5.5, 14), (1.9, 5.7, 26), (2.6, 6.2, 38)): D.turn('stand', (x, y, 0.28), d); D.turn('stand_p', (x, y, 0.28), d)
# 의자: 바닥의 두 사람 소파와 발코니 의자
b = D.new('sofa', 'Velvet settee', '#92242f', CLOTH, 'sew', '두 사람이 앉는 붉은 벨벳 의자. 앉는 높이 0.42.'); b.box(-0.80, 0.80, -0.34, 0.24, 0.26, 0.42, chamfer=0.03)
b.prism([[-0.80, 0.40], [0.80, 0.40], [0.80, 0.78], [0, 0.98], [-0.80, 0.78]], 'xz', -0.27, 0.10)
g = gild('sofa_g', 'Settee frame'); g.prism([[-0.86, 0.30], [-0.80, 0.30], [-0.80, 0.78], [0, 0.98], [0.80, 0.78], [0.80, 0.30], [0.86, 0.30], [0.86, 0.82], [0, 1.06], [-0.86, 0.82]], 'xz', -0.285, 0.12); g.box(-0.82, 0.82, -0.36, -0.33, 0.24, 0.31)
for x in (-0.80, 0.80):
    for y in (-0.31, 0.22): g.box(x * 0.96 - 0.025, x * 0.96 + 0.025, y - 0.025, y + 0.025, 0, 0.27)
    g.box(x - 0.035, x + 0.035, -0.33, 0.22, 0.60, 0.65); g.box(x - 0.025, x + 0.025, -0.32, -0.27, 0.30, 0.61)
for side, u in (('left', -2.75), ('left', 0.75), ('right', 2.75), ('right', -0.75)):
    at, deg = inner(side, u, 0); a = math.radians(deg); q = (at[0] + math.sin(a) * 0.55, at[1] - math.cos(a) * 0.55, 0); D.turn('sofa', q, deg); D.turn('sofa_g', q, deg)
# 꽃 항아리
b = D.new('urn', 'Flower urn', '#efe7da', STONE, 'carve', '기둥 사이 꽃 항아리.'); b.lathe([(0.17, 0), (0.17, 0.08), (0.07, 0.16), (0.08, 0.30), (0.26, 0.62), (0.24, 0.68)], 8)
b = D.new('urn_leaf', 'Leaves', '#5b7f55', FLOWER, '"growing"'); b.lathe([(0.20, 0.64), (0.40, 0.84), (0.30, 1.05), (0.08, 1.16)], 7)
b = D.new('rose', 'White roses', '#fff4ea', FLOWER, '"growing"', '흰 장미와 분홍 장미.'); b.lathe([(0.085, -0.03), (0.05, 0.07)], 5)
for x, y in ((-2.4, -7.3), (2.4, -7.3), (-9.0, 4.95), (9.0, 4.95)):
    D.put('urn', (x, y, 0)); D.put('urn_leaf', (x, y, 0))
    for i in range(6): a, zz = 2.4 * i, 0.74 + 0.065 * i; r = 0.40 - 0.05 * max(0, i - 3); D.put('rose', (x + r * math.cos(a), y + r * math.sin(a), zz), norm((math.cos(a), math.sin(a), 0.5)), (-math.sin(a), math.cos(a), 0))

# ═════════ 오페라 극장 앞면: 24 x 6 x 14, 앞이 -Y ═════════
D.group('opera-front', (40, 0, 0))
SAND = '#e3d3b4'
b = D.new('op_body', 'Theatre body', SAND, STONE, 'carve', '가운데 채와 양쪽 날개채의 몸체. 앞쪽 회랑 자리는 비어 있다.')
mass(b, -7.0, 7.0, -1.55, 3.0, [(0, -0.4), (0, 10.4)]); mass(b, -12.0, 12.0, -2.2, 3.0, [(0.08, -0.4), (0.08, 0.62), (0, 0.72), (0, 9.4)]); b.cutbox(-6.9, 6.9, -2.6, -1.55, 0.25, 9.30); D.put('op_body')
b = D.new('op_porch', 'Porch floor and steps', '#cbbfa8', STONE, 'carve', '회랑 바닥(높이 0.45)과 앞 계단 세 단.')
for i in range(3): b.box(-7.0 - 0.32 * i, 7.0 + 0.32 * i, -3.05 - 0.36 * i, -1.5, -0.4, 0.45 - 0.15 * i)
D.put('op_porch')
def arcade(name, z, h, w, top, th=0.55):
    p = D.new(name, 'Arcade wall', SAND, STONE, 'carve', '다섯 칸 아치가 뚫린 앞벽.'); p.prism([[-7.05, 0], [7.05, 0], [7.05, top], [-7.05, top]], 'xz', 0, th, holes=both([poly(arch(w, h, 'round', 10, -5.3 + 2.65 * i, -0.0)) for i in range(5)])); D.put(name, (0, -2.45, z))
arcade('op_arc_low', 0.45, 3.55, 1.80, 4.25); arcade('op_arc_up', 5.02, 3.35, 1.70, 4.20)
b = D.new('op_mid', 'Loggia floor and bands', '#efe3c9', STONE, 'carve', '이층 회랑 바닥과 띠, 큰 처마 돌림띠.')
b.box(-7.2, 7.2, -3.22, -1.5, 4.66, 5.03); mass(b, -7.05, 7.05, -3.0, 2.9, [(0.02, 9.18), (0.10, 9.24), (0.10, 9.62), (0.42, 9.92), (0.46, 10.12), (0.10, 10.20)]); b.box(-7.1, 7.1, -3.05, 2.9, 10.18, 10.62)
for s in (-1, 1): mass(b, *sorted((s * 7.05, s * 12.0)), -2.2, 3.0, [(0.02, 8.62), (0.06, 8.66), (0.26, 8.90), (0.30, 9.06), (0.06, 9.12)]); b.box(*sorted((s * 7.0, s * 12.10)), -2.32, 3.08, 4.70, 4.96)
D.put('op_mid')
b = D.new('op_pier', 'Pier facing', '#efe3c9', STONE, 'carve', '아치 사이 기둥의 받침과 머리, 이맛돌.')
b.box(-0.36, 0.36, -0.10, 0, 0, 0.55); b.box(-0.36, 0.36, -0.10, 0, 2.52, 2.72)
c = D.new('op_col', 'Half column', '#f4ead4', STONE, 'turn', '이층 아치 사이의 둥근 기둥.'); c.box(-0.24, 0.24, -0.46, 0, 0, 0.75); c.lathe([(0.19, 0.75), (0.16, 3.62)], 8, at=(0, -0.22, 0)); c.lathe([(0.16, 3.60), (0.27, 3.92)], 8, at=(0, -0.22, 0)); c.box(-0.27, 0.27, -0.50, 0, 3.90, 4.18)
k = D.new('op_key', 'Keystone', '#f4ead4', STONE, 'carve'); k.prism([[-0.13, -0.10], [0.13, -0.10], [0.20, 0.42], [-0.20, 0.42]], 'xz', 0, 0.12)
for i in range(6): D.put('op_pier', (-6.625 + 2.65 * i, -3.0, 0.45)); D.put('op_col', (-6.625 + 2.65 * i, -3.0, 5.03))
for i in range(5): D.put('op_key', (-5.3 + 2.65 * i, -3.0, 0.45 + 3.55)); D.put('op_key', (-5.3 + 2.65 * i, -3.0, 5.02 + 3.35))
baluster(D, 'op_bal', 0.52, 0.07)
for i in range(5): rail(D, 'op_rail', 1.95, 0.70, 0.48, 'op_bal', ends=False, at=(-5.3 + 2.65 * i, -2.85, 5.03))
rail(D, 'op_top_rail', 14.0, 0.85, 1.05, 'op_bal', post=0.30, w=0.2, at=(0, -2.85, 10.62))
window(D, 'op_door', 1.35, 2.75, 'round', 0.14, 0.10, n=6, bars=(1, 1), door=True, title='Door'); window(D, 'op_french', 1.30, 2.85, 'round', 0.14, 0.10, n=6, bars=(1, 1), door=True, title='Loggia window')
for i in range(5): place(D, 'op_door', (-5.3 + 2.65 * i, -1.55, 0.45), lit=True); place(D, 'op_french', (-5.3 + 2.65 * i, -1.55, 5.03), lit=True)
window(D, 'op_low', 1.05, 1.95, 'flat', 0.15, 0.10, bars=(1, 1), sill=0.08, head=0.12); window(D, 'op_up', 1.05, 2.35, 'round', 0.15, 0.10, bars=(1, 1), sill=0.08); plain(D, 'op_side', 1.05, 1.95, 'flat', 0.14)
for s in (-1, 1):
    for x in (8.35, 10.65): place(D, 'op_low', (s * x, -2.2, 1.55)); place(D, 'op_up', (s * x, -2.2, 5.55), lit=True)
    for u in (-1.1, 1.3):
        for z in (1.55, 5.65): at, deg = onwall(0, 0.4, 12.0, 2.6, 'right' if s > 0 else 'left', u, z); place(D, 'op_side', at, deg)
b = D.new('op_quoin', 'Corner stones', '#efe3c9', STONE, 'carve'); quoins(b, -12.0, 12.0, -2.2, 7, 0.72, 4.70, 0.55, 0.34); quoins(b, -12.0, 12.0, -2.2, 6, 4.96, 8.62, 0.55, 0.34); D.put('op_quoin')
b = D.new('op_roof', 'Copper roof', '#7ea592', '"Copper" (density: 8900 kg/m3)', '"roofing"', '푸른 녹이 슨 구리 지붕: 가운데는 둥글게 솟고 날개채는 낮다.')
arc = [[-2.6 + 5.5 * k / 8, 10.55 + 3.05 * math.sin(math.pi * k / 8) ** 0.75] for k in range(9)]; b.prism(arc, 'yz', -6.7, 13.4)
for s in (-1, 1): rings(b, [(*sorted((s * 7.0, s * 12.2)), -2.4, 3.15, 9.10), (*sorted((s * 7.0, s * 11.0)), -1.2, 2.0, 10.35)])
D.put('op_roof')
b = D.new('op_rib', 'Roof ribs', '#6a9280', '"Copper" (density: 8900 kg/m3)', '"roofing"', '지붕 골.'); big = [[0.15 + (y - 0.15) * 1.02, 10.5 + (z - 10.5) * 1.025] for y, z in arc]; b.prism(big, 'yz', 0, 0.14)
for x in (-6.7, -4.4, -2.2, 0, 2.2, 4.4, 6.56): D.put('op_rib', (x - 0.07, 0, 0))
def figure(name, arms, title):
    p = D.new(name, title, '#6d8f80', '"Bronze" (density: 8800 kg/m3)', 'cast', '옷자락을 늘어뜨린 사람 모양 조각상. 특정 인물이 아니다.')
    p.raw(f"""  body = sculpt([
    limb([[0, 0, 0], [0, 0, 520 mm], [0, 10 mm, 900 mm], [0, 0, 1180 mm]], d: [440 mm, 330 mm, 250 mm, 300 mm]),
    ball([0, -10 mm, 1440 mm], d: [170 mm, 190 mm, 220 mm], blend: 30 mm),
    {arms}
  ], blend: 60 mm, detail: 45 mm)""")
figure('muse_a', 'limb([[120 mm, 0, 1180 mm], [260 mm, -90 mm, 960 mm], [130 mm, -240 mm, 1010 mm]], d: 90 mm), limb([[-120 mm, 0, 1180 mm], [-300 mm, -40 mm, 1330 mm], [-330 mm, -40 mm, 1640 mm]], d: 85 mm)', 'Muse with a raised arm')
figure('muse_b', 'limb([[120 mm, 0, 1180 mm], [230 mm, -110 mm, 980 mm], [60 mm, -250 mm, 1060 mm]], d: 90 mm), limb([[-120 mm, 0, 1180 mm], [-240 mm, -100 mm, 930 mm], [-60 mm, -250 mm, 960 mm]], d: 90 mm)', 'Muse with folded hands')
b = D.new('op_base', 'Statue base', '#efe3c9', STONE, 'carve'); b.box(-0.34, 0.34, -0.34, 0.34, 0, 0.95)
for i, x in enumerate((-6.75, -2.7, 2.7, 6.75)): D.put('op_base', (x, -2.8, 10.6)); D.put('muse_b' if i in (1, 2) else 'muse_a', (x, -2.8, 11.53), mirror='yz' if i > 1 else 'none')
b = D.new('op_banner', 'Festive banner', '#9c2433', CLOTH, 'sew', '날개채에 늘어뜨린 붉은 축제 천(글자 없음).'); b.prism([[-0.42, 0.28], [0, 0], [0.42, 0.28], [0.42, 3.3], [-0.42, 3.3]], 'xz', 0.05, 0.03)
g = gild('op_banner_g', 'Banner trim'); g.box(-0.50, 0.50, -0.10, -0.04, 3.28, 3.35); g.prism(ngon(0.20, 8, 0, 0, 1.9), 'xz', 0.08, 0.012); g.prism([[-0.36, 2.92], [0.36, 2.92], [0.36, 3.0], [-0.36, 3.0]], 'xz', 0.08, 0.012); g.prism([[-0.36, 0.60], [0.36, 0.60], [0.36, 0.68], [-0.36, 0.68]], 'xz', 0.08, 0.012)
for x in (-9.5, 9.5): D.put('op_banner', (x, -2.2, 5.15)); D.put('op_banner_g', (x, -2.2, 5.15))
b = D.new('op_lamp', 'Lantern frame', '#2e3336', IRON, 'forge', '아치 사이 벽등.'); b.box(-0.025, 0.025, -0.44, 0, 0.42, 0.47); b.lathe([(0.17, 0.26), (0.03, 0.42)], 6, at=(0, -0.40, 0)); b.lathe([(0.05, -0.26), (0.12, -0.20)], 6, at=(0, -0.40, 0))
b = D.new('op_lamp_g', 'Lantern light', '#ffe0a4', GLASS, 'mold'); b.lathe([(0.09, -0.21), (0.15, 0.27)], 6, at=(0, -0.40, 0))
for i in range(6): D.put('op_lamp', (-6.625 + 2.65 * i, -3.0, 2.62)); D.put('op_lamp_g', (-6.625 + 2.65 * i, -3.0, 2.62))

# ═════════ 커피 탁자 ═════════
D.group('coffee-table', (62, 0, 0))
b = D.new('ct_top', 'Marble table top', '#ece6de', '"Marble" (density: 2700 kg/m3)', '"polishing"', '둥근 대리석 상판. 지름 0.72, 높이 0.72.'); b.lathe([(0.345, 0.69), (0.36, 0.70), (0.36, 0.715), (0.35, 0.722)], 20); D.put('ct_top')
b = D.new('ct_leg', 'Cast iron foot', '#2d2b2b', IRON, 'cast', '무쇠 외다리와 세 발.'); b.lathe([(0.05, 0.06), (0.03, 0.14), (0.045, 0.22), (0.022, 0.30), (0.024, 0.58), (0.10, 0.69)], 8)
for k in range(3): a = 2.09 * k + 0.5; c, s = math.cos(a), math.sin(a); b.sweep([[0.02 * c, 0.02 * s, 0.12], [0.16 * c, 0.16 * s, 0.09], [0.26 * c, 0.26 * s, 0.015]], [[-0.025, -0.015], [0.025, -0.015], [0.015, 0.018], [-0.015, 0.018]])
D.put('ct_leg')
b = D.new('ct_chair', 'Bentwood chair', '#6a3b22', WOOD, 'bend', '김을 쐬어 구부린 나무 의자: 둥근 등받이 두 겹, 벌어진 다리. 앉는 높이 0.43.')
r8 = ngon(0.0135, 5); b.lathe([(0.205, 0.395), (0.215, 0.405), (0.215, 0.425), (0.20, 0.432)], 14)
back = lambda w, h, y0, y1: [[-w, y0, 0.42], [-w * 1.02, y0 + (y1 - y0) * 0.5, 0.42 + h * 0.5], [-w * 0.86, y0 + (y1 - y0) * 0.86, 0.42 + h * 0.84], [-w * 0.45, y1, 0.42 + h * 0.98], [0, y1, 0.42 + h * 1.01], [w * 0.45, y1, 0.42 + h * 0.98], [w * 0.86, y0 + (y1 - y0) * 0.86, 0.42 + h * 0.84], [w * 1.02, y0 + (y1 - y0) * 0.5, 0.42 + h * 0.5], [w, y0, 0.42]]
b.sweep(back(0.185, 0.50, 0.13, 0.215), r8, up=(0, 1, 0)); b.sweep(back(0.105, 0.36, 0.16, 0.20), ngon(0.010, 4), up=(0, 1, 0))
for x, y in ((-0.15, -0.14), (0.15, -0.14), (-0.16, 0.14), (0.16, 0.14)): b.beam([x * 1.22, y * 1.25, 0], [x, y, 0.41], ngon(0.016, 5), up=(0, 1, 0))
b.prism(ngon(0.165, 12), 'xy', 0.20, 0.018, holes=poly(ngon(0.145, 12)))
c = D.new('ct_cane', 'Cane seat', '#dcc08a', '"Rattan" (density: 400 kg/m3)', '"weaving"', '라탄 짜임 자리.'); c.prism(ngon(0.165, 12), 'xy', 0.43, 0.006)
for x, d in ((-0.62, 90), (0.62, -90)): D.turn('ct_chair', (x, 0, 0), d); D.turn('ct_cane', (x, 0, 0), d)
b = D.new('cup', 'Coffee cup', '#fbf7ef', '"Porcelain" (density: 2400 kg/m3)', 'mold', '커피잔과 받침.'); b.lathe([(0.045, 0), (0.078, 0.012), (0.078, 0.016)], 12); b.lathe([(0.022, 0.012), (0.036, 0.035), (0.040, 0.066)], 10); b.bowl([(0.030, 0.045), (0.036, 0.07)], 10); b.prism([[0.036, 0.028], [0.060, 0.030], [0.064, 0.050], [0.038, 0.056], [0.038, 0.048], [0.054, 0.045], [0.052, 0.036], [0.037, 0.036]], 'xz', -0.004, 0.008)
b = D.new('cream', 'Milk foam', '#fff6e6', FOOD, '"whipping"', '우유 거품과 커피.'); b.lathe([(0.034, 0.054), (0.030, 0.068), (0.012, 0.080)], 8)
b = D.new('tray', 'Silver tray', '#cfd3d6', STEEL, 'stamp', '은쟁반.'); b.lathe([(0.10, 0), (0.115, 0.007)], 12, squash=0.72)
b = D.new('water', 'Water glass', '#cfe3ea', GLASS, 'mold', '물 한 잔.'); b.lathe([(0.018, 0.006), (0.024, 0.085)], 7)
b = D.new('plate', 'Cake plate', '#fbf7ef', '"Porcelain" (density: 2400 kg/m3)', 'mold'); b.lathe([(0.05, 0), (0.088, 0.010), (0.088, 0.014)], 12)
b = D.new('cake', 'Chocolate cake slice', '#4a2618', FOOD, '"baking"', '초콜릿 케이크 한 조각과 크림.'); b.prism([[-0.055, -0.03], [0.065, 0], [-0.055, 0.03]], 'xy', 0.012, 0.048)
b = D.new('cake_j', 'Jam layer', '#c4562e', FOOD, '"spreading"'); b.prism([[-0.0555, -0.0305], [0.0665, 0], [-0.0555, 0.0305]], 'xy', 0.031, 0.006)
b = D.new('dollop', 'Whipped cream', '#fffaf0', FOOD, '"whipping"'); b.lathe([(0.026, 0.010), (0.024, 0.026), (0.004, 0.046)], 7)
b = D.new('fork', 'Fork and spoon', '#d9dcde', STEEL, 'forge'); b.box(-0.055, 0.055, -0.003, 0.003, 0.0, 0.004); b.box(0.04, 0.068, -0.008, 0.008, 0.0, 0.005)
T = 0.722
for s in (-1, 1):
    x = 0.20 * s; D.turn('tray', (x, 0.02, T), 90); D.turn('cup', (x, -0.02, T + 0.007), 200 if s < 0 else 20); D.put('cream', (x, -0.02, T + 0.007)); D.put('water', (x + 0.01 * s, 0.10, T + 0.003))
D.put('plate', (-0.05, -0.20, T)); D.turn('cake', (-0.055, -0.20, T), 30); D.turn('cake_j', (-0.055, -0.20, T), 30); D.put('dollop', (-0.01, -0.245, T)); D.turn('fork', (0.07, -0.22, T), 60)
b = D.new('vase', 'Small vase', '#8fb0b4', GLASS, 'mold'); b.lathe([(0.022, 0), (0.028, 0.03), (0.012, 0.075), (0.015, 0.09)], 7); D.put('vase', (0, 0.09, T))
b = D.new('sprig', 'Rose sprig', '#4f7d4a', FLOWER, '"growing"'); b.lathe([(0.004, 0.06), (0.004, 0.13)], 3); b.lathe([(0.012, 0.09), (0.028, 0.12), (0.006, 0.135)], 4); D.put('sprig', (0, 0.09, T))
b = D.new('bloom', 'Red rose', '#c22f3c', FLOWER, '"growing"'); b.lathe([(0.010, 0.128), (0.026, 0.145), (0.016, 0.166)], 7); D.put('bloom', (0, 0.09, T))

# ═════════ 노면 전차: 길이 10(z축 방향), 앞이 -Y ═════════
D.group('tram', (70, 0, 0))
HULL = [[-1.12, -3.9], [-0.98, -4.62], [-0.62, -4.96], [0.62, -4.96], [0.98, -4.62], [1.12, -3.9], [1.12, 3.9], [0.98, 4.62], [0.62, 4.96], [-0.62, 4.96], [-0.98, 4.62], [-1.12, 3.9]]
hull = lambda o: [[x * (1.12 + o) / 1.12, y * (4.96 + o) / 4.96] for x, y in HULL]
def layers(p, rows):
    names = []
    for o, z in rows: s = p.id('ring'); names.append(s); p.raw(f'  sketch {s} on xy({n(z)}) {{ outline = {poly(hull(o))} }}')
    for a, c in zip(names, names[1:]): p.raw(f'  {p.id("band")} = loft([{a}, {c}])')
b = D.new('tr_body', 'Tram body', '#b3242b', STEEL, 'bend then weld', '전차 몸통: 아래는 붉은색, 창 둘레는 크림색.'); layers(b, [(-0.03, 0.34), (0, 0.42), (0, 1.22), (0.015, 1.24), (0.015, 1.31), (0, 1.33), (-0.04, 2.62), (0.03, 2.66), (0.03, 2.76)]); D.put('tr_body')
b = D.new('tr_roof', 'Tram roof', '#a9adab', STEEL, 'bend then weld', '둥근 지붕과 채광 돌출부.'); layers(b, [(0.03, 2.74), (-0.12, 2.94), (-0.40, 3.04)]); b.box(-0.46, 0.46, -3.6, 3.6, 3.0, 3.20, chamfer=0.06); D.put('tr_roof')
b = D.new('tr_skirt', 'Undercarriage', '#26282b', STEEL, 'weld', '바닥 틀과 바퀴 덮개, 완충기.'); b.box(-0.85, 0.85, -4.3, 4.3, 0.24, 0.42)
for y in (-4.98, 4.82): b.box(-0.55, 0.55, y, y + 0.16, 0.30, 0.46)
D.put('tr_skirt')
b = D.new('tr_wheel', 'Wheel', '#3b3d40', STEEL, 'forge', '바퀴 하나.'); b.prism(ngon(0.33, 12), 'yz', -0.06, 0.12)
for y in (-2.9, -1.7, 1.7, 2.9):
    for x in (-0.80, 0.80): D.put('tr_wheel', (x, y, 0.33))
def pane(name, w, h, trim=0.05):
    p = D.new(name, 'Window frame', '#f3ead6', WOOD, 'saw', '창틀.'); p.prism(arch(w + 2 * trim, h + 2 * trim, 'flat', 4, 0, -trim), 'xz', 0, 0.025, holes=poly(arch(w, h, 'flat')))
    q = D.new(name + '_g', 'Lit window', '#ffdca4', GLASS, 'cast'); q.prism(arch(w, h, 'flat'), 'xz', 0, 0.012)
pane('tr_win', 0.86, 0.96); pane('tr_front', 0.98, 1.0); pane('tr_corner', 0.36, 0.96); pane('tr_door', 0.62, 1.98)
b = D.new('tr_door_p', 'Door panel', '#a3202a', STEEL, 'bend', '접이문의 아래 판과 가운데 세로 살, 문 앞 발판.'); b.box(-0.31, 0.31, -0.022, 0, 0, 0.78); b.box(-0.022, 0.022, -0.026, 0, 0, 1.98); b.box(-0.36, 0.36, -0.10, 0.05, -0.16, -0.10)
for s, deg in ((1, 90), (-1, -90)):
    for y in (-2.40, -1.40, -0.40, 0.60, 1.60, 2.60): D.turn('tr_win', (s * 1.10, y, 1.50), deg); D.turn('tr_win_g', (s * 1.10, y, 1.50), deg)
    for y in (-3.34, 3.54): D.turn('tr_door', (s * 1.115, y, 0.52), deg); D.turn('tr_door_g', (s * 1.115, y, 0.52), deg); D.turn('tr_door_p', (s * 1.115, y, 0.52), deg)
for sy, base in ((-1, 0), (1, 180)):
    D.turn('tr_front', (0, sy * 4.945, 1.48), base); D.turn('tr_front_g', (0, sy * 4.945, 1.48), base)
    for sx in (-1, 1):
        px, py = sx * 0.79, sy * 4.775; deg = math.degrees(math.atan2(sx * 0.34, 0.36)) * (1 if sy < 0 else -1) + base; D.turn('tr_corner', (px, py, 1.50), deg); D.turn('tr_corner_g', (px, py, 1.50), deg)
b = D.new('tr_sign', 'Blank route sign', '#ffe6b4', GLASS, 'cast', '글자 없는 행선지 판.'); b.box(-0.50, 0.50, -0.05, 0, 0.03, 0.23); c = D.new('tr_signbox', 'Sign box', '#8f1c24', STEEL, 'bend'); c.box(-0.56, 0.56, -0.035, 0.42, -0.04, 0.28, chamfer=0.02)
b = D.new('tr_lamp', 'Headlamp', '#fff0cc', GLASS, 'mold', '전조등.'); b.prism(ngon(0.12, 10), 'xz', 0, 0.07)
b = D.new('tr_lamp_r', 'Headlamp ring', '#d9b45a', BRASS, 'spin'); b.prism(ngon(0.155, 10), 'xz', 0, 0.05)
for sy, base in ((-1, 0), (1, 180)): D.turn('tr_sign', (0, sy * 4.93, 2.78), base); D.turn('tr_signbox', (0, sy * 4.93, 2.78), base); D.turn('tr_lamp', (0, sy * 4.95, 0.78), base); D.turn('tr_lamp_r', (0, sy * 4.95, 0.78), base)
b = D.new('tr_gold', 'Gold lines', GILT, BRASS, '"painting"', '몸통의 금빛 줄.')
for s in (-1, 1): b.box(*sorted((s * 1.10, s * 1.128)), -2.95, 3.05, 1.12, 1.145); b.box(*sorted((s * 1.10, s * 1.128)), -2.95, 3.05, 0.56, 0.585)
D.put('tr_gold')
b = D.new('tr_pole', 'Current collector', '#33363a', STEEL, 'weld', '지붕의 마름모 집전기.')
sq = [[-0.018, -0.018], [0.018, -0.018], [0.018, 0.018], [-0.018, 0.018]]
for x in (-0.42, 0.42): b.sweep([[x, -0.55, 3.20], [x * 0.9, 0.35, 3.62], [x, -0.35, 4.02]], sq, up=(1, 0, 0))
b.box(-0.62, 0.62, -0.40, -0.30, 4.0, 4.04); b.box(-0.46, 0.46, -0.60, -0.52, 3.18, 3.24); b.box(-0.40, 0.40, 0.32, 0.38, 3.60, 3.64); D.put('tr_pole')
b = D.new('tr_wreath', 'New Year wreath', '#3f7048', FLOWER, '"weaving"', '앞에 단 새해 초록 화환.'); b.prism(ngon(0.24, 10, 0), 'xz', 0, 0.07, holes=poly(ngon(0.13, 10, 0)))
b = D.new('tr_bow', 'Red bow', '#d23b3f', CLOTH, 'sew'); b.prism([[0, 0.02], [0.13, 0.08], [0.13, -0.06], [0, -0.02], [-0.13, -0.06], [-0.13, 0.08]], 'xz', 0.06, 0.03)
b.prism([[-0.03, 0], [0.03, 0], [0.09, -0.20], [0.03, -0.18]], 'xz', 0.06, 0.02); b.prism([[-0.03, 0], [0.03, 0], [-0.03, -0.18], [-0.09, -0.20]], 'xz', 0.06, 0.02)
for k in ('tr_wreath', 'tr_bow'): D.put(k, (0, -4.95, 1.20))
D.save()
