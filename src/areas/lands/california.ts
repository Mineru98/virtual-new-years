import { DoubleSide, Group, Mesh, PlaneGeometry, ShaderMaterial, Vector3, type Object3D } from 'three';
import { air } from '../../world/air';
import { games } from '../../ui/games';
import { smoothstep } from '../../world/noise';
import type { Area } from '../area';
import { bulbs, crowd, falling, gateway } from '../decor';
import { bush, roundTree, Shape } from '../plants';
import { Ride } from '../ride';
import { hills, paved, railing, scatter, show, skyline, streetLamps, within, Y } from '../scape';

const N = Math.PI;
const E = Math.PI / 2;
const W = -Math.PI / 2;

/** 안개 위로 솟은 붉은 다리, 언덕을 오르는 전차, 붉은 등이 걸린 거리와 용의 행렬 */
export default async (area: Area): Promise<void> => {
  const model = await area.model('america');
  const node = (name: string) => model.get(name) as Object3D;
  const { sound } = area.stage;
  const { prop } = area.stage.world.materials;
  const { choose, timing, rhythm, scratch, write, claw } = games(sound);

  area.hour = 12 * 60 + 30;
  area.arrive = [2, 0.4, N];
  area.walk = [[-34, 36, -11, 17]];
  area.waves = 0.35;
  area.flight = { from: [150, 76, -110], to: [-120, 34, -60], eye: [0, 6, 24] };

  // 전차가 오르내리는 언덕. 두 줄의 길은 x -24와 -17이다.
  const hill = (z: number) => 15 * smoothstep(17, 62, z) - 3 * smoothstep(66, 96, z);
  area.ground({
    width: 230,
    depth: 210,
    sea: true,
    height: (x, z) => {
      const quay = smoothstep(-11.6, -13.4, z);
      return (Y + hill(z) * (1 - 0.35 * smoothstep(20, 90, x)) + hills(x, z, 70, 106, 12) * smoothstep(20, 60, z)) * (1 - quay) - quay * 3.4;
    },
    paint: (x, z, y) => {
      if (y < -0.6) return { color: '#5b7f8c', layer: 'sand' };
      if (x > -27.6 && x < -13.4 && z > 13.5) {
        const track = Math.min(Math.abs(Math.abs(x + 24) - 0.55), Math.abs(Math.abs(x + 17) - 0.55));
        return track < 0.09 ? { color: '#c9ccd2', layer: 'metal' } : { color: '#6a6c74', layer: 'asphalt' };
      }
      if (z > 5.6 && z < 13.5 && Math.abs(x) < 110) return Math.abs(z - 9.5) < 0.08 ? { color: '#f0d890', layer: 'asphalt' } : { color: '#63666e', layer: 'asphalt' };
      if (z <= 5.6) return paved(z < -3 ? (Math.floor((x + 200) / 1.1) % 2 ? '#a8835c' : '#b89068') : '#cdc3b2', z < -3 ? 'wood' : 'concrete');
      return within(x, z, [-34, 44, 13, 19], 0.6) > 0.5 ? paved('#c8bfb0', 'concrete') : { color: '#7f9a58', layer: 'grass' };
    },
  });
  railing(area, [[-34, -11.2], [36, -11.2]], { color: '#5a6a72' });

  // 만 건너의 다리와 안개
  area.place(node('red-bridge'), 14, -0.4, -96, 0.1, 1.25);
  const banks = new Shape();
  for (const [x, z, r, h] of [[-66, -112, 40, 0.42], [92, -104, 38, 0.5], [120, -80, 30, 0.4], [-96, -90, 30, 0.35], [24, -128, 40, 0.3]] as const) banks.ball([x, -4, z], r, h, (up) => (up > 0.5 ? '#8a8f58' : '#6f7a4c'), 'grass', 6, 16, 0.14);
  for (const [x, z, k] of [[-24, -40, 0], [30, -52, 1], [-44, -62, 2], [58, -44, 3]]) banks.box([x, 0, z], [1.2, 0.6, 4], '#f7f3ea', 'none', k).cone([x, 0.6, z], 1.5, 0.05, 5.8, 3, () => '#ffffff', 'fabric');
  show(area, banks);
  const mist = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: DoubleSide,
    uniforms: { uTime: air.uTime, uSkyLight: air.uSkyLight, uThick: { value: 0.75 } },
    vertexShader: 'varying vec2 vAt; void main() { vAt = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec2 vAt; uniform float uTime, uThick; uniform vec3 uSkyLight;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.98, 78.23))) * 43758.5); }
float noise(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + 1.0), f.x), f.y); }
void main() {
  vec2 p = vec2(vAt.x * 11.0 + uTime * 0.05, vAt.y * 2.2);
  float n = noise(p) * 0.55 + noise(p * 2.3 + uTime * 0.03) * 0.3 + noise(p * 5.0) * 0.15;
  float top = 0.35 + 0.5 * uThick;
  float a = smoothstep(top + 0.16, top - 0.34, vAt.y + (0.5 - n) * 0.7) * smoothstep(0.0, 0.08, vAt.x) * smoothstep(1.0, 0.92, vAt.x);
  gl_FragColor = vec4(vec3(0.74, 0.78, 0.84) * (0.12 + 0.75 * uSkyLight), a * 0.86 * min(1.0, uThick * 1.6));
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`,
  });
  for (const [x, z, w, h] of [[10, -84, 190, 17], [-6, -104, 220, 24], [20, -70, 170, 9]]) {
    const sheet = new Mesh(new PlaneGeometry(w, h), mist);
    sheet.position.set(x, h / 2 - 1.5, z);
    sheet.renderOrder = 3;
    area.group.add(sheet);
  }
  let thick = 0.75;
  const lookout: [number, number] = [14, -9.2];
  const bay = { eye: [lookout[0] + 0.1, Y + 1.9, -5.2], look: [lookout[0], Y + 3.4, -20] } as const;
  area.doing({
    id: 'california/bridge',
    label: '안개 걷히기를 기다리기',
    at: [lookout[0], Y, -8.4],
    reach: 2.2,
    places: [
      { at: [lookout[0] + 0.4, Y, -10], heading: N },
      { at: [lookout[0] - 0.4, Y, -10], heading: N },
    ],
    view: { eye: [lookout[0] + 1.9, Y + 1.6, -12.8], look: [lookout[0] - 0.1, Y + 1.1, -9.8] },
    line: '붉은 탑 꼭대기만 구름 위로 떠 있어요.',
    steps: [
      { label: '난간에 기대어 보기', line: '뿌우, 안개 속에서 뱃고동이 울려요.', sound: 'thud', wait: 3.4, view: bay, run: () => { sound.horn(); thick = 1; } },
      { label: '안개가 갈라지는 순간 찍기', game: timing({ title: '안개 사이로', guide: '다리가 다 보이는 순간에 눌러요.', button: '찰칵', rounds: 3, pace: 1.7 }), line: (result) => `${result.split('/')[0]}장이 엽서 같아요. 나머지는 하얀 종이예요.`, item: 'camera', sound: 'click', wait: 5, view: bay, run: () => (thick = 0.22) },
      { label: '다리 색에 이름 붙이기', game: write('저 주황빛 빨강의 이름은?', '정하기'), line: (result) => `「${result}」. 칠장이 아저씨께 알려 드리고 싶어요.`, wait: 2.4 },
      { label: '다리를 배경으로 사진', line: '바람에 목도리가 날려서 하나로 묶였어요.', clip: 'heart-left', hearts: true, sound: 'click', wait: 2.8, view: { eye: [lookout[0] - 0.4, Y + 1.5, -6.6], look: [lookout[0], Y + 1.5, -11] } },
    ],
    finish: '다시 안개가 덮였어요. 우리만 본 것 같아요.',
    reset: () => (thick = 0.75),
  });

  // 언덕의 집과 전차
  const paints = ['victorian', 'victorian-b'];
  const left: [number, number, number, number][] = [];
  const right: [number, number, number, number][] = [];
  for (let k = 0; k < 7; k++) {
    const z = 21 + k * 6.2;
    left.push([-31.5, Y + hill(z) - 0.25, z, E]);
    right.push([-9.6, Y + hill(z) - 0.25, z, W]);
  }
  for (const [s, side] of [left, right].entries()) paints.forEach((name, k) => area.many(node(name), side.filter((_, i) => (i + s) % 2 === k)));
  const base = new Shape();
  for (const [x, y, z] of [...left, ...right]) base.box([x, y - 3, z], [8.2, 3.2, 5.9], '#b8b0a2', 'concrete');
  show(area, base);
  const height = (z: number) => Y + hill(z);
  const climb = (k: number): [number, number, number] => [-24, height(18 + k * 4.8), 18 + k * 4.8];
  const down = (k: number): [number, number, number] => [-17, height(66 - k * 4.8), 66 - k * 4.8];
  const path: [number, number, number][] = [...Array.from({ length: 11 }, (_, k) => climb(k)), [-23, height(70), 70.4], [-20.5, height(72), 72.4], [-18, height(70), 70.4], ...Array.from({ length: 11 }, (_, k) => down(k))];
  area.box(-20.5, 17.4, 7, 0.2);
  area.add(
    new Ride(area, {
      id: 'california/tram',
      label: '언덕 전차에 매달려 타기',
      at: [-22, Y, 16],
      reach: 3,
      exit: { at: [-19, Y, 15.6], heading: N },
      vehicle: node('hill-tram'),
      path,
      seconds: 66,
      seats: [
        { at: [1.02, 0.4, 2.17], heading: 1.1, clip: 'idle' },
        { at: [1.02, 0.4, 1.27], heading: 1.1, clip: 'idle' },
      ],
      tilt: true,
      sway: (time) => [0.012 * Math.sin(time * 8), 0.012 * Math.sin(time * 1.7)],
      line: '난간을 꼭 잡고 발판에 올라섰어요.',
      start: '땡땡, 출발',
      views: [
        { until: 0.14, eye: [5.2, 2.0, 4.6], look: [0.6, 1.3, 1.6] },
        { until: 0.34, eye: [3.2, 1.7, 3.6], look: [0.9, 1.2, 1.7] },
        { until: 0.52, eye: [3.4, 2.8, -2.6], look: [0.6, 1.4, 4] },
        { until: 0.76, eye: [2.9, 1.9, -1.2], look: [0.8, 0.9, 4.6] },
        { until: 1, eye: [4.4, 1.7, 4.2], look: [0.8, 1.2, 1.7] },
      ],
      notes: [
        { when: 0.03, line: '종이 울리고 바퀴가 덜컹!', sound: 'bell' },
        { when: 0.25, line: '언덕이 가팔라서 집들이 계단처럼 서 있어요.' },
        { when: 0.48, line: '꼭대기예요. 바다가 한눈에 들어와요!', sound: 'bell' },
        { when: 0.62, line: '내려간다! 배가 간질간질해요.', sound: 'whoosh' },
        { when: 0.93, line: '땡땡. 다 왔어요.', sound: 'bell' },
      ],
      tools: [{ icon: 'hand', label: '손 흔들기', act: () => {}, clip: 'wave' }, { icon: 'horn', label: '종 치기', act: () => sound.bell(0.9) }],
      finish: '손바닥에서 놋쇠 냄새가 나요.',
    }),
  );
  const stop = new Shape();
  stop.box([-20.5, Y, 16.6], [5.2, 0.14, 1.5], '#a8835c', 'wood').cone([-18.2, Y, 16.4], 0.05, 0.04, 2.6, 8, () => '#6a4a34', 'metal').box([-18.2, Y + 2.2, 16.4], [0.9, 0.5, 0.06], '#7a2f2a', 'metal').box([-18.2, Y + 2.32, 16.36], [0.6, 0.06, 0.02], '#f0d890', 'none').box([-18.2, Y + 2.48, 16.36], [0.44, 0.06, 0.02], '#f0d890', 'none');
  show(area, stop);

  // 등이 걸린 거리
  const shops = new Shape();
  const facade = ['#b8453a', '#e0b45a', '#4f8a78', '#c86a4a', '#d8c8a0'];
  for (let k = 0; k < 6; k++) {
    const x = 0.5 + k * 7.4;
    const tall = 5.6 + (k % 3) * 0.9;
    shops.box([x, Y, 21.5], [7.2, tall, 7], facade[k % 5], 'plaster').box([x, Y + tall, 21.2], [7.8, 0.3, 7.8], '#3f6a5a', 'shingle').box([x, Y + tall + 0.3, 21.2], [6.6, 0.3, 6.4], '#4f7f6a', 'shingle');
    for (const s of [-1, 1]) shops.box([x + s * 3.8, Y + tall + 0.2, 17.5], [0.5, 0.5, 0.5], '#e0b45a', 'none');
    shops.box([x, Y, 17.95], [6.2, 2.5, 0.1], '#5a2f28', 'wood').box([x - 1.6, Y + 0.6, 17.9], [2.2, 1.5, 0.08], '#ffdca0', 'none').box([x + 1.5, Y, 17.88], [1.2, 2.2, 0.08], '#8a2f28', 'wood').box([x, Y + 2.6, 17.4], [6.6, 0.14, 1.3], ['#c8302f', '#2f6a5a'][k % 2], 'fabric');
    for (let i = 0; i < 3; i++) for (let j = 0; j < Math.floor((tall - 3) / 2); j++) shops.box([x - 2 + i * 2, Y + 3.6 + j * 2, 17.96], [1.1, 1.3, 0.08], (i + j + k) % 3 ? '#4a4f5a' : '#ffd9a0', 'none');
    shops.box([x + 2.9, Y + 3.2, 17.7], [0.5, 2.4, 0.14], '#c8302f', 'wood').box([x + 2.9, Y + 3.5, 17.6], [0.24, 0.4, 0.04], '#f0d060', 'none').box([x + 2.9, Y + 4.2, 17.6], [0.24, 0.4, 0.04], '#f0d060', 'none').box([x + 2.9, Y + 4.9, 17.6], [0.24, 0.4, 0.04], '#f0d060', 'none');
  }
  show(area, shops);
  area.box(19, 21, 22.4, 3.2);
  const lantern = new Shape().ball([0, -0.42, 0], 0.26, 0.86, () => '#ff4a34', 'fabric', 7, 12, 0).cone([0, -0.22, 0], 0.13, 0.13, 0.06, 10, () => '#f0c860', 'none').cone([0, -0.68, 0], 0.11, 0.13, 0.05, 10, () => '#f0c860', 'none').cone([0, -0.98, 0], 0.03, 0.05, 0.3, 6, () => '#f0c860', 'fabric');
  const hung: [number, number, number, number, number][] = [];
  const cords = new Shape();
  for (let k = 0; k < 9; k++) {
    const x = -5 + k * 5;
    for (let i = 0; i < 7; i++) {
      const t = i / 6;
      hung.push([x + 1.2 * t, 5.9 - 3.2 * t * (1 - t), 5 + 12 * t, k + i, 1 + 0.15 * ((k + i) % 2)]);
      if (i < 6) for (let q = 0; q < 3; q++) {
        const u = (i + (q + 0.5) / 3) / 6;
        cords.box([x + 1.2 * u, 5.9 - 3.2 * u * (1 - u), 5 + 12 * u], [0.02, 0.02, 0.68], '#4a3a34', 'none');
      }
    }
    cords.cone([x, Y, 5], 0.06, 0.05, 5.6, 7, () => '#7a2f2a', 'metal');
    area.post(x, 5, 0.18);
  }
  show(area, cords);
  area.many(lantern.glow(prop, 0.5), hung, false);
  for (const x of [2, 12, 22, 32]) area.lamp(x, 4.4, 11, { color: '#ff9a6a', power: 11, reach: 12 });

  // 용의 행렬. 머리가 지나간 길을 몸통이 그대로 따라간다.
  const LINKS = 10;
  const dragon = new Group();
  area.group.add(dragon);
  const head = area.place(node('dragon-head'), 0, 0, 0);
  dragon.add(head);
  const links = Array.from({ length: LINKS }, () => {
    const link = area.place(node('dragon-body'), 0, 0, 0);
    dragon.add(link);
    return link;
  });
  [head, ...links].forEach((group, k) => {
    const person = crowd(area, [[0.02, 0, k ? 0 : -0.12, 0]], { pose: 'cheer', coats: ['#ffc93d'], seed: 30 + k });
    group.add(person);
  });
  const LOOP = 118;
  const trail = (s: number, at: Vector3): Vector3 => {
    // 거리를 따라 구불거리며 지나가고, 언덕 뒤에서 돌아온다.
    const u = ((s % LOOP) + LOOP) % LOOP;
    const x = 52 - u;
    return at.set(x, Y, 9.4 + 1.5 * Math.sin(x * 0.42) * smoothstep(-40, -26, x) * smoothstep(50, 40, x));
  };
  let run = 40;
  let pace = 2.1;
  let bow = 0;
  let bowing = false;
  const confetti = falling(area, 'confetti', 300);
  confetti.level = 0.25;
  const kerb: [number, number] = [8, 4.4];
  const prizes = [{ name: '반짝이는 새 동전 두 닢' }, { name: '귤 두 개' }, { name: '“복”이라고 적힌 쪽지' }, { name: '팔찌 한 쌍' }];
  area.doing({
    id: 'california/dragon',
    label: '용의 행렬 맞이하기',
    at: [kerb[0], Y, 3.6],
    reach: 2.2,
    places: [
      { at: [kerb[0] - 0.4, Y, kerb[1]], heading: 0 },
      { at: [kerb[0] + 0.4, Y, kerb[1]], heading: 0 },
    ],
    view: { eye: [kerb[0] + 2.2, Y + 1.6, 8.0], look: [kerb[0] - 0.2, Y + 1.1, 4.2] },
    line: '둥둥, 챙챙! 골목 끝에서 북소리가 다가와요.',
    steps: [
      { label: '북소리 따라 치기', game: rhythm({ title: '설 행렬의 북', guide: '내려오는 점에 맞춰 두드려요.', lanes: 3, notes: Array.from({ length: 20 }, (_, k): [number, number, number] => [1 + k * 0.34 + (k % 5 === 4 ? 0.1 : 0), [0, 0, 2, 1, 2][k % 5], [98, 98, 262, 147, 262][k % 5]]) }), line: (result) => `${result.split('/')[0]}번 딱 맞췄어요. 용이 이쪽을 봤어요!`, clip: 'cheer', sound: 'cheer', wait: 6, view: { eye: [kerb[0] - 2.3, Y + 2.0, 1.6], look: [kerb[0] + 2.6, Y + 1.7, 9] }, run: () => { run = 52 - kerb[0] - 15; pace = 2.6; confetti.level = 1; } },
      { label: '용의 이마 쓰다듬기', line: '용이 고개를 숙였어요. 만지면 한 해가 든든하대요.', clip: 'reach', sound: 'bell', hearts: true, wait: 4, view: { eye: [kerb[0] - 4.4, Y + 1.9, 6.7], look: [kerb[0] + 0.3, Y + 1.4, 5.5] }, run: () => { run = 52 - kerb[0] - 0.6; bowing = true; } },
      { label: '빨간 봉투 열기', game: scratch('빨간 봉투', '봉투를 문질러 속을 살짝 봐요.', prizes), line: (result) => `${result}! 할머니가 두 손으로 건네주셨어요.`, clip: 'reach', sound: 'ornament', wait: 2.4, view: { eye: [kerb[0] - 1.8, Y + 1.5, 7.6], look: [kerb[0] + 0.1, Y + 1.1, 4.3] }, run: () => { bowing = false; pace = 2.1; } },
    ],
    finish: '북소리가 멀어져도 가슴은 아직 둥둥 울려요.',
    reset: () => {
      bowing = false;
      pace = 2.1;
      confetti.level = 0.25;
    },
  });

  // 행운 과자
  const desk: [number, number] = [22, 3.2];
  const table = new Shape();
  table.cone([desk[0], Y, desk[1]], 0.3, 0.08, 0.1, 12, () => '#4a2f28', 'wood').cone([desk[0], Y, desk[1]], 0.07, 0.07, 0.68, 8, () => '#4a2f28', 'wood').cone([desk[0], Y + 0.66, desk[1]], 0.62, 0.62, 0.06, 20, () => '#a8322c', 'wood').disc([desk[0], Y + 0.72, desk[1]], 0.62, 20, '#b83a32', 'wood').cone([desk[0], Y + 0.72, desk[1]], 0.2, 0.26, 0.05, 16, () => '#f7f3ea', 'none').disc([desk[0], Y + 0.75, desk[1]], 0.24, 16, '#f7f3ea');
  for (const s of [-1, 1]) table.cone([desk[0] + s * 0.95, Y, desk[1]], 0.24, 0.22, 0.42, 12, () => '#7a2f2a', 'wood').cone([desk[0] + s * 0.95, Y + 0.42, desk[1]], 0.25, 0.25, 0.05, 14, () => '#e0b45a', 'fabric').disc([desk[0] + s * 0.95, Y + 0.47, desk[1]], 0.25, 14, '#e0b45a', 'fabric').cone([desk[0] + s * 0.36, Y + 0.72, desk[1] + 0.2], 0.05, 0.065, 0.08, 10, () => '#4f8a78', 'none');
  show(area, table);
  area.post(desk[0], desk[1], 0.62);
  for (const s of [-1, 1]) area.post(desk[0] + s * 0.95, desk[1], 0.26);
  const cookie = new Shape();
  for (let k = 0; k < 5; k++) cookie.ball([0.11 * Math.cos(k * 1.26), 0.05, 0.11 * Math.sin(k * 1.26)], 0.07, 0.62, () => ['#e0a85a', '#d89a48'][k % 2], 'none', 5, 8, 0.12);
  const pile = area.put(cookie.mesh(prop), desk[0], Y + 0.76, desk[1]);
  const halves = new Shape();
  for (const s of [-1, 1]) halves.ball([s * 0.1, 0.05, 0.02 * s], 0.07, 0.6, () => '#e0a85a', 'none', 5, 8, 0.12).box([s * 0.02, 0.02, 0.12 + 0.05 * s], [0.2, 0.004, 0.05], '#fffaf0', 'none', 0.2 * s);
  const opened = area.put(halves.mesh(prop), desk[0], Y + 0.765, desk[1]);
  opened.visible = false;
  const fortunes = ['곧 맛있는 것을 먹게 됩니다.', '당신 앞에 앉은 사람이 행운입니다.', '잃어버린 장갑이 돌아옵니다.', '올해는 함께 웃는 날이 더 많습니다.'];
  const near = { eye: [desk[0] + 0.1, Y + 1.7, desk[1] - 2.7], look: [desk[0], Y + 0.95, desk[1] + 0.1] } as const;
  area.doing({
    id: 'california/chinatown',
    label: '행운 과자 열어 보기',
    at: [desk[0], Y, desk[1] - 1.1],
    reach: 1.8,
    places: [
      { at: [desk[0] - 0.95, Y + 0.47, desk[1]], heading: E, clip: 'sit' },
      { at: [desk[0] + 0.95, Y + 0.47, desk[1]], heading: W, clip: 'sit' },
    ],
    view: near,
    line: '머리 위로 붉은 등이 줄줄이. 찻집 아주머니가 접시를 놓고 갔어요.',
    steps: [
      { label: '과자 하나 집기', game: claw({ title: '행운 과자 집기', guide: '집게로 마음에 드는 과자를 골라요.', prizes: [{ name: '왼쪽 과자' }, { name: '가운데 과자' }, { name: '오른쪽 과자' }] } as never), line: (result) => (result ? `${result}가 자꾸 나를 불렀어요.` : '집게는 놓쳤지만 손으로 집으면 되죠.'), clip: 'reach', wait: 1.4 },
      { label: '바삭, 반으로 쪼개기', line: '하나, 둘, 셋! 하얀 쪽지가 쏙 나왔어요.', clip: 'pull', sound: 'tick', wait: 2.4, view: { eye: [desk[0] + 0.5, Y + 1.5, desk[1] - 1.0], look: [desk[0], Y + 0.72, desk[1]], still: true }, run: () => { pile.visible = false; opened.visible = true; } },
      { label: '쪽지 읽어 주기', game: scratch('쪽지 펴기', '손끝으로 구겨진 쪽지를 펴요.', fortunes.map((name) => ({ name }))), line: (result) => `“${result}” 큰 소리로 읽었더니 옆자리에서 박수를 쳐요.`, sound: 'sparkle', wait: 3, view: near },
      { label: '남은 과자 나눠 먹기', game: choose('마지막 하나는?', [{ name: '반으로 나누기' }, { name: '주머니에 넣어 가기' }, { name: '옆자리 꼬마에게 주기' }]), line: (result) => (result === '옆자리 꼬마에게 주기' ? '꼬마가 자기 쪽지를 대신 주고 갔어요.' : '부스러기까지 알뜰하게 먹었어요.'), hearts: true, clip: 'reach', wait: 2.4 },
    ],
    finish: '쪽지는 지갑 속 영화표 옆에 넣었어요.',
    reset: () => {
      pile.visible = true;
      opened.visible = false;
    },
  });

  area.many(roundTree(prop, ['#6f8f4a', '#86a358', '#5f7f42'], '#6b4d3a', 5), scatter(area, 90, [-104, 104, 28, 100], (x) => x > -36 && x < -5, 6, [0.8, 1.5]));
  area.many(bush(prop, ['#5f8f4a', '#e8b83a', '#6f9f52']), [[-30, Y, 1, 0, 0.6], [-28.8, Y, 1.6, 1, 0.5], [33, Y, 0.6, 2, 0.6], [-8, Y, 15.6, 1, 0.55]]);
  skyline(area, [[52, 74, 12, 30], [66, 84, 10, 44], [80, 76, 12, 26], [40, 92, 11, 36], [94, 90, 12, 34]], { y: 8, wall: '#9aa0a8', light: '#ffe0b0' });
  crowd(area, [-14, -13, -11.6, -5.8, -4.6, -3.4, 12.4, 13.4, 14.8, 16, 28, 29.2].map((x, k) => [x, Y, 4.0 + 0.3 * (k % 2), 0.1 * ((k % 3) - 1)] as const), { pose: 'cheer', bounce: 0.05, beat: 1.6, seed: 6, coats: ['#c8302f', '#f0c040', '#3f6a8a', '#f7f3ea', '#5f8a6a'] });
  crowd(area, [3, 7, 11.4, 18, 25, 31].map((x) => [x, Y, 15.4, N] as const), { pose: 'cheer', bounce: 0.05, beat: 1.8, seed: 19, coats: ['#c8302f', '#f0c040', '#3f6a8a', '#f7f3ea'] });
  crowd(area, [[-12, Y, -9.6, 3], [-10.8, Y, -9.8, 3.3], [4, Y, -9.6, N], [27, Y, -9.8, N], [18, Y, 1.6, 0.8]], { seed: 13 });
  streetLamps(area, [-26, -8, 8, 24].map((x) => [x, -3.6] as const), { post: '#3f4a52', tall: 3.8 });
  bulbs(area, [[[-26, 4.2, -3.6], [-8, 4.2, -3.6], 0.8], [[-8, 4.2, -3.6], [8, 4.2, -3.6], 0.8], [[8, 4.2, -3.6], [24, 4.2, -3.6], 0.8]], { colors: ['#ffd89a', '#fff0cc'] });
  gateway(area, -3.4, 1.2, 2.5, Y);

  const at = new Vector3();
  const next = new Vector3();
  area.onUpdate((dt, time) => {
    mist.uniforms.uThick.value += (thick - mist.uniforms.uThick.value) * Math.min(1, dt * 0.5);
    bow += ((bowing ? 1 : 0) - bow) * Math.min(1, dt * 2.4);
    if (!bowing) run += dt * pace;
    [head, ...links].forEach((group, k) => {
      const s = run - (k ? 0.95 + (k - 1) * 1.3 : 0);
      trail(s, at);
      trail(s + 0.3, next);
      group.position.set(at.x, Y + 0.16 * Math.sin(time * 4 - k * 0.9) * (1 - bow), at.z - (k ? 0 : bow * 1.9));
      group.rotation.set(k ? 0 : bow * 0.42, Math.atan2(next.x - at.x, next.z - at.z) + (k ? 0 : bow * 1.25), 0.1 * Math.sin(time * 4 - k * 0.9) * (1 - bow));
    });
  });
};
