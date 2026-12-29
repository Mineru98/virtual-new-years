"""숲속 찜질방: 황토 불가마, 얼음방, 수건 말이 자리, 따뜻한 바닥, 간식 상, 녹차 족탕, 안마의자"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from roomkit import Room
from furnish import Kit
r = Room('sauna'); k = Kit(r)
X, Z, H = 7.5, 5.6, 3.5; W1, W2 = '#c89a66', '#8a5f3c'
west = [(2.0, 4.2, 0.75, 2.0)]; back = [(6.9, 2.2, 1.3, 1.5)]
k.shell(X, Z, H, '#dcb98a', '#c99a62', ceil='#e0c094', door=0.4, base=W2, holes={'w': west, 'n': back}, wl='wood')
k.panes(X, Z, 'w', west, W2, bars=(5, 2), r=0.03); k.panes(X, Z, 'n', back, W2, bars=(4, 3), r=0.02)
k.beams(X, Z, H, W2, 2.5, 0.2)
# 불가마 (3D Builds): 앞이 +z
M = '/root/work/models/sauna/kiln.json'; stone = dict(rough=0.85, layer='rock')
r.built(M, {'kiln__clay': dict(rough=0.95, layer='sand'), 'kiln': stone}, at=(-5.0, 0, -5.55), scale=1.0, tris={'kiln__clay': 5200, **{f'kiln__stone_{c}[{i}]': 90 for c in 'abc' for i in range(9)}})
r.cyl((-5.0, 0.86, -4.75), 0.6, 0.02, '#ff7a2a', axis='z', sides=20, glow=0.55); r.cyl((-5.0, 0.3, -4.6), 0.5, 0.02, '#5a2a18', axis='y', sides=14)
for i in range(16): a = i * 2.4; q = 0.42 * math.sqrt(i / 16); r.ball((-5.0 + math.cos(a) * q, 0.38, -4.5 + math.sin(a) * q * 0.5), 0.07, ['#ff8a3a', '#3a2a24', '#ffb04a'][i % 3], detail=1, glow=[0.9, 0, 1.0][i % 3])
r.lamp((-5.0, 0.95, -3.7), '#ff7a30', 120, 0.3)
for s in (-1, 1): k.mat(-5.0 + s * 0.5, -2.4, color='#b5473c')
for i in range(7): r.cyl((-7.0 + (i % 4) * 0.2, 0.1 + (i // 4) * 0.18, -3.0), 0.09, 0.7, '#8a6a4a', axis='z', sides=8, layer='bark')
# 얼음방: 북동쪽 칸
ICE = '#cfe6f6'
r.box((3.9, 0, -4.15), (0.22, H, 2.9), ICE, bevel=0.02); r.box((3.95, 0, -2.72), (0.3, H, 0.3), W2, layer='wood')
r.box((6.6, 0, -2.72), (1.8, H, 0.2), '#dcb98a', layer='wood'); r.box((4.8, 2.35, -2.72), (1.8, H - 2.35, 0.2), '#dcb98a', layer='wood'); r.box((5.68, 0, -2.72), (0.12, 2.35, 0.26), W2, layer='wood'); r.box((4.8, 2.3, -2.72), (1.8, 0.1, 0.26), W2, layer='wood')
r.floor(4.0, 7.48, -5.58, -2.85, '#dcebf5', 'snow', y=0.012); r.box((5.75, 0, -5.5), (3.5, H, 0.12), ICE); r.box((7.42, 0, -4.2), (0.12, H, 2.7), ICE); r.ceiling(4.0, 7.5, -5.6, -2.8, H - 0.03, '#d6e8f5', layer='none')
import random; rnd = random.Random(4)
for i in range(46):
    x = rnd.uniform(4.1, 7.3); side = i % 3; h = rnd.uniform(0.18, 0.5)
    if side == 0: r.cyl((x, H - 0.05 - h, -5.36 + rnd.uniform(0, 2.2)), 0.005, h, '#e6f3fb', top=0.05, sides=6, rough=0.1)
    elif side == 1: r.box((x, rnd.uniform(0.2, 2.6), -5.42), (0.14, 0.26, 0.1), '#e2f0fa', turn=rnd.random(), tilt=(rnd.random(), 0.4), rough=0.1)
    else: r.box((7.34, rnd.uniform(0.2, 2.6), rnd.uniform(-5.3, -3)), (0.1, 0.24, 0.14), '#e2f0fa', turn=rnd.random(), tilt=(0.5, rnd.random()), rough=0.1)
r.box((5.7, 0, -5.0), (1.7, 0.42, 0.5), '#b9d8ee', rough=0.15, bevel=0.05)
r.lamp((5.7, 2.5, -4.2), '#9fd0ff', 95, 0.3); r.lamp((5.7, 0.5, -3.4), '#b8b0ff', 26, 0.2)
# 수건 말이 자리
k.counter(1.0, -5.1, 3.0, 0.6, 0.8, W1, '#ead2a8')
for i in range(8):
    x = -0.2 + (i % 4) * 0.32; r.cyl((x, 0.86 + (i // 4) * 0.13, -5.1), 0.07, 0.36, ['#fbf6ea', '#f7d9c4', '#d6e8dc'][i % 3], axis='z', sides=12, layer='fabric')
r.box((1.7, 0.8, -5.25), (0.7, 0.9, 0.05), W2, layer='wood', bevel=0.02); r.box((1.7, 0.86, -5.22), (0.6, 0.78, 0.02), '#dbe6ea', rough=0.05, metal=0.6)
for x in (0.1, 0.9): k.stool(x, -3.95, 0.42, '#e0a458')
# 따뜻한 바닥
r.box((-2.4, 0, 2.4), (3.6, 0.03, 3.4), '#d9a860', layer='fabric', rough=0.95); 
for i in range(6): r.box((-2.4, 0.03, 0.9 + i * 0.6), (3.5, 0.004, 0.02), '#b98540')
for x, c in ((-3.0, '#c65f4c'), (-1.8, '#4f7391')): k.r.box((x, 0.03, 2.5), (0.9, 0.08, 2.0), '#f0e2c4', layer='fabric', bevel=0.03); r.cushion((x, 0.11, 3.3), (0.52, 0.16, 0.34), c)
# 안마의자
for x in (3.2, 4.4): r.built('/root/work/models/sauna/chair.json', {'chair__shell': dict(rough=0.45), 'chair__pad': dict(rough=0.6, layer='fabric'), 'chair__trim': dict(metal=0.7, rough=0.3)}, at=(x, 0, 4.7), turn=math.pi, tris={'chair__shell': 1500, 'chair__pad': 1500, 'chair__trim': 200})
# 간식 상
r.box((4.9, 0, 0.6), (3.0, 0.02, 2.4), '#8f5a3c', layer='fabric', rough=0.98); r.cyl((4.9, 0.29, 0.6), 0.6, 0.045, W2, sides=26, layer='wood', bevel=0.01); r.cyl((4.9, 0, 0.6), 0.09, 0.3, W2, sides=12, layer='wood')
for s in (-1, 1): k.mat(4.9 + s * 1.0, 0.6, color=['#4f7391', '#c65f4c'][s > 0]); k.cup(4.9 + s * 0.3, 0.335, 0.72, '#e8dcc6', '#c9883c', 1.7)
r.lathe((4.9, 0.335, 0.5), [(0, 0.01), (0.12, 0), (0.2, 0.08), (0.18, 0.08), (0, 0.03)], '#a87c54', sides=16, layer='wood')
for i in range(6): a = i * 1.05; r.ball((4.9 + math.cos(a) * 0.09, 0.41, 0.5 + math.sin(a) * 0.09), 0.05, ['#b9804f', '#c98f5f'][i % 2], scale=(1, 1.2, 1), detail=2)
k.counter(6.95, 0.6, 2.6, 0.6, 1.0, W1, '#ead2a8', turn=-math.pi / 2)
for i in range(5): r.lathe((6.95, 1.0, -0.3 + i * 0.42), [(0, 0), (0.1, 0), (0.13, 0.2), (0.07, 0.3), (0.07, 0.34), (0, 0.34)], ['#c9883c', '#e2574a', '#f0c040', '#8fbf6a', '#e8dcc6'][i], sides=12, rough=0.2)
k.shelf(7.3, 0.6, 2.4, 1.1, 0.3, -math.pi / 2, W2, rows=2, fill='jars', y=1.7, seed=3)
# 녹차 족탕: 서쪽 창가
r.box((-6.55, 0, 1.5), (0.22, 0.42, 3.8), '#a8a49a', layer='stone', bevel=0.03); r.box((-5.35, 0, 1.5), (0.5, 0.42, 3.8), '#a8a49a', layer='stone', bevel=0.03)
for z in (-0.35, 3.35): r.box((-5.95, 0, z), (1.6, 0.42, 0.22), '#a8a49a', layer='stone', bevel=0.03)
r.box((-5.95, 0, 1.5), (1.0, 0.06, 3.5), '#6f8a70', layer='stone'); r.box((-5.2, 0.42, 1.5), (0.7, 0.05, 3.6), W1, layer='wood', bevel=0.01)
for z in (0.2, 2.9): r.lathe((-6.55, 0.42, z), [(0, 0), (0.1, 0), (0.13, 0.2), (0.1, 0.22), (0, 0.18)], '#6b8a5a', sides=10); [r.ball((-6.55 + math.cos(a) * 0.08, 0.75 + (a % 1) * 0.2, z + math.sin(a) * 0.08), 0.11, '#5f8f52', scale=(1, 0.5, 1), detail=1) for a in range(6)]
# 등
for x, z in ((-3.0, -1.4), (0.8, -1.6), (-2.4, 2.4), (4.9, 0.6), (1.4, 2.4)): k.pendant(x, z, 2.5, H, rad=0.26, watts=78)
r.lamp((1.0, 2.2, -4.4), '#ffe2b8', 40, 0.15)
with r.part('quilt', (-2.4, 0.2, 2.2)): r.cushion((-2.4, 0.16, 2.2), (2.2, 0.2, 1.5), '#c65f4c', puff=0.5); r.cushion((-2.4, 0.3, 2.86), (2.16, 0.08, 0.24), '#f7efdf', puff=0.4)
with r.part('shells', (4.9, 0.34, 0.6)):
    for s in (-1, 1): r.lathe((4.9 + s * 0.34, 0.336, 0.42), [(0, 0.0), (0.035, 0.012), (0.048, 0.045), (0.042, 0.042), (0, 0.02)], '#b9804f', sides=9); r.ball((4.9 + s * 0.22, 0.39, 0.36), 0.045, '#e6c9a0', scale=(1, 1.15, 1), detail=2)
r.save('room-sauna')
