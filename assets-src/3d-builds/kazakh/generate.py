"""카자흐스탄 알마티: 설산 산장, 유르트, 2인 의자 리프트."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'venice'))
from nationkit import *
D = Place(sys.argv[1], '알마티의 새해', '설산 산장, 유르트, 의자 리프트')
SNOW = '"Snow" (density: 200 kg/m3)'; FELT = '"Wool felt" (density: 300 kg/m3)'
def gild(name, title, note=None): return D.new(name, title, '#d3a648', BRASS, '"gilding"', note)

# ═════════ 산장 9 x 7 x 6, 앞 -Y ═════════
D.group('chalet')
b = D.new('kc_base', 'Stone base', '#8f8a82', STONE, '"stacking"', '돌을 쌓은 아래층과 앞 마루 받침.'); b.box(-3.6, 3.6, -2.4, 2.9, -0.4, 1.0); b.box(-4.0, 4.0, -3.6, -2.3, -0.4, 0.42); D.put('kc_base')
b = D.new('kc_wall', 'Timber walls', '#9a6a42', WOOD, 'saw', '통나무 널벽과 세모 박공.'); b.box(-3.5, 3.5, -2.3, 2.8, 0.95, 3.6); b.prism([[-3.5, 3.5], [3.5, 3.5], [0, 5.75]], 'xz', -2.8, 5.1); D.put('kc_wall')
b = D.new('kc_log', 'Log course', '#b07a4c', WOOD, 'turn', '벽에 가로로 쌓은 통나무 줄. 모서리에서 엇갈려 나온다.'); b.prism(ngon(0.135, 7), 'yz', -3.85, 7.7); c = D.new('kc_log_s', 'Side log course', '#a87246', WOOD, 'turn'); c.prism(ngon(0.135, 7), 'xz', -3.15, 5.8)
for i in range(3): D.put('kc_log', (0, -2.30, 1.10 + 0.25 * i)); 
for i in range(9): [D.put('kc_log_s', (s * 3.5, 0, 1.22 + 0.265 * i)) for s in (-1, 1)]
b = D.new('kc_beam', 'Roof timbers', '#6f4527', WOOD, 'saw', '박공 테, 도리, 받침대, 모서리 기둥.')
for y in (-3.55, 3.25): b.prism([[-4.72, 2.62], [-4.50, 2.52], [0, 5.62], [4.50, 2.52], [4.72, 2.62], [0, 5.95]], 'xz', -y - 0.06, 0.12)
for x, z in ((-3.4, 3.18), (3.4, 3.18), (-1.75, 4.30), (1.75, 4.30), (0, 5.45)): b.box(x - 0.10, x + 0.10, -3.5, 3.2, z, z + 0.20)
for x in (-3.42, 3.42): b.box(x - 0.13, x + 0.13, -2.44, -2.2, 0.95, 3.5)
D.put('kc_beam')
b = D.new('kc_roof', 'Roof boards', '#5f5147', WOOD, 'saw', '넓은 널 지붕.')
for s in (-1, 1): b.prism([[0, 5.88], [s * 4.80, 2.56], [s * 4.86, 2.66], [0, 6.00]][::-s], 'xz', -3.35, 7.05)
D.put('kc_roof')
b = D.new('kc_snow', 'Thick roof snow', '#f2f6fb', SNOW, '"falling"', '지붕에 두껍게 쌓인 눈. 처마에서 도톰하게 말린다.')
for s in (-1, 1): b.prism([[0, 5.96], [s * 4.80, 2.64], [s * 4.98, 2.66], [s * 5.00, 2.86], [s * 4.70, 3.08], [s * 2.6, 4.55], [0, 6.36]][::-s], 'xz', -3.28, 6.90)
D.put('kc_snow')
window(D, 'kc_big', 2.5, 1.75, 'flat', 0.12, 0.10, bars=(3, 1), sill=0.08, color='#6f4527', title='Panorama window', bar=0.05); window(D, 'kc_win', 0.85, 1.10, 'flat', 0.10, 0.08, bars=(1, 1), sill=0.06, color='#6f4527'); window(D, 'kc_door', 1.0, 2.05, 'flat', 0.12, 0.10, bars=(0, 0), door=True, color='#6f4527', title='Door'); plain(D, 'kc_side', 0.85, 1.10, 'flat', 0.10, color='#6f4527')
place(D, 'kc_big', (1.55, -2.40, 1.45), lit=True); place(D, 'kc_door', (-1.75, -2.42, 0.42), lit=False); place(D, 'kc_win', (0, -2.30, 4.02), lit=True); [place(D, 'kc_side', (s * 3.63, y, 1.75), s * 90, lit=y < 0) for s in (-1, 1) for y in (-0.9, 1.3)]; [place(D, 'kc_side', (x, 2.8, 1.7), 180) for x in (-1.8, 1.8)]
b = D.new('kc_tri', 'Gable window', '#ffd998', GLASS, 'cast', '박공 양옆의 세모 창.'); [b.prism([[s * 0.75, 3.95], [s * 2.35, 3.95], [s * 0.75, 4.95]][::s], 'xz', 2.30, 0.02) for s in (-1, 1)]; D.put('kc_tri'); c = D.new('kc_tri_f', 'Gable window frame', '#6f4527', WOOD, 'saw'); [c.prism([[s * 0.62, 3.86], [s * 2.66, 3.86], [s * 0.62, 5.13]][::s], 'xz', 2.30, 0.08, holes=poly([[s * 0.75, 3.95], [s * 2.35, 3.95], [s * 0.75, 4.95]][::s])) for s in (-1, 1)]; D.put('kc_tri_f')
b = D.new('kc_deck', 'Front deck', '#a77848', WOOD, 'saw', '앞 마루(높이 0.50)와 난간, 디딤판.'); [b.box(-4.0, 4.0, -3.62 + 0.24 * i, -3.62 + 0.24 * i + 0.225, 0.42, 0.50) for i in range(6)]
[b.box(-2.35, -1.15, -3.62 - 0.30 * (i + 1), -3.60, 0.0 if i else 0.0, 0.33 - 0.165 * i) for i in range(2)]; D.put('kc_deck')
c = D.new('kc_rail', 'Deck railing', '#8a5a38', WOOD, 'saw', '통나무 난간.')
for x0, x1 in ((-3.95, -2.45), (-1.05, 3.95)): c.box(x0, x1, -3.60, -3.52, 1.18, 1.27); c.box(x0, x1, -3.585, -3.535, 0.62, 0.68); m = max(2, round((x1 - x0) / 0.5)); [c.box(lerp(x0, x1, i / m) - 0.035, lerp(x0, x1, i / m) + 0.035, -3.595, -3.525, 0.45, 1.20) for i in range(m + 1)]
D.put('kc_rail')
b = D.new('kc_chim', 'Stone chimney', '#8f8a82', STONE, '"stacking"', '돌 굴뚝.'); b.box(-0.42, 0.42, -0.38, 0.38, 0, 2.7); b.box(-0.52, 0.52, -0.48, 0.48, 2.45, 2.72); D.put('kc_chim', (-2.0, 1.0, 4.2)); c = D.new('kc_chim_s', 'Chimney snow', '#f2f6fb', SNOW, '"falling"'); c.box(-0.50, 0.50, -0.46, 0.46, 2.70, 2.90); D.put('kc_chim_s', (-2.0, 1.0, 4.2))
b = D.new('kc_bench', 'Deck bench with fleece', '#a9794f', WOOD, 'saw', '마루의 긴 의자. 앉는 높이는 마루에서 0.42.'); b.box(-0.80, 0.80, -0.20, 0.22, 0.36, 0.42); [b.box(x - 0.05, x + 0.05, -0.17, 0.19, 0, 0.37) for x in (-0.65, 0.65)]; b.box(-0.80, 0.80, 0.18, 0.23, 0.42, 0.82); D.put('kc_bench', (1.55, -2.72, 0.50)); c = D.new('kc_fleece', 'White fleece', '#f3ecdf', FELT, '"felting"'); c.box(-0.72, 0.72, -0.23, 0.17, 0.415, 0.445); c.box(-0.72, 0.72, 0.15, 0.18, 0.43, 0.74); D.put('kc_fleece', (1.55, -2.72, 0.50))
b = D.new('kc_ski', 'Leaning skis', '#d9604a', WOOD, 'bend', '벽에 기대 세운 스키 한 켤레.'); [b.sweep([[x, 0, 0], [x, 0.16, 1.45], [x, 0.10, 1.62]], [[-0.045, -0.012], [0.045, -0.012], [0.045, 0.012], [-0.045, 0.012]], up=(0, 1, 0)) for x in (-0.07, 0.07)]; D.put('kc_ski', (-3.05, -2.66, 0.50))
tiny(D, 'kc_bulb', 0.055)
for s in (-1, 1): [D.put('kc_bulb', (s * (0.35 + 0.46 * i), -3.66, 5.55 - 0.690 * (0.35 + 0.46 * i))) for i in range(10)]
[D.put('kc_bulb', (-0.95 + 0.45 * i, -3.62, 1.12)) for i in range(11)]
b = D.new('kc_lamp', 'Lantern frame', '#2e3336', IRON, 'forge'); b.lathe([(0.12, 0.23), (0.02, 0.34)], 6); b.box(-0.015, 0.015, 0, 0.22, 0.28, 0.31); c = D.new('kc_lamp_g', 'Lantern light', '#ffe0a4', GLASS, 'mold'); c.lathe([(0.06, 0), (0.10, 0.05), (0.085, 0.24)], 6); [D.put(k, (x, -2.62, 2.05)) for k in ('kc_lamp', 'kc_lamp_g') for x in (-2.55, -0.85)]
s_ = D.new('kc_drift', 'Snow drifts', '#f2f6fb', SNOW, '"falling"'); [s_.prism([[-3.2, -0.1], [3.0, -0.1], [2.5, 0.35], [0.8, 0.62], [-1.6, 0.42]], 'yz', s * 4.0 - 0.5, 1.0) for s in (-1, 1)]; D.put('kc_drift')

# ═════════ 유르트: 지름 6, 앞 -Y 문 열림, 안에 들어갈 수 있음 ═════════
D.group('yurt', (14, 0, 0))
N = 20; R = 3.0; H = 1.95; TOP = 3.45; RT = 0.62
door = [0, N - 1]  # 앞 두 면이 문
def ringpts(r, z): return [[r * math.cos(-math.pi / 2 + 2 * math.pi * k / N), r * math.sin(-math.pi / 2 + 2 * math.pi * k / N)] for k in range(N)]
def panel(p, r, k, z0, z1, th=0.05, inset=0.0):
    """둘레 한 칸의 벽 판. 안팎 두 면을 가진 얇은 판이다."""
    a0, a1 = -math.pi / 2 + 2 * math.pi * k / N, -math.pi / 2 + 2 * math.pi * (k + 1) / N; q = lambda rr, a: [rr * math.cos(a), rr * math.sin(a)]; p.prism([q(r, a0), q(r, a1), q(r - th, a1), q(r - th, a0)][::1], 'xy', z0, z1 - z0)
b = D.new('yt_wall', 'Felt wall', '#f1e8d6', FELT, '"felting"', '흰 양털 펠트 벽. 앞 두 칸은 문이다.')
for k in range(N):
    if k not in door: panel(b, R, k, -0.2, H)
D.put('yt_wall')
b = D.new('yt_lintel', 'Wall over the door', '#f1e8d6', FELT, '"felting"'); [panel(b, R, k, 1.86, H) for k in door]; D.put('yt_lintel')
b = D.new('yt_roof', 'Felt roof', '#efe5d1', FELT, '"felting"', '둥글게 올라가는 펠트 지붕.')
prof = [(R + 0.10, H - 0.06), (R * 0.93, H + 0.42), (R * 0.66, H + 0.98), (RT, TOP)]; b.lathe(prof, N, start=-math.pi / 2); b.bowl([(R - 0.02, H - 0.08), (R * 0.93 - 0.08, H + 0.36), (R * 0.66 - 0.05, H + 0.92), (RT - 0.04, TOP + 0.02)], N, start=-math.pi / 2); D.put('yt_roof')
for tag, col, z0, z1, r in (('yt_band', '#a8322c', H - 0.42, H - 0.10, R + 0.02), ('yt_band_l', '#2f6f8f', 0.10, 0.28, R + 0.02)):
    b = D.new(tag, 'Woven band', col, CLOTH, '"weaving"', '둘레를 묶은 무늬 띠.'); [panel(b, r, k, z0, z1, 0.03) for k in range(N) if k not in door]; D.put(tag)
def horn(k): 
    """양 뿔처럼 둥글게 말린 전통 무늬를 단순하게 새로 그린 것."""
    return [[x * k, z * k] for x, z in ((0, -0.62), (0.20, -0.38), (0.09, -0.14), (0.42, -0.02), (0.64, 0.28), (0.50, 0.56), (0.24, 0.50), (0.22, 0.30), (0.38, 0.30), (0.30, 0.15), (0.10, 0.12), (0, 0.42), (-0.10, 0.12), (-0.30, 0.15), (-0.38, 0.30), (-0.22, 0.30), (-0.24, 0.50), (-0.50, 0.56), (-0.64, 0.28), (-0.42, -0.02), (-0.09, -0.14), (-0.20, -0.38))]
b = D.new('yt_horn', 'Ram horn ornament', '#f2d9a0', FELT, 'cut', '양 뿔 모양 무늬(붉은 띠 위).'); b.prism(horn(0.24), 'xz', 0, 0.012); c = D.new('yt_horn_b', 'Large felt ornament', '#a8322c', FELT, 'cut', '벽의 큰 무늬.'); c.prism(horn(0.62), 'xz', 0, 0.014); e = D.new('yt_horn_r', 'Roof ornament', '#2f6f8f', FELT, 'cut', '지붕 자락의 무늬.'); e.prism([[-0.44, 0.0], [0, -0.05], [0.44, 0.0], [0.26, 0.30], [0.10, 0.18], [0, 0.42], [-0.10, 0.18], [-0.26, 0.30]], 'xz', 0, 0.014)
apo = math.cos(math.pi / N)
for k in range(N):
    a = -math.pi / 2 + 2 * math.pi * (k + 0.5) / N; ca, sa = math.cos(a), math.sin(a); deg = math.degrees(a) + 90
    if k not in door: D.turn('yt_horn', ((R + 0.02) * apo * ca, (R + 0.02) * apo * sa, H - 0.27), deg); 
    if k not in door and k % 2 == 0: D.turn('yt_horn_b', (R * apo * ca, R * apo * sa, 0.86), deg)
    n_ = norm((0.48 * ca, 0.48 * sa, 0.31)); t_ = [-sa, ca, 0]; up_ = cross(n_, t_); q = [((R + 0.10) * apo - 0.05) * ca, ((R + 0.10) * apo - 0.05) * sa, H + 0.04]; D.put('yt_horn_r', add(q, mul(n_, 0.012)), up_, t_)
b = D.new('yt_ring', 'Crown ring', '#8f3a28', WOOD, 'bend', '꼭대기의 둥근 나무 테와 휜 살. 안에서도 보인다.'); b.prism(ngon(RT + 0.05, 16), 'xy', TOP - 0.08, 0.16, holes=poly(ngon(RT - 0.05, 16)))
for a in (0, math.pi / 2): 
    for o in (-0.13, 0.13): c_, s_ = math.cos(a), math.sin(a); b.sweep([[RT * -0.98 * c_ - o * s_, RT * -0.98 * s_ + o * c_, TOP + 0.02], [-0.3 * c_ - o * s_, -0.3 * s_ + o * c_, TOP + 0.17], [0.3 * c_ - o * s_, 0.3 * s_ + o * c_, TOP + 0.17], [RT * 0.98 * c_ - o * s_, RT * 0.98 * s_ + o * c_, TOP + 0.02]], [[-0.02, -0.018], [0.02, -0.018], [0.02, 0.018], [-0.02, 0.018]])
D.put('yt_ring')
b = D.new('yt_pole', 'Roof poles', '#a8412f', WOOD, 'bend', '안쪽의 붉은 서까래.')
b.sweep([[R * 0.945, 0, H - 0.02], [R * 0.89, 0, H + 0.32], [R * 0.63, 0, H + 0.87], [RT, 0, TOP - 0.05]], [[-0.022, -0.02], [0.022, -0.02], [0.022, 0.012], [-0.022, 0.012]]); [D.turn('yt_pole', (0, 0, 0), 360 / N * (k + 0.5) - 90) for k in range(N)]
b = D.new('yt_lat', 'Wall lattice', '#a8412f', WOOD, 'saw', '안쪽 벽의 마름모 나무 살(케레게).'); W_ = 2 * (R - 0.05) * math.sin(math.pi / N) 
for s in (-1, 1):
    for j in range(3): z = 0.05 + 0.62 * j; b.prism([[-W_ / 2, z if s > 0 else z + 0.62], [-W_ / 2, (z if s > 0 else z + 0.62) + 0.045], [W_ / 2, (z + 0.62 if s > 0 else z) + 0.045], [W_ / 2, z + 0.62 if s > 0 else z]][::-1], 'xz', 0.0, 0.012 + 0.004 * s)
for k in range(N):
    if k in door: continue
    a = -math.pi / 2 + 2 * math.pi * (k + 0.5) / N; r = (R - 0.05) * apo - 0.005; D.turn('yt_lat', (r * math.cos(a), r * math.sin(a), 0), math.degrees(a) - 90)
# 문틀과 활짝 열린 문
half = R * math.sin(2 * math.pi / N); yd = -R * math.cos(2 * math.pi / N)
b = D.new('yt_frame', 'Door frame', '#7f2f22', WOOD, 'carve', '문틀: 안 폭 1.5, 높이 1.86.'); [b.box(*sorted((s * (half - 0.09), s * (half + 0.10))), yd - 0.22, yd + 0.10, -0.2, 1.98) for s in (-1, 1)]; b.box(-half - 0.10, half + 0.10, yd - 0.24, yd + 0.10, 1.86, 2.04); b.box(-half, half, yd - 0.20, yd + 0.08, -0.2, 0.05); D.put('yt_frame')
b = D.new('yt_leaf', 'Carved door leaf', '#a8412f', WOOD, 'carve', '무늬를 새긴 문짝.'); b.box(0, 0.80, -0.03, 0.03, 0.08, 1.84); g = gild('yt_leaf_g', 'Door carving'); [g.prism([[0.40 + x * 0.55, z0 + z * 0.55] for x, z in horn(0.8)], 'xz', -y - 0.008 if y > 0 else -y, 0.010) for z0 in (1.0,) for y in (-0.030, 0.030)]
for k in ('yt_leaf', 'yt_leaf_g'): D.turn(k, (-half + 0.02, yd - 0.18, 0), 180 + 62); D.turn(k, (half - 0.02, yd - 0.18, 0), -62)
# 안: 바닥 양탄자, 낮은 상, 방석
b = D.new('yt_floor', 'Red carpet', '#9c2f2a', CLOTH, '"weaving"', '바닥 전체를 덮은 붉은 양탄자. 바닥 높이 0.05.'); b.prism(ringpts(R - 0.06, 0), 'xy', -0.05, 0.10); D.put('yt_floor')
b = D.new('yt_rug', 'Carpet pattern', '#e8c27a', CLOTH, '"weaving"', '양탄자의 둥근 테와 무늬.'); b.prism(ngon(2.62, 24), 'xy', 0.0, 0.056, holes=poly(ngon(2.50, 24))); [b.prism([[2.08 * math.cos(a) + r_ * math.cos(a + t), 2.08 * math.sin(a) + r_ * math.sin(a + t)] for r_, t in ((0.26, 0), (0.10, 0.785), (0.20, 1.571), (0.10, 2.356), (0.26, 3.142), (0.10, 3.927), (0.20, 4.712), (0.10, 5.498))], 'xy', 0.0, 0.056) for a in (math.pi / 5 * i for i in range(10))]; c = D.new('yt_rug_b', 'Blue carpet ring', '#2f6f8f', CLOTH, '"weaving"'); c.prism(ngon(1.55, 20), 'xy', 0.0, 0.055, holes=poly(ngon(1.36, 20))); D.put('yt_rug'); D.put('yt_rug_b')
b = D.new('yt_table', 'Low round table', '#a8653a', WOOD, 'carve', '낮은 둥근 상(높이 0.38).'); b.lathe([(0.52, 0.33), (0.55, 0.35), (0.55, 0.38)], 14); [b.box(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0.04, 0.34) for x, y in ((-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3))]; D.put('yt_table', (0, 0.35, 0))
b = D.new('yt_pot', 'Tea kettle', '#d9b45a', BRASS, 'spin', '놋 찻주전자.'); b.lathe([(0.055, 0), (0.085, 0.05), (0.075, 0.12), (0.025, 0.155), (0.018, 0.185)], 8); b.sweep([[0.07, 0, 0.05], [0.13, 0, 0.09], [0.15, 0, 0.14]], ngon(0.011, 4)); b.sweep([[-0.06, 0, 0.12], [-0.03, 0, 0.21], [0.04, 0, 0.21], [0.06, 0, 0.12]], ngon(0.007, 3), up=(0, 1, 0)); D.turn('yt_pot', (0.05, 0.52, 0.38), -40)
b = D.new('yt_bowl', 'Tea bowl', '#fbf7ef', '"Porcelain" (density: 2400 kg/m3)', 'mold', '찻사발.'); b.lathe([(0.022, 0), (0.048, 0.04)], 8); c = D.new('yt_tea', 'Milk tea', '#d3a878', GLASS, 'cast'); c.prism(ngon(0.043, 8), 'xy', 0.038, 0.004); [D.put(k, (x, y, 0.38)) for k in ('yt_bowl', 'yt_tea') for x, y in ((-0.28, 0.12), (0.28, 0.12))]
b = D.new('yt_bread', 'Fried bread', '#d99a4a', FOOD, '"frying"', '바우르삭: 동글동글 튀긴 빵.'); b.lathe([(0.026, 0), (0.034, 0.018), (0.016, 0.040)], 6); c = D.new('yt_plate', 'Bread plate', '#2f6f8f', '"Stoneware" (density: 2300 kg/m3)', 'mold'); c.lathe([(0.10, 0), (0.15, 0.022)], 10); D.put('yt_plate', (-0.10, 0.62, 0.38)); [D.put('yt_bread', (-0.10 + 0.07 * math.cos(1.05 * i) * (1 if i < 6 else 0), 0.62 + 0.07 * math.sin(1.05 * i) * (1 if i < 6 else 0), 0.40 + (0.028 if i > 5 else 0))) for i in range(7)]
b = D.new('yt_cush', 'Seat cushion', '#2f6f8f', CLOTH, 'sew', '방석. 앉는 높이 0.17.'); b.box(-0.30, 0.30, -0.28, 0.28, 0.05, 0.17, chamfer=0.035); c = D.new('yt_cush_r', 'Red cushion', '#c23b34', CLOTH, 'sew'); c.box(-0.30, 0.30, -0.28, 0.28, 0.05, 0.17, chamfer=0.035); D.put('yt_cush', (-0.38, 1.25, 0)); D.put('yt_cush_r', (0.38, 1.25, 0)); D.turn('yt_cush_r', (-1.1, 0.25, 0), 80); D.turn('yt_cush', (1.1, 0.25, 0), -80)
b = D.new('yt_chest', 'Painted chest', '#8a2f3a', WOOD, 'saw', '뒤쪽의 칠한 궤와 개어 쌓은 이불.'); b.box(-0.75, 0.75, 2.05, 2.55, 0.05, 0.62); g = gild('yt_chest_g', 'Chest bands'); [g.box(x - 0.04, x + 0.04, 2.035, 2.05, 0.07, 0.61) for x in (-0.6, 0, 0.6)]; D.put('yt_chest'); D.put('yt_chest_g'); q_ = D.new('yt_quilt', 'Folded quilts', '#e0a23f', CLOTH, 'sew'); q_.box(-0.66, 0.66, 2.10, 2.52, 0.62, 0.78, chamfer=0.03); q2 = D.new('yt_quilt_b', 'Folded quilts, teal', '#2f8f8a', CLOTH, 'sew'); q2.box(-0.62, 0.62, 2.12, 2.52, 0.77, 0.93, chamfer=0.03); D.put('yt_quilt'); D.put('yt_quilt_b')
b = D.new('yt_lamp', 'Hanging lamp', '#ffd890', GLASS, 'mold', '천장에 매단 둥근 등.'); b.lathe([(0.06, 2.42), (0.15, 2.52), (0.15, 2.66), (0.06, 2.76)], 8); c = D.new('yt_lamp_f', 'Lamp chain', '#3a2f2a', IRON, 'forge'); c.box(-0.01, 0.01, -0.01, 0.01, 2.75, 3.5); c.lathe([(0.08, 2.74), (0.02, 2.82)], 8); D.put('yt_lamp', (0, 0.13, 0)); D.put('yt_lamp_f', (0, 0.13, 0))
s_ = D.new('yt_snow', 'Snow around', '#f2f6fb', SNOW, '"falling"', '벽 발치에 쌓인 눈.')
a_ = [-math.pi / 2 + 2 * math.pi * k / N for k in range(2, N - 1)]; r1_, r2_ = R - 0.03, R + 0.42
s_.prism([[r2_ * math.cos(a) * (1 + 0.03 * math.sin(5 * a)), r2_ * math.sin(a) * (1 + 0.03 * math.sin(5 * a))] for a in a_] + [[r1_ * math.cos(a), r1_ * math.sin(a)] for a in reversed(a_)], 'xy', -0.1, 0.20); D.put('yt_snow')

# ═════════ 2인 의자 리프트: 원점은 줄에 매단 축, 앞 -Y ═════════
D.group('ski-lift-chair', (24, 0, 0))
P = [[-0.028, -0.028], [0.028, -0.028], [0.028, 0.028], [-0.028, 0.028]]; Q = [[-0.02, -0.02], [0.02, -0.02], [0.02, 0.02], [-0.02, 0.02]]
b = D.new('lf_arm', 'Hanger arm', '#c9ced2', STEEL, 'bend then weld', '줄을 무는 집게와 매다는 팔, 의자 틀.'); b.box(-0.05, 0.05, -0.16, 0.16, -0.06, 0.07); b.sweep([[0, 0, -0.05], [0, 0.30, -0.45], [0, 0.34, -1.35]], P, up=(1, 0, 0)); b.box(-0.68, 0.68, 0.31, 0.37, -1.38, -1.32)
for s in (-1, 1): b.sweep([[s * 0.66, 0.34, -1.33], [s * 0.66, 0.30, -2.06], [s * 0.66, -0.20, -2.10]], P, up=(1, 0, 0)); b.sweep([[s * 0.66, 0.31, -1.82], [s * 0.66, -0.22, -1.84]], Q, up=(1, 0, 0))
b.box(-0.66, 0.66, 0.26, 0.31, -2.09, -2.04); b.box(-0.66, 0.66, -0.22, -0.17, -2.13, -2.08); D.put('lf_arm')
b = D.new('lf_seat', 'Seat pads', '#b8322f', '"Leather" (density: 900 kg/m3)', 'sew', '두 사람 자리의 붉은 방석과 등받이.')
for x in (-0.325, 0.325): b.box(x - 0.30, x + 0.30, -0.20, 0.27, -2.07, -2.00, chamfer=0.02); b.prism([[0.235, -1.98], [0.295, -1.99], [0.325, -1.48], [0.265, -1.47]], 'yz', x - 0.30, 0.60)
D.put('lf_seat'); b = D.new('lf_bar', 'Safety bar', '#f0b63c', STEEL, 'bend', '내려온 안전대와 발걸이.')
for s in (-1, 1): b.sweep([[s * 0.60, 0.30, -1.55], [s * 0.60, -0.10, -1.60], [s * 0.60, -0.34, -1.72]], Q, up=(1, 0, 0))
b.box(-0.62, 0.62, -0.365, -0.32, -1.745, -1.70); b.beam((0, -0.34, -1.72), (0, -0.42, -2.46), Q, up=(1, 0, 0)); b.box(-0.52, 0.52, -0.45, -0.39, -2.49, -2.44); D.put('lf_bar')
D.save()
