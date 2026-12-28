"""세계의 새해 광장(붉은 문, 운세 틀, 얼음 성, 얼음 의자, 벚나무 줄기, 왈츠 정자, 포도 탁자)을 3D Builds 파일로 쓴다."""
import sys, os, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '/root/work/models/lib')
from pd import *
ICE = '"Ice" (density: 917 kg/m3)'; STONE = '"Granite" (density: 2650 kg/m3)'; PAPER = '"Paper" (density: 700 kg/m3)'; IRON = '"Iron" (density: 7800 kg/m3)'; CHINA = '"Porcelain" (density: 2400 kg/m3)'; PAINT = 'saw then "planing" then coat'
D = Design(sys.argv[1], '세계의 새해 광장', '왼쪽부터 붉은 문, 운세 틀, 얼음 성, 얼음 의자, 벚나무, 왈츠 정자, 포도 탁자')
rng = random.Random(8)

# ───────── 붉은 문 ─────────
D.group('gate', (0, 0, 0))
p = D.part('gate_post', 'Red posts', '#c9402c', made=PAINT).note('붉은 문의 둥근 기둥 둘: 위로 갈수록 가늘고 안쪽으로 살짝 기운다.')
for sx in (-1, 1): p.beam([sx * 1.62, 0, -0.4], [sx * 1.52, 0, 3.86], ngon(0.150, 12), up=(0, 1, 0))
p.box(-1.95, 1.95, -0.075, 0.075, 3.02, 3.26); p.box(-0.11, 0.11, -0.05, 0.05, 3.24, 3.80); D.put('gate_post')
p = D.part('gate_lintel', 'Red lintel', '#c9402c', made=PAINT).note('윗 가로대: 양 끝이 살짝 들린다.')
line = lambda half, z, up, k=8: [[-half + 2 * half * i / k, 0, z + up * abs(-1 + 2 * i / k) ** 2.4] for i in range(k + 1)]
p.sweep(line(1.98, 3.90, 0.10), [[-0.115, -0.11], [0.115, -0.11], [0.125, 0.11], [-0.125, 0.11]]); D.put('gate_lintel')
p = D.part('gate_cap', 'Dark roof beam', '#2e2b2c', made=PAINT).note('맨 위의 검은 지붕대.')
p.sweep(line(2.10, 4.09, 0.15), [[-0.17, -0.08], [0.17, -0.08], [0.21, 0.03], [0.0, 0.13], [-0.21, 0.03]]); D.put('gate_cap')
p = D.part('gate_foot', 'Dark sleeves', '#2e2b2c', made=PAINT).note('기둥 아래의 검은 띠와 돌받침, 쐐기.')
for sx in (-1, 1): p.lathe([(0.180, 0.10), (0.172, 0.46)], 12, at=(sx * 1.604, 0, 0))
for sx in (-1, 1):
    for dx in (-0.20, 0.20): x = sx * 1.542 + dx; p.box(x - 0.035, x + 0.035, -0.045, 0.045, 3.255, 3.305)
D.put('gate_foot')
p = D.part('gate_stone', 'Post stones', '#a49c92', STONE, 'carve').note('기둥 받침돌.')
for sx in (-1, 1): p.lathe([(0.30, -0.4), (0.30, 0.07), (0.25, 0.12)], 10, at=(sx * 1.606, 0, 0))
D.put('gate_stone')
p = D.part('gate_plaque', 'Blank plaque', '#e2c27a', made=PAINT).note('글자 없는 금빛 판.'); p.box(-0.155, 0.155, -0.085, -0.045, 3.31, 3.74, chamfer=0.012, edges='front'); D.put('gate_plaque')
p = D.part('gate_rope', 'Straw rope', '#d8bd84', '"Rice straw" (density: 200 kg/m3)', '"twisting"').note('새해에 매다는 굵은 짚 줄.')
p.sweep([[1.30 * (-1 + 2 * i / 8), -0.12, 2.98 - 0.20 * (1 - (-1 + 2 * i / 8) ** 2)] for i in range(9)], ngon(0.058, 7)); D.put('gate_rope')
p = D.part('gate_paper', 'Zigzag paper', '#fbf8f0', PAPER, 'cut then fold').note('줄에 매단 번개 모양으로 접은 흰 종이.')
z = 0
for (a, b) in ((0.0, 0.065), (-0.065, 0.0), (0.0, 0.065), (-0.065, 0.0)): p.prism([[a - 0.016, z], [b + 0.016, z], [b + 0.016, z - 0.115], [a - 0.016, z - 0.115]], 'xz', 0.005 * (1 if a < 0 else 0), 0.005); z -= 0.10
for x in (-0.80, -0.27, 0.27, 0.80): D.put('gate_paper', (x, -0.125, 2.98 - 0.20 * (1 - (x / 1.30) ** 2) - 0.03))

# ───────── 운세 틀 ─────────
D.group('rack', (4.2, 0, 0))
p = D.part('rack_frame', 'Fortune rack', '#8a5d3a').note('운세 종이를 묶는 나무 틀: 기둥 둘, 가로줄 다섯, 작은 지붕.')
for x in (-0.72, 0.42): p.box(x - 0.045, x + 0.045, -0.045, 0.045, -0.35, 1.52)
p.box(-0.80, 0.50, -0.035, 0.035, 0.42, 0.50); p.box(-0.84, 0.54, -0.04, 0.04, 1.44, 1.52)
p.prism([[-0.22, 1.50], [0.22, 1.50], [0.23, 1.53], [0.0, 1.67], [-0.23, 1.53]], 'yz', -0.92, 1.54); D.put('rack_frame')
p = D.part('rack_wire', 'Rack lines', '#c8b48a', '"Hemp" (density: 700 kg/m3)', '"twisting"').note('종이를 묶는 줄.')
for i in range(5): z = 0.62 + 0.175 * i; p.beam([-0.69, 0, z], [0.39, 0, z], ngon(0.008, 3), up=(0, 1, 0))
D.put('rack_wire')
p = D.part('fortune', 'Folded fortune paper', '#fbf7ec', PAPER, 'fold').note('묶어 둔 운세 종이: 길게 접어 줄에 한 번 감아 늘어뜨렸다.')
p.prism([[-0.016, 0.014], [0.016, 0.014], [0.030, -0.120], [0.001, -0.126], [-0.004, -0.042], [-0.036, -0.074]], 'xz', 0.010, 0.0012)
q = D.part('fortune_knot', 'Paper knot', '#ffffff', PAPER, 'fold').note('매듭.'); q.prism([[-0.017, -0.018], [0.017, -0.018], [0.0, 0.020]], 'yz', -0.020, 0.040)
for i in range(5):
    z = 0.62 + 0.175 * i; x = -0.655 + rng.uniform(0, 0.02)
    while x < 0.37:
        if rng.random() < 0.90:
            t = rng.uniform(-0.10, 0.10); D.put('fortune', (x, rng.uniform(-0.004, 0.004), z), norm((t, 0, 1)), norm((1, 0, -t)), mirror='yz' if False else 'none'); D.put('fortune_knot', (x, 0, z))
        x += rng.uniform(0.070, 0.086)
p = D.part('fortune_box', 'Drawer cabinet', '#a3442f', made=PAINT).note('운세 서랍장: 붉은 칠 상자와 다리.')
p.box(0.66, 1.18, -0.17, 0.17, 0.42, 1.02); p.box(0.64, 1.20, -0.19, 0.19, 1.02, 1.055, chamfer=0.008)
for x in (0.70, 1.14):
    for y in (-0.13, 0.13): p.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, -0.3, 0.43)
D.put('fortune_box')
p = D.part('drawer', 'Drawer', '#d9b27c').note('작은 서랍: 놋 손잡이가 있다.'); p.box(-0.074, 0.074, -0.012, 0.0, -0.047, 0.047)
q = D.part('knob', 'Drawer knob', '#c79a4e', '"Brass" (density: 8500 kg/m3)', 'turn').note('서랍 손잡이.'); q.prism(ngon(0.010, 4), 'xz', 0.011, 0.012)
for i in range(3):
    for j in range(5): at = (0.758 + 0.162 * i, -0.17, 0.490 + 0.112 * j); D.put('drawer', at); D.put('knob', at)
p = D.part('stick_box', 'Fortune stick box', '#8a5d3a').note('흔들어 막대를 뽑는 여섯 모 통.'); p.lathe([(0.055, 0), (0.055, 0.17)], 6); p.lathe([(0.061, 0.150), (0.061, 0.172)], 6); D.put('stick_box', (0.80, 0.0, 1.055))

# ───────── 얼음 성 ─────────
D.group('palace', (13.0, 0, 0))
W, H, DEP = 2.55, 5.1, 2.7; AW, AH = 1.35, 2.35
arch = [[-AW, -0.4], [-AW, AH]] + [[-AW * math.cos(math.pi * k / 10), AH + AW * math.sin(math.pi * k / 10)] for k in range(1, 10)] + [[AW, AH], [AW, -0.4]]
p = D.part('ice_core', 'Ice core', '#8fc3dc', ICE, 'cast').note('얼음 성의 속: 블록 사이 줄눈으로 비쳐 보이는 짙은 얼음. 가운데 아치로 지나간다.')
p.prism([[-W, -0.4], [W, -0.4], [W, H], [-W, H]], 'xz', -DEP, 2 * DEP, holes=f'polygon({pts(arch)})')
for sx in (-1, 1): p.box(min(sx * 2.5, sx * 4.7), max(sx * 2.5, sx * 4.7), -2.0, 2.0, -0.4, 3.55)
D.put('ice_core')
def drum(name, r, h, title):
    q = D.part(name, title, '#8fc3dc', ICE, 'cast').note('탑의 속: 여덟 모.'); q.prism(ngon(r, 8, math.pi / 8), 'xy', -0.4, h + 0.4); return q
RF, RB, HF, HB = 1.30, 1.20, 6.0, 4.5
drum('tower_front', RF, HF, 'Front tower core'); drum('tower_back', RB, HB, 'Back tower core')
TF, TB = (4.05, -2.05), (4.12, 2.12)
for sx in (-1, 1): D.put('tower_front', (sx * TF[0], TF[1], 0)); D.put('tower_back', (sx * TB[0], TB[1], 0))
def block(name, w, h, t=0.075):
    """바깥에 붙는 얼음 블록: 앞면이 살짝 좁아 모서리가 빛난다. 뒷면이 원점, 앞이 -Y."""
    q = D.part(name, 'Ice block', '#cfe8f3', ICE, 'cast then cut').note('얼음 블록: 모서리를 비스듬히 깎았다.')
    q.raw(f'  sketch back on xz(-5 mm) {{ outline = rect({mm_(w)}, {mm_(h)}) }}\n  sketch face on xz({mm_(t)}) {{ outline = rect({mm_(w - 0.075)}, {mm_(h - 0.075)}) }}\n  body = loft([back, face])')
mm_ = lambda v: f'{v * 1000:.2f} mm'
BH = 0.51; G = 0.022
block('block_long', 1.02 - G, BH - G); block('block_half', 0.51 - G, BH - G); block('block_3q', 0.765 - G, BH - G)
facet_f = 2 * RF * math.sin(math.pi / 8); facet_b = 2 * RB * math.sin(math.pi / 8)
block('block_front', facet_f - G, BH * 1.0 - G); block('block_back', facet_b - G, BH - G); block('block_front_half', facet_f / 2 - G, BH - G); block('block_back_half', facet_b / 2 - G, BH - G)
def wall(x0, x1, z0, z1, place, skip=None):
    """한 줄씩 엇갈리게 블록을 붙인다."""
    row = 0; z = z0 + BH / 2
    while z < z1:
        x = x0; first = row % 2
        while x < x1 - 0.05:
            w = 0.51 if first else 1.02; first = 0
            if x + w > x1 + 0.02: w = 0.51
            if x + w > x1 + 0.02: break
            name = 'block_half' if w < 0.6 else 'block_long'
            c = x + w / 2
            if skip and skip(c, w, z):
                if w > 0.6:
                    for cc in (c - 0.255, c + 0.255):
                        if not skip(cc, 0.51, z): place('block_half', cc, z)
            else: place(name, c, z)
            x += w
        z += BH; row += 1
def in_arch(c, w, z):
    """아치와 겹치는 블록은 뺀다."""
    zz = z + BH / 2 - 0.02 if False else z - BH / 2 + 0.02
    m_ = AW + 0.20; lo = max(0.0, abs(c) - w / 2 + 0.02)
    if zz < AH: return lo < m_
    return (zz - AH) ** 2 + lo ** 2 < m_ ** 2
wall(-W, W, 0.0, H, lambda n_, c, z: D.put(n_, (c, -DEP, z)), in_arch)
wall(-W, W, 0.0, H, lambda n_, c, z: D.put(n_, (c, DEP, z), (0, 0, 1), (-1, 0, 0)), in_arch)
for sx in (-1, 1):
    wall(-1.02, 1.02, 0.0, 3.55, lambda n_, c, z: D.put(n_, (sx * 4.7, c, z), (0, 0, 1), (0, sx, 0)))
    wall(-2.04, 2.04, 3.57, H, lambda n_, c, z: D.put(n_, (sx * W, c, z), (0, 0, 1), (0, sx, 0)))
def tower(cx, cy, r, h, full, half, hide):
    ap = r * math.cos(math.pi / 8)
    for k in range(8):
        a = math.pi / 4 * k
        for i in range(int(h / BH + 0.3)):
            z = BH * (i + 0.5)
            if hide(k, z): continue
            x, y = cx + ap * math.cos(a), cy + ap * math.sin(a); xa = (-math.sin(a), math.cos(a), 0)
            if (i + k) % 2: D.put(full, (x, y, z), (0, 0, 1), xa)
            else:
                f = facet_f if full == 'block_front' else facet_b
                for u in (-f / 4, f / 4): D.put(half, (x + xa[0] * u, y + xa[1] * u, z), (0, 0, 1), xa)
for sx in (-1, 1):
    inner = (4,) if sx > 0 else (0,)
    tower(sx * TF[0], TF[1], RF, HF, 'block_front', 'block_front_half', lambda k, z: (k == 2 and z < 3.5) or ((k * 45) % 360 == (180 if sx > 0 else 0) and z < 5.0) or (k == (3 if sx > 0 else 1) and z < 3.5))
    tower(sx * TB[0], TB[1], RB, HB, 'block_back', 'block_back_half', lambda k, z: (k == 6 and z < 3.5) or ((k * 45) % 360 == (180 if sx > 0 else 0) and z < 4.6) or (k == (5 if sx > 0 else 7) and z < 3.5))
# 아치 돌
p = D.part('arch_stone', 'Arch stones', '#e2f3fa', ICE, 'cast then cut').note('아치를 두른 쐐기 모양 얼음.')
for k in range(9):
    a0, a1 = math.pi * k / 9 + 0.012, math.pi * (k + 1) / 9 - 0.012; r0, r1 = AW - 0.02, AW + (0.44 if k != 4 else 0.62)
    p.prism([[r0 * math.cos(a0), AH + r0 * math.sin(a0)], [r1 * math.cos(a0), AH + r1 * math.sin(a0)], [r1 * math.cos(a1), AH + r1 * math.sin(a1)], [r0 * math.cos(a1), AH + r0 * math.sin(a1)]], 'xz', DEP - 0.02, 0.15)
for sx in (-1, 1):
    for i in range(4): z0 = 0.59 * i + 0.01; p.box(min(sx * (AW - 0.02), sx * (AW + 0.44)), max(sx * (AW - 0.02), sx * (AW + 0.44)), -DEP - 0.13, -DEP + 0.02, z0, z0 + 0.565)
D.put('arch_stone'); D.turn('arch_stone', deg=180)
# 흉벽
p = D.part('merlon', 'Ice merlon', '#dff1f9', ICE, 'cast then cut').note('성벽 위의 네모난 얼음.'); p.raw('  sketch low on xy(-20 mm) { outline = rect(420 mm, 300 mm) }\n  sketch mid on xy(400 mm) { outline = rect(420 mm, 300 mm) }\n  sketch top on xy(450 mm) { outline = rect(330 mm, 210 mm) }\n  body = loft([low, mid])\n  bevel = loft([mid, top])')
p = D.part('parapet', 'Parapet ledge', '#e6f5fb', ICE, 'cast').note('흉벽 아래의 턱.')
p.box(-W - 0.16, W + 0.16, -DEP - 0.16, DEP + 0.16, H - 0.02, H + 0.16, chamfer=0.04); D.put('parapet')
for sy in (-1, 1):
    for i in range(6): D.put('merlon', (-2.30 + 0.92 * i, sy * (DEP - 0.02), H + 0.16))
for sx in (-1, 1):
    for i in range(4): D.put('merlon', (sx * (W - 0.02), -1.56 + 1.04 * i, H + 0.16), (0, 0, 1), (0, 1, 0))
def crown(name, r, h, tip, title):
    q = D.part(name, title, '#e6f5fb', ICE, 'cast then cut').note('탑 위의 턱과 뾰족한 얼음 지붕.'); s8 = math.pi / 8
    q.lathe([(r * 1.02, h - 0.10), (r * 1.17, h + 0.06), (r * 1.17, h + 0.22)], 8, start=s8); q.lathe([(r * 1.02, h + 0.20), (r * 0.62, h + (tip - h) * 0.42), (0.10, tip - 0.10), (0.02, tip)], 8, start=s8)
crown('crown_front', RF + 0.05, HF, 8.5, 'Front tower roof'); crown('crown_back', RB + 0.05, HB, 6.3, 'Back tower roof')
p = D.part('tower_glow', 'Tower window', '#cfeaff', ICE, 'cast').note('탑의 작은 창: 밤에 은은히 빛난다.')
p.prism([[-0.17, -0.42], [0.17, -0.42], [0.17, 0.18], [0.12, 0.32], [0.0, 0.42], [-0.12, 0.32], [-0.17, 0.18]], 'xz', 0.06, 0.03)
q = D.part('tower_frame', 'Window frame', '#f0fafe', ICE, 'cast then cut').note('창틀.'); o = [[-0.17, -0.42], [0.17, -0.42], [0.17, 0.18], [0.12, 0.32], [0.0, 0.42], [-0.12, 0.32], [-0.17, 0.18]]
q.prism([[a * 1.45, b * 1.2] for a, b in o], 'xz', 0.05, 0.075, holes=f'polygon({pts(o)})')
for sx in (-1, 1):
    for c, r, z in ((TF, RF, 4.75), (TB, RB, 3.35)):
        ap = r * math.cos(math.pi / 8); s = -1 if c is TF else 1
        for name in ('tower_glow', 'tower_frame'): D.put(name, (sx * c[0], c[1] + s * ap, z), (0, 0, 1), (-s, 0, 0))
for sx in (-1, 1): D.put('crown_front', (sx * TF[0], TF[1], 0)); D.put('crown_back', (sx * TB[0], TB[1], 0))
p = D.part('year', 'Year sign 2027', '#f7fdff', ICE, 'cast then cut').note('아치 위에 얼음으로 새긴 숫자 2027.')
p.raw(f'  sketch digits on xz({mm_(DEP + 0.05)}) {{ digits = text("2027", height: 560 mm, font: bold, at: [0, 4330 mm], align: center) }}\n  relief = extrude(digits, 110 mm)'); D.put('year')
p = D.part('snow_drift', 'Snow at the foot', '#f3f6fa', '"Snow" (density: 300 kg/m3)', '"snowfall"').note('성 밑에 쌓인 눈.')
for sx in (-1, 1): p.lathe([(1.58, -0.2), (1.50, 0.05), (1.34, 0.14)], 11, at=(sx * TF[0], TF[1], 0), start=0.3); p.lathe([(1.46, -0.2), (1.38, 0.05), (1.24, 0.13)], 11, at=(sx * TB[0], TB[1], 0), start=0.1)
D.put('snow_drift')

# ───────── 얼음 의자 ─────────
D.group('seat', (20.5, 0, 0))
p = D.part('ice_seat', 'Ice seat', '#c4e2ef', ICE, 'cast then cut').note('얼음 의자: 둘이 앉는 얼음 덩어리 둘. 모서리를 둥글렸다.')
p.box(-0.62, -0.008, -0.27, 0.27, -0.12, 0.40, chamfer=0.035); p.box(0.008, 0.62, -0.27, 0.27, -0.12, 0.40, chamfer=0.035); D.put('ice_seat')
p = D.part('seat_throw', 'Wool throw', '#e9dcc4', '"Wool" (density: 250 kg/m3)', '"weaving"').note('앉는 자리에 덮은 양털 담요: 앞으로 조금 늘어진다.')
p.prism([[-0.300, 0.21], [-0.288, 0.21], [-0.284, 0.385], [-0.255, 0.412], [0.18, 0.412], [0.18, 0.428], [-0.262, 0.428], [-0.298, 0.395]], 'yz', -0.52, 1.04); D.put('seat_throw')
p = D.part('throw_band', 'Throw stripes', '#b9483c', '"Wool" (density: 250 kg/m3)', '"weaving"').note('담요의 붉은 줄무늬.')
for x in (-0.44, -0.38, 0.36, 0.42): p.prism([[-0.3015, 0.215], [-0.290, 0.215], [-0.286, 0.386], [-0.256, 0.414], [0.177, 0.414], [0.177, 0.4295], [-0.262, 0.4295], [-0.2995, 0.395]], 'yz', x, 0.022)
D.put('throw_band')

# ───────── 벚나무 ─────────
D.group('tree', (25.0, 0, 0))
r3 = random.Random(27)
limbs, twigs, tips = [], [], []
def grow(a, az, el, length, bend, k=4):
    """가지 하나의 점들. 처음에는 눕고 끝으로 갈수록 위로 휜다."""
    out = [a]; e = el; z_ = az
    for i in range(k):
        s = length / k; e += bend / k; z_ += r3.uniform(-0.16, 0.16)
        q = out[-1]; out.append((q[0] + s * math.cos(e) * math.cos(z_), q[1] + s * math.cos(e) * math.sin(z_), q[2] + s * math.sin(e)))
    return out
def at_(path, t):
    f = t * (len(path) - 1); i = min(int(f), len(path) - 2); u = f - i; return tuple(lerp(path[i][j], path[i + 1][j], u) for j in range(3))
trunk = [(0.0, 0.0, -0.42), (0.02, 0.01, 0.10), (0.13, -0.04, 0.60), (0.03, 0.02, 1.10), (-0.10, 0.04, 1.42)]
limbs.append((trunk, [0.50, 0.38, 0.30, 0.285, 0.25]))
for k in range(5):
    z_ = trunk[4] if k < 3 else trunk[3]; az = 0.35 + 2 * math.pi * k / 5 + r3.uniform(-0.15, 0.15)
    L1 = grow(z_, az, 0.34 + 0.20 * (k % 2), 1.95 + 0.15 * (k % 3), 0.28); limbs.append((L1, [0.215, 0.175, 0.140, 0.108, 0.075]))
    for j in range(4):
        t = (0.42, 0.62, 0.80, 1.0)[j]; b = at_(L1, t); a2 = az + (-1, 1, -0.6, 0.35)[j] * r3.uniform(0.65, 0.95)
        L2 = grow(b, a2, 0.30 + r3.uniform(0, 0.55), (1.30, 1.25, 1.05, 0.95)[j] * r3.uniform(0.9, 1.1), 0.35, 3); limbs.append((L2, [0.095, 0.074, 0.055, 0.036])); tips.append(L2[-1])
        if j != 2: 
            c = at_(L2, 0.55); L3 = grow(c, a2 + (0.8 if j % 2 else -0.8), 0.25 + r3.uniform(0, 0.75), 0.78 * r3.uniform(0.85, 1.15), 0.4, 2); twigs.append((L3, 0.026)); tips.append(L3[-1])
lead = grow(trunk[4], 1.9, 1.12, 1.80, 0.12); limbs.append((lead, [0.22, 0.17, 0.125, 0.09, 0.058])); tips.append(lead[-1])
for j in range(4):
    b = at_(lead, 0.35 + 0.18 * j); L2 = grow(b, 1.7 * j + 0.6, 0.40, 1.25 - 0.14 * j, 0.45, 3); limbs.append((L2, [0.075, 0.058, 0.045, 0.032])); tips.append(L2[-1])
top = max(max(q[2] for q in path) for path, _ in limbs + twigs) + 0.02; K = 4.5 / top
sc = lambda q: (q[0] * (0.97), q[1] * 0.97, q[2] * K if q[2] > 0 else q[2])
P3 = lambda q: '[' + ', '.join(f'{v * 1000:.0f} mm' for v in q) + ']'
p = D.part('tree_wood', 'Cherry tree trunk', '#5b4238', '"Cherry wood" (density: 620 kg/m3)', '"growing"').note('벚나무 줄기와 굵은 가지: 하나로 녹아 이어진다. 꽃은 게임에서 그린다.')
items = [f'limb([{", ".join(P3(sc(q)) for q in path)}], d: [{", ".join(f"{v * 1000:.0f} mm" for v in d)}], blend: {max(24, d[0] * 500):.0f} mm)' for path, d in limbs]
items += [f'limb([{P3((0.02, 0.0, 0.16))}, {P3((0.26 * math.cos(a), 0.26 * math.sin(a), 0.02))}, {P3((0.50 * math.cos(a + 0.2), 0.50 * math.sin(a + 0.2), -0.12))}], d: [210 mm, 140 mm, 90 mm], blend: 90 mm)' for a in (0.4, 1.7, 2.9, 4.1, 5.3)]
p.raw('  wood = sculpt([\n    ' + ',\n    '.join(items) + '\n  ], blend: 40 mm, detail: 17 mm)'); D.put('tree_wood')
p = D.part('tree_twig', 'Cherry twigs', '#6a4c40', '"Cherry wood" (density: 620 kg/m3)', '"growing"').note('잔가지.')
for path, d in twigs: a, b, c = (sc(q) for q in path); p.sweep([a, b, c], ngon(d / 2, 4))
D.put('tree_twig')
json.dump(dict(about='벚나무 가지 끝(glTF 좌표, m, blossom-tree 기준)', tips=[[round(sc(q)[0], 3), round(sc(q)[2], 3), round(-sc(q)[1], 3)] for q in tips]), open('/root/work/models/blossom.json', 'w'), ensure_ascii=False, indent=0)

# ───────── 왈츠 정자 ─────────
D.group('gazebo', (32.0, 0, 0))
p = D.part('gz_floor', 'Gazebo floor', '#e9e4da', STONE, 'carve').note('정자 바닥: 둥근 흰 돌 단과 낮은 계단.')
p.lathe([(3.25, -0.4), (3.25, 0.115), (3.225, 0.135)], 32); p.lathe([(2.95, 0.12), (2.95, 0.232), (2.925, 0.25)], 32); D.put('gz_floor')
p = D.part('gz_inlay', 'Floor pattern', '#c9b79a', STONE, 'carve').note('바닥 무늬: 둥근 띠와 여덟 갈래 별.')
star = [[(1.55 if k % 2 == 0 else 0.62) * math.cos(math.pi * k / 8 + math.pi / 2), (1.55 if k % 2 == 0 else 0.62) * math.sin(math.pi * k / 8 + math.pi / 2)] for k in range(16)]
p.prism(star, 'xy', 0.246, 0.0075); p.prism(f'polygon({pts(ngon(1.95, 32))})', 'xy', 0.246, 0.0075, holes=f'polygon({pts(ngon(1.78, 32))})'); D.put('gz_inlay')
p = D.part('gz_column', 'Gazebo column', '#f6f2ea', STONE, 'carve').note('흰 기둥: 받침, 배가 살짝 부른 몸, 둥근 머리.')
p.box(-0.19, 0.19, -0.19, 0.19, 0.24, 0.33); p.lathe([(0.175, 0.32), (0.175, 0.38), (0.135, 0.42), (0.128, 1.40), (0.108, 2.72), (0.145, 2.77), (0.145, 2.80), (0.175, 2.86)], 12); p.box(-0.18, 0.18, -0.18, 0.18, 2.86, 2.94)
CR = 2.62
for k in range(8): a = math.radians(22.5 + 45 * k); D.turn('gz_column', (CR * math.cos(a), CR * math.sin(a), 0), math.degrees(a))
p = D.part('gz_beam', 'Ring beam', '#f3eee4', STONE, 'carve').note('기둥 위를 두른 둥근 들보와 처마 돌림띠.')
def tier(r0, r1, z0, z1): p.prism(f'polygon({pts(ngon(r1, 32))})', 'xy', z0, z1 - z0, holes=f'polygon({pts(ngon(r0, 32))})')
tier(2.44, 2.80, 2.92, 3.16); tier(2.44, 2.86, 3.16, 3.22); tier(2.44, 3.05, 3.30, 3.37); tier(2.44, 2.94, 3.22, 3.30); D.put('gz_beam')
p = D.part('gz_dome', 'Low dome', '#e4e7ea', '"Copper" (density: 8900 kg/m3)', 'spin then coat').note('낮은 돔 지붕과 꼭지.')
prof = [(2.90, 3.36), (2.72, 3.62), (2.30, 3.94), (1.65, 4.22), (0.85, 4.41), (0.22, 4.47)]
p.lathe(prof, 32); p.lathe([(0.22, 4.44), (0.24, 4.54), (0.13, 4.60), (0.16, 4.70), (0.09, 4.80), (0.015, 5.00)], 10); D.put('gz_dome')
p = D.part('gz_ceiling', 'Dome ceiling', '#a9c3d6', '"Lime plaster" (density: 1600 kg/m3)', 'cast as "Plastering"').note('돔 안쪽: 새벽하늘 빛 천장.')
def skinny(prof2, sides, thick):
    q = [[(r * math.cos(2 * math.pi * k / sides), r * math.sin(2 * math.pi * k / sides), z) for k in range(sides)] for r, z in prof2]; return q
p.raw('  sketch lid on xy(3290 mm) { outline = ' + f'polygon({pts(ngon(2.46, 32))})' + ' }\n  slab_ = extrude(lid, 1000 mm)')
p.bowl([(2.42, 3.28), (2.20, 3.62), (1.60, 3.94), (0.80, 4.13), (0.12, 4.17)][:5], 32); D.put('gz_ceiling')
p = D.part('gz_rib', 'Dome rib', '#d9b566', '"Brass" (density: 8500 kg/m3)', 'bend').note('돔을 따라 내려오는 금빛 살.')
p.sweep([[r + 0.012, 0, z + 0.012] for r, z in prof], [[-0.028, -0.02], [0.028, -0.02], [0.016, 0.022], [-0.016, 0.022]])
for k in range(8): D.turn('gz_rib', deg=22.5 + 45 * k)
p = D.part('gz_rail', 'Balustrade', '#f3eee4', STONE, 'carve').note('낮은 난간: 앞뒤 두 칸은 비워 드나든다.')
half = CR * math.sin(math.radians(22.5)) - 0.17; ap = CR * math.cos(math.radians(22.5))
p.box(-half, half, ap - 0.055, ap + 0.055, 0.24, 0.33); p.box(-half, half, ap - 0.065, ap + 0.065, 0.80, 0.87)
for i in range(6): x = -half + (2 * half) * (i + 0.5) / 6; p.lathe([(0.030, 0.32), (0.050, 0.45), (0.026, 0.66), (0.036, 0.81)], 6, at=(x, ap, 0))
for k in range(8):
    if k not in (0, 4): D.turn('gz_rail', deg=45 * k)
p = D.part('gz_bulb', 'String bulb', '#ffe2a4', '"Glass" (density: 2500 kg/m3)', 'mold').note('전구: 밤에 빛난다.'); p.lathe([(0.016, 0.004), (0.032, -0.036), (0.010, -0.074)], 6)
p = D.part('gz_wire', 'Light wire', '#3a3a3d', '"Rubber" (density: 1100 kg/m3)', 'mold').note('기둥 사이에 늘어진 전선.')
R0 = 2.58; pA, pB = (R0 * math.sin(math.radians(-22.5)), R0 * math.cos(math.radians(22.5))), (R0 * math.sin(math.radians(22.5)), R0 * math.cos(math.radians(22.5)))
S_ = lambda t: [lerp(pA[0], pB[0], t), lerp(pA[1], pB[1], t), 2.88 - 0.30 * (1 - (2 * t - 1) ** 2)]
p.sweep([S_(i / 6) for i in range(7)], [[-0.006, -0.005], [0.006, -0.005], [0, 0.007]], up=(0, 0, 1))
for k in range(8):
    a = math.radians(45 * k); D.turn('gz_wire', deg=45 * k)
    for i in range(6): q = S_((i + 0.5) / 6); D.put('gz_bulb', (q[0] * math.cos(a) - q[1] * math.sin(a), q[0] * math.sin(a) + q[1] * math.cos(a), q[2]))
for k in range(8):
    a = math.radians(22.5 + 45 * k)
    for r, z in ((2.60, 3.70), (2.02, 4.06), (1.25, 4.315)): D.put('gz_bulb', ((r + 0.012) * math.cos(a), (r + 0.012) * math.sin(a), z + 0.034), (0, 0, -1), (1, 0, 0))

# ───────── 포도 탁자 ─────────
D.group('table', (38.0, 0, 0))
p = D.part('st_foot', 'Table stand', '#c8a253', '"Brass" (density: 8500 kg/m3)', 'turn').note('스탠딩 테이블의 놋 기둥과 받침.'); p.lathe([(0.24, -0.02), (0.24, 0.02), (0.08, 0.05), (0.030, 0.10), (0.030, 0.80)], 12); D.put('st_foot')
p = D.part('st_top', 'Table top', '#8a5d3a').note('둥근 상판.'); p.lathe([(0.375, 0.800), (0.375, 0.830)], 24); D.put('st_top')
p = D.part('st_cloth', 'Table cloth', '#f5f0e6', '"Linen" (density: 600 kg/m3)', 'cut then sew').note('흰 식탁보: 가장자리가 물결처럼 늘어진다.')
N_ = 32; up_ = lambda r, w, z: '[' + ', '.join(P3(((r + (w if k % 4 == 0 else (-w if k % 4 == 2 else 0))) * math.cos(2 * math.pi * k / N_), (r + (w if k % 4 == 0 else (-w if k % 4 == 2 else 0))) * math.sin(2 * math.pi * k / N_), z)) for k in range(N_)) + ']'
ring2 = lambda r, w: [[(r + (w if k % 4 == 0 else (-w if k % 4 == 2 else 0))) * math.cos(2 * math.pi * k / N_), (r + (w if k % 4 == 0 else (-w if k % 4 == 2 else 0))) * math.sin(2 * math.pi * k / N_)] for k in range(N_)]
for i, (r, w, z) in enumerate(((0.405, 0.020, 0.590), (0.390, 0.010, 0.720), (0.384, 0.0, 0.825), (0.372, 0.0, 0.840))): p.raw(f'  sketch cloth{i} on xy({mm_(z)}) {{ outline = polygon({pts(ring2(r, w))}) }}')
for i in range(3): p.raw(f'  drape{i} = loft([cloth{i}, cloth{i + 1}])')
D.put('st_cloth')
T = 0.840
p = D.part('st_plate', 'Grape plate', '#eef0ee', CHINA, 'mold then "firing"').note('포도 접시.'); p.lathe([(0.050, 0), (0.088, 0.010), (0.092, 0.015)], 16); p.bowl([(0.056, 0.006), (0.087, 0.017)], 16)
p = D.part('grape', 'Grape', '#8fae4a', '"Fruit" (density: 1000 kg/m3)', '"growing"').note('포도알: 접시마다 열두 알. 새해 자정에 하나씩 먹는다.'); p.lathe([(0.0112, 0.0), (0.0156, 0.012), (0.0085, 0.0265)], 6)
for cx, cy in ((-0.185, -0.10), (0.185, -0.10)):
    D.put('st_plate', (cx, cy, T))
    spots = [(0.030 * math.cos(1.047 * k), 0.030 * math.sin(1.047 * k), 0.007) for k in range(6)] + [(0.0, 0.0, 0.009)] + [(0.0565 * math.cos(2 * math.pi * k / 3 + 0.4), 0.0565 * math.sin(2 * math.pi * k / 3 + 0.4), 0.008) for k in range(3)] + [(0.017, 0.008, 0.030), (-0.016, -0.004, 0.030)]
    for x, y, z in spots: t = (rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 1); zz = norm(t); D.put('grape', (cx + x, cy + y, T + z), zz, norm(cross((0, 1, 0), zz)))
p = D.part('clock_body', 'Table clock', '#b9483c', '"Steel" (density: 7850 kg/m3)', 'stamp then coat').note('작은 탁상시계: 붉은 몸, 종 둘, 다리 둘.')
p.prism(ngon(0.085, 16), 'xz', -0.035, 0.058); D.put('clock_body', (0, 0.12, T + 0.115))
p = D.part('clock_trim', 'Clock metal', '#d3ab57', '"Brass" (density: 8500 kg/m3)', 'spin').note('놋 테와 종, 다리, 손잡이.')
p.prism(ngon(0.090, 16), 'xz', 0.020, 0.014, holes=f'polygon({pts(ngon(0.0755, 16))})')
for sx in (-1, 1):
    u = norm((sx * 0.62, 0, 0.78)); f = [c * 0.086 for c in u]
    nm = p.id('bell'); xa = norm(cross((0, 1, 0), u)); p.raw(f'  frame {nm} = place(origin: {pt(f)}, z: {unit(u)}, x: {unit(xa)})')
    for i, (r, z) in enumerate(((0.034, 0.008), (0.028, 0.026), (0.008, 0.036))): p.raw(f'  frame {nm}f{i} = place(origin: {pt(add(f, mul(u, z)))}, z: {unit(u)}, x: {unit(xa)})\n  sketch {nm}s{i} on {nm}f{i} {{ outline = polygon({pts(ngon(r, 8))}) }}')
    for i in range(2): p.raw(f'  {nm}b{i} = loft([{nm}s{i}, {nm}s{i + 1}])')
    p.beam([sx * 0.045, 0, -0.065], [sx * 0.068, 0, -0.115], ngon(0.007, 5), up=(0, 1, 0))
p.sweep([[-0.030, 0, 0.080], [-0.026, 0, 0.142], [0.026, 0, 0.142], [0.030, 0, 0.080]], ngon(0.005, 4), up=(0, 1, 0)); D.put('clock_trim', (0, 0.12, T + 0.115))
p = D.part('clock_face', 'Clock face', '#fbf6ea', PAPER, 'cut').note('시계 판: 숫자 없는 열두 눈금.'); p.prism(ngon(0.0745, 16), 'xz', 0.0225, 0.0075); D.put('clock_face', (0, 0.12, T + 0.115))
p = D.part('clock_hand', 'Clock hands', '#2f3440', '"Steel" (density: 7850 kg/m3)', 'cut').note('눈금과 바늘: 자정 5분 전.')
for k in range(12):
    a = 2 * math.pi * k / 12; r0, r1, w = (0.058, 0.070, 0.0022) if k % 3 else (0.053, 0.070, 0.0034); c, s = math.sin(a), math.cos(a)
    p.prism([[r0 * c - w * s, r0 * s + w * c], [r1 * c - w * s, r1 * s + w * c], [r1 * c + w * s, r1 * s - w * c], [r0 * c + w * s, r0 * s - w * c]], 'xz', 0.030, 0.0012)
for a, L, w, d in ((-0.0436, 0.036, 0.0034, 0.0313), (-0.5236, 0.056, 0.0024, 0.0326)):
    c, s = math.sin(a), math.cos(a); p.prism([[-0.008 * c - w * s, -0.008 * s + w * c], [L * c - w * 0.5 * s, L * s + w * 0.5 * c], [L * c + w * 0.5 * s, L * s - w * 0.5 * c], [-0.008 * c + w * s, -0.008 * s - w * c]], 'xz', d, 0.0012)
D.put('clock_hand', (0, 0.12, T + 0.115))
D.save(); print('limbs', len(limbs), 'twigs', len(twigs), 'tips', len(tips))
