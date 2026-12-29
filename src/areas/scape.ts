import { CatmullRomCurve3, type Group, type Mesh, type Object3D, Vector3 } from 'three';
import { fbm, seeded, smoothstep } from '../world/noise';
import { flatDistance } from '../game/activity';
import type { surface } from '../world/surfaces';
import type { Area, Point } from './area';
import { recolor } from './decor';
import { Shape } from './plants';

// 나라의 풍경을 짜는 데 되풀이해서 쓰는 것들

type Layer = keyof typeof surface | 'none';

/** 땅의 바탕 높이. 물은 0이다. */
export const Y = 0.4;

/** 건물을 기준으로 한 자리를 나라의 좌표로 바꾼다. */
export function beside([x, z, turn]: readonly [number, number, number], dx: number, dz: number, y = Y): [number, number, number] {
  return [x + dx * Math.cos(turn) + dz * Math.sin(turn), y, z - dx * Math.sin(turn) + dz * Math.cos(turn)];
}

/** 네모난 범위 안이면 1, edge만큼 벗어나면 0 */
export const within = (x: number, z: number, [x0, x1, z0, z1]: readonly [number, number, number, number], edge = 1.4): number =>
  smoothstep(x0 - edge, x0, x) * (1 - smoothstep(x1, x1 + edge, x)) * smoothstep(z0 - edge, z0, z) * (1 - smoothstep(z1, z1 + edge, z));

/** 걷는 곳 바깥을 둘러싸는 언덕. near에서 시작해 far까지 높아진다. */
export const hills = (x: number, z: number, near: number, far: number, tall: number): number => smoothstep(near, far, Math.hypot(x, z)) * (1 - smoothstep(82, 106, Math.abs(x))) * tall * (0.45 + 0.9 * fbm(x / 36 + 7, z / 36, 3));

/** 물가나 광장의 돌벽. points를 차례로 잇는다. */
export function stoneWall(area: Area, points: readonly (readonly [number, number])[], { low = -2, top = Y + 0.4, thick = 0.6, colors = ['#85827a', '#767369'], cap = '' } = {}): void {
  const shape = new Shape();
  points.slice(1).forEach(([x1, z1], i) => {
    const [x0, z0] = points[i];
    const long = Math.hypot(x1 - x0, z1 - z0);
    const count = Math.max(1, Math.round(long / 2.2));
    const turn = Math.atan2(x1 - x0, z1 - z0);
    for (let k = 0; k < count; k++) {
      const t = (k + 0.5) / count;
      const at = [x0 + (x1 - x0) * t, low, z0 + (z1 - z0) * t];
      shape.box(at, [thick, top - low, long / count - 0.02], colors[k % 3 ? 0 : 1], 'stone', turn);
      if (cap) shape.box([at[0], top, at[2]], [thick + 0.12, 0.1, long / count], cap, 'stone', turn);
    }
  });
  show(area, shape);
}

/** 난간. 사람이 넘어가지 못하게 막기도 한다. */
export function railing(area: Area, points: readonly (readonly [number, number])[], { y = Y, tall = 0.95, color = '#4a4f5a', gap = 1.6 } = {}): void {
  const shape = new Shape();
  points.slice(1).forEach(([x1, z1], i) => {
    const [x0, z0] = points[i];
    const long = Math.hypot(x1 - x0, z1 - z0);
    const turn = Math.atan2(x1 - x0, z1 - z0);
    const mid = [(x0 + x1) / 2, y, (z0 + z1) / 2];
    for (const h of [tall, tall * 0.55]) shape.box([mid[0], y + h, mid[2]], [0.06, 0.06, long], color, 'none', turn);
    const count = Math.max(1, Math.round(long / gap));
    for (let k = 0; k <= count; k++) shape.box([x0 + ((x1 - x0) * k) / count, y, z0 + ((z1 - z0) * k) / count], [0.08, tall + 0.06, 0.08], color, 'none', turn);
    area.box(mid[0], mid[2], 0.15, long / 2, turn);
  });
  show(area, shape);
}

export function show(area: Area, shape: Shape, glow = 0): Mesh {
  const { prop } = area.stage.world.materials;
  const mesh = glow > 0 ? shape.glow(prop, glow) : shape.mesh(prop);
  mesh.castShadow = glow === 0;
  mesh.receiveShadow = true;
  area.group.add(mesh);
  return mesh;
}

/** 가로등. [x, z] 자리마다 하나씩 */
export function streetLamps(area: Area, spots: readonly (readonly [number, number])[], { color = '#ffc27a', power = 11, reach = 11, tall = 3.4, y = Y, post = '#3a3f4a' } = {}): void {
  const poles = new Shape();
  const bulbs = new Shape();
  for (const [x, z] of spots) {
    poles.cone([x, y, z], 0.17, 0.09, 0.35, 8, () => post, 'none').cone([x, y + 0.3, z], 0.055, 0.045, tall - 0.5, 7, () => post, 'none').cone([x, y + tall + 0.22, z], 0.26, 0.03, 0.2, 8, () => post, 'none');
    bulbs.ball([x, y + tall, z], 0.17, 1.15, () => color, 'none', 5, 9, 0);
    area.post(x, z, 0.2);
    area.lamp(x, y + tall - 0.3, z, { color, power, reach });
  }
  show(area, poles);
  show(area, bulbs, 0.6);
}

export interface RowOptions {
  /** 첫 건물의 자리와 다음 건물까지의 간격 */
  from: readonly [number, number];
  step: readonly [number, number];
  count: number;
  heading: number;
  /** 막는 상자의 반쪽 너비와 깊이, 앞뒤로 옮기는 거리 */
  solid?: readonly [number, number, number?] | null;
  colors?: string[];
  y?: number;
  scale?: number;
}

/** 줄지어 선 건물. nodes와 colors를 번갈아 쓴다. */
export function row(area: Area, nodes: readonly (Object3D | undefined)[], { from, step, count, heading, solid = null, colors = ['#ffffff'], y = Y, scale = 1 }: RowOptions): [number, number, number][] {
  const spots = Array.from({ length: count }, (_, i): [number, number, number] => [from[0] + step[0] * i, from[1] + step[1] * i, heading]);
  const groups = new Map<string, number[]>();
  spots.forEach((_, i) => {
    const name = `${i % nodes.length}/${i % colors.length}`;
    groups.set(name, [...(groups.get(name) ?? []), i]);
  });
  for (const [name, list] of groups) {
    const [n, c] = name.split('/').map(Number);
    const node = nodes[n];
    if (!node) continue;
    const painted = colors[c] === '#ffffff' ? node : recolor(node, colors[c]);
    area.many(painted, list.map((i) => [spots[i][0], y, spots[i][1], heading, scale] as const));
  }
  if (solid) {
    for (const spot of spots) {
      const [x, , z] = beside(spot, 0, solid[2] ?? 0);
      area.box(x, z, solid[0], solid[1], heading);
    }
  }
  return spots;
}

/** 나무나 바위를 흩어 놓을 자리. skip이 true인 곳은 비운다. */
export function scatter(area: Area, count: number, [x0, x1, z0, z1]: readonly [number, number, number, number], skip: (x: number, z: number, y: number) => boolean, seed = 5, size: readonly [number, number] = [0.8, 1.4]): [number, number, number, number, number][] {
  const random = seeded(seed);
  const spots: [number, number, number, number, number][] = [];
  for (let k = 0; k < count; k++) {
    const x = x0 + random() * (x1 - x0);
    const z = z0 + random() * (z1 - z0);
    const turn = random() * 6.3;
    const scale = size[0] + random() * (size[1] - size[0]);
    const y = heightOf(area, x, z);
    if (!skip(x, z, y)) spots.push([x, y - 0.08, z, turn, scale]);
  }
  return spots;
}

export const heightOf = (area: Area, x: number, z: number): number => {
  const at = area.at(x, 0, z);
  return area.terrain.heightAt(at.x, at.z);
};

/** 길을 따라 되풀이해서 지나가는 것. 앞이 +z이다. speed는 m/s, start는 0에서 1 사이의 출발점 */
export function passing(area: Area, group: Object3D, path: readonly Point[], speed: number, { loop = true, start = 0, bob = 0 } = {}): { moving: boolean } {
  const curve = new CatmullRomCurve3(path.map((point) => new Vector3(...point)), loop, 'centripetal');
  const length = curve.getLength();
  const state = { moving: true };
  let t = start;
  const at = new Vector3();
  const ahead = new Vector3();
  area.onUpdate((dt, time) => {
    if (state.moving) t = (t + (speed * dt) / length) % 1;
    curve.getPointAt(t, at);
    curve.getTangentAt(t, ahead);
    group.position.set(at.x, at.y + bob * Math.sin(time * 1.1 + start * 9), at.z);
    group.rotation.y = Math.atan2(ahead.x, ahead.z);
  });
  return state;
}

/** 멀리 보이는 도시의 불빛. 상자 모양의 건물에 창이 켜져 있다. */
export function skyline(area: Area, spots: readonly (readonly [number, number, number, number])[], { y = 0, wall = '#38415a', light = '#ffd39a', seed = 6 } = {}): void {
  const random = seeded(seed);
  const walls = new Shape();
  const windows = new Shape();
  for (const [x, z, width, tall] of spots) {
    const turn = Math.atan2(-x, -z);
    walls.box([x, y, z], [width, tall, width * 0.8], wall, 'concrete', turn);
    const columns = Math.max(2, Math.round(width / 2.6));
    const rows = Math.max(2, Math.round(tall / 3.4));
    for (let i = 0; i < columns; i++) {
      for (let j = 0; j < rows; j++) {
        if (random() < 0.42) continue;
        const dx = (i + 0.5 - columns / 2) * (width / columns);
        const [px, , pz] = beside([x, z, turn], dx, width * 0.4 + 0.06);
        windows.box([px, y + 1.4 + j * 3.4, pz], [width / columns - 1, 1.7, 0.08], light, 'none', turn);
      }
    }
  }
  show(area, walls);
  show(area, windows, 0.5);
}

/** 색 있는 땅을 짧게 적는다. */
export const paved = (color: string, layer: Layer = 'stone'): { color: string; layer: Layer } => ({ color, layer });

export type { Group };

/** 두 사람의 머리에 make가 만든 것을 씌운다. 모델의 원점은 머리띠의 가운데이고 앞은 +Z이다. */
export function headwear(area: Area, make: (who: 0 | 1) => Object3D, { y = 1.24, z = 0, scale = 1 } = {}): { on: () => void; off: () => void } {
  const worn: Object3D[] = [];
  const off = () => worn.splice(0).forEach((piece) => piece.removeFromParent());
  const on = () => {
    off();
    const { me, partner } = area.stage;
    [me, partner?.avatar].forEach((avatar, who) => {
      const head = avatar?.group.getObjectByName('head');
      if (!avatar || !head) return;
      const piece = make(who as 0 | 1).clone();
      piece.scale.multiplyScalar(scale);
      avatar.group.updateWorldMatrix(true, true);
      const { x, y: ground, z: depth } = avatar.group.position;
      const turn = avatar.group.rotation.y;
      piece.position.set(x + Math.sin(turn) * z, ground + y, depth + Math.cos(turn) * z);
      piece.rotation.y = turn;
      area.stage.engine.scene.add(piece);
      head.attach(piece);
      piece.traverse((node) => (node.layers.mask = head.layers.mask));
      worn.push(piece);
    });
  };
  return { on, off };
}

/** 같은 나라 안에서 문을 지나 다른 자리로 간다. */
export function passage(area: Area, { label, at, reach = 1.8, to, heading, line = '' }: { label: string; at: Point; reach?: number; to: Point; heading: number; line?: string }): void {
  const { stage } = area;
  const door = area.at(...at);
  area.add({
    update: () => {},
    prompts: (player) => {
      const distance = flatDistance(player, door);
      if (distance > reach) return [];
      return [{ label, at: door, distance, act: () => {
        const spot = area.at(...to);
        stage.motion.place(spot.x, spot.z, heading);
        stage.companion?.appear();
        stage.rig.yaw = heading;
        stage.rig.snap();
        stage.sound.door();
        if (line) stage.say(line);
      } }];
    },
  });
}
