import { Color, Group, PointLight, Vector3 } from 'three';
import { air } from './air';

export interface Lamp {
  at: Vector3;
  color: string;
  power: number;
  reach: number;
  /** 불처럼 흔들리는 빛 */
  flicker?: boolean;
  /** 낮에도 켜져 있다. */
  always?: boolean;
}

/** 가까이 있는 등불 몇 개만 실제로 주변을 비춘다. 멀어지면 다음 등불로 부드럽게 옮겨 간다. */
export class NightLights {
  readonly group = new Group();
  private readonly lamps: Lamp[] = [];
  private readonly slots: { light: PointLight; lamp: Lamp | null; level: number }[];
  private sincePick = 1;
  /** 두 사람이 어둠에 묻히지 않도록 카메라 쪽에서 비추는 옅은 빛 */
  private readonly fill = new PointLight('#ffd3a4', 0, 9, 1.4);

  constructor(count: number) {
    this.group.add(this.fill);
    this.slots = Array.from({ length: count }, () => {
      const light = new PointLight('#ffb870', 0, 12, 1.8);
      this.group.add(light);
      return { light, lamp: null, level: 0 };
    });
  }

  add(lamp: Lamp): Lamp {
    this.lamps.push(lamp);
    return lamp;
  }

  /** lamps는 방이나 다른 나라의 등불이다. 없으면 섬의 등불을 쓴다. */
  update(dt: number, time: number, focus: Vector3, camera: Vector3, lamps: readonly Lamp[] = this.lamps, indoor = false): void {
    const lit = indoor ? 1 : air.uLamps.value;
    this.fill.position.copy(camera).sub(focus).setY(0).setLength(2.3).add(focus).setY(focus.y + 2.3);
    this.fill.intensity = indoor ? 0.9 * air.uRoomLamps.value : lit * 4.2;
    this.sincePick += dt;
    if (this.sincePick > 0.4) {
      this.sincePick = 0;
      const nearest = lamps
        .map((lamp) => ({ lamp, distance: lamp.at.distanceTo(focus) / lamp.reach }))
        .filter(({ distance }) => distance < 3.4)
        .sort((a, b) => a.distance - b.distance)
        .slice(0, this.slots.length)
        .map(({ lamp }) => lamp);
      const missing = nearest.filter((lamp) => !this.slots.some((slot) => slot.lamp === lamp));
      for (const slot of this.slots) {
        if (slot.lamp && nearest.includes(slot.lamp)) continue;
        // 다 어두워진 자리만 새 등불로 옮긴다.
        if (slot.level < 0.03) slot.lamp = missing.shift() ?? null;
      }
      for (const slot of this.slots) slot.light.userData.keep = slot.lamp !== null && nearest.includes(slot.lamp);
    }
    for (const slot of this.slots) {
      const { light, lamp } = slot;
      const goal = lamp && light.userData.keep ? (lamp.always ? Math.max(0.35, lit) : lit) : 0;
      slot.level += (goal - slot.level) * (1 - Math.exp(-5 * dt));
      if (!lamp) {
        light.intensity = 0;
        continue;
      }
      light.position.copy(lamp.at);
      light.color.copy(new Color(lamp.color));
      light.distance = lamp.reach;
      light.intensity = slot.level * lamp.power * (lamp.flicker ? 0.86 + 0.09 * Math.sin(time * 11) + 0.07 * Math.sin(time * 23 + 1) : 1);
    }
  }
}
