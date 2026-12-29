import type { Object3D } from 'three';
import { seasideRoad } from '../../core/songs';
import { games } from '../../ui/games';
import type { Area } from '../area';
import { timeline } from '../decor';

const N = Math.PI;
type Film = (context: CanvasRenderingContext2D, w: number, h: number, t: number) => void;

const sky = (context: CanvasRenderingContext2D, w: number, h: number, ...colors: string[]) => {
  const paint = context.createLinearGradient(0, 0, 0, h);
  colors.forEach((color, k) => paint.addColorStop(k / (colors.length - 1), color));
  context.fillStyle = paint;
  context.fillRect(0, 0, w, h);
};
const disc = (context: CanvasRenderingContext2D, x: number, y: number, r: number, color: string) => {
  context.fillStyle = color;
  context.beginPath();
  context.arc(x, y, r, 0, 7);
  context.fill();
};
/** 머리가 큰 두 사람의 뒷모습 */
const pair = (context: CanvasRenderingContext2D, x: number, y: number, s: number) => {
  for (const [dx, coat, hat] of [[-0.62, '#c8302f', '#f4efe4'], [0.62, '#2f4468', '#7d8794']] as const) {
    context.fillStyle = coat;
    context.beginPath();
    context.roundRect(x + dx * s - s * 0.42, y - s * 1.3, s * 0.84, s * 1.3, s * 0.3);
    context.fill();
    disc(context, x + dx * s, y - s * 1.72, s * 0.56, hat);
    disc(context, x + dx * s, y - s * 2.36, s * 0.16, hat);
  }
};

const films: Record<string, Film> = {
  // 바닷길을 달리는 영화
  '바닷길 드라이브': (c, w, h, t) => {
    sky(c, w, h, '#5f6fae', '#f2a27a', '#ffd9a0');
    disc(c, w * 0.7, h * (0.62 - 0.02 * t), h * 0.13, '#fff0c0');
    c.fillStyle = '#3f7f9a';
    c.fillRect(0, h * 0.6, w, h);
    c.fillStyle = '#4f5c50';
    for (let k = 0; k < 6; k++) disc(c, ((k * w * 0.26 - t * w * 0.05) % (w * 1.5)) - w * 0.1, h * 0.66, h * 0.16, '#5c6f62');
    c.fillStyle = '#4a4f5a';
    c.fillRect(0, h * 0.72, w, h);
    c.fillStyle = '#f2e6c8';
    for (let k = 0; k < 9; k++) c.fillRect(((k * w * 0.16 - t * w * 0.42) % (w * 1.4) + w * 1.4) % (w * 1.4) - w * 0.1, h * 0.84, w * 0.08, h * 0.016);
    const y = h * 0.8 + Math.sin(t * 9) * h * 0.004;
    pair(c, w * 0.44, y - h * 0.07, h * 0.055);
    c.fillStyle = '#e2574a';
    c.beginPath();
    c.roundRect(w * 0.3, y - h * 0.1, w * 0.3, h * 0.11, h * 0.04);
    c.fill();
    for (const x of [0.36, 0.54]) disc(c, w * x, y + h * 0.01, h * 0.045, '#23262e');
  },
  // 눈 오는 마을의 편지
  '눈 오는 마을의 편지': (c, w, h, t) => {
    sky(c, w, h, '#1c2850', '#4a5a90', '#9fb0d8');
    disc(c, w * 0.22, h * 0.22, h * 0.08, '#fff3cf');
    for (let k = 0; k < 7; k++) {
      const x = w * (0.02 + k * 0.145);
      const tall = h * (0.24 + 0.07 * ((k * 3) % 4));
      c.fillStyle = ['#6a4a58', '#54608a', '#7a5a4a'][k % 3];
      c.fillRect(x, h * 0.8 - tall, w * 0.12, tall);
      c.fillStyle = '#eef4fb';
      c.beginPath();
      c.moveTo(x - w * 0.012, h * 0.8 - tall);
      c.lineTo(x + w * 0.06, h * 0.68 - tall);
      c.lineTo(x + w * 0.132, h * 0.8 - tall);
      c.fill();
      c.fillStyle = Math.sin(t * 0.7 + k * 2) > -0.6 ? '#ffd98a' : '#4a4a6a';
      c.fillRect(x + w * 0.035, h * 0.86 - tall, w * 0.05, h * 0.09);
    }
    c.fillStyle = '#eef4fb';
    c.fillRect(0, h * 0.8, w, h);
    pair(c, w * 0.5, h * 0.92, h * 0.07);
    c.save();
    c.translate(w * (0.5 + 0.24 * Math.sin(t * 0.8)), h * (0.36 + 0.06 * Math.sin(t * 1.7)));
    c.rotate(0.3 * Math.sin(t * 1.3));
    c.fillStyle = '#fff8ea';
    c.fillRect(-w * 0.035, -h * 0.03, w * 0.07, h * 0.06);
    disc(c, 0, 0, h * 0.012, '#e2574a');
    c.restore();
    c.fillStyle = '#ffffff';
    for (let k = 0; k < 90; k++) c.fillRect((k * 97 + Math.sin(t + k) * 14) % w, (k * 53 + t * h * (0.1 + (k % 5) * 0.03)) % h, 3, 3);
  },
  // 우주로 간 둘
  '우주로 간 둘': (c, w, h, t) => {
    sky(c, w, h, '#0a0d22', '#241a48', '#48285e');
    for (let k = 0; k < 110; k++) {
      const z = ((k * 0.137 + t * 0.12) % 1) ** 2;
      const a = k * 2.4;
      disc(c, w / 2 + Math.cos(a) * z * w * 0.7, h / 2 + Math.sin(a) * z * w * 0.7, 0.6 + z * 3, k % 5 ? '#ffffff' : '#ffd98a');
    }
    disc(c, w * 0.8, h * 0.3, h * 0.16, '#e0a070');
    c.strokeStyle = '#f2dcc0';
    c.lineWidth = h * 0.02;
    c.beginPath();
    c.ellipse(w * 0.8, h * 0.3, h * 0.28, h * 0.06, -0.3, 0, 7);
    c.stroke();
    const y = h * (0.62 + 0.04 * Math.sin(t * 1.2));
    c.fillStyle = '#dfe6f0';
    c.beginPath();
    c.ellipse(w * 0.42, y, h * 0.32, h * 0.13, -0.06, 0, 7);
    c.fill();
    pair(c, w * 0.42, y - h * 0.01, h * 0.05);
    c.fillStyle = '#dfe6f0';
    c.fillRect(w * 0.33, y - h * 0.02, w * 0.18, h * 0.08);
    for (let k = 0; k < 5; k++) disc(c, w * (0.36 + k * 0.03), y + h * 0.07, h * 0.012, ['#ff8a7a', '#ffd98a', '#8fe0c0'][(k + Math.floor(t * 3)) % 3]);
  },
  // 멀리 있는 음악회
  live: (c, w, h, t) => {
    sky(c, w, h, '#5a3a24', '#a8713f', '#5a2f26');
    for (let k = 0; k < 9; k++) {
      c.fillStyle = k % 2 ? '#d9ab4c' : '#c08a3c';
      c.fillRect(w * (0.03 + k * 0.118), h * 0.06, w * 0.03, h * 0.5);
    }
    for (let k = 0; k < 40; k++) disc(c, w * (0.04 + ((k * 0.31) % 0.94)), h * (0.6 + ((k * 7) % 5) * 0.012), h * 0.035, ['#e8607a', '#ffd3de', '#fff3d0', '#7fae6c'][k % 4]);
    for (let row = 0; row < 3; row++) for (let k = 0; k < 14 - row; k++) {
      const x = w * (0.1 + row * 0.03 + k * 0.062);
      const y = h * (0.94 - row * 0.1);
      const sway = Math.sin(t * 4.2 + row) * h * 0.012;
      c.fillStyle = '#1c1e26';
      c.fillRect(x - w * 0.016, y - h * 0.04, w * 0.032, h * 0.1);
      disc(c, x, y - h * 0.06, h * 0.024, '#e8c4a0');
      c.strokeStyle = '#f2dcc0';
      c.lineWidth = 2;
      c.beginPath();
      c.moveTo(x - w * 0.02 + sway, y - h * 0.05);
      c.lineTo(x + w * 0.022 + sway, y - h * 0.02);
      c.stroke();
    }
    c.fillStyle = '#1c1e26';
    c.fillRect(w * 0.485, h * 0.8, w * 0.03, h * 0.2);
    disc(c, w * 0.5, h * 0.78, h * 0.034, '#8a5a35');
    c.strokeStyle = '#ffffff';
    c.beginPath();
    c.moveTo(w * 0.515, h * 0.84);
    c.lineTo(w * (0.55 + 0.02 * Math.sin(t * 4.2)), h * (0.74 + 0.05 * Math.cos(t * 4.2)));
    c.stroke();
  },
};
const idle: Film = (c, w, h, t) => {
  sky(c, w, h, '#1b2140', '#2c3560');
  c.fillStyle = '#ffe2a8';
  c.font = `700 ${h * 0.1}px sans-serif`;
  c.textAlign = 'center';
  c.fillText('오늘의 상영', w / 2, h * 0.4);
  c.font = `500 ${h * 0.055}px sans-serif`;
  c.fillStyle = '#cfd8f4';
  c.fillText('새해 첫 영화를 골라 주세요', w / 2, h * 0.54);
  for (let k = 0; k < 5; k++) disc(c, w * (0.42 + k * 0.04), h * 0.7, h * 0.012, Math.floor(t * 2) % 5 === k ? '#ffd98a' : '#4a5688');
};

/** 작은 영화관: 둘만의 상영, 팝콘 섞기, 음악회 생중계, 포스터 속 주인공 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-cinema');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(...['cinema', 'corn', 'buckets'].map(part));
  const { sound } = area.stage;
  const { choose, mix, write, timing, rhythm } = games(sound);
  const { later, clear } = timeline(area);

  area.arrive = [3, 4.5, N];
  area.walk = [[-6.2, 6.2, -5.1, 5.7]];
  area.cage = [[-6.25, 6.25, -5.7, 5.75, 4.3]];
  for (const [x, z] of [[-3.4, 0.4], [0, 0.4], [3.4, 0.4], [-3.4, 2.7]]) area.box(x, z, 1.1, 0.42);
  area.box(-5.3, 3.7, 0.42, 0.55);
  area.box(-5.4, 5.35, 1.05, 0.35);
  area.box(-1.5, 3.8, 0.25, 0.5);
  area.box(4.9, 3.3, 0.06, 1.15);

  let film: Film = idle;
  let since = 0;
  let drawn = -1;
  const screen = area.canvas(8.6, 3.5, (c, w, h) => idle(c, w, h, 0), { glow: true, detail: 110 });
  area.put(screen.mesh, 0, 2.46, -5.88);
  area.onUpdate((dt) => {
    since += dt;
    const frame = Math.floor(since * (film === idle ? 2 : 12));
    if (frame === drawn || area.stage.world.area !== area) return;
    drawn = frame;
    screen.redraw((c, w, h) => film(c, w, h, since));
  });
  const play = (next: Film) => {
    film = next;
    since = 0;
    drawn = -1;
  };
  const buckets = part('buckets');
  buckets.visible = false;
  const places = [
    { at: [0.36, 0.46, 0.34] as const, heading: N, clip: 'sit' as const },
    { at: [-0.36, 0.46, 0.34] as const, heading: N, clip: 'sit' as const },
  ] as const;
  const sofa = { eye: [1.7, 1.55, -2.1], look: [-0.05, 0.95, 0.6] } as const;
  const behind = { eye: [0.35, 2.05, 4.1], look: [0, 1.85, -5.4], still: true } as const;
  const lightsOff = () => area.dim(0.55, 2.2);
  const end = () => {
    clear();
    play(idle);
    sound.play(null);
    area.dim(1);
    buckets.visible = false;
  };

  area.doing({
    id: 'cinema/film',
    label: '소파석에서 영화 보기',
    at: [0, 0, -0.7],
    reach: 1.8,
    places: [places[0], places[1]],
    view: sofa,
    line: '상영관을 통째로 빌렸어요. 관객은 우리 둘뿐이에요.',
    steps: [
      { label: '영화 고르기', game: choose('어떤 영화를 볼까요?', [{ name: '바닷길 드라이브', note: '해 뜨는 쪽으로 달려요', color: '#f2a27a' }, { name: '눈 오는 마을의 편지', note: '늦게 도착한 편지 한 통', color: '#9fb0d8' }, { name: '우주로 간 둘', note: '별 사이를 떠다녀요', color: '#8a6ac0' }]), line: (result) => `「${result}」 상영을 시작해요.`, wait: 3.6, view: behind, run: (result) => { lightsOff(); buckets.visible = true; later(1.2, () => { play(films[result] ?? films['바닷길 드라이브']); sound.play(result === '우주로 간 둘' ? 'waltz' : seasideRoad); }); } },
      { label: '팝콘 집다가 손 스치기', line: '둘 다 놀란 척, 웃음을 참아요.', item: 'popcorn', clip: 'reach', hearts: true, wait: 2.4, view: sofa },
      { label: '좋아하는 장면에서 멈춰 보기', game: timing({ title: '명장면 붙잡기', guide: '빛이 가장 밝을 때 눌러요.', button: '지금 이 장면', rounds: 3, pace: 1.5 }), line: (result) => `${result.split('/')[0]}장면을 마음에 담았어요.`, view: behind, sound: 'sparkle', wait: 2.4 },
      { label: '한 줄 감상 남기기', game: write('방금 본 영화는', '감상 남기기'), line: (result) => `“${result}” 별점은 다섯 개.`, clip: 'cheer', view: sofa },
    ],
    finish: '불이 켜지고도 한참 앉아 있었어요.',
    reset: end,
  });

  area.doing({
    id: 'cinema/live',
    label: '음악회 생중계 보기',
    at: [-3.4, 0, -0.7],
    reach: 1.7,
    places: [
      { at: [-3.04, 0.46, 0.34], heading: N, clip: 'sit' },
      { at: [-3.76, 0.46, 0.34], heading: N, clip: 'sit' },
    ],
    view: { eye: [-1.7, 1.55, -2.1], look: [-3.45, 0.95, 0.6] },
    line: '지구 반대편의 신년 음악회를 지금 이어 줘요.',
    steps: [
      { label: '생중계 연결하기', line: '꽃으로 꾸민 금빛 무대가 화면을 가득 채웠어요.', sound: 'tick', wait: 3.4, view: { eye: [-3.0, 1.95, 2.9], look: [-1.5, 1.8, -5.4], still: true }, run: () => { lightsOff(); later(1, () => { play(films.live); sound.play('waltz'); }); } },
      { label: '행진곡에 손뼉 치기', game: rhythm({ title: '화면 너머로 박수', guide: '모두가 함께 치는 박수예요.', lanes: 2, notes: Array.from({ length: 16 }, (_, k): [number, number, number] => [1.2 + k * 0.42, k % 4 === 3 ? 1 : 0, 330]) }), line: (result) => `${result.split('/')[0]}번이나 같이 쳤어요. 바다 건너와 박자가 맞았어요.`, clip: 'cheer', wait: 1.6, run: () => sound.applause() },
      { label: '새해 인사 따라 하기', line: '모두 일어나 새해 인사를 외쳐요. 우리도요!', clip: 'wave', hearts: true, sound: 'cheer', wait: 3, view: { eye: [-1.7, 1.55, -2.1], look: [-3.45, 0.95, 0.6] } },
    ],
    finish: '내년에는 저 객석에 앉아 보기로 했어요.',
    reset: end,
  });

  area.doing({
    id: 'cinema/popcorn',
    label: '팝콘 섞어 담기',
    at: [-4.1, 0, 3.7],
    reach: 1.7,
    places: [
      { at: [-4.4, 0, 3.35], heading: -Math.PI / 2 },
      { at: [-4.4, 0, 4.1], heading: -Math.PI / 2 },
    ],
    view: { eye: [-2.6, 1.95, 1.7], look: [-4.9, 1.15, 3.9] },
    line: '옥수수가 톡톡 튀는 소리가 들려요.',
    steps: [
      { label: '맛 두 가지 고르기', game: mix('팝콘 반반', '두 가지 맛을 골라요.', [{ name: '소금 버터', color: '#ffe39a' }, { name: '캐러멜', color: '#c98a4a' }, { name: '치즈', color: '#f0a83c' }, { name: '어니언', color: '#e6edc8' }, { name: '딸기 크림', color: '#f7b0c0' }], 2, '한 통에 담기'), line: (result) => `${result} 반반이에요.`, sound: 'pour', wait: 1.8 },
      { label: '통 흔들어 섞기', game: timing({ title: '골고루 섞기', guide: '통이 위로 올랐을 때 눌러요.', button: '흔들기', rounds: 3, pace: 1.1 }), line: '한 알도 안 흘렸어요. 거의요.', clip: 'push', sound: 'pour' },
      { label: '던져서 받아먹기', line: '세 번 만에 쏙 들어갔어요!', item: 'popcorn', clip: 'throw', hearts: true, wait: 2.2, view: { eye: [-2.4, 1.6, 4.6], look: [-4.5, 1.15, 3.7] } },
    ],
    finish: '영화가 시작하기 전에 반은 먹었어요.',
  });

  let title = '';
  const caption = area.canvas(1.9, 0.3, () => {}, { detail: 200 });
  area.put(caption.mesh, 4.87, 0.68, 3.3, -Math.PI / 2);
  const print = () => caption.redraw((c, w, h) => {
    c.fillStyle = '#fff3d8';
    c.fillRect(0, 0, w, h);
    c.fillStyle = '#8f2532';
    c.font = `800 ${h * (title.length > 9 ? 0.42 : 0.56)}px sans-serif`;
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText(title || '제목을 지어 주세요', w / 2, h * 0.54, w * 0.94);
  });
  print();
  area.doing({
    id: 'cinema/poster',
    label: '포스터 뒤에 서기',
    at: [5.6, 0, 3.3],
    reach: 1.7,
    places: [
      { at: [5.2, 0, 3.73], heading: -Math.PI / 2 },
      { at: [5.2, 0, 2.87], heading: -Math.PI / 2 },
    ],
    view: { eye: [1.9, 1.45, 3.2], look: [5.0, 1.12, 3.3] },
    line: '동그란 자리에 얼굴을 쏙 내밀었어요.',
    steps: [
      { label: '표정 정하기', game: choose('어떤 영화의 주인공일까요?', [{ name: '모험', note: '눈썹에 힘을 꽉' }, { name: '웃긴 이야기', note: '볼에 바람을 가득' }, { name: '사랑 이야기', note: '서로 흘끔흘끔' }]), line: (result) => `${result} 영화다운 표정이에요.` },
      { label: '제목 짓기', game: write('우리 영화의 제목', '포스터에 넣기'), line: (result) => `「${result}」 새해 대개봉!`, sound: 'ornament', wait: 1.8, run: (result) => { title = result; print(); } },
      { label: '한 장 찍기', line: '찰칵. 표 두 장도 덤으로 받았어요.', sound: 'click', clip: 'cheer', hearts: true, wait: 2 },
    ],
    finish: '포스터는 일주일 동안 걸어 둔대요.',
    reset: () => {
      title = '';
      print();
    },
  });
};
