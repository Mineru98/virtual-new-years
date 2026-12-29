"""별 언덕 천문대 안: 돔 지붕 아래의 큰 망원경, 눕는 의자, 달 표면 모형, 별 지도 책상. 천장의 별은 게임에서 그린다"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from roomkit import Room
from furnish import Kit
r = Room('dome', tess=0.55); k = Kit(r)
R, H = 6.4, 2.6; NV = '#2c3a5c'; BR = '#c9a24a'; N = 28
P = [(math.cos(i * 2 * math.pi / N) * R, math.sin(i * 2 * math.pi / N) * R) for i in range(N)]
r.prism((0, -0.06, 0), [(a, b) for a, b in P], 0.06, '#6a5a52', plane='xz', layer='wood')
gate = 7   # 문은 남쪽(+z)
for i in range(N):
    a, b = P[i], P[(i + 1) % N]; L = math.dist(a, b)
    # (x0,z0)->(x1,z1)에서 오른쪽이 안쪽이 되게 거꾸로 잇는다
    if i in (gate - 1, gate): continue
    r.wall(b[0], b[1], a[0], a[1], H, '#c9cede', thick=0.1); m = ((a[0] + b[0]) / 2 * 0.985, (a[1] + b[1]) / 2 * 0.985); t = math.atan2(m[0], m[1])
    r.box((m[0], 0, m[1]), (L, 0.9, 0.05), NV, layer='wood', turn=t); r.box((m[0], 0.9, m[1]), (L, 0.05, 0.1), BR, turn=t, metal=0.5, rough=0.4)
    if i % 3 == 0: r.box((m[0], 1.35, m[1]), (0.7, 0.8, 0.05), '#1c2746', turn=t); [r.ball((m[0] * 0.988 + math.cos(-t) * (q % 3 - 1) * 0.2, 1.5 + (q * 5 % 7) * 0.08, m[1] * 0.988 + math.sin(-t) * (q % 3 - 1) * 0.2), 0.02, '#ffe6a0', detail=1, glow=0.9) for q in range(6)]
a, b = P[gate - 1], P[gate + 1]; r.wall(b[0], b[1], a[0], a[1], H, '#c9cede', holes=[(math.dist(a, b) / 2 - 0.7, 1.4, 0, 2.25)]); r.box((0, 0, R + 0.1), (1.4, 2.25, 0.06), NV, layer='wood'); r.box((0, 0.9, R + 0.05), (0.8, 1.0, 0.03), '#ffdca0', glow=0.2); r.box((0, 2.25, R - 0.2), (1.7, 0.14, 0.12), BR, metal=0.5)
r.tube([(p[0] * 0.99, H, p[1] * 0.99) for p in P], 0.09, BR, closed=True, sides=6, metal=0.6, rough=0.35)
for i in range(24): a = i * math.pi / 12; r.box((math.cos(a) * 6.2, H + 0.02, math.sin(a) * 6.2), (0.24, 0.04, 0.05), '#8fb0ff', turn=math.pi / 2 - a, glow=0.8)
# 망원경 받침: 북쪽
r.cyl((0, 0, -2.6), 1.5, 0.18, NV, sides=30, layer='wood', bevel=0.02); r.cyl((0, 0.18, -2.6), 0.55, 0.12, '#59616e', sides=24, metal=0.5); r.cyl((0, 0.3, -2.6), 0.28, 1.2, '#dfe3ea', top=0.2, sides=20, rough=0.35); r.cyl((0, 1.5, -2.6), 0.26, 0.18, BR, sides=20, metal=0.6, rough=0.3)
r.box((0.9, 0.18, -1.7), (0.6, 0.35, 0.5), W := '#8a5a35', layer='wood', bevel=0.02)
# 눕는 의자: 가운데 남쪽
for s in (-1, 1):
    l = k.local(s * 0.55, 1.5, math.pi); l.box((0, 0.22, 0.25), (0.78, 0.14, 0.9), '#8a3a4a', layer='fabric', bevel=0.05); l.box((0, 0.3, -0.52), (0.78, 0.16, 0.95), '#8a3a4a', layer='fabric', bevel=0.05, tilt=(-0.75, 0)); l.box((0, 0, 0.1), (0.6, 0.22, 0.7), '#2a2f3e', bevel=0.02); l.box((0, 0.1, 0.92), (0.7, 0.12, 0.5), '#8a3a4a', layer='fabric', bevel=0.04)
r.box((0, 0, 1.5), (0.16, 0.5, 0.8), '#2a2f3e', bevel=0.02); r.ball((0, 0.62, 1.4), 0.13, '#1c2746', detail=2); [r.ball((math.cos(q * 2.4) * 0.12, 0.62 + 0.1 * math.sin(q * 1.7), 1.4 + math.sin(q * 2.4) * 0.07), 0.012, '#ffe6a0', detail=0, glow=1) for q in range(12)]
# 달 표면: 동쪽
r.cyl((4.0, 0, 0.6), 1.9, 0.12, '#59616e', sides=30); 
import random; rnd = random.Random(5)
r.cyl((4.0, 0.12, 0.6), 1.8, 0.06, '#c4c4c0', sides=34, layer='sand')
for i in range(11): a = i * 2.4 + 0.5; q = 1.5 * math.sqrt((i + 0.5) / 11); s = 0.1 + (i * 7 % 5) * 0.035; r.lathe((4.0 + math.cos(a) * q, 0.18, 0.6 + math.sin(a) * q), [(s * 1.6, 0.0), (s * 1.12, 0.024), (s * 0.8, 0.009), (0, 0.004)], '#c4c4c0', sides=14, layer='sand')
r.ball((4.9, 1.95, -0.7), 0.42, '#3f7fb8', detail=3, glow=0.25); [r.ball((4.9 + math.cos(q * 2.1) * 0.3, 1.95 + math.sin(q * 1.3) * 0.28, -0.7 + math.sin(q * 2.1) * 0.24), 0.17, ['#5f9a58', '#e8f0f4'][q % 2], scale=(1, 0.7, 0.8), detail=1, glow=0.2) for q in range(7)]; r.cyl((4.9, 2.36, -0.7), 0.006, 2.4, '#3a3f50', sides=4)
r.cyl((5.2, 0.18, 1.6), 0.012, 0.9, '#dfe3ea', sides=6); r.box((5.0, 0.8, 1.6), (0.4, 0.26, 0.012), '#f0a878'); r.ball((5.0, 0.93, 1.6), 0.07, '#fff0c0', scale=(1, 1, 0.2), detail=2)
# 별 지도 책상과 책장: 서쪽
k.table(-4.6, 0.6, 0.9, 1.8, 0.76, W); r.box((-4.6, 0.76, 0.6), (0.7, 0.008, 1.4), '#1c2746'); [r.ball((-4.6 + math.cos(q * 2.4) * 0.08 * (q % 4 + 1), 0.772, 0.6 + math.sin(q * 2.4) * 0.15 * (q % 4 + 1)), 0.014, '#ffe6a0', detail=0, glow=0.6) for q in range(18)]
for z in (0.15, 1.05): k.stool(-3.85, z, 0.45, '#8a3a4a')
r.lathe((-4.8, 0.76, -0.1), [(0, 0), (0.09, 0), (0.02, 0.03), (0.02, 0.1), (0, 0.1)], BR, sides=12, metal=0.6); r.ball((-4.8, 0.97, -0.1), 0.13, '#3f7fb8', detail=2)
k.shelf(-4.55, -3.6, 1.9, 1.9, 0.32, 0.9, W, rows=4, fill='books', seed=8)
k.plant(4.2, -3.9, 1.1, pot=NV); k.plant(-3.6, 4.3, 0.9, pot=NV)
for x, z, w in ((-4.0, 0.6, 170), (3.6, 1.2, 130), (0, -1.6, 190), (0, 4.4, 170), (-2.8, -3.6, 110), (3.4, -3.0, 110)): r.lamp((x, 2.35, z), '#ffcf9a' if x <= 0 else '#cfdcff', w, 0.25)
r.spot((2.4, 2.5, 1.8), (4.2, 0.2, 0.4), '#e8f0ff', 130, 70)
with r.part('tube', (0, 1.72, -2.6)):
    r.cyl((0, 1.72, -2.85), 0.24, 2.3, '#f3f4f6', axis='z', sides=26, rough=0.3); r.cyl((0, 1.72, -4.0), 0.28, 0.3, BR, axis='z', sides=26, metal=0.6, rough=0.3); r.cyl((0, 1.72, -4.12), 0.22, 0.08, '#1c2a4a', axis='z', sides=24, rough=0.06); r.cyl((0, 1.72, -1.6), 0.13, 0.4, '#59616e', axis='z', sides=18, metal=0.5); r.cyl((0, 1.72, -1.32), 0.06, 0.24, '#23262e', axis='z', sides=14)
    for z in (-3.2, -2.3): r.cyl((0, 1.72, z), 0.255, 0.07, BR, axis='z', sides=26, metal=0.6)
    r.cyl((0.22, 2.02, -2.4), 0.05, 0.8, '#59616e', axis='z', sides=12, metal=0.5); r.cyl((0, 1.72, -2.6), 0.07, 0.72, '#59616e', axis='x', sides=14, metal=0.6)
with r.part('steps', (4.0, 0.2, 0.9)):
    for i in range(6): s = -1 if i % 2 else 1; x, z = 3.0 + i * 0.3, 0.9 + s * 0.1 - 0.05 * i; r.box((x, 0.2, z), (0.22, 0.008, 0.11), '#8a8a8a', glow=0.12); [r.box((x - 0.07 + q * 0.035, 0.208, z), (0.014, 0.004, 0.09), '#b8b8b4', glow=0.2) for q in range(5)]
r.save('room-dome')
