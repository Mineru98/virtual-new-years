import { Vector3 } from 'three';
import type { WorldEvent } from '../net/messages';
import { layout } from '../world/landmarks';
import { flatDistance, type Activity, type Prompt, type Stage, type Tool } from './activity';
import { itemCode, type ItemName } from './items';
import type { Bench, Rest } from './rest';

const REACH = 2.1;
const EAT_SECONDS = 9;
/** 포도 한 알을 먹는 간격(초) */
const TOLL = 1.6;

interface Stall {
  name: 'bun' | 'skewer';
  label: string;
  at: Vector3;
  lines: string[];
}

/** 시장 간식, 떡국 한 상, 카페의 차, 새해 포도 열두 알 */
export class Meals implements Activity {
  private readonly stalls: Stall[];
  private readonly grapesAt: Vector3;
  private eating: { item: ItemName; left: number } | null = null;
  private bites = 0;
  /** 포도를 먹기 시작한 뒤 지난 시간. 먹고 있지 않으면 null이다. */
  private grapes: number | null = null;
  private eaten = 0;
  private late = 0;
  private lastToll = 0;

  constructor(
    private readonly stage: Stage,
    private readonly rest: Rest,
  ) {
    const { landmarks } = stage.world;
    this.stalls = [
      { name: 'bun', label: '붕어빵 나눠 먹기', at: landmarks.at('bun', 0, 0, 1.35), lines: ['팥이 가득한 붕어빵이에요. 머리부터 먹을까요, 꼬리부터 먹을까요?', '갓 구운 붕어빵이라 손이 따뜻해져요.', '이번에는 슈크림이에요.'] },
      { name: 'skewer', label: '어묵 꼬치 먹기', at: landmarks.at('soup', 0, 0, 1.45), lines: ['김이 나는 어묵 국물까지 마셨어요.', '추운 날에는 역시 어묵이에요.', '떡볶이 국물에 찍어 먹었어요.'] },
    ];
    this.grapesAt = landmarks.at('grapes', 0, 0, 1);
    this.addTables();
  }

  get spots(): Vector3[] {
    return [...this.stalls.map(({ at }) => at), this.grapesAt];
  }

  /** 떡국 상과 카페 탁자에 앉는 자리를 만든다. */
  private addTables(): void {
    const { landmarks } = this.stage.world;
    const pair = (name: 'soban' | 'tea', a: [number, number, number], b: [number, number, number]): Bench['seats'] => [landmarks.at(name, ...a), landmarks.at(name, ...b)];
    this.rest.add({
      id: 'soban',
      label: '떡국 먹으러 앉기',
      seats: pair('soban', [0.35, 0.05, -1.55], [-0.35, 0.05, -1.55]),
      heading: layout.soban[2],
      view: layout.soban[2] + 2.8,
      distance: 4.7,
      line: '새해 첫날의 떡국이 차려져 있어요.',
      tools: () => (this.eating ? [] : [{ icon: 'bowl', label: '떡국 한 숟갈', act: () => this.soup() }]),
    });
    this.rest.add({
      id: 'tea',
      label: '차 마시러 앉기',
      seats: pair('tea', [0.62, 0.06, 0], [-0.62, 0.06, 0]),
      heading: layout.tea[2],
      facing: [layout.tea[2] - Math.PI / 2, layout.tea[2] + Math.PI / 2],
      distance: 4.1,
      stamp: 'tea',
      line: '따뜻한 차와 딸기 케이크가 나왔어요.',
    });
  }

  get item(): number {
    if (this.grapes !== null) return itemCode('grape');
    return this.eating ? itemCode(this.eating.item) : 0;
  }

  prompts(player: Vector3): Prompt[] {
    const { stage } = this;
    if (this.grapes !== null) return this.grapes < 0.4 ? [] : [{ label: `포도 먹기 (${this.eaten} / 12)`, at: this.grapesAt.clone().add(new Vector3(0, 1.9, 0)), distance: 0, act: () => this.grape() }];
    if (stage.held || this.eating) return [];
    const prompts: Prompt[] = [];
    for (const stall of this.stalls) {
      const distance = flatDistance(player, stall.at);
      if (distance < REACH) prompts.push({ label: stall.label, at: stall.at.clone().add(new Vector3(0, 1.9, 0)), distance: distance - 0.4, act: () => this.buy(stall) });
    }
    const distance = flatDistance(player, this.grapesAt);
    if (distance < REACH) prompts.push({ label: '포도 열두 알 먹기', at: this.grapesAt.clone().add(new Vector3(0, 1.9, 0)), distance, act: () => this.startGrapes() });
    return prompts;
  }

  tools(): Tool[] {
    return [];
  }

  private buy(stall: Stall): void {
    const { stage } = this;
    this.eating = { item: stall.name, left: EAT_SECONDS };
    if (stage.companion) stage.companion.item = itemCode(stall.name);
    stage.me.playOnce('reach');
    stage.sync.sendEvent({ type: 'pose', clip: 'reach' });
    stage.sync.sendEvent({ type: 'treat' });
    stage.sound.ornament();
    stage.say(stall.lines[this.bites++ % stall.lines.length]);
    if (stage.partner) stage.world.hearts.emit(stage.partner.position, 1.6, 4);
    stage.stamp('snack');
  }

  private soup(): void {
    const { stage } = this;
    this.eating = { item: 'bowl', left: 3.4 };
    if (stage.companion) stage.companion.item = itemCode('bowl');
    this.bites++;
    stage.sound.tick(1.2);
    const lines = ['뜨끈한 떡국 한 숟갈이에요.', '쫄깃한 떡이 가득해요.', '한 그릇을 다 비웠어요. 이제 한 살 더 먹었어요.'];
    const at = (this.bites - 1) % lines.length;
    stage.say(lines[at]);
    if (at === 2) {
      stage.stamp('soup');
      if (stage.partner) stage.world.hearts.emit(stage.motion.position.clone().lerp(stage.partner.position, 0.5), 1.5, 7);
    }
  }

  private startGrapes(): void {
    const { stage } = this;
    stage.dropEverything();
    const { x, z } = this.grapesAt;
    stage.motion.place(x + 0.35, z, layout.grapes[2] + Math.PI);
    stage.hold('idle');
    this.grapes = 0;
    this.eaten = 0;
    this.late = 0;
    this.lastToll = 0;
    stage.companion?.strike({ at: [x - 0.35, stage.world.terrain.heightAt(x - 0.35, z), z], heading: layout.grapes[2] + Math.PI, clip: 'idle' });
    if (stage.companion) stage.companion.item = itemCode('grape');
    stage.say('종이 울릴 때마다 한 알씩 먹어요. 스페인에서 새해를 맞는 방법이에요.');
  }

  private grape(): void {
    if (this.grapes === null) return;
    const off = Math.abs(this.grapes - this.lastToll * TOLL);
    if (this.eaten >= this.lastToll) return;
    this.eaten++;
    if (off > 0.75) this.late++;
    this.stage.me.playOnce('reach');
    this.stage.sound.tick(off < 0.75 ? 1.5 : 0.8);
  }

  stop(): void {
    if (this.grapes === null) return;
    this.grapes = null;
    if (this.stage.companion) this.stage.companion.item = 0;
    this.stage.companion?.relax();
    this.stage.hold(null);
  }

  private finishGrapes(): void {
    const { stage } = this;
    const all = this.eaten >= 12;
    this.stop();
    if (!all) {
      stage.say(`${this.eaten}알을 먹었어요. 한 번 더 하면 열두 달을 다 채울 수 있어요.`);
      return;
    }
    stage.announce(this.late === 0 ? '열두 알을 딱 맞춰 먹었어요' : '열두 달의 행운을 다 채웠어요');
    stage.sound.sparkle();
    stage.me.playOnce('cheer');
    stage.companion?.avatar.playOnce('cheer');
    stage.stamp('grapes');
  }

  onEvent(event: WorldEvent): void {
    if (event.type !== 'treat') return;
    this.stage.world.hearts.emit(this.stage.motion.position, 1.5, 4);
  }

  update(dt: number): void {
    const { stage } = this;
    if (this.eating) {
      this.eating.left -= dt;
      if (this.eating.left <= 0) {
        this.eating = null;
        if (stage.companion) stage.companion.item = 0;
      }
    }
    if (this.grapes === null) return;
    this.grapes += dt;
    const toll = Math.min(13, Math.floor(this.grapes / TOLL + 0.001));
    if (toll > this.lastToll) {
      this.lastToll = toll;
      if (toll <= 12) {
        stage.sound.bell(0.8);
        stage.announce(String(toll));
        stage.companion?.avatar.playOnce('reach');
      }
    }
    if (toll > 12) this.finishGrapes();
  }
}
