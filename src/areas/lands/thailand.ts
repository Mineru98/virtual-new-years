import type { Object3D } from 'three';
import { createWake } from '../../travel/vehicles';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import type { Area } from '../area';
import { bulbs, crowd, falling, firework, gateway, glimmer, recolor } from '../decor';
import { bush, roundTree, Shape } from '../plants';
import { Ride } from '../ride';
import { hills, paved, railing, scatter, show, skyline, stoneWall, streetLamps, within, Y } from '../scape';

/** 강 건너의 새벽 사원, 이쪽 강가의 나루와 부엌, 숲속의 황금 사원 */
export default async (area: Area): Promise<void> => {
  const [thai, boats, palms, vietnam] = await Promise.all([area.model('thailand'), area.model('boats'), area.model('palms'), area.model('vietnam')]);
  const node = (name: string) => (thai.get(name) ?? boats.get(name) ?? palms.get(name) ?? vietnam.get(name)) as Object3D;
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, timing, mix, write, rhythm } = games(sound);

  area.hour = 17 * 60 + 32;
  area.arrive = [6, 10, Math.PI + 0.35];
  area.walk = [[-42, 42, -9.2, 32], [-2.3, 2.3, -16.4, -8]];
  area.waves = 0.2;
  area.flight = { from: [140, 66, -80], to: [-120, 38, -46], eye: [4, 4, 26] };

  const river = (x: number, z: number) => within(x, z, [-140, 140, -62, -11], 2);
  area.ground({
    width: 220,
    depth: 200,
    sea: true,
    height: (x, z) => (Y + (z > 0 ? hills(x, z, 50, 100, 12) : 0) + 0.6 * within(x, z, [-140, 140, -120, -66], 3)) * (1 - river(x, z)) - river(x, z) * 4,
    paint: (x, z, y) => {
      if (y < 0) return paved('#7c7a68');
      if (z < -60) return within(x, z, [-34, 14, -92, -62], 3) > 0.4 ? paved('#c9bfae') : { color: '#5f7d4a', layer: 'grass' };
      if (within(x, z, [-42, 42, -11, -4], 1) > 0.5) return paved('#b8a58c', 'wood');
      if (within(x, z, [16, 40, 8, 31], 1) > 0.5) return paved('#d6c7a8');
      const path = within(x, z, [-40, 18, 6, 10], 1.2) + within(x, z, [-2, 3, -4, 28], 1.2);
      return path > 0.5 ? paved('#c2ab88') : { color: '#6b8a4c', layer: 'grass' };
    },
  });
  stoneWall(area, [[-80, -10.4], [-2.6, -10.4]], { low: -3, top: Y + 0.02, thick: 0.9 });
  stoneWall(area, [[2.6, -10.4], [80, -10.4]], { low: -3, top: Y + 0.02, thick: 0.9 });
  stoneWall(area, [[-80, -63.4], [80, -63.4]], { low: -3, top: Y + 0.8, thick: 1, colors: ['#b5a994', '#a39782'] });
  railing(area, [[-42, -9.4], [-2.6, -9.4]], { color: '#7a5a3c' });
  railing(area, [[2.6, -9.4], [42, -9.4]], { color: '#7a5a3c' });

  // 강 건너 새벽 사원
  area.place(node('prang'), -10, 0.9, -78, 0, 1.25);
  for (const [x, s] of [[-32, 0.5], [12, 0.5]] as const) area.place(node('prang'), x, 0.9, -74, 0, s);
  for (const [x, z, color] of [[-10, -63, '#ffbf6a'], [-24, -66, '#ff9a5a'], [4, -66, '#ff9a5a']] as const) area.lamp(x, 6, z, { color, power: 60, reach: 34 });
  glimmer(area, [-10, 5, -66], 16, 60, ['#ffd58a', '#ffb060'], 0.6);
  skyline(area, [[44, -92, 13, 34], [60, -100, 12, 46], [78, -94, 14, 28], [-62, -96, 13, 36], [-82, -92, 12, 26], [96, -104, 12, 40], [-100, -100, 14, 44]], { wall: '#4a4760' });

  // 나루와 배
  const pier = new Shape();
  for (let k = 0; k < 9; k++) pier.box([0, Y - 0.1, -9.6 - k * 0.82], [4.6, 0.14, 0.78], k % 2 ? '#8f6f50' : '#7f6246', 'wood');
  for (const x of [-2.4, 2.4]) for (const z of [-11, -13.6, -16.4]) pier.cone([x, -3, z], 0.15, 0.13, 4.5, 8, () => '#5d4736', 'bark');
  show(area, pier);
  area.deck(0, -12.8, 2.3, 3.8, Y + 0.04);
  area.lamp(-2.2, 2.4, -15.6, { power: 9, reach: 9 });
  area.lamp(2.2, 2.4, -11, { power: 9, reach: 9 });
  const posts = new Shape();
  for (const [x, z] of [[-2.4, -16.4], [2.4, -11]]) posts.cone([x, Y, z], 0.05, 0.04, 2.3, 6, () => '#5d4736', 'wood');
  show(area, posts);

  // 황금 사원
  const temple: [number, number, number] = [28, 23, Math.PI];
  area.place(node('gold-temple'), temple[0], Y, temple[1], temple[2]);
  area.box(28, 24.2, 3.4, 3.4);
  area.deck(28, 23, 4.3, 4, Y + 0.9);
  area.deck(28, 18.3, 1.3, 0.8, Y, 0.9, 0);
  area.lamp(28, 4.2, 17.6, { power: 14, reach: 11 });
  area.lamp(23, 2.6, 15, { power: 8, reach: 8 });
  area.lamp(33, 2.6, 15, { power: 8, reach: 8 });
  area.place(node('prang'), 38.2, Y, 27, 0, 0.36);
  area.post(38.2, 27, 3.2);
  area.post(18.6, 27.4, 1.4);
  area.place(recolor(node('prang'), '#ffe0a0'), 18.6, Y, 27.4, 0, 0.18);
  const lanternColors = ['#ff9a52', '#ffd257', '#ff7fa8', '#7fd0ff', '#9be08a'];
  const rope: [readonly [number, number, number], readonly [number, number, number], number][] = [[[17, 4.6, 12], [24, 4.8, 12], 0.5], [[24, 4.8, 12], [32, 4.8, 12], 0.6], [[32, 4.8, 12], [39, 4.6, 12], 0.5]];
  bulbs(area, rope, { colors: ['#ffd08a'] });
  lanternColors.forEach((color, c) => {
    const spots = Array.from({ length: 13 }, (_, k) => k).filter((k) => k % 5 === c).map((k) => {
      const x = 17.8 + k * 1.7;
      const [from, to] = x < 24 ? [17, 24] : x < 32 ? [24, 32] : [32, 39];
      const t = (x - from) / (to - from);
      return [x, 4.66 - 2.2 * t * (1 - t), 12, k] as const;
    });
    area.many(recolor(node('silk-lantern'), color, 0.55), spots, false);
  });
  const frames = new Shape();
  for (const x of [17, 24, 32, 39]) frames.cone([x, Y, 12], 0.08, 0.06, 4.6, 8, () => '#7a2f24', 'wood');
  show(area, frames);
  const mine = area.place(recolor(node('silk-lantern'), '#ffb04a', 0.8), 28, 4.75, 12, 0, 1.35);
  mine.visible = false;

  // 부엌
  area.put(node('cook-table'), -16, Y, 12);
  area.box(-16, 12, 0.85, 0.42);
  const kitchen = new Shape();
  for (const [x, z] of [[-19.4, 9.6], [-12.6, 9.6], [-19.4, 15], [-12.6, 15]]) kitchen.cone([x, Y, z], 0.1, 0.09, 3.1, 8, () => '#7a5236', 'wood');
  kitchen.cone([-16, Y + 3.05, 12.3], 5.6, 0.4, 2.1, 4, () => '#a5713f', 'fabric').box([-16, Y, 9.7], [5.4, 0.92, 0.7], '#8a5f3c', 'wood');
  for (let k = 0; k < 7; k++) kitchen.ball([-18.2 + k * 0.74, Y + 1.04, 9.7], 0.16, 0.8, () => ['#e2574a', '#7fae5c', '#f0c040', '#f29a4a', '#8fbf6a', '#d8402a', '#f4e6b8'][k], 'none', 4, 8, 0.1);
  show(area, kitchen);
  area.box(-16, 9.7, 2.7, 0.4);
  area.lamp(-16, 2.9, 12.6, { power: 14, reach: 9, always: true });
  const flame = area.fire(-16, Y + 0.72, 11.94, 0.16);
  flame.visible = false;
  const steam = area.steam([[-16, Y + 1.2, 11.94, 0.4]]);
  steam.visible = false;
  const noodles = show(area, new Shape().ball([-16, Y + 0.93, 11.94], 0.24, 0.32, (_, i) => (i % 3 ? '#e8b25a' : i % 2 ? '#7fae5c' : '#d8502f'), 'none', 5, 12, 0.3));
  noodles.visible = false;

  // 쉬는 정자
  const sala = new Shape().box([-32, Y, 16], [6.4, 0.5, 5], '#9a6d46', 'wood').cone([-32, Y + 3.5, 16], 5, 0.3, 2.2, 4, () => '#b0523a', 'shingle');
  for (const [x, z] of [[-34.8, 14], [-29.2, 14], [-34.8, 18], [-29.2, 18]]) sala.cone([x, Y + 0.5, z], 0.13, 0.11, 3.1, 8, () => '#8a5236', 'wood');
  for (const [x, c] of [[-32.7, '#e8dcc6'], [-31.3, '#e8dcc6']] as const) sala.box([x, Y + 0.5, 16], [0.95, 0.24, 2.1], c, 'fabric').box([x, Y + 0.74, 15.2], [0.6, 0.14, 0.34], '#c8785a', 'fabric');
  show(area, sala);
  area.box(-32, 14.2, 3.2, 0.3);
  area.box(-32, 16.2, 3.1, 2.1);
  area.lamp(-32, 3, 17.4, { power: 9, reach: 8, color: '#ffd0a0' });
  area.steam([[-29.8, Y + 0.9, 17.4, 0.2]]);

  streetLamps(area, [[-30, -7], [-16, -7], [9, -7], [24, -7], [38, -7], [-6, 9], [10, 11]], { color: '#ffcf90' });
  area.many(node('palm-a'), [[-38, Y, -4, 1], [-22, Y, -3, 2.5], [14, Y, -3, 4], [33, Y, -3.4, 0.6], [-39, Y, 24, 2], [-9, Y, 24, 5], [12, Y, 27, 1.4]]);
  for (const [x, z] of [[-38, -4], [-22, -3], [14, -3], [33, -3.4], [-39, 24], [-9, 24], [12, 27]]) area.post(x, z, 0.35);
  area.many(roundTree(prop, ['#4f7f3f', '#5f9148', '#44703a'], '#6b4d3a', 5), scatter(area, 110, [-100, 100, 20, 92], (x, z) => within(x, z, [-43, 43, -12, 33], 1) > 0, 4));
  area.many(roundTree(prop, ['#4f7f3f', '#5f9148'], '#6b4d3a', 6), scatter(area, 50, [-104, 104, -108, -68], (x, z) => within(x, z, [-40, 20, -96, -60], 1) > 0, 9));
  area.many(bush(prop, ['#d86a9a', '#5f8f48', '#e88ab0']), [[-20.6, Y, 16], [-11.4, Y, 16, 1], [-36.4, Y, 11.6, 2, 1.2], [-27.6, Y, 11.4, 3], [20, Y, 13.6], [36, Y, 13.6, 1], [8, Y, 22, 2, 1.3], [-24, Y, 26, 1, 1.5]]);
  crowd(area, [[-11, Y, -8.4, Math.PI], [-10, Y, -8.6, Math.PI], [-20, Y, -8.4, Math.PI], [12, Y, -8.5, Math.PI], [13, Y, -8.3, Math.PI], [19, Y, -8.5, Math.PI]], { bounce: 0.02, beat: 0.7, coats: ['#f0c040', '#e2574a', '#f4efe4', '#5fa8a0'] });
  crowd(area, [[24.6, Y, 14.6, 0.4], [31.6, Y, 14.4, -0.3], [32.6, Y, 13.8, -0.5], [-12.4, Y, 6.4, 2], [-20, Y, 7.4, 0.8]], { bounce: 0.015, beat: 0.5, seed: 17, coats: ['#f4efe4', '#f0b060', '#c8785a'] });
  gateway(area, 13, 12.6, Math.PI + 0.9, Y);
  const petals = falling(area, 'petal', 200);
  petals.level = 0.3;

  const boat = node('long-boat');
  const wake = createWake(5, 18);
  wake.position.z = -4;
  boat.add(wake);
  area.add(
    new Ride(area, {
      id: 'thailand/river',
      label: '강 배 타기',
      at: [0, Y, -15],
      reach: 2.6,
      exit: { at: [0, Y, -14], heading: 0 },
      vehicle: boat,
      path: [[3.6, 0, -15], [6, 0, -24], [22, 0, -40], [12, 0, -53], [-10, 0, -56], [-32, 0, -50], [-40, 0, -36], [-26, 0, -24], [-8, 0, -19], [-3.4, 0, -15.4]],
      seconds: 58,
      seats: [
        { at: [0.33, 0.385, 0] },
        { at: [-0.33, 0.385, 0] },
      ],
      sway: (time) => [0.045 * Math.sin(time * 1.1), 0.02 * Math.sin(time * 0.9)],
      line: '꽃을 매단 긴 배에 나란히 앉았어요.',
      start: '강으로 나가기',
      views: [
        { until: 0.2, eye: [8, 3.4, 9], look: [0, 1, 0] },
        { until: 0.5, eye: [1.3, 1.6, 3.2], look: [-0.1, 0.85, -0.4] },
        { until: 0.72, eye: [0.2, 1.55, -2.4], look: [-3, 2.6, 8] },
        { until: 1, eye: [-1.5, 1.5, 2.8], look: [0.2, 0.85, -0.3] },
      ],
      notes: [
        { when: 0.06, line: '뱃사공이 모터 줄을 힘껏 당겨요.', sound: 'whoosh' },
        { when: 0.36, line: '물 위로 새벽 사원이 가까워져요.' },
        { when: 0.52, line: '열, 아홉, 여덟… 새해예요!', sound: 'cheer', run: () => [0, 1, 2, 3, 4].forEach((k) => setTimeout(() => firework(area, [k % 2 ? -14 + k * 6 : -104 + k * 9, 2, k % 2 ? -88 : -54], k % 2 ? 50 : 34, 1010 + k), k * 700)) },
        { when: 0.78, line: '강물에 불꽃이 하나하나 떠 있어요.', sound: 'sparkle' },
      ],
      tools: [{ icon: 'hand', label: '손 흔들기', act: () => {}, clip: 'wave' }],
      finish: '강 위에서 새해를 맞았어요.',
    }),
  );

  area.doing({
    id: 'thailand/temple',
    label: '황금 사원에 등 달기',
    at: [28, Y, 14.2],
    reach: 2.6,
    places: [
      { at: [27.6, Y, 13.2], heading: Math.PI },
      { at: [28.4, Y, 13.2], heading: Math.PI },
    ],
    view: { eye: [29.8, 1.8, 8.4], look: [27.8, 2.7, 15.5] },
    line: '지붕 끝마다 금빛이 흘러요. 신발은 벗어 두었어요.',
    steps: [
      { label: '등 고르기', game: choose('태어난 해의 등을 달아요', [{ name: '양 등', color: '#ffd257' }, { name: '토끼 등', color: '#ff9ac0' }, { name: '별 등', color: '#7fd0ff' }, { name: '연꽃 등', color: '#9be08a' }]), line: (result) => `${josa(result, '을/를')} 골랐어요.`, item: 'lantern' },
      { label: '두 이름 적기', game: write('등 꼬리에 적을 이름', '꼬리에 적기'), line: (result) => `꼬리에 “${result}” 두 줄을 적었어요.`, clip: 'reach', wait: 1.8 },
      { label: '줄에 걸기', line: '바람이 불자 꼬리가 살랑거려요.', item: 'none', clip: 'cheer', sound: 'bell', hearts: true, wait: 2.6, view: { eye: [28.6, 1.4, 9.2], look: [27.9, 3.2, 13.4] }, run: () => (mine.visible = true) },
      { label: '두 손 모으고 인사하기', line: '사와디 삐 마이. 새해 복 많이 받으세요.', clip: 'bow', wait: 3, view: { eye: [30, 1.7, 9.8], look: [27.8, 1.5, 14.5] } },
    ],
    finish: '우리 등이 제일 천천히 흔들려요.',
    reset: () => (mine.visible = false),
  });

  let cooking = 0;
  area.doing({
    id: 'thailand/cook',
    label: '태국 요리 수업 듣기',
    at: [-16, Y, 13.4],
    reach: 2.2,
    places: [
      { at: [-16.4, Y, 12.85], heading: Math.PI },
      { at: [-15.6, Y, 12.85], heading: Math.PI },
    ],
    view: { eye: [-16.2, 1.9, 9.85], look: [-16, 1.15, 12.6] },
    line: '앞치마를 두르고 큰 팬 앞에 섰어요.',
    steps: [
      { label: '재료 고르기', game: mix('볶음면 재료', '네 가지를 골라요.', [{ name: '쌀국수', color: '#f6efdc' }, { name: '새우', color: '#f0a07a' }, { name: '숙주', color: '#e9eccb' }, { name: '달걀', color: '#f7d25a' }, { name: '땅콩', color: '#c99a5e' }, { name: '부추', color: '#5f9148' }], 4, '도마에 올리기'), line: (result) => `${josa(result, '이/가')} 준비됐어요.`, sound: 'ornament' },
      { label: '불 켜고 볶기', game: timing({ title: '센 불에 볶기', guide: '팬이 뜨거울 때 휙 뒤집어요.', button: '뒤집기', rounds: 4, pace: 1.2 }), line: (result) => `${result.split('/')[0]}번이나 멋지게 뒤집었어요.`, clip: 'throw', sound: 'sizzle', wait: 2.4, view: { eye: [-14.7, 1.8, 10.5], look: [-16.1, 1.1, 12.4] }, run: () => (cooking = 1) },
      { label: '라임 짜기', line: '새콤한 냄새에 침이 고여요.', clip: 'reach', wait: 1.8, run: () => (cooking = 2) },
      { label: '맛보여 주기', line: '선생님이 엄지를 들었어요. 합격이래요.', item: 'fork', clip: 'reach', hearts: true, sound: 'cheer', wait: 2.4, view: { eye: [-16.2, 1.7, 10.2], look: [-16, 1.2, 12.7] } },
    ],
    finish: '요리법이 적힌 종이도 받았어요.',
    reset: () => (cooking = 0),
  });

  area.doing({
    id: 'thailand/massage',
    label: '정자에서 쉬기',
    at: [-32, Y, 20],
    reach: 2.6,
    places: [
      { at: [-32.7, Y + 0.74, 16.6], heading: 0, clip: 'sit' },
      { at: [-31.3, Y + 0.74, 16.6], heading: 0, clip: 'sit' },
    ],
    view: { eye: [-31.2, 2.1, 21.4], look: [-32.1, 1.5, 15.6] },
    line: '풀벌레 소리와 물소리만 들려요.',
    steps: [
      { label: '향 고르기', game: choose('어떤 향이 좋아요?', [{ name: '레몬그라스', color: '#cfe08a' }, { name: '재스민', color: '#fff6e0' }, { name: '생강', color: '#e8c06a' }]), line: (result) => `${result} 향이 은은하게 번져요.`, wait: 1.8 },
      { label: '박자 맞춰 어깨 두드리기', game: rhythm({ title: '어깨 두드리기', guide: '내려오는 점에 맞춰 톡톡.', lanes: 3, notes: Array.from({ length: 14 }, (_, k): [number, number, number] => [1.2 + k * 0.55, [0, 1, 2, 1][k % 4], [262, 330, 392, 330][k % 4]]) }), line: (result) => `${result.split('/')[0]}번 톡톡. 어깨가 말랑해졌어요.`, clip: 'reach', hearts: true, wait: 2 },
      { label: '꽃차 마시기', line: '파란 꽃차에 라임을 넣자 보랏빛이 됐어요.', item: 'cup', clip: 'reach', sound: 'pour', wait: 2, view: { eye: [-32.8, 1.9, 19.4], look: [-31.9, 1.4, 16.2] } },
      { label: '눈 감고 바람 듣기', line: '스르르, 둘 다 잠들 뻔했어요.', item: 'none', wait: 3.4 },
    ],
    finish: '몸이 깃털처럼 가벼워요.',
  });

  // 지나가는 배
  const taxi = area.place(recolor(node('long-boat'), '#d8f0ff'), 0, 0, 0);
  let along = 0;
  area.onUpdate((dt, time) => {
    along = (along + dt * 3.2) % 180;
    taxi.position.set(-90 + along, 0.04 * Math.sin(time), -33);
    taxi.rotation.y = Math.PI / 2;
    flame.visible = steam.visible = cooking === 1;
    noodles.visible = cooking > 0;
    if (cooking === 1) noodles.rotation.y = Math.sin(time * 5) * 0.1;
    mine.rotation.z = 0.12 * Math.sin(time * 1.4);
  });
};
