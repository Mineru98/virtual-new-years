import type { Area } from '../areas/area';
import { dates, type DatePlan } from '../game/dates';
import { h, icon } from './dom';
import { sheet } from './sheets';

export interface AreaGuideOptions {
  area: Area;
  me: { x: number; z: number };
  done: ReadonlySet<string>;
  /** 나가거나 돌아가는 버튼에 적는 말 */
  exit: string;
  onGo: (date: DatePlan) => void;
  onExit: () => void;
  onClose: () => void;
}

const WIDE = 560;

/** 방이나 다른 나라 안에서 펼치는 지도. 할 수 있는 것에 번호를 매겨 보여 주고, 고르면 그 앞으로 간다. */
export function areaGuide({ area, me, done, exit, onGo, onExit, onClose }: AreaGuideOptions): HTMLElement {
  const list = dates.filter(({ place }) => place === area.info.id);
  const spots = new Map(area.activities.flatMap(({ named }) => [...(named ?? new Map())]));
  const picture = h('canvas', { class: 'area-map', attrs: { 'aria-hidden': 'true' } });
  const drawing = area.drawing();
  if (drawing) {
    const [x0, x1, z0, z1] = drawing.rect;
    // 넓은 나라는 걸어 다니는 곳만 보여 준다.
    const walk = area.walk.length > 0 ? area.walk : [[x0, x1, z0, z1]];
    const pad = area.indoor ? 1 : 9;
    const west = Math.max(x0, Math.min(...walk.map((rect) => rect[0])) - pad);
    const east = Math.min(x1, Math.max(...walk.map((rect) => rect[1])) + pad);
    const north = Math.max(z0, Math.min(...walk.map((rect) => rect[2])) - pad);
    const south = Math.min(z1, Math.max(...walk.map((rect) => rect[3])) + pad);
    const scale = Math.min(WIDE / (east - west), (WIDE * 0.62) / (south - north));
    const ratio = Math.min(2, window.devicePixelRatio || 1);
    picture.width = (east - west) * scale * ratio;
    picture.height = (south - north) * scale * ratio;
    picture.style.aspectRatio = `${east - west} / ${south - north}`;
    picture.style.width = `min(100%, ${Math.round((east - west) * scale)}px)`;
    const context = picture.getContext('2d') as CanvasRenderingContext2D;
    context.scale(ratio, ratio);
    context.drawImage(drawing.canvas, (x0 - west) * scale, (z0 - north) * scale, (x1 - x0) * scale, (z1 - z0) * scale);
    const dot = (x: number, z: number, r: number, color: string) => {
      context.beginPath();
      context.arc((x - west) * scale, (z - north) * scale, r, 0, 7);
      context.fillStyle = color;
      context.fill();
      context.lineWidth = 2;
      context.strokeStyle = '#fff8ee';
      context.stroke();
    };
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    context.font = '600 14px system-ui, sans-serif';
    list.forEach(({ id }, i) => {
      const at = spots.get(id);
      if (!at) return;
      const { x, z } = area.local(at);
      dot(x, z, 12, done.has(id) ? '#7d8a63' : '#c8553d');
      context.fillStyle = '#ffffff';
      context.fillText(String(i + 1), (x - west) * scale, (z - north) * scale + 1);
    });
    const { x, z } = area.local(me);
    dot(x, z, 7, '#2a3350');
  }
  const body = h(
    'div',
    { class: 'notebook' },
    h(
      'div',
      { class: 'page' },
      drawing && picture,
      h(
        'ul',
        { class: 'dates' },
        ...list.map((date, i) =>
          h(
            'li',
            { class: done.has(date.id) ? 'done' : '' },
            h('span', { class: 'stamp', attrs: { 'aria-label': done.has(date.id) ? '해 봤어요' : '아직이에요' } }, done.has(date.id) ? icon('check') : String(i + 1)),
            h('div', {}, h('b', {}, date.title), h('p', {}, date.how)),
            h('button', { type: 'button', class: 'go', onclick: () => onGo(date), attrs: { 'aria-label': `${date.title} 앞으로 가기` } }, '가기'),
          ),
        ),
      ),
    ),
  );
  return sheet({ title: area.info.name, wide: true, body, action: { label: exit, run: onExit }, onClose });
}
