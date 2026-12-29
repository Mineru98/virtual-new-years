"""유리 온실: 딸기 선반, 귤나무, 난초와 동백 진열대, 바위 폭포와 나무다리, 가운데 찻상"""
import math, os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from roomkit import Room
from furnish import Kit
r = Room('greenhouse', tess=0.6); k = Kit(r); rnd = random.Random(7)
X, Z, H = 8.0, 6.5, 4.2; FR = '#eef1ec'
holes = {'n': [(0.2 + i * 2.62, 2.42, 0.6, 3.4) for i in range(6)], 'e': [(0.2 + i * 2.56, 2.36, 0.6, 3.4) for i in range(5)], 'w': [(0.2 + i * 2.56, 2.36, 0.6, 3.4) for i in range(5)], 's': [(0.2 + i * 2.62, 2.42, 0.6, 3.4) for i in (0, 1, 4, 5)]}
k.shell(X, Z, H, '#d9d4c6', '#b9a98c', layer='stone', holes=holes, door=0.0, base=None, frame=FR, doorcolor=FR, top=False, wl='stone', rough=0.9)
for s in 'news': k.panes(X, Z, s, holes[s], FR, bars=(2, 2), r=0.022)
# 유리 지붕의 살
for i in range(9):
    x = -X + i * 2.0
    for s in (-1, 1): r.tube([(x, H, s * Z), (x, 6.2, 0)], 0.045, FR, sides=4, metal=0.3)
for q in (0, 0.33, 0.66): 
    for s in (-1, 1): r.box((0, H + 2.0 * q, s * Z * (1 - q)), (16, 0.06, 0.06), FR, metal=0.3)
r.box((0, 6.15, 0), (16, 0.12, 0.12), FR, metal=0.3)
soil = '#5a4433'
def leaf(x, y, z, s, c, n=5, up=0.5):
    for i in range(n): a = i * 6.28 / n + x * 7; r.ball((x + math.cos(a) * s * 0.7, y + s * up, z + math.sin(a) * s * 0.7), s * 0.62, c, scale=(1, 0.28, 0.7), detail=1)
# 딸기 선반
berries = []
for x in (-6.9, -5.3, -3.7):
    r.box((x, 0.72, 1.7), (0.42, 0.2, 5.0), '#f3f3ee', bevel=0.02); r.box((x, 0.9, 1.7), (0.34, 0.04, 4.9), soil)
    for z in (-0.6, 1.7, 4.0): r.box((x, 0, z), (0.3, 0.72, 0.06), '#c9ccc6', metal=0.4)
    for i in range(11):
        z = -0.6 + i * 0.46; leaf(x, 0.94, z, 0.17, ['#5f9a48', '#4f8a3f'][i % 2], 4)
        for s in (-1, 1): berries.append((x + s * 0.24, 0.74 + 0.05 * math.sin(i * 3 + s), z + 0.1 * s))
for i, b in enumerate(berries):
    r.tube([(b[0] * 1.0 - (0.09 if b[0] > round(b[0], 0) else -0.0) * 0, b[1] + 0.2, b[2]), (b[0], b[1] + 0.06, b[2])], 0.006, '#7fae5c', sides=3)
    r.lathe(b, [(0, -0.05), (0.03, -0.02), (0.042, 0.02), (0.02, 0.05), (0, 0.05)], '#f2e6b8' if i % 6 == 5 else '#e0312f', sides=7, rough=0.3)
# 귤나무
for x, z, s in ((5.2, 3.0, 1.0), (6.8, 4.4, 1.1), (6.9, 1.8, 0.95), (4.6, 5.0, 0.9)):
    r.cyl((x, 0, z), 0.42 * s, 0.34, '#a8623a', top=0.48 * s, sides=16, rough=0.8); r.cyl((x, 0.32, z), 0.44 * s, 0.03, soil, sides=16); r.tube([(x, 0.3, z), (x + 0.05, 0.9 * s, z), (x - 0.03, 1.4 * s, z)], 0.06, '#6b4d3a', sides=7, layer='bark')
    for i in range(9): a = i * 2.4; q = 0.44 * s; r.ball((x + math.cos(a) * q * 0.9, (1.45 + 0.34 * math.sin(i * 1.7)) * s, z + math.sin(a) * q * 0.9), 0.4 * s, ['#3f7a38', '#4f8a42', '#376e34'][i % 3], scale=(1, 0.85, 1), detail=1, layer='grass')
    for i in range(16): a = i * 2.4 + z; y = 0.95 + (i % 6) * 0.17; q = 0.76 * s * math.sqrt(max(0.1, 1 - ((y - 1.45) / 0.8) ** 2)); r.ball((x + math.cos(a) * q, y * s, z + math.sin(a) * q), 0.075, '#f0902c', scale=(1, 0.88, 1), detail=1, rough=0.4)
r.box((5.9, 0, 3.2), (0.5, 0.26, 0.36), '#c79a66', layer='wood', bevel=0.02)
# 난초와 동백 진열대: 북쪽 왼편
for j in range(3): r.box((-5.0, 0.34 + j * 0.36, -6.0 + j * -0.0 + 0.55 - j * 0.42), (4.4, 0.05, 0.42), '#c79a66', layer='wood'); [r.box((-7.1 + i * 2.1, 0, -5.45 - j * 0.42), (0.06, 0.34 + j * 0.36, 0.3), '#a87c54', layer='wood') for i in range(3)]
for j in range(3):
    for i in range(7):
        x = -6.8 + i * 0.6; y = 0.39 + j * 0.36; z = -5.45 - j * 0.42; c = ['#e88ac0', '#ffffff', '#f0c040', '#b06ad0', '#e2414f'][(i * 2 + j) % 5]
        r.lathe((x, y, z), [(0, 0), (0.07, 0), (0.1, 0.13), (0.085, 0.13), (0, 0.11)], ['#f3efe6', '#8fa7a0', '#c98d6a'][(i + j) % 3], sides=10)
        if (i + j) % 3 == 2: r.ball((x, y + 0.25, z), 0.14, '#2f6a38', detail=1, layer='grass'); [r.ball((x + math.cos(a) * 0.11, y + 0.28 + 0.05 * math.sin(a * 2), z + 0.06 + math.sin(a) * 0.07), 0.045, '#e2414f', detail=1) for a in range(5)]
        else:
            leaf(x, y + 0.1, z, 0.1, '#4f8a42', 3); r.tube([(x, y + 0.12, z), (x + 0.02, y + 0.32, z), (x + 0.12, y + 0.42, z + 0.04)], 0.007, '#6b8a4a', sides=4)
            for q in range(4): r.ball((x + 0.03 + q * 0.035, y + 0.36 + q * 0.02, z + 0.02 + 0.02 * (q % 2)), 0.036, c, scale=(1, 1, 0.5), detail=1)
# 바위 폭포와 연못
for i, (x, y, z, s) in enumerate([(4.0, 0.3, -5.6, 1.0), (5.2, 0.5, -5.9, 1.2), (6.6, 0.6, -5.8, 1.3), (7.4, 0.3, -4.6, 1.0), (4.4, 1.5, -5.9, 0.8), (6.9, 1.9, -5.9, 0.9), (5.6, 2.0, -6.1, 0.8), (7.3, 1.4, -5.2, 0.8), (3.4, 0.1, -4.6, 0.5), (3.2, 0.1, -3.0, 0.4), (7.4, 0.1, -2.9, 0.5), (5.4, 0.05, -2.2, 0.3)]):
    r.ball((x, y, z), s, ['#8a857b', '#7a766e', '#959086'][i % 3], scale=(1, 0.9, 0.7), detail=2, layer='rock')
r.box((5.3, 0, -3.6), (4.0, 0.05, 2.6), '#4a6a62', layer='stone')
for i in range(18): a = i * 0.35; r.ball((5.3 + math.cos(a) * 2.05, 0.08, -3.55 + math.sin(a) * 1.35), 0.2, ['#8f8a80', '#7d786f'][i % 2], scale=(1, 0.7, 1), detail=1, layer='rock')
for i in range(26):
    x = rnd.uniform(3.2, 7.7); y = rnd.uniform(0.5, 2.7); leaf(x, y, -5.2 + rnd.uniform(-0.3, 0.3), rnd.uniform(0.14, 0.28), ['#3f7a38', '#5f9a48', '#2f6a38'][i % 3], 4)
for x, z, s in ((2.5, -5.6, 1.5), (7.5, -1.6, 1.2), (1.4, -5.9, 1.1)):
    for i in range(9): a = i * 0.7; r.tube([(x, 0.1, z), (x + math.cos(a) * 0.3 * s, 0.9 * s, z + math.sin(a) * 0.3 * s), (x + math.cos(a) * 0.9 * s, 1.0 * s, z + math.sin(a) * 0.9 * s)], 0.018, '#4f7a48', sides=4); r.ball((x + math.cos(a) * 0.72 * s, 1.06 * s, z + math.sin(a) * 0.72 * s), 0.34 * s, ['#3f8a42', '#57a04c'][i % 2], scale=(1, 0.12, 0.42), detail=1)
# 나무다리: 바닥 높이 1.1
r.box((3.4, 1.0, -1.3), (4.4, 0.1, 1.1), '#a87c54', layer='wood')
for i in range(14): r.box((1.35 + i * 0.316, 1.1, -1.3), (0.28, 0.02, 1.08), '#b98a5e', layer='wood')
for i in range(5): r.box((1.1 - i * 0.28, 0.0, -1.3), (0.3, 1.0 - i * 0.2, 1.1), '#8f6a48', layer='wood')
for z in (-1.82, -0.78):
    for i in range(5): r.box((1.4 + i * 1.02, 1.1 if i else 0.0, z), (0.06, 0.62 if i else 1.72, 0.06), '#8f6a48', layer='wood')
    r.tube([(1.3, 1.72, z), (5.55, 1.72, z)], 0.035, '#8f6a48', layer='wood'); r.tube([(1.3, 1.4, z), (5.55, 1.4, z)], 0.02, '#8f6a48', layer='wood')
r.box((5.55, 1.1, -1.3), (0.06, 0.62, 1.1), '#8f6a48', layer='wood')
for x in (2.4, 5.4): [r.box((x, 0, z), (0.12, 1.0, 0.12), '#7a5a3c', layer='wood') for z in (-1.75, -0.85)]
# 찻상
r.cyl((0, 0.002, 2.0), 1.7, 0.012, '#c8b48e', sides=36, layer='sand'); k.round(0, 2.0, 0.5, 0.7, '#e8dcc6', FR); 
for s in (-1, 1): k.chair(s * 0.85, 2.0, -s * math.pi / 2, '#7fae8a', FR)
r.lathe((0, 0.7, 1.86), [(0, 0), (0.08, 0), (0.12, 0.07), (0.09, 0.14), (0.03, 0.16), (0, 0.18)], '#e8c9c4', sides=16, rough=0.2); r.tube([(0.1, 0.77, 1.86), (0.17, 0.83, 1.86), (0.18, 0.86, 1.86)], 0.014, '#e8c9c4', sides=6)
for s in (-1, 1): k.cup(s * 0.2, 0.7, 2.12, '#f7efe6', '#d88aa0', 1.4)
r.lathe((-0.2, 0.7, 1.8), [(0, 0), (0.05, 0), (0.04, 0.16), (0.05, 0.18), (0, 0.18)], '#8fa7a0', sides=10); [r.ball((-0.2 + 0.05 * math.cos(a), 0.94 + 0.03 * math.sin(a * 2), 1.8 + 0.05 * math.sin(a)), 0.035, '#e2414f', detail=1) for a in range(5)]
for x, z, s in ((-2.2, 5.8, 1.2), (2.4, 5.8, 1.3), (-7.3, 5.7, 1.1), (-1.2, -5.8, 1.4), (0.2, -6.0, 1.1)): k.plant(x, z, s)
for x, z in ((-5.3, 1.7), (0, 2.0), (5.6, 3.2), (-4.6, -4.0), (3.6, -1.2)): r.lamp((x, 3.4, z), '#ffd9a0', 120, 0.3); r.ball((x, 3.55, z), 0.12, '#ffeec4', detail=2, glow=0.7); r.cyl((x, 3.65, z), 0.006, 2.2, '#8a8f8a', sides=4)
with r.part('basket', (-4.5, 0.0, -1.3)):
    r.lathe((-4.5, 0, -1.3), [(0, 0.02), (0.18, 0), (0.24, 0.2), (0.22, 0.2), (0.17, 0.04), (0, 0.04)], '#c79a5a', sides=16, layer='wood')
    for i in range(20): a = i * 2.4; q = 0.17 * math.sqrt(i / 20); r.ball((-4.5 + math.cos(a) * q, 0.17 + 0.05 * (1 - q * 5), -1.3 + math.sin(a) * q), 0.045, '#e0312f', scale=(1, 1.1, 1), detail=1, rough=0.3)
with r.part('oranges', (5.9, 0.2, 3.2)):
    for i in range(18): r.ball((5.9 + ((i % 5) - 2) * 0.09, 0.27 + (i // 10) * 0.07, 3.2 + ((i // 5) % 2 - 0.5) * 0.15), 0.07, '#f0902c', scale=(1, 0.88, 1), detail=1, rough=0.4)
with r.part('gift', (-4.4, 0.0, -4.4)):
    r.lathe((-4.4, 0, -4.4), [(0, 0), (0.09, 0), (0.13, 0.17), (0.11, 0.17), (0, 0.14)], '#f3efe6', sides=12); leaf(-4.4, 0.14, -4.4, 0.14, '#4f8a42', 4); r.tube([(-4.4, 0.15, -4.4), (-4.38, 0.42, -4.4), (-4.24, 0.56, -4.36)], 0.009, '#6b8a4a', sides=5)
    for q in range(5): r.ball((-4.37 + q * 0.04, 0.48 + q * 0.025, -4.37), 0.05, '#e88ac0', scale=(1, 1, 0.5), detail=1)
r.save('room-greenhouse')
