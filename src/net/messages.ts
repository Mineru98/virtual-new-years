export type Who = 'a' | 'b';

export type Profile = { name: string; who: Who; away: boolean };

export type Vec3 = [number, number, number];

/** 소원나무의 매듭 자리별로 [소원, 색 번호]를 저장한다. */
export type Wishes = Record<string, [string, number]>;

/** minutes는 맞춘 순간의 시각(분), rate는 1초에 흐르는 분, at은 맞춘 때의 Date.now() */
export type ClockState = { minutes: number; rate: number; at: number };

export type WorldState = {
  clock: ClockState;
  /** 세워 둔 자동차의 [x, z, 방향] */
  car: Vec3;
  /** 둘이 함께 해 본 데이트의 이름 */
  stamps: string[];
  /** 등대의 불을 켰는지 여부 */
  beacon: boolean;
  /** 둘이 따라가고 있는 데이트 코스. 예전에 저장한 방에는 없다. */
  course?: { no: number; did: number[] } | null;
};

/** at은 보낸 시각이며, 편지를 구별하는 번호로도 쓴다. */
export type Letter = { text: string; at: number };

/** 무엇을 타고 있는지. 자리는 0이 운전석 또는 왼쪽이다. */
export const rideNames = ['none', 'car', 'wheel', 'balloon', 'trip', 'train', 'cable', 'carousel', 'boat', 'sled', 'other'] as const;
export type RideName = (typeof rideNames)[number];

/** [x, z, 방향, 동작 번호, 손에 든 물건 번호, 탈것 번호 * 2 + 자리] */
export type PoseData = [number, number, number, number, number, number];

/** [x, z, 방향, 속력, 앞바퀴 각도, 기어] */
export type CarData = [number, number, number, number, number, number];

/** 사진을 함께 찍도록 알려 주는 옆자리와 포즈 */
export type Together = { at: Vec3; heading: number; clip: string };

export type WorldEvent =
  | { type: 'snowball'; from: Vec3; velocity: Vec3 }
  | { type: 'splat'; at: Vec3; hit: boolean }
  | { type: 'bell' }
  | { type: 'lantern'; at: Vec3; wish: string }
  | { type: 'hands'; step: 'ask' | 'accept' | 'decline' | 'release' | 'lead' }
  | { type: 'pose'; clip: string }
  | ({ type: 'together' } & Together)
  | { type: 'treat' }
  /** place가 'area:이름'이면 그 방에 들어갔다는 뜻이고, 'island'이면 밖으로 나왔다는 뜻이다. */
  | { type: 'travel'; place: string; hand?: boolean }
  | { type: 'horn' }
  /** 뛰어오른다. car이면 함께 탄 차가, hand이면 손을 잡은 두 사람이 함께 뛴다. */
  | { type: 'hop'; car?: true; hand?: true }
  | { type: 'ride'; name: RideName; step: 'go' | 'stop'; at: number }
  | { type: 'firework'; at: Vec3; seed: number }
  | { type: 'countdown'; at: number }
  | { type: 'yut'; throw: number; turn: number }
  | { type: 'show'; name: string }
  /** 다른 나라로 떠나는 여행. ask로 함께 가자고 묻고, yes나 go를 받으면 두 화면에서 같은 장면이 시작된다. */
  | { type: 'trip'; step: 'ask' | 'yes' | 'no' | 'go' | 'skip'; to: string; by: 'plane' | 'ship' }
  /** step이 -1이면 자리를 잡았고, -2이면 그만두었다. note는 창에서 고른 결과이다. */
  | { type: 'doing'; id: string; step: number; note?: string };

export type Message =
  /** reply가 없는 인사를 받으면 reply를 붙여 답한다. 한쪽만 잠깐 끊겼다 이어져도 두 쪽이 모두 새로 맞춘다.
   *  id는 열려 있는 창마다 다른 번호이다. rank가 큰 쪽이 의견이 갈릴 때 결정권을 가진다. */
  | { t: 'hello'; id: string; rank: number; profile: Profile; wishes: Wishes; letters: Letter[]; version: number; world: WorldState; reply?: true }
  | { t: 'profile'; profile: Profile }
  | { t: 'pose'; d: PoseData }
  | { t: 'car'; d: CarData }
  | { t: 'wish'; id: string; value: [string, number] | null }
  | { t: 'letter'; letter: Letter }
  | { t: 'world'; version: number; world: WorldState }
  | { t: 'event'; event: WorldEvent };

export type LinkStatus =
  /** 상대를 기다리는 중 */
  | 'searching'
  | 'connected'
  /** 이미 두 명이 들어와 있음 */
  | 'full'
  /** 상대를 찾았지만 통신망이 직접 연결을 막음 */
  | 'blocked'
  /** 신호 서버에 접속하지 못함 */
  | 'offline';
