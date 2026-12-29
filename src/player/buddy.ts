import { Vector3 } from 'three';
import { rideNames, type Together } from '../net/messages';
import type { Terrain } from '../world/terrain';
import { clipNames, type Avatar, type ClipName } from './avatar';
import { wrapAngle, type Motion } from './motion';

/** 함께 다니는 상대. 접속한 사람(RemotePlayer)이거나, 혼자일 때 따라다니는 캐릭터(Companion)이다. */
export interface Buddy {
  readonly avatar: Avatar;
  readonly position: Vector3;
  heading: number;
  speed: number;
  /** 손에 든 물건의 번호. 없으면 0이다. */
  item: number;
  /** 탈것 번호 * 2 + 자리. 걷고 있으면 0이다. */
  ride: number;
  readonly active: boolean;
  /** 실제로 접속한 사람이면 true */
  readonly real: boolean;
  update(dt: number): void;
}

/** 탈것에서 하는 동작. 열기구에서는 서 있고, 비행기나 배에는 걸어서 오른다. */
export const rideClip = (ride: number): ClipName => {
  const name = rideNames[ride >> 1];
  return name === 'balloon' ? 'idle' : name === 'trip' ? 'walk' : 'sit';
};

const NEAR = 1.5;
const FAR = 2.7;
const LOST = 40;
const SIDE = 1.05;

/** 상대가 아직 들어오지 않았을 때 옆에서 함께 다니는 캐릭터 */
export class Companion implements Buddy {
  /** 탈것에서 앉지 않고 서 있을 때의 동작 */
  stance: ClipName | null = null;
  readonly position = new Vector3();
  readonly real = false;
  readonly active = true;
  heading = 0;
  speed = 0;
  item = 0;
  ride = 0;
  /** 손을 잡고 있으면 내 어느 쪽에 있는지. 왼쪽이 1이다. */
  hand: 1 | -1 | null = null;
  private pose: (Together & { left: number }) | null = null;
  private walking = false;
  private readonly goal = new Vector3();

  constructor(
    readonly avatar: Avatar,
    private readonly terrain: Terrain,
    private readonly me: Motion,
  ) {
    this.appear();
  }

  /** 내 옆에 나타난다. */
  appear(): void {
    this.ride = 0;
    this.item = 0;
    this.position.set(this.me.position.x + Math.cos(this.me.heading) * SIDE, 0, this.me.position.z - Math.sin(this.me.heading) * SIDE);
    this.terrain.resolve(this.position, 0.3);
    this.position.y = this.terrain.heightAt(this.position.x, this.position.z);
    this.heading = this.me.heading;
  }

  /** 정해진 자리에서 포즈를 취한다. */
  strike(pose: Together, seconds = Infinity): void {
    this.pose = { ...pose, left: seconds };
  }

  relax(): void {
    this.pose = null;
  }

  update(dt: number): void {
    this.avatar.update(dt);
    if (this.ride > 0) {
      this.avatar.setBase(this.stance ?? rideClip(this.ride));
      return;
    }
    const before = this.position.clone();
    let clip: ClipName | null = null;
    if (this.pose) {
      this.pose.left -= dt;
      const ease = 1 - Math.exp(-6 * dt);
      this.position.lerp(this.goal.set(...this.pose.at), ease);
      this.heading = wrapAngle(this.heading + wrapAngle(this.pose.heading - this.heading) * ease);
      clip = clipNames.find((name) => name === this.pose?.clip) ?? null;
      if (this.pose.left <= 0) this.pose = null;
    } else if (this.hand !== null) {
      const { heading, position } = this.me;
      this.goal.set(position.x + Math.cos(heading) * 0.7 * this.hand, 0, position.z - Math.sin(heading) * 0.7 * this.hand);
      const ease = 1 - Math.exp(-10 * dt);
      this.position.x += (this.goal.x - this.position.x) * ease;
      this.position.z += (this.goal.z - this.position.z) * ease;
      this.terrain.resolve(this.position, 0.25);
      this.heading = wrapAngle(this.heading + wrapAngle(heading - this.heading) * ease);
    } else {
      this.tagAlong(dt);
    }
    if (!this.pose) this.position.y = this.terrain.heightAt(this.position.x, this.position.z);
    const moved = Math.hypot(this.position.x - before.x, this.position.z - before.z) / Math.max(dt, 1e-3);
    this.speed += (Math.min(moved, 6) - this.speed) * (1 - Math.exp(-12 * dt));
    const onIce = this.me.onIce(this.position.x, this.position.z);
    this.avatar.setBase(clip ?? (this.speed < 0.3 ? 'idle' : onIce ? 'skate' : this.speed > 2.6 ? 'run' : 'walk'), this.speed);
    this.avatar.group.position.copy(this.position);
    this.avatar.group.rotation.set(0, this.heading, 0);
  }

  /** 멀어지면 옆자리로 따라오고, 가까우면 서서 나를 바라본다. */
  private tagAlong(dt: number): void {
    const { heading, position, speed } = this.me;
    const dx = position.x - this.position.x;
    const dz = position.z - this.position.z;
    const gap = Math.hypot(dx, dz);
    if (gap > LOST) {
      this.appear();
      return;
    }
    if (gap > FAR) this.walking = true;
    const side = dx * Math.cos(heading) - dz * Math.sin(heading) > 0 ? -1 : 1;
    this.goal.set(position.x + Math.cos(heading) * SIDE * side, 0, position.z - Math.sin(heading) * SIDE * side);
    const left = Math.hypot(this.goal.x - this.position.x, this.goal.z - this.position.z);
    if (this.walking && (left < 0.3 || (gap < NEAR && speed < 0.3))) this.walking = false;
    if (!this.walking) {
      const facing = speed > 0.3 ? heading : Math.atan2(dx, dz);
      this.heading = wrapAngle(this.heading + wrapAngle(facing - this.heading) * (1 - Math.exp(-2.5 * dt)));
      return;
    }
    const pace = Math.min(5.6, Math.max(1.2, speed * 0.95 + (left - 0.4) * 1.1));
    const facing = Math.atan2(this.goal.x - this.position.x, this.goal.z - this.position.z);
    this.heading = wrapAngle(this.heading + wrapAngle(facing - this.heading) * (1 - Math.exp(-9 * dt)));
    const step = Math.min(left, pace * dt);
    const x = this.position.x + Math.sin(facing) * step;
    const z = this.position.z + Math.cos(facing) * step;
    if (this.terrain.open(x, z)) {
      this.position.x = x;
      this.position.z = z;
    }
    this.terrain.resolve(this.position, 0.3);
  }
}
