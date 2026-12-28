import { h } from './dom';

export interface MiniMark {
  x: number;
  z: number;
  kind: 'partner' | 'car' | 'spot' | 'door' | 'goal';
}

export interface MiniScene {
  /** 위에서 내려다본 그림과 그 그림이 덮는 범위 [x 최소, x 최대, z 최소, z 최대] */
  picture: HTMLCanvasElement;
  rect: readonly [number, number, number, number];
  /** 화면에 담는 반지름(m) */
  reach: number;
  me: { x: number; z: number; heading: number };
  marks: MiniMark[];
  /** 방 안이면 바다 대신 어두운 바탕에 그린다. */
  indoor?: boolean;
}

const SIZE = 132;
const colors: Record<MiniMark['kind'], string> = { partner: '#e2574a', car: '#27334f', spot: '#ffd58a', door: '#ff9a55', goal: '#ff5a3c' };

/** 오른쪽 아래의 작은 지도. 북쪽이 늘 위이고, 누르면 큰 지도가 열린다. */
export class Minimap {
  readonly element: HTMLButtonElement;
  private readonly canvas = document.createElement('canvas');
  private readonly context: CanvasRenderingContext2D;
  private readonly ratio = Math.min(2, window.devicePixelRatio || 1);
  private since = 1;

  constructor(onOpen: () => void) {
    this.canvas.width = this.canvas.height = SIZE * this.ratio;
    this.context = this.canvas.getContext('2d') as CanvasRenderingContext2D;
    this.canvas.setAttribute('aria-hidden', 'true');
    this.element = h('button', { type: 'button', class: 'minimap', onclick: onOpen, attrs: { 'aria-label': '지도 열기' } }, this.canvas);
  }

  /** 1초에 열 번이면 충분하다. */
  due(dt: number): boolean {
    this.since += dt;
    if (this.since < 0.1 || !this.element.isConnected) return false;
    this.since = 0;
    return true;
  }

  draw({ picture, rect: [x0, x1, z0, z1], reach, me, marks, indoor }: MiniScene, time: number): void {
    const { context, ratio } = this;
    const half = SIZE / 2;
    const scale = half / reach;
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    context.fillStyle = indoor ? '#2a3350' : '#4f7f9f';
    context.fillRect(0, 0, SIZE, SIZE);
    context.save();
    context.translate(half, half);
    context.imageSmoothingEnabled = true;
    context.drawImage(picture, (x0 - me.x) * scale, (z0 - me.z) * scale, (x1 - x0) * scale, (z1 - z0) * scale);
    const edge = half - 9;
    const pulse = 0.5 + 0.5 * Math.sin(time * 4);
    for (const { x, z, kind } of [...marks].sort((a, b) => order(a) - order(b))) {
      let dx = (x - me.x) * scale;
      let dz = (z - me.z) * scale;
      const far = Math.hypot(dx, dz);
      const outside = far > edge;
      if (outside && kind !== 'partner' && kind !== 'goal' && kind !== 'car') continue;
      if (outside) {
        dx *= edge / far;
        dz *= edge / far;
      }
      const r = kind === 'spot' ? (indoor ? 4 : 2.6) : kind === 'door' ? 3.4 : kind === 'goal' ? 5 + pulse * 1.5 : 4.6;
      context.beginPath();
      if (kind === 'goal') star(context, dx, dz, r + 2);
      else if (kind === 'car') context.roundRect(dx - 3.4, dz - 4.6, 6.8, 9.2, 2.4);
      else context.arc(dx, dz, r, 0, Math.PI * 2);
      context.fillStyle = indoor && kind === 'spot' ? '#e0803a' : colors[kind];
      context.fill();
      if (kind !== 'spot') {
        context.lineWidth = 1.6;
        context.strokeStyle = '#fff8ee';
        context.stroke();
      }
    }
    // 나는 바라보는 방향으로 뾰족한 화살표이다.
    context.rotate(Math.PI - me.heading);
    context.beginPath();
    context.moveTo(0, -8.5);
    context.lineTo(6, 6.5);
    context.lineTo(0, 3.2);
    context.lineTo(-6, 6.5);
    context.closePath();
    context.fillStyle = '#ff9a55';
    context.fill();
    context.lineWidth = 1.8;
    context.strokeStyle = '#2a1408';
    context.stroke();
    context.restore();
  }
}

const order = ({ kind }: MiniMark): number => ['spot', 'door', 'car', 'partner', 'goal'].indexOf(kind);

function star(context: CanvasRenderingContext2D, x: number, y: number, r: number): void {
  for (let i = 0; i < 10; i++) {
    const angle = (i / 10) * Math.PI * 2 - Math.PI / 2;
    const reach = i % 2 ? r * 0.48 : r;
    context.lineTo(x + Math.cos(angle) * reach, y + Math.sin(angle) * reach);
  }
  context.closePath();
}
