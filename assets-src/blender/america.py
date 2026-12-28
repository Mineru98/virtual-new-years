"""미국. 사용법: python3 america.py <built.json> <출력.glb>"""
from placekit import *
reset(); L = {}
red = '#b4432d'
paint_ = lambda h, **k: Look(h, k.pop('rough', 0.5), k.pop('metal', 0.1), layer='none', **k)
for k in ('rb_tower', 'rb_girder', 'rb_truss', 'rb_lamp_p'): L[k] = paint_(red, glow=0.02, drop=buried if k != 'rb_truss' else lambda c, n: n.z < -0.9 or n.z > 0.9)
L['rb_cable'] = paint_('#a63d2a', angle=70, glow=0.02); L['rb_hang'] = paint_('#a63d2a', drop=lambda c, n: abs(n.z) > 0.9)
L['rb_pier'] = L['rb_end'] = stone('#a8a59c', drop=nobottom); L['rb_deck'] = Look('#5a5a5c', 0.9, layer='asphalt'); L['rb_lamp'] = lamp('#ffe2ac', drop=nobottom); L['rb_top'] = lamp('#ff9a5c', 0.9, angle=60, drop=nobottom)
gold_ = lambda **k: gold('#dcae4c', **k)
lac = lambda h, t, **k: Look(h, k.pop('rough', 0.32), 0, k.pop('glow', 0.03), tris=t, angle=k.pop('angle', 60), **k)
def facepaint(c, n):
    """콧등과 입술에는 금빛, 볼에는 초록 무늬."""
    if c.y < -0.70 and c.z > 0.16: return dict(hex_='#e8b23a', metal=0.5)
    if abs(c.x) > 0.17 and c.y > -0.75 and -0.24 < c.z < -0.045 and c.y < -0.05: return dict(hex_='#e8b23a', metal=0.5)
    if c.z > 0.40 and abs(c.x) > 0.06 and c.y < 0.02: return dict(hex_='#e8b23a', metal=0.5)
    if c.y > 0.36: return '#f0e2c8'
    if abs(c.x) > 0.30 and -0.05 < c.z < 0.16 and c.y < 0.10: return '#2f7f6b'
L['dh_face'] = lac('#c92b23', 820, paint=facepaint); L['dh_jaw'] = lac('#c92b23', 230, paint=lambda c, n: dict(hex_='#e8b23a', metal=0.5) if c.z > -0.30 and c.y < -0.3 else None)
L['dh_mouth'] = lac('#5e0f1b', 120, rough=0.6); L['dh_tongue'] = lac('#ef7a86', 90, rough=0.4); L['dh_tooth'] = Look('#fff8e8', 0.3, angle=70, drop=nobottom)
L['dh_eye'] = Look('#fffdf4', 0.12, 0, 0.25, angle=70, drop=nobottom); L['dh_pupil'] = Look('#17110f', 0.1, drop=nobottom); L['dh_lid'] = gold_(angle=40)
for k, t in (('dh_horn', 190), ('dh_whisk', 80)): L[k] = Look('#e2ab3a', 0.35, 0.6, tris=t, angle=70)
L['dh_ear'] = Look('#e8b23a', 0.6, 0.2, layer='fabric'); L['dh_ear_in'] = cloth('#2f7f6b', drop=noback); L['dh_tuft'] = cloth('#fbeed8', angle=80, planar=0, each=0.05, warm=0.04, drop=nobottom, paint=lambda c, n: '#e58a3c' if c.z > 0.17 else '#f3c07c' if c.z > 0.06 else None)
def droop(o):
    """털 뭉치 끝을 한쪽으로 말아 부드럽게 보이게 한다."""
    tidy(o, 1.0)
    for v in o.data.vertices: v.co.y += -1.1 * v.co.z ** 2; v.co.x *= 1.25
L['dh_tuft'].shape = droop; L['dh_gem'] = lamp('#ffb24a', 0.9, angle=60, drop=nobottom); L['dh_flame'] = gold_(); L['dh_pom'] = cloth('#e23b34', angle=80); L['dh_wire'] = gold_(); L['dh_pole'] = wood('#c8913f', angle=60, drop=None); L['dh_grip'] = cloth('#b3282c', angle=60, drop=lambda c, n: abs(n.z) > 0.9)
def hollow(o):
    """양 끝과 아래를 트고 안쪽 면을 더한다."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9 or abs(f.normal.y) > 0.9], context='FACES'); bm.to_mesh(o.data); bm.free(); doubled(o)
def silk(c, n):
    if c.z < 1.78: return '#e8b23a'
    if c.z > 2.28: return '#e8b23a'
    if int((c.y + 0.7) / 0.35) % 2: return '#b3231d'
L['db_cloth'] = Look('#cc2d25', 0.45, 0, 0.03, 'fabric', planar=0, angle=60, paint=silk, drop=lambda c, n: n.z < -0.9 or abs(n.y) > 0.9); L['db_cloth'].shape = hollow; L['db_fin'] = Look('#e8b23a', 0.5, 0.3); L['db_scale'] = Look('#ecb945', 0.35, 0.6, drop=lambda c, n: n.y > -0.5); L['db_fringe'] = cloth('#f6e8d2'); L['db_hoop'] = gold_()
# 언덕 전차
L['ht_base'] = iron('#2a2c2f'); L['ht_wheel'] = iron('#4a4c50'); L['ht_wood'] = wood('#a97b4c', layer='wood'); L['ht_red'] = Look('#80202b', 0.35, layer='none', drop=nobottom); L['ht_cream'] = Look('#f0e4c8', 0.45); L['ht_glass'] = Look('#f4c684', 0.2, 0, 0.42, drop=lambda c, n: abs(n.z) > 0.9); L['ht_bench'] = wood('#b07f52', vary=0.08, drop=nobottom); L['ht_bench_leg'] = Look('#80202b', 0.4, drop=nobottom)
for k in ('ht_pole', 'ht_lamp_r', 'ht_bell'): L[k] = gold_(angle=50)
L['ht_roof'] = Look('#66736a', 0.6, 0.1, layer='metal'); L['ht_cler'] = Look('#80202b', 0.4, drop=lambda c, n: abs(n.z) > 0.9); L['ht_cler_g'] = Look('#f4c684', 0.2, 0, 0.45, drop=lambda c, n: abs(n.x) < 0.5); L['ht_lamp'] = lamp('#fff0cc', drop=noback); L['ht_lever'] = iron('#3a3c40'); L['bulb_s'] = lamp(angle=80, drop=None); L['ht_fir'] = Look('#42704a', 0.95, layer='grass', angle=60)
# 목조 집
L['vc_body'] = wood('#6f9fae', rough=0.7, layer='wood', drop=nobottom); L['vc_base'] = rock('#a59c8e', drop=nobottom); L['vc_trim'] = wood('#f4ead4'); L['vc_roof'] = tile('#5d626a'); L['vc_scale'] = tile('#c9877a', drop=noback); L['vc_sun'] = gold_(drop=noback); L['vc_round'] = wood('#f4ead4', drop=noback); L['vc_round_g'] = lit(0.42); L['vc_brk'] = wood('#f4ead4', drop=noback)
windows(L, ('vc_win', 'vc_nar', 'vc_door'), wood('#f4ead4', drop=noback), 0.42); L['vc_door_g'] = Look('#8a3b34', 0.4, 0, 0.05, drop=front); plains(L, ('vc_side',), '#f4ead4', 0.42)
L['vc_porch'] = wood('#f4ead4', drop=None); L['vc_step'] = stone('#bcb09e', drop=nobottom); L['vc_rail'] = wood('#f4ead4'); L['vc_lamp_g'] = lamp(); L['vc_wreath'] = Look('#42744b', 0.9, layer='grass', drop=noback)
L['uk_side'] = wood('#7d4628', rough=0.3, layer='none', angle=50); L['uk_top'] = Look('#cd8f52', 0.3, drop=front); L['uk_dark'] = Look('#33201a', 0.4, drop=noback); L['uk_neck'] = wood('#7d4628', rough=0.3, layer='none', angle=40); L['uk_fret'] = Look('#e6dcc4', 0.4, 0.3, drop=noback)
L['lei_a'] = Look('#e2578d', 0.7, each=0.12, warm=0.04, drop=lambda c, n: abs(n.z) < 0.5); L['lei_b'] = Look('#fff3e4', 0.7, each=0.04, drop=lambda c, n: abs(n.z) < 0.5); L['lei_c'] = Look('#f2b63c', 0.6, drop=nobottom); L['lei_leaf'] = Look('#4f8a4a', 0.8, drop=lambda c, n: abs(n.z) < 0.5)

def recolor(o, name, pairs):
    """같은 집을 다른 색으로 하나 더 만든다. 원래 색과 비슷한 면만 바꾼다."""
    c = o.copy(); c.data = o.data.copy(); c.name = name; bpy.context.collection.objects.link(c)
    for d in c.data.attributes['rgb'].data:
        for a, b in pairs:
            A, B = srgb(a), srgb(b)
            if max(abs(x - y) for x, y in zip(d.vector, A)) < 0.004: d.vector = B; break
    return c
def more(G, L): G['victorian_b'] = recolor(G['victorian'], 'victorian_b', (('#6f9fae', '#e0b264'), ('#c9877a', '#6f8f72'), ('#8a3b34', '#3f6b6b'), ('#5d626a', '#6b5a54')))
import placekit
ship(L, {'red-bridge': 1.5, 'dragon-head': 0.25, 'dragon-body': 0.25, 'hill-tram': 0.4, 'victorian': 0.6, 'victorian_b': 0.6, 'ukulele': 0.05, 'lei': 0.03, '*': 0.6}, extra=more)
