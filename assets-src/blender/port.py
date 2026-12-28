"""항구: 선착장, 매표소, 건너는 다리, 구명 튜브. 사용법: python3 port.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vehiclekit import *

reset()
WHITE, NAVY, ORANGE, SAND = '#f4eee0', '#223a5c', '#e2702f', '#f3bd68'
wood = lambda hex_, **k: Look(hex_, k.pop('rough', 0.65), layer=k.pop('layer', 'wood'), **k)
paint_ = lambda hex_, **k: Look(hex_, k.pop('rough', 0.5), layer=k.pop('layer', 'plaster'), **k)
glow = lambda hex_, g, **k: Look(hex_, 0.15, 0, g, **k)
low = lambda c, n: n.z < -0.9; caps = lambda c, n: abs(n.z) > 0.9
L = {}
L['deck'] = wood('#b18c66'); L['deck_seam'] = Look('#5a402a', 0.9, drop=lambda c, n: n.z < 0.5); L['beam'] = wood('#7d5b40'); L['pile'] = Look('#6d4f38', 0.85, layer='wood', angle=50, drop=caps); L['pile_band'] = Look('#4c6152', 0.6, layer='wood', angle=50, drop=caps); L['brace'] = wood('#6d4f38')
L['rail_post'] = wood('#8d6345', layer='plaster', drop=low); L['rail'] = wood('#a97a50'); L['bollard'] = Look(NAVY, 0.4, 0.4, layer='metal', angle=50, drop=low); L['rope'] = Look('#d8c49e', 0.9, layer='fabric', angle=30, drop=lambda c, n: False); L['coil'] = Look('#d8c49e', 0.9, layer='fabric', angle=50, drop=low)
L['lamp_post'] = Look(NAVY, 0.4, 0.4, angle=60); L['lamp_shade'] = Look(ORANGE, 0.4, 0.2, angle=60); L['lamp_light'] = glow('#ffe0a4', 1.0, angle=80); L['fender'] = Look('#27272a', 0.9, layer='asphalt', angle=50); L['step_board'] = Look(ORANGE, 0.8, drop=low)
L['base'] = Look('#a89e90', 0.9, layer='stone', drop=low); L['walls'] = Look(WHITE, 0.9, layer='plaster', drop=caps); L['wainscot'] = Look('#4e7d84', 0.6, layer='wood', drop=caps); L['corner'] = paint_('#fbf6ea', drop=low)
L['roof'] = Look('#566f84', 0.75, layer='shingle', angle=20, paint=lambda c, n: dict(hex_='#efe6d4', layer='plaster') if n.z < -0.9 else None); L['ridge'] = Look('#33495d', 0.5, 0.3, angle=50); L['gutter'] = paint_('#fbf6ea')
L['canopy'] = Look(ORANGE, 0.55, layer='metal'); L['canopy_rib'] = Look('#f5ebd8', 0.55, layer='metal'); L['canopy_post'] = paint_('#fbf6ea', drop=low)
def back(c, n):
    """벽에 붙은 면은 지운다."""
    return abs(c.y) < 2.99 and abs(n.y) > 0.9 and abs(c.x) < 4.4 or abs(c.x) < 4.46 and abs(n.x) > 0.9 and abs(c.x) > 4.35
L['frame'] = paint_('#fbf6ea', drop=back); L['glass'] = glow('#ffdc9e', 0.5, drop=lambda c, n: abs(n.z) > 0.9 or back(c, n) or abs(n.x) > 0.9 and abs(c.x) < 4.4 or abs(n.y) > 0.9 and abs(c.x) > 4.4)
L['door'] = wood('#a5744a', drop=lambda c, n: n.y > 0.9); L['door_glass'] = glow('#ffdc9e', 0.55, drop=lambda c, n: n.y > -0.9); L['door_frame'] = paint_('#fbf6ea', drop=lambda c, n: n.y > 0.9); L['handle'] = Look('#d7b765', 0.3, 0.9)
L['ticket_shelf'] = wood('#a97a50', rough=0.45); L['ticket_board'] = paint_('#fbf6ea', drop=lambda c, n: n.y > 0.9); L['board_frame'] = paint_(NAVY); L['wall_lamp'] = glow('#ffe0a4', 1.0, angle=70); L['bench'] = wood('#b98a5e', vary=0.06); L['planter'] = wood('#a5744a', drop=low); L['bush'] = Look('#4d7646', 0.9, layer='grass', angle=80, drop=low)
L['tower'] = Look('#f7f1e5', 0.85, layer='plaster', angle=40, drop=caps); L['tower_band'] = Look(ORANGE, 0.7, layer='plaster', angle=40, drop=caps); L['gallery'] = Look(NAVY, 0.45, 0.2, angle=40); L['gallery_rail'] = Look('#fbf6ea', 0.4, 0.2); L['lantern'] = glow('#ffe0a4', 0.8, angle=20, drop=caps); L['lantern_bar'] = Look(NAVY, 0.45, 0.2, drop=caps); L['tower_roof'] = Look(ORANGE, 0.45, 0.1, angle=40)
L['clock_face'] = Look('#fffaf0', 0.35, 0, 0.35, drop=lambda c, n: n.y > -0.9); L['clock_rim'] = Look('#d7b765', 0.3, 0.9, angle=40, drop=lambda c, n: n.y > 0.9); L['clock_mark'] = Look(NAVY, 0.4, drop=lambda c, n: n.y > 0.9); L['tower_window'] = glow('#ffdc9e', 0.55, drop=lambda c, n: n.y > 0.5)
L['gang_floor'] = wood('#b98a5e'); L['gang_slat'] = wood('#7d5b40', drop=low); L['gang_side'] = Look(NAVY, 0.45, 0.3); L['gang_rail'] = Look('#d3d7da', 0.28, 0.95, angle=60); L['gang_wheel'] = Look('#27272a', 0.85, layer='asphalt', angle=50)
band = lambda c, n: '#f7f1e4' if int((math.degrees(math.atan2(c.z, c.x)) + 375) % 90 // 30) == 0 else None
L['ring'] = Look(ORANGE, 0.5, angle=80, paint=band); L['ring_rope'] = Look('#f4ead6', 0.9, angle=80)
off = dict(pier=(0, 0, 0), office=(20, 0, 0), gangway=(30, 0, 0), buoy=(33, 0, 0))
run(sys.argv[1], sys.argv[2], L, off, dict(pier='pier', office='port-office', gangway='gangway', buoy='lifebuoy'), dict(pier=0.7, office=0.8, gangway=0.25, buoy=0.1))
