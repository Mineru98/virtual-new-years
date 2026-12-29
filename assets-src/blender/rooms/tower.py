"""해맞이 전망대: 세 면이 유리인 높은 층. 창가 식탁, 유리 바닥, 누워서 보는 천장, 해 보는 자리"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from roomkit import Room, V
from mathutils import Vector
from furnish import Kit
r = Room('tower', tess=0.6); k = Kit(r)
X, Z, H = 8.0, 6.0, 4.2; ST = '#59616e'; DK = '#2c3346'
holes = {'n': [(0.25 + i * 2.6, 2.45, 0.35, 3.3) for i in range(6)], 'e': [(0.25 + i * 2.35, 2.15, 0.35, 3.3) for i in range(5)], 'w': [(0.25 + i * 2.35, 2.15, 0.35, 3.3) for i in range(5)]}
# 바닥은 유리 자리를 비워 둔다
look = dict(layer='stone', rough=0.28)
r._face((V(-X, 0, -Z), Vector((1, 0, 0)), Vector((0, -1, 0))), Vector((0, 0, 1)), '#8f8f98', look, [(0.9, 2.6, 1.2, 6.4)], (2 * X, 2 * Z))
r._face((V(-X, H, -Z), Vector((1, 0, 0)), Vector((0, -1, 0))), Vector((0, 0, -1)), '#3a4258', dict(layer='plaster', rough=0.9), [(6.2, 5.4, 2.6, 5.4)], (2 * X, 2 * Z))
r.wall(-X, -Z, X, -Z, H, '#d8dde6', holes=holes['n']); r.wall(X, -Z, X, Z, H, '#d8dde6', holes=holes['e']); r.wall(-X, Z, -X, -Z, H, '#d8dde6', holes=holes['w'])
door = (X - 5.2 - 0.7, 1.4, 0.0, 2.4); r.wall(X, Z, -X, Z, H, '#4a5470', holes=[door])
r.box((5.2, 0, Z + 0.14), (1.4, 2.4, 0.06), '#aab4c4', metal=0.7, rough=0.3); r.box((5.2, 0, Z + 0.1), (0.02, 2.4, 0.03), DK)
for s in (-1, 1): r.box((5.2 + s * 0.77, 0, Z - 0.02), (0.14, 2.5, 0.1), ST, metal=0.5)
r.box((5.2, 2.4, Z - 0.02), (1.7, 0.14, 0.1), ST, metal=0.5); r.box((5.2, 2.58, Z - 0.04), (0.5, 0.2, 0.04), '#ffd98a', glow=0.5)
for s in 'new': k.panes(X, Z, s, holes[s], ST, bars=(1, 1), r=0.04)
for p, q in (((-X, -Z), (X, -Z)), ((X, -Z), (X, Z)), ((-X, Z), (-X, -Z))):
    d = 0.35; m = ((p[0] + q[0]) / 2 * (1 - d / 8 if p[0] == q[0] else 1), (p[1] + q[1]) / 2 * (1 - d / 6 if p[1] == q[1] else 1)); L = math.dist(p, q) - 0.7
    r.box((m[0], 0.95, m[1]), (L if p[1] == q[1] else 0.05, 0.05, 0.05 if p[1] == q[1] else L), '#cfd6e0', metal=0.8, rough=0.25)
    for i in range(int(L / 1.6) + 1): t = -L / 2 + i * L / int(L / 1.6); r.cyl((m[0] + (t if p[1] == q[1] else 0), 0, m[1] + (0 if p[1] == q[1] else t)), 0.02, 0.95, '#cfd6e0', sides=6, metal=0.8)
# 유리 바닥의 틀: x -7.1..-4.5, z -4.8..1.6
for i in range(5): r.box((-5.8, -0.1, -4.8 + i * 1.6), (2.7, 0.12, 0.1), ST, metal=0.6, rough=0.35)
for x in (-7.1, -5.8, -4.5): r.box((x, -0.1, -1.6), (0.1, 0.12, 6.5), ST, metal=0.6, rough=0.35)
for z in (-4.95, 1.75): r.box((-5.8, 0, z), (2.9, 0.02, 0.12), '#ffd98a', glow=0.35)
# 천장의 우물: x -1.8..3.6, z -3.4..2.0
for s in (-1, 1): r.box((0.9 + s * 2.75, H - 0.02, -0.7), (0.1, 0.5, 5.6), DK); r.box((0.9, H - 0.02, -0.7 + s * 2.75), (5.6, 0.5, 0.1), DK)
for s in (-1, 1): r.box((0.9 + s * 2.66, H + 0.02, -0.7), (0.04, 0.06, 5.3), '#a8c8ff', glow=0.7); r.box((0.9, H + 0.02, -0.7 + s * 2.66), (5.3, 0.06, 0.04), '#a8c8ff', glow=0.7)
# 누워서 보는 자리
r.cyl((0.9, 0, -0.7), 1.75, 0.36, '#4a5a80', sides=40, layer='fabric', bevel=0.05); r.cyl((0.9, 0.36, -0.7), 1.62, 0.05, '#6f82ac', sides=40, layer='fabric', bevel=0.02)
for x, c in ((0.4, '#f0c98a'), (1.4, '#f0a8b0')): r.cushion((x, 0.4, 0.3), (0.62, 0.18, 0.4), c)
# 창가 식탁: 동쪽
k.round(5.9, -2.6, 0.56, 0.72, '#f4efe4', DK, layer='fabric'); 
for s in (-1, 1): k.chair(5.9, -2.6 + s * 1.0, math.pi if s > 0 else 0, '#8f2f3a', DK)
k.plate(5.9, 0.72, -2.92, 0.15); k.plate(5.9, 0.72, -2.28, 0.15); r.cyl((5.9, 0.72, -2.6), 0.045, 0.08, '#dfe8ee', sides=12, rough=0.1); r.ball((5.9, 0.83, -2.6), 0.02, '#ffd27a', scale=(1, 1.8, 1), detail=1, glow=1)
for s in (-1, 1): r.lathe((6.2, 0.72, -2.6 + s * 0.26), [(0, 0.0), (0.04, 0.0), (0.006, 0.012), (0.006, 0.09), (0.04, 0.13), (0.045, 0.2), (0.035, 0.2), (0, 0.1)], '#dfe8ee', sides=10, rough=0.08)
r.lathe((5.62, 0.72, -2.6), [(0, 0), (0.035, 0), (0.03, 0.14), (0.04, 0.16), (0, 0.16)], '#8fa7c0', sides=10); [r.ball((5.62 + 0.04 * math.cos(a), 0.93, -2.6 + 0.04 * math.sin(a)), 0.035, '#e2414f', detail=1) for a in range(4)]
k.round(5.9, 1.8, 0.5, 0.72, '#f4efe4', DK, layer='fabric')
for s in (-1, 1): k.chair(5.9, 1.8 + s * 0.95, math.pi if s > 0 else 0, '#8f2f3a', DK)
# 해 보는 긴 의자: 북쪽 창 (망원경 둘)
k.sofa(-1.2, -3.6, math.pi, 1.9, '#c98a5a', '#dfa878')
for x in (1.3, -3.2): r.cyl((x, 0, -5.2), 0.16, 0.05, DK, sides=14); r.cyl((x, 0.05, -5.2), 0.035, 0.95, '#aab4c4', sides=8, metal=0.7); r.box((x, 1.0, -5.2), (0.24, 0.2, 0.42), '#e8b04a', metal=0.4, rough=0.35, bevel=0.04, tilt=(-0.1, 0)); [r.cyl((x + s * 0.06, 1.12, -5.44), 0.045, 0.1, DK, axis='z', sides=10) for s in (-1, 1)]
# 매표대와 화분
k.counter(1.6, 5.2, 2.6, 0.6, 1.0, '#4a5470', '#e8ecf2', turn=math.pi); r.box((1.6, 1.0, 5.2), (0.5, 0.3, 0.05), DK, tilt=(0.3, 0)); r.box((1.6, 1.35, 5.86), (2.4, 1.3, 0.05), '#26304a'); r.ball((1.6, 1.95, 5.82), 0.3, '#ffb45a', scale=(1, 1, 0.1), glow=0.5); r.box((1.6, 1.42, 5.82), (2.2, 0.42, 0.03), '#3f6a94')
for x, z in ((-7.3, 5.2), (7.3, 5.2), (-2.6, 5.3)): k.plant(x, z, 1.2, pot='#d8dde6')
k.rug(-1.2, -3.9, 3.4, 2.2, '#3a4a70', '#8a9ac0')
for x, z in ((5.9, -2.6), (5.9, 1.8)): k.pendant(x, z, 2.6, H, '#ffe6c0', 0.2, watts=70)
for x, z in ((-5.8, 3.4), (-2, 3.6), (2.2, 3.8), (5.2, 4.4), (-1.2, -4.4), (-5.8, -5.3)): r.cyl((x, H - 0.03, z), 0.12, 0.03, '#fff1cf', sides=12, glow=0.6); r.lamp((x, H - 0.35, z), '#ffd9ac', 90, 0.2)
r.panel((0.9, H + 0.35, -0.7), (4.6, 4.6), '#9fb8ff', 130)
with r.part('dishes', (5.9, 0.73, -2.6)):
    for s in (-1, 1): z = -2.6 + s * 0.32; r.ball((5.9, 0.765, z), 0.06, '#8a4a30', scale=(1.2, 0.5, 0.9), detail=2); r.ball((5.83, 0.755, z + 0.05), 0.028, '#5f9a48', detail=1); r.ball((5.97, 0.755, z - 0.04), 0.03, '#f0a03c', detail=1); r.ball((5.96, 0.755, z + 0.05), 0.022, '#c8302f', detail=1)
r.save('room-tower')
