import { Group, type Object3D } from 'three';
import { auldLangSyne, firstLight, type Song } from '../../core/songs';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import type { Area } from '../area';
import { falling, timeline } from '../decor';

const N = Math.PI;
/** 무대의 높이 */
const T = 0.6;

/** 공연장: 신년 음악회, 피아노 연탄, 장단 맞추기, 막이 세 번 바뀌는 뮤지컬, 프로그램 북 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-hall');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(...['hall', 'players', 'set-1', 'set-2', 'set-3'].map(part));
  const { sound } = area.stage;
  const { choose, rhythm, quiz, write } = games(sound);

  area.arrive = [4.9, 5.4, N];
  area.walk = [[-7.6, 7.6, -2.0, 6.7], [-6.4, 6.4, -6.5, -2.2]];
  area.cage = [[-7.7, 7.7, -6.6, 6.7, 5.6]];
  area.deck(0, -4.75, 6.6, 2.5, T);
  area.deck(-6.2, -1.95, 0.7, 0.5, 0, T, N);
  area.box(1.0, -2.2, 6.4, 0.12);
  for (const z of [1.0, 2.35, 3.7]) {
    area.box(-4.7, z + 0.05, 1.95, 0.3);
    if (z < 3) area.box(0.95, z + 0.05, 1.95, 0.3);
    if (z < 3) area.box(4.3, z + 0.05, 1.3, 0.3);
  }
  area.box(3.6, 3.7, 0.2, 0.3);
  area.box(6.9, 1.2, 0.4, 0.9);
  area.box(-3.2, -5.1, 0.8, 0.95);
  area.box(-3.2, -3.42, 0.55, 0.18);
  area.post(2.95, -3.75, 0.35);
  area.post(4, -3.85, 0.35);

  // 막. 가장자리를 축으로 접힌다.
  const wings = (['curtain-l', 'curtain-r'] as const).map((name, k) => {
    const holder = new Group();
    holder.position.set(k ? 6.3 : -6.3, T, -3.15);
    area.group.add(holder);
    const cloth = part(name);
    area.group.updateWorldMatrix(true, true);
    area.group.add(cloth);
    holder.updateWorldMatrix(true, false);
    holder.attach(cloth);
    return holder;
  });
  let closed = 0.12;
  let goal = 0.12;
  const sets = ['set-1', 'set-2', 'set-3'].map(part);
  const players = part('players');
  const scene = (which: number) => {
    sets.forEach((set, k) => (set.visible = k === which));
    players.visible = which === 9;
  };
  scene(-1);
  const petals = falling(area, 'petal', 160);
  petals.level = 0;
  const { later, clear } = timeline(area);
  const rest = () => {
    clear();
    sound.play(null);
    scene(-1);
    goal = 0.12;
    petals.level = 0;
    area.dim(1);
  };
  /** 막을 닫았다가 무대를 바꾸고 다시 연다. */
  const change = (which: number) => {
    goal = 1;
    later(1.5, () => {
      scene(which);
      goal = 0.12;
    });
  };
  area.onUpdate((dt) => {
    closed += (goal - closed) * Math.min(1, dt * 2.6);
    for (const wing of wings) wing.scale.x = Math.max(0.1, closed);
  });

  const seats = [
    { at: [-0.23 + 0.78, 0.36, 1.0] as const, heading: N, clip: 'sit' as const },
    { at: [-0.23, 0.36, 1.0] as const, heading: N, clip: 'sit' as const },
  ] as const;
  const watching = { eye: [2.1, 1.75, -0.6], look: [0.05, 0.95, 1.3] } as const;
  const stageView = { eye: [0.6, 2.7, 4.6], look: [0, 1.75, -4.6], still: true } as const;

  area.doing({
    id: 'hall/concert',
    label: '신년 음악회 듣기',
    at: [-2.35, 0, 0.1],
    reach: 1.9,
    places: [seats[0], seats[1]],
    view: watching,
    line: '객석의 불이 천천히 어두워져요.',
    steps: [
      { label: '막 올리기', line: '연주자들이 활을 들었어요.', sound: 'whoosh', wait: 3.2, view: stageView, run: () => { change(9); area.dim(0.8, 2); } },
      { label: '첫 곡 고르기', game: choose('새해 첫 곡은 무엇일까요?', [{ name: '왈츠', note: '빙글빙글 도는 세 박자' }, { name: '첫 해 노래', note: '바다에서 해가 오르는 곡' }, { name: '올드 랭 사인', note: '옛 친구를 떠올리는 노래' }]), line: (result) => `${josa(result, '이/가')} 시작됐어요. 숨소리도 작아져요.`, wait: 4.5, run: (result) => sound.play(songs[result] ?? 'waltz') },
      { label: '손 잡고 듣기', line: '팔걸이 위에서 손이 살짝 겹쳤어요.', hearts: true, wait: 3, view: watching },
      { label: '박자 맞춰 박수 치기', game: rhythm({ title: '다 같이 박수', guide: '지휘자의 손짓에 맞춰 쳐요.', lanes: 2, notes: Array.from({ length: 16 }, (_, k): [number, number, number] => [1.2 + k * 0.45, k % 2, k % 2 ? 392 : 262]) }), line: (result) => `${result.split('/')[0]}번 딱 맞았어요. 지휘자가 돌아보고 웃어요.`, clip: 'cheer', sound: 'cheer', wait: 2, view: stageView, run: () => sound.applause() },
    ],
    finish: '앙코르까지 다 듣고 나왔어요.',
    reset: rest,
  });

  area.doing({
    id: 'hall/musical',
    label: '뮤지컬 보기',
    at: [2.95, 0, 0.1],
    reach: 1.7,
    places: [seats[0], seats[1]],
    view: watching,
    line: '두 사람이 만나는 이야기래요.',
    steps: [
      { label: '1막: 달밤의 골목', line: '가로등 아래에서 두 사람이 처음 마주쳐요.', sound: 'whoosh', wait: 4, view: stageView, run: () => { change(0); area.dim(0.75, 2); sound.play('waltz'); } },
      { label: '2막: 바다로 떠난 배', line: '파도 사이로 작은 돛배가 떠나가요.', wait: 4, run: () => change(1) },
      { label: '다음 이야기 정하기', game: choose('두 사람은 다시 만날까요?', [{ name: '눈 오는 날 다시', note: '종 아래에서' }, { name: '편지로 먼저', note: '일 년을 기다려요' }, { name: '바로 돌아오기', note: '배를 돌려요' }]), line: (result) => `‘${result}’ 결말이래요. 손수건을 준비해요.`, view: watching },
      { label: '3막: 눈 내린 숲의 종', line: '종이 울리고, 무대에 꽃잎이 쏟아져요.', sound: 'bell', wait: 5, hearts: true, view: stageView, run: () => { change(2); later(2.4, () => { petals.level = 1; sound.bell(0.8); }); } },
      { label: '커튼콜에 일어나 박수', line: '손바닥이 뜨거워지도록 쳤어요.', clip: 'cheer', sound: 'cheer', wait: 2.6, view: watching, run: () => sound.applause() },
    ],
    finish: '주제곡이 입에서 떨어지지 않아요.',
    reset: rest,
  });

  area.doing({
    id: 'hall/piano',
    label: '피아노 앞에 앉기',
    at: [-3.2, T, -2.9],
    reach: 1.7,
    places: [
      { at: [-2.92, T + 0.45, -3.42], heading: N, clip: 'sit' },
      { at: [-3.48, T + 0.45, -3.42], heading: N, clip: 'sit' },
    ],
    view: { eye: [-0.9, 2.4, -2.9], look: [-3.3, 1.45, -3.9] },
    line: '건반이 차가워요. 손을 비벼 녹여요.',
    steps: [
      { label: '같이 한 곡 치기', game: rhythm({ title: '둘이서 치는 피아노', guide: '왼쪽 두 줄은 낮은 손, 오른쪽 두 줄은 높은 손', lanes: 4, notes: duet }), line: (result) => `${result}개의 음을 맞췄어요. 텅 빈 객석에 울려 퍼져요.`, clip: 'reach', hearts: true, wait: 2 },
      { label: '한 손씩 바꿔 치기', line: '왼손은 나, 오른손은 너. 팔이 엇갈렸어요.', clip: 'reach', wait: 2.6, view: { eye: [-5.6, 2.05, -2.3], look: [-3.1, 1.4, -3.75], still: true }, run: () => [262, 330, 392, 523, 659, 784].forEach((pitch, k) => later(k * 0.28, () => sound.note(pitch, 0.6))) },
      { label: '곡 이름 붙이기', game: write('방금 친 곡의 이름', '악보에 적기'), line: (result) => `「${result}」. 세상에 하나뿐인 곡이에요.` },
      { label: '일어나 인사하기', line: '빈 객석에서 누군가 박수를 쳐요.', clip: 'bow', wait: 3, view: { eye: [-2.6, 2.5, 0.6], look: [-3.1, 1.3, -3.6] }, run: () => sound.applause() },
    ],
    finish: '뚜껑을 살며시 덮었어요.',
    reset: rest,
  });

  area.doing({
    id: 'hall/drum',
    label: '장구와 북 치기',
    at: [3.45, T, -2.8],
    reach: 1.7,
    places: [
      { at: [4, T + 0.12, -3.3], heading: N, clip: 'sit' },
      { at: [2.95, T + 0.12, -3.35], heading: N, clip: 'sit' },
    ],
    view: { eye: [5.4, 2.3, -5.7], look: [3.4, 1.1, -3.4], still: true },
    line: '채를 가볍게 쥐어요. 덩, 하고 한번 울려 봐요.',
    steps: [
      { label: '장단 고르기', game: choose('어떤 장단으로 할까요?', [{ name: '굿거리', note: '어깨가 저절로 들썩' }, { name: '세마치', note: '언덕을 넘는 걸음' }, { name: '자진모리', note: '점점 신나게' }]), line: (result) => `${result} 장단이에요. 덩 기덕 쿵 더러러러.`, sound: 'thud' },
      { label: '장단 맞추기', game: rhythm({ title: '덩 덕 쿵 덕', guide: '왼쪽은 북, 오른쪽은 장구예요.', lanes: 2, notes: [0, 0.6, 0.9, 1.2, 1.8, 2.1, 2.4, 3, 3.3, 3.6, 4.2, 4.5, 4.8, 5.1, 5.4, 6].map((at, k): [number, number, number] => [1.2 + at, k % 3 ? 1 : 0, k % 3 ? 196 : 98]) }), line: (result) => `${result.split('/')[0]}번 들어맞았어요. 얼쑤!`, clip: 'push', sound: 'thud', wait: 1.6 },
      { label: '추임새 넣기', line: '좋다! 얼씨구! 목소리가 무대 천장까지 올라가요.', clip: 'cheer', hearts: true, wait: 2.4, view: { eye: [3.4, 1.9, -0.4], look: [3.45, 1.15, -3.6] }, run: () => [0, 0.32, 0.64, 0.8, 1.12].forEach((at) => later(at, () => sound.thud(0.8))) },
    ],
    finish: '손바닥이 얼얼하고 기분은 상쾌해요.',
    reset: rest,
  });

  area.doing({
    id: 'hall/program',
    label: '프로그램 북 고르기',
    at: [6, 0, 1.2],
    reach: 1.7,
    places: [
      { at: [6.15, 0, 0.85], heading: Math.PI / 2 },
      { at: [6.15, 0, 1.55], heading: Math.PI / 2 },
    ],
    view: { eye: [4.3, 1.9, 2.9], look: [6.4, 1.1, 1.1] },
    line: '오늘의 공연이 세 가지 적혀 있어요.',
    steps: [
      { label: '공연 고르기', game: choose('무엇을 볼까요?', [{ name: '신년 음악회', color: '#8f2532' }, { name: '국악 한마당', color: '#2f5f80' }, { name: '사랑 이야기 뮤지컬', color: '#c9a24a' }]), line: (result) => `「${result}」 표 두 장이 나란히 나왔어요.`, sound: 'ornament' },
      { label: '반쪽 표 바꿔 갖기', line: '서로의 표를 지갑 속에 넣었어요.', clip: 'reach', hearts: true, wait: 1.8 },
      { label: '관람 예절 맞히기', game: quiz({ title: '공연 보기 전에', questions: [{ text: '휴대폰은?', options: ['꺼 둔다', '크게 켠다'] }, { text: '박수는 언제?', options: ['곡이 다 끝나고', '아무 때나'] }, { text: '옆 사람이 졸면?', options: ['어깨를 빌려준다', '노래를 부른다'] }] }), line: '안내원이 좋은 자리로 바꿔 줬어요.', clip: 'cheer' },
    ],
    finish: '이제 자리에 앉으면 막이 올라가요.',
  });
};

const songs: Record<string, Song | 'waltz'> = { '첫 해 노래': firstLight, '올드 랭 사인': auldLangSyne };
/** 낮은 손과 높은 손이 번갈아 나오는 짧은 곡 */
const duet = [[0, 0, 131], [0.4, 2, 330], [0.8, 3, 392], [1.2, 1, 196], [1.6, 2, 330], [2, 3, 440], [2.4, 0, 147], [2.8, 2, 349], [3.2, 3, 440], [3.6, 1, 196], [4, 3, 392], [4.4, 2, 330], [4.8, 0, 131], [5.2, 2, 262], [5.6, 3, 330], [6, 1, 196], [6.4, 2, 294], [7, 0, 131], [7, 3, 523]].map(([at, lane, pitch]): [number, number, number] => [1.2 + at, lane, pitch]);
