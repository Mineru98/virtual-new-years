import type { Vector3 } from 'three';
import { SUNRISE } from '../world/daylight';
import type { Activity, Prompt, Stage, Tool } from './activity';
import type { Rest } from './rest';

/** 이만큼 남았을 때부터 해돋이를 기다린다(분). */
const EARLY = 90;
const AFTER = 16;

/** 새해 첫 해돋이. 벤치에 앉아 있으면 해가 뜰 때까지 시간을 빠르게 보낼 수 있다. */
export class Sunrise implements Activity {
  private before = 0;

  constructor(
    private readonly stage: Stage,
    private readonly rest: Rest,
  ) {}

  prompts(_player: Vector3): Prompt[] {
    return [];
  }

  tools(): Tool[] {
    if (!this.rest.at?.id.startsWith('bench')) return [];
    const { minutes } = this.stage;
    if (minutes > SUNRISE - 3 && minutes < SUNRISE + AFTER) return [];
    return [{ icon: 'sun', label: '해돋이 보기', act: () => this.wait() }];
  }

  /** 해가 뜨기 직전으로 가서, 해가 떠오르는 동안 조금 빠르게 시간을 보낸다. */
  private wait(): void {
    const { stage } = this;
    const { minutes } = stage;
    const soon = minutes < SUNRISE && minutes > SUNRISE - EARLY;
    stage.setClock(Math.max(SUNRISE - 5, soon ? minutes : 0), 0.32);
    stage.rig.yaw = 1.42;
    stage.rig.pitch = 0.02;
    stage.say('바다 끝이 붉어지고 있어요. 곧 해가 떠요.');
  }

  update(): void {
    const { stage } = this;
    const now = stage.minutes;
    const passed = this.before < SUNRISE + 0.6 && now >= SUNRISE + 0.6 && now - this.before < 2;
    this.before = now;
    if (passed) {
      stage.sound.sparkle();
      stage.announce('새해 복 많이 받으세요', '2027년 첫 해가 떴어요');
      if (this.rest.together || stage.motion.position.x > 30) stage.stamp('sunrise');
    }
    // 해가 다 뜨면 시간을 다시 천천히 보낸다.
    // 다른 놀거리가 저녁으로 시각을 옮긴 때는 아침에 시작한 흐름이 아니므로 그대로 둔다.
    const { clock } = stage.sync.world;
    if (stage.sync.host && clock.rate > 0.2 && clock.minutes < SUNRISE + AFTER && now > SUNRISE + AFTER && now < SUNRISE + 200) stage.setClock(now);
  }
}
