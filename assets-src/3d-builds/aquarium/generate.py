"""달빛 수족관의 동물(한복 바다사자, 펭귄, 가오리, 바다거북)을 3D Builds 파일로 쓴다. 앞이 -Y, 위가 +Z.
사용법: python3 generate.py <출력 폴더> → <출력 폴더>/<동물>/project"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pd import *
ROOT = sys.argv[1]
SKIN = '"Skin" (density: 1000 kg/m3)'; CLOTH = '"Ramie" (density: 300 kg/m3)'; GROW = '"growing"'; SEW = 'cut then sew'
mm = lambda v: f'{v * 1000:.1f} mm'
P = lambda q: '[' + ', '.join(mm(v) for v in q) + ']'
def D3(d): return mm(d) if not isinstance(d, (list, tuple)) else P(d)
def ball(at, d, extra=''): return f'ball({P(at)}, d: {D3(d)}{extra})'
def limb(points, d, extra=''):
    size = '[' + ', '.join(D3(k) for k in d) + ']' if isinstance(d, list) else f'[{D3(d)}]' if isinstance(d, tuple) else D3(d)
    return f'limb([{", ".join(P(q) for q in points)}], d: {size}{extra})'
def sculpt(name, shapes, blend, detail): return f'  {name} = sculpt([\n    ' + ',\n    '.join(shapes) + f'\n  ], blend: {mm(blend)}, detail: {mm(detail)})'
def outline(points): return 'spline([' + ', '.join(P(q) for q in points) + '])'
def begin(name, title, about): return Design(os.path.join(ROOT, name), title, about)

# ───────── 바다사자: 가슴을 세우고 앉아 인사한다 ─────────
D = begin('sealion', '한복 입은 바다사자', '몸, 두루마기, 머리, 앞지느러미가 따로 움직인다')
SPINE = [(0, 0.98, 0.13), (0, 0.66, 0.22), (0, 0.30, 0.36), (0, 0.02, 0.62), (0, -0.10, 0.90), (0, -0.12, 1.06)]
FAT = [(0.17, 0.17, 0.14), (0.40, 0.40, 0.36), (0.60, 0.60, 0.56), (0.60, 0.56, 0.60), (0.45, 0.42, 0.44), (0.34, 0.33, 0.33)]
D.group('body')
p = D.part('lion_body', 'Sea lion body', '#8a6a55', SKIN, GROW).note('바다사자의 몸: 통통한 배와 곧게 세운 가슴, 뒤로 모은 뒷지느러미.')
p.raw(sculpt('body', [limb(SPINE, FAT), ball((0, -0.06, 0.52), (0.52, 0.40, 0.62), ', blend: 60 mm'),
    limb([(0.10, 0.98, 0.10), (0.20, 1.14, 0.06), (0.29, 1.32, 0.035)], [(0.13, 0.15, 0.09), (0.20, 0.17, 0.055), (0.20, 0.10, 0.03)], ', pair: true, blend: 40 mm')], 0.08, 0.012)); D.put(p)
D.group('robe')
p = D.part('lion_robe', 'Robe', '#e8e2d8', CLOTH, SEW).note('두루마기: 가슴과 어깨를 감싸고 아래로 퍼진다.')
W = [(a + 0.075, b + 0.075, c + 0.075) for a, b, c in FAT]
p.raw(sculpt('robe', [limb(SPINE[1:], W[1:]), ball((0, -0.06, 0.52), (0.60, 0.48, 0.68), ', blend: 60 mm'),
    limb([(0.20, -0.02, 0.74), (0.33, -0.06, 0.60)], [0.26, 0.24], ', pair: true, blend: 50 mm'),
    'keep(slab(polygon([[-600 mm, 330 mm], [600 mm, 330 mm], [600 mm, 968 mm], [-600 mm, 968 mm]]), 960 mm, on: xz, at: [0, -90 mm, 0]))',
    'cut(limb([[0, -480 mm, 330 mm], [0, -300 mm, 470 mm]], d: [150 mm, 20 mm]), blend: 20 mm)'], 0.05, 0.011)); D.put(p)
D.group('trim')
p = D.part('lion_collar', 'White collar', '#fbf6ea', CLOTH, SEW).note('동정과 깃: 목을 감싸고 앞에서 엇갈린다.')
p.raw(sculpt('collar', [limb([(0.035, -0.352, 0.70), (-0.075, -0.322, 0.80), (-0.175, -0.215, 0.905), (-0.20, -0.09, 0.965), (-0.12, 0.09, 0.985), (0, 0.13, 0.99), (0.12, 0.09, 0.985), (0.20, -0.09, 0.965), (0.175, -0.215, 0.905), (0.075, -0.325, 0.80), (-0.025, -0.362, 0.72)], 0.058)], 0.01, 0.008)); D.put(p)
p = D.part('lion_ribbon', 'Ribbon', '#c8362f', CLOTH, SEW).note('고름: 가슴에서 매듭짓고 두 가닥이 내려온다.')
p.raw(sculpt('ribbon', [ball((0.03, -0.385, 0.695), (0.085, 0.05, 0.065)), limb([(0.03, -0.385, 0.695), (0.12, -0.375, 0.735), (0.17, -0.37, 0.69), (0.10, -0.40, 0.68), (0.03, -0.385, 0.695)], (0.03, 0.03, 0.045)),
    limb([(0.02, -0.385, 0.68), (0.0, -0.392, 0.55), (-0.02, -0.40, 0.40)], (0.075, 0.022, 0.04)), limb([(0.05, -0.385, 0.68), (0.09, -0.388, 0.57), (0.10, -0.39, 0.46)], (0.07, 0.022, 0.04))], 0.012, 0.007)); D.put(p)
D.group('head', (0, -0.12, 1.04))  # 목
p = D.part('lion_head', 'Sea lion head', '#8f6e58', SKIN, GROW).note('머리: 둥근 이마와 짧은 주둥이, 빙그레 웃는 입, 작은 귀. 원점은 목.')
p.raw(sculpt('head', [ball((0, -0.03, 0.12), (0.345, 0.37, 0.33)), limb([(0, 0.03, -0.06), (0, -0.01, 0.06)], [0.31, 0.32], ', blend: 60 mm'),
    limb([(0, -0.13, 0.085), (0, -0.245, 0.062)], [(0.24, 0.20, 0.20), (0.155, 0.12, 0.125)], ', blend: 50 mm'),
    ball((0.048, -0.265, 0.055), (0.115, 0.11, 0.10), ', pair: true, blend: 12 mm'), ball((0, -0.235, 0.008), (0.11, 0.12, 0.07), ', blend: 20 mm'),
    limb([(0.158, 0.02, 0.135), (0.195, 0.055, 0.10)], [0.036, 0.022], ', pair: true, blend: 14 mm'),
    'cut(limb([[0, -330 mm, 30 mm], [32 mm, -322 mm, 10 mm], [76 mm, -280 mm, 20 mm], [112 mm, -215 mm, 58 mm]], d: 10 mm, pair: true), on_surface: 0, blend: 6 mm)'], 0.05, 0.0065)); D.put(p)
p = D.part('lion_nose', 'Nose', '#2a201d', SKIN, GROW).note('까만 코.'); p.raw(sculpt('nose', [ball((0, -0.318, 0.098), (0.062, 0.036, 0.042))], 0.006, 0.005)); D.put(p)
p = D.part('lion_eye', 'Eye', '#15100f', SKIN, GROW).note('크고 까만 눈.'); p.raw(sculpt('eye', [ball((0, 0, 0), (0.064, 0.030, 0.072))], 0.004, 0.006))
for s in (-1, 1): D.put(p, (s * 0.108, -0.168, 0.158), (0, 0, 1), norm((1, s * 0.62, 0)))
p = D.part('lion_glint', 'Glint', '#ffffff', SKIN, GROW).note('눈의 반짝임.'); p.raw(sculpt('glint', [ball((0, 0, 0), 0.017)], 0.002, 0.004))
for s in (-1, 1): D.put(p, (s * 0.108 - 0.010, -0.190, 0.176))
p = D.part('lion_blush', 'Blush', '#e79a86', SKIN, GROW).note('발그레한 볼.'); p.raw(sculpt('blush', [ball((0, 0, 0), (0.058, 0.02, 0.04))], 0.003, 0.006))
for s in (-1, 1): D.put(p, (s * 0.128, -0.186, 0.086), (0, 0, 1), norm((1, s * 0.85, 0)))
p = D.part('lion_whisker', 'Whiskers', '#f3ead9', SKIN, GROW).note('수염 세 가닥씩.')
for s in (-1, 1):
    for k in range(3): p.sweep([[s * 0.075, -0.285, 0.062 - k * 0.018], [s * 0.15, -0.27, 0.066 - k * 0.034], [s * 0.225, -0.225, 0.062 - k * 0.054]], ngon(0.0028, 4))
D.put(p)
D.group('flipper', (0.20, -0.04, 0.72))  # 오른쪽 어깨. 왼쪽은 게임에서 뒤집어 쓴다
p = D.part('lion_flipper', 'Front flipper', '#6f5344', SKIN, GROW).note('앞지느러미: 어깨에서 내려와 바닥을 짚는다. 원점은 어깨.')
p.raw(sculpt('flipper', [limb([(0.02, 0.0, 0.0), (0.09, -0.02, -0.22), (0.13, -0.05, -0.47), (0.24, -0.12, -0.575), (0.37, -0.20, -0.588)], [(0.17, 0.20, 0.17), (0.13, 0.19, 0.15), (0.12, 0.19, 0.11), (0.19, 0.20, 0.06), (0.15, 0.10, 0.03)])], 0.03, 0.009)); D.put(p)
p = D.part('lion_sleeve', 'Striped sleeve', '#f3ead9', CLOTH, SEW).note('색동 소매: 앞지느러미 위쪽을 감싼다.')
p.raw(sculpt('sleeve', [limb([(0.0, 0.0, 0.03), (0.075, -0.015, -0.18), (0.105, -0.03, -0.33)], [(0.24, 0.27, 0.24), (0.21, 0.27, 0.2), (0.24, 0.30, 0.10)])], 0.03, 0.009)); D.put(p)
D.save()

# ───────── 펭귄 ─────────
D = begin('penguin', '동그란 펭귄', '키 0.68 m')
D.group('penguin')
p = D.part('pen_body', 'Penguin body', '#2f3a4d', SKIN, GROW).note('펭귄의 몸: 통통한 배, 짧은 꼬리, 둥근 머리.')
p.raw(sculpt('body', [limb([(0, 0.03, 0.17), (0, 0.0, 0.32), (0, -0.01, 0.47)], [(0.34, 0.33, 0.30), (0.33, 0.31, 0.32), (0.22, 0.21, 0.2)]), ball((0, -0.02, 0.575), (0.235, 0.235, 0.215), ', blend: 40 mm'),
    limb([(0, 0.15, 0.10), (0, 0.24, 0.05)], [0.11, 0.04], ', blend: 30 mm')], 0.03, 0.007)); D.put(p)
p = D.part('pen_wing', 'Wing', '#2a3446', SKIN, GROW).note('짧은 날개.')
p.raw(sculpt('wing', [limb([(0.145, 0.0, 0.42), (0.205, 0.0, 0.31), (0.245, 0.02, 0.185)], [(0.045, 0.10, 0.10), (0.045, 0.125, 0.10), (0.022, 0.06, 0.05)], ', pair: true')], 0.01, 0.006)); D.put(p)
p = D.part('pen_beak', 'Beak', '#f0a13c', SKIN, GROW).note('주황 부리.'); p.raw(sculpt('beak', [limb([(0, -0.12, 0.565), (0, -0.185, 0.553)], [(0.062, 0.06, 0.05), 0.020])], 0.006, 0.005)); D.put(p)
p = D.part('pen_foot', 'Feet', '#ee9a35', SKIN, GROW).note('넓적한 발.'); p.raw(sculpt('foot', [limb([(0.075, 0.0, 0.028), (0.085, -0.10, 0.018)], [(0.075, 0.07, 0.05), (0.115, 0.08, 0.03)], ', pair: true')], 0.01, 0.007)); D.put(p)
p = D.part('pen_eye', 'Eye', '#120f10', SKIN, GROW).note('까만 눈.'); p.raw(sculpt('eye', [ball((0, 0, 0), (0.026, 0.014, 0.030))], 0.002, 0.003))
for s in (-1, 1): D.put(p, (s * 0.058, -0.122, 0.602), (0, 0, 1), norm((1, s * 0.55, 0)))
D.save()

# ───────── 가오리: 아래에서 올려다보면 웃는 얼굴 ─────────
D = begin('ray', '웃는 가오리', '너비 2 m, 아래쪽에 웃는 입')
D.group('ray')
p = D.part('ray_body', 'Ray body', '#3f5f86', SKIN, GROW).note('가오리의 몸: 넓은 날개가 둥글게 펼쳐지고 가운데가 도톰하다.')
edge = [(0, -0.50), (0.16, -0.47), (0.42, -0.30), (0.78, -0.08), (1.02, 0.12), (0.74, 0.22), (0.44, 0.38), (0.20, 0.50), (0, 0.52), (-0.20, 0.50), (-0.44, 0.38), (-0.74, 0.22), (-1.02, 0.12), (-0.78, -0.08), (-0.42, -0.30), (-0.16, -0.47)]
p.raw(sculpt('ray', [f'slab({outline(edge)}, 110 mm, on: xy, round: 420 mm)', ball((0, -0.02, 0.018), (0.46, 0.92, 0.17), ', blend: 60 mm'),
    limb([(0.13, -0.44, 0.0), (0.15, -0.60, -0.005)], [(0.10, 0.09, 0.06), (0.05, 0.05, 0.035)], ', pair: true, blend: 40 mm')], 0.04, 0.014)); D.put(p)
p = D.part('ray_tail', 'Tail', '#35506f', SKIN, GROW).note('가는 꼬리.'); p.raw(sculpt('tail', [limb([(0, 0.44, 0.02), (0.02, 0.85, 0.03), (-0.02, 1.30, 0.01)], [0.07, 0.034, 0.014])], 0.01, 0.008)); D.put(p)
p = D.part('ray_smile', 'Smile', '#2d3f55', SKIN, GROW).note('배 쪽의 웃는 입과 콧구멍.')
p.raw(sculpt('smile', [limb([(-0.13, -0.255, -0.071), (-0.07, -0.215, -0.074), (0, -0.20, -0.076), (0.07, -0.215, -0.074), (0.13, -0.255, -0.071)], 0.022), ball((0.085, -0.33, -0.060), (0.05, 0.034, 0.022), ', pair: true')], 0.004, 0.006)); D.put(p)
p = D.part('ray_gill', 'Gills', '#8fa6bb', SKIN, GROW).note('아가미 다섯 쌍.')
p.raw(sculpt('gills', [limb([(0.085 + k * 0.004, -0.10 + k * 0.05, -0.071), (0.15 - k * 0.008, -0.115 + k * 0.05, -0.066)], 0.014, ', pair: true') for k in range(5)], 0.002, 0.005)); D.put(p)
p = D.part('ray_eye', 'Eye', '#17171c', SKIN, GROW).note('위쪽 눈.'); p.raw(sculpt('eye', [ball((0.17, -0.36, 0.045), 0.05, ', pair: true')], 0.002, 0.006)); D.put(p)
D.save()

# ───────── 바다거북 ─────────
D = begin('turtle', '바다거북', '길이 1.1 m')
D.group('turtle')
p = D.part('tur_shell', 'Shell', '#5f7a4a', SKIN, GROW).note('등딱지: 둥근 물방울 모양.')
p.raw(sculpt('shell', [limb([(0, -0.24, 0.05), (0, 0.05, 0.06), (0, 0.36, 0.02)], [(0.56, 0.40, 0.26), (0.72, 0.62, 0.34), (0.22, 0.20, 0.10)]), 'cut(slab(rect(2 m, 2 m), 400 mm, on: xy, at: [0, 0, -215 mm]), blend: 30 mm)'], 0.05, 0.012)); D.put(p)
p = D.part('tur_belly', 'Belly', '#efe0ae', SKIN, GROW).note('연노란 배.'); p.raw(sculpt('belly', [ball((0, 0.02, -0.012), (0.58, 0.72, 0.13))], 0.02, 0.012)); D.put(p)
p = D.part('tur_skin', 'Head and flippers', '#7d9a63', SKIN, GROW).note('머리와 노 같은 지느러미 넷.')
p.raw(sculpt('skin', [limb([(0, -0.38, 0.02), (0, -0.50, 0.05)], [0.13, 0.12]), ball((0, -0.575, 0.065), (0.165, 0.20, 0.145), ', blend: 30 mm'),
    limb([(0.24, -0.24, 0.0), (0.46, -0.33, -0.01), (0.70, -0.20, -0.02), (0.82, 0.0, -0.03)], [(0.13, 0.17, 0.06), (0.17, 0.17, 0.045), (0.16, 0.18, 0.032), (0.06, 0.08, 0.02)], ', pair: true'),
    limb([(0.20, 0.28, -0.01), (0.34, 0.42, -0.02), (0.40, 0.53, -0.02)], [(0.12, 0.12, 0.05), (0.13, 0.13, 0.035), (0.06, 0.06, 0.02)], ', pair: true')], 0.03, 0.010)); D.put(p)
p = D.part('tur_eye', 'Eye', '#15130f', SKIN, GROW).note('까만 눈.'); p.raw(sculpt('eye', [ball((0.066, -0.625, 0.082), (0.026, 0.036, 0.036), ', pair: true')], 0.002, 0.005)); D.put(p)
D.save()
