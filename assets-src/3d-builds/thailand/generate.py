"""태국(강가의 도자기 장식 탑 사원, 북부 겹지붕 금빛 사원, 요리 교실 상)을 3D Builds 파일로 쓴다. 사용법: python3 generate.py <폴더>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'japan-city'))
from c1kit import *
D = Design(sys.argv[1], '태국', '왼쪽부터 도자기 장식 탑 사원, 북부 겹지붕 사원, 요리 교실 상. 오래된 건축 양식을 바탕으로 새로 그린 모양이다.')
rng = random.Random(17)
def red20(r, k=0.80, j=0.90):
    """모서리를 두 번 접은 네모(스무 모). r은 면까지의 거리."""
    q = [[r, -r * 0.60], [r, r * 0.60], [r * j, r * 0.60], [r * j, r * k], [r * k, r * k], [r * k, r * j], [r * 0.60, r * j], [r * 0.60, r]]
    out = [[r, r * 0.60], [r * j, r * 0.60], [r * j, r * k], [r * k, r * k], [r * k, r * j], [r * 0.60, r * j], [r * 0.60, r]]
    res = []
    for a in range(4):
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[a]
        for x, y in out: res.append([x * c - y * s, x * s + y * c])
    return res
def red12(r, j=0.80):
    """모서리를 한 번 접은 네모(열두 모)."""
    res = []
    for a in range(4):
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[a]
        for x, y in ((r, r * 0.66), (r * j, r * j), (r * 0.66, r)): res.append([x * c - y * s, x * s + y * c])
    return res
def stack(D, name, title, color, prof, material=STONE, shape=red20, at=(0, 0), k=1.0, base=0.0):
    """(반지름, 높이) 단면을 접은 네모로 쌓는다. 면이 모두 평평하다."""
    p = D.part(name, title, color, material, 'mold then "stacking"').note('모서리를 접은 네모 단을 쌓았다.'); names = []
    secs = [(base + z * k, [[x + at[0], y + at[1]] for x, y in shape(r * k)]) for r, z in prof]; sections(D, p, 'xy', secs); return p

# ───────── 도자기 장식 탑 사원 (높이 26) ─────────
D.group('prang', (0, 0, 0))
t1 = [(7.2, -0.6), (7.2, 0.35), (6.9, 0.6), (6.8, 1.9), (7.15, 2.15), (7.15, 2.45)]
t2 = [(5.75, 2.44), (5.75, 2.75), (5.45, 3.0), (5.35, 4.5), (5.7, 4.8), (5.7, 5.1)]
t3 = [(4.4, 5.09), (4.4, 5.4), (4.1, 5.7), (4.0, 7.2), (4.35, 7.5), (4.35, 7.8)]
for i, t in enumerate((t1, t2, t3)): stack(D, f'pr_t{i}', 'Terrace', '#e4ddcc', t); D.put(f'pr_t{i}')
body = [(3.15, 7.79), (3.15, 8.15), (2.85, 8.4), (2.75, 11.0), (3.05, 11.3), (3.05, 11.6), (2.65, 11.8)]
stack(D, 'pr_body', 'Tower body', '#e9e2d2', body); D.put('pr_body')
R_ = [2.72, 2.70, 2.62, 2.48, 2.28, 2.02, 1.68, 1.25]; Zc = 11.8; cob = []
for i, r in enumerate(R_): z = Zc + 1.38 * i; cob += [(r * 0.90, z), (r * 1.03, z + 1.12), (r * 0.90, z + 1.36)]
cob += [(0.75, Zc + 1.38 * 8), (0.55, Zc + 1.38 * 8 + 0.6)]
stack(D, 'pr_cob', 'Corn-shaped spire', '#e9e2d2', cob); D.put('pr_cob')
zf = Zc + 1.38 * 8 + 0.5
p = D.part('pr_crown', 'Golden lotus finial', '#e0a93c', GOLD, 'cast').note('꼭대기의 금빛 연꽃 봉오리와 가는 첨탑.')
p.lathe([(0.60, zf), (0.72, zf + 0.25), (0.35, zf + 0.5), (0.45, zf + 0.75), (0.16, zf + 1.35), (0.20, zf + 1.45), (0.03, 26.0)], 8); D.put('pr_crown')
# 옥수수 모양 탑의 층마다 선 뾰족한 잎 장식
for i, r in enumerate(R_):
    q = D.part(f'pr_leaf{i}', 'Leaf ornaments', '#7fae9a', '"Porcelain" (density: 2400 kg/m3)', 'glue').note('층마다 둘러선 도자기 잎.'); z = Zc + 1.38 * i; wall = lambda h_: -(r * (0.90 + 0.13 * h_ / 1.12)) - 0.03; w = r * 0.60
    for j in range(3): x = -w + 2 * w * (j + 0.5) / 3; h = w / 3 * 0.84; plate(q, [[x - h, wall(0.12), z + 0.12], [x + h, wall(0.12), z + 0.12], [x + h * 0.86, wall(0.56), z + 0.56], [x - h * 0.86, wall(0.56), z + 0.56]], 0.004, 0.0); plate(q, [[x - h * 0.86, wall(0.56), z + 0.562], [x + h * 0.86, wall(0.56), z + 0.562], [x, wall(1.0), z + 1.0]], 0.004, 0.0)
    four(D, f'pr_leaf{i}')
# 색 도자기 꽃과 띠
def flowers(tag, rad, z, count, size, color, title, lean=0.0):
    q = D.part(tag, title, color, '"Porcelain" (density: 2400 kg/m3)', 'glue').note('벽에 박은 색 도자기 꽃.')
    w = rad * 0.60 - 0.36
    for j in range(count): x = -w + 2 * w * j / max(1, count - 1); plate(q, [[x + size * math.cos(a), -rad - 0.02, z + size * math.sin(a)] for a in [math.pi / 2 * u for u in range(4)]], 0.004, 0.0)
    four(D, tag)
for i, (rad, z, k_) in enumerate(((6.90, 1.25, 8), (5.48, 3.75, 6), (4.13, 6.45, 5))):
    flowers(f'pr_fa{i}', rad, z, k_, 0.40, ('#d98a9a', '#5f9f94', '#e3b04a')[i], 'Porcelain diamonds'); flowers(f'pr_fb{i}', rad + 0.012, z, k_, 0.19, '#fbf6ea', 'Porcelain centres')
# 단 위의 낮은 난간과 봉오리 기둥
p = D.part('pr_bud', 'Lotus bud post', '#efe8d8', STONE, 'carve').note('난간 모서리의 연꽃 봉오리.'); p.lathe([(0.21, 0), (0.21, 0.62), (0.27, 0.84), (0.03, 1.25)], 4, start=math.pi / 4)
for r, z in ((6.95, 2.45), (5.52, 5.1), (4.18, 7.8)):
    q = D.part(f'pr_rail{int(z)}', 'Low parapet', '#e4ddcc', STONE, 'carve').note('단 끝의 낮은 난간.')
    for a, b in ((-r * 0.80, -1.25), (1.25, r * 0.80)): q.box(a, b, -r * 0.96, -r * 0.96 + 0.16, z - 0.02, z + 0.50)
    four(D, f'pr_rail{int(z)}')
    for x, y in ((r * 0.84, -r * 0.84), (1.18, -r * 0.955), (-1.18, -r * 0.955))[:3 if z < 7 else 1]:
        for a in range(4): c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[a]; D.put('pr_bud', (x * c - y * s, x * s + y * c, z))
# 네 면의 가파른 계단
p = D.part('pr_stair', 'Steep stairs', '#d8d0be', STONE, 'carve').note('단을 오르는 가파른 계단과 옆 막이.')
def flight(y0, z0, y1, z1, k):
    prof = [[y1 + 0.5, z0 - 0.3], [y0, z0 - 0.3]]
    for i in range(k): prof += [[lerp(y0, y1, i / k), lerp(z0, z1, (i + 1) / k)], [lerp(y0, y1, (i + 1) / k), lerp(z0, z1, (i + 1) / k)]]
    prof += [[y1 + 0.5, z1]]; p.prism(prof, 'yz', -0.95, 1.9)
flight(-9.0, 0.0, -7.1, 2.475, 8); flight(-6.95, 2.47, -5.65, 5.125, 7); flight(-5.50, 5.12, -4.3, 7.825, 7)
s_ = D.part('pr_string', 'Stair walls', '#efe8d8', STONE, 'carve').note('계단 옆 막이: 끝이 둥글게 말린다.')
for x in (-1.12, 0.94): s_.prism([[-9.2, -0.4], [-9.2, 0.55], [-7.1, 2.95], [-6.9, 2.95], [-6.9, -0.4]], 'yz', x, 0.18); s_.prism([[-7.0, 2.4], [-7.0, 2.95], [-5.6, 5.6], [-5.4, 5.6], [-5.4, 2.4]], 'yz', x, 0.18); s_.prism([[-5.55, 5.0], [-5.55, 5.6], [-4.3, 8.3], [-4.1, 8.3], [-4.1, 5.0]], 'yz', x, 0.18)
four(D, 'pr_stair'); four(D, 'pr_string')
# 몸통 네 면의 감실
p = D.part('pr_niche', 'Golden niche frame', '#e0a93c', GOLD, 'carve then coat').note('금빛 감실 테와 뾰족한 박공.')
p.box(-0.95, -0.68, -3.20, -2.70, 8.1, 10.1); p.box(0.68, 0.95, -3.20, -2.70, 8.1, 10.1); p.prism([[-1.15, 10.05], [1.15, 10.05], [0.55, 10.75], [0.0, 11.9], [-0.55, 10.75]], 'xz', 2.72, 0.52); p.box(-1.05, 1.05, -3.30, -2.7, 7.9, 8.12)
q = D.part('pr_glow', 'Niche light', '#ffc46a', GLASS, 'mold').note('감실 안의 불빛.'); q.box(-0.68, 0.68, -2.93, -2.90, 8.12, 10.05)
q = D.part('pr_gem', 'Niche ornament', '#c8463a', GLASS, 'glue').note('박공의 붉은 장식.'); q.prism(ngon(0.24, 6, 0.52, 0, 10.75), 'xz', 3.24, 0.03)
for u in ('pr_niche', 'pr_glow', 'pr_gem'): four(D, u)
# 네 귀의 작은 탑
mini = [(1.45, 0.0), (1.45, 0.45), (1.22, 0.6), (1.18, 1.75), (1.42, 2.0), (1.0, 2.3), (0.95, 3.75), (1.14, 4.0), (0.88, 4.25)]
for i, r in enumerate((0.95, 0.92, 0.84, 0.70, 0.50)): z = 4.25 + 0.78 * i; mini += [(r, z + 0.55), (r * 0.86, z + 0.77)]
mini += [(0.24, 8.35)]
stack(D, 'pr_mini', 'Corner tower', '#e9e2d2', mini, shape=red12)
q = D.part('pr_mini_gold', 'Corner tower gold', '#e0a93c', GOLD, 'cast').note('작은 탑의 금빛 첨탑과 감실.'); q.lathe([(0.27, 8.3), (0.34, 8.5), (0.12, 8.8), (0.02, 10.8)], 6)
for a in range(4): c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[a]; pr = [[-0.42, 2.35], [0.42, 2.35], [0.42, 3.2], [0, 3.95], [-0.42, 3.2]]; plate(q, [[x * c + 1.02 * s, x * s - 1.02 * c, z] for x, z in pr], 0.02, 0.0)
for sx in (-1, 1):
    for sy in (-1, 1):
        for u in ('pr_mini', 'pr_mini_gold'): D.put(u, (sx * 7.6, sy * 7.6, 0.8))
p = D.part('pr_court', 'Corner base', '#d8d0be', STONE, 'carve').note('작은 탑을 얹은 네모 단과 마당 바닥.'); p.box(-9.35, 9.35, -9.35, 9.35, -0.6, 0.25, chamfer=0.08)
for sx in (-1, 1):
    for sy in (-1, 1): p.box(sx * 7.6 - 1.65, sx * 7.6 + 1.65, sy * 7.6 - 1.65, sy * 7.6 + 1.65, 0.2, 0.85, chamfer=0.06)
D.put('pr_court')

# ───────── 북부 겹지붕 금빛 사원 (앞면 +Z) ─────────
D.group('temple', (30, 0, 0))
p = D.part('gt_base', 'White base', '#efe9dc', LIME, 'cast').note('흰 기단 두 단과 앞 계단.'); p.box(-4.6, 4.6, -4.3, 4.3, -0.4, 0.45, chamfer=0.05); p.box(-4.2, 4.2, -3.9, 4.0, 0.4, 0.90, chamfer=0.05)
for i in range(5): p.box(-1.3, 1.3, -5.45 + 0.27 * i, -3.8, -0.4 if i == 0 else 0.0, 0.18 * (i + 1))
D.put('gt_base')
p = D.part('gt_line', 'Gold base lines', '#dba63c', GOLD, 'coat').note('기단의 금빛 띠.'); p.box(-4.63, 4.63, -4.33, 4.33, 0.30, 0.38); p.box(-4.23, 4.23, -3.93, 4.03, 0.76, 0.84); D.put('gt_line')
p = D.part('gt_wall', 'White walls', '#f4eee2', LIME, 'cast as "Plastering"').note('흰 벽.')
for s in (-1, 1): p.box(min(s * 3.3, s * 3.1), max(s * 3.3, s * 3.1), -1.4, 3.7, 0.9, 3.66)
p.box(-3.3, 3.3, 3.5, 3.7, 0.9, 3.66); p.prism('rect(6600 mm, 2760 mm, center: [0, 2280 mm])', 'xz', 1.4 - 0.2, 0.2, holes='rect(1700 mm, 2500 mm, center: [0, 2150 mm])'); D.put('gt_wall')
p = D.part('gt_inside', 'Lit hall inside', '#ffca78', LIME, 'cast').note('불 켜진 안쪽.'); p.box(-1.6, 1.6, 0.2, 0.25, 0.9, 3.6); D.put('gt_inside')
p = D.part('gt_door', 'Red and gold doors', '#b23326').note('활짝 연 붉은 문과 금빛 문틀.')
for s in (-1, 1): p.box(min(s * 0.88, s * 1.70), max(s * 0.88, s * 1.70), -1.50, -1.44, 0.92, 3.30)
D.put('gt_door')
p = D.part('gt_doorgold', 'Door ornaments', '#e0a93c', GOLD, 'carve then coat').note('문의 금빛 무늬와 테, 문 위 박공.')
for s in (-1, 1):
    for z in (1.5, 2.2, 2.9): p.prism([[s * 1.29 + 0.24, z], [s * 1.29, z + 0.26], [s * 1.29 - 0.24, z], [s * 1.29, z - 0.26]], 'xz', 1.50, 0.02)
    p.box(min(s * 0.80, s * 0.90), max(s * 0.80, s * 0.90), -1.54, -1.40, 0.9, 3.45)
p.prism([[-1.05, 3.35], [1.05, 3.35], [0.5, 3.70], [0, 4.4], [-0.5, 3.70]], 'xz', 1.40, 0.12); D.put('gt_doorgold')
def column(name, h, r):
    p = D.part(name, 'Red column', '#a92f24').note('붉은 둥근 기둥.'); p.lathe([(r, 0.9), (r * 0.92, h)], 8)
    q = D.part(name + '_gold', 'Column gilding', '#e0a93c', GOLD, 'coat').note('기둥의 금박 띠와 연꽃 머리.'); q.lathe([(r * 1.25, 0.88), (r * 1.25, 1.05), (r * 1.06, 1.14), (r * 1.03, 1.75), (r * 1.01, 1.80)], 8); q.lathe([(r * 0.98, h - 0.75), (r * 1.0, h - 0.30), (r * 1.45, h)], 8)
column('gt_col', 4.05, 0.17); column('gt_cols', 3.15, 0.14)
for x in (-1.15, 1.15):
    for u in ('gt_col', 'gt_col_gold'): D.put(u, (x, -3.55, 0))
for x in (-2.55, 2.55):
    for u in ('gt_col', 'gt_col_gold'): D.put(u, (x, -2.5, 0))
for x in (-3.95, 3.95):
    for y in (-1.6, 0.1, 1.8, 3.5):
        for u in ('gt_cols', 'gt_cols_gold'): D.put(u, (x, y, 0))
for y in (-2.45,):
    pass
p = D.part('gt_beam', 'Red beams', '#a92f24').note('처마 밑 붉은 가로대.')
p.box(-1.5, 1.5, -3.66, -3.44, 4.0, 4.22); p.box(-2.9, 2.9, -2.61, -2.39, 4.0, 4.22)
for s in (-1, 1): p.box(s * 3.95 - 0.09, s * 3.95 + 0.09, -2.0, 3.8, 3.1, 3.28); p.box(s * 2.55 - 0.09, s * 2.55 + 0.09, -2.6, -1.3, 4.0, 4.2); p.box(s * 1.15 - 0.09, s * 1.15 + 0.09, -3.6, -2.4, 4.0, 4.2)
D.put('gt_beam')
p = D.part('gt_window', 'Side windows', '#ffcf86', PAPER, 'cut').note('옆 창의 불빛.'); q = D.part('gt_winframe', 'Window frames', '#e0a93c', GOLD, 'carve then coat').note('창의 금빛 테와 뾰족한 머리, 붉은 살.')
for s in (-1, 1):
    for y in (-0.6, 0.95, 2.5):
        a, b = sorted((s * 3.305, s * 3.32)); p.box(a, b, y - 0.33, y + 0.33, 1.6, 2.85)
        at = (s * 3.30 + (0 if s > 0 else -0.06)); q.prism([[y - 0.45, 1.5], [y + 0.45, 1.5], [y + 0.45, 2.9], [y, 3.45], [y - 0.45, 2.9]], 'yz', at, 0.06, holes=f'rect(660 mm, 1250 mm, center: {pt([y, 2.225])}) - rect(50 mm, 1250 mm, center: {pt([y, 2.225])})')
D.put('gt_window'); D.put('gt_winframe')
# 겹지붕: 앞으로 갈수록 작고 낮은 지붕이 세 번 겹친다. 위 지붕과 아래 처마로 나뉜다
SEC = [('a', 0.75, 3.6, 2.85, 8.55, 5.15, 3.85), ('b', -1.55, 1.35, 2.45, 7.65, 4.85, 3.60), ('c', -3.25, 1.15, 1.75, 6.65, 4.60, 3.60)]   # 가운데 y, 반길이, 위 지붕 반폭, 용마루, 위 처마, 아래 처마
for tag, cy_, hl, hs, ridge, eave, low in SEC:
    U = Curved(f'r{tag}u', hl, hs, eave, ridge - eave, hs, curve=0.42, lift=0.0, hip=False); U.slab(D, 'Upper roof', '#c0562f', stations=4, us=(0, 0.88, 1), thick=0.10)
    span = 1.75 if tag != 'c' else 1.0
    V = Curved(f'r{tag}v', hl, hs + span - 0.15, low - (0.55 if tag == 'a' else 0.35), 0.95, span, curve=0.35, lift=0.0, hip=False); V.slab(D, 'Lower roof', '#c0562f', stations=3, us=(0, 0.88, 1), thick=0.10)
    for a in (90, -90): D.turn(f'r{tag}u_bed', (0, cy_, 0), a); D.turn(f'r{tag}v_bed', (0, cy_, 0), a)
    # 박공: 금빛 널과 불꽃 모양 지느러미, 끝의 말린 장식
    b = D.part(f'r{tag}_barge', 'Golden bargeboard', '#e0a93c', GOLD, 'carve then coat').note('지붕 앞 끝을 두른 금빛 널: 물결치며 내려온다.')
    f = D.part(f'r{tag}_fin', 'Flame fins', '#e8b64a', GOLD, 'carve then coat').note('널 위에 줄지어 선 불꽃 모양 장식.')
    yf = cy_ - hl - 0.05
    def run(S_, k0, k1, k):
        return [[-(S_.ey - d), yf, S_.h(d) + 0.02] for d in [lerp(k0, k1, i / k) for i in range(k + 1)]]
    for S_, k in ((U, 5), (V, 3)):
        path = run(S_, -0.05, S_.top, k); sec_ = [[-0.05, -0.17], [0.05, -0.17], [0.05, 0.10], [-0.05, 0.10]]
        for sx in (-1, 1): b.sweep([[sx * -q[0], q[1], q[2]] for q in path], sec_)
        m = 7 if S_ is U else 3
        for i in range(m):
            d0 = lerp(0.12, S_.top * 0.94, i / m); d1 = lerp(0.12, S_.top * 0.94, (i + 0.86) / m); A = [-(S_.ey - d0), yf, S_.h(d0) + 0.10]; B = [-(S_.ey - d1), yf, S_.h(d1) + 0.10]; C = [A[0] - 0.02, yf, lerp(A[2], B[2], 0.5) + 0.30]
            for sx in (-1, 1): t_ = [[sx * -v[0], v[1] - 0.012, v[2]] for v in (A, B, C)]; plate(f, t_ if sx < 0 else [t_[1], t_[0], t_[2]], 0.004, 0.0)
        for sx in (-1, 1): e = path[0]; ex = sx * -e[0]; o = sx; b.sweep([[ex, yf, e[2]], [ex + o * 0.22, yf, e[2] - 0.06], [ex + o * 0.40, yf, e[2] + 0.08], [ex + o * 0.42, yf, e[2] + 0.32]], [[-0.04, -0.07], [0.04, -0.07], [0.04, 0.07], [-0.04, 0.07]], up=(0, 1, 0))
    b.sweep([[0, yf + 0.02, ridge - 0.05], [0, yf - 0.10, ridge + 0.35], [0, yf - 0.34, ridge + 0.62], [0, yf - 0.30, ridge + 0.95], [0, yf - 0.46, ridge + 1.18]], ngon(0.075, 5), up=(1, 0, 0))
    D.put(f'r{tag}_barge'); D.put(f'r{tag}_fin')
    if tag == 'a': D.turn('ra_barge', (0, 2 * cy_, 0), 180); D.turn('ra_fin', (0, 2 * cy_, 0), 180)
    r = D.part(f'r{tag}_ridge', 'Ridge tiles', '#e9dcc0', TILE, 'mold').note('용마루의 흰 띠.'); r.prism([[-0.11, ridge - 0.12], [0.11, ridge - 0.12], [0.07, ridge + 0.12], [-0.07, ridge + 0.12]], 'xz', -(cy_ + hl), 2 * hl); D.put(f'r{tag}_ridge')
    k = D.part(f'r{tag}_clere', 'Wall between roofs', '#96291f').note('위 지붕과 아래 지붕 사이의 붉은 벽과 금빛 띠.')
    for s in (-1, 1): x_ = s * (hs - 0.22); k.box(x_ - 0.05, x_ + 0.05, cy_ - hl + 0.12, cy_ + hl - (0.12 if tag == 'a' else 0.0), low + 0.05, eave + 0.22)
    if tag == 'a': k.box(-hs + 0.2, hs - 0.2, cy_ + hl - 0.45, cy_ + hl - 0.35, 3.4, eave + 0.2); k.box(-hs + 0.2, hs - 0.2, cy_ - hl + 0.12, cy_ - hl + 0.22, 3.6, eave + 0.2)
    D.put(f'r{tag}_clere')
    # 앞 박공벽
    g = D.part(f'r{tag}_gable', 'Gable board', '#8f2a20').note('박공벽: 붉은 바탕.'); ds = [lerp(0.18, U.top, i / 5) for i in range(6)]; hv = [[-(U.ey - d), U.h(d) - 0.10] for d in ds]; g.prism([[-hs + 0.18, eave - 0.45]] + hv + [[-a, z] for a, z in reversed(hv[:-1])] + [[hs - 0.18, eave - 0.45]], 'xz', -(yf + 0.42), 0.10); D.put(f'r{tag}_gable')
    if tag == 'a': D.turn('ra_gable', (0, 2 * cy_, 0), 180)
    o = D.part(f'r{tag}_carve', 'Gilded carving', '#e6b045', GOLD, 'carve then coat').note('박공벽의 금빛 연꽃과 덩굴 무늬.'); yy = -(yf + 0.30)
    H_ = ridge - eave
    o.prism(ngon(0.17 * H_ / 2.4 + 0.10, 8, 0.39, 0, eave + H_ * 0.32), 'xz', yy + 0.0 - 0.02, 0.05)
    for s in (-1, 1):
        for k_ in range(3 if tag != 'c' else 2): x = s * (0.50 + 0.46 * k_) * hs / 2.45; z = eave + 0.08 + H_ * (0.20 - 0.06 * k_); w = 0.20 * hs / 2.0; o.prism([[x - w, z], [x, z - 0.16], [x + w, z], [x + s * 0.08, z + 0.34 - 0.06 * k_]], 'xz', yy - 0.02, 0.04)
        o.prism([[s * 0.10, eave + H_ * 0.52], [s * 0.34, eave + H_ * 0.47], [s * 0.12, eave + H_ * 0.76]] if s > 0 else [[s * 0.34, eave + H_ * 0.47], [s * 0.10, eave + H_ * 0.52], [s * 0.12, eave + H_ * 0.76]], 'xz', yy - 0.02, 0.04)
    o.box(-hs + 0.25, hs - 0.25, -yy - 0.04, -yy + 0.02, eave - 0.32, eave - 0.14); D.put(f'r{tag}_carve')
# 계단 옆 물결 난간
p = D.part('gt_wave', 'Wavy stair rail', '#efe9dc', LIME, 'cast').note('물결치듯 내려오는 흰 난간과 금빛 끝.')
for s in (-1, 1): p.sweep([[s * 1.45, -3.7, 1.25], [s * 1.45, -4.3, 1.18], [s * 1.45, -4.8, 0.72], [s * 1.45, -5.4, 0.55], [s * 1.45, -5.85, 0.62]], [[-0.13, -0.75], [0.13, -0.75], [0.13, 0.05], [0.07, 0.13], [-0.07, 0.13], [-0.13, 0.05]])
D.put('gt_wave')
q = D.part('gt_curl', 'Golden curl', '#e0a93c', GOLD, 'cast').note('난간 끝의 말린 금빛 장식.')
for s in (-1, 1): q.sweep([[s * 1.45, -5.78, 0.45], [s * 1.45, -6.05, 0.80], [s * 1.45, -5.95, 1.15], [s * 1.45, -5.70, 1.20]], ngon(0.10, 5), up=(1, 0, 0))
D.put('gt_curl')
p = D.part('yp_lamp', 'Paper lantern', '#ffe3ae', PAPER, 'fold then glue').note('북부의 별 모양 종이등.'); p.lathe([(0.05, -0.50), (0.20, -0.34), (0.20, -0.20), (0.05, -0.06)], 6); q = D.part('yp_tail', 'Lantern streamer', '#e2553f', PAPER, 'cut').note('등 아래 색 종이 꼬리와 줄.'); q.prism([[-0.05, -0.50], [0.05, -0.50], [0.035, -0.92], [0.0, -0.84], [-0.035, -0.92]], 'xz', -0.004, 0.008); q.box(-0.006, 0.006, -0.006, 0.006, -0.08, 0.04)
for x, y, z in ((-1.95, -3.0, 4.0), (1.95, -3.0, 4.0), (0, -3.55, 4.0), (-3.95, -0.75, 3.1), (3.95, -0.75, 3.1), (-3.95, 0.95, 3.1), (3.95, 0.95, 3.1), (-3.95, 2.65, 3.1), (3.95, 2.65, 3.1)):
    for u in ('yp_lamp', 'yp_tail'): D.put(u, (x, y, z))

# ───────── 요리 교실 상 ─────────
D.group('cook', (44, 0, 0))
p = D.part('ck_top', 'Teak table', '#a06a40').note('요리 교실의 두툼한 나무 상. 높이 0.72.')
for i in range(4): p.box(-0.80, 0.80, -0.38 + 0.19 * i, -0.38 + 0.19 * i + 0.184, 0.68, 0.72)
D.put('ck_top')
p = D.part('ck_leg', 'Table legs', '#7d5130').note('상 다리와 가로대.')
for x in (-0.72, 0.72):
    for y in (-0.30, 0.30): p.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, -0.05, 0.69)
p.box(-0.72, 0.72, -0.02, 0.02, 0.22, 0.28)
for x in (-0.72, 0.72): p.box(x - 0.02, x + 0.02, -0.28, 0.28, 0.22, 0.28)
D.put('ck_leg')
p = D.part('ck_burner', 'Gas burner', '#3f4347', '"Cast iron" (density: 7200 kg/m3)', 'cast').note('휴대용 화구.'); p.box(-0.19, 0.19, -0.16, 0.16, 0.72, 0.785, chamfer=0.012); D.put('ck_burner', (0.0, 0.06, 0))
p = D.part('ck_flame', 'Blue flame', '#69b7ff', GLASS, '"burning"').note('푸른 가스불.'); p.lathe([(0.075, 0.785), (0.095, 0.808)], 10); D.put('ck_flame', (0, 0.06, 0))
p = D.part('ck_wok', 'Wok', '#34373b', STEEL, 'spin').note('볶음 팬: 둥근 바닥과 손잡이 둘.'); p.lathe([(0.075, 0.808), (0.155, 0.84), (0.212, 0.905), (0.22, 0.91)], 14); p.bowl([(0.07, 0.822), (0.15, 0.852), (0.208, 0.912)], 14)
for s in (-1, 1): p.sweep([[s * 0.205, -0.05, 0.895], [s * 0.262, -0.035, 0.915], [s * 0.262, 0.035, 0.915], [s * 0.205, 0.05, 0.895]], ngon(0.010, 4), up=(0, 0, 1))
D.put('ck_wok', (0, 0.06, 0))
p = D.part('ck_noodle', 'Fried noodles', '#dd9a45', FOOD, 'cut then "stir-frying"').note('볶음 쌀국수.'); p.lathe([(0.145, 0.850), (0.13, 0.872), (0.07, 0.892), (0.012, 0.898)], 9); D.put('ck_noodle', (0, 0.06, 0))
q = D.part('ck_strand', 'Noodle strands', '#efbd6c', FOOD, 'cut').note('면발.')
for i in range(9): a = 0.7 * i; r = 0.05 + 0.007 * i; q.sweep([[r * math.cos(a), r * math.sin(a), 0.892 - r * 0.13], [r * 1.2 * math.cos(a + 0.6), r * 1.2 * math.sin(a + 0.6), 0.900 - r * 0.13], [r * math.cos(a + 1.3), r * math.sin(a + 1.3), 0.892 - r * 0.13]], ngon(0.007, 3), up=(0, 0, 1))
D.put('ck_strand', (0, 0.06, 0))
p = D.part('shrimp', 'Shrimp', '#f0805a', FOOD, 'cut then "stir-frying"').note('등이 굽은 새우와 꼬리.')
A_ = [[0.030 * math.cos(math.radians(a)), 0.030 * math.sin(math.radians(a)), 0.0] for a in (-40, 20, 80, 140, 200)]; p.sweep(A_, [[-0.011, -0.010], [0.011, -0.010], [0.008, 0.012], [-0.008, 0.012]]); p.prism([[A_[-1][0], A_[-1][1]], [A_[-1][0] - 0.018, A_[-1][1] - 0.026], [A_[-1][0] + 0.014, A_[-1][1] - 0.028]], 'xy', -0.004, 0.008)
for i, (x, y, z) in enumerate(((-0.05, 0.03, 0.902), (0.055, 0.10, 0.900), (0.02, -0.01, 0.905), (-0.03, 0.12, 0.900))): D.turn('shrimp', (x, y, z), 77 * i)
p = D.part('ck_plate', 'Blue rimmed plate', '#e8eef0', '"Stoneware" (density: 2300 kg/m3)', 'mold').note('푸른 테 접시.'); p.lathe([(0.07, 0), (0.125, 0.018)], 11)
D.put('ck_plate', (-0.52, 0.16, 0.72)); D.put('ck_plate', (0.50, 0.17, 0.72))
for i in range(4): D.turn('shrimp', (-0.52 + 0.052 * math.cos(1.57 * i), 0.16 + 0.052 * math.sin(1.57 * i), 0.742), 90 * i + 90)
p = D.part('ck_lime', 'Lime', '#7fb23f', FOOD, 'cut').note('라임 반쪽.'); p.lathe([(0.012, 0), (0.028, 0.012), (0.030, 0.030)], 7)
for x, y in ((0.45, 0.14), (0.53, 0.12), (0.50, 0.21)): D.put('ck_lime', (x, y, 0.735))
p = D.part('ck_chili', 'Chili', '#d8301f', FOOD, '"growing"').note('붉은 고추.'); p.sweep([[0, 0, 0.012], [0.035, 0.004, 0.013], [0.068, 0.016, 0.010]], ngon(0.009, 4)); q = D.part('ck_chili_stem', 'Chili stem', '#4f8a3c', FOOD, '"growing"').note('고추 꼭지.'); q.box(-0.020, 0.002, -0.003, 0.003, 0.010, 0.016)
for x, y, d in ((0.55, 0.19, 20), (0.42, 0.20, -40), (0.24, -0.26, 10), (0.26, -0.22, -25)):
    for u in ('ck_chili', 'ck_chili_stem'): D.turn(u, (x, y, 0.735 if y > 0 else 0.742), d)
p = D.part('ck_board', 'Cutting board', '#d0a46c').note('도마.'); p.box(-0.20, 0.20, -0.125, 0.125, 0, 0.022, chamfer=0.006); D.turn('ck_board', (0.34, -0.23, 0.72), 4)
p = D.part('ck_herb', 'Basil and coriander', '#4f9a45', LEAF, '"growing"').note('바질과 고수 다발.')
for i in range(14): a = rng.uniform(0, 6.28); r = rng.uniform(0.0, 0.06); c = [r * math.cos(a) * 1.4, r * math.sin(a), 0.010 + rng.uniform(0, 0.035)]; zz, xx = aim([rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 1], (rng.uniform(-1, 1), rng.uniform(-1, 1), 0)); yy_ = cross(zz, xx); plate(p, [add(c, mul(xx, -0.046)), add(c, mul(yy_, -0.024)), add(c, mul(xx, 0.046)), add(c, mul(yy_, 0.024))])
D.put('ck_herb', (0.40, -0.21, 0.745)); D.turn('ck_herb', (-0.36, -0.24, 0.725), 80)
p = D.part('ck_bowl', 'Coconut bowl', '#6b4630').note('코코넛 껍질 그릇.'); p.lathe([(0.03, 0), (0.062, 0.03), (0.066, 0.05)], 9)
for i, (c, t) in enumerate((('#f4ecd8', 'Bean sprouts'), ('#b5562c', 'Peanuts'), ('#e8c04e', 'Palm sugar'))):
    q = D.part(f'ck_fill{i}', t, c, FOOD, 'cut').note('그릇에 담은 재료.'); q.lathe([(0.058, 0.044), (0.03, 0.062), (0.008, 0.066)], 7); D.put('ck_bowl', (-0.62 + 0.15 * i, -0.10 - 0.04 * i, 0.72)); D.put(f'ck_fill{i}', (-0.62 + 0.15 * i, -0.10 - 0.04 * i, 0.72))
p = D.part('ck_spatula', 'Wooden spatula', '#c69a62').note('나무 뒤집개.'); p.beam([0.06, 0.02, 0.895], [0.30, -0.10, 1.03], [[-0.010, -0.006], [0.010, -0.006], [0.010, 0.006], [-0.010, 0.006]]); p.beam([0.02, 0.04, 0.875], [0.075, 0.0125, 0.903], [[-0.026, -0.004], [0.026, -0.004], [0.026, 0.004], [-0.026, 0.004]]); D.put('ck_spatula', (0, 0.06, 0))
p = D.part('ck_leaf', 'Banana leaf runner', '#5fa050', LEAF, 'cut').note('상에 깐 바나나 잎.'); plate(p, [[-0.78, -0.33, 0.7225], [-0.10, -0.35, 0.7225], [-0.06, -0.20, 0.7225], [-0.20, -0.06, 0.7225], [-0.74, -0.03, 0.7225]], 0.001, 0.0); D.put('ck_leaf')
D.save()
