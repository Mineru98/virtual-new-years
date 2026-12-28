"""항구(선착장, 매표소와 시계탑, 배로 건너는 다리, 구명 튜브)를 3D Builds 파일로 쓴다. 앞이 -Y."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../plane'))
from vkit import *
D = Design(sys.argv[1], '새해 항구', '나무 선착장과 작은 매표소')
SLATE = '"Slate" (density: 2700 kg/m3)'
# ───── 선착장 ─────
D.group('pier')
W, HL, DK = 2.5, 13.0, 0.90
b = D.part('deck', 'Pier deck', '#b08a62', WOOD, 'saw').note('선착장 바닥: 윗면 0.90.'); b.box(-W, W, -HL, HL, DK - 0.09, DK); D.put('deck')
b = D.part('deck_seam', 'Plank seams', '#5c4129', WOOD, 'saw').note('널 사이의 틈.')
for i in range(1, 52): y = -HL + 0.5 * i; b.box(-W + 0.02, W - 0.02, y - 0.012, y + 0.012, DK - 0.01, DK + 0.003)
D.put('deck_seam')
b = D.part('beam', 'Pier beams', '#7d5a3d', WOOD, 'saw').note('바닥 밑의 긴 들보와 가로대.')
for x in (-2.38, 2.38): b.box(x - 0.13, x + 0.13, -HL + 0.02, HL - 0.02, DK - 0.36, DK - 0.09)
for i in range(7): y = -12.3 + 4.1 * i; b.box(-2.3, 2.3, y - 0.11, y + 0.11, DK - 0.42, DK - 0.10)
D.put('beam')
b = D.part('pile', 'Pile', '#6b4c34', '"Larch" (density: 590 kg/m3)', 'saw').note('물속으로 박힌 말뚝.'); b.lathe([(0.17, -2.6), (0.185, DK - 0.10)], 9)
b2 = D.part('pile_band', 'Pile band', '#4d6b5c', '"Larch" (density: 590 kg/m3)', '"weathering"').note('물이 닿아 푸르게 변한 자리.'); b2.lathe([(0.185, -0.9), (0.192, 0.18)], 9)
for i in range(7):
    for x in (-2.12, 2.12): D.put('pile', (x, -12.3 + 4.1 * i, 0)); D.put('pile_band', (x, -12.3 + 4.1 * i, 0))
b = D.part('brace', 'Cross braces', '#6b4c34', WOOD, 'saw').note('말뚝 사이의 엇갈린 버팀목.')
for i in range(7):
    y = -12.3 + 4.1 * i; b.beam([-2.1, y + 0.16, -0.55], [2.1, y + 0.16, 0.45], [[-0.06, -0.03], [0.06, -0.03], [0.06, 0.03], [-0.06, 0.03]]); b.beam([2.1, y - 0.16, -0.55], [-2.1, y - 0.16, 0.45], [[-0.06, -0.03], [0.06, -0.03], [0.06, 0.03], [-0.06, 0.03]])
D.put('brace')
GAP = (-6.7, -4.9)          # 배로 건너는 자리: 양쪽 난간이 비어 있다
b = D.part('rail_post', 'Rail posts', '#8d6241', WOOD, 'saw then grind').note('난간 기둥: 바닥에서 0.88 m.')
ys = [-12.85, -10.8, -8.75, GAP[0]] + [GAP[1] + (12.85 - GAP[1]) * i / 9 for i in range(10)]
for x in (-2.38, 2.38):
    for y in ys: b.box(x - 0.055, x + 0.055, y - 0.055, y + 0.055, DK - 0.02, DK + 0.90, chamfer=0.018)
D.put('rail_post')
b = D.part('rail', 'Hand rails', '#a87648', WOOD, 'saw then grind').note('난간 손잡이와 가운데 가로대.')
for x in (-2.38, 2.38):
    for y0, y1 in ((-12.85, GAP[0]), (GAP[1], 12.85)): b.box(x - 0.065, x + 0.065, y0, y1, DK + 0.76, DK + 0.81); b.box(x - 0.022, x + 0.022, y0, y1, DK + 0.40, DK + 0.47)
D.put('rail')
b = D.part('bollard', 'Bollards', '#23395d', IRON, 'cast').note('밧줄을 매는 무쇠 기둥.'); b.lathe([(0.17, 0.0), (0.15, 0.05), (0.115, 0.09), (0.115, 0.34), (0.19, 0.38), (0.20, 0.44), (0.14, 0.49), (0.02, 0.51)], 10)
b2 = D.part('rope', 'Mooring rope', '#d8c39a', '"Rope" (density: 700 kg/m3)', '"braiding"').note('기둥에 감긴 밧줄.')
for k in range(3): b2.lathe([(0.12, 0.13 + 0.05 * k), (0.15, 0.155 + 0.05 * k), (0.12, 0.18 + 0.05 * k)], 10)
for x, y in ((1.98, -8.2), (-1.98, -8.2), (1.98, -2.6), (-1.98, -2.6)): D.put('bollard', (x, y, DK)); D.put('rope', (x, y, DK))
b = D.part('coil', 'Rope coil', '#d8c39a', '"Rope" (density: 700 kg/m3)', '"braiding"').note('둥글게 사려 둔 밧줄.')
for k, r in enumerate((0.30, 0.285)): b.prism(ngon(r, 14), 'xy', 0.055 * k, 0.05, holes=f'polygon({pts(ngon(r - 0.13, 14))})')
D.put('coil', (-1.75, 9.6, DK))
b = D.part('lamp_post', 'Pier lamps', '#23395d', STEEL, 'cut then weld then coat').note('선착장 등 기둥 둘: 끝이 굽어 바닥을 비춘다.')
LP = ((-2.38, -10.8, 1), (2.38, 4.96, -1))
for x, y, s in LP: b.sweep([[x, y, DK + 0.85], [x, y, DK + 2.75], [x + s * 0.12, y, DK + 2.98], [x + s * 0.38, y, DK + 3.06], [x + s * 0.55, y, DK + 3.02]], ngon(0.038, 6), up=(0, 1, 0))
D.put('lamp_post')
b = D.part('lamp_shade', 'Lamp shade', '#e4702f', STEEL, 'spin then coat').note('등갓.'); b.lathe([(0.20, -0.02), (0.10, 0.10), (0.04, 0.15)], 10); b2 = D.part('lamp_light', 'Lamp', '#ffe2a8', GLASS, 'mold').note('선착장 등: 밤에 빛난다.'); b2.lathe([(0.05, -0.15), (0.115, -0.08), (0.12, -0.015)], 9)
for x, y, s in LP: D.put('lamp_shade', (x + s * 0.55, y, DK + 2.96)); D.put('lamp_light', (x + s * 0.55, y, DK + 2.96))
b = D.part('fender', 'Tire fenders', '#2a2a2d', RUBBER, 'mold').note('배가 닿는 자리에 매단 고무 타이어.'); b.lathe([(0.24, -0.09), (0.34, -0.06), (0.34, 0.06), (0.24, 0.09)], 12); b.bowl([(0.17, -0.10), (0.17, 0.10)], 12)
for y in (-10.0, -7.7, -3.8, -1.2):
    for s in (-1, 1): D.put('fender', (s * 2.60, y, 0.42), (s, 0, 0), (0, 1, 0))
b = D.part('step_board', 'Gap edge', '#e4702f', RUBBER, 'mold').note('건너는 자리의 주황 턱.')
for x in (-2.44, 2.44): b.box(x - 0.05, x + 0.05, GAP[0] + 0.07, GAP[1] - 0.07, DK - 0.005, DK + 0.010)
D.put('step_board')

# ───── 매표소 ─────
D.group('office', (20, 0, 0))
b = D.part('base', 'Stone base', '#a59a8c', STONE, 'cut').note('돌 기단: 0.15, 땅 아래로 0.4 더 내려간다.'); b.box(-4.75, 4.75, -4.75, 3.25, -0.4, 0.15, chamfer=0.03); D.put('base')
b = D.part('walls', 'Office walls', '#f1e9d8', '"Plaster" (density: 1200 kg/m3)', '"plastering"').note('흰 벽.'); b.box(-4.5, 4.5, -3.0, 3.0, 0.15, 3.0); D.put('walls')
b = D.part('wainscot', 'Lower boards', '#4f7f86', WOOD, 'saw then coat').note('벽 아래쪽의 청록색 널.')
b.box(-4.54, 4.54, -3.04, 3.04, 0.15, 0.85); D.put('wainscot')
b = D.part('corner', 'Corner boards', '#fbf6ea', WOOD, 'saw then coat').note('모서리와 처마 밑 흰 널.')
for x in (-4.5, 4.5):
    for y in (-3.0, 3.0): b.box(x - 0.09, x + 0.09, y - 0.09, y + 0.09, 0.15, 3.0)
b.box(-4.58, 4.58, -3.08, 3.08, 2.84, 3.0); b.box(-4.56, 4.56, -3.06, 3.06, 0.83, 0.91); D.put('corner')
b = D.part('roof', 'Roof', '#46627c', SLATE, 'cut').note('네 면으로 흐르는 지붕.')
rect = lambda w, d, z: [[-w, -d, z], [w, -d, z], [w, d, z], [-w, d, z]]
skin(b, [rect(5.05, 3.55, 2.96), rect(5.08, 3.58, 3.05), rect(2.35, 0.07, 4.75)], (0, 0, 1)); D.put('roof')
b = D.part('ridge', 'Ridge caps', '#2f475d', ALU, 'bend').note('용마루와 추녀 덮개.')
for a, c in (([-2.4, 0, 4.77], [2.4, 0, 4.77]), ([5.06, -3.56, 3.05], [2.35, -0.05, 4.77]), ([-5.06, -3.56, 3.05], [-2.35, -0.05, 4.77]), ([5.06, 3.56, 3.05], [2.35, 0.05, 4.77]), ([-5.06, 3.56, 3.05], [-2.35, 0.05, 4.77])): b.beam(a, c, [[-0.09, -0.03], [0.09, -0.03], [0.05, 0.035], [-0.05, 0.035]])
D.put('ridge')
b = D.part('gutter', 'Eave edge', '#fbf6ea', ALU, 'bend').note('처마 끝 흰 테.'); b.prism('rect(' + n(10.2) + ', ' + n(7.2) + ')', 'xy', 2.95, 0.09, holes='rect(' + n(10.06) + ', ' + n(7.06) + ')'); D.put('gutter')
# 앞 차양
b = D.part('canopy', 'Front canopy', '#e4702f', ALU, 'form then coat').note('앞쪽 차양: 줄 서는 자리를 덮는다.'); b.prism([[-3.0, 2.78], [-3.0, 2.70], [-4.62, 2.38], [-4.62, 2.46]], 'yz', -4.35, 8.7); D.put('canopy')
b = D.part('canopy_rib', 'Canopy ribs', '#f4ead6', ALU, 'form then coat').note('차양의 크림색 줄.')
for i in range(9): x = -4.35 + 8.7 * (i + 0.5) / 9; b.prism([[-3.02, 2.79], [-3.02, 2.77], [-4.63, 2.45], [-4.63, 2.475]], 'yz', x - 0.24, 0.48)
D.put('canopy_rib')
b = D.part('canopy_post', 'Canopy posts', '#fbf6ea', WOOD, 'saw then coat').note('차양 기둥과 앞 들보.')
for x in (-4.2, -1.35, 1.35, 4.2):
    b.box(x - 0.06, x + 0.06, -4.52, -4.40, 0.15, 2.40); b.box(x - 0.10, x + 0.10, -4.56, -4.36, 0.15, 0.32)
    for s in (-1, 1): b.beam([x + s * 0.04, -4.46, 1.95], [x + s * 0.42, -4.46, 2.32], SQ(0.028), up=(0, 1, 0))
b.box(-4.35, 4.35, -4.52, -4.40, 2.28, 2.40); D.put('canopy_post')
# 창과 문
fr = D.part('frame', 'Window frames', '#fbf6ea', WOOD, 'saw then coat').note('창틀과 문틀, 창살.'); gl = D.part('glass', 'Lit windows', '#ffe0a6', GLASS, 'cut').note('창: 밤에 따뜻하게 빛난다.')
def window(x0, x1, z0, z1, cols, y=-3.0, s=-1):
    fr.prism([[x0 - 0.09, z0 - 0.09], [x1 + 0.09, z0 - 0.09], [x1 + 0.09, z1 + 0.09], [x0 - 0.09, z1 + 0.09]], 'xz', (-y + 0.0) if s < 0 else -y - 0.07, 0.07, holes=f'polygon({pts([[x0, z0], [x1, z0], [x1, z1], [x0, z1]])})')
    gl.box(x0, x1, y - 0.025 if s < 0 else y - 0.02, y + 0.02 if s < 0 else y + 0.025, z0, z1)
    for i in range(1, cols): x = lerp(x0, x1, i / cols); fr.box(x - 0.02, x + 0.02, y - 0.05 if s < 0 else y, y if s < 0 else y + 0.05, z0, z1)
    fr.box(x0, x1, y - 0.05 if s < 0 else y, y if s < 0 else y + 0.05, lerp(z0, z1, 0.68) - 0.02, lerp(z0, z1, 0.68) + 0.02)
window(1.45, 4.05, 1.00, 2.45, 4); window(-3.6, -1.75, 1.18, 2.20, 2)
window(-3.8, -2.2, 1.1, 2.4, 3, 3.0, 1); window(-0.8, 0.8, 1.1, 2.4, 3, 3.0, 1)
# 옆 창
for s in (-1, 1):
    for y in (-1.6, 0.3) if s > 0 else (-1.6, 0.3, 2.0): fr.box(s * 4.5 - 0.06, s * 4.5 + 0.06, y - 0.62, y + 0.62, 1.05, 2.45); gl.box(s * 4.5 - 0.075, s * 4.5 + 0.075, y - 0.53, y + 0.53, 1.14, 2.36); fr.box(s * 4.5 - 0.09, s * 4.5 + 0.09, y - 0.02, y + 0.02, 1.1, 2.4)
D.put('frame'); D.put('glass')
b = D.part('door', 'Glass doors', '#a87648', WOOD, 'saw then grind').note('가운데 두 짝 유리문: 닫혀 있다.')
for x0, x1 in ((-0.75, -0.01), (0.01, 0.75)): b.prism([[x0, 0.17], [x1, 0.17], [x1, 2.25], [x0, 2.25]], 'xz', 3.0, 0.07, holes=f'polygon({pts([[x0 + 0.11, 0.75], [x1 - 0.11, 0.75], [x1 - 0.11, 2.12], [x0 + 0.11, 2.12]])})')
D.put('door')
b = D.part('door_glass', 'Door glass', '#ffe0a6', GLASS, 'cut').note('문 유리.'); b.box(-0.70, 0.70, -3.035, -2.98, 0.7, 2.2); D.put('door_glass')
b = D.part('door_frame', 'Door frame', '#fbf6ea', WOOD, 'saw then coat').note('문틀.'); b.box(-0.90, -0.76, -3.10, -2.98, 0.15, 2.36); b.box(0.76, 0.90, -3.10, -2.98, 0.15, 2.36); b.box(-0.90, 0.90, -3.10, -2.98, 2.26, 2.40); D.put('door_frame')
b = D.part('handle', 'Door handles', '#d8b45c', '"Brass" (density: 8500 kg/m3)', 'cast').note('문손잡이.'); b.box(-0.075, -0.05, -3.13, -3.07, 0.95, 1.35); b.box(0.05, 0.075, -3.13, -3.07, 0.95, 1.35); D.put('handle')
b = D.part('ticket_shelf', 'Ticket counter', '#a87648', WOOD, 'saw then grind').note('표 파는 창의 나무 선반: 높이 1.02.'); b.box(-3.75, -1.60, -3.38, -3.0, 0.97, 1.02, chamfer=0.01)
for x in (-3.4, -2.68, -1.95): b.prism([[-3.0, 0.70], [-3.0, 0.97], [-3.30, 0.97]], 'yz', x - 0.025, 0.05)
D.put('ticket_shelf')
b = D.part('ticket_board', 'Blank boards', '#fbf6ea', WOOD, 'saw then coat').note('글자 없는 판: 가운데 큰 간판과 표 창 위의 작은 판.'); b.box(-1.15, 1.15, -4.60, -4.55, 2.50, 2.98, chamfer=0.012, edges='front'); b.box(-3.35, -2.0, -3.06, -3.0, 2.34, 2.60, chamfer=0.01, edges='front'); D.put('ticket_board')
b = D.part('board_frame', 'Board frame', '#23395d', WOOD, 'saw then coat').note('간판 테와 받침.'); b.box(-1.22, 1.22, -4.575, -4.52, 2.43, 3.05); 
for x in (-0.8, 0.8): b.box(x - 0.03, x + 0.03, -4.54, -4.46, 2.30, 2.6)
D.put('board_frame')
b = D.part('wall_lamp', 'Wall lamps', '#ffe2a8', GLASS, 'mold').note('벽등.'); b.lathe([(0.03, -0.13), (0.075, -0.07), (0.075, 0.07), (0.03, 0.12)], 7)
for x in (-1.18, 1.18, -4.0): D.put('wall_lamp', (x, -3.12, 2.0))
b = D.part('bench', 'Waiting bench', '#b98a5c', WOOD, 'saw then grind').note('창 밑의 나무 의자: 앉는 높이 0.42(기단에서).')
b.box(1.75, 3.75, -3.52, -3.10, 0.53, 0.57); b.box(1.75, 3.75, -3.13, -3.09, 0.72, 0.92)
for x in (1.95, 3.55): b.box(x - 0.03, x + 0.03, -3.48, -3.10, 0.15, 0.53)
D.put('bench')
b = D.part('planter', 'Flower boxes', '#a87648', WOOD, 'saw').note('창가의 화분.')
b.box(3.98, 4.38, -3.75, -3.35, 0.15, 0.50, chamfer=0.02); b.box(-1.48, -1.12, -3.55, -3.19, 0.15, 0.47, chamfer=0.02); D.put('planter')
b = D.part('bush', 'Winter berries', '#4f7a48', '"Leaves" (density: 200 kg/m3)', '"growing"').note('화분의 상록수.')
for x, y, r in ((4.18, -3.55, 0.25), (-1.30, -3.37, 0.22)): b.lathe([(r * 0.6, 0.48), (r, 0.62), (r * 0.85, 0.85), (r * 0.35, 1.05)], 8, (x, y, 0))
D.put('bush')
# 시계탑
TX, TY = 3.35, 1.55
b = D.part('tower', 'Clock tower', '#f7f1e4', '"Plaster" (density: 1200 kg/m3)', '"plastering"').note('등대를 닮은 작은 시계탑.'); b.lathe([(1.18, -0.4), (1.12, 0.5), (0.90, 6.55)], 18, (TX, TY, 0)); D.put('tower')
b = D.part('tower_band', 'Tower band', '#e4702f', '"Plaster" (density: 1200 kg/m3)', '"plastering"').note('탑의 주황 띠.')
R = lambda z: lerp(1.12, 0.90, (z - 0.5) / 6.05)
b.lathe([(R(4.72) + 0.012, 4.72), (R(5.02) + 0.012, 5.02)], 18, (TX, TY, 0)); D.put('tower_band')
b = D.part('gallery', 'Tower gallery', '#23395d', STEEL, 'cut then weld then coat').note('탑 위의 둥근 난간 자리.'); b.lathe([(0.92, 6.42), (1.20, 6.55), (1.20, 6.64)], 18, (TX, TY, 0)); D.put('gallery')
b = D.part('gallery_rail', 'Gallery rail', '#fbf6ea', STEEL, 'bend then weld').note('탑 난간.'); b.prism(ngon(1.16, 12, 0, TX, TY), 'xy', 7.02, 0.04, holes=f'polygon({pts(ngon(1.10, 12, 0, TX, TY))})')
for x, y in ngon(1.13, 12, 0, TX, TY): b.box(x - 0.016, x + 0.016, y - 0.016, y + 0.016, 6.62, 7.04)
D.put('gallery_rail')
b = D.part('lantern', 'Lantern glass', '#ffe2a8', GLASS, 'cut').note('탑 꼭대기의 등불 방: 밤에 빛난다.'); b.lathe([(0.60, 6.64), (0.60, 7.50)], 10, (TX, TY, 0)); D.put('lantern')
b = D.part('lantern_bar', 'Lantern bars', '#23395d', STEEL, 'cut then weld').note('등불 방 창살.')
for x, y in ngon(0.61, 10, 0, TX, TY): b.box(x - 0.022, x + 0.022, y - 0.022, y + 0.022, 6.63, 7.52)
D.put('lantern_bar')
b = D.part('tower_roof', 'Tower roof', '#e4702f', ALU, 'spin then coat').note('탑의 주황 지붕과 끝 장식.'); b.lathe([(0.80, 7.48), (0.76, 7.56), (0.38, 7.98), (0.07, 8.22), (0.10, 8.30), (0.02, 8.62)], 12, (TX, TY, 0)); D.put('tower_roof')
b = D.part('clock_face', 'Clock face', '#fffaf0', '"Enamel" (density: 2500 kg/m3)', 'cut then coat').note('시계 판: 숫자 없이 눈금만 있다.')
CY = TY - R(5.75) - 0.03; b.prism(ngon(0.56, 20, 0, TX, 5.72), 'xz', -CY - 0.10, 0.14); D.put('clock_face')
b = D.part('clock_rim', 'Clock rim', '#23395d', '"Brass" (density: 8500 kg/m3)', 'cast then coat').note('시계 테.'); frame2(b, ngon(0.64, 20, 0, TX, 5.72), ngon(0.54, 20, 0, TX, 5.72), 'xz', -CY - 0.10, 0.19); D.put('clock_rim')
b = D.part('clock_mark', 'Clock marks', '#23395d', '"Brass" (density: 8500 kg/m3)', 'cut').note('눈금과 바늘: 10시 10분쯤.')
for k in range(12):
    a = math.pi / 6 * k; c, s = math.sin(a), math.cos(a); r0, r1, w = (0.39, 0.50, 0.020) if k % 3 == 0 else (0.43, 0.50, 0.011)
    b.prism([[TX + c * r0 - s * w, 5.72 + s * r0 + c * w], [TX + c * r0 + s * w, 5.72 + s * r0 - c * w], [TX + c * r1 + s * w, 5.72 + s * r1 - c * w], [TX + c * r1 - s * w, 5.72 + s * r1 + c * w]], 'xz', -CY + 0.02, 0.035)
for a, L, w in ((math.radians(-56), 0.27, 0.030), (math.radians(62), 0.40, 0.022)):
    c, s = math.sin(a), math.cos(a); b.prism([[TX - c * 0.06 - s * w, 5.72 - s * 0.06 + c * w], [TX - c * 0.06 + s * w, 5.72 - s * 0.06 - c * w], [TX + c * L + s * w * 0.4, 5.72 + s * L - c * w * 0.4], [TX + c * L - s * w * 0.4, 5.72 + s * L + c * w * 0.4]], 'xz', -CY + 0.02, 0.05)
D.put('clock_mark')
b = D.part('tower_window', 'Tower windows', '#ffe0a6', GLASS, 'cut').note('탑의 작은 창.'); b.prism(pill(0.34, 0.62, 2, TX + 0.0, 4.25, 0.16), 'xz', -(TY - R(4.25)) - 0.10, 0.13); D.put('tower_window')

# ───── 배로 건너는 다리 ─────
D.group('gangway', (30, 0, 0))
b = D.part('gang_floor', 'Gangway floor', '#b98a5c', WOOD, 'saw').note('다리 바닥: 원점(선착장 쪽 끝, 바닥 윗면)에서 -Y로 5 m, 폭 1.2.'); b.box(-0.60, 0.60, -5.0, 0.0, -0.045, 0.0); D.put('gang_floor')
b = D.part('gang_slat', 'Gangway slats', '#7d5a3d', WOOD, 'saw').note('미끄럼을 막는 가로 막대.')
for i in range(12): y = -0.25 - 0.41 * i; b.box(-0.55, 0.55, y - 0.02, y + 0.02, -0.005, 0.016)
D.put('gang_slat')
b = D.part('gang_side', 'Gangway sides', '#23395d', ALU, 'cut then weld then coat').note('다리 옆 뼈대.')
for x in (-0.63, 0.63): b.box(x - 0.035, x + 0.035, -5.0, 0.0, -0.16, 0.05)
for y in (-0.03, -4.97): b.box(-0.6, 0.6, y - 0.03, y + 0.03, -0.14, -0.04)
D.put('gang_side')
b = D.part('gang_rail', 'Gangway rails', '#d9dcde', ALU, 'bend then weld').note('다리 난간: 높이 0.82.')
for x in (-0.63, 0.63):
    b.sweep([[x, -0.12, 0.0], [x, -0.12, 0.82], [x, -4.88, 0.82], [x, -4.88, 0.0]], ngon(0.024, 5), up=(1, 0, 0)); b.beam([x, -0.12, 0.42], [x, -4.88, 0.42], SQ(0.012))
    for y in (-1.3, -2.5, -3.7): b.box(x - 0.016, x + 0.016, y - 0.016, y + 0.016, 0.0, 0.82)
D.put('gang_rail')
b = D.part('gang_wheel', 'Gangway wheels', '#2a2a2d', RUBBER, 'mold').note('선착장 쪽 바퀴 둘.')
for x in (-0.52, 0.44): b.prism(ngon(0.10, 10, 0, -0.08, -0.13), 'yz', x, 0.08)
D.put('gang_wheel')

# ───── 구명 튜브 ─────
D.group('buoy', (33, 0, 0))
b = D.part('ring', 'Life ring', '#e4702f', FOAM, 'mold').note('구명 튜브: 지름 0.72, 앞을 보고 선다. 원점은 가운데.')
K = 12; circ = lambda r, y: [[r * math.cos(2 * math.pi * k / K + math.pi / K), y, r * math.sin(2 * math.pi * k / K + math.pi / K)] for k in range(K)]
skin(b, [circ(0.29, 0.060), circ(0.355, 0.024), circ(0.355, -0.024), circ(0.29, -0.060)], (0, -1, 0)); skin(b, [circ(0.29, 0.061), circ(0.220, 0.024), circ(0.220, -0.024), circ(0.29, -0.061)], (0, -1, 0), cut=True); D.put('ring')
b = D.part('ring_rope', 'Grab rope', '#f4ead6', '"Rope" (density: 700 kg/m3)', '"braiding"').note('튜브 둘레의 손잡이 줄.')
for q in range(4):
    a0 = math.pi / 2 * q + math.pi / 4; path = [[(0.358 + 0.05 * math.sin(math.pi * t / 4)) * math.cos(a0 + math.pi / 2 * t / 4), 0, (0.358 + 0.05 * math.sin(math.pi * t / 4)) * math.sin(a0 + math.pi / 2 * t / 4)] for t in (0, 1.3, 2.7, 4)]; b.sweep(path, SQ(0.009), up=(0, 1, 0))
D.put('ring_rope')
D.save(); print('시계 가운데', TX, 5.72, -CY + 0.05)
