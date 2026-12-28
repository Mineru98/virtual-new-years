"""니스. 사용법: python3 nice.py <built.json> <출력.glb>"""
from placekit import *
reset(); L = {}
gold_ = lambda **k: gold('#dcae4c', **k)
white = '#f1ebdd'; trim = '#fbf7ee'
L['nh_body'] = plaster(white, glow=0.025, drop=nobottom); L['nh_tower'] = plaster(white, glow=0.025, angle=40, drop=lambda c, n: abs(n.z) > 0.9); L['nh_trim'] = plaster(trim, glow=0.03); L['nh_tower_t'] = plaster(trim, glow=0.03, angle=30)
pinkroof = lambda **k: tile('#dc8e92', rough=0.6, glow=0.02, **k)
L['nh_mansard'] = pinkroof(drop=nobottom); L['nh_dome'] = pinkroof(angle=60, drop=nobottom); L['nh_rib'] = gold_(angle=50, glow=0.06); L['nh_lantern'] = lamp(angle=40)
windows(L, ('nh_win', 'nh_flat', 'nh_shop'), plaster(trim, glow=0.03, drop=noback), 0.42); plains(L, ('nh_side', 'nh_top'), trim, 0.42)
L['nh_bal'] = iron('#4a5c64', drop=nobottom); L['nh_bar'] = iron('#4a5c64', drop=lambda c, n: abs(n.y) < 0.5); L['nh_slab'] = plaster(trim, drop=noback); L['nh_step'] = stone('#d9d0be', drop=nobottom); L['awn_a'] = cloth('#4f8fb8', drop=noback); L['awn_b'] = cloth('#f7f2e6', drop=noback); L['nh_dorm'] = plaster(trim, glow=0.03, drop=drops(nobottom, noback), angle=30); L['nh_dorm_g'] = lit(0.45); L['nh_bulb'] = lamp(angle=80); L['nh_flag'] = cloth('#e08d92')
L['ff_base'] = Look('#5f8a55', 0.95, layer='grass', angle=40, drop=nobottom); L['ff_wheel'] = Look('#2d2f33', 0.8); L['ff_floor'] = wood('#f0e8d8', layer='wood', drop=nobottom); L['ff_rail'] = gold_(angle=60); L['ff_arch'] = Look('#5f8a55', 0.95, layer='grass', angle=60)
for k, h in (('puff_y', '#f2c93f'), ('puff_p', '#e8688f'), ('puff_w', '#fff3e2'), ('puff_v', '#9a6fc4'), ('puff_o', '#ee8a4a')): L[k] = Look(h, 0.85, 0, 0.02, 'concrete', each=0.10, warm=0.04, angle=25, drop=nobottom)
def cup(o):
    for v in o.data.vertices: v.co.y += -0.32 * v.co.z ** 2 + 0.5 * v.co.x ** 2
L['ff_petal'] = Look('#ee7fa2', 0.6, 0, 0.06, 'fabric', each=0.05); L['ff_petal'].shape = cup; L['ff_core'] = Look('#ffd35a', 0.5, 0, 0.45, angle=40, drop=nobottom); L['ff_stem'] = Look('#4f7d4a', 0.9, layer='grass', angle=60); L['ff_box'] = wood('#9a6a42', layer='wood', drop=nobottom); L['ff_bulb'] = L['ba_bulb'] = lamp(angle=80)
L['bc_frame'] = Look('#2f6fae', 0.35, 0.15, angle=50, drop=lambda c, n: n.z < -0.9 and c.z < 0.02); L['bc_slat'] = wood('#3f86c6', rough=0.45, layer='none')
L['bl_rail'] = plaster('#f6f1e6', drop=lambda c, n: n.z < -0.9 and c.z < 0 or abs(n.x) > 0.9 and abs(c.x) > 1.99 and c.z < 0.95 and c.x > 0); L['bl_bal'] = plaster('#f6f1e6', angle=60, drop=lambda c, n: abs(n.z) > 0.9)
L['ba_frame'] = Look('#f6f1e6', 0.4, 0.1, angle=60, drop=nobottom)
for k, h in (('bal_a', '#f08fa8'), ('bal_b', '#fdeef0'), ('bal_c', '#e2546f'), ('bal_d', '#f6c667')): L[k] = Look(h, 0.16, 0, 0.10, tris=38, angle=80, each=0.04)
L['ba_heart'] = Look('#f0355c', 0.25, 0, 0.6); L['ba_heart_r'] = gold_(glow=0.1); L['ba_small'] = Look('#ff6f8f', 0.3, 0, 0.6); L['ba_wire'] = Look('#c9b9a0', 0.8); L['ba_ribbon'] = cloth('#e2546f')
ship(L, {'pink-hotel': 0.9, 'flower-float': 0.4, 'blue-chair': 0.15, 'balustrade': 0.25, 'balloon-arch': 0.35})
