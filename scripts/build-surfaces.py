"""표면 질감 묶음을 만든다. 한 층은 512 x 512이고 R, G는 노멀, B는 밝기(0.5가 기본)이다.
사용법: python3 scripts/build-surfaces.py <decode-ktx2로 푼 폴더> <출력 webp>"""
import sys
import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
N = 512
rng = np.random.default_rng(2027)

def noise(beta, lo=1, hi=256, seed=None, ax=1.0, ay=1.0):
    """반복해도 이음새가 없는 잡음. beta가 클수록 부드럽다."""
    r = rng if seed is None else np.random.default_rng(seed)
    f = np.fft.fftfreq(N) * N
    kx, ky = np.meshgrid(f, f)
    k = np.sqrt((kx * ax) ** 2 + (ky * ay) ** 2)
    amp = np.where((k >= lo) & (k <= hi), 1 / np.maximum(k, 1) ** beta, 0)
    v = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * amp).real
    v = (v - v.mean()) / v.std()
    return v

def height_to_layer(h, lum, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.stack([-dx, dy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lum = np.clip(lum, 0.12, 0.95)
    return np.dstack([(n[..., 0] * 0.5 + 0.5) * 255, (n[..., 1] * 0.5 + 0.5) * 255, lum * 255])

def photo(name, contrast=1.0, normal=1.0):
    c = np.asarray(Image.open(f'{SRC}/{name}-color.png').convert('RGB').resize((N, N), Image.LANCZOS), float) / 255
    n = np.asarray(Image.open(f'{SRC}/{name}-normal.png').convert('RGB').resize((N, N), Image.LANCZOS), float) / 255
    y = (c ** 2.2) @ [0.2126, 0.7152, 0.0722]
    lum = np.clip(0.5 * (y / y.mean()) ** contrast, 0.08, 0.97)
    xy = (n[..., :2] - 0.5) * normal + 0.5
    return np.dstack([xy * 255, lum * 255])

def worley(count, seed):
    r = np.random.default_rng(seed)
    p = r.random((count, 2)) * N
    y, x = np.mgrid[0:N, 0:N]
    d1 = np.full((N, N), 1e9); d2 = d1.copy()
    for px, py in p:
        dx = np.abs(x - px); dx = np.minimum(dx, N - dx)
        dy = np.abs(y - py); dy = np.minimum(dy, N - dy)
        d = np.hypot(dx, dy)
        d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    return d1, d2

layers = []
y, x = np.mgrid[0:N, 0:N] / N
# 0 모래: 바람이 만든 잔물결과 알갱이
warp = noise(1.8, 1, 8) * 0.018
ripple = np.sin((y * 13 + warp * 13 * 2 + noise(2.2, 1, 5) * 0.12) * 2 * np.pi)
sand = ripple * 0.55 + noise(1.0, 4, 60) * 0.25
grain = noise(0.1, 60, 256)
layers.append(height_to_layer(sand * 0.6 + grain * 0.13, 0.5 + 0.03 * ripple + 0.05 * grain, 0.9))
# 1 마른 풀과 흙
blades = np.zeros((N, N))
r = np.random.default_rng(5)
canvas = Image.new('L', (N * 3, N * 3), 60)
from PIL import ImageDraw
d = ImageDraw.Draw(canvas)
for _ in range(5200):
    bx, by = r.random(2) * N; a = r.normal(0.4, 0.9); l = r.uniform(10, 34); v = int(r.uniform(70, 235))
    for ox in range(3):
        for oy in range(3):
            d.line([bx + ox * N, by + oy * N, bx + ox * N + np.cos(a) * l, by + oy * N + np.sin(a) * l], fill=v, width=1 if r.random() < .6 else 2)
blades = np.asarray(canvas.crop((N, N, 2 * N, 2 * N)), float) / 255
layers.append(height_to_layer(blades * 2.2 + noise(1.2, 8, 60) * 0.3, 0.3 + 0.36 * blades, 1.0))
# 2 바위: 결이 있는 절벽
d1, d2 = worley(46, 9)
crack = np.clip((d2 - d1) / 9, 0, 1)
strata = noise(1.35, 2, 120, ax=0.35, ay=1.0)
rock = strata * 0.9 + noise(1.2, 2, 200) * 0.7 + crack * 1.1
layers.append(height_to_layer(rock * 2.0, 0.42 + 0.075 * strata + 0.05 * noise(0.9, 4, 200) + 0.12 * (crack - 0.6), 0.85))
# 3 눈
layers.append(photo('snow', 1.0, 1.0))
# 4 아스팔트
ag = noise(0.0, 90, 256); chips = (noise(0.2, 50, 170) > 1.5).astype(float)
layers.append(height_to_layer(ag * 0.5 + chips * 0.8, 0.46 + 0.05 * ag + 0.13 * chips + 0.02 * noise(1.0, 10, 60), 0.55))
# 5 나무 판재, 6 돌담, 7 회벽, 8 지붕널, 9 천, 10 금속
layers.append(photo('wood', 1.0, 1.2))
layers.append(photo('stone', 1.0, 1.0))
layers.append(photo('plaster', 1.0, 1.0))
layers.append(photo('shingle', 0.85, 1.0))
layers.append(photo('fabric', 1.2, 1.6))
layers.append(photo('metal', 0.8, 1.0))
# 11 콘크리트
pits = (noise(0.6, 30, 200) < -2.1).astype(float)
layers.append(height_to_layer(noise(1.4, 2, 200) * 0.6 - pits * 1.2, 0.5 + 0.03 * noise(1.2, 5, 60) + 0.02 * noise(0.2, 60, 256) - 0.12 * pits, 0.6))
# 12 소나무 껍질
b1, b2 = worley(150, 21)
plates = np.clip((b2 - b1) / 8, 0, 1)
layers.append(height_to_layer(plates * 2.4 + noise(1.1, 4, 160, ax=1.0, ay=0.4) * 0.6, 0.26 + 0.28 * plates + 0.05 * noise(0.8, 4, 200), 1.0))

sheet = np.concatenate(layers, 0).clip(0, 255).astype(np.uint8)
Image.fromarray(sheet).save(OUT, quality=86, method=6)
Image.fromarray(np.concatenate([l[::2, ::2] for l in layers], 1).clip(0, 255).astype(np.uint8)).save('/tmp/surfaces.png')
Image.fromarray(np.concatenate([np.repeat(l[::2, ::2, 2:3], 3, 2) for l in layers], 1).clip(0, 255).astype(np.uint8)).save('/tmp/surfaces-l.png')
print(len(layers), 'layers')
