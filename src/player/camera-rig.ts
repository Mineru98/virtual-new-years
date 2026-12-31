import { Vector3 } from 'three';
import type { Engine } from '../core/engine';
import type { Terrain } from '../world/terrain';
import type { Input } from './input';
import { wrapAngle } from './motion';

export interface Shot {
  position: Vector3;
  target: Vector3;
}

/** 자동차나 관람차처럼 탈것을 따라갈 때의 구도 */
export interface Chase {
  distance: number;
  height: number;
  /** 바라보는 지점의 높이 */
  look: number;
  /** 방향을 따라가는 빠르기 */
  turn: number;
  /** 넓히는 시야각 */
  widen: number;
  /** 달리는 동안 쓰는 값. 화면이 떨리는 폭(m)과 옆으로 기우는 각도이며, 있으면 빠르기가 바로 드러나도록 늦지 않게 따라간다. */
  rush?: { shake: number; roll: number };
}

const LOOK_SPEED = 0.0052;
const AUTO_TURN_DELAY = 1.3;
const HEAD_HEIGHT = 1.2;

/** 캐릭터를 따라가는 3인칭 카메라. shot을 지정하면 그 구도로 부드럽게 옮긴다. */
export class CameraRig {
  yaw = Math.PI;
  pitch = -0.1;
  distance = 4.6;
  shot: Shot | null = null;
  /** 놀거리가 정한 구도. shot이 있으면 shot을 먼저 쓴다. */
  frame: Shot | null = null;
  chase: Chase | null = null;
  /** shot으로 옮겨 가는 빠르기 */
  pace = 3.2;

  private readonly position = new Vector3();
  private readonly target = new Vector3();
  private readonly goal = new Vector3();
  private readonly goalTarget = new Vector3();
  private sinceLook = 10;
  private settled = false;
  private roll = 0;
  private time = 0;

  constructor(
    private readonly engine: Engine,
    private readonly terrain: Terrain,
    private readonly input: Input,
  ) {}

  /** 다음 프레임에 중간 과정 없이 바로 목표 구도로 옮긴다. */
  snap(): void {
    this.settled = false;
  }

  update(dt: number, focus: Vector3, heading: number, speed: number, partner: Vector3 | null): void {
    const shot = this.shot ?? this.frame;
    if (shot) {
      this.goal.copy(shot.position);
      this.goalTarget.copy(shot.target);
    } else {
      this.follow(dt, focus, heading, speed, partner);
    }
    const { camera } = this.engine;
    const ease = this.settled ? 1 - Math.exp(-(shot ? this.pace : this.chase ? 14 : 9) * dt) : 1;
    this.settled = true;
    this.position.lerp(this.goal, ease);
    this.target.lerp(this.goalTarget, ease);
    this.engine.widen += ((this.chase && !shot ? this.chase.widen : 0) - this.engine.widen) * (1 - Math.exp(-(this.chase?.rush ? 6 : 2.5) * dt));
    camera.position.copy(this.position);
    const rush = shot ? undefined : this.chase?.rush;
    this.roll += ((rush?.roll ?? 0) - this.roll) * (1 - Math.exp(-4 * dt));
    if (rush) {
      this.time += dt;
      camera.position.y += Math.sin(this.time * 61) * rush.shake + Math.sin(this.time * 37 + 1.3) * rush.shake * 0.7;
      camera.position.x += Math.sin(this.time * 47 + 0.6) * rush.shake * 0.6;
    }
    camera.lookAt(this.target);
    if (Math.abs(this.roll) > 1e-4) camera.rotateZ(this.roll);
  }

  private follow(dt: number, focus: Vector3, heading: number, speed: number, partner: Vector3 | null): void {
    const { look } = this.input;
    const { chase } = this;
    if (look.lengthSq() > 0) {
      this.yaw = wrapAngle(this.yaw - look.x * LOOK_SPEED);
      this.pitch = Math.max(-0.75, Math.min(0.42, this.pitch + look.y * LOOK_SPEED * 0.8));
      look.set(0, 0);
      this.sinceLook = 0;
    }
    this.sinceLook += dt;
    const turn = wrapAngle(heading - this.yaw);
    if (chase) {
      if (this.sinceLook > 1.6 && speed > 0.6) {
        this.yaw = wrapAngle(this.yaw + turn * (1 - Math.exp(-chase.turn * dt)));
        this.pitch += (-0.12 - this.pitch) * (1 - Math.exp(-0.8 * dt));
      }
    } else if (speed > 0.4 && this.sinceLook > AUTO_TURN_DELAY && Math.abs(turn) < 2.3) {
      this.yaw = wrapAngle(this.yaw + turn * (1 - Math.exp(-0.9 * dt)));
    }

    this.goalTarget.set(focus.x, focus.y + (chase?.look ?? HEAD_HEIGHT), focus.z);
    if (chase?.rush && dt > 0) {
      // 부드럽게 따라가느라 뒤처지는 만큼을 미리 더한다.
      const late = speed * Math.max(0, dt / (1 - Math.exp(-14 * dt)) - dt);
      this.goalTarget.x += Math.sin(heading) * late;
      this.goalTarget.z += Math.cos(heading) * late;
    }
    // 세로로 긴 화면에서는 두 사람이 함께 들어오도록 조금 물러선다.
    let distance = chase?.distance ?? this.distance + (this.engine.camera.aspect < 0.8 ? 0.9 : 0);
    if (partner && !chase) {
      const gap = Math.hypot(partner.x - focus.x, partner.z - focus.z);
      if (gap < 5) {
        // 상대가 가까이 있으면 두 사람이 함께 보이도록 가운데로 옮긴다.
        const weight = 0.5 * (1 - Math.max(0, gap - 2.5) / 2.5);
        this.goalTarget.x += (partner.x - focus.x) * Math.min(0.5, weight);
        this.goalTarget.z += (partner.z - focus.z) * Math.min(0.5, weight);
        distance += Math.min(2, gap * 0.62);
      }
    }

    const flat = Math.cos(this.pitch) * distance;
    const height = (chase?.height ?? 0.55) - Math.sin(this.pitch) * distance;
    this.goal.set(this.goalTarget.x - Math.sin(this.yaw) * flat, this.goalTarget.y + height, this.goalTarget.z - Math.cos(this.yaw) * flat);
    const clear = Math.max(0.35, this.terrain.clearance(this.goalTarget, this.goal, 0.35));
    if (clear < 1) {
      this.goal.lerpVectors(this.goalTarget, this.goal, clear);
      this.goal.y += (1 - clear) * 0.5;
    }
    this.terrain.confine(this.goal, this.goalTarget);
    this.goal.y = Math.max(this.goal.y, this.terrain.heightAt(this.goal.x, this.goal.z) + 0.4, 0.45);
  }
}
