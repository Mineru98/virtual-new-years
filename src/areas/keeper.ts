import type { Vector3 } from 'three';
import { flatDistance, type Activity, type Prompt, type Stage } from '../game/activity';
import type { Rest } from '../game/rest';
import { Area } from './area';
import { areaIds, areas, isOpen, loadBuild, type AreaId } from './catalog';
import { pools } from './decor';

/** 다녀온 곳을 이만큼까지 메모리에 남겨 둔다. */
const KEEP = 3;
const REACH = 2.1;

/** 방과 나라를 만들고 치운다. 섬의 문과 안쪽의 출입구에 버튼을 띄우는 일도 맡는다. */
export class Keeper implements Activity {
  private readonly made = new Map<AreaId, Promise<Area>>();
  private readonly doors: { id: AreaId; at: Vector3 }[] = [];

  constructor(
    private readonly stage: Stage,
    private readonly rest: Rest,
    private readonly go: (id: AreaId) => void,
  ) {
    const { landmarks, terrain } = stage.world;
    for (const id of areaIds) {
      const { door } = areas[id];
      if (!door || !isOpen(id)) continue;
      const at = landmarks.at(door.spot, door.at[0], 0, door.at[1]);
      at.y = terrain.heightAt(at.x, at.z);
      this.doors.push({ id, at });
    }
  }

  get spots(): Vector3[] {
    return this.doors.map(({ at }) => at);
  }

  /** 문 앞에 서는 자리 */
  doorstep(id: AreaId): Vector3 | null {
    return this.doors.find((door) => door.id === id)?.at ?? null;
  }

  prompts(player: Vector3): Prompt[] {
    const { area } = this.stage.world;
    if (this.stage.held) return [];
    if (area) {
      return area.exits.flatMap(({ at, label, act }) => {
        const spot = area.at(...at);
        const distance = flatDistance(player, spot);
        return distance > REACH ? [] : [{ label, at: spot.setY(spot.y + 1.9), distance: distance + 0.3, act }];
      });
    }
    return this.doors.flatMap(({ id, at }) => {
      const distance = flatDistance(player, at);
      return distance > REACH ? [] : [{ label: `${areas[id].name} 들어가기`, at: at.clone().setY(at.y + 2), distance, act: () => this.go(id) }];
    });
  }

  /** 그곳을 만든다. 이미 만들어 두었으면 그대로 쓴다. */
  async open(id: AreaId): Promise<Area> {
    const known = this.made.get(id);
    if (known) {
      this.made.delete(id);
      this.made.set(id, known);
      return known;
    }
    const making = (async () => {
      const build = await loadBuild(id);
      const area = new Area({ id, ...areas[id] }, this.stage, this.rest);
      try {
        await build(area);
      } catch (error) {
        area.dispose();
        throw error;
      }
      area.shine();
      if (area.info.kind === 'land') pools(area);
      return area;
    })();
    this.made.set(id, making);
    making.catch(() => this.made.delete(id));
    const area = await making;
    this.tidy(area);
    return area;
  }

  private tidy(keep: Area): void {
    for (const [id, making] of [...this.made]) {
      if (this.made.size <= KEEP) return;
      void making.then((area) => {
        if (area === keep || area === this.stage.world.area) return;
        this.made.delete(id);
        area.dispose();
      });
      if (areas[id].slot !== keep.info.slot) this.made.delete(id);
    }
  }

  update(dt: number, time: number): void {
    this.stage.world.here?.update(dt, time);
  }

  /** 섬의 바깥 놀거리를 내려받아 놓는다. 못 받으면 섬은 그대로 쓸 수 있다. */
  async spread(): Promise<void> {
    const { default: build } = await import('./outdoors');
    const area = new Area({ id: 'island', name: '둘만의 섬', kind: 'land', slot: -1 }, this.stage, this.rest);
    await build(area);
    this.stage.world.spread(area);
  }
}
