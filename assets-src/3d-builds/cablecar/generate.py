"""케이블카(캐빈, 지주, 승강장)를 3D Builds 파일로 쓴다. 앞이 -Y. 줄은 가운데에서 양쪽 1.9 m에 있다."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../plane'))
from vkit import *
D = Design(sys.argv[1], '새해 케이블카', '창이 큰 캐빈, 지주, 큰 도르래가 있는 승강장')
LINE = 1.90
# ───── 캐빈: 바닥 윗면이 0, 줄(매단 축)은 3.75 ─────
D.group('cabin')
HANG = 3.75
OUTER = [(-0.14, 1.60, 0.40), (0.10, 1.84, 0.44), (0.66, 1.93, 0.46), (0.80, 1.945, 0.46), (1.92, 1.86, 0.44), (2.20, 1.66, 0.40), (2.32, 1.20, 0.30)]
INNER = [(0.0, 1.74, 0.41), (0.12, 1.77, 0.41), (0.66, 1.85, 0.42), (0.80, 1.865, 0.42), (1.92, 1.78, 0.40), (2.16, 1.58, 0.36), (2.22, 1.30, 0.30)]
lay = lambda w, z, r: [[x, y, z] for x, y in pill(w, w, 3, 0, 0, r)]
WZ = (0.76, 1.94)
def win(w0, w1): return [[-w0 / 2, WZ[0] + 0.08], [-w0 / 2 + 0.08, WZ[0]], [w0 / 2 - 0.08, WZ[0]], [w0 / 2, WZ[0] + 0.08], [w1 / 2, WZ[1] - 0.08], [w1 / 2 - 0.08, WZ[1]], [-w1 / 2 + 0.08, WZ[1]], [-w1 / 2, WZ[1] - 0.08]]
for name, col, side_ in (('body_low', '#e4702f', 'above'), ('body_up', '#f4ecdc', 'below')):
    b = D.part(name, 'Cabin body', col, '"Fiberglass" (density: 1850 kg/m3)', 'layup').note('둥근 캐빈의 아래(주황)와 위(크림). 네 면에 큰 창이 뚫려 있다.')
    skin(b, [lay(w, z, r) for z, w, r in OUTER], (0, 0, 1)); skin(b, [lay(w, z, r) for z, w, r in INNER], (0, 0, 1), cut=True)
    b.raw(f'  sketch front_win on xz {{ outline = polygon({pts(win(1.42, 1.34))}) }}\n  front_back = cut(front_win)\n  sketch side_win on yz {{ outline = polygon({pts(win(1.42, 1.34))}) }}\n  sides = cut(side_win)\n  color_line = cut({side_}: xy({n(0.66)}))'); D.put(name)
b = D.part('belt', 'Navy belt', '#23395d', ALU, 'form then coat').note('허리의 남색 띠와 창 밑 턱.'); b.prism(pill(1.965, 1.965, 3, 0, 0, 0.47), 'xy', 0.62, 0.09, holes=f'polygon({pts(pill(1.83, 1.83, 3, 0, 0, 0.42))})'); D.put('belt')
b = D.part('win_trim', 'Window trim', '#d5d9db', ALU, 'form').note('창 테 네 개.')
big = [[x * 1.05, 1.35 + (z - 1.35) * 1.055] for x, z in win(1.42, 1.34)]; hole_ = [[x * 0.985, 1.35 + (z - 1.35) * 0.985] for x, z in win(1.42, 1.34)]
b.prism(big, 'xz', 0.885, 0.095, holes=f'polygon({pts(hole_)})')
for a in (0, 90, 180, 270): D.turn('win_trim', (0, 0, 0), a)
b = D.part('door', 'Cabin door', '#cfd3d5', ALU, 'form').note('왼쪽(+X)의 미닫이문: 문틈, 레일, 손잡이. 닫혀 있다.')
for y in (-0.47, 0.47): b.prism([[0.865, 0.02], [0.935, 0.12], [0.975, 0.66], [0.985, 0.80], [0.955, 1.92], [0.88, 1.92], [0.84, 0.80], [0.82, 0.02]], 'xz', -y - 0.010, 0.020)
b.box(0.93, 0.975, -0.90, 0.60, 1.985, 2.025); b.box(0.955, 1.01, 0.30, 0.34, 0.80, 1.10, chamfer=0.008, edges='right'); D.put('door')
b = D.part('floor', 'Cabin floor', '#6b5442', RUBBER, 'cut').note('바닥판.'); b.prism(pill(1.72, 1.72, 3, 0, 0, 0.40), 'xy', -0.01, 0.018); D.put('floor')
b = D.part('seat', 'Cabin seats', '#31506b', FOAM, 'mold then sew').note('나란히 앉는 두 자리: 앞(-Y)을 본다. 앉는 높이 0.42, 간격 0.66.')
S = [(0.22, 0.32), (-0.22, 0.32), (-0.265, 0.345), (-0.26, 0.385), (-0.22, 0.422), (0.0, 0.424), (0.22, 0.41)]; K = [(0.205, 0.42), (0.215, 0.60), (0.24, 0.80), (0.265, 0.90), (0.30, 0.92), (0.325, 0.89), (0.315, 0.60), (0.31, 0.42)]
for x in (-0.33, 0.33): soft(b, [(a + 0.42, c) for a, c in S], x - 0.325, x + 0.325, 0.035, 0.12); soft(b, [(a + 0.42, c) for a, c in K], x - 0.325, x + 0.325, 0.035, 0.12)
D.put('seat')
b = D.part('seat_box', 'Seat base', '#f4ecdc', '"Fiberglass" (density: 1850 kg/m3)', 'layup').note('의자 받침.'); b.box(-0.66, 0.66, 0.24, 0.84, 0.0, 0.33, chamfer=0.02); D.put('seat_box')
b = D.part('rail', 'Hand rails', '#cfd3d5', STEEL, 'bend then weld').note('앞창과 옆창의 손잡이 봉.')
b.beam([-0.62, -0.86, 0.90], [0.62, -0.86, 0.90], ngon(0.016, 6))
for x in (-0.6, 0.6): b.box(x - 0.01, x + 0.01, -0.92, -0.85, 0.885, 0.915)
b.beam([-0.86, -0.55, 0.90], [-0.86, 0.45, 0.90], ngon(0.016, 6)); D.put('rail')
b = D.part('lamp', 'Cabin lamp', '#fff0cf', GLASS, 'mold').note('천장 등.'); b.lathe([(0.12, 2.17), (0.15, 2.24)], 10); D.put('lamp')
b = D.part('roof_cap', 'Roof cap', '#23395d', ALU, 'form then coat').note('지붕 덮개와 매다는 자리.'); b.prism(pill(1.05, 1.05, 3, 0, 0, 0.28), 'xy', 2.30, 0.055); b.lathe([(0.24, 2.34), (0.16, 2.46)], 8); D.put('roof_cap')
b = D.part('hanger', 'Hanger arm', '#d5d9db', STEEL, 'bend then weld then coat').note('줄에 매다는 팔: 바깥쪽(+X)으로 굽어 줄을 비켜 간다.')
b.sweep([[0, 0, 2.40], [0.02, 0, 2.58], [0.24, 0, 2.86], [0.24, 0, 3.52], [0.10, 0, 3.72]], [[-0.07, -0.045], [0.07, -0.045], [0.07, 0.045], [-0.07, 0.045]], up=(0, 1, 0)); D.put('hanger')
b = D.part('grip', 'Cable grip', '#3a4046', STEEL, 'forge then machine').note('줄을 무는 집게: 원점이 줄의 가운데.'); b.box(-0.055, 0.14, -0.20, 0.20, HANG + 0.035, HANG + 0.12, chamfer=0.015); b.box(0.045, 0.14, -0.16, 0.16, HANG - 0.09, HANG + 0.05)
for y in (-0.16, 0.16): b.prism(ngon(0.065, 8, 0, y, HANG + 0.10), 'yz', -0.05, 0.035)
D.put('grip')

# ───── 지주 ─────
D.group('tower', (6, 0, 0))
RY = 10.75
b = D.part('foot', 'Tower footing', '#a59a8c', STONE, 'cast').note('콘크리트 기초: 땅 아래로 0.5.'); b.box(-0.75, 0.75, -0.75, 0.75, -0.5, 0.35, chamfer=0.08); D.put('foot')
b = D.part('shaft', 'Tower shaft', '#f4ecdc', STEEL, '"rolling" then weld then coat').note('지주 기둥: 위로 가늘어진다.'); b.lathe([(0.40, 0.33), (0.37, 0.45), (0.22, 10.05)], 12); D.put('shaft')
b = D.part('shaft_band', 'Tower bands', '#e4702f', ALU, 'form then coat').note('기둥의 주황 띠.')
r_ = lambda z: lerp(0.37, 0.22, (z - 0.45) / 9.6)
for z in (8.2, 8.75): b.lathe([(r_(z) + 0.008, z), (r_(z + 0.3) + 0.008, z + 0.3)], 12)
D.put('shaft_band')
b = D.part('arm', 'Cross arm', '#23395d', STEEL, 'cut then weld then coat').note('줄을 받치는 가로 팔.'); b.prism([[-1.78, 10.16], [-0.3, 9.90], [0.3, 9.90], [1.78, 10.16], [1.78, 10.34], [-1.78, 10.34]], 'xz', -0.13, 0.26); b.box(-0.10, 0.10, -0.10, 0.10, 10.3, 11.0)
for s in (-1, 1): b.box(s * 1.72 - 0.05, s * 1.72 + 0.05, -0.75, 0.75, 10.34, 10.48); b.beam([0, 0, 10.92], [s * 1.70, 0, 10.36], SQ(0.022), up=(0, 1, 0))
D.put('arm')
b = D.part('sheave', 'Support wheels', '#3a4046', RUBBER, 'mold').note('줄을 받치는 바퀴 넷 한 묶음: 윗면이 줄 밑에 닿는다.')
for y in (-0.60, -0.20, 0.20, 0.60): b.prism(ngon(0.165, 10, 0, y, RY - 0.195), 'yz', -0.045, 0.09)
b.box(-0.20, -0.07, -0.70, 0.70, RY - 0.24, RY - 0.15)
D.put('sheave', (LINE, 0, 0)); D.turn('sheave', (-LINE, 0, 0), 180)
b = D.part('ladder', 'Ladder', '#aab0b4', STEEL, 'cut then weld').note('점검용 사다리.')
for x in (-0.17, 0.17): b.beam([x, 0.50, 0.6], [x, 0.36, 10.0], SQ(0.016), up=(1, 0, 0))
for i in range(22): t = (i + 0.5) / 22; b.box(-0.17, 0.17, lerp(0.50, 0.36, t) - 0.010, lerp(0.50, 0.36, t) + 0.010, lerp(0.6, 10.0, t) - 0.010, lerp(0.6, 10.0, t) + 0.010)
D.put('ladder')
b = D.part('top_lamp', 'Tower lamp', '#ff6a3c', GLASS, 'mold').note('꼭대기의 붉은 등.'); b.lathe([(0.06, 10.98), (0.09, 11.06), (0.04, 11.15)], 8); D.put('top_lamp')

# ───── 승강장 ─────
D.group('station', (16, 0, 0))
FL, RS = 0.40, 4.32       # 바닥, 줄 높이: 캐빈 바닥은 0.57이 된다
WC = 0.75                 # 도르래 가운데 y
b = D.part('base', 'Station base', '#a59a8c', STONE, 'cast').note('승강장 기초: 땅 아래로 0.4.'); b.box(-4.0, 4.0, -3.0, 3.0, -0.4, FL - 0.06); D.put('base')
b = D.part('floor_boards', 'Station floor', '#b08a62', WOOD, 'saw then grind').note('나무 바닥: 윗면 0.40.'); b.box(-4.05, 4.05, -3.05, 3.05, FL - 0.06, FL, chamfer=0.012); D.put('floor_boards')
b = D.part('lane', 'Cabin lanes', '#e0b45a', RUBBER, 'mold').note('캐빈이 지나는 자리의 노란 줄.')
for s in (-1, 1):
    for x in (0.86, 2.94): b.box(s * x - 0.04, s * x + 0.04, -3.0, 0.75, FL - 0.01, FL + 0.005)
D.put('lane')
b = D.part('steps', 'Front steps', '#a59a8c', STONE, 'cast').note('앞 가운데 계단: 폭 1.5.'); b.box(-0.75, 0.75, -3.70, -3.0, -0.4, 0.13); b.box(-0.75, 0.75, -3.36, -3.0, -0.4, 0.27); D.put('steps')
b = D.part('posts', 'Station posts', '#7d5a3d', '"Glulam" (density: 480 kg/m3)', 'glue then grind').note('굵은 나무 기둥 여섯과 도리.')
for x in (-3.75, 3.75):
    for y in (-2.75, 0.0, 2.75): b.box(x - 0.13, x + 0.13, y - 0.13, y + 0.13, FL - 0.02, 5.20); b.box(x - 0.18, x + 0.18, y - 0.18, y + 0.18, FL, FL + 0.20)
    b.box(x - 0.11, x + 0.11, -3.35, 3.35, 5.15, 5.38)
    for y0, s in ((-2.75, 1), (0, -1), (0, 1), (2.75, -1)): b.beam([x, y0 + s * 0.1, 4.45], [x, y0 + s * 0.78, 5.17], SQ(0.055), up=(1, 0, 0))
D.put('posts')
def arch(h, x): return 5.36 + h * (1 - (x / 4.6) ** 2)
AX = [-4.6 + 9.2 * i / 16 for i in range(17)]
b = D.part('truss', 'Roof ribs', '#7d5a3d', '"Glulam" (density: 480 kg/m3)', 'glue then grind').note('둥근 지붕의 나무 살과 도르래를 매단 들보.')
for y in (-2.75, 0.0, 2.75): b.prism([[x, arch(1.05, x) - 0.02] for x in AX if abs(x) < 4.1] + [[x, arch(1.05, x) - 0.20] for x in reversed(AX) if abs(x) < 4.1], 'xz', -y - 0.08, 0.16)
b.box(-3.75, 3.75, WC - 0.16, WC + 0.16, 5.12, 5.42); D.put('truss')
b = D.part('roof', 'Station roof', '#f4ecdc', ALU, 'form then coat').note('둥근 지붕: 안쪽은 나무 널.'); b.prism([[x, arch(1.05, x) + 0.10] for x in AX] + [[x, arch(1.05, x) - 0.03] for x in reversed(AX)], 'xz', -3.5, 7.0); D.put('roof')
b = D.part('roof_edge', 'Roof edge', '#e4702f', ALU, 'form then coat').note('지붕 앞뒤의 주황 테.')
for y in (3.50, -3.56): b.prism([[x, arch(1.05, x) + 0.13] for x in AX] + [[x, arch(1.05, x) - 0.07] for x in reversed(AX)], 'xz', y, 0.06)
D.put('roof_edge')
b = D.part('back_wall', 'Back wall', '#f1e4c8', WOOD, 'saw then coat').note('뒷벽: 창 세 개가 뚫려 있다.')
hole3 = lambda c, w, z0, z1: f'polygon({pts(pill(w, z1 - z0, 2, c, (z0 + z1) / 2, 0.08))})'
b.prism([[-3.7, FL], [3.7, FL], [3.7, 5.20], [-3.7, 5.20]], 'xz', -2.80, 0.08, holes=f'({hole3(-2.45, 1.7, 1.5, 2.9)} + {hole3(0, 1.9, 1.5, 2.9)} + {hole3(2.45, 1.7, 1.5, 2.9)})'); D.put('back_wall')
b = D.part('back_low', 'Lower boards', '#4f7f86', WOOD, 'saw then coat').note('뒷벽과 옆벽 아래의 청록 널, 창틀.')
b.box(-3.7, 3.7, 2.68, 2.90, FL, 1.25); b.box(-3.7, 3.7, 2.66, 2.92, 1.25, 1.32)
for c, w in ((-2.45, 1.7), (0, 1.9), (2.45, 1.7)): b.box(c - 0.025, c + 0.025, 2.70, 2.82, 1.5, 2.9); b.box(c - w / 2, c + w / 2, 2.70, 2.82, 2.38, 2.42)
for s in (-1, 1): b.box(s * 3.75 - 0.05, s * 3.75 + 0.05, 0.13, 2.62, FL, 1.25); b.box(s * 3.75 - 0.08, s * 3.75 + 0.08, 0.13, 2.62, 1.25, 1.32)
D.put('back_low')
b = D.part('side_rail', 'Side rails', '#a87648', WOOD, 'saw then grind').note('앞쪽 옆 난간.')
for s in (-1, 1):
    for z in (0.82, 1.24): b.box(s * 3.75 - 0.03, s * 3.75 + 0.03, -2.62, -0.13, z, z + 0.08)
    b.box(s * 3.75 - 0.035, s * 3.75 + 0.035, -1.41, -1.34, FL, 1.30)
D.put('side_rail')
b = D.part('bull_rim', 'Big wheel rim', '#e4702f', STEEL, 'cast then machine then coat').note('큰 도르래 테: 줄이 감기는 홈이 있다. 축은 위아래.')
circ = lambda r, z, k=28: [[r * math.cos(2 * math.pi * i / k), WC + r * math.sin(2 * math.pi * i / k), z] for i in range(k)]
skin(b, [circ(LINE + 0.05, RS - 0.10), circ(LINE - 0.035, RS - 0.012), circ(LINE - 0.035, RS + 0.012), circ(LINE + 0.05, RS + 0.10)], (0, 0, 1)); skin(b, [circ(LINE - 0.20, RS - 0.11), circ(LINE - 0.20, RS + 0.11)], (0, 0, 1), cut=True); D.put('bull_rim')
b = D.part('bull_spoke', 'Big wheel spokes', '#f4ecdc', STEEL, 'cut then weld then coat').note('도르래 살 여덟과 가운데 통.')
for k in range(4):
    a = math.pi * k / 4 + 0.2; c, s = math.cos(a), math.sin(a); R_ = LINE - 0.16; b.prism([[c * R_ - s * 0.045, WC + s * R_ + c * 0.045], [-c * R_ - s * 0.045, WC - s * R_ + c * 0.045], [-c * R_ + s * 0.045, WC - s * R_ - c * 0.045], [c * R_ + s * 0.045, WC + s * R_ - c * 0.045]], 'xy', RS - 0.05 + 0.0005 * k, 0.10)
b.lathe([(0.26, RS - 0.13), (0.26, RS + 0.13)], 12, (0, WC, 0)); D.put('bull_spoke')
b = D.part('drive', 'Drive housing', '#23395d', STEEL, 'cast then coat').note('도르래 축과 구동기 상자.'); b.lathe([(0.12, RS - 0.2), (0.12, 5.2)], 10, (0, WC, 0)); b.box(-0.55, 0.55, WC - 0.38, WC + 0.38, 4.66, 5.14, chamfer=0.04, edges='bottom'); D.put('drive')
b = D.part('rope', 'Haul rope', '#3f4246', STEEL, '"twisting"').note('승강장 안의 줄: 도르래에서 앞 끝(-3.5)까지. 밖의 줄은 게임에서 그린다.')
for s in (-1, 1): b.beam([s * LINE, WC, RS], [s * LINE, -3.5, RS], ngon(0.026, 5))
D.put('rope')
b = D.part('ceiling_lamp', 'Station lamps', '#ffe2a8', GLASS, 'mold').note('천장에 매단 등.'); b.lathe([(0.06, -0.24), (0.14, -0.16), (0.14, -0.05), (0.05, 0.02)], 8)
b2 = D.part('lamp_cap', 'Lamp caps', '#23395d', STEEL, 'spin then coat').note('등갓과 줄.'); b2.lathe([(0.20, -0.02), (0.05, 0.09)], 8); b2.box(-0.01, 0.01, -0.01, 0.01, 0.08, 0.72)
for x, y in ((0, -2.4), (-3.1, -1.4), (3.1, -1.4), (0, 2.35)): D.put('ceiling_lamp', (x, y, 4.55 if x else 4.95)); D.put('lamp_cap', (x, y, 4.55 if x else 4.95))
b = D.part('sign', 'Blank sign', '#23395d', WOOD, 'saw then coat').note('앞 지붕 밑의 빈 간판.'); b.box(-1.7, 1.7, -3.50, -3.42, 5.40, 6.02, chamfer=0.015, edges='front'); D.put('sign')
b = D.part('panel', 'Control desk', '#e6dfd0', STEEL, 'bend then coat').note('뒤쪽 구석의 조작대.'); b.prism([[2.60, FL], [2.60, 1.45], [2.40, 1.36], [2.18, 1.24], [2.18, FL]], 'yz', -3.35, 0.8); D.put('panel')
b = D.part('panel_lamp', 'Desk buttons', '#8fe0b0', GLASS, 'mold').note('조작대의 불빛 단추.')
for i in range(3): x = -3.17 + 0.2 * i; b.prism([[2.27, 1.292], [2.35, 1.332], [2.345, 1.345], [2.265, 1.305]], 'yz', x, 0.09)
D.put('panel_lamp')
b = D.part('bench', 'Waiting bench', '#b98a5c', WOOD, 'saw then grind').note('뒷벽 앞 긴 의자: 앉는 높이 0.42.'); b.box(1.2, 3.3, 2.22, 2.62, FL + 0.375, FL + 0.42, chamfer=0.008)
for x in (1.4, 3.1): b.box(x - 0.03, x + 0.03, 2.28, 2.60, FL, FL + 0.38)
D.put('bench')
D.save()
