"""눈 나라(초가지붕 산골 집, 운하 창고, 눈 양 조각, 눈 등불, 붉은 유빙선)를 3D Builds 파일로 쓴다. 사용법: python3 generate.py <폴더>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'japan-city'))
from c1kit import *
D = Design(sys.argv[1], '눈 나라', '왼쪽부터 두꺼운 초가지붕 집, 운하 창고, 눈으로 만든 양과 집, 눈 등불, 붉은 유빙 관광선. 모두 새로 그린 모양이다.')
rng = random.Random(8); DARK = '#4d3a2d'

# ───────── 두꺼운 초가지붕 집 (폭 8.8, 깊이 10, 높이 9). 세모 앞면이 +Z ─────────
D.group('gassho', (0, 0, 0))
X, YF, YB = 3.35, -4.1, 4.1
p = D.part('gs_base', 'Stone footing', '#8d867c', STONE, 'carve').note('돌 기단.'); p.box(-X - 0.25, X + 0.25, YF - 0.9, YB + 0.25, -0.4, 0.32, chamfer=0.04); D.put('gs_base')
p = D.part('gs_wall', 'Earth walls', '#cfc0a6', LIME, 'cast as "Plastering"').note('아래층의 흙벽.'); p.box(-X, X, YF, YB, 0.3, 2.75); D.put('gs_wall')
p = D.part('gs_gable', 'Gable boards', '#6b5140').note('세모 앞면의 널벽.')
apex, foot = 8.35, 2.6; half = lambda z: 3.72 * (apex - z) / (apex - foot)
for y0 in (YF + 0.12, YB - 0.30): p.prism([[-half(2.6), 2.6], [half(2.6), 2.6], [0, apex]], 'xz', -y0 - 0.18, 0.18)
D.put('gs_gable')
p = D.part('gs_timber', 'Dark timbers', DARK).note('짙은 나무 기둥과 가로대.')
for x in (-X, -1.12, 1.12, X): p.box(x - 0.11, x + 0.11, YF - 0.06, YF + 0.10, 0.3, 2.75)
for z, d in ((0.32, 0.10), (2.12, 0.10), (2.62, 0.18)): p.box(-X, X, YF - 0.07, YF + 0.05, z, z + d)
for z in (4.32, 5.92, 7.20): h = half(z) + 0.05; p.box(-h, h, YF - 0.12, YF + 0.02, z, z + 0.14)
D.put('gs_timber')
p = D.part('gs_side_timber', 'Side posts', DARK).note('옆벽 기둥과 가로대.')
for s in (-1, 1):
    for y in (-4.05, -2.0, 0.0, 2.0, 4.05): p.box(s * X - 0.09, s * X + 0.09, y - 0.09, y + 0.09, 0.3, 2.75)
    p.box(s * X - 0.07, s * X + 0.07, YF, YB, 1.25, 1.38)
D.put('gs_side_timber')
def shoji(name, w, h, cols, rows):
    """불 켜진 종이창: 살과 종이. 가운데 아래가 원점, 앞이 -Y."""
    q = D.part(name + '_paper', 'Lit paper window', '#ffd596', PAPER, 'cut then glue').note('불빛이 비치는 창호지.'); q.box(-w / 2, w / 2, -0.012, 0.0, 0, h)
    b = D.part(name, 'Window bars', DARK).note('창살과 창틀.'); b.box(-w / 2 - 0.05, -w / 2, -0.05, 0.0, -0.05, h + 0.05); b.box(w / 2, w / 2 + 0.05, -0.05, 0.0, -0.05, h + 0.05); b.box(-w / 2, w / 2, -0.05, 0.0, h, h + 0.05); b.box(-w / 2, w / 2, -0.05, 0.0, -0.05, 0)
    c = D.part(name + '_bar', 'Window lattice', DARK).note('가는 창살.')
    for i in range(1, cols): x = -w / 2 + w * i / cols; c.box(x - 0.016, x + 0.016, -0.03, -0.012, 0, h)
    c2 = D.part(name + '_rail', 'Window lattice rails', DARK).note('가로 창살.')
    for i in range(1, rows): z = h * i / rows; c2.box(-w / 2, w / 2, -0.028, -0.012, z - 0.014, z + 0.014)
def put_shoji(name, *a):
    for q in ('', '_paper', '_bar', '_rail'): D.put(name + q, *a)
shoji('win_door', 0.98, 1.72, 3, 4); shoji('win_mid', 1.05, 1.02, 4, 3); shoji('win_top', 0.80, 0.80, 3, 2); shoji('win_side', 1.3, 0.72, 5, 2)
for x in (-2.75, -1.68, -0.53, 0.53, 1.68, 2.75): put_shoji('win_door', (x, YF - 0.005, 0.42))
for x in (-1.75, -0.6, 0.6, 1.75): put_shoji('win_mid', (x, YF - 0.06, 3.05))
for x in (-0.58, 0.58): put_shoji('win_top', (x, YF - 0.06, 4.78))
put_shoji('win_top', (0, YF - 0.06, 6.2))
for s in (-1, 1):
    for y in (-3.0, -1.0, 1.0, 3.0): put_shoji('win_side', (s * (X + 0.012), y, 1.62), (0, 0, 1), (0, s, 0))
# 두꺼운 초가지붕: 세모 단면을 앞뒤로 길게
def leg(o, z): return [[-o, z], [o, z]]
p = D.part('gs_thatch', 'Thick thatch roof', '#7d684d', THATCH, '"thatching"').note('두께 0.6 m의 가파른 초가지붕.')
A0, A1 = 9.05, 8.28
p.prism([[-4.42, 2.16], [0, A0], [4.42, 2.16], [3.86, 2.02], [0, A1 - 0.10], [-3.86, 2.02]], 'xz', -4.95, 9.9); D.put('gs_thatch')
p = D.part('gs_rope', 'Thatch edge bands', '#a48c66', THATCH, '"thatching"').note('지붕 앞 끝에 드러난 짚단의 밝은 결.')
for k in (0.32, 0.66): 
    f = lambda t, z0, z1: lerp(z0, z1, t); o = [[-lerp(3.86, 4.42, k), lerp(2.02, 2.16, k)], [0, lerp(A1 - 0.10, A0, k)], [lerp(3.86, 4.42, k), lerp(2.02, 2.16, k)]]
    p.prism(f'stroke({pts(o)}, width: 50 mm)', 'xz', 4.95, 0.03); p.prism(f'stroke({pts(o)}, width: 50 mm)', 'xz', -4.98, 0.03)
D.put('gs_rope')
# 지붕을 덮은 눈: 자리마다 두께가 달라 폭신하다
p = D.part('gs_snow', 'Roof snow', '#eef3f8', SNOW, '"falling"').note('초가지붕을 덮은 두툼한 눈.')
nx, nz = 0.842, 0.540  # 지붕 면의 바깥 방향
def snowline(y, seed):
    r = random.Random(seed); out = []; inn = []
    ts = (0.10 + r.uniform(-0.05, 0.07), 0.13, 0.36, 0.62, 0.86)
    for s in (-1, 1):
        side = []
        for i, t in enumerate(ts):
            bx, bz = 4.42 * (1 - t), 2.16 + (A0 - 2.16) * t; th = (0.02, 0.24, 0.32, 0.30, 0.34)[i] * r.uniform(0.85, 1.25); side.append([s * (bx + nx * th), bz + nz * th])
        out.append(side)
    top = [[0, A0 + 0.42 + r.uniform(-0.04, 0.05)]]; low = lambda s, t: [s * 4.38 * (1 - t), 2.10 + (A0 - 2.16) * t]
    return out[0] + top + list(reversed(out[1])) + [low(1, 0.09), [0, A0 - 0.10], low(-1, 0.09)]
ys = [-4.86, -4.7, -3.4, -2.0, -0.6, 0.8, 2.2, 3.6, 4.7, 4.86]
shapes = [snowline(y, i) for i, y in enumerate(ys)]
def shrink(sh, k): return [[a * k, 2.2 + (b - 2.2) * k + (1 - k) * 0.2] for a, b in sh]
shapes[0] = [[lerp(a, c, 0.55), lerp(b, d, 0.55)] for (a, b), (c, d) in zip(shapes[1], [[u * 0.93, 2.2 + (v - 2.2) * 0.955] for u, v in shapes[1]])]
shapes[-1] = [[lerp(a, c, 0.55), lerp(b, d, 0.55)] for (a, b), (c, d) in zip(shapes[-2], [[u * 0.93, 2.2 + (v - 2.2) * 0.955] for u, v in shapes[-2]])]
sections(D, p, 'xz', [(-y, s) for y, s in zip(ys, shapes)]); D.put('gs_snow')
p = D.part('gs_porch', 'Porch roof', '#5d4a3b').note('앞 처마: 널지붕과 받침.'); p.prism([[YF - 0.95, 2.36], [YF + 0.05, 2.80], [YF + 0.05, 2.70], [YF - 0.95, 2.26]], 'yz', -3.75, 7.5)
for x in (-3.4, -1.12, 1.12, 3.4): p.box(x - 0.07, x + 0.07, YF - 0.80, YF - 0.66, 0.3, 2.42)
p.box(-3.5, 3.5, YF - 0.80, YF - 0.68, 2.24, 2.36); D.put('gs_porch')
p = D.part('gs_porch_snow', 'Porch snow', '#eef3f8', SNOW, '"falling"').note('앞 처마에 쌓인 눈.')
sections(D, p, 'yz', [(x, [[YF - 1.02, 2.30], [YF - 1.05, 2.42 + h * 0.3], [YF - 0.90, 2.50 + h], [YF - 0.4, 2.78 + h], [YF + 0.02, 2.95 + h], [YF + 0.02, 2.70]]) for x, h in ((-3.82, -0.02), (-3.6, 0.05), (-2.0, 0.12), (0, 0.07), (1.9, 0.13), (3.6, 0.05), (3.82, -0.02))]); D.put('gs_porch_snow')
p = D.part('gs_deck', 'Veranda', '#8a6a4c').note('앞 툇마루. 걸터앉을 수 있다.'); p.box(-3.4, 3.4, YF - 0.62, YF - 0.02, 0.32, 0.46); D.put('gs_deck')
p = D.part('icicle', 'Icicle', '#d8ecf6', ICE, '"freezing"').note('고드름.'); p.lathe([(0.008, -0.42), (0.035, 0.0)], 4)
q = D.part('icicle_s', 'Small icicle', '#d8ecf6', ICE, '"freezing"').note('짧은 고드름.'); q.lathe([(0.006, -0.24), (0.028, 0.0)], 4)
for i in range(13): D.put('icicle' if i % 3 == 0 else 'icicle_s', (-3.5 + 0.58 * i + rng.uniform(-0.12, 0.12), YF - 0.98, 2.30))
p = D.part('gs_bank', 'Snow banks', '#eaf0f6', SNOW, '"falling"').note('집 둘레에 쌓인 눈 더미.')
def mound(p, x, y, rx, ry, h, sides=12):
    for a, b in (((1.0, -0.15), (0.86, 0.45)), ((0.86, 0.45), (0.45, 0.88)), ((0.45, 0.88), (0.05, 1.0))):
        na, nb = p.id('low'), p.id('high')
        for nm, (k, z) in ((na, a), (nb, b)): p.lines.append(f'  sketch {nm} on xy({n(z * h)}) {{ outline = polygon({pts(ngon(rx * k, sides, x, x, y, ry * k))}) }}')
        p.lines.append(f'  {p.id("drift")} = loft([{na}, {nb}])')
for x, y, rx, ry, h in ((-4.35, -1.2, 1.15, 2.6, 1.05), (4.3, -0.4, 1.10, 3.0, 1.2), (-4.2, 2.6, 1.0, 1.9, 0.8), (-2.7, -5.2, 0.9, 0.42, 0.38), (2.8, -5.25, 1.0, 0.45, 0.42)): mound(p, x, y, rx, ry, h)
D.put('gs_bank')
p = D.part('gs_lamp', 'Porch lantern', '#ffcf86', PAPER, 'glue').note('처마에 매단 종이등.'); p.lathe([(0.09, 1.66), (0.14, 1.74), (0.14, 1.92), (0.09, 2.0)], 7)
q = D.part('gs_lamp_cap', 'Lantern caps', '#2c231d').note('등의 테.'); q.lathe([(0.095, 1.99), (0.095, 2.04)], 7); q.lathe([(0.095, 1.62), (0.095, 1.67)], 7); q.box(-0.008, 0.008, -0.008, 0.008, 2.03, 2.26)
for x in (-1.12, 1.12):
    for u in ('gs_lamp', 'gs_lamp_cap'): D.put(u, (x + (0.24 if x < 0 else -0.24), YF - 0.74, 0))

# ───────── 운하 창고 (폭 9, 깊이 7, 높이 6) ─────────
D.group('ware', (14, 0, 0))
X, YF, YB = 4.4, -3.4, 3.4; EV, RG = 3.55, 5.55
arch = lambda cx, w, z0, z1, k=6: [[cx - w / 2, z0], [cx + w / 2, z0]] + arc(cx, z1, w / 2, 0, 180, k)
arch_txt = lambda *a: f'polygon({pts(arch(*a))})'
p = D.part('wh_wall', 'Brick walls', '#a4553d', BRICK, 'mold then "stacking"').note('붉은 벽돌 벽. 앞에 큰 아치문 둘과 창이 있다.')
front_ = [[-X, -0.5], [X, -0.5], [X, EV], [0, RG], [-X, EV]]
p.prism(front_, 'xz', 3.10, 0.30, holes=' + '.join([arch_txt(-2.2, 1.7, 0.1, 1.55), arch_txt(2.2, 1.7, 0.1, 1.55), arch_txt(0, 0.95, 0.95, 1.95), f'polygon({pts(ngon(0.42, 10, 0, 0, 3.85))})']))
p.prism(front_, 'xz', -3.4, 0.3)
for s in (-1, 1): p.box(min(s * X, s * (X - 0.3)), max(s * X, s * (X - 0.3)), YF + 0.1, YB - 0.1, -0.5, EV)
D.put('wh_wall')
def gable_ok(u, v): return v + 0.12 < EV + (RG - EV) * (1 - abs(u) / X) - 0.1
bricks(D, 'wh_brick', '#8f4331', lambda u, v: [u, YF - 0.004, v], (-3.9, 3.9, 0.1, 3.5), [(-3.4, -1.0, 0, 2.75), (1.0, 3.4, 0, 2.75), (-0.95, 0.95, 0.7, 2.8), (-0.7, 0.7, 3.2, 4.5)], 60, 5); D.put('wh_brick')
bricks(D, 'wh_brick2', '#8f4331', lambda u, v: [u, YF - 0.004, v], (-1.9, 1.9, 3.6, 4.6), [(-0.75, 0.75, 3.2, 4.5)], 14, 9); D.put('wh_brick2')
p = D.part('wh_stone', 'Pale stone trim', '#cbbfae', STONE, 'carve').note('밝은 돌 장식: 모서리 돌, 아치 테, 띠, 창턱.')
for cx, w, z0, z1 in ((-2.2, 1.7, 0.1, 1.55), (2.2, 1.7, 0.1, 1.55), (0, 0.95, 0.95, 1.95)):
    o = arc(cx, z1, w / 2 + 0.24, 0, 180, 6); i_ = arc(cx, z1, w / 2, 0, 180, 6); p.prism(o + list(reversed(i_)), 'xz', 3.36, 0.10)
p.prism(ngon(0.60, 10, 0, 0, 3.85), 'xz', 3.36, 0.10, holes=f'polygon({pts(ngon(0.42, 10, 0, 0, 3.85))})')
p.box(-0.65, 0.65, -3.48, -3.38, 0.82, 0.95)
for s in (-1, 1):
    for i in range(6): w = 0.46 if i % 2 else 0.30; p.box(min(s * (X + 0.04), s * (X - w)), max(s * (X + 0.04), s * (X - w)), YF - 0.045, YF + 0.05, 0.05 + 0.58 * i, 0.05 + 0.58 * i + 0.40)
D.put('wh_stone')
p = D.part('wh_plinth', 'Stone foot', '#8f887d', STONE, 'carve').note('아래를 두른 돌. 땅 밑까지 내려간다.'); p.box(-X - 0.07, X + 0.07, YF - 0.07, YB + 0.07, -0.5, 0.05); D.put('wh_plinth')
p = D.part('wh_glow', 'Lit windows', '#ffc778', GLASS, 'cut').note('안에서 비치는 불빛.')
p.prism(arch(-2.2, 1.7, 0.1, 1.55), 'xz', 3.16, 0.03); p.prism(arch(2.2, 1.7, 0.1, 1.55), 'xz', 3.16, 0.03); p.prism(arch(0, 0.95, 0.95, 1.95), 'xz', 3.16, 0.03); p.prism(ngon(0.42, 10, 0, 0, 3.85), 'xz', 3.16, 0.03)
for s in (-1, 1):
    for y in (-1.9, 0, 1.9): p.box(min(s * (X + 0.01), s * (X + 0.03)), max(s * (X + 0.01), s * (X + 0.03)), y - 0.36, y + 0.36, 1.2, 2.5)
D.put('wh_glow')
p = D.part('wh_door', 'Green doors', '#38564c').note('초록 문: 아래는 널, 위는 유리 살.')
for cx in (-2.2, 2.2):
    p.box(cx - 0.85, cx + 0.85, -3.24, -3.19, 0.1, 0.85); p.box(cx - 0.04, cx + 0.04, -3.25, -3.19, 0.85, 2.40)
    for d in (-0.43, 0.43): p.box(cx + d - 0.025, cx + d + 0.025, -3.23, -3.19, 0.85, 2.28)
    for z in (0.85, 1.50): p.box(cx - 0.85, cx + 0.85, -3.24, -3.19, z, z + 0.07)
p.box(-0.02, 0.02, -3.22, -3.19, 0.95, 2.42); p.box(-0.475, 0.475, -3.22, -3.19, 1.9, 1.95); p.box(-0.42, 0.42, -3.22, -3.19, 3.83, 3.87); p.box(-0.02, 0.02, -3.22, -3.19, 3.43, 4.27); D.put('wh_door')
p = D.part('wh_side', 'Side window frames', '#cbbfae', STONE, 'carve').note('옆 창의 돌 테와 살.')
for s in (-1, 1):
    for y in (-1.9, 0, 1.9):
        a, b = sorted((s * (X - 0.02), s * (X + 0.07))); p.box(a, b, y - 0.48, y - 0.36, 1.1, 2.6); p.box(a, b, y + 0.36, y + 0.48, 1.1, 2.6); p.box(a, b, y - 0.55, y + 0.55, 2.5, 2.66); p.box(a, b, y - 0.55, y + 0.55, 1.06, 1.2); a, b = sorted((s * X, s * (X + 0.045))); p.box(a, b, y - 0.02, y + 0.02, 1.2, 2.5); p.box(a, b, y - 0.36, y + 0.36, 1.83, 1.87)
D.put('wh_side')
p = D.part('wh_roof', 'Dark roof', '#4b5158', TILE, 'mold').note('검은 함석 지붕. 처마가 조금 나온다.'); p.prism([[-X - 0.35, EV - 0.02], [0, RG + 0.14], [X + 0.35, EV - 0.02], [X + 0.35, EV - 0.14], [0, RG], [-X - 0.35, EV - 0.14]], 'xz', -3.7, 7.4); D.put('wh_roof')
p = D.part('wh_snow', 'Roof snow', '#eef3f8', SNOW, '"falling"').note('지붕에 두툼하게 쌓인 눈.')
def slope_snow(y, seed, k=1.0):
    r = random.Random(seed); sl = (RG + 0.14 - EV + 0.02) / (X + 0.35); f = lambda x: RG + 0.14 - sl * abs(x); xs = (4.72, 4.62, 3.2, 1.6); th = (0.05, 0.26, 0.34, 0.36)
    L_ = [[-x, f(x) + t * r.uniform(0.85, 1.2) * k] for x, t in zip(xs, th)]; R_ = [[x, f(x) + t * r.uniform(0.85, 1.2) * k] for x, t in zip(xs, th)]
    return L_ + [[0, f(0) + 0.34 * k]] + list(reversed(R_)) + [[4.70, f(4.70) - 0.03], [0, f(0) - 0.03], [-4.70, f(4.70) - 0.03]]
ys = [-3.72, -3.6, -2.2, -0.7, 0.8, 2.3, 3.6, 3.72]; sections(D, p, 'xz', [(-y, slope_snow(y, 40 + i, 0.45 if i in (0, 7) else 1.0)) for i, y in enumerate(ys)]); D.put('wh_snow')
p = D.part('wh_lamp', 'Gas lamp', '#ffd38a', GLASS, 'mold').note('벽에 단 가스등 불빛.'); p.lathe([(0.075, 0), (0.12, 0.26)], 6); q = D.part('wh_lamp_iron', 'Lamp iron', '#2c3134', '"Cast iron" (density: 7200 kg/m3)', 'cast').note('가스등의 쇠 지붕과 팔.'); q.lathe([(0.15, 0.25), (0.04, 0.38), (0.015, 0.44)], 6); q.lathe([(0.03, -0.08), (0.08, 0.01)], 6); q.box(-0.015, 0.015, 0.0, 0.32, -0.07, -0.03)
for x in (-0.92, 0.92):
    for u in ('wh_lamp', 'wh_lamp_iron'): D.put(u, (x, YF - 0.30, 2.02))
for i in range(9): D.put('icicle_s' if i % 2 else 'icicle', (-4.5, -3.2 + 0.8 * i, EV - 0.10)); D.put('icicle_s' if i % 3 else 'icicle', (4.5, -3.3 + 0.82 * i, EV - 0.10))
p = D.part('wh_bank', 'Snow banks', '#eaf0f6', SNOW, '"falling"').note('벽 밑에 쌓인 눈.')
for x, y, rx, ry, h in ((-4.4, 0.6, 0.55, 2.4, 0.55), (4.45, -0.6, 0.5, 2.3, 0.5), (0, -3.5, 0.95, 0.38, 0.34)): mound(p, x, y, rx, ry, h, 9)
D.put('wh_bank')

# ───────── 눈으로 만든 양과 집 (높이 5) ─────────
D.group('sheep', (28, 0, 0))
p = D.part('sn_stage', 'Snow stage', '#e6edf5', SNOW, '"packing"').note('눈을 다져 만든 두 단 무대.'); p.box(-4.0, 4.0, -2.5, 2.2, -0.4, 0.70, chamfer=0.10); p.box(-3.6, 3.6, -2.0, 2.0, 0.6, 1.35, chamfer=0.10); D.put('sn_stage')
import re
K = 1.18
def bigger(text): return re.sub(r'(-?\d+(?:\.\d+)?) mm', lambda m: f'{float(m[1]) * K:.1f} mm', text)
p = D.part('sn_body', 'Snow sheep body', '#f1f5fa', SNOW, 'carve').note('엎드린 커다란 양: 몽글몽글한 털 뭉치.')
wool = [(0, 0, 0, 1.45, 1.15, 1.05)]
balls = ['ball([0, 0, 1550 mm], d: [2700 mm, 2100 mm, 1900 mm])']
for i, d in enumerate(domes(30, -0.35, 0.3)): 
    s = rng.uniform(720, 940); balls.append(f'ball([{1210 * d[0]:.0f} mm, {930 * d[1]:.0f} mm, {1550 + 860 * d[2]:.0f} mm], d: {s:.0f} mm, blend: 70 mm)')
p.raw(bigger('  wool = sculpt([\n    ' + ',\n    '.join(balls) + '\n  ], blend: 90 mm, detail: 75 mm)')); D.put('sn_body', (-1.45, 0.30, 0.63))
p = D.part('sn_head', 'Snow sheep head', '#f6f9fc', SNOW, 'carve').note('양의 얼굴: 둥근 볼, 늘어진 귀, 이마의 털.')
p.raw(bigger('''  head = sculpt([
    ball([0, 0, 0], d: [1080 mm, 1000 mm, 1240 mm]),
    ball([0, -330 mm, -240 mm], d: [820 mm, 720 mm, 660 mm], blend: 200 mm),
    limb([[430 mm, 60 mm, 210 mm], [800 mm, 40 mm, 120 mm], [1010 mm, 0, -190 mm]], d: [[260 mm, 200 mm, 240 mm], [360 mm, 190 mm, 330 mm], [230 mm, 130 mm, 230 mm]], pair: true, blend: 80 mm),
    ball([0, -60 mm, 640 mm], d: 620 mm, blend: 50 mm), ball([330 mm, 0, 560 mm], d: 500 mm, pair: true, blend: 50 mm), ball([170 mm, 260 mm, 620 mm], d: 560 mm, pair: true, blend: 50 mm)
  ], blend: 90 mm, detail: 45 mm)''')); D.put('sn_head', (-1.92, -1.23, 3.31), *pose(-8, 0, -4))
p = D.part('sn_face', 'Carved face', '#7f95ad', SNOW, 'carve').note('파낸 눈웃음과 코, 입. 푸른 그늘이 진다.')
def drawn(line, w):
    """얼굴 겉면을 따라가는 굵은 선. (x, z)를 주면 얼굴 앞면의 y를 찾아 준다."""
    out = []
    for x, z in line:
        y1 = -0.50 * math.sqrt(max(0, 1 - (x / 0.54) ** 2 - (z / 0.62) ** 2)); q = 1 - (x / 0.41) ** 2 - ((z + 0.24) / 0.33) ** 2; y2 = -0.33 - 0.36 * math.sqrt(q) if q > 0 else 0; out.append([x * K, (min(y1, y2) - 0.025) * K, z * K])
    p.sweep(out, [[-w, -0.03], [w, -0.03], [w, 0.03], [-w, 0.03]], up=(0, -1, 0))
for s in (-1, 1): drawn([[s * (0.27 + 0.105 * math.cos(math.radians(t))), 0.06 + 0.10 * math.sin(math.radians(t))] for t in (0, 30, 60, 90, 120, 150, 180)], 0.026)
for s in (-1, 1): drawn([[s * (0.075 - 0.075 * math.cos(math.radians(t))), -0.255 - 0.07 * math.sin(math.radians(t))] for t in (0, 45, 90, 135, 180)], 0.016)
p.raw(bigger('  nose = sculpt([ball([0, -712 mm, -175 mm], d: [170 mm, 90 mm, 110 mm])], detail: 26 mm)')); D.put('sn_face', (-1.92, -1.23, 3.31), *pose(-8, 0, -4))
p = D.part('sn_leg', 'Folded legs', '#eef3f8', SNOW, 'carve').note('앞으로 모은 두 다리.')
p.raw(bigger('  legs = sculpt([limb([[-380 mm, 0, 170 mm], [-420 mm, -720 mm, 160 mm]], d: 360 mm), limb([[380 mm, 0, 170 mm], [340 mm, -720 mm, 160 mm]], d: 360 mm)], blend: 20 mm, detail: 60 mm)')); D.put('sn_leg', (-1.63, -0.80, 1.35))
p = D.part('sn_house', 'Snow house', '#eef3f9', SNOW, 'carve').note('눈으로 쌓은 작은 집. 창과 문이 뚫려 있다.')
p.prism([[0.0, 0], [2.0, 0], [2.0, 1.55], [1.0, 2.55], [0.0, 1.55]], 'xz', -0.9, 1.8, holes=f'polygon({pts(arch(1.0, 0.62, 0.0, 0.62, 5))}) + rect(380 mm, 380 mm, center: [420 mm, 1080 mm]) + rect(380 mm, 380 mm, center: [1580 mm, 1080 mm]) + polygon({pts(ngon(0.17, 8, 0, 1.0, 1.78))})'); D.put('sn_house', (1.30, 0.15, 1.35))
p = D.part('sn_roof', 'Snow roof', '#ffffff', SNOW, 'carve').note('두툼한 눈 지붕과 굴뚝.')
p.prism([[-0.28, 1.36], [1.0, 2.62], [2.28, 1.36], [2.36, 1.60], [1.0, 2.96], [-0.36, 1.60]], 'xz', -1.10, 2.2); p.box(1.42, 1.80, 0.15, 0.55, 2.2, 3.15, chamfer=0.05); D.put('sn_roof', (1.30, 0.15, 1.35))
p = D.part('sn_glow', 'Candle light inside', '#ffc06a', GLASS, 'mold').note('집 안의 불빛.'); p.box(0.1, 1.9, -0.55, -0.50, 0, 1.95); D.put('sn_glow', (1.30, 0.15, 1.35))
p = D.part('sn_star', 'Snow stars', '#dfe9f4', SNOW, 'carve').note('무대 앞의 별과 눈송이 조각.')
star = [[(0.24 if i % 2 == 0 else 0.10) * math.cos(math.radians(90 + 36 * i)), (0.24 if i % 2 == 0 else 0.10) * math.sin(math.radians(90 + 36 * i))] for i in range(10)]
for x in (-3.0, -1.0, 1.0, 3.0): p.prism([[a + x, b + 0.34] for a, b in star], 'xz', 2.48, 0.07)
D.put('sn_star')
p = D.part('sn_balls', 'Snow lamb', '#f6f9fc', SNOW, 'carve').note('집 앞의 아기 양: 몸, 머리, 귀.')
p.raw('''  lamb = sculpt([ball([0, 0, 380 mm], d: [820 mm, 620 mm, 640 mm]), ball([-260 mm, -60 mm, 560 mm], d: 360 mm, blend: 40 mm), ball([240 mm, -40 mm, 600 mm], d: 380 mm, blend: 40 mm), ball([0, 160 mm, 640 mm], d: 400 mm, blend: 40 mm),
    ball([-120 mm, -330 mm, 640 mm], d: [400 mm, 380 mm, 440 mm], blend: 60 mm), ball([-120 mm, -330 mm, 850 mm], d: [300 mm, 260 mm, 200 mm], blend: 40 mm), ball([-340 mm, -300 mm, 690 mm], d: [220 mm, 110 mm, 120 mm], blend: 40 mm), ball([100 mm, -300 mm, 690 mm], d: [220 mm, 110 mm, 120 mm], blend: 40 mm)], blend: 40 mm, detail: 40 mm)'''); D.put('sn_balls', (1.05, -1.32, 1.35), *pose(-10))
p = D.part('sn_lamb_face', 'Lamb face', '#7f95ad', SNOW, 'carve').note('아기 양의 눈과 코.'); p.prism(ngon(0.032, 6, 0, -0.20, 0.66), 'xz', 0.495, 0.03); p.prism(ngon(0.032, 6, 0, -0.04, 0.66), 'xz', 0.495, 0.03); p.prism([[-0.16, 0.60], [-0.08, 0.60], [-0.12, 0.55]], 'xz', 0.515, 0.03); D.put('sn_lamb_face', (1.05, -1.32, 1.35), *pose(-10))

# ───────── 눈 등불 (0.4 m) ─────────
D.group('candle', (38, 0, 0))
p = D.part('sc_snow', 'Snow ball lamp', '#eef4fa', SNOW, '"packing"').note('눈 덩이 등불: 앞을 파내고 촛불을 넣었다.')
p.lathe([(0.21, -0.03), (0.235, 0.10), (0.19, 0.27), (0.10, 0.37), (0.02, 0.40)], 8, start=math.pi / 8)
p.raw(f'  sketch mouth on xz(300 mm) {{ outline = polygon({pts(arch(0, 0.20, 0.03, 0.15, 4))}) }}\n  niche = cut(mouth, depth: 250 mm)'); D.put('sc_snow')
p = D.part('sc_wax', 'Candle', '#fff1d0', '"Wax" (density: 900 kg/m3)', 'mold').note('초.'); p.lathe([(0.032, 0.03), (0.032, 0.09)], 5); D.put('sc_wax', (0, -0.125, 0))
p = D.part('sc_flame', 'Flame', '#ffb84a', GLASS, 'mold').note('촛불.'); p.lathe([(0.004, 0.092), (0.020, 0.118), (0.003, 0.160)], 5); D.put('sc_flame', (0, -0.125, 0))

# ───────── 붉은 유빙 관광선 (길이 16, 폭 4.4) ─────────
D.group('ship', (46, 0, 0))
p = D.part('ib_hull', 'Red hull', '#c5362b', STEEL, 'bend then weld').note('얼음을 밀고 가는 두꺼운 뱃머리의 붉은 선체. y=0이 물 높이.')
ST = [(-8.0, 0.10, 0.06, 0.45, 2.10), (-7.3, 0.85, 0.30, -0.10, 1.95), (-6.2, 1.55, 0.85, -0.60, 1.72), (-4.6, 2.02, 1.45, -0.80, 1.52), (-2.0, 2.2, 1.75, -0.85, 1.36), (3.0, 2.2, 1.75, -0.85, 1.32), (6.4, 2.08, 1.60, -0.80, 1.40), (7.9, 1.75, 1.25, -0.30, 1.52)]
sections(D, p, 'xz', [(-y, [[-w, t], [-w * 0.97, 0.38], [-b, z], [b, z], [w * 0.97, 0.38], [w, t], [w - 0.10, t], [w - 0.12, t - 0.55], [-w + 0.12, t - 0.55], [-w + 0.10, t]] if w > 0.3 else [[-w, t], [-w * 0.97, 0.8], [-b, z], [b, z], [w * 0.97, 0.8], [w, t], [w * 0.5, t], [w * 0.4, t - 0.3], [-w * 0.4, t - 0.3], [-w * 0.5, t]]) for y, w, b, z, t in ST]); D.put('ib_hull')
p = D.part('ib_stripe', 'White stripe', '#f4efe6', STEEL, 'coat').note('뱃전을 두른 흰 띠.')
for s in (-1, 1): p.sweep([[s * w, y, t - 0.02] for y, w, b, z, t in ST], [[-0.045, -0.13], [0.045, -0.13], [0.045, 0.06], [-0.045, 0.06]])
D.put('ib_stripe')
p = D.part('ib_deck', 'Deck', '#8f7a62').note('갑판.'); sections(D, p, 'xz', [(-y, [[-w + 0.13, t - 0.42], [-w + 0.13, t - 0.50], [w - 0.13, t - 0.50], [w - 0.13, t - 0.42]]) for y, w, b, z, t in ST[1:]]); D.put('ib_deck')
p = D.part('ib_cabin', 'White cabin', '#f3f0ea', STEEL, 'bend then weld').note('흰 객실 두 층. 앞이 비스듬하다.')
p.prism([[-3.6, 0.8], [-3.2, 2.95], [5.6, 2.95], [5.6, 0.8]], 'yz', -1.65, 3.3); p.prism([[-2.3, 2.9], [-1.75, 4.55], [1.6, 4.55], [1.6, 2.9]], 'yz', -1.25, 2.5); D.put('ib_cabin')
p = D.part('ib_trim', 'Cabin roof edge', '#c5362b', STEEL, 'bend then weld').note('객실 지붕 테: 붉은 띠.'); p.box(-1.78, 1.78, -3.5, 5.75, 2.93, 3.05, chamfer=0.03); p.box(-1.38, 1.38, -2.05, 1.75, 4.53, 4.65, chamfer=0.03); D.put('ib_trim')
p = D.part('ib_window', 'Lit windows', '#ffd18a', GLASS, 'cut').note('객실 창. 밤에 켜진다.')
for s in (-1, 1):
    a, b = sorted((s * 1.655, s * 1.67))
    for i in range(6): y = -2.55 + 1.33 * i; p.box(a, b, y - 0.46, y + 0.46, 1.75, 2.55)
    a, b = sorted((s * 1.255, s * 1.27))
    for i in range(3): y = -1.15 + 1.0 * i; p.box(a, b, y - 0.40, y + 0.40, 3.45, 4.2)
def slant(y0, z0, y1, z1, x0, x1, off=0.012):
    t = norm([0, y1 - y0, z1 - z0]); nrm = [0, -t[2], t[1]]; o = mul(nrm, off); plate(p, [add([x0, y0, z0], o), add([x1, y0, z0], o), add([x1, y1, z1], o), add([x0, y1, z1], o)], 0.004)
yz = lambda z: -3.6 + 0.4 * (z - 0.8) / 2.15
yz2 = lambda z: -2.3 + 0.55 * (z - 2.9) / 1.65
for i in range(3): x = -0.98 + 0.98 * i; slant(yz(1.7), 1.7, yz(2.55), 2.55, x - 0.42, x + 0.42); x = -0.76 + 0.76 * i; slant(yz2(3.45), 3.45, yz2(4.2), 4.2, x - 0.33, x + 0.33)
D.put('ib_window')
p = D.part('ib_port', 'Portholes', '#ffd18a', GLASS, 'cut').note('선체의 둥근 창.')
for s in (-1, 1):
    for i in range(6): y = -3.4 + 1.6 * i; p.prism(ngon(0.17, 8, 0, y, 0.78), 'yz', s * 2.19 - 0.02 if s < 0 else 2.17, 0.04)
D.put('ib_port')
p = D.part('ib_funnel', 'Funnel', '#e98a3c', STEEL, 'bend then weld').note('굴뚝: 주황에 남색 띠.'); p.lathe([(0.52, 3.0), (0.46, 4.9)], 10, at=(0, 3.4, 0), squash=1.25); D.put('ib_funnel')
p = D.part('ib_funnel_band', 'Funnel band', '#27405f', STEEL, 'coat').note('굴뚝의 남색 띠와 꼭대기.'); p.lathe([(0.51, 4.05), (0.495, 4.40)], 10, at=(0, 3.4, 0), squash=1.25); p.lathe([(0.50, 4.86), (0.50, 5.0)], 10, at=(0, 3.4, 0), squash=1.25); D.put('ib_funnel_band')
p = D.part('ib_mast', 'Mast', '#f3f0ea', STEEL, 'weld').note('돛대와 가로대, 레이더.'); p.lathe([(0.07, 4.6), (0.035, 6.7)], 6, at=(0, -0.2, 0)); p.box(-0.75, 0.75, -0.23, -0.17, 5.75, 5.80); p.box(-0.45, 0.45, -0.32, -0.22, 5.05, 5.17); p.beam([0, -0.2, 6.4], [0, 1.6, 4.62], ngon(0.018, 3), up=(1, 0, 0)); D.put('ib_mast')
p = D.part('ib_lamp', 'Mast lights', '#fff0c8', GLASS, 'mold').note('돛대와 뱃머리의 등.')
for x, y, z in ((0, -0.2, 6.75), (-0.7, -0.2, 5.70), (0.7, -0.2, 5.70), (-0.6, -2.15, 4.72), (0.6, -2.15, 4.72)): p.lathe([(0.03, z - 0.06), (0.085, z), (0.03, z + 0.06)], 6, at=(x, y, 0))
D.put('ib_lamp')
p = D.part('ib_rail', 'Deck rail', '#f3f0ea', STEEL, 'bend then weld').note('갑판 난간.')
for s in (-1, 1):
    p.sweep([[s * (w - 0.08), y, t + 0.52] for y, w, b, z, t in ST], ngon(0.026, 4, 0.78)); p.sweep([[s * (w - 0.08), y, t + 0.27] for y, w, b, z, t in ST], ngon(0.014, 3))
    p.sweep([[s * 1.72, -3.3, 3.62], [s * 1.72, 5.6, 3.62]], ngon(0.022, 4, 0.78))
    for y in (-3.3, -1.8, -0.3, 1.2, 2.7, 4.2, 5.6): p.box(s * 1.72 - 0.015, s * 1.72 + 0.015, y - 0.015, y + 0.015, 3.0, 3.62)
def side_at(y):
    for a, b in zip(ST, ST[1:]):
        if a[0] <= y <= b[0]: t = (y - a[0]) / (b[0] - a[0]); return lerp(a[1], b[1], t), lerp(a[4], b[4], t)
for i in range(13):
    y = -7.2 + 1.24 * i; w, t = side_at(min(y, 7.85))
    for s in (-1, 1): p.box(s * (w - 0.08) - 0.014, s * (w - 0.08) + 0.014, y - 0.014, y + 0.014, t, t + 0.52)
D.put('ib_rail')
p = D.part('ib_ring', 'Life ring', '#f0803a', '"Foam" (density: 60 kg/m3)', 'mold').note('구명 튜브.'); p.prism(ngon(0.26, 10), 'yz', -0.04, 0.08, holes=f'polygon({pts(ngon(0.15, 10))})')
for s in (-1, 1):
    for y in (0.75, 4.7): D.put('ib_ring', (s * 1.71, y - 1.55 if y < 1 else y, 1.32))
p = D.part('ib_guard', 'Ice plough', '#8f2a22', STEEL, 'bend then weld').note('얼음을 밀어내는 굵은 뱃머리 쇠.'); p.sweep([[0, -8.02, 2.05], [0, -7.95, 0.9], [0, -7.35, -0.10], [0, -6.3, -0.62]], [[-0.10, -0.07], [0.10, -0.07], [0.10, 0.07], [-0.10, 0.07]], up=(1, 0, 0)); D.put('ib_guard')
p = D.part('ib_snow', 'Snow on roofs', '#eef3f8', SNOW, '"falling"').note('지붕에 얇게 앉은 눈.'); p.box(-1.6, 1.6, 1.9, 2.75, 3.04, 3.12, chamfer=0.05); p.box(-1.6, 1.6, 4.1, 5.6, 3.04, 3.14, chamfer=0.05); p.box(-1.25, 1.25, 0.2, 1.6, 4.64, 4.72, chamfer=0.05); D.put('ib_snow')
D.save()
