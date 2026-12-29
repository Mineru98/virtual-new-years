import { Group, type Object3D } from 'three';
import { games } from '../../ui/games';
import { smoothstep } from '../../world/noise';
import type { Area } from '../area';
import { bulbs, crowd, firework, gateway, recolor, timeline } from '../decor';
import { bush, roundTree, Shape } from '../plants';
import { Ride } from '../ride';
import { headwear, hills, scatter, show, streetLamps, Y } from '../scape';

const N = Math.PI;

/** 노을이 지는 야자수 해변과 바다를 낀 도로. 하와이와 괌의 새해를 함께 담았다. */
export default async (area: Area): Promise<void> => {
  const [palms, isle, america, car] = await Promise.all([area.model('palms'), area.model('philippines'), area.model('america'), area.model('car')]);
  const node = (name: string) => (palms.get(name) ?? isle.get(name) ?? america.get(name) ?? car.get(name)) as Object3D;
  const { stage } = area;
  const { sound } = stage;
  const { prop } = stage.world.materials;
  const { timing, mix, trace, quiz, pairs } = games(sound);
  const { later, clear } = timeline(area);

  area.hour = 14 * 60 + 40;
  area.arrive = [0, 6, N];
  area.walk = [[-38, 38, -13, 18]];
  area.floor = 'sand';
  area.waves = 0.8;
  area.flight = { from: [140, 60, -110], to: [-110, 30, -60], eye: [0, 5, 22] };

  const coast = (x: number) => -14 + 2.6 * Math.sin(x / 15) - 0.0016 * x * x;
  const road = (x: number) => 21 + 2.2 * Math.sin(x / 26);
  area.ground({
    width: 236,
    depth: 200,
    sea: true,
    height: (x, z) => {
      const shore = coast(x);
      const slope = smoothstep(shore + 6, shore - 6, z);
      const rise = (12 * smoothstep(30, 54, z) + hills(x, z, 34, 96, 46)) * smoothstep(27, 44, z);
      return (Y + rise) * (1 - slope) - slope * 0.7 - smoothstep(shore - 6, shore - 54, z) * 4.4;
    },
    paint: (x, z, y) => {
      if (y < -1.1) return { color: '#6fb6b0', layer: 'sand' };
      const away = Math.abs(z - road(x));
      if (away < 3.1) return away < 0.1 && Math.floor((x + 200) / 2.2) % 2 ? { color: '#f6e6a0', layer: 'asphalt' } : { color: '#5a5e66', layer: 'asphalt' };
      if (z > 8 + 1.6 * Math.sin(x / 7)) return { color: y > 9 ? '#4f7f42' : '#6f9c4c', layer: 'grass' };
      return { color: y < 0.12 ? '#cdb58c' : '#f4e2b8', layer: 'sand' };
    },
  });
  const cones = new Shape();
  cones.cone([-104, -4, -74], 46, 26, 11, 20, () => '#4f7a46', 'grass', 0.1).cone([-104, 7, -74], 26, 13, 9, 20, () => '#5d7a4c', 'grass', 0.1).cone([-104, 16, -74], 13, 8, 5, 20, () => '#6f6f5e', 'stone', 0.08).cone([-104, 21, -74], 8, 5, -1.6, 20, () => '#5a5048', 'stone', 0.08);
  for (const [x, z, r] of [[78, -96, 22], [98, -84, 16], [60, -112, 12]]) cones.ball([x, -5, z], r, 0.5, (up) => (up > 0.3 ? '#5a8050' : '#6a6458'), 'grass', 6, 14, 0.2);
  for (const [x, z] of [[-30, -60], [18, -82], [50, -58]]) cones.box([x, 0, z], [1.2, 0.5, 4], '#f7f3ea', 'none', x).cone([x, 0.5, z], 1.5, 0.05, 5.6, 3, () => '#fff0dc', 'fabric');
  show(area, cones);

  // 야자나무, 파라솔, 바닷가 가게
  const trees: [number, number, number, number, number][] = [[-34, Y, 1, 2.2, 1.1], [-27, Y, 5, 3.6, 1], [-19, Y, -2, 2.8, 1.15], [-12, Y, 9, 4, 1.05], [7, Y, 9.6, 2.4, 1.1], [15, Y, 1.4, 1.9, 1], [23, Y, 7, 3.2, 1.15], [31, Y, 2, 2.2, 1.05], [37, Y, 9, 2.8, 1], [-38, Y, 11, 3, 1.1]];
  area.many(node('palm-a'), trees);
  trees.forEach(([x, , z]) => area.post(x, z, 0.35));
  area.many(node('palm-b'), Array.from({ length: 13 }, (_, k): [number, number, number, number, number] => [-96 + k * 16, Y, road(-96 + k * 16) + (k % 2 ? 5.4 : -5), k, 1.1]));
  area.place(node('beach-bar'), 20.5, Y, -3.4, -0.7);
  area.box(20.5, -3.6, 2.6, 2, -0.7);
  for (const [i, [x, z, turn]] of ([[-25, -6.4, N], [28.6, -7, N + 0.2], [34, -5.4, N - 0.1]] as const).entries()) {
    area.place(recolor(node('parasol'), ['#ffd9b0', '#a8e0d8', '#ffb8b0'][i]), x, Y, z, turn);
    area.post(x, z, 0.7);
  }
  area.bench({ id: 'pacific-shade', label: '파라솔 아래 앉기', seats: [[-24.38, -6.42], [-25.62, -6.42]], y: Y + 0.39, heading: N, distance: 4.6 });
  area.many(bush(prop, ['#e8608a', '#4f8a42', '#f2a03c']), [[-30, Y, 9.6, 0, 0.6], [-16, Y, 11, 1, 0.6], [12.6, Y, 11.6, 2, 0.7], [28, Y, 11, 3, 0.6], [-6, Y, 13.4, 1, 0.5]]);
  area.many(node('bougain'), [[-21.6, Y, 10.6, 0], [3.4, Y, 12.4, 1], [33, Y, 12, 2]]);
  area.many(roundTree(prop, ['#3f7a3a', '#5a9444', '#4a8640'], '#6b4d3a', 5), scatter(area, 130, [-108, 108, 34, 98], () => false, 7, [0.9, 1.8]));

  // 모닥불과 횃불
  const camp: [number, number] = [-6, -5.6];
  area.fire(camp[0], Y + 0.1, camp[1], 0.6);
  const wood = new Shape();
  for (let k = 0; k < 7; k++) wood.cone([camp[0] + 0.45 * Math.cos(k * 0.9), Y, camp[1] + 0.45 * Math.sin(k * 0.9)], 0.13, 0.1, 0.16, 7, () => '#8a8478', 'stone').box([camp[0] + 0.15 * Math.cos(k * 2), Y + 0.04 * (k % 3), camp[1] + 0.15 * Math.sin(k * 2)], [0.09, 0.09, 0.7], '#5d4736', 'bark', k * 0.9);
  wood.box([camp[0], Y, camp[1] + 1.95], [2.2, 0.38, 0.42], '#8a6a4a', 'bark').box([camp[0], Y + 0.38, camp[1] + 1.95], [2.0, 0.03, 0.4], '#a8825a', 'wood');
  const torches: [number, number][] = [[-10.4, -8.4], [-1.6, -8.4], [-10.8, -1.6], [-1.4, -1.8]];
  for (const [x, z] of torches) {
    wood.cone([x, Y, z], 0.045, 0.045, 1.7, 7, () => '#a8854e', 'wood').cone([x, Y + 1.7, z], 0.05, 0.1, 0.2, 8, () => '#5d4736', 'wood');
    area.fire(x, Y + 1.9, z, 0.2);
    area.post(x, z, 0.15);
  }
  show(area, wood);
  area.post(camp[0], camp[1], 0.6);
  area.box(camp[0], camp[1] + 1.95, 1.1, 0.2);

  let shells = 0;
  const sea = { eye: [-6.4, Y + 1.9, 0.6], look: [-6, Y + 2.5, -15] } as const;
  const fireside = { eye: [-4.4, Y + 1.5, -6.6], look: [-6.1, Y + 0.95, -3.8] } as const;
  area.doing({
    id: 'pacific/midnight',
    label: '새해를 한 번 더 기다리기',
    at: [camp[0], Y, camp[1] + 3.2],
    reach: 2.2,
    places: [
      { at: [camp[0] + 0.4, Y + 0.4, camp[1] + 1.9], heading: N, clip: 'sit' },
      { at: [camp[0] - 0.4, Y + 0.4, camp[1] + 1.9], heading: N, clip: 'sit' },
    ],
    view: fireside,
    line: '날짜선을 넘어왔더니 여기는 아직 어제래요.',
    steps: [
      { label: '시차 퀴즈 풀기', game: quiz({ title: '여기는 지금 며칠?', questions: [{ text: '서울이 1월 1일 저녁 7시면, 하와이는?', options: ['1월 1일 자정', '1월 2일 자정'] }, { text: '서울보다 새해가 먼저 오는 곳은?', options: ['괌', '하와이'] }] }), line: '하와이는 열아홉 시간 늦고, 괌은 한 시간 빨라요.', sound: 'ornament', wait: 2.4 },
      { label: '시계를 열두 시 앞으로', line: '별이 가득해요. 옆자리 사람들도 하나둘 일어서요.', sound: 'tick', wait: 5, view: sea, run: () => stage.setClock(23 * 60 + 58, 2.4) },
      { label: '또 거꾸로 세기', game: timing({ title: '두 번째 카운트다운', guide: '이번에도 하나를 외칠 때 눌러요.', button: '새해다, 또!', rounds: 1, pace: 1.5 }), line: '두 번째 새해! 이번엔 더 잘 셌어요.', sound: 'cheer', clip: 'cheer', wait: 8, view: sea, run: () => {
        stage.setClock(1, 1);
        for (let k = 0; k < 16; k++) later(k * 0.5, () => { shells++; firework(area, [-20 + ((shells * 13) % 34), 2, -78 + (shells % 3) * 5], 32 + ((shells * 7) % 4) * 5, shells); });
      } },
      { label: '두 번째 소원 빌기', line: '첫 소원은 서울에 두고 왔으니, 하나 더 빌어도 돼요.', clip: 'reach', hearts: true, wait: 3, view: fireside },
    ],
    finish: '올해는 새해가 두 배니까 복도 두 배예요.',
    reset: () => clear(),
  });

  // 꽃목걸이
  const bench: [number, number] = [2.6, 1.4];
  const craft = new Shape();
  craft.box([bench[0], Y + 0.6, bench[1]], [1.9, 0.07, 0.8], '#b98a5a', 'wood');
  for (const a of [-0.8, 0.8]) for (const b of [-0.28, 0.28]) craft.box([bench[0] + a, Y, bench[1] + b], [0.08, 0.6, 0.08], '#8a6440', 'wood');
  const tubs = ['#f29ab2', '#ffffff', '#f2c04a', '#c86ad0', '#ff8a5a'];
  tubs.forEach((color, k) => {
    const x = bench[0] - 0.72 + k * 0.36;
    craft.cone([x, Y + 0.67, bench[1] - 0.16], 0.12, 0.16, 0.1, 12, () => '#a8783c', 'wood');
    for (let q = 0; q < 8; q++) craft.ball([x + 0.09 * Math.cos(q * 2.4), Y + 0.78 + 0.02 * (q % 2), bench[1] - 0.16 + 0.09 * Math.sin(q * 2.4)], 0.05, 0.6, () => color, 'none', 4, 6, 0.2);
  });
  show(area, craft);
  area.box(bench[0], bench[1], 0.95, 0.45);
  let garland = '#ffffff';
  const leis = headwear(area, () => recolor(node('lei'), garland), { y: 0.93, scale: 1.5 });
  const sample = area.put(node('lei').clone(), bench[0] + 0.2, Y + 0.7, bench[1] + 0.2);
  sample.visible = false;
  area.doing({
    id: 'pacific/lei',
    label: '꽃목걸이 엮기',
    at: [bench[0], Y, bench[1] + 1.3],
    reach: 1.8,
    places: [
      { at: [bench[0] - 0.4, Y, bench[1] + 0.8], heading: N },
      { at: [bench[0] + 0.4, Y, bench[1] + 0.8], heading: N },
    ],
    view: { eye: [bench[0] + 1.8, Y + 1.6, bench[1] - 1.5], look: [bench[0] - 0.1, Y + 0.95, bench[1] + 0.6] },
    line: '바구니마다 갓 딴 꽃이 가득해요. 달콤한 냄새가 나요.',
    steps: [
      { label: '꽃 고르기', game: mix('꽃 고르기', '세 가지를 골라 번갈아 꿰어요.', [{ name: '분홍 플루메리아', color: '#f29ab2' }, { name: '하얀 재스민', color: '#ffffff' }, { name: '노란 히비스커스', color: '#f2c04a' }, { name: '보라 난초', color: '#c86ad0' }, { name: '주황 금잔화', color: '#ff8a5a' }], 3, '꿰기'), line: '색을 번갈아 놓으니 노을 같아요.', clip: 'reach', wait: 1.6, run: (result) => { garland = result.includes('보라') ? '#e8c8ff' : result.includes('노란') ? '#fff0b0' : '#ffffff'; } },
      { label: '실에 꿰기', game: trace('꽃 꿰기', '꽃 가운데를 따라 바늘을 통과시켜요.', '매듭 짓기', (t) => [0.5 - Math.cos(t * Math.PI) * 0.38, 0.3 + Math.sin(t * Math.PI) * 0.44], '#f29ab2'), line: (result) => `${result}점! 마지막 매듭은 둘이 같이 묶었어요.`, clip: 'reach', sound: 'tick', wait: 1.8, run: () => (sample.visible = true) },
      { label: '서로 걸어 주기', line: '“알로하.” 목에 걸어 주고 볼을 살짝 맞댔어요.', clip: 'reach', hearts: true, sound: 'sparkle', wait: 3, run: () => { sample.visible = false; leis.on(); } },
      { label: '우쿨렐레에 맞춰 흔들흔들', line: '손끝은 파도, 허리는 바람이래요. 어렵네요.', clip: 'wave', wait: 3.4, view: { eye: [bench[0] - 2.4, Y + 1.5, bench[1] - 1.7], look: [bench[0], Y + 1.0, bench[1] + 0.6] }, run: () => [330, 392, 440, 392, 330, 294, 330].forEach((pitch, k) => later(k * 0.36, () => sound.note(pitch, 0.5))) },
    ],
    finish: '벗을 때는 바다에 띄워 보내 줘야 한대요.',
    reset: () => {
      leis.off();
      sample.visible = false;
      clear();
    },
  });

  // 해안 도로
  const ride = new Group();
  for (const name of ['car-body', 'car-glass', 'car-lamps', 'car-tails', 'car-steering']) ride.add(node(name).clone());
  const wheels = [[1, 1], [-1, 1], [1, -1], [-1, -1]].map(([sx, sz]) => {
    const wheel = node('car-wheel').clone();
    wheel.position.set(Math.abs(wheel.position.x) * sx, wheel.position.y, Math.abs(wheel.position.z) * sz);
    ride.add(wheel);
    return wheel;
  });
  const lane = (x: number, side: number): [number, number, number] => [x, Y + 0.02, road(x) + side * 1.55];
  const path: [number, number, number][] = [...Array.from({ length: 9 }, (_, k) => lane(4 - k * 11, 1)), [-92, Y + 0.02, road(-92)], ...Array.from({ length: 17 }, (_, k) => lane(-84 + k * 10.6, -1)), [94, Y + 0.02, road(94)], ...Array.from({ length: 8 }, (_, k) => lane(86 - k * 10.6, 1))];
  area.add(
    new Ride(area, {
      id: 'pacific/drive',
      label: '차 타고 해안 도로 달리기',
      at: [4, Y, 17.6],
      reach: 3.2,
      exit: { at: [4, Y, 17], heading: N },
      vehicle: ride,
      path,
      seconds: 64,
      seats: [
        { at: [0.29, 0.47, -0.16] },
        { at: [-0.29, 0.47, -0.16] },
      ],
      sway: (time) => [0.012 * Math.sin(time * 9), 0.006 * Math.sin(time * 4)],
      line: '지붕을 활짝 열었어요. 머리카락은 포기하기로 해요.',
      start: '시동 걸기',
      views: [
        { until: 0.12, eye: [3.2, 1.8, 4.2], look: [0, 0.8, 0] },
        { until: 0.34, eye: [1.2, 1.7, 2.6], look: [-0.05, 0.95, -0.2] },
        { until: 0.56, eye: [-4.4, 2.2, -3.4], look: [0.6, 0.8, 2] },
        { until: 0.78, eye: [-1.1, 1.65, 2.5], look: [0.05, 0.95, -0.2] },
        { until: 1, eye: [3.6, 2.4, -4], look: [-0.4, 0.8, 1.4] },
      ],
      notes: [
        { when: 0.05, line: '왼쪽은 산, 오른쪽은 바다예요.', sound: 'whoosh' },
        { when: 0.3, line: '여기 바람에서는 파인애플 냄새가 나요.' },
        { when: 0.52, line: '전망대예요! 바다가 끝도 없이 반짝여요.', sound: 'sparkle' },
        { when: 0.8, line: '같은 노래를 네 번째 듣는 중이에요.' },
      ],
      tools: [{ icon: 'hand', label: '두 팔 벌리기', act: () => {}, clip: 'cheer' }, { icon: 'horn', label: '빵빵', act: () => sound.horn() }],
      update: (dt, _, moving) => {
        if (moving) wheels.forEach((wheel) => (wheel.rotation.x += dt * 16));
      },
      finish: '차에서 내렸는데도 아직 바람을 맞는 것 같아요.',
    }),
  );

  // 별이 쏟아지는 해변
  const cloth = new Shape();
  for (let k = 0; k < 6; k++) cloth.box([11, Y, -8.4 + k * 0.36], [2.3, 0.025, 0.36], ['#3f9ab0', '#f7f3ea', '#ff8a6a'][k % 3], 'fabric');
  show(area, cloth);
  const upward = { eye: [11, Y + 1.15, -4.3], look: [10.6, Y + 3.4, -14], still: true } as const;
  area.doing({
    id: 'pacific/beach',
    label: '모래밭에 앉아 별 보기',
    at: [11, Y, -5.6],
    reach: 2,
    places: [
      { at: [11.4, Y + 0.05, -7.4], heading: N, clip: 'sit' },
      { at: [10.6, Y + 0.05, -7.4], heading: N, clip: 'sit' },
    ],
    view: { eye: [12.9, Y + 1.4, -10.2], look: [10.9, Y + 0.7, -7.3] },
    line: '모래가 아직 낮의 온기를 품고 있어요.',
    steps: [
      { label: '밤이 되기를 기다리기', line: '불빛이 멀어지자 하늘이 와르르 쏟아졌어요.', wait: 5, view: upward, run: () => stage.setClock(22 * 60 + 20, 1) },
      { label: '낯선 별자리 짝 맞추기', game: pairs({ title: '남쪽 바다의 별자리', guide: '같은 별자리끼리 짝을 맞춰요.', faces: [{ name: '용골자리', color: '#ffe0a0' }, { name: '비둘기자리', color: '#d8e4ff' }, { name: '토끼자리', color: '#ffd0dc' }, { name: '고물자리', color: '#c8f0e0' }] }), line: '서울에서는 땅끝에 걸려 있던 별이 여기서는 높이 떠 있어요.', wait: 2.4, view: upward },
      { label: '파도 소리에 숨 맞추기', game: timing({ title: '파도에 숨 맞추기', guide: '파도가 밀려올 때 들이쉬어요.', button: '들이쉬기', rounds: 3, pace: 2 }), line: '파도 셋에 숨 하나. 말이 필요 없는 시간이에요.', sound: 'pour', wait: 2.4, view: { eye: [9.4, Y + 1.1, -9.8], look: [11.1, Y + 0.75, -7.4] } },
      { label: '어깨에 기대기', line: '별똥별을 봤는데, 소원은 이미 이루어진 것 같아요.', hearts: true, clip: 'heart-left', wait: 3 },
    ],
    finish: '주머니에 모래가 조금 들어 있어요. 그대로 둘래요.',
  });

  crowd(area, [[-9, Y, -7.4, -2.6], [-9.8, Y, -5.6, 1.6], [-2.4, Y, -7.2, 2.7], [-2, Y, -4.6, -1.5], [18.6, Y, -6.6, 0.4], [26, Y, -8.6, 3], [32, Y, -8.8, 3.3], [-32, Y, -7, 3], [16.6, Y, 5, 1.2], [-14, Y, 3.4, 2.2]], { bounce: 0.03, beat: 0.9, seed: 9, coats: ['#ff8a6a', '#f2c84a', '#4fb0b8', '#f7f3ea', '#e87aa0'] });
  streetLamps(area, [-34, -14, 12, 32].map((x) => [x, road(x) - 4.2] as const), { post: '#5a4a3a', tall: 4 });
  bulbs(area, [[[-10.4, 3.2, -8.4], [-1.6, 3.2, -8.4], 0.5], [[-10.8, 3.2, -1.6], [-1.4, 3.2, -1.8], 0.5], [[15, 4.4, 1.4], [23, 4.4, 7], 0.8]], { colors: ['#ffd089', '#ff9a6a', '#8fe0d8'] });
  gateway(area, -7.6, 8.6, 2.6, Y);
};
