"""일본의 도시(오층 목탑, 빛 아치, 두 아치 돌다리, 정월 가게, 둥근 종이등)를 3D Builds 파일로 쓴다. 사용법: python3 generate.py <폴더>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1kit import *
D = Design(sys.argv[1], '일본의 도시', '왼쪽부터 오층 목탑, 빛 아치, 두 아치 돌다리, 정월 가게, 둥근 종이등. 모두 새로 그린 일반적인 모양이다.')
R = 0.085
ROW = [[-R, -0.03], [-R * 0.62, 0.075], [R * 0.62, 0.075], [R, -0.03]]
RED = '#a9452f'

# ───────── 오층 목탑 (높이 18) ─────────
D.group('pagoda', (0, 0, 0))
p = D.part('pg_base', 'Stone podium', '#a49c92', STONE, 'carve').note('돌 기단 두 단과 앞 계단.')
p.box(-3.35, 3.35, -3.35, 3.35, -0.4, 0.28, chamfer=0.03); p.box(-3.0, 3.0, -3.0, 3.0, 0.2, 0.72, chamfer=0.04)
for i in range(3): p.box(-0.95, 0.95, -3.45 - 0.27 * (2 - i), -2.9, -0.4 if i == 0 else 0.0, 0.18 * (i + 1))
D.put('pg_base')
B = [2.02, 1.80, 1.60, 1.42, 1.26, 0.0]; E = [3.80, 3.50, 3.20, 2.92, 2.66]
F = [0.72, 3.88, 6.12, 8.26, 10.30]; W = [2.42, 1.42, 1.36, 1.30, 1.26]
for k in range(5):
    b, f, w = B[k], F[k], W[k]; last = k == 4; topd = E[k] if last else E[k] - B[k + 1] - 0.22
    eave = f + w - 0.10; S = Curved(f'pg{k}', E[k], E[k], eave, 1.75 if last else 0.80, topd, curve=0.45 if k in (0, 4) else 0.12, lift=0.26)
    S.slab(D, stations=3 if k in (0, 4) else 2, us=(0, 0.5, 0.8, 1)); four(D, f'pg{k}_bed'); S.rows(D, 0.74, ROW, segs=(2, 1, 1, 1, 3)[k]); four(D, f'pg{k}_rows'); S.hipline(D, 0.26, 0.24, segs=(3, 2, 2, 2, 4)[k]); four(D, f'pg{k}_hip')
    S.rafters(D, 0.92, E[k] - b + 0.05, w=0.10, h=0.11); four(D, f'pg{k}_rafters')
    head = S.h(E[k] - b) - 0.10
    q = D.part(f'pg{k}_wall', 'Plaster walls', '#f0e8da', LIME, 'cast as "Plastering"').note('흰 회벽.'); q.box(-b + 0.04, b - 0.04, -b + 0.04, b - 0.04, f, head); D.put(f'pg{k}_wall')
    q = D.part(f'pg{k}_pillar', 'Pillars', RED).note('붉은 기둥.')
    for x in (-b, -b * 0.38, b * 0.38): q.box(x - 0.10, x + 0.10, -b - 0.10, -b + 0.10, f, head)
    four(D, f'pg{k}_pillar')
    q = D.part(f'pg{k}_beam', 'Rails', RED).note('기둥을 잇는 가로대와 처마 도리.')
    q.box(-b, b, -b - 0.07, -b + 0.05, f, f + 0.14); q.box(-b, b, -b - 0.07, -b + 0.05, f + w - 0.36, f + w - 0.20)
    y1 = b + (E[k] - b) * 0.45; zp = S.h(E[k] - y1) - 0.08 - 0.11 - 0.13
    q.box(-y1, y1, -y1 - 0.06, -y1 + 0.06, zp, zp + 0.14); four(D, f'pg{k}_beam')
    q = D.part(f'pg{k}_bracket', 'Stepped brackets', RED).note('처마를 받치는 층층의 공포.'); z0 = zp - 0.32
    for x in (-b, -b * 0.38, b * 0.38): q.prism([[-b, z0], [-b - 0.32, z0], [-y1 - 0.07, z0 + 0.18], [-y1 - 0.07, zp], [-b, zp]], 'yz', x - 0.09, 0.18)
    four(D, f'pg{k}_bracket')
    q = D.part(f'pg{k}_door', 'Doors', '#7c2f22').note('가운데 널문.'); dw = b * 0.24
    q.box(-dw, -0.012, -b - 0.03, -b + 0.05, f + 0.14, f + w - 0.36); q.box(0.012, dw, -b - 0.03, -b + 0.05, f + 0.14, f + w - 0.36); four(D, f'pg{k}_door')
    q = D.part(f'pg{k}_glow', 'Lit window paper', '#ffcf8a', PAPER, 'cut').note('창살 뒤의 불빛. 밤에 켜진다.')
    lo, hi = f + (0.95 if k == 0 else 0.42), f + w - 0.46
    g = D.part(f'pg{k}_lattice', 'Green window bars', '#4d7a5c').note('초록 세로 창살.'); u = D.part(f'pg{k}_sill', 'Green window sills', '#4d7a5c').note('창 아래위의 초록 테.')
    for s in (-1, 1):
        cx = s * b * 0.69; hw = b * 0.17; q.box(cx - hw, cx + hw, -b + 0.02, -b + 0.03, lo, hi)
        for i in range(4): x = cx - hw + 2 * hw * i / 3; g.box(x - 0.028, x + 0.028, -b + 0.0, -b + 0.015, lo, hi)
        u.box(cx - hw - 0.03, cx + hw + 0.03, -b - 0.03, -b + 0.02, lo - 0.06, lo); u.box(cx - hw - 0.03, cx + hw + 0.03, -b - 0.03, -b + 0.02, hi, hi + 0.06)
    for t in ('glow', 'lattice', 'sill'): four(D, f'pg{k}_{t}')
    if k:
        a = b + 0.40; q = D.part(f'pg{k}_floor', 'Balcony floor', RED).note('층마다 두른 툇마루.'); q.box(-a, a, -a, -b + 0.05, f - 0.24, f + 0.05); four(D, f'pg{k}_floor')
        q = D.part(f'pg{k}_rail', 'Balcony rails', RED).note('난간 가로대: 끝이 밖으로 나온다.'); q.box(-a - 0.14, a + 0.14, -a, -a + 0.07, f + 0.42, f + 0.49); q.box(-a, a, -a + 0.01, -a + 0.05, f + 0.22, f + 0.27); four(D, f'pg{k}_rail')
        q = D.part(f'pg{k}_post', 'Balcony posts', RED).note('난간 기둥.')
        for x in (-a + 0.035,): q.box(x - 0.035, x + 0.035, -a, -a + 0.07, f, f + 0.45)
        four(D, f'pg{k}_post')
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)): e = S.hip_end; D.put('pg_bell', (e[0] * sx * 0.965, -e[1] * sy * 0.965, e[2] - 0.10))
p = D.part('pg_bell', 'Wind bell', '#b08a45', BRONZE, 'cast').note('귀에 매단 풍경.'); p.lathe([(0.09, -0.36), (0.045, -0.06)], 4)
p = D.part('pg_spire', 'Bronze finial', '#7d8a72', BRONZE, 'cast').note('상륜: 노반, 복발, 앙화, 아홉 고리, 수연, 보주.')
z = 12.62; p.box(-0.36, 0.36, -0.36, 0.36, z, z + 0.42, chamfer=0.03); D.put('pg_spire')
p = D.part('pg_cup', 'Bowl and lotus', '#7d8a72', BRONZE, 'cast').note('복발과 앙화.'); p.lathe([(0.31, z + 0.42), (0.26, z + 0.64), (0.10, z + 0.76), (0.36, z + 0.94), (0.06, z + 0.98)], 8); D.put('pg_cup')
p = D.part('pg_shaft', 'Finial shaft', '#7d8a72', BRONZE, 'cast').note('찰주: 고리를 꿰는 기둥.'); p.lathe([(0.055, z + 0.9), (0.035, z + 5.1)], 5); D.put('pg_shaft')
for t in range(3):
    r = 0.40 - 0.063 * t; p = D.part(f'pg_ring{t}', 'Finial rings', '#7d8a72', BRONZE, 'cast').note('아홉 고리.'); p.lathe([(r * 0.85, -0.05), (r, 0), (r * 0.85, 0.05)], 8)
    for i in range(3): D.put(f'pg_ring{t}', (0, 0, z + 1.16 + 0.29 * (3 * t + i)))
h = z + 3.75; fin = [[0.03, h], [0.20, h + 0.12], [0.15, h + 0.30], [0.25, h + 0.42], [0.12, h + 0.72], [0.03, h + 0.62]]
p = D.part('pg_flame', 'Flame fins', '#c9a24e', BRONZE, 'cast').note('수연: 물결 모양 날개 넷.'); p.prism(fin, 'xz', -0.012, 0.024); four(D, 'pg_flame')
p = D.part('pg_jewel', 'Jewels', '#c9a24e', BRONZE, 'cast').note('용차와 보주.')
for zz, r in ((h + 0.86, 0.10), (h + 1.16, 0.13)): p.lathe([(0.03, zz - r), (r, zz), (0.03, zz + r * 1.3)], 7)
D.put('pg_jewel')

# ───────── 빛 아치 (폭 7, 높이 7) ─────────
D.group('arch', (12, 0, 0))
RI, RO, H = 2.35, 3.38, 3.30   # 안쪽 반지름, 바깥 반지름, 아치가 시작하는 높이
T = 0.09
def band(p, pts_, w, back=0.06, depth=0.12): p.prism(f'stroke({pts(pts_)}, width: {n(w)})', 'xz', -back, depth)
p = D.part('la_frame', 'White frame', '#e9e4dc', STEEL, 'cut then weld').note('전구를 단 흰 뼈대: 두 기둥과 둥근 아치, 받침.')
for s in (-1, 1): p.box(s * 2.865 - 0.62, s * 2.865 + 0.62, -0.28, 0.28, -0.3, 0.14, chamfer=0.02)
arcs = lambda r, k: [[r, 0.14]] + arc(0, H, r, 0, 180, k) + [[-r, 0.14]]
p.prism(f'stroke({pts(arcs(RI, 16))}, width: {n(0.10)}) + stroke({pts(arcs(RO, 18))}, width: {n(0.10)})', 'xz', -0.07, 0.14)
D.put('la_frame')
G = {c: D.part(f'la_{c}', f'Lights, {c}', h, GLASS, 'bend').note('빛나는 관으로 그린 무늬.') for c, h in dict(gold='#ffc766', rose='#ff8f8a', mint='#8fe0c8', white='#fff1cf').items()}
def tube_(c, pts_, w=0.045): G[c].prism(f'stroke({pts(pts_)}, width: {n(w)})', 'xz', -0.03, 0.06)
def loop(cx, cz, r, k, a0=0, ry=None): return arc(cx, cz, r, a0, a0 + 360, k, ry)
# 아치 띠: 꽃과 부채 무늬
RM = (RI + RO) / 2
for i in range(9):
    a = 180 * i / 8; cx, cz = RM * math.cos(math.radians(a)), H + RM * math.sin(math.radians(a)); c = ('rose', 'mint')[i % 2]
    tube_(c, loop(cx, cz, 0.32, 10)); tube_('white', loop(cx, cz, 0.09, 5), 0.04); tube_('gold', [[cx + 0.21 * math.cos(math.radians(a + t)), cz + 0.21 * math.sin(math.radians(a + t))] for t in (0, 90, 180, 270, 360)], 0.04)
    if i < 8:
        m = a + 11.25; q = lambda r, d: [r * math.cos(math.radians(m + d)), H + r * math.sin(math.radians(m + d))]
        tube_('white', [q(RI + 0.10, -5), q(RM, 0), q(RI + 0.10, 5)], 0.04); tube_('white', [q(RO - 0.10, -4), q(RM, 0), q(RO - 0.10, 4)], 0.04)
for s in (-1, 1):
    for j in range(3):   # 기둥: 겹마름모와 고리
        z0 = 0.30 + 0.98 * j; m = z0 + 0.46; x = s * RM
        tube_('gold', [[x, z0 + 0.02], [x + 0.40, m], [x, z0 + 0.90], [x - 0.40, m], [x, z0 + 0.02]]); tube_(('rose', 'mint', 'rose')[j], loop(x, m, 0.17, 8))
        for t in (-1, 1): tube_('white', [[x + t * 0.42, z0], [x + t * 0.20, z0], [x + t * 0.42, z0 + 0.24]], 0.035)
# 바깥 테를 두른 부채꼴 레이스와 꼭대기 장식
for i in range(12):
    a0, a1 = 15 * i, 15 * (i + 1); P = lambda a, r: [r * math.cos(math.radians(a)), H + r * math.sin(math.radians(a))]
    tube_('gold' if i % 2 else 'white', [P(a0 + 1, RO + 0.06), P(lerp(a0, a1, 0.28), RO + 0.23), P(lerp(a0, a1, 0.72), RO + 0.23), P(a1 - 1, RO + 0.06)], 0.045)
# 아치 안 위쪽에 걸린 반원 창살과 매달린 방울
for i in range(1, 16):
    a = 11.25 * i; tube_('white' if i % 2 else 'gold', [P(a, RI - 0.05), P(a, RI - 0.62)], 0.03)
for i in range(16):
    a0, a1 = 11.25 * i, 11.25 * (i + 1); m = (a0 + a1) / 2; tube_('rose' if i % 2 else 'gold', [P(a0 + 0.8, RI - 0.66), P(a0 + 2.5, RI - 0.80), P(m, RI - 0.88), P(a1 - 2.5, RI - 0.80), P(a1 - 0.8, RI - 0.66)], 0.035)
tube_('mint', arc(0, H, RI - 0.62, 0, 180, 16)); tube_('gold', arc(0, H, RI - 0.34, 0, 180, 16), 0.035)
for s in (-1, 1): tube_('white', [[s * (RI - 0.05), H], [s * (RI - 0.68), H], [s * (RI - 0.46), H - 0.30], [s * (RI - 0.05), H - 0.62]], 0.04); tube_('gold', loop(s * (RI - 0.25), H - 0.19, 0.12, 6), 0.035)
# 꼭대기 별과 바깥 테의 작은 고리
star = [[(0.36 if i % 2 == 0 else 0.17) * math.cos(math.radians(90 + 36 * i)), RO + H + 0.10 + (0.36 if i % 2 == 0 else 0.17) * math.sin(math.radians(90 + 36 * i))] for i in range(10)]
tube_('white', star + [star[0]], 0.05)
for c in G: D.put(f'la_{c}')
p = D.part('la_bulb', 'Bulb', '#fff2d0', GLASS, 'mold').note('작은 전구.'); p.lathe([(0.055, 0.0), (0.012, 0.055)], 4)
spots = [P(180 * i / 24, RI) for i in range(25)] + [P(180 * i / 30, RO) for i in range(31)] + [[s * r, 0.35 + 0.42 * j] for s in (-1, 1) for r in (RI, RO) for j in range(7)]
for x, z in spots: D.put('la_bulb', (x, -0.085, z), (0, -1, 0), (1, 0, 0)); 
for x, z in spots[::2]: D.put('la_bulb', (x, 0.085, z), (0, 1, 0), (-1, 0, 0))

# ───────── 두 아치 돌다리 (길이 12) ─────────
D.group('bridge', (24, 0, 0))
CX, AR = 1.95, 1.52
deck = [(0, 2.10), (1.95, 1.98), (3.30, 1.68)]; steps = 8
prof = [[x, z] for x, z in deck]; x, z = deck[-1]
for i in range(steps): x += 0.30; prof += [[x - 0.30 + 0.0005 * (i > 0), z - (1.45 / steps)], [x, z - (1.45 / steps)]]; z -= 1.45 / steps
prof[-1][0] = 6.0
right = prof; left = [[-a, b] for a, b in reversed(prof[1:])]
bottom = [[6.0, -0.5]] + [[CX + AR, -0.5]] + arc(CX, 0, AR, 0, 180, 12) + [[CX - AR, -0.5], [-CX + AR, -0.5]] + arc(-CX, 0, AR, 0, 180, 12) + [[-CX - AR, -0.5], [-6.0, -0.5]]
p = D.part('br_body', 'Bridge body', '#a39a8b', STONE, 'carve then "stacking"').note('돌다리 몸: 반원 아치 둘. 물에 비치면 동그란 안경처럼 보인다. 양 끝은 계단이다.')
p.prism(left + right + bottom, 'xz', -1.45, 2.9); D.put('br_body')
p = D.part('br_ring', 'Arch stones', '#bcb3a4', STONE, 'carve').note('아치를 두른 홍예돌. 하나씩 벌어진 틈이 보인다.')
for s in (-1, 1):
    for i in range(11):
        a, b = 180 * i / 11 + 0.9, 180 * (i + 1) / 11 - 0.9; p.prism(arc(s * CX, 0, AR + 0.30, a, b, 1) + list(reversed(arc(s * CX, 0, AR - 0.03, a, b, 1))), 'xz', 1.36, 0.14)
D.put('br_ring'); D.turn('br_ring', deg=180)
p = D.part('br_pier', 'Cutwater', '#a89f90', STONE, 'carve').note('물을 가르는 뾰족한 교각.')
p.prism([[-0.43, -1.4], [0, -1.95], [0.43, -1.4]], 'xy', -0.5, 0.95); D.put('br_pier'); D.turn('br_pier', deg=180)
p = D.part('br_piercap', 'Cutwater cap', '#a89f90', STONE, 'carve').note('교각 위의 비스듬한 덮개돌.'); p.raw(f'  sketch cap_a on xy(450 mm) {{ outline = polygon({pts([[-0.43, -1.42], [0, -1.95], [0.43, -1.42]])}) }}\n  sketch cap_b on xy(800 mm) {{ outline = polygon({pts([[-0.43 * 0.08, -1.42], [0, -1.42 - 0.53 * 0.08], [0.43 * 0.08, -1.42]])}) }}\n  cap = loft([cap_a, cap_b])')
D.put('br_piercap'); D.turn('br_piercap', deg=180)
line = [[0, 2.10], [1.95, 1.98], [3.30, 1.68], [5.70, 0.23]]
def rail_y(x):
    for (a, b), (c, d) in zip(line, line[1:]):
        if a <= abs(x) <= c: return b + (d - b) * (abs(x) - a) / (c - a)
    return 0.23
p = D.part('br_rail', 'Stone parapet', '#b3aa9b', STONE, 'carve').note('낮은 돌 난간: 띠돌, 막음돌, 덮개돌. 사이가 뚫려 있다.')
baluster = D.part('br_baluster', 'Short posts', '#a79e8f', STONE, 'carve').note('띠돌과 덮개돌 사이의 짧은 돌.')
xs = [-5.70, -4.50, -3.30, -1.95, -0.65, 0.65, 1.95, 3.30, 4.50, 5.70]
for a, b in zip(xs, xs[1:]):
    za, zb = rail_y(a), rail_y(b)
    p.prism([[a, za - 0.12], [b, zb - 0.12], [b, zb + 0.16], [a, za + 0.16]], 'xz', 1.20, 0.22)
    p.prism([[a, za + 0.52], [b, zb + 0.52], [b, zb + 0.68], [a, za + 0.68]], 'xz', 1.19, 0.24)
    for t in ((0.33, 0.67) if b - a > 1.25 else (0.5,)): x = lerp(a, b, t); z = rail_y(x); baluster.prism([[x - 0.09, z + 0.1], [x + 0.09, z + 0.1], [x + 0.09, z + 0.56], [x - 0.09, z + 0.56]], 'xz', 1.24, 0.14)
for q in ('br_rail', 'br_baluster'): D.put(q); D.turn(q, deg=180)
p = D.part('br_post', 'Parapet post', '#c0b7a8', STONE, 'carve').note('연꽃 봉오리 머리가 있는 돌기둥.')
p.box(-0.13, 0.13, -0.13, 0.13, -0.2, 0.80)
q = D.part('br_bud', 'Lotus bud', '#c8bfb0', STONE, 'carve').note('연꽃 봉오리 머리.'); q.lathe([(0.08, 0.80), (0.145, 0.92), (0.02, 1.12)], 6)
for x in xs:
    if abs(x) in (0.65, 3.30, 5.70):
        for s in (-1, 1): D.put('br_post', (x, s * 1.31, rail_y(x))); D.put('br_bud', (x, s * 1.31, rail_y(x)))

# ───────── 정월 가게 (폭 5) ─────────
D.group('shop', (35, 0, 0))
WOOD = '#5c4032'
p = D.part('sh_floor', 'Shop floor', '#8c8378', STONE, 'cast').note('바닥과 문턱.'); p.box(-2.5, 2.5, -0.9, 1.6, -0.35, 0.10, chamfer=0.02); D.put('sh_floor')
p = D.part('sh_frame', 'Dark timber frame', WOOD).note('짙은 나무 뼈대.')
for x in (-2.40, 2.40): p.box(x - 0.10, x + 0.10, -0.62, -0.42, 0.10, 2.75); p.box(x - 0.08, x + 0.08, 1.40, 1.56, 0.10, 3.4)
p.box(-2.5, 2.5, -0.64, -0.42, 2.42, 2.62); p.box(-2.5, 2.5, -0.60, -0.46, 3.30, 3.46)
for x in (-2.44, 2.44): p.box(x - 0.05, x + 0.05, -0.5, 1.5, 2.45, 2.60)
D.put('sh_frame')
p = D.part('sh_wall', 'Inner walls', '#e8d9bd', LIME, 'cast as "Plastering"').note('안쪽 벽. 밤에 은은하게 밝다.')
p.box(-2.42, 2.42, 1.46, 1.54, 0.10, 3.40); p.box(-2.48, -2.40, -0.45, 1.5, 0.10, 3.40); p.box(2.40, 2.48, -0.45, 1.5, 0.10, 3.40); D.put('sh_wall')
p = D.part('sh_ceiling', 'Ceiling light panel', '#ffe0a8', PAPER, 'cut').note('천장의 불빛 판.'); p.box(-1.9, 1.9, 0.0, 1.0, 2.60, 2.64); D.put('sh_ceiling')
p = D.part('sh_ceil', 'Ceiling', '#7a5a42').note('천장 널.'); p.box(-2.42, 2.42, -0.5, 1.5, 2.64, 2.72); D.put('sh_ceil')
p = D.part('sh_upper', 'Upper wall boards', '#f1e8d8', LIME, 'cast').note('간판 자리 뒤의 벽.'); p.box(-2.40, 2.40, -0.52, -0.46, 2.60, 3.32); D.put('sh_upper')
p = D.part('sh_sign', 'Blank canvas sign', '#c23a2c', CLOTH, 'cut then sew').note('글자 없는 붉은 천 간판. 글자는 게임에서 그린다.'); p.box(-1.75, 1.75, -0.70, -0.66, 2.72, 3.26, chamfer=0.01, edges='front'); D.put('sh_sign')
p = D.part('sh_sign_rim', 'Sign rim', '#d9a441', GOLD, 'saw then coat').note('간판의 금빛 테.'); p.prism('rect(3600 mm, 640 mm, center: [0, 2990 mm])', 'xz', 0.62, 0.07, holes='rect(3460 mm, 500 mm, center: [0, 2990 mm])'); D.put('sh_sign_rim')
S = Curved('shr', 2.75, 1.05, 2.48, 0.42, 0.62, curve=0.1, lift=0, hip=False); S.slab(D, stations=2, us=(0, 1), thick=0.06); D.put('shr_bed', (0, 0, 0)); S.rows(D, 0.25, [[a * 0.72, b * 0.72] for a, b in ROW], segs=1); D.put('shr_rows')
T2 = Curved('sht', 2.75, 1.05, 3.40, 0.95, 2.05, curve=0.1, lift=0, hip=False); T2.slab(D, stations=2, us=(0, 1), thick=0.07); T2.rows(D, 0.25, [[a * 0.72, b * 0.72] for a, b in ROW], segs=1); D.put('sht_bed'); D.put('sht_rows')
p = D.part('sh_ridge', 'Roof ridge', '#54595f', TILE, 'mold').note('뒤쪽 용마루.'); p.box(-2.78, 2.78, 0.94, 1.14, 4.30, 4.55, chamfer=0.05); D.put('sh_ridge')
p = D.part('sh_noren', 'Noren curtain', '#c23a2c', CLOTH, 'cut then sew').note('입구에 드리운 짧은 천.')
for i in range(6): a = -2.22 + 0.745 * i; p.prism([[a, 2.42], [a, 1.98], [a + 0.18, 1.955], [a + 0.36, 1.975], [a + 0.53, 1.95], [a + 0.715, 1.98], [a + 0.715, 2.42]], 'xz', 0.47 + 0.02 * (i % 2), 0.012)
D.put('sh_noren')
p = D.part('sh_noren_dot', 'Noren pattern', '#f4ead6', CLOTH, 'cut then sew').note('천 가운데의 흰 동그라미 무늬.')
for i in range(6): p.prism(ngon(0.12, 10, 0, -2.22 + 0.745 * i + 0.357, 2.18), 'xz', 0.49 + 0.02 * (i % 2), 0.006)
D.put('sh_noren_dot')
p = D.part('sh_table', 'Sale table', '#9a6a40').note('매대: 두 단으로 된 나무 상.'); p.box(-1.55, 1.55, -1.25, -0.62, 0.62, 0.68, chamfer=0.01); p.box(-1.55, 1.55, -0.62, -0.20, 0.98, 1.04, chamfer=0.01)
for x in (-1.48, 1.48): p.box(x - 0.04, x + 0.04, -1.22, -1.14, -0.3, 0.63); p.box(x - 0.04, x + 0.04, -0.30, -0.22, 0.05, 0.99)
D.put('sh_table')
p = D.part('sh_cloth', 'Table cloth', '#f3ead9', CLOTH, 'cut then sew').note('매대 앞의 흰 천.'); p.box(-1.50, 1.50, -1.235, -1.215, 0.10, 0.62); p.box(-1.5, 1.5, -0.64, -0.62, 0.68, 0.98); D.put('sh_cloth')
p = D.part('sh_stripe', 'Table cloth stripe', '#c23a2c', CLOTH, 'cut then sew').note('흰 천의 붉은 세로 줄.')
for i in range(5): x = -1.2 + 0.6 * i; p.box(x - 0.15, x + 0.15, -1.245, -1.235, 0.10, 0.62)
D.put('sh_stripe')
for c, h in (('red', '#c8372c'), ('white', '#f6f0e4')):
    p = D.part(f'sh_bag_{c}', 'Lucky bag', h, PAPER, 'fold then glue').note('복주머니 종이 가방: 위가 조금 벌어진다.')
    p.raw(f'  sketch low on xy {{ outline = rect(230 mm, 130 mm) }}\n  sketch high on xy(300 mm) {{ outline = rect(250 mm, 150 mm) }}\n  bag = loft([low, high])')
p = D.part('sh_bag_band', 'Bag band', '#d9a441', GOLD, 'cut then glue').note('가방의 금빛 띠.'); p.box(-0.122, 0.122, -0.073, 0.073, 0.11, 0.17); 
p = D.part('sh_bag_rope', 'Bag handle', '#e8c06a', CLOTH, 'cut').note('끈 손잡이.'); p.sweep([[-0.06, 0, 0.29], [-0.05, 0, 0.385], [0.05, 0, 0.385], [0.06, 0, 0.29]], ngon(0.009, 3), up=(0, 1, 0))
rng = random.Random(3)
for j, (y, z, k) in enumerate(((-1.0, 0.68, 8), (-0.42, 1.04, 8))):
    for i in range(k):
        x = -1.28 + 2.56 * i / (k - 1); d = rng.uniform(-9, 9); c = 'red' if (i + j) % 2 else 'white'
        for q in (f'sh_bag_{c}', 'sh_bag_band', 'sh_bag_rope'): D.turn(q, (x, y, z), d)
p = D.part('sh_shelf', 'Back shelves', '#7a5236').note('뒤 선반.')
for z in (1.15, 1.70): p.box(-2.2, 2.2, 1.14, 1.46, z, z + 0.05)
D.put('sh_shelf')
p = D.part('sh_box', 'Gift boxes', '#e9dcc0', PAPER, 'fold').note('선반의 선물 상자.')
for i in range(9): x = -1.95 + 0.48 * i; p.box(x - 0.15, x + 0.15, 1.2, 1.42, 1.20, 1.20 + 0.16 + 0.07 * (i % 3)); p.box(x - 0.13, x + 0.13, 1.2, 1.42, 1.75, 1.75 + 0.14 + 0.06 * ((i + 1) % 3))
D.put('sh_box')
p = D.part('sh_pine_bamboo', 'New Year bamboo', '#7fa15a', BAMBOO, 'cut').note('정월 문 앞에 세우는 대나무 셋: 끝을 비스듬히 잘랐다.')
for x, y, h in ((0, -0.05, 1.18), (-0.085, 0.04, 1.02), (0.085, 0.04, 0.90)):
    p.raw(f'  sketch {p.id("culm")} on xy(300 mm) {{ outline = polygon({pts(ngon(0.055, 7, 0, x, y))}) }}\n  {p.id("stalk")} = loft([culm{p.k - 1}, tip{p.k}])'.replace(f'\n  stalk{p.k}', f'\n  sketch tip{p.k} on place(origin: {pt([x, y, h])}, z: [0, -0.6, 0.8], x: [1, 0, 0]) {{ outline = polygon({pts([[a, b * 1.25] for a, b in ngon(0.055, 7)])}) }}\n  stalk{p.k}'))
p = D.part('sh_pine', 'Pine sprigs', '#3f6b43', LEAF, 'cut').note('대나무 둘레의 솔가지.')
for i in range(9): a = 2 * math.pi * i / 9; q = [0.16 * math.cos(a), 0.16 * math.sin(a), 0.34]; e = [0.27 * math.cos(a + 0.2), 0.27 * math.sin(a + 0.2), 0.66 + 0.10 * (i % 2)]; p.beam(q, e, [[-0.055, -0.012], [0.055, -0.012], [0, 0.03]], up=(math.cos(a), math.sin(a), 0.01))
p = D.part('sh_pot', 'Straw wrapped pot', '#c9a565', THATCH, '"weaving"').note('짚으로 감싼 통과 붉은 끈.'); p.lathe([(0.19, 0), (0.20, 0.20), (0.19, 0.40)], 10)
p = D.part('sh_pot_rope', 'Red cord', '#c23a2c', CLOTH, 'cut').note('붉은 끈.'); p.lathe([(0.206, 0.12), (0.208, 0.16)], 10); p.lathe([(0.206, 0.26), (0.204, 0.30)], 10)
for x in (-2.15, 2.15):
    for q in ('sh_pine_bamboo', 'sh_pine', 'sh_pot', 'sh_pot_rope'): D.put(q, (x, -1.05, 0.0))

# ───────── 둥근 종이등 (매단 자리가 원점) ─────────
D.group('lamp', (42, 0, 0))
prof = [(0.12, -0.56), (0.215, -0.49), (0.262, -0.40), (0.272, -0.33), (0.262, -0.26), (0.215, -0.17), (0.12, -0.10)]
p = D.part('pl_paper', 'Round paper lantern', '#fbe4bf', PAPER, 'glue then "drying"').note('둥근 종이등. 밤에 켜진다.'); p.lathe(prof, 11); D.put('pl_paper')
p = D.part('pl_rim', 'Lantern rims', '#33261f').note('위아래 검은 나무 테와 거는 고리.'); p.lathe([(0.125, -0.115), (0.125, -0.07)], 8); p.lathe([(0.125, -0.60), (0.125, -0.545)], 8); p.box(-0.008, 0.008, -0.008, 0.008, -0.08, 0.0); D.put('pl_rim')
D.save()
