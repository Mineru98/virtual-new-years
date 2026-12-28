"""시드니. 사용법: python3 sydney.py <built.json> <출력.glb>. 공연장의 부채조개 껍질과 유리벽은 여기에서 식으로 만든다."""
from placekit import *
import math
reset(); L = {}
pink = '#cbab92'
L['sh_base'] = stone(pink, drop=nobottom); L['sh_step'] = stone('#dcc3ad', drop=drops(nobottom, noback)); L['sh_cheek'] = stone(pink, drop=nobottom); L['sh_win'] = Look('#ffcf8a', 0.25, 0, 0.45, drop=lambda c, n: not (n.y < -0.5 or abs(n.x) > 0.5 and abs(c.x) > 14.6 and n.x * c.x > 0)); L['sh_lamp'] = lamp('#ffe6b8', angle=60, drop=nobottom); L['sh_lamp_p'] = iron('#4a4541', drop=lambda c, n: abs(n.z) > 0.9)
steel_ = '#6b7980'
for k in ('ab_chord', 'ab_brace', 'ab_side'): L[k] = Look(steel_, 0.55, 0.35, 0.015, layer='metal', angle=50)
L['ab_web'] = Look(steel_, 0.55, 0.35, 0.015, drop=lambda c, n: abs(n.z) > 0.95); L['ab_deck'] = Look('#56585b', 0.9, layer='asphalt'); L['ab_pylon'] = rock('#c9b99e', drop=nobottom, glow=0.02); L['ab_pylon_g'] = lamp('#ffd9a0', 0.9, angle=30, drop=nobottom); L['ab_pylon_r'] = Look('#74a08c', 0.5, 0.3, angle=30); L['ab_pylon_w'] = lit(0.45); L['ab_bulb'] = lamp('#ffe2ac', angle=80, drop=nobottom)
L['tn_out'] = Look('#4291b4', 0.8, layer='concrete', drop=lambda c, n: n.z < -0.5); L['tn_in'] = Look('#215f94', 0.8, layer='concrete', drop=lambda c, n: n.z < 0.5); L['tn_line'] = Look('#f7f6f0', 0.8, drop=lambda c, n: n.z < 0.5)
L['tn_net'] = L['tn_net_h'] = Look('#26303a', 0.9, drop=lambda c, n: abs(n.x) < 0.5); L['tn_tape'] = cloth('#f7f6f0', drop=nobottom); L['tn_post'] = iron('#2f4a3c', angle=50, drop=nobottom); L['tn_chair'] = Look('#2f628f', 0.4, 0.1, drop=nobottom); L['tn_bench'] = wood('#ebe6da', drop=nobottom); L['tn_ball'] = cloth('#d8e24a', angle=80)
L['sb_board'] = Look('#f6f1e4', 0.18, tris=96, angle=40, paint=lambda c, n: '#e2603f' if abs(c.x) < 0.05 else '#2f7f96' if c.y < -0.55 else None); L['sb_fin'] = Look('#2f6f86', 0.3)
L['bh_a'] = wood('#e8b542', drop=lambda c, n: n.y > 0.5 and c.y < 0 or n.y < -0.5 and c.y > 0 or abs(n.z) > 0.9 or abs(c.x) < 0.96 and abs(n.x) > 0.5); L['bh_b'] = wood('#f6f0e2', drop=L['bh_a'].drop); L['bh_trim'] = wood('#fbf8f0', drop=noback); L['bh_door'] = wood('#3f86a8', drop=front); L['bh_port'] = lit(0.5); L['bh_roof'] = Look('#ad5a43', 0.6, 0.15, layer='metal'); L['bh_deck'] = wood('#b9966c', layer='wood', drop=nobottom)

def paint_faces(o, hex_, rough, metal=0.0, glow=0.0, layer='none', angle=38): return finish(o, hex_, rough, metal, glow, layer, angle)
def mesh(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def shell(W, H, Dp, ribs, at, turn, seg=2, rows=7):
    """부채조개 하나: 뒤쪽 바닥의 경첩에서 부챗살 골이 퍼져 올라와 앞으로 활짝 벌어진다. 앞은 유리벽."""
    U = ribs * seg; a = math.radians(turn); ca, sa = math.cos(a), math.sin(a)
    def point(u, v, shrink=0.0):
        g = abs(((u * 0.5 + 0.5) * ribs) % 1.0 - 0.5) * 2  # 골(1)과 마루(0)
        lift = 1 - shrink - 0.075 * g ** 1.5 * v; rim = v + (0.045 * (1 - g) if v > 0.99 else 0)
        w = W / 2 * (0.10 + 0.90 * rim ** 0.62) * lift; h = H * (math.sin(math.pi / 2 * min(1, rim)) ** 0.62) * lift
        x = w * math.sin(u * math.pi / 2); z = h * max(0.0, math.cos(u * math.pi / 2)) ** 0.62; y = Dp * (0.5 - rim) - 0.16 * H * v ** 2 * math.cos(u * math.pi / 2)
        return (at[0] + x * ca - y * sa, at[1] + x * sa + y * ca, at[2] + z)
    us = [-1 + 2 * i / U for i in range(U + 1)]; vs = [((k / rows) ** 1.15) for k in range(rows + 1)]
    V, F = [], []
    def sheet(rowsv, shrink, flip):
        ids = []
        for v in rowsv:
            line = []
            for u in us: V.append(point(u, v, shrink)); line.append(len(V) - 1)
            ids.append(line)
        for A, B in zip(ids, ids[1:]):
            for i in range(U): q = (A[i], A[i + 1], B[i + 1], B[i]); F.append(q if flip else q[::-1])
        return ids
    outer = sheet(vs, 0.0, False); inner = sheet([0.62, 1.0], 0.045, True)
    for i in range(U): F.append((outer[-1][i + 1], outer[-1][i], inner[-1][i], inner[-1][i + 1]))
    o = mesh('shell', V, F); weld_keep(o); paint_faces(o, '#f6f3ea', 0.28, 0, 0.05, 'none', 20)
    # 유리벽: 안쪽으로 물러난 부채꼴 판
    gv = 0.80; top = [point(u, gv, 0.05) for u in us[::1]]; base = [(p[0], p[1], at[2]) for p in top]; GV = base + top; m = len(top); GF = [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)]
    g = mesh('glass', GV, GF); paint_faces(g, '#ffcf8c', 0.15, 0, 0.42, 'none', 10); parts = [o, g]
    fwd = Vector((sa, -ca, 0)); 
    bars, BF = [], []
    for i in range(1, m - 1, 1):
        p = Vector(top[i]) + fwd * 0.05; r = Vector((ca, sa, 0)) * 0.05; k = len(bars); bars += [tuple(Vector((p.x, p.y, at[2])) - r), tuple(Vector((p.x, p.y, at[2])) + r), tuple(p + r), tuple(p - r)]; BF.append((k, k + 1, k + 2, k + 3))
    for h in (0.28, 0.56):
        for i in range(m - 1):
            z0, z1 = at[2] + H * h - 0.05, at[2] + H * h + 0.05
            if min(top[i][2], top[i + 1][2]) < z1: continue
            k = len(bars); a0, a1 = Vector(top[i]) + fwd * 0.05, Vector(top[i + 1]) + fwd * 0.05; bars += [(a0.x, a0.y, z0), (a1.x, a1.y, z0), (a1.x, a1.y, z1), (a0.x, a0.y, z1)]; BF.append((k, k + 1, k + 2, k + 3))
    b = mesh('bars', bars, BF); paint_faces(b, '#7a5a44', 0.4, 0.4); parts.append(b)
    return parts
def weld_keep(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.update()
def recolor(o, name, pairs):
    c = o.copy(); c.data = o.data.copy(); c.name = name; bpy.context.collection.objects.link(c)
    for d in c.data.attributes['rgb'].data:
        for a, b in pairs:
            if max(abs(x - y) for x, y in zip(d.vector, srgb(a))) < 0.004: d.vector = srgb(b); break
    return c
def more(G, L):
    parts = []
    for W, H, Dp, ribs, at, turn in ((15.0, 13.0, 9.5, 9, (0, 0.6, 3.0), 0), (10.5, 8.8, 7.0, 7, (-8.0, 1.2, 3.0), -32), (10.5, 8.8, 7.0, 7, (8.0, 1.2, 3.0), 32), (7.0, 5.6, 5.0, 5, (-12.0, 4.4, 3.0), -64), (7.0, 5.6, 5.0, 5, (12.0, 4.4, 3.0), 64), (11.0, 8.2, 6.0, 7, (0, 5.6, 3.0), 180)): parts += shell(W, H, Dp, ribs, at, turn)
    G['shell_hall'] = join([G['shell_hall']] + parts, 'shell_hall')
    G['beach_hut_b'] = recolor(G['beach_hut'], 'beach_hut_b', (('#e8b542', '#e07f86'), ('#3f86a8', '#f0c25a'), ('#ad5a43', '#5f8a94')))
    G['beach_hut_c'] = recolor(G['beach_hut'], 'beach_hut_c', (('#e8b542', '#5fa9a4'), ('#3f86a8', '#d9604a'), ('#ad5a43', '#7a6a5c')))
ship(L, {'shell-hall': 1.5, 'arch-bridge': 1.2, 'tennis-court': 0.4, 'surfboard': 0.1, '*': 0.4}, extra=more)
