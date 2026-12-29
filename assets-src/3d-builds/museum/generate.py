"""새해 미술관의 대표 물건(새싹 금관, 왕비의 옷장 드레스와 마네킹)을 3D Builds 파일로 쓴다. 모두 새로 지은 모양이다.
python3 generate.py <작업 폴더>  →  <작업 폴더>/project"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'market'))
from pd import *

GOLD = '"Gold leaf on brass" (density: 8500 kg/m3)'; JADE = '"Jade" (density: 3300 kg/m3)'; SILK = '"Silk" (density: 400 kg/m3)'; LACE = '"Cotton lace" (density: 300 kg/m3)'; WOOD = '"Walnut" (density: 640 kg/m3)'
D = Design(sys.argv[1], '새싹 금관과 왕비의 드레스', '왼쪽은 새싹이 돋은 금관, 오른쪽은 마네킹에 입힌 드레스')
mm = lambda v: f'{v:.2f} mm'
P = lambda x, y: f'[{mm(x)}, {mm(y)}]'

# ───────── 금관: 머리띠, 새싹 세움 장식 일곱, 옥구슬, 늘어진 드리개 ─────────
D.group('crown', (0, 0, 0))
R = 105
p = D.part('band', 'Crown band', '#e2b04a', GOLD, 'form then solder').note('금관의 머리띠: 위아래에 구슬 띠를 두르고 가운데가 살짝 부른 고리.')
p.raw(f'''  sketch section on xz {{
    strip = polygon([{P(R - 1.5, 2)}, {P(R + 1.5, 2)}, {P(R + 4, 20)}, {P(R + 3, 38)}, {P(R, 38)}, {P(R + 1, 20)}])
    low = circle(d: 7 mm, center: {P(R, 3)})
    high = circle(d: 7 mm, center: {P(R + 1.5, 38)})
    outline = strip + low + high
  }}
  band = revolve(section, axis: y)
  sketch stud on xz({mm(R + 1)}) {{ dot = ellipse(13 mm, 13 mm, center: [0, 20 mm]) }}
  studs = extrude(stud, 6 mm)
  ring_of_studs = spin(studs, count: 14, about: z)''')
D.put('band')

def sprout(name, h, title, note):
    """줄기에서 잎이 두 쌍 돋고 끝에 해가 맺힌 새싹. 얇은 금판이고 xz 평면에 서 있다."""
    p = D.part(name, title, '#ecc05c', GOLD, 'laser then form').note(note)
    leaf = lambda y, w, l, up: (f'spline([{P(0, y)}, {P(w * 0.45, y + l * 0.10)}, {P(w, y + l * 0.42)}, {P(w * 1.08, y + l * up)}, {P(w * 0.62, y + l * 0.72)}, {P(w * 0.2, y + l * 0.55)}, {P(0, y + l * 0.34)}])')
    p.raw(f'''  sketch plate on xz({mm(-1.5)}) {{
    stem = polygon([{P(-6, 0)}, {P(6, 0)}, {P(2.6, h * 0.72)}, {P(-2.6, h * 0.72)}])
    a = {leaf(h * 0.10, 25, h * 0.36, 1.0)}
    b = {leaf(h * 0.36, 19, h * 0.32, 1.0)}
    sun = circle(d: {mm(h * 0.20)}, center: {P(0, h * 0.80)})
    ray = polygon([{P(-3.4, h * 0.88)}, {P(3.4, h * 0.88)}, {P(0, h * 1.02)}])
    rays = spin(turn(move(ray, by: {P(0, -h * 0.80)}), 0 deg), count: 9)
    outline = stem + a + mirror(a, across: y) + b + mirror(b, across: y) + sun + move(rays, by: {P(0, h * 0.80)})
  }}
  sheet = extrude(plate, 3 mm)
  sketch bead_plan on xz(1 mm) {{
    beads = repeat(circle(d: 8 mm), at: [{P(0, h * 0.80)}, {P(0, h * 0.30)}, {P(0, h * 0.54)}, {P(21, h * 0.36)}, {P(-21, h * 0.36)}, {P(16, h * 0.58)}, {P(-16, h * 0.58)}])
  }}
  beads = extrude(bead_plan, 4 mm)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])''')
    p.whole = True
    return p
_text = Part.text
def text(self):
    out = _text(self)
    return out.replace('\n\n  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n', '\n}\n') if getattr(self, 'whole', False) else out
Part.text = text
sprout('sprout_tall', 150, 'Tall sprout', '앞 가운데의 가장 큰 새싹. 끝에 해가 맺혀 있다.')
sprout('sprout_mid', 122, 'Sprout', '옆으로 돌아가며 서는 새싹 여섯.')
def around(part, r, z, deg):
    """앞(-Y)에서 시계 반대 방향으로 deg만큼 돌아간 자리에 바깥을 보게 놓는다."""
    a = math.radians(deg - 90); D.put(part, (r * math.cos(a) / 1000, r * math.sin(a) / 1000, z / 1000), (0, 0, 1), (-math.sin(a), math.cos(a), 0))
around('sprout_tall', R + 1, 34, 0)
for d in (51.4, 102.8, 154.2, 205.7, 257.1, 308.6): around('sprout_mid', R + 1, 34, d)
p = D.part('jade', 'Jade bead', '#4f9b76', JADE, 'grind then polish').note('새싹 사이마다 얹은 옥구슬.')
p.raw('  sketch half on xz { outline = path([0, 0], arc([0, 17 mm], through: [8.5 mm, 8.5 mm]), line([0, 0])) }\n  bead = revolve(half, axis: y)')
for k in range(7): around('jade', R + 2, 38, 25.7 + 51.43 * k)
p = D.part('pendant', 'Hanging pendant', '#e8ba55', GOLD, 'form then solder').note('양옆에 늘어지는 드리개: 구슬 넷과 끝의 새잎.')
p.raw('''  sketch half on xz { outline = polygon([[0, 0], [1.2 mm, 0], [1.2 mm, -78 mm], [0, -78 mm]]) }
  thread = revolve(half, axis: y)
  sketch bead on xz { outline = path([0, -14 mm], arc([0, -4 mm], through: [5 mm, -9 mm]), line([0, -14 mm])) }
  bead = revolve(bead, axis: y)
  beads = repeat(bead, count: 4, by: [0, 0, -18 mm])
  sketch tip on xz(-1.5 mm) { outline = spline([[0, -74 mm], [9 mm, -88 mm], [7 mm, -98 mm], [0, -108 mm], [-7 mm, -98 mm], [-9 mm, -88 mm]]) }
  tip = extrude(tip, 3 mm)'''.replace('sketch bead on', 'sketch bead_half on').replace('revolve(bead,', 'revolve(bead_half,').replace('sketch tip on', 'sketch tip_plan on').replace('extrude(tip,', 'extrude(tip_plan,'))
for d in (62, 78, 282, 298): around('pendant', R + 5, 6, d)

# ───────── 드레스와 마네킹 ─────────
D.group('dress', (0.9, 0, 0))
N = 72
def ring(rx, ry, ripple=0.0, folds=12, cy=0.0, phase=0.0, front=1.0):
    out = []
    for k in range(N):
        a = 2 * math.pi * k / N; w = 1 + ripple * math.cos(folds * a + phase)
        out.append([rx * w * math.cos(a), cy + ry * w * math.sin(a) * (front if math.sin(a) < 0 else 1)])
    return out
def body(p, levels, tag):
    names = []
    for k, (z, outline) in enumerate(levels):
        names.append(f'{tag}{k}'); p.raw(f'  sketch {tag}{k} on xy({n(z)}) {{ outline = polygon({pts(outline)}) }}')
    p.raw(f'  {tag}_body = loft([{", ".join(names)}])')
p = D.part('skirt', 'Skirt', '#dfe6ee', SILK, 'cut then sew').note('넓게 퍼지는 치마. 주름이 아래로 갈수록 깊어진다.')
body(p, [(0.05, ring(0.47, 0.42, 0.045)), (0.30, ring(0.43, 0.385, 0.04)), (0.56, ring(0.335, 0.30, 0.03)), (0.74, ring(0.215, 0.185, 0.02)), (0.83, ring(0.118, 0.098, 0.0))], 's')
D.put('skirt')
p = D.part('overskirt', 'Overskirt', '#a9bdd2', SILK, 'cut then sew').note('앞이 열린 겉치마. 뒤로 갈수록 넓고 주름이 깊다.')
def open_ring(rx, ry, gap, ripple, thick=0.012):
    """앞(-Y)이 gap(도)만큼 열린 고리."""
    out, inn, M = [], [], 44
    for k in range(M + 1):
        a = math.radians(270 + gap / 2 + (360 - gap) * k / M); w = 1 + ripple * math.cos(10 * a)
        c = [rx * w * math.cos(a), ry * w * math.sin(a)]; l = math.hypot(*c)
        out.append(c); inn.append([c[0] * (1 - thick / l), c[1] * (1 - thick / l)])
    return out + inn[::-1]
body(p, [(0.10, open_ring(0.515, 0.475, 96, 0.05)), (0.32, open_ring(0.472, 0.435, 84, 0.045)), (0.58, open_ring(0.372, 0.345, 66, 0.035)), (0.75, open_ring(0.245, 0.215, 44, 0.02)), (0.835, open_ring(0.135, 0.115, 26, 0.0))], 'o')
D.put('overskirt')
p = D.part('hem', 'Lace hem', '#fbf5ea', LACE, 'cut then sew').note('치맛단의 레이스: 잔주름 한 줄.')
body(p, [(0.02, ring(0.505, 0.45, 0.05, 24)), (0.07, ring(0.49, 0.438, 0.045, 24)), (0.13, ring(0.455, 0.41, 0.03, 24))], 'h')
D.put('hem')
p = D.part('bodice', 'Bodice', '#dfe6ee', SILK, 'cut then sew').note('허리가 잘록한 윗옷과 네모난 목선.')
body(p, [(0.80, ring(0.122, 0.102)), (0.88, ring(0.112, 0.092)), (1.00, ring(0.142, 0.112, front=1.12)), (1.09, ring(0.158, 0.112, front=1.16)), (1.17, ring(0.150, 0.092, front=1.0))], 'b')
D.put('bodice')
p = D.part('sleeve', 'Puff sleeve', '#dfe6ee', SILK, 'cut then sew').note('둥근 퍼프 소매.')
p.raw('  puff = sculpt([ball([0, 0, 0], d: [118 mm, 112 mm, 130 mm]), limb([[6 mm, 0, -40 mm], [16 mm, -4 mm, -120 mm]], d: [74 mm, 62 mm])], blend: 14 mm, detail: 6 mm)')
D.put('sleeve', (0.185, 0, 1.115)); D.put('sleeve', (-0.185, 0, 1.115), mirror='yz')
p = D.part('cuff', 'Lace cuff', '#fbf5ea', LACE, 'cut then sew').note('소매 끝의 레이스.')
body(p, [(-0.215, ring(0.062, 0.060, 0.08, 9)), (-0.17, ring(0.046, 0.045, 0.05, 9)), (-0.125, ring(0.034, 0.034))], 'c')
D.put('cuff', (0.203, -0.005, 1.115)); D.put('cuff', (-0.203, -0.005, 1.115), mirror='yz')
p = D.part('collar', 'Lace collar', '#fbf5ea', LACE, 'cut then sew').note('목둘레 레이스.')
body(p, [(1.135, ring(0.168, 0.118, 0.03, 18)), (1.165, ring(0.160, 0.108, 0.025, 18)), (1.19, ring(0.135, 0.085, 0.0, 18))], 'l')
D.put('collar')
p = D.part('bow', 'Ribbon bow', '#c98a94', SILK, 'cut then sew').note('가슴부터 치마까지 내려오는 리본.')
p.raw('''  bow = sculpt([
    ball([0, -6 mm, 0], d: [16 mm, 16 mm, 16 mm]),
    slab(spline([[4 mm, 0], [24 mm, 17 mm], [44 mm, 15 mm], [46 mm, -8 mm], [26 mm, -13 mm]]), 14 mm, on: xz, round: 12 mm, pair: true),
    slab(polygon([[2 mm, -4 mm], [14 mm, -46 mm], [28 mm, -40 mm], [10 mm, -2 mm]], corner: 2 mm), 7 mm, on: xz, round: 5 mm, pair: true)
  ], blend: 4 mm, detail: 3 mm)''')
for z, y in ((1.075, -0.142), (0.985, -0.128), (0.90, -0.105)): D.put('bow', (0, y, z))
for x, y, z in ((0.135, -0.312, 0.50), (-0.135, -0.312, 0.50)): D.put("bow", (x, y, z), (0, 0, 1), norm((1, 0.36 * (1 if x > 0 else -1), 0)))
p = D.part('stand', 'Mannequin stand', '#6b4a33', WOOD, 'turn then "oiling"').note('마네킹 받침: 둥근 나무 발판, 기둥, 목 위의 둥근 마개.')
p.raw('''  sketch half on xz { outline = polygon([[0, 0], [150 mm, 0], [150 mm, 14 mm], [120 mm, 24 mm], [30 mm, 34 mm], [16 mm, 60 mm], [16 mm, 1150 mm], [0, 1150 mm]]) }
  post = revolve(half, axis: y)''')
D.put('stand')
p = D.part('bust', 'Linen neck', '#e6d6bd', '"Linen" (density: 500 kg/m3)', 'sew').note('천을 씌운 어깨와 목, 나무 마개.')
body(p, [(1.13, ring(0.135, 0.085)), (1.19, ring(0.110, 0.075)), (1.225, ring(0.060, 0.056)), (1.29, ring(0.046, 0.046)), (1.315, ring(0.040, 0.040))], 'k')
D.put('bust')
p = D.part('knob', 'Neck cap', '#6b4a33', WOOD, 'turn').note('목 위의 나무 마개.')
p.raw('  sketch half on xz { outline = polygon([[0, 1310 mm], [44 mm, 1310 mm], [44 mm, 1322 mm], [16 mm, 1330 mm], [20 mm, 1348 mm], [10 mm, 1364 mm], [0, 1366 mm]]) }\n  cap = revolve(half, axis: y)')
D.put('knob')
D.save()
