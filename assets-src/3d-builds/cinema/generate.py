"""작은 영화관의 대표 물건(바퀴 달린 옛날식 팝콘 수레, 영사기)을 3D Builds 파일로 쓴다. 모두 새로 지은 모양이고 글자와 상표가 없다.
python3 generate.py <작업 폴더>  →  <작업 폴더>/project"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'market'))
from pd import *

STEEL = '"Painted steel" (density: 7850 kg/m3)'; BRASS = '"Brass" (density: 8500 kg/m3)'; GLASS = '"Glass" (density: 2500 kg/m3)'; ALU = '"Aluminum" (density: 2700 kg/m3)'; CORN = '"Popcorn" (density: 60 kg/m3)'
D = Design(sys.argv[1], '팝콘 수레와 영사기', '왼쪽은 붉은 팝콘 수레, 오른쪽은 필름 영사기')
raw = lambda p, s: p.raw('\n'.join('  ' + l for l in s.strip().split('\n')))

# ───────── 팝콘 수레: 앞은 -Y. 폭 0.72, 깊이 0.56, 높이 1.75 ─────────
D.group('cart', (0, 0, 0))
W, L = 0.33, 0.25        # 튀김 칸의 반 폭과 반 깊이
p = D.part('cabinet', 'Lower cabinet', '#b8322c', STEEL, 'laser then bend').note('아래 붉은 장: 옥수수와 봉투를 넣는 곳. 앞뒤 옆에 액자처럼 들어간 판이 있다.')
p.box(-0.33, 0.33, -0.24, 0.24, 0.30, 0.74, soft=0.012, edges='sides')
raw(p, '''
sketch front_in on xz(240 mm) { outline = rect(560 mm, 320 mm, center: [0, 520 mm], corner: 24 mm) }
front_panel = cut(front_in, depth: 10 mm)
sketch side_in on yz(330 mm) { outline = rect(380 mm, 320 mm, center: [0, 520 mm], corner: 24 mm) }
side_panel = cut(side_in, depth: 10 mm)
''')
D.put('cabinet')
p = D.part('trim', 'Gold trim', '#d9ab4c', BRASS, 'bend then braze').note('금빛 테: 상판과 바닥의 몰딩, 액자 테, 네 기둥, 손잡이 봉.')
p.box(-0.36, 0.36, -0.27, 0.27, 0.735, 0.765, soft=0.012, edges='sides'); p.box(-0.35, 0.35, -0.26, 0.26, 0.285, 0.31, soft=0.01, edges='sides')
for x in (-W, W):
    for y in (-L, L): p.box(x - 0.012, x + 0.012, y - 0.012, y + 0.012, 0.76, 1.39)
p.box(-0.35, 0.35, -0.27, 0.27, 1.385, 1.41)
raw(p, '''
sketch frame_front on xz(236 mm) { whole = rect(572 mm, 332 mm, center: [0, 520 mm], corner: 28 mm)
  gap = rect(540 mm, 300 mm, center: [0, 520 mm], corner: 20 mm)
  outline = whole - gap }
frame_front_bar = extrude(frame_front, 10 mm)
bar = tube(along: [[-200 mm, 250 mm, 690 mm], [-200 mm, 350 mm, 720 mm], [200 mm, 350 mm, 720 mm], [200 mm, 250 mm, 690 mm]], d: 20 mm, bend: 30 mm)
''')
D.put('trim')
p = D.part('roof', 'Canopy roof', '#b8322c', STEEL, 'laser then bend').note('네 귀가 경사진 지붕. 처마에 물결 모양 자락이 있다.')
raw(p, '''
sketch low on xy(1410 mm) { outline = rect(720 mm, 560 mm, corner: 20 mm) }
sketch mid_ on xy(1470 mm) { outline = rect(600 mm, 450 mm, corner: 20 mm) }
sketch top_ on xy(1560 mm) { outline = rect(260 mm, 190 mm, corner: 20 mm) }
lower = loft([low, mid_])
upper = loft([mid_, top_])
''')
def scallop(half, count, z, drop):
    w = 2 * half / count; out = [[half, z + 0.03], [-half, z + 0.03]]
    for i in range(count):
        x = -half + w * i
        out += [[x + w / 2 - w / 2 * math.cos(math.pi * k / 6), z - drop * math.sin(math.pi * k / 6)] for k in range(0 if i == 0 else 1, 7)]
    return out
q = D.part('valance', 'Scalloped valance', '#f6ead2', STEEL, 'laser then "painting"').note('처마를 두른 크림색 물결 자락.')
q.prism(scallop(0.36, 9, 1.395, 0.045), 'xz', 0.272, 0.012); q.prism(scallop(0.36, 9, 1.395, 0.045), 'xz', -0.284, 0.012)
q.prism(scallop(0.284, 7, 1.395, 0.045), 'yz', 0.352, 0.012); q.prism(scallop(0.284, 7, 1.395, 0.045), 'yz', -0.364, 0.012)
D.put('roof'); D.put('valance')
p = D.part('finial', 'Roof finial', '#d9ab4c', BRASS, 'turn').note('지붕 꼭대기의 금빛 장식: 튀긴 옥수수처럼 몽글몽글한 공.')
p.raw('  puff = sculpt([ball([0, 0, 1625 mm], d: 78 mm), ball([26 mm, 6 mm, 1650 mm], d: 56 mm), ball([-24 mm, -10 mm, 1652 mm], d: 58 mm), ball([2 mm, 22 mm, 1658 mm], d: 52 mm), ball([2 mm, -24 mm, 1640 mm], d: 54 mm), limb([[0, 0, 1550 mm], [0, 0, 1600 mm]], d: [90 mm, 40 mm])], blend: 6 mm, detail: 5 mm)')
D.put('finial')
p = D.part('kettle', 'Popping kettle', '#c9ced3', ALU, 'spin then "polishing"').note('매달린 솥: 볼록한 배와 테. 기울이면 튀긴 옥수수가 쏟아진다.')
raw(p, '''
sketch half on xz { outline = path([0, 1090 mm], line([55 mm, 1090 mm]), spline([[88 mm, 1112 mm], [98 mm, 1150 mm], [90 mm, 1190 mm]], smooth: start), line([98 mm, 1194 mm]), line([98 mm, 1204 mm]), line([0, 1204 mm])) }
pot = revolve(half, axis: y)
sketch scoop on xz { hollow = polygon([[0, 1130 mm], [70 mm, 1140 mm], [82 mm, 1206 mm], [0, 1206 mm]]) }
inside_ = cut(scoop, axis: y)
ear = tube(along: [[-94 mm, 0, 1160 mm], [-126 mm, 0, 1160 mm]], d: 22 mm)
ear2 = tube(along: [[94 mm, 0, 1160 mm], [126 mm, 0, 1160 mm]], d: 22 mm)
grip = tube(along: [[126 mm, 0, 1160 mm], [150 mm, 0, 1160 mm], [150 mm, -70 mm, 1160 mm]], d: 12 mm, bend: 10 mm)
''')
D.put('kettle', (-0.06, 0.03, 0))
p = D.part('lid', 'Kettle lid', '#aab1b8', ALU, 'spin').note('솥 뚜껑 반쪽 둘과 꼭지. 튀는 동안 달그락거린다.')
raw(p, '''
sketch half on xz { outline = path([0, 1206 mm], line([92 mm, 1206 mm]), line([92 mm, 1212 mm]), spline([[50 mm, 1228 mm], [0, 1234 mm]])) }
cover = revolve(half, axis: y)
sketch nub on xz { outline = polygon([[0, 1230 mm], [9 mm, 1230 mm], [14 mm, 1246 mm], [8 mm, 1254 mm], [0, 1255 mm]]) }
nub_ = revolve(nub, axis: y)
''')
D.put('lid', (-0.06, 0.03, 0))
p = D.part('hanger', 'Kettle hanger', '#8f969d', STEEL, 'bend').note('솥을 매단 틀과 위의 열판.')
raw(p, '''
yoke = tube(along: [[-196 mm, 30 mm, 1385 mm], [-196 mm, 30 mm, 1160 mm], [-150 mm, 30 mm, 1160 mm]], d: 14 mm, bend: 16 mm)
yoke2 = tube(along: [[136 mm, 30 mm, 1385 mm], [136 mm, 30 mm, 1160 mm], [60 mm, 30 mm, 1160 mm]], d: 14 mm, bend: 16 mm)
''')
p.box(-0.21, 0.15, -0.05, 0.11, 1.345, 1.385)
D.put('hanger')
p = D.part('tray', 'Warming tray', '#c9ced3', ALU, 'bend').note('튀긴 옥수수가 쌓이는 쟁반과 앞턱.')
p.box(-0.315, 0.315, -0.235, 0.235, 0.765, 0.78); p.box(-0.315, 0.315, -0.238, -0.226, 0.765, 0.84); D.put('tray')
p = D.part('wheel', 'Spoked wheel', '#d9ab4c', STEEL, 'bend then weld').note('큰 수레바퀴: 테, 살 여덟, 바퀴통. 축은 X.')
r = 0.265
p.prism(ngon(r, 28), 'yz', -0.014, 0.028, holes=f'polygon({pts(ngon(r - 0.028, 28))})')
for k in range(4):
    a = math.pi * k / 4 + 0.2; c, s = math.cos(a), math.sin(a); v = 0.008; e = r - 0.012
    p.prism([[-e * c + v * s, -e * s - v * c], [e * c + v * s, e * s - v * c], [e * c - v * s, e * s + v * c], [-e * c - v * s, -e * s + v * c]], 'yz', -0.008, 0.016)
p.prism(ngon(0.042, 14), 'yz', -0.028, 0.056)
for x in (-0.385, 0.385): D.put('wheel', (x, 0.06, r))
p = D.part('leg', 'Front leg', '#d9ab4c', BRASS, 'turn').note('앞다리 두 개와 바퀴 축.')
p.lathe([(0.022, 0.0), (0.030, 0.02), (0.016, 0.05), (0.022, 0.16), (0.016, 0.24), (0.026, 0.30)], 12)
for x in (-0.28, 0.28): D.put('leg', (x, -0.19, 0))
p = D.part('axle', 'Axle', '#5d5348', STEEL, 'turn').note('두 바퀴를 잇는 축과 받침.')
p.raw('  rod = tube(along: [[-400 mm, 60 mm, 265 mm], [400 mm, 60 mm, 265 mm]], d: 24 mm)')
p.box(-0.26, -0.22, 0.02, 0.10, 0.25, 0.31); p.box(0.22, 0.26, 0.02, 0.10, 0.25, 0.31); D.put('axle')

# ───────── 영사기: 앞(렌즈)이 -Y ─────────
D.group('projector', (1.4, 0, 0))
p = D.part('case', 'Projector case', '#4c6a72', STEEL, 'cast then "painting"').note('영사기 몸통: 둥근 모서리의 상자와 등을 넣는 뒤 집.')
raw(p, '''
sketch plan on xy(980 mm) { outline = rect(200 mm, 420 mm, center: [0, 20 mm], corner: 30 mm) }
case = extrude(plan, 260 mm)
soft = fillet(edges(case.top, case.sides), 22 mm)
sketch lamp_plan on xy(1000 mm) { outline = rect(260 mm, 190 mm, center: [0, 140 mm], corner: 40 mm) }
lamp_house = extrude(lamp_plan, 200 mm)
sketch chimney on xy(1190 mm) { outline = circle(d: 80 mm, center: [0, 150 mm]) }
vent = extrude(chimney, 90 mm)
''')
D.put('case')
p = D.part('lens', 'Lens', '#cfa75a', BRASS, 'turn').note('놋쇠 렌즈통: 세 단으로 좁아지는 관.')
raw(p, '''
sketch a on xz(188 mm) { outline = circle(d: 96 mm, center: [0, 1110 mm]) }
barrel = extrude(a, 60 mm)
sketch b on xz(246 mm) { outline = circle(d: 76 mm, center: [0, 1110 mm]) }
barrel2 = extrude(b, 70 mm)
sketch c on xz(314 mm) { outline = circle(d: 90 mm, center: [0, 1110 mm]) - circle(d: 66 mm, center: [0, 1110 mm]) }
rim = extrude(c, 22 mm)
''')
D.put('lens')
p = D.part('reel', 'Film reel', '#b9bec3', ALU, 'stamp then rivet').note('필름 감개: 둥근 판 둘과 감긴 필름, 구멍 다섯. 축은 X이다.')
raw(p, '''
sketch side_plan on yz(-22 mm) { disc = circle(d: 380 mm)
  holes = repeat(circle(d: 96 mm), at: ring(center: [0, 0], d: 220 mm, count: 5))
  outline = disc - holes }
side_a = extrude(side_plan, 5 mm)
sketch side_plan2 on yz(17 mm) { disc2 = circle(d: 380 mm)
  holes2 = repeat(circle(d: 96 mm), at: ring(center: [0, 0], d: 220 mm, count: 5))
  outline = disc2 - holes2 }
side_b = extrude(side_plan2, 5 mm)
sketch hub_plan on yz(-30 mm) { outline = circle(d: 60 mm) }
hub = extrude(hub_plan, 60 mm)
''')
D.put('reel', (0, -0.10, 1.50)); D.put('reel', (0, 0.32, 1.40))
p = D.part('film', 'Wound film', '#3a2b26', '"Acetate film" (density: 1300 kg/m3)', 'cut then "winding"').note('감개에 감긴 필름.')
raw(p, '''
sketch roll on yz(-17 mm) { outline = circle(d: 300 mm) }
roll_ = extrude(roll, 34 mm)
''')
D.put('film', (0, -0.10, 1.50))
p = D.part('arms', 'Reel arms', '#38474d', STEEL, 'cast').note('감개를 받치는 두 팔.')
raw(p, '''
arm = tube(along: [[45 mm, -40 mm, 1200 mm], [45 mm, -100 mm, 1500 mm]], d: 26 mm)
arm2 = tube(along: [[45 mm, 150 mm, 1200 mm], [45 mm, 320 mm, 1400 mm]], d: 26 mm)
pin = tube(along: [[-30 mm, -100 mm, 1500 mm], [60 mm, -100 mm, 1500 mm]], d: 18 mm)
pin2 = tube(along: [[-30 mm, 320 mm, 1400 mm], [60 mm, 320 mm, 1400 mm]], d: 18 mm)
''')
D.put('arms')
p = D.part('pedestal', 'Pedestal', '#38474d', STEEL, 'cast').note('영사기를 받치는 기둥과 발.')
raw(p, '''
sketch f on xy { outline = rect(420 mm, 520 mm, corner: 60 mm) }
sketch g on xy(60 mm) { outline = rect(200 mm, 260 mm, corner: 40 mm) }
sketch h on xy(980 mm) { outline = rect(150 mm, 260 mm, corner: 40 mm) }
foot = loft([f, g])
post = loft([g, h])
''')
D.put('pedestal')
D.save()
