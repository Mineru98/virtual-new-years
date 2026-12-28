"""양 목장(양, 울타리, 건초와 물통, 연, 얼레)을 3D Builds 파일로 쓴다. 양은 앞이 -Y."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '/root/work/models/lib')
from pd import *
WOOL = '"Wool" (density: 120 kg/m3)'; SKIN = '"Skin" (density: 1000 kg/m3)'; HAY = '"Hay" (density: 120 kg/m3)'; PAPER = '"Mulberry paper" (density: 400 kg/m3)'
D = Design(sys.argv[1], '새해 양 목장', '왼쪽부터 양, 울타리, 건초와 물통, 연, 얼레')
rng = random.Random(5)
mm = lambda v: f'{v * 1000:.1f} mm'
P3 = lambda q: '[' + ', '.join(mm(v) for v in q) + ']'

# ───────── 양 ─────────
D.group('sheep', (0, 0, 0))
C, A = (0.0, 0.02, 0.455), (0.215, 0.345, 0.195)
def puffs(count, r, seed, zmin=-0.75):
    """몸통 둘레에 고르게 흩어진 점(황금각 나선)."""
    out = []; g = math.pi * (3 - math.sqrt(5)); rr = random.Random(seed)
    for i in range(count):
        z = 1 - 2 * (i + 0.5) / count; t = g * i + rr.uniform(-0.12, 0.12); q = math.sqrt(1 - z * z)
        if z < zmin: continue
        out.append((C[0] + A[0] * r * q * math.cos(t), C[1] + A[1] * r * q * math.sin(t), C[2] + A[2] * r * z))
    return out
p = D.part('sheep_wool', 'Sheep wool body', '#f1e6d0', WOOL, '"growing"').note('양의 몸: 둥근 몸통에 몽글몽글한 털 뭉치가 가득하다.')
p.raw(f'''  wool = sculpt([
    ball({P3(C)}, d: [{mm(A[0] * 2)}, {mm(A[1] * 2)}, {mm(A[2] * 2)}]),
    ball([0, -210 mm, 545 mm], d: [270 mm, 240 mm, 250 mm], blend: 60 mm),
    ball([{', '.join(P3(q) for q in puffs(74, 0.96, 1))}], d: 118 mm, blend: 16 mm),
    ball([[0, -285 mm, 640 mm], [-70 mm, -265 mm, 590 mm], [70 mm, -265 mm, 590 mm], [-45 mm, -320 mm, 540 mm], [45 mm, -320 mm, 540 mm], [0, -200 mm, 665 mm]], d: 105 mm, blend: 16 mm),
    ball([0, 385 mm, 500 mm], d: [95 mm, 100 mm, 130 mm], blend: 14 mm),
    ball([0, 405 mm, 440 mm], d: [75 mm, 75 mm, 100 mm], blend: 14 mm)
  ], blend: 20 mm, detail: 9 mm)'''); D.put('sheep_wool')
p = D.part('sheep_collar', 'Red collar', '#c23a33', '"Wool felt" (density: 250 kg/m3)', 'cut then sew').note('새해 목걸이: 붉은 띠와 작은 방울.')
CC, V = (0, -0.302, 0.604), (0, 0.633, 0.774)
ring = [add(CC, (0.130 * math.cos(t), 0.120 * math.sin(t) * V[1], 0.120 * math.sin(t) * V[2])) for t in [2 * math.pi * k / 14 for k in range(14)]]
ring.append(ring[0])
p.sweep(ring, [[-0.017, -0.006], [0.017, -0.006], [0.013, 0.007], [-0.013, 0.007]], up=(1, 0, 0)); D.put('sheep_collar')
p = D.part('sheep_bell', 'Bell', '#d9ab45', '"Brass" (density: 8500 kg/m3)', 'spin').note('방울.'); p.lathe([(0.008, -0.018), (0.023, -0.008), (0.024, 0.006), (0.008, 0.022)], 9); D.put('sheep_bell', (0, -0.396, 0.489))

D.group('head', (1.2, 0, 0))
p = D.part('sheep_face', 'Sheep face', '#eec6a4', SKIN, '"growing"').note('양의 얼굴: 옅은 살구색, 동그란 이마에서 주둥이로 이어지고 귀가 옆으로 늘어진다. 원점은 목.')
p.raw('''  face = sculpt([
    ball([0, -65 mm, 55 mm], d: [170 mm, 180 mm, 175 mm]),
    limb([[0, -90 mm, 45 mm], [0, -165 mm, 12 mm], [0, -188 mm, 4 mm]], d: [[140 mm, 130 mm, 130 mm], [98 mm, 90 mm, 84 mm], [84 mm, 70 mm, 72 mm]], blend: 30 mm),
    limb([[0, 30 mm, 0], [0, -40 mm, 35 mm]], d: [130 mm, 130 mm], blend: 30 mm),
    group([slab(spline([[0, 24 mm], [40 mm, 30 mm], [92 mm, 12 mm], [104 mm, -6 mm], [80 mm, -22 mm], [30 mm, -22 mm]]), 20 mm, on: xz, round: 16 mm), cut(ball([55 mm, -16 mm, 2 mm], d: [76 mm, 18 mm, 26 mm]), blend: 6 mm)], at: [62 mm, -45 mm, 88 mm], turn: [-12 deg, 22 deg, 0], pair: true, blend: 14 mm),
    cut(limb([[0, -222 mm, 22 mm], [0, -226 mm, 2 mm], [0, -216 mm, -10 mm]], d: 4 mm), on_surface: 0, blend: 4 mm),
    cut(limb([[0, -218 mm, -8 mm], [20 mm, -208 mm, -14 mm], [34 mm, -190 mm, -8 mm]], d: 4 mm, pair: true), on_surface: 0, blend: 4 mm)
  ], blend: 24 mm, detail: 4 mm)'''); D.put('sheep_face')
p = D.part('sheep_cap', 'Wool cap', '#f1e6d0', WOOL, '"growing"').note('이마의 털 모자.')
p.raw('''  cap = sculpt([
    ball([[0, -78 mm, 142 mm], [-48 mm, -62 mm, 130 mm], [48 mm, -62 mm, 130 mm], [-26 mm, -112 mm, 128 mm], [26 mm, -112 mm, 128 mm], [-30 mm, -28 mm, 148 mm], [30 mm, -28 mm, 148 mm], [0, 6 mm, 135 mm], [-62 mm, -18 mm, 108 mm], [62 mm, -18 mm, 108 mm], [-60 mm, 16 mm, 65 mm], [60 mm, 16 mm, 65 mm], [0, 24 mm, 85 mm]], d: 74 mm, blend: 10 mm)
  ], blend: 12 mm, detail: 4 mm)'''); D.put('sheep_cap')
p = D.part('sheep_eye', 'Eye', '#1d1512', SKIN, '"growing"').note('검고 반짝이는 눈.'); p.lathe([(0.004, -0.006), (0.0145, 0.0), (0.0125, 0.007), (0.004, 0.0105)], 9)
p = D.part('sheep_glint', 'Eye glint', '#ffffff', SKIN, '"growing"').note('눈의 반짝임.'); p.prism(ngon(0.0040, 5), 'xy', 0.0075, 0.0045)
p = D.part('sheep_nose', 'Nose', '#d98f84', SKIN, '"growing"').note('분홍 코.'); p.raw('  nose = sculpt([slab(polygon([[-19 mm, 9 mm], [19 mm, 9 mm], [0, -11 mm]], corner: 6 mm), 12 mm, on: xz, round: 10 mm)], detail: 1.6 mm)')
for sx in (-1, 1):
    z = norm((sx * 0.60, -0.78, 0.18)); at = (sx * 0.0635, -0.128, 0.060); xa = norm(cross((0, 0, 1), z)); D.put('sheep_eye', at, z, xa); up = cross(z, xa); D.put('sheep_glint', add(at, add(mul(xa, 0.004), mul(up, 0.005))), z, xa)
D.put('sheep_nose', (0, -0.2195, 0.020), norm((0, 0.35, 0.94)), (1, 0, 0))
p = D.part('sheep_blush', 'Blush', '#f0a58c', SKIN, '"growing"').note('발그레한 볼.'); p.prism(ngon(0.0165, 8), 'xy', 0, 0.002)
for sx in (-1, 1): z = norm((sx * 0.86, -0.50, -0.05)); D.put('sheep_blush', (sx * 0.0655, -0.128, 0.014), z, norm(cross((0, 0, 1), z)))

D.group('leg', (1.9, 0, 0))
p = D.part('leg_wool', 'Leg wool', '#f1e6d0', WOOL, '"growing"').note('다리 위쪽 털. 원점은 엉덩이 관절.')
p.raw('  puff = sculpt([ball([0, 0, -20 mm], d: [130 mm, 150 mm, 130 mm]), ball([[-26 mm, -30 mm, -62 mm], [28 mm, -26 mm, -60 mm], [0, 34 mm, -64 mm], [-30 mm, 16 mm, -50 mm], [32 mm, 18 mm, -48 mm]], d: 74 mm, blend: 10 mm)], blend: 14 mm, detail: 6 mm)'); D.put('leg_wool')
p = D.part('leg_skin', 'Leg', '#e2b48f', SKIN, '"growing"').note('가느다란 다리.'); p.lathe([(0.034, -0.06), (0.029, -0.15), (0.032, -0.19), (0.026, -0.25), (0.031, -0.288)], 9); D.put('leg_skin')
p = D.part('leg_hoof', 'Hoof', '#5c4538', SKIN, '"growing"').note('발굽.'); p.lathe([(0.031, -0.286), (0.038, -0.330)], 9); p.cutbox(-0.004, 0.004, -0.05, -0.012, -0.34, -0.29); D.put('leg_hoof')

# ───────── 울타리 ─────────
D.group('fence', (3.8, 0, 0))
p = D.part('fence_post', 'Fence post', '#7d5b41').note('울타리 기둥: 위가 비스듬히 깎였다.')
p.lathe([(0.055, -0.4), (0.050, 0.92), (0.030, 0.98)], 7)
for x in (-0.62, 0.62): D.put('fence_post', (x, 0, 0))
p = D.part('fence_rail', 'Fence rails', '#a07a58').note('가로대 셋: 길이 2.4 m로 옆 칸과 이어진다.')
for z, w in ((0.26, 0.012), (0.53, -0.010), (0.80, 0.008)): p.sweep([[-1.2, -0.05, z], [-0.35, -0.05 , z + w], [0.45, -0.05, z - w * 0.6], [1.2, -0.05, z]], [[-0.020, -0.045], [0.018, -0.047], [0.022, 0.0], [0.016, 0.044], [-0.018, 0.046], [-0.022, 0.0]])
D.put('fence_rail')
p = D.part('fence_snow', 'Snow on rail', '#f3f6fa', '"Snow" (density: 300 kg/m3)', '"snowfall"').note('맨 위 가로대에 얹힌 눈.')
p.sweep([[-0.95, -0.05, 0.846], [-0.5, -0.05, 0.853], [0.05, -0.05, 0.850]], [[-0.026, -0.010], [0.026, -0.010], [0.018, 0.024], [-0.018, 0.024]]); p.sweep([[0.35, -0.05, 0.842], [0.95, -0.05, 0.843]], [[-0.026, -0.010], [0.026, -0.010], [0.018, 0.022], [-0.018, 0.022]]); D.put('fence_snow')

# ───────── 건초와 물통 ─────────
D.group('hay', (6.4, 0, 0))
p = D.part('hay_bale', 'Hay bale', '#cfae62', HAY, '"baling"').note('건초 더미: 네모나게 묶은 마른풀.')
p.raw('  bale = sculpt([slab(rect(820 mm, 400 mm, corner: 40 mm), 330 mm, on: xy, round: 70 mm, at: [0, 0, 165 mm]), raise(ball([0, 0, 165 mm], d: 2 m), by: 14 mm, rough: 90 mm), cut([limb([[-200 mm, -260 mm, 165 mm], [-200 mm, 0, 400 mm], [-200 mm, 260 mm, 165 mm]], d: 22 mm), limb([[200 mm, -260 mm, 165 mm], [200 mm, 0, 400 mm], [200 mm, 260 mm, 165 mm]], d: 22 mm)], on_surface: 0, blend: 26 mm)], blend: 30 mm, detail: 11 mm)')
p = D.part('hay_rope', 'Twine', '#8a5a34', '"Jute" (density: 700 kg/m3)', '"twisting"').note('더미를 묶은 끈.')
for x in (-0.2, 0.2): p.prism([[-0.212, 0.0], [0.212, 0.0], [0.212, 0.300], [0.180, 0.337], [-0.180, 0.337], [-0.212, 0.300]], 'yz', x - 0.007, 0.014)
for at, deg in (((-0.12, 0.26, 0.0), 3), ((-0.02, -0.20, 0.0), -4), ((-0.10, 0.06, 0.325), 24)): D.turn('hay_bale', at, deg); D.turn('hay_rope', at, deg)
p = D.part('hay_straw', 'Loose straw', '#dcc07a', HAY, 'cut').note('삐져나온 지푸라기.')
for i in range(24):
    side = i % 3; a = rng.uniform(0, 2 * math.pi)
    if side == 0: o = (rng.uniform(-0.5, 0.45), -0.41, rng.uniform(0.03, 0.3)); d = (rng.uniform(-0.6, 0.6), -1, rng.uniform(-0.3, 0.5))
    elif side == 1: o = (rng.uniform(-0.45, 0.25), rng.uniform(-0.1, 0.22), 0.645); d = (rng.uniform(-1, 1), rng.uniform(-1, 1), 0.6)
    else: o = (rng.uniform(-0.75, 0.75), rng.uniform(-0.72, -0.42), 0.008); d = (rng.uniform(-1, 1), rng.uniform(-1, 1), 0.05)
    d = norm(d); L = rng.uniform(0.07, 0.15); p.beam(add(o, mul(d, -0.03)), add(o, mul(d, L)), [[-0.0045, -0.002], [0.0045, -0.002], [0, 0.0045]], up=(0, 0, 1) if abs(d[2]) < 0.9 else (0, 1, 0))
D.put('hay_straw')
p = D.part('tub', 'Water tub', '#9c7450', '"Cedar" (density: 380 kg/m3)', 'saw then glue').note('나무 물통.'); p.lathe([(0.155, -0.03), (0.185, 0.24)], 12); p.bowl([(0.150, 0.10), (0.168, 0.25)], 12); D.put('tub', (0.66, -0.12, 0))
p = D.part('tub_band', 'Tub bands', '#5a5d60', '"Iron" (density: 7800 kg/m3)', 'bend').note('물통 띠.')
for z in (0.03, 0.18): r = 0.155 + 0.030 * (z + 0.03) / 0.27; p.lathe([(r + 0.0025, z), (r + 0.0045, z + 0.022)], 12)
D.put('tub_band', (0.66, -0.12, 0))
p = D.part('tub_water', 'Water', '#7fa6b8', '"Water" (density: 1000 kg/m3)', '"filling"').note('물.'); p.lathe([(0.160, 0.18), (0.1625, 0.205)], 12); D.put('tub_water', (0.66, -0.12, 0))

# ───────── 연 ─────────
D.group('kite', (8.4, 0, 0))
# 방패연의 네모 몸과 가운데 구멍, 가오리연의 날개와 뾰족한 아래를 합친 새 모양. 앞면이 -Y, 원점은 구멍 가운데.
O = [[-0.30, 0.34], [-0.10, 0.375], [0.10, 0.375], [0.30, 0.34], [0.33, 0.12], [0.45, 0.02], [0.30, -0.16], [0.10, -0.44], [0.0, -0.525], [-0.10, -0.44], [-0.30, -0.16], [-0.45, 0.02], [-0.33, 0.12]]
hole = f'polygon({pts(ngon(0.075, 16))})'; out = f'polygon({pts(O)})'
def band(name, title, color, z0, z1, note):
    p = D.part(name, title, color, PAPER, 'cut then glue').note(note)
    p.raw(f'  sketch plan on xz(-1 mm) {{\n    whole = {out}\n    strip = rect(2 m, {mm(z1 - z0)}, center: [0, {mm((z0 + z1) / 2)}])\n    gap = {hole}\n    outline = (whole & strip) - gap\n  }}\n  sheet = extrude(plan, 2 mm)'); D.put(name); return p
band('kite_sky', 'Dawn sky', '#33507e', 0.22, 0.60, '새벽하늘: 남색.'); band('kite_dawn', 'Rosy sky', '#e88f86', 0.05, 0.22, '분홍 노을.'); band('kite_glow', 'Apricot sky', '#f6c98d', -0.12, 0.05, '살구빛 하늘.'); band('kite_sea', 'Sea', '#2f6f8c', -0.60, -0.12, '바다.')
p = D.part('kite_sun', 'Sun ring', '#e2452f', PAPER, 'cut then glue').note('구멍을 두른 붉은 해와 햇살.')
p.prism(ngon(0.165, 20), 'xz', 0.0012, 0.0012, holes=hole)
for k in range(9):
    a = math.radians(-8 + 24.5 * k); r0, r1 = 0.190, 0.262 if k % 2 else 0.236; w0, w1 = 0.085, 0.055
    p.prism([[r0 * math.cos(a - w0), r0 * math.sin(a - w0)], [r1 * math.cos(a - w1), r1 * math.sin(a - w1)], [r1 * math.cos(a + w1), r1 * math.sin(a + w1)], [r0 * math.cos(a + w0), r0 * math.sin(a + w0)]], 'xz', 0.0012, 0.0012)
D.put('kite_sun')
p = D.part('kite_wave', 'Waves', '#f3ead8', PAPER, 'cut then glue').note('흰 물결 두 줄.')
for z, w, a in ((-0.185, 0.235, 0.012), (-0.285, 0.165, 0.011)):
    m_ = 12; top = [[-w + 2 * w * i / m_, z + (a if i % 2 else -a) * 0.8 + 0.006] for i in range(m_ + 1)]; p.prism(top + [[x, y - 0.013] for x, y in reversed(top)], 'xz', 0.0012, 0.0012)
D.put('kite_wave')
p = D.part('kite_spar', 'Bamboo spars', '#d2b076', '"Bamboo" (density: 700 kg/m3)', 'cut').note('뒤에 댄 대나무 살.')
s3 = [[-0.004, -0.003], [0.004, -0.003], [0, 0.004]]
for a, b in (([0, 0.004, 0.37], [0, 0.004, -0.51]), ([-0.44, 0.004, 0.02], [0.44, 0.004, 0.02]), ([-0.29, 0.006, 0.33], [0.24, 0.006, -0.24]), ([0.29, 0.008, 0.33], [-0.24, 0.008, -0.24]), ([-0.30, 0.004, 0.335], [0.30, 0.004, 0.335])): p.beam(a, b, s3, up=(0, 1, 0))
D.put('kite_spar')
p = D.part('kite_tassel', 'Paper tassels', '#e2452f', PAPER, 'cut').note('양 날개 끝의 종이 술.')
for sx in (-1, 1): p.prism([[sx * 0.445, 0.02], [sx * 0.452, 0.02], [sx * 0.480, -0.13], [sx * 0.452, -0.145], [sx * 0.432, -0.13]][::sx], 'xz', 0.0, 0.0015)
D.put('kite_tassel')

# ───────── 얼레 ─────────
D.group('reel', (9.6, 0, 0))
p = D.part('reel_wood', 'Kite reel', '#9a6b43').note('얼레: 양 끝의 네모 마구리, 기둥 넷, 가운데를 지나는 손잡이. 축은 X.')
for x in (-0.085, 0.077): p.prism([[-0.052, -0.040], [-0.040, -0.052], [0.040, -0.052], [0.052, -0.040], [0.052, 0.040], [0.040, 0.052], [-0.040, 0.052], [-0.052, 0.040]], 'yz', x, 0.008)
for y in (-0.033, 0.033):
    for z in (-0.033, 0.033): p.box(-0.080, 0.080, y - 0.006, y + 0.006, z - 0.006, z + 0.006)
p.beam([-0.105, 0, 0], [0.105, 0, 0], ngon(0.009, 6)); D.put('reel_wood')
p = D.part('reel_grip', 'Reel grip', '#7a4d30', made='turn').note('손잡이: 가운데가 볼록하다.')
for x0, x1 in ((0.10, 0.225),): 
    prof = [(x0, 0.010), (x0 + 0.02, 0.0145), (lerp(x0, x1, 0.6), 0.016), (x1 - 0.01, 0.013), (x1, 0.008)]
    for i, (x, r) in enumerate(prof): p.raw(f'  sketch turn{i} on yz({n(x)}) {{ outline = polygon({pts(ngon(r, 8))}) }}')
    for i in range(4): p.raw(f'  body{i} = loft([turn{i}, turn{i + 1}])')
D.put('reel_grip')
p = D.part('reel_thread', 'Kite string', '#f2ede2', '"Silk" (density: 300 kg/m3)', '"winding"').note('감긴 연줄.')
for i in range(5):
    x = -0.0772 + 0.03088 * i; r = 0.0495; q = r - 0.010; o = lambda s: [[-r * s, -q * s], [-q * s, -r * s], [q * s, -r * s], [r * s, -q * s], [r * s, q * s], [q * s, r * s], [-q * s, r * s], [-r * s, q * s]]
    p.raw(f'  sketch wind{i}a on yz({n(x)}) {{ outline = polygon({pts(o(0.93))}) }}\n  sketch wind{i}b on yz({n(x + 0.0154)}) {{ outline = polygon({pts(o(1.0))}) }}\n  sketch wind{i}c on yz({n(x + 0.03088)}) {{ outline = polygon({pts(o(0.93))}) }}\n  coil{i}a = loft([wind{i}a, wind{i}b])\n  coil{i}b = loft([wind{i}b, wind{i}c])')
D.put('reel_thread')
D.save()
