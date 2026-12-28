"""작은 탈것(달 배, 곤돌라, 긴 배, 얼음 카누, 썰매, 스키)을 3D Builds 파일로 쓴다. 앞이 -Y, 배는 물에 뜨는 선이 z=0."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../plane'))
from vkit import *
D = Design(sys.argv[1], '새해 작은 탈것', '달 배, 곤돌라, 긴 배, 얼음 카누, 2인 썰매, 스키 한 짝')
FIBER = '"Fiberglass" (density: 1850 kg/m3)'
def hull(p, secs, prof, cut=None):
    """secs: (y, 반폭, 밑 z, 뱃전 z). prof: (반폭 비율, 높이 비율)을 용골에서 뱃전까지."""
    def ring(y, w, z0, z1, k=1.0, lift=0.0, top=0.0):
        half = [[w * a * k, y, lerp(z0 + lift, z1 + top, h)] for a, h in prof]; return half + [[-x, a, b] for x, a, b in reversed(half) if x > 1e-6]
    skin(p, [ring(*s) for s in secs], (0, 1, 0))
    if cut: skin(p, [ring(*s, 1.0, cut[1], 0.02) for s in cut[0]], (0, 1, 0), cut=True)

# ───── 달 배 ─────
D.group('moon')
def arc(cx, cz, r, a0, a1, k): return [[cx + r * math.cos(lerp(a0, a1, i / k)), cz + r * math.sin(lerp(a0, a1, i / k))] for i in range(k + 1)]
def crescent(d):
    """바깥 원과 안쪽 원 사이의 초승달. d만큼 안으로 줄인다."""
    c0, r0, c1, r1 = 1.10, 1.70 - d, 1.98, 1.50 + d; z = (r0 * r0 - r1 * r1 + c1 * c1 - c0 * c0) / (2 * (c1 - c0)); x = math.sqrt(r0 * r0 - (z - c0) ** 2)
    a, q = math.atan2(z - c0, x), math.atan2(z - c1, x)
    return arc(0, c0, r0, a, -math.pi - a, 22) + arc(0, c1, r1, -math.pi - q, q, 18)[1:-1]
b = D.part('moon_body', 'Moon boat', '#f7dfa6', FIBER, 'layup').note('초승달 모양 배: 앞에서 보면 초승달이고, 가운데 움푹한 자리에 둘이 나란히 앉아 앞을 본다.')
at = lambda poly, y: [[x, y, z] for x, z in poly]
skin(b, [at(crescent(0.055), -0.64), at(crescent(0), -0.56), at(crescent(0), 0.56), at(crescent(0.055), 0.64)], (0, 1, 0))
b.cutbox(-0.70, 0.70, -0.52, 0.47, -0.12, 1.2); D.put('moon_body')
b = D.part('moon_glow', 'Moon rim light', '#ffe2a0', GLASS, 'mold').note('초승달 테두리를 따라 도는 빛 줄: 앞뒤 하나씩.')
for y in (-0.60, 0.60): frame2(b, crescent(0.004), crescent(0.062), 'xz', -y - 0.028, 0.056)
D.put('moon_glow')
b = D.part('moon_floor', 'Boat floor', '#a87648', WOOD, 'saw then grind').note('발밑의 나무 바닥.'); b.box(-0.70, 0.70, -0.52, 0.47, -0.13, -0.10); D.put('moon_floor')
b = D.part('moon_seat', 'Moon seat', '#c85a44', FOAM, 'mold then sew').note('나란한 두 자리: 앉는 높이 0.30, 간격 0.66.')
SP = [(0.20, 0.08), (-0.20, 0.08), (-0.235, 0.17), (-0.23, 0.25), (-0.19, 0.30), (0.0, 0.302), (0.20, 0.29)]; SK = [(0.17, 0.29), (0.18, 0.45), (0.21, 0.66), (0.24, 0.72), (0.28, 0.72), (0.30, 0.66), (0.28, 0.45), (0.26, 0.29)]
for x in (-0.34, 0.34): soft(b, [(a + 0.18, c) for a, c in SP], x - 0.335, x + 0.335, 0.035, 0.12); soft(b, [(a + 0.18, c) for a, c in SK], x - 0.335, x + 0.335, 0.035, 0.12)
D.put('moon_seat')
b = D.part('moon_star', 'Hanging star', '#ffd76a', GLASS, 'mold').note('초승달 끝에 매달린 작은 별: 밤에 빛난다.')
star = [[(0.15 if i % 2 == 0 else 0.066) * math.sin(math.pi * i / 5), (0.15 if i % 2 == 0 else 0.066) * math.cos(math.pi * i / 5)] for i in range(10)]
b.prism([[1.30 + x, 1.32 + z] for x, z in star], 'xz', -0.025, 0.05); b.box(1.296, 1.304, -0.004, 0.004, 1.45, 1.80); D.put('moon_star')
b = D.part('moon_trim', 'Cockpit trim', '#a87648', WOOD, 'saw then grind').note('자리 앞 나무 턱: 손을 얹는다.'); b.box(-0.74, 0.74, -0.60, -0.50, 0.44, 0.49, chamfer=0.012); D.put('moon_trim')

# ───── 곤돌라 ─────
D.group('gondola', (6, 0, 0))
P = [(0.0, 0.0), (0.42, 0.02), (0.74, 0.22), (0.92, 0.58), (1.0, 1.0)]
G = [(-4.10, 0.015, 0.98, 1.16), (-3.75, 0.07, 0.52, 0.93), (-3.2, 0.22, 0.12, 0.70), (-2.4, 0.42, -0.10, 0.54), (-1.2, 0.62, -0.22, 0.44), (0.0, 0.70, -0.25, 0.41), (1.2, 0.64, -0.22, 0.44), (2.3, 0.46, -0.10, 0.54), (3.1, 0.25, 0.16, 0.70), (3.65, 0.08, 0.56, 0.92), (3.95, 0.02, 0.86, 1.08)]
inside = [(y, max(0.05, w - 0.05), z0 + 0.0, z1) for y, w, z0, z1 in G[3:8]]; inside = [(-2.05, 0.42, -0.10, 0.50)] + inside[1:-1] + [(2.0, 0.44, -0.10, 0.51)]
b = D.part('gon_hull', 'Gondola hull', '#17191d', WOOD, '"steam bending" then coat').note('검은 곤돌라 선체: 앞뒤 끝이 높이 들렸다. 길이 8 m.')
hull(b, G, P, (inside, 0.10)); D.put('gon_hull')
b = D.part('gon_gold', 'Gold trim', '#d8b45c', '"Brass" (density: 8500 kg/m3)', 'cast').note('뱃전의 금빛 줄.')
for s in (-1, 1): b.sweep([[s * (w + 0.008), y, z1 - 0.02] for y, w, z0, z1 in G[1:-1]], SQ(0.016))
D.put('gon_gold')
b = D.part('gon_floor', 'Gondola floor', '#7d5a3d', WOOD, 'saw').note('바닥 널: 윗면 -0.06.'); b.prism([[-0.16, -1.9], [0.16, -1.9], [0.36, -0.8], [0.42, 0.0], [0.37, 1.0], [0.18, 1.9], [-0.18, 1.9], [-0.37, 1.0], [-0.42, 0.0], [-0.36, -0.8]], 'xy', -0.09, 0.03); D.put('gon_floor')
b = D.part('gon_carpet', 'Red carpet', '#a32f34', CLOTH, 'sew').note('붉은 깔개.'); b.box(-0.22, 0.22, -1.2, 0.35, -0.065, -0.052); D.put('gon_carpet')
b = D.part('gon_seat', 'Red seat', '#b5343a', FOAM, 'mold then sew').note('둘이 앉는 붉은 의자: 앞을 본다. 앉는 높이 0.34, 간격 0.58.')
QS = [(0.22, 0.05), (-0.22, 0.19), (-0.265, 0.23), (-0.255, 0.30), (-0.20, 0.342), (0.0, 0.345), (0.22, 0.33)]; QK = [(0.19, 0.33), (0.205, 0.50), (0.235, 0.74), (0.265, 0.84), (0.305, 0.86), (0.335, 0.80), (0.31, 0.52), (0.29, 0.33)]
b.box(-0.42, 0.42, 0.36, 0.76, -0.07, 0.20)
for x0, x1 in ((-0.57, -0.004), (0.004, 0.57)): soft(b, [(a + 0.55, max(c, 0.19)) for a, c in QS[1:]] + [(0.76, 0.19)], x0, x1, 0.04, 0.10); soft(b, [(a + 0.55, c) for a, c in QK], x0, x1, 0.04, 0.12); D.put('gon_seat')
b = D.part('gon_frame', 'Seat frame', '#d8b45c', '"Brass" (density: 8500 kg/m3)', 'cast').note('의자의 금빛 등 테와 뒤판.')
crown = [[-0.62, 0.36], [-0.62, 0.86], [-0.42, 0.93], [-0.2, 0.96], [0, 1.03], [0.2, 0.96], [0.42, 0.93], [0.62, 0.86], [0.62, 0.36]]; b.prism(crown, 'xz', -0.90, 0.045); D.put('gon_frame')
b = D.part('gon_prow', 'Prow ornament', '#d9dcde', STEEL, 'forge then "polishing"').note('뱃머리의 은빛 곡선 장식: 물결 세 갈래의 새 디자인.')
b.prism([[-3.92, 0.60], [-4.13, 0.92], [-4.18, 1.22], [-4.08, 1.42], [-3.92, 1.46], [-3.86, 1.38], [-3.98, 1.34], [-4.05, 1.20], [-4.00, 0.98], [-3.80, 0.76]], 'yz', -0.018, 0.036)
for z in (0.86, 1.00, 1.14): b.prism([[-4.12, z], [-4.27, z + 0.03], [-4.30, z + 0.075], [-4.12, z + 0.06]], 'yz', -0.016, 0.032)
D.put('gon_prow')
b = D.part('gon_deck', 'Stern deck', '#24272c', WOOD, 'saw then coat').note('뒤쪽 사공이 서는 바닥과 앞 덮개.')
b.prism([[-0.42, 2.05], [0.42, 2.05], [0.24, 3.05], [-0.24, 3.05]], 'xy', 0.50, 0.04); b.prism([[-0.40, -2.10], [0.40, -2.10], [0.20, -3.15], [-0.20, -3.15]], 'xy', 0.50, 0.04); D.put('gon_deck')
b = D.part('gon_oar', 'Oar', '#b98a5c', '"Beech" (density: 700 kg/m3)', 'carve').note('노와 노걸이.'); b.beam([0.42, 2.05, 0.78], [1.55, 3.6, -0.18], ngon(0.024, 6)); b.beam([0.42, 2.05, 0.78], [-0.05, 1.42, 1.17], ngon(0.024, 6)); b.beam([1.42, 3.42, -0.07], [1.95, 4.15, -0.52], [[-0.075, -0.010], [0.075, -0.010], [0.075, 0.010], [-0.075, 0.010]]); b.beam([0.44, 2.10, 0.50], [0.46, 2.05, 0.76], SQ(0.03), up=(0, 1, 0)); D.put('gon_oar')
b = D.part('gon_lamp', 'Boat lantern', '#ffe2a8', GLASS, 'mold').note('뱃머리의 작은 등: 밤에 빛난다.'); b.lathe([(0.05, 0.0), (0.075, 0.05), (0.06, 0.15), (0.02, 0.19)], 7); D.put('gon_lamp', (0, -2.65, 0.54))

# ───── 긴 배 ─────
D.group('long', (12, 0, 0))
PL = [(0.0, 0.0), (0.55, 0.05), (0.86, 0.40), (1.0, 1.0)]
Q = [(-4.75, 0.02, 1.30, 1.52), (-4.25, 0.10, 0.72, 1.12), (-3.5, 0.30, 0.18, 0.78), (-2.5, 0.52, -0.08, 0.60), (-1.0, 0.70, -0.22, 0.50), (1.0, 0.74, -0.24, 0.48), (2.6, 0.66, -0.20, 0.52), (3.6, 0.54, -0.06, 0.60)]
qi = [(-3.3, 0.30, 0.10, 0.74), (-2.5, 0.47, -0.08, 0.60), (-1.0, 0.65, -0.22, 0.50), (1.0, 0.69, -0.24, 0.48), (2.6, 0.61, -0.20, 0.52), (3.45, 0.50, -0.06, 0.58)]
b = D.part('long_hull', 'Long boat hull', '#a4683a', '"Teak" (density: 650 kg/m3)', '"steam bending" then grind').note('좁고 긴 나무 배: 뱃머리가 높이 솟았다. 길이 8.4 m.'); hull(b, Q, PL, (qi, 0.09)); D.put('long_hull')
b = D.part('long_line', 'Painted lines', '#2f8f8a', WOOD, 'saw then coat').note('뱃전의 청록 줄.')
b2 = D.part('long_line2', 'Painted lines', '#f0b04a', WOOD, 'saw then coat').note('뱃전의 노란 줄.')
for s in (-1, 1): b.sweep([[s * (w + 0.010), y, z1 - 0.03] for y, w, z0, z1 in Q[1:]], SQ(0.028)); b2.sweep([[s * (w * 0.965 + 0.012), y, z1 - 0.12 * (z1 - z0) - 0.07] for y, w, z0, z1 in Q[1:]], SQ(0.018))
D.put('long_line'); D.put('long_line2')
b = D.part('long_floor', 'Boat floor', '#8a5d3a', WOOD, 'saw').note('바닥 널: 윗면 -0.06.'); b.prism([[-0.10, -2.4], [0.10, -2.4], [0.42, -1.0], [0.45, 1.0], [0.36, 2.6], [-0.36, 2.6], [-0.45, 1.0], [-0.42, -1.0]], 'xy', -0.09, 0.03); D.put('long_floor')
b = D.part('long_bench', 'Boat benches', '#c08a55', WOOD, 'saw then grind').note('가로 의자 셋: 앉는 높이 0.36. 두 사람 자리는 가운데.')
for y in (-1.5, 0.0, 1.5): b.box(-0.59, 0.59, y - 0.19, y + 0.19, 0.325, 0.355)
D.put('long_bench')
b = D.part('long_pad', 'Seat cushions', '#e4702f', CLOTH, 'sew').note('가운데 의자의 방석 둘.')
for x in (-0.33, 0.33): b.box(x - 0.27, x + 0.27, -0.18, 0.18, 0.352, 0.385, chamfer=0.014)
D.put('long_pad')
b = D.part('long_post', 'Canopy posts', '#8a5d3a', '"Bamboo" (density: 700 kg/m3)', 'saw').note('지붕 기둥 여섯과 가로대.')
for y in (-1.9, 0.35, 2.4):
    for s in (-1, 1): b.beam([s * 0.64, y, 0.42], [s * 0.70, y, 2.02], ngon(0.024, 5), up=(0, 1, 0))
for s in (-1, 1): b.beam([s * 0.70, -2.15, 2.02], [s * 0.70, 2.65, 2.02], ngon(0.024, 5))
D.put('long_post')
AR = [[-0.86, 1.98], [-0.62, 2.16], [-0.30, 2.27], [0.0, 2.30], [0.30, 2.27], [0.62, 2.16], [0.86, 1.98]]
b = D.part('long_roof', 'Boat canopy', '#f4ead6', CLOTH, 'cut then sew').note('둥근 천 지붕.'); b.prism(AR + [[x * 0.985, z - 0.025] for x, z in reversed(AR)], 'xz', -2.75, 5.0); D.put('long_roof')
b = D.part('long_edge', 'Canopy edge', '#2f8f8a', CLOTH, 'cut then sew').note('지붕 끝의 청록 테와 옆 술.')
for y in (2.24, -2.79): b.prism([[x * 1.01, z + 0.012] for x, z in AR] + [[x * 0.97, z - 0.055] for x, z in reversed(AR)], 'xz', y, 0.05)
for s in (-1, 1): b.prism([[-2.25 + 5.0 * i / 20, 1.99 - (0.13 if i % 2 else 0.05)] for i in range(21)] + [[2.75, 2.02], [-2.25, 2.02]], 'yz', s * 0.862 - 0.006, 0.012)
D.put('long_edge')
def garland(name, col, r0, r1, y, z, tilt):
    b = D.part(name, 'Flower garland', col, '"Flower" (density: 200 kg/m3)', '"threading"').note('뱃머리에 건 꽃목걸이.')
    n_ = 8; d = norm([0, -math.cos(tilt), math.sin(tilt)]); u = [1, 0, 0]; v = cross(d, u)
    for k in range(n_):
        a = 2 * math.pi * k / n_; c = [r0 * math.cos(a), y + v[1] * r1 * math.sin(a), z + v[2] * r1 * math.sin(a)]; b.lathe([(0.022, -0.045), (0.058, -0.010), (0.050, 0.025), (0.015, 0.048)], 5, c, 0.4 * k)
    D.put(name)
garland('gar_a', '#f2a33a', 0.17, 0.25, -4.18, 0.90, 0.9); garland('gar_b', '#e0567a', 0.13, 0.21, -4.42, 1.10, 0.9)
b = D.part('ribbon', 'Bow ribbons', '#d2413c', CLOTH, 'cut').note('뱃머리에 묶은 색 천: 매듭과 늘어진 자락.'); b.lathe([(0.055, 1.20), (0.085, 1.27), (0.055, 1.34)], 8, (0, -4.52, 0))
for s in (-1, 1): b.prism([[-4.50, 1.24], [-4.44, 1.25], [-4.32, 0.62], [-4.40, 0.60]], 'yz', s * 0.085 - 0.006, 0.012)
D.put('ribbon')
b = D.part('ribbon2', 'Bow ribbons', '#f0c04a', CLOTH, 'cut').note('노란 자락.')
for s in (-1, 1): b.prism([[-4.56, 1.25], [-4.51, 1.24], [-4.46, 0.74], [-4.53, 0.72]], 'yz', s * 0.072 - 0.005, 0.010)
D.put('ribbon2')
b = D.part('long_motor', 'Outboard motor', '#4a5056', STEEL, 'cast then coat').note('뒤쪽 작은 모터와 긴 축, 손잡이, 물갈퀴.'); b.box(-0.17, 0.17, 3.30, 3.72, 0.70, 0.98, chamfer=0.04); b.beam([0, 3.45, 0.55], [0, 3.45, 0.75], ngon(0.05, 6), up=(0, 1, 0)); b.beam([0, 3.70, 0.80], [0, 5.55, -0.26], ngon(0.028, 6)); b.beam([0, 3.32, 0.88], [0, 2.70, 1.00], ngon(0.020, 5)); b.beam([0, 5.52, -0.24], [0, 5.60, -0.29], ngon(0.13, 6)); D.put('long_motor')

# ───── 얼음 카누 ─────
D.group('canoe', (18, 0, 0))
PC = [(0.0, 0.0), (0.60, 0.05), (0.90, 0.42), (1.0, 1.0)]
K_ = [(-2.70, 0.015, 0.30, 0.66), (-2.40, 0.11, 0.02, 0.59), (-1.7, 0.30, -0.13, 0.48), (0.0, 0.48, -0.18, 0.40)]
K_ = K_ + [(-y, w, a, c) for y, w, a, c in reversed(K_[:-1])]; ki = [(y * 0.96, max(0.02, w - 0.035), a, c) for y, w, a, c in K_[1:-1]]
b = D.part('can_hull', 'Ice canoe hull', '#eef3f5', FIBER, 'layup').note('얼음 위도 물 위도 가는 튼튼한 카누. 길이 5.4 m.'); hull(b, K_, PC, (ki, 0.05)); D.put('can_hull')
b = D.part('can_rail', 'Canoe gunwale', '#c23a34', '"Ash" (density: 680 kg/m3)', '"steam bending"').note('붉은 뱃전.')
for s in (-1, 1): b.sweep([[s * w, y, z1] for y, w, z0, z1 in K_], SQ(0.022))
D.put('can_rail')
b = D.part('can_seat', 'Canoe seats', '#c08a55', '"Ash" (density: 680 kg/m3)', 'saw then grind').note('앞뒤 두 자리와 가로대: 앉는 높이 0.24.')
for y in (-0.75, 0.75): b.box(-0.355, 0.355, y - 0.15, y + 0.15, 0.215, 0.24)
b.box(-0.45, 0.45, -0.03, 0.03, 0.34, 0.375); b.prism([[-0.12, -1.3], [0.12, -1.3], [0.27, 0], [0.12, 1.3], [-0.12, 1.3], [-0.27, 0]], 'xy', -0.115, 0.02); D.put('can_seat')
b = D.part('can_runner', 'Ice runners', '#aab0b4', STEEL, 'bend').note('얼음 위를 미끄러지는 밑날 둘.')
for s in (-1, 1): b.sweep([[s * 0.12, -1.75, -0.135], [s * 0.20, 0, -0.195], [s * 0.12, 1.75, -0.135]], SQ(0.014))
D.put('can_runner')
b = D.part('paddle', 'Paddles', '#b98a5c', '"Ash" (density: 680 kg/m3)', 'carve').note('노 두 개: 배 안에 걸쳐 있다.')
for s in (-1, 1): b.beam([s * 0.26, -0.55, 0.392], [s * 0.20, 0.62, 0.392], ngon(0.016, 5)); b.beam([s * 0.20, 0.60, 0.392], [s * 0.18, 1.05, 0.392], [[-0.075, -0.008], [0.075, -0.008], [0.075, 0.008], [-0.075, 0.008]])
D.put('paddle')

# ───── 썰매 ─────
D.group('sled', (21, 0, 0))
b = D.part('runner', 'Sled runners', '#a87648', '"Ash" (density: 680 kg/m3)', '"steam bending"').note('앞이 둥글게 말려 올라간 나무 날 둘.')
RN = [[0.78, 0.03], [-0.45, 0.03], [-0.66, 0.07], [-0.80, 0.19], [-0.83, 0.32], [-0.75, 0.40], [-0.66, 0.38]]
for x in (-0.25, 0.25): b.sweep([[x, y, z] for y, z in RN], [[-0.020, -0.020], [0.020, -0.020], [0.020, 0.020], [-0.020, 0.020]], up=(1, 0, 0))
D.put('runner')
b = D.part('runner_steel', 'Runner steel', '#c3c8cb', STEEL, 'bend').note('날 밑의 쇠.')
for x in (-0.25, 0.25): b.box(x - 0.018, x + 0.018, -0.47, 0.79, 0.0, 0.012)
D.put('runner_steel')
b = D.part('sled_post', 'Sled posts', '#8a5d3a', '"Ash" (density: 680 kg/m3)', 'saw then grind').note('받침 기둥과 가로대.')
for y in (-0.42, 0.10, 0.62):
    for x in (-0.25, 0.25): b.box(x - 0.018, x + 0.018, y - 0.025, y + 0.025, 0.04, 0.26)
    b.box(-0.30, 0.30, y - 0.028, y + 0.028, 0.24, 0.275)
b.box(-0.27, 0.27, -0.78, -0.74, 0.375, 0.41); D.put('sled_post')
b = D.part('slat', 'Sled slats', '#c08a55', '"Ash" (density: 680 kg/m3)', 'saw then grind').note('앉는 널 다섯: 윗면 0.30.')
for i in range(5): x = -0.24 + 0.12 * i; b.box(x - 0.052, x + 0.052, -0.62, 0.76, 0.275, 0.30)
D.put('slat')
b = D.part('sled_pad', 'Sled cushions', '#c23a34', CLOTH, 'sew').note('방석 둘: 앞자리와 뒷자리, 윗면 0.34.')
for y in (-0.24, 0.40): soft(b, [(y - 0.24, 0.302), (y - 0.25, 0.32), (y - 0.22, 0.342), (y + 0.22, 0.342), (y + 0.25, 0.32), (y + 0.24, 0.302)], -0.27, 0.27, 0.03, 0.08)
D.put('sled_pad')
b = D.part('sled_back', 'Sled back rest', '#a87648', '"Ash" (density: 680 kg/m3)', '"steam bending"').note('뒷자리의 낮은 등받이.')
for x in (-0.24, 0.24): b.beam([x, 0.70, 0.29], [x, 0.82, 0.68], SQ(0.018))
b.box(-0.27, 0.27, 0.775, 0.805, 0.50, 0.57); b.box(-0.27, 0.27, 0.805, 0.835, 0.62, 0.69); D.put('sled_back')
b = D.part('sled_rope', 'Pull rope', '#efe2c4', '"Rope" (density: 700 kg/m3)', '"braiding"').note('앞의 끈.'); b.sweep([[-0.24, -0.80, 0.36], [-0.16, -0.98, 0.20], [0, -1.05, 0.14], [0.16, -0.98, 0.20], [0.24, -0.80, 0.36]], SQ(0.010)); D.put('sled_rope')

# ───── 스키 한 짝 ─────
D.group('ski', (23, 0, 0))
b = D.part('ski_board', 'Ski', '#e4702f', '"Ash" (density: 680 kg/m3)', 'saw then "laminating"').note('스키 한 짝: 길이 1.62, 폭 0.10. 앞이 들렸다. 원점은 신발 밑.')
SK_ = [(-0.90, 0.018, 0.115, 0.123), (-0.84, 0.045, 0.070, 0.080), (-0.72, 0.054, 0.012, 0.026), (-0.05, 0.043, 0.0, 0.022), (0.68, 0.050, 0.0, 0.012), (0.72, 0.040, 0.004, 0.014)]
skin(b, [[[-w, y, z0], [w, y, z0], [w, y, z1], [-w, y, z1]] for y, w, z0, z1 in SK_], (0, 1, 0)); D.put('ski_board')
b = D.part('ski_bind', 'Ski binding', '#23395d', PLASTIC, 'injection_mold').note('신발을 잡는 앞뒤 물림쇠.'); b.box(-0.036, 0.036, -0.17, -0.09, 0.015, 0.055); b.box(-0.036, 0.036, 0.11, 0.21, 0.015, 0.075); D.put('ski_bind')
b = D.part('ski_mark', 'Ski mark', '#f7f1e4', PLASTIC, 'cut').note('앞의 크림색 줄무늬.'); b.box(-0.034, 0.034, -0.62, -0.30, 0.016, 0.0275); D.put('ski_mark')
D.save()
