import type { Object3D } from 'three';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import type { Area } from '../area';
import { pivot, timeline } from '../decor';

const N = Math.PI;
const E = Math.PI / 2;
const W = -Math.PI / 2;

/** 손으로 만드는 공방: 은반지, 올해의 향, 선캐처와 밀랍초, 찐빵과 피자, 젓가락 깎기 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-workshop');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(...['workshop', 'rings', 'buns', 'sticks'].map(part));
  const { sound } = area.stage;
  const { choose, mix, trace, timing, write, pairs } = games(sound);
  const { later, clear } = timeline(area);

  area.arrive = [0.2, 3.9, N];
  area.walk = [[-6.7, 6.7, -5.1, 5.1]];
  area.cage = [[-6.8, 6.8, -5.2, 5.2, 3.4]];
  area.box(-4.8, -4.2, 1.15, 0.5);
  area.box(0.4, -4.75, 1.35, 0.6);
  area.box(5.9, -2.3, 0.45, 1.35);
  area.box(-6.0, 2.4, 1.05, 1.15);
  area.box(-3.4, 2.4, 0.55, 1.0);
  area.box(4.4, 2.9, 0.38, 0.48);
  area.box(4.4, 5.1, 1.35, 0.25);
  for (const [x, z, r] of [[6.3, 4.7, 0.3], [-6.4, 4.8, 0.3], [-2.4, -4.9, 0.3], [-5.22, -3.35, 0.2], [-4.38, -3.35, 0.2], [5.05, -2.75, 0.2], [5.05, -1.85, 0.2]]) area.post(x, z, r);

  // 은반지
  const rings = pivot(area, part('rings'), -4.62, 0.79, -3.95);
  rings.visible = false;
  let spin = 0;
  area.doing({
    id: 'workshop/ring',
    label: '은반지 만들어 주기',
    at: [-4.8, 0, -2.9],
    reach: 1.6,
    places: [
      { at: [-4.38, 0.47, -3.35], heading: N, clip: 'sit' },
      { at: [-5.22, 0.47, -3.35], heading: N, clip: 'sit' },
    ],
    view: { eye: [-3.1, 1.6, -4.75], look: [-5.0, 0.95, -3.4] },
    line: '은 막대가 두 개. 서로의 반지를 만들기로 했어요.',
    steps: [
      { label: '손가락 재기', line: '실로 한 바퀴 감아 봤어요. 생각보다 가늘어요.', clip: 'reach', sound: 'tick', wait: 1.6 },
      { label: '동그랗게 다듬기', game: trace('반지 다듬기', '동그라미를 따라 살살 문질러요.', '다 됐어요', (t) => [0.5 + Math.sin(t * Math.PI * 2) * 0.34, 0.5 - Math.cos(t * Math.PI * 2) * 0.34], '#c9ced3'), line: (result) => `${result}점짜리 동그라미! 조금 찌그러진 건 손맛이에요.`, sound: 'tick', wait: 2.2, view: { eye: [-4.45, 1.15, -4.4], look: [-4.62, 0.85, -3.85], still: true }, run: () => { rings.visible = true; } },
      { label: '안쪽에 글자 새기기', game: write('반지 안쪽에 새길 말', '새기기'), line: '콩콩콩. 둘만 아는 자리에 글자가 생겼어요.', clip: 'throw', sound: 'tick', wait: 2 },
      { label: '서로 끼워 주기', line: '맞춤이라 쏙 들어갔어요. 둘 다 말없이 웃어요.', clip: 'reach', sound: 'ornament', hearts: true, wait: 2.8, view: { eye: [-4.75, 1.3, -4.7], look: [-4.8, 1.05, -3.3] } },
    ],
    finish: '반짝이는 게 반지만은 아닌 것 같아요.',
    reset: () => (rings.visible = false),
  });

  // 올해의 향
  const label = area.canvas(0.34, 0.2, () => {}, { detail: 640 });
  area.put(label.mesh, 0.98, 1.0, -4.27);
  label.mesh.visible = false;
  let scent = '올해의 향';
  const mist = area.steam([[1.0, 1.05, -4.4, 0.35]]);
  mist.visible = false;
  area.doing({
    id: 'workshop/perfume',
    label: '올해의 향 만들기',
    at: [0.4, 0, -3.3],
    reach: 1.6,
    places: [
      { at: [0.85, 0, -3.7], heading: N },
      { at: [0.05, 0, -3.7], heading: N },
    ],
    view: { eye: [2.7, 1.75, -3.0], look: [0.4, 1.15, -4.2] },
    line: '작은 병이 스물일곱 개. 하나씩 맡아 봐요.',
    steps: [
      { label: '향 세 방울 섞기', game: mix('올해의 향', '세 번 골라 한 병에 담아요.', [{ name: '귤껍질', color: '#f59a3c' }, { name: '눈 온 숲', color: '#8fc9b4' }, { name: '햇볕에 말린 이불', color: '#fbe6b0' }, { name: '바닷바람', color: '#7fb8d8' }, { name: '구운 설탕', color: '#c98a4a' }, { name: '새 책', color: '#d8cbb0' }], 3, '흔들어 섞기'), line: '또롱, 또롱, 또롱. 색도 예쁘게 섞였어요.', sound: 'pour', clip: 'reach', wait: 1.8, view: { eye: [1.55, 1.3, -3.75], look: [0.75, 1.05, -4.6], still: true }, run: () => { mist.visible = true; } },
      { label: '맡아 보기', line: '올해는 이 냄새로 기억될 거예요.', clip: 'reach', sound: 'sparkle', wait: 2.2 },
      { label: '이름 붙이기', game: write('이 향의 이름은?', '이름표 붙이기'), line: (result) => `「${result}」. 세상에 두 병뿐이에요.`, hearts: true, sound: 'ornament', wait: 3, view: { eye: [1.85, 1.35, -3.6], look: [0.95, 1.0, -4.3], still: true }, run: (result) => {
        scent = result || scent;
        label.mesh.visible = true;
        label.redraw((c, w, h) => {
          c.fillStyle = '#fffaf0';
          c.fillRect(0, 0, w, h);
          c.strokeStyle = '#c9a24a';
          c.lineWidth = h * 0.05;
          c.strokeRect(h * 0.08, h * 0.08, w - h * 0.16, h * 0.84);
          c.fillStyle = '#4a3a30';
          c.textAlign = 'center';
          c.textBaseline = 'middle';
          let size = h * 0.34;
          do c.font = `700 ${size}px sans-serif`; while (c.measureText(scent).width > w * 0.8 && (size -= 3) > 10);
          c.fillText(scent, w / 2, h * 0.52);
        });
      } },
    ],
    finish: '손목에 한 방울씩 나눠 뿌렸어요.',
    reset: () => {
      label.mesh.visible = false;
      mist.visible = false;
    },
  });

  // 선캐처
  const catcher = pivot(area, part('catcher'), 6.5, 2.55, -2.3);
  catcher.visible = false;
  const rays = ['#ff7a6a', '#ffd35a', '#6ad0e0', '#8fe0a8', '#c89aff'].map((color, k) => area.lamp(5.0 - (k % 3) * 0.6, 0.35, -3.3 + k * 0.5, { color, power: 0, reach: 1.7, always: true }));
  area.doing({
    id: 'workshop/suncatcher',
    label: '선캐처와 밀랍초 만들기',
    at: [4.5, 0, -2.3],
    reach: 1.7,
    places: [
      { at: [5.05, 0.47, -1.85], heading: E, clip: 'sit' },
      { at: [5.05, 0.47, -2.75], heading: E, clip: 'sit' },
    ],
    view: { eye: [6.4, 1.6, -0.5], look: [5.2, 1.0, -2.6] },
    line: '창가 책상에 유리 조각이 사탕처럼 쌓여 있어요.',
    steps: [
      { label: '유리 조각 고르기', game: mix('유리 조각', '네 조각을 골라 둥글게 이어요.', [{ name: '석류', color: '#e2574a' }, { name: '유자', color: '#f0c040' }, { name: '바다', color: '#3f9ab0' }, { name: '새싹', color: '#5fae8a' }, { name: '보랏빛', color: '#a86ac0' }, { name: '벚꽃', color: '#f29ab2' }], 4, '이어 붙이기'), line: '동그란 해 모양이 됐어요.', sound: 'ornament', clip: 'reach', wait: 1.4 },
      { label: '창가에 걸기', line: '빛이 통과하자 바닥에 무지개가 떨어졌어요.', clip: 'reach', sound: 'sparkle', wait: 3.4, view: { eye: [3.6, 1.35, -0.9], look: [6.3, 1.5, -2.6], still: true }, run: () => { catcher.visible = true; } },
      { label: '밀랍에 심지 담그기', game: timing({ title: '밀랍초 만들기', guide: '색이 가장 진할 때 꺼내요.', button: '꺼내기', rounds: 4, pace: 1.5 }), line: (result) => `${result.split('/')[0]}겹이 고르게 입혀졌어요. 꿀 냄새가 나요.`, sound: 'pour', wait: 1.6 },
      { label: '초에 불 붙이기', line: '유리 조각에도 작은 불꽃이 하나씩 켜졌어요.', item: 'candle', clip: 'reach', hearts: true, wait: 2.6 },
    ],
    finish: '흐린 날에도 우리 집 창에는 해가 뜰 거예요.',
    reset: () => (catcher.visible = false),
  });

  // 찐빵과 피자
  const buns = pivot(area, part('buns'), -5.05, 0.9, 2.4);
  buns.visible = false;
  const heat = area.steam([[-5.0, 1.0, 2.0, 0.6], [-5.0, 1.0, 2.8, 0.6]]);
  heat.visible = false;
  area.fire(-5.72, 0.93, 2.4, 0.42);
  const oven = area.lamp(-4.7, 1.1, 2.4, { color: '#ff8a40', power: 5, reach: 5, always: true });
  area.doing({
    id: 'workshop/bread',
    label: '찐빵과 피자 굽기',
    at: [-2.5, 0, 2.4],
    reach: 1.7,
    places: [
      { at: [-2.55, 0, 2.0], heading: W },
      { at: [-2.55, 0, 2.8], heading: W },
    ],
    view: { eye: [-4.5, 1.7, 0.6], look: [-2.9, 1.05, 2.5] },
    line: '화덕이 벌써 뜨끈해요. 소매부터 걷어요.',
    steps: [
      { label: '반죽 치대기', game: timing({ title: '반죽 치대기', guide: '박자에 맞춰 꾹꾹 눌러요.', button: '꾹', rounds: 4, pace: 1.2 }), line: '말랑말랑. 누가 볼이고 누가 반죽인지 모르겠어요.', clip: 'push', sound: 'thud', wait: 1.8 },
      { label: '팥소와 토핑 고르기', game: mix('무엇을 올릴까요?', '세 가지를 골라요.', [{ name: '통팥', color: '#7a3a3a' }, { name: '치즈', color: '#f6e0a0' }, { name: '토마토', color: '#e2574a' }, { name: '버섯', color: '#c9a98a' }, { name: '바질', color: '#5f9a48' }, { name: '고구마', color: '#e8a04a' }], 3, '올리기'), line: '밀가루가 콧등에 묻었어요. 닦아 주는 척 더 묻혀요.', clip: 'reach', wait: 1.6 },
      { label: '화덕에 넣기', line: '불빛이 얼굴에 일렁여요.', clip: 'push', sound: 'sizzle', wait: 2.6, view: { eye: [-3.6, 1.5, 0.9], look: [-5.6, 1.0, 2.5], still: true }, run: () => later(1.4, () => { heat.visible = true; }) },
      { label: '때맞춰 꺼내기', game: timing({ title: '노릇노릇할 때 꺼내기', guide: '부풀어 오른 순간에 눌러요.', button: '지금!', rounds: 2, pace: 1.7 }), line: '겉은 바삭, 속은 폭신. 완벽해요!', sound: 'cheer', item: 'bun', wait: 2.4, view: { eye: [-3.7, 1.6, 1.2], look: [-5.1, 0.95, 2.4], still: true }, run: () => { buns.visible = true; } },
      { label: '반 갈라 나눠 먹기', line: '김이 확! 큰 쪽을 슬쩍 밀어 줬어요.', clip: 'reach', hearts: true, wait: 2.4 },
    ],
    finish: '남은 찐빵은 아침에 데워 먹기로 해요.',
    reset: () => {
      buns.visible = false;
      heat.visible = false;
      clear();
    },
  });

  const sticks = part('sticks');
  sticks.visible = false;
  area.doing({
    id: 'workshop/chopsticks',
    label: '나무 젓가락 깎기',
    at: [4.4, 0, 1.7],
    reach: 1.8,
    places: [
      { at: [5.3, 0.12, 2.9], heading: W, clip: 'sit' },
      { at: [3.5, 0.12, 2.9], heading: E, clip: 'sit' },
    ],
    view: { eye: [4.0, 1.7, -0.9], look: [4.4, 0.6, 2.9] },
    line: '설날 아침 떡국에 쓸 젓가락을 깎아요.',
    steps: [
      { label: '나무 고르기', game: choose('어떤 나무로 할까요?', [{ name: '벚나무', note: '붉고 매끈해요', color: '#b5654a' }, { name: '참나무', note: '단단하고 듬직해요', color: '#c9a06a' }, { name: '대추나무', note: '복이 온대요', color: '#7a3a2a' }]), line: (result) => `${josa(result, '을/를')} 골랐어요. 나이테가 고와요.`, clip: 'reach' },
      { label: '사각사각 깎기', game: trace('젓가락 깎기', '결을 따라 천천히 밀어요.', '다 깎았어요', (t) => [0.14 + t * 0.72, 0.62 - t * 0.26 + Math.sin(t * 9) * 0.03], '#c98a5a'), line: (result) => `${result}점! 나무 냄새가 솔솔 나요.`, sound: 'tick', clip: 'push', wait: 1.8, run: () => { sticks.visible = true; } },
      { label: '자개 무늬 맞추기', game: pairs({ title: '자개 붙이기', guide: '같은 무늬끼리 짝을 맞춰요.', faces: [{ name: '구름', color: '#bfe6e0' }, { name: '매화', color: '#f2c6d0' }, { name: '물결', color: '#a8c8e8' }, { name: '달', color: '#f0e0b0' }] }), line: '기울이면 무지갯빛으로 반짝여요.', sound: 'sparkle', wait: 2.2, view: { eye: [4.95, 1.05, 2.1], look: [4.35, 0.5, 2.9], still: true } },
      { label: '나란히 맞춰 보기', line: '길이가 조금 달라요. 그래서 우리 것 같아요.', hearts: true, clip: 'reach', wait: 2.2 },
    ],
    finish: '내일 아침 떡국이 더 맛있겠어요.',
    reset: () => (sticks.visible = false),
  });

  area.onUpdate((dt, time) => {
    spin = rings.visible ? spin + dt : 0;
    rings.rotation.y = Math.sin(spin * 0.8) * 0.5;
    catcher.rotation.y = Math.sin(time * 0.7) * 0.35;
    rays.forEach((ray, k) => {
      ray.power += ((catcher.visible ? 1.4 + Math.sin(time * 0.9 + k) * 0.5 : 0) - ray.power) * Math.min(1, dt * 1.5);
    });
    oven.power = 5 + Math.sin(time * 9) * 0.5 + Math.sin(time * 23) * 0.35;
  });
};
