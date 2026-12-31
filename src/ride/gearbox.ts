import { clamp, lerp } from '../world/noise';

/** 기어마다 낼 수 있는 가장 빠른 속도(m/s)와 미는 힘(m/s²). 낮은 기어일수록 세게 밀고 금방 한계에 닿는다. */
export const gears = [
  { top: 5.4, pull: 8.8 },
  { top: 9.8, pull: 7 },
  { top: 15, pull: 5.5 },
  { top: 20.8, pull: 4.4 },
  { top: 27.4, pull: 3.6 },
  { top: 34.5, pull: 3.1 },
] as const;

export const TOP_GEAR = gears.length;

/** 멈춰 있을 때의 회전수. 1이 한계이다. */
const IDLE = 0.13;
/** 클러치를 밟고 있어서 힘이 끊기는 시간(초) */
const CLUTCH = 0.24;
/** 자동 변속이 오르락내리락하지 않도록 한 번 바꾼 뒤 기다리는 시간(초). 회전수가 아직 낮으면 더 오래 기다렸다가 올린다. */
const SETTLE = 0.42;
const PATIENCE = 1.3;
/** 이만큼 넘게 멈춰 있으면 자동 변속으로 돌아간다. */
const REST = 2.5;

/** 6단 변속기. 자동으로 바꾸거나, 손으로 한 단씩 바꾼다. */
export class Gearbox {
  gear = 1;
  /** 엔진 회전수. 0에서 1 사이이고 1이면 한계이다. */
  rpm = IDLE;
  auto = true;
  /** 자동으로 올라갈 수 있는 가장 높은 기어. 알아서 달릴 때 빠르기를 고르는 데 쓴다. */
  limit: number = TOP_GEAR;
  /** 한계 회전수에 닿아 엔진이 털털거리는지 여부 */
  limiting = false;
  /** 방금 바꾼 방향. 소리와 화면에 쓰고 나서 0으로 되돌린다. */
  shifted: -1 | 0 | 1 = 0;
  /** 클러치가 다시 붙은 순간이면 true. 쓰고 나서 false로 되돌린다. */
  engaged = false;
  private clutch = 0;
  private since = SETTLE;
  private stopped = 0;

  get shifting(): boolean {
    return this.clutch > 0;
  }

  reset(): void {
    this.gear = 1;
    this.rpm = IDLE;
    this.auto = true;
    this.limit = TOP_GEAR;
    this.clutch = 0;
    this.shifted = 0;
    this.engaged = false;
  }

  /** 손으로 한 단 바꾼다. 바꿀 수 없으면 false이다. 내릴 때 엔진이 한계를 넘으면 바뀌지 않는다. */
  shift(step: 1 | -1, speed: number): boolean {
    const next = this.gear + step;
    if (next < 1 || next > TOP_GEAR || this.clutch > 0) return false;
    if (step < 0 && speed > gears[next - 1].top * 1.06) return false;
    this.auto = false;
    this.change(next);
    return true;
  }

  private change(next: number): void {
    this.shifted = next > this.gear ? 1 : -1;
    this.gear = next;
    this.clutch = CLUTCH;
    this.since = 0;
  }

  /** 상대가 운전하는 차의 기어를 따라간다. */
  mirror(dt: number, gear: number, speed: number): void {
    if (gear !== this.gear && gear >= 1 && gear <= TOP_GEAR) this.change(gear);
    this.update(dt, speed, 0.5, true);
  }

  /** 미는 힘(m/s²)을 돌려준다. gas는 0에서 1 사이이다. */
  update(dt: number, speed: number, gas: number, follow = false): number {
    const v = Math.max(0, speed);
    this.since += dt;
    this.stopped = v < 0.3 ? this.stopped + dt : 0;
    if (this.stopped > REST) this.auto = true;
    if (this.clutch > 0) {
      this.clutch -= dt;
      if (this.clutch <= 0) this.engaged = true;
    } else if (!follow) this.choose(v, gas);

    const { top, pull } = gears[this.gear - 1];
    const turning = v / top;
    // 출발할 때는 바퀴보다 엔진이 먼저 돈다.
    const goal = this.clutch > 0 && gas > 0.1 && this.shifted >= 0 ? turning * 0.92 : Math.max(turning, IDLE + gas * (this.gear === 1 ? 0.34 : 0.06));
    this.rpm += (Math.min(goal, 1.03) - this.rpm) * (1 - Math.exp(-(this.clutch > 0 ? 15 : 22) * dt));
    this.limiting = turning > 0.985 && gas > 0.4;
    if (this.clutch > 0 || gas <= 0) return 0;
    const torque = 0.58 + 1.35 * turning - 1.02 * turning * turning;
    return pull * gas * torque * clamp((1.02 - turning) / 0.05, 0, 1);
  }

  /** 지금 기어에서 바퀴가 엔진을 돌리는 회전수 */
  private turning(speed: number): number {
    return speed / gears[this.gear - 1].top;
  }

  private choose(speed: number, gas: number): void {
    const { gear } = this;
    // 손으로 바꾸고 있어도 너무 느려지면 시동이 꺼지지 않게 한 단 내린다.
    if (!this.auto) {
      if (gear > 1 && speed < gears[gear - 1].top * 0.17) this.change(gear - 1);
      return;
    }
    if (gear > this.limit && speed < gears[gear - 2].top) this.change(gear - 1);
    else if (this.since < SETTLE) return;
    else if (gear < this.limit && gas > 0.05 && (this.turning(speed) > 0.94 || (this.since > PATIENCE && this.turning(speed) > lerp(0.68, 0.94, gas)))) this.change(gear + 1);
    // 속도를 줄이거나 힘껏 밟으면 한 단 내려서 엔진을 세게 돌린다.
    else if (gear > 1 && speed < gears[gear - 2].top * (gas > 0.05 ? lerp(0.5, 0.86, gas) : 0.84)) this.change(gear - 1);
  }
}
