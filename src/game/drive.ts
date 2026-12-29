import { Quaternion, Vector3 } from 'three';
import type { CarData, WorldEvent, WorldState } from '../net/messages';
import { Companion } from '../player/buddy';
import type { Car } from '../ride/car';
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
  private sinceSend = 0;
  private incoming: CarData | null = null;
  private driven = 0;
  private readonly seatAt = new Vector3();
  private readonly seatTurn = new Quaternion();

  constructor(
    private readonly stage: Stage,
    private readonly car: Car,
    private readonly onDrive: () => void = () => {},
  ) {
    stage.sync.events.on('car', (data) => (this.incoming = data));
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
    return this.seat === null ? null : { label: '내리기', act: () => this.leave() };
  }

  tools(): Tool[] {
    if (this.seat === null) return [];
    const horn: Tool = { icon: 'horn', label: '경적 울리기', act: () => this.honk() };
    if (this.seat === 1) {
      if (this.theirs !== null) return [horn];
      return [{ icon: 'route', label: '운전석으로 옮기기', act: () => (this.seat = 0) }, horn];
    }
    return [
      {
        icon: 'route',
        label: this.cruising ? '직접 운전하기' : '알아서 달리기',
        on: this.cruising,
        act: () => {
          this.cruising = !this.cruising;
          this.stage.say(this.cruising ? '해안 도로를 따라 알아서 달려요. 경치를 구경하세요.' : '다시 직접 운전해요.');
        },
      },
      horn,
    ];
  }

  private honk(): void {
    this.stage.sound.horn();
    this.stage.sync.sendEvent({ type: 'horn' });
  }

  enter(seat: number): void {
    const { stage, car } = this;
    stage.dropEverything();
    this.seat = seat;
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

  leave(): void {
    if (this.seat === null) return;
    const { stage, car } = this;
    const at = car.exit(this.seat);
    stage.motion.place(at.x, at.z, car.heading);
    this.seat = null;
    this.cruising = false;
    stage.rig.chase = null;
    stage.sound.door();
    stage.sound.setEngine(0, false);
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
    const { input, motion, partner, rig, sound, world } = stage;
    const { theirs } = this;
    const driver = this.seat === 0 ? 'me' : theirs === 0 ? (partner?.real ? 'them' : 'helper') : null;
    if (driver === 'me') {
      const { move } = input;
      if (move.length() > 0.55 && this.cruising) this.cruising = false;
      if (this.cruising) car.cruise(dt, world.land.loop);
      else {
        const gas = Math.max(-1, Math.min(1, move.y * 1.35));
        car.drive(dt, gas, -Math.sign(move.x) * Math.min(1, Math.abs(move.x) * 1.15) ** 1.4);
      }
      this.send(dt);
    } else if (driver === 'helper') {
      car.cruise(dt, world.land.loop);
    } else if (driver === 'them' && this.incoming) {
      car.follow(dt, ...this.incoming);
    } else if (driver === null && Math.abs(car.speed) > 0.01) {
      car.drive(dt, 0, 0);
    }
    car.pose(dt);
    car.brake(driver === 'me' && input.move.y < -0.1 && car.speed > 0.5);

    if (car.bumped > 0) {
      sound.thud(Math.min(1, car.bumped / 9));
      if (this.seat !== null && car.bumped > 3) navigator.vibrate?.(40);
      car.bumped = 0;
    }
    if (partner && theirs !== null) {
      this.sit(theirs, partner.avatar.group);
      partner.position.copy(partner.avatar.group.position);
    }
    if (this.seat === null) {
      const distance = flatDistance(motion.position, car.position);
      if (driver !== null) sound.setEngine(Math.abs(car.speed), true, 1 / (1 + (distance / 9) ** 2));
      return;
    }
    this.sit(this.seat, stage.me.group);
    motion.position.copy(car.position);
    motion.heading = car.heading;
    motion.speed = Math.abs(car.speed);
    sound.setEngine(Math.abs(car.speed), true);
    const tall = stage.engine.camera.aspect < 1;
    rig.chase = { distance: tall ? 7.4 : 6.1, height: tall ? 1.3 : 0.95, look: 1.05, turn: 2.3, widen: 3 + Math.min(9, Math.abs(car.speed) * 0.6) };
    this.driven += Math.abs(car.speed) * dt;
    if (this.driven > 60) {
      this.driven = 0;
      stage.stamp('drive');
    }
  }

  private send(dt: number): void {
    this.sinceSend += dt;
    if (this.sinceSend < SEND_INTERVAL) return;
    this.sinceSend = 0;
    const round = (v: number, k: number) => Math.round(v * k) / k;
    const { position, heading, speed, steer } = this.car;
    this.stage.sync.sendCar([round(position.x, 100), round(position.z, 100), round(heading, 1000), round(speed, 100), round(steer, 100)]);
  }
}
