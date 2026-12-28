import { Vector3 } from 'three';
import type { WorldEvent } from '../net/messages';
import { flatDistance, type Activity, type Prompt, type Stage, type Tool } from './activity';
import { itemCode } from './items';
import type { Rest } from './rest';

const PERFECT: [number, number] = [5, 8.5];
const BURNT = 12;

/** 해변의 모닥불. 앉아서 마시멜로를 굽고 상대에게 준다. */
export class Campfire implements Activity {
  private roasting = false;
  private toasted = 0;
  private treat = false;
  private readonly fire: Vector3;

  constructor(
    private readonly stage: Stage,
    private readonly rest: Rest,
  ) {
    const { landmarks } = stage.world;
    this.fire = landmarks.at('bonfire', 0, 0, 0);
    const seat = (x: number, z: number) => landmarks.at('bonfire', x, 0.05, z);
    rest.add({ id: 'fire', label: '모닥불 앞에 앉기', seats: [seat(0.35, -2.07), seat(-0.35, -2.07)], heading: Math.PI / 2, view: Math.PI / 2, distance: 4, line: '타닥타닥 불 소리와 파도 소리가 들려요.', tools: () => this.choices() });
  }

  get item(): number {
    return this.sitting && (this.roasting || this.treat) ? itemCode('marshmallow') : 0;
  }

  private get sitting(): boolean {
    return this.rest.at?.id === 'fire';
  }

  prompts(): Prompt[] {
    if (!this.sitting || !this.roasting) return [];
    return [{ label: '마시멜로 꺼내기', at: this.fire.clone().add(new Vector3(0, 1.75, 0)), distance: 0, act: () => this.takeOut() }];
  }

  private choices(): Tool[] {
    if (this.roasting) return [];
    if (this.treat && this.stage.partner) return [{ icon: 'hand', label: '상대에게 주기', act: () => this.give() }];
    return [{ icon: 'marshmallow', label: '마시멜로 굽기', act: () => this.roast() }];
  }

  private roast(): void {
    this.roasting = true;
    this.treat = false;
    this.toasted = 0;
    this.stage.hold('roast');
    if (this.stage.companion) this.stage.companion.item = itemCode('marshmallow');
  }

  private takeOut(): void {
    const { stage } = this;
    this.roasting = false;
    stage.hold('sit');
    if (this.toasted < PERFECT[0]) stage.say('아직 덜 익었어요. 조금 더 구워 보세요.');
    else if (this.toasted > PERFECT[1]) stage.say('조금 탔어요. 하나 더 구워 볼까요?');
    else {
      this.treat = true;
      stage.sound.sparkle();
      stage.say('노릇하게 잘 구워졌어요. 상대에게 주면 좋아할 거예요.');
    }
  }

  private give(): void {
    const { stage } = this;
    this.treat = false;
    if (stage.companion) stage.companion.item = 0;
    stage.sync.sendEvent({ type: 'treat' });
    if (stage.partner) stage.world.hearts.emit(stage.partner.position, 1.2, 8);
    stage.sound.ornament();
    stage.say(`${stage.partnerName} 님에게 마시멜로를 건넸어요.`);
    stage.stamp('campfire');
  }

  stop(): void {
    this.roasting = false;
    this.treat = false;
    if (this.stage.companion && this.stage.companion.item === itemCode('marshmallow')) this.stage.companion.item = 0;
  }

  onEvent(_event: WorldEvent): void {}

  update(dt: number): void {
    const distance = flatDistance(this.stage.motion.position, this.fire);
    this.stage.sound.setFire(1 / (1 + (distance / 3.4) ** 2));
    if (!this.sitting && (this.roasting || this.treat)) this.stop();
    if (!this.roasting) return;
    const before = this.toasted;
    this.toasted += dt;
    if (before < PERFECT[0] && this.toasted >= PERFECT[0]) this.stage.say('노릇노릇해졌어요. 지금 꺼내면 딱 좋아요.');
    if (before < BURNT && this.toasted >= BURNT) this.stage.say('연기가 나기 시작했어요.');
  }
}
