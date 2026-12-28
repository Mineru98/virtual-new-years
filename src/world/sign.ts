import { CanvasTexture, Mesh, MeshBasicMaterial, MeshStandardMaterial, PlaneGeometry, SRGBColorSpace } from 'three';
import { tune } from './air';

const TITLE = "'Gowun Batang', 'Nanum Myeongjo', serif";
const PIXELS = 160;

export type Draw = (context: CanvasRenderingContext2D, w: number, h: number) => void;

export interface BoardOptions {
  /** 스스로 빛나는 판 */
  glow?: boolean;
  /** 바탕이 비치는 판 */
  clear?: boolean;
  /** 1 m에 놓는 점의 수 */
  detail?: number;
}

export interface Board {
  mesh: Mesh;
  redraw: (draw: Draw) => void;
}

export interface SignOptions {
  width: number;
  height: number;
  color?: string;
  back?: string | null;
  /** 글자 높이가 판 높이에서 차지하는 비율 */
  size?: number;
  font?: string;
  /** 스스로 빛나는 간판 */
  glow?: boolean;
}

/** 그림을 그려서 붙이는 판. 앞면이 +z를 본다. */
export function createBoard(width: number, height: number, draw: Draw, { glow = false, clear = false, detail = PIXELS }: BoardOptions = {}): Board {
  const canvas = document.createElement('canvas');
  canvas.width = Math.min(1024, Math.round(width * detail));
  canvas.height = Math.min(1024, Math.round(height * detail));
  const context = canvas.getContext('2d') as CanvasRenderingContext2D;
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  texture.anisotropy = 4;
  let latest = draw;
  const redraw = (paint: Draw) => {
    latest = paint;
    context.clearRect(0, 0, canvas.width, canvas.height);
    paint(context, canvas.width, canvas.height);
    texture.needsUpdate = true;
  };
  redraw(draw);
  const material = glow ? new MeshBasicMaterial({ map: texture, transparent: clear, toneMapped: false }) : tune(new MeshStandardMaterial({ map: texture, transparent: clear, roughness: 0.75 }), undefined, 'plain');
  // 글꼴이 늦게 도착하면 다시 그린다.
  void document.fonts?.ready.then(() => redraw(latest));
  return { mesh: new Mesh(new PlaneGeometry(width, height), material), redraw };
}

/** 글자를 적은 판. 여러 줄은 \n으로 나눈다. */
export function createSign(text: string, { width, height, color = '#fff6e6', back = null, size = 0.62, font = TITLE, glow = false }: SignOptions): Mesh {
  const draw: Draw = (context, w, h) => {
    if (back) {
      context.fillStyle = back;
      context.fillRect(0, 0, w, h);
    }
    context.fillStyle = color;
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    const lines = text.split('\n');
    let pixels = (h / lines.length) * size;
    context.font = `${pixels}px ${font}`;
    const widest = Math.max(...lines.map((line) => context.measureText(line).width));
    if (widest > w * 0.92) {
      pixels *= (w * 0.92) / widest;
      context.font = `${pixels}px ${font}`;
    }
    lines.forEach((line, i) => context.fillText(line, w / 2, (h * (i + 0.5)) / lines.length + pixels * 0.04));
  };
  return createBoard(width, height, draw, { glow, clear: back === null }).mesh;
}
