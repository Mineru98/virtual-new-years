import { Group } from 'three';
import type { Area, Point } from '../area';
import { pools } from '../decor';
import type { Outside } from './ground';
import { life } from './life';
import { night } from './night';
import { travel } from './travel';
import { winter } from './winter';

/**
 * 섬의 바깥에 더한 놀거리. 처음 화면을 가볍게 하려고 들어온 뒤에 따로 내려받는다.
 * 멀리 있는 묶음은 그리지 않는다.
 */
export default async (area: Area): Promise<void> => {
  const { stage } = area;
  const land = stage.world.terrain.land;
  const zones: { group: Group; x: number; z: number; reach: number }[] = [];
  const g = (x: number, z: number) => land.heightAt(x, z);
  const out: Outside = {
    area,
    g,
    on: (x, z, up = 0): Point => [x, g(x, z) + up, z],
    zone: (x, z, reach, build) => {
      const [solid, airy] = [area.group.children.length, area.effects.children.length];
      build();
      const group = new Group();
      group.add(...area.group.children.slice(solid), ...area.effects.children.slice(airy));
      area.group.add(group);
      zones.push({ group, x, z, reach });
    },
  };
  await travel(out);
  await winter(out);
  await night(out);
  await life(out);
  pools(area);
  area.onUpdate(() => {
    const { x, z } = stage.engine.camera.position;
    for (const zone of zones) zone.group.visible = Math.hypot(zone.x - x, zone.z - z) < zone.reach;
  });
};
