/** 월드 지도. 단위는 m이고 +x가 바다 쪽(동쪽), -z가 북쪽이다. */

export interface Pad {
  x: number;
  z: number;
  /** 평평한 부분의 반지름 */
  r: number;
  /** 바깥으로 이어지는 경사의 폭 */
  soft: number;
  /** 없으면 그 자리의 평균 높이 */
  h?: number;
  /** 0 눈과 풀 그대로, 1 다져진 흙길 */
  bare?: number;
}

/** 활주로의 가운데 선과 양 끝 */
export const RUNWAY = { x: -68, north: -184, south: -48, y: 3 };

export const places = {
  /** 처음 들어오는 모래사장 앞 주차 자리 */
  start: { x: 46, z: 14 },
  beach: { x: 66, z: -6 },
  lighthouse: { x: 138, z: -236 },
  observatory: { x: -222, z: -72 },
  pond: { x: -262, z: 28 },
  camp: { x: -176, z: 44 },
  village: { x: -88, z: 176 },
  belfry: { x: -58, z: 142 },
  harbor: { x: 52, z: 178 },
  balloon: { x: -118, z: 22 },
  /** 새해 거리. 건물마다 안으로 들어갈 수 있다. */
  town: { x: -20, z: 66 },
  garden: { x: -30, z: -14 },
  temple: { x: -130, z: 96 },
  airport: { x: -34, z: -108 },
  /** 세계의 새해 광장 */
  plaza: { x: -124, z: -240 },
} as const;

export type PlaceName = keyof typeof places;

export const pads: Pad[] = [
  { ...places.start, r: 13, soft: 12, bare: 0.75 },
  { ...places.lighthouse, r: 13, soft: 14, bare: 0.6 },
  { ...places.observatory, r: 14, soft: 16, bare: 0.5 },
  { ...places.pond, r: 19, soft: 16 },
  { ...places.camp, r: 19, soft: 14, bare: 0.3 },
  { ...places.village, r: 34, soft: 22, bare: 0.75 },
  { ...places.belfry, r: 15, soft: 14, bare: 0.65 },
  { ...places.harbor, r: 24, soft: 16, h: 2.6, bare: 0.7 },
  { ...places.balloon, r: 20, soft: 20, bare: 0.1 },
  { ...places.town, r: 47, soft: 12, bare: 0.35 },
  { ...places.garden, r: 19, soft: 12, bare: 0.3 },
  { ...places.temple, r: 17, soft: 18, bare: 0.35 },
  { ...places.airport, r: 34, soft: 14, h: 3, bare: 0.2 },
  // 활주로 자리를 평평하게 고른다.
  ...[-176, -156, -136, -116, -96, -76, -56].map((z) => ({ x: RUNWAY.x, z, r: 15, soft: 12, h: 3 })),
  { ...places.plaza, r: 24, soft: 18, bare: 0.45 },
];

/** 키 큰 풀을 베어 둔 자리. [x, z, 반지름] */
export const clearings: [number, number, number][] = [
  [places.balloon.x + 8, places.balloon.z + 14, 8],
  [places.balloon.x + 7, places.balloon.z - 5, 6.5],
  [places.balloon.x - 1, places.balloon.z + 5, 5],
  [places.balloon.x - 14, places.balloon.z + 7.8, 9.5],
  [places.balloon.x - 6, places.balloon.z + 7, 6],
  [places.belfry.x + 9, places.belfry.z - 7, 7],
  [places.belfry.x, places.belfry.z, 12],
  [places.lighthouse.x - 16, places.lighthouse.z + 6, 9],
  [places.camp.x - 3, places.camp.z + 3, 11],
  [places.observatory.x + 3, places.observatory.z + 4, 11],
  [places.town.x, places.town.z - 24, 30],
  [places.town.x, places.town.z + 22, 32],
  [places.garden.x, places.garden.z, 18],
  [places.temple.x, places.temple.z + 2, 14],
  [places.airport.x, places.airport.z, 32],
  ...[-176, -156, -136, -116, -96, -76, -56].map((z): [number, number, number] => [RUNWAY.x, z, 14]),
];

/** 나무와 키 큰 풀을 비워 두는 자리. 섬 곳곳에 더한 놀거리(src/areas/outdoors)가 놓인다. [x, z, 반지름] */
export const spared: [number, number, number][] = [
  // 케이블카의 두 역과 그 사이
  [-124, 2, 8], [-212, -52, 8], [-138, -7, 5], [-150, -14, 5], [-168, -25, 5], [-186, -36, 5], [-198, -43, 5],
  // 해안 선로
  ...Array.from({ length: 38 }, (_, k): [number, number, number] => [12, -152 + k * 8, 5.5]),
  [8, 14, 8], [8, -34, 6],
  // 눈썰매 비탈
  [-300, 36, 7], [-294, 46, 7], [-288, 56, 7], [-282, 66, 7], [-276, 76, 8],
  // 군밤 화로, 달집, 드론쇼 자리, 빛 정원, 헌혈 버스
  [-165, 57, 6], [54, 64, 11], [60, -42, 6], [-16, -46, 17], [-20, 22, 7], [-78.6, 187, 5],
  // 돌담길, 겨울 숲, 달리는 길, 나무다리
  [-38, 112, 6], [-35, 126, 6], [-30, 140, 6], [-20, 146, 6], [-6, 150, 6],
  [-60, -30, 9], [-66, -16, 9], [-72, 0, 9], [-70, 16, 9], [-62, 32, 9],
  ...Array.from({ length: 11 }, (_, k): [number, number, number] => [43, 28 + k * 8.4, 6]),
  [60, 92, 6],
];

/** 섬을 한 바퀴 도는 길 */
export const loopRoad: [number, number][] = [
  [28, 14],
  [26, -40],
  [22, -92],
  [20, -142],
  [6, -186],
  [-34, -212],
  [-92, -212],
  [-146, -196],
  [-184, -160],
  [-200, -112],
  [-202, -62],
  [-218, -14],
  [-226, 34],
  [-190, 92],
  [-146, 122],
  [-104, 132],
  [-52, 172],
  [-14, 186],
  [18, 166],
  [30, 118],
  [32, 66],
];

/** 등대로 갈라지는 길 */
export const capeRoad: [number, number][] = [
  [8, -183],
  [36, -205],
  [68, -221],
  [100, -230],
  [122, -235],
];

/** 바다와 만나는 선의 x */
export function coast(z: number): number {
  return (
    64 +
    20 * Math.sin(z * 0.0105 + 0.5) +
    7 * Math.sin(z * 0.031 + 2) +
    108 * Math.exp(-(((z + 236) / 40) ** 2)) -
    14 * Math.exp(-(((z - 178) / 46) ** 2))
  );
}
