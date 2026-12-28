import { BufferAttribute, BufferGeometry, DoubleSide, Group, Line, LineBasicMaterial, Mesh, MeshBasicMaterial, Vector3 } from 'three';
import { Companion } from '../player/buddy';
import { tune } from '../world/air';
import { flatDistance, type Activity, type Prompt, type Quit, type Stage, type Tool } from './activity';
import { itemCode } from './items';

const REACH = 2.6;
const STRING = 18;
const TAIL = 22;
/** 바람이 부는 방향. 바다 쪽으로 분다. */
const WIND = 1.45;

/** 줄에 매달려 나는 연 하나. 꼬리와 줄의 모양은 해마다 부는 바람처럼 흔들린다. */
class Flight {
  readonly group = new Group();
  readonly at = new Vector3();
  private readonly kite: Group;
  private readonly line: Line;
  private readonly tail: Mesh;

  constructor(stage: Stage) {
    this.kite = stage.world.landmarks.copy('kite');
    this.kite.scale.setScalar(1.7);
    const string = new BufferGeometry();
    string.setAttribute('position', new BufferAttribute(new Float32Array(STRING * 3), 3));
    this.line = new Line(string, tune(new LineBasicMaterial({ color: '#f5efe4', transparent: true, opacity: 0.65 }), undefined, 'plain'));
    const ribbon = new BufferGeometry();
    ribbon.setAttribute('position', new BufferAttribute(new Float32Array(TAIL * 2 * 3), 3));
    const index: number[] = [];
    for (let i = 0; i < TAIL - 1; i++) index.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
    ribbon.setIndex(index);
    this.tail = new Mesh(ribbon, tune(new MeshBasicMaterial({ color: '#e2603f', side: DoubleSide }), undefined, 'plain'));
    this.line.frustumCulled = this.tail.frustumCulled = false;
    this.group.add(this.kite, this.line, this.tail);
    this.group.visible = false;
    stage.world.group.add(this.group);
  }

  /** hand에서 뻗은 줄 끝에 연을 놓는다. side는 좌우, lift는 높이의 각도이다. */
  update(hand: Vector3, side: number, lift: number, length: number, time: number): void {
    const azimuth = WIND + side;
    this.at.set(Math.sin(azimuth) * Math.cos(lift), Math.sin(lift), Math.cos(azimuth) * Math.cos(lift)).multiplyScalar(length).add(hand);
    this.at.x += Math.sin(time * 1.3) * 0.25;
    this.at.y += Math.sin(time * 1.9 + 1) * 0.22;
    this.kite.position.copy(this.at);
    // 연의 앞면이 바람을 안고 사람 쪽을 내려다본다.
    this.kite.lookAt(hand.x, this.at.y - length * 0.35, hand.z);
    this.kite.rotateZ(-side * 0.5 + Math.sin(time * 2.1) * 0.09);
    const string = (this.line.geometry as BufferGeometry).attributes.position as BufferAttribute;
    for (let i = 0; i < STRING; i++) {
      const t = i / (STRING - 1);
      const sag = Math.sin(t * Math.PI) * length * 0.05;
      string.setXYZ(i, hand.x + (this.at.x - hand.x) * t, hand.y + (this.at.y - hand.y) * t - sag, hand.z + (this.at.z - hand.z) * t);
    }
    string.needsUpdate = true;
    const ribbon = (this.tail.geometry as BufferGeometry).attributes.position as BufferAttribute;
    const root = new Vector3(0, -0.525, 0).applyMatrix4(this.kite.matrixWorld);
    for (let i = 0; i < TAIL; i++) {
      const t = i / (TAIL - 1);
      const wave = Math.sin(time * 4.2 - t * 7) * 0.45 * t;
      const x = root.x + Math.sin(azimuth) * t * 2.1 + Math.cos(azimuth) * wave;
      const y = root.y - t * 2.5 + Math.sin(time * 3.1 - t * 5) * 0.18 * t;
      const z = root.z + Math.cos(azimuth) * t * 2.1 - Math.sin(azimuth) * wave;
      const half = 0.055 * (1 - t * 0.6);
      ribbon.setXYZ(i * 2, x - half, y, z + half);
      ribbon.setXYZ(i * 2 + 1, x + half, y, z - half);
    }
    ribbon.needsUpdate = true;
  }
}

/** 바람 언덕에서 연을 날린다. 조이스틱으로 연을 움직이고, 줄을 풀거나 감는다. */
export class Kite implements Activity {
  private flying = false;
  private side = 0;
  private lift = 0.7;
  private length = 14;
  private wanted = 14;
  private aloft = 0;
  private readonly mine: Flight;
  private readonly theirs: Flight;
  private readonly at: Vector3;
  private readonly hand = new Vector3();
  focus: Vector3 | null = null;

  constructor(private readonly stage: Stage) {
    this.at = stage.world.landmarks.at('kite', 0, 0, 0);
    this.mine = new Flight(stage);
    this.theirs = new Flight(stage);
  }

  get steering(): boolean {
    return this.flying;
  }

  get item(): number {
    return this.flying ? itemCode('reel') : 0;
  }

  prompts(player: Vector3): Prompt[] {
    if (this.flying || this.stage.held) return [];
    const distance = flatDistance(player, this.at);
    return distance > REACH ? [] : [{ label: '연날리기', at: this.at.clone().add(new Vector3(0, 1.8, 0)), distance: distance - 0.5, act: () => this.start() }];
  }

  quit(): Quit | null {
    return this.flying ? { label: '연 내리기', act: () => this.stop() } : null;
  }

  tools(): Tool[] {
    if (!this.flying) return [];
    return [
      { icon: 'up', label: '줄 풀기', act: () => (this.wanted = Math.min(48, this.wanted + 8)) },
      { icon: 'down', label: '줄 감기', act: () => (this.wanted = Math.max(8, this.wanted - 8)) },
    ];
  }

  private start(): void {
    const { stage } = this;
    stage.dropEverything();
    this.flying = true;
    this.side = 0;
    this.lift = 0.35;
    this.length = 4;
    this.wanted = 18;
    this.aloft = 0;
    stage.motion.place(this.at.x, this.at.z, WIND);
    stage.hold('idle');
    stage.rig.yaw = WIND;
    stage.rig.pitch = 0.28;
    const { partner } = stage;
    if (partner instanceof Companion) partner.strike({ at: [this.at.x - 0.6, stage.world.terrain.heightAt(this.at.x - 0.6, this.at.z + 1.1), this.at.z + 1.1], heading: WIND - 0.35, clip: 'idle' });
    stage.say('조이스틱이나 방향키로 연을 움직여 보세요.');
  }

  stop(): void {
    if (!this.flying) return;
    this.flying = false;
    this.stage.companion?.relax();
    this.stage.hold(null);
  }

  update(dt: number, time: number): void {
    const { stage } = this;
    this.mine.group.visible = this.flying;
    if (this.flying) {
      const { move } = stage.input;
      const gust = Math.sin(time * 0.7) * 0.05 + Math.sin(time * 1.7 + 2) * 0.03;
      this.side += (move.x * -0.75 + gust) * dt;
      this.side *= 1 - 0.12 * dt;
      this.side = Math.max(-0.95, Math.min(0.95, this.side));
      this.lift += (move.y * 0.55 + (0.78 - this.lift) * 0.12) * dt;
      this.lift = Math.max(0.16, Math.min(1.2, this.lift));
      this.length += (this.wanted - this.length) * (1 - Math.exp(-1.1 * dt));
      stage.me.handPosition('right', this.hand);
      this.mine.update(this.hand, this.side, this.lift, this.length, time);
      stage.me.group.rotation.y = WIND + this.side * 0.5;
      this.aloft += dt;
      if (this.aloft > 9) stage.stamp('kite');
      if (Math.floor(this.aloft / 7) !== Math.floor((this.aloft - dt) / 7)) stage.sound.blow(0.35);
    }
    const { partner } = stage;
    const away = partner?.item === itemCode('reel');
    this.theirs.group.visible = away;
    if (partner && away) {
      partner.avatar.handPosition('right', this.hand);
      this.theirs.update(this.hand, Math.sin(time * 0.3) * 0.4, 0.75 + Math.sin(time * 0.23) * 0.15, 20, time + 3);
    }
  }
}
