"""한옥 마을(카페, 집, 솟을대문, 돌담, 청사초롱 기둥)을 3D Builds 파일로 쓴다. 사용법: python3 generate.py <폴더>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '/root/work/models/lib')
from pd import *
from roof import *
STONE = '"Granite" (density: 2650 kg/m3)'; LIME = '"Lime plaster" (density: 1600 kg/m3)'; PAPER = '"Mulberry paper" (density: 400 kg/m3)'
D = Design(sys.argv[1], '새해 한옥 마을', '왼쪽부터 카페, 집, 솟을대문, 돌담, 청사초롱 기둥')

def grid_door(name, title, w, h, cols, rows, frame=0.06, bar=0.022, thick=0.045, skirt=0.0, bands=None, paper='#f6d9a0'):
    """살창 문짝. 바깥 틀, 살, 그 뒤의 창호지나 유리. 앞이 -Y, 바닥 가운데가 원점이다."""
    p = D.part(name, title, '#7a5233').note('문짝: 나무 틀에 살을 짜 넣었다. 창호지나 유리는 따로 있다.')
    x0, x1, z0, z1 = -w / 2 + frame, w / 2 - frame, frame + skirt, h - frame
    cw = (x1 - x0 - bar * (cols - 1)) / cols
    if bands is None: ys = [z0 + (z1 - z0) * i / rows for i in range(rows + 1)]
    else: ys = [z0 + (z1 - z0) * b for b in bands]
    cells = []
    for i in range(cols):
        cx = x0 + cw / 2 + i * (cw + bar)
        for a, b in zip(ys, ys[1:]):
            a2 = a + (bar / 2 if a > z0 + 1e-6 else 0); b2 = b - (bar / 2 if b < z1 - 1e-6 else 0); cells.append(f'rect({n(cw)}, {n(b2 - a2)}, center: {pt([cx, (a2 + b2) / 2])})')
    p.prism(f'rect({n(w)}, {n(h)}, center: {pt([0, h / 2])})', 'xz', 0, thick, holes=' + '.join(cells))
    q = D.part(name + '_pane', title + ' pane', paper, PAPER, 'cut then glue'); q.box(x0 - 0.01, x1 + 0.01, -0.016, -0.004, z0 - 0.01, z1 + 0.01)
    if skirt: p.prism([[x0 + 0.03, frame + 0.03], [x1 - 0.03, frame + 0.03], [x1 - 0.03, z0 - 0.05], [x0 + 0.03, z0 - 0.05]], 'xz', thick, 0.012)

def plinth(name, x0, x1, y0, y1, top, block=1.25):
    """기단: 속은 한 덩어리, 가장자리는 다듬은 긴 돌."""
    p = D.part(name, 'Stone plinth', '#a49c92', STONE, 'carve').note('기단: 집을 받치는 돌 단.')
    p.box(x0 + 0.1, x1 - 0.1, y0 + 0.1, y1 - 0.1, -0.4, top - 0.012)
    q = D.part(name + '_edge', 'Edge stones', '#aaa196', STONE, 'carve').note('장대석: 가장자리를 두른 긴 돌.')
    g = 0.008
    def line(a, b):
        k = max(1, round((b - a) / block)); return [(a + (b - a) * i / k + g, a + (b - a) * (i + 1) / k - g) for i in range(k)]
    for a, b in line(x0, x1): q.box(a, b, y0, y0 + 0.32, -0.4, top, chamfer=0.022); q.box(a, b, y1 - 0.32, y1, -0.4, top, chamfer=0.022)
    for a, b in line(y0 + 0.32, y1 - 0.32): q.box(x0, x0 + 0.32, a, b, -0.4, top, chamfer=0.022); q.box(x1 - 0.32, x1, a, b, -0.4, top, chamfer=0.022)
    return p, q

def base_stone(top=0.12):
    p = D.part('base_stone', 'Column base stone', '#aaa297', STONE, 'carve').note('주춧돌: 기둥 밑을 받치는 돌.')
    p.raw(f'  sketch foot on xy(-20 mm) {{ outline = rect(400 mm, 400 mm, corner: 0) }}\n  sketch head on xy({n(top)}) {{ outline = rect(290 mm, 290 mm) }}\n  stone = loft([foot, head])')
def column(name, h, w=0.2):
    p = D.part(name, 'Column', '#7b5030').note('네모기둥: 모서리를 접어 다듬었다.')
    a = w / 2; b = a - 0.022
    p.prism([[-b, -a], [b, -a], [a, -b], [a, b], [b, a], [-b, a], [-a, b], [-a, -b]], 'xy', 0, h)

def lantern():
    """청사초롱: 위는 붉은 천, 아래는 푸른 천. 고리 자리(위)가 원점이다."""
    p = D.part('lantern_red', 'Lantern, red cloth', '#d8412f', '"Silk" (density: 300 kg/m3)', 'sew then glue').note('청사초롱의 붉은 윗부분.')
    p.lathe([(0.135, -0.36), (0.150, -0.28), (0.150, -0.18), (0.125, -0.10)], 12)
    p = D.part('lantern_blue', 'Lantern, blue cloth', '#2f63b8', '"Silk" (density: 300 kg/m3)', 'sew then glue').note('청사초롱의 푸른 아랫부분.')
    p.lathe([(0.105, -0.56), (0.128, -0.48), (0.135, -0.36)], 12)
    p = D.part('lantern_rim', 'Lantern frame', '#6e4526').note('등의 나무 테와 고리, 아래의 금빛 술.')
    p.lathe([(0.142, -0.115), (0.142, -0.085), (0.06, -0.05)], 10); p.lathe([(0.118, -0.59), (0.118, -0.56)], 10); p.lathe([(0.012, -0.06), (0.012, 0.0)], 5); 
    p = D.part('lantern_tassel', 'Lantern tassel', '#e0b04a', '"Silk" (density: 300 kg/m3)', 'sew').note('술.')
    p.lathe([(0.03, -0.80), (0.022, -0.64), (0.008, -0.58)], 6)
def hang(at):
    for q in ('lantern_red', 'lantern_blue', 'lantern_rim', 'lantern_tassel'): D.put(q, at)

base_stone(); column('column_tall', 2.72); column('column_low', 2.36, 0.18); lantern()
grid_door('glass_door', 'Glass sliding door', 0.72, 2.02, 2, 4, skirt=0.34, bands=[0, 0.3, 0.6, 0.86, 1], paper='#ffdca0')
grid_door('hall_door', 'Paper hall door', 0.90, 2.02, 4, 5, skirt=0.30, bands=[0, 0.12, 0.44, 0.56, 0.88, 1], paper='#ffe3b4')
grid_door('window', 'Paper window', 1.25, 0.92, 6, 3, bands=[0, 0.18, 0.82, 1], paper='#ffe0aa')
grid_door('room_door', 'Paper room door', 0.70, 1.78, 5, 5, frame=0.055, bar=0.018, skirt=0.24, bands=[0, 0.14, 0.43, 0.57, 0.86, 1], paper='#ffe0aa')
grid_door('small_window', 'Small paper window', 0.86, 0.72, 5, 3, frame=0.05, bar=0.018, bands=[0, 0.2, 0.8, 1], paper='#ffe0aa')

# ───────── 카페 ─────────
D.group('cafe', (0, 0, 0))
X = [-4.4, -1.5, 1.5, 4.4]; YF, YW, YM, YB = -2.6, -1.3, 0.65, 2.6; T = 0.2; F = 0.5
plinth('cafe_plinth', -5.1, 5.1, -3.35, 3.2, T)
D.put('cafe_plinth'); D.put('cafe_plinth_edge')
spots = [(x, y) for x in X for y in (YF, YW, YB)] + [(x, YM) for x in (X[0], X[3])]
for x, y in spots: D.put('base_stone', (x, y, T)); D.put('column_tall', (x, y, T + 0.12))
Z = T + 0.12 + 2.72  # 3.04 기둥 위
p = D.part('cafe_frame', 'Beams and rails', '#7b5030').note('도리와 창방, 문틀, 대들보: 기둥을 서로 잇는 가로 나무.')
for y in (YF, YB): p.box(-4.95, 4.95, y - 0.12, y + 0.12, Z - 0.02, Z + 0.22); p.box(-4.4, 4.4, y - 0.07, y + 0.07, Z - 0.24, Z - 0.06)
for x in (X[0], X[3]): p.box(x - 0.12, x + 0.12, -3.05, 3.05, Z - 0.02, Z + 0.215); p.box(x - 0.07, x + 0.07, YF, YB, Z - 0.24, Z - 0.06)
p.box(-4.4, 4.4, YW - 0.08, YW + 0.08, Z - 0.24, Z + 0.2)
for x in (-4.4, 1.5): p.box(x + 0.09, x + 2.81, YW - 0.07, YW + 0.07, F + 2.06, F + 2.18); p.box(x + 0.09, x + 2.81, YW - 0.07, YW + 0.07, F - 0.02, F + 0.045)
for x in (-1.5, 1.5): p.box(x - 0.13, x + 0.13, YF, YB, Z - 0.06, Z + 0.2)
D.put('cafe_frame')
w = D.part('cafe_walls', 'Plaster walls', '#efe7d8', LIME, 'cast as "Plastering"').note('회벽: 기둥 사이의 흰 벽.')
for a, b in ((X[0], X[1]), (X[2], X[3])): w.box(a, b, YW - 0.03, YW + 0.03, F + 2.1, Z)
for x in (X[0], X[3]): w.box(x - 0.045, x + 0.045, YW, YB, T, Z)
w.box(X[0], X[3], YB - 0.045, YB + 0.045, T, Z)
for x in (X[1], X[2]): w.box(x - 0.04, x + 0.04, YW, YB, T, Z)
D.put('cafe_walls')
c = D.part('cafe_ceiling', 'Ceiling boards', '#b98d5f').note('천장 널.'); c.box(-4.9, 4.9, -3.0, 3.0, Z + 0.17, Z + 0.21); D.put('cafe_ceiling')
s = D.part('cafe_stone_wall', 'Low stone wall', '#a89a88', STONE, 'carve then "stacking"').note('화방벽: 옆과 뒤의 아랫부분을 감싼 돌벽.')
for x, d in ((X[0], -1), (X[3], 1)): s.box(min(x, x + d * 0.14), max(x, x + d * 0.14), YW + 0.12, YB + 0.14, T, 1.18, chamfer=0.02)
s.box(X[0] - 0.14, X[3] + 0.14, YB, YB + 0.14, T, 1.18, chamfer=0.02); D.put('cafe_stone_wall')
r = D.part('cafe_rail_side', 'Wall rails', '#7b5030').note('중방: 돌벽 위의 가로 나무.')
for x in (X[0], X[3]): r.box(x - 0.08, x + 0.08, YW, YB, 1.18, 1.30)
r.box(X[0], X[3], YB - 0.08, YB + 0.08, 1.18, 1.30); D.put('cafe_rail_side')
# 마루: 앞 툇마루와 가운데 대청
m = D.part('maru_edge', 'Porch front beam', '#9a6a40').note('귀틀: 마루 앞 끝의 굵은 나무. 여기에 걸터앉는다. 모서리를 둥글렸다.')
m.box(-4.62, 4.62, -2.86, -2.70, F - 0.15, F, soft=0.03); D.put('maru_edge')
m = D.part('maru_board', 'Porch boards', '#a67648').note('마루 널: 긴 널을 앞뒤로 나란히 깔았다.')
y = -2.695
while y < YW + 0.05: m.box(-4.6, 4.6, y, y + 0.172, F - 0.05, F - 0.004); y += 0.178
m2 = D.part('hall_board', 'Hall boards', '#a67648').note('대청 널.')
y = YW + 0.09
while y < YB - 0.12: m2.box(-1.42, 1.42, y, min(y + 0.236, YB - 0.05), F - 0.05, F - 0.004); y += 0.242
for a in (-1.44, -0.05, 1.34): pass
m2.box(-1.42, 1.42, YW - 0.07, YW + 0.085, F - 0.05, F + 0.022)
D.put('maru_board'); D.put('hall_board')
u = D.part('maru_under', 'Under the porch', '#4a3a2e', LIME, 'cast').note('마루 밑 어두운 벽과 짧은 받침.')
u.box(-4.35, 4.35, YW - 0.05, YW + 0.02, T - 0.02, F - 0.03); u.box(-4.58, 4.58, -2.74, YW + 0.1, F - 0.08, F - 0.03); u.box(-1.46, 1.46, YW, YB - 0.05, F - 0.08, F - 0.03)
for x in (-3.0, 0.0, 3.0): u.box(x - 0.07, x + 0.07, -2.80, -2.66, T - 0.02, F - 0.14)
D.put('maru_under')
st = D.part('step_stone', 'Step stone', '#b0a89c', STONE, 'carve').note('댓돌: 신을 벗고 오르는 돌.'); st.box(-0.5, 0.5, -0.17, 0.17, -0.01, 0.15, soft=0.03)
for x in (-2.95, 2.95): D.put('step_stone', (x, -3.08, T))
for x in (-4.4, 1.5):
    for i in range(4):
        y = YW + (0.032 if i % 2 else -0.022); D.put('glass_door', (x + 1.45 - 1.02 + 0.68 * i, y + 0.02, F + 0.045)); D.put('glass_door_pane', (x + 1.45 - 1.02 + 0.68 * i, y + 0.02, F + 0.045))
for sx in (-1, 1):
    for i in range(4):
        at = (sx * 1.445, YW + 0.10 + 0.47 + 0.915 * i, F); D.put('hall_door', at, (0, 0, 1), (0, -sx, 0) if sx > 0 else (0, 1, 0)); D.put('hall_door_pane', at, (0, 0, 1), (0, -sx, 0) if sx > 0 else (0, 1, 0))
for sx in (-1, 1):
    for y in (-0.33, 1.62): 
        for q in ('window', 'window_pane'): D.put(q, (sx * 4.445, y, 1.42), (0, 0, 1), (0, sx, 0))
for x in (-2.95, 2.95):
    for q in ('window', 'window_pane'): D.put(q, (x, YB + 0.045, 1.42), (0, 0, 1), (-1, 0, 0))
for q in ('window', 'window_pane'): D.put(q, (0, YB - 0.045, 1.62))
b = D.part('name_board', 'Blank name board', '#3f2c1e').note('현판: 글자 없는 빈 판. 글자는 게임에서 그린다.')
b.box(-0.74, 0.74, -0.03, 0.03, -0.19, 0.19); D.put('name_board', (0, YF - 0.17, Z - 0.36), (0, -0.16, 0.987), (1, 0, 0))
b = D.part('name_rim', 'Name board rim', '#a8783f').note('현판 테두리.')
b.prism('rect(1580 mm, 480 mm)', 'xz', -0.02, 0.07, holes='rect(1440 mm, 340 mm)'); D.put('name_rim', (0, YF - 0.17, Z - 0.36), (0, -0.16, 0.987), (1, 0, 0))
# 대청 안: 찻집 탁자
k = D.part('counter', 'Tea counter', '#8c5c38').note('찻집 탁자: 뒤에 선반이 있다.')
k.box(-1.0, 1.0, 1.30, 1.72, F - 0.01, F + 0.78); k.box(-1.08, 1.08, 1.24, 1.78, F + 0.78, F + 0.85, chamfer=0.012)
for z in (1.33,): k.box(-1.3, 1.3, 2.30, 2.55, z, z + 0.04)
D.put('counter')
k = D.part('counter_panel', 'Counter panels', '#b98a57').note('탁자 앞의 밝은 널.')
for x in (-0.75, -0.25, 0.25, 0.75): k.box(x - 0.22, x + 0.22, 1.282, 1.305, F + 0.08, F + 0.70)
D.put('counter_panel')
c = D.part('cup', 'Cup', '#e8e3d6', '"Stoneware" (density: 2300 kg/m3)', '"wheel throwing" then "firing"').note('찻잔.'); c.lathe([(0.035, 0), (0.052, 0.045), (0.050, 0.085), (0.012, 0.078)], 8)
c = D.part('kettle', 'Kettle', '#b07a3e', '"Brass" (density: 8500 kg/m3)', 'spin').note('놋 주전자: 둥근 몸, 뚜껑 꼭지, 주둥이.')
c.lathe([(0.10, 0), (0.135, 0.05), (0.125, 0.12), (0.06, 0.17), (0.02, 0.18), (0.022, 0.205)], 10); c.sweep([[0.11, 0, 0.06], [0.19, 0, 0.12], [0.21, 0, 0.16]], ngon(0.02, 5)); c.sweep([[-0.09, 0, 0.14], [-0.07, 0, 0.27], [0.07, 0, 0.27], [0.09, 0, 0.14]], ngon(0.010, 4), up=(0, 1, 0))
D.put('kettle', (0.45, 1.5, F + 0.85))
for x in (-0.62, -0.46, -0.30): D.put('cup', (x, 1.47, F + 0.85))
for x in (-1.1, -0.95, 0.9, 1.05, 1.18): D.put('cup', (x, 2.42, 1.37))
for x in (-1.5, 1.5): hang((x, YF - 0.36, Z - 0.20))
h = D.part('lantern_hook', 'Lantern hook', '#4a4038', '"Iron" (density: 7800 kg/m3)', 'forge').note('등을 거는 쇠.'); h.box(-0.012, 0.012, -0.02, 0.36, -0.03, 0.0); h.box(-0.008, 0.008, -0.008, 0.008, -0.20, -0.02)
for x in (-1.5, 1.5): D.put('lantern_hook', (x, YF - 0.36, Z - 0.01))
R1 = Roof('cafe', ex=5.62, ey=3.8, eave=2.98, rise=2.25, reach=3.95, segs=4); R1.build(D); R1.rafters(D, 1.30); R1.gable(D)

# ───────── 집 ─────────
D.group('home', (13.5, 0, 0))
X = [-3.4, -1.1, 1.2, 3.4]; YF, YB = -1.55, 1.55; T = 0.24; F = 0.5
plinth('home_plinth', -3.95, 3.95, -2.35, 2.05, T, 1.6); D.put('home_plinth'); D.put('home_plinth_edge')
for x in X:
    for y in (YF, YB): D.put('base_stone', (x, y, T)); D.put('column_low', (x, y, T + 0.12))
Z = T + 0.12 + 2.36  # 2.72
p = D.part('home_frame', 'Beams and rails', '#6f4729').note('도리와 문틀.')
for y in (YF, YB): p.box(-3.85, 3.85, y - 0.11, y + 0.11, Z - 0.02, Z + 0.2); p.box(-3.4, 3.4, y - 0.06, y + 0.06, Z - 0.2, Z - 0.05)
for x in (X[0], X[3]): p.box(x - 0.11, x + 0.11, -1.95, 1.95, Z - 0.02, Z + 0.195); p.box(x - 0.07, x + 0.07, YF, YB, 1.30, 1.42)
for y in (YF,):
    p.box(-3.4, 3.4, y - 0.06, y + 0.06, F - 0.02, F + 0.06); p.box(-3.4, 3.4, y - 0.06, y + 0.06, F + 1.84, F + 1.95)
    for x in (-3.0, -1.52, -0.68, 0.80, 1.55, 3.05): p.box(x - 0.045, x + 0.045, y - 0.055, y + 0.055, F, F + 1.9)
p.box(-3.4, 3.4, YB - 0.07, YB + 0.07, 1.30, 1.42); D.put('home_frame')
w = D.part('home_walls', 'Plaster walls', '#efe6d4', LIME, 'cast as "Plastering"').note('회벽.')
w.box(-3.4, 3.4, YF, YF + 0.05, T, Z); w.box(-3.4, 3.4, YB - 0.045, YB + 0.045, T, Z)
for x in (X[0], X[3]): w.box(x - 0.045, x + 0.045, YF, YB, T, Z)
D.put('home_walls')
s = D.part('home_stone_wall', 'Low stone wall', '#a3937f', STONE, 'carve then "stacking"').note('화방벽.')
for x, d in ((X[0], -1), (X[3], 1)): s.box(min(x, x + d * 0.13), max(x, x + d * 0.13), YF + 0.11, YB + 0.13, T, 1.30, chamfer=0.02)
s.box(X[0] - 0.13, X[3] + 0.13, YB, YB + 0.13, T, 1.30, chamfer=0.02); D.put('home_stone_wall')
m = D.part('home_porch', 'Narrow porch', '#9c6c43').note('쪽마루: 방 앞의 좁은 마루.')
m.box(-3.25, 3.25, -2.16, -2.04, F - 0.12, F, soft=0.025)
for i in range(3): m.box(-3.25, 3.25, -2.035 + 0.135 * i, -1.905 + 0.135 * i, F - 0.045, F - 0.004)
for x in (-3.1, -1.1, 1.2, 3.1): m.box(x - 0.05, x + 0.05, -2.14, -2.05, T - 0.01, F - 0.1)
D.put('home_porch')
for x in (-2.26, 2.3): D.put('step_stone', (x, -2.36, 0.10))
for cx in (-2.26, 0.06, 2.30):
    for dx in (-0.35, 0.35):
        for q in ('room_door', 'room_door_pane'): D.put(q, (cx + dx, YF - 0.005, F + 0.06))
for sx in (-1, 1):
    for q in ('small_window', 'small_window_pane'): D.put(q, (sx * 3.445, 0, 1.55), (0, 0, 1), (0, sx, 0))
for x in (-2.25, 2.3):
    for q in ('small_window', 'small_window_pane'): D.put(q, (x, YB + 0.045, 1.55), (0, 0, 1), (-1, 0, 0))
c = D.part('home_ceiling', 'Eave boards', '#b98d5f').note('처마 안쪽 널.'); c.box(-3.8, 3.8, -1.9, 1.9, Z + 0.15, Z + 0.19); D.put('home_ceiling')
R2 = Roof('home', ex=4.48, ey=2.75, eave=2.66, rise=1.72, reach=3.20, lift=0.36, out=0.17, segs=4, ridge=(0.27, 0.40), low=(0.22, 0.28), section=ROW3); R2.build(D); R2.rafters(D, 1.15, size=0.058); R2.gable(D, 0.36)
c = D.part('chimney', 'Chimney', '#9a5b43', '"Brick" (density: 1900 kg/m3)', 'mold then "stacking"').note('굴뚝: 전돌을 쌓고 위에 작은 기와지붕을 얹었다. 연기는 게임에서 나온다.')
c.box(-0.34, 0.34, -0.34, 0.34, -0.4, 0.30, chamfer=0.03); c.box(-0.26, 0.26, -0.26, 0.26, 0.25, 1.95)
for z in (0.62, 1.02, 1.42, 1.80): c.box(-0.275, 0.275, -0.275, 0.275, z, z + 0.05)
c.box(-0.33, 0.33, -0.33, 0.33, 1.93, 2.02, chamfer=0.02); D.put('chimney', (4.95, 0.55, 0))
c = D.part('chimney_cap', 'Chimney cap', '#4a4f55', TILE, 'mold then "firing"').note('굴뚝 위의 작은 지붕과 항아리 모양 연통.')
c.raw('  sketch low on xy(2020 mm) { outline = rect(840 mm, 840 mm) }\n  sketch rim on xy(2060 mm) { outline = rect(860 mm, 860 mm) }\n  sketch high on xy(2230 mm) { outline = rect(260 mm, 260 mm) }\n  skirt = loft([low, rim])\n  slope = loft([rim, high])')
c.lathe([(0.11, 2.2), (0.15, 2.30), (0.15, 2.40), (0.10, 2.48), (0.12, 2.52)], 10); D.put('chimney_cap', (4.95, 0.55, 0))
c = D.part('chimney_rows', 'Cap tile rows', '#53585f', TILE, 'mold').note('굴뚝 지붕의 기왓골.')
for y in (-0.27, -0.09, 0.09, 0.27):
    t = max(0.0, abs(y) - 0.13); c.sweep([[0.45, y, 2.055], [0.13 + t, y, 2.055 + (0.32 - t) * 0.567]], [[-0.045, -0.03], [-0.03, 0.035], [0.03, 0.035], [0.045, -0.03]])
for a in (0, 90, 180, 270): D.turn('chimney_rows', (4.95, 0.55, 0), a)

# ───────── 솟을대문 ─────────
D.group('gate', (24.0, 0, 0))
g = D.part('gate_plinth', 'Gate stones', '#a49c92', STONE, 'carve').note('문 아래 돌: 기둥 줄마다 하나씩. 길 가운데는 평평해서 걸어 지나간다.')
for sx in (-1, 1): g.box(min(sx * 1.05, sx * 1.62), max(sx * 1.05, sx * 1.62), -0.85, 0.85, -0.4, 0.14, chamfer=0.025)
g.box(-1.06, 1.06, -0.55, 0.55, -0.4, 0.035); D.put('gate_plinth')
column('gate_column', 2.62, 0.22)
for x in (-1.3, 1.3):
    for y in (-0.55, 0.55): D.put('gate_column', (x, y, 0.12))
Z = 2.74
p = D.part('gate_frame', 'Gate beams', '#74492a').note('도리와 창방, 문틀, 홍살: 문 위의 가로 나무와 세로 살.')
for y in (-0.55, 0.55): p.box(-1.62, 1.62, y - 0.11, y + 0.11, Z - 0.02, Z + 0.2); p.box(-1.3, 1.3, y - 0.07, y + 0.07, Z - 0.26, Z - 0.08)
for x in (-1.3, 1.3): p.box(x - 0.08, x + 0.08, -0.9, 0.9, Z - 0.2, Z + 0.02)
p.box(-1.3, 1.3, 0.47, 0.63, 2.18, 2.34)
for sx in (-1, 1): p.box(min(sx * 1.10, sx * 1.22), max(sx * 1.10, sx * 1.22), 0.48, 0.62, 0.12, 2.2)
for i in range(9): x = -1.04 + 0.26 * i; p.box(x - 0.016, x + 0.016, 0.53, 0.57, 2.3, Z - 0.2)
D.put('gate_frame')
w = D.part('gate_walls', 'Gate side walls', '#a3937f', STONE, 'carve then "stacking"').note('문 양옆 돌벽: 담과 이어진다.')
for sx in (-1, 1): w.box(min(sx * 1.24, sx * 1.60), max(sx * 1.24, sx * 1.60), -0.5, 0.5, 0.1, 1.12, chamfer=0.02)
D.put('gate_walls')
w = D.part('gate_plaster', 'Gate side plaster', '#efe6d4', LIME, 'cast as "Plastering"').note('문 양옆 흰 벽.')
for sx in (-1, 1): w.box(min(sx * 1.27, sx * 1.35), max(sx * 1.27, sx * 1.35), -0.5, 0.5, 1.1, Z)
for sx in (-1, 1): w.box(min(sx * 1.35, sx * 1.52), max(sx * 1.35, sx * 1.52), -0.04, 0.04, 1.1, Z)
D.put('gate_plaster')
d = D.part('gate_leaf', 'Door leaf', '#80502d').note('문짝: 두꺼운 널을 이어 붙이고 띠장을 댔다. 경첩 쪽이 원점이다.')
for i in range(5): d.box(0.004 + 0.212 * i, 0.208 + 0.212 * i, -0.035, 0.02, 0.0, 2.05)
for z in (0.25, 0.98, 1.72): d.box(0.03, 1.03, 0.015, 0.06, z, z + 0.11)
q = D.part('gate_studs', 'Door studs and ring', '#b08a4a', '"Brass" (density: 8500 kg/m3)', 'forge').note('문 장식: 둥근 못머리와 문고리 받침.')
for z in (0.30, 1.03, 1.77):
    for x in (0.106, 0.318, 0.53, 0.742, 0.954): q.prism(ngon(0.026, 6, 0, x, z), 'xz', 0.034, 0.014)
q.prism(ngon(0.085, 10, 0, 0.90, 1.28), 'xz', 0.034, 0.012)
q.sweep([[0.90 + 0.05 * math.cos(a), -0.055, 1.22 + 0.05 * math.sin(a)] for a in [math.pi * (0.5 + 2 * i / 7) for i in range(7)]], ngon(0.009, 4), up=(0, 1, 0))
for sx, deg in ((-1, 78), (1, 102)):
    a = math.radians(deg); xa = (math.cos(a), math.sin(a), 0)
    for q in ('gate_leaf', 'gate_studs'):
        if sx < 0: D.put(q, (-1.08, 0.60, 0.07), (0, 0, 1), xa)
        else: D.put(q, (1.08, 0.60, 0.07), (0, 0, 1), (-xa[0], -xa[1], 0), mirror='yz')
c = D.part('gate_ceiling', 'Gate ceiling', '#b98d5f').note('문 천장 널.'); c.box(-1.7, 1.7, -0.95, 0.95, Z + 0.16, Z + 0.2); D.put('gate_ceiling')
R3 = Roof('gate', hip=False, ex=2.0, ey=1.55, eave=2.72, rise=1.02, reach=2.10, lift=0.20, out=0.08, step=0.28, segs=3, ridge=(0.25, 0.36), low=(0.21, 0.26), sag=0.08, section=ROW3, curve=0.30); R3.build(D); R3.rafters(D, 0.85, size=0.052); R3.gable(D, 0.52)

# ───────── 돌담 한 칸 ─────────
D.group('wall', (31.0, 0, 0))
w = D.part('yard_wall', 'Yard wall', '#a89880', STONE, 'carve then "stacking"').note('돌담: 돌과 흙을 켜켜이 쌓았다. 길이 4 m, 양 끝을 이어 붙일 수 있다.')
w.prism([[-0.24, -0.4], [0.24, -0.4], [0.215, 0.42], [-0.215, 0.42]], 'yz', -2.0, 4.0); w.prism([[-0.195, 0.40], [0.195, 0.40], [0.18, 1.36], [-0.18, 1.36]], 'yz', -2.0, 4.0); D.put('yard_wall')
c = D.part('wall_cap', 'Wall tile bed', '#3a3e44', TILE, 'mold').note('담 위 지붕의 바닥.')
c.prism([[-0.40, 1.375], [0.40, 1.375], [0.41, 1.415], [0.0, 1.61], [-0.41, 1.415]], 'yz', -2.0, 4.0); D.put('wall_cap')
c = D.part('wall_rows', 'Wall tile rows', '#4a4f55', TILE, 'mold').note('담 위의 기왓골.')
for i in range(16): c.beam([-1.875 + 0.25 * i, -0.44, 1.41], [-1.875 + 0.25 * i, -0.03, 1.605], [[-0.062, -0.03], [-0.038, 0.05], [0.038, 0.05], [0.062, -0.03]])
D.put('wall_rows'); D.turn('wall_rows', deg=180)
c = D.part('wall_ridge', 'Wall ridge', '#54595f', TILE, 'mold').note('담 위의 용마루.'); c.prism([[-0.085, 1.57], [0.085, 1.57], [0.085, 1.65], [0.05, 1.70], [-0.05, 1.70], [-0.085, 1.65]], 'yz', -2.0, 4.0); D.put('wall_ridge')
c = D.part('wall_round', 'Wall eave tile', '#5b6168', TILE, 'mold').note('담 처마의 둥근 막새.'); c.prism(ngon(0.066, 6, 0), 'xz', 0, 0.02)
for i in range(16):
    x = -1.875 + 0.25 * i; D.put('wall_round', (x, -0.452, 1.425)); D.put('wall_round', (x, 0.452, 1.425), (0, 0, 1), (-1, 0, 0))

# ───────── 청사초롱 기둥 ─────────
D.group('post', (34.5, 0, 0))
p = D.part('post_stone', 'Post stone', '#a9a196', STONE, 'carve').note('기둥 밑돌.'); p.lathe([(0.20, -0.4), (0.19, 0.10), (0.15, 0.16)], 8); D.put('post_stone')
p = D.part('post_wood', 'Lantern post', '#7b5030').note('등을 거는 나무 기둥과 팔.')
p.lathe([(0.062, 0.14), (0.05, 2.46)], 8); p.lathe([(0.075, 2.44), (0.075, 2.50), (0.02, 2.60)], 8); p.sweep([[-0.16, 0, 2.30], [0.0, 0, 2.33], [0.26, 0, 2.38], [0.46, 0, 2.37], [0.52, 0, 2.40]], [[-0.026, -0.03], [0.026, -0.03], [0.026, 0.03], [-0.026, 0.03]]); p.sweep([[0.02, 0, 1.98], [0.15, 0, 2.18], [0.30, 0, 2.37]], [[-0.018, -0.02], [0.018, -0.02], [0.018, 0.02], [-0.018, 0.02]]); D.put('post_wood')
hang((0.42, 0, 2.36))
D.save()
print('roof ends', R1.ends, R2.ends)
