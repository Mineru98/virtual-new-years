import { CatmullRomCurve3, DataTexture, HalfFloatType, LinearFilter, RedFormat, RGBAFormat, UnsignedByteType, Vector3 } from 'three';
import { DataUtils } from 'three';
import { bump, clamp, fbm, lerp, smoothstep, valueNoise } from './noise';
import { capeRoad, clearings, coast, loopRoad, pads, spared } from './places';

export const CELL = 2;
export const WEST = -360;
export const NORTH = -352;
export const COLUMNS = 288;
export const ROWS = 352;
export const SEA_LEVEL = 0;

export const ROAD_HALF = 3.6;

/** 길과 평평한 자리를 만들기 전의 땅 모양 */
function wild(x: number, z: number): number {
  const wobble = (valueNoise(x / 23 + 40, z / 23) - 0.5) * 7;
  const d = coast(z) - x + wobble;
  if (d < 0) return Math.max(-9, d * 0.062 - 0.05 + (valueNoise(x / 9, z / 9) - 0.5) * 0.3);
  const cape = bump(z, -232, 46) * smoothstep(3, 24, d) * smoothstep(-40, 40, x);
  let h = 2.5 * (1 - Math.exp(-d / 17));
  h += 0.95 * bump(d, 37, 8) * (0.5 + valueNoise(x / 11, z / 17)) * (1 - cape);
  h += 1.3 * smoothstep(42, 110, d);
  const inland = smoothstep(120, 290, d + (fbm(x / 130, z / 130, 2) - 0.5) * 90);
  h += inland * (24 + 46 * (fbm(x / 118 + 3, z / 118 + 8, 4) - 0.24));
  // 북쪽과 남쪽 끝은 산으로 막는다.
  h += 46 * smoothstep(262, 346, Math.abs(z + 6)) * smoothstep(18, 90, d) * (0.55 + 0.9 * fbm(x / 70, z / 70, 3));
  h += 30 * smoothstep(-290, -352, x);
  h += cape * (9.5 + 5 * fbm(x / 26, z / 26, 3));
  h += (fbm(x / 17, z / 17, 3) - 0.5) * 1.5 * smoothstep(30, 80, d);
  return h;
}

export interface RoadLine {
  /** 중심선의 점. y는 길의 높이이다. */
  points: Vector3[];
  /** 진행 방향(수평 단위 벡터) */
  tangents: Vector3[];
  closed: boolean;
  length: number;
}

const STEP = 2;

function traceRoad(corners: [number, number][], closed: boolean): RoadLine {
  const curve = new CatmullRomCurve3(corners.map(([x, z]) => new Vector3(x, 0, z)), closed, 'centripetal');
  const length = curve.getLength();
  const count = Math.round(length / STEP);
  const points = curve.getSpacedPoints(count);
  if (closed) points.pop();
  // 높이는 앞뒤 구간의 평균을 여러 번 내서 완만하게 만든다.
  let heights = points.map(({ x, z }) => {
    let sum = 0;
    for (const [ox, oz] of [[0, 0], [5, 0], [-5, 0], [0, 5], [0, -5]]) sum += Math.max(1.7, wild(x + ox, z + oz));
    return sum / 5;
  });
  const n = heights.length;
  const at = (list: number[], i: number) => (closed ? list[(i + n) % n] : list[clamp(i, 0, n - 1)]);
  for (let pass = 0; pass < 90; pass++) heights = heights.map((h, i) => (closed || (i > 0 && i < n - 1) ? h * 0.4 + 0.3 * (at(heights, i - 2) + at(heights, i + 2)) : h));
  points.forEach((point, i) => (point.y = heights[i]));
  const tangents = points.map((_, i) => {
    const before = closed ? points[(i - 1 + n) % n] : points[Math.max(0, i - 1)];
    const after = closed ? points[(i + 1) % n] : points[Math.min(n - 1, i + 1)];
    return new Vector3(after.x - before.x, 0, after.z - before.z).normalize();
  });
  return { points, tangents, closed, length };
}

const mowed = [...clearings, ...spared];

/** 땅의 높이와 표면 종류를 격자로 만든다. 식으로 계산하므로 내려받을 파일이 없고 두 기기에서 결과가 같다. */
export class Landscape {
  readonly heights = new Float32Array((COLUMNS + 1) * (ROWS + 1));
  /** R 풀, G 눈, B 다져진 흙, A 바위 */
  readonly cover = new Uint8Array((COLUMNS + 1) * (ROWS + 1) * 4);
  readonly loop = traceRoad(loopRoad, true);
  readonly cape: RoadLine;
  /** 길에서 떨어진 거리. 24보다 멀면 24이다. */
  private readonly roadDistance = new Float32Array((COLUMNS + 1) * (ROWS + 1)).fill(24);

  constructor() {
    const { heights } = this;
    const row = COLUMNS + 1;
    for (let j = 0; j <= ROWS; j++) for (let i = 0; i <= COLUMNS; i++) heights[j * row + i] = wild(WEST + i * CELL, NORTH + j * CELL);
    this.cape = traceRoad(capeRoad, false);
    // 갈라지는 길은 큰길의 높이에서 시작한다.
    const joint = this.nearestOn(this.loop, this.cape.points[0].x, this.cape.points[0].z);
    this.cape.points.forEach((point, i) => (point.y = lerp(joint.y, point.y, smoothstep(0, 14, i))));
    const bare = this.flatten();
    this.pave();
    this.paint(bare);
  }

  private flatten(): Float32Array {
    const { heights } = this;
    const row = COLUMNS + 1;
    const bare = new Float32Array(heights.length);
    for (const { x, z, r, soft, h, bare: worn = 0 } of pads) {
      let level = h;
      if (level === undefined) {
        let sum = 0;
        for (let k = 0; k < 12; k++) sum += wild(x + Math.cos(k) * r * 0.6, z + Math.sin(k) * r * 0.6);
        level = Math.max(1.9, sum / 12);
        // 큰길 옆이면 길에서 걸어 들어갈 수 있게 길의 높이에 맞춘다.
        const road = this.nearestOn(this.loop, x, z);
        const gap = Math.hypot(road.x - x, road.z - z);
        level = lerp(level, road.y + 0.3, 0.9 * (1 - smoothstep(r + 10, r + 34, gap)));
      }
      this.around(x, z, r + soft, (at, px, pz) => {
        const edge = (valueNoise(px / 7, pz / 7) - 0.5) * 5;
        const t = 1 - smoothstep(r, r + soft, Math.hypot(px - x, pz - z) + edge);
        heights[at] = lerp(heights[at], level, t);
        bare[at] = Math.max(bare[at], worn * (1 - smoothstep(r - 4, r + 3, Math.hypot(px - x, pz - z) + edge * 1.5)));
      });
      void row;
    }
    return bare;
  }

  private around(x: number, z: number, reach: number, visit: (at: number, x: number, z: number) => void): void {
    const i0 = clamp(Math.floor((x - reach - WEST) / CELL), 0, COLUMNS);
    const i1 = clamp(Math.ceil((x + reach - WEST) / CELL), 0, COLUMNS);
    const j0 = clamp(Math.floor((z - reach - NORTH) / CELL), 0, ROWS);
    const j1 = clamp(Math.ceil((z + reach - NORTH) / CELL), 0, ROWS);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) visit(j * (COLUMNS + 1) + i, WEST + i * CELL, NORTH + j * CELL);
  }

  /** 길 둘레의 땅을 길의 높이에 맞춰 깎거나 돋운다. */
  private pave(): void {
    const { heights, roadDistance } = this;
    const level = new Float32Array(heights.length);
    for (const road of [this.loop, this.cape]) {
      const { points, tangents, closed } = road;
      const n = points.length;
      points.forEach(({ x, y, z }, i) => {
        const before = points[closed ? (i - 1 + n) % n : Math.max(0, i - 1)];
        const after = points[closed ? (i + 1) % n : Math.min(n - 1, i + 1)];
        const grade = (after.y - before.y) / Math.max(1, Math.hypot(after.x - before.x, after.z - before.z));
        this.around(x, z, 23, (at, px, pz) => {
          const distance = Math.hypot(px - x, pz - z);
          if (distance >= roadDistance[at]) return;
          roadDistance[at] = distance;
          // 비탈에서는 점과 점 사이의 높이를 이어야 땅이 길 위로 솟지 않는다.
          level[at] = y + clamp((px - x) * tangents[i].x + (pz - z) * tangents[i].z, -STEP, STEP) * grade;
        });
      });
    }
    for (let at = 0; at < heights.length; at++) {
      const distance = roadDistance[at];
      if (distance < 23) heights[at] = lerp(level[at], heights[at], smoothstep(ROAD_HALF + 1.6, 21, distance));
    }
  }

  private paint(bare: Float32Array): void {
    const { heights, cover, roadDistance } = this;
    const row = COLUMNS + 1;
    for (let j = 0; j <= ROWS; j++) {
      for (let i = 0; i <= COLUMNS; i++) {
        const at = j * row + i;
        const x = WEST + i * CELL;
        const z = NORTH + j * CELL;
        const h = heights[at];
        const dx = heights[j * row + Math.min(COLUMNS, i + 1)] - heights[j * row + Math.max(0, i - 1)];
        const dz = heights[Math.min(ROWS, j + 1) * row + i] - heights[Math.max(0, j - 1) * row + i];
        const slope = Math.hypot(dx, dz) / (CELL * 2);
        const rock = smoothstep(0.62, 0.95, slope + (valueNoise(x / 6, z / 6) - 0.5) * 0.3);
        const inland = coast(z) - x;
        const grass = smoothstep(24, 40, inland + (valueNoise(x / 8, z / 8) - 0.5) * 12) * (1 - rock) * smoothstep(1.6, 2.2, h);
        const mown = mowed.reduce((least, [cx, cz, r]) => Math.min(least, smoothstep(r - 1.5, r + 2, Math.hypot(x - cx, z - cz))), 1);
        const snow = smoothstep(17, 33, h + (fbm(x / 30, z / 30, 3) - 0.5) * 26) * (1 - smoothstep(0.8, 1.3, slope));
        const worn = Math.max(bare[at], 1 - smoothstep(ROAD_HALF + 0.2, ROAD_HALF + 3.2, roadDistance[at]));
        cover[at * 4] = grass * (1 - worn) * mown * 255;
        cover[at * 4 + 1] = snow * (1 - worn * 0.75) * 255;
        cover[at * 4 + 2] = worn * 255;
        cover[at * 4 + 3] = rock * 255;
      }
    }
  }

  heightAt(x: number, z: number): number {
    const gx = clamp((x - WEST) / CELL, 0, COLUMNS - 1e-3);
    const gz = clamp((z - NORTH) / CELL, 0, ROWS - 1e-3);
    const i = Math.floor(gx);
    const j = Math.floor(gz);
    const fx = gx - i;
    const fz = gz - j;
    const row = COLUMNS + 1;
    const { heights } = this;
    const a = heights[j * row + i];
    const b = heights[j * row + i + 1];
    const c = heights[(j + 1) * row + i];
    const d = heights[(j + 1) * row + i + 1];
    // 땅 메시의 삼각형과 같은 방식으로 나눠야 발이 뜨거나 파묻히지 않는다.
    return fx + fz <= 1 ? a + (b - a) * fx + (c - a) * fz : d + (c - d) * (1 - fx) + (b - d) * (1 - fz);
  }

  normalAt(x: number, z: number, target: Vector3): Vector3 {
    const e = 1;
    return target.set(this.heightAt(x - e, z) - this.heightAt(x + e, z), 2 * e, this.heightAt(x, z - e) - this.heightAt(x, z + e)).normalize();
  }

  private coverAt(x: number, z: number, channel: number): number {
    const i = clamp(Math.round((x - WEST) / CELL), 0, COLUMNS);
    const j = clamp(Math.round((z - NORTH) / CELL), 0, ROWS);
    return this.cover[(j * (COLUMNS + 1) + i) * 4 + channel] / 255;
  }

  grassAt = (x: number, z: number): number => this.coverAt(x, z, 0);
  snowAt = (x: number, z: number): number => this.coverAt(x, z, 1);
  bareAt = (x: number, z: number): number => this.coverAt(x, z, 2);
  rockAt = (x: number, z: number): number => this.coverAt(x, z, 3);

  /** 길 가운데에서 떨어진 거리 */
  roadAt(x: number, z: number): number {
    const i = clamp(Math.round((x - WEST) / CELL), 0, COLUMNS);
    const j = clamp(Math.round((z - NORTH) / CELL), 0, ROWS);
    return this.roadDistance[j * (COLUMNS + 1) + i];
  }

  nearestOn(road: RoadLine, x: number, z: number): Vector3 {
    let best = road.points[0];
    let nearest = Infinity;
    for (const point of road.points) {
      const distance = (point.x - x) ** 2 + (point.z - z) ** 2;
      if (distance < nearest) {
        nearest = distance;
        best = point;
      }
    }
    return best;
  }

  heightTexture(): DataTexture {
    const half = new Uint16Array(this.heights.length);
    for (let i = 0; i < half.length; i++) half[i] = DataUtils.toHalfFloat(this.heights[i]);
    const texture = new DataTexture(half, COLUMNS + 1, ROWS + 1, RedFormat, HalfFloatType);
    texture.magFilter = texture.minFilter = LinearFilter;
    texture.needsUpdate = true;
    return texture;
  }

  coverTexture(): DataTexture {
    const texture = new DataTexture(this.cover, COLUMNS + 1, ROWS + 1, RGBAFormat, UnsignedByteType);
    texture.magFilter = texture.minFilter = LinearFilter;
    texture.needsUpdate = true;
    return texture;
  }
}

/** 월드 좌표를 위의 두 텍스처의 좌표로 바꾸는 GLSL */
export const gridChunk = /* glsl */ `
vec2 gridUv(vec2 p) {
  return ((p - vec2(${WEST}.0, ${NORTH}.0)) / ${CELL}.0 + 0.5) / vec2(${COLUMNS + 1}.0, ${ROWS + 1}.0);
}`;
