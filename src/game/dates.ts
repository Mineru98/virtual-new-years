import type { AreaId } from '../areas/catalog';
import type { PlaceName } from '../world/places';
import { areaDates } from './area-dates';

/** 월드에서 해 볼 수 있는 데이트. 도장 이름(id)은 저장되므로 바꾸지 않는다. */
export interface DatePlan {
  id: string;
  title: string;
  /** 섬의 장소이거나, 안으로 들어가는 곳의 이름 */
  place: PlaceName | AreaId;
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
  town: '새해 거리',
  garden: '온실 정원',
  temple: '산속 절',
  airport: '바다 공항',
  plaza: '세계의 새해 광장',
};

const islandDates: DatePlan[] = [
  { id: 'sunrise', title: '새해 첫 해돋이 보기', place: 'beach', how: '해변 벤치에 나란히 앉아서 해돋이 보기를 눌러요.' },
  { id: 'drive', title: '해안 도로 드라이브', place: 'start', how: '차에 타고 섬을 한 바퀴 달려요. 알아서 달리게 두고 경치만 봐도 좋아요.' },
  { id: 'hands', title: '손잡고 걷기', place: 'beach', how: '상대 가까이에서 손잡기를 누르고 바닷가를 걸어요.' },
  { id: 'lantern', title: '소원 등불 띄우기', place: 'beach', how: '바닷가의 반짝이는 자리에서 소원을 적어 띄워요.' },
  { id: 'firework', title: '불꽃놀이', place: 'beach', how: '바닷가에서 불꽃을 쏘아 올려요. 벤치에 앉아서도 쏠 수 있어요.' },
  { id: 'campfire', title: '모닥불에 마시멜로 굽기', place: 'beach', how: '모닥불 앞에 앉아 노릇하게 구운 다음 상대에게 줘요.' },
  { id: 'photo', title: '둘이 사진 찍기', place: 'beach', how: '메뉴의 사진 찍기에서 하트를 함께 만들어요.' },
  { id: 'countdown', title: '새해 카운트다운', place: 'belfry', how: '종각에서 카운트다운을 시작하면 자정에 불꽃이 터져요.' },
  { id: 'bell', title: '제야의 종 치기', place: 'belfry', how: '둘이 당목을 잡고 종을 쳐요. 서른세 번을 채워 보세요.' },
  { id: 'soup', title: '떡국 한 그릇', place: 'village', how: '한옥 마당의 상 앞에 앉아 떡국을 먹어요.' },
  { id: 'yut', title: '윷놀이', place: 'village', how: '마당의 멍석에서 윷을 던져요. 먼저 한 바퀴를 돌면 이겨요.' },
  { id: 'tea', title: '차와 딸기 케이크', place: 'village', how: '마당의 찻상에 마주 앉아요.' },
  { id: 'hanok', title: '한옥 툇마루에서 쉬기', place: 'village', how: '한옥 카페의 툇마루에 걸터앉아요.' },
  { id: 'snack', title: '시장 간식 나눠 먹기', place: 'harbor', how: '항구 시장에서 붕어빵이나 어묵을 먹어요.' },
  { id: 'ferris', title: '바다 보이는 관람차', place: 'harbor', how: '승강장에서 관람차를 타고 꼭대기까지 올라가요.' },
  { id: 'balloon', title: '열기구 타고 섬 한 바퀴', place: 'balloon', how: '바람 언덕에서 열기구를 타요.' },
  { id: 'kite', title: '새해 연날리기', place: 'balloon', how: '바람 언덕에서 연을 띄우고 줄을 풀어 높이 올려요.' },
  { id: 'sheep', title: '양에게 건초 주기', place: 'balloon', how: '2027년은 양의 해예요. 울타리 옆에서 건초를 들고 기다려요.' },
  { id: 'skate', title: '얼음 못에서 스케이트', place: 'pond', how: '얼음 위로 올라가면 스케이트를 타요. 손을 잡고 타면 더 좋아요.' },
  { id: 'snowball', title: '눈싸움', place: 'pond', how: '눈이 쌓인 곳에서 상대를 보고 눈을 던져요.' },
  { id: 'onsen', title: '노천탕에 발 담그기', place: 'camp', how: '숲속 노천탕의 나무 자리에 앉아요.' },
  { id: 'stars', title: '망원경으로 별 보기', place: 'observatory', how: '별 언덕의 망원경으로 달과 목성, 토성을 봐요.' },
  { id: 'beacon', title: '등대에 불 켜기', place: 'lighthouse', how: '등대 앞에서 불을 켜면 밤바다를 비춰요.' },
  { id: 'letter', title: '느린 우체통에 편지 넣기', place: 'lighthouse', how: '등대 앞 빨간 우체통에 편지를 넣어요.' },
  { id: 'fortune', title: '새해 운세 뽑기', place: 'plaza', how: '붉은 문 옆의 나무 틀에서 운세를 뽑아요.' },
  { id: 'wish', title: '소원지 묶기', place: 'plaza', how: '운세 옆에 소원지를 묶어요. 다음에 와도 남아 있어요.' },
  { id: 'grapes', title: '종소리에 맞춰 포도 열두 알', place: 'plaza', how: '스페인에서 새해를 맞는 방법이에요. 종이 울릴 때마다 한 알씩 먹어요.' },
  { id: 'waltz', title: '정자에서 왈츠', place: 'plaza', how: '전구가 켜진 정자 가운데에서 춤을 춰요.' },
  { id: 'lanterns', title: '천등 한꺼번에 띄우기', place: 'plaza', how: '광장 가운데에서 천등 여든 개를 띄워요.' },
  { id: 'ice', title: '얼음 성 구경하기', place: 'plaza', how: '얼음 성 앞의 얼음 의자에 앉아요. 밤에 불이 켜져요.' },
  { id: 'flight', title: '비행기 타고 떠나기', place: 'airport', how: '공항에서 갈 곳을 고르고 둘이 나란히 앉아 날아가요.' },
  { id: 'voyage', title: '배 타고 떠나기', place: 'harbor', how: '항구의 매표소에서 표를 사고 갑판에서 바다를 봐요.' },
  { id: 'blossom', title: '한겨울의 벚꽃', place: 'plaza', how: '광장의 벚나무 아래에 함께 서 있어요.' },
  { id: 'cable', title: '케이블카 타고 별 언덕까지', place: 'balloon', how: '바람 언덕 뒤의 역에서 둘만의 작은 방에 올라타요.' },
  { id: 'train', title: '바다만 보고 달리는 열차', place: 'start', how: '해변 주차장 뒤의 작은 역에서 바다 쪽 자리에 앉아요.' },
  { id: 'railbike', title: '철길 자전거', place: 'garden', how: '선로 옆 빨간 지붕 아래에서 페달을 나눠 밟아요.' },
  { id: 'cruise', title: '유람선으로 섬 바라보기', place: 'beach', how: '바다 위 나무다리 끝의 정자에서 배를 타요.' },
  { id: 'moonboat', title: '달 모양 배 타기', place: 'beach', how: '정자 아래에 매어 둔 초승달 배에 걸터앉아요.' },
  { id: 'bridge', title: '대보름 다리밟기', place: 'beach', how: '나무다리를 건너 정자에서 부럼을 깨고 달을 기다려요.' },
  { id: 'run', title: '첫 5km 함께 달리기', place: 'start', how: '파란 문에서 출발해 손잡고 결승선까지 달려요.' },
  { id: 'drones', title: '바닷가 드론쇼', place: 'beach', how: '모래밭에 앉아 불빛이 그리는 그림을 맞혀요.' },
  { id: 'moonfire', title: '달집에 소원 태우기', place: 'beach', how: '소원지를 묶고 달이 뜨면 불을 놓아요. 강강술래도 돌아요.' },
  { id: 'lights', title: '빛 정원 걷기', place: 'garden', how: '전구로 된 터널과 꽃밭 사이를 손잡고 걸어요.' },
  { id: 'forest', title: '겨울 숲길 걷기', place: 'garden', how: '하얀 자작나무에서 시작해 대숲으로 끝나는 길을 걸어요.' },
  { id: 'wall', title: '돌담길 걷기', place: 'belfry', how: '기와 담 너머로 매화가 핀 골목을 나란히 걸어요.' },
  { id: 'artsnow', title: '정각에 내리는 눈 맞기', place: 'town', how: '새해 거리 가운데에서 정각을 기다려요.' },
  { id: 'donate', title: '나란히 헌혈하기', place: 'town', how: '새해 거리 끝의 하얀 버스에 나란히 앉아요.' },
  { id: 'coal', title: '연탄 나르기', place: 'village', how: '한옥 마을의 할머니 댁에 연탄을 옮겨 드려요.' },
  { id: 'sled', title: '눈썰매 타기', place: 'pond', how: '얼음 못 아래쪽 눈비탈에서 앞뒤로 앉아 내려와요.' },
  { id: 'icefish', title: '얼음낚시', place: 'pond', how: '얼음 구멍에 줄을 내리고 때를 맞춰 당겨요.' },
  { id: 'snowman', title: '눈사람 만들기', place: 'pond', how: '눈덩이를 굴려 올리고 얼굴과 목도리를 꾸며요.' },
  { id: 'chestnut', title: '커다란 화로에 군밤 굽기', place: 'camp', how: '긴 뜰채로 밤을 뒤적여 까서 먹여 줘요.' },
];

/** 월드에서 할 수 있는 데이트 모두 */
export const dates: DatePlan[] = [...islandDates, ...areaDates];

/** 조사한 데이트 요소의 갈래마다 월드에서 해 볼 수 있는 것 */
export const tasteOf: Record<string, string> = {
  해맞이: 'sunrise',
  해넘이: 'ferris',
  '카운트다운과 종': 'bell',
  '불꽃과 드론': 'firework',
  '빛과 미디어아트': 'ice',
  '얼음과 눈 축제': 'ice',
  '스케이트, 썰매, 스키': 'skate',
  설경: 'snowball',
  '온천과 스파': 'onsen',
  전시: 'tea',
  '공연과 클래식': 'waltz',
  '궁, 한옥, 옛 마을': 'hanok',
  '새해 풍속': 'yut',
  '소원과 운세': 'wish',
  '양띠 해': 'sheep',
  '제철 음식': 'soup',
  '딸기, 귤, 디저트': 'tea',
  '함께 만들기': 'kite',
  '기록과 편지': 'letter',
  '달리기와 걷기': 'hands',
  나눔: 'letter',
  '놀이공원과 캐릭터': 'ferris',
  탈것: 'drive',
  밤하늘: 'stars',
  '식물과 동물': 'sheep',
  집에서: 'snack',
  '머무는 여행': 'campfire',
  '해외 카운트다운': 'grapes',
  '해외 음력설': 'lanterns',
  '해외 눈과 얼음': 'ice',
  '해외 전시와 시장': 'fortune',
  '해외 카니발과 무도회': 'waltz',
  '따뜻한 나라': 'blossom',
};
