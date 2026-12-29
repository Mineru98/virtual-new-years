import { CatmullRomCurve3, Color, Group, InstancedMesh, Matrix4, Mesh, MeshStandardMaterial, Quaternion, TubeGeometry, Vector3, type Object3D } from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { ClipName } from '../../player/avatar';
import { games, heart } from '../../ui/games';
import { josa } from '../../ui/josa';
import { tune } from '../../world/air';
import { createBlossom } from '../../world/blossom';
import { fbm, seeded, smoothstep } from '../../world/noise';
import type { Area, Point } from '../area';
import { bulbs, crowd, falling, gateway, recolor } from '../decor';
import { bush, roundTree, Shape } from '../plants';

/** 길과 모래밭의 높이 */
const Y = 0.4;
/** 두 끝이 닿을 듯한 다리의 가운데 */
const BRIDGE: readonly [number, number] = [-36, 14.5];
const SILKS = ['#ff5a45', '#ffb52e', '#ff86b4', '#4fc4ba', '#ffe28c', '#b887ff'];

/** 강가의 꽃배 시장에서 등 걸린 옛 거리, 떡 찌는 마당, 노을 다리, 꽃나무 언덕과 해변으로 이어지는 강 마을 */
export default async (area: Area): Promise<void> => {
  const [town, palms, boats, abroad] = await Promise.all(['vietnam', 'palms', 'boats', 'abroad'].map((file) => area.model(file)));
  const node = (from: Map<string, Object3D>, name: string) => from.get(name) as Object3D;
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, mix, timing, trace, write } = games(sound);
  const random = seeded(143);

  area.hour = 17 * 60 + 8;
  area.arrive = [26.5, 2.4, -Math.PI / 2];
  area.walk = [[-45, 34.2, -1.2, 5.5], [-8, -0.9, -12.6, 0], [-42, -21.5, -32, 0], [-42, -13, -32, -9.5], [-40, -32.5, 5, 24.6], [-58, -14, 22.4, 45], [-16.3, -13.7, 5, 8.7]];
  area.waves = 0.4;
  area.flight = { from: [122, 54, -92], to: [-128, 30, -66], eye: [4, 5, 19] };
  area.sail = { from: [-190, 0, 84], to: [-92, 0, 30], eye: [-50, 5, 30] };

  // 땅. 강이 마을을 가로질러 서쪽 바다로 나가고, 해는 강 끝의 바다로 진다.
  const river = (x: number, z: number) => smoothstep(7.95, 6.1, Math.abs(z - 14 - 0.012 * Math.max(0, x - 42) ** 2));
  const sea = (x: number, z: number) => smoothstep(-52 - 5 * fbm(z / 17, 3, 2), -70, x);
  const trail = (z: number) => -27 + 2.2 * Math.sin(z / 5);
  const height = (x: number, z: number) => {
    const wild = 9 + 24 * fbm(x / 34, z / 34, 3);
    const bank = smoothstep(9, 34, Math.abs(z - 14 - 0.012 * Math.max(0, x - 42) ** 2));
    const hills = Math.max(smoothstep(-36, -78, z), smoothstep(50, 98, x), 0.75 * smoothstep(48, 84, z)) * wild * (0.12 + 0.88 * bank);
    const garden = 3.8 * smoothstep(-8.5, -20, z) * smoothstep(-48, -40, x) * smoothstep(-9, -16, x);
    const wet = Math.max(river(x, z), sea(x, z));
    return (Y + hills + garden) * (1 - wet) - Math.max(2.2 * river(x, z), 4.5 * sea(x, z));
  };
  const ground = (x: number, z: number) => area.terrain.heightAt(area.at(x, 0, z).x, area.at(x, 0, z).z);
  const sandy = (x: number, z: number) => z > 20 && x < -9 && z < 50;
  area.ground({
    width: 220,
    depth: 220,
    sea: true,
    height,
    paint: (x, z, y) => {
      if (y < 0.12) return sandy(x, z) || x < -48 ? { color: '#cbb487', layer: 'sand' } : { color: '#6d6a58', layer: 'stone' };
      if (sandy(x, z) || (x < -47 && y < 2)) return { color: fbm(x / 7, z / 7, 2) > 0.5 ? '#efdab0' : '#e7cf9f', layer: 'sand' };
      if (z > -2.4 && z < 8 && x < 40) return { color: Math.abs(z - 2) < 1.1 ? '#c2ad90' : '#b39c7e', layer: 'stone' };
      if (z > -14 && z < 0 && x > -9 && x < 0) return { color: '#ab8f6b', layer: 'stone' };
      if (z > 19 && z < 25) return { color: '#ab9678', layer: 'stone' };
      if (x < -20 && x > -40 && z < 0 && z > -30 && (Math.abs(x - trail(z)) < 1.6 || Math.hypot(x + 27, z + 21.5) < 4.4)) return { color: '#cdb68c', layer: 'sand' };
      const deep = fbm(x / 13, z / 13, 2);
      return { color: y > 6 ? (deep > 0.5 ? '#587a45' : '#4c6d3e') : deep > 0.5 ? '#86a052' : '#76934a', layer: 'grass' };
    },
  });

  // 강둑의 돌벽과 물가 계단, 나무 선착장
  const stone = new Shape();
  for (let k = 0; k < 47; k++) {
    const x = -46 + k * 2.1;
    if (Math.abs(x - BRIDGE[0]) > 2.3 && Math.abs(x + 15) > 2.3) stone.box([x, -1.6, 6.25], [2.08, 2.3 + (k % 2 ? 0 : 0.03), 0.62], k % 3 ? '#a99b82' : '#998b74', 'stone');
    if (x > -10) stone.box([x, -1.6, 21.75], [2.08, 2.3, 0.62], k % 3 ? '#a09279' : '#92846d', 'stone');
  }
  for (const x of [-38.4, -33.6]) stone.box([x, -1.6, 5.6], [0.7, 2.9, 1.9], '#b0a187', 'stone');
  for (let k = 0; k < 6; k++) stone.box([-15, Y - 0.16, 6 + k * 0.52], [2.9, 0.14, 0.49], k % 2 ? '#8f6c49' : '#7f5f40', 'wood');
  for (const [x, z] of [[-16.4, 6.6], [-13.6, 6.6], [-16.4, 8.6], [-13.6, 8.6]] as const) stone.cone([x, -2, z], 0.1, 0.09, 3.1, 7, () => '#6b4e35', 'bark');
  // 떡 찌는 마당의 담장
  for (let k = 0; k < 4; k++) stone.box([-7.3 + k * 1.92, Y - 0.2, -13.4], [1.92, 2.5, 0.35], k % 2 ? '#dda53f' : '#d59a37', 'plaster').box([-7.3 + k * 1.92, Y + 2.3, -13.4], [1.92, 0.16, 0.62], '#8a5a3c', 'shingle');
  const walls = stone.mesh(prop);
  walls.castShadow = walls.receiveShadow = true;
  area.group.add(walls);
  area.deck(-15, 7.3, 1.45, 1.65, Y - 0.02);

  // 노란 집들. 물 빠진 노랑, 살구색, 레몬색이 섞여 있다.
  const near: [number, number, number, number][] = [];
  for (const x of [29, 22.3, 15.6, 8.9, 2.6, -11.5, -18]) near.push([x, Y, -4.7, 0]);
  near.push([41.5, Y, 1.2, -Math.PI / 2], [41.5, Y, -5.4, -Math.PI / 2]);
  const far: [number, number, number, number][] = [];
  for (const [x, z] of [[-5.6, 27.8], [1, 27.5], [10.4, 27.9], [17, 27.6], [27.4, 27.8]] as const) far.push([x, Y, z, Math.PI]);
  const paints = ['#ffffff', '#ffe2c4', '#f2f0dc'];
  paints.forEach((color, k) => {
    const house = recolor(node(town, 'hoian-house'), color);
    // 해가 앞에서 비추어 그림자는 집 뒤로 떨어지므로 그리지 않는다.
    area.many(house, [...near, ...far].filter((_, i) => i % 3 === k), false);
  });
  for (const [x, , z, turn] of near) area.box(x, z - (turn ? 0 : 0.35), 3.2, 2.62, turn);

  // 길을 가로질러 건 비단 등. 바람에 천천히 흔들린다.
  const strings: Vector3[][] = [];
  const silks: { at: Vector3; color: string }[] = [];
  const poles = new Shape();
  for (let k = 0; k < 11; k++) {
    const x = 24.6 - k * 4.4;
    const from = new Vector3(x, 4.35, -2);
    const to = new Vector3(x - 0.7, 4.75, 5.75);
    const point = (t: number) => from.clone().lerp(to, t).setY(from.y + (to.y - from.y) * t - 0.55 * 4 * t * (1 - t));
    strings.push([0, 0.2, 0.4, 0.6, 0.8, 1].map(point));
    [0.14, 0.33, 0.52, 0.71, 0.9].forEach((t, i) => silks.push({ at: point(t), color: SILKS[(k * 2 + i) % SILKS.length] }));
    poles.cone([to.x, Y, to.z], 0.075, 0.05, 4.4, 7, (up) => (Math.round(up * 14) % 3 ? '#b79a5a' : '#8f7640'), 'bark');
    if (Math.abs(to.x - BRIDGE[0]) > 2) area.post(to.x, to.z, 0.12);
  }
  // 선착장 위의 등과 마당의 등
  for (const [a, b] of [[new Vector3(-17.2, 4.6, 5.9), new Vector3(-16.2, 3.3, 9)], [new Vector3(-7.9, 3.6, -5), new Vector3(-1, 3.6, -9)], [new Vector3(-1, 3.6, -5), new Vector3(-7.9, 3.6, -9.6)]] as const) {
    const point = (t: number) => a.clone().lerp(b, t).setY(a.y + (b.y - a.y) * t - 0.9 * t * (1 - t));
    strings.push([0, 0.25, 0.5, 0.75, 1].map(point));
    for (const t of [0.2, 0.5, 0.8]) silks.push({ at: point(t), color: SILKS[silks.length % SILKS.length] });
  }
  poles.cone([-16.2, -1, 9], 0.07, 0.05, 4.4, 7, () => '#8f7640', 'bark');
  const wires = new Mesh(mergeGeometries(strings.map((points) => new TubeGeometry(new CatmullRomCurve3(points), 12, 0.012, 3))), tune(new MeshStandardMaterial({ color: '#3a2c22', roughness: 0.9 }), undefined, 'plain'));
  area.group.add(wires);
  const lanterns = swinging(area, recolor(node(town, 'silk-lantern'), '#ffffff', 0.62), silks);
  area.onUpdate((_, time) => lanterns(time));
  for (const [i, x] of [23, 15.5, 8, 0.5, -7, -11.5, -19].entries()) area.lamp(x, 3.3, 1.8, { color: ['#ff9a5c', '#ffc36a', '#ff8f86'][i % 3], power: 8, reach: 8.5 });
  for (const x of [-2, 11, 24]) area.lamp(x, 3, 23.6, { color: '#ffb868', power: 8, reach: 9 });
  area.lamp(-4.4, 3.4, -7.4, { color: '#ffb35e', power: 8, reach: 8, always: true });
  area.lamp(-15, 2.8, 8.4, { color: '#ff9f7c', power: 7, reach: 7 });

  // 강가의 꽃배와 물가에 늘어놓은 화분
  const market: [number, number, number, number][] = [[21.6, 0, 8, Math.PI / 2], [13.4, 0, 8.1, -Math.PI / 2], [5.4, 0, 7.95, Math.PI / 2], [-3.2, 0, 8.05, -Math.PI / 2], [12, 0, 19.9, Math.PI / 2]];
  const moored = area.many(node(town, 'flower-boat'), market, false);
  const pots = new Shape().cone([0, 0, 0], 0.15, 0.2, 0.26, 9, () => '#a65b3b', 'stone');
  for (let k = 0; k < 8; k++) pots.ball([Math.cos(k * 2.4) * 0.078 * Math.sqrt(k), 0.45 - 0.018 * k, Math.sin(k * 2.4) * 0.075 * Math.sqrt(k)], 0.095, 0.8, (up) => (up > -0.3 ? '#ffffff' : '#7d9a5a'), 'none', 3, 5, 0.1);
  const marigolds: { at: [number, number, number]; color: string }[] = [];
  for (let k = 0; k < 50; k++) {
    const row = k % 2;
    const x = 25 - Math.floor(k / 2) * 1.2;
    if (Math.abs(x - 13.4) < 1.9 || Math.abs(x + 4) < 1.6) continue;
    marigolds.push({ at: [x + row * 0.4, Y, 5.72 - row * 0.5], color: ['#ffa51f', '#ffc93a', '#ff7a2c', '#f7577a'][(k * 7 + Math.floor(k / 5)) % 4] });
  }
  scatter(area, pots.mesh(prop), marigolds);
  // 새해에 집집이 들이는 금귤나무와 복사꽃 가지
  const kumquat = new Shape().cone([0, 0, 0], 0.26, 0.36, 0.42, 10, () => '#3f6fa8', 'stone').cone([0, 0.4, 0], 0.045, 0.03, 0.5, 6, () => '#6b4d3a', 'bark');
  kumquat.cone([0, 0.72, 0], 0.52, 0.08, 1.15, 10, (_, side) => (side * 10) % 3 < 1 ? '#4f7f3a' : '#3f6d33', 'grass', 0.12);
  for (let k = 0; k < 15; k++) kumquat.ball([Math.cos(k * 2.4) * (0.5 - k * 0.024), 0.85 + k * 0.062, Math.sin(k * 2.4) * (0.5 - k * 0.024)], 0.068, 1, () => '#ff9a26', 'none', 3, 5, 0);
  const peach = new Shape().cone([0, 0, 0], 0.2, 0.27, 0.5, 9, () => '#c9473a', 'stone');
  for (let k = 0; k < 8; k++) {
    const a = k * 2.4;
    for (let j = 1; j < 7; j++) {
      const far = 0.095 * j * (0.45 + 0.4 * ((k * 5) % 3));
      const at = [Math.cos(a) * far, 0.4 + j * 0.21, Math.sin(a) * far];
      peach.cone(at, 0.02, 0.016, 0.24, 3, () => '#5b4034', 'bark');
      if (j > 1) peach.ball([at[0] + 0.06 * Math.sin(j * 9 + k), at[1] + 0.1, at[2] + 0.06 * Math.cos(j * 7 + k)], 0.085, 0.8, (_, i) => (i % 3 ? '#ff9cbb' : '#ffd0dc'), 'none', 3, 5, 0.2);
    }
  }
  const trees = (z: number, xs: number[]): [number, number, number, number][] => xs.map((x) => [x, Y, z, x]);
  area.many(kumquat.mesh(prop), [...trees(-1.75, [25.6, 19, 12.2, -14.8]), [-7.6, Y, -11.9, 0], [-1.3, Y, -12.4, 1], [-1.3, Y, -3.2, 2]], false);
  area.many(peach.mesh(prop), [...trees(-1.75, [32, 5.7, -8.5, -21.2]), [-7.7, Y, -4, 1], [-5.2, Y, -12.8, 3]], false);
  for (const [x, z] of [[-7.6, -11.9], [-1.3, -12.4], [-1.3, -3.2], [-7.7, -4], [-5.2, -12.8]] as const) area.post(x, z, 0.3);

  // 사람들. 볕을 가리는 뾰족한 잎 모자를 썼다.
  const silk = ['#e8596a', '#f3c34e', '#5fb3a4', '#f4f0e4', '#7f90d6', '#ee9ab8'];
  const shoppers: [number, number, number, number][] = [[20.6, Y, 4.3, 0.2], [21.7, Y, 4.5, -0.2], [17.4, Y, 1.2, 1.9], [18.3, Y, 0.8, -1.3], [9.4, Y, 4.4, 0.1], [8.4, Y, 4.2, 0.4], [4.4, Y, 0.4, 2.6], [5.3, Y, 0.2, -2.8], [-8.7, Y, 3.6, 0.9], [-7.9, Y, 4.2, -2.2], [-20.6, Y, 1.2, 1.2], [-21.4, Y, 3.8, 0.3]];
  crowd(area, shoppers, { coats: silk, seed: 31 });
  const sellers: [number, number, number, number][] = [[24.2, 0.1, 8, Math.PI], [10.8, 0.1, 8.1, Math.PI], [2.8, 0.1, 7.95, Math.PI], [-0.6, 0.1, 8.05, Math.PI]];
  shadeless(crowd(area, sellers, { coats: ['#6b4a3a', '#7a3f55', '#3f5f6b'], seed: 32 }));
  const seated: [number, number, number, number][] = [[-41, Y - 0.05, 34.2, -1.4], [-40.2, Y - 0.05, 35, -1.7], [-37.6, Y - 0.05, 29, -1.5]];
  shadeless(crowd(area, seated, { pose: 'sit', coats: silk, seed: 33 }));
  const straw = new Shape().cone([0, 0, 0], 0.36, 0.02, 0.25, 12, (up) => (up > 0.6 ? '#f2e2b8' : '#e4cf9c'), 'fabric').cone([0, 0.005, 0], 0.02, 0.36, 0.01, 12, () => '#b89f6c', 'fabric');
  const caps: [number, number, number, number, number][] = [];
  for (const [spots, seed, drop, every] of [[shoppers, 31, 0, 2], [sellers, 32, 0, 1], [seated, 33, 0.12, 2]] as const) {
    const again = seeded(seed);
    spots.forEach(([x, y, z, turn], i) => {
      const tall = 0.94 + again() * 0.18;
      again();
      if (i % every === 0) caps.push([x, y + (1.32 - drop) * tall, z, turn, tall]);
    });
  }
  area.many(straw.mesh(prop), caps, false);

  // 강을 오가는 나룻배
  const ferry = area.place(node(boats, 'long-boat'), 40, 0, 14);
  ferry.add(shadeless(crowd(area, [[0.33, 0, 1.3, 0], [-0.33, 0, 1.3, 0], [0.33, 0, -1.3, 0]], { pose: 'sit', coats: silk, seed: 34 })));

  // 두 끝이 닿을 듯한 다리. 바다 쪽으로 휘어 있다.
  const [bx, bz] = BRIDGE;
  area.put(node(town, 'sunset-bridge'), bx, 0, bz, -Math.PI / 2);
  const walk: [number, number, number, number][] = [[0.6, 2.37, 1.7, 0.7], [1.12, 2.19, 1.35, 0.72], [2.02, 1.9, 0.78, 0.76], [2.92, 1.63, 0.31, 0.81], [4.27, 1.26, -0.2, 0.87], [5.62, 0.95, -0.45, 0.93], [7.42, 0.62, -0.38, 1.02], [9.6, 0.42, 0, 1.1]];
  for (const side of [-1, 1]) {
    for (let k = 0; k < walk.length - 1; k++) {
      const [a, top, da, half] = walk[k];
      const [b, low, db] = walk[k + 1];
      const x0 = bx - db;
      const z0 = bz + side * b;
      const x1 = bx - da;
      const z1 = bz + side * a;
      area.deck((x0 + x1) / 2, (z0 + z1) / 2, half, Math.hypot(x1 - x0, z1 - z0) / 2 + 0.06, low, top - low, Math.atan2(x1 - x0, z1 - z0));
    }
  }
  // 틈은 한 걸음이면 건넌다.
  area.deck(bx - 1.7, bz, 0.7, 0.66, 2.37);
  /** 가운데에서 side 쪽으로 far만큼 떨어진 다리 위의 자리 */
  const onBridge = (side: number, far: number): Point => {
    const k = Math.max(0, walk.findIndex(([a]) => a > far) - 1);
    const [a, y0, d0] = walk[k];
    const [b, y1, d1] = walk[k + 1];
    const t = Math.max(0, Math.min(1, (far - a) / (b - a)));
    return [bx - d0 - (d1 - d0) * t, y0 + (y1 - y0) * t, bz + side * far];
  };
  area.lamp(bx + 0.6, 2.6, bz - 9.4, { color: '#ffc184', power: 7, reach: 8 });
  area.lamp(bx + 0.6, 2.6, bz + 9.4, { color: '#ffc184', power: 7, reach: 8 });

  // 야자수와 숲
  const coconut: [number, number, number, number, number][] = [];
  const fan: [number, number, number, number, number][] = [];
  for (const [x, z, turn, size] of [[-43.4, 27.4, 2.6, 0.95], [-50.6, 37, 3.4, 1], [-40.6, 41.4, 2.9, 1.1], [-30, 33, 0.8, 1], [-24.6, 28, 2.2, 0.9], [-20, 37.4, 3.6, 1.05], [-33.4, 44.6, 1.2, 1.1], [-52, 45.4, 2.4, 1], [-46.6, -3.6, 3.3, 0.9], [-43.6, 3.6, 3, 0.85]] as const) coconut.push([x, Y - 0.1, z, turn, size]);
  for (const [x, z, size] of [[26, -11, 1.1], [18.6, -10.4, 1], [12, -11.6, 1.2], [5.6, -10.6, 1], [-9.4, -10.6, 1], [35, -4.6, 1], [36.2, -9.6, 1.15], [-4.4, -16, 1.1], [31, -12, 1]] as const) fan.push([x, Y - 0.05, z, x, size]);
  for (const [x, , z] of [...coconut, ...fan]) area.post(x, z, 0.28);
  for (let k = 0; k < 24; k++) {
    const x = -46 + random() * 128;
    const z = random() < 0.5 ? -20 - random() * 46 : 34 + random() * 40;
    if (height(x, z) < 0.3 || height(x, z) > 20 || (z < 0 && x < -12 && z > -34) || (z > 0 && x < -13 && z < 48)) continue;
    (k % 2 ? fan : coconut).push([x, ground(x, z) - 0.15, z, random() * 6, 0.9 + random() * 0.5]);
  }
  area.many(node(palms, 'palm-a'), coconut.slice(0, 10));
  area.many(node(palms, 'palm-a'), coconut.slice(10), false);
  area.many(node(palms, 'palm-b'), fan, false);
  const greens: [number, number, number, number, number][] = [];
  for (let k = 0; k < 90; k++) {
    const x = -92 + random() * 190;
    const z = random() < 0.6 ? -36 - random() * 50 : 50 + random() * 40;
    if (height(x, z) < 1) continue;
    greens.push([x, ground(x, z) - 0.3, z, random() * 6, 1 + random() * 1.1]);
  }
  const close: [number, number, number, number, number][] = [];
  for (const [x, z, s] of [[-13, -14, 1], [-17.6, -13, 0.9], [-10.6, -22, 1.1], [-43.6, -16, 1.1], [-44.4, -27, 1.2], [0.6, -17.6, 1.2], [9, -18, 1.1], [21, -17, 1.2]] as const) close.push([x, ground(x, z) - 0.1, z, x, s]);
  area.many(roundTree(prop, ['#5f8a45', '#729a4d', '#4d763c']), close);
  area.many(farTree(prop, ['#5f8a45', '#729a4d', '#4d763c'], '#6b4d3a'), greens, false);
  area.many(node(palms, 'bougain'), [[32.6, Y, -5, 0, 1.2], [-21.9, Y, -3.4, 1.4, 1.1], [-0.9, Y + 0.1, -9.9, -1.5, 1], [-33, Y, -2.2, 0.3, 1], [37.4, Y, 5, 0.4, 1.1], [-11, Y, 24, 2, 1.1]]);
  area.many(bush(prop, ['#6b8f4a', '#7da356']), [[-31, Y, -4.6, 0, 1], [-23.4, Y, -7, 1, 1.1], [-22.8, ground(-22.8, -13), -13, 2, 1.2], [-31.6, ground(-31.6, -12.4), -12.4, 1, 1], [-18, Y, 24.6, 2, 1.2], [-26, Y, 40, 1, 1.3]]);

  // 바다의 돌섬들. 해가 지는 쪽은 비워 둔다.
  const isles = new Shape();
  for (const [x, z, r, h] of [[-150, -46, 15, 34], [-128, -20, 9, 22], [-176, -14, 14, 27], [-196, -70, 20, 42], [-162, 8, 6, 14], [-150, 92, 11, 25], [-178, 110, 16, 36], [-128, 128, 12, 24], [-210, 78, 9, 18], [-104, -62, 12, 28]] as const) {
    isles.cone([x, -1, z], r, r * 0.66, h * 0.72, 11, (up, side) => (up > 0.55 + 0.3 * Math.sin(side * 31) ? '#55714a' : '#7d7b6c'), 'rock', 0.12);
    isles.ball([x, h * 0.66, z], r * 0.72, 0.62, (up) => (up > -0.2 ? '#4f7046' : '#6f7362'), 'grass', 5, 10, 0.12);
  }
  area.group.add(isles.mesh(prop));

  // 꽃나무 언덕
  const hill = (x: number, z: number): [number, number, number] => [x, ground(x, z), z];
  const cherries: [number, number, number, number, number][] = [];
  for (const [x, z, turn, size] of [[-31.6, -24.4, 0.4, 1.05], [-23, -25, 2.6, 1.1], [-34.8, -17.6, 4, 0.95], [-20.6, -18.4, 1.2, 1], [-27.6, -29, 3.2, 1.15], [-30.6, -10.6, 2, 0.8]] as const) {
    cherries.push([...hill(x, z), turn, size]);
    area.post(x, z, 0.34);
  }
  area.many(node(abroad, 'blossom-tree'), cherries, false);
  const holder = area.place(undefined, 0, -50, 0);
  const sample = createBlossom(holder, area.stage.world.scale).children[0] as InstancedMesh;
  holder.removeFromParent();
  const flowers = new InstancedMesh(sample.geometry, sample.material, sample.count * cherries.length);
  const one = new Matrix4();
  const place = new Matrix4();
  cherries.forEach(([x, y, z, turn, size], i) => {
    place.compose(new Vector3(x, y, z), new Quaternion().setFromAxisAngle(UP, turn), new Vector3(size, size, size));
    for (let k = 0; k < sample.count; k++) {
      sample.getMatrixAt(k, one);
      flowers.setMatrixAt(i * sample.count + k, one.premultiply(place));
    }
  });
  flowers.computeBoundingSphere();
  flowers.castShadow = true;
  area.group.add(flowers);
  area.many(farTree(prop, ['#f7b3c8', '#fbcad8', '#ee9cb8'], '#5b4438'), [[-37.6, 0, -26.6], [-17, 0, -26], [-20, 0, -31], [-45, 3.4, -34], [-34, 5, -38], [-22, 5.4, -40], [-12, 3, -36], [-41, 6, -44], [-28, 9, -48], [-8, 4, -30], [-15, 9, -48]].map(([x, , z], i) => [x, ground(x, z) - 0.2, z, i, 1.1 + 0.1 * (i % 3)] as const), false);
  area.lamp(-26, ground(-26, -20) + 2.6, -19, { color: '#ffc1cf', power: 8, reach: 10 });
  area.lamp(-27.6, 2.8, -6, { color: '#ffb87a', power: 7, reach: 8 });

  // 해변의 파라솔과 가게
  area.many(node(palms, 'parasol'), [[-47, Y, 32, -Math.PI / 2], [-46.2, Y, 37.6, -Math.PI / 2 + 0.1], [-45.6, Y, 26.4, -Math.PI / 2 - 0.12]]);
  for (const z of [32, 37.6, 26.4]) area.box(-46.4, z, 0.7, 1.15);
  const bar = area.place(node(palms, 'beach-bar'), -34, Y, 39.4, -Math.PI / 2 - 0.25);
  const board = area.sign('야자 그늘', { width: 1.6, height: 0.34, back: '#5a3a26', color: '#ffe3b0' });
  board.position.set(0, 2.18, 1.29);
  bar.add(board);
  area.box(-34, 39.4, 2.5, 1.9, -Math.PI / 2 - 0.25);
  area.lamp(-36.4, 2.5, 38.8, { power: 9, reach: 9 });
  area.lamp(-45, 2.2, 32, { color: '#ffc27e', power: 6, reach: 8 });
  bulbs(area, [[[-43.4, 3.4, 27.4], [-36.6, 3, 37], 0.7]], { colors: ['#ffd08a', '#ff9d6b', '#ffe9c4'] });
  // 대나무로 엮은 바구니 배
  const basket = new Shape().ball([0, 0.62, 0], 1, 0.62, (up) => (up > 0 ? '#caa15c' : '#a9803f'), 'fabric', 5, 14, 0);
  const bowl = basket.mesh(prop);
  area.many(bowl, [[-52.4, -0.05, 41, 0, 0.95], [-49.4, 0.35, 41.8, 1, 1]]);
  area.post(-49.4, 41.8, 1);

  gateway(area, 34.7, 2.4, -Math.PI / 2, Y);
  const petals = falling(area, 'petal', 420);
  petals.level = 0.05;

  // 쉬는 자리
  const seats = new Shape();
  for (const [x, z, y] of [[-4, 4.7, Y], [-24.6, -18.2, ground(-24.6, -18.2)]] as const) seats.box([x, y + 0.36, z], [1.9, 0.08, 0.5], '#8a5f3c', 'wood').box([x - 0.75, y, z], [0.14, 0.37, 0.42], '#9b8d77', 'stone').box([x + 0.75, y, z], [0.14, 0.37, 0.42], '#9b8d77', 'stone');
  const planks = seats.mesh(prop);
  planks.castShadow = true;
  area.group.add(planks);
  area.bench({ id: 'vietnam-river', label: '강가에 앉기', seats: [[-4.4, 4.7], [-3.6, 4.7]], y: Y + 0.44, heading: 0, distance: 5 });
  area.bench({ id: 'vietnam-hill', label: '꽃그늘에 앉기', seats: [[-25, -18.2], [-24.2, -18.2]], y: ground(-24.6, -18.2) + 0.44, heading: 0, distance: 5 });
  area.box(-4, 4.6, 0.95, 0.2);

  // 놀거리
  const { stage } = area;
  // 1. 꽃배
  const blooms: Record<string, string> = { '노란 매화': '#ffcf33', '분홍 복사꽃': '#ff8fb2', '주황 금잔화': '#ff8a1f' };
  const bouquets = Object.entries(blooms).map(([name, color]) => {
    const pot = new Shape().cone([0, 0, 0], 0.17, 0.24, 0.3, 10, () => '#c43d34', 'stone').cone([0, 0.24, 0], 0.245, 0.245, 0.05, 10, () => '#f3c65a', 'none');
    for (let k = 0; k < 16; k++) {
      const a = k * 2.4;
      const far = 0.055 * Math.sqrt(k) * 1.5;
      pot.cone([Math.cos(a) * far * 0.4, 0.28, Math.sin(a) * far * 0.4], 0.012, 0.01, 0.42 + 0.1 * Math.sin(k * 5), 5, () => '#5b4a34', 'bark').ball([Math.cos(a) * far, 0.72 + 0.13 * Math.sin(k * 5), Math.sin(a) * far], 0.095, 0.8, (_, i) => (i % 3 ? color : '#fff0c9'), 'none', 4, 7, 0.12);
    }
    const mesh = pot.mesh(prop);
    mesh.castShadow = true;
    const group = area.place(mesh, 13.45, Y, 5.35);
    group.visible = false;
    return { name, group };
  });
  const flowerView = { eye: [15.6, 1.75, 8.5], look: [13.2, 1.15, 4.2] } as const;
  area.doing({
    id: 'vietnam/flowerboat',
    label: '꽃배에서 꽃 고르기',
    at: [13.4, Y, 4.4],
    reach: 2.4,
    places: [
      { at: [12.95, Y, 4.75], heading: 0.12 },
      { at: [13.85, Y, 4.75], heading: -0.12 },
    ],
    view: { eye: [17, 2.5, 2.2], look: [12.6, 0.85, 6.6] },
    line: '설을 앞둔 강가에 꽃을 가득 실은 배가 닿았어요.',
    steps: [
      { label: '꽃배 들여다보기', line: '밤새 노를 저어 온 꽃이래요. 아직 이슬이 맺혀 있어요.', clip: 'reach', wait: 2, view: flowerView },
      {
        label: '올해의 꽃 고르기',
        game: choose('어떤 꽃을 들여갈까요?', [{ name: '노란 매화', note: '남쪽에서 설에 꽂는 꽃', color: '#ffcf33' }, { name: '분홍 복사꽃', note: '북쪽에서 설에 꽂는 꽃', color: '#ff8fb2' }, { name: '주황 금잔화', note: '집 앞에 두 개씩 짝지어 놓는 꽃', color: '#ff8a1f' }]),
        line: (result) => `${josa(result, '을/를')} 골랐어요. 설날 아침에 활짝 피면 복이 온대요.`,
        clip: 'reach',
        sound: 'ornament',
        wait: 2,
        run: (result) => bouquets.forEach(({ name, group }) => (group.visible = name === result)),
      },
      { label: '꽃 한 송이 안겨 주기', line: '가장 예쁜 한 송이는 서로에게 줘요.', item: 'flower', clip: 'reach', hearts: true, sound: 'sparkle', wait: 2.4, view: { eye: [13.5, 1.5, 8.7], look: [13.35, 1.1, 4.5] } },
      { label: '강 따라 바라보기', line: '강 끝까지 꽃배와 등불이 이어져요.', wait: 3, view: { eye: [18.4, 3.1, 7.4], look: [4, 1, 6.2] } },
    ],
    finish: '꽃향기가 손끝에 남았어요.',
    reset: () => bouquets.forEach(({ group }) => (group.visible = false)),
  });

  // 2. 바인쯩
  area.place(node(town, 'craft-table'), -3.5, Y, -8.3);
  area.box(-3.5, -8.4, 0.85, 0.4);
  const pot = new Shape();
  for (const a of [0.4, 2.5, 4.6]) pot.box([-6.5 + Math.cos(a) * 0.5, Y, -9.6 + Math.sin(a) * 0.5], [0.24, 0.34, 0.24], '#9c4f35', 'stone', a);
  pot.cone([-6.5, Y + 0.34, -9.6], 0.56, 0.62, 0.86, 16, (up) => (up > 0.9 ? '#8d9198' : '#5a5d63'), 'metal');
  pot.cone([-6.5, Y + 1.16, -9.6], 0.6, 0.6, 0.02, 16, () => '#4a3f2c', 'none').cone([-6.5, Y + 1.17, -9.6], 0.58, 0.02, 0.01, 16, () => '#7d8a52', 'none');
  for (const x of [-7.12, -5.88]) pot.box([x, Y + 0.95, -9.6], [0.06, 0.05, 0.26], '#3d3f44', 'metal');
  for (let k = 0; k < 5; k++) pot.box([-6.5 + 0.1 * (k - 2), Y + 0.02 + 0.05 * (k % 2), -9.2 + 0.05 * k], [0.09, 0.09, 0.85], k % 2 ? '#6b4a32' : '#7d5a3e', 'bark', 0.4 * (k - 2));
  for (let k = 0; k < 9; k++) pot.box([-7.7, Y + 0.12 * Math.floor(k / 3), -8.2 + 0.16 * (k % 3)], [0.8, 0.12, 0.14], k % 2 ? '#7d5a3e' : '#8e6a4a', 'bark', 0.08 * (k % 3));
  const kettle = pot.mesh(prop);
  kettle.castShadow = kettle.receiveShadow = true;
  area.group.add(kettle);
  area.post(-6.5, -9.6, 0.85);
  const cake = new Shape().box([0, 0, 0], [0.26, 0.09, 0.26], '#4f7d34', 'fabric').box([0, 0.088, 0.045], [0.265, 0.008, 0.016], '#f0e0a8').box([0, 0.088, -0.045], [0.265, 0.008, 0.016], '#f0e0a8').box([0.045, 0.089, 0], [0.016, 0.008, 0.265], '#f0e0a8').box([-0.045, 0.089, 0], [0.016, 0.008, 0.265], '#f0e0a8');
  const cakes = area.many(cake.mesh(prop), [[-3.75, Y + 0.33, -8.02, 0.2, 1.15], [-3.2, Y + 0.33, -8.04, -0.15, 1.15]]);
  const boiled = area.many(cake.mesh(prop), [[-6.68, Y + 1.12, -9.5, 0.4, 1], [-6.35, Y + 1.12, -9.72, 1, 1], [-6.42, Y + 1.14, -9.36, 0.1, 1]]);
  cakes.visible = boiled.visible = false;
  const fire = area.fire(-6.5, Y + 0.02, -9.45, 0.4);
  const steam = area.steam([[-6.5, Y + 1.25, -9.6, 0.75], [-6.3, Y + 1.2, -9.5, 0.55]]);
  const heat = area.lamp(-6.5, Y + 0.7, -8.6, { color: '#ff8a3c', power: 2, reach: 6, flicker: true, always: true });
  let boiling = 0;
  steam.visible = false;
  const square = (t: number): [number, number] => {
    const s = (t * 4) % 4;
    const k = Math.floor(s);
    const f = s - k;
    return ([[f, 0], [1, f], [1 - f, 1], [0, 1 - f]] as [number, number][])[k];
  };
  const matView = { eye: [-5.2, 1.6, -11.6], look: [-3.4, 0.8, -7.3] } as const;
  area.doing({
    id: 'vietnam/banh',
    label: '설 떡 싸기',
    at: [-3.5, Y, -6.6],
    reach: 2.2,
    places: [
      { at: [-3.86, Y + 0.07, -7.48], heading: Math.PI, clip: 'sit' },
      { at: [-3.14, Y + 0.07, -7.48], heading: Math.PI, clip: 'sit' },
    ],
    view: matView,
    line: '설 전날에는 온 식구가 둘러앉아 잎으로 떡을 싸요.',
    steps: [
      { label: '떡 속 고르기', game: mix('떡 속 고르기', '세 가지를 골라요.', [{ name: '찹쌀', color: '#fbf6e8' }, { name: '녹두', color: '#f0d060' }, { name: '돼지고기', color: '#e59a8c' }, { name: '달콤한 팥', color: '#8a3f3a' }, { name: '바나나', color: '#f6e08a' }], 3, '잎 위에 담기'), line: (result) => `${josa(result, '을/를')} 차곡차곡 올렸어요.`, clip: 'reach', wait: 1.8 },
      { label: '네모나게 접고 묶기', game: trace('잎 접고 끈 묶기', '네모를 따라 한 바퀴 그어요.', '다 묶었어요', square, '#4f7d34'), line: '네모난 떡은 땅을 닮은 모양이래요. 두 개나 쌌어요.', clip: 'reach', sound: 'ornament', hearts: true, wait: 2, view: { eye: [-4.5, 1.3, -9.7], look: [-3.45, 0.75, -7.6] }, run: () => (cakes.visible = true) },
      { label: '솥에 넣기', line: '물이 끓는 솥에 살며시 넣었어요. 이제 열두 시간을 기다려요.', clip: 'throw', sound: 'pour', wait: 2.4, view: { still: true, eye: [-3.1, 2.1, -12.2], look: [-5.4, 0.75, -8.3] }, run: () => { cakes.visible = false; boiled.visible = steam.visible = true; boiling = 0.5; } },
      { label: '장작 넣고 불 지키기', game: timing({ title: '불 지키기', guide: '불이 사그라들기 전에 장작을 넣어요.', button: '장작 넣기', rounds: 3, pace: 1.9 }), line: '타닥타닥, 솥 앞에서는 옛날이야기가 끝나지 않아요.', sound: 'sizzle', wait: 3, run: () => (boiling = 1) },
      { label: '첫 떡 나눠 먹기', line: '잎 향이 밴 초록빛 떡이에요. 한 입씩 먹여 줘요.', item: 'bun', clip: 'reach', hearts: true, wait: 2.4, view: matView, run: () => { cakes.visible = true; boiled.visible = false; } },
    ],
    finish: '밤새 지킨 불이 새해 아침까지 따뜻해요.',
    reset: () => {
      boiling = 0;
      cakes.visible = boiled.visible = steam.visible = false;
    },
  });

  // 3. 비단 등과 강물의 등불
  const lotus = new Shape().box([0, 0, 0], [0.34, 0.03, 0.34], '#6b4a32').box([0, 0.03, 0], [0.24, 0.24, 0.24], '#ffffff');
  for (const [x, z, turn] of [[0, 0.17, 0], [0, -0.17, 0], [0.17, 0, 1.571], [-0.17, 0, 1.571]] as const) lotus.box([x, 0.02, z], [0.3, 0.1, 0.02], '#ffd7dc', 'none', turn);
  const lights = Array.from({ length: 72 }, (_, i) => ({ x: -30 + random() * 70, z: 10.6 + random() * 9, speed: 0.16 + random() * 0.14, when: i / 72, phase: random() * 6, color: SILKS[i % SILKS.length] }));
  const candles = new InstancedMesh(lotus.glow(prop, 0.75).geometry, prop, lights.length);
  lights.forEach(({ color }, i) => candles.setColorAt(i, new Color(color).lerp(new Color('#ffffff'), 0.25)));
  candles.frustumCulled = false;
  area.group.add(candles);
  const ours = Object.entries({ '빨간 등': '#ff5a45', '노란 등': '#ffc23c', '분홍 등': '#ff86b4', '파란 등': '#4fb6d8' }).map(([name, color]) => {
    const pair = area.place(undefined, 0, 0, 0);
    const hung = recolor(node(town, 'silk-lantern'), color, 0.8);
    hung.position.add(new Vector3(-13.6, 2.35, 8.7));
    pair.add(hung);
    const float = area.place(recolor(new Mesh(candles.geometry, prop), color, 1), -15, 0, 9.4, 0.4, 1.35);
    pair.visible = float.visible = false;
    return { name, pair, float };
  });
  const post = new Shape().cone([-13.6, -1, 8.6], 0.06, 0.05, 3.55, 7, () => '#6b4e35', 'bark').mesh(prop);
  area.group.add(post);
  let flood = 0.4;
  let flow = 0;
  let floated = -1;
  area.doing({
    id: 'vietnam/lantern',
    label: '강에 등 띄우기',
    at: [-15, Y, 5.6],
    reach: 2.3,
    places: [
      { at: [-15.38, Y - 0.02, 8.1], heading: 0.15 },
      { at: [-14.62, Y - 0.02, 8.1], heading: -0.15 },
    ],
    view: { eye: [-17.4, 1.75, 11.8], look: [-14.5, 1.35, 6.6] },
    line: '보름밤이면 집집이 전깃불을 끄고 비단 등만 켠대요.',
    steps: [
      { label: '등의 색 고르기', game: choose('어떤 등을 켤까요?', [{ name: '빨간 등', note: '행운', color: '#ff5a45' }, { name: '노란 등', note: '넉넉함', color: '#ffc23c' }, { name: '분홍 등', note: '사랑', color: '#ff86b4' }, { name: '파란 등', note: '평화', color: '#4fb6d8' }]), line: (result) => `${josa(result, '을/를')} 켰어요. 비단 너머로 빛이 번져요.`, item: 'candle', clip: 'reach', sound: 'sparkle', wait: 2, run: (result) => ours.forEach(({ name, pair, float }) => { pair.visible = name === result; float.userData.mine = name === result; }) },
      { label: '소원 적기', game: write('등에 적을 소원', '등에 적기'), line: (result) => `“${result}”`, clip: 'reach', wait: 2.2 },
      { label: '강물에 띄우기', line: '손을 놓자 등불이 물결을 타고 천천히 멀어져요.', item: 'none', clip: 'release', sound: 'pour', hearts: true, wait: 4, view: { eye: [-19.6, 1.3, 12.6], look: [-14.6, 0.7, 8.4] }, run: () => { floated = 0; } },
      { label: '등불 따라 바라보기', line: '강을 따라 소원이 수십 개나 떠가요.', wait: 4, view: { eye: [-12.6, 3, 5.4], look: [-20, 0.2, 14.6] }, run: () => (flood = 1) },
    ],
    finish: '우리 등불은 바다까지 갈 거예요.',
    reset: () => {
      flood = 0.4;
      floated = -1;
      ours.forEach(({ pair, float }) => (pair.visible = float.visible = float.userData.mine = false));
    },
  });

  // 4. 노을 다리. 양쪽에서 걸어와 가운데에서 만난다.
  let apart = 4.1;
  let goal = 4.1;
  let side = 0;
  const [startA, startB] = [onBridge(-1, 4.1), onBridge(1, 4.1)];
  area.doing({
    id: 'vietnam/kissbridge',
    label: '양쪽에서 걸어와 만나기',
    at: [bx - 1.7, 2.37, bz],
    reach: 3.4,
    places: [
      { at: startA, heading: 0 },
      { at: startB, heading: Math.PI },
    ],
    view: { eye: [-24.6, 3.4, 13], look: [-37, 2.35, 14.5] },
    line: '두 팔처럼 뻗은 다리예요. 가운데가 한 뼘쯤 떨어져 있어요.',
    steps: [
      { label: '서로에게 걸어가기', line: '한 걸음씩, 노을 쪽으로 가까워져요.', wait: 4.6, run: () => (goal = 0.62) },
      { label: '손끝 맞대기', line: '다리는 닿지 않았는데 손끝이 먼저 닿았어요.', clip: 'reach', hearts: true, sound: 'sparkle', wait: 2.6, view: { eye: [-32.6, 3.5, 15.6], look: [-38.2, 3.3, 14.35] } },
      { label: '셋에 맞춰 다가서기', game: timing({ title: '한 걸음 다가서기', guide: '둘이 숨을 맞춰 하나, 둘, 셋.', button: '지금!', rounds: 3, pace: 1.6 }), line: '틈이 사라졌어요. 이제 마음이 닿는 거리예요.', clip: 'heart-left', hearts: true, sound: 'ornament', wait: 3, run: () => (goal = 0.36) },
      { label: '지는 해 바라보기', line: '하루의 마지막 빛이 두 사람 사이로 내려가요.', wait: 4, hearts: true, view: { eye: [-30.8, 3.2, 12.2], look: [-44, 3.2, 17.4] } },
    ],
    finish: '언제나 여기에서 만나요.',
    update: (dt) => {
      const { motion, partner, companion } = stage;
      const real = partner?.real ? partner.position : null;
      if (side === 0) side = motion.position.z < area.at(0, 0, bz).z ? -1 : 1;
      // 늦게 온 사람은 상대의 맞은편에 선다.
      if (real && Math.hypot(real.x - motion.position.x, real.z - motion.position.z) < 0.3) side = -side;
      const step = Math.sign(goal - apart) * Math.min(Math.abs(goal - apart), dt * 0.85);
      apart += step;
      const spot = (at: number) => area.at(...onBridge(at, apart));
      const clip: ClipName = Math.abs(goal - apart) > 0.02 ? 'walk' : 'idle';
      motion.position.lerp(spot(side), 1 - Math.exp(-8 * dt));
      motion.heading = side < 0 ? 0 : Math.PI;
      if (stage.held !== clip) stage.hold(clip);
      companion?.strike({ at: spot(-side).toArray(), heading: side < 0 ? Math.PI : 0, clip });
    },
    reset: () => {
      apart = goal = 4.1;
      side = 0;
    },
  });

  // 5. 꽃나무 언덕
  const top = ground(-27, -21.4);
  area.doing({
    id: 'vietnam/cherry',
    label: '분홍 꽃나무 아래 서기',
    at: [-27, top, -21.4],
    reach: 2.8,
    places: [
      { at: [-27.4, ground(-27.4, -21.6), -21.6], heading: 0.3 },
      { at: [-26.6, ground(-26.6, -21.6), -21.6], heading: 0 },
    ],
    view: { eye: [-24.6, top + 1.5, -17.4], look: [-27.3, top + 1.75, -22.4] },
    line: '서늘한 고원에는 한겨울에 벚꽃이 피어요.',
    steps: [
      { label: '꽃비 맞기', line: '바람이 불자 꽃잎이 한꺼번에 쏟아져요.', sound: 'whoosh', wait: 3, view: { eye: [-26.4, top + 0.75, -18.3], look: [-27, top + 2.6, -22.4] }, run: () => (petals.level = 1) },
      { label: '떨어지는 꽃잎 잡기', game: timing({ title: '꽃잎 잡기', guide: '손바닥에 내려앉는 순간 눌러요.', button: '잡기', rounds: 3, pace: 1.4 }), line: (result) => `꽃잎 ${result.split('/')[0]}장을 잡았어요. 땅에 닿기 전에 잡으면 소원이 이루어진대요.`, clip: 'reach', sound: 'sparkle', hearts: true, wait: 2 },
      { label: '머리에 꽃 꽂아 주기', line: '분홍색이 아주 잘 어울려요.', item: 'flower', clip: 'heart-left', hearts: true, wait: 2.6, view: { eye: [-27.9, top + 1.45, -18.7], look: [-26.9, top + 1.15, -21.8] } },
      { label: '강 마을 내려다보기', line: '노란 지붕과 등불, 강 끝의 다리까지 한눈에 보여요.', item: 'none', wait: 4, view: { eye: [-29.4, top + 2.7, -25.4], look: [-22, 1.6, -2] } },
    ],
    finish: '꽃잎 한 장은 지갑에 넣어 갈래요.',
    reset: () => (petals.level = 0.05),
  });

  // 6. 야자수 해변
  const sketch = area.canvas(2.3, 2.3, (context, w, h) => {
    context.lineCap = context.lineJoin = 'round';
    for (const [color, width, shift] of [['rgba(255, 240, 205, 0.9)', 0.075, 0.008], ['rgba(120, 88, 50, 0.95)', 0.05, 0]] as const) {
      context.strokeStyle = color;
      context.lineWidth = w * width;
      context.beginPath();
      for (let k = 0; k <= 60; k++) {
        const [x, y] = heart(k / 60);
        context.lineTo((0.14 + x * 0.72 + shift) * w, (0.14 + y * 0.72 + shift) * h);
      }
      context.stroke();
    }
  }, { clear: true }).mesh;
  sketch.rotation.set(-Math.PI / 2, 0, Math.PI / 2);
  sketch.position.set(-49.7, ground(-49.7, 32) + 0.05, 32);
  sketch.visible = false;
  area.group.add(sketch);
  area.doing({
    id: 'vietnam/beach',
    label: '파라솔 아래 앉기',
    at: [-48.2, Y, 32],
    reach: 2.4,
    places: [
      { at: [-47.02, Y + 0.39, 32.62], heading: -Math.PI / 2, clip: 'sit' },
      { at: [-47.02, Y + 0.39, 31.38], heading: -Math.PI / 2, clip: 'sit' },
    ],
    view: { eye: [-51.4, 1.55, 30], look: [-46.8, 1.2, 32.3] },
    line: '한겨울인데 모래가 따뜻해요.',
    steps: [
      { label: '코코넛 물 마시기', line: '시원하고 살짝 달아요. 섬에서는 물 대신 마신대요.', item: 'cup', clip: 'reach', wait: 2 },
      { label: '모래에 하트 그리기', game: trace('모래에 그리기', '손가락으로 하트를 따라 그어요.', '다 그렸어요', heart, '#b98a4f'), line: '파도가 오기 전에 완성했어요.', item: 'none', clip: 'reach', hearts: true, sound: 'sparkle', wait: 3, view: { eye: [-53.6, 2.9, 34.6], look: [-48.4, 0.7, 31.9] }, run: () => (sketch.visible = true) },
      { label: '파도 소리 듣기', line: '쏴아, 하고 왔다가 사르르 돌아가요.', wait: 4, view: { eye: [-44.2, 1.9, 29.4], look: [-54, 0.9, 34] } },
      { label: '새해의 바다 바라보기', line: '올해는 이만큼 느긋하게 지내기로 해요.', hearts: true, wait: 4, view: { eye: [-42.4, 1.75, 31.4], look: [-56, 1.7, 33.2] } },
    ],
    finish: '발가락 사이의 모래까지 여행의 기억이에요.',
    reset: () => (sketch.visible = false),
  });

  const matrix = new Matrix4();
  const turn = new Quaternion();
  const size = new Vector3();
  const at = new Vector3();
  area.onUpdate((dt, time) => {
    // 나룻배
    const a = time * 0.045 + 1.9;
    ferry.position.set(11 + 34 * Math.cos(a), 0.03 * Math.sin(time * 1.1), 14.4 + 2.9 * Math.sin(a));
    ferry.rotation.set(0, Math.atan2(-34 * Math.sin(a), 2.9 * Math.cos(a)), 0.02 * Math.sin(time * 0.9));
    moored.position.y = 0.025 * Math.sin(time * 1.2);
    // 강물에 떠가는 등불
    flow += (flood - flow) * (1 - Math.exp(-0.8 * dt));
    lights.forEach((light, i) => {
      light.x -= light.speed * dt;
      if (light.x < -31) light.x += 72;
      const shown = smoothstep(light.when, light.when + 0.06, flow) * smoothstep(-31, -28, light.x) * smoothstep(41, 38, light.x);
      size.setScalar(Math.max(0.001, shown));
      matrix.compose(at.set(light.x, 0.02 + 0.025 * Math.sin(time * 1.3 + light.phase), light.z + 0.3 * Math.sin(time * 0.13 + light.phase)), turn.setFromAxisAngle(UP, light.phase + time * 0.1), size);
      candles.setMatrixAt(i, matrix);
    });
    candles.instanceMatrix.needsUpdate = true;
    if (floated >= 0) floated += dt;
    for (const { float } of ours) {
      float.visible = floated >= 0 && float.userData.mine === true;
      if (float.visible) float.position.set(-15 - floated * 0.28, 0.03 + 0.02 * Math.sin(time * 1.4), 9.3 + 2.4 * (1 - Math.exp(-floated * 0.16)));
    }
    // 솥의 불
    const blaze = 0.34 + 0.34 * boiling;
    fire.scale.setScalar(fire.scale.x + (blaze - fire.scale.x) * (1 - Math.exp(-2 * dt)));
    heat.power += (2 + 6 * boiling - heat.power) * (1 - Math.exp(-2 * dt));
  });
};

const UP = new Vector3(0, 1, 0);

/** 색이 저마다 다른 등을 한 번에 그리고, 매단 자리를 중심으로 흔든다. */
function swinging(area: Area, node: Object3D, spots: { at: Vector3; color: string }[]): (time: number) => void {
  node.updateWorldMatrix(true, true);
  const made: { mesh: InstancedMesh; base: Matrix4 }[] = [];
  node.traverse((child) => {
    if (!(child instanceof Mesh)) return;
    const mesh = new InstancedMesh(child.geometry, child.material, spots.length);
    spots.forEach(({ color }, i) => mesh.setColorAt(i, new Color(color)));
    mesh.frustumCulled = false;
    area.group.add(mesh);
    made.push({ mesh, base: child.matrixWorld.clone() });
  });
  const matrix = new Matrix4();
  const lean = new Matrix4();
  return (time) => {
    for (const { mesh, base } of made) {
      spots.forEach(({ at }, i) => {
        const swing = 0.09 * Math.sin(time * 1.1 + at.x * 0.35 + at.z * 0.5) + 0.04 * Math.sin(time * 2.3 + i);
        matrix.makeRotationX(swing * 0.6).premultiply(lean.makeRotationZ(swing)).setPosition(at).multiply(base);
        mesh.setMatrixAt(i, matrix);
      });
      mesh.instanceMatrix.needsUpdate = true;
    }
  };
}

/** 같은 모양을 색만 바꿔 여러 곳에 놓는다. */
function scatter(area: Area, node: Mesh, spots: { at: [number, number, number]; color: string }[]): void {
  const mesh = new InstancedMesh(node.geometry, node.material, spots.length);
  const matrix = new Matrix4();
  spots.forEach(({ at: [x, y, z], color }, i) => {
    const size = 0.85 + 0.35 * Math.abs(Math.sin(i * 7.3));
    matrix.makeRotationY(i * 1.7).scale(new Vector3(size, size, size)).setPosition(x, y, z);
    mesh.setMatrixAt(i, matrix);
    mesh.setColorAt(i, new Color(color));
  });
  mesh.receiveShadow = true;
  mesh.computeBoundingSphere();
  area.group.add(mesh);
}

/** 멀리 있는 나무. 가까이에서 볼 일이 없어서 모양이 단순하다. */
function farTree(material: MeshStandardMaterial, colors: string[], trunk: string): Mesh {
  const shape = new Shape().cone([0, 0, 0], 0.22, 0.14, 2.2, 5, () => trunk, 'bark');
  for (const [x, y, z, r] of [[0, 3.7, 0, 1.25], [0.95, 3.1, 0.3, 1], [-0.7, 3.2, 0.7, 1.05], [-0.2, 3, -0.95, 1]]) shape.ball([x, y, z], r, 0.8, (_, i) => colors[i % colors.length], 'grass', 4, 6);
  return shape.mesh(material);
}

/** 멀찍이 있는 사람들의 그림자를 그리지 않는다. */
function shadeless(group: Group): Group {
  for (const child of group.children) child.castShadow = false;
  return group;
}
