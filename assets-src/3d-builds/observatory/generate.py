"""천문대와 굴절 망원경: 3D Builds(Partdown) 부품을 쓰는 생성기. 단위 mm, 앞이 -Y, 위가 +Z. 사용법: python3 generate.py <root>"""
import json, sys, os, glob, math
P = sys.argv[1] + '/project/'; os.makedirs(P, exist_ok=True)
for f in glob.glob(P + '*.part.txt') + glob.glob(P + '*.asm.txt'): os.remove(f)
def w(name, text): open(P + name + '.txt', 'w').write(text)
def part(name, title, color, material, made, body):
    w(name + '.part', f'partdown 3\npart "{title}" {{\n  material {material}\n  color "{color}"\n  made by {made}\n{body}\n  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}}\n')
def pts(ps): return '[' + ', '.join('[' + ', '.join(f'{v:.2f} mm' for v in p) + ']' for p in ps) + ']'
def vec(v): return '[' + ', '.join(f'{x:.10f}' for x in v) + ']'
def rod(name, a, b, sect, side=(0, 0, 1)):
    a = [round(v, 2) for v in a]; b = [round(v, 2) for v in b]; d = [q - p for p, q in zip(a, b)]; n = math.sqrt(sum(v * v for v in d)); d = [v / n for v in d]
    s = side if abs(sum(p * q for p, q in zip(d, side))) < .95 else (1, 0, 0); k = sum(p * q for p, q in zip(d, s)); x = [u - k * v for u, v in zip(s, d)]; q = math.sqrt(sum(v * v for v in x)); x = [v / q for v in x]
    return f'''  frame {name}_at = place(origin: {pts([a])[1:-1]}, z: {vec(d)}, x: {vec(x)})
  sketch {name}_plan on {name}_at {{ o = {sect} }}
  {name} = extrude({name}_plan, {n:.1f} mm)
'''
CONC = '"Concrete" (density: 2400 kg/m3)'; STEEL = '"Steel" (density: 7850 kg/m3)'; ALU = '"6061-T6"'; WOOD = '"Larch decking" (density: 590 kg/m3)'; OAK = '"Oak" (density: 700 kg/m3)'; BRASS = '"360 brass"'; GLASS = '"Glass" (density: 2500 kg/m3)'
R, N = 3500, 48            # 돔 반지름, 둘레 나눔
BASE, WALL = 450, 2900     # 데크 높이, 벽 위
ring = lambda ro, ri, n=N: f'ngon({n}, across: {2 * ro} mm) - ngon({n}, across: {2 * ri} mm)'

part('footing', 'Round footing', '#b7afa2', CONC, 'cast', f'''
  sketch o_plan on xy(-400 mm) {{ o = ngon({N}, across: 7300 mm) }}
  drum = extrude(o_plan, {400 + BASE + 60} mm)
  soft = chamfer(edges(drum.top, drum.sides), 40 mm)''')
# 문과 창 자리는 z축에서 바깥으로 나가는 평면에서 깎는다.
def niche(name, deg, z, wd, ht): 
    a = math.radians(deg); d = (math.sin(a), -math.cos(a)); return f'''  frame {name}_at = place(origin: [{d[0] * 3600:.2f} mm, {d[1] * 3600:.2f} mm, {z} mm], z: {vec((d[0], d[1], 0))}, x: {vec((-d[1], d[0], 0))})
  sketch {name}_plan on {name}_at {{ o = rect({wd} mm, {ht} mm) }}
  {name} = cut({name}_plan, depth: 700 mm)
'''
WIN = [48, 96, -48, -96]
part('wall', 'Round wall', '#f3efe6', CONC, 'cast', f'''
  // A plain white drum with a cap band, and openings for the door in front and four small windows.
  sketch o_plan on xy({BASE} mm) {{ o = {ring(3340, 3140)} }}
  drum = extrude(o_plan, {WALL - BASE} mm)
''' + niche('door', 0, BASE + 1090, 1200, 2220) + ''.join(niche(f'win_{i}', a, BASE + 1450, 560, 900) for i, a in enumerate(WIN)).rstrip())
part('cap_band', 'Cap band and rail', '#d9d2c4', CONC, 'cast', f'''
  sketch cap_plan on xy({WALL - 210} mm) {{ o = {ring(3430, 3150)} }}
  cap = extrude(cap_plan, 210 mm)
  soft = chamfer(edges(cap.start, cap.sides), 45 mm)''')
part('rail', 'Dome turning rail', '#4a5058', STEEL, 'bend then weld', f'''
  // The dark ring that the dome turns on, with its rollers.
  sketch ring_plan on xy({WALL} mm) {{ o = {ring(3390, 3150)} }}
  ring = extrude(ring_plan, 100 mm)''')
part('window', 'Window frame', '#d9d2c4', CONC, 'cast', '''
  // The surround, facing -Y, with a sill and one upright bar.
  sketch ring_plan on xz(-130 mm) { o = rect(680 mm, 1020 mm) - rect(520 mm, 860 mm) + rect(36 mm, 1000 mm) + rect(660 mm, 36 mm, center: [0, 130 mm]) }
  ring = extrude(ring_plan, 160 mm)
  sketch sill_plan on xz(-130 mm) { o = rect(780 mm, 70 mm, center: [0, -530 mm]) }
  sill = extrude(sill_plan, 220 mm)''')
part('pane', 'Window glass', '#ffd394', GLASS, '"float glass"', '''
  sketch pane_plan on xz(-95 mm) { o = rect(540 mm, 880 mm) }
  pane = extrude(pane_plan, 10 mm)''')
part('door', 'Entrance door', '#2d4566', STEEL, 'bend then coat', f'''
  // A deep blue door with two panels and a round window, in a plain frame. It faces -Y.
  sketch frame_plan on xz(3180 mm) {{ o = rect(1420 mm, 2330 mm, center: [0, {BASE + 1155} mm]) - rect(1120 mm, 2180 mm, center: [0, {BASE + 1080} mm]) }}
  frame = extrude(frame_plan, 250 mm)
  soft = chamfer(edges(frame.end), 25 mm)''')
part('door_leaf', 'Door leaf', '#2d4566', STEEL, 'bend then coat', f'''
  sketch leaf_plan on xz(3200 mm) {{ o = rect(1130 mm, 2185 mm, center: [0, {BASE + 1080} mm]) }}
  leaf = extrude(leaf_plan, 70 mm)
  sketch panels_plan on leaf.front {{ o = rect(800 mm, 720 mm, center: [0, {BASE + 560} mm]) }}
  panels = cut(panels_plan, depth: 24 mm)
  sketch port_plan on leaf.front {{ o = move(ngon(16, across: 560 mm), by: [0, {BASE + 1560} mm]) - move(ngon(16, across: 430 mm), by: [0, {BASE + 1560} mm]) }}
  port = extrude(port_plan, 30 mm)
  sketch pull_plan on leaf.front {{ o = rect(44 mm, 360 mm, center: [430 mm, {BASE + 1080} mm]) }}
  pull = extrude(pull_plan, 60 mm)''')
part('port_glass', 'Round door window', '#ffd394', GLASS, '"float glass"', f'''
  sketch o_plan on xz(3268 mm) {{ o = move(ngon(16, across: 440 mm), by: [0, {BASE + 1560} mm]) }}
  pane = extrude(o_plan, 8 mm)''')
# ---- 돔: 앞쪽(바다)으로 열린 슬릿 ----
Z0 = WALL + 100; HS = 620        # 돔 바닥, 슬릿 반폭
lat = [0, 12, 24, 36, 48, 60, 71, 82, 90]
def shell(rr, nm):
    out = ''
    for i, a in enumerate(lat[:-1]): t = math.radians(a); out += f'  sketch {nm}{i} on xy({Z0 + rr * math.sin(t):.2f} mm) {{ o = ngon({N}, across: {2 * rr * math.cos(t):.2f} mm) }}\n'
    return out
part('dome', 'Dome shell', '#f6f3ec', ALU, 'form then weld then coat', '  // A white half ball in flat-sided bands, hollow, open along one slit from the front edge to just past the top.\n' + shell(R, 'o') + shell(R - 90, 'i')
     + ''.join(f'  band_{i} = loft([o{i}, o{i + 1}])\n' for i in range(len(lat) - 2))
     + ''.join(f'  room_{i} = cut(loft: [i{i}, i{i + 1}])\n' for i in range(len(lat) - 2))
     + f'''  sketch slit_plan on xy(9000 mm) {{ o = rect({2 * HS} mm, 4600 mm, center: [0, -1700 mm]) }}
  slit = cut(slit_plan)''')
def rib(name, title, lats):
    part(name, title, '#dcd8cf', ALU, 'form then weld', f'''
  // A slim raised seam that runs up the dome.
  sketch rib_plan on yz {{ o = polygon({pts([(-(R + 26) * math.cos(math.radians(a)), Z0 + (R + 26) * math.sin(math.radians(a))) for a in lats] + [(-(R - 40) * math.cos(math.radians(a)), Z0 + (R - 40) * math.sin(math.radians(a))) for a in reversed(lats)])}) }}
  rib = extrude(rib_plan, 50 mm, both: true)''')
rib('dome_ribs', 'Dome rib', (0, 12, 24, 36, 48, 60, 71)); rib('short_ribs', 'Dome rib beside the slit', (0, 12, 24, 36, 48, 58))
arc = [6, 18, 30, 42, 54, 66, 78, 90, 99]
def arch(r0, r1, aa): return pts([(-r1 * math.cos(math.radians(a)), Z0 + r1 * math.sin(math.radians(a))) for a in aa] + [(-r0 * math.cos(math.radians(a)), Z0 + r0 * math.sin(math.radians(a))) for a in reversed(aa)])
part('slit_frame', 'Slit frame', '#d3cec3', ALU, 'form then weld', f'''
  // Two raised curbs beside the slit and one across its top end.
  sketch curb_plan on yz({HS} mm) {{ o = polygon({arch(R - 110, R + 95, [1] + arc + [103])}) }}
  curb = extrude(curb_plan, 90 mm)
  other = mirror(curb, across: yz)
  sketch end_plan on yz {{ o = polygon({arch(R - 110, R + 95, [98, 103])}) }}
  end = extrude(end_plan, {2 * HS + 60} mm, both: true)''')
part('shutters', 'Slit shutters', '#eeeae1', ALU, 'form then weld then coat', f'''
  // Two curved doors that have slid apart to either side of the slit.
  sketch leaf_plan on yz({HS + 95} mm) {{ o = polygon({arch(R + 45, R + 90, arc)}) }}
  leaf = extrude(leaf_plan, 420 mm)
  other = mirror(leaf, across: yz)''')
part('slit_gate', 'Lower slit gate', '#eeeae1', ALU, 'form then coat', f'''
  // The low door that closes the foot of the slit.
  sketch gate_plan on yz {{ o = polygon({arch(R - 60, R + 45, [0, 7, 14])}) }}
  gate = extrude(gate_plan, {2 * HS + 40} mm, both: true)''')
t50 = math.radians(48); D50 = (0, -math.cos(t50), math.sin(t50)); C0 = (0, 100, 2750)
def big(nm, prof, n):
    s = ''
    for i, (l, r) in enumerate(prof): s += f"  frame {nm}{i}_at = place(origin: {pts([[c + d * l for c, d in zip(C0, D50)]])[1:-1]}, z: {vec(D50)}, x: [1, 0, 0])\n  sketch {nm}{i} on {nm}{i}_at {{ o = ngon({n}, across: {2 * r} mm) }}\n"
    return s + ''.join(f'  {nm}_{i} = loft([{nm}{i}, {nm}{i + 1}])\n' for i in range(len(prof) - 1) if prof[i][0] != prof[i + 1][0])
part('big_tube', 'Large telescope in the dome', '#e9edf0', ALU, 'form then coat', '  // The long tube that looks out through the slit.\n' + big('t', [(-1050, 250), (-900, 300), (1900, 300)], 20) + big('h', [(1900, 360), (2450, 360)], 20))
part('big_mount', 'Pier and rings of the large telescope', '#3f5470', STEEL, 'weld then coat', '''  // The pier it stands on, the cradle, and two dark rings.
  sketch p0 on xy(500 mm) { o = ngon(12, across: 900 mm) }
  sketch p1 on xy(2300 mm) { o = ngon(12, across: 520 mm) }
  pier = loft([p0, p1])
  sketch cradle_plan on yz { o = polygon([[-380 mm, 2280 mm], [430 mm, 2280 mm], [520 mm, 2900 mm], [-250 mm, 3050 mm]]) }
  cradle = extrude(cradle_plan, 760 mm, both: true)
''' + big('a', [(500, 322), (580, 322)], 20) + big('b', [(1500, 322), (1580, 322)], 20) + big('c', [(2445, 372), (2500, 372)], 20) + big('l', [(2500, 330), (2502, 330)], 20))
# ---- 데크 ----
part('deck', 'Wooden deck', '#a98d6c', WOOD, 'saw', f'''
  // Planks in front of the door, wide enough for two people and the telescope beside them.
  sketch planks_plan on xy({BASE - 50} mm) {{ o = repeat(rect(5200 mm, 142 mm), at: row(from: [0, -5975 mm], to: [0, -2825 mm], count: 22)) - ngon({N}, across: 6800 mm) }}
  planks = extrude(planks_plan, 50 mm)''')
part('deck_frame', 'Deck beams and steps', '#7f6a52', WOOD, 'saw', f'''
  sketch rim_plan on xy({BASE - 200} mm) {{ o = rect(5120 mm, 100 mm, center: [0, -5980 mm]) + rect(100 mm, 3100 mm, center: [-2510 mm, -4480 mm]) + rect(100 mm, 3100 mm, center: [2510 mm, -4480 mm]) }}
  rim = extrude(rim_plan, 145 mm)
  sketch legs_plan on xy(-400 mm) {{ o = repeat(rect(130 mm, 130 mm), at: [[-2440 mm, -5900 mm], [0, -5900 mm], [2440 mm, -5900 mm], [-2440 mm, -4100 mm], [2440 mm, -4100 mm]]) }}
  legs = extrude(legs_plan, {400 + BASE - 60} mm)
  // Two broad steps down to the ground.
  sketch steps_plan on xy {{ o = rect(1800 mm, 340 mm, center: [0, -6200 mm]) }}
  high = extrude(steps_plan, 50 mm, from: 250 mm)
  sketch low_plan on xy {{ o = rect(1800 mm, 340 mm, center: [0, -6520 mm]) }}
  low = extrude(low_plan, 50 mm, from: 100 mm)
  sketch sides_plan on yz(820 mm) {{ o = polygon([[-6040 mm, -400 mm], [-6040 mm, 380 mm], [-6090 mm, 255 mm], [-6340 mm, 255 mm], [-6400 mm, 105 mm], [-6660 mm, 105 mm], [-6660 mm, -400 mm]]) }}
  side = extrude(sides_plan, 60 mm)
  other = mirror(side, across: yz)''')
TOP = BASE + 1000
def fence(nm, a, b, posts, wires=3):
    ax = 0 if a[1] == b[1] else 1; L = abs(b[ax] - a[ax]); m = [(p + q) / 2 for p, q in zip(a, b)]
    r = lambda t: f'rect({L:.0f} mm, {t} mm, center: {pts([m])[1:-1]})' if ax == 0 else f'rect({t} mm, {L:.0f} mm, center: {pts([m])[1:-1]})'
    s = f'''  sketch {nm}_top_plan on xy({TOP - 50} mm) {{ o = {r(90)} }}
  {nm}_top = extrude({nm}_top_plan, 50 mm)
  sketch {nm}_posts_plan on xy({BASE - 60} mm) {{ o = repeat(rect(64 mm, 64 mm), at: row(from: {pts([a])[1:-1]}, to: {pts([b])[1:-1]}, count: {posts})) }}
  {nm}_posts = extrude({nm}_posts_plan, {TOP - BASE + 20} mm)
'''
    for k in range(wires): s += f'  sketch {nm}_w{k}_plan on xy({BASE + 200 + 240 * k} mm) {{ o = {r(20)} }}\n  {nm}_w{k} = extrude({nm}_w{k}_plan, 20 mm)\n'
    return s
part('fence', 'Deck railing', '#f1ede4', STEEL, 'weld then coat', '\n  // Open in the middle, over the steps.\n' + fence('front_l', (-2540, -5990), (-960, -5990), 3) + fence('front_r', (960, -5990), (2540, -5990), 3) + fence('side_l', (-2540, -5990), (-2540, -3000), 4) + fence('side_r', (2540, -5990), (2540, -3000), 4))
part('porch_light', 'Lamp over the door', '#ffe0a0', GLASS, 'mold as "Pressed glass"', f'''
  sketch hood_plan on yz {{ o = polygon([[-3380 mm, {BASE + 2560} mm], [-3380 mm, {BASE + 2500} mm], [-3600 mm, {BASE + 2420} mm], [-3600 mm, {BASE + 2450} mm]]) }}
  hood = extrude(hood_plan, 460 mm, both: true)
  sketch bulb_plan on xy({BASE + 2400} mm) {{ o = rect(300 mm, 70 mm, center: [0, -3500 mm]) }}
  bulb = extrude(bulb_plan, 55 mm)''')

# ---- 망원경 (원점은 삼각대 바닥) ----
AX = 1400                     # 고도 축 높이
legs = ''
for i in range(3):
    a = math.radians(90 + 120 * i + 0); d = (math.cos(a), math.sin(a)); s = (-d[1], d[0], 0)
    foot = (d[0] * 560, d[1] * 560, 20); head = (d[0] * 105, d[1] * 105, 1130)
    for q, sg in (('l', -1), ('r', 1)): legs += rod(f'leg_{i}{q}', (foot[0] + s[0] * sg * 12, foot[1] + s[1] * sg * 12, foot[2]), (head[0] + s[0] * sg * 52, head[1] + s[1] * sg * 52, head[2]), 'rect(26 mm, 44 mm)', s)
    k = .52; m = [p + (q_ - p) * k for p, q_ in zip(foot, head)]
    legs += rod(f'tie_{i}', (m[0], m[1], m[2]), (0, 0, m[2] - 40), 'rect(16 mm, 60 mm)', (0, 0, 1))
part('tri_legs', 'Tripod legs', '#9a6a3f', OAK, 'router', '  // Three legs, each of two oak strips, with a tray bar to the middle.\n' + legs)
part('tri_metal', 'Tripod head and mount', '#b8934a', BRASS, 'cast then turn', f'''
  // The round head on the legs, the turning column, and the fork that holds the tube's axis.
  sketch head_plan on xy(1090 mm) {{ o = ngon(12, across: 270 mm) }}
  head = extrude(head_plan, 70 mm)
  soft = chamfer(edges(head.top), 16 mm)
  sketch column_plan on xy(1150 mm) {{ o = ngon(10, across: 110 mm) }}
  column = extrude(column_plan, 90 mm)
  sketch yoke_plan on xz(-45 mm) {{ o = polygon([[-150 mm, 1215 mm], [150 mm, 1215 mm], [150 mm, {AX + 40} mm], [118 mm, {AX + 60} mm], [96 mm, {AX + 40} mm], [96 mm, 1262 mm], [-96 mm, 1262 mm], [-96 mm, {AX + 40} mm], [-118 mm, {AX + 60} mm], [-150 mm, {AX + 40} mm]]) }}
  yoke = extrude(yoke_plan, 90 mm)
  frame left_at = place(origin: [-190 mm, 0, {AX} mm], z: [1, 0, 0], x: [0, 1, 0])
  sketch left_plan on left_at {{ o = ngon(10, across: 86 mm) }}
  left_knob = extrude(left_plan, 44 mm)
  right_knob = mirror(left_knob, across: yz)
  sketch tray_plan on xy(545 mm) {{ o = ngon(12, across: 250 mm) }}
  tray = extrude(tray_plan, 16 mm)
''' + ''.join(f'''  sketch shoe_{i}_plan on xy {{ o = move(ngon(6, across: 90 mm), by: [{math.cos(math.radians(90 + 120 * i)) * 562:.2f} mm, {math.sin(math.radians(90 + 120 * i)) * 562:.2f} mm]) }}
  shoe_{i} = extrude(shoe_{i}_plan, 46 mm)
''' for i in range(3)).rstrip())
def turned(nm, prof, n=16, sharp=()):
    """경통 축(-Y가 앞)을 따라 둥근 단면을 잇는다. prof: (앞쪽 거리, 반지름)"""
    s = ''
    for i, (y, r) in enumerate(prof): s += f'  frame {nm}{i}_at = place(origin: [0, {-y:.2f} mm, 0], z: [0, -1, 0], x: [1, 0, 0])\n  sketch {nm}{i} on {nm}{i}_at {{ o = ngon({n}, across: {2 * r:.2f} mm) }}\n'
    for i in range(len(prof) - 1):
        if prof[i][0] != prof[i + 1][0]: s += f'  {nm}_{i} = loft([{nm}{i}, {nm}{i + 1}])\n'
    return s
part('tube', 'Telescope tube', '#f3efe4', ALU, 'form then coat', '  // The long white tube. The axis lies in the origin and the front looks toward -Y.\n' + turned('t', [(-560, 66), (760, 66)], 18))
part('tube_brass', 'Brass fittings of the telescope', '#b8934a', BRASS, 'turn', '  // Rings, the dew cap\'s bands, the tail piece and the eyepiece, and the axis pin.\n'
     + turned('a', [(700, 70), (735, 70)], 18) + turned('b', [(1010, 90), (1040, 90)], 18) + turned('c', [(-600, 48), (-560, 72)], 18) + turned('c2_', [(-560, 72), (-520, 72)], 18) + turned('d', [(-770, 33), (-600, 33)], 14)
     + turned('e', [(120, 74), (165, 74)], 18) + turned('f', [(-165, 74), (-120, 74)], 18) + '''  frame pin_at = place(origin: [-100 mm, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  sketch pin_plan on pin_at { o = ngon(10, across: 60 mm) }
  pin = extrude(pin_plan, 200 mm)
  // The focus knobs.
  frame knob_at = place(origin: [-95 mm, 660 mm, -30 mm], z: [1, 0, 0], x: [0, 1, 0])
  sketch knob_plan on knob_at { o = ngon(8, across: 20 mm) }
  shaft = extrude(knob_plan, 190 mm)
  frame wheel_at = place(origin: [-105 mm, 660 mm, -30 mm], z: [1, 0, 0], x: [0, 1, 0])
  sketch wheel_plan on wheel_at { o = ngon(10, across: 52 mm) }
  wheel = extrude(wheel_plan, 26 mm)
  wheel_too = mirror(wheel, across: yz)''')
part('dew_cap', 'Dew cap', '#2f4766', ALU, 'form then coat', '  // The wider hood round the front lens.\n' + turned('t', [(735, 84), (1010, 84)], 18) + '''  frame mouth_at = place(origin: [0, -1041 mm, 0], z: [0, -1, 0], x: [1, 0, 0])''')
part('lens', 'Front lens', '#7f93b8', GLASS, 'grind', '  // The coated lens, seen a little inside the hood.\n' + turned('t', [(1000, 78), (1042, 78)], 18))
part('eyepiece', 'Star diagonal and eyepiece', '#26282c', ALU, 'turn', '  // The bent end piece that people look into from above.\n' + turned('t', [(-830, 30), (-765, 30)], 10)
     + '''  sketch block_plan on yz(-34 mm) { o = polygon([[800 mm, -34 mm], [872 mm, -34 mm], [872 mm, 10 mm], [846 mm, 38 mm], [800 mm, 38 mm]]) }
  block = extrude(block_plan, 68 mm)
  sketch eye0 on xy(30 mm) { o = move(ngon(10, across: 48 mm), by: [0, 836 mm]) }
  sketch eye1 on xy(100 mm) { o = move(ngon(10, across: 48 mm), by: [0, 836 mm]) }
  sketch eye2 on xy(128 mm) { o = move(ngon(10, across: 64 mm), by: [0, 836 mm]) }
  neck = loft([eye0, eye1])
  cup = loft([eye1, eye2])''')
part('finder', 'Finder scope', '#f3efe4', ALU, 'turn', '  // A small second telescope on top for aiming.\n' + ''.join(f'''  frame g{i}_at = place(origin: [0, {-y} mm, 118 mm], z: [0, -1, 0], x: [1, 0, 0])
  sketch g{i} on g{i}_at {{ o = ngon(10, across: {2 * r} mm) }}
''' for i, (y, r) in enumerate([(-560, 15), (-300, 15), (-200, 22), (-160, 22)])) + '''  g_a = loft([g0, g1])
  g_b = loft([g1, g2])
  g_c = loft([g2, g3])
  sketch feet_plan on xz(-250 mm) { o = rect(16 mm, 60 mm, center: [0, 80 mm]) }
  foot = extrude(feet_plan, 20 mm)
  sketch feet_too_plan on xz(-480 mm) { o = rect(16 mm, 60 mm, center: [0, 80 mm]) }
  foot_too = extrude(feet_too_plan, 20 mm)''')

house = 'footing wall cap_band rail door door_leaf port_glass dome slit_frame shutters slit_gate big_tube big_mount deck deck_frame fence porch_light'.split()
tele = 'tri_legs tri_metal'.split(); tubes = 'tube tube_brass dew_cap lens eyepiece finder'.split()
RIBS = [60, 90, 120, 150, 180, -60, -90, -120, -150]; SHORT = [30, -30]
place_ = lambda n, o, z=(0, 0, 1), x=(1, 0, 0): f'  frame {n} = place(origin: {pts([o])[1:-1]}, z: {vec(z)}, x: {vec(x)})\n'
asm = 'partdown 3\nassembly "Sunrise observatory" {\n' + ''.join(f'  use {n} = part("{n}.part")\n' for n in house + tele + tubes) + f'  use dome_ribs = part("dome_ribs.part", copies: {len(RIBS)})\n  use short_ribs = part("short_ribs.part", copies: 2)\n  use windows = part("window.part", copies: 4)\n  use panes = part("pane.part", copies: 4)\n'
asm += place_('ground', (0, 0, 0)) + place_('beside', (9000, 0, 0)) + place_('altitude', (9000, 0, AX))
for n in house: asm += f'  joint {n}_joint = fixed(ground, {n}.base, same_way: true)\n'
for n in tele: asm += f'  joint {n}_joint = fixed(beside, {n}.base, same_way: true)\n'
for n in tubes: asm += f'  joint {n}_joint = fixed(altitude, {n}.base, same_way: true)\n'
for i, a in enumerate(RIBS): t = math.radians(a); asm += place_(f'rib_at_{i}', (0, 0, 0), x=(math.cos(t), math.sin(t), 0)) + f'  joint rib_joint_{i} = fixed(rib_at_{i}, dome_ribs[{i}].base, same_way: true)\n'
for i, a in enumerate(SHORT): t = math.radians(a); asm += place_(f'short_at_{i}', (0, 0, 0), x=(math.cos(t), math.sin(t), 0)) + f'  joint short_joint_{i} = fixed(short_at_{i}, short_ribs[{i}].base, same_way: true)\n'
for i, a in enumerate(WIN): t = math.radians(a); asm += place_(f'win_at_{i}', (3330 * math.sin(t), -3330 * math.cos(t), BASE + 1450), x=(math.cos(t), math.sin(t), 0)) + f'  joint win_joint_{i} = fixed(win_at_{i}, windows[{i}].base, same_way: true)\n  joint pane_joint_{i} = fixed(win_at_{i}, panes[{i}].base, same_way: true)\n'
w('main.asm', asm + '}\n')
json.dump({"v": 1, "createdOnFiles": {"v": 1, "at": "2026-12-28T18:00:00Z"}, "title": "해돋이 천문대와 망원경", "units": "engineering", "couldInjure": True, "risks": [], "suggest": []}, open(P + 'design.json', 'w'), ensure_ascii=False)
open(P + 'manifest.txt', 'w').write('{"kernel":3,"assets":1}')
