import {
  BufferAttribute,
  BufferGeometry,
  CircleGeometry,
  Color,
  ConeGeometry,
  CylinderGeometry,
  Euler,
  Group,
  InstancedMesh,
  LinearFilter,
  LinearMipmapLinearFilter,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  Object3D,
  OrthographicCamera,
  Quaternion,
  Scene,
  ShaderMaterial,
  SphereGeometry,
  Vector3,
  Vector4,
  WebGLRenderTarget,
} from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { Avatar } from '../../player/avatar';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { air, hazeChunk, outputChunk } from '../../world/air';
import { seeded } from '../../world/noise';
import { surface } from '../../world/surfaces';
import type { Area } from '../area';
import { bulbs, crowd, falling, gateway } from '../decor';
import { Shape } from '../plants';
import { Ride } from '../ride';

/** 돌길의 높이. 곤돌라가 다리 밑을 지나도록 다른 나라보다 조금 높다. */
const Y = 0.8;
/** 다리가 놓인 자리(x) */
const BRIDGE = -3;
const BRIDGE2 = -42;

/** 물길을 따라 들어가 가면 공방과 축제 광장을 지나고, 갯벌 건너 색색의 섬에서 노을을 보는 물의 도시 */
export default async (area: Area): Promise<void> => {
  const [nodes, boats] = await Promise.all([area.model('venice'), area.model('boats')]);
  const node = (name: string) => nodes.get(name) as Object3D;
  const { stage } = area;
  const { prop } = stage.world.materials;
  const { choose, mix, rhythm, timing, trace, write } = games(stage.sound);
  const random = seeded(32);

  area.hour = 17 * 60 + 11;
  area.arrive = [22.3, 1.1, -Math.PI / 2];
  area.walk = [
    [20.5, 30.2, -3.7, 8.0],
    [-23.4, 21, 4.45, 8.0],
    [BRIDGE - 1.15, BRIDGE + 1.15, -16.5, 5],
    [-19.2, 11.2, -38.2, -15.9],
    [-39, -23, 5.15, 6.85],
    [-61.2, -36.5, 3.4, 5.8],
    [BRIDGE2 - 1.15, BRIDGE2 + 1.15, -4.8, 4.8],
    [-61.2, -36.5, -5.8, -3.4],
  ];
  area.waves = 0.18;
  area.flight = { from: [120, 58, -76], to: [-120, 26, -34], eye: [-29, 7.5, 34] };

  // 땅. 물길은 깊이 파고, 가장자리는 돌로 쌓은 둑이 가린다.
  const town = (x: number, z: number) => x > -23.8 && x < 47 && z > -54 && z < 33 && !(x < 20.4 && Math.abs(z) < 4.3);
  const isle = (x: number, z: number) => x > -62.2 && x < -36.2 && Math.abs(z) < 16.2 && Math.abs(z) > 2.9;
  const height = (x: number, z: number) => (town(x, z) || isle(x, z) ? Y : -4);
  area.ground({
    width: 128,
    depth: 112,
    sea: true,
    height,
    paint: (x, z, y) => {
      if (y < 0) return { color: '#4d5b58', layer: 'stone' };
      const worn = 0.5 + 0.5 * Math.sin(x * 0.7) * Math.cos(z * 0.9);
      return { color: isle(x, z) ? (worn > 0.6 ? '#b7a48f' : '#a99683') : worn > 0.6 ? '#ab9a8a' : '#9c8b7c', layer: 'stone' };
    },
  });

  // 물에 비칠 것들은 이 묶음에 모은다.
  const city = new Group();
  area.group.add(city);
  const join = (part: Group | Mesh) => city.add(part);

  // 둑
  const stone = new Shape();
  const bank = (x0: number, x1: number, z0: number, z1: number, edge: [number, number][]) => {
    const long = x1 - x0 > z1 - z0;
    const count = Math.max(1, Math.round((long ? x1 - x0 : z1 - z0) / 2.6));
    for (let k = 0; k < count; k++) {
      const w = long ? (x1 - x0) / count : x1 - x0;
      const d = long ? z1 - z0 : (z1 - z0) / count;
      const x = long ? x0 + w * (k + 0.5) : (x0 + x1) / 2;
      const z = long ? (z0 + z1) / 2 : z0 + d * (k + 0.5);
      stone.box([x, -2.6, z], [w + 0.01, 2.6 + Y - 0.1, d + 0.01], k % 3 ? '#93806f' : '#857363', 'stone');
      stone.box([x, Y - 0.1, z], [w - 0.03, 0.12, d - 0.03], k % 4 ? '#b3a292' : '#a69484', 'stone');
      // 물가의 하얀 갓돌과 물때가 낀 자리
      for (const [nx, nz] of edge) {
        const ex = x + nx * (w / 2 - 0.2);
        const ez = z + nz * (d / 2 - 0.2);
        const size = nx ? [0.46, d - 0.02] : [w - 0.02, 0.46];
        stone.box([ex + nx * 0.04, Y - 0.16, ez + nz * 0.04], [size[0], 0.22, size[1]], '#d6cdbb', 'stone');
        stone.box([ex + nx * 0.03, -0.6, ez + nz * 0.03], [size[0], 0.86, size[1]], '#4f5a45', 'stone');
      }
    }
  };
  bank(-24, 20, 4, 6.4, [[0, -1]]);
  bank(-24, 20, -6.4, -4, [[0, 1]]);
  bank(20, 22.4, -6.4, 6.4, [[-1, 0]]);
  bank(-24, -21.6, 6.4, 34, [[-1, 0]]);
  bank(-24, -21.6, -54, -6.4, [[-1, 0]]);
  bank(-21.6, 47, 31.8, 34, [[0, 1]]);
  for (const side of [-1, 1]) {
    bank(-62, -36, side > 0 ? 3 : -5.4, side > 0 ? 5.4 : -3, [[0, -side]]);
    bank(-62, -36, side > 0 ? 14 : -16.4, side > 0 ? 16.4 : -14, [[0, side]]);
    bank(-38.4, -36, side > 0 ? 5.4 : -14, side > 0 ? 14 : -5.4, [[1, 0]]);
    bank(-62.4, -60, side > 0 ? 5.4 : -14, side > 0 ? 14 : -5.4, [[-1, 0]]);
  }
  // 배 타는 계단
  for (let k = 0; k < 3; k++) stone.box([19.85 - k * 0.32, -1.2, -1.1], [0.34, 1.2 + Y - 0.2 * (k + 1), 2.6], '#c9bfad', 'stone');
  for (let k = 0; k < 2; k++) stone.box([-48.6, -1.2, -2.86 + k * 0.3], [2.4, 1.2 + Y - 0.22 * (k + 1), 0.32], '#c9bfad', 'stone');
  const banks = stone.mesh(prop);
  banks.castShadow = banks.receiveShadow = true;
  join(banks);

  // 물길 양쪽의 저택. 벽과 덧문의 색만 바꿔서 늘어놓는다.
  const hulks = new Shape();
  const houses: Record<string, { node: Object3D; spots: [number, number, number, number][] }> = {
    red: { node: repaint(node('palazzo-a'), {}), spots: [[-19.1, Y, -6.85, 0], [9.6, Y, 11.35, Math.PI]] },
    rose: { node: repaint(node('palazzo-a'), { wall: '#e39a86', brick: '#c9705a' }), spots: [[13.2, Y, -6.85, 0], [-9.6, Y, 11.35, Math.PI]] },
    ochre: { node: repaint(node('palazzo-b'), {}), spots: [[-9.55, Y, -6.85, 0], [19.2, Y, 11.35, Math.PI]] },
    cream: { node: repaint(node('palazzo-b'), { wall: '#f1dcae', shutter: '#3f6f86' }), spots: [[3.7, Y, -6.85, 0], [-19.2, Y, 11.35, Math.PI], [33.75, Y, -1.9, -Math.PI / 2]] },
    coral: { node: repaint(node('palazzo-b'), { wall: '#d9694c', shutter: '#e9e0cc' }), spots: [[22.8, Y, -6.85, 0], [0, Y, 11.35, Math.PI]] },
  };
  for (const { node: house, spots } of Object.values(houses)) {
    const row = area.many(house, spots, false);
    for (const wall of row.children) wall.receiveShadow = true;
    join(row);
    for (const [x, , z, turn] of spots) {
      area.box(x, z, 4.6, 2.85, turn);
      area.box(x + Math.sin(turn) * 3.3, z + Math.cos(turn) * 3.3, 1.75, 0.75, turn);
      hulks.box([x, 0, z], [8.8, 10.2, 5.5], '#000000', 'none', turn).box([x, 10.2, z], [6.4, 1.1, 3.6], '#000000', 'none', turn);
    }
  }

  // 작은 집들. 섬마을은 또렷한 색으로, 도시의 뒷골목은 흙빛으로 칠한다.
  const paints = ['#e8604f', '#f4b83a', '#3f93cf', '#5fb06a', '#ea86ad', '#9a6fc0', '#f2934a', '#35aaa4', '#f3dc6a', '#cf5b86'];
  const earth = ['#d9a06f', '#e7c48f', '#cf8a72', '#e9d6b2', '#c97a58', '#dcae7f'];
  const small: Home[] = [];
  const mineAt = 2;
  for (let k = 0; k < 5; k++) {
    small.push({ x: -39.5 - k * 4.9, z: -8.35, turn: 0, tall: k === 1 || k === 4, color: paints[(k * 3 + 1) % 10] });
    small.push({ x: -39.5 - k * 4.9, z: 8.35, turn: Math.PI, tall: k === 0 || k === 3, color: paints[(k * 3 + 6) % 10] });
    small.push({ x: -41 - k * 4.6, z: -13.2, turn: Math.PI, tall: k % 2 === 0, color: paints[(k * 7 + 2) % 10] });
    small.push({ x: -41 - k * 4.6, z: 13.2, turn: 0, tall: k % 2 === 1, color: paints[(k * 7 + 5) % 10] });
  }
  const mine = mineAt * 4;
  small[mine].color = '#e9e2d4';
  const back = (x: number, z: number, turn: number, tall: boolean) => small.push({ x, z, turn, tall, color: earth[Math.floor(random() * earth.length)] });
  for (let k = 0; k < 5; k++) {
    back(-21.8, -18.2 - k * 4.95, Math.PI / 2, k % 2 === 0);
    back(13.8, -18.2 - k * 4.95, -Math.PI / 2, k % 2 === 1);
  }
  for (const [x, tall] of [[1.7, true], [6.6, false], [11.5, true], [-7.4, true], [-12.3, false], [-17.2, true]] as const) back(x, -12.9, Math.PI, tall);
  for (const [z, tall] of [[6.4, true], [11.3, false]] as const) back(33.4, z, -Math.PI / 2, tall);
  for (const [x, tall] of [[-18, false], [-13, true], [12, false]] as const) back(x, -41.2, 0, tall);
  const near = small.length;
  for (let k = 0; k < 13; k++) if (random() > 0.12) back(-18.5 + k * 5, 17.6 + random() * 0.7, k % 2 ? 0 : Math.PI, random() > 0.35);
  for (let k = 0; k < 3; k++) for (let j = 0; j < 6; j++) if (random() > 0.24) back(21 + k * 6.4, -14 - j * 5.4, random() > 0.5 ? Math.PI / 2 : -Math.PI / 2, random() > 0.4);
  // 먼 섬
  for (const [x, z, n] of [[-168, 46, 6], [-176, -34, 7], [-120, -118, 6], [-96, 128, 5]] as const) for (let k = 0; k < n; k++) back(x + random() * 9, z + k * 5.4, Math.PI / 2, random() > 0.5);
  const homes = casas(area, small.slice(0, near), true);
  for (const { mesh } of homes) join(new Group().add(mesh));
  for (const { mesh } of casas(area, small.slice(near), false)) area.group.add(mesh);
  small.forEach(({ x, z, turn, tall }) => Math.abs(x) < 70 && hulks.box([x, 0, z], [4.8, Y + (tall ? 7.4 : 6), 4.5], '#000000', 'none', turn));
  // 집마다 상자 하나로 그림자를 드리운다. 화면에는 그리지 않는다.
  const hidden = new MeshBasicMaterial({ colorWrite: false, depthWrite: false });
  const shade = new Mesh(hulks.mesh(prop).geometry, hidden);
  shade.castShadow = true;
  shade.renderOrder = -5;
  area.group.add(shade);
  for (const { x, z, turn } of small.slice(0, near)) area.box(x, z, 2.45, 2.35, turn);

  // 다리 두 개와 갯벌을 건너는 나무다리
  join(area.many(node('canal-bridge'), [[BRIDGE, Y, 0, Math.PI / 2], [BRIDGE2, Y, 0, Math.PI / 2]]));
  for (const x of [BRIDGE, BRIDGE2]) {
    area.deck(x, 0, 1.25, 1.22, Y + 1.8);
    area.deck(x, -2.85, 1.25, 1.65, Y + 0.1, 1.72);
    area.deck(x, 2.85, 1.25, 1.65, Y + 0.1, 1.72, Math.PI);
    for (const side of [-1.42, 1.42]) area.box(x + side, 0, 0.14, 4.5);
    area.lamp(x + 1.41, Y + 4, 0.95, { power: 8, reach: 8 });
  }
  const timber = new Shape();
  for (let k = 0; k < 17; k++) timber.box([-36.9 + k * 0.96 - 0.9, Y - 0.08, 6], [0.9, 0.12, 2.1], k % 3 ? '#9a7a5a' : '#8a6b4d', 'wood');
  for (let k = 0; k < 6; k++) for (const z of [4.95, 7.05]) timber.cone([-37.4 + k * 2.86, -3, z], 0.13, 0.11, 3 + Y + 1.05, 7, () => '#6d543f', 'bark');
  for (const z of [4.95, 7.05]) for (const y of [0.55, 0.95]) timber.box([-30.2, Y + y, z], [14.6, 0.07, 0.07], '#7d6048', 'wood');
  const walkway = timber.mesh(prop);
  walkway.castShadow = walkway.receiveShadow = true;
  area.group.add(walkway);
  area.deck(-30.2, 6, 7.9, 1.05, Y + 0.05);

  // 줄무늬 말뚝과 매어 둔 배
  const poles: [number, number, number, number?, number?][] = [];
  for (const [x, z] of [[19.3, -3.5], [19.2, 3.5], [10.6, 3.35], [7.4, -2.9], [-13.6, 3.4], [-15.2, -2.8], [-24.8, -3.4], [-24.8, 3.6], [-35.4, 2.5], [-35.4, -2.6], [-50.2, 2.6], [-55.6, -2.6]] as const) poles.push([x, 0, z, x, 0.94 + 0.1 * Math.sin(x)]);
  join(area.many(node('striped-pole'), poles));
  const gondola = boats.get('gondola') as Object3D;
  join(area.many(gondola, [[3.6, 0, -2.5, Math.PI / 2], [-12.4, 0, -2.5, -Math.PI / 2 + 0.03], [-20.2, 0, 2.9, Math.PI / 2 - 0.02], [-52.8, 0, 1.95, Math.PI / 2]], false));

  // 가로등
  const post = new Shape().cone([0, 0, 0], 0.2, 0.15, 0.3, 8, () => '#c9bfae', 'stone').cone([0, 0.3, 0], 0.055, 0.04, 2.5, 7, () => '#26302e', 'metal').box([0, 2.62, 0], [0.62, 0.05, 0.05], '#26302e', 'metal').cone([0, 3.18, 0], 0.17, 0.02, 0.16, 6, () => '#26302e', 'metal');
  const flame = new Shape().cone([0, 2.8, 0], 0.09, 0.15, 0.38, 6, () => '#ffc890', 'none');
  for (const x of [-0.3, 0.3]) {
    post.cone([x, 2.98, 0], 0.13, 0.02, 0.12, 6, () => '#26302e', 'metal');
    flame.cone([x, 2.68, 0], 0.07, 0.115, 0.3, 6, () => '#ffc890', 'none');
  }
  const lights: [number, number, number, number?][] = [[17, Y, 4.75], [7.6, Y, 4.75], [-8.6, Y, 4.75], [-21.4, Y, 4.75], [29.4, Y, 2.2, Math.PI / 2], [-17, Y, -18], [9.4, Y, -18], [-17, Y, -36], [9.6, Y, -36], [-39, Y, -5.4], [-52, Y, -5.4], [-46.6, Y, 5.4], [-59.6, Y, 5.4]];
  area.many(post.mesh(prop), lights);
  area.many(flame.glow(prop, 0.8), lights, false);
  for (const [x, , z] of lights) {
    area.lamp(x, Y + 2.7, z, { power: 9, reach: 9 });
    area.post(x, z, 0.2);
  }

  // 문 앞의 꽃 화분
  const pots: [number, number, number, number?, number?][] = [[17.7, Y, 7.2], [20.8, Y, 7.4, 2], [30.1, Y, 5.1, 1], [30.2, Y, 1.4, 4], [28, Y, -3.4, 3, 0.85], [11.4, Y, 7.3, 5], [7.9, Y, 7.4, 1], [-1.9, Y, 7.3, 2], [-7.6, Y, 7.2, 3], [-11.7, Y, 7.2], [-21.4, Y, 7.3, 1], [-1.4, Y, -15.6, 4], [-4.7, Y, -15.6, 2], [-9, Y, -38, 1, 1.2], [0.6, Y, -38, 3, 1.2], [-47, Y, -5.6, 2, 0.8], [-51.7, Y, -5.6, 4, 0.8], [-44.6, Y, 5.7, 1, 0.8], [-54.2, Y, 5.7, 5, 0.8]];
  const pot = new Shape().cone([0, 0, 0], 0.22, 0.31, 0.42, 10, () => '#b5623f', 'concrete').cone([0, 0.4, 0], 0.34, 0.34, 0.09, 10, () => '#c4704a', 'concrete').ball([0, 0.72, 0], 0.4, 0.8, (_, i) => ['#4a7440', '#58854a', '#3f6638'][i % 3], 'grass', 5, 9, 0.16);
  for (let k = 0; k < 13; k++) pot.ball([Math.cos(k * 2.4) * (0.16 + 0.017 * k), 0.98 - k * 0.026, Math.sin(k * 2.4) * (0.16 + 0.017 * k)], 0.075, 0.9, () => ['#e23f5d', '#f07f9a', '#f6e7e0'][k % 3], 'none', 3, 6, 0.1);
  area.many(pot.mesh(prop), pots);
  for (const [x, , z] of pots) area.post(x, z, 0.36);

  // 골목 위의 빨랫줄과 전구
  bulbs(area, [
    [[BRIDGE - 1.8, Y + 4.4, -6.5], [BRIDGE + 1.8, Y + 4.4, -7.6], 0.4],
    [[BRIDGE - 1.8, Y + 4.4, -11], [BRIDGE + 1.8, Y + 4.4, -10], 0.4],
    [[-19.2, Y + 6.4, -17], [11.2, Y + 6.4, -37], 1.6],
    [[-19.2, Y + 6.4, -37], [11.2, Y + 6.4, -17], 1.6],
    [[-19.2, Y + 6.2, -27], [11.2, Y + 6.2, -27], 1.5],
  ], { colors: ['#ffd08a', '#ffe9c4', '#ffb26b'], gap: 0.7 });
  const linen = new Shape();
  for (const [z, y] of [[-8.6, 5.4], [-12.4, 6]] as const) {
    linen.box([BRIDGE, Y + y, z], [3.7, 0.02, 0.02], '#e8e2d6');
    ['#f4efe6', '#d9857a', '#8fb3cc', '#f0d59a', '#f4efe6'].forEach((color, k) => linen.box([BRIDGE - 1.35 + k * 0.66, Y + y - 0.62 - (k % 2) * 0.14, z], [0.5, 0.62 + (k % 2) * 0.14, 0.02], color, 'fabric'));
  }
  area.group.add(linen.mesh(prop));

  // 광장의 성당과 종탑, 우물
  const church = chapel(prop);
  church.position.set(-4.2, Y, -41.6);
  const tower = belfry(prop);
  tower.position.set(6.4, Y, -42);
  for (const part of [church, tower]) {
    part.castShadow = part.receiveShadow = true;
    area.group.add(part);
  }
  area.box(-4.2, -41.6, 6.2, 2.6);
  area.box(6.4, -42, 2.6, 2.6);
  const far = belfry(prop);
  far.position.set(-172, 0, -20);
  far.scale.setScalar(1.15);
  area.group.add(far);
  const plaza = new Shape();
  for (let k = 0; k < 7; k++) plaza.box([-19 + k * 5, Y - 0.02, -27], [0.34, 0.045, 22.4], '#d9d0c0', 'stone');
  for (let k = 0; k < 4; k++) plaza.box([-4, Y - 0.02, -37 + k * 6.6], [30.4, 0.05, 0.34], '#d9d0c0', 'stone');
  plaza.cone([-4, Y, -27], 1.5, 1.5, 0.16, 8, () => '#cfc5b3', 'stone').cone([-4, Y + 0.16, -27], 1.25, 1.25, 0.14, 8, () => '#d9d0c0', 'stone').cone([-4, Y + 0.3, -27], 0.66, 0.82, 0.8, 8, (up) => (up > 0.5 ? '#efe7d8' : '#d5cbb9'), 'stone').cone([-4, Y + 1.1, -27], 0.9, 0.86, 0.12, 8, () => '#f2ebdd', 'stone').cone([-4, Y + 1.2, -27], 0.72, 0.5, 0.1, 8, () => '#5a7466', 'metal');
  const square = plaza.mesh(prop);
  square.receiveShadow = square.castShadow = true;
  area.group.add(square);
  area.post(-4, -27, 1.5);

  // 광장의 긴 깃발
  const banners: Group[] = [];
  [[-13.4, -34, '#8f2333'], [5.4, -34, '#8f2333'], [-13.4, -20.4, '#24557a'], [5.4, -20.4, '#24557a']].forEach(([x, z, color]) => {
    const pole = new Shape().cone([0, 0, 0], 0.28, 0.2, 0.4, 8, () => '#cfc5b3', 'stone').cone([0, 0.4, 0], 0.08, 0.05, 6.6, 7, () => '#8a2a2a', 'wood').ball([0, 7.1, 0], 0.14, 1, () => '#d9a63c', 'metal', 4, 8, 0);
    const mast = pole.mesh(prop);
    mast.position.set(x as number, Y, z as number);
    area.group.add(mast);
    const cloth = new Shape().box([0.62, 3.6, 0], [1.1, 3.1, 0.03], color as string, 'fabric').box([0.62, 3.5, 0], [1.16, 0.14, 0.035], '#d9a63c', 'fabric').box([0.62, 5.2, 0], [0.5, 0.5, 0.05], '#d9a63c', 'fabric', 0);
    const flag = new Group();
    flag.add(cloth.mesh(prop));
    flag.position.set(x as number, Y, z as number);
    area.group.add(flag);
    banners.push(flag);
    area.post(x as number, z as number, 0.35);
  });

  // 가면 공방
  const table = area.place(node('mask-table'), 4.8, Y, 5.6, Math.PI);
  area.box(4.8, 5.6, 0.85, 0.42);
  const stall = new Shape();
  for (const [x, z] of [[2.5, 4.85], [7.1, 4.85], [2.5, 7.5], [7.1, 7.5]]) {
    stall.cone([x, Y, z], 0.055, 0.045, 2.95, 7, () => '#6b4a33', 'wood');
    area.post(x, z, 0.12);
  }
  for (let k = 0; k < 9; k++) {
    const color = k % 2 ? '#f4ead6' : '#a83244';
    stall.box([2.55 + k * 0.5625, Y + 2.95, 6.15], [0.5625, 0.06, 2.95], color, 'fabric').box([2.55 + k * 0.5625, Y + 2.7, 4.68], [0.5625, 0.28 - (k % 2) * 0.06, 0.04], color, 'fabric');
  }
  stall.box([4.8, Y + 0.35, 7.55], [4.3, 2.15, 0.08], '#4b2f2a', 'wood');
  for (const y of [0.92, 1.62]) stall.box([4.8, Y + y, 7.47], [4.2, 0.05, 0.1], '#7a5238', 'wood');
  const booth = stall.mesh(prop);
  booth.castShadow = booth.receiveShadow = true;
  area.group.add(booth);
  area.box(4.8, 7.6, 2.3, 0.12);
  const board = area.sign('가면 공방', { width: 1.9, height: 0.42, back: '#4b2430', color: '#ffe3ad', size: 0.68 });
  board.position.set(4.8, Y + 3.24, 4.66);
  board.rotation.y = Math.PI;
  area.group.add(board);
  area.lamp(4.8, Y + 2.5, 6.3, { power: 9, reach: 7, always: true });

  // 가면. 부분마다 색을 바꿀 수 있게 나눠 둔다.
  const mold = loosen(node('mask'));
  const wall: [number, number, number][] = [];
  for (let k = 0; k < 14; k++) wall.push([3 + (k % 7) * 0.6, Y + (k < 7 ? 1.86 : 1.13), 7.44]);
  const looks: Look[] = [
    { base: '#f6ead2', trim: '#d3992f', plume: '#1f7f95', crest: '#d6304a' },
    { base: '#2f3f78', trim: '#e0b45c', plume: '#e9e2f2', crest: '#8b5fc0' },
    { base: '#b22b45', trim: '#e6bd66', plume: '#2b2433', crest: '#e88a3a' },
    { base: '#d7a436', trim: '#fff2cf', plume: '#2f8f6c', crest: '#f3efe0' },
  ];
  const shelf = new Group();
  area.group.add(shelf);
  looks.forEach((look, n) => shelf.add(area.many(tint(mold, look, prop), wall.filter((_, i) => i % 4 === n).map(([x, y, z]) => [x, y, z, Math.PI, 0.86]), false)));
  const samples = [-0.36, 0.36].map((dx) => {
    const mask = tint(mold, { ...looks[0], plume: '#e8dfcf', crest: '#e8dfcf' }, prop);
    const stand = new Shape().cone([0, 0, 0], 0.09, 0.07, 0.03, 8, () => '#3b241a', 'wood').cone([0, 0.03, 0], 0.012, 0.012, 0.2, 6, () => '#3b241a', 'wood').mesh(prop);
    const holder = new Group();
    mask.scale.setScalar(0.66);
    mask.position.set(0, 0.29, 0.05);
    holder.add(mask, stand);
    holder.position.set(dx, 0.75, 0.22);
    table.add(holder);
    return mask;
  });

  // 두 사람이 쓰는 가면. 그리기 직전에 머리뼈의 자리로 옮긴다.
  let worn = false;
  const own: Look[] = [{ ...looks[0] }, { ...looks[1] }];
  const fit = new Matrix4().compose(new Vector3(0, 0.235, 0.232), new Quaternion().setFromEuler(new Euler(-0.05, 0, 0)), new Vector3(0.98, 0.98, 0.98));
  const faces = [0, 1].map((i) => {
    const mask = tint(mold, own[i], prop);
    mask.frustumCulled = false;
    mask.matrixAutoUpdate = false;
    let owner: Avatar | null = null;
    let head: Object3D | undefined;
    mask.onBeforeRender = () => {
      const first = (stage.sync.me.who === 'a') === (i === 0);
      const avatar = first ? stage.me : (stage.partner?.avatar ?? null);
      if (avatar !== owner) {
        owner = avatar;
        head = avatar?.group.getObjectByName('head');
      }
      if (head) mask.matrixWorld.multiplyMatrices(head.matrixWorld, fit);
      else mask.matrixWorld.makeScale(0, 0, 0);
    };
    area.group.add(mask);
    return mask;
  });
  const dressUp = (base: string, plumes?: string) => {
    const pairs: Record<string, [Look, Look]> = {
      '해와 달': [looks[3], looks[1]],
      '장미와 눈': [looks[2], looks[0]],
      '바다와 숲': [{ base: '#1f7f95', trim: '#e6c67a', plume: '#e9f3ee', crest: '#e9f3ee' }, { base: '#3c7a52', trim: '#e6c67a', plume: '#f3e6b8', crest: '#f3e6b8' }],
    };
    const pair = pairs[base];
    if (pair) pair.forEach((look, i) => Object.assign(own[i], { base: look.base, trim: look.trim }));
    if (plumes !== undefined) {
      const inks: Record<string, string> = { '공작 파랑': '#157f9c', '산딸기 빨강': '#d6304a', '달빛 하양': '#f5efe2', '제비꽃 보라': '#8456b8', '올리브 초록': '#5f8a3f' };
      const [first, second = first] = plumes.split(', ').map((name) => inks[name] ?? '#157f9c');
      Object.assign(own[0], { plume: first, crest: second });
      Object.assign(own[1], { plume: second, crest: first });
    }
  };
  const showSamples = (plain: boolean) =>
    samples.forEach((mask, i) => tint(mold, plain ? { ...own[i], plume: '#e8dfcf', crest: '#e8dfcf' } : own[i], prop, mask));
  const showWorn = () => faces.forEach((mask, i) => tint(mold, own[i], prop, mask));

  // 축제의 사람들
  const face = mold.clone().applyMatrix4(new Matrix4().compose(new Vector3(0, 1.215, 0.215), new Quaternion(), new Vector3(0.84, 0.84, 0.84)));
  const cape = new Shape().cone([0, 0.12, -0.02], 0.36, 0.17, 0.82, 12, (up) => (up > 0.9 ? '#e2c48a' : '#d8d2cc'), 'fabric').cone([0, 1.36, -0.01], 0.4, 0.33, 0.05, 3, () => '#3a3440', 'fabric').cone([0, 1.38, -0.01], 0.2, 0.17, 0.17, 10, () => '#3a3440', 'fabric');
  const gown = new Shape().cone([0, 0.02, -0.02], 0.46, 0.3, 0.42, 14, (up) => (up < 0.12 ? '#f0d9a4' : '#ffffff'), 'fabric').cone([0, 0.44, -0.02], 0.3, 0.17, 0.3, 14, () => '#f4f0ea', 'fabric').cone([0, 0.92, 0], 0.13, 0.27, 0.12, 12, () => '#f7efe0', 'fabric').ball([0, 1.46, -0.06], 0.17, 0.9, () => '#efe6d8', 'fabric', 4, 9, 0.05);
  const masked = (spots: [number, number, number, number][], lady: boolean, look: Look, seed: number, beat = 0.9) => {
    const people = crowd(area, spots, { coats: lady ? ['#d9566e', '#3f7fb5', '#e2a93f', '#7b56a8', '#4c9a78'] : ['#6e2536', '#27416b', '#3f3150', '#7a5a2a', '#2f5a4c'], bounce: 0.03, beat, seed });
    const [body, head] = people.children as [InstancedMesh, InstancedMesh];
    const cloth = new InstancedMesh((lady ? gown : cape).mesh(prop).geometry, prop, spots.length);
    cloth.instanceColor = body.instanceColor;
    const masks = new InstancedMesh(tint(face, look, prop).geometry, prop, spots.length);
    for (const mesh of [cloth, masks]) {
      mesh.instanceMatrix = head.instanceMatrix;
      mesh.frustumCulled = false;
      people.add(mesh);
    }
    return people;
  };
  const dance = new Group();
  dance.position.set(-4, Y, -27);
  area.group.add(dance);
  const men: [number, number, number, number][] = [];
  const women: [number, number, number, number][] = [];
  for (let k = 0; k < 6; k++) {
    const a = (k / 6) * Math.PI * 2;
    const r = 4.3;
    men.push([Math.cos(a - 0.1) * r, 0, Math.sin(a - 0.1) * r, -a]);
    women.push([Math.cos(a + 0.1) * r, 0, Math.sin(a + 0.1) * r, Math.PI - a]);
  }
  dance.add(masked(men, false, looks[3], 5), masked(women, true, looks[0], 6));
  const guests = new Group();
  area.group.add(guests);
  guests.add(
    masked([[-15.4, Y, -23.4, 1.7], [-14.6, Y, -30.6, 1.2], [7.6, Y, -22.6, -1.9], [7, Y, -31.4, -1.2], [-0.9, Y, -35.4, 0.4], [-7.8, Y, -34.6, 0.2]], false, looks[2], 9, 0.5),
    masked([[-14.8, Y, -24.2, 1.9], [-15.4, Y, -31.3, 1.5], [8, Y, -23.5, -1.7], [7.8, Y, -30.8, -1.6], [0.2, Y, -35.9, 0.1], [-8.7, Y, -35.2, 0.5]], true, looks[1], 10, 0.5),
  );
  masked([[27.2, Y, 5.6, -1.2], [-15.4, Y, 5.6, 0.9]], false, looks[2], 11, 0.5);
  masked([[26.1, Y, 5.9, 1.9], [-14.6, Y, 6.2, -2.4]], true, looks[1], 12, 0.5);

  // 사공이 젓는 배
  const boatman = rower(prop);
  const crewed = () => {
    const boat = new Group();
    const man = boatman.clone();
    man.position.set(0, 0.54, -2.5);
    boat.add(gondola.clone(), man);
    return { boat, man };
  };
  const ferry = crewed();
  const passing = crewed();
  passing.boat.add(crowd(area, [[0.29, 0.3, -0.5, 0], [-0.29, 0.3, -0.5, 0]], { pose: 'sit', seed: 3 }));
  area.group.add(passing.boat);

  gateway(area, 28.7, -2.6, -Math.PI / 2 - 0.25, Y);
  const confetti = falling(area, 'confetti', 520);
  confetti.level = 0;
  let party = 0;

  // 물에 비친 도시. 집들을 한 장에 찍어 두고 물결에 흔들어 비춘다.
  const reflection = mirror(area, city, [
    { axis: 'z', at: -4.1, from: -24.5, to: 27.6, side: 1 },
    { axis: 'z', at: 8.6, from: -24.5, to: 34, side: -1 },
    { axis: 'z', at: -6.1, from: -62, to: -36.8, side: 1 },
    { axis: 'z', at: 6.1, from: -62, to: -36.8, side: -1 },
    { axis: 'x', at: BRIDGE, from: -4.7, to: 4.7, side: 1 },
    { axis: 'x', at: BRIDGE2, from: -4.7, to: 4.7, side: 1 },
    { axis: 'x', at: 31, from: -6.8, to: 12.6, side: -1 },
  ], [[-24, 20, -4, 4], [-36, -24, -14, 14], [-62, -36, -3, 3]]);

  // 놀거리
  area.add(
    new Ride(area, {
      id: 'venice/gondola',
      label: '곤돌라 타기',
      at: [21, Y, -1.7],
      reach: 2,
      exit: { at: [-48.6, Y, -4.4], heading: -Math.PI / 2 },
      vehicle: ferry.boat,
      path: [[14.4, 0, -0.9], [6, 0, -0.4], [BRIDGE, 0, 0], [-20, 0, 0.3], [-31, 0, 0.2], [BRIDGE2, 0, 0], [-48.4, 0, -1.2]],
      seconds: 66,
      seats: [{ at: [0.29, 0.345, -0.53] }, { at: [-0.29, 0.345, -0.53] }],
      sway: (time) => [0.025 * Math.sin(time * 1.1), 0.022 * Math.sin(time * 0.8)],
      line: '붉은 의자에 나란히 앉았어요. 배가 살짝 흔들려요.',
      start: '출발해 주세요',
      views: [
        { until: 0.2, eye: [-1.5, 1.75, 4.4], look: [0.15, 1, -1.4] },
        { until: 0.41, eye: [0.05, 1.86, -2.05], look: [0, 1.0, 5] },
        { until: 0.62, eye: [-2.9, 1.25, 2.6], look: [0.35, 0.95, -0.7] },
        { until: 0.8, eye: [1.7, 1.55, 3.6], look: [-0.3, 1, -1.2] },
        { until: 1, eye: [0.05, 1.86, -2.05], look: [-0.1, 1.05, 5] },
      ],
      notes: [
        { when: 0.03, line: '사공이 긴 노를 천천히 밀어요.', sound: 'pour' },
        { when: 0.15, line: '집집마다 물가에 문이 있어요. 여기서는 배가 자동차래요.' },
        { when: 0.27, line: '고개를 숙이세요. 다리 아래를 지나요.', sound: 'bell' },
        { when: 0.36, line: '다리 밑에서 소원을 빌면 물이 기억해 준대요.', run: () => stage.world.hearts.emit(ferry.boat.getWorldPosition(new Vector3()), 1.6, 8) },
        { when: 0.52, line: '집들이 끝나고 넓은 갯벌이 열렸어요. 노을이 물에 녹아 있어요.' },
        { when: 0.74, line: '색색의 섬이 다가와요. 고깃배가 안개 속에서도 자기 집을 찾게 칠했대요.', sound: 'sparkle' },
      ],
      tools: [
        { icon: 'hand', label: '손 흔들기', act: () => {}, clip: 'wave', line: '다리 위의 사람들도 손을 흔들어 줘요.' },
        { icon: 'camera', label: '노을 찍기', act: () => stage.sound.click(), item: 'camera', line: '찰칵. 물 위의 두 사람이 노을 색이에요.' },
      ],
      finish: '섬에 닿았어요. 색색의 집들을 구경해요.',
      update: (dt, t, moving) => {
        void dt;
        const at = ferry.boat.getWorldPosition(new Vector3());
        const { x } = area.local(at);
        // 다리 아래에서는 사공이 허리를 숙인다.
        const low = Math.max(0, 1 - Math.min(Math.abs(x + 2.4 - BRIDGE), Math.abs(x + 2.4 - BRIDGE2)) / 3.4);
        ferry.man.rotation.x = 0.12 + (moving ? 0.1 * Math.sin(t * 190) : 0) + low * 0.55;
      },
    }),
  );

  const outline = (t: number): [number, number] => {
    const top = t < 0.5;
    const u = top ? t * 2 : 2 - t * 2;
    const middle = Math.exp(-(((u - 0.5) / 0.1) ** 2));
    const arc = Math.sin(Math.PI * u) ** 0.6;
    return [u, top ? 0.42 - 0.17 * arc + 0.08 * middle : 0.42 + 0.27 * arc - 0.1 * middle];
  };
  area.doing({
    id: 'venice/mask',
    label: '가면 만들기',
    at: [4.8, Y, 6.7],
    reach: 2.3,
    places: [
      { at: [4.4, Y, 6.55], heading: Math.PI },
      { at: [5.2, Y, 6.55], heading: Math.PI },
    ],
    view: { eye: [6.0, 2.75, 2.7], look: [4.75, 1.86, 6.8] },
    line: '벽마다 가면이 걸린 작은 공방이에요. 종이풀 냄새가 나요.',
    steps: [
      {
        label: '둘의 색 고르기',
        game: choose('어떤 짝으로 맞출까요?', [{ name: '해와 달', note: '금빛 하나, 남빛 하나', color: '#d7a436' }, { name: '장미와 눈', note: '붉은 하나, 하얀 하나', color: '#b22b45' }, { name: '바다와 숲', note: '물빛 하나, 풀빛 하나', color: '#1f7f95' }]),
        line: (result) => `${josa(result, '을/를')} 골랐어요. 마른 가면에 색을 올려요.`,
        clip: 'reach',
        run: (result) => {
          dressUp(result);
          showSamples(true);
        },
        view: { eye: [5.35, 2.5, 3.9], look: [4.8, 1.72, 6.3] },
      },
      { label: '금테 두르기', game: trace('금테 두르기', '눈가를 따라 금빛 붓을 끝까지 그어요.', '다 둘렀어요', outline, '#c98f2a'), line: '금빛 선이 눈가를 따라 반짝여요.', clip: 'reach', sound: 'sparkle' },
      {
        label: '깃털 꽂기',
        game: mix('깃털 고르기', '두 가지를 골라 섞어 꽂아요.', [{ name: '공작 파랑', color: '#157f9c' }, { name: '산딸기 빨강', color: '#d6304a' }, { name: '달빛 하양', color: '#f5efe2' }, { name: '제비꽃 보라', color: '#8456b8' }, { name: '올리브 초록', color: '#5f8a3f' }], 2, '꽂기'),
        line: (result) => `${josa(result, '으로/로')} 꾸민 가면 한 쌍이 완성됐어요.`,
        clip: 'reach',
        sound: 'ornament',
        run: (result) => {
          dressUp('', result);
          showSamples(false);
        },
      },
      {
        label: '서로 씌워 주기',
        line: '이 도시에서는 가면을 쓰면 누구나 같은 사람이 된대요. 그래도 눈을 보면 알아요.',
        clip: 'reach',
        hearts: true,
        wait: 2.6,
        view: { eye: [5.5, 2.45, 3.6], look: [4.8, 1.95, 6.6] },
        run: () => {
          showWorn();
          worn = true;
          for (const mask of samples) mask.visible = false;
        },
      },
    ],
    finish: '가면을 쓴 채로 광장에 가 볼까요?',
    reset: () => {
      for (const mask of samples) mask.visible = true;
    },
  });

  area.doing({
    id: 'venice/carnival',
    label: '가면 축제에 끼기',
    at: [-4, Y, -18.8],
    reach: 2.6,
    places: [
      { at: [-4.72, Y, -19.4], heading: Math.PI / 2 },
      { at: [-3.28, Y, -19.4], heading: -Math.PI / 2 },
    ],
    view: { eye: [-3.2, 2.75, -13.9], look: [-4.1, 2.35, -21] },
    line: '이백 년 전 옷을 입은 사람들이 우물을 돌며 춤을 춰요.',
    steps: [
      { label: '가면 고쳐 쓰기', line: '서로의 끈을 묶어 줬어요. 이제 이름은 비밀이에요.', clip: 'reach', wait: 2, view: { eye: [-2.2, 2.5, -16.6], look: [-4.1, 1.95, -19.6] }, run: () => { showWorn(); worn = true; } },
      { label: '옛날식으로 인사하기', line: '한 발 물러서서 천천히 허리를 숙여요. 반갑습니다, 가면 쓴 분.', clip: 'bow', wait: 3, sound: 'bell' },
      {
        label: '한 곡 청하기',
        game: rhythm({ title: '광장의 춤', guide: '내려오는 음에 맞춰 줄을 눌러요.', notes: [[0, 0, 392], [0.6, 1, 494], [1.2, 2, 587], [1.8, 3, 784], [2.7, 2, 740], [3.3, 1, 587], [3.9, 0, 494], [4.8, 1, 523], [5.4, 2, 659], [6, 3, 880], [6.9, 1, 587], [7.5, 0, 392]] }),
        line: (result) => `${result.split('/')[0]}걸음이 딱 맞았어요. 둘러선 사람들이 박수를 쳐요.`,
        clip: 'cheer',
        sound: 'cheer',
        hearts: true,
        wait: 2.4,
        view: { still: true, eye: [-7.9, 2.9, -15.2], look: [-3.4, 2.1, -22] },
        run: () => (party = 1),
      },
      { label: '색종이 뿌리기', line: '하늘에서 색종이가 눈처럼 내려요.', clip: 'cheer', sound: 'whoosh', wait: 3.4, view: { still: true, eye: [-2.4, 1.5, -15.4], look: [-4.4, 4.4, -26] }, run: () => (confetti.level = 1) },
      { label: '가면 벗고 눈 맞추기', line: '역시 당신이었네요.', hearts: true, sound: 'sparkle', wait: 2.6, view: { eye: [-3.5, 2.35, -16.8], look: [-4, 1.95, -19.6] }, run: () => (worn = false) },
    ],
    finish: '종탑의 종이 저녁을 알려요.',
    reset: () => {
      party = 0;
      confetti.level = 0;
    },
  });

  const house = small[mine];
  const [walls, , panes] = homes.map(({ mesh }) => mesh);
  const paint = new Color();
  const goal = new Color(house.color);
  const now = new Color(house.color);
  let glow = 0;
  let wash = 0;
  const plate = area.canvas(1.5, 0.36, (context, w, h) => name(context, w, h, ''), { clear: true });
  plate.mesh.position.set(house.x + 0.2, Y + 2.86, house.z + 2.42);
  plate.mesh.visible = false;
  area.group.add(plate.mesh);
  const window = area.lamp(house.x + 0.4, Y + 2.2, house.z + 3.2, { power: 0, reach: 7, always: true, color: '#ffbf7a' });
  const colorOf: Record<string, string> = { '바다 파랑': '#3f93cf', '레몬 노랑': '#f4cf4a', '산호 분홍': '#ee7f86', '박하 초록': '#6cc29a', '라벤더': '#a98bd4' };
  area.doing({
    id: 'venice/island',
    label: '우리 집 색 고르기',
    at: [house.x, Y, -4.5],
    reach: 2.4,
    places: [
      { at: [house.x + 0.15, Y, -4.5], heading: 0 },
      { at: [house.x + 0.93, Y, -4.5], heading: 0 },
    ],
    view: { eye: [house.x + 4.6, 2.5, 2.6], look: [house.x - 0.3, 2.5, -6] },
    line: '이 섬에는 똑같은 색의 집이 나란히 없어요. 하얀 집 하나가 비어 있대요.',
    steps: [
      { label: '물에 비친 집 보기', line: '집들이 물속에 거꾸로 서서 흔들려요.', wait: 3, view: { still: true, eye: [house.x + 7.2, 1.5, 2.3], look: [house.x - 3, 1.5, -6.4] } },
      {
        label: '우리 집 색 고르기',
        game: choose('어떤 색 집에서 살까요?', Object.entries(colorOf).map(([name_, color]) => ({ name: name_, color }))),
        line: (result) => `${josa(result, '으로/로')} 정했어요. 섬에서는 색을 바꾸려면 이웃에게 먼저 물어본대요.`,
        run: (result) => goal.set(colorOf[result] ?? '#3f93cf'),
        view: { eye: [house.x + 3.4, 2.3, 1.2], look: [house.x + 0.1, 2.45, -6] },
      },
      { label: '붓질하기', game: timing({ title: '벽 칠하기', guide: '붓이 가운데에 올 때 쓱 칠해요.', button: '쓱', rounds: 4 }), line: '위에서 아래로, 둘이 번갈아 한 줄씩. 하얀 벽이 사라졌어요.', clip: 'reach', sound: 'whoosh', hearts: true, wait: 3, run: () => (wash = 1) },
      {
        label: '문패 적기',
        game: write('문패에 적을 우리 집 이름', '문 위에 걸기'),
        line: (result) => `“${result}”. 이 섬에 주소가 생겼어요.`,
        clip: 'reach',
        sound: 'ornament',
        run: (result) => {
          plate.redraw((context, w, h) => name(context, w, h, result));
          plate.mesh.visible = true;
        },
        view: { eye: [house.x + 1.9, 2.5, -1.2], look: [house.x + 0.35, 2.5, -6] },
      },
      { label: '창에 불 켜기', line: '노을이 지고, 물속의 우리 집에도 불이 켜졌어요.', sound: 'sparkle', hearts: true, wait: 3, view: { still: true, eye: [house.x + 4.4, 1.75, 2.5], look: [house.x - 0.4, 2.2, -6] }, run: () => (glow = 1) },
    ],
    finish: '언젠가 정말로 이런 집에서 살아요.',
    reset: () => {
      goal.set(house.color);
      glow = 0;
      wash = 0.001;
      plate.mesh.visible = false;
    },
  });

  area.bench({ id: 'venice-sunset', label: '섬 끝에 앉기', seats: [[-60.3, 4.2], [-60.3, 4.95]], y: Y + 0.44, heading: -Math.PI / 2, distance: 4.6 });
  area.bench({ id: 'venice-quay', label: '물가에 앉기', seats: [[-18.8, 7.0], [-18, 7.0]], y: Y + 0.44, heading: Math.PI, distance: 4.4 });
  const seats = new Shape();
  const bench = (x: number, z: number, turn: number) => {
    seats.box([x, Y + 0.36, z], [1.7, 0.08, 0.5], '#8a5f43', 'wood', turn);
    for (const side of [-0.65, 0.65]) seats.box([x + Math.cos(turn) * side, Y, z - Math.sin(turn) * side], [0.12, 0.38, 0.42], '#4b5a55', 'metal', turn);
  };
  bench(-60.35, 4.58, Math.PI / 2);
  bench(-18.4, 7.02, 0);
  const rests = seats.mesh(prop);
  rests.castShadow = true;
  area.group.add(rests);

  let baked = 0;
  const at = new Vector3();
  area.onUpdate((dt, time) => {
    for (const mask of faces) mask.visible = worn;
    // 집들에 가려 보이지 않는 사람과 가면은 그리지 않는다.
    const eye = area.local(stage.engine.camera.position);
    dance.visible = guests.visible = eye.z < -6 || Math.abs(eye.x - BRIDGE) < 7;
    shelf.visible = eye.z > -9 && Math.abs(eye.x - 4.8) < 24;
    passing.boat.visible = eye.z > -14 || eye.x < -24;
    // 갯벌을 도는 배
    const a = time * 0.05;
    passing.boat.position.set(-30 + 3.4 * Math.sin(a), 0.02 * Math.sin(time), -11 + 10.5 * Math.cos(a));
    passing.boat.rotation.set(0, Math.atan2(3.4 * Math.cos(a), -10.5 * Math.sin(a)), 0.02 * Math.sin(time * 0.8));
    passing.man.rotation.x = 0.12 + 0.1 * Math.sin(time * 1.9);
    dance.rotation.y += dt * (0.1 + 0.32 * party);
    banners.forEach((flag, i) => (flag.rotation.y = 0.5 * Math.sin(time * 0.7 + i) + 0.12 * Math.sin(time * 2.3 + i * 2)));
    // 우리 집을 칠한다.
    if (wash > 0) {
      now.lerp(goal, 1 - Math.exp(-2.2 * dt));
      walls.setColorAt(mine, paint.copy(now));
      if (walls.instanceColor) walls.instanceColor.needsUpdate = true;
      baked += dt;
      if (Math.abs(now.r - goal.r) + Math.abs(now.g - goal.g) + Math.abs(now.b - goal.b) < 0.01) wash = 0;
      if (baked > 0.4 || wash === 0) {
        baked = 0;
        reflection.bake();
      }
    }
    window.power += (glow * 11 - window.power) * (1 - Math.exp(-2 * dt));
    panes.setColorAt(mine, paint.setScalar(1 + 1.6 * (window.power / 11)));
    if (panes.instanceColor) panes.instanceColor.needsUpdate = true;
    // 광장에 들어서면 색종이가 드문드문 날린다.
    if (confetti.level < 1) confetti.level = area.local(at.copy(stage.motion.position)).z < -14 ? 0.16 : 0;
  });
};

/** 문패 */
function name(context: CanvasRenderingContext2D, w: number, h: number, text: string): void {
  context.fillStyle = '#f7efe0';
  context.beginPath();
  context.roundRect(2, 2, w - 4, h - 4, h * 0.28);
  context.fill();
  context.lineWidth = 3;
  context.strokeStyle = '#b98a3c';
  context.stroke();
  context.fillStyle = '#4b3426';
  context.textAlign = 'center';
  context.textBaseline = 'middle';
  let pixels = h * 0.54;
  context.font = `${pixels}px 'Gowun Batang', serif`;
  pixels *= Math.min(1, (w * 0.88) / Math.max(1, context.measureText(text).width));
  context.font = `${pixels}px 'Gowun Batang', serif`;
  context.fillText(text, w / 2, h * 0.53);
}

type Prop = Area['stage']['world']['materials']['prop'];
type Layer = keyof typeof surface | 'none';

/** 저택의 벽, 벗겨진 벽돌, 덧문의 색만 바꾼 복사본 */
function repaint(source: Object3D, inks: { wall?: string; brick?: string; shutter?: string }): Object3D {
  const copy = source.clone();
  copy.updateWorldMatrix(true, true);
  const ink = Object.fromEntries(Object.entries(inks).map(([part, color]) => [part, new Color(color)])) as Record<string, Color>;
  copy.traverse((child) => {
    if (!(child instanceof Mesh)) return;
    child.geometry = child.geometry.clone();
    const { color, position, _surf } = child.geometry.attributes;
    const at = new Vector3();
    for (let i = 0; i < color.count; i++) {
      const y = at.fromBufferAttribute(position, i).applyMatrix4(child.matrixWorld).y;
      const [r, g, b] = [color.getX(i), color.getY(i), color.getZ(i)];
      const glow = _surf.getZ(i);
      // 창은 은은하게 줄여서 등불보다 어둡게 한다.
      if (glow > 0.2 && glow < 0.7) {
        _surf.setZ(i, glow * 0.5);
        color.setXYZ(i, 0.94, 0.46, 0.14);
      }
      if (y > 9.8 || glow > 0.01) continue;
      const red = r > 0.45 && r < 0.56 && g > 0.15 && g < 0.21;
      const yellow = r > 0.69 && r < 0.75 && g > 0.38 && g < 0.46;
      const part = red || yellow ? 'wall' : r > 0.33 && r < 0.39 && g < 0.14 ? 'brick' : g > 0.13 && r < 0.055 && b < 0.11 ? 'shutter' : '';
      const to = ink[part];
      if (to) color.setXYZ(i, to.r, to.g, to.b);
    }
  });
  return copy;
}

/** 압축을 푼 모양. 자리와 크기를 바꿔도 되도록 소수로 되돌린다. */
function loosen(source: Object3D): BufferGeometry {
  let mesh: Mesh | null = null;
  source.updateWorldMatrix(true, true);
  source.traverse((child) => {
    if (child instanceof Mesh) mesh ??= child;
  });
  const { geometry, matrixWorld } = mesh as unknown as Mesh<BufferGeometry>;
  const out = new BufferGeometry();
  for (const [key, size] of [['position', 3], ['normal', 3], ['color', 4], ['_surf', 4]] as const) {
    const from = geometry.attributes[key];
    const data = new Float32Array(from.count * size);
    for (let i = 0; i < from.count; i++) for (let k = 0; k < size; k++) data[i * size + k] = k < from.itemSize ? from.getComponent(i, k) : 1;
    out.setAttribute(key, new BufferAttribute(data, size));
  }
  if (geometry.index) out.setIndex(geometry.index.clone());
  return out.applyMatrix4(matrixWorld);
}

interface Look {
  base: string;
  trim: string;
  plume: string;
  crest: string;
}

/** 가면을 부분마다 다른 색으로 칠한다. onto를 주면 그 가면의 색을 바꾼다. */
function tint(mold: BufferGeometry, look: Look, prop: Prop, onto?: Mesh): Mesh {
  const mask = onto ?? new Mesh(mold.clone(), prop);
  const from = mold.attributes.color;
  const to = mask.geometry.attributes.color as BufferAttribute;
  const inks = { base: new Color(look.base), trim: new Color(look.trim), plume: new Color(look.plume), crest: new Color(look.crest) };
  for (let i = 0; i < from.count; i++) {
    const [r, g, b] = [from.getX(i), from.getY(i), from.getZ(i)];
    const part = r > 0.8 && g > 0.7 ? 'base' : g > 0.3 && b < 0.2 ? 'trim' : r < 0.12 ? 'plume' : 'crest';
    const shade = part === 'plume' ? 0.72 + g * 1.7 : part === 'crest' ? 0.6 + r * 0.65 : 1;
    const { r: x, g: y, b: z } = inks[part];
    to.setXYZ(i, Math.min(1, x * shade), Math.min(1, y * shade), Math.min(1, z * shade));
  }
  to.needsUpdate = true;
  return mask;
}

/** three의 기본 모양을 소품 재질에 맞춘다. */
function piece(geometry: BufferGeometry, color: string, layer: Layer = 'none', glow = 0, flat = true): BufferGeometry {
  const out = geometry.index ? geometry.toNonIndexed() : geometry;
  if (flat) out.computeVertexNormals();
  out.deleteAttribute('uv');
  const { count } = out.attributes.position;
  const { r, g, b } = new Color(color);
  const colors = new Float32Array(count * 4);
  const surf = new Float32Array(count * 4);
  for (let i = 0; i < count; i++) {
    colors.set([r, g, b, 0.95], i * 4);
    surf.set([0.9, 0, glow, layer === 'none' ? 1 : surface[layer] / 255], i * 4);
  }
  out.setAttribute('color', new BufferAttribute(colors, 4));
  out.setAttribute('_surf', new BufferAttribute(surf, 4));
  return out;
}

const fuse = (prop: Prop, ...parts: BufferGeometry[]): Mesh => new Mesh(mergeGeometries(parts), prop);

/** 네모뿔 지붕 */
const roof = (w: number, h: number, d: number, x: number, y: number, z: number, color: string): BufferGeometry =>
  piece(new ConeGeometry(Math.SQRT1_2, 1, 4, 1, true).rotateY(Math.PI / 4).scale(w, h, d).translate(x, y + h / 2, z), color, 'shingle');

/** 세모 박공 */
function gable(w: number, h: number, d: number, x: number, y: number, z: number, color: string): BufferGeometry {
  const [a, b, c] = [[-w / 2, 0], [w / 2, 0], [0, h]];
  const wedge = (list: number[][][]) => list.flatMap((face) => face.flatMap(([px, py, side]) => [x + px, y + py, z + (side * d) / 2]));
  const front = (side: number) => (side > 0 ? [a, b, c] : [b, a, c]).map((p) => [...p, side]);
  const slope = ([p, q]: number[][]) => [[[...p, 1], [...p, -1], [...q, -1]], [[...p, 1], [...q, -1], [...q, 1]]];
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(new Float32Array(wedge([front(1), front(-1), ...slope([b, c]), ...slope([c, a])])), 3));
  return piece(geometry, color, 'plaster');
}

function chapel(prop: Prop): Mesh {
  const body = new Shape()
    .box([0, 0, 0], [12, 9.6, 4], '#e9dfce', 'plaster')
    .box([0, 0, -6], [10.6, 8.4, 9], '#cf9f7a', 'plaster')
    .box([0, 9.4, 0.12], [12.7, 0.45, 4.4], '#f6efe2', 'stone')
    .box([0, 5.2, 0.1], [12.3, 0.28, 4.1], '#f6efe2', 'stone')
    .box([0, 0, 2.05], [5.4, 0.3, 1.2], '#d8cfbf', 'stone')
    .box([0, 0.25, 2.02], [2.7, 3.9, 0.12], '#f6efe2', 'stone')
    .box([0, 0.3, 2.06], [2, 3.4, 0.14], '#5a3526', 'wood');
  for (const x of [-5.5, -2.9, 2.9, 5.5]) body.cone([x, 0, 2.1], 0.42, 0.34, 5.1, 9, () => '#f1e8d9', 'stone').cone([x, 5.4, 2.05], 0.36, 0.3, 4, 9, () => '#f1e8d9', 'stone');
  for (const x of [-4.2, 4.2]) body.box([x, 1.2, 1.98], [1.15, 2.7, 0.1], '#f6efe2', 'stone');
  const dome = (x: number, z: number, r: number, y: number) => [
    piece(new CylinderGeometry(r * 0.98, r, 2.4, 14).translate(x, y + 1.2, z), '#e9dfce', 'plaster'),
    piece(new SphereGeometry(r, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, 1.12, 1).translate(x, y + 2.4, z), '#7e97a0', 'metal', 0, false),
    piece(new CylinderGeometry(r * 0.16, r * 0.2, r * 0.5, 8).translate(x, y + 2.5 + r * 1.3, z), '#f6efe2', 'stone'),
    piece(new ConeGeometry(r * 0.2, r * 0.5, 8).translate(x, y + 2.6 + r * 1.75, z), '#7e97a0', 'metal'),
  ];
  return fuse(
    prop,
    body.mesh(prop).geometry,
    gable(12.7, 3, 4.2, 0, 9.85, 0, '#e9dfce'),
    ...dome(0, -6.5, 4.4, 8.2),
    ...dome(-4.4, -3.6, 1.7, 8.2),
    ...dome(4.4, -3.6, 1.7, 8.2),
    piece(new CircleGeometry(1.35, 20).translate(0, 7.3, 2.04), '#f6efe2', 'stone'),
    piece(new CircleGeometry(1.08, 20).translate(0, 7.3, 2.08), '#ffb765', 'none', 0.6),
    piece(new CircleGeometry(0.5, 12).translate(0, 10.9, 2.13), '#ffb765', 'none', 0.5),
    ...[-4.2, 4.2].map((x) => piece(new CircleGeometry(0.42, 12).scale(1, 2.6, 1).translate(x, 2.55, 2.05), '#ffb765', 'none', 0.45)),
  );
}

/** 벽돌로 쌓은 종탑 */
function belfry(prop: Prop): Mesh {
  const shaft = new Shape().box([0, 0, 0], [5, 1.2, 5], '#cfc4b2', 'stone').box([0, 1.2, 0], [4.3, 17, 4.3], '#b06a4c', 'concrete');
  for (const [x, z] of [[-1.9, 0], [1.9, 0], [0, 0]] as const) {
    shaft.box([x, 1.2, z], [0.42, 16.6, 4.5], '#9d5a3f', 'concrete');
    shaft.box([z, 1.2, x], [4.5, 16.6, 0.42], '#9d5a3f', 'concrete');
  }
  shaft.box([0, 18.2, 0], [5, 0.5, 5], '#f1e8d9', 'stone').box([0, 18.7, 0], [3, 3.4, 3], '#33262a', 'none').box([0, 22.1, 0], [5, 0.5, 5], '#f1e8d9', 'stone').box([0, 22.6, 0], [4, 1.6, 4], '#c07a5a', 'concrete').box([0, 24.2, 0], [4.4, 0.3, 4.4], '#f1e8d9', 'stone');
  for (const x of [-1.9, -0.65, 0.65, 1.9]) for (const z of [-1.9, 1.9]) shaft.box([x, 18.7, z], [0.42, 3.4, 0.42], '#f1e8d9', 'stone').box([z, 18.7, x], [0.42, 3.4, 0.42], '#f1e8d9', 'stone');
  shaft.box([0, 1.2, 2.2], [1.3, 2.4, 0.16], '#4a2f26', 'wood');
  return fuse(prop, shaft.mesh(prop).geometry, roof(4.3, 5.6, 4.3, 0, 24.5, 0, '#5f8778'), piece(new SphereGeometry(0.28, 8, 6).translate(0, 30.2, 0), '#e2b04a', 'metal'));
}

interface Home {
  x: number;
  z: number;
  turn: number;
  tall: boolean;
  color: string;
}

/** 작은 집들. 벽만 저마다 다른 색이고, 나머지는 함께 그린다. [벽, 창틀과 지붕, 불 켜진 창] */
function casas(area: Area, list: Home[], close: boolean): { mesh: InstancedMesh }[] {
  const { prop } = area.stage.world.materials;
  const [w, d] = [4.86, 4.6];
  // 이층집을 세로로 늘려서 삼층집으로도 쓰면 창이 길어지므로, 삼층의 창은 따로 붙이지 않고 다락으로 둔다.
  const tops = 5.6;
  const wall = new Shape().box([0, -2.4, 0], [w, tops + 2.4, d], '#ffffff', 'plaster');
  const trim = new Shape().box([0, tops - 0.14, 0], [w + 0.28, 0.2, d + 0.28], '#f3ead9', 'stone').box([0, -0.02, 0], [w + 0.06, 0.42, d + 0.06], '#a7998a', 'stone');
  const pane = new Shape();
  const opening = (x: number, y: number, h: number, green: string) => {
    trim.box([x, y - 0.1, d / 2], [1.02, h + 0.2, 0.1], '#f8f1e3', 'stone');
    trim.box([x, y - 0.16, d / 2 + 0.05], [1.2, 0.1, 0.16], '#f8f1e3', 'stone');
    pane.box([x, y, d / 2 + 0.005], [0.78, h, 0.12], '#ff9640');
    if (close) trim.box([x, y, d / 2 + 0.04], [0.05, h, 0.08], '#f8f1e3').box([x, y + h * 0.55, d / 2 + 0.04], [0.78, 0.05, 0.08], '#f8f1e3');
    for (const side of [-0.74, 0.74]) trim.box([x + side, y - 0.04, d / 2 + 0.02], [0.42, h + 0.08, 0.08], green, 'wood');
  };
  for (const x of [-1.25, 1.25]) opening(x, 3.5, 1.3, '#2f6b4f');
  opening(1.25, 1.05, 1.2, '#2f6b4f');
  if (close) for (const x of [-1.25, 1.25]) {
    trim.box([x, 3.16, d / 2 + 0.16], [0.96, 0.2, 0.24], '#a5552f', 'wood');
    for (let k = 0; k < 4; k++) trim.ball([x - 0.33 + k * 0.22, 3.42, d / 2 + 0.17], 0.13, 0.9, (up) => (up > 0.1 ? ['#e2466a', '#f3c13f', '#f0efe6', '#e2466a'][k] : '#4d7a3c'), 'none', 3, 6, 0.1);
  }
  // 문
  trim.box([-1.25, 0, d / 2], [1.28, 2.5, 0.12], '#f8f1e3', 'stone').box([-1.25, 0.05, d / 2 + 0.02], [0.96, 2.26, 0.14], '#3f5b66', 'wood').box([-1.25, 0, d / 2 + 0.3], [1.5, 0.14, 0.6], '#c9bfae', 'stone');
  pane.box([-1.25, 1.55, d / 2 + 0.05], [0.5, 0.5, 0.1], '#ff9640');
  for (const side of [-1, 1]) for (const z of [-1.1, 1.1]) {
    trim.box([(side * w) / 2, 3.4, z], [0.1, 1.5, 0.96], '#f8f1e3', 'stone');
    pane.box([(side * w) / 2, 3.5, z], [0.13, 1.3, 0.74], '#ff9640');
  }
  trim.box([1.5, tops, -1], [0.6, 1.7, 0.6], '#b0694a', 'concrete').cone([1.5, tops + 1.7, -1], 0.34, 0.56, 0.55, 8, () => '#d8cbb6', 'concrete');
  const tiles = fuse(prop, trim.mesh(prop).geometry, roof(w + 0.5, 1.35, d + 0.5, 0, tops + 0.05, 0, '#b4583c'));
  const matrix = new Matrix4();
  const tint_ = new Color();
  const tone = seeded(5);
  return [wall.mesh(prop), tiles, pane.glow(prop, 0.45)].map((source, part) => {
    const mesh = new InstancedMesh(source.geometry, prop, list.length);
    list.forEach(({ x, z, turn, tall, color }, i) => {
      matrix.compose(new Vector3(x, Y, z), new Quaternion().setFromAxisAngle(new Vector3(0, 1, 0), turn), new Vector3(1, tall ? 1.24 : 1, 1));
      mesh.setMatrixAt(i, matrix);
      if (part === 0) mesh.setColorAt(i, tint_.set(color));
      if (part === 2) mesh.setColorAt(i, tint_.setScalar(0.75 + 0.25 * tone()));
    });
    mesh.receiveShadow = true;
    mesh.computeBoundingSphere();
    return { mesh };
  });
}

/** 줄무늬 옷을 입고 밀짚모자를 쓴 사공. 발밑이 원점이고 두 손으로 노를 쥔다. */
function rower(prop: Prop): Mesh {
  const man = new Shape();
  for (const side of [-0.1, 0.1]) man.cone([side, 0, side > 0 ? -0.1 : 0.12], 0.085, 0.1, 0.52, 7, () => '#23242c', 'fabric').ball([side, 0.05, side > 0 ? -0.06 : 0.16], 0.09, 0.7, () => '#171519', 'none', 3, 7, 0);
  for (let k = 0; k < 7; k++) man.cone([0, 0.44 + k * 0.07, 0], 0.22 - k * 0.012, 0.208 - k * 0.012, 0.071, 11, () => (k % 2 ? '#f4f0e6' : '#23406f'), 'fabric');
  man.ball([0, 0.93, 0], 0.145, 0.5, () => '#23406f', 'fabric', 4, 11, 0).cone([0, 0.94, 0], 0.14, 0.12, 0.08, 9, () => '#b52f38', 'fabric');
  for (const [side, reach] of [[-1, 0.42], [1, 0.36]]) for (let k = 0; k < 4; k++) man.ball([side * (0.2 + k * 0.03) + (side < 0 ? k * 0.1 : 0.02 * k), 0.84 - k * 0.05, k * reach * 0.28], 0.066 - k * 0.004, 1, () => (k === 3 ? '#d9a27c' : k % 2 ? '#23406f' : '#f4f0e6'), 'fabric', 4, 7, 0);
  man.ball([0, 1.2, 0.015], 0.22, 0.95, () => '#d9a27c', 'none', 7, 13, 0);
  for (const side of [-1, 1]) man.ball([side * 0.085, 1.19, 0.215], 0.024, 1.25, () => '#2a211e', 'none', 4, 6, 0);
  man.box([0, 1.1, 0.2], [0.13, 0.03, 0.05], '#4a3527');
  man.ball([0, 1.25, -0.03], 0.234, 0.95, () => '#4a3527', 'none', 6, 13, 0.02);
  man.cone([0, 1.36, -0.01], 0.39, 0.37, 0.025, 14, () => '#e8cf94', 'fabric').cone([0, 1.385, -0.01], 0.37, 0.001, 0.01, 14, () => '#e8cf94', 'fabric').cone([0, 1.38, -0.01], 0.205, 0.19, 0.05, 12, () => '#b52f38', 'fabric').cone([0, 1.43, -0.01], 0.19, 0.18, 0.05, 12, () => '#e8cf94', 'fabric').cone([0, 1.48, -0.01], 0.18, 0.001, 0.01, 12, () => '#e8cf94', 'fabric');
  const mesh = man.mesh(prop);
  mesh.castShadow = true;
  mesh.scale.setScalar(0.94);
  return mesh;
}

interface Facade {
  axis: 'x' | 'z';
  /** 벽이 서 있는 자리와, 벽을 따라 이어지는 범위 */
  at: number;
  from: number;
  to: number;
  /** 벽을 보는 쪽 */
  side: 1 | -1;
}

/** 비치는 벽의 높이(m) */
const TALL = 16;
const SHEET = { w: 1024, h: 1280, row: 256 };

/**
 * 물길에 비친 집들. 양쪽 벽을 정면에서 한 번 찍어 두고, 물결에 꺾인 시선이 어느 벽에 닿는지 계산해서 그 자리의 색을 보인다.
 * 축을 따라 곧게 놓인 벽만 비출 수 있다.
 */
function mirror(area: Area, city: Group, facades: Facade[], waters: [number, number, number, number][]): { bake: () => void } {
  const { renderer } = area.stage.engine;
  const target = new WebGLRenderTarget(SHEET.w, SHEET.h, { generateMipmaps: true, minFilter: LinearMipmapLinearFilter, magFilter: LinearFilter });
  // 색은 제곱근으로 줄여 담고, 투명도에는 벽이 있는지(절반)와 빛나는 정도(나머지 절반)를 담는다.
  const flash = new ShaderMaterial({
    vertexColors: true,
    vertexShader: /* glsl */ `
attribute vec4 _surf;
varying vec4 vTone;
void main() {
  vec4 at = vec4(position, 1.0);
  vec3 tone = color.rgb;
#ifdef USE_INSTANCING
  at = instanceMatrix * at;
#endif
#ifdef USE_INSTANCING_COLOR
  tone *= instanceColor.rgb;
#endif
  vTone = vec4(tone * (0.55 + 0.45 * color.a), _surf.b);
  gl_Position = projectionMatrix * modelViewMatrix * at;
}`,
    fragmentShader: /* glsl */ `
varying vec4 vTone;
void main() { gl_FragColor = vec4(sqrt(clamp(vTone.rgb, 0.0, 1.0)), 0.5 + 0.5 * clamp(vTone.a, 0.0, 1.0)); }`,
  });
  const flats = facades.filter(({ axis }) => axis === 'z');
  const ordered = [...flats, ...facades.filter(({ axis }) => axis === 'x')];
  const thin = Math.floor(SHEET.w / Math.max(1, ordered.length - flats.length));
  const cells = ordered.map((_, i) => (i < flats.length ? [0, i * SHEET.row, SHEET.w, SHEET.row] : [(i - flats.length) * thin, flats.length * SHEET.row, thin, SHEET.row]));

  const bake = () => {
    const booth = new Scene();
    const parent = city.parent;
    booth.overrideMaterial = flash;
    booth.add(city);
    const before = renderer.getRenderTarget();
    const back = renderer.getClearColor(new Color());
    const alpha = renderer.getClearAlpha();
    const shadows = renderer.shadowMap.autoUpdate;
    renderer.shadowMap.autoUpdate = false;
    renderer.setClearColor('#000000', 0);
    target.scissorTest = false;
    target.viewport.set(0, 0, SHEET.w, SHEET.h);
    renderer.setRenderTarget(target);
    renderer.clear();
    ordered.forEach(({ axis, at, from, to, side }, i) => {
      const lens = new OrthographicCamera(-(to - from) / 2, (to - from) / 2, TALL / 2, -TALL / 2, 0.1, axis === 'z' ? 10 : 5);
      const middle = (from + to) / 2;
      const off = at + side * (axis === 'z' ? 3 : 2.4);
      lens.position.set(axis === 'z' ? middle : off, TALL / 2, axis === 'z' ? off : middle);
      lens.lookAt(axis === 'z' ? middle : at, TALL / 2, axis === 'z' ? at : middle);
      const [x, y, w, h] = cells[i];
      target.viewport.set(x, y, w, h);
      target.scissor.set(x, y, w, h);
      target.scissorTest = true;
      renderer.setRenderTarget(target);
      renderer.render(booth, lens);
    });
    target.scissorTest = false;
    renderer.setRenderTarget(before);
    renderer.setClearColor(back, alpha);
    renderer.shadowMap.autoUpdate = shadows;
    parent?.add(city);
  };
  bake();

  const material = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -4,
    uniforms: {
      ...air,
      uSheet: { value: target.texture },
      // [자리, 시작, 끝, 좌우가 뒤집혔는지]
      uWall: { value: ordered.map(({ axis, at, from, to, side }) => new Vector4(at, from, to, (axis === 'z') === (side === 1) ? 0 : 1)) },
      uCell: { value: cells.map(([x, y, w, h]) => new Vector4(x / SHEET.w, y / SHEET.h, w / SHEET.w, h / SHEET.h)) },
      uFace: { value: ordered.map(({ side }) => new Vector4(side)) },
    },
    vertexShader: /* glsl */ `
varying vec3 vWorld;
varying vec2 vAt;
void main() {
  vAt = position.xz;
  vWorld = (modelMatrix * vec4(position, 1.0)).xyz;
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
}`,
    fragmentShader: /* glsl */ `
#define COUNT ${ordered.length}
#define FLAT ${flats.length}
uniform sampler2D uSheet;
uniform vec4 uWall[COUNT], uCell[COUNT], uFace[COUNT];
uniform vec3 uSkyLight, uKeyDir, uKeyColor;
uniform float uTime, uLamps;
varying vec3 vWorld;
varying vec2 vAt;
${hazeChunk}
void main() {
  vec3 ray = vWorld - cameraPosition;
  float dist = length(ray);
  ray /= dist;
  vec2 p = vAt;
  float s = uTime;
  float calm = 1.0 / (1.0 + dist * 0.028);
  vec2 slope = vec2(
    sin(p.x * 1.7 + s * 1.1) + 0.6 * sin(p.x * 4.3 - p.y * 2.9 + s * 1.7) + 0.45 * sin(p.x * 9.1 + p.y * 4.0 - s * 2.6),
    sin(p.y * 2.3 - s * 0.9 + p.x * 0.6) + 0.6 * sin(p.y * 5.1 + p.x * 2.3 + s * 1.5) + 0.45 * sin(p.y * 10.3 - p.x * 3.1 + s * 2.9)
  ) * 0.026 * calm;
  vec3 n = normalize(vec3(-slope.x, 1.0, -slope.y));
  vec3 r = reflect(ray, n);
  r.y = abs(r.y) + 0.004;
  float best = 1e5;
  vec4 hit = vec4(0.0);
  float high = 0.0;
  vec3 face = vec3(0.0);
  for (int i = 0; i < COUNT; i++) {
    vec4 wall = uWall[i];
    bool level = i < FLAT;
    float go = level ? r.z : r.x;
    if (abs(go) < 1e-4) continue;
    float t = (wall.x - (level ? p.y : p.x)) / go;
    if (t <= 0.02 || t >= best) continue;
    float u = ((level ? p.x + r.x * t : p.y + r.z * t) - wall.y) / (wall.z - wall.y);
    float v = r.y * t / ${TALL.toFixed(1)};
    if (u < 0.002 || u > 0.998 || v > 0.99) continue;
    if (wall.w > 0.5) u = 1.0 - u;
    vec4 c = textureLod(uSheet, uCell[i].xy + vec2(u, max(v, 0.004)) * uCell[i].zw, clamp(log2((dist + t) * 0.05), 0.0, 3.5));
    if (c.a < 0.12) continue;
    best = t;
    hit = c;
    high = v;
    face = level ? vec3(0.0, 0.0, uFace[i].x) : vec3(uFace[i].x, 0.0, 0.0);
  }
  float cover = smoothstep(0.12, 0.46, hit.a);
  if (cover < 0.01) discard;
  vec3 tone = hit.rgb * hit.rgb / max(cover * cover, 0.2);
  vec3 color = tone * (uSkyLight * 0.95 + uKeyColor * max(dot(face, uKeyDir), 0.0));
  color += tone * max(hit.a - 0.5, 0.0) * 2.0 * (0.25 + 5.5 * uLamps);
  float graze = 1.0 - max(dot(-ray, n), 0.0);
  // 지붕 쪽으로 갈수록 하늘빛에 녹아든다.
  float strength = mix(0.34, 0.82, smoothstep(0.35, 0.97, graze)) * (1.0 - 0.75 * smoothstep(0.5, 0.96, high));
  gl_FragColor = vec4(applyAir(color * 0.86, vWorld), strength * cover);
  ${outputChunk}
}`,
  });
  const corners = waters.flatMap(([x0, x1, z0, z1]) => [x0, 0, z0, x0, 0, z1, x1, 0, z0, x1, 0, z0, x0, 0, z1, x1, 0, z1]);
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(new Float32Array(corners), 3));
  const mesh = new Mesh(geometry, material);
  mesh.position.y = 0.012;
  mesh.renderOrder = 3;
  mesh.frustumCulled = false;
  area.group.add(mesh);
  return { bake };
}
