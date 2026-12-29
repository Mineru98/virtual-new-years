"""들어갈 수 있는 건물 열세 채의 겉모습. python3 fronts.py <이름>...

원점은 앞면 아래의 가운데, 앞이 +z이고 건물은 -z로 뻗는다. 너비와 깊이는 src/world/landmarks.ts의 buildings를 따른다.
"""
import math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import propkit as pk
from roomkit import Room, ROOT

WARM = '#ffc47e'; COOL = '#a9dcff'

class Front(Room):
    def _look(self, o, **look):
        # 밤에 하얗게 타지 않을 만큼만 빛난다.
        super()._look(o, **{**look, 'glow': look.get('glow', 0) * 0.42})

    def save(self):
        o = pk.join(self.static, f'front-{self.name}')
        pk.bake_ao([o], 1.1, 40)
        path = f'/tmp/front-{self.name}.glb'
        pk.write_glb(path, [dict(name=f'front-{self.name}', object=o)])
        subprocess.run(['node', os.path.join(ROOT, 'scripts/optimize-model.mjs'), path, f'front-{self.name}'], check=True)

    def pane(self, x, y, z, w, h, color=WARM, glow=0.42, frame='#5a4636', bars=(1, 1), deep=0.1, side=None):
        """벽에 붙인 창. side가 'l'이나 'r'이면 옆벽에 붙인다."""
        put = (lambda a, b, c, s, col, **k: self.box((x + a, y + b, z + c), s, col, **k)) if side is None else (lambda a, b, c, s, col, **k: self.box((x + (c if side == 'r' else -c), y + b, z + a), (s[2], s[1], s[0]), col, **k))
        put(0, 0, 0, (w, h, deep), color, glow=glow, rough=0.2)
        t = 0.07
        for sx in (-1, 1): put(sx * w / 2, -t / 2, 0.02, (t, h + t, deep + 0.08), frame)
        for sy in (0, 1): put(0, sy * h - t / 2, 0.02, (w + t, t, deep + 0.08), frame)
        for i in range(1, bars[0]): put(-w / 2 + w * i / bars[0], 0, 0.02, (t * 0.6, h, deep + 0.03), frame)
        for j in range(1, bars[1]): put(0, h * j / bars[1] - t * 0.3, 0.02, (w, t * 0.6, deep + 0.03), frame)

    def door(self, w=1.9, h=2.3, color='#6b4a34', z=0.0, glass=WARM, x=0.0):
        self.box((x, 0, z - 0.06), (w + 0.3, h + 0.16, 0.16), color, bevel=0.02)
        for s in (-1, 1):
            self.box((x + s * w / 4, 0.12, z + 0.02), (w / 2 - 0.12, h - 0.2, 0.08), glass, glow=0.45, rough=0.2)
            self.box((x + s * 0.09, h * 0.42, z + 0.09), (0.05, 0.4, 0.05), '#d8b36a', metal=0.8, rough=0.3)
            self.box((x + s * w / 4, 0.02, z + 0.04), (w / 2 - 0.06, 0.2, 0.1), color)
        self.box((x, 0, z + 0.03), (0.07, h, 0.1), color)

    def steps(self, w, n=2, z=0.0, color='#a9a49b', rise=0.0):
        for k in range(n): self.box((0, -0.1 if rise == 0 else k * rise, z + 0.3 * (n - k) / 1), (w - 0.3 * k * 0, 0.14, 0.6), color, layer='stone')

    def gable(self, x, y, z, w, d, h, color, layer='shingle', over=0.4, thick=0.16, axis='z', wall='#efe4d0'):
        """맞배지붕. axis는 용마루의 방향"""
        half = (w if axis == 'z' else d) / 2 + over; long = (d if axis == 'z' else w) + over * 2; k = h * over / ((w if axis == 'z' else d) / 2)
        for s in (-1, 1):
            pts = [(0, h + thick), (0, h), (s * half, -k), (s * half, -k + thick)]
            self.prism((x, y, z), pts, long, color, plane='xy' if axis == 'z' else 'zy', layer=layer, rough=0.85)
        body = (w if axis == 'z' else d) / 2
        self.prism((x, y, z), [(-body, 0), (body, 0), (0, h)], (d if axis == 'z' else w) - 0.02, wall, plane='xy' if axis == 'z' else 'zy', layer='plaster')

def museum(r):
    W, D = 16.4, 12.4
    r.box((0, 0, -D / 2 - 0.2), (W, 5.2, D), '#ece8e0', layer='concrete', bevel=0.05)
    r.box((-3.6, 5.2, -D / 2 - 0.4), (8.6, 2.6, D - 1.2), '#f5f2ea', layer='plaster', bevel=0.05)
    r.cyl((5.3, 0, -3.4), 3.1, 8.6, '#dcd5c6', sides=36, layer='stone')
    r.cyl((5.3, 8.6, -3.4), 3.25, 0.22, '#b9b2a2', sides=36, layer='concrete')
    r.cyl((5.3, 8.82, -3.4), 1.5, 0.5, COOL, top=0.7, sides=24, glow=0.35, rough=0.2)
    for k in range(9):
        a = -1.05 + k * 0.2625 + math.pi / 2; r.box((5.3 + 3.1 * math.cos(a), 1.1, -3.4 + 3.1 * math.sin(a)), (0.16, 6.2, 0.16), WARM, turn=-(a - math.pi / 2), glow=0.4)
    r.pane(-3.9, 0.5, -0.16, 5.2, 3.9, frame='#33363c', bars=(4, 2)); r.pane(-5.2, 5.9, -0.55, 3.0, 1.3, color=COOL, frame='#33363c', bars=(3, 1)); r.pane(-1.6, 5.9, -0.55, 2.2, 1.3, frame='#33363c', bars=(2, 1))
    r.box((0.1, 3.05, 0.35), (3.4, 0.18, 2.0), '#33363c', rough=0.4); r.door(1.8, 2.4, '#33363c')
    for x, c in ((-7.4, '#c8553d'), (1.95, '#2f5f80')):
        r.box((x, 1.2, 0.02), (0.75, 3.4, 0.05), c, layer='fabric'); r.ball((x, 3.4, 0.06), 0.2, '#ffe2ad', (1, 1, 0.2), detail=1); r.box((x, 1.8, 0.06), (0.4, 0.06, 0.02), '#ffe2ad'); r.box((x, 1.98, 0.06), (0.3, 0.06, 0.02), '#ffe2ad')
    r.lathe((-5.6, 0, 1.0), [(0.55, 0), (0.6, 0.35), (0.12, 0.42), (0.34, 1.0), (0.1, 1.5), (0.28, 1.95), (0, 2.2)], '#c9a25a', sides=16, metal=0.7, rough=0.35)

def hall(r):
    W, D = 16.4, 12.4
    r.box((0, 0, -D / 2 - 0.5), (W, 5.4, D - 0.6), '#cfa479', layer='wood', bevel=0.04)
    r.box((0, 0, -0.85), (13.2, 5.0, 1.2), WARM, glow=0.32, rough=0.2)
    for k in range(12): r.box((-6.6 + k * 1.2, 0, -0.2), (0.16, 5.3, 0.3), '#7a5236', layer='wood')
    r.box((0, 2.75, -0.2), (13.2, 0.14, 0.2), '#7a5236', layer='wood')
    n = 22; pts = [(-8.9 + 17.8 * k / n, 5.7 + 1.5 * math.sin(math.pi * k / n) + 0.75 * math.sin(math.pi * 3 * k / n)) for k in range(n + 1)]
    r.prism((0, 0, -D / 2 + 0.2), pts + [(x, y - 0.3) for x, y in reversed(pts)], D + 1.6, '#f4efe4', layer='plaster', rough=0.5)
    r.prism((0, 0, -D / 2 + 0.2), [(x * 0.94, y - 0.32) for x, y in pts] + [(8.2, 5.3), (-8.2, 5.3)], D - 0.6, '#e6d3b4', layer='wood')
    r.door(2.4, 2.6, '#5b3a28', z=0.0)
    for s in (-1, 1):
        x = s * 6.9; r.ball((x - 0.2, 6.35, 0.3), 0.01, '#caa05a', detail=1)
        r.cyl((x, 0, 0.75), 0.34, 0.6, '#8f8a80', sides=12, layer='stone'); r.ball((x, 0.95, 0.75), 0.5, '#6c8a58', detail=1, layer='grass')
    x, y, z = 4.4, 6.0, 1.05
    for s in (0, 0.62): r.ball((x + s, y - 0.05, z), 0.2, '#ffdc9a', (1.25, 0.9, 0.5), glow=0.5); r.box((x + s + 0.2, y - 0.02, z), (0.07, 0.95, 0.07), '#ffdc9a', glow=0.5)
    r.box((x + 0.51, y + 0.86, z), (0.7, 0.16, 0.07), '#ffdc9a', glow=0.5)

def aquarium(r):
    W, D = 17.4, 12.4
    r.box((0, 0, -D / 2 - 0.3), (W, 4.6, D), '#dfeef2', layer='plaster', bevel=0.05)
    n = 30
    for z, c, up in ((-9.5, '#1f5f86', 2.6), (-5.6, '#2f86ad', 1.6), (-1.9, '#5fb8cf', 0.6)):
        pts = [(-8.9 + 17.8 * k / n, 4.6 + up + 0.75 * math.sin(k / n * math.pi * 4 + z)) for k in range(n + 1)]
        r.prism((0, 0, z), pts + [(8.9, 4.4), (-8.9, 4.4)], 3.9, c, layer='plaster', rough=0.35)
    for x, y, q in ((-6.4, 2.3, 1.25), (-3.3, 2.7, 0.85), (3.4, 2.7, 0.85), (6.4, 2.3, 1.25)):
        r.cyl((x, y, -0.22), q, 0.2, '#7fe0ff', axis='z', sides=26, glow=0.5, rough=0.15); r.tube([(x + math.cos(a) * q, y + math.sin(a) * q, -0.08) for a in [k * math.tau / 26 for k in range(26)]], 0.1, '#f4f7f6', sides=6, closed=True, rough=0.4)
    for x, y, s, c in ((-6.6, 2.2, 0.42, '#ff9a4a'), (-6.0, 2.6, 0.28, '#ffd257'), (6.2, 2.3, 0.5, '#4a63d8'), (3.4, 2.7, 0.32, '#ff7a90')):
        r.ball((x, y, 0.0), s, c, (1, 0.6, 0.2), detail=2); r.prism((x - s * 1.1, y, 0.0), [(0, 0), (-s * 0.6, s * 0.5), (-s * 0.6, -s * 0.5)], 0.06, c)
    r.lathe((0, 0, 0.1), [(1.9, 0), (1.95, 2.4), (1.6, 3.2), (1.0, 3.75), (0, 4.0)], '#f4f7f6', sides=24, layer='plaster', rough=0.4)
    r.door(1.7, 2.3, '#1f5f86', z=2.0 - 0.0, glass='#9fe6ff')
    r.box((0, 0, 1.94), (2.1, 2.55, 0.12), '#1f5f86')

def hotel(r):
    W, D = 13.6, 11.0; floors = 6; H = 3.1
    r.box((0, 0, -D / 2 - 1.2), (17.4, 3.9, D + 0.6), '#d9cbb4', layer='stone', bevel=0.05)
    r.box((0, 3.9, -D / 2 - 1.4), (W, H * floors, D - 1.4), '#f3ead9', layer='plaster', bevel=0.06)
    r.box((0, 3.9 + H * floors, -D / 2 - 1.4), (W + 0.5, 0.35, D - 0.9), '#b8863f', layer='metal', metal=0.3, rough=0.45)
    z = -D / 2 - 1.4 + (D - 1.4) / 2
    lit = [WARM, '#8fa6bf', WARM, WARM, '#8fa6bf']
    for f in range(floors):
        y = 3.9 + f * H + 0.35
        for i in range(5):
            x = -5.3 + i * 2.65; c = lit[(i * 2 + f * 3) % 5]
            r.pane(x, y + 0.1, z + 0.0, 1.55, 2.1, color=c, glow=0.42 if c == WARM else 0.05, frame='#8a6b4a', bars=(2, 1), deep=0.06)
            r.box((x, y - 0.12, z + 0.48), (2.15, 0.12, 0.95), '#e9dcc5', layer='concrete'); r.box((x, y + 0.82, z + 0.92), (2.15, 0.06, 0.06), '#b8863f', metal=0.6, rough=0.35)
            for k in range(5): r.box((x - 1.0 + k * 0.5, y, z + 0.92), (0.04, 0.84, 0.04), '#b8863f', metal=0.6, rough=0.35)
    for x in (-5.6, 5.6): r.pane(x, 0.5, 0.14, 4.4, 2.6, frame='#8a6b4a', bars=(4, 1))
    r.box((0, 3.2, 0.7), (6.0, 0.28, 2.2), '#b8863f', metal=0.4, rough=0.4, bevel=0.03)
    for k in range(12): r.ball((-2.75 + k * 0.5, 3.16, 1.72), 0.08, '#ffe6b0', glow=0.7, detail=1)
    for x in (-2.6, 2.6): r.cyl((x, 0, 1.5), 0.16, 3.2, '#8a6b4a', sides=12)
    r.door(2.4, 2.5, '#6b4a34', z=0.14)
    top = 3.9 + H * floors + 0.35; r.cyl((0, top + 1.5, z - 0.6), 1.35, 0.2, '#ffb35a', axis='z', sides=28, glow=0.55)
    r.box((0, top, z - 0.6), (6.4, 0.55, 0.3), '#f3ead9'); r.box((0, top + 0.55, z - 0.55), (6.4, 1.05, 0.5), '#f3ead9', layer='plaster')
    for k in range(9):
        a = math.pi * (k + 0.5) / 9; r.box((math.cos(a) * 2.0, top + 1.5 + math.sin(a) * 2.0 - 0.3, z - 0.6), (0.13, 0.6, 0.13), '#ffcf87', tilt=(0, a - math.pi / 2), glow=0.5)

def studio(r):
    W, D = 10.6, 8.6
    r.box((0, 0, -D / 2 - 0.1), (W, 6.2, D), '#a8573f', layer='stone', bevel=0.03); r.box((0, 6.2, -D / 2 - 0.1), (W + 0.4, 0.35, D + 0.4), '#e9dcc5', layer='concrete')
    r.box((0, 3.15, 0.0), (W + 0.1, 0.22, 0.3), '#e9dcc5', layer='concrete')
    x, y = 0, 4.75; r.cyl((x, y, 0.02), 1.15, 0.3, '#23262d', axis='z', sides=30); r.cyl((x, y, 0.16), 0.92, 0.16, '#3d4450', axis='z', sides=30, rough=0.3); r.cyl((x, y, 0.25), 0.62, 0.08, '#8fd0ff', axis='z', sides=26, glow=0.4, rough=0.1); r.ball((x - 0.2, y + 0.22, 0.3), 0.11, '#ffffff', (1, 1, 0.3), glow=0.6, detail=1)
    for s in (-1, 1): r.pane(s * 3.3, 3.9, 0.0, 1.7, 1.6, frame='#e9dcc5', bars=(2, 2))
    r.pane(-3.15, 0.55, 0.0, 2.9, 2.1, frame='#2b2e35', bars=(2, 1)); r.pane(3.15, 0.55, 0.0, 2.9, 2.1, frame='#2b2e35', bars=(2, 1), color='#ffc9a0')
    for s, c in ((-1, '#2f6f8c'), (1, '#c8553d')):
        for k in range(6): r.prism((s * 3.15 - 1.42 + k * 0.57, 2.78, 0.0), [(0, 0.36), (0.95, 0), (0.95, -0.14), (0, 0.2)], 0.57, c if k % 2 else '#fff3de', plane='zy', layer='fabric')
    r.door(1.6, 2.3, '#2b2e35')
    r.box((4.0, 4.4, 0.5), (0.1, 0.1, 1.0), '#2b2e35'); r.cyl((4.0, 4.35, 0.95), 0.62, 0.07, '#1d1f25', axis='x', sides=26, rough=0.35); r.cyl((4.0, 4.35, 0.95), 0.24, 0.1, '#ffb35a', axis='x', sides=20, glow=0.4)

def cinema(r):
    W, D = 13.4, 9.6
    r.box((0, 0, -D / 2 - 0.1), (W, 7.2, D), '#6b2f3a', layer='plaster', bevel=0.04)
    n = 14; pts = [(-3.4 + 6.8 * k / n, 7.2 + 1.9 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    r.prism((0, 0, -0.45), pts, 0.8, '#6b2f3a', layer='plaster'); r.tube([(x, y + 0.06, 0.02) for x, y in pts], 0.09, '#ffcf6a', sides=6, glow=0.7)
    for s in (-1, 1):
        for k in range(3): r.box((s * (4.0 + k * 0.85), 3.4, 0.05), (0.34, 3.9 - k * 0.6, 0.24), '#e8c58a', layer='plaster'); r.box((s * (4.0 + k * 0.85), 3.5, 0.19), (0.08, 3.5 - k * 0.6, 0.04), '#ff8a5a' if k % 2 else '#ffcf6a', glow=0.6)
    r.box((0, 3.1, 0.55), (8.6, 0.95, 1.3), '#2a2630', bevel=0.03); r.box((0, 3.24, 1.22), (8.1, 0.68, 0.04), '#fff3d6', glow=0.5)
    for k in range(18): r.ball((-4.2 + k * 0.494, 4.12, 1.22), 0.075, '#ffe2a0', glow=0.9, detail=1); r.ball((-4.2 + k * 0.494, 3.04, 1.22), 0.075, '#ffe2a0', glow=0.9, detail=1)
    r.pane(0, 4.6, 0.0, 4.2, 2.1, frame='#e8c58a', bars=(4, 2))
    for x, a, b in ((-5.3, '#2f5f80', '#ffb35a'), (-3.4, '#c8553d', '#ffe2ad'), (3.4, '#3a5f4a', '#ffd9e0'), (5.3, '#5b4a86', '#ffe2ad')):
        r.box((x, 0.55, 0.02), (1.4, 2.0, 0.12), '#e8c58a'); r.box((x, 0.65, 0.1), (1.2, 1.8, 0.04), a, glow=0.12); r.ball((x, 1.75, 0.13), 0.3, b, (1, 1, 0.1), glow=0.25, detail=2); r.box((x, 0.85, 0.13), (0.8, 0.1, 0.02), b); r.box((x, 1.02, 0.13), (0.5, 0.07, 0.02), b)
    r.door(2.6, 2.4, '#8a6b4a')

def workshop(r):
    W, D = 10.4, 8.4
    r.box((0, 0, -D / 2 - 0.1), (W, 3.6, D), '#d8b98c', layer='wood', bevel=0.03); r.box((0, 0, -D / 2 - 0.1), (W + 0.1, 0.6, D + 0.1), '#9a948b', layer='stone')
    for k in range(3):
        x = -3.45 + k * 3.45; r.prism((x, 3.6, -D / 2 - 0.1), [(-1.75, 0), (1.75, 0), (-1.45, 2.0)], D, '#4c6b74', layer='shingle'); r.prism((x, 3.6, 0.02), [(-1.55, 0.12), (1.3, 0.12), (-1.36, 1.72)], 0.1, WARM, glow=0.4)
        r.box((x - 1.6, 3.6, -D / 2 - 0.1), (0.2, 2.05, D + 0.1), '#7a5a3c', layer='wood')
    r.pane(-3.1, 0.75, 0.0, 3.2, 2.3, frame='#7a5a3c', bars=(4, 3)); r.pane(3.1, 0.75, 0.0, 3.2, 2.3, frame='#7a5a3c', bars=(4, 3)); r.door(1.7, 2.35, '#4c6b74')
    r.cyl((4.2, 3.4, -6.6), 0.42, 3.6, '#a8573f', sides=12, layer='stone'); r.cyl((4.2, 7.0, -6.6), 0.52, 0.2, '#8f8a80', sides=12)
    for x, c, h in ((-4.6, '#c8785a', 0.7), (-4.0, '#7f9aa0', 0.5), (4.5, '#d9a45a', 0.62)): r.lathe((x, 0, 0.55), [(0.18, 0), (0.3, h * 0.45), (0.2, h * 0.8), (0.25, h)], c, sides=14, rough=0.35)
    r.prism((0, 2.75, 0.0), [(0, 0.3), (1.0, 0), (1.0, -0.1), (0, 0.15)], 2.6, '#c8553d', plane='zy', layer='fabric')

def arcade(r):
    W, D = 14.4, 9.6
    for x, w, h, c in ((-5.0, 4.4, 5.2, '#e2574a'), (5.0, 4.4, 5.8, '#3d6fd0'), (0, 5.8, 7.2, '#ffc23d')): r.box((x, 0, -D / 2 - 0.1), (w, h, D), c, layer='plaster', bevel=0.08)
    n = 20
    for q, c in ((2.35, '#ff6fa8'), (2.0, '#fff3de'), (1.65, '#5fd0ff')):
        r.tube([(math.cos(a) * q, 1.3 + math.sin(a) * q * 1.12, 0.05) for a in [math.pi * k / n for k in range(n + 1)]], 0.13, c, sides=6, glow=0.75)
        for s in (-1, 1): r.box((s * q, 0, 0.05), (0.24, 1.32, 0.24), c, glow=0.75)
    r.door(1.9, 2.4, '#33324f', glass='#ffd1f0')
    star = [(math.cos(math.pi / 2 + k * math.pi / 5) * (1.05 if k % 2 == 0 else 0.46), math.sin(math.pi / 2 + k * math.pi / 5) * (1.05 if k % 2 == 0 else 0.46)) for k in range(10)]
    r.prism((0, 5.4, 0.16), star, 0.3, '#fff3a8', glow=0.8, bevel=0.03)
    for x, c in ((-6.2, '#ffc23d'), (-5.0, '#fff3de'), (-3.8, '#5fd0ff')): r.ball((x, 3.9, 0.0), 0.42, c, (1, 1, 0.4), glow=0.5, detail=2)
    r.pane(-5.0, 0.6, 0.0, 3.2, 2.2, frame='#fff3de', bars=(2, 1), color='#ffb0dc'); r.pane(5.0, 0.6, 0.0, 3.2, 2.2, frame='#fff3de', bars=(2, 1), color='#a9e6ff')
    for k in range(4): r.box((3.6 + k * 0.95, 3.4 + (k % 2) * 0.55, 0.05), (0.72, 0.72, 0.2), ['#ff6fa8', '#ffc23d', '#5fd98a', '#fff3de'][k], glow=0.45, bevel=0.05)
    for x in (-7.0, -2.95, 2.95, 7.0): r.ball((x, 5.9 if abs(x) > 5 else 7.4, -0.4), 0.3, '#fff3de', glow=0.5, detail=2)

def tower(r):
    r.cyl((0, 0, -6.0), 5.7, 3.8, '#e4ddd0', sides=32, layer='concrete'); r.cyl((0, 3.8, -6.0), 6.0, 0.3, '#3a4a66', sides=32)
    for k in range(9):
        a = math.pi * (0.12 + 0.76 * k / 8)
        if abs(k - 4) > 0: r.box((math.cos(a) * 5.7, 0.7, -6.0 + math.sin(a) * 5.7), (1.35, 2.5, 0.14), WARM, turn=-(a - math.pi / 2), glow=0.4, rough=0.2)
    r.box((0, 0, -0.35), (3.2, 3.2, 0.9), '#3a4a66', bevel=0.04); r.door(1.8, 2.4, '#27334f', z=0.12)
    for k in range(6):
        a = k * math.tau / 6; r.tube([(math.cos(a) * 3.0, 4.0, -6 + math.sin(a) * 3.0), (math.cos(a) * 1.5, 16, -6 + math.sin(a) * 1.5), (math.cos(a) * 1.35, 31, -6 + math.sin(a) * 1.35)], 0.3, '#f2ece0', sides=6, layer='concrete')
    r.cyl((0, 4.0, -6.0), 0.95, 28, '#8fb0c9', sides=16, glow=0.12, rough=0.3)
    for y in (10, 16, 22, 27): r.tube([(math.cos(a) * (1.75 + (16 - min(y, 16)) * 0.13), y, -6 + math.sin(a) * (1.75 + (16 - min(y, 16)) * 0.13)) for a in [k * math.tau / 18 for k in range(18)]], 0.16, '#c8553d', sides=6, closed=True)
    r.lathe((0, 30.4, -6.0), [(1.4, 0), (4.6, 1.5), (4.8, 1.9)], '#f2ece0', sides=32, layer='concrete'); r.cyl((0, 32.3, -6.0), 4.65, 2.1, '#ffdf9e', sides=32, glow=0.42, rough=0.2)
    for k in range(16): a = k * math.tau / 16; r.box((math.cos(a) * 4.68, 32.3, -6 + math.sin(a) * 4.68), (0.14, 2.1, 0.14), '#3a4a66', turn=-a)
    r.lathe((0, 34.4, -6.0), [(5.1, 0), (5.1, 0.35), (3.2, 1.3), (0.7, 1.8), (0, 1.9)], '#c8553d', sides=32, rough=0.5); r.cyl((0, 36.2, -6.0), 0.16, 5.6, '#f2ece0', top=0.05, sides=8); r.ball((0, 41.9, -6.0), 0.3, '#ff6a4a', glow=1.0, detail=2)

def sauna(r):
    W, D = 14.4, 10.4
    r.box((0, 0, -D / 2 - 0.1), (W, 1.0, D), '#8f8a80', layer='stone', bevel=0.05)
    for k in range(7): r.box((0, 1.0 + k * 0.36, -D / 2 - 0.1), (W - 0.2, 0.33, D - 0.2), '#a9764a' if k % 2 else '#b9845a', layer='wood', bevel=0.06)
    r.gable(0, 3.5, -D / 2 - 0.1, W, D, 2.9, '#4f4a44', axis='x', over=0.9, wall='#b9845a')
    r.gable(0, 3.1, 0.1, 4.6, 2.4, 1.6, '#4f4a44', axis='z', over=0.35, wall='#c8966a')
    for x in (-2.0, 2.0): r.cyl((x, 0, 1.0), 0.17, 3.2, '#8a5f3c', sides=10, layer='bark')
    r.door(1.9, 2.35, '#5b3a28')
    for x in (-4.9, 4.9): r.pane(x, 1.4, 0.02, 2.4, 1.4, frame='#5b3a28', bars=(3, 2))
    r.lathe((5.2, 0, -12.0 + 3.2), [(2.2, 0), (2.25, 5.6), (1.7, 6.8), (0.7, 7.5), (0, 7.6)], '#c98d5c', sides=20, layer='plaster')
    r.cyl((-5.0, 4.4, -7.6), 0.45, 3.6, '#8f8a80', sides=10, layer='stone'); r.cyl((-5.0, 8.0, -7.6), 0.55, 0.22, '#6d6860', sides=10)
    for k in range(3):
        x = -0.75 + k * 0.75; r.tube([(x + 0.13 * math.sin(t * 1.5), 3.72 + t * 0.17, 1.52) for t in range(6)], 0.055, '#ffcf87', sides=5, glow=0.7)
    for x, h in ((-6.4, 0.9), (-5.7, 0.6), (6.3, 0.8)): r.ball((x, h * 0.4, 0.6), h * 0.7, '#87837a', (1, 0.8, 0.9), detail=1, layer='rock')

def greenhouse(r):
    W, D = 15.4, 11.4; n = 14
    arch = [(-W / 2, 0), (-W / 2, 2.2)] + [(-math.cos(math.pi * k / n) * W / 2, 2.2 + math.sin(math.pi * k / n) * 4.6) for k in range(1, n)] + [(W / 2, 2.2), (W / 2, 0)]
    r.prism((0, 0, -D / 2 - 0.1), arch, D, '#bfe3c6', glow=0.2, rough=0.12)
    for z in (0, -2.85, -5.7, -8.55, -11.4): r.tube([(x, y + 0.02, z - 0.1) for x, y in arch], 0.1, '#f4f4ee', sides=5, rough=0.4)
    for k in (1, 4, 7, 10, 13, 15): x, y = arch[k]; r.box((x, y - 0.05, -D / 2 - 0.1), (0.1, 0.1, D), '#f4f4ee')
    for k in range(1, 7): r.box((-W / 2 + k * W / 7, 0, 0.0), (0.1, 2.2 + 4.6 * math.sin(math.acos(max(-1, min(1, 1 - 2 * k / 7)))), 0.1), '#f4f4ee')
    r.box((0, 0, -D / 2 - 0.1), (W + 0.3, 0.7, D + 0.3), '#b0644a', layer='stone'); r.box((0, 2.6, 0.02), (W - 0.6, 0.1, 0.12), '#f4f4ee')
    r.gable(0, 2.7, 0.5, 2.6, 1.6, 0.9, '#7fae86', layer='none', over=0.2, wall='#d6eed8')
    for s in (-1, 1): r.box((s * 1.25, 0, 0.5), (0.14, 2.75, 1.5), '#f4f4ee')
    r.door(1.7, 2.4, '#3f6b4e', z=0.62, glass='#d6f2cf')
    for x, y, q in ((-5.6, 1.7, 0.9), (-3.9, 2.4, 1.1), (4.0, 2.2, 1.1), (5.8, 1.6, 0.85)): r.ball((x, y, -0.05), q, '#5d8f58' if x < 0 else '#6fa05f', (1, 1, 0.12), detail=2, layer='grass')
    for x, y, c in ((-5.3, 2.2, '#ff8fa8'), (-4.2, 3.0, '#ffc23d'), (-3.6, 1.9, '#ff8fa8'), (3.7, 2.8, '#ffb35a'), (4.5, 2.0, '#ffb35a'), (5.9, 1.9, '#ff8fa8')): r.ball((x, y, 0.08), 0.15, c, detail=1)
    for s in (-1, 1):
        for k in range(3): r.cyl((s * (2.4 + k * 0.75), 0, 0.75), 0.24, 0.34, '#c8785a', top=0.29, sides=10); r.ball((s * (2.4 + k * 0.75), 0.55, 0.75), 0.33, ['#6fa05f', '#e98fa6', '#d8c04a'][k], detail=1, layer='grass')

def eatery(r):
    W, D = 11.4, 8.4
    r.box((0, 0, -D / 2 - 0.1), (W, 3.4, D), '#5f8791', layer='wood', bevel=0.03); r.box((0, 0, -D / 2 - 0.1), (W + 0.1, 0.5, D + 0.1), '#8f8a80', layer='stone')
    r.gable(0, 3.4, -D / 2 - 0.1, W, D, 2.5, '#3f4650', axis='x', over=0.6, wall='#5f8791')
    r.pane(-3.5, 0.95, 0.0, 3.2, 1.7, frame='#fff3de', bars=(4, 1)); r.pane(3.5, 0.95, 0.0, 3.2, 1.7, frame='#fff3de', bars=(4, 1)); r.door(1.7, 2.3, '#8a5a35')
    for k in range(18): r.prism((-5.1 + k * 0.6, 2.72, 0.0), [(0, 0.42), (1.25, 0), (1.25, -0.16), (0, 0.24)], 0.6, '#c8402f' if k % 2 else '#fff3de', plane='zy', layer='fabric')
    y = 4.75; r.ball((0, y, 0.75), 0.85, '#e2482f', (1.15, 0.72, 0.4), detail=3, rough=0.4)
    for s in (-1, 1):
        r.ball((s * 0.28, y + 0.6, 0.98), 0.09, '#1d1f25', detail=1)
        r.tube([(s * 0.8, y + 0.2, 0.75), (s * 1.35, y + 0.55, 0.8), (s * 1.25, y + 1.05, 0.85)], 0.11, '#e2482f', sides=6); r.ball((s * 1.2, y + 1.25, 0.88), 0.27, '#e2482f', (0.8, 1.2, 0.5), detail=2, rough=0.4)
        for k in range(3): r.tube([(s * 0.8, y - 0.1 - k * 0.16, 0.72), (s * (1.35 + k * 0.05), y - 0.05 - k * 0.25, 0.76), (s * (1.5 - k * 0.1), y - 0.45 - k * 0.22, 0.8)], 0.06, '#d13f28', sides=5)
    r.box((0, 3.9, 0.45), (0.5, 0.5, 0.5), '#3f4650')
    for x in (-5.2, -4.55, 5.1): r.lathe((x, 0, 0.75), [(0.26, 0), (0.33, 0.35), (0.27, 0.72), (0, 0.72)], '#8a5f3c', sides=12, layer='wood')
    for x in (-1.55, 1.55): r.ball((x, 2.35, 1.35), 0.2, '#ffb35a', (1, 1.15, 1), glow=0.7, detail=2)

def temple(r):
    W, D = 11.6, 7.6
    r.box((0, 0, -D / 2 - 0.3), (W + 1.2, 0.75, D + 0.6), '#a39d92', layer='stone', bevel=0.04)
    for k in range(3): r.box((0, 0, 0.12 + k * 0.28), (2.6, 0.66 - k * 0.22, 0.34), '#b5afa4', layer='stone')
    r.box((0, 0.75, -D / 2 - 0.4), (W - 1.4, 3.0, D - 1.6), '#efe4cf', layer='plaster')
    front = -0.75
    for k in range(6): r.cyl((-5.2 + k * 2.08, 0.75, front + 0.2), 0.2, 3.0, '#a8442f', sides=12)
    for k in range(5): r.pane(-4.16 + k * 2.08, 0.95, front - 0.32, 1.62, 2.1, frame='#3f6b5a', bars=(4, 5), glow=0.36)
    r.box((0, 3.6, front + 0.15), (W - 0.8, 0.34, 0.3), '#2f7a68')
    for k in range(18): r.box((-5.1 + k * 0.6, 3.94, front + 0.24), (0.3, 0.3, 0.5), ['#c8553d', '#2f7a68', '#e6b13a', '#3d6aa8'][k % 4])
    n = 16; hx, hz = 7.3, 5.4; ridge = 3.2; rings = 6; base = 4.05; top = 7.3
    import bmesh
    from roomkit import V
    bm = bmesh.new(); grid = []
    for j in range(rings + 1):
        t = j / rings; row = []; y = base + (top - base) * (t ** 1.55); x1 = hx + (ridge - hx) * t; z1 = hz * (1 - t) + 0.12 * t
        for q in range(4):
            for i in range(n // 4 * 2):
                s = i / (n // 4 * 2) * 2 - 1
                x, z = [(s * x1, z1), (x1, -s * z1), (-s * x1, -z1), (-x1, s * z1)][q]
                lift = 0.75 * (abs(s) ** 3) * (1 - t) ** 2
                row.append(bm.verts.new(V(x, y + lift, z - D / 2 - 0.3)))
        grid.append(row)
    m = len(grid[0])
    for a, b in zip(grid, grid[1:]):
        for i in range(m): bm.faces.new([a[i], a[(i + 1) % m], b[(i + 1) % m], b[i]])
    bm.faces.new(grid[-1]); low = [bm.verts.new(v.co - __import__('mathutils').Vector((0, 0, 0.22))) for v in grid[0]]
    for i in range(m): bm.faces.new([low[i], low[(i + 1) % m], grid[0][(i + 1) % m], grid[0][i]])
    bm.faces.new(low); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); r._add(bm, dict(color='#4a4f57', layer='shingle', rough=0.8), angle=50)
    r.box((0, top - 0.05, -D / 2 - 0.3), (ridge * 2 + 0.6, 0.42, 0.34), '#3a3e45'); 
    for s in (-1, 1): r.box((s * (ridge + 0.25), top + 0.2, -D / 2 - 0.3), (0.3, 0.55, 0.4), '#3a3e45')
    for x in (-3.4, 3.4): r.ball((x, 3.15, front + 0.75), 0.24, '#ff9a6a', (1, 1.1, 1), glow=0.6, detail=2)

if __name__ == '__main__':
    for name in sys.argv[1:]:
        r = Front(name); globals()[name](r); r.save()
