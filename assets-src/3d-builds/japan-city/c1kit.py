"""나라 (1) 모델들이 함께 쓰는 도구. market/pd.py 위에 휜 지붕, 자세, 꽃과 잎을 더한다. 길이는 m, 앞이 -Y, 위가 +Z."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'market'))
from pd import *

STONE = '"Granite" (density: 2650 kg/m3)'; LIME = '"Lime plaster" (density: 1600 kg/m3)'; TILE = '"Fired clay" (density: 1900 kg/m3)'
PAPER = '"Paper" (density: 400 kg/m3)'; SILK = '"Silk" (density: 300 kg/m3)'; CLOTH = '"Canvas" (density: 500 kg/m3)'; GLASS = '"Glass" (density: 2500 kg/m3)'
BRICK = '"Brick" (density: 1900 kg/m3)'; BRONZE = '"Bronze" (density: 8700 kg/m3)'; GOLD = '"Gold leaf on wood" (density: 700 kg/m3)'; SNOW = '"Packed snow" (density: 400 kg/m3)'
ICE = '"Ice" (density: 917 kg/m3)'; LEAF = '"Leaf" (density: 600 kg/m3)'; STEEL = '"Steel" (density: 7850 kg/m3)'; FOOD = '"Food" (density: 900 kg/m3)'; THATCH = '"Thatch" (density: 200 kg/m3)'
BAMBOO = '"Bamboo" (density: 700 kg/m3)'; JADE = '"Jade" (density: 3000 kg/m3)'

def pose(yaw=0.0, pitch=0.0, roll=0.0):
    """z축과 x축을 돌려준다. 부품을 roll(x축), pitch(y축), yaw(z축) 순서로 돌린다. 도 단위."""
    r, p, y = (math.radians(v) for v in (roll, pitch, yaw))
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    x = (cy * cp, sy * cp, -sp); z = (cy * sp * cr + sy * sr, sy * sp * cr - cy * sr, cp * cr)
    return z, x
def aim(z, hint=(0, 0, 1)):
    """z 방향을 보게 하는 축 두 개."""
    z = norm(z); x = cross(hint, z)
    if sum(c * c for c in x) < 1e-6: x = cross((0, 1, 0), z)
    return z, norm(x)
def arc(cx, cy, r, a0, a1, k, ry=None):
    ry = ry or r; return [[cx + r * math.cos(math.radians(lerp(a0, a1, i / k))), cy + ry * math.sin(math.radians(lerp(a0, a1, i / k)))] for i in range(k + 1)]
def polys(shapes): return ' + '.join(f'polygon({pts(s)})' for s in shapes)
def rects(list_): return ' + '.join(f'rect({n(w)}, {n(h)}, center: {pt([x, y])})' for x, y, w, h in list_)

class Curved:
    """휜 지붕 한 면. 처마에서 안쪽으로 d만큼 들어간 높이가 h(d)이고, 귀로 갈수록 lift만큼 들린다.
    hip이면 옆 선이 45도로 좁아지고, 아니면 너비가 그대로인 맞배지붕이다. 면은 -Y를 보고 처마가 y=-ey에 있다."""
    def __init__(s, tag, ex, ey, eave, rise, top, curve=0.35, lift=0.35, hip=True, power=2.6, fade=0.7, narrow=0.0):
        s.tag, s.ex, s.ey, s.eave, s.rise, s.top, s.curve, s.lift, s.hip, s.power, s.fade, s.narrow = tag, ex, ey, eave, rise, top, curve, lift, hip, power, fade, narrow
    def h(s, d):
        t = d / s.top; return s.eave + s.rise * ((1 - s.curve) * t + s.curve * t * t)
    def half(s, d): return s.ex - d if s.hip else s.ex - s.narrow * d
    def z(s, x, d): return s.h(d) + s.lift * min(1, abs(x) / max(0.01, s.half(d))) ** s.power * max(0, 1 - max(0, d) / (s.top * s.fade)) ** 1.4
    def at(s, x, d): return [x, -(s.ey - d), s.z(x, d)]
    def slab(s, D, title='Roof bed', color='#3a3e44', thick=0.08, stations=3, us=(0, 0.4, 0.72, 0.9, 1), material=TILE):
        """바탕 면: 처마와 나란한 단면을 이어서 만든다."""
        p = D.part(f'{s.tag}_bed', title, color, material, 'mold').note('지붕 바탕. 귀로 갈수록 살짝 들린다.')
        u = [-a for a in reversed(us) if a] + list(us); names = []
        for i in range(stations):
            d = s.top * (i / (stations - 1)) ** 1.15; w = max(0.02, s.half(d))
            up = [[w * c, s.z(w * c, d)] for c in u]; lo = [[a, b - thick] for a, b in reversed(up)]
            k = p.id('rib'); names.append(k); p.lines.append(f'  sketch {k} on xz({n(s.ey - d)}) {{ outline = polygon({pts(up + lo)}) }}')
        for a, b in zip(names, names[1:]): p.lines.append(f'  {p.id("bed")} = loft([{a}, {b}])')
        ds = [s.top * (i / (stations - 1)) ** 1.15 for i in range(stations)]
        net(D, p.name, [[s.at(max(0.02, s.half(d)) * c, d) for c in u] for d in ds], thick)
        return p
    def rows(s, D, pitch, section, segs=2, title='Tile rows', color='#4a4f55', inset=0.05, sink=0.0, material=TILE):
        """기와 줄: 처마에서 위로 올라간다. 귀에서는 짧아진다."""
        p = D.part(f'{s.tag}_rows', title, color, material, 'mold then "firing"').note('둥근 기와 줄. 한 줄이 처마에서 위까지 이어진다.')
        x = pitch / 2; s.xs = []
        while x < s.ex - inset:
            top = min(s.top, s.ex - x + 0.02) if s.hip else s.top
            if top > pitch * 0.3:
                c = segs if top > s.top * 0.55 else 1
                for sx in (-1, 1):
                    path = [s.at(sx * x, -0.015 + (top + 0.015) * (j / c) ** 1.15) for j in range(c + 1)]
                    for q in path: q[2] -= sink
                    p.sweep(path, section); s.xs.append(sx * x)
            x += pitch
        return p
    def rafters(s, D, pitch, inner, w=0.07, h=0.09, drop=0.08, title='Rafters', color='#8a4a30', start=0.12):
        """서까래: 처마 밑에 나란히 놓인 네모 나무."""
        p = D.part(f'{s.tag}_rafters', title, color).note('처마 밑 서까래.')
        k = int(s.ex / pitch); x = -k * pitch
        while x < s.ex - 0.1:
            far = min(inner, s.ex - abs(x) - 0.05) if s.hip else inner
            if far > start + 0.1:
                a, b = s.at(x, far), s.at(x, start); a[2] -= drop + h / 2; b[2] -= drop + h / 2
                p.beam(a, b, [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]])
            x += pitch
        return p
    def hipline(s, D, w=0.2, h=0.2, segs=3, title='Hip ridge', color='#54595f', kick=0.06, tail=0.0):
        """귀마루: 귀를 따라 내려오는 띠."""
        p = D.part(f'{s.tag}_hip', title, color, TILE, 'mold').note('귀마루. 끝이 살짝 들린다.')
        path = []
        for i in range(segs + 1):
            d = lerp(s.top, -tail, (i / segs) ** 0.8); path.append([s.ex - d, -(s.ey - d), s.h(d) + s.lift * max(0, 1 - max(0, d) / (s.top * s.fade)) ** 1.4 + 0.02 + (kick if i == segs else 0)])
        p.sweep(path, [[-w / 2, -0.06], [w / 2, -0.06], [w * 0.34, h], [-w * 0.34, h]]); s.hip_end = path[-1]
        return p

def plate(p, points, t=0.0015, gap=0.0015):
    """공간의 점 서넛으로 만든 얇은 판(잎, 꽃잎, 천). 점들은 한 평면에 있어야 한다. 옆의 판과 닿지 않게 조금 줄인다."""
    m = [sum(q[i] for q in points) / len(points) for i in range(3)]; points = [add(q, mul(norm(sub(m, q)), gap * 2)) for q in points]
    a, b = points[0], points[1]; x = norm(sub(b, a)); z = norm(cross(x, sub(points[2], a))); y = cross(z, x); f = p.id('spot'); s = p.id('shape')
    flat = [[sum(u * v for u, v in zip(sub(q, a), x)), sum(u * v for u, v in zip(sub(q, a), y))] for q in points]
    p.lines.append(f'  frame {f} = place(origin: {pt(a)}, z: {unit(z)}, x: {unit(x)})'); p.lines.append(f'  sketch {s} on {f} {{ outline = polygon({pts(flat)}) }}'); p.lines.append(f'  {p.id("leaf")} = extrude({s}, {n(t)})')

def sections(D, p, plane, secs):
    """배나 휜 다리처럼 단면이 바뀌는 몸. secs는 (자리, 도형) 목록이고 도형의 점 수는 모두 같다. 변환할 때 같은 점으로 다시 짠다."""
    names = []; put = dict(xz=lambda a, u, v: [u, -a, v], yz=lambda a, u, v: [a, u, v], xy=lambda a, u, v: [u, v, a])[plane]
    for at, shape in secs: k = p.id('rib'); names.append(k); p.lines.append(f'  sketch {k} on {plane}({n(at)}) {{ outline = polygon({pts(shape)}) }}')
    for a, b in zip(names, names[1:]): p.lines.append(f'  {p.id("hull")} = loft([{a}, {b}])')
    if not hasattr(D, 'nets'): D.nets = {}
    D.nets[p.name] = dict(sections=[[[round(v, 4) for v in put(at, *q)] for q in shape] for at, shape in secs]); json.dump(D.nets, open(os.path.join(D.root, 'nets.json'), 'w'))
    return p

def domes(k, low=0.0, turn=0.0):
    """공 위에 고르게 흩어진 방향들. low는 가장 낮은 높이(-1~1)."""
    out = []
    for j in range(k): e = math.asin(lerp(1, low, (j + 0.5) / k)); a = 2.39996 * j + turn; out.append([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])
    return out
def blooms(D, name, title, color, dirs, size, center, r, sides=5, rng=None, tilt=0.25, sizes=0.28, puff=0.10):
    """둥근 덤불 위에 바깥을 보고 핀 꽃들. 꽃 하나가 얇은 다각형 판이다."""
    p = D.parts.get(name) or D.part(name, title, color, LEAF, '"growing"').note('바깥을 보고 핀 꽃송이들.'); rng = rng or random.Random(1)
    r3 = r if isinstance(r, (list, tuple)) else (r, r, r)
    for d in dirs:
        d = norm(add(d, [rng.uniform(-0.16, 0.16) for _ in range(3)])); g = rng.uniform(1 - puff, 1 + puff); q = [c + v * k * g for c, v, k in zip(center, d, r3)]; z, x = aim(add(d, [rng.uniform(-tilt, tilt) for _ in range(3)]), (0.3, 0.2, 1)); y = cross(z, x); s = size * rng.uniform(1 - sizes, 1 + sizes); t = rng.uniform(0, 6)
        f = p.id('spot'); a = p.id('shape'); p.lines.append(f'  frame {f} = place(origin: {pt(q)}, z: {unit(z)}, x: {unit(x)})'); p.lines.append(f'  sketch {a} on {f} {{ outline = polygon({pts(ngon(s, sides, t))}) }}'); p.lines.append(f'  {p.id("bloom")} = extrude({a}, 1.5 mm)')
    return p

def bricks(D, name, color, face, spots, holes, count, seed=3, w=0.30, h=0.11, title='Raised bricks'):
    """벽에서 살짝 도드라진 벽돌을 무리 지어 흩어 놓아 벽돌벽으로 읽히게 한다. face(u, v)는 벽 위의 점 (바깥으로 4 mm), spots는 (u0, u1, v0, v1), holes는 비울 네모들."""
    p = D.part(name, title, color, BRICK, 'mold').note('벽에서 조금 도드라진 벽돌들.'); r = random.Random(seed); used = set(); tries = 0
    while len(used) < count and tries < count * 30:
        tries += 1; u0, u1, v0, v1 = spots; ro = r.randrange(int((v1 - v0) / h)); shift = 0.5 * (ro % 2); co = r.randrange(int((u1 - u0) / w) - 1)
        for d in (0, 1, 2)[:r.choice((1, 2, 2, 3))]:
            a = u0 + (co + d + shift) * w; b = v0 + ro * h
            if (ro, co + d) in used or a + w > u1 or any(a + w > x0 and a < x1 and b + h > z0 and b < z1 for x0, x1, z0, z1 in holes): continue
            used.add((ro, co + d)); g = 0.008; plate(p, [face(a + g, b + g), face(a + w - g, b + g), face(a + w - g, b + h - g), face(a + g, b + h - g)], 0.0015, 0.0)
    return p

def net(D, part, rows, thick):
    """휜 판은 3D Builds가 잘게 쪼개므로, 같은 점을 적어 두고 변환할 때 그 점으로만 다시 짠다(nets.json). rows는 아래에서 위로."""
    if not hasattr(D, 'nets'): D.nets = {}
    D.nets[part] = dict(rows=[[[round(v, 4) for v in q] for q in r] for r in rows], thick=thick)
    json.dump(D.nets, open(os.path.join(D.root, 'nets.json'), 'w'))

def four(D, name, at=(0, 0, 0)):
    for a in (0, 90, 180, 270): D.turn(name, at, a)
def two(D, name, at=(0, 0, 0)):
    for a in (0, 180): D.turn(name, at, a)
