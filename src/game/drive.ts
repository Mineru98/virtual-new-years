import { Quaternion, Vector3 } from 'three';
import type { CarData, WorldEvent, WorldState } from '../net/messages';
import type { EngineState } from '../core/sound';
import { Companion } from '../player/buddy';
import type { Car } from '../ride/car';
import { TOP_GEAR } from '../ride/gearbox';
import { Rush } from '../ride/rush';
import { prefersReducedMotion } from '../ui/dom';
import type { Dash } from '../ui/dash';
import { flatDistance, type Activity, type Prompt, type Quit, type Stage, type Tool } from './activity';

const REACH = 2.7;
const SEND_INTERVAL = 0.08;
/** messages.ts의 rideNames에서 자동차의 번호 */
const CAR = 1;

/** 둘이 함께 타는 자동차 데이트. 먼저 탄 사람이 운전하고, 다른 사람은 옆자리에 앉는다. */
export class Drive implements Activity {
  /** 내가 앉은 자리. 0은 운전석, 1은 옆자리이다. */
  seat: number | null = null;
  private cruising = false;
  /** 내리려고 차를 세우는 중이면 true */
  private stopping = false;
  private driver: 'me' | 'them' | 'helper' | null = null;
  private sinceSend = 0;
  private incoming: CarData | null = null;
  /** 상대의 차 소식을 받은 뒤 지난 시간 */
  private age = 0;
  private driven = 0;
  /** 땅에 닿거나 부딪힌 뒤 화면이 떨리는 폭 */
  private jolt = 0;
  private sputter = 0;
  private cheered = 0;
  /** 손으로 바꾸는 방법을 이미 알려 주었는지 여부 */
  private taught = false;
  private readonly rush = new Rush();
  private readonly calm = prefersReducedMotion();
  private readonly seatAt = new Vector3();
  private readonly seatTurn = new Quaternion();

  constructor(
    private readonly stage: Stage,
    private readonly car: Car,
    private readonly dash: Dash,
    private readonly onDrive: () => void = () => {},
  ) {
    stage.sync.events.on('car', (data) => {
      this.incoming = data;
      this.age = 0;
    });
    stage.world.group.add(this.rush.mesh);
    dash.actions = { shift: (step) => this.shift(step), auto: () => this.automatic() };
  }

  /** 상대가 앉은 자리. 차에 없으면 null이다. */
  private get theirs(): number | null {
    const { partner } = this.stage;
    if (!partner || partner.ride >> 1 !== CAR) return null;
    return partner.ride & 1;
  }

  get ride(): number {
    return this.seat === null ? 0 : CAR * 2 + this.seat;
  }

  get riding(): boolean {
    return this.seat !== null;
  }

  /** 상대가 들어오거나 나가면, 따라다니는 캐릭터가 빈 자리를 채운다. */
  onPartner(): void {
    const { companion } = this.stage;
    if (companion && this.seat !== null) companion.ride = CAR * 2 + (1 - this.seat);
  }

  stop(): void {
    this.leave();
  }

  prompts(player: Vector3): Prompt[] {
    if (this.seat !== null) return [];
    const { partner, partnerName } = this.stage;
    const distance = flatDistance(player, this.car.position);
    if (distance > REACH) return [];
    const at = this.car.position.clone().add(new Vector3(0, 1.75, 0));
    if (this.theirs === 0) return [{ label: '옆자리에 타기', at, distance: distance - 1, act: () => this.enter(1) }];
    const helper = partner && !partner.real;
    return [
      {
        label: '운전하기',
        at,
        distance: distance - 1,
        act: () => this.enter(0),
        other: helper ? { label: `${partnerName}에게 운전 맡기기`, act: () => this.enter(1) } : undefined,
      },
    ];
  }

  quit(): Quit | null {
    return this.seat === null ? null : { label: '내리기', act: () => this.pullOver() };
  }

  tools(): Tool[] {
    if (this.seat === null) return [];
    const horn: Tool = { icon: 'horn', label: '경적 울리기', act: () => this.honk() };
    const jump: Tool = { icon: 'jump', label: '점프', act: () => this.hop() };
    if (this.seat === 1) {
      if (this.theirs !== null) return [horn, jump];
      return [{ icon: 'route', label: '운전석으로 옮기기', act: () => (this.seat = 0) }, horn, jump];
    }
    return [
      {
        icon: 'route',
        label: this.cruising ? '직접 운전하기' : '알아서 달리기',
        on: this.cruising,
        act: () => {
          this.cruising = !this.cruising;
          this.stage.say(this.cruising ? '해안 도로를 따라 알아서 달려요. ＋를 누르면 더 빨라져요.' : '다시 직접 운전해요.');
        },
      },
      horn,
      jump,
    ];
  }

  /** +나 -를 누르면 기어를 한 단 바꾼다. 알아서 달리는 동안에는 쓸 수 있는 가장 높은 기어를 바꾼다. */
  private shift(step: 1 | -1): void {
    const { car, stage } = this;
    if (this.seat !== 0) return;
    if (this.cruising) {
      const next = car.pace + step;
      if (next < 1) return;
      if (next > TOP_GEAR) stage.say('이미 가장 빠르게 달리고 있어요.');
      else {
        car.pace = next;
        stage.say(next === TOP_GEAR ? '6단까지 올려서 시원하게 달려요.' : `${next}단까지만 올리고 ${next < 4 ? '천천히' : '알맞게'} 달려요.`);
      }
      return;
    }
    if (!car.gearbox.shift(step, car.speed)) {
      if (step < 0 && car.gearbox.gear > 1 && !car.gearbox.shifting) stage.say('지금은 너무 빨라서 내릴 수 없어요.');
      return;
    }
    if (this.taught) return;
    this.taught = true;
    stage.say('이제 직접 변속해요. 가운데의 수동을 누르면 자동으로 돌아가요.');
  }

  private automatic(): void {
    if (this.cruising || this.car.gearbox.auto) return;
    this.car.gearbox.auto = true;
    this.stage.say('다시 알아서 변속해요.');
  }

  /** 차가 통째로 튀어 오른다. 옆자리에서도 누를 수 있다. */
  private hop(): void {
    if (this.leap()) this.stage.sync.sendEvent({ type: 'hop', car: true });
  }

  private leap(): boolean {
    const { car, stage } = this;
    if (!car.hop()) return false;
    stage.sound.leap();
    const { partner } = stage;
    if (partner instanceof Companion && this.cheered <= 0) {
      this.cheered = 6;
      partner.avatar.playOnce('cheer');
    }
    return true;
  }

  private honk(): void {
    this.stage.sound.horn();
    this.stage.sync.sendEvent({ type: 'horn' });
  }

  enter(seat: number): void {
    const { stage, car } = this;
    stage.dropEverything();
    this.seat = seat;
    this.stopping = false;
    this.cruising = false;
    this.incoming = null;
    stage.sound.door();
    stage.rig.yaw = car.heading;
    stage.rig.pitch = -0.12;
    if (seat === 0) this.onDrive();
    const { partner } = stage;
    // 혼자일 때는 따라다니는 캐릭터가 남은 자리에 탄다.
    if (partner instanceof Companion) partner.ride = CAR * 2 + (1 - seat);
  }

  /** 달리는 중에는 먼저 차를 세우고 나서 내린다. 상대가 몰고 있으면 바로 내린다. */
  private pullOver(): void {
    if (Math.abs(this.car.speed) < 3 || (this.seat === 1 && this.stage.partner?.real)) this.leave();
    else this.stopping = true;
  }

  leave(): void {
    this.stopping = false;
    if (this.seat === null) return;
    const { stage, car } = this;
    const at = car.exit(this.seat);
    stage.motion.place(at.x, at.z, car.heading);
    this.seat = null;
    this.cruising = false;
    this.dash.show(null);
    stage.rig.chase = null;
    stage.sound.door();
    stage.sound.setEngine(null);
    const { partner } = stage;
    if (partner instanceof Companion) {
      partner.ride = 0;
      partner.position.copy(car.exit(1));
    }
    if (this.theirs !== 0) this.park();
  }

  /** 세운 자리를 저장해서 다음에 들어와도 그 자리에 있게 한다. */
  private park(): void {
    this.car.speed = 0;
    const { position, heading } = this.car;
    this.stage.sync.updateWorld({ car: [Math.round(position.x * 100) / 100, Math.round(position.z * 100) / 100, Math.round(heading * 100) / 100] });
  }

  onEvent(event: WorldEvent): void {
    if (event.type === 'horn') this.stage.sound.horn();
    if (event.type === 'hop' && event.car) this.leap();
  }

  onWorld({ car }: WorldState, instant: boolean): void {
    if (this.seat === 0 || (this.theirs === 0 && !instant)) return;
    if (instant || flatDistance(this.car.position, { x: car[0], z: car[1] }) > 0.5) this.car.place(...car);
  }

  /** 앉은 자리에 맞게 캐릭터를 놓는다. */
  private sit(index: number, group: { position: Vector3; quaternion: Quaternion }): void {
    this.car.seat(index, this.seatAt, this.seatTurn);
    group.position.copy(this.seatAt);
    group.quaternion.copy(this.seatTurn);
  }

  update(dt: number): void {
    const { stage, car } = this;
    const { input, motion, partner, rig, sound, sync, world } = stage;
    const { theirs } = this;
    const driver = this.seat === 0 ? 'me' : theirs === 0 ? (partner?.real ? 'them' : 'helper') : null;
    // 상대가 차를 세우고 내리면 상대가 알려 준 자리에 맞춘다. 갑자기 끊겼을 때는 떠나온 곳이 적혀 있으므로 그대로 둔다.
    const [x, z, heading] = sync.world.car;
    if (driver === null && this.driver === 'them' && flatDistance(car.position, { x, z }) < 60) car.place(x, z, heading);
    this.driver = driver;
    if (this.stopping && driver !== 'them' && driver !== null) {
      if (world.land.roadAt(car.position.x, car.position.z) < 5) car.cruise(dt, world.land.loop, true);
      else car.drive(dt, -0.9, 0);
      this.load = 0;
      if (driver === 'me') this.send(dt);
      if (car.speed < 0.8) this.leave();
    } else if (driver === 'me') {
      const { move } = input;
      if (move.length() > 0.55 && this.cruising) this.cruising = false;
      this.load = Math.max(0, move.y);
      if (this.cruising) {
        car.cruise(dt, world.land.loop);
        this.load = Math.max(0, Math.min(1, car.surge * 0.25 + 0.3));
      } else {
        const gas = Math.max(-1, Math.min(1, move.y * 1.35));
        car.drive(dt, gas, -Math.sign(move.x) * Math.min(1, Math.abs(move.x) * 1.15) ** 1.4);
      }
      this.send(dt);
    } else if (driver === 'helper') {
      car.cruise(dt, world.land.loop);
      this.load = Math.max(0, Math.min(1, car.surge * 0.25 + 0.3));
    } else if (driver === 'them' && this.incoming) {
      this.age += dt;
      car.follow(dt, this.age, this.incoming);
      this.load = Math.max(0, Math.min(1, car.surge * 0.3 + 0.2));
    } else if (driver === null && Math.abs(car.speed) > 0.01) {
      car.drive(dt, 0, 0);
    }
    car.pose(dt);
    car.brake((driver === 'me' && !this.cruising && input.move.y < -0.1 && car.speed > 0.5) || (car.surge < -2.6 && !car.gearbox.shifting));
    const far = flatDistance(this.seat === null ? motion.position : car.position, car.position);
    const near = 1 / (1 + (far / 9) ** 2);
    if (driver !== null) this.feel(dt, near);
    if (world.posts.update(dt, car.position.x, car.position.z, car.heading, car.speed)) sound.knock(0.5 * near);

    if (car.bumped > 0) {
      sound.thud(Math.min(1, car.bumped / 9));
      if (this.seat !== null && car.bumped > 3) navigator.vibrate?.(40);
      this.jolt = Math.max(this.jolt, Math.min(0.1, car.bumped * 0.012));
      car.bumped = 0;
    }
    if (partner && theirs !== null) {
      this.sit(theirs, partner.avatar.group);
      partner.position.copy(partner.avatar.group.position);
    }
    if (this.seat === null) {
      if (driver !== null) sound.setEngine(this.engine(), near);
      this.rush.update(dt, car.position, car.heading, 0, 0);
      return;
    }
    this.sit(this.seat, stage.me.group);
    // 차가 뛰어오르는 것이 보이도록 카메라는 땅의 높이를 따라간다.
    motion.position.copy(car.position).y -= car.air * 0.85;
    motion.heading = car.heading;
    motion.speed = Math.abs(car.speed);
    sound.setEngine(this.engine());
    const { gearbox, speed, surge, steer } = car;
    const mode = this.cruising ? `${car.pace}단까지` : gearbox.auto ? '자동' : '수동';
    this.dash.show({ gearbox, speed, mine: this.seat === 0, mode });
    // 빠를수록 시야가 넓어지고 차에 바짝 붙는다. 힘을 받으면 차가 앞서 나가고, 기어를 바꾸는 순간에는 다시 가까워진다.
    const rate = Math.min(1, Math.abs(speed) / 32);
    const tall = stage.engine.camera.aspect < 1;
    const pull = this.calm ? 0 : Math.max(-6, Math.min(7, surge));
    this.jolt *= Math.exp(-7 * dt);
    rig.chase = {
      distance: (tall ? 7.2 : 6.1) - rate * (tall ? 1.5 : 1.3) + pull * 0.1,
      height: (tall ? 1.25 : 0.95) - rate * 0.3,
      look: 1.05,
      turn: 2.3 + rate * 1.6,
      widen: this.calm ? 6 : 2 + rate ** 1.2 * 24 + pull * 0.45,
      rush: { shake: this.calm ? 0 : rate ** 3 * 0.011 + this.jolt, roll: this.calm ? 0 : -Math.max(-0.055, Math.min(0.055, steer * speed * 0.012)) },
    };
    this.rush.update(dt, car.position, car.heading, speed, this.calm ? 0 : Math.max(0, Math.min(1, (speed - 11) / 15)));
    this.driven += Math.abs(car.speed) * dt;
    if (this.driven > 60) {
      this.driven = 0;
      stage.stamp('drive');
    }
  }

  private load = 0;

  private engine(): EngineState {
    const { speed, gearbox } = this.car;
    return { speed: Math.abs(speed), rpm: gearbox.rpm, load: gearbox.shifting ? 0 : this.load };
  }

  /** 기어가 바뀌고, 한계에 닿고, 뛰었다가 내려앉는 순간을 소리와 떨림으로 알려 준다. */
  private feel(dt: number, near: number): void {
    const { car, stage } = this;
    const { gearbox } = car;
    const { sound, world } = stage;
    this.cheered -= dt;
    if (gearbox.shifted !== 0) {
      sound.shift(gearbox.shifted > 0, near);
      gearbox.shifted = 0;
      if (this.seat !== null) navigator.vibrate?.(14);
    }
    this.sputter -= dt;
    if (gearbox.limiting && !car.flying && this.sputter <= 0) {
      this.sputter = 0.085;
      sound.limiter(near);
    }
    if (car.landed > 0) {
      const force = Math.min(1, car.landed / 8);
      sound.thud(force * near);
      if (this.seat !== null) navigator.vibrate?.(30);
      this.jolt = Math.max(this.jolt, force * 0.05);
      const at = car.position.clone();
      at.y += 0.12;
      world.bursts.emit(at, Math.round(14 + force * 26));
      car.landed = 0;
    }
  }

  private send(dt: number): void {
    this.sinceSend += dt;
    if (this.sinceSend < SEND_INTERVAL) return;
    this.sinceSend = 0;
    const round = (v: number, k: number) => Math.round(v * k) / k;
    const { position, heading, speed, steer, gearbox } = this.car;
    this.stage.sync.sendCar([round(position.x, 100), round(position.z, 100), round(heading, 1000), round(speed, 100), round(steer, 1000), gearbox.gear]);
  }
}
