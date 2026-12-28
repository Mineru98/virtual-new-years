import { Color, Euler, Group, Matrix4, Mesh, MeshBasicMaterial, MeshPhysicalMaterial, MeshStandardMaterial, PlaneGeometry, Quaternion, ShaderMaterial, AdditiveBlending, Vector3, type Object3D } from 'three';
import { air, hazeChunk, outputChunk, tune } from '../world/air';
import { clamp } from '../world/noise';
import type { RoadLine } from '../world/landscape';
import type { Terrain } from '../world/terrain';
import { wrapAngle } from '../player/motion';

const WHEELBASE = 2.02;
const WHEEL_RADIUS = 0.3;
const TOP_SPEED = 15.5;
const ROUGH_SPEED = 7;
const REVERSE_SPEED = 4;
const MAX_STEER = 0.56;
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
  /** 자동 운전 중이면 true */
  cruising = false;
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
  private lastSpeed = 0;
  private lastY: number | null = null;
  private readonly normal = new Vector3();
  private readonly up = new Vector3(0, 1, 0);
  private readonly tilt = new Quaternion();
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
    this.lastY = null;
    this.pose(0);
  }

  /** gas와 steer는 -1에서 1 사이이다. */
  drive(dt: number, gas: number, wheel: number): void {
    const ahead = this.speed >= -0.2;
    const onRoad = this.terrain.land.roadAt(this.position.x, this.position.z) < 5 || this.terrain.land.bareAt(this.position.x, this.position.z) > 0.4;
    const top = onRoad ? TOP_SPEED : ROUGH_SPEED;
    let push = 0;
    if (gas > 0.05) push = this.speed < 0 ? 11 : 5.6 * gas * (1 - clamp(this.speed / (top * Math.max(gas, 0.35)), 0, 1));
    else if (gas < -0.05) push = ahead && this.speed > 0.3 ? 12 * gas : 4 * gas * (1 - clamp(-this.speed / REVERSE_SPEED, 0, 1));
    const drag = Math.sign(this.speed) * (0.55 + Math.abs(this.speed) * 0.09 + Math.max(0, Math.abs(this.speed) - top) * 1.6);
    const before = this.speed;
    this.speed += (push - (Math.abs(gas) > 0.05 && Math.abs(this.speed) < 0.4 ? 0 : drag)) * dt;
    if (Math.abs(gas) <= 0.05 && Math.sign(before) !== Math.sign(this.speed)) this.speed = 0;
    this.speed = clamp(this.speed, -REVERSE_SPEED, TOP_SPEED + 2);

    // 빠를수록 앞바퀴를 덜 꺾는다.
    const limit = MAX_STEER / (1 + Math.max(0, this.speed - 3) * 0.13);
    this.steer += (wheel * limit - this.steer) * (1 - Math.exp(-7 * dt));
    this.move(dt);
  }

  private move(dt: number): void {
    this.heading = wrapAngle(this.heading + ((this.speed * Math.tan(this.steer)) / WHEELBASE) * dt);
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

  /** 길을 따라 스스로 달린다. */
  cruise(dt: number, road: RoadLine): void {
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
    const look = 3 + Math.round(Math.abs(this.speed) * 0.45);
    const at = points[(nearest + look * forward + points.length * 2) % points.length];
    const ahead = tangents[(nearest + look * forward + points.length * 2) % points.length];
    // 오른쪽 차선으로 달린다.
    const goalX = at.x - ahead.z * 1.7 * forward;
    const goalZ = at.z + ahead.x * 1.7 * forward;
    const error = wrapAngle(Math.atan2(goalX - this.position.x, goalZ - this.position.z) - this.heading);
    const wish = 10.5 - Math.min(5, Math.abs(error) * 9);
    this.drive(dt, clamp((wish - this.speed) * 0.5, -0.6, 0.85), clamp(error * 2.1, -1, 1));
  }

  /** 상대가 보낸 상태로 부드럽게 옮긴다. */
  follow(dt: number, x: number, z: number, heading: number, speed: number, steer: number): void {
    const far = Math.hypot(x - this.position.x, z - this.position.z) > 8;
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
    if (this.lastY === null || dt === 0) this.lastY = ground;
    this.lastY += (ground - this.lastY) * (1 - Math.exp(-22 * Math.max(dt, 1e-3)));
    position.y = this.lastY;
    this.normal.set(0, 1, 0).addScaledVector(new Vector3(sin, 0, cos), -(front - back) / 2).addScaledVector(new Vector3(cos, 0, -sin), -(left - right) / 1.1).normalize();
    this.tilt.setFromUnitVectors(this.up, this.normal);
    this.turn.setFromAxisAngle(this.up, this.heading);
    this.group.position.copy(position);
    this.group.quaternion.copy(this.tilt).multiply(this.turn);

    if (dt > 0) {
      // 속도와 방향이 바뀌면 차체가 기울고, 거친 땅에서는 통통 튄다.
      const change = (this.speed - this.lastSpeed) / dt;
      this.lastSpeed = this.speed;
      this.dive += (clamp(-change * 0.0055, -0.05, 0.05) - this.dive) * (1 - Math.exp(-6 * dt));
      this.lean += (clamp(this.steer * this.speed * 0.014, -0.07, 0.07) - this.lean) * (1 - Math.exp(-5 * dt));
      const rough = terrain.land.roadAt(position.x, position.z) < 4 ? 0.12 : 1;
      const jolt = Math.abs(this.speed) * rough * (Math.random() - 0.5) * 1.6;
      this.liftSpeed += (-this.lift * 160 - this.liftSpeed * 13 + jolt * 3) * dt;
      this.lift += this.liftSpeed * dt;
    }
    this.body.position.y = this.lift;
    this.body.rotation.set(this.dive, 0, this.lean);
    this.spin += (this.speed / WHEEL_RADIUS) * dt;
    this.wheels.forEach((hub, i) => {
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
  gl_FragColor = vec4(vec3(1.0, 0.82, 0.55) * l * fade * uPower * 0.55, 1.0);
  ${outputChunk}
}`,
  });
  const beams = new Mesh(geometry, material);
  beams.renderOrder = 8;
  void MeshBasicMaterial;
  return beams;
}
