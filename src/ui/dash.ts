import { TOP_GEAR, type Gearbox } from '../ride/gearbox';
import { h, icon, pressable } from './dom';

export interface DashState {
  gearbox: Gearbox;
  /** 빠르기(m/s). 뒤로 가면 음수이다. */
  speed: number;
  /** 내가 기어를 바꿀 수 있는지 여부 */
  mine: boolean;
  /** +와 - 사이에 보여 주는 말 */
  mode: string;
}

export interface DashActions {
  shift: (step: 1 | -1) => void;
  /** 자동 변속으로 되돌린다. */
  auto: () => void;
}

const HAS_KEYS = matchMedia('(hover: hover) and (pointer: fine)').matches;
/** 바늘이 도는 범위(도) */
const FROM = -126;
const SWEEP = 252;
const RED = 0.9;

const spot = (rate: number, radius: number): string => {
  const angle = ((FROM + SWEEP * rate) * Math.PI) / 180;
  return `${(50 + Math.sin(angle) * radius).toFixed(2)} ${(50 - Math.cos(angle) * radius).toFixed(2)}`;
};
const arc = (from: number, to: number, radius: number): string => `M${spot(from, radius)}A${radius} ${radius} 0 ${(to - from) * SWEEP > 180 ? 1 : 0} 1 ${spot(to, radius)}`;
const ticks = Array.from({ length: 11 }, (_, i) => `M${spot(i / 10, 44)}L${spot(i / 10, i % 5 === 0 ? 36 : 39.5)}`).join('');

/** 자동차의 회전계와 기어. 차에 타고 있을 때만 보인다. */
export class Dash {
  readonly dial: HTMLElement;
  readonly shifter: HTMLElement;
  actions: DashActions | null = null;
  private readonly needle: SVGElement;
  private readonly gear = h('b');
  private readonly speed = h('span');
  private readonly mode: HTMLButtonElement;
  private readonly up: HTMLButtonElement;
  private readonly down: HTMLButtonElement;
  private lastGear = '';

  constructor() {
    const holder = h('div');
    holder.innerHTML = `<svg viewBox="0 0 100 100" aria-hidden="true"><path class="scale" d="${arc(0, RED, 44)}"/><path class="red" d="${arc(RED, 1, 44)}"/><path class="ticks" d="${ticks}"/><g class="needle"><path d="M50 17V34"/></g></svg>`;
    const svg = holder.firstElementChild as SVGElement;
    this.needle = svg.querySelector('.needle') as SVGElement;
    this.dial = h('div', { class: 'dial', hidden: true, attrs: { 'aria-hidden': 'true' } }, svg, this.gear, h('small', {}, this.speed, ' km/h'));
    const paddle = (step: 1 | -1) =>
      pressable(h('button', { type: 'button', attrs: { 'aria-label': step > 0 ? '기어 올리기' : '기어 내리기' } }, icon(step > 0 ? 'plus' : 'minus'), HAS_KEYS && h('kbd', {}, step > 0 ? 'R' : 'F')), () => this.actions?.shift(step), true);
    this.up = paddle(1);
    this.down = paddle(-1);
    this.mode = pressable(h('button', { type: 'button', class: 'mode' }), () => this.actions?.auto(), true);
    this.shifter = h('div', { class: 'shifter', hidden: true, attrs: { role: 'group', 'aria-label': '기어' } }, this.up, this.mode, this.down);
  }

  /** R과 F로 기어를 바꾼다. 처리했으면 true를 돌려준다. */
  key(code: string): boolean {
    if (this.shifter.hidden || (code !== 'KeyR' && code !== 'KeyF')) return false;
    this.actions?.shift(code === 'KeyR' ? 1 : -1);
    return true;
  }

  show(state: DashState | null): void {
    this.dial.hidden = state === null;
    this.shifter.hidden = !state?.mine;
    if (!state) return;
    const { gearbox, speed, mode } = state;
    this.needle.style.transform = `rotate(${(FROM + SWEEP * Math.min(1.01, gearbox.rpm)).toFixed(1)}deg)`;
    this.dial.dataset.hot = String(gearbox.rpm > RED);
    this.dial.dataset.shifting = String(gearbox.shifting);
    const gear = speed < -0.2 ? 'R' : String(gearbox.gear);
    if (gear !== this.lastGear) {
      const rising = Number(gear) > Number(this.lastGear);
      this.lastGear = gear;
      this.gear.textContent = gear;
      // 숫자가 올라가거나 내려가며 바뀐다.
      this.gear.className = '';
      void this.gear.offsetWidth;
      this.gear.className = rising ? 'rise' : 'drop';
    }
    const kmh = String(Math.round(Math.abs(speed) * 3.6));
    if (this.speed.textContent !== kmh) this.speed.textContent = kmh;
    if (this.mode.textContent !== mode) this.mode.textContent = mode;
    this.up.disabled = gearbox.gear >= TOP_GEAR && !gearbox.auto;
  }
}
