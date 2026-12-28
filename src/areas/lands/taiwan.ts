import { AdditiveBlending, BufferAttribute, BufferGeometry, Color, DoubleSide, Group, InstancedMesh, Matrix4, Mesh, Points, Quaternion, ShaderMaterial, Vector3, type Material, type MeshStandardMaterial, type Object3D } from 'three';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { air, outputChunk } from '../../world/air';
import { fbm, seeded, smoothstep } from '../../world/noise';
import type { Area, Point } from '../area';
import { crowd, firework, gateway, glimmer, recolor } from '../decor';
import { bush, roundTree, Shape } from '../plants';

const Y = 0.4;
/** 비탈 골목의 층계참 셋과 맨 위 전망 마당. [서쪽 끝, 동쪽 끝, 높이] */
const flights = [[-22, -15.6, 1.9], [-30, -23.6, 3.4], [-38, -31.6, 4.9], [-56, -39.6, 6.4]] as const;
const TOP = 6.4;
const tower = { x: 6, z: -104 };

/** eye에서 target 쪽을 본다. 바라보는 점을 가까이 두어야 세로 화면에서 카메라가 멀리 물러나지 않는다. */
export function aim(eye: Point, target: Point, far = 5): { eye: Point; look: Point } {
  const way = new Vector3(...target).sub(new Vector3(...eye)).setLength(far);
  return { eye, look: [eye[0] + way.x, eye[1] + way.y, eye[2] + way.z] };
}

/** 야시장에서 커다란 양 등불을 지나 항구로 이어지는 밤의 도시. 서쪽 비탈 골목 위에서 물 건너의 탑이 보인다. */
export default async (area: Area): Promise<void> => {
  const [nodes, tracks] = await Promise.all([area.model('taiwan'), area.model('train')]);
  const node = (name: string) => nodes.get(name) as Object3D;
  const { prop } = area.stage.world.materials;
  const { sound, world } = area.stage;
  const { choose, claw, draw, mix, quiz, timing, write } = games(sound);
  const random = seeded(22);

  area.hour = 19 * 60 + 20;
  area.arrive = [0, 33, Math.PI];
  area.walk = [[-13, 13, -23.7, 38], [-14, 45, -23.7, -12.4], [12, 45, 5.3, 14.7], [38.5, 45, -13, 6], [-39.8, -12, 1.5, 6.5], [-55.4, -39, -11.3, 5.9]];
  area.waves = 0.3;
  area.flight = { from: [150, 66, -150], to: [-120, 30, -60], eye: [2, 4.6, 40] };
  area.sail = { from: [190, 0, -62], to: [34, 0, -46], eye: [14, 4.6, -15] };

  // 땅. 남쪽은 시장 거리, 서쪽은 비탈 골목, 가운데로 항구의 물길이 지나고 건너편에 탑이 있다.
  const height = (x: number, z: number) => {
    const rough = fbm(x / 26, z / 26, 3);
    const south = smoothstep(46, 92, z) * (9 + 12 * rough);
    const east = smoothstep(47, 80, x) * smoothstep(-20, -2, z) * (8 + 13 * rough);
    const slope = Math.max(0, Math.min(6.9, 0.1875 * (-19 - x)));
    const west = slope + smoothstep(57, 88, -x) * (8 + 12 * rough);
    const near = Y + Math.max(south, east, west);
    const beyond = Y + smoothstep(-108, -128, z) * (9 + 15 * rough) + smoothstep(78, 104, Math.abs(x)) * 7 * rough;
    const shore = smoothstep(-24, -28, z);
    const coast = smoothstep(-84, -88, z);
    return near * (1 - shore) + (beyond + 4) * coast - 4 * shore;
  };
  const paved = (x: number, z: number) => (Math.abs(x) < 13.5 && z > -26 && z < 41) || (x > -16 && x < 47 && z < -11) || (x > 38 && x < 47 && z < 15) || (x > 12 && x < 48 && z > 4 && z < 16) || (x < -14 && x > -40 && z > 0 && z < 8) || (x < -38 && x > -57 && z > -13 && z < 8);
  area.ground({
    width: 220,
    depth: 268,
    sea: true,
    height,
    paint: (x, z, y) => {
      if (y < 0.05) return { color: '#4d5557', layer: 'stone' };
      if (z < -80) return { color: z > -92 ? '#8b867e' : '#4e5f45', layer: z > -92 ? 'concrete' : 'grass' };
      if (Math.hypot(x, z + 2) < 11.5) return { color: Math.hypot(x, z + 2) > 9.4 ? '#a5584a' : '#b0a596', layer: 'stone' };
      if (x > 14 && Math.abs(z - 10) < 2.2 && x < 47) return { color: '#7d766c', layer: 'rock' };
      if (paved(x, z)) return { color: '#988f84', layer: 'stone' };
      return { color: fbm(x / 13, z / 13, 2) > 0.5 ? '#566a43' : '#48603f', layer: 'grass' };
    },
  });

  // 비탈 골목의 석축과 계단, 항구의 돌벽
  const stone = new Shape();
  const slab = (x0: number, x1: number, z0: number, z1: number, top: number, color: string) => {
    stone.box([(x0 + x1) / 2, -1, (z0 + z1) / 2], [x1 - x0, top + 1, z1 - z0], color, 'stone');
    stone.box([(x0 + x1) / 2, top - 0.16, (z0 + z1) / 2], [x1 - x0 + 0.16, 0.17, z1 - z0 + 0.16], '#a89d8f', 'stone');
  };
  flights.forEach(([x0, x1, top], k) => {
    const last = k === flights.length - 1;
    const [north, south] = last ? [-12, 13.6] : [-4, 12];
    slab(x0, x1, last ? north : 1.6, last ? south : 6.4, top, k % 2 ? '#857b70' : '#7c7268');
    slab(last ? x1 : x0, x1 + 1.6, north, 1.6, top + 0.004, '#776d64');
    slab(last ? x1 : x0, x1 + 1.6, 6.4, south, top + 0.004, '#776d64');
    area.deck((x0 + x1) / 2, last ? 0.8 : 4, (x1 - x0) / 2, last ? 12.8 : 2.6, top);
    const base = k === 0 ? Y : flights[k - 1][2];
    const rise = (top - base) / 8;
    for (let i = 0; i < 8; i++) stone.box([x1 + 1.5 - i * 0.2, base - 0.3, 4], [0.22, 0.3 + rise * (i + 1), 4.8], i % 2 ? '#9b9184' : '#8f8579', 'stone');
    area.deck(x1 + 0.8, 4, 2.6, 0.82, base, top - base, -Math.PI / 2);
    for (const z of [-1.3, 9.3]) if (last) area.box(x1 + 0.8, z, 0.8, z < 0 ? 2.9 : 3); else area.box((x0 + x1 + 1.6) / 2, z, (x1 + 1.6 - x0) / 2, 2.8);
  });
  for (let k = 0; k < 40; k++) stone.box([-31 + k * 2.1, -2, -24.7], [2.06, 2.5 + Y, 0.9], k % 3 ? '#88827a' : '#79736b', 'stone');
  for (let k = 0; k < 54; k++) stone.box([-107 + k * 4, -2, -84.6], [3.96, 2.4 + Y, 1], k % 3 ? '#6f6b66' : '#64605c', 'stone');
  // 굴로 이어지는 옛 철길의 끝
  for (const z of [6.2, 13.8]) stone.box([46.4, 0, z], [1.8, 6.4, 2.6], '#7f766c', 'stone');
  stone.box([46.4, 5, 10], [1.8, 1.9, 10.2], '#8b8175', 'stone').box([46.9, 0, 10], [0.8, 5.2, 5.2], '#0c0d12');
  for (const z of [0.4, 19.6]) stone.box([47.2, 0, z], [1.4, 5, 9.4], '#756c62', 'stone');
  area.box(46.4, 10, 0.9, 5.2);
  const base = stone.mesh(prop);
  base.castShadow = base.receiveShadow = true;
  area.group.add(base);

  // 난간: 항구의 물가와 언덕 위 전망 마당
  const iron = new Shape();
  const fence = (x0: number, x1: number, z: number, y: number) => {
    for (let x = x0; x <= x1 + 0.01; x += 1.5) iron.cone([x, y, z], 0.05, 0.045, 0.92, 6, () => '#33443f', 'metal');
    for (const h of [0.5, 0.88]) iron.box([(x0 + x1) / 2, y + h, z], [x1 - x0, 0.06, 0.06], '#3d514a', 'metal');
  };
  fence(-15, 46.5, -24.3, Y);
  fence(-55.6, -39.8, -11.8, TOP);
  for (let z = -11.8; z < 13; z += 1.55) iron.cone([-55.8, TOP, z], 0.05, 0.045, 0.92, 6, () => '#33443f', 'metal');
  iron.box([-55.8, TOP + 0.88, 0.7], [0.06, 0.06, 25], '#3d514a', 'metal');
  area.box(-39.2, -6.8, 0.5, 5.2);
  area.box(-39.2, 10.2, 0.5, 3.6);

  // 물 건너의 탑과 도시
  const spire = new Group();
  spire.add(node('tier-tower'));
  area.put(spire, tower.x, Y, tower.z, -0.12);
  const blocks = new Shape();
  const panes = new Shape();
  const glints: Glint[] = [
    { x: tower.x, z: tower.z + 5, width: 13, low: 0, high: 58, color: '#d9b06a', rows: 4.55 },
    { x: tower.x, z: tower.z + 5, width: 60, low: 6, high: 95, color: '#ffb35c', slot: 1 },
  ];
  for (let k = 0; k < 42; k++) {
    const x = -100 + k * 4.9 + random() * 2;
    if (Math.abs(x - tower.x) < 12) continue;
    const row = k % 3;
    const w = 4.6 + random() * 3;
    const tall = 5 + random() * 8 + row * 5 * random() + (Math.abs(x - tower.x) < 40 ? 4 : 0);
    const z = -93 - row * 7 - random() * 3;
    blocks.box([x, 0, z], [w, tall + Y, w * 0.8], ['#3f4a58', '#4c4852', '#3a4650', '#55504c'][k % 4], 'concrete');
    const warm = ['#ffd596', '#ffe7bf', '#ffc27a', '#cfe4ff'][Math.floor(random() * 4)];
    for (let r = 0; r * 2.1 + 2.4 < tall; r++) for (const c of [-1, 0, 1]) if (random() < 0.62) panes.box([x + c * w * 0.3, Y + 1 + r * 2.1, z + w * 0.4 + 0.02], [w * 0.2, 1.05, 0.1], warm);
    if (row < 2) glints.push({ x, z: z + w * 0.4, width: w, low: 0, high: tall, color: warm, rows: 2.1, dim: 0.42 });
  }
  area.group.add(blocks.mesh(prop), panes.glow(prop, 0.16));
  const water = mirror(area, glints);
  const tiers = jets(area, [tower.x, Y, tower.z], Array.from({ length: 8 }, (_, i) => ({ y: 14.8 + i * 4.55, r: 4.7 })));

  // 집들. 색을 바꾼 세 가지를 섞는다.
  const homes: [number, number, number, number][] = [];
  for (const [k, [x0, x1, top]] of flights.slice(0, 3).entries()) {
    homes.push([(x0 + x1 + 1.6) / 2, top, -1.25, 0], [(x0 + x1 + 1.6) / 2 + (k - 1) * 0.3, top, 9.25, Math.PI]);
  }
  homes.push([-44.2, TOP, 10, Math.PI], [-50.6, TOP, 10, Math.PI]);
  for (const x of [18, 24, 30, 36]) homes.push([x, Y, 2.6, 0], [x, Y, 17.4, Math.PI]);
  for (const z of [18, 24, 30]) homes.push([-14.6, Y, z, Math.PI / 2], [14.6, Y, z, -Math.PI / 2]);
  const tints = ['#ffffff', '#ffe2b4', '#c9e0d6'];
  tints.forEach((tint, k) => {
    const rows = area.many(recolor(node('lane-house'), tint, 1), homes.filter((_, i) => (i * 2 + (i >> 1)) % 3 === k), true);
    rows.traverse((child) => (child.castShadow = false));
  });
  for (const [x, , z, turn] of homes) if (x > -40) area.box(x, z, 2.65, 2.6, turn);
  area.box(-47.4, 10, 6.6, 2.8);
  const boards: [string, number][] = [['찻집', 1], ['등 가게', 0], ['우육면', 3], ['산나물 떡', 2], ['땅콩엿', 5], ['언덕 찻집', 6], ['옛 사진관', 8], ['천등 만드는 집', 10], ['파인애플 과자', 11], ['국숫집', 16], ['과일 가게', 19]];
  for (const [name, i] of boards) {
    const [x, y, z, turn] = homes[i];
    const board = area.sign(name, { width: 1.96, height: 0.32, back: '#7a2a20', color: '#ffe6b0', size: 0.7, glow: true });
    board.position.set(x + Math.sin(turn) * 1.9, y + 2.77, z + Math.cos(turn) * 1.9);
    board.rotation.y = turn;
    area.group.add(board);
  }

  ['찻\n집', '국\n수', '등\n불', '여\n관'].forEach((text, k) => {
    const board = area.sign(text, { width: 0.66, height: 1.6, back: '#a32a1e', color: '#ffe3a8', size: 0.62, glow: true });
    const spots = homes.flatMap(([x, y, z, turn], i): [number, number, number, number][] => {
      if (i % 4 !== k) return [];
      return [-1, 1].map((way) => {
        const [dx, dz] = [-2.62 + way * 0.1, 2.2];
        return [x + dx * Math.cos(turn) + dz * Math.sin(turn), y + 4.02, z - dx * Math.sin(turn) + dz * Math.cos(turn), turn + (way * Math.PI) / 2];
      });
    });
    area.many(board, spots, false);
  });

  // 야시장
  const stalls: [number, number, number, number][] = [];
  for (const z of [16.4, 20.6, 28.8]) stalls.push([-5.4, Y, z, Math.PI / 2]);
  for (const z of [16.4, 20.6, 24.8, 29]) stalls.push([5.4, Y, z, -Math.PI / 2]);
  stalls.push([-10.6, Y, 8.4, 2.35], [10.4, Y, -9.6, -0.75]);
  area.many(node('night-stall'), stalls).traverse((child) => (child.castShadow = false));
  ['굴전', '숯불 꼬치', '밀크티', '후추 화덕빵', '파 전병', '땅콩 얼음말이', '망고 빙수', '두부 튀김', '고구마 경단'].forEach((name, i) => {
    const [x, y, z, turn] = stalls[i];
    const board = area.sign(name, { width: 1.84, height: 0.3, back: '#fff1d6', color: '#b3301f', size: 0.78, glow: true });
    board.position.set(x + Math.sin(turn) * 0.7, y + 2.45, z + Math.cos(turn) * 0.7);
    board.rotation.y = turn;
    area.group.add(board);
    area.box(x, z, 1.6, 0.85, turn);
  });
  // 인형 뽑기 기계
  const toys = new Shape();
  const lights = new Shape();
  for (const [k, z] of [24, 25.6].entries()) {
    toys.box([-5.5, Y, z], [1.2, 0.85, 1.3], k ? '#d95f8a' : '#3f8fc4').box([-5.5, Y + 2, z], [1.2, 0.34, 1.3], k ? '#d95f8a' : '#3f8fc4').box([-6.06, Y + 0.85, z], [0.08, 1.2, 1.3], '#f6ead6');
    for (const s of [-0.6, 0.6]) toys.box([-4.94, Y + 0.85, z + s], [0.08, 1.2, 0.08], '#eeeeee').box([-6, Y + 0.85, z + s], [0.08, 1.2, 0.08], '#eeeeee');
    for (let i = 0; i < 9; i++) toys.ball([-5.78 + (i % 3) * 0.26, Y + 0.98 + (i > 5 ? 0.12 : 0), z - 0.36 + Math.floor(i / 3) * 0.34], 0.15, 0.95, () => ['#fbf3e6', '#f6c1cf', '#ffd97a', '#a9d6ee', '#bfe0a8'][(i + k * 2) % 5], 'fabric', 4, 8, 0);
    toys.cone([-5.5, Y + 1.72, z], 0.02, 0.02, 0.3, 5, () => '#b9c0c8', 'metal').box([-4.84, Y + 0.72, z], [0.2, 0.08, 0.7], '#f4f0e6');
    lights.box([-5.5, Y + 1.97, z], [1.1, 0.04, 1.2], '#fff2cf').box([-4.89, Y + 2.05, z], [0.05, 0.22, 1.1], k ? '#ffd0e2' : '#cdeaff');
  }
  area.box(-5.5, 24.8, 0.75, 1.6);
  const amber = new Shape();
  flights.forEach(([, x1, top], k) => {
    const from = k === 0 ? Y : flights[k - 1][2];
    for (const z of [1.85, 6.15]) for (const [x, y] of [[x1 + 1.75, from], [x1 + 0.7, (from + top) / 2 + 0.1], [x1 - 0.25, top]]) amber.box([x, y, z], [0.17, 0.24, 0.17], '#ff9d45').box([x, y + 0.24, z], [0.23, 0.05, 0.23], '#6b3d22');
  });
  // 둥근 상과 붉은 의자
  for (const [x, z] of [[-9.4, 14], [-9.2, 26.4], [9.4, 18.6], [9.6, 27]] as const) {
    toys.cone([x, Y, z], 0.2, 0.07, 0.7, 8, () => '#8e959b', 'metal').cone([x, Y + 0.7, z], 0.52, 0.52, 0.05, 14, () => '#c9ced2', 'metal');
    for (const a of [0.4, 1.97, 3.54, 5.1]) toys.cone([x + Math.cos(a) * 0.92, Y, z + Math.sin(a) * 0.92], 0.2, 0.14, 0.42, 8, () => '#cf3b2c', 'none').cone([x + Math.cos(a) * 0.92, Y + 0.41, z + Math.sin(a) * 0.92], 0.16, 0.15, 0.03, 8, () => '#e04a38', 'none');
    toys.cone([x - 0.15, Y + 0.75, z + 0.1], 0.07, 0.12, 0.08, 9, () => '#f5efe2', 'none').cone([x + 0.2, Y + 0.75, z - 0.12], 0.05, 0.06, 0.12, 8, () => '#c98d5a', 'none');
    area.post(x, z, 0.95);
  }
  const things = toys.mesh(prop);
  things.castShadow = things.receiveShadow = true;
  area.group.add(things, lights.glow(prop, 0.35));

  // 붉은 등. 바람에 조금씩 흔들린다.
  const reds: Point[] = [[-5, Y + 3.9, 40.6], [5, Y + 3.9, 40.6]];
  const hues: Point[] = [];
  const pole = (x: number, y: number, z: number, h: number) => iron.cone([x, y, z], 0.07, 0.05, h, 7, () => '#5a3a2b', 'wood');
  for (const side of [-1, 1]) {
    for (const z of [14.4, 22.8, 31.4]) pole(side * 3.5, Y, z, 4.2);
    iron.box([side * 3.5, Y + 4.12, 22.9], [0.04, 0.04, 17], '#2f2a2a');
    for (let k = 0; k < 11; k++) reds.push([side * 3.5, Y + 4.1, 14.8 + k * 1.62]);
  }
  for (let k = 0; k < 13; k++) {
    const x = -14.9 - k * 1.9;
    const [, , level] = flights.find(([x0, x1]) => x > x0 && x < x1 + 1.6) ?? flights[3];
    iron.box([x, level + 3.52, 4], [0.03, 0.03, 6.4], '#2f2a2a');
    for (const z of [2.2, 4 + 0.5 * Math.sin(k * 2), 5.8]) reds.push([x, level + 3.5, z]);
  }
  for (const z of [6.4, 13.6]) for (let k = 0; k < 9; k++) reds.push([16.6 + k * 2.7, Y + 4.4, z]);
  for (let k = 0; k < 9; k++) iron.box([16.6 + k * 2.7, Y + 4.42, 10], [0.03, 0.03, 8.4], '#2f2a2a');
  for (let x = -54; x < -40; x += 2) reds.push([x, TOP + 3.6, 6.6]);
  iron.box([-47, TOP + 3.62, 6.6], [16, 0.03, 0.03], '#2f2a2a');
  // 항구의 등불 길. 색색의 등이 두 줄로 이어진다.
  for (let k = 0; k < 12; k++) {
    const x = -11 + k * 4.9;
    for (const z of [-23.5, -14.2]) pole(x, Y, z, 3.9);
    iron.box([x, Y + 3.86, -18.85], [0.05, 0.05, 9.6], '#4a3328', 'wood');
    for (const z of [-22.6, -20.1, -17.6, -15.1]) hues.push([x, Y + 3.84, z]);
    for (const z of [-23.5, -14.2]) area.post(x, z, 0.14);
  }
  for (const side of [-3.5, 3.5]) for (const z of [14.4, 22.8, 31.4]) area.post(side, z, 0.14);
  const rails = iron.mesh(prop);
  rails.castShadow = true;
  area.group.add(rails);
  const swing = [hang(area, paperLantern(prop, '#e8412c', 0.2), reds), hang(area, paperLantern(prop, '#ffffff', 0.17), hues)];
  const palette = ['#ff6a4d', '#ffb84a', '#ff8fb0', '#7fd0ff', '#a6e07a', '#c79bff'].map((hex) => new Color(hex));
  const tint = new Color();
  let wave = 99;
  const paintPath = () => {
    hues.forEach((_, i) => {
      const at = Math.floor(i / 4) * 0.42 + (i % 4) * 0.08;
      const on = Math.max(0.05, Math.min(1, (wave - at) * 2.4));
      swing[1].setColorAt(i, tint.copy(palette[(i * 5 + (i >> 2)) % 6]).multiplyScalar(on + 0.7 * Math.exp(-(((wave - at - 0.5) / 0.4) ** 2))));
    });
    if (swing[1].instanceColor) swing[1].instanceColor.needsUpdate = true;
  };
  paintPath();

  // 물 위의 연꽃 등과 지나가는 유람선
  const lotus = new Shape();
  for (let k = 0; k < 8; k++) {
    const a = (k / 8) * Math.PI * 2;
    lotus.cone([Math.cos(a) * 0.2, 0.02, Math.sin(a) * 0.2], 0.12, 0.01, 0.26, 5, (up) => (up > 0.5 ? '#ffc2d6' : '#f2709c'), 'none');
  }
  lotus.cone([0, 0.02, 0], 0.09, 0.05, 0.2, 7, () => '#ffe9b0', 'none');
  const drift: [number, number, number, number, number][] = [];
  for (let k = 0; k < 34; k++) drift.push([-14 + random() * 62, 0, -27.5 - random() ** 1.6 * 24, random() * 6, 1.1 + random() * 0.8]);
  const lotuses = area.many(lotus.glow(prop, 0.24), drift, false);
  const ours = area.place(lotuses.children[0] ? lotus.glow(prop, 0.4) : undefined, 15.6, 0, -25.6, 0, 1.3);
  ours.visible = false;
  let sent = -1;
  const boat = cruiser(prop);
  area.group.add(boat);

  // 옛 철길
  area.many(tracks.get('rail'), Array.from({ length: 8 }, (_, k): [number, number, number, number] => [17 + k * 4, Y, 10, Math.PI / 2]), false);

  // 커다란 양 등불
  const stage = area.place(recolor(node('goat-lantern'), '#ffeedd', 0.3), 0, Y, -2, 0, 1.95);
  area.post(0, -2, 4.4);
  const sparkle = glimmer(area, [0, 4, -2], 5.6, 70, ['#ffd58a', '#ff9fc0', '#fff0c8'], 0.2);
  void sparkle;
  const beams = [[-3.6, 3.4], [3.6, 3.4], [-4.6, -5.6], [4.6, -5.6]].map(([x, z]) => area.lamp(x, 2.6, z, { power: 13, reach: 11, color: '#ffb46a' }));
  let turning = 0.12;
  let spin = 0;
  const looks: Record<string, string> = { '금빛 등': '#ffa42a', '분홍 등': '#ff4d92', '푸른 등': '#3a8bff' };

  // 나무와 덤불
  const greens: [number, number, number, number, number][] = [];
  const level = (x: number, z: number) => height(x, z) - 0.1;
  for (let k = 0; k < 150 && greens.length < 62; k++) {
    const x = -96 + random() * 192;
    const z = -20 + random() * 96;
    const inside = (Math.abs(x) < 19 && z < 42) || (x > 10 && x < 50 && z < 22) || (x < -10 && x > -60 && z > -14 && z < 16) || (x > -18 && z < -8);
    if (inside || height(x, z) < 0.3) continue;
    greens.push([x, level(x, z), z, random() * 6, 0.9 + random() * 0.8]);
  }
  for (let k = 0; k < 16; k++) greens.push([-96 + k * 13, level(-96 + k * 13, -118), -116 - random() * 6, k, 1.3 + random() * 0.6]);
  for (const [x, z, s] of [[-11.4, 11.6, 0.8], [11.6, 2.4, 0.75], [-11, -10, 0.8], [40.5, 2.6, 0.8], [41, 18, 0.9], [-9.6, 36, 0.8], [11.5, 35.4, 0.9]] as const) {
    greens.push([x, Y, z, x, s]);
    area.post(x, z, 0.32);
  }
  const close = ([x, , z]: readonly number[]) => x > -62 && x < 52 && z > -24 && z < 48;
  area.many(roundTree(prop, ['#4d6a3f', '#5a7747', '#435e39']), greens.filter(close), false);
  const small = new Shape().cone([0, 0, 0], 0.2, 0.11, 2.4, 5, () => '#6b4d3a', 'bark');
  for (const [x, y, z, size] of [[0, 3.6, 0, 1.5], [0.9, 2.9, 0.4, 1.1], [-0.8, 3, -0.5, 1.15]]) small.ball([x, y, z], size, 0.8, (_, i) => ['#4d6a3f', '#5a7747', '#435e39'][i % 3], 'grass', 4, 7);
  area.many(small.mesh(prop), greens.filter((spot) => !close(spot)), false);
  area.many(bush(prop, ['#547044', '#c4576a', '#64804e']), [[-13.4, Y, 12.6], [-12.9, Y, -5.4, 2], [12.8, Y, -4.6], [13.4, Y, 12.4, 1], [43.6, Y, 4.2, 2, 0.9], [-52, TOP, 12.6, 1, 0.8], [-39.4, TOP, 7.6, 2, 0.6], [-39.4, TOP, 0.6, 1, 0.6], [15, Y, 7.6, 1, 0.7], [15, Y, 12.4, 2, 0.7]], false);

  // 시장 어귀의 문
  const gate = new Shape();
  for (const x of [-7, -3.1, 3.1, 7]) {
    gate.box([x, Y, 40.6], [0.95, 0.7, 1.2], '#a39a8d', 'stone').cone([x, Y + 0.7, 40.6], 0.27, 0.25, Math.abs(x) < 4 ? 6 : 4.4, 10, () => '#a8291d', 'wood');
    area.box(x, 40.6, 0.5, 0.6);
  }
  const roof = (x: number, y: number, w: number) => {
    gate.box([x, y - 0.75, 40.6], [w - 0.5, 0.5, 0.42], '#1f6a5c', 'wood').box([x, y - 0.25, 40.6], [w, 0.22, 0.9], '#d9a441', 'none');
    for (let k = 0; k < 4; k++) gate.box([x, y + k * 0.2, 40.6], [w + 0.9 - k * 0.42, 0.21, 2 - k * 0.5], k % 2 ? '#2a7a69' : '#1d5e52', 'shingle');
    for (const s of [-1, 1]) gate.box([x + s * (w / 2 + 0.35), y + 0.15, 40.6], [0.2, 0.55, 0.5], '#e2ae4c', 'none', 0);
  };
  roof(0, 6.9, 6.8);
  roof(-5.05, 5.2, 4.2);
  roof(5.05, 5.2, 4.2);
  const arch = gate.mesh(prop);
  arch.castShadow = arch.receiveShadow = true;
  area.group.add(arch);
  for (const [x, y, w] of [[0, 6.9, 7.8], [-5.05, 5.2, 5.2], [5.05, 5.2, 5.2]]) for (const z of [-1.02, 1.02]) {
    amber.box([x, y - 0.04, 40.6 + z], [w, 0.07, 0.07], '#ffb04a');
    for (let k = 0; k * 0.62 < w - 0.3; k++) amber.ball([x - w / 2 + 0.3 + k * 0.62, y - 0.16, 40.6 + z], 0.09, 1, () => (k % 2 ? '#ff7a4a' : '#ffd27a'), 'none', 4, 6, 0);
  }
  area.group.add(amber.glow(prop, 0.16));
  for (const turn of [0, Math.PI]) {
    const board = area.sign('밤 시장', { width: 3.4, height: 0.9, back: '#7a1f16', color: '#ffe0a0', size: 0.74, glow: true });
    board.position.set(0, Y + 5, 40.6 + (turn ? -0.25 : 0.25));
    board.rotation.y = turn;
    area.group.add(board);
  }
  area.lamp(0, 4, 39, { power: 11, reach: 11, color: '#ffa860' });

  // 사람들
  const people = [
    crowd(area, [[-1.9, Y, 12.6, 2.8], [-2.8, Y, 13, 2.2], [2.6, Y, 18.4, 1.3], [2.8, Y, 26.6, 1.7], [-2.5, Y, 29.3, -1.4], [-8.4, Y, 20.2, 2.8], [8.8, Y, 12.8, -2.4], [9.6, Y, 13.4, -2]], { bounce: 0.02, beat: 0.6, coats: ['#c2503f', '#35587f', '#d8a94a', '#567257', '#7a5688', '#e0d8c8'] }),
    crowd(area, [[-9.4 + 0.92, Y + 0.44, 14.3, -1.8], [-9.8, Y + 0.44, 13.1, 0.4], [9.4 - 0.85, Y + 0.44, 18.2, 1.2], [9.9, Y + 0.44, 19.4, -2.7], [9.3, Y + 0.44, 26.1, 0.2]], { pose: 'sit', seed: 9 }),
    crowd(area, [[-5.8, Y, 3.4, 2.3], [-6.6, Y, 2.6, 2.1], [6, Y, 2.8, -2.2], [6.8, Y, 1.8, -2], [-5.4, Y, -7.4, 0.8], [5.4, Y, -7.6, -0.7]], { bounce: 0.03, beat: 0.8, seed: 14 }),
    crowd(area, [[-53.4, TOP, -10.6, 2.6], [-52.4, TOP, -10.3, 2.6], [-51.4, TOP, -10.7, 2.6], [-42.2, TOP, -10.5, 2.7], [-41.2, TOP, -10.2, 2.7], [-50.4, TOP, -7.4, 2.6], [-43.4, TOP, -6.4, 2.6]], { pose: 'cheer', bounce: 0.05, beat: 1.1, seed: 6 }),
    crowd(area, [[20.2, Y, 8.8, 0], [20.2, Y, 11.3, Math.PI], [36.6, Y, 8.7, 0], [36.6, Y, 11.2, Math.PI], [24.6, Y, 7.1, 1.2], [33.6, Y, 13.2, -2.2]], { bounce: 0.02, beat: 0.7, seed: 17 }),
    crowd(area, [[2, Y, -20.8, Math.PI], [3, Y, -21.1, Math.PI], [23.4, Y, -21, Math.PI], [24.3, Y, -20.7, Math.PI], [31, Y, -16, 1.4], [-6, Y, -16.4, -1.4]], { bounce: 0.015, beat: 0.5, seed: 27 }),
  ];
  for (const group of people) group.traverse((child) => (child.castShadow = false));
  // 철길 위 사람들이 들고 있는 천등
  const held = area.many(skyLantern(prop, '#ff9a4a'), [[20.2, Y + 0.7, 10.05, 0.3], [36.6, Y + 0.7, 9.95, 0.8]], false);

  // 등불
  for (const [x, z] of [[-3, 18.6], [3, 22.6], [-3, 27], [3, 30.6]] as const) area.lamp(x, 3.2, z, { power: 10, reach: 9, color: '#ffa860' });
  for (const [x0, x1, top] of flights.slice(0, 3)) area.lamp((x0 + x1) / 2, top + 2.8, 4, { power: 10, reach: 9, color: '#ff9058' });
  for (const [x, z] of [[-44, -6], [-51, 5.4], [-43.5, 5.6]] as const) area.lamp(x, TOP + 2.7, z, { power: 9, reach: 10, color: '#ffa35e' });
  for (const x of [19, 26, 33, 40]) area.lamp(x, 3.4, 10, { power: 9, reach: 9, color: '#ffa35e' });
  for (const [k, x] of [-6, 3.7, 13.5, 23.3, 33, 41].entries()) area.lamp(x, 3.4, -19, { power: 9, reach: 9, color: ['#ffb070', '#ff9aa8', '#ffc56e', '#a8d8ff', '#ffb070', '#ffcf8a'][k] });

  gateway(area, 7, 36.4, -2.2, Y);

  // 불꽃. 평소에는 금빛이 단을 따라 오르내리고, 카운트다운이 끝나면 크게 터진다.
  let show = -1;
  let count = -1;
  let shown = -1;
  const cues: [number, number, number, number][] = [
    [0.2, -20, 46, 221], [0.8, 34, 48, 222], [3, 6, 74, 223], [4.6, -30, 56, 224], [5.4, 42, 54, 225], [7.4, -8, 70, 226], [8, 22, 72, 227], [9.8, 6, 82, 228], [10.6, -24, 60, 229], [11.4, 38, 62, 230], [13.2, 6, 76, 231], [13.6, -14, 64, 232], [14, 26, 66, 233],
  ];
  const colors = ['#ffc65a', '#ff6f8f', '#6fc4ff', '#9dff9a', '#ffffff', '#ffb0e0'].map((hex) => new Color(hex));
  const fuse = (t: number) => {
    for (let i = 0; i < 8; i++) {
      if (t < 2.4) {
        tiers.power[i] = t * 3.6 > i ? 1.5 : 0;
        tiers.tint[i].copy(colors[0]);
      } else if (t < 6) {
        tiers.power[i] = 0.75 + 0.85 * Math.sin((t * 1.6 - i * 0.22) * Math.PI * 2) ** 2;
        tiers.tint[i].copy(colors[(Math.floor(t * 1.4) + i) % 2 ? 1 : 0]);
      } else if (t < 10) {
        tiers.power[i] = 1.3;
        tiers.tint[i].copy(colors[(Math.floor(t * 2) + i) % 6]);
      } else {
        tiers.power[i] = 1.9 * Math.max(0, 1 - Math.max(0, t - 15 - i * 0.25) / 2.5);
        tiers.tint[i].copy(colors[4]).lerp(colors[0], 0.5 + 0.5 * Math.sin(t * 3 + i));
      }
    }
  };
  const number = area.canvas(10, 10, () => {}, { glow: true, clear: true, detail: 36 });
  const side = Math.atan2(-46 - tower.x, -9 - tower.z);
  number.mesh.position.set(tower.x + Math.sin(side) * 7, 33, tower.z + Math.cos(side) * 7);
  number.mesh.rotation.y = side;
  number.mesh.visible = false;
  area.group.add(number.mesh);
  const digits = (text: string) =>
    number.redraw((context, w, h) => {
      context.font = `bold ${h * (text.length > 1 ? 0.74 : 0.9)}px 'Gowun Batang', serif`;
      context.textAlign = 'center';
      context.textBaseline = 'middle';
      context.lineWidth = h * 0.05;
      context.strokeStyle = '#b3261c';
      context.strokeText(text, w / 2, h * 0.54);
      context.fillStyle = '#fff0c2';
      context.fillText(text, w / 2, h * 0.54);
    });

  // 놀거리
  const out = Math.atan2(tower.x + 46, tower.z + 10.4);
  const ahead = (far: number, y: number): Point => [-46 + Math.sin(out) * far, TOP + y, -10.4 + Math.cos(out) * far];
  let probe = -1;
  area.doing({
    id: 'taiwan/tower',
    label: '탑의 불꽃 기다리기',
    at: [-46, TOP, -10.2],
    reach: 2.6,
    places: [
      { at: [-46.36, TOP, -10.6], heading: out },
      { at: [-45.64, TOP, -10.35], heading: out },
    ],
    view: aim([-47.6, TOP + 1.6, -6], ahead(30, 3.9)),
    line: '덜 붐비는 언덕 위예요. 물 건너 탑이 한눈에 들어와요.',
    steps: [
      { label: '탑의 단 세어 보기', game: quiz({ title: '탑의 단 세기', questions: [{ text: '저 탑은 마디가 모두 몇 단일까요?', options: ['여섯 단', '여덟 단', '열 단'] }] }), line: (result) => (result === '여덟 단' ? '맞아요. 여덟은 복이 불어나는 숫자래요.' : '아래부터 세어 봐요. 하나, 둘, 모두 여덟 단이에요.'), run: () => (probe = 0), wait: 4.6 },
      { label: '열부터 거꾸로 세기', line: '열, 아홉, 여덟. 언덕 위 사람들이 다 같이 외쳐요.', clip: 'cheer', wait: 11, view: aim([-47.5, TOP + 1.45, -6.3], ahead(30, 5.6)), run: () => (count = 10) },
      { label: '터지는 불꽃 올려다보기', line: '아래 단부터 하나씩, 불꽃이 탑을 타고 올라가요.', sound: 'cheer', hearts: true, wait: 6, view: aim([-47.3, TOP + 1.2, -6.5], ahead(30, 9), 3) },
      { label: '새해 인사 나누기', line: '이곳 말로는 신녠콰이러. 새해 복 많이 받아요.', clip: 'heart-left', hearts: true, wait: 3, view: { eye: [-43.5, TOP + 1.55, -13.9], look: [-46.2, TOP + 1.1, -9.8] } },
    ],
    finish: '연기가 걷히고 탑의 불빛만 남았어요.',
    reset: () => {
      count = probe = -1;
      number.mesh.visible = false;
    },
  });

  // 우리가 띄우는 천등. 네 면에 소원과 그림이 붙는다.
  const sky = new Group();
  const faces = [0, 1, 2, 3].map((k) => {
    const face = area.canvas(0.62, 0.86, () => {}, { glow: true, detail: 300 });
    face.mesh.position.set(Math.sin((k * Math.PI) / 2) * 0.31, 0.43, Math.cos((k * Math.PI) / 2) * 0.31);
    face.mesh.rotation.y = (k * Math.PI) / 2;
    (face.mesh.material as Material).side = DoubleSide;
    sky.add(face.mesh);
    return face;
  });
  sky.add(new Shape().box([0, 0.85, 0], [0.62, 0.02, 0.62], '#d9683a').box([0, -0.01, 0], [0.3, 0.03, 0.3], '#ffd58a').glow(prop, 0.16));
  sky.position.set(29.3, Y + 0.62, 10);
  sky.visible = false;
  area.group.add(sky);
  let ink = '#f0563c';
  let wish = '';
  let picture: HTMLImageElement | null = null;
  let lit = 0;
  let flame = 0;
  let rise = -1;
  const paint = () =>
    faces.forEach(({ redraw }, k) =>
      redraw((context, w, h) => {
        const glow = context.createLinearGradient(0, h, 0, 0);
        const warm = new Color(ink).lerp(new Color('#fff0b8'), 0.25 + 0.5 * flame);
        glow.addColorStop(0, `#${warm.getHexString()}`);
        glow.addColorStop(1, `#${new Color(ink).multiplyScalar(0.5 + 0.35 * flame).getHexString()}`);
        context.fillStyle = glow;
        context.fillRect(0, 0, w, h);
        if (k % 2 === 0) {
          if (!wish) return;
          context.fillStyle = '#3a1410';
          context.textAlign = 'center';
          context.textBaseline = 'middle';
          const lines = wrap(wish, 6);
          const size = Math.min(w / 6.6, h / (lines.length + 1.6));
          context.font = `${size}px 'Nanum Pen Script', 'Gowun Batang', serif`;
          lines.forEach((line, i) => context.fillText(line, w / 2, h / 2 + (i - (lines.length - 1) / 2) * size * 1.25));
        } else if (picture) context.drawImage(picture, w * 0.12, h * 0.24, w * 0.76, w * 0.76);
      }),
    );
  paint();
  area.doing({
    id: 'taiwan/lantern',
    label: '철길 위에서 천등 띄우기',
    at: [29.3, Y, 10],
    reach: 2.4,
    places: [
      { at: [29.3, Y, 9.05], heading: 0 },
      { at: [29.3, Y, 10.95], heading: Math.PI },
    ],
    view: { eye: [33.7, 1.75, 11], look: [29.2, 1.35, 9.95] },
    line: '기차가 뜸한 산골 철길이에요. 여기에서 하늘로 등을 띄워요.',
    steps: [
      { label: '종이 등의 색 고르기', game: choose('색마다 비는 것이 달라요', [{ name: '빨간 등', note: '아프지 않게', color: '#f0563c' }, { name: '분홍 등', note: '사랑이 이어지게', color: '#f283a8' }, { name: '노란 등', note: '살림이 넉넉하게', color: '#f5b93e' }]), line: (result) => `${josa(result, '을/를')} 골라 둘이 마주 들었어요.`, clip: 'reach', run: (result) => { ink = result === '분홍 등' ? '#f283a8' : result === '노란 등' ? '#f5b93e' : '#f0563c'; sky.visible = true; paint(); } },
      { label: '붓으로 소원 적기', game: write('등의 앞면에 적을 소원', '등에 적기'), line: (result) => `“${result}”`, clip: 'reach', wait: 2.2, view: { eye: [32.3, 1.6, 10.5], look: [29.2, 1.3, 9.98] }, run: (result) => { wish = result; paint(); } },
      { label: '옆면에 그림 그리기', game: draw({ title: '등에 그릴 그림', guide: '우리 둘만 아는 그림이면 더 좋아요.', button: '옆면에 붙이기', colors: ['#3a1410', '#b3261c', '#2f5d8a'], paper: '#ffd9a0', ratio: 1 }), line: '먹이 마르기를 기다리며 호 불었어요.', sound: 'sparkle', wait: 2, view: { eye: [31.2, 1.7, 13.4], look: [29.3, 1.25, 10] }, run: (result) => {
        if (!result.startsWith('data:image')) return;
        const image = new Image();
        image.onload = () => {
          picture = image;
          paint();
        };
        image.src = result;
      } },
      { label: '심지에 불 붙이기', line: '종이가 후욱 부풀고, 손끝이 따뜻해져요.', sound: 'whoosh', hearts: true, wait: 2.4, view: { eye: [33.2, 1.45, 9.2], look: [29.2, 1.5, 10] }, run: () => (lit = 1) },
      { label: '하나, 둘, 셋에 놓기', line: '손을 놓자마자 하늘로 쑥 올라갔어요.', clip: 'release', sound: 'cheer', wait: 6, view: aim([34.4, 1.3, 11], [28.4, 4.7, 9.7], 3), run: () => {
        rise = 0;
        world.lanterns.release(area.at(18, 0, 8), 11, 45, 2207, (x, z) => world.terrain.heightAt(x, z));
      } },
      { label: '점이 될 때까지 바라보기', line: '저 별들 가운데 하나는 우리 소원이에요.', clip: 'wave', hearts: true, wait: 3, view: aim([34.6, 1.3, 10.9], [27.6, 6.6, 9.2], 3) },
    ],
    finish: '산 너머까지 불빛이 이어져요.',
    reset: () => {
      sky.visible = false;
      wish = '';
      picture = null;
      lit = flame = 0;
      rise = -1;
      paint();
    },
  });

  const doll = new Map<string, Object3D>();
  for (const [name, color] of [['하얀 양', '#fbf3e6'], ['분홍 양', '#f6b3c6'], ['노란 양', '#ffd46a'], ['하늘 양', '#9fd0ee']] as const) {
    const sheep = lamb(prop, color);
    sheep.position.set(-4.72, Y + 0.84, 21.35);
    sheep.rotation.y = 1.2;
    sheep.visible = false;
    area.group.add(sheep);
    doll.set(name, sheep);
  }
  area.doing({
    id: 'taiwan/market',
    label: '야시장에서 나눠 먹기',
    at: [-3.5, Y, 20.6],
    reach: 2.2,
    places: [
      { at: [-3.72, Y, 20.2], heading: -1.45 },
      { at: [-3.72, Y, 21], heading: -1.7 },
    ],
    view: { eye: [-0.9, 1.95, 17.6], look: [-4.9, 1.35, 21.1] },
    line: '숯불 냄새와 웃음소리가 골목을 가득 채워요.',
    steps: [
      { label: '세 가지 골라 담기', game: mix('야시장 한 상', '둘이 나눠 먹을 세 가지를 골라요.', [{ name: '굴전', color: '#d9a24a' }, { name: '후추 화덕빵', color: '#b9773f' }, { name: '두부 튀김', color: '#c9a86a' }, { name: '땅콩 얼음말이', color: '#e6d3a8' }, { name: '망고 빙수', color: '#ffb52e' }, { name: '고구마 경단', color: '#e8893a' }], 3, '주문하기'), line: (result) => `${josa(result, '을/를')} 주문했어요. 두 손이 모자라요.`, clip: 'reach', wait: 2 },
      { label: '숯불 꼬치 굽기', game: timing({ title: '꼬치 뒤집기', guide: '기름이 자글자글할 때 뒤집어요.', button: '뒤집기', rounds: 3, pace: 1.5 }), line: (result) => `${result.split('/')[0]}번 알맞게 뒤집었어요. 달큰한 양념이 반짝여요.`, item: 'skewer', sound: 'sizzle', clip: 'reach', view: { eye: [-2, 1.75, 23.3], look: [-5.2, 1.15, 20.4] } },
      { label: '한 입씩 바꿔 먹기', line: '서로의 것이 더 맛있어서 결국 다 바꿨어요.', clip: 'reach', hearts: true, wait: 2.2, view: { eye: [-3.1, 1.5, 17.6], look: [-3.95, 1.15, 20.6] } },
      { label: '밀크티로 목 축이기', line: '쫀득한 알갱이가 쏙쏙 올라와요.', item: 'cup', clip: 'reach', sound: 'pour', wait: 2 },
      { label: '인형 하나 뽑아 주기', game: claw({ title: '인형 뽑기', guide: '세 번 안에 양 인형을 집어요.', prizes: [{ name: '하얀 양', color: '#fbf3e6' }, { name: '분홍 양', color: '#f6b3c6' }, { name: '노란 양', color: '#ffd46a' }, { name: '하늘 양', color: '#9fd0ee' }] }), line: (result) => (doll.has(result) ? `${josa(result, '을/를')} 뽑아 안겨 줬어요.` : '아쉽게 놓쳤더니 주인이 하얀 양을 덤으로 줬어요.'), item: 'none', clip: 'cheer', sound: 'sparkle', hearts: true, wait: 2.4, view: { eye: [-1.3, 1.8, 18.7], look: [-4.9, 1.2, 22.4] }, run: (result) => {
        for (const [name, sheep] of doll) sheep.visible = name === (doll.has(result) ? result : '하얀 양');
      } },
    ],
    finish: '배도 부르고 손도 무거운 밤이에요.',
    reset: () => doll.forEach((sheep) => (sheep.visible = false)),
  });

  area.doing({
    id: 'taiwan/goat',
    label: '커다란 양 등불 앞에 서기',
    at: [0, Y, 4.6],
    reach: 2.8,
    places: [
      { at: [-0.4, Y, 4.5], heading: 0.25 },
      { at: [0.4, Y, 4.5], heading: -0.25 },
    ],
    view: { eye: [1.6, 1.4, 10.8], look: [0.2, 2.1, 0] },
    line: '양의 해를 밝히는 양 가족이에요. 뿔 끝까지 불이 들어와요.',
    steps: [
      { label: '음악에 맞춰 도는 것 보기', line: '아빠 양, 엄마 양, 아기 양이 빙그르르 돌아요.', wait: 5, view: { eye: [-4.6, 1.3, 9], look: [0, 2.9, -1] }, run: () => { turning = 1.1; sound.bleat(); } },
      { label: '등불의 색 바꾸기', game: choose('광장을 어떤 빛으로 물들일까요?', [{ name: '금빛 등', note: '복이 들어오는 빛', color: '#ffb84d' }, { name: '분홍 등', note: '마음이 두근거리는 빛', color: '#ff7fae' }, { name: '푸른 등', note: '한 해가 맑아지는 빛', color: '#6fb8ff' }]), line: (result) => `${josa(result, '이/가')} 광장 가득 번졌어요.`, sound: 'sparkle', wait: 2.4, view: { eye: [4.2, 2.2, 10.6], look: [0, 2.4, 0] }, run: (result) => { for (const lamp of beams) { lamp.color = looks[result] ?? looks['분홍 등']; lamp.power = 24; } } },
      { label: '아기 양 등 하나씩 들기', line: '등불 축제에서는 아이들처럼 작은 등을 들고 걸어요.', item: 'lantern', clip: 'reach', wait: 1.8, view: { eye: [0.9, 1.35, 8.2], look: [0, 1.6, 2] } },
      { label: '둘이 나란히 사진 찍기', line: '찰칵. 뒤에서 아기 양도 같이 웃었어요.', clip: 'heart-right', sound: 'click', hearts: true, wait: 3, view: { eye: [0, 1.05, 9.4], look: [0, 2.35, 0] }, run: () => sound.bleat() },
    ],
    finish: '올해의 첫 등불 사진이에요.',
    reset: () => {
      turning = 0.12;
      for (const lamp of beams) {
        lamp.color = '#ffb46a';
        lamp.power = 13;
      }
    },
  });

  area.doing({
    id: 'taiwan/harbor',
    label: '항구의 등불 길 걷기',
    at: [16, Y, -21.6],
    reach: 2.6,
    places: [
      { at: [15.6, Y, -22.9], heading: 2.95 },
      { at: [16.4, Y, -22.9], heading: -2.95 },
    ],
    view: aim([19, 2.2, -16], [13.2, 3, -27]),
    line: '물가를 따라 색색의 등이 줄지어 있어요.',
    steps: [
      { label: '등불 길에 불 켜기', line: '저 끝에서부터 색이 하나씩 피어나요.', sound: 'sparkle', wait: 6, view: aim([20.8, 1.9, -21.4], [-6, 2.9, -18.6]), run: () => (wave = 0) },
      { label: '등에 적힌 수수께끼 풀기', game: quiz({ title: '등불 수수께끼', questions: [{ text: '날마다 바다에서 나오는데 옷은 한 번도 젖지 않아요. 무엇일까요?', options: ['고래', '해', '배'] }, { text: '커졌다 작아졌다 하지만 한 번도 부서지지 않아요. 무엇일까요?', options: ['달', '풍선', '파도'] }] }), line: (result) => (result === '해, 달' ? '둘 다 맞혔어요. 정월 대보름에는 이렇게 등에 수수께끼를 걸어요.' : '답은 해와 달이에요. 정월 대보름에는 이렇게 등에 수수께끼를 걸어요.'), wait: 2.4, view: { eye: [17.4, 1.75, -26.6], look: [15.9, 1.4, -21.8] } },
      { label: '연꽃 등 물에 띄우기', line: '작은 연꽃 하나가 물결을 타고 멀어져요.', clip: 'reach', sound: 'pour', wait: 4, view: { eye: [18, 2.4, -19], look: [15.3, 0.5, -28] }, run: () => (sent = 0) },
      { label: '난간에 기대어 탑 바라보기', line: '탑의 불빛이 물 위에 길게 누웠어요.', hearts: true, clip: 'heart-left', wait: 3, view: aim([18.4, 2, -17.2], [11.4, 4.8, -38], 4) },
    ],
    finish: '등불 길 끝까지 천천히 걸었어요.',
    reset: () => {
      wave = 99;
      paintPath();
      sent = -1;
      ours.visible = false;
    },
  });

  area.bench({ id: 'taiwan-harbor', label: '물가에 앉기', seats: [[27.6, -22.2], [28.4, -22.2]], y: Y + 0.45, heading: Math.PI });
  area.bench({ id: 'taiwan-hill', label: '언덕에서 쉬기', seats: [[-48.4, 5.5], [-47.6, 5.5]], y: TOP + 0.45, heading: 2.9 });
  const benches = new Shape();
  for (const [x, y, z] of [[28, Y, -22.2], [-48, TOP, 5.5]] as const) {
    benches.box([x, y + 0.38, z], [1.9, 0.08, 0.5], '#8a5a3c', 'wood');
    for (const s of [-0.75, 0.75]) benches.box([x + s, y, z], [0.1, 0.38, 0.44], '#4a4f52', 'metal');
  }
  area.group.add(benches.mesh(prop));

  const { rig, motion } = area.stage;
  let hero = false;
  let again = 0;
  let last = -99;
  area.onUpdate((dt, time) => {
    // 막 도착했으면 탑 꼭대기까지 보이도록 조금 올려다본다. 걷기 시작하면 천천히 되돌린다.
    if (time - last > 1) again = 0;
    last = time;
    const at = area.local(motion.position);
    if (rig.pitch === -0.08 && Math.hypot(at.x - area.arrive[0], at.z - area.arrive[1]) < 1.5) {
      rig.pitch = 0.17;
      hero = true;
    } else if (hero && motion.speed > 0.6) {
      rig.pitch += (-0.06 - rig.pitch) * (1 - Math.exp(-0.7 * dt));
      if (rig.pitch < -0.05) hero = false;
    }
    // 멀리 산골에서 천등이 이따금 떠오른다.
    again -= dt;
    if (again <= 0) {
      again = 74;
      if (rise < 0) {
        world.lanterns.release(area.at(-34, 0, -52), 26, 22, 2200 + Math.floor(time / 74) % 9, () => 0);
        world.lanterns.release(area.at(44, 0, -46), 28, 20, 2230 + Math.floor(time / 74) % 9, () => 0);
      }
    }

    // 탑의 불꽃
    if (count >= 0) {
      count -= dt;
      const now = Math.ceil(count);
      if (now !== shown && now > 0) {
        digits(String(now));
        number.mesh.visible = true;
        sound.tick(0.8 + (10 - now) * 0.06);
      }
      shown = now;
      for (let i = 0; i < 8; i++) {
        tiers.power[i] = i < 10 - now ? 0.18 : 0;
        tiers.tint[i].copy(colors[0]);
      }
      if (count <= 0) {
        count = shown = -1;
        number.mesh.visible = false;
        show = 0;
        sound.applause();
      }
    } else if (show >= 0) {
      const before = show;
      show += dt;
      fuse(show);
      for (const [when, x, high, seed] of cues) if (before < when && show >= when) firework(area, [x, 0, -104], high, seed);
      if (show > 21) show = -1;
    } else {
      if (probe >= 0) probe = probe > 5.5 ? -1 : probe + dt;
      const step = (time * 1.05) % 15;
      for (let i = 0; i < 8; i++) {
        tiers.power[i] = probe >= 0 ? (Math.floor(probe / 0.55) === i || probe > 4.6 ? 1.4 : 0) : 0.34 + 0.9 * Math.exp(-(((step - i) / 1.1) ** 2));
        tiers.tint[i].copy(colors[0]).lerp(colors[1], probe >= 0 ? 0 : 0.35 + 0.35 * Math.sin(time * 0.5 + i * 0.6));
      }
    }
    const total = tiers.power.reduce((sum, power) => sum + power, 0) / 8;
    water.level[1] = 0.1 * total + (show >= 0 ? 0.24 * (0.6 + 0.4 * Math.sin(time * 9)) : 0);

    // 천등
    if (lit > 0 && flame < 1) {
      flame = Math.min(1, flame + dt / 1.6);
      paint();
    }
    if (rise >= 0) rise += dt;
    const up = rise < 0 ? 0 : rise < 2 ? 0.35 * rise * rise : 1.4 + (rise - 2) * 1.4;
    sky.position.set(29.3 - Math.max(0, rise) * 0.12, Y + 0.62 + flame * 0.4 + 0.03 * Math.sin(time * 1.3) + up, 10 - Math.max(0, rise) * 0.1);
    sky.rotation.y = Math.PI / 2 + Math.max(0, rise) * 0.14;
    sky.scale.set(0.8 + 0.2 * flame, 1, 0.8 + 0.2 * flame);
    if (rise > 60) sky.visible = false;
    held.position.y = 0.05 * Math.sin(time * 1.1);

    // 양 등불, 등불 길, 물 위의 것들
    spin += turning * dt;
    stage.rotation.y = turning > 1 ? spin : 0.3 * Math.sin(spin);
    if (wave < 12) {
      wave += dt;
      paintPath();
    }
    lotuses.position.set(0.5 * Math.sin(time * 0.13), 0.03 * Math.sin(time * 1.1), 0.4 * Math.cos(time * 0.11));
    if (sent >= 0) {
      sent += dt;
      ours.visible = true;
      ours.position.set(15.8 - sent * 0.16, 0.03 * Math.sin(time * 1.7), -25.5 - Math.min(9, sent * 0.55));
      ours.rotation.y = sent * 0.2;
    }
    const lap = (time * 2.6) % 260;
    const west = lap < 130;
    boat.position.set(west ? 88 - lap : lap - 172, 0.06 * Math.sin(time * 1.2), west ? -47 : -58);
    boat.rotation.set(0.012 * Math.sin(time), west ? Math.PI / 2 : -Math.PI / 2, 0.02 * Math.sin(time * 0.8));
    for (const lanterns of swing) lanterns.userData.sway(time);
  });
};

/** 낱말이 잘리지 않게 줄을 나눈다. */
function wrap(text: string, width: number): string[] {
  const lines: string[] = [];
  for (const word of text.split(' ')) {
    const last = lines[lines.length - 1];
    if (last !== undefined && last.length + word.length < width) lines[lines.length - 1] = `${last} ${word}`;
    else for (let i = 0; i < word.length; i += width) lines.push(word.slice(i, i + width));
  }
  return lines.slice(0, 5);
}

/** 매다는 종이 등. 원점은 매단 자리이고 아래로 0.95 m 늘어진다. */
export function paperLantern(material: MeshStandardMaterial, color: string, glow: number): Mesh {
  const deep = `#${new Color(color).multiplyScalar(0.72).getHexString()}`;
  return new Shape()
    .ball([0, -0.38, 0], 0.27, 0.86, (_, i) => (i % 2 ? color : deep), 'none', 6, 10, 0)
    .cone([0, -0.17, 0], 0.11, 0.1, 0.07, 8, () => '#e2a845', 'none')
    .cone([0, -0.66, 0], 0.1, 0.11, 0.07, 8, () => '#e2a845', 'none')
    .cone([0, -0.1, 0], 0.012, 0.012, 0.1, 4, () => '#e2a845', 'none')
    .cone([0, -0.95, 0], 0.045, 0.02, 0.29, 6, () => '#e2a845', 'none')
    .glow(material, glow);
}

/** 등을 한꺼번에 매단다. userData.sway(시각)를 부르면 바람에 흔들린다. */
export function hang(area: Area, model: Mesh, spots: readonly Point[]): InstancedMesh {
  const mesh = new InstancedMesh(model.geometry, model.material, spots.length);
  const matrix = new Matrix4();
  const turn = new Quaternion();
  const axis = new Vector3();
  const one = new Vector3(1, 1, 1);
  const places = spots.map((spot) => new Vector3(...spot));
  mesh.userData.sway = (time: number) => {
    places.forEach((at, i) => {
      const phase = at.x * 0.6 + at.z * 0.45;
      axis.set(Math.sin(i * 1.7), 0, Math.cos(i * 1.7));
      mesh.setMatrixAt(i, matrix.compose(at, turn.setFromAxisAngle(axis, 0.075 * Math.sin(time * 1.15 + phase) + 0.03 * Math.sin(time * 2.3 + i)), one));
    });
    mesh.instanceMatrix.needsUpdate = true;
  };
  mesh.userData.sway(0);
  mesh.computeBoundingSphere();
  area.group.add(mesh);
  return mesh;
}

/** 하늘로 띄우는 네모난 종이 등 */
function skyLantern(material: MeshStandardMaterial, color: string): Mesh {
  const shape = new Shape();
  for (let k = 0; k < 4; k++) shape.cone([0, k * 0.21, 0], 0.27 + k * 0.045, 0.315 + k * 0.045 - (k === 3 ? 0.12 : 0), 0.21, 4, (up) => (k + up < 1.6 ? '#ffd98c' : color), 'none');
  return shape.glow(material, 0.15);
}

/** 털이 몽글몽글한 양 인형 */
function lamb(material: MeshStandardMaterial, color: string): Mesh {
  const shape = new Shape().ball([0, 0.17, 0], 0.15, 0.92, () => color, 'fabric', 6, 10, 0.1).ball([0, 0.3, 0.12], 0.085, 1, () => '#4d3a34', 'fabric', 5, 9, 0).ball([0, 0.375, 0.09], 0.075, 0.7, () => color, 'fabric', 4, 8, 0.12);
  for (const x of [-0.07, 0.07]) {
    for (const z of [-0.06, 0.08]) shape.cone([x, 0, z], 0.03, 0.035, 0.1, 6, () => '#4d3a34', 'none');
    shape.ball([x * 1.35, 0.32, 0.09], 0.035, 0.6, () => '#4d3a34', 'none', 3, 6, 0).ball([x * 0.5, 0.315, 0.2], 0.012, 1, () => '#ffffff', 'none', 3, 5, 0);
  }
  const mesh = shape.mesh(material);
  mesh.castShadow = true;
  return mesh;
}

/** 전등을 단 작은 유람선. 앞이 +z이다. */
function cruiser(material: MeshStandardMaterial): Group {
  const hull = new Shape();
  for (let k = 0; k < 9; k++) {
    const z = -5.2 + k * 1.3;
    const w = 3 * (k > 5 ? 1 - ((k - 5) / 3.6) ** 2 * 0.9 : 1);
    hull.box([0, -0.4, z], [w, 1.3 + (k > 6 ? 0.2 * (k - 6) : 0), 1.32], '#a5372b', 'wood').box([0, 0.86, z], [w + 0.1, 0.14, 1.32], '#efe3cc', 'wood');
  }
  hull.box([0, 0.9, -1.6], [2.3, 1.5, 5.6], '#efe3cc', 'wood').box([0, 2.4, -1.6], [2.8, 0.16, 6.2], '#2f6d62', 'wood').cone([0, 2.5, -3.4], 0.22, 0.18, 0.8, 9, () => '#d9563f', 'none');
  const lights = new Shape();
  for (let k = 0; k < 5; k++) for (const x of [-1.17, 1.17]) lights.box([x, 1.25, -3.8 + k * 1.1], [0.05, 0.75, 0.7], '#ffd99a');
  for (let k = 0; k < 9; k++) for (const x of [-1.4, 1.4]) lights.ball([x, 2.2, -4.5 + k * 0.75], 0.13, 1, () => (k % 2 ? '#ff6a4d' : '#ffc45a'), 'none', 4, 7, 0);
  const group = new Group();
  group.add(hull.mesh(material), lights.glow(material, 0.3));
  return group;
}

export interface Glint {
  /** 빛나는 것이 선 자리 */
  x: number;
  z: number;
  width: number;
  /** 물에 비치는 아래쪽과 위쪽 높이 */
  low: number;
  high: number;
  color: string;
  /** 창이 한 줄씩 비치는 간격(m). 없으면 고르게 번진다. */
  rows?: number;
  dim?: number;
  /** level[slot]으로 밝기를 바꾼다. 없으면 늘 1이다. */
  slot?: number;
}

/** 물 건너의 불빛이 수면에 길게 비치는 모습. 물결에 잘게 부서진다. 보는 자리에 맞춰 셰이더가 자리를 구한다. */
export function mirror(area: Area, glints: readonly Glint[]): { level: number[] } {
  const STEPS = 26;
  const level = [1, 0, 0, 0, 0, 0, 0, 0];
  const count = glints.length * (STEPS + 1) * 2;
  const position = new Float32Array(count * 3);
  const size = new Float32Array(count * 4);
  const tint = new Float32Array(count * 3);
  const kind = new Float32Array(count * 2);
  const index: number[] = [];
  const color = new Color();
  let n = 0;
  for (const glint of glints) {
    const base = area.at(glint.x, 0, glint.z);
    color.set(glint.color).multiplyScalar(glint.dim ?? 1);
    for (let s = 0; s <= STEPS; s++) {
      for (const edge of [-1, 1]) {
        position.set([base.x, edge, s / STEPS], n * 3);
        size.set([glint.width, glint.low, glint.high, base.z], n * 4);
        color.toArray(tint, n * 3);
        kind.set([glint.rows ?? 0, glint.slot ?? 0], n * 2);
        n++;
      }
      if (s < STEPS) index.push(n - 2, n - 1, n, n, n - 1, n + 1);
    }
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(position, 3));
  geometry.setAttribute('size', new BufferAttribute(size, 4));
  geometry.setAttribute('tint', new BufferAttribute(tint, 3));
  geometry.setAttribute('kind', new BufferAttribute(kind, 2));
  geometry.setIndex(index);
  const material = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: 2,
    blending: AdditiveBlending,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -40,
    uniforms: { uTime: air.uTime, uNight: air.uNight, uNoise: air.uNoise, uLevel: { value: level } },
    vertexShader: /* glsl */ `
attribute vec4 size;
attribute vec3 tint;
attribute vec2 kind;
uniform float uLevel[8];
varying vec3 vTint;
varying vec2 vPlace;
varying float vSide, vUp, vNear, vRows;
void main() {
  vec2 toward = vec2(position.x, size.w) - cameraPosition.xz;
  float far = max(length(toward), 1.0);
  vec2 way = toward / far;
  float eye = max(cameraPosition.y, 0.3);
  // 높이 y의 불빛은 far * eye / (y + eye)만큼 떨어진 수면에 비친다.
  float first = far * eye / (size.y + eye);
  float last = far * eye / (size.z + eye);
  float d = first * pow(last / first, position.z);
  vec2 at = cameraPosition.xz + way * d + vec2(-way.y, way.x) * position.y * size.x * 0.62 * d / far;
  vSide = position.y;
  vUp = eye * (far - d) / d;
  vNear = position.z;
  vRows = kind.x;
  vPlace = at;
  vTint = tint * uLevel[int(kind.y + 0.5)];
  gl_Position = projectionMatrix * viewMatrix * vec4(at.x, 0.05, at.y, 1.0);
}`,
    fragmentShader: /* glsl */ `
uniform sampler2D uNoise;
uniform float uTime, uNight;
varying vec3 vTint;
varying vec2 vPlace;
varying float vSide, vUp, vNear, vRows;
void main() {
  float a = texture2D(uNoise, vPlace * vec2(0.07, 0.12) + vec2(uTime * 0.012, -uTime * 0.017)).r;
  float b = texture2D(uNoise, vPlace.yx * vec2(0.31, 0.19) + vec2(-uTime * 0.03, uTime * 0.022)).b;
  float edge = smoothstep(1.0, 0.35, abs(vSide + (a - 0.5) * 0.9 + (b - 0.5) * 0.5));
  float rows = vRows > 0.0 ? 0.3 + 0.9 * smoothstep(0.2, 0.85, 0.5 + 0.5 * sin((vUp + (a - 0.5) * vRows * 0.9 + (b - 0.5) * vRows * 0.5) * 6.2832 / vRows)) : 0.8;
  float torn = 0.12 + 0.88 * smoothstep(0.38, 0.72, a * 0.45 + b * 0.62);
  float light = edge * rows * torn * mix(1.0, 0.22, vNear) * smoothstep(1.0, 0.86, vNear) * uNight;
  if (light < 0.003) discard;
  gl_FragColor = vec4(vTint * light, 1.0);
  ${outputChunk}
}`,
  });
  const mesh = new Mesh(geometry, material);
  mesh.frustumCulled = false;
  mesh.renderOrder = 3;
  area.effects.add(mesh);
  return { level };
}

/** 탑의 단마다 사방으로 뿜는 불꽃. power와 tint를 단마다 바꾼다. */
function jets(area: Area, [x, y, z]: Point, tiers: readonly { y: number; r: number }[]): { power: number[]; tint: Color[] } {
  const EACH = 270;
  const random = seeded(101);
  const count = tiers.length * EACH;
  const position = new Float32Array(count * 3);
  const way = new Float32Array(count * 3);
  const spark = new Float32Array(count * 3);
  tiers.forEach((tier, t) => {
    for (let i = 0; i < EACH; i++) {
      const n = t * EACH + i;
      const a = (Math.floor(i / 27) / 10) * Math.PI * 2 + t * 0.31 + (random() - 0.5) * 0.24;
      const lift = 0.62 + (random() - 0.5) * 0.3;
      const speed = 13 + random() * 9;
      area.at(x + Math.sin(a) * tier.r, y + tier.y, z + Math.cos(a) * tier.r).toArray(position, n * 3);
      way.set([Math.sin(a) * Math.cos(lift) * speed, Math.sin(lift) * speed, Math.cos(a) * Math.cos(lift) * speed], n * 3);
      spark.set([t, random(), 0.8 + random() * 0.7], n * 3);
    }
  });
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(position, 3));
  geometry.setAttribute('way', new BufferAttribute(way, 3));
  geometry.setAttribute('spark', new BufferAttribute(spark, 3));
  const power = tiers.map(() => 0);
  const tint = tiers.map(() => new Color('#ffc65a'));
  const material = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    uniforms: { uTime: air.uTime, uScale: { value: 1 }, uPower: { value: power }, uTint: { value: tint } },
    vertexShader: /* glsl */ `
attribute vec3 way, spark;
uniform float uTime, uScale, uPower[${tiers.length}];
uniform vec3 uTint[${tiers.length}];
varying vec3 vColor;
void main() {
  int tier = int(spark.x + 0.5);
  float power = uPower[tier];
  float life = fract(uTime / spark.z + spark.y);
  float age = life * spark.z;
  vec3 p = position + way * (0.45 + 0.55 * min(power, 1.4)) * (1.0 - exp(-1.5 * age)) / 1.5;
  p.y -= 3.6 * age * age;
  vec4 view = viewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * view;
  gl_PointSize = clamp((1.15 - 0.6 * life) * uScale / max(-view.z, 1.0), 2.0, 26.0);
  float light = smoothstep(0.0, 0.05, life) * pow(1.0 - life, 1.3) * power * (0.7 + 0.3 * sin(uTime * 31.0 + spark.y * 90.0));
  vColor = mix(vec3(1.0, 0.95, 0.82), uTint[tier], smoothstep(0.0, 0.3, life)) * light;
  if (light < 0.01) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}`,
    fragmentShader: /* glsl */ `
varying vec3 vColor;
void main() {
  float d = length(gl_PointCoord * 2.0 - 1.0);
  gl_FragColor = vec4(vColor * (pow(max(1.0 - d, 0.0), 2.0) * 0.6 + smoothstep(0.45, 0.0, d) * 1.2), 1.0);
  ${outputChunk}
}`,
  });
  const points = new Points(geometry, material);
  points.frustumCulled = false;
  points.renderOrder = 7;
  points.onBeforeRender = () => {
    material.uniforms.uScale.value = area.stage.world.scale();
  };
  area.effects.add(points);
  return { power, tint };
}
