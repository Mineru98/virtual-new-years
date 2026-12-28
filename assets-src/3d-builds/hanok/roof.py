"""한옥 기와지붕을 3D Builds 부품으로 쓴다. 처마 선은 귀로 갈수록 들리고(앙곡) 밖으로 나간다(안허리곡)."""
import math
from pd import *

TILE = '"Fired clay" (density: 1900 kg/m3)'
R = 0.074
ROW = [[-R, -0.03], [-R * 0.92, 0.035], [-R * 0.48, 0.078], [R * 0.48, 0.078], [R * 0.92, 0.035], [R, -0.03]]
ROW3 = [[-R, -0.03], [-R * 0.62, 0.066], [R * 0.62, 0.066], [R, -0.03]]
def ridge_section(w, h):
    half = [(1.0, -0.12), (1.0, 0.10), (0.80, 0.14), (0.76, 0.56), (0.98, 0.60), (0.98, 0.72), (0.60, 0.78), (0.42, 0.96)]
    if w < 0.25: half = [(1.0, -0.12), (1.0, 0.12), (0.76, 0.18), (0.76, 0.56), (1.0, 0.62), (0.62, 0.92)]
    return [[-a * w / 2, b * h] for a, b in half] + [[a * w / 2, b * h] for a, b in reversed(half)]

class Roof:
    def __init__(s, tag, hip=True, ex=5.65, ey=3.8, eave=2.95, rise=2.25, curve=0.32, reach=3.95, lift=0.42, out=0.2, step=0.3, slab=0.08, sag=0.12, segs=5, ridge=(0.30, 0.46), low=(0.24, 0.32), section=ROW):
        s.tag, s.hip, s.ex, s.ey, s.eave, s.rise, s.curve, s.reach = tag, hip, ex, ey, eave, rise, curve, reach
        s.lift, s.out, s.step, s.slab, s.sag, s.segs, s.ridge, s.low, s.section = lift, out, step, slab, sag, segs, ridge, low, section
        s.dg = ex - reach if hip else 0
    def h(s, d):
        t = d / s.ey; return s.eave + s.rise * ((1 - s.curve) * t + s.curve * t * t)
    def up(s, d, c):
        fade = max(0, 1 - d / (s.ey * 0.62)) ** 2
        return s.lift * min(1, abs(c)) ** 2.6 * min(1.15, fade)
    def edge(s, c): return -s.out * min(1, abs(c)) ** 2.6
    def sink(s, x, d):
        """용마루 가운데가 살짝 처지게 한다."""
        return s.sag * (min(1, abs(x) / s.reach) ** 2) * max(0, (d - s.dg - 0.3) / (s.ey - s.dg - 0.3)) ** 2
    def cf(s, x, d): return x / (s.ex - d) if s.hip and d < s.dg else x / (s.reach if not s.hip else s.ex - s.dg)
    def front(s, x, d):
        c = s.cf(x, max(d, 0) if s.hip else d); return [x, -(s.ey - d), s.h(d) + s.up(d, c) + s.sink(x, d)]
    def side(s, y, d):
        c = y / (s.ey - max(d, 0)); return [s.ex - d, y, s.h(d) + s.up(d, c)]
    def steps(s, d0, d1):
        """처마(d0)에서 위(d1)로 올라가는 점들. 처마 가까이에 촘촘하다."""
        k = max(2, round(s.segs * (d1 - d0) / s.ey)); return [d0 + (d1 - d0) * (i / k) ** 1.25 for i in range(k + 1)]
    def rows_front(s):
        xs = []; x = s.step / 2
        limit = s.ex + s.out - 0.10 if s.hip else s.reach - 0.09
        while x < limit:
            c = min(1, x / (s.ex if s.hip else s.reach)); d0 = s.edge(c)
            top = s.ey - 0.04 if (not s.hip or x < s.reach - 0.09) else s.ex - x + 0.02
            if top - d0 > 0.16: xs.append((x, d0, top))
            x += s.step
        return xs
    def rows_side(s):
        ys = []; y = s.step / 2
        while y < s.ey + s.out - 0.10:
            c = min(1, y / s.ey); d0 = s.edge(c); top = s.dg + 0.42 if y < s.ey - s.dg - 0.4 else s.ey - y + 0.02
            if top - d0 > 0.16: ys.append((y, d0, top))
            y += s.step
        return ys
    def build(s, D):
        """부품을 만들고 놓는다."""
        g = s.tag
        ps = {}
        p = D.part(f'{g}_rows', 'Round tile rows of the front slope', '#4a4f55', TILE, 'mold then "firing"').note('수키와 줄: 한 줄이 처마에서 용마루까지 이어진다.')
        for x, a, b in s.rows_front(): p.sweep([s.front(x, d) for d in s.steps(a, b)], s.section)
        slab = D.part(f'{g}_slab', 'Tile bed of the front slope', '#3a3e44', TILE, 'mold').note('암키와 바닥: 살짝 휜 지붕면.')
        def patch(part, f, d0, d1, cx, count, k, tag):
            rows = []
            for i in range(k + 1):
                v = i / k; row = []
                for j in range(count + 1):
                    c = -1 + 2 * j / count; dlow = s.edge(c) if d0 is None else d0; d = dlow + (d1 - dlow) * v; row.append(f(cx(d) * c, d))
                rows.append(row)
            part.raw(f'  let {tag}_net = [' + ',\n    '.join(pts(r) for r in rows) + ']')
            part.raw(f'  {tag} = skin({tag}_net, thick: {n(s.slab)}, side: inside)')
        if s.hip:
            patch(slab, s.front, None, s.dg + 0.04, lambda d: s.ex - max(d, 0) if d > 0 else s.ex - d, 12, 4, 'skirt')
            up = D.part(f'{g}_crown', 'Upper tile bed under the main ridge', '#3a3e44', TILE, 'mold')
            patch(up, s.front, s.dg - 0.02, s.ey, lambda d: s.reach, 6, 4, 'crown')
            sl = D.part(f'{g}_wing', 'Tile bed of the side slope', '#3a3e44', TILE, 'mold')
            patch(sl, lambda y, d: s.side(y, d), None, s.dg + 0.04, lambda d: s.ey - d, 8, 4, 'wing')
            inner = D.part(f'{g}_wing_top', 'Tile bed under the gable', '#3a3e44', TILE, 'mold')
            patch(inner, lambda y, d: s.side(y, d), s.dg, s.dg + 0.5, lambda d: s.ey - d - 0.04, 4, 2, 'top')
            q = D.part(f'{g}_side_rows', 'Round tile rows of the side slope', '#4a4f55', TILE, 'mold then "firing"')
            for y, a, b in s.rows_side(): q.sweep([s.side(-y, d) for d in s.steps(a, b)], s.section)
        else: patch(slab, s.front, None, s.ey, lambda d: s.reach, 10, 5, 'slope')
        # 막새와 처마 끝 드림새
        m = D.part('makse', 'Round eave tile', '#5b6168', TILE, 'mold then "firing"').note('수막새: 수키와 줄 끝의 둥근 마구리.')
        m.raw(f'  sketch disc on xz {{ outline = polygon({pts(ngon(0.088, 8, math.pi / 8))}) }}\n  sketch face on xz(40 mm) {{ outline = polygon({pts(ngon(0.056, 8, math.pi / 8))}) }}\n  tile = loft([disc, face])')
        t = s.step / 2 - 0.05
        v = D.part(f'{g}_drip', 'Curved drip tile', '#4d5259', TILE, 'mold then "firing"').note('암막새: 줄 사이에서 아래로 휘어 내린 처마 끝.')
        v.prism([[-t, 0.0], [-t, -0.055], [-t * 0.5, -0.10], [t * 0.5, -0.10], [t, -0.055], [t, 0.0]], 'xz', 0, 0.022)
        # 마루(지붕 위의 띠)
        r = D.part(f'{g}_ridge', 'Main ridge', '#54595f', TILE, 'mold then "firing"').note('용마루: 기와를 켜켜이 쌓은 띠. 양 끝이 들린다.')
        L = s.reach + 0.06; k = 8
        r.sweep([[L * (-1 + 2 * i / k), 0, s.front(min(s.reach, L * abs(-1 + 2 * i / k)), s.ey)[2] - 0.02 + (0.02 if i in (0, k) else 0)] for i in range(k + 1)], ridge_section(*s.ridge))
        e = D.part('mangwa', 'Ridge end tile', '#5b6168', TILE, 'mold then "firing"').note('망와: 마루 끝을 막는 둥근 판.')
        e.prism([[-0.15, -0.06], [0.15, -0.06], [0.17, 0.16], [0.14, 0.33], [0.06, 0.43], [-0.06, 0.43], [-0.14, 0.33], [-0.17, 0.16]], 'xz', -0.02, 0.05)
        w = D.part(f'{g}_drop', 'Gable ridge', '#54595f', TILE, 'mold then "firing"').note('내림마루: 용마루 끝에서 흘러내린다.')
        x = s.reach - 0.10; d1 = s.dg - 0.12 if s.hip else s.edge(1) + 0.05
        path = [s.front(x, d) for d in [lerp(s.ey - 0.05, d1, i / 5) for i in range(6)]]; path[-1][2] += 0.02; w.sweep(path, ridge_section(*s.low))
        ends = [(path[-1], 0)]
        if s.hip:
            c = D.part(f'{g}_hip', 'Corner ridge', '#54595f', TILE, 'mold then "firing"').note('추녀마루: 귀를 따라 내려가 끝이 살짝 들린다.')
            path = []
            for i in range(6):
                d = lerp(s.dg + 0.12, -s.out + 0.10, i / 5); path.append([s.ex - d, -(s.ey - d), s.h(d) + s.up(d, 1) - 0.02 + (0.05 if i == 5 else 0)])
            c.sweep(path, ridge_section(*s.low)); ends.append((path[-1], 45))
        s.ends = ends
        # 놓기
        put = D.put
        for mir in ('none', 'yz', 'xz'):
            put(f'{g}_rows', mirror=mir)
            put(f'{g}_drop', mirror=mir)
            if s.hip: put(f'{g}_side_rows', mirror=mir); put(f'{g}_hip', mirror=mir)
        for name in [f'{g}_rows', f'{g}_drop'] + ([f'{g}_side_rows', f'{g}_hip'] if s.hip else []): D.turn(name, deg=180)
        for a in (0, 180):
            D.turn(f'{g}_slab', deg=a)
            if s.hip:
                for name in (f'{g}_crown', f'{g}_wing', f'{g}_wing_top'): D.turn(name, deg=a)
        put(f'{g}_ridge')
        def face(name, p, deg, scale=None):
            for sx in (1, -1):
                for sy in (1, -1):
                    a = math.radians(deg); out = (math.sin(a) * sx, -math.cos(a) * sy, 0)
                    k = 0.115 if name == 'mangwa' else 0
                    put(name, ((p[0] + abs(out[0]) * k) * sx, (p[1] - abs(out[1]) * k) * sy, p[2]), (0, 0, 1), (-out[1], out[0], 0))
        for (p, deg) in ends: face('mangwa', p, deg)
        for sx in (1, -1): put('mangwa', (sx * (L + 0.006), 0, s.front(s.reach, s.ey)[2] + 0.05), (0, 0, 1), (0, sx, 0))
        for x, a, b in s.rows_front(): q = s.front(x, a); face('makse', [q[0], q[1] - 0.005, q[2] + 0.02], 0)
        if s.hip:
            for y, a, b in s.rows_side(): q = s.side(-y, a); face('makse', [q[0] + 0.005, q[1], q[2] + 0.02], 90)
        # 드림새는 줄 사이마다
        limit = s.ex + s.out - 0.2 if s.hip else s.reach - 0.1
        i = 0
        while i * s.step < limit:
            x = i * s.step; q = s.front(x, s.edge(min(1, x / (s.ex if s.hip else s.reach))))
            for sx in ((1, -1) if i else (1,)):
                for sy in (1, -1): put(f'{g}_drip', (q[0] * sx, (q[1] - 0.004) * sy, q[2] + 0.005), (0, 0, 1), (sy, 0, 0))
            i += 1
        if s.hip:
            i = 0
            while i * s.step < s.ey + s.out - 0.2:
                y = i * s.step; q = s.side(-y, s.edge(min(1, y / s.ey)))
                for sy in ((1, -1) if i else (1,)):
                    for sx in (1, -1): put(f'{g}_drip', ((q[0] + 0.004) * sx, q[1] * sy, q[2] + 0.005), (0, 0, 1), (0, sx, 0))
                i += 1
    def rafters(s, D, inner, size=0.065, step=None, beam=True):
        """서까래. inner는 벽 선에서 안쪽으로 들어가는 깊이(처마에서 잰 거리)."""
        g = s.tag; step = step or s.step
        p = D.part(f'{g}_rafters', 'Rafters', '#8a5f3c').note('서까래: 처마 밑으로 둥근 나무가 나란히 나온다. 귀에서는 부챗살처럼 벌어진다.')
        drop = s.slab + size * 0.95
        pivot = s.ex - inner - 0.1 if s.hip else 99
        x = step / 2
        sec = ngon(size, 5, -math.pi / 2)
        while x < (pivot if s.hip else s.reach - 0.05):
            a, b = s.front(x, inner), s.front(x, s.edge(s.cf(x, 0)) + 0.10); a[2] -= drop; b[2] -= drop
            p.beam(a, b, sec); x += step
        if s.hip:
            q = D.part(f'{g}_side_rafters', 'Side rafters', '#8a5f3c')
            y = step / 2
            while y < s.ey - inner - 0.1:
                a, b = s.side(-y, inner), s.side(-y, s.edge(y / s.ey) + 0.10); a[2] -= drop; b[2] -= drop
                q.beam(a, b, sec); y += step
            # 귀의 부챗살
            px, py = s.ex - inner - 0.1, s.ey - inner - 0.1
            zc = s.h(inner) - drop
            k = max(3, round((inner + 0.1) / step))
            for i in range(k):
                t = (i + 0.35) / k
                X = lerp(px, s.ex, t); c = X / s.ex; b = s.front(X, s.edge(c) + 0.10); b[2] -= drop; p.beam([lerp(px, px + 0.25, t), -py, zc + 0.02], b, sec)
                Y = lerp(py, s.ey, t); c = Y / s.ey; b = s.side(-Y, s.edge(c) + 0.10); b[2] -= drop; q.beam([px, -lerp(py, py + 0.25, t), zc + 0.02], b, sec)
            r = D.part(f'{g}_corner_beam', 'Corner beam', '#7d5334').note('추녀: 귀를 받치는 굵은 나무.')
            path = [[s.ex - d, -(s.ey - d), s.h(d) + s.up(d, 1) - s.slab - 0.12] for d in (inner + 0.25, inner * 0.55, -s.out + 0.16)]
            r.sweep(path, [[-0.08, -0.12], [0.08, -0.12], [0.08, 0.12], [-0.08, 0.12]])
        names = [f'{g}_rafters'] + ([f'{g}_side_rafters', f'{g}_corner_beam'] if s.hip else [])
        for name in names:
            for mir in ('none', 'yz', 'xz'): D.put(name, mirror=mir)
            D.turn(name, deg=180)
    def gable(s, D, inset=0.42):
        """합각(지붕 옆 세모 벽)과 박공판."""
        g = s.tag
        x = s.reach - inset
        wall = D.part(f'{g}_gable', 'Gable wall', '#e9e0d0', '"Lime plaster" (density: 1600 kg/m3)', 'cast as "Plastering"').note('합각벽: 회를 바른 세모 벽.')
        ds = [lerp(s.dg - 0.25 if s.hip else s.ey * 0.55, s.ey, i / 5) for i in range(6)]
        half = [[-(s.ey - d), s.front(x, d)[2] - s.slab - 0.01] for d in ds]
        outline = half + [[-a, b] for a, b in reversed(half[:-1])]
        wall.prism(outline, 'yz', x - 0.08, 0.08)
        b = D.part(f'{g}_barge', 'Barge board', '#6f4a2f').note('박공판: 지붕 옆 끝을 따라 붙인 널.')
        path = [[s.reach - 0.02, -(s.ey - d), s.front(s.reach, d)[2] - 0.17] for d in [lerp(s.ey, s.dg - 0.02 if s.hip else 0.02, i / 4) for i in range(5)]]
        b.sweep(path, [[-0.03, -0.12], [0.03, -0.12], [0.03, 0.12], [-0.03, 0.12]])
        for mir in ('none', 'yz', 'xz'): D.put(f'{g}_barge', mirror=mir)
        D.turn(f'{g}_barge', deg=180)
        for a in (0, 180): D.turn(f'{g}_gable', deg=a)
        return x
