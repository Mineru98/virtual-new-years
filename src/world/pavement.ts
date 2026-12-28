import { BufferAttribute, BufferGeometry, Color, Mesh, type Material } from 'three';
import type { Landscape } from './landscape';
import { places, RUNWAY } from './places';
import { surface } from './surfaces';

/** [x 최소, x 최대, z 최소, z 최대, 색, 표면, 땅에서의 높이] */
type Patch = [number, number, number, number, string, keyof typeof surface, number];

const { town, airport, garden, temple } = places;
const { x, north, south } = RUNWAY;

const patches: Patch[] = [
  // 활주로와 비행기 세우는 자리
  [x - 8, x + 8, north, south, '#5b5d63', 'asphalt', 0.05],
  [x + 8, airport.x + 3, airport.z - 26, airport.z + 24, '#7d7d80', 'concrete', 0.04],
  ...Array.from({ length: 11 }, (_, i): Patch => [x - 0.28, x + 0.28, north + 14 + i * 11.4, north + 20 + i * 11.4, '#efece2', 'concrete', 0.075]),
  ...[north + 3, south - 9].flatMap((z) => [-5.6, -4, -2.4, 2.4, 4, 5.6].map((dx): Patch => [x + dx - 0.45, x + dx + 0.45, z, z + 6, '#efece2', 'concrete', 0.075])),
  [airport.x - 10.2, airport.x - 9.8, airport.z - 14, airport.z + 14, '#e3b23c', 'concrete', 0.065],
  // 공항 앞에서 찻길까지
  [airport.x + 16, 18, airport.z - 4, airport.z + 4, '#b8b0a4', 'stone', 0.05],
  // 새해 거리
  [town.x - 7.6, town.x + 7.6, town.z - 45, town.z + 47, '#b9aa98', 'stone', 0.05],
  [town.x - 0.5, town.x + 0.5, town.z - 45, town.z + 47, '#8f7f70', 'stone', 0.06],
  [town.x + 7.6, 26, town.z - 45, town.z - 40, '#b9aa98', 'stone', 0.05],
  // 온실과 절로 들어가는 길
  [garden.x - 2.5, 24, garden.z - 2, garden.z + 2, '#c3b49c', 'stone', 0.05],
  [temple.x - 1.6, temple.x + 1.6, temple.z - 2.6, temple.z + 24, '#a99d8c', 'stone', 0.05],
];

/** 땅의 굴곡을 따라 까는 포장. 모두 한 번에 그린다. */
export function createPavement(land: Landscape, material: Material): Mesh {
  const position: number[] = [];
  const normal: number[] = [];
  const color: number[] = [];
  const surf: number[] = [];
  const index: number[] = [];
  const tint = new Color();
  for (const [x0, x1, z0, z1, hex, layer, lift] of patches) {
    const columns = Math.max(1, Math.ceil((x1 - x0) / 2));
    const rows = Math.max(1, Math.ceil((z1 - z0) / 2));
    const base = position.length / 3;
    tint.set(hex);
    for (let j = 0; j <= rows; j++) {
      for (let i = 0; i <= columns; i++) {
        const px = x0 + ((x1 - x0) * i) / columns;
        const pz = z0 + ((z1 - z0) * j) / rows;
        const edge = lift === 0.05 && (i === 0 || i === columns);
        position.push(px, land.heightAt(px, pz) + (edge ? lift - 0.06 : lift), pz);
        normal.push(0, 1, 0);
        color.push(tint.r, tint.g, tint.b, 1);
        surf.push(0.9, 0, 0, surface[layer] / 255);
        if (i === columns || j === rows) continue;
        const at = base + j * (columns + 1) + i;
        index.push(at, at + columns + 1, at + 1, at + 1, at + columns + 1, at + columns + 2);
      }
    }
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(new Float32Array(position), 3));
  geometry.setAttribute('normal', new BufferAttribute(new Float32Array(normal), 3));
  geometry.setAttribute('color', new BufferAttribute(new Float32Array(color), 4));
  geometry.setAttribute('_surf', new BufferAttribute(new Float32Array(surf), 4));
  geometry.setIndex(index);
  const mesh = new Mesh(geometry, material);
  mesh.receiveShadow = true;
  mesh.matrixAutoUpdate = false;
  return mesh;
}
