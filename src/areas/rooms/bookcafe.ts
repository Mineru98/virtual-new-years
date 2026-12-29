import type { Object3D } from 'three';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import type { Area } from '../area';
import { timeline } from '../decor';

const N = Math.PI;
const E = Math.PI / 2;
const PEN = "'Nanum Pen Script', cursive";

type Pen = CanvasRenderingContext2D;
const words = (c: Pen, text: string, x: number, y: number, size: number, most: number, color = '#4a3a30'): void => {
  c.fillStyle = color;
  c.textBaseline = 'middle';
  let px = size;
  do c.font = `${px}px ${PEN}`; while (c.measureText(text).width > most && (px -= 1) > 8);
  c.fillText(text, x, y);
};

/** 한옥 서점 카페: 둘의 연간 회의, 책 골라 주기, 커피와 케이크, 연하장, 토정비결 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-bookcafe');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(...['bookcafe', 'coffee', 'gift'].map(part));
  const { sound } = area.stage;
  const { choose, mix, timing, draw, write, scratch, trace } = games(sound);
  const { later, clear } = timeline(area);

  area.arrive = [0.1, 3.7, N];
  area.walk = [[-6.3, 6.5, -4.4, 4.7]];
  area.cage = [[-6.6, 6.6, -4.8, 4.8, 3.2]];
  area.box(-1.7, -0.6, 1.25, 0.6);
  area.box(4.4, -3.5, 1.75, 0.5);
  area.box(5.7, 1.4, 0.45, 1.05);
  area.box(-4.6, 3.1, 2.0, 1.5);
  area.box(1.7, 1.2, 0.9, 0.45);
  for (const [x, z, r] of [[-2.15, 0.4, 0.24], [-1.25, 0.4, 0.24], [3.7, -2.65, 0.2], [4.4, -2.65, 0.2], [4.9, 0.98, 0.2], [4.9, 1.82, 0.2], [6.2, -1.2, 0.3], [2.4, 4.5, 0.3]]) area.post(x, z, r);

  // 다이어리
  const pages = [-2.15, -1.25].map((x) => {
    const page = area.canvas(0.35, 0.235, () => {}, { detail: 900, glow: true });
    page.mesh.rotation.order = 'YXZ';
    area.put(page.mesh, x, 0.762, -0.3).rotation.x = -E;
    return page;
  });
  const note = { best: '', plans: [] as string[], ring: false };
  const jot = () => pages.forEach((page) => page.redraw((c, w, h) => {
    c.fillStyle = '#efe2c8';
    c.fillRect(0, 0, w, h);
    c.strokeStyle = '#e2d6bf';
    c.lineWidth = 1;
    for (let k = 1; k < 7; k++) c.strokeRect(-2, (h * k) / 7, w + 4, 0.5);
    c.textAlign = 'left';
    words(c, '작년에 좋았던 날', w * 0.03, h * 0.12, h * 0.12, w * 0.42, '#b5654f');
    if (note.best) words(c, note.best, w * 0.03, h * 0.32, h * 0.14, w * 0.42);
    note.plans.forEach((plan, k) => words(c, `□ ${plan}`, w * 0.03, h * (0.54 + k * 0.15), h * 0.12, w * 0.42));
    c.fillStyle = '#c9b99a';
    c.fillRect(w * 0.498, 0, 2, h);
    words(c, '1월', w * 0.54, h * 0.12, h * 0.14, w * 0.3, '#b5654f');
    c.textAlign = 'center';
    for (let day = 1; day <= 31; day++) {
      const cell = day + 4;
      const x = w * (0.565 + (cell % 7) * 0.064);
      const y = h * (0.28 + Math.floor(cell / 7) * 0.13);
      words(c, String(day), x, y, h * 0.1, w * 0.06, cell % 7 ? '#5a4a40' : '#d8502f');
      if (day !== 9 || !note.ring) continue;
      c.strokeStyle = '#e2475a';
      c.lineWidth = h * 0.018;
      c.beginPath();
      c.ellipse(x, y, w * 0.032, h * 0.07, 0.2, 0, 6.6);
      c.stroke();
    }
  }));
  jot();
  void document.fonts?.load(`20px ${PEN}`).then(jot, () => {});
  const table = { eye: [-1.0, 1.75, -2.6], look: [-1.75, 0.95, -0.1] } as const;
  const over = { eye: [-0.95, 1.4, 0.05], look: [-1.3, 0.75, -0.34], still: true } as const;
  area.doing({
    id: 'bookcafe/diary',
    label: '둘의 연간 회의 열기',
    at: [-1.7, 0, 1.2],
    reach: 1.7,
    places: [
      { at: [-1.25, 0.46, 0.35], heading: N, clip: 'sit' },
      { at: [-2.15, 0.46, 0.35], heading: N, clip: 'sit' },
    ],
    view: table,
    line: '같은 다이어리를 한 권씩. 첫 장은 함께 쓰기로 했어요.',
    steps: [
      { label: '작년에 좋았던 날 적기', game: write('작년에 가장 좋았던 하루는?', '첫 장에 적기'), line: (result) => `“${result}” 둘이 같은 날을 떠올렸어요.`, clip: 'reach', wait: 2.6, view: over, run: (result) => { note.best = result; jot(); } },
      { label: '올해 할 일 셋 정하기', game: mix('올해 함께 할 일', '꼭 하고 싶은 세 가지를 골라요.', [{ name: '한라산 오르기', color: '#8fc9b4' }, { name: '김장 담그기', color: '#e2574a' }, { name: '악기 하나 배우기', color: '#f0c040' }, { name: '5km 함께 달리기', color: '#7fb8d8' }, { name: '기차로 여행하기', color: '#a89af0' }, { name: '매달 책 한 권', color: '#c98a5a' }], 3, '적어 넣기'), line: '셋 다 이루면 연말에 큰 상을 주기로 했어요.', clip: 'reach', wait: 3, view: over, run: (result) => { note.plans = result.split(', ').slice(0, 3); jot(); } },
      { label: '첫 데이트 날에 동그라미', game: trace('첫 데이트 날', '달력에 동그라미를 그려요.', '정했어요', (t) => [0.5 + Math.cos(t * 6.283 - 1.6) * 0.34, 0.5 + Math.sin(t * 6.283 - 1.6) * 0.3], '#e2475a'), line: '빨간 동그라미 하나. 벌써 기다려져요.', sound: 'ornament', wait: 2.6, view: over, run: () => { note.ring = true; jot(); } },
      { label: '새끼손가락 걸기', line: '회의 끝! 의견 충돌 없음, 간식은 케이크로 결정.', clip: 'reach', hearts: true, sound: 'cheer', wait: 2.4 },
    ],
    finish: '다음 회의는 내년 오늘, 같은 자리예요.',
    reset: () => {
      Object.assign(note, { best: '', plans: [], ring: false });
      jot();
    },
  });

  // 책 선물
  const gift = part('gift');
  gift.visible = false;
  const books: Record<string, [string, string]> = {
    '겨울 바다의 지도': ['#3f7f9a', '“길을 잃어도 괜찮아. 파도는 늘 돌아오니까.”'],
    '둘이 먹는 부엌': ['#d8843a', '“국은 넉넉히 끓일 것. 한 사람은 늘 늦으니까.”'],
    '별을 세는 법': ['#4a4a8a', '“하나부터 세지 말고, 좋아하는 것부터 세렴.”'],
    '느린 산책': ['#5f8f5a', '“걸음을 맞추는 데는 연습이 필요하다.”'],
  };
  let title = '느린 산책';
  const cover = area.canvas(0.3, 0.42, () => {}, { detail: 420, glow: true });
  cover.mesh.visible = false;
  area.put(cover.mesh, -3.4, 1.42, -3.72);
  area.doing({
    id: 'bookcafe/gift',
    label: '서로 책 골라 주기',
    at: [-3.4, 0, -3.4],
    reach: 1.6,
    places: [
      { at: [-3.0, 0, -3.95], heading: 0.3 },
      { at: [-3.8, 0, -3.95], heading: -0.3 },
    ],
    view: { eye: [-3.0, 1.6, -1.6], look: [-3.4, 1.25, -4.2] },
    line: '상대에게 어울리는 한 권을 찾기로 했어요. 시간은 십 분.',
    steps: [
      { label: '한 권 골라 주기', game: choose('어떤 책이 어울릴까요?', Object.entries(books).map(([name, [color]]) => ({ name, color }))), line: (result) => `「${josa(result, '을/를').replace(/(을|를)$/, '」$1')} 뽑아 들었어요.`, clip: 'reach', item: 'book', wait: 2.2, run: (result) => {
        title = result in books ? result : '느린 산책';
        cover.mesh.visible = true;
        cover.redraw((c, w, h) => {
          c.fillStyle = books[title][0];
          c.fillRect(0, 0, w, h);
          c.strokeStyle = '#fdf3dc';
          c.lineWidth = w * 0.015;
          c.strokeRect(w * 0.08, h * 0.06, w * 0.84, h * 0.88);
          c.beginPath();
          c.arc(w / 2, h * 0.62, w * 0.2, 0, 7);
          c.stroke();
          c.beginPath();
          c.arc(w / 2, h * 0.72, w * 0.2, Math.PI * 1.1, Math.PI * 1.9);
          c.stroke();
          c.textAlign = 'center';
          words(c, title, w / 2, h * 0.24, w * 0.2, w * 0.76, '#fdf3dc');
        });
      } },
      { label: '첫 문장 읽어 주기', line: () => books[title][1], clip: 'reach', wait: 3.4, sound: 'tick' },
      { label: '앞장에 한마디 적기', game: write('책 앞장에 적을 말', '포장하기'), line: '갈색 종이에 빨간 끈. 책갈피는 네 잎 클로버예요.', sound: 'ornament', hearts: true, wait: 3, view: { eye: [-1.15, 1.35, -1.5], look: [-1.7, 0.78, -0.62], still: true }, run: () => { cover.mesh.visible = false; gift.visible = true; } },
    ],
    finish: '다 읽으면 바꿔 읽기로 해요.',
    reset: () => {
      cover.mesh.visible = false;
      gift.visible = false;
    },
  });

  // 커피
  const coffee = part('coffee');
  coffee.visible = false;
  const steam = area.steam([[4.0, 1.25, -3.42, 0.35], [3.65, 1.05, -3.25, 0.25]]);
  steam.visible = false;
  area.doing({
    id: 'bookcafe/coffee',
    label: '커피 내려 케이크와 먹기',
    at: [4.05, 0, -2.0],
    reach: 1.6,
    places: [
      { at: [4.4, 0.62, -2.65], heading: N, clip: 'sit' },
      { at: [3.7, 0.62, -2.65], heading: N, clip: 'sit' },
    ],
    view: { eye: [2.4, 1.75, -4.1], look: [4.2, 1.15, -2.8] },
    line: '갓 볶은 콩 냄새에 코부터 녹아요.',
    steps: [
      { label: '원두 고르기', game: choose('어떤 맛으로 내릴까요?', [{ name: '꽃 향', note: '가볍고 산뜻해요', color: '#f2b8c6' }, { name: '구운 견과', note: '고소하고 부드러워요', color: '#c98a5a' }, { name: '까만 초콜릿', note: '진하고 묵직해요', color: '#4a2a1e' }]), line: (result) => `${josa(result, '으로/로')} 정하고 드르륵 갈았어요.`, sound: 'clack', clip: 'reach', wait: 1.6 },
      { label: '물 천천히 붓기', game: timing({ title: '물 붓기', guide: '거품이 봉긋해지는 순간에 부어요.', button: '붓기', rounds: 3, pace: 1.7 }), line: '가운데부터 달팽이처럼. 봉긋 부풀어 올라요.', sound: 'pour', clip: 'reach', wait: 3.4, view: { eye: [3.1, 1.6, -2.75], look: [3.95, 1.05, -3.45], still: true }, run: () => { steam.visible = true; later(1.2, () => { coffee.visible = true; }); } },
      { label: '딸기 케이크 자르기', game: choose('딸기는 누가 먹을까요?', [{ name: '네가 먹어' }, { name: '내가 먹을래' }, { name: '반씩 베어 먹자' }]), line: (result) => (result === '내가 먹을래' ? '그 솔직함에 졌다며 접시를 밀어 줬어요.' : '서로 양보하다가 결국 나눠 먹었어요.'), clip: 'reach', item: 'strawberry', wait: 2 },
      { label: '한 모금 하기', line: '“올해 첫 커피네.” 창밖은 추운데 두 손이 따뜻해요.', item: 'cup', clip: 'reach', hearts: true, wait: 2.6 },
    ],
    finish: '두 잔을 비우는 동안 해가 조금 움직였어요.',
    reset: () => {
      coffee.visible = false;
      steam.visible = false;
      clear();
    },
  });

  // 연하장
  let picture: HTMLImageElement | null = null;
  let greeting = '';
  let border = '#e2574a';
  const cards = [0.98, 1.82].map((z) => {
    const card = area.canvas(0.42, 0.3, () => {}, { detail: 700, glow: true });
    card.mesh.rotation.order = 'YXZ';
    area.put(card.mesh, 5.6, 0.752, z, -E).rotation.x = -E;
    return card;
  });
  const sheep = (c: Pen, x: number, y: number, r: number) => {
    c.fillStyle = '#4a4038';
    for (const leg of [-0.45, -0.15, 0.2, 0.5]) c.fillRect(x + leg * r - r * 0.06, y + r * 0.4, r * 0.12, r * 0.6);
    c.fillStyle = '#ffffff';
    c.strokeStyle = '#8a7a6a';
    c.lineWidth = r * 0.05;
    c.beginPath();
    for (let k = 0; k <= 40; k++) {
      const a = (k / 40) * Math.PI * 2;
      const q = r * (0.72 + 0.07 * Math.abs(Math.sin(a * 5)));
      c.lineTo(x + Math.cos(a) * q * 1.15, y + Math.sin(a) * q * 0.85);
    }
    c.fill();
    c.stroke();
    c.fillStyle = '#5a4a40';
    c.beginPath();
    c.ellipse(x + r * 0.85, y - r * 0.2, r * 0.26, r * 0.34, 0.2, 0, 7);
    c.fill();
  };
  const paint = () => cards.forEach((card) => card.redraw((c, w, h) => {
    c.fillStyle = '#efe2c8';
    c.fillRect(0, 0, w, h);
    c.strokeStyle = border;
    c.lineWidth = h * 0.05;
    c.strokeRect(h * 0.05, h * 0.05, w - h * 0.1, h * 0.9);
    if (picture) c.drawImage(picture, w * 0.12, h * 0.12, w * 0.4, (w * 0.4 * picture.height) / picture.width);
    else sheep(c, w * 0.3, h * 0.46, h * 0.24);
    c.textAlign = 'center';
    words(c, '양의 해', w * 0.75, h * 0.3, h * 0.17, w * 0.36, border);
    words(c, greeting, w * 0.5, h * 0.82, h * 0.15, w * 0.8);
  }));
  paint();
  const desk = { eye: [5.12, 1.5, 1.36], look: [5.66, 0.74, 1.04], still: true } as const;
  area.doing({
    id: 'bookcafe/card',
    label: '양띠 연하장 쓰기',
    at: [4.1, 0, 1.4],
    reach: 1.6,
    places: [
      { at: [4.9, 0.47, 1.82], heading: E, clip: 'sit' },
      { at: [4.9, 0.47, 0.98], heading: E, clip: 'sit' },
    ],
    view: { eye: [6.2, 1.6, -0.35], look: [5.0, 1.0, 1.6] },
    line: '빳빳한 종이 냄새. 먹을 갈고 붓을 들었어요.',
    steps: [
      { label: '양 그리기', game: draw({ title: '올해의 양', guide: '보송보송하게 그려 봐요.', button: '연하장에 넣기', colors: ['#2a2726', '#c8574a', '#e0a458', '#5f8f6a', '#4f86a0'], sketch: (c: Pen, w: number, h: number) => { c.globalAlpha = 0.25; sheep(c, w * 0.45, h * 0.52, Math.min(w, h) * 0.34); c.globalAlpha = 1; } }), line: '구름인지 양인지 물어봐서 살짝 삐졌어요.', wait: 2.6, view: desk, run: (result) => {
        picture = null;
        paint();
        if (!result.startsWith('data:image/')) return;
        const image = new Image();
        image.onload = () => { picture = image; paint(); };
        image.src = result;
      } },
      { label: '테두리 색 고르기', game: choose('어떤 색으로 두를까요?', [{ name: '동백 빨강', color: '#c8302f' }, { name: '솔잎 초록', color: '#3f7a5a' }, { name: '금빛', color: '#c9952a' }]), line: '붓끝으로 한 바퀴 둘렀어요.', wait: 2, view: desk, run: (result) => { border = ({ '솔잎 초록': '#3f7a5a', '금빛': '#c9952a' } as Record<string, string>)[result] ?? '#c8302f'; paint(); } },
      { label: '한마디 적기', game: write('새해 인사 한마디', '적어 넣기'), line: (result) => `“${result}” 먹이 마를 때까지 후후 불어요.`, clip: 'reach', wait: 3, view: desk, run: (result) => { greeting = result; paint(); } },
      { label: '서로에게 건네기', line: '우표는 필요 없어요. 바로 옆이니까요.', clip: 'reach', hearts: true, sound: 'ornament', wait: 2.4 },
    ],
    finish: '냉장고에 나란히 붙여 두기로 해요.',
    reset: () => {
      picture = null;
      greeting = '';
      border = '#e2574a';
      paint();
    },
  });

  // 토정비결
  const slip = area.canvas(0.34, 0.24, () => {}, { detail: 640, glow: true });
  slip.mesh.rotation.order = 'YXZ';
  area.put(slip.mesh, -4.6, 0.556, 3.05).rotation.x = -E;
  const luck = (text: string) => slip.redraw((c, w, h) => {
    c.fillStyle = '#dcc798';
    c.fillRect(0, 0, w, h);
    c.strokeStyle = '#a8402f';
    c.lineWidth = h * 0.02;
    c.strokeRect(w * 0.04, h * 0.05, w * 0.92, h * 0.9);
    c.textAlign = 'center';
    words(c, '올해의 운세', w / 2, h * 0.28, h * 0.2, w * 0.8, '#a8402f');
    words(c, text, w / 2, h * 0.64, h * 0.2, w * 0.84);
  });
  luck('');
  const fates: Record<string, string> = {
    '마른 나무에 꽃이 피는 해': '오래 기다린 소식이 봄에 온대요. 문 앞을 자주 볼 것!',
    '배가 바람을 만나는 해': '미뤄 둔 여행을 떠나래요. 옆 사람 짐까지 챙겨서요.',
    '작은 샘이 강이 되는 해': '조금씩 모은 것이 커진대요. 동전도, 마음도.',
    '달빛 아래 벗을 만나는 해': '귀인이 나타난대요. 그런데 이미 옆에 앉아 있네요.',
  };
  area.doing({
    id: 'bookcafe/fortune',
    label: '토정비결 바꿔 읽기',
    at: [-2.2, 0, 3.1],
    reach: 1.8,
    places: [
      { at: [-4.18, 0.42, 3.85], heading: N, clip: 'sit' },
      { at: [-5.02, 0.42, 3.85], heading: N, clip: 'sit' },
    ],
    view: { eye: [-3.5, 1.85, 1.0], look: [-4.65, 0.95, 3.5] },
    line: '아랫목이 뜨끈해요. 낡은 책을 가운데 펼쳤어요.',
    steps: [
      { label: '엽전 던지기', game: timing({ title: '엽전 던지기', guide: '숨을 고르고, 가운데에서 던져요.', button: '던지기', rounds: 3, pace: 1.4 }), line: '짤랑, 짤랑, 짤랑. 앞, 뒤, 앞이 나왔어요.', sound: 'bell', clip: 'throw', wait: 1.8 },
      { label: '올해의 글귀 열어 보기', game: scratch('올해의 글귀', '손끝으로 문질러 글자를 찾아요.', Object.keys(fates).map((name) => ({ name }))), line: (result) => fates[result] ?? '좋은 일은 천천히, 확실하게 온대요.', sound: 'ornament', wait: 4, view: { eye: [-4.05, 1.55, 3.6], look: [-4.6, 0.55, 3.02], still: true }, run: (result) => luck(result) },
      { label: '목소리 깔고 읽어 주기', line: '점잖은 목소리로 시작했는데 두 줄 만에 웃음이 터졌어요.', clip: 'cheer', wait: 2.6 },
      { label: '좋은 말만 접어 간직하기', line: '나쁜 말은 후 불어 날리고, 좋은 말만 지갑에 넣었어요.', clip: 'reach', hearts: true, sound: 'whoosh', wait: 2.2 },
    ],
    finish: '맞든 안 맞든, 올해는 좋은 해로 정했어요.',
    reset: () => luck(''),
  });

  area.bench({ id: 'bookcafe-sofa', label: '소파에서 책 읽기', seats: [[1.35, 1.2], [2.05, 1.2]], y: 0.44, heading: N, distance: 3 });
};
