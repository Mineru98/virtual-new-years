"""손으로 만드는 공방: 은반지 책상, 향 선반, 유리와 밀랍초 창가, 화덕과 반죽대, 나무 깎는 자리"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from roomkit import Room
from furnish import Kit
r = Room('workshop'); k = Kit(r)
X, Z, H = 7.0, 5.4, 3.6; BR = '#b5735a'; DK = '#4a3a30'; W = '#b98a5e'
hw = {'e': [(1.2, 3.4, 0.9, 1.9)], 'w': [(6.4, 2.6, 0.9, 1.9)]}
k.shell(X, Z, H, '#e6d3bc', '#a87c54', ceil='#e0cdb4', side='#c98a6e', door=0.0, base=DK, holes=hw, frame=DK, doorcolor='#4f7a6e')
k.panes(X, Z, 'e', hw['e'], DK, bars=(5, 3), r=0.02); k.panes(X, Z, 'w', hw['w'], DK, bars=(4, 3), r=0.02); k.beams(X, Z, H, DK, 2.3, 0.2)
for i in range(60): r.box((-6.96 if i % 2 else 6.96, 0.2 + (i * 7 % 13) * 0.25, -5 + (i * 11 % 40) * 0.25), (0.02, 0.09, 0.22), ['#b5654a', '#d0907a'][i % 2 if i % 3 else 0])
# 은반지 책상: 북서쪽
k.table(-4.8, -4.2, 2.2, 0.9, 0.78, W); 
for s in (-1, 1): k.stool(-4.8 + s * 0.42, -3.35, 0.45, ['#7faea4', '#e8a45a'][s > 0])
r.cyl((-4.8, 0.78, -4.1), 0.02, 0.26, '#c9ced3', top=0.012, sides=10, metal=0.8, rough=0.25); r.cyl((-4.8, 0.78, -4.1), 0.07, 0.02, DK, sides=14)
r.box((-5.4, 0.78, -4.2), (0.3, 0.09, 0.22), '#8a5a35', layer='wood', bevel=0.01); [r.cyl((-5.5 + i * 0.05, 0.87, -4.2), 0.008, 0.16, ['#c9ced3', '#b8743a', '#e2574a', '#3f6fae', '#c9ced3'][i], sides=6) for i in range(5)]
r.cyl((-4.2, 0.78, -4.25), 0.1, 0.14, '#6a4a34', sides=16, layer='wood'); r.tube([(-5.65, 0.78, -4.5), (-5.6, 1.25, -4.45), (-5.2, 1.35, -4.2)], 0.012, DK, sides=6); r.cyl((-5.16, 1.24, -4.18), 0.11, 0.12, '#e8b84a', top=0.04, sides=16, glow=0.35); r.lamp((-5.1, 1.15, -4.1), '#ffdca8', 14, 0.06)
r.box((-4.8, 1.4, -5.32), (2.0, 1.2, 0.05), W, layer='wood'); [r.tube([(-5.6 + i * 0.28, 1.55 + (i % 3) * 0.1, -5.28), (-5.6 + i * 0.28, 2.15 + (i % 2) * 0.2, -5.28)], 0.018, ['#8a5a35', '#c9ced3', '#4a4f58'][i % 3], sides=6, metal=0.4) for i in range(7)]
# 향 만들기: 북쪽 가운데
k.counter(0.4, -4.5, 2.6, 0.7, 0.9, '#6a5a78', '#f3ecdf'); k.shelf(0.4, -5.2, 2.8, 1.5, 0.26, 0, W, rows=3, fill='none', y=1.25)
for j in range(3):
    for i in range(9): c = ['#e8b0c0', '#f0d08a', '#a8d0b8', '#b8b0e0', '#f0b890'][(i * 2 + j) % 5]; x = -0.78 + i * 0.295; y = 1.33 + j * 0.46; r.cyl((x, y, -5.17), 0.06, 0.16, c, sides=10, rough=0.12); r.cyl((x, y + 0.16, -5.17), 0.025, 0.05, '#c9a24a', sides=8, metal=0.6)
for i, c in enumerate(['#e8b0c0', '#f0d08a', '#a8d0b8']): r.lathe((-0.2 + i * 0.3, 0.9, -4.55), [(0, 0), (0.06, 0), (0.07, 0.08), (0.02, 0.16), (0.02, 0.2), (0, 0.2)], c, sides=12, rough=0.1)
r.lathe((1.0, 0.9, -4.4), [(0, 0), (0.05, 0), (0.09, 0.14), (0.085, 0.14), (0, 0.02)], '#e6eef2', sides=14, rough=0.08)
# 유리와 밀랍초: 동쪽 창가
k.table(5.9, -2.3, 2.6, 0.8, 0.78, W, turn=math.pi / 2); [k.stool(5.05, -2.3 + s * 0.45, 0.45, ['#e8a45a', '#7faea4'][s > 0]) for s in (-1, 1)]
for i in range(9): r.prism((5.8 + (i % 3) * 0.13, 0.785, -3.2 + (i // 3) * 0.16), [(0, 0), (0.09, 0.01), (0.07, 0.08), (0.01, 0.07)], 0.008, ['#e2574a', '#f0c040', '#3f9ab0', '#5fae8a', '#a86ac0'][i % 5], plane='xz', rough=0.08)
r.cyl((5.95, 0.78, -1.5), 0.13, 0.12, '#c9ced3', sides=16, metal=0.7, rough=0.3); r.cyl((5.95, 0.89, -1.5), 0.115, 0.006, '#f0c060', sides=16, rough=0.2)
for i in range(4): k.candle(5.7 + (i % 2) * 0.2, 0.78, -1.15 + (i // 2) * 0.18, 0.12 + 0.05 * (i % 3), 0.035, '#f0c878', flame=i < 2)
# 화덕과 반죽대: 남서쪽
r.box((-6.1, 0, 2.4), (1.6, 0.9, 2.2), BR, layer='stone', bevel=0.03); r.ball((-6.1, 0.9, 2.4), 1.0, '#d8c4a8', scale=(0.78, 0.95, 1.05), detail=3, layer='plaster'); r.cyl((-6.1, 1.6, 2.4), 0.16, H - 1.6, '#d8c4a8', sides=14, layer='plaster')
r.prism((-5.31, 0.9, 2.4), [(-0.42, 0), (0.42, 0), (0.42, 0.26), (0.24, 0.46), (0, 0.52), (-0.24, 0.46), (-0.42, 0.26)], 0.08, '#2a1a14', plane='zy'); r.prism((-5.33, 0.92, 2.4), [(-0.34, 0), (0.34, 0), (0.3, 0.2), (0, 0.36), (-0.3, 0.2)], 0.09, '#ff8a3a', plane='zy', glow=0.75)
for i in range(9): a = math.pi * i / 8; r.box((-5.27, 0.92 + math.sin(a) * 0.52, 2.4 - math.cos(a) * 0.5), (0.1, 0.13, 0.16), ['#a8553f', '#c06a50'][i % 2], tilt=(0, 0), bevel=0.01)
r.box((-5.1, 0.84, 2.4), (0.5, 0.06, 1.5), '#a8a294', layer='stone'); r.lamp((-4.9, 1.1, 2.4), '#ff8a40', 60, 0.2)
k.table(-3.4, 2.4, 1.0, 1.9, 0.78, '#d8b888'); r.cyl((-3.4, 0.785, 2.0), 0.24, 0.006, '#fffaf0', sides=20); r.cyl((-3.4, 0.86, 2.75), 0.04, 0.4, W, axis='x', sides=12, layer='wood')
for i in range(3): r.lathe((-3.65 + i * 0.24, 0.78, 3.1), [(0, 0), (0.07, 0), (0.1, 0.07), (0.09, 0.07), (0, 0.03)], ['#f5efe2', '#c98d6a', '#7faea4'][i], sides=12); r.ball((-3.65 + i * 0.24, 0.84, 3.1), 0.06, ['#e2574a', '#f6e6b0', '#5f9a48'][i], scale=(1, 0.5, 1), detail=1)
# 나무 깎는 자리: 남동쪽
k.rug(4.4, 2.9, 3.0, 2.6, '#5f7a6a', '#d8c9a0'); r.box((4.4, 0.0, 2.9), (0.7, 0.42, 0.9), '#8f6a48', layer='bark', bevel=0.03); r.box((4.4, 0.42, 2.9), (0.74, 0.05, 0.94), W, layer='wood', bevel=0.01)
for s in (-1, 1): k.mat(4.4 + s * 0.95, 2.9, color=['#c98a5a', '#7a9a8a'][s > 0])
import random; rnd = random.Random(2)
for i in range(24): r.box((4.4 + rnd.uniform(-0.9, 0.9), 0.03, 2.9 + rnd.uniform(-0.9, 0.9)), (0.07, 0.008, 0.02), '#e8cfa0', turn=rnd.uniform(0, 3), layer='wood')
for i in range(6): r.box((4.62, 0.475, 2.6 + i * 0.05), (0.012, 0.012, 0.012), ['#bfe6e0', '#e8c8e8'][i % 2])
k.shelf(4.4, 5.16, 2.6, 2.0, 0.3, math.pi, W, rows=4, fill='jars', seed=9)
k.plant(6.3, 4.7, 1.0); k.plant(-6.4, 4.8, 0.9); k.plant(-2.4, -4.9, 1.1)
for x, z, w in ((-4.6, -3.4, 80), (0.4, -3.4, 80), (4.6, -2.0, 80), (4.4, 2.9, 80), (-3.4, 2.6, 80), (0, 1.8, 70)): k.pendant(x, z, 2.55, H, ['#e8b84a', '#4f7a6e'][int(x) % 2], 0.24, watts=w)
with r.part('rings', (-4.62, 0.79, -3.95)):
    for i in range(2): r.tube([(-4.66 + i * 0.09 + math.cos(a * 0.3927) * 0.032, 0.8, -3.95 + math.sin(a * 0.3927) * 0.032) for a in range(16)], 0.006, '#ffffff', closed=True, sides=8, metal=0.25, rough=0.15, glow=0.12)
with r.part('catcher', (6.78, 2.35, -2.3)):
    r.cyl((6.78, 2.35, -2.3), 0.003, 0.4, DK, sides=3)
    for i in range(12): a = i * math.pi / 6; r.ball((6.78, 2.1 + math.sin(a) * 0.2, -2.3 + math.cos(a) * 0.2), 0.06, ['#e2574a', '#f0c040', '#3f9ab0', '#5fae8a', '#a86ac0', '#f29ab2'][i % 6], scale=(0.2, 1, 1), detail=1, glow=0.4, rough=0.1)
    r.ball((6.78, 2.1, -2.3), 0.12, '#ffe6a0', scale=(0.12, 1, 1), detail=2, glow=0.6)
with r.part('buns', (-5.05, 0.9, 2.4)):
    for i in range(3): r.ball((-5.05, 0.95, 2.0 + i * 0.2), 0.09, '#fbf3e2', scale=(1, 0.75, 1), detail=2)
    r.cyl((-5.05, 0.905, 2.85), 0.2, 0.025, '#d8a45a', sides=20); r.cyl((-5.05, 0.93, 2.85), 0.17, 0.008, '#d8502f', sides=18); [r.ball((-5.05 + math.cos(a) * 0.09, 0.94, 2.85 + math.sin(a) * 0.09), 0.03, '#f6e6b0', scale=(1, 0.4, 1), detail=1) for a in range(6)]
with r.part('sticks', (4.3, 0.49, 2.9)):
    for i in range(4): z = 2.72 + (i // 2) * 0.32 + (i % 2) * 0.03; r.box((4.3, 0.475, z), (0.42, 0.014, 0.014), '#c98a5a', layer='wood'); [r.box((4.14 + q * 0.03, 0.489, z), (0.016, 0.003, 0.012), ['#bfe6e0', '#e8c8e8', '#f0e0b0'][q % 3], rough=0.1) for q in range(4)]
r.save('room-workshop')
