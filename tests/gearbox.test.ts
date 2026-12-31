import { describe, expect, it } from 'vitest';
import { Gearbox, gears, TOP_GEAR } from '../src/ride/gearbox';

/** 평평한 길에서 seconds초 동안 달린 뒤의 속도와, 그동안 쓴 기어 */
function run(box: Gearbox, speed: number, gas: number, seconds: number, drag = 0.8): { speed: number; used: number[] } {
  const used = [box.gear];
  let v = speed;
  for (let t = 0; t < seconds; t += 1 / 60) {
    v = Math.max(0, v + (box.update(1 / 60, v, gas) - (gas > 0 ? drag : 5)) / 60);
    if (used.at(-1) !== box.gear) used.push(box.gear);
  }
  return { speed: v, used };
}

describe('6단 변속기', () => {
  it('끝까지 밟으면 1단부터 6단까지 차례로 올라간다', () => {
    const { speed, used } = run(new Gearbox(), 0, 1, 25);
    expect(used).toEqual([1, 2, 3, 4, 5, 6]);
    expect(speed).toBeGreaterThan(30);
    expect(speed).toBeLessThanOrEqual(gears[TOP_GEAR - 1].top * 1.02);
  });

  it('기어를 바꾸는 동안에는 힘이 끊기고 회전수가 떨어진다', () => {
    const box = new Gearbox();
    let v = 0;
    while (box.gear === 1) v += box.update(1 / 60, v, 1) / 60;
    const before = box.rpm;
    expect(box.shifted).toBe(1);
    expect(box.update(1 / 60, v, 1)).toBe(0);
    while (box.shifting) box.update(1 / 60, v, 1);
    expect(box.engaged).toBe(true);
    expect(box.rpm).toBeLessThan(before - 0.2);
  });

  it('속도를 줄이면 한 단씩 내려오고 멈추면 1단이 된다', () => {
    const box = new Gearbox();
    const { speed } = run(box, 0, 1, 20);
    const { used } = run(box, speed, 0, 12);
    expect(used[0]).toBe(6);
    expect(used.at(-1)).toBe(1);
    expect(used.every((gear, i) => i === 0 || gear < used[i - 1])).toBe(true);
  });

  it('일정하게 밟고 있으면 기어가 오르내리지 않는다', () => {
    const box = new Gearbox();
    const { speed } = run(box, 0, 0.5, 20);
    expect(run(box, speed, 0.5, 15).used).toHaveLength(1);
  });

  it('손으로 바꾸면 스스로 올라가지 않고 한계에서 털털거린다', () => {
    const box = new Gearbox();
    expect(box.shift(1, 3)).toBe(true);
    expect(box.auto).toBe(false);
    const { speed, used } = run(box, 3, 1, 8);
    expect(used).toEqual([2]);
    expect(box.limiting).toBe(true);
    expect(speed).toBeLessThanOrEqual(gears[1].top * 1.03);
  });

  it('너무 빠르면 낮은 기어로 내릴 수 없고, 오래 멈춰 있으면 자동으로 돌아간다', () => {
    const box = new Gearbox();
    const { speed } = run(box, 0, 1, 20);
    expect(box.shift(-1, speed)).toBe(false);
    expect(box.auto).toBe(true);
    box.shift(-1, gears[4].top * 0.9);
    expect(box.auto).toBe(false);
    run(box, 0, 0, 6);
    expect(box.auto).toBe(true);
    expect(box.gear).toBe(1);
  });

  it('쓸 수 있는 가장 높은 기어를 정하면 그 위로 올라가지 않는다', () => {
    const box = new Gearbox();
    box.limit = 3;
    expect(run(box, 0, 1, 15).used).toEqual([1, 2, 3]);
  });
});
