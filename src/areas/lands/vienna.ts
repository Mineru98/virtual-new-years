import type { Object3D } from 'three';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import type { Area } from '../area';
import { bulbs, crowd, falling, gateway } from '../decor';
import { lump, Shape, snowyPine } from '../plants';
import { Ride } from '../ride';
import { beside, passage, passing, paved, railing, row, scatter, show, skyline, streetLamps, within, Y } from '../scape';

/** 극장 안의 무도회장, 창이 따뜻한 카페하우스, 불 켜진 광장의 얼음길과 새해 시장 */
export default async (area: Area): Promise<void> => {
  const [city, stalls] = await Promise.all([area.model('vienna'), area.model('prague')]);
  const node = (name: string) => (city.get(name) ?? stalls.get(name)) as Object3D;
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, timing, mix, rhythm } = games(sound);

  area.hour = 17 * 60 + 46;
  area.arrive = [0, 20, Math.PI];
  area.walk = [[-40, 40, -11, 27], [-9.8, 9.8, -34.6, -18.4]];
  area.floor = 'stone';
  area.flight = { from: [-130, 64, 90], to: [120, 40, 60], eye: [3, 5, 32] };

  area.ground({
    width: 200,
    depth: 200,
    height: () => Y,
    paint: (x, z) => {
      if (within(x, z, [-100, 100, 27.5, 36], 0.6) > 0.5) return { color: '#5b5f68', layer: 'asphalt' };
      if (within(x, z, [12, 38, -6, 14], 2.4) > 0.3) return { color: '#dfe8f4', layer: 'snow' };
      const drift = Math.max(within(x, z, [-100, -40.5, -60, 27], 2), within(x, z, [40.5, 100, -60, 27], 2), within(x, z, [-100, 100, -100, -40], 2), within(x, z, [-100, 100, 37, 100], 2));
      return drift > 0.5 ? { color: '#e6edf7', layer: 'snow' } : paved(Math.abs(x) < 3.4 ? '#b9b0a4' : '#9d9790');
    },
  });

  // 극장. 앞쪽 회랑으로 들어가면 뒤에 무도회장이 있다.
  const front: [number, number, number] = [0, -14.6, 0];
  area.place(node('opera-front'), 0, Y, front[1], 0);
  area.box(0, -16.4, 12.3, 2.2);
  area.deck(0, -12.2, 6.9, 0.95, Y + 0.45);
  area.deck(0, -11, 6.9, 0.55, Y, 0.45, Math.PI);
  const hall: [number, number, number] = [0, -26.4, 0];
  area.place(node('ball-hall'), hall[0], Y, hall[1], 0);
  const shell = new Shape();
  const cream = '#d9cdb4';
  shell.box([-12.4, Y - 0.2, -26.4], [0.3, 10.4, 16.8], cream, 'stone').box([12.4, Y - 0.2, -26.4], [0.3, 10.4, 16.8], cream, 'stone').box([0, Y - 0.2, -34.8], [25.1, 10.4, 0.3], cream, 'stone').box([0, Y + 9.7, -26.4], [25.4, 0.5, 17.2], '#7f8f86', 'metal');
  for (let k = 0; k < 5; k++) for (const x of [-12.6, 12.6]) shell.box([x, Y + 2.2, -20.4 - k * 3], [0.12, 4.4, 1.3], '#ffdf9e', 'none');
  show(area, shell);
  for (const [x, z] of [[-10.12, 4.5], [-10.12, 1], [-10.12, -2.5], [10.12, 4.5], [10.12, 1], [10.12, -2.5], [-10.12, -6.12], [-6, -6.12], [-2, -6.12], [2, -6.12], [6, -6.12], [10.12, -6.12]]) area.post(x, z + hall[1], 0.35);
  area.box(0, hall[1] - 6.4, 3.4, 1.8);
  for (const x of [-11.5, 11.5]) area.box(x, hall[1] + 1, 0.5, 2.8);
  area.cage = [[-11.6, 11.6, -34, -18.8, 8.6]];
  for (const x of [-7, 0, 7]) area.lamp(x, 6.4, -26.4, { color: '#ffd9a0', power: 34, reach: 15, always: true });
  area.lamp(0, 3, -31.6, { color: '#ffcf96', power: 16, reach: 10, always: true });
  passage(area, { label: '무도회장 들어가기', at: [0, Y, -12.4], reach: 2.6, to: [0, Y, -20.2], heading: Math.PI, line: '문이 열리자 바이올린 소리가 쏟아져요.' });
  passage(area, { label: '광장으로 나가기', at: [0, Y, -18.8], reach: 1.9, to: [0, Y, -9.6], heading: 0 });
  area.bench({ id: 'vienna-sofa-a', label: '소파에 앉기', seats: [[-11.45, -23.32], [-11.45, -23.98]], y: Y + 0.42, heading: Math.PI / 2, distance: 4 });
  area.bench({ id: 'vienna-sofa-b', label: '소파에 앉기', seats: [[11.45, -23.98], [11.45, -23.32]], y: Y + 0.42, heading: -Math.PI / 2, distance: 4 });
  // 함께 도는 손님들
  const couples = [0, 1, 2, 3, 4].map((k) => {
    const pair = crowd(area, [[-0.28, 0, 0, Math.PI / 2], [0.28, 0, 0, -Math.PI / 2]], { bounce: 0.01, beat: 1, coats: [['#23262e', '#c84a5e'], ['#2b3040', '#e8c9a0'], ['#23262e', '#7f9fd0'], ['#33303a', '#f0e6da'], ['#23262e', '#8fc0a0']][k], seed: 30 + k });
    return pair;
  });
  let waltz = 0;
  area.onUpdate((_, time) => {
    couples.forEach((pair, k) => {
      const a = time * (waltz ? 0.3 : 0.2) + (k / 5) * Math.PI * 2;
      pair.position.set(Math.cos(a) * 8, Y + 0.02 * Math.abs(Math.sin(time * 3.2 + k)), hall[1] + 1.2 + Math.sin(a) * 4.7);
      pair.rotation.y = -a - time * 1.1;
    });
  });

  // 카페하우스
  const cafe = new Shape();
  cafe.box([-29, Y, -7], [18, 11, 6], '#e9d9b8', 'stone').box([-29, Y + 11, -7], [18.6, 0.5, 6.6], '#cbb98f', 'stone').box([-29, Y + 11.5, -7], [17, 2.2, 5], '#6f7f80', 'shingle').box([-29, Y + 4.1, -3.9], [18.2, 0.3, 0.5], '#cbb98f', 'stone');
  for (let k = 0; k < 5; k++) for (const y of [5.2, 8.4]) cafe.box([-36.2 + k * 3.6, Y + y - 0.15, -3.96], [1.7, 2.4, 0.12], '#cbb98f', 'stone');
  for (let k = 0; k < 8; k++) cafe.box([-36.4 + k * 2.1, Y + 3.0, -2.9], [2.08, 0.08, 2.3], k % 2 ? '#fbf3e2' : '#8f2f3a', 'fabric');
  cafe.box([-29, Y, -3.95], [17.4, 0.7, 0.2], '#5a3b2a', 'wood');
  for (let k = 0; k < 9; k++) cafe.box([-37.4 + k * 2.1, Y + 0.7, -3.95], [0.16, 2.3, 0.2], '#5a3b2a', 'wood');
  show(area, cafe);
  const glass = new Shape();
  for (let k = 0; k < 8; k++) glass.box([-36.35 + k * 2.1, Y + 0.7, -3.98], [1.94, 2.3, 0.1], '#ffcf8a', 'none');
  for (let k = 0; k < 5; k++) for (const y of [5.2, 8.4]) glass.box([-36.2 + k * 3.6, Y + y, -3.92], [1.3, 2.1, 0.12], k % 2 ? '#ffd9a0' : '#e8b878', 'none');
  show(area, glass, 0.26);
  area.box(-29, -7, 9, 3.2);
  const board = area.sign('카페하우스', { width: 4, height: 0.62, back: '#5a2430', color: '#ffe6b8' });
  board.position.set(-29, Y + 3.62, -3.58);
  area.group.add(board);
  const tables: [number, number][] = [[-35, -1.2], [-31, -1.2], [-27, -1.2], [-23, -1.2]];
  area.many(node('coffee-table'), tables.map(([x, z]) => [x, Y, z] as const));
  for (const [x, z] of tables) area.box(x, z, 0.85, 0.4);
  for (const x of [-33, -25]) area.lamp(x, 2.6, -1.6, { color: '#ffb870', power: 13, reach: 8 });
  crowd(area, [[-35.62, Y, -1.2, Math.PI / 2], [-34.38, Y, -1.2, -Math.PI / 2], [-23.62, Y, -1.2, Math.PI / 2], [-22.38, Y, -1.2, -Math.PI / 2]], { pose: 'sit', bounce: 0.01, beat: 0.5, seed: 5 });
  const cake = new Shape();
  for (const dx of [-0.24, 0.24]) cake.cone([-31 + dx, Y + 0.724, -1.08], 0.11, 0.13, 0.015, 14, () => '#ffffff', 'none').box([-31 + dx, Y + 0.74, -1.08], [0.13, 0.08, 0.09], '#4a2418', 'none').box([-31 + dx, Y + 0.82, -1.08], [0.13, 0.012, 0.09], '#2e140d', 'none').ball([-31 + dx + 0.09, Y + 0.76, -1.03], 0.035, 0.7, () => '#fffaf0', 'none', 4, 7, 0.1);
  const slices = show(area, cake);
  slices.visible = false;

  // 시청과 얼음길
  const cityHall = new Shape();
  const stone = '#b9ab98';
  cityHall.box([25, Y, -19], [32, 11, 7], stone, 'stone').box([25, Y + 11, -19], [32.6, 0.6, 7.6], '#a2937f', 'stone').box([25, Y, -17.4], [7, 22, 6], stone, 'stone').cone([25, Y + 22, -17.4], 3.6, 0.1, 9, 4, () => '#5f7a70', 'metal');
  for (const x of [11.4, 38.6]) cityHall.box([x, Y, -17.4], [3.6, 14.5, 5], stone, 'stone').cone([x, Y + 14.5, -17.4], 2.2, 0.05, 6, 4, () => '#5f7a70', 'metal');
  for (let k = 0; k < 9; k++) cityHall.cone([11 + k * 3.5, Y + 11.6, -15.8], 0.3, 0.02, 1.8, 5, () => '#a2937f', 'stone');
  show(area, cityHall);
  const lit = new Shape();
  for (let k = 0; k < 7; k++) for (const y of [1.2, 6]) if (Math.abs(k - 3) > 0.6) lit.box([14.2 + k * 3.6, Y + y, -15.44], [1.7, 3.4, 0.1], '#ffd08a', 'none');
  for (const y of [4, 9, 14]) lit.box([25, Y + y, -14.34], [2.6, 3.6, 0.1], '#ffd9a0', 'none');
  lit.cone([25, Y + 18.4, -14.36], 1.4, 1.4, 0.02, 20, () => '#fff0cc', 'none');
  show(area, lit, 0.6);
  area.box(25, -18, 17, 4.4);
  // 얼음길은 둥글게 이어진 띠이다.
  const ring = (t: number, off = 0): [number, number] => {
    const a = t * Math.PI * 2;
    return [25 + Math.cos(a) * (9.4 + off) + 1.6 * Math.cos(2 * a), 3.6 + Math.sin(a) * (6.4 + off)];
  };
  const ice = new Shape();
  for (let k = 0; k < 64; k++) {
    const [x, z] = ring(k / 64);
    const [nx, nz] = ring((k + 1) / 64);
    ice.box([(x + nx) / 2, Y + 0.012, (z + nz) / 2], [3.2, 0.03, Math.hypot(nx - x, nz - z) + 0.34], '#bfe0f2', 'none', Math.atan2(nx - x, nz - z));
  }
  show(area, ice);
  railing(area, Array.from({ length: 33 }, (_, k) => ring(k / 32, 2.1)), { tall: 0.8, color: '#8a5a3c', gap: 2 });
  area.many(snowyPine(prop, 0.7), [[25, Y, 3.6, 0, 1.5], [22.2, Y, 2.6, 1, 0.8], [28, Y, 4.4, 2, 0.9]]);
  area.post(25, 3.6, 2.6);
  for (const [x, z] of [[17, -2], [33, -2], [17, 9], [33, 9]] as const) area.lamp(x, 4, z, { color: '#ffe2b0', power: 15, reach: 12 });
  bulbs(area, [0, 1, 2, 3, 4, 5, 6, 7].map((k) => {
    const [x, z] = ring(k / 8, 2.1);
    return [[25, Y + 8, 3.6], [x, Y + 3.4, z], 0.6] as const;
  }), { colors: ['#ffe2a8', '#ff9a7a', '#a8d0ff'] });
  const masts = new Shape().cone([25, Y, 3.6], 0.08, 0.05, 8, 7, () => '#5d4736', 'wood');
  for (let k = 0; k < 8; k++) {
    const [x, z] = ring(k / 8, 2.1);
    masts.cone([x, Y, z], 0.06, 0.05, 3.4, 6, () => '#5d4736', 'wood');
  }
  show(area, masts);
  const skaters = [0, 1, 2, 3].map((k) => crowd(area, [[0, 0, 0, 0]], { hats: true, bounce: 0.02, beat: 1.6, seed: 40 + k }));
  skaters.forEach((group, k) => passing(area, group, Array.from({ length: 24 }, (_, i) => { const [x, z] = ring(i / 24, k % 2 ? 1.2 : -1.2); return [x, Y + 0.04, z] as const; }), 2.3 + k * 0.35, { start: 0.2 + k * 0.21 }));
  const blades = new Shape();
  for (const x of [-0.36, 0.36]) for (const dx of [-0.13, 0.13]) blades.box([x + dx, 0.0, 0.03], [0.03, 0.05, 0.34], '#dfe6ee', 'metal');
  area.add(
    new Ride(area, {
      id: 'vienna/skate',
      label: '스케이트 신기',
      at: [25, Y, 12.6],
      reach: 3,
      exit: { at: [25, Y, 14.4], heading: 0 },
      vehicle: blades.mesh(prop),
      path: Array.from({ length: 24 }, (_, i) => { const [x, z] = ring((0.25 + i / 24) % 1); return [x, Y + 0.04, z] as const; }),
      loop: true,
      seconds: 30,
      seats: [
        { at: [0.36, 0.05, 0], clip: 'skate' },
        { at: [-0.36, 0.05, 0], clip: 'skate' },
      ],
      sway: (time) => [0, 0.07 * Math.sin(time * 2.6)],
      line: '끈을 꽉 묶었어요. 난간을 잡고 일어서요.',
      start: '손잡고 달리기',
      views: [
        { until: 0.25, eye: [2.6, 1.7, 4.2], look: [0, 0.95, 0] },
        { until: 0.55, eye: [-0.9, 2, -4.4], look: [0.2, 1, 4] },
        { until: 0.8, eye: [-2.2, 1.3, 3.8], look: [0, 0.9, 0] },
        { until: 1, eye: [3.4, 3, 5], look: [0, 0.8, 0] },
      ],
      notes: [
        { when: 0.05, line: '왼발, 오른발, 왼발…', sound: 'whoosh' },
        { when: 0.3, line: '시청 창문마다 불이 켜져 있어요.' },
        { when: 0.55, line: '속도가 붙었어요! 목도리가 뒤로 날려요.', sound: 'whoosh' },
        { when: 0.85, line: '한 바퀴를 넘어지지 않고 돌았어요.', sound: 'cheer' },
      ],
      tools: [{ icon: 'hand', label: '손 흔들기', act: () => {}, clip: 'wave' }],
      finish: '따뜻한 과일차로 손을 녹여요.',
    }),
  );

  // 새해 시장
  const booths = [...row(area, [node('xmas-stall')], { from: [-12, 17], step: [-6, 0], count: 4, heading: Math.PI, solid: [1.9, 0.9], colors: ['#ffffff', '#ffe2d6', '#e4f2e0'] }), ...row(area, [node('xmas-stall')], { from: [-15, 8.4], step: [-6, 0], count: 3, heading: 0, solid: [1.9, 0.9] })];
  booths.forEach((booth) => area.lamp(...beside(booth, 0, 1.6, Y + 2.4), { power: 8, reach: 7 }));
  bulbs(area, [[[-9, 4.4, 12.6], [-19, 4.7, 12.6], 0.7], [[-19, 4.7, 12.6], [-32, 4.4, 12.6], 0.8]], { colors: ['#ffd08a', '#ff8a7a'] });
  const pigs = new Shape();
  const pig = (x: number, y: number, z: number, s: number, tint: string) => {
    pigs.ball([x, y + 0.09 * s, z], 0.1 * s, 0.85, () => tint, 'none', 6, 10, 0).ball([x, y + 0.15 * s, z + 0.075 * s], 0.065 * s, 0.95, () => tint, 'none', 5, 9, 0).cone([x, y + 0.13 * s, z + 0.13 * s], 0.026 * s, 0.026 * s, 0.03 * s, 8, () => '#e88aa0', 'none');
    for (const dx of [-0.045, 0.045]) pigs.cone([x + dx * s, y + 0.19 * s, z + 0.07 * s], 0.02 * s, 0.002, 0.04 * s, 4, () => '#e88aa0', 'none').cone([x + dx * s, y, z + 0.04 * s], 0.02 * s, 0.02 * s, 0.05 * s, 6, () => tint, 'none').cone([x + dx * s, y, z - 0.04 * s], 0.02 * s, 0.02 * s, 0.05 * s, 6, () => tint, 'none');
  };
  const [counterX, , counterZ] = beside(booths[0], 0, 0.78);
  ['#f7b9c8', '#ffd98a', '#f4a0b5', '#cfe6b0', '#f7b9c8'].forEach((tint, k) => pig(counterX - 0.9 + k * 0.45, Y + 0.98, counterZ, 0.9 + (k % 2) * 0.35, tint));
  show(area, pigs.box([counterX, Y + 0.975, counterZ], [2.6, 0.008, 0.5], '#8f2f3a', 'fabric'));
  area.many(snowyPine(prop, 0.8), [[-37.5, Y, 20, 0, 0.9], [-8, Y, 21, 1, 0.8], [8, Y, -8, 2, 0.8], [-8, Y, -8, 3, 0.8], [38, Y, 18, 4, 1], [-38, Y, 6, 2, 0.8], ...scatter(area, 40, [-98, 98, 40, 98], () => false, 8, [0.9, 1.7])]);
  area.many(lump(prop, '#edf3fb', 'snow', 0.5), [[12, Y, 16, 0, 1.4], [38, Y, -3, 1, 1.5], [-39, Y, 13, 2, 1.4], [6.6, Y, 24, 3, 1]]);

  // 전차와 둘레의 건물
  const tram = node('tram');
  passing(area, tram, [[-90, Y, 30.6], [0, Y, 30.6], [90, Y, 30.6], [110, Y - 8, 60], [0, Y - 14, 90], [-110, Y - 8, 60]], 5.4, { start: 0.12 });
  const rails = new Shape();
  for (const z of [29.9, 31.3]) rails.box([0, Y + 0.005, z], [196, 0.02, 0.09], '#8b929c', 'metal');
  show(area, rails);
  row(area, [node('old-house')], { from: [-36, 42], step: [7.4, 0], count: 11, heading: Math.PI, colors: ['#ffffff', '#fff0cf', '#dfeadb', '#ffe0d2'] });
  skyline(area, [[-58, -22, 18, 15], [-62, -2, 16, 13], [-58, 18, 16, 14], [60, -18, 18, 14], [62, 2, 16, 16], [58, 22, 16, 13], [-34, -46, 20, 15], [32, -46, 20, 16], [0, -52, 18, 13]], { wall: '#8d8371', light: '#ffd9a0' });
  streetLamps(area, [[-6, -6], [6, -6], [-6, 6], [6, 6], [-6, 22], [6, 22], [-20, 24], [22, 24]], { color: '#ffdca8' });
  crowd(area, [[-16.4, Y, 14, 0.2], [-19, Y, 13.8, 0.3], [-24.8, Y, 13.6, -0.2], [-20.6, Y, 11.4, 3], [3.4, Y, -7.6, 3], [4.4, Y, -7.8, -2.9], [12.4, Y, 14, 1.9], [13.2, Y, 15, 1.7], [-27.6, Y, 11.6, 2.9]], { hats: true, bounce: 0.02, beat: 0.7, seed: 8 });
  gateway(area, 9.4, 17.4, Math.PI + 0.8, Y);
  const snow = falling(area, 'snow', 260);
  snow.level = 0.5;

  area.doing({
    id: 'vienna/ball',
    label: '왈츠 추기',
    at: [0, Y, -24.6],
    reach: 3.4,
    places: [
      { at: [-0.34, Y, -25.4], heading: Math.PI / 2 },
      { at: [0.34, Y, -25.4], heading: -Math.PI / 2 },
    ],
    view: { eye: [1.6, 1.85, -22.1], look: [-0.1, 1.6, -26.4], still: true },
    line: '악단이 활을 들었어요. 바닥의 별 무늬 한가운데에 서요.',
    steps: [
      { label: '신청하기', line: '“한 곡 추시겠어요?” 장갑 낀 손을 내밀어요.', clip: 'bow', wait: 3 },
      { label: '박자 맞추기', game: rhythm({ title: '쿵 짝 짝', guide: '첫 박은 왼쪽, 나머지는 오른쪽이에요.', lanes: 3, notes: Array.from({ length: 18 }, (_, k): [number, number, number] => [1.3 + k * 0.48, k % 3, [196, 330, 392][k % 3]]) }), line: (result) => `${result.split('/')[0]}박을 맞췄어요. 발을 한 번도 안 밟았어요.`, wait: 1.4, run: () => { waltz = 1; sound.play('waltz'); } },
      { label: '한 바퀴 돌기', line: '하나 둘 셋, 하나 둘 셋. 샹들리에가 함께 돌아요.', clip: 'cheer', hearts: true, wait: 4, view: { eye: [-3.4, 1.3, -23.2], look: [0, 2.2, -26], still: true } },
      { label: '자정 기다리기', line: '벽시계가 열두 번 울려요. 모두가 서로에게 인사해요.', clip: 'cheer', sound: 'bell', hearts: true, wait: 4, view: { eye: [0.5, 1.5, -22.2], look: [0, 3.2, -30], still: true }, run: () => [0, 1, 2, 3].forEach((k) => setTimeout(() => sound.bell(0.7), k * 800)) },
    ],
    finish: '음악이 멎어도 발끝이 셋을 세고 있어요.',
    reset: () => {
      waltz = 0;
      sound.play(null);
    },
  });

  area.doing({
    id: 'vienna/cafe',
    label: '창가 자리에 앉기',
    at: [-31, Y, 0.2],
    reach: 2,
    places: [
      { at: [-31.62, Y + 0.43, -1.2], heading: Math.PI / 2, clip: 'sit' },
      { at: [-30.38, Y + 0.43, -1.2], heading: -Math.PI / 2, clip: 'sit' },
    ],
    view: { eye: [-30.7, 1.7, 1.9], look: [-31, 1.15, -2.2] },
    line: '은쟁반에 물 한 잔이 먼저 나와요.',
    steps: [
      { label: '커피 고르기', game: choose('어떤 커피로 할까요?', [{ name: '우유 거품 커피', note: '반은 커피, 반은 거품' }, { name: '크림 얹은 커피', note: '차가운 크림이 산처럼' }, { name: '뜨거운 초콜릿', note: '커피가 싫은 날에' }]), line: (result) => `${josa(result, '이/가')} 나왔어요.`, item: 'cup', sound: 'pour', wait: 1.8 },
      { label: '케이크 자르기', line: '초콜릿 케이크 사이에 살구 잼이 숨어 있어요.', clip: 'reach', sound: 'ornament', wait: 2, run: () => (slices.visible = true), view: { eye: [-30.2, 1.6, 0.6], look: [-31, 1.05, -1.6] } },
      { label: '크림 한 입 건네기', line: '코끝에 크림이 묻었어요. 말해 줄까요, 말까요?', item: 'fork', clip: 'reach', hearts: true, wait: 2.4 },
      { label: '신문 별자리 읽기', game: choose('새해 첫 별자리 한 줄', [{ name: '오래 걷는 날', note: '길을 잃어도 좋아요' }, { name: '달콤한 날', note: '디저트는 두 개' }, { name: '춤추는 날', note: '발을 밟아도 웃어요' }]), line: (result) => `오늘은 ‘${result}’이래요.` },
    ],
    finish: '한 시간이 십 분처럼 지나갔어요.',
    reset: () => (slices.visible = false),
  });

  const [shopX, , shopZ] = beside(booths[0], 0, 1.9);
  area.doing({
    id: 'vienna/market',
    label: '행운 장식 고르기',
    at: [shopX, Y, shopZ - 0.6],
    reach: 2,
    places: [
      { at: [shopX + 0.4, Y, shopZ], heading: 0 },
      { at: [shopX - 0.4, Y, shopZ], heading: 0 },
    ],
    view: { eye: [shopX - 1.7, 1.75, shopZ - 3.6], look: [shopX + 0.2, 1.35, shopZ + 1] },
    line: '진열대에 손톱만 한 분홍 돼지가 가득해요.',
    steps: [
      { label: '장식 고르기', game: choose('무엇을 건넬까요?', [{ name: '분홍 돼지', note: '넉넉한 한 해' }, { name: '네 잎 토끼풀', note: '뜻밖의 행운' }, { name: '굴뚝 청소부', note: '나쁜 일을 쓸어 내요' }, { name: '말발굽', note: '행운이 달려와요' }]), line: (result) => `${josa(result, '을/를')} 손바닥에 올려 줬어요.`, clip: 'reach', sound: 'ornament', wait: 1.8 },
      { label: '서로 바꾸기', line: '새해에는 산 행운보다 받은 행운이 더 세대요.', clip: 'reach', hearts: true, wait: 2.2, view: { eye: [shopX + 1.6, 1.5, shopZ + 0.2 - 2.6], look: [shopX, 1.25, shopZ + 0.4] } },
      { label: '따뜻한 과일차 사기', game: mix('과일차 만들기', '세 가지를 골라요.', [{ name: '사과', color: '#d85a4a' }, { name: '오렌지', color: '#f0a03c' }, { name: '계피', color: '#a8623a' }, { name: '정향', color: '#5d4736' }, { name: '베리', color: '#8a3a6a' }], 3, '데우기'), line: '컵이 따뜻해서 두 손으로 감싸요.', item: 'cup', sound: 'pour', wait: 2 },
      { label: '전차 종소리 세기', game: timing({ title: '땡땡 전차', guide: '종이 울릴 때 눌러요.', button: '땡', rounds: 3, pace: 1.4 }), line: (result) => `${result.split('/')[0]}번 맞췄어요. 전차가 지나가며 손을 흔들어 줘요.`, clip: 'wave' },
    ],
    finish: '주머니 속 돼지를 만지작거리며 걸어요.',
  });
};
