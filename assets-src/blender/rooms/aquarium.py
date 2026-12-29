"""달빛 수족관: 큰 수조와 유리 터널, 한복 바다사자의 물가 무대, 펭귄 우리, 해파리 기둥, 불가사리 물가
동물은 3D Builds로 만들었다(assets-src/3d-builds/aquarium). 유리, 물, 물결 빛은 게임 코드에서 얹는다."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from roomkit import Room, V
import propkit as pk
import numpy as np

BUILT = os.environ.get('AQUARIUM', '/root/work/models2/aquarium')
r = Room('aquarium', tess=0.8)
rng = random.Random(27)
X, Z, H = 8.0, 6.0, 4.6
NAVY, DEEP, STEEL, TEAL, SAND = '#2a4568', '#1b2f4c', '#25364a', '#3f8fa6', '#d9c79a'
TX, TR, TY, FRONT, SILL = -3.0, 1.4, 0.95, -0.9, 0.45     # 터널 가운데, 반지름, 둥근 부분이 시작하는 높이, 수조 앞면, 모래 높이

def paint(o, fn):
    """면마다 자리와 방향을 보고 색을 정한다. fn(x, y, z, nx, ny, nz) → 색 또는 None (게임 좌표)"""
    me = o.data; rgb = me.attributes['rgb'].data
    for f in me.polygons:
        c, n = f.center, f.normal; hex_ = fn(c.x, c.z, -c.y, n.x, n.z, -n.y)
        if hex_: rgb[f.index].vector = tuple(pk.srgb(hex_))

def built(name, looks, paints=None, at=(0, 0, 0), tris=None, **k):
    bag = r.static if r.now is None else r.parts[r.now]['objects']; before = len(bag)
    r.built(f'{BUILT}/{name}.json', looks, at=at, tris=tris, **k)
    for o in bag[before:]:
        for key, fn in (paints or {}).items():
            if o.name.startswith(key): paint(o, fn)

# ───────── 껍데기 ─────────
r.floor(-X, 1.5, FRONT, Z, '#3d5878', 'concrete', rough=0.22); r.floor(1.5, X, -2.4, Z, '#3d5878', 'concrete', rough=0.22)
r.floor(TX - TR, TX + TR, -Z, FRONT, '#324c6c', 'concrete', rough=0.2)
r.ceiling(-X, X, FRONT, Z, H, '#16263f'); r.ceiling(1.5, X, -Z, FRONT, H, '#16263f')
r.wall(X, Z, -X, Z, H, NAVY, holes=[(X - 2.3, 1.3, 0.0, 2.25)], reveal='#9fc4d8')
r.wall(-X, Z, -X, FRONT, H, '#6fa3c8'); r.wall(X, -Z, X, Z, H, NAVY); r.wall(1.5, -Z, X, -Z, H, '#24405f')
r.wall(1.6, FRONT + 0.2, 1.6, -Z, H, '#24405f')                       # 무대 쪽에서 본 칸막이
# 수조 속 벽: 게임에서 물빛 그림을 덮는다. 두 사람을 비추는 둘레 빛에도 쓰인다.
r.wall(-X, -Z, 1.4, -Z, H, '#2c86c8', glow=0.22, layer='none'); r.wall(-X, FRONT, -X, -Z, H, '#2c86c8', glow=0.16, layer='none'); r.wall(1.4, -Z, 1.4, FRONT, H, '#2c86c8', glow=0.16, layer='none')
r.ceiling(-X, 1.4, -Z, FRONT, H, '#a8e6ff', layer='none', glow=0.35)
# 문
r.box((1.65, 0, Z + 0.14), (1.3, 2.25, 0.05), '#cfe6ee', rough=0.2, glow=0.08)
for x in (1.02, 1.65, 2.28): r.box((x, 0, Z + 0.08), (0.05, 2.25, 0.06), STEEL, metal=0.6, rough=0.35)
for y in (0.02, 1.0, 2.2): r.box((1.65, y, Z + 0.08), (1.3, 0.05, 0.06), STEEL, metal=0.6, rough=0.35)
# 벽 아래의 물결 띠와 발밑 등
def wave(x0, z0, x1, z1, inward, y=0.75):
    n = int(math.hypot(x1 - x0, z1 - z0) / 0.5)
    for layer, (c, up, out) in enumerate((('#2f6f94', 0.0, 0.02), ('#4f9fb8', -0.24, 0.035))):
        pts = [(x0 + (x1 - x0) * k / n + inward[0] * out, y + up + 0.07 * math.sin(k * 0.95 + layer * 1.7), z0 + (z1 - z0) * k / n + inward[1] * out) for k in range(n + 1)]
        r.tube(pts, 0.022, c, sides=4)
wave(0.8, Z, -4.4, Z, (0, -1)); wave(X, 6.0, X, 0.4, (-1, 0)); wave(7.9, Z, 2.6, Z, (0, -1))
# 별빛 천장
for k in range(90):
    x, z = rng.uniform(-7.6, 7.6), rng.uniform(-0.6, 5.7)
    r.cyl((x, H - 0.012, z), 0.012 + 0.014 * rng.random(), 0.01, ['#fff3cf', '#d6ecff', '#ffe0f0'][k % 3], sides=5, glow=1.0)

# ───────── 큰 수조 ─────────
def tube_arc(z, rad, thick, color, **look):
    pts = [(TX - rad, 0.4, z), (TX - rad, TY, z)] + [(TX - rad * math.cos(a), TY + rad * math.sin(a), z) for a in np.linspace(0, math.pi, 15)[1:-1]] + [(TX + rad, TY, z), (TX + rad, 0.4, z)]
    r.tube(pts, thick, color, sides=6, **look)
for x0, x1 in ((-X, TX - TR), (TX + TR, 1.4)):                         # 모래 바닥과 앞턱
    r.floor(x0, x1, -Z, FRONT, SAND, 'sand', y=SILL - 0.03, rough=0.95)
    r.box(((x0 + x1) / 2, 0, FRONT + 0.02), (x1 - x0, SILL + 0.06, 0.34), STEEL, rough=0.4, bevel=0.02); r.box(((x0 + x1) / 2, SILL + 0.06, FRONT + 0.05), (x1 - x0, 0.05, 0.42), '#c9d8df', rough=0.25, bevel=0.012)
    r.box(((x0 + x1) / 2, 0.09, FRONT + 0.2), (x1 - x0, 0.03, 0.02), '#8fe4ff', glow=0.9)
for s in (-1, 1):
    r.box((TX + s * (TR + 0.03), 0, (-Z + FRONT) / 2), (0.14, SILL, -FRONT + Z - 0.0 - 1.8 if False else 5.1), STEEL, rough=0.4)
    r.box((TX + s * (TR - 0.05), 0.05, (-Z + FRONT) / 2), (0.03, 0.035, 5.0), '#8fe4ff', glow=1.0)
r.box((-3.3, 3.95, FRONT), (9.4, 0.65, 0.34), STEEL, rough=0.4, bevel=0.02)
r.box((-3.3, 3.93, FRONT + 0.18), (9.4, 0.03, 0.02), '#8fe4ff', glow=0.7)
for x in (-7.9, TX - TR - 0.42, TX + TR + 0.42, 1.42): r.box((x, 0.4, FRONT), (0.2, 3.6, 0.3), STEEL, rough=0.4, bevel=0.02)
# 터널 입구의 둥근 틀
arc = [(TX - TR, 0.0), (TX - TR, TY)] + [(TX - TR * math.cos(a), TY + TR * math.sin(a)) for a in np.linspace(0, math.pi, 17)[1:-1]] + [(TX + TR, TY), (TX + TR, 0.0)]
out = [(TX - TR - 0.32, 0.0), (TX - TR - 0.32, TY)] + [(TX - (TR + 0.32) * math.cos(a), TY + (TR + 0.32) * math.sin(a)) for a in np.linspace(0, math.pi, 17)[1:-1]] + [(TX + TR + 0.32, TY), (TX + TR + 0.32, 0.0)]
for k in range(len(arc) - 1): r.prism((0, 0, FRONT + 0.03), [arc[k], arc[k + 1], out[k + 1], out[k]], 0.44, '#d8e6ec', rough=0.35, layer='plaster')
r.tube([(x, y, FRONT + 0.26) for x, y in [(TX + (x - TX) * 1.11, TY + (y - TY) * 1.11 if y > TY else y) for x, y in arc]], 0.022, '#9beaff', sides=5, glow=1.0)
for z in (-2.2, -3.5, -4.8): tube_arc(z, TR + 0.02, 0.045, '#3b5268', metal=0.5, rough=0.35)

def rock(x, y, z, s, color='#6f7f8e', flat=0.7):
    o = r.ball((x, y, z), s, color, scale=(1, flat, 0.9), detail=2, layer='rock', rough=0.95); k = rng.random() * 9
    for v in o.data.vertices:
        d = 1 + 0.16 * math.sin(v.co.x * 5.1 / s * 0.35 + k) * math.cos(v.co.y * 4.3 / s * 0.35 + k * 2) + 0.1 * math.sin(v.co.z * 9 + k)
        c = V(x, y, z); v.co = c + (v.co - c) * d
def branch(x, y, z, size, color, seed):
    g = random.Random(seed)
    def grow(p, d, length, rad, deep):
        q = [p[i] + d[i] * length for i in range(3)]; r.tube([p, q], rad, color, sides=5, glow=0.05, rough=0.8)
        if deep == 0: r.ball(q, rad * 1.15, '#fff0dc', detail=1, glow=0.1); return
        for _ in range(2 + (deep > 1)):
            e = [d[0] + g.uniform(-0.75, 0.75), d[1] + g.uniform(-0.05, 0.45), d[2] + g.uniform(-0.6, 0.6)]; n = math.sqrt(sum(v * v for v in e))
            grow(q, [v / n for v in e], length * g.uniform(0.62, 0.85), rad * 0.74, deep - 1)
    grow([x, y - 0.05, z], [0, 1, 0], size * 0.42, size * 0.055, 2)
def sponge(x, y, z, color, n=5):
    for k in range(n):
        a = k * 2.4; h = 0.28 + 0.1 * ((k * 3) % 4); q = 0.05 + 0.03 * k
        r.lathe((x + math.cos(a) * q, y - 0.04, z + math.sin(a) * q), [(0.04, 0), (0.055, h * 0.6), (0.07, h), (0.045, h), (0.03, h * 0.7), (0, h * 0.7)], color, sides=8, glow=0.05, rough=0.85)
def table(x, y, z, s, color):
    r.lathe((x, y - 0.05, z), [(s * 0.16, 0), (s * 0.1, s * 0.35), (s * 0.62, s * 0.55), (s * 0.7, s * 0.6), (s * 0.55, s * 0.64), (0, s * 0.6)], color, sides=13, glow=0.05, rough=0.85)
S0 = SILL
for x, z, s in [(-7.4, -5.2, 0.9), (-6.6, -5.5, 0.6), (-7.5, -3.6, 0.55), (-5.4, -5.3, 0.62), (-7.3, -1.7, 0.5), (0.9, -5.4, 0.95), (0.0, -5.6, 0.6), (-0.9, -5.3, 0.5), (1.05, -3.6, 0.5), (0.6, -1.7, 0.42), (-5.3, -1.6, 0.38)]: rock(x, S0 + s * 0.2, z, s, ['#6f8092', '#80879a', '#5d7288'][int(s * 10) % 3])
for i, (x, z, s, c) in enumerate([(-6.0, -4.2, 0.95, '#ff8f9f'), (-5.1, -3.4, 0.7, '#ffa560'), (-7.0, -2.6, 0.9, '#c792e8'), (-5.4, -2.1, 0.55, '#ffd06a'), (-0.6, -4.5, 0.95, '#ffa560'), (0.4, -4.3, 0.75, '#ff8f9f'), (-1.0, -2.1, 0.7, '#c792e8'), (0.9, -2.5, 0.8, '#ff9bb8'), (-6.5, -1.6, 0.6, '#ff8f9f')]): branch(x, S0, z, s, c, i + 3)
for x, z, c in [(-6.7, -3.4, '#ffcf62'), (-4.9, -4.6, '#b57ee0'), (0.2, -3.3, '#ffcf62'), (-0.3, -1.6, '#7fd8c8'), (-7.4, -4.4, '#7fd8c8')]: sponge(x, S0, z, c)
for x, z, s, c in [(-5.9, -5.0, 0.75, '#6fc0b4'), (-6.0, -2.9, 0.6, '#e88fb0'), (0.7, -4.9, 0.8, '#8fb4ea'), (-0.2, -2.6, 0.55, '#6fc0b4')]: table(x, S0 + 0.05, z, s, c)
for x, z, s, c in [(-5.0, -5.4, 0.26, '#e6b0d0'), (-6.9, -1.4, 0.2, '#f0b48a'), (-1.2, -3.4, 0.25, '#e6b0d0'), (1.0, -1.4, 0.2, '#9fd6b4'), (-5.1, -1.3, 0.18, '#9fd6b4')]: r.ball((x, S0 + s * 0.35, z), s, c, scale=(1, 0.75, 1), detail=2, layer='bark', rough=0.9, glow=0.04)

# ───────── 바다사자 무대 ─────────
PX0, PX1, SZ, PZ = 1.6, X, -4.55, -2.4
r.box(((PX0 + PX1) / 2, 0, (-Z + SZ) / 2), (PX1 - PX0, 0.55, SZ + Z), '#b8a68a', layer='rock', rough=0.9, bevel=0.05)
for k in range(13): rock(PX0 + 0.25 + k * 0.51, 0.3 + 0.08 * math.sin(k * 2.2), SZ + 0.02 + 0.06 * math.cos(k * 1.7), 0.33, ['#a8977d', '#b8a68a', '#978a78'][k % 3], 0.75)
r.floor(PX0, PX1, SZ - 0.2, PZ, '#4fb6cf', 'none', y=-0.35, glow=0.12); r.wall(PX1, SZ - 0.2, PX1, PZ, 0.36, '#4fb6cf', y=-0.35, layer='none', glow=0.08); r.wall(PX1, PZ, PX0, PZ, 0.40, '#4fb6cf', y=-0.35, layer='none', glow=0.08); r.wall(PX0, PZ, PX0, SZ - 0.2, 0.36, '#4fb6cf', y=-0.35, layer='none', glow=0.08)
r.box(((PX0 + PX1) / 2, 0, PZ + 0.1), (PX1 - PX0, 0.36, 0.22), '#3f7f99', layer='concrete', rough=0.4); r.box(((PX0 + PX1) / 2, 0.36, PZ + 0.08), (PX1 - PX0, 0.06, 0.34), '#e9eef0', rough=0.25, bevel=0.015)
for k in range(21): r.box((PX0 + 0.16 + k * 0.31, 0.12, PZ + 0.215), (0.2, 0.12, 0.012), ['#8fd0dd', '#f4e6c2', '#5fa9c4'][k % 3], bevel=0.004)
# 병풍 같은 배경: 해가 뜨는 바다
r.box((4.8, 0.55, -5.86), (5.2, 2.5, 0.1), '#7a2f33', layer='wood', bevel=0.02)
for i in range(6):
    x = 2.6 + i * 0.88; r.box((x, 0.68, -5.79), (0.82, 2.24, 0.05), ['#f7d9b8', '#f9e2c6'][i % 2], layer='fabric', rough=0.95)
r.cyl((4.8, 2.0, -5.755), 0.52, 0.03, '#e8573a', axis='z', sides=34, glow=0.12)
for j, (c, y, a) in enumerate((('#7fb6c4', 1.42, 0.10), ('#4c8fa9', 1.18, 0.09), ('#2f6f94', 0.94, 0.08))):
    for i in range(6):
        x0 = 2.19 + i * 0.88; top = [(x0 + 0.82 * k / 6, y + a * math.sin((x0 + 0.82 * k / 6) * 5.2 + j * 1.9)) for k in range(7)]
        for k in range(6): r.prism((0, 0, -5.752 + j * 0.006), [(top[k][0], 0.68), (top[k + 1][0], 0.68), top[k + 1], top[k]], 0.012, c)
for x, y in ((3.0, 2.45), (6.4, 2.55), (6.0, 2.2)): 
    for dx, s in ((-0.16, 0.12), (0, 0.17), (0.17, 0.11)): r.ball((x + dx, y, -5.755), s, '#fdf3e4', scale=(1.2, 0.62, 0.12), detail=2)
# 청사초롱
for x in (2.35, 7.3):
    r.tube([(x, H, -4.9), (x, 3.2, -4.9)], 0.008, '#3a2a22', sides=4); r.cyl((x, 3.14, -4.9), 0.16, 0.05, '#5a3a28', sides=10); r.cyl((x, 2.9, -4.9), 0.17, 0.24, '#e2513f', top=0.15, sides=10, glow=0.55, layer='fabric'); r.cyl((x, 2.68, -4.9), 0.15, 0.22, '#3f6fb4', top=0.17, sides=10, glow=0.55, layer='fabric'); r.cyl((x, 2.63, -4.9), 0.14, 0.05, '#5a3a28', sides=10)
# 객석: 물가의 둥근 나무 의자 두 줄
for z, x0, x1 in ((-1.2, 4.03, 5.57), (-0.05, 3.1, 6.5)):
    r.box(((x0 + x1) / 2, 0.36, z), (x1 - x0, 0.07, 0.44), '#c79a68', layer='wood', rough=0.4, bevel=0.02)
    for x in np.linspace(x0 + 0.25, x1 - 0.25, 2 if x1 - x0 < 2 else 4): r.box((x, 0, z), (0.14, 0.36, 0.34), '#33485e', rough=0.4, bevel=0.01)
r.cushion((4.45, 0.42, -1.2), (0.48, 0.08, 0.42), '#d86a5a'); r.cushion((5.15, 0.42, -1.2), (0.48, 0.08, 0.42), '#4f86a8')

# ───────── 펭귄 우리 ─────────
ICE, ICE2, SNOWY = '#cfe8f4', '#b4d8ec', '#f1f8fc'
r.box((-6.95, 0, 3.25), (2.1, 0.5, 5.5), ICE2, layer='snow', rough=0.5, bevel=0.06)
r.floor(-5.95, -4.75, 0.5, Z, '#4fb6d8', 'none', y=0.03, glow=0.12)
for x, y, z, w, h, d, t in [(-7.6, 0.4, 0.95, 0.9, 1.5, 0.9, 0.2), (-7.65, 0.4, 5.3, 0.9, 1.9, 1.3, -0.15), (-7.7, 0.4, 4.1, 0.7, 1.0, 1.0, 0.1), (-7.75, 0.4, 2.6, 0.6, 0.8, 1.7, 0.05), (-6.95, 0.4, 5.55, 0.8, 1.0, 0.8, 0.3), (-7.0, 0.4, 0.8, 0.7, 0.55, 0.6, -0.3)]:
    r.box((x, y, z), (w, h, d), ICE, layer='snow', rough=0.35, bevel=0.09, turn=t); r.box((x, y + h - 0.02, z), (w * 0.86, 0.07, d * 0.86), SNOWY, layer='snow', bevel=0.03, turn=t)
for k in range(9): r.box((-5.95 + 0.05 * math.sin(k * 2), 0.0, 0.75 + k * 0.62), (0.24, 0.42 + 0.06 * (k % 3), 0.6), ICE, layer='snow', rough=0.4, bevel=0.05, turn=0.12 * math.sin(k * 1.9))
r.box((-4.72, 0, 3.25), (0.16, 0.42, 5.5), '#dfeaf0', rough=0.35, bevel=0.015); r.box((-4.72, 0.42, 3.25), (0.22, 0.04, 5.5), '#c9a878', layer='wood', rough=0.4, bevel=0.01)
r.box((-6.35, 0, 0.42), (3.3, 1.05, 0.16), '#dfeaf0', rough=0.35, bevel=0.02); r.box((-6.35, 1.05, 0.42), (3.3, 0.04, 0.24), '#c9a878', layer='wood', bevel=0.01)
r.cyl((-4.72, 0.4, 0.42), 0.05, 0.75, STEEL, sides=10, metal=0.5)
for i, (z0, w, h, c) in enumerate([(1.7, 2.2, 1.3, '#8fb8d2'), (4.3, 2.6, 1.7, '#7fa9c6'), (3.0, 1.9, 0.9, '#a7cade')]):   # 벽에 그린 설산
    r.prism((-X + 0.02 + i * 0.012, 1.55, z0), [(-w / 2, 0), (w / 2, 0), (0.1, h)], 0.02, c, plane='zy'); r.prism((-X + 0.03 + i * 0.012, 1.55, z0), [(-w * 0.17 + 0.07, h * 0.64), (0.02, h * 0.56), (w * 0.17 + 0.07, h * 0.64), (0.1, h)], 0.02, '#f4fafd', plane='zy')
r.box((-6.4, 2.2, Z - 0.03), (1.5, 0.62, 0.05), '#c9a878', layer='wood', bevel=0.015)

# ───────── 해파리 방 ─────────
JELLY = [(4.35, 5.25, 2.9), (5.75, 5.35, 3.4), (7.1, 4.95, 3.1), (7.3, 3.45, 3.4), (7.1, 1.95, 2.9)]
r.box((5.95, 0.0, 3.8), (4.0, 0.012, 4.2), '#22334f', rough=0.28)
for x, z, h in JELLY:
    r.cyl((x, 0, z), 0.62, 0.3, STEEL, sides=26, rough=0.35, bevel=0.03); r.cyl((x, 0.3, z), 0.57, 0.05, '#cfe8ff', sides=26, glow=0.8); r.cyl((x, h, z), 0.6, 0.24, STEEL, sides=26, rough=0.35, bevel=0.03); r.cyl((x, h - 0.03, z), 0.55, 0.03, '#cfe8ff', sides=26, glow=0.6)
    r.cyl((x, h + 0.24, z), 0.13, H - h - 0.24, STEEL, sides=10)

# ───────── 불가사리 물가 ─────────
BX, BZ, BW, BD, BH = -0.45, 2.15, 1.55, 0.72, 0.62                    # 가운데, 반너비, 반깊이, 테두리 높이
def oval(a, grow=0.0): return (BX + (BW + grow) * math.cos(a), BZ + (BD + grow) * math.sin(a))
N = 30
for k in range(N):
    a, b = 2 * math.pi * k / N, 2 * math.pi * (k + 1) / N
    A, B, C2, D2 = oval(a), oval(b), oval(b, 0.2), oval(a, 0.2)
    r.prism((0, 0, 0), [A, B, C2, D2], BH, ['#9a8b78', '#a89a85', '#8c8273'][k % 3], plane='xz', layer='rock', rough=0.9, bevel=0.02)
r.floor(BX - BW, BX + BW, BZ - BD, BZ + BD, '#e6d6ac', 'sand', y=0.36, rough=0.95)
for x, z, s, c in [(-1.5, 2.0, 0.17, '#7f8896'), (-1.25, 2.42, 0.13, '#8f867a'), (0.62, 2.45, 0.16, '#7f8896'), (0.75, 1.95, 0.12, '#8f867a'), (-0.45, 2.62, 0.13, '#8b93a0')]: rock(x, 0.4, z, s, c)
branch(-1.35, 0.38, 2.18, 0.34, '#ff9bab', 41); branch(0.5, 0.38, 2.2, 0.3, '#ffb469', 42)
for x, z in ((-0.95, 1.78), (0.35, 1.72)):                             # 성게
    r.ball((x, 0.42, z), 0.05, '#4a3560', detail=1)
    for k in range(26):
        u = 1 - 2 * (k + 0.5) / 26; t = k * 2.4; q = math.sqrt(1 - u * u); d = (q * math.cos(t), abs(u), q * math.sin(t)); r.tube([(x + d[0] * 0.04, 0.42 + d[1] * 0.04, z + d[2] * 0.04), (x + d[0] * 0.1, 0.42 + d[1] * 0.1, z + d[2] * 0.1)], 0.005, '#6b4c8c', sides=3)
r.cyl((-2.6, 0, 2.5), 0.03, 0.95, STEEL, sides=8, metal=0.5); r.box((-2.6, 0.93, 2.5), (0.42, 0.03, 0.3), '#e9eef0', bevel=0.008, tilt=(0.5, 0)); 

# ───────── 달 의자와 기념품 선반 ─────────
MX, MZ = -2.75, 4.95
moon = [(math.cos(a) * 1.05, math.sin(a) * 1.05) for a in np.linspace(math.radians(-160), math.radians(62), 25)]
cut_ = [(-0.28 + math.cos(a) * 0.86, 0.30 + math.sin(a) * 0.86) for a in np.linspace(math.radians(-172), math.radians(50), 25)]
for k in range(24): r.prism((MX, 1.08, MZ), [moon[k], moon[k + 1], cut_[k + 1], cut_[k]], 0.42 if k < 16 else 0.3, '#ffe7ae', glow=0.34, layer='plaster', rough=0.8)
r.box((MX - 0.1, 0.3, MZ), (1.5, 0.12, 0.46), '#d8b37c', layer='wood', rough=0.4, bevel=0.02); r.cushion((MX - 0.45, 0.42, MZ), (0.52, 0.09, 0.44), '#8fb0d8'); r.cushion((MX + 0.25, 0.42, MZ), (0.52, 0.09, 0.44), '#f0b9a8')
r.box((MX - 0.05, 0, MZ), (1.1, 0.31, 0.36), '#3a4f6c', bevel=0.02)
r.box((-0.55, 0, 5.72), (2.3, 0.86, 0.46), '#d8b489', layer='wood', bevel=0.02); r.wall(0.6, 5.94, -1.7, 5.94, 1.15, '#3b5d80', y=0.86, layer='wood')
for j in range(2): r.box((-0.55, 1.15 + j * 0.45, 5.72), (2.3, 0.04, 0.34), '#d8b489', layer='wood')
def plush(x, y, z, s, c, belly='#fff4e4'):
    r.ball((x, y + s * 0.85, z), s, c, scale=(1, 0.88, 0.95), detail=2, layer='fabric', rough=0.95); r.ball((x, y + s * 0.62, z - s * 0.32), s * 0.75, belly, scale=(0.95, 0.75, 0.9), detail=2, layer='fabric', rough=0.95)
    for q in (-1, 1): r.ball((x + q * s * 0.36, y + s * 1.05, z - s * 0.84), s * 0.11, '#1d1a1c', detail=1); r.ball((x + q * s * 1.0, y + s * 0.55, z - s * 0.2), s * 0.32, c, scale=(1, 0.5, 0.7), detail=1, layer='fabric')
for k in range(5): plush(-1.42 + k * 0.44, 0.9, 5.68, 0.14, ['#6f9fc8', '#f0a48c', '#8c8fd0', '#f2c868', '#7fc4b4'][k])
for k in range(7): plush(-1.5 + k * 0.32, 1.19, 5.72, 0.095, ['#f2c868', '#7fc4b4', '#f3b6c4', '#6f9fc8', '#f0a48c', '#b59fdc', '#8fb8d2'][k])
for k in range(7): plush(-1.5 + k * 0.32, 1.64, 5.72, 0.09, ['#6f9fc8', '#f3b6c4', '#f2c868', '#8c8fd0', '#7fc4b4', '#f0a48c', '#6f9fc8'][k])
for x, z in ((2.62, 5.6), (-4.2, 0.35)):                                # 화분 대신 산호 모양 등
    pass

# ───────── 빛 ─────────
for x, z in ((-6.2, -3.4), (-3.0, -3.4), (-0.2, -3.4)): r.panel((x, 4.45, z), (2.6, 4.0), '#9fdcff', 150)
r.panel((-3.0, 2.2, -5.7), (8.5, 2.8), '#4aa8f0', 60, aim=(0, 0, 1))
r.spot((-0.45, 4.3, 3.2), (-0.45, 0.4, 2.0), '#ffe6c0', 150, 60); r.spot((-0.6, 4.3, 4.4), (-0.6, 0.9, 5.7), '#ffe0b4', 90, 70)
r.spot((3.6, 4.3, -1.6), (4.2, 0.8, -5.2), '#ffe2c2', 230, 60); r.spot((6.2, 4.3, -1.6), (5.6, 0.8, -5.2), '#ffd6e0', 200, 60)
r.lamp((4.8, 3.6, -0.6), '#8fbcf0', 34, 0.5); r.lamp((-6.3, 3.5, 3.2), '#e6f6ff', 260, 0.6); r.lamp((1.6, 3.2, 4.6), '#ffd9a8', 40, 0.3); r.lamp((-3.0, 3.4, 3.2), '#9fc4ee', 34, 0.4); r.lamp((5.6, 2.8, 3.4), '#b49cf0', 26, 0.6)
r.lamp((MX, 1.5, MZ - 0.6), '#ffe0a0', 10, 0.3)

# ───────── 움직이는 것 ─────────
fur = lambda x, y, z, nx, ny, nz: '#c9a98a' if nz > 0.25 and y < 0.62 and z > 0.05 and ny < 0.5 else '#7d5f4c' if ny > 0.6 else None
with r.part('lion'):
    built('sealion', {'body__': dict(color='#96755d', rough=0.35), 'trim__lion_collar': dict(color='#fdf8ec', rough=0.9, layer='fabric'), 'trim__lion_ribbon': dict(color='#d23a34', rough=0.85, layer='fabric')},
          {'body__': fur}, tris={'body__lion_body': 820, 'trim__lion_collar': 260, 'trim__lion_ribbon': 300})
hem = lambda x, y, z, nx, ny, nz: '#b9b2a8' if y < 0.41 else None
with r.part('lion-robe'): built('sealion', {'robe__': dict(color='#f6f1e8', rough=0.9, layer='fabric')}, {'robe__': hem}, tris={'robe__lion_robe': 820})
def face(x, y, z, nx, ny, nz):
    if z > 0.19 and y < 0.115: return '#d9bd9d'
    if y < 0.02: return '#bb987a'
with r.part('lion-head'):
    built('sealion', {'head__lion_head': dict(color='#9a785f', rough=0.35), 'head__lion_nose': dict(color='#2a201d', rough=0.12), 'head__lion_eye': dict(color='#15100f', rough=0.06), 'head__lion_glint': dict(color='#ffffff', glow=0.25), 'head__lion_blush': dict(color='#eea08c', rough=0.8), 'head__lion_whisker': dict(color='#f6eedd')},
          {'head__lion_head': face}, at=(0, -1.04, -0.12), tris={'head__lion_head': 1150, 'head__lion_nose': 50, 'head__lion_eye[0]': 90, 'head__lion_eye[1]': 90, 'head__lion_glint[0]': 16, 'head__lion_glint[1]': 16, 'head__lion_blush[0]': 40, 'head__lion_blush[1]': 40})
STRIPE = ['#d8443c', '#f2c14e', '#3f8f6a', '#f6efe0', '#3f6fb4', '#e88fa6']
with r.part('lion-flipper'):
    built('sealion', {'flipper__lion_flipper': dict(color='#7a5c4a', rough=0.35), 'flipper__lion_sleeve': dict(color='#f6efe0', rough=0.9, layer='fabric')},
          {'flipper__lion_sleeve': lambda x, y, z, nx, ny, nz: STRIPE[int((0.2 - y) / 0.075) % 6]}, at=(-0.20, -0.72, -0.04), tris={'flipper__lion_flipper': 260, 'flipper__lion_sleeve': 420})
with r.part('hat-gat'):                                                 # 갓. 머리 노드의 자리(목)를 기준으로 한 높이
    r.cyl((0, 0.262, 0.02), 0.27, 0.012, '#1d1c22', sides=26, rough=0.6, layer='fabric'); r.cyl((0, 0.27, 0.02), 0.125, 0.15, '#1d1c22', top=0.1, sides=18, rough=0.6, layer='fabric'); r.cyl((0, 0.275, 0.02), 0.13, 0.02, '#c9a24a', sides=18, metal=0.7, rough=0.3)
with r.part('hat-jokduri'):                                             # 족두리
    r.lathe((0, 0.262, 0.05), [(0.09, 0), (0.115, 0.06), (0.105, 0.1), (0, 0.105)], '#23222a', sides=12, layer='fabric', rough=0.8); r.cyl((0, 0.362, 0.05), 0.045, 0.012, '#d23a34', sides=12); r.ball((0, 0.385, 0.05), 0.022, '#fff6dc', detail=1, rough=0.2)
    for k in range(6): a = k * 1.05; r.ball((math.cos(a) * 0.112, 0.33, 0.05 + math.sin(a) * 0.112), 0.02, ['#e2513f', '#f2c14e', '#6fc0b4'][k % 3], detail=1, rough=0.3)
def bird(x, y, z, nx, ny, nz):
    if y > 0.475:                                                       # 머리: 노란 볼
        if 0.49 < y < 0.60 and 0.055 < abs(x) and -0.035 < z < 0.062: return '#f6b84a'
        return '#232c3b'
    if nz > 0.12 and abs(x) < 0.125 and z > 0: return '#ffd98a' if y > 0.42 else '#fbf8f0'
    return '#3c4a60'
with r.part('penguin'):
    built('penguin', {'penguin__pen_body': dict(color='#33405a', rough=0.45), 'penguin__pen_wing': dict(color='#2e3a50', rough=0.45), 'penguin__pen_beak': dict(color='#f2a03a', rough=0.35), 'penguin__pen_foot': dict(color='#f0983a', rough=0.5), 'penguin__pen_eye': dict(color='#0f0d10', rough=0.06)},
          {'penguin__pen_body': bird}, tris={'penguin__pen_body': 620, 'penguin__pen_wing': 130, 'penguin__pen_beak': 36, 'penguin__pen_foot': 90, 'penguin__pen_eye[0]': 24, 'penguin__pen_eye[1]': 24})
with r.part('ray'):
    built('ray', {'ray__ray_body': dict(color='#476d9c'), 'ray__ray_tail': dict(color='#3d5f8a'), 'ray__ray_smile': dict(color='#33465e'), 'ray__ray_gill': dict(color='#9db1c4'), 'ray__ray_eye': dict(color='#14141a')},
          {'ray__ray_body': lambda x, y, z, nx, ny, nz: '#f3f6f8' if ny < -0.15 else ('#b9d4ea' if (math.sin(x * 23) * math.sin(z * 21 + 1) > 0.55 and abs(x) < 0.85) else None)}, tris={'ray__ray_body': 900, 'ray__ray_tail': 80, 'ray__ray_smile': 150, 'ray__ray_gill': 240, 'ray__ray_eye': 60})
def shell(x, y, z, nx, ny, nz):
    px, pz = x * 6.2 + (0.5 if int(math.floor(z * 5.4)) % 2 else 0), z * 5.4
    return '#48613a' if min(abs(px - round(px)), abs(pz - math.floor(pz)), abs(math.ceil(pz) - pz)) < 0.13 else ['#7f9a58', '#8fa45f', '#74904f'][int(abs(math.floor(px + 0.5) * 3 + math.floor(pz))) % 3]
with r.part('turtle'):
    built('turtle', {'turtle__tur_shell': dict(color='#7f9a58', rough=0.5), 'turtle__tur_belly': dict(color='#f2e4b4'), 'turtle__tur_skin': dict(color='#8fb07a'), 'turtle__tur_eye': dict(color='#15130f')},
          {'turtle__tur_shell': shell, 'turtle__tur_skin': lambda x, y, z, nx, ny, nz: '#cfd9a4' if ny < -0.3 else ('#6d9160' if math.sin(x * 40) * math.sin(z * 37) > 0.25 else None)}, tris={'turtle__tur_shell': 620, 'turtle__tur_belly': 160, 'turtle__tur_skin': 620, 'turtle__tur_eye': 40})
with r.part('star'):                                                    # 불가사리. 앞면이 위를 본다
    for k in range(5):
        a = k * math.tau / 5 - math.pi / 2; r.tube([(0, 0.012, 0), (math.cos(a) * 0.055, 0.014, math.sin(a) * 0.055), (math.cos(a) * 0.115, 0.008, math.sin(a) * 0.115)], 0.021, '#ffffff', sides=6)
        r.ball((math.cos(a) * 0.118, 0.009, math.sin(a) * 0.118), 0.018, '#ffffff', scale=(1, 0.7, 1), detail=1); r.ball((math.cos(a) * 0.06, 0.036, math.sin(a) * 0.06), 0.008, '#fff3d8', detail=1)
    r.ball((0, 0.016, 0), 0.042, '#ffffff', scale=(1, 0.65, 1), detail=2)
    for q in (-1, 1): r.ball((q * 0.016, 0.042, 0.010), 0.0065, '#2a1d1c', detail=1)
with r.part('conch'):
    for k in range(9): r.lathe((0, 0.0, 0), [(0.075 * 0.76 ** k, 0.024 * k * 0.92), (0.088 * 0.76 ** k, 0.024 * k * 0.92 + 0.012), (0.062 * 0.76 ** k, 0.024 * k * 0.92 + 0.026)], ['#f6d8b8', '#e9b08c'][k % 2], sides=12, rough=0.35)
    r.lathe((0, -0.05, 0), [(0.0, 0), (0.03, 0.004), (0.072, 0.052)], '#f3c3a6', sides=12, rough=0.35); r.ball((0.05, 0.0, 0.03), 0.045, '#ffb7a4', scale=(0.8, 1.3, 0.5), rough=0.25)
with r.part('bucket'):
    r.lathe((0, 0, 0), [(0, 0), (0.12, 0), (0.15, 0.24), (0.155, 0.25), (0.14, 0.25), (0.13, 0.17), (0, 0.17)], '#8fb4c8', sides=18, metal=0.7, rough=0.3); r.tube([(-0.15, 0.24, 0), (-0.1, 0.36, 0), (0, 0.4, 0), (0.1, 0.36, 0), (0.15, 0.24, 0)], 0.007, '#cfd8dd', sides=5, metal=0.7, rough=0.3)
    for k in range(6): a = k * 1.1; r.ball((math.cos(a) * 0.06, 0.2 + 0.015 * k, math.sin(a) * 0.06), 0.035, '#b9ccd8', scale=(2.0 if k % 2 else 0.6, 0.6, 0.6 if k % 2 else 2.0), detail=1, metal=0.4, rough=0.3)
if os.environ.get('COUNT'):
    import collections
    big = sorted(((sum(len(p.vertices) - 2 for p in o.data.polygons), o.get('hex', ''), tuple(round(v, 1) for v in o.data.vertices[0].co)) for o in r.static), reverse=True); print(len(r.static), sum(b[0] for b in big), big[:40]); sys.exit()
r.save('room-aquarium')
