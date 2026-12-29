import type { Object3D } from 'three';
import { games } from '../../ui/games';
import { auldLangSyne } from '../../core/songs';
import { josa } from '../../ui/josa';
import type { Area } from '../area';
import { bulbs, crowd, falling, gateway, glimmer, recolor } from '../decor';
import { bush, roundTree, Shape } from '../plants';
import { beside, hills, passing, paved, railing, row, scatter, show, skyline, stoneWall, streetLamps, within, Y } from '../scape';

/** 빛나는 나무 정원과 장식차가 지나가는 큰길, 벽화 골목과 바닷가 수상 마을 */
export default async (area: Area): Promise<void> => {
  const [city, palms, viet, taiwan] = await Promise.all([area.model('singapore'), area.model('palms'), area.model('vietnam'), area.model('taiwan')]);
  const node = (name: string) => (city.get(name) ?? palms.get(name) ?? viet.get(name) ?? taiwan.get(name)) as Object3D;
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, timing, mix, pairs, write } = games(sound);

  area.hour = 17 * 60 + 40;
  area.arrive = [0, 16, Math.PI];
  area.walk = [[-46, 46, -31, 21], [30.6, 34.4, 20, 41]];
  area.waves = 0.3;
  area.flight = { from: [-130, 66, -80], to: [120, 40, -70], eye: [2, 4, 26] };
  area.sail = { from: [-120, 0, 96], to: [-8, 0, 58], eye: [18, 5, 24] };

  area.ground({
    width: 220,
    depth: 200,
    sea: true,
    height: (x, z) => {
      const sea = within(x, z, [-140, 140, 24.6, 140], 1.6);
      return (Y + (z < 0 ? hills(x, z, 60, 110, 10) : 0)) * (1 - sea) - sea * 4;
    },
    paint: (x, z, y) => {
      if (y < 0) return paved('#6f7a80');
      if (within(x, z, [-60, 60, 3, 11], 0.8) > 0.5) return { color: '#565a63', layer: 'asphalt' };
      if (within(x, z, [-60, 60, 11, 24], 0.6) > 0.5) return paved('#b7a793');
      if (within(x, z, [-46, -18, -31, 2], 1) > 0.5) return paved('#a58f7c');
      if (within(x, z, [18, 46, -31, 2], 1) > 0.5) return paved('#b0a08c');
      const garden = Math.hypot(x, z + 14);
      if (garden < 17 && (Math.abs(garden - 9) < 1.7 || Math.abs(x) < 1.9)) return paved('#cbbba6');
      return { color: '#5f8a4c', layer: 'grass' };
    },
  });
  stoneWall(area, [[-80, 23.9], [30.2, 23.9]], { low: -3, top: Y + 0.02, thick: 0.9 });
  stoneWall(area, [[34.8, 23.9], [90, 23.9]], { low: -3, top: Y + 0.02, thick: 0.9 });
  railing(area, [[-46, 22.6], [30.6, 22.6]]);
  railing(area, [[34.4, 22.6], [46, 22.6]]);

  // 빛나는 나무 정원
  const trees: [number, number, number, number][] = [[-8.5, -8, 0.2, 0.82], [8.8, -9.5, 1.4, 0.95], [-10, -22, 2.2, 1.05], [9.4, -24, 0.8, 0.78], [0, -30, 3, 1.15]];
  area.many(node('supertree'), trees.map(([x, z, turn, s]) => [x, Y, z, turn, s] as const));
  const glows = trees.map(([x, z, , s], i) => {
    area.post(x, z, 2.5 * s);
    return area.lamp(x, 4, z + 3, { color: ['#d58aff', '#ff8ac8', '#8fb0ff', '#ffb870', '#b08aff'][i], power: 18, reach: 14 });
  });
  trees.forEach(([x, z, , s]) => glimmer(area, [x, 15 * s, z], 7 * s, 46, ['#ffb8f0', '#b8a8ff', '#ffe0a0'], 0.3));
  area.place(node('triple-hotel'), -34, Y, -84, 0.25);
  skyline(area, [[14, -92, 13, 44], [30, -98, 12, 56], [46, -90, 14, 38], [62, -96, 12, 48], [80, -88, 13, 30], [-74, -88, 13, 34], [-92, -84, 12, 26], [96, -78, 12, 24]], { wall: '#37405c' });
  area.many(bush(prop, ['#d86ab0', '#5f8f48', '#f0a0c8']), scatter(area, 34, [-17, 17, -34, 1], (x, z) => Math.abs(Math.hypot(x, z + 14) - 9) < 2.4 || Math.abs(x) < 2.8 || trees.some(([a, b, , s]) => Math.hypot(x - a, z - b) < 3 * s), 6, [0.7, 1.2]), false);

  // 벽화 골목
  const shops = row(area, [node('hoian-house')], { from: [-42, -6], step: [0, -9.4], count: 3, heading: Math.PI / 2, solid: [3.2, 2.7], colors: ['#ffffff', '#bfe0ff', '#ffd0d8'] });
  shops.forEach((shop) => area.lamp(...beside(shop, 0, 3.6, Y + 2.6), { power: 8, reach: 8 }));
  const murals: [number, number, number][] = [[-22.4, -8, -Math.PI / 2], [-22.4, -17, -Math.PI / 2], [-32, -29.6, 0]];
  const paint = [
    (context: CanvasRenderingContext2D, w: number, h: number) => {
      context.fillStyle = '#f3dfb8';
      context.fillRect(0, 0, w, h);
      context.strokeStyle = '#3f4a5c';
      context.lineWidth = 5;
      for (const [x, c] of [[0.3, '#e2574a'], [0.62, '#2f6f8c']] as const) {
        context.fillStyle = c;
        context.beginPath();
        context.ellipse(w * x, h * 0.36, w * 0.1, h * 0.13, 0, 0, 7);
        context.fill();
        context.beginPath();
        context.moveTo(w * x, h * 0.49);
        context.bezierCurveTo(w * (x - 0.05), h * 0.7, w * (x + 0.06), h * 0.75, w * 0.48, h * 0.98);
        context.stroke();
      }
    },
    (context: CanvasRenderingContext2D, w: number, h: number) => {
      context.fillStyle = '#9fd0d8';
      context.fillRect(0, 0, w, h);
      for (let k = 0; k < 7; k++) {
        context.fillStyle = k % 2 ? '#fff3de' : '#4f8f9c';
        context.beginPath();
        context.arc(w * (0.08 + k * 0.14), h * (0.9 + (k % 2) * 0.05), w * 0.12, Math.PI, 0);
        context.fill();
      }
      context.fillStyle = '#f0a03c';
      context.beginPath();
      context.ellipse(w * 0.55, h * 0.42, w * 0.2, h * 0.15, -0.1, 0, 7);
      context.moveTo(w * 0.36, h * 0.44);
      context.lineTo(w * 0.24, h * 0.3);
      context.lineTo(w * 0.25, h * 0.58);
      context.fill();
      context.fillStyle = '#2a3350';
      context.beginPath();
      context.arc(w * 0.66, h * 0.38, w * 0.018, 0, 7);
      context.fill();
    },
    (context: CanvasRenderingContext2D, w: number, h: number) => {
      context.fillStyle = '#2f3f66';
      context.fillRect(0, 0, w, h);
      for (const [x, s] of [[0.28, 1], [0.72, -1]]) {
        context.fillStyle = '#ffd9e6';
        for (let k = 0; k < 9; k++) {
          context.beginPath();
          context.ellipse(w * (x + s * -0.01 * k), h * (0.24 + k * 0.045), w * (0.05 + 0.012 * k), h * 0.05, s * (0.9 - k * 0.12), 0, 7);
          context.fill();
        }
      }
    },
  ];
  murals.forEach(([x, z, turn], i) => {
    area.place(node('mural-wall'), x, Y, z, turn);
    const [bx, , bz] = beside([x, z, turn], 0, -0.3);
    area.box(bx, bz, 2.7, 0.5, turn);
    const { mesh } = area.canvas(3.56, 2.26, paint[i]);
    const [px, py, pz] = beside([x, z, turn], 0, 0.035, Y + 1.75);
    mesh.position.set(px, py, pz);
    mesh.rotation.y = turn;
    area.group.add(mesh);
    area.lamp(...beside([x, z, turn], 0, 1.8, Y + 3.2), { power: 11, reach: 7 });
  });

  // 문중회관과 수상 마을
  const hall: [number, number, number] = [32, -20, 0];
  area.place(node('clan-hall'), ...([hall[0], Y, hall[1], hall[2]] as const));
  area.box(32, -21.4, 5.6, 2.6);
  area.deck(32, -17.6, 4.3, 1.2, Y + 0.6);
  area.deck(32, -15.95, 1.9, 0.6, Y, 0.6, Math.PI);
  area.lamp(32, 4, -14.6, { color: '#ff9a6a', power: 14, reach: 11 });
  const jetty = new Shape();
  for (let k = 0; k < 24; k++) jetty.box([32.5, Y - 0.1, 23.4 + k * 0.78], [4, 0.14, 0.74], k % 2 ? '#8f7458' : '#7f6549', 'wood');
  for (let k = 0; k < 5; k++) for (const x of [30.6, 34.4]) jetty.cone([x, -4, 25 + k * 3.9], 0.13, 0.12, 5.4, 7, () => '#5d4736', 'bark');
  show(area, jetty);
  area.deck(32.5, 32.6, 2, 9.6, Y + 0.04);
  for (const [x, z, turn, c] of [[26.4, 28, Math.PI / 2, '#ffd9b8'], [26.4, 35.6, Math.PI / 2, '#c8e6d8'], [38.6, 30.6, -Math.PI / 2, '#ffe9a8'], [38.6, 38.2, -Math.PI / 2, '#ffd0d8']] as const) {
    area.place(recolor(node('hoian-house'), c), x, Y, z, turn, 0.72);
  }
  const stilts = new Shape();
  for (const [x, z] of [[26.4, 28], [26.4, 35.6], [38.6, 30.6], [38.6, 38.2]]) {
    stilts.box([x, Y - 0.12, z], [4.8, 0.16, 5], '#7f6549', 'wood');
    for (const dx of [-2, 2]) for (const dz of [-2, 2]) stilts.cone([x + dx, -4, z + dz], 0.12, 0.11, 4.4, 7, () => '#5d4736', 'bark');
  }
  show(area, stilts);
  for (const [x, z] of [[30.6, 26], [34.4, 31], [30.6, 36], [34.4, 40.6]] as const) area.lamp(x, 2.2, z, { color: '#ffb070', power: 9, reach: 8 });
  const lanterns = [[30.6, 26], [34.4, 31], [30.6, 36], [34.4, 40.6]] as const;
  const poles = new Shape();
  for (const [x, z] of lanterns) poles.cone([x, Y, z], 0.05, 0.04, 2.6, 6, () => '#5d4736', 'wood');
  show(area, poles);
  area.many(recolor(node('silk-lantern'), '#ff5a44', 0.6), lanterns.map(([x, z]) => [x, 2.9, z] as const), false);

  // 먹거리 마당
  const hawkers = row(area, [node('night-stall')], { from: [20.6, -5.4], step: [6.4, 0], count: 4, heading: Math.PI, solid: [1.6, 0.8], colors: ['#ffffff', '#ffe0a0', '#c0e8d0'] });
  ['국수', '꼬치', '빙수', '볶음밥'].forEach((name, i) => {
    const board = area.sign(name, { width: 1.8, height: 0.3, back: '#a8342a', color: '#fff3d6', size: 0.78 });
    const [x, y, z] = beside(hawkers[i], 0, 0.7, Y + 2.45);
    board.position.set(x, y, z);
    board.rotation.y = hawkers[i][2];
    area.group.add(board);
    area.lamp(...beside(hawkers[i], 0, 1.4, Y + 2.2), { power: 7, reach: 6 });
  });
  const table = (x: number, z: number, into: Shape) => into.cone([x, Y, z], 0.08, 0.08, 0.7, 8, () => '#6d7178', 'metal').cone([x, Y + 0.7, z], 0.62, 0.62, 0.05, 18, () => '#e6edf0', 'none').cone([x, Y, z], 0.34, 0.3, 0.05, 12, () => '#6d7178', 'metal');
  const furniture = new Shape();
  for (const [x, z] of [[22, -11.4], [27.4, -10.6], [41, -11], [36.4, -10.4]]) {
    table(x, z, furniture);
    for (const [dx, dz] of [[0.95, 0], [-0.95, 0]]) furniture.cone([x + dx, Y, z + dz], 0.2, 0.22, 0.42, 10, () => '#d8553f', 'none');
    area.post(x, z, 0.7);
  }
  show(area, furniture);
  const meal = new Shape();
  for (const [dx, dz, c] of [[0, 0.2, '#e8b25a'], [-0.3, -0.12, '#d8502f'], [0.3, -0.14, '#f6efdc']] as const) meal.cone([27.4 + dx, Y + 0.75, -10.6 + dz], 0.14, 0.19, 0.04, 12, () => '#ffffff', 'none').ball([27.4 + dx, Y + 0.81, -10.6 + dz], 0.13, 0.5, () => c, 'none', 4, 9, 0.25);
  const plates = show(area, meal);
  plates.visible = false;

  // 장식차 행렬
  [0, 1, 2].forEach((k) => {
    const float = area.place(k === 0 ? node('parade-float') : recolor(node('parade-float'), k === 1 ? '#d8c0ff' : '#ffe0b0'), 0, Y, 7);
    passing(area, float, [[-78, Y, 5.4], [0, Y, 5.4], [78, Y, 5.4], [96, Y, -20], [0, Y - 9, -60], [-96, Y, -20]], 3.1, { start: k * 0.075 });
  });
  const dancers = crowd(area, [[-1.6, 0, -6, 0], [1.6, 0, -6, 0], [-1.6, 0, -7.6, 0], [1.6, 0, -7.6, 0], [0, 0, -6.8, 0], [-0.8, 0, -9, 0], [0.8, 0, -9, 0]], { pose: 'cheer', bounce: 0.12, beat: 2.4, coats: ['#ff5f8a', '#ffc93d', '#5fd0ff', '#9b6bff'], seed: 23 });
  passing(area, dancers, [[-78, Y, 5.4], [0, Y, 5.4], [78, Y, 5.4], [96, Y, -20], [0, Y - 9, -60], [-96, Y, -20]], 3.1, { start: 0.035 });
  crowd(area, [[-12, Y, 12.6, Math.PI], [-11, Y, 12.4, Math.PI], [-9.8, Y, 12.7, Math.PI], [-16, Y, 12.5, Math.PI], [9, Y, 12.5, Math.PI], [10.2, Y, 12.7, Math.PI], [14, Y, 12.4, Math.PI], [20, Y, 12.6, Math.PI], [21, Y, 12.5, Math.PI]], { pose: 'cheer', bounce: 0.05, beat: 1.5, seed: 6 });
  crowd(area, [[24.6, Y, -8, 0.4], [33.4, Y, -7.8, -0.4], [39.6, Y, -8.2, 0.5], [-30, Y, -12, 1.4], [-27, Y, -22, -1.4], [-3.6, Y, -4.4, 2.8], [3.4, Y, -21, 0.4], [34.2, Y, -13, 2.6]], { bounce: 0.02, beat: 0.7, seed: 15 });

  streetLamps(area, [[-20, 13.4], [-6, 13.6], [16, 13.4], [28, 13.6], [42, 13.4], [-34, 13.4], [-20, -1], [20, 0]], { color: '#ffd29a' });
  bulbs(area, [[[19, 4.4, -7], [32, 4.6, -9], 0.6], [[32, 4.6, -9], [45, 4.4, -7], 0.6], [[-41, 4.4, -1], [-23, 4.4, -3], 0.7], [[-41, 4.4, -12], [-23, 4.4, -13], 0.7], [[-41, 4.4, -21], [-23, 4.4, -22], 0.7]], { colors: ['#ff9a63', '#ffd08a', '#8fd0ff'] });
  area.many(node('palm-b'), [[-40, Y, 19, 1], [-26, Y, 19.4, 2], [-12, Y, 19, 3], [12, Y, 19.2, 4], [25, Y, 19, 5], [42, Y, 19, 6]]);
  for (const x of [-40, -26, -12, 12, 25, 42]) area.post(x, 19.1, 0.35);
  area.many(roundTree(prop, ['#4f7f3f', '#5f9148', '#44703a']), scatter(area, 90, [-104, 104, -74, -2], (x, z) => within(x, z, [-48, 48, -40, 20], 1) > 0, 12));
  gateway(area, 6.4, 17.6, Math.PI + 0.7, Y);
  const confetti = falling(area, 'confetti', 300);
  confetti.level = 0.12;

  area.doing({
    id: 'singapore/parade',
    label: '장식차 행렬 보기',
    at: [-2, Y, 12.6],
    reach: 2.4,
    places: [
      { at: [-2.4, Y, 12.2], heading: Math.PI },
      { at: [-1.6, Y, 12.2], heading: Math.PI },
    ],
    view: { eye: [1, 2.2, 16], look: [-2.5, 1.9, 6] },
    line: '큰길을 막고 온 동네가 나왔어요.',
    steps: [
      { label: '손 흔들기', line: '장식차 위의 사람이 우리를 보고 손을 흔들어 줘요.', clip: 'wave', wait: 2 },
      { label: '박자 맞춰 박수 치기', game: timing({ title: '박수 박자', guide: '북소리에 맞춰 짝!', button: '짝', rounds: 5, pace: 1.05 }), line: (result) => `${result.split('/')[0]}번 딱 맞았어요. 앞줄로 불려 나왔어요.`, clip: 'cheer', sound: 'cheer', hearts: true },
      { label: '색종이 맞기', line: '머리 위로 색종이가 쏟아져요.', clip: 'cheer', sound: 'whoosh', wait: 3.4, view: { eye: [-4.6, 1.5, 8.6], look: [-1.6, 1.6, 13] }, run: () => (confetti.level = 1) },
    ],
    finish: '행렬의 끝이 멀어질 때까지 손을 흔들었어요.',
    reset: () => (confetti.level = 0.12),
  });

  let lit = 0;
  area.doing({
    id: 'singapore/garden',
    label: '빛나는 나무 아래 서기',
    at: [0, Y, -14],
    reach: 2.6,
    places: [
      { at: [-0.4, Y, -14.4], heading: 0.2 },
      { at: [0.4, Y, -14.4], heading: -0.2 },
    ],
    view: { eye: [0.8, 0.9, -9.6], look: [-0.2, 4.4, -19] },
    line: '나무마다 덩굴과 불빛이 자라요.',
    steps: [
      { label: '음악 고르기', game: choose('어떤 빛 공연을 볼까요?', [{ name: '왈츠', note: '천천히 물드는 빛' }, { name: '새해 노래', note: '다 같이 부르는 노래' }]), line: (result) => `${josa(result, '이/가')} 흐르고 나무가 박자에 맞춰 숨을 쉬어요.`, wait: 3, run: (result) => { lit = 1; sound.play(result === '왈츠' ? 'waltz' : auldLangSyne); } },
      { label: '바닥에 누운 척 올려다보기', line: '가지 끝의 빛이 은하수 같아요.', wait: 3.6, view: { eye: [0, 0.75, -11.6], look: [1.4, 13, -22] } },
      { label: '귓속말하기', line: '음악 소리 사이로 한마디만 살짝.', hearts: true, wait: 2.4, view: { eye: [1.4, 1.5, -11.4], look: [-0.1, 1.2, -14.8] } },
    ],
    finish: '빛이 꺼지기 전에 한 바퀴 더 걸어요.',
    reset: () => {
      lit = 0;
      sound.play(null);
    },
  });

  area.doing({
    id: 'singapore/mural',
    label: '벽화에 맞춰 찍기',
    at: [-24.6, Y, -8],
    reach: 2.2,
    places: [
      { at: [-23.2, Y, -7.7], heading: -Math.PI / 2 },
      { at: [-23.2, Y, -8.45], heading: -Math.PI / 2 },
    ],
    view: { eye: [-27.4, 1.55, -8], look: [-22.4, 1.7, -8.05] },
    line: '벽에 풍선 두 개가 그려져 있어요.',
    steps: [
      { label: '풍선 끈 잡기', line: '손을 조금만 더 위로. 거기예요!', clip: 'reach', wait: 1.8 },
      { label: '벽화 짝 맞추기', game: pairs({ title: '골목 벽화 찾기', guide: '같은 벽화끼리 짝을 맞춰요.', faces: [{ name: '풍선', color: '#e2574a' }, { name: '물고기', color: '#f0a03c' }, { name: '날개', color: '#ffd9e6' }, { name: '자전거', color: '#5fa8a0' }] }), line: '골목의 벽화를 모두 찾았어요.' },
      { label: '날아가는 척하기', line: '찰칵. 정말로 떠오르는 것 같아요.', clip: 'cheer', sound: 'click', hearts: true, wait: 2.4, view: { eye: [-26.6, 0.75, -7], look: [-22.5, 1.95, -8.2] } },
    ],
    finish: '다음 벽화는 저 모퉁이예요.',
  });

  let burning = false;
  show(area, new Shape().cone([32, Y, 41.4], 0.2, 0.34, 0.75, 14, () => '#b98a3c', 'metal'));
  const smoke = area.steam([[32, Y + 1.1, 41.4, 0.2]]);
  area.doing({
    id: 'singapore/clan',
    label: '수상 마을 끝에서 향 피우기',
    at: [32.4, Y, 39.6],
    reach: 2.2,
    places: [
      { at: [31.7, Y + 0.04, 40.1], heading: 0.25 },
      { at: [33.1, Y + 0.04, 40.1], heading: -0.45 },
    ],
    view: { eye: [33.4, 1.9, 35.8], look: [31.9, 1.4, 42.6] },
    line: '바다 위에 지은 집들 사이로 나무다리가 이어져요.',
    steps: [
      { label: '향에 불 붙이기', line: '가느다란 연기가 바다 쪽으로 흘러가요.', clip: 'reach', sound: 'sizzle', wait: 1.8, run: () => (burning = true) },
      { label: '바라는 일 적기', game: write('바다에 전할 말을 적어요', '종이에 적기'), line: (result) => `“${result}” 파도가 듣고 갔어요.`, clip: 'bow', wait: 3 },
      { label: '사자춤 북소리 듣기', line: '둥, 둥, 챙. 회관 쪽에서 북이 울려요.', sound: 'thud', wait: 2.4, hearts: true, view: { eye: [30.2, 1.7, 43.4], look: [32.6, 1.5, 38] }, run: () => [0, 1, 2, 3].forEach((k) => setTimeout(() => sound.thud(0.7), k * 420)) },
    ],
    finish: '다리 끝에 걸터앉아 발을 흔들어요.',
    reset: () => (burning = false),
  });

  area.doing({
    id: 'singapore/hawker',
    label: '한 접시씩 골라 먹기',
    at: [27.4, Y, -9.2],
    reach: 2.2,
    places: [
      { at: [26.45, Y + 0.42, -10.6], heading: Math.PI / 2, clip: 'sit' },
      { at: [28.35, Y + 0.42, -10.6], heading: -Math.PI / 2, clip: 'sit' },
    ],
    view: { eye: [27.6, 1.95, -13.8], look: [27.4, 1.15, -9.6] },
    line: '자리부터 맡고, 한 사람씩 다녀와요.',
    steps: [
      { label: '세 접시 고르기', game: mix('오늘의 세 접시', '가게를 돌며 세 가지를 골라요.', [{ name: '볶음 쌀국수', color: '#e8b25a' }, { name: '땅콩 소스 꼬치', color: '#a8623a' }, { name: '닭고기 밥', color: '#f6efdc' }, { name: '매운 게', color: '#d8502f' }, { name: '무지개 빙수', color: '#b8e0ff' }], 3, '상에 놓기'), line: (result) => `${josa(result, '이/가')} 상에 올랐어요.`, sound: 'ornament', wait: 2, run: () => (plates.visible = true) },
      { label: '가운데 놓고 나눠 먹기', line: '한 입 먹고, 서로 접시를 바꿔요.', item: 'fork', clip: 'reach', hearts: true, wait: 2.2 },
      { label: '제일 맛있는 접시 뽑기', game: choose('오늘의 으뜸은?', [{ name: '첫 번째 접시' }, { name: '두 번째 접시' }, { name: '세 번째 접시' }]), line: (result) => `둘 다 ${josa(result, '을/를')} 가리켰어요.`, clip: 'cheer', view: { eye: [29.6, 1.8, -13], look: [27.2, 1.1, -10] } },
    ],
    finish: '후식으로 코코넛도 하나 들었어요.',
    reset: () => (plates.visible = false),
  });

  area.onUpdate((_, time) => {
    smoke.visible = burning;
    glows.forEach((lamp, i) => (lamp.power = 18 * (lit ? 0.7 + 0.6 * Math.max(0, Math.sin(time * 2.1 + i * 1.3)) : 1)));
  });
};
