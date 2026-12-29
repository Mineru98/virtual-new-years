import { Group, type Object3D } from 'three';
import { games } from '../../ui/games';
import type { Area } from '../area';
import { glimmer } from '../decor';
import { Shape, snowyPine } from '../plants';
import { Ride } from '../ride';

const N = Math.PI;
const E = Math.PI / 2;
const W = -Math.PI / 2;

/** 산사의 법당: 소원 촛불, 새벽 명상, 작은 종, 탑돌이, 떡국 공양 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-temple');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(...['temple', 'candle'].map(part));
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, write, timing, rhythm } = games(sound);

  area.arrive = [0, 4.3, N];
  area.walk = [[-6.4, 6.4, -4.2, 5.4]];
  area.cage = [[-6.5, 6.5, -5.4, 5.5, 4.3]];
  area.box(6.0, -0.6, 0.6, 1.8);
  area.box(0, 0.4, 0.78, 0.78);
  area.box(-5.6, 3.15, 0.45, 1.0);
  area.box(-5, -1.6, 0.45, 0.62);
  for (const x of [-6.6, -2.3, 2.3, 6.6]) for (const z of [-5.6, 5.6]) area.post(x, z, 0.3);

  // 창밖의 눈 덮인 산
  area.many(snowyPine(prop, 0.8), [[-10, -1, -3, 0, 1.2], [-12, -1, 1, 1, 1.5], [-10.5, -1, 3.8, 2, 1.1], [10.2, -1, -3.4, 3, 1.3], [12, -1, 0.4, 4, 1.5], [10.4, -1, 3.6, 5, 1.1]], false);
  area.group.add(new Shape().box([0, -1.2, 0], [44, 0.2, 34], '#e8eff8', 'snow').mesh(prop));

  // 소원 촛불
  const wax = part('candle');
  const flames = [-0.77, -0.45].map((z) => {
    const flame = area.place(new Shape().ball([0, 0.03, 0], 0.02, 2.2, () => '#ffce74', 'none', 6, 8, 0).glow(prop, 1), 5.99, 0.92, z);
    return flame;
  });
  const glow = glimmer(area, [5.6, 1.4, -0.6], 1.3, 40, ['#ffd58a', '#fff0c4'], 0.2);
  const unlit = () => {
    wax.visible = glow.visible = false;
    flames.forEach((flame) => (flame.visible = false));
  };
  unlit();
  area.doing({
    id: 'temple/candle',
    label: '소원 촛불 켜기',
    at: [5, 0, -0.6],
    reach: 1.7,
    places: [
      { at: [4.85, 0, -0.95], heading: E },
      { at: [4.85, 0, -0.2], heading: E },
    ],
    view: { eye: [3.0, 1.8, 1.8], look: [5.3, 1.0, -0.8] },
    line: '수십 개의 작은 불꽃이 조용히 흔들려요.',
    steps: [
      { label: '초 고르기', game: choose('어떤 초를 켤까요?', [{ name: '연꽃빛 초', note: '좋은 인연을 비는 마음', color: '#f2a0b4' }, { name: '하늘빛 초', note: '건강을 비는 마음', color: '#8fb8d8' }]), line: (result) => `${result}를 빈자리에 나란히 세웠어요.`, clip: 'reach', wait: 1.6, run: () => (wax.visible = true) },
      { label: '소원 적기', game: write('초에 적을 소원', '초에 적기'), line: (result) => `“${result}”`, wait: 1.8 },
      { label: '불 붙이기', line: '심지에 불이 옮겨붙었어요. 후, 숨을 참아요.', clip: 'reach', sound: 'sizzle', hearts: true, wait: 2.6, view: { eye: [6.2, 1.75, 1.5], look: [5.2, 1.05, -0.8], still: true }, run: () => { glow.visible = true; flames.forEach((flame) => (flame.visible = true)); } },
      { label: '두 손 모으기', line: '불꽃 두 개가 하나처럼 보여요.', clip: 'bow', wait: 3 },
    ],
    finish: '우리 초는 내일 아침까지 탈 거래요.',
    reset: unlit,
  });

  area.doing({
    id: 'temple/quiet',
    label: '방석에 앉아 명상하기',
    at: [0, 0, -2.2],
    reach: 1.8,
    places: [
      { at: [0.5, 0.12, -3.1], heading: N, clip: 'sit' },
      { at: [-0.5, 0.12, -3.1], heading: N, clip: 'sit' },
    ],
    view: { eye: [2.2, 1.35, -4.3], look: [-0.1, 0.8, -3.0], still: true },
    line: '무릎이 닿을 만큼 나란히 앉았어요.',
    steps: [
      { label: '눈 감고 숨 고르기', game: rhythm({ title: '들숨과 날숨', guide: '천천히 내려오는 점에 숨을 맞춰요.', lanes: 2, notes: [0, 2, 4, 6, 8, 10].map((at, k): [number, number, number] => [1.6 + at, k % 2, k % 2 ? 196 : 262]) }), line: '어깨가 스르르 내려갔어요.', wait: 1.6, run: () => area.dim(0.55, 2) },
      { label: '풍경 소리 듣기', line: '처마 끝에서 땡그랑, 바람이 지나갔어요.', sound: 'bell', wait: 4, view: { eye: [0.2, 1.9, -1.1], look: [0, 1.7, -5.4], still: true } },
      { label: '올해 내려놓을 것', game: write('이제 내려놓을 것 하나', '마음에서 보내기'), line: (result) => `‘${result}’, 안녕. 가벼워졌어요.`, view: { eye: [2.2, 1.35, -4.3], look: [-0.1, 0.8, -3.0], still: true } },
      { label: '살며시 눈 뜨기', line: '눈을 뜨자마자 서로를 봤어요.', hearts: true, wait: 2, run: () => area.dim(1, 2) },
    ],
    finish: '일 분이 이렇게 긴 줄 몰랐어요.',
    reset: () => area.dim(1),
  });

  // 작은 종
  const swing = (name: string, x: number, y: number) => {
    const holder = new Group();
    holder.position.set(x, y, 3.15);
    area.group.add(holder);
    const node = part(name);
    area.group.updateWorldMatrix(true, true);
    area.group.add(node);
    holder.updateWorldMatrix(true, false);
    holder.attach(node);
    return holder;
  };
  const bell = swing('bell', -5.6, 1.7);
  const striker = swing('striker', -4.9, 1.86);
  let struck = 9;
  const strike = () => (struck = 0);
  area.doing({
    id: 'temple/bell',
    label: '작은 종 치기',
    at: [-4, 0, 3.15],
    reach: 1.8,
    places: [
      { at: [-4.45, 0, 3.6], heading: W },
      { at: [-4.45, 0, 2.7], heading: W },
    ],
    view: { eye: [-2.7, 1.8, 0.9], look: [-5.0, 1.15, 3.3] },
    line: '손바닥만 한 울림이 가슴까지 온대요.',
    steps: [
      { label: '첫 번째로 치기', line: '댕. 지난해의 나쁜 일은 다 가져가요.', clip: 'push', wait: 3, run: strike },
      { label: '번갈아 세 번 치기', game: timing({ title: '울림이 멎을 때', guide: '앞의 소리가 사라지는 순간에 쳐요.', button: '댕', rounds: 3, pace: 1.8 }), line: (result) => `${result.split('/')[0]}번의 울림이 끊기지 않고 이어졌어요.`, clip: 'push', wait: 2.4, run: strike },
      { label: '종에 손 대 보기', line: '손끝에 아직 떨림이 남아 있어요.', clip: 'reach', hearts: true, wait: 2.4, view: { eye: [-6.2, 1.7, 4.9], look: [-4.8, 1.1, 3.1], still: true } },
    ],
    finish: '소리가 산 너머까지 갔을 거예요.',
  });

  // 탑돌이
  area.add(
    new Ride(area, {
      id: 'temple/stupa',
      label: '탑돌이 하기',
      at: [0, 0, 2.7],
      reach: 1.4,
      exit: { at: [0, 0, 3.2], heading: N },
      vehicle: new Group(),
      path: Array.from({ length: 73 }, (_, k) => {
        const a = E - (k / 72) * Math.PI * 6;
        return [Math.cos(a) * 2, 0, 0.4 + Math.sin(a) * 2] as const;
      }),
      seconds: 34,
      seats: [
        { at: [-0.36, 0, 0], clip: 'walk' },
        { at: [0.36, 0, 0], clip: 'walk' },
      ],
      line: '손을 모으고 탑을 바라봐요. 세 바퀴를 돌 거예요.',
      start: '첫걸음 떼기',
      notes: [
        { when: 0.02, line: '첫 바퀴는 가족을 위해서.', sound: 'bell' },
        { when: 0.35, line: '두 번째 바퀴는 서로를 위해서.', sound: 'bell' },
        { when: 0.68, line: '마지막 바퀴는 나를 위해서.', sound: 'bell' },
      ],
      finish: '발소리까지 어느새 똑같아졌어요.',
    }),
  );

  const bowls = area.steam([[-5, 0.5, -1.92, 0.14], [-5, 0.5, -1.28, 0.14]]);
  area.doing({
    id: 'temple/meal',
    label: '떡국 공양 받기',
    at: [-3.9, 0, -1.6],
    reach: 1.8,
    places: [
      { at: [-5, 0.12, -0.62], heading: N, clip: 'sit' },
      { at: [-5, 0.12, -2.6], heading: 0, clip: 'sit' },
    ],
    view: { eye: [-1.5, 1.75, -0.9], look: [-5.1, 0.6, -1.65] },
    line: '맑은 국물에 버섯과 떡만 담겼어요.',
    steps: [
      { label: '합장하고 받기', line: '“이 음식이 어디서 왔을까요.” 잠시 생각해요.', wait: 2.2 },
      { label: '소리 없이 먹기', game: timing({ title: '조용히 한 숟갈', guide: '그릇에 부딪히지 않게 떠요.', button: '한 숟갈', rounds: 4, pace: 1.5 }), line: (result) => `${result.split('/')[0]}숟갈을 소리 없이 떴어요. 웃음 참기가 더 어려워요.`, item: 'bowl', clip: 'reach' },
      { label: '그릇 깨끗이 비우기', line: '물을 부어 헹궈 마셨어요. 밥풀 하나 안 남았어요.', clip: 'reach', sound: 'pour', hearts: true, wait: 2, run: () => (bowls.visible = false) },
    ],
    finish: '속이 맑고 편안해요.',
    reset: () => (bowls.visible = true),
  });

  area.onUpdate((dt, time) => {
    struck += dt;
    flames.forEach((flame, k) => flame.scale.set(1, 1 + 0.16 * Math.sin(time * 9 + k * 2) + 0.1 * Math.sin(time * 23), 1));
    const go = struck < 0.5 ? -Math.sin((struck / 0.5) * Math.PI) * 0.5 : 0;
    striker.rotation.z = go;
    if (struck >= 0.25 && struck - dt < 0.25) sound.bigBell(0.55);
    bell.rotation.z = struck > 0.25 ? 0.1 * Math.exp(-(struck - 0.25) * 0.8) * Math.sin((struck - 0.25) * 7) : 0;
  });
};
