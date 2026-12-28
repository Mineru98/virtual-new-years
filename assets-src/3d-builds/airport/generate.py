"""섬 공항(건물과 관제탑, 바람 자루, 활주로 등, 수속대, 여행 가방, 대합실 의자, 안내판)을 3D Builds 파일로 쓴다. 앞이 -Y."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../plane'))
from vkit import *
D = Design(sys.argv[1], '새해 섬 공항', '물결 지붕의 작은 공항. 앞뒤로 지나갈 수 있다.')
D.group('airport')
FL = 0.15
def wave(x): return 4.12 + 0.36 * math.cos(2 * math.pi * x / 5.4) + 0.012 * x * x * 0.5
XS = [-8.4 + 16.8 * i / 36 for i in range(37)]
b = D.part('slab', 'Floor slab', '#cfc8bb', STONE, 'cast then grind').note('바닥: 윗면 0.15, 땅 아래로 0.4 더 내려간다.'); b.box(-7.9, 7.9, -5.6, 4.6, -0.4, FL, chamfer=0.03); D.put('slab')
b = D.part('floor_line', 'Floor inlay', '#e4702f', STONE, 'cast then grind').note('문에서 문으로 이어지는 바닥 길 무늬.'); b.box(-0.95, -0.87, -5.4, 4.4, FL - 0.01, FL + 0.004); b.box(0.87, 0.95, -5.4, 4.4, FL - 0.01, FL + 0.004); D.put('floor_line')
b = D.part('roof', 'Wave roof', '#f4f0e6', ALU, 'form then weld').note('바다 물결처럼 굽이치는 지붕. 아랫면은 나무 널이다.')
b.prism([[x, wave(x)] for x in XS] + [[x, wave(x) - 0.20] for x in reversed(XS)], 'xz', -4.75, 10.15); D.put('roof')
b = D.part('roof_edge', 'Roof edge', '#e4702f', ALU, 'form then coat').note('지붕 앞뒤 끝의 주황 띠.')
for y in (5.40, -4.80): b.prism([[x, wave(x) + 0.03] for x in XS] + [[x, wave(x) - 0.23] for x in reversed(XS)], 'xz', y, 0.05)
D.put('roof_edge')
b = D.part('side_wall', 'Side walls', '#f1e9d8', '"Plaster" (density: 1200 kg/m3)', '"plastering"').note('양옆의 흰 벽.')
for x in (-7.5, 7.32): b.box(x, x + 0.18, -4.0, 4.0, 0.10, 4.12)
D.put('side_wall')
b = D.part('side_wood', 'Wood lining', '#a87648', WOOD, 'saw then grind').note('안쪽 벽의 나무 널과 바깥 아래쪽 남색 띠는 따로.')
for x in (-7.33, 7.29): b.box(x, x + 0.04, -3.9, 3.9, FL, 1.35)
D.put('side_wood')
b = D.part('side_band', 'Outer band', '#23395d', ALU, 'form then coat').note('바깥 벽 아래의 남색 띠.')
for x in (-7.54, 7.48): b.box(x, x + 0.06, -4.02, 4.02, 0.10, 0.75)
D.put('side_band')
for name, col, z0, d in (('art_sand', '#f3bd68', 2.35, 0.03), ('art_orange', '#e4702f', 2.10, 0.04), ('art_navy', '#23395d', 1.85, 0.05)):
    b = D.part(name, 'Wave mural', col, PLASTIC, 'cut then coat').note('안쪽 왼 벽의 물결 장식.')
    top = [[-3.7 + 7.4 * i / 14, z0 + 0.13 * math.sin(i * 0.75 + z0 * 3)] for i in range(15)]; b.prism(top + [[a, 1.38] for a, _ in reversed(top)], 'yz', -7.33, d); D.put(name)
b = D.part('art_sun', 'Sun disc', '#ffcb62', PLASTIC, 'cut then coat').note('물결 위의 둥근 해.'); b.prism(ngon(0.42, 18, 0, 0.9, 2.62), 'yz', -7.33, 0.022); D.put('art_sun')
# 앞뒤 유리벽: 아래 칸은 뚫려 있고 위 칸은 불 켜진 유리다.
MX = [0.98, 2.60, 4.22, 5.84, 7.42]
fr = D.part('mullion', 'Glass wall frame', '#f7f3ea', ALU, 'form then coat').note('유리벽 창살. 아래쪽 큰 칸은 뚫려 있어 안과 밖이 보인다.')
gl = D.part('high_glass', 'Lit glass', '#ffe6b8', GLASS, 'cut').note('위쪽 유리: 밤에 은은하게 빛난다.'); kb = D.part('kick', 'Low panels', '#23395d', ALU, 'form then coat').note('유리벽 아래 남색 판.')
for y in (-4.0, 4.0):
    for s in (-1, 1):
        for x in MX: fr.box(s * x - 0.045, s * x + 0.045, y - 0.07, y + 0.07, FL, 3.60)
        a, c = sorted((s * MX[0], s * MX[-1])); fr.box(a, c, y - 0.06, y + 0.06, 0.42, 0.50); kb.box(a, c, y - 0.04, y + 0.04, FL - 0.02, 0.43)
    fr.box(-7.42, 7.42, y - 0.07, y + 0.07, 2.52, 2.64); fr.box(-7.42, 7.42, y - 0.06, y + 0.06, 3.50, 3.60); gl.box(-7.4, 7.4, y - 0.02, y + 0.02, 2.62, 3.52)
    gl.prism([[x, wave(x) - 0.15] for x in XS if abs(x) < 7.45] + [[7.0, 3.58], [-7.0, 3.58]], 'xz', -y - 0.015, 0.03)
D.put('mullion'); D.put('high_glass'); D.put('kick')
b = D.part('portal', 'Door frame', '#e4702f', ALU, 'form then coat').note('앞뒤 가운데의 문틀: 열린 폭 1.80, 높이 2.30.')
for y in (-4.0, 4.0): b.prism([[-1.10, FL - 0.02], [-1.10, FL + 2.52], [1.10, FL + 2.52], [1.10, FL - 0.02], [0.90, FL - 0.02], [0.90, FL + 2.32], [-0.90, FL + 2.32], [-0.90, FL - 0.02]], 'xz', -y - 0.16, 0.32)
D.put('portal')
b = D.part('canopy', 'Entry canopy', '#f7f3ea', ALU, 'form then coat').note('앞문 위의 차양과 가는 기둥.'); b.box(-1.9, 1.9, -5.35, -4.0, FL + 2.52, FL + 2.64, chamfer=0.02)
for x in (-1.75, 1.75): b.beam([x, -5.2, FL], [x, -5.2, FL + 2.54], ngon(0.05, 8), up=(0, 1, 0))
D.put('canopy')
b = D.part('sign', 'Blank sign', '#23395d', ALU, 'form then coat').note('글자 없는 간판: 차양 위.'); b.box(-1.65, 1.65, -5.28, -5.18, FL + 2.66, FL + 3.18, chamfer=0.015, edges='front'); D.put('sign')
b = D.part('column', 'Slanted columns', '#f7f3ea', STEEL, 'cut then weld then coat').note('지붕을 받치는 비스듬한 기둥.')
for x in (-5.4, 5.4):
    for y in (-4.95,):
        for d in (-0.95, 0.95): b.beam([x, y, FL], [x + d, y, wave(x + d) - 0.15], ngon(0.075, 7), up=(0, 1, 0))
D.put('column')
b = D.part('lamp', 'Ceiling lamps', '#fff0cf', GLASS, 'mold').note('천장의 둥근 등: 밤에 빛난다.'); b.lathe([(0.24, 0.0), (0.24, 0.05)], 12); b2 = D.part('lamp_rod', 'Lamp rods', '#aab0b4', STEEL, 'cut').note('등을 매단 줄.'); 
for x in (-5.4, -2.7, 0, 2.7, 5.4):
    for y in (-1.8, 1.8): z = 3.05; D.put('lamp', (x, y, z)); b2.box(x - 0.008, x + 0.008, y - 0.008, y + 0.008, z + 0.04, wave(x) - 0.18)
D.put('lamp_rod')
b = D.part('planter', 'Planters', '#a87648', WOOD, 'saw').note('앞의 긴 화분 둘.')
for x in (-4.0, 4.0): b.box(x - 1.0, x + 1.0, -5.35, -4.95, FL, FL + 0.38, chamfer=0.02)
D.put('planter')
b = D.part('bush', 'Shrubs', '#4f7a48', '"Leaves" (density: 200 kg/m3)', '"growing"').note('화분의 둥근 나무.'); b.lathe([(0.14, 0.0), (0.24, 0.12), (0.22, 0.30), (0.09, 0.44)], 8)
for x in (-4.0, 4.0):
    for k in range(4): D.turn('bush', (x - 0.72 + 0.48 * k, -5.15, FL + 0.33), 37 * k)
# 관제탑
TX, TY = 9.55, 1.6
oct_ = lambda r, z: (r, z)
b = D.part('tower', 'Control tower', '#f4f0e6', STONE, 'cast then coat').note('관제탑 몸체: 여덟 모, 위로 조금 가늘어진다.'); b.lathe([(1.45, -0.4), (1.38, 0.4), (1.05, 6.0), (1.62, 6.62), (1.62, 6.85)], 8, (TX, TY, 0), math.pi / 8); D.put('tower')
b = D.part('tower_band', 'Tower bands', '#e4702f', ALU, 'form then coat').note('탑의 주황 띠.')
R = lambda z: lerp(1.38, 1.05, (z - 0.4) / 5.6)
b.lathe([(R(5.0) + 0.02, 5.0), (R(5.35) + 0.02, 5.35)], 8, (TX, TY, 0), math.pi / 8); D.put('tower_band')
b = D.part('tower_navy', 'Tower bands', '#23395d', ALU, 'form then coat').note('탑의 남색 띠.'); b.lathe([(R(4.75) + 0.02, 4.75), (R(5.0) + 0.02, 5.0)], 8, (TX, TY, 0), math.pi / 8); D.put('tower_navy')
b = D.part('cab_glass', 'Tower glass', '#38566b', GLASS, 'cut').note('관제실 유리: 위로 벌어진다. 밤에 은은하게 빛난다.'); b.lathe([(1.42, 6.85), (1.72, 8.02)], 8, (TX, TY, 0), math.pi / 8); D.put('cab_glass')
b = D.part('cab_bar', 'Tower glass frame', '#f7f3ea', ALU, 'form then coat').note('관제실 창살.')
for (x0, y0), (x1, y1) in zip(ngon(1.44, 8, math.pi / 8, TX, TY), ngon(1.74, 8, math.pi / 8, TX, TY)): b.beam([x0, y0, 6.83], [x1, y1, 8.04], SQ(0.045))
D.put('cab_bar')
b = D.part('cab_roof', 'Tower roof', '#f7f3ea', ALU, 'form then coat').note('관제실 지붕과 챙.'); b.lathe([(1.95, 8.02), (2.0, 8.12), (1.90, 8.24), (0.9, 8.42)], 8, (TX, TY, 0), math.pi / 8); D.put('cab_roof')
b = D.part('cab_edge', 'Tower roof edge', '#e4702f', ALU, 'form then coat').note('챙의 주황 띠.'); b.lathe([(2.02, 8.07), (2.02, 8.17)], 8, (TX, TY, 0), math.pi / 8); D.put('cab_edge')
b = D.part('antenna', 'Antenna', '#aab0b4', STEEL, 'cut then weld').note('안테나와 레이더 막대.'); b.beam([TX, TY, 8.4], [TX, TY, 9.35], ngon(0.035, 6), up=(0, 1, 0)); b.box(TX - 0.55, TX + 0.55, TY - 0.05, TY + 0.05, 8.72, 8.86); b.beam([TX + 0.7, TY + 0.2, 8.4], [TX + 0.7, TY + 0.2, 9.0], SQ(0.018), up=(0, 1, 0)); D.put('antenna')
b = D.part('beacon', 'Tower beacon', '#ff6a3c', GLASS, 'mold').note('탑 꼭대기의 붉은 등.'); b.lathe([(0.06, 0), (0.10, 0.08), (0.05, 0.17)], 8, (TX, TY, 9.33)); D.put('beacon')
b = D.part('tower_window', 'Tower windows', '#ffe0a6', GLASS, 'cut').note('탑의 세로 창과 문.')
for z in (1.9, 3.1, 4.3): b.box(TX - 0.17, TX + 0.17, TY - R(z) * math.cos(math.pi / 8) - 0.03, TY - 0.7, z - 0.32, z + 0.32)
D.put('tower_window')
b = D.part('tower_door', 'Tower door', '#23395d', ALU, 'form then coat').note('관제탑 문.'); b.box(TX - 0.42, TX + 0.42, TY - 1.36, TY - 0.8, 0.0, 1.35 + 0.0); D.put('tower_door')
b = D.part('link', 'Tower link', '#f1e9d8', '"Plaster" (density: 1200 kg/m3)', '"plastering"').note('건물과 탑을 잇는 낮은 칸.'); b.box(7.4, 8.8, 0.6, 2.6, -0.4, 2.7); D.put('link')
b = D.part('link_roof', 'Link roof', '#23395d', ALU, 'form then coat').note('잇는 칸의 지붕.'); b.box(7.42, 8.75, 0.5, 2.7, 2.7, 2.82); D.put('link_roof')

# ───── 바람 자루 ─────
D.group('sock', (14, 0, 0))
b = D.part('sock_pole', 'Windsock pole', '#f7f3ea', STEEL, 'cut then weld then coat').note('바람 자루 기둥: 높이 4.2.'); b.lathe([(0.10, -0.3), (0.085, 0.4), (0.045, 4.2)], 7); b.box(-0.02, 0.10, -0.02, 0.02, 3.98, 4.02); D.put('sock_pole')
def tube_(x0, r0, z0, x1, r1, z1): return [[[x, r * math.cos(a), z + r * math.sin(a)] for a in (2 * math.pi * k / 9 for k in range(9))] for x, r, z in ((x0, r0, z0), (x1, r1, z1))]
sec = [(0.08, 0.26, 4.0), (0.48, 0.235, 3.99), (0.88, 0.21, 3.95), (1.28, 0.18, 3.88), (1.68, 0.15, 3.78), (2.06, 0.12, 3.66)]
for i in range(5):
    k = 'sock_a' if i % 2 == 0 else 'sock_b'
    if k not in D.parts: D.part(k, 'Windsock cloth', '#e4702f' if i % 2 == 0 else '#f7f1e4', CLOTH, 'cut then sew').note('바람 자루 천: 주황과 흰 줄이 번갈아 나온다. +X로 날린다.')
    skin(D.parts[k], tube_(*sec[i], *sec[i + 1]), (1, 0, 0))
D.put('sock_a'); D.put('sock_b')
# ───── 활주로 등 ─────
D.group('runlight', (18, 0, 0))
b = D.part('run_base', 'Runway light base', '#e4702f', ALU, 'cast then coat').note('활주로 등 받침.'); b.lathe([(0.12, -0.05), (0.11, 0.05), (0.06, 0.09)], 8); D.put('run_base')
b = D.part('run_lens', 'Runway light', '#ffe6b0', GLASS, 'mold').note('활주로 등: 밤에 빛난다.'); b.lathe([(0.055, 0.085), (0.065, 0.13), (0.035, 0.19)], 8); D.put('run_lens')
# ───── 탑승 수속대 ─────
D.group('desk', (20, 0, 0))
b = D.part('desk_body', 'Gate desk', '#f1e9d8', WOOD, 'saw then coat').note('탑승 수속대 몸체: 폭 1.9, 손님은 앞(-Y)에 선다.'); b.box(-0.92, 0.92, -0.26, 0.30, 0.06, 0.86, chamfer=0.01); D.put('desk_body')
b = D.part('desk_front', 'Desk front', '#a87648', WOOD, 'saw then grind').note('앞의 세로 나무 살.')
for i in range(15): x = -0.88 + 0.1257 * i; b.box(x - 0.045, x + 0.045, -0.29, -0.25, 0.10, 0.70)
D.put('desk_front')
b = D.part('desk_band', 'Desk band', '#e4702f', ALU, 'form then coat').note('앞의 주황 띠.'); b.box(-0.93, 0.93, -0.30, -0.25, 0.72, 0.80); D.put('desk_band')
b = D.part('desk_base', 'Desk base', '#23395d', WOOD, 'saw then coat').note('수속대 아랫단.'); b.box(-0.88, 0.88, -0.22, 0.28, 0, 0.07); D.put('desk_base')
b = D.part('desk_top', 'Desk top', '#f7f3ea', STONE, 'cast then grind').note('윗판: 높이 0.90.'); b.box(-0.98, 0.98, -0.36, 0.34, 0.86, 0.90, chamfer=0.01); D.put('desk_top')
b = D.part('monitor', 'Monitors', '#2b3138', PLASTIC, 'injection_mold').note('직원 쪽을 보는 화면 둘과 받침.')
for x in (-0.45, 0.42): b.prism([[0.02, 1.03], [0.05, 1.03], [0.09, 1.30], [0.06, 1.30]], 'yz', x - 0.21, 0.42); b.box(x - 0.03, x + 0.03, 0.02, 0.06, 0.89, 1.06); b.box(x - 0.11, x + 0.11, -0.05, 0.12, 0.89, 0.91)
D.put('monitor')
b = D.part('scanner', 'Pass scanner', '#23395d', PLASTIC, 'injection_mold').note('탑승권을 대는 판.'); b.prism([[-0.30, 0.90], [-0.30, 0.94], [-0.12, 1.02], [-0.10, 1.02], [-0.10, 0.90]], 'yz', -0.09, 0.18); D.put('scanner')
b = D.part('scan_light', 'Scanner light', '#8fe0b0', GLASS, 'mold').note('대면 켜지는 초록 불.'); b.prism([[-0.275, 0.950], [-0.145, 1.008], [-0.147, 1.014], [-0.277, 0.956]], 'yz', -0.06, 0.12); D.put('scan_light')
b = D.part('desk_plant', 'Small vase', '#f7f3ea', CHINA, 'mold').note('작은 꽃병.'); b.lathe([(0.035, 0.90), (0.05, 0.95), (0.03, 1.02), (0.035, 1.04)], 8, (0.82, -0.12, 0)); D.put('desk_plant')
b = D.part('flower', 'Camellia', '#d2413c', '"Flower" (density: 200 kg/m3)', '"growing"').note('동백꽃 세 송이와 잎.')
for x, y, z in ((0.80, -0.14, 1.12), (0.86, -0.10, 1.15), (0.82, -0.07, 1.09)): b.lathe([(0.012, -0.02), (0.038, 0.004), (0.022, 0.026)], 6, (x, y, z))
D.put('flower')
b = D.part('leaf', 'Leaves', '#3f6b3c', '"Leaves" (density: 200 kg/m3)', '"growing"').note('동백 잎.'); b.lathe([(0.02, 1.03), (0.06, 1.07), (0.03, 1.12)], 6, (0.825, -0.11, 0)); D.put('leaf')
b = D.part('stanchion', 'Rope posts', '#d8b45c', '"Brass" (density: 8500 kg/m3)', 'spin').note('줄 서는 기둥 둘.')
for x in (-1.15, 1.15): b.lathe([(0.13, 0.0), (0.12, 0.03), (0.02, 0.05), (0.02, 0.80), (0.045, 0.82), (0.02, 0.88)], 8, (x, -0.95, 0))
D.put('stanchion')
b = D.part('rope', 'Velvet rope', '#b8423c', CLOTH, 'sew').note('기둥에서 수속대로 이어진 줄.')
for x in (-1.15, 1.15): b.sweep(sag([x, -0.95, 0.76], [x * 0.84, -0.27, 0.76], 0.12, 5), SQ(0.014))
D.put('rope')
# ───── 여행 가방 ─────
D.group('suitcase', (23.5, 0, 0))
b = D.part('case', 'Suitcase', '#e4702f', '"Polycarbonate" (density: 1200 kg/m3)', 'thermoform').note('여행 가방: 0.40 x 0.24 x 0.60, 모서리가 둥글다.')
q = lambda w, h, y: [[x, y, 0.36 + z] for x, z in pill(w, h, 2, 0, 0, 0.06)]
skin(b, [q(0.36, 0.56, -0.12), q(0.40, 0.60, -0.095), q(0.40, 0.60, 0.095), q(0.36, 0.56, 0.12)], (0, 1, 0)); D.put('case')
b = D.part('case_rib', 'Case ribs', '#c95a20', '"Polycarbonate" (density: 1200 kg/m3)', 'thermoform').note('가방의 세로 골.')
for x in (-0.12, -0.04, 0.04, 0.12): b.box(x - 0.014, x + 0.014, -0.128, 0.128, 0.13, 0.59)
D.put('case_rib')
b = D.part('case_trim', 'Case trim', '#23395d', ALU, 'form').note('가운데 지퍼 띠와 모서리.'); b.prism([[x, 0.36 + z] for x, z in pill(0.412, 0.612, 2, 0, 0, 0.066)], 'xz', -0.012, 0.024); D.put('case_trim')
b = D.part('case_handle', 'Handle', '#aab0b4', ALU, 'bend').note('빼 올린 손잡이.')
for x in (-0.09, 0.09): b.box(x - 0.009, x + 0.009, 0.065, 0.085, 0.64, 0.92)
b.box(-0.105, 0.105, 0.058, 0.092, 0.92, 0.95, chamfer=0.008); b.box(-0.07, 0.07, -0.02, 0.02, 0.655, 0.685); D.put('case_handle')
b = D.part('case_wheel', 'Wheels', '#2a2a2d', RUBBER, 'mold').note('바퀴 네 개.')
for x in (-0.15, 0.15):
    for y in (-0.075, 0.075): b.prism(ngon(0.032, 6, 0, y, 0.032), 'yz', x - 0.014, 0.028); b.box(x - 0.018, x + 0.018, y - 0.02, y + 0.02, 0.04, 0.075)
D.put('case_wheel')
b = D.part('tag', 'Luggage tag', '#f7f1e4', PAPER, 'cut').note('빈 이름표.'); b.box(0.07, 0.12, -0.05, -0.04, 0.55, 0.65); D.put('tag')
# ───── 대합실 의자 ─────
D.group('lounge', (25.5, 0, 0))
b = D.part('pad', 'Lounge seat', '#31506b', FOAM, 'mold then sew').note('대합실 의자: 세 자리, 간격 0.66, 앉는 높이 0.42.')
PAD = [(0.24, 0.34), (-0.24, 0.34), (-0.275, 0.365), (-0.27, 0.40), (-0.22, 0.425), (0.05, 0.415), (0.24, 0.405)]; BK = [(0.21, 0.44), (0.235, 0.62), (0.275, 0.84), (0.30, 0.875), (0.335, 0.86), (0.33, 0.80), (0.29, 0.60), (0.265, 0.44)]
for x in (-0.66, 0, 0.66): soft(b, PAD, x - 0.30, x + 0.30, 0.03, 0.10); soft(b, BK, x - 0.30, x + 0.30, 0.03, 0.12)
D.put('pad')
b = D.part('lounge_frame', 'Seat frame', '#b7bcc0', STEEL, 'cut then weld').note('의자 가로대, 다리, 팔걸이.'); b.box(-1.0, 1.0, -0.03, 0.05, 0.27, 0.34)
for x in (-0.66, 0.66): b.prism([[-0.27, 0.0], [-0.27, 0.03], [-0.03, 0.10], [-0.03, 0.30], [0.05, 0.30], [0.05, 0.10], [0.29, 0.03], [0.29, 0.0]], 'yz', x - 0.03, 0.06)
for x in (-0.99, -0.33, 0.33, 0.99): b.prism([[0.02, 0.30], [0.07, 0.30], [0.07, 0.58], [0.24, 0.58], [0.24, 0.62], [-0.20, 0.62], [-0.20, 0.585], [0.02, 0.58]], 'yz', x - 0.02, 0.04)
D.put('lounge_frame')
# ───── 안내판 ─────
D.group('board', (28.5, 0, 0))
b = D.part('board_case', 'Departure board', '#23395d', ALU, 'form then coat').note('천장에 매단 빈 안내판: 2.4 x 0.9, 양면. 원점은 천장에 닿는 자리, 판은 아래로.'); b.box(-1.24, 1.24, -0.07, 0.07, -1.42, -0.46, chamfer=0.012, edges='front'); D.put('board_case')
b = D.part('board_face', 'Board face', '#0c1420', GLASS, 'cut').note('글자가 들어갈 어두운 판. 그림은 게임에서 그린다.'); b.box(-1.17, 1.17, -0.078, 0.078, -1.33, -0.53); D.put('board_face')
b = D.part('board_rod', 'Board rods', '#aab0b4', STEEL, 'cut').note('매다는 봉과 위 판.')
for x in (-0.8, 0.8): b.beam([x, 0, -0.47], [x, 0, 0.0], ngon(0.018, 6), up=(0, 1, 0)); b.box(x - 0.06, x + 0.06, -0.06, 0.06, -0.02, 0.0)
D.put('board_rod')
b = D.part('board_strip', 'Board light', '#ffc45c', GLASS, 'mold').note('안내판 위의 가는 불빛.'); b.box(-1.17, 1.17, -0.076, 0.076, -0.505, -0.485); D.put('board_strip')
D.save(); print('천장', [(x, round(wave(x) - 0.2, 2)) for x in (-5.4, -2.7, 0, 2.7, 5.4)])
