"""산사의 법당: 촛불 공양대, 명상 방석, 작은 종, 가운데 돌탑, 떡국 상. 불상 대신 연꽃 등과 산 그림을 모셨다."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from roomkit import Room
from furnish import Kit
r = Room('temple'); k = Kit(r)
X, Z, H = 6.8, 5.8, 4.6; RED, GRN, WOOD, GOLD = '#a8402f', '#3f7a68', '#7a4f30', '#d9ab4c'
win = {'e': [(1.2, 2.4, 0.6, 2.0), (7.6, 2.4, 0.6, 2.0)], 'w': [(1.2, 2.4, 0.6, 2.0), (7.6, 2.4, 0.6, 2.0)]}
k.shell(X, Z, H, '#ecd9b4', '#8f6238', ceil='#5a7a6a', holes=win, door=0.0, base=RED, frame=RED, doorcolor=RED, rough=0.35)
for s in 'ew': k.panes(X, Z, s, win[s], '#6a4a34', bars=(8, 6), r=0.012)
# 기둥, 단청 띠, 우물천장
for x in (-6.6, -2.3, 2.3, 6.6):
    for z in (-5.6, 5.6): r.cyl((x, 0, z), 0.17, H - 0.7, RED, sides=16, layer='wood'); r.cyl((x, 0, z), 0.24, 0.14, '#9a948a', sides=16, layer='stone')
for z in (-5.62, 5.62):
    for i, c in enumerate([GRN, '#e8873c', '#f2e6cc', '#2f5f80']): r.box((0, H - 0.72 + i * 0.13, z), (13.6, 0.13, 0.22), c)
for x in (-6.62, 6.62):
    for i, c in enumerate([GRN, '#e8873c', '#f2e6cc', '#2f5f80']): r.box((x, H - 0.72 + i * 0.13, 0), (0.22, 0.13, 11.4), c)
for i in range(7): r.box((-5.7 + i * 1.9, H - 0.14, 0), (0.12, 0.14, 11.4), RED, layer='wood'); 
for i in range(6): r.box((0, H - 0.14, -4.75 + i * 1.9), (13.4, 0.14, 0.12), RED, layer='wood')
for i in range(6):
    for j in range(5): r.cyl((-4.75 + i * 1.9, H - 0.06, -3.8 + j * 1.9), 0.42, 0.03, ['#e8b04a', '#e2786a', '#f2e6cc'][(i + j) % 3], sides=8); r.cyl((-4.75 + i * 1.9, H - 0.08, -3.8 + j * 1.9), 0.2, 0.03, '#a8402f', sides=8)
# 단과 산 그림, 연꽃 등
r.box((0, 0, -5.0), (7.4, 0.5, 1.3), WOOD, layer='wood', bevel=0.02); r.box((0, 0.5, -5.2), (6.8, 0.4, 0.8), RED, layer='wood', bevel=0.02); r.box((0, 0.9, -5.2), (6.9, 0.04, 0.86), GOLD, metal=0.5, rough=0.4)
r.box((0, 1.1, -5.72), (6.4, 2.6, 0.06), GOLD, metal=0.4, rough=0.5); r.box((0, 1.18, -5.68), (6.2, 2.44, 0.03), '#f0dcae')
r.ball((0.9, 3.0, -5.65), 0.36, '#e8653a', scale=(1, 1, 0.06), glow=0.2)
for x, w, h, c in ((-1.8, 3.0, 1.9, '#6f9a8a'), (1.9, 3.0, 1.7, '#7faa94'), (0.1, 3.6, 1.3, '#4f7f74'), (-2.6, 1.6, 0.9, '#3f6a64'), (2.5, 1.8, 0.8, '#3f6a64')): r.prism((x, 1.18, -5.655 + (2 - h) * 0.012), [(-w / 2, 0), (w / 2, 0), (w * 0.2, h * 0.75), (0, h), (-w * 0.22, h * 0.7)], 0.01, c)
def lotus(x, y, z, s, c, glow=0.35):
    for ring, (n, q, t) in enumerate(((8, 0.15, 0.55), (7, 0.1, 0.95))):
        for i in range(n): a = i * 6.283 / n + ring * 0.4; r.ball((x + math.cos(a) * q * s, y + 0.09 * s + ring * 0.05 * s, z + math.sin(a) * q * s), 0.09 * s, c, scale=(0.75, 1.25, 0.75), detail=1, glow=glow)
    r.ball((x, y + 0.13 * s, z), 0.06 * s, '#ffe6a0', detail=1, glow=0.9)
for x in (-2.7, -1.8, -0.9, 0.0, 0.9, 1.8, 2.7): lotus(x, 0.94, -5.2, 1.5, '#f2a0b4' if abs(x) % 1.8 else '#f7d9e0')
r.lathe((0, 0.5, -4.62), [(0, 0), (0.12, 0), (0.18, 0.12), (0.16, 0.2), (0.19, 0.22), (0.15, 0.22), (0, 0.16)], '#b98a3c', sides=18, metal=0.6, rough=0.35)
for i in range(3): r.cyl((-0.04 + i * 0.04, 0.68, -4.62), 0.004, 0.28, '#8a4a34', sides=4); r.ball((-0.04 + i * 0.04, 0.96, -4.62), 0.008, '#ff7a3a', detail=1, glow=1)
# 촛불 공양대: 동쪽 벽
for j in range(3): r.box((6.35 - j * 0.36, 0, -0.6), (0.36, 0.95 - j * 0.24, 3.4), WOOD, layer='wood', bevel=0.01)
for j in range(3):
    for i in range(10):
        if j == 1 and i in (4, 5): continue
        k.candle(6.35 - j * 0.36, 0.95 - j * 0.24, -2.05 + i * 0.32, 0.12 + 0.04 * ((i * 3 + j) % 3), 0.038, ['#fbf0da', '#f7d0c0', '#e8d6a0'][(i + j) % 3])
r.lamp((5.4, 1.5, -0.6), '#ffb060', 90, 0.4)
# 가운데 돌탑
y = 0.0
for w, h in ((1.5, 0.16), (1.2, 0.3)): r.box((0, y, 0.4), (w, h, w), '#a8a294', layer='stone', bevel=0.02); y += h
for i, w in enumerate((0.86, 0.68, 0.52)): r.box((0, y, 0.4), (w * 0.72, 0.42 - i * 0.05, w * 0.72), '#b5ae9e', layer='stone', bevel=0.012); y += 0.42 - i * 0.05; r.prism((0, y, 0.4), [(-w * 0.72, -w * 0.72), (w * 0.72, -w * 0.72), (w * 0.72, w * 0.72), (-w * 0.72, w * 0.72)], 0.07, '#a8a294', plane='xz', layer='stone', bevel=0.02); r.box((0, y + 0.07, 0.4), (w * 0.9, 0.06, w * 0.9), '#a8a294', layer='stone', bevel=0.03); y += 0.13
r.lathe((0, y, 0.4), [(0, 0), (0.12, 0), (0.09, 0.08), (0.12, 0.14), (0.04, 0.22), (0.05, 0.3), (0, 0.42)], '#a8a294', sides=12, layer='stone')
r.tube([(math.cos(i * 0.2618) * 2.0, 0.006, 0.4 + math.sin(i * 0.2618) * 2.0) for i in range(24)], 0.03, '#c9b488', closed=True, sides=4)
# 명상 방석
for x, c in ((-1.0, '#7a6a5a'), (-0.1, '#7a6a5a')): pass
for i in range(4): k.mat(-1.5 + i * 1.0, -3.1, color=['#8a7a94', '#c9a06a'][i % 2], s=0.66)
# 작은 종
for z in (2.4, 3.9): r.box((-5.6, 0, z), (0.14, 1.75, 0.14), RED, layer='wood'); r.box((-5.6, 0, z), (0.8, 0.1, 0.16), RED, layer='wood')
r.box((-5.6, 1.72, 3.15), (0.16, 0.16, 1.9), RED, layer='wood', bevel=0.03); r.box((-5.6, 1.88, 3.15), (0.5, 0.06, 2.1), GRN)
# 떡국 상
k.rug(-5.0, -1.6, 2.4, 2.6, '#8f6238', '#d8c09a'); r.box((-5.0, 0.3, -1.6), (0.85, 0.045, 1.2), WOOD, layer='wood', bevel=0.02)
for a in (-1, 1):
    for b in (-1, 1): r.box((-5.0 + a * 0.34, 0.02, -1.6 + b * 0.5), (0.06, 0.29, 0.06), WOOD, layer='wood')
for s in (-1, 1): k.bowl(-5.0, 0.345, -1.6 + s * 0.32, 0.12, '#a87c54', '#f2e8cc'); [r.cyl((-5.0 + math.cos(a) * 0.05, 0.41, -1.6 + s * 0.32 + math.sin(a) * 0.05), 0.024, 0.007, '#fffaf0', sides=9) for a in range(6)]; k.mat(-5.0, -1.6 + s * 1.0, color='#7a6a5a')
for x, c in ((-5.2, '#5f8a4a'), (-4.8, '#c8402f')): k.plate(x, 0.345, -1.6, 0.08, '#a87c54'); r.ball((x, 0.37, -1.6), 0.045, c, scale=(1, 0.5, 1), detail=1)
# 등
for i in range(5):
    for j, z in enumerate((-2.0, 2.8)): k.lantern(-4.4 + i * 2.2, 3.1, z, 0.2, ['#f2a0b4', '#f0c040', '#7fc0a0', '#f7f0e0', '#e8873c'][(i + j * 2) % 5], 0.35, H)
for x, z in ((-3.4, -2), (3.4, -2), (-3.4, 2.8), (3.4, 2.8), (0, 0.4)): r.lamp((x, 2.7, z), '#ffcf90', 85, 0.3)
r.lamp((0, 1.5, -4.3), '#ffb878', 60, 0.3)
with r.part('candle', (5.99, 0.71, -0.6)):
    for i, z in enumerate((-0.77, -0.45)): r.cyl((5.99, 0.71, z), 0.045, 0.2, ['#f2a0b4', '#8fb8d8'][i], sides=12)
with r.part('bell', (-5.6, 1.66, 3.15)):
    r.lathe((-5.6, 0.86, 3.15), [(0, 0.74), (0.1, 0.73), (0.2, 0.66), (0.24, 0.45), (0.27, 0.16), (0.31, 0.02), (0.28, 0), (0, 0.04)], '#6f8a78', sides=22, metal=0.6, rough=0.45); r.tube([(-5.6, 1.58, 3.07), (-5.6, 1.7, 3.15), (-5.6, 1.58, 3.23)], 0.022, '#6f8a78', sides=6)
    for h in (0.12, 0.55): r.lathe((-5.6, 0.86 + h, 3.15), [(0.276 if h < 0.2 else 0.235, 0), (0.29 if h < 0.2 else 0.25, 0.03), (0.27 if h < 0.2 else 0.235, 0.06)], GOLD, sides=22, metal=0.6)
with r.part('striker', (-4.9, 1.7, 3.15)):
    r.cyl((-4.95, 1.05, 3.15), 0.05, 0.62, WOOD, axis='x', sides=10, layer='wood')
    for dx in (-0.2, 0.2): r.tube([(-4.95 + dx, 1.08, 3.15), (-4.95 + dx * 0.6, 1.86, 3.15)], 0.007, '#c9b488', sides=4)
r.save('room-temple')
