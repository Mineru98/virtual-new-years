"""종각, 범종, 당목: 3D Builds(Partdown) 부품을 쓰는 생성기. 단위 mm, 앞이 -Y, 위가 +Z. 사용법: python3 generate.py <root>
지붕은 처마가 곧은 상태로 설계한다. 네 귀의 들림(앙곡)과 안허리는 blender/belfry.py에서 한 번에 휜다."""
import json, sys, os, glob, math
P = sys.argv[1] + '/project/'; os.makedirs(P, exist_ok=True)
for f in glob.glob(P + '*.part.txt') + glob.glob(P + '*.asm.txt'): os.remove(f)
def w(name, text): open(P + name + '.txt', 'w').write(text)
def part(name, title, color, material, made, body):
    w(name + '.part', f'partdown 3\npart "{title}" {{\n  material {material}\n  color "{color}"\n  made by {made}\n{body}\n  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}}\n')
def pts(ps): return '[' + ', '.join('[' + ', '.join(f'{v:.2f} mm' for v in p) + ']' for p in ps) + ']'
def vec(v): return '[' + ', '.join(f'{x:.10f}' for x in v) + ']'
def unit(a, b):
    d = [q - p for p, q in zip(a, b)]; n = math.sqrt(sum(x * x for x in d)); return [x / n for x in d], n
STONE = '"Granite" (density: 2650 kg/m3)'; PINE = '"Korean pine" (density: 520 kg/m3)'; TILE = '"Fired clay" (density: 2000 kg/m3)'; BRONZE = '"Bronze" (density: 8700 kg/m3)'; IRON = '"Wrought iron" (density: 7700 kg/m3)'; ROPE = '"Hemp" (density: 900 kg/m3)'
E, ZE, H = 4450, 4600, 2350          # 처마까지 거리, 처마 높이, 지붕 오름
S = lambda v: ZE + H * (0.7 * (E - v) / E + 0.3 * ((E - v) / E) ** 2)   # 기와 면 높이
COL, MID = 2950, 1300                # 바깥 기둥 줄, 가운데 칸 기둥
N = 30; p = 2 * E / N                # 기와 줄 수, 간격

# ---- 기단 ----
part('footing', 'Stone footing courses', '#a59c8e', STONE, 'cast', f'''
  // The base course reaches 400 mm into the ground.
  sketch low_plan on xy(-400 mm) {{ o = rect(8720 mm, 8720 mm) }}
  low = extrude(low_plan, 530 mm)
  soft = chamfer(edges(low.top, low.sides), 40 mm)
  sketch core_plan on xy(100 mm) {{ o = rect(8380 mm, 8380 mm) }}
  core = extrude(core_plan, 640 mm)''')
part('blocks', 'Facing stones of one side', '#b4aa9a', STONE, 'cast', f'''
  // Seven dressed stones along one side of the platform, with open joints.
  sketch row_plan on xz(4180 mm) {{ stones = repeat(rect(1172 mm, 588 mm, center: [0, 425 mm]), at: row(from: [-3564 mm, 0], to: [3564 mm, 0], count: 7)) }}
  row = extrude(row_plan, 70 mm)
  soft = chamfer(edges(row.end), 16 mm)''')
part('coping', 'Coping stones of one side', '#c4bbab', STONE, 'cast', f'''
  sketch slab_plan on xy(720 mm) {{ slabs = repeat(rect(1440 mm, 620 mm, center: [0, -4040 mm]), at: row(from: [-2908 mm, 0], to: [2908 mm, 0], count: 5)) }}
  slabs = extrude(slab_plan, 180 mm)
  soft = chamfer(edges(slabs.top), 22 mm)
  sketch corner_plan on xy(720 mm) {{ stone = rect(710 mm, 710 mm, center: [3995 mm, -3995 mm]) }}
  stone = extrude(corner_plan, 180 mm)
  soft_too = chamfer(edges(stone.top), 22 mm)''')
part('floor', 'Paving stones', '#b0a797', STONE, 'cast', f'''
  // Square pavers, and a round sunken basin under the bell that deepens its sound.
  sketch bed_plan on xy(700 mm) {{ o = rect(7600 mm, 7600 mm) - ngon(24, across: 1720 mm) }}
  bed = extrude(bed_plan, 180 mm)
  sketch paver_plan on xy(870 mm) {{
    all = repeat(rect(918 mm, 918 mm), at: grid(center: [0, 0], count: [8, 8], step: [932 mm, 932 mm]))
    hole = ngon(24, across: 1960 mm)
    pavers = all - hole
  }}
  pavers = extrude(paver_plan, 30 mm)
  sketch rim_plan on xy(860 mm) {{ rim = ngon(24, across: 1970 mm) - ngon(24, across: 1600 mm) }}
  rim = extrude(rim_plan, 62 mm)
  soft = chamfer(edges(rim.end), 18 mm)
  sketch basin_plan on xy(640 mm) {{ o = ngon(24, across: 1700 mm) }}
  basin = extrude(basin_plan, 40 mm)''')
part('stairs', 'Front steps', '#bbb1a1', STONE, 'cast', f'''
  sketch run on yz {{ steps = polygon({pts([(-4100, -400), (-4100, 720)] + [q for k in range(4) for q in ((-4350 - 310 * k - (310), 720 - 180 * k), (-4350 - 310 * k - 310, 540 - 180 * k))] + [(-4350 - 1240, -400)])}) }}
  steps = extrude(run, 2360 mm, both: true)''')
part('cheeks', 'Curved side stones of the steps', '#c4bbab', STONE, 'carve', f'''
  sketch side on yz(1180 mm) {{ cheek = path([-4300 mm, -400 mm], line([-4300 mm, 960 mm]), line([-4480 mm, 960 mm]), arc([-5480 mm, 330 mm], radius: 1700 mm, way: cw), arc([-5760 mm, 150 mm], radius: 260 mm, way: ccw), line([-5760 mm, -400 mm])) }}
  cheek = extrude(side, 270 mm)
  soft = chamfer(edges(cheek.end) + edges(cheek.start), 20 mm)
  other = mirror(cheek + soft, across: yz)''')

# ---- 기둥과 보 ----
part('column', 'Round column', '#8f3527', PINE, 'turn', f'''
  // A slightly swelling round post.
  sketch a on xy(1040 mm) {{ o = ngon(12, across: 344 mm) }}
  sketch b on xy(2050 mm) {{ o = ngon(12, across: 352 mm) }}
  sketch c on xy(3760 mm) {{ o = ngon(12, across: 304 mm) }}
  low = loft([a, b])
  high = loft([b, c])''')
part('base_stone', 'Column base stone', '#beb4a4', STONE, 'carve', f'''
  sketch q on xy(890 mm) {{ o = rect(560 mm, 560 mm) }}
  pad = extrude(q, 60 mm)
  sketch a on xy(940 mm) {{ o = ngon(12, across: 480 mm) }}
  sketch b on xy(1050 mm) {{ o = ngon(12, across: 400 mm) }}
  drum = loft([a, b])''')
bays = [(-COL, -MID), (-MID, MID), (MID, COL)]
arch = lambda x, s: f'polygon({pts([(x + s * 150, 3460), (x + s * 150, 3080), (x + s * 215, 3110), (x + s * 235, 3215), (x + s * 330, 3250), (x + s * 365, 3345), (x + s * 520, 3380), (x + s * 560, 3460)])})'
part('lintel', 'Lintel beams of one side', '#2f7a66', PINE, 'saw then carve', f'''
  // The upright tie beam between the columns.
  sketch tie_plan on xz({COL - 85} mm) {{ tie = rect({2 * COL + 420} mm, 300 mm, center: [0, 3600 mm]) }}
  tie = extrude(tie_plan, 170 mm)
  // Carved corner leaves under it.
  sketch leaf_plan on xz({COL - 35} mm) {{
    {(chr(10) + '    ').join(f'leaf_{i} = {arch(x, s)}' for i, (x, s) in enumerate([(-COL, 1), (-MID, -1), (-MID, 1), (MID, -1), (MID, 1), (COL, -1)]))}
  }}
  leaves = extrude(leaf_plan, 70 mm)''')
part('plate', 'Wide plate under the brackets', '#c4562f', PINE, 'saw', f'''
  sketch plate_plan on xz({COL - 170} mm) {{ plate = rect({2 * COL + 620} mm, 150 mm, center: [0, 3825 mm]) }}
  plate = extrude(plate_plan, 340 mm)''')
part('bell_beam', 'Bell beam', '#8f3527', PINE, 'saw', f'''
  // The heavy beam that carries the bell and the ropes, and two cross beams.
  sketch beam_plan on yz {{ beam = polygon([[-150 mm, 3790 mm], [-110 mm, 3740 mm], [110 mm, 3740 mm], [150 mm, 3790 mm], [150 mm, 4060 mm], [110 mm, 4110 mm], [-110 mm, 4110 mm], [-150 mm, 4060 mm]]) }}
  beam = extrude(beam_plan, {2 * COL + 100} mm, both: true)
  sketch cross_plan on xz {{ cross = repeat(rect(240 mm, 260 mm, center: [0, 4020 mm]), at: [[-{MID} mm, 0], [{MID} mm, 0]]) }}
  cross = extrude(cross_plan, {2 * COL + 60} mm, both: true)''')
G = 5; cell = 5700 / G
part('ceiling', 'Coffered ceiling', '#2f7a66', PINE, 'router', f'''
  // A panel with crossing ribs, and a painted flower boss in each square.
  sketch panel_plan on xy(4330 mm) {{ o = rect(5860 mm, 5860 mm) }}
  panel = extrude(panel_plan, 30 mm)
  sketch ribs_plan on xy(4235 mm) {{ ribs = repeat(rect(90 mm, 5860 mm), at: row(from: [{-cell * (G - 2) / 2:.1f} mm, 0], to: [{cell * (G - 2) / 2:.1f} mm, 0], count: {G - 1})) + repeat(rect(5860 mm, 90 mm), at: row(from: [0, {-cell * (G - 2) / 2:.1f} mm], to: [0, {cell * (G - 2) / 2:.1f} mm], count: {G - 1})) }}
  ribs = extrude(ribs_plan, 110 mm)''')
part('bosses', 'Painted flowers of the ceiling', '#e0a24a', PINE, 'router', f'''
  sketch f_plan on xy(4336 mm) {{ f = repeat(ngon(8, across: 700 mm), at: grid(center: [0, 0], count: [{G}, {G}], step: [{cell:.1f} mm, {cell:.1f} mm])) }}
  f = extrude(f_plan, 24 mm, down: true)
  sketch g_plan on xy(4312 mm) {{ g = repeat(ngon(6, across: 320 mm), at: grid(center: [0, 0], count: [{G}, {G}], step: [{cell:.1f} mm, {cell:.1f} mm])) }}
  g = extrude(g_plan, 16 mm, down: true)''')
part('hanger', 'Iron bell hanger', '#3a3a3a', IRON, 'forge', f'''
  // A strap round the beam, and the pin that the bell's loop hangs on.
  sketch strap_plan on yz {{ strap = rect(364 mm, 460 mm, center: [0, 3905 mm], corner: 30 mm) - rect(304 mm, 374 mm, center: [0, 3925 mm]) }}
  strap = extrude(strap_plan, 150 mm, both: true)
  sketch cheeks_plan on xz {{ cheeks = rect(34 mm, 190 mm, center: [-105 mm, 3590 mm]) + rect(34 mm, 190 mm, center: [105 mm, 3590 mm]) }}
  cheeks = extrude(cheeks_plan, 110 mm, both: true)
  frame pin_axis = place(origin: [0, 0, 3540 mm], z: [1, 0, 0], x: [0, 1, 0])
  sketch pin_section on pin_axis {{ o = ngon(8, across: 62 mm) }}
  pin = extrude(pin_section, 300 mm, both: true)''')

# ---- 공포: 앞으로 뻗는 살미와 좌우로 벌린 첨차를 세 단 쌓은 받침 ----
def beak(k):
    z = 110 + 180 * k; o = 250 + 215 * k
    return pts([(40, z), (40, z + 118), (-o, z + 118), (-o - 70, z + 104), (-o - 215, z + 168), (-o - 170, z + 88), (-o - 60, z + 16), (-o + 40, z)])
def arm(k, L): z = 110 + 180 * k; return f'polygon({pts([(-L / 2, z + 62), (-L / 2 + 42, z + 16), (-L / 2 + 110, z), (L / 2 - 110, z), (L / 2 - 42, z + 16), (L / 2, z + 62), (L / 2, z + 118), (-L / 2, z + 118)])})'
arms = [(0, 0, 620), (1, 0, 790), (1, 215, 600), (2, 430, 640)]
part('bracket', 'Eave bracket set', '#2f7a66', PINE, 'saw then carve', f'''
  // The bearing block, tapering down to the plate.
  sketch d0 on xy {{ o = rect(230 mm, 230 mm) }}
  sketch d1 on xy(50 mm) {{ o = rect(320 mm, 320 mm) }}
  dish = loft([d0, d1])
  sketch d2 on xy(50 mm) {{ o = rect(320 mm, 320 mm) }}
  block = extrude(d2, 62 mm)
  // Three arms that reach out one above the other, each with an upturned tip.
''' + ''.join(f'''  sketch reach_{k}_plan on yz {{ o = polygon({beak(k)}) }}
  reach_{k} = extrude(reach_{k}_plan, 92 mm, both: true)
''' for k in range(3)) + '  // Arms that spread along the wall, with small bearing blocks on their ends.\n' + ''.join(f'''  sketch spread_{i}_plan on xz({y - 42} mm) {{ o = {arm(k, L)} }}
  spread_{i} = extrude(spread_{i}_plan, 84 mm)
  sketch rest_{i}_plan on xy({110 + 180 * k + 112} mm) {{ o = repeat(rect(120 mm, 120 mm), at: [[{-L / 2 + 62} mm, {-y} mm], [{L / 2 - 62} mm, {-y} mm]]) }}
  rest_{i} = extrude(rest_{i}_plan, 70 mm)
''' for i, (k, y, L) in enumerate(arms)))
part('bracket_corner', 'Diagonal arms of the corner bracket', '#2f7a66', PINE, 'saw then carve', '''
  // Only the arms that reach out along the diagonal, longer than the others.
''' + '\n'.join(f'''  sketch reach_{k}_plan on yz {{ o = polygon({pts([(y * 1.38 if y < 0 else y, z) for y, z in [(40, 110 + 180 * k), (40, 228 + 180 * k), (-250 - 215 * k, 228 + 180 * k), (-320 - 215 * k, 214 + 180 * k), (-465 - 215 * k, 278 + 180 * k), (-420 - 215 * k, 198 + 180 * k), (-310 - 215 * k, 126 + 180 * k), (-210 - 215 * k, 110 + 180 * k)]])}) }}
  reach_{k} = extrude(reach_{k}_plan, 100 mm, both: true)''' for k in range(3)))
part('frieze', 'Plaster panel behind the brackets', '#d8c49c', '"Lime plaster" (density: 1700 kg/m3)', '"plastering"', f'''
  sketch wall_plan on xz({COL - 70} mm) {{ wall = rect({2 * COL - 40} mm, 760 mm, center: [0, 4270 mm]) }}
  wall = extrude(wall_plan, 40 mm)''')
part('purlin', 'Outer purlin', '#c4562f', PINE, 'saw', f'''
  // The beam on the brackets' tips that carries the rafters.
  sketch purlin_plan on yz {{ o = polygon([[{-COL - 430 - 85} mm, 4548 mm], [{-COL - 430 + 85} mm, 4548 mm], [{-COL - 430 + 85} mm, 4760 mm], [{-COL - 430 - 85} mm, 4730 mm]]) }}
  purlin = extrude(purlin_plan, {2 * (COL + 520)} mm, both: true)''')

# ---- 서까래, 부연, 처마 널 ----
def ray(k):   # 귀퉁이에서 부채처럼 펴지는 서까래(선자연)의 안쪽 점과 바깥 방향
    a = (2640 + k * 105, 2760 + k * 125); c = (2819 + k * 272, 4385); u = (3950 - a[1]) / (c[1] - a[1]); return a, (a[0] + (c[0] - a[0]) * u, 3950)
lines = [((p * (i + .5), 2700), (p * (i + .5), 3950)) for i in range(9)] + [ray(k) for k in range(6)]
def stick(name, a, b, off, sect):
    A = (a[0], -a[1], S(a[1]) + off); B = (b[0], -b[1], S(b[1]) + off); d, n = unit(A, B)
    x = (-d[1], d[0], 0); q = math.hypot(*x); x = [v / q for v in x]
    return f'''  frame {name}_at = place(origin: {pts([A])[1:-1]}, z: {vec(d)}, x: {vec(x)})
  sketch {name}_plan on {name}_at {{ o = {sect} }}
  {name} = extrude({name}_plan, {n:.1f} mm)
'''
at = lambda a, b, v: (a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]), v)
raft = ''.join(stick(f'r{i}', a, b, -258, 'ngon(6, across: 104 mm)') for i, (a, b) in enumerate(lines))
part('rafters', 'Round rafters of one side', '#3c7f6d', PINE, 'turn then saw', '  // Parallel in the middle, spreading like a fan toward the corner.\n' + raft + f'  others = mirror({" + ".join(f"r{i}" for i in range(len(lines)))}, across: yz)')
fly = ''.join(stick(f'f{i}', at(a, b, 3620), at(a, b, 4385), -143, 'rect(78 mm, 92 mm)') for i, (a, b) in enumerate(lines))
part('fliers', 'Square flying rafters of one side', '#3c7f6d', PINE, 'saw', '  // The second, outer layer of the eave.\n' + fly + f'  others = mirror({" + ".join(f"f{i}" for i in range(len(lines)))}, across: yz)')
def sheet(name, title, color, v0, v1, top, thick, face):
    q = [v0, (v0 + v1) / 2, v1]
    part(name, title, color, PINE, 'saw', f'''
  sketch side on yz {{ o = polygon({pts([(-v, S(v) + top) for v in q] + [(-v, S(v) + top - thick) for v in reversed(q)])}) }}
  board = extrude(side, 9400 mm, both: true)
  // Mitred at the hips.
  sketch miter on xy(8000 mm) {{ o = polygon([[0, 0], [{E + 100} mm, -{E + 100} mm], [-{E + 100} mm, -{E + 100} mm]]) }}
  trimmed = cut(miter, outside: true)''')
sheet('soffit_in', 'Boards over the round rafters', '#8f3b2a', 2700, 3985, -196, 16, 0)
sheet('soffit_out', 'Boards over the flying rafters', '#8f3b2a', 3930, 4430, -82, 16, 0)
def fascia(name, title, color, v, z0, z1, t):
    part(name, title, color, PINE, 'saw', f'''
  sketch side on yz {{ o = polygon({pts([(-v, S(v) + z0), (-v, S(v) + z1), (-v + t, S(v) + z1), (-v + t, S(v) + z0)])}) }}
  board = extrude(side, 9400 mm, both: true)
  sketch miter on xy(8000 mm) {{ o = polygon([[0, 0], [{E + 100} mm, -{E + 100} mm], [-{E + 100} mm, -{E + 100} mm]]) }}
  trimmed = cut(miter, outside: true)''')
fascia('edge_in', 'Eave board on the round rafters', '#c9592f', 3990, -212, -96, 60)
fascia('edge_out', 'Eave board under the tiles', '#c9592f', 4425, -100, -26, 50)
hip = lambda v, off: (v, -v, S(v) + off)
part('hip_beam', 'Corner hip beam', '#3c7f6d', PINE, 'saw then carve', f'''
  // The heavy diagonal rafter in the corner, its nose cut back in a curve.
  frame diagonal = place(origin: [0, 0, 0], z: [{-math.sqrt(.5):.7f}, {-math.sqrt(.5):.7f}, 0], x: [{math.sqrt(.5):.7f}, {-math.sqrt(.5):.7f}, 0])
  sketch side on diagonal {{ o = polygon({pts([(math.sqrt(2) * v, S(v) + o) for v, o in ((2600, -110), (3300, -110), (4000, -100), (4420, -95), (4400, -190), (4280, -250), (4190, -340), (4030, -390), (3300, -400), (2600, -400))])}) }}
  beam = extrude(side, 170 mm, both: true)''')

# ---- 기와 ----
stations = [4450, 3750, 2800, 1500, 0]
def corrugated(stop):
    c0 = [(i + .5) * p for i in range(-N // 2, N // 2)]; q = []
    for c in c0: q += [(c - 75, 4), (c - 56, 56), (c, 80), (c + 56, 56), (c + 75, 4), (c + p / 2, -18)]
    return q[:-1] + [(c0[-1] + 75, -52), (c0[0] - 75, -52)]
def tiles(name, title, last, plan):
    vs = [v for v in stations if v > last] + [last]; path = [(0, -v, round(S(v), 2)) for v in vs]; d, _ = unit(path[0], path[1])
    part(name, title, '#4a4d50', TILE, 'mold as "Fired roof tile"', f'''
  // Rows of round cover tiles with hollow channels between them, following the slope from the eave up.
  frame eave = place(origin: {pts([path[0]])[1:-1]}, z: {vec(d)}, x: [-1, 0, 0])
  sketch section on eave {{ rows = polygon({pts(corrugated(0))}) }}
  slope = sweep(section, along: {pts(path)}, bend: 0)
  // Trimmed where it meets its neighbours at the hips.
  sketch plan on xy(9000 mm) {{ o = polygon({pts(plan)}) }}
  trimmed = cut(plan, outside: true)''')
XG = 2600   # 합각 바깥
tiles('tiles_front', 'Roof tiles, front and back slope', 0, [(-4700, -4700), (4700, -4700), (XG, -XG), (XG, 0), (-XG, 0), (-XG, -XG)])
tiles('tiles_side', 'Roof tiles, side slope', 2300, [(-4700, -4700), (4700, -4700), (2340, -2340), (-2340, -2340)])
part('makse', 'Eave end tiles of one side', '#53565a', TILE, 'mold as "Fired roof tile"', f'''
  // A round end tile on each row, and a curved drip tile between each two.
  sketch disc_plan on xz({E - 25} mm) {{ discs = repeat(ngon(8, across: 158 mm, turn: 22.5 deg), at: row(from: [{-E + p / 2:.2f} mm, {S(E) + 4:.1f} mm], to: [{E - p / 2:.2f} mm, {S(E) + 4:.1f} mm], count: {N})) }}
  discs = extrude(disc_plan, 60 mm)
  sketch drip_plan on xz({E - 20} mm) {{ drips = repeat(polygon([[-68 mm, -4 mm], [-54 mm, -66 mm], [0, -100 mm], [54 mm, -66 mm], [68 mm, -4 mm], [0, -18 mm]]), at: row(from: [{-E + p:.2f} mm, {S(E):.1f} mm], to: [{E - p:.2f} mm, {S(E):.1f} mm], count: {N - 1})) }}
  drips = extrude(drip_plan, 34 mm)''')
def ridge_section(b, h, layers):
    """마루: 켜켜이 쌓은 적새와 맨 위의 둥근 수키와. 바닥 폭 b, 높이 h."""
    q = [(b / 2 + 20, -60), (b / 2 + 20, 20)]; z = 20; step = (h - 20 - 70) / layers
    for k in range(layers): q += [(b / 2 - 14, z), (b / 2 - 14, z + step * .3), (b / 2 + 6 - k * 5, z + step * .3), (b / 2 + 6 - k * 5, z + step)]; z += step
    q += [(66, z), (50, z + 46), (0, z + 70)]
    return q + [(-x, y) for x, y in reversed(q[:-1])]
def ridge(name, title, path, b, h, layers, extra=''):
    path = [tuple(round(c, 2) for c in q) for q in path]; d, _ = unit(path[0], path[1]); x = (d[1], -d[0], 0); q = math.hypot(*x); x = [v / q for v in x]
    # 단면의 위쪽이 하늘을 보게 x를 고른다.
    up = d[0] * x[1] - d[1] * x[0]
    if up < 0: x = [-v for v in x]
    part(name, title, '#4a4d50', TILE, 'mold as "Fired roof tile"', f'''
  frame start_at = place(origin: {pts([path[0]])[1:-1]}, z: {vec(d)}, x: {vec(x)})
  sketch section on start_at {{ o = polygon({pts(ridge_section(b, h, layers))}) }}
  ridge = sweep(section, along: {pts(path)}, bend: 0){extra}''')
top = S(0)
crest = [(x, 0, top - 30 + 150 * (abs(x) / 2600) ** 2.2) for x in (-2620, -1900, -1100, 0, 1100, 1900, 2620)]
ridge('ridge_main', 'Main ridge', crest, 300, 430, 5)
ridge('ridge_down', 'Descending ridge', [(2510, -v, S(v) + 20) for v in (120, 900, 1800, 2560)], 210, 280, 3)
ridge('ridge_hip', 'Corner ridge', [hip(v, 20) for v in (2480, 3200, 3900, 4400)], 200, 250, 3)
part('end_horn', 'Ridge end ornament', '#4a4d50', TILE, 'mold as "Fired roof tile"', f'''
  // A plain fin that curls up at each end of the main ridge.
  sketch side on xz {{ fin = path([2180 mm, {top + 60} mm], line([2700 mm, {top + 60} mm]), arc([2760 mm, {top + 860} mm], radius: 700 mm, way: ccw), arc([2600 mm, {top + 760} mm], radius: 200 mm, way: ccw), arc([2180 mm, {top + 470} mm], radius: 520 mm, way: cw)) }}
  fin = extrude(side, 230 mm, both: true)
  soft = chamfer(edges(fin.start) + edges(fin.end), 45 mm)
  sketch eye_plan on xz(100 mm) {{ boss = ngon(8, across: 170 mm, center: [2520 mm, {top + 400} mm]) }}''' .replace(f'\n  sketch eye_plan on xz(100 mm) {{ boss = ngon(8, across: 170 mm, center: [2520 mm, {top + 400} mm]) }}', ''))
part('end_tile', 'Ridge end tile', '#53565a', TILE, 'mold as "Fired roof tile"', f'''
  // The upright face tile that closes a sloping ridge. It stands on its foot, facing -Y.
  sketch face_plan on xz {{ face = path([-105 mm, -60 mm], line([105 mm, -60 mm]), line([118 mm, 170 mm]), arc([-118 mm, 170 mm], through: [0, 300 mm])) }}
  face = extrude(face_plan, 60 mm)
  soft = chamfer(edges(face.end), 24 mm)''')

# ---- 합각 ----
gz = lambda v: S(v)
part('gable', 'Gable planks', '#8f3527', PINE, 'saw', f'''
  // The upright triangle at each end of the roof, in planks.
  sketch wall_plan on yz(2350 mm) {{ wall = polygon({pts([(-2420, S(2350) - 120)] + [(-v, S(v) - 60) for v in (2420, 1800, 900, 0)] + [(v, S(v) - 60) for v in (900, 1800, 2420)] + [(2420, S(2350) - 120)])}) }}
  wall = extrude(wall_plan, 40 mm)
  sketch line_plan on yz(2390 mm) {{ battens = repeat(rect(34 mm, 1600 mm, center: [0, 6150 mm]), at: row(from: [-1500 mm, 0], to: [1500 mm, 0], count: 11)) & polygon({pts([(-2300, S(2350) - 100)] + [(-v, S(v) - 90) for v in (2300, 1800, 900, 0)] + [(v, S(v) - 90) for v in (900, 1800, 2300)] + [(2300, S(2350) - 100)])}) }}
  battens = extrude(line_plan, 26 mm)''')
bv = [2700, 1800, 900, 0]
part('bargeboard', 'Gable edge boards', '#2f7a66', PINE, 'saw', f'''
  // The broad boards that follow the roof's curve at the gable, and a hanging leaf at the peak.
  sketch board_plan on yz(2560 mm) {{ board = polygon({pts([(-v, S(v) - 40) for v in bv] + [(v, S(v) - 40) for v in reversed(bv[:-1])] + [(v, S(v) - 290 - (40 if v == 0 else 0)) for v in bv] + [(-v, S(v) - 290) for v in reversed(bv[:-1])])}) }}
  board = extrude(board_plan, 50 mm)
  sketch leaf_plan on yz(2600 mm) {{ leaf = polygon([[-150 mm, {top - 240} mm], [-190 mm, {top - 420} mm], [-90 mm, {top - 520} mm], [0, {top - 690} mm], [90 mm, {top - 520} mm], [190 mm, {top - 420} mm], [150 mm, {top - 240} mm]]) }}
  leaf = extrude(leaf_plan, 40 mm)''')

# ---- 범종 (매단 점이 원점, z가 아래로 음수) ----
R = [(-335, 500), (-372, 545), (-530, 588), (-1000, 676), (-1370, 716), (-1800, 746), (-2030, 748), (-2200, 734)]
def rad(z):
    for (z0, r0), (z1, r1) in zip(R, R[1:]):
        if z1 <= z <= z0: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
inner = [(-2200, 660), (-2030, 668), (-1370, 640), (-1000, 604), (-560, 520), (-470, 400)]
body = '  // A tall Korean bell: narrow at the shoulder, full below the middle, drawn in a little at the mouth.\n'
for i, (z, r) in enumerate(R): body += f'  sketch o{i} on xy({z} mm) {{ o = ngon(40, across: {2 * r} mm) }}\n'
for i in range(len(R) - 1): body += f'  wall_{i} = loft([o{i + 1}, o{i}])\n'
body += '  // Raised bands at the shoulder and the mouth, and two cords.\n'
for i, (z0, z1, t) in enumerate([(-385, -515, 14), (-2035, -2185, 14), (-1381, -1403, 9), (-1949, -1971, 9)]):
    body += f'  sketch b{i}_low on xy({z1} mm) {{ o = ngon(40, across: {2 * (rad(z1) + t):.1f} mm) }}\n  sketch b{i}_high on xy({z0} mm) {{ o = ngon(40, across: {2 * (rad(z0) + t):.1f} mm) }}\n  band_{i} = loft([b{i}_low, b{i}_high])\n'
body += '  // The hollow inside.\n'
for i, (z, r) in enumerate(inner): body += f'  sketch h{i} on xy({z if i else z - 5} mm) {{ o = ngon(20, across: {2 * r} mm) }}\n'
for i in range(len(inner) - 1): body += f'  hollow_{i} = cut(loft: [h{i}, h{i + 1}])\n'
part('bell', 'Bronze bell', '#77603a', BRONZE, 'cast', body.rstrip())
part('frame', 'Raised frame on the bell', '#8d7142', BRONZE, 'cast', f'''
  // One of the four square frames under the shoulder. It faces -Y and leans with the wall.
  sketch frame_plan on xz {{ frame = rect(500 mm, 410 mm) - rect(410 mm, 320 mm) }}
  frame = extrude(frame_plan, 60 mm, down: true)
  soft = chamfer(edges(frame.start), 9 mm)''')
part('knob', 'Lotus bud on the bell', '#a3844c', BRONZE, 'cast', '''
  // One of the nine buds in each frame.
  sketch a on xz(-30 mm) { o = ngon(7, across: 84 mm) }
  sketch b on xz(14 mm) { o = ngon(7, across: 72 mm) }
  sketch c on xz(44 mm) { o = ngon(7, across: 34 mm) }
  low = loft([a, b])
  high = loft([b, c])''')
petal = lambda a, b, h: f'spin(polygon([[{a} mm, 0], [{(a + b) / 2 - 8} mm, {h} mm], [{b - 22} mm, {h * .72:.0f} mm], [{b} mm, 0], [{b - 22} mm, {-h * .72:.0f} mm], [{(a + b) / 2 - 8} mm, {-h} mm]]), count: 8)'
part('lotus', 'Lotus where the bell is struck', '#a3844c', BRONZE, 'cast', f'''
  // Eight petals round a seed head, on a flat disc. It faces -Y.
  sketch disc_plan on xz(-40 mm) {{ disc = ngon(20, across: 380 mm) }}
  disc = extrude(disc_plan, 58 mm)
  sketch petals_plan on xz(10 mm) {{ petals = {petal(66, 178, 40)} }}
  petals = extrude(petals_plan, 22 mm)
  soft = chamfer(edges(petals.end), 9 mm)
  sketch head_plan on xz(10 mm) {{ head = ngon(12, across: 118 mm) }}
  head = extrude(head_plan, 30 mm)
  soft_too = chamfer(edges(head.end), 8 mm)''')
part('sun', 'Sunrise relief', '#8d7142', BRONZE, 'cast', f'''
  // A low relief on the front and the back: a round sun rising over three waves. It faces -Y.
  sketch sun_plan on xz(-40 mm) {{ sun = ngon(18, across: 190 mm, center: [0, 70 mm]) - rect(400 mm, 200 mm, center: [0, -80 mm]) }}
  sun = extrude(sun_plan, 56 mm)
  sketch wave_plan on xz(-70 mm) {{
    {chr(10).join(f'    wave_{k} = stroke({pts([(x, -20 - 48 * k + (16 if (i + k) % 2 else -10)) for i, x in enumerate(range(-240 + 60 * k, 241 - 60 * k, 60))])}, width: 17 mm)' for k in range(3)).strip()}
  }}
  waves = extrude(wave_plan, 82 mm)''')
part('petal_ring', 'Petal rows of the bell bands', '#a3844c', BRONZE, 'cast', f'''
  // Upright petals round the shoulder, and round the mouth.
  sketch up_plan on yz {{ o = polygon([[0, 0], [1 mm, 0], [0, 1 mm]]) }}
  frame up_at = place(origin: [0, {-(rad(-450) + 14):.1f} mm, -508 mm], z: [0, -0.983, 0.184], x: [1, 0, 0])
  sketch up_sec on up_at {{ o = polygon([[-62 mm, 0], [62 mm, 0], [62 mm, 62 mm], [0, 108 mm], [-62 mm, 62 mm]]) }}
  up = extrude(up_sec, 26 mm, both: true)
  ups = spin(up, count: 24, about: z)
  frame down_at = place(origin: [0, {-(rad(-2110) + 14):.1f} mm, -2042 mm], z: [0, -1, 0.0], x: [1, 0, 0])
  sketch down_sec on down_at {{ o = polygon([[-64 mm, 0], [-64 mm, -72 mm], [0, -126 mm], [64 mm, -72 mm], [64 mm, 0]]) }}
  down = extrude(down_sec, 26 mm, both: true)
  downs = spin(down, count: 30, about: z)'''.replace("  sketch up_plan on yz { o = polygon([[0, 0], [1 mm, 0], [0, 1 mm]]) }\n", ''))
arc = [(0, -150, -350)] + [(0, 175 * math.cos(math.radians(a)), -107 + 175 * math.sin(math.radians(a))) for a in range(200, -21, -20)] + [(0, 150, -350)]   # 핀 축이 원점
arc = [tuple(round(c, 2) for c in q) for q in arc]; d, _ = unit(arc[0], arc[1])
part('loop', 'Hanging loop', '#7f683e', BRONZE, 'cast', f'''
  // The thick loop on the crown, with a lotus collar under it and the short sound pipe behind.
  frame arc_at = place(origin: {pts([arc[0]])[1:-1]}, z: {vec(d)}, x: [1, 0, 0])
  sketch section on arc_at {{ o = ngon(8, across: 74 mm) }}
  loop = sweep(section, along: {pts(arc)}, bend: 0)
  sketch collar0 on xy(-345 mm) {{ o = ngon(16, across: 620 mm) }}
  sketch collar1 on xy(-290 mm) {{ o = ngon(16, across: 480 mm) }}
  collar = loft([collar0, collar1])
  sketch pipe0 on xy(-330 mm) {{ o = ngon(10, across: 120 mm, center: [0, 250 mm]) }}
  sketch pipe1 on xy(-90 mm) {{ o = ngon(10, across: 104 mm, center: [0, 250 mm]) }}
  pipe = loft([pipe0, pipe1])
  sketch lip_plan on xy(-112 mm) {{ o = ngon(10, across: 136 mm, center: [0, 250 mm]) }}
  lip = extrude(lip_plan, 36 mm)'''.replace('ngon(10, across: 120 mm, center: [0, 250 mm])', 'move(ngon(10, across: 120 mm), by: [0, 250 mm])').replace('ngon(10, across: 104 mm, center: [0, 250 mm])', 'move(ngon(10, across: 104 mm), by: [0, 250 mm])').replace('ngon(10, across: 136 mm, center: [0, 250 mm])', 'move(ngon(10, across: 136 mm), by: [0, 250 mm])'))

# ---- 당목 (줄 위쪽 가운데가 원점) ----
LOG = -1790
part('log', 'Striking log', '#a9764a', PINE, 'turn', f'''
  // A smooth round log, 2 m long, that swings against the bell's lotus.
  sketch a on yz(-1000 mm) {{ o = move(ngon(14, across: 196 mm), by: [0, {LOG} mm]) }}
  sketch b on yz(-965 mm) {{ o = move(ngon(14, across: 236 mm), by: [0, {LOG} mm]) }}
  sketch c on yz(965 mm) {{ o = move(ngon(14, across: 236 mm), by: [0, {LOG} mm]) }}
  sketch d on yz(1000 mm) {{ o = move(ngon(14, across: 200 mm), by: [0, {LOG} mm]) }}
  tip = loft([a, b])
  shaft = loft([b, c])
  tail = loft([c, d])''')
part('ropes', 'Hanging ropes', '#d3bd92', ROPE, '"twisting"', f'''
  // Two ropes, each with a strand on either side of the log, and three turns round it.
  sketch turns_plan on yz(-625 mm) {{ o = move(ngon(14, across: 284 mm) - ngon(14, across: 230 mm), by: [0, {LOG} mm]) }}
  turns = extrude(turns_plan, 46 mm)
  more_turns = repeat(turns, count: 3, by: [52 mm, 0, 0])
  frame near_at = place(origin: [-550 mm, -124 mm, {LOG} mm], z: {vec(unit((0, -124, LOG), (0, -20, 0))[0])}, x: [1, 0, 0])
  sketch near_plan on near_at {{ o = ngon(5, across: 34 mm) }}
  near_strand = extrude(near_plan, {unit((0, -124, LOG), (0, -20, 0))[1]:.1f} mm)
  far_strand = mirror(near_strand, across: xz)
  sketch knot_plan on xy(-150 mm) {{ o = move(ngon(6, across: 92 mm), by: [-550 mm, 0]) }}
  knot = extrude(knot_plan, 150 mm)
  other = mirror(turns + more_turns + near_strand + far_strand + knot, across: yz)''')

# ---- 조립 ----
uses, joints = [], []; count = {}
def put(name, x=0, y=0, z=0, turn=0, zaxis=None, xaxis=None):
    count[name] = count.get(name, 0) + 1; k = count[name] - 1; a = math.radians(turn)
    joints.append((name, k, f'  frame {name}_at_{k} = place(origin: {pts([(x, y, z)])[1:-1]}, z: {vec(zaxis or (0, 0, 1))}, x: {vec(xaxis or (math.cos(a), math.sin(a), 0))})\n'))
for n in 'footing floor stairs cheeks bell_beam ceiling bosses hanger ridge_main'.split(): put(n)
for k in range(4):
    for n in 'blocks coping lintel plate frieze purlin rafters fliers soffit_in soffit_out edge_in edge_out hip_beam makse ridge_hip'.split(): put(n, turn=90 * k)
for x, y in [(sx * a, sy * COL) for sx in (-1, 1) for sy in (-1, 1) for a in (COL, MID)] + [(sx * COL, sy * MID) for sx in (-1, 1) for sy in (-1, 1)]: put('column', x, y); put('base_stone', x, y)
spots = [-2125, -1300, -433, 433, 1300, 2125]
for k in range(4):
    a = math.radians(90 * k)
    for u in spots: put('bracket', u * math.cos(a) + COL * math.sin(a), u * math.sin(a) - COL * math.cos(a), 3900, 90 * k)
    c = (COL * math.cos(a) + COL * math.sin(a), COL * math.sin(a) - COL * math.cos(a)); put('bracket', *c, 3900, 90 * k); put('bracket', *c, 3900, 90 * k + 90); put('bracket_corner', *c, 3900, 90 * k + 45)
for k in (0, 180): put('tiles_front', turn=k); put('tiles_side', turn=k + 90); put('gable', turn=k); put('bargeboard', turn=k); put('end_horn', turn=k)
for s in (0, 1): put('ridge_down', turn=180 * s)
for sx in (-1, 1):
    for sy in (-1, 1): put('end_tile', sx * 2510, sy * 2590, S(2590) + 30, 0 if sy < 0 else 180)
for k in range(4): a = math.radians(90 * k + 45); r = 4430 * math.sqrt(2); put('end_tile', r * math.sin(a), -r * math.cos(a), S(4430) + 20, 90 * k + 45)
HB = 3540                         # 종을 매단 점: 걸이 핀의 축
BELL = 12000                      # 설계도에서는 종과 당목을 종각 옆에 따로 세운다
for n in ('bell', 'petal_ring', 'loop'): put(n, BELL, 0, HB)
def on_bell(name, deg, z, du=0, dv=0, sink=0):
    a = math.radians(deg); r = rad(z + dv); zz = z + dv
    lean = (rad(z - 50) - rad(z + 50)) / 100 if z - 50 > -2200 else 0
    out = (math.sin(a) * math.cos(du / r), -math.cos(a) * math.cos(du / r)); a2 = a + du / r
    n = (math.sin(a2), -math.cos(a2)); q = math.hypot(1, lean)
    # 부품의 -Y가 바깥, z가 벽을 따라 위
    zax = (-n[0] * lean / q, -n[1] * lean / q, 1 / q)
    put(name, BELL + n[0] * (r + sink), n[1] * (r + sink), HB + zz, zaxis=zax, xaxis=(math.cos(a2), math.sin(a2), 0))
for d_ in (45, 135, 225, 315):
    on_bell('frame', d_, -765, sink=0)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): on_bell('knob', d_, -765, i * 128, j * 100)
for d_ in (90, 270): on_bell('lotus', d_, -1590)
for d_ in (0, 180): on_bell('sun', d_, -1600)
put('log', BELL + 4000, 0, 3740); put('ropes', BELL + 4000, 0, 3740)
asm = 'partdown 3\nassembly "New year bell pavilion" {\n' + ''.join(f'  use {n} = part("{n}.part"' + (f', copies: {c}' if c > 1 else '') + ')\n' for n, c in count.items())
for n, k, fr in joints: asm += fr + f'  joint {n}_joint_{k} = fixed({n}_at_{k}, {n}{f"[{k}]" if count[n] > 1 else ""}.base, same_way: true)\n'
w('main.asm', asm + '}\n')
json.dump({"v": 1, "createdOnFiles": {"v": 1, "at": "2026-12-28T15:00:00Z"}, "title": "새해 종각과 범종", "units": "engineering", "couldInjure": True, "risks": [], "suggest": []}, open(P + 'design.json', 'w'), ensure_ascii=False)
open(P + 'manifest.txt', 'w').write('{"kernel":3,"assets":1}')
