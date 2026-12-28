"""싱가포르와 페낭: 빛나는 나무 탑, 물결 정원을 인 세 동의 호텔, 꽃과 새 장식차, 벽화 벽과 자전거, 문중 사당."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'venice'))
from nationkit import *
D = Place(sys.argv[1], '싱가포르와 페낭의 새해', '나무 탑, 물결 호텔, 장식차, 벽화 벽, 문중 사당')
rng = random.Random(11)
def gild(name, title, note=None): return D.new(name, title, '#d3a648', BRASS, '"gilding"', note)
tri_ = lambda r: [[-r, -r * 0.6], [r, -r * 0.6], [0, r]]

# ═════════ 빛나는 나무 탑, 높이 18 ═════════
D.group('supertree')
b = D.new('st_trunk', 'Planted trunk', '#4a6b47', FLOWER, '"growing"', '식물이 자라는 줄기: 아래가 넓고 가운데가 잘록하다.'); prof = [(1.75, -0.4), (1.60, 0.3), (1.05, 3.0), (0.86, 6.5), (0.92, 9.5), (1.25, 11.6)]; b.lathe(prof, 12); D.put('st_trunk')
b = D.new('st_ring', 'Trunk ring', '#5b3f66', STEEL, 'bend', '줄기를 묶는 보랏빛 쇠 테와 바닥 화단.'); [b.lathe([(r + 0.10, z), (r + 0.10, z + 0.16)], 12) for r, z in ((1.03, 3.0), (0.87, 6.4), (0.93, 9.4))]; b.lathe([(2.5, -0.3), (2.5, 0.32), (2.3, 0.42)], 12); D.put('st_ring')
b = D.new('st_plant', 'Fern tuft', '#6f9a4f', FLOWER, '"growing"', '줄기에 붙어 자라는 풀 뭉치.'); b.lathe([(0.26, 0), (0.42, 0.10), (0.08, 0.36)], 5)
c = D.new('st_bloom', 'Orchid tuft', '#d65c9a', FLOWER, '"growing"'); c.lathe([(0.14, 0), (0.25, 0.10), (0.05, 0.28)], 5)
def rad(z):
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if z0 <= z <= z1: return lerp(r0, r1, (z - z0) / (z1 - z0))
for i in range(46):
    z = 0.8 + 10.0 * (i + 0.5) / 46; a = i * 2.4; r = rad(z) * 0.97; d = norm((math.cos(a), math.sin(a), 0.35)); D.put('st_bloom' if i % 4 == 0 else 'st_plant', (r * math.cos(a), r * math.sin(a), z), d, (-math.sin(a), math.cos(a), 0))
for i in range(12): a = math.pi * i / 6 + 0.2; D.put('st_plant' if i % 3 else 'st_bloom', (2.05 * math.cos(a), 2.05 * math.sin(a), 0.36))
b = D.new('st_branch', 'Glowing branch', '#b06be0', STEEL, 'bend', '줄기에서 나팔처럼 벌어지는 빛나는 가지. 끝이 둘로 갈라진다.')
c = [(0.95, 8.6), (1.25, 11.2), (2.1, 13.6), (3.7, 15.5), (5.4, 16.6)]
b.sweep([[r, 0, z] for r, z in c], tri_(0.085), up=(0, 1, 0))
for s in (-1, 1): b.sweep([[3.6, 0, 15.42], [4.9, s * 0.62, 16.45], [6.9, s * 1.02, 17.35]], tri_(0.06), up=(0, 1, 0)); 
for i in range(16): D.turn('st_branch', (0, 0, 0), 22.5 * i)
b = D.new('st_hoop', 'Canopy hoops', '#e58ad0', STEEL, 'bend', '가지를 잇는 둥근 테 셋.')
for r, z, w in ((2.15, 13.62, 0.07), (4.05, 15.80, 0.07), (6.55, 17.15, 0.08)): b.prism(ngon(r + w, 32), 'xy', z - 0.05, 0.10, holes=poly(ngon(r - w, 16 if r < 3 else 32))) if r > 3 else b.prism(ngon(r + w, 16), 'xy', z - 0.05, 0.10, holes=poly(ngon(r - w, 16)))
D.put('st_hoop'); tiny(D, 'st_bulb', 0.13)
for i in range(16):
    for s in (-1, 1): a = math.radians(22.5 * i) + s * 0.147; D.put('st_bulb', (6.95 * math.cos(a), 6.95 * math.sin(a), 17.42))
b = D.new('st_disc', 'Canopy lights', '#ffe2a8', GLASS, 'mold', '나팔 안쪽의 따뜻한 빛.'); b.lathe([(1.0, 11.5), (0.6, 12.6), (0.1, 13.1)], 8); D.put('st_disc')

# ═════════ 물결 정원 호텔: 높이 45 ═════════
D.group('triple-hotel', (30, 0, 0))
wave = lambda x: 41.2 + 1.7 * math.sin((x + 3) * math.pi / 13.5)
TOW = ((-14.5, 0), (0, 0), (14.5, 0))
b = D.new('hp_tower', 'Hotel towers', '#d8d4cb', STONE, 'cast', '세 동의 건물: 아래로 갈수록 앞뒤로 벌어지는 다리 모양.')
f = D.new('hp_slab', 'Floor lines', '#f3efe6', STONE, 'cast', '층마다 튀어나온 흰 띠.')
g = D.new('hp_glass', 'Lit rooms', '#ffd59a', GLASS, 'cast', '불 켜진 방. 칸마다 밝기가 다르다.'); g2 = D.new('hp_glass_d', 'Dark rooms', '#5b7488', GLASS, 'cast', '불 꺼진 방.')
W, FL = 4.4, 13
_leg = lambda z: 3.1 + 3.0 * max(0, 1 - z / 22) ** 1.8
ZS = [-1, 4, 9, 15, 22, 60]
def front_y(z):
    for a, c_ in zip(ZS, ZS[1:]):
        if a <= z <= c_: return lerp(_leg(max(a, 0)), _leg(c_), (z - a) / (c_ - a))
    return 3.1
for cx, _ in TOW:
    H = wave(cx) - 0.4; zs = [0, 4, 9, 15, 22, H]
    names = []
    for z in zs: s_ = b.id('ring'); names.append(s_); b.raw(f'  sketch {s_} on xy({n(z if z else -1)}) {{ outline = rect({n(2 * W)}, {n(2 * front_y(z))}, center: {pt([cx, 0])}) }}')
    for p, q in zip(names, names[1:]): b.raw(f'  {b.id("band")} = loft([{p}, {q}])')
    for k in range(FL):
        z0 = 3.0 + (H - 4.0) * k / FL; z1 = 3.0 + (H - 4.0) * (k + 1) / FL; y0, y1 = front_y(z0), front_y(z1)
        f.box(cx - W - 0.12, cx + W + 0.12, -max(y0, y1) - 0.22, max(y0, y1) + 0.22, z0 - 0.16, z0 + 0.16)
        for sy in (-1, 1):
            for j in range(5):
                x0 = cx - W + 0.25 + 1.70 * j; tgt = g if rng.random() < 0.62 else g2; ya, yb = sy * (front_y(z0 + 0.3) + 0.03), sy * (front_y(z1 - 0.2) + 0.03)
                tgt.prism([[ya, z0 + 0.35], [yb, z1 - 0.30], [yb - sy * 0.3, z1 - 0.30], [ya - sy * 0.3, z0 + 0.35]][::-1 if sy < 0 else 1], 'yz', x0, 1.50)
for k in ('hp_tower', 'hp_slab', 'hp_glass', 'hp_glass_d'): D.put(k)
b = D.new('hp_wave', 'Wave garden deck', '#efe9dc', STONE, 'cast', '세 동을 잇는 물결 모양 옥상 정원.')
xs = [-23 + 46 * k / 26 for k in range(27)]; b.prism([[x, wave(x) + 0.9] for x in xs] + [[x, wave(x) - 0.5 - 0.9 * (1 - (abs(x) / 23) ** 2)] for x in reversed(xs)], 'xz', -4.4, 8.8); D.put('hp_wave')
b = D.new('hp_lawn', 'Garden top', '#5f8a52', FLOWER, '"growing"', '정원의 잔디와 물길.'); b.prism([[x, wave(x) + 1.0] for x in xs[1:-1]] + [[x, wave(x) + 0.7] for x in reversed(xs[1:-1])], 'xz', -3.9, 7.8); D.put('hp_lawn')
c = D.new('hp_pool', 'Sky pool', '#6fc4d8', GLASS, '"filling"', '하늘 수영장의 물빛.'); c.prism([[x, wave(x) + 1.06] for x in xs[3:-3]] + [[x, wave(x) + 0.8] for x in reversed(xs[3:-3])], 'xz', 2.3, 1.7); D.put('hp_pool')
b = D.new('hp_edge', 'Edge lights', '#ffd9a0', GLASS, 'mold', '물결 가장자리를 따라 흐르는 불빛 띠.'); [b.prism([[x, wave(x) + 0.55] for x in xs] + [[x, wave(x) + 0.25] for x in reversed(xs)], 'xz', q, 0.06) for q in (4.36, -4.46)]; D.put('hp_edge')
b = D.new('hp_tree', 'Garden tree', '#4f7f4a', FLOWER, '"growing"', '정원 나무.'); b.lathe([(0.25, 0), (0.95, 0.9), (0.75, 1.7), (0.15, 2.4)], 6)
for i in range(15): x = -20.5 + 2.95 * i; D.turn('hp_tree', (x, 0.2 + 2.4 * math.sin(i * 1.9), wave(x) + 0.9), 37 * i)
b = D.new('hp_lobby', 'Lobby', '#cfc8ba', STONE, 'cast', '세 동을 잇는 아래층과 유리 앞면.'); b.box(-20, 20, -7.4, 6.8, -1, 0.6); b.box(-18.5, 18.5, -6.3, 5.6, 0.5, 4.4); b.box(-19.4, 19.4, -7.2, 6.4, 4.3, 4.8); D.put('hp_lobby')
c = D.new('hp_lobby_g', 'Lobby glass', '#ffcf8a', GLASS, 'cast'); [c.box(-18.0 + 2.05 * i, -18.0 + 2.05 * i + 1.80, -6.36, -6.28, 0.8, 4.1) for i in range(18)]; D.put('hp_lobby_g')

# ═════════ 장식차: 길이 7 (z축), 앞 -Y ═════════
D.group('parade-float', (62, 0, 0))
b = D.new('pf_base', 'Float platform', '#b3283f', WOOD, 'saw', '장식차 바닥: 두 단.'); b.box(-1.25, 1.25, -3.3, 3.3, 0.30, 0.82, chamfer=0.05); b.box(-0.95, 0.95, -1.2, 3.0, 0.80, 1.18, chamfer=0.05); D.put('pf_base')
b = D.new('pf_wheel', 'Wheel', '#2d2f33', '"Rubber" (density: 1100 kg/m3)', 'mold'); b.prism(ngon(0.32, 10), 'yz', -0.09, 0.18); [D.put('pf_wheel', (x, y, 0.32)) for x in (-1.02, 1.02) for y in (-2.3, 2.3)]
b = D.new('pf_skirt', 'Petal skirt', '#f0b7c4', CLOTH, 'sew', '꽃잎 모양 치마 자락.'); b.prism([[-0.22, 0.52], [-0.20, 0.18], [0, 0.02], [0.20, 0.18], [0.22, 0.52]], 'xz', 0, 0.03)
c = D.new('pf_skirt_b', 'Gold petal skirt', '#e8b850', CLOTH, 'sew'); c.prism([[-0.22, 0.52], [-0.20, 0.18], [0, 0.02], [0.20, 0.18], [0.22, 0.52]], 'xz', 0, 0.03)
for s, deg in ((1, 90), (-1, -90)):
    for i in range(15): y = -3.08 + 0.44 * i; D.turn('pf_skirt' if i % 2 else 'pf_skirt_b', (s * 1.25, y, 0.24), deg)
for i in range(5): [D.turn('pf_skirt' if i % 2 else 'pf_skirt_b', (-0.88 + 0.44 * i, s * 3.3, 0.24), 0 if s < 0 else 180) for s in (-1, 1)]
b = D.new('orchid_p', 'Orchid petals', '#d9569e', FLOWER, '"papering"', '커다란 난초 꽃잎 다섯 장. 살짝 오므라져 있다.')
for k in range(5):
    a = 2 * math.pi * k / 5 + math.pi / 2; w = 0.26 if k in (1, 4) else 0.19; c0, s0 = math.cos(a), math.sin(a); u = (-s0, c0); q = [[0.05 * c0, 0.05 * s0], [0.24 * c0 + w * u[0], 0.24 * s0 + w * u[1]], [0.52 * c0 + w * 0.6 * u[0], 0.52 * s0 + w * 0.6 * u[1]], [0.60 * c0, 0.60 * s0], [0.52 * c0 - w * 0.6 * u[0], 0.52 * s0 - w * 0.6 * u[1]], [0.24 * c0 - w * u[0], 0.24 * s0 - w * u[1]]]; b.prism(q[::-1], 'xy', 0.004 * k, 0.03)
c = D.new('orchid_w', 'White orchid petals', '#fbeef2', FLOWER, '"papering"'); c.lines, c.k = list(b.lines), b.k
c = D.new('orchid_c', 'Orchid lip', '#ffd35a', FLOWER, '"papering"', '꽃 가운데.'); c.lathe([(0.12, 0.02), (0.09, 0.12), (0.03, 0.17)], 7)
def orchid(p, d, kind='orchid_p', turn=0.0):
    d = norm(d); x = norm(cross((0, 0, 1), d)) if abs(d[2]) < 0.95 else [1, 0, 0]; y = cross(d, x); c_, s_ = math.cos(turn), math.sin(turn); x = [x[i] * c_ + y[i] * s_ for i in range(3)]; D.put(kind, p, d, x); D.put('orchid_c', p, d, x)
for p, d, k, t in (((0, -3.05, 1.05), (0, -1, 0.45), 'orchid_w', 0), ((-0.85, -2.75, 0.98), (-0.6, -0.8, 0.6), 'orchid_p', 0.2), ((0.85, -2.75, 0.98), (0.6, -0.8, 0.6), 'orchid_p', -0.2), ((-1.02, -1.7, 1.05), (-1, -0.3, 0.7), 'orchid_w', 0.3), ((1.02, -1.7, 1.05), (1, -0.3, 0.7), 'orchid_w', -0.3), ((-1.05, -0.4, 1.12), (-1, 0, 0.8), 'orchid_p', 0), ((1.05, -0.4, 1.12), (1, 0, 0.8), 'orchid_p', 0), ((-1.08, 1.0, 1.10), (-1, 0.1, 0.8), 'orchid_w', 0.5), ((1.08, 1.0, 1.10), (1, 0.1, 0.8), 'orchid_w', -0.5), ((-1.05, 2.4, 1.10), (-1, 0.4, 0.8), 'orchid_p', 0.2), ((1.05, 2.4, 1.10), (1, 0.4, 0.8), 'orchid_p', -0.2)): orchid(p, d, k, t)
b = D.new('pf_leaf', 'Big leaf', '#3f8a5a', FLOWER, '"papering"', '큰 잎.'); b.prism([[0, 0], [0.16, 0.25], [0.14, 0.60], [0, 0.85], [-0.14, 0.60], [-0.16, 0.25]], 'xy', 0, 0.02)
for s in (-1, 1):
    for y, a in ((-2.3, 30), (-1.05, 10), (0.35, 0), (1.75, -10), (2.95, -40)): d = norm((s * 0.55, 0, 0.9)); ax = math.radians(a) ; D.put('pf_leaf', (s * 0.92, y, 0.86), d, norm(cross((s * math.cos(ax), -math.sin(ax), 0), d)))
v = lambda *a: '[' + ', '.join(f'{round(x * 1000, 1)} mm' for x in a) + ']'
b = D.new('bird_body', 'Festival bird', '#1f8a96', '"Papier mache" (density: 400 kg/m3)', 'mold', '장식차 위의 커다란 새: 목을 세우고 앞을 본다. 새로 디자인한 상상의 새다.')
b.raw(f'  body = sculpt([\n    limb([{v(0, 0.95, 0.62)}, {v(0, 0.35, 0.60)}, {v(0, -0.15, 0.78)}], d: [420 mm, 780 mm, 560 mm]),\n    limb([{v(0, -0.15, 0.85)}, {v(0, -0.42, 1.35)}, {v(0, -0.30, 1.85)}, {v(0, -0.42, 2.12)}], d: [480 mm, 300 mm, 210 mm, 250 mm]),\n    ball({v(0, -0.48, 2.16)}, d: {v(0.30, 0.36, 0.30)}, blend: 40 mm)\n  ], blend: 90 mm, detail: 55 mm)'); D.put('bird_body', (0, 0.4, 1.12))
b = D.new('bird_beak', 'Golden beak and crest', '#e8b23a', BRASS, '"gilding"', '금빛 부리와 볏.'); b.lathe([(0.075, 0), (0.045, 0.14), (0.008, 0.28)], 6); D.put('bird_beak', (0, 0.4 - 0.62, 1.12 + 2.14), norm((0, -1, -0.12)), (1, 0, 0))
b = D.new('bird_eye', 'Bird eye', '#1a1416', GLASS, 'mold'); b.lathe([(0.030, 0), (0.016, 0.018)], 6); [D.put('bird_eye', (s * 0.135, 0.4 - 0.55, 1.12 + 2.22), norm((s, -0.35, 0.1)), (0, 0, 1)) for s in (-1, 1)]
b = D.new('plume', 'Tail feather', '#2f9a86', '"Paper" (density: 700 kg/m3)', 'cut', '부채처럼 펼친 꼬리 깃. 끝에 둥근 눈 무늬가 있다.'); b.prism([[-0.05, 0], [0.05, 0], [0.15, 1.1], [0.24, 1.75], [0.17, 2.08], [0, 2.22], [-0.17, 2.08], [-0.24, 1.75], [-0.15, 1.1]], 'xz', -0.015, 0.03)
c = D.new('plume_eye', 'Feather eye', '#ffcf6a', GLASS, 'cut', '빛나는 눈 무늬.'); c.prism(ngon(0.145, 9, 0, 0, 1.82), 'xz', 0.016, 0.014); c.prism(ngon(0.145, 9, 0, 0, 1.82), 'xz', -0.030, 0.014); d_ = D.new('plume_pupil', 'Feather eye centre', '#c8385c', GLASS, 'cut'); d_.prism(ngon(0.075, 8, 0, 0, 1.80), 'xz', 0.028, 0.010)
for i in range(11):
    a = math.radians(-80 + 16 * i); back = 0.25; z_ = norm((math.sin(a), back, math.cos(a))); x_ = norm(cross((0, 1, -back * math.cos(a)), z_)); [D.put(k, (0.12 * math.sin(a), 1.42 + 0.012 * (i % 2), 1.62 + 0.1 * math.cos(a)), z_, x_) for k in ('plume', 'plume_eye', 'plume_pupil')]
b = D.new('wing', 'Wing', '#f0a83c', '"Papier mache" (density: 400 kg/m3)', 'cut', '펼친 날개: 세 겹 깃.'); [b.prism([[0, 0], [0.55, 0.62 - 0.16 * k], [1.02 - 0.12 * k, 0.78 - 0.28 * k], [0.86 - 0.10 * k, 0.40 - 0.22 * k], [0.34, -0.12 - 0.04 * k]], 'xz', 0.02 * k, 0.03) for k in range(3)]
for s in (-1, 1): D.put('wing', (s * 0.30, 0.55, 1.80), norm((s * 0.25, 0.35, 1)), norm((s * 1, 0.30, -0.25)), mirror='none') if s > 0 else D.put('wing', (-0.30, 0.55, 1.80), norm((-0.25, 0.35, 1)), norm((1, -0.30, 0.25)), mirror='yz')
tiny(D, 'pf_bulb', 0.045)
for s in (-1, 1):
    for i in range(17): D.put('pf_bulb', (s * 1.27, -3.2 + 0.40 * i, 0.86))
    for i in range(10): D.put('pf_bulb', (s * 0.97, -1.1 + 0.44 * i, 1.22))
for i in range(6): [D.put('pf_bulb', (-1.0 + 0.4 * i, s * 3.32, 0.86)) for s in (-1, 1)]
b = D.new('pf_rail', 'Rider rail', '#e8b850', BRASS, 'bend', '뒤쪽에 서는 사람을 위한 손잡이.'); [b.box(x - 0.025, x + 0.025, 2.93, 2.98, 1.15, 1.95) for x in (-0.85, 0, 0.85)]; b.box(-0.88, 0.88, 2.92, 2.99, 1.92, 1.98); D.put('pf_rail')

# ═════════ 벽화 벽: 폭 5, 높이 3.2 (벽 가운데는 비움) ═════════
D.group('mural-wall', (72, 0, 0))
b = D.new('mw_wall', 'Old wall', '#e4d2ac', PLASTER, '"plastering"', '바랜 노란 회벽. 가운데는 그림을 그리도록 비워 둔다.'); b.box(-2.5, 2.5, 0, 0.30, -0.4, 3.0); D.put('mw_wall')
b = D.new('mw_base', 'Wall base and cap', '#a89c88', STONE, 'carve', '돌 기단과 기와를 얹은 윗단.'); b.box(-2.52, 2.52, -0.06, 0.36, -0.4, 0.34); b.box(-2.56, 2.56, -0.08, 0.38, 2.98, 3.10); D.put('mw_base')
c = D.new('mw_tile', 'Cap tiles', '#b0563e', TILE, 'mold', '윗단 기와.'); c.prism([[-0.16, 3.08], [0.46, 3.08], [0.15, 3.30]], 'yz', -2.6, 5.2); D.put('mw_tile')
b = D.new('mw_brick', 'Bare brick', '#a55f48', TILE, 'mold', '회벽이 떨어져 드러난 벽돌.'); b.prism([[-2.5, 0.34], [-1.62, 0.34], [-1.75, 0.70], [-2.05, 0.82], [-2.12, 1.20], [-2.5, 1.32]], 'xz', 0, 0.012); b.prism([[2.5, 3.0], [1.95, 3.0], [2.02, 2.72], [2.28, 2.62], [2.5, 2.30]], 'xz', 0, 0.012); D.put('mw_brick')
b = D.new('bk_tyre', 'Bicycle tyre', '#2b2b2d', '"Rubber" (density: 1100 kg/m3)', 'mold'); b.prism(ngon(0.30, 14), 'xz', -0.014, 0.028, holes=poly(ngon(0.268, 14)))
c = D.new('bk_spoke', 'Spokes', '#b9b4a8', STEEL, '"drawing"'); [c.prism([[-0.27 * math.cos(a) - 0.004 * -math.sin(a), -0.27 * math.sin(a) - 0.004 * math.cos(a)], [0.27 * math.cos(a) - 0.004 * -math.sin(a), 0.27 * math.sin(a) - 0.004 * math.cos(a)], [0.27 * math.cos(a) + 0.004 * -math.sin(a), 0.27 * math.sin(a) + 0.004 * math.cos(a)], [-0.27 * math.cos(a) + 0.004 * -math.sin(a), -0.27 * math.sin(a) + 0.004 * math.cos(a)]], 'xz', -0.003, 0.006) for a in (0, 1.047, 2.094)]
b = D.new('bk_frame', 'Bicycle frame', '#3f7f7a', STEEL, 'weld', '낡은 청록 자전거: 틀, 핸들, 안장, 짐받이.')
Q = [[-0.011, -0.011], [0.011, -0.011], [0.011, 0.011], [-0.011, 0.011]]
for a_, c_ in (((-0.52, 0, 0.30), (-0.05, 0, 0.28)), ((-0.05, 0, 0.28), (-0.18, 0, 0.74)), ((-0.52, 0, 0.30), (-0.16, 0, 0.66)), ((-0.16, 0, 0.64), (0.36, 0, 0.70)), ((-0.05, 0, 0.28), (0.37, 0, 0.62)), ((0.52, 0, 0.30), (0.34, 0, 0.86))): b.beam(a_, c_, Q, up=(0, 1, 0))
b.beam((0.34, -0.22, 0.90), (0.34, 0.22, 0.90), Q); b.box(-0.60, -0.20, -0.07, 0.07, 0.625, 0.645); b.box(-0.10, 0.02, -0.10, 0.10, 0.27, 0.29)
c2 = D.new('bk_seat', 'Seat and grips', '#5a3a28', '"Leather" (density: 900 kg/m3)', 'sew'); c2.prism([[-0.30, -0.075], [-0.30, 0.075], [-0.06, 0.02], [-0.06, -0.02]][::-1], 'xy', 0.74, 0.04); [c2.box(0.325, 0.355, y - 0.05, y + 0.05, 0.885, 0.915) for y in (-0.19, 0.19)]
bk = D.new('bk_basket', 'Basket', '#b98a55', '"Rattan" (density: 400 kg/m3)', '"weaving"', '앞 바구니와 꽃.'); bk.lathe([(0.09, 0.62), (0.135, 0.84)], 7, at=(0.52, 0, 0)); fl = D.new('bk_flower', 'Flowers', '#e2647f', FLOWER, '"growing"'); [fl.lathe([(0.05, z), (0.025, z + 0.07)], 5, at=(0.52 + x, y, 0)) for x, y, z in ((-0.05, 0.04, 0.84), (0.06, 0.03, 0.85), (0.0, -0.06, 0.86))]
for k in ('bk_frame', 'bk_seat', 'bk_basket', 'bk_flower'): D.put(k, (0.85, -0.30, 0))
for x in (-0.52, 0.52): D.put('bk_tyre', (0.85 + x, -0.30, 0.30)); D.put('bk_spoke', (0.85 + x, -0.30, 0.30))
b = D.new('mw_pot', 'Plant pot', '#a8593c', TILE, 'mold'); b.lathe([(0.12, 0), (0.18, 0.30), (0.20, 0.30 + 0.001), (0.20, 0.35)], 8); c = D.new('mw_plant', 'Potted palm', '#4f8a50', FLOWER, '"growing"'); c.lathe([(0.10, 0.33), (0.34, 0.62), (0.22, 0.95), (0.04, 1.15)], 6); [D.put(k, (-1.95, -0.32, 0)) for k in ('mw_pot', 'mw_plant')]

# ═════════ 문중 사당: 폭 10, 깊이 7, 높이 7 ═════════
D.group('clan-hall', (82, 0, 0))
b = D.new('cl_base', 'Granite base', '#b8b0a2', STONE, 'carve', '화강암 기단(높이 0.60)과 앞 계단.'); b.box(-5.0, 5.0, -3.6, 3.4, -0.4, 0.60); [b.box(-1.9, 1.9, -3.6 - 0.32 * (i + 1), -3.5, -0.4, 0.45 - 0.15 * i) for i in range(3)]; [b.box(*sorted((s * 1.9, s * 2.2)), -4.62, -3.5, -0.4, 0.62) for s in (-1, 1)]; D.put('cl_base')
b = D.new('cl_wall', 'Hall walls', '#e9d9bb', PLASTER, '"plastering"', '뒤채 벽과 양옆 벽: 옆벽은 앞까지 나온다.'); b.box(-4.6, 4.6, -1.2, 3.1, 0.5, 4.6); [b.box(*sorted((s * 4.30, s * 4.62)), -3.0, 3.1, 0.5, 4.5) for s in (-1, 1)]; [b.prism([[0.35 - 3.35, 4.3], [0.35 + 2.75, 4.3], [0.35 + 2.17, 4.86], [0.35 + 1.09, 5.42], [0.35, 5.95], [0.35 - 1.09, 5.42], [0.35 - 2.17, 4.86], [0.35 - 3.26, 4.45]], 'yz', s * 4.46 - 0.16, 0.32) for s in (-1, 1)]; D.put('cl_wall')
b = D.new('cl_front', 'Carved red front', '#8e2420', WOOD, 'carve', '앞벽의 붉은 나무 판.'); b.box(-4.3, 4.3, -1.28, -1.18, 0.6, 4.3); D.put('cl_front')
g = gild('cl_panel', 'Gilded carving panel', '금빛 투각 판: 마름모와 둥근 꽃 무늬.'); g.prism([[-0.62, 0], [0.62, 0], [0.62, 1.7], [-0.62, 1.7]], 'xz', 0, 0.05, holes=both([poly([[x - 0.17, z], [x, z - 0.17], [x + 0.17, z], [x, z + 0.17]]) for x in (-0.33, 0.33) for z in (0.33, 0.85, 1.37)] + [poly([[-0.12, z], [0, z - 0.12], [0.12, z], [0, z + 0.12]]) for z in (0.59, 1.11)]))
c = D.new('cl_panel_g', 'Light behind the carving', '#ffc978', GLASS, 'cast'); c.box(-0.58, 0.58, -0.012, 0, 0.04, 1.66)
for x in (-3.45, -1.95, 1.95, 3.45): D.put('cl_panel', (x, -1.28, 1.75)); D.put('cl_panel_g', (x, -1.28, 1.75))
b = D.new('cl_door', 'Main doors', '#6f1a1a', WOOD, 'saw', '두 짝 큰 문: 금 못이 줄지어 박혀 있다.'); b.box(-1.05, -0.02, -0.07, 0, 0, 2.7); b.box(0.02, 1.05, -0.07, 0, 0, 2.7); D.put('cl_door', (0, -1.28, 0.6)); g = gild('cl_door_g', 'Door studs and frame'); g.prism(arch(2.42, 2.90, 'flat'), 'xz', 0, 0.09, holes=poly(arch(2.12, 2.90, 'flat', 4, 0, -0.15))); [g.prism([[x - 0.035, z], [x, z - 0.035], [x + 0.035, z], [x, z + 0.035]], 'xz', 0.07, 0.025) for x in (-0.80, -0.53, -0.26, 0.26, 0.53, 0.80) for z in (0.5, 0.95, 1.4, 1.85, 2.3)]; D.put('cl_door_g', (0, -1.28, 0.6))
b = D.new('cl_plaque', 'Blank name board', '#1f1a18', WOOD, 'saw', '글자 없는 현판.'); b.box(-0.95, 0.95, -0.12, 0, 0, 0.55); g = gild('cl_plaque_g', 'Name board frame'); g.prism([[-1.05, -0.09], [1.05, -0.09], [1.05, 0.64], [-1.05, 0.64]], 'xz', 0.0, 0.15, holes=poly([[-0.93, 0.02], [0.93, 0.02], [0.93, 0.53], [-0.93, 0.53]])); [D.put(k, (0, -3.0, 3.36)) for k in ('cl_plaque', 'cl_plaque_g')]
b = D.new('cl_col', 'Red column', '#a92a22', WOOD, 'turn', '붉은 기둥.'); b.lathe([(0.17, 0.85), (0.155, 4.05)], 10); c = D.new('cl_col_b', 'Column drum base', '#c9c0b0', STONE, 'carve'); c.lathe([(0.27, 0.58), (0.29, 0.70), (0.20, 0.88)], 10); g = gild('cl_col_g', 'Column ring'); g.lathe([(0.18, 3.78), (0.18, 3.98)], 10)
for x in (-4.1, -1.5, 1.5, 4.1): [D.put(k, (x, -2.95, 0)) for k in ('cl_col', 'cl_col_b', 'cl_col_g')]
b = D.new('cl_beam', 'Painted beams', '#1f6f6a', WOOD, 'carve', '청록으로 칠한 창방과 붉은 도리.'); b.box(-4.4, 4.4, -3.06, -2.84, 3.98, 4.30); [b.box(x - 0.09, x + 0.09, -2.9, -1.2, 4.0, 4.22) for x in (-4.1, -1.5, 1.5, 4.1)]; D.put('cl_beam')
g = gild('cl_brk', 'Gilded brackets', '기둥 옆의 금빛 까치발.'); g.prism([[0, 0], [0, 0.62], [0.72, 0.62], [0.66, 0.44], [0.40, 0.36], [0.30, 0.16]], 'xz', -0.05, 0.10)
for x in (-4.1, -1.5, 1.5, 4.1):
    if x < 4: D.put('cl_brk', (x + 0.15, -2.95, 3.38))
    if x > -4: D.put('cl_brk', (x - 0.15, -2.95, 3.38), mirror='yz')
# 지붕: 휜 기왓골, 양 끝이 제비 꼬리처럼 솟은 용마루
sl = lambda t: (-(4.35 * (1 - t)) + 0.0, 4.30 + 1.95 * (t ** 1.35))
b = D.new('cl_roof', 'Tile bed', '#b4532f', TILE, 'mold then "firing"', '주황 유약 기와 바닥: 처마로 갈수록 완만해지는 휜 지붕.')
ts = [0, 0.25, 0.5, 0.75, 1.0]; up = [list(sl(t)) for t in ts]
for s in (1, -1): b.prism([[s * y, z] for y, z in up] + [[s * y, z - 0.16] for y, z in reversed(up)] if s > 0 else ([[s * y, z] for y, z in up] + [[s * y, z - 0.16] for y, z in reversed(up)])[::-1], 'yz', -5.35, 10.7)
D.put('cl_roof', (0, 0.35, 0))
b = D.new('cl_row', 'Round tile row', '#c9683a', TILE, 'mold then "firing"', '수키와 한 줄: 처마 끝에 초록 막새가 있다.'); b.sweep([[0, sl(t)[0] - (0.06 if t == 0 else 0), sl(t)[1] + 0.02] for t in ts], [[-0.085, -0.03], [-0.055, 0.075], [0.055, 0.075], [0.085, -0.03]])
c = D.new('cl_cap', 'Green end tile', '#2f7d62', TILE, 'mold then "firing"', '처마 끝의 초록 막새와 드림.'); c.prism(ngon(0.105, 7, 0, 0, 0.03), 'xz', 0.0, 0.04); c.prism([[0.085, -0.02], [0.285, -0.02], [0.185, -0.17]][::-1], 'xz', -0.02, 0.03)
for i in range(29):
    x = -5.18 + 0.37 * i; D.put('cl_row', (x, 0.35, 0)); D.put('cl_cap', (x, 0.35 + sl(0)[0] - 0.06, sl(0)[1] + 0.02)); D.turn('cl_row', (x, 0.35, 0), 180) if i % 1 == 0 else None
b = D.new('cl_ridge', 'Swallowtail ridge', '#e6d3ae', PLASTER, 'mold', '양 끝이 제비 꼬리처럼 솟은 용마루.')
rx = [-5.6, -5.2, -4.4, -3.2, -1.6, 0, 1.6, 3.2, 4.4, 5.2, 5.6]; rz = lambda x: 6.22 + 0.95 * (abs(x) / 5.6) ** 4.0
b.prism([[x, rz(x) + (0.42 if abs(x) < 5.3 else 0.10)] for x in rx] [::-1] + [[x, rz(x) - 0.18 - 0.30 * (abs(x) / 5.6) ** 4] for x in rx], 'xz', -0.17 - 0.35, 0.34); D.put('cl_ridge')
c = D.new('cl_ridge_t', 'Teal ridge band', '#2a7f7c', TILE, 'mold', '용마루의 청록 띠.'); c.prism([[x, rz(x) + 0.30] for x in rx[1:-1]][::-1] + [[x, rz(x) + 0.05] for x in rx[1:-1]], 'xz', -0.20 - 0.35, 0.40); D.put('cl_ridge_t')
b = D.new('cl_orn', 'Ceramic flower ornament', '#e2647f', TILE, '"mosaic"', '용마루의 도자기 꽃 장식.'); b.lathe([(0.16, 0), (0.24, 0.12), (0.10, 0.34)], 6); c = D.new('cl_orn_l', 'Ceramic leaf', '#4f9a6a', TILE, '"mosaic"'); c.prism([[0, 0], [0.42, 0.10], [0.58, 0.42], [0.22, 0.30]], 'xz', -0.03, 0.06); g = gild('cl_pearl', 'Golden pearl'); g.lathe([(0.10, 0.60), (0.24, 0.76), (0.24, 0.94), (0.08, 1.10)], 8); g.prism([[0, 0.55], [0.34, 0.66], [0.52, 1.05], [0.30, 0.95], [0.14, 1.30], [0, 1.12], [-0.14, 1.30], [-0.30, 0.95], [-0.52, 1.05], [-0.34, 0.66]], 'xz', -0.02, 0.04)
for i, x in enumerate((-3.4, -1.8, 1.8, 3.4)): z = rz(x) + 0.38; D.put('cl_orn', (x, 0.35, z)); D.put('cl_orn_l', (x + 0.12, 0.35, z)); D.put('cl_orn_l', (x - 0.12, 0.35, z), mirror='yz')
D.put('cl_pearl', (0, 0.35, rz(0) - 0.10))
b = D.new('cl_lan', 'Red lantern', '#e2392c', CLOTH, 'sew', '둥근 붉은 등.'); b.lathe([(0.13, 0), (0.27, 0.12), (0.30, 0.25), (0.27, 0.38), (0.13, 0.50)], 10); g = gild('cl_lan_g', 'Lantern caps and tassel'); g.lathe([(0.14, 0.49), (0.12, 0.56)], 8); g.lathe([(0.12, -0.05), (0.14, 0.01)], 8); g.box(-0.008, 0.008, -0.008, 0.008, 0.55, 0.80); g.lathe([(0.035, -0.42), (0.022, -0.05)], 5)
for x in (-3.35, -2.25, 2.25, 3.35): D.put('cl_lan', (x, -3.25, 3.05)); D.put('cl_lan_g', (x, -3.25, 3.05))
D.save()
