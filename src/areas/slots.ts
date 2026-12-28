/** 방과 다른 나라는 섬에서 멀리 떨어진 자리에 하나씩 놓는다. 좌표만 보면 어디에 있는지 알 수 있다. */
const FIRST = 2000;
const STEP = 400;
const COLUMNS = 6;
const EDGE = 1500;

/** 자리의 가운데 좌표 */
export const originOf = (slot: number): { x: number; z: number } => ({ x: FIRST + (slot % COLUMNS) * STEP, z: (Math.floor(slot / COLUMNS) - 3) * STEP });

/** 그 좌표가 속한 자리의 번호. 섬이면 -1이다. */
export const slotAt = (x: number, z: number): number => (x < EDGE ? -1 : Math.round((x - FIRST) / STEP) + COLUMNS * (Math.round(z / STEP) + 3));
