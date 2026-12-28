import type { LayoutName } from '../world/landmarks';
import type { AreaInfo, Build } from './area';

/** 섬에 있는 문. at은 layout에 놓인 건물을 기준으로 한 자리이다. */
export interface Door {
  spot: LayoutName;
  at: readonly [number, number];
}

/** 자리 번호는 상대의 좌표만 보고도 어디에 있는지 알 수 있게 해 주므로, 한번 정하면 바꾸지 않는다. */
const room = (slot: number, name: string, spot: LayoutName, at: readonly [number, number] = [0, 0.9]) => ({ kind: 'room' as const, slot, name, door: { spot, at } });
const land = (slot: number, name: string) => ({ kind: 'land' as const, slot, name });

const list = {
  home: room(0, '우리 집', 'homeA', [-2.3, 2.5]),
  museum: room(1, '새해 미술관', 'museum'),
  hall: room(2, '바다 음악당', 'hall'),
  aquarium: room(3, '달빛 수족관', 'aquarium'),
  hotel: room(4, '해돋이 호텔', 'hotel'),
  studio: room(5, '필름 사진관과 음반 가게', 'studio'),
  cinema: room(6, '작은 영화관', 'cinema'),
  workshop: room(7, '두 사람의 공방', 'workshop'),
  arcade: room(8, '별난 놀이관', 'arcade'),
  tower: room(9, '새해 전망대', 'tower'),
  sauna: room(10, '숲속 찜질방', 'sauna'),
  greenhouse: room(11, '유리 온실', 'greenhouse'),
  eatery: room(12, '항구 밥집', 'eatery'),
  temple: room(13, '산속 작은 절', 'temple'),
  dome: room(14, '별 언덕 천문대', 'dome', [0, 5.2]),
  bookcafe: room(15, '한옥 서점 카페', 'cafe', [0, 3.9]),
  snow: land(20, '일본 눈의 나라'),
  japan: land(21, '일본 옛 도시'),
  taiwan: land(22, '대만'),
  hongkong: land(23, '홍콩과 마카오'),
  china: land(24, '중국 하얼빈과 상하이'),
  vietnam: land(25, '베트남'),
  thailand: land(26, '태국'),
  singapore: land(27, '싱가포르와 페낭'),
  philippines: land(28, '필리핀'),
  kazakh: land(29, '카자흐스탄 알마티'),
  vienna: land(30, '오스트리아 빈'),
  prague: land(31, '체코 프라하'),
  venice: land(32, '이탈리아 베네치아'),
  nice: land(33, '프랑스 니스'),
  quebec: land(34, '캐나다 퀘벡'),
  sydney: land(35, '호주 시드니'),
  pacific: land(36, '하와이와 괌'),
  california: land(37, '샌프란시스코'),
  cabin: { kind: 'ride' as const, slot: 38, name: '비행기 안' },
  deck: { kind: 'ride' as const, slot: 39, name: '여객선 갑판' },
};

export type AreaId = keyof typeof list;

export const areaIds = Object.keys(list) as AreaId[];

export const areas = list as Record<AreaId, Omit<AreaInfo, 'id'> & { door?: Door }>;

/** 방과 나라의 코드는 처음 갈 때 내려받는다. */
const builders = import.meta.glob<{ default: Build }>(['./rooms/*.ts', './lands/*.ts', './rides/*.ts']);

const path = (id: AreaId): string => `./${areas[id].kind}s/${id}.ts`;

/** 만들어져 있어서 갈 수 있는 곳인지 확인한다. */
export const isOpen = (id: AreaId): boolean => path(id) in builders;

export const loadBuild = async (id: AreaId): Promise<Build> => (await builders[path(id)]()).default;

export const areaAt = (slot: number): AreaId | null => areaIds.find((id) => areas[id].slot === slot) ?? null;

export const isAreaId = (name: string): name is AreaId => name in list;
