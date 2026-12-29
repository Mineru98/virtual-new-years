import { CanvasTexture, Group, type Object3D, Sprite, SpriteMaterial, SRGBColorSpace } from 'three';
import type { Area, Point } from '../area';
import { Ride, type RideOptions } from '../ride';

export const N = Math.PI;
export const E = Math.PI / 2;
export const W = -Math.PI / 2;

/** 섬에서 놀거리를 만들 때 함께 쓰는 도구. 섬은 원점이 (0, 0, 0)이라 좌표가 월드 좌표와 같다. */
export interface Outside {
  area: Area;
  /** 그 자리의 땅 높이 */
  g: (x: number, z: number) => number;
  /** 땅 위의 한 점 */
  on: (x: number, z: number, up?: number) => Point;
  /** 가까이 갔을 때만 그리는 묶음 */
  zone: (x: number, z: number, reach: number, build: () => void) => void;
}

/** 점을 이은 길을 step 간격으로 나누고 땅에 붙인다. */
export function trace({ g }: Outside, points: readonly (readonly [number, number])[], step = 2.5): Point[] {
  const out: Point[] = [];
  points.slice(1).forEach(([x1, z1], i) => {
    const [x0, z0] = points[i];
    const count = Math.max(1, Math.round(Math.hypot(x1 - x0, z1 - z0) / step));
    for (let k = 0; k < count; k++) {
      const x = x0 + ((x1 - x0) * k) / count;
      const z = z0 + ((z1 - z0) * k) / count;
      out.push([x, g(x, z), z]);
    }
  });
  const [x, z] = points[points.length - 1];
  return [...out, [x, g(x, z), z]];
}

/** 정해진 길을 나란히 걷거나 뛴다. 타는 물건이 없는 Ride이다. */
export function stroll(out: Outside, points: readonly (readonly [number, number])[], { clip = 'walk', carry, ...options }: Omit<RideOptions, 'vehicle' | 'path' | 'seats' | 'at'> & { clip?: 'walk' | 'run'; carry?: Object3D }): Ride {
  const path = trace(out, points);
  const [x1, z1] = points[points.length - 1];
  const [x0, z0] = points[points.length - 2];
  const vehicle = new Group();
  if (carry) vehicle.add(carry);
  const ride = new Ride(out.area, {
    vehicle,
    path,
    at: path[0],
    exit: { at: path[path.length - 1], heading: Math.atan2(x1 - x0, z1 - z0) },
    seats: [
      { at: [0.38, 0, 0], clip },
      { at: [-0.38, 0, 0], clip },
    ],
    ...options,
  });
  out.area.add(ride);
  return ride;
}

/** 바다 위로 뜬 정월 대보름달. 달을 보는 일에서만 보인다. */
export function fullMoon({ area }: Outside, x: number, y: number, z: number, size = 34): Sprite {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 256;
  const c = canvas.getContext('2d') as CanvasRenderingContext2D;
  const halo = c.createRadialGradient(128, 128, 40, 128, 128, 128);
  halo.addColorStop(0, 'rgba(255, 214, 130, 0.6)');
  halo.addColorStop(0.35, 'rgba(255, 190, 100, 0.16)');
  halo.addColorStop(1, 'rgba(255, 170, 80, 0)');
  c.fillStyle = halo;
  c.fillRect(0, 0, 256, 256);
  const face = c.createRadialGradient(112, 108, 6, 128, 128, 56);
  face.addColorStop(0, '#fff6d8');
  face.addColorStop(1, '#ffd98a');
  c.fillStyle = face;
  c.beginPath();
  c.arc(128, 128, 54, 0, 7);
  c.fill();
  c.fillStyle = 'rgba(200, 150, 80, 0.22)';
  for (const [px, py, r] of [[108, 112, 15], [140, 104, 11], [146, 142, 18], [112, 150, 9], [126, 126, 7]]) {
    c.beginPath();
    c.arc(px, py, r, 0, 7);
    c.fill();
  }
  const map = new CanvasTexture(canvas);
  map.colorSpace = SRGBColorSpace;
  const moon = new Sprite(new SpriteMaterial({ map, depthWrite: false, fog: false, transparent: true }));
  moon.scale.setScalar(size);
  moon.position.set(x, y, z);
  moon.visible = false;
  area.group.add(moon);
  return moon;
}

/** 갔다가 되돌아오는 빠르기 */
export const shuttle = (t: number): number => {
  const half = t < 0.5 ? t * 2 : 2 - t * 2;
  return half * half * (3 - 2 * half);
};
