"""나라 모델(venice, vienna, prague, america, sydney, singapore, quebec, nice, philippines, kazakh)이 함께 쓰는 건물 부품 도구.

단위는 m, 앞이 -Y, 위가 +Z. 벽 하나에 붙는 부품(창, 문, 난간)은 앞벽(-Y)에 붙은 모습으로 만들고 place(..., deg)로 다른 벽에 돌려 붙인다.
"""
import sys, os, json, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'market'))
from pd import *
STONE = '"Limestone" (density: 2300 kg/m3)'; PLASTER = '"Plaster" (density: 1400 kg/m3)'; IRON = '"Cast iron" (density: 7200 kg/m3)'; GLASS = '"Glass" (density: 2500 kg/m3)'
TILE = '"Fired clay" (density: 1900 kg/m3)'; CLOTH = '"Canvas" (density: 500 kg/m3)'; BRASS = '"Brass" (density: 8500 kg/m3)'; ICE = '"Ice" (density: 917 kg/m3)'; FOOD = '"Bread" (density: 350 kg/m3)'
STEEL = '"Steel" (density: 7850 kg/m3)'; WOOD = '"Pine" (density: 520 kg/m3)'; FLOWER = '"Foam" (density: 60 kg/m3)'

class Place(Design):
    """노드마다 원점(offset)을 layout.json에 적어 Blender 스크립트가 읽게 한다."""
    def __init__(self, root, title, about=''): super().__init__(root, title, about); self.layout = {}
    def group(self, node, offset=(0, 0, 0)):
        key = node.replace('-', '_'); super().group(key, offset); self.layout[key] = dict(name=node, offset=list(offset))
    def new(self, name, title, color='#cccccc', material=STONE, made='carve', note=None):
        p = self.part(name, title, color, material, made)
        p.note(note or title); return p
    def save(self):
        super().save(); json.dump(self.layout, open(os.path.join(self.root, 'layout.json'), 'w'), indent=1)

def poly(ps): return f'polygon({pts(ps)})'
def both(items): return ' + '.join(items)

def rings(p, rows):
    """네모 테두리 (x0, x1, y0, y1, z)를 아래에서 위로 이어 붙인다. 몸체, 처마 돌림띠, 모임지붕에 쓴다."""
    names = []
    for x0, x1, y0, y1, z in rows:
        s = p.id('ring'); names.append(s)
        p.raw(f'  sketch {s} on xy({n(z)}) {{ outline = rect({n(x1 - x0)}, {n(y1 - y0)}, center: {pt([(x0 + x1) / 2, (y0 + y1) / 2])}) }}')
    for a, b in zip(names, names[1:]): p.raw(f'  {p.id("band")} = loft([{a}, {b}])')

def mass(p, x0, x1, y0, y1, prof):
    """건물 몸체. prof는 (바깥으로 나온 정도, 높이) 목록이라 받침, 띠, 처마 돌림띠가 모서리까지 한 번에 생긴다."""
    rings(p, [(x0 - o, x1 + o, y0 - o, y1 + o, z) for o, z in prof])

def arch(w, h, kind='round', n=6, cx=0.0, z=0.0):
    """창과 문의 바깥선. 왼쪽 아래에서 시작해 오른쪽, 위로 돈다."""
    r = w / 2; top = []; rise = 0.0
    if kind == 'flat': return [[cx - r, z], [cx + r, z], [cx + r, z + h], [cx - r, z + h]]
    if kind == 'round': rise = r; top = [[r * math.cos(math.pi * k / n), r * math.sin(math.pi * k / n)] for k in range(n + 1)]
    elif kind == 'seg':
        rise = w * 0.17; R = (r * r + rise * rise) / (2 * rise); a = math.asin(r / R)
        top = [[R * math.sin(a - 2 * a * k / n), R * math.cos(a - 2 * a * k / n) - R + rise] for k in range(n + 1)]
    else:
        if kind == 'gothic': rise = w * 0.866; side = [[-r + w * math.cos(math.pi / 3 * k / (n // 2)), w * math.sin(math.pi / 3 * k / (n // 2))] for k in range(n // 2 + 1)]
        if kind == 'ogee': rise = w * 1.08; side = [[r * a, w * b] for a, b in ((1, 0), (0.95, 0.26), (0.74, 0.50), (0.40, 0.68), (0.14, 0.84), (0, 1.08))]
        if kind == 'horse': rise = w * 0.62; side = [[r * a, w * b] for a, b in ((1, 0), (1.12, 0.14), (1.08, 0.30), (0.78, 0.50), (0.36, 0.60), (0, 0.66))]
        side[-1][0] = 0.0; top = side + [[-a, b] for a, b in reversed(side[:-1])]
    s = z + h - rise
    return [[cx - r, z], [cx + r, z]] + [[cx + a, s + b] for a, b in top]

def window(D, name, w, h, kind='flat', frame=0.10, depth=0.08, n=6, bars=(1, 1), sill=0.0, door=False, head=0.0, title='Window', color='#e6dfd0', bar=0.035):
    """창틀 하나와 유리판 둘(불 켜진 _g, 꺼진 _d). 창 아래 가운데가 원점이고 벽면은 y=0."""
    p = D.new(name, title + ' frame', color, STONE, 'carve', '창틀과 살. 벽에서 조금 나온다.')
    outer = arch(w + 2 * frame, h + frame * (2 if not door else 1), kind, n, 0, 0 if door else -frame)
    inner = arch(w, h + (0.2 if door else 0), kind, n, 0, -0.2 if door else 0)
    p.prism(outer, 'xz', 0, depth, holes=poly(inner))
    rise = {'flat': 0, 'round': w / 2, 'seg': w * 0.17, 'gothic': w * 0.866, 'ogee': w * 1.08, 'horse': w * 0.62}[kind]
    for i in range(bars[0]):
        x = -w / 2 + w * (i + 1) / (bars[0] + 1); t = h - rise + rise * (1 - (2 * abs(x) / w) ** 2) ** 0.5 * 0.97
        p.box(x - bar / 2, x + bar / 2, -0.045, 0, -0.01, t + (0.02 if kind == 'flat' else -0.01))
    for j in range(bars[1]):
        z = (h - rise if rise else h) * (j + 1) / (bars[1] + (0 if rise else 1)); p.box(-w / 2 - 0.01, w / 2 + 0.01, -0.042, 0, z - bar / 2, z + bar / 2)
    if sill: p.box(-w / 2 - frame - 0.05, w / 2 + frame + 0.05, -depth - sill, 0, -frame - 0.08, -frame + 0.005)
    if head: p.box(-w / 2 - frame - 0.08, w / 2 + frame + 0.08, -depth - head, 0, h + frame, h + frame + 0.10)
    for tag, what in (('_g', 'lit'), ('_d', 'dark')):
        q = D.new(name + tag, f'{title} glass, {what}', '#ffd998' if tag == '_g' else '#3e5163', GLASS, 'cast', '유리판. 앞면만 쓴다.'); q.prism(inner if not door else arch(w, h, kind, n), 'xz', 0, 0.016)
    return name

_rng = random.Random(27)
def place(D, name, at, deg=0, lit=None, chance=0.72):
    if lit is None: lit = _rng.random() < chance
    D.turn(name, at, deg); D.turn(name + ('_g' if lit else '_d'), at, deg)

def onwall(cx, cy, hx, hy, side, u, z):
    """건물 벽(front, right, back, left)에서 벽 가운데로부터 u만큼 옆, 높이 z인 자리와 도는 각도."""
    return {'front': ((cx + u, cy - hy, z), 0), 'right': ((cx + hx, cy + u, z), 90), 'back': ((cx - u, cy + hy, z), 180), 'left': ((cx - hx, cy - u, z), -90)}[side]

def quoins(p, x0, x1, y0, count, z0, z1, a=0.42, b=0.26, out=0.05, back=0.30):
    """앞쪽 두 모서리에 길고 짧은 돌을 번갈아 쌓는다."""
    h = (z1 - z0) / count
    for k in range(count):
        w, d = (a, b) if k % 2 else (b, a)
        z = z0 + h * k
        p.box(x0 - out, x0 + w, y0 - out, y0 + d, z + 0.02, z + h - 0.02); p.box(x1 - w, x1 + out, y0 - out, y0 + d, z + 0.02, z + h - 0.02)

def baluster(D, name, h=0.62, r=0.07, sides=4, color='#e9e3d6'):
    p = D.new(name, 'Baluster', color, STONE, 'turn', '난간 동자기둥.')
    p.lathe([(r * 0.75, 0), (r * 0.55, h * 0.10), (r * 1.1, h * 0.34), (r * 0.48, h * 0.76), (r * 0.95, h)], sides, start=math.pi / sides); return name

def plain(D, name, w, h, kind='flat', frame=0.09, n=4, color='#e6dfd0', title='Side window'):
    """옆벽과 뒷벽에 붙이는 단순한 창. 앞면만 남기므로 삼각형이 아주 적다."""
    p = D.new(name, title + ' frame', color, STONE, 'carve', '얇은 창틀과 가운데 살.')
    p.prism(arch(w + 2 * frame, h + 2 * frame, kind, n, 0, -frame), 'xz', 0, 0.04, holes=poly(arch(w, h, kind, n))); p.box(-0.022, 0.022, -0.038, 0, -0.01, h * 0.96)
    for tag, what in (('_g', 'lit'), ('_d', 'dark')): D.new(name + tag, f'{title} glass, {what}', '#ffd998', GLASS, 'cast').prism(arch(w, h, kind, n), 'xz', 0, 0.016)
    return name

def rail(D, name, length, h=0.80, step=0.24, bal=None, post=0.16, w=0.16, ends=True, color='#e9e3d6', deg=0, at=(0, 0, 0)):
    """곧은 난간. 가운데가 원점이고 x축 방향이다. 손잡이, 바닥 띠, 양 끝 기둥을 만들고 동자기둥을 놓는다."""
    if name not in D.parts:
        p = D.new(name, 'Balustrade rails', color, STONE, 'carve', '난간 손잡이와 받침, 기둥.')
        L = length / 2; p.box(-L, L, -w / 2, w / 2, 0, 0.09); p.box(-L, L, -w / 2 - 0.02, w / 2 + 0.02, h - 0.10, h)
        if ends:
            for x in (-L + post / 2, L - post / 2): p.box(x - post / 2, x + post / 2, -post / 2, post / 2, 0.02, h + 0.03); p.box(x - post / 2 - 0.02, x + post / 2 + 0.02, -post / 2 - 0.02, post / 2 + 0.02, h + 0.0, h + 0.07)
    D.turn(name, at, deg)
    if bal:
        room = length - (2 * post if ends else 0); k = max(1, round(room / step)); a = math.radians(deg)
        for i in range(k):
            x = -room / 2 + room * (i + 0.5) / k; D.turn(bal, (at[0] + x * math.cos(a), at[1] + x * math.sin(a), at[2] + 0.085), deg)

def chain(a, b, sag, count):
    """두 점 사이에 늘어진 줄의 점들."""
    return [[lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t) - sag * (1 - (2 * t - 1) ** 2)] for t in (k / count for k in range(count + 1))]

def tiny(D, name='spark', r=0.05, color='#ffe2a8'):
    """전구 하나(팔면체에 가까운 모양)."""
    p = D.new(name, 'Bulb', color, GLASS, 'mold', '밤에 켜지는 작은 전구.'); p.lathe([(r * 0.85, -r * 0.7), (r * 0.4, r)], 4); return name
