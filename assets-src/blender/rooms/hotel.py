"""해돋이 호텔: 로비와 프런트와 딸기 뷔페(가운데 앞), 온수 풀(왼쪽 뒤), 바와 작은 무대(오른쪽 뒤), 객실(오른쪽 앞).
방 사이는 1 m씩 떨어져 있어서 카메라가 벽 밖으로 조금 나가도 옆방의 벽이 가리지 않는다."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import bmesh
from mathutils import Vector
from roomkit import Room, V

class Lean(Room):
    """방 네 개를 한 파일에 넣으려고 삼각형을 아끼는 Room. 넓은 면만 잘게 나누고, 작은 모서리의 둥글림과 바닥에 닿는 면은 뺀다."""
    def _add(self, bm, look, angle=38):
        bm.normal_update()
        hidden = [f for f in bm.faces if f.normal.z < -0.99 and all(abs(v.co.z) < 0.021 for v in f.verts)] if self.now is None else []
        if hidden and len(bm.faces) > 1: bmesh.ops.delete(bm, geom=hidden, context='FACES')
        if self.now is None and any(f.calc_area() > 1.6 and min(e.calc_length() for e in f.edges) > 0.5 for f in bm.faces):
            for _ in range(7):
                long = {e for f in bm.faces if f.calc_area() > 0.12 for e in f.edges if e.calc_length() > self.grid and min(k.calc_length() for k in f.edges) > 0.16}
                if not long: break
                bmesh.ops.subdivide_edges(bm, edges=list(long), cuts=1, use_grid_fill=True)
        return super()._add(bm, look, angle)
    def box(self, at, size, color, bevel=0.0, near=False, **k): return super().box(at, size, color, bevel=bevel if near or bevel >= 0.035 or self.now else 0.0, **k)
    def cushion(self, at, size, color, puff=0.35, turn=0.0, **look):
        """roomkit의 쿠션보다 성긴 쿠션"""
        x, y, z = at; w, h, d = size; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
        for v in bm.verts:
            a, b, c = v.co * 2; lift = 1 - puff * max(abs(a), abs(b)) ** 4; soft = 1 - 0.06 * (a * a * b * b); v.co = Vector((a * w / 2 * soft, b * d / 2 * soft, c * h / 2 * lift))
        import mathutils
        bm.transform(mathutils.Matrix.Translation(V(x, y + h / 2, z)) @ mathutils.Matrix.Rotation(turn, 4, 'Z'))
        return self._add(bm, dict(color=color, **{'rough': 0.95, 'layer': 'fabric', **look}), angle=80)

r = Lean('hotel', tess=2.4, samples=int(os.environ.get('SAMPLES', 128))); r.grid = 0.72
BUILT = os.environ.get('HOTEL_BUILT', '/root/work/models2/hotel/built.json')
IVORY, WALNUT, BRASS, TEAL, CREAM = '#efe6d6', '#6b4530', '#cfa04a', '#2f5d62', '#f6eedf'
sin, cos, pi = math.sin, math.cos, math.pi
class Some(dict):
    """같은 부품의 복사본까지 한 번에 삼각형 수를 정한다."""
    def _k(self, name): return next((k for k in self if name.startswith(k)), None)
    def __contains__(self, name): return self._k(name) is not None
    def __getitem__(self, name): return dict.__getitem__(self, self._k(name))
brass = dict(color=BRASS, metal=0.85, rough=0.28)

def shell(x0, x1, z0, z1, h, color, n=(), e=(), s=(), w=(), deep=(), **look):
    """네 벽. 구멍은 벽을 안에서 바라볼 때가 아니라 wall의 규칙(북: 왼→오, 동: 뒤→앞, 남: 오→왼, 서: 앞→뒤)으로 잰다."""
    for k, (a, holes) in dict(n=((x0, z0, x1, z0), n), e=((x1, z0, x1, z1), e), s=((x1, z1, x0, z1), s), w=((x0, z1, x0, z0), w)).items():
        r.wall(*a, h, color, holes=list(holes), thick=0.5 if k in deep else 0.22, **look)
def skirting(x0, x1, z0, z1, color, gaps=(), h=0.14):
    """걸레받이. gaps = [(면, 시작, 끝)]은 문 자리"""
    for side, a, b, fixed in (('n', x0, x1, z0 + 0.02), ('s', x0, x1, z1 - 0.02), ('w', z0, z1, x0 + 0.02), ('e', z0, z1, x1 - 0.02)):
        cut = sorted((g[1], g[2]) for g in gaps if g[0] == side); at = a
        for g0, g1 in [*cut, (b, b)]:
            if g0 - at > 0.05:
                m, l = (at + g0) / 2, g0 - at
                r.box((m, 0, fixed) if side in 'ns' else (fixed, 0, m), (l, h, 0.04) if side in 'ns' else (0.04, h, l), color, layer='wood')
            at = g1
def plant(x, z, s=1.0, pot='#d9cbb2', leaf=('#4f7f4a', '#6a9a57')):
    r.lathe((x, 0, z), [(0, 0), (0.2 * s, 0), (0.25 * s, 0.42 * s), (0.21 * s, 0.42 * s), (0, 0.38 * s)], pot, sides=14, rough=0.5)
    for k in range(7):
        a = k * 2.4; l = (0.75 + (k % 3) * 0.18) * s; q = (0.42 + (k % 2) * 0.12) * s
        r.tube([(x, 0.4 * s, z), (x + cos(a) * q * 0.35, l + 0.3 * s, z + sin(a) * q * 0.35), (x + cos(a) * q, l + 0.12 * s, z + sin(a) * q)], 0.011 * s, leaf[0], sides=3)
        r.ball((x + cos(a) * q * 0.8, l + 0.24 * s, z + sin(a) * q * 0.8), 0.24 * s, leaf[k % 2], scale=(0.75 * abs(cos(a)) + 0.3, 0.28, 0.75 * abs(sin(a)) + 0.3), detail=1, layer='grass')

# ═════════ 로비와 뷔페: x -7.5..5.5, z 0.5..8, 높이 4.4 ═════════
AX0, AX1, AZ0, AZ1, AH = -7.5, 5.5, 0.5, 8.0, 4.4
r.floor(AX0, AX1, AZ0, AZ1, '#e6dac4', 'none', rough=0.16)
for z in (AZ0 + 0.45, AZ1 - 0.45): r.box(((AX0 + AX1) / 2, 0, z), (AX1 - AX0 - 0.9, 0.004, 0.12), '#a9804f', rough=0.2)
for x in (AX0 + 0.45, AX1 - 0.45): r.box((x, 0, (AZ0 + AZ1) / 2), (0.12, 0.004, AZ1 - AZ0 - 0.9), '#a9804f', rough=0.2)
r.ceiling(AX0, AX1, AZ0, AZ1, AH, '#f4ecdc')
pool_door, bar_door, room_door = (2.1, 1.8, 0, 2.75), (9.75, 1.8, 0, 2.75), (0.5, 1.3, 0, 2.3)     # 로비의 북, 북, 동쪽 벽
front_door = (4.5, 1.6, 0, 2.5); wide = [(0.9, 2.4, 0.7, 2.7), (7.6, 2.4, 0.7, 2.7)]
shell(AX0, AX1, AZ0, AZ1, AH, IVORY, n=[pool_door, bar_door], e=[room_door], s=[front_door, *wide], deep='ne', reveal='#d8c4a0')
for w in wide: r.window(AX1, AZ1, AX0, AZ1, w, bars=(3, 3), r=0.022, color='#7a5a3a')
skirting(AX0, AX1, AZ0, AZ1, WALNUT, [('n', -5.4, -3.6), ('n', 2.25, 4.05), ('e', 1.0, 2.3), ('s', -0.6, 1.0)])
# 출입문: 나무 틀에 불빛이 비치는 유리문
r.box((0.2, 0, AZ1 + 0.14), (1.6, 2.5, 0.05), '#cfe0e4', glow=0.12, rough=0.1)
for x in (-0.55, 0.2, 0.95): r.box((x, 0, AZ1 + 0.08), (0.1, 2.5, 0.08), WALNUT, layer='wood')
for y in (0, 1.0, 2.4): r.box((0.2, y, AZ1 + 0.08), (1.6, 0.1, 0.08), WALNUT, layer='wood')
for x in (0.08, 0.32): r.cyl((x, 1.05, AZ1 + 0.0), 0.016, 0.5, sides=8, **brass)
# 문과 통로의 테두리
def frame(x0, x1, z, h, face, color=WALNUT):
    for x in (x0 - 0.07, x1 + 0.07): r.box((x, 0, z + face * 0.03), (0.14, h + 0.14, 0.08), color, layer='wood', bevel=0.012)
    r.box(((x0 + x1) / 2, h, z + face * 0.03), (x1 - x0, 0.14, 0.08), color, layer='wood', bevel=0.012)
frame(-5.4, -3.6, AZ0, 2.75, 1); frame(2.25, 4.05, AZ0, 2.75, 1)
r.floor(-5.4, -3.6, -0.5, 0.5, '#cdbb9c', 'none', rough=0.2); r.floor(2.25, 4.05, -0.5, 0.5, '#4a3a5c', 'none', rough=0.2); r.floor(5.5, 6.5, 1.0, 2.3, '#a88a68', 'wood')
for x, c in ((-4.5, '#8fe0e2'), (3.15, '#ff8ad0')): r.box((x, 2.9, AZ0 + 0.05), (1.3, 0.05, 0.05), c, glow=0.8)
for z in (0.93, 2.37): r.box((AX1 - 0.03, 0, z), (0.08, 2.44, 0.14), WALNUT, layer='wood', bevel=0.012)
r.box((AX1 - 0.03, 2.3, 1.65), (0.08, 0.14, 1.3), WALNUT, layer='wood', bevel=0.012)
# 벽기둥과 몰딩
for x in (AX0 + 0.12, -2.9, 1.5, AX1 - 0.12):
    r.box((x, 0, AZ0 + 0.1), (0.36, AH - 0.24, 0.16), '#e3d4b8', bevel=0.02); r.box((x, AH - 0.34, AZ0 + 0.13), (0.46, 0.12, 0.24), BRASS, metal=0.8, rough=0.3)
for z in (AZ0 + 0.1, AZ1 - 0.1): r.box(((AX0 + AX1) / 2, AH - 0.2, z), (AX1 - AX0, 0.2, 0.2), '#e3d4b8', bevel=0.03)
for x in (AX0 + 0.1, AX1 - 0.1): r.box((x, AH - 0.2, (AZ0 + AZ1) / 2), (0.2, 0.2, AZ1 - AZ0), '#e3d4b8', bevel=0.03)
r.box((0.2, AH - 0.09, 4.4), (5.6, 0.05, 3.4), '#fbf1da')
for z in (2.66, 6.14): r.box((0.2, AH - 0.1, z), (5.72, 0.06, 0.08), '#d9b978', metal=0.4, rough=0.4)
for x in (-2.64, 3.04): r.box((x, AH - 0.1, 4.4), (0.08, 0.06, 3.4), '#d9b978', metal=0.4, rough=0.4)
# 북쪽 벽 가운데의 해돋이 부조
sx, sy, sz = -0.7, 2.35, AZ0 + 0.03
r.cyl((sx, sy, sz + 0.02), 1.22, 0.05, '#e9c98a', axis='z', sides=44, metal=0.4, rough=0.4)
for k in range(24):
    a = 2 * pi * k / 24; l = 1.52 if k % 2 else 1.38
    r.prism((sx, sy, sz + 0.03), [(cos(a - 0.035) * 1.26, sin(a - 0.035) * 1.26), (cos(a) * l, sin(a) * l), (cos(a + 0.035) * 1.26, sin(a + 0.035) * 1.26)], 0.04, **brass)
r.cyl((sx, sy + 0.12, sz + 0.05), 0.62, 0.06, '#ff9d5c', axis='z', sides=36, glow=0.42)
for j, (y, c) in enumerate(((-0.28, '#e88a5a'), (-0.5, '#8fb3b4'), (-0.74, '#4d8086'), (-0.98, '#2f5d62'))):
    w = math.sqrt(max(0.05, 1.15 ** 2 - (abs(y) * 0.98) ** 2)); n = 14
    top = [(-w + 2 * w * i / n, y + (0.07 if (i + j) % 2 else 0)) for i in range(n + 1)]
    low = [(cos(t) * 1.17, sin(t) * 1.17) for t in [-pi / 2 + (pi / 2 - math.asin(min(1, abs(y) / 1.17))) * k for k in (0.9, 0.45, 0, -0.45, -0.9)]]
    r.prism((sx, sy, sz + 0.06 + j * 0.018), top + low, 0.03, c, rough=0.4)
# 가운데 깔개와 꽃 탁자
r.cyl((-1.3, 0, 4.4), 1.5, 0.014, '#8c4a42', sides=40, layer='fabric', rough=0.98); r.cyl((-1.3, 0.003, 4.4), 1.3, 0.014, '#d8b98c', sides=40, layer='fabric', rough=0.98); r.cyl((-1.3, 0.006, 4.4), 1.12, 0.014, '#8c4a42', sides=40, layer='fabric', rough=0.98)
r.lathe((-1.3, 0.015, 4.4), [(0, 0), (0.3, 0), (0.28, 0.05), (0.07, 0.12), (0.06, 0.5), (0.16, 0.62), (0, 0.62)], WALNUT, sides=20, rough=0.35)
r.cyl((-1.3, 0.63, 4.4), 0.52, 0.045, '#f3ece0', sides=30, rough=0.12, bevel=0.012)
r.lathe((-1.3, 0.675, 4.4), [(0, 0), (0.1, 0), (0.17, 0.12), (0.15, 0.26), (0.09, 0.34), (0.11, 0.4), (0, 0.36)], TEAL, sides=20, rough=0.15)
for k in range(16):
    a = k * 2.4; q = 0.1 + 0.3 * (k / 16) ** 0.5; h = 1.42 - 0.3 * (k / 16) + 0.05 * (k % 3)
    r.tube([(-1.3, 1.02, 4.4), (-1.3 + cos(a) * q * 0.5, h - 0.12, 4.4 + sin(a) * q * 0.5), (-1.3 + cos(a) * q, h, 4.4 + sin(a) * q)], 0.008, '#5b7f4c', sides=4)
    r.ball((-1.3 + cos(a) * q, h + 0.03, 4.4 + sin(a) * q), 0.085, ['#e2655a', '#f6d2bf', '#f1a26d', '#fbf0e0'][k % 4], scale=(1, 0.75, 1), detail=1, layer='fabric')
# 프런트: 손님은 x=-4.9에서 서쪽을 본다
r.box((-5.85, 0, 3.3), (0.62, 0.98, 3.3), WALNUT, layer='wood', bevel=0.02); r.box((-5.82, 0.98, 3.3), (0.8, 0.055, 3.46), '#f1e8da', rough=0.14, bevel=0.014, near=True)
for k in range(9): r.box((-5.53, 0.12, 1.85 + k * 0.362), (0.03, 0.76, 0.27), '#7d5339', layer='wood', bevel=0.012); r.box((-5.512, 0.2, 1.85 + k * 0.362), (0.012, 0.6, 0.03), **brass)
r.box((-5.525, 0.02, 3.3), (0.03, 0.05, 3.3), '#ffcf8e', glow=0.5)
r.box((-6.0, 0.98, 4.55), (0.3, 0.32, 0.42), '#23262d', rough=0.2, bevel=0.015, turn=0.0, tilt=(0, 0.2))
r.box((-5.86, 1.035, 2.05), (0.28, 0.03, 0.4), '#8c4a42', layer='fabric', bevel=0.006); r.box((-5.86, 1.06, 2.05), (0.24, 0.012, 0.36), '#fbf6ea')
r.lathe((-6.0, 1.035, 1.75), [(0, 0), (0.09, 0), (0.1, 0.02), (0.02, 0.05), (0.015, 0.36), (0, 0.36)], sides=14, **brass); r.lathe((-6.0, 1.36, 1.75), [(0.17, 0), (0.09, 0.2), (0, 0.2)], '#fbe6bd', sides=20, glow=0.35, layer='fabric')
r.box((-7.35, 0, 3.3), (0.3, 1.05, 3.2), '#7d5339', layer='wood', bevel=0.02); r.box((-7.4, 1.05, 3.3), (0.2, 1.75, 3.2), '#5c3b29', layer='wood', bevel=0.02)
for i in range(7):
    for j in range(4):
        z, y = 1.96 + i * 0.446, 1.13 + j * 0.42; r.box((-7.31, y, z), (0.05, 0.36, 0.39), '#c49a6a' if (i + j) % 2 else '#b78b5c', layer='wood')
        if (i * 3 + j) % 4 != 1: r.box((-7.27, y + 0.08, z), (0.012, 0.11, 0.045), ['#b5473d', '#2f5d62', '#d9a441'][(i + j) % 3], bevel=0.004)
        if (i * 5 + j) % 7 == 2: r.box((-7.27, y + 0.02, z + 0.1), (0.05, 0.2, 0.13), '#fbf4e4', bevel=0.004, tilt=(0, 0.1))
r.box((-7.38, 2.82, 3.3), (0.3, 0.08, 3.4), **brass)
# 벽난로와 소파
r.box((-7.25, 0, 6.75), (0.5, 1.25, 1.7), '#e9dfcd', rough=0.5, bevel=0.02); r.box((-7.2, 1.25, 6.75), (0.66, 0.08, 1.9), '#f6efe2', rough=0.3, bevel=0.015); r.box((-7.3, 1.33, 6.75), (0.4, AH - 1.6, 1.2), '#e9dfcd', rough=0.6)
r.box((-7.02, 0.08, 6.75), (0.06, 0.78, 1.0), '#1b1512'); r.box((-6.98, 0, 6.75), (0.4, 0.06, 1.3), '#8d8478', rough=0.5)
for z, t in ((6.6, 0.3), (6.88, -0.35), (6.72, 0.1)): r.cyl((-6.9, 0.16 + (0.08 if t == 0.1 else 0), z), 0.05, 0.46, '#5a3b28', axis='z', turn=t, sides=8, layer='bark')
r.box((-6.9, 0.06, 6.75), (0.2, 0.05, 0.6), '#ff7a30', glow=0.7)
r.cyl((-7.05, 2.1, 6.75), 0.36, 0.05, axis='x', sides=30, **brass); r.cyl((-7.02, 2.1, 6.75), 0.31, 0.05, '#fbf6ea', axis='x', sides=30, rough=0.3)
for a, l in ((0.5, 0.17), (2.1, 0.24)): r.tube([(-6.985, 2.1, 6.75), (-6.985, 2.1 + cos(a) * l, 6.75 + sin(a) * l)], 0.012, '#2a2320', sides=5)
r.box((-4.95, 0.1, 6.75), (0.9, 0.3, 2.0), TEAL, layer='fabric', rough=0.95, bevel=0.06, segments=2); r.box((-4.6, 0.3, 6.75), (0.26, 0.62, 2.0), TEAL, layer='fabric', rough=0.95, bevel=0.1, segments=2)
for z in (5.82, 7.68): r.box((-4.95, 0.1, z), (0.9, 0.5, 0.2), '#295156', layer='fabric', rough=0.95, bevel=0.08, segments=2)
for z in (6.32, 7.18): r.cushion((-5.05, 0.36, z), (0.72, 0.14, 0.84), '#37696e')
r.cushion((-4.8, 0.5, 6.05), (0.16, 0.4, 0.4), '#e0a458', turn=0.15); r.cushion((-4.8, 0.5, 7.45), (0.16, 0.4, 0.4), '#c9695a', turn=-0.15)
r.box((-6.1, 0, 6.75), (1.5, 0.016, 2.2), '#c9a47c', layer='fabric', rough=0.98, bevel=0.005)
# 짐수레: 황동 새장 모양에 가방
for x in (-2.75, -2.15):
    for z in (7.05, 7.55): r.cyl((x, 0.02, z), 0.05, 0.04, '#2a2624', axis='x', sides=10); r.cyl((x, 0.1, z), 0.014, 1.2, sides=6, **brass)
    r.tube([(x, 1.3, 7.05), (x, 1.5, 7.15), (x, 1.56, 7.3), (x, 1.5, 7.45), (x, 1.3, 7.55)], 0.014, sides=6, **brass)
r.tube([(-2.75, 1.56, 7.3), (-2.15, 1.56, 7.3)], 0.014, sides=6, **brass); r.box((-2.45, 0.08, 7.3), (0.72, 0.05, 0.62), '#8c4a42', layer='fabric', bevel=0.01)
r.box((-2.5, 0.13, 7.28), (0.52, 0.32, 0.4), '#b5654f', layer='fabric', bevel=0.04, rough=0.7); r.box((-2.42, 0.45, 7.3), (0.4, 0.24, 0.32), '#e6d3a8', layer='fabric', bevel=0.04, rough=0.7)
for x in (-2.64, -2.36): r.box((x, 0.13, 7.075), (0.05, 0.325, 0.012), '#5a3526')
plant(-7.0, 5.35, 0.9); plant(5.0, 7.45, 1.15); plant(5.0, 2.95, 0.95); plant(-3.05, 1.15, 0.8, '#b5654f')
# 샹들리에
cx, cz = -0.2, 4.4
r.cyl((cx, 3.5, cz), 0.012, 0.8, sides=6, **brass)
for R, y, n in ((0.86, 3.05, 18), (0.55, 2.86, 12), (0.27, 2.7, 7)):
    r.tube([(cx + cos(2 * pi * k / 24) * R, y + 0.2, cz + sin(2 * pi * k / 24) * R) for k in range(24)], 0.018, closed=True, sides=4, **brass)
    for k in range(n): a = 2 * pi * k / n; r.lathe((cx + cos(a) * R, y, cz + sin(a) * R), [(0, 0), (0.032, 0.05), (0.032, 0.13), (0.012, 0.18), (0, 0.18)], '#fff3d8', sides=5, glow=0.55, rough=0.1)
for k in range(4): a = pi / 4 + k * pi / 2; r.tube([(cx, 3.72, cz), (cx + cos(a) * 0.86, 3.25, cz + sin(a) * 0.86)], 0.008, sides=5, **brass)

# ───────── 뷔페 상: 두 사람은 뒤(z=3.35)에서 앞을 본다 ─────────
bx, bz = 2.7, 4.25
r.box((bx, 0, bz), (3.4, 0.8, 0.95), '#fbf5ea', layer='fabric', rough=0.95, bevel=0.03); r.box((bx, 0.8, bz), (3.5, 0.04, 1.05), '#fffaf0', layer='fabric', rough=0.9, bevel=0.012, near=True)
for k in range(11): r.lathe((bx - 1.62 + k * 0.324, 0.62, bz + 0.49), [(0.16, 0.18), (0.13, 0.08), (0.04, 0.02), (0, 0.0)], '#f2b9b4', sides=8, layer='fabric', rough=0.95)
r.box((bx, 0.84, bz), (3.3, 0.006, 0.3), '#e79a94', layer='fabric', rough=0.95)
food = lambda c, **k: dict(color=c, rough=0.55, **k)
r.built(BUILT, {'tower__stem': brass, 'tower__plate': dict(color='#fbf7f0', rough=0.12), 'tower__rim': brass, 'tower__berry': food('#d7222c', ) | dict(rough=0.28), 'tower__leaf': food('#5f9a48'), 'tower__tart': food('#cf944f'), 'tower__cream': food('#fff0cf'), 'tower__cake': food('#f0d49c'), 'tower__icing': food('#fffaf2'), 'tower__macaron': food('#ee97a6'), 'tower__filling': food('#fff2e6'), 'tower__swirl': food('#fffaf2')},
        at=(bx - 1.22 - 1.2, 0.846, bz - 0.02), tris=Some({'tower__berry': 46, 'tower__leaf': 14, 'tower__macaron': 52, 'tower__filling': 12, 'tower__tart': 40, 'tower__cream': 24, 'tower__stem': 130, 'tower__plate': 110, 'tower__rim': 78, 'tower__swirl': 70, 'tower__cake': 10, 'tower__icing': 10}))
def tray(x, z, w, d, c='#e9e3d6'): r.box((x, 0.845, z), (w, 0.018, d), c, metal=0.75, rough=0.22, bevel=0.008)
def berry(x, y, z, s=1.0): r.lathe((x, y, z), [(0, 0), (0.016 * s, 0.012 * s), (0.024 * s, 0.032 * s), (0.02 * s, 0.046 * s), (0, 0.05 * s)], '#d7222c', sides=6, rough=0.3); r.cyl((x, y + 0.046 * s, z), 0.017 * s, 0.006 * s, '#5f9a48', top=0.004, sides=5)
tray(bx - 0.42, bz - 0.2, 0.62, 0.42)
for i in range(5):
    for j in range(3): x, z = bx - 0.66 + i * 0.12, bz - 0.32 + j * 0.12; r.cyl((x, 0.863, z), 0.042, 0.045, ['#f7c9cf', '#fff3e2'][(i + j) % 2], top=0.036, sides=12, rough=0.4); berry(x, 0.905, z, 0.8)
r.lathe((bx + 0.32, 0.845, bz - 0.2), [(0, 0), (0.1, 0), (0.05, 0.03), (0.2, 0.12), (0.24, 0.17), (0.225, 0.17), (0, 0.09)], '#dfe9ea', sides=22, rough=0.08)
for k in range(17): a = k * 2.4; q = 0.17 * math.sqrt(k / 17); berry(bx + 0.32 + cos(a) * q, 0.97 + 0.07 * (1 - k / 17), bz - 0.2 + sin(a) * q, 1.35)
# 초콜릿 분수(흐르는 초콜릿은 게임에서 그린다)
fx = bx + 1.2
r.cyl((fx, 0.845, bz), 0.2, 0.05, '#c9ccd0', metal=0.8, rough=0.2, sides=26); r.lathe((fx, 0.89, bz), [(0, 0.03), (0.24, 0.03), (0.27, 0.08), (0.255, 0.08), (0.235, 0.05), (0, 0.045)], '#d6d9dc', metal=0.8, rough=0.18, sides=28)
r.cyl((fx, 0.92, bz), 0.035, 0.5, '#d6d9dc', metal=0.8, rough=0.2, sides=12)
for R, y in ((0.18, 1.08), (0.125, 1.24), (0.075, 1.38)): r.lathe((fx, y, bz), [(0, 0.0), (R * 0.8, 0.0), (R, 0.03), (R * 0.9, 0.035), (0, 0.02)], '#d6d9dc', metal=0.8, rough=0.18, sides=24)
for k in range(5):
    a = 0.3 + k * 0.42; x, z = fx + cos(a) * 0.42 - 0.05, bz + sin(a) * 0.36 + 0.02
    if z < bz + 0.45: r.tube([(x, 0.85, z), (x, 1.03, z)], 0.006, '#e4c79a', sides=5); berry(x, 1.0, z, 1.1)
r.cyl((bx + 0.02, 0.845, bz + 0.2), 0.225, 0.012, '#ffffff', sides=34, rough=0.1); r.lathe((bx + 0.02, 0.85, bz + 0.2), [(0.19, 0.004), (0.235, 0.016), (0.242, 0.02), (0.236, 0.022), (0.185, 0.01)], '#dcae52', metal=0.8, rough=0.25, sides=34)
for x in (bx - 0.42, bx + 0.46): r.box((x, 0.845, bz + 0.22), (0.16, 0.014, 0.22), '#e79a94', layer='fabric', bevel=0.004); r.box((x - 0.02, 0.859, bz + 0.22), (0.012, 0.005, 0.17), **brass); r.box((x + 0.03, 0.859, bz + 0.22), (0.016, 0.005, 0.17), **brass)

# ═════════ 온수 풀: x -9..0, z -9..-0.5, 높이 4.4 ═════════
BX0, BX1, BZ0, BZ1, BH = -9.0, 0.0, -9.0, -0.5, 4.4
PX0, PX1, PZ0, PZ1, PD = -7.7, -1.5, -8.55, -4.3, -1.0
STONE, CEDAR = '#d9d0c0', '#a9744a'
for a in ((BX0, PX0, BZ0, BZ1), (PX1, BX1, BZ0, BZ1), (PX0, PX1, BZ0, PZ0), (PX0, PX1, PZ1, BZ1)): r.floor(*a, STONE, 'concrete', rough=0.35)
r.floor(PX0, PX1, PZ0, PZ1, '#5fb9bd', 'none', y=PD, rough=0.4)
pool_wall = dict(layer='none', rough=0.35, y=PD, thick=0.02)
r.wall(PX0, PZ0, PX1, PZ0, -PD, '#4aa3aa', **pool_wall); r.wall(PX1, PZ0, PX1, PZ1, -PD, '#4aa3aa', **pool_wall); r.wall(PX1, PZ1, PX0, PZ1, -PD, '#4aa3aa', **pool_wall); r.wall(PX0, PZ1, PX0, PZ0, -PD, '#4aa3aa', **pool_wall)
for i in range(1, 9): r.box((PX0 + i * (PX1 - PX0) / 9, PD, (PZ0 + PZ1) / 2), (0.03, 0.006, PZ1 - PZ0), '#8fd6d6')
for i in range(1, 6): r.box(((PX0 + PX1) / 2, PD, PZ0 + i * (PZ1 - PZ0) / 6), (PX1 - PX0, 0.006, 0.03), '#8fd6d6')
r.box(((PX0 + PX1) / 2, PD, PZ1 - 0.3), (PX1 - PX0, 0.54, 0.6), '#6cc4c6', bevel=0.03, rough=0.4)                 # 물속 의자. 앉는 면은 -0.46
for x in (-6.9, -5.3, -3.9, -2.3): r.cyl((x, -0.62, PZ1 - 0.61), 0.09, 0.03, '#fff0c4', axis='z', sides=14, glow=0.8)
for x in (-6.6, -4.6, -2.6): r.cyl((x, -0.5, PZ0 + 0.02), 0.11, 0.03, '#d8fff6', axis='z', sides=14, glow=0.8)
for a in (((PX0 + PX1) / 2, PZ1 + 0.14, PX1 - PX0 + 0.56, 0.28), ((PX0 + PX1) / 2, PZ0 - 0.14, PX1 - PX0 + 0.56, 0.28)): r.box((a[0], 0, a[1]), (a[2], 0.05, a[3]), '#efe8da', rough=0.3, bevel=0.018)
for x in (PX0 - 0.14, PX1 + 0.14): r.box((x, 0, (PZ0 + PZ1) / 2), (0.28, 0.05, PZ1 - PZ0), '#efe8da', rough=0.3, bevel=0.018)
r.ceiling(BX0, BX1, BZ0, BZ1, BH, CEDAR, 'wood')
north = (0.35, 8.3, 0.2, 3.6); west = (1.2, 6.9, 0.2, 3.6)
shell(BX0, BX1, BZ0, BZ1, BH, '#e2d8c6', n=[north], w=[west], s=[(3.6, 1.8, 0, 2.75)], deep='s', layer='plaster', reveal='#cbb898')
r.window(BX0, BZ0, BX1, BZ0, north, bars=(5, 1), r=0.03, color='#4b4a48'); r.window(BX0, BZ1, BX0, BZ0, west, bars=(4, 1), r=0.03, color='#4b4a48')
frame(-5.4, -3.6, BZ1, 2.75, -1, '#8a5f3e')
for i in range(15): r.box(((BX0 + BX1) / 2, BH - 0.14, BZ0 + 0.35 + i * 0.56), (BX1 - BX0, 0.12, 0.07), '#8f5d3a', layer='wood')
import random
rng = random.Random(3)
for i in range(16): x, z = rng.uniform(BX0 + 0.8, BX1 - 0.8), rng.uniform(BZ0 + 0.8, BZ1 - 0.8); r.cyl((x, BH - 0.55 - rng.random() * 0.5, z), 0.045, 0.08, '#ffe6b8', top=0.03, sides=8, glow=0.7); r.cyl((x, BH - 0.5, z), 0.004, 0.5, '#4a3a2c', sides=3)
# 동쪽 벽의 돌벽과 물줄기 자리, 수건 선반
r.box((BX1 - 0.08, 0, -6.4), (0.16, 3.3, 3.4), '#8d8a80', layer='stone', rough=0.8); r.box((BX1 - 0.3, 1.5, -6.4), (0.5, 0.08, 1.5), '#5d5a54', layer='stone', rough=0.6, bevel=0.02); r.box((BX1 - 0.2, 3.3, -6.4), (0.24, 0.06, 3.4), '#ffcf96', glow=0.5)
r.box((-1.05, 0, -0.78), (1.5, 1.7, 0.45), CEDAR, layer='wood', bevel=0.015)
for j in range(3):
    r.box((-1.05, 0.16 + j * 0.52, -0.98), (1.38, 0.44, 0.1), '#5c3b26', layer='wood')
    for i in range(5): r.cyl((-1.58 + i * 0.265, 0.27 + j * 0.52, -0.98), 0.09, 0.3, ['#fbf6ec', '#f3cbb5', '#a9d3d2'][(i + j) % 3], axis='z', sides=12, layer='fabric', rough=0.98)
# 선베드 둘과 작은 탁자
for x in (-7.6, -6.55):
    r.box((x, 0.2, -2.35), (0.66, 0.07, 1.25), CEDAR, layer='wood', bevel=0.012); r.box((x, 0.27, -2.35), (0.6, 0.09, 1.2), '#fbf4e6', layer='fabric', rough=0.95, bevel=0.03)
    r.prism((x, 0.24, -1.72), [(0, 0), (0.62, 0.55), (0.55, 0.63), (-0.06, 0.1)], 0.6, '#fbf4e6', plane='zy', layer='fabric', rough=0.95)
    for z in (-2.9, -1.8):
        for s in (-0.27, 0.27): r.box((x + s, 0, z), (0.05, 0.2, 0.05), CEDAR, layer='wood')
    r.cyl((x, 0.36, -2.75), 0.07, 0.5, '#f3a58d' if x < -7 else '#8cc6c6', axis='x', sides=12, layer='fabric', rough=0.98)
r.cyl((-7.08, 0, -1.7), 0.16, 0.42, CEDAR, sides=16, layer='wood'); r.cyl((-7.08, 0.42, -1.7), 0.2, 0.03, '#efe8da', sides=20, rough=0.3)
r.lathe((-7.08, 0.45, -1.7), [(0, 0), (0.04, 0), (0.05, 0.14), (0.042, 0.14), (0, 0.02)], '#ffd48c', sides=12, rough=0.1)
plant(-8.45, -1.1, 1.35, '#cfc3ae'); plant(-0.6, -8.45, 1.1, '#cfc3ae'); plant(-2.4, -1.05, 1.0, '#cfc3ae'); plant(-8.5, -8.6, 0.8, '#cfc3ae')
for x, z in ((-8.4, -3.7), (-0.75, -3.6)): r.box((x, 0, z), (0.3, 0.42, 0.3), '#cbb390', layer='wood', bevel=0.012); r.box((x, 0.05, z), (0.22, 0.32, 0.31), '#ffd9a0', glow=0.5); r.box((x, 0.05, z), (0.31, 0.32, 0.22), '#ffd9a0', glow=0.5)

# ═════════ 바와 작은 무대: x 1..10, z -9..-0.5, 높이 4.4 ═════════
CX0, CX1, CZ0, CZ1, CH = 1.0, 10.0, -9.0, -0.5, 4.4
INK, PLUM, NEON, CYAN = '#2b2742', '#4b3560', '#ff5fb8', '#54d8ff'
r.floor(CX0, CX1, CZ0, CZ1, '#40355a', 'none', rough=0.14); r.ceiling(CX0, CX1, CZ0, CZ1, CH, '#1d1a30')
cn = (0.3, 8.4, 0.5, 2.9)
shell(CX0, CX1, CZ0, CZ1, CH, '#54426c', n=[cn], s=[(5.95, 1.8, 0, 2.75)], deep='s', layer='fabric', reveal='#3a2f52')
r.window(CX0, CZ0, CX1, CZ0, cn, bars=(6, 1), r=0.025, color='#1a1826')
frame(2.25, 4.05, CZ1, 2.75, -1, '#2a2238')
for k in range(9): r.box((CX0 + 0.04, 0.1, CZ0 + 0.75 + k * 0.9), (0.06, 2.6, 0.78), '#63497e' if k % 2 else '#573f70', layer='fabric', rough=0.95, bevel=0.03)
r.box((CX0 + 0.09, 2.75, -4.75), (0.05, 0.05, 8.3), NEON, glow=0.95); r.box((CX1 - 0.05, 3.9, -4.75), (0.05, 0.05, 8.3), CYAN, glow=0.95)
for z in (CZ0 + 0.08, CZ1 - 0.08): r.box((5.5, 3.9, z), (8.9, 0.05, 0.05), CYAN if z < -5 else NEON, glow=0.95)
# 무대, 디제이 자리, 화면 틀, 조명 봉
r.box((5.5, 0, -7.75), (4.4, 0.34, 2.1), '#241f38', rough=0.3, bevel=0.02); r.box((5.5, 0.29, -6.69), (4.4, 0.035, 0.03), NEON, glow=1.0); r.box((5.5, 0.06, -6.69), (4.4, 0.03, 0.03), CYAN, glow=0.8)
r.box((5.5, 0, -6.5), (1.3, 0.17, 0.36), '#2f2947', rough=0.3, bevel=0.015)
r.box((5.5, 0.34, -7.35), (1.9, 0.62, 0.6), '#171527', rough=0.25, bevel=0.03); r.box((5.5, 0.96, -7.35), (2.0, 0.05, 0.7), '#2a2740', rough=0.2, bevel=0.012)
for i in range(9): r.box((4.72 + i * 0.195, 0.44, -7.04), (0.12, 0.1 + 0.34 * abs(sin(i * 1.3 + 0.6)), 0.02), [NEON, CYAN, '#ffd166'][i % 3], glow=0.85)
for x in (5.02, 5.98): r.cyl((x, 1.01, -7.33), 0.21, 0.03, '#12111c', sides=28, rough=0.25, metal=0.3); r.cyl((x, 1.04, -7.33), 0.235, 0.006, '#c8cad6', sides=28, metal=0.8, rough=0.25)
r.box((5.5, 1.01, -7.33), (0.3, 0.035, 0.42), '#1b1a28', rough=0.3); [r.cyl((5.42 + (k % 3) * 0.08, 1.045, -7.45 + (k // 3) * 0.11), 0.014, 0.02, [NEON, CYAN, '#ffd166'][k % 3], sides=8, glow=0.7) for k in range(9)]
for s in (-1, 1): x = 5.5 + s * 1.75; r.box((x, 0.34, -7.9), (0.62, 1.25, 0.5), '#1b1928', rough=0.5, bevel=0.03); r.cyl((x, 0.72, -7.64), 0.21, 0.03, '#0c0c12', axis='z', sides=22, rough=0.6); r.cyl((x, 0.72, -7.625), 0.08, 0.03, '#4b4960', axis='z', sides=16); r.cyl((x, 1.25, -7.64), 0.12, 0.03, '#0c0c12', axis='z', sides=18)
r.box((5.5, 2.36, -8.62), (3.1, 1.42, 0.1), '#141220', rough=0.3, bevel=0.02)
for z in (-6.7, -3.0): r.tube([(2.4, 4.0, z), (8.0, 4.0, z)], 0.04, '#8b8ca0', metal=0.7, rough=0.3, sides=8)
for x in (3.3, 4.8, 6.2, 7.7): r.cyl((x, 3.74, -6.7), 0.085, 0.22, '#17151f', top=0.06, sides=12); r.cyl((x, 3.73, -6.7), 0.075, 0.012, [NEON, '#ffd166', CYAN, '#a98bff'][int(x) % 4], sides=12, glow=1.0)
# 춤추는 바닥의 테두리(빛나는 판은 게임에서 그린다)
r.box((5.5, 0, -4.6), (4.5, 0.012, 3.5), '#15131f', rough=0.12)
# 바: 동쪽 벽
r.box((8.35, 0, -4.3), (0.6, 1.02, 4.4), '#34264a', rough=0.35, layer='wood', bevel=0.02); r.box((8.3, 1.02, -4.3), (0.84, 0.05, 4.6), '#1c1828', rough=0.08, bevel=0.012, near=True); r.box((8.03, 0.9, -4.3), (0.03, 0.03, 4.4), NEON, glow=1.0); r.box((8.04, 0.14, -4.3), (0.05, 0.035, 4.4), **brass)
for k in range(7): r.box((8.04, 0.24, -6.2 + k * 0.63), (0.02, 0.56, 0.5), '#46345f', layer='wood', bevel=0.01)
r.box((9.86, 0, -4.3), (0.28, 3.1, 4.4), '#241d36', rough=0.4, layer='wood')
for j, y in enumerate((1.12, 1.68, 2.24)):
    r.box((9.62, y, -4.3), (0.34, 0.03, 4.2), '#cfe9ff', rough=0.1, glow=0.18); r.box((9.71, y + 0.03, -4.3), (0.02, 0.46, 4.2), ['#ff9ad0', '#9fdcff', '#ffd39a'][j], glow=0.5)
    k = 0; z = -6.25
    while z < -2.3:
        k += 1; c = ['#3f7f62', '#c9853a', '#d8d4e6', '#8c3b52', '#e6c06a', '#4a6fa5'][(k * 5 + j * 2) % 6]; h = 0.2 + 0.05 * ((k * 3 + j) % 3)
        if (k + j) % 3 == 0: r.lathe((9.58, y + 0.03, z), [(0, 0), (0.035, 0), (0.006, 0.02), (0.006, 0.09), (0.045, 0.14), (0.04, 0.22), (0, 0.13)], '#eaf4ff', sides=6, rough=0.05, glow=0.12)
        else: r.lathe((9.58, y + 0.03, z), [(0, 0), (0.042, 0), (0.042, h * 0.62), (0.015, h * 0.78), (0.015, h), (0, h)], c, sides=6, rough=0.12, glow=0.1)
        z += 0.215
for z in (-5.9, -4.95, -3.65, -2.7):
    r.cyl((7.45, 0, z), 0.2, 0.025, '#5a5870', metal=0.7, rough=0.3, sides=14); r.cyl((7.45, 0.025, z), 0.025, 0.62, '#5a5870', metal=0.7, rough=0.3, sides=6); r.cyl((7.45, 0.63, z), 0.2, 0.09, '#b8407e' if z < -4.3 else '#2f8fae', sides=16, layer='fabric', rough=0.9, bevel=0.02)
for z in (-5.6, -3.2): r.cyl((8.35, 1.07, z), 0.05, 0.12, '#ffb36a', sides=10, glow=0.7, rough=0.2)
r.lathe((8.35, 1.07, -4.4), [(0, 0), (0.12, 0), (0.17, 0.1), (0.155, 0.1), (0, 0.04)], '#9fb7c4', sides=16, rough=0.15); [r.ball((8.35 + cos(k * 2.4) * 0.07, 1.17 + 0.03 * (k < 3), -4.4 + sin(k * 2.4) * 0.07), 0.045, ['#f0a93a', '#d8303a', '#8fbf4d'][k % 3], detail=1, rough=0.4) for k in range(8)]
# 동그란 서서 마시는 탁자. 두 사람 앞(z=-3.55)
r.cyl((5.5, 0.012, -3.5), 0.26, 0.03, '#5a5870', metal=0.7, rough=0.3, sides=20); r.cyl((5.5, 0.04, -3.5), 0.03, 0.62, '#5a5870', metal=0.7, rough=0.3, sides=10); r.cyl((5.5, 0.66, -3.5), 0.4, 0.035, '#1c1828', sides=30, rough=0.08, bevel=0.01); r.cyl((5.5, 0.652, -3.5), 0.385, 0.012, NEON, sides=30, glow=0.9)
# 잔 탑을 쌓는 탁자
r.cyl((2.0, 0, -4.2), 0.5, 0.72, '#efe4f6', sides=28, layer='fabric', rough=0.95, top=0.46); r.cyl((2.0, 0.72, -4.2), 0.52, 0.03, '#fbf4ff', sides=30, rough=0.12, bevel=0.01)
# 창가의 낮은 소파
for x, c in ((2.15, '#8c3b6a'), (8.85, '#2f6f8c')): r.box((x, 0.1, -8.35), (1.5, 0.3, 0.66), c, layer='fabric', rough=0.95, bevel=0.07, segments=2); r.box((x, 0.36, -8.62), (1.5, 0.2, 0.16), c, layer='fabric', rough=0.95, bevel=0.06, segments=2)

# ═════════ 객실: x 6.5..13, z 0.5..8, 높이 3.1 ═════════
DX0, DX1, DZ0, DZ1, DH = 6.5, 13.0, 0.5, 8.0, 3.1
OAK, ROSE, LINEN = '#b8906a', '#c98f86', '#faf3e8'
r.floor(DX0, DX1, DZ0, DZ1, '#b08a64', 'wood', rough=0.4); r.ceiling(DX0, DX1, DZ0, DZ1, DH, '#f6eee0')
south = (0.7, 5.1, 0.85, 1.95); ne = (3.75, 2.4, 0.5, 2.2); east = (0.6, 1.9, 0.5, 2.2)
shell(DX0, DX1, DZ0, DZ1, DH, '#efe2d2', s=[south], n=[ne], e=[east], w=[(5.7, 1.3, 0, 2.3)], deep='w', reveal='#ddccb4')
r.window(DX1, DZ1, DX0, DZ1, south, bars=(3, 1), r=0.026, color='#6d4a31'); r.window(DX0, DZ0, DX1, DZ0, ne, bars=(2, 1), r=0.026, color='#6d4a31'); r.window(DX1, DZ0, DX1, DZ1, east, bars=(2, 1), r=0.026, color='#6d4a31')
skirting(DX0, DX1, DZ0, DZ1, '#8a6a4c', [('w', 1.0, 2.3)], 0.12)
for z in (0.93, 2.37): r.box((DX0 + 0.03, 0, z), (0.08, 2.44, 0.14), '#8a6a4c', layer='wood', bevel=0.012)
r.box((DX0 + 0.03, 2.3, 1.65), (0.08, 0.14, 1.3), '#8a6a4c', layer='wood', bevel=0.012)
# 커튼: 창 양쪽의 주름
def curtain(x, z, along, c='#b9776c', h=2.62, n=6, w=0.09):
    for k in range(n): d = (k - (n - 1) / 2) * w; r.cyl((x + (d if along == 'x' else 0), 0.04, z + (0 if along == 'x' else d)), 0.055, h, c, sides=7, layer='fabric', rough=0.98)
for x in (12.6, 7.05): curtain(x, 7.86, 'x')
for x in (10.0, 12.82): curtain(x, 0.64, 'x', n=4)
curtain(12.86, 3.2, 'z', n=5)
r.tube([(6.8, 2.72, 7.86), (12.85, 2.72, 7.86)], 0.02, sides=6, **brass); r.tube([(9.7, 2.72, 0.64), (12.9, 2.72, 0.64)], 0.02, sides=6, **brass)
# 침대: 머리는 남쪽 창 아래, 두 사람은 발치(z=5.55)에 걸터앉아 북쪽을 본다
bx2 = 9.9
r.box((bx2, 0.08, 6.65), (2.15, 0.2, 2.35), OAK, layer='wood', bevel=0.02); r.box((bx2, 0, 7.86), (2.4, 1.02, 0.12), OAK, layer='wood', bevel=0.03); r.box((bx2, 0.2, 7.78), (2.2, 0.72, 0.08), ROSE, layer='fabric', rough=0.95, bevel=0.03)
r.cushion((bx2, 0.24, 6.62), (2.06, 0.26, 2.3), LINEN, puff=0.12); r.cushion((bx2, 0.42, 6.95), (2.1, 0.12, 1.55), '#f3ddcf', puff=0.3); r.box((bx2, 0.475, 6.28), (2.1, 0.03, 0.42), ROSE, layer='fabric', rough=0.95, bevel=0.012)
for x in (bx2 - 0.5, bx2 + 0.5): r.cushion((x, 0.5, 7.5), (0.8, 0.22, 0.46), '#fffaf2', puff=0.5); r.cushion((x * 0.7 + bx2 * 0.3, 0.52, 7.2), (0.42, 0.3, 0.2), '#d9a18f', puff=0.5)
for s in (-1, 1):
    x = bx2 + s * 1.42; r.box((x, 0, 7.55), (0.5, 0.48, 0.45), OAK, layer='wood', bevel=0.015); r.box((x, 0.27, 7.32), (0.44, 0.15, 0.02), '#a37b56', layer='wood', bevel=0.006); r.cyl((x, 0.35, 7.305), 0.014, 0.05, axis='x', sides=6, **brass)
    r.lathe((x, 0.48, 7.6), [(0, 0), (0.07, 0), (0.085, 0.09), (0.04, 0.17), (0.012, 0.2), (0.012, 0.28), (0, 0.28)], '#d9cbb2', sides=14, rough=0.3); r.lathe((x, 0.74, 7.6), [(0.15, 0), (0.1, 0.19), (0, 0.19)], '#fbe6bd', sides=18, glow=0.32, layer='fabric')
# 별빛 등(잠들 때 켜진다)
r.cyl((bx2 - 1.42, 0.48, 7.42), 0.055, 0.05, '#4c5a86', sides=14); r.ball((bx2 - 1.42, 0.57, 7.42), 0.07, '#6d7fb4', detail=2, rough=0.3)
r.box((bx2, 0, 4.9), (3.2, 0.016, 2.6), '#d6c3aa', layer='fabric', rough=0.98, bevel=0.005); r.box((bx2, 0.004, 4.9), (2.9, 0.016, 2.3), '#e9dcc8', layer='fabric', rough=0.98)
r.cyl((bx2, 0.015, 4.72), 0.2, 0.03, OAK, sides=18, layer='wood'); r.cyl((bx2, 0.04, 4.72), 0.035, 0.36, OAK, sides=10, layer='wood'); r.cyl((bx2, 0.4, 4.72), 0.42, 0.035, '#c49a72', sides=32, layer='wood', rough=0.35, bevel=0.01)
# 옷장, 가운, 화장대, 그림
r.box((6.85, 0, 4.4), (0.62, 2.25, 1.7), OAK, layer='wood', bevel=0.02)
for z in (3.98, 4.82): r.box((7.17, 0.1, z), (0.025, 2.05, 0.8), '#c9a47c', layer='wood', bevel=0.012); r.cyl((7.2, 0.95, 4.4 + (0.06 if z > 4.4 else -0.06)), 0.012, 0.3, sides=6, **brass)
r.box((6.85, 0, 6.35), (0.55, 0.74, 1.3), '#e9dcc6', layer='wood', bevel=0.015); r.box((6.85, 0.74, 6.35), (0.6, 0.03, 1.36), OAK, layer='wood', bevel=0.01)
r.cyl((6.54, 1.55, 6.35), 0.46, 0.04, axis='x', sides=32, **brass); r.cyl((6.56, 1.55, 6.35), 0.42, 0.04, '#cfdfe6', axis='x', sides=32, rough=0.03, metal=0.9)
r.lathe((6.85, 0.77, 6.0), [(0, 0), (0.05, 0), (0.07, 0.1), (0.03, 0.2), (0.04, 0.22), (0, 0.2)], '#5f8f8f', sides=12, rough=0.2); [r.ball((6.85 + cos(k * 2.1) * 0.06, 1.1 + 0.05 * (k % 3), 6.0 + sin(k * 2.1) * 0.08), 0.05, ['#f0c9c0', '#e58d80'][k % 2], detail=1, layer='fabric') for k in range(7)]
for z, c in ((2.75, '#fbf4e8'), (3.1, '#f1d6cc')): r.cyl((6.62, 1.72, z), 0.012, 0.12, axis='x', sides=6, **brass); r.cyl((6.68, 0.62, z), 0.15, 1.08, c, top=0.05, sides=9, layer='fabric', rough=0.98)
r.box((12.93, 1.3, 5.5), (0.05, 0.9, 1.25), WALNUT, layer='wood', bevel=0.01); r.box((12.9, 1.36, 5.5), (0.03, 0.78, 1.13), '#f2cfa0'); r.cyl((12.885, 1.66, 5.7), 0.15, 0.02, '#e8653a', axis='x', sides=22); r.box((12.88, 1.36, 5.5), (0.02, 0.26, 1.13), '#5b8a92'); r.box((12.875, 1.36, 5.3), (0.02, 0.15, 0.73), '#2f5d62')
r.box((12.55, 0.02, 5.6), (0.7, 0.34, 0.78), '#5f7f7a', layer='fabric', rough=0.95, bevel=0.08, segments=2); r.box((12.78, 0.3, 5.6), (0.24, 0.55, 0.78), '#5f7f7a', layer='fabric', rough=0.95, bevel=0.09, segments=2); r.cushion((12.5, 0.34, 5.6), (0.56, 0.12, 0.6), '#7f9f98')
plant(12.45, 7.25, 0.95); plant(9.55, 0.95, 0.7, '#c98d6a')
r.cyl((bx2, 2.5, 4.72), 0.008, DH - 2.5, sides=5, **brass); r.lathe((bx2, 2.2, 4.72), [(0.3, 0), (0.33, 0.1), (0.25, 0.26), (0.06, 0.33), (0, 0.33)], '#fdf0d2', sides=22, glow=0.28, layer='fabric', rough=0.9); r.cyl((bx2, 2.205, 4.72), 0.29, 0.006, '#fff1cf', sides=22, glow=0.45)

# ═════════ 빛 ═════════
r.lamp((-0.2, 2.6, 4.4), '#ffdcae', 105, 0.35); r.lamp((-5.6, 2.9, 3.3), '#ffd2a0', 38, 0.2); r.lamp((2.7, 3.0, 4.6), '#ffe2c0', 42, 0.25); r.lamp((-6.3, 0.75, 6.75), '#ff8a48', 20, 0.2); r.lamp((-0.7, 2.6, 1.4), '#ffb27a', 14, 0.2)
r.lamp((-4.6, 3.4, -5.8), '#ffe3bd', 60, 0.5); r.lamp((-2.0, 3.2, -2.2), '#ffd2a0', 34, 0.3); r.lamp((-7.6, 2.6, -2.2), '#ffd2a0', 26, 0.3)
for x in (-6.4, -4.6, -2.8): r.lamp((x, -0.45, -5.6), '#8ff2e2', 13, 0.12)
r.lamp((5.5, 3.4, -5.4), '#ff86c8', 34, 0.4); r.lamp((3.0, 2.8, -7.4), '#7a8cff', 24, 0.3); r.lamp((8.0, 2.8, -7.2), '#5fd0ff', 20, 0.3); r.lamp((9.2, 1.9, -4.3), '#ffb98a', 20, 0.3); r.lamp((3.2, 2.6, -2.4), '#c58bff', 24, 0.3); r.lamp((5.5, 1.9, -2.6), '#ffd9c8', 16, 0.3)
r.lamp((9.9, 1.95, 4.4), '#ffd9ac', 44, 0.3); r.lamp((8.45, 0.95, 7.1), '#ffc78c', 9, 0.12); r.lamp((11.35, 0.95, 7.1), '#ffc78c', 9, 0.12); r.lamp((7.7, 2.2, 2.0), '#ffe0ba', 12, 0.2)

# ═════════ 움직이는 것 ═════════
with r.part('bell', (-5.78, 1.036, 3.22)):
    r.built(BUILT, {'bell__foot': dict(color='#5b3826', rough=0.35, layer='wood'), 'bell__dome': dict(color='#dba63c', metal=1.0, rough=0.16), 'bell__band': dict(color='#a9741f', metal=0.9, rough=0.3), 'bell__knob': dict(color='#f0cf7a', metal=0.9, rough=0.2)}, at=(-5.78, 1.036, 3.22), scale=1.35, tris=Some({'bell__foot': 150, 'bell__dome': 420, 'bell__band': 140, 'bell__knob': 110}))
with r.part('key', (-5.72, 1.04, 2.7)):
    r.cyl((-5.72, 1.045, 2.78), 0.034, 0.008, sides=14, **brass); r.box((-5.72, 1.042, 2.69), (0.014, 0.01, 0.13), **brass); r.box((-5.735, 1.042, 2.64), (0.03, 0.01, 0.016), **brass); r.box((-5.735, 1.042, 2.665), (0.03, 0.01, 0.012), **brass); r.box((-5.72, 1.04, 2.88), (0.07, 0.014, 0.13), '#ffffff', bevel=0.006, rough=0.3)
tasty = dict(cake=(-0.105, -0.035), tart=(0.1, -0.055), macaron=(0.0, 0.1), choco=(-0.105, 0.085), pudding=(0.115, 0.075), sandwich=(0.005, -0.12))
px, py, pz = bx + 0.02, 0.862, bz + 0.2
def part(name): dx, dz = tasty[name]; return px + dx, pz + dz
x, z = part('cake')
with r.part('cake', (x, py, z)):
    for y, h, c in ((0, 0.022, '#f0d49c'), (0.022, 0.009, '#fffaf2'), (0.031, 0.022, '#f0d49c'), (0.053, 0.012, '#fffaf2')): r.prism((x, py + y, z), [(-0.055, 0.04), (0.055, 0.04), (0, -0.075)], h, c, plane='xz', rough=0.6)
    berry(x, py + 0.06, z + 0.01, 1.2)
x, z = part('tart')
with r.part('tart', (x, py, z)): r.cyl((x, py, z), 0.036, 0.024, '#cf944f', top=0.048, sides=16, rough=0.6); r.cyl((x, py + 0.02, z), 0.043, 0.01, '#ffe9b8', sides=16, rough=0.4); [berry(x + cos(k * 2.1) * 0.02, py + 0.026, z + sin(k * 2.1) * 0.02, 0.85) for k in range(3)]
x, z = part('macaron')
with r.part('macaron', (x, py, z)):
    for dx, y, c in ((-0.03, 0, '#ee97a6'), (0.034, 0, '#f6c3a8'), (0.0, 0.037, '#ee97a6')):
        r.lathe((x + dx, py + y, z), [(0, 0), (0.026, 0.002), (0.03, 0.012), (0.027, 0.014), (0.027, 0.02), (0.03, 0.022), (0.026, 0.034), (0, 0.037)], c, sides=14, rough=0.6)
x, z = part('choco')
with r.part('choco', (x, py, z)):
    for k, dx in enumerate((-0.028, 0.03)): berry(x + dx, py, z, 1.35); r.lathe((x + dx, py - 0.001, z), [(0, 0), (0.024, 0.015), (0.0345, 0.04), (0.03, 0.045), (0, 0.044)], '#4a2618', sides=10, rough=0.12)
x, z = part('pudding')
with r.part('pudding', (x, py, z)): r.cyl((x, py, z), 0.034, 0.075, '#fbd3d6', top=0.042, sides=16, rough=0.1); r.cyl((x, py + 0.07, z), 0.039, 0.014, '#e2475a', sides=16, rough=0.1); berry(x, py + 0.08, z, 0.9)
x, z = part('sandwich')
with r.part('sandwich', (x, py, z)):
    for k, (c, w) in enumerate((('#f6e6c4', 0.012), ('#fffaf2', 0.02), ('#f6e6c4', 0.012))): r.prism((x + (k - 1) * 0.017, py, z), [(-0.055, 0), (0.055, 0), (0, 0.075)], w, c, plane='zy', rough=0.7)
    for dz, y in ((-0.02, 0.018), (0.02, 0.018), (0, 0.042)): r.cyl((x, py + y, z + dz), 0.014, 0.026, '#d7222c', axis='x', sides=9, rough=0.3)
with r.part('blanket', (bx2, 0.5, 5.6)):
    r.cushion((bx2, 0.5, 5.42), (1.62, 0.13, 0.62), '#d98f7a', puff=0.55); r.cushion((bx2, 0.1, 5.13), (1.58, 0.46, 0.13), '#d98f7a', puff=0.45); [r.box((bx2 - 0.72 + k * 0.36, 0.105, 5.055), (0.05, 0.4, 0.012), '#f3cfae', layer='fabric', bevel=0.004) for k in range(5)]
with r.part('breakfast', (bx2, 0.436, 4.72)):
    y = 0.438; r.cyl((bx2, y, 4.72), 0.36, 0.014, '#8f6240', sides=30, layer='wood', rough=0.4); y += 0.014
    for s in (-1, 1):
        x = bx2 + s * 0.17; r.cyl((x, y, 4.78), 0.115, 0.01, '#ffffff', sides=22, rough=0.12)
        for i in range(2): r.box((x - 0.012 + i * 0.024, y + 0.01 + i * 0.017, 4.785 - i * 0.012), (0.115, 0.017, 0.115), '#d99c4e', bevel=0.006, turn=0.25 * s + i * 0.4)
        r.cyl((x, y + 0.044, 4.775), 0.032, 0.012, '#fffaf2', sides=12); berry(x, y + 0.05, 4.775, 0.95); berry(x + 0.07 * s, y + 0.012, 4.72, 0.85)
        r.cyl((bx2 + s * 0.24, y, 4.58), 0.03, 0.075, '#fbf6ec', top=0.034, sides=14, rough=0.2); r.cyl((bx2 + s * 0.24, y + 0.069, 4.58), 0.03, 0.004, '#6b4028', sides=14, rough=0.1)
    r.cyl((bx2, y, 4.55), 0.06, 0.008, '#ffffff', sides=16, rough=0.12); r.ball((bx2, y + 0.015, 4.55), 0.04, '#fffdf6', scale=(1.2, 0.25, 1), detail=2); r.ball((bx2 + 0.005, y + 0.024, 4.55), 0.02, '#ffb52e', scale=(1, 0.6, 1), detail=2, rough=0.25)
r.save('room-hotel')
