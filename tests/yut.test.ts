import { describe, expect, it } from 'vitest';
import { advance, newPiece, throwSticks } from '../src/game/yut';

describe('윷놀이', () => {
  it('모퉁이에 정확히 멈추면 지름길로 가고, 지나치면 바깥길로 간다', () => {
    const corner = advance(newPiece(), 5).piece;
    expect(corner.route[corner.at]).toBe(1);
    expect(advance(corner, 3).piece.route[0]).toBe(28);
    const passed = advance(advance(newPiece(), 4).piece, 3).piece;
    expect(passed.route[passed.at]).toBe(9);
  });

  it('바깥길은 스무 칸이고, 넘어가도 도착으로 친다', () => {
    let piece = newPiece();
    let home = false;
    let throws = 0;
    // 모퉁이에 멈추지 않도록 네 칸씩만 간다.
    while (!home) {
      ({ piece, home } = advance(piece, throws === 0 ? 3 : 4));
      throws++;
    }
    expect(throws).toBe(6);
  });

  it('윷은 도에서 모까지만 나온다', () => {
    const results = new Set(Array.from({ length: 500 }, () => throwSticks()));
    expect([...results].sort()).toEqual([1, 2, 3, 4, 5]);
    expect(throwSticks(() => 0.99)).toBe(5);
    expect(throwSticks(() => 0)).toBe(4);
  });
});
