import { Vector3 } from 'three';
import type { WorldEvent } from '../net/messages';
import { flatDistance, type Activity, type Prompt, type Quit, type Stage } from './activity';

const RADIUS = 0.42;
/** 둘이 한 바퀴 도는 시간(초) */
const TURN = 7.2;

/** 전구가 켜진 정자에서 추는 왈츠. 둘이 마주 보고 가운데를 돌며, 정자 안을 천천히 돈다. */
export class Waltz implements Activity {
  private dancing = false;
  private since = 0;
  private readonly center: Vector3;
  private readonly spot = new Vector3();
  focus: Vector3 | null = null;
  private readonly look = { position: new Vector3(), target: new Vector3() };

  constructor(private readonly stage: Stage) {
    this.center = stage.world.landmarks.at('gazebo', 0, 0, 0);
    this.center.y = stage.world.terrain.heightAt(this.center.x, this.center.z);
  }

  get view(): typeof this.look | null {
    return this.dancing ? this.look : null;
  }

  get spots(): Vector3[] {
    return [this.center];
  }

  prompts(player: Vector3): Prompt[] {
    if (this.dancing || this.stage.held) return [];
    const distance = flatDistance(player, this.center);
    return distance > 2.6 ? [] : [{ label: '왈츠 추기', at: this.center.clone().add(new Vector3(0, 1.9, 0)), distance, act: () => this.offer() }];
  }

  quit(): Quit | null {
    return this.dancing ? { label: '그만 추기', act: () => this.stop() } : null;
  }

  private offer(): void {
    const { stage } = this;
    if (!stage.partner?.real) {
      this.start();
      return;
    }
    stage.sync.sendEvent({ type: 'show', name: 'waltz:ask' });
    stage.say(`${stage.partnerName} 님에게 춤을 청했어요.`);
  }

  private start(): void {
    this.stage.dropEverything();
    this.dancing = true;
    this.since = 0;
    this.focus = this.center.clone();
    this.stage.hold('walk');
    this.stage.sound.play('waltz');
    const tall = this.stage.engine.camera.aspect < 1;
    const { landmarks } = this.stage.world;
    // 기둥에 가리지 않도록 난간이 트인 쪽에서 바라본다.
    this.look.position.copy(landmarks.at('gazebo', 0, 1.65, tall ? 6.4 : 5));
    this.look.target.copy(landmarks.at('gazebo', 0, tall ? 1.35 : 1.2, 0));
  }

  stop(): void {
    if (!this.dancing) return;
    this.dancing = false;
    this.focus = null;
    this.stage.sound.play(null);
    this.stage.companion?.relax();
    this.stage.hold(null);
    this.stage.sync.sendEvent({ type: 'show', name: 'waltz:end' });
  }

  onEvent(event: WorldEvent): void {
    if (event.type !== 'show') return;
    const { stage } = this;
    if (event.name === 'waltz:ask') {
      stage.ask(`${stage.partnerName} 님이 정자에서 왈츠를 추자고 해요.`, '함께 추기', '다음에', (yes) => {
        stage.sync.sendEvent({ type: 'show', name: yes ? 'waltz:yes' : 'waltz:no' });
        if (yes) this.start();
      });
    }
    if (event.name === 'waltz:yes') this.start();
    if (event.name === 'waltz:no') stage.say(`${stage.partnerName} 님이 다음에 추자고 해요.`);
    if (event.name === 'waltz:end' && this.dancing) {
      this.stop();
    }
  }

  update(dt: number): void {
    if (!this.dancing || !this.focus) return;
    const { stage } = this;
    const { motion, me, partner, sync } = stage;
    this.since += dt;
    const now = Date.now() / 1000;
    // 세 박자에 맞춰 한 걸음마다 조금씩 빨라졌다 느려진다.
    const beat = now / TURN;
    const turn = (beat - Math.floor(beat)) * Math.PI * 2 + Math.sin(beat * Math.PI * 2 * 3) * 0.12;
    const drift = now * 0.16;
    this.spot.set(this.center.x + Math.cos(drift) * 0.7, this.center.y, this.center.z + Math.sin(drift) * 0.7);
    const lead = sync.me.who === 'a' ? 0 : Math.PI;
    const place = (angle: number) => new Vector3(this.spot.x + Math.sin(angle) * RADIUS, this.center.y + Math.abs(Math.sin(beat * Math.PI * 2 * 1.5)) * 0.025, this.spot.z + Math.cos(angle) * RADIUS);
    motion.position.lerp(place(turn + lead), 1 - Math.exp(-7 * dt));
    motion.heading = turn + lead + Math.PI;
    motion.speed = 0.95;
    me.holding = 'left';
    if (partner && !partner.real) {
      stage.companion?.strike({ at: place(turn + lead + Math.PI).toArray(), heading: turn + lead, clip: 'walk' });
    }
    if (partner) partner.avatar.holding = 'left';
    this.focus.lerp(this.spot, 1 - Math.exp(-2 * dt));
    if (Math.floor(this.since / 5) !== Math.floor((this.since - dt) / 5)) stage.world.hearts.emit(this.spot, 1.7, 3);
    if (this.since > 9) stage.stamp('waltz');
  }
}
