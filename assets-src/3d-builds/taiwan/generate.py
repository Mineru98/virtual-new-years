"""대만(여덟 단 탑, 산양 가족 종이등, 기찻길 옆 벽돌집, 야시장 노점)을 3D Builds 파일로 쓴다. 사용법: python3 generate.py <폴더>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'japan-city'))
from c1kit import *
D = Design(sys.argv[1], '대만', '왼쪽부터 여덟 단 탑, 산양 가족 종이등, 기찻길 옆 벽돌집, 야시장 노점. 모두 새로 그린 모양이다.')
rng = random.Random(21)

# ───────── 여덟 단 탑 (높이 60): 팔각 꽃봉오리가 겹친 새 모양 ─────────
D.group('tower', (0, 0, 0))
A8 = math.pi / 8; H0, TH, NT = 10.6, 4.55, 8
R0, R1 = 3.75, 4.95    # 단마다 아래가 좁고 위가 벌어진다
p = D.part('tt_podium', 'Podium', '#3f6f6c', GLASS, 'cast').note('넓은 받침 건물: 팔각으로 좁아진다.'); p.lathe([(8.2, -0.6), (7.9, 3.0), (6.9, 3.4), (4.9, H0 - 0.6), (4.2, H0 + 0.1)], 8, start=A8); D.put('tt_podium')
p = D.part('tt_podium_band', 'Podium cornice', '#d8b36a', GOLD, 'cast').note('받침의 금빛 띠.'); p.lathe([(8.0, 2.95), (8.1, 3.05), (8.05, 3.4), (7.1, 3.5)], 8, start=A8); p.lathe([(4.95, H0 - 0.65), (5.05, H0 - 0.55), (5.0, H0 - 0.2), (4.1, H0 - 0.1)], 8, start=A8); D.put('tt_podium_band')
p = D.part('tt_body', 'Glass tier', '#3d7472', GLASS, 'cast').note('탑 한 단: 꽃봉오리처럼 위로 벌어진 팔각 유리 몸.'); p.lathe([(R0, 0), (R1, TH - 0.55)], 8, start=A8)
q = D.part('tt_lip', 'Golden lip', '#dcb870', GOLD, 'cast').note('단 위 끝의 금빛 처마.'); q.lathe([(R1 - 0.02, TH - 0.62), (R1 + 0.28, TH - 0.42), (R1 + 0.22, TH - 0.12), (R0 + 0.1, TH + 0.05)], 8, start=A8)
# 한 면의 창: 층 세 줄, 칸 다섯. 켜진 창과 꺼진 창을 따로 둔다
ap = math.cos(A8); d0, d1 = R0 * ap, R1 * ap; hh = TH - 0.55; w0, w1 = R0 * math.sin(A8), R1 * math.sin(A8); slope = (d1 - d0) / hh
def window_face(tag, pattern):
    lit = D.part(f'tt_lit{tag}', 'Lit windows', '#ffd892', GLASS, 'cut').note('한 면의 켜진 창.'); dark = D.part(f'tt_dim{tag}', 'Dark windows', '#24494c', GLASS, 'cut').note('한 면의 꺼진 창.')
    for r in range(3):
        z0, z1 = 0.42 + 1.16 * r, 0.42 + 1.16 * r + 0.80
        for c in range(4):
            f = lambda z, t: [(lerp(w0, w1, z / hh) - 0.22) * t, -(d0 + slope * z) - 0.02, z]; a, b = -1 + 2 * c / 4 + 0.05, -1 + 2 * (c + 1) / 4 - 0.05
            plate(lit if pattern[r][c] == '1' else dark, [f(z0, a), f(z0, b), f(z1, b), f(z1, a)], 0.004)
window_face('a', ('1101', '0111', '1011')); window_face('b', ('1011', '1110', '0101'))
m = D.part('tt_rib', 'Corner rib', '#dcb870', GOLD, 'cast').note('모서리의 금빛 살: 꽃잎 등줄기처럼 위에서 밖으로 말린다.')
c8 = [math.cos(A8), math.sin(A8)]; pth = [[r, 0, z] for r, z in ((R0 + 0.02, 0.05), (R1 + 0.02, hh), (R1 + 0.52, TH - 0.25), (R1 + 0.62, TH + 0.35))]; m.sweep(pth, [[-0.10, -0.09], [0.10, -0.09], [0.0, 0.12]], up=(0, 1, 0))
for k in range(NT):
    z = H0 + TH * k; D.put('tt_body', (0, 0, z)); D.put('tt_lip', (0, 0, z))
    for i in range(8):
        t = 'a' if (i * 3 + k) % 2 else 'b'
        for u in ('tt_lit', 'tt_dim'): D.turn(u + t, (0, 0, z), 45 * i)
        if i % 2 == 0: D.turn('tt_rib', (0, 0, z), 45 * i + 22.5 + 0)
        else: D.turn('tt_rib', (0, 0, z), 45 * i + 22.5)
Z = H0 + TH * NT
p = D.part('tt_crown', 'Crown', '#3d7472', GLASS, 'cast').note('꼭대기의 작은 단 둘.'); p.lathe([(2.5, Z - 0.05), (3.1, Z + 1.5)], 8, start=A8); p.lathe([(1.5, Z + 1.6), (1.9, Z + 2.9)], 8, start=A8); D.put('tt_crown')
p = D.part('tt_crown_lip', 'Crown lips', '#dcb870', GOLD, 'cast').note('꼭대기 단의 금빛 처마.'); p.lathe([(3.1, Z + 1.42), (3.3, Z + 1.55), (1.7, Z + 1.75)], 8, start=A8); p.lathe([(1.9, Z + 2.82), (2.08, Z + 2.95), (0.6, Z + 3.2)], 8, start=A8); D.put('tt_crown_lip')
p = D.part('tt_spire', 'Spire', '#e6e2d6', STEEL, 'weld').note('첨탑.'); p.lathe([(0.62, Z + 3.1), (0.30, Z + 5.2), (0.05, 60.0)], 8); D.put('tt_spire')
p = D.part('tt_light', 'Night lights', '#ffcf7a', GLASS, 'mold').note('단마다 두른 빛 띠와 첨탑의 등.')
p.lathe([(R1 + 0.30, TH - 0.40), (R1 + 0.27, TH - 0.28)], 8, start=A8)
q = D.part('tt_ball', 'Spire light', '#ffe2a8', GLASS, 'mold').note('첨탑의 둥근 등.')
q.lathe([(0.35, Z + 5.0), (0.58, Z + 5.35), (0.35, Z + 5.7)], 8); D.put('tt_ball')
for k in range(NT): D.put('tt_light', (0, 0, H0 + TH * k))
p = D.part('tt_base_win', 'Podium windows', '#ffd892', GLASS, 'cut').note('받침 건물의 창과 문.')
ap0 = lambda z: lerp(8.2, 7.9, (z + 0.6) / 3.6) * ap
for i in range(4): x = -2.1 + 1.4 * i; plate(p, [[x - 0.58, -ap0(0.3) - 0.03, 0.3], [x + 0.58, -ap0(0.3) - 0.03, 0.3], [x + 0.58, -ap0(2.5) - 0.03, 2.5], [x - 0.58, -ap0(2.5) - 0.03, 2.5]], 0.004)
sl = lambda z: lerp(6.9, 4.9, (z - 3.4) / (H0 - 4.0)) * ap
for r in range(4):
    z0, z1 = 4.1 + 1.45 * r, 4.1 + 1.45 * r + 0.9; w = sl(z1) * math.tan(A8) - 0.35
    for c in range(3): a, b = -w + 2 * w * c / 3 + 0.08, -w + 2 * w * (c + 1) / 3 - 0.08; plate(p, [[a, -sl(z0) - 0.03, z0], [b, -sl(z0) - 0.03, z0], [b, -sl(z1) - 0.03, z1], [a, -sl(z1) - 0.03, z1]], 0.004)
for i in range(8): D.turn('tt_base_win', (0, 0, 0), 45 * i)

# ───────── 산양 가족 종이등 (높이 3) ─────────
D.group('goats', (24, 0, 0))
def goat(tag, k, detail, beard=True, horn=1.0):
    """산양 하나: 몸, 뿔, 귀, 담요, 발굽을 색 종이로 나눈다. 앞이 -Y. k는 크기."""
    import re
    big = lambda t: re.sub(r'(-?\d+(?:\.\d+)?) mm', lambda m: f'{float(m[1]) * k:.1f} mm', t)
    p = D.part(f'{tag}_body', 'Goat body lantern', '#fff0d2', PAPER, 'glue then "drying"').note('종이를 바른 산양 몸: 속에서 빛이 난다.')
    p.raw(big(f'''  body = sculpt([
    limb([[0, 620 mm, 1080 mm], [0, 60 mm, 1050 mm], [0, -380 mm, 1130 mm]], d: [[640 mm, 640 mm, 700 mm], [720 mm, 660 mm, 760 mm], [620 mm, 600 mm, 700 mm]]),
    limb([[0, -480 mm, 1280 mm], [0, -690 mm, 1640 mm], [0, -780 mm, 1930 mm]], d: [470 mm, 350 mm, 330 mm], blend: 160 mm),
    limb([[0, -790 mm, 2010 mm], [0, -1010 mm, 1930 mm], [0, -1210 mm, 1820 mm]], d: [[340 mm, 380 mm, 360 mm], [280 mm, 300 mm, 270 mm], [190 mm, 180 mm, 180 mm]], blend: 90 mm),
    limb([[190 mm, -420 mm, 900 mm], [200 mm, -440 mm, 480 mm], [200 mm, -430 mm, 130 mm]], d: [240 mm, 150 mm, 140 mm], pair: true, blend: 80 mm),
    limb([[190 mm, 600 mm, 900 mm], [210 mm, 690 mm, 500 mm], [200 mm, 620 mm, 130 mm]], d: [290 mm, 160 mm, 140 mm], pair: true, blend: 80 mm),
    limb([[0, 890 mm, 1300 mm], [0, 1040 mm, 1470 mm]], d: [170 mm, 90 mm], blend: 60 mm)
  ], blend: 90 mm, detail: {detail} mm)''')); 
    q = D.part(f'{tag}_horn', 'Goat horns', '#f0b13c', PAPER, 'glue').note('뒤로 휘어 넘어간 금빛 뿔.')
    pts_h = [(0.095, -0.74, 2.14), (0.15, -0.68, 2.42), (0.22, -0.45, 2.60), (0.29, -0.18, 2.58), (0.33, -0.02, 2.42)]
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(pts_h, pts_h[1:])):
            r0, r1 = (0.085, 0.072, 0.058, 0.040, 0.018)[i] * horn, (0.085, 0.072, 0.058, 0.040, 0.018)[i + 1] * horn; A_ = [s * a[0] * k, a[1] * k, lerp(2.1, a[2], horn) * k]; B_ = [s * b[0] * k, b[1] * k, lerp(2.1, b[2], horn) * k]
            z_, x_ = aim(sub(B_, A_)); L_ = math.dist(A_, B_); f0 = q.id('spot'); s0 = q.id('ring'); s1 = q.id('ring')
            q.lines.append(f'  frame {f0} = place(origin: {pt(A_)}, z: {unit(z_)}, x: {unit(x_)})\n  sketch {s0} on {f0} {{ outline = polygon({pts(ngon(r0 * k, 4))}) }}\n  frame {f0}b = place(origin: {pt(B_)}, z: {unit(z_)}, x: {unit(x_)})\n  sketch {s1} on {f0}b {{ outline = polygon({pts(ngon(r1 * k, 4))}) }}\n  {q.id("horn")} = loft([{s0}, {s1}])')
    e = D.part(f'{tag}_ear', 'Goat ears', '#f7a9a0', PAPER, 'fold').note('옆으로 난 분홍 귀.')
    for s in (-1, 1): t = [[s * 0.14, -0.80, 2.06], [s * 0.36, -0.76, 2.10], [s * 0.52, -0.74, 1.96], [s * 0.32, -0.78, 1.94]]; plate(e, [mul(v, k) for v in t], 0.012, 0.001)
    b = D.part(f'{tag}_cloth', 'Festive blanket', '#e2452f', PAPER, 'glue').note('등에 덮은 붉은 담요.'); W = 0.40
    prof = [[-W - 0.01, 0.98], [-W, 1.22], [-0.26, 1.44], [0, 1.50], [0.26, 1.44], [W, 1.22], [W + 0.01, 0.98]]; inn = [[x * 0.93, z - 0.02] for x, z in reversed(prof)]
    b.prism([[x * k, z * k] for x, z in prof + inn], 'xz', -0.52 * k, 0.72 * k)
    t = D.part(f'{tag}_trim', 'Blanket trim', '#ffcb4a', PAPER, 'glue').note('담요의 노란 테와 구름 무늬.')
    big_ = [[x * 1.03 * k, (z + 0.015) * k] for x, z in prof]; inn2 = [[x * 0.94 * k, (z - 0.01) * k] for x, z in reversed(prof)]
    t.prism(big_ + inn2, 'xz', -0.56 * k, 0.09 * k); t.prism(big_ + inn2, 'xz', 0.16 * k, 0.09 * k)
    for s in (-1, 1): t.prism(ngon(0.095 * k, 8, 0, 0.17 * k, 1.09 * k), 'yz', (s * 0.415 - 0.02) * k, 0.04 * k)
    o = D.part(f'{tag}_dark', 'Eyes, nose and hooves', '#4a2f2a', PAPER, 'coat').note('눈, 코, 발굽.')
    for s in (-1, 1):
        o.prism([[a * k, c * k] for a, c in ngon(0.036, 7, 0, -0.985, 2.03)], 'yz', (s * 0.137 - (0.02 if s < 0 else 0)) * k, 0.02 * k)
        for y in (-0.43, 0.62): o.lathe([(0.090 * k, 0.0), (0.080 * k, 0.13 * k)], 5, at=(s * 0.20 * k, y * k, 0))
    o.prism([[-0.05 * k, 1.86 * k], [0.05 * k, 1.86 * k], [0.0, 1.80 * k]], 'xz', 1.295 * k, 0.02 * k)
    if beard: w = D.part(f'{tag}_beard', 'Beard', '#fbe3b4', PAPER, 'fold').note('턱수염.'); w.lathe([(0.012 * k, 1.36 * k), (0.075 * k, 1.60 * k), (0.045 * k, 1.75 * k)], 5, at=(0, -1.10 * k, 0))
    return [f'{tag}_{u}' for u in ('body', 'horn', 'ear', 'cloth', 'trim', 'dark')] + ([f'{tag}_beard'] if beard else [])
for q in goat('ga', 1.04, 62): D.turn(q, (-0.62, 0.42, 0.30), 32)
for q in goat('gb', 0.86, 56, beard=False, horn=0.55): D.turn(q, (1.02, 0.10, 0.30), -28)
for q in goat('gc', 0.50, 40, beard=False, horn=0.28): D.turn(q, (0.10, -1.05, 0.30), 8)
p = D.part('gt_base', 'Lantern stage', '#c43a2b').note('붉은 둥근 무대.'); p.lathe([(2.0, -0.35), (2.0, 0.24), (1.94, 0.30)], 16); D.put('gt_base')
p = D.part('gt_band', 'Stage lights', '#ffcf6a', PAPER, 'glue').note('무대를 두른 노란 빛 띠.'); p.lathe([(2.03, 0.05), (2.03, 0.13)], 16); D.put('gt_band')
p = D.part('gt_petal', 'Lotus petal', '#f58fa6', PAPER, 'glue').note('무대 둘레의 연꽃잎 종이등.'); plate(p, [[-0.19, 0, 0.0], [0.19, 0, 0.0], [0.24, -0.09, 0.20], [-0.24, -0.09, 0.20]], 0.01, 0.0005); plate(p, [[-0.24, -0.09, 0.202], [0.24, -0.09, 0.202], [0, -0.13, 0.42]], 0.01, 0.0005)
for i in range(20): a = 360 * i / 20; D.turn('gt_petal', (1.98 * math.sin(math.radians(a)), -1.98 * math.cos(math.radians(a)), 0.02), a)

# ───────── 기찻길 옆 벽돌집 (5x4x6) ─────────
D.group('lane', (32, 0, 0))
X, YF, YB = 2.4, -1.7, 2.0
p = D.part('ln_wall', 'Brick walls', '#a5523b', BRICK, 'mold then "stacking"').note('붉은 벽돌 이층집. 아래층 가게 앞이 트여 있다.')
p.prism('rect(4800 mm, 5700 mm, center: [0, 2450 mm])', 'xz', -YF - 0.18, 0.18, holes='rect(3700 mm, 2250 mm, center: [0, 1275 mm]) + rect(960 mm, 1500 mm, center: [-1250 mm, 4000 mm]) + rect(960 mm, 1500 mm, center: [1250 mm, 4000 mm])')
for s in (-1, 1): p.box(min(s * X, s * (X - 0.18)), max(s * X, s * (X - 0.18)), YF + 0.05, YB, -0.4, 5.3)
p.box(-X, X, YB - 0.18, YB, -0.4, 5.3); D.put('ln_wall')
bricks(D, 'ln_brick', '#8f4331', lambda u, v: [u, YF - 0.004, v], (-2.2, 2.2, 2.95, 5.15), [(-1.82, -0.62, 3.1, 4.95), (0.62, 1.82, 3.1, 4.95)], 44, 5); D.put('ln_brick')
for s in (-1, 1): bricks(D, f'ln_brick{s + 1}', '#c0705a', (lambda s: lambda u, v: [s * (X + 0.004), s * u, v])(s), (-1.6, 1.9, 0.2, 5.1), [], 34, 8 + s); D.put(f'ln_brick{s + 1}')
p = D.part('ln_trim', 'Plaster trim', '#e7dcc6', LIME, 'cast').note('흰 띠와 기둥: 층 사이 띠, 창틀, 지붕 난간 장식.')
p.box(-X - 0.08, X + 0.08, YF - 0.10, YF + 0.05, 2.62, 2.92); p.box(-X - 0.10, X + 0.10, YF - 0.14, YF + 0.05, 5.18, 5.36)
for x in (-X, X): p.box(x - 0.16, x + 0.16, YF - 0.07, YF + 0.10, -0.4, 5.25)
for x in (-1.25, 1.25):
    for d in (-0.55, 0.48): p.box(x + d, x + d + 0.07, YF - 0.04, YF + 0.02, 3.2, 4.8)
    p.box(x - 0.62, x + 0.62, YF - 0.07, YF + 0.02, 4.75, 4.87); p.box(x - 0.62, x + 0.62, YF - 0.09, YF + 0.02, 3.13, 3.25)
p.prism([[-1.3, 5.33], [1.3, 5.33], [1.15, 5.70], [0.62, 5.76], [0.45, 6.02], [0, 6.14], [-0.45, 6.02], [-0.62, 5.76], [-1.15, 5.70]], 'xz', -YF - 0.06, 0.16)
p.box(-X - 0.05, X + 0.05, YF - 0.08, YF + 0.10, 5.36, 5.52); D.put('ln_trim')
p = D.part('ln_emblem', 'Round ornament', '#3f8a80', '"Tile" (density: 2200 kg/m3)', 'glue').note('박공의 둥근 옥색 장식.'); p.prism(ngon(0.21, 10, 0, 0, 5.72), 'xz', -YF + 0.10, 0.03); D.put('ln_emblem')
p = D.part('ln_glow', 'Lit upstairs windows', '#ffcf88', GLASS, 'cut').note('이층 창의 불빛.')
for x in (-1.25, 1.25): p.box(x - 0.48, x + 0.48, YF + 0.09, YF + 0.11, 3.25, 4.75)
D.put('ln_glow')
p = D.part('ln_frame', 'Green window frames', '#3d6f62').note('초록 창틀과 살, 가게 문틀.')
for x in (-1.25, 1.25):
    for d in (-0.46, -0.02, 0.42): p.box(x + d, x + d + 0.045, YF + 0.02, YF + 0.08, 3.25, 4.75)
    for z in (3.25, 4.25, 4.70): p.box(x - 0.48, x + 0.48, YF + 0.03, YF + 0.08, z, z + 0.05)
D.put('ln_frame')
p = D.part('ln_floor', 'Shop floor and step', '#8f877b', STONE, 'cast').note('가게 바닥과 앞 턱.'); p.box(-X, X, YF - 0.75, 0.3, -0.4, 0.165, chamfer=0.015); D.put('ln_floor')
p = D.part('ln_room', 'Lit shop inside', '#f6d49a', LIME, 'cast').note('불 켜진 가게 안.'); p.box(-1.95, 1.95, 0.10, 0.15, 0.1, 2.5)
for s in (-1, 1): p.box(min(s * 1.95, s * 1.87), max(s * 1.95, s * 1.87), YF + 0.15, 0.12, 0.1, 2.5)
D.put('ln_room')
p = D.part('ln_ceiling', 'Shop ceiling light', '#ffe0a4', GLASS, 'mold').note('가게 천장의 등.'); p.box(-1.2, 1.2, -0.95, -0.75, 2.36, 2.41); D.put('ln_ceiling')
p = D.part('ln_shelf', 'Shop counter', '#8a5d3a').note('가게 선반과 상.'); p.box(-1.6, 1.0, -0.42, -0.02, 0.85, 0.91); p.box(-1.55, 0.95, -0.38, -0.34, 0.15, 0.85); p.box(-1.7, 1.7, -0.12, 0.10, 1.55, 1.59); D.put('ln_shelf')
for i, c in enumerate(('#e8b04a', '#d9573f', '#5a9a8c', '#e9dcc0')):
    p = D.part(f'ln_goods{i}', 'Jars and boxes', c, GLASS, 'mold').note('선반의 단지와 상자.')
    for j in range(3): x = -1.5 + 1.05 * j + 0.26 * i; (p.lathe([(0.075, 1.59), (0.075, 1.80), (0.05, 1.86)], 5, at=(x, -0.02, 0)) if i % 2 == 0 else p.box(x - 0.09, x + 0.09, -0.10, 0.06, 1.59, 1.59 + 0.16 + 0.05 * j)); (p.box(x - 0.10, x + 0.10, -0.32, -0.12, 0.91, 1.02 + 0.03 * i) if x < 0.85 else None)
    D.put(f'ln_goods{i}')
for name, st, col in (('ln_awn_a', 0, '#2f8f7c'), ('ln_awn_b', 1, '#f4ead6')):
    p = D.part(name, 'Shop awning', col, CLOTH, 'cut then sew').note('가게 앞 줄무늬 차양.')
    for i in range(st, 9, 2): x = -2.2 + 4.4 * i / 9; p.prism([[YF - 0.05, 2.62], [YF - 1.0, 2.20], [YF - 1.0, 2.02], [YF - 1.012, 2.02], [YF - 1.012, 2.215], [YF - 0.05, 2.64]], 'yz', x, 4.4 / 9)
    D.put(name)
p = D.part('ln_pole', 'Awning arms', '#5b6266', STEEL, 'bend').note('차양을 받치는 쇠.')
for x in (-2.15, 2.15): p.beam([x, YF - 0.05, 1.95], [x, YF - 0.96, 2.19], ngon(0.018, 4), up=(1, 0, 0))
D.put('ln_pole')
p = D.part('ln_rail', 'Balcony rail', '#3d6f62', STEEL, 'bend then weld').note('이층의 초록 쇠 난간과 좁은 발코니.')
p.box(-2.1, 2.1, YF - 0.55, YF, 2.86, 2.94); p.box(-2.1, 2.1, YF - 0.55, YF - 0.51, 3.72, 3.77); p.box(-2.1, 2.1, YF - 0.545, YF - 0.515, 3.08, 3.11)
for s in (-1, 1): p.box(min(s * 2.1, s * 2.06), max(s * 2.1, s * 2.06), YF - 0.55, YF, 3.72, 3.77)
q = D.part('ln_bar', 'Rail bars', '#3d6f62', STEEL, 'cut').note('난간 살.')
for i in range(18): x = -2.08 + 4.16 * i / 17; q.box(x - 0.012, x + 0.012, YF - 0.542, YF - 0.518, 2.94, 3.72)
D.put('ln_rail'); D.put('ln_bar')
p = D.part('ln_sign_a', 'Blank tall sign', '#d8402f', '"Sheet metal" (density: 7000 kg/m3)', 'bend').note('글자 없는 세로 간판: 붉은 바탕. 밤에 은은하게 켜진다.'); p.box(-0.07, 0.07, -0.36, 0.36, 0, 1.75, chamfer=0.02); D.put('ln_sign_a', (-2.62, YF - 0.50, 3.15))
p = D.part('ln_sign_b', 'Blank wide sign', '#f5e6c4', '"Sheet metal" (density: 7000 kg/m3)', 'bend').note('글자 없는 가로 간판.'); p.box(-1.0, 1.0, -0.035, 0.035, -0.17, 0.17, chamfer=0.01, edges='front'); D.put('ln_sign_b', (0, YF - 1.05, 1.99)) if False else D.put('ln_sign_b', (0, YF - 0.13, 2.77))
p = D.part('ln_sign_arm', 'Sign arms', '#4a4f52', STEEL, 'cut').note('세로 간판을 잡는 쇠.')
for z in (3.45, 4.60): p.box(-2.56, -2.30, YF - 0.22, YF - 0.17, z, z + 0.05)
D.put('ln_sign_arm')
def redlamp(tag, k):
    p = D.part(f'{tag}_red', 'Red lantern', '#e23a2c', SILK, 'glue').note('둥근 붉은 등.'); p.lathe([(a * k, b * k) for a, b in ((0.09, -0.44), (0.22, -0.34), (0.22, -0.18), (0.09, -0.08))], 9)
    q = D.part(f'{tag}_gold', 'Lantern caps and tassel', '#f0bb45', GOLD, 'glue').note('금빛 테와 술.'); q.lathe([(0.10 * k, -0.095 * k), (0.085 * k, -0.045 * k)], 6); q.lathe([(0.085 * k, -0.475 * k), (0.10 * k, -0.425 * k)], 6); q.lathe([(0.045 * k, -0.74 * k), (0.02 * k, -0.47 * k)], 4); q.box(-0.006, 0.006, -0.006, 0.006, -0.06 * k, 0.02)
    return (f'{tag}_red', f'{tag}_gold')
LR = redlamp('rl', 0.95)
for i in range(5):
    for u in LR: D.put(u, (-1.76 + 0.88 * i, YF - 1.12, 2.12))
for u in LR: D.put(u, (0, YF - 0.42, 4.95))
p = D.part('ln_hang', 'Lantern line', '#4a4f52', '"Wire" (density: 7800 kg/m3)', 'cut').note('등을 건 줄.'); p.box(-2.2, 2.2, YF - 1.125, YF - 1.115, 2.12, 2.135); p.box(-0.01, 0.01, YF - 0.43, YF - 0.05, 4.95, 4.97)
for x in (-2.2, 2.2): p.box(x - 0.008, x + 0.008, YF - 1.12, YF - 0.95, 2.12, 2.14)
D.put('ln_hang')
p = D.part('ln_pot', 'Clay pots', '#b96a45', TILE, 'mold').note('화분.'); p.lathe([(0.10, 0), (0.165, 0.28)], 7)
q = D.part('ln_plant', 'Pot plants', '#4f8a45', LEAF, '"growing"').note('화분의 풀.')
for i, d in enumerate(domes(10, 0.15, 0.6)): e = [d[0] * 0.30, d[1] * 0.30, 0.25 + 0.42 * d[2]]; s = norm([-d[1], d[0], 0.01]); plate(q, [add([d[0] * 0.05, d[1] * 0.05, 0.26], mul(s, 0.05)), add([d[0] * 0.05, d[1] * 0.05, 0.26], mul(s, -0.05)), e])
for x, y, z in ((-2.05, YF - 0.45, 0.15), (2.05, YF - 0.5, 0.15), (-0.35, YF - 0.33, 2.94), (0.35, YF - 0.33, 2.94)): D.turn('ln_pot', (x, y, z), 40 * x); D.turn('ln_plant', (x, y, z), 77 * x)
p = D.part('ln_roof', 'Corrugated roof', '#7f8a88', '"Sheet metal" (density: 7000 kg/m3)', 'form').note('뒤로 기운 골함석 지붕과 물탱크.')
zig = [[-2.45 + 4.9 * i / 14, 5.28 + (0.05 if i % 2 else 0)] for i in range(15)]; p.prism(zig + [[x, z - 0.03] for x, z in reversed(zig)], 'xz', -2.15, 3.85); D.put('ln_roof')
p = D.part('ln_tank', 'Water tank', '#c9ced0', STEEL, 'spin').note('지붕 위 물탱크.'); p.lathe([(0.38, 5.55), (0.40, 6.15), (0.20, 6.32), (0.10, 6.34)], 10, at=(1.35, 1.0, 0))
for x, y in ((1.1, 0.75), (1.6, 0.75), (1.1, 1.25), (1.6, 1.25)): p.box(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 5.25, 5.6)
D.put('ln_tank')

# ───────── 야시장 노점 (버블티와 꼬치) ─────────
D.group('stall', (41, 0, 0))
p = D.part('ns_body', 'Stall body', '#e8a531').note('노란 수레 앞판.'); p.box(-1.15, 1.15, -0.42, 0.42, 0.22, 0.84); D.put('ns_body')
p = D.part('ns_panel', 'Red panels', '#cf3f2e').note('붉은 세로 널과 글자 없는 앞 간판 자리.')
for i in range(6): x = -0.96 + 0.384 * i; p.box(x - 0.155, x + 0.155, -0.44, -0.42, 0.28, 0.78)
D.put('ns_panel')
p = D.part('ns_sign', 'Blank light box', '#fff0cf', PAPER, 'glue').note('글자 없는 불 켜진 간판.'); p.box(-0.95, 0.95, -0.68, -0.58, 2.28, 2.62, chamfer=0.01, edges='front'); D.put('ns_sign')
p = D.part('ns_sign_rim', 'Sign rim', '#cf3f2e', STEEL, 'bend').note('간판의 붉은 테.'); p.prism('rect(2020 mm, 460 mm, center: [0, 2450 mm])', 'xz', 0.56, 0.14, holes='rect(1880 mm, 320 mm, center: [0, 2450 mm])'); D.put('ns_sign_rim')
p = D.part('ns_top', 'Steel counter', '#c9ced0', STEEL, 'bend').note('스테인리스 상판과 손님 쪽 선반.'); p.box(-1.2, 1.2, -0.46, 0.46, 0.84, 0.88, chamfer=0.008); p.box(-1.2, 1.2, -0.70, -0.46, 0.80, 0.83); D.put('ns_top')
p = D.part('ns_pole', 'Stall poles', '#7a8084', STEEL, 'cut').note('지붕 기둥과 바퀴 축.')
for x in (-1.12, 1.12):
    for y in (-0.40, 0.40): p.box(x - 0.02, x + 0.02, y - 0.02, y + 0.02, -0.1, 2.30)
D.put('ns_pole')
for name, st, col in (('ns_awn_a', 0, '#cf3f2e'), ('ns_awn_b', 1, '#f6ecd6')):
    p = D.part(name, 'Stall roof', col, CLOTH, 'cut then sew').note('줄무늬 지붕 천과 물결 자락.')
    for i in range(st, 9, 2):
        x = -1.32 + 2.64 * i / 9; w = 2.64 / 9; p.prism([[0.72, 2.02], [0.72, 2.16], [0.0, 2.50], [-0.80, 2.18], [-0.80, 2.03], [-0.79, 2.03], [-0.79, 2.165], [0.0, 2.48], [0.71, 2.145], [0.71, 2.02]], 'yz', x, w)
    D.put(name)
ring_ = lambda p, r, w, d: p.prism(ngon(r, 10), 'yz', -d / 2, d, holes=f'polygon({pts(ngon(r - w, 10))})')
p = D.part('ns_wheel', 'Wheel', '#3b3d40', '"Rubber" (density: 1100 kg/m3)', 'mold').note('바퀴.'); ring_(p, 0.24, 0.05, 0.06); q = D.part('ns_hub', 'Spokes', '#c9ced0', STEEL, 'weld').note('바퀴살.')
for k in range(3): a = math.pi * k / 3; c, s = math.cos(a), math.sin(a); q.prism([[-0.2 * c + 0.012 * s, -0.2 * s - 0.012 * c], [0.2 * c + 0.012 * s, 0.2 * s - 0.012 * c], [0.2 * c - 0.012 * s, 0.2 * s + 0.012 * c], [-0.2 * c - 0.012 * s, -0.2 * s + 0.012 * c]], 'yz', -0.012, 0.024)
for x in (-1.20, 1.20):
    for u in ('ns_wheel', 'ns_hub'): D.put(u, (x, 0.0, 0.24))
# 버블티: 큰 차 통과 컵
p = D.part('tea_urn', 'Tea urn', '#d9dee0', STEEL, 'spin').note('차를 담는 큰 통과 뚜껑, 꼭지.'); p.lathe([(0.145, 0), (0.152, 0.35), (0.11, 0.41), (0.03, 0.45)], 9); p.box(-0.018, 0.018, -0.21, -0.14, 0.06, 0.09); p.box(-0.022, 0.022, -0.225, -0.195, 0.03, 0.12)
q = D.part('urn_band', 'Urn band', '#7a4a30', STEEL, 'coat').note('차 통의 갈색 띠.'); q.lathe([(0.154, 0.14), (0.155, 0.24)], 9)
for x in (-0.95, -0.60):
    for u in ('tea_urn', 'urn_band'): D.put(u, (x, 0.18, 0.88))
p = D.part('cup_tea', 'Milk tea', '#c99565', '"Tea" (density: 1000 kg/m3)', '"pouring"').note('컵에 담긴 밀크티: 아래에 검은 알갱이가 가라앉아 있다.'); p.lathe([(0.044, 0.035), (0.055, 0.135)], 7)
q = D.part('cup_pearl', 'Tapioca pearls', '#2e1d18', FOOD, 'mold').note('검은 타피오카.'); q.lathe([(0.040, 0.0), (0.045, 0.037)], 7)
r_ = D.part('cup_dome', 'Cup lid', '#f4f1ea', GLASS, 'mold').note('둥근 뚜껑과 굵은 빨대.'); r_.lathe([(0.060, 0.133), (0.056, 0.155), (0.022, 0.184)], 7); r2 = D.part('cup_straw', 'Fat straw', '#e2553f', PAPER, 'papercraft').note('굵은 빨대.'); r2.beam([0, 0, 0.15], [0.018, 0, 0.255], ngon(0.012, 3), up=(0, 1, 0))
for i, (x, y) in enumerate(((-1.02, -0.18), (-0.70, -0.20), (-0.54, -0.13), (-0.95, -0.33), (-0.30, -0.58), (-0.12, -0.56))):
    for u in ('cup_tea', 'cup_pearl', 'cup_dome', 'cup_straw'): D.turn(u, (x, y, 0.88 if y > -0.45 else 0.83), 50 * i)
# 꼬치 굽는 화덕
p = D.part('ns_grill', 'Charcoal grill', '#33363a', '"Cast iron" (density: 7200 kg/m3)', 'weld').note('숯불 화덕과 석쇠.'); p.box(-0.10, 1.02, -0.34, 0.06, 0.88, 1.03); p.cutbox(-0.07, 0.99, -0.31, 0.03, 0.96, 1.03)
for i in range(6): x = 0.05 + 0.17 * i; p.box(x - 0.006, x + 0.006, -0.33, 0.05, 1.03, 1.042)
D.put('ns_grill')
p = D.part('ns_coal', 'Embers', '#ff7a2a', '"Charcoal" (density: 400 kg/m3)', '"burning"').note('이글거리는 숯.'); p.box(-0.065, 0.985, -0.305, 0.025, 0.955, 0.985); D.put('ns_coal')
for i, (c, t) in enumerate((('#b5562c', 'Grilled meat'), ('#e9b04a', 'Sweet corn'), ('#d8402f', 'Tomato'))):
    p = D.part(f'sk{i}', t + ' skewer', c, FOOD, 'cut then "grilling"').note('꼬치에 꿴 먹을거리.')
    for j in range(3): z = 0.085 + 0.066 * j; (p.box(-0.024, 0.024, -0.020, 0.020, z, z + 0.052) if i == 0 else p.lathe([(0.014, z), (0.029, z + 0.024), (0.014, z + 0.047)], 4))
p = D.part('sk_stick', 'Bamboo stick', '#dfc28a', BAMBOO, 'cut').note('대나무 꼬치.'); p.box(-0.004, 0.004, -0.004, 0.004, -0.10, 0.29)
for i in range(7): z, x = pose(90 + rng.uniform(-3, 3), 0, 90); at = (0.03 + 0.15 * i, -0.36 + 0.02, 1.068)
for i in range(6):
    zz, xx = (rng.uniform(-0.05, 0.05), 1, 0.0), (1, 0, 0); zz, xx = aim(zz)
    for u in (f'sk{i % 3}', 'sk_stick'): D.put(u, (0.05 + 0.165 * i, -0.33, 1.066), zz, xx)
p = D.part('sk_jar', 'Skewer jar', '#e9dcc0', '"Stoneware" (density: 2300 kg/m3)', 'mold').note('꼬치를 꽂아 둔 통.'); p.lathe([(0.075, 0), (0.09, 0.15)], 8); D.put('sk_jar', (0.30, 0.26, 0.88)); D.put('sk_jar', (0.72, 0.26, 0.88))
for x in (0.30, 0.72):
    for i in range(3):
        a = 2.1 * i + x; zz, xx = aim((0.28 * math.cos(a), 0.28 * math.sin(a), 1))
        for u in (f'sk{(i + int(x * 10)) % 3}', 'sk_stick'): D.put(u, (x + 0.03 * math.cos(a), 0.26 + 0.03 * math.sin(a), 1.0), zz, xx)
p = D.part('ns_bulb', 'Bulb', '#ffd890', GLASS, 'mold').note('처마 전구.'); p.lathe([(0.012, -0.13), (0.052, -0.07), (0.012, 0.0)], 4)
for i in range(6): D.put('ns_bulb', (-1.15 + 0.46 * i, -0.78, 2.03))
for i in range(2):
    for u in LR: D.put(u, ((-1, 1)[i] * 1.34, -0.68, 2.18))
D.save()
