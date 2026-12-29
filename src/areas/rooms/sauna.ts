import { Mesh, MeshStandardMaterial, PlaneGeometry, type Object3D } from 'three';
import { tune } from '../../world/air';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import type { Area } from '../area';
import { falling } from '../decor';
import { Shape, snowyPine } from '../plants';
import { headwear } from '../scape';

const N = Math.PI;
const E = Math.PI / 2;
const W = -Math.PI / 2;

/** 숲속 찜질방: 불가마, 얼음방, 양머리 수건, 구운 달걀과 식혜, 낮잠, 녹차 족탕 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-sauna');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(...['sauna', 'quilt', 'shells'].map(part));
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, timing, write, trace, pairs } = games(sound);

  area.arrive = [0.4, 4.1, N];
  area.walk = [[-7.2, 7.2, -5.2, 5.3]];
  area.cage = [[4.05, 7.25, -5.4, -2.85, 3.3], [-7.25, 7.25, -5.3, 5.4, 3.35]];
  area.box(-5, -4.7, 2.1, 0.95);
  area.box(3.9, -4.15, 0.16, 1.45);
  area.box(6.6, -2.72, 0.95, 0.14);
  area.box(5.7, -5.0, 0.9, 0.3);
  area.box(1, -5.1, 1.55, 0.35);
  area.post(0.1, -3.95, 0.2);
  area.post(0.9, -3.95, 0.2);
  area.post(4.9, 0.6, 0.62);
  area.box(6.95, 0.6, 0.35, 1.35);
  area.box(3.2, 4.6, 0.45, 0.6);
  area.box(4.4, 4.6, 0.45, 0.6);
  area.box(-6.1, 1.5, 0.75, 1.95);

  // 창밖의 눈 숲
  area.many(snowyPine(prop, 0.7), [[-11, -1.4, -0.6, 0, 1.2], [-13.4, -1.4, 1.6, 1, 1.5], [-11.6, -1.4, 3.4, 2, 1.1], [-15, -1.4, -2.4, 3, 1.6], [-14.2, -1.4, 5.4, 4, 1.4], [-10, -1.4, 5.8, 5, 1]], false);
  const ground = new Shape().box([-15, -1.6, 1.5], [14, 0.2, 22], '#eaf1fb', 'snow').mesh(prop);
  area.group.add(ground);

  // 불가마
  const blaze = area.fire(-5, 0.36, -4.5, 0.55);
  const haze = area.steam([[-5, 1.7, -3.6, 0.3]]);
  haze.visible = false;
  const kilnView = { eye: [-2.5, 1.5, -4.1], look: [-5.1, 0.85, -2.7] } as const;
  area.doing({
    id: 'sauna/kiln',
    label: '불가마 앞에 앉기',
    at: [-5, 0, -1.7],
    reach: 1.8,
    places: [
      { at: [-4.5, 0.12, -2.4], heading: N, clip: 'sit' },
      { at: [-5.5, 0.12, -2.4], heading: N, clip: 'sit' },
    ],
    view: kilnView,
    line: '참나무 숯이 빨갛게 달아올랐어요.',
    steps: [
      { label: '누가 오래 버티나 내기하기', game: timing({ title: '버티기 내기', guide: '땀이 떨어지기 직전에 눌러요.', button: '더 버틸래요', rounds: 4, pace: 1.25 }), line: (result) => `${result.split('/')[0]}번이나 버텼어요. 이마에 땀이 송골송골 맺혀요.`, sound: 'sizzle', wait: 1.6, run: () => (haze.visible = true) },
      { label: '벌칙 정하기', game: choose('먼저 나간 사람은?', [{ name: '식혜 사기' }, { name: '어깨 열 번 두드리기' }, { name: '일주일 동안 설거지' }]), line: (result) => `벌칙은 ‘${result}’. 둘 다 엉덩이가 들썩들썩해요.` },
      { label: '땀 닦아 주기', line: '볼이 잘 익은 복숭아 같아요.', clip: 'reach', hearts: true, wait: 2, view: { eye: [-2.7, 1.25, -3.2], look: [-5.0, 0.9, -2.35] } },
    ],
    finish: '몸속까지 데워졌어요. 이제 얼음방으로 가요.',
    reset: () => (haze.visible = false),
  });

  // 얼음방의 소원
  let wish = '';
  const pane = area.canvas(1.5, 0.8, () => {}, { clear: true, detail: 200 });
  area.put(pane.mesh, 5.7, 1.5, -5.4);
  const write_ = () => pane.redraw((c, w, h) => {
    c.clearRect(0, 0, w, h);
    c.fillStyle = 'rgba(255,255,255,0.5)';
    c.beginPath();
    c.roundRect(0, 0, w, h, h * 0.2);
    c.fill();
    if (!wish) return;
    c.fillStyle = '#4a7fb0';
    c.font = `700 ${h * 0.26}px sans-serif`;
    c.textAlign = 'center';
    const cut = wish.length > 8 ? Math.ceil(wish.length / 2) : wish.length;
    [wish.slice(0, cut), wish.slice(cut)].filter(Boolean).forEach((line, k, all) => c.fillText(line, w / 2, h * (all.length > 1 ? 0.42 + k * 0.32 : 0.6), w * 0.9));
  });
  write_();
  const frost = falling(area, 'snow', 120);
  frost.level = 0;
  area.doing({
    id: 'sauna/ice',
    label: '얼음방에서 식히기',
    at: [4.9, 0, -3.3],
    reach: 1.7,
    places: [
      { at: [5.35, 0, -4.1], heading: N - 0.25 },
      { at: [6.1, 0, -4.1], heading: N + 0.25 },
    ],
    view: { eye: [4.3, 1.7, -2.95], look: [5.95, 1.15, -4.7], still: true },
    line: '문을 열자마자 콧속이 짜릿해요.',
    steps: [
      { label: '얼음 결정 만져 보기', line: '손끝에서 별 모양이 사르르 녹았어요.', clip: 'reach', sound: 'sparkle', wait: 1.8, run: () => (frost.level = 0.6) },
      { label: '성에 위에 소원 쓰기', game: write('성에에 적을 소원', '손가락으로 쓰기'), line: (result) => `“${result}” 글씨가 하얗게 남았어요.`, wait: 2.2, run: (result) => { wish = result; write_(); } },
      { label: '서로 볼에 손 대기', line: '아이 차가워! 둘 다 비명을 질렀어요.', clip: 'reach', hearts: true, wait: 2, view: { eye: [6.9, 1.4, -3.0], look: [5.65, 1.1, -4.2], still: true } },
    ],
    finish: '몸이 가뿐해졌어요.',
    reset: () => {
      wish = '';
      frost.level = 0;
      write_();
    },
  });

  // 양머리
  const colors: Record<string, string> = { '하얀 수건': '#fbf6ea', '살구색 수건': '#f7cfb0', '민트색 수건': '#cfe8dc' };
  let cloth = '#fbf6ea';
  const lambs = headwear(area, () => {
    const hat = new Shape().ball([0, 0.04, 0], 0.36, 0.66, () => cloth, 'fabric', 6, 16, 0);
    for (const s of [-1, 1]) for (let k = 0; k < 3; k++) hat.ball([s * (0.33 + k * 0.012), 0.03, 0.01], 0.135 - k * 0.04, 1, () => (k === 1 ? '#e2c9a8' : cloth), 'fabric', 6, 12, 0);
    return hat.box([0, -0.02, 0.27], [0.36, 0.1, 0.09], cloth, 'fabric').mesh(prop);
  }, { y: 1.32 });
  area.doing({
    id: 'sauna/towel',
    label: '양머리 수건 말기',
    at: [0.5, 0, -3.2],
    reach: 1.7,
    places: [
      { at: [0.9, 0.42, -3.95], heading: 0.5, clip: 'sit' },
      { at: [0.1, 0.42, -3.95], heading: -0.1, clip: 'sit' },
    ],
    view: { eye: [0.9, 1.5, -0.9], look: [0.5, 1.1, -3.9] },
    line: '양띠 해니까 오늘은 꼭 양머리예요.',
    steps: [
      { label: '수건 고르기', game: choose('어떤 수건으로 말까요?', [{ name: '하얀 수건', color: '#fbf6ea' }, { name: '살구색 수건', color: '#f7cfb0' }, { name: '민트색 수건', color: '#cfe8dc' }]), line: (result) => `${josa(result, '을/를')} 세 번 접어요.`, run: (result) => (cloth = colors[result] ?? '#fbf6ea') },
      { label: '동그랗게 말기', game: trace('양 뿔 말기', '점선을 따라 동그랗게 말아요.', '다 말았어요', (t) => [0.5 + (0.05 + 0.33 * t) * Math.cos(t * 13), 0.5 + (0.05 + 0.33 * t) * Math.sin(t * 13)], '#e0a458'), line: (result) => `${result}점짜리 뿔이 두 개 생겼어요.`, clip: 'reach' },
      { label: '서로 씌워 주기', line: '귀까지 폭 덮였어요. 거울 좀 봐요!', clip: 'cheer', hearts: true, sound: 'ornament', wait: 2.4, run: () => lambs.on(), view: { eye: [0.7, 1.35, -1.7], look: [0.5, 1.1, -3.9] } },
      { label: '양처럼 울어 보기', line: '매애애. 옆 사람들까지 따라 웃어요.', clip: 'wave', wait: 2.6 },
    ],
    finish: '양 두 마리가 되었어요.',
    reset: () => lambs.off(),
  });

  // 간식
  const shells = part('shells');
  shells.visible = false;
  area.doing({
    id: 'sauna/egg',
    label: '구운 달걀과 식혜 먹기',
    at: [4.9, 0, 2.0],
    reach: 1.8,
    places: [
      { at: [3.9, 0.12, 0.6], heading: E, clip: 'sit' },
      { at: [5.9, 0.12, 0.6], heading: W, clip: 'sit' },
    ],
    view: { eye: [4.7, 1.55, 3.3], look: [4.9, 0.7, 0.4] },
    line: '맥반석에서 갓 꺼낸 달걀이에요.',
    steps: [
      { label: '이마로 달걀 깨기', game: timing({ title: '달걀 깨기', guide: '눈을 꼭 감고, 하나 둘 셋!', button: '콩', rounds: 2, pace: 1.3 }), line: '콩! 이마가 아니라 달걀이 깨졌어요. 다행이에요.', sound: 'clack', clip: 'push', wait: 1.6, run: () => (shells.visible = true) },
      { label: '껍데기 까서 먹여 주기', line: '노른자가 목에 막히기 전에 식혜를 건네요.', item: 'egg', clip: 'reach', hearts: true, wait: 2 },
      { label: '식혜 밥알 세기', line: '한 모금에 밥알이 일곱 개. 달고 시원해요.', item: 'cup', sound: 'pour', clip: 'reach', wait: 2, view: { eye: [3.3, 1.35, 2.6], look: [5.1, 0.7, 0.5] } },
    ],
    finish: '한 판을 다 먹을 뻔했어요.',
    reset: () => (shells.visible = false),
  });

  // 낮잠
  const quilt = part('quilt');
  quilt.visible = false;
  area.doing({
    id: 'sauna/nap',
    label: '따뜻한 바닥에 눕기',
    at: [-2.4, 0, 0.9],
    reach: 1.9,
    places: [
      { at: [-1.95, 0.16, 2.75], heading: N, clip: 'sit' },
      { at: [-2.85, 0.16, 2.75], heading: N, clip: 'sit' },
    ],
    view: { eye: [-1.1, 1.7, -0.4], look: [-2.5, 0.6, 2.7] },
    line: '등이 뜨끈뜨끈해요. 온몸이 스르르 풀려요.',
    steps: [
      { label: '이불 덮기', line: '이불 하나를 둘이 나눠 덮었어요.', clip: 'reach', sound: 'whoosh', wait: 1.8, run: () => (quilt.visible = true) },
      { label: '양 세기', game: pairs({ title: '양 세다 잠들기', guide: '같은 양끼리 짝을 맞춰요.', faces: [{ name: '흰 양', color: '#f4efe4' }, { name: '갈색 양', color: '#b98a5e' }, { name: '까만 양', color: '#4a4650' }, { name: '분홍 양', color: '#f2b8c6' }] }), line: '여덟 마리까지 세고 기억이 없어요.' },
      { label: '불 끄기', line: '창밖의 눈빛만 희미하게 남았어요.', wait: 4.5, sound: 'tick', view: { eye: [-1.6, 1.5, 0.6], look: [-2.45, 0.6, 2.8] }, run: () => area.dim(0.18, 1.6) },
      { label: '눈 뜨기', line: '깜빡 잠들었어요. 먼저 깬 사람이 한참 바라봤대요.', hearts: true, wait: 2.4, run: () => area.dim(1, 1.6) },
    ],
    finish: '한 시간을 잔 것처럼 개운해요.',
    reset: () => {
      quilt.visible = false;
      area.dim(1);
    },
  });

  // 녹차 족탕
  const water = tune(new MeshStandardMaterial({ color: '#8fbf6a', roughness: 0.12, metalness: 0.1, transparent: true, opacity: 0.78 }), undefined, 'plain');
  const pool = new Mesh(new PlaneGeometry(0.98, 3.5).rotateX(-Math.PI / 2), water);
  area.put(pool, -5.98, 0.31, 1.5);
  area.steam([[-6, 0.45, 0.7, 0.24], [-6, 0.45, 2.4, 0.24]]);
  area.doing({
    id: 'sauna/foot',
    label: '녹차탕에 발 담그기',
    at: [-4.4, 0, 1.5],
    reach: 1.7,
    places: [
      { at: [-5.2, 0.5, 1.12], heading: W, clip: 'sit' },
      { at: [-5.2, 0.5, 1.88], heading: W, clip: 'sit' },
    ],
    view: { eye: [-7.0, 1.55, 3.4], look: [-5.25, 0.9, 1.3], still: true },
    line: '따끈한 물에 발가락이 간질간질해요.',
    steps: [
      { label: '찻잎 더 넣기', game: choose('무엇을 띄울까요?', [{ name: '녹차 잎', color: '#7fae5c' }, { name: '귤껍질', color: '#f0a03c' }, { name: '쑥', color: '#5f8a5a' }]), line: (result) => `${result} 향이 김을 타고 올라와요.`, sound: 'pour', wait: 1.8, run: (result) => water.color.set({ '귤껍질': '#e8b060', '쑥': '#6f9a5a' }[result] ?? '#8fbf6a') },
      { label: '발로 물장난하기', line: '첨벙! 바지 끝이 다 젖었어요.', sound: 'pour', clip: 'cheer', hearts: true, wait: 2 },
      { label: '창밖의 눈 숲 보기', line: '가지에 쌓인 눈이 툭 떨어졌어요.', wait: 3.4, view: { eye: [-3.0, 1.8, 2.7], look: [-7.6, 1.3, 1.1] } },
    ],
    finish: '발이 새것처럼 가벼워요.',
    reset: () => water.color.set('#8fbf6a'),
  });

  area.bench({ id: 'sauna-chairs', label: '안마의자에 앉기', seats: [[3.2, 4.55], [4.4, 4.55]], y: 0.5, heading: N, distance: 3.6 });
  area.onUpdate((_, time) => {
    pool.position.y = 0.004 * Math.sin(time * 1.6);
    blaze.scale.y = 0.5 + 0.06 * Math.sin(time * 5);
  });
};
