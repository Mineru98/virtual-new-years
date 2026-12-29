import { CatmullRomCurve3, Group, Vector3, type Object3D } from 'three';
import { flatDistance, type Activity, type Prompt, type Quit, type Stage, type Tool } from '../game/activity';
import { itemCode, type ItemName } from '../game/items';
import { rideNames, type RideName, type WorldEvent } from '../net/messages';
import type { ClipName } from '../player/avatar';
import type { Shot } from '../player/camera-rig';
import { wrapAngle } from '../player/motion';
import { cue, type Cue } from './doing';
import type { Area, Point } from './area';

/** 탈것 위의 자리. 좌표와 방향은 탈것을 기준으로 적는다. y는 앉으면 앉는 면, 서면 바닥이다. */
export interface RideSeat {
  at: Point;
  heading?: number;
  clip?: ClipName;
}

/** 타고 가는 동안 때맞춰 일어나는 일. when은 0에서 1 사이이다. */
export interface RideNote {
  when: number;
  line?: string;
  sound?: Cue;
  run?: () => void;
}

/** 타고 가는 동안 누를 수 있는 버튼 */
export interface RideTool extends Tool {
  /** 누르면 함께 하는 동작과 말 */
  clip?: ClipName;
  line?: string;
  item?: ItemName;
}

export interface RideOptions {
  /** 데이트 수첩의 이름 */
  id: string;
  label: string;
  /** 타는 자리(바닥) */
  at: Point;
  reach?: number;
  /** 내리는 자리와 방향. 없으면 타는 자리로 돌아온다. */
  exit?: { at: Point; heading: number };
  /** 움직이는 물건. 앞이 +z이고, 길을 따라 옮겨진다. */
  vehicle: Object3D;
  /** 지나가는 길. 처음 점에서 기다린다. */
  path: Point[];
  /** 처음과 끝이 이어진 길 */
  loop?: boolean;
  seconds: number;
  seats: [RideSeat, RideSeat];
  /** 두 사람을 보는 구도. 탈것을 기준으로 한 자리이다. 없으면 둘러볼 수 있는 카메라를 쓴다. */
  views?: { until: number; eye: Point; look: Point }[];
  /** 길의 기울기를 따라 탈것도 기운다. */
  tilt?: boolean;
  /** 물결이나 덜컹거림처럼 더하는 흔들림. [위아래(m), 기우뚱(rad)] */
  sway?: (time: number) => [number, number];
  /** 빠르기를 바꾼다. 0에서 1을 받아 0에서 1을 돌려준다. */
  pace?: (t: number) => number;
  notes?: RideNote[];
  tools?: RideTool[];
  /** 탔을 때, 끝났을 때 뜨는 말 */
  line?: string;
  finish?: string;
  start?: string;
  /** 매 프레임. t는 0에서 1, 멈춰 있으면 0이다. */
  update?: (dt: number, t: number, moving: boolean) => void;
}

const SEAT_DROP = 0.37;
const ease = (t: number): number => {
  // 천천히 떠나서 천천히 멈춘다.
  const k = 0.12;
  const v = 1 / (1 - k);
  if (t < k) return (v * t * t) / (2 * k);
  if (t > 1 - k) return 1 - (v * (1 - t) ** 2) / (2 * k);
  return v * (t - k / 2);
};

/** 정해진 길을 따라 움직이는 탈것. 둘이 나란히 타고, 먼저 탄 사람이 출발시키면 함께 움직인다. */
export class Ride implements Activity {
  focus: Vector3 | null = null;
  private readonly stage: Stage;
  private readonly code: number;
  private readonly curve: CatmullRomCurve3;
  private readonly root = new Group();
  private readonly shot: Shot = { position: new Vector3(), target: new Vector3() };
  private seat: 0 | 1 | null = null;
  private theirs = false;
  private since: number | null = null;
  private noted = 0;
  private hand: ItemName = 'none';
  private time = 0;
  private framed = false;
  private wasFramed = false;

  constructor(
    private readonly area: Area,
    private readonly options: RideOptions,
    name: RideName = 'other',
  ) {
    this.stage = area.stage;
    this.code = rideNames.indexOf(name);
    this.curve = new CatmullRomCurve3(options.path.map((point) => new Vector3(...point)), options.loop === true, 'centripetal');
    this.root.rotation.order = 'YXZ';
    area.group.add(this.root);
    this.root.add(options.vehicle);
    this.pose(0);
  }

  get spots(): Vector3[] {
    return [this.area.at(...this.options.at)];
  }

  get named(): Map<string, Vector3> {
    return new Map([[this.options.id, this.area.at(...this.options.at)]]);
  }

  get ride(): number {
    return this.seat === null ? 0 : this.code * 2 + this.seat;
  }

  get stance(): ClipName | undefined {
    return this.seat === null ? undefined : (this.options.seats[this.seat].clip ?? 'sit');
  }

  get item(): number {
    return this.seat === null ? 0 : itemCode(this.hand);
  }

  get view(): Shot | null {
    return this.seat !== null && this.framed ? this.shot : null;
  }

  private get moving(): boolean {
    return this.since !== null;
  }

  prompts(player: Vector3): Prompt[] {
    const { options, stage } = this;
    if (this.seat !== null) return this.moving ? [] : [{ label: options.start ?? '출발하기', at: player, distance: 0, fixed: true, act: () => this.go(true) }];
    if (stage.held || this.moving) return [];
    const at = this.area.at(...options.at);
    const distance = flatDistance(player, at);
    return distance > (options.reach ?? 2.2) ? [] : [{ label: this.theirs ? '함께 타기' : options.label, at: at.setY(at.y + 1.9), distance: this.theirs ? distance - 2 : distance, act: () => this.enter() }];
  }

  quit(): Quit | null {
    return this.seat === null || this.moving ? null : { label: '내리기', act: () => this.leave() };
  }

  tools(): Tool[] {
    if (this.seat === null || !this.moving) return [];
    return (this.options.tools ?? []).map((tool) => ({ ...tool, act: () => this.use(tool) }));
  }

  private use(tool: RideTool): void {
    const { stage } = this;
    tool.act();
    if (tool.clip) {
      stage.me.playOnce(tool.clip);
      stage.companion?.avatar.playOnce(tool.clip);
      stage.sync.sendEvent({ type: 'pose', clip: tool.clip });
    }
    if (tool.item) {
      this.hand = tool.item;
      if (stage.companion) stage.companion.item = itemCode(tool.item);
    }
    if (tool.line) stage.say(tool.line);
  }

  private enter(): void {
    const { stage, options } = this;
    stage.dropEverything();
    const taken = this.theirs && stage.partner?.real ? stage.partner.ride & 1 : null;
    this.seat = taken === null ? 0 : ((1 - taken) as 0 | 1);
    this.hand = 'none';
    if (stage.companion) {
      stage.companion.ride = this.code * 2 + (1 - this.seat);
      stage.companion.stance = this.options.seats[1 - this.seat].clip ?? null;
    }
    this.focus = new Vector3();
    stage.rig.yaw = this.root.rotation.y + 0.4;
    stage.rig.pitch = -0.12;
    stage.rig.chase = { distance: 5.4, height: 0.7, look: 0.9, turn: 0.9, widen: 6 };
    if (options.line) stage.say(options.line);
    stage.sync.sendEvent({ type: 'doing', id: options.id, step: -1 });
    this.place(0);
  }

  private go(tell: boolean): void {
    if (this.moving) return;
    this.since = 0;
    this.noted = 0;
    if (tell) this.stage.sync.sendEvent({ type: 'doing', id: this.options.id, step: 0 });
  }

  private leave(): void {
    const { stage, options, seat } = this;
    if (seat === null) return;
    this.seat = null;
    this.focus = null;
    this.hand = 'none';
    stage.rig.chase = null;
    if (stage.companion) {
      stage.companion.ride = 0;
      stage.companion.stance = null;
      stage.companion.item = 0;
    }
    const { at, heading } = options.exit ?? { at: options.at, heading: this.root.rotation.y };
    const spot = this.area.at(...at);
    const side = seat === 0 ? 0.4 : -0.4;
    stage.motion.place(spot.x + Math.cos(heading) * side, spot.z - Math.sin(heading) * side, heading);
    stage.world.terrain.resolve(stage.motion.position, 0.3);
    stage.companion?.appear();
    stage.rig.yaw = heading;
    stage.rig.snap();
    stage.sync.sendEvent({ type: 'doing', id: options.id, step: -2 });
  }

  stop(): void {
    if (!this.moving) this.leave();
  }

  onPartner(): void {
    const { companion } = this.stage;
    this.theirs = false;
    if (companion && this.seat !== null) companion.ride = this.code * 2 + (1 - this.seat);
    if (this.seat !== null) this.stage.sync.sendEvent({ type: 'doing', id: this.options.id, step: -1 });
  }

  onEvent(event: WorldEvent): void {
    if (event.type !== 'doing' || event.id !== this.options.id) return;
    if (event.step === -2) this.theirs = false;
    else if (event.step === -1) {
      this.theirs = true;
      if (this.seat === null && this.stage.world.area === this.area) this.stage.say(`${this.stage.partnerName} 님이 기다려요. 함께 타요.`);
    } else this.go(false);
  }

  /** 길의 t 지점에 탈것을 놓는다. */
  private pose(t: number): void {
    const { options, curve, root } = this;
    const at = curve.getPointAt(Math.max(0, Math.min(1, t)));
    const ahead = curve.getTangentAt(Math.max(0.0005, Math.min(0.9995, t)));
    const [lift, roll] = options.sway?.(this.time) ?? [0, 0];
    root.position.set(at.x, at.y + lift, at.z);
    root.rotation.set(options.tilt ? -Math.asin(Math.max(-1, Math.min(1, ahead.y))) : 0, Math.atan2(ahead.x, ahead.z), roll);
    root.updateMatrixWorld(true);
  }

  /** 두 사람을 자리에 앉힌다. */
  private place(dt: number): void {
    const { stage, options, root } = this;
    if (this.seat === null) return;
    const spots = options.seats.map(({ at: [x, y, z], heading = 0, clip = 'sit' }) => {
      const at = new Vector3(x, clip === 'sit' ? y - SEAT_DROP : y, z).applyMatrix4(root.matrixWorld);
      return { at, heading: wrapAngle(root.rotation.y + heading), clip };
    });
    const put = (who: 0 | 1, mine: boolean) => {
      const { at, heading, clip } = spots[who];
      const avatar = mine ? stage.me : stage.partner?.avatar;
      if (!avatar) return;
      avatar.setBase(clip);
      avatar.group.position.copy(at);
      avatar.group.rotation.set(root.rotation.x, heading, root.rotation.z);
      if (!mine) return;
      stage.motion.position.copy(at);
      stage.motion.heading = heading;
    };
    put(this.seat, true);
    if (stage.partner && (!stage.partner.real || (this.theirs && stage.partner.ride > 0))) put((1 - this.seat) as 0 | 1, false);
    this.focus?.copy(spots[0].at).lerp(spots[1].at, 0.5);
    stage.motion.speed = this.moving ? 3 : 0;
    void dt;
  }

  private frame(t: number): void {
    const { options, root, stage } = this;
    const view = this.moving ? options.views?.find(({ until }) => t <= until) : undefined;
    this.framed = view !== undefined;
    if (view) {
      const cut = !this.wasFramed || view !== this.lastView;
      this.shot.position.set(...view.eye).applyMatrix4(root.matrixWorld);
      this.shot.target.set(...view.look).applyMatrix4(root.matrixWorld);
      stage.rig.pace = 60;
      if (cut) stage.rig.snap();
      this.lastView = view;
    } else if (this.wasFramed) {
      stage.rig.pace = 3.2;
      stage.rig.snap();
    }
    this.wasFramed = this.framed;
  }

  private lastView: { until: number; eye: Point; look: Point } | null = null;

  update(dt: number): void {
    const { options, stage } = this;
    this.time += dt;
    let t = 0;
    if (this.since !== null) {
      this.since += dt;
      t = Math.min(1, this.since / options.seconds);
      const notes = options.notes ?? [];
      while (this.noted < notes.length && t >= notes[this.noted].when) {
        const { line, sound, run } = notes[this.noted++];
        if (this.seat !== null && line) stage.say(line);
        if (sound) cue(stage, sound);
        run?.();
      }
    }
    const place = options.pace ? options.pace(t) : ease(t);
    this.pose(place);
    options.update?.(dt, t, this.moving);
    if (this.seat !== null) {
      this.place(dt);
      this.frame(t);
    }
    if (this.since === null || t < 1) return;
    this.since = null;
    this.theirs = false;
    if (this.seat !== null) {
      this.frame(0);
      this.leave();
      if (options.finish) stage.say(options.finish);
      stage.stamp(options.id);
    }
    this.pose(0);
  }
}
