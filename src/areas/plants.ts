import { BufferAttribute, BufferGeometry, Color, Mesh, type MeshStandardMaterial } from 'three';
import { seeded } from '../world/noise';
import { surface } from '../world/surfaces';

type Layer = keyof typeof surface | 'none';

/** 소품 재질로 그릴 수 있는 모양을 이어 붙인다. */
export class Shape {
  private readonly position: number[] = [];
  private readonly normal: number[] = [];
  private readonly color: number[] = [];
  private readonly surf: number[] = [];
  private readonly tint = new Color();

  private corner(p: number[], n: number[], hex: string, shade: number, layer: Layer): void {
    this.position.push(...p);
    this.normal.push(...n);
    this.tint.set(hex);
    this.color.push(this.tint.r, this.tint.g, this.tint.b, shade);
    this.surf.push(0.92, 0, 0, layer === 'none' ? 1 : surface[layer] / 255);
  }

  /** 옆면이 부드러운 원뿔이나 기둥. at은 밑면의 가운데이다. */
  cone([x, y, z]: number[], low: number, high: number, height: number, sides: number, colors: (up: number, side: number) => string, layer: Layer, ragged = 0): this {
    const slope = (low - high) / height;
    for (let i = 0; i < sides; i++) {
      const ring = (k: number, r: number, h: number) => {
        const a = (k / sides) * Math.PI * 2;
        const rough = ragged ? 1 + ragged * Math.sin(k * 2.7 + y * 3) : 1;
        return { p: [x + Math.cos(a) * r * rough, y + h - (h === 0 && ragged ? ragged * 0.25 * Math.cos(k * 3.1) : 0), z + Math.sin(a) * r * rough], n: [Math.cos(a), slope, Math.sin(a)], up: h / height, k };
      };
      const quad = [ring(i, low, 0), ring(i + 1, low, 0), ring(i + 1, high, height), ring(i, high, height)];
      for (const at of [0, 2, 1, 0, 3, 2]) {
        const { p, n, up } = quad[at];
        this.corner(p, n, colors(up, i / sides), 0.45 + 0.55 * up, layer);
      }
    }
    return this;
  }

  /** 위를 보는 둥근 판. 원뿔이나 기둥에는 뚜껑이 없으므로 상판에는 이것을 얹는다. */
  disc(at: number[], r: number, sides: number, color: string, layer: Layer = 'none'): this {
    return this.cone(at, r, 0.001, 0.002, sides, () => color, layer);
  }

  /** 상자. at은 밑면의 가운데이고 size는 [너비, 높이, 깊이], turn은 도는 각도이다. */
  box([x, y, z]: number[], [w, h, d]: number[], color: string, layer: Layer = 'none', turn = 0): this {
    const c = Math.cos(turn);
    const s = Math.sin(turn);
    const at = (px: number, py: number, pz: number) => [x + px * c + pz * s, y + py, z - px * s + pz * c];
    const way = (nx: number, ny: number, nz: number) => [nx * c + nz * s, ny, -nx * s + nz * c];
    const X = w / 2;
    const Z = d / 2;
    const faces: [number[], number[][]][] = [
      [[0, 1, 0], [[-X, h, Z], [X, h, Z], [X, h, -Z], [-X, h, -Z]]],
      [[0, 0, 1], [[-X, 0, Z], [X, 0, Z], [X, h, Z], [-X, h, Z]]],
      [[0, 0, -1], [[X, 0, -Z], [-X, 0, -Z], [-X, h, -Z], [X, h, -Z]]],
      [[1, 0, 0], [[X, 0, Z], [X, 0, -Z], [X, h, -Z], [X, h, Z]]],
      [[-1, 0, 0], [[-X, 0, -Z], [-X, 0, Z], [-X, h, Z], [-X, h, -Z]]],
    ];
    for (const [n, corners] of faces) {
      for (const i of [0, 1, 2, 0, 2, 3]) {
        const [px, py, pz] = corners[i];
        this.corner(at(px, py, pz), way(n[0], n[1], n[2]), color, n[1] ? 1 : 0.6 + (0.35 * py) / h, layer);
      }
    }
    return this;
  }

  /** 울퉁불퉁한 공 */
  ball([x, y, z]: number[], r: number, flat: number, colors: (up: number, i: number) => string, layer: Layer, rows = 5, sides = 8, bump = 0.14): this {
    const point = (i: number, j: number) => {
      const a = (i / sides) * Math.PI * 2;
      const b = (j / rows) * Math.PI;
      const n = [Math.sin(b) * Math.cos(a), Math.cos(b), Math.sin(b) * Math.sin(a)];
      const rough = 1 + bump * Math.sin((i % sides) * 2.9 + j * 4.1 + x * 5);
      return { p: [x + n[0] * r * rough, y + n[1] * r * flat * rough, z + n[2] * r * rough], n };
    };
    for (let j = 0; j < rows; j++) {
      for (let i = 0; i < sides; i++) {
        const quad = [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)];
        for (const at of [0, 1, 2, 0, 2, 3]) {
          const { p, n } = quad[at];
          this.corner(p, n, colors(n[1], i + j * 7), 0.55 + 0.45 * (n[1] * 0.5 + 0.5), layer);
        }
      }
    }
    return this;
  }

  /** 스스로 빛나는 모양으로 만든다. */
  glow(material: MeshStandardMaterial, level = 1): Mesh {
    for (let i = 2; i < this.surf.length; i += 4) this.surf[i] = level;
    return this.mesh(material);
  }

  mesh(material: MeshStandardMaterial): Mesh {
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', new BufferAttribute(new Float32Array(this.position), 3));
    geometry.setAttribute('normal', new BufferAttribute(new Float32Array(this.normal), 3));
    geometry.setAttribute('color', new BufferAttribute(new Float32Array(this.color), 4));
    geometry.setAttribute('_surf', new BufferAttribute(new Float32Array(this.surf), 4));
    return new Mesh(geometry, material);
  }
}

/** 눈을 인 전나무. 높이 약 6 m */
export function snowyPine(material: MeshStandardMaterial, snow = 0.55): Mesh {
  const shape = new Shape().cone([0, 0, 0], 0.17, 0.1, 1.4, 6, () => '#5a4433', 'bark');
  for (let k = 0; k < 5; k++) {
    const r = 1.75 - k * 0.3;
    shape.cone([0, 0.95 + k * 0.92, 0], r, r * 0.16, 1.55, 9, (up, side) => (up > 1 - snow * (0.6 + 0.4 * Math.sin(side * 20 + k)) ? '#f1f5fb' : k % 2 ? '#2f4f45' : '#28463e'), 'none', 0.1);
  }
  return shape.mesh(material);
}

/** 잎이나 꽃이 둥글게 모인 나무. 높이 약 4.5 m. colors에서 번갈아 고른다. */
export function roundTree(material: MeshStandardMaterial, colors: string[], trunk = '#6b4d3a', seed = 3): Mesh {
  const random = seeded(seed);
  const shape = new Shape().cone([0, 0, 0], 0.2, 0.11, 2.2, 7, () => trunk, 'bark');
  for (let k = 0; k < 7; k++) {
    const a = k * 2.4;
    const far = k === 0 ? 0 : 0.95 + random() * 0.3;
    shape.ball([Math.cos(a) * far, 3.1 + (k === 0 ? 0.7 : random() * 0.7), Math.sin(a) * far], 0.95 + random() * 0.35, 0.8, (up, i) => colors[(i + k) % colors.length + (up > 2 ? 1 : 0)] ?? colors[0], 'grass');
  }
  return shape.mesh(material);
}

/** 낮은 덤불 */
export function bush(material: MeshStandardMaterial, colors: string[]): Mesh {
  const shape = new Shape();
  for (const [x, z, r] of [[0, 0, 0.55], [0.45, 0.15, 0.42], [-0.4, 0.2, 0.45], [0.05, -0.35, 0.4]] as const) shape.ball([x, r * 0.55, z], r, 0.8, (_, i) => colors[i % colors.length], 'grass', 4, 7);
  return shape.mesh(material);
}

/** 얼음 덩이나 눈더미, 바위 */
export function lump(material: MeshStandardMaterial, color: string, layer: Layer = 'none', flat = 0.5): Mesh {
  return new Shape().ball([0, 0, 0], 1, flat, () => color, layer, 5, 9, 0.2).mesh(material);
}
