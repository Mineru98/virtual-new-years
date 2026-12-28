import type { Vector3 } from 'three';
import { placeNames } from '../game/dates';
import { COLUMNS, NORTH, ROWS, WEST, CELL, type Landscape } from '../world/landscape';
import { places, type PlaceName } from '../world/places';
import { h, icon } from './dom';
import { sheet } from './sheets';

/** 지도에 담는 범위(m) */
export const AREA = { west: -330, east: 190, north: -300, south: 262 };

const mix = (a: number[], b: number[], t: number): number[] => a.map((v, i) => v + (b[i] - v) * Math.max(0, Math.min(1, t)));

let picture: HTMLCanvasElement | null = null;

/** 지형의 높이와 표면을 읽어서 위에서 내려다본 그림을 그린다. */
export function draw(land: Landscape): HTMLCanvasElement {
  if (picture) return picture;
  const width = Math.round((AREA.east - AREA.west) / CELL);
  const height = Math.round((AREA.south - AREA.north) / CELL);
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const context = canvas.getContext('2d') as CanvasRenderingContext2D;
  const image = context.createImageData(width, height);
  const left = (AREA.west - WEST) / CELL;
  const top = (AREA.north - NORTH) / CELL;
  const at = (column: number, row: number) => land.heights[Math.min(ROWS, row) * (COLUMNS + 1) + Math.min(COLUMNS, column)];
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const column = x + left;
      const row = y + top;
      const h0 = at(column, row);
      const wx = AREA.west + x * CELL;
      const wz = AREA.north + y * CELL;
      let color: number[];
      if (h0 < 0) color = mix([143, 178, 190], [58, 92, 122], -h0 / 9);
      else {
        color = mix([226, 205, 170], [170, 166, 118], (h0 - 1.2) / 3);
        color = mix(color, [246, 244, 240], land.snowAt(wx, wz) * 1.2);
        if (land.roadAt(wx, wz) < 3.4) color = [108, 104, 112];
        const shade = (at(column + 1, row) - at(column - 1, row)) * 0.05 + (at(column, row + 1) - at(column, row - 1)) * -0.03;
        color = color.map((v) => v * (1 + Math.max(-0.3, Math.min(0.18, shade))));
      }
      image.data.set([color[0], color[1], color[2], 255], (y * width + x) * 4);
    }
  }
  context.putImageData(image, 0, 0);
  picture = canvas;
  return canvas;
}

const percent = (x: number, z: number): string => `left: ${(((x - AREA.west) / (AREA.east - AREA.west)) * 100).toFixed(2)}%; top: ${(((z - AREA.north) / (AREA.south - AREA.north)) * 100).toFixed(2)}%`;

export interface MapOptions {
  land: Landscape;
  me: Vector3;
  partner: Vector3 | null;
  car: Vector3;
  done: ReadonlySet<PlaceName>;
  onGo: (place: PlaceName) => void;
  onCar: () => void;
  onClose: () => void;
}

export function mapView({ land, me, partner, car, done, onGo, onCar, onClose }: MapOptions): HTMLElement {
  const dot = (kind: string, at: Vector3, label: string) => h('i', { class: `dot ${kind}`, attrs: { style: percent(at.x, at.z), role: 'img', 'aria-label': label } }, kind === 'car' && icon('car'));
  const canvas = draw(land);
  canvas.setAttribute('aria-hidden', 'true');
  const body = h(
    'div',
    { class: 'map' },
    canvas,
    ...(Object.keys(places) as PlaceName[]).map((name) => {
      const { x, z } = places[name];
      return h('button', { type: 'button', class: done.has(name) ? 'place done' : 'place', onclick: () => onGo(name), attrs: { style: percent(x, z), 'data-name': name } }, placeNames[name]);
    }),
    dot('car', car, '자동차'),
    partner && dot('partner', partner, '상대'),
    dot('me', me, '나'),
  );
  return sheet({ title: '어디로 갈까요?', body, wide: true, other: { label: '차 부르기', run: onCar }, onClose });
}
