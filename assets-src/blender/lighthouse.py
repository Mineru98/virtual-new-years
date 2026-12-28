"""등대: 3D Builds 모델에 색과 표면을 입힌다. 사용법: python3 lighthouse.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from propkit import *

def pivot(name, o, at, parent):
    """움직이는 부분은 빈 노드(이름, 회전축)와 그 아래 메시로 나눈다. 압축할 때 메시 노드의 위치가 바뀌어도 회전축은 그대로 남는다."""
    move(o, -at[0], at[2], -at[1])
    return [dict(name=name, at=at, parent=parent), dict(name=name + '-mesh', object=o, parent=name)]

reset()
parts = load_built(sys.argv[1])
g = lambda n: parts[n]
def do(name, tris, hex_, rough, metal=0.0, glow=0.0, layer='none', angle=38, planar=1.0):
    o = g(name); reduce(o, tris, planar); return finish(o, hex_, rough, metal, glow, layer, angle)

do('plinth', 200, '#a2988a', 0.9, layer='stone')
do('coping', 200, '#cfc6b6', 0.85, layer='concrete')
do('tower', 800, '#f4f0e7', 0.72, layer='plaster')
do('surround', 260, '#cdc2ae', 0.82, layer='concrete')
do('door', 220, '#9c3427', 0.5)
do('iron', 260, '#33383c', 0.45, 0.7)
do('gallery', 1500, '#eee8dc', 0.75, layer='plaster', angle=32)
do('railing', 2500, '#38434a', 0.42, 0.6, angle=30)
do('lantern_wall', 240, '#f4f0e7', 0.7, layer='plaster', angle=25)
do('lantern_frame', 640, '#8f2d24', 0.4, 0.2, angle=20)
do('roof', 620, '#b5362a', 0.38, 0.25, layer='metal', angle=20)
do('finial', 330, '#7a2a22', 0.35, 0.4)
do('pedestal', 260, '#a98a4e', 0.35, 0.9)
do('lens', 1350, '#ffefc9', 0.1, 0, 1.0, angle=25)
do('lens_cage', 420, '#b8934a', 0.3, 0.9)
do('porch_lamp', 200, '#ffdf9f', 0.3, 0, 0.9)
# 등 갓은 어두운 쇠이다.
me = g('porch_lamp').data
for k, p in enumerate(me.polygons):
    if p.center.z > 3.43: me.attributes['rgb'].data[k].vector = srgb('#33383c'); me.attributes['surf'].data[k].color = (0.45, 0.6, 0, 1)
for i in range(3):
    do(f'windows[{i}]', 190, '#d8cdb9', 0.82, layer='concrete')
    do(f'sashs[{i}]', 80, '#6e4029', 0.6)
    do(f'panes[{i}]', 40, '#ffcf8a', 0.12, 0, 0.55)
# 유리는 바깥 면만 남긴다.
glass = finish(g('lantern_glass'), '#dcecef', 0.04, angle=20)
bm = bmesh.new(); bm.from_mesh(glass.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.z) > 0.5 or f.normal.dot(Vector((f.calc_center_median().x, f.calc_center_median().y, 0))) < 0], context='FACES')
bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts, edges=bm.edges); bm.to_mesh(glass.data); bm.free()
lamp = join([g('lens'), g('lens_cage')], 'lighthouse-lamp')
glass.name = 'lighthouse-glass'
body = join([g(n) for n in 'plinth coping tower surround door iron gallery railing lantern_wall lantern_frame roof finial pedestal porch_lamp'.split()] + [g(f'{k}s[{i}]') for i in range(3) for k in ('window', 'sash', 'pane')], 'lighthouse')
# 창을 뚫은 몸체의 긴 삼각형이 얼룩지지 않게, 둥근 벽의 법선을 축에서 바깥쪽으로 다시 정한다.
me = body.data; wall = srgb('#f4f0e7'); walls = []; normals = [Vector(n.vector) for n in me.corner_normals]
for p in me.polygons:
    r = Vector((p.center.x, p.center.y, 0)); n = p.normal
    if (Vector(me.attributes['rgb'].data[p.index].vector) - Vector(wall)).length > 1e-3 or not 1.31 < p.center.z < 9.6: continue
    if r.length < 1.1 or n.dot(r.normalized()) < 0.93: continue
    walls.append(p.index)
    for k in p.loop_indices:
        v = me.vertices[me.loops[k].vertex_index].co; normals[k] = Vector((v.x, v.y, 0)).normalized() + Vector((0, 0, 0.066)); normals[k].normalize()
me.normals_split_custom_set(normals)
bake_ao([body, lamp], 0.9, 64, hide=[glass])
# 긴 벽면에 창턱 그늘이 줄무늬로 번지지 않게 한다.
ao = body.data.attributes['ao'].data
for i in walls:
    for k in body.data.polygons[i].loop_indices:
        z = body.data.vertices[body.data.loops[k].vertex_index].co.z
        if 1.4 < z < 9.2: ao[k].color = (1, 1, 1, 1)
write_glb(sys.argv[2], [dict(name='lighthouse', object=body), dict(name='lighthouse-glass', object=glass, parent='lighthouse')]
    + pivot('lighthouse-lamp', lamp, [0, 11.96, 0], 'lighthouse'))
