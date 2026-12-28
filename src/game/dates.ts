import type { PlaceName } from '../world/places';

/** 월드에서 해 볼 수 있는 데이트. 도장 이름(id)은 저장되므로 바꾸지 않는다. */
export interface DatePlan {
  id: string;
  title: string;
  place: PlaceName;
  how: string;
}

export const placeNames: Record<PlaceName, string> = {
  start: '해변 주차장',
  beach: '해돋이 해변',
  lighthouse: '등대 곶',
  observatory: '별 언덕',
  pond: '얼음 못',
  camp: '숲속 노천탕',
  village: '한옥 마을',
  belfry: '종각',
  harbor: '항구 시장',
  balloon: '바람 언덕',
  plaza: '세계의 새해 광장',
};

export const dates: DatePlan[] = [
  { id: 'sunrise', title: '새해 첫 해돋이 보기', place: 'beach', how: '해변 벤치에 나란히 앉아서 해가 뜨기를 기다려요.' },
  { id: 'drive', title: '해안 도로 드라이브', place: 'start', how: '차에 타고 섬을 한 바퀴 달려요. 알아서 달리게 두고 경치만 봐도 좋아요.' },
  { id: 'hands', title: '손잡고 걷기', place: 'beach', how: '상대 가까이에서 손잡기를 눌러요.' },
  { id: 'hanok', title: '한옥 툇마루에서 쉬기', place: 'village', how: '한옥 카페의 툇마루에 걸터앉아요.' },
  { id: 'onsen', title: '노천탕에 발 담그기', place: 'camp', how: '숲속 노천탕의 나무 자리에 앉아요.' },
  { id: 'ice', title: '얼음 성 구경하기', place: 'plaza', how: '얼음 성 앞의 얼음 의자에 앉아요. 밤에 불이 켜져요.' },
  { id: 'photo', title: '둘이 사진 찍기', place: 'beach', how: '메뉴의 사진 찍기에서 하트를 함께 만들어요.' },
  { id: 'letter', title: '느린 우체통에 편지 넣기', place: 'lighthouse', how: '등대 앞 빨간 우체통에 편지를 넣어요.' },
];

/** 조사한 데이트 요소의 갈래마다 월드에서 해 볼 수 있는 것 */
export const tasteOf: Record<string, string> = {
  해맞이: 'sunrise',
  해넘이: 'sunrise',
  탈것: 'drive',
  '달리기와 걷기': 'hands',
  '궁, 한옥, 옛 마을': 'hanok',
  '온천과 스파': 'onsen',
  '해외 눈과 얼음': 'ice',
  '기록과 편지': 'photo',
};
