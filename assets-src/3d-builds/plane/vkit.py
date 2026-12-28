"""탈것 모델(plane, cabin, ship, port, airport, train, cablecar, boats)이 함께 쓰는 3D Builds 도구. market/pd.py 위에 얹는다. 단위 m, 앞이 -Y, 위가 +Z."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../market'))
from pd import *
IRON = '"Cast iron" (density: 7200 kg/m3)'; STEEL = '"Steel" (density: 7850 kg/m3)'; ALU = '"6061-T6"'; CLOTH = '"Canvas" (density: 500 kg/m3)'; GLASS = '"Glass" (density: 2500 kg/m3)'
PLASTIC = '"PLA"'; RUBBER = '"Rubber" (density: 1100 kg/m3)'; FOAM = '"Foam" (density: 60 kg/m3)'; FOOD = '"Food" (density: 900 kg/m3)'; STONE = '"Concrete" (density: 2300 kg/m3)'; CHINA = '"Stoneware" (density: 2300 kg/m3)'
PAPER = '"Paper" (density: 700 kg/m3)'; SNOW = '"Ice" (density: 917 kg/m3)'
WOOD = '"Pine" (density: 520 kg/m3)'

def dot(a, b): return sum(x * y for x, y in zip(a, b))

def ring3(p, poly, axis=None):
    """한 평면 위의 3차원 점들로 스케치 하나를 만들고 이름을 돌려준다."""
    o = poly[0]; x = norm(sub(poly[1], poly[0]))
    z = [0, 0, 0]
    for a, b in zip(poly, poly[1:] + poly[:1]): z = add(z, cross(sub(a, o), sub(b, o)))
    z = norm(z)
    if axis is not None and dot(z, axis) < 0: z = mul(z, -1)
    x = norm(sub(x, mul(z, dot(x, z)))); y = cross(z, x)
    f, s = p.id('fr'), p.id('ring')
    p.lines.append(f'  frame {f} = place(origin: {pt(o)}, z: {unit(z)}, x: {unit(x)})')
    p.lines.append(f'  sketch {s} on {f} {{ outline = polygon({pts([[dot(sub(q, o), x), dot(sub(q, o), y)] for q in poly])}) }}')
    return s

def skin(p, polys, axis=None, cut=False):
    """단면(3차원 다각형) 목록을 둘씩 이어 몸체를 만든다. 점 수가 모두 같아야 한다."""
    names = [ring3(p, q, axis) for q in polys]
    for a, b in zip(names, names[1:]): p.lines.append(f'  {p.id("hollow")} = cut(loft: [{a}, {b}])' if cut else f'  {p.id("band")} = loft([{a}, {b}])')

def pill(w, h, k=3, cx=0.0, cy=0.0, r=None):
    """둥근 네모. 한 모서리에 k조각."""
    r = min(w, h) / 2 if r is None else r; out = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(k + 1):
            a = math.radians(a0 + 90 * i / k); q = [cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (h / 2 - r) + r * math.sin(a)]
            if not out or math.dist(out[-1], q) > 1e-5: out.append(q)
    if math.dist(out[0], out[-1]) < 1e-5: out.pop()
    return out

def frame2(p, outer, inner, plane, at, depth):
    """가운데가 빈 테."""
    return p.prism(outer, plane, at, depth, holes=f'polygon({pts(inner)})')

def sag(a, b, drop, k):
    """a에서 b로 늘어진 줄 위의 점 k+1개."""
    return [[lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t) - drop * 4 * t * (1 - t)] for t in (i / k for i in range(k + 1))]

SQ = lambda r: [[-r, -r], [r, -r], [r, r], [-r, r]]

def soft(p, prof, x0, x1, edge=0.03, inset=0.10, cuts=(), axis='x'):
    """옆에서 본 윤곽(y, z)을 x 쪽으로 늘이고 양 끝을 둥글게 죈 쿠션 모양. cuts는 색을 나눌 자리의 x."""
    cy, cz = sum(q[0] for q in prof) / len(prof), sum(q[1] for q in prof) / len(prof)
    small = [[lerp(a, cy, inset), lerp(b, cz, inset)] for a, b in prof]
    xs = [(x0, small), (x0 + edge, prof)] + [(c, prof) for c in cuts] + [(x1 - edge, prof), (x1, small)]
    skin(p, [[[x, a, b] if axis == 'x' else [a, x, b] for a, b in q] for x, q in xs], (1, 0, 0) if axis == 'x' else (0, 1, 0))

def dish(p, prof, hollow, sides, at=(0, 0, 0)):
    """그릇: 겉은 prof, 속은 hollow (반지름, 높이)."""
    p.lathe(prof, sides, at); p.bowl(hollow, sides, at)
