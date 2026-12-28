import { Vector3, type Object3D } from 'three';
import { telescopeView } from '../ui/telescope';
import { flatDistance, type Activity, type Prompt, type Stage } from './activity';

const REACH = 2.2;

/** 별 언덕의 망원경. 밤이 되면 하늘을 향해 천천히 고개를 든다. */
export class Stars implements Activity {
  private readonly at: Vector3;
  private tube: Object3D | null = null;

  constructor(private readonly stage: Stage) {
    this.at = stage.world.landmarks.at('telescope', 0, 0, -1.1);
    stage.world.landmarks.when('telescope-tube', (node) => (this.tube = node));
  }

  get spots(): Vector3[] {
    return [this.at];
  }

  prompts(player: Vector3): Prompt[] {
    if (this.stage.held) return [];
    const distance = flatDistance(player, this.at);
    return distance > REACH ? [] : [{ label: '망원경 들여다보기', at: this.at.clone().add(new Vector3(0, 1.9, 0)), distance, act: () => this.look() }];
  }

  private look(): void {
    const { stage } = this;
    if (stage.world.daylight.elevation > -8) {
      stage.setClock(3 * 60);
      stage.say('별이 잘 보이도록 깊은 밤이 되었어요. 다시 들여다보세요.');
      return;
    }
    stage.open((close) => telescopeView(() => stage.stamp('stars'), close));
  }

  update(dt: number): void {
    if (!this.tube) return;
    const lift = -0.15 - 0.6 * Math.max(0, Math.min(1, this.stage.world.daylight.elevation / -10));
    this.tube.rotation.x += (lift - this.tube.rotation.x) * (1 - Math.exp(-1.2 * dt));
  }
}
