"""베트남(노란 벽 기와집, 비단등, 꽃배, 노을 다리, 설 떡 싸는 상)을 3D Builds 파일로 쓴다. 사용법: python3 generate.py <폴더>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'japan-city'))
from c1kit import *
D = Design(sys.argv[1], '베트남', '왼쪽부터 노란 벽 기와집, 비단등, 꽃배, 노을 다리, 설 떡 싸는 상. 모두 새로 그린 모양이다.')
rng = random.Random(5); DARK = '#5b3a28'
def lantern(tag, k=1.0, sides=10):
    """비단등: 양파 모양. 매단 자리가 원점."""
    p = D.part(f'{tag}_silk', 'Silk lantern', '#ffffff', SILK, 'sew then glue').note('비단을 씌운 양파 모양 등. 밤에 켜진다.')
    p.lathe([(a * k, b * k) for a, b in ((0.055, -0.55), (0.12, -0.50), (0.21, -0.40), (0.235, -0.31), (0.185, -0.20), (0.085, -0.11))], sides)
    q = D.part(f'{tag}_cap', 'Lantern caps', DARK).note('등의 나무 꼭지와 거는 줄.'); q.lathe([(0.10 * k, -0.125 * k), (0.06 * k, -0.075 * k)], 8); q.lathe([(0.05 * k, -0.585 * k), (0.07 * k, -0.545 * k)], 8); q.box(-0.006, 0.006, -0.006, 0.006, -0.08 * k, 0.0)
    t = D.part(f'{tag}_tassel', 'Tassel', '#ffffff', SILK, 'sew').note('아래의 술.'); t.lathe([(0.032 * k, -0.84 * k), (0.012 * k, -0.58 * k)], 5)
    return [f'{tag}_{q}' for q in ('silk', 'cap', 'tassel')]

# ───────── 노란 벽 기와집 (6x5x5.5) ─────────
D.group('house', (0, 0, 0))
YF, YB, X = -1.75, 2.35, 2.85
p = D.part('hh_wall', 'Yellow walls', '#e2a63c', LIME, 'cast as "Plastering"').note('노란 회벽. 앞은 가게 문이 트여 있고 안쪽이 들어간다.')
p.prism('rect(5700 mm, 4050 mm, center: [0, 2025 mm])', 'xz', -YF - 0.14, 0.14, holes='rect(3000 mm, 2250 mm, center: [0, 1275 mm]) + rect(760 mm, 1150 mm, center: [-2080 mm, 1500 mm]) + rect(760 mm, 1150 mm, center: [2080 mm, 1500 mm])')
g = [[YF, -0.35], [YB, -0.35], [YB, 4.0], [0.3, 5.22], [YF, 4.0]]
for x in (-X, X - 0.12): p.prism(g, 'yz', x, 0.12)
p.box(-X, X, YB - 0.12, YB, -0.35, 4.0); D.put('hh_wall')
p = D.part('hh_base', 'Weathered base band', '#a9825a', LIME, 'coat').note('비바람에 바랜 벽 아랫단과 문 앞 돌 바닥.')
for a, b in ((-X - 0.02, -1.56), (1.56, X + 0.02)): p.box(a, b, YF - 0.03, YF + 0.02, -0.35, 0.55)
for x in (-X - 0.03, X - 0.02): p.box(x, x + 0.05, YF, YB, -0.35, 0.55)
D.put('hh_base')
p = D.part('hh_step', 'Stone step', '#9b9184', STONE, 'carve').note('가게 앞 돌 바닥과 안쪽 바닥.'); p.box(-X, X, -2.62, YF - 0.02, -0.35, 0.12, chamfer=0.02); p.box(-1.56, 1.56, YF - 0.12, 0.4, -0.35, 0.168); D.put('hh_step')
p = D.part('hh_room', 'Lit shop inside', '#ffcf86', LIME, 'cast').note('불 켜진 가게 안.'); p.box(-1.7, 1.7, 0.10, 0.16, 0.12, 2.6); 
for x in (-1.62, 1.56): p.box(x, x + 0.06, YF + 0.1, 0.12, 0.12, 2.6)
D.put('hh_room')
p = D.part('hh_glow', 'Lit windows', '#ffc879', PAPER, 'cut').note('창 안의 불빛.')
for x in (-2.08, 2.08): p.box(x - 0.38, x + 0.38, YF + 0.10, YF + 0.13, 0.92, 2.08)
for x in (-1.9, 0.0, 1.9): p.box(x - 0.40, x + 0.40, YF - 0.012, YF - 0.002, 2.98, 3.86)
D.put('hh_glow')
p = D.part('hh_wood', 'Dark timber', DARK).note('짙은 나무: 문틀, 기둥, 도리, 창틀.')
for x in (-1.53, 1.53): p.box(x - 0.07, x + 0.07, YF - 0.05, YF + 0.10, 0.12, 2.46)
p.box(-1.62, 1.62, YF - 0.06, YF + 0.10, 2.38, 2.52)
for x in (-2.08, 2.08): p.box(x - 0.46, x + 0.46, YF - 0.05, YF + 0.06, 0.84, 0.92); p.box(x - 0.44, x + 0.44, YF - 0.04, YF + 0.06, 2.08, 2.15)
p.box(-2.75, 2.75, -2.52, -2.40, 2.38, 2.50); p.box(-X, X, YF - 0.05, YF + 0.02, 2.80, 2.90)
D.put('hh_wood')
p = D.part('hh_post', 'Porch post', DARK).note('처마를 받치는 나무 기둥과 주춧돌.'); p.box(-0.065, 0.065, -0.065, 0.065, 0.2, 2.40); D.part('hh_foot', 'Post stone', '#b1a797', STONE, 'carve').lathe([(0.13, 0.10), (0.10, 0.24)], 8)
for x in (-2.6, -0.95, 0.95, 2.6): D.put('hh_post', (x, -2.46, 0)); D.put('hh_foot', (x, -2.46, 0))
def shutter(name, w, h, title, slats):
    p = D.part(name, title, '#3f7f78').note('푸른 덧문: 틀 안에 가로 살이 있다. 경첩 쪽이 원점.')
    p.prism(f'rect({n(w)}, {n(h)}, center: {pt([w / 2, h / 2])})', 'xz', 0, 0.03, holes=f'rect({n(w - 0.12)}, {n(h - 0.14)}, center: {pt([w / 2, h / 2])})')
    q = D.part(name + '_slat', title + ' slats', '#4d8f87').note('덧문의 가로 살.')
    for i in range(slats): z = 0.08 + (h - 0.16) * (i + 0.5) / slats; e = (h - 0.16) / slats * 0.5; q.prism([[-0.004, z - e], [-0.026, z - e + 0.01], [-0.010, z + e]], 'yz', 0.055, w - 0.11)
shutter('sh_low', 0.37, 1.15, 'Window shutter', 5); shutter('sh_up', 0.42, 0.90, 'Upper shutter', 4)
def swing(name, x, z, side, deg):
    a = math.radians(deg); ax = (side * math.cos(a), -math.sin(a) , 0)
    for q in (name, name + '_slat'): D.put(q, (x, YF - 0.04, z), (0, 0, 1), (-ax[0], ax[1], 0)) if side > 0 else D.put(q, (x, YF - 0.04, z), (0, 0, 1), (-ax[0], ax[1], 0))
for x in (-2.08, 2.08):
    for s in (-1, 1):
        for q in ('sh_low', 'sh_low_slat'): D.put(q, (x - 0.75 if s < 0 else x + 0.38, YF - 0.012, 0.925))
for x in (-1.9, 0.0, 1.9):
    for s in (-1, 1):
        for q in ('sh_up', 'sh_up_slat'): D.put(q, (x - 0.83 if s < 0 else x + 0.41, YF - 0.012, 2.97))
p = D.part('hh_muntin', 'Window bars', DARK).note('창살.')
for x in (-2.08, 2.08):
    for d in (-0.19, 0, 0.19): p.box(x + d - 0.018, x + d + 0.018, YF + 0.06, YF + 0.09, 0.92, 2.08)
for x in (-1.9, 0.0, 1.9): p.box(x - 0.018, x + 0.018, YF - 0.035, YF - 0.012, 2.98, 3.86); p.box(x - 0.40, x + 0.40, YF - 0.03, YF - 0.012, 3.55, 3.59)
D.put('hh_muntin')
p = D.part('hh_door', 'Plank doors', '#6b4530').note('접어 연 널문 두 짝.')
for i in range(3): p.box(0.02, 0.05, -0.62 + 0.21 * i, -0.62 + 0.21 * i + 0.20, 0.15, 2.36)
D.put('hh_door', (-1.46, YF + 0.62 + 0.1, 0)); D.put('hh_door', (1.39, YF + 0.62 + 0.1, 0))
p = D.part('hh_shelf', 'Shop table and shelf', '#8a5d3a').note('가게 안의 선반과 상.'); p.box(-1.15, 1.15, -0.42, 0.05, 0.86, 0.92); p.box(-1.10, 1.10, -0.38, -0.34, 0.15, 0.86); p.box(-1.2, 1.2, -0.12, 0.10, 1.55, 1.59); D.put('hh_shelf')
for i, c in enumerate(('#d9573f', '#e8b04a', '#5a9a8c')):
    p = D.part(f'hh_goods{i}', 'Silk rolls and bowls', c, SILK, 'sew').note('선반의 비단 두루마리.')
    for j in range(4): x = -1.02 + 0.55 * j + 0.18 * i; p.prism(ngon(0.075, 5, 0, -0.04, 1.665), 'yz', x - 0.08, 0.15); p.prism(ngon(0.08, 5, 0, -0.18, 0.985), 'yz', x - 0.08, 0.15)
    D.put(f'hh_goods{i}')
r = 0.058; ROW = [[-r, -0.03], [-r * 0.6, 0.05], [r * 0.6, 0.05], [r, -0.03]]
RF = Curved('hhf', 3.12, 2.45, 3.84, 1.60, 2.75, curve=0.12, lift=0.0, hip=False); RF.slab(D, stations=2, us=(0, 1), thick=0.08); RF.rows(D, 0.30, ROW, segs=1); D.put('hhf_bed'); D.put('hhf_rows')
RB = Curved('hhb', 3.12, 2.75, 3.84, 1.60, 2.45 + 0.05, curve=0.12, lift=0.0, hip=False); RB.slab(D, stations=2, us=(0, 1), thick=0.08); RB.rows(D, 0.30, ROW, segs=1); D.turn('hhb_bed', (0, 0.05, 0), 180); D.turn('hhb_rows', (0, 0.05, 0), 180)
RP = Curved('hhp', 3.0, 2.95, 2.34, 0.55, 1.22, curve=0.0, lift=0.0, hip=False); RP.slab(D, stations=2, us=(0, 1), thick=0.07); RP.rows(D, 0.30, ROW, segs=1); D.put('hhp_bed'); D.put('hhp_rows')
p = D.part('hh_ridge', 'White ridge', '#ded4c2', LIME, 'cast').note('회를 바른 흰 용마루: 양 끝이 살짝 들린다.')
p.prism([[-3.22, 5.60], [-2.6, 5.46], [2.6, 5.46], [3.22, 5.60], [3.20, 5.34], [-3.20, 5.34]], 'xz', -0.42, 0.24)
for s in (-1, 1):
    for q in ([[-2.42, 3.92], [0.3, 5.42], [0.3, 5.56], [-2.42, 4.06]], [[0.3, 5.42], [2.80, 3.92], [2.80, 4.06], [0.3, 5.56]]): p.prism(q, 'yz', s * 3.10 - 0.09, 0.18)
D.put('hh_ridge')
SM = lantern('hl', 0.72, 8)
cols = ('red', 'yellow', 'teal', 'pink')
for i, (c, h) in enumerate(zip(cols, ('#e04a34', '#f2b63c', '#3fa79a', '#e86f9a'))): s0 = D.parts['hl_silk']; q = D.part(f'hl_silk_{c}', 'Silk lantern, ' + c, h, SILK, 'sew then glue'); q.lines = list(s0.lines); t0 = D.parts['hl_tassel']; q = D.part(f'hl_tassel_{c}', 'Tassel, ' + c, h, SILK, 'sew'); q.lines = list(t0.lines)
for i, x in enumerate((-2.15, -1.35, -0.45, 0.45, 1.35, 2.15)):
    c = cols[(i * 3) % 4]; at = (x, -2.62, 2.36 - 0.10 * (i % 2)); D.put(f'hl_silk_{c}', at); D.put(f'hl_tassel_{c}', at); D.put('hl_cap', at)
del D.parts['hl_silk'], D.parts['hl_tassel']
# 한쪽 벽을 타고 오른 분홍 꽃
p = D.part('hh_vine', 'Vine leaves', '#5c8a48', LEAF, '"growing"').note('벽을 타고 오른 덩굴 잎.')
q = D.part('hh_vine_flower', 'Vine flowers', '#e0508f', LEAF, '"growing"').note('분홍 꽃.')
for i in range(56):
    t = rng.random(); x = 2.45 + 0.55 * math.sin(6 * t) * 0.5 + rng.uniform(-0.40, 0.42); z = 2.72 + 1.35 * t; y = YF - 0.10 - rng.uniform(0, 0.14); d = [rng.uniform(-0.5, 0.5), -1, rng.uniform(-0.2, 0.7)]; zz, xx = aim(d); yy = cross(zz, xx); s = rng.uniform(0.09, 0.14); a = rng.uniform(0, 6)
    plate(p if i % 3 == 0 else q, [add([x, y, z], add(mul(xx, s * math.cos(a + 2.1 * j)), mul(yy, s * math.sin(a + 2.1 * j)))) for j in range(3)])
D.put('hh_vine'); D.put('hh_vine_flower')

# ───────── 비단등 (매단 자리가 원점, 흰색) ─────────
D.group('lamp', (8, 0, 0))
for q in lantern('sl', 1.0, 12): D.put(q)
p = D.part('sl_rib', 'Bamboo ribs', '#c9b48a', BAMBOO, 'bend').note('비단 밑으로 비치는 대나무 살.')
for i in range(6): a = 2 * math.pi * i / 6; c, s = math.cos(a), math.sin(a); p.sweep([[c * u, s * u, v] for u, v in ((0.124, -0.50), (0.214, -0.40), (0.239, -0.31), (0.189, -0.20))], [[-0.006, 0], [0.006, 0], [0, 0.006]], up=(-s, c, 0.0))
D.put('sl_rib')

# ───────── 꽃배 (길이 7, 물 높이 y=0) ─────────
D.group('boat', (14, 0, 0))
def hull(name, title, color, st, th=0.05):
    """st: (y자리, 반폭 위, 반폭 아래, 바닥 높이, 옆 높이)"""
    p = D.part(name, title, color).note('배 몸통: 앞뒤가 들린 나무배. 속이 비어 있다.')
    return sections(D, p, 'xz', [(-y, [[-w, t], [-b, z], [b, z], [w, t], [w - th, t], [b - th * 0.6, z + th], [-b + th * 0.6, z + th], [-w + th, t]]) for y, w, b, z, t in st])
hull('fb_hull', 'Boat hull', '#6b4a34', [(-3.55, 0.20, 0.12, 0.42, 0.72), (-2.9, 0.46, 0.27, 0.05, 0.56), (-1.8, 0.70, 0.46, -0.20, 0.40), (0, 0.80, 0.56, -0.25, 0.34), (1.8, 0.72, 0.48, -0.20, 0.38), (2.9, 0.50, 0.32, 0.04, 0.50), (3.45, 0.30, 0.20, 0.30, 0.60)]); D.put('fb_hull')
p = D.part('fb_trim', 'Painted gunwale', '#c24a34').note('붉게 칠한 뱃전.')
W = [(-3.55, 0.20, 0.72), (-2.9, 0.46, 0.56), (-1.8, 0.70, 0.40), (0, 0.80, 0.34), (1.8, 0.72, 0.38), (2.9, 0.50, 0.50), (3.45, 0.30, 0.60)]
for s in (-1, 1): p.sweep([[s * (w - 0.01), y, t] for y, w, t in W], [[-0.04, -0.02], [0.04, -0.02], [0.04, 0.035], [-0.04, 0.035]])
D.put('fb_trim')
p = D.part('fb_deck', 'Boat deck', '#a0794f').note('배 안의 널 바닥과 앞뒤의 앉는 널.')
p.box(-0.62, 0.62, -2.3, 2.3, 0.02, 0.06); p.box(-0.44, 0.44, 2.45, 2.85, 0.32, 0.36); p.box(-0.40, 0.40, -3.0, -2.75, 0.36, 0.40); D.put('fb_deck')
p = D.part('fb_oar', 'Oar', '#a0794f').note('노.'); p.beam([0.55, 3.3, 0.86], [0.95, 2.0, 0.12], ngon(0.022, 4)); p.beam([0.95, 2.0, 0.12], [1.10, 1.5, -0.16], [[-0.075, -0.012], [0.075, -0.012], [0.075, 0.012], [-0.075, 0.012]]); D.put('fb_oar')
p = D.part('fb_pot', 'Bamboo basket', '#c79a5c', BAMBOO, '"weaving"').note('꽃을 담은 대바구니.'); p.lathe([(0.15, 0), (0.21, 0.24)], 6)
p = D.part('fb_leaf', 'Leaves', '#4f7f43', LEAF, '"growing"').note('꽃 밑의 둥근 잎 덩이.'); p.lathe([(0.17, 0.20), (0.225, 0.34), (0.05, 0.54)], 6)
C = dict(yellow='#f3b92e', orange='#ee7f2c', red='#d8402f', pink='#ee8fb4', white='#f8f0e2')
for i, (c, h) in enumerate(C.items()): blooms(D, f'fb_{c}', 'Flowers, ' + c, h, domes(13, 0.0, i), 0.102, (0, 0, 0.33), (0.245, 0.245, 0.27), 5, rng)
order = ['yellow', 'orange', 'red', 'yellow', 'pink', 'white', 'yellow', 'orange', 'yellow', 'red', 'pink', 'yellow', 'orange', 'white', 'yellow', 'red', 'orange', 'yellow', 'pink', 'yellow']; k = 0
for j in range(8):
    y = -2.05 + 0.54 * j
    for x in ((-0.40, 0.42) if j % 2 else (-0.45, 0.02, 0.46) if abs(y) < 1.0 else (-0.33, 0.34) if abs(y) < 1.55 else (-0.24, 0.25)):
        if y > 1.95: continue
        at = (x + rng.uniform(-0.03, 0.03), y + rng.uniform(-0.04, 0.04), 0.06 + 0.10 * (abs(x) < 0.2)); d = 37 * k
        for q in ('fb_pot', 'fb_leaf', f'fb_{order[k % 20]}'): D.turn(q, at, d)
        k += 1
p = D.part('fb_branch', 'Peach branches', '#5b4032', '"Branch" (density: 700 kg/m3)', '"growing"').note('뱃머리에 꽂은 복숭아 가지.'); q = D.part('fb_peach', 'Peach blossom', '#f29ab8', LEAF, '"growing"').note('복숭아꽃.')
for i in range(5):
    a = 1.25 * i; e = [0.34 * math.cos(a), 0.30 * math.sin(a), 0.98 + 0.12 * (i % 3)]; m_ = [e[0] * 0.38, e[1] * 0.38, 0.52]; p.sweep([[0, 0, 0.1], m_, e], ngon(0.014, 3), up=(1, 0.2, 0))
    for j in range(7): t = 0.25 + 0.75 * j / 6; c = [lerp(m_[v], e[v], t) + rng.uniform(-0.05, 0.05) for v in range(3)]; zz, xx = aim([rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 1)]); yy = cross(zz, xx); plate(q, [add(c, add(mul(xx, 0.055 * math.cos(1.57 * u)), mul(yy, 0.055 * math.sin(1.57 * u)))) for u in range(4)])
for x, y in ((0.0, -2.45), (0.02, 2.15)):
    for u in ('fb_pot', 'fb_branch', 'fb_peach'): D.turn(u, (x, y, 0.08), 60 * y)

# ───────── 노을 다리 (두 팔, 한쪽 길이 9) ─────────
D.group('bridge', (24, 0, 0))
cx = lambda t: 0.22 + 9.0 * t; cy = lambda t: -2.0 * (1 - t) ** 2.2 + 0.75 * math.sin(math.pi * t); cz = lambda t: 0.45 + 2.05 * (1 - t) ** 1.55; hw = lambda t: 0.78 + 0.42 * t
N = 9; TS = [i / N for i in range(N + 1)]; TS[0] = 0.0
rib = lambda t, a, b, lo, hi: [[cy(t) - a, cz(t) + lo], [cy(t) + b, cz(t) + lo], [cy(t) + b, cz(t) + hi], [cy(t) - a, cz(t) + hi]]
p = D.part('sb_deck', 'Bridge deck', '#d9a878').note('걷는 바닥. 끝으로 갈수록 좁아지고 올라간다.')
sections(D, p, 'yz', [(cx(t), rib(t, hw(t), hw(t), -0.07, 0.0)) for t in TS])
p = D.part('sb_belly', 'Bridge underside', '#c5694a', '"Painted steel" (density: 7850 kg/m3)', 'bend then weld').note('노을빛으로 칠한 배 모양 몸통. 끝이 얇다.')
sections(D, p, 'yz', [(cx(t), [[cy(t) - hw(t) - 0.05, cz(t) - 0.06], [cy(t) - 0.36 * hw(t), cz(t) - 0.20 - 0.34 * t ** 0.8], [cy(t) + 0.36 * hw(t), cz(t) - 0.20 - 0.34 * t ** 0.8], [cy(t) + hw(t) + 0.05, cz(t) - 0.06], [cy(t) + hw(t) + 0.05, cz(t) + 0.05], [cy(t) + hw(t), cz(t) + 0.05], [cy(t) + hw(t), cz(t) - 0.05], [cy(t) - hw(t), cz(t) - 0.05], [cy(t) - hw(t), cz(t) + 0.05], [cy(t) - hw(t) - 0.05, cz(t) + 0.05]]) for t in TS])
p = D.part('sb_light', 'Light line', '#ffcf80', GLASS, 'bend').note('바닥 가장자리를 따라 켜지는 빛 줄.')
for s in (-1, 1): p.sweep([[cx(t), cy(t) + s * (hw(t) + 0.055), cz(t) - 0.01] for t in TS], [[-0.02, -0.022], [0.02, -0.022], [0.02, 0.022], [-0.02, 0.022]])
p = D.part('sb_rail', 'Hand rail', '#f3e9da', STEEL, 'bend then weld').note('손잡이. 다리 끝에서 둥글게 이어진다.')
lean = 0.10
for s in (-1, 1): p.sweep([[cx(t), cy(t) + s * (hw(t) + lean), cz(t) + 0.92] for t in TS], ngon(0.032, 4, 0.78))
tip = [[cx(0), cy(0) + (hw(0) + lean) * math.cos(math.pi * i / 4), cz(0) + 0.92] for i in range(5)]
p.beam([cx(0) + 0.0, cy(0) - hw(0) - lean, cz(0) + 0.92], [cx(0) + 0.0, cy(0) + hw(0) + lean, cz(0) + 0.92], ngon(0.032, 4, 0.78))
p = D.part('sb_rod', 'Rail rods', '#f3e9da', STEEL, 'cut then weld').note('가는 난간 살.')
for i in range(27):
    t = (i + 0.3) / 27
    for s in (-1, 1): p.beam([cx(t), cy(t) + s * hw(t), cz(t) - 0.02], [cx(t), cy(t) + s * (hw(t) + lean), cz(t) + 0.92], ngon(0.012, 3))
for i in range(6): y = cy(0) - hw(0) + 2 * hw(0) * (i + 0.5) / 6; p.box(cx(0) + 0.01, cx(0) + 0.03, y - 0.01, y + 0.01, cz(0) - 0.02, cz(0) + 0.91)
p = D.part('sb_pillar', 'Curved pillar', '#e9ddcb', '"Concrete" (density: 2400 kg/m3)', 'cast').note('물에 선 기둥: 꽃대처럼 위가 벌어진다.')
t = 0.62; x0, y0, z0 = cx(t), cy(t), cz(t) - 0.42; sections(D, p, 'xy', [(-0.8, ngon(0.34, 8, 0, x0 + 0.25, y0)), (0.0, ngon(0.25, 8, 0, x0 + 0.12, y0)), (z0 * 0.62, ngon(0.24, 8, 0, x0, y0)), (z0 + 0.12, ngon(0.50, 8, 0, x0 - 0.12, y0))])
p = D.part('sb_ramp', 'Landing', '#b9ad9c', STONE, 'carve').note('땅 쪽 끝의 돌 받침.'); p.box(8.75, 9.45, cy(1) - 1.36, cy(1) + 1.36, -0.5, 0.43, chamfer=0.04)
for q in ('sb_deck', 'sb_belly', 'sb_light', 'sb_rail', 'sb_rod', 'sb_pillar', 'sb_ramp'): D.put(q); D.turn(q, (0, 0, 0), 180) if False else D.put(q, mirror='yz')

# ───────── 설 떡 싸는 상 ─────────
D.group('table', (38, 0, 0))
p = D.part('ct_mat', 'Reed mat', '#d9c48c', BAMBOO, '"weaving"').note('돗자리. 둘이 +Z 쪽에 앉는다.'); p.box(-1.05, 1.05, -1.15, 0.65, -0.02, 0.018); D.put('ct_mat')
p = D.part('ct_mat_band', 'Mat pattern', '#b8483a', CLOTH, '"weaving"').note('돗자리의 붉은 무늬 띠.')
p.prism('rect(1900 mm, 1600 mm, center: [0, -250 mm])', 'xy', 0.0185, 0.002, holes='rect(1800 mm, 1500 mm, center: [0, -250 mm])'); D.put('ct_mat_band')
p = D.part('ct_top', 'Low table', '#8d5b39').note('낮은 나무 상.'); p.box(-0.62, 0.62, -0.36, 0.36, 0.27, 0.31, chamfer=0.012)
for x in (-0.54, 0.54):
    for y in (-0.28, 0.28): p.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0, 0.28)
D.put('ct_top')
p = D.part('ct_leaf', 'Banana leaf', '#5c9a4e', LEAF, 'cut').note('넓은 바나나 잎: 가운데 줄기에서 양쪽으로 살짝 접힌다.')
for s in (-1, 1): plate(p, ([[-0.34, 0, 0.0], [0.30, 0, 0.0], [0.24, s * 0.12, 0.012], [-0.26, s * 0.125, 0.012]]) if s > 0 else ([[0.30, 0, 0.0], [-0.34, 0, 0.0], [-0.26, s * 0.125, 0.012], [0.24, s * 0.12, 0.012]]))
q = D.part('ct_vein', 'Leaf rib', '#a9c878', LEAF, 'cut').note('잎 가운데 줄.'); q.box(-0.35, 0.31, -0.005, 0.005, 0.0, 0.003)
for i, (x, y, d) in enumerate(((-0.30, -0.14, 8), (-0.28, -0.12, -14), (-0.27, -0.15, 24), (0.06, -0.20, 90))): 
    for u in ('ct_leaf', 'ct_vein'): D.turn(u, (x, y, 0.314 + 0.014 * i), d)
p = D.part('ct_cake', 'Wrapped rice cake', '#4d7f42', LEAF, 'fold then "steaming"').note('네모난 설 떡: 잎으로 싸고 끈으로 묶었다.'); p.box(-0.085, 0.085, -0.085, 0.085, 0, 0.065, chamfer=0.012)
q = D.part('ct_string', 'Bamboo string', '#d8c48a', BAMBOO, 'cut').note('대나무 끈.'); r_ = D.part('ct_string2', 'Bamboo string', '#d8c48a', BAMBOO, 'cut').note('가로지르는 끈.')
for s in (-0.03, 0.03): q.box(s - 0.004, s + 0.004, -0.088, 0.088, 0, 0.068); r_.box(-0.088, 0.088, s - 0.004, s + 0.004, 0, 0.0685)
for x, y, z, d in ((0.36, 0.17, 0.31, 6), (0.36, 0.17, 0.376, 14), (0.16, 0.19, 0.31, -8), (0.50, -0.02, 0.31, 20)):
    for u in ('ct_cake', 'ct_string', 'ct_string2'): D.turn(u, (x, y, z), d)
p = D.part('ct_open', 'Open rice cake', '#f4eedd', FOOD, 'mold').note('싸다 만 떡: 흰 찹쌀 위에 노란 녹두가 있다.'); p.box(-0.075, 0.075, -0.075, 0.075, 0, 0.032, chamfer=0.006)
q = D.part('ct_bean', 'Mung bean filling', '#e8c04e', FOOD, 'mold').note('노란 녹두 소.'); q.box(-0.045, 0.045, -0.045, 0.045, 0.03, 0.05, chamfer=0.008); D.turn('ct_open', (0.06, -0.19, 0.360), 5); D.turn('ct_bean', (0.06, -0.19, 0.360), 5)
p = D.part('ct_bowl', 'Rice bowl', '#5f8fb0', '"Stoneware" (density: 2300 kg/m3)', 'mold').note('푸른 무늬 그릇.'); p.lathe([(0.05, 0), (0.115, 0.07)], 9)
for u, c, t in (('ct_rice', '#f7f2e4', 'Sticky rice'), ('ct_mung', '#ebc552', 'Mung beans')): D.part(u, t, c, FOOD, '"soaking"').note('그릇에 담긴 재료.').lathe([(0.108, 0.064), (0.06, 0.098), (0.01, 0.105)], 8)
D.put('ct_bowl', (-0.16, 0.20, 0.31)); D.put('ct_rice', (-0.16, 0.20, 0.31)); D.put('ct_bowl', (-0.44, 0.17, 0.31)); D.put('ct_mung', (-0.44, 0.17, 0.31))
p = D.part('ct_coil', 'String bundle', '#d8c48a', BAMBOO, 'cut').note('끈 묶음.'); p.prism(ngon(0.055, 8), 'xy', 0, 0.018, holes=f'polygon({pts(ngon(0.036, 8))})'); D.put('ct_coil', (0.38, -0.24, 0.31)); D.put('ct_coil', (0.385, -0.235, 0.328))
p = D.part('ct_mould', 'Wooden cake mould', '#b98a5c').note('네모난 떡 틀.'); p.prism('rect(210 mm, 210 mm)', 'xy', 0, 0.06, holes='rect(178 mm, 178 mm)'); D.turn('ct_mould', (0.02, 0.20, 0.31), -16)
for x, y, z, d in ((0.18, 0.18, 0.376, 30), (0.52, 0.19, 0.31, -4)):
    for u in ('ct_cake', 'ct_string', 'ct_string2'): D.turn(u, (x, y, z), d)
# 설을 알리는 작은 금귤 나무
p = D.part('kq_pot', 'Glazed pot', '#4f7fae', '"Stoneware" (density: 2300 kg/m3)', 'mold').note('푸른 화분.'); p.lathe([(0.10, 0.018), (0.17, 0.10), (0.155, 0.22), (0.175, 0.24)], 9)
p = D.part('kq_soil', 'Soil', '#5b4636', '"Soil" (density: 1300 kg/m3)', 'cast').note('흙.'); p.lathe([(0.15, 0.20), (0.15, 0.235)], 8)
p = D.part('kq_trunk', 'Kumquat trunk', '#7a5c42', '"Branch" (density: 700 kg/m3)', '"growing"').note('금귤 나무 줄기.'); p.lathe([(0.022, 0.2), (0.014, 0.52)], 5)
p = D.part('kq_leaf', 'Kumquat leaves', '#3f7038', LEAF, '"growing"').note('둥글게 다듬은 잎.'); p.lathe([(0.10, 0.42), (0.21, 0.56), (0.17, 0.78), (0.03, 0.95)], 7)
p = D.part('kq_tuft', 'Leaf tips', '#5c9a48', LEAF, '"growing"').note('삐져나온 잎.')
for d in domes(20, -0.5, 1): q0 = [0.19 * d[0], 0.19 * d[1], 0.65 + 0.26 * d[2]]; zz, xx = aim(add(d, [rng.uniform(-0.6, 0.6) for _ in range(3)])); yy = cross(zz, xx); plate(p, [add(q0, mul(xx, 0.035)), add(q0, mul(yy, 0.085)), add(q0, mul(xx, -0.035))])
p = D.part('kumquat', 'Kumquat', '#f0922a', FOOD, '"growing"').note('금귤.'); p.lathe([(0.010, -0.032), (0.034, 0.0), (0.010, 0.032)], 4)
for d in domes(16, -0.62, 0.4): D.put('kumquat', (-0.80 + 0.205 * d[0], 0.36 + 0.205 * d[1], 0.64 + 0.27 * d[2]))
for u in ('kq_pot', 'kq_soil', 'kq_trunk', 'kq_leaf', 'kq_tuft'): D.put(u, (-0.80, 0.36, 0))
p = D.part('ct_cushion', 'Cushion', '#b8483a', CLOTH, 'sew').note('방석 둘.'); p.box(-0.24, 0.24, -0.22, 0.22, 0.018, 0.07, chamfer=0.03)
for x in (-0.36, 0.36): D.put('ct_cushion', (x, -0.82, 0))
D.save()
