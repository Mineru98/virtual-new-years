"""열기구: 3D Builds 모델의 풍선 겉면에 해돋이 무늬를 오려 붙이고 색과 표면을 입힌다. 사용법: python3 balloon.py <built.json> <출력.glb>"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import *
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

def pivot(name, o, at=(0, 0, 0)):
    """빈 노드(이름, 회전축)와 그 아래 메시로 나눈다. 압축할 때 메시 노드의 위치와 크기가 바뀌어도 이름 있는 노드는 그대로 남는다."""
    move(o, -at[0], at[2], -at[1]); return [dict(name=name, at=list(at)), dict(name=name + '-mesh', object=o, parent=name)]
def drop(o, test):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if test(f.calc_center_median(), f.normal)], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def tidy(o, angle=1.0):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_limit(bm, angle_limit=np.radians(angle), verts=bm.verts, edges=bm.edges); bm.to_mesh(o.data); bm.free(); return o
def slice_(o, axis, values):
    bm = bmesh.new(); bm.from_mesh(o.data); n = Vector((0, 0, 0)); n['xyz'.index(axis)] = 1
    for v in values: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * v, plane_no=n, dist=1e-5)
    bm.to_mesh(o.data); bm.free(); return o
def paint(o, pick):
    me = o.data
    for p in me.polygons:
        c = pick(p.center, p.normal)
        if c is None: continue
        c = c if isinstance(c, tuple) else (c,); me.attributes['rgb'].data[p.index].vector = srgb(c[0])
        if len(c) > 1: me.attributes['surf'].data[p.index].color = [c[1], c[2], c[3], LAYER[c[4]] / 255]
    return o
def do(o, hex_, rough=0.45, metal=0.0, glow=0.0, layer='none', angle=30, tris=None):
    tidy(o)
    if tris: reduce(o, tris)
    return finish(o, hex_, rough, metal, glow, layer, angle)
def mesh(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
count = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)

reset()
parts = load_built(sys.argv[1]); g = lambda n: parts[n]
# ---- 풍선 겉면: 3D Builds로 만든 24폭의 표면을 그대로 두고, 무늬 경계를 따라 삼각형을 새로 나눈다 ----
GORES, half = 24, math.pi / 24
bm = bmesh.new()
for i in range(GORES): bm.from_mesh(g(f'gore[{i}]').data)
tree = BVHTree.FromBMesh(bm); bm.free()
# 옆모습: 폭 사이 솔기 하나를 따라 높이마다 반지름을 잰다.
def seam_r(z):
    hit = tree.ray_cast(Vector((0, 0, z)) + Vector((math.sin(half * .02), -math.cos(half * .02), 0)) * 9, Vector((-math.sin(half * .02), math.cos(half * .02), 0)))
    return hit[0].length and math.hypot(hit[0].x, hit[0].y) / 1.052
Z0, Z1 = 3.52, 17.86
prof = [(z, seam_r(z)) for z in np.linspace(Z0, Z1, 90)]
s = [0]
for (za, ra), (zb, rb) in zip(prof, prof[1:]): s.append(s[-1] + math.hypot(zb - za, rb - ra))
S_, ZS, RS = np.array(s), np.array([p[0] for p in prof]), np.array([p[1] for p in prof])
z_of = lambda v: float(np.interp(v, S_, ZS)); r_of = lambda v: float(np.interp(v, S_, RS)); s_of = lambda z: float(np.interp(z, ZS, S_))
K = 5.2                                  # 각도를 길이로 바꿔 삼각형 모양을 고르게 한다
def surface(u, v):
    a = u / K; z, r = z_of(v), r_of(v); f = ((a + half) % (2 * half)) / half - 1; r *= 1 + .052 * (1 - f * f)
    p = Vector((r * math.sin(a), -r * math.cos(a), z)); q = min(S_[-1] - .01, max(.01, v)); dr, dz = r_of(q + .01) - r_of(q - .01), z_of(q + .01) - z_of(q - .01)
    n = Vector((math.sin(a) * dz, -math.cos(a) * dz, -dr)).normalized(); hit = tree.ray_cast(p + n * .6, -n, 1.2)[0]      # 바깥에서 쏘아 겉면에만 닿게 한다
    return hit if hit is not None else p
NAVY, INDIGO, PLUM, PERSIMMON, ORANGE, APRICOT, CREAM, SUN, GLOWC = '#1f2f55', '#3b3f70', '#8b4258', '#cf4f28', '#e47b3e', '#f2a868', '#f9d9ab', '#ffd883', '#fff0cd'
BANDS = [(5.3, NAVY), (6.7, CREAM), (8.3, APRICOT), (9.9, ORANGE), (14.35, PERSIMMON), (15.75, PLUM), (17.0, INDIGO), (99, NAVY)]
ZIG = .42
def edge_height(h, u):                   # 폭마다 가운데가 솟는 톱니 모양 띠
    f = abs(((u / K + half) % (2 * half)) / half - 1); return s_of(h) + ZIG * (1 - f) * min(1, r_of(s_of(h)) / 5)
SUNS = [(0.0, 11.9, 2.15), (math.pi, 11.9, 2.15)]
def sun_dist(u, v):
    a = u / K; z, r = z_of(v), r_of(v); best = 9
    for t, zc, rad in SUNS:
        d = (a - t + math.pi) % (2 * math.pi) - math.pi
        if abs(d) < 1.2: best = min(best, math.hypot(r * math.sin(d), z - zc) / rad)
    return best
def color(u, v):
    q = sun_dist(u, v)
    if q < 1: return SUN
    if q < 1.13: return GLOWC
    for h, c in BANDS:
        if h > 90 or v < edge_height(h, u): return c
U0 = -13 * half * K; DIV = 4; cols = [U0 + 2 * half * K * i / DIV for i in range(GORES * DIV + 1)]; rows = np.linspace(0, S_[-1], 17)
verts, edges = [], []
def line(ps, closed=False):
    b = len(verts); verts.extend(ps); edges.extend((b + i, b + i + 1) for i in range(len(ps) - 1))
    if closed: edges.append((b + len(ps) - 1, b))
lines = [[(u, edge_height(h, u)) for u in cols] for h, _ in BANDS[:-1]]
rings = []
for t, zc, rad in SUNS:
    for k, n in ((1, 36), (1.13, 36)):
        ring = []
        for i in range(n):
            ph = 2 * math.pi * i / n; z = zc + rad * k * math.sin(ph); v = s_of(z); a = t + math.asin(rad * k * math.cos(ph) / r_of(v)); ring.append((a * K, v))
        rings.append(ring)
# 해가 띠 경계를 덮는 곳에서는 띠 선을 끊는다.
for l in lines:
    run = []
    for p in l:
        if sun_dist(*p) > 1.2: run.append(p)
        else:
            if len(run) > 1: line(run)
            run = []
    if len(run) > 1: line(run)
for r in rings: line(r, True)
fixed = np.array(verts)
for i in range(GORES + 1):               # 솔기는 끊기지 않는 세로선
    u = U0 + 2 * half * K * i; line([(u, v) for v in rows])
for j, v in enumerate(rows):
    for i, u in enumerate(cols):
        if i % DIV == 0: continue
        if j not in (0, len(rows) - 1) and np.min(np.hypot(fixed[:, 0] - u, fixed[:, 1] - v)) < .19: continue
        verts.append((u, v))
out, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in verts], edges, [], 0, 1e-4)
env = mesh('balloon-envelope', [surface(p.x, p.y) for p in out], [tuple(f) for f in faces])
finish(env, CREAM, .62, layer='fabric', angle=180)
for p in env.data.polygons:
    c = sum((out[i] for i in p.vertices), Vector((0, 0))) / 3; env.data.attributes['rgb'].data[p.index].vector = srgb(color(c.x, c.y))
weld(env, .004)
bad = [(p.center.to_tuple(2), round(p.area, 5)) for p in env.data.polygons if p.normal.dot(Vector((p.center.x, p.center.y, 0)).normalized()) < -.2 or p.area < 2e-4]; print('살필 면', len(bad), bad[:8])
# 안에서 올려다볼 때 보이는 안감
n, m = GORES * 2, 7; vs = []; fs = []; tint = []
for j in range(m + 1):
    v = S_[-1] * j / m
    for i in range(n): p = surface((-half + half * i) * K, v); q = Vector((p.x, p.y, 0)).normalized(); vs.append(p - q * .15)
for j in range(m):
    for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; fs.append((a, a + n, b + n, b)); tint.append(color((-half + half * (i + .5)) * K, S_[-1] * (j + .5) / m))
lining = mesh('lining', vs, fs); finish(lining, CREAM, .8, 0, .14, layer='fabric', angle=180)
for p, c in zip(lining.data.polygons, tint): lining.data.attributes['rgb'].data[p.index].vector = srgb(c) * .8
crown = do(drop(g('crown'), lambda c, n_: False), NAVY, .6, layer='fabric', tris=130, angle=60)
skirt = do(g('skirt'), NAVY, .7, layer='fabric')
paint(skirt, lambda c, n_: '#cf4f28' if abs(n_.z) > .5 else None)
for i in range(GORES): bpy.data.objects.remove(g(f'gore[{i}]'))
print({o.name: count(o) for o in (env, lining, crown, skirt)}); env = join([env, lining, crown, skirt], 'balloon-envelope')

# ---- 바구니 ----
WICKER = ['#b5895a', '#a67a4a', '#bf9665']
basket = g('basket'); inner = lambda c, n_: abs(n_.z) > .9 or n_.x * c.x + n_.y * c.y < 0      # 안벽과 바닥은 나누지 않는다
inside = basket.copy(); inside.data = basket.data.copy(); bpy.context.collection.objects.link(inside)
do(drop(inside, lambda c, n_: not inner(c, n_) or n_.z < -.9), '#a07a49', .85, layer='fabric'); tidy(drop(basket, inner))
lines_ = [v * .21 for v in range(-4, 5)]
slice_(basket, 'x', lines_); slice_(basket, 'y', [v * .21 for v in range(-3, 4)])
finish(basket, WICKER[0], .82, layer='fabric', angle=50)
z0, step = .07, (1.09 - .07) / 9
def weave(c, n_):
    if abs(n_.z) > .9: return '#8a673e'
    if (n_.x * c.x + n_.y * c.y) < 0: return '#a07a49'
    k = int((c.z - z0) / step); i = math.floor(c.x / .21 + 50) if abs(n_.y) > abs(n_.x) else math.floor(c.y / .21 + 50)
    return WICKER[(k + i) % 2] if (k % 5) else WICKER[2]
paint(basket, weave)
b = [basket, inside, do(drop(g('basket_floor'), lambda c, n_: False), '#8a6a46', .8, layer='wood'), do(g('rim'), '#6b3d27', .5, angle=45), do(g('straps'), '#70432b', .55),
     do(g('ropes'), '#d8c394', .9, tris=170, angle=70), do(drop(g('posts'), lambda c, n_: c.z < 1.13 or c.z > 2.27), '#754730', .55, angle=50), do(g('burner'), '#c3c7cc', .28, .9, angle=45), do(drop(g('cables'), lambda c, n_: c.z < 2.31 or c.z > 3.55), '#4c5056', .4, .7)]
paint(b[7], lambda c, n_: ('#b57f45', .3, .95, 0, 'none') if 2.22 < c.z < 2.33 and abs(c.x) < .30 and abs(c.y) < .14 else None)
print([(o.name, count(o)) for o in b]); b = join(b, 'balloon-basket')
flame = do(drop(g('flame'), lambda c, n_: abs(n_.z) > .98), '#ffb255', .5, 0, 1.0, angle=180)
paint(flame, lambda c, n_: '#ffe9b0' if c.z < 2.7 else '#ffc36a' if c.z < 2.95 else '#ff9a45'); flame.name = 'balloon-flame'
bake_ao([env], 1.2, 32, hide=[b, flame]); bake_ao([b], .5, 64, hide=[env, flame])
# 안감은 천을 지나온 빛을 받으므로 너무 어둡지 않게 한다.
me = env.data; surf = np.empty(len(me.polygons) * 4, np.float32); me.attributes['surf'].data.foreach_get('color', surf); surf = surf.reshape(-1, 4)
for p in me.polygons:
    if surf[p.index, 2] > .1:
        for k in p.loop_indices: v = max(.6, me.attributes['ao'].data[k].color[0]); me.attributes['ao'].data[k].color = (v, v, v, 1)
for o in (env, b):
    d = o.data.attributes['ao'].data; v = np.empty(len(d) * 4, np.float32); d.foreach_get('color', v); d.foreach_set('color', np.round(v * 24) / 24)
write_glb(sys.argv[2], pivot('balloon-envelope', env) + pivot('balloon-basket', b) + pivot('balloon-flame', flame, (0, 2.43, 0)))
