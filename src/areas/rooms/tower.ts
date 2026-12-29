import { AdditiveBlending, Mesh, PlaneGeometry, ShaderMaterial, type Object3D } from 'three';
import { air } from '../../world/air';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import type { Area } from '../area';
import { timeline } from '../decor';
import { lump, Shape } from '../plants';
import { show, skyline } from '../scape';

const N = Math.PI;
const E = Math.PI / 2;

/** 해맞이 전망대: 실내에서 보는 첫해, 창가의 저녁, 유리 바닥, 천장의 오로라 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-tower');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(...['tower', 'dishes'].map(part));
  const { stage } = area;
  const { sound } = stage;
  const { prop } = stage.world.materials;
  const { choose, timing, mix, quiz, write } = games(sound);
  const { later, clear } = timeline(area);

  area.arrive = [5.2, 4.4, N];
  area.walk = [[-7.4, 7.4, -5.4, 5.6]];
  area.cage = [[-7.6, 7.6, -5.6, 5.6, 4.0]];
  area.post(5.9, -2.6, 0.58);
  area.post(5.9, 1.8, 0.52);
  area.box(-1.2, -3.6, 1.1, 0.45);
  area.box(1.6, 5.2, 1.35, 0.35);
  for (const [x, z, r] of [[1.3, -5.2, 0.25], [-3.2, -5.2, 0.25], [-7.3, 5.2, 0.35], [7.3, 5.2, 0.35], [-2.6, 5.3, 0.35], [0.9, -0.7, 1.7]]) area.post(x, z, r);

  // 아득히 아래의 바다와 마을
  const LOW = -64;
  area.openSea(12, LOW);
  const land = new Shape();
  for (const [x, z, r, h] of [[-60, 40, 70, 0.16], [-120, -40, 80, 0.3], [-20, 90, 60, 0.12], [-150, 60, 90, 0.34]] as const) land.ball([x, LOW - 3, z], r, h, (up) => (up > 0.7 ? '#e6edf5' : '#6c7f6a'), 'grass', 7, 18, 0.12);
  show(area, land);
  skyline(area, [[-40, 26, 9, 14], [-52, 12, 8, 20], [-34, 44, 10, 11], [-66, 30, 9, 26], [-28, 14, 7, 9], [-58, 52, 10, 17], [-78, 8, 9, 22], [-22, 34, 7, 8], [-46, -8, 8, 12], [-84, 40, 11, 30], [-14, 22, 6, 7], [-68, -22, 9, 15]], { y: LOW + 4, wall: '#5a6072', light: '#ffd9a0' });
  area.many(lump(prop, '#dfe7f0', 'snow', 0.5), [[-6, LOW + 2, 30, 0, 9], [-90, LOW + 4, 70, 1, 16]], false);
  const boats = new Shape();
  for (const [x, z] of [[20, -30], [46, 14], [70, -52], [-4, -60], [90, 30]]) boats.box([x, LOW, z], [5, 1.4, 1.8], '#f2f2ee', 'none', x).box([x, LOW + 1.4, z], [2, 1.4, 1.4], '#ffcf8a', 'none', x);
  show(area, boats);

  // 해맞이
  const eastView = { eye: [4.6, 1.75, 1.0], look: [8.4, 1.45, -0.9] } as const;
  area.doing({
    id: 'tower/sunrise',
    label: '창가에서 첫해 보기',
    at: [6.9, 0, -0.4],
    reach: 1.6,
    places: [
      { at: [7.15, 0, -0.05], heading: E },
      { at: [7.15, 0, -0.75], heading: E },
    ],
    view: eastView,
    line: '밖은 영하 십 도인데 우리는 코트를 벗었어요.',
    steps: [
      { label: '해 뜰 시각으로 맞추기', line: '수평선이 귤색으로 번지기 시작해요.', wait: 4, sound: 'tick', run: () => { stage.setClock(7 * 60 + 20, 0.6); area.dim(0.35, 2); } },
      { label: '몇 초 뒤에 뜰까 내기하기', game: timing({ title: '해 뜨는 순간', guide: '가장자리가 반짝하는 순간에 눌러요.', button: '지금 떴다!', rounds: 2, pace: 2 }), line: '떴다! 유리에 얼굴이 온통 주황빛이에요.', sound: 'cheer', clip: 'cheer', wait: 4.5, run: () => stage.setClock(7 * 60 + 32, 0.6) },
      { label: '새해 첫마디 하기', game: write('올해 가장 먼저 하고 싶은 말', '귓속말하기'), line: (result) => `“${result}”`, hearts: true, wait: 2.4, view: { eye: [6.6, 1.55, 2.6], look: [7.25, 1.2, -0.7], still: true } },
      { label: '따뜻한 차로 건배', line: '잔 속에도 작은 해가 떠 있어요.', item: 'cup', clip: 'reach', sound: 'ornament', wait: 2.4, view: eastView },
    ],
    finish: '콧등이 하나도 안 시린 해맞이였어요.',
    reset: () => area.dim(1),
  });

  const dishes = part('dishes');
  dishes.visible = false;
  area.doing({
    id: 'tower/dinner',
    label: '창가 자리에서 저녁 먹기',
    at: [4.9, 0, -2.6],
    reach: 1.7,
    places: [
      { at: [5.9, 0.43, -1.62], heading: N, clip: 'sit' },
      { at: [5.9, 0.43, -3.58], heading: 0, clip: 'sit' },
    ],
    view: { eye: [3.2, 1.7, -2.3], look: [6.2, 1.05, -2.65] },
    line: '촛불 너머로 항구의 불빛이 반짝여요.',
    steps: [
      { label: '코스 고르기', game: choose('오늘의 저녁은?', [{ name: '바다 코스', note: '관자와 도미' }, { name: '불의 코스', note: '숯불에 구운 고기' }, { name: '숲 코스', note: '버섯과 뿌리채소' }]), line: (result) => `${josa(result, '으로/로')} 주문했어요.`, sound: 'bell', wait: 2, run: () => later(1.2, () => (dishes.visible = true)) },
      { label: '잔 채우고 건배하기', line: '쨍. 유리 부딪치는 소리가 맑아요.', item: 'glass', clip: 'reach', sound: 'ornament', hearts: true, wait: 2.2, view: { eye: [4.3, 1.45, -4.4], look: [6.0, 1.05, -2.4], still: true } },
      { label: '한 점 바꿔 먹기', line: '네 것이 더 맛있어 보였는데, 정말 더 맛있어요.', item: 'fork', clip: 'reach', wait: 2 },
      { label: '디저트에 초 하나 꽂기', game: mix('디저트 접시', '두 가지를 골라 담아요.', [{ name: '초콜릿 케이크', color: '#5a3322' }, { name: '귤 셔벗', color: '#f0a03c' }, { name: '딸기 타르트', color: '#e0415a' }, { name: '바닐라 크림', color: '#fff3dc' }], 2, '초 꽂기'), line: '작은 초를 둘이 함께 불어서 껐어요.', clip: 'push', sound: 'whoosh', view: { eye: [3.2, 1.7, -2.3], look: [6.2, 1.05, -2.65] } },
    ],
    finish: '계산서 대신 창밖을 한 번 더 봤어요.',
    reset: () => {
      clear();
      dishes.visible = false;
    },
  });

  // 유리 바닥
  const pane = new Mesh(new PlaneGeometry(2.6, 6.4).rotateX(-Math.PI / 2), new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    uniforms: { uTime: air.uTime },
    vertexShader: 'varying vec2 vAt; void main() { vAt = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying vec2 vAt; uniform float uTime; void main() { float line = smoothstep(0.02, 0.0, abs(fract(vAt.x * 1.0 + vAt.y * 2.4 - uTime * 0.05) - 0.5) - 0.02); gl_FragColor = vec4(0.75, 0.88, 1.0, 0.1 + 0.12 * line); }',
  }));
  pane.renderOrder = 4;
  area.put(pane, -5.8, 0.005, -1.6);
  area.doing({
    id: 'tower/glass',
    label: '유리 바닥 건너기',
    at: [-5.8, 0, 2.2],
    reach: 1.8,
    places: [
      { at: [-6.2, 0.01, 0.6], heading: N },
      { at: [-5.4, 0.01, 0.6], heading: N },
    ],
    view: { eye: [-3.6, 2.7, 3.4], look: [-5.9, 0.55, -0.4] },
    line: '발아래로 마을이 장난감처럼 펼쳐져 있어요.',
    steps: [
      { label: '발끝부터 올려 보기', line: '으, 유리가 단단한 건 알지만요!', clip: 'reach', sound: 'tick', wait: 2 },
      { label: '아래 내려다보기', line: '지붕들이 성냥갑만 해요. 손에 땀이 나요.', wait: 3, view: { eye: [-5.8, 2.9, 1.5], look: [-5.8, -1.5, -0.1], still: true } },
      { label: '겁쟁이 테스트', game: quiz({ title: '누가 더 용감할까', questions: [{ text: '한가운데서 뛰어 볼래요?', options: ['뛴다', '절대 안 뛴다'] }, { text: '무서울 때는?', options: ['눈을 감는다', '손을 잡는다'] }, { text: '제일 먼저 건너는 사람은?', options: ['나', '너'] }] }), line: '용감한 척하던 사람의 손이 더 축축했어요.', view: { eye: [-3.6, 2.7, 3.4], look: [-5.9, 0.55, -0.4] } },
      { label: '한가운데서 만세', line: '하늘 위에 떠 있는 것 같아요!', clip: 'cheer', hearts: true, sound: 'cheer', wait: 2.6, view: { eye: [-6.9, 1.35, -1.9], look: [-5.7, 1.0, 0.8], still: true } },
    ],
    finish: '다리가 후들거려도 한 번 더 건넜어요.',
  });

  // 천장의 오로라
  const uOn = { value: 0.25 };
  const aurora = new Mesh(new PlaneGeometry(5.4, 5.4).rotateX(Math.PI / 2), new ShaderMaterial({
    uniforms: { uTime: air.uTime, uOn },
    vertexShader: 'varying vec2 vAt; void main() { vAt = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec2 vAt; uniform float uTime, uOn;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.98, 78.23))) * 43758.5); }
void main() {
  vec3 color = vec3(0.01, 0.02, 0.06);
  vec2 cell = floor((vAt + 1.0) * 34.0);
  float star = step(0.972, hash(cell)) * smoothstep(0.5, 0.1, length(fract((vAt + 1.0) * 34.0) - 0.5)) * (0.6 + 0.4 * sin(uTime * 2.0 + hash(cell + 3.0) * 40.0));
  color += star;
  for (int i = 0; i < 4; i++) {
    float k = float(i);
    float bend = 0.34 * sin(vAt.x * (1.7 + k * 0.5) + uTime * (0.22 + k * 0.05) + k * 1.9) + 0.1 * sin(vAt.x * 6.0 - uTime * 0.6 + k);
    float d = vAt.y - bend - (k - 1.5) * 0.36;
    float veil = exp(-max(0.0, d) * 3.6) * smoothstep(-0.05, 0.03, d) * (0.6 + 0.4 * sin(vAt.x * 26.0 + uTime + k * 3.0));
    color += veil * mix(vec3(0.1, 0.95, 0.55), vec3(0.62, 0.3, 1.0), 0.5 + 0.5 * sin(k * 2.0 + vAt.x * 2.0)) * uOn;
  }
  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`,
  }));
  area.put(aurora, 0.9, 4.62, -0.7);
  const spill = new Mesh(new PlaneGeometry(9, 9).rotateX(-Math.PI / 2), new ShaderMaterial({ transparent: true, depthWrite: false, blending: AdditiveBlending, uniforms: { uOn, uTime: air.uTime }, vertexShader: 'varying vec2 vAt; void main() { vAt = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'varying vec2 vAt; uniform float uOn, uTime; void main() { float r = 1.0 - length(vAt); gl_FragColor = vec4(mix(vec3(0.1, 0.8, 0.5), vec3(0.5, 0.3, 0.9), 0.5 + 0.5 * sin(uTime * 0.3 + vAt.x * 2.0)) * max(0.0, r) * max(0.0, uOn - 0.3) * 0.34, 1.0); }' }));
  area.put(spill, 0.9, 0.43, -0.7);
  let level = 0.25;
  area.onUpdate((dt) => (uOn.value += (level - uOn.value) * Math.min(1, dt * 1.2)));
  area.doing({
    id: 'tower/aurora',
    label: '누워서 천장 보기',
    at: [0.9, 0, 1.6],
    reach: 1.8,
    places: [
      { at: [1.25, 0.41, 0.2], heading: N, clip: 'sit' },
      { at: [0.55, 0.41, 0.2], heading: N, clip: 'sit' },
    ],
    view: { eye: [2.9, 1.5, -2.0], look: [0.8, 0.95, 0.2] },
    line: '정각이 되면 천장의 하늘이 열린대요.',
    steps: [
      { label: '정각 기다리기', line: '불이 꺼지고, 초록빛 장막이 스르르 내려와요.', sound: 'bell', wait: 4, view: { eye: [0.9, 1.0, 1.9], look: [0.9, 4.6, -1.2], still: true }, run: () => { level = 1.15; area.dim(0.2, 2.4); sound.play('waltz'); } },
      { label: '빛의 색 바라기', game: choose('어떤 빛이 보고 싶어요?', [{ name: '초록 물결', note: '가장 흔하고 가장 고운 빛', color: '#3ad08a' }, { name: '보랏빛 장막', note: '아주 추운 밤에만', color: '#8a5ae0' }]), line: (result) => `${josa(result, '이/가')} 머리 위를 천천히 지나가요.`, wait: 3, run: () => (level = 1.5) },
      { label: '어깨에 기대기', line: '천장이 낮은 건지, 하늘이 내려온 건지 모르겠어요.', hearts: true, wait: 3, view: { eye: [2.3, 1.2, -1.4], look: [0.8, 0.95, 0.2], still: true } },
    ],
    finish: '다음 정각에도 다시 오기로 했어요.',
    reset: () => {
      level = 0.25;
      area.dim(1);
      sound.play(null);
    },
  });
  area.bench({ id: 'tower-sofa', label: '북쪽 바다 보며 쉬기', seats: [[-0.8, -3.66], [-1.6, -3.66]], y: 0.46, heading: N, distance: 3.4 });
};
