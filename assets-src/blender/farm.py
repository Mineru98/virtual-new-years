"""양 목장: 양(몸, 머리, 다리), 울타리, 건초와 물통, 연, 얼레. 사용법: python3 farm.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from villagekit import *

reset()
wood = lambda hex_, **k: Look(hex_, k.pop('rough', 0.7), layer=k.pop('layer', 'plaster'), **k)
WOOL = '#f3e9d4'
def fleece(c, n):
    """털은 위가 밝고 아래로 갈수록 따뜻하게 그늘진다."""
    t = round(min(1, max(0, (n.z + 0.75) / 1.5)) * 4) / 4
    return '#' + ''.join(f'{round(a + (b - a) * t):02x}' for a, b in ((0xdc, 0xf6), (0xc8, 0xee), (0xa8, 0xdc)))
L = {}
wool = lambda t: Look(WOOL, 0.95, layer='fabric', tris=t, paint=fleece, angle=80)
L['sheep_wool'] = wool(1550); L['sheep_cap'] = wool(330); L['leg_wool'] = wool(150)
L['sheep_collar'] = Look('#c4382f', 0.85, layer='fabric', angle=60); L['sheep_bell'] = Look('#dfb04a', 0.25, 1.0, angle=70)
def face(c, n):
    """귀 안쪽과 주둥이는 조금 더 붉다."""
    if abs(c.x) > 0.105 and n.y < -0.35: return '#eab09a'
    return '#f2cdb0' if c.y < -0.165 else None
L['sheep_face'] = Look('#edc4a2', 0.75, tris=620, paint=face, angle=80)
L['sheep_eye'] = Look('#1a1210', 0.08, angle=80, drop=lambda c, n: n.z < -0.9); L['sheep_glint'] = Look('#ffffff', 0.3, 0, 0.25, drop=lambda c, n: n.z < 0.5)
L['sheep_nose'] = Look('#dc9288', 0.4, tris=44, angle=80); L['sheep_blush'] = Look('#f0ab92', 0.8, drop=lambda c, n: n.z < 0.5)
L['leg_skin'] = Look('#e3b591', 0.75, angle=60, drop=lambda c, n: abs(n.z) > 0.9); L['leg_hoof'] = Look('#5f483b', 0.55, angle=50)
L['fence_post'] = wood('#80604a', angle=55, each=0.08); L['fence_rail'] = wood('#a5815f', vary=0.08, warm=0.03, angle=55); L['fence_snow'] = Look('#f1f5fa', 0.85, layer='snow', angle=70, drop=lambda c, n: n.z < -0.8)
L['hay_bale'] = Look('#d2b167', 0.95, layer='grass', tris=170, angle=60, each=0.08, warm=0.03, drop=lambda c, n: n.z < -0.9); L['hay_rope'] = Look('#8f5d37', 0.9, drop=lambda c, n: n.z < -0.5)
L['hay_straw'] = Look('#dfc47f', 0.85, vary=0.15, angle=20)
L['tub'] = wood('#a37b56', angle=50); L['tub_band'] = Look('#5c6063', 0.45, 0.8, angle=50, drop=lambda c, n: n.z < -0.9); L['tub_water'] = Look('#6f95a6', 0.05, drop=lambda c, n: n.z < 0.5)
paper = lambda hex_: Look(hex_, 0.85, layer='fabric')
front = lambda c, n: n.y > -0.5
for k, h in dict(kite_sky='#34517f', kite_dawn='#e98f85', kite_glow='#f7ca8e', kite_sea='#2f708d', kite_tassel='#df4532').items(): L[k] = paper(h)
L['kite_sun'] = Look('#e2452f', 0.85, layer='fabric', drop=front); L['kite_wave'] = Look('#f5eddb', 0.85, layer='fabric', drop=front); L['kite_spar'] = wood('#d5b47b')
L['reel_wood'] = wood('#9e7049', rough=0.5); L['reel_grip'] = wood('#7a5036', rough=0.4, angle=60); L['reel_thread'] = Look('#f3eee3', 0.8, layer='fabric', angle=60, drop=lambda c, n: abs(n.x) > 0.9)

G = assemble(sys.argv[1], L, dict(sheep=(0, 0, 0), head=(1.2, 0, 0), leg=(1.9, 0, 0), fence=(3.8, 0, 0), hay=(6.4, 0, 0), kite=(8.4, 0, 0), reel=(9.6, 0, 0)))
names = dict(sheep='sheep-body', head='sheep-head', leg='sheep-leg', fence='fence', hay='hay', kite='kite', reel='reel')
for o in G.values(): o.hide_render = True
for k, o in G.items(): o.hide_render = False; bake([o], dict(sheep=0.10, head=0.07, leg=0.08, fence=0.12, hay=0.25, kite=0.02, reel=0.03)[k], 64); o.hide_render = True
for k, o in G.items(): o.hide_render = False; o.name = names[k]
NECK = [0, 0.595, 0.325]; HIPS = [[0.118, 0.332, 0.185], [-0.118, 0.332, 0.185], [0.118, 0.332, -0.215], [-0.118, 0.332, -0.215]]
# 미리 보기에만 쓰는 다 붙인 양. GLB에는 들어가지 않는다.
def copy_to(o, at):
    c = bpy.data.objects.new('t', o.data.copy()); bpy.context.collection.objects.link(c); c.data.transform(Matrix.Translation((at[0], -at[2], at[1]))); return c
join([copy_to(G['sheep'], (0, 0, 0)), copy_to(G['head'], NECK)] + [copy_to(G['leg'], h) for h in HIPS], 'sheep-all')
# 압축할 때 메시 노드의 위치에 양자화 보정이 섞이므로, 도는 부분은 빈 노드(회전축) 아래에 메시를 둔다.
nodes = [dict(name='sheep-body', object=G['sheep']), dict(name='sheep-head', at=NECK), dict(name='sheep-head-mesh', object=G['head'], parent='sheep-head'),
         dict(name='sheep-leg', at=HIPS[0]), dict(name='sheep-leg-mesh', object=G['leg'], parent='sheep-leg')]
nodes += [dict(name=names[k], object=G[k]) for k in ('fence', 'hay', 'kite', 'reel')]
export(sys.argv[2], nodes)
