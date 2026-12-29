import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { seeded } from '../../world/noise';
import { crowd, falling, timeline } from '../decor';
import { Shape } from '../plants';
import { show } from '../scape';
import { E, fullMoon, N, stroll, trace, W, type Outside } from './ground';
import { PIER } from './travel';

export const LANE: [number, number][] = [[-38, 112], [-35, 126], [-30, 140], [-20, 146], [-6, 150]];
export const GROVE: [number, number][] = [[-60, -30], [-66, -16], [-72, 0], [-70, 16], [-62, 32]];
export const TRACK: [number, number][] = [[44, 28], [42, 50], [43, 78], [44, 112]];

/** 함께 걷고 돕는 일: 돌담길, 겨울 숲, 첫 5km, 연탄 나르기, 헌혈, 다리밟기 */
export async function life(out: Outside): Promise<void> {
  const { area, g, zone } = out;
  const { stage } = area;
  const { sound, world } = stage;
  const { prop } = world.materials;
  const { choose, timing, write, quiz } = games(sound);
  const { later, clear } = timeline(area);

  // 돌담길
  const lane = trace(out, LANE, 2);
  zone(-22, 134, 130, () => {
    const wall = new Shape();
    const bloom = new Shape();
    lane.slice(1).forEach(([x1, , z1], i) => {
      const [x0, , z0] = lane[i];
      const turn = Math.atan2(x1 - x0, z1 - z0);
      const long = Math.hypot(x1 - x0, z1 - z0);
      for (const s of [-1, 1]) {
        const x = (x0 + x1) / 2 + Math.cos(turn) * s * 2.3;
        const z = (z0 + z1) / 2 - Math.sin(turn) * s * 2.3;
        const y = g(x, z);
        wall.box([x, y - 0.5, z], [0.5, 1.0, long + 0.14], i % 2 ? '#8f897e' : '#9a9488', 'stone', turn).box([x, y + 0.5, z], [0.44, 0.75, long + 0.14], '#d8c4a4', 'plaster', turn);
        for (let q = 0; q < 3; q++) wall.box([x, y + 0.62 + q * 0.2, z], [0.47, 0.07, long * 0.9], ['#a89c8a', '#b5a894'][q % 2], 'stone', turn);
        wall.box([x, y + 1.25, z], [0.95, 0.12, long + 0.16], '#4b555c', 'shingle', turn).box([x, y + 1.37, z], [0.55, 0.12, long + 0.16], '#434c52', 'shingle', turn).box([x, y + 1.49, z], [0.2, 0.12, long + 0.16], '#59636b', 'shingle', turn);
        area.box(x, z, 0.3, long / 2 + 0.1, turn);
        if (i % 4 === (s > 0 ? 1 : 3)) {
          // 담 너머로 가지를 뻗은 매화
          const bx = x + Math.cos(turn) * s * 1.1;
          const bz = z - Math.sin(turn) * s * 1.1;
          bloom.cone([bx, y - 0.2, bz], 0.13, 0.07, 2.3, 7, () => '#5a4238', 'bark');
          for (let q = 0; q < 70; q++) {
            const a = q * 2.4;
            const r = 0.25 + 1.0 * Math.sqrt(q / 70);
            bloom.ball([bx - Math.cos(turn) * s * 0.5 + Math.cos(a) * r, y + 2.35 + 0.5 * Math.sin(q * 1.7), bz + Math.sin(turn) * s * 0.5 + Math.sin(a) * r], 0.06 + 0.025 * (q % 3), 0.8, () => ['#ffc4d2', '#fff0f3', '#ff86a6'][q % 3], 'none', 3, 5, 0);
          }
        }
      }
    });
    show(area, wall);
    show(area, bloom);
  });
  for (const k of [3, 11, 19]) if (lane[k]) area.lamp(lane[k][0], lane[k][1] + 1.5, lane[k][2], { color: '#ffb878', power: 6, reach: 8 });
  stroll(out, LANE, {
    id: 'wall',
    label: '돌담길 걷기',
    reach: 2.8,
    seconds: 34,
    line: '기와를 얹은 담 너머로 매화 가지가 넘어와 있어요.',
    start: '나란히 걷기',
    views: [
      { until: 0.22, eye: [-1.2, 1.5, 3.4], look: [0, 1.05, 0] },
      { until: 0.48, eye: [0.7, 2.0, -3.8], look: [0, 1.1, 2] },
      { until: 0.74, eye: [1.3, 1.35, 2.7], look: [0, 1.05, 0] },
      { until: 1, eye: [-0.6, 3.4, -4.4], look: [0, 0.9, 1.6] },
    ],
    notes: [
      { when: 0.05, line: '이 길을 함께 걸으면 오래오래 만난대요.' },
      { when: 0.34, line: '발소리가 담에 부딪혀 넷으로 들려요.', sound: 'tick' },
      { when: 0.62, line: '한겨울인데 매화가 벌써 터졌어요.', sound: 'sparkle' },
      { when: 0.86, line: '골목 끝에 다 왔는데, 괜히 걸음이 느려져요.' },
    ],
    tools: [{ icon: 'hand', label: '꽃 가리키기', act: () => {}, clip: 'reach' }],
    finish: '골목 하나가 참 짧네요.',
  });

  // 겨울 숲
  zone(-66, 0, 150, () => {
    const random = seeded(21);
    const birch = new Shape();
    birch.cone([0, 0, 0], 0.11, 0.05, 5.6, 7, (up) => (Math.floor(up * 23) % 5 === 0 ? '#4a4644' : '#f0ece4'), 'bark');
    for (let q = 0; q < 8; q++) birch.box([Math.cos(q * 2.1) * 0.35, 2.7 + q * 0.34, Math.sin(q * 2.1) * 0.35], [0.8, 0.035, 0.035], '#d8d2c8', 'bark', q * 2.1);
    for (let q = 0; q < 14; q++) birch.ball([Math.cos(q * 2.4) * 0.62, 3.0 + q * 0.2, Math.sin(q * 2.4) * 0.62], 0.17, 0.6, () => ['#f2f6fc', '#e4ecf6'][q % 2], 'snow', 4, 6, 0.2);
    const cane = new Shape();
    cane.cone([0, 0, 0], 0.055, 0.035, 6.4, 6, (up) => (Math.floor(up * 40) % 4 === 0 ? '#8fae5a' : '#6f9a48'), 'none');
    for (let q = 0; q < 13; q++) cane.ball([Math.cos(q * 2.4) * 0.45, 3.4 + q * 0.24, Math.sin(q * 2.4) * 0.45], 0.36, 0.34, () => ['#5f8f42', '#78a552', '#4f7f3a'][q % 3], 'grass', 3, 6, 0.3);
    const path = trace(out, GROVE, 2);
    const spots: [number, number, number, number, number][][] = [[], []];
    for (let k = 0; k < 420; k++) {
      const [ax, , az] = path[Math.floor(random() * path.length)];
      const a = random() * N * 2;
      const r = 1.9 + random() * 6.5;
      const x = ax + Math.cos(a) * r;
      const z = az + Math.sin(a) * r;
      if (path.some(([x0, , z0]) => Math.hypot(x0 - x, z0 - z) < 2.35)) continue;
      if ([GROVE[0], GROVE[GROVE.length - 1]].some(([x0, z0]) => Math.hypot(x0 - x, z0 - z) < 4.6)) continue;
      const kind = z < 4 ? 0 : 1;
      const near = spots[kind].some(([x0, , z0]) => Math.hypot(x0 - x, z0 - z) < (kind ? 0.6 : 1.15));
      if (near || spots[kind].length > (kind ? 105 : 70)) continue;
      spots[kind].push([x, g(x, z) - 0.05, z, a, 0.85 + random() * 0.35]);
    }
    area.many(birch.mesh(prop), spots[0]);
    area.many(cane.mesh(prop), spots[1]);
    for (const [x, , z] of [...spots[0], ...spots[1]]) area.post(x, z, 0.14);
  });
  stroll(out, GROVE, {
    id: 'forest',
    label: '겨울 숲길 걷기',
    reach: 2.8,
    seconds: 44,
    line: '하얀 자작나무로 시작해서 초록 대숲으로 끝나는 길이에요.',
    start: '숲으로 들어가기',
    views: [
      { until: 0.2, eye: [1.2, 1.6, 3.2], look: [0, 1.15, 0] },
      { until: 0.42, eye: [-0.5, 1.3, -3.4], look: [0, 2.2, 3] },
      { until: 0.62, eye: [-1.2, 1.4, 2.8], look: [0, 1.1, 0] },
      { until: 0.82, eye: [0.6, 1.2, -3.2], look: [0, 2.4, 3] },
      { until: 1, eye: [1.3, 1.5, 3], look: [0, 1.1, 0] },
    ],
    notes: [
      { when: 0.05, line: '눈 밟는 소리만 뽀득, 뽀득.', sound: 'tick' },
      { when: 0.32, line: '나무들이 꼭 하얀 연필 같아요.' },
      { when: 0.55, line: '여기부터 대숲이에요. 바람이 쏴아, 하고 지나가요.', sound: 'whoosh' },
      { when: 0.82, line: '서로 찍어 준 사진을 바꿔 봐요. 둘 다 웃고 있네요.', sound: 'click' },
    ],
    tools: [{ icon: 'camera', label: '사진 찍어 주기', act: () => sound.click(), item: 'camera', clip: 'reach' }],
    finish: '코끝에 나무 냄새가 남았어요.',
  });

  // 첫 5km
  const [ax, az] = TRACK[0];
  const [bx, bz] = TRACK[TRACK.length - 1];
  zone(43, 70, 170, () => {
    const gate = new Shape();
    for (const [x, z, color] of [[ax, az, '#3f8fd0'], [bx, bz, '#e2574a']] as const) {
      const y = g(x, z);
      for (const s of [-1, 1]) gate.cone([x + s * 2.5, y, z], 0.3, 0.26, 3, 12, () => color, 'fabric');
      gate.box([x, y + 2.75, z], [5.6, 0.75, 0.5], color, 'fabric').box([x, y + 2.95, z + 0.26], [3.4, 0.34, 0.03], '#ffffff', 'none').box([x, y + 2.95, z - 0.26], [3.4, 0.34, 0.03], '#ffffff', 'none');
    }
    for (let k = 0; k < 14; k++) gate.box([bx - 2.1 + (k % 7) * 0.7, g(bx, bz) + 0.02, bz - 0.3 + Math.floor(k / 7) * 0.4], [0.7, 0.02, 0.4], (k + Math.floor(k / 7)) % 2 ? '#ffffff' : '#2a2d36', 'none');
    const by = g(40, 70);
    gate.box([39.4, by, 70], [0.7, 0.75, 2.2], '#f4efe4', 'fabric');
    for (let k = 0; k < 9; k++) gate.cone([39.3 + 0.2 * (k % 3), by + 0.75, 69.2 + 0.2 * k], 0.045, 0.05, 0.12, 8, () => '#bfe4ff', 'none');
    show(area, gate);
    crowd(area, [[39, g(39, 30), 30, E], [47.4, g(47.4, 52), 52, W], [38.6, g(38.6, 72), 72, E], [39, g(39, 92), 92, E], [48, g(48, 108), 108, W], [40, g(40, 110), 110, E], [47.6, g(47.6, 111), 111, W]], { pose: 'cheer', hats: true, bounce: 0.06, beat: 1.7, seed: 12 });
  });
  for (const [x, z] of [[ax, az], [bx, bz]]) for (const s of [-1, 1]) area.post(x + s * 2.5, z, 0.35);
  const confetti = falling(area, 'confetti', 260);
  confetti.level = 0;
  const flakes = area.effects.children[area.effects.children.length - 1];
  stroll(out, TRACK, {
    id: 'run',
    label: '첫 5km 달리기',
    clip: 'run',
    reach: 3.4,
    seconds: 27,
    line: '가슴에 번호표를 달았어요. 둘 다 처음이에요.',
    start: '준비, 출발!',
    views: [
      { until: 0.18, eye: [1.8, 1.4, 4.2], look: [0, 1.0, 0] },
      { until: 0.42, eye: [-3.8, 1.5, 1.2], look: [0, 0.95, 0.4] },
      { until: 0.62, eye: [0.6, 2.2, -4.4], look: [0, 1.0, 4] },
      { until: 0.84, eye: [-1.3, 1.3, 3.2], look: [0, 1.0, 0] },
      { until: 1, eye: [2.6, 1.9, 4.6], look: [0, 1.05, 0] },
    ],
    notes: [
      { when: 0.03, line: '탕! 처음부터 너무 빨리 뛰면 안 돼요.', sound: 'bell' },
      { when: 0.3, line: '숨이 차서 말 대신 엄지를 척.' },
      { when: 0.48, line: '물 마시는 곳이에요. 반은 마시고 반은 흘렸어요.', sound: 'pour' },
      { when: 0.72, line: '저기 결승선이 보여요. 손잡고 들어가요!', sound: 'cheer' },
      { when: 0.96, line: '완주! 우리 정말 해냈어요!', run: () => { sound.applause(); confetti.level = 1; later(7, () => (confetti.level = 0)); } },
    ],
    tools: [{ icon: 'hand', label: '힘내라고 외치기', act: () => {}, clip: 'cheer' }],
    finish: '목걸이 메달보다 옆 사람의 빨간 볼이 더 기억나요.',
  });

  // 연탄 나르기
  const [cx, cz] = [-78.6, 187.4];
  const cy = g(cx, cz);
  const coals = new Shape();
  const brick = (shape: Shape, x: number, y: number, z: number) => {
    shape.cone([x, y, z], 0.13, 0.13, 0.17, 12, () => '#2c2b2e', 'none').disc([x, y + 0.17, z], 0.13, 12, '#3a393d');
    for (let q = 0; q < 6; q++) shape.disc([x + Math.cos(q * 1.05) * 0.075, y + 0.173, z + Math.sin(q * 1.05) * 0.075], 0.02, 6, '#121214');
  };
  const piles = [0, 1, 2].map((row) => {
    const pile = new Shape();
    for (let k = 0; k < 8; k++) for (let j = 0; j < 2; j++) brick(pile, -1.0 + k * 0.28, row * 0.18, j * 0.28);
    const mesh = pile.mesh(prop);
    mesh.visible = false;
    return mesh;
  });
  zone(cx, cz, 90, () => {
    const shed = new Shape();
    shed.box([cx, cy, cz + 1.1], [2.7, 1.7, 0.12], '#c9b08a', 'plaster').box([cx - 1.3, cy, cz + 0.6], [0.12, 1.7, 1.0], '#c9b08a', 'plaster').box([cx + 1.3, cy, cz + 0.6], [0.12, 1.7, 1.0], '#c9b08a', 'plaster').box([cx, cy + 1.7, cz + 0.55], [3.0, 0.1, 1.5], '#5f6f7a', 'metal');
    show(area, shed);
    for (let k = 0; k < 12; k++) brick(coals, cx + 3.1 + (k % 4) * 0.28, cy + Math.floor(k / 8) * 0.18, cz - 1.7 + (Math.floor(k / 4) % 2) * 0.28);
    show(area, coals);
    piles.forEach((mesh) => area.put(mesh, cx, cy, cz + 0.45));
  });
  area.box(cx, cz + 0.7, 1.4, 0.6);
  area.doing({
    id: 'coal',
    label: '연탄 나르기 돕기',
    at: [cx, cy, cz - 1.1],
    reach: 1.9,
    places: [
      { at: [cx + 0.95, cy, cz - 0.7], heading: W },
      { at: [cx - 0.35, cy, cz - 0.7], heading: E },
    ],
    view: { eye: [cx + 1.3, cy + 1.6, cz - 3.3], look: [cx + 0.1, cy + 0.9, cz] },
    line: '언덕집 할머니 댁이에요. 겨울을 날 연탄을 옮겨 드려요.',
    steps: [
      { label: '앞치마와 장갑 하기', line: '토시까지 끼니 제법 일꾼 같아요.', clip: 'reach', wait: 1.6 },
      { label: '한 장씩 건네주기', game: timing({ title: '연탄 나르기', guide: '앞사람이 내밀 때 딱 맞춰 받아요.', button: '받았다!', rounds: 5, pace: 1.1 }), line: (result) => `${result.split('/')[0]}번 척척 받았어요. 손발이 이렇게 잘 맞았나요?`, clip: 'reach', sound: 'thud', wait: 2, run: () => { piles[0].visible = true; later(1, () => (piles[1].visible = true)); } },
      { label: '가지런히 쌓기', line: '마지막 한 장까지 착착. 콧등에 까만 줄이 생겼어요.', clip: 'push', sound: 'thud', wait: 2, run: () => (piles[2].visible = true) },
      { label: '할머니가 주신 식혜 마시기', line: '“둘이 참 예쁘다.” 그 말에 피로가 다 풀렸어요.', item: 'cup', clip: 'reach', hearts: true, wait: 2.4 },
    ],
    finish: '올겨울이 조금 더 따뜻해졌어요.',
    reset: () => {
      piles.forEach((mesh) => (mesh.visible = false));
      clear();
    },
  });

  // 헌혈 버스. 옆이 열려 있어서 안이 보인다.
  const [hx, hz] = [-20, 22];
  const hy = g(hx, hz);
  zone(hx, hz, 130, () => {
    const bus = new Shape();
    bus.box([hx, hy + 0.35, hz], [6.4, 0.14, 2.5], '#cfd4da', 'metal').box([hx, hy + 0.49, hz - 1.2], [6.4, 1.95, 0.1], '#ffffff', 'metal').box([hx - 3.15, hy + 0.49, hz], [0.1, 1.95, 2.5], '#ffffff', 'metal').box([hx + 3.15, hy + 0.49, hz], [0.1, 1.95, 2.5], '#ffffff', 'metal').box([hx, hy + 2.44, hz], [6.5, 0.16, 2.6], '#f4f6f8', 'metal');
    bus.box([hx, hy + 2.02, hz + 1.26], [6.4, 0.42, 0.06], '#e8505a', 'metal').box([hx, hy + 0.3, hz + 1.24], [6.4, 0.2, 0.06], '#e8505a', 'metal');
    for (const s of [-1, 1]) {
      for (const z of [-0.95, 0.95]) bus.ball([hx + s * 2.2, hy + 0.34, hz + z], 0.36, 1, () => '#2a2d36', 'none', 6, 12, 0);
      // 나란한 의자
      bus.box([hx + s * 0.75, hy + 0.5, hz - 0.35], [0.7, 0.42, 0.75], '#8fc0d8', 'fabric').box([hx + s * 0.75, hy + 0.5, hz - 0.8], [0.7, 1.15, 0.22], '#8fc0d8', 'fabric').box([hx + s * 1.22, hy + 0.5, hz - 0.3], [0.16, 0.66, 0.6], '#dfe6ee', 'none');
      bus.box([hx + s * 2.2, hy + 1.3, hz - 1.13], [1.1, 0.7, 0.04], '#bfe0f2', 'none');
    }
    // 물방울 표시
    bus.ball([hx, hy + 2.18, hz + 1.3], 0.1, 1, () => '#ffffff', 'none', 6, 12, 0).cone([hx, hy + 2.21, hz + 1.3], 0.094, 0.004, 0.19, 12, () => '#ffffff', 'none');
    for (let k = 0; k < 3; k++) bus.box([hx + 2.4, hy + 0.02, hz + 1.5 + k * 0.28], [1.1, 0.36 - k * 0.12, 0.3], '#9aa4ae', 'metal');
    show(area, bus);
  });
  area.box(hx, hz - 1.2, 3.2, 0.12);
  for (const s of [-1, 1]) area.box(hx + s * 3.15, hz, 0.12, 1.25);
  area.box(hx, hz - 0.45, 1.4, 0.55);
  area.deck(hx, hz, 3.1, 1.2, hy + 0.49);
  area.lamp(hx, hy + 2.1, hz, { color: '#fff2e0', power: 9, reach: 6, always: true });
  area.doing({
    id: 'donate',
    label: '나란히 헌혈하기',
    at: [hx, hy, hz + 2],
    reach: 2.2,
    places: [
      { at: [hx + 0.75, hy + 0.94, hz - 0.3], heading: 0, clip: 'sit' },
      { at: [hx - 0.75, hy + 0.94, hz - 0.3], heading: 0, clip: 'sit' },
    ],
    view: { eye: [hx + 0.9, hy + 1.9, hz + 3.1], look: [hx, hy + 1.35, hz - 0.3] },
    line: '1월은 피가 가장 모자란 달이래요. 나란히 앉았어요.',
    steps: [
      { label: '떨리는 손 잡아 주기', line: '“따끔하고 끝나.” 말한 사람이 더 떨고 있어요.', clip: 'reach', hearts: true, wait: 2 },
      { label: '주먹 쥐었다 펴기', game: timing({ title: '주먹 쥐었다 펴기', guide: '숨을 고르며 천천히 쥐어요.', button: '꾹', rounds: 4, pace: 1.6 }), line: '벌써 끝났대요. 눈 감고 있던 게 아까워요.', sound: 'tick', wait: 1.8 },
      { label: '기념품 고르기', game: choose('무엇을 받을까요?', [{ name: '영화표 두 장', color: '#e8505a' }, { name: '초코 과자', color: '#8a5a3a' }, { name: '손난로', color: '#f0a03c' }]), line: (result) => `${josa(result, '을/를')} 받아 들고 싱글벙글이에요.`, clip: 'reach', sound: 'ornament', wait: 1.6 },
      { label: '주스 마시며 쉬기', line: '십 분은 꼭 앉아 있어야 해요. 좋은 핑계네요.', item: 'cup', clip: 'reach', wait: 2.2 },
    ],
    finish: '팔에 붙인 동그란 밴드가 커플 표시 같아요.',
  });

  // 다리밟기
  const deckY = PIER.y;
  const [px, pz] = [PIER.x + 1.4, PIER.z];
  zone(px, pz, 80, () => {
    const table = new Shape();
    table.box([px + 1.1, deckY, pz], [0.7, 0.36, 1.1], '#6a4434', 'wood');
    for (let k = 0; k < 12; k++) table.ball([px + 1.0 + 0.09 * Math.cos(k * 2.4), deckY + 0.42 + 0.03 * (k % 2), pz - 0.2 + 0.09 * Math.sin(k * 2.4)], 0.045, 0.9, () => ['#a8743c', '#c9a06a', '#7a4a2a'][k % 3], 'none', 5, 7, 0.1);
    table.cone([px + 1.1, deckY + 0.36, pz - 0.2], 0.1, 0.17, 0.05, 14, () => '#e8dcc6', 'none').cone([px + 1.1, deckY + 0.36, pz + 0.28], 0.05, 0.07, 0.08, 10, () => '#8fa7a0', 'none');
    for (const s of [-1, 1]) table.box([px, deckY, pz + s * 0.42], [0.62, 0.07, 0.62], ['#8a4a5a', '#4f7391'][s > 0 ? 1 : 0], 'fabric');
    show(area, table);
  });
  area.box(px + 1.1, pz, 0.4, 0.6);
  const moon = fullMoon(out, px + 210, deckY + 24, pz + 4, 78);
  area.doing({
    id: 'bridge',
    label: '대보름 다리밟기 하기',
    at: [PIER.x - 1.2, deckY, PIER.z],
    reach: 2.2,
    places: [
      { at: [px, deckY + 0.12, pz + 0.42], heading: E, clip: 'sit' },
      { at: [px, deckY + 0.12, pz - 0.42], heading: E, clip: 'sit' },
    ],
    view: { eye: [px + 2.6, deckY + 1.5, pz + 1.7], look: [px - 0.1, deckY + 0.75, pz - 0.1] },
    line: '다리를 건너면 한 해 동안 다리가 안 아프대요. 정자까지 다 건넜어요.',
    steps: [
      { label: '부럼 깨기', game: timing({ title: '부럼 깨기', guide: '어금니에 힘이 들어갈 때 와작!', button: '와작', rounds: 3, pace: 1.3 }), line: '와작! 소리가 클수록 복도 크대요.', sound: 'clack', clip: 'reach', wait: 1.6 },
      { label: '더위 팔기', game: quiz({ title: '더위 팔기', questions: [{ text: '“여보세요?” 하고 부르면?', options: ['“내 더위 사가라!”', '“왜?” 하고 대답하기'] }, { text: '벌써 팔려 버렸다면?', options: ['둘이 반씩 나누기', '다음 사람에게 팔기'] }] }), line: '올여름 더위는 공평하게 반씩이에요.', clip: 'cheer', wait: 1.8 },
      { label: '보름달 기다리기', line: '바다 위로 노란 달이 둥실 떠올랐어요.', sound: 'sparkle', wait: 5, view: { eye: [px - 2.4, deckY + 1.35, pz + 0.05], look: [px + 6, deckY + 2.0, pz] }, run: () => { stage.setClock(19 * 60, 0.6); later(1.6, () => (moon.visible = true)); } },
      { label: '달 보며 약속 하나', game: write('이 다리에서 하는 약속', '달에게 맡기기'), line: (result) => `“${result}” 증인은 저 달이에요.`, hearts: true, clip: 'reach', wait: 2.6 },
    ],
    finish: '돌아가는 길에도 다리를 한 번 더 밟아요.',
    reset: () => {
      moon.visible = false;
      clear();
    },
  });

  area.onUpdate(() => (flakes.visible = confetti.level > 0));
}
