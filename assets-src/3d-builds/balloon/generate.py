"""열기구: 3D Builds(Partdown) 부품을 쓰는 생성기. 단위 mm, 앞이 -Y, 위가 +Z, 원점은 바구니 바닥 가운데. 사용법: python3 generate.py <root>"""
import json, sys, os, glob, math
P = sys.argv[1] + '/project/'; os.makedirs(P, exist_ok=True)
for f in glob.glob(P + '*.part.txt') + glob.glob(P + '*.asm.txt'): os.remove(f)
def w(name, text): open(P + name + '.txt', 'w').write(text)
def part(name, title, color, material, made, body):
    w(name + '.part', f'partdown 3\npart "{title}" {{\n  material {material}\n  color "{color}"\n  made by {made}\n{body}\n  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}}\n')
def pts(ps): return '[' + ', '.join('[' + ', '.join(f'{v:.2f} mm' for v in p) + ']' for p in ps) + ']'
def vec(v): return '[' + ', '.join(f'{x:.10f}' for x in v) + ']'
def rod(name, a, b, sect):
    a = [round(v, 2) for v in a]; b = [round(v, 2) for v in b]; d = [q - p for p, q in zip(a, b)]; n = math.sqrt(sum(v * v for v in d)); d = [v / n for v in d]
    s = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0); k = sum(p * q for p, q in zip(d, s)); x = [u - k * v for u, v in zip(s, d)]; q = math.sqrt(sum(v * v for v in x)); x = [v / q for v in x]
    return f'''  frame {name}_at = place(origin: {pts([a])[1:-1]}, z: {vec(d)}, x: {vec(x)})
  sketch {name}_plan on {name}_at {{ o = {sect} }}
  {name} = extrude({name}_plan, {n:.1f} mm)
'''
NYLON = '"Ripstop nylon" (density: 1150 kg/m3)'; WILLOW = '"Woven willow" (density: 420 kg/m3)'; LEATHER = '"Leather" (density: 900 kg/m3)'; STEEL = '"304 stainless"'
# ---- 풍선: 옆모습(반지름, 높이). 가장 넓은 곳이 지름 13 m, 꼭대기 18 m ----
PROF = [(1150, 3500), (1720, 4300), (2560, 5400), (3560, 6700), (4640, 8100), (5620, 9600), (6260, 11100), (6500, 12500), (6330, 13900), (5700, 15300), (4550, 16550), (2900, 17500), (1350, 17900)]
GORES = 24
def catmull(ps, n):
    out = []
    for i in range(len(ps) - 1):
        p0, p1, p2, p3 = ps[max(0, i - 1)], ps[i], ps[i + 1], ps[min(len(ps) - 1, i + 2)]
        for k in range(n):
            t = k / n; out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    return out + [ps[-1]]
half = math.pi / GORES
part('gore', 'One balloon gore', '#e8794a', NYLON, 'sew', f'''
  // One of the {GORES} long cloth panels. It bellies out between its two seams, most where the balloon is widest.
  let seams = {'[' + ', '.join(pts([(r * math.sin(a) * (1 + 0.0), -r * math.cos(a) * 1.0, z) if abs(u) == 1 else ((r + bulge) * math.sin(a), -(r + bulge) * math.cos(a), z) for u in (-1, -.5, 0, .5, 1) for a, bulge in [(u * half, (1 - u * u) * .052 * r)]]) for r, z in PROF) + ']'}
  panel = skin(seams, thick: 12 mm, side: inside)''')
part('crown', 'Crown cap of the balloon', '#27395f', NYLON, 'sew', f'''
  // The parachute vent that closes the top. Its rim tucks the cloth panels' ends inside.
  sketch half on xz {{ cap = polygon({pts([(0, 18010), (500, 17996), (1000, 17966), (1480, 17904), (1700, 17850), (1690, 17755), (0, 17940)])}) }}
  cap = revolve(half, axis: y)''')
part('skirt', 'Scoop below the mouth', '#1f2f52', NYLON, 'sew', f'''
  // The fire-proof skirt round the mouth.
  sketch a on xy(2960 mm) {{ o = ngon(24, across: 1960 mm) }}
  sketch b on xy(3560 mm) {{ o = ngon(24, across: 2310 mm) }}
  sketch c on xy(2960 mm) {{ o = ngon(24, across: 1930 mm) }}
  sketch d on xy(3560 mm) {{ o = ngon(24, across: 2280 mm) }}
  cone = loft([a, b])
  mouth = cut(loft: [c, d])''')

# ---- 바구니 1.9 x 1.5 x 1.15 ----
W, D, HT = 1900, 1500, 1150
def box(gx, c, n=4):
    """모서리를 n번 꺾어 둥글린 네모. 꼭짓점 수를 정해 두어 면이 늘지 않게 한다."""
    hx, hy = W / 2 - gx - c, D / 2 - gx - c
    return 'polygon(' + pts([(sx * hx + c * math.cos(math.radians(a0 + 90 * k / n)), sy * hy + c * math.sin(math.radians(a0 + 90 * k / n))) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for k in range(n + 1)]) + ')'
rows = 9; z0, z1 = 70, HT - 60; step = (z1 - z0) / rows
prof = [(0, z0)]
body = '  // Nine woven courses, each swelling a little, round a rounded box.\n'
for k in range(rows):
    za, zb = z0 + k * step, z0 + (k + 1) * step; t = lambda z: 40 - 32 * (z / HT)      # 위로 갈수록 살짝 벌어진다
    body += f'''  sketch a{k} on xy({za:.1f} mm) {{ o = {box(t(za) + 10, 200)} }}
  sketch b{k} on xy({(za + zb) / 2:.1f} mm) {{ o = {box(t((za + zb) / 2) - 8, 212)} }}
  sketch c{k} on xy({zb:.1f} mm) {{ o = {box(t(zb) + 10, 200)} }}
  low_{k} = loft([a{k}, b{k}])
  high_{k} = loft([b{k}, c{k}])
'''
part('basket', 'Woven basket wall', '#b98a52', WILLOW, '"weaving"', body + f'''  // The open inside.
  sketch hole on xy({HT} mm) {{ o = {box(95, 130)} }}
  inside = cut(hole, depth: {HT - 75} mm)''')
part('basket_floor', 'Basket floor and skids', '#8d6b45', '"Plywood" (density: 650 kg/m3)', 'cnc_router', f'''
  sketch floor_plan on xy(45 mm) {{ o = {box(48, 190)} }}
  floor = extrude(floor_plan, 35 mm)
  sketch skids_plan on xy {{ o = repeat(rect(110 mm, 1380 mm), at: row(from: [-620 mm, 0], to: [620 mm, 0], count: 3)) }}
  skids = extrude(skids_plan, 50 mm)''')
part('rim', 'Padded leather rim', '#6d3f28', LEATHER, 'sew', f'''
  // A soft roll round the top edge, and a leather band round the foot.
  sketch r0 on xy({HT - 75} mm) {{ o = {box(-8, 215)} }}
  sketch r1 on xy({HT - 35} mm) {{ o = {box(-30, 235)} }}
  sketch r2 on xy({HT - 5} mm) {{ o = {box(-22, 225)} }}
  sketch r3 on xy({HT + 12} mm) {{ o = {box(12, 195)} }}
  low = loft([r0, r1])
  mid = loft([r1, r2])
  top = loft([r2, r3])
  sketch hole on xy({HT + 100} mm) {{ o = {box(108, 120)} }}
  inside = cut(hole, depth: 400 mm)
  sketch foot_plan on xy(40 mm) {{ o = {box(28, 214)} - {box(60, 190)} }}
  foot = extrude(foot_plan, 95 mm)''')
part('straps', 'Leather corner straps and step holes', '#6d3f28', LEATHER, 'cut then sew', f'''
  // Two straps down the front and the back, and two on each side.
  sketch front_plan on xz({D / 2 - 60} mm) {{ o = repeat(rect(74 mm, {HT - 120} mm, center: [0, {HT / 2} mm]), at: [[-520 mm, 0], [520 mm, 0]]) }}
  front = extrude(front_plan, 74 mm)
  back = mirror(front, across: xz)
  sketch side_plan on yz({W / 2 - 60} mm) {{ o = repeat(rect(74 mm, {HT - 120} mm, center: [0, {HT / 2} mm]), at: [[-330 mm, 0], [330 mm, 0]]) }}
  side = extrude(side_plan, 74 mm)
  other = mirror(side, across: yz)''')
part('ropes', 'Rope handles inside', '#dcc79a', '"Hemp" (density: 900 kg/m3)', '"splicing"', ''.join(f'''  handle_{i} = tube(along: [[{x - 110} mm, {s * 640} mm, 900 mm], [{x - 70} mm, {s * 590} mm, 800 mm], [{x + 70} mm, {s * 590} mm, 800 mm], [{x + 110} mm, {s * 640} mm, 900 mm]], d: 26 mm, bend: 0)
''' for i, (x, s) in enumerate([(-420, -1), (420, -1), (-420, 1), (420, 1)])))
# ---- 버너 틀 ----
cx, cy, tx, ty, TOP = 790, 590, 430, 330, 2280
frame = ''.join(rod(f'post_{i}', (sx * cx, sy * cy, HT - 40), (sx * tx, sy * ty, TOP), 'ngon(8, across: 58 mm)') for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]))
part('posts', 'Leather-wrapped burner posts', '#7a4a30', LEATHER, 'sew', '  // Four padded poles that lean in from the corners to the burner frame.\n' + frame)
part('burner', 'Burner and its frame', '#c9ccd0', STEEL, 'bend then weld', f'''
  // A square frame on the four posts, with two burner cans and their coils in the middle.
  sketch ring_plan on xy({TOP - 25} mm) {{ o = rect({2 * tx + 70} mm, {2 * ty + 70} mm) - rect({2 * tx - 30} mm, {2 * ty - 30} mm) + rect({2 * tx} mm, 46 mm) }}
  ring = extrude(ring_plan, 50 mm)
  sketch cans_plan on xy({TOP - 130} mm) {{ o = repeat(ngon(9, across: 230 mm), at: [[-150 mm, 0], [150 mm, 0]]) }}
  cans = extrude(cans_plan, 240 mm)
  sketch lips_plan on xy({TOP + 90} mm) {{ o = repeat(ngon(9, across: 262 mm) - ngon(9, across: 206 mm), at: [[-150 mm, 0], [150 mm, 0]]) }}
  lips = extrude(lips_plan, 70 mm)
  sketch coil_plan on xy({TOP + 10} mm) {{ o = repeat(ngon(9, across: 268 mm), at: [[-150 mm, 0], [150 mm, 0]]) }}
  coil = extrude(coil_plan, 34 mm)
  more = repeat(coil, count: 2, by: [0, 0, -62 mm])''')
cables = ''
for i in range(8):
    a = math.radians(22.5 + 45 * i); top = (1120 * math.cos(a), 1120 * math.sin(a), 3560); q = (math.copysign(tx, top[0]), math.copysign(ty, top[1]), TOP + 10)
    cables += rod(f'cable_{i}', q, top, 'ngon(4, across: 16 mm)')
part('cables', 'Flying wires', '#4a4d52', STEEL, '"wire rope"', '  // Eight wires from the burner frame up to the balloon mouth.\n' + cables)
part('flame', 'Burner flame', '#ffb45a', '"Fire" (density: 1 kg/m3)', '"burning"', f'''
  // A soft drop of fire over the burner, narrow at the foot and drawn to a point.
  sketch f0 on xy({TOP + 150} mm) {{ o = ngon(10, across: 150 mm) }}
  sketch f1 on xy({TOP + 330} mm) {{ o = ngon(10, across: 260 mm) }}
  sketch f2 on xy({TOP + 560} mm) {{ o = ngon(10, across: 270 mm) }}
  sketch f3 on xy({TOP + 900} mm) {{ o = ngon(10, across: 150 mm) }}
  sketch f4 on xy({TOP + 1240} mm) {{ o = ngon(10, across: 20 mm) }}
  a = loft([f0, f1])
  b = loft([f1, f2])
  c = loft([f2, f3])
  d = loft([f3, f4])''')
single = 'gore crown skirt basket basket_floor rim straps ropes posts burner cables flame'.split()
asm = 'partdown 3\nassembly "Sunrise hot-air balloon" {\n' + ''.join(f'  use {n} = part("{n}.part"' + (f', copies: {GORES}' if n == 'gore' else '') + ')\n' for n in single) + '  frame ground = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n'
for n in single[1:]: asm += f'  joint {n}_joint = fixed(ground, {n}.base, same_way: true)\n'
for k in range(GORES):
    a = 2 * math.pi * k / GORES; asm += f'  frame gore_at_{k} = place(origin: [0, 0, 0], z: [0, 0, 1], x: {vec((math.cos(a), math.sin(a), 0))})\n  joint gore_joint_{k} = fixed(gore_at_{k}, gore[{k}].base, same_way: true)\n'
w('main.asm', asm + '}\n')
json.dump({"v": 1, "createdOnFiles": {"v": 1, "at": "2026-12-28T17:00:00Z"}, "title": "해돋이 열기구", "units": "engineering", "couldInjure": True, "risks": [], "suggest": []}, open(P + 'design.json', 'w'), ensure_ascii=False)
open(P + 'manifest.txt', 'w').write('{"kernel":3,"assets":1}')
