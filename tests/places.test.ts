import { describe, expect, it } from 'vitest';
import { Landscape, ROAD_HALF } from '../src/world/landscape';
import { benches, layout } from '../src/world/landmarks';
import { places } from '../src/world/places';

describe('지도의 자리', () => {
  const land = new Landscape();
  const gap = (x: number, z: number) =>
    Math.min(...[land.loop, land.cape].map((road) => { const near = land.nearestOn(road, x, z); return Math.hypot(near.x - x, near.z - z); }));

  it('놀거리와 벤치가 찻길 위에 있지 않다', () => {
    // 등대로 가는 길의 끝은 주차 자리라서 등대만 가까워도 된다.
    for (const [name, [x, z]] of Object.entries(layout)) if (name !== 'mailbox') expect(gap(x, z), name).toBeGreaterThan(ROAD_HALF + 2.4);
    benches.forEach(([x, z], i) => expect(gap(x, z), `벤치 ${i}`).toBeGreaterThan(ROAD_HALF + 1.5));
  });

  it('장소가 물에 잠기지 않는다', () => {
    for (const [name, { x, z }] of Object.entries(places)) if (name !== 'pond') expect(land.heightAt(x, z), name).toBeGreaterThan(1);
  });
});
