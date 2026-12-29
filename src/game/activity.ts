import type { Vector3 } from 'three';
import type { Engine } from '../core/engine';
import type { Sound } from '../core/sound';
import type { Together, WorldEvent, WorldState } from '../net/messages';
import type { Sync } from '../net/sync';
import type { Avatar, ClipName } from '../player/avatar';
import type { Buddy, Companion } from '../player/buddy';
import type { CameraRig, Shot } from '../player/camera-rig';
import type { Input } from '../player/input';
import type { Motion } from '../player/motion';
import type { IconName } from '../ui/dom';
import type { World } from '../world/world';

/** 가까이 있는 대상 옆에 띄우는 행동 버튼 */
export interface Prompt {
  label: string;
  at: Vector3;
  distance: number;
  act: () => void;
  /** true이면 화면 아래쪽의 정해진 자리에 띄운다. */
  fixed?: boolean;
  /** 같은 대상으로 할 수 있는 다른 행동. 버튼 옆에 작게 보인다. */
  other?: { label: string; act: () => void };
}

/** 하고 있는 일을 그만두는 행동. 화면 아래의 보조 버튼에 항상 보인다. */
export type Quit = Pick<Prompt, 'label' | 'act'>;

/** 하고 있는 일에서 쓰는 둥근 버튼 */
export interface Tool {
  icon: IconName;
  label: string;
  on?: boolean;
  act: () => void;
}

/** 놀거리들이 함께 쓰는 게임 기능 */
export interface Stage {
  readonly engine: Engine;
  readonly world: World;
  readonly sound: Sound;
  readonly motion: Motion;
  readonly rig: CameraRig;
  readonly input: Input;
  readonly sync: Sync;
  readonly me: Avatar;
  /** 함께 있는 상대. 접속한 사람이 없으면 따라다니는 캐릭터이다. */
  readonly partner: Buddy | null;
  readonly partnerName: string;
  say(text: string): void;
  /** 화면 가운데에 크게 띄운다. */
  announce(text: string, small?: string): void;
  /** 걷기 대신 유지하고 있는 동작 */
  readonly held: ClipName | null;
  /** 걷기 대신 정해진 동작을 유지한다. null이면 다시 걷는다. */
  hold(clip: ClipName | null): void;
  /** 상대의 요청을 보여 주고 답을 받는다. */
  ask(text: string, yes: string, no: string, answer: (accepted: boolean) => void): void;
  /** 상대의 옆자리로 가서 함께 포즈를 취한다. */
  join(pose: Together): void;
  /** 상대를 옆자리로 부른다. */
  invite(pose: Together): void;
  /** 상대의 손에 든 물건을 바꾸거나 자리에 앉힐 수 있는, 따라다니는 캐릭터. 접속한 사람이 있으면 null이다. */
  readonly companion: Companion | null;
  /** 지금의 시각(분) */
  readonly minutes: number;
  /** 시각을 맞춘다. rate는 1초에 흐르는 분이다. */
  setClock(minutes: number, rate?: number): void;
  /** 하던 일을 멈추고 두 손을 비운다. 앉기처럼 새로운 일을 시작할 때 부른다. */
  dropEverything(): void;
  /** 화면 전체를 쓰는 창을 연다. 이미 다른 화면이 열려 있으면 build를 부르지 않고 false를 돌려준다. */
  open(build: (close: () => void) => HTMLElement): boolean;
  /** 데이트 수첩에 도장을 찍는다. */
  stamp(name: string): void;
}

export interface Activity {
  prompts(player: Vector3): Prompt[];
  /** 하고 있는 일을 그만두는 행동. 하고 있지 않으면 null이다. */
  quit?(): Quit | null;
  tools?(): Tool[];
  /** 하던 일을 바로 멈춘다. 다른 일을 시작하거나 걸어 나갈 때 불린다. */
  stop?(): void;
  /** 손에 든 물건의 번호. 상대 화면에도 같은 물건이 보인다. */
  readonly item?: number;
  /** 탈것 번호 * 2 + 자리. 타고 있지 않으면 0이다. */
  readonly ride?: number;
  /** 탈것에서 하는 동작. 없으면 탈것마다 정해진 동작을 한다. */
  readonly stance?: ClipName;
  /** true이면 조이스틱을 놀거리에서 쓴다. 밀어도 걸어 나가지 않는다. */
  readonly steering?: boolean;
  /** 놀거리가 정한 구도. 이동과 버튼은 그대로 쓸 수 있다. */
  readonly view?: Shot | null;
  /** 반짝임을 띄울 자리 */
  readonly spots?: Vector3[];
  /** 데이트 수첩의 이름과 그 자리. 안내 지도에 번호로 표시한다. */
  readonly named?: ReadonlyMap<string, Vector3>;
  /** 카메라가 따라갈 곳. 없으면 내 캐릭터를 따라간다. */
  readonly focus?: Vector3 | null;
  /** 상대가 들어오거나 나갔을 때 불린다. */
  onPartner?(): void;
  update(dt: number, time: number): void;
  onEvent?(event: WorldEvent): void;
  onWorld?(world: WorldState, instant: boolean): void;
}

export const flatDistance = (a: { x: number; z: number }, b: { x: number; z: number }): number => Math.hypot(a.x - b.x, a.z - b.z);
