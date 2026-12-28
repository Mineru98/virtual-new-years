"""여객기 객실 안(객실, 기내식 카트, 쟁반, 창 덮개, 펼친 식탁)을 3D Builds 파일로 쓴다. 앞이 -Y."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../plane'))
from vkit import *
D = Design(sys.argv[1], '새해 여객기 객실', '안쪽 길이 8.4 m, 폭 3.4 m, 다섯 줄. 창은 뚫린 구멍이다.')
D.group('cabin')
L2 = 4.2
WALL = [(1.56, 0.0), (1.655, 0.20), (1.70, 0.56), (1.70, 0.90), (1.70, 1.46), (1.67, 1.64), (1.60, 1.82), (1.46, 2.02), (1.26, 2.165), (1.04, 2.255), (0.84, 2.305), (0.42, 2.35)]
def shell(grow): return [[x + grow * (1 if x > 1 else 0.3), z + (grow if z > 1.7 else -grow if z == 0 else 0)] for x, z in WALL] + [[-x - grow * (1 if x > 1 else 0.3), z + (grow if z > 1.7 else -grow if z == 0 else 0)] for x, z in reversed(WALL)]
ROWS = [-2.45, -1.20, 0.05, 1.30, 2.55]           # 앉는 사람 엉덩이의 y
WY = [y - 0.27 for y in ROWS]; WZ = 1.20           # 창 가운데
b = D.part('wall', 'Cabin wall', '#efe7d8', '"Honeycomb panel" (density: 300 kg/m3)', 'layup').note('둥근 객실 벽과 바닥. 세로로 둥근 창 구멍이 양쪽에 다섯 개씩 뚫려 있다.')
b.prism(shell(0.12), 'xz', -L2, 2 * L2, holes=f'polygon({pts(shell(0))})')
b.raw('  sketch window_plan on yz {\n' + '\n'.join(f'    w{i} = polygon({pts(pill(0.42, 0.55, 5, y, WZ))})' for i, y in enumerate(WY)) + '\n    outline = ' + ' + '.join(f'w{i}' for i in range(5)) + '\n  }\n  windows = cut(window_plan)')
D.put('wall')
def both(name, at=(0, 0, 0)): D.put(name, at); D.put(name, (-at[0], at[1], at[2]), mirror='yz')
b = D.part('window_trim', 'Window trim', '#fbf7ee', PLASTIC, 'thermoform').note('창 둘레의 둥근 테.')
rim = lambda w, h, x: [[x, y, z] for y, z in pill(w, h, 5, 0, 0)]
skin(b, [rim(0.53, 0.66, 1.672), rim(0.585, 0.715, 1.690), rim(0.60, 0.73, 1.72)], (1, 0, 0)); skin(b, [rim(0.445, 0.575, 1.671), rim(0.42, 0.55, 1.690), rim(0.42, 0.549, 1.721)], (1, 0, 0), cut=True)
for y in WY: both('window_trim', (0, y, WZ))
b = D.part('stripe', 'Wall stripe', '#e4702f', PLASTIC, 'cut').note('벽을 따라 가는 주황 띠와 바닥 굽도리.'); b.box(1.688, 1.71, -L2, L2, 0.60, 0.635); both('stripe')
b = D.part('skirting', 'Skirting', '#8f8a80', ALU, 'form').note('벽 아래 굽도리.'); b.prism([[1.50, 0.0], [1.60, 0.0], [1.655, 0.13], [1.625, 0.13]], 'xz', -L2, 2 * L2); both('skirting')
b = D.part('runner', 'Aisle carpet', '#5b6470', '"Carpet" (density: 400 kg/m3)', 'cut').note('통로 깔개.'); b.box(-0.30, 0.30, -L2, L2, -0.01, 0.006); D.put('runner')
b = D.part('path_light', 'Aisle lights', '#ffe0a0', GLASS, 'mold').note('통로 양옆의 가는 불빛.'); b.box(0.306, 0.322, -L2, L2, -0.01, 0.012); both('path_light')

# 짐칸
BIN = [[1.74, 1.66], [1.20, 1.685], [1.08, 1.72], [1.01, 1.80], [1.00, 1.92], [1.05, 2.03], [1.16, 2.10], [1.40, 2.13]]
b = D.part('bin', 'Overhead bin', '#f7f2e6', '"Honeycomb panel" (density: 300 kg/m3)', 'layup').note('머리 위 짐칸 한 칸.')
SEG = 2 * L2 / 6
skin(b, [[[x + (0.012 if e else 0), y, z] for x, z in BIN] for y, e in ((-SEG / 2 + 0.004, 1), (-SEG / 2 + 0.022, 0), (SEG / 2 - 0.022, 0), (SEG / 2 - 0.004, 1))], (0, 1, 0))
b2 = D.part('bin_handle', 'Bin handle', '#a9adb0', ALU, 'cast').note('짐칸 손잡이.'); b2.box(0.985, 1.02, -0.09, 0.09, 1.795, 1.835, chamfer=0.008, edges='left')
b3 = D.part('bin_rail', 'Bin rail', '#e4702f', ALU, 'form').note('짐칸 아래의 가는 주황 선.'); b3.box(1.055, 1.075, -L2, L2, 1.708, 1.722)
for i in range(6): y = -L2 + SEG * (i + 0.5); both('bin', (0, y, 0)); both('bin_handle', (0, y, 0))
both('bin_rail')
b = D.part('service', 'Service panel', '#d9d4c8', PLASTIC, 'thermoform').note('짐칸 밑의 바람구멍과 등 판.'); b.box(1.14, 1.60, -0.13, 0.13, 1.662, 1.692, chamfer=0.006, edges='bottom')
b = D.part('read_light', 'Reading light', '#fff0cf', GLASS, 'mold').note('독서등: 좌석마다 하나.'); b.lathe([(0.030, -0.012), (0.034, 0.012)], 8)
b = D.part('vent', 'Air vent', '#8d9296', PLASTIC, 'injection_mold').note('바람 나오는 구멍.'); b.lathe([(0.018, -0.016), (0.030, 0.010)], 8)
for y in ROWS:
    both('service', (0, y - 0.12, 0))
    for x in (1.24, 1.50): both('read_light', (x, y - 0.19, 1.662))
    for x in (1.33, 1.41): both('vent', (x, y - 0.10, 1.664))
b = D.part('ceiling_rib', 'Ceiling seam', '#d8cfbe', PLASTIC, 'thermoform').note('천장 판 사이의 이음새.'); b.prism([[0.84, 2.306], [0.42, 2.351], [-0.42, 2.351], [-0.84, 2.306], [-0.84, 2.296], [-0.42, 2.341], [0.42, 2.341], [0.84, 2.296]], 'xz', -0.012, 0.024)
for i in range(1, 6): D.put('ceiling_rib', (0, -L2 + SEG * i, 0))

# 좌석
BACK = [(0.215, 0.38), (0.205, 0.52), (0.225, 0.72), (0.262, 0.92), (0.285, 1.07), (0.310, 1.155), (0.350, 1.18), (0.392, 1.15), (0.402, 1.05), (0.385, 0.82), (0.350, 0.55), (0.330, 0.38)]
b = D.part('seat_back', 'Seat back', '#31506b', FOAM, 'mold then sew').note('등받이: 어깨와 허리를 받치는 완만한 곡선. 원점은 앉는 사람의 엉덩이 아래 바닥.'); soft(b, BACK, -0.285, 0.285, 0.035, 0.16, (-0.17, 0.17))
CUSH = [(0.26, 0.29), (-0.19, 0.29), (-0.245, 0.315), (-0.262, 0.36), (-0.235, 0.405), (-0.12, 0.428), (0.08, 0.420), (0.26, 0.405)]
b = D.part('seat_cushion', 'Seat cushion', '#31506b', FOAM, 'mold then sew').note('앉는 쿠션: 윗면 0.42.'); soft(b, CUSH, -0.285, 0.285, 0.03, 0.10, (-0.17, 0.17))
HEAD = [(0.247, 0.90), (0.258, 0.965), (0.275, 1.06), (0.300, 1.165), (0.350, 1.195), (0.400, 1.165), (0.415, 1.06), (0.407, 0.965), (0.40, 0.90)]
b = D.part('head_cover', 'Headrest cover', '#f4ead6', CLOTH, 'cut then sew').note('머리 받침 천.'); soft(b, HEAD, -0.185, 0.185, 0.012, 0.04)
b = D.part('seat_table', 'Folded table', '#d6d1c6', PLASTIC, 'injection_mold').note('등받이 뒤에 접힌 식탁과 걸쇠.'); b.prism([[0.358, 0.665], [0.388, 0.885], [0.420, 0.880], [0.392, 0.660]], 'yz', -0.20, 0.40); b.prism([[0.392, 0.885], [0.396, 0.915], [0.428, 0.912], [0.416, 0.87]], 'yz', -0.025, 0.05)
b = D.part('seat_pocket', 'Seat pocket', '#243c52', CLOTH, 'sew').note('등받이 주머니.'); b.prism([[0.332, 0.42], [0.350, 0.60], [0.392, 0.60], [0.385, 0.44]], 'yz', -0.20, 0.40)
b = D.part('magazine', 'Magazine', '#f0b25a', PAPER, 'fold').note('주머니에 꽂힌 잡지. 글자는 없다.'); b.prism([[0.358, 0.56], [0.364, 0.645], [0.378, 0.645], [0.372, 0.56]], 'yz', -0.13, 0.17)
ARM = [[-0.20, 0.585], [-0.215, 0.605], [-0.20, 0.625], [0.27, 0.635], [0.27, 0.590], [-0.02, 0.565], [-0.06, 0.38], [-0.13, 0.38], [-0.10, 0.57]]
b = D.part('arm', 'Armrest', '#8d8a86', PLASTIC, 'injection_mold').note('팔걸이.'); b.prism(ARM, 'yz', -0.024, 0.048)
b = D.part('seat_frame', 'Seat frame', '#a7acb0', ALU, 'machine').note('두 자리를 받치는 다리와 가로대.')
for x in (-0.36, 0.36): b.prism([[-0.16, 0.30], [0.24, 0.30], [0.30, 0.0], [0.24, 0.0], [0.16, 0.20], [-0.06, 0.20], [-0.14, 0.0], [-0.20, 0.0]], 'yz', x - 0.02, 0.04)
b.box(-0.60, 0.60, -0.12, -0.07, 0.25, 0.30); b.box(-0.60, 0.60, 0.15, 0.20, 0.25, 0.30)
SEAT = (0.66, 1.30)
for y in ROWS:
    for s in (1, -1):
        for x in SEAT:
            for k in ('seat_back', 'seat_cushion', 'head_cover', 'seat_table', 'seat_pocket', 'magazine'): D.put(k, (s * x, y, 0))
        for x in (0.345, 0.98, 1.612): D.put('arm', (s * x, y, 0))
        D.put('seat_frame', (s * 0.98, y, 0))

# 앞벽: 지도 화면
F = -L2
b = D.part('front_wall', 'Front bulkhead', '#efe7d8', '"Honeycomb panel" (density: 300 kg/m3)', 'layup').note('객실 앞을 막는 벽.'); b.prism(shell(0.02), 'xz', L2 - 0.02, 0.06); D.put('front_wall'); D.put('front_wall', (0, 2 * L2 + 0.02, 0))
b = D.part('wood_panel', 'Wood panels', '#a87648', WOOD, 'saw then grind').note('앞벽 아래쪽 나무 판과 양옆 옷장 문.')
for x0, x1 in ((-1.62, -0.56), (-0.54, 0.54), (0.56, 1.62)): b.box(x0, x1, F - 0.01, F + 0.045, 0.06, 0.80, chamfer=0.008, edges='back')
D.put('wood_panel')
b = D.part('wave_sand', 'Wave relief', '#f3bd68', PLASTIC, 'cut').note('앞벽의 새벽 바다 물결 장식.')
def wave(z, amp, ph): return [[x, z + amp * math.sin(x * 2.6 + ph)] for x in [-1.70 + 3.40 * i / 16 for i in range(17)]]
def band(up, lo): return up + list(reversed(lo))
b.prism(band(wave(1.02, 0.05, 0.3), wave(0.93, 0.05, 0.6)), 'xz', L2 - 0.055, 0.03); D.put('wave_sand')
b = D.part('wave_orange', 'Wave relief', '#e4702f', PLASTIC, 'cut').note('물결 장식 가운데 줄.'); b.prism(band(wave(0.94, 0.05, 0.6), wave(0.86, 0.045, 0.9)), 'xz', L2 - 0.055, 0.035); D.put('wave_orange')
b = D.part('wave_navy', 'Wave relief', '#23395d', PLASTIC, 'cut').note('물결 장식 아랫줄.'); b.prism(band(wave(0.87, 0.045, 0.9), [[x, 0.78] for x in [-1.70 + 3.40 * i / 16 for i in range(17)]]), 'xz', L2 - 0.06, 0.045); D.put('wave_navy')
SCZ = 1.63
b = D.part('screen_frame', 'Screen frame', '#d9d4c8', PLASTIC, 'injection_mold').note('지도 화면 틀.'); b.prism(pill(1.42, 0.87, 2, 0, SCZ, 0.05), 'xz', L2 - 0.085, 0.09, holes=f'polygon({pts(pill(1.30, 0.75, 2, 0, SCZ, 0.02))})'); D.put('screen_frame')
b = D.part('screen', 'Map screen', '#0c1420', GLASS, 'cut').note('지도 화면용 어두운 판 1.30 x 0.75. 그림은 게임에서 그린다.'); b.box(-0.655, 0.655, F + 0.02, F + 0.060, SCZ - 0.38, SCZ + 0.38); D.put('screen')

# 뒷벽: 화장실 문, 갤리, 옷장
R = L2
b = D.part('rear_door', 'Rear door', '#e9e2d2', '"Honeycomb panel" (density: 300 kg/m3)', 'layup').note('뒤쪽 가운데의 접이문.')
b.box(-0.36, -0.005, R - 0.05, R + 0.01, 0.03, 1.86, chamfer=0.01, edges='front'); b.box(0.005, 0.36, R - 0.05, R + 0.01, 0.03, 1.86, chamfer=0.01, edges='front'); D.put('rear_door')
b = D.part('rear_frame', 'Door frame', '#a7acb0', ALU, 'form').note('문틀과 손잡이.')
b.box(-0.42, -0.37, R - 0.07, R + 0.01, 0, 1.92); b.box(0.37, 0.42, R - 0.07, R + 0.01, 0, 1.92); b.box(-0.42, 0.42, R - 0.07, R + 0.01, 1.87, 1.93); b.box(-0.10, -0.06, R - 0.085, R - 0.04, 0.88, 1.08, chamfer=0.01, edges='front'); D.put('rear_frame')
b = D.part('door_light', 'Door sign light', '#8fe0b0', GLASS, 'mold').note('비었음을 알리는 작은 초록 등.'); b.box(-0.06, 0.06, R - 0.075, R - 0.03, 1.955, 2.0); D.put('door_light')
b = D.part('galley', 'Galley counter', '#c4c9cc', STEEL, 'bend then weld').note('기내식을 준비하는 조리대: 카트 문 두 칸.')
b.box(-1.70, -0.50, 3.42, R, 0.0, 0.92); D.put('galley')
b = D.part('galley_door', 'Galley doors', '#dfe2e3', STEEL, 'bend').note('조리대 문과 손잡이.')
for x in (-1.40, -1.02, -0.70): w = 0.17 if x != -0.70 else 0.12; b.box(x - w, x + w, 3.395, 3.43, 0.06, 0.80, chamfer=0.008, edges='front'); b.box(x - 0.07, x + 0.07, 3.37, 3.40, 0.70, 0.725)
for z in (0.08, 0.45): b.box(-0.51, -0.475, 3.50, 4.12, z, z + 0.33, chamfer=0.008, edges='right')
D.put('galley_door')
b = D.part('galley_top', 'Galley top', '#8b5f3c', WOOD, 'saw').note('조리대 윗판.'); b.box(-1.70, -0.47, 3.38, R, 0.92, 0.955, chamfer=0.008); D.put('galley_top')
b = D.part('coffee', 'Coffee pots', '#d4d7d9', STEEL, 'spin').note('커피 주전자 둘.')
for x in (-1.30, -1.05): b.lathe([(0.075, 0.955), (0.085, 1.02), (0.070, 1.12), (0.035, 1.15), (0.012, 1.17)], 10, (x, 3.80, 0)); b.sweep([[x + 0.07, 3.80, 1.10], [x + 0.13, 3.80, 1.08], [x + 0.12, 3.80, 0.99], [x + 0.08, 3.80, 0.98]], SQ(0.009), up=(0, 1, 0))
D.put('coffee')
b = D.part('galley_cup', 'Cups', '#f4f0e6', PAPER, 'fold').note('컵 묶음.')
for x, y, h in ((-0.80, 3.66, 0.16), (-0.70, 3.74, 0.11), (-0.80, 3.82, 0.20)): b.lathe([(0.030, 0.955), (0.040, 0.955 + h)], 8, (x, y, 0))
D.put('galley_cup')
b = D.part('closet', 'Closet', '#a87648', WOOD, 'saw then grind').note('뒤쪽 옷장.'); b.box(0.50, 1.70, 3.42, R, 0.0, 1.66); D.put('closet')
b = D.part('closet_door', 'Closet doors', '#b98a5c', WOOD, 'saw then grind').note('옷장 문과 손잡이.')
for x0, x1 in ((0.54, 1.06), (1.08, 1.62)): b.box(x0, x1, 3.395, 3.43, 0.06, 1.60, chamfer=0.01, edges='front')
b.box(0.465, 0.505, 3.48, 4.12, 0.06, 1.60, chamfer=0.01, edges='left'); D.put('closet_door')
b = D.part('closet_knob', 'Closet handles', '#cfd2d4', ALU, 'cast').note('옷장 손잡이.')
for x in (1.02, 1.12): b.box(x - 0.012, x + 0.012, 3.37, 3.40, 0.85, 1.05)
D.put('closet_knob')
b = D.part('blankets', 'Blankets', '#c85a44', '"Wool" (density: 200 kg/m3)', 'fold').note('옷장 위에 개어 둔 담요는 없고, 조리대 끝에 쌓은 담요 세 장.')
for i in range(3): b.box(-1.60 + 0.01 * i, -1.42 + 0.005 * i, 3.52, 3.80, 0.955 + 0.045 * i, 0.995 + 0.045 * i, chamfer=0.012)
D.put('blankets')

# 카트
D.group('cart', (6, 0, 0))
b = D.part('cart_body', 'Meal cart', '#dfe2e3', ALU, 'bend then "riveting"').note('기내식 카트: 0.40 x 0.76 x 1.0 m.'); b.box(-0.19, 0.19, -0.36, 0.36, 0.12, 0.90, chamfer=0.012); D.put('cart_body')
b = D.part('cart_door', 'Cart doors', '#c9ced1', ALU, 'bend').note('앞뒤 문과 서랍 줄.')
for y0, y1 in ((-0.375, -0.355), (0.355, 0.375)):
    for i in range(4): b.box(-0.17, 0.17, y0, y1, 0.15 + 0.175 * i, 0.31 + 0.175 * i)
D.put('cart_door')
b = D.part('cart_stripe', 'Cart stripes', '#e4702f', PLASTIC, 'cut').note('카트 옆의 주황 띠.')
for x in (-0.195, 0.185): b.box(x, x + 0.01, -0.35, 0.35, 0.60, 0.67)
D.put('cart_stripe')
b = D.part('cart_navy', 'Cart stripes', '#23395d', PLASTIC, 'cut').note('카트 옆의 남색 띠.')
for x in (-0.195, 0.185): b.box(x, x + 0.01, -0.35, 0.35, 0.50, 0.60)
D.put('cart_navy')
b = D.part('cart_top', 'Cart top', '#f4f0e6', PLASTIC, 'thermoform').note('턱이 있는 윗판.'); b.box(-0.20, 0.20, -0.38, 0.38, 0.90, 0.945); b.cutbox(-0.182, 0.182, -0.362, 0.362, 0.918, 0.945); D.put('cart_top')
b = D.part('cart_handle', 'Cart handles', '#3a4046', STEEL, 'bend').note('양 끝 손잡이.')
for s in (-1, 1): b.sweep([[-0.13, s * 0.37, 0.84], [-0.13, s * 0.43, 0.86], [0.13, s * 0.43, 0.86], [0.13, s * 0.37, 0.84]], SQ(0.011))
D.put('cart_handle')
b = D.part('cart_caster', 'Casters', '#2a2a2d', RUBBER, 'mold').note('바퀴 네 개.')
for x in (-0.14, 0.14):
    for y in (-0.29, 0.29): b.prism(ngon(0.055, 8, 0, y, 0.055), 'yz', x - 0.02, 0.04); b.box(x - 0.012, x + 0.012, y - 0.02, y + 0.02, 0.055, 0.13)
D.put('cart_caster')
b = D.part('cart_pot', 'Tea pot', '#d4d7d9', STEEL, 'spin').note('차 주전자.'); b.lathe([(0.055, 0), (0.065, 0.05), (0.050, 0.13), (0.022, 0.155), (0.008, 0.17)], 9); b.sweep([[0.05, 0, 0.12], [0.105, 0, 0.11], [0.10, 0, 0.04], [0.06, 0, 0.03]], SQ(0.007), up=(0, 1, 0)); D.turn('cart_pot', (-0.05, -0.27, 0.918), 60)
b = D.part('juice', 'Juice', '#f0932e', GLASS, 'mold').note('귤 주스 병.'); b.lathe([(0.040, 0), (0.040, 0.13), (0.018, 0.18), (0.018, 0.21)], 8); D.put('juice', (0.10, -0.20, 0.918))
b = D.part('juice2', 'Berry juice', '#a83248', GLASS, 'mold').note('딸기 주스 병.'); b.lathe([(0.040, 0), (0.040, 0.13), (0.018, 0.18), (0.018, 0.21)], 8); D.put('juice2', (0.10, -0.09, 0.918))
b = D.part('cart_cups', 'Cart cups', '#f4f0e6', PAPER, 'fold').note('컵 묶음과 냅킨.')
for x, y, h in ((-0.10, -0.10, 0.15), (-0.10, 0.0, 0.10)): b.lathe([(0.028, 0), (0.037, h)], 8, (x, y, 0))
b.box(-0.02, 0.10, 0.02, 0.14, 0, 0.05); D.put('cart_cups', (0, 0, 0.918))
b = D.part('bread_box', 'Bread basket', '#b98a5c', WOOD, '"weaving"').note('빵 바구니.'); b.prism([[-0.14, 0.09], [-0.12, 0], [0.12, 0], [0.14, 0.09]], 'xz', -0.33, 0.14); D.put('bread_box', (0, 0, 0.918))
b = D.part('roll', 'Bread roll', '#cf9145', FOOD, 'mold then "baking"').note('둥근 빵.'); b.lathe([(0.036, 0), (0.040, 0.022), (0.018, 0.045)], 7)
for x, y in ((-0.08, 0.22), (0.0, 0.225), (0.08, 0.22), (-0.045, 0.29), (0.045, 0.29)): D.put('roll', (x, y, 0.918 + 0.082))

# 쟁반
D.group('tray', (7.5, 0, 0))
flat = lambda w, h, z, r: [[x, y, z] for x, y in pill(w, h, 2, 0, 0, r)]
b = D.part('tray_base', 'Meal tray', '#e8a25c', PLASTIC, 'thermoform').note('기내식 쟁반 0.42 x 0.30: 턱이 있다.'); skin(b, [flat(0.385, 0.265, 0, 0.03), flat(0.42, 0.30, 0.020, 0.04)], (0, 0, 1)); skin(b, [flat(0.372, 0.252, 0.007, 0.028), flat(0.408, 0.288, 0.021, 0.036)], (0, 0, 1), cut=True); D.put('tray_base')
b = D.part('mat', 'Paper mat', '#f7f1e2', PAPER, 'cut').note('쟁반 종이.'); b.box(-0.17, 0.17, -0.115, 0.115, 0.004, 0.009); D.put('mat')
b = D.part('rice_bowl', 'Rice bowl', '#33383d', CHINA, 'mold').note('비빔밥 그릇.'); dish(b, [(0.040, 0), (0.070, 0.030), (0.082, 0.058)], [(0.060, 0.030), (0.077, 0.060)], 12); D.put('rice_bowl', (-0.085, 0.015, 0.009))
WEDGE = ['#f8f4e8', '#ef8a2c', '#4f8a3a', '#f3e9c8', '#7a4a2c', '#8fb04a']
for i, col in enumerate(WEDGE):
    b = D.part(f'topping{i}', 'Bibimbap topping', col, FOOD, 'cut').note('비빔밥 고명 한 가지: 밥, 당근, 시금치, 콩나물, 고기, 오이 순서.')
    a = [math.pi * 2 * (i + t) / 6 for t in (0.03, 0.5, 0.97)]; b.prism([[0.012 * math.cos(a[1]), 0.012 * math.sin(a[1])]] + [[0.074 * math.cos(q), 0.074 * math.sin(q)] for q in a], 'xy', 0.035, 0.018 + 0.004 * (i % 2)); D.put(f'topping{i}', (-0.085, 0.015, 0.009))
b = D.part('egg_white', 'Fried egg', '#fffaf0', FOOD, '"frying"').note('달걀 프라이.'); b.lathe([(0.036, 0.054), (0.030, 0.062)], 10); D.put('egg_white', (-0.085, 0.015, 0.009))
b = D.part('yolk', 'Egg yolk', '#f7b52c', FOOD, '"frying"').note('노른자.'); b.lathe([(0.017, 0.060), (0.014, 0.068), (0.006, 0.072)], 8); D.put('yolk', (-0.080, 0.018, 0.009))
b = D.part('fruit_dish', 'Fruit dish', '#f6f2e8', CHINA, 'mold').note('과일 접시.'); dish(b, [(0.036, 0), (0.058, 0.018)], [(0.040, 0.009), (0.054, 0.019)], 10); D.put('fruit_dish', (0.095, 0.060, 0.009))
b = D.part('orange', 'Tangerine slices', '#f0892a', FOOD, 'cut').note('귤 조각.')
for k, (x, y) in enumerate(((-0.018, 0.012), (0.012, 0.022), (-0.004, -0.018))): b.prism([[x - 0.022, 0.012], [x + 0.022, 0.012], [x + 0.014, 0.030], [x, 0.036], [x - 0.014, 0.030]], 'xz', -y - 0.007, 0.014)
D.put('orange', (0.095, 0.060, 0.009))
b = D.part('berry', 'Strawberry', '#cf2f35', FOOD, 'cut').note('딸기.'); b.lathe([(0.008, 0.008), (0.017, 0.020), (0.012, 0.034), (0.003, 0.038)], 7); D.put('berry', (0.122, 0.052, 0.009)); D.put('berry', (0.112, 0.036, 0.009))
b = D.part('cup', 'Tea cup', '#f6f2e8', CHINA, 'mold').note('차 컵.'); dish(b, [(0.024, 0), (0.033, 0.062)], [(0.026, 0.046), (0.030, 0.064)], 8); D.put('cup', (0.130, -0.060, 0.009))
b = D.part('tea', 'Green tea', '#b9a040', GLASS, 'cast').note('녹차.'); b.lathe([(0.026, 0.046), (0.0275, 0.052)], 8); D.put('tea', (0.130, -0.060, 0.009))
b = D.part('kimchi_dish', 'Kimchi dish', '#f6f2e8', CHINA, 'mold').note('김치 종지.'); b.box(0.030, 0.090, -0.085, -0.035, 0, 0.016); D.put('kimchi_dish', (0, 0, 0.009))
b = D.part('kimchi', 'Kimchi', '#c8402a', FOOD, 'cut').note('김치.'); b.box(0.036, 0.062, -0.079, -0.041, 0.012, 0.026, chamfer=0.004); b.box(0.060, 0.084, -0.076, -0.044, 0.012, 0.022, chamfer=0.004); D.put('kimchi', (0, 0, 0.009))
b = D.part('spoon', 'Spoon and chopsticks', '#cfd2d4', STEEL, 'forge').note('숟가락과 젓가락.')
for x in (-0.010, 0.0): b.box(x - 0.0025, x + 0.0025, -0.115, 0.095, 0, 0.005)
b.box(0.010, 0.016, -0.115, 0.05, 0, 0.004); b.prism(pill(0.028, 0.042, 2, 0.013, 0.068), 'xy', 0.0, 0.006); D.turn('spoon', (0.0, -0.105, 0.009), 90)

# 창 덮개와 펼친 식탁
D.group('shade', (8.5, 0, 0))
b = D.part('shade_panel', 'Window shade', '#f1ebdc', PLASTIC, 'thermoform').note('창 덮개 한 장: 창 구멍보다 조금 크다. 안쪽이 -X.'); b.prism(pill(0.47, 0.60, 2, 0, 0, 0.12), 'yz', -0.006, 0.012); b.box(-0.018, -0.004, -0.10, 0.10, -0.255, -0.232); D.put('shade_panel')
D.group('table', (9.5, 0, 0))
b = D.part('table_top', 'Open table', '#ddd8cc', PLASTIC, 'injection_mold').note('펼친 식탁: 윗면 0.66, 앞좌석 등받이에서 팔 두 개로 나온다. 원점은 경첩.')
b.prism(pill(0.46, 0.34, 2, 0, 0.27, 0.04), 'xy', -0.022, 0.022); b.prism(pill(0.42, 0.30, 2, 0, 0.27, 0.03), 'xy', -0.001, 0.004); D.put('table_top')
b = D.part('table_arm', 'Table arms', '#8d9296', ALU, 'machine').note('식탁 팔.')
for x in (-0.19, 0.19): b.prism([[-0.02, -0.05], [-0.02, -0.022], [0.30, -0.022], [0.30, -0.036], [0.05, -0.05]], 'yz', x - 0.012, 0.024)
D.put('table_arm')
D.save()
