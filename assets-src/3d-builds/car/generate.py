# 3D Builds(Partdown) 자동차. 단위 mm, 앞이 -Y.
import json, sys, os, glob
P=sys.argv[1]+'/project/'
for f in glob.glob(P+'*.part.txt')+glob.glob(P+'*.asm.txt'): os.remove(f)
def w(name,text): open(P+name+'.txt','w').write(text)
BASE='\n  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n'
AX=1010
w('body.part',f'''partdown 3
part "Car body" {{
  material "Steel" (density: 7850 kg/m3)
  color "#7fb9ad"
  made by stamp then weld
  or made by layup, material "Fiberglass" (density: 1850 kg/m3)

  param axle = {AX} mm in 950..1080 mm "Axle distance from the middle"
  param arch = 345 mm in 330..380 mm "Wheel arch radius"
  param cabin_w = 1180 mm in 1100..1240 mm "Cabin width"

  // A soft hull with four swelling fenders, melted into one skin.
  hull = sculpt([
    limb([[0, -1360 mm, 470 mm], [0, -900 mm, 520 mm], [0, -300 mm, 545 mm], [0, 300 mm, 545 mm], [0, 900 mm, 545 mm], [0, 1330 mm, 515 mm]],
      d: [[900 mm, 460 mm, 420 mm], [1120 mm, 500 mm, 560 mm], [1330 mm, 600 mm, 590 mm], [1360 mm, 600 mm, 590 mm], [1240 mm, 560 mm, 590 mm], [960 mm, 500 mm, 460 mm]]),
    slab(polygon([[-1520 mm, 300 mm], [1500 mm, 300 mm], [1500 mm, 520 mm], [760 mm, 780 mm], [-420 mm, 780 mm], [-1500 mm, 560 mm]], corner: 120 mm), 1240 mm, on: yz, round: 260 mm),
    limb([[590 mm, -1330 mm, 500 mm], [605 mm, -1010 mm, 545 mm], [590 mm, -560 mm, 455 mm], [570 mm, -200 mm, 400 mm]],
      d: [[330 mm, 420 mm, 400 mm], [380 mm, 560 mm, 470 mm], [300 mm, 420 mm, 340 mm], [200 mm, 300 mm, 200 mm]], pair: true, blend: 90 mm),
    limb([[585 mm, 520 mm, 450 mm], [610 mm, 1010 mm, 550 mm], [560 mm, 1330 mm, 520 mm]],
      d: [[250 mm, 420 mm, 300 mm], [390 mm, 600 mm, 500 mm], [330 mm, 440 mm, 380 mm]], pair: true, blend: 100 mm),
    limb([[590 mm, -560 mm, 350 mm], [600 mm, 0, 345 mm], [590 mm, 560 mm, 350 mm]], d: [[190 mm, 300 mm, 250 mm]], pair: true, blend: 120 mm),
    raise(limb([[0, -1380 mm, 700 mm], [0, -500 mm, 860 mm]], d: [[60 mm, 120 mm, 260 mm]]), by: 14 mm, blend: 90 mm),
    cut([
      limb([[700 mm, -330 mm, 830 mm], [760 mm, -335 mm, 600 mm], [760 mm, -330 mm, 360 mm], [740 mm, -200 mm, 290 mm], [740 mm, 330 mm, 290 mm], [760 mm, 470 mm, 380 mm], [760 mm, 480 mm, 600 mm], [700 mm, 480 mm, 830 mm]], d: 15 mm, pair: true),
      limb([[-470 mm, -470 mm, 860 mm], [-430 mm, -900 mm, 860 mm], [-330 mm, -1330 mm, 800 mm], [0, -1420 mm, 800 mm], [330 mm, -1330 mm, 800 mm], [430 mm, -900 mm, 860 mm], [470 mm, -470 mm, 860 mm]], d: 13 mm)
    ], on_surface: 0, blend: 4 mm)
  ], blend: 130 mm, detail: 9 mm)

  // A level underside.
  sketch floor_plan on xy(232 mm) {{ all = rect(2200 mm, 4000 mm) }}
  underside = cut(floor_plan, depth: 400 mm)

  // Wheel openings, only as deep as the wheels need.
  sketch arch_r on yz(1000 mm) {{ holes = repeat(circle(r: arch), at: [[-axle, 300 mm], [axle, 300 mm]]) }}
  wells_r = cut(arch_r, depth: 560 mm)
  sketch arch_l on yz(-440 mm) {{ holes = repeat(circle(r: arch), at: [[-axle, 300 mm], [axle, 300 mm]]) }}
  wells_l = cut(arch_l, depth: 560 mm)

  // The open cabin.
  sketch cabin_plan on xy(1000 mm) {{ hole = rect(cabin_w, 940 mm, center: [0, 120 mm], corner: [170 mm, 170 mm, 150 mm, 150 mm]) }}
  cabin = cut(cabin_plan, depth: 690 mm)

  // The air intake in the nose.
  sketch mouth_plan on xz(1800 mm) {{ mouth = rect(520 mm, 120 mm, center: [0, 420 mm], corner: 58 mm) }}
  mouth = cut(mouth_plan, depth: 330 mm)
{BASE}''')
w('trim.part',f'''partdown 3
part "Cabin lining" {{
  material "Leather" (density: 900 kg/m3)
  color "#c08a5b"
  made by thermoform
  or made by layup
  param cabin_w = 1180 mm in 1100..1240 mm "Cabin width"
  sketch plan on xy(306 mm) {{ outline = rect(cabin_w + 6 mm, 946 mm, center: [0, 120 mm], corner: [172 mm, 172 mm, 152 mm, 152 mm]) }}
  tub = extrude(plan, 492 mm)
  hollow = shell(open: tub.top, wall: 26 mm)
  roll = fillet(edges(tub.top), 11 mm)
  // The dashboard, a padded shelf under the windshield.
  sketch dash_plan on yz {{ dash = polygon([[-345 mm, 560 mm], [-345 mm, 812 mm], [-205 mm, 806 mm], [-160 mm, 740 mm], [-190 mm, 600 mm]], corner: [4 mm, 26 mm, 46 mm, 30 mm, 20 mm]) }}
  dash = extrude(dash_plan, cabin_w - 60 mm, both: true)
  // The tunnel between the seats.
  sketch tunnel_plan on xz(-560 mm) {{ hump = rect(150 mm, 170 mm, center: [0, 390 mm], corner: [50 mm, 50 mm, 4 mm, 4 mm]) }}
  tunnel = extrude(tunnel_plan, 800 mm)
{BASE}''')
w('seat.part',f'''partdown 3
part "Seat" {{
  material "Leather" (density: 400 kg/m3)
  color "#e8d3b0"
  made by sew
  or made by mold
  // A soft bench cushion and a leaning back with stitched channels.
  seat = sculpt([
    slab(rect(500 mm, 520 mm, corner: 110 mm), 150 mm, on: xy, round: 110 mm, at: [0, 120 mm, 395 mm]),
    slab(rect(500 mm, 470 mm, corner: 130 mm), 140 mm, on: xz, round: 110 mm, turn: [-13 deg, 0, 0], at: [0, 440 mm, 640 mm], blend: 40 mm),
    cut([
      limb([[-120 mm, -100 mm, 500 mm], [-120 mm, 330 mm, 500 mm]], d: 16 mm, pair: true),
      limb([[0, -100 mm, 500 mm], [0, 330 mm, 500 mm]], d: 16 mm),
      limb([[-120 mm, 330 mm, 520 mm], [-120 mm, 400 mm, 840 mm]], d: 16 mm, pair: true),
      limb([[0, 330 mm, 520 mm], [0, 400 mm, 840 mm]], d: 16 mm)
    ], on_surface: 0, blend: 14 mm)
  ], blend: 30 mm, detail: 7 mm)
{BASE}''')
w('wheel.part','''partdown 3
part "Steering wheel" {
  material "Walnut" (density: 640 kg/m3)
  color "#6b4226"
  made by cnc_router then sand
  or made by injection_mold
  param d = 330 mm in 300..380 mm "Rim diameter"
  sketch rim_plan on xz { ring = circle(d: 26 mm, center: [d / 2, 0]) }
  rim = revolve(rim_plan, axis: y)
  sketch hub_plan on xy(-22 mm) { hub = circle(d: 78 mm) }
  hub = extrude(hub_plan, 30 mm)
  sketch spokes_plan on xy(-9 mm) { spokes = spin(slot(from: [0, 0], to: [d / 2, 0], width: 24 mm, end_width: 17 mm), count: 3) }
  spokes = extrude(spokes_plan, 8 mm)
  column = tube(along: [[0, 0, -10 mm], [0, 0, -260 mm]], d: 34 mm)
  soft = fillet(edges(hub.top, hub.sides), 8 mm)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('tire.part','''partdown 3
part "Tire" {
  material "Rubber" (density: 1100 kg/m3)
  color "#2a2a2d"
  made by mold
  param r = 300 mm in 280..320 mm "Outer radius"
  // The section of the tire, turned around the axle.
  sketch section on xz { ring = path([-78 mm, 196 mm], line([-92 mm, 250 mm]), arc([-62 mm, r - 5 mm], radius: 52 mm, way: cw), line([62 mm, r - 5 mm]), arc([92 mm, 250 mm], radius: 52 mm, way: cw), line([78 mm, 196 mm])) }
  tire = revolve(section, axis: x)
  sketch groove_plan on xz { grooves = repeat(rect(9 mm, 14 mm), at: [[-34 mm, r - 3 mm], [0, r - 3 mm], [34 mm, r - 3 mm]]) }
  grooves = cut(groove_plan, axis: x)
  frame base = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
}
''')
w('rim.part','''partdown 3
part "Wheel rim" {
  material "Steel" (density: 7850 kg/m3)
  color "#efe6d2"
  made by stamp then weld then coat
  or made by cast then machine, material "6061-T6"
  // A dished rim with a white band, and slots near its edge.
  sketch dish on xz { half = polygon([[-70 mm, 0], [-70 mm, 214 mm], [93 mm, 238 mm], [97 mm, 226 mm], [86 mm, 196 mm], [48 mm, 178 mm], [40 mm, 120 mm], [58 mm, 96 mm], [58 mm, 0]], corner: [0, 4 mm, 3 mm, 3 mm, 8 mm, 14 mm, 14 mm, 8 mm, 0]) }
  rim = revolve(dish, axis: x)
  sketch slot_plan on yz(120 mm) { slots = spin(slot(from: [148 mm, -22 mm], to: [148 mm, 22 mm], width: 24 mm), count: 8) }
  slots = cut(slot_plan, depth: 110 mm)
  frame base = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
}
''')
w('cap.part','''partdown 3
part "Hub cap" {
  material "304 stainless"
  color "#d9dde0"
  made by spin then grind
  or made by stamp
  sketch dome on xz { half = path([50 mm, 0], line([84 mm, 0]), arc([58 mm, 88 mm], through: [77 mm, 56 mm]), line([50 mm, 88 mm])) }
  cap = revolve(dome, axis: x)
  frame base = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
}
''')
w('chrome.part',f'''partdown 3
part "Bright trim" {{
  material "304 stainless"
  color "#d9dde0"
  made by bend then weld then grind
  // Bumpers in front and behind, a windshield hoop, and a luggage rack.
  front = tube(along: spline([[-690 mm, -1290 mm, 372 mm], [-600 mm, -1530 mm, 372 mm], [-300 mm, -1640 mm, 372 mm], [0, -1665 mm, 372 mm], [300 mm, -1640 mm, 372 mm], [600 mm, -1530 mm, 372 mm], [690 mm, -1290 mm, 372 mm]]), d: 56 mm)
  rear = tube(along: spline([[-690 mm, 1290 mm, 392 mm], [-600 mm, 1530 mm, 392 mm], [-300 mm, 1625 mm, 392 mm], [0, 1645 mm, 392 mm], [300 mm, 1625 mm, 392 mm], [600 mm, 1530 mm, 392 mm], [690 mm, 1290 mm, 392 mm]]), d: 56 mm)
  hoop = tube(along: [[-585 mm, -330 mm, 760 mm], [-535 mm, -215 mm, 1150 mm], [535 mm, -215 mm, 1150 mm], [585 mm, -330 mm, 760 mm]], d: 30 mm, bend: 70 mm)
  cowl = tube(along: spline([[-585 mm, -330 mm, 800 mm], [-300 mm, -372 mm, 822 mm], [0, -384 mm, 828 mm], [300 mm, -372 mm, 822 mm], [585 mm, -330 mm, 800 mm]]), d: 26 mm)
  rack_a = tube(along: [[-330 mm, 800 mm, 800 mm], [-330 mm, 850 mm, 870 mm], [-330 mm, 1360 mm, 860 mm], [330 mm, 1360 mm, 860 mm], [330 mm, 850 mm, 870 mm], [330 mm, 800 mm, 800 mm]], d: 22 mm, bend: 40 mm)
  sketch slats_plan on xy(856 mm) {{ slats = repeat(rect(16 mm, 520 mm, center: [0, 1100 mm]), at: row(from: [-220 mm, 0], to: [220 mm, 0], count: 5)) }}
  slats = extrude(slats_plan, 9 mm)
  legs = tube(along: [[-330 mm, 1340 mm, 860 mm], [-330 mm, 1390 mm, 660 mm]], d: 18 mm)
  legs_r = tube(along: [[330 mm, 1340 mm, 860 mm], [330 mm, 1390 mm, 660 mm]], d: 18 mm)
  // Grille bars in the air intake.
  sketch bars_plan on xz(1545 mm) {{ bars = repeat(rect(540 mm, 11 mm), at: row(from: [0, 384 mm], to: [0, 456 mm], count: 4)) }}
  bars = extrude(bars_plan, 16 mm, down: true)
  // Side mirrors and door handles.
  stalk = tube(along: [[620 mm, -300 mm, 780 mm], [705 mm, -285 mm, 900 mm]], d: 14 mm)
  sketch mirror_plan on xz(255 mm) {{ glass = circle(d: 124 mm, center: [742 mm, 912 mm]) }}
  mirror_cup = extrude(mirror_plan, 40 mm)
  soft = fillet(edges(mirror_cup.end), 18 mm)
  other = mirror(stalk + mirror_cup + soft, across: yz)
{BASE}''')
w('glass.part',f'''partdown 3
part "Windshield" {{
  material "Glass" (density: 2500 kg/m3)
  color "#cfe6ea"
  made by "float glass" then bend
  let low = [[-560 mm, -322 mm, 800 mm], [-290 mm, -362 mm, 820 mm], [0, -374 mm, 826 mm], [290 mm, -362 mm, 820 mm], [560 mm, -322 mm, 800 mm]]
  let high = [[-520 mm, -217 mm, 1140 mm], [-260 mm, -219 mm, 1142 mm], [0, -220 mm, 1143 mm], [260 mm, -219 mm, 1142 mm], [520 mm, -217 mm, 1140 mm]]
  pane = skin([low, high], thick: 6 mm)
{BASE}''')
w('lamp_ring.part','''partdown 3
part "Headlight ring" {
  material "304 stainless"
  color "#d9dde0"
  made by spin then grind
  sketch ring_plan on xz { half = polygon([[92 mm, -60 mm], [122 mm, -60 mm], [126 mm, 16 mm], [112 mm, 30 mm], [98 mm, 18 mm]], corner: [0, 0, 10 mm, 8 mm, 4 mm]) }
  ring = revolve(ring_plan, axis: y)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('lamp.part','''partdown 3
part "Headlight lens" {
  material "Glass" (density: 2500 kg/m3)
  color "#fff3d6"
  made by mold as "Pressed glass"
  sketch lens_plan on xz { half = path([0, -40 mm], line([100 mm, -40 mm]), line([100 mm, 14 mm]), arc([0, 46 mm], through: [55 mm, 38 mm])) }
  lens = revolve(lens_plan, axis: y)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('tail.part','''partdown 3
part "Tail light" {
  material "PMMA" (density: 1190 kg/m3)
  color "#b3262a"
  made by injection_mold
  sketch lens_plan on xz { half = path([0, -40 mm], line([52 mm, -40 mm]), line([52 mm, 6 mm]), arc([0, 26 mm], through: [30 mm, 20 mm])) }
  lens = revolve(lens_plan, axis: y)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('plate.part','''partdown 3
part "New year plate" {
  material "6061-T6"
  color "#f4f1ea"
  made by stamp then coat
  param width = 330 mm in 300..400 mm "Width"
  sketch plan on xz { outline = rect(width, 96 mm, corner: 14 mm) }
  plate = extrude(plan, 8 mm)
  sketch digits_plan on plate.front { digits = text("2027", height: 58 mm, font: bold, at: [0, -29 mm], align: center) }
  digits = extrude(digits_plan, 3 mm)
  color digits "#27435f"
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('suitcase.part',f'''partdown 3
part "Suitcase" {{
  material "Leather" (density: 300 kg/m3)
  color "#8b5a34"
  made by sew then glue
  sketch plan on xy(868 mm) {{ outline = rect(560 mm, 360 mm, center: [0, 1050 mm], corner: 46 mm) }}
  case = extrude(plan, 180 mm)
  soft = fillet(edges(case.top) + edges(case.bottom), 22 mm)
  sketch seam_plan on xy(958 mm) {{ band = offset(rect(560 mm, 360 mm, center: [0, 1050 mm], corner: 46 mm), 5 mm) }}
  seam = extrude(seam_plan, 12 mm, both: true)
  handle = tube(along: [[-70 mm, 872 mm, 960 mm], [-70 mm, 830 mm, 960 mm], [70 mm, 830 mm, 960 mm], [70 mm, 872 mm, 960 mm]], d: 18 mm, bend: 22 mm)
{BASE}''')
w('straps.part',f'''partdown 3
part "Suitcase straps" {{
  material "Leather" (density: 900 kg/m3)
  color "#e2c08a"
  made by cut then sew
  sketch belt_plan on yz(-180 mm) {{ loop = offset(rect(360 mm, 180 mm, center: [1050 mm, 958 mm], corner: 22 mm), 9 mm) - rect(362 mm, 182 mm, center: [1050 mm, 958 mm], corner: 22 mm) }}
  belt = extrude(belt_plan, 34 mm, both: true)
  other = mirror(belt, across: yz)
{BASE}''')
w('blanket.part',f'''partdown 3
part "Picnic blanket" {{
  material "Wool" (density: 250 kg/m3)
  color "#b8423c"
  made by sew
  sketch roll_plan on yz {{ roll = circle(d: 150 mm, center: [1296 mm, 950 mm]) }}
  roll = extrude(roll_plan, 500 mm, both: true)
  soft = fillet(edges(roll.start) + edges(roll.end), 30 mm)
{BASE}''')
fr=lambda n,o,z='[0, 0, 1]',x='[1, 0, 0]': f'  frame {n} = place(origin: {o}, z: {z}, x: {x})\n'
asm='partdown 3\nassembly "Sunrise drive car" {\n'
for p in ['body','trim','chrome','glass','suitcase','straps','blanket']: asm+=f'  use {p} = part("{p}.part")\n'
asm+='  use seats = part("seat.part", copies: 2)\n  use steering = part("wheel.part")\n'
for p,n in [('tires','tire'),('rims','rim'),('caps','cap')]: asm+=f'  use {p} = part("{n}.part", copies: 4)\n'
for p,n in [('lamp_rings','lamp_ring'),('lamps','lamp'),('tails','tail'),('plates','plate')]: asm+=f'  use {p} = part("{n}.part", copies: 2)\n'
asm+=fr('ground','[0, 0, 0]')
for p in ['body','trim','chrome','glass','suitcase','straps','blanket']: asm+=f'  joint {p}_place = fixed(ground, {p}.base, same_way: true)\n'
for i,x in enumerate([-290,290]): asm+=fr(f'seat_{i}',f'[{x} mm, 0, 0]')+f'  joint seat_place_{i} = fixed(seat_{i}, seats[{i}].base, same_way: true)\n'
asm+=fr('column','[290 mm, -120 mm, 742 mm]','[0, 0.86, 0.5]')+'  joint steer = revolute(column, steering.base, same_way: true, limit: -120..120 deg)\n'
k=0
for y in (-AX,AX):
  for s in (1,-1):
    asm+=fr(f'hub_{k}',f'[{s*588} mm, {y} mm, 300 mm]',f'[{s}, 0, 0]','[0, 1, 0]')
    asm+=f'  joint tire_spin_{k} = revolute(hub_{k}, tires[{k}].base, same_way: true, limit: -180..180 deg)\n  joint rim_place_{k} = fixed(tires[{k}].base, rims[{k}].base, same_way: true)\n  joint cap_place_{k} = fixed(tires[{k}].base, caps[{k}].base, same_way: true)\n'
    k+=1
for i,x in enumerate([-545,545]):
  asm+=fr(f'eye_{i}',f'[{x} mm, -1548 mm, 556 mm]','[0, -0.98, 0.2]')
  asm+=f'  joint ring_place_{i} = fixed(eye_{i}, lamp_rings[{i}].base, same_way: true)\n  joint lens_place_{i} = fixed(eye_{i}, lamps[{i}].base, same_way: true)\n'
  asm+=fr(f'tail_{i}',f'[{x*0.98} mm, 1532 mm, 590 mm]','[0, 0.97, 0.24]')+f'  joint tail_place_{i} = fixed(tail_{i}, tails[{i}].base, same_way: true)\n'
asm+=fr('plate_f','[0, -1690 mm, 372 mm]')+'  joint plate_front = fixed(plate_f, plates[0].base, same_way: true)\n'
asm+=fr('plate_b','[0, 1672 mm, 392 mm]','[0, 0, 1]','[-1, 0, 0]')+'  joint plate_back = fixed(plate_b, plates[1].base, same_way: true)\n}\n'
w('main.asm',asm)
json.dump({"v":1,"createdOnFiles":{"v":1,"at":"2026-12-28T14:10:00Z"},"title":"새해 드라이브 자동차","units":"engineering","couldInjure":True,"risks":[],"suggest":[]},open(P+'design.json','w'),ensure_ascii=False)
