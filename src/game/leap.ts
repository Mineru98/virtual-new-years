import type { WorldEvent } from '../net/messages';
import { Companion } from '../player/buddy';
import { flatDistance, type Activity, type Prompt, type Stage, type Tool } from './activity';
import type { Hands } from './hands';

/** 따라다니는 캐릭터가 나를 보고 따라 뛰기까지 걸리는 시간(초)과 거리(m) */
const ECHO = 0.2;
const NEAR = 7;

/** 걷거나 뛰다가 점프하기. 손을 잡고 있으면 둘이 함께 뛴다. */
export class Leap implements Activity {
  private echo: number | null = null;

  constructor(
    private readonly stage: Stage,
    private readonly hands: Hands,
  ) {}

  prompts(): Prompt[] {
    return [];
  }

  /** 다른 버튼이 늘거나 줄어도 늘 같은 자리에 놓이도록 따로 가져간다. */
  readonly button: Tool = { icon: 'jump', label: '점프', act: () => this.jump() };

  private get onIce(): boolean {
    const { motion, world } = this.stage;
    return world.onIce(motion.position.x, motion.position.z) && motion.speed > 1.5;
  }

  private jump(): void {
    const { stage, hands } = this;
    const hand = hands.role !== null;
    // 얼음 위에서 달리다가 뛰면 한 바퀴 돈다.
    if (!stage.me.leap(this.onIce && !hand)) return;
    stage.sound.leap();
    stage.sync.sendEvent({ type: 'hop', ...(hand && { hand: true as const }) });
    // 손을 잡은 상대는 소식을 받고 함께 뛰므로, 내 화면에서도 바로 뛰게 한다.
    if (hand && stage.partner?.real) stage.partner.avatar.leap();
    const { companion, motion } = stage;
    if (companion && companion.ride === 0 && flatDistance(companion.position, motion.position) < NEAR) this.echo = hand ? 0 : ECHO;
  }

  onEvent(event: WorldEvent): void {
    if (event.type !== 'hop' || event.car) return;
    const { stage, hands } = this;
    if (stage.partner?.real) stage.partner.avatar.leap(stage.partner.speed > 1.5 && stage.world.onIce(stage.partner.position.x, stage.partner.position.z));
    if (event.hand && hands.role !== null && stage.me.leap()) stage.sound.leap();
  }

  update(dt: number): void {
    const { stage } = this;
    if (this.echo !== null && (this.echo -= dt) <= 0) {
      this.echo = null;
      if (stage.partner instanceof Companion) stage.partner.avatar.leap();
    }
    for (const [avatar, position, mine] of [[stage.me, stage.motion.position, true], [stage.partner?.avatar, stage.partner?.position, false]] as const) {
      if (!avatar?.landed || !position) continue;
      avatar.landed = false;
      const snow = stage.world.snowAt(position.x, position.z) > 0.35;
      if (mine) stage.sound.footstep(snow ? 'snow' : 'stone', 1.7);
      if (snow) stage.world.bursts.emit(position.clone().setY(position.y + 0.08), 12);
    }
  }
}
