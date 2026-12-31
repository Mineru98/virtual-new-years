import { Vector3 } from 'three';
import { keepAwake } from '../core/awake';
import type { Engine } from '../core/engine';
import type { Sound } from '../core/sound';
import { createInvite, inviteUrl, parseInvite, type Invite } from '../net/invite';
import { openLink } from '../net/link';
import { rideNames, type LinkStatus, type PoseData, type Profile, type Together, type Who, type WorldEvent } from '../net/messages';
import { shareLink } from '../net/share';
import { Sync } from '../net/sync';
import type { Transport } from '../net/transport';
import { clipNames, type Avatar, type ClipName } from '../player/avatar';
import { Companion, rideClip, type Buddy } from '../player/buddy';
import { CameraRig, type Shot } from '../player/camera-rig';
import { Input } from '../player/input';
import { Motion, wrapAngle } from '../player/motion';
import { RemotePlayer } from '../player/remote';
import type { Area } from '../areas/area';
import { areaAt, areas, isAreaId, type AreaId } from '../areas/catalog';
import { Keeper } from '../areas/keeper';
import { lands } from '../areas/lands';
import { slotAt } from '../areas/slots';
import { Car } from '../ride/car';
import { prefersReducedMotion } from '../ui/dom';
import { HOW_TO_DRIVE, HudView } from '../ui/hud';
import type { LobbyView } from '../ui/lobby';
import { AREA, draw as drawMap, mapView } from '../ui/map';
import type { MiniMark } from '../ui/minimap';
import { notebook } from '../ui/notebook';
import { areaGuide } from '../ui/area-guide';
import { josa } from '../ui/josa';
import { photoResult, PhotoView } from '../ui/photo';
import { timePicker } from '../ui/sheets';
import { coast, places, type PlaceName } from '../world/places';
import type { World } from '../world/world';
import { flatDistance, type Activity, type Prompt, type Quit, type Stage } from './activity';
import { Clock, clockText, times } from './clock';
import { advance, courseStamp, loadBook, nextStop, stopsOf, type CourseRun } from './course-book';
import { dates, placeNames, type DatePlan } from './dates';
import { Balloon } from './balloon';
import { Beacon } from './beacon';
import { Bell } from './bell';
import { Campfire } from './campfire';
import { Drive } from './drive';
import { Farm } from './farm';
import { Fortune } from './fortune';
import { Hands } from './hands';
import { Items } from './items';
import { Kite } from './kite';
import { Leap } from './leap';
import { Letters } from './letters';
import { Meals } from './meals';
import { Moments } from './moments';
import { PhotoMode } from './photo-mode';
import { Rest } from './rest';
import { SkyShow } from './sky-show';
import { Snowballs } from './snowballs';
import { Stars } from './stars';
import { Sunrise } from './sunrise';
import { Travel } from '../travel/travel';
import { Waltz } from './waltz';
import { Wheel } from './wheel';
import { Yut } from './yut';

type Mode = 'lobby' | 'walk' | 'photo' | 'sheet';

const SEND_INTERVAL = 0.08;
const HEARTBEAT = 1;
/** 입장 화면에서 두 사람이 서 있는 자리 */
const LOBBY = { x: 57, z: 4 };
/** 입장 화면에서 캐릭터의 발밑에 비워 두는 높이(px). 성별 버튼과 이름 입력란이 들어간다. */
const LOBBY_FOOTER = 178;
const POSE_HOLD_SECONDS = 6;
const TRAVEL_REACH = 42;

const statusText: Record<Exclude<LinkStatus, 'connected'>, [string, string]> = {
  searching: ['기다리는 중', '초대 링크 보내기'],
  full: ['이미 두 명이 있는 방이에요', '다른 창을 닫아 주세요'],
  blocked: ['연결하지 못했어요', 'Wi-Fi에 연결한 뒤 다시 들어와 주세요'],
  offline: ['인터넷 연결을 확인해 주세요', '연결되면 자동으로 다시 찾아요'],
};

/** 바로 가기를 눌렀을 때 서는 자리와 바라보는 방향 */
const arrivals: Record<PlaceName, [number, number, number]> = {
  start: [places.start.x + 1, places.start.z - 1, 1.3],
  beach: [places.beach.x - 8, places.beach.z + 2, Math.PI / 2],
  lighthouse: [places.lighthouse.x - 9, places.lighthouse.z + 1, Math.PI / 2],
  observatory: [places.observatory.x + 3, places.observatory.z + 8, 2.7],
  pond: [places.pond.x + 15, places.pond.z + 7, -1.9],
  camp: [places.camp.x + 5, places.camp.z + 1, -1.2],
  village: [places.village.x + 4.5, places.village.z - 6, -0.62],
  belfry: [places.belfry.x + 7.6, places.belfry.z - 5.5, 2.2 + Math.PI],
  harbor: [places.harbor.x - 6, places.harbor.z - 2, 1.1],
  balloon: [places.balloon.x - 1, places.balloon.z + 4, 2.4],
  town: [places.town.x + 1, places.town.z - 40, 0],
  garden: [places.garden.x + 9, places.garden.z + 2, -1.6],
  temple: [places.temple.x + 1, places.temple.z + 9, Math.PI],
  airport: [places.airport.x + 20, places.airport.z + 2, -Math.PI / 2],
  plaza: [places.plaza.x + 2, places.plaza.z + 13, Math.PI],
};

const other = (who: Who): Who => (who === 'a' ? 'b' : 'a');
const flat = ({ x, z }: Vector3): { x: number; z: number } => ({ x, z });

interface Play {
  activities: Activity[];
  drive: Drive;
  hands: Hands;
  leap: Leap;
  letters: Letters;
  photo: PhotoMode;
  rest: Rest;
  keeper: Keeper;
  travel: Travel;
}

export class Game {
  private mode: Mode = 'lobby';
  private readonly input: Input;
  private readonly motion: Motion;
  private readonly rig: CameraRig;
  private readonly car: Car;
  private readonly clock = new Clock();
  private readonly hud: HudView;
  private readonly photoView: PhotoView;
  private readonly lobbyShot: Shot = { position: new Vector3(), target: new Vector3() };
  private readonly point = new Vector3();
  private readonly strides = { me: 0, partner: 0 };
  private readonly done = new Set<string>();
  /** 따라가고 있는 코스의 할 일과, 그 가운데 다음에 할 일 */
  private stops: string[] | null = null;
  private goal: DatePlan | null = null;
  private title = '';
  private runNo = 0;
  private shownCourse: CourseRun | null = null;
  private followed = { name: '', at: -Infinity };
  private who: Who;
  private sync: Sync | null = null;
  private play: Play | null = null;
  private invite: Invite | null = null;
  private remote: RemotePlayer | null = null;
  private companion: Companion | null = null;
  private held: ClipName | null = null;
  private heldFor = Infinity;
  private walkTo: { at: Vector3; heading: number } | null = null;
  private sinceSend = 0;
  private lastSent = '';
  private here: PlaceName | null = null;
  /** 섬의 놀거리와 지금 있는 곳의 놀거리를 합친 목록 */
  private acts: Activity[] = [];
  /** 상대가 어디에 있는지. 처음 보일 때와 옮겨 갈 때만 확인한다. */
  private theirSlot: number | null = null;
  /** 섬에서 해 볼 만한 자리 */
  private shining: Vector3[] = [];

  constructor(
    private readonly engine: Engine,
    private readonly world: World,
    private readonly avatars: Record<Who, Avatar>,
    private readonly sound: Sound,
    private readonly lobby: LobbyView,
    private readonly ui: HTMLElement,
    canvas: HTMLCanvasElement,
    who: Who,
    private readonly connect: (invite: Invite) => Transport = openLink,
  ) {
    this.who = who;
    this.input = new Input(canvas);
    this.motion = new Motion(world.terrain);
    this.motion.onIce = (x, z) => world.onIce(x, z);
    this.rig = new CameraRig(engine, world.terrain, this.input);
    this.car = new Car(world.car, world.terrain);
    this.car.place(52, 21, 2.7);
    engine.scene.add(this.car.group);
    this.hud = new HudView({
      onPartner: () => void this.shareAgain(),
      onBook: () => this.openBook(),
      onMap: () => this.openMap(),
      onPhoto: () => this.startPhoto(),
      onLetter: () => this.play?.letters.openBox(),
      onTime: () => this.openTimes(),
      onMute: (muted) => (sound.muted = muted),
      onCourse: () => this.openBook(true),
    });
    this.photoView = new PhotoView({
      onPose: (pose) => {
        this.play?.photo.pose(pose);
        this.heldFor = Infinity;
      },
      onShoot: () => void this.shoot(),
      onClose: () => this.leavePhoto(),
    });
    ui.append(this.hud.overlay);
    this.input.onStick = (stick) => this.hud.setStick(stick);
    this.standInLobby();
    engine.scene.add(avatars.a.group, avatars.b.group);
    engine.onUpdate((dt, time) => this.update(dt, time));
  }

  // 입장

  pick(who: Who): void {
    this.who = who;
    this.avatars[who].playOnce('wave');
  }

  private standInLobby(): void {
    const { terrain } = this.world;
    for (const [who, side] of [['a', 1], ['b', -1]] as const) {
      const { group } = this.avatars[who];
      // 바다를 등지고 서면 해가 두 사람 뒤에서 떠오른다.
      const z = LOBBY.z + side * 0.55;
      group.position.set(LOBBY.x, terrain.heightAt(LOBBY.x, z), z);
      group.rotation.y = -Math.PI / 2 - side * 0.1;
    }
    this.motion.place(LOBBY.x, LOBBY.z, 0);
    // 첫 화면은 해가 막 떠오른 바다이다.
    this.clock.set({ minutes: 7 * 60 + 37, rate: 0.02, at: Date.now() }, true);
    this.rig.shot = this.lobbyShot;
    this.input.canMove = false;
  }

  /** 입장 버튼을 누른 직후에 호출한다. 공유 창과 소리는 사용자의 조작 안에서만 시작할 수 있다. */
  enter(name: string, alone = false): void {
    this.sound.unlock();
    keepAwake();
    const invited = parseInvite(location.hash);
    this.invite = invited ?? createInvite();
    const hostKey = `newyear:host:${this.invite.room}`;
    const host = !invited || localStorage.getItem(hostKey) === '1';
    if (!invited) {
      localStorage.setItem(hostKey, '1');
      history.replaceState(null, '', inviteUrl(this.invite));
      if (!alone) void this.shareAgain();
    }

    const sync = new Sync(this.connect(this.invite), this.invite.room, host, { name, who: this.who, away: false });
    this.sync = sync;
    // 초대한 방에 처음 들어올 때는 해가 뜨기 전에서 시작한다.
    if (host && Date.now() - sync.world.clock.at > 30 * 60_000) sync.updateWorld({ clock: { minutes: 7 * 60 + 14, rate: 0.1, at: Date.now() } });
    this.clock.set(sync.world.clock, !host);
    const { x, z } = places.start;
    // 둘이 거의 같이 들어와도 겹치지 않게 나란히 선다.
    this.motion.place(x + 1, z + (host ? -1 : 0.2), 1.3);
    this.rig.yaw = 1.3;
    this.rig.pitch = -0.06;
    this.companion = new Companion(this.avatars[other(this.who)], this.world.terrain, this.motion);
    this.play = this.createPlay(sync);
    this.gather();
    this.showMarks();
    this.spread();
    this.shownCourse = sync.world.course ?? null;
    this.showCourse();
    sync.events.on('status', () => this.showPartner());
    sync.events.on('partner', (partner) => this.onPartner(partner));
    sync.events.on('me', (me) => this.changeCharacter(me.who));
    sync.events.on('pose', (pose) => this.remote?.receive(pose));
    sync.events.on('event', (event) => this.onEvent(event));
    sync.events.on('world', () => this.showWorld(false));
    document.addEventListener('visibilitychange', () => sync.setProfile({ away: document.hidden }));
    for (const activity of this.acts) activity.onWorld?.(sync.world, true);
    for (const name of sync.world.stamps) this.done.add(name);

    this.rig.shot = null;
    this.input.canMove = true;
    this.mode = 'walk';
    this.lobby.element.replaceWith(this.hud.element);
    this.showPartner();
    this.hud.showHint();
    this.hud.announce('둘만의 새해 바다', '곧 새해 첫 해가 떠요');
  }

  private createPlay(sync: Sync): Play {
    const stage = this.createStage(sync);
    const drive = new Drive(stage, this.car, this.hud.dash, () => this.hud.showHint(HOW_TO_DRIVE));
    const hands = new Hands(stage, (name, answer) => this.askHands(name, answer));
    const leap = new Leap(stage, hands);
    const letters = new Letters(stage);
    const rest = new Rest(stage);
    const activities: Activity[] = [
      drive,
      new Wheel(stage),
      new Balloon(stage),
      hands,
      leap,
      rest,
      new Sunrise(stage, rest),
      new SkyShow(stage, rest),
      new Campfire(stage, rest),
      new Meals(stage, rest),
      new Bell(stage),
      new Yut(stage),
      new Kite(stage),
      new Farm(stage),
      new Waltz(stage),
      new Fortune(stage),
      new Stars(stage),
      new Beacon(stage),
      letters,
      new Snowballs(stage, () => this.hud.splat()),
      new Moments(stage, hands),
    ];
    const keeper = new Keeper(stage, rest, (id) => void this.enterArea(id));
    const travel = new Travel(stage, { shift: (id, place, text) => this.shift(id, place, text), prepare: (id) => keeper.open(id), done: (id) => this.done.has(id) });
    activities.push(keeper, travel);
    activities.push(new Items(stage, () => this.acts.reduce((found, activity) => found || (activity.item ?? 0), 0)));
    return { activities, drive, hands, leap, letters, photo: new PhotoMode(stage, this.input), rest, keeper, travel };
  }

  /** 놀거리에 필요한 기능만 묶어서 넘긴다. 캐릭터와 상대는 바뀔 수 있으므로 getter로 읽는다. */
  private createStage(sync: Sync): Stage {
    const game = this;
    return {
      engine: this.engine,
      world: this.world,
      sound: this.sound,
      motion: this.motion,
      rig: this.rig,
      input: this.input,
      sync,
      get me() {
        return game.avatars[game.who];
      },
      get partner() {
        return game.partner;
      },
      get companion() {
        return game.remote ? null : game.companion;
      },
      get partnerName() {
        return sync.partner?.name ?? (game.who === 'a' ? '여자친구' : '남자친구');
      },
      get held() {
        return game.held;
      },
      get minutes() {
        return game.clock.minutes;
      },
      setClock: (minutes, rate = 0.1) => sync.updateWorld({ clock: { minutes, rate, at: Date.now() } }),
      say: (text) => this.hud.say(text),
      announce: (text, small) => this.hud.announce(text, small),
      ask: (text, yes, no, answer) => this.hud.ask(text, yes, no, answer),
      hold: (clip) => {
        this.held = clip;
        this.heldFor = Infinity;
        this.hud.hideHint();
      },
      join: (pose) => this.joinPose(pose),
      invite: (pose) => {
        if (this.remote) sync.sendEvent({ type: 'together', ...pose });
        else this.companion?.strike(pose, POSE_HOLD_SECONDS);
      },
      dropEverything: () => this.dropEverything(),
      open: (build) => this.openSheet(build),
      stamp: (name) => this.stamp(name),
    };
  }

  // 상대

  private get partner(): Buddy | null {
    if (this.remote) return this.remote.active ? this.remote : null;
    return this.companion;
  }

  private async shareAgain(): Promise<void> {
    if (!this.invite || this.sync?.partner) return;
    if (this.sync?.status === 'full') {
      this.hud.say('이 링크를 연 다른 창을 닫으면 자동으로 연결돼요.');
      return;
    }
    const result = await shareLink(inviteUrl(this.invite));
    if (result === 'copied') this.hud.say('초대 링크를 복사했어요. 상대에게 붙여 넣어 보내 주세요.');
    if (result === 'failed') this.hud.say('링크를 복사하지 못했어요. 주소창의 주소를 보내 주세요.');
  }

  private showPartner(): void {
    const { sync } = this;
    if (!sync) return;
    if (sync.partner) {
      const { name, away } = sync.partner;
      const id = this.theirSlot === null || this.theirSlot === slotAt(this.motion.position.x, this.motion.position.z) ? null : areaAt(this.theirSlot);
      const where = this.theirSlot === null || this.theirSlot === slotAt(this.motion.position.x, this.motion.position.z) ? '함께 있어요' : id ? `${areas[id].name}에 있어요` : '섬에 있어요';
      this.hud.setPartner({ name, status: away ? '잠시 자리를 비웠어요' : where, connected: !away });
      return;
    }
    const [name, status] = statusText[sync.status === 'connected' ? 'searching' : sync.status];
    this.hud.setPartner({ name, status, connected: false });
  }

  private onPartner(partner: Profile | null): void {
    this.showPartner();
    if (!partner) {
      this.remote = null;
      this.theirSlot = null;
      if (this.sync) this.companion = this.companionFor(other(this.who));
      for (const activity of this.acts) activity.onPartner?.();
      return;
    }
    const isNew = !this.remote;
    const avatar = this.avatars[partner.who];
    if (this.remote?.avatar !== avatar) this.remote = new RemotePlayer(avatar, this.world.terrain);
    for (const activity of this.acts) activity.onPartner?.();
    if (!isNew) return;
    this.play?.hands.letGo();
    this.hud.say(`${partner.name} 님이 들어왔어요.`);
    this.sound.sparkle();
  }

  private companionFor(who: Who): Companion {
    const avatar = this.avatars[who];
    avatar.group.visible = true;
    if (this.companion?.avatar === avatar) {
      this.companion.appear();
      return this.companion;
    }
    return new Companion(avatar, this.world.terrain, this.motion);
  }

  private changeCharacter(who: Who): void {
    this.who = who;
    this.avatars[who].group.visible = true;
    this.hud.say('상대가 같은 캐릭터를 골라서 다른 캐릭터로 바꿨어요.');
  }

  private onEvent(event: WorldEvent): void {
    if (event.type === 'pose') {
      const clip = event.clip === 'bow' ? 'bow' : clipNames.find((name) => name === event.clip);
      if (clip) this.remote?.avatar.act(clip);
    }
    if (event.type === 'together') this.joinPose(event);
    if (event.type === 'travel') this.askTravel(event.place, event.hand === true);
    for (const activity of this.acts) activity.onEvent?.(event);
  }

  /** 손잡기 요청을 보여 준다. 편지를 쓰는 중이면 방해하지 않고 알림만 띄운다. */
  private askHands(name: string, answer: (accepted: boolean) => void): void {
    const text = `${name} 님이 손을 내밀었어요.`;
    if (this.mode === 'sheet' || this.riding) {
      this.hud.say(text);
      answer(false);
      return;
    }
    this.hud.ask(text, '손잡기', '다음에', (accepted) => {
      const joins = accepted && this.mode !== 'sheet';
      if (joins) this.dropEverything();
      answer(joins);
    });
  }

  private askTravel(name: string, hand: boolean): void {
    const [kind, id] = name.split(':');
    const inside = this.world.area?.info.id ?? null;
    const who = this.sync?.partner?.name ?? '상대';
    if (kind === 'area') {
      if (!isAreaId(id) || inside === id || areas[id].kind !== 'room') return;
      // 손을 잡고 들어갔으면 묻지 않고 함께 들어간다.
      if (hand) void this.enterArea(id, false);
      else this.hud.ask(`${who} 님이 ${areas[id].name}에 들어갔어요. 따라 들어갈까요?`, '들어가기', '나중에', (accepted) => accepted && void this.enterArea(id, false));
      return;
    }
    if (kind === 'date') {
      const date = dates.find((candidate) => candidate.id === id);
      if (!date || inside) return;
      this.hud.ask(`${who} 님이 ‘${date.title}’ 하러 갔어요. 따라갈까요?`, '따라가기', '나중에', (accepted) => accepted && void this.hop(id));
      return;
    }
    if (kind === 'island') {
      if (inside !== id) return;
      if (hand) this.leaveArea(false);
      else this.hud.ask(`${who} 님이 밖으로 나갔어요. 같이 나갈까요?`, '나가기', '더 있기', (accepted) => accepted && this.leaveArea(false));
      return;
    }
    const place = (Object.keys(places) as PlaceName[]).find((candidate) => candidate === name);
    if (!place || flatDistance(this.motion.position, places[place]) < TRAVEL_REACH) return;
    this.hud.ask(`${this.sync?.partner?.name ?? '상대'} 님이 ${placeNames[place]}(으)로 갔어요. 따라갈까요?`, '따라가기', '나중에', (accepted) => {
      if (accepted) this.travel(place, false);
    });
  }

  private get riding(): boolean {
    return this.acts.some(({ ride }) => ride) === true;
  }

  /** 하던 일을 멈추고 두 손을 비운다. */
  private dropEverything(): void {
    for (const activity of this.acts) activity.stop?.();
    this.play?.hands.letGo();
    this.held = null;
    this.walkTo = null;
  }

  /** 상대가 부르면 옆자리로 가서 함께 포즈를 취한다. 둘이 동시에 부르면 한 사람만 옮겨 간다. */
  private joinPose({ at, heading, clip: name }: Together): void {
    const busy = this.held !== null && !(this.held.startsWith('heart') && !this.sync?.host);
    const clip = clipNames.find((candidate) => candidate === name);
    if (busy || !clip || this.riding || (this.mode !== 'walk' && this.mode !== 'photo')) return;
    this.walkTo = { at: new Vector3(...at), heading };
    this.held = clip;
    this.heldFor = POSE_HOLD_SECONDS;
    if (this.mode === 'photo') this.play?.photo.face(heading);
  }

  // 월드 상태

  private showWorld(instant: boolean): void {
    if (!this.sync) return;
    const { world } = this.sync;
    this.clock.set(world.clock, instant);
    for (const name of world.stamps) this.done.add(name);
    if ((world.course ?? null) !== this.shownCourse) {
      this.shownCourse = world.course ?? null;
      this.showCourse();
    }
    for (const activity of this.acts) activity.onWorld?.(world, instant);
  }

  /** 따라가는 코스에 있는 일을 마치면 다음 순서로 넘어간다. 두 화면이 함께 알려 와도 한 번만 넘긴다. */
  private follow(name: string): void {
    const run = this.sync?.world.course;
    if (!this.sync || !run || !this.stops) return;
    if (this.followed.name === name && performance.now() - this.followed.at < 15_000) return;
    const next = advance(run, this.stops, name);
    if (!next) return;
    this.followed = { name, at: performance.now() };
    if (nextStop(next, this.stops) >= 0) {
      this.sync.updateWorld({ course: next });
      return;
    }
    this.done.add(courseStamp(run.no));
    this.sync.updateWorld({ course: null, stamps: [...this.done] });
  }

  /** 화면 위쪽에 코스의 다음 할 일을 보여 준다. 상대가 시작하거나 마친 코스도 똑같이 보인다. */
  private showCourse(): void {
    const run = this.sync?.world.course ?? null;
    if (!run) {
      const { title } = this;
      if (title && this.runNo && this.done.has(courseStamp(this.runNo))) {
        window.setTimeout(() => this.hud.announce('코스 완주!', title), 4200);
        this.sound.applause();
      }
      this.runNo = 0;
      this.stops = this.goal = null;
      this.hud.setCourse(null);
      return;
    }
    loadBook().then(
      ({ courses }) => {
        const course = courses.find(({ no }) => no === run.no);
        if (!course || this.sync?.world.course !== run) return;
        const stops = stopsOf(course);
        const at = nextStop(run, stops);
        this.runNo = run.no;
        this.title = course.title;
        this.stops = stops;
        this.goal = dates.find(({ id }) => id === stops[at]) ?? null;
        this.hud.setCourse(this.goal?.title ?? null, `${course.title} · ${run.did.length}/${stops.length}`);
      },
      () => {},
    );
  }

  /** 코스의 다음 할 일이 있는 자리. 다른 나라에 있으면 공항을 가리킨다. */
  private goalSpot(): { x: number; z: number } | null {
    const { goal, world } = this;
    if (!goal) return null;
    const named = (world.here?.activities ?? []).map(({ named }) => named?.get(goal.id)).find(Boolean);
    if (named) return named;
    const inside = world.area;
    if (inside) return inside.exits[0] ? inside.at(...inside.exits[0].at) : null;
    if (!isAreaId(goal.place)) return places[goal.place];
    return areas[goal.place].kind === 'room' ? (this.play?.keeper.doorstep(goal.place) ?? null) : places.airport;
  }

  private stamp(name: string): void {
    this.follow(name);
    const date = dates.find(({ id }) => id === name);
    if (!this.sync || !date || this.done.has(name)) return;
    this.done.add(name);
    this.sync.updateWorld({ stamps: [...this.done] });
    this.sound.ornament();
    this.hud.announce(date.title, `데이트 수첩 ${dates.filter(({ id }) => this.done.has(id)).length} / ${dates.length}`);
  }

  private showMarks(): void {
    const { landmarks, terrain } = this.world;
    const spots = this.play?.rest.benches.map(({ seats }) => seats[0].clone().lerp(seats[1], 0.5)) ?? [];
    spots.push(landmarks.at('mailbox', 0, 0, 0.6), landmarks.at('belfry', 2.6, 0, 0), landmarks.at('yut', 0, 0, 0), landmarks.at('kite', 0, 0, 0), landmarks.at('ferris', 0, 0, 2.6), landmarks.at('balloon', 0, 0, 2.2));
    for (const activity of this.acts) spots.push(...(activity.spots ?? []).map((spot) => spot.clone()));
    for (const spot of spots) spot.y = terrain.heightAt(spot.x, spot.z);
    this.shining = spots;
    this.world.mark(spots);
  }

  // 화면 전환

  private swapView(from: HTMLElement, to: HTMLElement): void {
    if (from.isConnected) from.replaceWith(to);
    else this.ui.prepend(to);
  }

  private startPhoto(): void {
    if (!this.play || this.mode !== 'walk') return;
    this.dropEverything();
    this.mode = 'photo';
    this.input.canMove = false;
    this.play.photo.start();
    this.rig.shot = this.play.photo.shot;
    this.swapView(this.hud.element, this.photoView.element);
  }

  private leavePhoto(): void {
    this.held = null;
    this.companion?.relax();
    this.rig.yaw = wrapAngle(this.motion.heading + Math.PI);
    this.motion.heading = this.rig.yaw;
    this.mode = 'walk';
    this.input.canMove = true;
    this.rig.shot = null;
    this.swapView(this.photoView.element, this.hud.element);
  }

  private async shoot(): Promise<void> {
    const image = await this.engine.capture(this.photoView.frame.getBoundingClientRect());
    this.photoView.blink();
    this.sound.click();
    this.stamp('photo');
    const result = photoResult(image, () => {
      result.remove();
      this.photoView.element.hidden = false;
      this.photoView.shutter.focus({ preventScroll: true });
    });
    this.photoView.element.hidden = true;
    this.hud.overlay.before(result);
    result.querySelector<HTMLElement>('.primary')?.focus({ preventScroll: true });
  }

  private closeSheet: (() => void) | null = null;

  private openSheet(build: (close: () => void) => HTMLElement): boolean {
    // 비행기가 뜨는 동안처럼 장면을 보여 줄 때는 열지 않는다.
    if (this.mode !== 'walk' || (this.play?.travel.ride ?? 0) > 0) return false;
    const opener = document.activeElement;
    let open = true;
    const close = () => {
      if (!open) return;
      open = false;
      this.closeSheet = null;
      this.mode = 'walk';
      this.input.canMove = true;
      this.swapView(element, this.hud.element);
      this.hud.restoreFocus(opener);
    };
    const element = build(close);
    this.closeSheet = close;
    this.mode = 'sheet';
    this.input.reset();
    this.input.canMove = false;
    this.swapView(this.hud.element, element);
    element.querySelector<HTMLElement>('input, textarea, .primary')?.focus({ preventScroll: true });
    return true;
  }

  private openTimes(): void {
    this.openSheet((close) =>
      timePicker(
        times,
        clockText(this.clock.minutes),
        (at) => {
          close();
          this.sync?.updateWorld({ clock: { minutes: at, rate: 0.1, at: Date.now() } });
        },
        close,
      ),
    );
  }

  private openBook(toRun = false): void {
    this.openSheet((close) =>
      notebook({
        done: this.done,
        run: this.sync?.world.course ?? null,
        toRun,
        onStart: ({ no, title }) => {
          close();
          this.sync?.updateWorld({ course: { no, did: [] } });
          this.hud.announce(title, '위에 뜬 할 일을 차례로 해 보세요');
        },
        onQuit: () => {
          close();
          this.runNo = 0;
          this.sync?.updateWorld({ course: null });
        },
        onGo: (date) => {
          close();
          this.goTo(date);
        },
        onClose: close,
      }),
    );
  }

  /** 수첩에서 고른 데이트를 하러 간다. */
  private goTo(date: DatePlan): void {
    const here = this.world.area?.info;
    const { place } = date;
    if (here && here.id === place) {
      this.hop(date.id);
      this.hud.say(date.how);
      return;
    }
    if (here?.kind === 'land' && (!isAreaId(place) || areas[place].kind === 'room')) {
      this.offerHome();
      return;
    }
    if (isAreaId(place)) void this.enterArea(place);
    else if (!here && this.hop(date.id)) this.sync?.sendEvent({ type: 'travel', place: `date:${date.id}` });
    else this.travel(place, true);
    if (!isAreaId(place) || areas[place].kind === 'room') this.hud.say(date.how);
  }

  /** 같은 곳 안에서 놀거리 앞으로 간다. */
  private hop(id: string): boolean {
    const at = this.world.here?.activities.map(({ named }) => named?.get(id)).find(Boolean);
    if (!at) return false;
    this.dropEverything();
    this.input.canMove = false;
    this.hud.curtain(() => this.stand(at.x, at.z, this.motion.heading));
    return true;
  }

  private offerHome(): void {
    this.hud.ask('우리 섬에서 할 수 있어요. 비행기를 타고 돌아갈까요?', '돌아가기', '더 있기', (yes) => yes && this.play?.travel.propose('island', 'plane'));
  }

  /** 방이나 다른 나라 안에서 펼치는 지도 */
  private openGuide(area: Area): void {
    const room = area.info.kind === 'room';
    this.openSheet((close) =>
      areaGuide({
        area,
        me: this.motion.position,
        done: this.done,
        exit: room ? '밖으로 나가기' : '비행기 타고 우리 섬으로 돌아가기',
        onGo: (date) => {
          close();
          this.goTo(date);
        },
        onExit: () => {
          close();
          if (room) this.leaveArea();
          else this.play?.travel.propose('island', 'plane');
        },
        onClose: close,
      }),
    );
  }

  private openMap(): void {
    const { area } = this.world;
    if (area) {
      if (area.info.kind !== 'ride') this.openGuide(area);
      return;
    }
    const finished = new Set((Object.keys(places) as PlaceName[]).filter((place) => dates.some((date) => date.place === place) && dates.every((date) => date.place !== place || this.done.has(date.id))));
    this.openSheet((close) =>
      mapView({
        land: this.world.land,
        me: this.motion.position,
        partner: this.remote?.active ? this.remote.position : null,
        car: this.car.position,
        done: finished,
        onGo: (place) => {
          close();
          this.travel(place, true);
        },
        onCar: () => {
          close();
          this.callCar();
        },
        onClose: close,
      }),
    );
  }

  private gather(): void {
    this.acts = [...(this.play?.activities ?? []), ...(this.world.here?.activities ?? [])];
  }

  /** 케이블카, 열차, 눈썰매처럼 섬 곳곳에 더한 놀거리를 첫 화면이 뜬 뒤에 내려받는다. */
  private spread(): void {
    window.setTimeout(() => {
      this.play?.keeper.spread().then(
        () => {
          this.gather();
          if (!this.world.area) this.showMarks();
        },
        (error: unknown) => console.warn('섬의 놀거리를 받지 못했어요.', error),
      );
    }, 1200);
  }

  /** 건물 안으로 들어간다. 처음이면 그 방을 내려받는 동안 화면을 가린다. */
  private async enterArea(id: AreaId, tell = true): Promise<void> {
    const { play, world } = this;
    if (areas[id].kind !== 'room') {
      this.offerTrip(id);
      return;
    }
    if (world.area?.info.kind === 'land') {
      this.offerHome();
      return;
    }
    if (!play || play.travel.travelling || this.mode !== 'walk' || !this.input.canMove) return;
    const hand = play.hands.role !== null;
    this.dropEverything();
    this.input.canMove = false;
    this.sound.door();
    if (tell) this.sync?.sendEvent({ type: 'travel', place: `area:${id}`, hand });
    const lift = await this.hud.cover(areas[id].name);
    try {
      const area = await play.keeper.open(id);
      if (areas[id].kind === 'room' && !area.exits.some(({ label }) => label === '밖으로 나가기')) area.exits.push({ at: [area.arrive[0], 0, area.arrive[1]], label: '밖으로 나가기', act: () => this.leaveArea() });
      world.enter(area);
      const [x, z, heading] = area.arrive;
      const at = area.at(x, 0, z);
      // 문에서 몇 걸음 들어와 서야 카메라가 물러날 자리가 생긴다.
      const side = this.who === 'a' ? 0.35 : -0.35;
      this.stand(at.x + side * Math.cos(heading) + 1.4 * Math.sin(heading), at.z - side * Math.sin(heading) + 1.4 * Math.cos(heading), heading);
      await this.engine.warm();
      this.hud.announce(areas[id].name);
    } catch (error) {
      console.warn('들어가지 못했습니다', error);
      this.hud.say('안으로 들어가지 못했어요. 인터넷 연결을 확인하고 다시 해 주세요.');
      this.input.canMove = true;
    }
    lift();
  }

  /** 다른 나라는 바로 옮겨 가지 않고 비행기나 배를 타고 간다. */
  private offerTrip(id: AreaId): void {
    const by = lands[id]?.by[0] ?? 'plane';
    if (this.play?.travel.travelling) return;
    this.hud.ask(`${josa(areas[id].name, '은/는')} 비행기를 타고 가요. 지금 떠날까요?`, '떠나기', '나중에', (yes) => yes && this.play?.travel.propose(id, by));
  }

  /** 화면을 가린 동안 다른 곳으로 옮긴다. 여행의 장면을 이을 때 쓴다. */
  private async shift(id: AreaId | null, place: (area: Area | null) => [number, number, number], text: string): Promise<Area | null> {
    const { play, world } = this;
    const lift = await this.hud.cover(text);
    this.closeSheet?.();
    this.dropEverything();
    const area = id && play ? await play.keeper.open(id) : null;
    world.enter(area);
    const [x, z, heading] = place(area);
    const at = area ? area.at(x, 0, z) : new Vector3(x, 0, z);
    const side = this.who === 'a' ? 0.35 : -0.35;
    this.stand(at.x + side * Math.cos(heading), at.z - side * Math.sin(heading), heading);
    await this.engine.warm();
    lift();
    return area;
  }

  /** 건물 밖의 문 앞으로 나온다. */
  private leaveArea(tell = true): void {
    const { play, world } = this;
    const id = world.area?.info.id;
    if (!play || !id || !isAreaId(id)) return;
    const hand = play.hands.role !== null;
    this.dropEverything();
    this.input.canMove = false;
    this.sound.door();
    if (tell) this.sync?.sendEvent({ type: 'travel', place: `island:${id}`, hand });
    this.hud.curtain(() => {
      const step = play.keeper.doorstep(id);
      const { door } = areas[id];
      world.enter(null);
      const heading = door ? world.landmarks.heading(door.spot) : 0;
      this.stand((step?.x ?? places.start.x) + Math.sin(heading) * 0.6 + Math.cos(heading) * (this.who === 'a' ? 0.4 : -0.4), (step?.z ?? places.start.z) + Math.cos(heading) * 0.6 - Math.sin(heading) * (this.who === 'a' ? 0.4 : -0.4), heading);
    });
  }

  /** 옮겨 간 자리에 서고, 카메라와 놀거리를 그곳에 맞춘다. */
  private stand(x: number, z: number, heading: number): void {
    this.gather();
    this.motion.place(x, z, heading);
    this.world.terrain.resolve(this.motion.position, 0.3);
    this.rig.yaw = heading;
    this.rig.pitch = -0.08;
    this.rig.chase = null;
    this.rig.snap();
    if (!this.remote) this.companion?.appear();
    this.input.canMove = this.mode === 'walk';
    this.showPartner();
  }

  /** 상대가 다른 곳에 있으면 화면에 그리지 않고, 처음 만났을 때는 따라갈지 물어본다. */
  private watchPartner(): boolean {
    const { remote } = this;
    if (!remote) return true;
    if (!remote.active) return false;
    const theirs = slotAt(remote.position.x, remote.position.z);
    const mine = slotAt(this.motion.position.x, this.motion.position.z);
    if (theirs !== this.theirSlot) {
      const first = this.theirSlot === null;
      this.theirSlot = theirs;
      this.showPartner();
      const id = areaAt(theirs);
      // 방에 들어갈 때는 알림이 따로 온다. 다른 나라에 혼자 먼저 도착한 상대에게는 언제든 따라갈 수 있게 묻는다.
      if (theirs !== mine && mine === -1 && id && !this.play?.travel.travelling) {
        if (first && areas[id].kind === 'room') this.askTravel(`area:${id}`, false);
        else if (areas[id].kind === 'land') this.hud.ask(`${this.sync?.partner?.name ?? '상대'} 님은 지금 ${areas[id].name}에 있어요. 비행기로 따라갈까요?`, '따라가기', '나중에', (yes) => yes && this.play?.travel.start(id, 'plane', false));
      }
    }
    return theirs === mine;
  }

  /** 먼 곳으로 바로 옮겨 간다. 함께 다니던 캐릭터도 따라온다. */
  private travel(place: PlaceName, tell: boolean): void {
    if (this.play?.travel.travelling) return;
    if (this.world.area?.info.kind === 'land') {
      this.offerHome();
      return;
    }
    this.dropEverything();
    this.input.canMove = false;
    this.hud.curtain(() => {
      this.world.enter(null);
      this.stand(...arrivals[place]);
    });
    if (tell) this.sync?.sendEvent({ type: 'travel', place });
  }

  /** 세워 둔 차를 가까운 길가로 부른다. */
  private callCar(): void {
    const { play, motion, world } = this;
    if (!play || !this.sync) return;
    if (play.drive.riding || this.partner?.ride) {
      this.hud.say('지금 타고 있는 차예요.');
      return;
    }
    const { points, tangents } = world.land.loop;
    let best = 0;
    points.forEach((point, i) => {
      if (flatDistance(point, motion.position) < flatDistance(points[best], motion.position)) best = i;
    });
    const heading = Math.atan2(tangents[best].x, tangents[best].z);
    this.sync.updateWorld({ car: [points[best].x - tangents[best].z * 2.2, points[best].z + tangents[best].x * 2.2, heading] });
    this.sound.horn();
    this.hud.say('가까운 길가에 차를 세워 두었어요.');
  }

  // 매 프레임

  private update(dt: number, time: number): void {
    this.clock.update(dt);
    this.world.minutes = this.clock.minutes;
    if (this.mode === 'lobby') this.updateLobby(dt, time);
    else this.updateMe(dt);
    this.updatePartner(dt);
    if (this.mode === 'lobby') this.car.pose(dt);
    for (const activity of this.acts) activity.update(dt, time);
    const riding = this.acts.some(({ ride }) => ride) === true;
    this.rig.frame = this.acts.find(({ view }) => view)?.view ?? null;
    const focus = this.acts.reduce<Vector3 | null>((found, activity) => found ?? activity.focus ?? null, null) ?? this.motion.position;
    this.rig.update(dt, focus, this.motion.heading, this.motion.speed, !riding && this.partner ? this.partner.position : null);
    this.world.update(dt, time, focus);
    this.sound.setWaves(this.world.area ? this.world.area.waves : 1 / (1 + (Math.max(0, coast(focus.z) - focus.x) / 34) ** 2));
    if (this.mode === 'lobby') return;
    this.hud.setClock(clockText(this.clock.minutes));
    if (!this.world.area) this.watchPlace();
    if (this.mode === 'walk') this.updatePrompt();
    const { ride } = this.play?.travel ?? { ride: 0 };
    this.hud.minimap.element.hidden = ride > 0 || this.world.area?.info.kind === 'ride';
    if (this.hud.minimap.due(dt)) this.drawMinimap(time);
  }

  private updateLobby(dt: number, time: number): void {
    const { camera } = this.engine;
    const height = window.innerHeight;
    const wide = camera.aspect > 1;
    const back = wide && height > 600 ? 6.4 : wide ? 5.6 : 5.9;
    // 화면 크기와 방향이 달라도 발밑의 버튼이 캐릭터를 가리지 않도록 시선의 높이를 맞춘다.
    const feet = Math.atan((1 - (2 * LOBBY_FOOTER) / height) * Math.tan((camera.fov * Math.PI) / 360));
    const ground = this.avatars.a.group.position.y;
    const eye = 1.25;
    const tilt = feet - Math.atan(eye / back);
    const sway = prefersReducedMotion() ? 0 : Math.sin(time * 0.16) * 0.5;
    this.lobbyShot.position.set(LOBBY.x - back, ground + eye, LOBBY.z + sway - 0.7);
    this.lobbyShot.target.set(LOBBY.x - back + 10, ground + eye + Math.tan(tilt) * 10, LOBBY.z + sway * 0.4 - 0.1);
    for (const who of ['a', 'b'] as const) {
      this.avatars[who].update(dt);
      const screen = this.engine.project(this.point.copy(this.avatars[who].group.position));
      if (screen) this.lobby.movePick(who, screen.x, screen.y + 6);
    }
  }

  private updateMe(dt: number): void {
    const avatar = this.avatars[this.who];
    const riding = this.acts.find((activity) => activity.ride);
    if (riding?.ride) {
      // 탈것에 앉아 있으면 자리는 탈것이 정한다.
      const clip = riding.stance ?? rideClip(riding.ride);
      avatar.setBase(clip);
      avatar.update(dt);
      this.sound.setSkating(0);
      this.sendPose(dt, clip);
      return;
    }
    const clip = this.move(dt);
    avatar.setBase(clip, this.motion.speed);
    avatar.update(dt);
    avatar.group.position.copy(this.motion.position);
    avatar.group.rotation.set(0, this.motion.heading, 0);
    this.sound.setSkating(this.motion.gait === 'skate' ? this.motion.speed : 0);
    this.sendPose(dt, clip);
  }

  /** 지금 상황에 맞게 위치를 옮기고, 재생할 동작을 돌려준다. */
  private move(dt: number): ClipName {
    const { motion, play } = this;
    if (this.mode === 'photo') play?.photo.update();
    if (this.mode !== 'walk') this.input.move.set(0, 0);

    const pushed = this.input.move.length();
    if (this.held) {
      this.heldFor -= dt;
      if (this.heldFor <= 0 || (this.mode === 'walk' && pushed > 0.45 && !this.acts.some(({ steering }) => steering))) this.release();
    }
    if (this.walkTo) this.stepAside(dt);
    if (this.held) {
      motion.speed = 0;
      return this.held;
    }
    if (!play?.hands.follow(dt, pushed)) {
      motion.update(dt, this.input.move, this.rig.yaw);
      if (this.mode === 'walk') {
        this.leavePrints('me', motion.position, motion.heading, motion.speed, dt);
        if (motion.speed > 0.4) this.hud.guide();
      }
    }
    return motion.gait;
  }

  private release(): void {
    for (const activity of this.acts) activity.stop?.();
    this.held = null;
    this.walkTo = null;
  }

  /** 사진을 찍을 때 상대가 알려 준 자리로 짧게 옮겨 간다. */
  private stepAside(dt: number): void {
    if (!this.walkTo) return;
    const ease = 1 - Math.exp(-6 * dt);
    this.motion.position.lerp(this.walkTo.at, ease);
    this.motion.heading = wrapAngle(this.motion.heading + wrapAngle(this.walkTo.heading - this.motion.heading) * ease);
    if (this.motion.position.distanceTo(this.walkTo.at) < 0.02) this.walkTo = null;
  }

  private updatePartner(dt: number): void {
    const buddy = this.remote ?? this.companion;
    if (!buddy) return;
    buddy.update(dt);
    const travel = this.play?.travel;
    const aboard = rideNames[buddy.ride >> 1] === 'trip';
    buddy.avatar.group.visible = buddy.active && this.watchPartner() && !travel?.unseen && (!aboard || travel?.travelling === true);
    this.avatars[this.who].group.visible = !travel?.unseen;
    if (buddy.ride === 0) this.leavePrints('partner', buddy.position, buddy.heading, buddy.speed, dt);
  }

  private sendPose(dt: number, clip: ClipName): void {
    this.sinceSend += dt;
    if (!this.sync || this.sinceSend < SEND_INTERVAL) return;
    const round = (v: number) => Math.round(v * 100) / 100;
    const { position, heading } = this.motion;
    const activities = this.acts;
    const item = activities.reduce((found, activity) => found || (activity.item ?? 0), 0);
    const ride = activities.reduce((found, activity) => found || (activity.ride ?? 0), 0);
    const pose: PoseData = [round(position.x), round(position.z), round(heading), clipNames.indexOf(clip), item, ride];
    const key = pose.join();
    if (key === this.lastSent && this.sinceSend < HEARTBEAT) return;
    this.lastSent = key;
    this.sinceSend = 0;
    this.sync.sendPose(pose);
  }

  /** 모래와 눈 위에는 발자국이 남고, 길과 나무 바닥에서는 소리만 난다. */
  private leavePrints(whose: 'me' | 'partner', position: Vector3, heading: number, speed: number, dt: number): void {
    const { land, terrain, prints, area } = this.world;
    const { x: px, z: pz } = position;
    if (speed < 0.3 || this.world.onIce(px, pz) || (whose === 'me' ? this.avatars[this.who] : this.partner?.avatar)?.airborne) return;
    const stride = speed > 2.5 ? 1 : 0.62;
    const before = this.strides[whose];
    const after = before + (speed * dt) / stride;
    this.strides[whose] = after;
    if (Math.floor(before) === Math.floor(after)) return;
    const raised = !area && terrain.heightAt(px, pz) > land.heightAt(px, pz) + 0.05;
    const snow = this.world.snowAt(px, pz) > 0.35;
    const hard = area ? area.floor === 'stone' && !snow : raised || land.roadAt(px, pz) < 4;
    const sand = area ? area.floor === 'sand' : position.y < 2.4 && land.grassAt(px, pz) < 0.3;
    if (!hard && (snow || sand)) {
      const side = Math.floor(after) % 2 === 0 ? 0.095 : -0.095;
      const x = px + Math.cos(heading) * side;
      const z = pz - Math.sin(heading) * side;
      prints.stamp(x, terrain.heightAt(x, z), z, heading + Math.PI);
    }
    if (whose === 'me') this.sound.footstep(hard ? 'stone' : snow ? 'snow' : 'sand', speed > 2.5 ? 1 : 0.7);
  }

  /** 새로운 곳에 들어서면 이름을 보여 준다. */
  private watchPlace(): void {
    const { x, z } = this.motion.position;
    const found = (Object.keys(places) as PlaceName[]).find((name) => name !== 'start' && Math.hypot(places[name].x - x, places[name].z - z) < (name === this.here ? 32 : 24)) ?? null;
    if (found === this.here) return;
    this.here = found;
    if (found) this.hud.announce(placeNames[found]);
  }

  private drawMinimap(time: number): void {
    const { world, motion, play } = this;
    if (!play) return;
    const { area } = world;
    const marks: MiniMark[] = [];
    const goal = this.goalSpot();
    if (goal) marks.push({ x: goal.x, z: goal.z, kind: 'goal' });
    if (this.remote?.active && this.theirSlot === slotAt(motion.position.x, motion.position.z)) marks.push({ x: this.remote.position.x, z: this.remote.position.z, kind: 'partner' });
    if (!area) {
      marks.push({ x: this.car.position.x, z: this.car.position.z, kind: 'car' });
      for (const { x, z } of play.keeper.spots) marks.push({ x, z, kind: 'door' });
      for (const { x, z } of this.shining) marks.push({ x, z, kind: 'spot' });
      this.hud.minimap.draw({ picture: drawMap(world.land), rect: [AREA.west, AREA.east, AREA.north, AREA.south], reach: 62, me: { ...flat(motion.position), heading: motion.heading }, marks }, time);
      return;
    }
    const drawing = area.drawing();
    if (!drawing) return;
    const shift = area.at(0, 0, 0);
    for (const { x, z } of area.doings.spots) marks.push({ x, z, kind: 'spot' });
    for (const { at } of area.exits) marks.push({ x: shift.x + at[0], z: shift.z + at[2], kind: 'door' });
    const [x0, x1, z0, z1] = drawing.rect;
    this.hud.minimap.draw({ picture: drawing.canvas, rect: [x0 + shift.x, x1 + shift.x, z0 + shift.z, z1 + shift.z], reach: area.indoor ? Math.min(12, Math.max(x1 - x0, z1 - z0) * 0.55) : 46, me: { ...flat(motion.position), heading: motion.heading }, marks, indoor: area.indoor !== null }, time);
  }

  private updatePrompt(): void {
    const { play } = this;
    // 상대에게 답하는 중이거나, 정해진 구도를 보여 줄 때는 버튼을 숨긴다.
    if (!play || this.hud.asking || this.rig.shot) {
      this.hud.setPrompt(null);
      this.hud.setSide(null);
      this.hud.setTools([]);
      return;
    }
    const at = this.motion.position;
    const quit = this.acts.reduce<Quit | null>((found, activity) => found ?? activity.quit?.() ?? null, null);
    const riding = this.acts.some(({ ride }) => ride);
    // 무언가를 타거나 놀고 있는 동안에는 그 놀거리의 버튼만 보여 준다. 앉아 있을 때는 옆의 놀거리도 함께 할 수 있다.
    const busy = this.acts.find((activity) => activity !== play.hands && activity !== play.rest && (activity.ride || activity.quit?.()));
    const open = busy ? [busy] : this.acts;
    const prompts = open.filter((activity) => activity !== play.hands).flatMap((activity) => activity.prompts(at));
    const nearest = prompts.reduce<Prompt | null>((best, prompt) => (!best || prompt.distance < best.distance ? prompt : best), null);
    const [hand] = this.held || riding || busy ? [] : play.hands.prompts(at);

    // 놀거리와 손잡기를 함께 할 수 있는 곳에서는 놀거리를 원래 자리에, 손잡기를 보조 자리에 보여 준다.
    const main = nearest ?? hand;
    const side = quit ?? (nearest && hand ? hand : null);
    this.hud.setSide(side?.label ?? null, side?.act);
    const tools = open.flatMap((activity) => activity.tools?.() ?? []);
    this.hud.setTools(busy || this.held || riding || !this.input.canMove ? tools : [...tools, play.leap.button]);
    if (!main) {
      this.hud.setPrompt(null);
      return;
    }
    const screen = (main.fixed ? null : this.engine.project(main.at, 64)) ?? { x: window.innerWidth / 2, y: window.innerHeight * 0.4 };
    this.hud.setPrompt(main, screen.x, screen.y);
  }

  /** 화면 캡처와 자동 테스트에서만 사용한다. */
  get debug() {
    const { mode, motion, rig, sync, play, remote, companion, car, input, clock } = this;
    return { mode, motion, rig, sync, play, remote, companion, car, input, clock, startPhoto: () => this.startPhoto(), travel: (place: PlaceName) => this.travel(place, true), enter: (id: AreaId) => this.enterArea(id), leave: () => this.leaveArea(), visit: (id: AreaId) => this.shift(id, (area) => area?.arrive as [number, number, number], ''), acts: this.acts };
  }
}
