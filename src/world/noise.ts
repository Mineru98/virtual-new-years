import { DataTexture, LinearFilter, LinearMipmapLinearFilter, RepeatWrapping, RGBAFormat, SRGBColorSpace, UnsignedByteType } from 'three';

/** 같은 씨앗이면 두 기기에서 같은 값이 나오는 난수 */
export function seeded(seed: number): () => number {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = state;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const TABLE = 256;
const table = new Float32Array(TABLE * TABLE);
{
  const random = seeded(20270101);
  for (let i = 0; i < table.length; i++) table[i] = random();
}

export const clamp = (v: number, lo: number, hi: number): number => (v < lo ? lo : v > hi ? hi : v);
export const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;
export const smoothstep = (a: number, b: number, v: number): number => {
  const t = clamp((v - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
};
export const bump = (v: number, center: number, width: number): number => Math.exp(-(((v - center) / width) ** 2));

/** 0에서 1 사이의 부드러운 잡음 */
export function valueNoise(x: number, y: number): number {
  const ix = Math.floor(x);
  const iy = Math.floor(y);
  const fx = x - ix;
  const fy = y - iy;
  const u = fx * fx * (3 - 2 * fx);
  const v = fy * fy * (3 - 2 * fy);
  const x0 = ix & 255;
  const x1 = (ix + 1) & 255;
  const y0 = (iy & 255) << 8;
  const y1 = ((iy + 1) & 255) << 8;
  const top = table[y0 + x0] + (table[y0 + x1] - table[y0 + x0]) * u;
  const bottom = table[y1 + x0] + (table[y1 + x1] - table[y1 + x0]) * u;
  return top + (bottom - top) * v;
}

export function fbm(x: number, y: number, octaves = 4): number {
  let sum = 0;
  let gain = 0.5;
  let total = 0;
  for (let i = 0; i < octaves; i++) {
    sum += valueNoise(x, y) * gain;
    total += gain;
    gain *= 0.5;
    x = x * 2.03 + 17.3;
    y = y * 2.03 + 9.1;
  }
  return sum / total;
}

/** 이음새 없이 반복되는 잡음 텍스처. R과 G는 구름과 큰 얼룩, B는 잔무늬, A는 알갱이이다. */
export function createNoiseTexture(size = 256): DataTexture {
  const data = new Uint8Array(size * size * 4);
  const random = seeded(77);
  const layer = (cells: number): Float32Array => {
    const grid = new Float32Array(cells * cells);
    for (let i = 0; i < grid.length; i++) grid[i] = random();
    return grid;
  };
  const sample = (grid: Float32Array, cells: number, u: number, v: number): number => {
    const x = u * cells;
    const y = v * cells;
    const ix = Math.floor(x);
    const iy = Math.floor(y);
    const fx = x - ix;
    const fy = y - iy;
    const sx = fx * fx * (3 - 2 * fx);
    const sy = fy * fy * (3 - 2 * fy);
    const at = (a: number, b: number) => grid[(b % cells) * cells + (a % cells)];
    return lerp(lerp(at(ix, iy), at(ix + 1, iy), sx), lerp(at(ix, iy + 1), at(ix + 1, iy + 1), sx), sy);
  };
  const cellCounts = [4, 8, 16, 32, 64, 128];
  const first = cellCounts.map(layer);
  const second = cellCounts.map(layer);
  const pile = (grids: Float32Array[], from: number, to: number, u: number, v: number): number => {
    let sum = 0;
    let gain = 0.5;
    let total = 0;
    for (let i = from; i <= to; i++) {
      sum += sample(grids[i], cellCounts[i], u, v) * gain;
      total += gain;
      gain *= 0.55;
    }
    return sum / total;
  };
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const u = x / size;
      const v = y / size;
      const at = (y * size + x) * 4;
      const ridge = 1 - Math.abs(pile(second, 0, 4, u, v) * 2 - 1);
      data[at] = clamp((pile(first, 0, 5, u, v) - 0.5) * 1.7 + 0.5, 0, 1) * 255;
      data[at + 1] = clamp((ridge - 0.55) * 1.9 + 0.35, 0, 1) * 255;
      data[at + 2] = clamp((pile(second, 3, 5, u, v) - 0.5) * 1.8 + 0.5, 0, 1) * 255;
      data[at + 3] = random() * 255;
    }
  }
  const texture = new DataTexture(data, size, size, RGBAFormat, UnsignedByteType);
  texture.wrapS = texture.wrapT = RepeatWrapping;
  texture.magFilter = LinearFilter;
  texture.minFilter = LinearMipmapLinearFilter;
  texture.generateMipmaps = true;
  texture.needsUpdate = true;
  return texture;
}

/** 투명한 곳의 색을 그림의 평균색으로 채운다. 그대로 두면 멀리서 볼 때 가장자리가 검게 보인다. */
export function solidEdges(canvas: HTMLCanvasElement): DataTexture {
  const context = canvas.getContext('2d') as CanvasRenderingContext2D;
  const { width, height } = canvas;
  const { data } = context.getImageData(0, 0, width, height);
  const half = 64;
  for (let by = 0; by < height; by += half) {
    for (let bx = 0; bx < width; bx += half) {
      const sum = [0, 0, 0, 1e-3];
      const each = (visit: (at: number) => void) => {
        for (let y = by; y < by + half; y++) for (let x = bx; x < bx + half; x++) visit((y * width + x) * 4);
      };
      each((at) => {
        const a = data[at + 3] / 255;
        for (let k = 0; k < 3; k++) sum[k] += data[at + k] * a;
        sum[3] += a;
      });
      if (sum[3] < 1) continue;
      each((at) => {
        const a = Math.min(1, data[at + 3] / 160);
        for (let k = 0; k < 3; k++) data[at + k] = data[at + k] * a + (sum[k] / sum[3]) * (1 - a);
      });
    }
  }
  // 그림은 위에서 아래로, 텍스처는 아래에서 위로 저장되므로 뒤집는다.
  const flipped = new Uint8Array(data.length);
  for (let y = 0; y < height; y++) flipped.set(data.subarray(y * width * 4, (y + 1) * width * 4), (height - 1 - y) * width * 4);
  const texture = new DataTexture(flipped, width, height, RGBAFormat, UnsignedByteType);
  texture.colorSpace = SRGBColorSpace;
  texture.magFilter = LinearFilter;
  texture.minFilter = LinearMipmapLinearFilter;
  texture.generateMipmaps = true;
  texture.anisotropy = 4;
  texture.needsUpdate = true;
  return texture;
}
