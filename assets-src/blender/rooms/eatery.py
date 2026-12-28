"""항구 밥집: 바다가 보이는 큰 창 앞의 상, 대게 찜통이 끓는 화덕, 굴 구이 화로, 술독 앞 시음 상, 해장국 상, 작은 무대, 수조"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from roomkit import Room

import bmesh, types
r = Room('eatery', tess=0.44, samples=int(os.environ.get('SAMPLES', 128)))
def tessellate(self, o):
    """넓은 면은 촘촘하게, 가느다란 막대는 성기게 나눠서 삼각형을 아낀다."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(9):
        long = [e for e in bm.edges if e.calc_length() > self.tess and e.calc_length() > (1.3 if max((f.calc_area() / e.calc_length() for f in e.link_faces), default=1) < 0.2 else 0)]
        if not long: break
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(o.data); bm.free()
r._tessellate = types.MethodType(tessellate, r)
M = os.environ.get('MODELS', '/root/work/models/eatery')
X, Z, H = 6.4, 4.9, 3.7
CREAM, OAK, DARK, BOARD, STONE = '#f0e4cd', '#bd8a5a', '#6a4a34', '#9a6b44', '#8d857b'
sin, cos, pi = math.sin, math.cos, math.pi

# ── 껍데기 ──
r.floor(-X, X, -Z, Z, '#c49c6e', 'wood', rough=0.45)
r.ceiling(-X, X, -Z, Z, H, '#b48a60', layer='wood')
sea = (3.1, 6.0, 0.86, 1.94); side = (2.45, 2.4, 1.15, 1.25); door = (5.6, 1.2, 0.0, 2.2); front = (9.4, 2.3, 1.05, 1.2)
r.wall(-X, -Z, X, -Z, H, CREAM, holes=[sea]); r.window(-X, -Z, X, -Z, sea, bars=(4, 1), r=0.034, color=DARK); r.window(-X, -Z, X, -Z, (3.1, 6.0, 2.36, 0.44), bars=(12, 1), r=0.014, color=DARK)
r.wall(X, -Z, X, Z, H, CREAM)
r.wall(X, Z, -X, Z, H, CREAM, holes=[door, front]); r.window(X, Z, -X, Z, front, bars=(4, 3), r=0.018, color=DARK)
r.box((-4.15, 1.05, Z + 0.16), (2.3, 1.2, 0.02), '#f6ead0', layer='fabric', glow=0.06)
r.wall(-X, Z, -X, -Z, H, CREAM, holes=[side]); r.window(-X, Z, -X, -Z, side, bars=(3, 1), r=0.03, color=DARK)
# 미닫이문
r.box((0.2, 0, Z + 0.1), (1.2, 2.2, 0.06), '#7b5233', layer='wood')
for k in range(3): r.box((0.2, 0.95 + k * 0.4, Z + 0.06), (0.96, 0.33, 0.03), '#f8ecd0', glow=0.08, layer='fabric')
r.box((0.66, 0.72, Z + 0.05), (0.05, 0.3, 0.04), '#c9a15a', metal=0.8, rough=0.3)
# 아래쪽 널벽: 세로 널
def boards(a, b, at, axis, h=0.86, skip=()):
    n = round((b - a) / 0.34); w = (b - a) / n
    for i in range(n):
        c = a + w * (i + 0.5)
        if any(s0 < c < s1 for s0, s1 in skip): continue
        col = ['#a97c55', '#b5875d', '#a07350', '#ae8159'][(i * 7) % 4]
        if axis == 'x': r.box((c, 0, at), (w - 0.014, h, 0.03), col, layer='wood')
        else: r.box((at, 0, c), (0.03, h, w - 0.014), col, layer='wood')
boards(-X, X, -Z + 0.02, 'x', skip=[(-6.4, -3.7)]); boards(-X, X, Z - 0.02, 'x', skip=[(-0.45, 0.85)]); boards(-Z, Z, -X + 0.02, 'z', skip=[(-4.9, -2.7)]); boards(-Z, Z, X - 0.02, 'z', skip=[(-0.7, 3.7)])
for z in (-Z + 0.04, Z - 0.04): r.box((-1.55 if z > 0 else 0.0, 0.86, z), (3.4 if z > 0 else 2 * X, 0.05, 0.07), DARK, layer='wood')
r.box((-0.3, 0.8, -Z + 0.14), (6.3, 0.06, 0.34), OAK, layer='wood', bevel=0.012)
# 기둥과 들보
for x in (-X + 0.1, -3.5, 2.9, X - 0.1):
    r.box((x, 0, -Z + 0.1), (0.2, H, 0.2), DARK, layer='wood', bevel=0.02)
    if x != 2.9: r.box((x if x != -3.5 else -2.4, 0, Z - 0.1), (0.2, H, 0.2), DARK, layer='wood', bevel=0.02)
for x in (-X + 0.12, -3.5, -0.3, 2.9, X - 0.12): r.box((x, H - 0.34, 0), (0.22, 0.24, 2 * Z), DARK, layer='wood', bevel=0.02)
for i in range(9): r.box((0, H - 0.11, -Z + 0.55 + i * 1.1), (2 * X, 0.1, 0.1), '#6d4a31', layer='wood')

# ── 주방: 화덕과 찜통 ──
HX, HZ, HT = -5.05, -4.02, 0.6
r.box((HX, 0, HZ), (2.5, HT, 1.5), '#b9764f', layer='plaster', bevel=0.05, segments=2)
r.box((HX, HT - 0.02, HZ), (2.62, 0.07, 1.6), '#8f8a82', layer='stone', bevel=0.02)
for x in (HX - 0.62, HX + 0.62):
    r.box((x, 0.06, HZ + 0.735), (0.5, 0.36, 0.05), '#2a211d', bevel=0.02); r.box((x, 0.08, HZ + 0.752), (0.4, 0.28, 0.03), '#ff7a2c', glow=0.75, layer='rock')
    r.box((x, 0.43, HZ + 0.76), (0.62, 0.07, 0.07), '#8a4f33', layer='stone', bevel=0.015)
    for s in (-1, 1): r.box((x + s * 0.28, 0.0, HZ + 0.76), (0.08, 0.43, 0.06), '#8a4f33', layer='stone', bevel=0.015)
for k in range(5): r.cyl((HX + 0.62 + 0.03 * k, 0.05 + 0.07 * (k % 2), HZ + 1.0 + 0.03 * (k % 3)), 0.045, 0.55, '#7d5a3e', axis='z', sides=7, layer='bark')
steel = dict(color='#c4c8ca', metal=0.75, rough=0.32); PX, PZ, PS = -5.05, -3.88, 1.12
r.built(f'{M}/steamer/built.json', {'pot__pot': steel, 'pot__tier_band': dict(color='#7f5530', layer='wood'), 'pot__tier': dict(color='#cda06a', layer='wood'), 'pot__slats': dict(color='#dcbc84', layer='wood')}, at=(PX, HT + 0.05, PZ), scale=PS, tris={'pot__pot': 420, 'pot__tier[0]': 260, 'pot__tier[1]': 340, 'pot__slats': 156, 'pot__tier_band[0]': 230, 'pot__tier_band[1]': 230})
with r.part('lid', (PX, HT + 0.05 + 0.612 * PS, PZ)):
    r.built(f'{M}/steamer/built.json', {'lid__dome': steel, 'lid__knob': dict(color='#6b4428', layer='wood')}, at=(PX - 1.4 * PS, HT + 0.05 + 0.612 * PS, PZ), scale=PS, tris={'lid__dome': 620, 'lid__knob': 120})
# 가마솥 하나 더
r.lathe((-6.0, HT + 0.05, -4.35), [(0, 0), (0.2, 0.0), (0.27, 0.12), (0.3, 0.14), (0.3, 0.17), (0.2, 0.24), (0.05, 0.28), (0, 0.28)], '#2e2b2a', sides=18, rough=0.4, metal=0.5); r.ball((-6.0, HT + 0.35, -4.35), 0.04, '#6b4428', detail=1)
r.lathe((-4.12, HT + 0.05, -4.4), [(0, 0), (0.17, 0), (0.18, 0.2), (0.165, 0.2), (0, 0.17)], '#b8483a', sides=16, rough=0.3)
# 연기 갓과 말린 황태
r.box((HX, 2.45, -4.25), (2.3, 0.14, 1.2), '#6f655c', metal=0.5, rough=0.45, layer='metal', bevel=0.02); r.prism((HX, 2.59, -4.25), [(-1.12, 0), (1.12, 0), (0.35, 0.62), (-0.35, 0.62)], 1.1, '#7d7268', metal=0.5, rough=0.45, layer='metal'); r.box((HX, 3.2, -4.35), (0.6, 0.55, 0.6), '#7d7268', metal=0.5, rough=0.45, layer='metal')
r.cyl((-4.95, 2.3, -3.42), 0.018, 2.5, '#7b5a3c', axis='x', sides=7, layer='wood')
for k in range(9):
    x = -6.0 + k * 0.26; r.tube([(x, 2.3, -3.42), (x, 2.2, -3.42)], 0.005, '#d8c8a0', sides=4); r.ball((x, 2.0, -3.42), 0.045, ['#d9b877', '#c9a565', '#e0c48a'][k % 3], scale=(0.8, 4.4, 0.55), detail=1, layer='bark'); r.prism((x, 1.76, -3.42), [(-0.05, -0.07), (0.05, -0.07), (0.012, 0.05), (-0.012, 0.05)], 0.012, '#b98f52')
# 벽 선반의 그릇
r.box((-X + 0.17, 1.62, -3.4), (0.3, 0.04, 1.5), OAK, layer='wood'); r.box((-X + 0.17, 2.05, -3.4), (0.3, 0.04, 1.5), OAK, layer='wood')
for k in range(6): r.lathe((-X + 0.18, 1.66 + 0.43 * (k // 3), -3.88 + (k % 3) * 0.46), [(0, 0), (0.07, 0), (0.13, 0.08), (0.13, 0.17), (0.12, 0.17), (0, 0.12)], ['#f2ecdd', '#4d6d83', '#e3cfa8', '#7a5a45', '#f2ecdd', '#9fb0a0'][k], sides=12, rough=0.3)

# ── 창가의 큰 상 ──
TX, TZ, TY = -0.3, -2.95, 0.6
r.box((TX, TY - 0.06, TZ), (2.1, 0.06, 1.0), '#a56f42', layer='wood', rough=0.32, bevel=0.018)
for x in (-0.92, 0.92):
    for z in (-0.38, 0.38): r.box((TX + x, 0, TZ + z), (0.09, TY - 0.06, 0.09), DARK, layer='wood', bevel=0.01)
    r.box((TX + x, 0.16, TZ), (0.06, 0.06, 0.76), DARK, layer='wood')
# 상에 늘 놓여 있는 물병과 컵, 수저통
r.lathe((TX + 0.9, TY, TZ - 0.22), [(0, 0), (0.05, 0), (0.055, 0.15), (0.035, 0.19), (0.04, 0.21), (0, 0.21)], '#cfe3e6', sides=14, rough=0.12); r.box((TX - 0.88, TY, TZ - 0.24), (0.12, 0.15, 0.12), '#8a5a35', layer='wood', bevel=0.01)
for k in range(5): r.cyl((TX - 0.91 + k * 0.015, TY + 0.08, TZ - 0.26 + (k % 2) * 0.03), 0.005, 0.16, '#c9a24a', sides=5, metal=0.7, rough=0.3)
for dx, dz in ((0.8, -0.36), (0.93, -0.38)): r.lathe((TX + dx, TY, TZ + dz), [(0, 0), (0.03, 0), (0.038, 0.075), (0.032, 0.075), (0, 0.012)], '#d8dcdd', sides=12, metal=0.7, rough=0.3)
def bench(x, z, w, d=0.42, y=0.4, color='#8c5d39', cushions=()):
    r.box((x, y - 0.05, z), (w, 0.05, d), color, layer='wood', bevel=0.012)
    for sx in (-1, 1): r.box((x + sx * (w / 2 - 0.12), 0, z), (0.07, y - 0.05, d - 0.06), DARK, layer='wood')
    for cx, c in cushions: r.cushion((cx, y - 0.02, z), (0.5, 0.07, d - 0.03), c, puff=0.4)
bench(TX, -3.83, 1.9, cushions=((TX - 0.37, '#3f6d86'), (TX + 0.37, '#c65f4c')))

for x, c in ((1.62, '#5f7a4e'), (2.34, '#d9a441')): r.cyl((x, 0, -3.8), 0.15, 0.33, '#6a4a33', sides=14, layer='wood', top=0.18); r.cyl((x, 0.33, -3.8), 0.2, 0.07, c, sides=18, layer='fabric', rough=0.95, bevel=0.018)

# ── 굴 구이 화로 상 ──
GX, GZ, GY = -4.35, 0.75, 0.56
r.cyl((GX, GY - 0.06, GZ), 0.72, 0.06, '#93603a', sides=32, layer='wood', rough=0.35, bevel=0.012); r.cyl((GX, 0, GZ), 0.4, GY - 0.06, '#5d646b', sides=20, metal=0.5, rough=0.4, layer='metal'); 
for y in (0.12, 0.36): r.cyl((GX, y, GZ), 0.412, 0.03, '#454b52', sides=20, metal=0.6, rough=0.4)
r.lathe((GX, GY - 0.02, GZ), [(0.36, 0.02), (0.385, 0.05), (0.35, 0.055), (0.33, 0.0)], '#7d838a', sides=26, metal=0.8, rough=0.3)
r.cyl((GX, GY - 0.045, GZ), 0.33, 0.006, '#2a211d', sides=22)
for k in range(-6, 7):
    w = 2 * math.sqrt(0.342 ** 2 - (k * 0.052) ** 2); r.cyl((GX, GY + 0.032, GZ + k * 0.052), 0.0055, w, '#8c9298', axis='x', sides=5, metal=0.8, rough=0.35)
for k in range(-2, 3): w = 2 * math.sqrt(0.342 ** 2 - (k * 0.13) ** 2); r.cyl((GX + k * 0.13, GY + 0.026, GZ), 0.006, w, '#8c9298', axis='z', sides=5, metal=0.8, rough=0.35)
for x, z, c in ((GX - 0.95, GZ - 0.44, '#c65f4c'), (GX - 0.95, GZ + 0.44, '#3f6d86'), (GX + 0.3, GZ - 1.05, '#8c5d39')):
    r.cyl((x, 0, z), 0.15, 0.32, '#6a4a33', sides=14, layer='wood', top=0.18); r.cyl((x, 0.32, z), 0.2, 0.07, c, sides=18, layer='fabric', rough=0.95, bevel=0.018)
# 상 위의 초장과 장갑, 집게
r.lathe((GX - 0.36, GY, GZ + 0.42), [(0, 0.006), (0.045, 0.004), (0.062, 0.03), (0.055, 0.03), (0, 0.02)], '#f2ecdd', sides=14, rough=0.25); r.cyl((GX - 0.36, GY + 0.021, GZ + 0.42), 0.052, 0.004, '#c22a1c', sides=14, rough=0.2)
r.lathe((GX - 0.36, GY, GZ - 0.42), [(0, 0.006), (0.045, 0.004), (0.062, 0.03), (0.055, 0.03), (0, 0.02)], '#f2ecdd', sides=14, rough=0.25); r.cyl((GX - 0.36, GY + 0.021, GZ - 0.42), 0.052, 0.004, '#c22a1c', sides=14, rough=0.2)
r.lathe((GX + 0.08, GY, GZ + 0.56), [(0, 0), (0.09, 0), (0.11, 0.05), (0.1, 0.05), (0, 0.03)], '#d8d2c2', sides=16, rough=0.4)
for k in range(5): r.ball((GX + 0.08 + cos(k * 1.3) * 0.05, GY + 0.055, GZ + 0.56 + sin(k * 1.3) * 0.05), 0.022, '#efd54e', scale=(1, 0.5, 1), detail=1)
# 굴 껍데기 통과 굴 망태
r.lathe((GX + 0.82, 0, GZ + 0.72), [(0.17, 0), (0.22, 0.36), (0.235, 0.36), (0.235, 0.38), (0.21, 0.38), (0.19, 0.08), (0, 0.08)], '#8f969c', sides=20, metal=0.7, rough=0.35)
r.lathe((-6.02, 0, 1.95), [(0, 0), (0.2, 0), (0.27, 0.2), (0.26, 0.3), (0, 0.3)], '#b08a55', sides=14, layer='bark')
for k in range(12): r.ball((-6.02 + cos(k * 2.4) * 0.06 * math.sqrt(k), 0.31 + 0.03 * (k % 2), 1.95 + sin(k * 2.4) * 0.06 * math.sqrt(k)), 0.062, ['#7f7a72', '#948d83', '#6b665f'][k % 3], scale=(1.2, 0.5, 0.8), detail=1, layer='rock')
# 연통
r.tube([(GX, 1.95, GZ), (GX, 2.6, GZ), (GX - 0.05, 3.1, GZ - 0.1), (GX - 0.05, H, GZ - 0.1)], 0.075, '#9aa0a5', sides=12, metal=0.75, rough=0.35, layer='metal'); r.lathe((GX, 1.72, GZ), [(0.27, 0), (0.28, 0.02), (0.075, 0.24), (0.06, 0.24)], '#8d9499', sides=22, metal=0.75, rough=0.35)

# ── 해장국 상 ──
SX, SZ, SY = -4.2, 3.2, 0.58
r.box((SX, SY - 0.055, SZ), (1.6, 0.055, 0.78), '#b88450', layer='wood', rough=0.35, bevel=0.015)
for x in (-0.68, 0.68):
    for z in (-0.29, 0.29): r.box((SX + x, 0, SZ + z), (0.075, SY - 0.055, 0.075), '#7d5535', layer='wood')
bench(SX, 3.98, 1.6, cushions=((SX - 0.37, '#d9a441'), (SX + 0.37, '#5f7a4e')))
for x in (SX - 0.37, SX + 0.37):
    r.lathe((x + 0.2, SY, SZ + 0.12), [(0, 0.004), (0.05, 0.004), (0.075, 0.05), (0.068, 0.05), (0, 0.035)], '#d9dcde', sides=16, metal=0.6, rough=0.3); r.ball((x + 0.2, SY + 0.045, SZ + 0.12), 0.062, '#fffaf0', scale=(1, 0.45, 1), detail=2, layer='snow')
    r.cyl((x - 0.2, SY + 0.007, SZ + 0.12), 0.006, 0.22, '#c9a24a', axis='z', sides=6, metal=0.7, rough=0.3); r.ball((x - 0.235, SY + 0.008, SZ + 0.03), 0.022, '#c9a24a', scale=(0.8, 0.3, 1.2), detail=1, metal=0.7, rough=0.3); r.cyl((x - 0.235, SY + 0.007, SZ + 0.13), 0.005, 0.18, '#c9a24a', axis='z', sides=6, metal=0.7, rough=0.3)
for x, c in ((SX - 0.24, '#c8402f'), (SX, '#eedfb4'), (SX + 0.24, '#6d8f4a')):
    r.lathe((x, SY, SZ - 0.27), [(0, 0.006), (0.05, 0.005), (0.075, 0.034), (0.068, 0.034), (0, 0.022)], '#f2ecdd', sides=14, rough=0.25)
    for k in range(5): r.ball((x + cos(k * 1.26) * 0.03, SY + 0.034, SZ - 0.27 + sin(k * 1.26) * 0.03), 0.021, c, detail=1)

# ── 술독과 시음 상 ──
BX, BZ, BY = 4.7, -3.35, 0.58
r.box((BX, BY - 0.055, BZ), (1.7, 0.055, 0.8), '#7e4f2e', layer='wood', rough=0.3, bevel=0.015)
for x in (-0.74, 0.74):
    for z in (-0.3, 0.3): r.box((BX + x, 0, BZ + z), (0.08, BY - 0.055, 0.08), DARK, layer='wood')
bench(BX, -4.12, 1.7, d=0.4, cushions=((BX - 0.37, '#8a5f7d'), (BX + 0.37, '#c98a3c')))
r.box((BX, 1.5, -4.74), (2.9, 0.045, 0.28), OAK, layer='wood'); r.box((BX, 2.1, -4.74), (2.9, 0.045, 0.28), OAK, layer='wood')
for x in (BX - 1.4, BX, BX + 1.4): r.box((x, 1.36, -4.8), (0.05, 0.98, 0.06), DARK, layer='wood')
for k in range(9):
    x = BX - 1.28 + k * 0.32
    if k % 3 == 2: r.lathe((x, 1.545, -4.72), [(0, 0), (0.075, 0), (0.115, 0.1), (0.1, 0.2), (0.06, 0.235), (0.075, 0.26), (0, 0.27)], '#5b3a2a', sides=14, rough=0.25)
    else: r.lathe((x, 1.545, -4.72), [(0, 0), (0.05, 0), (0.052, 0.2), (0.02, 0.29), (0.022, 0.36), (0, 0.365)], ['#c97a2c', '#3f5a3c', '#e8e0cc', '#a9502a'][k % 4], sides=12, rough=0.18)
    if k % 2 == 0: r.lathe((x, 2.145, -4.72), [(0, 0), (0.08, 0), (0.13, 0.12), (0.115, 0.24), (0.07, 0.27), (0.085, 0.3), (0, 0.31)], ['#6b4632', '#7d5238'][k // 2 % 2], sides=14, rough=0.25)
    else: r.lathe((x, 2.145, -4.72), [(0, 0), (0.06, 0), (0.09, 0.05), (0.085, 0.05), (0, 0.03)], '#e9e0cb', sides=12, rough=0.3)
for x, z, s in ((5.95, -2.2, 1.0), (5.98, -1.45, 0.8), (5.4, -1.75, 0.62)):
    r.lathe((x, 0, z), [(0, 0), (0.2 * s, 0), (0.36 * s, 0.32 * s), (0.34 * s, 0.6 * s), (0.22 * s, 0.76 * s), (0.25 * s, 0.82 * s), (0.27 * s, 0.84 * s), (0.2 * s, 0.9 * s), (0.05, 0.94 * s), (0, 0.94 * s)], '#5a3526' if s > 0.7 else '#6d4431', sides=22, rough=0.22)
# 감 바구니
r.lathe((BX + 0.62, BY, BZ + 0.2), [(0, 0), (0.09, 0), (0.13, 0.05), (0.12, 0.05), (0, 0.02)], '#a97d4a', sides=14, layer='bark')
for k in range(4): r.ball((BX + 0.62 + cos(k * 1.57) * 0.055, BY + 0.07 + (0.05 if k == 3 else 0), BZ + 0.2 + sin(k * 1.57) * 0.055), 0.048, '#e8782a', scale=(1, 0.82, 1), detail=2, rough=0.3)
r.box((BX - 0.62, BY, BZ + 0.16), (0.26, 0.012, 0.18), '#5b3a2a', layer='wood'); 
for k in range(5): r.cyl((BX - 0.7 + (k % 3) * 0.075, BY + 0.012, BZ + 0.12 + (k // 3) * 0.085), 0.036, 0.014, '#e8bd62', sides=10)

# ── 작은 무대 ──
TX0, TX1, TZ0, TZ1 = 4.75, X, -0.5, 3.7; TC = (TZ0 + TZ1) / 2
r.box(((TX0 + TX1) / 2, 0, TC), (TX1 - TX0, 0.34, TZ1 - TZ0), '#6f472c', layer='wood', bevel=0.015); r.box(((TX0 + TX1) / 2 - 0.04, 0.34, TC), (TX1 - TX0 + 0.06, 0.04, TZ1 - TZ0 + 0.06), '#a87547', layer='wood', bevel=0.01)
for z in (TZ0 + 0.1, TZ1 - 0.1): r.box((TX0 + 0.12, 0.38, z), (0.2, 2.25, 0.2), '#7a3a2c', layer='wood', bevel=0.02)
r.box((TX0 + 0.12, 2.5, TC), (0.24, 0.4, TZ1 - TZ0 + 0.1), '#7a3a2c', layer='wood', bevel=0.03)
for k in range(9): r.ball((TX0 - 0.01, 2.7, TZ0 + 0.26 + k * 0.46), 0.045, '#ffdf9e', detail=1, glow=0.7)
r.box((TX0 + 0.06, 2.36, TC), (0.05, 0.22, TZ1 - TZ0 - 0.2), '#b23a34', layer='fabric', rough=0.95)
for k in range(12): r.ball((TX0 + 0.05, 2.36, TZ0 + 0.35 + k * 0.32), 0.14, '#b23a34', scale=(0.2, 0.55, 1), detail=1, layer='fabric')
for z in (TZ0 + 0.35, TZ1 - 0.35): r.cyl((TX0 - 0.09, 0.3, z), 0.05, 0.08, '#3a332e', sides=10); r.ball((TX0 - 0.07, 0.4, z), 0.045, '#ffd9a0', detail=1, glow=0.6)
bench(3.05, 1.6, 0.44, d=1.7, y=0.4)
r.cushion((3.05, 0.38, 1.22), (0.42, 0.07, 0.5), '#3f6d86'); r.cushion((3.05, 0.38, 1.98), (0.42, 0.07, 0.5), '#c65f4c')

# ── 수조, 얼음 좌판, 벽 장식 ──
r.box((3.3, 0, 4.42), (2.2, 0.62, 0.8), '#5b7c8c', layer='wood', bevel=0.015); r.box((3.3, 0.62, 4.42), (2.26, 0.05, 0.86), '#3a4a54', metal=0.4, rough=0.4)
r.box((3.3, 0.67, 4.42), (2.12, 0.04, 0.72), '#d9c9a0', layer='sand'); r.box((3.3, 0.67, 4.79), (2.14, 0.66, 0.02), '#2e6f86', glow=0.12)
for x in (2.23, 4.37):
    for z in (4.05, 4.79): r.box((x, 0.67, z), (0.035, 0.68, 0.035), '#3a4a54', metal=0.4, rough=0.4)
for z in (4.05, 4.79): r.box((3.3, 1.33, z), (2.18, 0.045, 0.045), '#3a4a54', metal=0.4, rough=0.4)
r.box((3.3, 1.37, 4.6), (2.0, 0.05, 0.2), '#e8f6ff', glow=0.6)
for k in range(7): r.ball((2.4 + k * 0.3, 0.72, 4.45 + 0.12 * (k % 3 - 1)), 0.06, ['#8b857d', '#a08f7a', '#6f7c78'][k % 3], scale=(1.2, 0.7, 1), detail=1, layer='rock')
for k, x in enumerate((2.6, 3.7, 4.1)):
    for j in range(3): r.tube([(x + j * 0.05, 0.7, 4.6), (x + j * 0.05 + 0.03, 0.9, 4.58), (x + j * 0.05 - 0.02, 1.08 - 0.05 * j, 4.6)], 0.012, ['#4f8a52', '#7a5a3a', '#5f9a6a'][k], sides=4)
IX, IZ = -1.65, 4.3
r.box((IX, 0, IZ), (1.7, 0.6, 0.7), '#8a6a48', layer='wood', bevel=0.012); r.box((IX, 0.6, IZ), (1.76, 0.1, 0.76), '#6d4f35', layer='wood', bevel=0.01); r.box((IX, 0.66, IZ), (1.62, 0.07, 0.62), '#eaf4f8', layer='snow', rough=0.4)
for k in range(26): r.box((IX - 0.75 + (k * 0.37) % 1.5, 0.71, IZ - 0.26 + (k * 0.23) % 0.52), (0.055, 0.045, 0.05), '#f2fafd', turn=k * 0.7, rough=0.25, bevel=0.008)
for k in range(3): r.ball((IX - 0.55 + k * 0.24, 0.78, IZ), 0.07, ['#6f8ea6', '#7f9cb0', '#5f7f98'][k], scale=(0.75, 0.5, 3.1), detail=2, metal=0.35, rough=0.25); r.prism((IX - 0.55 + k * 0.24, 0.775, IZ + 0.24), [(-0.018, -0.05), (0.018, -0.05), (0.075, 0.07), (0, 0.035), (-0.075, 0.07)], 0.02, '#e0b94a', plane='xz')
for k in range(8): r.ball((IX + 0.3 + (k % 4) * 0.12, 0.77 + 0.02 * (k % 2), IZ - 0.14 + (k // 4) * 0.2), 0.06, ['#c9977a', '#e0b79c'][k % 2], scale=(1, 0.42, 0.9), detail=1, layer='rock')
# 그물과 부표
for k in range(7): r.tube([(X - 0.05, 3.1 - 0.02 * k, -3.0 + k * 0.32), (X - 0.05, 2.5 - 0.1 * sin(k), -2.85 + k * 0.3), (X - 0.05, 1.9 + 0.12 * cos(k), -3.0 + k * 0.33)], 0.007, '#c9b98d', sides=4)
for k in range(5): r.tube([(X - 0.045, 3.05 - k * 0.27, -3.0), (X - 0.045, 2.96 - k * 0.27, -2.0), (X - 0.045, 3.02 - k * 0.27, -1.0)], 0.007, '#c9b98d', sides=4)
for z, y, c in ((-2.75, 1.95, '#e8703a'), (-2.2, 1.85, '#3f8a9a'), (-1.6, 2.0, '#e8c04a'), (-1.15, 1.88, '#e8703a')): r.ball((X - 0.16, y, z), 0.13, c, detail=2, rough=0.35); r.cyl((X - 0.16, y - 0.01, z), 0.132, 0.02, '#f4ead4', sides=16)
# 뱃머리 조명 등
def pendant(x, y, z, c='#2f4a56', s=1.0):
    r.cyl((x, y + 0.2, z), 0.006, H - y - 0.3, '#2a2622', sides=5); r.lathe((x, y, z), [(0.21 * s, 0), (0.2 * s, 0.03), (0.08 * s, 0.16), (0.045 * s, 0.17), (0.04 * s, 0.24), (0, 0.24)], c, sides=20, metal=0.3, rough=0.4); r.ball((x, y + 0.02, z), 0.062 * s, '#ffe2ad', detail=2, glow=0.8)
for x, y, z in ((TX - 0.62, 2.12, TZ), (TX + 0.62, 2.12, TZ), (SX, 2.05, SZ), (BX, 2.0, BZ + 0.1), (0.9, 2.55, 1.2), (-1.6, 2.35, 3.2)): pendant(x, y, z)
r.box((-X + 0.05, 1.18, 1.25), (0.03, 0.0, 0.0), DARK) if False else None

# ── 빛 ──
W = '#ffd9ac'; G = 1.75
for at, w in (((TX - 0.62, 2.0, TZ), 26), ((TX + 0.62, 2.0, TZ), 26), ((SX, 1.93, SZ), 30), ((BX, 1.88, BZ + 0.1), 30), ((0.9, 2.42, 1.2), 40), ((-1.6, 2.22, 3.2), 28)): r.lamp(at, W, w * G, 0.14)
r.lamp((GX, 1.55, GZ), '#ffcf98', 22 * G, 0.2); r.lamp((HX, 2.3, -3.9), W, 26 * G, 0.2); r.panel((HX, 0.25, HZ + 0.86), (1.6, 0.3), '#ff7a30', 22, aim=(0, 0, 1))
r.panel((3.3, 1.3, 4.45), (2.0, 0.5), '#bfe6ff', 12, aim=(0, -1, -0.2))
r.spot((3.3, 3.2, TC), (5.9, 0.8, TC), '#ffe6c4', 130, 64); r.lamp((4.1, 2.1, TC), W, 16, 0.2)

# ── 움직이는 것: 게임에서 복제하는 물건은 방 밖(x = 20부터)에 하나씩 만들어 둔다 ──
def away(k): return (20.0 + k * 1.5, 0.0, 0.0)
at = away(0)
with r.part('crab', at): r.built(f'{M}/crab/built.json', {'crab__shell': dict(color='#d5502a', rough=0.34), 'crab__belly': dict(color='#f0c9a4', rough=0.5), 'crab__legs': dict(color='#df6536', rough=0.36), 'crab__eye': dict(color='#1d1512', rough=0.15)}, at=at, tris={'crab__shell': 460, 'crab__belly': 80, 'crab__legs': 1250, 'crab__eye[0]': 24, 'crab__eye[1]': 24})
at = away(1)
with r.part('oyster', at): r.built(f'{M}/oyster/built.json', {'oyster__low': dict(color='#8f8980', rough=0.8, layer='rock'), 'oyster__meat': dict(color='#efe8da', rough=0.16)}, at=at, tris={'oyster__low': 200, 'oyster__meat': 120})
at = away(2)
with r.part('cap', at): r.built(f'{M}/oyster/built.json', {'cap__top': dict(color='#99928a', rough=0.8, layer='rock')}, at=(at[0] - 0.25, 0, 0), tris={'cap__top': 130})
x, y, z = away(3)
with r.part('set', (x, y, z)):   # 큰 접시와 반찬. 가운데가 큰 접시
    r.lathe((x, 0, z), [(0, 0.012), (0.24, 0.01), (0.36, 0.045), (0.35, 0.05), (0.24, 0.022), (0, 0.022)], '#e9e4d6', sides=30, rough=0.22); r.lathe((x, 0, z), [(0.355, 0.046), (0.366, 0.047), (0.36, 0.052)], '#3f6d86', sides=30, rough=0.25)
    for k, (dx, dz, c, n) in enumerate([(-0.62, -0.02, '#c8402f', 6), (-0.5, 0.3, '#6d8f4a', 6), (0.62, -0.02, '#eedfb4', 5), (0.5, 0.3, '#d99a4a', 6), (0.0, 0.41, '#b23a28', 1)]):
        r.lathe((x + dx, 0, z + dz), [(0, 0.006), (0.05, 0.005), (0.078, 0.034), (0.07, 0.034), (0, 0.022)], ['#f2ecdd', '#4d6d83', '#f2ecdd', '#4d6d83', '#e3cfa8'][k], sides=14, rough=0.25)
        for j in range(n): q = 0.03 if n > 1 else 0; r.ball((x + dx + cos(j * 1.2 + k) * q, 0.036, z + dz + sin(j * 1.2 + k) * q), 0.022 if n > 1 else 0.05, c, detail=1, scale=(1, 0.8 if n > 1 else 0.3, 1), rough=0.4)
    for s in (-1, 1):
        r.lathe((x + s * 0.37, 0, z - 0.36), [(0, 0.004), (0.05, 0.004), (0.075, 0.05), (0.068, 0.05), (0, 0.035)], '#f2ecdd', sides=14, rough=0.25); r.ball((x + s * 0.37, 0.045, z - 0.36), 0.062, '#fffaf0', scale=(1, 0.45, 1), detail=1, layer='snow')
        r.cyl((x + s * 0.37 + 0.12, 0.007, z - 0.36), 0.005, 0.2, '#c9a24a', axis='z', sides=5, metal=0.7, rough=0.3); r.cyl((x + s * 0.37 + 0.14, 0.007, z - 0.36), 0.005, 0.2, '#c9a24a', axis='z', sides=5, metal=0.7, rough=0.3)
x, y, z = away(5)
with r.part('cockle', (x, y, z)):   # 입을 벌린 꼬막
    for s, t in ((0, 0.0), (1, 0.75)):
        r.ball((x, 0.02 + s * 0.012, z - s * 0.012), 0.034, '#8a6f58' if s else '#a58a70', scale=(1.05, 0.42, 0.86), detail=1, layer='bark')
    r.ball((x, 0.03, z + 0.012), 0.024, '#c8623a', scale=(1, 0.5, 0.8), detail=1, rough=0.25)
x, y, z = away(6)
with r.part('kettle', (x, y, z)):   # 노란 양은 주전자. 부리가 -x 쪽
    K = dict(color='#dcb04a', metal=0.75, rough=0.28)
    r.lathe((x, 0, z), [(0, 0), (0.1, 0), (0.128, 0.03), (0.128, 0.1), (0.1, 0.15), (0.065, 0.165), (0, 0.17)], sides=22, **K); r.lathe((x, 0.163, z), [(0.068, 0), (0.05, 0.02), (0.012, 0.028), (0.018, 0.045), (0, 0.05)], sides=16, **K)
    r.tube([(x - 0.115, 0.06, z), (x - 0.17, 0.1, z), (x - 0.205, 0.165, z), (x - 0.225, 0.175, z)], 0.018, sides=9, **K); r.tube([(x - 0.085, 0.15, z), (x - 0.08, 0.25, z), (x, 0.285, z), (x + 0.08, 0.25, z), (x + 0.085, 0.15, z)], 0.009, sides=7, **K)
x, y, z = away(9)
with r.part('curtain', (x, y, z)):   # 막 한 쪽. 가운데 끝이 원점, -z 쪽으로 1.95
    pts = [(0.05 * sin(k * 1.35), -k * 0.1) for k in range(20)]; r.prism((x, 0.0, z), [(a, b) for a, b in pts] + [(a + 0.02, b) for a, b in reversed(pts)], 2.05, '#a9322e', plane='xz', layer='fabric', rough=0.95)
    r.prism((x, 0.06, z), [(a - 0.004, b) for a, b in pts] + [(a + 0.024, b) for a, b in reversed(pts)], 0.05, '#dcae52', plane='xz', layer='fabric', rough=0.7)
x, y, z = away(11)
with r.part('wave', (x, y, z)):   # 나무로 오린 파도 한 줄. z 방향으로 4.4 m
    top = []; n = 60
    for k in range(n + 1): t = k / n; q = (t * 7) % 1; top.append((-2.2 + 4.4 * t, 0.34 + 0.13 * (1 - abs(2 * q - 1)) ** 0.7 + 0.03 * sin(q * pi * 2)))
    r.prism((x, 0, z), [(-2.2, 0)] + top + [(2.2, 0)], 0.025, '#2f7f96', plane='zy', layer='wood', rough=0.5)
    r.prism((x - 0.014, 0, z), [(a, b - 0.05) for a, b in top] + [(a, b) for a, b in reversed(top)], 0.012, '#e9f3ef', plane='zy', rough=0.6)
x, y, z = away(13)
with r.part('diver', (x, y, z)):   # 해녀 인형: 까만 물옷, 둥근 물안경, 주황 테왁. 얼굴이 -x 쪽
    r.lathe((x, 0, z), [(0, 0), (0.09, 0), (0.12, 0.1), (0.1, 0.22), (0.05, 0.27), (0, 0.27)], '#262a33', sides=16, rough=0.45); r.ball((x, 0.36, z), 0.125, '#262a33', detail=2, rough=0.45); r.ball((x - 0.035, 0.355, z), 0.105, '#efc6a0', detail=2, rough=0.55)
    r.cyl((x - 0.128, 0.375, z), 0.062, 0.03, '#c9a24a', axis='x', sides=18, metal=0.6, rough=0.3); r.cyl((x - 0.136, 0.375, z), 0.05, 0.028, '#9fd3e0', axis='x', sides=18, rough=0.08); r.cyl((x - 0.13, 0.302, z), 0.016, 0.02, '#c65f4c', axis='x', sides=8)
    for s in (-1, 1): r.ball((x - 0.05, 0.375, z + s * 0.092), 0.022, '#f0a58c', detail=1); r.tube([(x, 0.22, z + s * 0.09), (x - 0.06, 0.2, z + s * 0.17), (x - 0.14, 0.24, z + s * 0.17)], 0.03, '#262a33', sides=8); r.ball((x - 0.15, 0.245, z + s * 0.17), 0.032, '#efc6a0', detail=1)
    r.ball((x - 0.12, 0.13, z + 0.3), 0.105, '#ee7a2c', detail=2, rough=0.4); r.cyl((x - 0.12, 0.12, z + 0.3), 0.107, 0.022, '#f4ead4', sides=18)
# 창밖: 방파제와 빨간 등대가 있는 항구, 고깃배. 바다의 높이는 -1.4
x, y, z = (60.0, 0.0, 0.0)
with r.part('harbor', (x, y, z)):
    r.box((x - 15, -3.0, z - 17), (6.0, 2.3, 26.0), '#9a958c', layer='concrete', bevel=0.12); r.box((x - 11.9, -1.7, z - 17), (0.25, 0.6, 26.0), '#4b4a4a')
    for k in range(4): r.lathe((x - 12.6, -0.7, z - 8 - k * 6), [(0, 0), (0.24, 0), (0.17, 0.12), (0.17, 0.34), (0.27, 0.4), (0.27, 0.5), (0, 0.5)], '#c9a03c', sides=8, rough=0.6)
    for k in range(3):
        zz = z - 9 - k * 8.5; r.cyl((x - 13.2, -0.7, zz), 0.07, 4.2, '#4f565c', sides=6); r.box((x - 12.9, 3.45, zz), (0.7, 0.1, 0.2), '#4f565c'); r.box((x - 12.7, 3.38, zz), (0.36, 0.07, 0.18), '#ffd9a0', glow=1.0)
    for k in range(3): r.box((x - 14.2, -0.7, z - 11 - k * 5.2), (1.1, 0.5 + 0.25 * (k % 2), 0.8), ['#3f7f96', '#d0702f', '#e0b84a'][k], bevel=0.05)
    r.box((x - 17.4, -0.7, z - 24), (3.4, 2.6, 8.0), '#cdd3d2', layer='concrete'); r.prism((x - 17.4, 1.9, z - 24), [(-2.0, 0), (2.0, 0), (0, 1.1)], 8.4, '#b04a36', layer='shingle')
    for k in range(3): r.box((x - 15.68, 0.4, z - 26.4 + k * 2.4), (0.06, 0.9, 1.3), '#ffcf8a', glow=0.6)
    for k in range(15): r.box((x + 2 + k * 1.7, -2.6, z - 46 + 0.25 * (k % 3) - k * 0.35), (2.2, 1.9 + 0.35 * ((k * 5) % 3), 3.2), ['#8d8a86', '#7c7a78', '#97938c'][k % 3], turn=k * 0.7, bevel=0.2, layer='concrete')
    lx, lz = x + 5.2, z - 46.6
    r.lathe((lx, -1.0, lz), [(1.25, 0), (1.25, 0.7), (0.92, 0.75), (0.68, 5.2), (0.95, 5.3), (0.95, 5.55), (0.5, 5.6), (0.5, 6.7), (0.72, 6.75), (0.1, 7.5), (0, 7.5)], '#c9402f', sides=12, rough=0.5); r.lathe((lx, 1.5, lz), [(0.852, 0), (0.79, 1.1), (0.0, 1.1)], '#f2ece0', sides=12); r.cyl((lx, 4.75, lz), 0.52, 0.8, '#ffe2a0', sides=10, glow=1.0)
x, y, z = (90.0, 0.0, 0.0)
with r.part('boat', (x, y, z)):   # 고깃배. 물의 높이가 0, 뱃머리가 +x
    hull = lambda q: [(-2.6, 0.95 * q), (1.6, 1.0 * q), (3.3, 0.0), (1.6, -1.0 * q), (-2.6, -0.95 * q)]
    r.prism((x, -0.4, z), hull(0.8), 0.5, '#8a3a2e', plane='xz'); r.prism((x, 0.1, z), hull(0.95), 0.62, '#eef0ec', plane='xz'); r.prism((x, 0.66, z), hull(1.05), 0.12, '#2f6f8a', plane='xz'); r.prism((x, 0.55, z), hull(0.86), 0.26, '#b98c5f', plane='xz', layer='wood')
    r.box((x - 1.3, 0.78, z), (1.7, 1.35, 1.2), '#f1efe6', bevel=0.06); r.box((x - 1.3, 2.13, z), (2.0, 0.12, 1.5), '#2f6f8a', bevel=0.03); r.box((x - 0.44, 1.5, z), (0.03, 0.42, 0.95), '#ffd798', glow=0.7)
    for s in (-1, 1): r.box((x - 1.3, 1.5, z + s * 0.61), (1.2, 0.42, 0.03), '#ffd798', glow=0.7)
    r.cyl((x - 0.2, 0.78, z), 0.05, 2.9, '#d8d2c2', sides=6); r.cyl((x + 2.6, 0.78, z), 0.04, 1.6, '#d8d2c2', sides=6); r.tube([(x - 0.2, 3.6, z), (x + 1.2, 2.7, z), (x + 2.6, 2.35, z)], 0.015, '#3a3a3a', sides=4); r.tube([(x - 0.2, 3.6, z), (x - 1.4, 2.8, z), (x - 2.5, 0.9, z)], 0.015, '#3a3a3a', sides=4)
    for k in range(6): t = (k + 0.5) / 6; r.ball((x - 0.2 + 2.8 * t, 3.5 - 1.25 * t - 0.42 * math.sin(math.pi * t), z), 0.13, '#fff0c4', detail=1, glow=1.0)
    r.prism((x - 0.2, 3.35, z), [(0, 0), (-0.75, 0.16), (0, 0.34)], 0.02, '#e0503a')
    for k in range(3): r.ball((x + 0.7 + k * 0.45, 0.92, z + 0.3 * (k - 1)), 0.2, ['#e8703a', '#e8c04a', '#e8703a'][k], detail=1)
r.save('room-eatery')
