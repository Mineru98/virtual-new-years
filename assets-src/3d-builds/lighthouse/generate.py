"""등대: 3D Builds(Partdown) 부품을 쓰는 생성기. 단위 mm, 앞이 -Y, 위가 +Z. 사용법: python3 generate.py <root>"""
import json, sys, os, glob, math
P = sys.argv[1] + '/project/'; os.makedirs(P, exist_ok=True)
for f in glob.glob(P + '*.part.txt') + glob.glob(P + '*.asm.txt'): os.remove(f)
def w(name, text): open(P + name + '.txt', 'w').write(text)
def part(name, title, color, material, made, body):
    w(name + '.part', f'partdown 3\npart "{title}" {{\n  material {material}\n  color "{color}"\n  made by {made}\n{body}\n  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}}\n')
def pts(ps): return '[' + ', '.join('[' + ', '.join(f'{v:.2f} mm' for v in p) + ']' for p in ps) + ']'
CONC = '"Concrete" (density: 2400 kg/m3)'; STONE = '"Granite" (density: 2650 kg/m3)'; IRON = '"Cast iron" (density: 7200 kg/m3)'; GLASS = '"Glass" (density: 2500 kg/m3)'; BRASS = '"360 brass"'

# 돌 기단: 아래로 0.4 m 묻히는 팔각 기초. 앞에 계단.
part('plinth', 'Octagonal stone footing', '#a39a8c', STONE, 'cast', '''
  // The masonry drum under the tower, slightly battered, sunk 400 mm into the ground.
  sketch low on xy(-400 mm) { o = ngon(8, across: 6000 mm, turn: 22.5 deg) }
  sketch high on xy(730 mm) { o = ngon(8, across: 5640 mm, turn: 22.5 deg) }
  drum = loft([low, high])
  // Cheek walls beside the steps.
  sketch cheeks on yz(840 mm) { side = polygon([[-2600 mm, -400 mm], [-4330 mm, -400 mm], [-4330 mm, 300 mm], [-4130 mm, 330 mm], [-2700 mm, 1010 mm], [-2600 mm, 1010 mm]]) }
  cheek = extrude(cheeks, 240 mm)
  other = mirror(cheek, across: yz)''')
part('coping', 'Coping slab and steps', '#c9c1b2', STONE, 'cast', '''
  sketch slab_plan on xy(730 mm) { o = ngon(8, across: 5860 mm, turn: 22.5 deg) }
  slab = extrude(slab_plan, 170 mm)
  soft = chamfer(edges(slab.top, slab.sides), 35 mm)
  // Four treads down to the ground in front.
  sketch run on yz { steps = polygon([[-2700 mm, -400 mm], [-2700 mm, 720 mm], [-3230 mm, 720 mm], [-3230 mm, 540 mm], [-3530 mm, 540 mm], [-3530 mm, 360 mm], [-3830 mm, 360 mm], [-3830 mm, 180 mm], [-4150 mm, 180 mm], [-4150 mm, -400 mm]]) }
  steps = extrude(run, 1690 mm, both: true)''')
R = lambda z: 1790 - 560 * ((z - 1200) / 8700) ** 0.86   # 몸체 반지름
WIN = [(4700, 0), (6700, 52), (8250, -52)]   # 창 높이와 각도(앞에서 오른쪽으로)
prof = [(0, 900), (1980, 900), (1980, 1150), (1915, 1230), (R(1300), 1300)] + [(R(z), z) for z in (3400, 5600, 7800, 9900)] + [(0, 9900)]
D = R(1300)   # 문이 있는 곳의 벽면
cuts = ''
for i, (z, a) in enumerate(WIN):
    t = math.radians(a); d = (math.sin(t), -math.cos(t))
    cuts += f'''
  frame eye_{i} = place(origin: [{d[0] * R(z) * 1.05:.1f} mm, {d[1] * R(z) * 1.05:.1f} mm, {z} mm], z: [{d[0]:.5f}, {d[1]:.5f}, 0], x: [{-d[1]:.5f}, {d[0]:.5f}, 0])
  sketch niche_{i}_plan on eye_{i} {{ hole = path([-300 mm, 0], line([300 mm, 0]), line([300 mm, 800 mm]), arc([-300 mm, 800 mm], through: [0, 1100 mm])) }}
  niche_{i} = cut(niche_{i}_plan, depth: 330 mm)'''
part('tower', 'Tower wall', '#f3efe6', CONC, 'cast', f'''
  // A gently tapering white tower on a rounded foot.
  sketch half on xz {{ wall = polygon({pts(prof)}) }}
  tower = revolve(half, axis: y)
  // Deep openings for the door and three windows.
  sketch door_plan on xz(2300 mm) {{ hole = path([-560 mm, 890 mm], line([560 mm, 890 mm]), line([560 mm, 2550 mm]), arc([-560 mm, 2550 mm], through: [0, 3110 mm])) }}
  doorway = cut(door_plan, depth: 700 mm){cuts}''')
part('window', 'Arched window frame', '#e4dccb', STONE, 'cast', '''
  // A stone surround with a sill, and a wooden cross inside. The outside is -Y.
  sketch ring_plan on xz(-120 mm) {
    outer = path([-400 mm, -60 mm], line([400 mm, -60 mm]), line([400 mm, 800 mm]), arc([-400 mm, 800 mm], through: [0, 1200 mm]))
    inner = path([-290 mm, 0], line([290 mm, 0]), line([290 mm, 800 mm]), arc([-290 mm, 800 mm], through: [0, 1090 mm]))
    ring = outer - inner
  }
  ring = extrude(ring_plan, 190 mm)
  sketch sill_plan on yz { sill = polygon([[60 mm, -160 mm], [-120 mm, -160 mm], [-150 mm, -130 mm], [-150 mm, -60 mm], [60 mm, -30 mm]]) }
  sill = extrude(sill_plan, 940 mm, both: true)''')
part('sash', 'Window bars', '#7d4a32', '"Oak" (density: 700 kg/m3)', 'router', '''
  sketch bars_plan on xz(-150 mm) {
    upright = rect(36 mm, 1060 mm, center: [0, 545 mm])
    low = rect(590 mm, 36 mm, center: [0, 420 mm])
    high = rect(590 mm, 36 mm, center: [0, 800 mm])
  }
  bars = extrude(bars_plan, 36 mm)''')
part('pane', 'Window glass', '#ffd9a0', GLASS, '"float glass"', '''
  sketch pane_plan on xz(-165 mm) { pane = path([-295 mm, 0], line([295 mm, 0]), line([295 mm, 800 mm]), arc([-295 mm, 800 mm], through: [0, 1095 mm])) }
  pane = extrude(pane_plan, 10 mm)''')
part('surround', 'Door surround', '#cfc5b3', STONE, 'cast', f'''
  sketch ring_plan on xz({D - 200:.0f} mm) {{
    outer = path([-740 mm, 890 mm], line([740 mm, 890 mm]), line([740 mm, 2550 mm]), arc([-740 mm, 2550 mm], through: [0, 3290 mm]))
    inner = path([-545 mm, 880 mm], line([545 mm, 880 mm]), line([545 mm, 2550 mm]), arc([-545 mm, 2550 mm], through: [0, 3095 mm]))
    ring = outer - inner
  }}
  ring = extrude(ring_plan, 330 mm)
  // The key stone on top of the arch.
  sketch key_plan on xz({D - 200:.0f} mm) {{ key = polygon([[-95 mm, 3060 mm], [95 mm, 3060 mm], [140 mm, 3400 mm], [-140 mm, 3400 mm]]) }}
  key = extrude(key_plan, 380 mm)
  soft = chamfer(edges(ring.end), 24 mm)''')
part('door', 'Plank door', '#a23a2d', '"Oak" (density: 700 kg/m3)', 'router', f'''
  sketch leaf_plan on xz({D - 180:.0f} mm) {{ leaf = path([-560 mm, 900 mm], line([560 mm, 900 mm]), line([560 mm, 2550 mm]), arc([-560 mm, 2550 mm], through: [0, 3110 mm])) }}
  leaf = extrude(leaf_plan, 70 mm)
  // Grooves between the planks.
  sketch groove_plan on leaf.front {{ grooves = repeat(rect(16 mm, 2400 mm, center: [0, 2000 mm]), at: row(from: [-420 mm, 0], to: [420 mm, 0], count: 7)) }}
  grooves = cut(groove_plan, depth: 14 mm)''')
part('iron', 'Door ironwork and lamp arm', '#33383c', IRON, 'forge', f'''
  sketch straps_plan on xz({D - 118:.0f} mm) {{ straps = repeat(slot(from: [-540 mm, 0], to: [300 mm, 0], width: 70 mm, end_width: 34 mm), at: [[0, 1300 mm], [0, 2350 mm]]) }}
  straps = extrude(straps_plan, 18 mm)
  pull = tube(along: [[430 mm, -{D - 120:.0f} mm, 1820 mm], [430 mm, -{D - 40:.0f} mm, 1820 mm], [430 mm, -{D - 40:.0f} mm, 2060 mm], [430 mm, -{D - 120:.0f} mm, 2060 mm]], d: 30 mm, bend: 0)
  // The arm and cap of the lamp over the door.
  arm = tube(along: [[0, -{D - 120:.0f} mm, 3640 mm], [0, -{D + 420:.0f} mm, 3640 mm], [0, -{D + 420:.0f} mm, 3560 mm]], d: 36 mm, bend: 0)''')
part('porch_lamp', 'Door lamp', '#ffe0a6', GLASS, 'mold as "Pressed glass"', '''
  sketch cap_plan on xz { half = polygon([[0, 3570 mm], [20 mm, 3570 mm], [170 mm, 3460 mm], [170 mm, 3430 mm], [0, 3430 mm]]) }
  cap = revolve(cap_plan, axis: y)
  sketch bulb_plan on xz { half = polygon([[0, 3440 mm], [75 mm, 3440 mm], [105 mm, 3370 mm], [75 mm, 3290 mm], [0, 3260 mm]]) }
  bulb = revolve(bulb_plan, axis: y)''')
rb = R(9900)
part('gallery', 'Gallery deck', '#ece6da', CONC, 'cast', f'''
  // A cove that spreads out from the tower and carries the walkway.
  sketch half on xz {{ deck = path([0, 9600 mm], line([{R(9600):.0f} mm, 9600 mm]), line([{rb + 90:.0f} mm, 9650 mm]), line([{rb + 90:.0f} mm, 9760 mm]), arc([1880 mm, 10300 mm], radius: 700 mm, way: cw), line([2130 mm, 10300 mm]), line([2170 mm, 10340 mm]), line([2170 mm, 10440 mm]), line([2130 mm, 10480 mm]), line([0, 10480 mm])) }}
  deck = revolve(half, axis: y)
  // Sixteen brackets under it.
  sketch bracket_plan on yz {{ bracket = polygon([[-1200 mm, 9700 mm], [-1370 mm, 9700 mm], [-1460 mm, 9960 mm], [-1740 mm, 10190 mm], [-2030 mm, 10230 mm], [-2030 mm, 10310 mm], [-1200 mm, 10310 mm]]) }}
  bracket = extrude(bracket_plan, 130 mm, both: true)
  brackets = spin(bracket, count: 16, about: z)''')
N = 48; rr = 2020
box = lambda s, k: f'turn(rect({s} mm, {s} mm, center: [0, {-rr} mm]), {k * 360 / N:.3f} deg)'
part('railing', 'Gallery railing', '#3d474d', IRON, 'forge then weld', f'''
  sketch rail_plan on xy(11500 mm) {{ ring = ngon({N}, across: {2 * rr + 64} mm) - ngon({N}, across: {2 * rr - 64} mm) }}
  rail = extrude(rail_plan, 50 mm)
  sketch low_plan on xy(10580 mm) {{ ring = ngon({N}, across: {2 * rr + 34} mm) - ngon({N}, across: {2 * rr - 34} mm) }}
  low = extrude(low_plan, 34 mm)
  sketch mid_plan on xy(11330 mm) {{ ring = ngon({N}, across: {2 * rr + 34} mm) - ngon({N}, across: {2 * rr - 34} mm) }}
  mid = extrude(mid_plan, 34 mm)
  sketch posts_plan on xy(10470 mm) {{ posts = spin(rect(58 mm, 58 mm, center: [0, {-rr} mm]), count: 16) }}
  posts = extrude(posts_plan, 1130 mm)
  sketch bars_plan on xy(10590 mm) {{
    first = spin(turn(rect(22 mm, 22 mm, center: [0, {-rr} mm]), 7.5 deg), count: 16)
    second = spin(turn(rect(22 mm, 22 mm, center: [0, {-rr} mm]), 15 deg), count: 16)
  }}
  bars = extrude(bars_plan, 760 mm)''')
part('lantern_wall', 'Lantern room wall', '#f3efe6', CONC, 'cast', '''
  sketch wall_plan on xy(10470 mm) { o = ngon(12, across: 2360 mm, turn: 15 deg) }
  wall = extrude(wall_plan, 690 mm)
  sketch panel_plan on wall.front { panel = rect(420 mm, 400 mm, center: [0, 10800 mm]) }
  panel = cut(panel_plan, depth: 30 mm)
  panels = spin(panel, count: 12, about: z)''')
def bars12(z0, z1, s, r): return f'sketch m_plan on xy({z0} mm) {{ m = spin(turn(rect({s} mm, {s} mm, center: [0, {-r} mm]), 15 deg), count: 12) }}\n  m = extrude(m_plan, {z1 - z0} mm)'
part('lantern_frame', 'Lantern room frame', '#8f2f26', IRON, 'cast', f'''
  // Sill, twelve uprights, a middle bar and a head ring that hold the glass.
  sketch sill_plan on xy(11150 mm) {{ ring = ngon(12, across: 2470 mm, turn: 15 deg) - ngon(12, across: 1900 mm, turn: 15 deg) }}
  sill = extrude(sill_plan, 90 mm)
  sketch mid_plan on xy(11970 mm) {{ ring = ngon(12, across: 2290 mm, turn: 15 deg) - ngon(12, across: 2170 mm, turn: 15 deg) }}
  mid = extrude(mid_plan, 45 mm)
  sketch head_plan on xy(12720 mm) {{ ring = ngon(12, across: 2420 mm, turn: 15 deg) - ngon(12, across: 1900 mm, turn: 15 deg) }}
  head = extrude(head_plan, 170 mm)
  {bars12(11200, 12760, 70, 1155)}''')
part('lantern_glass', 'Lantern room glass', '#dcecef', GLASS, '"float glass"', '''
  sketch glass_plan on xy(11230 mm) { ring = ngon(12, across: 2236 mm, turn: 15 deg) - ngon(12, across: 2216 mm, turn: 15 deg) }
  glass = extrude(glass_plan, 1500 mm)''')
ROOF = [(12880, 2960), (12950, 2960), (13180, 2380), (13430, 1660), (13640, 980), (13780, 560), (13830, 440)]
body = '  // A twelve-sided bell roof, one straight slice on another.\n'
for i, (z, d) in enumerate(ROOF): body += f'  sketch r{i} on xy({z} mm) {{ o = ngon(12, across: {d} mm, turn: 15 deg) }}\n'
for i in range(len(ROOF) - 1): body += f'  s{i} = loft([r{i}, r{i + 1}])\n'
ribs = [(z, d / 2 / math.cos(math.pi / 12)) for z, d in ROOF[1:]]
body += f'''  // A rib along each corner.
  sketch rib_plan on yz {{ rib = polygon({pts([(-r - 26, z + 14) for z, r in ribs] + [(-r + 90, z - 60) for z, r in reversed(ribs)])}) }}
  rib = extrude(rib_plan, 44 mm, both: true)
  first = spin(rib, count: 12, about: z)'''
part('roof', 'Lantern roof', '#b8392c', '"Copper" (density: 8900 kg/m3)', 'form then solder then coat', body.replace('sketch rib_plan on yz {', 'frame corner = place(origin: [0, 0, 0], z: [0.9659258, 0.2588190, 0], x: [-0.2588190, 0.9659258, 0])\n  sketch rib_plan on corner {'))
part('finial', 'Vent ball and lightning rod', '#6d2620', IRON, 'cast', '''
  sketch half on xz { ball = path([0, 13780 mm], line([240 mm, 13780 mm]), line([240 mm, 13850 mm]), line([120 mm, 13880 mm]), arc([80 mm, 14200 mm], through: [205 mm, 14040 mm]), line([60 mm, 14260 mm]), line([26 mm, 14290 mm]), line([12 mm, 15000 mm]), line([0, 15000 mm])) }
  finial = revolve(half, axis: y)''')
part('pedestal', 'Lamp pedestal', '#6f5b36', BRASS, 'cast then turn', '''
  sketch half on xz { foot = polygon([[0, 10480 mm], [420 mm, 10480 mm], [420 mm, 10560 mm], [250 mm, 10640 mm], [200 mm, 11080 mm], [330 mm, 11180 mm], [330 mm, 11235 mm], [0, 11235 mm]]) }
  foot = revolve(half, axis: y)''')
# 프레넬 렌즈: 계단 모양 고리를 쌓은 유리통. 네 면에 둥근 렌즈.
c, hh, r0 = 11960, 660, 470
rows = 13; saw = []
for k in range(rows):
    z0 = -hh + 2 * hh * k / rows; z1 = -hh + 2 * hh * (k + 1) / rows; zm = (z0 + z1) / 2
    f = lambda z: r0 * math.sqrt(max(0, 1 - (z / (hh * 1.35)) ** 2))
    out, inn = f(zm) + 24, f(zm) - 26
    saw += [(out if zm < 0 else inn, c + (z0 if zm < 0 else z0)), (inn if zm < 0 else out, c + (z1 if zm < 0 else z1))] if zm else [(f(zm), c + z0), (f(zm), c + z1)]
part('lens', 'Stepped lighthouse lens', '#fff0cc', GLASS, 'mold as "Pressed glass"', f'''
  // Rings of glass prisms stacked into a barrel.
  sketch half on xz {{ prisms = polygon({pts([(0, c - hh)] + saw + [(0, c + hh)])}) }}
  barrel = revolve(half, axis: y)
  // A round bull's-eye lens on each of the four sides.
  sketch eye_plan on yz {{ eye = polygon([[-380 mm, {c} mm], [-560 mm, {c} mm], [-548 mm, {c + 80} mm], [-520 mm, {c + 120} mm], [-532 mm, {c + 130} mm], [-506 mm, {c + 190} mm], [-516 mm, {c + 200} mm], [-480 mm, {c + 262} mm], [-380 mm, {c + 262} mm]]) }}
  eye = revolve(eye_plan, axis: x, at: {c} mm)
  eyes = spin(eye, count: 4, about: z)''')
part('lens_cage', 'Lens frame', '#b08d45', BRASS, 'cast then turn', f'''
  // The brass rings that hold the lens, top and bottom, and its four bars.
  sketch ring_plan on xz {{
    low = polygon([[0, {c - hh - 60} mm], [430 mm, {c - hh - 60} mm], [430 mm, {c - hh + 20} mm], [0, {c - hh + 20} mm]])
    high = polygon([[0, {c + hh - 20} mm], [400 mm, {c + hh - 20} mm], [400 mm, {c + hh + 40} mm], [120 mm, {c + hh + 110} mm], [0, {c + hh + 110} mm]])
  }}
  rings = revolve(ring_plan, axis: y)
  bar = tube(along: [[290 mm, 290 mm, {c - hh} mm], [368 mm, 368 mm, {c - 260} mm], [368 mm, 368 mm, {c + 260} mm], [290 mm, 290 mm, {c + hh} mm]], d: 34 mm, bend: 0)
  bars = spin(bar, count: 4, about: z)''')
single = 'plinth coping tower surround door iron gallery railing lantern_wall lantern_frame lantern_glass roof finial pedestal lens lens_cage'.split()
asm = 'partdown 3\nassembly "Sunrise lighthouse" {\n' + ''.join(f'  use {p} = part("{p}.part")\n' for p in single) + '  use porch_lamp = part("porch_lamp.part")\n'
for p in ('window', 'sash', 'pane'): asm += f'  use {p}s = part("{p}.part", copies: 3)\n'
asm += '  frame ground = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n' + ''.join(f'  joint {p}_place = fixed(ground, {p}.base, same_way: true)\n' for p in single)
asm += '  frame lamp_spot = place(origin: [0, -' + f'{D + 420:.0f}' + ' mm, 0], z: [0, 0, 1], x: [1, 0, 0])\n  joint lamp_place = fixed(lamp_spot, porch_lamp.base, same_way: true)\n'
for i, (z, a) in enumerate(WIN):
    t = math.radians(a); d = (math.sin(t), -math.cos(t)); r = R(z + 500) - 0
    asm += f'  frame win_{i} = place(origin: [{d[0] * r:.1f} mm, {d[1] * r:.1f} mm, {z} mm], z: [0, 0, 1], x: [{-d[1]:.5f}, {d[0]:.5f}, 0])\n'
    for p in ('window', 'sash', 'pane'): asm += f'  joint {p}_place_{i} = fixed(win_{i}, {p}s[{i}].base, same_way: true)\n'
w('main.asm', asm + '}\n')
json.dump({"v": 1, "createdOnFiles": {"v": 1, "at": "2026-12-28T14:30:00Z"}, "title": "해돋이 등대", "units": "engineering", "couldInjure": True, "risks": [], "suggest": []}, open(P + 'design.json', 'w'), ensure_ascii=False)
open(P + 'manifest.txt', 'w').write('{"kernel":3,"assets":1}')
