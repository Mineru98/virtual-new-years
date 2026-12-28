"""도자기 장식 탑 사원, 북부 겹지붕 사원, 요리 교실 상. 사용법: python3 thailand.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1look import *

reset(); L = {}
G = 0.09
def bands(c, n):
    """높이에 따라 도자기 색이 바뀐다: 흰 바탕에 옥빛, 분홍, 노랑 띠."""
    if n.z > 0.75: return dict(hex_='#d6cdb9')
    k = int(c.z * 3.1) % 7
    return dict(hex_={1: '#a9c9bb', 4: '#e6c3bd', 6: '#ead8a4'}.get(k, '#efe8d9'))
tile = lambda p=None, g=G: Look('#ecdfc4', 0.55, layer='concrete', planar=0, angle=25, glow=g, paint=p, drop=lambda c, n: n.z < -0.95)
def terrace(c, n): return dict(hex_='#cfc6b2') if n.z > 0.75 else dict(hex_='#b9cfc4') if abs(n.z) > 0.25 else None
for i in range(3): L[f'pr_t{i}'] = tile(terrace)
L['pr_body'] = tile(terrace, 0.11)
def cob(c, n):
    k = (c.z - 11.8) % 1.38
    if n.z > 0.75: return dict(hex_='#cfc6b2')
    return dict(hex_='#93bfae') if k > 1.12 else None
L['pr_cob'] = tile(cob, 0.12); L['pr_mini'] = tile(lambda c, n: dict(hex_='#cfc6b2') if n.z > 0.75 else dict(hex_='#a9cabc') if n.z > 0.2 else dict(hex_='#e9c9c2') if n.z < -0.2 else None, 0.10)
L['pr_crown'] = gold('#e3ab3c', glow=0.18, angle=40); L['pr_mini_gold'] = gold('#e3ab3c', glow=0.18, angle=40)
out = lambda c, n: n.y > -0.3
for i in range(8): L[f'pr_leaf{i}'] = thin(Look(('#6fae9c', '#d98a98', '#e0b04e')[i % 3], 0.35, glow=0.16, drop=out))
for i, h in enumerate(('#d57f92', '#4f9a8c', '#e0a93c')): L[f'pr_fa{i}'] = thin(Look(h, 0.35, glow=0.15, drop=out)); L[f'pr_fb{i}'] = thin(Look('#fbf6ea', 0.35, glow=0.15, drop=out))
for k in ('pr_bud', 'pr_rail2', 'pr_rail5', 'pr_rail7', 'pr_string'): L[k] = Look('#eee7d8', 0.7, layer='concrete', glow=0.09, angle=35, drop=lambda c, n: n.z < -0.9)
L['pr_stair'] = Look('#d6cdba', 0.8, layer='concrete', glow=0.06); L['pr_niche'] = gold('#e3ab3c', glow=0.15); L['pr_glow'] = light('#ffbe60', 0.6, drop=lambda c, n: n.y > -0.5); L['pr_gem'] = Look('#c8463a', 0.2, glow=0.2, drop=lambda c, n: n.y > 0.5); L['pr_court'] = Look('#d2c9b6', 0.85, layer='concrete', drop=lambda c, n: n.z < -0.5)
L['gt_base'] = plaster('#f0eadd', drop=lambda c, n: n.z < -0.5, glow=0.04); L['gt_line'] = gold('#dba63c', drop=lambda c, n: abs(n.z) > 0.9); L['gt_wall'] = plaster('#f5efe3', glow=0.05); L['gt_inside'] = plaster('#f7c06c', glow=0.32, drop=lambda c, n: n.y > -0.5)
RED = '#b03226'
L['gt_door'] = paint(RED, rough=0.4, glow=0.05); L['gt_doorgold'] = gold('#e6b045', glow=0.08, drop=lambda c, n: n.y > 0.5); L['gt_beam'] = paint(RED, rough=0.4, glow=0.04)
for k in ('gt_col', 'gt_cols'): L[k] = paint(RED, rough=0.35, angle=40, glow=0.05, drop=lambda c, n: abs(n.z) > 0.9); L[k + '_gold'] = gold('#e6b045', glow=0.08, angle=40, drop=lambda c, n: abs(n.z) > 0.9)
L['gt_window'] = light('#ffc67c', 0.5, drop=lambda c, n: n.x * c.x < 0.5); L['gt_winframe'] = gold('#e6b045', glow=0.05, drop=lambda c, n: n.x * c.x < -0.5)
def roof(hl, lo):
    def f(c, n):
        if n.z < -0.2: return dict(hex_='#8f3a2a', layer='plaster')
        if n.z < 0.12: return dict(hex_='#e0b04e', layer='none')
        return dict(hex_='#3f7a5a') if abs(c.x) > hl * 0.86 else None
    return f
for t, hl in (('a', 3.6), ('b', 1.35), ('c', 1.15)):
    for u in ('u', 'v'): L[f'r{t}{u}_bed'] = Look('#c96236', 0.55, layer='shingle', planar=0, angle=35, paint=roof(hl, 0))
    L[f'r{t}_barge'] = gold('#e6b045', glow=0.08, angle=45); L[f'r{t}_fin'] = thin(gold('#edbb52', glow=0.10), 0.012); L[f'r{t}_clere'] = paint('#a83023', rough=0.4, glow=0.06); L[f'r{t}_ridge'] = plaster('#eadec6'); L[f'r{t}_gable'] = paint('#96291f', rough=0.4, glow=0.06); L[f'r{t}_carve'] = gold('#ebb84c', glow=0.14, drop=lambda c, n: n.y > 0.5)
L['gt_wave'] = plaster('#f3ede0', angle=30, glow=0.04); L['gt_curl'] = gold('#e6b045', angle=50, glow=0.06); L['yp_lamp'] = light('#ffd590', 0.7, rough=0.85, drop=lambda c, n: abs(n.z) > 0.95, angle=20); L['yp_tail'] = Look('#dd4a35', 0.8, glow=0.1)
L['ck_top'] = plank('#a87246', rough=0.45, vary=0.07); L['ck_leg'] = wood('#80542f'); L['ck_burner'] = iron('#44484c', metal=0.5); L['ck_flame'] = light('#4fa8ff', 1.0, drop=lambda c, n: abs(n.z) > 0.9); L['ck_wok'] = iron('#3a3d41', rough=0.35, angle=45)
bot = lambda c, n: n.z < -0.9
L['ck_noodle'] = Look('#dd9a45', 0.5, layer='concrete', angle=60, drop=bot); L['ck_strand'] = Look('#f0bf6e', 0.4, angle=80, vary=0.12); L['shrimp'] = Look('#f28560', 0.3, angle=60, each=0.06, paint=lambda c, n: '#fbd0b4' if n.z < -0.3 else None); L['ck_plate'] = Look('#eef2f2', 0.2, angle=40, drop=bot, paint=lambda c, n: '#4f86b4' if abs(n.z) < 0.6 else None)
L['ck_lime'] = Look('#7fb23f', 0.4, angle=50, drop=bot, paint=lambda c, n: '#dcebA0'.lower() if n.z > 0.9 else None); L['ck_chili'] = Look('#dc3020', 0.25, angle=70); L['ck_chili_stem'] = Look('#4f8a3c', 0.5); L['ck_board'] = plank('#d6ab74', drop=bot); L['ck_herb'] = leaf('#4f9d44', vary=0.2)
L['ck_bowl'] = Look('#6b4630', 0.6, angle=50, drop=bot)
for i, h in enumerate(('#f6efdc', '#b9643a', '#e8c04e')): L[f'ck_fill{i}'] = Look(h, 0.7, layer='concrete', angle=60, drop=bot)
L['ck_spatula'] = plank('#c69a62'); L['ck_leaf'] = Look('#5fa050', 0.4, drop=top)
finish_nodes(sys.argv[1], sys.argv[2], L, dict(
    prang=dict(name='prang', off=(0, 0, 0), ao=1.2, reach=0.7, budget=8000), temple=dict(name='gold-temple', off=(30, 0, 0), ao=0.9, reach=0.4, budget=7000), cook=dict(name='cook-table', off=(44, 0, 0), ao=0.2, reach=0.25, budget=1500)))
