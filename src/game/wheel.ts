import { InstancedMesh, Matrix4, Mesh, Quaternion, Vector3, type Object3D } from 'three';
import { MOVING_LAYER } from '../core/engine';
import { layout } from '../world/landmarks';
import type { WorldState } from '../net/messages';
import { flatDistance, type Activity, type Prompt, type Quit, type Stage, type Tool } from './activity';

const REACH = 3.2;
const RADIUS = 11.2;
const HUB = 14;
const CABINS = 12;
/** 한 바퀴 도는 데 걸리는 시간(초) */
const TURN = 110;
/** messages.ts의 rideNames에서 관람차의 번호 */
const WHEEL = 2;
const SEAT = new Vector3(0.33, -1.86 - 0.37, -0.36);

/** 바다를 바라보며 도는 관람차. 두 기기의 시계로 돌리므로 어느 화면에서나 같은 자리에 있다. */
export class Wheel implements Activity {
  /** 내가 앉은 자리. 타고 있지 않으면 null이다. */
  private seat: number | null = null;
  private cabin = 0;
  private theirCabin: number | null = null;
  private wheel: Object3D | null = null;
  private cabins: InstancedMesh | null = null;
  private readonly offset = new Matrix4();
  private readonly matrix = new Matrix4();
  private readonly turned = new Quaternion();
  private readonly spot = new Vector3();
  focus: Vector3 | null = null;
  private top = false;
  private facing = true;

  constructor(private readonly stage: Stage) {
    const { landmarks } = stage.world;
    this.turned.setFromAxisAngle(new Vector3(0, 1, 0), layout.ferris[2]);
    landmarks.when('ferris-wheel', (node) => (this.wheel = node));
    landmarks.when('ferris-gondola', (node) => {
      let mesh: Mesh | null = null;
      node.traverse((child) => {
        if (child instanceof Mesh) mesh ??= child;
      });
      if (!mesh) return;
      const source = mesh as Mesh;
      source.updateMatrix();
      if (source !== node) this.offset.copy(source.matrix);
      this.cabins = new InstancedMesh(source.geometry, source.material, CABINS);
      this.cabins.castShadow = true;
      this.cabins.receiveShadow = true;
      this.cabins.frustumCulled = false;
      stage.world.group.add(this.cabins);
    });
  }

  get ride(): number {
    return this.seat === null ? 0 : WHEEL * 2 + this.seat;
  }

  private get angle(): number {
    return -((Date.now() / 1000 / TURN) % 1) * Math.PI * 2;
  }

  /** 캐빈을 다는 축의 월드 좌표 */
  private pivot(index: number, target: Vector3): Vector3 {
    const at = this.angle + (index * Math.PI * 2) / CABINS;
    target.set(-RADIUS * Math.sin(at), HUB + RADIUS * Math.cos(at), 0);
    return target.applyMatrix4((this.stage.world.landmarks.spots.get('ferris') as Object3D).matrixWorld);
  }

  private get lowest(): number {
    let best = 0;
    let height = Infinity;
    for (let i = 0; i < CABINS; i++) {
      const { y } = this.pivot(i, this.spot);
      if (y < height) {
        height = y;
        best = i;
      }
    }
    return best;
  }

  private get platform(): Vector3 {
    return this.stage.world.landmarks.at('ferris', 0, 0, 2.6);
  }

  onPartner(): void {
    const { companion } = this.stage;
    if (companion && this.seat !== null) companion.ride = WHEEL * 2 + (1 - this.seat);
  }

  prompts(player: Vector3): Prompt[] {
    if (this.seat !== null) return [];
    const at = this.platform;
    const distance = Math.min(flatDistance(player, at), flatDistance(player, this.stage.world.landmarks.at('ferris', 0, 0, -2.6)));
    if (distance > REACH) return [];
    const { partner } = this.stage;
    const theirs = partner && partner.ride >> 1 === WHEEL;
    return [{ label: theirs ? '상대 옆에 타기' : '관람차 타기', at: at.clone().add(new Vector3(0, 2, 0)), distance: distance - 0.6, act: () => this.board() }];
  }

  quit(): Quit | null {
    return this.seat === null ? null : { label: '내리기', act: () => this.stop() };
  }

  private board(): void {
    const { stage } = this;
    stage.dropEverything();
    const { partner, companion } = stage;
    const theirs = partner && partner.ride >> 1 === WHEEL ? partner.ride & 1 : null;
    this.cabin = theirs !== null && this.theirCabin !== null ? this.theirCabin : this.lowest;
    this.seat = theirs === null ? 0 : 1 - theirs;
    this.top = false;
    if (companion) companion.ride = WHEEL * 2 + (1 - this.seat);
    this.focus = new Vector3();
    this.look('faces');
    stage.sound.door();
  }

  tools(): Tool[] {
    if (this.seat === null) return [];
    return [this.facing ? { icon: 'eye', label: '바다 보기', act: () => this.look('sea') } : { icon: 'eye', label: '둘이 보기', act: () => this.look('faces') }];
  }

  /** faces는 바깥에서 두 사람을 보고, sea는 앉은 자리에서 바다를 본다. */
  private look(kind: 'faces' | 'sea'): void {
    const { rig, engine } = this.stage;
    this.facing = kind === 'faces';
    const tall = engine.camera.aspect < 1;
    // 앉은 자리에서 볼 때는 두 사람의 머리가 화면을 가리므로 잠깐 그리지 않는다.
    engine.camera.layers[this.facing ? 'enable' : 'disable'](MOVING_LAYER);
    if (this.facing) {
      rig.chase = { distance: tall ? 5.2 : 4.4, height: 0.5, look: 0.85, turn: 0, widen: 2 };
      rig.yaw = layout.ferris[2] + Math.PI - 0.5;
    } else {
      rig.chase = { distance: 0.4, height: 0.08, look: 1.3, turn: 0, widen: tall ? 6 : 12 };
      rig.yaw = layout.ferris[2];
    }
    rig.pitch = -0.04;
  }

  stop(): void {
    if (this.seat === null) return;
    const { stage } = this;
    this.seat = null;
    this.focus = null;
    stage.rig.chase = null;
    stage.engine.camera.layers.enable(MOVING_LAYER);
    const { companion } = stage;
    const out = stage.world.landmarks.at('ferris', 0.6, 0, 3);
    stage.motion.place(out.x, out.z, layout.ferris[2]);
    if (companion) {
      companion.ride = 0;
      companion.position.copy(stage.world.landmarks.at('ferris', -0.6, 0, 3));
    }
  }

  onWorld(_world: WorldState): void {}

  update(): void {
    if (this.wheel) this.wheel.rotation.z = this.angle;
    const { stage, cabins } = this;
    if (cabins) {
      for (let i = 0; i < CABINS; i++) {
        this.matrix.compose(this.pivot(i, this.spot), this.turned, one).multiply(this.offset);
        cabins.setMatrixAt(i, this.matrix);
      }
      cabins.instanceMatrix.needsUpdate = true;
    }
    const { partner } = stage;
    if (partner && partner.ride >> 1 === WHEEL) {
      this.theirCabin = this.seat !== null ? this.cabin : (this.theirCabin ?? this.lowest);
      this.sit(partner.avatar.group, this.theirCabin, partner.ride & 1);
      partner.position.copy(partner.avatar.group.position);
    } else {
      this.theirCabin = null;
    }
    if (this.seat === null || !this.focus) return;
    this.sit(stage.me.group, this.cabin, this.seat);
    this.pivot(this.cabin, this.spot);
    this.focus.copy(this.spot).setY(this.spot.y - 2.25);
    stage.motion.position.set(this.spot.x, this.focus.y, this.spot.z);
    stage.motion.speed = 0;
    if (!this.top && this.spot.y > stage.world.landmarks.at('ferris', 0, HUB + RADIUS - 0.35, 0).y) {
      this.top = true;
      stage.announce('꼭대기예요', '바다가 한눈에 보여요');
      if (partner) stage.world.hearts.emit(this.focus, 1.2, 9);
      stage.stamp('ferris');
    }
  }

  private sit(group: Object3D, cabin: number, seat: number): void {
    this.pivot(cabin, group.position);
    group.position.add(this.spot.set(seat === 0 ? SEAT.x : -SEAT.x, SEAT.y, SEAT.z).applyQuaternion(this.turned));
    group.quaternion.copy(this.turned);
  }
}

const one = new Vector3(1, 1, 1);
