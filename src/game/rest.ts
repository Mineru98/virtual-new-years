import { Vector3 } from 'three';
import type { WorldEvent } from '../net/messages';
import { benches, iceSeats, layout, type LayoutName } from '../world/landmarks';
import { flatDistance, type Activity, type Prompt, type Quit, type Stage, type Tool } from './activity';

const REACH = 2;
/** 앉은 동작에서 엉덩이가 발밑보다 높은 정도 */
const SEAT_DROP = 0.37;

/** 둘이 나란히 앉아서 쉬는 자리 */
export interface Bench {
  id: string;
  /** 앉기 전에 보이는 버튼 */
  label: string;
  /** 두 자리의 발밑 */
  seats: [Vector3, Vector3];
  heading: number;
  /** 앉아서 바라보는 방향. 없으면 앞을 본다. */
  view?: number;
  distance?: number;
  /** 자리마다 바라보는 방향이 다를 때 쓴다. */
  facing?: [number, number];
  /** 앉았을 때 한 번 보여 주는 말 */
  line?: string;
  stamp?: string;
  /** 앉아 있는 동안 할 수 있는 일 */
  tools?: () => Tool[];
}

/** 벤치, 툇마루, 노천탕처럼 둘이 앉는 자리를 모두 맡는다. */
export class Rest implements Activity {
  readonly benches: Bench[] = [];
  /** 앉아 있는 곳. 서 있으면 null이다. */
  at: Bench | null = null;
  focus: Vector3 | null = null;
  private seat = 0;
  private since = 0;
  private stamped = false;

  constructor(private readonly stage: Stage) {
    const { landmarks, terrain } = stage.world;
    const pair = (name: LayoutName, gap: number, y: number, z: number): [Vector3, Vector3] => [landmarks.at(name, gap, y - SEAT_DROP, z), landmarks.at(name, -gap, y - SEAT_DROP, z)];
    const free = ([x, z, heading]: readonly [number, number, number, number?], gap: number, y: number, ahead: number): [Vector3, Vector3] => {
      const ground = terrain.land.heightAt(x, z);
      const seat = (side: number) => new Vector3(x + Math.cos(heading) * side + Math.sin(heading) * ahead, ground + y - SEAT_DROP, z - Math.sin(heading) * side + Math.cos(heading) * ahead);
      return [seat(gap), seat(-gap)];
    };
    const names = ['beach', 'beach', 'lighthouse', 'observatory', 'pond', 'harbor', 'balloon'];
    benches.forEach((spot, i) => {
      this.add({ id: `bench-${i}`, label: '벤치에 앉기', seats: free(spot, 0.35, 0.42, 0.03), heading: spot[2], stamp: names[i] === 'beach' ? 'bench' : undefined });
    });
    iceSeats.forEach((spot, i) => this.add({ id: `ice-${i}`, label: '얼음 의자에 앉기', seats: free(spot, 0.3, 0.43, 0.05), heading: spot[2], view: spot[2] + Math.PI, distance: 5, stamp: 'ice', line: '얼음 성은 불이 켜지는 밤에 가장 예뻐요.' }));
    this.add({ id: 'cafe', label: '툇마루에 걸터앉기', seats: pair('cafe', 0.35, 0.5, 2.68), heading: layout.cafe[2], view: layout.cafe[2] + Math.PI - 0.45, distance: 4.4, stamp: 'hanok', line: '처마 끝으로 햇살이 들어와요.' });
    this.add({ id: 'home', label: '툇마루에 걸터앉기', seats: pair('homeA', 0.35, 0.5, 2.02), heading: layout.homeA[2], view: layout.homeA[2] + Math.PI + 0.45, distance: 4.4, stamp: 'hanok' });
    this.add({ id: 'onsen', label: '노천탕에 발 담그기', seats: pair('onsen', 0.35, 0.42, -1.05), heading: layout.onsen[2], distance: 4.2, stamp: 'onsen', line: '따뜻한 물에 발을 담갔어요. 눈 덮인 산이 보여요.' });
  }

  add(bench: Bench): void {
    this.benches.push(bench);
    for (const seat of bench.seats) this.stage.world.terrain.addSeat(seat);
  }

  remove(bench: Bench): void {
    if (this.at === bench) this.stop();
    this.benches.splice(this.benches.indexOf(bench), 1);
    this.stage.world.terrain.dropSeats(bench.seats);
  }

  /** 상대가 앉아 있는 자리의 번호. 없으면 null이다. */
  private taken(bench: Bench): number | null {
    const { partner } = this.stage;
    if (!partner?.active || partner.ride > 0) return null;
    const index = bench.seats.findIndex((seat) => flatDistance(seat, partner.position) < 0.3);
    return index < 0 || partner.speed > 0.4 ? null : index;
  }

  prompts(player: Vector3): Prompt[] {
    if (this.at) return [];
    const prompts: Prompt[] = [];
    for (const bench of this.benches) {
      const middle = bench.seats[0].clone().lerp(bench.seats[1], 0.5);
      const distance = flatDistance(player, middle);
      if (distance > REACH) continue;
      const theirs = this.stage.partner?.real ? this.taken(bench) : null;
      const seat = theirs !== null ? 1 - theirs : flatDistance(player, bench.seats[0]) < flatDistance(player, bench.seats[1]) ? 0 : 1;
      prompts.push({ label: theirs !== null ? '옆에 앉기' : bench.label, at: middle.setY(middle.y + 1.75), distance, act: () => this.sit(bench, seat) });
    }
    return prompts;
  }

  quit(): Quit | null {
    return this.at && { label: '일어나기', act: () => this.stop() };
  }

  tools(): Tool[] {
    return this.at?.tools?.() ?? [];
  }

  sit(bench: Bench, seat: number): void {
    const { stage } = this;
    const { motion, rig, companion } = stage;
    stage.dropEverything();
    this.at = bench;
    this.seat = seat;
    this.since = 0;
    this.stamped = false;
    const spot = bench.seats[seat];
    motion.place(spot.x, spot.z, bench.facing?.[seat] ?? bench.heading);
    motion.position.y = spot.y;
    stage.hold('sit');
    this.focus = bench.seats[0].clone().lerp(bench.seats[1], 0.5);
    rig.yaw = bench.view ?? bench.heading;
    rig.pitch = -0.07;
    const tall = stage.engine.camera.aspect < 1;
    rig.chase = { distance: (bench.distance ?? 3.7) + (tall ? 0.7 : 0), height: 0.42, look: 1.12, turn: 0, widen: 0 };
    companion?.strike({ at: bench.seats[1 - seat].toArray(), heading: bench.facing?.[1 - seat] ?? bench.heading, clip: 'sit' });
    if (bench.line) stage.say(bench.line);
  }

  stop(): void {
    if (!this.at) return;
    const { stage } = this;
    const bench = this.at;
    this.at = null;
    this.focus = null;
    stage.rig.chase = null;
    stage.companion?.relax();
    // 의자 앞으로 한 걸음 나와서 선다.
    const spot = bench.seats[this.seat];
    stage.motion.place(spot.x + Math.sin(bench.heading) * 0.75, spot.z + Math.cos(bench.heading) * 0.75, bench.heading);
    stage.world.terrain.resolve(stage.motion.position, 0.3);
    stage.hold(null);
  }

  /** 둘이 함께 앉아 있는지 여부 */
  get together(): boolean {
    return this.at !== null && this.taken(this.at) === 1 - this.seat;
  }

  update(dt: number): void {
    if (!this.at || !this.together) return;
    this.since += dt;
    if (this.since > 2.5 && !this.stamped && this.at.stamp) {
      this.stamped = true;
      this.stage.stamp(this.at.stamp);
    }
  }

  onEvent(_event: WorldEvent): void {}
}
