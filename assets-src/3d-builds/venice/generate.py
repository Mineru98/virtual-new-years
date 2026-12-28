"""베네치아: 물가의 궁전 집 두 가지, 아치 돌다리, 줄무늬 말뚝, 가면, 가면 공방 탁자."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nationkit import *
D = Place(sys.argv[1], '베네치아의 새해', '왼쪽부터 궁전 집 a와 b, 아치 다리, 배 말뚝, 가면, 가면 공방 탁자')

def chimney(name, h=1.5):
    p = D.new(name, 'Funnel chimney', '#c98a6a', TILE, 'mold', '베네치아 굴뚝: 위가 넓은 깔때기 모양.')
    p.box(-0.26, 0.26, -0.26, 0.26, 0, h); q = D.new(name + '_top', 'Chimney funnel', '#e2d3bd', PLASTER, 'mold'); q.lathe([(0.26, h - 0.05), (0.52, h + 0.62), (0.52, h + 0.74), (0.30, h + 0.86)], 8)
def put_chimney(name, at): D.put(name, at); D.put(name + '_top', at)

# ───────── 궁전 집 a: 붉은 회벽, 뾰족한 물결 아치 ─────────
D.group('palazzo-a')
hx, y0, y1 = 4.3, -2.75, 2.75
b = D.new('pa_body', 'Palace body', '#c4735c', PLASTER, '"plastering"', '붉은 회벽 몸체. 물속까지 내려가는 돌 기초, 층마다 돌 띠, 처마 돌림띠.')
mass(b, -hx, hx, y0, y1, [(0.10, -1.5), (0.10, 0.42), (0.02, 0.50), (0, 0.52), (0, 9.55)]); D.put('pa_body')
b = D.new('pa_trim', 'White stone bands', '#e8e0cf', STONE, 'carve', '흰 돌 띠와 처마 돌림띠, 모서리 돌.')
for z, o, t in ((3.25, 0.09, 0.20), (6.95, 0.09, 0.18)): b.box(-hx - o, hx + o, y0 - o, y1 + o, z, z + t)
mass(b, -hx, hx, y0, y1, [(0.02, 9.50), (0.06, 9.52), (0.10, 9.72), (0.30, 9.86), (0.34, 10.02), (0.34, 10.10)])
quoins(b, -hx, hx, y0, 7, 0.52, 3.25); quoins(b, -hx, hx, y0, 8, 3.45, 6.95); quoins(b, -hx, hx, y0, 6, 7.13, 9.50); D.put('pa_trim')
b = D.new('pa_dentil', 'Cornice block', '#e8e0cf', STONE, 'carve', '처마 밑에 늘어선 작은 돌.'); b.box(-0.10, 0.10, -0.24, 0, 0, 0.17)
for i in range(16): D.put('pa_dentil', (-4.1 + 8.2 * i / 15, y0 - 0.07, 9.70))
b = D.new('pa_roof', 'Tile roof', '#b5614a', TILE, 'mold then "firing"', '낮은 모임지붕.'); rings(b, [(-hx - 0.36, hx + 0.36, y0 - 0.36, y1 + 0.36, 10.10), (-hx - 0.36, hx + 0.36, y0 - 0.36, y1 + 0.36, 10.18), (-1.7, 1.7, -0.04, 0.04, 11.35)]); D.put('pa_roof')
chimney('pa_chimney'); put_chimney('pa_chimney', (-3.0, 0.9, 10.2)); put_chimney('pa_chimney', (3.2, 0.2, 10.0))
b = D.new('brick_patch', 'Bare brick patch', '#a2604a', TILE, 'mold', '회벽이 벗겨져 드러난 벽돌.')
b.prism([[-0.75, 0], [0.62, 0], [0.80, 0.34], [0.52, 0.62], [0.58, 0.95], [0.16, 0.80], [-0.10, 1.18], [-0.46, 0.92], [-0.52, 0.55], [-0.86, 0.40]], 'xz', 0, 0.018)
D.put('brick_patch', (-3.1, y0, 0.52)); D.put('brick_patch', (3.55, y0, 0.52), mirror='yz'); D.put('brick_patch', (hx, 1.2, 0.52), (0, 0, 1), (0, 1, 0)); D.put('brick_patch', (-hx, -1.3, 0.52), (0, 0, 1), (0, -1, 0))
# 주층의 다섯 칸 아치 회랑
b = D.new('pa_loggia', 'Five-arch loggia', '#ece5d6', STONE, 'carve', '다섯 개의 뾰족한 물결 아치와 그 위의 네잎 구멍이 뚫린 흰 돌 판.')
ar = [arch(0.60, 2.36, 'ogee', cx=-1.6 + 0.8 * i, z=0.02) for i in range(5)]; eyes = [ngon(0.185, 8, math.pi / 8, -1.2 + 0.8 * i, 2.66) for i in range(4)]
b.prism([[-2.08, 0], [2.08, 0], [2.08, 3.05], [-2.08, 3.05]], 'xz', 0, 0.20, holes=both([poly(q) for q in ar + eyes])); b.box(-2.2, 2.2, -0.28, 0, 3.02, 3.18); D.put('pa_loggia', (0, y0, 3.55))
b = D.new('pa_loggia_g', 'Lit rooms behind the loggia', '#ffd998', GLASS, 'cast'); b.box(-2.0, 2.0, -0.016, 0, 0.02, 2.96); D.put('pa_loggia_g', (0, y0, 3.55))
b = D.new('pa_capital', 'Column capital', '#f1ebde', STONE, 'carve', '아치 사이 기둥의 머리와 받침.'); b.box(-0.13, 0.13, -0.26, 0, 1.66, 1.80); b.box(-0.12, 0.12, -0.25, 0, 0.0, 0.10)
for i in range(6): D.put('pa_capital', (-2.0 + 0.8 * i, y0, 3.55))
b = D.new('pa_bal', 'Balcony slab', '#e8e0cf', STONE, 'carve', '발코니 바닥과 받침돌.'); b.box(-2.3, 2.3, -0.80, 0, -0.14, 0)
for x in (-2.0, -0.7, 0.7, 2.0): b.prism([[0, -0.52], [0, -0.13], [-0.66, -0.13], [-0.60, -0.26]], 'yz', x - 0.10, 0.20)
D.put('pa_bal', (0, y0, 3.53)); baluster(D, 'bal', 0.55, 0.062, 5)
rail(D, 'pa_rail', 4.52, 0.72, 0.27, 'bal', at=(0, y0 - 0.70, 3.53)); rail(D, 'pa_rail_side', 0.58, 0.72, 0.27, 'bal', ends=False, deg=90, at=(-2.18, y0 - 0.32, 3.53)); rail(D, 'pa_rail_side', 0.58, 0.72, 0.27, 'bal', ends=False, deg=90, at=(2.18, y0 - 0.32, 3.53))
# 창과 문
window(D, 'pa_tall', 0.78, 2.35, 'ogee', 0.13, 0.12, bars=(1, 2), sill=0.10); window(D, 'pa_small', 0.66, 1.55, 'gothic', 0.11, 0.09, bars=(1, 1), sill=0.07); window(D, 'pa_low', 0.62, 1.0, 'round', 0.10, 0.08, bars=(1, 1), sill=0.05); plain(D, 'pa_side', 0.66, 1.55, 'gothic', 0.11, n=6); plain(D, 'pa_side_low', 0.62, 1.0, 'round', 0.10)
window(D, 'pa_gate', 1.45, 2.45, 'gothic', 0.20, 0.18, bars=(1, 1), door=True, title='Water gate', bar=0.05)
place(D, 'pa_gate', (0, y0, 0.46), lit=True)
for x in (-3.25, 3.25): place(D, 'pa_tall', (x, y0, 3.85), lit=True)
for x in (-1.75, 1.75, -3.3, 3.3): place(D, 'pa_low', (x, y0, 1.55), lit=x > 0)
for x in (-3.25, -1.55, -0.52, 0.52, 1.55, 3.25): place(D, 'pa_small', (x, y0, 7.55), lit=x not in (-3.25, 0.52))
for side in ('right', 'left', 'back'):
    for u in ((-1.45, 1.45) if side != 'back' else (-2.6, 0, 2.6)):
        for z, w in ((3.95, 'pa_side'), (7.55, 'pa_side'), (1.55, 'pa_side_low')): at, deg = onwall(0, 0, hx, 2.75, side, u, z); place(D, w, at, deg, chance=0.55)
b = D.new('pa_step', 'Water steps', '#d8d0c0', STONE, 'carve', '물로 내려가는 돌계단.')
for i in range(4): b.box(-1.35 - 0.12 * i, 1.35 + 0.12 * i, y0 - 0.45 - 0.32 * i, y0 + 0.05, -0.55, 0.44 - 0.17 * i)
D.put('pa_step')
b = D.new('wall_lamp', 'Wall lantern frame', '#2e3336', IRON, 'forge', '문 옆 벽등의 팔과 지붕.'); b.box(-0.02, 0.02, -0.36, 0.0, 0.30, 0.34); b.lathe([(0.12, 0.20), (0.02, 0.30)], 6, at=(0, -0.34, 0)); b.lathe([(0.05, -0.17), (0.09, -0.12)], 6, at=(0, -0.34, 0))
b = D.new('wall_lamp_g', 'Wall lantern light', '#ffe0a4', GLASS, 'mold'); b.lathe([(0.065, -0.13), (0.10, 0.21)], 6, at=(0, -0.34, 0))
for x in (-1.15, 1.15): D.put('wall_lamp', (x, y0, 2.35)); D.put('wall_lamp_g', (x, y0, 2.35))

# ───────── 궁전 집 b: 노란 회벽, 둥근 아치, 옥상 나무 테라스 ─────────
D.group('palazzo-b', (14, 0, 0))
b = D.new('pb_body', 'House body', '#dcae6a', PLASTER, '"plastering"', '노란 회벽 몸체.'); mass(b, -hx, hx, y0, y1, [(0.08, -1.5), (0.08, 0.40), (0, 0.46), (0, 9.7)]); D.put('pb_body')
b = D.new('pb_trim', 'Stone bands', '#eee6d6', STONE, 'carve', '흰 돌 띠와 처마.')
b.box(-hx - 0.08, hx + 0.08, y0 - 0.08, y1 + 0.08, 3.30, 3.48); b.box(-hx - 0.06, hx + 0.06, y0 - 0.06, y1 + 0.06, 6.62, 6.76); mass(b, -hx, hx, y0, y1, [(0.02, 9.60), (0.10, 9.64), (0.32, 9.86), (0.32, 9.96)])
for x in (-hx + 0.22, hx - 0.22): b.box(x - 0.26, x + 0.26, y0 - 0.06, y0 + 0.2, 0.42, 9.62)
D.put('pb_trim')
b = D.new('pb_roof', 'Tile roof', '#b5614a', TILE, 'mold then "firing"', '낮은 모임지붕.'); rings(b, [(-hx - 0.38, hx + 0.38, y0 - 0.38, y1 + 0.38, 9.96), (-hx - 0.38, hx + 0.38, y0 - 0.38, y1 + 0.38, 10.04), (-1.7, 1.7, -0.04, 0.04, 11.2)]); D.put('pb_roof')
chimney('pb_chimney', 1.3); put_chimney('pb_chimney', (3.1, 0.9, 10.1))
window(D, 'pb_win', 0.82, 1.75, 'round', 0.11, 0.09, bars=(1, 1), sill=0.09); window(D, 'pb_top', 0.80, 1.35, 'seg', 0.10, 0.08, n=4, bars=(1, 1), sill=0.08); window(D, 'pb_door', 1.25, 2.35, 'round', 0.17, 0.14, bars=(1, 1), door=True, title='Door'); window(D, 'pb_low', 0.72, 1.05, 'flat', 0.09, 0.07, bars=(1, 1), sill=0.06); plain(D, 'pb_side', 0.80, 1.35, 'seg', 0.10, n=2); plain(D, 'pb_side_low', 0.72, 1.05)
b = D.new('shutter', 'Green shutter', '#3f6b57', WOOD, 'saw', '활짝 열린 초록 덧문. 가로 살이 보인다.'); b.box(-0.21, 0.21, -0.05, -0.012, 0, 1.42)
for i in range(3): b.box(-0.17, 0.17, -0.072, -0.04, 0.08 + 0.44 * i, 0.08 + 0.44 * i + 0.36)
xs = (-3.0, -1.02, 1.02, 3.0)
for x in xs:
    place(D, 'pb_win', (x, y0, 4.05), lit=x != 1.02); place(D, 'pb_top', (x, y0, 7.35), lit=x in (-1.02, 3.0))
    for s in (-1, 1): D.put('shutter', (x + s * 0.75, y0, 4.02)); D.put('shutter', (x + s * 0.74, y0, 7.28), mirror='none')
for x in (-3.0, 3.0): place(D, 'pb_door', (x, y0, 0.42), lit=True)
for x in (-0.95, 0.95): place(D, 'pb_low', (x, y0, 1.45), lit=x > 0)
for side in ('right', 'left', 'back'):
    for u in ((-1.45, 1.45) if side != 'back' else (-2.6, 0, 2.6)):
        for z, w in ((4.05, 'pb_side'), (7.35, 'pb_side'), (1.45, 'pb_side_low')): at, deg = onwall(0, 0, hx, 2.75, side, u, z); place(D, w, at, deg, chance=0.5)
b = D.new('pb_step', 'Quay step', '#d8d0c0', STONE, 'carve', '문 앞 물가 돌단.'); b.box(-hx - 0.1, hx + 0.1, y0 - 0.95, y0 + 0.05, -1.5, 0.22); b.box(-hx - 0.1, hx + 0.1, y0 - 0.45, y0 + 0.05, 0.2, 0.42); D.put('pb_step')
# 발코니와 꽃 상자
b = D.new('pb_bal', 'Small balcony', '#eee6d6', STONE, 'carve', '작은 발코니 바닥과 받침.'); b.box(-0.80, 0.80, -0.62, 0, -0.12, 0)
for x in (-0.55, 0.55): b.prism([[0, -0.40], [0, -0.11], [-0.50, -0.11]], 'yz', x - 0.08, 0.16)
for x in (-1.02, 1.02): D.put('pb_bal', (x, y0, 3.94)); rail(D, 'pb_rail', 1.58, 0.66, 0.26, 'bal', post=0.12, w=0.12, at=(x, y0 - 0.54, 3.94))
b = D.new('flower_box', 'Flower box', '#9a5a3f', TILE, 'mold', '창가 꽃 상자.'); b.box(-0.50, 0.50, -0.34, -0.08, -0.36, -0.12)
b = D.new('flower_leaf', 'Leaves', '#4c7a45', FLOWER, '"growing"', '상자 위 잎 덤불.'); b.lathe([(0.10, -0.16), (0.27, -0.04), (0.13, 0.12)], 6, at=(0, -0.22, 0), squash=0.8)
b = D.new('flower_red', 'Blossoms', '#d6455a', FLOWER, '"growing"', '붉은 꽃송이.'); b.lathe([(0.075, -0.05), (0.03, 0.05)], 4)
for z in (4.05, 7.35):
    for x in ((-3.0, 3.0) if z < 5 else xs):
        D.put('flower_box', (x, y0, z))
        for i in range(2): D.turn('flower_leaf', (x - 0.24 + 0.48 * i, y0, z), 0)
        for i in range(4): D.turn('flower_red', (x - 0.40 + 0.26 * i, y0 - 0.40, z + 0.02 - 0.08 * (i % 2)), 30 * i)
# 옥상 나무 테라스
b = D.new('altana', 'Roof terrace', '#8a6748', WOOD, 'saw', '지붕 위 나무 테라스(알타나): 다리, 바닥 널, 난간, 덩굴 시렁.')
for x in (-3.4, -0.4):
    for y in (-1.5, 0.5): b.box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, 10.0, 13.35)
b.box(-3.55, -0.25, -1.65, 0.65, 11.28, 11.38)
for z in (12.15,):
    for y in (-1.5, 0.5): b.box(-3.45, -0.35, y - 0.025, y + 0.025, z, z + 0.06)
    for x in (-3.4, -0.4): b.box(x - 0.025, x + 0.025, -1.5, 0.5, z, z + 0.06)
for y in (-1.5, 0.5): b.box(-3.6, -0.2, y - 0.04, y + 0.04, 13.30, 13.40)
for i in range(4): b.box(-3.35 + 0.95 * i, -3.35 + 0.95 * i + 0.07, -1.7, 0.7, 13.41, 13.47)
D.put('altana'); tiny(D, 'spark', 0.055)
for y in (-1.5, 0.5):
    for q in chain((-3.4, y, 13.28), (-0.4, y, 13.28), 0.30, 8): D.put('spark', q)
for x in (-3.0, 3.0): D.put('wall_lamp', (x + (0.95 if x < 0 else -0.95), y0, 2.55)); D.put('wall_lamp_g', (x + (0.95 if x < 0 else -0.95), y0, 2.55))

# ───────── 아치 돌다리 (x축 방향으로 건넌다) ─────────
D.group('canal-bridge', (30, 0, 0))
STEP, RUN, N, TOP = 0.15, 0.30, 12, 1.80
def deck(x): return max(0, min(TOP, STEP * math.floor((4.5 - abs(x)) / RUN + 1e-6 + 1))) if abs(x) > 0.9 else TOP
b = D.new('cb_step', 'Bridge steps', '#cfc5b3', STONE, 'carve', '계단 다리의 몸체: 높이 0.15, 깊이 0.30의 계단이 양쪽에 열두 단씩 있고 가운데 1.8 m가 평평하다. 아래에 배가 지나는 아치가 있다.')
up = []
for k in range(N): up += [[-4.5 + RUN * k, STEP * k], [-4.5 + RUN * k, STEP * (k + 1)]]
line = up + [[-x, z] for x, z in reversed(up)]
R, cz = 3.05, -1.62; a0 = math.acos(2.75 / R); vault = [[R * math.cos(a), cz + R * math.sin(a)] for a in [a0 + (math.pi - 2 * a0) * k / 12 for k in range(13)]]
b.prism([[4.5, -1.5], [2.75, -1.5]] + vault + [[-2.75, -1.5], [-4.5, -1.5]] + line, 'xz', -1.32, 2.64); D.put('cb_step')
b = D.new('cb_side', 'Bridge side walls', '#b8614c', TILE, 'mold', '벽돌 옆벽과 아치를 두른 흰 돌.')
top = [[-4.62, 0.02], [-4.5, 0.12], [-0.9, 1.92], [0.9, 1.92], [4.5, 0.12], [4.62, 0.02]]
for y in (1.32, -1.50): b.prism([[4.62, -1.5], [2.75, -1.5]] + vault + [[-2.75, -1.5], [-4.62, -1.5]] + top, 'xz', y, 0.18)
D.put('cb_side')
b = D.new('cb_ring', 'Arch stones', '#ece4d4', STONE, 'carve', '아치를 두른 흰 돌과 난간 아래 띠.')
big = [[x * 1.13, cz + (z - cz) * 1.13] for x, z in vault]
for y in (1.50, -1.53): b.prism(vault + list(reversed(big)), 'xz', y, 0.03)
for sgn in (-1, 1):
    y = sgn * 1.41; w = 0.13
    cap = [[-4.66, -0.02], [-4.66, 0.10], [-0.92, 1.98], [0.92, 1.98], [4.66, 0.10], [4.66, -0.02], [0.90, 1.86], [-0.90, 1.86]]
    b.prism(cap, 'xz', -y - w, 2 * w)
D.put('cb_ring')
b = D.new('cb_rail', 'Bridge handrail', '#ece4d4', STONE, 'carve', '흰 돌 난간 손잡이와 기둥.')
H = 0.62
for sgn in (-1, 1):
    y = sgn * 1.41; b.prism([[-4.5, 0.06 + H], [-4.5, 0.18 + H], [-0.92, 1.97 + H], [0.92, 1.97 + H], [4.5, 0.18 + H], [4.5, 0.06 + H], [0.90, 1.85 + H], [-0.90, 1.85 + H]], 'xz', -y - 0.12, 0.24)
    for x, z in ((-4.5, 0.05), (4.5, 0.05), (-0.95, 1.90), (0.95, 1.90)):
        b.box(x - 0.15, x + 0.15, y - 0.15, y + 0.15, z - 0.1, z + H + 0.30); b.box(x - 0.18, x + 0.18, y - 0.18, y + 0.18, z + H + 0.28, z + H + 0.36)
D.put('cb_rail'); baluster(D, 'cb_bal', 0.60, 0.062, 4)
for y in (-1.41, 1.41):
    for i in range(5): D.put('cb_bal', (-0.62 + 0.31 * i, y, 1.94))
    for s in (-1, 1):
        for i in range(9): x = 1.28 + 0.345 * i; D.put('cb_bal', (s * x, y, 0.12 + (4.5 - x) * 0.505))
b = D.new('cb_lamp', 'Bridge lamp posts', '#2e3336', IRON, 'cast', '다리 위 등의 기둥과 지붕.'); b.lathe([(0.05, 0), (0.03, 1.1)], 6); b.lathe([(0.05, 1.08), (0.10, 1.14)], 6); b.lathe([(0.16, 1.42), (0.03, 1.56), (0.01, 1.64)], 6)
b = D.new('cb_lamp_g', 'Bridge lamp light', '#ffe0a4', GLASS, 'mold'); b.lathe([(0.08, 1.13), (0.13, 1.43)], 6)
for x, y in ((-0.95, -1.41), (0.95, 1.41)): D.put('cb_lamp', (x, y, 1.90 + H + 0.36)); D.put('cb_lamp_g', (x, y, 1.90 + H + 0.36))

# ───────── 줄무늬 말뚝 ─────────
D.group('striped-pole', (38, 0, 0))
b = D.new('pole', 'Striped pole', '#f2ece0', WOOD, 'turn', '줄무늬 배 말뚝. 곧은 육각 기둥으로 만들고 Blender에서 비틀어 비스듬한 줄을 칠한다.'); b.prism(ngon(0.085, 6), 'xy', -1.0, 4.16)
D.put('pole'); b = D.new('pole_cap', 'Gold cap', '#d3a648', BRASS, 'spin', '금빛 머리.'); b.lathe([(0.10, 3.14), (0.10, 3.20), (0.05, 3.24), (0.09, 3.32), (0.02, 3.42)], 5); D.put('pole_cap')

# ───────── 가면 ─────────
def eye(s): return [[s * a, b] for a, b in ((0.045, 0.002), (0.075, 0.034), (0.125, 0.044), (0.170, 0.026), (0.150, -0.012), (0.100, -0.024), (0.065, -0.018))]
half = [(0, 0.085), (0.05, 0.118), (0.12, 0.138), (0.20, 0.142), (0.262, 0.120), (0.262, 0.060), (0.235, -0.010), (0.185, -0.062), (0.120, -0.085), (0.070, -0.072), (0.042, -0.100), (0, -0.092)]
edge = lambda k: [[a * k, b * k] for a, b in half] + [[-a * k, b * k] for a, b in reversed(half[1:-1])]
def mask(tag, feathers):
    p = D.new(f'{tag}_face', 'Half mask', '#f3ead9', '"Papier mache" (density: 400 kg/m3)', 'mold', '얼굴 위쪽을 가리는 가면. 평평하게 만든 뒤 Blender에서 얼굴에 맞게 구부린다.'); p.prism(edge(1), 'xz', 0, 0.007, holes=both([poly(eye(1)), poly(eye(-1))]))
    p = D.new(f'{tag}_rim', 'Gold rim', '#d3a648', BRASS, '"gilding"', '금빛 테두리와 눈가 장식.')
    for s in (-1, 1): p.prism([[x * 1.0 + (0.0125 * (1 if x * s > 0.11 else -1) * s), z + (0.011 if z > 0.01 else -0.011)] for x, z in eye(s)], 'xz', 0.006, 0.006, holes=poly(eye(s)))
    p.prism(edge(1.035), 'xz', 0.0, 0.012, holes=poly(edge(0.955)))
    q = D.new(f'{tag}_gem', 'Gem', '#b3283a', GLASS, 'cut', '가운데 보석.'); q.lathe([(0.024, 0), (0.014, 0.014)], 6)
D.group('mask', (42, 0, 0))
mask('mk', 9); D.put('mk_face'); D.put('mk_rim'); D.put('mk_gem', (0, -0.012, 0.096), (0, -1, 0), (1, 0, 0))
for name, col in (('plume_a', '#1f5f74'), ('plume_b', '#c23b4c')):
    p = D.new(name, 'Feather', col, FLOWER, '"growing"', '깃털 하나: 가운데가 솟은 길쭉한 잎 모양.')
    out = [(-0.010, 0), (-0.030, 0.07), (-0.040, 0.15), (-0.030, 0.23), (0, 0.285), (0.024, 0.235), (0.034, 0.15), (0.026, 0.07), (0.010, 0)]
    p.prism(out, 'xz', -0.004, 0.008)
for i, (x, lean, k) in enumerate(((0.045, -34, 1.0), (0.030, -20, 1), (0.015, -7, 1), (-0.004, 7, 1), (-0.02, 21, 1), (-0.035, 35, 1), (0.02, -13, 1), (0.0, 0, 1), (-0.018, 14, 1))):
    a = math.radians(lean); front_ = i >= 6
    D.put('plume_b' if front_ else 'plume_a', (x, -0.022 if front_ else -0.012, 0.122 - (0.012 if front_ else 0)), (-math.sin(a), 0.10, math.cos(a)), (math.cos(a), 0, math.sin(a)))

# ───────── 가면 공방 탁자 ─────────
D.group('mask-table', (45, 0, 0))
b = D.new('mt_table', 'Workshop table', '#8a6244', WOOD, 'saw', '나무 작업대: 상판, 다리, 서랍.'); b.box(-0.80, 0.80, -0.40, 0.40, 0.70, 0.75, chamfer=0.01)
for x in (-0.72, 0.72):
    for y in (-0.33, 0.33): b.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0, 0.71)
b.box(-0.72, 0.72, -0.35, -0.32, 0.58, 0.70); b.box(-0.72, 0.72, 0.32, 0.35, 0.58, 0.70); b.box(-0.735, -0.705, -0.33, 0.33, 0.58, 0.70); b.box(0.705, 0.735, -0.33, 0.33, 0.58, 0.70); b.box(-0.72, 0.72, -0.02, 0.02, 0.16, 0.21); D.put('mt_table')
b = D.new('mt_cloth', 'Table runner', '#7a2436', CLOTH, 'sew', '붉은 벨벳 천과 금 테두리.'); b.box(-0.60, 0.42, -0.415, 0.30, 0.752, 0.758); b.box(-0.60, 0.42, -0.420, -0.408, 0.52, 0.757); D.put('mt_cloth')
b = D.new('mt_hem', 'Gold hem', '#d3a648', CLOTH, 'sew'); b.box(-0.60, 0.42, -0.426, -0.419, 0.52, 0.55); D.put('mt_hem')
b = D.new('mt_stand', 'Mask stand', '#5d4330', WOOD, 'turn', '가면을 세우는 받침.'); b.lathe([(0.075, 0), (0.07, 0.02), (0.014, 0.035), (0.014, 0.20)], 6); b.box(-0.02, 0.02, -0.02, 0.06, 0.15, 0.24)
for tag, col in (('m1', '#f3ead9'), ('m2', '#2f5f78'), ('m3', '#c9a24a')):
    p = D.new(f'{tag}_face', 'Half mask', col, '"Papier mache" (density: 400 kg/m3)', 'mold', '작은 가면.'); p.prism([[a * 0.62, c * 0.72] for a, c in edge(1)], 'xz', 0, 0.007, holes=both([poly([[a * 0.62, c * 0.72] for a, c in eye(s)]) for s in (1, -1)]))
for tag, x, y, deg in (('m1', -0.45, 0.08, -12), ('m2', -0.09, 0.16, 3), ('m3', 0.27, 0.08, 14)): D.turn('mt_stand', (x, y, 0.755), deg); D.turn(f'{tag}_face', (x, y - 0.045, 0.985), deg)
for i, (x, lean) in enumerate(((-0.05, -28), (-0.02, -10), (0.02, 10), (0.05, 28))): a = math.radians(lean); D.put('plume_b' if i % 2 else 'plume_a', (-0.09 + x * 0.5, 0.155, 1.05), (math.sin(a), 0.1, math.cos(a)), (math.cos(a), 0, -math.sin(a)))
b = D.new('mt_pot', 'Paint pot', '#e9e1d2', '"Stoneware" (density: 2300 kg/m3)', 'mold', '물감 그릇과 붓 통.'); b.lathe([(0.032, 0), (0.042, 0.05), (0.038, 0.055)], 7)
for tag, col in (('blue', '#2c6f9c'), ('red', '#c23b3b'), ('gold', '#dcae45')): q = D.new(f'mt_{tag}', 'Paint', col, GLASS, 'cast'); q.prism(ngon(0.034, 7), 'xy', 0.052, 0.006)
for tag, x, y in (('blue', 0.52, -0.22), ('red', 0.62, -0.12), ('gold', 0.52, -0.05)): D.put('mt_pot', (x, y, 0.75)); D.put(f'mt_{tag}', (x, y, 0.75))
b = D.new('mt_jar', 'Brush jar', '#b98a5c', '"Stoneware" (density: 2300 kg/m3)', 'mold'); b.lathe([(0.045, 0), (0.05, 0.12)], 7); D.put('mt_jar', (0.63, 0.20, 0.75))
b = D.new('mt_brush', 'Brush', '#d9b98a', WOOD, 'turn', '붓.'); b.lathe([(0.006, 0.02), (0.006, 0.24)], 4); b.lathe([(0.012, 0.23), (0.002, 0.29)], 4)
for i in range(4): a = i * 1.57 + 0.4; D.put('mt_brush', (0.63, 0.20, 0.75), norm((0.16 * math.cos(a), 0.16 * math.sin(a), 1)), norm(cross((0, 1, 0), norm((0.16 * math.cos(a), 0.16 * math.sin(a), 1)))))
D.save()
