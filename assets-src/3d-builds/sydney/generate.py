"""시드니: 부채조개 공연장, 강철 아치 다리, 파란 테니스장, 서프보드, 해변 오두막. 공연장의 부채조개 껍질은 Blender 스크립트에서 식으로 만든다."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'venice'))
from nationkit import *
D = Place(sys.argv[1], '시드니의 새해', '항구 공연장, 아치 다리, 테니스장, 서프보드, 해변 오두막')
sq = lambda r: [[-r, -r], [r, -r], [r, r], [-r, r]]

# ═════════ 공연장: 30 x 18 x 16 ═════════
D.group('shell-hall')
b = D.new('sh_base', 'Podium', '#cfae94', STONE, 'cast', '분홍빛 화강암 단: 물가에서 두 번 물러나며 올라간다. 윗면 높이 3.0.')
mass(b, -14.6, 14.6, -7.6, 8.6, [(0.4, -1.5), (0.4, 0.5), (0, 0.55), (0, 2.8), (0.25, 2.82), (0.25, 3.0)]); D.put('sh_base')
b = D.new('sh_step', 'Grand steps', '#dcc2ab', STONE, 'cast', '앞의 넓은 계단: 한 단 0.25, 열두 단.')
line = [[-7.5, -0.5], [-7.5, 3.0]] + [q for i in range(12) for q in ([-7.55 - 0.32 * i, 3.0 - 0.25 * i], [-7.55 - 0.32 * i, 2.75 - 0.25 * i])] + [[-11.4, -0.5]]
b.prism(line[::-1], 'yz', -6.0, 12.0); D.put('sh_step')
b = D.new('sh_cheek', 'Stair walls', '#cfae94', STONE, 'cast'); [b.prism([[-7.5, -0.5], [-7.5, 3.55], [-8.2, 3.55], [-11.7, 0.75], [-11.7, -0.5]][::-1], 'yz', x, 0.5) for x in (-6.5, 6.0)]; D.put('sh_cheek')
b = D.new('sh_win', 'Podium windows', '#ffd59a', GLASS, 'cast', '단 옆의 긴 창.')
for s in (-1, 1):
    for i in range(4): x = s * (7.6 + 1.75 * i); b.box(x - 0.70, x + 0.70, -7.63, -7.55, 1.0, 2.1)
    for i in range(6): y = -5.8 + 2.3 * i; b.box(*sorted((s * 14.55, s * 14.63)), y - 0.85, y + 0.85, 1.0, 2.1)
D.put('sh_win')
b = D.new('sh_lamp', 'Terrace globe lamp', '#fff0cc', GLASS, 'mold', '단 위의 둥근 등.'); b.lathe([(0.10, 0.95), (0.20, 1.10), (0.20, 1.24), (0.10, 1.38)], 6); c = D.new('sh_lamp_p', 'Lamp post', '#4a4541', IRON, 'cast'); c.lathe([(0.06, 0), (0.035, 0.96)], 5)
for s in (-1, 1):
    for x, y in ((6.25, -8.2), (9.2, -7.3), (12.2, -7.3), (14.3, -4.5), (14.3, 0), (14.3, 4.5)): D.put('sh_lamp', (s * x, y, 3.0 if y != -8.2 else 3.52)); D.put('sh_lamp_p', (s * x, y, 3.0 if y != -8.2 else 3.52))

# ═════════ 강철 아치 다리: 길이 70 (x축), 멀리 보임 ═════════
D.group('arch-bridge', (60, 0, 0))
STEELC = '#6c7a80'; S = 28.0; DECK = 7.0
low = lambda x: -0.4 + 17.0 * (1 - (x / S) ** 2); top = lambda x: 4.6 + 15.4 * (1 - (abs(x) / S) ** 2.1)
b = D.new('ab_chord', 'Arch chords', STEELC, STEEL, 'weld', '아치의 위 줄기와 아래 줄기. 두 면이 나란히 선다.')
xs = [-S + 2 * S * k / 16 for k in range(17)]
for y in (-3.1, 3.1): b.sweep([[x, y, low(x)] for x in xs], [[-0.30, -0.35], [0.30, -0.35], [0.30, 0.35], [-0.30, 0.35]]); b.sweep([[x, y, top(x)] for x in xs], [[-0.28, -0.30], [0.28, -0.30], [0.28, 0.30], [-0.28, 0.30]])
D.put('ab_chord')
b = D.new('ab_web', 'Arch web', STEELC, STEEL, 'weld', '줄기 사이의 세로대와 빗대, 차도를 매단 세로 줄.')
def bar(p, x0, z0, x1, z1, y, w, t): 
    L = math.hypot(x1 - x0, z1 - z0); nx, nz = -(z1 - z0) / L * w, (x1 - x0) / L * w; q = [[x0 + nx, z0 + nz], [x0 - nx, z0 - nz], [x1 - nx, z1 - nz], [x1 + nx, z1 + nz]]; p.prism(q, 'xz', -y - t / 2, t)
for y in (-3.1, 3.1):
    for k in range(1, 16): x = xs[k]; bar(b, x, low(x), x, top(x), y, 0.13, 0.30)
    for k in range(16):
        a, c = (xs[k], xs[k + 1]) if k < 8 else (xs[k + 1], xs[k]); bar(b, a, top(a), c, low(c), y, 0.11, 0.22)
    for k in range(1, 16):
        x = xs[k]; z = low(x)
        if z > DECK + 0.8: b.box(x - 0.08, x + 0.08, y - 0.08, y + 0.08, DECK, z)
        elif z < DECK - 1.2: b.box(x - 0.16, x + 0.16, y - 0.16, y + 0.16, z, DECK - 0.4)
D.put('ab_web')
b = D.new('ab_brace', 'Cross braces', STEELC, STEEL, 'weld', '두 아치를 잇는 가로대.')
for k in range(2, 15): x = xs[k]; b.box(x - 0.14, x + 0.14, -3.1, 3.1, top(x) - 0.16, top(x) + 0.16)
D.put('ab_brace')
b = D.new('ab_deck', 'Deck', '#56585b', STEEL, 'weld', '차도(높이 7.0)와 옆 보.'); b.box(-35, 35, -3.9, 3.9, 6.55, 7.0); D.put('ab_deck')
b = D.new('ab_side', 'Deck girders', STEELC, STEEL, 'weld'); [b.box(-35, 35, *sorted((s * 3.85, s * 4.15)), 6.20, 7.15) for s in (-1, 1)]; [b.box(-35, 35, *sorted((s * 4.02, s * 4.10)), 7.75, 7.85) for s in (-1, 1)]; D.put('ab_side')
b = D.new('ab_pylon', 'Stone pylon', '#c7b69b', STONE, 'carve', '다리 양 끝의 돌 탑: 위가 좁아지고 둥근 등롱 지붕이 있다.'); rings(b, [(-1.9, 1.9, -1.4, 1.4, -3), (-1.75, 1.75, -1.25, 1.25, 7.4), (-1.95, 1.95, -1.45, 1.45, 7.5), (-1.95, 1.95, -1.45, 1.45, 8.0), (-1.45, 1.45, -1.05, 1.05, 8.1), (-1.25, 1.25, -0.9, 0.9, 13.2), (-1.55, 1.55, -1.2, 1.2, 13.4), (-1.55, 1.55, -1.2, 1.2, 13.9), (-0.7, 0.7, -0.55, 0.55, 14.2)]); b.lathe([(0.62, 14.1), (0.62, 14.3)], 8)
c = D.new('ab_pylon_g', 'Pylon lantern', '#ffe0a4', GLASS, 'mold'); c.lathe([(0.50, 14.3), (0.50, 15.2)], 8); r = D.new('ab_pylon_r', 'Lantern dome', '#6f9a86', '"Copper" (density: 8900 kg/m3)', 'spin'); r.lathe([(0.68, 15.18), (0.50, 15.6), (0.10, 15.95), (0.03, 16.6)], 8)
w_ = D.new('ab_pylon_w', 'Pylon window', '#ffd59a', GLASS, 'cast'); w_.prism(arch(0.55, 2.2, 'round', 4), 'xz', 0, 0.05)
for sx in (-1, 1):
    for sy in (-1, 1):
        q = (sx * (S + 1.2), sy * 5.3, 0); [D.put(k, q) for k in ('ab_pylon', 'ab_pylon_g', 'ab_pylon_r')]; D.turn('ab_pylon_w', (q[0], q[1] + sy * 1.00, 9.8), 0 if sy < 0 else 180)
tiny(D, 'ab_bulb', 0.24)
for y in (-3.1, 3.1): [D.put('ab_bulb', (S * (-1 + 2 * k / 24), y, top(S * (-1 + 2 * k / 24)) + 0.48)) for k in range(1, 24)]
for i in range(12):
    for s in (-1, 1): D.put('ab_bulb', (-33 + 6 * i, s * 4.06, 8.1))

# ═════════ 테니스장 24 x 11 (x축이 긴 쪽) ═════════
D.group('tennis-court', (110, 0, 0))
b = D.new('tn_out', 'Outer court', '#3f8fb5', '"Acrylic" (density: 1200 kg/m3)', '"painting"', '바깥 바닥: 밝은 파랑.'); b.box(-12, 12, -5.5, 5.5, -0.3, 0.03); D.put('tn_out')
b = D.new('tn_in', 'Playing court', '#1f5f96', '"Acrylic" (density: 1200 kg/m3)', '"painting"', '경기 바닥: 짙은 파랑.'); b.box(-10.3, 10.3, -4.5, 4.5, 0.0, 0.036); D.put('tn_in')
b = D.new('tn_line', 'White lines', '#f7f6f0', '"Paint" (density: 1200 kg/m3)', '"painting"', '흰 선.'); w = 0.035
for y in (-4.5, 4.5, -3.4, 3.4): b.box(-10.3 - w, 10.3 + w, y - w, y + w, 0.0, 0.041)
for x in (-10.3, 10.3): b.box(x - w, x + w, -4.5, 4.5, 0.0, 0.041)
for x in (-5.55, 5.55): b.box(x - w, x + w, -3.4, 3.4, 0.0, 0.041)
b.box(-5.55, 5.55, -w, w, 0.0, 0.041); D.put('tn_line')
b = D.new('tn_net', 'Net', '#26303a', CLOTH, '"knotting"', '그물: 가로세로 줄. 높이 0.80.')
for i in range(25): y = -5.0 + 10.0 * i / 24; b.box(-0.006, 0.006, y - 0.010, y + 0.010, 0.05, 0.76)
D.put('tn_net'); b = D.new('tn_net_h', 'Net cords', '#26303a', CLOTH, '"knotting"')
for j in range(5): z = 0.08 + 0.145 * j; b.box(-0.004, 0.004, -5.0, 5.0, z - 0.008, z + 0.008)
D.put('tn_net_h'); b = D.new('tn_tape', 'Net tape and strap', '#f7f6f0', CLOTH, 'sew'); b.box(-0.02, 0.02, -5.0, 5.0, 0.74, 0.81); b.box(-0.015, 0.015, -0.035, 0.035, 0.04, 0.76); D.put('tn_tape')
b = D.new('tn_post', 'Net posts', '#2f4a3c', STEEL, 'cast'); [b.lathe([(0.05, -0.2), (0.05, 0.84), (0.02, 0.87)], 6, at=(0, y, 0)) for y in (-5.05, 5.05)]; D.put('tn_post')
b = D.new('tn_chair', 'Umpire chair', '#2f5f8a', STEEL, 'weld', '심판 의자: 사다리와 높은 자리.')
for x in (-0.32, 0.32): b.prism([[0.42, 0], [0.48, 0], [0.24, 1.30], [0.18, 1.30]], 'yz', x - 0.03, 0.06); b.prism([[-0.48, 0], [-0.42, 0], [-0.16, 1.30], [-0.22, 1.30]], 'yz', x - 0.03, 0.06)
for i in range(3): z = 0.30 + 0.33 * i; b.box(-0.32, 0.32, -0.47 + 0.066 * i, -0.36 + 0.066 * i, z, z + 0.04)
b.box(-0.38, 0.38, -0.28, 0.30, 1.28, 1.34); b.box(-0.38, 0.38, 0.24, 0.30, 1.34, 1.92); [b.box(x - 0.025, x + 0.025, -0.22, 0.28, 1.58, 1.62) for x in (-0.36, 0.36)]; D.turn('tn_chair', (0, 6.1, 0.0), 0)
b = D.new('tn_bench', 'Player bench', '#e9e4d8', WOOD, 'saw', '선수 의자. 앉는 높이 0.42.'); b.box(-0.80, 0.80, -0.20, 0.20, 0.36, 0.42); [b.box(x - 0.04, x + 0.04, -0.17, 0.17, 0, 0.37) for x in (-0.65, 0.65)]; b.box(-0.80, 0.80, 0.20, 0.25, 0.42, 0.80)
for x in (-2.2, 2.2): D.put('tn_bench', (x, 6.0, 0.0))
b = D.new('tn_ball', 'Tennis ball', '#d8e24a', CLOTH, '"felting"'); b.lathe([(0.018, -0.030), (0.035, 0), (0.018, 0.030)], 6); [D.put('tn_ball', q) for q in ((-1.7, 5.95, 0.455), (-3.2, -1.3, 0.071), (4.4, 2.1, 0.071))]

# ═════════ 서프보드 (물 위 y 0, 길이 z축, 앞코 +Z) ═════════
D.group('surfboard', (130, 0, 0))
half = [(0.0, -0.95), (0.10, -0.86), (0.19, -0.62), (0.245, -0.25), (0.25, 0.10), (0.225, 0.50), (0.17, 0.80), (0.10, 0.90)]; o_ = [[x, y] for x, y in half] + [[-x, y] for x, y in reversed(half[1:])]
b = D.new('sb_board', 'Surfboard', '#f4efe2', '"Foam" (density: 60 kg/m3)', '"shaping"', '서프보드: 가운데가 도톰하고 가장자리가 얇다.')
r1, r2, r3 = b.id('ring'), b.id('ring'), b.id('ring'); sc = lambda k: [[x * k, y * (1 - (1 - k) * 0.35)] for x, y in o_]
b.raw(f'  sketch {r1} on xy({n(-0.035)}) {{ outline = {poly(sc(0.80))} }}\n  sketch {r2} on xy({n(0.0)}) {{ outline = {poly(o_)} }}\n  sketch {r3} on xy({n(0.032)}) {{ outline = {poly(sc(0.80))} }}\n  under = loft([{r1}, {r2}])\n  deck = loft([{r2}, {r3}])'); D.put('sb_board')
b = D.new('sb_fin', 'Fin', '#2f6f86', '"Fibreglass" (density: 1800 kg/m3)', 'layup'); b.prism([[0.62, -0.02], [0.78, -0.02], [0.84, -0.16], [0.76, -0.14]][::-1], 'yz', -0.008, 0.016); D.put('sb_fin')

# ═════════ 해변 오두막 2.0 x 2.4 x 3.0 ═════════
D.group('beach-hut', (134, 0, 0))
A, B = '#e8b542', '#f6f0e2'
gz = lambda x: 2.15 + 0.80 * (1 - abs(x) / 1.0)
for tag, k in (('bh_a', 0), ('bh_b', 1)):
    p = D.new(tag, 'Painted boards', A if k == 0 else B, WOOD, 'saw', '세로 줄무늬 널벽.')
    for i in range(8):
        if i % 2 != k: continue
        x0, x1 = -1.0 + 0.25 * i, -0.75 + 0.25 * i; p.prism([[x0, 0.25], [x1, 0.25], [x1, gz(x1)], [x0, gz(x0)]], 'xz', 1.0, 0.05); p.prism([[x0, 0.25], [x1, 0.25], [x1, gz(x1)], [x0, gz(x0)]], 'xz', -1.05, 0.05)
    for i in range(8):
        if i % 2 != k: continue
        for s in (-1, 1): p.box(*sorted((s * 0.95, s * 1.0)), -1.0 + 0.25 * i, -0.75 + 0.25 * i, 0.25, 2.15)
    D.put(tag)
b = D.new('bh_trim', 'White trim and door', '#fbf8f0', WOOD, 'saw', '흰 모서리 판, 박공 테, 문틀.')
for x in (-1.02, 0.94): b.box(x, x + 0.08, -1.08, -1.0, 0.2, 2.18)
b.prism([[-1.22, 2.02], [-1.10, 1.95], [0, 2.84], [1.10, 1.95], [1.22, 2.02], [0, 3.02]], 'xz', 1.05, 0.10); b.prism(arch(1.02, 1.80, 'flat', z=0.25), 'xz', 1.04, 0.05, holes=poly(arch(0.82, 1.75, 'flat', z=0.20))); D.put('bh_trim')
b = D.new('bh_door', 'Blue door', '#3f86a8', WOOD, 'saw', '파란 문과 동그란 창.'); b.box(-0.42, 0.42, -1.065, -1.04, 0.25, 1.96); D.put('bh_door'); c = D.new('bh_port', 'Porthole', '#ffd998', GLASS, 'cast'); c.prism(ngon(0.14, 8, 0, 0, 1.50), 'xz', 1.06, 0.02); D.put('bh_port')
b = D.new('bh_roof', 'Hut roof', '#a8553f', STEEL, 'bend', '골함석 지붕.'); [b.prism([[0, 2.98], [s * 1.24, 1.98], [s * 1.28, 2.05], [0, 3.09]][::-s], 'xz', -1.22, 2.40) for s in (-1, 1)]; D.put('bh_roof')
b = D.new('bh_deck', 'Hut floor and step', '#b9966c', WOOD, 'saw', '바닥 틀, 말뚝, 앞 디딤판.'); b.box(-1.05, 1.05, -1.40, 1.10, 0.14, 0.25); b.box(-0.5, 0.5, -1.72, -1.38, 0.0, 0.12); [b.box(x - 0.07, x + 0.07, y - 0.07, y + 0.07, -0.4, 0.15) for x in (-0.9, 0.9) for y in (-0.95, 0.95)]; D.put('bh_deck')
D.save()
