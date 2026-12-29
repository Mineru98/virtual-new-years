import { Vector3 } from 'three';
import { flatDistance, type Activity, type Prompt, type Quit, type Stage, type Tool } from '../game/activity';
import { itemCode, type ItemName } from '../game/items';
import type { WorldEvent } from '../net/messages';
import type { ClipName } from '../player/avatar';
import type { Shot } from '../player/camera-rig';
import type { Area, Point } from './area';

/** 앉은 동작에서 엉덩이가 발밑보다 높은 정도 */
const SEAT_DROP = 0.37;
const DEFAULT_WAIT = 1.3;

/** 한 사람의 자리. y는 서 있으면 바닥, 앉으면 앉는 면의 높이이다. */
export interface Place {
  at: Point;
  heading: number;
  clip?: ClipName;
}

export interface View {
  eye: Point;
  look: Point;
  /** true이면 세로로 긴 화면에서도 물러서지 않는다. 뒤에 가구가 있는 자리에 쓴다. */
  still?: boolean;
}

export type Cue = 'click' | 'door' | 'thud' | 'ornament' | 'sparkle' | 'whoosh' | 'tick' | 'bell' | 'clack' | 'pour' | 'sizzle' | 'cheer';

export interface Step {
  /** 버튼에 적는 말. 무엇을 할지 짧게 적는다. */
  label: string;
  /** 누르면 화면에 뜨는 말. 여러 개면 번갈아 나온다. result는 창에서 고른 결과이다. */
  line?: string | ((result: string) => string);
  /** 한 번 하는 동작. bow는 절하기이다. */
  clip?: ClipName | 'bow';
  /** 이때부터 손에 드는 물건. 'none'이면 내려놓는다. */
  item?: ItemName;
  /** 다음 버튼이 나오기까지의 시간(초). 방이 움직이는 연출이 있으면 그만큼 기다린다. */
  wait?: number;
  sound?: Cue;
  hearts?: boolean;
  /** 이때부터 쓰는 구도. null이면 따라다니는 카메라로 돌아간다. */
  view?: View | null;
  /** 고르거나 그리거나 맞추는 창을 연다. 끝나면 done에 결과를 넘긴다. */
  game?: (done: (result: string) => void, close: () => void) => HTMLElement;
  /** 방의 물건을 움직인다. 두 사람의 화면에서 모두 불리므로 난수를 쓰지 말고 result로만 정한다. */
  run?: (result: string) => void;
}

/** 자리를 잡고 단계를 따라가며 둘이 함께 하는 놀거리 */
export interface Doing {
  /** 데이트 수첩과 코스에서 쓰는 이름. '방/할 일' 꼴이고 dates에도 같은 이름이 있어야 한다. */
  id: string;
  /** 다가갔을 때 보이는 버튼 */
  label: string;
  /** 버튼이 보이는 자리. 바닥의 좌표를 적는다. */
  at: Point;
  reach?: number;
  places: [Place, Place];
  /** 처음 구도. 없으면 두 사람을 따라다니는 카메라를 쓴다. */
  view?: View;
  /** 자리를 잡았을 때 뜨는 말 */
  line?: string;
  steps: Step[];
  /** 마지막 단계 뒤에 뜨는 말 */
  finish?: string;
  /** 하는 동안 매 프레임 불린다. step은 끝낸 단계의 수, since는 그 단계 뒤로 지난 시간이다. */
  update?: (dt: number, step: number, since: number) => void;
  /** 그만둘 때 움직인 물건을 되돌린다. */
  reset?: () => void;
}

const heads = (place: Place): boolean => (place.clip ?? 'idle') === 'sit' || place.clip === 'roast';

/** 한 곳의 놀거리들을 맡는다. 상대가 하고 있으면 옆자리로 들어갈 수 있고, 어느 쪽이 눌러도 함께 넘어간다. */
export class Doings implements Activity {
  readonly list: Doing[] = [];
  private readonly stage: Stage;
  private now: { doing: Doing; seat: 0 | 1; step: number; since: number; wait: number; ended: boolean } | null = null;
  /** 상대가 하고 있는 것 */
  private theirs: { id: string; step: number } | null = null;
  private readonly shot: Shot = { position: new Vector3(), target: new Vector3() };
  private framed = false;
  private hand: ItemName = 'none';
  focus: Vector3 | null = null;

  constructor(private readonly area: Area) {
    this.stage = area.stage;
  }

  add(doing: Doing): Doing {
    this.list.push(doing);
    for (const place of doing.places) if (heads(place)) this.stage.world.terrain.addSeat(this.stand(place));
    return doing;
  }

  /** 자리의 발밑(월드 좌표) */
  private stand({ at: [x, y, z], ...place }: Place): Vector3 {
    return this.area.at(x, heads({ at: [x, y, z], ...place }) ? y - SEAT_DROP : y, z);
  }

  get spots(): Vector3[] {
    return this.list.map(({ at: [x, y, z] }) => this.area.at(x, y, z));
  }

  get named(): Map<string, Vector3> {
    return new Map(this.list.map(({ id, at }) => [id, this.area.at(...at)]));
  }

  get active(): Doing | null {
    return this.now?.doing ?? null;
  }

  get item(): number {
    return this.now ? itemCode(this.hand) : 0;
  }

  get view(): Shot | null {
    return this.now && this.framed ? this.shot : null;
  }

  prompts(player: Vector3): Prompt[] {
    const { now, stage } = this;
    if (now) {
      const step = now.doing.steps[now.step];
      if (!step || now.wait > 0) return [];
      return [{ label: step.label, at: player, distance: 0, fixed: true, act: () => this.press(step) }];
    }
    if (stage.held) return [];
    const prompts: Prompt[] = [];
    for (const doing of this.list) {
      const at = this.area.at(...doing.at);
      const distance = flatDistance(player, at);
      if (distance > (doing.reach ?? 1.9)) continue;
      const shared = this.theirs?.id === doing.id;
      prompts.push({ label: shared ? '함께 하기' : doing.label, at: at.setY(at.y + 1.85), distance: shared ? distance - 2 : distance, act: () => this.start(doing) });
    }
    return prompts;
  }

  quit(): Quit | null {
    return this.now && { label: this.now.ended ? '일어나기' : '그만하기', act: () => this.stop() };
  }

  tools(): Tool[] {
    return [];
  }

  start(doing: Doing): void {
    const { stage } = this;
    const { partner, companion, motion } = stage;
    stage.dropEverything();
    // 상대가 이미 앉아 있으면 다른 자리로, 아니면 가까운 자리로 간다.
    const spots = doing.places.map((place) => this.stand(place)) as [Vector3, Vector3];
    const taken = this.theirs?.id === doing.id && partner?.real ? spots.findIndex((spot) => flatDistance(spot, partner.position) < 0.5) : -1;
    const seat = (taken >= 0 ? 1 - taken : flatDistance(motion.position, spots[0]) <= flatDistance(motion.position, spots[1]) ? 0 : 1) as 0 | 1;
    const step = this.theirs?.id === doing.id ? Math.min(this.theirs.step, doing.steps.length) : 0;
    this.now = { doing, seat, step, since: 0, wait: 0.5, ended: step >= doing.steps.length };
    this.hand = 'none';
    const mine = doing.places[seat];
    const other = doing.places[1 - seat];
    motion.place(spots[seat].x, spots[seat].z, mine.heading);
    motion.position.y = spots[seat].y;
    stage.hold(mine.clip ?? 'idle');
    companion?.strike({ at: spots[1 - seat].toArray(), heading: other.heading, clip: other.clip ?? 'idle' });
    this.focus = spots[0].clone().lerp(spots[1], 0.5);
    this.frame(doing.view ?? null);
    if (!doing.view) {
      stage.rig.yaw = mine.heading + Math.PI - 0.5;
      stage.rig.pitch = -0.1;
      stage.rig.chase = { distance: 3.4 + (stage.engine.camera.aspect < 1 ? 0.7 : 0), height: 0.45, look: heads(mine) ? 0.95 : 1.15, turn: 0, widen: 0 };
    }
    stage.rig.pace = 4;
    if (doing.line) stage.say(doing.line);
    this.tell(-1);
  }

  private frame(view: View | null): void {
    this.framed = view !== null;
    if (!view) return;
    const eye = this.area.at(...view.eye);
    const look = this.area.at(...view.look);
    // 세로로 긴 화면에서는 두 사람이 다 들어오도록 물러선다.
    const back = this.stage.engine.camera.aspect < 0.8 && !view.still ? this.area.room(view.eye, view.look, 0.34) : 0;
    this.shot.target.copy(look);
    this.shot.position.copy(eye).addScaledVector(eye.clone().sub(look), back);
    // 올려다보는 구도에서 땅속으로 내려가지 않게 한다.
    this.shot.position.y = Math.max(this.shot.position.y, eye.y);
    this.stage.rig.chase = null;
  }

  private press(step: Step): void {
    const { now, stage } = this;
    if (!now || now.wait > 0) return;
    if (!step.game) {
      this.advance('');
      this.tell(now.step - 1, '');
      return;
    }
    const at = now.step;
    const { game } = step;
    stage.open((close) =>
      game((result) => {
        close();
        // 창을 여는 동안 상대가 먼저 끝냈으면 그 결과를 따른다.
        if (this.now?.doing !== now.doing || this.now.step !== at) return;
        this.advance(result);
        this.tell(at, result);
      }, close),
    );
  }

  private tell(step: number, note?: string): void {
    if (!this.now) return;
    this.stage.sync.sendEvent({ type: 'doing', id: this.now.doing.id, step, ...(note ? { note } : {}) });
  }

  /** 지금 단계를 끝내고 다음으로 넘어간다. */
  private advance(result: string): void {
    const { now, stage } = this;
    const step = now?.doing.steps[now.step];
    if (!now || !step) return;
    now.step++;
    now.since = 0;
    now.wait = step.wait ?? DEFAULT_WAIT;
    if (step.clip) {
      stage.me.act(step.clip);
      stage.companion?.avatar.act(step.clip);
      stage.sync.sendEvent({ type: 'pose', clip: step.clip });
    }
    if (step.item) {
      this.hand = step.item;
      if (stage.companion) stage.companion.item = itemCode(step.item);
    }
    if (step.view !== undefined) this.frame(step.view);
    this.perform(step, result);
    if (step.line) stage.say(typeof step.line === 'string' ? step.line : step.line(result));
    if (step.hearts && this.focus) stage.world.hearts.emit(this.focus, 1.5, 6);
  }

  private perform(step: Step, result: string): void {
    if (step.sound) cue(this.stage, step.sound);
    step.run?.(result);
  }

  stop(): void {
    const { now, stage } = this;
    if (!now) return;
    this.now = null;
    this.focus = null;
    this.framed = false;
    this.hand = 'none';
    stage.rig.chase = null;
    stage.rig.pace = 3.2;
    if (stage.companion) stage.companion.item = 0;
    stage.companion?.relax();
    const place = now.doing.places[now.seat];
    const spot = this.stand(place);
    const step = heads(place) ? 0.7 : 0;
    stage.motion.place(spot.x + Math.sin(place.heading) * step, spot.z + Math.cos(place.heading) * step, place.heading);
    stage.world.terrain.resolve(stage.motion.position, 0.3);
    stage.rig.yaw = stage.motion.heading;
    stage.hold(null);
    stage.sync.sendEvent({ type: 'doing', id: now.doing.id, step: -2 });
    if (this.theirs?.id !== now.doing.id) now.doing.reset?.();
  }

  onPartner(): void {
    this.theirs = null;
    if (this.now) this.tell(-1);
  }

  onEvent(event: WorldEvent): void {
    if (event.type !== 'doing') return;
    const doing = this.list.find(({ id }) => id === event.id);
    if (!doing) return;
    const { now, stage } = this;
    if (event.step === -2) {
      this.theirs = null;
      if (now?.doing !== doing) doing.reset?.();
      return;
    }
    if (event.step === -1) {
      if (this.theirs?.id !== doing.id) {
        this.theirs = { id: doing.id, step: 0 };
        if (now?.doing !== doing && stage.world.here === this.area) stage.say(`${stage.partnerName} 님이 기다려요. ‘${doing.label}’ 자리로 가 보세요.`);
        // 나중에 온 사람에게 지금까지의 단계를 알려 준다.
        else if (now && now.step > 0) this.tell(now.step - 1);
      }
      return;
    }
    this.theirs = { id: doing.id, step: event.step + 1 };
    if (now?.doing === doing && event.step === now.step) {
      this.advance(event.note ?? '');
      return;
    }
    const step = doing.steps[event.step];
    if (step && now?.doing !== doing) this.perform(step, event.note ?? '');
  }

  update(dt: number): void {
    const { now, stage } = this;
    if (!now) return;
    now.since += dt;
    now.wait = Math.max(0, now.wait - dt);
    now.doing.update?.(dt, now.step, now.since);
    if (now.ended || now.step < now.doing.steps.length || now.wait > 0) return;
    now.ended = true;
    this.hand = 'none';
    if (stage.companion) stage.companion.item = 0;
    if (now.doing.finish) stage.say(now.doing.finish);
    stage.stamp(now.doing.id);
  }
}

export function cue({ sound }: Stage, name: Cue): void {
  switch (name) {
    case 'tick':
      sound.tick(1.2);
      break;
    case 'bell':
      sound.bell(0.7);
      break;
    case 'clack':
      sound.clack(0.7);
      break;
    case 'thud':
      sound.thud(0.6);
      break;
    case 'pour':
      sound.pour();
      break;
    case 'sizzle':
      sound.sizzle();
      break;
    case 'cheer':
      sound.applause();
      break;
    default:
      sound[name]();
  }
}
