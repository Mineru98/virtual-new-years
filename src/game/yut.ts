import { CylinderGeometry, Group, Mesh, MeshStandardMaterial, Quaternion, Vector3, type Object3D } from 'three';
import spotsFile from '../../assets-src/3d-builds/table/yut-spots.json';
import type { WorldEvent } from '../net/messages';
import { layout } from '../world/landmarks';
import { tune } from '../world/air';
import { flatDistance, type Activity, type Prompt, type Quit, type Stage } from './activity';

const REACH = 3.3;
const TOSS_SECONDS = 1.35;
const STEP_SECONDS = 0.28;
/** 윷 메시지의 turn. 0은 시작, 1은 던지기이다. */
const STOPPED = 2;

export type Side = 'me' | 'partner';

/** 말이 지나가는 길. 숫자는 말판의 칸이고 0이 출발하고 도착하는 자리이다. */
const outer = [0, 4, 5, 6, 7, 1, 8, 9, 10, 11, 2, 12, 13, 14, 15, 3, 16, 17, 18, 19, 0];
const fromFirst = [1, 21, 20, 28, 24, 25, 3, 16, 17, 18, 19, 0];
const fromSecond = [2, 23, 22, 28, 26, 27, 0];
const fromCenter = [28, 26, 27, 0];

export interface Piece {
  route: number[];
  at: number;
}

export const newPiece = (): Piece => ({ route: outer, at: 0 });

/** 말을 옮긴다. 지나간 칸과, 모퉁이에 멈춰서 바뀐 길을 돌려준다. */
export function advance({ route, at }: Piece, steps: number): { piece: Piece; path: number[]; home: boolean } {
  const end = Math.min(route.length - 1, at + steps);
  const path = route.slice(at + 1, end + 1);
  if (end === route.length - 1) return { piece: { route, at: end }, path, home: true };
  const stop = route[end];
  // 모퉁이나 가운데에 정확히 멈추면 지름길로 간다.
  if (route === outer && stop === 1) return { piece: { route: fromFirst, at: 0 }, path, home: false };
  if (route === outer && stop === 2) return { piece: { route: fromSecond, at: 0 }, path, home: false };
  if (route === fromFirst && stop === 28) return { piece: { route: fromCenter, at: 0 }, path, home: false };
  return { piece: { route, at: end }, path, home: false };
}

const names = ['', '도', '개', '걸', '윷', '모'];

/** 윷가락 네 개를 던져서 나온 칸 수. 도 1, 개 2, 걸 3, 윷 4, 모 5이다. */
export const throwSticks = (random: () => number = Math.random): number => {
  let flat = 0;
  for (let i = 0; i < 4; i++) if (random() < 0.56) flat++;
  return flat === 0 ? 5 : flat;
};

interface Stick {
  node: Object3D;
  from: Vector3;
  to: Vector3;
  end: Quaternion;
  spin: Vector3;
}

/** 둘이 한 번씩 던지며 겨루는 윷놀이. 말은 하나씩이다. */
export class Yut implements Activity {
  private playing = false;
  private turn: Side = 'me';
  private pieces: Record<Side, Piece> = { me: newPiece(), partner: newPiece() };
  private readonly tokens: Record<Side, Mesh>;
  private readonly sticks: Stick[] = [];
  private toss: number | null = null;
  private result = 0;
  private moving: { side: Side; path: number[]; left: number; then: () => void } | null = null;
  private think = 0;
  private readonly mat: Group;
  private readonly squares: Vector3[];
  private readonly shot = { position: new Vector3(), target: new Vector3() };
  private readonly at: Vector3;

  constructor(private readonly stage: Stage) {
    const { landmarks } = stage.world;
    this.at = landmarks.at('yut', 0, 0, 0);
    this.mat = landmarks.spots.get('yut') as Group;
    this.squares = (spotsFile as unknown as { yut_spots: [number, number, number][] }).yut_spots.map(([x, y, z]) => new Vector3(x, y, z));
    const token = (color: string) => {
      const mesh = new Mesh(new CylinderGeometry(0.026, 0.032, 0.05, 14), tune(new MeshStandardMaterial({ color, roughness: 0.35 }), undefined, 'plain'));
      mesh.castShadow = true;
      mesh.visible = false;
      this.mat.add(mesh);
      return mesh;
    };
    this.tokens = { me: token('#d8452f'), partner: token('#2f62c4') };
    for (let i = 0; i < 4; i++) {
      const node = landmarks.copy('yut-stick');
      node.scale.setScalar(1.35);
      this.mat.add(node);
      const x = (i - 1.5) * 0.07;
      node.position.set(x, 0.03, 0.42);
      node.rotation.y = Math.PI / 2;
      this.sticks.push({ node, from: new Vector3(), to: node.position.clone(), end: node.quaternion.clone(), spin: new Vector3() });
    }
  }

  prompts(player: Vector3): Prompt[] {
    if (this.playing) {
      const free = this.turn === 'me' && this.toss === null && !this.moving;
      return free ? [{ label: '윷 던지기', at: this.stage.world.landmarks.at('yut', 0, 0, 0.8), distance: 0, act: () => this.throw() }] : [];
    }
    if (this.stage.held) return [];
    const distance = flatDistance(player, this.at);
    return distance > REACH ? [] : [{ label: '윷놀이 하기', at: this.at.clone().add(new Vector3(0, 1.5, 0)), distance: distance - 0.4, act: () => this.begin(true) }];
  }

  quit(): Quit | null {
    return this.playing ? { label: '그만하기', act: () => this.stop() } : null;
  }

  private begin(mine: boolean): void {
    const { stage } = this;
    stage.dropEverything();
    this.playing = true;
    this.turn = mine ? 'me' : 'partner';
    this.pieces = { me: newPiece(), partner: newPiece() };
    this.toss = null;
    this.moving = null;
    this.think = 0;
    for (const side of ['me', 'partner'] as const) {
      this.tokens[side].visible = true;
      this.tokens[side].position.copy(this.squares[0]).add(new Vector3(side === 'me' ? 0.05 : 0.09, 0.025, side === 'me' ? 0.05 : -0.02));
    }
    const { landmarks, terrain } = stage.world;
    const tall = stage.engine.camera.aspect < 1;
    const where = (x: number) => {
      // 세로 화면에서는 폭이 좁으므로 말판 뒤에 나란히 서서 이쪽을 본다.
      const spot = tall ? landmarks.at('yut', x * 0.42, 0, -1.02) : landmarks.at('yut', x, 0, 0.05);
      return spot.setY(terrain.heightAt(spot.x, spot.z));
    };
    const [mySide, theirSide] = mine ? [0.96, -0.96] : [-0.96, 0.96];
    const face = (x: number) => tall ? layout.yut[2] - x * 0.18 : layout.yut[2] - (Math.sign(x) * Math.PI) / 2;
    const at = where(mySide);
    stage.motion.place(at.x, at.z, face(mySide));
    stage.hold('idle');
    stage.companion?.strike({ at: where(theirSide).toArray(), heading: face(theirSide), clip: 'idle' });
    this.shot.position.copy(landmarks.at('yut', 0, tall ? 2.2 : 1.75, tall ? 1.95 : 1.5));
    this.shot.target.copy(landmarks.at('yut', 0, tall ? 0.18 : 0.06, tall ? -0.2 : 0.02));
    if (mine) stage.sync.sendEvent({ type: 'yut', throw: 0, turn: 0 });
    stage.say(mine ? '빨간 말이 내 말이에요. 먼저 한 바퀴를 돌면 이겨요.' : `${stage.partnerName} 님이 윷판을 펼쳤어요. 빨간 말이 내 말이에요.`);
  }

  /** 놀이하는 동안의 구도. 게임이 shot을 쓰면 버튼이 숨으므로 카메라가 따라갈 곳을 직접 정한다. */
  get view(): typeof this.shot | null {
    return this.playing ? this.shot : null;
  }

  /** 내가 그만두면 상대도 기다리지 않도록 알린다. */
  stop(): void {
    if (!this.playing) return;
    this.end();
    this.stage.sync.sendEvent({ type: 'yut', throw: 0, turn: STOPPED });
  }

  onPartner(): void {
    this.end();
  }

  private end(): void {
    if (!this.playing) return;
    this.playing = false;
    this.moving = null;
    this.toss = null;
    this.stage.companion?.relax();
    this.stage.hold(null);
  }

  private throw(): void {
    const result = throwSticks();
    this.stage.me.playOnce('throw');
    this.stage.sync.sendEvent({ type: 'pose', clip: 'throw' });
    this.stage.sync.sendEvent({ type: 'yut', throw: result, turn: 1 });
    this.cast(result);
  }

  /** 윷가락을 던져 올린다. 납작한 면이 위로 온 개수가 결과이다. */
  private cast(result: number): void {
    this.result = result;
    this.toss = 0;
    const flats = result === 5 ? 0 : result;
    const order = [0, 1, 2, 3].sort(() => Math.random() - 0.5);
    this.sticks.forEach((stick, i) => {
      stick.from.set((this.turn === 'me' ? 0.5 : -0.5) + (i - 1.5) * 0.03, 0.5, 0.5);
      stick.to.set(-0.3 + i * 0.2 + (Math.random() - 0.5) * 0.07, 0.03, 0.3 + (Math.random() - 0.5) * 0.3);
      const up = order.indexOf(i) < flats;
      stick.end.setFromAxisAngle(yAxis, Math.PI / 2 + (Math.random() - 0.5) * 1.7).multiply(new Quaternion().setFromAxisAngle(xAxis, up ? Math.PI : 0));
      stick.spin.set(9 + Math.random() * 7, (Math.random() - 0.5) * 6, 0);
    });
    this.stage.sound.whoosh();
  }

  onEvent(event: WorldEvent): void {
    if (event.type !== 'yut') return;
    if (event.turn === 0) {
      const near = flatDistance(this.stage.motion.position, this.at) < 7;
      if (!this.playing && near) this.begin(false);
      else if (!near) this.stage.say(`${this.stage.partnerName} 님이 한옥 마을에서 윷놀이를 하자고 해요.`);
      return;
    }
    if (event.turn === STOPPED) {
      if (this.playing) this.stage.say(`${this.stage.partnerName} 님이 윷판에서 일어났어요.`);
      this.end();
      return;
    }
    if (this.playing && this.turn === 'partner' && event.throw >= 1 && event.throw <= 5) this.cast(event.throw);
  }

  update(dt: number): void {
    if (this.toss !== null) this.fly(dt);
    if (!this.playing) return;
    if (this.moving) this.walk(dt);
    // 따라다니는 캐릭터는 잠시 생각하고 던진다.
    if (this.turn === 'partner' && this.stage.companion && this.toss === null && !this.moving) {
      this.think += dt;
      if (this.think > 1.5) {
        this.think = 0;
        this.stage.companion.avatar.playOnce('throw');
        this.cast(throwSticks());
      }
    }
  }

  private fly(dt: number): void {
    if (this.toss === null) return;
    const before = this.toss;
    this.toss = Math.min(1, this.toss + dt / TOSS_SECONDS);
    const t = this.toss;
    this.sticks.forEach(({ node, from, to, end, spin }, i) => {
      const land = 0.78 + i * 0.03;
      const u = Math.min(1, t / land);
      node.position.lerpVectors(from, to, u);
      const bounce = t > land ? Math.abs(Math.sin(((t - land) / (1 - land)) * Math.PI * 2)) * 0.05 * (1 - t) * 4 : 0;
      node.position.y = to.y + Math.sin(u * Math.PI) * 0.75 + (from.y - to.y) * (1 - u) + bounce;
      node.quaternion.setFromAxisAngle(yAxis, spin.y * (1 - u)).multiply(turn.setFromAxisAngle(xAxis, spin.x * (1 - u))).multiply(end);
      if (before < land && t >= land) this.stage.sound.clack(1 - i * 0.12);
    });
    if (t < 1) return;
    this.toss = null;
    if (this.playing) this.settle();
  }

  private settle(): void {
    const { stage } = this;
    const side = this.turn;
    const steps = this.result;
    const { piece, path, home } = advance(this.pieces[side], steps);
    this.pieces[side] = piece;
    const again = steps >= 4;
    stage.announce(`${names[steps]}!`, again ? '한 번 더 던져요' : `${steps}칸`);
    this.moving = {
      side,
      path,
      left: STEP_SECONDS,
      then: () => {
        if (home) {
          this.finish(side);
          return;
        }
        const rival: Side = side === 'me' ? 'partner' : 'me';
        const mine = piece.route[piece.at];
        const other = this.pieces[rival];
        const caught = (other.at > 0 || other.route !== outer) && other.route[other.at] === mine;
        if (caught) {
          this.pieces[rival] = newPiece();
          this.tokens[rival].position.copy(this.squares[0]).add(new Vector3(0.09, 0.025, rival === 'me' ? 0.05 : -0.02));
          stage.say(side === 'me' ? '상대 말을 잡았어요. 한 번 더 던져요.' : '내 말이 잡혔어요. 처음부터 다시 가요.');
          stage.sound.click();
        }
        if (!again && !caught) this.turn = rival;
      },
    };
  }

  private walk(dt: number): void {
    const move = this.moving;
    if (!move) return;
    move.left -= dt;
    const token = this.tokens[move.side];
    const next = move.path[0];
    if (next !== undefined) {
      const goal = this.squares[next];
      token.position.lerp(point.set(goal.x + (move.side === 'me' ? 0.012 : -0.012), goal.y + 0.025, goal.z), 1 - Math.exp(-16 * dt));
      token.position.y = goal.y + 0.025 + Math.sin(Math.max(0, move.left / STEP_SECONDS) * Math.PI) * 0.05;
    }
    if (move.left > 0) return;
    if (move.path.length > 0) {
      move.path.shift();
      this.stage.sound.clack(0.35);
      move.left = STEP_SECONDS;
      if (move.path.length > 0) return;
    }
    this.moving = null;
    move.then();
  }

  private finish(side: Side): void {
    const { stage } = this;
    const won = side === 'me';
    stage.announce(won ? '이겼어요!' : `${stage.partnerName} 님이 이겼어요`, '이긴 사람의 새해 소원 하나를 들어주기');
    stage.sound.sparkle();
    (won ? stage.me : stage.partner?.avatar)?.playOnce('cheer');
    stage.stamp('yut');
    this.end();
  }
}

const xAxis = new Vector3(1, 0, 0);
const yAxis = new Vector3(0, 1, 0);
const turn = new Quaternion();
const point = new Vector3();
