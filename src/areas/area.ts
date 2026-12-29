import { BackSide, BoxGeometry, BufferAttribute, BufferGeometry, Color, DataTexture, DataUtils, Group, HalfFloatType, InstancedMesh, LinearFilter, Matrix4, Mesh, MeshBasicMaterial, Quaternion, RedFormat, Scene, ShaderMaterial, Vector3, type Material, type Object3D } from 'three';
import type { Activity, Stage } from '../game/activity';
import type { Bench, Rest } from '../game/rest';
import { air } from '../world/air';
import type { Indoor } from '../world/daylight';
import { createFire, createMotes, createSmoke } from '../world/effects';
import type { Lamp } from '../world/night-lights';
import { dress } from '../world/props';
import { createBoard, createSign, type Board, type BoardOptions, type Draw, type SignOptions } from '../world/sign';
import { createDome } from '../world/sky';
import { surface } from '../world/surfaces';
import { Terrain, type Land } from '../world/terrain';
import { createWater } from '../world/water';
import { Doings, type Doing } from './doing';
import { originOf } from './slots';

/** 방이나 나라 안의 좌표. x, y(높이), z이고 단위는 m이다. */
export type Point = readonly [number, number, number];

/** 네모난 범위. [x 최소, x 최대, z 최소, z 최대] */
export type Rect = readonly [number, number, number, number];

export interface AreaInfo {
  id: string;
  name: string;
  /** room은 건물 안, land는 다른 나라, ride는 비행기나 배 안 */
  kind: 'room' | 'land' | 'ride';
  slot: number;
}

export type Build = (area: Area) => Promise<void> | void;

export interface Exit {
  at: Point;
  label: string;
  act: () => void;
}

export interface GroundOptions {
  /** 땅의 크기(m) */
  width: number;
  depth: number;
  /** 한 칸의 크기. 작을수록 매끄럽다. */
  cell?: number;
  /** 땅의 높이. 0보다 낮은 곳은 물에 잠긴다. */
  height: (x: number, z: number) => number;
  /** 그 자리의 색과 표면 */
  paint: (x: number, z: number, y: number) => { color: string; layer?: keyof typeof surface | 'none'; rough?: number };
  /** 물을 둔다. */
  sea?: boolean;
}

/** 카메라가 벽 밖으로 나갈 수 있는 거리(m) */
const OUTSIDE = 0.9;

/** 방에 구워 둔 빛으로 둘레의 풍경을 찍을 때 쓰는 가벼운 재질 */
let probe: ShaderMaterial | null = null;
const probeMaterial = (): ShaderMaterial =>
  (probe ??= new ShaderMaterial({
    uniforms: air,
    vertexShader: /* glsl */ `
attribute vec4 color, _surf, _light;
varying vec3 vOut;
uniform float uRoomLamps, uRoomGlow;
uniform vec3 uRoomSky;
void main() {
  vOut = color.rgb * (_light.rgb * _light.rgb * 4.0 * uRoomLamps + _light.a * _light.a * uRoomSky) + color.rgb * _surf.b * (0.25 + 5.5 * uRoomGlow);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`,
    fragmentShader: /* glsl */ `
varying vec3 vOut;
void main() { gl_FragColor = vec4(min(vOut, vec3(6.0)), 1.0); }`,
  }));

/**
 * 건물 안의 방, 다른 나라, 비행기 안처럼 섬과 따로 떨어진 곳.
 * 만드는 쪽에서는 모두 이곳의 좌표(가운데가 0, 0, 0)로 적고, 나머지는 여기에서 월드 좌표로 바꾼다.
 */
export class Area {
  readonly group = new Group();
  /** 월드 좌표를 그대로 쓰는 연기와 불꽃 */
  readonly effects = new Group();
  readonly lamps: Lamp[] = [];
  readonly activities: Activity[] = [];
  readonly doings: Doings;
  readonly terrain: Terrain<Land>;
  readonly exits: Exit[] = [];
  /** 방이면 방의 빛, 바깥이면 null */
  readonly indoor: Indoor | null;
  /** 들어와서 서는 자리와 바라보는 방향 */
  arrive: readonly [number, number, number] = [0, 0, 0];
  /** 카메라가 머무는 상자. [x 최소, x 최대, z 최소, z 최대, 천장 높이] */
  cage: readonly (readonly [number, number, number, number, number])[] = [];
  /** 걸어 다닐 수 있는 네모들. 비어 있으면 어디든 갈 수 있다. */
  walk: readonly Rect[] = [];
  /** 다른 나라에 닿는 비행기와 배의 길. eye에서 바라본다. */
  flight: { from: Point; to: Point; eye: Point } = { from: [-170, 74, 90], to: [120, 12, -70], eye: [-8, 7, 66] };
  sail: { from: Point; to: Point; eye: Point } | null = null;
  /** 돌아가는 비행기나 배를 타는 자리 */
  gate: Point | null = null;
  /** 모델에 빛을 구워 두지 않은 방에서, 두 사람을 비추는 천장, 벽, 바닥의 빛 */
  shell: { top: string; side: string; floor: string } | null = null;
  /** 미니맵에 그리는 그림과 그 범위 */
  sketch: { canvas: HTMLCanvasElement; rect: Rect } | null = null;
  /** 바깥에서 눈이 쌓인 정도와 얼음 위인지 */
  snow: (x: number, z: number) => number = () => 0;
  ice: (x: number, z: number) => boolean = () => false;
  /** 파도 소리의 크기. 0에서 1 사이이다. */
  waves = 0;
  /** 안개의 짙기. 1이 보통이다. */
  mist = 1;
  /** 다른 나라에 닿는 시각(분). 둘이 함께 왔거나 혼자이면 이 시각으로 맞춘다. */
  hour: number | null = null;
  /** 바닥을 밟을 때 나는 소리 */
  floor: 'stone' | 'snow' | 'sand' = 'stone';
  private readonly origin: Vector3;
  private readonly updaters: ((dt: number, time: number) => void)[] = [];
  private readonly benches: Bench[] = [];
  private readonly solids: Rect[] = [];
  private readonly rounds: [number, number, number][] = [];
  private land: (x: number, z: number) => number = () => 0;
  private lampGoal = 1;
  private lampPace = 1.4;
  private seen = { lamps: -1, sky: -1, since: 9 };

  constructor(
    readonly info: AreaInfo,
    readonly stage: Stage,
    private readonly rest: Rest,
  ) {
    // 자리 번호가 -1이면 섬이다. 원점이 (0, 0, 0)이고 섬의 땅을 그대로 쓴다.
    const island = info.slot < 0;
    const { x, z } = island ? { x: 0, z: 0 } : originOf(info.slot);
    this.origin = new Vector3(x, 0, z);
    this.group.position.copy(this.origin);
    this.group.updateMatrixWorld(true);
    this.indoor = info.kind === 'land' ? null : { lamps: 1, sky: 1, reflection: null, fill: new Color('#ffe9d2') };
    this.terrain = island ? (stage.world.terrain as unknown as Terrain<Land>) : new Terrain<Land>({ heightAt: (px, pz) => this.land(px - x, pz - z) }, (px, pz) => this.walkable(px - x, pz - z));
    if (!island) {
      this.terrain.cage = (goal, focus) => this.confine(goal, focus);
      stage.world.terrain.patches.set(info.slot, this.terrain);
    }
    this.doings = new Doings(this);
    this.activities.push(this.doings);
  }

  set visible(visible: boolean) {
    this.group.visible = this.effects.visible = visible;
  }

  // 좌표

  /** 이곳의 좌표를 월드 좌표로 바꾼다. */
  at(x: number, y: number, z: number): Vector3 {
    return new Vector3(this.origin.x + x, this.origin.y + y, this.origin.z + z);
  }

  /** 월드 좌표를 이곳의 좌표로 바꾼다. */
  local(at: { x: number; z: number }): { x: number; z: number } {
    return { x: at.x - this.origin.x, z: at.z - this.origin.z };
  }

  snowy(x: number, z: number): number {
    return this.snow(x - this.origin.x, z - this.origin.z);
  }

  icy(x: number, z: number): boolean {
    return this.ice(x - this.origin.x, z - this.origin.z);
  }

  private walkable(x: number, z: number): boolean {
    return this.walk.length === 0 || this.walk.some(([x0, x1, z0, z1]) => x > x0 && x < x1 && z > z0 && z < z1);
  }

  /** 카메라를 상자 안에 가둔다. 방이 여럿이면 보고 있는 방의 상자를 쓴다. */
  private confine(goal: Vector3, focus: Vector3): void {
    const at = this.local(focus);
    const box = this.cage.find(([x0, x1, z0, z1]) => at.x > x0 - 0.5 && at.x < x1 + 0.5 && at.z > z0 - 0.5 && at.z < z1 + 0.5);
    if (!box) return;
    const [x0, x1, z0, z1, top] = box;
    // 벽은 안쪽 면만 그리므로 조금 밖으로 나가도 안이 보인다.
    const west = x0 + this.origin.x - OUTSIDE;
    const east = x1 + this.origin.x + OUTSIDE;
    const north = z0 + this.origin.z - OUTSIDE;
    const south = z1 + this.origin.z + OUTSIDE;
    const wide = Math.max(0, west - goal.x, goal.x - east, north - goal.z, goal.z - south);
    goal.x = Math.max(west, Math.min(east, goal.x));
    goal.z = Math.max(north, Math.min(south, goal.z));
    // 더 물러설 수 없으면 그만큼 위로 올라가서 두 사람이 화면에 남게 한다.
    goal.y = Math.min(top, goal.y + wide * 0.24);
  }

  /** eye에서 look의 반대쪽으로 물러설 수 있는 정도. 벽 뒤의 선반이나 기둥에 가리지 않게 방 안에 머문다. */
  room(eye: Point, look: Point, most: number): number {
    const slack = 0.2;
    const box = this.cage.find(([x0, x1, z0, z1]) => look[0] > x0 && look[0] < x1 && look[2] > z0 && look[2] < z1);
    if (!box) return most;
    let back = most;
    for (const [at, to, low, high] of [[eye[0], look[0], box[0] - slack, box[1] + slack], [eye[2], look[2], box[2] - slack, box[3] + slack]]) {
      const step = at - to;
      if (step > 0.01) back = Math.min(back, (high - at) / step);
      else if (step < -0.01) back = Math.min(back, (low - at) / step);
    }
    return Math.max(0, back);
  }

  // 모델

  /**
   * public/models의 파일을 불러와서 이름별로 돌려준다.
   * 빛을 구워 둔 부분은 방의 빛으로, 나머지는 보통 소품처럼 그린다.
   */
  async model(file: string): Promise<Map<string, Object3D>> {
    const { materials, assets } = this.stage.world;
    return dress(await assets.model(`${file}.glb`), this.indoor ? materials.indoor : materials.prop, true, materials.baked);
  }

  /** 이곳에 물건을 놓는다. */
  put<T extends Object3D>(object: T, x = 0, y = 0, z = 0, heading = 0): T {
    const holder = object as Object3D;
    if (object.parent || object instanceof Mesh) {
      // 압축한 모델은 노드의 위치에 보정값이 들어 있으므로 묶음에 넣어서 옮긴다.
      const group = new Group();
      group.add(object);
      group.position.set(x, y, z);
      group.rotation.y = heading;
      this.group.add(group);
      return object;
    }
    holder.position.set(x, y, z);
    holder.rotation.y = heading;
    this.group.add(holder);
    return object;
  }

  /** 모델의 복사본을 묶음에 넣어서 놓고, 그 묶음을 돌려준다. */
  place(node: Object3D | undefined, x: number, y: number, z: number, heading = 0, scale = 1): Group {
    const holder = new Group();
    if (node) holder.add(node.clone());
    holder.position.set(x, y, z);
    holder.rotation.y = heading;
    holder.scale.setScalar(scale);
    this.group.add(holder);
    return holder;
  }

  /** 같은 모델 여러 개를 한 번에 그린다. spots는 [x, y, z, 방향, 크기] */
  many(node: Object3D | undefined, spots: readonly (readonly [number, number, number, number?, number?])[], shadow = true): Group {
    const holder = new Group();
    this.group.add(holder);
    if (!node) return holder;
    node.updateWorldMatrix(true, true);
    const up = new Vector3(0, 1, 0);
    node.traverse((child) => {
      if (!(child instanceof Mesh)) return;
      const mesh = new InstancedMesh(child.geometry, child.material as Material, spots.length);
      const matrix = new Matrix4();
      spots.forEach(([x, y, z, heading = 0, scale = 1], i) => {
        matrix.compose(new Vector3(x, y, z), new Quaternion().setFromAxisAngle(up, heading), new Vector3(scale, scale, scale));
        mesh.setMatrixAt(i, matrix.multiply(child.matrixWorld));
      });
      mesh.castShadow = mesh.receiveShadow = shadow;
      mesh.computeBoundingSphere();
      holder.add(mesh);
    });
    return holder;
  }

  /** 글자를 적은 판. 앞면이 +z를 본다. */
  sign(text: string, options: SignOptions): Mesh {
    return createSign(text, options);
  }

  /** 그림을 그려서 붙이는 판. redraw로 다시 그린다. 앞면이 +z를 본다. */
  canvas(width: number, height: number, draw: Draw, options: BoardOptions = {}): Board {
    return createBoard(width, height, draw, options);
  }

  // 바닥과 벽

  /** 지나갈 수 없는 네모. hx, hz는 반쪽 길이 */
  box(x: number, z: number, hx: number, hz: number, heading = 0): void {
    this.terrain.add([{ type: 'box', x: x + this.origin.x, z: z + this.origin.z, hx, hz, ry: heading }]);
    const w = Math.abs(Math.cos(heading)) * hx + Math.abs(Math.sin(heading)) * hz;
    const d = Math.abs(Math.sin(heading)) * hx + Math.abs(Math.cos(heading)) * hz;
    this.solids.push([x - w, x + w, z - d, z + d]);
  }

  /** 지나갈 수 없는 둥근 기둥 */
  post(x: number, z: number, r: number): void {
    this.terrain.add([{ type: 'circle', x: x + this.origin.x, z: z + this.origin.z, r }]);
    this.rounds.push([x, z, r]);
  }

  /** 올라설 수 있는 평평한 면. rise가 있으면 +z 쪽으로 그만큼 높아지는 비탈이나 계단이다. */
  deck(x: number, z: number, hx: number, hz: number, y: number, rise = 0, heading = 0): void {
    this.terrain.addDeck({ x: x + this.origin.x, z: z + this.origin.z, hx, hz, ry: heading, y, rise });
  }

  /** 다른 나라의 땅과 바다를 만든다. */
  ground({ width, depth, cell = 2, height, paint, sea = false }: GroundOptions): Mesh {
    this.land = (x, z) => height(x, z);
    const columns = Math.round(width / cell);
    const rows = Math.round(depth / cell);
    const west = -(columns * cell) / 2;
    const north = -(rows * cell) / 2;
    const heights = new Float32Array((columns + 1) * (rows + 1));
    const colors = new Float32Array(heights.length * 3);
    const surfs = new Uint8Array(heights.length * 2);
    const color = new Color();
    const sketch = document.createElement('canvas');
    sketch.width = columns + 1;
    sketch.height = rows + 1;
    const context = sketch.getContext('2d') as CanvasRenderingContext2D;
    const image = context.createImageData(columns + 1, rows + 1);
    for (let j = 0; j <= rows; j++) {
      for (let i = 0; i <= columns; i++) {
        const k = j * (columns + 1) + i;
        const x = west + i * cell;
        const z = north + j * cell;
        const y = height(x, z);
        heights[k] = y;
        const { color: hex, layer = 'none', rough = 0.9 } = paint(x, z, y);
        color.set(hex).toArray(colors, k * 3);
        surfs[k * 2] = Math.round(rough * 255);
        surfs[k * 2 + 1] = layer === 'none' ? 255 : surface[layer];
        const shown = sea && y < -0.05 ? '#5f8fae' : hex;
        const rgb = Number.parseInt(new Color(shown).getHexString(), 16);
        image.data.set([rgb >> 16, (rgb >> 8) & 255, rgb & 255, 255], k * 4);
      }
    }
    context.putImageData(image, 0, 0);
    this.sketch = { canvas: sketch, rect: [west, -west, north, -north] };
    // 표면 번호는 칸마다 하나여야 하므로 삼각형마다 정점을 따로 둔다.
    const count = columns * rows * 6;
    const position = new Float32Array(count * 3);
    const tint = new Uint8Array(count * 4);
    const surf = new Uint8Array(count * 4);
    let n = 0;
    for (let j = 0; j < rows; j++) {
      for (let i = 0; i < columns; i++) {
        const a = j * (columns + 1) + i;
        const quad = [a, a + columns + 1, a + 1, a + 1, a + columns + 1, a + columns + 2];
        for (let k = 0; k < 6; k++) {
          const at = quad[k];
          position.set([west + (at % (columns + 1)) * cell, heights[at], north + Math.floor(at / (columns + 1)) * cell], n * 3);
          tint.set([toByte(colors[at * 3]), toByte(colors[at * 3 + 1]), toByte(colors[at * 3 + 2]), 255], n * 4);
          surf.set([surfs[at * 2], 0, 0, surfs[quad[k < 3 ? 0 : 5] * 2 + 1]], n * 4);
          n++;
        }
      }
    }
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', new BufferAttribute(position, 3));
    geometry.setAttribute('normal', new BufferAttribute(smoothNormals(position, height, cell), 3));
    geometry.setAttribute('color', new BufferAttribute(tint, 4, true));
    geometry.setAttribute('_surf', new BufferAttribute(surf, 4, true));
    const mesh = new Mesh(geometry, this.stage.world.materials.prop);
    mesh.receiveShadow = true;
    this.group.add(mesh);
    if (sea) {
      const half = new Uint16Array(heights.length);
      for (let i = 0; i < half.length; i++) half[i] = DataUtils.toHalfFloat(heights[i]);
      const texture = new DataTexture(half, columns + 1, rows + 1, RedFormat, HalfFloatType);
      texture.magFilter = texture.minFilter = LinearFilter;
      texture.needsUpdate = true;
      this.effects.add(createWater({ heights: texture, west: this.origin.x + west, north: this.origin.z + north, columns, rows, cell, x: this.origin.x, z: this.origin.z, reach: 3600 }));
    }
    return mesh;
  }

  /** 땅 없이 깊은 바다만 펼친다. 배 위의 장면에 쓴다. */
  openSea(depth = 9, y = 0): void {
    const half = new Uint16Array(4).fill(DataUtils.toHalfFloat(-depth));
    const texture = new DataTexture(half, 2, 2, RedFormat, HalfFloatType);
    texture.needsUpdate = true;
    const water = createWater({ heights: texture, west: this.origin.x, north: this.origin.z, columns: 1, rows: 1, cell: 1, x: this.origin.x, z: this.origin.z, reach: 3600 });
    water.position.y = y;
    this.effects.add(water);
  }

  // 놀거리와 효과

  /** 단계를 따라가며 함께 하는 놀거리를 더한다. */
  doing(doing: Doing): Doing {
    return this.doings.add(doing);
  }

  /** 나란히 앉아 쉬는 자리. y는 앉는 면의 높이이다. */
  bench({ seats, y, ...bench }: Omit<Bench, 'seats'> & { seats: [readonly [number, number], readonly [number, number]]; y: number }): void {
    const spot = ([x, z]: readonly [number, number]) => this.at(x, y - 0.37, z);
    const made: Bench = { ...bench, seats: [spot(seats[0]), spot(seats[1])] };
    this.benches.push(made);
    this.rest.add(made);
  }

  add(activity: Activity): void {
    this.activities.push(activity);
  }

  /** 주변을 비추는 등불. 가까운 몇 개만 실제로 비춘다. */
  lamp(x: number, y: number, z: number, options: Partial<Omit<Lamp, 'at'>> = {}): Lamp {
    const lamp: Lamp = { at: this.at(x, y, z), color: '#ffc081', power: 9, reach: 9, ...options };
    this.lamps.push(lamp);
    return lamp;
  }

  /** 김이나 연기. [x, y, z, 크기] */
  steam(spots: readonly (readonly [number, number, number, number])[]): Object3D {
    const smoke = createSmoke(spots.map(([x, y, z, size]) => ({ at: this.at(x, y, z), size })));
    this.effects.add(smoke);
    return smoke;
  }

  fire(x: number, y: number, z: number, scale = 1): Object3D {
    const fire = createFire(this.at(x, y, z), this.stage.world.scale);
    fire.scale.setScalar(scale);
    this.effects.add(fire);
    return fire;
  }

  /** 해 볼 만한 자리에 반짝임을 띄운다. 놀거리의 자리에는 저절로 생긴다. */
  shine(): void {
    const spots = [...this.doings.spots, ...this.benches.map(({ seats }) => seats[0].clone().lerp(seats[1], 0.5))];
    if (spots.length > 0) this.effects.add(createMotes(spots, this.stage.world.scale));
  }

  onUpdate(update: (dt: number, time: number) => void): void {
    this.updaters.push(update);
  }

  /** 전등의 밝기를 천천히 바꾼다. 0이면 창빛만 남는다. */
  dim(level: number, seconds = 1.2): void {
    this.lampGoal = level;
    this.lampPace = 1 / Math.max(0.05, seconds);
  }

  update(dt: number, time: number): void {
    for (const update of this.updaters) update(dt, time);
    const { indoor } = this;
    if (!indoor) return;
    const step = this.lampPace * dt;
    indoor.lamps += Math.max(-step, Math.min(step, this.lampGoal - indoor.lamps));
    this.reflect(dt);
  }

  /** 방의 빛이 달라졌으면 두 사람에게 비치는 풍경을 다시 찍는다. */
  private reflect(dt: number): void {
    const { indoor, seen } = this;
    if (!indoor) return;
    seen.since += dt;
    const { r, g, b } = air.uRoomSky.value;
    const sky = (r + g + b) * indoor.sky;
    if (seen.since < 0.4 || (Math.abs(indoor.lamps - seen.lamps) < 0.06 && Math.abs(sky - seen.sky) < 0.12 + 0.12 * seen.sky)) return;
    Object.assign(seen, { lamps: indoor.lamps, sky, since: 0 });
    const scene = new Scene();
    scene.add(createDome());
    this.group.updateMatrixWorld(true);
    if (this.shell) scene.add(softBox(this.shell, 0.35 + 0.65 * indoor.lamps, this.at(0, 1.4, 0)));
    this.group.traverse((node) => {
      if (!(node instanceof Mesh) || !node.geometry.hasAttribute('_light')) return;
      const copy = new Mesh(node.geometry, probeMaterial());
      copy.matrixAutoUpdate = false;
      copy.matrix.copy(node.matrixWorld);
      scene.add(copy);
    });
    const [x0, x1, z0, z1] = [...this.cage].sort((a, b) => (b[1] - b[0]) * (b[3] - b[2]) - (a[1] - a[0]) * (a[3] - a[2]))[0] ?? [-1, 1, -1, 1];
    indoor.reflection?.dispose();
    indoor.reflection = this.stage.world.daylight.capture(scene, this.at((x0 + x1) / 2, 1.5, (z0 + z1) / 2));
  }

  /** 미니맵에 쓸 그림. 방이면 걸어 다니는 바닥과 가구를 그린다. */
  drawing(): { canvas: HTMLCanvasElement; rect: Rect } | null {
    if (this.sketch || this.walk.length === 0) return this.sketch;
    const x0 = Math.min(...this.walk.map((rect) => rect[0])) - 1;
    const x1 = Math.max(...this.walk.map((rect) => rect[1])) + 1;
    const z0 = Math.min(...this.walk.map((rect) => rect[2])) - 1;
    const z1 = Math.max(...this.walk.map((rect) => rect[3])) + 1;
    const scale = Math.min(24, 420 / Math.max(x1 - x0, z1 - z0));
    const canvas = document.createElement('canvas');
    canvas.width = Math.ceil((x1 - x0) * scale);
    canvas.height = Math.ceil((z1 - z0) * scale);
    const context = canvas.getContext('2d') as CanvasRenderingContext2D;
    context.fillStyle = '#f1e2c4';
    for (const [a, b, c, d] of this.walk) context.fillRect((a - x0 - 0.3) * scale, (c - z0 - 0.3) * scale, (b - a + 0.6) * scale, (d - c + 0.6) * scale);
    context.fillStyle = '#c3a883';
    for (const [a, b, c, d] of this.solids) context.fillRect((a - x0) * scale, (c - z0) * scale, (b - a) * scale, (d - c) * scale);
    for (const [x, z, r] of this.rounds) {
      context.beginPath();
      context.arc((x - x0) * scale, (z - z0) * scale, r * scale, 0, 7);
      context.fill();
    }
    this.sketch = { canvas, rect: [x0, x1, z0, z1] };
    return this.sketch;
  }

  /** 다시 들어올 때까지 메모리를 비운다. */
  dispose(): void {
    const { world } = this.stage;
    world.terrain.patches.delete(this.info.slot);
    for (const bench of this.benches) this.rest.remove(bench);
    for (const activity of this.activities) activity.stop?.();
    this.indoor?.reflection?.dispose();
    const shared = new Set<Material>(Object.values(world.materials));
    for (const root of [this.group, this.effects]) {
      root.removeFromParent();
      root.traverse((node) => {
        if (!(node instanceof Mesh)) return;
        node.geometry.dispose();
        for (const material of [node.material].flat() as Material[]) {
          if (shared.has(material)) continue;
          (material as MeshBasicMaterial).map?.dispose();
          material.dispose();
        }
      });
    }
  }
}

/** 빛을 구워 두지 않은 방에서 둘레의 빛을 대신하는 상자 */
function softBox({ top, side, floor }: { top: string; side: string; floor: string }, level: number, at: Vector3): Mesh {
  const box = new Mesh(new BoxGeometry(6, 3, 6), [side, side, top, floor, side, side].map((color) => new MeshBasicMaterial({ color: new Color(color).multiplyScalar(level), side: BackSide, transparent: true, opacity: 0.86, toneMapped: false })));
  box.position.copy(at);
  box.updateMatrixWorld(true);
  return box;
}

const toByte = (value: number): number => Math.round(Math.max(0, Math.min(1, value)) * 255);

/** 삼각형을 나눠도 이어져 보이도록 높이 식에서 법선을 구한다. */
function smoothNormals(position: Float32Array, height: (x: number, z: number) => number, cell: number): Float32Array {
  const normal = new Float32Array(position.length);
  const n = new Vector3();
  const e = cell * 0.5;
  for (let i = 0; i < position.length; i += 3) {
    const x = position[i];
    const z = position[i + 2];
    n.set(height(x - e, z) - height(x + e, z), 2 * e, height(x, z - e) - height(x, z + e)).normalize().toArray(normal, i);
  }
  return normal;
}
