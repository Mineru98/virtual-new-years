"""해안 열차 한 량(안팎), 선로 한 토막, 간이역, 철길 자전거를 3D Builds 파일로 쓴다. 앞이 -Y, 바다 쪽 큰 창이 +X, 문과 승강장 쪽이 -X."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../plane'))
from vkit import *
D = Design(sys.argv[1], '새해 해안 열차', '크림색과 청록색의 옛날 느낌 열차. 바다 쪽 창은 크게 뚫려 있다.')
D.group('train')
FL, BODY = 0.70, 4.55
OUT = [(1.38, 0.42), (1.450, 0.58), (1.450, 1.27), (1.446, 2.62), (1.40, 2.82), (1.17, 3.03), (0.72, 3.15), (0.30, 3.20)]
INN = [(1.34, FL), (1.340, 1.24), (1.337, 2.60), (1.28, 2.75), (1.05, 2.89), (0.62, 2.98), (0.26, 3.01)]
sym = lambda p: [[x, z] for x, z in p] + [[-x, z] for x, z in reversed(p)]
WIN = [-3.0, -1.0, 1.0, 3.0]
b = D.part('shell', 'Car body', '#f3ead6', STEEL, 'form then weld then coat').note('차체: 아래는 청록, 위는 크림색. 바다 쪽(+X)에 큰 창 구멍 넷, 문 쪽(-X)에 문 하나와 창 넷이 뚫려 있다.')
b.prism(sym(OUT), 'xz', -BODY, 2 * BODY, holes=f'polygon({pts(sym(INN))})')
b.raw('  sketch sea_plan on yz(' + n(1.8) + ') {\n' + '\n'.join(f'    w{i} = polygon({pts(pill(1.76, 1.22, 3, y, 1.96, 0.14))})' for i, y in enumerate(WIN)) + '\n    outline = w0 + w1 + w2 + w3\n  }\n' + f'  sea_windows = cut(sea_plan, depth: {n(1.0)})')
LAND = [-2.95, -1.52, 1.52, 2.95]
b.raw('  sketch land_plan on yz(' + n(-0.9) + ') {\n' + '\n'.join(f'    l{i} = polygon({pts(pill(1.12, 1.02, 3, y, 2.00, 0.12))})' for i, y in enumerate(LAND)) + f'\n    doorway = polygon({pts([[-0.58, FL], [0.58, FL], [0.58, 2.58], [0.50, 2.66], [-0.50, 2.66], [-0.58, 2.58]])})\n    outline = l0 + l1 + l2 + l3 + doorway\n  }}\n  land_windows = cut(land_plan, depth: {n(1.0)})')
D.put('shell')
def frames(name, x0, w, cols, W_, H_, z, ys, title, note):
    p = D.part(name, title, '#aab0b4', ALU, 'form').note(note)
    for y in ys: p.prism(pill(W_ + 0.10, H_ + 0.10, 3, y, z, 0.18), 'yz', x0, w, holes=f'polygon({pts(pill(W_ - 0.03, H_ - 0.03, 3, y, z, 0.13))})')
    return p
D.put(frames('sea_frame', 1.325, 0.140, 1, 1.76, 1.22, 1.96, WIN, 'Sea window frames', '바다 쪽 창 테.')); D.put(frames('land_frame', -1.465, 0.140, 1, 1.12, 1.02, 2.00, LAND, 'Window frames', '문 쪽 창 테.'))
b = D.part('sea_bar', 'Window bars', '#aab0b4', ALU, 'form').note('바다 쪽 창 위의 가는 가로대: 위 칸은 여닫는 창처럼 보인다.')
for y in WIN: b.box(1.375, 1.415, y - 0.90, y + 0.90, 2.335, 2.365)
D.put('sea_bar')
b = D.part('belt', 'Belt line', '#e4702f', ALU, 'form then coat').note('차체를 두르는 주황 줄과 지붕 빗물 띠.')
for x0, x1 in ((1.44, 1.462), (-1.462, -1.44)): b.box(x0, x1, -BODY, BODY, 1.25, 1.295)
b.cutbox(-1.6, -1.3, -0.62, 0.62, 1.2, 1.35); D.put('belt')
b = D.part('gutter', 'Rain gutter', '#8f979b', ALU, 'form').note('지붕 아래 빗물 띠.')
for s in (-1, 1): a, c = sorted((s * 1.405, s * 1.455)); b.box(a, c, -BODY, BODY, 2.795, 2.83)
D.put('gutter')
# 앞뒤 머리
def inset_(p, d): return [[x - d * (1 if x > 0 else -1) * min(1, abs(x) / 1.2), z - (d * 0.6 if z > 2.7 else 0) + (d * 0.3 if z < 0.5 else 0)] for x, z in p]
S = sym(OUT); at = lambda poly, y: [[x, y, z] for x, z in poly]
FW = [pill(0.74, 0.86, 2, -0.80, 2.03, 0.10), pill(0.72, 0.86, 2, 0, 2.03, 0.10), pill(0.74, 0.86, 2, 0.80, 2.03, 0.10)]
for name, half_ in (('front_up', 'below'), ('front_low', 'above')):
    b = D.part(name, 'Cab end', '#f3ead6', STEEL, 'form then weld then coat').note('둥글린 앞머리의 위쪽(크림)과 아래쪽(청록). 앞창 세 장이 뚫려 있다. 앞뒤에 똑같이 쓴다.')
    skin(b, [at(S, -BODY + 0.01), at(S, -4.72), at(inset_(S, 0.07), -4.92), at(inset_(S, 0.20), -5.03)], (0, -1, 0))
    b.raw(f'  sketch cab_plan on xz({n(4.88)}) {{ outline = polygon({pts([[x * 0.985, z if z < 0.8 else z - 0.02] for x, z in sym(INN)])}) }}\n  cab = cut(cab_plan, depth: {n(0.6)})')
    b.raw('  sketch front_windows on xz(' + n(5.3) + ') {\n' + '\n'.join(f'    f{i} = polygon({pts(q)})' for i, q in enumerate(FW)) + f'\n    outline = f0 + f1 + f2\n  }}\n  windshield = cut(front_windows, depth: {n(0.6)})')
    b.raw(f'  part_line = cut({half_}: xy({n(1.272)}))'); D.put(name); D.turn(name, (0, 0, 0), 180)
b = D.part('front_trim', 'Front window trim', '#aab0b4', ALU, 'form').note('앞창 테.')
for q, c in zip(FW, (-0.80, 0, 0.80)): b.prism(pill(0.82, 0.94, 2, c, 2.03, 0.14), 'xz', 4.99, 0.055, holes=f'polygon({pts(pill(0.71, 0.83, 2, c, 2.03, 0.09))})')
D.put('front_trim'); D.turn('front_trim', (0, 0, 0), 180)
b = D.part('chevron', 'Front chevron', '#f3ead6', ALU, 'form then coat').note('앞머리의 크림색 화살 무늬와 주황 줄.')
b.prism([[-1.18, 1.22], [0, 0.86], [1.18, 1.22], [1.18, 1.04], [0, 0.64], [-1.18, 1.04]], 'xz', 5.0, 0.042); D.put('chevron'); D.turn('chevron', (0, 0, 0), 180)
b = D.part('front_belt', 'Front belt', '#e4702f', ALU, 'form then coat').note('앞머리의 주황 줄.'); ob = [(1.462, -4.5), (1.460, -4.72), (1.390, -4.93), (1.262, -5.043)]; ib = [(1.41, -4.5), (1.41, -4.70), (1.33, -4.88), (1.22, -4.99)]
b.prism([[-x, y] for x, y in ob] + [[x, y] for x, y in reversed(ob)] + [[x, y] for x, y in ib] + [[-x, y] for x, y in reversed(ib)], 'xy', 1.25, 0.045); D.put('front_belt'); D.turn('front_belt', (0, 0, 0), 180)
b = D.part('dest', 'Blank destination plate', '#1b2733', GLASS, 'cut').note('글자 없는 행선판.'); b.box(-0.62, 0.62, -5.03, -4.9, 2.63, 2.83, chamfer=0.012, edges='front'); D.put('dest'); D.turn('dest', (0, 0, 0), 180)
b = D.part('lamp_case', 'Headlamp rings', '#cfd3d5', ALU, 'spin').note('등 테.')
for x in (-0.92, 0.92): frame2(b, ngon(0.165, 12, 0, x, 1.02), ngon(0.115, 12, 0, x, 1.02), 'xz', 4.98, 0.11)
D.put('lamp_case'); D.turn('lamp_case', (0, 0, 0), 180)
b = D.part('head_lamp', 'Headlamps', '#fff1cf', GLASS, 'mold').note('앞등: 밤에 빛난다.')
for x in (-0.92, 0.92): b.prism(ngon(0.125, 12, 0, x, 1.02), 'xz', 4.98, 0.085)
D.put('head_lamp')
b = D.part('tail_lamp', 'Tail lamps', '#d2342a', GLASS, 'mold').note('뒷등.')
for x in (-0.92, 0.92): b.prism(ngon(0.125, 12, 0, x, 1.02), 'xz', 4.98, 0.085)
D.turn('tail_lamp', (0, 0, 0), 180)
b = D.part('bumper', 'Bumper', '#3a4046', STEEL, 'cut then weld').note('앞 아래 연결기와 배장기.'); b.box(-1.05, 1.05, -5.06, -4.7, 0.40, 0.52); b.box(-0.12, 0.12, -5.20, -4.9, 0.44, 0.60, chamfer=0.02); b.prism([[-5.02, 0.42], [-5.12, 0.26], [-4.95, 0.26], [-4.85, 0.42]], 'yz', -0.95, 1.9); D.put('bumper'); D.turn('bumper', (0, 0, 0), 180)
b = D.part('roof_box', 'Roof units', '#c9c4b6', ALU, 'form').note('지붕 위 환기 장치.')
for y in (-2.4, 0.2, 2.8): b.box(-0.42, 0.42, y - 0.55, y + 0.55, 3.12, 3.34, chamfer=0.05)
D.put('roof_box')
# 바퀴
b = D.part('bogie', 'Bogie frame', '#3a4046', STEEL, 'cast then weld').note('바퀴 틀.')
for y in (-3.05, 3.05):
    for x in (-0.80, 0.72): b.box(x, x + 0.08, y - 1.1, y + 1.1, 0.36, 0.52)
    b.box(-0.8, 0.8, y - 0.16, y + 0.16, 0.38, 0.54)
b.box(-1.0, 1.0, -1.3, 1.3, 0.26, 0.44); D.put('bogie')
b = D.part('wheel', 'Train wheel', '#6d7276', STEEL, 'forge then turn').note('쇠바퀴: 반지름 0.21, 선로 위(0.22)를 구른다. 축은 X.'); b.lathe([(0.238, -0.065), (0.238, -0.040), (0.21, -0.032), (0.21, 0.050), (0.165, 0.058)], 14); b.lathe([(0.07, 0.05), (0.06, 0.085)], 8)
for y in (-3.05, 3.05):
    for dy in (-0.80, 0.80):
        for s in (-1, 1): D.put('wheel', (s * 0.61, y + dy, 0.43), (s, 0, 0), (0, 1, 0))
# 안쪽
b = D.part('floor_strip', 'Aisle floor', '#7fa09a', '"Linoleum" (density: 1200 kg/m3)', 'cut').note('통로의 회녹색 깔개.'); b.box(-1.28, -0.38, -3.92, 3.92, FL - 0.01, FL + 0.006); D.put('floor_strip')
b = D.part('step', 'Door step', '#cfd3d5', ALU, 'cut').note('문 앞 발판: 승강장(0.55)과 바닥(0.70) 사이.'); b.box(-1.60, -1.40, -0.60, 0.60, 0.58, 0.63, chamfer=0.008); b.box(-1.46, -1.33, -0.58, 0.58, FL - 0.02, FL + 0.010); D.put('step')
b = D.part('door_leaf', 'Folded doors', '#4e8f8b', ALU, 'form then coat').note('안으로 접힌 문 두 짝: 유리 칸은 뚫려 있다.')
for y in (-0.60, 0.565): b.prism([[-1.33, FL + 0.03], [-0.98, FL + 0.03], [-0.98, 2.60], [-1.33, 2.60]], 'xz', -y - 0.035, 0.035, holes=f'polygon({pts(pill(0.21, 0.92, 2, -1.155, 2.0, 0.05))})')
D.put('door_leaf')
b = D.part('door_frame', 'Door frame', '#4e8f8b', ALU, 'form then coat').note('문틀.'); b.prism([[-0.66, FL - 0.04], [0.66, FL - 0.04], [0.66, 2.64], [0.55, 2.74], [-0.55, 2.74], [-0.66, 2.64]], 'yz', -1.468, 0.05, holes=f'polygon({pts([[-0.58, FL], [0.58, FL], [0.58, 2.58], [0.50, 2.66], [-0.50, 2.66], [-0.58, 2.58]])})'); D.put('door_frame')
b = D.part('shelf', 'Window shelf', '#a87648', WOOD, 'saw then grind').note('바다 쪽 창 밑의 긴 나무 선반: 윗면이 바닥에서 0.62.'); b.box(1.04, 1.345, -3.9, 3.9, 1.285, 1.325, chamfer=0.010)
for y in (-3.8, -2.0, 0, 2.0, 3.8): b.prism([[1.335, 1.06], [1.335, 1.285], [1.10, 1.285]], 'xz', -y - 0.02, 0.04)
D.put('shelf')
b = D.part('wainscot', 'Wall boards', '#b98a5c', WOOD, 'saw then grind').note('창 밑 벽의 나무 널.')
for x0, x1 in ((1.322, 1.342), (-1.342, -1.322)): b.box(x0, x1, -3.96, 3.96, FL, 1.27)
b.cutbox(-1.4, -1.3, -0.60, 0.60, 0.6, 1.4); D.put('wainscot')
b = D.part('heater', 'Heater', '#8f979b', STEEL, 'bend').note('벽 밑의 난방기 덮개.'); b.box(1.22, 1.33, -3.8, 3.8, FL + 0.04, FL + 0.20, chamfer=0.015, edges='left'); D.put('heater')
# 의자: 앞(-Y)을 보게 만들고 +X를 보도록 돌린다. 원점은 두 자리 가운데의 바닥.
C2 = [(0.25, 0.27), (-0.20, 0.27), (-0.255, 0.30), (-0.265, 0.36), (-0.235, 0.41), (-0.10, 0.430), (0.10, 0.418), (0.25, 0.405)]
B2 = [(0.205, 0.40), (0.205, 0.55), (0.235, 0.78), (0.268, 0.93), (0.295, 0.985), (0.335, 0.985), (0.350, 0.93), (0.330, 0.70), (0.295, 0.40)]
b = D.part('bench_pad', 'Seat cushions', '#3f8782', FOAM, 'mold then sew').note('두 사람 의자의 쿠션: 자리 사이가 살짝 갈라진다. 앉는 높이 0.42.')
for x0, x1 in ((-0.66, -0.005), (0.005, 0.66)): soft(b, C2, x0, x1, 0.035, 0.12); soft(b, B2, x0, x1, 0.035, 0.12)
b2 = D.part('bench_wood', 'Bench frame', '#a87648', WOOD, 'saw then grind').note('의자의 나무 틀, 등판, 팔걸이.')
b2.prism([[0.300, 0.30], [0.345, 0.98], [0.372, 0.98], [0.330, 0.30]], 'yz', -0.67, 1.34); b2.box(-0.65, 0.65, -0.20, 0.30, 0.20, 0.285)
for x in (-0.72, 0.68):
    b2.prism([[-0.24, 0.0], [-0.24, 0.60], [-0.27, 0.62], [-0.26, 0.655], [0.30, 0.655], [0.345, 1.0], [0.385, 1.0], [0.33, 0.55], [0.33, 0.0], [0.26, 0.0], [0.26, 0.17], [-0.17, 0.17], [-0.17, 0.0]], 'yz', x, 0.04)
b3 = D.part('bench_piping', 'Head cloth', '#f4ead6', CLOTH, 'cut then sew').note('등받이 위의 흰 천.')
for cx in (-0.332, 0.332): soft(b3, [(0.240, 0.84), (0.262, 0.93), (0.292, 0.995), (0.340, 0.995), (0.380, 0.98), (0.375, 0.84)], cx - 0.20, cx + 0.20, 0.01, 0.03)
SX = 0.12
for y in WIN:
    for k in ('bench_pad', 'bench_wood', 'bench_piping'): D.turn(k, (SX, y, FL), 90)
# 커튼, 벽등, 손잡이, 짐 선반
b = D.part('curtain', 'Curtains', '#f0b06a', CLOTH, 'cut then sew').note('창 사이에 묶어 둔 살구색 커튼.')
fold = lambda x, w: [[x + (0.018 if i % 2 else -0.012), -w + 2 * w * i / 6] for i in range(7)]
def cloth(z0, w0, z1, w1): return [[[x, y, z] for x, y in fold(1.285, w)] + [[x + 0.02, y, z] for x, y in reversed(fold(1.285, w))] for z, w in ((z0, w0), (z1, w1))]
skin(b, cloth(1.40, 0.10, 1.72, 0.055), (0, 0, 1)); skin(b, cloth(1.72, 0.055, 2.62, 0.125), (0, 0, 1))
for y in (-2.0, 0.0, 2.0): D.put('curtain', (0, y, 0))
b2 = D.part('curtain_rod', 'Curtain rod', '#d8b45c', '"Brass" (density: 8500 kg/m3)', 'turn').note('커튼 봉과 묶는 끈.'); b2.beam([1.285, -3.9, 2.63], [1.285, 3.9, 2.63], ngon(0.012, 5))
for y in (-2.0, 0.0, 2.0): b2.box(1.262, 1.325, y - 0.062, y + 0.062, 1.705, 1.735)
D.put('curtain_rod')
b = D.part('grab', 'Grab rail', '#d8b45c', '"Brass" (density: 8500 kg/m3)', 'turn then "polishing"').note('통로 위의 놋쇠 봉과 짐 선반 봉.'); b.beam([-0.62, -3.95, 2.58], [-0.62, 3.95, 2.58], ngon(0.016, 6))
for y in (-3.4, -1.13, 1.13, 3.4): b.box(-0.63, -0.61, y - 0.01, y + 0.01, 2.58, 2.99)
for sy in ((-3.8, -0.75), (0.75, 3.8)):
    for x, z in ((-1.02, 2.60), (-1.14, 2.585), (-1.26, 2.575)): b.beam([x, sy[0], z], [x, sy[1], z], SQ(0.010))
    for y in (sy[0] + 0.1, sum(sy) / 2, sy[1] - 0.1): b.prism([[-1.34, 2.50], [-1.34, 2.58], [-1.0, 2.625], [-1.0, 2.605]], 'xz', -y - 0.01, 0.02)
D.put('grab')
b = D.part('strap', 'Hand straps', '#a87648', '"Leather" (density: 900 kg/m3)', 'cut then sew').note('가죽 끈 손잡이.'); b.box(-0.014, 0.014, -0.004, 0.004, -0.20, 0.0); b.prism(ngon(0.062, 8, math.pi / 8, 0, -0.25), 'xz', -0.007, 0.014, holes=f'polygon({pts(ngon(0.044, 8, math.pi / 8, 0, -0.25))})')
for i in range(8): D.turn('strap', (-0.62, -3.0 + 0.86 * i, 2.575), 90)
b = D.part('ceiling_lamp', 'Ceiling lamps', '#fff0cf', GLASS, 'mold').note('천장의 둥근 등: 은은하게 빛난다.'); b.lathe([(0.06, -0.12), (0.13, -0.09), (0.15, -0.03), (0.15, 0.03)], 10)
b2 = D.part('ceiling_ring', 'Lamp rings', '#d8b45c', '"Brass" (density: 8500 kg/m3)', 'spin').note('천장 등 테.'); b2.lathe([(0.175, -0.02), (0.175, 0.03)], 10)
for y in WIN: D.put('ceiling_lamp', (0.15, y, 2.985)); D.put('ceiling_ring', (0.15, y, 2.99))
b = D.part('cab_wall', 'Cab wall', '#f1e4c8', WOOD, 'saw then coat').note('객실 앞뒤의 칸막이: 유리 칸이 뚫려 있어 앞이 보인다.')
hole2 = lambda c, w, z0, z1: f'polygon({pts(pill(w, z1 - z0, 2, c, (z0 + z1) / 2, 0.06))})'
b.prism([[x * 0.998, z] for x, z in sym(INN)], 'xz', 3.96, 0.05, holes=f'({hole2(-0.80, 0.78, 1.62, 2.50)} + {hole2(0.80, 0.78, 1.62, 2.50)} + {hole2(0, 0.46, 1.62, 2.50)})'); D.put('cab_wall'); D.turn('cab_wall', (0, 0, 0), 180)
b = D.part('cab_boards', 'Cab wall boards', '#b98a5c', WOOD, 'saw then grind').note('칸막이 아래 나무 널과 가운데 문.')
b.box(-1.32, -0.37, -3.965, -3.94, FL, 1.50); b.box(0.37, 1.32, -3.965, -3.94, FL, 1.50); b.box(-0.33, 0.33, -3.968, -3.935, FL, 1.50, chamfer=0.01, edges='back'); b.box(-0.27, -0.23, -3.94, -3.90, 1.52, 1.60); D.put('cab_boards'); D.turn('cab_boards', (0, 0, 0), 180)
b = D.part('console', 'Driver desk', '#4e8f8b', STEEL, 'bend then coat').note('운전대와 둥근 손잡이.'); b.prism([[-4.86, FL], [-4.86, 1.52], [-4.55, 1.44], [-4.50, 1.36], [-4.55, FL]], 'yz', -1.2, 2.4); b.lathe([(0.05, 1.44), (0.045, 1.55), (0.06, 1.58)], 7, (0.55, -4.62, 0)); D.put('console'); D.turn('console', (0, 0, 0), 180)
b = D.part('poster', 'Blank frames', '#fbf6ea', PAPER, 'cut').note('벽의 빈 액자 두 개.')
for y in (-0.80, 0.80): b.box(-1.338, -1.318, y - 0.13, y + 0.13, 1.75, 2.15)
D.put('poster')

# ───── 선로 ─────
D.group('rail', (6, 0, 0))
b = D.part('ballast', 'Ballast', '#8d8478', STONE, '"crushing"').note('자갈 바닥 4 m 한 토막.'); b.prism([[-1.45, -0.25], [-1.02, 0.09], [1.02, 0.09], [1.45, -0.25]], 'xz', -2.0, 4.0); D.put('ballast')
b = D.part('sleeper', 'Sleepers', '#6e5139', '"Oak" (density: 720 kg/m3)', 'saw').note('침목.')
for i in range(7): y = -2.0 + 4.0 * (i + 0.5) / 7; b.box(-0.98, 0.98, y - 0.11, y + 0.11, 0.0, 0.125)
D.put('sleeper')
b = D.part('rail_bar', 'Rails', '#8a8078', STEEL, '"rolling"').note('선로 두 줄: 가운데 간격 1.20, 윗면 0.22.')
PR = [[-0.06, 0.12], [0.06, 0.12], [0.014, 0.145], [0.014, 0.185], [0.034, 0.195], [0.034, 0.22], [-0.034, 0.22], [-0.034, 0.195], [-0.014, 0.185], [-0.014, 0.145]]
for x in (-0.60, 0.60): b.prism([[x + a, z] for a, z in PR], 'xz', -2.0, 4.0)
D.put('rail_bar')
b = D.part('spike', 'Rail clips', '#4a4038', STEEL, 'forge').note('선로를 잡는 못.')
for i in range(7):
    y = -2.0 + 4.0 * (i + 0.5) / 7
    for x in (-0.60, 0.60): b.box(x - 0.085, x + 0.085, y - 0.03, y + 0.03, 0.12, 0.14)
D.put('spike')

# ───── 간이역 ─────
D.group('station', (16, 0, 0))
PH = 0.55
b = D.part('plat', 'Platform', '#b9ae9e', STONE, 'cast').note('승강장 12 x 3: 윗면 0.55, 앞(-Y)이 선로 쪽. 땅 아래로 0.4.'); b.box(-6.0, 6.0, -1.5, 1.5, -0.4, PH - 0.06); D.put('plat')
b = D.part('plat_top', 'Platform paving', '#cfc5b4', STONE, 'cut').note('승강장 바닥 돌.'); b.box(-6.03, 6.03, -1.53, 1.53, PH - 0.06, PH, chamfer=0.01); D.put('plat_top')
b = D.part('plat_edge', 'Platform edge', '#f0b04a', STONE, 'cast then coat').note('선로 쪽 노란 줄.'); b.box(-5.95, 5.95, -1.22, -1.10, PH - 0.01, PH + 0.006); D.put('plat_edge')
b = D.part('plat_steps', 'Side steps', '#b9ae9e', STONE, 'cast').note('왼쪽 끝(-X)의 계단 세 단.')
for i in range(2): b.box(-6.0 - 0.32 * (2 - i), -5.95, -0.8, 0.9, -0.4, PH * (i + 1) / 3)
D.put('plat_steps')
b = D.part('post', 'Shelter posts', '#7d5a3d', WOOD, 'saw then grind').note('지붕 기둥과 들보, 버팀목.')
PX = (-2.9, 0, 2.9)
for x in PX:
    for y in (-0.35, 1.18): b.box(x - 0.07, x + 0.07, y - 0.07, y + 0.07, PH - 0.02, 2.80); b.box(x - 0.10, x + 0.10, y - 0.10, y + 0.10, PH, PH + 0.14)
    b.box(x - 0.05, x + 0.05, -0.75, 1.40, 2.72, 2.84)
for y in (-0.35, 1.18):
    b.box(-3.4, 3.4, y - 0.06, y + 0.06, 2.82, 2.96)
    for x in PX:
        for s in (-1, 1):
            if abs(x + s * 0.5) < 3.4: b.beam([x + s * 0.05, y, 2.35], [x + s * 0.50, y, 2.82], SQ(0.035), up=(0, 1, 0))
D.put('post')
b = D.part('roof', 'Shelter roof', '#4e8f8b', ALU, 'form then coat').note('청록색 박공 지붕.')
Y0, YM, Y1 = -0.98, 0.42, 1.62
b.prism([[Y0, 2.90], [YM, 3.52], [Y1, 2.98], [Y1, 2.91], [YM, 3.44], [Y0, 2.83]], 'yz', -3.75, 7.5); D.put('roof')
b = D.part('roof_seam', 'Roof seams', '#3f7a77', ALU, 'bend').note('지붕 세로 이음매와 용마루.')
for i in range(16): x = -3.75 + 0.5 * i; b.prism([[Y0 - 0.005, 2.925], [YM, 3.55], [Y1 + 0.005, 3.005], [Y1 + 0.005, 2.97], [YM, 3.51], [Y0 - 0.005, 2.89]], 'yz', x - 0.015, 0.03)
b.prism([[YM - 0.13, 3.47], [YM, 3.57], [YM + 0.13, 3.49]], 'yz', -3.78, 7.56); D.put('roof_seam')
b = D.part('fascia', 'Roof edge boards', '#f3ead6', WOOD, 'saw then coat').note('지붕 끝의 크림색 널: 앞 처마는 톱니 무늬.')
teeth = [[-3.75, 2.86]] + [q for i in range(25) for q in ([-3.75 + 0.30 * i, 2.70], [-3.60 + 0.30 * i, 2.62])] + [[3.75, 2.70], [3.75, 2.86]]
b.prism(teeth, 'xz', -Y0 - 0.005, 0.025)
for x in (-3.78, 3.75): b.prism([[Y0, 2.80], [YM, 3.42], [Y1, 2.88], [Y1, 3.0], [YM, 3.54], [Y0, 2.92]], 'yz', x, 0.03)
D.put('fascia')
b = D.part('back_wall', 'Back boards', '#f1e4c8', WOOD, 'saw then coat').note('뒷벽 널: 가운데 두 칸에 창이 뚫려 있다.')
b.prism([[-2.83, PH + 0.08], [2.83, PH + 0.08], [2.83, 2.45], [-2.83, 2.45]], 'xz', -1.20, 0.04, holes=f'({hole2(-1.45, 1.6, 1.50, 2.25)} + {hole2(1.45, 1.6, 1.50, 2.25)})'); D.put('back_wall')
b = D.part('back_low', 'Lower boards', '#4e8f8b', WOOD, 'saw then coat').note('뒷벽 아래 청록 널과 창틀.')
for i in range(20): b.box(-2.83 + 0.283 * i, -2.83 + 0.283 * i + 0.272, 1.135, 1.17, PH + 0.08, 1.38)
b.box(-2.85, 2.85, 1.12, 1.25, 1.38, 1.44); b.box(-1.47, -1.43, 1.15, 1.21, 1.48, 2.27); b.box(1.43, 1.47, 1.15, 1.21, 1.48, 2.27); D.put('back_low')
b = D.part('bench', 'Platform bench', '#b98a5c', WOOD, 'saw then grind').note('나무 의자 둘: 앉는 높이 0.42, 선로를 바라본다.')
for cx in (-1.45, 1.45):
    for i in range(4): b.box(cx - 0.95, cx + 0.95, 0.52 + 0.115 * i, 0.52 + 0.115 * i + 0.10, PH + 0.385, PH + 0.42)
    for i in range(2): b.box(cx - 0.95, cx + 0.95, 1.0, 1.035, PH + 0.58 + 0.15 * i, PH + 0.70 + 0.15 * i)
D.put('bench')
b = D.part('bench_leg', 'Bench legs', '#3a4046', IRON, 'cast').note('의자 다리.')
for cx in (-1.45, 1.45):
    for x in (cx - 0.8, cx + 0.8): b.prism([[0.55, PH], [0.55, PH + 0.385], [0.98, PH + 0.385], [1.02, PH + 0.86], [1.06, PH + 0.86], [1.04, PH], [0.98, PH], [0.96, PH + 0.32], [0.61, PH + 0.32], [0.61, PH]], 'yz', x - 0.025, 0.05)
D.put('bench_leg')
b = D.part('name_board', 'Blank station sign', '#fbf6ea', WOOD, 'saw then coat').note('빈 역 이름판: 1.7 x 0.6.'); b.box(3.95, 5.65, 0.30, 0.36, 1.62, 2.22, chamfer=0.012, edges='front'); D.put('name_board')
b = D.part('name_band', 'Sign band', '#4e8f8b', WOOD, 'saw then coat').note('이름판의 청록 띠와 기둥.'); b.box(3.95, 5.65, 0.285, 0.365, 1.66, 1.75)
for x in (4.0, 5.6): b.box(x - 0.05, x + 0.05, 0.28, 0.38, PH, 2.34, chamfer=0.015)
D.put('name_band')
b = D.part('lamp_post', 'Platform lamps', '#2f4f50', IRON, 'cast').note('승강장 등 기둥.')
LX = (-5.2, 3.45 + 2.2)
for x in (-5.2,): b.lathe([(0.10, PH), (0.08, PH + 0.18), (0.04, PH + 0.30), (0.035, PH + 2.25), (0.05, PH + 2.30)], 8, (x, 0.5, 0)); b.box(x - 0.30, x + 0.30, 0.485, 0.515, PH + 2.24, PH + 2.27)
D.put('lamp_post')
b = D.part('lamp_glass', 'Lamps', '#ffe2a8', GLASS, 'mold').note('등: 밤에 빛난다.'); b.lathe([(0.05, -0.24), (0.10, -0.18), (0.10, -0.08), (0.03, -0.01)], 8)
for x in (-5.5, -4.9): D.put('lamp_glass', (x, 0.5, PH + 2.25))
for x in (-1.45, 1.45): D.put('lamp_glass', (x, 0.42, 2.83))
b = D.part('fence', 'Back fence', '#7d5a3d', WOOD, 'saw then coat').note('승강장 뒤 울타리.')
for x0, x1 in ((-5.95, -3.1), (3.1, 5.95)):
    for z in (PH + 0.30, PH + 0.62): b.box(x0, x1, 1.36, 1.40, z, z + 0.08)
    for i in range(4): x = lerp(x0 + 0.05, x1 - 0.05, i / 3); b.box(x - 0.045, x + 0.045, 1.35, 1.44, PH - 0.02, PH + 0.80, chamfer=0.015)
D.put('fence')
b = D.part('pot', 'Flower box', '#a87648', WOOD, 'saw').note('꽃 상자.'); b.box(-4.5, -3.5, 0.95, 1.28, PH, PH + 0.30, chamfer=0.015); D.put('pot')
b = D.part('bush', 'Camellia bush', '#4f7a48', '"Leaves" (density: 200 kg/m3)', '"growing"').note('동백 덤불.'); b.lathe([(0.10, 0.0), (0.19, 0.10), (0.17, 0.26), (0.07, 0.36)], 7)
for k in range(3): D.turn('bush', (-4.32 + 0.32 * k, 1.11, PH + 0.26), 40 * k)
b = D.part('bloom', 'Camellias', '#d2413c', '"Flower" (density: 200 kg/m3)', '"growing"').note('동백꽃.')
for x, y, z in ((-4.38, 0.95, 0.42), (-4.22, 0.98, 0.52), (-4.02, 0.93, 0.44), (-3.92, 1.0, 0.55), (-3.70, 0.94, 0.45), (-3.62, 1.02, 0.56)): b.lathe([(0.015, 0), (0.045, 0.022), (0.02, 0.045)], 6, (x, y, PH + z - 0.02))
D.put('bloom')

# ───── 철길 자전거 ─────
D.group('bike', (28, 0, 0))
b = D.part('bike_frame', 'Rail bike frame', '#4e8f8b', STEEL, 'cut then weld then coat').note('철길 자전거의 틀: 네 바퀴 위의 네모 틀과 의자 기둥.')
for x in (-0.60, 0.60): b.box(x - 0.035, x + 0.035, -0.95, 0.85, 0.42, 0.49)
for y in (-0.92, -0.10, 0.80): b.box(-0.60, 0.60, y - 0.03, y + 0.03, 0.42, 0.48)
for x in (-0.33, 0.33): b.box(x - 0.03, x + 0.03, -0.92, 0.45, 0.43, 0.48); b.beam([x, -0.62, 0.45], [x, -0.52, 0.98], ngon(0.024, 6), up=(0, 1, 0)); b.box(x - 0.03, x + 0.03, 0.20, 0.27, 0.46, 0.80)
D.put('bike_frame')
b = D.part('bike_floor', 'Foot boards', '#a87648', WOOD, 'saw then grind').note('발판: 윗면 0.50.')
for i in range(4): b.box(-0.56, 0.56, -0.30 + 0.17 * i, -0.30 + 0.17 * i + 0.15, 0.475, 0.50)
D.put('bike_floor')
b = D.part('bike_wheel', 'Rail wheels', '#6d7276', STEEL, 'forge then turn').note('쇠바퀴: 반지름 0.17, 선로 위를 구른다.'); b.lathe([(0.20, -0.05), (0.20, -0.03), (0.17, -0.02), (0.17, 0.05), (0.06, 0.052), (0.05, 0.075)], 12)
for y in (-0.70, 0.62):
    for s in (-1, 1): D.put('bike_wheel', (s * 0.61, y, 0.39), (s, 0, 0), (0, 1, 0))
b = D.part('bike_seat', 'Bike seats', '#e4702f', FOAM, 'mold then sew').note('나란한 두 의자: 앉는 면 0.87, 간격 0.66.')
S3 = [(0.22, 0.79), (-0.20, 0.79), (-0.235, 0.82), (-0.22, 0.865), (-0.05, 0.878), (0.22, 0.862)]; K3 = [(0.20, 0.88), (0.225, 1.08), (0.255, 1.28), (0.285, 1.32), (0.315, 1.30), (0.30, 1.10), (0.265, 0.88)]
for x in (-0.33, 0.33): soft(b, [(a + 0.10, c) for a, c in S3], x - 0.27, x + 0.27, 0.035, 0.12); soft(b, [(a + 0.10, c) for a, c in K3], x - 0.26, x + 0.26, 0.035, 0.12)
D.put('bike_seat')
b = D.part('bike_back', 'Seat rails', '#cfd3d5', STEEL, 'bend then weld').note('의자 등 뒤의 봉과 옆 난간.'); b.box(-0.58, 0.58, 0.39, 0.42, 1.02, 1.06)
for x in (-0.66, 0.66): b.sweep([[x, 0.42, 0.46], [x, 0.42, 1.12], [x, -0.12, 1.12], [x, -0.12, 0.46]], ngon(0.018, 5), up=(1, 0, 0))
D.put('bike_back')
b = D.part('handle', 'Handlebars', '#cfd3d5', STEEL, 'bend then weld').note('손잡이 봉 두 개.')
for x in (-0.33, 0.33): b.sweep([[x - 0.23, -0.38, 1.05], [x - 0.12, -0.53, 1.10], [x + 0.12, -0.53, 1.10], [x + 0.23, -0.38, 1.05]], ngon(0.015, 5))
D.put('handle')
b = D.part('grip', 'Grips', '#3a3330', RUBBER, 'mold').note('손잡이 고무.')
for x in (-0.33, 0.33):
    for s in (-1, 1): b.beam([x + s * 0.185, -0.442, 1.068], [x + s * 0.245, -0.36, 1.045], ngon(0.023, 6))
D.put('grip')
b = D.part('crank', 'Cranks', '#aab0b4', STEEL, 'forge').note('체인 덮개와 페달.')
for x in (-0.33, 0.33):
    b.prism(ngon(0.10, 10, 0, -0.42, 0.66), 'yz', x - 0.015, 0.03); b.box(x + 0.03, x + 0.045, -0.435, -0.405, 0.66, 0.80); b.box(x - 0.045, x - 0.03, -0.435, -0.405, 0.52, 0.66); b.box(x - 0.03, x + 0.03, -0.45, -0.39, 0.46, 0.67)
D.put('crank')
b = D.part('pedal', 'Pedals', '#3a3330', RUBBER, 'mold').note('페달.')
for x in (-0.33, 0.33): b.box(x + 0.045, x + 0.14, -0.46, -0.38, 0.785, 0.81); b.box(x - 0.14, x - 0.045, -0.46, -0.38, 0.51, 0.535)
D.put('pedal')
b = D.part('canopy_pole', 'Canopy poles', '#cfd3d5', STEEL, 'bend').note('차양 기둥.')
for x in (-0.62, 0.62): b.beam([x, 0.60, 0.46], [x, 0.55, 2.38], ngon(0.018, 5), up=(0, 1, 0)); b.beam([x, -0.86, 0.46], [x, -0.72, 2.36], ngon(0.018, 5), up=(0, 1, 0))
D.put('canopy_pole')
prof = [(-0.98, 2.30), (-0.70, 2.40), (-0.10, 2.45), (0.50, 2.41), (0.78, 2.32)]
for k, col in (('canopy_a', '#4e8f8b'), ('canopy_b', '#f4ead6')):
    b = D.part(k, 'Canopy', col, CLOTH, 'cut then sew').note('차양 천: 줄무늬 한 가지 색.')
    for i in range(0 if k == 'canopy_a' else 1, 7, 2): b.prism([[a, c] for a, c in prof] + [[a, c - 0.015] for a, c in reversed(prof)], 'yz', -0.77 + 0.22 * i, 0.22); b.box(-0.77 + 0.22 * i, -0.77 + 0.22 * i + 0.22, -0.985, -0.97, 2.16, 2.30)
    D.put(k)
b = D.part('bike_lamp', 'Front lamp', '#fff0cf', GLASS, 'mold').note('앞등.'); b.prism(ngon(0.07, 10, 0, 0, 0.62), 'xz', 0.99, 0.04); D.put('bike_lamp')
b = D.part('bike_lamp_case', 'Lamp case', '#d8b45c', '"Brass" (density: 8500 kg/m3)', 'spin').note('앞등 통과 종.'); b.prism(ngon(0.085, 10, 0, 0, 0.62), 'xz', 0.90, 0.11); b.box(-0.025, 0.025, -0.95, -0.90, 0.46, 0.62); D.put('bike_lamp_case')
b = D.part('basket', 'Basket', '#b98a5c', WOOD, '"weaving"').note('뒤쪽 바구니.'); b.box(-0.42, 0.42, 0.46, 0.82, 0.48, 0.72); b.cutbox(-0.39, 0.39, 0.49, 0.79, 0.52, 0.73); D.put('basket')
D.save()
