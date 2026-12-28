import { Group, Vector3 } from 'three';
import type { Area, Point } from '../areas/area';
import { areaIds, areas, isAreaId, isOpen, type AreaId } from '../areas/catalog';
import { lands, type Vehicle } from '../areas/lands';
import { dates } from '../game/dates';
import { flatDistance, type Activity, type Prompt, type Stage, type Tool } from '../game/activity';
import type { WorldEvent } from '../net/messages';
import { rideNames } from '../net/messages';
import type { Shot } from '../player/camera-rig';
import { departures, type Departure } from '../ui/departures';
import { josa } from '../ui/josa';
import { RUNWAY } from '../world/places';
import { trip, type Stop } from './trip';
import { Flyer, Sailer } from './vehicles';

const TRIP = rideNames.indexOf('trip');
const REACH = 2.4;
/** 비행기 안과 갑판에서 보내는 시간(초) */
const CRUISE = { plane: 46, ship: 52 } as const;

/** 섬으로 돌아오는 시각(분). 해가 뜨기 조금 전이다. */
const HOME = 7 * 60 + 12;

/** 옮겨 가는 일은 게임이 맡는다. */
export interface Pilot {
  /** 화면을 가린 동안 그곳으로 옮긴다. id가 null이면 섬이다. place는 설 자리와 방향이다. */
  shift(id: AreaId | null, place: (area: Area | null) => [number, number, number], text: string): Promise<Area | null>;
  /** 화면이 바뀌기 전에 미리 내려받는다. */
  prepare(id: AreaId): Promise<Area>;
  done(id: string): boolean;
}

const smooth = (t: number): number => {
  const k = Math.max(0, Math.min(1, t));
  return k * k * (3 - 2 * k);
};

const nameOf = (stop: Stop): string => (stop === 'island' ? '우리 섬' : areas[stop].name);

/** 비행기와 배로 떠나는 여행. 타고, 떠나고, 하늘이나 바다에서 시간을 보내고, 내리는 장면을 차례로 이어 간다. */
export class Travel implements Activity {
  /** 두 사람이 탈것 안에 있어서 보이지 않는 동안 true */
  unseen = false;
  focus: Vector3 | null = null;
  private scene: 'walk' | 'fly' | 'cruise' | null = null;
  private flyer: Flyer | null = null;
  private sailer: Sailer | null = null;
  private readonly shot: Shot = { position: new Vector3(), target: new Vector3() };
  private readonly aside = new Vector3();
  private framed = false;
  private tick: ((dt: number) => void) | null = null;
  private skipped = false;
  private together = false;
  private asked: { to: Stop; by: Vehicle } | null = null;
  private readonly gangway = new Group();
  private time = 0;
  private readonly desks: { by: Vehicle; at: Vector3 }[];

  constructor(
    private readonly stage: Stage,
    private readonly pilot: Pilot,
  ) {
    const { landmarks } = stage.world;
    this.desks = [
      { by: 'plane', at: landmarks.at('terminal', 3.2, 0.15, -1.3) },
      { by: 'ship', at: landmarks.at('office', -2.68, 0.15, 4) },
    ];
    this.gangway.add(landmarks.copy('gangway'));
    this.gangway.rotation.order = 'YXZ';
    this.gangway.position.set(2.2, 0.9, 5.8);
    this.gangway.rotation.set(Math.asin(0.65 / 5), Math.PI / 2, 0);
    landmarks.spots.get('pier')?.add(this.gangway);
  }

  get ride(): number {
    return this.scene === 'walk' || this.scene === 'fly' ? TRIP * 2 + this.seat : 0;
  }

  get travelling(): boolean {
    return trip.now !== null;
  }

  get view(): Shot | null {
    return this.framed ? this.shot : null;
  }

  get spots(): Vector3[] {
    return this.places('plane').length > 0 ? this.desks.map(({ at }) => at) : [];
  }

  private get seat(): 0 | 1 {
    return this.stage.sync.me.who === 'a' ? 0 : 1;
  }

  private get here(): Stop {
    const id = this.stage.world.area?.info.id;
    return id && isAreaId(id) ? id : 'island';
  }

  private places(by: Vehicle): AreaId[] {
    return areaIds.filter((id) => areas[id].kind === 'land' && isOpen(id) && lands[id]?.by.includes(by));
  }

  prompts(player: Vector3): Prompt[] {
    if (trip.now || this.stage.held) return [];
    const { area } = this.stage.world;
    if (area) {
      if (area.info.kind !== 'land' || !area.gate) return [];
      const at = area.at(...area.gate);
      const distance = flatDistance(player, at);
      if (distance > REACH) return [];
      const ship = area.sail !== null && lands[this.here as AreaId]?.by.includes('ship');
      return [{ label: '비행기표 고르기', at: at.setY(at.y + 2), distance, act: () => this.board('plane'), other: ship ? { label: '배표 고르기', act: () => this.board('ship') } : undefined }];
    }
    return this.desks.flatMap(({ by, at }) => {
      const distance = flatDistance(player, at);
      if (distance > REACH || this.places(by).length === 0) return [];
      return [{ label: by === 'plane' ? '비행기표 고르기' : '배표 고르기', at: at.clone().setY(at.y + 1.9), distance, act: () => this.board(by) }];
    });
  }

  tools(): Tool[] {
    return this.scene === 'cruise' && !this.skipped ? [{ icon: 'next', label: '도착하기', act: () => this.skip(true) }] : [];
  }

  /** 출발 안내판을 펼친다. */
  private board(by: Vehicle): void {
    const { stage, here } = this;
    const list = this.places(by).filter((id) => id !== here).map((id): Departure => {
      const mine = dates.filter(({ place }) => place === id);
      return { id, name: areas[id].name, info: lands[id] as Departure['info'], done: mine.filter((date) => this.pilot.done(date.id)).length, all: mine.length };
    });
    if (here !== 'island') list.unshift({ id: 'island', name: '우리 섬으로 돌아가기', info: { hours: lands[here]?.hours ?? '', note: '두 사람의 해돋이 바다로' }, done: 0, all: 0 });
    stage.open((close) =>
      departures(by, list, (to) => {
        close();
        this.propose(to, by);
      }, close),
    );
  }

  /** 상대가 있으면 함께 갈지 묻고, 혼자이면 바로 떠난다. */
  propose(to: Stop, by: Vehicle): void {
    const { stage } = this;
    if (trip.now) return;
    if (!stage.partner?.real) {
      this.start(to, by, false);
      return;
    }
    this.asked = { to, by };
    stage.sync.sendEvent({ type: 'trip', step: 'ask', to, by });
    stage.say(`${stage.partnerName} 님에게 함께 가자고 물었어요.`);
  }

  onEvent(event: WorldEvent): void {
    if (event.type !== 'trip') return;
    const { stage } = this;
    const to: Stop | null = event.to === 'island' ? 'island' : isAreaId(event.to) ? event.to : null;
    if (!to) return;
    const { by } = event;
    switch (event.step) {
      case 'ask':
        if (trip.now) return;
        stage.ask(`${stage.partnerName} 님이 ${nameOf(to)}행 ${by === 'plane' ? '비행기' : '배'}를 같이 타자고 해요.`, '같이 타기', '다음에', (yes) => {
          stage.sync.sendEvent({ type: 'trip', step: yes ? 'yes' : 'no', to, by });
          if (yes) this.start(to, by, true);
        });
        break;
      case 'yes':
        if (this.asked?.to === to && !trip.now) this.start(to, by, true);
        this.asked = null;
        break;
      case 'no':
        this.asked = null;
        stage.ask(`${stage.partnerName} 님이 다음에 가자고 해요. 혼자 먼저 다녀올까요?`, '다녀오기', '같이 있기', (yes) => yes && this.start(to, by, false));
        break;
      case 'skip':
        this.skip(false);
        break;
      case 'go':
        break;
    }
  }

  /** 상대가 끊기면 남은 여행은 혼자 이어 간다. */
  onPartner(): void {
    if (!this.stage.partner?.real) this.together = false;
  }

  private skip(tell: boolean): void {
    if (this.scene !== 'cruise') return;
    this.skipped = true;
    if (tell && this.together && trip.now) this.stage.sync.sendEvent({ type: 'trip', step: 'skip', to: trip.now.to, by: trip.now.by });
  }

  /** 여행을 시작한다. together이면 상대의 화면에서도 같은 장면이 흐른다. */
  start(to: Stop, by: Vehicle, together: boolean): void {
    const from = this.here;
    if (trip.now || from === to) return;
    trip.now = { from, to, by };
    trip.fromName = nameOf(from);
    trip.toName = nameOf(to);
    trip.progress = 0;
    this.together = together;
    this.skipped = false;
    this.stage.dropEverything();
    this.stage.input.canMove = false;
    this.run(from, to, by).catch((error: unknown) => {
      console.warn('여행을 이어 가지 못했습니다', error);
      this.stage.say('여행을 이어 가지 못했어요. 인터넷 연결을 확인하고 다시 해 주세요.');
      this.end();
      void this.pilot.shift(null, () => [places().x, places().z, 1.3], '우리 섬');
    });
  }

  private async run(from: Stop, to: Stop, by: Vehicle): Promise<void> {
    const { stage, pilot } = this;
    this.flyer ??= new Flyer(stage.world.landmarks);
    this.sailer ??= new Sailer(stage.world.landmarks);
    const { group: plane } = this.flyer;
    const { group: ship } = this.sailer;
    stage.world.group.add(plane, ship);
    const arriving = to === 'island' ? null : pilot.prepare(to);
    arriving?.catch(() => {});

    // 타고 떠난다.
    if (from === 'island') {
      if (by === 'plane') {
        await this.climbStairs(true);
        await this.takeOff();
      } else {
        await this.crossGangway(true);
        await this.castOff();
      }
    } else {
      const area = stage.world.area as Area;
      this.hide();
      if (by === 'plane') await this.pass(area, true);
      else await this.sailBy(area, true);
    }

    // 하늘이나 바다 위에서 시간을 보낸다.
    this.settle();
    await pilot.shift(by === 'plane' ? 'cabin' : 'deck', (area) => area?.arrive as [number, number, number] ?? [0, 0, 0], by === 'plane' ? `${josa(nameOf(to), '으로/로')} 날아가요` : `${josa(nameOf(to), '으로/로')} 떠나요`);
    this.scene = 'cruise';
    const cruise = stage.world.area as Area;
    if (by === 'plane') {
      cruise.doings.start(cruise.doings.list[0]);
      stage.rig.snap();
    }
    await this.wait(CRUISE[by], (t) => (trip.progress = t), () => this.skipped);
    await arriving;
    cruise.doings.stop();

    // 도착한다.
    this.hide();
    const clock = to === 'island' ? HOME : stage.world.area && (await arriving)?.hour;
    // 따로 노는 상대가 있으면 시각을 바꾸지 않는다.
    if (typeof clock === 'number' && (this.together || !stage.partner?.real) && this.seat === (this.together ? 0 : this.seat)) stage.setClock(clock, to === 'island' ? 0.1 : 0.03);
    if (to === 'island') {
      await pilot.shift(null, () => (by === 'plane' ? [RUNWAY.x + 20, -100, Math.PI] : [80, 178, Math.PI / 2]), '우리 섬');
      this.hide();
      if (by === 'plane') {
        await this.touchDown();
        await this.climbStairs(false);
      } else {
        await this.dock();
        await this.crossGangway(false);
        // 돌아온 배를 부두에 대어 놓는 동안 화면을 잠깐 가린다.
        this.settle();
        await pilot.shift(null, () => [84, 178, -Math.PI / 2], '');
      }
      this.end();
    } else {
      const area = (await pilot.shift(to, (area) => area?.arrive as [number, number, number], nameOf(to))) as Area;
      this.hide();
      if (by === 'plane' || !area.sail) await this.pass(area, false);
      else await this.sailBy(area, false);
      this.settle();
      await pilot.shift(to, (area) => area?.arrive as [number, number, number], '');
      this.end();
      stage.announce(nameOf(to), lands[to]?.note);
    }
    stage.stamp(by === 'plane' ? 'flight' : 'voyage');
  }

  /** 두 사람을 감추고 바깥 장면을 보여 준다. */
  private hide(): void {
    this.stage.input.canMove = false;
    this.scene = 'fly';
    this.unseen = true;
    this.framed = true;
    this.stage.rig.pace = 60;
    this.stage.rig.snap();
    if (this.stage.companion) this.stage.companion.ride = TRIP * 2 + 1 - this.seat;
  }

  /** 바깥 장면을 끝내고 다시 걸을 수 있게 한다. */
  private settle(): void {
    this.scene = null;
    this.unseen = false;
    this.framed = false;
    this.focus = null;
    this.stage.rig.pace = 3.2;
    this.stage.sound.setJet(0);
    if (this.flyer) this.flyer.group.visible = false;
    if (this.sailer) this.sailer.group.visible = false;
    this.parked(true);
    if (this.stage.companion) this.stage.companion.ride = 0;
  }

  private end(): void {
    this.settle();
    trip.now = null;
    this.tick = null;
    this.stage.input.canMove = true;
  }

  /** 세워 둔 비행기와 배를 보이거나 감춘다. */
  private parked(shown: boolean): void {
    const { parts } = this.stage.world.landmarks;
    for (const name of ['plane', 'plane-gear', 'plane-fan', 'ship', 'ship-gate-l', 'ship-gate-r']) {
      const part = parts.get(name);
      if (part) part.visible = shown;
    }
    this.gangway.visible = shown;
  }

  /** 매 프레임 step(0에서 1, 지난 시간)을 부르며 seconds만큼 기다린다. */
  private wait(seconds: number, step: (t: number, since: number, dt: number) => void, over: () => boolean = () => false): Promise<void> {
    let since = 0;
    return new Promise((resolve) => {
      this.tick = (dt) => {
        since += dt;
        step(Math.min(1, since / seconds), since, dt);
        if (since < seconds && !over()) return;
        this.tick = null;
        resolve();
      };
    });
  }

  private look(eye: Vector3, target: Vector3): void {
    this.shot.position.copy(eye);
    // 세로로 긴 화면에서는 물러서서 배와 비행기가 잘리지 않게 한다.
    if (this.stage.engine.camera.aspect < 0.8) this.shot.position.addScaledVector(this.aside.copy(eye).sub(target), 0.45);
    this.shot.target.copy(target);
    this.focus = target;
  }

  /** 두 사람을 정해진 길로 걷게 한다. reversed이면 거꾸로 걷는다. */
  private stroll(points: Vector3[], reversed: boolean): { length: number; at: (distance: number) => { at: Vector3; heading: number } } {
    const path = reversed ? [...points].reverse() : points;
    const lengths = path.slice(1).map((point, i) => point.distanceTo(path[i]));
    const length = lengths.reduce((sum, part) => sum + part, 0);
    return {
      length,
      at: (distance) => {
        let left = Math.max(0, Math.min(length, distance));
        let i = 0;
        while (i < lengths.length - 1 && left > lengths[i]) left -= lengths[i++];
        const at = path[i].clone().lerp(path[i + 1], lengths[i] > 0 ? left / lengths[i] : 1);
        return { at, heading: Math.atan2(path[i + 1].x - path[i].x, path[i + 1].z - path[i].z) };
      },
    };
  }

  private async walkAlong(points: Vector3[], reversed: boolean, eye: Vector3, target: Vector3): Promise<void> {
    const { stage } = this;
    const { length, at } = this.stroll(points, reversed);
    this.scene = 'walk';
    this.framed = true;
    this.unseen = false;
    stage.rig.pace = 5;
    stage.rig.snap();
    if (stage.companion) stage.companion.ride = TRIP * 2 + 1 - this.seat;
    const speed = 1.55;
    const gap = 0.95;
    const put = (who: 0 | 1, distance: number, avatar = who === this.seat ? stage.me : stage.partner?.avatar) => {
      if (!avatar || (who !== this.seat && stage.partner?.real && !this.together)) return;
      const spot = at(distance);
      avatar.group.position.copy(spot.at);
      avatar.group.rotation.set(0, spot.heading, 0);
      avatar.setBase('walk', speed);
      if (who === this.seat) {
        stage.motion.position.copy(spot.at);
        stage.motion.heading = spot.heading;
      }
    };
    this.look(eye, target);
    await this.wait((length + gap) / speed, (_, since) => {
      put(0, since * speed);
      put(1, since * speed - gap);
    });
  }

  private climbStairs(up: boolean): Promise<void> {
    const { landmarks } = this.stage.world;
    const at = (...[x, y, z]: Point) => landmarks.at('plane', x, y, z);
    this.parked(true);
    if (this.flyer) this.flyer.group.visible = false;
    return this.walkAlong([at(8, 0, 6.6), at(5.1, 0, 6.22), at(2.3, 2.2, 6.22), at(0.9, 2.2, 6.22)], !up, at(8.6, 2.6, 12.6), at(3.1, 1.75, 6.2));
  }

  private crossGangway(on: boolean): Promise<void> {
    const { landmarks } = this.stage.world;
    const at = (...[x, y, z]: Point) => landmarks.at('pier', x, y, z);
    if (on) this.parked(true);
    else this.gangway.visible = true;
    return this.walkAlong([at(-0.4, 0.9, -1), at(0.6, 0.9, 5.2), at(2.2, 0.92, 5.8), at(6.9, 0.3, 5.8), at(8.3, 0.25, 7.4)], !on, at(-1.6, 3.1, 12.6), at(3.4, 1.1, 5.4));
  }

  /** 활주로를 달려 떠오른 뒤 바다 쪽으로 돈다. */
  private async takeOff(): Promise<void> {
    const flyer = this.flyer as Flyer;
    const { sound } = this.stage;
    this.parked(false);
    flyer.group.visible = true;
    const at = new Vector3(RUNWAY.x, RUNWAY.y + 0.1, RUNWAY.north + 12);
    let speed = 2;
    let heading = 0;
    let pitch = 0;
    let roll = 0;
    const eye = new Vector3(RUNWAY.x + 21, RUNWAY.y + 2.4, RUNWAY.north + 74);
    const goal = new Vector3();
    this.hide();
    sound.setJet(0.6);
    await this.wait(15.5, (_, since, dt) => {
      speed = Math.min(46, speed + dt * 7.4);
      const lift = smooth((since - 5.6) / 2.2);
      const turn = smooth((since - 8) / 2.5);
      pitch = 0.2 * lift - 0.07 * smooth((since - 11) / 3);
      roll = -0.42 * turn * (1 - smooth((since - 13.5) / 2));
      heading += turn * dt * 0.21;
      at.x += Math.sin(heading) * speed * dt;
      at.z += Math.cos(heading) * speed * dt;
      at.y += Math.sin(pitch) * speed * dt * lift;
      flyer.pose(at, heading, pitch, roll, since < 8.4);
      flyer.spin(dt, 34);
      sound.setJet(Math.min(1, 0.4 + since * 0.1) * (since > 10 ? 1 - (since - 10) * 0.12 : 1));
      if (since < 7) {
        this.look(eye, goal.copy(at).setY(at.y + 2.6));
        return;
      }
      if (since - dt < 7) this.stage.rig.snap();
      const behind = at.clone().addScaledVector(flyer.forward, -34);
      this.look(new Vector3(behind.x - Math.cos(heading) * 9, at.y + 9, behind.z + Math.sin(heading) * 9), goal.copy(at).addScaledVector(flyer.forward, 26).setY(at.y - 4));
    });
  }

  /** 마을 위로 내려와서 활주로에 닿는다. */
  private async touchDown(): Promise<void> {
    const flyer = this.flyer as Flyer;
    const { sound } = this.stage;
    this.parked(false);
    flyer.group.visible = true;
    const at = new Vector3();
    const goal = new Vector3();
    const eye = new Vector3(RUNWAY.x + 24, RUNWAY.y + 3, RUNWAY.south - 42);
    const touch = 7.6;
    await this.wait(12.5, (_, since, dt) => {
      const t = Math.min(1, since / touch);
      const roll = since < touch ? 0 : ((since - touch) * (1 - (since - touch) / 12)) * 34;
      at.set(RUNWAY.x + 70 * (1 - smooth(t * 1.25)) , RUNWAY.y + 0.1 + 64 * (1 - t) ** 1.35, RUNWAY.south - 12 + 290 * (1 - t) - roll);
      const drift = t < 0.8 ? -0.2 * (1 - smooth(t * 1.25)) : 0;
      flyer.pose(at, Math.PI + drift, since < touch ? 0.05 + 0.07 * smooth((t - 0.75) * 4) : 0.05 * Math.max(0, 1 - (since - touch)), -drift * 1.2, true);
      flyer.spin(dt, 28);
      sound.setJet(since < touch ? 0.4 + t * 0.4 : Math.max(0, 0.8 - (since - touch) * 0.16));
      if (since < 5) {
        this.look(new Vector3(at.x + 13, at.y + 10, at.z + 34), goal.copy(at).add(new Vector3(-6, -7, -40)));
        return;
      }
      if (since - dt < 5) this.stage.rig.snap();
      this.look(eye, goal.copy(at).setY(at.y + 2));
    });
  }

  private async castOff(): Promise<void> {
    const sailer = this.sailer as Sailer;
    const { landmarks } = this.stage.world;
    this.parked(false);
    sailer.group.visible = true;
    const dock = landmarks.at('ship', 0, 0, 0);
    const at = dock.clone();
    let speed = 0;
    const goal = new Vector3();
    const pier = landmarks.at('pier', -1, 3.6, 9);
    this.hide();
    this.stage.sound.horn();
    this.stage.sound.setJet(0.25);
    await this.wait(13.5, (_, since, dt) => {
      speed = Math.min(9, speed + dt * 1.1);
      at.x += speed * dt;
      at.z -= dt * 0.5 * smooth(since / 3);
      sailer.pose(at, Math.PI / 2, speed, this.time);
      if (since < 6) {
        this.look(pier, goal.copy(at).add(new Vector3(-2, 3, 0)));
        return;
      }
      if (since - dt < 6) this.stage.rig.snap();
      // 멀어지는 섬이 배 뒤로 보인다.
      this.look(new Vector3(at.x + 40 - (since - 6) * 1.5, 7.5, at.z + 22), goal.copy(at).add(new Vector3(-6, 4.4, 0)));
    });
  }

  private async dock(): Promise<void> {
    const sailer = this.sailer as Sailer;
    const { landmarks } = this.stage.world;
    this.parked(false);
    sailer.group.visible = true;
    const dock = landmarks.at('ship', 0, 0, 0);
    // 들어온 방향 그대로 대면 반대쪽 옆문이 부두에 닿는다.
    dock.x += 7.3;
    const at = new Vector3();
    const goal = new Vector3();
    const pier = landmarks.at('pier', -1.4, 3.6, 10.5);
    await this.wait(11.5, (t, since, dt) => {
      const left = (1 - t) ** 2;
      at.set(dock.x + 120 * left, 0, dock.z - 9 * left);
      sailer.pose(at, -Math.PI / 2, left * 18, this.time);
      if (since < 5.5) {
        this.look(new Vector3(at.x + 26, 9, at.z - 24), goal.copy(at).add(new Vector3(-10, 4, 2)));
        return;
      }
      if (since - dt < 5.5) this.stage.rig.snap();
      this.look(pier, goal.copy(at).add(new Vector3(0, 3.4, 0)));
    });
    this.stage.sound.horn();
  }

  /** 다른 나라의 하늘을 가로지른다. */
  private async pass(area: Area, leaving: boolean): Promise<void> {
    const flyer = this.flyer as Flyer;
    this.hide();
    flyer.group.visible = true;
    const start = area.at(...area.flight[leaving ? 'to' : 'from']);
    const stop = area.at(...area.flight[leaving ? 'from' : 'to']);
    const eye = area.at(...area.flight.eye);
    const heading = Math.atan2(stop.x - start.x, stop.z - start.z);
    const slope = Math.atan2(stop.y - start.y, Math.hypot(stop.x - start.x, stop.z - start.z));
    const at = new Vector3();
    const goal = new Vector3();
    await this.wait(7.5, (t, _, dt) => {
      at.lerpVectors(start, stop, t);
      flyer.pose(at, heading, slope * 0.6 + 0.05, Math.sin(t * 5) * 0.05, !leaving && t > 0.35);
      flyer.spin(dt, 30);
      this.stage.sound.setJet(0.35 + 0.6 * Math.exp(-((t - 0.5) ** 2) * 12));
      this.look(eye, goal.copy(at));
    });
  }

  private async sailBy(area: Area, leaving: boolean): Promise<void> {
    const sailer = this.sailer as Sailer;
    const line = area.sail as NonNullable<Area['sail']>;
    this.hide();
    sailer.group.visible = true;
    const start = area.at(...line[leaving ? 'to' : 'from']);
    const stop = area.at(...line[leaving ? 'from' : 'to']);
    const eye = area.at(...line.eye);
    const heading = Math.atan2(stop.x - start.x, stop.z - start.z);
    const at = new Vector3();
    const goal = new Vector3();
    this.stage.sound.horn();
    await this.wait(8.5, (t) => {
      at.lerpVectors(start, stop, leaving ? t * t : 1 - (1 - t) ** 2);
      sailer.pose(at, heading, 8 * (leaving ? t : 1 - t), this.time);
      this.look(eye, goal.copy(at).setY(4));
    });
  }

  update(dt: number): void {
    this.time += dt;
    this.tick?.(dt);
  }
}

const places = (): { x: number; z: number } => ({ x: 47, z: 13 });
