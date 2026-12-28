import { describe, expect, it, vi } from 'vitest';
import { Clock, clockText, wrapDay } from '../src/game/clock';
import { elevationAt, SUNRISE, SUNSET } from '../src/world/daylight';

describe('월드의 시각', () => {
  it('시각을 우리말로 쓴다', () => {
    expect(clockText(7 * 60 + 31)).toBe('오전 7:31');
    expect(clockText(0)).toBe('오전 12:00');
    expect(clockText(23 * 60 + 5)).toBe('오후 11:05');
    expect(wrapDay(-10)).toBe(1430);
  });

  it('바꾼 시각까지 앞으로 흘러가고, 자정을 넘겨도 이어진다', () => {
    vi.useFakeTimers();
    const clock = new Clock();
    clock.set({ minutes: 1430, rate: 0, at: Date.now() - 1 }, true);
    expect(clock.minutes).toBe(1430);
    clock.set({ minutes: 60, rate: 0, at: Date.now() }, false);
    clock.update(1.6);
    expect(clock.minutes).toBeCloseTo(25, 0);
    clock.update(2);
    clock.update(0.1);
    expect(clock.minutes).toBeCloseTo(60);
    vi.useRealTimers();
  });

  it('해는 아침에 뜨고 저녁에 진다', () => {
    expect(elevationAt(SUNRISE)).toBeCloseTo(0);
    expect(elevationAt(SUNSET)).toBeCloseTo(0);
    expect(elevationAt(12 * 60)).toBe(24);
    expect(elevationAt(0)).toBe(-20);
    expect(elevationAt(1439)).toBe(-20);
  });
});
