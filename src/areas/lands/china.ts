import { Mesh, MeshStandardMaterial, BoxGeometry, type Object3D } from 'three';
import { tune } from '../../world/air';
import { games } from '../../ui/games';
import type { Area } from '../area';
import { bulbs, crowd, falling, gateway, glimmer, recolor } from '../decor';
import { lump, Shape, snowyPine } from '../plants';
import { Ride } from '../ride';
import { beside, hills, paved, railing, row, scatter, show, skyline, stoneWall, streetLamps, within, Y } from '../scape';

/** 서쪽은 얼음으로 지은 성과 미끄럼틀, 동쪽은 강을 따라 늘어선 옛 은행 거리 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('china');
  const node = (name: string) => nodes.get(name) as Object3D;
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, timing, mix, write, quiz } = games(sound);

  area.hour = 17 * 60 + 38;
  area.arrive = [0, 20, Math.PI + 0.5];
  area.walk = [[-46, 30.6, -30, 26]];
  area.waves = 0.2;
  area.snow = (x) => (x < 4 ? 1 : 0);
  area.flight = { from: [130, 64, -100], to: [-110, 34, -30], eye: [4, 5, 32] };
  area.sail = { from: [66, 0, 130], to: [52, 0, 20], eye: [24, 6, 4] };

  area.ground({
    width: 220,
    depth: 200,
    sea: true,
    height: (x, z) => {
      const river = within(x, z, [33, 74, -120, 120], 1.6);
      return (Y + hills(x < 33 ? x : 0, z, 52, 100, 14) + 6 * within(x, z, [82, 120, -120, 120], 8)) * (1 - river) - river * 4;
    },
    paint: (x, z, y) => {
      if (y < 0) return paved('#66707a');
      if (x > 80) return { color: '#4f5f52', layer: 'grass' };
      if (x > 6 && x < 34 && Math.abs(z) < 34) return paved(x > 26 ? '#a79f92' : x > 13 ? '#8d8a88' : '#9b958c');
      const walked = within(x, z, [-34, 6, 6, 16], 2) + within(x, z, [-26, -12, -26, 16], 2);
      return { color: walked > 0.4 ? '#c9d6ea' : '#eaf1fb', layer: 'snow' };
    },
  });
  stoneWall(area, [[32.2, -60], [32.2, 60]], { low: -3, top: Y + 0.02, thick: 1 });
  railing(area, [[30.9, -30], [30.9, 26]]);

  // 얼음 성
  area.put(node('ice-tower'), -34, Y, -22);
  area.post(-34, -22, 3.6);
  for (const [x, z, s, tint] of [[-44, -14, 0.62, '#ffc4e0'], [-22, -28, 0.55, '#c4ffe6'], [-46, -30, 0.8, '#d9c8ff'], [-8, -28, 0.7, '#ffd9b0']] as const) {
    area.place(recolor(node('ice-tower'), tint), x, Y, z, x, s);
    area.post(x, z, 3.6 * s);
  }
  for (const [x, z, color] of [[-34, -17, '#8fd0ff'], [-22, -23, '#7dffd0'], [-8, -23, '#ffc58a'], [-40, -8, '#ff9ad0'], [-19, 4, '#a9c8ff']] as const) area.lamp(x, 3, z, { color, power: 14, reach: 13 });
  const blocks = new Shape();
  for (let k = 0; k < 26; k++) {
    const a = k * 0.42;
    const [x, z] = k < 13 ? [-46 + k * 3.3, 19.5] : [-47, 18 - (k - 13) * 3.4];
    blocks.box([x, Y, z], [2.9, 1 + 0.5 * Math.abs(Math.sin(a * 3)), 0.9], k % 2 ? '#bfe2fb' : '#d6c9ff', 'none', k < 13 ? 0 : Math.PI / 2);
  }
  show(area, blocks, 0.22);
  area.box(-26, 19.5, 21, 0.6);
  glimmer(area, [-28, 4, -16], 16, 90, ['#9fe0ff', '#ffb8e2', '#c7b0ff'], 0.2);

  // 미끄럼틀. 남쪽으로 내려온다.
  const slide: [number, number, number] = [-19, -6, 0];
  area.place(node('ice-slide'), slide[0], Y, slide[1], slide[2]);
  area.box(slide[0], slide[1] - 0.4, 1.6, 7.4);
  area.box(slide[0], slide[1] - 9.8, 1.2, 2.2);

  // 옛 은행 거리
  const banks = row(area, [node('bund-house')], { from: [17.5, -24], step: [0, 15], count: 4, heading: Math.PI / 2, solid: [6.9, 3.9, 0.2], colors: ['#ffffff', '#ffe8cf', '#e6ecf5'] });
  banks.forEach((bank) => {
    area.lamp(...beside(bank, -3.6, 5.6, Y + 2.8), { power: 9, reach: 9 });
    area.lamp(...beside(bank, 3.6, 5.6, Y + 2.8), { power: 9, reach: 9 });
  });
  skyline(area, [[96, -70, 11, 34], [102, -46, 12, 52], [98, -24, 9, 40], [104, -4, 13, 66], [98, 18, 10, 46], [103, 40, 12, 58], [97, 62, 11, 30], [108, 80, 13, 40]], { wall: '#3b3f5e', light: '#ffcf9a' });
  const pearls = new Shape().cone([92, 2, 6], 1.4, 0.8, 34, 12, () => '#9a86b5', 'none').ball([92, 14, 6], 4.6, 1, () => '#d86aa8', 'none', 7, 14, 0).ball([92, 30, 6], 3, 1, () => '#d86aa8', 'none', 7, 14, 0).cone([92, 36, 6], 0.4, 0.05, 14, 8, () => '#ffd0e6', 'none');
  show(area, pearls, 0.24);

  // 금관 진열장
  area.put(node('crown-case'), 9.6, Y, 9.4, -Math.PI / 2);
  area.post(9.6, 9.4, 0.5);
  const glass = new Mesh(new BoxGeometry(0.63, 0.82, 0.63), tune(new MeshStandardMaterial({ color: '#dff2ff', transparent: true, opacity: 0.16, roughness: 0.05, metalness: 0.1 }), undefined, 'plain'));
  glass.position.set(9.6, Y + 1.29, 9.4);
  area.group.add(glass);
  const shine = area.lamp(8.9, 2.4, 9.4, { color: '#ffe2a8', power: 6, reach: 5, always: true });
  const pavilion = new Shape();
  for (const [x, z] of [[7.4, 6.8], [7.4, 12], [12, 6.8], [12, 12]]) pavilion.cone([x, Y, z], 0.13, 0.12, 3.3, 9, () => '#8f2f28', 'wood');
  pavilion.box([9.7, Y + 3.3, 9.4], [5.6, 0.16, 6.2], '#6b2f2a', 'wood').cone([9.7, Y + 3.44, 9.4], 4.4, 0.3, 1.5, 4, () => '#7f9a94', 'shingle');
  show(area, pavilion);

  // 전골 상
  const pot = new Shape().cone([-2.4, Y, -6.4], 0.72, 0.72, 0.06, 16, () => '#7a4a30', 'wood').cone([-2.4, Y, -6.4], 0.5, 0.62, 0.42, 14, () => '#8a5638', 'wood').cone([-2.4, Y + 0.42, -6.4], 0.95, 0.95, 0.06, 20, () => '#a86a42', 'wood').cone([-2.4, Y + 0.48, -6.4], 0.3, 0.36, 0.2, 18, () => '#c98f4a', 'metal');
  show(area, pot);
  [new Shape().box([-2.56, Y + 0.6, -6.4], [0.3, 0.04, 0.5], '#d8402a'), new Shape().box([-2.24, Y + 0.6, -6.4], [0.3, 0.04, 0.5], '#f2e3bd')].forEach((shape) => show(area, shape));
  const dishes = new Shape();
  for (const [dx, dz, c] of [[0.62, 0.2, '#c8554a'], [0.45, -0.52, '#7fae5c'], [-0.6, 0.35, '#f0e2c8'], [-0.5, -0.5, '#e8a35a']] as const) dishes.cone([-2.4 + dx, Y + 0.48, -6.4 + dz], 0.13, 0.17, 0.03, 12, () => '#f4f1ea', 'none').ball([-2.4 + dx, Y + 0.53, -6.4 + dz], 0.11, 0.5, () => c, 'none', 4, 8, 0.2);
  const plates = show(area, dishes);
  const steam = area.steam([[-2.4, Y + 0.9, -6.4, 0.36]]);
  area.post(-2.4, -6.4, 0.75);
  const seats = new Shape().ball([-2.4 - 1.25, Y + 0.12, -6.4], 0.34, 0.42, () => '#b5473c', 'fabric', 4, 10, 0).ball([-2.4 + 1.25, Y + 0.12, -6.4], 0.34, 0.42, () => '#2f5f80', 'fabric', 4, 10, 0);
  show(area, seats);
  area.lamp(-2.4, 2.8, -6.4, { power: 9, reach: 7 });

  streetLamps(area, [[28, -26], [28, -12], [28, 2], [28, 16], [4.6, 1], [-6, 17], [-26, 15]], { color: '#ffcf96' });
  bulbs(area, [[[-8, 4.6, 17], [-20, 4.6, 17], 0.7], [[-20, 4.6, 17], [-32, 4.6, 17], 0.7], [[4.6, 4, 1], [-6, 4, 17], 0.8]], { colors: ['#9fe0ff', '#ffb8e2', '#fff3d6'] });
  area.many(snowyPine(prop, 0.7), scatter(area, 80, [-100, 0, -95, 90], (x, z) => within(x, z, [-50, 8, -36, 30], 2) > 0, 3, [0.8, 1.6]));
  area.many(lump(prop, '#eaf2fc', 'snow', 0.5), [[-43, Y, 5, 0, 1.6], [-10, Y, -14, 1, 1.2], [-40, Y, 14, 2, 1.3], [-4, Y, 14.6, 3, 0.9]]);
  crowd(area, [[-26, Y, 6.5, 2.7], [-25, Y, 7, 2.9], [-14, Y, 5, -2.6], [-13, Y, 5.6, -2.8], [-30, Y, -10, 3], [-6, Y, 6, 1], [-12.4, Y, 11.6, 0.4]], { hats: true, bounce: 0.02, beat: 0.8 });
  crowd(area, [[29.6, Y, -20, Math.PI / 2], [29.7, Y, -19, Math.PI / 2], [29.6, Y, -1.6, Math.PI / 2], [29.6, Y, 10, Math.PI / 2], [29.7, Y, 11, Math.PI / 2], [24, Y, -13, 0.3], [25.6, Y, 7, 2.6]], { bounce: 0.02, beat: 0.6, seed: 13 });
  gateway(area, 5.4, 23.6, Math.PI + 0.9, Y);
  const snow = falling(area, 'snow', 260);
  snow.level = 0.45;

  // 미끄럼틀 타기
  const board = new Shape().box([0, -0.02, -0.1], [1.5, 0.07, 1.15], '#c8402f', 'fabric').mesh(prop);
  area.add(
    new Ride(area, {
      id: 'china/slide',
      label: '얼음 미끄럼틀 오르기',
      at: [slide[0] - 2.6, Y, slide[1] + 9.6],
      reach: 3,
      exit: { at: [slide[0], Y, slide[1] + 11.4], heading: 0 },
      vehicle: board,
      path: [[0, 4.02, -5.6], [0, 3.94, -4.9], [0, 3.44, -3.6], [0, 2.38, -1], [0, 1.24, 1.8], [0, 0.44, 4.4], [0, 0.18, 6.4], [0, 0.14, 8.4], [0, 0.1, 10.6]].map(([x, y, z]) => [slide[0] + x, Y + y, slide[1] + z] as const),
      seconds: 7.5,
      seats: [
        { at: [0.36, 0.05, -0.2] },
        { at: [-0.36, 0.05, -0.2] },
      ],
      tilt: true,
      pace: (t) => (t < 0.2 ? 0.2 * t * t : 0.008 + (1 - (1 - (t - 0.2) / 0.8) ** 1.9) * 0.992),
      line: '계단을 올라 꼭대기에 앉았어요. 생각보다 높아요.',
      start: '손잡고 출발',
      views: [
        { until: 0.4, eye: [0.3, 1.5, 3.6], look: [0, 0.75, 0] },
        { until: 0.72, eye: [-1.9, 1.25, 2.9], look: [0.2, 0.6, 0] },
        { until: 1, eye: [2.4, 1.6, 4.4], look: [0, 0.7, 0] },
      ],
      notes: [
        { when: 0.04, sound: 'whoosh' },
        { when: 0.28, line: '으아아아!', sound: 'whoosh' },
        { when: 0.8, line: '눈가루를 날리며 멈췄어요.', sound: 'thud' },
      ],
      finish: '볼이 새빨개졌어요. 한 번 더 탈까요?',
    }),
  );

  let promised = 0;
  const heart = new Shape();
  for (let k = 0; k < 26; k++) {
    const t = (k / 26) * Math.PI * 2;
    heart.box([-34 + 0.075 * 16 * Math.sin(t) ** 3, Y + 6.1 + 0.075 * (13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t)), -18.1], [0.16, 0.16, 0.12], '#ff5f8a');
  }
  const sign = show(area, heart, 0.8);
  sign.visible = false;
  area.doing({
    id: 'china/promise',
    label: '얼음 탑 앞에서 약속하기',
    at: [-34, Y, -14.6],
    reach: 2.6,
    places: [
      { at: [-34.42, Y, -15.4], heading: 0.45 },
      { at: [-33.58, Y, -15.4], heading: -0.45 },
    ],
    view: { eye: [-32.4, 1.7, -10.2], look: [-34.3, 2.5, -17.6] },
    line: '강에서 떠 온 얼음으로 지은 탑이에요. 안에서 빛이 나요.',
    steps: [
      { label: '얼음 벽 만져 보기', line: '장갑 너머로도 차가워요. 속에 물방울이 갇혀 있어요.', clip: 'reach', wait: 1.8 },
      { label: '올해의 약속 적기', game: write('올해 꼭 지킬 약속을 적어요', '얼음에 새기기'), line: (result) => `“${result}”`, sound: 'sparkle', wait: 2.2 },
      { label: '새끼손가락 걸기', line: '이 얼음은 봄에 녹아도, 약속은 남아요.', clip: 'heart-left', hearts: true, sound: 'bell', wait: 2.6, view: { eye: [-33.8, 1.45, -12.2], look: [-34.1, 1.35, -16.4] }, run: () => (promised = 1) },
      { label: '탑 꼭대기 올려다보기', line: '하트 모양 불이 우리를 위해 켜졌어요.', wait: 3, view: { eye: [-33.2, 1.2, -11], look: [-34, 5, -19] } },
    ],
    finish: '낭만의 약속이 하나 늘었어요.',
    reset: () => (promised = 0),
  });

  area.doing({
    id: 'china/bund',
    label: '강변에서 야경 보기',
    at: [29.4, Y, -7],
    reach: 2.4,
    places: [
      { at: [30.1, Y, -7.4], heading: Math.PI / 2 },
      { at: [30.1, Y, -6.6], heading: Math.PI / 2 },
    ],
    view: { eye: [25.6, 2.3, -3.6], look: [36, 3.6, -9] },
    line: '이쪽은 백 년 된 은행들, 저쪽은 새로 지은 탑들이에요.',
    steps: [
      { label: '시계탑 종소리 듣기', line: '뎅, 뎅. 강 건너까지 울려 퍼져요.', wait: 3, view: { eye: [30.4, 1.9, -9.6], look: [20, 6.4, -2], still: true }, run: () => [0, 1, 2].forEach((k) => setTimeout(() => sound.bell(0.8), k * 1000)) },
      { label: '같은 것 다른 것', game: quiz({ title: '우리는 어느 쪽?', questions: [{ text: '살고 싶은 곳은?', options: ['오래된 돌집', '높은 새 탑'] }, { text: '강을 건널 때는?', options: ['느린 나룻배', '반짝이는 터널'] }, { text: '야경에는?', options: ['따뜻한 차', '달콤한 탕후루'] }] }), line: (result) => `${result.split(',').join(', ')}. 다음에는 그렇게 해 봐요.` },
      { label: '배 지나가는 것 보기', line: '불을 켠 배가 강물에 금빛 줄을 그어요.', wait: 3, hearts: true, view: { eye: [28.4, 1.6, -9.6], look: [31.6, 1.35, -5.6] } },
    ],
    finish: '강바람에 목도리를 한 번 더 감아요.',
  });

  area.doing({
    id: 'china/crown',
    label: '황금 관 들여다보기',
    at: [7.6, Y, 9.4],
    reach: 1.9,
    places: [
      { at: [8.35, Y, 9], heading: Math.PI / 2 },
      { at: [8.35, Y, 9.8], heading: Math.PI / 2 },
    ],
    view: { eye: [11.9, 2.0, 11.4], look: [8.8, 1.25, 9.3] },
    line: '멀리서 빌려 온 천오백 년 된 금관이래요.',
    steps: [
      { label: '불 비추기', line: '금빛 가지 끝마다 작은 잎이 떨려요.', sound: 'sparkle', wait: 2, run: () => (shine.power = 16) },
      { label: '무엇을 닮았을까', game: choose('저 모양은 무엇일까요?', [{ name: '나뭇가지', note: '하늘에 닿는 나무' }, { name: '사슴뿔', note: '해마다 새로 나는 뿔' }, { name: '불꽃', note: '꺼지지 않는 빛' }]), line: (result) => `“나는 ${result} 같아.” 둘의 답이 달라도 재밌어요.`, view: { eye: [9.0, 1.75, 11.9], look: [9.4, 1.4, 9.3] } },
      { label: '왕관 쓴 척하기', line: '허리를 세우고, 턱을 살짝 들고. 두 분 전하 납시오.', clip: 'cheer', hearts: true, wait: 2.2, view: { eye: [11.2, 1.7, 13], look: [8.7, 1.2, 9.5] } },
    ],
    finish: '유리에 두 사람 얼굴이 나란히 비쳐요.',
    reset: () => (shine.power = 6),
  });

  let eaten = 0;
  area.doing({
    id: 'china/hotpot',
    label: '두 가지 맛 훠궈 먹기',
    at: [-2.4, Y, -4.9],
    reach: 2.2,
    places: [
      { at: [-3.65, Y + 0.24, -6.4], heading: Math.PI / 2, clip: 'sit' },
      { at: [-1.15, Y + 0.24, -6.4], heading: -Math.PI / 2, clip: 'sit' },
    ],
    view: { eye: [-2.2, 2.3, -2.6], look: [-2.4, 0.95, -6.9] },
    line: '빨간 국물과 하얀 국물이 반씩 끓어요.',
    steps: [
      { label: '재료 넣기', game: mix('훠궈 재료', '네 가지를 골라요.', [{ name: '얇은 고기', color: '#c8554a' }, { name: '배추', color: '#b9d27a' }, { name: '버섯', color: '#d8c0a0' }, { name: '두부', color: '#f6efdc' }, { name: '새우 완자', color: '#f0a890' }, { name: '넓은 당면', color: '#c9c4bb' }], 4, '냄비에 넣기'), line: '보글보글, 고기는 열만 세고 건져요.', sound: 'sizzle', wait: 2.4, run: () => (steam.scale.y = 1.4) },
      { label: '때맞춰 건지기', game: timing({ title: '하나, 둘, 셋, 지금!', guide: '알맞게 익었을 때 건져요.', button: '건지기', rounds: 4, pace: 1.3 }), line: (result) => `${result.split('/')[0]}점을 딱 맞게 건졌어요.`, clip: 'reach', item: 'fork', run: () => (eaten = 1) },
      { label: '매운 국물 한 입', line: '입술이 얼얼해요. 물, 물!', clip: 'reach', wait: 2, hearts: true, view: { eye: [-0.2, 1.7, -3.4], look: [-2.7, 1.05, -6.6] } },
      { label: '탕후루로 마무리', line: '얇은 설탕이 바사삭 깨져요.', item: 'skewer', clip: 'reach', sound: 'ornament', wait: 2 },
    ],
    finish: '속이 뜨끈해서 눈밭도 거뜬해요.',
    reset: () => (eaten = 0),
  });

  area.onUpdate((dt) => {
    sign.visible = promised > 0;
    plates.scale.y += ((eaten ? 0.985 : 1) - plates.scale.y) * Math.min(1, dt * 4);
  });
};
