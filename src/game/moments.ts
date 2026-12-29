import type { Vector3 } from 'three';
import { flatDistance, type Activity, type Prompt, type Stage } from './activity';
import type { Hands } from './hands';

/** 버튼 없이도 함께 있으면 채워지는 데이트: 손잡고 걷기, 스케이트, 벚꽃 구경 */
export class Moments implements Activity {
  private walked = 0;
  private skated = 0;
  private bloom = 0;
  private spoke = false;
  private readonly tree: Vector3;

  constructor(
    private readonly stage: Stage,
    private readonly hands: Hands,
  ) {
    this.tree = stage.world.landmarks.at('blossom', 0, 0, 0);
  }

  prompts(): Prompt[] {
    return [];
  }

  update(dt: number): void {
    const { stage } = this;
    const { motion, partner, world } = stage;
    if (!partner) return;
    const gap = flatDistance(motion.position, partner.position);
    if (this.hands.role && motion.speed > 0.5) {
      this.walked += motion.speed * dt;
      if (this.walked > 20) {
        this.walked = 0;
        stage.stamp('hands');
      }
    }
    const onIce = world.onIce(motion.position.x, motion.position.z);
    if (onIce && !this.spoke) {
      this.spoke = true;
      stage.say('얼음 위에서는 스케이트를 타요. 손을 잡고 타면 더 좋아요.');
    }
    if (onIce && gap < 8 && motion.speed > 1) {
      this.skated += motion.speed * dt;
      if (this.skated > 22) {
        this.skated = 0;
        stage.stamp('skate');
      }
    }
    if (gap < 5 && flatDistance(motion.position, this.tree) < 4) {
      const before = this.bloom;
      this.bloom += dt;
      if (before < 0.4 && this.bloom >= 0.4) stage.say('한겨울에 벚꽃이 피었어요. 따뜻한 나라에서는 1월에도 벚꽃을 봐요.');
      if (this.bloom > 3) {
        this.bloom = 0.5;
        stage.stamp('blossom');
      }
    }
  }
}
