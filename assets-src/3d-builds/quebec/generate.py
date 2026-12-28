"""퀘벡: 초록 지붕의 성 같은 호텔, 카니발 얼음 궁전 문, 눈 쌓인 돌집, 메이플 태피 매대."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'venice'))
from nationkit import *
D = Place(sys.argv[1], '퀘벡의 새해', '성 같은 호텔, 얼음 궁전 문, 돌집, 메이플 매대')
rng = random.Random(5)
def gild(name, title, note=None): return D.new(name, title, '#d3a648', BRASS, '"gilding"', note)
SNOW = '"Snow" (density: 200 kg/m3)'; COPPER = '"Copper" (density: 8900 kg/m3)'

# ═════════ 성 같은 호텔: 30 x 12 x 26, 앞 -Y ═════════
D.group('chateau')
BR = '#b98a66'
b = D.new('ch_body', 'Hotel body', BR, TILE, 'mold', '붉은 갈색 벽돌 몸체: 긴 날개채, 가운데 큰 탑, 양 끝 누각.')
b.box(-13.5, 13.5, -4.0, 4.4, 3.0, 12.0); b.box(-4.4, 4.4, -5.4, 4.8, 3.0, 18.4); [b.box(*sorted((s * 9.4, s * 14.2)), -5.0, 4.9, 3.0, 14.2) for s in (-1, 1)]; D.put('ch_body')
b = D.new('ch_base', 'Stone ground floor', '#b9b2a4', STONE, 'carve', '회색 돌로 쌓은 아래층.'); b.box(-13.7, 13.7, -4.3, 4.6, -0.5, 3.1); b.box(-4.6, 4.6, -5.7, 5.0, -0.5, 3.1); [b.box(*sorted((s * 9.2, s * 14.4)), -5.2, 5.1, -0.5, 3.1) for s in (-1, 1)]; D.put('ch_base')
b = D.new('ch_band', 'Stone bands', '#dccfb6', STONE, 'carve', '밝은 돌 띠와 처마 돌림띠.')
b.box(-13.65, 13.65, -4.15, 4.55, 11.7, 12.15); b.box(-4.6, 4.6, -5.6, 5.0, 3.1, 3.4); b.box(-4.65, 4.65, -5.65, 5.05, 12.1, 12.45); mass(b, -4.4, 4.4, -5.4, 4.8, [(0.05, 17.6), (0.35, 18.1), (0.35, 18.5)])
for s in (-1, 1): mass(b, *sorted((s * 9.4, s * 14.2)), -5.0, 4.9, [(0.05, 13.5), (0.32, 14.0), (0.32, 14.35)]); b.box(*sorted((s * 9.25, s * 14.35)), -5.15, 5.05, 3.1, 3.4)
D.put('ch_band')
b = D.new('ch_roof', 'Green copper roofs', '#5f9a83', COPPER, '"roofing"', '푸른 녹이 슨 가파른 구리 지붕.')
rings(b, [(-13.8, 13.8, -4.3, 4.7, 12.1), (-13.2, 13.2, -3.2, 3.6, 14.4), (-12.6, 12.6, -0.25, 0.65, 18.2)])
rings(b, [(-4.8, 4.8, -5.8, 5.2, 18.45), (-3.9, 3.9, -4.7, 4.1, 20.8), (-2.0, 2.0, -0.8, 0.2, 25.4)])
for s in (-1, 1): X0, X1 = sorted((s * 9.05, s * 14.55)); c = (X0 + X1) / 2; rings(b, [(X0, X1, -5.35, 5.25, 14.3), (X0 + 0.7, X1 - 0.7, -4.3, 4.2, 16.4), (c - 0.35, c + 0.35, -1.6, 1.5, 20.2)])
D.put('ch_roof')
b = D.new('ch_turret', 'Round turret', BR, TILE, 'mold', '둥근 모서리 탑: 아래가 깔때기처럼 모인다.'); b.lathe([(0.35, 5.0), (1.35, 7.2), (1.35, 15.2)], 10); c = D.new('ch_turret_b', 'Turret bands', '#dccfb6', STONE, 'carve'); [c.lathe([(1.36, z), (1.50, z + 0.10), (1.50, z + 0.30)], 10) for z in (7.1, 11.2)]; c.lathe([(1.36, 14.9), (1.62, 15.25), (1.62, 15.45)], 10)
r = D.new('ch_turret_r', 'Turret cone roof', '#5f9a83', COPPER, '"roofing"'); r.lathe([(1.75, 15.4), (0.95, 17.6), (0.05, 20.6)], 10); g = gild('ch_fin', 'Finial'); g.lathe([(0.04, 0), (0.17, 0.28), (0.04, 0.5), (0.02, 1.3)], 5)
for x, y in ((-4.5, -5.5), (4.5, -5.5), (-14.2, -5.0), (14.2, -5.0)):
    dz = 3.6 if abs(x) < 5 else 0; q = (x, y, dz); [D.put(k, q) for k in ('ch_turret', 'ch_turret_b', 'ch_turret_r')]; D.put('ch_fin', (x, y, 20.4 + dz))
for x in (-1.9, 1.9): D.put('ch_fin', (x, -0.3, 25.2))
for s in (-1, 1): D.put('ch_fin', (s * 11.8, -1.4, 20.0)); D.put('ch_fin', (s * 11.8, 1.3, 20.0))
plain(D, 'ch_win', 0.78, 1.45, 'flat', 0.12); plain(D, 'ch_arch', 0.95, 1.75, 'round', 0.14, n=4); window(D, 'ch_big', 1.35, 2.35, 'round', 0.18, 0.12, n=6, bars=(1, 1), sill=0.10); window(D, 'ch_door', 2.3, 2.75, 'round', 0.30, 0.25, n=8, bars=(3, 1), door=True, title='Main door'); plain(D, 'ch_slit', 0.42, 1.30, 'round', 0.09, n=4)
for z in (4.0, 6.5, 9.0):
    for i in range(3):
        for s in (-1, 1): place(D, 'ch_win', (s * (5.75 + 1.35 * i), -4.0, z)); 
    for i in range(16): place(D, 'ch_win', (-12.4 + 1.65 * i, 4.4 if abs(-12.4 + 1.65 * i) > 4.4 and abs(-12.4 + 1.65 * i) < 9.4 else 4.8 if abs(-12.4 + 1.65 * i) <= 4.4 else 4.9, z), 180) if i % 2 == 0 else None
for z in (4.0, 6.5, 9.0, 11.6):
    for s in (-1, 1):
        for i in range(2): place(D, 'ch_win', (s * (10.95 + 1.6 * i), -5.0, z))
        for i in range(4): place(D, 'ch_win', (s * 14.2, -3.1 + 2.1 * i, z), s * 90)
for z in (4.0, 6.4, 8.8): [place(D, 'ch_win', (x, -5.4, z)) for x in (-2.6, -0.9, 0.9, 2.6)]
for x in (-2.3, 0, 2.3): place(D, 'ch_big', (x, -5.4, 13.3), lit=True)
for x in (-2.7, -0.9, 0.9, 2.7): place(D, 'ch_slit', (x, -5.4, 16.05), lit=True)
for x in (-12.6, -10.9, -7.9, -6.3, 6.3, 7.9, 10.9, 12.6): place(D, 'ch_arch', (x, -5.2 if abs(x) > 9 else -4.3, 0.75), lit=True)
place(D, 'ch_door', (0, -5.7, 0.30), lit=True); [place(D, 'ch_arch', (x, -5.7, 0.75), lit=True) for x in (-3.1, 3.1)]
b = D.new('ch_step', 'Entrance steps', '#b9b2a4', STONE, 'carve'); [b.box(-2.2 - 0.3 * i, 2.2 + 0.3 * i, -6.4 - 0.35 * i, -5.6, -0.4, 0.30 - 0.15 * i) for i in range(2)]; D.put('ch_step')
b = D.new('ch_canopy', 'Door canopy', '#5f9a83', COPPER, '"roofing"', '입구 위의 구리 차양.'); b.prism([[-5.6, 4.05], [-5.6, 3.55], [-7.3, 3.45], [-7.3, 3.62]][::-1], 'yz', -1.9, 3.8); D.put('ch_canopy')
b = D.new('ch_dorm', 'Dormer', '#dccfb6', STONE, 'carve', '지붕창: 돌 앞면과 뾰족 박공.'); b.box(-0.68, 0.68, 0, 2.2, 0, 1.55); b.prism([[-0.80, 1.5], [0.80, 1.5], [0, 2.75]], 'xz', 0.08, 0.10); c = D.new('ch_dorm_r', 'Dormer roof', '#5f9a83', COPPER, '"roofing"'); c.prism([[-0.86, 1.48], [0.86, 1.48], [0, 2.72]], 'xz', -2.6, 2.6)
for s in (-1, 1):
    for x in (6.0, 7.9): D.put('ch_dorm', (s * x, -4.05, 12.2)); D.put('ch_dorm_r', (s * x, -4.05, 12.2)); place(D, 'ch_slit', (s * x, -4.06, 12.25), lit=True)
    D.put('ch_dorm', (s * 11.8, -5.1, 14.4)); D.put('ch_dorm_r', (s * 11.8, -5.1, 14.4)); place(D, 'ch_slit', (s * 11.8, -5.11, 14.45), lit=True); D.put('ch_dorm', (s * 1.5, -5.5, 18.5)); D.put('ch_dorm_r', (s * 1.5, -5.5, 18.5)); place(D, 'ch_slit', (s * 1.5, -5.51, 18.55), lit=True)
b = D.new('ch_chim', 'Chimney', BR, TILE, 'mold'); b.box(-0.45, 0.45, -0.35, 0.35, 0, 4.2); b.box(-0.55, 0.55, -0.45, 0.45, 4.0, 4.4); [D.put('ch_chim', (x, 1.6, 15.4)) for x in (-8.3, -5.6, 5.6, 8.3)]
b = D.new('ch_snow', 'Snow on ledges', '#f2f6fb', SNOW, '"falling"', '처마와 용마루에 쌓인 눈.')
b.box(-12.7, 12.7, -0.32, 0.72, 18.12, 18.42); b.box(-2.1, 2.1, -0.95, 0.35, 25.32, 25.62); [b.box(*sorted((s * 11.40, s * 12.20)), -1.7, 1.6, 20.1, 20.38) for s in (-1, 1)]
for s in (-1, 1): b.prism([[-4.42, 12.14], [-3.74, 13.35], [-3.66, 13.55], [-4.02, 13.15], [-4.52, 12.36]], 'yz', *((4.9, 4.1) if s > 0 else (-9.0, 4.1)))
D.put('ch_snow'); g = gild('ch_clock', 'Tower clock'); g.prism(ngon(0.62, 14), 'xz', 0, 0.12, holes=poly(ngon(0.50, 14))); g.prism([[-0.03, 0], [0.03, 0], [0.02, 0.42], [-0.02, 0.42]], 'xz', 0.05, 0.04); g.prism([[-0.03, 0.02], [-0.20, 0.24], [-0.15, 0.27], [0.03, 0.02]][::-1], 'xz', 0.05, 0.04); c = D.new('ch_clock_g', 'Clock face', '#fff2d8', GLASS, 'cast'); c.prism(ngon(0.51, 14), 'xz', 0, 0.04); [D.put(k, (0, -5.4, 11.35)) for k in ('ch_clock', 'ch_clock_g')]

# ═════════ 얼음 궁전 문: 14 x 5 x 9 ═════════
D.group('ice-castle', (45, 0, 0))
b = D.new('ic_core', 'Lit ice core', '#3f9fe6', ICE, 'cast', '푸른 불빛이 비치는 얼음 속. 벽돌 사이 틈으로 보인다.')
gate = arch(3.1, 4.0, 'round', 10, 0, -0.2); b.prism([[-5.0, -0.4], [5.0, -0.4], [5.0, 5.6], [2.6, 5.6], [2.6, 6.9], [-2.6, 6.9], [-2.6, 5.6], [-5.0, 5.6]], 'xz', -1.75, 3.5, holes=poly(gate)); D.put('ic_core')
b = D.new('ic_block', 'Ice block', '#bfe4f6', ICE, 'saw', '얼음 벽돌 하나.'); b.prism([[-0.44, 0.02], [0.44, 0.02], [0.44, 0.46], [-0.44, 0.46]], 'xz', 0, 0.11)
h2 = D.new('ic_half', 'Half ice block', '#bfe4f6', ICE, 'saw'); h2.prism([[-0.205, 0.02], [0.205, 0.02], [0.205, 0.46], [-0.205, 0.46]], 'xz', 0, 0.11)
def wall(y, deg):
    for k in range(14):
        z = 0.48 * k; half_w = 4.95 if z + 0.46 < 5.65 else 2.55
        x = -half_w + (0.45 if k % 2 == 0 else 0.22)
        first = True
        while x < half_w - 0.1:
            w = 0.90
            if k % 2 and first: w = 0.44
            first = False
            if x + w / 2 > half_w + 0.05: 
                if x + 0.22 - w / 2 <= half_w: D.turn('ic_half', ((x - w / 2 + 0.22) if deg == 0 else -(x - w / 2 + 0.22), y, z), deg)
                break
            zz = z + 0.23; r = 1.98; inside = (abs(x) < r + w / 2 - 0.05 and zz < 2.45) or math.hypot(max(0, abs(x) - w * 0.42), zz - 2.45) < r - 0.05
            if not inside: D.turn('ic_block' if w > 0.5 else 'ic_half', (x if deg == 0 else -x, y, z), deg)
            x += w / 2 + 0.45 if w > 0.5 else 0.67
wall(-1.75, 0); wall(1.75, 180)
b = D.new('ic_vous', 'Arch ice stones', '#d9f1fb', ICE, 'saw', '문 아치를 두른 밝은 얼음 돌.')
for k in range(11): a0, a1 = math.pi * k / 11 + 0.02, math.pi * (k + 1) / 11 - 0.02; b.prism([[1.55 * math.cos(a0), 2.25 + 1.55 * math.sin(a0)], [2.05 * math.cos(a0), 2.25 + 2.05 * math.sin(a0)], [2.05 * math.cos(a1), 2.25 + 2.05 * math.sin(a1)], [1.55 * math.cos(a1), 2.25 + 1.55 * math.sin(a1)]], 'xz', 0, 0.20)
for k in range(4): [b.box(*sorted((s * 1.55, s * 2.05)), -0.20, 0, 0.02 + 0.56 * k, 0.55 + 0.56 * k) for s in (-1, 1)]
D.put('ic_vous', (0, -1.75, 0)); D.turn('ic_vous', (0, 1.75, 0), 180)
b = D.new('ic_tower', 'Ice tower', '#a9daf2', ICE, 'saw', '여덟모 얼음 탑: 단마다 살짝 파인 틈이 있다.')
rows = []
for k in range(14): z = -0.4 if k == 0 else 0.55 * k; r = 1.55 - 0.012 * k; rows += [(r, z + 0.05), (r, 0.55 * (k + 1) - 0.04), (r - 0.10, 0.55 * (k + 1) - 0.02), (r - 0.10, 0.55 * (k + 1) + 0.03)]
b.lathe(rows[:-2], 8, start=math.pi / 8)
c = D.new('ic_top', 'Ice crown', '#d9f1fb', ICE, 'saw', '탑 위의 톱니 왕관.'); c.lathe([(1.45, 7.62), (1.80, 7.86), (1.80, 8.12)], 8, start=math.pi / 8)
for i in range(8): a = math.pi / 4 * i; ca, sa = math.cos(a), math.sin(a); q = lambda u, v_: [1.0 * 0 + (1.42 + u) * ca - v_ * sa, (1.42 + u) * sa + v_ * ca]; c.prism([q(0, -0.36), q(0.24, -0.36), q(0.24, 0.36), q(0, 0.36)], 'xy', 8.05, 0.58)
s_ = D.new('ic_snow', 'Snow cap', '#f2f6fb', SNOW, '"falling"'); s_.lathe([(1.45, 8.02), (0.9, 8.42), (0.1, 8.60)], 8)
for x in (-5.7, 5.7): [D.put(k, (x, 0, 0)) for k in ('ic_tower', 'ic_top', 'ic_snow')]
b = D.new('ic_merlon', 'Ice merlon', '#d9f1fb', ICE, 'saw'); b.box(-0.30, 0.30, -0.55, 0.0, 0, 0.55)
for x in (-4.05, -3.15, 3.15, 4.05): D.put('ic_merlon', (x, -1.2, 5.6)); D.put('ic_merlon', (x, 1.75, 5.6))
for x in (-2.2, -1.1, 0, 1.1, 2.2): D.put('ic_merlon', (x, -1.2, 6.9)); D.put('ic_merlon', (x, 1.75, 6.9))
s_ = D.new('ic_ledge', 'Snow ledge', '#f2f6fb', SNOW, '"falling"', '벽 위와 발치에 쌓인 눈.'); [s_.box(*sorted((s * 2.6, s * 4.9)), -1.15, 1.15, 5.55, 5.80) for s in (-1, 1)]; s_.box(-2.55, 2.55, -1.15, 1.15, 6.85, 7.10)
for s in (-1, 1): s_.prism([[s * 1.8, -0.1], [s * 7.6, -0.1], [s * 7.2, 0.22], [s * 5.6, 0.34], [s * 3.6, 0.20], [s * 2.2, 0.10]][::s], 'xz', 1.75, 0.55)
D.put('ic_ledge')
b = D.new('ic_flake', 'Snowflake light', '#dff6ff', GLASS, 'cut', '문 위에서 빛나는 커다란 눈 결정.')
for k in range(3): a = math.pi * k / 3; ca, sa = math.cos(a), math.sin(a); u = lambda p, w: [p * ca - w * sa, p * sa + w * ca]; b.prism([u(-0.78, -0.05), u(0.78, -0.05), u(0.78, 0.05), u(-0.78, 0.05)], 'xz', 0, 0.06)
for k in range(6):
    a = math.pi * k / 3; ca, sa = math.cos(a), math.sin(a); u = lambda p, w: [p * ca - w * sa, p * sa + w * ca]; b.prism([u(0.36, 0), u(0.44, 0), u(0.66, 0.22), u(0.58, 0.25)], 'xz', 0, 0.055); b.prism([u(0.36, 0), u(0.58, -0.25), u(0.66, -0.22), u(0.44, 0)], 'xz', 0, 0.055)
D.put('ic_flake', (0, -1.90, 5.55)); D.turn('ic_flake', (0, 1.90, 5.55), 180)
b = D.new('ic_win', 'Tower ice window', '#8fd0ff', GLASS, 'cut', '탑의 빛나는 창.'); b.prism(arch(0.55, 1.35, 'gothic', 4), 'xz', 0, 0.05)
for x in (-5.7, 5.7):
    for z in (2.6, 5.2): D.put('ic_win', (x, -1.40, z)); D.turn('ic_win', (x, 1.40, z), 180)

# ═════════ 눈 쌓인 돌집: 7 x 6 x 8 ═════════
D.group('stone-house', (62, 0, 0))
b = D.new('sq_body', 'Fieldstone walls', '#a39a8c', STONE, '"stacking"', '회색 돌을 쌓은 벽과 양옆 박공.'); b.box(-3.2, 3.2, -2.5, 2.7, -0.4, 4.3); b.prism([[-2.5, 4.2], [2.7, 4.2], [0.1, 7.35]], 'yz', -3.2, 6.4); D.put('sq_body')
b = D.new('sq_roof', 'Red metal roof', '#9c3b32', STEEL, 'bend', '가파른 붉은 양철 지붕.')
b.prism([[-2.95, 3.95], [0.1, 7.55], [0.1, 7.38], [-2.85, 3.86]][::-1], 'yz', -3.42, 6.84); b.prism([[3.15, 3.95], [3.05, 3.86], [0.1, 7.38], [0.1, 7.55]][::-1], 'yz', -3.42, 6.84); D.put('sq_roof')
b = D.new('sq_snow', 'Roof snow', '#f2f6fb', SNOW, '"falling"', '지붕에 두껍게 쌓인 눈. 아래쪽은 군데군데 미끄러져 붉은 지붕이 보인다.')
for i, (x0, x1, t) in enumerate(((-3.40, -2.3, 0.10), (-2.3, -0.9, 0.24), (-0.9, 0.7, 0.05), (0.7, 2.1, 0.30), (2.1, 3.40, 0.12))):
    y = lerp(-2.95, 0.1, t); z = lerp(3.95, 7.55, t); b.prism([[y, z], [0.1, 7.50], [0.1, 7.78], [y + 0.02, z + 0.20], [y - 0.05, z + 0.10]][::-1], 'yz', x0, x1 - x0)
b.prism([[2.95, 4.18], [3.05, 4.28], [2.95, 4.40], [0.1, 7.78], [0.1, 7.50]], 'yz', -3.4, 6.8); D.put('sq_snow')
b = D.new('sq_chim', 'Stone chimney', '#8f8678', STONE, '"stacking"', '양 끝 굴뚝.'); b.box(-0.42, 0.42, -0.50, 0.50, 0, 3.0); b.box(-0.50, 0.50, -0.58, 0.58, 2.85, 3.05); c = D.new('sq_chim_s', 'Chimney snow', '#f2f6fb', SNOW, '"falling"'); c.box(-0.48, 0.48, -0.56, 0.56, 3.04, 3.20)
for x in (-2.75, 2.75): D.put('sq_chim', (x, 0.1, 5.6)); D.put('sq_chim_s', (x, 0.1, 5.6))
window(D, 'sq_win', 0.80, 1.30, 'flat', 0.10, 0.08, bars=(1, 2), sill=0.07, color='#f1ece0'); window(D, 'sq_door', 0.98, 2.05, 'flat', 0.13, 0.12, bars=(0, 0), door=True, head=0.10, color='#f1ece0', title='Door'); plain(D, 'sq_side', 0.72, 1.15, 'flat', 0.10, color='#f1ece0'); window(D, 'sq_dorm', 0.62, 0.90, 'flat', 0.08, 0.06, bars=(1, 1), color='#f1ece0')
b = D.new('sq_shut', 'Blue shutter', '#2f5f86', WOOD, 'saw', '파란 덧문.'); b.box(-0.21, 0.21, -0.055, 0, -0.02, 1.32); [b.box(-0.15, 0.15, -0.07, -0.05, 0.06 + 0.64 * i, 0.06 + 0.64 * i + 0.52) for i in range(2)]
for x in (-2.1, 2.1):
    place(D, 'sq_win', (x, -2.5, 1.25), lit=True); [D.put('sq_shut', (x + s * 0.74, -2.5, 1.25)) for s in (-1, 1)]
place(D, 'sq_door', (0, -2.5, 0.30), lit=False); b = D.new('sq_step', 'Door steps', '#a39a8c', STONE, 'carve'); b.box(-0.9, 0.9, -3.2, -2.4, -0.3, 0.30); b.box(-1.1, 1.1, -3.5, -3.1, -0.3, 0.15); D.put('sq_step')
for x in (-1.9, 0, 1.9):
    b = D.new('sq_dbox', 'Dormer', '#f1ece0', WOOD, 'saw', '지붕창.') if 'sq_dbox' not in D.parts else None
    if b: b.box(-0.55, 0.55, 0, 1.5, 0, 1.30); r = D.new('sq_droof', 'Dormer roof', '#9c3b32', STEEL, 'bend'); r.prism([[-0.70, 1.24], [0.70, 1.24], [0, 1.92]], 'xz', -1.8, 1.92); w_ = D.new('sq_dsnow', 'Dormer snow', '#f2f6fb', SNOW, '"falling"'); [w_.prism([[0, 1.92], [s * 0.70, 1.26], [s * 0.72, 1.40], [0, 2.10]][::-s], 'xz', -1.8, 1.90) for s in (-1, 1)]
    [D.put(k, (x, -2.35, 4.35)) for k in ('sq_dbox', 'sq_droof', 'sq_dsnow')]; place(D, 'sq_dorm', (x, -2.35, 4.55), lit=x != 0)
for s in (-1, 1): [place(D, 'sq_side', (s * 3.2, y, z), s * 90, lit=z > 3 or y > 0) for y, z in ((-1.2, 1.3), (1.3, 1.3), (0.1, 4.7))]
b = D.new('sq_fir', 'Fir garland', '#3f6b45', FLOWER, '"weaving"', '문 둘레와 처마의 전나무 줄.'); b.sweep([[-0.72, -2.66, 0.35], [-0.72, -2.66, 2.62], [0.72, -2.66, 2.62], [0.72, -2.66, 0.35]], ngon(0.07, 5), up=(0, 1, 0)); D.put('sq_fir'); c = D.new('sq_wreath', 'Door wreath', '#3f6b45', FLOWER, '"weaving"'); c.prism(ngon(0.24, 10), 'xz', 0, 0.07, holes=poly(ngon(0.13, 10))); D.put('sq_wreath', (0, -2.54, 1.55)); r = D.new('sq_bow', 'Red bow', '#c4322f', CLOTH, 'sew'); r.prism([[0, 0.02], [0.12, 0.08], [0.12, -0.06], [0, -0.02], [-0.12, -0.06], [-0.12, 0.08]], 'xz', 0.05, 0.03); D.put('sq_bow', (0, -2.54, 1.36))
tiny(D, 'sq_bulb', 0.05); [D.put('sq_bulb', (-3.3 + 0.44 * i, -3.0, 3.84 - (0.05 if i % 2 else 0))) for i in range(16)]; [D.put('sq_bulb', (s * 0.72, -2.76, 0.55 + 0.42 * i)) for s in (-1, 1) for i in range(5)]
b = D.new('sq_lamp_g', 'Door lantern', '#ffe0a4', GLASS, 'mold'); b.lathe([(0.055, 0), (0.09, 0.05), (0.075, 0.24)], 6); c = D.new('sq_lamp', 'Lantern frame', '#2e3336', IRON, 'forge'); c.lathe([(0.11, 0.23), (0.02, 0.33)], 6); c.box(-0.015, 0.015, 0, 0.20, 0.27, 0.30); [D.put(k, (1.05, -2.68, 1.95)) for k in ('sq_lamp_g', 'sq_lamp')]
s_ = D.new('sq_drift', 'Snow drift', '#f2f6fb', SNOW, '"falling"'); [s_.prism([[x0, -0.1], [x1, -0.1], [x1 - 0.3, 0.24], [(x0 + x1) / 2, 0.36], [x0 + 0.25, 0.20]], 'xz', 2.45, 0.55) for x0, x1 in ((-3.6, -1.1), (1.2, 3.7))]; D.put('sq_drift')

# ═════════ 메이플 태피 매대 ═════════
D.group('maple-stand', (74, 0, 0))
b = D.new('mp_trough', 'Snow trough', '#9a6a42', WOOD, 'saw', '눈을 담은 긴 나무 통과 다리.'); b.box(-1.15, 1.15, -0.42, -0.36, 0.55, 0.92); b.box(-1.15, 1.15, 0.24, 0.30, 0.55, 0.92); [b.box(x - 0.03, x + 0.03, -0.40, 0.28, 0.55, 0.92) for x in (-1.12, 1.12)]; b.box(-1.12, 1.12, -0.38, 0.26, 0.55, 0.60)
for x in (-0.95, 0.95): b.prism([[-0.40, 0], [-0.32, 0], [0.22, 0.56], [0.14, 0.56]], 'yz', x - 0.035, 0.07); b.prism([[0.28, 0], [0.20, 0], [-0.34, 0.56], [-0.26, 0.56]][::-1], 'yz', x - 0.03, 0.06)
D.put('mp_trough')
b = D.new('mp_snow', 'Clean snow', '#f4f8fc', SNOW, '"packing"', '통에 다져 담은 깨끗한 눈.'); b.box(-1.09, 1.09, -0.36, 0.24, 0.60, 0.885, chamfer=0.03); D.put('mp_snow')
b = D.new('mp_taffy', 'Maple taffy', '#c8741f', FOOD, '"pouring"', '눈 위에 길게 부은 호박빛 메이플 시럽.'); b.prism([[-0.055, -0.17], [0.0, -0.20], [0.052, -0.16], [0.045, 0.02], [0.058, 0.15], [0.0, 0.19], [-0.05, 0.14], [-0.042, -0.02]], 'xy', 0, 0.016)
c = D.new('mp_stick', 'Taffy stick', '#ead2a2', WOOD, 'saw', '막대.'); c.box(-0.009, 0.009, -0.30, -0.10, 0.012, 0.024)
for i in range(7): x = -0.92 + 0.27 * i; D.turn('mp_taffy', (x, -0.05, 0.884), rng.uniform(-9, 9)); D.turn('mp_stick', (x, -0.05, 0.884), rng.uniform(-14, 14)) if i % 3 != 1 else None
b = D.new('mp_roll', 'Rolled taffy', '#d9862a', FOOD, '"rolling"', '막대에 돌돌 만 태피.'); b.lathe([(0.018, 0), (0.040, 0.02), (0.044, 0.05), (0.030, 0.08)], 7); c = D.new('mp_rstick', 'Stick', '#ead2a2', WOOD, 'saw'); c.lathe([(0.007, -0.13), (0.007, 0.02)], 4)
for x, y in ((0.80, -0.20), (0.93, -0.08), (0.82, 0.06)): D.put('mp_roll', (x, y, 1.0)); D.put('mp_rstick', (x, y, 1.0))
b = D.new('mp_pole', 'Stand posts', '#7b5030', WOOD, 'saw', '지붕을 받치는 기둥과 간판 틀.'); [b.box(x - 0.045, x + 0.045, y - 0.045, y + 0.045, -0.2, 2.15 if y < 0 else 2.35) for x in (-1.32, 1.32) for y in (-0.50, 0.78)]; b.box(-1.40, 1.40, -0.55, -0.46, 2.06, 2.16); b.box(-1.40, 1.40, 0.74, 0.83, 2.26, 2.36); b.box(-1.30, 1.30, 0.75, 0.80, 0.30, 1.30); D.put('mp_pole')
for tag, col, st in (('mp_cloth_a', '#b8322f', 0), ('mp_cloth_b', '#f4ead8', 1)):
    p = D.new(tag, 'Striped roof cloth', col, CLOTH, 'sew', '줄무늬 천 지붕과 앞자락.')
    for i in range(st, 9, 2): x = -1.53 + 0.34 * i; p.prism([[-0.92, 2.06], [0.95, 2.44], [0.95, 2.47], [-0.93, 2.09]], 'yz', x, 0.34); p.prism([[x, 1.90], [x + 0.17, 1.80], [x + 0.34, 1.90], [x + 0.34, 2.08], [x, 2.08]], 'xz', 0.92, 0.02)
    D.put(tag)
s_ = D.new('mp_rsnow', 'Snow on the cloth', '#f2f6fb', SNOW, '"falling"'); s_.prism([[-0.30, 2.225], [0.98, 2.475], [0.98, 2.62], [0.2, 2.50], [-0.32, 2.30]], 'yz', -1.50, 3.0); D.put('mp_rsnow')
b = D.new('mp_leaf', 'Maple leaf sign', '#c8431f', WOOD, 'saw', '단풍잎 모양 나무 장식.'); lf = [(0, -0.30), (0.02, -0.12), (0.15, -0.15), (0.13, -0.09), (0.28, 0.02), (0.24, 0.05), (0.27, 0.15), (0.17, 0.14), (0.14, 0.19), (0.08, 0.10), (0.10, 0.26), (0.05, 0.24), (0, 0.35)]; b.prism([[x, z] for x, z in lf] + [[-x, z] for x, z in reversed(lf[1:-1])], 'xz', 0, 0.035); D.put('mp_leaf', (0, -0.95, 2.36))
b = D.new('mp_pot', 'Syrup kettle', '#c07a45', COPPER, 'spin', '시럽을 졸이는 구리 솥.'); b.lathe([(0.16, 0), (0.21, 0.08), (0.21, 0.26), (0.23, 0.27)], 10); b.bowl([(0.185, 0.21), (0.19, 0.30)], 10); c = D.new('mp_syrup', 'Hot syrup', '#a8551a', FOOD, '"boiling"'); c.prism(ngon(0.19, 10), 'xy', 0.20, 0.02); t = D.new('mp_barrel', 'Barrel stand', '#8a5a38', WOOD, 'saw', '솥을 올린 나무 통.'); t.lathe([(0.24, 0), (0.29, 0.30), (0.24, 0.62)], 10); h = D.new('mp_hoop', 'Barrel hoops', '#3f4245', IRON, 'forge'); [h.lathe([(r, z), (r + 0.004, z + 0.05)], 10) for r, z in ((0.262, 0.10), (0.268, 0.46))]
q = (1.72, -0.15, 0); D.put('mp_barrel', q); D.put('mp_hoop', q); D.put('mp_pot', (q[0], q[1], 0.62)); D.put('mp_syrup', (q[0], q[1], 0.62)); l_ = D.new('mp_ladle', 'Ladle', '#cfd3d6', STEEL, 'forge'); l_.beam((0.05, 0, 0.22), (0.20, 0.06, 0.52), ngon(0.010, 4)); D.put('mp_ladle', (q[0], q[1], 0.62))
b = D.new('mp_jug', 'Syrup jug', '#b86a1f', GLASS, 'mold', '메이플 시럽 병.'); b.lathe([(0.045, 0), (0.05, 0.10), (0.018, 0.14), (0.02, 0.17)], 7); s2 = D.new('mp_shelf', 'Back shelf', '#9a6a42', WOOD, 'saw'); s2.box(-1.25, 1.25, 0.58, 0.78, 1.30, 1.34); D.put('mp_shelf'); [D.put('mp_jug', (-1.0 + 0.25 * i, 0.68, 1.34)) for i in range(9)]
tiny(D, 'mp_bulb', 0.045); [D.put('mp_bulb', (-1.36 + 0.34 * i, -0.96, 1.775)) for i in range(9)]
b = D.new('mp_lamp', 'Hanging lantern', '#ffd890', GLASS, 'mold'); b.lathe([(0.05, 0), (0.10, 0.05), (0.10, 0.18), (0.05, 0.22)], 6); c = D.new('mp_lamp_f', 'Lantern hook', '#2e3336', IRON, 'forge'); c.lathe([(0.115, 0.21), (0.02, 0.29)], 6); c.box(-0.008, 0.008, -0.008, 0.008, 0.28, 0.62)
for x in (-0.7, 0.7): D.put('mp_lamp', (x, 0.1, 1.68)); D.put('mp_lamp_f', (x, 0.1, 1.68))
D.save()
