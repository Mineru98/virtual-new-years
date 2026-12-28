import { Vector3, type Object3D } from 'three';
import type { WorldEvent } from '../net/messages';
import { Companion } from '../player/buddy';
import type { Shot } from '../player/camera-rig';
import { layout } from '../world/landmarks';
import { coast } from '../world/places';
import { flatDistance, type Activity, type Prompt, type Quit, type Stage } from './activity';

const REACH = 1.7;
/** 당목을 당기기 시작한 뒤 종에 닿을 때까지 걸리는 시간(초) */
const SWING = 1.25;
const COUNTDOWN = 10;
/** 새해가 된 뒤 불꽃놀이가 이어지는 시간(초) */
const SHOW = 34;

/** 제야의 종. 둘이 함께 당목을 당겨 치고, 카운트다운을 세면 자정에 불꽃놀이가 시작된다. */
export class Bell implements Activity {
  private readonly push: [Vector3, Vector3];
  private striker: Object3D | null = null;
  private bell: Object3D | null = null;
  private readonly rest = new Vector3();
  private swing: number | null = null;
  private struck = false;
  private pulling = false;
  private ring = 100;
  private count = 0;
  /** 카운트다운이 0이 되는 순간의 Date.now() */
  private zero: number | null = null;
  private said = 0;
  private show = 0;
  private nextShell = 0;
  private readonly sky = { position: new Vector3(), target: new Vector3() };

  constructor(private readonly stage: Stage) {
    const { landmarks, terrain } = stage.world;
    this.push = [landmarks.at('belfry', 2.62, 0.9, 0.55), landmarks.at('belfry', 2.62, 0.9, -0.55)];
    for (const spot of this.push) spot.y = terrain.heightAt(spot.x, spot.z);
    landmarks.when('striker', (node) => {
      this.striker = node;
      this.rest.copy(node.position);
    });
    landmarks.when('bell', (node) => (this.bell = node));
  }

  prompts(player: Vector3): Prompt[] {
    if (this.pulling) return [{ label: '한 번 더 치기', at: this.above, distance: 0, act: () => this.start(true) }];
    const middle = this.push[0].clone().lerp(this.push[1], 0.5);
    const distance = flatDistance(player, middle);
    if (distance > REACH + 1.2) return [];
    return [
      {
        label: '종 치기',
        at: this.above,
        distance: distance - 1,
        act: () => this.grab(),
        other: this.zero === null && this.show <= 0 ? { label: '새해 카운트다운 시작하기', act: () => this.begin() } : undefined,
      },
    ];
  }

  /** 자정이 되면 잠깐 바다 위의 불꽃을 올려다본다. */
  get view(): Shot | null {
    return this.show > SHOW - 9 && this.stage.motion.speed < 0.6 ? skyView(this.stage, this.sky) : null;
  }

  private get above(): Vector3 {
    return this.stage.world.landmarks.at('belfry', 2.4, 3, 0);
  }

  quit(): Quit | null {
    return this.pulling ? { label: '그만 치기', act: () => this.stop() } : null;
  }

  private grab(): void {
    const { stage } = this;
    const { motion, partner } = stage;
    stage.dropEverything();
    const taken = partner?.real ? this.push.findIndex((spot) => flatDistance(spot, partner.position) < 0.5) : -1;
    const seat = taken >= 0 ? 1 - taken : flatDistance(motion.position, this.push[0]) < flatDistance(motion.position, this.push[1]) ? 0 : 1;
    const facing = layout.belfry[2] - Math.PI / 2;
    motion.place(this.push[seat].x, this.push[seat].z, facing);
    stage.hold('pull');
    this.pulling = true;
    if (partner instanceof Companion) partner.strike({ at: this.push[1 - seat].toArray(), heading: facing, clip: 'pull' });
    stage.rig.yaw = facing + 0.75;
    stage.rig.pitch = 0.06;
    this.start(true);
  }

  stop(): void {
    if (!this.pulling) return;
    this.pulling = false;
    this.stage.companion?.relax();
    this.stage.hold(null);
  }

  private start(mine: boolean): void {
    if (this.swing !== null && this.swing < SWING + 0.4) return;
    this.swing = 0;
    this.struck = false;
    if (!mine) return;
    this.stage.me.playOnce('pull');
    this.stage.companion?.avatar.playOnce('pull');
    this.stage.sync.sendEvent({ type: 'bell' });
  }

  private begin(): void {
    const at = Date.now() + COUNTDOWN * 1000;
    this.stage.sync.sendEvent({ type: 'countdown', at });
    this.count = 0;
    this.countTo(at);
    this.stage.setClock(1440 - COUNTDOWN / 60 - 0.055, 1 / 60);
  }

  private countTo(at: number): void {
    this.zero = at;
    this.said = COUNTDOWN + 1;
  }

  onEvent(event: WorldEvent): void {
    if (event.type === 'bell') this.start(false);
    // 두 기기의 시계가 조금 달라도 같은 때에 세도록 범위를 정한다.
    if (event.type === 'countdown') this.countTo(Math.min(Math.max(event.at, Date.now() + 1000), Date.now() + (COUNTDOWN + 2) * 1000));
  }

  update(dt: number, time: number): void {
    this.moveStriker(dt);
    this.countDown();
    this.shoot(dt, time);
  }

  private moveStriker(dt: number): void {
    this.ring += dt;
    if (this.bell) this.bell.rotation.z = Math.sin(this.ring * 5) * 0.012 * Math.exp(-this.ring * 0.7);
    if (this.swing === null || !this.striker) return;
    this.swing += dt;
    const t = this.swing;
    let x: number;
    if (t < 0.85) x = 0.42 * Math.sin((t / 0.85) * (Math.PI / 2));
    else if (t < SWING) x = 0.42 - 0.74 * ((t - 0.85) / (SWING - 0.85)) ** 1.7;
    else x = -0.32 * Math.exp(-(t - SWING) * 1.5) * Math.cos((t - SWING) * 2.6);
    this.striker.position.set(this.rest.x + x, this.rest.y + Math.abs(x) * 0.09, this.rest.z);
    if (t >= SWING && !this.struck) this.strike();
    if (t > SWING + 3.5) this.swing = null;
  }

  private strike(): void {
    const { stage } = this;
    this.struck = true;
    this.ring = 0;
    this.count++;
    const distance = flatDistance(stage.motion.position, this.push[0]);
    stage.sound.bigBell(1 / (1 + (distance / 60) ** 2));
    if (distance < 8) navigator.vibrate?.(70);
    if (!this.pulling) return;
    stage.stamp('bell');
    if (this.count === 33) stage.announce('서른세 번째 종소리', '올해도 함께해서 고마워요');
    else if (this.count % 3 === 1) stage.say(`${this.count}번째 종소리예요. 서른세 번을 채워 볼까요?`);
  }

  private countDown(): void {
    if (this.zero === null) return;
    const left = Math.ceil((this.zero - Date.now()) / 1000);
    const { stage } = this;
    if (left > 0) {
      if (left < this.said && left <= COUNTDOWN) {
        this.said = left;
        stage.announce(String(left));
        stage.sound.tick(left <= 3 ? 1.5 : 1);
      }
      return;
    }
    this.zero = null;
    this.show = SHOW;
    this.nextShell = 0;
    stage.announce('새해 복 많이 받으세요', '2027년이 되었어요');
    stage.sound.bigBell(1);
    stage.sound.sparkle();
    stage.me.playOnce('cheer');
    stage.companion?.avatar.playOnce('cheer');
    if (stage.partner) stage.world.hearts.emit(stage.motion.position.clone().lerp(stage.partner.position, 0.5), 1.8, 10);
    stage.stamp('countdown');
    if (stage.sync.host || !stage.partner?.real) stage.setClock(1, 0.1);
  }

  /** 자정이 지나면 바다 위로 불꽃이 이어진다. */
  private shoot(dt: number, _time: number): void {
    if (this.show <= 0) return;
    this.show -= dt;
    this.nextShell -= dt;
    if (this.nextShell > 0) return;
    const { stage } = this;
    const finale = this.show < 6;
    this.nextShell = finale ? 0.35 : 0.7 + Math.random() * 0.9;
    const z = Math.max(-200, Math.min(190, stage.motion.position.z)) + (Math.random() - 0.5) * 90;
    burst(stage, new Vector3(coast(z) + 65 + Math.random() * 50, 0, z), Math.random() * 1e6);
  }
}

/** 두 사람의 뒷모습 너머로 바다 위의 하늘을 올려다보는 구도 */
export function skyView({ motion, partner, engine, world }: Stage, look: Shot): Shot {
  const { x, y, z } = motion.position;
  const side = partner && flatDistance(partner.position, motion.position) < 5 ? (partner.position.z - z) / 2 : 0;
  const back = engine.camera.aspect < 1 ? 5.4 : 4.6;
  look.position.set(x - back, 0, z + side);
  look.position.y = Math.max(y, world.terrain.heightAt(x - back, z + side)) + 0.55;
  look.target.copy(look.position).add(new Vector3(1, engine.camera.aspect < 1 ? 0.36 : 0.27, 0));
  return look;
}

/** 불꽃 하나를 쏘고, 거리에 맞게 늦춰서 소리를 낸다. */
export function burst(stage: Stage, at: Vector3, seed: number): void {
  const height = 44 + (seed % 100) * 0.28;
  const wait = stage.world.fireworks.launch(at, height, seed);
  const distance = Math.hypot(flatDistance(stage.motion.position, at), height);
  const near = 1 / (1 + (distance / 140) ** 2);
  stage.sound.launch(near);
  window.setTimeout(() => stage.sound.boom(near), (wait + distance / 340) * 1000);
}
