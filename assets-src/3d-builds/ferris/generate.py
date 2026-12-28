"""대관람차: 3D Builds(Partdown) 부품을 쓰는 생성기. 단위 mm, 앞(바다)이 -Y, 위가 +Z. 사용법: python3 generate.py <root>
바퀴 축은 Y 방향(glTF의 Z). 허브 높이 14 m, 바퀴 지름 24 m, 캐빈은 반지름 11.2 m에 12개."""
import json, sys, os, glob, math
P = sys.argv[1] + '/project/'; os.makedirs(P, exist_ok=True)
for f in glob.glob(P + '*.part.txt') + glob.glob(P + '*.asm.txt'): os.remove(f)
def w(name, text): open(P + name + '.txt', 'w').write(text)
def part(name, title, color, material, made, body):
    w(name + '.part', f'partdown 3\npart "{title}" {{\n  material {material}\n  color "{color}"\n  made by {made}\n{body}\n  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}}\n')
def pts(ps): return '[' + ', '.join('[' + ', '.join(f'{v:.2f} mm' for v in p) + ']' for p in ps) + ']'
def vec(v): return '[' + ', '.join(f'{x:.10f}' for x in v) + ']'
def bar(name, a, b, sect, side=(0, 1, 0)):
    """두 점을 잇는 곧은 막대. sect는 단면, side는 단면 x의 대강의 방향."""
    a = [round(v, 2) for v in a]; b = [round(v, 2) for v in b]
    d = [q - p for p, q in zip(a, b)]; n = math.sqrt(sum(v * v for v in d)); d = [v / n for v in d]
    k = sum(p * q for p, q in zip(d, side)); x = [s - k * v for s, v in zip(side, d)]; q = math.sqrt(sum(v * v for v in x)); x = [v / q for v in x]
    return f'''  frame {name}_at = place(origin: {pts([a])[1:-1]}, z: {vec(d)}, x: {vec(x)})
  sketch {name}_plan on {name}_at {{ o = {sect} }}
  {name} = extrude({name}_plan, {n:.1f} mm)
'''
STEEL = '"Steel" (density: 7850 kg/m3)'; CONC = '"Concrete" (density: 2400 kg/m3)'; DECK = '"Larch decking" (density: 590 kg/m3)'; ALU = '"6061-T6"'
HUB, R, PIN = 14000, 12000, 11200   # 허브 높이, 바퀴 반지름, 캐빈을 매다는 반지름
Y = 1000                            # 두 테가 가운데에서 떨어진 거리
LEG = 2050                          # 다리가 허브에서 떨어진 거리

# ---- 받침대 ----
leg = ''; k = 0
part('leg', 'One splayed leg pair', '#f1efe9', STEEL, 'weld then coat', '''
  // Two tapered legs that meet under the hub, braced by cross ties. This is the seaward side.
''' + f'''  sketch frame_plan on xz({LEG - 160} mm) {{
    left_leg = polygon({pts([(-6150, -100), (-5650, -100), (-130, HUB + 200), (-390, HUB + 200)])})
    right_leg = polygon({pts([(6150, -100), (5650, -100), (130, HUB + 200), (390, HUB + 200)])})
  }}
  legs = extrude(frame_plan, 320 mm)
  soft = chamfer(edges(legs.start) + edges(legs.end), 60 mm)
  sketch ties_plan on xz({LEG - 80} mm) {{
    low = rect(8000 mm, 220 mm, center: [0, 5200 mm])
    mid = rect(4600 mm, 200 mm, center: [0, 8900 mm])
    high = rect(2100 mm, 180 mm, center: [0, 11600 mm])
    brace_a = stroke([[-3720 mm, 5250 mm], [1950 mm, 8850 mm]], width: 130 mm)
    brace_b = stroke([[3720 mm, 5250 mm], [-1950 mm, 8850 mm]], width: 130 mm)
    brace_c = stroke([[-2050 mm, 8950 mm], [900 mm, 11560 mm]], width: 110 mm)
    brace_d = stroke([[2050 mm, 8950 mm], [-900 mm, 11560 mm]], width: 110 mm)
  }}
  ties = extrude(ties_plan, 160 mm)''')
part('footing', 'Leg footing', '#b9b2a6', CONC, 'cast', '''
  // A stepped block that reaches 400 mm into the ground, with the leg's base plate and bolts.
  sketch a_plan on xy(-400 mm) { o = rect(1700 mm, 1300 mm) }
  block = extrude(a_plan, 700 mm)
  soft = chamfer(edges(block.top, block.sides), 60 mm)
  sketch plate_plan on xy(300 mm) { o = rect(1000 mm, 760 mm) }
  plate = extrude(plate_plan, 40 mm)
  sketch bolts_plan on xy(330 mm) { o = repeat(ngon(6, across: 80 mm), at: grid(center: [0, 0], count: [2, 2], step: [840 mm, 600 mm])) }
  bolts = extrude(bolts_plan, 70 mm)''')
part('bearing', 'Hub bearing and axle', '#d8d5cd', STEEL, 'cast then turn', f'''
  // The axle through both leg heads, with a round bearing housing on each.
  frame axis_at = place(origin: [0, {LEG + 330} mm, {HUB} mm], z: [0, -1, 0], x: [1, 0, 0])
  sketch axle_plan on axis_at {{ o = ngon(16, across: 380 mm) }}
  axle = extrude(axle_plan, {2 * LEG + 660} mm)
  sketch house_plan on xz({LEG - 230} mm) {{ o = move(ngon(20, across: 1080 mm), by: [0, {HUB} mm]) }}
  house = extrude(house_plan, 460 mm)
  soft = chamfer(edges(house.start) + edges(house.end), 70 mm)
  sketch cap_plan on xz({LEG + 230} mm) {{ o = move(ngon(16, across: 620 mm), by: [0, {HUB} mm]) }}
  cap = extrude(cap_plan, 120 mm)
  soft_too = chamfer(edges(cap.end), 50 mm)
  other = mirror(house + soft + cap + soft_too, across: xz)''')
DW, D0, D1, DH = 3900, -1650, 1650, 250      # 승강장: 반폭, 뒤 끝, 앞 끝(바다 쪽), 높이
part('deck', 'Boarding platform', '#a98d6c', DECK, 'saw', f'''
  // Twenty-two planks with fine gaps.
  sketch planks_plan on xy({DH - 60} mm) {{ planks = repeat(rect({2 * DW} mm, 141 mm), at: row(from: [0, {D0 + 75} mm], to: [0, {D1 - 75} mm], count: 22)) }}
  planks = extrude(planks_plan, 60 mm)''')
part('deck_base', 'Platform base and steps', '#cfcac0', CONC, 'cast', f'''
  sketch base_plan on xy(-400 mm) {{ o = rect({2 * DW - 160} mm, {D1 - D0 - 160} mm) }}
  block = extrude(base_plan, {DH + 400 - 75} mm)
  sketch rim_plan on xy({DH - 130} mm) {{ o = rect({2 * DW + 60} mm, {D1 - D0 + 60} mm) - rect({2 * DW - 200} mm, {D1 - D0 - 200} mm) }}
  rim = extrude(rim_plan, 66 mm)
  // One low step along the seaward edge in the middle, and one at the back.
  sketch steps_plan on yz {{
    front = polygon({pts([(-D1 + 40, -400), (-D1 + 40, 125), (-D1 - 380, 125), (-D1 - 380, -400)])})
    back = polygon({pts([(-D0 - 40, -400), (-D0 - 40, 125), (-D0 + 380, 125), (-D0 + 380, -400)])})
  }}
  steps = extrude(steps_plan, 2400 mm, both: true)''')
RH = DH + 1000
def fence(name, a, b, n):
    """난간 한 줄: 윗대와 아랫대, 기둥, 가는 살."""
    ax = 0 if a[1] == b[1] else 1; L = abs(b[ax] - a[ax]); m = [(p + q) / 2 for p, q in zip(a, b)]
    r = lambda t: f'rect({L:.0f} mm, {t} mm, center: {pts([m])[1:-1]})' if ax == 0 else f'rect({t} mm, {L:.0f} mm, center: {pts([m])[1:-1]})'
    return f'''  sketch {name}_top_plan on xy({RH - 60} mm) {{ o = {r(76)} }}
  {name}_top = extrude({name}_top_plan, 60 mm)
  sketch {name}_low_plan on xy({DH + 90} mm) {{ o = {r(40)} }}
  {name}_low = extrude({name}_low_plan, 40 mm)
  sketch {name}_posts_plan on xy({DH - 20} mm) {{ o = repeat(rect(70 mm, 70 mm), at: row(from: {pts([a])[1:-1]}, to: {pts([b])[1:-1]}, count: {n[0]})) }}
  {name}_posts = extrude({name}_posts_plan, {RH - DH - 20} mm)
  sketch {name}_bars_plan on xy({DH + 100} mm) {{ o = repeat(rect(24 mm, 24 mm), at: row(from: {pts([[p + (q - p) * .5 / n[1] for p, q in zip(a, b)]])[1:-1]}, to: {pts([[q - (q - p) * .5 / n[1] for p, q in zip(a, b)]])[1:-1]}, count: {n[1]})) }}
  {name}_bars = extrude({name}_bars_plan, {RH - DH - 150} mm)
'''
e = 60
part('fence', 'Platform railing', '#f1efe9', STEEL, 'weld then coat', '\n  // Open in the middle, front and back, where people step on.\n' +
     fence('front_l', (-DW + e, -D1 + e), (-1230, -D1 + e), (3, 17)) + fence('front_r', (1230, -D1 + e), (DW - e, -D1 + e), (3, 17)) +
     fence('back_l', (-DW + e, -D0 - e), (-1230, -D0 - e), (3, 17)) + fence('back_r', (1230, -D0 - e), (DW - e, -D0 - e), (3, 17)) +
     fence('side_l', (-DW + e, -D1 + e), (-DW + e, -D0 - e), (3, 20)) + fence('side_r', (DW - e, -D1 + e), (DW - e, -D0 - e), (3, 20)))

# ---- 바퀴 (허브 중심이 원점) ----
N = 96
part('rim', 'Wheel ring truss, one side', '#f4f2ec', STEEL, 'bend then weld then coat', f'''
  // An outer and an inner ring.
  sketch rings_plan on xz({Y - 75} mm) {{
    outer = ngon({N}, across: {2 * R} mm) - ngon({N}, across: {2 * R - 300} mm)
    inner = ngon({N}, across: {2 * (PIN - 420) + 200} mm) - ngon({N}, across: {2 * (PIN - 420) - 10} mm)
  }}
  rings = extrude(rings_plan, 150 mm)''')
part('lacing', 'Wheel ring lacing, one side', '#f4f2ec', STEEL, 'saw then weld', f'''
  // The zigzag of flat bars between the two rings.
  sketch zig_plan on xz({Y - 40} mm) {{ zig = spin(stroke({pts([(-(R - 160) * math.sin(math.radians(5)), (R - 160) * math.cos(math.radians(5))), (0, PIN - 400), ((R - 160) * math.sin(math.radians(5)), (R - 160) * math.cos(math.radians(5)))])}, width: 84 mm), count: 36) }}
  zig = extrude(zig_plan, 80 mm)''')
part('spokes', 'Wheel spokes, one side', '#f4f2ec', STEEL, 'weld then coat', f'''
  // Twelve strong spokes that carry the cabins, narrowing outward, and twelve thin pairs between them.
  sketch main_plan on xz({Y - 55} mm) {{ main = spin(polygon({pts([(-120, 700), (120, 700), (74, PIN - 330), (-74, PIN - 330)])}), count: 12) }}
  main = extrude(main_plan, 110 mm)
  sketch thin_plan on xz({Y - 25} mm) {{ thin = spin(turn(stroke({pts([(-330, 800), (0, PIN - 400)])}, width: 46 mm) + stroke({pts([(330, 800), (0, PIN - 400)])}, width: 46 mm), 15 deg), count: 12) }}
  thin = extrude(thin_plan, 50 mm)
''')
part('mid_ring', 'Mid ring, one side', '#f4f2ec', STEEL, 'bend then coat', f'''
  // The ring that steadies the spokes.
  sketch mid_plan on xz({Y - 40} mm) {{ o = ngon(48, across: 12400 mm) - ngon(48, across: 12220 mm) }}
  mid = extrude(mid_plan, 80 mm)''')
part('axle_pins', 'Cabin pins and cross ties', '#e9e5dc', STEEL, 'saw then weld', f'''
  // A round pin across the two rings for each cabin, and square ties between them on the outer ring.
  sketch pins_plan on xz({-Y - 90} mm) {{ pins = spin(move(ngon(8, across: 110 mm), by: [0, {PIN} mm]), count: 12) }}
  pins = extrude(pins_plan, {2 * Y + 180} mm)
  sketch ties_plan on xz({-Y} mm) {{ ties = spin(turn(rect(110 mm, 110 mm, center: [0, {R - 75} mm]), 15 deg), count: 12) }}
  ties = extrude(ties_plan, {2 * Y} mm)
''')
part('gussets', 'Cabin pin plates, one side', '#ef8a5a', STEEL, 'laser then coat', f'''
  // The plates on the rings that hold the cabin pins.
  sketch gusset_plan on xz({Y - 62} mm) {{ g = spin(polygon({pts([(-330, PIN - 330), (330, PIN - 330), (210, PIN + 160), (170, R - 60), (-170, R - 60), (-210, PIN + 160)])}), count: 12) }}
  gusset = extrude(gusset_plan, 124 mm)''')
part('hub', 'Hub drum', '#e9e5dc', STEEL, 'cast then turn', f'''
  // The drum that turns on the axle, with a wide flange on each side for the spokes.
  frame hub_at = place(origin: [0, {Y + 90} mm, 0], z: [0, -1, 0], x: [1, 0, 0])
  sketch drum_plan on hub_at {{ o = ngon(24, across: 940 mm) }}
  drum = extrude(drum_plan, {2 * Y + 180} mm)
  sketch flange_plan on xz({Y - 90} mm) {{ o = ngon(24, across: 2100 mm) }}
  flange = extrude(flange_plan, 180 mm)
  soft = chamfer(edges(flange.start) + edges(flange.end), 40 mm)
  other = mirror(flange + soft, across: xz)''')
def rays(n, r0, r1, a): return f'spin(polygon({pts([(-r0 * math.sin(math.radians(a)), r0 * math.cos(math.radians(a))), (r0 * math.sin(math.radians(a)), r0 * math.cos(math.radians(a))), (0, r1)])}), count: {n})'
part('sunburst', 'Sunrise medallion', '#f0b45c', ALU, 'laser then coat', f'''
  // A round sun with two sets of rays, on the hub's face.
  sketch long_plan on xz({Y + 88} mm) {{ o = {rays(12, 880, 2050, 6.5)} + ngon(24, across: 1840 mm) }}
  long = extrude(long_plan, 34 mm)
  sketch short_plan on xz({Y + 88} mm) {{ o = turn({rays(12, 860, 1560, 6.5)}, 15 deg) }}
  short = extrude(short_plan, 44 mm)
  sketch disc0 on xz({Y + 120} mm) {{ o = ngon(24, across: 1420 mm) }}
  sketch disc1 on xz({Y + 210} mm) {{ o = ngon(24, across: 1080 mm) }}
  sun = loft([disc0, disc1])''')

# ---- 캐빈 (매단 축이 원점. 안에서 둘이 나란히 앞(-Y, 바다)을 본다) ----
CW, CD, FL = 1560, 1420, -2300        # 폭, 깊이, 바닥 윗면
RF = -470                             # 지붕 아래
shape = lambda gx, gy, c: f'rect({CW - 2 * gx} mm, {CD - 2 * gy} mm, corner: {c} mm)'
part('cab_floor', 'Cabin floor', '#efe9dd', ALU, 'bend then weld', f'''
  sketch pan0 on xy({FL - 130} mm) {{ o = {shape(150, 150, 120)} }}
  sketch pan1 on xy({FL - 40} mm) {{ o = {shape(0, 0, 200)} }}
  pan = loft([pan0, pan1])
  sketch rim_plan on xy({FL - 40} mm) {{ o = {shape(0, 0, 200)} }}
  rim = extrude(rim_plan, 40 mm)''')
part('cab_wall', 'Cabin panels', '#ef8a5a', ALU, 'form then coat', f'''
  // The waist-high body, open at the front for the door.
  sketch wall_plan on xy({FL - 10} mm) {{ o = {shape(8, 8, 192)} - {shape(52, 52, 150)} - rect(800 mm, 300 mm, center: [0, {-CD / 2} mm]) }}
  wall = extrude(wall_plan, 830 mm)''')
part('cab_door', 'Cabin door', '#f6d9b0', ALU, 'form then coat', f'''
  // A waist-high door in the front, with a sun badge and a pull.
  frame front_at = place(origin: [0, {-CD / 2 + 50} mm, 0], z: [0, -1, 0], x: [1, 0, 0])
  sketch leaf_plan on front_at {{ o = rect(784 mm, 780 mm, center: [0, {FL + 420} mm], corner: 40 mm) }}
  leaf = extrude(leaf_plan, 48 mm)
  sketch badge_plan on front_at {{ o = move(ngon(14, across: 300 mm), by: [0, {FL + 440} mm]) - rect(500 mm, 300 mm, center: [0, {FL + 250} mm]) }}
  badge = extrude(badge_plan, 62 mm)
  sketch wave_plan on front_at {{ o = rect(420 mm, 34 mm, center: [0, {FL + 368} mm]) + rect(300 mm, 34 mm, center: [0, {FL + 306} mm]) }}
  wave = extrude(wave_plan, 62 mm)
  sketch pull_plan on front_at {{ o = rect(30 mm, 150 mm, center: [310 mm, {FL + 650} mm]) }}
  pull = extrude(pull_plan, 90 mm)''')
px, py = CW / 2 - 95, CD / 2 - 95
part('cab_frame', 'Cabin posts and rails', '#f7f3ea', STEEL, 'bend then weld then coat', f'''
  // Four posts, a rounded rail at the waist, and the arch that hangs the cabin from its pin.
  sketch posts_plan on xy({FL} mm) {{ o = repeat(rect(56 mm, 56 mm), at: [[{px} mm, {py} mm], [{-px} mm, {py} mm], [{px} mm, {-py} mm], [{-px} mm, {-py} mm]]) }}
  posts = extrude(posts_plan, {RF - FL + 20} mm)
  sketch rail_plan on xy({FL + 815} mm) {{ o = {shape(0, 0, 200)} - {shape(66, 66, 140)} }}
  rail = extrude(rail_plan, 46 mm)
  // The hanger yoke: two plates that rise from the roof to the pin, with a sleeve on the pin.
  sketch yoke_plan on yz(-40 mm) {{ o = polygon({pts([(-330, RF + 330), (330, RF + 330), (110, 60), (-110, 60)])}) - polygon({pts([(-190, RF + 320), (190, RF + 320), (50, -80), (-50, -80)])}) }}
  yoke = extrude(yoke_plan, 80 mm)
  frame sleeve_at = place(origin: [0, 230 mm, 0], z: [0, -1, 0], x: [1, 0, 0])
  sketch sleeve_plan on sleeve_at {{ o = ngon(10, across: 190 mm) }}
  sleeve = extrude(sleeve_plan, 460 mm)''')
part('cab_roof', 'Cabin roof', '#f3a45f', ALU, 'spin then coat', f'''
  // A soft round-cornered dome with a small lip.
  sketch r0 on xy({RF - 20} mm) {{ o = {shape(-70, -70, 270)} }}
  sketch r1 on xy({RF + 50} mm) {{ o = {shape(-70, -70, 270)} }}
  sketch r2 on xy({RF + 190} mm) {{ o = {shape(110, 110, 250)} }}
  sketch r3 on xy({RF + 290} mm) {{ o = {shape(360, 340, 200)} }}
  sketch r4 on xy({RF + 335} mm) {{ o = {shape(570, 500, 100)} }}
  lip = loft([r0, r1])
  low = loft([r1, r2])
  mid = loft([r2, r3])
  top = loft([r3, r4])
  sketch under on xy({RF - 20} mm) {{ o = {shape(-20, -20, 220)} }}
  hollow = cut(under, depth: -1 mm)'''.replace(f'''
  sketch under on xy({RF - 20} mm) {{ o = {shape(-20, -20, 220)} }}
  hollow = cut(under, depth: -1 mm)''', ''))
part('cab_bench', 'Cabin bench', '#8c4a33', '"Leather" (density: 500 kg/m3)', 'sew', f'''
  // One bench along the back wall for two, both facing the sea.
  sketch seat_plan on xy({FL + 330} mm) {{ o = rect(1330 mm, 470 mm, center: [0, 375 mm], corner: 60 mm) }}
  seat = extrude(seat_plan, 110 mm)
  soft = chamfer(edges(seat.top), 30 mm)
  sketch back_plan on yz {{ o = polygon({pts([(560, FL + 420), (640, FL + 420), (652, FL + 800), (610, FL + 830), (575, FL + 800)])}) }}
  back = extrude(back_plan, 1290 mm, both: true)
  sketch box_plan on xy({FL - 5} mm) {{ o = rect(1300 mm, 390 mm, center: [0, 435 mm]) }}
  box = extrude(box_plan, 340 mm)''')

# ---- 전구 ----
part('bulb', 'Festoon bulb', '#ffe1a0', '"Glass" (density: 2500 kg/m3)', 'mold as "Blown glass"', '''
  // One small faceted cap lamp, flat at the back, facing -Y.
  sketch foot on xz { o = ngon(6, across: 120 mm) }
  lamp = loft([foot], to: [0, -75 mm, 0])''')

single = 'bearing deck deck_base fence rim lacing spokes mid_ring axle_pins gussets hub sunburst cab_floor cab_wall cab_door cab_frame cab_roof cab_bench bulb'.split()
wheel = 'rim lacing spokes mid_ring axle_pins gussets hub sunburst'.split(); cab = [n for n in single if n.startswith('cab_')]
place_ = lambda n, o, z=(0, 0, 1), x=(1, 0, 0): f'  frame {n} = place(origin: {pts([o])[1:-1]}, z: {vec(z)}, x: {vec(x)})\n'
asm = 'partdown 3\nassembly "Sunrise Ferris wheel" {\n' + ''.join(f'  use {n} = part("{n}.part")\n' for n in single) + '  use leg = part("leg.part", copies: 2)\n  use footing = part("footing.part", copies: 4)\n'
asm += place_('ground', (0, 0, 0)) + place_('back_side', (0, 0, 0), x=(-1, 0, 0)) + place_('center', (0, 0, HUB)) + place_('cabin_pin', (0, 0, HUB - PIN)) + place_('bulb_spot', (0, -Y - 75, HUB + R - 150))
asm += '  joint leg_front = fixed(ground, leg[0].base, same_way: true)\n  joint leg_back = fixed(back_side, leg[1].base, same_way: true)\n'
for i, (x, y) in enumerate([(-5900, -LEG), (5900, -LEG), (-5900, LEG), (5900, LEG)]): asm += place_(f'foot_{i}', (x, y, 0)) + f'  joint foot_joint_{i} = fixed(foot_{i}, footing[{i}].base, same_way: true)\n'
for n in 'bearing deck deck_base fence'.split(): asm += f'  joint {n}_joint = fixed(ground, {n}.base, same_way: true)\n'
asm += '  joint spin_wheel = revolute(center, hub.base, same_way: true, limit: -1..1 deg)\n'.replace('revolute', 'fixed').replace(', limit: -1..1 deg', '')
for n in wheel:
    if n != 'hub': asm += f'  joint {n}_joint = fixed(center, {n}.base, same_way: true)\n'
for n in cab: asm += f'  joint {n}_joint = fixed(cabin_pin, {n}.base, same_way: true)\n'
asm += '  joint bulb_joint = fixed(bulb_spot, bulb.base, same_way: true)\n'
w('main.asm', asm + '}\n')
json.dump({"v": 1, "createdOnFiles": {"v": 1, "at": "2026-12-28T16:00:00Z"}, "title": "해돋이 대관람차", "units": "engineering", "couldInjure": True, "risks": [], "suggest": []}, open(P + 'design.json', 'w'), ensure_ascii=False)
open(P + 'manifest.txt', 'w').write('{"kernel":3,"assets":1}')
