import { InstancedMesh, Matrix4, Quaternion, Vector3, type Object3D } from 'three';
import { games, heart } from '../../ui/games';
import { josa } from '../../ui/josa';
import { bump, fbm, seeded, smoothstep } from '../../world/noise';
import type { Area } from '../area';
import { bulbs, crowd, falling, firework, gateway } from '../decor';
import { lump, Shape, snowyPine } from '../plants';
import { Ride } from '../ride';

/** 눈밭의 높이 */
const Y = 0.4;

/** 눈조각 축제가 열리는 광장, 촛불을 켠 운하, 눈 덮인 초가마을, 유빙이 떠 있는 바다 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('japan-snow');
  const node = (name: string) => nodes.get(name) as Object3D;
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, timing, trace, write } = games(sound);
  const random = seeded(8);

  area.hour = 17 * 60 + 34;
  area.arrive = [0, 25, Math.PI];
  area.walk = [[-40, 13, -31, 31]];
  area.floor = 'snow';
  area.snow = () => 1;
  area.waves = 0.25;
  area.flight = { from: [-105, 52, -120], to: [95, 25, -34], eye: [2, 5.5, 34] };

  // 땅. 동쪽에 운하, 북쪽에 바다가 있고, 둘레는 눈 덮인 언덕이다.
  const canal = (x: number, z: number) => smoothstep(14.4, 15.6, x) * (1 - smoothstep(20.4, 21.6, x)) * (1 - smoothstep(30, 34, z));
  area.ground({
    width: 200,
    depth: 200,
    sea: true,
    height: (x, z) => {
      const hills = Math.max(smoothstep(44, 90, -x), smoothstep(34, 90, z), smoothstep(40, 92, x)) * smoothstep(-34, -8, z) * (10 + 16 * fbm(x / 34, z / 34, 3));
      const drifts = 0.55 * fbm(x / 9, z / 9, 2) * smoothstep(24, 40, Math.hypot(x * 0.8, z));
      const shore = smoothstep(-33, -41, z);
      return (Y + hills + drifts) * (1 - shore) - shore * 5 - canal(x, z) * 1.9 * (1 - shore);
    },
    paint: (x, z, y) => {
      if (y < 0.05) return { color: '#6f7d8c', layer: 'stone' };
      const walked = bump(x, 0, 6) * smoothstep(31, 24, z) * smoothstep(-14, -8, z) + bump(x, 11.4, 1.7) * smoothstep(-30, -24, z) * smoothstep(32, 26, z);
      return { color: walked > 0.45 ? '#c3cedd' : '#e6edf7', layer: 'snow' };
    },
  });

  // 광장의 눈조각과 구경하는 사람들
  area.put(node('snow-sheep'), 0, Y, -16);
  area.box(0, -16, 4.1, 2.5);
  crowd(area, [[-4.6, Y, -9.8, 2.8], [-3.7, Y, -9.4, 3], [4.4, Y, -9.6, -2.9], [5.2, Y, -10.3, -2.7], [6.8, Y, -2.5, 2.2], [7.5, Y, -3.1, -1.2], [-7.6, Y, 1.2, 0.8], [-6.9, Y, 1.9, -2.2]], { hats: true, bounce: 0.02, beat: 0.6 });
  const pillars: [number, number][] = [[-7, 9], [7, 9], [-7, -4], [7, -4], [-7, 21], [7, 21]];
  const posts = new Shape();
  for (const [x, z] of pillars) {
    posts.cone([x, Y, z], 0.42, 0.32, 0.5, 9, () => '#eaf0f8', 'snow', 0.05).cone([x, Y + 0.4, z], 0.07, 0.05, 3.7, 7, () => '#4b3f3a', 'wood');
    area.post(x, z, 0.4);
  }
  // 운하의 돌벽
  for (let k = 0; k < 31; k++) for (const x of [14.35, 21.65]) posts.box([x, -0.9, -30 + k * 2.02], [0.55, 1.3 + Y, 2], k % 3 ? '#77756f' : '#6a6964', 'stone').box([x, 0.4 + Y, -30 + k * 2.02], [0.66, 0.12, 2.02], '#eef3fa', 'snow');
  const structure = posts.mesh(prop);
  structure.castShadow = structure.receiveShadow = true;
  area.group.add(structure);
  const top = Y + 3.95;
  bulbs(area, [
    [[-7, top, 21], [7, top, 21], 0.7],
    [[-7, top, 9], [7, top, 9], 0.7],
    [[-7, top, -4], [7, top, -4], 0.7],
    [[-7, top, 21], [-7, top, 9], 0.6],
    [[7, top, 21], [7, top, 9], 0.6],
    [[-7, top, 9], [-7, top, -4], 0.6],
    [[7, top, 9], [7, top, -4], 0.6],
  ], { colors: ['#ffd08a', '#ffe9c4', '#ffb26b'] });
  for (const [x, z] of [[0, 14], [0, 1], [-3, -11.5], [3, -11.5]] as const) area.lamp(x, 3.6, z, { power: 13, reach: 11 });

  // 운하 건너의 창고와 이쪽 둑의 눈 촛대
  for (const [z, turn] of [[-20, 0.03], [-8.6, -0.02], [3, 0.02], [14.6, -0.03]] as const) {
    area.place(node('warehouse'), 27.4, Y, z, -Math.PI / 2 + turn);
    area.lamp(23, 2.4, z, { power: 8, reach: 9 });
  }
  const candles: [number, number, number, number, number][] = [];
  for (let z = -26; z < 28; z += 1.7) candles.push([13.55 + 0.12 * Math.sin(z), Y, z, -Math.PI / 2 + 0.5 * Math.sin(z * 3), 0.9 + 0.2 * random()]);
  for (let z = -24; z < 26; z += 2.4) candles.push([22.4, Y, z, -Math.PI / 2, 1]);
  area.many(node('snow-candle'), candles, false);
  for (let z = -22; z < 26; z += 8) area.lamp(13.2, 0.8, z, { power: 4.5, reach: 6, flicker: true });

  // 초가마을
  const houses: [number, number, number][] = [[-27, -10, 1.35], [-31, 8, 1.75], [-22, 23, 2.35], [-46, -4, 1.5], [-49, 16, 1.9], [-38, -25, 0.9]];
  houses.forEach(([x, z, turn]) => {
    const height = Y + (x < -44 ? 1 : 0);
    area.place(node('gassho'), x, height, z, turn);
    if (x > -40) area.box(x, z, 5.6, 5.2, turn);
    area.lamp(x + Math.sin(turn) * 6.2, height + 2.2, z + Math.cos(turn) * 6.2, { power: 9, reach: 9, color: '#ffb45e' });
  });

  // 숲
  const pines: [number, number, number, number, number][] = [];
  for (let k = 0; k < 130; k++) {
    const x = -96 + random() * 192;
    const z = -30 + random() * 126;
    const inside = x > -42 && x < 34 && z < 33;
    if (inside || Math.hypot(x + 47, z - 6) < 14) continue;
    pines.push([x, area.terrain.heightAt(area.at(x, 0, z).x, area.at(x, 0, z).z) - 0.15, z, random() * 6, 0.8 + random() * 0.9]);
  }
  for (const [x, z] of [[-12, -23], [-15, -26], [10, -25], [-14, 27], [-11, 29], [11, 28]] as const) pines.push([x, Y, z, x, 0.75]);
  area.many(snowyPine(prop), pines);

  // 유빙
  const floes: { x: number; z: number; r: number; turn: number; push: number }[] = [];
  for (let k = 0; k < 230; k++) {
    const x = -90 + random() * 180;
    const z = -44 - random() * 110;
    if (Math.abs(x + 14) < 5 && z > -52) continue;
    floes.push({ x, z, r: 0.9 + random() * 2.6, turn: random() * 6, push: 0 });
  }
  const shape = lump(prop, '#dfeefa', 'snow', 0.22);
  const ice = new InstancedMesh(shape.geometry, prop, floes.length);
  ice.frustumCulled = false;
  ice.receiveShadow = true;
  area.group.add(ice);
  const matrix = new Matrix4();
  const turn = new Quaternion();
  const up = new Vector3(0, 1, 0);
  const lay = (time: number) => {
    floes.forEach(({ x, z, r, turn: a, push }, i) => {
      matrix.compose(new Vector3(x + push * Math.sin(a), 0.02 + 0.05 * Math.sin(time * 0.8 + x), z + push * Math.cos(a) * 0.4), turn.setFromAxisAngle(up, a + push * 0.3), new Vector3(r, r * 0.7, r));
      ice.setMatrixAt(i, matrix);
    });
    ice.instanceMatrix.needsUpdate = true;
  };
  lay(0);

  gateway(area, 5.6, 28.4, Math.PI + 0.35, Y);
  const snowfall = falling(area, 'snow');
  snowfall.level = 0.55;

  // 놀거리
  area.doing({
    id: 'snow/festival',
    label: '눈조각 축제 구경하기',
    at: [0, Y, -9.6],
    reach: 2.6,
    places: [
      { at: [-0.42, Y, -10], heading: Math.PI },
      { at: [0.42, Y, -10], heading: Math.PI },
    ],
    view: { eye: [3.2, 2.3, -4.6], look: [-0.5, 2.6, -13] },
    line: '집채만 한 눈 양이 두 사람을 내려다봐요.',
    steps: [
      { label: '눈 만져 보기', line: '꽁꽁 얼어서 유리처럼 반들반들해요.', clip: 'reach', wait: 1.6 },
      { label: '작은 눈조각 고르기', game: choose('우리도 하나 만들어 볼까요?', [{ name: '아기 양', note: '귀가 제일 어려워요' }, { name: '하트', note: '둘이 반씩 깎아요' }, { name: '눈사람 둘', note: '목도리까지 똑같이' }]), line: (result) => `${josa(result, '을/를')} 만들기로 했어요.` },
      { label: '같이 깎기', game: trace('눈조각 깎기', '점선을 따라 끝까지 그어요.', '다 깎았어요', heart, '#4a7fb5'), line: '눈가루가 날리고, 모양이 드러났어요.', clip: 'reach', hearts: true, sound: 'sparkle' },
      { label: '뜨거운 옥수수 수프 마시기', line: '두 손으로 컵을 감싸면 손끝이 녹아요.', item: 'cup', clip: 'reach', wait: 2 },
      { label: '밤하늘 올려다보기', line: '축제의 마지막에 불꽃이 올라요.', item: 'none', wait: 5, view: { eye: [2.2, 1.2, -5.2], look: [-1.5, 9.5, -20] }, run: () => [0, 1, 2, 3].forEach((k) => setTimeout(() => firework(area, [-22 + k * 14, 0, -70], 46 + k * 3, 700 + k), k * 900)) },
    ],
    finish: '눈의 도시에서 보낸 첫날이에요.',
  });

  let lit = 0;
  const mine = area.place(node('snow-candle'), 12.35, Y, 6.2, -Math.PI / 2 - 0.4, 1.25);
  mine.visible = false;
  const glow = area.lamp(12.2, 0.7, 6.2, { power: 0, reach: 5, flicker: true, always: true });
  area.doing({
    id: 'snow/canal',
    label: '운하에 눈 촛대 놓기',
    at: [11.2, Y, 6.2],
    places: [
      { at: [11.25, Y, 5.85], heading: 1.35 },
      { at: [11.25, Y, 6.65], heading: 1.75 },
    ],
    view: { eye: [8.6, 1.9, 2.8], look: [14, 0.9, 8.2] },
    line: '운하를 따라 작은 촛불이 끝없이 이어져요.',
    steps: [
      { label: '눈 뭉쳐 촛대 만들기', line: '양동이에 눈을 꾹꾹 눌러 담고 뒤집었어요.', clip: 'reach', sound: 'thud', wait: 1.6, run: () => (mine.visible = true) },
      { label: '초에 불 붙이기', game: timing({ title: '촛불 켜기', guide: '바람이 잦아든 순간에 눌러요.', button: '불 붙이기', rounds: 2 }), line: '작은 불꽃이 눈 속에서 살아났어요.', clip: 'reach', sound: 'sparkle', hearts: true, run: () => (lit = 1) },
      { label: '소원 한 줄 적기', game: write('촛불에 담고 싶은 말을 적어요', '촛불에 담기'), line: (result) => `“${result}”`, wait: 2 },
      { label: '운하 바라보기', line: '물 위에 불빛이 두 줄로 흔들려요.', wait: 3, view: { eye: [12.2, 2.3, 13.5], look: [17.5, 0.5, -4] } },
    ],
    finish: '우리 촛불은 밤새 켜 둘게요.',
    reset: () => {
      lit = 0;
      mine.visible = false;
    },
  });

  area.doing({
    id: 'snow/gassho',
    label: '초가집 툇마루에 앉기',
    at: [-20.7, Y, -8.6],
    reach: 2.4,
    places: [
      { at: spot(-27, -10, 1.35, 0.35, 4.55, Y + 0.46), heading: 1.35, clip: 'sit' },
      { at: spot(-27, -10, 1.35, -0.35, 4.55, Y + 0.46), heading: 1.35, clip: 'sit' },
    ],
    view: { eye: [-18.4, 1.7, -6.6], look: [-22.8, 1.35, -9.6] },
    line: '눈이 어깨 높이까지 쌓인 마을이에요.',
    steps: [
      { label: '집마다 불 켜기 기다리기', line: '하나, 둘, 셋. 온 마을의 창에 불이 들어왔어요.', sound: 'sparkle', wait: 3, view: { eye: [-13, 6.4, 13], look: [-33, 2.6, -2] } },
      { label: '따뜻한 감주 나눠 마시기', line: '달고 따뜻해서 콧등까지 녹아요.', item: 'cup', clip: 'reach', wait: 1.8, view: { eye: [-18.4, 1.7, -6.6], look: [-22.8, 1.35, -9.6] } },
      { label: '지붕의 눈 떨어지는 소리 듣기', line: '스르륵, 쿵. 둘 다 깜짝 놀랐어요.', sound: 'thud', wait: 2, hearts: true, run: () => (snowfall.level = 1) },
      { label: '눈 오는 마을 바라보기', line: '말소리도 발소리도 눈이 다 삼켜요.', item: 'none', wait: 3 },
    ],
    finish: '초가지붕 아래에서 네 번째 밤이 지나가요.',
    reset: () => (snowfall.level = 0.55),
  });

  // 쇄빙선
  const ship = node('icebreaker');
  let bow = 0;
  const wake = new Vector3();
  area.add(
    new Ride(area, {
      id: 'snow/icebreaker',
      label: '유빙을 가르는 배 타기',
      at: [-14, Y, -30],
      reach: 3,
      exit: { at: [-14, Y, -29.4], heading: 0 },
      vehicle: ship,
      path: [[-14, 0, -46], [-14, 0, -62], [2, 0, -84], [34, 0, -92], [46, 0, -112], [22, 0, -128], [-18, 0, -122], [-44, 0, -100], [-40, 0, -74], [-18, 0, -60], [-14, 0, -50]],
      seconds: 64,
      seats: [
        { at: [0.35, 1.3, 5.9], clip: 'idle' },
        { at: [-0.35, 1.3, 5.9], clip: 'idle' },
      ],
      sway: (time) => [0.05 * Math.sin(time * 0.9), 0.012 * Math.sin(time * 0.7)],
      line: '두꺼운 옷을 여미고 앞 갑판에 섰어요.',
      start: '출항하기',
      views: [
        { until: 0.14, eye: [9, 6.5, 19], look: [0, 1.6, 3] },
        { until: 0.42, eye: [2.6, 3.6, 0.6], look: [-0.4, 1.8, 11] },
        { until: 0.68, eye: [-3.4, 2.7, 11.5], look: [0.6, 2, 4.4] },
        { until: 1, eye: [0.2, 5.2, -2.5], look: [0, 1.2, 14] },
      ],
      notes: [
        { when: 0.03, line: '뱃고동을 울리고 얼음 바다로 나가요.', run: () => sound.horn() },
        { when: 0.16, line: '쩌저적, 배가 얼음을 깨고 지나가요.', sound: 'clack' },
        { when: 0.42, line: '깨진 얼음 사이로 검푸른 물이 보여요.', sound: 'thud' },
        { when: 0.6, line: '저기, 얼음 위에서 바다표범이 자고 있어요.' },
        { when: 0.84, line: '멀리 마을의 불빛이 돌아와요.' },
      ],
      tools: [{ icon: 'camera', label: '손 흔들기', act: () => {}, clip: 'wave' }],
      finish: '얼음 바다를 한 바퀴 돌아왔어요.',
      update: (dt, t, moving) => {
        bow = moving ? Math.min(1, bow + dt) : Math.max(0, bow - dt);
        ship.getWorldPosition(wake);
        const at = area.local(wake);
        for (const floe of floes) {
          const near = Math.hypot(floe.x - at.x, floe.z - at.z);
          const goal = near < 7 + floe.r ? 7 + floe.r - near : 0;
          floe.push += (goal - floe.push) * (1 - Math.exp(-(goal > floe.push ? 3 : 0.12) * dt));
        }
        void t;
      },
    }),
  );

  // 부두
  const pier = new Shape();
  for (let k = 0; k < 9; k++) pier.box([-14, Y - 0.12, -31.5 - k * 0.92], [3, 0.16, 0.86], k % 2 ? '#8a6f56' : '#7b624c', 'wood');
  for (const [x, z] of [[-15.6, -32], [-12.4, -32], [-15.6, -38.6], [-12.4, -38.6]]) pier.cone([x, -3, z], 0.16, 0.14, 4.4, 8, (h) => (h > 0.96 ? '#eef3fa' : '#5d4a3c'), 'bark');
  const planks = pier.mesh(prop);
  planks.castShadow = planks.receiveShadow = true;
  area.group.add(planks);
  area.lamp(-12.4, 2.4, -33, { power: 9, reach: 9 });

  area.onUpdate((dt, time) => {
    glow.power += (lit * 6 - glow.power) * (1 - Math.exp(-3 * dt));
    lay(time);
  });
};

/** 건물을 기준으로 한 자리를 나라의 좌표로 바꾼다. */
function spot(x: number, z: number, turn: number, dx: number, dz: number, y: number): [number, number, number] {
  return [x + dx * Math.cos(turn) + dz * Math.sin(turn), y, z - dx * Math.sin(turn) + dz * Math.cos(turn)];
}
