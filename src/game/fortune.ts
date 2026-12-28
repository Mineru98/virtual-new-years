import { Vector3 } from 'three';
import { fortuneCard, wishRack } from '../ui/fortune';
import { flatDistance, type Activity, type Prompt, type Stage } from './activity';
import { fortunes } from './fortunes';

const REACH = 2.3;

/** 세계의 새해 광장에서 새해 운세를 뽑고, 소원지를 묶는다. */
export class Fortune implements Activity {
  private readonly at: Vector3;

  constructor(private readonly stage: Stage) {
    this.at = stage.world.landmarks.at('rack', 0, 0, 0.9);
  }

  get spots(): Vector3[] {
    return [this.at];
  }

  prompts(player: Vector3): Prompt[] {
    if (this.stage.held) return [];
    const distance = flatDistance(player, this.at);
    if (distance > REACH) return [];
    return [{ label: '새해 운세 뽑기', at: this.at.clone().add(new Vector3(0, 1.9, 0)), distance: distance - 0.3, act: () => this.draw(), other: { label: '소원지 묶기', act: () => this.wish() } }];
  }

  private draw(): void {
    const { stage } = this;
    const fortune = fortunes[Math.floor(Math.random() * fortunes.length)];
    stage.sound.clack(1);
    stage.sound.ornament();
    stage.open((shut) => {
      const close = () => {
        shut();
        stage.stamp('fortune');
      };
      return fortuneCard(
        fortune,
        () => {
          close();
          stage.me.playOnce('reach');
          stage.sync.sendEvent({ type: 'pose', clip: 'reach' });
          stage.say('운세 종이를 묶었어요. 좋은 일은 남고 나쁜 일은 날아가요.');
        },
        close,
      );
    });
  }

  private wish(): void {
    const { stage } = this;
    const { sync } = stage;
    stage.open((close) =>
      wishRack({
        wishes: sync.wishes,
        onHang: (wish) => {
          close();
          const id = `${sync.me.who}${Date.now().toString(36)}`;
          sync.hang(id, [wish, Math.floor(Math.random() * 5)]);
          stage.me.playOnce('reach');
          stage.sync.sendEvent({ type: 'pose', clip: 'reach' });
          stage.sound.sparkle();
          stage.say('소원지를 묶었어요. 다음에 와도 그대로 있어요.');
          stage.stamp('wish');
        },
        onClose: close,
      }),
    );
  }

  update(): void {}
}
