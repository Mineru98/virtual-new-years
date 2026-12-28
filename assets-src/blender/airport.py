"""섬 공항: 건물과 관제탑, 바람 자루, 활주로 등, 수속대, 여행 가방, 대합실 의자, 안내판. 사용법: python3 airport.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vehiclekit import *

reset()
WHITE, NAVY, ORANGE, SAND = '#f4eee0', '#223a5c', '#e2702f', '#f3bd68'
wood = lambda hex_, **k: Look(hex_, k.pop('rough', 0.55), layer='wood', **k)
paint_ = lambda hex_, **k: Look(hex_, k.pop('rough', 0.45), **k)
glow = lambda hex_, g, **k: Look(hex_, 0.12, 0, g, **k)
steel = lambda **k: Look('#c9ced1', k.pop('rough', 0.3), 0.9, **k)
low = lambda c, n: n.z < -0.9; caps = lambda c, n: abs(n.z) > 0.9
L = {}
L['slab'] = Look('#cbc3b5', 0.45, layer='concrete', drop=low); L['floor_line'] = Look(ORANGE, 0.5, drop=lambda c, n: n.z < 0.5)
L['roof'] = paint_('#f1ece0', angle=50, planar=0.5, paint=lambda c, n: dict(hex_='#b98a5e', layer='wood', rough=0.6) if n.z < -0.5 else None, drop=lambda c, n: abs(n.y) > 0.9); L['roof_edge'] = paint_(ORANGE, angle=50, planar=0.5)
L['side_wall'] = Look(WHITE, 0.9, layer='plaster', drop=caps); L['side_wood'] = wood('#a97a50', drop=lambda c, n: abs(n.x) > 0.9 and side(c, n) > 0); L['side_band'] = paint_(NAVY, drop=low)
for k, col in (('sand', SAND), ('orange', ORANGE), ('navy', NAVY)): L[f'art_{k}'] = paint_(col, rough=0.6, drop=lambda c, n: n.x < -0.5)
L['art_sun'] = Look('#ffcb62', 0.5, 0, 0.3, drop=lambda c, n: n.x < 0.5)
L['mullion'] = paint_('#f7f3ea'); L['high_glass'] = glow('#ffe2ae', 0.4, drop=caps); L['kick'] = paint_(NAVY, drop=caps); L['portal'] = paint_(ORANGE); L['canopy'] = paint_('#f7f3ea', angle=50); L['sign'] = paint_(NAVY, rough=0.35)
L['column'] = paint_('#f7f3ea', angle=60); L['lamp'] = glow('#fff0cf', 1.0); L['lamp_rod'] = Look('#8d9296', 0.5, 0.5, drop=caps); L['planter'] = wood('#a5744a', drop=low); L['bush'] = Look('#4d7646', 0.9, layer='grass', angle=80, each=0.12, drop=low)
L['tower'] = Look('#f4efe2', 0.8, layer='plaster', angle=20, drop=low); L['tower_band'] = paint_(ORANGE, angle=20, drop=caps); L['tower_navy'] = paint_(NAVY, angle=20, drop=caps); L['cab_glass'] = Look('#3a5a70', 0.08, 0.1, 0.35, angle=20, drop=caps); L['cab_bar'] = paint_('#f7f3ea'); L['cab_roof'] = paint_('#f4efe2', angle=20); L['cab_edge'] = paint_(ORANGE, angle=20)
L['antenna'] = steel(angle=50); L['beacon'] = glow('#ff6238', 1.0, angle=80); L['tower_window'] = glow('#ffdc9e', 0.6, drop=lambda c, n: n.y > 0.5); L['tower_door'] = paint_(NAVY, drop=lambda c, n: n.y > 0.5); L['link'] = Look(WHITE, 0.9, layer='plaster', drop=caps); L['link_roof'] = paint_(NAVY)
L['sock_pole'] = paint_('#f7f3ea', angle=60); cloth = lambda c: Look(c, 0.85, layer='fabric', angle=60, drop=lambda q, n: abs(n.x) > 0.95 and q.x > 0.3 and q.x < 1.9); L['sock_a'] = cloth(ORANGE); L['sock_b'] = cloth('#f7f1e4')
L['run_base'] = paint_(ORANGE, angle=50, drop=low); L['run_lens'] = glow('#ffe6b0', 1.0, angle=80, drop=low)
L['desk_body'] = paint_('#f1e9d8', rough=0.55, drop=low); L['desk_front'] = wood('#a97a50', each=0.0, vary=0.08, warm=0.02, drop=lambda c, n: n.y > 0.5 or n.z < -0.5); L['desk_band'] = paint_(ORANGE, drop=lambda c, n: n.y > 0.5); L['desk_base'] = paint_(NAVY, drop=caps); L['desk_top'] = Look('#f7f3ea', 0.25)
L['monitor'] = Look('#2b3138', 0.4); L['scanner'] = paint_(NAVY); L['scan_light'] = glow('#7fe0a8', 0.9); L['desk_plant'] = Look('#f7f3ea', 0.25, angle=60, drop=low); L['flower'] = Look('#d2413c', 0.6, angle=50); L['leaf'] = Look('#3f6b3c', 0.6, angle=50); L['stanchion'] = Look('#d7b765', 0.25, 0.95, angle=60, drop=low); L['rope'] = Look('#b03c38', 0.9, layer='fabric', angle=80)
L['case'] = Look(ORANGE, 0.3, angle=50); L['case_rib'] = Look('#cc5f24', 0.3, drop=low); L['case_trim'] = Look(NAVY, 0.4, angle=40); L['case_handle'] = steel(); L['case_wheel'] = Look('#2a2a2d', 0.7, angle=50); L['tag'] = Look('#f7f1e4', 0.7)
L['pad'] = Look('#2c4c6c', 0.85, layer='fabric', angle=60); L['lounge_frame'] = steel()
L['board_case'] = paint_(NAVY); L['board_face'] = Look('#0b131f', 0.12, drop=lambda c, n: abs(n.y) < 0.9); L['board_rod'] = steel(angle=50); L['board_strip'] = glow('#ffc45c', 0.9, drop=lambda c, n: abs(n.y) < 0.9)
off = dict(airport=(0, 0, 0), sock=(14, 0, 0), runlight=(18, 0, 0), desk=(20, 0, 0), suitcase=(23.5, 0, 0), lounge=(25.5, 0, 0), board=(28.5, 0, 0))
run(sys.argv[1], sys.argv[2], L, off, dict(airport='airport', sock='windsock', runlight='runway-light', desk='gate-desk', suitcase='suitcase', lounge='lounge-seat', board='departure-board'), dict(airport=0.9, sock=0.3, runlight=0.1, desk=0.2, suitcase=0.12, lounge=0.2, board=0.15))
