import type { Object3D } from 'three';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { fbm, smoothstep } from '../../world/noise';
import type { Area } from '../area';
import { bulbs, crowd, falling, gateway, recolor } from '../decor';
import { lump, Shape, snowyPine } from '../plants';
import { hills, railing, row, scatter, show, streetLamps, within, Y } from '../scape';

const N = Math.PI;
const E = Math.PI / 2;
const W = -Math.PI / 2;

/** 얼음이 떠다니는 강과 강가 광장, 언덕 위의 성, 돌집이 늘어선 옛 거리와 얼음 궁전 */
export default async (area: Area): Promise<void> => {
  const [town, boats] = await Promise.all([area.model('quebec'), area.model('boats')]);
  const node = (name: string) => (town.get(name) ?? boats.get(name)) as Object3D;
  const { sound } = area.stage;
  const { prop } = area.stage.world.materials;
  const { choose, timing, mix, trace, write } = games(sound);

  area.hour = 16 * 60 + 40;
  area.arrive = [0, 4, N];
  area.walk = [[-36, 36, -12, 22], [6, 14, 20, 40]];
  area.floor = 'snow';
  area.snow = () => 1;
  area.waves = 0.25;
  area.flight = { from: [140, 70, -110], to: [-120, 30, -60], eye: [0, 5, 22] };

  area.ground({
    width: 230,
    depth: 220,
    sea: true,
    height: (x, z) => {
      const bank = smoothstep(-12.6, -14.6, z);
      const cliff = 13 * smoothstep(43, 56, z) * smoothstep(-70, -30, x) * (1 - smoothstep(80, 104, Math.abs(x)));
      return (Y + cliff + hills(x, z, 60, 104, 14) * smoothstep(10, 60, z)) * (1 - bank) - bank * 2.6;
    },
    paint: (x, z, y) => {
      if (y < -0.4) return { color: '#5a7f94', layer: 'sand' };
      const street = within(x, z, [6.4, 13.6, 15, 41], 1) + within(x, z, [-34, 34, -8, -3], 1.4) + within(x, z, [-3, 3, -6, 14], 1.4);
      if (y > 3 && y < 12) return { color: fbm(x / 6, y / 3, 3) > 0.5 ? '#8b8f98' : '#e8eef6', layer: fbm(x / 6, y / 3, 3) > 0.5 ? 'stone' : 'snow' };
      return street > 0.5 ? { color: fbm(x / 2, z / 2, 2) > 0.42 ? '#d3dce8' : '#a9a6a4', layer: 'snow' } : { color: '#f2f6fc', layer: 'snow' };
    },
  });
  railing(area, [[-36, -12.2], [-4, -12.2]], { color: '#3a4250' });
  railing(area, [[4, -12.2], [36, -12.2]], { color: '#3a4250' });

  // 언덕 위의 성과 건너편 마을
  area.place(node('chateau'), -6, 13.3, 68, N, 1.25);
  const across = new Shape();
  for (let k = 0; k < 16; k++) across.box([-75 + k * 10, 0, -92 - (k % 3) * 5], [5, 2.6 + (k % 4), 5], ['#a8584a', '#d8cbb0', '#7a8a9a'][k % 3], 'stone').cone([-75 + k * 10, 2.6 + (k % 4), -92 - (k % 3) * 5], 4.2, 0.2, 2.4, 4, () => '#f0f5fc', 'snow');
  for (const [x, r] of [[-100, 26], [-60, 20], [-14, 24], [36, 28], [84, 24]]) across.ball([x, -6, -122], r, 0.6, () => '#dfe8f2', 'snow', 6, 14, 0.12);
  show(area, across);

  // 옛 거리
  const tints = ['#ffffff', '#ffe4c8', '#dfe8f4', '#f6dcd0'];
  row(area, [node('stone-house')], { from: [16.8, 19], step: [0, 7.5], count: 3, heading: W, solid: [3.7, 3, -0.2], colors: tints });
  row(area, [node('stone-house')], { from: [3.2, 21], step: [0, 7.5], count: 3, heading: E, solid: [3.7, 3, -0.2], colors: [...tints].reverse() });
  row(area, [node('stone-house')], { from: [22, 13], step: [7.6, 0], count: 2, heading: N, solid: [3.7, 3, -0.2], colors: ['#ffe4c8', '#dfe8f4'] });
  bulbs(area, [18, 22, 26, 30, 34, 38].map((z) => [[6.2, 5.2, z], [13.8, 5.2, z + 1], 0.7] as const), { colors: ['#ffd89a', '#fff0cc'] });
  streetLamps(area, [[6.8, 24], [13.3, 28], [6.8, 33], [13.3, 37], [-9, -9.6], [9, -9.6], [-24, -9.6], [24, -9.6], [-4, 9]], { color: '#ffc885', post: '#2f3642' });

  // 얼음 궁전. 문을 지나면 푸른 방이 나온다.
  const gate: [number, number, number] = [-21, 5, N];
  area.place(node('ice-castle'), gate[0], Y, gate[1], gate[2]);
  area.box(-26.2, 5, 3.6, 1.9);
  area.box(-15.8, 5, 3.6, 1.9);
  const ice = new Shape();
  const glowing = new Shape();
  const brick = (x: number, y: number, z: number, w: number, d: number, k: number) => ice.box([x, y, z], [w, 0.72, d], ['#cdeefb', '#e4f7ff', '#b6e2f6'][k % 3], 'snow');
  for (let j = 0; j < 5; j++) {
    for (let k = 0; k < 9; k++) {
      const shift = (j % 2) * 0.6;
      brick(-26.6 + k * 1.4 + shift * 0.4, Y + j * 0.74, 18.2, 1.36, 0.8, k + j);
      if (k < 8) for (const x of [-27.2, -14.8]) brick(x, Y + j * 0.74, 7.6 + k * 1.4 + shift * 0.4, 0.8, 1.36, k * 2 + j);
    }
  }
  for (const x of [-25, -17]) for (const z of [9.5, 15.4]) {
    ice.cone([x, Y, z], 0.46, 0.34, 3.4, 8, (up) => (up > 0.5 ? '#c8ecff' : '#8fd0f0'), 'snow').cone([x, Y + 3.4, z], 0.34, 0.62, 0.4, 8, () => '#d8f2ff', 'snow');
    glowing.ball([x, Y + 4.05, z], 0.3, 1, () => '#7fd8ff', 'none', 5, 8, 0.1);
    area.post(x, z, 0.5);
  }
  // 긴 의자, 탁자, 천장에 매달린 결정
  ice.box([-21, Y, 16.6], [2.6, 0.42, 0.9], '#b8e2f6', 'snow').box([-21, Y, 17.15], [2.8, 1.15, 0.34], '#a8d8f0', 'snow').box([-21, Y + 0.42, 16.55], [2.4, 0.07, 0.8], '#f3ece0', 'fabric');
  ice.cone([-21, Y, 14.9], 0.2, 0.42, 0.62, 10, () => '#c8ecff', 'snow').cone([-21, Y + 0.62, 14.9], 0.56, 0.56, 0.08, 16, () => '#d8f2ff', 'snow').disc([-21, Y + 0.7, 14.9], 0.56, 16, '#e4f7ff', 'snow');
  for (let k = 0; k < 6; k++) {
    const a = (k / 6) * Math.PI * 2;
    glowing.ball([-21 + Math.cos(a) * 0.75, Y + 3.3, 13 + Math.sin(a) * 0.75], 0.13, 1.7, () => '#a0e4ff', 'none', 5, 6, 0).ball([-21 + Math.cos(a) * 0.4, Y + 2.95, 13 + Math.sin(a) * 0.4], 0.1, 1.7, () => '#ffd8f0', 'none', 5, 6, 0);
  }
  ice.cone([-21, Y + 3.4, 13], 0.9, 0.06, 0.5, 12, () => '#d8f2ff', 'snow').box([-21, Y + 3.9, 13], [12.6, 0.24, 0.34], '#b8e2f6', 'snow').box([-21, Y + 3.9, 9.5], [12.6, 0.24, 0.34], '#b8e2f6', 'snow').box([-21, Y + 3.9, 16], [12.6, 0.24, 0.34], '#b8e2f6', 'snow');
  show(area, ice, 0.2);
  show(area, glowing, 1);
  area.box(-21, 18.2, 6.6, 0.4);
  area.box(-27.2, 12.4, 0.4, 5.8);
  area.box(-14.8, 12.4, 0.4, 5.8);
  area.box(-21, 16.8, 1.4, 0.6);
  area.post(-21, 14.9, 0.55);
  const colors: Record<string, string> = { '깊은 바다 파랑': '#5fb8ff', '오로라 초록': '#6fffc0', '새벽 분홍': '#ff9ad0' };
  const hall = [area.lamp(-21, 2.6, 12.4, { color: '#5fb8ff', power: 9, reach: 9, always: true }), area.lamp(-21, 2.2, 6.6, { color: '#7fd0ff', power: 6, reach: 7, always: true })];
  area.doing({
    id: 'quebec/castle',
    label: '얼음 궁전에서 쉬기',
    at: [-21, Y, 12.6],
    reach: 2.6,
    places: [
      { at: [-20.58, Y + 0.48, 16.45], heading: N, clip: 'sit' },
      { at: [-21.42, Y + 0.48, 16.45], heading: N, clip: 'sit' },
    ],
    view: { eye: [-19.6, Y + 1.7, 12.6], look: [-21.1, Y + 1.0, 16.4] },
    line: '벽도 의자도 잔도 전부 얼음이에요. 털가죽 덮개는 따뜻해요.',
    steps: [
      { label: '빛 색 고르기', game: choose('방을 무슨 빛으로 채울까요?', [{ name: '깊은 바다 파랑', color: '#5fb8ff' }, { name: '오로라 초록', color: '#6fffc0' }, { name: '새벽 분홍', color: '#ff9ad0' }]), line: (result) => `얼음 속까지 ${result}으로 물들었어요.`, sound: 'sparkle', wait: 3, view: { eye: [-21, Y + 1.8, 8.2], look: [-21, Y + 1.8, 16.6] }, run: (result) => hall.forEach((lamp) => (lamp.color = colors[result] ?? '#5fb8ff')) },
      { label: '얼음 잔 부딪히기', line: '쨍! 잔이 녹기 전에 마셔야 해요.', item: 'glass', clip: 'reach', sound: 'ornament', wait: 2.2, view: { eye: [-19.6, Y + 1.7, 12.6], look: [-21.1, Y + 1.0, 16.4] } },
      { label: '숨소리 듣기', game: timing({ title: '아주 조용히', guide: '하얀 입김이 가장 클 때 눌러요.', button: '후', rounds: 3, pace: 1.7 }), line: '눈이 소리를 다 먹어서 숨소리만 들려요.', wait: 2 },
      { label: '벽에 이름 새기기', game: write('얼음 벽에 새길 말', '새기기'), line: (result) => `“${result}” 봄이 오면 강으로 흘러가겠죠.`, clip: 'reach', hearts: true, sound: 'tick', wait: 2.6 },
    ],
    finish: '하룻밤 자는 손님도 있대요. 우리는 다음에요.',
  });

  // 메이플 사탕
  const stand: [number, number] = [-7, 12];
  area.place(node('maple-stand'), stand[0], Y, stand[1], N);
  area.box(stand[0], stand[1] + 0.1, 1.8, 1.0);
  area.steam([[stand[0] - 1.72, Y + 1.0, stand[1] - 0.15, 0.6]]);
  area.fire(stand[0] - 1.72, Y + 0.08, stand[1] - 0.15, 0.32);
  const syrup = new Shape();
  for (let k = 0; k < 5; k++) syrup.box([-0.5 + k * 0.25, 0, 0], [0.07, 0.018, 0.42], '#c9782a', 'none', 0.05 * (k % 3));
  const poured = syrup.mesh(prop);
  poured.visible = false;
  area.put(poured, stand[0], Y + 0.895, stand[1] - 0.12);
  area.doing({
    id: 'quebec/taffy',
    label: '눈 위에 메이플 사탕 만들기',
    at: [stand[0], Y, stand[1] - 1.7],
    reach: 1.9,
    places: [
      { at: [stand[0] - 0.4, Y, stand[1] - 1.05], heading: 0 },
      { at: [stand[0] + 0.4, Y, stand[1] - 1.05], heading: 0 },
    ],
    view: { eye: [stand[0] - 2.5, Y + 1.6, stand[1] + 0.7], look: [stand[0] + 0.1, Y + 0.95, stand[1] - 0.7] },
    line: '구리 솥에서 단풍나무 수액이 보글보글 졸아들어요.',
    steps: [
      { label: '눈 위에 시럽 붓기', game: timing({ title: '시럽 붓기', guide: '국자가 눈 바로 위에 올 때 기울여요.', button: '붓기', rounds: 3, pace: 1.4 }), line: '치익. 뜨거운 시럽이 눈에 닿자 말랑하게 굳어요.', sound: 'sizzle', clip: 'reach', wait: 2.4, view: { eye: [stand[0] + 1.35, Y + 1.8, stand[1] - 1.5], look: [stand[0] + 0.1, Y + 0.85, stand[1] - 0.1], still: true }, run: () => (poured.visible = true) },
      { label: '막대에 돌돌 감기', game: trace('사탕 감기', '빙글빙글 안쪽으로 감아요.', '다 감았어요', (t) => [0.5 + Math.cos(t * 12.6) * 0.36 * (1 - t * 0.7), 0.5 + Math.sin(t * 12.6) * 0.36 * (1 - t * 0.7)], '#c9782a'), line: (result) => `${result}점짜리 막대 사탕이에요. 반짝반짝해요.`, item: 'skewer', clip: 'reach', wait: 2, run: () => (poured.visible = false) },
      { label: '한입 맛보기', line: '이가 딱 붙었어요. 둘 다 말을 못 하고 웃기만 해요.', clip: 'reach', hearts: true, wait: 2.6, view: { eye: [stand[0] - 1.9, Y + 1.6, stand[1] + 1.2], look: [stand[0], Y + 1.05, stand[1] - 1.0] } },
      { label: '하나 더 만들어 바꿔 먹기', line: '남이 만들어 준 게 더 달아요. 정말이에요.', clip: 'reach', sound: 'sparkle', wait: 2 },
    ],
    finish: '장갑이 조금 끈적해졌지만 괜찮아요.',
    reset: () => (poured.visible = false),
  });

  // 강 위의 카누
  const floes: [number, number, number, number, number][] = [];
  for (let k = 0; k < 46; k++) {
    const x = -84 + ((k * 37) % 168);
    const z = -20 - ((k * 23) % 62);
    floes.push([x, -0.12, z, k, 1.2 + (k % 5) * 0.55]);
  }
  const floe = new Shape().cone([0, 0, 0], 1.25, 1.12, 0.3, 9, (up) => (up > 0.5 ? '#f4f9ff' : '#a8d0e4'), 'snow', 0.18).cone([0, 0.3, 0], 1.12, 0.02, 0.03, 9, () => '#f4f9ff', 'snow', 0.18).mesh(prop);
  const drift = area.many(floe, floes, false);
  const crews = [['#ffffff', '#d8402f', -2.6], ['#cfe0ff', '#3f6fd0', 2.4], ['#ffe8b8', '#e8a23a', 7.4]].map(([hull, coat, x], k) => {
    const canoe = area.place(recolor(node('ice-canoe'), hull as string), 0, 0, 0);
    const people = crowd(area, [[0, -0.02, 0.75, 0], [0, -0.02, -0.75, 0]], { pose: 'sit', coats: [coat as string], hats: true, seed: k + 3 });
    canoe.add(people);
    canoe.position.set(x as number, 0, -58 - k * 3);
    canoe.rotation.y = 0;
    return { canoe, x: x as number, from: -60 - k * 2.4, k };
  });
  let race = 0;
  let racing = false;
  let favourite = 0;
  const flags = ['#d8402f', '#3f6fd0', '#e8a23a'].map((color) => {
    const cloth = new Shape();
    cloth.cone([0, 0, 0], 0.014, 0.014, 0.9, 5, () => '#8a6a4a', 'wood').box([0.22, 0.56, 0], [0.42, 0.3, 0.015], color, 'fabric').box([0.22, 0.68, 0], [0.42, 0.06, 0.02], '#ffffff', 'fabric');
    const mesh = cloth.mesh(prop);
    mesh.visible = false;
    area.put(mesh, -0.02, Y + 0.95, -11.85);
    return mesh;
  });
  const river = { eye: [0.3, Y + 2.3, -7.4], look: [0.1, Y + 0.7, -17] } as const;
  area.doing({
    id: 'quebec/canoe',
    label: '얼음 카누 경주 응원하기',
    at: [0, Y, -9.8],
    reach: 2.4,
    places: [
      { at: [0.45, Y, -11.2], heading: N },
      { at: [-0.45, Y, -11.2], heading: N },
    ],
    view: { eye: [1.9, Y + 1.5, -13.6], look: [-0.1, Y + 1.1, -10.8] },
    line: '얼음이 떠다니는 강을 카누로 건너는 경주래요.',
    steps: [
      { label: '응원할 팀 고르기', game: choose('어느 팀을 응원할까요?', [{ name: '빨간 단풍 팀', color: '#d8402f' }, { name: '파란 강 팀', color: '#3f6fd0' }, { name: '노란 등불 팀', color: '#e8a23a' }]), line: (result) => `${result} 깃발을 받아 왔어요.`, clip: 'cheer', wait: 2, run: (result) => { favourite = Math.max(0, ['빨간 단풍 팀', '파란 강 팀', '노란 등불 팀'].indexOf(result)); flags.forEach((mesh, k) => (mesh.visible = k === favourite)); race = 0; } },
      { label: '출발 신호 기다리기', line: '뿌우! 카누 세 척이 한꺼번에 강으로 뛰어들었어요.', sound: 'bell', clip: 'cheer', wait: 5, view: river, run: () => (racing = true) },
      { label: '영차 소리 맞추기', game: timing({ title: '영차, 영차', guide: '노가 물에 닿는 순간에 외쳐요.', button: '영차!', rounds: 5, pace: 1 }), line: '얼음 위에서는 배를 밀고, 물에서는 노를 저어요!', clip: 'cheer', sound: 'cheer', wait: 5, view: river },
      { label: '결승선에서 환호하기', line: '이겼어요! 선수들이 코끝에 고드름을 달고 웃어요.', clip: 'cheer', sound: 'cheer', hearts: true, wait: 4, view: { eye: [2.0, Y + 2.1, -8.0], look: [-0.5, Y + 0.6, -14] } },
    ],
    finish: '목이 다 쉬었어요. 따뜻한 걸 마시러 가요.',
    reset: () => {
      racing = false;
      flags.forEach((mesh) => (mesh.visible = false));
    },
  });

  // 옛 거리에서 눈 맞기
  const snow = falling(area, 'snow', 420);
  snow.level = 0.45;
  const balls = new Shape();
  for (const [x, y, z] of [[0, 0, 0], [0.17, 0, 0.05], [0.08, 0, 0.17], [0.09, 0.12, 0.08]]) balls.ball([x, y + 0.08, z], 0.09, 1, () => '#ffffff', 'snow', 5, 8, 0.05);
  area.many(balls.mesh(prop), [[8.2, Y, 26.6, 0], [11.9, Y, 26.4, 2]]);
  area.doing({
    id: 'quebec/oldtown',
    label: '옛 거리에서 눈 맞기',
    at: [10, Y, 25],
    reach: 2.4,
    places: [
      { at: [10.75, Y, 27], heading: W },
      { at: [9.25, Y, 27], heading: E },
    ],
    view: { eye: [10.2, Y + 1.6, 22.4], look: [10, Y + 1.25, 28.5] },
    line: '창문마다 노란 불. 눈이 소리 없이 내려요.',
    steps: [
      { label: '혀 내밀어 눈 맛보기', game: timing({ title: '눈송이 받기', guide: '눈송이가 가운데 올 때 앙!', button: '앙', rounds: 3, pace: 1.5 }), line: (result) => `${result.split('/')[0]}송이를 먹었어요. 맛은 겨울 맛이에요.`, wait: 1.8, run: () => (snow.level = 1) },
      { label: '눈 뭉쳐 던지기', line: '퍽! 모자에 정통으로 맞았어요. 웃느라 반격을 못 했어요.', clip: 'throw', sound: 'thud', wait: 2.4 },
      { label: '도망가다 붙잡히기', line: '미끄러질 뻔한 걸 꼭 안아서 잡았어요.', clip: 'cheer', hearts: true, sound: 'cheer', wait: 2.4, view: { eye: [12.2, Y + 1.5, 24.8], look: [9.9, Y + 1.1, 27.1] } },
      { label: '화해의 코코아', game: mix('화해의 코코아', '두 가지를 넣어요.', [{ name: '마시멜로', color: '#fffaf0' }, { name: '계핏가루', color: '#a8623a' }, { name: '메이플 시럽', color: '#c9782a' }, { name: '생크림', color: '#fbf3e4' }], 2, '젓기'), line: (result) => `${josa(result, '을/를')} 듬뿍. 손부터 녹아요.`, item: 'cup', clip: 'reach', wait: 2.2 },
    ],
    finish: '돌아보니 발자국 네 줄이 나란해요.',
    reset: () => (snow.level = 0.45),
  });

  area.many(snowyPine(prop, 0.8), [...scatter(area, 110, [-104, 104, 44, 104], (x, z, y) => (Math.abs(x + 6) < 26 && z > 54) || y < 1, 9, [0.9, 1.7]), [-32, Y, 20, 1, 1.4], [-30, Y, -2, 2, 1.1], [32, Y, 6, 3, 1.3], [-11, Y, 20, 4, 1.2], [34, Y, -4, 1, 1]]);
  for (const [x, z] of [[-32, 20], [-30, -2], [32, 6], [-11, 20], [34, -4]]) area.post(x, z, 0.7);
  area.many(lump(prop, '#f0f5fc', 'snow', 0.5), [[-34, Y, 10, 0, 2], [30, Y, 0, 1, 1.8], [-10, Y, -5, 2, 0.9], [15, Y, 4, 3, 1.4], [6.4, Y, 38, 0, 1]]);
  crowd(area, [[-5, Y, -10.8, N], [-6, Y, -10.9, N], [-7.6, Y, -10.8, 3], [4.6, Y, -10.8, N], [5.6, Y, -10.9, 3.3], [7.4, Y, -10.8, N], [-10, Y, -10.8, N], [10, Y, -10.8, 3]], { pose: 'cheer', hats: true, bounce: 0.06, beat: 1.6, seed: 8 });
  crowd(area, [[-10.4, Y, 9.6, 0.4], [-11.4, Y, 10.2, 1], [16, Y, -5, 1.4], [17.2, Y, -5, -1.4], [7.8, Y, 35, 0.4], [12.4, Y, 32.4, -2], [-17.4, Y, 1.4, 0.5], [24, Y, 2, 2]], { hats: true, seed: 15 });
  gateway(area, 6, 6, -2.4, Y);
  area.lamp(-6, 24, 60, { power: 60, reach: 40, color: '#ffd8a0' });

  area.onUpdate((dt, time) => {
    race = racing ? race + dt : 0;
    drift.position.x = 1.6 * Math.sin(time * 0.05);
    for (const { canoe, x, from, k } of crews) {
      // 고른 팀이 조금 먼저 닿는다.
      const pace = k === favourite ? 1 : 0.86 + k * 0.02;
      const go = Math.min(1, (race * pace) / 17);
      const z = from + (-17.4 - (k === favourite ? 0 : 1.6) - from) * go;
      const wait = racing ? 1 : 0;
      canoe.position.set(x + 0.8 * Math.sin(z * 0.24 + k) * wait, 0.04 * Math.sin(time * 1.3 + k) + 0.1 * Math.max(0, Math.sin(z * 0.5 + k)), z);
      canoe.rotation.set(0.05 * Math.sin(race * 5 + k) * wait, 0.12 * Math.sin(z * 0.24 + k + 1.5) * wait, 0.03 * Math.sin(time + k));
    }
  });
};
