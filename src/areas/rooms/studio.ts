import { Group, type Object3D } from 'three';
import { auldLangSyne, firstLight, seasideRoad } from '../../core/songs';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import type { Area } from '../area';
import { timeline } from '../decor';
import { Shape } from '../plants';
import { headwear } from '../scape';

const N = Math.PI;
const E = Math.PI / 2;
const W = -Math.PI / 2;

type Paint = (c: CanvasRenderingContext2D, w: number, h: number) => void;
const fill = (c: CanvasRenderingContext2D, w: number, h: number, ...colors: string[]) => {
  const paint = c.createLinearGradient(0, 0, 0, h);
  colors.forEach((color, k) => paint.addColorStop(k / Math.max(1, colors.length - 1), color));
  c.fillStyle = colors.length > 1 ? paint : colors[0];
  c.fillRect(0, 0, w, h);
};
const scenes: Record<string, Paint> = {
  '바다 해돋이': (c, w, h) => {
    fill(c, w, h, '#5a6fae', '#f0a07a', '#ffe0a8');
    c.fillStyle = '#fff3cc';
    c.beginPath();
    c.arc(w * 0.62, h * 0.6, h * 0.13, 0, 7);
    c.fill();
    c.fillStyle = '#3f7a94';
    c.fillRect(0, h * 0.62, w, h);
    c.fillStyle = '#ffd9a0';
    for (let k = 0; k < 9; k++) c.fillRect(w * (0.62 - 0.09 + (k % 3) * 0.02), h * (0.65 + k * 0.038), w * (0.18 - (k % 3) * 0.04), h * 0.01);
  },
  '옛 교실': (c, w, h) => {
    fill(c, w, h, '#e8d8b8');
    c.fillStyle = '#2f5a4a';
    c.fillRect(w * 0.12, h * 0.16, w * 0.76, h * 0.4);
    c.strokeStyle = '#8a5a35';
    c.lineWidth = h * 0.02;
    c.strokeRect(w * 0.12, h * 0.16, w * 0.76, h * 0.4);
    c.fillStyle = '#f4f4e8';
    c.font = `700 ${h * 0.09}px sans-serif`;
    c.textAlign = 'center';
    c.fillText('올해의 급훈', w / 2, h * 0.31);
    c.fillText('손 놓지 않기', w / 2, h * 0.45);
    c.fillStyle = '#c79a66';
    c.fillRect(0, h * 0.68, w, h * 0.03);
    for (let k = 0; k < 12; k++) c.fillRect(w * k * 0.085, h * 0.7, w * 0.07, h);
  },
  '고궁의 봄': (c, w, h) => {
    fill(c, w, h, '#8fc0e0', '#e8f0f0');
    c.fillStyle = '#7f9f8a';
    c.beginPath();
    c.ellipse(w * 0.3, h * 0.66, w * 0.4, h * 0.2, 0, 0, 7);
    c.ellipse(w * 0.85, h * 0.66, w * 0.34, h * 0.26, 0, 0, 7);
    c.fill();
    c.fillStyle = '#3f4a50';
    c.beginPath();
    c.moveTo(w * 0.1, h * 0.44);
    c.quadraticCurveTo(w * 0.24, h * 0.4, w * 0.3, h * 0.27);
    c.lineTo(w * 0.7, h * 0.27);
    c.quadraticCurveTo(w * 0.76, h * 0.4, w * 0.9, h * 0.44);
    c.fill();
    c.fillStyle = '#3f7a68';
    c.fillRect(w * 0.18, h * 0.44, w * 0.64, h * 0.05);
    for (let k = 0; k < 6; k++) {
      c.fillStyle = '#a8402f';
      c.fillRect(w * (0.2 + k * 0.118), h * 0.49, w * 0.022, h * 0.26);
      c.fillStyle = '#f0dcae';
      if (k < 5) c.fillRect(w * (0.23 + k * 0.118), h * 0.51, w * 0.08, h * 0.24);
    }
    c.fillStyle = '#d8cba8';
    c.fillRect(0, h * 0.75, w, h);
    c.fillStyle = '#f7b9c8';
    for (let k = 0; k < 150; k++) {
      const turn = k * 2.4;
      const far = Math.sqrt(k / 150);
      c.beginPath();
      c.arc(w * (k % 2 ? 0.02 : 0.98) + Math.cos(turn) * far * w * 0.2, h * 0.14 + Math.sin(turn) * far * h * 0.2, h * 0.014, 0, 7);
      c.fill();
    }
  },
  '별밤': (c, w, h) => {
    fill(c, w, h, '#141a3a', '#3a3a78', '#7a5a94');
    for (let k = 0; k < 130; k++) {
      c.fillStyle = k % 6 ? '#ffffff' : '#ffe0a0';
      const r = 0.8 + (k % 4) * 0.7;
      c.fillRect((k * 97) % w, (k * 53) % (h * 0.8), r * 1.6, r * 1.6);
    }
    c.fillStyle = '#fff0c4';
    c.beginPath();
    c.arc(w * 0.76, h * 0.24, h * 0.09, 0, 7);
    c.fill();
    c.fillStyle = '#23264a';
    for (let k = 0; k < 9; k++) {
      c.beginPath();
      c.moveTo(w * (k * 0.13 - 0.06), h);
      c.lineTo(w * (k * 0.13 + 0.02), h * (0.7 + (k % 3) * 0.05));
      c.lineTo(w * (k * 0.13 + 0.1), h);
      c.fill();
    }
  },
};

/** 사진관 겸 음반 가게: 네컷 사진, 옷 갈아입고 찍기, 첫 음반, 옛 카메라, 1년 뒤에 가는 편지 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-studio');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(...['studio', 'letter'].map(part));
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, write, timing, pairs } = games(sound);
  const { later, clear } = timeline(area);

  area.arrive = [0.4, 4.0, N];
  area.walk = [[-6.6, 6.6, -4.9, 5.0]];
  area.cage = [[-6.7, 6.7, -5.1, 5.1, 3.3]];
  area.box(-6.2, -3.9, 0.1, 1.1);
  area.box(-3.8, -3.9, 0.1, 1.1);
  area.box(-5, -4.9, 1.2, 0.1);
  for (const [x, z, r] of [[2.75, -2.3, 0.3], [-2.3, -2.3, 0.3], [3.3, 4.6, 0.28], [-6.3, 4.6, 0.3], [6.4, 2.6, 0.25]]) area.post(x, z, r);
  area.box(4.5, -4.7, 1.2, 0.25);
  area.box(5.3, -1.9, 0.5, 1.55);
  area.box(3.6, 1.6, 0.45, 0.85);
  area.box(-4.6, 1.9, 1.05, 0.45);
  area.box(-6.6, 2.0, 0.2, 1.15);
  area.box(5.1, 4.6, 0.8, 0.4);

  /** 사진기의 번쩍임 */
  const flash = area.lamp(0, 2, -1.4, { color: '#ffffff', power: 0, reach: 12, always: true });
  let glare = 0;
  const shoot = (x: number, z: number) => {
    flash.at.copy(area.at(x, 1.9, z));
    glare = 1;
    sound.click();
  };

  // 네컷 사진
  const strip = area.canvas(0.5, 1.7, () => {}, { detail: 260, glow: true });
  area.put(strip.mesh, -3.68, 1.3, -3.2, E);
  let shots = 0;
  const poses = ['브이', '볼 콕', '하트', '웃긴 얼굴'];
  const develop = () => strip.redraw((c, w, h) => {
    c.fillStyle = '#fffaf0';
    c.fillRect(0, 0, w, h);
    for (let k = 0; k < 4; k++) {
      const y = h * (0.03 + k * 0.235);
      c.fillStyle = k < shots ? ['#f7c6d2', '#cfe6f2', '#f6e0a0', '#cfe8d4'][k] : '#d8d2c4';
      c.fillRect(w * 0.08, y, w * 0.84, h * 0.21);
      if (k >= shots) continue;
      for (const [dx, hat, coat] of [[0.33, '#f4efe4', '#c8302f'], [0.67, '#7d8794', '#2f4468']] as const) {
        const lean = k === 1 ? (0.5 - dx) * 0.16 : 0;
        const at = w * (dx + lean);
        c.fillStyle = coat;
        c.fillRect(at - w * 0.12, y + h * 0.15, w * 0.24, h * 0.06);
        c.fillStyle = '#f7d9c0';
        c.beginPath();
        c.arc(at, y + h * 0.115, w * 0.13, 0, 7);
        c.fill();
        c.fillStyle = hat;
        c.beginPath();
        c.arc(at, y + h * 0.1, w * 0.14, Math.PI, 0);
        c.fill();
        c.fillStyle = '#2a2320';
        for (const eye of [-0.05, 0.05]) c.fillRect(at + w * eye - 2, y + h * 0.118, 4, k === 3 ? 9 : 5);
      }
      if (k === 2) {
        c.fillStyle = '#e2475a';
        c.font = `${h * 0.05}px sans-serif`;
        c.textAlign = 'center';
        c.fillText('♥', w / 2, y + h * 0.06);
      }
    }
  });
  develop();
  const booth = { eye: [-4.7, 1.45, -1.5], look: [-5.05, 1.15, -4.2] } as const;
  const snap = (name: string, line: string, clip: 'heart-left' | 'wave' | 'reach' | 'cheer') => ({ label: `${name}, 찰칵`, line, clip, sound: 'click' as const, wait: 1.8, view: booth, run: () => { shots++; shoot(-5, -3.1); develop(); } });
  area.doing({
    id: 'studio/photo',
    label: '네컷 사진 찍기',
    at: [-5, 0, -2.4],
    reach: 1.6,
    places: [
      { at: [-4.64, 0.45, -4.1], heading: 0.1, clip: 'sit' },
      { at: [-5.36, 0.45, -4.1], heading: -0.1, clip: 'sit' },
    ],
    view: booth,
    line: '의자에 앉자 화면에서 다섯부터 거꾸로 세요.',
    steps: [
      snap(poses[0], '첫 장은 늘 얌전하게.', 'wave'),
      snap(poses[1], '볼을 콕 찔렀더니 눈이 동그래졌어요.', 'reach'),
      snap(poses[2], '반쪽 하트 두 개로 하나를 만들었어요.', 'heart-left'),
      { ...snap(poses[3], '마지막 장은 못 보여 줄 얼굴이에요.', 'cheer'), hearts: true },
      { label: '사진 꺼내 보기', line: '두 줄이 나왔어요. 한 줄씩 나눠 가져요.', sound: 'ornament', wait: 3, view: { eye: [-2.0, 1.5, -2.7], look: [-3.8, 1.25, -3.3], still: true } },
    ],
    finish: '휴대폰 뒤에 끼워 두었어요.',
    reset: () => {
      shots = 0;
      develop();
    },
  });

  // 배경지와 옷
  let scene = '바다 해돋이';
  const back = area.canvas(3.8, 2.9, scenes[scene], { detail: 130, glow: true });
  area.put(back.mesh, 0.2, 1.5, -5.03);
  let outfit = '한복';
  const hats = headwear(area, (who) => {
    const hat = new Shape();
    if (outfit === '교복') return hat.cone([0, 0.1, 0], 0.29, 0.33, 0.16, 16, () => '#23304e', 'fabric').cone([0, 0.26, 0], 0.35, 0.35, 0.03, 18, () => '#23304e', 'fabric').box([0, 0.09, 0.32], [0.36, 0.03, 0.18], '#16203a', 'fabric').box([0, 0.16, 0.325], [0.07, 0.07, 0.02], '#d9ab4c', 'metal').mesh(prop);
    if (who === 0) return hat.cone([0, 0.12, 0], 0.56, 0.56, 0.02, 28, () => '#23242a', 'fabric').cone([0, 0.14, 0], 0.27, 0.2, 0.3, 18, () => '#2c2d34', 'fabric').mesh(prop);
    hat.cone([0, 0.24, 0], 0.17, 0.2, 0.15, 12, () => '#2a2230', 'fabric').cone([0, 0.39, 0], 0.2, 0.08, 0.05, 12, () => '#2a2230', 'fabric');
    for (let k = 0; k < 7; k++) hat.ball([Math.cos(k * 0.9) * 0.19, 0.31, Math.sin(k * 0.9) * 0.19], 0.026, 1, () => ['#e2574a', '#f0c040', '#5fd0b0'][k % 3], 'none', 4, 6, 0);
    return hat.mesh(prop);
  }, { y: 1.1 });
  area.doing({
    id: 'studio/costume',
    label: '옷 갈아입고 찍기',
    at: [0.2, 0, -2.3],
    reach: 1.7,
    places: [
      { at: [0.58, 0.06, -3.9], heading: 0 },
      { at: [-0.18, 0.06, -3.9], heading: 0 },
    ],
    view: { eye: [0.5, 1.55, 0.2], look: [0.2, 1.3, -4.4] },
    line: '매년 이날, 같은 자세로 한 장씩 찍기로 했어요.',
    steps: [
      { label: '배경 고르기', game: choose('어디에서 찍을까요?', [{ name: '바다 해돋이', color: '#f0a07a' }, { name: '옛 교실', color: '#2f5a4a' }, { name: '고궁의 봄', color: '#8fc0e0' }, { name: '별밤', color: '#3a3a78' }]), line: (result) => `배경지가 스르르 내려왔어요. ${result}!`, sound: 'whoosh', wait: 1.6, run: (result) => { scene = scenes[result] ? result : '고궁의 봄'; back.redraw(scenes[scene]); } },
      { label: '옷 고르기', game: choose('무엇을 입을까요?', [{ name: '한복', note: '갓과 족두리까지' }, { name: '교복', note: '그때 만났더라면' }]), line: (result) => `${josa(result, '으로/로')} 갈아입고 나왔어요.`, sound: 'ornament', wait: 1.8, run: (result) => { outfit = result === '교복' ? '교복' : '한복'; hats.on(); } },
      { label: '작년과 같은 자세 맞추기', game: pairs({ title: '작년 사진과 똑같이', guide: '같은 자세끼리 짝을 맞춰요.', faces: [{ name: '팔짱', color: '#f2a0b4' }, { name: '반쪽 하트', color: '#f0c040' }, { name: '어깨동무', color: '#8fc9b4' }, { name: '뒷짐', color: '#8fb8d8' }] }), line: '고개 각도까지 똑같아졌어요.' },
      { label: '하나, 둘, 셋', line: '찰칵! 작년보다 더 가까이 섰어요.', clip: 'heart-left', hearts: true, wait: 2.6, run: () => shoot(0.2, -1.8) },
    ],
    finish: '이 사진 옆에 내년 사진을 붙일 거예요.',
    reset: () => hats.off(),
  });

  // 음반
  const hold = (name: string, x: number, y: number, z: number) => {
    const holder = new Group();
    holder.position.set(x, y, z);
    area.group.add(holder);
    const node = part(name);
    area.group.add(node);
    area.group.updateWorldMatrix(true, true);
    holder.attach(node);
    return holder;
  };
  const record = hold('record', 5.3, 0.985, -1.4);
  const arm = hold('arm', 5.53, 1.03, -1.62);
  let chosen = '해변 도로';
  let spinning = false;
  let speed = 0;
  area.doing({
    id: 'studio/record',
    label: '올해의 첫 음반 고르기',
    at: [4.2, 0, -1.8],
    reach: 1.6,
    places: [
      { at: [4.5, 0, -1.15], heading: E },
      { at: [4.5, 0, -1.9], heading: E },
    ],
    view: { eye: [3.1, 1.95, 0.5], look: [5.1, 1.1, -1.6] },
    line: '종이 냄새 나는 음반들을 한 장씩 넘겨 봐요.',
    steps: [
      { label: '음반 고르기', game: choose('올해 처음 들을 곡은?', [{ name: '해변 도로', note: '창문을 열고 달리는 노래', color: '#e2574a' }, { name: '첫 해', note: '느리게 밝아 오는 곡', color: '#f0a03c' }, { name: '옛 친구', note: '한 해를 보내는 노래', color: '#3f6fae' }, { name: '정자의 왈츠', note: '둘이 돌기 좋은 곡', color: '#8a6ac0' }]), line: (result) => `「${result}」을 꺼냈어요. 먼지를 후 불어요.`, sound: 'ornament', wait: 1.4, run: (result) => { chosen = result; } },
      { label: '바늘 올리기', line: '지직, 지지직. 그리고 음악이 시작돼요.', clip: 'reach', sound: 'click', wait: 3.6, view: { eye: [4.55, 1.75, -0.35], look: [5.35, 0.95, -1.5], still: true }, run: () => { spinning = true; later(1.2, () => sound.play(tunes[chosen] ?? 'waltz')); } },
      { label: '고개 까딱이며 듣기', line: '같은 데서 같이 고개를 끄덕였어요.', clip: 'cheer', hearts: true, wait: 3.4, view: { eye: [5.9, 1.55, 0.2], look: [4.5, 1.15, -1.6], still: true } },
    ],
    finish: '이 음반은 매년 1월 1일에만 틀기로 해요.',
    reset: () => {
      spinning = false;
      clear();
      sound.play(null);
    },
  });

  area.doing({
    id: 'studio/camera',
    label: '옛 카메라로 서로 찍기',
    at: [-4.6, 0, 0.7],
    reach: 1.7,
    places: [
      { at: [-4.0, 0, 0.4], heading: W },
      { at: [-5.15, 0, 0.4], heading: E },
    ],
    view: { eye: [-4.3, 1.75, -2.5], look: [-4.6, 1.1, 0.8] },
    line: '필름은 딱 한 통. 서른여섯 장이에요.',
    steps: [
      { label: '카메라 고르기', game: choose('어떤 카메라로 찍을까요?', [{ name: '가죽 카메라', color: '#8a4a34' }, { name: '까만 카메라', color: '#23262e' }, { name: '초록 카메라', color: '#3f5a54' }]), line: (result) => `${josa(result, '을/를')} 목에 걸었어요. 꽤 묵직해요.`, item: 'camera', clip: 'reach' },
      { label: '초점 맞추기', game: timing({ title: '초점 맞추기', guide: '두 그림이 겹쳐지는 순간에 눌러요.', button: '찰칵', rounds: 3, pace: 1.4 }), line: (result) => `${result.split('/')[0]}장이 또렷해요. 나머지는 흔들려서 더 좋아요.`, run: () => shoot(-4.6, 0.4), wait: 1.6 },
      { label: '안 볼 때 몰래 찍기', line: '찰칵! 웃는 옆모습을 훔쳤어요.', sound: 'click', clip: 'cheer', hearts: true, wait: 2.2, view: { eye: [-5.9, 1.45, -0.7], look: [-4.0, 1.15, 0.5], still: true }, run: () => shoot(-4.6, 0.4) },
      { label: '인화지 흔들며 기다리기', line: '하얀 종이에 우리가 천천히 떠올라요.', item: 'none', clip: 'wave', wait: 2.8 },
    ],
    finish: '서로가 찍어 준 사진을 바꿔 가졌어요.',
  });

  const letter = part('letter');
  letter.visible = false;
  area.doing({
    id: 'studio/capsule',
    label: '1년 뒤에 도착하는 편지 쓰기',
    at: [5.1, 0, 3.2],
    reach: 1.6,
    places: [
      { at: [5.45, 0.45, 3.85], heading: 0, clip: 'sit' },
      { at: [4.75, 0.45, 3.85], heading: 0, clip: 'sit' },
    ],
    view: { eye: [3.0, 1.75, 2.9], look: [5.2, 0.95, 4.1] },
    line: '이 우체통의 편지는 꼭 일 년 뒤에 배달돼요.',
    steps: [
      { label: '내년의 서로에게 쓰기', game: write('내년 오늘의 너에게', '봉투에 넣기'), line: '무슨 말을 썼는지는 일 년 동안 비밀이에요.', clip: 'reach', sound: 'ornament', wait: 1.6 },
      { label: '우표 고르기', game: choose('어떤 우표를 붙일까요?', [{ name: '양 우표', color: '#f4efe4' }, { name: '해돋이 우표', color: '#f0a07a' }, { name: '하트 우표', color: '#e2475a' }]), line: (result) => `${josa(result, '을/를')} 침 발라 꾹 눌렀어요.` },
      { label: '우체통에 넣기', line: '툭. 바닥에 닿는 소리가 났어요. 이제 못 꺼내요.', clip: 'reach', sound: 'thud', hearts: true, wait: 2.6, view: { eye: [3.1, 1.55, 2.6], look: [3.5, 0.95, 4.6] }, run: () => { letter.visible = true; later(1.4, () => (letter.visible = false)); } },
    ],
    finish: '내년 오늘, 우체부 아저씨를 기다려 봐요.',
    reset: () => {
      letter.visible = false;
      clear();
    },
  });

  area.bench({ id: 'studio-sofa', label: '소파에서 음악 듣기', seats: [[3.55, 1.25], [3.55, 1.95]], y: 0.44, heading: W, distance: 3.2 });
  area.onUpdate((dt) => {
    glare = Math.max(0, glare - dt * 3.2);
    flash.power = 46 * glare * glare;
    speed += ((spinning ? 3.5 : 0) - speed) * Math.min(1, dt * 1.6);
    record.rotation.y -= speed * dt;
    arm.rotation.y += ((spinning ? 0.5 : 0) - arm.rotation.y) * Math.min(1, dt * 2.4);
  });
};

const tunes: Record<string, typeof firstLight | 'waltz'> = { '해변 도로': seasideRoad, '첫 해': firstLight, '옛 친구': auldLangSyne, '정자의 왈츠': 'waltz' };
