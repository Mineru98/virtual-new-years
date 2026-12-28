import type { AreaId } from './catalog';

export type Vehicle = 'plane' | 'ship';

/** 출발 안내판에 적는 것 */
export interface LandInfo {
  by: readonly Vehicle[];
  hours: string;
  note: string;
}

export const lands: Partial<Record<AreaId, LandInfo>> = {
  snow: { by: ['plane'], hours: '2시간 50분', note: '눈조각 축제와 촛불 운하, 유빙을 가르는 배' },
  japan: { by: ['plane', 'ship'], hours: '1시간 50분', note: '오층탑과 빛의 문, 등불 켜진 돌다리' },
  taiwan: { by: ['plane', 'ship'], hours: '2시간 40분', note: '여덟 단 탑의 불꽃과 하늘로 띄우는 등' },
  hongkong: { by: ['plane', 'ship'], hours: '3시간 50분', note: '항구의 불꽃과 꽃시장, 파스텔 저택' },
  china: { by: ['plane', 'ship'], hours: '2시간 30분', note: '얼음 성의 미끄럼틀과 강변의 옛 은행 거리' },
  vietnam: { by: ['plane', 'ship'], hours: '4시간 50분', note: '꽃배와 비단 등, 노을에 닿는 다리' },
  thailand: { by: ['plane'], hours: '5시간 50분', note: '강 건너 새벽 사원과 요리 수업' },
  singapore: { by: ['plane', 'ship'], hours: '6시간 30분', note: '장식차가 달리는 밤과 빛나는 정원' },
  philippines: { by: ['plane', 'ship'], hours: '4시간 20분', note: '누구나 끼는 거리춤과 하얀 해변' },
  kazakh: { by: ['plane'], hours: '6시간 40분', note: '설산을 오르는 리프트와 따뜻한 유르트' },
  vienna: { by: ['plane'], hours: '12시간 20분', note: '무도회의 밤과 카페하우스' },
  prague: { by: ['plane'], hours: '12시간 50분', note: '돌다리의 새벽과 겨울 시장' },
  venice: { by: ['plane'], hours: '13시간 30분', note: '가면을 쓰고 곤돌라에 오르기' },
  nice: { by: ['plane'], hours: '13시간 50분', note: '꽃을 던지는 카니발과 파란 의자의 바다' },
  quebec: { by: ['plane'], hours: '14시간 10분', note: '얼음 궁전과 강을 건너는 카누' },
  sydney: { by: ['plane'], hours: '10시간 20분', note: '한여름의 항구와 파도타기' },
  pacific: { by: ['plane'], hours: '8시간 10분', note: '새해를 한 번 더 맞는 해변' },
  california: { by: ['plane'], hours: '10시간 40분', note: '용이 지나가는 거리와 언덕의 전차' },
};
