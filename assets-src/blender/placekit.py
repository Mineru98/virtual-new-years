"""나라 모델이 함께 쓰는 변환 도구. villagekit 위에 자주 쓰는 겉모습과 한 번에 내보내는 함수를 얹었다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import villagekit
from villagekit import *

noback = lambda c, n: n.y > 0.5
nobottom = lambda c, n: n.z < -0.9
front = lambda c, n: n.y > -0.5
topside = lambda c, n: n.z < -0.5
buried = lambda c, n: n.z < -0.9 and c.z < 0.02
def drops(*fs): return lambda c, n: any(f(c, n) for f in fs)

def stone(hex_, **k): return Look(hex_, k.pop('rough', 0.78), layer=k.pop('layer', 'concrete'), **k)
def plaster(hex_, **k): return Look(hex_, k.pop('rough', 0.86), layer=k.pop('layer', 'plaster'), **k)
def rock(hex_, **k): return Look(hex_, k.pop('rough', 0.88), layer='stone', **k)
def tile(hex_, **k): return Look(hex_, k.pop('rough', 0.75), layer='shingle', **k)
def wood(hex_, **k): return Look(hex_, k.pop('rough', 0.6), layer=k.pop('layer', 'plaster'), **k)
def iron(hex_='#33383b', **k): return Look(hex_, k.pop('rough', 0.48), k.pop('metal', 0.6), layer='metal', **k)
def gold(hex_='#d3a648', **k): return Look(hex_, k.pop('rough', 0.32), 0.95, **k)
def cloth(hex_, **k): return Look(hex_, k.pop('rough', 0.92), layer='fabric', **k)
def snow(hex_='#f2f6fb', **k): return Look(hex_, 0.88, layer='snow', **k)
def lamp(hex_='#ffd890', glow=1.0, **k): return Look(hex_, 0.3, 0, glow, **k)
def lit(glow=0.5, hex_='#ffcf8a'): return Look(hex_, 0.25, 0, glow, drop=front)
def dim(hex_='#46586a', glow=0.04): return Look(hex_, 0.12, 0, glow, drop=front)

_dress = villagekit.dress_part
def dress(o, look, rng):
    """look.shape가 있으면 색을 입히기 전에 모양을 바꾼다(구부리기 등)."""
    f = getattr(look, 'shape', None)
    if f: f(o)
    return _dress(o, look, rng)
villagekit.dress_part = dress

def windows(L, names, frame, glow=0.5, hex_='#ffcf8a', dark='#46586a'):
    for k in names: L[k] = frame; L[k + '_g'] = lit(glow, hex_); L[k + '_d'] = dim(dark)

def plains(L, names, hex_, glow=0.45, lamp_='#ffcf8a', dark='#46586a'):
    """plain()으로 만든 창: 앞면만 남긴다."""
    for k in names: L[k] = stone(hex_, drop=front); L[k + '_g'] = lit(glow, lamp_); L[k + '_d'] = dim(dark)

def slices(o, axis, places):
    """구부리거나 비틀기 전에 면을 여러 자리에서 자른다."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.02, verts=bm.verts, edges=bm.edges)
    for p in places:
        co = [0, 0, 0]; co[axis] = p; no = [0, 0, 0]; no[axis] = 1
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()

def doubled(o, gap=0.012):
    """얇은 천의 안쪽 면도 만든다(뒷면은 게임에서 그려지지 않는다). 겹쳐서 어른거리지 않게 gap만큼 안으로 들인다."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts, edges=bm.edges)
    d = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:]); bmesh.ops.reverse_faces(bm, faces=[g for g in d['geom'] if isinstance(g, bmesh.types.BMFace)])
    bm.normal_update()
    for v in [g for g in d['geom'] if isinstance(g, bmesh.types.BMVert)]: v.co += v.normal * gap
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()

def ship(L, ao=None, extra=None, children=None):
    """built.json을 읽어 합치고 가려짐을 굽고 GLB로 쓴다. ao는 노드별 가려짐 거리, extra(G)는 Blender에서 더할 일, children은 {노드: (부모, 위치)}."""
    built, out = sys.argv[1], sys.argv[2]; ao = ao or {}
    plan = json.load(open(os.path.join(os.path.dirname(os.path.abspath(built)), 'layout.json')))
    G = assemble(built, L, {k: v['offset'] for k, v in plan.items()})
    if extra: extra(G, L)
    for o in G.values(): o.hide_render = True
    for k, o in G.items(): o.hide_render = False; bake([o], ao.get(plan[k]['name'] if k in plan else k, ao.get('*', 0.8)), 48); o.hide_render = True
    nodes = []
    for k, o in G.items():
        name = plan[k]['name'] if k in plan else k.replace('_', '-'); o.hide_render = False; o.name = name; item = dict(name=name, object=o)
        if children and name in children: item['parent'], item['at'] = children[name]; item['world'] = False
        nodes.append(item)
    export(out, nodes)
