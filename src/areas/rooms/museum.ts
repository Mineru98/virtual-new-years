import { AdditiveBlending, BufferAttribute, BufferGeometry, CircleGeometry, Color, CylinderGeometry, DoubleSide, Group, InstancedMesh, LineBasicMaterial, LineSegments, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, PlaneGeometry, ShaderMaterial, Vector2, Vector3, type Object3D } from 'three';
import { h } from '../../ui/dom';
import { games, type MiniGame } from '../../ui/games';
import { josa } from '../../ui/josa';
import { sheet } from '../../ui/sheets';
import { air, outputChunk, tune } from '../../world/air';
import type { Draw } from '../../world/sign';
import type { Area, Point } from '../area';

const N = Math.PI;
const S = 0;
const E = Math.PI / 2;

/** 구도. 세로로 긴 화면에서는 tall을 쓴다. */
interface Frame {
  eye: Point;
  look: Point;
  tall?: { eye: Point; look: Point };
}

const wave = (n: number): number => {
  const s = Math.sin(n * 127.1) * 43758.5453;
  return s - Math.floor(s);
};
const clamp = (v: number): number => Math.max(0, Math.min(1, v));
const ease = (v: number): number => clamp(v) ** 2 * (3 - 2 * clamp(v));

/** 새해 미술관: 연인의 그림, 빛의 방, 천으로 지은 집, 양 목판화, 금관과 드레스, 둥근 빛의 방 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-museum');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(...['museum', 'table', 'piano', 'books'].map(part));
  const { choose, write, quiz, draw, mix, timing, trace } = games(area.stage.sound);
  const { sound } = area.stage;

  /** 축을 원점으로 하는 묶음에 넣는다. 묶음을 돌리면 그 축을 중심으로 돈다. */
  const pivot = (x: number, y: number, z: number, ...names: string[]): Group => {
    const group = new Group();
    group.position.set(x, y, z);
    for (const name of names) {
      const node = part(name);
      node.position.sub(group.position);
      group.add(node);
    }
    area.group.add(group);
    return group;
  };
  /** 놀거리를 하는 동안 구도를 바꾼다. */
  const aim = (frame: Frame): void => {
    const shot = area.doings.view;
    if (!shot) return;
    const { eye, look } = area.stage.engine.camera.aspect < 0.8 && frame.tall ? frame.tall : frame;
    shot.position.copy(area.at(...eye));
    shot.target.copy(area.at(...look));
  };

  area.arrive = [0, 4.75, N];
  const door: [number, number] = [-2.76, -1.74];
  area.walk = [
    [-8.7, 8.7, -0.55, 6.2],
    [-2.7, 2.7, -6.2, -0.5],
    [-8.7, -3.5, -6.2, -1.4],
    [-3.55, -2.65, ...door],
    [3.5, 8.7, -6.2, -1.4],
    [2.65, 3.55, ...door],
  ];
  area.cage = [[-8.9, 8.9, -0.7, 6.4, 4.5]];
  // 칸막이가 있으므로 서 있는 방 안에 카메라를 둔다. 바깥벽은 안쪽 면만 있어서 조금 나가도 된다.
  const boxes: { zone: readonly number[]; eye: readonly number[] }[] = [
    { zone: [-9.5, -3.1, -7, -1], eye: [-9.8, -3.3, -7.3, -1.25, 4.1] },
    { zone: [3.1, 9.5, -7, -1], eye: [3.3, 9.8, -7.3, -1.25, 4.3] },
    { zone: [-3.1, 3.1, -7, -0.9], eye: [-2.8, 2.8, -7.2, 8.6, 4.4] },
    { zone: [-10, 10, -1, 8], eye: [-9.8, 9.8, -0.75, 8.6, 4.4] },
  ];
  area.terrain.cage = (goal, focus) => {
    const at = area.local(focus);
    const box = boxes.find(({ zone: [x0, x1, z0, z1] }) => at.x >= x0 && at.x <= x1 && at.z >= z0 && at.z <= z1);
    if (!box) return;
    const [x0, x1, z0, z1, top] = box.eye;
    const { x, z } = area.local(goal);
    const wide = Math.max(0, x0 - x, x - x1, z0 - z, z - z1);
    goal.x += Math.max(x0, Math.min(x1, x)) - x;
    goal.z += Math.max(z0, Math.min(z1, z)) - z;
    goal.y = Math.min(top, goal.y + wide * 0.45);
  };
  area.box(-6, 0.05, 2.7, 0.14);
  area.box(0, 2.6, 0.95, 0.25);
  area.box(3.4, 4.9, 0.23, 0.85);
  area.box(-7, 4.2, 0.42, 0.95);
  area.box(6.35, 2.05, 0.36, 0.36);
  area.post(7.75, 0.45, 0.74);
  area.box(4.15, -0.62, 0.64, 0.3);
  area.box(8.72, 2.95, 0.24, 0.76);
  area.box(-3.2, 5.75, 0.68, 0.25);
  area.post(2.1, 5.8, 0.3);
  area.post(6.1, -3.7, 1.52);
  area.box(6.1, -5.85, 1.15, 0.26);
  area.box(0, -4.1, 1.75, 1.55);
  area.post(8.3, -5.8, 0.4);
  area.post(4.1, -5.9, 0.35);

  // ───────── 연인을 그린 그림 ─────────
  type Scene = (context: CanvasRenderingContext2D, w: number, h: number, t: number) => void;
  /** 붓질로 바탕을 채운다. */
  const wash = (context: CanvasRenderingContext2D, w: number, h: number, colors: string[], seed: number, long = 0.16, tilt = 0.1) => {
    const sky = context.createLinearGradient(0, 0, 0, h);
    colors.forEach((color, i) => sky.addColorStop(i / (colors.length - 1), color));
    context.fillStyle = sky;
    context.fillRect(0, 0, w, h);
    context.lineCap = 'round';
    for (let i = 0; i < 260; i++) {
      const y = wave(seed + i) * h;
      const x = wave(seed + i * 1.7 + 3) * w * 1.1;
      const tone = wave(seed + i * 2.3 + 9);
      context.strokeStyle = tone > 0.5 ? `rgba(255, 246, 226, ${0.04 + tone * 0.07})` : `rgba(24, 24, 60, ${0.03 + tone * 0.1})`;
      context.lineWidth = h * (0.006 + wave(i + seed * 3) * 0.014);
      context.beginPath();
      context.moveTo(x - w * long, y);
      context.quadraticCurveTo(x, y + h * tilt * (wave(i * 3.1) - 0.5), x + w * long * wave(i * 1.3), y + h * tilt * 0.4);
      context.stroke();
    }
  };
  const figure = (context: CanvasRenderingContext2D, x: number, y: number, s: number, coat: string, hair: string, skirt = false) => {
    context.fillStyle = coat;
    context.beginPath();
    context.moveTo(x - s * 0.17, y - s * 0.68);
    context.quadraticCurveTo(x, y - s * 0.8, x + s * 0.17, y - s * 0.68);
    context.lineTo(x + s * (skirt ? 0.34 : 0.2), y - s * 0.14);
    context.lineTo(x - s * (skirt ? 0.34 : 0.2), y - s * 0.14);
    context.fill();
    context.fillStyle = hair;
    context.fillRect(x - s * 0.1, y - s * 0.16, s * 0.07, s * 0.16);
    context.fillRect(x + s * 0.03, y - s * 0.16, s * 0.07, s * 0.16);
    context.fillStyle = '#f2cda8';
    context.beginPath();
    context.arc(x, y - s * 0.86, s * 0.14, 0, 7);
    context.fill();
    context.fillStyle = hair;
    context.beginPath();
    context.arc(x, y - s * 0.89, s * 0.155, Math.PI * 0.95, Math.PI * 2.05);
    if (skirt) context.arc(x + s * 0.1, y - s * 0.74, s * 0.09, 0, Math.PI);
    context.fill();
  };
  const umbrella: Scene = (context, w, h, t) => {
    wash(context, w, h, ['#1f3566', '#3d5c94', '#8b87a8', '#c9a7a0'], 4);
    const glow = context.createRadialGradient(w * 0.82, h * 0.26, 0, w * 0.82, h * 0.26, h * 0.3);
    glow.addColorStop(0, 'rgba(255, 224, 150, 0.95)');
    glow.addColorStop(1, 'rgba(255, 214, 140, 0)');
    context.fillStyle = glow;
    context.fillRect(0, 0, w, h);
    context.fillStyle = '#20263f';
    context.fillRect(w * 0.81, h * 0.26, w * 0.022, h * 0.56);
    context.fillStyle = '#e9e3ea';
    context.beginPath();
    context.ellipse(w * 0.45, h * 0.95, w * 0.8, h * 0.2, 0, 0, 7);
    context.fill();
    figure(context, w * 0.36, h * 0.86, h * 0.4, '#2e4a68', '#241c22');
    figure(context, w * 0.53, h * 0.86, h * 0.37, '#efe2cf', '#4b2f27', true);
    context.strokeStyle = '#4a2a2a';
    context.lineWidth = w * 0.014;
    context.beginPath();
    context.moveTo(w * 0.45, h * 0.62);
    context.lineTo(w * 0.45, h * 0.33);
    context.stroke();
    context.fillStyle = '#c4453b';
    context.beginPath();
    context.moveTo(w * 0.13, h * 0.47);
    context.quadraticCurveTo(w * 0.2, h * 0.27, w * 0.45, h * 0.26);
    context.quadraticCurveTo(w * 0.7, h * 0.27, w * 0.77, h * 0.47);
    for (let i = 0; i < 4; i++) context.quadraticCurveTo(w * (0.69 - i * 0.16), h * 0.425, w * (0.61 - i * 0.16), h * 0.47);
    context.fill();
    context.fillStyle = 'rgba(255, 255, 255, 0.9)';
    for (let i = 0; i < 46; i++) {
      const y = (wave(i + 2) + t * (0.05 + wave(i) * 0.05)) % 1;
      context.beginPath();
      context.arc(((wave(i * 1.9) + Math.sin(t + i) * 0.012 + 1) % 1) * w, y * h, w * (0.006 + wave(i * 5) * 0.008), 0, 7);
      context.fill();
    }
  };
  const dance: Scene = (context, w, h, t) => {
    wash(context, w, h, ['#f6c98f', '#ee9a78', '#d9685f', '#8a3f5e'], 21, 0.22, 0.3);
    context.lineCap = 'round';
    for (let i = 0; i < 9; i++) {
      context.strokeStyle = ['#2f6f86', '#4a94a0', '#8cc2bd', '#e9efe0'][i % 4];
      context.lineWidth = h * 0.022;
      context.beginPath();
      const y = h * (0.68 + i * 0.036);
      for (let k = 0; k <= 12; k++) context.lineTo((k / 12) * w, y + Math.sin(k * 0.9 + i * 1.3 + t * 1.3) * h * 0.026);
      context.stroke();
    }
    const sway = Math.sin(t * 1.3) * 0.02;
    context.save();
    context.translate(w * 0.5, h * 0.62);
    context.rotate(-0.12 + sway * 2);
    context.fillStyle = '#f7ead2';
    context.beginPath();
    context.moveTo(w * 0.02, -h * 0.26);
    context.bezierCurveTo(w * 0.1, -h * 0.1, w * 0.42, -h * 0.04, w * (0.4 + sway), h * 0.1);
    context.bezierCurveTo(w * 0.2, h * 0.02, w * 0.1, h * 0.1, 0, h * 0.08);
    context.bezierCurveTo(-w * 0.02, -h * 0.04, -w * 0.02, -h * 0.16, w * 0.02, -h * 0.26);
    context.fill();
    context.fillStyle = '#27355c';
    context.beginPath();
    context.moveTo(-w * 0.04, -h * 0.28);
    context.bezierCurveTo(-w * 0.2, -h * 0.16, -w * 0.12, h * 0.02, -w * 0.18, h * 0.12);
    context.lineTo(-w * 0.06, h * 0.12);
    context.bezierCurveTo(-w * 0.02, 0, w * 0.02, -h * 0.14, -w * 0.04, -h * 0.28);
    context.fill();
    for (const [x, y, hair] of [[0.035, -0.31, '#5b2c24'], [-0.06, -0.33, '#231c26']] as const) {
      context.fillStyle = '#f3cba6';
      context.beginPath();
      context.arc(w * x, h * y, h * 0.043, 0, 7);
      context.fill();
      context.fillStyle = hair;
      context.beginPath();
      context.arc(w * x, h * (y - 0.01), h * 0.046, Math.PI, Math.PI * 2);
      context.fill();
    }
    context.strokeStyle = '#f3cba6';
    context.lineWidth = h * 0.02;
    context.beginPath();
    context.moveTo(w * 0.04, -h * 0.22);
    context.quadraticCurveTo(w * 0.2, -h * 0.34, w * 0.3, -h * (0.3 + sway));
    context.moveTo(-w * 0.07, -h * 0.22);
    context.quadraticCurveTo(-w * 0.2, -h * 0.26, -w * 0.3, -h * (0.18 - sway));
    context.stroke();
    context.restore();
  };
  const boat: Scene = (context, w, h, t) => {
    wash(context, w, h, ['#0e1838', '#1f3566', '#3f6386', '#1b3a55'], 47);
    context.fillStyle = '#f9ecc4';
    context.beginPath();
    context.arc(w * 0.62, h * 0.27, h * 0.15, 0, 7);
    context.fill();
    context.fillStyle = 'rgba(214, 190, 140, 0.45)';
    for (const [x, y, r] of [[0.58, 0.24, 0.03], [0.66, 0.3, 0.022], [0.63, 0.2, 0.016]] as const) {
      context.beginPath();
      context.arc(w * x, h * y, h * r, 0, 7);
      context.fill();
    }
    context.fillStyle = '#1a2f4c';
    context.beginPath();
    context.moveTo(0, h * 0.56);
    for (let i = 0; i <= 8; i++) context.lineTo((i / 8) * w, h * (0.53 - wave(i + 5) * 0.07));
    context.lineTo(w, h * 0.6);
    context.lineTo(0, h * 0.6);
    context.fill();
    context.strokeStyle = '#f9e6b4';
    context.lineCap = 'round';
    for (let i = 0; i < 15; i++) {
      const y = h * (0.62 + i * 0.024);
      const half = w * (0.05 + wave(i + 8) * 0.13);
      const x = w * (0.62 + Math.sin(t * 0.9 + i) * 0.02);
      context.globalAlpha = 0.75 - i * 0.03;
      context.lineWidth = h * 0.008;
      context.beginPath();
      context.moveTo(x - half, y);
      context.lineTo(x + half, y);
      context.stroke();
    }
    context.globalAlpha = 1;
    context.save();
    context.translate(w * 0.42, h * (0.755 + Math.sin(t * 1.1) * 0.006));
    context.rotate(Math.sin(t * 0.9) * 0.03);
    figure(context, -w * 0.09, h * 0.03, h * 0.22, '#c4574a', '#2b1f25', true);
    figure(context, w * 0.07, h * 0.03, h * 0.235, '#e9d9b8', '#231c26');
    context.fillStyle = '#7a4a34';
    context.beginPath();
    context.moveTo(-w * 0.33, -h * 0.05);
    context.quadraticCurveTo(0, h * 0.06, w * 0.33, -h * 0.05);
    context.quadraticCurveTo(w * 0.22, h * 0.09, 0, h * 0.09);
    context.quadraticCurveTo(-w * 0.22, h * 0.09, -w * 0.33, -h * 0.05);
    context.fill();
    context.restore();
  };
  const chairs: Scene = (context, w, h, t) => {
    wash(context, w, h, ['#fbe9cf', '#f7cfa8', '#efb294'], 73, 0.12, 0.04);
    context.fillStyle = '#e9694a';
    context.beginPath();
    context.arc(w * 0.5, h * (0.43 + Math.sin(t * 0.4) * 0.012), h * 0.1, 0, 7);
    context.fill();
    context.fillStyle = '#5d8fa3';
    context.fillRect(0, h * 0.46, w, h * 0.22);
    context.strokeStyle = 'rgba(255, 236, 210, 0.75)';
    context.lineWidth = h * 0.007;
    for (let i = 0; i < 8; i++) {
      const y = h * (0.485 + i * 0.024);
      context.beginPath();
      context.moveTo(w * (0.5 - 0.06 - i * 0.02 + Math.sin(t + i) * 0.01), y);
      context.lineTo(w * (0.5 + 0.06 + i * 0.02 + Math.sin(t * 1.2 + i) * 0.01), y);
      context.stroke();
    }
    context.fillStyle = '#e6d6bb';
    context.fillRect(0, h * 0.68, w, h * 0.32);
    for (const [x, color, turn] of [[0.29, '#2f5d62', 1], [0.71, '#b8483a', -1]] as const) {
      context.strokeStyle = context.fillStyle = color;
      context.lineWidth = w * 0.022;
      context.beginPath();
      for (const dx of [-0.1, 0.1]) {
        context.moveTo(w * (x + dx), h * 0.92);
        context.lineTo(w * (x + dx), h * 0.6);
      }
      context.moveTo(w * (x - 0.1), h * 0.62);
      context.lineTo(w * (x + 0.1), h * 0.62);
      context.moveTo(w * (x - 0.1), h * 0.68);
      context.lineTo(w * (x + 0.1), h * 0.68);
      context.stroke();
      context.fillRect(w * (x - 0.13), h * 0.775, w * 0.26, h * 0.03);
      context.beginPath();
      context.ellipse(w * (x + 0.02 * turn), h * 0.585, w * 0.09, h * 0.018, 0, 0, 7);
      context.ellipse(w * (x + 0.02 * turn), h * 0.57, w * 0.05, h * 0.03, 0, Math.PI, Math.PI * 2);
      context.fill();
    }
    context.strokeStyle = '#f7eee0';
    context.lineWidth = w * 0.03;
    context.beginPath();
    context.moveTo(w * 0.41, h * 0.765);
    context.quadraticCurveTo(w * 0.5, h * (0.84 + Math.sin(t) * 0.006), w * 0.59, h * 0.765);
    context.stroke();
  };
  const paintings = [
    { name: '우산 하나', note: '눈 오는 저녁, 우산 하나에 두 사람', scene: umbrella, x: -8.1 },
    { name: '파도 위의 춤', note: '물결을 마루 삼아 춤추는 밤', scene: dance, x: -6.7 },
    { name: '달빛 배', note: '노를 놓고 달을 보는 두 사람', scene: boat, x: -5.3 },
    { name: '두 의자', note: '바다를 보며 비어 있는 자리 둘', scene: chairs, x: -3.9 },
  ];
  const canvases = paintings.map(({ scene, x }) => {
    const board = area.canvas(1.0, 1.3, (context, w, h) => scene(context, w, h, 0), { detail: 330 });
    area.put(board.mesh, x, 1.735, -0.826, S);
    return board;
  });
  const label = (text: string): Draw => (context, w, h) => {
    context.fillStyle = '#fbf9f4';
    context.fillRect(0, 0, w, h);
    context.fillStyle = '#2f3238';
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    let size = h * 0.56;
    context.font = `${size}px 'Gowun Batang', serif`;
    size *= Math.min(1, (w * 0.9) / context.measureText(text).width);
    context.font = `${size}px 'Gowun Batang', serif`;
    context.fillText(text, w / 2, h * 0.54);
  };
  const labels = paintings.map(({ name, x }) => {
    const board = area.canvas(0.56, 0.13, label(name), { detail: 420 });
    area.put(board.mesh, x, 0.85, -0.868, S);
    return board;
  });
  let picked = -1;
  let looked = 0;
  const shade = canvases.map(() => 1);
  let painted = 0;
  const loveView: Frame = { eye: [-4.5, 1.65, -1.35], look: [-6.15, 1.12, 1.15], tall: { eye: [-5.35, 1.6, -1.7], look: [-6.05, 1.1, 1.1] } };
  const before = (x: number): Frame => ({ eye: [x + 1.05, 1.62, 1.75], look: [x + 0.12, 1.42, -0.8], tall: { eye: [x + 0.42, 1.55, 1.95], look: [x + 0.06, 1.42, -0.8] } });
  const between = (from: Frame, to: Frame, t: number): Frame => {
    const lerp = (a: Point, b: Point): Point => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
    const a = from.tall ?? from;
    const b = to.tall ?? to;
    return { eye: lerp(from.eye, to.eye), look: lerp(from.look, to.look), tall: { eye: lerp(a.eye, b.eye), look: lerp(a.look, b.look) } };
  };
  area.doing({
    id: 'museum/love',
    label: '연인을 그린 그림 보기',
    at: [-6, 0, 1.1],
    reach: 2.2,
    places: [
      { at: [-5.68, 0, 1.0], heading: N },
      { at: [-6.38, 0, 1.0], heading: N },
    ],
    view: loveView,
    line: '이 벽에는 연인을 그린 그림만 네 점 걸려 있어요.',
    steps: [
      { label: '한 점씩 둘러보기', line: '왼쪽부터 천천히 걸으며 봐요.', wait: 9.5, run: () => (looked = 0) },
      {
        label: '마음에 드는 그림 고르기',
        game: choose('어느 그림이 가장 마음에 들어요?', paintings.map(({ name, note }) => ({ name, note }))),
        line: (result) => `${josa(`‘${paintings.find(({ name }) => name === result)?.name ?? paintings[0].name}’`, '이/가')} 천천히 움직이기 시작했어요.`,
        sound: 'sparkle',
        wait: 3,
        run: (result) => (picked = Math.max(0, paintings.findIndex(({ name }) => name === result))),
      },
      {
        label: '우리만의 제목 붙이기',
        game: write('이 그림의 새 제목', '이름표 바꾸기'),
        line: (result) => `이제 이 그림의 제목은 ‘${result}’예요.`,
        sound: 'ornament',
        wait: 3,
        run: (result) => labels[Math.max(0, picked)].redraw(label(result)),
      },
      { label: '그림 앞에서 손 흔들기', line: '그림 속 두 사람도 우리를 보는 것 같아요.', clip: 'wave', hearts: true, wait: 2.2 },
    ],
    finish: '좋아하는 그림이 하나 더 생겼어요.',
    update: (dt, step) => {
      looked += dt;
      if (step === 1) {
        const at = Math.min(paintings.length - 1, looked / 2.4);
        const from = Math.floor(at);
        const to = Math.min(paintings.length - 1, from + 1);
        aim(between(before(paintings[from].x), before(paintings[to].x), ease((at - from) * 1.8 - 0.5)));
      } else if (step === 2 || step === 3) {
        const { x } = paintings[Math.max(0, picked)];
        aim(step === 2 ? before(x) : { eye: [x + 0.6, 1.2, 0.75], look: [x, 1.12, -0.85], tall: { eye: [x + 0.2, 1.2, 0.95], look: [x, 1.18, -0.85] } });
      } else aim(loveView);
    },
    reset: () => {
      picked = -1;
      paintings.forEach(({ name, scene }, i) => {
        labels[i].redraw(label(name));
        canvases[i].redraw((context, w, h) => scene(context, w, h, 0));
      });
    },
  });
  area.onUpdate((dt, time) => {
    painted += dt;
    canvases.forEach(({ mesh }, i) => {
      const goal = picked < 0 || picked === i ? 1 : 0.32;
      if (Math.abs(goal - shade[i]) < 0.004) return;
      shade[i] += (goal - shade[i]) * (1 - Math.exp(-3 * dt));
      (mesh.material as MeshStandardMaterial).color.setScalar(shade[i]);
    });
    if (picked < 0 || painted < 0.14) return;
    painted = 0;
    canvases[picked].redraw((context, w, h) => paintings[picked].scene(context, w, h, time));
  });
  area.bench({ id: 'museum-bench', label: '전시실 의자에 앉기', seats: [[0.36, 2.55], [-0.36, 2.55]], y: 0.42, heading: N, view: 0.35, distance: 3.4, line: '하얀 천으로 지은 집이 등불처럼 비쳐요.' });

  // ───────── 빛의 방 ─────────
  const MX = -6.1;
  const MZ = -3.8;
  const dots = Array.from({ length: 9 }, (_, i) => new Vector2(-1.35 + (i % 3) * 1.15 + wave(i + 3) * 0.42, 1.75 + Math.floor(i / 3) * 0.62 + wave(i * 2 + 1) * 0.34));
  const light = {
    uTime: { value: 0 },
    uStars: { value: 0.55 },
    uWaves: { value: 0.35 },
    uPetals: { value: 0 },
    uLink: { value: 0 },
    uDots: { value: dots.map((dot) => dot.clone()) },
    uCount: { value: 0 },
  };
  const goals = { stars: 0.55, waves: 0.35, petals: 0, link: 0 };
  const glow = new Mesh(
    lightRoom(),
    new ShaderMaterial({
      uniforms: light,
      toneMapped: false,
      vertexShader: /* glsl */ `
attribute vec3 at;
varying vec3 vAt;
void main() {
  vAt = at;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`,
      fragmentShader: /* glsl */ `
precision highp float;
uniform float uTime, uStars, uWaves, uPetals, uLink, uCount;
uniform vec2 uDots[9];
varying vec3 vAt;
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float stars(vec2 p, float size, float speed) {
  p += vec2(uTime * speed, uTime * speed * 0.35);
  vec2 cell = floor(p / size);
  vec2 f = fract(p / size) - 0.5;
  float n = hash(cell);
  vec2 off = vec2(hash(cell + 3.1), hash(cell + 7.7)) * 0.7 - 0.35;
  float d = length(f - off);
  float r = 0.03 + 0.07 * fract(n * 17.0);
  return smoothstep(r, 0.0, d) * (0.45 + 0.55 * sin(uTime * (1.0 + n * 2.5) + n * 40.0)) * step(0.35, n);
}
float segment(vec2 p, vec2 a, vec2 b) {
  vec2 pa = p - a, ba = b - a;
  return length(pa - ba * clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0));
}
void main() {
  bool ground = vAt.z > 0.5;
  vec2 p = vAt.xy;
  float up = ground ? 0.0 : p.y / 4.3;
  vec3 color = mix(vec3(0.05, 0.05, 0.16), vec3(0.012, 0.016, 0.07), up);
  color += vec3(0.16, 0.06, 0.2) * exp(-pow((p.y - 2.3 - 0.45 * sin(p.x * 0.9 + 1.0)) * 1.1, 2.0)) * uStars * (ground ? 0.25 : 0.8);
  float field = stars(p, 0.34, 0.016) + 0.8 * stars(p + 7.3, 0.19, 0.028) + 0.5 * stars(p + 2.7, 0.11, 0.01);
  color += mix(vec3(0.75, 0.86, 1.0), vec3(1.0, 0.82, 0.55), hash(floor(p * 3.0))) * field * uStars * (ground ? 0.8 : 1.3);
  if (ground) {
    // 바닥에는 두 사람에게서 물결이 퍼져 나간다.
    float r = length(p);
    float ring = sin(r * 7.0 - uTime * 1.9) * 0.5 + 0.5;
    color += vec3(0.1, 0.42, 0.55) * pow(ring, 5.0) * exp(-r * 0.32) * (0.25 + uWaves);
    float swell = sin(p.x * 1.7 + sin(p.y * 1.3 + uTime * 0.6) * 1.4 + uTime * 0.5);
    color += vec3(0.02, 0.14, 0.24) * (0.5 + 0.5 * swell) * uWaves;
  } else {
    for (int i = 0; i < 5; i++) {
      float k = float(i);
      float crest = 0.25 + (4.0 - k) * 0.32 * (0.35 + 0.75 * uWaves) + 0.13 * sin(p.x * (1.5 + k * 0.35) + uTime * (0.55 + k * 0.12) + k * 2.1) + 0.05 * sin(p.x * 4.3 - uTime * 0.9 + k);
      float under = smoothstep(crest + 0.012, crest - 0.012, p.y);
      vec3 deep = mix(vec3(0.03, 0.16, 0.34), vec3(0.06, 0.45, 0.5), k / 4.0);
      color = mix(color, deep * (0.45 + 0.55 * smoothstep(crest - 0.9, crest, p.y)), under * uWaves * 0.82);
      color += vec3(0.65, 0.95, 0.92) * smoothstep(0.035, 0.0, abs(p.y - crest)) * uWaves * 0.75;
    }
  }
  if (uPetals > 0.01) {
    for (int i = 0; i < 3; i++) {
      float k = float(i);
      float size = 0.42 - k * 0.1;
      vec2 q = p + vec2(sin(uTime * 0.7 + p.y * 1.6 + k) * 0.16, uTime * (ground ? 0.05 : 0.26 + k * 0.08));
      vec2 cell = floor(q / size);
      vec2 f = fract(q / size) - 0.5 - (vec2(hash(cell + k), hash(cell + 5.0 + k)) * 0.5 - 0.25);
      float turn = uTime * 0.8 + hash(cell) * 6.3;
      f = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * f;
      float petal = smoothstep(0.17, 0.11, length(f * vec2(1.0, 1.75)));
      color = mix(color, mix(vec3(1.0, 0.62, 0.72), vec3(1.0, 0.86, 0.88), hash(cell + 9.0)), petal * uPetals * step(0.45, hash(cell + 2.0)) * 0.92);
    }
  }
  if (!ground && uLink > 0.0) {
    float line = 0.0, dot_ = 0.0;
    vec2 q = vec2(p.x, p.y);
    for (int i = 0; i < 9; i++) {
      float k = float(i);
      if (k >= uCount) break;
      float d = length(q - uDots[i]);
      dot_ += (smoothstep(0.06, 0.0, d) * 1.6 + 0.22 * exp(-d * 9.0)) * smoothstep(k, k + 0.6, uLink);
      if (i > 0) line += smoothstep(0.022, 0.004, segment(q, uDots[i - 1], mix(uDots[i - 1], uDots[i], clamp(uLink - k, 0.0, 1.0)))) * step(k, uLink);
    }
    color += vec3(1.0, 0.86, 0.55) * dot_ + vec3(1.0, 0.8, 0.5) * min(line, 1.0) * 0.8;
  }
  gl_FragColor = vec4(color, 1.0);
  #include <colorspace_fragment>
}`,
    }),
  );
  area.group.add(glow);
  const mediaLamp = area.lamp(MX + 0.3, 2.5, MZ + 1.7, { color: '#86a8ff', power: 5, reach: 5.2 });
  const tones = { stars: new Color('#8fa8ff'), waves: new Color('#5fd6d6'), petals: new Color('#ff9fb8'), link: new Color('#ffd28a') };
  let mood: keyof typeof tones = 'stars';
  const night = new Color('#86a8ff');

  /** 떠 있는 별을 차례로 눌러 별자리를 만든다. 결과는 별의 번호를 쉼표로 이은 것이다. */
  const constellation: MiniGame = (done, close) => {
    const order: number[] = [];
    const canvas = h('canvas', { attrs: { 'aria-label': '별을 다섯 개 이어요.' } });
    canvas.width = canvas.height = 640;
    const context = canvas.getContext('2d') as CanvasRenderingContext2D;
    const spot = ({ x, y }: Vector2): [number, number] => [320 + x * 190, 640 - (y - 1.45) * 290];
    const note = h('p', { class: 'lead' }, '마음 가는 순서대로 별 다섯 개를 눌러요.');
    const paint = () => {
      context.fillStyle = '#101638';
      context.fillRect(0, 0, 640, 640);
      context.fillStyle = 'rgba(255, 255, 255, 0.5)';
      for (let i = 0; i < 70; i++) context.fillRect(wave(i) * 640, wave(i + 80) * 640, 2 + wave(i * 3) * 2, 2 + wave(i * 3) * 2);
      context.strokeStyle = '#ffd28a';
      context.lineWidth = 6;
      context.lineJoin = 'round';
      context.beginPath();
      order.forEach((k) => context.lineTo(...spot(dots[k])));
      context.stroke();
      dots.forEach((dot, k) => {
        const [x, y] = spot(dot);
        const on = order.includes(k);
        const shine = context.createRadialGradient(x, y, 0, x, y, on ? 46 : 34);
        shine.addColorStop(0, on ? '#fff3d0' : '#dfe8ff');
        shine.addColorStop(0.25, on ? 'rgba(255, 210, 138, 0.9)' : 'rgba(160, 186, 255, 0.7)');
        shine.addColorStop(1, 'rgba(120, 150, 255, 0)');
        context.fillStyle = shine;
        context.fillRect(x - 50, y - 50, 100, 100);
      });
    };
    paint();
    canvas.onpointerdown = (event) => {
      const box = canvas.getBoundingClientRect();
      const x = ((event.clientX - box.left) / box.width) * 640;
      const y = ((event.clientY - box.top) / box.height) * 640;
      const near = dots.map((dot, k) => ({ k, d: Math.hypot(spot(dot)[0] - x, spot(dot)[1] - y) })).sort((a, b) => a.d - b.d)[0];
      if (near.d > 70 || order.includes(near.k) || order.length === 5) return;
      order.push(near.k);
      sound.note(392 * [1, 1.125, 1.25, 1.5, 1.667][order.length - 1]);
      note.textContent = order.length < 5 ? `${order.length}개를 이었어요.` : '우리 별자리가 완성됐어요.';
      paint();
      if (order.length === 5) window.setTimeout(() => done(order.join(',')), 900);
    };
    return sheet({ title: '우리 별자리 잇기', onClose: close, body: h('div', { class: 'draw square' }, note, canvas) });
  };
  const mediaView: Frame = { eye: [-4.9, 1.45, -1.45], look: [-6.25, 1.25, -4.2], tall: { eye: [-5.35, 1.35, -1.35], look: [-6.1, 1.42, -4.2] } };
  const mediaHigh: Frame = { eye: [-4.6, 0.85, -1.7], look: [-6.3, 1.75, -5.0], tall: { eye: [-5.45, 0.75, -1.4], look: [-6.1, 1.72, -4.6] } };
  area.doing({
    id: 'museum/media',
    label: '빛의 방에서 걷기',
    at: [MX, 0, MZ],
    reach: 2.6,
    places: [
      { at: [-5.75, 0, -3.8], heading: 0.12 },
      { at: [-6.45, 0, -3.8], heading: 0.22 },
    ],
    view: mediaView,
    line: '벽도 바닥도 모두 그림이에요. 발밑에서 빛이 퍼져요.',
    steps: [
      { label: '별 켜기', line: '벽 가득 별이 켜졌어요.', sound: 'sparkle', wait: 2.4, run: () => { Object.assign(goals, { stars: 1.25, waves: 0.05 }); mood = 'stars'; area.dim(0.12); } },
      { label: '파도 부르기', line: '파도가 발목까지 밀려왔다가 돌아가요.', sound: 'whoosh', wait: 3, run: () => { Object.assign(goals, { stars: 0.7, waves: 1 }); mood = 'waves'; } },
      {
        label: '별자리 잇기',
        game: constellation,
        line: '우리가 이은 별자리가 벽에 떠올랐어요.',
        sound: 'sparkle',
        wait: 5,
        run: (result) => {
          const order = (/^[0-8](,[0-8])*$/.test(result) ? result : '0,3,4,7,8').split(',').map(Number);
          order.forEach((k, i) => light.uDots.value[i].copy(dots[k]));
          light.uCount.value = order.length;
          light.uLink.value = 0;
          Object.assign(goals, { stars: 0.8, waves: 0.3, link: order.length + 0.6 });
          mood = 'link';
        },
      },
      { label: '꽃비 맞기', line: '별 사이로 꽃잎이 내려요. 봄을 먼저 만났어요.', clip: 'cheer', hearts: true, wait: 3, run: () => { Object.assign(goals, { petals: 1 }); mood = 'petals'; } },
    ],
    finish: '이 방에서는 시간이 조금 천천히 가요.',
    update: (_dt, step) => aim(step === 3 ? mediaHigh : mediaView),
    reset: () => {
      Object.assign(goals, { stars: 0.55, waves: 0.35, petals: 0, link: 0 });
      mood = 'stars';
      area.dim(1);
    },
  });
  area.onUpdate((dt, time) => {
    light.uTime.value = time;
    const k = 1 - Math.exp(-1.6 * dt);
    light.uStars.value += (goals.stars - light.uStars.value) * k;
    light.uWaves.value += (goals.waves - light.uWaves.value) * k;
    light.uPetals.value += (goals.petals - light.uPetals.value) * k;
    light.uLink.value = goals.link === 0 ? Math.max(0, light.uLink.value - dt * 6) : Math.min(goals.link, light.uLink.value + dt * 1.25);
    night.lerp(tones[mood], k);
    mediaLamp.color = `#${night.getHexString()}`;
  });

  // ───────── 천으로 지은 집 ─────────
  const cloth = { uGlow: { value: 0.16 }, uTint: { value: new Color('#f3b7a6') } };
  const house = new Mesh(
    fabricHouse(),
    new ShaderMaterial({
      uniforms: { ...air, ...cloth },
      transparent: true,
      depthWrite: false,
      side: DoubleSide,
      vertexShader: /* glsl */ `
varying vec3 vAt, vNormal2, vEye;
void main() {
  vAt = position;
  vNormal2 = normalize(normalMatrix * normal);
  vec4 view = modelViewMatrix * vec4(position, 1.0);
  vEye = normalize(-view.xyz);
  gl_Position = projectionMatrix * view;
}`,
      fragmentShader: /* glsl */ `
uniform float uRoomLamps, uGlow, uTime;
uniform vec3 uRoomSky, uTint;
varying vec3 vAt, vNormal2, vEye;
void main() {
  float face = abs(dot(normalize(vNormal2), vEye));
  vec2 weave = vAt.xy + vAt.zz * vec2(1.0, 0.3);
  float thread = 0.5 + 0.25 * sin(weave.x * 420.0) + 0.25 * sin(weave.y * 420.0);
  float fold = 0.5 + 0.5 * sin(weave.x * 9.0 + sin(vAt.y * 2.0 + uTime * 0.5) * 0.6);
  vec3 inside = vec3(1.0, 0.72, 0.42) * uGlow * (1.1 - 0.28 * vAt.y);
  vec3 color = uTint * (uRoomLamps * 0.62 + uRoomSky * 0.55 + 0.04) * (0.86 + 0.14 * fold) + inside;
  float alpha = 0.3 + 0.42 * pow(1.0 - face, 1.6) + 0.05 * thread + 0.12 * uGlow;
  gl_FragColor = vec4(color, min(alpha, 0.85));
  ${outputChunk}
}`,
    }),
  );
  house.renderOrder = 6;
  const seams = new LineSegments(fabricSeams(), new LineBasicMaterial({ color: '#c9705f', transparent: true, opacity: 0.8 }));
  seams.renderOrder = 7;
  area.put(house, 0, 0.07, -4.1);
  area.put(seams, 0, 0.07, -4.1);
  const houseLamp = area.lamp(0, 2.0, -3.7, { color: '#ffbe7d', power: 0.6, reach: 5 });
  const rooms = { 식탁: part('table'), 피아노: part('piano'), 책: part('books') };
  let homeLight = 0.16;
  let outside = '';
  const windowPane = area.canvas(0.84, 0.84, () => {}, { clear: true, detail: 260, glow: true });
  area.put(windowPane.mesh, -0.92, 1.5, -5.62, S);
  const wallArt = area.canvas(1.0, 0.75, () => {}, { clear: true, detail: 330 });
  area.put(wallArt.mesh, 0.62, 1.62, -5.6, S);
  const plate = area.canvas(1.2, 0.26, () => {}, { clear: true, detail: 340 });
  area.put(plate.mesh, 0, 2.27, -2.5, S);
  const viewOut: Scene = (context, w, h) => {
    context.clearRect(0, 0, w, h);
    if (!outside) return;
    const sky = context.createLinearGradient(0, 0, 0, h);
    const [top, low] = outside === '눈 덮인 숲' ? ['#a9c3dc', '#f3e6e0'] : outside === '마을 불빛' ? ['#1d2750', '#6a5078'] : ['#ffd6a4', '#ff9f7c'];
    sky.addColorStop(0, top);
    sky.addColorStop(1, low);
    context.fillStyle = sky;
    context.fillRect(0, 0, w, h);
    if (outside === '눈 덮인 숲') {
      for (let i = 0; i < 9; i++) {
        const x = w * (0.04 + i * 0.12);
        const s = h * (0.3 + wave(i + 2) * 0.3);
        context.fillStyle = i % 2 ? '#4f7a6a' : '#6b9484';
        context.beginPath();
        context.moveTo(x, h * 0.9 - s);
        context.lineTo(x + s * 0.24, h * 0.92);
        context.lineTo(x - s * 0.24, h * 0.92);
        context.fill();
      }
      context.fillStyle = '#fdfdfd';
      context.fillRect(0, h * 0.86, w, h * 0.14);
    } else if (outside === '마을 불빛') {
      for (let i = 0; i < 11; i++) {
        const x = (i / 11) * w;
        const s = h * (0.2 + wave(i + 5) * 0.32);
        context.fillStyle = '#141a36';
        context.fillRect(x, h - s, w / 10, s);
        context.fillStyle = '#ffd98c';
        for (let k = 0; k < 4; k++) if (wave(i * 4 + k) > 0.4) context.fillRect(x + w * (0.015 + (k % 2) * 0.04), h - s + h * (0.05 + Math.floor(k / 2) * 0.09), w * 0.02, h * 0.035);
      }
    } else {
      context.fillStyle = '#e9694a';
      context.beginPath();
      context.arc(w * 0.5, h * 0.56, h * 0.15, 0, 7);
      context.fill();
      context.fillStyle = '#4f86a0';
      context.fillRect(0, h * 0.6, w, h * 0.4);
      context.fillStyle = 'rgba(255, 224, 180, 0.8)';
      for (let i = 0; i < 6; i++) context.fillRect(w * (0.38 - i * 0.02), h * (0.65 + i * 0.05), w * (0.24 + i * 0.04), h * 0.012);
    }
    context.strokeStyle = '#c9705f';
    context.lineWidth = w * 0.03;
    context.strokeRect(0, 0, w, h);
    context.beginPath();
    context.moveTo(w / 2, 0);
    context.lineTo(w / 2, h);
    context.moveTo(0, h / 2);
    context.lineTo(w, h / 2);
    context.stroke();
  };
  const hang = (picture: CanvasImageSource | null) =>
    wallArt.redraw((context, w, h) => {
      context.fillStyle = '#b88f55';
      context.fillRect(0, 0, w, h);
      context.fillStyle = '#fbf4e6';
      context.fillRect(w * 0.035, h * 0.045, w * 0.93, h * 0.91);
      if (picture) {
        context.drawImage(picture, w * 0.05, h * 0.065, w * 0.9, h * 0.87);
        return;
      }
      plan(context, w, h);
    });
  /** 집을 그리는 밑그림 */
  const plan = (context: CanvasRenderingContext2D, w: number, h: number) => {
    context.strokeStyle = '#8a5a44';
    context.lineWidth = w * 0.014;
    context.lineJoin = 'round';
    context.beginPath();
    context.moveTo(w * 0.24, h * 0.82);
    context.lineTo(w * 0.24, h * 0.46);
    context.lineTo(w * 0.5, h * 0.2);
    context.lineTo(w * 0.76, h * 0.46);
    context.lineTo(w * 0.76, h * 0.82);
    context.closePath();
    context.moveTo(w * 0.44, h * 0.82);
    context.lineTo(w * 0.44, h * 0.6);
    context.lineTo(w * 0.56, h * 0.6);
    context.lineTo(w * 0.56, h * 0.82);
    context.stroke();
  };
  const emptyHouse = () => {
    // 비어 있는 판이 앞에 있으면 뒤의 천이 가려지므로 숨겨 둔다.
    for (const { mesh } of [windowPane, wallArt, plate]) mesh.visible = false;
    for (const thing of Object.values(rooms)) thing.visible = false;
    homeLight = 0.16;
    outside = '';
    windowPane.redraw((context, w, h) => viewOut(context, w, h, 0));
    wallArt.redraw(() => {});
    plate.redraw(() => {});
  };
  emptyHouse();
  const houseIn: Frame = { eye: [0.55, 1.42, -0.95], look: [0, 1.05, -4.4], tall: { eye: [0.1, 1.32, -1.35], look: [0, 1.12, -4.4] } };
  const houseOut: Frame = { eye: [1.3, 1.75, 1.6], look: [0, 1.35, -4.1], tall: { eye: [0.5, 1.6, 1.3], look: [0, 1.35, -4.1] } };
  area.doing({
    id: 'museum/house',
    label: '천으로 지은 집에 들어가기',
    at: [0, 0, -1.9],
    places: [
      { at: [0.38, 0.2, -4.3], heading: S, clip: 'sit' },
      { at: [-0.38, 0.2, -4.3], heading: S, clip: 'sit' },
    ],
    view: houseOut,
    line: '벽이 비치는 집이에요. 바늘과 실로 지었대요.',
    steps: [
      { label: '집 안에 불 켜기', line: '집 전체가 커다란 등불이 됐어요.', sound: 'ornament', wait: 3, run: () => { homeLight = 1; area.dim(0.55); } },
      {
        label: '우리 집 이야기하기',
        game: quiz({
          title: '우리가 살 집은',
          questions: [
            { text: '창밖에는 무엇이 보일까요?', options: ['해 뜨는 바다', '눈 덮인 숲', '마을 불빛'] },
            { text: '방 한가운데에는 무엇을 둘까요?', options: ['둥근 식탁', '작은 피아노', '책 더미와 스탠드'] },
            { text: '이 집의 규칙 하나는요?', options: ['늦잠은 같이 자기', '저녁은 마주 앉아 먹기', '싸워도 이불은 하나'] },
          ],
        }),
        line: (result) => (result.includes(', ') ? `우리 집의 규칙은 ‘${result.split(', ').at(-1)}’예요.` : '집 안에 살림이 생겼어요.'),
        sound: 'sparkle',
        hearts: true,
        wait: 3,
        run: (result) => {
          const [first = '', second = ''] = result.split(', ');
          outside = ['해 뜨는 바다', '눈 덮인 숲', '마을 불빛'].includes(first) ? first : '해 뜨는 바다';
          windowPane.redraw((context, w, h) => viewOut(context, w, h, 0));
          windowPane.mesh.visible = true;
          const kind = second.includes('피아노') ? '피아노' : second.includes('책') ? '책' : '식탁';
          for (const [name, thing] of Object.entries(rooms)) thing.visible = name === kind;
        },
      },
      {
        label: '우리 집 그리기',
        game: draw({ title: '우리가 살 집', guide: '지붕과 창문을 마음대로 그려요.', button: '벽에 걸기', colors: ['#8a5a44', '#c8574a', '#e0a458', '#5f8f6a', '#4f86a0'], sketch: plan }),
        line: '둘이 그린 집을 벽에 걸었어요.',
        sound: 'click',
        wait: 2.6,
        run: (result) => {
          hang(null);
          wallArt.mesh.visible = true;
          if (!result.startsWith('data:image/')) return;
          const picture = new Image();
          picture.onload = () => hang(picture);
          picture.src = result;
        },
      },
      {
        label: '문패 달기',
        game: write('문패에 적을 이름', '문패 달기'),
        line: (result) => `문패에 ‘${result}’라고 적었어요.`,
        sound: 'clack',
        wait: 3,
        run: (result) => {
          plate.mesh.visible = true;
          plate.redraw((context, w, h) => {
            context.fillStyle = '#8a5c3b';
            context.beginPath();
            context.roundRect(0, 0, w, h, h * 0.2);
            context.fill();
            context.fillStyle = '#fbf0d8';
            context.textAlign = 'center';
            context.textBaseline = 'middle';
            let size = h * 0.56;
            context.font = `${size}px 'Nanum Pen Script', cursive`;
            size *= Math.min(1, (w * 0.88) / context.measureText(result).width);
            context.font = `${size}px 'Nanum Pen Script', cursive`;
            context.fillText(result, w / 2, h * 0.54);
          });
        },
      },
    ],
    finish: '언젠가 진짜 문패를 달 날을 기다려요.',
    update: (_dt, step) => aim(step === 0 || step === 4 ? houseOut : houseIn),
    reset: () => {
      emptyHouse();
      area.dim(1);
    },
  });
  area.onUpdate((dt) => {
    cloth.uGlow.value += (homeLight - cloth.uGlow.value) * (1 - Math.exp(-2 * dt));
    houseLamp.power = 0.6 + cloth.uGlow.value * 5;
  });

  // ───────── 양 목판화 ─────────
  const inks: Record<string, string> = { '해돋이 주황': '#e08a4c', '동백 빨강': '#c4473d', '소나무 초록': '#5d8a63', '새벽 파랑': '#4f7f9c', '살구 분홍': '#eba793' };
  /** 민화풍의 양. blink는 눈을 감은 정도이다. */
  const sheep = (context: CanvasRenderingContext2D, x: number, y: number, s: number, wool: string, line: string, blink = 0, chew = 0) => {
    context.lineWidth = s * 0.028;
    context.strokeStyle = line;
    context.lineCap = context.lineJoin = 'round';
    context.fillStyle = line;
    for (const dx of [-0.3, -0.17, 0.16, 0.29]) {
      context.fillRect(x + s * dx - s * 0.028, y + s * 0.2, s * 0.056, s * 0.3);
    }
    context.fillStyle = wool;
    context.beginPath();
    for (let i = 0; i < 13; i++) {
      const a = (i / 13) * Math.PI * 2;
      const px = x + Math.cos(a) * s * 0.4;
      const py = y + Math.sin(a) * s * 0.24;
      context.moveTo(px + s * 0.12, py);
      context.arc(px, py, s * 0.12, 0, 7);
    }
    context.stroke();
    context.fill();
    context.beginPath();
    context.ellipse(x, y, s * 0.42, s * 0.26, 0, 0, 7);
    context.fill();
    for (let i = 0; i < 8; i++) {
      const px = x + s * (-0.3 + (i % 4) * 0.19);
      const py = y + s * (-0.09 + Math.floor(i / 4) * 0.17);
      context.beginPath();
      for (let k = 0; k <= 14; k++) context.lineTo(px + Math.cos(k * 0.62) * s * 0.006 * k, py + Math.sin(k * 0.62) * s * 0.006 * k);
      context.stroke();
    }
    const hx = x + s * 0.47;
    const hy = y - s * 0.25;
    context.fillStyle = '#f7e2c4';
    context.beginPath();
    context.ellipse(hx + s * 0.04, hy + s * 0.05, s * 0.14, s * 0.19, -0.35, 0, 7);
    context.fill();
    context.stroke();
    context.fillStyle = wool;
    context.beginPath();
    for (const [dx, dy] of [[-0.1, -0.12], [0, -0.17], [0.1, -0.13]]) {
      context.moveTo(hx + s * (dx + 0.08), hy + s * dy);
      context.arc(hx + s * dx, hy + s * dy, s * 0.08, 0, 7);
    }
    context.fill();
    context.stroke();
    // 말린 뿔과 귀
    context.beginPath();
    for (let k = 0; k <= 20; k++) context.lineTo(hx - s * 0.1 - Math.cos(k * 0.36) * s * 0.0055 * (22 - k), hy - s * 0.02 + Math.sin(k * 0.36) * s * 0.0055 * (22 - k));
    context.stroke();
    context.fillStyle = line;
    context.beginPath();
    context.ellipse(hx + s * 0.01, hy + s * 0.04, s * 0.018, s * 0.022 * (1 - blink) + 0.6, 0, 0, 7);
    context.ellipse(hx + s * 0.11, hy + s * 0.05, s * 0.016, s * 0.02 * (1 - blink) + 0.6, 0, 0, 7);
    context.fill();
    context.beginPath();
    context.moveTo(hx + s * 0.07, hy + s * (0.17 + chew * 0.012));
    context.quadraticCurveTo(hx + s * 0.1, hy + s * (0.2 + chew * 0.02), hx + s * 0.13, hy + s * 0.165);
    context.stroke();
  };
  const pine = (context: CanvasRenderingContext2D, x: number, y: number, s: number) => {
    context.strokeStyle = '#6b4530';
    context.lineWidth = s * 0.07;
    context.lineCap = 'round';
    context.beginPath();
    context.moveTo(x, y);
    context.bezierCurveTo(x - s * 0.24, y - s * 0.4, x + s * 0.2, y - s * 0.6, x + s * 0.02, y - s * 1.05);
    context.stroke();
    for (const [dx, dy, r] of [[0, -1.12, 0.36], [-0.34, -0.82, 0.28], [0.32, -0.68, 0.28]] as const) {
      context.fillStyle = '#4c7d62';
      context.beginPath();
      context.ellipse(x + s * dx, y + s * dy, s * r, s * r * 0.48, 0, 0, 7);
      context.fill();
      context.strokeStyle = '#2f5a48';
      context.lineWidth = s * 0.014;
      context.beginPath();
      for (let k = 0; k < 9; k++) {
        const a = Math.PI + (k / 8) * Math.PI;
        context.moveTo(x + s * dx, y + s * (dy + 0.12));
        context.lineTo(x + s * dx + Math.cos(a) * s * r * 0.9, y + s * dy + Math.sin(a) * s * r * 0.42);
      }
      context.stroke();
    }
  };
  const scroll = (moon: boolean): Scene => (context, w, h, t) => {
    context.fillStyle = moon ? '#e3dcc6' : '#f6ead0';
    context.fillRect(0, 0, w, h);
    context.fillStyle = moon ? '#f8f1d8' : '#d4553f';
    context.beginPath();
    context.arc(w * (moon ? 0.68 : 0.3), h * 0.17, w * 0.13, 0, 7);
    context.fill();
    if (moon) {
      context.strokeStyle = '#a89a78';
      context.lineWidth = 2;
      context.stroke();
    }
    context.strokeStyle = moon ? '#6f8fa3' : '#d8886a';
    context.lineWidth = w * 0.014;
    for (let i = 0; i < 3; i++) {
      const x = w * (0.25 + i * 0.26 + Math.sin(t * 0.2 + i) * 0.02);
      const y = h * (0.3 + (i % 2) * 0.06);
      context.beginPath();
      context.arc(x, y, w * 0.05, Math.PI * 0.8, Math.PI * 2.1);
      context.arc(x + w * 0.09, y + h * 0.006, w * 0.04, Math.PI * 1.1, Math.PI * 2.3);
      context.stroke();
    }
    pine(context, w * (moon ? 0.2 : 0.8), h * 0.86, h * 0.3);
    context.fillStyle = moon ? '#7f9aa0' : '#8fb08c';
    context.beginPath();
    context.ellipse(w * 0.5, h * 0.95, w * 0.75, h * 0.14, 0, 0, 7);
    context.fill();
    const blink = Math.sin(t * 0.9 + (moon ? 1 : 0)) > 0.96 ? 1 : 0;
    sheep(context, w * 0.42, h * 0.7, w * 0.62, '#fffaf0', '#3a2c2a', blink, Math.sin(t * 5) * 0.5 + 0.5);
    sheep(context, w * 0.66, h * 0.86, w * 0.36, moon ? '#e9e4dc' : '#fbeedb', '#3a2c2a', 0, Math.sin(t * 6 + 1) * 0.5 + 0.5);
  };
  const scrolls = [false, true].map((moon, i) => {
    const board = area.canvas(0.78, 1.38, (context, w, h) => scroll(moon)(context, w, h, 0), { detail: 300 });
    area.put(board.mesh, -8.915, 1.68, i === 0 ? 5.8 : 2.6, E);
    return board;
  });
  let colors = ['#e08a4c', '#4f7f9c'];
  let strength = 1;
  /** 목판으로 찍은 양 한 장 */
  const printed: Scene = (context, w, h) => {
    context.fillStyle = '#fbf3e0';
    context.fillRect(0, 0, w, h);
    context.globalAlpha = 0.55 + 0.45 * strength;
    const sky = context.createLinearGradient(0, 0, 0, h);
    sky.addColorStop(0, colors[1] ?? colors[0]);
    sky.addColorStop(1, '#fbf3e0');
    context.fillStyle = sky;
    context.fillRect(w * 0.06, h * 0.07, w * 0.88, h * 0.86);
    context.fillStyle = colors[0];
    context.beginPath();
    context.arc(w * 0.72, h * 0.3, h * 0.15, 0, 7);
    context.fill();
    context.fillStyle = colors[0];
    context.beginPath();
    context.ellipse(w * 0.5, h * 0.92, w * 0.42, h * 0.13, 0, Math.PI, Math.PI * 2);
    context.fill();
    sheep(context, w * 0.4, h * 0.6, w * 0.46, '#fffaf0', '#33272a', 0);
    context.globalAlpha = 1;
    // 고르게 눌리지 않은 곳은 종이가 드러난다.
    context.fillStyle = 'rgba(251, 243, 224, 0.75)';
    for (let i = 0; i < (1 - strength) * 90; i++) context.fillRect(wave(i + 3) * w, wave(i * 2.2) * h, w * 0.02 * wave(i * 5), h * 0.012);
    context.strokeStyle = '#33272a';
    context.lineWidth = w * 0.01;
    context.strokeRect(w * 0.06, h * 0.07, w * 0.88, h * 0.86);
    context.fillStyle = '#c4473d';
    context.fillRect(w * 0.82, h * 0.78, w * 0.08, h * 0.1);
    context.fillStyle = '#fbf3e0';
    context.font = `${h * 0.075}px 'Gowun Batang', serif`;
    context.textAlign = 'center';
    context.fillText('양', w * 0.86, h * 0.855);
  };
  const blank: Draw = (context, w, h) => {
    context.fillStyle = '#fbf3e0';
    context.fillRect(0, 0, w, h);
  };
  const paper = area.canvas(0.6, 0.48, blank, { detail: 460 });
  const slope = Math.atan2(0.2, 0.5);
  const sheet_ = new Group();
  sheet_.applyMatrix4(new Matrix4().makeBasis(new Vector3(0, 0, -1), new Vector3(-Math.cos(slope), Math.sin(slope), 0), new Vector3(Math.sin(slope), Math.cos(slope), 0)).setPosition(-7.015, 0.897, 4.2));
  sheet_.add(paper.mesh);
  area.group.add(sheet_);
  const framed = area.canvas(1.14, 0.94, blank, { detail: 330 });
  area.put(framed.mesh, -8.9, 1.74, 4.2, E);
  const press = pivot(-7.0, 0.74, 4.92, 'press');
  let pressed = -1;
  /** 목판을 옆에서 들어 올려 종이 위에 덮는다. t는 0이면 옆자리, 1이면 종이 위이다. */
  const stampAt = (t: number, y = 0) => {
    press.position.set(-7.0 - 0.012 * t, 0.74 + 0.185 * t + y, 4.92 - 0.72 * t);
    press.rotation.z = -slope * t;
  };
  const sheepView: Frame = { eye: [-4.55, 1.75, 3.35], look: [-7.65, 1.05, 4.2], tall: { eye: [-4.75, 1.62, 4.05], look: [-7.75, 1.12, 4.2] } };
  const tableView: Frame = { eye: [-5.7, 1.72, 3.75], look: [-7.2, 0.95, 4.2], tall: { eye: [-5.55, 1.75, 4.1], look: [-7.35, 1.02, 4.2] } };
  const wallView: Frame = { eye: [-5.1, 1.7, 4.9], look: [-8.4, 1.35, 4.15], tall: { eye: [-5.0, 1.6, 4.25], look: [-8.3, 1.42, 4.2] } };
  const scrollView: Frame = { eye: [-6.55, 1.6, 6.0], look: [-8.9, 1.5, 5.65], tall: { eye: [-6.3, 1.6, 5.85], look: [-8.9, 1.52, 5.78] } };
  area.doing({
    id: 'museum/sheep',
    label: '양 목판화 찍기',
    at: [-7.0, 0, 4.2],
    reach: 2.2,
    places: [
      { at: [-7.92, 0, 3.8], heading: E },
      { at: [-7.92, 0, 4.6], heading: E },
    ],
    view: sheepView,
    line: '양의 해를 맞아, 민화 속 양을 목판으로 찍어 볼 수 있어요.',
    steps: [
      { label: '옛 그림 속 양 보기', line: '소나무 아래에서 양이 눈을 껌벅였어요.', wait: 4.5 },
      {
        label: '물감 고르기',
        game: mix('어떤 색으로 찍을까요?', '색을 두 가지 골라요. 처음 색은 해, 다음 색은 하늘이에요.', Object.entries(inks).map(([name, color]) => ({ name, color })), 2, '목판에 바르기'),
        line: (result) => (inks[result.split(', ')[0]] ? `${josa(result.replace(', ', ' 옆에 '), '을/를')} 발랐어요.` : '목판에 물감을 발랐어요.'),
        clip: 'reach',
        sound: 'pour',
        wait: 1.8,
        run: (result) => {
          const chosen = result.split(', ').flatMap((name) => inks[name] ?? []);
          colors = [chosen[0] ?? '#e08a4c', chosen[1] ?? chosen[0] ?? '#4f7f9c'];
        },
      },
      {
        label: '목판 누르기',
        game: timing({ title: '목판 누르기', guide: '힘이 고르게 실릴 때 꾹 눌러요.', button: '꾹', rounds: 3 }),
        line: (result) => (result.startsWith('3') ? '선이 하나도 끊기지 않고 찍혔어요.' : '군데군데 종이가 비쳐서 더 정다워요.'),
        clip: 'push',
        sound: 'thud',
        wait: 3.4,
        run: (result) => {
          strength = /^[0-3]\/3$/.test(result) ? 0.4 + Number(result[0]) * 0.2 : 0.9;
          pressed = 0;
        },
      },
      { label: '액자에 걸기', line: '세상에 한 장뿐인 양이에요.', sound: 'click', hearts: true, wait: 3, run: () => framed.redraw((context, w, h) => printed(context, w, h, 0)) },
      { label: '새해 인사 나누기', line: '양처럼 순하고 포근한 한 해가 되기를 바라요.', clip: 'bow', wait: 3 },
    ],
    finish: '둘이 찍은 양이 옛 그림들 사이에 걸렸어요.',
    update: (_dt, step, since) => aim(step === 1 && since < 4.4 ? scrollView : step === 2 || step === 3 ? tableView : step === 4 ? wallView : sheepView),
    reset: () => {
      pressed = -1;
      stampAt(0);
      paper.redraw(blank);
      framed.redraw(blank);
    },
  });
  let drawn = 0;
  area.onUpdate((dt, time) => {
    if (pressed >= 0 && pressed < 4) {
      const was = pressed;
      pressed += dt;
      if (was < 1.3 && pressed >= 1.3) paper.redraw((context, w, h) => printed(context, w, h, 0));
      const there = ease(pressed / 0.9) - ease((pressed - 1.9) / 1);
      stampAt(there, 0.2 * Math.sin(there * Math.PI) + (pressed > 0.9 && pressed < 1.9 ? 0.03 * Math.abs(Math.sin((pressed - 0.9) * Math.PI * 2)) : 0));
    }
    drawn += dt;
    const at = area.local(area.stage.motion.position);
    if (drawn < 0.22 || at.x > -3 || at.z < 0.5) return;
    drawn = 0;
    scrolls.forEach(({ redraw }, i) => redraw((context, w, h) => scroll(i === 1)(context, w, h, time)));
  });

  // ───────── 금관과 왕비의 옷장 ─────────
  const crown = pivot(6.35, 0.87, 2.05, 'crown');
  const dress = pivot(7.75, 0.12, 0.45, 'silk', 'over', 'lace');
  const glass = new Mesh(glassBox(0.66, 0.7, 0.66), tune(new MeshStandardMaterial({ color: '#dff0f2', roughness: 0.05, metalness: 0, transparent: true, opacity: 0.13, depthWrite: false, envMapIntensity: 1.6 }), undefined, 'plain'));
  glass.renderOrder = 8;
  area.put(glass, 6.35, 0.74, 2.05);
  const crownLamp = area.lamp(6.1, 2.3, 2.9, { color: '#ffe2ae', power: 2.2, reach: 4.5 });
  const cloths: Record<string, [string, string]> = {
    '새벽 하늘빛': ['#e6eef5', '#8fb1cf'],
    '살구 분홍': ['#fbeae0', '#e8a48f'],
    '솔잎 초록': ['#f0f2e2', '#6f9a7c'],
    '첫 해의 금빛': ['#fbf1d6', '#dba94c'],
  };
  const dye = (name: string, color: string) =>
    part(name).traverse((node) => {
      if (!(node instanceof Mesh)) return;
      const paint = node.geometry.getAttribute('color');
      const { r, g, b } = new Color(color);
      for (let i = 0; i < paint.count; i++) paint.setXYZ(i, r, g, b);
      paint.needsUpdate = true;
    });
  let hue = '새벽 하늘빛';
  let next = hue;
  const wear = (name: string) => {
    hue = name;
    dye('silk', cloths[name][0]);
    dye('over', cloths[name][1]);
  };
  wear(hue);
  const sparks = new InstancedMesh(new PlaneGeometry(0.05, 0.05), new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    toneMapped: false,
    vertexShader: 'varying vec2 vAt; void main() { vAt = uv - 0.5; vec4 c = modelViewMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0); float s = length(instanceMatrix[0].xyz); gl_Position = projectionMatrix * (c + vec4(position.xy * s, 0.0, 0.0)); }',
    fragmentShader: 'varying vec2 vAt; void main() { float r = length(vAt) * 2.0; float ray = max(0.0, 1.0 - abs(vAt.x * vAt.y) * 260.0) * max(0.0, 1.0 - r); gl_FragColor = vec4(vec3(1.0, 0.86, 0.5) * (ray + 0.7 * pow(max(0.0, 1.0 - r), 3.0)), 1.0); }',
  }), 14);
  sparks.frustumCulled = false;
  sparks.renderOrder = 9;
  area.put(sparks, 6.35, 1.1, 2.05);
  let shining = 0;
  let shone = 0;
  let turning = 0;
  /** 두 사람의 머리에 씌운 종이 왕관 */
  const worn: Object3D[] = [];
  const paperCrown = (): Group => {
    const group = new Group();
    const band = new Mesh(crownShape(), tune(new MeshStandardMaterial({ color: '#f2c14e', roughness: 0.55, metalness: 0.15, side: DoubleSide }), undefined, 'plain'));
    group.add(band);
    return group;
  };
  const crownBoth = () => {
    const { me, partner } = area.stage;
    for (const avatar of [me, partner?.avatar]) {
      const head = avatar?.group.getObjectByName('head');
      if (!avatar || !head) continue;
      const hat = paperCrown();
      avatar.group.updateWorldMatrix(true, true);
      const at = head.getWorldPosition(new Vector3());
      hat.position.set(at.x, avatar.group.position.y + 1.315, at.z);
      hat.rotation.y = avatar.group.rotation.y;
      area.group.parent?.add(hat);
      hat.updateWorldMatrix(true, true);
      head.attach(hat);
      hat.traverse((node) => (node.layers.mask = head.layers.mask));
      worn.push(hat);
    }
  };
  const uncrown = () => {
    for (const hat of worn.splice(0)) {
      hat.removeFromParent();
      hat.traverse((node) => {
        if (!(node instanceof Mesh)) return;
        node.geometry.dispose();
        (node.material as MeshStandardMaterial).dispose();
      });
    }
  };
  const crownView: Frame = { eye: [5.35, 1.5, 4.3], look: [6.0, 1.0, 1.5], tall: { eye: [5.45, 1.45, 4.75], look: [5.82, 1.05, 1.5] } };
  const crownNear: Frame = { eye: [5.6, 1.4, 3.6], look: [6.12, 1.05, 1.7], tall: { eye: [5.75, 1.38, 3.9], look: [6.05, 1.08, 1.7] } };
  const dressView: Frame = { eye: [6.0, 1.45, 3.6], look: [7.25, 0.95, 0.5], tall: { eye: [7.0, 1.35, 4.3], look: [7.55, 0.98, 0.5] } };
  const facesView: Frame = { eye: [6.45, 1.55, 3.6], look: [5.55, 1.1, 1.2], tall: { eye: [6.3, 1.5, 3.9], look: [5.55, 1.15, 1.15] } };
  const leaf = (t: number): [number, number] => {
    // 금관에 돋은 새싹: 줄기에서 양쪽으로 잎이 말려 올라간다.
    const a = t * Math.PI * 2;
    const x = Math.sin(a);
    return [0.5 + 0.46 * Math.sign(x) * Math.abs(x) ** 0.8 * (0.62 + 0.38 * Math.cos(2 * a)), 0.5 - 0.48 * Math.cos(a) + 0.1 * Math.sin(3 * a) ** 2];
  };
  area.doing({
    id: 'museum/crown',
    label: '금관과 왕비의 옷장 보기',
    at: [5.9, 0, 1.7],
    reach: 2.1,
    places: [
      { at: [5.95, 0, 1.08], heading: 0.35 },
      { at: [5.2, 0, 1.25], heading: 0.8 },
    ],
    view: crownView,
    line: '유리장 안에 새싹이 돋은 금관이 있어요.',
    steps: [
      { label: '금관에 불 비추기', line: '금빛 새싹이 돌아가며 반짝여요.', sound: 'sparkle', wait: 3.2, run: () => { area.dim(0.42); shining = 1; } },
      {
        label: '새싹 무늬 따라 그리기',
        game: trace('새싹 무늬 따라 그리기', '금관에 돋은 잎을 손끝으로 따라가요.', '다 그렸어요', leaf, '#d8a13c'),
        line: (result) => (Number(result) >= 70 ? '손끝이 장인처럼 섬세해요.' : '조금 삐뚤어도 우리 새싹이에요.'),
        sound: 'ornament',
        wait: 2.4,
        run: () => (shining = 2),
      },
      {
        label: '드레스 빛깔 고르기',
        game: choose('왕비가 새해 첫날 입을 드레스는?', Object.entries(cloths).map(([name, [, color]]) => ({ name, color }))),
        line: (result) => `${josa(cloths[result] ? result : '첫 해의 금빛', '으로/로')} 갈아입은 드레스가 한 바퀴 돌아요.`,
        sound: 'whoosh',
        wait: 4.2,
        run: (result) => {
          next = cloths[result] ? result : '첫 해의 금빛';
          turning = 0.001;
          area.dim(0.8);
        },
      },
      { label: '종이 왕관 쓰기', line: '오늘은 둘 다 이 미술관의 주인공이에요.', sound: 'sparkle', hearts: true, wait: 2, run: () => { uncrown(); crownBoth(); } },
      { label: '왕관 쓰고 손 흔들기', line: '왕비님, 새해 복 많이 받으세요.', clip: 'wave', hearts: true, wait: 2.4 },
    ],
    finish: '종이 왕관은 돌려주고, 마음만 가져가요.',
    update: (_dt, step) => aim(step === 0 ? crownView : step < 3 ? crownNear : step === 3 ? dressView : facesView),
    reset: () => {
      shining = turning = 0;
      dress.rotation.y = 0;
      uncrown();
      wear('새벽 하늘빛');
      area.dim(1);
    },
  });
  const place = new Matrix4();
  area.onUpdate((dt, time) => {
    shone += ((shining > 0 ? 1 : 0) - shone) * (1 - Math.exp(-2 * dt));
    crownLamp.power = 2.2 + shone * 5;
    crown.rotation.y += dt * (0.08 + 0.5 * shone);
    sparks.visible = shone > 0.02;
    if (sparks.visible) {
      for (let i = 0; i < sparks.count; i++) {
        const a = i * 2.4 + crown.rotation.y;
        const life = Math.sin(time * (1.4 + wave(i) * 1.6) + i * 1.9);
        const size = Math.max(0, life) ** 2 * (0.7 + wave(i * 3) * 1.3) * shone * (shining === 2 ? 1.5 : 1);
        place.makeScale(size, size, size).setPosition(Math.cos(a) * 0.17, -0.1 + wave(i * 7) * 0.24, Math.sin(a) * 0.17);
        sparks.setMatrixAt(i, place);
      }
      sparks.instanceMatrix.needsUpdate = true;
    }
    if (turning <= 0) return;
    turning += dt / 3.6;
    const t = ease(turning);
    dress.rotation.y = t * Math.PI * 2;
    // 뒷모습일 때 빛깔을 바꾼다.
    if (t > 0.5 && hue !== next) wear(next);
    if (turning >= 1) {
      turning = 0;
      dress.rotation.y = 0;
    }
  });
  area.bench({ id: 'museum-bench-2', label: '드레스를 보며 쉬기', seats: [[3.45, 4.54], [3.45, 5.26]], y: 0.42, heading: E, view: 1.0, distance: 3.2 });

  // ───────── 둥근 빛이 내려오는 방 ─────────
  const QX = 6.1;
  const QZ = -3.7;
  const beam = { uPower: { value: 0.45 }, uTime: light.uTime };
  const cone = new Mesh(
    new CylinderGeometry(0.86, 1.32, 4.4, 36, 1, true),
    new ShaderMaterial({
      transparent: true,
      depthWrite: false,
      side: DoubleSide,
      blending: AdditiveBlending,
      toneMapped: false,
      uniforms: { ...beam, uNoise: air.uNoise },
      vertexShader: 'varying vec3 vN, vE; varying vec2 vAt; void main() { vAt = uv; vN = normalize(normalMatrix * normal); vec4 v = modelViewMatrix * vec4(position, 1.0); vE = normalize(-v.xyz); gl_Position = projectionMatrix * v; }',
      fragmentShader: /* glsl */ `
uniform float uPower, uTime;
uniform sampler2D uNoise;
varying vec3 vN, vE;
varying vec2 vAt;
void main() {
  float edge = pow(abs(dot(normalize(vN), vE)), 1.7);
  float dust = texture2D(uNoise, vec2(vAt.x * 2.0 + uTime * 0.006, vAt.y * 0.8 + uTime * 0.012)).r;
  gl_FragColor = vec4(vec3(1.0, 0.9, 0.72) * edge * (0.12 + 0.88 * pow(vAt.y, 1.3)) * (0.55 + 0.9 * dust) * uPower * 0.62, 1.0);
}`,
    }),
  );
  cone.renderOrder = 10;
  area.put(cone, QX, 2.23, QZ);
  const ripple = { uRipple: { value: 0 } };
  const pool = new Mesh(
    new CircleGeometry(1.37, 40).rotateX(-Math.PI / 2),
    tune(
      new MeshStandardMaterial({ color: '#2c3a42', roughness: 0.06, transparent: true, opacity: 0.86, envMapIntensity: 1.1 }),
      (shader) => {
        Object.assign(shader.uniforms, ripple);
        shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vPool;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  vPool = position.xz;');
        shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vPool;\nuniform float uTime, uRipple;').replace(
          '#include <normal_fragment_maps>',
          `float far_ = length(vPool);
  float ring_ = sin(far_ * 26.0 - uTime * 4.2) * exp(-far_ * 1.4) * (0.35 + uRipple);
  normal = normalize(normal + vec3(vPool.x, 0.0, vPool.y) / max(far_, 0.05) * ring_ * 0.2);`,
        ).replace('#include <opaque_fragment>', `outgoingLight += vec3(1.0, 0.88, 0.66) * (smoothstep(1.35, 0.2, far_) * 0.05 + pow(max(ring_, 0.0), 2.0) * 0.5) * (0.4 + uRipple);\n#include <opaque_fragment>`);
      },
      'museum-pool',
    ),
  );
  pool.renderOrder = 5;
  area.put(pool, QX, 0.07, QZ);
  const count = 12;
  const lamps = new InstancedMesh(new CylinderGeometry(0.052, 0.06, 0.05, 14), new MeshBasicMaterial({ toneMapped: false }), count);
  const lit = Array.from({ length: count }, () => 1);
  for (let i = 0; i < count; i++) {
    // 북쪽(두 사람 앞)에서 시작해서 시계 방향으로 돈다.
    const a = -Math.PI / 2 + ((i + 0.5) / count) * Math.PI * 2;
    lamps.setMatrixAt(i, place.makeTranslation(Math.cos(a) * 1.43, 0.115, Math.sin(a) * 1.43));
    lamps.setColorAt(i, new Color('#ffd9a0'));
  }
  area.put(lamps, QX, 0, QZ);
  const quietLamp = area.lamp(QX, 2.7, QZ + 0.7, { color: '#fff0d6', power: 3, reach: 6 });
  let quiet = -1;
  let bright = 0.45;
  const MINUTE = 60;
  const quietView: Frame = { eye: [7.6, 1.75, -1.25], look: [6.0, 1.15, -4.7], tall: { eye: [6.35, 1.6, -1.3], look: [6.1, 1.3, -4.9] } };
  const quietNear: Frame = { eye: [7.25, 1.4, -3.1], look: [6.05, 1.0, -5.6], tall: { eye: [6.5, 1.3, -2.6], look: [6.1, 1.08, -5.6] } };
  area.doing({
    id: 'museum/quiet',
    label: '둥근 빛 아래 앉기',
    at: [6.1, 0, -5.2],
    reach: 2.8,
    places: [
      { at: [6.46, 0.42, -5.75], heading: S, clip: 'sit' },
      { at: [5.74, 0.42, -5.75], heading: S, clip: 'sit' },
    ],
    view: quietView,
    line: '이 방에서는 목소리를 낮춰요. 물 위로 둥근 빛이 내려와요.',
    steps: [
      { label: '숨 고르기', line: '천천히 들이쉬고, 더 천천히 내쉬어요.', sound: 'bell', wait: 4, run: () => { bright = 1; area.dim(0.35, 3); } },
      { label: '1분 동안 말 아끼기', line: '이제 1분이에요. 둘레의 불이 하나씩 꺼지면 끝나요.', wait: MINUTE + 1, run: () => (quiet = 0) },
      {
        label: '첫마디 나누기',
        game: quiz({
          title: '1분이 지났어요',
          questions: [
            { text: '가장 크게 들린 것은 무엇이었나요?', options: ['내 숨소리', '물결 소리', '옆 사람의 기척', '아무 소리도 없었어요'] },
            { text: '지금 하고 싶은 말은요?', options: ['고마워요', '좋아해요', '올해도 잘 부탁해요', '배고파요'] },
          ],
        }),
        line: (result) => (result.includes(', ') ? `조용한 방에서 나온 첫마디는 “${result.split(', ').at(-1)}”였어요.` : '조용한 방에서 첫마디를 나눴어요.'),
        hearts: true,
        sound: 'ornament',
        wait: 2.6,
        run: () => (quiet = -1),
      },
    ],
    finish: '말을 아끼니 옆 사람이 더 잘 보여요.',
    update: (_dt, step, since) => aim(step === 2 ? between(quietNear, quietView, ease(since / 40)) : step === 3 ? quietNear : quietView),
    reset: () => {
      quiet = -1;
      bright = 0.45;
      area.dim(1);
    },
  });
  const warm = new Color('#ffd9a0');
  const ash = new Color('#2c2723');
  const tint = new Color();
  area.onUpdate((dt, time) => {
    const k = 1 - Math.exp(-1.4 * dt);
    beam.uPower.value += (bright * (1 + 0.08 * Math.sin(time * 0.8)) - beam.uPower.value) * k;
    quietLamp.power = 1.5 + beam.uPower.value * 7;
    ripple.uRipple.value += ((quiet >= 0 ? 1 : 0.25) - ripple.uRipple.value) * k;
    if (quiet >= 0) {
      const was = quiet;
      quiet += dt;
      if (was < MINUTE && quiet >= MINUTE) sound.bell(0.6);
    }
    let changed = false;
    for (let i = 0; i < count; i++) {
      const goal = quiet >= 0 && quiet > ((i + 1) * MINUTE) / count ? 0 : 1;
      if (Math.abs(goal - lit[i]) < 0.004) continue;
      lit[i] += (goal - lit[i]) * (1 - Math.exp(-2.2 * dt));
      lamps.setColorAt(i, tint.copy(ash).lerp(warm, lit[i]));
      changed = true;
    }
    if (changed && lamps.instanceColor) lamps.instanceColor.needsUpdate = true;
  });
};

/** 빛의 방의 벽 넷과 바닥. at은 [벽을 따라간 거리, 높이, 바닥이면 1]이다. */
function lightRoom(): BufferGeometry {
  const [x0, x1, z0, z1, top] = [-8.985, -3.215, -6.485, -1.115, 4.29];
  const position: number[] = [];
  const at: number[] = [];
  const quad = (a: number[], b: number[], c: number[], d: number[], flat: (p: number[]) => number[]) => {
    for (const p of [a, b, c, a, c, d]) {
      position.push(...p);
      at.push(...flat(p));
    }
  };
  const cx = (x0 + x1) / 2;
  const cz = (z0 + z1) / 2;
  const north = (p: number[]) => [p[0] - cx, p[1], 0];
  const south = (p: number[]) => [cx - p[0], p[1], 0];
  const west = (p: number[]) => [cz - p[2], p[1], 0];
  const east = (p: number[]) => [p[2] - cz, p[1], 0];
  quad([x0, 0, z0], [x1, 0, z0], [x1, top, z0], [x0, top, z0], north);
  quad([x1, 0, z1], [x0, 0, z1], [x0, top, z1], [x1, top, z1], south);
  quad([x0, 0, z1], [x0, 0, z0], [x0, top, z0], [x0, top, z1], west);
  // 동쪽 벽에는 드나드는 문이 있다.
  const [d0, d1, high] = [-2.9, -1.6, 2.55];
  quad([x1, 0, z0], [x1, 0, d0], [x1, top, d0], [x1, top, z0], east);
  quad([x1, high, d0], [x1, high, d1], [x1, top, d1], [x1, top, d0], east);
  quad([x1, 0, d1], [x1, 0, z1], [x1, top, z1], [x1, top, d1], east);
  quad([x0, 0.012, z1], [x1, 0.012, z1], [x1, 0.012, z0], [x0, 0.012, z0], (p) => [p[0] + 6.1, p[2] + 3.8, 1]);
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(new Float32Array(position), 3));
  geometry.setAttribute('at', new BufferAttribute(new Float32Array(at), 3));
  return geometry;
}

/** 집의 반 너비, 반 깊이, 벽 높이, 용마루 높이, 문의 반 너비와 높이 */
const HOUSE = { x: 1.68, z: 1.5, wall: 2.05, ridge: 2.95, door: 0.98, gate: 1.95 };

/** 천으로 지은 집의 벽과 지붕. 앞은 문만큼 트여 있다. */
function fabricHouse(): BufferGeometry {
  const { x, z, wall, ridge, door, gate } = HOUSE;
  const p: number[] = [];
  const face = (...points: number[][]) => {
    for (let i = 1; i < points.length - 1; i++) p.push(...points[0], ...points[i], ...points[i + 1]);
  };
  face([-x, 0, -z], [x, 0, -z], [x, wall, -z], [0, ridge, -z], [-x, wall, -z]);
  face([-x, 0, z], [-x, 0, -z], [-x, wall, -z], [-x, wall, z]);
  face([x, 0, -z], [x, 0, z], [x, wall, z], [x, wall, -z]);
  face([-x, wall, z], [0, ridge, z], [0, ridge, -z], [-x, wall, -z]);
  face([x, wall, z], [x, wall, -z], [0, ridge, -z], [0, ridge, z]);
  face([-x, 0, z], [-door, 0, z], [-door, gate, z], [-x, wall, z]);
  face([door, 0, z], [x, 0, z], [x, wall, z], [door, gate, z]);
  face([-x, wall, z], [-door, gate, z], [door, gate, z], [x, wall, z], [0, ridge, z]);
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(new Float32Array(p), 3));
  geometry.computeVertexNormals();
  return geometry;
}

/** 천의 솔기와 창, 문을 나타내는 실 */
function fabricSeams(): BufferGeometry {
  const { x, z, wall, ridge, door, gate } = HOUSE;
  const p: number[] = [];
  const line = (...points: number[][]) => {
    for (let i = 0; i < points.length - 1; i++) p.push(...points[i], ...points[i + 1]);
  };
  for (const s of [-1, 1]) {
    line([-x, 0, s * z], [-x, wall, s * z], [0, ridge, s * z], [x, wall, s * z], [x, 0, s * z]);
    line([s * x, wall, -z], [s * x, wall, z]);
    line([s * x, 0, -z], [s * x, 0, z]);
    line([s * x, 0.9, -0.5], [s * x, 1.65, -0.5], [s * x, 1.65, 0.5], [s * x, 0.9, 0.5], [s * x, 0.9, -0.5]);
    line([s * x, 0.9, 0], [s * x, 1.65, 0]);
    line([s * x, 1.275, -0.5], [s * x, 1.275, 0.5]);
    for (let i = 1; i < 6; i++) line([s * x, wall, -z + i * 0.5], [0, ridge, -z + i * 0.5]);
  }
  line([0, ridge, -z], [0, ridge, z]);
  line([-door, 0, z], [-door, gate, z], [door, gate, z], [door, 0, z]);
  line([-x, 0, -z], [x, 0, -z]);
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(new Float32Array(p), 3));
  return geometry;
}

/** 진열장의 유리. 아래는 비어 있다. */
function glassBox(w: number, tall: number, d: number): BufferGeometry {
  const [x, z] = [w / 2, d / 2];
  const p: number[] = [];
  const quad = (a: number[], b: number[], c: number[], e: number[]) => p.push(...a, ...b, ...c, ...a, ...c, ...e);
  quad([-x, 0, z], [x, 0, z], [x, tall, z], [-x, tall, z]);
  quad([x, 0, z], [x, 0, -z], [x, tall, -z], [x, tall, z]);
  quad([-x, 0, -z], [-x, 0, z], [-x, tall, z], [-x, tall, -z]);
  quad([-x, tall, z], [x, tall, z], [x, tall, -z], [-x, tall, -z]);
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(new Float32Array(p), 3));
  geometry.computeVertexNormals();
  return geometry;
}

/** 종이를 오려 둥글게 만 왕관 */
function crownShape(): BufferGeometry {
  const sides = 40;
  const p: number[] = [];
  const at = (i: number, y: number, r: number) => {
    const a = (i / sides) * Math.PI * 2;
    return [Math.sin(a) * r, y, Math.cos(a) * r];
  };
  const high = (i: number) => 0.075 + 0.075 * (1 - Math.abs(((i / 5) % 2) - 1));
  for (let i = 0; i < sides; i++) {
    const [a, b] = [at(i, 0, 0.205), at(i + 1, 0, 0.205)];
    const [c, d] = [at(i + 1, high(i + 1), 0.225), at(i, high(i), 0.225)];
    p.push(...a, ...b, ...c, ...a, ...c, ...d);
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(new Float32Array(p), 3));
  geometry.computeVertexNormals();
  return geometry;
}
