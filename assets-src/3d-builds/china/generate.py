"""하얼빈과 상하이(색 조명이 든 얼음 탑, 얼음 미끄럼틀, 강변 석조 건물, 유리 상자 안의 금관)를 3D Builds 파일로 쓴다. 사용법: python3 generate.py <폴더>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'japan-city'))
from c1kit import *
D = Design(sys.argv[1], '하얼빈과 상하이', '왼쪽부터 얼음 탑, 얼음 미끄럼틀, 강변 석조 건물, 유리 상자 안의 금관. 모두 새로 그린 모양이다.')
rng = random.Random(41)
arch = lambda cx, w, z0, z1, k=6: [[cx - w / 2, z0], [cx + w / 2, z0]] + arc(cx, z1, w / 2, 0, 180, k)

# ───────── 얼음 탑 (높이 12) ─────────
D.group('tower', (0, 0, 0))
A8 = math.pi / 8; ap = math.cos(A8)
TIER = [('blue', 2.75, 2.60, 0.0, 4.0, 6, 4), ('rose', 2.05, 1.95, 4.35, 7.0, 4, 3), ('gold', 1.45, 1.36, 7.3, 9.2, 3, 2)]
COL = dict(blue='#7fc8f5', rose='#f29fc4', gold='#f7d27a')
for t, (c, r0, r1, z0, z1, rows, cols) in enumerate(TIER):
    p = D.part(f'it_core{t}', 'Ice core', COL[c], ICE, 'cut then "stacking"').note('얼음 벽돌을 쌓은 팔각 몸. 속에서 색 조명이 비친다.'); p.lathe([(r0, z0 - (0.4 if t == 0 else 0.05)), (r1, z1)], 8, start=A8); D.put(f'it_core{t}')
    for v in (0, 1):
        q = D.part(f'it_block{t}{v}', 'Ice bricks', COL[c], ICE, 'saw').note('한 면의 얼음 벽돌. 줄마다 어긋나게 쌓았다.'); h = (z1 - z0) / rows; R = lambda z: lerp(r0, r1, (z - z0) / (z1 - z0))
        for i in range(rows):
            zb, zt = z0 + h * i + 0.03, z0 + h * (i + 1) - 0.03; W_ = R(zb) * math.sin(A8) - 0.03; sh = 0.5 if (i + v) % 2 else 0.0; xs = sorted(set([-1.0] + [min(1.0, max(-1.0, -1 + 2 * (j + sh) / cols)) for j in range(cols + 1)] + [1.0]))
            for a, b in zip(xs, xs[1:]):
                if b - a < 0.05: continue
                if t == 0 and i < 4 and -0.62 < (a + b) / 2 < 0.62 and v == 0 : continue
                f = lambda x, z: [x * W_ * R(z) / R(zb), -R(z) * ap - 0.045, z]; plate(q, [f(a + 0.03, zb), f(b - 0.03, zb), f(b - 0.03, zt), f(a + 0.03, zt)], 0.05, 0.0)
    for i in range(8): D.turn(f'it_block{t}{0 if (i % 2 == 0) else 1}', (0, 0, 0), 45 * i)
    # 단 위의 처마와 성가퀴
    p = D.part(f'it_rim{t}', 'Ice cornice', '#dff2fb', ICE, 'cut').note('단 위의 맑은 얼음 처마.'); p.lathe([(r1 - 0.05, z1 - 0.05), (r1 + 0.28, z1 + 0.16), (r1 + 0.28, z1 + 0.34), (r1 - 0.2, z1 + 0.36)], 8, start=A8); D.put(f'it_rim{t}')
    m = D.part(f'it_merlon{t}', 'Ice battlement', '#eaf7fd', ICE, 'saw').note('처마 위에 늘어선 얼음 덩이.'); w = 0.17 - 0.02 * t; y0 = -(r1 + 0.26) * ap
    for x in ((-0.62, 0.0, 0.62) if t < 2 else (-0.4, 0.4)): x *= (r1 + 0.28) * math.sin(A8); m.box(x - w, x + w, y0, y0 + 0.2, z1 + 0.32, z1 + 0.62)
    for i in range(8): D.turn(f'it_merlon{t}', (0, 0, 0), 45 * i)
p = D.part('it_arch', 'Glowing arch', '#fff0c4', ICE, 'carve').note('아래층의 아치 문: 안에서 노란 빛이 난다.'); y = -2.75 * ap - 0.05
p.prism(arch(0, 1.05, 0.0, 1.9), 'xz', -y - 0.03, 0.05)
q = D.part('it_archrim', 'Arch ice stones', '#dff2fb', ICE, 'carve').note('아치를 두른 맑은 얼음 테.'); o = arch(0, 1.45, 0.0, 1.9); i_ = arch(0, 1.05, 0.0, 1.9); q.prism(o[1:] + [o[0]] + [i_[0]] + list(reversed(i_[1:])), 'xz', -y - 0.02, 0.18)
for u in ('it_arch', 'it_archrim'): four(D, u)
p = D.part('it_window', 'Glowing windows', '#fff0c4', ICE, 'carve').note('위층의 작은 아치 창.'); y = -2.03 * ap - 0.115; p.prism(arch(0, 0.46, 5.0, 5.95, 5), 'xz', -y, 0.03); four(D, 'it_window')
q = D.part('it_winrim', 'Window ice rim', '#eaf7fd', ICE, 'carve').note('창을 두른 얼음 테.'); o = arch(0, 0.68, 4.9, 5.95, 5); i_ = arch(0, 0.46, 4.9, 5.95, 5); q.prism(o[1:] + [o[0]] + [i_[0]] + list(reversed(i_[1:])), 'xz', -y - 0.06, 0.15); four(D, 'it_winrim')
p = D.part('it_roof', 'Ice spire', '#a8e6dc', ICE, 'carve').note('꼭대기의 뾰족한 얼음 지붕.'); p.lathe([(1.30, 9.5), (1.42, 9.62), (0.62, 10.6), (0.06, 11.7)], 8, start=A8); D.put('it_roof')
q = D.part('it_star', 'Ice snowflake', '#fff4cf', ICE, 'carve').note('꼭대기의 눈꽃 별.')
star = [[(0.40 if i % 2 == 0 else 0.15) * math.sin(math.pi * i / 6), 11.75 + (0.40 if i % 2 == 0 else 0.15) * math.cos(math.pi * i / 6)] for i in range(12)]; q.prism(star, 'xz', -0.05, 0.10); D.put('it_star')
p = D.part('it_snow', 'Snow foot', '#f3f7fb', SNOW, '"falling"').note('발치에 쌓인 눈.'); p.lathe([(3.5, -0.3), (3.25, 0.12), (2.7, 0.26)], 12); D.put('it_snow')
p = D.part('it_buttress', 'Ice pillar', '#cfeafa', ICE, 'cut').note('모서리의 얼음 기둥과 뾰족한 끝.'); p.lathe([(0.24, -0.3), (0.20, 4.25)], 4, start=math.pi / 4); p.lathe([(0.27, 4.2), (0.27, 4.4), (0.02, 5.2)], 4, start=math.pi / 4)
for i in range(4): a = math.pi / 4 + math.pi / 2 * i + 0; D.turn('it_buttress', (2.95 * math.cos(a) * 1.0, 2.95 * math.sin(a), 0), 45)

# ───────── 얼음 미끄럼틀 (미끄럼은 -Y로 내려간다: glTF +Z) ─────────
D.group('slide', (12, 0, 0))
SY = [(5.6, 4.0), (4.9, 3.92), (3.6, 3.42), (1.0, 2.36), (-1.8, 1.22), (-4.4, 0.42), (-6.4, 0.16), (-8.4, 0.12)]   # y자리, 바닥 높이
W = 1.0
p = D.part('sl_bed', 'Ice slide', '#9fd6f2', ICE, 'cut then "polishing"').note('반들반들한 얼음 미끄럼길. 둘이 나란히 앉아 내려온다.')
p.prism([[y, z] for y, z in SY] + [[-8.4, -0.4], [5.6, -0.4]], 'yz', -W, 2 * W); D.put('sl_bed')
p = D.part('sl_wall', 'Ice side wall', '#d8effa', ICE, 'cut then "stacking"').note('미끄럼길 옆 얼음 턱.')
for s in (-1, 1): p.prism([[y, z + 0.42] for y, z in SY] + [[-8.4, -0.4], [5.6, -0.4]], 'yz', s * W if s > 0 else -W - 0.26, 0.26)
D.put('sl_wall')
p = D.part('sl_light', 'Light line', '#6fd0ff', GLASS, 'bend').note('턱 안에 묻힌 푸른 빛 줄.')
for s in (-1, 1): p.sweep([[s * (W + 0.13), y, z + 0.43] for y, z in SY], [[-0.05, -0.02], [0.05, -0.02], [0.05, 0.03], [-0.05, 0.03]])
D.put('sl_light')
p = D.part('sl_seam', 'Ice block faces', '#b7e0f4', ICE, 'saw').note('옆면에 보이는 얼음 벽돌.')
def top_at(y):
    for (a, za), (b, zb) in zip(SY, SY[1:]):
        if b <= y <= a: return lerp(za, zb, (a - y) / (a - b))
    return 0
for i in range(20):
    y0 = 5.55 - 0.70 * i; y1 = y0 - 0.66
    for j in range(8):
        zb = 0.02 + 0.50 * j; zt = zb + 0.46; sh = 0.35 if j % 2 else 0
        a, b = y0 - sh, y1 - sh
        if b < -8.3 or zt > min(top_at(max(-8.4, b)), top_at(max(-8.4, a))) + 0.30: continue
        for s in (-1, 1): X = s * (W + 0.263); q4 = [[X, a, zb], [X, b, zb], [X, b, zt], [X, a, zt]]; plate(p, q4 if s < 0 else list(reversed(q4)), 0.012, 0.0)
D.put('sl_seam')
p = D.part('sl_tower', 'Top platform', '#a9d8f0', ICE, 'cut then "stacking"').note('높이 4 m의 출발 단.'); p.box(-1.26, 1.26, 5.5, 7.6, -0.4, 4.0); D.put('sl_tower')
p = D.part('sl_step', 'Ice stairs', '#cfeaf8', ICE, 'cut').note('뒤에서 오르는 얼음 계단 열네 단.')
K = 14; prof = [[7.5, -0.4]]
pts_s = [[7.55, 4.0]]
for i in range(K): yb = 7.6 + 0.34 * i; pts_s += [[yb + 0.0, 4.0 - 4.0 * i / K], [yb + 0.34, 4.0 - 4.0 * i / K]] if False else [[yb, 4.0 - 4.0 * (i + 1) / K + (4.0 / K)], [yb, 4.0 - 4.0 * (i + 1) / K]]
outline = [[7.5, -0.4], [7.5, 4.0 - 4.0 / K]]
for i in range(1, K): outline += [[7.6 + 0.34 * i, 4.0 - 4.0 * i / K], [7.6 + 0.34 * i, 4.0 - 4.0 * (i + 1) / K]]
outline[-1] = [7.6 + 0.34 * (K - 1), 0.0]; outline += [[7.6 + 0.34 * (K - 1), -0.4]]
p.prism(outline, 'yz', -1.0, 2.0); D.put('sl_step')
p = D.part('sl_steprail', 'Stair walls', '#d8effa', ICE, 'cut').note('계단 옆 얼음 난간.')
for s in (-1, 1): p.prism([[7.5, -0.4], [7.5, 4.75], [7.7, 4.75], [12.2, 0.62], [12.2, -0.4]], 'yz', 1.0 if s > 0 else -1.24, 0.24)
D.put('sl_steprail')
p = D.part('sl_rail', 'Platform parapet', '#d8effa', ICE, 'cut').note('출발 단 옆의 낮은 얼음 벽.')
for s in (-1, 1): p.box(s * 1.13 - 0.13, s * 1.13 + 0.13, 5.5, 7.65, 3.95, 4.75)
D.put('sl_rail')
p = D.part('sl_gate', 'Ice arch gate', '#d9b6ee', ICE, 'carve').note('출발 자리의 보랏빛 얼음 아치.'); o = arch(0, 2.55, 3.9, 6.05, 8); i_ = arch(0, 1.95, 3.9, 6.05, 8); p.prism(o[1:] + [o[0]] + [i_[0]] + list(reversed(i_[1:])), 'xz', -5.95, 0.42); D.put('sl_gate')
q = D.part('sl_gatestar', 'Gate star', '#fff0b8', ICE, 'carve').note('아치 위의 노란 얼음 별.'); q.prism([[(0.34 if i % 2 == 0 else 0.14) * math.sin(math.pi * i / 5), 7.62 + (0.34 if i % 2 == 0 else 0.14) * math.cos(math.pi * i / 5)] for i in range(10)], 'xz', -5.80, 0.12); D.put('sl_gatestar')
def bed(y): return top_at(y)
for c, h, y in (('rose', '#f29fc4', 3.0), ('gold', '#f7d27a', 0.0), ('mint', '#8fe3cd', -3.0)):
    p = D.part(f'sl_hoop_{c}', 'Lit ice arch over the slide', h, ICE, 'carve').note('미끄럼길을 건너는 색 얼음 아치. 앉은 사람 머리 위로 넉넉하다.'); zc = bed(y) + 1.15
    o = [[1.62, -0.35], [1.62, zc]] + arc(0, zc, 1.62, 0, 180, 9)[1:] + [[-1.62, -0.35]]; i_ = [[1.30, -0.35], [1.30, zc]] + arc(0, zc, 1.30, 0, 180, 9)[1:] + [[-1.30, -0.35]]; p.prism(o + list(reversed(i_)), 'xz', -y - 0.16, 0.32); D.put(f'sl_hoop_{c}')
    q = D.part(f'sl_key_{c}', 'Snowflake key', '#fff4cf', ICE, 'carve').note('아치 꼭대기의 작은 얼음 별.'); q.prism([[(0.26 if i % 2 == 0 else 0.11) * math.sin(math.pi * i / 5), zc + 1.72 + (0.26 if i % 2 == 0 else 0.11) * math.cos(math.pi * i / 5)] for i in range(10)], 'xz', -y - 0.05, 0.10); D.put(f'sl_key_{c}')
p = D.part('sl_lamp', 'Ice lantern', '#ffd58a', ICE, 'carve').note('끝자리 양옆의 얼음 등.'); p.lathe([(0.20, 0), (0.17, 0.52)], 6); q = D.part('sl_lampcap', 'Lantern snow cap', '#f3f7fb', SNOW, '"falling"').note('등 위의 눈.'); q.lathe([(0.22, 0.51), (0.18, 0.62), (0.03, 0.68)], 6)
for x in (-1.65, 1.65):
    for y in (-8.0, -5.4):
        for u in ('sl_lamp', 'sl_lampcap'): D.put(u, (x, y, 0))
p = D.part('sl_snow', 'Snow banks', '#f3f7fb', SNOW, '"falling"').note('양옆과 도착 자리의 눈.')
for x, y, rx, ry in ((-1.9, -2.0, 0.85, 3.0), (1.9, -1.0, 0.8, 3.4), (-1.85, 4.4, 0.7, 1.9), (1.9, 5.0, 0.75, 2.0)):
    a, b, c = p.id('low'), p.id('mid'), p.id('high')
    for nm, k, z in ((a, 1.0, -0.2), (b, 0.80, 0.26), (c, 0.30, 0.44)): p.lines.append(f'  sketch {nm} on xy({n(z)}) {{ outline = polygon({pts(ngon(rx * k, 9, x, x, y, ry * k))}) }}')
    p.lines.append(f'  {p.id("bank")} = loft([{a}, {b}])\n  {p.id("bank")} = loft([{b}, {c}])')
D.put('sl_snow')

# ───────── 강변 석조 건물 (14x8x14) ─────────
D.group('bund', (30, 0, 0))
X, YF, YB = 6.7, -3.7, 3.7; F1, F2, TOP = 3.4, 6.4, 9.6
p = D.part('bd_body', 'Stone body', '#c9bba2', STONE, 'carve then "stacking"').note('따뜻한 빛의 석재 몸체. 가운데가 조금 나온다.')
p.box(-X, X, YF, YB, -0.5, TOP); p.box(-2.3, 2.3, YF - 0.35, YF + 0.2, -0.5, TOP); p.box(-2.1, 2.1, -3.3, 0.9, TOP - 0.1, 11.6); D.put('bd_body')
p = D.part('bd_rustic', 'Rusticated ground floor', '#b7a88f', STONE, 'carve').note('아래층의 거친 줄눈 돌.')
for i in range(6):
    z = 0.35 + 0.50 * i
    p.box(-X - 0.06, X + 0.06, YF - 0.06, YB + 0.06, z, z + 0.42)
p.box(-X - 0.10, X + 0.10, YF - 0.10, YB + 0.10, -0.5, 0.32); D.put('bd_rustic')
p = D.part('bd_cornice', 'Cornices', '#ddd1ba', STONE, 'carve').note('층 사이 띠와 처마 돌림띠, 난간 받침.')
for z, h, d in ((F1 - 0.02, 0.16, 0.16), (F1 + 0.14, 0.10, 0.26), (F2 + 0.02, 0.14, 0.12), (TOP - 0.15, 0.22, 0.22), (TOP + 0.05, 0.16, 0.40)):
    p.box(-X - d, X + d, YF - d, YB + d, z, z + h); p.box(-2.3 - d, 2.3 + d, YF - 0.35 - d, YF, z, z + h)
D.put('bd_cornice')
p = D.part('bd_parapet', 'Roof parapet', '#d3c6ae', STONE, 'carve').note('지붕 난간: 기둥 사이 낮은 벽.'); p.box(-X - 0.1, -2.3, YF - 0.1, YF + 0.12, TOP + 0.2, TOP + 0.72); p.box(2.3, X + 0.1, YF - 0.1, YF + 0.12, TOP + 0.2, TOP + 0.72)
for s in (-1, 1): p.box(min(s * (X + 0.1), s * (X - 0.12)), max(s * (X + 0.1), s * (X - 0.12)), YF, YB + 0.1, TOP + 0.2, TOP + 0.72); [p.box(s * x - 0.2, s * x + 0.2, YF - 0.18, YF + 0.2, TOP + 0.2, TOP + 0.95) for x in (X - 0.08, 4.5, 2.5)]
D.put('bd_parapet')
p = D.part('bd_urn', 'Stone urn', '#ddd1ba', STONE, 'carve').note('난간 위의 돌 항아리.'); p.lathe([(0.10, 0), (0.08, 0.12), (0.20, 0.38), (0.14, 0.50), (0.03, 0.66)], 7)
for s in (-1, 1):
    for x in (X - 0.08, 4.5): D.put('bd_urn', (s * x, YF, TOP + 0.95))
# 창: 아치창(아래층), 네모창(위 두 층)
p = D.part('bd_archglow', 'Lit arches', '#ffd08a', GLASS, 'cut').note('아래층 아치창의 불빛.'); q = D.part('bd_archrim', 'Arch surrounds', '#ddd1ba', STONE, 'carve').note('아치 테와 쐐기돌.')
for cx, w, y in ((-5.4, 1.15, YF - 0.06), (-3.6, 1.15, YF - 0.06), (3.6, 1.15, YF - 0.06), (5.4, 1.15, YF - 0.06), (0, 1.5, YF - 0.41)):
    p.prism(arch(cx, w, 0.55 if cx else 0.05, 2.1, 6), 'xz', -y, 0.02); o = arch(cx, w + 0.34, 0.55 if cx else 0.05, 2.1, 6); i_ = arch(cx, w, 0.55 if cx else 0.05, 2.1, 6); q.prism(o[1:] + [o[0]] + [i_[0]] + list(reversed(i_[1:])), 'xz', -y, 0.10); q.prism([[cx - 0.12, 2.1 + w / 2 - 0.05], [cx + 0.12, 2.1 + w / 2 - 0.05], [cx + 0.17, 2.1 + w / 2 + 0.36], [cx - 0.17, 2.1 + w / 2 + 0.36]], 'xz', -y, 0.17)
D.put('bd_archglow'); D.put('bd_archrim')
p = D.part('bd_archbar', 'Arch window bars', '#5b4a3a').note('아래층 아치창의 살.')
for cx in (-5.4, -3.6, 3.6, 5.4): p.box(cx - 0.025, cx + 0.025, YF - 0.105, YF - 0.08, 0.55, 2.66); [p.box(cx - 0.57, cx + 0.57, YF - 0.105, YF - 0.08, z - 0.025, z + 0.025) for z in (1.3, 2.08)]
D.put('bd_archbar')
p = D.part('bd_glow', 'Lit window', '#ffd08a', GLASS, 'cut').note('불 켜진 창.'); p.box(-0.38, 0.38, -0.02, 0.0, 0, 1.75)
q = D.part('bd_dim', 'Dark window', '#3d4a55', GLASS, 'cut').note('꺼진 창.'); q.box(-0.38, 0.38, -0.02, 0.0, 0, 1.75)
r = D.part('bd_frame', 'Window surround', '#ddd1ba', STONE, 'carve').note('창 둘레 돌과 창살.'); r.box(-0.52, -0.38, -0.10, 0.0, -0.05, 1.85); r.box(0.38, 0.52, -0.10, 0.0, -0.05, 1.85); r.box(-0.60, 0.60, -0.17, 0.0, 1.80, 1.96); r.box(-0.58, 0.58, -0.17, 0.0, -0.18, -0.03)
m = D.part('bd_bar', 'Window bars', '#5b4a3a').note('나무 창살.'); m.box(-0.025, 0.025, -0.05, -0.02, 0, 1.75); m.box(-0.38, 0.38, -0.05, -0.02, 1.15, 1.20)
def window(x, y, z, deg=0, lit=True):
    for u in ('bd_glow' if lit else 'bd_dim', 'bd_frame', 'bd_bar'): D.turn(u, (x, y, z), deg)
for j, z in enumerate((3.95, 6.95)):
    for i, x in enumerate((-5.4, -3.6, 3.6, 5.4)): window(x, YF, z, 0, (i + j) % 4 != 1)
    window(0, YF - 0.35, z, 0, True)
    for s in (-1, 1):
        for i, y in enumerate((-2.2, 0, 2.2)): window(s * X, y, z, 90 * s, (i + j) % 3 != 2)
for s in (-1, 1):
    for y in (-2.2, 0, 2.2): window(s * (X + 0.06), y, 0.9, 90 * s, True)
# 가운데의 큰 기둥 넷과 박공
p = D.part('bd_col', 'Giant column', '#e2d7c1', STONE, 'turn').note('두 층을 잇는 큰 기둥: 받침과 머리가 있다.'); p.box(-0.27, 0.27, -0.27, 0.27, F1 + 0.24, F1 + 0.42); p.lathe([(0.22, F1 + 0.41), (0.19, TOP - 0.62)], 9); p.lathe([(0.20, TOP - 0.64), (0.30, TOP - 0.36)], 8); p.box(-0.29, 0.29, -0.29, 0.29, TOP - 0.37, TOP - 0.22)
for x in (-1.85, -0.85, 0.85, 1.85): D.put('bd_col', (x, YF - 0.62, 0))
p = D.part('bd_pediment', 'Portico', '#ddd1ba', STONE, 'carve').note('기둥을 받치는 발코니와 위의 세모 박공.'); p.box(-2.35, 2.35, YF - 1.0, YF - 0.3, F1 - 0.05, F1 + 0.24); p.box(-2.35, 2.35, YF - 0.98, YF - 0.3, TOP - 0.24, TOP + 0.12); p.prism([[-2.55, TOP + 0.10], [2.55, TOP + 0.10], [2.55, TOP + 0.24], [0, TOP + 1.25], [-2.55, TOP + 0.24]], 'xz', -YF + 0.3, 0.78); D.put('bd_pediment')
p = D.part('bd_tym', 'Pediment field', '#b7a88f', STONE, 'carve').note('박공 안쪽 면과 둥근 장식.'); p.prism([[-1.85, TOP + 0.27], [1.85, TOP + 0.27], [0, TOP + 1.0]], 'xz', -YF + 1.075, 0.02); p.prism(ngon(0.22, 8, 0, 0, TOP + 0.55), 'xz', -YF + 1.08, 0.07); D.put('bd_tym')
# 시계탑
p = D.part('bd_tower', 'Clock tower', '#d3c6ae', STONE, 'carve').note('가운데 시계탑.'); p.box(-1.35, 1.35, -2.8, -0.1, 11.55, 13.2); p.box(-1.55, 1.55, -3.0, 0.1, 11.5, 11.75); p.box(-1.58, 1.58, -3.03, 0.13, 13.1, 13.32); p.box(-2.25, 2.25, -3.45, 1.05, 11.35, 11.56); D.put('bd_tower')
p = D.part('bd_clock', 'Clock face', '#fff3d2', GLASS, 'cut').note('불 켜진 시계판: 숫자 없이 눈금만 있다.'); p.prism(ngon(0.62, 14, 0, 0, 12.45), 'xz', 2.81, 0.04); D.put('bd_clock')
q = D.part('bd_clockrim', 'Clock rim and hands', '#6f5a34', BRONZE, 'cast').note('시계 테와 바늘, 눈금.'); q.prism(ngon(0.72, 14, 0, 0, 12.45), 'xz', 2.80, 0.09, holes=f'polygon({pts(ngon(0.62, 14, 0, 0, 12.45))})')
for i in range(12): a = math.pi / 6 * i; c, s = math.sin(a), math.cos(a); q.prism([[0.46 * c - 0.02 * s, 12.45 + 0.46 * s + 0.02 * c], [0.46 * c + 0.02 * s, 12.45 + 0.46 * s - 0.02 * c], [0.56 * c + 0.02 * s, 12.45 + 0.56 * s - 0.02 * c], [0.56 * c - 0.02 * s, 12.45 + 0.56 * s + 0.02 * c]], 'xz', 2.85, 0.012)
for ang, L_, w_ in ((-10, 0.44, 0.022), (-55 + 30, 0.30, 0.03)): a = math.radians(ang); c, s = math.sin(a), math.cos(a); q.prism([[-w_ * s, 12.45 + w_ * c], [w_ * s, 12.45 - w_ * c], [L_ * c + w_ * 0.4 * s, 12.45 + L_ * s - w_ * 0.4 * c], [L_ * c - w_ * 0.4 * s, 12.45 + L_ * s + w_ * 0.4 * c]], 'xz', 2.862, 0.014)
D.put('bd_clockrim')
for a in (90, -90, 180): pass
p = D.part('bd_dome', 'Green copper dome', '#6f9f8c', '"Copper" (density: 8900 kg/m3)', 'form').note('푸르게 녹슨 구리 돔과 첨탑.'); p.lathe([(1.25, 13.30), (1.22, 13.6), (1.02, 14.05), (0.62, 14.42), (0.16, 14.60), (0.14, 14.95), (0.02, 15.9)], 12, at=(0, -1.45, 0)); D.put('bd_dome')
p = D.part('bd_door', 'Bronze doors', '#5b4028', BRONZE, 'cast').note('가운데 문의 청동 문살.'); p.box(-0.04, 0.04, YF - 0.48, YF - 0.43, 0.05, 2.8); [p.box(-0.75, 0.75, YF - 0.47, YF - 0.43, z, z + 0.07) for z in (0.05, 1.0, 2.07)]
for x in (-0.40, 0.40): p.box(x - 0.02, x + 0.02, YF - 0.46, YF - 0.43, 1.05, 2.1)
D.put('bd_door')
p = D.part('bd_step', 'Front steps', '#a99c86', STONE, 'carve').note('현관 앞 계단.'); [p.box(-1.7, 1.7, YF - 0.95 - 0.3 * (1 - i), YF - 0.3, -0.4, 0.10 + 0.10 * i) for i in range(2)]; D.put('bd_step')
p = D.part('bd_lamp', 'Door lamps', '#ffe0a0', GLASS, 'mold').note('현관 양옆의 등.'); p.lathe([(0.09, 2.15), (0.17, 2.35), (0.09, 2.55)], 7)
q = D.part('bd_lampiron', 'Lamp arms', '#3a3530', '"Cast iron" (density: 7200 kg/m3)', 'cast').note('등을 단 쇠.'); q.box(-0.02, 0.02, 0.0, 0.32, 2.08, 2.13); q.lathe([(0.11, 2.54), (0.02, 2.68)], 6); q.lathe([(0.05, 2.06), (0.10, 2.16)], 6)
for x in (-1.45, 1.45):
    for u in ('bd_lamp', 'bd_lampiron'): D.put(u, (x, YF - 0.68, 0))

# ───────── 유리 상자 안의 금관 (높이 1.7) ─────────
D.group('crown', (44, 0, 0))
p = D.part('cc_base', 'Dark pedestal', '#3a2c26').note('짙은 나무 받침대.'); p.box(-0.36, 0.36, -0.36, 0.36, -0.05, 0.08, chamfer=0.015); p.box(-0.30, 0.30, -0.30, 0.30, 0.07, 0.80); p.box(-0.35, 0.35, -0.35, 0.35, 0.79, 0.88, chamfer=0.015); D.put('cc_base')
p = D.part('cc_panel', 'Pedestal panels', '#54403a').note('받침대의 도드라진 판.'); p.box(-0.21, 0.21, -0.312, -0.30, 0.17, 0.70); four(D, 'cc_panel')
p = D.part('cc_frame', 'Brass case frame', '#c8a052', '"Brass" (density: 8500 kg/m3)', 'saw then braze').note('유리 상자의 놋쇠 테. 유리는 비워 두었으니 게임에서 얇게 그려도 된다.')
for x in (-0.315, 0.315):
    for y in (-0.315, 0.315): p.box(x - 0.011, x + 0.011, y - 0.011, y + 0.011, 0.875, 1.70)
D.put('cc_frame')
q = D.part('cc_edge', 'Brass edges', '#c8a052', '"Brass" (density: 8500 kg/m3)', 'saw then braze').note('상자 위아래의 놋쇠 테.')
for z in (0.878, 1.678): q.box(-0.326, 0.326, -0.326, -0.304, z, z + 0.022)
four(D, 'cc_edge')
p = D.part('cc_light', 'Case light', '#fff0cc', GLASS, 'mold').note('상자 천장의 빛 띠.'); p.prism('rect(600 mm, 600 mm)', 'xy', 1.680, 0.012, holes='rect(500 mm, 500 mm)'); D.put('cc_light')
p = D.part('cc_cushion', 'Velvet cushion', '#7a2036', CLOTH, 'sew').note('붉은 벨벳 받침.'); p.lathe([(0.245, 0.88), (0.265, 0.91), (0.245, 0.945), (0.17, 0.955)], 14); D.put('cc_cushion')
def ring_band(name, title, color, r0, r1, z0, z1, k=18, t=0.006, mat=GOLD):
    p = D.part(name, title, color, mat, 'cut then "hammering"'); a, b, c, d = p.id('low'), p.id('high'), p.id('ilow'), p.id('ihigh')
    for nm, r, z in ((a, r0, z0), (b, r1, z1), (c, r0 - t, z0 - 0.001), (d, r1 - t, z1 + 0.001)): p.lines.append(f'  sketch {nm} on xy({n(z)}) {{ outline = polygon({pts(ngon(r, k))}) }}')
    p.lines.append(f'  {p.id("ring")} = loft([{a}, {b}])\n  {p.id("hollow")} = cut(loft: [{c}, {d}])'); return p
CZ = 0.965; RB = 0.165
ring_band('cr_band', 'Gold band', '#e8b440', RB, RB + 0.008, CZ, CZ + 0.055).note('금관의 둥근 띠.'); D.put('cr_band')
ring_band('cr_trim', 'Band edges', '#f4cd6a', RB + 0.004, RB + 0.004, CZ - 0.002, CZ + 0.006, 18, 0.012); ring_band('cr_trim2', 'Band edges', '#f4cd6a', RB + 0.012, RB + 0.012, CZ + 0.048, CZ + 0.057, 18, 0.012); D.put('cr_trim'); D.put('cr_trim2')
def spray(name, title, h, arms, lean, tip='leaf'):
    """세움 장식: 줄기에서 가지가 굽어 오르고 끝마다 둥근 잎이 달린다. 원점은 띠에 붙는 자리, 앞이 -Y."""
    p = D.part(name, title, '#ecba46', GOLD, 'cut then "hammering"').note('나뭇가지 모양 세움 장식: 가지가 굽어 오르고 끝에 잎이 있다.')
    st = lambda t: [lean * t * t * h, 0.0, h * t]; shapes = []
    p.prism(f'stroke({pts([[st(i / 5)[0], st(i / 5)[2]] for i in range(6)])}, width: 13 mm)', 'xz', -0.002, 0.004)
    def leaf_(x, z, a, s): c, k = math.cos(a), math.sin(a); return [[x + c * u - k * v, z + k * u + c * v] for u, v in ((0, 0), (0.45 * s, 0.32 * s), (1.0 * s, 0), (0.45 * s, -0.32 * s))]
    q = D.part(name + '_leaf', title + ' leaves', '#f6d06c', GOLD, 'cut then "hammering"').note('가지 끝의 금 잎.')
    e = st(1); q.prism(leaf_(e[0], e[2] - 0.004, math.pi / 2 - lean * 0.8, 0.045), 'xz', 0.0, 0.004)
    for t, len_, side in arms:
        b = st(t); x1, z1 = b[0] + side * len_ * 0.72, b[2] + len_ * 0.28; x2, z2 = b[0] + side * len_, b[2] + len_ * 0.95
        p.prism(f'stroke({pts([[b[0], b[2]], [x1, z1], [x2, z2]])}, width: 10 mm)', 'xz', -0.0015, 0.0035); q.prism(leaf_(x2, z2 - 0.003, math.pi / 2 + side * -0.15, 0.036), 'xz', 0.0, 0.004)
    return name, name + '_leaf'
front_ = spray('cr_tree', 'Main branch', 0.315, ((0.24, 0.056, 1), (0.24, 0.056, -1), (0.48, 0.050, 1), (0.48, 0.050, -1), (0.72, 0.038, 1), (0.72, 0.038, -1)), 0.0)
side_ = spray('cr_side', 'Side branch', 0.26, ((0.28, 0.050, 1), (0.40, 0.046, -1), (0.62, 0.042, 1), (0.74, 0.034, -1)), 0.22)
back_ = spray('cr_back', 'Curved rear branch', 0.33, ((0.45, 0.060, 1), (0.68, 0.052, 1), (0.85, 0.036, -1)), 0.40)
def stand(names, deg, mirror='none', out=0.004):
    a = math.radians(deg); at = ((RB + out) * math.sin(a), -(RB + out) * math.cos(a), CZ + 0.02)
    for u in names: D.put(u, at, (0.06 * math.sin(a), -0.06 * math.cos(a), 0.998), (math.cos(a), math.sin(a), 0.0), mirror)
def tilt(names, deg, mirror='none'):
    a = math.radians(deg); z = norm([0.07 * math.sin(a), -0.07 * math.cos(a), 1]); x = (math.cos(a), math.sin(a), 0); at = ((RB + 0.010) * math.sin(a), -(RB + 0.010) * math.cos(a), CZ + 0.02)
    for u in names: D.put(u, at, z, x, mirror)
tilt(front_, 0); tilt(front_, 52); tilt(front_, -52); tilt(side_, 104); tilt(side_, -104, 'yz'); tilt(back_, 150); tilt(back_, -150, 'yz')
# 달개(금 원판)와 옥 드리개
p = D.part('cr_disc', 'Gold spangle', '#ffdf86', GOLD, 'cut then "hammering"').note('흔들리는 작은 금 원판.'); p.prism(ngon(0.0095, 7), 'xz', 0.0, 0.002)
def on_tree(deg, spots, mir=1):
    a = math.radians(deg)
    for x, z in spots:
        x *= mir; out = RB + 0.018 + 0.07 * z; D.put('cr_disc', (out * math.sin(a) + x * math.cos(a), -out * math.cos(a) + x * math.sin(a), CZ + 0.02 + z), (0, 0, 1), (math.cos(a), math.sin(a), 0))
T_ = [(0, 0.06), (0, 0.125), (0, 0.19), (0, 0.255), (0.040, 0.100), (-0.040, 0.100), (0.037, 0.172), (-0.037, 0.172), (0.03, 0.245), (-0.03, 0.245)]
for d in (0, 52, -52): on_tree(d, T_)
for d, m_ in ((104, 1), (-104, -1)): on_tree(d, [(0.01, 0.06), (0.02, 0.14), (0.045, 0.095), (0.03, 0.20)], m_)
for i in range(20): a = 2 * math.pi * (i + 0.5) / 20; D.put('cr_disc', ((RB + 0.0095) * math.sin(a), -(RB + 0.0095) * math.cos(a), CZ + 0.028), (0, 0, 1), (math.cos(a), math.sin(a), 0))
p = D.part('cr_jade', 'Jade drop', '#4f9f76', JADE, 'carve then "polishing"').note('굽은 물방울 모양의 옥.')
for a, b, r0, r1 in (((0, 0), (0.004, -0.010), 0.0060, 0.0085), ((0.004, -0.010), (0.001, -0.022), 0.0085, 0.0065), ((0.001, -0.022), (-0.008, -0.029), 0.0065, 0.0025)):
    z_, x_ = aim([b[0] - a[0], 0, b[1] - a[1]], (0, 1, 0)); f0, s0, s1 = p.id('spot'), p.id('ring'), p.id('ring')
    p.lines.append(f'  frame {f0} = place(origin: {pt([a[0], 0, a[1]])}, z: {unit(z_)}, x: {unit(x_)})\n  sketch {s0} on {f0} {{ outline = polygon({pts(ngon(r0, 5))}) }}\n  frame {f0}b = place(origin: {pt([b[0], 0, b[1]])}, z: {unit(z_)}, x: {unit(x_)})\n  sketch {s1} on {f0}b {{ outline = polygon({pts(ngon(r1, 5))}) }}\n  {p.id("bead")} = loft([{s0}, {s1}])')
for deg, spots in ((0, ((0.056, 0.128), (-0.056, 0.128), (0.050, 0.195), (-0.050, 0.195))), (52, ((0.056, 0.128), (-0.056, 0.128))), (-52, ((0.056, 0.128), (-0.056, 0.128)))):
    a = math.radians(deg)
    for x, z in spots: out = RB + 0.022 + 0.07 * z; D.put('cr_jade', (out * math.sin(a) + x * math.cos(a), -out * math.cos(a) + x * math.sin(a), CZ + 0.02 + z - 0.020), (0, 0, 1), (math.cos(a), math.sin(a), 0))
# 양옆으로 늘어뜨린 금 사슬과 옥
p = D.part('cr_chain', 'Gold pendant chain', '#ecba46', GOLD, 'forge').note('옆으로 늘어진 금 드리개: 작은 고리와 잎.')
for i in range(3): z = -0.012 - 0.028 * i; p.lathe([(0.0012, z), (0.0062, z - 0.010), (0.0012, z - 0.024)], 4)
for x in (-1, 1):
    for k_ in (0, 1): a = math.radians(x * (78 + 16 * k_)); at = ((RB + 0.014) * math.sin(a), -(RB + 0.014) * math.cos(a), CZ + 0.004); D.put('cr_chain', add(at, (0, 0, 0.045)), (0, 0, 1), (math.cos(a), math.sin(a), 0)); D.put('cr_jade', add(at, (0, 0, -0.072 + 0.0)), (0, 0, 1), (math.cos(a), math.sin(a), 0)) if False else D.put('cr_jade', add(at, (0.012 * math.sin(a), -0.012 * math.cos(a), -0.050 + 0.045)), (0, 0, 1), (math.cos(a), math.sin(a), 0))
D.save()
