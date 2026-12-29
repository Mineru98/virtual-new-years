"""실내 놀이관: 양과 말이 도는 회전목마, 집게 기계, 작은 카트 경주로, 카운트다운 무대, 숨은 정령"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from roomkit import Room
from furnish import Kit
r = Room('arcade', tess=0.62); k = Kit(r)
X, Z, H = 9.5, 7.5, 5.6; NAVY = '#2f3566'; GOLD = '#e8b84a'; PINK = '#f29ab2'
k.shell(X, Z, H, '#7272b4', '#8a78a8', layer='stone', ceil='#343a70', door=0.0, base='#2c2f58', frame=GOLD, doorcolor='#c8456a', rough=0.4)
for i in range(40): r.ball((-8.6 + (i * 37 % 173) * 0.1, H - 0.05, -6.6 + (i * 53 % 131) * 0.1), 0.05, '#fff3c4', detail=1, glow=0.9, scale=(1, 0.4, 1))
for s in (-1, 1):
    for i in range(6): r.prism((s * 9.42, 0, -6.2 + i * 2.5), [(-1.1, 0), (1.1, 0), (1.1, 2.1), (0.78, 2.7), (0, 3.1), (-0.78, 2.7), (-1.1, 2.1)], 0.08, ['#f29ab2', '#f0c060', '#7fd0c8'][i % 3], plane='zy'); r.prism((s * 9.36, 0, -6.2 + i * 2.5), [(-0.9, 0), (0.9, 0), (0.9, 2.0), (0.62, 2.5), (0, 2.8), (-0.62, 2.5), (-0.9, 2.0)], 0.06, '#454a86', plane='zy')
# 회전목마의 바닥과 기둥, 지붕 (가운데 (-4, 0, -0.6))
C = (-4.2, -0.4)
r.cyl((C[0], 0, C[1]), 2.75, 0.14, '#8a4a6a', sides=40, layer='wood'); r.cyl((C[0], 3.05, C[1]), 2.75, 0.34, '#fbf3e2', sides=24); r.cyl((C[0], 3.39, C[1]), 2.8, 1.0, '#d8506a', top=0.12, sides=24)
for i in range(12): a = i * math.pi / 6; r.cyl((C[0] + math.cos(a) * 1.42, 3.4, C[1] + math.sin(a) * 1.42), 0.02, 0.98, GOLD, sides=5, metal=0.6) if False else None
for i in range(24):
    a = i * math.pi / 12; r.ball((C[0] + math.cos(a) * 2.76, 3.2, C[1] + math.sin(a) * 2.76), 0.07, ['#fff0c0', '#ffc6d4'][i % 2], detail=1, glow=0.9)
r.ball((C[0], 4.5, C[1]), 0.2, GOLD, metal=0.6, rough=0.3)
# 집게 기계
M = (5.6, -3.8)
r.box((M[0], 0, M[1]), (1.5, 0.95, 1.2), '#e2574a', bevel=0.05); r.box((M[0], 0.95, M[1]), (1.46, 0.05, 1.16), GOLD, metal=0.4)
for a in (-0.7, 0.7):
    for b in (-0.55, 0.55): r.box((M[0] + a, 1.0, M[1] + b), (0.06, 1.35, 0.06), '#f6ead2')
r.box((M[0], 2.35, M[1]), (1.56, 0.4, 1.26), '#e2574a', bevel=0.06); r.box((M[0], 2.42, M[1] + 0.64), (1.2, 0.24, 0.02), '#fff0c0', glow=0.7); r.box((M[0], 2.33, M[1]), (1.3, 0.02, 1.0), '#fff6dc', glow=0.5)
r.box((M[0], 0.62, M[1] + 0.66), (0.9, 0.2, 0.2), '#3a3f6a', bevel=0.02); r.cyl((M[0] - 0.2, 0.82, M[1] + 0.68), 0.018, 0.14, '#dfe3ea', sides=8); r.ball((M[0] - 0.2, 0.98, M[1] + 0.68), 0.05, '#f0c040', detail=2); r.cyl((M[0] + 0.2, 0.82, M[1] + 0.68), 0.05, 0.03, '#5fd0a0', sides=14, glow=0.4)
def sheep(x, y, z, s, c='#fbf3e2'):
    r.ball((x, y + 0.1 * s, z), 0.11 * s, c, detail=2, layer='fabric'); r.ball((x, y + 0.2 * s, z + 0.08 * s), 0.065 * s, '#f3d2b4', detail=1); r.ball((x, y + 0.25 * s, z + 0.06 * s), 0.06 * s, c, detail=1, layer='fabric')
for i in range(22): sheep(M[0] - 0.52 + (i % 7) * 0.17, 1.0 + (i // 14) * 0.12, M[1] - 0.36 + ((i // 7) % 3) * 0.3, 0.95, ['#fbf3e2', '#f7c6d2', '#cfe6f2', '#f6dfa0'][i % 4])
for i, (x, c) in enumerate(((7.6, '#5f8fe8'), (8.6, '#5fc0a0'))): r.box((x, 0, -5.9), (0.86, 2.0, 0.8), c, bevel=0.06); r.box((x, 1.12, -5.48), (0.68, 0.56, 0.03), '#23264a'); r.box((x, 1.16, -5.46), (0.62, 0.48, 0.02), ['#ffb0c8', '#b0f0d8'][i], glow=0.6); r.box((x, 0.88, -5.36), (0.76, 0.06, 0.34), '#23264a', tilt=(0.2, 0))
# 카트 경주로: 납작한 긴 원 (가운데 (4.6, 2.6))
T = (4.7, 2.6); pt = lambda t, q: (T[0] + math.copysign(1.9, math.cos(t)) * (abs(math.cos(t)) ** 0.6) * 1.0 + math.cos(t) * q, T[1] + math.sin(t) * (1.5 + q))
for i in range(48):
    a, b = i * math.pi / 24, (i + 1) * math.pi / 24
    r.prism((0, 0.004, 0), [pt(a, -0.48), pt(a, 0.48), pt(b, 0.48), pt(b, -0.48)], 0.02, '#8a8da6', plane='xz', layer='concrete')
    for w in (-0.54, 0.54): p, q = pt(a, w), pt(b, w); L = math.dist(p, q); r.box(((p[0] + q[0]) / 2, 0, (p[1] + q[1]) / 2), (0.1, 0.13, L + 0.04), ['#e2574a', '#fbf3e2'][i % 2], turn=math.atan2(q[0] - p[0], q[1] - p[1]))
r.cyl((T[0], 0, T[1]), 0.5, 0.22, '#5fae6a', top=0.42, sides=20, layer='grass'); r.box((T[0], 0.2, T[1]), (0.7, 0.62, 0.1), NAVY, bevel=0.02); r.box((T[0], 0.28, T[1] + 0.055), (0.6, 0.46, 0.02), '#ffd98a', glow=0.4)
# 무대
r.box((-0.2, 0, -6.4), (7.2, 0.4, 2.0), '#7a4a86', layer='wood'); r.box((-0.2, 0.4, -7.38), (7.2, 3.9, 0.12), '#26295a')
for i in range(11): r.prism((-3.4 + i * 0.64, 4.3, -6.2), [(-0.32, 0), (0.32, 0), (0, -0.44)], 0.03, [PINK, GOLD, '#7fd0c8', '#f6ead2'][i % 4])
for s in (-1, 1): r.box((-0.2 + s * 3.5, 0.4, -6.5), (0.5, 3.8, 0.4), GOLD, metal=0.3, bevel=0.05); [r.ball((-0.2 + s * 3.5, 0.8 + i * 0.5, -6.27), 0.08, '#fff0c0', detail=1, glow=0.9) for i in range(7)]
for i in range(9): r.cyl((-3.4 + i * 0.8, 0.4, -5.44), 0.06, 0.05, '#fff0c0', sides=10, glow=0.8)
k.rug(-0.2, -4.4, 3.4, 1.4, '#c8456a', '#f2c6d0')
# 입구의 안내대와 풍선, 의자
k.counter(-3.6, 6.4, 2.2, 0.6, 1.0, '#c8456a', '#fbf3e2', turn=math.pi)
for i in range(9): a = i * 2.4; r.ball((-2.1 + math.cos(a) * 0.24, 2.3 + (i % 3) * 0.26, 6.4 + math.sin(a) * 0.24), 0.17, [PINK, GOLD, '#7fd0c8', '#a89af0'][i % 4], scale=(1, 1.15, 1), rough=0.25); r.tube([(-2.1 + math.cos(a) * 0.24, 2.12 + (i % 3) * 0.26, 6.4 + math.sin(a) * 0.24), (-2.1, 1.0, 6.4)], 0.004, '#f6ead2', sides=3)
for x in (-7.9, -6.9): k.stool(x, 4.6, 0.45, '#f0c060')
k.round(-7.4, 5.3, 0.44, 0.72, '#fbf3e2', NAVY)
for x, z, w, c in ((-4.2, -0.4, 546, '#ffd8b0'), (5.2, -2.4, 315, '#ffcfe0'), (4.7, 2.6, 399, '#ffe6c0'), (-0.2, -5.2, 399, '#ffd0a0'), (0, 5.0, 357, '#ffe0c4'), (-7.0, 5.0, 189, '#d0d8ff'), (7.8, 5.6, 189, '#ffd0e0')): r.lamp((x, 3.0 if x == -4.2 else 4.4, z), c, w, 0.4)
# 움직이는 것: 회전목마의 도는 부분 (양 셋, 말 셋이 번갈아)
def animal(cx, cz, turn, kind, tone):
    l = k.local(cx, cz, turn, 0.14); y = 0.62; w = '#fbf3e2'
    l.cyl((0, 0, 0.0), 0.028, 2.9, GOLD, sides=8, metal=0.7, rough=0.3)
    if kind == 'sheep':
        for i in range(9): a = i * 2.4; l.ball((math.cos(a) * 0.15, y + 0.02 + 0.1 * math.sin(i * 1.7), -0.3 + i * 0.075), 0.23, w, detail=2, layer='fabric')
        l.ball((0, y + 0.3, 0.5), 0.17, '#f3d2b4', scale=(0.85, 1, 1.15), detail=2); l.ball((0, y + 0.44, 0.44), 0.16, w, detail=2, layer='fabric')
        for s in (-1, 1): l.tube([(s * 0.13, y + 0.42, 0.44), (s * 0.27, y + 0.44, 0.38), (s * 0.3, y + 0.3, 0.46), (s * 0.22, y + 0.26, 0.52)], 0.045, '#c9a06a', sides=6); l.ball((s * 0.08, y + 0.33, 0.64), 0.022, '#2a2320', detail=1)
        legs = [(-0.13, -0.24), (0.13, -0.24), (-0.13, 0.28), (0.13, 0.28)]; lc = '#e8c4a0'
    else:
        l.ball((0, y, 0), 0.25, w, scale=(0.86, 0.9, 1.75), detail=3); l.tube([(0, y + 0.08, 0.3), (0, y + 0.36, 0.5), (0, y + 0.54, 0.56)], 0.12, w, sides=10); l.ball((0, y + 0.56, 0.68), 0.12, w, scale=(0.85, 0.9, 1.7), detail=2)
        for i in range(6): l.ball((0, y + 0.66 - i * 0.09, 0.5 - i * 0.055), 0.075, tone, detail=1, scale=(0.6, 1, 1))
        l.tube([(0, y + 0.1, -0.42), (0, y + 0.1, -0.58), (0, y - 0.2, -0.66)], 0.07, tone, sides=7)
        for s in (-1, 1): l.ball((s * 0.09, y + 0.6, 0.74), 0.02, '#2a2320', detail=1); l.cyl((s * 0.06, y + 0.66, 0.57), 0.03, 0.1, w, top=0.005, sides=6)
        legs = [(-0.13, -0.3), (0.13, -0.3), (-0.13, 0.3), (0.13, 0.3)]; lc = w
    for i, (a, b) in enumerate(legs): l.tube([(a, y - 0.12, b), (a, y - 0.34, b + (0.12 if i % 2 else -0.1)), (a, y - 0.5, b + (0.02 if i % 2 else 0.04))], 0.045, lc, sides=7); l.cyl((a, y - 0.54, b + 0.03), 0.055, 0.07, '#6a4a3a', sides=8)
    l.box((0, y + 0.2, -0.06), (0.36, 0.07, 0.42), tone, layer='fabric', bevel=0.03); l.box((0, y + 0.24, -0.27), (0.34, 0.14, 0.06), GOLD, metal=0.4, bevel=0.02)
with r.part('carousel', (C[0], 0.14, C[1])):
    r.cyl((C[0], 0.14, C[1]), 2.6, 0.05, '#f0dcb8', sides=40, layer='wood'); r.cyl((C[0], 0.19, C[1]), 0.62, 2.86, '#f6e6d0', sides=16)
    for i in range(8): a = i * math.pi / 4; r.box((C[0] + math.cos(a) * 0.6, 0.7, C[1] + math.sin(a) * 0.6), (0.34, 1.5, 0.05), ['#f29ab2', '#7fd0c8'][i % 2], turn=math.pi / 2 - a, bevel=0.02)
    for i, tone in enumerate(['#e2574a', '#5f8fe8', '#f0a03c']):
        for q, kind in ((1.45, 'horse'), (2.15, 'sheep')):
            a = i * 2 * math.pi / 3; animal(C[0] + math.cos(a) * q, C[1] - math.sin(a) * q, a, kind, tone)
with r.part('claw', (M[0], 2.32, M[1])):
    r.cyl((M[0], 1.86, M[1]), 0.012, 0.46, '#dfe3ea', sides=6, metal=0.8); r.cyl((M[0], 1.78, M[1]), 0.07, 0.1, '#c9ced6', sides=14, metal=0.8, rough=0.25)
    for i in range(3): a = i * 2.094; r.tube([(M[0] + math.cos(a) * 0.05, 1.8, M[1] + math.sin(a) * 0.05), (M[0] + math.cos(a) * 0.16, 1.7, M[1] + math.sin(a) * 0.16), (M[0] + math.cos(a) * 0.1, 1.56, M[1] + math.sin(a) * 0.1)], 0.014, '#dfe3ea', sides=6, metal=0.8)
with r.part('prize', (M[0], 1.5, M[1])): sheep(M[0], 1.34, M[1], 1.5)
def kart(x, z, turn, c):
    l = k.local(x, z, turn); l.box((0, 0.1, 0), (0.6, 0.2, 1.1), c, bevel=0.06); l.box((0, 0.12, 0.6), (0.42, 0.16, 0.24), c, bevel=0.05); l.box((0, 0.26, -0.34), (0.5, 0.36, 0.1), '#2c2f58', layer='fabric', bevel=0.03); l.tube([(0, 0.3, 0.34), (0, 0.44, 0.22)], 0.02, '#2c2f58', sides=6); l.cyl((0, 0.42, 0.22), 0.1, 0.02, '#2c2f58', sides=14)
    for a in (-0.32, 0.32):
        for b in (-0.36, 0.4): l.cyl((a, 0.12, b), 0.12, 0.1, '#23262e', axis='x', sides=14)
    l.ball((0, 0.24, 0.72), 0.05, '#fff0c0', detail=1, glow=0.7)
with r.part('kart-a', (1.4, 0, 6.0)): kart(1.4, 6.0, 0, '#e2574a')
with r.part('kart-b', (0.2, 0, 6.0)): kart(0.2, 6.0, 0, '#4f7fd8')
with r.part('sprite', (0, 0, 0)):
    r.ball((0, 0.13, 0), 0.13, '#b8f0d8', detail=2, glow=0.5); r.ball((0, 0.3, 0), 0.05, '#fff3c4', detail=1, glow=1); r.tube([(0, 0.24, 0), (0.02, 0.28, 0)], 0.008, '#7fd0b0', sides=4)
    for s in (-1, 1): r.ball((s * 0.045, 0.15, 0.115), 0.016, '#2c2f58', detail=1); r.ball((s * 0.14, 0.12, 0), 0.04, '#b8f0d8', detail=1, glow=0.5)
r.save('room-arcade')
