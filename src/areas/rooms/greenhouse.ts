import { DoubleSide, Mesh, MeshStandardMaterial, PlaneGeometry, ShaderMaterial, type Object3D } from 'three';
import { air, tune } from '../../world/air';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import type { Area } from '../area';
import { bulbs, falling, glimmer } from '../decor';

const N = Math.PI;
const E = Math.PI / 2;
const W = -Math.PI / 2;

/** 유리 온실: 딸기와 귤 따기, 한겨울의 꽃, 바위 폭포 위의 다리, 밤의 찻상 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-greenhouse');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(...['greenhouse', 'basket', 'oranges', 'gift'].map(part));
  const { sound } = area.stage;
  const { choose, timing, mix, claw, quiz } = games(sound);

  area.arrive = [0, 4.9, N];
  area.walk = [[-7.6, 7.6, -5.0, 6.1]];
  area.cage = [[-7.7, 7.7, -6.1, 6.2, 5.2]];
  for (const x of [-6.9, -5.3, -3.7]) area.box(x, 1.7, 0.24, 2.55);
  for (const [x, z, r] of [[5.2, 3, 0.5], [6.8, 4.4, 0.52], [6.9, 1.8, 0.5], [4.6, 5, 0.48], [0, 2, 0.52], [-2.2, 5.8, 0.3], [2.4, 5.8, 0.3]]) area.post(x, z, r);
  area.box(-5, -5.7, 2.3, 0.6);
  area.box(5.4, -4.2, 2.3, 2.1);
  area.deck(3.4, -1.3, 2.2, 0.55, 1.1);
  area.deck(0.55, -1.3, 0.55, 0.7, 0, 1.1, E);
  area.box(3.4, -1.95, 2.2, 0.08);
  area.box(3.4, -0.68, 2.2, 0.08);
  area.box(5.62, -1.3, 0.08, 0.6);

  // 폭포와 연못
  const flow = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: DoubleSide,
    uniforms: { uTime: air.uTime, uSkyLight: air.uSkyLight },
    vertexShader: 'varying vec2 vAt; void main() { vAt = uv; vec3 p = position; p.z += 0.12 * sin(uv.x * 9.0) * (1.0 - uv.y); gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }',
    fragmentShader: `varying vec2 vAt; uniform float uTime; uniform vec3 uSkyLight;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.98, 78.23))) * 43758.5); }
float noise(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + 1.0), f.x), f.y); }
void main() {
  float n = noise(vec2(vAt.x * 16.0, vAt.y * 3.0 + uTime * 2.6)) * 0.6 + noise(vec2(vAt.x * 34.0, vAt.y * 7.0 + uTime * 4.2)) * 0.4;
  float edge = smoothstep(0.0, 0.12, vAt.x) * smoothstep(1.0, 0.88, vAt.x);
  float foam = smoothstep(0.24, 0.0, vAt.y);
  vec3 color = mix(vec3(0.42, 0.62, 0.68), vec3(0.93, 0.97, 1.0), smoothstep(0.4, 0.8, n) + foam);
  gl_FragColor = vec4(color * (0.55 + 0.6 * uSkyLight), edge * (0.5 + 0.4 * n + 0.3 * foam));
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`,
  });
  const fall = new Mesh(new PlaneGeometry(1.7, 2.7, 8, 8), flow);
  fall.renderOrder = 3;
  area.put(fall, 5.65, 1.4, -4.85);
  const pond = new Mesh(new PlaneGeometry(3.9, 2.5).rotateX(-Math.PI / 2), tune(new MeshStandardMaterial({ color: '#3f7a74', roughness: 0.08, metalness: 0.15, transparent: true, opacity: 0.8 }), undefined, 'plain'));
  area.put(pond, 5.3, 0.13, -3.55);
  area.steam([[5.6, 0.3, -4.3, 0.5]]);

  bulbs(area, [[[-7.4, 3.6, -3.4], [0, 4.4, 0.6], 0.8], [[0, 4.4, 0.6], [7.4, 3.6, 4.6], 0.8], [[-7.4, 3.6, 5.6], [0, 4.4, 0.6], 0.8], [[0, 4.4, 0.6], [7.4, 3.6, -1.4], 0.7]], { colors: ['#ffd89a', '#fff0cc'] });
  const petals = falling(area, 'petal', 140);
  petals.level = 0;

  const basket = part('basket');
  const oranges = part('oranges');
  const gift = part('gift');
  basket.visible = oranges.visible = gift.visible = false;

  area.doing({
    id: 'greenhouse/strawberry',
    label: '딸기 따기',
    at: [-4.5, 0, 0.6],
    reach: 1.9,
    places: [
      { at: [-4.42, 0, 0.55], heading: E + 0.25 },
      { at: [-4.58, 0, 1.35], heading: W - 0.2 },
    ],
    view: { eye: [-4.5, 1.75, -2.4], look: [-4.5, 1.0, 1.4] },
    line: '허리 높이의 화분마다 딸기가 조롱조롱 달렸어요.',
    steps: [
      { label: '잘 익은 것만 따기', game: timing({ title: '빨간 딸기만', guide: '끝까지 빨개진 순간에 톡 따요.', button: '톡', rounds: 5, pace: 1.15 }), line: (result) => `${result.split('/')[0]}알을 땄어요. 꼭지에서 톡 소리가 나요.`, clip: 'reach', sound: 'ornament', wait: 1.6, run: () => (basket.visible = true) },
      { label: '제일 큰 딸기 건네기', line: '한 입에 안 들어가서 둘이 나눠 먹어요.', item: 'strawberry', clip: 'reach', hearts: true, wait: 2.2, view: { eye: [-4.4, 1.45, -1.4], look: [-4.5, 1.1, 1.0] } },
      { label: '딸기로 무엇을 만들까', game: mix('딸기 간식', '두 가지를 골라 섞어요.', [{ name: '딸기', color: '#e0312f' }, { name: '생크림', color: '#fffaf0' }, { name: '우유', color: '#f4f4ee' }, { name: '카스텔라', color: '#f0c96a' }, { name: '초콜릿', color: '#5a3322' }], 2, '만들기'), line: (result) => `${josa(result, '으로/로')} 만든 간식이에요. 손가락까지 핥았어요.` },
    ],
    finish: '바구니 하나가 금세 찼어요.',
    reset: () => (basket.visible = false),
  });

  area.doing({
    id: 'greenhouse/tangerine',
    label: '귤 따기',
    at: [5.9, 0, 3.9],
    reach: 1.9,
    places: [
      { at: [5.75, 0, 3.95], heading: 1.1 },
      { at: [5.35, 0, 4.05], heading: 2.6 },
    ],
    view: { eye: [5.95, 1.75, 6.15], look: [5.55, 1.1, 3.7], still: true },
    line: '초록 잎 사이로 귤이 등불처럼 켜져 있어요.',
    steps: [
      { label: '가위로 꼭지 자르기', game: claw({ title: '높은 가지의 귤', guide: '집게를 멈춰서 귤을 따요.', prizes: [{ name: '쌍둥이 귤', color: '#f0902c' }, { name: '커다란 귤', color: '#f0a03c' }, { name: '잎 달린 귤', color: '#7fae5c' }] }), line: (result) => (result ? `${josa(result, '을/를')} 땄어요!` : '가지가 휘청, 귤이 저절로 떨어졌어요.'), clip: 'reach', sound: 'ornament' },
      { label: '상자에 담기', line: '하나 담고 하나 먹고, 상자가 잘 안 차요.', item: 'tangerine', clip: 'push', wait: 1.8, run: () => (oranges.visible = true) },
      { label: '한 번에 껍질 까기', line: '끊지 않고 꽃 모양으로 깠어요. 반쪽은 네 거.', clip: 'reach', hearts: true, wait: 2.2, view: { eye: [5.7, 1.35, 5.75], look: [5.6, 1.1, 3.9], still: true } },
    ],
    finish: '손끝에서 귤 향이 나요.',
    reset: () => (oranges.visible = false),
  });

  area.doing({
    id: 'greenhouse/orchid',
    label: '난초와 동백 보기',
    at: [-5, 0, -4.1],
    reach: 1.9,
    places: [
      { at: [-5.35, 0, -4.45], heading: N },
      { at: [-4.7, 0, -4.45], heading: N },
    ],
    view: { eye: [-2.9, 1.75, -3.0], look: [-5.3, 1.0, -5.0] },
    line: '밖은 눈이 내리는데 여기는 꽃이 한창이에요.',
    steps: [
      { label: '향 맡기', line: '난초 향은 가까이 가면 숨고, 물러서면 따라와요.', clip: 'bow', wait: 3 },
      { label: '선물할 화분 고르기', game: choose('누구에게 어떤 꽃을 줄까요?', [{ name: '분홍 난초', note: '당신을 만나 기뻐요', color: '#e88ac0' }, { name: '빨간 동백', note: '누구보다 아껴요', color: '#e2414f' }, { name: '노란 난초', note: '새해에 웃을 일만', color: '#f0c040' }]), line: (result) => `${josa(result, '을/를')} 골라 리본을 맸어요.`, sound: 'ornament', wait: 1.6, run: () => (gift.visible = true) },
      { label: '두 손으로 건네기', line: '꽃말은 귓속말로 알려 줬어요.', item: 'flower', clip: 'reach', hearts: true, wait: 2.2, view: { eye: [-3.4, 1.45, -5.0], look: [-5.0, 1.1, -4.4] }, run: () => (petals.level = 0.6) },
    ],
    finish: '물은 일주일에 한 번이면 된대요.',
    reset: () => {
      gift.visible = false;
      petals.level = 0;
    },
  });

  area.doing({
    id: 'greenhouse/jungle',
    label: '폭포 위 다리에 서기',
    at: [3.6, 1.1, -1.3],
    reach: 1.9,
    places: [
      { at: [4.25, 1.12, -1.45], heading: N - 0.5 },
      { at: [4.95, 1.12, -1.45], heading: N - 0.35 },
    ],
    view: { eye: [2.2, 2.9, 0.9], look: [4.9, 1.75, -2.6] },
    line: '물보라가 얼굴까지 올라와요. 숲 냄새가 나요.',
    steps: [
      { label: '폭포 소리 듣기', line: '쏴아, 다른 소리는 하나도 안 들려요.', sound: 'pour', wait: 2.6, view: { eye: [2.9, 2.75, 0.3], look: [5.25, 1.6, -4.2], still: true } },
      { label: '정글 탐험 퀴즈', game: quiz({ title: '숲속에서', questions: [{ text: '방금 울린 소리는?', options: ['새소리', '배에서 나는 소리'] }, { text: '길을 잃으면?', options: ['손을 놓지 않는다', '따로 찾아본다'] }, { text: '커다란 잎은 무엇에 쓸까?', options: ['우산', '이불'] }] }), line: '탐험대 이름은 우리 둘의 이름으로 정했어요.', clip: 'cheer' },
      { label: '크게 소리치기', line: '“사랑해!” 물소리에 묻혀서 둘만 들었어요.', clip: 'cheer', hearts: true, sound: 'cheer', wait: 2.4, view: { eye: [5.0, 2.7, -4.0], look: [4.55, 1.95, -1.4], still: true } },
    ],
    finish: '머리카락 끝에 물방울이 맺혔어요.',
  });

  const sparkle = glimmer(area, [0, 1.4, 2], 2.4, 40, ['#ffe6a8', '#fff6dc'], 0.4);
  sparkle.visible = false;
  area.doing({
    id: 'greenhouse/tea',
    label: '밤의 온실에서 차 마시기',
    at: [0, 0, 3.4],
    reach: 1.8,
    places: [
      { at: [-0.85, 0.43, 2], heading: E, clip: 'sit' },
      { at: [0.85, 0.43, 2], heading: W, clip: 'sit' },
    ],
    view: { eye: [0.3, 1.75, 5.2], look: [0, 1.05, 1.4] },
    line: '유리 지붕 너머로 하늘이 그대로 보여요.',
    steps: [
      { label: '전구 켜기', line: '반딧불처럼 작은 불이 하나씩 떠올랐어요.', sound: 'tick', wait: 2.4, run: () => { sparkle.visible = true; area.dim(0.6, 1.6); } },
      { label: '꽃차 고르기', game: choose('어떤 꽃차로 할까요?', [{ name: '매화차', note: '겨울 끝의 향', color: '#f7d0da' }, { name: '국화차', note: '햇볕 같은 맛', color: '#f0d060' }, { name: '장미차', note: '입술까지 분홍', color: '#e2708a' }]), line: (result) => `${josa(result, '이/가')} 찻잔 속에서 천천히 피어나요.`, item: 'cup', sound: 'pour', wait: 2 },
      { label: '찻잔 너머로 바라보기', line: '김 사이로 눈이 마주쳤어요.', hearts: true, clip: 'reach', wait: 2.4, view: { eye: [-0.55, 1.35, 4.0], look: [0.15, 1.1, 1.6] } },
      { label: '지붕 위 하늘 보기', line: '별이 유리에 붙은 것 같아요.', wait: 3.4, view: { eye: [0.2, 0.9, 4.2], look: [0, 4.4, -0.4], still: true } },
    ],
    finish: '차가 식는 줄도 몰랐어요.',
    reset: () => {
      sparkle.visible = false;
      area.dim(1);
    },
  });
};
