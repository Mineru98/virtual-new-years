import type { Object3D } from 'three';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { createWake } from '../../travel/vehicles';
import type { Area } from '../area';
import { bulbs, crowd, falling, firework, gateway, glimmer } from '../decor';
import { bush, roundTree, Shape } from '../plants';
import { Ride } from '../ride';
import { beside, hills, paved, railing, row, scatter, show, skyline, stoneWall, streetLamps, within, Y } from '../scape';

/** 불 켜진 탑들이 물에 비치는 항구. 이쪽에는 산책로와 꽃시장, 파스텔 저택이 있다. */
export default async (area: Area): Promise<void> => {
  const [city, palms] = await Promise.all([area.model('hongkong'), area.model('palms')]);
  const node = (name: string) => (city.get(name) ?? palms.get(name)) as Object3D;
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, timing, mix, pairs, scratch } = games(sound);

  area.hour = 17 * 60 + 36;
  area.arrive = [0, 6, Math.PI];
  area.walk = [[-40, 47, -12.2, 21]];
  area.waves = 0.35;
  area.flight = { from: [-140, 70, -70], to: [110, 40, -60], eye: [0, 3, 16] };
  area.sail = { from: [150, 0, -60], to: [40, 0, -32], eye: [4, 4.5, -11] };

  area.ground({
    width: 220,
    depth: 200,
    sea: true,
    height: (x, z) => (z < -12.6 ? -5 : z < -11 ? Y * ((z + 12.6) / 1.6) - 5 * ((-11 - z) / 1.6) : Y + hills(x, z, 50, 100, 16)),
    paint: (x, z, y) => {
      if (y < 0) return paved('#6f7a80');
      if (z < -5) return paved('#b9a58c', 'wood');
      if (within(x, z, [-40, 47, -5, 21], 1) > 0.5) return paved(Math.abs(x + 26) < 9 ? '#a8968a' : x > 14 ? '#c2b7a5' : '#9fa0a3');
      return y > 4 ? { color: '#4f6b48', layer: 'grass' } : { color: '#6d8258', layer: 'grass' };
    },
  });
  stoneWall(area, [[-60, -12.8], [70, -12.8]], { low: -4, top: Y + 0.02, thick: 0.9 });
  railing(area, [[-40, -12.1], [5.4, -12.1]]);
  railing(area, [[8.6, -12.1], [47, -12.1]]);

  // 물 건너의 탑들
  for (const [name, x, z, scale] of [['tower-a', -46, -118, 1], ['tower-b', -18, -126, 1.05], ['tower-c', 6, -120, 1.12], ['tower-a', 30, -128, 1.15], ['tower-b', 56, -118, 0.9], ['tower-c', -72, -128, 0.8]] as const) area.place(node(name), x, 0, z, 0, scale);
  skyline(area, [[-95, -124, 14, 30], [-60, -140, 13, 44], [-32, -142, 12, 36], [-5, -146, 14, 40], [18, -142, 12, 50], [44, -142, 14, 38], [72, -126, 13, 34], [88, -132, 15, 26], [102, -120, 12, 22]], { wall: '#33405c' });
  const isle = new Shape();
  for (let k = 0; k < 14; k++) isle.ball([-110 + k * 17, -6, -168 - (k % 3) * 8], 26 + (k % 4) * 6, 1.1, () => '#33443f', 'grass', 5, 9, 0.12);
  show(area, isle);
  glimmer(area, [0, 1.2, -100], 60, 90, ['#ffd58a', '#ff9ac0', '#8fd0ff'], 0.7);

  // 꽃시장
  const stalls = [...row(area, [node('flower-stall')], { from: [-34.5, 0.5], step: [0, 6.2], count: 3, heading: Math.PI / 2, solid: [1.8, 1.1] }), ...row(area, [node('flower-stall')], { from: [-18, 0.5], step: [0, 6.2], count: 3, heading: -Math.PI / 2, solid: [1.8, 1.1] })];
  ['복숭아꽃', '수선화', '금귤 화분', '난초', '국화', '버들강아지'].forEach((name, i) => {
    const board = area.sign(name, { width: 1.5, height: 0.28, color: '#8a2f22', size: 0.72 });
    const [x, , z] = beside(stalls[i], 0, 1.32);
    board.position.set(x, Y + 2.58, z);
    board.rotation.y = stalls[i][2];
    area.group.add(board);
    area.lamp(...beside(stalls[i], 0, 1.6, Y + 2.3), { power: 7, reach: 6 });
  });
  const peach: [number, number, number, number, number][] = [[-30, Y, -3, 1, 0.55], [-22.5, Y, -3, 2, 0.5], [-30.5, Y, 17.5, 3, 0.6], [-22, Y, 17.5, 4, 0.55]];
  area.many(roundTree(prop, ['#f29ab2', '#f7b9c8', '#e97f9f'], '#5b4438', 14), peach);
  for (const [x, , z] of peach) area.post(x, z, 0.3);
  bulbs(area, [0, 1, 2, 3].map((k) => [[-33.2, Y + 3.7, -1.5 + k * 5.4], [-19.2, Y + 3.7, 0.5 + k * 5.4], 0.6] as const), { colors: ['#ff6a4a', '#ffd08a'] });

  // 파스텔 저택
  const houses = row(area, [node('pastel-house')], { from: [20, 16.4], step: [9.6, 0], count: 3, heading: Math.PI, solid: [4.1, 1.55, -1], colors: ['#ffffff', '#ffd6d9', '#fff0c4'] });
  houses.forEach((house) => area.lamp(...beside(house, 0, 4, Y + 2.6), { power: 8, reach: 9 }));
  area.many(node('palm-b'), [[14.2, Y, 11.5, 1, 0.9], [24.8, Y, 10.8, 3, 0.85], [34.6, Y, 10.8, 5, 0.9], [44.2, Y, 11.4, 2, 0.8]]);
  for (const x of [14.2, 24.8, 34.6, 44.2]) area.post(x, 11, 0.3);
  area.many(bush(prop, ['#4f7a4a', '#e98fa6', '#6c9058']), [[17, Y, 12.4], [22.6, Y, 12.4, 1], [27, Y, 12.4, 2], [32, Y, 12.4, 3], [37, Y, 12.4, 1], [42, Y, 12.4, 2]]);

  // 딤섬 탁자
  area.put(node('dimsum'), 6, Y, 12.6);
  area.box(6, 12.6, 0.5, 0.5);
  area.lamp(6, 2.7, 12.6, { power: 9, reach: 6, always: true });
  const awning = new Shape();
  for (let k = 0; k < 9; k++) awning.box([2.8 + k * 0.8, Y + 3.0, 15.4], [0.78, 0.08, 2.6], k % 2 ? '#fff3de' : '#c8402f', 'fabric');
  for (const x of [2.4, 9.6]) for (const z of [14.2, 16.6]) awning.cone([x, Y, z], 0.07, 0.06, 3, 7, () => '#6b4a34', 'wood');
  awning.box([6, Y, 17], [7.6, 3, 0.2], '#8a4030', 'wood').box([6, Y, 16.2], [6.4, 1.02, 0.7], '#6b4a34', 'wood');
  for (let k = 0; k < 5; k++) awning.cone([3.6 + k * 1.2, Y + 1.02, 16.2], 0.32, 0.32, 0.18, 12, () => '#d8b27a', 'wood').cone([3.6 + k * 1.2, Y + 1.2, 16.2], 0.33, 0.28, 0.14, 12, () => '#c79f66', 'wood');
  show(area, awning);
  area.box(6, 16.6, 3.8, 0.7);
  area.steam([[3.6, Y + 1.4, 16.2, 0.3], [6, Y + 1.4, 16.2, 0.34], [8.4, Y + 1.4, 16.2, 0.3]]);
  const tea = area.sign('아침 딤섬', { width: 2.6, height: 0.56, back: '#7a231c', color: '#ffe2ad' });
  tea.position.set(6, Y + 2.55, 16.86);
  tea.rotation.y = Math.PI;
  area.group.add(tea);

  streetLamps(area, [[-12, -6], [-2, -6.4], [12, -6], [24, -6.4], [36, -6], [-26, -8], [-8, 14], [14, 4], [28, 4]], { color: '#ffd29a' });
  area.many(roundTree(prop, ['#5c7a4c', '#6b8a57']), scatter(area, 90, [-95, 95, 24, 90], (x, z) => Math.hypot(x, z) < 40, 7));
  crowd(area, [[-8, Y, -10.6, Math.PI], [-9, Y, -10.8, Math.PI], [-14.6, Y, -10.7, Math.PI], [15, Y, -10.8, Math.PI], [16, Y, -10.6, Math.PI], [21.5, Y, -10.7, Math.PI], [30, Y, -10.8, Math.PI]], { bounce: 0.02, beat: 0.6, seed: 3 });
  crowd(area, [[-28.6, Y, 3.2, 1.2], [-24.6, Y, 5, -1.6], [-28.2, Y, 10.4, 0.7], [-24, Y, 12.6, -1.2], [-27, Y, -1.4, 0.3], [10.6, Y, 9.6, 2.6], [37.4, Y, 9.4, 0.4]], { bounce: 0.02, beat: 0.8, seed: 9 });
  gateway(area, -9, 9.6, 2.4, Y);
  const petals = falling(area, 'petal', 220);
  petals.level = 0.25;

  area.doing({
    id: 'hongkong/harbor',
    label: '항구 난간에 기대기',
    at: [-2, Y, -10.6],
    reach: 2.4,
    places: [
      { at: [-2.4, Y, -11.3], heading: Math.PI },
      { at: [-1.6, Y, -11.3], heading: Math.PI },
    ],
    view: { eye: [1.6, 2.3, -6.4], look: [-3.4, 3.4, -18] },
    line: '물 건너의 탑들이 하나씩 불을 켜요.',
    steps: [
      { label: '탑 이름 지어 주기', game: choose('저 탑은 무엇을 닮았나요?', [{ name: '연필', note: '하늘에 글씨를 써요' }, { name: '옥수수', note: '알알이 불이 켜져요' }, { name: '촛불', note: '누가 불까요' }]), line: (result) => `이제 저 탑은 ‘${result}’ 탑이에요.` },
      { label: '열부터 거꾸로 세기', line: '열, 아홉, 여덟. 사람들이 다 같이 외쳐요.', sound: 'tick', clip: 'cheer', wait: 3 },
      { label: '항구의 불꽃 보기', line: '음악에 맞춰 불꽃이 열다섯 분 동안 이어진대요.', wait: 6.5, hearts: true, view: { eye: [1.2, 1.5, -7], look: [-3.5, 11, -40] }, run: () => [0, 1, 2, 3, 4, 5, 6].forEach((k) => setTimeout(() => firework(area, [-54 + ((k * 23) % 100), 2, -78], 46 + (k % 3) * 7, 900 + k), k * 750)) },
      { label: '물에 비친 빛 보기', line: '물 위에도 똑같은 밤하늘이 하나 더 있어요.', wait: 2.6, view: { eye: [-4.6, 1.7, -13.6], look: [-1.6, 1.3, -10] } },
    ],
    finish: '마지막 불꽃의 연기가 천천히 흩어져요.',
  });

  const vase = new Shape().cone([-25.5, Y, 6.9], 0.2, 0.28, 0.5, 12, () => '#2f5f80', 'none');
  show(area, vase);
  const branch = area.place(roundTree(prop, ['#f29ab2', '#f7b9c8']), -25.5, Y + 0.32, 6.9, 0, 0.24);
  branch.visible = false;
  area.doing({
    id: 'hongkong/flower',
    label: '설 꽃시장에서 꽃 고르기',
    at: [-26.4, Y, 5.6],
    reach: 2.4,
    places: [
      { at: [-26.85, Y, 5.9], heading: 0.35 },
      { at: [-25.95, Y, 5.9], heading: -0.35 },
    ],
    view: { eye: [-26.2, 1.75, 9.6], look: [-26.4, 1.25, 4.5] },
    line: '섣달그믐 밤, 온 동네가 꽃을 사러 나왔어요.',
    steps: [
      { label: '꽃 고르기', game: choose('올해 우리 집에 둘 꽃', [{ name: '복숭아꽃', note: '좋은 인연', color: '#f29ab2' }, { name: '금귤 나무', note: '넉넉한 살림', color: '#f0a030' }, { name: '수선화', note: '바라던 소식', color: '#fff3c4' }, { name: '난초', note: '오래가는 마음', color: '#b06ad0' }]), line: (result) => `${josa(result, '을/를')} 골랐어요. 뜻까지 마음에 들어요.`, sound: 'ornament', run: () => (branch.visible = true) },
      { label: '값 흥정하기', game: timing({ title: '떨이 흥정', guide: '사장님이 웃는 순간에 말해요.', button: '조금만 깎아 주세요', rounds: 3, pace: 1.6 }), line: (result) => `${result.split('/')[0]}번 웃으셨어요. 리본은 덤이래요.`, clip: 'wave' },
      { label: '안겨 주기', line: '꽃향기가 코끝까지 올라와요.', item: 'flower', clip: 'reach', hearts: true, wait: 2.2, view: { eye: [-24.6, 1.6, 8.6], look: [-26.5, 1.2, 5.7] }, run: () => (petals.level = 1) },
    ],
    finish: '꽃을 안고 걸으면 길을 비켜 줘요.',
    reset: () => {
      branch.visible = false;
      petals.level = 0.25;
    },
  });

  area.doing({
    id: 'hongkong/pastel',
    label: '파스텔 저택 앞에서 찍기',
    at: [29.6, Y, 11.4],
    reach: 2.4,
    places: [
      { at: [29.2, Y, 11.9], heading: Math.PI },
      { at: [30, Y, 11.9], heading: Math.PI },
    ],
    view: { eye: [30.6, 1.8, 6], look: [29.4, 2.3, 14] },
    line: '연둣빛과 분홍빛 집이 나란히 서 있어요.',
    steps: [
      { label: '자세 맞추기', game: pairs({ title: '같은 자세 찾기', guide: '같은 자세끼리 짝을 맞춰요.', faces: [{ name: '손 흔들기', color: '#8fc9a8' }, { name: '만세', color: '#f0b7bd' }, { name: '반쪽 하트', color: '#f2dd9a' }, { name: '어깨동무', color: '#9fb9dd' }] }), line: '자세가 정해졌어요. 이제 찍기만 하면 돼요.' },
      { label: '반쪽 하트 만들기', line: '찰칵. 창틀까지 딱 맞았어요.', clip: 'heart-left', sound: 'click', hearts: true, wait: 2, view: { eye: [29.6, 1.35, 7.6], look: [29.6, 1.35, 12.5] } },
      { label: '회랑에 올라 손 흔들기', line: '백 년 전 이 집 사람들도 이렇게 손을 흔들었을까요?', clip: 'wave', wait: 2.4, view: { eye: [26.2, 3.2, 5.4], look: [30.2, 1.6, 13] } },
    ],
    finish: '사진 석 장을 건졌어요.',
  });

  let lids = 0;
  const basket = new Shape().cone([0, 0, 0], 0.17, 0.17, 0.07, 14, () => '#d8b27a', 'wood').ball([0, 0.07, 0], 0.165, 0.35, () => '#c79f66', 'wood', 4, 12, 0).mesh(prop);
  const lid = area.place(basket, 6, Y + 0.93, 12.75);
  area.doing({
    id: 'hongkong/dimsum',
    label: '딤섬 아침 먹기',
    at: [6, Y, 11.4],
    reach: 2.2,
    places: [
      { at: [5.2, Y + 0.43, 12.6], heading: Math.PI / 2, clip: 'sit' },
      { at: [6.8, Y + 0.43, 12.6], heading: -Math.PI / 2, clip: 'sit' },
    ],
    view: { eye: [6.1, 1.95, 9.3], look: [6, 1.05, 13.2] },
    line: '찻주전자와 찜통이 먼저 놓였어요.',
    steps: [
      { label: '차 따라 주기', line: '손가락으로 상을 톡톡 두드리면 고맙다는 뜻이래요.', item: 'cup', sound: 'pour', clip: 'reach', wait: 1.8 },
      { label: '세 가지 고르기', game: mix('딤섬 고르기', '찜통 세 개를 골라요.', [{ name: '새우 만두', color: '#f6d5c8' }, { name: '돼지고기 만두', color: '#e8c06a' }, { name: '차슈 빵', color: '#fff3e6' }, { name: '쌀국수 말이', color: '#f3f0ea' }, { name: '달걀 타르트', color: '#f7d25a' }], 3, '주문하기'), line: (result) => `${josa(result, '이/가')} 나왔어요.`, sound: 'ornament', wait: 1.8 },
      { label: '뚜껑 열기', line: '하얀 김이 확 올라와요.', sound: 'sizzle', clip: 'reach', wait: 2, view: { eye: [6.5, 1.7, 10.8], look: [6, 1.05, 12.9] }, run: () => (lids = 1) },
      { label: '한 입씩 먹여 주기', line: '뜨거우니까 후후 불어서요.', item: 'fork', clip: 'reach', hearts: true, wait: 2.2, view: { eye: [6.1, 1.95, 9.3], look: [6, 1.05, 13.2] } },
      { label: '남은 하나 정하기', game: scratch('마지막 하나는 누구?', '문질러 봐요.', [{ name: '먼저 웃은 사람' }, { name: '차를 따른 사람' }, { name: '반으로 나누기' }]), line: (result) => `${result}. 공평하네요.` },
    ],
    finish: '아침부터 배가 든든해요.',
    reset: () => (lids = 0),
  });

  const junk = node('junk');
  const wake = createWake(8, 26);
  wake.position.z = -5;
  junk.add(wake);
  area.add(
    new Ride(area, {
      id: 'hongkong/junk',
      label: '붉은 돛배 타기',
      at: [7, Y, -10.8],
      reach: 2.6,
      exit: { at: [7, Y, -10.4], heading: 0 },
      vehicle: junk,
      path: [[8, 0, -17], [24, 0, -20], [44, 0, -36], [40, 0, -62], [8, 0, -76], [-28, 0, -68], [-46, 0, -44], [-34, 0, -24], [-14, 0, -18], [2, 0, -17]],
      seconds: 60,
      seats: [
        { at: [0.35, 1.12, 2.55] },
        { at: [-0.35, 1.12, 2.55] },
      ],
      sway: (time) => [0.06 * Math.sin(time * 0.9), 0.022 * Math.sin(time * 0.75)],
      line: '붉은 돛 아래 나무 궤짝에 걸터앉았어요.',
      start: '돛 올리기',
      views: [
        { until: 0.16, eye: [13, 4.6, 12], look: [0, 3.4, 0] },
        { until: 0.42, eye: [1.7, 2.5, 6.6], look: [-0.2, 1.55, 1.8] },
        { until: 0.66, eye: [-1.1, 2.9, -1.4], look: [0.6, 2.2, 12] },
        { until: 0.86, eye: [-2.4, 2.1, 6], look: [0.6, 1.8, 0.6] },
        { until: 1, eye: [-13, 6, 9], look: [0, 3.2, 0] },
      ],
      notes: [
        { when: 0.05, line: '바람을 안은 돛이 활짝 부풀어요.', sound: 'whoosh' },
        { when: 0.3, line: '탑들의 불빛이 물결마다 부서져요.' },
        { when: 0.5, line: '불꽃이 배 바로 위에서 터져요!', run: () => [0, 1, 2, 3, 4].forEach((k) => setTimeout(() => firework(area, [-104 + k * 11, 2, -92 + k * 8], 34, 940 + k), k * 800)) },
        { when: 0.8, line: '강바람이 차요. 어깨를 붙여 앉아요.', sound: 'sparkle' },
      ],
      tools: [{ icon: 'hand', label: '손 흔들기', act: () => {}, clip: 'wave' }],
      finish: '항구를 가로질러 돌아왔어요.',
    }),
  );
  area.bench({ id: 'hongkong-pier', label: '바다 보고 앉기', seats: [[19.6, -9.4], [20.3, -9.4]], y: Y + 0.45, heading: Math.PI, distance: 4.6 });
  show(area, new Shape().box([19.95, Y, -9.3], [1.8, 0.42, 0.5], '#8a6a4c', 'wood'));

  area.onUpdate((dt) => {
    const goal = lids ? 1 : 0;
    lid.position.x += (6 + goal * 0.34 - lid.position.x) * Math.min(1, dt * 5);
    lid.position.y += (Y + (goal ? 0.79 : 0.93) - lid.position.y) * Math.min(1, dt * 5);
  });
};
