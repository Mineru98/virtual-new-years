"""새해 장터(붕어빵 수레, 어묵 포장마차, 전구 줄, 귤 상자, 벤치, 가로등, 표지판, 우체통)를 3D Builds 파일로 쓴다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '/root/work/models/lib')
from pd import *
IRON = '"Cast iron" (density: 7200 kg/m3)'; CLOTH = '"Canvas" (density: 500 kg/m3)'; BREAD = '"Bread" (density: 350 kg/m3)'; STEEL = '"Steel" (density: 7850 kg/m3)'; PLASTIC = '"PLA"'; GLASS = '"Glass" (density: 2500 kg/m3)'
D = Design(sys.argv[1], '새해 장터 소품', '왼쪽부터 붕어빵 수레, 어묵 포장마차, 전구 줄, 상자, 벤치, 가로등, 표지판, 느린 우체통')

def ring(p, r, w, d, sides, plane='yz', at=0.0, c=(0, 0)):
    """바퀴 테처럼 가운데가 빈 고리."""
    p.prism(ngon(r, sides, 0, *c), plane, at - d / 2, d, holes=f'polygon({pts(ngon(r - w, sides, 0, *c))})')

def fish(name, detail, title='Fish-shaped bun'):
    p = D.part(name, title, '#c98a45', BREAD, 'mold then "baking"').note('붕어빵: 납작하게 누워 있고 머리가 -X, 배가 -Y 쪽이다. 비늘과 지느러미 골, 눈이 있다.')
    p.raw(f'''  bun = sculpt([
    slab(spline([[-68 mm, 2 mm], [-52 mm, 24 mm], [-20 mm, 36 mm], [16 mm, 27 mm], [40 mm, 11 mm], [40 mm, -9 mm], [14 mm, -26 mm], [-22 mm, -34 mm], [-54 mm, -20 mm]]), 34 mm, on: xy, round: 30 mm, at: [0, 0, 17 mm]),
    slab(polygon([[30 mm, 6 mm], [72 mm, 33 mm], [60 mm, 1 mm], [70 mm, -31 mm], [30 mm, -6 mm]], corner: 6 mm), 22 mm, on: xy, round: 16 mm, at: [0, 0, 13 mm], blend: 12 mm),
    slab(polygon([[-22 mm, 30 mm], [2 mm, 45 mm], [16 mm, 24 mm]], corner: 5 mm), 14 mm, on: xy, round: 10 mm, at: [0, 0, 13 mm], blend: 8 mm),
    cut([limb([[-36 mm, 30 mm, 34 mm], [-28 mm, 0, 34 mm], [-38 mm, -28 mm, 34 mm]], d: 5 mm), limb([[-12 mm, 28 mm, 34 mm], [-4 mm, 0, 34 mm], [-12 mm, -26 mm, 34 mm]], d: 5 mm), limb([[12 mm, 24 mm, 34 mm], [20 mm, 0, 34 mm], [12 mm, -22 mm, 34 mm]], d: 5 mm), limb([[48 mm, 10 mm, 28 mm], [66 mm, 22 mm, 24 mm]], d: 4 mm), limb([[48 mm, -8 mm, 28 mm], [64 mm, -20 mm, 24 mm]], d: 4 mm)], on_surface: 0, blend: 4 mm),
    ball([-50 mm, 8 mm, 27 mm], d: [11 mm, 11 mm, 8 mm], blend: 2 mm)
  ], blend: 8 mm, detail: {detail} mm)''')
    return p
fish('fish_bun', 1.4)

def bulb():
    p = D.part('bulb', 'Bulb', '#ffe2a8', GLASS, 'mold').note('전구: 밤에 빛난다.'); p.lathe([(0.018, -0.045), (0.042, -0.085), (0.044, -0.115), (0.022, -0.150)], 6)
    p = D.part('bulb_cap', 'Bulb holder', '#2f3236', PLASTIC, 'injection_mold').note('전구 소켓.'); p.lathe([(0.022, -0.05), (0.022, 0.0)], 5)
bulb()
def hang(at): D.put('bulb', at); D.put('bulb_cap', at)

def wheel():
    p = D.part('wheel_wood', 'Cart wheel', '#8a5d3a').note('나무 수레바퀴: 테, 살 8개, 바퀴통. 축은 X.')
    ring(p, 0.30, 0.045, 0.045, 16)
    for k in range(4):
        a = math.pi * k / 4; c, s = math.cos(a), math.sin(a); v = 0.013
        p.prism([[-0.27 * c - v * -s, -0.27 * s - v * c], [0.27 * c - v * -s, 0.27 * s - v * c], [0.27 * c + v * -s, 0.27 * s + v * c], [-0.27 * c + v * -s, -0.27 * s + v * c]], 'yz', -0.013, 0.026)
    p.prism(ngon(0.055, 8), 'yz', -0.04, 0.08)
    q = D.part('wheel_tire', 'Iron band', '#3b3d40', IRON, 'forge').note('바퀴 테를 두른 쇠띠.'); ring(q, 0.312, 0.0125, 0.05, 16)
wheel()

def awning(tag, half, stripes, prof, drop, title):
    """줄무늬 차양. prof는 뒤에서 앞으로 가는 (y, z)."""
    w = 2 * half / stripes
    up = [[a, b] for a, b in prof]; lo = [[a, b - 0.014] for a, b in reversed(prof)]
    yf, zf = prof[-1]
    for name, start in ((f'{tag}_stripe_a', 0), (f'{tag}_stripe_b', 1)):
        p = D.part(name, title + (' red stripes' if start == 0 else ' cream stripes'), '#c8443a' if start == 0 else '#f3e9d6', CLOTH, 'cut then sew').note('차양 천과 물결 모양 앞자락. 한 줄씩 색이 번갈아 나온다.')
        for i in range(start, stripes, 2):
            x = -half + w * i; p.prism(up + lo, 'yz', x, w)
            e = [[x, 0], [x + w, 0]] + [[x + w / 2 + w / 2 * math.cos(math.pi * k / 7), -drop * (0.52 + 0.48 * math.sin(math.pi * k / 7))] for k in range(8)]
            p.prism([[a, zf + b] for a, b in e], 'xz', -yf - 0.012, 0.014)
        D.put(name)

# ───────── 붕어빵, 호떡 수레 ─────────
D.group('bunstall', (0, 0, 0))
b = D.part('cart_frame', 'Cart frame', '#8a5d3a').note('수레 뼈대: 모서리 기둥, 가로대, 밀대, 받침 다리.')
for x in (-0.86, 0.86):
    for y in (-0.38, 0.38): b.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0.24, 0.80)
for y in (-0.38, 0.38): b.box(-0.89, 0.89, y - 0.03, y + 0.03, 0.24, 0.32); b.box(-0.89, 0.89, y - 0.03, y + 0.03, 0.72, 0.80)
for x in (-0.86, 0.86): b.box(x - 0.03, x + 0.03, -0.38, 0.38, 0.24, 0.32); b.box(x - 0.03, x + 0.03, -0.38, 0.38, 0.72, 0.80)
for x in (-0.70, 0.70): b.box(x - 0.03, x + 0.03, 0.29, 0.35, -0.25, 0.26); b.box(x - 0.03, x + 0.03, -0.35, -0.29, -0.25, 0.26)
for y in (-0.27, 0.27): b.box(0.85, 1.38, y - 0.022, y + 0.022, 0.66, 0.71)
b.box(1.33, 1.38, -0.33, 0.33, 0.66, 0.71); b.box(-0.93, 0.93, 0.02 - 0.02, 0.04, 0.27, 0.31); D.put('cart_frame')
b = D.part('cart_panel', 'Painted boards', '#7fa8a0').note('수레 옆판: 옥빛으로 칠한 널.')
for i in range(8): b.box(-0.82 + 0.206 * i, -0.82 + 0.206 * i + 0.198, -0.385, -0.365, 0.31, 0.73)
for i in range(8): b.box(-0.82 + 0.206 * i, -0.82 + 0.206 * i + 0.198, 0.365, 0.385, 0.31, 0.73)
for x in (-0.86, 0.86):
    for i in range(3): b.box(x - 0.01, x + 0.01, -0.345 + 0.232 * i, -0.345 + 0.232 * i + 0.224, 0.31, 0.73)
D.put('cart_panel')
b = D.part('cart_top', 'Cart counter', '#b98a5c').note('수레 상판: 손님 쪽으로 조금 나온다.'); b.box(-0.98, 0.98, -0.52, 0.46, 0.80, 0.845, chamfer=0.01); D.put('cart_top')
b = D.part('cart_sign', 'Blank sign', '#f4ead6').note('글자 없는 간판 판. 글자는 게임에서 그린다.'); b.box(-0.52, 0.52, -0.415, -0.385, 0.40, 0.66, chamfer=0.006, edges='front'); D.put('cart_sign')
for x in (-0.945, 0.945): D.put('wheel_wood', (x, 0.02, 0.30)); D.put('wheel_tire', (x, 0.02, 0.30))
b = D.part('cart_pole', 'Awning poles', '#6d7072', STEEL, 'cut then weld').note('차양 기둥과 가로대.')
for x in (-0.90, 0.90): b.box(x - 0.016, x + 0.016, 0.38, 0.412, 0.84, 2.21); b.box(x - 0.016, x + 0.016, -0.45, -0.418, 0.84, 2.07)
b.box(-0.93, 0.93, 0.382, 0.41, 2.17, 2.20); b.box(-0.93, 0.93, -0.448, -0.42, 2.03, 2.06); b.box(-0.93, 0.93, -0.05, -0.022, 2.13, 2.158)
for x in (-0.90, 0.90): b.sweep([[x, 0.40, 2.185], [x, -0.03, 2.15], [x, -0.434, 2.045]], [[-0.013, -0.013], [0.013, -0.013], [0.013, 0.013], [-0.013, 0.013]])
D.put('cart_pole')
awning('bun', 1.05, 11, [(0.55, 2.21), (0.25, 2.22), (-0.10, 2.175), (-0.45, 2.075), (-0.74, 1.96)], 0.17, 'Awning')
# 붕어빵 틀
b = D.part('bun_iron', 'Bun irons', '#3a3b3d', IRON, 'cast').note('붕어빵 틀: 무쇠 판 여섯 칸. 앞줄은 열려 있고 뒷줄은 닫혀 있다.')
b.box(-0.84, -0.06, -0.36, 0.20, 0.84, 0.93, chamfer=0.012)
for x in (-0.71, -0.45, -0.19):
    b.box(x - 0.115, x + 0.115, -0.325, -0.115, 0.925, 0.95, chamfer=0.008); b.box(x - 0.115, x + 0.115, -0.045, 0.165, 0.925, 0.985, chamfer=0.014)
    b.box(x - 0.010, x + 0.010, 0.10, 0.30, 0.955, 0.975); b.box(x - 0.115, x + 0.115, -0.108, -0.088, 0.945, 1.145)
D.put('bun_iron')
for x in (-0.71, -0.45, -0.19): D.turn('fish_bun', (x, -0.22, 0.94), 0)
# 다 구운 빵 진열대
b = D.part('bun_rack', 'Bun rack', '#c9ccce', STEEL, 'bend then weld').note('빵을 세워 두는 진열대.')
b.box(0.02, 0.94, -0.44, -0.20, 0.845, 0.86); b.box(0.02, 0.94, -0.455, -0.44, 0.845, 0.90); b.box(0.02, 0.94, -0.20, -0.185, 0.845, 0.95)
for x in (0.02, 0.94): b.box(x - 0.008, x + 0.008, -0.45, -0.19, 0.845, 0.92)
D.put('bun_rack')
for i in range(6): D.put('fish_bun', (0.115 + 0.148 * i, -0.33 + 0.012 * (i % 2), 0.915), (0, -0.88, 0.47), (0, -0.47, -0.88) if False else (1, 0, 0))
for i in range(4): D.put('fish_bun', (0.19 + 0.15 * i, -0.262, 0.925), (0, -0.80, 0.60), (1, 0, 0))
# 호떡 판
b = D.part('pancake_plate', 'Round griddle', '#323335', IRON, 'cast').note('호떡 굽는 둥근 철판과 받침.')
b.lathe([(0.20, 0.0), (0.20, 0.055), (0.225, 0.06), (0.225, 0.085)], 16); b.bowl([(0.205, 0.073), (0.212, 0.09)], 16); D.put('pancake_plate', (0.42, 0.12, 0.845))
b = D.part('pancake', 'Sweet pancake', '#cf9145', BREAD, 'fold then "frying"').note('호떡: 둥글납작한 빵.'); b.lathe([(0.046, 0), (0.055, 0.008), (0.040, 0.019)], 9)
for x, y in ((-0.09, 0.05), (0.05, 0.10), (0.10, -0.03), (-0.02, -0.10), (-0.12, -0.06), (0.0, 0.0)): D.put('pancake', (0.42 + x, 0.12 + y, 0.918))
b = D.part('bun_kettle', 'Batter kettle', '#d9b64f', '"Brass" (density: 8500 kg/m3)', 'spin').note('반죽 주전자: 노란 양은 주전자.')
b.lathe([(0.085, 0), (0.105, 0.04), (0.10, 0.11), (0.05, 0.15), (0.016, 0.158), (0.018, 0.18)], 10); b.sweep([[0.09, 0, 0.05], [0.155, 0, 0.11], [0.175, 0, 0.15]], ngon(0.016, 5)); b.sweep([[-0.08, 0, 0.12], [-0.05, 0, 0.23], [0.05, 0, 0.23], [0.08, 0, 0.12]], ngon(0.008, 4), up=(0, 1, 0)); D.turn('bun_kettle', (0.80, 0.16, 0.845), 200)
b = D.part('bun_bowl', 'Filling bowl', '#e6e2d8', '"Stoneware" (density: 2300 kg/m3)', 'mold').note('팥소 그릇.'); b.lathe([(0.05, 0), (0.09, 0.05), (0.09, 0.075)], 10); b.bowl([(0.06, 0.04), (0.082, 0.08)], 10); D.put('bun_bowl', (0.74, 0.36, 0.845))
b = D.part('bean', 'Red bean filling', '#5a2a26', BREAD, 'mold').note('팥소.'); b.lathe([(0.078, 0.055), (0.05, 0.085), (0.01, 0.095)], 8); D.put('bean', (0.74, 0.36, 0.845))
b = D.part('bun_bag', 'Paper bags', '#d8b98c', '"Paper" (density: 700 kg/m3)', 'fold').note('빵 봉투 묶음.'); b.box(-0.07, 0.07, -0.05, 0.05, 0, 0.13); b.box(-0.06, 0.08, -0.03, 0.055, 0.128, 0.17); D.put('bun_bag', (0.13, 0.33, 0.845))
for x in (-0.52, 0.52): hang((x, -0.42, 2.03))
hang((0.0, -0.035, 2.13))

# ───────── 어묵, 떡볶이 포장마차 ─────────
D.group('soupstall', (4.2, 0, 0))
b = D.part('tent_pole', 'Tent poles', '#74777a', STEEL, 'cut then weld').note('포장마차 뼈대.')
for x in (-1.16, 1.16):
    b.box(x - 0.018, x + 0.018, -0.57, -0.534, -0.25, 1.98); b.box(x - 0.018, x + 0.018, 0.60, 0.636, -0.25, 1.98)
    b.sweep([[x, 0.62, 1.96], [x, 0.03, 2.22], [x, -0.555, 1.96]], [[-0.015, -0.015], [0.015, -0.015], [0.015, 0.015], [-0.015, 0.015]])
for y, z in ((-0.552, 1.95), (0.618, 1.95), (0.03, 2.20)): b.box(-1.18, 1.18, y - 0.015, y + 0.015, z, z + 0.03)
D.put('tent_pole')
prof = [(0.80, 1.86), (0.62, 1.995), (0.33, 2.15), (0.03, 2.255), (-0.27, 2.15), (-0.56, 1.995), (-0.80, 1.85)]
awning('soup', 1.26, 9, prof, 0.20, 'Tent roof')
b = D.part('tent_back', 'Tent curtains', '#d9693f', CLOTH, 'cut then sew').note('뒤와 양옆의 천. 옆은 반쯤 걷혀 있고 주름이 있다.')
zig = lambda a, z0: None
folds = [[-1.22 + 2.44 * i / 16, 0.655 + (0.022 if i % 2 else -0.012)] for i in range(17)]
b.prism(folds + [[x, y + 0.012] for x, y in reversed(folds)], 'xy', 0.12, 1.86)
for sx in (-1, 1):
    side = [[sx * (1.205 + (0.018 if i % 2 else -0.010)), 0.64 - 0.55 * i / 6] for i in range(7)]
    b.prism(side + [[x + 0.012 * sx, y] for x, y in reversed(side)], 'xy', 0.12, 1.92)
D.put('tent_back')
b = D.part('soup_body', 'Stall front', '#b7513c').note('포장마차 앞판: 붉게 칠한 널.')
for i in range(10): b.box(-1.06 + 0.213 * i, -1.06 + 0.213 * i + 0.205, -0.42, -0.395, 0.10, 0.76)
for x in (-1.06, 1.05): b.box(x - 0.012, x + 0.012, -0.40, 0.34, 0.10, 0.76)
D.put('soup_body')
b = D.part('soup_frame', 'Stall frame', '#8a5d3a').note('포장마차 다리와 틀.')
for x in (-1.05, 1.05):
    for y in (-0.38, 0.32): b.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, -0.25, 0.78)
b.box(-1.08, 1.08, -0.43, -0.385, 0.05, 0.13); b.box(-1.08, 1.08, 0.29, 0.35, 0.66, 0.78); D.put('soup_frame')
b = D.part('soup_top', 'Stall counter', '#c2c6c8', STEEL, 'bend then weld').note('스테인리스 상판과 손님 쪽 나무 선반.'); b.box(-1.12, 1.12, -0.42, 0.40, 0.78, 0.82, chamfer=0.008); D.put('soup_top')
b = D.part('soup_shelf', 'Eating shelf', '#b98a5c').note('손님이 그릇을 놓는 나무 선반.'); b.box(-1.14, 1.14, -0.66, -0.41, 0.775, 0.81, chamfer=0.01)
for x in (-0.9, 0.0, 0.9): b.prism([[-0.41, 0.60], [-0.41, 0.78], [-0.62, 0.78]], 'yz', x - 0.015, 0.03)
D.put('soup_shelf')
b = D.part('soup_sign', 'Blank sign', '#f4ead6').note('글자 없는 간판 판.'); b.box(-0.62, 0.62, -0.455, -0.42, 0.34, 0.62, chamfer=0.006, edges='front'); D.put('soup_sign')
def pan(name, w, d, h, title):
    p = D.part(name, title, '#c9cdd0', STEEL, 'stamp then weld'); p.box(-w / 2, w / 2, -d / 2, d / 2, 0, h, chamfer=0); p.cutbox(-w / 2 + 0.012, w / 2 - 0.012, -d / 2 + 0.012, d / 2 - 0.012, 0.03, h)
    p.prism(f'rect({n(w + 0.04)}, {n(d + 0.04)})', 'xy', h - 0.012, 0.012, holes=f'rect({n(w - 0.024)}, {n(d - 0.024)})'); return p
q = pan('soup_pot', 0.86, 0.50, 0.20, 'Square fishcake pot').note('어묵 네모 냄비: 칸막이가 있고 국물이 찬다. 김은 게임에서 난다.')
q.box(-0.008, 0.008, -0.24, 0.24, 0.03, 0.19); q.box(-0.42, 0.42, -0.006, 0.006, 0.03, 0.17); D.put('soup_pot', (-0.60, -0.02, 0.82))
b = D.part('broth', 'Broth', '#c79a55', GLASS, 'cast').note('국물 표면.'); b.box(-0.418, 0.418, -0.238, 0.238, 0.10, 0.135); D.put('broth', (-0.60, -0.02, 0.82))
b = D.part('fishcake', 'Fishcake skewer', '#d9ab6a', BREAD, 'fold').note('어묵 꼬치: 납작한 어묵을 물결로 접어 대나무 꼬치에 꿰었다.')
wave = [[(-0.033 if i % 2 else 0.033), 0.02 + 0.023 * i] for i in range(8)]
b.prism(f'stroke({pts(wave)}, width: 14 mm)', 'xz', -0.029, 0.058)
c = D.part('stick', 'Bamboo stick', '#e2c58c', '"Bamboo" (density: 700 kg/m3)', 'cut').note('대나무 꼬치.'); c.box(-0.004, 0.004, -0.004, 0.004, -0.01, 0.31)
import random; rng = random.Random(4)
for cx, cy in ((-0.81, 0.10), (-0.39, 0.10), (-0.81, -0.14), (-0.39, -0.14)):
    for i in range(5):
        x = cx - 0.135 + 0.0675 * i; y = cy + (0.03 if i % 2 else -0.02); t = (rng.uniform(-0.2, 0.2), 0.42 if cy > 0 else 0.30, 1); z = norm(t); xa = norm(cross((0, 1, 0), z))
        D.put('fishcake', (x, y - 0.05, 0.885), z, xa); D.put('stick', (x, y - 0.05, 0.885), z, xa)
q = pan('rice_pan', 0.60, 0.46, 0.09, 'Square rice cake pan').note('떡볶이 네모 판.'); D.put('rice_pan', (0.24, -0.04, 0.84))
b = D.part('pan_foot', 'Burner', '#3c3d40', IRON, 'cast').note('판 아래 화구.'); b.box(-0.24, 0.24, -0.18, 0.18, 0, 0.025); D.put('pan_foot', (0.24, -0.04, 0.82))
b = D.part('sauce', 'Red sauce', '#b52d18', GLASS, 'cast').note('떡볶이 양념.'); b.box(-0.289, 0.289, -0.219, 0.219, 0.03, 0.056); D.put('sauce', (0.24, -0.04, 0.84))
b = D.part('rice_cake', 'Rice cake', '#e0562f', '"Rice cake" (density: 1100 kg/m3)', 'mold').note('떡: 짧은 가래떡.'); b.prism(ngon(0.0155, 6), 'yz', -0.045, 0.09)
for i in range(22):
    x = 0.24 - 0.23 + 0.092 * (i % 6) + rng.uniform(-0.02, 0.02); y = -0.04 - 0.16 + 0.10 * (i // 6) + rng.uniform(-0.02, 0.02); D.turn('rice_cake', (x, y, 0.84 + 0.058 + 0.008 * (i % 2)), rng.uniform(-50, 50))
b = D.part('egg', 'Boiled egg half', '#fbf4e4', BREAD, 'cut').note('삶은 달걀 반쪽.'); b.lathe([(0.026, 0), (0.030, 0.012), (0.022, 0.028), (0.006, 0.034)], 8)
for x, y in ((0.10, -0.14), (0.36, 0.08), (0.42, -0.16)): D.put('egg', (x, y, 0.89))
b = D.part('leek', 'Green onion', '#5f9a45', BREAD, 'cut').note('송송 썬 파.'); b.prism(ngon(0.011, 5), 'xy', 0, 0.008)
for i in range(9): D.put('leek', (0.24 + rng.uniform(-0.24, 0.24), -0.04 + rng.uniform(-0.17, 0.17), 0.912))
b = D.part('paper_cup', 'Paper cups', '#f3efe6', '"Paper" (density: 700 kg/m3)', 'papercraft').note('종이컵 탑.'); b.lathe([(0.026, 0), (0.036, 0.075), (0.036, 0.20)], 9); b.bowl([(0.026, 0.15), (0.033, 0.21)], 9)
for x, y in ((0.72, 0.22), (0.81, 0.24), (0.76, 0.13)): D.put('paper_cup', (x, y, 0.82))
b = D.part('soup_kettle', 'Broth pot', '#aeb4b8', STEEL, 'spin').note('국물 솥과 뚜껑.'); b.lathe([(0.12, 0), (0.125, 0.15), (0.135, 0.155), (0.12, 0.175), (0.03, 0.20), (0.03, 0.225)], 12); D.put('soup_kettle', (0.90, -0.14, 0.82))
b = D.part('ladle', 'Ladle', '#c9ccce', STEEL, 'forge').note('국자.'); b.lathe([(0.012, 0), (0.038, 0.018), (0.042, 0.04)], 8); b.bowl([(0.018, 0.015), (0.037, 0.045)], 8); b.sweep([[0.036, 0, 0.036], [0.075, 0, 0.12], [0.13, 0, 0.27]], ngon(0.006, 4)); D.turn('ladle', (0.05, 0.05, 0.90), 40)
b = D.part('soup_cup', 'Bowl', '#e7e0d2', '"Stoneware" (density: 2300 kg/m3)', 'mold').note('손님 그릇.'); b.lathe([(0.035, 0), (0.066, 0.045), (0.066, 0.055)], 10); b.bowl([(0.04, 0.025), (0.060, 0.06)], 10)
for x in (-0.35, 0.35): D.put('soup_cup', (x, -0.54, 0.81)); D.put('sauce_dot', (x, -0.54, 0.81)) if False else None
for x in (-0.65, 0.0, 0.65): hang((x, -0.555, 1.95))

# ───────── 전구 줄 ─────────
D.group('lights', (8.6, 0, 0))
p = D.part('light_pole', 'Light pole', '#7b5030').note('전구 줄을 거는 나무 기둥.'); p.lathe([(0.055, -0.4), (0.042, 2.94)], 8); p.lathe([(0.055, 2.92), (0.055, 2.96), (0.012, 3.02)], 8)
for x in (-2.5, 2.5): D.put('light_pole', (x, 0, 0))
S = lambda t: [-2.5 + 5 * t, 0, 2.88 - 0.62 * (1 - (2 * t - 1) ** 2)]
p = D.part('light_wire', 'Light wire', '#2d2e31', '"Rubber" (density: 1100 kg/m3)', 'mold').note('늘어진 전선.'); p.sweep([S(i / 10) for i in range(11)], [[-0.007, -0.006], [0.007, -0.006], [0, 0.008]]); D.put('light_wire')
for i in range(12): q = S((i + 0.5) / 12); hang((q[0], 0, q[2] + 0.004))

# ───────── 귤 상자 ─────────
D.group('box', (12.4, 0, 0))
p = D.part('crate_slats', 'Crate slats', '#b98a5c').note('나무 상자: 널 사이가 벌어져 있다.')
W, d_, H = 0.27, 0.19, 0.28
for z in (0.015, 0.105, 0.195):
    for y in (-d_, d_): p.box(-W, W, y - 0.008, y + 0.008, z, z + 0.075)
    for x in (-W, W): p.box(x - 0.008, x + 0.008, -d_ + 0.0085, d_ - 0.0085, z, z + 0.075)
D.put('crate_slats'); p = D.part('crate_post', 'Crate posts', '#a97c50').note('상자 모서리 기둥.')
for x in (-W + 0.02, W - 0.02):
    for y in (-d_ + 0.02, d_ - 0.02): p.box(x - 0.018, x + 0.018, y - 0.018, y + 0.018, 0, H)
D.put('crate_post')
p = D.part('crate_bottom', 'Crate bottom', '#8f6a45').note('상자 바닥과 속.'); p.box(-W + 0.012, W - 0.012, -d_ + 0.012, d_ - 0.012, 0.01, 0.228); D.put('crate_bottom')
p = D.part('tangerine_whole', 'Tangerine', '#ee8a24', '"Fruit" (density: 900 kg/m3)', '"growing"').note('맨 위에 얹은 귤.'); p.lathe([(0.018, 0.0), (0.050, 0.014), (0.060, 0.040), (0.047, 0.070), (0.012, 0.081)], 7)
p = D.part('tangerine', 'Tangerine', '#ee8a24', '"Fruit" (density: 900 kg/m3)', '"growing"').note('귤.'); p.lathe([(0.060, 0.036), (0.047, 0.070), (0.012, 0.081)], 7)
k = 0
for j in range(3):
    for i in range(4): D.turn('tangerine', (-0.192 + 0.128 * i + rng.uniform(-0.006, 0.006), -0.122 + 0.122 * j, 0.190 + rng.uniform(0, 0.02)), 30 * k); k += 1
for x, y in ((-0.12, -0.05), (0.01, 0.05), (0.12, -0.04)): D.turn('tangerine_whole', (x, y, 0.262), 50 * k); k += 1

# ───────── 벤치 ─────────
D.group('seat', (14.2, 0, 0))
p = D.part('bench_slats', 'Bench slats', '#a9764a').note('벤치: 앉는 널 네 장과 등받이 널 세 장.')
for i in range(4): p.box(-0.75, 0.75, -0.235 + 0.108 * i, -0.235 + 0.108 * i + 0.098, 0.39, 0.42, chamfer=0.007)
for i in range(3):
    z = 0.52 + 0.105 * i; y = 0.225 + 0.022 * i; p.prism([[y - 0.014, z], [y + 0.014, z - 0.004], [y + 0.034, z + 0.086], [y + 0.006, z + 0.092]], 'yz', -0.75, 1.5)
D.put('bench_slats')
p = D.part('bench_leg', 'Bench leg', '#34383b', IRON, 'cast').note('벤치 쇠다리와 팔걸이.')
sq = [[-0.018, -0.02], [0.018, -0.02], [0.018, 0.02], [-0.018, 0.02]]
p.sweep([[0, -0.24, -0.1], [0, -0.20, 0.12], [0, -0.20, 0.375]], sq, up=(0, -1, 0)); p.sweep([[0, 0.28, -0.1], [0, 0.20, 0.15], [0, 0.21, 0.40], [0, 0.29, 0.84]], sq, up=(0, -1, 0)); p.box(-0.018, 0.018, -0.24, 0.22, 0.352, 0.39)
p.sweep([[0, -0.20, 0.36], [0, -0.235, 0.50], [0, -0.20, 0.60], [0, 0.235, 0.60]], sq, up=(0, -1, 0))
for x in (-0.66, 0.66): D.put('bench_leg', (x, 0, 0))

# ───────── 가로등 ─────────
D.group('lamp', (16.4, 0, 0))
p = D.part('lamp_pole', 'Lamp pole', '#2f3a3b', IRON, 'cast').note('가로등 기둥: 아래가 굵고 고리 장식이 있다.')
p.lathe([(0.16, -0.4), (0.16, 0.06), (0.13, 0.10), (0.095, 0.14), (0.085, 0.42), (0.105, 0.45), (0.105, 0.49), (0.052, 0.56), (0.040, 2.90), (0.075, 2.94), (0.075, 2.98), (0.045, 3.02), (0.11, 3.09), (0.12, 3.115)], 10); D.put('lamp_pole')
p = D.part('lamp_cap', 'Lantern frame', '#2f3a3b', IRON, 'cast').note('등의 살과 지붕.')
p.lathe([(0.205, 3.42), (0.205, 3.45), (0.10, 3.55), (0.03, 3.575), (0.03, 3.60), (0.008, 3.64)], 8)
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2; p.beam([0.115 * math.cos(a), 0.115 * math.sin(a), 3.10], [0.175 * math.cos(a), 0.175 * math.sin(a), 3.43], ngon(0.011, 4), up=(math.cos(a), math.sin(a), 0))
D.put('lamp_cap')
p = D.part('lamp_light', 'Lamp glass', '#ffe0a4', GLASS, 'mold').note('밤에 켜지는 등.'); p.lathe([(0.10, 3.112), (0.158, 3.42)], 8, start=math.pi / 8); D.put('lamp_light')

# ───────── 표지판 ─────────
D.group('sign', (18.2, 0, 0))
p = D.part('sign_pole', 'Sign pole', '#7b5030').note('표지판 기둥.'); p.lathe([(0.062, -0.4), (0.052, 2.18)], 8); p.lathe([(0.075, 2.16), (0.075, 2.20), (0.012, 2.30)], 8); D.put('sign_pole')
p = D.part('sign_board', 'Blank direction board', '#c39a6b').note('방향 판: 글자 없는 나무 판. 한쪽 끝이 뾰족해 방향을 알려 준다.')
p.raw('  sketch plan on xz(62 mm) { outline = polygon([[-180 mm, -95 mm], [500 mm, -95 mm], [610 mm, 0], [500 mm, 95 mm], [-180 mm, 95 mm]]) }\n  board = extrude(plan, 32 mm)\n  soft = chamfer(edges(board.front), 7 mm)')
D.put('sign_board', (0, 0, 1.92)); D.put('sign_board', (0, 0, 1.68), mirror='yz'); D.turn('sign_board', (0, 0, 1.44), 9)
p = D.part('sign_nail', 'Sign bolts', '#3b3d40', IRON, 'forge').note('판을 박은 못.'); p.prism(ngon(0.014, 6), 'xz', 0.092, 0.008)
for z, deg in ((1.92, 0), (1.68, 0), (1.44, 9)):
    for dx in (-0.03, 0.03): a = math.radians(deg); D.turn('sign_nail', (dx * math.cos(a), dx * math.sin(a), z), deg)

# ───────── 느린 우체통 ─────────
D.group('post', (19.8, 0, 0))
p = D.part('post_body', 'Round post box', '#c8322b', IRON, 'cast').note('느린 우체통: 둥근 붉은 몸통과 챙이 있는 둥근 지붕.')
p.lathe([(0.205, 0.10), (0.205, 0.98), (0.245, 1.00), (0.245, 1.05), (0.21, 1.09), (0.15, 1.18), (0.07, 1.235), (0.02, 1.25)], 18); p.lathe([(0.028, 1.24), (0.030, 1.275), (0.012, 1.30)], 8)
p.lathe([(0.215, 0.16), (0.215, 0.20)], 18); D.put('post_body')
p = D.part('post_base', 'Post box base', '#3a3b3e', IRON, 'cast').note('우체통 받침.'); p.lathe([(0.235, -0.4), (0.235, 0.08), (0.215, 0.115)], 18); D.put('post_base')
p = D.part('post_slot', 'Letter slot', '#26272a', IRON, 'cast').note('편지 넣는 곳과 덮개, 앞 문의 테.'); p.box(-0.105, 0.105, -0.226, -0.15, 0.845, 0.885); D.put('post_slot')
p = D.part('post_trim', 'Post box trim', '#e9d9b4', '"Brass" (density: 8500 kg/m3)', 'cast').note('글자 없는 안내판, 덮개, 문고리.')
p.box(-0.125, 0.125, -0.238, -0.16, 0.89, 0.915); p.box(-0.10, 0.10, -0.222, -0.17, 0.62, 0.78); p.prism(ngon(0.018, 6, 0, 0.10, 0.42), 'xz', 0.20, 0.03); D.put('post_trim')
p = D.part('post_door', 'Post box door', '#d3423a', IRON, 'cast').note('편지를 꺼내는 문.'); p.box(-0.135, 0.135, -0.217, -0.12, 0.26, 0.57, chamfer=0.008, edges='front'); D.put('post_door')
D.save()
