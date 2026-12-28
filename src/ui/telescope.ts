import { h } from './dom';
import { sheet } from './sheets';

const SIZE = 720;

/** 순서대로 쓰는 난수. 같은 별은 늘 같은 모습이다. */
const seeded = (seed: number) => () => {
  seed = (seed * 16807) % 2147483647;
  return seed / 2147483647;
};

type Draw = (c: CanvasRenderingContext2D, time: number) => void;

const starfield = (seed: number, count: number): Draw => {
  const random = seeded(seed);
  const stars = Array.from({ length: count }, () => [random() * SIZE, random() * SIZE, random() ** 3 * 1.9 + 0.35, random()] as const);
  return (c, time) => {
    for (const [x, y, r, tint] of stars) {
      c.globalAlpha = 0.55 + 0.35 * Math.sin(time * 2 + x);
      c.fillStyle = tint > 0.85 ? '#ffd9b0' : tint < 0.2 ? '#bcd4ff' : '#ffffff';
      c.beginPath();
      c.arc(x, y, r, 0, 7);
      c.fill();
    }
    c.globalAlpha = 1;
  };
};

/** 크레이터와 바다가 보이는 달. 한 번만 그려 두고 다시 쓴다. */
function moon(): Draw {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = SIZE;
  const c = canvas.getContext('2d') as CanvasRenderingContext2D;
  const random = seeded(77);
  const R = 285;
  const middle = SIZE / 2;
  c.beginPath();
  c.arc(middle, middle, R, 0, 7);
  c.clip();
  c.fillStyle = '#cfcabd';
  c.fillRect(0, 0, SIZE, SIZE);
  // 어두운 바다
  for (const [x, y, r] of [[250, 250, 92], [330, 210, 70], [400, 265, 78], [450, 330, 58], [235, 370, 88], [300, 455, 60], [470, 235, 44], [340, 330, 60]]) {
    for (let i = 0; i < 9; i++) {
      const px = x + (random() - 0.5) * r * 0.7;
      const py = y + (random() - 0.5) * r * 0.7;
      const g = c.createRadialGradient(px, py, 0, px, py, r * (0.6 + random() * 0.4));
      g.addColorStop(0, 'rgb(118 116 114 / 0.3)');
      g.addColorStop(1, 'rgb(118 116 114 / 0)');
      c.fillStyle = g;
      c.fillRect(0, 0, SIZE, SIZE);
    }
  }
  for (let i = 0; i < 420; i++) {
    const a = random() * 6.283;
    const d = Math.sqrt(random()) * R;
    const x = middle + Math.cos(a) * d;
    const y = middle + Math.sin(a) * d;
    const r = random() ** 4 * 21 + 1.3;
    const squash = Math.sqrt(Math.max(0.12, 1 - (d / R) ** 2));
    c.save();
    c.translate(x, y);
    c.rotate(a);
    c.scale(squash, 1);
    c.fillStyle = 'rgb(105 102 98 / 0.34)';
    c.beginPath();
    c.arc(0, 0, r, 0, 7);
    c.fill();
    c.strokeStyle = 'rgb(255 252 240 / 0.6)';
    c.lineWidth = Math.max(0.6, r * 0.16);
    c.beginPath();
    c.arc(0, 0, r, 0.6 - a, 3.2 - a);
    c.stroke();
    c.restore();
  }
  // 밝은 광조
  const rays = c.createRadialGradient(330, 575, 2, 330, 575, 120);
  rays.addColorStop(0, 'rgb(255 253 244 / 0.8)');
  rays.addColorStop(1, 'rgb(255 253 244 / 0)');
  c.fillStyle = rays;
  c.fillRect(0, 0, SIZE, SIZE);
  // 가장자리로 갈수록 어두워지고, 한쪽은 그늘이 진다.
  const shade = c.createRadialGradient(middle + 80, middle - 30, R * 0.45, middle + 30, middle, R * 1.12);
  shade.addColorStop(0, 'rgb(10 12 22 / 0)');
  shade.addColorStop(0.72, 'rgb(10 12 22 / 0.28)');
  shade.addColorStop(1, 'rgb(6 8 16 / 0.97)');
  c.fillStyle = shade;
  c.fillRect(0, 0, SIZE, SIZE);
  const halo = c.createRadialGradient(middle, middle, R - 12, middle, middle, R + 60);
  halo.addColorStop(0, 'rgb(255 244 214 / 0.3)');
  halo.addColorStop(1, 'rgb(255 244 214 / 0)');
  return (target, time) => {
    const sway = Math.sin(time * 0.35) * 5;
    target.fillStyle = halo;
    target.fillRect(0, 0, SIZE, SIZE);
    target.drawImage(canvas, sway, Math.cos(time * 0.27) * 4);
  };
}

const jupiter: Draw = (c, time) => {
  const [x, y, R] = [SIZE / 2, SIZE / 2, 118];
  // 갈릴레이 위성 네 개
  [[170, 0.52, 4.6], [225, 0.29, 4.2], [286, 0.17, 5.6], [336, 0.1, 5.2]].forEach(([distance, speed, r], i) => {
    const at = Math.sin(time * speed * 0.35 + i * 1.7 + 0.8) * distance;
    if (Math.abs(at) < R) return;
    c.fillStyle = ['#ffe9b8', '#f3efe6', '#d8cfc2', '#bdb3a7'][i];
    c.beginPath();
    c.arc(x + at, y + at * -0.05, r, 0, 7);
    c.fill();
  });
  c.save();
  c.translate(x, y);
  c.rotate(-0.06);
  c.beginPath();
  c.ellipse(0, 0, R, R * 0.94, 0, 0, 7);
  c.clip();
  c.fillStyle = '#e6d3b3';
  c.fillRect(-R, -R, R * 2, R * 2);
  for (const [top, height, color] of [[-104, 26, '#b99d7d'], [-66, 13, '#d3b592'], [-44, 25, '#a4704c'], [-8, 16, '#f0e4cb'], [16, 27, '#b17a53'], [54, 11, '#ceb08c'], [74, 34, '#a88f74']] as const) {
    c.fillStyle = color;
    c.beginPath();
    c.moveTo(-R, top);
    for (let i = -R; i <= R; i += 6) c.lineTo(i, top + Math.sin(i * 0.09 + top + time * 0.3) * 2.2);
    for (let i = R; i >= -R; i -= 6) c.lineTo(i, top + height + Math.sin(i * 0.07 - top + time * 0.25) * 2.6);
    c.fill();
  }
  const spot = ((time * 7 + 60) % 330) - 165;
  c.fillStyle = '#c2573a';
  c.beginPath();
  c.ellipse(spot, 47, 22, 12, 0, 0, 7);
  c.fill();
  const shade = c.createRadialGradient(28, -22, 24, 0, 0, R * 1.04);
  shade.addColorStop(0, 'rgb(20 12 8 / 0)');
  shade.addColorStop(0.7, 'rgb(20 12 8 / 0.22)');
  shade.addColorStop(1, 'rgb(20 12 8 / 0.92)');
  c.fillStyle = shade;
  c.fillRect(-R, -R, R * 2, R * 2);
  c.restore();
};

const saturn: Draw = (c, time) => {
  c.save();
  c.translate(SIZE / 2 + Math.sin(time * 0.3) * 4, SIZE / 2);
  c.rotate(-0.24);
  const R = 82;
  const ring = (from: number, to: number) => {
    for (const [r, color] of [[222, '#8d7b62'], [212, '#c9b38e'], [198, '#d9c49e'], [186, '#e6d4b0'], [170, '#d5c09a'], [152, '#33291f'], [146, '#dcc79f'], [134, '#c7b08a'], [122, '#9a8567'], [112, '#6d5c47']] as const) {
      c.strokeStyle = color;
      c.lineWidth = r === 152 ? 6 : 13;
      c.globalAlpha = r > 215 || r < 116 ? 0.5 : 0.95;
      c.beginPath();
      c.ellipse(0, 0, r, r * 0.3, 0, from, to);
      c.stroke();
    }
    c.globalAlpha = 1;
  };
  ring(Math.PI, Math.PI * 2);
  c.save();
  c.beginPath();
  c.ellipse(0, 0, R, R * 0.92, 0, 0, 7);
  c.clip();
  for (const [top, color] of [[-90, '#b59a6d'], [-58, '#d6bd8d'], [-30, '#ecd9ae'], [-2, '#e0c795'], [24, '#cfb27f'], [48, '#ab9066']] as const) {
    c.fillStyle = color;
    c.fillRect(-R, top, R * 2, 60);
  }
  const shade = c.createRadialGradient(22, -18, 14, 0, 0, R * 1.05);
  shade.addColorStop(0, 'rgb(20 12 8 / 0)');
  shade.addColorStop(1, 'rgb(20 12 8 / 0.85)');
  c.fillStyle = shade;
  c.fillRect(-R, -R, R * 2, R * 2);
  c.restore();
  ring(0, Math.PI);
  c.restore();
};

const orion: Draw = (c, time) => {
  // 베텔게우스, 벨라트릭스, 삼태성, 사이프, 리겔
  const stars: [number, number, number, string][] = [
    [235, 185, 9, '#ffb27a'],
    [475, 205, 6.5, '#cfe0ff'],
    [318, 372, 6.2, '#dfe9ff'],
    [362, 352, 6.4, '#dfe9ff'],
    [406, 331, 6, '#dfe9ff'],
    [283, 565, 6, '#cfe0ff'],
    [492, 540, 9, '#bcd6ff'],
  ];
  c.strokeStyle = 'rgb(190 210 255 / 0.32)';
  c.lineWidth = 1.6;
  c.beginPath();
  for (const [a, b] of [[0, 1], [0, 2], [1, 4], [2, 3], [3, 4], [2, 5], [4, 6], [5, 6]]) {
    c.moveTo(stars[a][0], stars[a][1]);
    c.lineTo(stars[b][0], stars[b][1]);
  }
  c.stroke();
  // 칼 자리의 대성운
  const cloud = c.createRadialGradient(372, 452, 2, 372, 452, 62);
  cloud.addColorStop(0, 'rgb(255 214 226 / 0.85)');
  cloud.addColorStop(0.35, 'rgb(236 120 160 / 0.4)');
  cloud.addColorStop(1, 'rgb(120 90 200 / 0)');
  c.fillStyle = cloud;
  c.fillRect(290, 370, 170, 170);
  for (const [x, y, r, color] of stars) {
    const size = r * (1 + 0.12 * Math.sin(time * 5 + x));
    const glow = c.createRadialGradient(x, y, 0, x, y, size * 4.5);
    glow.addColorStop(0, color);
    glow.addColorStop(0.22, `${color}aa`);
    glow.addColorStop(1, `${color}00`);
    c.fillStyle = glow;
    c.fillRect(x - 50, y - 50, 100, 100);
    c.fillStyle = '#ffffff';
    c.beginPath();
    c.arc(x, y, size * 0.52, 0, 7);
    c.fill();
  }
};

const views: { name: string; note: string; stars: Draw; draw: Draw }[] = [
  { name: '달', note: '어두운 무늬는 오래전에 굳은 용암이에요. 둥근 자국은 돌이 부딪힌 흔적이에요.', stars: starfield(3, 60), draw: moon() },
  { name: '목성', note: '옆에 늘어선 점 네 개는 갈릴레이가 찾은 위성이에요. 붉은 점은 지구보다 큰 폭풍이에요.', stars: starfield(11, 90), draw: jupiter },
  { name: '토성', note: '고리는 얼음과 돌 조각이 모인 거예요.', stars: starfield(29, 90), draw: saturn },
  { name: '오리온자리', note: '가운데 나란한 별 셋이 삼태성이에요. 그 아래 분홍빛은 별이 태어나는 성운이에요.', stars: starfield(47, 260), draw: orion },
];

/** 망원경으로 들여다본 밤하늘 */
export function telescopeView(onSeen: () => void, onClose: () => void): HTMLElement {
  const canvas = h('canvas', { width: SIZE, height: SIZE, attrs: { role: 'img' } });
  const context = canvas.getContext('2d') as CanvasRenderingContext2D;
  const note = h('p', { class: 'lead' });
  let shown = 0;
  let began = performance.now();
  const seen = new Set<number>();
  const buttons = views.map(({ name }, i) => h('button', { type: 'button', class: 'chip', onclick: () => pick(i) }, name));
  const pick = (index: number) => {
    shown = index;
    began = performance.now();
    seen.add(index);
    // 처음에는 흐리다가 초점이 맞는다.
    canvas.animate([{ filter: 'blur(12px)' }, { filter: 'blur(0)' }], { duration: 900, easing: 'ease-out' });
    canvas.setAttribute('aria-label', views[index].name);
    note.textContent = views[index].note;
    buttons.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index)));
    if (seen.size === 2) onSeen();
  };
  pick(0);
  const element = sheet({ title: '망원경으로 본 하늘', body: h('div', { class: 'scope' }, canvas, h('div', { class: 'side-by' }, h('div', { class: 'poses' }, ...buttons), note)), wide: true, onClose });
  const draw = (now: number) => {
    if (!element.isConnected && now - began > 1000) return;
    requestAnimationFrame(draw);
    const time = now / 1000;
    const c = context;
    c.fillStyle = '#04060f';
    c.fillRect(0, 0, SIZE, SIZE);
    views[shown].stars(c, time);
    views[shown].draw(c, time);
    const edge = c.createRadialGradient(SIZE / 2, SIZE / 2, SIZE * 0.43, SIZE / 2, SIZE / 2, SIZE * 0.5);
    edge.addColorStop(0, 'rgb(2 3 8 / 0)');
    edge.addColorStop(1, 'rgb(2 3 8 / 1)');
    c.fillStyle = edge;
    c.fillRect(0, 0, SIZE, SIZE);
  };
  requestAnimationFrame(draw);
  return element;
}
