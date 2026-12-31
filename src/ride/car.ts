import { Color, Euler, Group, Matrix4, Mesh, MeshPhysicalMaterial, MeshStandardMaterial, PlaneGeometry, Quaternion, ShaderMaterial, AdditiveBlending, Vector3, type Object3D } from 'three';
import { air, hazeChunk, outputChunk, tune } from '../world/air';
import { clamp } from '../world/noise';
import type { RoadLine } from '../world/landscape';
import type { Terrain } from '../world/terrain';
import { wrapAngle } from '../player/motion';
import type { CarData } from '../net/messages';
import { Gearbox, gears, TOP_GEAR } from './gearbox';

const WHEELBASE = 2.02;
const WHEEL_RADIUS = 0.3;
export const TOP_SPEED = gears[gears.length - 1].top;
const ROUGH_SPEED = 9.5;
const REVERSE_SPEED = 4;
const MAX_STEER = 0.56;
/** 옆으로 버틸 수 있는 가속도(m/s²). 직접 몰 때와 알아서 달릴 때 */
const GRIP = 17;
const EASY_GRIP = 8.5;
/** 알아서 달릴 때 곡선 앞에서 줄이는 정도(m/s²) */
const EASY_BRAKE = 6;
/** 알아서 달릴 때 쓰는 가장 높은 기어. 화면의 +와 -로 바꾼다. */
const EASY_GEAR = TOP_GEAR;
const GRAVITY = 15;
/** 뛰어오르는 빠르기(m/s). 약 1 m까지 뜬다. */
const HOP = 5.5;
/** 한 번에 이보다 멀리 옮기지 않아야 가는 기둥을 뚫고 지나가지 않는다. */
const STRIDE = 0.4;
/** 차체를 앞뒤로 나눠 덮는 원의 중심과 반지름 */
const HULL = [-1.05, 0, 1.05];
const HULL_RADIUS = 0.86;

/** 좌석의 위치. 0은 운전석, 1은 옆자리이다. 앞쪽이 +z이고 운전석은 왼쪽(+x)이다. */
const seats = [new Vector3(0.29, 0.1, -0.16), new Vector3(-0.29, 0.1, -0.16)];

/** 둘이 함께 타는 오픈카. 모델은 3D Builds에서 만들었다. */
export class Car {
  readonly group = new Group();
  readonly position = new Vector3();
  heading = Math.PI;
  speed = 0;
  steer = 0;
  readonly gearbox = new Gearbox();
  /** 알아서 달릴 때 쓰는 가장 높은 기어 */
  pace: number = EASY_GEAR;
  /** 땅에서 떠 있으면 true */
  flying = false;
  /** 땅에서 뜬 높이(m) */
  air = 0;
  /** 방금 땅에 닿은 빠르기(m/s). 소리와 먼지에 쓰고 나서 0으로 되돌린다. */
  landed = 0;
  /** 앞뒤로 받는 힘(m/s²)을 부드럽게 만든 값. 카메라가 쓴다. */
  surge = 0;
  /** 마지막으로 부딪힌 세기. 소리와 진동에 쓰고 나서 0으로 되돌린다. */
  bumped = 0;
  private readonly body = new Group();
  private readonly wheels: Object3D[] = [];
  private readonly steering: Object3D;
  private readonly glow: MeshStandardMaterial;
  private readonly rear: MeshStandardMaterial;
  private readonly beams: Mesh;
  private spin = 0;
  private lift = 0;
  private liftSpeed = 0;
  private lean = 0;
  private dive = 0;
  /** 떠 있을 때 바퀴가 아래로 처지는 길이 */
  private droop = 0;
  private lastSpeed = 0;
  private lastY: number | null = null;
  /** 땅을 따라 오르내리는 빠르기와, 떠 있을 때의 빠르기 */
  private climb = 0;
  private lastGround = 0;
  private fall = 0;
  private readonly normal = new Vector3();
  private readonly up = new Vector3(0, 1, 0);
  private readonly tilt = new Quaternion();
  private readonly slope = new Quaternion();
  private readonly turn = new Quaternion();
  private readonly probe = new Vector3();

  constructor(
    nodes: Map<string, Object3D>,
    private readonly terrain: Terrain,
  ) {
    const part = (name: string): Object3D => {
      const node = nodes.get(name);
      if (!node) throw new Error(`자동차 모델에 ${name}이(가) 없습니다`);
      return node;
    };
    const glass = part('car-glass') as Mesh;
    glass.material = tune(new MeshPhysicalMaterial({ color: '#dff0f2', roughness: 0.04, metalness: 0, transparent: true, opacity: 0.16, envMapIntensity: 2.2, side: 2, depthWrite: false }), undefined, 'glass');
    glass.castShadow = false;
    glass.renderOrder = 12;
    this.glow = tune(new MeshStandardMaterial({ color: '#fff4dc', roughness: 0.15, emissive: new Color('#ffdca0'), emissiveIntensity: 0 }), undefined, 'plain');
    this.rear = tune(new MeshStandardMaterial({ color: '#a51618', roughness: 0.25, emissive: new Color('#ff1e14'), emissiveIntensity: 0.2 }), undefined, 'plain');
    (part('car-lamps') as Mesh).material = this.glow;
    (part('car-tails') as Mesh).material = this.rear;
    this.steering = part('car-steering');
    this.body.add(part('car-body'), glass, part('car-lamps'), part('car-tails'), this.steering);
    const wheel = part('car-wheel');
    wheel.position.set(0, 0, 0);
    for (const [x, z] of [[0.588, 1.01], [-0.588, 1.01], [0.588, -1.01], [-0.588, -1.01]]) {
      const hub = new Group();
      hub.position.set(x, WHEEL_RADIUS, z);
      const spinning = new Group();
      const side = new Group();
      if (x < 0) side.rotation.y = Math.PI;
      side.add(wheel.clone());
      spinning.add(side);
      hub.add(spinning);
      this.wheels.push(hub);
      this.group.add(hub);
    }
    this.beams = createBeams();
    this.group.add(this.body, this.beams);
  }

  place(x: number, z: number, heading: number): void {
    this.position.set(x, this.terrain.heightAt(x, z), z);
    this.heading = heading;
    this.speed = 0;
    this.steer = 0;
    this.gearbox.reset();
    this.pace = EASY_GEAR;
    this.lastY = null;
    this.pose(0);
  }

  /** 그 속도에서 앞바퀴를 꺾을 수 있는 각도. 빠를수록 조금만 꺾인다. */
  private steerLimit(): number {
    const v = Math.max(0, this.speed);
    return Math.min(MAX_STEER / (1 + Math.max(0, v - 3) * 0.1), Math.atan((WHEELBASE * GRIP) / Math.max(v * v, 1)));
  }

  /** gas와 steer는 -1에서 1 사이이다. */
  drive(dt: number, gas: number, wheel: number): void {
    const { gearbox, terrain, position } = this;
    if (this.flying) {
      // 공중에서는 바퀴가 헛돌아서 힘도 방향도 전해지지 않는다.
      gearbox.update(dt, this.speed, Math.max(0, gas));
      this.steer += (wheel * this.steerLimit() - this.steer) * (1 - Math.exp(-4 * dt));
      this.move(dt, 0);
      return;
    }
    const onRoad = terrain.land.roadAt(position.x, position.z) < 5 || terrain.land.bareAt(position.x, position.z) > 0.4;
    const top = onRoad ? TOP_SPEED : ROUGH_SPEED;
    const before = this.speed;
    const pull = gearbox.update(dt, this.speed, before < -0.2 ? 0 : Math.max(0, gas));
    let push = 0;
    if (gas > 0.05) push = before < 0 ? 11 : pull;
    else if (gas < -0.05) push = before > 0.3 ? 15 * gas : 4 * gas * (1 - clamp(-before / REVERSE_SPEED, 0, 1));
    const v = Math.abs(before);
    // 바람을 가르는 힘은 빠를수록 커지고, 발을 떼면 엔진이 차를 붙잡는다.
    const hold = gas > 0.05 || before < 0 ? 0 : 0.3 + gearbox.rpm * 1.5;
    const drag = Math.sign(before) * (0.32 + v * 0.02 + v * v * 0.0012 + hold + Math.max(0, v - top) * 1.6);
    this.speed += (push - (Math.abs(gas) > 0.05 && v < 0.4 ? 0 : drag)) * dt;
    if (gearbox.engaged) {
      // 클러치가 붙는 순간 차가 툭 밀린다.
      gearbox.engaged = false;
      if (gas > 0.25 && before > 1) this.speed += 0.28 * gas;
    }
    if (Math.abs(gas) <= 0.05 && Math.sign(before) !== Math.sign(this.speed)) this.speed = 0;
    this.speed = clamp(this.speed, -REVERSE_SPEED, TOP_SPEED + 1);
    this.steer += (wheel * this.steerLimit() - this.steer) * (1 - Math.exp(-7 * dt));
    this.move(dt);
  }

  /** 제자리에서 튀어 오른다. 떠 있는 동안에는 다시 뛰지 못한다. */
  hop(): boolean {
    if (this.flying) return false;
    this.flying = true;
    // 오르막이나 내리막에서도 땅에서 같은 높이만큼 뜬다.
    this.fall = this.climb + HOP;
    this.liftSpeed -= 0.9;
    return true;
  }

  private move(dt: number, grip = 1): void {
    const steps = Math.max(1, Math.ceil((Math.abs(this.speed) * dt) / STRIDE));
    for (let i = 0; i < steps; i++) this.advance(dt / steps, grip);
  }

  private advance(dt: number, grip: number): void {
    this.heading = wrapAngle(this.heading + ((this.speed * Math.tan(this.steer)) / WHEELBASE) * dt * grip);
    const sin = Math.sin(this.heading);
    const cos = Math.cos(this.heading);
    const x = this.position.x;
    const z = this.position.z;
    this.position.x += sin * this.speed * dt;
    this.position.z += cos * this.speed * dt;
    let pushed = 0;
    for (const offset of HULL) {
      this.probe.set(this.position.x + sin * offset, 0, this.position.z + cos * offset);
      const px = this.probe.x;
      const pz = this.probe.z;
      if (this.terrain.resolve(this.probe, HULL_RADIUS) === 0) continue;
      const dx = this.probe.x - px;
      const dz = this.probe.z - pz;
      this.position.x += dx;
      this.position.z += dz;
      pushed = Math.max(pushed, Math.hypot(dx, dz));
      // 앞이나 뒤가 밀리면 그만큼 차체가 돈다.
      this.heading = wrapAngle(this.heading + (offset * (dx * cos - dz * sin)) / 3);
    }
    const nose = Math.sign(this.speed || 1) * 1.5;
    const wet = !this.dry(this.position.x + sin * nose, this.position.z + cos * nose);
    if (wet) {
      this.position.x = x;
      this.position.z = z;
    }
    if (wet || pushed > 0.004) {
      const hit = Math.abs(this.speed) * (wet ? 0.6 : Math.min(1, (pushed / Math.max(Math.abs(this.speed) * dt, 1e-3)) * 0.9));
      if (hit > 1.4) this.bumped = Math.max(this.bumped, hit);
      this.speed *= wet ? 0 : Math.max(0, 1 - pushed * 6);
    }
  }

  private dry(x: number, z: number): boolean {
    return this.terrain.open(x, z) && this.terrain.land.heightAt(x, z) > 0.15;
  }

  /** 길을 따라 스스로 달린다. halt이면 차선을 지키며 멈춘다. */
  cruise(dt: number, road: RoadLine, halt = false): void {
    const { points, tangents } = road;
    let nearest = 0;
    let best = Infinity;
    points.forEach((point, i) => {
      const distance = (point.x - this.position.x) ** 2 + (point.z - this.position.z) ** 2;
      if (distance < best) {
        best = distance;
        nearest = i;
      }
    });
    const forward = tangents[nearest].x * Math.sin(this.heading) + tangents[nearest].z * Math.cos(this.heading) >= 0 ? 1 : -1;
    const n = points.length;
    const near = (k: number) => (nearest + k * forward + n * 4) % n;
    const look = 3 + Math.round(Math.abs(this.speed) * 0.32);
    const at = points[near(look)];
    const ahead = tangents[near(look)];
    // 오른쪽 차선으로 달린다.
    const goalX = at.x - ahead.z * 1.7 * forward;
    const goalZ = at.z + ahead.x * 1.7 * forward;
    const error = wrapAngle(Math.atan2(goalX - this.position.x, goalZ - this.position.z) - this.heading);
    // 앞의 곡선을 미리 보고, 그 곡선을 편하게 돌 수 있는 빠르기까지 줄인다.
    this.gearbox.limit = this.pace;
    this.gearbox.auto = true;
    const hurry = this.pace === gears.length;
    let wish: number = gears[this.pace - 1].top * 0.94;
    const gap = road.length / n;
    for (let k = 0; k * gap < 70; k += 2) {
      const from = tangents[near(k - 2)];
      const to = tangents[near(k + 2)];
      const bend = Math.abs(from.x * to.z - from.z * to.x) / (gap * 4);
      const slow = Math.sqrt((hurry ? EASY_GRIP * 1.3 : EASY_GRIP) / Math.max(bend, 1e-4));
      wish = Math.min(wish, Math.sqrt(slow * slow + 2 * EASY_BRAKE * k * gap));
    }
    wish = Math.max(5, wish - Math.min(9, Math.abs(error) * 10));
    // 앞바퀴를 꺾을 각도는 목표 지점까지 그리는 원에서 바로 나온다.
    const reach = Math.hypot(goalX - this.position.x, goalZ - this.position.z);
    const wheel = Math.atan((2 * WHEELBASE * Math.sin(error)) / Math.max(reach, 1)) / this.steerLimit();
    this.drive(dt, halt ? -0.9 : clamp((wish - this.speed) * 0.45, -0.75, 1), clamp(wheel, -1, 1));
  }

  /** 상대가 보낸 상태로 부드럽게 옮긴다. age는 받은 뒤 지난 시간이며, 그동안 더 나아갔을 거리를 더한다. */
  follow(dt: number, age: number, [fromX, fromZ, heading, speed, steer, gear]: CarData): void {
    const ahead = speed * Math.min(0.5, age + 0.06);
    const x = fromX + Math.sin(heading) * ahead;
    const z = fromZ + Math.cos(heading) * ahead;
    // 예전 화면을 그대로 열어 둔 상대는 기어를 보내지 않는다.
    this.gearbox.mirror(dt, gear || this.gearbox.gear, speed);
    this.gearbox.engaged = false;
    const far = Math.hypot(x - this.position.x, z - this.position.z) > 12;
    const ease = far ? 1 : 1 - Math.exp(-9 * dt);
    this.speed = speed;
    this.steer += (steer - this.steer) * ease;
    this.position.x += Math.sin(this.heading) * speed * dt;
    this.position.z += Math.cos(this.heading) * speed * dt;
    this.position.x += (x - this.position.x) * ease;
    this.position.z += (z - this.position.z) * ease;
    this.heading = wrapAngle(this.heading + wrapAngle(heading - this.heading) * ease);
  }

  /** 땅의 기울기와 흔들림을 반영해서 차를 놓는다. */
  pose(dt: number): void {
    const sin = Math.sin(this.heading);
    const cos = Math.cos(this.heading);
    const { terrain, position } = this;
    const height = (forward: number, side: number) => terrain.heightAt(position.x + sin * forward + cos * side, position.z + cos * forward - sin * side);
    const front = (height(1, 0.55) + height(1, -0.55)) / 2;
    const back = (height(-1, 0.55) + height(-1, -0.55)) / 2;
    const left = (height(1, 0.55) + height(-1, 0.55)) / 2;
    const right = (height(1, -0.55) + height(-1, -0.55)) / 2;
    const ground = (front + back) / 2;
    if (this.lastY === null || (dt === 0 && !this.flying)) {
      this.lastY = ground;
      this.climb = this.fall = 0;
      this.flying = false;
    }
    if (dt > 0 && !this.flying) {
      const y = this.lastY + (ground - this.lastY) * (1 - Math.exp(-22 * dt));
      const rate = (y - this.lastY) / dt;
      if (this.speed > 13 && this.climb - rate > 1.1 + GRAVITY * dt) {
        // 언덕을 넘을 때 땅이 더 빨리 내려가면 차가 뜬다.
        this.flying = true;
        this.fall = Math.min(this.climb, 4);
      } else this.lastY = y;
      this.climb += (rate - this.climb) * (1 - Math.exp(-12 * dt));
    }
    if (dt > 0 && this.flying) {
      this.fall -= GRAVITY * dt;
      this.lastY += this.fall * dt;
      const rate = clamp((ground - this.lastGround) / dt, -9, 9);
      if (this.lastY <= ground && this.fall < rate) {
        this.lastY = ground;
        this.flying = false;
        this.landed = rate - this.fall;
        this.liftSpeed -= Math.min(1.7, this.landed * 0.28);
        this.climb = rate;
      }
    }
    this.lastGround = ground;
    position.y = this.lastY;
    this.air = this.flying ? Math.max(0, this.lastY - ground) : 0;
    this.normal.set(0, 1, 0).addScaledVector(new Vector3(sin, 0, cos), -(front - back) / 2).addScaledVector(new Vector3(cos, 0, -sin), -(left - right) / 1.1).normalize();
    // 떠 있는 동안에는 땅의 기울기를 천천히 따라간다.
    this.slope.setFromUnitVectors(this.up, this.normal);
    this.tilt.slerp(this.slope, dt === 0 ? 1 : 1 - Math.exp(-(this.flying ? 1.5 : 26) * dt));
    this.turn.setFromAxisAngle(this.up, this.heading);
    this.group.position.copy(position);
    this.group.quaternion.copy(this.tilt).multiply(this.turn);

    if (dt > 0) {
      // 속도와 방향이 바뀌면 차체가 기울고, 거친 땅에서는 통통 튄다.
      const change = (this.speed - this.lastSpeed) / dt;
      this.lastSpeed = this.speed;
      this.surge += (clamp(change, -14, 12) - this.surge) * (1 - Math.exp(-7 * dt));
      const nose = this.flying ? clamp(-this.fall * 0.022, -0.1, 0.1) : clamp(-change * 0.0085, -0.065, 0.085);
      this.dive += (nose - this.dive) * (1 - Math.exp(-(this.flying ? 5 : 9) * dt));
      const side = (Math.tan(this.steer) * this.speed * this.speed) / WHEELBASE;
      this.lean += (clamp(side * 0.0062, -0.085, 0.085) - this.lean) * (1 - Math.exp(-6 * dt));
      const rough = terrain.land.roadAt(position.x, position.z) < 4 ? 0.12 : 1;
      const jolt = this.flying ? 0 : Math.min(20, Math.abs(this.speed)) * rough * (Math.random() - 0.5) * 1.6;
      this.liftSpeed += (-this.lift * 160 - this.liftSpeed * 13 + jolt * 3) * dt;
      this.lift += this.liftSpeed * dt;
    }
    this.body.position.y = this.lift;
    this.body.rotation.set(this.dive, 0, this.lean);
    this.spin += (this.speed / WHEEL_RADIUS) * dt;
    this.droop += ((this.flying ? 0.08 : 0) - this.droop) * (1 - Math.exp(-14 * dt));
    this.wheels.forEach((hub, i) => {
      hub.position.y = WHEEL_RADIUS - this.droop;
      hub.rotation.y = i < 2 ? this.steer : 0;
      hub.children[0].rotation.x = this.spin;
    });
    this.steering.quaternion.setFromAxisAngle(new Vector3(0, 0.5, -0.86).normalize(), this.steer * 2.6);

    const night = air.uLamps.value;
    this.glow.emissiveIntensity = 0.15 + night * 5;
    this.rear.emissiveIntensity = 0.12 + night * 1.6;
    this.beams.visible = night > 0.05;
    (this.beams.material as ShaderMaterial).uniforms.uPower.value = night;
  }

  brake(on: boolean): void {
    if (on) this.rear.emissiveIntensity += 2.6;
  }

  private readonly seatAt = new Vector3();

  /** 좌석의 월드 좌표와 방향 */
  seat(index: number, position: Vector3, rotation: Quaternion): void {
    this.seatAt.copy(seats[index] ?? seats[0]).add(this.body.position);
    this.group.updateMatrixWorld();
    position.copy(this.seatAt).applyMatrix4(this.group.matrixWorld);
    rotation.copy(this.group.quaternion).multiply(new Quaternion().setFromEuler(new Euler(this.dive, 0, this.lean)));
  }

  /** 내릴 때 설 자리. 막혀 있으면 반대쪽을 돌려준다. */
  exit(index: number): Vector3 {
    const spots = [1.35, -1.35, 1.9, -1.9].map((side) => (index === 0 ? side : -side));
    for (const side of spots) {
      const spot = new Vector3(this.position.x + Math.cos(this.heading) * side, 0, this.position.z - Math.sin(this.heading) * side);
      const wanted = spot.clone();
      this.terrain.resolve(spot, 0.3);
      if (this.terrain.open(spot.x, spot.z) && spot.distanceTo(wanted) < 0.6) return spot.setY(this.terrain.heightAt(spot.x, spot.z));
    }
    return this.position.clone();
  }

  get matrix(): Matrix4 {
    return this.group.matrixWorld;
  }
}

/** 전조등이 길에 비치는 빛 */
function createBeams(): Mesh {
  const geometry = new PlaneGeometry(9, 15, 6, 10).rotateX(-Math.PI / 2).translate(0, 0, 9.2);
  const material = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    polygonOffset: true,
    polygonOffsetFactor: -6,
    polygonOffsetUnits: -6,
    uniforms: { ...air, uPower: { value: 0 } },
    vertexShader: /* glsl */ `
varying vec2 vAt;
varying vec3 vWorld;
void main() {
  vAt = position.xz;
  vec4 world = modelMatrix * vec4(position + vec3(0.0, 0.07, 0.0), 1.0);
  vWorld = world.xyz;
  gl_Position = projectionMatrix * viewMatrix * world;
}`,
    fragmentShader: /* glsl */ `
uniform float uPower;
varying vec2 vAt;
varying vec3 vWorld;
${hazeChunk}
void main() {
  float far = vAt.y - 1.6;
  float spread = 0.42 + far * 0.2;
  float l = exp(-pow((vAt.x - 0.5) / spread, 2.0)) + exp(-pow((vAt.x + 0.5) / spread, 2.0));
  float fade = smoothstep(0.0, 1.6, far) * exp(-far * 0.2) * smoothstep(15.0, 9.0, far);
  gl_FragColor = vec4(vec3(1.0, 0.82, 0.55) * l * fade * uPower * 0.3, 1.0);
  ${outputChunk}
}`,
  });
  const beams = new Mesh(geometry, material);
  beams.renderOrder = 8;
  return beams;
}
