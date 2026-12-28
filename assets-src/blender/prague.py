"""프라하. 사용법: python3 prague.py <built.json> <출력.glb>"""
from placekit import *
reset(); L = {}
sand = '#a8977b'; pale = '#c3b393'
L['br_body'] = rock(sand, drop=lambda c, n: n.z < -0.9 or abs(n.x) > 0.9 and abs(c.x) > 11.9, paint=lambda c, n: dict(hex_='#8a7b64') if abs(n.y) < 0.5 else None)
L['br_deck'] = rock('#8b8174', drop=lambda c, n: n.z < 0.5); L['br_line'] = stone('#b3a892', drop=lambda c, n: n.z < 0.5); L['br_ring'] = stone(pale); L['br_wall'] = rock('#b09f82', drop=lambda c, n: abs(n.z) > 0.9 or abs(n.x) > 0.9); L['br_cap'] = stone('#c9b999', drop=lambda c, n: abs(n.x) > 0.9 and abs(c.x) > 11.9)
L['br_pier'] = rock('#a08f74', tris=40, drop=noback); L['br_ped'] = stone('#baa98a', drop=nobottom)
for k in ('fig_a', 'fig_b', 'fig_c'): L[k] = Look('#6a6153', 0.75, glow=0.015, layer='concrete', tris=230 if k != 'fig_c' else 300, angle=80, drop=buried)
gold_ = lambda **k: gold('#d6aa52', **k)
L['halo'] = gold_(glow=0.15); L['gas_lamp'] = iron('#2c3032', angle=50); L['gas_lamp_g'] = lamp(angle=30)
dark = '#96866b'
L['bt_body'] = rock(dark, glow=0.022, drop=nobottom, paint=lambda c, n: dict(hex_='#7a6c56') if abs(c.x) < 1.95 and abs(n.y) < 0.5 and c.z < 6 else None); L['bt_butt'] = stone('#a3927a', glow=0.022, drop=nobottom); L['bt_band'] = stone('#b5a486', glow=0.025); L['merlon'] = stone('#b5a486', drop=nobottom)
slate = lambda **k: tile('#454c55', rough=0.6, **k)
for k in ('bt_roof', 'turret_roof', 'tc_spire', 'tc_bart_r', 'tc_mid', 'tc_roof'): L[k] = slate(angle=30, drop=nobottom if k in ('bt_roof', 'tc_spire', 'tc_mid') else None)
for k in ('bt_finial', 'turret_ball', 'tc_ball', 'tc_ball_s'): L[k] = gold_(angle=50, glow=0.10, drop=nobottom)
L['turret'] = stone('#b5a486', angle=30, glow=0.025, drop=lambda c, n: abs(n.z) > 0.9); L['turret_g'] = lit(0.45)
L['bt_arch'] = stone(pale, drop=noback); L['bt_shield'] = stone('#c7b793', drop=noback); L['bt_shield_b'] = plaster('#7f3f36', drop=front); L['niche'] = stone(pale, drop=noback); L['niche_d'] = stone('#6b5f4e', drop=front, glow=0.05)
windows(L, ('bt_win', 'oh_win', 'oh_low', 'oh_door', 'oh_attic', 'tc_long', 'tc_rose', 'tc_door'), stone(pale, drop=noback), 0.42)
for k in ('oh_win', 'oh_low', 'oh_attic'): L[k] = plaster('#f3ecdf', drop=noback)
L['oh_door'] = stone('#e2d6c0', drop=noback)
L['oh_door_g'] = Look('#8f5638', 0.5, 0, 0.06, 'wood', drop=front)
plains(L, ('bt_side', 'tc_side'), pale, 0.42); plains(L, ('oh_side',), '#f3ecdf', 0.42)
wall = '#cdbf9e'
L['tc_body'] = stone(wall, glow=0.03, drop=nobottom); L['tc_gallery'] = stone('#ddd0b3', glow=0.03); L['tc_eye'] = Look('#2d4a66', 0.4, 0, 0.12, drop=front); L['tc_eye_g'] = gold_(drop=noback, glow=0.2)
L['tc_tower'] = stone(wall, glow=0.03, drop=buried, paint=lambda c, n: dict(hex_='#b9aa88', layer='stone') if c.z < 0.95 else None); L['tc_bart'] = stone('#d9ccad', glow=0.03, angle=30, drop=lambda c, n: abs(n.z) > 0.9)
L['tc_gable'] = stone('#ddd0b3', glow=0.03); L['tc_tracery'] = stone('#ddd0b3', drop=noback); L['tc_medal'] = gold_(drop=noback, glow=0.2); L['tc_step'] = stone('#b9ac92', drop=nobottom)
for k in ('tc_long', 'tc_rose', 'tc_door'): L[k] = stone('#ddd0b3', drop=noback, glow=0.04)
L['tc_door_g'] = Look('#8a5a34', 0.55, 0, 0.18, 'wood', drop=front)
# 오두막
L['xs_wall'] = wood('#8f5f3c', layer='wood', drop=nobottom); L['xs_beam'] = wood('#603d26', drop=noback); L['xs_glow'] = Look('#ffcf8c', 0.7, 0, 0.45, 'wood', drop=front); L['xs_top'] = wood('#bd9063', layer='wood'); L['xs_roof'] = wood('#6d4932', layer='wood'); L['xs_snow'] = snow(angle=50)
L['xs_front'] = wood('#b4352f', drop=noback); L['xs_star'] = Look('#ffd98a', 0.4, 0.2, 0.8, drop=noback); L['xs_fir'] = Look('#42704a', 0.95, layer='grass', angle=60); L['xs_bulb'] = lamp(angle=80)
L['wine_pot'] = Look('#c07a45', 0.3, 0.9, angle=40, drop=nobottom); L['wine'] = Look('#6d1324', 0.1, drop=topside); L['orange'] = Look('#f0962e', 0.5, drop=topside); L['mug'] = Look('#bd3430', 0.3, angle=60, drop=nobottom); L['mug_w'] = Look('#5c1020', 0.1, drop=lambda c, n: n.z < 0.5)
L['roll'] = Look('#c98a45', 0.8, each=0.10, warm=0.03, angle=70, layer='sand', drop=nobottom); L['heart'] = Look('#9c5c2e', 0.75, angle=40, drop=noback); L['heart_i'] = Look('#fff4e8', 0.7, drop=front); L['cookie'] = Look('#e3b672', 0.75, drop=nobottom); L['cookie_t'] = Look('#cfd3d6', 0.3, 1.0, drop=nobottom); L['xs_lamp'] = lamp(angle=40); L['xs_lamp_f'] = iron()
# 집 둘
L['ha_body'] = plaster('#dfa598', drop=nobottom, paint=lambda c, n: dict(hex_='#b9a08e', layer='stone') if c.z < 0 else None); L['hb_body'] = plaster('#a9c4ae', drop=nobottom)
for k in ('ha_trim', 'hb_trim'): L[k] = plaster('#f3ecdf')
for k in ('ha_roof', 'hb_roof'): L[k] = tile('#b85a42')
L['oh_step'] = stone('#b9ac92', drop=nobottom); L['chim'] = plaster('#b9765b', drop=buried); L['oh_lamp'] = iron(); L['oh_lamp_g'] = lamp(angle=30)
ship(L, {'old-bridge': 0.8, 'bridge-tower': 0.9, 'twin-church': 1.2, 'xmas-stall': 0.4, 'old-house': 0.7, 'old-house-b': 0.7})
