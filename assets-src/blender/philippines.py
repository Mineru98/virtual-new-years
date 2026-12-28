"""필리핀. 사용법: python3 philippines.py <built.json> <출력.glb>"""
from placekit import *
reset(); L = {}
gold_ = lambda **k: gold('#dcae4c', **k)
bam = lambda h, **k: wood(h, rough=0.5, angle=k.pop('angle', 60), **k)
L['ob_hull'] = Look('#f4efe2', 0.35, tris=190, angle=35, paint=lambda c, n: '#c9503c' if c.z < 0.10 else None); L['ob_gun'] = Look('#2f86a8', 0.4, angle=50); L['ob_well'] = wood('#8f6442', layer='wood', drop=nobottom); L['ob_float'] = bam('#dcbd78'); L['ob_arm'] = bam('#c9a45e'); L['ob_net'] = L['ob_net_x'] = cloth('#f0e4c6'); L['ob_mast'] = bam('#c9a45e'); L['ob_seat'] = wood('#bd8f62', drop=nobottom); L['ob_bulb'] = L['bh_bulb'] = lamp(angle=80)
def belly(o):
    """돛을 바람에 부풀린다."""
    slices(o, 1, (-2.6, -1.6, 0.3, 1.1, 1.9)); slices(o, 2, (2.2, 3.2, 4.2))
    for v in o.data.vertices:
        y, z = v.co.y, v.co.z
        if y > -0.6: t = max(0, min(1, (y + 0.45) / 3.5)); k = max(0, min(1, (z - 1.4) / 4.7)); v.co.x += 0.42 * (4 * t * (1 - t * 0.75)) * (1 - k) ** 0.8 * 0.75
        else: t = max(0, min(1, (-0.7 - y) / 2.85)); v.co.x += 0.5 * t * (1 - t) * (1 - max(0, min(1, (z - 1.2) / 4.4))) * 1.6
for k, h in (('ob_sail', '#2f7fb4'), ('ob_jib', '#f7f2e6'), ('ob_stripe', '#f6b53c')): L[k] = cloth(h, planar=0, angle=70); L[k].shape = belly
L['dr_body'] = Look('#b8412f', 0.45, angle=50, drop=lambda c, n: abs(n.z) > 0.9); L['dr_head'] = Look('#f3e6cb', 0.6, angle=40, drop=nobottom); L['dr_ring'] = gold_(angle=40, drop=lambda c, n: abs(n.z) > 0.9); L['dr_tri'] = Look('#f2c040', 0.5, drop=front); L['dr_tri_b'] = Look('#2f8f8a', 0.5, drop=front); L['dr_stand'] = bam('#c9a45e'); L['dr_stick'] = wood('#e6cf9f', angle=60)
L['fc_band'] = cloth('#c23b2e', angle=30); L['fc_gold'] = gold_(angle=30); L['fc_gem'] = Look('#fff3dc', 0.25, 0, 0.05, angle=50, drop=nobottom); L['fc_bead'] = Look('#3fb5b0', 0.2, angle=40, drop=nobottom)
def quill(o):
    for v in o.data.vertices: v.co.y += 0.35 * v.co.z ** 2 + 0.5 * abs(v.co.x)
for k, h in (('fc_long', '#2f8f9a'), ('fc_long2', '#3fa66a'), ('fc_mid', '#f0a63a'), ('fc_mid2', '#f7e3b0'), ('fc_low', '#d9475c')): L[k] = Look(h, 0.7, layer='fabric', each=0.10, warm=0.04, drop=lambda c, n: abs(n.y) < 0.35); L[k].shape = quill
thatch = lambda h, **k: Look(h, 0.95, layer='grass', **k)
L['bh_post'] = bam('#b98f4e', drop=nobottom); L['bh_floor'] = bam('#d0ab68', vary=0.10, warm=0.03, drop=nobottom); L['bh_wall'] = Look('#dcc48e', 0.9, layer='fabric'); L['bh_glow'] = Look('#ffcf8a', 0.7, 0, 0.35, 'fabric', drop=front); L['bh_frame'] = bam('#8f6a38'); L['bh_roof'] = thatch('#ac8b5c', angle=30, paint=lambda c, n: '#8a6c44' if abs(n.z) > 0.95 and n.z < 0 else '#b89a6a' if c.z > 4.05 else '#a07f50' if c.z > 3.4 else None); L['bh_ridge'] = thatch('#8f7046', angle=60)
for i in range(3):
    for a in 'xy': L[f'fr_{a}{i}'] = thatch('#977848', drop=lambda c, n: abs(n.y) < 0.5)
L['bh_ladder'] = bam('#c9a45e', drop=nobottom); L['bh_lamp'] = Look('#ffe2ac', 0.4, 0, 0.9); L['bh_lamp_r'] = Look('#e2548a', 0.4, 0, 0.5); L['bh_pot'] = Look('#4f8f4a', 0.6, layer='grass', each=0.12)
ship(L, {'outrigger': 0.5, 'drum': 0.15, 'feather-crown': 0.1, 'bamboo-hut': 0.7})
