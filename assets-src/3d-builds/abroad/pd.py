"""3D Builds(Partdown) 파일을 쓰는 작은 도구. 길이는 미터로 받고 mm로 쓴다. 앞이 -Y, 위가 +Z."""
import json, math, os, glob

def n(v): return f'{round(v * 1000, 2):.2f}'.rstrip('0').rstrip('.') + ' mm'
def pt(p): return '[' + ', '.join(n(v) for v in p) + ']'
def pts(ps): return '[' + ', '.join(pt(p) for p in ps) + ']'
def unit(v): return '[' + ', '.join(f'{c:.10f}'.rstrip('0').rstrip('.') for c in v) + ']'
def sub(a, b): return [x - y for x, y in zip(a, b)]
def add(a, b): return [x + y for x, y in zip(a, b)]
def mul(a, k): return [x * k for x in a]
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def norm(a):
    l = math.sqrt(sum(x * x for x in a)); return [x / l for x in a]
def lerp(a, b, t): return a + (b - a) * t
def ngon(r, count, start=0.0, cx=0.0, cy=0.0, ry=None):
    ry = ry or r
    return [[cx + r * math.cos(start + 2 * math.pi * k / count), cy + ry * math.sin(start + 2 * math.pi * k / count)] for k in range(count)]

class Part:
    """부품 하나. 줄마다 이름을 자동으로 붙인다."""
    def __init__(self, name, title, color, material='"Pine" (density: 520 kg/m3)', made='saw then "planing"'):
        self.name, self.title, self.color, self.material, self.made = name, title, color, material, made
        self.lines, self.k = [], 0
    def id(self, tag):
        self.k += 1; return f'{tag}{self.k}'
    def note(self, text): self.lines.append(f'  // {text}'); return self
    def box(self, x0, x1, y0, y1, z0, z1, chamfer=0, soft=0, edges='top'):
        a = self.id('plan'); b = self.id('block')
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        self.lines.append(f'  sketch {a} on xy({n(z0)}) {{ outline = rect({n(x1 - x0)}, {n(y1 - y0)}, center: {pt([cx, cy])}) }}')
        self.lines.append(f'  {b} = extrude({a}, {n(z1 - z0)})')
        if chamfer: self.lines.append(f'  {self.id("edge")} = chamfer(edges({b}.{edges}), {n(chamfer)})')
        if soft: self.lines.append(f'  {self.id("edge")} = fillet(edges({b}.{edges}), {n(soft)})')
        return b
    def cutbox(self, x0, x1, y0, y1, z0, z1):
        a = self.id('hole'); b = self.id('gap')
        self.lines.append(f'  sketch {a} on xy({n(z1)}) {{ outline = rect({n(x1 - x0)}, {n(y1 - y0)}, center: {pt([(x0 + x1) / 2, (y0 + y1) / 2])}) }}')
        self.lines.append(f'  {b} = cut({a}, depth: {n(z1 - z0)})')
    def prism(self, outline, plane, at, depth, holes=None, extra=''):
        """평면 위의 도형을 밀어낸다. plane은 xy, xz, yz."""
        a = self.id('plan'); b = self.id('block')
        body = f'outline = polygon({pts(outline)})' if not isinstance(outline, str) else f'outline = {outline}'
        if holes: body = body.replace('outline =', 'whole =') + '\n    gaps = ' + holes + '\n    outline = whole - gaps\n  '
        self.lines.append(f'  sketch {a} on {plane}({n(at)}) {{ {body} }}')
        self.lines.append(f'  {b} = extrude({a}, {n(depth)}{extra})')
        return b
    def beam(self, a, b, section, up=(0, 0, 1)):
        """a에서 b까지 곧은 막대."""
        return self.sweep([a, b], section, up)
    def sweep(self, path, section, up=(0, 0, 1)):
        path = [[round(c * 1000, 2) / 1000 for c in p] for p in path]
        t = norm(sub(path[1], path[0])); x = norm(cross(up, t))
        f = self.id('start'); a = self.id('cross'); b = self.id('run')
        self.lines.append(f'  frame {f} = place(origin: {pt(path[0])}, z: {unit(t)}, x: {unit(x)})')
        self.lines.append(f'  sketch {a} on {f} {{ outline = polygon({pts(section)}) }}')
        if len(path) == 2:
            L = math.dist(path[0], path[1]); self.lines.append(f'  {b} = extrude({a}, {n(L)})')
        else: self.lines.append(f'  {b} = sweep({a}, along: {pts(path)}, bend: 0)')
        return b
    def lathe(self, profile, sides, at=(0, 0, 0), start=0.0, squash=1.0):
        """(반지름, 높이) 목록을 각기둥 조각으로 이어 둥근 모양을 만든다."""
        names = []
        for (r, z) in profile:
            s = self.id('ring'); names.append(s)
            self.lines.append(f'  sketch {s} on xy({n(at[2] + z)}) {{ outline = polygon({pts(ngon(r, sides, start, at[0], at[1], r * squash))}) }}')
        for p, q in zip(names, names[1:]): self.lines.append(f'  {self.id("band")} = loft([{p}, {q}])')
    def bowl(self, profile, sides, at=(0, 0, 0), start=0.0):
        """그릇 속처럼 둥글게 파낸다. (반지름, 높이)를 아래에서 위로 적는다."""
        names = []
        for (r, z) in profile:
            s = self.id('ring'); names.append(s)
            self.lines.append(f'  sketch {s} on xy({n(at[2] + z)}) {{ outline = polygon({pts(ngon(r, sides, start, at[0], at[1]))}) }}')
        for p, q in zip(names, names[1:]): self.lines.append(f'  {self.id("hollow")} = cut(loft: [{p}, {q}])')
    def raw(self, text): self.lines.append(text)
    def text(self):
        return (f'partdown 3\npart "{self.title}" {{\n  material {self.material}\n  color "{self.color}"\n  made by {self.made}\n\n'
                + '\n'.join(self.lines) + '\n\n  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n')

class Design:
    def __init__(self, root, title, about=''):
        self.root, self.title, self.parts, self.places = root, title, {}, []
        self.about = about; self.node, self.offset = '', (0, 0, 0)
    def part(self, *a, **k):
        p = Part(*a, **k); self.parts[p.name] = p; return p
    def group(self, node, offset=(0, 0, 0)): self.node, self.offset = node, offset
    def put(self, part, at=(0, 0, 0), z=(0, 0, 1), x=(1, 0, 0), mirror='none'):
        name = part.name if isinstance(part, Part) else part
        if mirror == 'yz': x = mul(x, -1)  # 거울에 비친 부품은 자기 x축도 뒤집혀 있다
        self.places.append((self.node, name, mirror, add(at, self.offset), z, x))
    def turn(self, part, at=(0, 0, 0), deg=0, mirror='none'):
        a = math.radians(deg); self.put(part, at, (0, 0, 1), (math.cos(a), math.sin(a), 0), mirror)
    def save(self):
        P = os.path.join(self.root, 'project'); os.makedirs(P, exist_ok=True)
        for f in glob.glob(P + '/*.txt') + glob.glob(P + '/*.json'): os.remove(f)
        for p in self.parts.values(): open(f'{P}/{p.name}.part.txt', 'w').write(p.text())
        groups = {}
        for node, name, mirror, at, z, x in self.places: groups.setdefault((node, name, mirror), []).append((at, z, x))
        s = f'partdown 3\nassembly "{self.title}" {{\n'
        if self.about: s += f'  // {self.about}\n'
        j = ''
        for (node, name, mirror), spots in groups.items():
            u = f'{node}__{name}' + ('' if mirror == 'none' else f'_{mirror}')
            opt = ('' if mirror == 'none' else f', mirror: {mirror}') + ('' if len(spots) == 1 else f', copies: {len(spots)}')
            s += f'  use {u} = part("{name}.part"{opt})\n'
            for k, (at, z, x) in enumerate(spots):
                item = u if len(spots) == 1 else f'{u}[{k}]'
                j += f'  frame {u}_at{k} = place(origin: {pt(at)}, z: {unit(z)}, x: {unit(x)})\n  joint {u}_set{k} = fixed({u}_at{k}, {item}.base, same_way: true)\n'
        open(f'{P}/main.asm.txt', 'w').write(s + '\n' + j + '}\n')
        json.dump({"v": 1, "createdOnFiles": {"v": 1, "at": "2026-12-28T14:30:00Z"}, "title": self.title, "units": "engineering", "couldInjure": False, "risks": [], "suggest": []},
                  open(f'{P}/design.json', 'w'), ensure_ascii=False)
        open(f'{P}/manifest.txt', 'w').write('{"kernel":3,"assets":1}\n')
