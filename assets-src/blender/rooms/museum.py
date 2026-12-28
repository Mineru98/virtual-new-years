"""새해 미술관: 흰 전시실, 빛의 방(서북), 천으로 지은 집(가운데), 둥근 빛의 방(동북), 양 목판 찍기(서), 금관과 드레스(동)"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from roomkit import Room, V, pk
from mathutils import Vector

r = Room('museum', tess=0.52)
BUILT = os.environ.get('BUILT', '/root/work/models/museum/built.json')
WALL, TRIM, OAK, DARK, NIGHT, STONE, TEAL = '#efece5', '#d8d3c9', '#c9a678', '#2b2d33', '#141827', '#a9a6a0', '#24474c'
X, Z, H = 9.0, 6.5, 4.8

# ───────── 껍데기 ─────────
r.floor(-X, X, -0.9, Z, '#cdc6ba', 'concrete', rough=0.32); r.floor(-3, 3, -Z, -0.9, '#cdc6ba', 'concrete', rough=0.32)
r.floor(-X, -3.2, -Z, -1.1, '#10131f', 'none', rough=0.3); r.floor(3.2, X, -Z, -1.1, '#a5a29d', 'concrete', rough=0.5)
r.ceiling(-X, X, -0.9, Z, H, '#f4f1ea'); r.ceiling(-X, -3.2, -Z, -1.1, 4.3, '#0e111c', 'none'); r.ceiling(3.2, X, -Z, -1.1, 4.5, '#8a8885', 'concrete')
r._face((V(-3, H, -Z), Vector((1, 0, 0)), Vector((0, -1, 0))), Vector((0, 0, -1)), '#f4f1ea', dict(layer='plaster', rough=0.9), [(1.1, 3.8, 0.9, 3.6)], (6, Z - 0.9))
for x0, z0, x1, z1 in ((-1.9, -5.6, -1.9, -2.0), (1.9, -2.0, 1.9, -5.6), (-1.9, -2.0, 1.9, -2.0), (1.9, -5.6, -1.9, -5.6)): r.wall(x0, z0, x1, z1, 0.5, '#f7f4ee', y=H)
for i in range(4): r.box((-1.9 + 1.267 * i, H + 0.38, -3.8), (0.05, 0.1, 3.6), '#dcd8cf')
left, right, door, back = (11.2, 5.4, 0.45, 3.5), (1.4, 5.4, 0.45, 3.5), (2 * X - 9.85, 1.7, 0.0, 2.6), (1.0, 4.0, 0.3, 4.0)
r.wall(X, Z, -X, Z, H, WALL, holes=[left, right, door], thick=0.14)
def flat_window(hole, bars, w=0.045):
    """안쪽에서만 보이는 창틀. 카메라가 벽 밖에 있어도 앞을 가리지 않는다."""
    s, W, b, T = hole
    def strip(s0, s1, b0, b1): r._face((V(X - s0, b0, Z + 0.1), Vector((-1, 0, 0)), Vector((0, 0, 1))), Vector((0, 1, 0)), DARK, dict(layer='none', rough=0.4), size=(s1 - s0, b1 - b0))
    for i in range(bars + 1): x = s + W * i / bars; strip(max(s, x - w), min(s + W, x + w), b, b + T)
    strip(s, s + W, b + T - 1.6 * w, b + T); strip(s, s + W, b, b + 1.6 * w)
flat_window(left, 4); flat_window(right, 4); flat_window(door, 2, 0.05)
r.wall(X, -0.9, X, Z, H, WALL); r.wall(-X, Z, -X, -0.9, H, '#eee3d0')
r.wall(-X, -0.9, -3, -0.9, H, WALL); r.wall(3, -0.9, X, -0.9, H, TEAL, layer='fabric')
gate = lambda s: (s, 1.3, 0.0, 2.55)
r.wall(-3, -0.9, -3, -Z, H, WALL, holes=[gate(0.7)], thick=0.1); r.wall(-3, -Z, 3, -Z, H, WALL, holes=[back], thick=0.25); r.wall(3, -Z, 3, -0.9, H, WALL, holes=[gate(3.6)], thick=0.1)
r.window(-3, -Z, 3, -Z, back, color='#e9e5dc', bars=(4, 3), r=0.022, inset=0.14, layer='none', rough=0.5)
r.wall(-X, -Z, -3.2, -Z, 4.3, NIGHT, layer='none'); r.wall(-3.2, -Z, -3.2, -1.1, 4.3, NIGHT, holes=[gate(3.6)], thick=0.1, layer='none'); r.wall(-3.2, -1.1, -X, -1.1, 4.3, NIGHT, layer='none'); r.wall(-X, -1.1, -X, -Z, 4.3, NIGHT, layer='none')
CON = '#b3b0ab'
r.wall(3.2, -Z, X, -Z, 4.5, CON, layer='concrete'); r.wall(X, -Z, X, -1.1, 4.5, CON, layer='concrete'); r.wall(X, -1.1, 3.2, -1.1, 4.5, CON, layer='concrete'); r.wall(3.2, -1.1, 3.2, -Z, 4.5, CON, holes=[gate(0.5)], thick=0.1, layer='concrete')
# 걸레받이와 문틀
for x0, x1, z in ((-9, -3, -0.88), (3, 9, -0.88)): r.box(((x0 + x1) / 2, 0, z), (x1 - x0, 0.08, 0.03), TRIM if x0 < 0 else '#1b363a')
for x, z in ((-8.98, 2.8), (8.98, 2.8)): r.box((x, 0, z), (0.03, 0.08, 7.4), TRIM)
for x in (-3.1, 3.1):
    for z in (-2.9, -1.6): r.box((x, 0, z), (0.24, 2.6, 0.05), DARK, layer='metal', rough=0.4)
    r.box((x, 2.55, -2.25), (0.24, 0.06, 1.35), DARK, layer='metal', rough=0.4)
# 천장의 레일 등
for x0, x1, z in ((-8.3, -3.7, 0.9), (3.7, 8.3, 2.9)):
    r.box(((x0 + x1) / 2, H - 0.12, z), (x1 - x0, 0.05, 0.06), DARK)
for x, z, aim in [(-8.1, 0.9, -1), (-6.7, 0.9, -1), (-5.3, 0.9, -1), (-3.9, 0.9, -1), (5.2, 2.9, -1), (6.3, 2.9, -1), (7.6, 2.9, -1)]:
    r.cyl((x, H - 0.34, z), 0.065, 0.2, DARK, sides=12); r.cyl((x, H - 0.35, z), 0.055, 0.012, '#fff3dc', sides=12, glow=0.6)
r.box((-6.6, H - 0.12, 4.2), (0.06, 0.05, 4.4), DARK)
for z in (2.75, 4.2, 5.65): r.cyl((-6.6, H - 0.34, z), 0.065, 0.2, DARK, sides=12); r.cyl((-6.6, H - 0.35, z), 0.055, 0.012, '#fff3dc', sides=12, glow=0.6)
for x in (-3.2, 3.2): r.box((x, H - 0.05, 3.6), (0.5, 0.06, 4.4), '#fffaf0', glow=0.35)

# ───────── 연인을 그린 그림 넷 (그림은 게임에서 그린다) ─────────
for x, c in ((-8.1, '#b88f55'), (-6.7, '#6b4a33'), (-5.3, '#e8e2d5'), (-3.9, '#b88f55')):
    r.box((x, 1.02, -0.865), (1.13, 1.43, 0.05), c, layer='wood', rough=0.4, bevel=0.015); r.box((x, 1.07, -0.838), (1.03, 1.33, 0.01), '#f6f1e6')
    r.box((x, 0.80, -0.885), (0.3, 0.1, 0.012), '#fbf9f4')
for x in (-8.4, -7.4, -6.4, -5.4, -4.4, -3.5): r.cyl((x, 0, 0.12), 0.02, 0.62, '#3b3d42', metal=0.4, rough=0.4, sides=8); r.cyl((x, 0, 0.12), 0.09, 0.015, '#3b3d42', metal=0.4, sides=14)
r.tube([(-8.4, 0.6, 0.12), (-7.9, 0.56, 0.12), (-7.4, 0.6, 0.12), (-6.9, 0.56, 0.12), (-6.4, 0.6, 0.12), (-5.9, 0.56, 0.12), (-5.4, 0.6, 0.12), (-4.9, 0.56, 0.12), (-4.4, 0.6, 0.12), (-3.95, 0.56, 0.12), (-3.5, 0.6, 0.12)], 0.012, '#7e3b34', sides=6, layer='fabric')
# 앉는 의자 둘
def bench(x, z, w, d, turn=0):
    r.box((x, 0.34, z), (w, 0.08, d), OAK, layer='wood', rough=0.4, bevel=0.015, turn=turn)
    for s in (-1, 1):
        dx, dz = math.cos(turn) * s * (w / 2 - 0.18), -math.sin(turn) * s * (w / 2 - 0.18); r.box((x + dx, 0, z + dz), (0.06, 0.34, d - 0.08), DARK, layer='metal', rough=0.4, turn=turn)
bench(0, 2.6, 1.9, 0.5); bench(3.4, 4.9, 1.7, 0.46, math.pi / 2)

# ───────── 양 그림과 목판 찍기 ─────────
for z in (2.6, 5.8):
    r.box((-8.95, 0.72, z), (0.02, 2.0, 0.98), '#8a4a3c', layer='fabric'); r.box((-8.93, 0.98, z), (0.015, 1.4, 0.8), '#f4e8cf', layer='fabric')
    r.cyl((-8.93, 2.74, z), 0.026, 1.08, '#4b3021', axis='z', sides=10); r.cyl((-8.93, 0.72, z), 0.032, 1.08, '#4b3021', axis='z', sides=10)
r.box((-8.95, 1.18, 4.2), (0.05, 1.12, 1.32), '#6b4a33', layer='wood', rough=0.4, bevel=0.015); r.box((-8.925, 1.24, 4.2), (0.02, 1.0, 1.2), '#f7eeda')
TX, TZ = -7.0, 4.2
r.box((TX, 0.66, TZ), (0.82, 0.06, 2.2), '#8a5c3b', layer='wood', rough=0.35, bevel=0.015); r.box((TX, 0.56, TZ), (0.7, 0.1, 2.06), '#744b30', layer='wood')
for x in (-0.33, 0.33):
    for z in (-1.0, 1.0): r.box((TX + x, 0, TZ + z), (0.07, 0.6, 0.07), '#744b30', layer='wood')
# 찍는 틀: 손님 쪽(+x)으로 기운 받침
r.box((TX - 0.02, 0.72, TZ), (0.56, 0.04, 0.82), '#5a3a27', layer='wood', bevel=0.008)
r.prism((TX - 0.02, 0.76, TZ), [(-0.25, 0), (0.25, 0), (0.25, 0.03), (-0.25, 0.23)], 0.74, '#a87449', layer='wood', rough=0.4)
r.lathe((TX + 0.12, 0.72, TZ - 0.58), [(0, 0), (0.09, 0), (0.1, 0.03), (0.085, 0.03), (0.075, 0.015), (0, 0.015)], '#33302e', sides=18, rough=0.3); r.cyl((TX + 0.12, 0.735, TZ - 0.58), 0.074, 0.006, '#17151a', sides=18, rough=0.1)
for i, c in enumerate(['#b8483a', '#d9a441', '#4f7f8a', '#7d9a5c']): r.lathe((TX + 0.2 - (i % 2) * 0.17, 0.72, TZ - 0.98 + (i // 2) * 0.17), [(0, 0), (0.05, 0), (0.062, 0.035), (0.052, 0.035), (0.045, 0.014), (0, 0.014)], '#f5efe2', sides=14, rough=0.2); r.cyl((TX + 0.2 - (i % 2) * 0.17, 0.738, TZ - 0.98 + (i // 2) * 0.17), 0.046, 0.005, c, sides=14, rough=0.2)
for k in range(3): r.tube([(TX - 0.24, 0.74, TZ - 0.6 + k * 0.05), (TX - 0.02, 0.75, TZ - 0.66 + k * 0.05)], 0.008, '#b98a5c', sides=6, layer='wood')

# ───────── 금관과 왕비의 옷장 ─────────
CX, CZ = 6.35, 2.05
r.box((CX, 0, CZ), (0.66, 0.70, 0.66), '#e9e4da', layer='plaster', bevel=0.01); r.box((CX, 0.70, CZ), (0.7, 0.035, 0.7), '#b88f55', metal=0.6, rough=0.3, bevel=0.006)
r.cushion((CX, 0.735, CZ), (0.46, 0.13, 0.46), '#6e2437')
for s in (-1, 1):
    for t in (-1, 1): r.cyl((CX + s * 0.335, 0.735, CZ + t * 0.335), 0.008, 0.72, '#b88f55', metal=0.7, rough=0.3, sides=6)
for s in (-1, 1): r.box((CX + s * 0.335, 1.45, CZ), (0.018, 0.018, 0.69), '#b88f55', metal=0.7, rough=0.3); r.box((CX, 1.45, CZ + s * 0.335), (0.69, 0.018, 0.018), '#b88f55', metal=0.7, rough=0.3)
DX, DZ = 7.75, 0.45
r.cyl((DX, 0, DZ), 0.72, 0.10, '#e9e4da', sides=40, bevel=0.012); r.cyl((DX, 0.10, DZ), 0.66, 0.02, '#b88f55', sides=40, metal=0.5, rough=0.35)
# 금테 거울, 옷장, 구두와 부채
r.box((4.15, 0, -0.62), (1.25, 2.35, 0.5), '#e6e0d2', layer='wood', rough=0.45, bevel=0.02); r.box((4.15, 2.35, -0.6), (1.37, 0.1, 0.58), '#b88f55', metal=0.5, rough=0.35, bevel=0.02)
for s in (-1, 1):
    r.box((4.15 + s * 0.3, 0.42, -0.365), (0.54, 1.82, 0.02), '#d6e0e0', layer='wood', rough=0.45, bevel=0.01)
    r.tube([(4.15 + s * 0.3 - 0.2, 0.55, -0.352), (4.15 + s * 0.3 + 0.2, 0.55, -0.352), (4.15 + s * 0.3 + 0.2, 1.95, -0.352), (4.15 + s * 0.3, 2.1, -0.352), (4.15 + s * 0.3 - 0.2, 1.95, -0.352)], 0.008, '#b88f55', closed=True, sides=5, metal=0.5, rough=0.35)
    r.ball((4.15 + s * 0.06, 1.25, -0.34), 0.022, '#b88f55', metal=0.7, rough=0.3)
r.box((4.15, 0.08, -0.36), (1.1, 0.28, 0.02), '#d6e0e0', layer='wood', rough=0.45, bevel=0.008)
r.box((8.72, 0, 2.95), (0.45, 0.78, 1.5), '#e9e4da', layer='plaster', bevel=0.01)
for z, c in ((2.55, '#c98a94'), (2.75, '#c98a94')):
    r.prism((8.72, 0.79, z), [(-0.12, 0), (0.1, 0), (0.1, 0.07), (0.03, 0.05), (-0.09, 0.03)], 0.065, c, layer='fabric', bevel=0.008); r.cyl((8.72 + 0.085, 0.78, z), 0.012, 0.05, '#b88f55', sides=8)
for k in range(11):
    a = math.radians(-60 + 12 * k); r.box((8.76, 0.86 + math.cos(a) * 0.15 - 0.10, 3.3 + math.sin(a) * 0.15), (0.008, 0.2, 0.036), '#f4d9c6' if k % 2 else '#eec2a8', tilt=(-a, 0), layer='fabric')

# ───────── 천으로 지은 집 안: 방석과 낮은 마루 (천은 게임에서 그린다) ─────────
r.box((0, 0, -4.1), (3.5, 0.07, 3.1), OAK, layer='wood', rough=0.4, bevel=0.015)
r.box((0, 0.07, -4.0), (2.3, 0.015, 1.9), '#e9dfcf', layer='fabric', rough=0.95, bevel=0.005)
r.cushion((-0.38, 0.08, -4.35), (0.6, 0.13, 0.58), '#d99a8b'); r.cushion((0.38, 0.08, -4.35), (0.6, 0.13, 0.58), '#8fb0b8')

# ───────── 둥근 빛의 방 ─────────
QX, QZ = 6.1, -3.7
r.lathe((QX, 0, QZ), [(1.5, 0.0), (1.5, 0.09), (1.36, 0.09), (1.36, 0.02)], '#7d7b78', sides=48, layer='concrete', rough=0.5); r.cyl((QX, 0.0, QZ), 1.37, 0.022, '#22262b', sides=40, rough=0.2)
r.lathe((QX, 4.32, QZ), [(0.98, 0.17), (0.9, 0.02), (0.86, 0.0), (0.86, 0.17)], '#b9b6b1', sides=40, layer='concrete'); r.cyl((QX, 4.44, QZ), 0.87, 0.02, '#fff8ea', sides=40, glow=0.85)
r.box((QX, 0.32, -5.85), (2.3, 0.1, 0.52), OAK, layer='wood', rough=0.4, bevel=0.02); r.box((QX, 0, -5.88), (1.9, 0.32, 0.4), '#6f6d6a', layer='concrete')
for x, z, s in ((8.3, -5.8, 1.0), (8.0, -5.45, 0.6), (4.1, -5.9, 0.8)): r.ball((x, 0.14 * s, z), 0.3 * s, '#6f6e6c', scale=(1.2, 0.62, 1), detail=2, layer='rock')

# 안내대와 화분
r.box((-3.2, 0, 5.75), (1.3, 0.9, 0.42), OAK, layer='wood', rough=0.4, bevel=0.015); r.box((-3.2, 0.9, 5.75), (1.38, 0.04, 0.5), '#f4f1ea', rough=0.3, bevel=0.01)
for i, c in enumerate(['#c8574a', '#4f7f8a', '#e0a458', '#7d9a5c']): r.box((-3.62 + i * 0.26, 0.94, 5.75), (0.15, 0.03 + 0.012 * i, 0.21), c, turn=0.1 * (i - 1.5))
r.lathe((2.1, 0, 5.8), [(0, 0), (0.2, 0), (0.25, 0.42), (0.21, 0.42), (0, 0.38)], '#d8d3c9', rough=0.6)
for k in range(12):
    a = k * 2.4; h = 0.85 + (k % 4) * 0.24
    r.tube([(2.1, 0.38, 5.8), (2.1 + math.cos(a) * 0.1, h, 5.8 + math.sin(a) * 0.1), (2.1 + math.cos(a) * 0.32, h + 0.2, 5.8 + math.sin(a) * 0.26)], 0.011, '#5b7a52', sides=5)
    r.ball((2.1 + math.cos(a) * 0.36, h + 0.2, 5.8 + math.sin(a) * 0.3), 0.13, ['#6b8f62', '#587d52'][k % 2], scale=(1, 0.16, 0.7), detail=1)

# ───────── 빛 ─────────
SOFT = '#fff1de'
for x in (-6.2, 0, 6.2): r.panel((x, H - 0.2, 3.4), (3.4, 2.2), SOFT, 100)
r.panel((0, H - 0.2, -3.8), (2.6, 2.6), SOFT, 45)
for x in (-8.1, -6.7, -5.3, -3.9): r.spot((x, H - 0.4, 0.9), (x, 1.5, -0.9), '#fff0d8', 55, 42)
for z in (2.6, 4.2, 5.8): r.spot((-6.6, H - 0.4, z), (-9, 1.6, z), '#ffe9c6', 45, 42)
r.spot((CX, H - 0.4, 2.9), (CX, 0.8, CZ), '#fff0d0', 60, 26); r.spot((7.3, H - 0.4, 2.9), (DX, 0.8, DZ), '#fff0dc', 90, 40); r.spot((5.2, H - 0.4, 2.9), (4.2, 1.2, -0.6), '#fff0dc', 50, 44)
r.spot((QX, 4.2, QZ), (QX, 0, QZ), '#fff6e6', 620, 44); r.lamp((QX, 2.9, QZ), '#fff0dc', 95, 0.6)
r.lamp((-6.1, 2.6, -3.8), '#4a5cc0', 22, 0.4)

# ───────── 움직이는 것 ─────────
names = [b['id'].split('#')[-1] for b in json.load(open(BUILT))['bodies']]
def budget(**limits): return {n: v for n in names for k, v in limits.items() if n.startswith(k)}
GOLD = dict(color='#e3ab43', metal=0.85, rough=0.24)
with r.part('crown', (CX, 0.87, CZ)):
    r.built(BUILT, {'crown__band': GOLD, 'crown__sprout': dict(color='#efbd55', metal=0.85, rough=0.22), 'crown__pendant': dict(color='#e9b550', metal=0.85, rough=0.25), 'crown__jade': dict(color='#3f9a72', rough=0.15)}, at=(CX, 0.965, CZ), scale=1.45,
            tris=budget(crown__band=900, crown__sprout=230, crown__jade=60, crown__pendant=190))
silk = budget(dress__skirt=1500, dress__bodice=620, dress__sleeve=240, dress__overskirt=1700, dress__hem=900, dress__cuff=200, dress__collar=380, dress__bow=130, dress__bust=260, dress__stand=200, dress__knob=80)
AT = (DX - 0.9, 0.12, DZ)
with r.part('silk', (DX, 0.12, DZ)): r.built(BUILT, {k: dict(color='#f4f4f4', rough=0.42, layer='fabric') for k in ('dress__skirt', 'dress__bodice', 'dress__sleeve')}, at=AT, tris=silk)
with r.part('over', (DX, 0.12, DZ)): r.built(BUILT, {k: dict(color='#f4f4f4', rough=0.38, layer='fabric') for k in ('dress__overskirt', 'dress__bow')}, at=AT, tris=silk)
with r.part('lace', (DX, 0.12, DZ)): r.built(BUILT, {**{k: dict(color='#fbf3e4', rough=0.9, layer='fabric') for k in ('dress__hem', 'dress__cuff', 'dress__collar')}, 'dress__bust': dict(color='#e2d1b6', rough=0.95, layer='fabric'), 'dress__stand': dict(color='#6b4a33', layer='wood'), 'dress__knob': dict(color='#6b4a33', layer='wood')}, at=AT, tris=silk)
# 목판: 납작하게 놓인 모양으로 만든다. 게임에서 들어 올려 기운 종이 위에 덮는다
with r.part('press', (TX, 0.74, TZ + 0.72)):
    r.box((TX, 0.722, TZ + 0.72), (0.52, 0.045, 0.62), '#9a6a43', layer='wood', rough=0.4, bevel=0.01); r.box((TX, 0.766, TZ + 0.72), (0.1, 0.055, 0.3), '#6b4a33', layer='wood', bevel=0.014)
    r.box((TX, 0.717, TZ + 0.72), (0.5, 0.008, 0.6), '#2c2624')
# 천의 집에 고르는 살림 셋
FZ = -3.3
with r.part('table', (0, 0.08, FZ)):
    r.cyl((0, 0.30, FZ), 0.42, 0.035, '#e8c9a8', sides=30, layer='wood', bevel=0.01); r.cyl((0, 0.08, FZ), 0.06, 0.22, '#d9b48e', sides=12, layer='wood'); r.cyl((0, 0.08, FZ), 0.22, 0.02, '#d9b48e', sides=20, layer='wood')
    for s in (-1, 1): r.lathe((s * 0.2, 0.335, FZ), [(0, 0), (0.035, 0), (0.045, 0.06), (0.038, 0.06), (0, 0.045)], ['#e59a8c', '#8fb0b8'][s > 0], sides=14, rough=0.3)
    r.lathe((0, 0.335, FZ - 0.06), [(0, 0), (0.05, 0), (0.075, 0.05), (0.04, 0.1), (0, 0.1)], '#f7efe0', sides=14, rough=0.3)
with r.part('piano', (0, 0.08, FZ)):
    r.box((0, 0.08, FZ - 0.05), (0.92, 0.36, 0.24), '#f0ddd0', layer='wood', rough=0.3, bevel=0.015); r.box((0, 0.27, FZ + 0.0), (0.92, 0.045, 0.42), '#e6cdbb', layer='wood', rough=0.3, bevel=0.01)
    r.box((0, 0.315, FZ - 0.115), (0.84, 0.012, 0.13), '#fffdf6', rough=0.2)
    for k in range(13):
        if k % 7 not in (2, 6): r.box((-0.36 + k * 0.06, 0.327, FZ - 0.135), (0.026, 0.012, 0.08), '#2a2c33')
with r.part('books', (0, 0.08, FZ)):
    for k, (c, w) in enumerate([('#b6483c', 0.4), ('#e6d3a8', 0.36), ('#4c6a80', 0.38), ('#6d8557', 0.32)]): r.box((-0.2, 0.08 + k * 0.05, FZ), (w, 0.046, 0.27), c, layer='fabric', turn=0.12 * (k - 1.5), bevel=0.005)
    r.lathe((0.28, 0.08, FZ), [(0, 0), (0.1, 0), (0.1, 0.02), (0.018, 0.035), (0.018, 0.26), (0, 0.26)], '#b88f55', sides=16, metal=0.5, rough=0.35); r.lathe((0.28, 0.27, FZ), [(0.16, 0), (0.08, 0.15), (0, 0.15)], '#fdf0d2', sides=20, glow=0.35, layer='fabric')
    r.cushion((-0.2, 0.28, FZ), (0.3, 0.09, 0.2), '#e9e2d2')
r.save('room-museum')
