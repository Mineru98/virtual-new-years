import { Vector3 } from 'three';
import type { WorldState } from '../net/messages';
import { flatDistance, type Activity, type Prompt, type Stage } from './activity';

const REACH = 2.4;

/** 등대의 불을 켜고 끈다. 켜 두면 다음에 들어왔을 때도 켜져 있다. */
export class Beacon implements Activity {
  private readonly door: Vector3;

  constructor(private readonly stage: Stage) {
    this.door = stage.world.landmarks.at('lighthouse', 0, 0, 4.7);
  }

  get spots(): Vector3[] {
    return [this.door];
  }

  prompts(player: Vector3): Prompt[] {
    if (this.stage.held) return [];
    const distance = flatDistance(player, this.door);
    if (distance > REACH) return [];
    const { beacon } = this.stage.sync.world;
    return [{ label: beacon ? '등대 불 끄기' : '등대 불 켜기', at: this.door.clone().add(new Vector3(0, 2, 0)), distance, act: () => this.toggle(!beacon) }];
  }

  private toggle(on: boolean): void {
    const { stage } = this;
    stage.sync.updateWorld({ beacon: on });
    stage.sound.click();
    if (!on) return;
    stage.stamp('beacon');
    stage.rig.pitch = 0.36;
    stage.say(stage.world.daylight.elevation > -2 ? '등대에 불을 켰어요. 밤이 되면 바다 멀리까지 비춰요.' : '등대에 불을 켰어요. 빛이 바다 멀리까지 닿아요.');
  }

  onWorld({ beacon }: WorldState): void {
    if (beacon && !this.stage.world.beacon) this.stage.sound.sparkle();
    this.stage.world.beacon = beacon;
  }

  update(): void {}
}
