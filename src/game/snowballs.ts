import { Mesh, MeshStandardMaterial, SphereGeometry, Vector3 } from 'three';
import type { Vec3, WorldEvent } from '../net/messages';
import { Companion } from '../player/buddy';
import { wrapAngle } from '../player/motion';
import { tune } from '../world/air';
import { flatDistance, type Activity, type Prompt, type Stage, type Tool } from './activity';

const RELEASE_AT = 0.42;
const COOLDOWN = 0.95;
const SPEED = 11.5;
const LIFT = 2.6;
const GRAVITY = 9.8;
const RADIUS = 0.075;
const AIM_ANGLE = 0.7;
const AIM_RANGE = 15;
const BODY = { height: 0.8, radius: 0.5 };

interface Ball {
  mesh: Mesh;
  velocity: Vector3;
  mine: boolean;
  age: number;
}

const round = (v: Vector3): Vec3 => [Math.round(v.x * 100) / 100, Math.round(v.y * 100) / 100, Math.round(v.z * 100) / 100];

/** 눈싸움. 맞았는지는 맞는 쪽 휴대폰에서만 판정한다. */
export class Snowballs implements Activity {
  private readonly balls: Ball[] = [];
  private readonly geometry = new SphereGeometry(RADIUS, 12, 8);
  private readonly material = tune(new MeshStandardMaterial({ color: '#f3f1f6', roughness: 1 }), undefined, 'plain');
  private windup: number | null = null;
  private cooldown = 0;
  private readonly body = new Vector3();
  private readonly probe = new Vector3();

  constructor(
    private readonly stage: Stage,
    private readonly onHit: () => void,
  ) {}

  prompts(): Prompt[] {
    return [];
  }

  /** 눈이 쌓인 곳에서만 뭉칠 수 있다. */
  tools(): Tool[] {
    const { held, motion, world } = this.stage;
    const { x, z } = motion.position;
    if (held || this.stage.me.clip === 'sit' || world.land.snowAt(x, z) < 0.45 || world.onIce(x, z)) return [];
    return [{ icon: 'snowball', label: '눈 던지기', act: () => this.throw() }];
  }

  /** 따라다니는 캐릭터는 맞으면 잠시 뒤에 되갚는다. */
  private revenge(partner: Companion): void {
    window.setTimeout(() => {
      partner.avatar.playOnce('throw');
      window.setTimeout(() => {
        const { motion } = this.stage;
        const from = partner.avatar.handPosition('right', new Vector3());
        from.y = Math.max(from.y, partner.position.y + 0.9);
        const distance = flatDistance(motion.position, partner.position);
        const time = Math.max(0.15, distance / SPEED);
        const heading = Math.atan2(motion.position.x - from.x, motion.position.z - from.z) + (Math.random() - 0.5) * 0.12;
        partner.heading = heading;
        this.spawn(from, new Vector3(Math.sin(heading) * SPEED, (GRAVITY * time) / 2 - 0.25 / Math.max(time, 0.2), Math.cos(heading) * SPEED), false);
      }, RELEASE_AT * 1000);
    }, 900);
  }

  throw(): void {
    if (this.cooldown > 0) return;
    this.cooldown = COOLDOWN;
    this.windup = RELEASE_AT;
    this.stage.me.playOnce('throw');
    this.stage.sync.sendEvent({ type: 'pose', clip: 'throw' });
    this.stage.motion.heading = this.aim().heading;
  }

  /** 카메라가 보는 방향으로 던지고, 그 방향에 상대가 있으면 상대를 겨냥한다. */
  private aim(): { heading: number; lift: number } {
    const { rig, motion, partner } = this.stage;
    if (partner?.active) {
      const distance = flatDistance(motion.position, partner.position);
      const toPartner = Math.atan2(partner.position.x - motion.position.x, partner.position.z - motion.position.z);
      if (distance < AIM_RANGE && Math.abs(wrapAngle(toPartner - rig.yaw)) < AIM_ANGLE) {
        const time = distance / SPEED;
        return { heading: toPartner, lift: (GRAVITY * time) / 2 - 0.25 / Math.max(time, 0.2) };
      }
    }
    return { heading: rig.yaw, lift: LIFT };
  }

  private release(): void {
    const { heading, lift } = this.aim();
    const from = this.stage.me.handPosition('right', new Vector3());
    from.y = Math.max(from.y, this.stage.motion.position.y + 0.9);
    const velocity = new Vector3(Math.sin(heading) * SPEED, lift, Math.cos(heading) * SPEED);
    this.spawn(from, velocity, true);
    this.stage.sound.whoosh();
    this.stage.sync.sendEvent({ type: 'snowball', from: round(from), velocity: round(velocity) });
  }

  private spawn(from: Vector3, velocity: Vector3, mine: boolean): void {
    const mesh = new Mesh(this.geometry, this.material);
    mesh.position.copy(from);
    this.stage.world.group.add(mesh);
    this.balls.push({ mesh, velocity, mine, age: 0 });
  }

  onEvent(event: WorldEvent): void {
    if (event.type === 'snowball') this.spawn(new Vector3(...event.from), new Vector3(...event.velocity), false);
    if (event.type === 'splat' && event.hit) this.stage.sound.splat(0.5);
  }

  update(dt: number): void {
    this.cooldown = Math.max(0, this.cooldown - dt);
    if (this.windup !== null && (this.windup -= dt) <= 0) {
      this.windup = null;
      this.release();
    }
    for (let i = this.balls.length - 1; i >= 0; i--) {
      const ball = this.balls[i];
      const steps = Math.ceil((ball.velocity.length() * dt) / 0.25);
      for (let s = 0; s < steps; s++) {
        this.advance(ball, dt / steps);
        if (!this.collide(ball)) continue;
        this.balls.splice(i, 1);
        break;
      }
    }
  }

  private advance(ball: Ball, dt: number): void {
    ball.age += dt;
    ball.velocity.y -= GRAVITY * dt;
    ball.mesh.position.addScaledVector(ball.velocity, dt);
  }

  private collide(ball: Ball): boolean {
    const { world, motion, partner, sound } = this.stage;
    const { position } = ball.mesh;
    const target = ball.mine ? partner?.position : motion.position;
    const hit = target !== undefined && this.body.copy(target).setY(target.y + BODY.height).distanceTo(position) < BODY.radius;
    const landed = position.y < world.terrain.heightAt(position.x, position.z) + RADIUS * 0.5;
    const blocked = ball.age > 0.08 && position.y < 3.4 && world.terrain.resolve(this.probe.copy(position), 0.05) > 0;
    if (!hit && !landed && !blocked && ball.age < 4) return false;

    world.group.remove(ball.mesh);
    if (landed) position.y = world.terrain.heightAt(position.x, position.z) + 0.04;
    world.bursts.emit(position, hit ? 34 : 20);
    sound.splat(1 / (1 + (flatDistance(position, motion.position) / 7) ** 2));
    if (hit && !ball.mine) {
      this.stage.sync.sendEvent({ type: 'splat', at: round(position), hit: true });
      this.onHit();
    }
    if (hit && ball.mine) {
      this.stage.stamp('snowball');
      if (partner instanceof Companion) this.revenge(partner);
    }
    return true;
  }
}
