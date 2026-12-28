"""니스: 분홍 돔의 해변 호텔, 꽃 행진차, 파란 해변 의자, 흰 난간, 하트가 달린 풍선 축제 문."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'venice'))
from nationkit import *
D = Place(sys.argv[1], '니스의 새해', '분홍 돔 호텔, 꽃 행진차, 파란 의자, 흰 난간, 풍선 문')
rng = random.Random(8)
def gild(name, title, note=None): return D.new(name, title, '#d3a648', BRASS, '"gilding"', note)
WHITE = '#f3ede1'

# ═════════ 해변 호텔: 22 x 8 x 15 ═════════
D.group('pink-hotel')
b = D.new('nh_body', 'Hotel body', WHITE, PLASTER, '"plastering"', '흰 회벽의 벨 에포크 호텔: 긴 본채와 오른쪽의 튀어나온 채.'); b.box(-10.2, 9.6, -3.0, 3.6, -0.4, 11.4); b.box(5.2, 9.9, -3.6, 3.7, -0.4, 11.4); D.put('nh_body')
b = D.new('nh_trim', 'Mouldings', '#fbf7ee', PLASTER, 'cast', '층 띠와 처마 돌림띠, 벽기둥.')
for z, o in ((3.45, 0.16), (6.35, 0.10), (9.0, 0.10)): b.box(-10.2 - o, 9.6 + o, -3.0 - o, 3.6 + o, z, z + 0.24); b.box(5.2 - o, 9.9 + o, -3.6 - o, 3.7 + o, z, z + 0.24)
mass(b, -10.2, 9.6, -3.0, 3.6, [(0.03, 11.0), (0.12, 11.1), (0.42, 11.5), (0.42, 11.75), (0.05, 11.8)]); mass(b, 5.2, 9.9, -3.6, 3.7, [(0.03, 11.0), (0.12, 11.1), (0.42, 11.5), (0.42, 11.75), (0.05, 11.8)])
for x in (-6.15, -3.75, 5.38, 9.72): b.box(x - 0.17, x + 0.17, (-3.72 if x > 5 else -3.12), -2.9, 3.6, 11.1)
D.put('nh_trim')
b = D.new('nh_mansard', 'Pink mansard roof', '#dd8f93', TILE, '"roofing"', '분홍 비늘 기와의 꺾인 지붕.'); rings(b, [(-9.9, 9.4, -2.7, 3.3, 11.75), (-9.4, 9.0, -2.1, 2.7, 13.5), (-9.2, 8.8, -1.9, 2.5, 13.6), (-8.2, 7.8, -0.4, 1.0, 14.2)]); rings(b, [(5.5, 9.6, -3.3, 3.4, 11.75), (5.95, 9.15, -2.7, 2.8, 13.7), (6.6, 8.5, -1.6, 1.6, 14.4)]); D.put('nh_mansard')
# 왼쪽 모서리의 둥근 탑과 분홍 돔
C = (-8.4, -3.0)
b = D.new('nh_tower', 'Round corner tower', WHITE, PLASTER, '"plastering"', '모서리의 둥근 탑.'); b.lathe([(2.15, -0.4), (2.15, 11.9)], 16, start=math.pi / 16); D.put('nh_tower', (*C, 0))
b = D.new('nh_tower_t', 'Tower mouldings', '#fbf7ee', PLASTER, 'cast'); [b.lathe([(2.30, z), (2.30, z + 0.24)], 16, start=math.pi / 16) for z in (3.45, 6.35, 9.0)]; b.lathe([(2.18, 11.0), (2.60, 11.6), (2.60, 11.9), (2.24, 12.0), (2.20, 12.3)], 16, start=math.pi / 16); D.put('nh_tower_t', (*C, 0))
b = D.new('nh_dome', 'Pink dome', '#e08d92', TILE, '"roofing"', '분홍 돔: 배가 부른 종 모양.'); b.lathe([(2.22, 12.25), (2.35, 12.8), (2.20, 13.6), (1.70, 14.4), (0.95, 14.95), (0.42, 15.1)], 16, start=math.pi / 16); D.put('nh_dome', (*C, 0))
g = gild('nh_rib', 'Dome ribs and lantern', '돔의 금빛 골과 꼭대기 등롱.')
for k in range(8): a = math.pi * k / 4 + math.pi / 16; c_, s_ = math.cos(a), math.sin(a); g.sweep([[r * 1.0 * c_, r * 1.0 * s_, z] for r, z in ((2.36, 12.8), (2.22, 13.6), (1.72, 14.42), (0.96, 14.98))], [[-0.05, -0.03], [0.05, -0.03], [0, 0.05]])
g.lathe([(0.46, 15.05), (0.46, 15.18), (0.30, 15.22)], 8); g.lathe([(0.36, 15.70), (0.10, 16.0), (0.02, 16.7)], 8); D.put('nh_rib', (*C, 0)); c = D.new('nh_lantern', 'Dome lantern', '#ffe0a4', GLASS, 'mold'); c.lathe([(0.26, 15.2), (0.26, 15.72)], 8); D.put('nh_lantern', (*C, 0))
# 창과 발코니
window(D, 'nh_win', 1.0, 2.05, 'round', 0.14, 0.10, n=4, bars=(1, 1), color='#fbf7ee'); window(D, 'nh_flat', 0.95, 1.65, 'flat', 0.13, 0.09, bars=(1, 0), sill=0.07, head=0.10, color='#fbf7ee'); window(D, 'nh_shop', 1.55, 2.55, 'round', 0.16, 0.12, n=6, bars=(1, 1), door=True, color='#fbf7ee', title='Arcade door'); plain(D, 'nh_side', 0.95, 1.6, 'flat', 0.12, color='#fbf7ee'); plain(D, 'nh_top', 0.95, 1.45, 'seg', 0.13, n=2, color='#fbf7ee')
b = D.new('nh_bal', 'Iron balcony', '#3a4a52', IRON, 'forge', '무쇠 난간이 있는 작은 발코니.'); b.box(-0.78, 0.78, -0.55, -0.51, 0.72, 0.77); b.box(-0.78, 0.78, -0.545, -0.515, 0.04, 0.07); [b.box(x - 0.015, x + 0.015, -0.55, 0, 0.72, 0.76) for x in (-0.765, 0.765)]
c = D.new('nh_bar', 'Balcony bars', '#3a4a52', IRON, 'forge'); [c.box(-0.76 + 0.19 * i - 0.012, -0.76 + 0.19 * i + 0.012, -0.54, -0.52, 0.05, 0.73) for i in range(9)]
c = D.new('nh_slab', 'Balcony slab', '#fbf7ee', STONE, 'carve'); c.box(-0.84, 0.84, -0.60, 0, -0.10, 0.03); [c.prism([[0, -0.36], [0, -0.09], [-0.45, -0.09]], 'yz', x - 0.06, 0.12) for x in (-0.6, 0.6)]
front = [(x, -3.0, 0) for x in (-4.95, -2.55, -0.15, 2.05, 4.1)] + [(x, -3.6, 0) for x in (6.45, 8.65)]
arc = [(C[0] + 2.12 * math.sin(a), C[1] - 2.12 * math.cos(a), math.degrees(a)) for a in (math.radians(-45), 0, math.radians(45))]
for x, y, d in front + arc:
    place(D, 'nh_win', (x, y, 3.95), d, chance=0.75); place(D, 'nh_flat', (x, y, 6.95), d, chance=0.7); place(D, 'nh_top', (x, y, 9.42), d, chance=0.6)
    if d == 0: D.turn('nh_slab', (x, y, 3.80), d); D.turn('nh_bal', (x, y, 3.80), d); D.turn('nh_bar', (x, y, 3.80), d)
    place(D, 'nh_shop', (x, y, 0.25), d, lit=True)
for y in (-1.4, 0.6, 2.4):
    for z in (3.95, 6.9, 9.35): place(D, 'nh_side', (9.9, y, z), 90, chance=0.5); place(D, 'nh_side', (-10.2, y + 0.6, z), -90, chance=0.5) if y > -1 else None
for i in range(8): [place(D, 'nh_side', (-8.6 + 2.35 * i, 3.6 if -8.6 + 2.35 * i < 5 else 3.7, z), 180, chance=0.45) for z in (3.95, 6.9, 9.35)]
b = D.new('nh_step', 'Terrace', '#d9d0be', STONE, 'carve', '앞 테라스 바닥(높이 0.25).'); b.box(-10.9, 10.2, -5.2, 3.7, -0.4, 0.25); b.box(-10.9, 10.2, -5.55, -5.1, -0.4, 0.12); D.put('nh_step')
for tag, col, st in (('awn_a', '#4f8fb8', 0), ('awn_b', '#f7f2e6', 1)):
    p = D.new(tag, 'Striped awning', col, CLOTH, 'sew', '파랑과 흰 줄무늬 차양.')
    for i in range(st, 7, 2): x = -0.98 + 0.28 * i; p.prism([[0, 3.12], [-1.05, 2.74], [-1.05, 2.46], [0, 3.06]], 'yz', x, 0.28)
for x, y, d in front: D.put('awn_a', (x, y, 0.22)); D.put('awn_b', (x, y, 0.22))
b = D.new('nh_dorm', 'Round dormer', '#fbf7ee', PLASTER, 'cast', '지붕의 둥근 창.'); b.prism(arch(1.15, 1.40, 'round', 6), 'xz', -0.75, 0.95, holes=poly(arch(0.68, 0.92, 'round', 6, 0, 0.22))); c = D.new('nh_dorm_g', 'Dormer light', '#ffd998', GLASS, 'cast'); c.prism(arch(0.70, 0.94, 'round', 6, 0, 0.21), 'xz', 0.05, 0.02)
for x, y, d in front: [D.put(k, (x, y + 0.62, 11.9)) for k in ('nh_dorm', 'nh_dorm_g')]
tiny(D, 'nh_bulb', 0.07)
for i in range(27): D.put('nh_bulb', (-6.0 + 0.6 * i, -3.45 if -6.0 + 0.6 * i < 4.7 else -4.05, 11.86)) if -6.0 + 0.6 * i < 10.2 else None
b = D.new('nh_flag', 'Pennant', '#e08d92', CLOTH, 'sew', '무늬 없는 분홍 깃발.'); b.lathe([(0.03, 14.2), (0.02, 16.2)], 5); b.prism([[0.02, 16.15], [0.95, 15.95], [0.02, 15.70]][::-1], 'xz', -0.01, 0.02); [D.put('nh_flag', (x, 0, 0.0)) for x in (0.5, 7.55)]

# ═════════ 꽃 행진차: 길이 7 (z축), 앞 -Y ═════════
D.group('flower-float', (32, 0, 0))
b = D.new('ff_base', 'Float body', '#5f8a55', FLOWER, '"papering"', '초록 잎으로 덮은 배 모양 몸체.')
hull = lambda k, z: [[x * k, y * (0.5 + 0.5 * k)] for x, y in ((-1.15, 2.9), (-1.3, 0), (-1.0, -2.3), (0, -3.5), (1.0, -2.3), (1.3, 0), (1.15, 2.9))]
r1, r2, r3 = b.id('ring'), b.id('ring'), b.id('ring'); b.raw(f'  sketch {r1} on xy({n(0.16)}) {{ outline = {poly(hull(0.86, 0))} }}\n  sketch {r2} on xy({n(0.72)}) {{ outline = {poly(hull(1.0, 0))} }}\n  sketch {r3} on xy({n(0.92)}) {{ outline = {poly(hull(0.92, 0))} }}\n  low_hull = loft([{r1}, {r2}])\n  top_hull = loft([{r2}, {r3}])'); D.put('ff_base')
b = D.new('ff_wheel', 'Wheel', '#2d2f33', '"Rubber" (density: 1100 kg/m3)', 'mold'); b.prism(ngon(0.28, 10), 'yz', -0.08, 0.16); [D.put('ff_wheel', (x, y, 0.28)) for x in (-0.86, 0.86) for y in (-1.7, 2.0)]
b = D.new('ff_floor', 'Riders platform', '#f3ede1', WOOD, 'saw', '두 사람이 서서 꽃을 던지는 자리: 바닥 0.95.'); b.box(-0.85, 0.85, -0.7, 2.3, 0.86, 0.95); D.put('ff_floor')
g = gild('ff_rail', 'Gold rail', '앞과 옆의 금빛 난간.'); g.sweep([[-0.82, 1.4, 1.62], [-0.82, -0.5, 1.62], [-0.4, -0.86, 1.62], [0.4, -0.86, 1.62], [0.82, -0.5, 1.62], [0.82, 1.4, 1.62]], ngon(0.030, 5)); [g.box(x - 0.018, x + 0.018, y - 0.018, y + 0.018, 0.92, 1.62) for x, y in ((-0.82, 1.4), (-0.82, 0.45), (-0.82, -0.5), (-0.4, -0.86), (0.4, -0.86), (0.82, -0.5), (0.82, 0.45), (0.82, 1.4))]; D.put('ff_rail')
for tag, col in (('puff_y', '#f2c93f'), ('puff_p', '#e8688f'), ('puff_w', '#fff3e2'), ('puff_v', '#9a6fc4'), ('puff_o', '#ee8a4a')): p = D.new(tag, 'Flower puff', col, FLOWER, '"growing"', '꽃송이 뭉치.'); p.lathe([(0.165, -0.01), (0.075, 0.14)], 6)
KEY = ('puff_y', 'puff_p', 'puff_w', 'puff_v', 'puff_o')
def puff(p, d, k): d = norm(d); x = norm(cross((0.01, 0, 1), d)) if abs(d[2]) < 0.97 else (1, 0, 0); D.put(KEY[k % 5], p, d, x)
def along(poly_, step):
    out, carry = [], 0.0
    for (ax, ay), (bx, by) in zip(poly_, poly_[1:] + poly_[:1]):
        L_ = math.hypot(bx - ax, by - ay); t = carry
        while t < L_: out.append((ax + (bx - ax) * t / L_, ay + (by - ay) * t / L_, (by - ay) / L_, -(bx - ax) / L_)); t += step
        carry = t - L_
    return out
for j, (k_, z, zz) in enumerate(((1.0, 0.74, 0.35), (0.93, 0.47, -0.1))):
    for i, (x, y, nx, ny) in enumerate(along(hull(k_, 0), 0.315)): puff((x, y, z), (x * 0.8, y * 0.25, zz), i + 2 * j if j else (0 if i % 3 else 1))
# 꽃 아치와 커다란 꽃 부채
b = D.new('ff_arch', 'Flower arch', '#5f8a55', FLOWER, '"weaving"', '두 사람 위로 넘어가는 꽃 아치.'); AR = [[-0.98, 1.75, 0.9]] + [[1.02 * math.cos(math.pi - math.pi * k / 10), 1.75, 2.15 + 0.98 * math.sin(math.pi * k / 10)] for k in range(11)] + [[0.98, 1.75, 0.9]]; b.sweep(AR, ngon(0.085, 5), up=(0, 1, 0)); D.put('ff_arch')
L_ = [(-1.0, z) for z in (1.15, 1.42, 1.69, 1.96)] + [(1.02 * math.cos(math.pi - math.pi * k / 12), 2.15 + 0.98 * math.sin(math.pi * k / 12)) for k in range(13)] + [(1.0, z) for z in (1.96, 1.69, 1.42, 1.15)]
for i, (x, z) in enumerate(L_): puff((x * 1.02, 1.75 - 0.09, z), (x * 0.5, -1, (z - 2.0) * 0.5), i); puff((x * 1.02, 1.75 + 0.09, z), (x * 0.5, 1, (z - 2.0) * 0.5), i + 3) if i % 2 else None
b = D.new('ff_petal', 'Giant petal', '#ee7fa2', FLOWER, '"papering"', '앞머리의 커다란 꽃 한 송이 꽃잎.'); b.prism([[0.10, 0.12], [0, 0.10], [-0.10, 0.12], [-0.30, 0.55], [-0.26, 0.86], [0, 0.98], [0.26, 0.86], [0.30, 0.55]], 'xz', 0, 0.035)
F0 = (0, -2.55, 1.55); z_ = norm((0, 0.42, 1)); 
for k in range(8):
    a = 2 * math.pi * k / 8; u, w_ = (1, 0, 0), z_; d = [math.sin(a) * u[i] + math.cos(a) * w_[i] for i in range(3)]; xa = [math.cos(a) * u[i] - math.sin(a) * w_[i] for i in range(3)]; D.put('ff_petal', F0, d, xa)
b = D.new('ff_core', 'Giant flower centre', '#ffd35a', FLOWER, '"papering"', '빛나는 꽃 가운데.'); b.lathe([(0.24, 0), (0.22, 0.10), (0.08, 0.17)], 10); D.put('ff_core', add(F0, mul(cross((1, 0, 0), z_), 0.03)), cross((1, 0, 0), z_), (1, 0, 0))
b = D.new('ff_stem', 'Flower stand', '#4f7d4a', FLOWER, '"growing"'); b.sweep([[0, -2.35, 0.8], [0, -2.42, 1.2], [0, -2.50, 1.6]], ngon(0.07, 5), up=(1, 0, 0)); [b.prism([[0, 0], [s * 0.35, 0.10], [s * 0.72, 0.42], [s * 0.30, 0.38]][::s], 'xz', 2.36, 0.02) for s in (-1, 1)]; D.put('ff_stem')
for i in range(12): a = 2.4 * i; r = 0.20 + 0.055 * i; puff((r * math.cos(a) * 1.0, -1.75 + r * math.sin(a) * 0.7, 0.98), (math.cos(a) * 0.5, math.sin(a) * 0.5, 1), i)
for i in range(9): puff((-0.88 + 0.22 * i, 2.62, 1.02 + 0.05 * (i % 2)), (0, 0.5, 1), i + 1); puff((-0.88 + 0.22 * i, 2.45, 1.30 + 0.05 * (i % 2)), (0, 0.4, 1), i + 3)
b = D.new('ff_box', 'Mimosa boxes', '#9a6a42', WOOD, 'saw', '던질 꽃을 담은 상자.'); b.box(-0.88, 0.88, 2.30, 2.62, 0.90, 1.24); D.put('ff_box'); tiny(D, 'ff_bulb', 0.045); [D.put('ff_bulb', (x * 0.93, y * 0.95, 0.94)) for x, y, nx, ny in along(hull(1.0, 0), 0.62)]; [D.put('ff_bulb', (x * 0.90, 1.66, z - 0.02)) for x, z in L_[::2]]

# ═════════ 파란 해변 의자 ═════════
D.group('blue-chair', (40, 0, 0))
b = D.new('bc_frame', 'Chair frame', '#2f6fae', STEEL, 'bend then weld', '파란 쇠 의자 틀과 팔걸이. 앉는 높이 0.42.'); T_ = [[-0.013, -0.013], [0.013, -0.013], [0.013, 0.013], [-0.013, 0.013]]
for s in (-1, 1): b.sweep([[s * 0.27, -0.26, 0], [s * 0.27, -0.24, 0.62], [s * 0.27, 0.20, 0.62], [s * 0.27, 0.30, 0]], T_, up=(1, 0, 0)); b.sweep([[s * 0.245, -0.23, 0.40], [s * 0.245, 0.20, 0.385], [s * 0.245, 0.31, 0.88]], T_, up=(1, 0, 0))
b.box(-0.28, 0.28, -0.245, -0.215, 0.385, 0.41); b.box(-0.28, 0.28, 0.185, 0.215, 0.37, 0.40); D.put('bc_frame')
b = D.new('bc_slat', 'Blue slats', '#3f86c6', WOOD, 'saw', '앉는 널과 등받이 널.'); [b.box(-0.245, 0.245, -0.235 + 0.108 * i, -0.235 + 0.108 * i + 0.088, 0.405, 0.42) for i in range(4)]; [b.prism([[0.225 + 0.030 * i, 0.50 + 0.135 * i], [0.243 + 0.030 * i, 0.497 + 0.135 * i], [0.267 + 0.030 * i, 0.60 + 0.135 * i], [0.249 + 0.030 * i, 0.603 + 0.135 * i]], 'yz', -0.245, 0.49) for i in range(3)]; D.put('bc_slat')

# ═════════ 흰 난간 4 m (x축, 이어 붙임) ═════════
D.group('balustrade', (44, 0, 0))
b = D.new('bl_rail', 'White balustrade', '#f6f1e6', STONE, 'cast', '바닷가 흰 난간 한 칸: 왼쪽 끝에 기둥이 있어 이어 붙이면 기둥이 4 m마다 온다.'); b.box(-2.0, 2.0, -0.16, 0.16, -0.3, 0.14); b.box(-2.0, 2.0, -0.17, 0.17, 0.78, 0.92); b.box(-2.0, -1.68, -0.20, 0.20, -0.3, 0.98); b.box(-2.04, -1.64, -0.24, 0.24, 0.97, 1.07); D.put('bl_rail'); baluster(D, 'bl_bal', 0.66, 0.085, 6); [D.put('bl_bal', (-1.50 + 0.30 * i, 0, 0.13)) for i in range(12)]

# ═════════ 풍선 축제 문: 폭 6, 높이 5 ═════════
D.group('balloon-arch', (52, 0, 0))
b = D.new('ba_frame', 'Arch frame', '#f6f1e6', STEEL, 'bend', '흰 아치 틀과 받침.'); arcp = [[-2.6, 0, 0.1], [-2.6, 0, 2.3]] + [[2.6 * math.cos(math.pi - math.pi * k / 10), 0, 2.3 + 2.3 * math.sin(math.pi * k / 10)] for k in range(1, 10)] + [[2.6, 0, 2.3], [2.6, 0, 0.1]]; b.sweep(arcp, ngon(0.06, 5), up=(0, 1, 0)); [b.box(x - 0.42, x + 0.42, -0.42, 0.42, -0.2, 0.22, chamfer=0.04) for x in (-2.6, 2.6)]; D.put('ba_frame')
for tag, col in (('bal_a', '#f08fa8'), ('bal_b', '#fbe9ec'), ('bal_c', '#e2546f'), ('bal_d', '#f6c667')): p = D.new(tag, 'Balloon', col, '"Rubber" (density: 1100 kg/m3)', '"inflating"', '풍선 하나.'); p.lathe([(0.10, -0.24), (0.235, -0.08), (0.235, 0.09), (0.10, 0.22)], 8)
P_ = [(-2.6, 0.55 + 0.42 * i) for i in range(5)] + [(2.6 * math.cos(math.pi - math.pi * k / 18), 2.35 + 2.3 * math.sin(math.pi * k / 18)) for k in range(19)] + [(2.6, 0.55 + 0.42 * (4 - i)) for i in range(5)]
for i, (x, z) in enumerate(P_): a = i * 2.3; D.turn(('bal_a', 'bal_b', 'bal_c', 'bal_a', 'bal_d')[i % 5], (x + 0.15 * math.cos(a), -0.13 + 0.06 * math.sin(a), z + 0.10 * math.sin(a)), 40 * i); D.turn(('bal_b', 'bal_c', 'bal_a')[i % 3], (x - 0.13 * math.cos(a), 0.17, z - 0.08 * math.sin(a)), 30 * i) if i % 2 == 0 else None
def heart(k, m=6):
    out = []
    for i in range(2 * m): t = math.pi * i / m; out.append([k * 16 * math.sin(t) ** 3 / 17, k * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17])
    return out[::-1]
b = D.new('ba_heart', 'Lit heart', '#f0476a', GLASS, 'mold', '가운데에 매단 커다란 빛나는 하트.'); hh = heart(0.62, 8); b.prism(hh, 'xz', -0.06, 0.12); c = gild('ba_heart_r', 'Heart rim'); c.prism([[x * 1.12, z * 1.12] for x, z in hh], 'xz', -0.08, 0.16, holes=poly([[x * 0.99, z * 0.99] for x, z in hh])); [D.put(k, (0, 0, 3.55)) for k in ('ba_heart', 'ba_heart_r')]
b = D.new('ba_small', 'Small heart', '#ff8fa8', GLASS, 'mold', '줄에 매단 작은 하트.'); b.prism(heart(0.17, 5), 'xz', -0.02, 0.04); w = D.new('ba_wire', 'Heart strings', '#c9b9a0', CLOTH, '"spinning"')
for x, z in ((-1.75, 3.05), (-1.2, 2.75), (1.2, 2.75), (1.75, 3.05), (-0.75, 2.62), (0.75, 2.62)): D.put('ba_small', (x, 0, z)); zt = 2.3 + 2.3 * math.sqrt(max(0, 1 - (x / 2.6) ** 2)); w.box(x - 0.006, x + 0.006, -0.006, 0.006, z + 0.05, zt)
w.box(-0.007, 0.007, -0.007, 0.007, 3.9, 4.58); D.put('ba_wire')
tiny(D, 'ba_bulb', 0.045); [D.put('ba_bulb', (x * 0.90, -0.30, 2.25 + (z - 2.25) * 0.90)) for x, z in P_[4:-4]]; s_ = D.new('ba_ribbon', 'Ribbons', '#e2546f', CLOTH, 'sew', '기둥의 리본.')
for x in (-2.6, 2.6): s_.prism([[x, 0.42], [x + 0.30, 0.58], [x + 0.30, 0.26], [x, 0.38], [x - 0.30, 0.26], [x - 0.30, 0.58]], 'xz', 0.42, 0.04); s_.prism([[x - 0.05, 0.40], [x + 0.05, 0.40], [x + 0.18, 0.02], [x + 0.04, 0.05], [x - 0.04, 0.05], [x - 0.18, 0.02]][::-1], 'xz', 0.43, 0.03)
D.put('ba_ribbon')
D.save()
