import type { AreaId } from '../areas/catalog';
import type { Vehicle } from '../areas/lands';

/** 섬이거나, 다른 나라 */
export type Stop = AreaId | 'island';

/** 지금 하고 있는 여행. 비행기 안의 지도 화면에서도 읽는다. */
export const trip: { now: { from: Stop; to: Stop; by: Vehicle } | null; fromName: string; toName: string; progress: number } = { now: null, fromName: '', toName: '', progress: 0 };
