"""퀘벡. 사용법: python3 quebec.py <built.json> <출력.glb>"""
from placekit import *
reset(); L = {}
gold_ = lambda **k: gold('#dcae4c', **k)
brick = '#ad7f60'; cop = '#5f9a83'; band = '#dccfb6'
L['ch_body'] = tile(brick, glow=0.02, rough=0.85, drop=nobottom); L['ch_base'] = rock('#b7b0a2', glow=0.02, drop=nobottom); L['ch_band'] = stone(band, glow=0.02); L['ch_chim'] = tile(brick, drop=nobottom)
copper = lambda **k: Look(cop, 0.6, 0.15, k.pop('glow', 0.012), layer='metal', **k)
L['ch_roof'] = copper(angle=25); L['ch_turret'] = tile(brick, glow=0.02, angle=50, drop=lambda c, n: abs(n.z) > 0.95); L['ch_turret_b'] = stone(band, angle=30, glow=0.02); L['ch_turret_r'] = copper(angle=40); L['ch_canopy'] = copper(); L['ch_dorm_r'] = copper(drop=noback); L['ch_dorm'] = stone(band, glow=0.02, drop=drops(nobottom, noback)); L['ch_fin'] = gold_(angle=60, glow=0.05, drop=nobottom)
plains(L, ('ch_win', 'ch_arch', 'ch_slit'), band, 0.45); windows(L, ('ch_big', 'ch_door'), stone(band, drop=noback), 0.5); L['ch_step'] = stone('#b9b2a4', drop=nobottom); L['ch_snow'] = snow(angle=40); L['ch_clock'] = gold_(drop=noback); L['ch_clock_g'] = lit(0.5, '#fff0d2')
ice = lambda h, **k: Look(h, k.pop('rough', 0.12), 0, k.pop('glow', 0.03), layer='none', **k)
L['ic_core'] = ice('#3a9be6', glow=0.22, rough=0.3, drop=buried); L['ic_block'] = ice('#b3dcf2', each=0.12, warm=0.05, glow=0.05, drop=noback); L['ic_half'] = ice('#b3dcf2', each=0.12, warm=0.05, glow=0.05, drop=noback); L['ic_vous'] = ice('#d9f1fb', vary=0.05, glow=0.08, drop=noback)
def course(c, n):
    if abs(n.z) > 0.6 or (c.z % 0.55) < 0.05 or (c.z % 0.55) > 0.50: return dict(hex_='#3a9be6', glow=0.25)
    k = int(c.z / 0.55); j = int((math.atan2(c.y, c.x) + math.pi) / (math.pi / 4)); return ('#a4d5f0', '#b9e0f4', '#97cbe9', '#c4e6f7')[(k * 3 + j * 5) % 4]
import math
L['ic_tower'] = ice('#a9daf2', glow=0.05, angle=20, paint=course, drop=buried); L['ic_top'] = ice('#cdebf9', glow=0.08, angle=20, drop=nobottom); L['ic_merlon'] = ice('#cdebf9', each=0.05, glow=0.06, drop=nobottom)
L['ic_snow'] = snow(angle=60, drop=nobottom); L['ic_ledge'] = snow(angle=50, drop=nobottom); L['ic_flake'] = Look('#e6f8ff', 0.2, 0, 0.8, drop=noback); L['ic_win'] = Look('#7cc8ff', 0.1, 0, 0.7, drop=front)
L['sq_body'] = rock('#a79e90', drop=nobottom); L['sq_roof'] = Look('#a03d34', 0.5, 0.2, layer='metal'); L['sq_snow'] = snow(angle=60); L['sq_chim'] = rock('#938a7c', drop=buried); L['sq_chim_s'] = L['sq_dsnow'] = L['sq_drift'] = snow(angle=60, drop=nobottom)
white = wood('#f1ece0', drop=noback); windows(L, ('sq_win', 'sq_door', 'sq_dorm'), white, 0.45); L['sq_door_d'] = L['sq_door_g'] = Look('#a93a32', 0.4, 0, 0.03, drop=front); plains(L, ('sq_side',), '#f1ece0', 0.42)
L['sq_shut'] = wood('#2f6390', drop=noback); L['sq_step'] = rock('#a79e90', drop=nobottom); L['sq_dbox'] = wood('#f1ece0', layer='wood', drop=drops(nobottom, noback)); L['sq_droof'] = Look('#a03d34', 0.5, 0.2, layer='metal', drop=noback); fir = lambda **k: Look('#42704a', 0.95, layer='grass', angle=60, **k)
L['sq_fir'] = fir(); L['sq_wreath'] = fir(drop=noback); L['sq_bow'] = cloth('#c4322f', drop=noback); L['sq_bulb'] = L['mp_bulb'] = lamp(angle=80); L['sq_lamp_g'] = lamp(angle=40); L['sq_lamp'] = iron()
L['mp_trough'] = wood('#a07048', layer='wood', drop=nobottom); L['mp_snow'] = snow('#f6fafd', drop=nobottom); L['mp_taffy'] = Look('#d07a1e', 0.08, 0, 0.05, drop=nobottom, angle=30); L['mp_stick'] = L['mp_rstick'] = wood('#ead2a2'); L['mp_roll'] = Look('#dd8c2c', 0.1, 0, 0.05, angle=70, drop=nobottom)
L['mp_lamp'] = lamp(angle=40); L['mp_lamp_f'] = iron()
L['mp_pole'] = wood('#80553a', drop=nobottom); L['mp_cloth_a'] = cloth('#b8322f'); L['mp_cloth_b'] = cloth('#f4ead8'); L['mp_rsnow'] = snow(angle=50); L['mp_leaf'] = wood('#cf4a22', rough=0.45); L['mp_pot'] = Look('#c07a45', 0.3, 0.9, angle=40, drop=nobottom); L['mp_syrup'] = Look('#a8551a', 0.08, 0, 0.08, drop=topside); L['mp_barrel'] = wood('#8f5f3c', angle=40, drop=nobottom); L['mp_hoop'] = iron(drop=lambda c, n: abs(n.z) > 0.9); L['mp_ladle'] = Look('#cfd3d6', 0.3, 1.0); L['mp_jug'] = Look('#b86a1f', 0.1, 0, 0.08, angle=50, drop=nobottom); L['mp_shelf'] = wood('#a07048')
ship(L, {'chateau': 1.2, 'ice-castle': 0.6, 'stone-house': 0.6, 'maple-stand': 0.3})
