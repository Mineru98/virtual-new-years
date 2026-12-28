import { InstancedMesh, Matrix4, Mesh, Quaternion, Vector3, type Object3D } from 'three';
import { Companion } from '../player/buddy';
import { wrapAngle } from '../player/motion';
import { pen } from '../world/landmarks';
import { flatDistance, type Activity, type Prompt, type Stage } from './activity';
import { itemCode } from './items';

const COUNT = 6;
const REACH = 3.2;
const FEED_SECONDS = 14;
const LEGS: [number, number, number][] = [
  [0.118, 0.332, 0.185],
  [-0.118, 0.332, 0.185],
  [0.118, 0.332, -0.215],
  [-0.118, 0.332, -0.215],
];
const NECK = new Vector3(0, 0.595, 0.325);

interface Sheep {
  at: Vector3;
  goal: Vector3;
  heading: number;
  size: number;
  wait: number;
  step: number;
  /** 고개를 숙인 정도 */
  graze: number;
  walking: boolean;
}

/** 양의 해를 맞아 바람 언덕에 사는 양들. 건초를 들고 있으면 다가와서 먹는다. */
export class Farm implements Activity {
  private readonly flock: Sheep[] = [];
  private readonly parts: { mesh: InstancedMesh; offset: Matrix4; kind: 'body' | 'head' | 'leg' }[] = [];
  private feeding = 0;
  private fed = 0;
  private readonly matrix = new Matrix4();
  private readonly base = new Matrix4();
  private readonly turn = new Quaternion();
  private readonly center: Vector3;

  constructor(private readonly stage: Stage) {
    const { landmarks, terrain } = stage.world;
    this.center = new Vector3(pen.x, terrain.heightAt(pen.x, pen.z), pen.z);
    for (let i = 0; i < COUNT; i++) {
      const at = this.wander();
      this.flock.push({ at, goal: at.clone(), heading: i * 1.3, size: i === 5 ? 0.66 : 0.95 + (i % 3) * 0.08, wait: i * 0.8, step: i, graze: i % 2, walking: false });
    }
    for (const [name, kind, each] of [['sheep-body', 'body', 1], ['sheep-head', 'head', 1], ['sheep-leg', 'leg', 4]] as const) {
      landmarks.when(name, (node) => this.build(node, kind, COUNT * each));
    }
  }

  private build(node: Object3D, kind: 'body' | 'head' | 'leg', count: number): void {
    let mesh: Mesh | null = null;
    node.traverse((child) => {
      if (child instanceof Mesh) mesh ??= child;
    });
    if (!mesh) return;
    const source = mesh as Mesh;
    source.updateMatrix();
    // 머리와 다리는 관절이 원점이고, 몸은 땅이 원점이다.
    const instanced = new InstancedMesh(source.geometry, source.material, count);
    instanced.castShadow = true;
    instanced.receiveShadow = true;
    instanced.frustumCulled = false;
    this.parts.push({ mesh: instanced, offset: source.matrix.clone(), kind });
    this.stage.world.group.add(instanced);
  }

  private wander(): Vector3 {
    return new Vector3(pen.x + (Math.random() * 2 - 1) * pen.hx * 0.86, 0, pen.z + (Math.random() * 2 - 1) * pen.hz * 0.86);
  }

  get item(): number {
    return this.feeding > 0 ? itemCode('hay') : 0;
  }

  get spots(): Vector3[] {
    return [this.center];
  }

  prompts(player: Vector3): Prompt[] {
    if (this.feeding > 0 || this.stage.held) return [];
    const distance = Math.hypot(Math.max(0, Math.abs(player.x - pen.x) - pen.hx), Math.max(0, Math.abs(player.z - pen.z) - pen.hz));
    if (distance > REACH) return [];
    const at = this.center.clone().lerp(player, 0.45).setY(this.center.y + 1.7);
    return [{ label: '양에게 건초 주기', at, distance: distance + 0.6, act: () => this.feed() }];
  }

  private feed(): void {
    const { stage } = this;
    this.feeding = FEED_SECONDS;
    this.fed = 0;
    if (stage.companion) stage.companion.item = itemCode('hay');
    stage.sound.bleat();
    stage.say('건초를 들었어요. 가만히 있으면 양이 다가와요.');
  }

  update(dt: number, time: number): void {
    const { stage } = this;
    const { motion, partner, world } = stage;
    const near = flatDistance(motion.position, this.center) < 90;
    for (const part of this.parts) part.mesh.visible = near;
    if (this.feeding > 0) {
      this.feeding -= dt;
      if (this.feeding <= 0) {
        if (partner instanceof Companion) partner.item = 0;
        if (this.fed > 0) stage.say('양이 배부르게 먹었어요. 복실복실한 새해예요.');
      }
    }
    if (!near) return;
    const theirs = partner?.item === itemCode('hay');
    this.flock.forEach((sheep, i) => this.move(sheep, i, dt, theirs && partner ? [motion.position, partner.position] : [motion.position]));
    for (const { mesh, offset, kind } of this.parts) {
      this.flock.forEach((sheep, i) => {
        this.base.compose(sheep.at, this.turn.setFromAxisAngle(up, sheep.heading), scale.setScalar(sheep.size));
        if (kind === 'body') mesh.setMatrixAt(i, this.matrix.copy(this.base).multiply(offset));
        else if (kind === 'head') {
          this.turn.setFromAxisAngle(right, sheep.graze * 0.85 + Math.sin(time * 5 + i) * 0.05 * sheep.graze);
          this.matrix.copy(this.base).multiply(joint.compose(NECK, this.turn, one)).multiply(offset);
          mesh.setMatrixAt(i, this.matrix);
        } else {
          LEGS.forEach(([x, y, z], k) => {
            const swing = sheep.walking ? Math.sin(sheep.step * 9 + (k === 0 || k === 3 ? 0 : Math.PI)) * 0.42 : 0;
            this.turn.setFromAxisAngle(right, swing);
            this.matrix.copy(this.base).multiply(joint.compose(leg.set(x, y, z), this.turn, one)).multiply(offset);
            mesh.setMatrixAt(i * 4 + k, this.matrix);
          });
        }
      });
      mesh.instanceMatrix.needsUpdate = true;
    }
    void world;
  }

  private move(sheep: Sheep, index: number, dt: number, people: Vector3[]): void {
    const { stage } = this;
    const { partner, motion, world } = stage;
    const calling = this.feeding > 0 || partner?.item === itemCode('hay');
    sheep.wait -= dt;
    if (calling && index < 4) {
      // 울타리 안에서 건초를 든 사람에게 가장 가까운 곳으로 간다.
      const person = people[index % people.length];
      const across = (index - 1.5) * 0.62;
      sheep.goal.set(
        Math.max(pen.x - pen.hx, Math.min(pen.x + pen.hx, person.x + (Math.abs(person.x - pen.x) > pen.hx ? 0 : across))),
        0,
        Math.max(pen.z - pen.hz, Math.min(pen.z + pen.hz, person.z + (Math.abs(person.x - pen.x) > pen.hx ? across : 0))),
      );
      const inside = Math.abs(person.x - pen.x) < pen.hx && Math.abs(person.z - pen.z) < pen.hz;
      if (inside) sheep.goal.add(sheep.at.clone().sub(person).setY(0).setLength(0.85));
    } else if (sheep.wait < 0) {
      sheep.wait = 4 + Math.random() * 7;
      if (Math.random() < 0.6) sheep.goal.copy(this.wander());
    }
    const dx = sheep.goal.x - sheep.at.x;
    const dz = sheep.goal.z - sheep.at.z;
    const left = Math.hypot(dx, dz);
    sheep.walking = left > 0.18;
    if (sheep.walking) {
      const pace = calling ? 1.25 : 0.55;
      const facing = Math.atan2(dx, dz);
      sheep.heading = wrapAngle(sheep.heading + wrapAngle(facing - sheep.heading) * (1 - Math.exp(-4 * dt)));
      sheep.at.x += Math.sin(sheep.heading) * pace * dt;
      sheep.at.z += Math.cos(sheep.heading) * pace * dt;
      sheep.step += dt * (calling ? 1.25 : 0.7);
    } else if (calling && index < 4) {
      const person = people[index % people.length];
      sheep.heading = wrapAngle(sheep.heading + wrapAngle(Math.atan2(person.x - sheep.at.x, person.z - sheep.at.z) - sheep.heading) * (1 - Math.exp(-4 * dt)));
      if (flatDistance(person, sheep.at) < 2 && this.feeding > 0 && Math.random() < dt * 0.35) {
        this.fed++;
        world.hearts.emit(sheep.at, 0.95, 3);
        stage.sound.bleat();
        stage.stamp('sheep');
      }
    }
    // 서로 겹치지 않게 조금씩 비켜선다.
    for (const other of this.flock) {
      const gap = flatDistance(other.at, sheep.at);
      if (other === sheep || gap > 0.75 || gap < 1e-3) continue;
      sheep.at.x += ((sheep.at.x - other.at.x) / gap) * (0.75 - gap) * 0.5;
      sheep.at.z += ((sheep.at.z - other.at.z) / gap) * (0.75 - gap) * 0.5;
    }
    sheep.at.y = world.land.heightAt(sheep.at.x, sheep.at.z);
    const down = sheep.walking ? 0 : calling && flatDistance(motion.position, sheep.at) < 2.4 ? -0.15 : index % 2 === 0 || sheep.wait > 3 ? 1 : 0;
    sheep.graze += (down - sheep.graze) * (1 - Math.exp(-3 * dt));
  }
}

const up = new Vector3(0, 1, 0);
const right = new Vector3(1, 0, 0);
const one = new Vector3(1, 1, 1);
const scale = new Vector3();
const leg = new Vector3();
const joint = new Matrix4();
