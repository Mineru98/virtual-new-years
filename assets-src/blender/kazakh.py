"""카자흐스탄. 사용법: python3 kazakh.py <built.json> <출력.glb>. 유르트는 안팎이 모두 있고 지붕 안쪽 면도 있다."""
from placekit import *
reset(); L = {}
gold_ = lambda **k: gold('#dcae4c', **k)
L['kc_base'] = rock('#938e86', drop=nobottom); L['kc_wall'] = wood('#a06f46', rough=0.7, layer='wood', drop=nobottom); L['kc_log'] = wood('#b07a4c', rough=0.65, angle=70, each=0.06, warm=0.03); L['kc_log_s'] = wood('#a87246', rough=0.65, angle=70, each=0.06, warm=0.03); L['kc_beam'] = wood('#6f4527'); L['kc_roof'] = wood('#5f5147', layer='wood'); L['kc_snow'] = snow(angle=60)
windows(L, ('kc_big', 'kc_win', 'kc_door'), wood('#6f4527', drop=noback), 0.45); L['kc_door_d'] = L['kc_door_g'] = Look('#8f3f2c', 0.5, 0, 0.02, 'wood', drop=front); plains(L, ('kc_side',), '#6f4527', 0.42); L['kc_tri'] = lit(0.45); L['kc_tri_f'] = wood('#6f4527', drop=noback)
L['kc_deck'] = wood('#a97b4c', layer='wood', vary=0.08, drop=nobottom); L['kc_rail'] = wood('#8a5a38', drop=nobottom); L['kc_chim'] = rock('#938e86', drop=buried); L['kc_chim_s'] = snow(drop=nobottom); L['kc_bench'] = wood('#ad7d53', drop=nobottom); L['kc_fleece'] = cloth('#f6efe2'); L['kc_ski'] = Look('#d9604a', 0.3); L['kc_bulb'] = lamp(angle=80); L['kc_lamp'] = iron(); L['kc_lamp_g'] = lamp(angle=40); L['kc_drift'] = snow(angle=60, drop=nobottom)
felt = lambda h, **k: Look(h, 0.95, 0, k.pop('glow', 0.02), 'fabric', **k)
inside = lambda c, n: n.x * c.x + n.y * c.y < 0
def wallp(c, n):
    if inside(c, n) and abs(n.z) < 0.5: return dict(hex_='#e9d8b8', glow=0.10)
edge = lambda c, n: abs(n.z) > 0.9 or abs(n.x * c.x + n.y * c.y) / max(0.01, (c.x ** 2 + c.y ** 2) ** 0.5) < 0.5
L['yt_wall'] = felt('#f3eadb', angle=30, paint=wallp, drop=edge); L['yt_lintel'] = felt('#f3eadb', angle=30, paint=wallp)
L['yt_roof'] = felt('#f0e7d6', angle=30, paint=lambda c, n: dict(hex_='#ead9b9', glow=0.10) if n.z < 0 else None)
band = lambda h: Look(h, 0.9, 0, 0.03, 'fabric', drop=lambda c, n: inside(c, n) and abs(n.z) < 0.5 or edge(c, n) and abs(n.z) < 0.5)
L['yt_band'] = band('#ab342e'); L['yt_band_l'] = band('#2f6f8f')
for k, h in (('yt_horn', '#f2d9a0'), ('yt_horn_b', '#ab342e'), ('yt_horn_r', '#2f6f8f')): L[k] = felt(h, drop=front)
red = lambda **k: Look('#a8412f', 0.55, 0, 0.05, 'none', **k)
L['yt_ring'] = Look('#8f3a28', 0.5, 0, 0.05); L['yt_pole'] = red(drop=lambda c, n: n.z > 0.5); L['yt_lat'] = red(drop=front); L['yt_frame'] = Look('#7f2f22', 0.5, drop=buried); L['yt_leaf'] = Look('#ad4531', 0.5, 0, 0.02); L['yt_leaf_g'] = gold_(drop=lambda c, n: abs(n.y) < 0.5)
L['yt_floor'] = Look('#9c2f2a', 0.95, 0, 0.04, 'fabric', drop=lambda c, n: n.z < 0.5); L['yt_rug'] = Look('#e8c27a', 0.95, 0, 0.04, 'fabric', drop=lambda c, n: n.z < 0.5); L['yt_rug_b'] = Look('#2f6f8f', 0.95, 0, 0.04, 'fabric', drop=lambda c, n: n.z < 0.5)
L['yt_table'] = wood('#b06e42', rough=0.35, angle=40, glow=0.03, drop=nobottom); L['yt_pot'] = gold_(angle=60); L['yt_bowl'] = Look('#fdf9f1', 0.25, 0, 0.03, angle=50, drop=nobottom); L['yt_tea'] = Look('#d3a878', 0.2, 0, 0.04, drop=topside); L['yt_bread'] = Look('#dc9e4e', 0.7, 0, 0.03, each=0.08, angle=70, drop=nobottom); L['yt_plate'] = Look('#2f6f8f', 0.3, 0, 0.03, angle=40, drop=nobottom)
L['yt_cush'] = Look('#2f6f8f', 0.9, 0, 0.04, 'fabric', drop=nobottom); L['yt_cush_r'] = Look('#c23b34', 0.9, 0, 0.04, 'fabric', drop=nobottom); L['yt_chest'] = Look('#8a2f3a', 0.45, 0, 0.04, drop=drops(nobottom, noback)); L['yt_chest_g'] = gold_(glow=0.05, drop=noback); L['yt_quilt'] = Look('#e0a23f', 0.9, 0, 0.04, 'fabric', drop=nobottom); L['yt_quilt_b'] = Look('#2f8f8a', 0.9, 0, 0.04, 'fabric', drop=nobottom)
L['yt_lamp'] = lamp(angle=60); L['yt_lamp_f'] = iron('#3a2f2a'); L['yt_snow'] = snow(drop=nobottom)
L['lf_arm'] = Look('#ccd1d5', 0.35, 0.7, layer='metal'); L['lf_seat'] = Look('#bb342f', 0.5, layer='fabric'); L['lf_bar'] = Look('#f0b63c', 0.4, 0.1)
ship(L, {'chalet': 0.7, 'yurt': 0.5, 'ski-lift-chair': 0.2})
