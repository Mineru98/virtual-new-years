import type { Object3D } from 'three';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import type { Area } from '../area';

const N = Math.PI;
const S = 0;
const E = Math.PI / 2;
const W = -Math.PI / 2;

/** 우리 집: 떡국 끓이기, 새해 상, 세배, 카운트다운 방송, 짝 맞추기 놀이, 올해 계획 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-home');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(...['home', 'pot', 'broth', 'ricecakes', 'garnish', 'ladle', 'blanket', 'envelope'].map(part));
  const { choose, timing, pairs, write } = games(area.stage.sound);

  area.arrive = [-3.5, 3.1, N];
  area.walk = [[-5.8, 5.8, -4.3, 4.3]];
  area.cage = [[-5.75, 5.75, -4.25, 4.25, 3.05]];
  area.box(-4.15, -4.1, 1.8, 0.42);
  area.box(-1.98, -4.12, 0.42, 0.42);
  area.box(-3.6, -0.7, 0.78, 0.5);
  area.box(-5.7, 1.9, 0.2, 1.4);
  area.box(2.2, 1.55, 0.6, 1.25);
  area.box(3.72, 1.55, 0.32, 0.5);
  area.box(5.7, 1.55, 0.3, 1.3);
  area.post(5.55, 3.75, 0.35);
  area.post(1.75, 3.2, 0.17);
  area.post(0.5, -2.4, 0.56);
  area.box(0, -4.27, 1.2, 0.25);
  area.box(4.4, -4.05, 1.02, 0.4);
  area.post(4, -3.2, 0.2);
  area.post(4.8, -3.2, 0.2);

  // 부엌
  const steam = area.steam([[-3.45, 1.1, -4.1, 0.2]]);
  const broth = part('broth');
  const cakes = part('ricecakes');
  const garnish = part('garnish');
  const ladle = part('ladle');
  const clear = () => {
    for (const thing of [steam, broth, cakes, garnish, ladle]) thing.visible = false;
  };
  clear();
  area.doing({
    id: 'home/cook',
    label: '떡국 끓이기',
    at: [-3.45, 0, -3.3],
    places: [
      { at: [-3.1, 0, -3.42], heading: N },
      { at: [-3.85, 0, -3.42], heading: N },
    ],
    view: { eye: [-1.5, 1.95, -2.3], look: [-3.5, 1.05, -3.85] },
    line: '냄비를 올렸어요. 육수부터 부어요.',
    steps: [
      { label: '사골 육수 붓기', line: '뽀얀 국물이 끓기 시작했어요.', clip: 'reach', sound: 'pour', wait: 2.2, view: { eye: [-2.75, 1.75, -3.35], look: [-3.5, 1.02, -4.12] }, run: () => (broth.visible = steam.visible = true) },
      { label: '떡 넣기', line: '떡국 떡은 해처럼 동그랗게 썰어요.', clip: 'reach', sound: 'pour', wait: 1.8, run: () => (cakes.visible = ladle.visible = true) },
      { label: '불 맞추기', game: timing({ title: '불 맞추기', guide: '떡이 퍼지지 않게, 불이 알맞을 때 눌러요.', button: '지금!', rounds: 3 }), line: (result) => (result.startsWith('3') ? '떡이 딱 알맞게 익었어요.' : '조금 퍼졌지만 그래도 맛있어요.'), sound: 'sizzle' },
      { label: '고명 고르기', game: choose('어떤 고명을 올릴까요?', [{ name: '달걀지단', color: '#e9b93f' }, { name: '김 가루', color: '#2d2a28' }, { name: '만두 두 개', color: '#f7efe0' }, { name: '굴 한 줌', color: '#c9c4b8' }]), line: (result) => `${josa(result, '을/를')} 올렸어요.`, hearts: true, run: () => (garnish.visible = true) },
      { label: '간 보기', line: '서로 한 숟갈씩 떠먹였어요. 이만하면 됐어요.', clip: 'reach', item: 'bowl', hearts: true, wait: 2, view: { eye: [-1.5, 1.95, -2.3], look: [-3.5, 1.05, -3.85] } },
    ],
    finish: '떡국이 완성됐어요. 상에 앉아 함께 먹어요.',
    update: (_dt, step, since) => {
      ladle.rotation.y = step >= 2 && step < 5 ? since * 2.2 : 0;
      cakes.rotation.y = ladle.rotation.y * 0.25;
    },
    reset: clear,
  });

  // 새해 상
  area.steam([[-3.95, 0.45, -0.5, 0.14], [-3.25, 0.45, -0.5, 0.14]]);
  area.doing({
    id: 'home/table',
    label: '새해 상 앞에 앉기',
    at: [-3.6, 0, 0.5],
    places: [
      { at: [-3.25, 0.13, 0.1], heading: N, clip: 'sit' },
      { at: [-3.95, 0.13, 0.1], heading: N, clip: 'sit' },
    ],
    view: { eye: [-1.7, 1.55, -1.9], look: [-3.65, 0.6, -0.25] },
    line: '떡국과 전, 나물이 차려져 있어요.',
    steps: [
      { label: '떡국 한 숟갈', line: '뜨끈한 국물이 몸을 녹여요.', item: 'bowl', clip: 'reach', sound: 'tick' },
      { label: '서로 먹여 주기', line: '한 입씩 바꿔 먹었어요.', clip: 'reach', hearts: true },
      { label: '한 살 더 먹기', line: '한 그릇을 다 비웠어요. 이제 정말 새해예요.', clip: 'cheer', sound: 'sparkle', item: 'none', wait: 1.8 },
    ],
    finish: '배가 든든해졌어요.',
  });

  // 세배
  const envelope = part('envelope');
  envelope.visible = false;
  area.doing({
    id: 'home/bow',
    label: '맞절하고 덕담 나누기',
    at: [-4.1, 0, 1.85],
    places: [
      { at: [-4.3, 0.03, 2.75], heading: N },
      { at: [-4.3, 0.03, 0.95], heading: S },
    ],
    view: { eye: [-1.3, 1.75, 2.1], look: [-4.4, 0.75, 1.85] },
    line: '병풍 앞에 마주 섰어요.',
    steps: [
      { label: '맞절하기', line: '새해 복 많이 받으세요.', clip: 'bow', wait: 3 },
      { label: '덕담 건네기', game: write('올해의 덕담', '덕담 건네기'), line: (result) => `“${result}”`, hearts: true, wait: 2.6 },
      { label: '세뱃돈 봉투 놓기', line: '봉투에는 소원 들어주기 쿠폰이 들어 있어요.', clip: 'reach', sound: 'ornament', wait: 2, run: () => (envelope.visible = true) },
    ],
    finish: '서로에게 첫 세배를 했어요.',
    reset: () => (envelope.visible = false),
  });

  // TV
  const blanket = part('blanket');
  blanket.visible = false;
  let channel = '';
  let since = 0;
  const screen = area.canvas(1.7, 0.94, (context, w, h) => {
    context.fillStyle = '#0d1018';
    context.fillRect(0, 0, w, h);
  }, { glow: true, detail: 220 });
  area.put(screen.mesh, 5.822, 1.13, 1.55, W);
  const count = 10;
  let shown = '';
  const paint = () => {
    const left = Math.ceil(count - since);
    const key = channel === '카운트다운 방송' ? `${left > 0 ? left : Math.floor(since * 8)}` : `${Math.floor(since * 5)}`;
    if (key === shown) return;
    shown = key;
    screen.redraw((context, w, h) => {
      const sky = context.createLinearGradient(0, 0, 0, h);
      if (channel === '카운트다운 방송') {
        sky.addColorStop(0, '#0b1230');
        sky.addColorStop(1, '#46305c');
        context.fillStyle = sky;
        context.fillRect(0, 0, w, h);
        if (left <= 0) {
          for (let k = 0; k < 5; k++) {
            const age = (since * 0.6 + k * 0.23) % 1;
            context.strokeStyle = ['#ffd58a', '#ff8f7a', '#9fd0ff', '#ffe9c0', '#f3a4c8'][k];
            context.globalAlpha = 1 - age;
            context.lineWidth = 3;
            for (let i = 0; i < 14; i++) {
              const a = (i / 14) * Math.PI * 2;
              const r = age * h * 0.42;
              const x = w * (0.16 + k * 0.17) + Math.cos(a) * r;
              const y = h * (0.3 + (k % 2) * 0.16) + Math.sin(a) * r;
              context.beginPath();
              context.moveTo(x, y);
              context.lineTo(x + Math.cos(a) * 9, y + Math.sin(a) * 9);
              context.stroke();
            }
          }
          context.globalAlpha = 1;
        }
        context.fillStyle = '#1a1631';
        for (let i = 0; i < 12; i++) context.fillRect((i * w) / 12, h * (0.72 - ((i * 7) % 5) * 0.03), w / 13, h);
        context.fillStyle = '#fff4dd';
        context.textAlign = 'center';
        context.font = `${h * (left > 0 ? 0.5 : 0.2)}px 'Gowun Batang', serif`;
        context.fillText(left > 0 ? String(left) : '새해 복 많이 받으세요', w / 2, h * (left > 0 ? 0.62 : 0.6));
        return;
      }
      const rise = Math.min(1, since / 14);
      const film = channel === '새해 특선 영화';
      sky.addColorStop(0, film ? '#2b3b5e' : '#6f93c4');
      sky.addColorStop(0.62, film ? '#c98a72' : '#ffb27a');
      sky.addColorStop(0.63, '#3c5f80');
      sky.addColorStop(1, '#27435f');
      context.fillStyle = sky;
      context.fillRect(0, 0, w, h);
      context.fillStyle = '#ffdf9e';
      context.beginPath();
      context.arc(w * 0.62, h * (0.72 - rise * 0.34), h * 0.11, 0, 7);
      context.fill();
      context.fillStyle = '#3c5f80';
      context.fillRect(0, h * 0.63, w, h * 0.37);
      context.fillStyle = 'rgba(255, 214, 150, 0.6)';
      for (let i = 0; i < 9; i++) context.fillRect(w * 0.62 - (10 + ((i * 13 + since * 9) % 24)), h * (0.66 + i * 0.035), 20 + ((i * 17) % 26), 3);
      if (!film) return;
      context.fillStyle = '#1b1a26';
      for (const [x, s] of [[0.3, 1], [0.37, 0.92]] as const) {
        context.beginPath();
        context.arc(w * x, h * 0.55, h * 0.055 * s, 0, 7);
        context.fill();
        context.fillRect(w * x - h * 0.04, h * 0.6, h * 0.08, h * 0.24);
      }
      context.fillRect(0, 0, w, h * 0.09);
      context.fillRect(0, h * 0.91, w, h * 0.09);
    });
  };
  area.doing({
    id: 'home/tv',
    label: '소파에 앉아 방송 보기',
    at: [3.0, 0, 0.1],
    reach: 2.2,
    places: [
      { at: [2.5, 0.48, 1.93], heading: E, clip: 'sit' },
      { at: [2.5, 0.48, 1.17], heading: E, clip: 'sit' },
    ],
    view: { eye: [0.55, 1.7, 0.75], look: [5.2, 0.85, 1.6] },
    line: '소파에 나란히 앉았어요.',
    steps: [
      { label: '이불 덮기', line: '이불 하나를 같이 덮으니 따뜻해요.', sound: 'whoosh', hearts: true, run: () => (blanket.visible = true) },
      {
        label: '무엇을 볼까요?',
        game: choose('무엇을 볼까요?', [{ name: '카운트다운 방송', note: '열까지 거꾸로 세요' }, { name: '해돋이 생중계', note: '바다 위로 해가 떠요' }, { name: '새해 특선 영화', note: '두 사람이 바다를 걸어요' }]),
        line: (result) => `${josa(result, '을/를')} 틀었어요.`,
        sound: 'click',
        wait: 11,
        view: { eye: [3.35, 1.3, 2.75], look: [5.7, 1.02, 1.4] },
        run: (result) => {
          channel = result;
          since = 0;
          shown = '';
          area.dim(0.35);
        },
      },
      { label: '귤 까먹기', line: '새콤한 귤을 반씩 나눠 먹었어요.', clip: 'reach', hearts: true, view: { eye: [4.9, 1.35, 2.6], look: [2.6, 0.8, 1.5] } },
    ],
    finish: '이불 속에서 보는 방송이 제일 재미있어요.',
    update: (dt) => {
      if (!channel) return;
      const before = Math.ceil(count - since);
      since += dt;
      const left = Math.ceil(count - since);
      if (channel === '카운트다운 방송' && before !== left && before > 0) {
        if (left > 0) area.stage.sound.tick(left < 4 ? 1.5 : 1.1);
        else area.stage.sound.applause();
      }
      paint();
    },
    reset: () => {
      channel = '';
      shown = '';
      blanket.visible = false;
      area.dim(1);
      screen.redraw((context, w, h) => {
        context.fillStyle = '#0d1018';
        context.fillRect(0, 0, w, h);
      });
    },
  });

  // 짝 맞추기 놀이
  area.doing({
    id: 'home/game',
    label: '짝 맞추기 놀이 하기',
    at: [0.5, 0, -1.55],
    places: [
      { at: [1.4, 0.14, -2.4], heading: W, clip: 'sit' },
      { at: [-0.4, 0.14, -2.4], heading: E, clip: 'sit' },
    ],
    view: { eye: [0.5, 1.95, 0.35], look: [0.5, 0.5, -2.5] },
    line: '카드를 섞어서 엎어 두었어요.',
    steps: [
      { label: '카드 뒤집기', game: pairs({ title: '새해 짝 맞추기', guide: '같은 그림을 두 장씩 찾아요.', faces: [{ name: '해돋이', color: '#f6b27a' }, { name: '떡국', color: '#efe2bd' }, { name: '복주머니', color: '#e08a7e' }, { name: '양', color: '#dfe6e2' }, { name: '연', color: '#9fc0d6' }, { name: '윷', color: '#c9a27a' }] }), line: (result) => `${result}번 만에 여섯 쌍을 다 찾았어요.`, sound: 'sparkle' },
      { label: '벌칙 정하기', game: choose('진 사람의 벌칙은?', [{ name: '어깨 주물러 주기' }, { name: '설거지하기' }, { name: '노래 한 곡' }, { name: '볼에 뽀뽀' }]), line: (result) => `오늘의 벌칙은 ‘${result}’예요.`, hearts: true },
      { label: '한 판 끝내기', line: '깔깔 웃다 보니 밤이 깊었어요.', clip: 'cheer' },
    ],
    finish: '다음 판은 내일 또 해요.',
  });

  // 올해 계획
  const notes: string[] = [];
  const board = area.canvas(1.74, 0.94, () => {}, { clear: true, detail: 260 });
  area.put(board.mesh, 4.4, 1.7, -4.424, S);
  const pin = () =>
    board.redraw((context, w, h) => {
      ['#fdf0b8', '#f9cdb8', '#cfe3d4', '#cfdcf0', '#f3d3e0', '#f7e2c2'].slice(0, Math.max(3, notes.length)).forEach((color, i) => {
        const x = w * (0.06 + (i % 3) * 0.32);
        const y = h * (notes.length > 3 ? 0.06 + Math.floor(i / 3) * 0.48 : 0.24);
        context.fillStyle = 'rgba(60, 30, 10, 0.25)';
        context.fillRect(x + 4, y + 5, w * 0.27, h * 0.42);
        context.fillStyle = color;
        context.fillRect(x, y, w * 0.27, h * 0.42);
        context.fillStyle = '#3a2c22';
        context.textAlign = 'center';
        const text = notes[i] ?? '';
        context.font = `${h * 0.095}px 'Nanum Pen Script', cursive`;
        for (let k = 0; k * 7 < text.length; k++) context.fillText(text.slice(k * 7, k * 7 + 7), x + w * 0.135, y + h * (0.14 + k * 0.1));
      });
    });
  pin();
  const plan = (label: string, title: string) => ({
    label,
    game: write(title, '붙이기'),
    line: (result: string) => `‘${result}’, 벽에 붙였어요.`,
    sound: 'click' as const,
    run: (result: string) => {
      notes.push(result);
      if (notes.length > 6) notes.shift();
      pin();
    },
  });
  area.doing({
    id: 'home/plan',
    label: '올해 할 일 적기',
    at: [4.4, 0, -2.75],
    places: [
      { at: [4.8, 0.44, -3.2], heading: N, clip: 'sit' },
      { at: [4.0, 0.44, -3.2], heading: N, clip: 'sit' },
    ],
    view: { eye: [3.1, 1.75, -1.75], look: [4.45, 1.2, -4.2] },
    line: '새 다이어리를 폈어요. 올해 둘이 하고 싶은 일을 적어요.',
    steps: [plan('가고 싶은 곳 적기', '올해 함께 가고 싶은 곳'), plan('해 보고 싶은 일 적기', '올해 함께 해 보고 싶은 일'), plan('약속 하나 적기', '올해 꼭 지킬 약속'), { label: '손가락 걸기', line: '연말에 다시 펼쳐 보기로 했어요.', clip: 'reach', hearts: true, sound: 'sparkle' }],
    finish: '올해의 계획이 벽에 붙었어요.',
  });

  // 창가
  area.bench({ id: 'home-window', label: '창가에 앉아 바다 보기', seats: [[0.35, 3.5], [-0.35, 3.5]], y: 0.42, heading: S, distance: 3.2 });
  area.box(0, 3.4, 0.7, 0.2);
};
