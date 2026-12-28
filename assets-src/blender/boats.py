"""작은 탈것: 달 배, 곤돌라, 긴 배, 얼음 카누, 썰매, 스키. 사용법: python3 boats.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vehiclekit import *

reset()
CREAM, NAVY, ORANGE, TEAL, RED = '#f3eada', '#223a5c', '#e2702f', '#2f8f8a', '#c0363a'
wood = lambda hex_, **k: Look(hex_, k.pop('rough', 0.55), layer='wood', **k)
paint_ = lambda hex_, **k: Look(hex_, k.pop('rough', 0.35), **k)
glow = lambda hex_, g, **k: Look(hex_, 0.2, 0, g, **k)
steel = lambda hex_='#cfd3d5', **k: Look(hex_, k.pop('rough', 0.28), 0.95, **k)
cloth = lambda hex_, **k: Look(hex_, 0.88, layer='fabric', angle=k.pop('angle', 60), **k)
low = lambda c, n: n.z < -0.9
L = {}
L['moon_body'] = Look('#f5d99a', 0.4, 0, 0.12, angle=48, tris=1150, paint=lambda c, n: dict(hex_='#fbeac2', glow=0.0, rough=0.6) if abs(c.x) < 0.705 and -0.525 < c.y < 0.475 and c.z < 0.75 and (abs(n.x) > 0.95 or abs(n.y) > 0.95) else None)
L['moon_glow'] = glow('#ffdf96', 0.9, angle=80, tris=420); L['moon_floor'] = wood('#a5744a', drop=low); L['moon_seat'] = cloth('#c2523f'); L['moon_star'] = glow('#ffd35c', 1.0); L['moon_trim'] = wood('#a5744a')
def gon(c, n):
    return dict(hex_='#3a2a22', rough=0.6, layer='wood') if (n.x * c.x < -0.02 and abs(c.y) < 2.1) or (n.z > 0.5 and c.z < 0.2) else None
L['gon_hull'] = Look('#15171b', 0.16, 0.0, angle=40, tris=720, paint=gon); L['gon_gold'] = steel('#d7b04e', angle=60); L['gon_floor'] = wood('#7d5a3d', drop=low); L['gon_carpet'] = cloth('#9c2b31', drop=low); L['gon_seat'] = Look('#b5343a', 0.7, layer='fabric', angle=60)
L['gon_frame'] = steel('#d7b04e', angle=30); L['gon_prow'] = steel('#dfe2e4', rough=0.18); L['gon_deck'] = Look('#24272c', 0.4, layer='wood'); L['gon_oar'] = wood('#b98a5e', angle=50); L['gon_lamp'] = glow('#ffe0a4', 1.0, angle=70, drop=low)
inner = lambda c, n: dict(hex_='#8c5a34') if n.x * c.x < -0.02 or n.z > 0.5 and c.z < 0.2 else None
L['long_hull'] = wood('#a4683a', angle=40, planar=2.0, paint=inner); L['long_line'] = paint_(TEAL, angle=60); L['long_line2'] = paint_('#f0b04a', angle=60); L['long_floor'] = wood('#8a5d3a', drop=low); L['long_bench'] = wood('#c08a55'); L['long_pad'] = cloth(ORANGE, drop=low); L['long_post'] = wood('#8a5d3a', angle=60); L['long_roof'] = cloth('#f4ead6', paint=lambda c, n: '#e6d6b8' if n.z < 0 else None); L['long_edge'] = cloth(TEAL)
fl = lambda hex_: Look(hex_, 0.7, layer='concrete', angle=50, vary=0.12, warm=0.05); L['gar_a'] = fl('#f0a03a'); L['gar_b'] = fl('#e0567a'); L['ribbon'] = cloth('#cf3d38'); L['ribbon2'] = cloth('#f0c04a'); L['long_motor'] = Look('#4a5056', 0.45, 0.5, angle=40)
L['can_hull'] = paint_('#eaf0f3', angle=40, tris=640, paint=lambda c, n: dict(hex_='#c9a06c', layer='wood', rough=0.5) if n.x * c.x < -0.02 or n.z > 0.5 and c.z < 0.3 else None); L['can_rail'] = paint_(RED, angle=60); L['can_seat'] = wood('#c08a55'); L['can_runner'] = steel(angle=60); L['paddle'] = wood('#b98a5e', angle=50)
L['runner'] = wood('#a5744a', angle=50); L['runner_steel'] = steel(); L['sled_post'] = wood('#8a5d3a'); L['slat'] = wood('#c08a55', vary=0.08, warm=0.02); L['sled_pad'] = cloth(RED, drop=low); L['sled_back'] = wood('#a5744a'); L['sled_rope'] = Look('#efe2c4', 0.9, angle=80)
L['ski_board'] = paint_(ORANGE, angle=50, planar=None); L['ski_bind'] = paint_(NAVY, drop=low); L['ski_mark'] = paint_('#f7f1e4', drop=lambda c, n: n.z < 0.5)
off = dict(moon=(0, 0, 0), gondola=(6, 0, 0), long=(12, 0, 0), canoe=(18, 0, 0), sled=(21, 0, 0), ski=(23, 0, 0))
run(sys.argv[1], sys.argv[2], L, off, dict(moon='moon-boat', gondola='gondola', long='long-boat', canoe='ice-canoe', sled='sled', ski='ski'), dict(moon=0.35, gondola=0.35, long=0.4, canoe=0.3, sled=0.15, ski=0.05))
