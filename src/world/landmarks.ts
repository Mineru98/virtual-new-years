import { BoxGeometry, Group, InstancedMesh, Matrix4, Mesh, MeshStandardMaterial, Object3D, Quaternion, Vector3 } from 'three';
import { isOpen } from '../areas/catalog';
import type { Assets } from '../core/assets';
import { tune } from './air';
import { createSign } from './sign';
import type { Lamp } from './night-lights';
import { places, RUNWAY } from './places';
import { dress } from './props';
import type { Terrain } from './terrain';

/** 3D Builds에서 만든 모델의 파일. 들어온 뒤에 차례로 내려받는다. */
const FILES = ['hanok', 'belfry', 'ferris', 'market', 'table', 'spa', 'balloon', 'farm', 'abroad', 'lighthouse', 'observatory', 'airport', 'plane', 'port', 'ship'] as const;
type File = (typeof FILES)[number];

/** 안으로 들어갈 수 있는 건물의 너비와 깊이(m). 원점은 앞면 아래의 가운데이고, 건물은 뒤(-z)로 뻗는다. */
export const buildings = {
  museum: [17, 13],
  hall: [17, 13],
  aquarium: [18, 13],
  hotel: [18, 13],
  studio: [11, 9],
  cinema: [14, 10],
  workshop: [11, 9],
  arcade: [15, 10],
  tower: [12, 12],
  sauna: [15, 11],
  greenhouse: [16, 12],
  eatery: [12, 9],
  temple: [13, 9],
} as const;

/** [x, z, 방향, 땅에서의 높이] */
type Spot = [number, number, number, number?];

const E = Math.PI / 2;
const W = -Math.PI / 2;
const S = 0;
const N = Math.PI;

/** 장소를 기준으로 dx, dz만큼 떨어진 자리 */
const near = (place: keyof typeof places, dx: number, dz: number, heading: number, up?: number): Spot => [places[place].x + dx, places[place].z + dz, heading, up];

/** 마을 대문이 길을 바라보는 방향 */
const GATE = 2.485;
const along = (from: number): [number, number] => [places.village.x + 0.61 * 17 + Math.cos(GATE) * from, places.village.z - 0.79 * 17 - Math.sin(GATE) * from];

/** 건물과 소품의 자리. 앉는 자리처럼 다른 코드에서도 쓰는 것은 이름으로 찾는다. */
export const layout = {
  cafe: near('village', -13, 3, 1.5),
  homeA: near('village', 3, 15, N),
  homeB: near('village', 17, 6, -1.9),
  gate: [...along(0), GATE] as Spot,
  belfry: near('belfry', 0, 0, 2.2),
  ferris: near('harbor', 6, 2, E),
  bun: near('harbor', -8, -9, -0.5),
  soup: near('harbor', -12.5, -5, -0.9),
  balloon: near('balloon', 7, -5, 0.6),
  lighthouse: near('lighthouse', 4, 0, W),
  dome: near('observatory', -5, -5, 0.9),
  telescope: near('observatory', 5, 4, E),
  onsen: near('camp', -5, 5, E),
  palace: near('plaza', 0, -12, S),
  gazebo: near('plaza', 13, 2, W),
  torii: near('plaza', -12, 6, E),
  rack: near('plaza', -15.5, 9.5, 1.9),
  grapes: near('plaza', 3, 9, S),
  blossom: near('plaza', -9, -4, 0.4),
  hay: near('balloon', -13, 9, 2.4),
  mailbox: near('lighthouse', -6, 4, W),
  yut: near('village', 1, 0, 0.6),
  soban: near('village', -4.5, 9, 0.7),
  tea: near('village', -5.6, -4.2, 0.5),
  brazier: near('harbor', -15, 1, -1.2),
  signpost: near('start', -7, -6, 0.6),
  /** 해변의 모닥불과 등불 띄우는 자리, 불꽃 쏘는 자리 */
  bonfire: near('beach', -8, 18, E),
  lantern: near('beach', 1, -13, E),
  firework: near('beach', 2, 3.5, E),
  kite: near('balloon', 8, 14, E),
  /** 새해 거리. 서쪽 줄은 바다를, 동쪽 줄은 산을 바라본다. */
  museum: near('town', -8, -31, E),
  hall: near('town', -8, -11, E),
  aquarium: near('town', -8, 10, E),
  hotel: near('town', -8, 31, E),
  studio: near('town', 8, -33, W),
  cinema: near('town', 8, -17, W),
  workshop: near('town', 8, -1, W),
  arcade: near('town', 8, 16, W),
  tower: near('town', 13, 37, W),
  sauna: near('camp', 6, -7, -0.4),
  greenhouse: near('garden', -4, 0, E),
  eatery: near('harbor', -7, 14, N),
  temple: near('temple', 0, -3, S),
  /** 공항과 여객선 터미널 */
  terminal: near('airport', 12, 0, E),
  plane: near('airport', -10, -4, S),
  windsock: near('airport', -16, 26, 0.6),
  office: near('harbor', 9, -19, S),
  pier: [89, 178, E],
  ship: [91.15, 168.9, E],
} satisfies Record<string, Spot>;

export type LayoutName = keyof typeof layout;

/** 땅이 아니라 물의 높이를 기준으로 놓는 것 */
const afloat: Partial<Record<LayoutName, number>> = { pier: 1.65, ship: 0 };

/** 벤치. 바다나 불을 바라보고 놓는다. */
export const benches: Spot[] = [
  near('beach', -4, -2, E),
  near('beach', -4, 9, E),
  near('lighthouse', 10, -7, E),
  near('observatory', 9, -2, E),
  near('pond', 17, 4, W),
  near('harbor', 15, 14, E),
  near('balloon', 12, 9, E),
];

const lamps: Spot[] = [
  near('start', -9, 9, E),
  near('start', 10, 16, E),
  near('beach', -8, -20, E),
  near('harbor', -3, -14, S),
  near('harbor', 14, -10, S),
  near('harbor', -16, 9, S),
  near('lighthouse', -9, -6, S),
  near('observatory', 0, 9, S),
  near('town', -5.6, -21, E),
  near('town', -5.6, 0, E),
  near('town', -5.6, 21, E),
  near('town', 5.6, -25, W),
  near('town', 5.6, -9, W),
  near('town', 5.6, 7.5, W),
  near('town', 5.6, 27, W),
  near('camp', 4, -4, S),
  near('pond', 14, -9, S),
  near('balloon', -2, -14, S),
  near('plaza', 6, 17, S),
];

const lanterns: Spot[] = [
  [...along(2.9), GATE + Math.PI],
  [...along(-2.9), GATE],
  near('village', -7, -8, 0.4),
  near('village', -6.4, 11, 0.9),
  near('village', 8, 4, -1),
  near('belfry', 5.6, 4.2, 0.7),
  near('belfry', 2.6, 7.4, 2.8),
  near('plaza', -10, 10, E),
];

const fences: Spot[] = (() => {
  const { x, z } = places.balloon;
  const spots: Spot[] = [];
  // 양 우리: 한쪽이 트인 네모
  const left = x - 20;
  const top = z + 3;
  for (let i = 0; i < 5; i++) spots.push([left + 1.2 + i * 2.4, top, 0], [left + 1.2 + i * 2.4, top + 9.6, 0]);
  for (let i = 0; i < 4; i++) {
    spots.push([left, top + 1.2 + i * 2.4, E]);
    if (i !== 1) spots.push([left + 12, top + 1.2 + i * 2.4, E]);
  }
  return spots;
})();

/** 양 우리의 가운데와 크기 */
export const pen = { x: places.balloon.x - 14, z: places.balloon.z + 7.8, hx: 5.2, hz: 4 };

const strings: Spot[] = [near('harbor', -9, -13, 0.5), near('harbor', -13.4, -10.6, 0.5), near('harbor', -4.6, -15.4, 0.5), near('harbor', -16, -1, 1.7), near('plaza', -5, 13, 0.1), near('plaza', 9, 14, -0.1)];

/** 모닥불 둘레의 통나무 의자와 떡국 상 앞의 벤치 */
export const seatsAround: Spot[] = [near('beach', -10.1, 18, E), near('beach', -7.4, 20.1, Math.PI), near('village', -5.55, 7.75, 0.7)];

const iceSeats: Spot[] = [near('plaza', -4, -4, S), near('plaza', 4, -4, S)];

const stoneLanterns: Spot[] = [near('camp', -8.6, 8, 1), near('camp', -2, 9, 2), near('plaza', -13.6, 2.6, E), near('camp', -1.4, 1.6, 0)];

const walls: Spot[] = [3.6, 7.6, 11.6, 15.6].flatMap((from): Spot[] => [
  [...along(from), GATE],
  [...along(-from), GATE],
]);

/** 월드에 건물과 소품을 놓는다. 모델은 한 번에 그릴 수 있게 묶고, 움직이는 부분은 이름으로 꺼내 쓴다. */
export class Landmarks {
  readonly group = new Group();
  /** 이름으로 찾는 모델의 부분 */
  readonly parts = new Map<string, Object3D>();
  /** layout의 이름으로 찾는, 땅에 놓인 자리 */
  readonly spots = new Map<LayoutName, Group>();
  /** 밤에 주변을 비추는 등불의 자리 */
  readonly lights: Lamp[] = [];
  private readonly waiting = new Map<string, ((node: Object3D) => void)[]>();
  private readonly ready = new Set<string>();

  constructor(
    private readonly terrain: Terrain,
    private readonly material: MeshStandardMaterial,
    /** 빛이 비치는 천 */
    private readonly cloth: MeshStandardMaterial,
  ) {
    for (const name of Object.keys(layout) as LayoutName[]) {
      const [x, z, heading, up = 0] = layout[name];
      const group = new Group();
      group.position.set(x, afloat[name] ?? terrain.land.heightAt(x, z) + up, z);
      group.rotation.y = heading;
      // 말판이 잘 보이도록 멍석은 조금 크게 깐다.
      if (name === 'yut') group.scale.setScalar(1.5);
      group.updateMatrixWorld(true);
      this.spots.set(name, group);
      this.group.add(group);
    }
    this.solid();
    // 등불은 모두 밤에 주변을 비춘다.
    for (const [spots, height, color, power, reach] of [[lamps, 3.2, '#ffc98a', 14, 13], [lanterns, 2, '#ff9a6a', 6, 8], [stoneLanterns, 0.85, '#ffb878', 5, 7]] as const) {
      for (const [x, z] of spots) this.lights.push({ at: new Vector3(x, terrain.land.heightAt(x, z) + height, z), color, power, reach });
    }
    for (const [name, x, y, z, power] of [['cafe', 0, 2.2, 3.4, 16], ['homeA', 0, 1.6, 2.4, 9], ['homeB', 0, 1.6, 2.4, 9], ['bun', 0, 1.7, 0.9, 10], ['soup', 0, 1.7, 1, 10], ['belfry', 0, 3.6, 0, 16], ['gazebo', 0, 3.2, 0, 16], ['palace', 0, 2.6, 1.2, 22]] as const) {
      this.lights.push({ at: this.at(name, x, y, z), color: name === 'palace' ? '#9fd4ff' : '#ffc081', power, reach: 13 });
    }
  }

  /** 모델이 도착하기 전에도 길이 바뀌지 않도록 벽과 바닥을 먼저 놓는다. */
  private solid(): void {
    const { terrain } = this;
    const box = (name: LayoutName, dx: number, dz: number, hx: number, hz: number, turn = 0) => {
      const at = this.at(name, dx, 0, dz);
      terrain.add([{ type: 'box', x: at.x, z: at.z, hx, hz, ry: layout[name][2] + turn }]);
    };
    const post = (name: LayoutName, dx: number, dz: number, r: number) => {
      const at = this.at(name, dx, 0, dz);
      terrain.add([{ type: 'circle', x: at.x, z: at.z, r }]);
    };
    const deck = (name: LayoutName, dx: number, dz: number, hx: number, hz: number, up: number, rise?: number) => {
      const at = this.at(name, dx, up, dz);
      terrain.addDeck({ x: at.x, z: at.z, hx, hz, ry: layout[name][2], y: at.y, rise });
    };
    box('cafe', -3, -0.6, 1.5, 2.2);
    box('cafe', 3, -0.6, 1.5, 2.2);
    box('cafe', 0, -1.4, 1.5, 1.4);
    for (const x of [-4.4, -1.5, 1.5, 4.4]) post('cafe', x, 2.6, 0.16);
    deck('cafe', 0, 2.05, 4.6, 0.82, 0.5);
    deck('cafe', 0, 3.1, 2.4, 0.26, 0.2);
    for (const home of ['homeA', 'homeB'] as const) {
      box(home, 0, 0, 3.4, 1.55);
      deck(home, 0, 1.8, 3.2, 0.24, 0.5);
    }
    post('gate', -1.45, 0, 0.45);
    post('gate', 1.45, 0, 0.45);
    for (const [x, z, heading] of walls) terrain.add([{ type: 'box', x, z, hx: 2, hz: 0.38, ry: heading }]);

    deck('belfry', 0, 0, 4.25, 4.25, 0.9);
    deck('belfry', 0, 4.97, 1.18, 0.64, 0.86, -0.86);
    for (const x of [-2.95, -1.3, 1.3, 2.95]) for (const z of [-2.95, 2.95]) post('belfry', x, z, 0.24);
    for (const z of [-1.3, 1.3]) for (const x of [-2.95, 2.95]) post('belfry', x, z, 0.24);
    post('belfry', 0, 0, 0.92);

    for (const x of [-5.2, 5.2]) for (const z of [-1.9, 1.9]) post('ferris', x, z, 0.5);
    deck('ferris', 0, 0, 3.9, 1.65, 0.25);
    box('bun', 0, 0, 1.15, 0.6);
    box('soup', 0, 0, 1.2, 0.7);
    post('lighthouse', 0, 0, 2.95);
    post('dome', 0, 0, 3.5);
    deck('dome', 0, 4.7, 2.6, 1.32, 0.45);
    post('telescope', 0, 0, 0.42);
    box('onsen', 0, 0.35, 1.9, 1.25);
    deck('onsen', 0, -1.25, 1.3, 0.36, 0.3);
    for (const x of [-4, 4]) box('palace', x, 0, 2.4, 2.9);
    deck('gazebo', 0, 0, 2.75, 2.75, 0.25);
    for (let i = 0; i < 8; i++) {
      const angle = Math.PI / 8 + (i * Math.PI) / 4;
      post('gazebo', Math.sin(angle) * 2.62, Math.cos(angle) * 2.62, 0.24);
      if (i % 4 !== 3) {
        const middle = angle + Math.PI / 8;
        const at = this.at('gazebo', Math.sin(middle) * 2.5, 0, Math.cos(middle) * 2.5);
        terrain.add([{ type: 'box', x: at.x, z: at.z, hx: 0.85, hz: 0.12, ry: layout.gazebo[2] + middle }]);
      }
    }
    for (const x of [-1.6, 1.6]) post('torii', x, 0, 0.24);
    box('rack', 0, 0, 1.05, 0.3);
    post('grapes', 0, 0, 0.42);
    post('blossom', 0, 0, 0.35);
    box('hay', 0, 0, 1.1, 0.7);
    post('mailbox', 0, 0, 0.28);
    post('soban', 0, 0, 0.5);
    post('tea', 0, 0, 0.42);
    post('brazier', 0, 0, 0.42);
    post('bonfire', 0, 0, 0.55);
    post('signpost', 0, 0, 0.12);
    // 공항은 가운데로 걸어서 지나갈 수 있다.
    deck('terminal', 0, 0.5, 8.4, 5.1, 0.15);
    for (const z of [-4, 4]) for (const x of [-4.3, 4.3]) box('terminal', x, z, 3.3, 0.14);
    for (const x of [-7.5, 7.5]) box('terminal', x, 0, 0.14, 4);
    box('terminal', 3.2, -2.2, 1.05, 0.4);
    box('terminal', -4, -1.8, 1.1, 0.35);
    post('terminal', 9.55, -1.6, 1.5);
    for (const x of [-5.4, 5.4]) post('terminal', x, 4.95, 0.22);
    for (const x of [-1.75, 1.75]) post('terminal', x, 5.2, 0.16);
    box('plane', 0, 0, 1.7, 9.6);
    box('plane', 3.4, 6.22, 1.7, 0.6);
    post('windsock', 0, 0, 0.12);
    box('office', 0, 0, 4.6, 3.1);
    deck('office', 0, 0.3, 4.75, 4.3, 0.15);
    deck('pier', 0, 0, 2.5, 13, 0.9);
    for (const x of [-2.45, 2.45]) box('pier', x, 0, 0.12, 13);
    box('pier', 0, 13.1, 2.5, 0.12);
    for (const name of (Object.keys(buildings) as (keyof typeof buildings)[]).filter(isOpen)) box(name, 0, -buildings[name][1] / 2 - 0.1, buildings[name][0] / 2, buildings[name][1] / 2 - 0.1);
    for (const [x, z, heading] of fences) terrain.add([{ type: 'box', x, z, hx: 1.2, hz: 0.1, ry: heading }]);
    for (const [x, z] of [...lamps, ...lanterns, ...stoneLanterns]) terrain.add([{ type: 'circle', x, z, r: 0.18 }]);
    for (const [x, z, heading] of [...benches, ...seatsAround]) terrain.add([{ type: 'box', x: x - Math.sin(heading) * 0.12, z: z - Math.cos(heading) * 0.12, hx: 0.75, hz: 0.16, ry: heading }]);
  }

  /** layout에 놓인 물건을 기준으로 한 자리의 월드 좌표 */
  at(name: LayoutName, x: number, y: number, z: number): Vector3 {
    const group = this.spots.get(name) as Group;
    return new Vector3(x, y, z).applyMatrix4(group.matrixWorld);
  }

  /** layout에 놓인 물건의 앞면이 바라보는 방향 */
  heading(name: LayoutName): number {
    return (this.spots.get(name) as Group).rotation.y;
  }

  /** 모델의 부분이 도착하면 부른다. 이미 있으면 바로 부른다. */
  when(name: string, use: (node: Object3D) => void): void {
    const node = this.parts.get(name);
    if (node && this.ready.has(name)) use(node);
    else this.waiting.set(name, [...(this.waiting.get(name) ?? []), use]);
  }

  /** 이름이 같은 모델의 복사본. 아직 내려받는 중이면 빈 묶음에 나중에 채운다. */
  copy(name: string): Group {
    const group = new Group();
    this.when(name, (node) => {
      const inner = node.clone();
      if (inner.type === 'Object3D' || inner.type === 'Group') inner.position.set(0, 0, 0);
      group.add(inner);
    });
    return group;
  }

  /** 모델을 차례로 내려받아 놓는다. */
  async load(assets: Assets): Promise<void> {
    await Promise.all(
      FILES.map(async (file) => {
        const nodes = dress(await assets.model(`${file}.glb`), this.material);
        for (const [name, node] of nodes) this.parts.set(name, node);
        this.place(file);
        for (const name of nodes.keys()) {
          this.ready.add(name);
          for (const use of this.waiting.get(name) ?? []) use(this.parts.get(name) as Object3D);
          this.waiting.delete(name);
        }
      }),
    );
    // 건물의 겉모습은 파일 하나에 하나씩 있다.
    await Promise.all(
      (Object.keys(buildings) as (keyof typeof buildings)[]).filter((name) => isOpen(name) && assets.has(`front-${name}.glb`)).map(async (name) => {
        const { scene } = await assets.model(`front-${name}.glb`);
        dress({ scene }, this.material);
        this.spots.get(name)?.add(scene);
      }),
    );
  }

  /** at은 그 자리에서 조금 옮겨 놓을 때 쓰는 [x, y, z, 방향] */
  private put(name: string, where: LayoutName, at?: [number, number, number, number?]): void {
    const node = this.parts.get(name);
    if (!node) return;
    if (!at) {
      this.spots.get(where)?.add(node);
      return;
    }
    const holder = new Group();
    holder.position.set(at[0], at[1], at[2]);
    holder.rotation.y = at[3] ?? 0;
    holder.add(node);
    this.spots.get(where)?.add(holder);
  }

  private sign(text: string, where: LayoutName, [x, y, z]: [number, number, number], width: number, height: number, back = '#fff6e3', color = '#2a3350'): void {
    const board = createSign(text, { width, height, back, color, size: 0.6 });
    board.position.set(x, y, z);
    this.spots.get(where)?.add(board);
  }

  /** 물건을 나무 받침 위에 올린다. */
  private lift(name: 'soban', height: number): void {
    const node = this.parts.get(name);
    if (!node) return;
    node.position.y += height;
    const stand = new Mesh(new BoxGeometry(1.25, height, 0.95).translate(0, height / 2, 0), tune(new MeshStandardMaterial({ color: '#c4966a', roughness: 0.8 }), undefined, 'plain'));
    stand.castShadow = stand.receiveShadow = true;
    this.spots.get(name)?.add(stand);
  }

  /** 같은 물건 여러 개를 한 번에 그린다. */
  many(name: string, spots: Spot[], shadow = true): InstancedMesh | null {
    let mesh: Mesh | null = null;
    const node = this.parts.get(name);
    node?.updateWorldMatrix(true, true);
    node?.traverse((child) => {
      if (child instanceof Mesh) mesh ??= child;
    });
    if (!mesh) return null;
    const source = mesh as Mesh;
    const instanced = new InstancedMesh(source.geometry, this.material, spots.length);
    const matrix = new Matrix4();
    const up = new Vector3(0, 1, 0);
    spots.forEach(([x, z, heading, height = 0], i) => {
      matrix.compose(new Vector3(x, this.terrain.land.heightAt(x, z) + height, z), new Quaternion().setFromAxisAngle(up, heading), new Vector3(1, 1, 1));
      instanced.setMatrixAt(i, matrix.multiply(source.matrixWorld));
    });
    instanced.castShadow = shadow;
    instanced.receiveShadow = true;
    instanced.computeBoundingSphere();
    this.group.add(instanced);
    return instanced;
  }

  private place(file: File): void {
    switch (file) {
      case 'hanok': {
        this.put('hanok-cafe', 'cafe');
        const home = this.parts.get('hanok-home');
        if (home) this.spots.get('homeB')?.add(home.clone());
        this.put('hanok-home', 'homeA');
        this.put('hanok-gate', 'gate');
        this.many('hanok-wall', walls);
        this.many('lantern-post', lanterns);
        break;
      }
      case 'belfry':
        this.put('belfry', 'belfry');
        break;
      case 'ferris':
        this.put('ferris-stand', 'ferris');
        this.put('ferris-wheel', 'ferris');
        break;
      case 'market':
        this.put('stall-bun', 'bun');
        this.put('stall-soup', 'soup');
        this.put('mailbox', 'mailbox');
        this.put('signpost', 'signpost');
        this.many('string-lights', strings, false);
        this.many('bench', [...benches, ...seatsAround]);
        this.many('lamp-post', lamps);
        this.many('crate', [near('harbor', -6, -10.2, 0.2), near('harbor', -5.6, -9.6, 0.9), near('harbor', -14.6, -6.4, 0.4), near('village', -16, 8.4, 0.2)]);
        break;
      case 'table':
        this.put('soban', 'soban');
        this.lift('soban', 0.34);
        this.put('yut-mat', 'yut');
        this.put('tea-table', 'tea');
        break;
      case 'spa':
        this.put('onsen', 'onsen');
        this.put('brazier', 'brazier');
        this.many('snow-lantern', stoneLanterns);
        break;
      case 'balloon':
        for (const part of ['balloon-envelope', 'balloon-basket', 'balloon-flame']) this.put(part, 'balloon');
        this.parts.get('balloon-envelope')?.traverse((node) => {
          if (node instanceof Mesh) node.material = this.cloth;
        });
        break;
      case 'farm':
        this.many('fence', fences);
        this.put('hay', 'hay');
        break;
      case 'abroad':
        this.put('gate', 'torii');
        this.put('fortune-rack', 'rack');
        this.put('ice-palace', 'palace');
        this.put('gazebo', 'gazebo');
        this.put('grape-table', 'grapes');
        this.put('blossom-tree', 'blossom');
        this.many('ice-block', iceSeats);
        break;
      case 'lighthouse':
        this.put('lighthouse', 'lighthouse');
        break;
      case 'airport':
        this.sign('둘만의 새해 공항', 'terminal', [0, 3.07, 5.31], 3.24, 0.48);
        this.put('airport', 'terminal');
        this.put('gate-desk', 'terminal', [3.2, 0.15, -2.2]);
        this.put('lounge-seat', 'terminal', [-4, 0.15, -1.8, Math.PI]);
        this.put('departure-board', 'terminal', [0, 4.28, -1]);
        this.put('suitcase', 'terminal', [1.9, 0.15, -1.1, 0.5]);
        this.put('windsock', 'windsock');
        this.many('runway-light', Array.from({ length: 24 }, (_, i): Spot => [RUNWAY.x + (i % 2 ? 9 : -9), RUNWAY.north + 4 + Math.floor(i / 2) * 11.6, 0]), false);
        break;
      case 'plane': {
        for (const part of ['plane', 'plane-gear', 'plane-stairs', 'plane-fan']) this.put(part, 'plane');
        break;
      }
      case 'port':
        this.sign('여객선 타는 곳', 'office', [0, 2.74, 4.62], 2.24, 0.44);
        this.sign('표 사는 곳', 'office', [-2.68, 2.47, 3.08], 1.3, 0.24);
        this.put('pier', 'pier');
        this.put('port-office', 'office');
        this.put('lifebuoy', 'pier', [-2.32, 1.55, 3.2, Math.PI / 2]);
        break;
      case 'ship':
        for (const part of ['ship', 'ship-gate-l', 'ship-gate-r']) this.put(part, 'ship');
        break;
      case 'observatory':
        this.put('observatory', 'dome');
        this.put('telescope-base', 'telescope');
        break;
    }
  }
}

export { iceSeats };
