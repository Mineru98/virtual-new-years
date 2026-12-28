"""빈. 사용법: python3 vienna.py <built.json> <출력.glb>. 무도회장은 안쪽 면만 남기므로 밖에서 보면 벽 너머로 안이 보인다."""
from placekit import *
import math
reset(); L = {}
gold_ = lambda **k: gold('#d6aa52', glow=k.pop('glow', 0.06), **k)
warm = 0.045  # 닫힌 방이라 벽과 바닥이 스스로 아주 조금 빛난다
def room(c, n):
    if c.z < 0.31: return dict(hex_='#b98d72', layer='concrete', rough=0.35)
    if 0.92 < c.z < 1.10 or 7.95 < c.z < 8.20: return dict(hex_='#d6aa52', metal=0.9, rough=0.35, layer='none')
    if c.z < 0.95: return dict(hex_='#efe4cf')
    if c.z > 8.2 and abs(n.z) > 0.97: return dict(hex_='#f7efe0')
L['bh_shell'] = Look('#f0dfc4', 0.7, 0, warm, 'plaster', angle=35, paint=room, drop=lambda c, n: abs(c.x) > 12.45 or abs(c.y) > 8.45 or c.z > 9.05 or (c.z < 0.02 and n.z < 0.5) or (n.z > 0.9 and c.z < 0.01))
flat_top = lambda c, n: n.z < 0.5
floor = lambda h: Look(h, 0.22, 0, 0.03, 'wood', drop=flat_top)
L['bh_floor_a'] = floor('#b8804c'); L['bh_floor_b'] = floor('#aa7341'); L['bh_border'] = Look('#5f3722', 0.22, 0, 0.03, 'wood', drop=flat_top); L['bh_inlay'] = Look('#e0b57c', 0.22, 0, 0.03, 'none', drop=flat_top)
L['bh_carpet'] = Look('#8c2230', 0.95, 0, 0.03, 'fabric', drop=topside); L['bh_carpet_edge'] = gold_(drop=topside)
L['bh_gallery'] = Look('#f1e6d3', 0.7, 0, warm, 'plaster', drop=lambda c, n: abs(c.x) > 11.99 or c.y > 7.99 or c.y < -7.99)
def parapet(c, n):
    if c.z < 4.44 or c.z > 5.22: return dict(hex_='#d6aa52', metal=0.9, rough=0.35, layer='none')
L['bh_parapet'] = Look('#f7eedd', 0.55, 0, warm, 'plaster', angle=50, paint=parapet, drop=lambda c, n: c.y < -8.0 or 4.57 > c.z > 4.4 and n.z < -0.5)
L['bh_velvet'] = cloth('#8f2030', glow=0.02, angle=60, drop=nobottom)
for k in ('bh_swag', 'bh_capital', 'bh_pilcap', 'bh_mirror', 'bh_box', 'bh_win', 'bh_doorframe', 'bh_leaf_g', 'bh_clock', 'sofa_g', 'bh_stage_e'): L[k] = gold_(angle=35, drop=noback if k in ('bh_swag', 'bh_pilcap', 'bh_mirror', 'bh_box', 'bh_win', 'bh_doorframe', 'bh_clock') else None)
flat_ = lambda c, n: n.y > -0.5
L['bh_swag'] = gold_(drop=flat_)
def inside(c, n):
    """벽 틀은 앞면과 안쪽 옆면만 남긴다."""
    return n.y > 0.5 or (abs(n.y) < 0.5 and n.x * c.x + n.z * (c.z - 1.4) > 0)
for k in ('bh_mirror', 'bh_box', 'bh_win'): L[k] = gold_(angle=35, drop=inside)
L['bh_ceil'] = gold_(drop=lambda c, n: n.z > -0.5); L['bh_sconce'] = gold_(drop=noback)
L['bh_column'] = Look('#f3ebdf', 0.25, 0, warm, 'concrete', angle=60, drop=lambda c, n: abs(n.z) > 0.9); L['bh_plinth'] = Look('#c79f84', 0.28, 0, 0.03, 'concrete', drop=nobottom)
for k in ('bh_pil', 'bh_pil_up'): L[k] = Look('#fbf4e6', 0.6, 0, warm, 'plaster', drop=lambda c, n: n.y > 0.5 or n.z < -0.9)
L['bh_mirror_g'] = Look('#cfd9de', 0.07, 0.75, 0.10, drop=front); L['bh_box_g'] = Look('#ffcb86', 0.4, 0, 0.42, drop=front); L['bh_win_g'] = Look('#4d6da3', 0.12, 0, 0.16, drop=front)
for k in ('bh_candle', 'ch_candle'): L[k] = Look('#fff3dc', 0.6, 0, 0.25, angle=60, drop=lambda c, n: abs(n.z) > 0.9)
for k in ('bh_flame', 'ch_flame'): L[k] = lamp('#ffd68c', 1.0, angle=80, drop=nobottom)
for k in ('bh_drape_l', 'bh_drape_r'): L[k] = Look('#97232f', 0.9, 0, 0.03, 'fabric', drop=flat_, paint=lambda c, n: '#7d1a26' if c.y > -0.07 else '#a52a37' if c.y < -0.1 else None)
L['bh_pelmet'] = Look('#97232f', 0.9, 0, 0.03, 'fabric', drop=flat_)
L['bh_leaf'] = Look('#f7efe0', 0.45, 0, 0.03, 'plaster', drop=nobottom); L['bh_fresco'] = Look('#a7c0d2', 0.8, 0, 0.08, 'plaster', drop=lambda c, n: n.z > -0.5); L['bh_rose'] = Look('#f5dcb8', 0.7, 0, 0.08, drop=lambda c, n: n.z > 0.5)
def twofold(o):
    """안쪽에서 보이는 뒷면도 만든다. 틈 사이로 건너편 줄이 보인다."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts, edges=bm.edges)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if strand(f.calc_center_median(), f.normal)], context='FACES')
    d = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:]); bmesh.ops.reverse_faces(bm, faces=[g for g in d['geom'] if isinstance(g, bmesh.types.BMFace)])
    bm.normal_update()
    for v in [g for g in d['geom'] if isinstance(g, bmesh.types.BMVert)]: v.co += v.normal * 0.012
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
L['ch_ring'] = gold_(angle=30, drop=lambda c, n: n.z > 0.9); L['ch_gold'] = gold_(angle=55)
def strand(c, n):
    """수정 줄 사이의 틈: 서른두 조각 가운데 한 줄 걸러 지운다."""
    return abs(n.z) > 0.985 or int(math.floor((math.atan2(c.y, c.x) % (2 * math.pi)) / (math.pi / 12))) % 2 == 1
L['ch_crystal'] = Look('#fff0d2', 0.08, 0.0, 0.42, angle=20, planar=0, paint=lambda c, n: dict(hex_='#ffffff', glow=0.62) if int(c.z * 40) % 2 else None)
L['ch_crystal'].shape = twofold
L['ch_drop'] = Look('#fff7e8', 0.06, 0, 0.5, angle=20)
L['bh_clock_g'] = Look('#fff0d2', 0.5, 0, 0.35, drop=front); L['bh_clock_h'] = Look('#2b2422', 0.5, drop=noback)
L['bh_stage'] = Look('#7d2431', 0.95, 0, 0.03, 'fabric', drop=drops(nobottom, noback)); L['piano'] = Look('#151418', 0.12, drop=nobottom, angle=30); L['piano_k'] = Look('#fbf7ee', 0.3, drop=nobottom); L['stand'] = iron('#3a3536'); L['stand_p'] = Look('#fffaf0', 0.9, 0, 0.05)
L['sofa'] = cloth('#96252f', glow=0.02, drop=nobottom)
L['urn'] = stone('#efe7da', angle=50, glow=0.03, drop=nobottom); L['urn_leaf'] = Look('#5f8558', 0.9, layer='grass', angle=50, drop=nobottom); L['rose'] = Look('#fff2ea', 0.8, 0, 0.03, each=0.06, warm=0.06, angle=80, drop=nobottom)
# 오페라 극장
sand = '#e2d1ae'; pale = '#efe4ca'
L['op_body'] = stone(sand, drop=nobottom, paint=lambda c, n: dict(hex_='#d9b98a', glow=0.10) if -6.95 < c.x < 6.95 and c.y < -1.5 and c.z > 0.46 else dict(hex_='#cdbb98', layer='stone') if c.z < 0.72 else None)
L['op_porch'] = stone('#cfc3ab', drop=nobottom)
for k in ('op_arc_low', 'op_arc_up'): L[k] = stone(sand, angle=30, paint=lambda c, n: dict(hex_='#ddc79d') if abs(n.y) < 0.5 else None)
L['op_mid'] = stone(pale, drop=nobottom if False else None); L['op_pier'] = stone(pale, drop=noback); L['op_col'] = stone('#f6ecd6', angle=50, drop=noback); L['op_key'] = stone('#f6ecd6', drop=noback)
L['op_bal'] = stone(pale, angle=60, drop=lambda c, n: abs(n.z) > 0.9); L['op_rail'] = stone(pale); L['op_top_rail'] = stone(pale); L['op_quoin'] = stone(pale, drop=lambda c, n: n.y > 0.5 or n.x * c.x < 0); L['op_base'] = stone(pale, drop=nobottom)
windows(L, ('op_door', 'op_french', 'op_low', 'op_up'), stone(pale, drop=noback), 0.5)
for k in ('op_door', 'op_french'): L[k] = stone(pale, drop=inside); plains(L, ('op_side',), pale, 0.45)
L['op_roof'] = Look('#7fa894', 0.55, 0.25, layer='metal', angle=30, drop=drops(nobottom, lambda c, n: abs(n.x) > 0.95 and abs(c.x) < 7.05)); L['op_rib'] = Look('#6b9582', 0.55, 0.25, layer='metal', drop=nobottom)
L['muse_a'] = Look('#5f8576', 0.5, 0.4, tris=170, layer='metal', angle=80, drop=buried); L['muse_b'] = Look('#5f8576', 0.5, 0.4, tris=170, layer='metal', angle=80, drop=buried)
L['op_banner'] = cloth('#9f2635', drop=noback); L['op_banner_g'] = gold(drop=noback); L['op_lamp'] = iron(); L['op_lamp_g'] = lamp(angle=40)
# 커피 탁자
L['ct_top'] = Look('#efe9e1', 0.16, layer='concrete', angle=40, drop=None); L['ct_leg'] = iron('#2f2c2b', angle=50); L['ct_chair'] = wood('#6e3d23', rough=0.35, angle=60, drop=nobottom); L['ct_cane'] = cloth('#dcc08a', drop=nobottom)
china = lambda **k: Look('#fdf9f1', 0.22, angle=50, drop=nobottom, **k)
L['cup'] = china(); L['plate'] = china(); L['cream'] = Look('#fff3dd', 0.7, angle=80, drop=nobottom, paint=lambda c, n: '#c9925c' if c.z < 0.064 else None); L['tray'] = Look('#d3d7da', 0.2, 1.0, angle=40, drop=nobottom); L['water'] = Look('#cfe4ec', 0.05, 0.1, 0.05, angle=60, drop=nobottom)
L['cake'] = Look('#4c2718', 0.35, drop=nobottom, paint=lambda c, n: '#6b3a22' if abs(n.y) > 0.5 and abs(n.z) < 0.5 else None); L['cake_j'] = Look('#c9602f', 0.3, drop=lambda c, n: abs(n.z) > 0.5); L['dollop'] = Look('#fffaf0', 0.7, angle=80, drop=nobottom); L['fork'] = Look('#dcdfe1', 0.25, 1.0, drop=nobottom)
L['vase'] = Look('#8fb4b8', 0.1, 0.1, angle=60, drop=nobottom); L['sprig'] = Look('#4f7d4a', 0.85, angle=70); L['bloom'] = Look('#c22f3c', 0.75, angle=80)
# 전차
L['tr_body'] = Look('#b2242c', 0.28, 0.1, angle=40, drop=lambda c, n: abs(n.z) > 0.95, paint=lambda c, n: '#f2e8d2' if 1.225 < c.z < 2.63 else None); L['tr_roof'] = Look('#b1b4b0', 0.5, 0.2, layer='metal', angle=40, drop=nobottom); L['tr_skirt'] = iron('#2a2c2f'); L['tr_wheel'] = iron('#45474b', drop=lambda c, n: False)
for k in ('tr_win', 'tr_front', 'tr_corner', 'tr_door'): L[k] = wood('#8c1d24' if k == 'tr_door' else '#7a4a30', rough=0.4, drop=noback); L[k + '_g'] = lit(0.42, '#f4c684')
L['tr_door_p'] = Look('#a8222b', 0.3, drop=noback); L['tr_signbox'] = Look('#8f1c24', 0.35)
L['tr_sign'] = Look('#fff0cf', 0.4, 0, 0.6, drop=noback); L['tr_lamp'] = lamp('#fff0cc', drop=noback); L['tr_lamp_r'] = gold(drop=noback); L['tr_gold'] = gold(); L['tr_pole'] = iron('#3b3e42'); L['tr_wreath'] = Look('#42744b', 0.9, layer='grass'); L['tr_bow'] = cloth('#d23b3f')
ship(L, {'ball-hall': 1.1, 'opera-front': 0.7, 'coffee-table': 0.12, 'tram': 0.4})
