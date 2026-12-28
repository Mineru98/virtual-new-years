import type { ClockState } from '../net/messages';

export const DAY = 1440;

/** 하루 안의 시각(분)으로 바꾼다. */
export const wrapDay = (minutes: number): number => ((minutes % DAY) + DAY) % DAY;

export const clockText = (minutes: number): string => {
  const at = Math.floor(wrapDay(minutes));
  const hour = Math.floor(at / 60);
  const half = hour < 12 ? '오전' : '오후';
  return `${half} ${hour % 12 === 0 ? 12 : hour % 12}:${String(at % 60).padStart(2, '0')}`;
};

/** 고를 수 있는 시간. rate는 1초에 흐르는 분이다. */
export const times = [
  { name: '해돋이', at: 7 * 60 + 18, note: '바다 위로 새해 첫 해가 올라와요' },
  { name: '아침', at: 9 * 60, note: '환한 바다와 눈 덮인 산' },
  { name: '해질녘', at: 17 * 60 + 2, note: '산 너머로 해가 넘어가요' },
  { name: '제야의 밤', at: 23 * 60 + 40, note: '등불과 불꽃놀이가 어울리는 밤' },
  { name: '별 보는 밤', at: 3 * 60, note: '별이 가장 많이 보여요' },
  { name: '새벽', at: 6 * 60 + 38, note: '해 뜨기 전의 푸른 하늘' },
] as const;

const GLIDE_SECONDS = 3.2;

/** 둘이 함께 보는 시각. 시각을 바꾸면 하늘이 그 사이를 빠르게 지나간다. */
export class Clock {
  private state: ClockState = { minutes: 7 * 60 + 4, rate: 0.1, at: Date.now() };
  private from = 0;
  private gliding = 0;
  /** 화면에 보이는 시각(분) */
  minutes = 7 * 60 + 4;

  set(state: ClockState, instant: boolean): void {
    if (state.at === this.state.at && state.minutes === this.state.minutes) return;
    this.state = state;
    if (instant) {
      this.gliding = 0;
      this.minutes = this.target;
      return;
    }
    this.from = this.minutes;
    this.gliding = GLIDE_SECONDS;
  }

  private get target(): number {
    const { minutes, rate, at } = this.state;
    // 오래 비워 둔 방에 다시 들어오면 하루 안에서 이어서 센다.
    return wrapDay(minutes + Math.max(0, (Date.now() - at) / 1000) * rate);
  }

  get rate(): number {
    return this.state.rate;
  }

  update(dt: number): void {
    const goal = this.target;
    if (this.gliding <= 0) {
      this.minutes = goal;
      return;
    }
    this.gliding = Math.max(0, this.gliding - dt);
    const t = 1 - this.gliding / GLIDE_SECONDS;
    let ahead = wrapDay(goal - this.from);
    if (ahead > DAY - 150) ahead -= DAY;
    this.minutes = wrapDay(this.from + ahead * (t * t * (3 - 2 * t)));
  }
}
