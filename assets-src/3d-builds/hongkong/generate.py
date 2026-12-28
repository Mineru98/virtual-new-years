"""홍콩과 마카오(항구 고층 빌딩 셋, 붉은 돛배, 설 꽃시장, 연두색 저택, 딤섬 상)를 3D Builds 파일로 쓴다. 사용법: python3 generate.py <폴더>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'japan-city'))
from c1kit import *
D = Design(sys.argv[1], '홍콩과 마카오', '왼쪽부터 고층 빌딩 셋, 붉은 돛 세 개의 배, 설 꽃시장, 연두색 포르투갈풍 저택, 딤섬 상. 모두 새로 그린 모양이다.')
rng = random.Random(31)

def windows(tag, w, z0, z1, rows, cols, fill=0.72, lit=0.66, seed=1, gap=0.0, side=0.25):
    """한 면의 창: 층마다 가로로 길게. 켜진 창과 꺼진 창을 따로 둔다. 면은 y=0에서 -Y를 본다."""
    r = random.Random(seed); a = D.part(f'{tag}_lit', 'Lit windows', '#ffd892', GLASS, 'cut').note('켜진 창.'); b = D.part(f'{tag}_dim', 'Dark windows', '#33475a', GLASS, 'cut').note('꺼진 창.')
    h = (z1 - z0) / rows; cw = (w - 2 * side) / cols
    for i in range(rows):
        c = 0
        while c < cols:
            k = min(cols - c, r.choice((1, 1, 2))); x0 = -w / 2 + side + c * cw; q = a if r.random() < lit else b
            plate(q, [[x0 + 0.08, 0, z0 + h * i + h * (1 - fill) / 2], [x0 + k * cw - 0.08, 0, z0 + h * i + h * (1 - fill) / 2], [x0 + k * cw - 0.08, 0, z0 + h * i + h * (1 + fill) / 2], [x0 + 0.08, 0, z0 + h * i + h * (1 + fill) / 2]], 0.004, 0.0); c += k
# ───────── 빌딩 A (높이 45): 살구빛 아파트, 십자 모양 ─────────
D.group('ta', (0, 0, 0))
p = D.part('ta_core', 'Pale tower', '#d9b9a0', LIME, 'cast').note('살구빛 아파트: 십자로 튀어나온 네 날개.')
p.box(-5.5, 5.5, -3.0, 3.0, -0.5, 41.5); p.box(-3.0, 3.0, -5.5, 5.5, -0.5, 41.5); p.box(-4.0, 4.0, -4.0, 4.0, -0.5, 43.2); p.box(-6.4, 6.4, -6.4, 6.4, -0.5, 3.6); D.put('ta_core')
p = D.part('ta_top', 'Roof rooms', '#b98f7a', LIME, 'cast').note('옥상의 물탱크 방과 난간.'); p.box(-2.2, 2.2, -1.6, 1.6, 43.1, 45.0); p.box(-5.6, 5.6, -3.1, 3.1, 41.4, 41.9); p.box(-3.1, 3.1, -5.6, 5.6, 41.4, 41.9); D.put('ta_top')
windows('ta', 6.0, 4.6, 40.8, 15, 4, 0.56, 0.62, 3, side=0.4)
for i in range(4):
    a = math.radians(90 * i)
    for u in ('ta_lit', 'ta_dim'): D.turn(u, (5.52 * math.sin(a), -5.52 * math.cos(a), 0), 90 * i)
windows('tas', 2.4, 4.6, 40.8, 15, 1, 0.56, 0.6, 5, side=0.25)
for i in range(4):
    a = math.radians(90 * i); c, s = math.cos(a), math.sin(a)
    for sx in (-1, 1): x, y = sx * 4.28, -3.02; [D.turn(u, (x * c - y * s, x * s + y * c, 0), 90 * i) for u in ('tas_lit', 'tas_dim')]
p = D.part('ta_shop', 'Street shops', '#ffcf8a', GLASS, 'cut').note('길가 가게의 불빛.')
for i in range(4): plate(p, [[-5.8 + 3.0 * i, -6.43, 0.5], [-3.2 + 3.0 * i, -6.43, 0.5], [-3.2 + 3.0 * i, -6.43, 2.8], [-5.8 + 3.0 * i, -6.43, 2.8]], 0.004)
four(D, 'ta_shop')
p = D.part('ta_neon', 'Roof light band', '#ff6f8f', GLASS, 'bend').note('옥상을 두른 분홍 네온.'); p.box(-4.06, 4.06, -4.06, -4.0, 42.7, 42.95); four(D, 'ta_neon')
# ───────── 빌딩 B (높이 58): 푸른 유리 사무실, 계단 모양 꼭대기 ─────────
D.group('tb', (22, 0, 0))
p = D.part('tb_body', 'Blue glass tower', '#3f6f8f', GLASS, 'cast').note('푸른 유리 몸: 위로 갈수록 세 번 물러난다.')
c = 1.1
def cham(w, d, k): return [[-w + k, -d], [w - k, -d], [w, -d + k], [w, d - k], [w - k, d], [-w + k, d], [-w, d - k], [-w, -d + k]]
p.prism(cham(6.0, 5.0, c), 'xy', -0.5, 40.5); p.prism(cham(4.8, 3.9, c), 'xy', 39.9, 9.1); p.prism(cham(3.4, 2.7, c), 'xy', 48.9, 5.1); D.put('tb_body')
p = D.part('tb_fin', 'White fins', '#e9e6de', STEEL, 'bend').note('흰 세로 살과 층 띠.')
for z, w, d in ((40.0, 6.0, 5.0), (49.0, 4.8, 3.9), (54.0, 3.4, 2.7)): p.prism(cham(w + 0.15, d + 0.15, c), 'xy', z - 0.5, 0.5)
p.prism(cham(6.15, 5.15, c), 'xy', 3.6, 0.5); p.lathe([(0.45, 53.9), (0.12, 58.0)], 6); D.put('tb_fin')
windows('tbf', 9.8, 4.8, 39.2, 13, 4, 0.60, 0.70, 7, side=0.25); windows('tbs', 7.8, 4.8, 39.2, 13, 3, 0.60, 0.66, 8, side=0.25)
two(D, 'tbf_lit', (0, 0, 0)); 
D.places = [q for q in D.places if q[1] != 'tbf_lit']
for u in ('tbf_lit', 'tbf_dim'): D.turn(u, (0, -5.02, 0), 0); D.turn(u, (0, 5.02, 0), 180)
for u in ('tbs_lit', 'tbs_dim'): D.turn(u, (6.02, 0, 0), 90); D.turn(u, (-6.02, 0, 0), -90)
windows('tbu', 7.4, 40.6, 48.2, 3, 3, 0.60, 0.8, 9, side=0.25)
for u in ('tbu_lit', 'tbu_dim'): D.turn(u, (0, -3.92, 0), 0); D.turn(u, (0, 3.92, 0), 180)
p = D.part('tb_neon', 'Edge lights', '#5fd4ff', GLASS, 'bend').note('모서리를 따라 켜지는 하늘빛 선.')
for sx in (-1, 1):
    for sy in (-1, 1):
        for w, d, z0, z1 in ((6.0, 5.0, 4.1, 39.5), (4.8, 3.9, 40.0, 48.5), (3.4, 2.7, 49.0, 53.5)): x, y = sx * (w - c / 2 + 0.03), sy * (d - c / 2 + 0.03); t = [sx * 0.707, sy * 0.707]; e = [-t[1], t[0]]; plate(p, [[x + e[0] * v, y + e[1] * v, z] for v, z in ((-0.14, z0), (0.14, z0), (0.14, z1), (-0.14, z1))], 0.004)
D.put('tb_neon')
p = D.part('tb_lobby', 'Lobby light', '#ffdca4', GLASS, 'cut').note('아래층 로비의 불빛.')
for sy in (-1, 1): plate(p, [[-4.6, sy * 5.03, 0.3], [4.6, sy * 5.03, 0.3], [4.6, sy * 5.03, 3.2], [-4.6, sy * 5.03, 3.2]], 0.004)
D.put('tb_lobby')
# ───────── 빌딩 C (높이 70): 둥근 모서리의 가는 탑 ─────────
D.group('tc', (44, 0, 0))
p = D.part('tc_body', 'Slim glass tower', '#54718a', GLASS, 'cast').note('열두 모의 가는 탑: 위가 살짝 좁아진다.')
p.lathe([(5.6, -0.5), (5.5, 4.0)], 12); p.lathe([(5.0, 3.9), (4.9, 30.0), (4.5, 62.0)], 12); p.lathe([(3.6, 61.9), (3.2, 65.0)], 12); D.put('tc_body')
p = D.part('tc_ring', 'Light rings', '#ffc46a', GLASS, 'bend').note('층을 두른 금빛 빛 띠.')
for z, r in ((4.0, 5.55), (15.0, 5.03), (26.0, 5.0), (37.0, 4.90), (48.0, 4.76), (59.0, 4.62)): p.lathe([(r, z), (r, z + 0.35)], 12)
D.put('tc_ring')
p = D.part('tc_crown', 'Crown fins', '#e8edf0', STEEL, 'cut').note('꽃봉오리처럼 모인 꼭대기 살과 첨탑.')
for i in range(6):
    a = math.radians(60 * i + 15); q = lambda r, z, d=0.0: [r * math.cos(a) - d * math.sin(a), r * math.sin(a) + d * math.cos(a), z]; p.beam(q(4.3, 61.8), q(1.4, 67.6), [[-0.16, -0.35], [0.16, -0.35], [0.16, 0.35], [-0.16, 0.35]], up=(-math.sin(a), math.cos(a), 0))
p.lathe([(1.5, 66.4), (1.35, 67.4), (0.28, 67.8), (0.05, 70.0)], 8); D.put('tc_crown')
p = D.part('tc_beacon', 'Crown light', '#bfeaff', GLASS, 'mold').note('꼭대기 안쪽의 푸른 불빛.'); p.lathe([(2.5, 64.9), (1.4, 66.6)], 8); D.put('tc_beacon')
def ringwin(tag, z0, z1, rows, r0, r1, seed):
    r = random.Random(seed); a = D.part(f'{tag}_lit', 'Lit windows', '#ffd892', GLASS, 'cut').note('켜진 창.'); b = D.part(f'{tag}_dim', 'Dark windows', '#33475a', GLASS, 'cut').note('꺼진 창.')
    h = (z1 - z0) / rows; f = math.cos(math.pi / 12)
    for i in range(rows):
        for u in range(2):
            z = z0 + h * i; R_ = lambda z: lerp(r0, r1, (z - z0) / (z1 - z0)); hw = lambda z: R_(z) * math.sin(math.pi / 12) * 0.86; q = lambda t, z: [hw(z) * t, -R_(z) * f - 0.03, z]; t0, t1 = (-0.97, -0.04) if u == 0 else (0.04, 0.97)
            plate(a if r.random() < 0.68 else b, [q(t0, z + h * 0.2), q(t1, z + h * 0.2), q(t1, z + h * 0.8), q(t0, z + h * 0.8)], 0.004, 0.0)
ringwin('tcw', 5.2, 58.4, 10, 4.99, 4.55, 4); ringwin('tcv', 5.2, 58.4, 10, 4.99, 4.55, 6)
for i in range(12):
    for u in ('_lit', '_dim'): D.turn(('tcw' if i % 2 else 'tcv') + u, (0, 0, 0), 30 * i + 15 + 90 - 90)

# ───────── 붉은 돛 세 개의 배 (길이 14, 뱃머리 -Y) ─────────
D.group('junk', (62, 0, 0))
ST = [(-7.0, 0.55, 0.30, 0.75, 1.62), (-6.0, 1.12, 0.62, 0.02, 1.34), (-4.0, 1.62, 1.05, -0.55, 1.08), (-1.0, 1.85, 1.30, -0.70, 0.96), (2.5, 1.85, 1.30, -0.66, 1.05), (4.8, 1.72, 1.15, -0.40, 1.55), (6.2, 1.55, 1.0, 0.10, 2.05), (7.0, 1.42, 0.95, 0.55, 2.35)]
p = D.part('jk_hull', 'Teak hull', '#7b4a30').note('나무 선체: 뒤가 높이 들린 전통 배. y=0이 물 높이.')
sections(D, p, 'xz', [(-y, [[-w, t], [-w * 0.98, lerp(z, t, 0.45)], [-b, z], [b, z], [w * 0.98, lerp(z, t, 0.45)], [w, t], [w - 0.10, t], [w - 0.13, t - 0.36], [-w + 0.13, t - 0.36], [-w + 0.10, t]]) for y, w, b, z, t in ST]); D.put('jk_hull')
p = D.part('jk_trim', 'Painted rail', '#c43a2b').note('붉은 뱃전 띠.')
for s in (-1, 1): p.sweep([[s * w, y, t] for y, w, b, z, t in ST], [[-0.06, -0.07], [0.06, -0.07], [0.06, 0.07], [-0.06, 0.07]])
D.put('jk_trim')
p = D.part('jk_band', 'Gold line', '#e0ab4a', GOLD, 'coat').note('선체의 금빛 줄.')
for s in (-1, 1): p.sweep([[s * (w + 0.005), y, t - 0.26] for y, w, b, z, t in ST], [[-0.025, -0.03], [0.025, -0.03], [0.025, 0.03], [-0.025, 0.03]])
D.put('jk_band')
p = D.part('jk_cabin', 'Stern cabin', '#8f5c3c').note('뒤쪽의 낮은 객실과 갑판 널.')
p.box(-1.15, 1.15, 2.4, 5.6, 0.7, 2.35); p.box(-1.0, 1.0, -2.6, 0.6, 0.55, 1.12, chamfer=0.05); D.put('jk_cabin')
p = D.part('jk_roof', 'Cabin roof', '#5f8a78').note('객실의 초록 지붕.'); p.prism([[-1.45, 2.30], [0, 2.78], [1.45, 2.30], [1.45, 2.20], [0, 2.66], [-1.45, 2.20]], 'xz', -5.85, 3.7); D.put('jk_roof')
p = D.part('jk_glow', 'Lit cabin windows', '#ffcb80', GLASS, 'cut').note('객실 창의 불빛.')
for s in (-1, 1):
    for y in (2.9, 3.75, 4.6): p.box(min(s * 1.15, s * 1.17), max(s * 1.15, s * 1.17), y - 0.27, y + 0.27, 1.45, 2.05)
for x in (-0.55, 0.55): p.box(x - 0.33, x + 0.33, 2.38, 2.40, 1.35, 2.05)
D.put('jk_glow')
def sail(tag, mast_y, base, height, width, n_, rake=0.0):
    """부챗살 돛: 대나무 활대가 가로지르고 폭마다 조금씩 부풀어 있다. 돛대는 x=0."""
    p = D.part(f'{tag}_cloth', 'Red sail', '#b8322a', CLOTH, 'cut then sew').note('붉은 돛천: 폭마다 살짝 휘었다.'); q = D.part(f'{tag}_batten', 'Bamboo battens', '#d0a25a', BAMBOO, 'cut').note('돛을 가로지르는 대나무 활대.')
    L_ = []
    for i in range(n_ + 1):
        t = i / n_; fy = mast_y - width * (0.30 - 0.06 * t) ; by = mast_y + width * (0.70 - 0.30 * t ** 2.2); z = base + height * t; L_.append((fy - 0.02 * i, z + 0.05 * i * 0.6, by, z + 0.16 * height * t ** 1.3 * 0.55))
    bow = 0.16
    for (a, za, b, zb), (c, zc, d, zd) in zip(L_, L_[1:]):
        for u0, u1, x0, x1 in ((0, 0.5, 0.0, bow), (0.5, 1, bow, 0.0)):
            P = lambda y0, z0, y1, z1, u, x: [x, lerp(y0, y1, u), lerp(z0, z1, u)]
            A, B, C, E_ = P(a, za, b, zb, u0, x0), P(a, za, b, zb, u1, x1), P(c, zc, d, zd, u1, x1), P(c, zc, d, zd, u0, x0); plate(p, [A, B, C], 0.0015, 0.001); plate(p, [A, C, E_], 0.0015, 0.001)
    for a, za, b, zb in L_:
        m = [bow + 0.02, (a + b) / 2, (za + zb) / 2]; q.sweep([[0.02, a - 0.08, za], m, [0.02, b + 0.08, zb]], ngon(0.035, 4), up=(1, 0, 0.02))
    r = D.part(f'{tag}_mast', 'Mast', '#6b4630').note('돛대.'); top_ = L_[-1]; r.lathe([(0.12, 0.3), (0.07, top_[1] + 0.95)], 7, at=(-0.10, mast_y, 0)); g = D.part(f'{tag}_top', 'Mast ball', '#e0ab4a', GOLD, 'coat').note('돛대 끝의 금빛 구슬.'); g.lathe([(0.03, top_[1] + 0.92), (0.11, top_[1] + 1.04), (0.02, top_[1] + 1.16)], 6, at=(-0.10, mast_y, 0))
    for u in ('cloth', 'batten', 'mast', 'top'): D.put(f'{tag}_{u}')
sail('s1', -4.6, 2.2, 4.0, 2.7, 5); sail('s2', -0.9, 2.1, 6.6, 4.3, 7); sail('s3', 5.0, 3.5, 3.5, 2.4, 5)
def redlamp(tag, k, sides=8):
    p = D.part(f'{tag}_red', 'Red lantern', '#e23a2c', SILK, 'glue').note('둥근 붉은 등.'); p.lathe([(a * k, b * k) for a, b in ((0.09, -0.44), (0.22, -0.34), (0.22, -0.18), (0.09, -0.08))], sides)
    q = D.part(f'{tag}_gold', 'Lantern caps and tassel', '#f0bb45', GOLD, 'glue').note('금빛 테와 술.'); q.lathe([(0.10 * k, -0.095 * k), (0.085 * k, -0.045 * k)], 6); q.lathe([(0.085 * k, -0.475 * k), (0.10 * k, -0.425 * k)], 6); q.lathe([(0.045 * k, -0.74 * k), (0.02 * k, -0.47 * k)], 4); q.box(-0.006, 0.006, -0.006, 0.006, -0.06 * k, 0.02)
    return (f'{tag}_red', f'{tag}_gold')
RL = redlamp('jl', 0.8)
p = D.part('jk_line', 'Lantern rail', '#6b4630').note('등을 건 나무 난간.')
for s in (-1, 1): p.sweep([[s * 1.66, 1.7, 2.28], [s * 1.52, 6.7, 3.42]], ngon(0.03, 4, 0.78)); [p.box(s * x - 0.03, s * x + 0.03, y - 0.03, y + 0.03, z0, z1) for x, y, z0, z1 in ((1.65, 1.8, 0.9, 2.32), (1.60, 4.0, 1.3, 2.82), (1.52, 6.6, 2.1, 3.42))]
D.put('jk_line')
for s in (-1, 1):
    for i in range(3): t = 0.16 + 0.34 * i; [D.put(u, (s * lerp(1.66, 1.52, t), lerp(1.7, 6.7, t), lerp(2.28, 3.42, t) - 0.03)) for u in RL]
p = D.part('jk_eye', 'Painted eye', '#f4ead6').note('뱃머리에 그린 눈: 흰 동그라미와 검은 점.')
q = D.part('jk_pupil', 'Painted pupil', '#2a2522').note('눈동자.')
for s in (-1, 1): p.prism(ngon(0.20, 9, 0, -5.55, 0.92), 'yz', s * 1.27 - (0.05 if s < 0 else 0.0), 0.05); q.prism(ngon(0.10, 8, 0, -5.58, 0.92), 'yz', s * 1.325 - (0.02 if s < 0 else 0.0), 0.02)
D.put('jk_eye'); D.put('jk_pupil')

# ───────── 설 꽃시장 ─────────
D.group('flower', (78, 0, 0))
p = D.part('fs_step', 'Display steps', '#b9402f').note('붉은 천을 덮은 세 단 진열대.')
for i in range(3): p.box(-1.5, 1.5, -0.95 + 0.52 * i, 0.70, -0.05 if i == 0 else 0.30 * i, 0.30 * (i + 1))
D.put('fs_step')
p = D.part('fs_trim', 'Gold trim', '#e6b04a', GOLD, 'sew').note('단마다 두른 금빛 술 띠.')
for i in range(3): p.box(-1.505, 1.505, -0.965 + 0.52 * i, -0.945 + 0.52 * i, 0.30 * (i + 1) - 0.06, 0.30 * (i + 1) - 0.01)
D.put('fs_trim')
p = D.part('fs_pole', 'Bamboo frame', '#c5a463', BAMBOO, 'cut').note('대나무 뼈대.')
for x in (-1.62, 1.62): p.lathe([(0.04, -0.2), (0.036, 2.62)], 5, at=(x, 0.72, 0)); p.lathe([(0.04, -0.2), (0.036, 2.40)], 5, at=(x, -1.0, 0))
D.put('fs_pole'); p = D.part('fs_beam', 'Bamboo beams', '#c5a463', BAMBOO, 'cut').note('대나무 가로대.'); p.prism(ngon(0.03, 4, 0, -1.0, 2.36), 'yz', -1.75, 3.5)
for x in (-1.70, 1.70): p.beam([x, -1.15, 2.29], [x, 0.85, 2.54], ngon(0.03, 4))
D.put('fs_beam')
for name, st, col in (('fs_awn_a', 0, '#cf3f2e'), ('fs_awn_b', 1, '#f3c65a')):
    p = D.part(name, 'Awning', col, CLOTH, 'cut then sew').note('줄무늬 차양.')
    for i in range(st, 9, 2): x = -1.8 + 3.6 * i / 9; p.prism([[0.95, 2.64], [-1.25, 2.36], [-1.25, 2.18], [-1.238, 2.18], [-1.238, 2.345], [0.95, 2.622]], 'yz', x, 0.4)
    D.put(name)
p = D.part('fs_back', 'Golden back cloth', '#efcf92', CLOTH, 'sew').note('뒤를 막은 금빛 천.'); fold = [[-1.6 + 3.2 * i / 10, 0.74 + (0.03 if i % 2 else 0)] for i in range(11)]; p.prism(fold + [[x, y + 0.012] for x, y in reversed(fold)], 'xy', 0.1, 2.42); D.put('fs_back')
p = D.part('fs_sign', 'Blank gold board', '#e6b04a', GOLD, 'coat').note('글자 없는 금빛 가로판.'); p.box(-0.8, 0.8, -1.30, -1.26, 2.42, 2.74, chamfer=0.01, edges='front'); D.put('fs_sign')
# 금귤 나무
p = D.part('kq_pot', 'Glazed pot', '#3f7fa8', '"Stoneware" (density: 2300 kg/m3)', 'mold').note('푸른 화분.'); p.lathe([(0.10, 0), (0.17, 0.10), (0.165, 0.22)], 8)
p = D.part('kq_trunk', 'Kumquat trunk', '#7a5c42', '"Branch" (density: 700 kg/m3)', '"growing"').note('금귤 나무 줄기.'); p.lathe([(0.022, 0.2), (0.014, 0.50)], 4)
p = D.part('kq_leaf', 'Kumquat leaves', '#3f7038', LEAF, '"growing"').note('둥글게 다듬은 잎.'); p.lathe([(0.10, 0.40), (0.23, 0.56), (0.18, 0.80), (0.03, 0.98)], 7)
p = D.part('kumquat', 'Kumquat', '#f0922a', FOOD, '"growing"').note('금귤.'); p.lathe([(0.010, -0.034), (0.036, 0.0), (0.010, 0.034)], 4)
for k, (x, y, z) in enumerate(((-1.22, 0.38, 0.90), (1.22, 0.38, 0.90), (-0.02, 0.40, 0.90))):
    for u in ('kq_pot', 'kq_trunk', 'kq_leaf'): D.turn(u, (x, y, z), 40 * k)
    for d in domes(10, -0.55, k): D.put('kumquat', (x + 0.222 * d[0], y + 0.222 * d[1], z + 0.64 + 0.28 * d[2]))
# 복숭아꽃 가지
p = D.part('pv_vase', 'Tall vase', '#dfe6ea', '"Stoneware" (density: 2300 kg/m3)', 'mold').note('흰 바탕에 푸른 띠 꽃병.'); p.lathe([(0.09, 0), (0.15, 0.18), (0.13, 0.36), (0.06, 0.44), (0.09, 0.50)], 8)
p = D.part('pv_branch', 'Peach branches', '#5b4032', '"Branch" (density: 700 kg/m3)', '"growing"').note('위로 뻗은 복숭아 가지.'); q = D.part('pv_bloom', 'Peach blossom', '#f48fb0', LEAF, '"growing"').note('복숭아꽃.')
for i in range(6):
    a = 1.05 * i; e = [0.42 * math.cos(a), 0.30 * math.sin(a), 1.35 + 0.14 * (i % 3)]; m_ = [e[0] * 0.45, e[1] * 0.45, 0.85]; p.sweep([[0.03 * math.cos(a), 0.03 * math.sin(a), 0.42], m_, e], ngon(0.014, 3), up=(1, 0.2, 0))
    for j in range(7): t = 0.1 + 0.9 * j / 6; c = [lerp(m_[v], e[v], t) + rng.uniform(-0.05, 0.05) for v in range(3)]; zz, xx = aim([rng.uniform(-1, 1), rng.uniform(-1, 0.4), rng.uniform(-0.2, 1)]); yy = cross(zz, xx); plate(q, [add(c, add(mul(xx, 0.066 * math.cos(1.571 * u)), mul(yy, 0.066 * math.sin(1.571 * u)))) for u in range(4)])
for x in (-0.62, 0.62): D.turn('pv_vase', (x, 0.42, 0.90), 0); D.turn('pv_branch', (x, 0.42, 0.90), 60 * x); D.turn('pv_bloom', (x, 0.42, 0.90), 60 * x)
# 수선화 접시
p = D.part('nc_bowl', 'Shallow bowl', '#4f8a80', '"Stoneware" (density: 2300 kg/m3)', 'mold').note('수선화를 띄운 얕은 그릇.'); p.lathe([(0.10, 0), (0.15, 0.07)], 8)
p = D.part('nc_leaf', 'Narcissus leaves', '#6a9f52', LEAF, '"growing"').note('곧은 잎.')
for i in range(8): a = 0.785 * i; b = [0.05 * math.cos(a), 0.05 * math.sin(a), 0.05]; s = [-0.014 * math.sin(a), 0.014 * math.cos(a), 0]; plate(p, [add(b, s), sub(b, s), [0.13 * math.cos(a + 0.3), 0.13 * math.sin(a + 0.3), 0.34 + 0.03 * (i % 3)]])
blooms(D, 'nc_white', 'Narcissus petals', '#fbf6e8', domes(9, 0.35, 1.0), 0.054, (0, 0, 0.20), (0.13, 0.13, 0.20), 5, rng, 0.5); 
q = D.part('nc_yellow', 'Narcissus cups', '#f3b62e', LEAF, '"growing"').note('노란 꽃 속.')
for x, y in ((-1.2, -0.12), (-0.78, -0.18), (0.80, -0.14), (1.22, -0.18)):
    for u in ('nc_bowl', 'nc_leaf', 'nc_white'): D.turn(u, (x, y, 0.60), 70 * x)
del D.parts['nc_yellow']
# 앞줄의 국화와 꽃다발 통
p = D.part('bk_pail', 'Flower pail', '#c9ced0', STEEL, 'stamp').note('꽃을 담은 양철통.'); p.lathe([(0.10, 0), (0.135, 0.24)], 8)
p = D.part('bk_leaf', 'Flower leaves', '#4f7f43', LEAF, '"growing"').note('꽃 밑의 잎.'); p.lathe([(0.12, 0.20), (0.19, 0.34), (0.04, 0.50)], 6)
for i, (c, h) in enumerate(dict(yellow='#f3b92e', red='#d8402f', pink='#ee8fb4', orange='#ee7f2c').items()): blooms(D, f'bk_{c}', 'Flowers, ' + c, h, domes(12, 0.05, i), 0.075, (0, 0, 0.32), (0.205, 0.205, 0.22), 5, rng)
for i, c in enumerate(('yellow', 'red', 'pink', 'orange', 'yellow', 'red')):
    at = (-1.25 + 0.50 * i, -0.68 + 0.03 * (i % 2), 0.30)
    for u in ('bk_pail', 'bk_leaf', f'bk_{c}'): D.turn(u, at, 40 * i)
FL = redlamp('fl', 0.72)
for x in (-1.5, 1.5):
    for u in FL: D.put(u, (x, -1.12, 2.17))
p = D.part('fs_bulb', 'Bulb', '#ffd890', GLASS, 'mold').note('전구.'); p.lathe([(0.012, -0.13), (0.050, -0.07), (0.012, 0.0)], 4)
for i in range(4): D.put('fs_bulb', (-0.9 + 0.6 * i, -1.12, 2.20))

# ───────── 연두색 포르투갈풍 저택 (8x6x6) ─────────
D.group('house', (88, 0, 0))
X, YF, YB = 3.7, -1.6, 2.7; G1, TOP = 0.45, 4.55
p = D.part('ph_base', 'Granite base', '#aaa296', STONE, 'carve').note('화강암 기단과 앞 계단.'); p.box(-X - 0.25, X + 0.25, -2.95, YB + 0.2, -0.4, G1, chamfer=0.03)
for i in range(2): p.box(-0.95, 0.95, -3.2 - 0.27 * (1 - i), -2.9, -0.4 if i == 0 else 0, 0.15 * (i + 1))
D.put('ph_base')
p = D.part('ph_wall', 'Pistachio walls', '#a9cdb0', LIME, 'cast as "Plastering"').note('연두색 회벽.')
op = [arch_ for arch_ in ()]
arch = lambda cx, w, z0, z1, k=6: [[cx - w / 2, z0], [cx + w / 2, z0]] + arc(cx, z1, w / 2, 0, 180, k)
wins = [-2.75, -1.45, 1.45, 2.75]
p.prism([[-X, G1 - 0.1], [X, G1 - 0.1], [X, TOP], [-X, TOP]], 'xz', -YF - 0.2, 0.2, holes=' + '.join([f'polygon({pts(arch(x, 0.78, 1.25, 2.55))})' for x in wins] + [f'polygon({pts(arch(0, 1.15, G1, 2.55))})']))
for s in (-1, 1): p.box(min(s * X, s * (X - 0.2)), max(s * X, s * (X - 0.2)), YF + 0.1, YB, G1 - 0.1, TOP)
p.box(-X, X, YB - 0.2, YB, G1 - 0.1, TOP); D.put('ph_wall')
p = D.part('ph_white', 'White trim', '#f6f1e6', LIME, 'cast').note('흰 장식: 모서리 기둥, 처마 띠, 창 둘레.')
for x in (-X, X): p.box(x - 0.17, x + 0.17, YF - 0.06, YF + 0.12, G1, TOP)
p.box(-X - 0.10, X + 0.10, YF - 0.12, YB + 0.10, TOP - 0.02, TOP + 0.22); p.box(-X - 0.24, X + 0.24, YF - 0.26, YB + 0.24, TOP + 0.20, TOP + 0.34)
for x, w, z0 in [(x, 0.78, 1.25) for x in wins] + [(0, 1.15, G1)]: o = arch(x, w + 0.26, z0, 2.55); i_ = arch(x, w, z0, 2.55); p.prism(o[1:] + [o[0]] + [i_[0]] + list(reversed(i_[1:])), 'xz', -YF, 0.05)
for x in wins: p.box(x - 0.55, x + 0.55, YF - 0.10, YF + 0.02, 1.13, 1.25)
D.put('ph_white')
p = D.part('ph_glow', 'Lit windows', '#ffcf8a', GLASS, 'cut').note('창과 문 안의 불빛.')
for x in wins: p.prism(arch(x, 0.78, 1.25, 2.55), 'xz', -YF - 0.14, 0.02)
p.prism(arch(0, 1.15, G1, 2.55), 'xz', -YF - 0.14, 0.02)
for s in (-1, 1):
    for y in (-0.5, 1.5): p.box(min(s * X, s * (X + 0.02)), max(s * X, s * (X + 0.02)), y - 0.38, y + 0.38, 1.35, 2.85)
D.put('ph_glow')
p = D.part('ph_upper', 'Upper vents', '#ffdca6', GLASS, 'cut').note('이층의 작은 창.'); q = D.part('ph_upper_rim', 'Upper window rims', '#f6f1e6', LIME, 'cast').note('작은 창의 흰 테와 살.')
for x in (-2.75, -1.45, 0, 1.45, 2.75):
    plate(p, [[x - 0.30, YF - 0.006, 3.52], [x + 0.30, YF - 0.006, 3.52], [x + 0.30, YF - 0.006, 4.12], [x - 0.30, YF - 0.006, 4.12]], 0.004, 0)
    q.prism(f'rect(780 mm, 780 mm, center: {pt([x, 3.82])})', 'xz', -YF, 0.05, holes=f'rect(600 mm, 600 mm, center: {pt([x, 3.82])})'); q.box(x - 0.02, x + 0.02, YF - 0.03, YF, 3.52, 4.12)
D.put('ph_upper'); D.put('ph_upper_rim')
p = D.part('ph_frame', 'White window bars', '#f6f1e6').note('흰 창살과 문살.')
for x in wins: p.box(x - 0.022, x + 0.022, YF + 0.05, YF + 0.10, 1.25, 2.92); [p.box(x - 0.38, x + 0.38, YF + 0.05, YF + 0.10, z - 0.02, z + 0.02) for z in (1.90, 2.53)]
p.box(-0.03, 0.03, YF + 0.04, YF + 0.10, G1, 3.1); [p.box(-0.57, 0.57, YF + 0.04, YF + 0.10, z - 0.03, z + 0.03) for z in (2.53,)]; p.box(-0.56, 0.56, YF + 0.05, YF + 0.10, G1, 1.15)
for s in (-1, 1):
    for y in (-0.5, 1.5): a, b = sorted((s * X, s * (X + 0.05))); p.box(a, b, y - 0.50, y - 0.38, 1.25, 2.95); p.box(a, b, y + 0.38, y + 0.50, 1.25, 2.95); p.box(a, b, y - 0.55, y + 0.55, 2.85, 2.98); p.box(a, b, y - 0.55, y + 0.55, 1.20, 1.35); p.box(a, b, y - 0.02, y + 0.02, 1.35, 2.85)
D.put('ph_frame')
p = D.part('ph_shutter', 'Green shutters', '#4f8570').note('활짝 연 짙은 초록 덧문.')
for x in wins:
    for s in (-1, 1): cx = x + s * 0.60; p.box(cx - 0.17, cx + 0.17, YF - 0.05, YF, 1.28, 2.62)
D.put('ph_shutter')
q = D.part('ph_slat', 'Shutter slats', '#6aa38c').note('덧문의 가로 살.')
for x in wins:
    for s in (-1, 1):
        cx = x + s * 0.60
        for i in range(5): z = 1.42 + 0.25 * i; q.box(cx - 0.12, cx + 0.12, YF - 0.062, YF - 0.05, z - 0.07, z + 0.05)
D.put('ph_slat')
# 앞 회랑: 흰 기둥 여섯과 난간, 낮은 지붕
p = D.part('ph_col', 'Veranda column', '#f6f1e6', LIME, 'cast').note('회랑의 흰 둥근 기둥.'); p.box(-0.14, 0.14, -0.14, 0.14, G1, G1 + 0.14); p.lathe([(0.105, G1 + 0.13), (0.09, 2.72)], 8); p.box(-0.14, 0.14, -0.14, 0.14, 2.70, 2.84)
CX = [-3.55, -2.13, -0.80, 0.80, 2.13, 3.55]
for x in CX: D.put('ph_col', (x, -2.72, 0))
p = D.part('ph_veranda', 'Veranda roof', '#f6f1e6', LIME, 'cast').note('회랑의 흰 처마 띠.'); p.box(-3.75, 3.75, -2.90, YF, 2.82, 3.04); p.box(-3.85, 3.85, -3.0, YF, 3.02, 3.10); D.put('ph_veranda')
p = D.part('ph_balus', 'Balustrade', '#f6f1e6', LIME, 'cast').note('기둥 사이의 흰 난간.')
for a, b in zip(CX, CX[1:]):
    if a == -0.80: continue
    p.box(a + 0.1, b - 0.1, -2.79, -2.65, G1 + 0.62, G1 + 0.72); p.box(a + 0.1, b - 0.1, -2.77, -2.67, G1 + 0.02, G1 + 0.10)
D.put('ph_balus')
q = D.part('ph_bal', 'Baluster', '#fbf7ee', LIME, 'cast').note('배가 부른 난간 기둥.'); q.lathe([(0.035, 0.10), (0.058, 0.26), (0.03, 0.62)], 5)
for a, b in zip(CX, CX[1:]):
    if a == -0.80: continue
    k = 4
    for i in range(k): D.put('ph_bal', (lerp(a + 0.1, b - 0.1, (i + 0.5) / k), -2.72, G1))
RT = 0.07; TR = [[-RT, -0.03], [-RT * 0.6, 0.055], [RT * 0.6, 0.055], [RT, -0.03]]
RX, RY = X + 0.42, (YB - YF) / 2 + 0.44; CY = (YF + YB) / 2
R1_ = Curved('phf', RX, RY, TOP + 0.30, 1.35, RY, curve=0.10, lift=0.0, hip=True); R1_.slab(D, 'Tile roof', '#b5633f', stations=2, us=(0, 1), thick=0.06); R1_.rows(D, 0.36, TR, segs=1, title='Clay tile rows', color='#c4704a')
R2_ = Curved('phs', RY, RX, TOP + 0.30, 1.35, RY, curve=0.10, lift=0.0, hip=True); R2_.slab(D, 'Tile roof, side', '#b5633f', stations=2, us=(0, 1), thick=0.06); R2_.rows(D, 0.36, TR, segs=1, title='Clay tile rows, side', color='#c4704a')
for u in ('phf_bed', 'phf_rows'): D.turn(u, (0, CY, 0), 0); D.turn(u, (0, CY, 0), 180)
for u in ('phs_bed', 'phs_rows'): D.turn(u, (0, CY, 0), 90); D.turn(u, (0, CY, 0), -90)
p = D.part('ph_ridge', 'Ridge tiles', '#d08a63', TILE, 'mold').note('용마루와 귀마루의 기와.')
zt = TOP + 0.30 + 1.35 + 0.02; p.box(-(RX - RY) - 0.05, RX - RY + 0.05, CY - 0.09, CY + 0.09, zt - 0.08, zt + 0.08)
for sx in (-1, 1):
    for sy in (-1, 1): p.beam([sx * (RX - RY), CY, zt], [sx * (RX + 0.02), CY + sy * (RY + 0.02), TOP + 0.36], [[-0.085, -0.05], [0.085, -0.05], [0.05, 0.075], [-0.05, 0.075]])
D.put('ph_ridge')
p = D.part('ph_lamp', 'Veranda lamp', '#ffd38a', GLASS, 'mold').note('회랑에 매단 등.'); p.lathe([(0.07, 2.25), (0.11, 2.50)], 6); q = D.part('ph_lamp_iron', 'Lamp iron', '#2c3134', '"Cast iron" (density: 7200 kg/m3)', 'cast').note('등의 쇠.'); q.lathe([(0.13, 2.49), (0.02, 2.62)], 6); q.box(-0.01, 0.01, -0.01, 0.01, 2.6, 2.84)
for x in (-1.45, 1.45):
    for u in ('ph_lamp', 'ph_lamp_iron'): D.put(u, (x, -2.2, 0))

# ───────── 딤섬 상 ─────────
D.group('dim', (98, 0, 0))
p = D.part('ds_top', 'Round table', '#7b3f2a').note('붉은 나무 둥근 탁자.'); p.lathe([(0.56, 0.68), (0.58, 0.70), (0.57, 0.735)], 18); D.put('ds_top')
p = D.part('ds_leg', 'Table pedestal', '#5f2f20').note('탁자 다리.'); p.lathe([(0.30, -0.05), (0.28, 0.04), (0.08, 0.10), (0.06, 0.55), (0.20, 0.68)], 8); D.put('ds_leg')
p = D.part('ds_susan', 'Turning tray', '#e6d3b0').note('가운데 돌림판.'); p.lathe([(0.30, 0.735), (0.30, 0.765)], 14); D.put('ds_susan')
def steamer(tag, open_):
    p = D.part(f'{tag}_wall', 'Bamboo steamer', '#d9b273', BAMBOO, '"steam bending" then "weaving"').note('대나무 찜통 한 층.'); p.prism(ngon(0.135, 11), 'xy', 0, 0.065, holes=f'polygon({pts(ngon(0.118, 11))})'); p.prism(ngon(0.125, 11), 'xy', 0.012, 0.012)
steamer('st', True)
p = D.part('st_lid', 'Steamer lid', '#cfa565', BAMBOO, '"weaving"').note('엮은 대나무 뚜껑.'); p.lathe([(0.138, 0), (0.138, 0.028), (0.02, 0.052)], 11); p.box(-0.03, 0.03, -0.012, 0.012, 0.045, 0.068)
p = D.part('st_band', 'Steamer band', '#a87b42', BAMBOO, 'bend').note('찜통을 두른 짙은 띠.'); p.prism(ngon(0.140, 11), 'xy', 0.02, 0.018, holes=f'polygon({pts(ngon(0.130, 11))})')
for x, y, n_ in ((-0.13, 0.11, 3), (0.16, 0.08, 2)):
    for i in range(n_): D.turn('st_wall', (x, y, 0.765 + 0.066 * i), 11 * i); D.turn('st_band', (x, y, 0.765 + 0.066 * i), 11 * i)
D.put('st_lid', (-0.13, 0.11, 0.765 + 0.066 * 3))
D.put('st_wall', (0.0, -0.15, 0.765)); D.put('st_band', (0.0, -0.15, 0.765))
p = D.part('dm_shrimp', 'Shrimp dumpling', '#f6d9cc', FOOD, 'fold then "steaming"').note('속이 비치는 새우 만두: 주름이 잡혀 있다.'); p.lathe([(0.020, 0), (0.036, 0.012), (0.026, 0.032), (0.006, 0.042)], 7, squash=0.72)
q = D.part('dm_siu', 'Pork dumpling', '#efc24e', FOOD, 'fold then "steaming"').note('노란 피의 열린 만두.'); q.lathe([(0.024, 0), (0.032, 0.018), (0.027, 0.038)], 7); q2 = D.part('dm_roe', 'Dumpling topping', '#ef8a35', FOOD, 'cut').note('위에 얹은 주황 알.'); q2.lathe([(0.018, 0.036), (0.006, 0.046)], 6)
p = D.part('dm_bun', 'Steamed bun', '#fbf5e8', FOOD, 'fold then "steaming"').note('폭신한 흰 찐빵: 위가 꽃처럼 벌어졌다.'); p.lathe([(0.034, 0), (0.046, 0.018), (0.032, 0.044), (0.010, 0.052)], 8)
for i in range(4): a = 1.57 * i + 0.4; D.turn('dm_shrimp', (0.0 + 0.062 * math.cos(a), -0.15 + 0.062 * math.sin(a), 0.789), 57 * i)
for i in range(4): a = 1.57 * i; [D.turn(u, (0.16 + 0.062 * math.cos(a), 0.08 + 0.062 * math.sin(a), 0.855), 30 * i) for u in ('dm_siu', 'dm_roe')]
p = D.part('ds_plate', 'White plate', '#f4f1ea', '"Stoneware" (density: 2300 kg/m3)', 'mold').note('접시.'); p.lathe([(0.05, 0), (0.095, 0.014)], 10)
for x in (-0.42, 0.42): D.put('ds_plate', (x, -0.05, 0.735))
for x, y in ((-0.44, -0.05), (-0.39, -0.02)): D.turn('dm_shrimp', (x, y, 0.748), 200 * x)
D.put('dm_bun', (0.42, -0.05, 0.747)); D.put('dm_bun', (0.36, -0.30, 0.747)); D.put('ds_plate', (0.36, -0.32, 0.735)); D.put('dm_bun', (0.40, -0.36, 0.747))
p = D.part('ds_cup', 'Tea cup', '#e9eef0', '"Stoneware" (density: 2300 kg/m3)', 'mold').note('손잡이 없는 찻잔.'); p.lathe([(0.018, 0), (0.034, 0.042)], 8); q = D.part('ds_tea', 'Tea', '#b5702e', FOOD, '"pouring"').note('차.'); q.lathe([(0.026, 0.030), (0.031, 0.036)], 8)
for x, y in ((-0.40, 0.20), (0.44, 0.16)): D.put('ds_cup', (x, y, 0.735)); D.put('ds_tea', (x, y, 0.737))
p = D.part('ds_pot', 'Teapot', '#c8d6dc', '"Stoneware" (density: 2300 kg/m3)', 'mold').note('푸른 띠를 두른 흰 찻주전자.'); p.lathe([(0.05, 0), (0.085, 0.045), (0.078, 0.095), (0.035, 0.125), (0.012, 0.135), (0.014, 0.155)], 9)
p.sweep([[0.07, 0, 0.05], [0.125, 0, 0.09], [0.145, 0, 0.13]], ngon(0.013, 4)); p.sweep([[-0.075, 0, 0.10], [-0.13, 0, 0.09], [-0.125, 0, 0.045], [-0.08, 0, 0.035]], ngon(0.008, 3), up=(0, 1, 0)); D.turn('ds_pot', (-0.30, -0.33, 0.735), 200)
p = D.part('ds_stick', 'Chopsticks', '#3c2a22').note('젓가락.')
for d in (-0.012, 0.012): p.box(-0.004 + d, 0.004 + d, -0.11, 0.11, 0, 0.008)
for x in (-0.52, 0.52): D.turn('ds_stick', (x, -0.02, 0.736), 6 if x > 0 else -6)
p = D.part('ds_seat', 'Stool seat', '#8f4a30').note('둥근 의자 앉는 판. 높이 0.43.'); p.lathe([(0.19, 0.385), (0.205, 0.40), (0.20, 0.43)], 12)
q = D.part('ds_stool', 'Stool legs', '#5f2f20').note('의자 다리와 가로 살.')
for i in range(4): a = math.pi / 4 + math.pi / 2 * i; q.beam([0.18 * math.cos(a), 0.18 * math.sin(a), -0.05], [0.13 * math.cos(a), 0.13 * math.sin(a), 0.39], [[-0.02, -0.02], [0.02, -0.02], [0.02, 0.02], [-0.02, 0.02]], up=(math.cos(a), math.sin(a), 0))
q.box(-0.15, 0.15, -0.012, 0.012, 0.14, 0.17) if False else None
for x in (-0.80, 0.80): D.put('ds_seat', (x, 0, 0)); D.put('ds_stool', (x, 0, 0))
D.save()
