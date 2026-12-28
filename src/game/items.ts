import { BoxGeometry, ConeGeometry, CylinderGeometry, Group, Mesh, MeshStandardMaterial, SphereGeometry, TorusGeometry, type BufferGeometry, type Object3D } from 'three';
import type { Avatar } from '../player/avatar';
import { tune } from '../world/air';
import type { Activity, Prompt, Stage } from './activity';

/** 손에 들 수 있는 물건. 상대 화면으로 번호를 보내므로 순서를 바꾸지 않는다. */
export const itemNames = ['none', 'marshmallow', 'bun', 'skewer', 'bowl', 'hay', 'grape', 'reel', 'cup', 'glass', 'popcorn', 'strawberry', 'tangerine', 'flower', 'candle', 'egg', 'book', 'camera', 'fork', 'lantern', 'cone', 'fish'] as const;
export type ItemName = (typeof itemNames)[number];
export const itemCode = (name: ItemName): number => itemNames.indexOf(name);

/** 기울지 않게 똑바로 드는 물건 */
const upright = new Set<ItemName>(['bowl', 'reel', 'cup', 'glass', 'popcorn', 'candle', 'lantern', 'cone', 'flower']);

/** 막대를 수평에서 들어 올리는 각도 */
const STICK_LIFT = 0.2;

const plain = (color: string, roughness = 0.5, metalness = 0): MeshStandardMaterial => tune(new MeshStandardMaterial({ color, roughness, metalness }), undefined, 'plain');

/** 간단한 모양으로 만드는 작은 물건. 손목(원점) 아래로 매달린다. */
function shape(name: ItemName): Group | null {
  const group = new Group();
  const add = (geometry: BufferGeometry, material: MeshStandardMaterial, x = 0, y = 0, z = 0): Mesh => {
    const mesh = new Mesh(geometry, material);
    mesh.position.set(x, y - 0.09, z + 0.05);
    mesh.castShadow = true;
    group.add(mesh);
    return mesh;
  };
  switch (name) {
    case 'cup':
      add(new CylinderGeometry(0.052, 0.042, 0.095, 16), plain('#f3ece0', 0.3));
      add(new CylinderGeometry(0.046, 0.046, 0.004, 16), plain('#8a5a36', 0.2), 0, 0.044);
      add(new TorusGeometry(0.028, 0.008, 6, 12), plain('#f3ece0', 0.3), 0.058);
      break;
    case 'glass':
      add(new CylinderGeometry(0.05, 0.022, 0.09, 16), plain('#f2b98f', 0.08), 0, 0.03);
      add(new CylinderGeometry(0.007, 0.007, 0.08, 8), plain('#e9eef2', 0.1), 0, -0.05);
      add(new CylinderGeometry(0.036, 0.036, 0.006, 16), plain('#e9eef2', 0.1), 0, -0.09);
      break;
    case 'popcorn':
      add(new CylinderGeometry(0.075, 0.055, 0.15, 14), plain('#d8493c', 0.7));
      for (let i = 0; i < 12; i++) add(new SphereGeometry(0.024, 6, 5), plain('#fbeec4', 0.9), Math.cos(i * 2.4) * 0.045 * Math.sqrt(i / 6), 0.08 + (i % 3) * 0.012, Math.sin(i * 2.4) * 0.045 * Math.sqrt(i / 6));
      break;
    case 'strawberry':
      add(new ConeGeometry(0.036, 0.075, 12), plain('#d8303a', 0.35)).rotation.x = Math.PI;
      add(new ConeGeometry(0.034, 0.02, 6), plain('#5f9a4a', 0.7), 0, 0.045);
      break;
    case 'tangerine':
      add(new SphereGeometry(0.045, 14, 10), plain('#f08c28', 0.5)).scale.y = 0.85;
      add(new ConeGeometry(0.014, 0.01, 6), plain('#5f9a4a', 0.7), 0, 0.04);
      break;
    case 'flower':
      add(new CylinderGeometry(0.006, 0.006, 0.24, 6), plain('#5c8a4c', 0.8), 0, 0.02);
      for (let i = 0; i < 5; i++) add(new SphereGeometry(0.026, 8, 6), plain('#f2a5b4', 0.6), Math.cos(i * 1.257) * 0.03, 0.15, Math.sin(i * 1.257) * 0.03).scale.y = 0.5;
      add(new SphereGeometry(0.016, 8, 6), plain('#f4c84e', 0.6), 0, 0.158);
      break;
    case 'candle':
      add(new CylinderGeometry(0.026, 0.026, 0.12, 12), plain('#fbf3df', 0.5));
      add(new SphereGeometry(0.014, 8, 6), glowing('#ffb648'), 0, 0.082).scale.y = 1.7;
      break;
    case 'egg':
      add(new SphereGeometry(0.036, 14, 10), plain('#b98a5e', 0.6)).scale.y = 1.25;
      break;
    case 'book':
      add(new BoxGeometry(0.13, 0.18, 0.03), plain('#4c6a80', 0.8));
      add(new BoxGeometry(0.122, 0.172, 0.022), plain('#fbf4e2', 0.9), 0.006);
      break;
    case 'camera':
      add(new BoxGeometry(0.14, 0.085, 0.045), plain('#2d2b2c', 0.7));
      add(new BoxGeometry(0.142, 0.028, 0.047), plain('#cfd3d6', 0.3, 0.7), 0, 0.045);
      add(new CylinderGeometry(0.03, 0.032, 0.045, 16), plain('#17181b', 0.2), 0, -0.005, 0.04).rotation.x = Math.PI / 2;
      break;
    case 'fork':
      add(new BoxGeometry(0.012, 0.17, 0.005), plain('#d5d9dd', 0.25, 0.8));
      for (const x of [-0.011, 0, 0.011]) add(new BoxGeometry(0.005, 0.045, 0.005), plain('#d5d9dd', 0.25, 0.8), x, 0.1);
      break;
    case 'lantern':
      add(new CylinderGeometry(0.004, 0.004, 0.18, 6), plain('#5a3b24', 0.8), 0, 0.03);
      add(new SphereGeometry(0.085, 14, 10), glowing('#ff9a62'), 0, -0.14).scale.y = 1.15;
      break;
    case 'cone':
      add(new ConeGeometry(0.036, 0.11, 12), plain('#d9a564', 0.8)).rotation.x = Math.PI;
      add(new SphereGeometry(0.042, 12, 10), plain('#f7c9cf', 0.6), 0, 0.075);
      break;
    case 'fish':
      add(new SphereGeometry(0.035, 12, 8), plain('#9fb4c4', 0.3, 0.4)).scale.set(0.6, 0.9, 2.2);
      add(new ConeGeometry(0.035, 0.05, 4), plain('#8aa0b2', 0.35, 0.4), 0, 0, -0.09).rotation.x = Math.PI / 2;
      break;
    default:
      return null;
  }
  return group;
}

const glowing = (color: string): MeshStandardMaterial => tune(new MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 1.6, roughness: 0.8 }), undefined, 'plain');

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
    const simple = shape(name);
    if (simple) return simple;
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
    else if (upright.has(name)) avatar.pointForward(this.shown, Math.PI / 2);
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
