import { Group, type Object3D } from 'three';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { crowd, falling } from '../decor';
import { Shape } from '../plants';
import { Ride } from '../ride';
import { show } from '../scape';
import { E, N, W, type Outside } from './ground';

/** 눈비탈의 꼭대기와 아래 */
export const SLED = { top: [-300, 36], foot: [-277, 76] } as const;

/** 눈과 얼음에서 하는 일: 눈썰매, 얼음낚시, 눈사람, 군밤, 정각마다 내리는 눈 */
export async function winter(out: Outside): Promise<void> {
  const { area, g, on, zone } = out;
  const { stage } = area;
  const { sound, world } = stage;
  const { prop } = world.materials;
  const { choose, timing, mix, trace, claw } = games(sound);
  const boats = await area.model('boats');

  // 눈썰매
  const [tx, tz] = SLED.top;
  const [fx, fz] = SLED.foot;
  const sled = new Group();
  sled.add(boats.get('sled') as Object3D);
  const powder = new Shape();
  for (let k = 0; k < 8; k++) powder.ball([(k % 2 ? 0.34 : -0.34) + 0.06 * Math.sin(k * 3), 0.06, -0.8 - k * 0.2], 0.08 + 0.02 * k, 0.8, () => '#ffffff', 'snow', 4, 7, 0.3);
  const spray = powder.mesh(prop);
  sled.add(spray);
  area.add(
    new Ride(area, {
      id: 'sled',
      label: '눈썰매 끌고 올라가기',
      at: on(fx + 3, fz - 2),
      reach: 3,
      exit: { at: on(fx + 2, fz + 1), heading: 2 },
      vehicle: sled,
      path: Array.from({ length: 24 }, (_, k) => {
        const t = k / 23;
        const x = tx + (fx - tx) * t + 2.2 * Math.sin(t * 9) * Math.sin(t * N);
        const z = tz + (fz - tz) * t - 1.4 * Math.sin(t * 9) * Math.sin(t * N);
        return [x, Math.max(g(x, z), (g(x + 0.5, z) + g(x - 0.5, z)) / 2) + 0.03, z] as const;
      }),
      seconds: 17,
      seats: [
        { at: [0, 0.34, 0.24] },
        { at: [0, 0.34, -0.4] },
      ],
      tilt: true,
      line: '언덕 꼭대기까지 올라왔어요. 앞사람은 줄을 꼭 잡아요.',
      start: '하나, 둘, 셋!',
      views: [
        { until: 0.2, eye: [2.4, 1.6, 3.8], look: [0, 0.8, 0] },
        { until: 0.55, eye: [-0.9, 1.9, -4], look: [0.1, 0.6, 3] },
        { until: 0.85, eye: [1.7, 1.2, 3.6], look: [0, 0.75, 0] },
        { until: 1, eye: [-3, 1.7, 3.8], look: [0, 0.7, 0] },
      ],
      notes: [
        { when: 0.05, line: '으아아아아!', sound: 'whoosh' },
        { when: 0.4, line: '눈이 얼굴로 다 날아와요!', sound: 'whoosh' },
        { when: 0.9, line: '멈췄다! 또 타요, 또!', sound: 'cheer' },
      ],
      tools: [{ icon: 'hand', label: '만세 하기', act: () => {}, clip: 'cheer' }],
      update: (_, t, moving) => {
        spray.visible = moving && t > 0.04;
        spray.scale.setScalar(0.7 + 0.5 * Math.abs(Math.sin(t * 70)));
      },
      finish: '바지에 눈이 한가득. 그래도 한 번 더 탈까요?',
    }, 'sled'),
  );
  zone((tx + fx) / 2, (tz + fz) / 2, 120, () => {
    const poles = new Shape();
    for (let k = 0; k <= 7; k++) for (const s of [-1, 1]) {
      const t = k / 7;
      const x = tx + (fx - tx) * t + s * 4.4;
      const z = tz + (fz - tz) * t - s * 2.5;
      poles.cone([x, g(x, z) - 0.1, z], 0.04, 0.03, 1.5, 6, () => '#d8483f', 'wood').box([x + 0.2, g(x, z) + 1.05, z], [0.42, 0.28, 0.02], s > 0 ? '#ffc93d' : '#3fa8d8', 'fabric');
    }
    show(area, poles);
  });

  // 얼음낚시
  const [px, pz] = [-274, 33];
  const ice = g(px, pz) + 0.07;
  let tug = 0;
  let caught = false;
  const line = new Shape().cone([0, 0, 0], 0.004, 0.004, 0.62, 4, () => '#e8f0f4', 'none').mesh(prop);
  const trout = new Shape().ball([0, 0, 0], 0.09, 0.62, (up) => (up > 0.2 ? '#6f8a94' : '#f0d8c8'), 'none', 6, 10, 0).cone([0.1, -0.02, 0], 0.05, 0.005, 0.12, 5, () => '#7f98a0', 'none').mesh(prop);
  zone(px, pz, 90, () => {
    const set = new Shape();
    for (const s of [-1, 1]) {
      set.cone([px + s * 0.55, ice, pz], 0.2, 0.17, 0.06, 14, () => '#ffffff', 'snow').disc([px + s * 0.55, ice + 0.012, pz], 0.17, 14, '#1f4a5c');
      set.cone([px + s * 0.55, ice, pz + 1.1], 0.24, 0.22, 0.36, 12, () => ['#e2574a', '#3f7fae'][s > 0 ? 1 : 0], 'none').disc([px + s * 0.55, ice + 0.36, pz + 1.1], 0.24, 12, '#f0e4cc', 'fabric');
    }
    set.box([px + 1.5, ice, pz + 0.5], [0.5, 0.3, 0.34], '#8fb8c8', 'none').box([px + 1.5, ice + 0.3, pz + 0.5], [0.52, 0.05, 0.36], '#ffffff', 'none');
    // 바람을 막는 천막
    set.cone([px - 0.2, ice, pz + 5.2], 2.0, 0.08, 2.3, 6, (up) => (up > 0.55 ? '#f0a03c' : '#e2703c'), 'fabric');
    show(area, set);
    area.put(line, px + 0.55, ice + 0.05, pz);
    area.put(trout, px + 0.55, ice + 0.5, pz + 0.02);
  });
  trout.visible = false;
  area.post(px - 0.2, pz + 5.2, 1.8);
  const holes = { eye: [px + 1.7, ice + 1.35, pz - 1.7], look: [px - 0.05, ice + 0.6, pz + 0.7] } as const;
  area.doing({
    id: 'icefish',
    label: '얼음낚시 하기',
    at: [px, ice, pz + 0.6],
    reach: 1.9,
    places: [
      { at: [px + 0.55, ice + 0.4, pz + 1.1], heading: N, clip: 'sit' },
      { at: [px - 0.55, ice + 0.4, pz + 1.1], heading: N, clip: 'sit' },
    ],
    view: holes,
    line: '얼음에 동그란 구멍 두 개. 물속은 까맣고 조용해요.',
    steps: [
      { label: '미끼 고르기', game: choose('어떤 미끼로 할까요?', [{ name: '반짝이는 은빛 미끼', color: '#d8e4ec' }, { name: '통통한 분홍 미끼', color: '#f2a0b4' }, { name: '형광 초록 미끼', color: '#9ae06a' }]), line: (result) => `${josa(result, '을/를')} 달고 퐁당 내렸어요.`, clip: 'reach', sound: 'pour', wait: 1.8 },
      { label: '낚싯줄 까딱이기', game: timing({ title: '고패질', guide: '찌가 쏙 들어가는 순간에 당겨요.', button: '챔질!', rounds: 4, pace: 1.3 }), line: '톡, 톡톡. 줄이 떨려요!', clip: 'pull', sound: 'tick', wait: 2.2, run: () => (tug = 1) },
      { label: '힘껏 끌어올리기', line: '올라왔다! 팔뚝만 해요. 정말이에요, 봤죠?', clip: 'pull', sound: 'cheer', hearts: true, wait: 3, run: () => { caught = true; tug = 0; } },
      { label: '다시 놓아주기', line: '내년에 더 커서 만나자. 물속으로 쏙!', clip: 'reach', sound: 'pour', wait: 1.8, run: () => (caught = false) },
    ],
    finish: '손은 꽁꽁, 마음은 뿌듯해요.',
    reset: () => {
      tug = 0;
      caught = false;
    },
  });

  // 눈사람
  const [sx, sz] = [-240, 11];
  const sy = g(sx, sz);
  const lumps = [0, 1, 2].map((k) => {
    const ball = new Shape();
    if (k < 2) ball.ball([0, [0.52, 1.28][k], 0], [0.6, 0.42][k], 0.94, () => '#f6f9ff', 'snow', 9, 16, 0.03);
    else {
      for (const s of [-1, 1]) ball.ball([s * 0.14, 1.38, 0.38], 0.035, 1, () => '#23262e', 'none', 5, 7, 0).box([s * 0.62, 1.0, 0.05], [0.5, 0.04, 0.04], '#6b4d3a', 'bark', s * 0.4);
      ball.ball([0, 1.29, 0.44], 0.05, 0.9, () => '#f08a3c', 'none', 5, 8, 0).ball([0, 1.02, 0], 0.34, 0.24, () => '#c8302f', 'fabric', 5, 14, 0).box([0.2, 0.68, 0.36], [0.14, 0.4, 0.06], '#c8302f', 'fabric');
      for (let q = 0; q < 3; q++) ball.ball([0, 0.88 - q * 0.17, 0.53 + 0.02 * q], 0.035, 1, () => '#23262e', 'none', 5, 7, 0);
      ball.cone([0, 1.62, 0], 0.34, 0.3, 0.12, 16, () => '#3f5a8a', 'fabric').cone([0, 1.72, 0], 0.3, 0.06, 0.24, 16, () => '#4f6fa8', 'fabric').ball([0, 2.0, 0], 0.08, 1, () => '#ffffff', 'fabric', 5, 8, 0);
    }
    const mesh = ball.mesh(prop);
    mesh.visible = false;
    return mesh;
  });
  zone(sx, sz, 90, () => {
    lumps.forEach((mesh) => area.put(mesh, sx, sy, sz, 0.3));
    const heap = new Shape();
    for (const [x, z, r] of [[-1.7, -0.8, 0.5], [1.9, -1, 0.42], [1.4, 1.6, 0.3]]) heap.ball([sx + x, sy, sz + z], r, 0.5, () => '#f2f6fc', 'snow', 5, 9, 0.1);
    show(area, heap);
  });
  area.post(sx, sz, 0.6);
  const build = { eye: [sx + 1.9, sy + 1.6, sz + 3.2], look: [sx - 0.05, sy + 0.95, sz] } as const;
  area.doing({
    id: 'snowman',
    label: '눈사람 만들기',
    at: [sx, sy, sz + 1.3],
    reach: 1.9,
    places: [
      { at: [sx + 0.95, sy, sz + 0.35], heading: W - 0.3 },
      { at: [sx - 0.95, sy, sz + 0.35], heading: E + 0.3 },
    ],
    view: build,
    line: '아무도 밟지 않은 눈밭이에요. 장갑을 꼭 끼고 시작!',
    steps: [
      { label: '큰 눈덩이 굴리기', game: trace('눈 굴리기', '빙글빙글 굴리며 키워요.', '다 굴렸어요', (t) => [0.5 + Math.cos(t * 12.6) * (0.12 + t * 0.26), 0.5 + Math.sin(t * 12.6) * (0.12 + t * 0.26)], '#cfe2f7'), line: '굴릴수록 무거워져요. 둘이 밀어야 움직여요.', clip: 'push', sound: 'thud', wait: 2, run: () => (lumps[0].visible = true) },
      { label: '머리 올리기', line: '하나, 둘, 읏차! 삐뚤어도 귀여워요.', clip: 'reach', sound: 'thud', wait: 2, run: () => (lumps[1].visible = true) },
      { label: '얼굴과 목도리 꾸미기', game: mix('눈사람 꾸미기', '세 가지를 골라요.', [{ name: '당근 코', color: '#f08a3c' }, { name: '단추 눈', color: '#23262e' }, { name: '빨간 목도리', color: '#c8302f' }, { name: '파란 모자', color: '#3f5a8a' }, { name: '나뭇가지 팔', color: '#6b4d3a' }], 3, '꾸미기'), line: '어쩐지 누구를 닮았어요. 말은 안 할게요.', clip: 'reach', sound: 'sparkle', wait: 2.4, run: () => (lumps[2].visible = true) },
      { label: '셋이서 사진 찍기', line: '찰칵! 우리 식구가 셋이 됐어요.', clip: 'heart-left', sound: 'click', hearts: true, wait: 2.6 },
    ],
    finish: '녹기 전에 또 보러 올게.',
    reset: () => lumps.forEach((mesh) => (mesh.visible = false)),
  });

  // 군밤
  const [cx, cz] = [-165, 57];
  const cy = g(cx, cz);
  const nuts = new Shape();
  for (let k = 0; k < 34; k++) {
    const a = k * 2.4;
    const r = 0.62 * Math.sqrt((k + 0.5) / 34);
    nuts.ball([Math.cos(a) * r, 0.03 + 0.02 * (k % 2), Math.sin(a) * r], 0.06, 0.8, () => ['#7a4426', '#8f5530', '#66381f'][k % 3], 'none', 5, 7, 0.1);
  }
  zone(cx, cz, 90, () => {
    const pit = new Shape();
    pit.cone([cx, cy, cz], 0.86, 0.96, 0.62, 18, () => '#8a5a48', 'stone').cone([cx, cy + 0.62, cz], 0.98, 0.98, 0.06, 18, () => '#5a4038', 'stone').disc([cx, cy + 0.6, cz], 0.86, 18, '#2a1a14');
    pit.box([cx + 1.9, cy, cz - 0.8], [0.8, 0.7, 0.6], '#a8835c', 'wood').cone([cx + 1.9, cy + 0.7, cz - 0.8], 0.2, 0.14, 0.24, 10, () => '#f0e0c0', 'none');
    for (const s of [-1, 1]) pit.box([cx + s * 1.5, cy, cz + 0.7], [0.5, 0.42, 0.5], '#8a6a4a', 'bark');
    show(area, pit);
    area.fire(cx, cy + 0.5, cz, 0.5);
    area.put(nuts.mesh(prop), cx, cy + 0.68, cz);
    area.steam([[cx, cy + 1.0, cz, 0.7]]);
  });
  area.lamp(cx, cy + 1.1, cz, { color: '#ff8a3c', power: 14, reach: 9, flicker: true, always: true });
  area.post(cx, cz, 1.0);
  area.doing({
    id: 'chestnut',
    label: '커다란 화로에 군밤 굽기',
    at: [cx, cy, cz + 1.6],
    reach: 2,
    places: [
      { at: [cx + 0.45, cy, cz + 1.25], heading: N - 0.15 },
      { at: [cx - 0.45, cy, cz + 1.25], heading: N + 0.15 },
    ],
    view: { eye: [cx + 1.8, cy + 1.7, cz - 1.7], look: [cx - 0.1, cy + 0.95, cz + 0.8] },
    line: '화로 하나에 밤이 산더미. 볼이 금세 뜨거워져요.',
    steps: [
      { label: '밤에 칼집 넣기 부탁하기', line: '아저씨가 톡톡 금을 내 줘요. 안 그러면 펑 터진대요.', clip: 'reach', sound: 'tick', wait: 1.6 },
      { label: '긴 뜰채로 뒤적이기', game: timing({ title: '군밤 굽기', guide: '껍질이 벌어지는 순간에 뒤집어요.', button: '뒤적이기', rounds: 4, pace: 1.4 }), line: (result) => `${result.split('/')[0]}번이나 딱 맞게 뒤집었어요. 노릇노릇!`, clip: 'push', sound: 'sizzle', wait: 1.8 },
      { label: '제일 큰 밤 집기', game: claw({ title: '군밤 집기', guide: '집게로 제일 큰 밤을 노려요.', prizes: [{ name: '쌍둥이 밤', color: '#8f5530' }, { name: '왕밤', color: '#7a4426' }, { name: '조금 탄 밤', color: '#3a2418' }] }), line: (result) => (result ? `${josa(result, '을/를')} 집었어요. 앗 뜨거, 앗 뜨거!` : '데굴데굴 도망갔어요. 다른 걸 집어요.'), clip: 'reach', wait: 1.6 },
      { label: '까서 입에 넣어 주기', line: '호호 불어서 하나. 달고 포슬포슬해요.', clip: 'reach', hearts: true, wait: 2.2 },
    ],
    finish: '주머니에 남은 군밤이 손난로 같아요.',
  });

  // 정각마다 내리는 인공눈
  const [tzx, tzz] = [-20, 50];
  const ty = g(tzx, tzz);
  const snow = falling(area, 'snow', 3200);
  snow.level = 0;
  const flakes = area.effects.children[area.effects.children.length - 1];
  zone(tzx, tzz, 110, () => {
    const mast = new Shape();
    for (const s of [-1, 1]) mast.cone([tzx + s * 5.6, ty, tzz - 1], 0.12, 0.09, 4.6, 9, () => '#4a5568', 'metal').box([tzx + s * 5.3, ty + 4.5, tzz - 1], [0.9, 0.5, 0.6], '#dfe6ee', 'metal').box([tzx + s * 5.6, ty + 1.7, tzz - 0.88], [0.5, 0.36, 0.04], '#bfe4ff', 'none');
    show(area, mast);
  });
  for (const s of [-1, 1]) area.post(tzx + s * 5.6, tzz - 1, 0.25);
  area.doing({
    id: 'artsnow',
    label: '정각에 내리는 눈 기다리기',
    at: [tzx, ty, tzz],
    reach: 2.4,
    places: [
      { at: [tzx + 0.38, ty, tzz], heading: 0 },
      { at: [tzx - 0.38, ty, tzz], heading: 0 },
    ],
    view: { eye: [tzx + 1.3, ty + 1.5, tzz + 3.4], look: [tzx, ty + 1.3, tzz - 1] },
    line: '새해 거리에는 정각마다 눈이 내려요. 몇 분 안 남았대요.',
    steps: [
      { label: '시계 보며 세기', game: timing({ title: '정각 맞추기', guide: '바늘이 열두 시에 닿는 순간에 눌러요.', button: '지금!', rounds: 1, pace: 1.8 }), line: '땡! 지붕 위에서 하얀 눈이 쏟아져요.', sound: 'bell', clip: 'cheer', wait: 4, run: () => { stage.setClock(18 * 60, 0.4); snow.level = 1; } },
      { label: '눈 맞으며 빙글 돌기', line: '모자에도 속눈썹에도 눈이 앉았어요.', clip: 'cheer', sound: 'sparkle', wait: 3, view: { eye: [tzx - 1.6, ty + 1.1, tzz + 2.8], look: [tzx, ty + 1.6, tzz - 0.6] } },
      { label: '올해 첫눈이라고 우기기', line: '“첫눈 오면 만나기로 했잖아.” 이미 만났네요.', clip: 'heart-left', hearts: true, wait: 3 },
    ],
    finish: '십 분 뒤, 거짓말처럼 그쳤어요.',
    reset: () => (snow.level = 0),
  });

  crowd(area, [[fx - 5, g(fx - 5, fz + 2), fz + 2, 2.6], [fx - 4, g(fx - 4, fz + 3), fz + 3, 2.4], [px - 3.4, g(px - 3.4, pz + 1), pz + 1, 1.2]], { hats: true, bounce: 0.03, seed: 5 });
  area.onUpdate((_, time) => {
    flakes.visible = snow.level > 0;
    line.position.y = tug ? 0.05 * Math.sin(time * 21) : 0.01 * Math.sin(time * 2);
    trout.visible = caught;
    trout.rotation.z = 0.5 * Math.sin(time * 16);
  });
}
