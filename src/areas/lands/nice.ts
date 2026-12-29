import { Group, type Object3D } from 'three';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { smoothstep } from '../../world/noise';
import type { Area } from '../area';
import { bulbs, crowd, falling, gateway, recolor } from '../decor';
import { bush, roundTree, Shape } from '../plants';
import { headwear, hills, passing, paved, scatter, show, streetLamps, within, Y } from '../scape';

const N = Math.PI;
const E = Math.PI / 2;

/** 파란 바다를 낀 산책길, 꽃 전차가 지나는 길과 분홍 돔의 호텔 */
export default async (area: Area): Promise<void> => {
  const [coast, palms] = await Promise.all([area.model('nice'), area.model('palms')]);
  const node = (name: string) => (coast.get(name) ?? palms.get(name)) as Object3D;
  const { stage } = area;
  const { sound } = stage;
  const { prop } = stage.world.materials;
  const { choose, timing, write, scratch } = games(sound);

  area.hour = 12 * 60 + 40;
  area.arrive = [3, 1.5, N];
  area.walk = [[-38, 38, -13, 21]];
  area.waves = 0.4;
  area.flight = { from: [150, 70, -120], to: [-120, 34, -70], eye: [4, 5, 20] };

  area.ground({
    width: 220,
    depth: 200,
    sea: true,
    height: (x, z) => {
      const shore = -14.5 + 0.8 * Math.sin(x / 13);
      const beach = smoothstep(-6.9, -7.3, z);
      const slope = smoothstep(shore + 1.4, shore - 5, z);
      return (Y + hills(x, z, 52, 100, 34) * smoothstep(38, 70, z)) * (1 - beach) + beach * (0.05 - slope * 0.9 - smoothstep(shore - 5, shore - 60, z) * 5);
    },
    paint: (x, z, y) => {
      if (y < -1.4) return { color: '#4f93b4', layer: 'sand' };
      if (z < -7) return { color: y < -0.1 ? '#a3aba6' : '#c9c6ba', layer: 'stone' };
      if (z > 5.2 && z < 15.6 && Math.abs(x) < 110) return Math.abs(z - 10.4) < 0.1 && Math.floor((x + 200) / 2.4) % 2 ? { color: '#f0ece0', layer: 'asphalt' } : { color: '#5d6068', layer: 'asphalt' };
      if (z < 30) return paved(Math.abs(z - 5) < 0.35 || Math.abs(z - 15.8) < 0.3 ? '#cfc8ba' : '#ddb9a2', 'concrete');
      return within(x, z, [-60, 60, 28, 52], 4) > 0.5 ? paved('#d9cbb4', 'concrete') : { color: '#7f9560', layer: 'grass' };
    },
  });

  // 산책길의 난간. 계단 두 곳은 비워 둔다.
  const rails = [-44, -40, -36, -32, -28, -24, -20, -16, -12, -8, -4, 4, 8, 12, 16, 24, 28, 32, 36, 40];
  area.many(node('balustrade'), rails.map((x) => [x + 2, Y, -6.75, 0] as const));
  for (const x of rails) area.box(x + 2, -6.8, 2, 0.24);
  for (const x of [2, 22]) {
    area.deck(x, -7.6, 2, 0.95, 0.05, 0.35);
    const flight = new Shape();
    for (let k = 0; k < 3; k++) flight.box([x, -0.1, -7.05 - k * 0.42], [4, 0.44 - k * 0.13, 0.44], '#d8cdbb', 'stone');
    show(area, flight);
  }

  // 호텔과 거리의 집들
  area.place(node('pink-hotel'), 4, Y, 31, N);
  const flats = new Shape();
  const tones = ['#f3d9a8', '#f0b99a', '#f7e8c8', '#e8a88c', '#f5cfae'];
  for (const [k, x] of [-52, -40, -28, -16, 24, 36, 48, 60].entries()) {
    const tall = 9 + ((k * 7) % 4) * 1.6;
    const wide = 11;
    flats.box([x, Y, 33], [wide, tall, 9], tones[k % 5], 'plaster').box([x, Y + tall, 33], [wide + 0.7, 0.4, 9.7], '#f6ead6', 'plaster');
    for (let i = 0; i < 4; i++) flats.box([x, Y + tall + 0.4 + i * 0.36, 33], [wide + 0.3 - i * 2.1, 0.37, 9.3 - i * 2.1], i % 2 ? '#b86246' : '#c66f50', 'shingle');
    for (let i = 0; i < 4; i++) for (let j = 0; j < Math.floor(tall / 2.9); j++) {
      const wx = x - 3.9 + i * 2.6;
      const wy = Y + 1 + j * 2.8;
      flats.box([wx, wy, 28.44], [1.1, 1.7, 0.1], '#4a5a68', 'none').box([wx - 0.78, wy - 0.05, 28.42], [0.42, 1.8, 0.1], ['#7fa8a0', '#8fb0c8', '#a8b890'][k % 3], 'wood').box([wx + 0.78, wy - 0.05, 28.42], [0.42, 1.8, 0.1], ['#7fa8a0', '#8fb0c8', '#a8b890'][k % 3], 'wood');
      if ((i + j) % 2) flats.box([wx, wy - 0.18, 28.2], [1.7, 0.1, 0.6], '#efe6d4', 'plaster').box([wx, wy - 0.08, 28.0], [1.6, 0.3, 0.18], ['#e8608a', '#5f9148', '#f2a03c'][(i + k) % 3], 'grass');
    }
  }
  show(area, flats);
  const trees: [number, number, number, number, number][] = [-34, -25, -16, 12, 21, 30].map((x, k) => [x, Y, 3.6, k * 2.1, 1.05 + 0.1 * (k % 2)]);
  area.many(node('palm-b'), trees);
  trees.forEach(([x, , z]) => area.post(x, z, 0.4));
  area.many(bush(prop, ['#e8608a', '#5f9148', '#f2c04a']), [...trees.map(([x, , z], k) => [x, Y, z, k, 0.7] as const), [-8, Y, 18.4, 1, 0.9], [16, Y, 18.4, 2, 0.9]]);
  area.many(roundTree(prop, ['#6b8a4a', '#8a9f5c', '#5c7a44'], '#6b4d3a', 5), scatter(area, 90, [-104, 104, 46, 96], () => false, 8, [0.9, 1.6]));
  const sails = new Shape();
  for (const [x, z] of [[-40, -60], [-14, -84], [30, -66], [62, -96], [8, -120], [-70, -100]]) sails.box([x, 0, z], [1.2, 0.6, 4], '#f4efe4', 'none', x).cone([x, 0.6, z], 1.5, 0.05, 6, 3, () => '#ffffff', 'fabric');
  show(area, sails);

  // 파란 의자
  const blue = node('blue-chair');
  const chairs: [number, number][] = [[-6.35, -5.4], [-5.65, -5.4], [-3.4, -5.3], [6.6, -5.4], [7.3, -5.4], [9.2, -5.2], [-13, -5.3], [-12.3, -5.3], [15.4, -5.4], [-19.6, -5.2]];
  area.many(blue, chairs.map(([x, z], k) => [x, Y, z, N + (k > 1 && k % 3 === 0 ? 0.25 : 0)] as const));
  for (const [x, z] of chairs) area.post(x, z, 0.3);
  area.bench({ id: 'nice-chairs-b', label: '파란 의자에 앉기', seats: [[7.3, -5.42], [6.6, -5.42]], y: Y + 0.42, heading: N, distance: 4.4 });
  area.doing({
    id: 'nice/chairs',
    label: '파란 의자에 앉기',
    at: [-6, Y, -4],
    reach: 1.9,
    places: [
      { at: [-5.65, Y + 0.42, -5.45], heading: N, clip: 'sit' },
      { at: [-6.35, Y + 0.42, -5.45], heading: N, clip: 'sit' },
    ],
    view: { eye: [-3.4, Y + 1.7, -7.6], look: [-6.1, Y + 0.9, -5.2] },
    line: '모두 바다를 보고 앉아 있어요. 아무도 서두르지 않아요.',
    steps: [
      { label: '간식 고르기', game: choose('무엇을 사 왔을까요?', [{ name: '병아리콩 부침', note: '후추를 톡톡, 뜨거워요', color: '#d8a03c' }, { name: '레몬 셔벗', note: '코끝까지 새콤해요', color: '#f6e87a' }, { name: '올리브 빵', note: '짭짤하고 쫄깃해요', color: '#8a8a4a' }]), line: (result) => `${josa(result, '을/를')} 반으로 나눴어요. 갈매기가 쳐다봐요.`, clip: 'reach', item: 'bun', wait: 2 },
      { label: '파도 소리 듣기', line: '자갈이 데구루루 굴러요. 바다가 돌멩이를 세고 있어요.', sound: 'pour', wait: 3.4, view: { eye: [-6, Y + 1.75, -2.4], look: [-6, Y + 0.95, -14] } },
      { label: '바다색 이름 짓기', game: write('저 파랑의 이름은?', '이걸로 정하기'), line: (result) => `「${result}」. 물감 가게에는 없는 색이에요.`, wait: 2.4 },
      { label: '어깨에 기대기', line: '십 분만 있자고 했는데 한 시간이 지났어요.', hearts: true, clip: 'heart-left', wait: 3, view: { eye: [-7.6, Y + 1.3, -7.9], look: [-5.9, Y + 0.95, -5.3] } },
    ],
    finish: '일어나기 싫은 의자는 처음이에요.',
  });

  // 꽃 전차 행렬
  const float = node('flower-float');
  const riders: [number, number, number, number][] = [[-0.4, 0.95, 0.2, 0.4], [0.42, 0.95, -0.7, -0.5]];
  const cart = (tint: string, seed: number): Group => {
    const group = area.place(tint === '#ffffff' ? float : recolor(float, tint), 0, 0, 0);
    const people = crowd(area, riders, { pose: 'cheer', bounce: 0.05, coats: ['#f7f0ff', '#ffe08a', '#ff9ab0', '#9ad8c8'], seed });
    group.add(people);
    return group;
  };
  const route = [[-96, Y, 11.4], [-40, Y, 11.2], [0, Y, 11.2], [40, Y, 11.2], [96, Y, 11.4], [104, Y, 60], [0, Y, 70], [-104, Y, 60]] as const;
  [cart('#ffe3c8', 5), cart('#e8dcff', 9)].forEach((group, k) => passing(area, group, route, 1.5, { start: 0.1 + k * 0.5 }));
  const star = cart('#ffffff', 3);
  let starX = -24;
  let goalX = -24;
  const petals = falling(area, 'petal', 320);
  petals.level = 0;
  const kerb = { eye: [1.9, Y + 1.7, 1.2], look: [-0.5, Y + 1.35, 9] } as const;
  const bunch = new Shape();
  for (let k = 0; k < 9; k++) bunch.ball([Math.cos(k * 2.4) * 0.03 * Math.sqrt(k), 0.05 + 0.02 * Math.cos(k), Math.sin(k * 2.4) * 0.03 * Math.sqrt(k)], 0.035, 0.8, () => ['#f2c04a', '#f29ab2', '#ffffff', '#e2574a'][k % 4], 'none', 4, 7, 0.2);
  area.doing({
    id: 'nice/flowers',
    label: '꽃 전차 기다리기',
    at: [0, Y, 3.6],
    reach: 2.2,
    places: [
      { at: [-0.4, Y, 4.5], heading: 0 },
      { at: [0.4, Y, 4.5], heading: 0 },
    ],
    view: { eye: [2.6, Y + 1.6, 8.4], look: [-0.3, Y + 1.05, 4.2] },
    line: '저 멀리서 나팔 소리가 들려요. 사람들이 까치발을 들어요.',
    steps: [
      { label: '손 흔들어 부르기', line: '노란 꽃으로 덮인 전차가 천천히 다가와요.', clip: 'wave', sound: 'cheer', wait: 6, view: kerb, run: () => (goalX = 0) },
      { label: '날아오는 꽃 받기', game: timing({ title: '꽃 받기', guide: '꽃이 손에 닿는 순간에 눌러요.', button: '잡았다!', rounds: 5, pace: 1.2 }), line: (result) => `${result.split('/')[0]}송이를 받았어요! 머리 위에도 한 송이.`, clip: 'cheer', sound: 'sparkle', item: 'flower', wait: 2.8, view: { eye: [-3.5, Y + 1.6, 3.2], look: [0.4, Y + 1.35, 5.6] }, run: () => (petals.level = 1) },
      { label: '한 송이 골라 주기', game: choose('어떤 꽃을 줄까요?', [{ name: '미모사', note: '봄을 먼저 알리는 노란 꽃', color: '#f2c832' }, { name: '카네이션', note: '겹겹이 접힌 마음', color: '#e2574a' }, { name: '글라디올러스', note: '키가 큰 분홍 꽃', color: '#f29ab2' }]), line: (result) => `${josa(result, '을/를')} 단춧구멍에 꽂아 줬어요.`, clip: 'reach', hearts: true, wait: 2.4, view: { eye: [1.5, Y + 1.45, 7], look: [0, Y + 1.1, 4.5] } },
      { label: '전차에 손 흔들기', line: '전차가 꽃잎을 흘리며 바다 쪽으로 사라져요.', clip: 'wave', sound: 'cheer', wait: 3.4, view: { eye: [-1.7, Y + 1.8, 2.1], look: [2.4, Y + 1.2, 9] }, run: () => (goalX = 62) },
    ],
    finish: '남은 꽃은 컵에 꽂아 두기로 해요.',
    reset: () => {
      goalX = -24;
      petals.level = 0;
    },
  });

  // 밤의 카니발: 커다란 인형 수레
  const giant = (x: number, robe: string, hair: string, crown: boolean) => {
    const figure = new Shape();
    figure.box([0, 0.5, 0], [3.4, 0.5, 4.4], '#3a3f6a', 'wood').box([0, 0.2, 0], [3.7, 0.5, 4.7], robe, 'fabric');
    for (const wx of [-1.4, 1.4]) for (const wz of [-1.5, 1.5]) figure.ball([wx, 0.42, wz], 0.42, 1, () => '#2a2d3e', 'none', 5, 10, 0);
    figure.cone([0, 1, 0], 1.5, 0.75, 2.4, 16, (up) => (up > 0.85 ? '#fff3dc' : robe), 'fabric').ball([0, 4.35, 0], 1.12, 0.95, () => '#f8dcc4', 'none', 9, 16, 0);
    for (let k = 0; k < 14; k++) figure.ball([Math.cos(k * 0.45) * 0.98, 4.9 + 0.22 * Math.sin(k * 1.9), Math.sin(k * 0.45) * 0.9 - 0.18], 0.42, 1, () => hair, 'fabric', 5, 8, 0.05);
    for (const s of [-1, 1]) figure.ball([s * 0.36, 4.42, 1.0], 0.12, 1.2, () => '#2a2320', 'none', 5, 8, 0).ball([s * 0.62, 4.12, 0.86], 0.17, 0.7, () => '#f29a8a', 'none', 4, 8, 0).cone([s * 1.12, 1.7, 0.2], 0.24, 0.32, 1.2, 9, () => robe, 'fabric').ball([s * 1.12, 1.7, 0.2], 0.27, 1, () => '#fff3dc', 'fabric', 5, 9, 0);
    figure.box([0, 4.02, 1.06], [0.34, 0.07, 0.1], '#c8453f', 'none');
    if (crown) for (let k = 0; k < 9; k++) figure.cone([Math.cos(k * 0.698) * 0.56, 5.3, Math.sin(k * 0.698) * 0.56], 0.17, 0.02, 0.6, 5, () => '#f0c040', 'metal');
    else figure.cone([0, 5.25, 0], 0.7, 0.05, 1.3, 12, (up) => (Math.floor(up * 5) % 2 ? '#ffffff' : robe), 'fabric').ball([0, 6.6, 0], 0.2, 1, () => '#f0c040', 'none', 4, 8, 0);
    const holder = new Group();
    holder.add(figure.mesh(prop));
    const glow = new Shape();
    for (let k = 0; k < 16; k++) glow.ball([(k < 8 ? -1.86 : 1.86), 0.62, -2 + (k % 8) * 0.57], 0.09, 1, () => ['#ffd35a', '#ff8a6a', '#7fe0d0'][k % 3], 'none', 4, 6, 0);
    holder.add(glow.glow(prop, 0.9));
    area.group.add(holder);
    holder.position.set(x, Y, 13.2);
    holder.rotation.y = E + 0.6;
    return holder;
  };
  const giants = [giant(-33, '#c8456a', '#6a3f2a', true), giant(-41, '#3f7fa8', '#d8a23c', false)];
  let march = 0;
  let night = false;
  const nightLamps = [0, 1].map((k) => area.lamp(-7 - k * 8, 4.6, 8.4, { color: ['#ffb08a', '#b0a0ff'][k], power: 0, reach: 16, always: true }));
  const confetti = falling(area, 'confetti', 420);
  confetti.level = 0;
  let mask = '#c8456a';
  const hats = headwear(area, (who) => {
    const hat = new Shape().cone([0, 0.12, 0], 0.27, 0.02, 0.62, 14, (up) => (Math.floor(up * 6 + who) % 2 ? '#fff3dc' : mask), 'fabric').ball([0, 0.76, 0], 0.07, 1, () => '#f0c040', 'none', 4, 8, 0);
    return hat.mesh(prop);
  }, { y: 1.18 });
  area.doing({
    id: 'nice/parade',
    label: '밤의 카니발 구경하기',
    at: [-9, Y, 3.7],
    reach: 2.2,
    places: [
      { at: [-9.4, Y, 4.5], heading: 0 },
      { at: [-8.6, Y, 4.5], heading: 0 },
    ],
    view: { eye: [-6.6, Y + 1.6, 8.2], look: [-9.2, Y + 1.05, 4.2] },
    line: '올해의 왕과 왕비가 곧 지나간대요.',
    steps: [
      { label: '고깔 고르기', game: choose('어떤 고깔을 쓸까요?', [{ name: '빨간 줄무늬', color: '#d8405a' }, { name: '파란 줄무늬', color: '#3f7fd0' }, { name: '노란 줄무늬', color: '#e8a83a' }]), line: (result) => `${result} 고깔이 딱 맞아요.`, sound: 'ornament', wait: 1.6, run: (result) => { mask = ({ '파란 줄무늬': '#3f7fd0', '노란 줄무늬': '#e8a83a' } as Record<string, string>)[result] ?? '#d8405a'; hats.on(); } },
      { label: '해가 지기를 기다리기', line: '가로등이 켜지고 북소리가 시작됐어요!', sound: 'thud', wait: 6, view: { eye: [-6.4, Y + 1.6, 0.6], look: [-11, Y + 2.3, 12] }, run: () => { stage.setClock(20 * 60 + 30, 2); night = true; confetti.level = 0.7; } },
      { label: '색종이 뿌리기', game: timing({ title: '색종이 뿌리기', guide: '수레가 앞에 올 때 힘껏 던져요.', button: '뿌리기', rounds: 4, pace: 1.3 }), line: '집만 한 왕비님이 우리를 내려다보며 웃었어요.', clip: 'throw', sound: 'cheer', wait: 4, view: { eye: [-9.4, Y + 1.5, 1.2], look: [-9, Y + 2.7, 13] }, run: () => (confetti.level = 1) },
      { label: '행렬에 끼어 춤추기', line: '모르는 노래인데 후렴은 금방 따라 불렀어요.', clip: 'cheer', hearts: true, sound: 'cheer', wait: 3.4, view: { eye: [-7.2, Y + 1.5, 7.9], look: [-9.1, Y + 1.15, 4.4] } },
    ],
    finish: '주머니에서 색종이가 한 줌 나왔어요.',
    reset: () => {
      night = false;
      confetti.level = 0;
      hats.off();
    },
  });

  // 사랑의 마을 한쪽: 하트 문과 우체통
  area.place(node('balloon-arch'), 27.5, Y, -1.6, E * 0.55);
  for (const s of [-1, 1]) area.post(27.5 + s * 2.5 * Math.cos(E * 0.55), -1.6 - s * 2.5 * Math.sin(E * 0.55), 0.5);
  const post = new Shape();
  post.box([23.4, Y, -3.9], [0.5, 0.75, 0.4], '#f2c832', 'metal').cone([23.4, Y + 0.75, -3.9], 0.3, 0.05, 0.22, 12, () => '#f2c832', 'metal').box([23.4, Y + 0.5, -3.69], [0.32, 0.045, 0.02], '#3a3f4a', 'none');
  for (const s of [-1, 1]) post.ball([23.4 + s * 0.09, Y + 1.12, -3.9], 0.13, 1, () => '#e2475a', 'none', 6, 10, 0);
  post.cone([23.4, Y + 0.88, -3.9], 0.02, 0.2, 0.2, 10, () => '#e2475a', 'none');
  for (let k = 0; k < 22; k++) post.box([20.2 + (k % 11) * 0.62, Y + 1.0 + Math.floor(k / 11) * 0.62, -5.9], [0.34, 0.26, 0.02], ['#fff6e4', '#ffd8de', '#dff0f4'][k % 3], 'fabric', 0.1 * Math.sin(k));
  post.box([23.3, Y + 1.32, -5.92], [7.2, 0.02, 0.02], '#8a6a4a', 'none').box([23.3, Y + 1.94, -5.92], [7.2, 0.02, 0.02], '#8a6a4a', 'none');
  for (const x of [19.7, 26.9]) post.cone([x, Y, -5.92], 0.05, 0.04, 2.1, 6, () => '#8a6a4a', 'wood');
  show(area, post);
  area.post(23.4, -3.9, 0.36);
  area.box(23.3, -5.92, 3.7, 0.12);
  area.many(node('bougain'), [[19.2, Y, -5.4, 0], [27.6, Y, -5.5, 2]]);
  const letter = new Shape().box([0, 0, 0], [0.3, 0.02, 0.2], '#fff6e4', 'none').ball([0, 0.025, 0], 0.03, 0.5, () => '#e2475a', 'none', 4, 7, 0).mesh(prop);
  letter.visible = false;
  area.put(letter, 23.4, Y + 0.56, -3.55);
  area.doing({
    id: 'nice/hearts',
    label: '사랑의 마을에 편지 부치기',
    at: [23.4, Y, -2.4],
    reach: 2,
    places: [
      { at: [23.8, Y, -3.05], heading: N },
      { at: [23.0, Y, -3.05], heading: N },
    ],
    view: { eye: [25.6, Y + 1.6, -4.9], look: [23.3, Y + 1.0, -3.0] },
    line: '이름이 사랑의 성인인 마을에서 온 우체통이래요.',
    steps: [
      { label: '편지 쓰기', game: write('파란 바다에서 보내는 말', '봉투에 넣기'), line: (result) => `“${result}” 뒷면에는 작은 야자나무도 그렸어요.`, clip: 'reach', wait: 2.4 },
      { label: '하트 도장 찍기', game: scratch('오늘의 도장', '문질러서 도장 무늬를 찾아요.', [{ name: '겹친 하트 두 개', color: '#f7b0bc' }, { name: '꽃을 문 새', color: '#b0d8e8' }, { name: '열쇠와 자물쇠', color: '#f0d890' }]), line: (result) => `${josa(result, '이/가')} 콕 찍혔어요.`, sound: 'thud', wait: 1.8 },
      { label: '우체통에 넣기', line: '하나, 둘, 셋. 둘이 같이 밀어 넣었어요.', clip: 'push', sound: 'clack', wait: 2.2, run: () => (letter.visible = true) },
      { label: '하트 문 앞에서 사진', line: '찰칵! 봄이 되기 전에 편지가 도착할 거예요.', clip: 'heart-left', sound: 'click', hearts: true, wait: 2.8, view: { eye: [21.4, Y + 1.5, -5.0], look: [24.3, Y + 1.35, -2.6] }, run: () => (letter.visible = false) },
    ],
    finish: '빨랫줄에 걸린 옛날 편지들이 바람에 흔들려요.',
    reset: () => (letter.visible = false),
  });

  area.many(bunch.mesh(prop), [[-6.0, Y + 0.02, -4.7, 0, 1.4], [2.6, Y + 0.02, 5, 1, 1.3], [-1.6, Y + 0.02, 5.1, 2, 1.3]], false);
  crowd(area, [[-4.4, Y, 4.6, 0], [-3.6, Y, 4.4, 0.1], [3.4, Y, 4.6, -0.1], [4.3, Y, 4.3, 0], [5.4, Y, 4.6, 0.1], [-13, Y, 4.5, 0], [-14, Y, 4.3, 0.2], [-20, Y, 4.5, 0], [16, Y, 4.5, 0], [17, Y, 4.4, -0.2], [-6, Y, 16.8, N], [-3, Y, 16.9, N], [9, Y, 16.8, N], [-18, Y, 16.8, N], [24, Y, 16.8, N], [28, Y, 16.8, N]], { pose: 'cheer', bounce: 0.05, beat: 1.4, seed: 21, coats: ['#f4efe4', '#8fb8d8', '#f29a7a', '#f2c84a', '#7fae9a'] });
  crowd(area, [[-12.3, Y + 0.42, -5.35, N], [15.4, Y + 0.42, -5.45, N], [-19.6, Y + 0.42, -5.25, N]], { pose: 'sit', seed: 6 });
  crowd(area, [[-24, Y, -1.4, 1.5], [-22.9, Y, -1.4, -1.5], [13, Y, -2.4, 2.6], [33, Y, 1, -1.2]], { seed: 14 });
  streetLamps(area, [-30, -11, 0, 17, 34].map((x) => [x, -5.9] as const), { post: '#4a6a78', tall: 4 });
  bulbs(area, [[[-30, 6.4, 16.4], [-10, 6.4, 4.4], 1], [[-10, 6.4, 16.4], [10, 6.4, 4.4], 1], [[10, 6.4, 16.4], [30, 6.4, 4.4], 1]], { colors: ['#ffd257', '#ff8fa8', '#8fd8ff'] });
  gateway(area, 8.6, 1.6, -2.2, Y);

  area.onUpdate((dt, time) => {
    // 전차는 옆을 보고 천천히 지나간다.
    if (goalX < starX - 40) starX = goalX;
    starX += Math.sign(goalX - starX) * Math.min(Math.abs(goalX - starX), dt * 3.6);
    star.position.set(starX, Y, 8.6);
    star.rotation.y = E;
    march += ((night ? 1 : 0) - march) * Math.min(1, dt * 0.35);
    giants.forEach((group, k) => {
      group.position.x = -33 - k * 8 + march * 29;
      group.rotation.z = 0.03 * Math.sin(time * 1.4 + k);
    });
    nightLamps.forEach((lamp) => (lamp.power += ((night ? 26 : 0) - lamp.power) * Math.min(1, dt)));
  });
};
