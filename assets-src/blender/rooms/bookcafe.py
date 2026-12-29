"""한옥 서점 카페: 책으로 두른 벽, 다이어리 큰 상, 커피 내리는 자리, 연하장 책상, 아랫목 운세 자리"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from roomkit import Room
from furnish import Kit
r = Room('bookcafe'); k = Kit(r)
X, Z, H = 6.8, 5.0, 3.5; DK = '#5a3b2a'; W = '#a87048'; PAPER = '#f7efdf'
hb = {'s': [(1.0, 3.6, 0.5, 2.0), (9.0, 3.4, 0.5, 2.0)], 'e': [(6.2, 2.8, 0.6, 1.8)]}
k.shell(X, Z, H, '#efe4ce', '#b98558', ceil='#ead9ba', holes=hb, door=0.0, base=DK, frame=DK, doorcolor=DK, rough=0.38)
for s, b in (('s', (8, 5)), ('e', (7, 5))): k.panes(X, Z, s, hb[s], DK, bars=b, r=0.012)
k.beams(X, Z, H, DK, 2.2, 0.22)
for i in range(16): r.box((0, H - 0.09, -4.7 + i * 0.63), (13.6, 0.08, 0.08), '#8a6243', layer='wood')
for x in (-6.7, -2.3, 2.3, 6.7): r.box((x, 0, -4.9), (0.2, H, 0.2), DK, layer='wood', bevel=0.02)
# 책장: 북쪽과 서쪽
for i in range(3): k.shelf(-4.5 + i * 2.18 + (0.15 if i else 0), -4.78, 2.1, 2.7, 0.36, 0, W, rows=6, fill='books', seed=i + 1, wide=1.6)
for i in range(2): k.shelf(-6.58, -2.6 + i * 2.1, 2.0, 2.7, 0.36, math.pi / 2, W, rows=6, fill='books', seed=i + 5, wide=1.6)
r.box((-1.4, 0, -4.15), (0.5, 0.05, 0.12), W, layer='wood'); [r.tube([(-1.62 + s * 0.44, 0, -4.05), (-1.62 + s * 0.44, 2.4, -4.55)], 0.03, W, sides=6, layer='wood') for s in (0, 1)]; [r.tube([(-1.62, 0.35 + i * 0.4, -4.12 - i * 0.083), (-1.18, 0.35 + i * 0.4, -4.12 - i * 0.083)], 0.02, W, sides=5, layer='wood') for i in range(5)]
# 다이어리 큰 상
k.table(-1.7, -0.6, 2.4, 1.1, 0.72, W); 
for s in (-1, 1): k.chair(-1.7 + s * 0.45, 0.35, math.pi, ['#5f7a6a', '#c98a5a'][s > 0], DK)
for s in (-1, 1): x = -1.7 + s * 0.45; r.box((x, 0.72, -0.3), (0.4, 0.02, 0.28), ['#3f6a5a', '#b5654f'][s > 0], bevel=0.005); r.box((x, 0.74, -0.3), (0.37, 0.012, 0.25), '#fdf8ec'); r.box((x, 0.752, -0.3), (0.004, 0.002, 0.25), '#c9b99a')
r.cyl((-1.7, 0.72, -0.75), 0.05, 0.11, '#4f7391', sides=12); [r.cyl((-1.72 + i * 0.02, 0.76, -0.75), 0.006, 0.16, c, sides=5) for i, c in enumerate(['#e2574a', '#f0c040', '#5fae8a'])]; r.lathe((-2.5, 0.72, -0.8), [(0, 0), (0.06, 0), (0.05, 0.15), (0.06, 0.18), (0, 0.18)], '#e8dcc6', sides=12); [r.tube([(-2.5, 0.88, -0.8), (-2.5 + math.cos(a) * 0.1, 1.15, -0.8 + math.sin(a) * 0.1)], 0.006, '#6b8a4a', sides=4) for a in range(5)]; [r.ball((-2.5 + math.cos(a) * 0.1, 1.17, -0.8 + math.sin(a) * 0.1), 0.035, '#f7d9e0', detail=1) for a in range(5)]
# 커피 자리: 북동쪽
k.counter(4.4, -3.5, 3.4, 0.8, 0.95, '#7a5236', '#e8dcc6'); r.box((5.4, 0.95, -3.65), (0.7, 0.42, 0.45), '#c9ced3', metal=0.6, rough=0.3, bevel=0.03); r.box((5.4, 1.37, -3.65), (0.5, 0.06, 0.4), DK)
r.cyl((4.0, 0.95, -3.45), 0.11, 0.02, DK, sides=16); r.cyl((4.08, 0.95, -3.6), 0.012, 0.42, '#b8743a', sides=6, metal=0.6); r.box((4.04, 1.34, -3.5), (0.12, 0.02, 0.22), '#b8743a', metal=0.6); r.lathe((4.0, 1.2, -3.42), [(0.02, 0), (0.1, 0.13), (0.092, 0.13), (0.015, 0.01)], '#f7f3ea', sides=16); r.lathe((4.0, 0.97, -3.42), [(0, 0), (0.075, 0), (0.08, 0.1), (0.05, 0.15), (0, 0.02)], '#e6eef2', sides=16, rough=0.06)
r.cyl((3.2, 0.95, -3.45), 0.2, 0.02, '#e8dcc6', sides=20); r.cyl((3.2, 0.97, -3.45), 0.15, 0.1, '#fdf6ea', sides=20); [r.ball((3.2 + math.cos(a) * 0.1, 1.09, -3.45 + math.sin(a) * 0.1), 0.035, '#e0312f', detail=1) for a in range(6)]
k.shelf(4.4, -4.8, 3.4, 1.0, 0.26, 0, W, rows=2, fill='jars', y=1.6, seed=12); [k.stool(3.7 + i * 0.7, -2.65, 0.6, '#c98a5a') for i in range(2)]
# 연하장 책상: 동쪽 창가
k.table(5.7, 1.4, 2.0, 0.8, 0.74, W, turn=math.pi / 2); [k.stool(4.9, 1.4 + s * 0.42, 0.45, ['#7faea4', '#c98a5a'][s > 0]) for s in (-1, 1)]
for z in (0.98, 1.82): r.box((5.6, 0.74, z), (0.3, 0.006, 0.42), '#fdf8ec', turn=0.05)
r.box((5.95, 0.74, 1.4), (0.18, 0.05, 0.26), '#2a2726', bevel=0.01); [r.cyl((5.95, 0.74, 0.6 + i * 0.05), 0.02, 0.03, c, sides=10) for i, c in enumerate(['#e2574a', '#f0c040', '#5fae8a', '#3f6fae'])]
# 아랫목: 남서쪽 낮은 마루
r.box((-4.6, 0, 3.1), (4.0, 0.28, 3.0), W, layer='wood', bevel=0.02); r.box((-4.6, 0.28, 3.1), (3.7, 0.02, 2.7), '#e8d2a0', layer='fabric'); r.box((-4.6, 0.46, 3.1), (1.1, 0.04, 0.7), DK, layer='wood', bevel=0.012)
for a in (-1, 1):
    for b in (-1, 1): r.box((-4.6 + a * 0.48, 0.3, 3.1 + b * 0.28), (0.05, 0.17, 0.05), DK, layer='wood')
for s in (-1, 1): k.mat(-4.6 + s * 0.42, 3.85, color=['#8a4a5a', '#4f7391'][s > 0], y=0.3)
r.box((-4.6, 0.5, 3.05), (0.36, 0.05, 0.26), '#c8a060', bevel=0.004); k.cup(-5.0, 0.5, 3.0, '#8fa7a0', '#d8b060', 1.3); k.cup(-4.2, 0.5, 3.0, '#8fa7a0', '#d8b060', 1.3)
for x, z, w in ((-1.7, -0.5, 92), (4.4, -2.7, 80), (5.0, 1.4, 66), (-4.6, 2.9, 66), (1.4, 2.0, 80), (-4.4, -2.6, 60)): k.lantern(x, 2.45, z, 0.24, '#fdf0d2', 0.35, H); r.lamp((x, 2.2, z), '#ffd3a0', w, 0.2)
k.plant(6.2, -1.2, 1.0, pot='#8fa7a0'); k.plant(2.4, 4.5, 1.1, pot='#e8dcc6'); k.rug(1.7, 1.2, 2.4, 1.8, '#8a4a3a', '#e0c898'); k.sofa(1.7, 1.2, math.pi, 1.6, '#5f7a6a', '#7f9a88')
with r.part('coffee', (4.0, 0.975, -3.42)): r.cyl((4.0, 0.975, -3.42), 0.068, 0.07, '#5a3018', sides=16, rough=0.1); [k.cup(3.62 + i * 0.12, 0.95, -3.25, '#f7f3ea', '#5a3018', 1.3) for i in range(2)]
with r.part('gift', (-1.7, 0.75, -0.55)): r.box((-1.7, 0.76, -0.62), (0.26, 0.05, 0.34), '#ecc698', turn=0.2, bevel=0.004); r.box((-1.7, 0.765, -0.62), (0.05, 0.052, 0.35), '#e2402f', turn=0.2); r.ball((-1.7, 0.83, -0.62), 0.035, '#c8302f', scale=(1.6, 0.6, 1), detail=1)
r.save('room-bookcafe')
