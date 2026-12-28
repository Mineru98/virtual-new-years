"""건물 안의 방을 만드는 도구.

좌표는 모두 게임과 같다: x 오른쪽, y 위, z 화면 앞쪽(남쪽), 단위 m, 방 가운데 바닥이 (0, 0, 0).
움직이지 않는 것은 한 덩어리로 합쳐서 전등 빛과 창빛을 정점에 굽고, part()로 만든 것은 따로 움직일 수 있는 노드가 된다.

  r = Room('home')
  r.floor(-6, 6, -4.5, 4.5, '#b98a5c', 'wood')
  r.wall(-6, -4.5, 6, -4.5, 3.4, '#efe6d8', holes=[(8, 2.4, 0.9, 1.6)])   # 시작점에서 볼 때 오른쪽이 방 안쪽
  r.box((0, 0, -2), (1.6, 0.75, 0.8), '#8a5a35', layer='wood', bevel=0.02)
  r.lamp((0, 3, 0), '#ffd9a8', 60)
  with r.part('pot', (1, 0.9, -4)): r.cyl((1, 0.9, -4), 0.16, 0.18, '#3a3f49', metal=0.6)
  r.save('room-home')
"""
import math, os, subprocess, sys, contextlib
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(__file__))
import propkit as pk

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
V = lambda x, y, z: Vector((x, -z, y))

class Room:
    def __init__(self, name, tess=0.42, samples=128):
        pk.reset(); self.name = name; self.tess = tess; self.samples = samples
        self.static = []; self.parts = {}; self.now = None; self.lights = []

    # ---- 덩어리 ----
    def _add(self, bm, look, angle=38):
        me = bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('m', me); bpy.context.collection.objects.link(o)
        self._look(o, angle=angle, **look)
        (self.static if self.now is None else self.parts[self.now]['objects']).append(o)
        return o

    def _look(self, o, color, rough=0.6, metal=0.0, glow=0.0, layer='none', angle=38):
        pk.finish(o, color, rough, metal, glow, layer, angle)

    @contextlib.contextmanager
    def part(self, name, pivot=(0, 0, 0)):
        """이 안에서 만든 것은 name이라는 노드가 된다. 좌표는 그대로 방 좌표로 적고, 게임에서는 pivot을 원점으로 하는 노드로 나온다."""
        self.parts.setdefault(name, dict(objects=[], pivot=pivot)); before = self.now; self.now = name
        yield
        self.now = before

    # ---- 기본 모양. at은 밑면의 가운데이다 ----
    def box(self, at, size, color, bevel=0.0, turn=0.0, tilt=(0, 0), segments=1, **look):
        """size = (x 너비, y 높이, z 깊이). turn은 위에서 볼 때 반시계 방향(rad)"""
        x, y, z = at; w, h, d = size
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        bm.transform(Matrix.Diagonal((w, d, h, 1)))
        if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, w / 2.2, h / 2.2, d / 2.2), segments=segments, profile=0.6, affect='EDGES')
        bm.transform(Matrix.Translation(V(x, y + h / 2, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(tilt[0], 4, 'X') @ Matrix.Rotation(tilt[1], 4, 'Y'))
        return self._add(bm, dict(color=color, **look))

    def cyl(self, at, r, h, color, top=None, sides=18, axis='y', turn=0.0, bevel=0.0, **look):
        """axis가 'x'나 'z'이면 at에서 그 방향으로 h만큼 눕는다(가운데 기준)."""
        x, y, z = at; bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=r if top is None else top, depth=h)
        if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > 0.8], offset=bevel, segments=1, affect='EDGES')
        if axis == 'y': m = Matrix.Translation(V(x, y + h / 2, z))
        elif axis == 'x': m = Matrix.Translation(V(x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
        else: m = Matrix.Translation(V(x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
        bm.transform(Matrix.Translation(V(x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Translation(-V(x, y, z)) @ m)
        return self._add(bm, dict(color=color, **look))

    def ball(self, center, r, color, scale=(1, 1, 1), detail=2, **look):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=r)
        bm.transform(Matrix.Translation(V(*center)) @ Matrix.Diagonal((scale[0], scale[2], scale[1], 1)))
        return self._add(bm, dict(color=color, **look), angle=80)

    def lathe(self, at, profile, color, sides=20, **look):
        """profile = [(반지름, 높이), ...]을 돌려서 그릇이나 화병을 만든다."""
        x, y, z = at; bm = bmesh.new(); rings = []
        for r, h in profile:
            if r < 1e-4: rings.append([bm.verts.new(V(x, y + h, z))])
            else: rings.append([bm.verts.new(V(x + math.cos(a) * r, y + h, z + math.sin(a) * r)) for a in np.linspace(0, 2 * math.pi, sides, endpoint=False)])
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                quad = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
                quad = [v for k, v in enumerate(quad) if v not in quad[:k]]
                if len(quad) >= 3: bm.faces.new(quad)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return self._add(bm, dict(color=color, **look), angle=50)

    def prism(self, at, points, depth, color, plane='xy', bevel=0.0, **look):
        """points로 그린 도형을 depth만큼 밀어낸다. plane 'xy'는 z 방향, 'xz'는 위(y)로, 'zy'는 x 방향으로 민다. at은 도형의 원점이고 두께의 가운데이다('xz'는 밑면)."""
        x, y, z = at; bm = bmesh.new()
        def put(a, b, t):
            return V(x + a, y + b, z + t) if plane == 'xy' else V(x + a, y + t, z + b) if plane == 'xz' else V(x + t, y + b, z + a)
        lo, hi = (0, depth) if plane == 'xz' else (-depth / 2, depth / 2)
        low = [bm.verts.new(put(a, b, lo)) for a, b in points]; high = [bm.verts.new(put(a, b, hi)) for a, b in points]
        bm.faces.new(low); bm.faces.new(high)
        for i in range(len(points)):
            j = (i + 1) % len(points); bm.faces.new([low[i], low[j], high[j], high[i]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > 0.6], offset=bevel, segments=1, affect='EDGES')
        return self._add(bm, dict(color=color, **look))

    def tube(self, points, r, color, sides=8, closed=False, **look):
        """점을 잇는 관. 손잡이, 전선, 난간에 쓴다."""
        pts = [V(*p) for p in points]; bm = bmesh.new(); rings = []; n = len(pts); up = Vector((0, 0, 1))
        for i, p in enumerate(pts):
            a = pts[(i - 1) % n] if closed or i else p; b = pts[(i + 1) % n] if closed or i < n - 1 else p
            t = (b - a).normalized(); s = t.cross(up)
            if s.length < 0.1: s = t.cross(Vector((1, 0, 0)))
            s.normalize(); u = s.cross(t).normalized()
            rings.append([bm.verts.new(p + (s * math.cos(k) + u * math.sin(k)) * r) for k in np.linspace(0, 2 * math.pi, sides, endpoint=False)])
        for i in range(n if closed else n - 1):
            a, b = rings[i], rings[(i + 1) % n]
            for k in range(sides): bm.faces.new([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]])
        if not closed: bm.faces.new(rings[0]); bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return self._add(bm, dict(color=color, **look), angle=60)

    def cushion(self, at, size, color, puff=0.35, turn=0.0, **look):
        """폭신한 쿠션, 이불, 방석. size = (x, y, z)"""
        x, y, z = at; w, h, d = size
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
        for v in bm.verts:
            a, b, c = v.co * 2
            edge = max(abs(a), abs(b)); lift = 1 - puff * edge ** 4
            round_ = 1 - 0.06 * (a * a * b * b)
            v.co = Vector((a * w / 2 * round_, b * d / 2 * round_, c * h / 2 * lift))
        bm.transform(Matrix.Translation(V(x, y + h / 2, z)) @ Matrix.Rotation(turn, 4, 'Z'))
        return self._add(bm, dict(color=color, **{'rough': 0.95, 'layer': 'fabric', **look}), angle=80)

    # ---- 방의 껍데기. 안쪽 면만 있어서 카메라가 벽에 붙어도 안이 보인다 ----
    def _face(self, corners, inward, color, look, holes=(), size=None):
        """corners[0]에서 u(가로), v(위) 방향으로 펼친 벽면을 구멍을 남기고 만든다."""
        origin, u, v = corners; U, W = size; bm = bmesh.new()
        us = sorted({0, U, *[a for h in holes for a in (h[0], h[0] + h[1])]}); vs = sorted({0, W, *[a for h in holes for a in (h[2], h[2] + h[3])]})
        for i in range(len(us) - 1):
            for j in range(len(vs) - 1):
                cu, cv = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
                if any(h[0] < cu < h[0] + h[1] and h[2] < cv < h[2] + h[3] for h in holes): continue
                q = [bm.verts.new(origin + u * a + v * b) for a, b in ((us[i], vs[j]), (us[i + 1], vs[j]), (us[i + 1], vs[j + 1]), (us[i], vs[j + 1]))]
                bm.faces.new(q)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        for f in bm.faces:
            f.normal_update()
            if f.normal.dot(inward) < 0: f.normal_flip()
        return self._add(bm, dict(color=color, **look), angle=20)

    def floor(self, x0, x1, z0, z1, color, layer='wood', y=0.0, rough=0.55, **look):
        return self._face((V(x0, y, z0), Vector((1, 0, 0)), Vector((0, -1, 0))), Vector((0, 0, 1)), color, dict(layer=layer, rough=rough, **look), size=(x1 - x0, z1 - z0))

    def ceiling(self, x0, x1, z0, z1, y, color, layer='plaster', rough=0.9, **look):
        return self._face((V(x0, y, z0), Vector((1, 0, 0)), Vector((0, -1, 0))), Vector((0, 0, -1)), color, dict(layer=layer, rough=rough, **look), size=(x1 - x0, z1 - z0))

    def wall(self, x0, z0, x1, z1, h, color, holes=(), layer='plaster', rough=0.9, y=0.0, thick=0.22, reveal=None, **look):
        """(x0, z0)에서 (x1, z1)까지의 벽. 시작점에서 끝점을 볼 때 오른쪽이 방 안쪽이다.
        holes = [(시작점에서의 거리, 너비, 바닥에서의 높이, 높이), ...]은 창이나 문의 구멍이고, 두께만큼의 옆면이 생긴다."""
        a = V(x0, y, z0); u = (V(x1, y, z1) - a); length = u.length; u.normalize(); v = Vector((0, 0, 1)); inward = u.cross(v)
        self._face((a, u, v), inward, color, dict(layer=layer, rough=rough, **look), holes, (length, h))
        for s, w, b, t in holes:
            c = [a + u * s + v * b, a + u * (s + w) + v * b, a + u * (s + w) + v * (b + t), a + u * s + v * (b + t)]
            middle = sum(c, Vector()) / 4
            for i in range(4):
                p, q = c[i], c[(i + 1) % 4]
                if b < 0.01 and i == 0: continue
                bm = bmesh.new(); f = bm.faces.new([bm.verts.new(k) for k in (p, q, q - inward * thick, p - inward * thick)]); f.normal_update()
                if f.normal.dot(middle - (p + q) / 2) < 0: f.normal_flip()
                self._add(bm, dict(color=reveal or color, layer=layer, rough=rough))

    def window(self, x0, z0, x1, z1, hole, color='#8a6a4c', bars=(2, 2), r=0.035, inset=0.1, y=0.0, **look):
        """wall과 같은 선과 구멍을 주면 창틀과 창살을 끼운다. bars = (가로 칸, 세로 칸)"""
        s, w, b, t = hole; a = V(x0, y, z0); u = (V(x1, y, z1) - a).normalized(); v = Vector((0, 0, 1)); inward = u.cross(v)
        turn = math.atan2(u.y, u.x); look = {'layer': 'wood', 'rough': 0.6, **look}
        def bar(p, q, k):
            m = (p + q) / 2 - inward * inset; d = q - p; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
            flat = abs(d.z) < 0.01
            bm.transform(Matrix.Translation(m) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Diagonal((d.length if flat else k * 2, k * 2, k * 2 if flat else d.length, 1)))
            self._add(bm, dict(color=color, **look))
        P = lambda i, j: a + u * (s + w * i) + v * (b + t * j)
        for i in range(bars[0] + 1): bar(P(i / bars[0], 0), P(i / bars[0], 1), r * (1.5 if i in (0, bars[0]) else 1))
        for j in range(bars[1] + 1): bar(P(0, j / bars[1]), P(1, j / bars[1]), r * (1.5 if j in (0, bars[1]) else 1))

    # ---- 가져오기 ----
    def built(self, path, looks, at=(0, 0, 0), turn=0.0, scale=1.0, tris=None):
        """3D Builds의 --built JSON을 놓는다. looks = {부품 이름 앞부분: dict(color=, rough=, metal=, glow=, layer=)}, '*'는 나머지"""
        for name, o in pk.load_built(path).items():
            look = next((v for k, v in looks.items() if k != '*' and name.startswith(k)), looks.get('*'))
            if look is None: bpy.data.objects.remove(o); continue
            if tris and name in tris: pk.reduce(o, tris[name])
            o.data.transform(Matrix.Translation(V(*at)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(scale, 4))
            self._look(o, **{'color': o['hex'], **look})
            (self.static if self.now is None else self.parts[self.now]['objects']).append(o)

    # ---- 빛 ----
    def lamp(self, at, color, watts, size=0.12):
        """전구. 6평 방이면 하나에 40~80이 알맞다."""
        data = bpy.data.lights.new('lamp', 'POINT'); data.energy = watts; data.color = tuple(pk.srgb(color)); data.shadow_soft_size = size
        o = bpy.data.objects.new('lamp', data); o.location = V(*at); bpy.context.collection.objects.link(o); self.lights.append(o)

    def panel(self, at, size, color, watts, aim=(0, -1, 0)):
        """넓은 등이나 화면. aim 방향으로 비춘다."""
        data = bpy.data.lights.new('panel', 'AREA'); data.shape = 'RECTANGLE'; data.size, data.size_y = size; data.energy = watts; data.color = tuple(pk.srgb(color))
        o = bpy.data.objects.new('panel', data); o.location = V(*at); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = V(*aim).to_track_quat('-Z', 'Y'); bpy.context.collection.objects.link(o); self.lights.append(o)

    def spot(self, at, aim, color, watts, angle=50):
        data = bpy.data.lights.new('spot', 'SPOT'); data.energy = watts; data.color = tuple(pk.srgb(color)); data.spot_size = math.radians(angle); data.spot_blend = 0.6
        o = bpy.data.objects.new('spot', data); o.location = V(*at); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (V(*aim) - V(*at)).to_track_quat('-Z', 'Y'); bpy.context.collection.objects.link(o); self.lights.append(o)

    # ---- 굽기와 저장 ----
    def _tessellate(self, o):
        bm = bmesh.new(); bm.from_mesh(o.data)
        for _ in range(9):
            long = [e for e in bm.edges if e.calc_length() > self.tess]
            if not long: break
            bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.to_mesh(o.data); bm.free()

    def _material(self):
        m = bpy.data.materials.new('room'); m.use_nodes = True; nodes = m.node_tree.nodes; nodes.clear()
        out = nodes.new('ShaderNodeOutputMaterial'); diffuse = nodes.new('ShaderNodeBsdfDiffuse'); rgb = nodes.new('ShaderNodeAttribute'); rgb.attribute_name = 'rgb'
        m.node_tree.links.new(rgb.outputs['Color'], diffuse.inputs['Color']); m.node_tree.links.new(diffuse.outputs['BSDF'], out.inputs['Surface'])
        return m

    def _bake(self, o, name, kind, **options):
        me = o.data; layer = me.color_attributes.new(name, 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = layer
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type=kind, target='VERTEX_COLORS', **options)

    def save(self, file, extra=()):
        scene = bpy.context.scene; room = pk.join(self.static, self.name)
        self._tessellate(room); material = self._material(); room.data.materials.clear(); room.data.materials.append(material)
        nodes = []; moving = []
        for name, part in self.parts.items():
            o = pk.join(part['objects'], name); o.data.materials.clear(); o.data.materials.append(material); moving.append(o)
            nodes.append(dict(name=name, object=o, at=part['pivot']))
        for o in moving: o.hide_render = True
        scene.cycles.samples = self.samples; scene.cycles.max_bounces = 5; scene.cycles.diffuse_bounces = 4; scene.cycles.sample_clamp_indirect = 4
        world = scene.world; world.use_nodes = True; back = world.node_tree.nodes.get('Background') or world.node_tree.nodes.new('ShaderNodeBackground')
        if not world.node_tree.nodes.get('World Output'): world.node_tree.links.new(back.outputs[0], world.node_tree.nodes.new('ShaderNodeOutputWorld').inputs[0])
        back.inputs[0].default_value = (1, 1, 1, 1); back.inputs[1].default_value = 0
        self._bake(room, 'lamp', 'DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'})
        for lamp in self.lights: lamp.hide_render = True
        back.inputs[1].default_value = 1
        self._bake(room, 'sky', 'DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'})
        for o in moving: o.hide_render = False
        pk.bake_ao([room], 0.5, 48, hide=moving)
        if moving: pk.bake_ao(moving, 0.5, 32)
        path = f'/tmp/{file}.glb'
        pk.write_glb(path, [dict(name=self.name, object=room), *nodes, *extra])
        subprocess.run(['node', os.path.join(ROOT, 'scripts/optimize-model.mjs'), path, file], check=True)
