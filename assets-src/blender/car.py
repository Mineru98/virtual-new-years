"""자동차: 3D Builds 모델을 웹용으로 줄이고 색과 표면을 입힌다. 사용법: python3 car.py <built.json> <출력.glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from propkit import *

reset()
parts = load_built(sys.argv[1])
g = lambda n: parts[n]
reduce(g('body'), 11000); finish(g('body'), '#6fb3a6', 0.24, 0.0, angle=50)
reduce(g('trim'), 1300); finish(g('trim'), '#a9713f', 0.62, layer='fabric')
reduce(g('chrome'), 4200); finish(g('chrome'), '#dfe3e6', 0.16, 1.0)
reduce(g('suitcase'), 1000); finish(g('suitcase'), '#8b5a34', 0.55, layer='fabric')
finish(g('straps'), '#e2c08a', 0.6)
reduce(g('blanket'), 420); finish(g('blanket'), '#b8423c', 0.95, layer='fabric')
for i in (0, 1): reduce(g(f'seats[{i}]'), 1700); finish(g(f'seats[{i}]'), '#ead6b4', 0.58, angle=70)
reduce(g('steering'), 900); finish(g('steering'), '#6b4226', 0.35)
for i in (0, 1):
    reduce(g(f'lamp_rings[{i}]'), 420); finish(g(f'lamp_rings[{i}]'), '#e3e6e8', 0.14, 1.0)
    finish(g(f'plates[{i}]'), '#f4f1ea', 0.5)
    me = g(f'plates[{i}]').data
    # 숫자는 앞으로 튀어나온 면만 남색으로 칠한다.
    ys = np.array([p.center.y for p in me.polygons]); front = ys.min() if i == 0 else ys.max()
    for k, p in enumerate(me.polygons):
        if abs(p.center.y - front) < 0.0032: me.attributes['rgb'].data[k].vector = srgb('#1f3b57')
    reduce(g(f'lamps[{i}]'), 300); finish(g(f'lamps[{i}]'), '#fff1d2', 0.12, 0, 1.0)
    reduce(g(f'tails[{i}]'), 260); finish(g(f'tails[{i}]'), '#c21f22', 0.25, 0, 1.0)
reduce(g('tires[0]'), 1500); finish(g('tires[0]'), '#232326', 0.86, layer='asphalt')
reduce(g('rims[0]'), 1500); finish(g('rims[0]'), '#efe6d2', 0.35)
reduce(g('caps[0]'), 380); finish(g('caps[0]'), '#e3e6e8', 0.15, 1.0)
for i in (1, 2, 3):
    for k in ('tires', 'rims', 'caps'): bpy.data.objects.remove(g(f'{k}[{i}]'))
glass = g('glass'); reduce(glass, 180); finish(glass, '#dcecef', 0.05)
wheel = join([g('tires[0]'), g('rims[0]'), g('caps[0]')], 'wheel')
lamps = join([g('lamps[0]'), g('lamps[1]')], 'lamps')
tails = join([g('tails[0]'), g('tails[1]')], 'tails')
steer = g('steering'); steer.name = 'steering'
body = join([g('body'), g('trim'), g('chrome'), g('suitcase'), g('straps'), g('blanket'), g('seats[0]'), g('seats[1]'), g('lamp_rings[0]'), g('lamp_rings[1]'), g('plates[0]'), g('plates[1]')], 'body')
bake_ao([body, wheel, steer], 0.5, 48, hide=[glass])
finish_nodes = [dict(name='car')]
finish_nodes += [dict(name='car-body', object=body, parent='car'), dict(name='car-glass', object=glass, parent='car'), dict(name='car-lamps', object=lamps, parent='car'), dict(name='car-tails', object=tails, parent='car')]
finish_nodes.append(dict(name='car-steering', object=steer, at=[0.29, 0.742, 0.12], parent='car'))
# 바퀴 하나를 네 자리에 쓴다. 바깥쪽이 +x이므로 왼쪽은 웹에서 반 바퀴 돌린다.
finish_nodes.append(dict(name='car-wheel', object=wheel, at=[0.588, 0.3, 1.01], parent='car'))
write_glb(sys.argv[2], finish_nodes)
