import fs from 'node:fs';
import { describe, expect, it } from 'vitest';
import { advance, nextStop, stopsOf, type Course } from '../src/game/course-book';
import { dates } from '../src/game/dates';

const { courses } = JSON.parse(fs.readFileSync('public/data/courses.json', 'utf8')) as { courses: Course[] };
const ids = new Set(dates.map(({ id }) => id));

describe('데이트 코스를 월드에서 따라 하기', () => {
  it('조사한 코스 161개가 모두 월드의 할 일과 이어진다', () => {
    expect(courses.map(({ no }) => no)).toEqual(Array.from({ length: 161 }, (_, i) => i + 1));
    for (const course of courses) {
      expect(course.stops.length, `${course.no}`).toBe(course.steps.length);
      expect(stopsOf(course).length, `${course.no}`).toBeGreaterThanOrEqual(2);
      for (const id of course.stops.flat()) expect(ids, `${course.no} ${id}`).toContain(id);
    }
  });

  it('할 일이 없는 순서는 오가는 길뿐이라 전체의 스무 개 가운데 하나를 조금 넘는다', () => {
    const steps = courses.flatMap(({ stops }) => stops);
    expect(steps.filter((stops) => stops.length === 0).length / steps.length).toBeLessThan(0.06);
  });

  it('잇달아 나오는 같은 일은 한 번만 하고, 따로 나오는 같은 일은 두 번 한다', () => {
    const stops = stopsOf({ stops: [['drones'], ['drones', 'soup'], [], ['drones']] });
    expect(stops).toEqual(['drones', 'soup', 'drones']);
    let run = { no: 1, did: [] as number[] };
    for (const [id, next] of [['drones', 1], ['drones', 1], ['soup', -1]] as const) {
      run = advance(run, stops, id) ?? run;
      expect(nextStop(run, stops)).toBe(next);
    }
    expect(advance(run, stops, 'kite')).toBeNull();
  });
});
