import { Group, Mesh, MeshStandardMaterial, SphereGeometry, type Object3D } from 'three';
import type { Avatar } from '../player/avatar';
import { tune } from '../world/air';
import type { Activity, Prompt, Stage } from './activity';

/** 손에 들 수 있는 물건. 상대 화면으로 번호를 보내므로 순서를 바꾸지 않는다. */
export const itemNames = ['none', 'marshmallow', 'bun', 'skewer', 'bowl', 'hay', 'grape', 'reel'] as const;
export type ItemName = (typeof itemNames)[number];
export const itemCode = (name: ItemName): number => itemNames.indexOf(name);

/** 막대를 수평에서 들어 올리는 각도 */
const STICK_LIFT = 0.2;

/** 한 사람이 손에 든 물건을 보여 준다. */
class Hand {
  private readonly made = new Map<ItemName, Object3D>();
  private shown: Object3D | null = null;
  private name: ItemName = 'none';
  private owner: Avatar | null = null;

  constructor(private readonly stage: Stage) {}

  private make(name: ItemName): Object3D {
    const { world } = this.stage;
    if (name === 'marshmallow') {
      const candy = world.prop('marshmallow');
      candy.position.y = 0.82;
      return new Group().add(world.prop('marshmallow-stick'), candy);
    }
    if (name === 'grape') {
      const grape = new Mesh(new SphereGeometry(0.035, 10, 8), tune(new MeshStandardMaterial({ color: '#7f9c3c', roughness: 0.25 }), undefined, 'plain'));
      grape.position.set(0, -0.07, 0.05);
      return new Group().add(grape);
    }
    if (name === 'hay') {
      const straw = new MeshStandardMaterial({ color: '#c9a55a', roughness: 1 });
      const bundle = new Group();
      for (let i = 0; i < 9; i++) {
        const blade = new Mesh(new SphereGeometry(0.012, 4, 3), tune(straw, undefined, 'plain'));
        blade.scale.set(1, 13, 1);
        blade.position.set((i % 3) * 0.018 - 0.02, -0.06, Math.floor(i / 3) * 0.018);
        blade.rotation.set((i - 4) * 0.07, 0, ((i * 7) % 5) * 0.08 - 0.16);
        bundle.add(blade);
      }
      return bundle;
    }
    const model = world.landmarks.copy(name);
    const holder = new Group().add(model);
    if (name === 'bun') {
      model.position.set(0, -0.09, 0.05);
      model.rotation.set(0.4, 1.2, 1.3);
      model.scale.setScalar(1.15);
    } else if (name === 'skewer') {
      model.position.set(0, -0.12, 0.03);
      model.scale.setScalar(1.1);
    } else if (name === 'reel') {
      model.position.set(0, -0.08, 0.08);
    } else {
      model.position.set(0, -0.12, 0.09);
    }
    return holder;
  }

  update(avatar: Avatar | null, code: number): void {
    const name = itemNames[code] ?? 'none';
    if (name !== this.name || avatar !== this.owner) {
      this.shown?.removeFromParent();
      this.shown = null;
      this.name = name;
      this.owner = avatar;
      if (avatar && name !== 'none') {
        let item = this.made.get(name);
        // 소품 파일이 늦게 도착할 수 있으므로 비어 있으면 다시 만든다.
        if (!item || item.children.length === 0) this.made.set(name, (item = this.make(name)));
        this.shown = item;
        avatar.attach(item, 'right');
      }
    }
    if (!avatar || !this.shown) return;
    if (name === 'marshmallow') avatar.pointForward(this.shown, STICK_LIFT);
    else if (name === 'skewer') avatar.pointForward(this.shown, 1.2);
    else if (name === 'bowl' || name === 'reel') avatar.pointForward(this.shown, Math.PI / 2);
  }
}

/** 두 사람이 손에 든 물건을 모두 맡는다. */
export class Items implements Activity {
  private readonly mine: Hand;
  private readonly theirs: Hand;

  constructor(
    private readonly stage: Stage,
    private readonly code: () => number,
  ) {
    this.mine = new Hand(stage);
    this.theirs = new Hand(stage);
  }

  prompts(): Prompt[] {
    return [];
  }

  update(): void {
    this.mine.update(this.stage.me, this.code());
    const { partner } = this.stage;
    this.theirs.update(partner?.avatar ?? null, partner?.item ?? 0);
  }
}
