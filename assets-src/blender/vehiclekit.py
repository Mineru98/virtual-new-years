"""탈것 모델이 함께 쓰는 변환 도구. villagekit에 두 가지를 더한다.

1. 칠이 바뀌는 자리에서는 평면을 합치지 않는다(칠한 줄이 삼각형 모양으로 번지지 않게).
2. side(): 거울에 비친 부품은 x가 뒤집힌 모양으로 들어오므로, 바깥쪽(가운데에서 먼 쪽)을 보는 정도를 돌려준다.
"""
import villagekit
from villagekit import *

_now = {}
_dress = villagekit.dress_part

def _tidy(o, degrees):
    look = _now['look']; me = o.data
    if look.paint:
        marks = {None: 0}
        for p in me.polygons:
            c = look.paint(p.center, p.normal); key = None if not c else c if isinstance(c, str) else tuple(sorted(c.items()))
            p.material_index = marks.setdefault(key, len(marks))
        while len(me.materials) < len(marks): me.materials.append(None)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.dissolve_limit(bm, angle_limit=np.radians(degrees), verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'} if look.paint else set())
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.material_index = 0
    me.materials.clear(); me.update()

def _part(o, look, rng):
    _now['look'] = look; return _dress(o, look, rng)

villagekit.tidy = _tidy
villagekit.dress_part = _part

def side(c, n): return n.x * (1 if c.x >= 0 else -1)

def run(path, out, looks, offsets, names, near, at=None, samples=48, extra=None):
    """조립하고, 가려짐을 굽고, GLB를 쓴다. near는 노드별 가려짐 거리."""
    at = at or {}
    G = assemble(path, looks, offsets)
    if extra: extra(G)
    for o in G.values(): o.hide_render = True
    for k, o in G.items(): o.hide_render = False; bake([o], near[k] if isinstance(near, dict) else near, samples); o.hide_render = True
    for k, o in G.items(): o.hide_render = False; o.name = names.get(k, k)
    export(out, [dict(name=names.get(k, k), object=G[k], **({'at': at[k]} if k in at else {})) for k in offsets])
    return G
