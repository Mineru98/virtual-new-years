"""방에 되풀이해서 놓는 가구와 소품. 좌표는 roomkit과 같다(바닥 가운데가 원점, turn 0이면 앞이 +z)."""
import math, random

def at(x, z, turn, dx, dz):
    """가구를 기준으로 한 자리를 방 좌표로"""
    return x + dx * math.cos(turn) + dz * math.sin(turn), z - dx * math.sin(turn) + dz * math.cos(turn)

class Kit:
    """가구를 (x, z, turn) 자리에 놓는다. y는 바닥 높이"""
    def __init__(self, r): self.r = r

    def local(self, x, z, turn=0.0, y=0.0):
        r = self.r
        class L:
            def box(_, p, size, color, **k):
                a, c = at(x, z, turn, p[0], p[2]); return r.box((a, y + p[1], c), size, color, turn=turn + k.pop('turn', 0), **k)
            def cyl(_, p, rad, h, color, **k):
                a, c = at(x, z, turn, p[0], p[2]); ax = k.get('axis', 'y')
                if ax != 'y': k['turn'] = turn
                return r.cyl((a, y + p[1], c), rad, h, color, **k)
            def ball(_, p, rad, color, **k):
                a, c = at(x, z, turn, p[0], p[2]); return r.ball((a, y + p[1], c), rad, color, **k)
            def lathe(_, p, prof, color, **k):
                a, c = at(x, z, turn, p[0], p[2]); return r.lathe((a, y + p[1], c), prof, color, **k)
            def cushion(_, p, size, color, **k):
                a, c = at(x, z, turn, p[0], p[2]); return r.cushion((a, y + p[1], c), size, color, turn=turn, **k)
            def tube(_, ps, rad, color, **k):
                return r.tube([(at(x, z, turn, p[0], p[2])[0], y + p[1], at(x, z, turn, p[0], p[2])[1]) for p in ps], rad, color, **k)
        return L()

    # ---- 껍데기 ----
    def shell(self, X, Z, H, wall, floor='#c39a6b', layer='wood', ceil='#efe3cd', holes=None, side=None, base='#6d4a31', door=0.0, frame='#6d4a31', doorcolor='#7a5236', rough=0.45, top=True, wl='plaster'):
        """네 벽과 바닥, 천장. holes = {'n': [...], 'e': [...], 's': [...], 'w': [...]} 각 구멍은 (왼쪽에서의 거리, 너비, 높이, 키)이고 문은 저절로 난다."""
        r = self.r; holes = holes or {}; side = side or wall
        r.floor(-X, X, -Z, Z, floor, layer, rough=rough)
        if top: r.ceiling(-X, X, -Z, Z, H, ceil)
        gate = (X - door - 0.65, 1.3, 0.0, 2.3)
        r.wall(-X, -Z, X, -Z, H, wall, holes=holes.get('n', []), layer=wl); r.wall(X, -Z, X, Z, H, side, holes=holes.get('e', []), layer=wl)
        r.wall(X, Z, -X, Z, H, wall, holes=[*holes.get('s', []), gate], layer=wl); r.wall(-X, Z, -X, -Z, H, side, holes=holes.get('w', []), layer=wl)
        r.box((door, 0, Z + 0.14), (1.3, 2.3, 0.06), doorcolor, layer='wood')
        for s in (-1, 1): r.box((door + s * 0.32, 0.9, Z + 0.1), (0.5, 1.2, 0.03), '#f3dfb4', glow=0.12); r.box((door + s * 0.72, 0, Z - 0.02), (0.14, 2.42, 0.1), frame, layer='wood')
        r.box((door, 2.3, Z - 0.02), (1.58, 0.14, 0.1), frame, layer='wood')
        if base:
            for s in (-1, 1): r.box((s * (X - 0.02), 0, 0), (0.04, 0.12, 2 * Z), base, layer='wood')
            r.box((0, 0, -Z + 0.02), (2 * X, 0.12, 0.04), base, layer='wood')
            for a, b in ((-X, door - 0.72), (door + 0.72, X)): r.box(((a + b) / 2, 0, Z - 0.02), (b - a, 0.12, 0.04), base, layer='wood')

    def panes(self, X, Z, side, holes, color='#5d4736', bars=(2, 2), r=0.03):
        line = {'n': (-X, -Z, X, -Z), 'e': (X, -Z, X, Z), 's': (X, Z, -X, Z), 'w': (-X, Z, -X, -Z)}[side]
        for h in holes: self.r.window(*line, h, color, bars=bars, r=r)

    def beams(self, X, Z, H, color, step=2.4, size=0.18):
        n = int(2 * X / step)
        for i in range(n + 1): self.r.box((-X + 0.1 + i * (2 * X - 0.2) / n, H - size, 0), (size * 0.8, size, 2 * Z), color, layer='wood')

    # ---- 앉는 것 ----
    def chair(self, x, z, turn=0.0, color='#b5654f', wood='#7a5236', h=0.43, y=0.0, back=True):
        l = self.local(x, z, turn, y)
        for a in (-0.18, 0.18):
            for b in (-0.17, 0.17): l.box((a, 0, b), (0.035, h - 0.03, 0.035), wood, layer='wood')
        l.box((0, h - 0.045, 0), (0.44, 0.05, 0.42), color, layer='fabric', bevel=0.015)
        if back:
            for a in (-0.18, 0.18): l.box((a, h, -0.19), (0.035, 0.42, 0.03), wood, layer='wood')
            l.box((0, h + 0.2, -0.19), (0.4, 0.2, 0.03), color, layer='fabric', bevel=0.01)

    def stool(self, x, z, h=0.45, color='#b5654f', leg='#4a3a2c', y=0.0, rad=0.19):
        r = self.r; r.cyl((x, y, z), rad * 0.95, 0.025, leg, sides=14); r.cyl((x, y + 0.02, z), 0.028, h - 0.08, leg, sides=8, metal=0.5); r.cyl((x, y + h - 0.07, z), rad, 0.07, color, sides=18, layer='fabric', bevel=0.015)

    def sofa(self, x, z, turn=0.0, w=1.7, color='#73846f', cush='#7f917a', h=0.42, y=0.0):
        l = self.local(x, z, turn, y)
        l.box((0, 0.07, 0), (w, h - 0.18, 0.82), color, layer='fabric', bevel=0.05, segments=2)
        l.box((0, 0.2, -0.36), (w, 0.66, 0.22), color, layer='fabric', bevel=0.08, segments=2)
        for s in (-1, 1): l.box((s * (w / 2 + 0.06), 0.07, 0), (0.18, 0.5, 0.84), color, layer='fabric', bevel=0.07, segments=2)
        n = max(1, round(w / 0.8))
        for i in range(n): l.cushion(((i - (n - 1) / 2) * w / n, h - 0.15, 0.06), (w / n - 0.02, 0.17, 0.68), cush)

    def mat(self, x, z, turn=0.0, color='#c65f4c', y=0.0, s=0.58): self.r.cushion((x, y, z), (s, 0.12, s), color, turn=turn)

    # ---- 상 ----
    def table(self, x, z, w=1.2, d=0.7, h=0.72, color='#8a5a35', turn=0.0, leg=None, y=0.0, t=0.045):
        l = self.local(x, z, turn, y); leg = leg or color
        l.box((0, h - t, 0), (w, t, d), color, layer='wood', bevel=0.012)
        for a in (-1, 1):
            for b in (-1, 1): l.box((a * (w / 2 - 0.07), 0, b * (d / 2 - 0.07)), (0.055, h - t, 0.055), leg, layer='wood')

    def round(self, x, z, rad=0.42, h=0.72, color='#8a5a35', leg='#4a3a2c', y=0.0, layer='wood'):
        r = self.r; r.cyl((x, y + h - 0.04, z), rad, 0.04, color, sides=28, layer=layer, bevel=0.01); r.cyl((x, y + 0.02, z), 0.04, h - 0.06, leg, sides=10); r.cyl((x, y, z), rad * 0.55, 0.03, leg, sides=20)

    def counter(self, x, z, w, d=0.7, h=0.95, color='#7a5236', top='#f3eee4', turn=0.0, y=0.0, slats=True):
        l = self.local(x, z, turn, y)
        l.box((0, 0, 0), (w, h - 0.05, d), color, layer='wood', bevel=0.01); l.box((0, h - 0.05, 0), (w + 0.08, 0.05, d + 0.08), top, rough=0.3, bevel=0.01)
        if slats:
            for i in range(int(w / 0.22)): l.box((-w / 2 + 0.11 + i * 0.22, 0.08, d / 2 + 0.005), (0.16, h - 0.2, 0.02), color, layer='wood', bevel=0.006)

    # ---- 벽과 천장 ----
    def shelf(self, x, z, w, h=2.0, d=0.34, turn=0.0, color='#a87c54', rows=4, fill='books', seed=1, dark='#5c4029', y=0.0, wide=1.0):
        l = self.local(x, z, turn, y); rnd = random.Random(seed); step = (h - 0.12) / rows
        l.box((0, 0, -d / 2 + 0.02), (w, h, 0.03), dark, layer='wood')
        for s in (-1, 1): l.box((s * (w / 2 - 0.02), 0, 0), (0.04, h, d), color, layer='wood')
        for j in range(rows + 1): l.box((0, 0.06 + j * step - 0.03, 0), (w, 0.035, d), color, layer='wood')
        for j in range(rows):
            a = -w / 2 + 0.07; base = 0.066 + j * step
            while a < w / 2 - 0.1:
                kind = fill if fill != 'mix' else rnd.choice(['books', 'books', 'jars'])
                if kind == 'books' and rnd.random() > 0.12:
                    q = rnd.uniform(0.03, 0.055) * wide; t = min(step - 0.07, rnd.uniform(0.2, 0.32))
                    l.box((a + q / 2, base, 0.02), (q, t, d * 0.62), rnd.choice(['#b6483c', '#e6d3a8', '#4c6a80', '#6d8557', '#caa15a', '#8a5f7d', '#2f4858', '#d98a5b']), layer='fabric'); a += q + 0.004
                else:
                    q = rnd.uniform(0.045, 0.07); t = min(step - 0.09, rnd.uniform(0.12, 0.24))
                    l.lathe((a + q, base, 0.03), [(0, 0), (q, 0), (q * 1.05, t * 0.7), (q * 0.6, t * 0.9), (q * 0.65, t), (0, t)], rnd.choice(['#d9a441', '#8fa7a0', '#e8dcc6', '#c98d6a', '#7f9aa6', '#b5654f']), sides=10, rough=0.3); a += q * 2 + 0.05

    def pendant(self, x, z, y, H, color='#fdf0d2', rad=0.24, glow=0.3, watts=0, light='#ffd3a0'):
        r = self.r; r.cyl((x, y + 0.28, z), 0.006, H - y - 0.28, '#3a3530', sides=5); r.lathe((x, y, z), [(rad, 0), (rad * 1.08, 0.1), (rad * 0.85, 0.24), (0.06, 0.3), (0, 0.3)], color, sides=18, glow=glow, layer='fabric'); r.cyl((x, y + 0.004, z), rad * 0.94, 0.006, '#fff1cf', sides=18, glow=glow + 0.2)
        if watts: r.lamp((x, y - 0.14, z), light, watts, 0.18)

    def picture(self, x, y, z, w, h, turn, paint, frame='#6d4a31'):
        """paint(l, w, h)로 액자 안을 그린다."""
        l = self.local(x, z, turn, y); l.box((0, 0, 0), (w + 0.08, h + 0.08, 0.03), frame, layer='wood'); l.box((0, 0.04, 0.012), (w, h, 0.02), '#f2e8d4')
        if paint: paint(l, w, h)

    def curtain(self, x, z, w, h, color, turn=0.0, y=0.0, folds=None, deep=0.07, layer='fabric'):
        """주름진 커튼"""
        n = folds or max(3, int(w / 0.16)); pts = []
        for i in range(n * 2 + 1): pts.append((-w / 2 + w * i / (n * 2), deep if i % 2 else -deep))
        back = [(a, b - 0.02) for a, b in reversed(pts)]
        out = []
        for a, b in pts + back: p = at(0, 0, turn, a, b); out.append(p)
        self.r.prism((x, y, z), out, h, color, plane='xz', layer=layer, rough=0.95)

    # ---- 소품 ----
    def rug(self, x, z, w, d, a='#8f3b38', b='#d8c09a', y=0.0):
        self.r.box((x, y, z), (w, 0.016, d), a, layer='fabric', rough=0.97, bevel=0.005); self.r.box((x, y + 0.01, z), (w - 0.24, 0.012, d - 0.24), b, layer='fabric', rough=0.97)

    def plant(self, x, z, s=1.0, pot='#c98d6a', green=('#5f8f52', '#4f7f4a'), y=0.0, n=11):
        r = self.r; r.lathe((x, y, z), [(0, 0), (0.15 * s, 0), (0.2 * s, 0.32 * s), (0.17 * s, 0.32 * s), (0, 0.28 * s)], pot, sides=14, rough=0.7)
        for k in range(n):
            a = k * 2.4; h = (0.6 + (k % 4) * 0.2) * s
            r.tube([(x, y + 0.28 * s, z), (x + math.cos(a) * 0.1 * s, y + h, z + math.sin(a) * 0.1 * s), (x + math.cos(a) * 0.32 * s, y + h + 0.14 * s, z + math.sin(a) * 0.32 * s)], 0.01 * s, '#4f7a48', sides=4)
            r.ball((x + math.cos(a) * 0.38 * s, y + h + 0.12 * s, z + math.sin(a) * 0.38 * s), 0.13 * s, green[k % len(green)], scale=(1, 0.2, 0.75), detail=1)

    def cup(self, x, y, z, color='#f5efe2', drink='#6b3f24', s=1.0):
        self.r.lathe((x, y, z), [(0, 0.004), (0.025 * s, 0), (0.038 * s, 0.06 * s), (0.034 * s, 0.06 * s), (0.03 * s, 0.045 * s), (0, 0.045 * s)], color, sides=12, rough=0.25); self.r.cyl((x, y + 0.046 * s, z), 0.031 * s, 0.003, drink, sides=10, rough=0.15)

    def plate(self, x, y, z, rad=0.12, color='#f7f3ea'): self.r.lathe((x, y, z), [(0, 0.004), (rad * 0.6, 0), (rad, 0.018), (rad * 0.95, 0.02), (rad * 0.58, 0.008), (0, 0.008)], color, sides=18, rough=0.2)

    def bowl(self, x, y, z, rad=0.1, color='#f5efe2', soup='#efe3bd'):
        self.r.lathe((x, y, z), [(0, 0.01), (rad * 0.5, 0), (rad * 0.95, rad * 0.55), (rad, rad * 0.8), (rad * 0.92, rad * 0.8), (rad * 0.8, rad * 0.5), (0, rad * 0.5)], color, sides=16, rough=0.2); self.r.cyl((x, y + rad * 0.52, z), rad * 0.84, 0.006, soup, sides=14, rough=0.3)

    def candle(self, x, y, z, h=0.12, rad=0.03, color='#fbf0da', flame=True):
        self.r.cyl((x, y, z), rad, h, color, sides=10, rough=0.6)
        if flame: self.r.ball((x, y + h + 0.03, z), 0.016, '#ffd27a', scale=(1, 2, 1), detail=1, glow=1.0)

    def lantern(self, x, y, z, rad=0.16, color='#e2574a', glow=0.4, H=None):
        r = self.r; r.lathe((x, y, z), [(0, 0), (rad * 0.5, 0), (rad, rad * 0.7), (rad, rad * 1.3), (rad * 0.5, rad * 2), (0, rad * 2)], color, sides=14, glow=glow, layer='fabric')
        for h in (0, rad * 2): r.cyl((x, y + h - 0.01, z), rad * 0.52, 0.02, '#c9a24a', sides=12, metal=0.6)
        if H: r.cyl((x, y + rad * 2, z), 0.005, H - y - rad * 2, '#3a3530', sides=4)

    def person(self, x, z, turn=0.0, coat='#23262e', skin='#f0d2b0', hair='#3a2a22', sit=False, y=0.0, skirt=False):
        """연주자나 배우. 1.2 m쯤의 단순한 사람"""
        l = self.local(x, z, turn, y); low = 0.42 if sit else 0.0
        if sit: l.box((0, 0.34, 0.16), (0.3, 0.14, 0.4), coat, layer='fabric', bevel=0.04); l.box((0, 0, 0.32), (0.26, 0.38, 0.12), coat, layer='fabric', bevel=0.03)
        elif skirt: l.lathe((0, 0, 0), [(0, 0), (0.3, 0), (0.15, 0.5), (0, 0.5)], coat, sides=14, layer='fabric')
        else: l.box((0, 0, 0), (0.24, 0.5, 0.17), '#1c1e24', layer='fabric', bevel=0.03)
        t = low if sit else 0.48
        l.lathe((0, t, 0), [(0, 0), (0.17, 0), (0.16, 0.2), (0.09, 0.36), (0, 0.38)], coat, sides=12, layer='fabric')
        l.ball((0, t + 0.52, 0.01), 0.17, skin, detail=2); l.ball((0, t + 0.57, -0.03), 0.18, hair, detail=2, scale=(1, 0.9, 0.95))
        for s in (-1, 1): l.tube([(s * 0.13, t + 0.3, 0), (s * 0.2, t + 0.14, 0.08), (s * 0.1, t + 0.14, 0.24)], 0.035, coat, sides=6); l.ball((s * 0.09, t + 0.14, 0.26), 0.04, skin, detail=1)
