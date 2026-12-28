"""싱가포르와 페낭. 사용법: python3 singapore.py <built.json> <출력.glb>"""
from placekit import *
reset(); L = {}
gold_ = lambda **k: gold('#dcae4c', **k)
def leafy(c, n): return ('#5b7d3f', '#3f6240', '#527a4b', '#6d5a78')[(int(c.z * 1.7) + int(6 * (1 + n.x))) % 4]
L['st_trunk'] = Look('#4a6b47', 0.95, layer='grass', angle=60, paint=leafy, drop=lambda c, n: abs(n.z) > 0.95); L['st_ring'] = Look('#6a4a78', 0.5, 0.3, 0.12, angle=30, drop=nobottom)
L['st_plant'] = Look('#6f9a4f', 0.9, layer='grass', each=0.18, warm=0.06, angle=60, drop=nobottom); L['st_bloom'] = Look('#d65c9a', 0.8, 0, 0.12, each=0.12, angle=60, drop=nobottom)
def glow_up(c, n):
    k = min(1, max(0, (c.z - 9) / 8.4)); a, b = (0x5f, 0x33, 0xe0), (0xff, 0x45, 0x9c); h = '#' + ''.join(f'{round(p + (q - p) * k):02x}' for p, q in zip(a, b)); return dict(hex_=h, glow=0.45 + 0.15 * k)
L['st_branch'] = Look('#b06be0', 0.4, 0.1, 0.7, angle=60, paint=glow_up, drop=lambda c, n: False); L['st_hoop'] = Look('#ff62b0', 0.4, 0.1, 0.5, drop=lambda c, n: n.z > 0.9); L['st_bulb'] = lamp('#ffe6b8', angle=80, drop=nobottom); L['st_disc'] = Look('#ffcf8a', 0.4, 0, 0.6, angle=60, drop=nobottom)
L['hp_tower'] = Look('#cfcac0', 0.55, 0, 0.012, 'concrete', drop=drops(nobottom, lambda c, n: n.z > 0.9)); L['hp_slab'] = Look('#f3efe6', 0.5, 0, 0.02, drop=noback if False else None)
L['hp_glass'] = Look('#ffcf8a', 0.2, 0, 0.42, drop=lambda c, n: abs(n.y) < 0.3 or n.y * c.y < 0, vary=0.16, warm=0.05); L['hp_glass_d'] = Look('#4d6a80', 0.12, 0.1, 0.03, drop=lambda c, n: abs(n.y) < 0.3 or n.y * c.y < 0, vary=0.12)
L['hp_wave'] = Look('#f1ebde', 0.4, 0, 0.02, angle=30); L['hp_lawn'] = Look('#5f8a52', 0.95, layer='grass', angle=40, drop=topside); L['hp_pool'] = Look('#6fc4d8', 0.08, 0, 0.35, drop=topside); L['hp_edge'] = Look('#ffd9a0', 0.4, 0, 0.8, drop=lambda c, n: abs(n.y) < 0.5); L['hp_tree'] = Look('#4f7f4a', 0.95, layer='grass', each=0.18, angle=60, drop=nobottom)
L['hp_lobby'] = stone('#d2cbbd', drop=nobottom); L['hp_lobby_g'] = Look('#ffcf8a', 0.2, 0, 0.45, drop=front)
L['pf_base'] = Look('#b3283f', 0.5, layer='fabric', drop=nobottom); L['pf_wheel'] = Look('#2d2f33', 0.8, drop=lambda c, n: abs(n.x) > 0.9 and n.x * 1 < 0 and False); L['pf_skirt'] = cloth('#f3bccb', drop=front); L['pf_skirt_b'] = Look('#e8b850', 0.45, 0.4, drop=front)
def petals(h, tip):
    def f(c, n):
        r = math.hypot(c.x, c.y); return tip if r > 0.36 else h
    return f
import math
def cup(o):
    """꽃잎 끝이 앞으로 살짝 오므라들게 한다."""
    for v in o.data.vertices: r = math.hypot(v.co.x, v.co.y); v.co.z += 0.55 * r * r
for k, h in (('orchid_p', '#d9569e'), ('orchid_w', '#fdf1f4')): L[k] = Look(h, 0.6, 0, 0.06, 'fabric', angle=50, each=0.05); L[k].shape = cup
L['orchid_c'] = Look('#ffd35a', 0.5, 0, 0.3, angle=60, drop=nobottom); L['pf_leaf'] = Look('#3f8a5a', 0.7, layer='fabric', each=0.1)
def feather(c, n):
    if c.z > 1.75: return '#2f6fb0'
    if c.y < -0.1 and c.z < 1.15: return '#f0a83c'
    if c.z < 0.42: return '#2fae8f'
L['bird_body'] = Look('#1f8a96', 0.4, 0, 0.05, tris=420, angle=70, paint=feather); L['bird_beak'] = gold_(angle=60); L['bird_eye'] = Look('#17110f', 0.1, angle=70, drop=nobottom)
L['plume'] = Look('#2a9384', 0.6, 0, 0.06, 'fabric', paint=lambda c, n: '#2f6fb0' if c.z > 1.45 else None, drop=lambda c, n: abs(n.y) < 0.5); L['plume_eye'] = Look('#ffcf6a', 0.4, 0, 0.8, drop=lambda c, n: abs(n.y) < 0.5); L['plume_pupil'] = Look('#c8385c', 0.4, 0, 0.3, drop=front)
L['wing'] = Look('#f0a83c', 0.6, 0, 0.05, 'fabric', paint=lambda c, n: '#e2603f' if c.x > 0.70 else None); L['pf_bulb'] = lamp(angle=80); L['pf_rail'] = gold_()
L['mw_wall'] = plaster('#e4d2ac', drop=nobottom); L['mw_base'] = rock('#aba08d', drop=nobottom); L['mw_tile'] = tile('#b45a42'); L['mw_brick'] = tile('#a55f48', drop=front); L['bk_tyre'] = Look('#2b2b2d', 0.8); L['bk_spoke'] = Look('#b9b4a8', 0.35, 0.8, drop=lambda c, n: abs(n.y) < 0.5); L['bk_frame'] = Look('#3f7f7a', 0.4, 0.2); L['bk_seat'] = Look('#5a3a28', 0.5); L['bk_basket'] = cloth('#b98a55', angle=50, drop=nobottom); L['bk_flower'] = Look('#e2647f', 0.7, vary=0.15, angle=70, drop=nobottom); L['mw_pot'] = Look('#a8593c', 0.7, angle=40, drop=nobottom); L['mw_plant'] = Look('#4f8a50', 0.9, layer='grass', angle=50, drop=nobottom)
L['cl_base'] = stone('#b8b0a2', drop=nobottom); L['cl_wall'] = plaster('#e9d9bb', drop=nobottom); L['cl_front'] = Look('#8e2420', 0.4, 0, 0.02, 'none', drop=front); L['cl_panel'] = gold_(drop=noback, glow=0.05); L['cl_panel_g'] = lit(0.4, '#ffc070'); L['cl_door'] = Look('#741c1b', 0.35, drop=noback); L['cl_door_g'] = gold_(drop=noback)
L['cl_plaque'] = Look('#1f1a18', 0.4, drop=noback); L['cl_plaque_g'] = gold_(drop=noback); L['cl_col'] = Look('#ad2b23', 0.3, 0, 0.02, angle=60, drop=lambda c, n: abs(n.z) > 0.9); L['cl_col_b'] = stone('#c9c0b0', angle=50, drop=nobottom); L['cl_col_g'] = gold_(angle=60, drop=lambda c, n: abs(n.z) > 0.9); L['cl_beam'] = Look('#1f6f6a', 0.5, 0, 0.02); L['cl_brk'] = gold_()
glaze = lambda h, **k: Look(h, k.pop('rough', 0.35), layer=k.pop('layer', 'none'), **k)
L['cl_roof'] = glaze('#a34a2c', layer='shingle', rough=0.6, angle=40); L['cl_row'] = glaze('#cc6b3c', angle=50, each=0.06, warm=0.02, drop=lambda c, n: n.z < -0.6 or n.y > 0.9); L['cl_cap'] = glaze('#2f7d62', drop=noback); L['cl_ridge'] = plaster('#e6d3ae', angle=30); L['cl_ridge_t'] = glaze('#2a7f7c', drop=lambda c, n: abs(n.x) > 0.95 and False)
L['cl_orn'] = glaze('#e2647f', angle=50, drop=nobottom); L['cl_orn_l'] = glaze('#4f9a6a'); L['cl_pearl'] = gold_(angle=50, glow=0.1); L['cl_lan'] = Look('#e22c1e', 0.7, 0, 0.6, 'fabric', angle=60, drop=lambda c, n: abs(n.z) > 0.95); L['cl_lan_g'] = gold_(angle=50)
ship(L, {'supertree': 0.6, 'triple-hotel': 1.5, 'parade-float': 0.5, 'mural-wall': 0.4, 'clan-hall': 0.7})
