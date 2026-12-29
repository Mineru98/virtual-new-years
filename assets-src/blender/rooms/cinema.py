"""작은 영화관: 넓은 화면, 둘이 앉는 소파석, 팝콘 수레와 매점, 영사기, 얼굴을 내미는 포스터 판"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from roomkit import Room
from furnish import Kit
r = Room('cinema'); k = Kit(r)
X, Z, H = 6.5, 6.0, 4.6; NAVY = '#2c3553'; GOLD = '#d9ab4c'; RED = '#a32a38'
k.shell(X, Z, H, '#3b4468', '#4a2b34', layer='fabric', ceil='#2a3050', door=3.0, base='#1f2338', frame=GOLD, doorcolor='#6a2430', rough=0.95)
# 벽의 천 패널과 간접등
for s in (-1, 1):
    for i in range(5): r.box((s * 6.42, 0.7, -4.6 + i * 1.95), (0.14, 2.9, 1.6), ['#4a3a66', '#5a3550'][i % 2], layer='fabric', bevel=0.05); r.lathe((s * 6.3, 2.5, -3.62 + i * 1.95), [(0, 0), (0.09, 0.02), (0.13, 0.16), (0, 0.16)], '#ffd9a0', sides=10, glow=0.5); r.lamp((s * 6.0, 2.9, -3.62 + i * 1.95), '#ffb878', 70, 0.08)
# 화면과 막
r.box((0, 0.5, -5.93), (9.0, 3.9, 0.06), '#15171f'); r.box((0, 0, -5.6), (12.8, 0.42, 0.8), '#3a2430', layer='wood', bevel=0.02)
for s in (-1, 1): k.curtain(s * 5.35, -5.72, 1.9, 4.2, RED, y=0.38, folds=8)
for i in range(7): r.lathe((-5.4 + i * 1.8, 4.05, -5.6), [(0.02, 0), (0.88, 0.42), (0.88, 0.55), (0, 0.55)], RED, sides=10, layer='fabric')
# 소파석
for j, z in enumerate((0.4, 2.7)):
    for x in (-3.4, 0.0, 3.4):
        if j and x > 0: continue
        if j and x == 0: continue
        k.sofa(x, z, math.pi, 1.5, '#8a2f3c', '#a8404c', h=0.44)
        for s in (-1, 1): r.cyl((x + s * 1.02, 0, z), 0.14, 0.5, '#2a2f44', sides=14); r.cyl((x + s * 1.02, 0.5, z), 0.17, 0.03, GOLD, sides=16, metal=0.6, rough=0.3)
for z in (-0.9, 1.6): 
    for x in (-1.7, 1.7): r.box((x, 0.0, z), (0.05, 0.02, 1.0), '#ffb060', glow=0.6)
# 영사기와 팝콘 수레 (3D Builds)
M = '/root/work/models/cinema/built.json'
steel = dict(rough=0.35, metal=0.5); gold = dict(rough=0.3, metal=0.75)
r.built(M, {'projector__reel': dict(steel), 'projector__lens': dict(gold), 'projector__film': dict(rough=0.4), 'projector': dict(rough=0.45, metal=0.3)}, at=(-1.5 + 1.4, 0, 3.6), turn=math.pi, tris={f'projector__reel[{i}]': 700 for i in (0, 1)})
r.built(M, {'cart__cabinet': dict(rough=0.35), 'cart__roof': dict(rough=0.4), 'cart__valance': dict(layer='fabric'), 'cart__kettle': dict(gold), 'cart__tray': dict(steel), 'cart__lid': dict(steel), 'cart': dict(gold)}, at=(-5.3, 0, 3.7), turn=math.pi / 2, scale=1.12, tris={'cart__wheel[0]': 900, 'cart__wheel[1]': 900, 'cart__finial': 260, 'cart__trim': 900, 'cart__valance': 700})
# 매점
k.counter(-5.4, 5.35, 2.0, 0.6, 1.0, '#6a2430', '#f3e6c8', turn=math.pi / 2 * 0 + math.pi)
for i, c in enumerate(['#e2574a', '#f0c040', '#5fa8a0']): r.cyl((-6.0 + i * 0.36, 1.0, 5.3), 0.09, 0.34, '#dfe8ee', sides=12, rough=0.1); r.cyl((-6.0 + i * 0.36, 1.02, 5.3), 0.08, 0.24, c, sides=12); r.cyl((-6.0 + i * 0.36, 1.34, 5.3), 0.1, 0.05, GOLD, sides=12, metal=0.6)
r.box((-5.4, 2.2, 5.86), (2.4, 0.9, 0.06), '#23283c'); r.box((-5.4, 2.24, 5.83), (2.28, 0.82, 0.03), '#ffe6b0', glow=0.35)
for i in range(3): r.box((-6.15 + i * 0.75, 2.5, 5.81), (0.4, 0.3, 0.02), ['#e2574a', '#f0c040', '#5fa8a0'][i], glow=0.2)
r.lamp((-5.0, 2.6, 4.2), '#ffd6a0', 190, 0.2)
# 포스터 판: 얼굴 자리가 두 개
holes = [(0.38, 0.56, 0.86, 0.56), (1.24, 0.56, 0.86, 0.56)]
r.wall(4.9, 2.2, 4.9, 4.4, 2.15, '#2f5a86', holes=holes, thick=0.05, reveal='#e8d6b0')
B = lambda z, y, w, h, c, **q: r.box((4.88, y, z), (0.02, h, w), c, **q)
for i in range(6): r.prism((4.885, 0.02, 2.2 + 0.18 + i * 0.37), [(-0.22, 0), (0.22, 0), (0, 0.42 + 0.12 * (i % 2))], 0.015, ['#e2574a', '#f0a03c', '#f0c040'][i % 3], plane='zy')
r.ball((4.88, 1.82, 3.3), 0.24, '#ffd98a', scale=(0.06, 1, 1), glow=0.25)
for i in range(9): r.ball((4.88, 1.62 + (i * 7 % 5) * 0.09, 2.35 + i * 0.235), 0.025, '#fff3d0', scale=(0.3, 1, 1), detail=1, glow=0.5)
for z in (2.2, 4.4): r.box((4.9, 0, z), (0.08, 2.2, 0.08), GOLD, metal=0.5, rough=0.4)
r.box((4.9, 2.14, 3.3), (0.08, 0.08, 2.28), GOLD, metal=0.5, rough=0.4)
r.spot((2.6, 3.6, 3.3), (4.9, 1.1, 3.3), '#ffe8c4', 700, 80)
# 벽의 포스터
def scene(a, b, c):
    def paint(l, w, h): l.box((0, 0.04, 0.022), (w, h, 0.01), a); l.ball((w * 0.15, h * 0.68, 0.03), w * 0.17, b, scale=(1, 1, 0.1)); l.box((0, 0.04, 0.028), (w, h * 0.3, 0.01), c)
    return paint
for x, p in ((-2.6, ('#5a4a8a', '#ffd98a', '#2a2f54')), (-1.2, ('#f0a878', '#fff0c0', '#3f7f9a')), (0.2, ('#8fb8d8', '#ffffff', '#4f7a68'))): k.picture(x, 1.1, 5.93, 0.95, 1.4, math.pi, scene(*p), GOLD); r.lamp((x, 2.85, 5.4), '#ffe2b4', 34, 0.05)
k.pendant(3.0, 4.6, 3.1, H, rad=0.24, watts=130)
r.panel((0, 2.4, -5.6), (7.6, 3.2), '#9fb4e8', 160, (0, -0.1, 1))
# 움직이는 것
with r.part('corn', (-5.3, 1.0, 3.7)):
    for i in range(70):
        a = i * 2.4; q = 0.02 + 0.23 * math.sqrt(i / 70); r.ball((-5.3 + math.cos(a) * q * 0.95, 0.93 + 0.12 * (1 - q * 3.4) + (i % 3) * 0.02, 3.7 + math.sin(a) * q * 1.2), 0.035, ['#fff3d0', '#ffe39a', '#fffaf0'][i % 3], detail=0)
with r.part('buckets', (0, 0.53, 0.4)):
    for s in (-1, 1):
        r.lathe((s * 1.02, 0.53, 0.4), [(0, 0), (0.075, 0), (0.11, 0.22), (0.1, 0.22), (0, 0.18)], '#f6ead2', sides=14)
        for i in range(4): a = i * math.pi / 2; r.box((s * 1.02 + math.cos(a) * 0.092, 0.55, 0.4 + math.sin(a) * 0.092), (0.05, 0.18, 0.05), '#e2574a')
        for i in range(16): a = i * 2.4; q = 0.09 * math.sqrt(i / 16); r.ball((s * 1.02 + math.cos(a) * q, 0.755 + 0.04 * (1 - q * 11), 0.4 + math.sin(a) * q), 0.03, ['#fff3d0', '#ffe39a'][i % 2], detail=0)
r.save('room-cinema')
