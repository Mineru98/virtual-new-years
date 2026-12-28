"""한옥 카페, 집, 솟을대문, 돌담, 청사초롱 기둥. 사용법: python3 hanok.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from villagekit import *

reset()
WOOD, DARK, TILE = '#75503a', '#5a3d2b', '#75818c'
wood = lambda hex_=WOOD, **k: Look(hex_, k.pop('rough', 0.62), layer=k.pop('layer', 'plaster'), **k)
plank = lambda hex_, **k: Look(hex_, 0.6, layer='wood', **k)
L = {}
def roof(tag, slab, crown=0, wing=0, top=0):
    bottom = lambda c, n: n.z < -0.55
    for k in ('rows', 'side_rows'): L[f'{tag}_{k}'] = Look(TILE, 0.62, layer='concrete', vary=0.17, warm=0.03, angle=82, drop=bottom)
    def bed(c, n):
        if n.z > 0.5: return dict(hex_='#525b64', layer='shingle')
        if n.z < -0.5: return dict(hex_='#d9cdb6', layer='plaster', rough=0.9)
        return dict(hex_='#6a4a33')
    for k, t in dict(slab=slab, crown=crown, wing=wing, wing_top=top).items(): L[f'{tag}_{k}'] = Look('#525b64', 0.75, tris=t, paint=bed)
    L[f'{tag}_drip'] = Look('#838d97', 0.6, layer='concrete', drop=lambda c, n: n.y > 0.5, each=0.12)
    for k in ('ridge', 'drop', 'hip'): L[f'{tag}_{k}'] = Look('#838d97', 0.62, layer='concrete')
    for k in ('rafters', 'side_rafters'): L[f'{tag}_{k}'] = wood('#8a6547', drop=lambda c, n: n.z > 0.75, vary=0.08, angle=65)
    L[f'{tag}_corner_beam'] = wood('#7a563c'); L[f'{tag}_barge'] = wood('#684733')
    L[f'{tag}_gable'] = Look('#ece3d3', 0.92, layer='plaster', drop=lambda c, n: n.x < -0.5)
roof('cafe', 380, 100, 220, 24); roof('home', 216, 70, 130, 16); roof('gate', 160)
L['makse'] = Look('#a0a6ac', 0.58, layer='concrete', drop=lambda c, n: n.y > 0.5, each=0.12, angle=30)
L['mangwa'] = Look('#8f969d', 0.6, layer='concrete')
under = lambda c, n: n.z < -0.5 and c.z < -0.3
stone_top = lambda c, n: dict(layer='concrete') if n.z > 0.5 else None
for k in ('cafe_plinth', 'home_plinth'): L[k] = Look('#a59c90', 0.9, layer='concrete', drop=lambda c, n: n.z < 0.5)
for k in ('cafe_plinth_edge', 'home_plinth_edge'): L[k] = Look('#b1a89c', 0.88, layer='concrete', drop=under, vary=0.10, warm=0.03)
L['base_stone'] = Look('#aea598', 0.88, layer='concrete', drop=lambda c, n: abs(n.z) > 0.9 and c.z < 0.05, each=0.08)
for k in ('column_tall', 'column_low', 'gate_column'): L[k] = wood('#78533b', drop=lambda c, n: abs(n.z) > 0.9, each=0.07)
for k in ('cafe_frame', 'cafe_rail_side', 'home_frame', 'gate_frame'): L[k] = wood('#6f4c36')
for k in ('cafe_walls', 'home_walls', 'gate_plaster'): L[k] = Look('#efe6d6', 0.92, layer='plaster')
for k in ('cafe_ceiling', 'home_ceiling', 'gate_ceiling'): L[k] = plank('#b58a5c', drop=lambda c, n: n.z > -0.5)
for k in ('cafe_stone_wall', 'home_stone_wall', 'gate_walls'): L[k] = Look('#b0a391', 0.92, layer='stone', drop=lambda c, n: n.z < -0.5, paint=stone_top)
for k in ('maru_edge', 'home_porch'): L[k] = wood('#a57c56', rough=0.48, drop=lambda c, n: n.z < -0.9)
for k in ('maru_board', 'hall_board'): L[k] = wood('#aa825b', rough=0.46, vary=0.13, warm=0.03, drop=lambda c, n: n.z < 0.5 and not (n.x ** 2 > 0.8))
L['home_porch'].vary = 0.10
L['maru_under'] = Look('#4b3a2d', 0.95)
L['step_stone'] = Look('#b5ada1', 0.85, layer='concrete', drop=lambda c, n: n.z < -0.5)
for k in ('glass_door', 'hall_door', 'window', 'room_door', 'small_window'):
    L[k] = wood('#66462f', drop=lambda c, n: n.y > 0.5)
    L[k + '_pane'] = Look({'glass_door': '#fbb769', 'hall_door': '#ffcb8a'}.get(k, '#ffc983'), 0.18 if k == 'glass_door' else 0.85, 0, 0.5, drop=lambda c, n: n.y > -0.5)
L['name_board'] = wood('#3b291c', rough=0.5); L['name_rim'] = wood('#b18243', rough=0.45, drop=lambda c, n: n.y > 0.5)
L['counter'] = wood('#8d5b36', rough=0.45); L['counter_panel'] = plank('#c0925d', drop=lambda c, n: n.y > 0.5)
L['cup'] = Look('#ece6d8', 0.3, each=0.12, warm=0.05, angle=60); L['kettle'] = Look('#c08a45', 0.28, 1.0, angle=60)
L['lantern_hook'] = Look('#3c3631', 0.5, 0.8)
flat = lambda c, n: abs(n.z) > 0.9
L['lantern_red'] = Look('#e2402c', 0.75, 0, 0.8, layer='fabric', drop=flat, angle=50); L['lantern_blue'] = Look('#2d63c4', 0.75, 0, 0.8, layer='fabric', angle=50)
L['lantern_rim'] = wood('#6b4424', angle=50); L['lantern_tassel'] = Look('#e6b64e', 0.8, layer='fabric', angle=70)
L['chimney'] = Look('#a4624a', 0.92, layer='stone', drop=lambda c, n: n.z < -0.9 and c.z < -0.3, paint=lambda c, n: dict(hex_='#b1a89c', layer='concrete') if c.z < 0.3 else None)
L['chimney_cap'] = Look('#757c84', 0.65, layer='concrete', angle=50); L['chimney_rows'] = Look('#838d97', 0.62, layer='concrete', drop=lambda c, n: n.z < -0.5, vary=0.1)
L['gate_plinth'] = Look('#b1a89c', 0.88, layer='concrete', drop=under, vary=0.05)
L['gate_leaf'] = wood('#80583c', vary=0.10, layer='plaster'); L['gate_studs'] = Look('#b98f4c', 0.35, 0.9, drop=lambda c, n: n.y > 0.7)
L['yard_wall'] = Look('#b3a48e', 0.95, layer='stone', drop=lambda c, n: abs(n.x) > 0.9 and False or n.z < -0.9)
L['wall_cap'] = Look('#525b64', 0.75, paint=lambda c, n: dict(layer='shingle') if n.z > 0.5 else (dict(hex_='#8d6a4c', layer='plaster') if n.z < -0.5 else None))
L['wall_rows'] = Look(TILE, 0.62, layer='concrete', vary=0.17, warm=0.03, angle=82, drop=lambda c, n: n.z < -0.5 or n.y > 0.5)
L['wall_ridge'] = Look('#838d97', 0.62, layer='concrete', drop=lambda c, n: n.z < -0.5, angle=50)
L['wall_round'] = Look('#a0a6ac', 0.58, layer='concrete', drop=lambda c, n: n.y > 0.5, each=0.12)
L['post_stone'] = Look('#b1a89c', 0.88, layer='concrete', drop=lambda c, n: n.z < -0.5); L['post_wood'] = wood('#78533b', angle=50)

G = assemble(sys.argv[1], L, dict(cafe=(0, 0, 0), home=(13.5, 0, 0), gate=(24, 0, 0), wall=(31, 0, 0), post=(34.5, 0, 0)))
for o in G.values(): o.hide_render = True
for k, o in G.items():
    o.hide_render = False; bake([o], 1.0 if k in ('cafe', 'home', 'gate') else 0.4, 64); o.hide_render = True
for o in G.values(): o.hide_render = False
names = dict(cafe='hanok-cafe', home='hanok-home', gate='hanok-gate', wall='hanok-wall', post='lantern-post')
for k, o in G.items(): o.name = names[k]
export(sys.argv[2], [dict(name=names[k], object=G[k]) for k in names])
