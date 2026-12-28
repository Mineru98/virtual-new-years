import fs from 'node:fs';
import { describe, expect, it } from 'vitest';
import { dates, placeNames, tasteOf } from '../src/game/dates';
import { isAreaId } from '../src/areas/catalog';
import { places } from '../src/world/places';

const book = JSON.parse(fs.readFileSync('public/data/courses.json', 'utf8')) as { courses: { no: number; title: string; steps: string[]; kinds: string[]; sources: { url: string }[] }[] };

describe('데이트 수첩', () => {
  it('월드의 데이트마다 이름이 다르고, 지도에 있는 곳에서 한다', () => {
    expect(new Set(dates.map(({ id }) => id)).size).toBe(dates.length);
    for (const { place } of dates) {
      if (isAreaId(place)) continue;
      expect(places[place]).toBeDefined();
      expect(placeNames[place]).toBeTruthy();
    }
  });

  it('조사한 갈래가 모두 월드의 데이트와 이어진다', () => {
    for (const course of book.courses) for (const kind of course.kinds) expect(tasteOf[kind], kind).toBeDefined();
  });

  it('갈래에 연결한 데이트가 실제로 있다', () => {
    const ids = new Set(dates.map(({ id }) => id));
    for (const id of Object.values(tasteOf)) expect(ids).toContain(id);
  });

  it('실제 데이트 코스가 100개를 넘고, 모두 순서와 갈래가 있다', () => {
    expect(book.courses.length).toBeGreaterThan(100);
    for (const course of book.courses) {
      expect(course.title).toBeTruthy();
      expect(course.steps.length).toBeGreaterThan(0);
      expect(course.kinds.length).toBeGreaterThan(0);
      for (const { url } of course.sources) expect(url).toMatch(/^https?:\/\//);
    }
  });
});
