"""초가지붕 산골 집, 운하 창고, 눈 양 조각, 눈 등불, 붉은 유빙선. 사용법: python3 japan-snow.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1look import *

reset(); L = {}
DARK = '#503d30'
L['gs_base'] = stone('#958e84', drop=lambda c, n: n.z < -0.5); L['gs_wall'] = plaster('#cdbd9f', drop=lambda c, n: abs(n.z) > 0.9, glow=0.04); L['gs_gable'] = plank('#7a5d48', glow=0.05)
for k in ('gs_timber', 'gs_side_timber', 'gs_porch'): L[k] = wood(DARK)
for k in ('win_door', 'win_mid', 'win_top', 'win_side'):
    L[k + '_paper'] = light('#ffc47a', 0.55, rough=0.85, drop=front); L[k] = wood(DARK, drop=lambda c, n: n.y > 0.5); L[k + '_bar'] = wood(DARK, drop=front); L[k + '_rail'] = wood(DARK, drop=front)
L['gs_thatch'] = Look('#86704f', 0.98, layer='fabric', paint=lambda c, n: dict(hex_='#5e4c38') if n.z < -0.3 else None); L['gs_rope'] = Look('#ab9169', 0.95, layer='fabric')
def cold(c, n): return '#dbe6f2' if n.z < 0.25 else None
for k in ('gs_snow', 'gs_porch_snow', 'wh_snow'): L[k] = snow('#f1f5fa', planar=0, angle=55, paint=cold)
for k in ('gs_bank', 'wh_bank'): L[k] = snow('#edf2f8', angle=60, tris=400 if k == 'gs_bank' else 150)
L['gs_deck'] = plank('#8f6e50'); L['icicle'] = Look('#dcf0fa', 0.08, angle=70, drop=lambda c, n: n.z > 0.9); L['icicle_s'] = L['icicle']
L['gs_lamp'] = light('#ffc273', 0.9, rough=0.85, drop=lambda c, n: abs(n.z) > 0.9); L['gs_lamp_cap'] = wood('#2e251f', angle=40)
L['wh_wall'] = Look('#ad5c43', 0.92, layer='concrete', glow=0.03); L['wh_brick'] = L['wh_brick2'] = thin(Look('#96483a', 0.92, layer='concrete', vary=0.16, warm=0.05, glow=0.03, drop=lambda c, n: n.y > -0.5)); L['wh_stone'] = stone('#cdc1b0', drop=lambda c, n: n.y > 0.5); L['wh_plinth'] = stone('#968f84', layer='stone', drop=lambda c, n: n.z < -0.5); L['wh_side'] = stone('#cdc1b0')
L['wh_glow'] = light('#ffbf6c', 0.5, drop=lambda c, n: abs(n.z) > 0.9 or n.y > 0.5 or n.x * c.x < -0.5); L['wh_door'] = paint('#38564c', drop=lambda c, n: n.y > 0.5)
L['wh_roof'] = Look('#4e555d', 0.6, layer='metal'); L['wh_lamp'] = light('#ffcf82', 1.0, drop=lambda c, n: abs(n.z) > 0.9); L['wh_lamp_iron'] = iron('#2c3134', angle=40)
L['sn_stage'] = snow('#d9e6f5', glow=0.03, angle=30, drop=lambda c, n: n.z < -0.5)
wool = lambda c, n: '#e3ecf5' if n.z < -0.6 else None
L['sn_body'] = snow('#f3f7fb', tris=1250, angle=80, glow=0.06, paint=wool); L['sn_head'] = snow('#f8fafd', tris=760, angle=80, glow=0.07, paint=wool); L['sn_leg'] = snow('#eef3f9', tris=150, angle=80, glow=0.05)
L['sn_face'] = Look('#5f7896', 0.9, tris=330, angle=80); L['sn_lamb_face'] = Look('#5f7896', 0.9, drop=lambda c, n: n.y > 0.5); L['sn_house'] = snow('#eaf1f8', angle=30, glow=0.05); L['sn_roof'] = snow('#fafcfe', angle=30, glow=0.06); L['sn_glow'] = light('#ffb65c', 0.8, drop=front); L['sn_star'] = snow('#cfe0f2', angle=30, glow=0.12, drop=lambda c, n: n.y > 0.5); L['sn_balls'] = snow('#f6f9fc', tris=420, angle=80, glow=0.06, paint=wool)
def niche(c, n):
    inside = abs(c.x) < 0.115 and c.z < 0.26 and -0.20 < c.y < 0.08 and (c.x * n.x + (c.y - (-0.02)) * n.y) < 0.02
    return dict(hex_='#ffbe68', glow=0.55) if inside else None
L['sc_snow'] = snow('#eef4fa', angle=50, glow=0.05, paint=niche, drop=lambda c, n: n.z < -0.9 and c.z < 0); L['sc_wax'] = light('#ffe9c0', 0.5); L['sc_flame'] = light('#ffb545', 1.0)
def hull(c, n):
    if n.z > 0.5: return dict(hex_='#7d2a22')
    return dict(hex_='#29384a') if c.z < 0.05 else None
L['ib_hull'] = Look('#c73a2e', 0.4, 0.05, planar=0, paint=hull); L['ib_stripe'] = Look('#f4efe6', 0.4); L['ib_deck'] = plank('#97826a', planar=0, drop=lambda c, n: n.z < 0.5)
L['ib_cabin'] = Look('#f3f0ea', 0.4, 0.05, glow=0.03); L['ib_trim'] = Look('#c73a2e', 0.4); L['ib_window'] = light('#ffc979', 0.55, drop=lambda c, n: n.x * c.x < -0.3 or abs(n.z) > 0.9 or n.y > 0.5); L['ib_port'] = light('#ffc979', 0.6, drop=lambda c, n: n.x * c.x < 0.5)
L['ib_funnel'] = Look('#ea8c3e', 0.4, angle=40); L['ib_funnel_band'] = Look('#29405e', 0.4, angle=40); L['ib_mast'] = Look('#f3f0ea', 0.4, angle=50); L['ib_lamp'] = light('#fff0c8', 1.0); L['ib_rail'] = Look('#f3f0ea', 0.35, 0.3, angle=60, drop=lambda c, n: abs(n.z) > 0.95 and c.z > 4)
L['ib_ring'] = Look('#f0803a', 0.5, angle=40, paint=lambda c, n: '#f4efe6' if abs(abs(c.y) - abs(c.z)) < 0.05 else None); L['ib_guard'] = Look('#8f2a22', 0.45, 0.3); L['ib_snow'] = snow('#f1f5fa', angle=40)
finish_nodes(sys.argv[1], sys.argv[2], L, dict(
    gassho=dict(name='gassho', off=(0, 0, 0), ao=1.0, reach=0.4, budget=5000), ware=dict(name='warehouse', off=(14, 0, 0), ao=0.8, reach=0.35, budget=2500),
    sheep=dict(name='snow-sheep', off=(28, 0, 0), ao=0.7, reach=0.25, budget=4000), candle=dict(name='snow-candle', off=(38, 0, 0), ao=0.08, reach=0.06, budget=150),
    ship=dict(name='icebreaker', off=(46, 0, 0), ao=0.8, reach=0.3, ground=-0.9, budget=4000)))
