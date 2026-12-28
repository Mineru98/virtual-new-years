import type { Sound } from '../core/sound';
import { h } from './dom';
import { sheet, wishWriter } from './sheets';

/** 창을 만드는 함수. 끝나면 done에 결과를 넘긴다. Step의 game에 그대로 넣는다. */
export type MiniGame = (done: (result: string) => void, close: () => void) => HTMLElement;

export interface Option {
  name: string;
  note?: string;
  /** 앞에 붙는 동그라미의 색 */
  color?: string;
}

interface TimingOptions {
  title: string;
  /** 무엇을 하는지 한 줄로 적는다. */
  guide: string;
  button: string;
  rounds?: number;
  /** 맞춰야 하는 구간의 폭. 0에서 1 사이이다. */
  zone?: number;
  /** 막대가 한 번 오가는 시간(초) */
  pace?: number;
}

interface DrawOptions {
  title: string;
  guide: string;
  button: string;
  colors: string[];
  /** 바탕색 */
  paper?: string;
  /** 따라 그릴 밑그림을 옅게 그린다. */
  sketch?: (context: CanvasRenderingContext2D, w: number, h: number) => void;
  /** 가로와 세로의 비율 */
  ratio?: number;
}

interface RhythmOptions {
  title: string;
  guide: string;
  /** 차례로 내려오는 음. [시각(초), 줄(0부터), 주파수(Hz)] */
  notes: [number, number, number][];
  lanes?: number;
}

interface PairsOptions {
  title: string;
  guide: string;
  /** 짝을 맞출 그림. 글자나 이모지가 아닌 짧은 낱말을 넣는다. */
  faces: Option[];
}

interface CatchOptions {
  title: string;
  guide: string;
  prizes: Option[];
}

interface QuizOptions {
  title: string;
  questions: { text: string; options: string[] }[];
}

const shuffled = <T>(list: readonly T[]): T[] =>
  list
    .map((value) => ({ value, at: Math.random() }))
    .sort((a, b) => a.at - b.at)
    .map(({ value }) => value);

/** 화면에 붙어 있는 동안 매 프레임 부른다. */
function loop(element: HTMLElement, tick: (dt: number, time: number) => void): void {
  let last = performance.now();
  let time = 0;
  let shown = false;
  const next = (now: number) => {
    if (element.isConnected) shown = true;
    else if (shown || now - last > 4000) return;
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    time += dt;
    tick(dt, time);
    requestAnimationFrame(next);
  };
  requestAnimationFrame(next);
}

const fit = (canvas: HTMLCanvasElement, width: number, height: number): CanvasRenderingContext2D => {
  const ratio = Math.min(2, window.devicePixelRatio || 1);
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  const context = canvas.getContext('2d') as CanvasRenderingContext2D;
  context.scale(ratio, ratio);
  return context;
};

/** 놀거리의 단계에서 여는 작은 놀이들. 재료만 바꿔서 여러 곳에서 쓴다. */
export const games = (sound: Sound) => ({
  /** 하나를 고른다. 결과는 고른 이름이다. */
  choose:
    (title: string, options: Option[]): MiniGame =>
    (done, close) =>
      sheet({
        title,
        onClose: close,
        body: h(
          'ul',
          { class: 'choices' },
          ...options.map(({ name, note, color }) =>
            h(
              'li',
              {},
              h(
                'button',
                {
                  type: 'button',
                  onclick: () => {
                    sound.click();
                    done(name);
                  },
                },
                h('b', {}, color ? h('i', { class: 'swatch', attrs: { style: `background: ${color}` } }) : false, name),
                note ? h('span', {}, note) : false,
              ),
            ),
          ),
        ),
      }),

  /** 몇 가지를 골라 섞는다. 결과는 쉼표로 이은 이름들이다. */
  mix:
    (title: string, guide: string, options: Option[], count: number, button: string): MiniGame =>
    (done, close) => {
      const picked: string[] = [];
      const note = h('p', { class: 'lead' }, guide);
      const chips = options.map(({ name, color }) => {
        const chip = h('button', {
          type: 'button',
          class: 'chip big',
          attrs: { 'aria-pressed': 'false' },
          onclick: () => {
            const at = picked.indexOf(name);
            if (at >= 0) picked.splice(at, 1);
            else if (picked.length < count) picked.push(name);
            sound.tick(1 + picked.length * 0.15);
            chip.setAttribute('aria-pressed', String(picked.includes(name)));
            note.textContent = picked.length === 0 ? guide : picked.join(' + ');
          },
        }, color ? h('i', { class: 'swatch', attrs: { style: `background: ${color}` } }) : false, name);
        return chip;
      });
      return sheet({ title, onClose: close, body: h('div', { class: 'mix' }, note, h('div', { class: 'chips' }, ...chips)), action: { label: button, run: () => picked.length > 0 && done(picked.join(', ')) } });
    },

  /** 한 줄을 적는다. */
  write:
    (title: string, button: string): MiniGame =>
    (done, close) =>
      wishWriter(title, button, done, close),

  /** 오가는 표시를 가운데 구간에서 멈춘다. 결과는 '맞춘 수/전체'이다. */
  timing:
    ({ title, guide, button, rounds = 3, zone = 0.22, pace = 1.7 }: TimingOptions): MiniGame =>
    (done, close) => {
      const marker = h('i', { class: 'marker' });
      const target = h('i', { class: 'target' });
      const note = h('p', { class: 'lead' }, guide);
      const dots = Array.from({ length: rounds }, () => h('i'));
      let at = 0;
      let round = 0;
      let hits = 0;
      let center = 0.5;
      let rest = 0;
      let clock = 0;
      const aim = () => {
        center = 0.2 + Math.random() * 0.6;
        target.style.left = `${(center - zone / 2) * 100}%`;
        target.style.width = `${zone * 100}%`;
      };
      aim();
      const press = () => {
        if (rest > 0 || round >= rounds) return;
        const good = Math.abs(at - center) < zone / 2 + 0.015;
        dots[round].className = good ? 'hit' : 'miss';
        round++;
        rest = 0.55;
        if (good) hits++;
        sound.tick(good ? 1.5 : 0.7);
        note.textContent = good ? '딱 맞았어요.' : '조금 빗나갔어요.';
        if (round >= rounds) window.setTimeout(() => done(`${hits}/${rounds}`), 700);
      };
      const body = h('div', { class: 'timing' }, note, h('div', { class: 'track' }, target, marker), h('div', { class: 'dots' }, ...dots));
      loop(body, (dt) => {
        rest -= dt;
        if (rest > 0) return;
        if (rest > -0.05 && round > 0 && round < rounds) aim();
        clock += dt * (1 + round * 0.16);
        at = 0.5 - 0.5 * Math.cos((clock / pace) * Math.PI * 2);
        marker.style.left = `${at * 100}%`;
      });
      return sheet({ title, onClose: close, body, action: { label: button, run: press } });
    },

  /** 카드를 뒤집어 같은 그림의 짝을 찾는다. 결과는 뒤집은 횟수이다. */
  pairs:
    ({ title, guide, faces }: PairsOptions): MiniGame =>
    (done, close) => {
      const cards = shuffled([...faces, ...faces]);
      const open: number[] = [];
      let found = 0;
      let turns = 0;
      const note = h('p', { class: 'lead' }, guide);
      const buttons = cards.map(({ name, color }, i) => {
        const card = h('button', { type: 'button', class: 'card', attrs: { 'aria-label': '뒤집힌 카드' }, onclick: () => flip(i) }, h('span', { attrs: { style: `background: ${color ?? '#e9d3ae'}` } }, name));
        return card;
      });
      const flip = (i: number) => {
        if (open.length >= 2 || buttons[i].classList.contains('up')) return;
        buttons[i].classList.add('up');
        buttons[i].setAttribute('aria-label', cards[i].name);
        sound.tick(1);
        open.push(i);
        if (open.length < 2) return;
        turns++;
        const [a, b] = open;
        if (cards[a].name === cards[b].name) {
          found++;
          open.length = 0;
          sound.ornament();
          note.textContent = `${found}쌍을 찾았어요.`;
          if (found === faces.length) window.setTimeout(() => done(String(turns)), 700);
          return;
        }
        window.setTimeout(() => {
          for (const k of open) {
            buttons[k].classList.remove('up');
            buttons[k].setAttribute('aria-label', '뒤집힌 카드');
          }
          open.length = 0;
        }, 750);
      };
      return sheet({ title, wide: true, onClose: close, body: h('div', { class: 'pairs' }, note, h('div', { class: 'table' }, ...buttons)) });
    },

  /** 손가락으로 그린다. 결과는 작은 그림의 데이터 주소이다. */
  draw:
    ({ title, guide, button, colors, paper = '#fbf4e6', sketch, ratio = 4 / 3 }: DrawOptions): MiniGame =>
    (done, close) => {
      const canvas = h('canvas', { attrs: { 'aria-label': guide } });
      const width = 480;
      const height = Math.round(width / ratio);
      canvas.style.aspectRatio = String(ratio);
      const context = fit(canvas, width, height);
      context.fillStyle = paper;
      context.fillRect(0, 0, width, height);
      if (sketch) {
        context.save();
        context.globalAlpha = 0.28;
        sketch(context, width, height);
        context.restore();
      }
      let color = colors[0];
      let last: [number, number] | null = null;
      let drawn = false;
      const point = (event: PointerEvent): [number, number] => {
        const box = canvas.getBoundingClientRect();
        return [((event.clientX - box.left) / box.width) * width, ((event.clientY - box.top) / box.height) * height];
      };
      canvas.onpointerdown = (event) => {
        canvas.setPointerCapture(event.pointerId);
        last = point(event);
        stroke(last);
      };
      const stroke = (to: [number, number]) => {
        const from = last ?? to;
        context.lineCap = context.lineJoin = 'round';
        context.lineWidth = 12;
        context.strokeStyle = color;
        context.beginPath();
        context.moveTo(...from);
        context.lineTo(to[0] + 0.01, to[1]);
        context.stroke();
        last = to;
        drawn = true;
      };
      canvas.onpointermove = (event) => {
        if (last) for (const move of event.getCoalescedEvents?.() ?? [event]) stroke(point(move));
      };
      canvas.onpointerup = canvas.onpointercancel = () => (last = null);
      const inks = colors.map((value, i) =>
        h('button', {
          type: 'button',
          class: 'ink',
          attrs: { style: `background: ${value}`, 'aria-pressed': String(i === 0), 'aria-label': `물감 ${i + 1}` },
          onclick: () => {
            color = value;
            for (const ink of inks) ink.setAttribute('aria-pressed', String(ink === inks[i]));
          },
        }),
      );
      const finish = () => {
        if (!drawn) return;
        const small = document.createElement('canvas');
        small.width = 160;
        small.height = Math.round(160 / ratio);
        small.getContext('2d')?.drawImage(canvas, 0, 0, small.width, small.height);
        done(small.toDataURL('image/webp', 0.55));
      };
      return sheet({ title, wide: true, onClose: close, body: h('div', { class: 'draw' }, h('p', { class: 'lead' }, guide), canvas, h('div', { class: 'inks' }, ...inks)), action: { label: button, run: finish } });
    },

  /** 은박을 긁으면 아래에 적힌 것이 보인다. 결과는 나온 것의 이름이다. */
  scratch:
    (title: string, guide: string, prizes: Option[]): MiniGame =>
    (done, close) => {
      const prize = prizes[Math.floor(Math.random() * prizes.length)];
      const canvas = h('canvas', { attrs: { 'aria-label': guide } });
      const context = fit(canvas, 320, 160);
      const shine = context.createLinearGradient(0, 0, 320, 160);
      for (const [stop, color] of [[0, '#c9b27a'], [0.5, '#efe0b0'], [1, '#b99d5e']] as const) shine.addColorStop(stop, color);
      context.fillStyle = shine;
      context.fillRect(0, 0, 320, 160);
      context.fillStyle = '#7d6530';
      context.font = "26px 'Gowun Batang', serif";
      context.textAlign = 'center';
      context.fillText('긁어 보세요', 160, 90);
      context.globalCompositeOperation = 'destination-out';
      let cleared = 0;
      let over = false;
      const rub = (event: PointerEvent) => {
        if (event.buttons === 0 || over) return;
        const box = canvas.getBoundingClientRect();
        context.beginPath();
        context.arc(((event.clientX - box.left) / box.width) * 320, ((event.clientY - box.top) / box.height) * 160, 20, 0, 7);
        context.fill();
        if (++cleared % 6 === 0) sound.tick(0.8 + Math.random() * 0.2);
        if (cleared < 42) return;
        over = true;
        canvas.classList.add('gone');
        sound.sparkle();
        window.setTimeout(() => done(prize.name), 1300);
      };
      canvas.onpointerdown = (event) => {
        canvas.setPointerCapture(event.pointerId);
        rub(event);
      };
      canvas.onpointermove = rub;
      return sheet({ title, onClose: close, body: h('div', { class: 'scratch' }, h('p', { class: 'lead' }, guide), h('div', { class: 'ticket' }, h('div', { class: 'under' }, h('b', {}, prize.name), prize.note ? h('span', {}, prize.note) : false), canvas)) });
    },

  /** 내려오는 음을 줄에 맞춰 누른다. 결과는 '맞춘 수/전체'이다. */
  rhythm:
    ({ title, guide, notes, lanes = 4 }: RhythmOptions): MiniGame =>
    (done, close) => {
      const canvas = h('canvas', { attrs: { 'aria-label': guide } });
      const context = fit(canvas, 340, 300);
      const lane = 340 / lanes;
      const line = 256;
      const fall = 1.7;
      const state = notes.map(() => 0);
      const glow = Array.from({ length: lanes }, () => 0);
      let clock = -1.4;
      let hits = 0;
      let over = false;
      const press = (at: number) => {
        glow[at] = 1;
        const next = notes.findIndex(([when, where], i) => state[i] === 0 && where === at && Math.abs(when - clock) < 0.3);
        if (next < 0) {
          sound.tick(0.5);
          return;
        }
        state[next] = 1;
        hits++;
        sound.note(notes[next][2]);
      };
      canvas.onpointerdown = (event) => {
        const box = canvas.getBoundingClientRect();
        press(Math.max(0, Math.min(lanes - 1, Math.floor(((event.clientX - box.left) / box.width) * lanes))));
      };
      const keys = h('div', { class: 'keys' }, ...Array.from({ length: lanes }, (_, i) => h('button', { type: 'button', attrs: { 'aria-label': `${i + 1}번 줄` }, onpointerdown: () => press(i) })));
      const body = h('div', { class: 'rhythm' }, h('p', { class: 'lead' }, guide), canvas, keys);
      loop(body, (dt) => {
        clock += dt;
        context.fillStyle = '#1b2442';
        context.fillRect(0, 0, 340, 300);
        for (let i = 0; i < lanes; i++) {
          glow[i] = Math.max(0, glow[i] - dt * 4);
          context.fillStyle = `rgba(255, 190, 120, ${0.05 + glow[i] * 0.3})`;
          context.fillRect(i * lane + 2, 0, lane - 4, 300);
        }
        context.fillStyle = '#ffd9a8';
        context.fillRect(0, line - 2, 340, 4);
        notes.forEach(([when, where], i) => {
          if (state[i] === 0 && clock - when > 0.32) state[i] = 2;
          const y = line - ((when - clock) / fall) * line;
          if (state[i] !== 0 || y < -20) return;
          context.fillStyle = Math.abs(when - clock) < 0.3 ? '#ffb469' : '#f3e4c9';
          context.beginPath();
          context.roundRect(where * lane + 10, y - 12, lane - 20, 24, 10);
          context.fill();
        });
        if (over || clock < notes[notes.length - 1][0] + 1.1) return;
        over = true;
        done(`${hits}/${notes.length}`);
      });
      return sheet({ title, onClose: close, body });
    },

  /** 집게를 옆으로 옮기고 내려서 하나를 집는다. 결과는 집은 것의 이름이고, 놓치면 빈 글자이다. */
  claw:
    ({ title, guide, prizes }: CatchOptions): MiniGame =>
    (done, close) => {
      const canvas = h('canvas', { attrs: { 'aria-label': guide } });
      const context = fit(canvas, 340, 300);
      const note = h('p', { class: 'lead' }, guide);
      const pile = prizes.map((prize, i) => ({ ...prize, x: 40 + (260 / Math.max(1, prizes.length - 1)) * i, y: 262 - (i % 2) * 12 }));
      let x = 170;
      let drop = 0;
      let held: (typeof pile)[number] | null = null;
      let phase: 'move' | 'down' | 'up' | 'end' = 'move';
      let tries = 3;
      const press = () => {
        if (phase !== 'move') return;
        phase = 'down';
        sound.whoosh();
      };
      const body = h('div', { class: 'rhythm' }, note, canvas);
      loop(body, (dt, time) => {
        if (phase === 'move') x = 170 + Math.sin(time * 1.35) * 132;
        if (phase === 'down') {
          drop += dt * 210;
          if (drop > 190) {
            const near = pile.reduce((best, item) => (Math.abs(item.x - x) < Math.abs(best.x - x) ? item : best), pile[0]);
            if (Math.abs(near.x - x) < 17) held = near;
            sound.tick(held ? 1.4 : 0.6);
            phase = 'up';
          }
        }
        if (phase === 'up') {
          drop -= dt * 120;
          if (drop <= 0) {
            drop = 0;
            tries--;
            if (held || tries === 0) {
              phase = 'end';
              const { name = '' } = held ?? {};
              if (name) sound.sparkle();
              window.setTimeout(() => done(name), 900);
            } else {
              phase = 'move';
              note.textContent = `아깝게 놓쳤어요. ${tries}번 남았어요.`;
            }
          }
        }
        context.fillStyle = '#223056';
        context.fillRect(0, 0, 340, 300);
        context.fillStyle = '#31406b';
        context.fillRect(0, 276, 340, 24);
        for (const item of pile) {
          const y = item === held ? Math.min(item.y, 62 + drop) : item.y;
          const px = item === held ? x : item.x;
          context.fillStyle = item.color ?? '#f0c9a0';
          context.beginPath();
          context.arc(px, y, 17, 0, 7);
          context.arc(px - 11, y - 15, 7, 0, 7);
          context.arc(px + 11, y - 15, 7, 0, 7);
          context.fill();
          context.fillStyle = '#2a1b18';
          context.beginPath();
          context.arc(px - 6, y - 2, 2, 0, 7);
          context.arc(px + 6, y - 2, 2, 0, 7);
          context.fill();
        }
        context.strokeStyle = '#d7dbe6';
        context.lineWidth = 4;
        context.beginPath();
        context.moveTo(x, 0);
        context.lineTo(x, 34 + drop);
        const open = held || phase === 'up' ? 10 : 19;
        for (const side of [-1, 1]) {
          context.moveTo(x, 34 + drop);
          context.lineTo(x + side * open, 48 + drop);
          context.lineTo(x + side * open * 0.7, 62 + drop);
        }
        context.stroke();
      });
      return sheet({ title, onClose: close, body, action: { label: '집게 내리기', run: press } });
    },

  /** 물음에 차례로 답한다. 결과는 고른 답을 쉼표로 이은 것이다. */
  quiz:
    ({ title, questions }: QuizOptions): MiniGame =>
    (done, close) => {
      const answers: string[] = [];
      const body = h('div', { class: 'quiz' });
      const show = () => {
        const { text, options } = questions[answers.length];
        body.replaceChildren(
          h('p', { class: 'lead' }, `${answers.length + 1} / ${questions.length}`),
          h('p', { class: 'question' }, text),
          h(
            'ul',
            { class: 'choices' },
            ...options.map((option) =>
              h('li', {}, h('button', {
                type: 'button',
                onclick: () => {
                  sound.click();
                  answers.push(option);
                  if (answers.length === questions.length) done(answers.join(', '));
                  else show();
                },
              }, h('b', {}, option))),
            ),
          ),
        );
      };
      show();
      return sheet({ title, onClose: close, body });
    },

  /** 정해진 모양을 손가락으로 따라간다. 결과는 0에서 100 사이의 점수이다. */
  trace:
    (title: string, guide: string, button: string, shape: (t: number) => [number, number], color = '#c8402f'): MiniGame =>
    (done, close) => {
      const canvas = h('canvas', { attrs: { 'aria-label': guide } });
      const context = fit(canvas, 320, 320);
      const path = Array.from({ length: 72 }, (_, i) => shape(i / 72).map((v) => 40 + v * 240) as [number, number]);
      const touched = path.map(() => false);
      let off = 0;
      let on = 0;
      const paint = () => {
        context.fillStyle = '#f4e6cb';
        context.fillRect(0, 0, 320, 320);
        context.lineWidth = 16;
        context.lineCap = context.lineJoin = 'round';
        context.strokeStyle = '#dcc59b';
        context.beginPath();
        path.forEach(([x, y], i) => (i ? context.lineTo(x, y) : context.moveTo(x, y)));
        context.closePath();
        context.stroke();
        context.fillStyle = color;
        path.forEach(([x, y], i) => {
          if (!touched[i]) return;
          context.beginPath();
          context.arc(x, y, 8, 0, 7);
          context.fill();
        });
      };
      paint();
      const move = (event: PointerEvent) => {
        if (event.buttons === 0) return;
        const box = canvas.getBoundingClientRect();
        const x = ((event.clientX - box.left) / box.width) * 320;
        const y = ((event.clientY - box.top) / box.height) * 320;
        let near = Infinity;
        path.forEach(([px, py], i) => {
          const distance = Math.hypot(px - x, py - y);
          near = Math.min(near, distance);
          if (distance < 18) touched[i] = true;
        });
        if (near < 18) on++;
        else off++;
        paint();
        if (touched.every(Boolean)) finish();
      };
      let over = false;
      const finish = () => {
        if (over) return;
        const covered = touched.filter(Boolean).length / touched.length;
        if (covered < 0.3) return;
        over = true;
        sound.ornament();
        window.setTimeout(() => done(String(Math.round(100 * covered * (on / Math.max(1, on + off))))), 500);
      };
      canvas.onpointerdown = (event) => {
        canvas.setPointerCapture(event.pointerId);
        move(event);
      };
      canvas.onpointermove = move;
      return sheet({ title, onClose: close, body: h('div', { class: 'draw square' }, h('p', { class: 'lead' }, guide), canvas), action: { label: button, run: finish } });
    },
});

export type Games = ReturnType<typeof games>;

/** 하트 모양. trace에 넣는다. */
export const heart = (t: number): [number, number] => {
  const a = t * Math.PI * 2;
  return [0.5 + 0.5 * Math.sin(a) ** 3, 0.46 - (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) / 32];
};

export const circle = (t: number): [number, number] => [0.5 + 0.48 * Math.sin(t * Math.PI * 2), 0.5 - 0.48 * Math.cos(t * Math.PI * 2)];
