import { Group, type Object3D } from 'three';
import { auldLangSyne } from '../../core/songs';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { smoothstep } from '../../world/noise';
import type { Area } from '../area';
import { bulbs, crowd, firework, gateway, recolor, timeline } from '../decor';
import { bush, roundTree, Shape } from '../plants';
import { Ride } from '../ride';
import { hills, paved, railing, scatter, show, skyline, streetLamps, within, Y } from '../scape';

const N = Math.PI;
const E = Math.PI / 2;
const W = -Math.PI / 2;

/** 한여름의 항구. 조개 지붕의 공연장과 아치 다리, 옆으로는 파도치는 모래밭과 테니스장 */
export default async (area: Area): Promise<void> => {
  const [city, palms] = await Promise.all([area.model('sydney'), area.model('palms')]);
  const node = (name: string) => (city.get(name) ?? palms.get(name)) as Object3D;
  const { stage } = area;
  const { sound } = stage;
  const { prop } = stage.world.materials;
  const { choose, timing, rhythm, mix } = games(sound);
  const { later, clear } = timeline(area);

  area.hour = 15 * 60 + 20;
  area.arrive = [-6, 12, N];
  area.walk = [[-36, 12, -7.5, 30], [12, 42, -15, 30]];
  area.waves = 0.7;
  area.flight = { from: [150, 70, -110], to: [-130, 30, -50], eye: [0, 6, 26] };

  // 왼쪽은 돌로 다진 항구, 오른쪽은 모래밭이다.
  const sandy = (x: number) => smoothstep(11, 15, x);
  area.ground({
    width: 230,
    depth: 200,
    sea: true,
    height: (x, z) => {
      const quay = smoothstep(-8.0, -9.6, z);
      const shore = -11 + 1.6 * Math.sin(x / 9);
      const slope = smoothstep(shore + 8, shore - 7, z);
      const harbour = (Y + hills(x, z, 60, 104, 14) * smoothstep(20, 60, z)) * (1 - quay) - quay * 3;
      const beach = (Y + hills(x, z, 60, 104, 14) * smoothstep(20, 60, z)) * (1 - slope) - slope * 0.7 - smoothstep(shore - 6, shore - 50, z) * 4;
      return harbour + (beach - harbour) * sandy(x);
    },
    paint: (x, z, y) => {
      if (y < -1.1) return { color: '#5f9aa8', layer: 'sand' };
      if (x > 13 && z < 9 + Math.sin(x / 5)) return { color: y < 0.12 ? '#d8c8a4' : '#f3e4c0', layer: 'sand' };
      if (x < 13 && z < 2) return paved(Math.floor((x + 100) / 3) % 2 ? '#c9bfae' : '#d4cbbb', 'concrete');
      return within(x, z, [-34, 40, 13, 16], 0.6) > 0.5 ? paved('#cfc6b4', 'concrete') : { color: (Math.floor((x + 200) / 5) + Math.floor((z + 200) / 5)) % 2 ? '#7fa052' : '#88aa58', layer: 'grass' };
    },
  });
  railing(area, [[-36, -7.6], [-16.5, -7.6]], { color: '#5a6472' });
  railing(area, [[1.5, -7.6], [10.5, -7.6]], { color: '#5a6472' });

  // 물 위의 공연장, 다리, 건너편 도시
  area.place(node('shell-hall'), -40, 0.1, -34, 0.55);
  area.place(node('arch-bridge'), 38, 0, -92, -0.12, 1.35);
  skyline(area, [[-94, -92, 12, 26], [-80, -98, 10, 38], [-66, -104, 12, 30], [-52, -102, 9, 46], [-40, -108, 13, 34], [-26, -110, 9, 24], [-12, -112, 11, 30], [96, -84, 10, 18], [108, -78, 12, 24]], { wall: '#6a7a90', light: '#ffe0a8' });
  const land = new Shape();
  for (const [x, z, r] of [[-66, -108, 46], [-20, -118, 40], [104, -92, 30], [80, -112, 34]]) land.ball([x, -3, z], r, 0.12, () => '#6d8a58', 'grass', 5, 16, 0.1);
  for (const [x, z, k] of [[-14, -40, 0], [16, -58, 1], [46, -50, 2], [66, -70, 3], [-6, -76, 4], [30, -36, 5]]) land.box([x, 0, z], [1.4, 0.7, 4.4], '#f7f3ea', 'none', k).cone([x, 0.7, z], 1.7, 0.05, 6.4, 3, () => ['#ffffff', '#ffd8d0', '#d8ecff'][k % 3], 'fabric');
  show(area, land);

  // 항구의 카운트다운: 돗자리
  const picnic = new Shape();
  for (let i = 0; i < 6; i++) for (let j = 0; j < 5; j++) picnic.box([-9.2 + i * 0.44, Y, -4.9 + j * 0.44], [0.44, 0.025, 0.44], (i + j) % 2 ? '#e2574a' : '#fbf3e2', 'fabric');
  picnic.box([-8.1, Y + 0.02, -4.75], [0.6, 0.3, 0.38], '#b98a5a', 'wood').box([-8.1, Y + 0.32, -4.75], [0.62, 0.05, 0.4], '#a87848', 'wood').cone([-7.6, Y + 0.02, -4.7], 0.06, 0.05, 0.22, 10, () => '#3f7a5a', 'none').cone([-7.6, Y + 0.24, -4.7], 0.05, 0.02, 0.1, 8, () => '#3f7a5a', 'none');
  for (let k = 0; k < 5; k++) picnic.ball([-8.7 + (k % 3) * 0.12, Y + 0.09, -4.7 + Math.floor(k / 3) * 0.12], 0.065, 1, () => ['#e2574a', '#f0b040', '#8ab84a'][k % 3], 'none', 5, 8, 0);
  show(area, picnic);
  let shells = 0;
  const burst = (seconds: number, heavy: boolean) => {
    for (let k = 0; k < seconds * (heavy ? 2.4 : 1.2); k++) later(k / (heavy ? 2.4 : 1.2), () => {
      shells++;
      firework(area, [-16 + ((shells * 17) % 42), 9, -88 + (shells % 3) * 4], 34 + ((shells * 7) % 5) * 5, shells);
    });
  };
  const seaView = { eye: [-7.7, Y + 2.1, -0.3], look: [-5.6, Y + 2.6, -16] } as const;
  area.doing({
    id: 'sydney/harbor',
    label: '돗자리에서 카운트다운 기다리기',
    at: [-8.1, Y, -2.2],
    reach: 2.2,
    places: [
      { at: [-7.7, Y + 0.05, -3.75], heading: N, clip: 'sit' },
      { at: [-8.5, Y + 0.05, -3.75], heading: N, clip: 'sit' },
    ],
    view: { eye: [-6.1, Y + 1.5, -6.6], look: [-8.2, Y + 0.7, -3.7] },
    line: '반팔을 입고 맞는 새해라니. 아침부터 자리를 맡았어요.',
    steps: [
      { label: '도시락 채우기', game: mix('여름 도시락', '세 가지를 골라요.', [{ name: '망고', color: '#f0a83a' }, { name: '새우 샌드위치', color: '#f2b8a0' }, { name: '얼린 포도', color: '#8a5fb0' }, { name: '수박', color: '#e2574a' }, { name: '치즈', color: '#f6e0a0' }], 3, '펼치기'), line: '얼음이 다 녹기 전에 먹어요. 선크림도 한 번 더!', clip: 'reach', item: 'strawberry', wait: 2 },
      { label: '해가 지기를 기다리기', line: '하늘이 보랏빛이 되고 다리에 불이 켜졌어요.', wait: 5, view: seaView, run: () => stage.setClock(23 * 60 + 58, 2) },
      { label: '다 같이 거꾸로 세기', game: timing({ title: '셋, 둘, 하나', guide: '하나를 외치는 순간에 눌러요.', button: '새해다!', rounds: 1, pace: 1.6 }), line: '해피 뉴 이어! 항구 전체가 환해졌어요.', sound: 'cheer', clip: 'cheer', wait: 8, view: seaView, run: () => { stage.setClock(1, 1); burst(9, true); } },
      { label: '집에 전화하기', line: '여기는 벌써 새해라고 두 시간 먼저 자랑했어요.', clip: 'reach', hearts: true, wait: 4, view: { eye: [-6.3, Y + 1.4, -6.3], look: [-8.2, Y + 0.85, -3.7] }, run: () => burst(4, false) },
    ],
    finish: '불꽃 연기 사이로 여름 별이 보여요.',
    reset: () => clear(),
  });

  // 공연장 앞에서 노래하기
  const plinth = new Shape().cone([-20, Y, -4.4], 2.5, 2.4, 0.22, 28, () => '#efe6d6', 'concrete').cone([-20, Y + 0.22, -4.4], 2.2, 2.2, 0.02, 28, () => '#d8b48a', 'wood').disc([-20, Y + 0.22, -4.4], 2.4, 28, '#efe6d6', 'concrete').disc([-20, Y + 0.24, -4.4], 2.2, 28, '#d8b48a', 'wood');
  plinth.cone([-20.8, Y + 0.24, -3.1], 0.1, 0.02, 0.05, 10, () => '#2a2d36', 'metal').cone([-20.8, Y + 0.24, -3.1], 0.015, 0.015, 0.95, 6, () => '#59616e', 'metal').ball([-20.8, Y + 1.24, -3.1], 0.06, 1.2, () => '#2a2d36', 'metal', 5, 8, 0);
  plinth.cone([-19.2, Y + 0.24, -3.1], 0.1, 0.02, 0.05, 10, () => '#2a2d36', 'metal').cone([-19.2, Y + 0.24, -3.1], 0.015, 0.015, 0.95, 6, () => '#59616e', 'metal').ball([-19.2, Y + 1.24, -3.1], 0.06, 1.2, () => '#2a2d36', 'metal', 5, 8, 0);
  show(area, plinth);
  area.deck(-20, -4.4, 2.1, 2.1, Y + 0.24);
  const stageView = { eye: [-18.8, Y + 1.7, 1.2], look: [-20.6, Y + 1.7, -5] } as const;
  area.doing({
    id: 'sydney/stage',
    label: '바다를 등지고 노래하기',
    at: [-20, Y, -2.6],
    reach: 2.2,
    places: [
      { at: [-19.25, Y + 0.24, -3.7], heading: 0 },
      { at: [-20.75, Y + 0.24, -3.7], heading: 0 },
    ],
    view: stageView,
    line: '하얀 지붕이 돛처럼 부풀어 있어요. 노래가 하고 싶어져요.',
    steps: [
      { label: '목 풀기', game: choose('어떤 소리로 풀까요?', [{ name: '아에이오우' }, { name: '도레미파솔' }, { name: '갈매기 흉내' }]), line: (result) => (result === '갈매기 흉내' ? '진짜 갈매기가 대답했어요. 합격이래요.' : '지나가던 사람들이 하나둘 멈춰 섰어요.'), clip: 'cheer', wait: 1.8 },
      { label: '새해 노래 부르기', game: rhythm({ title: '옛 친구의 노래', guide: '내려오는 점에 맞춰 눌러요.', lanes: 3, notes: [[1, 0, 196], [1.6, 1, 262], [2.5, 1, 262], [2.8, 1, 262], [3.4, 2, 330], [4, 2, 294], [4.9, 1, 262], [5.2, 2, 294], [5.8, 2, 330], [6.4, 1, 262], [7.3, 1, 262], [7.6, 2, 330], [8.2, 2, 392], [8.8, 2, 440]] }), line: (result) => `${result.split('/')[0]}음이 딱 맞았어요. 후렴은 다 같이!`, clip: 'cheer', sound: 'cheer', wait: 4, run: () => sound.play(auldLangSyne) },
      { label: '박수에 인사하기', line: '앙코르 요청이 두 번이나 나왔어요. 정말이에요.', clip: 'wave', hearts: true, wait: 3, view: { eye: [-21.8, Y + 1.5, 0.6], look: [-19.8, Y + 1.25, -4.2] }, run: () => sound.applause() },
    ],
    finish: '동전 대신 웃음을 잔뜩 받았어요.',
    reset: () => sound.play(null),
  });

  // 모래밭의 오두막과 파도타기
  area.many(node('beach-hut'), [[16.5, Y, 9.6, N], [29.7, Y, 9.6, N]]);
  area.many(node('beach-hut-b'), [[19.8, Y, 9.6, N], [33, Y, 9.6, N]]);
  area.many(node('beach-hut-c'), [[23.1, Y, 9.6, N], [36.3, Y, 9.6, N]]);
  for (const x of [16.5, 19.8, 23.1, 29.7, 33, 36.3]) area.box(x, 9.8, 1.35, 1.5);
  for (const [i, [x, z, turn]] of ([[17, 0.6, N], [34.6, 1.4, N + 0.2], [39, -1.2, N - 0.2]] as const).entries()) {
    area.place(recolor(node('parasol'), ['#ffffff', '#ffe08a', '#a8dcf0'][i]), x, Y, z, turn);
    area.post(x, z, 0.7);
  }
  area.bench({ id: 'sydney-shade', label: '파라솔 아래 앉기', seats: [[17.62, 0.58], [16.38, 0.58]], y: Y + 0.39, heading: N, distance: 4.6 });
  const swell = new Shape();
  for (let k = 0; k < 26; k++) swell.ball([-13 + k * 1.04, 0.1 + 0.05 * Math.sin(k * 2.3), 0.4 * Math.sin(k * 1.7)], 0.62 + 0.14 * Math.sin(k * 3.1), 0.55, () => '#ffffff', 'snow', 4, 8, 0.2);
  const foam = swell.mesh(prop);
  const breaker = new Group();
  breaker.add(foam);
  area.group.add(breaker);
  const boards = new Group();
  for (const s of [-1, 1]) {
    const board = (s > 0 ? node('surfboard') : recolor(node('surfboard'), '#ffc8b0')).clone();
    const holder = new Group();
    holder.add(board);
    holder.position.x = s * 0.85;
    boards.add(holder);
  }
  const splash = new Shape();
  for (let k = 0; k < 12; k++) splash.ball([(k % 2 ? 0.85 : -0.85) + 0.24 * Math.sin(k * 2), 0.04, -0.9 - (k % 6) * 0.2], 0.08 + 0.015 * (k % 6), 0.7, () => '#ffffff', 'snow', 4, 7, 0.3);
  const spray = splash.mesh(prop);
  boards.add(spray);
  spray.visible = false;
  let surf = 0;
  let surfing = false;
  area.add(
    new Ride(area, {
      id: 'sydney/surf',
      label: '파도타기 배우기',
      at: [25, Y, -4],
      reach: 3,
      exit: { at: [25, Y, -4.5], heading: 0 },
      vehicle: boards,
      path: [[25, 0.02, -22], [25, 0.02, -34], [28, 0.02, -47], [25, 0.05, -52], [21.5, 0.22, -46], [24, 0.24, -38], [27, 0.2, -30], [25, 0.06, -21], [25, -0.02, -15]],
      seconds: 42,
      seats: [
        { at: [0.85, 0.03, 0], heading: 0.9, clip: 'skate' },
        { at: [-0.85, 0.03, 0], heading: 0.9, clip: 'skate' },
      ],
      tilt: false,
      sway: (time) => [0.07 * Math.sin(time * 1.5), 0.05 * Math.sin(time * 1.1)],
      line: '선생님이 모래 위에서 일어서는 법을 세 번 가르쳐 줬어요.',
      start: '바다로 나가기',
      views: [
        { until: 0.16, eye: [3.4, 1.8, 5.2], look: [0, 0.8, 0] },
        { until: 0.4, eye: [-0.6, 2.4, -5.4], look: [0, 0.6, 5] },
        { until: 0.72, eye: [2.8, 1.3, 4.6], look: [-0.1, 0.85, 0] },
        { until: 1, eye: [-3.6, 1.9, 4.8], look: [0, 0.75, 0] },
      ],
      notes: [
        { when: 0.12, line: '물이 시원해요. 발이 닿지 않는 데까지 왔어요.', sound: 'pour' },
        { when: 0.38, line: '저기 큰 게 와요. 기다려요, 기다려요...' },
        { when: 0.47, line: '지금! 일어서요!', sound: 'whoosh' },
        { when: 0.62, line: '섰어요! 우리 지금 바다 위에 서 있어요!', sound: 'cheer' },
        { when: 0.9, line: '모래까지 미끄러져 왔어요.', sound: 'pour' },
      ],
      tools: [{ icon: 'hand', label: '중심 잡기', act: () => {}, clip: 'cheer' }],
      update: (_, t, moving) => {
        surfing = moving;
        surf = t;
        spray.visible = moving && t > 0.45 && t < 0.95;
        spray.scale.setScalar(0.8 + 0.3 * Math.sin(t * 160));
      },
      finish: '코로 바닷물을 조금 마셨지만 최고였어요.',
    }),
  );

  // 테니스장
  const court: [number, number] = [-20, 22];
  area.place(node('tennis-court'), court[0], Y, court[1], 0);
  area.box(court[0], court[1], 12, 4.8);
  crowd(area, [[court[0] + 8.2, Y + 0.04, court[1] - 1, W], [court[0] - 8.2, Y + 0.04, court[1] + 1, E]], { coats: ['#ffffff', '#ffe08a'], bounce: 0.06, beat: 1.8, seed: 2 });
  const seats = new Shape();
  for (let j = 0; j < 3; j++) seats.box([court[0], Y, court[1] - 8.2 - j * 0.9], [13, 0.42 + j * 0.42, 0.9], j % 2 ? '#4f7fae' : '#5f8fc0', 'concrete');
  show(area, seats);
  area.box(court[0], court[1] - 9.1, 6.5, 1.35);
  crowd(area, [-5.4, -4.4, -2.9, 2.6, 3.6, 5.2].map((x, k) => [court[0] + x, Y + 0.84, court[1] - 9.05, 0.1 * (k % 3 - 1)] as const), { pose: 'sit', seed: 11, coats: ['#f4efe4', '#ffe08a', '#a8dcf0', '#f2a08a'] });
  crowd(area, [-5, -3.6, -2.4, 2.4, 3.4, 4.8].map((x) => [court[0] + x, Y + 1.26, court[1] - 9.95, 0] as const), { pose: 'sit', seed: 17, coats: ['#f4efe4', '#8fd0b8', '#ffc8b0', '#d8d2f0'] });
  const ball = new Shape().ball([0, 0, 0], 0.075, 1, () => '#d8f04a', 'fabric', 6, 9, 0).mesh(prop);
  area.group.add(ball);
  let rally = false;
  const stand = { eye: [court[0] + 1.9, Y + 1.7, court[1] - 4.6], look: [court[0] - 0.1, Y + 1.0, court[1] - 8.4] } as const;
  area.doing({
    id: 'sydney/tennis',
    label: '관중석에 앉기',
    at: [court[0], Y, court[1] - 6.3],
    reach: 2.4,
    places: [
      { at: [court[0] - 0.36, Y + 0.42, court[1] - 8.15], heading: 0, clip: 'sit' },
      { at: [court[0] + 0.36, Y + 0.42, court[1] - 8.15], heading: 0, clip: 'sit' },
    ],
    view: stand,
    line: '공이 왼쪽, 오른쪽. 모두의 고개도 왼쪽, 오른쪽.',
    steps: [
      { label: '응원할 선수 고르기', game: choose('누구를 응원할까요?', [{ name: '하얀 옷 선수', color: '#ffffff' }, { name: '노란 옷 선수', color: '#ffe08a' }]), line: (result) => `${josa(result, '을/를')} 골랐어요. 진 쪽이 아이스크림을 사요.`, clip: 'cheer', wait: 1.8, run: () => (rally = true) },
      { label: '공 따라 고개 돌리기', game: timing({ title: '고개 돌리기', guide: '공이 그물을 넘는 순간에 눌러요.', button: '휙', rounds: 5, pace: 0.9 }), line: '스물세 번이나 오갔어요! 목이 뻐근해요.', wait: 3.4, sound: 'tick', view: { eye: [court[0] + 0.2, Y + 2.6, court[1] - 11.6], look: [court[0], Y + 0.4, court[1] + 1], still: true } },
      { label: '숨죽이고 마지막 점수 보기', line: '쉿... 떨어졌어요! 관중석이 들썩여요.', sound: 'cheer', clip: 'cheer', hearts: true, wait: 3, view: stand, run: () => { rally = false; sound.applause(); } },
      { label: '아이스크림 고르기', game: choose('무슨 맛을 먹을까요?', [{ name: '마카다미아', color: '#f0dcb8' }, { name: '패션프루트', color: '#f0b83a' }, { name: '민트', color: '#a8e0cc' }]), line: (result) => `${result} 맛이 손등으로 흘러내려요. 빨리, 빨리!`, item: 'cone', clip: 'reach', wait: 2 },
    ],
    finish: '모자 자국만 빼고 새까맣게 탔어요.',
    reset: () => (rally = false),
  });

  const trees: [number, number, number, number, number][] = [[-33, Y, 8, 0, 1.2], [-27, Y, 6, 1, 1], [-12, Y, 9, 2, 1.1], [3, Y, 7, 3, 1.2], [8, Y, 22, 4, 1.3], [0, Y, 27, 5, 1.1], [-34, Y, 28, 1, 1.3]];
  area.many(roundTree(prop, ['#6f9a4a', '#86ad58', '#5f8a42'], '#8a7058', 7), [...trees, ...scatter(area, 90, [-104, 104, 34, 96], () => false, 6, [0.9, 1.6])]);
  trees.forEach(([x, , z]) => area.post(x, z, 0.6));
  const tall: [number, number, number, number, number][] = [[14, Y, 7, 1, 1], [26.4, Y, 11, 2, 1.1], [40.4, Y, 6, 3, 1]];
  area.many(node('palm-b'), tall);
  tall.forEach(([x, , z]) => area.post(x, z, 0.35));
  area.many(bush(prop, ['#8f7ac0', '#6f9a4a', '#5f8a42']), [[-30, Y, 11.6, 0, 0.5], [-28.8, Y, 11.8, 1, 0.4], [2, Y, 11.4, 1, 0.5], [6, Y, 12, 2, 0.5], [7.1, Y, 12.3, 0, 0.4], [11.6, Y, 4, 3, 0.45]]);
  streetLamps(area, [[-32, -5.6], [-13.6, -5.6], [-1, -5.6], [9, -5.6], [-14, 14], [4, 11.8]], { post: '#3f4a5a', tall: 3.8 });
  bulbs(area, [[[-13.6, 4.2, -5.6], [-1, 4.2, -5.6], 0.7], [[-1, 4.2, -5.6], [9, 4.2, -5.6], 0.6]], { colors: ['#ffd89a', '#ffffff', '#9ad8ff'] });
  crowd(area, [[-12.2, Y, -5.8, N], [-13.2, Y, -5.6, 3], [-4, Y, -5.9, N], [-3, Y, -5.7, 3.4], [2.4, Y, -6.2, N], [4.4, Y, -6, N], [-15.4, Y, 1.6, 3.7], [-24.4, Y, 1.2, 2.6], [-22.4, Y, 5.2, 3], [-17.6, Y, 5.4, 3.3], [30, Y, -5, 2.8], [37, Y, -6, 3.4], [21, Y, -6, 3]], { bounce: 0.03, beat: 1, seed: 25, coats: ['#f4efe4', '#ffe08a', '#a8dcf0', '#f2a08a', '#8fd0b8'] });
  gateway(area, -1.4, 13.2, 2.6, Y);

  area.onUpdate((_, time) => {
    // 파도는 바다에서 밀려와 모래밭에서 스러진다.
    const roll = (time * 0.075) % 1;
    const z = surfing && surf > 0.42 && surf < 0.95 ? boards.position.z - 1.6 : -58 + roll * 44;
    breaker.position.set(25, -0.18 + 0.25 * Math.sin(Math.min(1, roll) * Math.PI), z);
    breaker.scale.set(1, surfing ? 1.2 : 0.4 + Math.sin(roll * Math.PI), 1);
    const t = (time * 0.62) % 2;
    const go = t < 1 ? t : 2 - t;
    ball.visible = true;
    ball.position.set(court[0] - 7.7 + 15.4 * go, Y + 0.85 + 1.5 * Math.sin(go * Math.PI) * (rally ? 1 : 0.8), court[1] + 0.9 * Math.cos(time * 0.62 * Math.PI) - 0.1);
  });
};
