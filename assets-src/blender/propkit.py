"""3D Builds에서 내보낸 모델과 Blender에서 만든 모델을 웹용 GLB로 바꾸는 도구.

정점마다 색(COLOR_0의 RGB), 가려짐(COLOR_0의 A), 표면(_SURF: 거칠기, 금속성, 발광, 질감 번호)을 넣는다.
그래서 텍스처와 재질을 나누지 않고 모델 하나를 한 번에 그릴 수 있다.
"""
import base64, json, struct
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

LAYER = dict(none=255, sand=0, grass=1, rock=2, snow=3, asphalt=4, wood=5, stone=6, plaster=7, shingle=8, fabric=9, metal=10, concrete=11, bark=12)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 48
    scene.world = bpy.data.worlds.new('world')

def srgb(hex_):
    c = np.array([int(hex_[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def load_built(path, scale=0.001):
    """3D Builds 명령의 --built JSON을 읽는다. 이름별 오브젝트를 돌려준다."""
    data = json.load(open(path)); cache = {}; out = {}
    arr = lambda s, t: np.frombuffer(base64.b64decode(s), dtype=t)
    for body in data['bodies']:
        key = body['shape']
        if key not in cache:
            shape = data['shapes'][key]
            cache[key] = (arr(shape['positions'], '<f4').reshape(-1, 3), arr(shape['indices'], '<u4').reshape(-1, 3))
        p, i = cache[key]
        m = np.array(body['matrix'], float).reshape(4, 4)
        if abs(m[3, :3]).max() > 1e-6: m = m.T
        me = bpy.data.meshes.new(body['id'])
        me.from_pydata((p * scale).tolist(), [], i.tolist()); me.update()
        name = body['id'].split('#')[-1]
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
        mat = Matrix(m.tolist()); mat.translation = mat.translation * scale
        me.transform(mat)
        weld(o)
        o['hex'] = body['color']; out[name] = o
    return out

def weld(o, distance=0.0002):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=distance)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); o.data.update()

def reduce(o, tris, planar=None):
    if planar:
        mod = o.modifiers.new('p', 'DECIMATE'); mod.decimate_type = 'DISSOLVE'; mod.angle_limit = np.radians(planar)
        tri = o.modifiers.new('t', 'TRIANGULATE')
    have = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if have > tris:
        mod = o.modifiers.new('d', 'DECIMATE'); mod.ratio = tris / have
    apply(o)

def apply(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); o.data = me

def finish(o, hex_, rough=0.6, metal=0.0, glow=0.0, layer='none', angle=38):
    """면마다 색과 표면을 정한다. 이미 정한 면은 바꾸지 않는다."""
    me = o.data
    me.shade_smooth(); me.set_sharp_from_angle(angle=np.radians(angle))
    n = len(me.polygons)
    if 'rgb' not in me.attributes:
        me.attributes.new('rgb', 'FLOAT_VECTOR', 'FACE'); me.attributes.new('surf', 'FLOAT_COLOR', 'FACE')
    me.attributes['rgb'].data.foreach_set('vector', np.tile(srgb(hex_), n))
    me.attributes['surf'].data.foreach_set('color', np.tile([rough, metal, glow, LAYER[layer] / 255], n))
    return o

def join(objects, name):
    objects = [o for o in objects if o]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    if len(objects) > 1: bpy.ops.object.join()
    objects[0].name = name
    return objects[0]

def move(o, x=0, y=0, z=0):
    o.data.transform(Matrix.Translation((x, y, z))); return o

def bake_ao(objects, distance=0.6, samples=48, hide=()):
    """둘레에 가려진 정도를 정점에 굽는다."""
    scene = bpy.context.scene
    scene.cycles.samples = samples
    scene.world.light_settings.distance = distance
    for h in hide: h.hide_render = True
    for o in objects:
        me = o.data
        if 'ao' in me.color_attributes: me.color_attributes.remove(me.color_attributes['ao'])
        layer = me.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER')
        me.color_attributes.active_color = layer
        if not me.materials:
            m = bpy.data.materials.new('bake'); m.use_nodes = True; me.materials.append(m)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    for h in hide: h.hide_render = False

def arrays(o):
    """겹치지 않는 정점 목록으로 푼다. 좌표는 glTF 기준(x, z, -y)이다."""
    me = o.data; me.calc_loop_triangles()
    L = len(me.loops)
    vi = np.empty(L, np.int32); me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    nr = np.empty(L * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)
    F = len(me.polygons)
    rgb = np.empty(F * 3, np.float32); me.attributes['rgb'].data.foreach_get('vector', rgb); rgb = rgb.reshape(-1, 3)
    surf = np.empty(F * 4, np.float32); me.attributes['surf'].data.foreach_get('color', surf); surf = surf.reshape(-1, 4)
    face = np.empty(L, np.int32)
    for k in ('loop_total',): total = np.empty(F, np.int32); me.polygons.foreach_get(k, total)
    face = np.repeat(np.arange(F), total)
    ao = np.ones(L, np.float32)
    if 'ao' in me.attributes:
        raw = np.empty(L * 4, np.float32); me.attributes['ao'].data.foreach_get('color', raw); ao = raw.reshape(-1, 4)[:, 0]
    # 같은 정점에서 갈라진 AO는 평균을 써서 얼룩을 줄인다.
    m = np.array(o.matrix_world); co = co @ m[:3, :3].T + m[:3, 3]; nr = nr @ np.linalg.inv(m[:3, :3])
    nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)
    key = np.concatenate([vi[:, None], np.round(nr * 60).astype(np.int32), np.round(rgb[face] * 255).astype(np.int32), np.round(surf[face] * 255).astype(np.int32)], 1)
    _, first, inverse = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inverse = inverse.reshape(-1)
    s = np.bincount(inverse, ao); c = np.bincount(inverse); aom = s / c
    light = None
    if 'lamp' in me.attributes:
        # 방에 구워 둔 전등 빛(RGB)과 창빛(A). 어두운 곳의 단계가 끊기지 않도록 제곱근으로 담는다.
        raw = np.empty(L * 4, np.float32); me.attributes['lamp'].data.foreach_get('color', raw); lamp = raw.reshape(-1, 4)[:, :3]
        raw = np.empty(L * 4, np.float32); me.attributes['sky'].data.foreach_get('color', raw); sky = raw.reshape(-1, 4)[:, :3].mean(1)
        light = np.stack([np.sqrt(np.clip(np.bincount(inverse, lamp[:, k]) / c / 4, 0, 1)) for k in range(3)] + [np.sqrt(np.clip(np.bincount(inverse, sky) / c, 0, 1))], 1)
    tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tri)
    p = co[vi[first]][:, [0, 2, 1]] * [1, 1, -1]; n = nr[first][:, [0, 2, 1]] * [1, 1, -1]
    color = np.concatenate([rgb[face][first], aom[:, None]], 1)
    return p.astype(np.float32), n.astype(np.float32), color, surf[face][first], inverse[tri].astype(np.uint32), light

def write_glb(path, nodes, extras=None):
    """nodes: [{name, object 또는 없음, at(glTF 좌표), parent}]"""
    blob = bytearray(); views = []; accessors = []; meshes = []; out = []
    def push(a, target):
        while len(blob) % 4: blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target)); blob.extend(a.tobytes()); return len(views) - 1
    def accessor(a, component, kind, target, normalized=False, bounds=False):
        item = dict(bufferView=push(a, target), componentType=component, count=len(a) if kind != 'SCALAR' else a.size, type=kind)
        if normalized: item['normalized'] = True
        if bounds: item['min'] = a.min(0).tolist(); item['max'] = a.max(0).tolist()
        accessors.append(item); return len(accessors) - 1
    done = {}
    for node in nodes:
        item = dict(name=node['name'])
        if 'at' in node: item['translation'] = [float(v) for v in node['at']]
        o = node.get('object')
        if o is not None:
            if o.name not in done:
                p, n, c, s, i, light = arrays(o)
                if 'at' in node and node.get('world', True): p = p - np.array(node['at'], np.float32)
                n8 = np.zeros((len(n), 4), np.int8); n8[:, :3] = np.round(n * 127)
                prim = dict(attributes=dict(
                    POSITION=accessor(p, 5126, 'VEC3', 34962, bounds=True),
                    NORMAL=accessor(n, 5126, 'VEC3', 34962),
                    COLOR_0=accessor(np.round(np.clip(c, 0, 1) * 65535).astype(np.uint16), 5123, 'VEC4', 34962, True),
                    _SURF=accessor(np.round(np.clip(s, 0, 1) * 255).astype(np.uint8), 5121, 'VEC4', 34962, True)),
                    indices=accessor(i, 5125, 'SCALAR', 34963), material=0)
                if light is not None: prim['attributes']['_LIGHT'] = accessor(np.round(light * 255).astype(np.uint8), 5121, 'VEC4', 34962, True)
                meshes.append(dict(name=o.name, primitives=[prim])); done[o.name] = len(meshes) - 1
                print(f"  {node['name']}: {len(i) // 3} tris, {len(p)} verts")
            item['mesh'] = done[o.name]
        out.append(item)
    roots = []
    for k, node in enumerate(nodes):
        if node.get('parent'):
            parent = next(x for x in out if x['name'] == node['parent']); parent.setdefault('children', []).append(k)
        else: roots.append(k)
    gltf = dict(asset=dict(version='2.0', generator='propkit'), scene=0, scenes=[dict(nodes=roots)], nodes=out, meshes=meshes, materials=[dict(name='prop')],
                accessors=accessors, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    if extras: gltf['scenes'][0]['extras'] = extras
    j = json.dumps(gltf).encode(); j += b' ' * (-len(j) % 4)
    while len(blob) % 4: blob.append(0)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(blob)))
        f.write(struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob))
