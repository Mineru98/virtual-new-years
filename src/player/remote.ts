import { Vector3 } from 'three';
import type { PoseData } from '../net/messages';
import type { Terrain } from '../world/terrain';
import { clipNames, type Avatar } from './avatar';
import type { Buddy } from './buddy';
import { wrapAngle } from './motion';

/** 화면에 보여 주는 시점을 이만큼 늦춰서 메시지 간격을 메운다. */
const DELAY = 0.14;
const KEEP = 20;

interface Sample {
  at: number;
  x: number;
  z: number;
  heading: number;
  clip: number;
  item: number;
  ride: number;
}

/** 상대에게서 받은 위치를 이어서 부드럽게 움직인다. */
export class RemotePlayer implements Buddy {
  readonly real = true;
  readonly position = new Vector3();
  heading = 0;
  speed = 0;
  /** 손에 든 물건의 번호. 없으면 0이다. */
  item = 0;
  /** 탈것 번호 * 2 + 자리. 걷고 있으면 0이다. */
  ride = 0;
  private readonly samples: Sample[] = [];
  private clock = 0;

  constructor(
    readonly avatar: Avatar,
    private readonly terrain: Terrain,
  ) {}

  receive([x, z, heading, clip, item, ride]: PoseData): void {
    this.samples.push({ at: this.clock, x, z, heading, clip, item, ride });
    if (this.samples.length > KEEP) this.samples.shift();
  }

  /** 연결이 끊기면 다음 접속 때 순간 이동하지 않도록 기록을 지운다. */
  clear(): void {
    this.samples.length = 0;
  }

  get active(): boolean {
    return this.samples.length > 0;
  }

  update(dt: number): void {
    this.clock += dt;
    this.avatar.update(dt);
    if (this.samples.length === 0) return;
    const now = this.clock - DELAY;
    while (this.samples.length > 2 && this.samples[1].at <= now) this.samples.shift();
    const [from, to = from] = this.samples;
    const span = to.at - from.at;
    const t = span > 0 ? Math.max(0, Math.min(1, (now - from.at) / span)) : 1;
    const x = from.x + (to.x - from.x) * t;
    const z = from.z + (to.z - from.z) * t;
    const jumped = Math.hypot(x - this.position.x, z - this.position.z) > 3;
    const ease = jumped ? 1 : 1 - Math.exp(-18 * dt);
    const beforeX = this.position.x;
    const beforeZ = this.position.z;
    this.position.x += (x - this.position.x) * ease;
    this.position.z += (z - this.position.z) * ease;
    const seated = clipNames[to.clip] === 'sit' || clipNames[to.clip] === 'roast' ? this.terrain.seatAt(x, z) : null;
    this.position.y = seated ?? this.terrain.heightAt(this.position.x, this.position.z);
    this.heading = wrapAngle(this.heading + wrapAngle(from.heading + wrapAngle(to.heading - from.heading) * t - this.heading) * ease);
    const moved = jumped ? 0 : Math.hypot(this.position.x - beforeX, this.position.z - beforeZ) / Math.max(dt, 1e-4);
    this.speed += (moved - this.speed) * (1 - Math.exp(-10 * dt));
    this.item = to.item;
    this.ride = to.ride;
    this.avatar.setBase(clipNames[to.clip] ?? 'idle', this.speed);
    // 탈것에 앉아 있으면 자리는 탈것이 정한다.
    if (this.ride > 0) return;
    this.avatar.group.position.copy(this.position);
    this.avatar.group.rotation.set(0, this.heading, 0);
  }
}
