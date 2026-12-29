import type { Object3D } from 'three';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { smoothstep } from '../../world/noise';
import type { Area } from '../area';
import { bulbs, crowd, falling, gateway, glimmer } from '../decor';
import { roundTree, Shape, snowyPine } from '../plants';
import { beside, hills, passing, paved, railing, row, scatter, show, stoneWall, streetLamps, within, Y } from '../scape';

/** 강 위로 길게 놓인 돌다리와 시계탑이 서 있는 옛 광장 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('prague');
  const node = (name: string) => nodes.get(name) as Object3D;
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, timing, write, quiz } = games(sound);
  /** 강둑과 다리의 바닥 높이 */
  const top = 1.9;

  area.hour = 7 * 60 + 14;
  area.arrive = [-8, 17, Math.PI + 0.5];
  area.walk = [[-38, 10.6, -17, 24], [9, 84, -2.5, 2.5]];
  area.waves = 0.15;
  area.mist = 5;
  area.flight = { from: [120, 60, 100], to: [-90, 36, 80], eye: [-4, 5, 30] };

  const bank = (x: number) => top * smoothstep(-5, 9, x) + Y * (1 - smoothstep(-5, 9, x));
  area.ground({
    width: 230,
    depth: 200,
    sea: true,
    height: (x, z) => {
      const river = within(x, z, [15.4, 84, -130, 130], 1.6);
      return (bank(x) + hills(x < 20 ? x + 14 : x - 40, z, 52, 100, 18)) * (1 - river) - river * 4;
    },
    paint: (x, z, y) => {
      if (y < 0) return paved('#6d7268');
      if (within(x, z, [-38, 15, -17, 24], 1) > 0.4) return paved(x > -3 ? '#8f8a86' : Math.abs(z - 4) < 9 ? '#a79e95' : '#98918a');
      return x > 84 && Math.abs(z) < 5 ? paved('#98918a') : { color: '#dfe6ee', layer: 'snow' };
    },
  });
  stoneWall(area, [[14.6, -90], [14.6, -4.6]], { low: -3, top: top + 0.02, thick: 1.1 });
  stoneWall(area, [[14.6, 4.6], [14.6, 90]], { low: -3, top: top + 0.02, thick: 1.1 });
  railing(area, [[13.7, -17], [13.7, -4.9]], { y: top });
  railing(area, [[13.7, 4.9], [13.7, 24]], { y: top });
  area.box(12.4, -10.6, 0.8, 6.4);
  area.box(12.4, 14, 0.8, 9.6);

  // 돌다리
  for (const x of [27, 51, 75]) area.place(node('old-bridge'), x, top - 0.6, 0);
  area.deck(49, 0, 36.4, 2.7, top);
  area.place(node('bridge-tower'), 10.6, top, 0, Math.PI / 2);
  area.box(10.6, -4, 4.2, 2.1);
  area.box(10.6, 4, 4.2, 2.1);
  for (const x of [19, 27, 35, 43, 51, 59]) for (const z of [-3.1, 3.1]) if ((x + (z > 0 ? 8 : 0)) % 16 < 9) area.lamp(x + 4, top + 3, z, { color: '#ffcf8a', power: 12, reach: 9 });
  row(area, [node('old-house'), node('old-house-b')], { from: [96, -26], step: [0, 7.6], count: 8, heading: -Math.PI / 2, y: 1.6, colors: ['#ffffff', '#ffe9c8', '#dfeadb', '#ffd8cc'] });

  // 광장의 집과 쌍둥이 탑
  row(area, [node('old-house'), node('old-house-b')], { from: [-36, -19.6], step: [6.7, 0], count: 4, heading: 0, solid: [3.2, 2.8], colors: ['#ffffff', '#ffe9c8', '#cfe2ea', '#ffd8cc'] });
  row(area, [node('old-house-b'), node('old-house')], { from: [-41.4, -10], step: [0, 6.9], count: 5, heading: Math.PI / 2, solid: [3.2, 2.8], colors: ['#fff3d0', '#ffffff', '#e2efda', '#ffdccc'] });
  row(area, [node('old-house'), node('old-house-b')], { from: [-33, 27.6], step: [6.8, 0], count: 6, heading: Math.PI, solid: [3.2, 2.8], colors: ['#ffffff', '#cfe2ea', '#ffe9c8', '#ffd8cc'] });
  area.place(node('twin-church'), -22, Y, -34, 0);
  area.lamp(-22, 12, -24, { color: '#ffdca0', power: 60, reach: 26 });

  // 시계탑
  const body = new Shape();
  body.box([-6, Y, -19], [5.6, 17, 5.6], '#b8a78c', 'stone').box([-6, Y + 17, -19], [6.2, 0.6, 6.2], '#9c8c72', 'stone').cone([-6, Y + 17.6, -19], 3.6, 0.1, 8.4, 4, () => '#4a5058', 'shingle').box([-6, Y, -16.1], [4.4, 1, 0.5], '#8f7f68', 'stone');
  for (const x of [-8.6, -3.4]) for (const z of [-21.6, -16.4]) body.cone([x, Y + 17.4, z], 0.5, 0.03, 3.4, 6, () => '#4a5058', 'shingle');
  body.box([-6, Y + 8.5, -16.1], [4.2, 0.2, 0.5], '#8f7f68', 'stone').box([-6, Y + 2.1, -16.12], [4.2, 0.2, 0.5], '#8f7f68', 'stone');
  for (const x of [-7.95, -4.05]) body.box([x, Y + 2.3, -16.1], [0.32, 6.2, 0.4], '#8f7f68', 'stone');
  body.box([-1, Y, -19.4], [4.6, 8.4, 5], '#d8b8a0', 'stone').box([-1, Y + 8.4, -19.4], [5, 2, 5.4], '#a8553f', 'shingle');
  show(area, body);
  area.box(-6, -19, 2.8, 2.9);
  area.box(-1, -19.4, 2.4, 2.6);
  const face = (y: number, r: number, draw: (context: CanvasRenderingContext2D, s: number) => void) => {
    const { mesh } = area.canvas(r * 2, r * 2, (context, w) => {
      context.clearRect(0, 0, w, w);
      context.save();
      context.beginPath();
      context.arc(w / 2, w / 2, w / 2 - 2, 0, 7);
      context.clip();
      draw(context, w);
      context.restore();
    });
    mesh.position.set(-6, y, -16.14);
    area.group.add(mesh);
  };
  const ringed = (context: CanvasRenderingContext2D, s: number, colors: string[]) => colors.forEach((color, k) => {
    context.fillStyle = color;
    context.beginPath();
    context.arc(s / 2 + (k > 2 ? s * 0.05 : 0), s / 2 - (k > 2 ? s * 0.05 : 0), (s / 2) * (1 - k * 0.16), 0, 7);
    context.fill();
  });
  face(Y + 6.5, 1.55, (context, s) => {
    ringed(context, s, ['#c9a14a', '#22315c', '#2f5a94', '#6fa0c8', '#c87a4a']);
    context.fillStyle = '#f2d488';
    for (let k = 0; k < 24; k++) {
      const a = (k / 24) * Math.PI * 2;
      context.fillRect(s / 2 + Math.cos(a) * s * 0.44 - 2, s / 2 + Math.sin(a) * s * 0.44 - 2, 5, 5);
    }
  });
  face(Y + 3.9, 1.3, (context, s) => {
    ringed(context, s, ['#c9a14a', '#6b2f2a', '#d8b878']);
    context.fillStyle = '#f2e3bd';
    for (let k = 0; k < 12; k++) {
      const a = (k / 12) * Math.PI * 2;
      context.beginPath();
      context.arc(s / 2 + Math.cos(a) * s * 0.36, s / 2 + Math.sin(a) * s * 0.36, s * 0.06, 0, 7);
      context.fill();
    }
  });
  const hand = area.place(new Shape().box([0, 0, 0], [0.09, 1.25, 0.05], '#f2d488', 'metal').box([0, 1.1, 0], [0.24, 0.24, 0.05], '#f2d488', 'metal').mesh(prop), -6, Y + 6.5, -16.06);
  const shutters = [-0.55, 0.55].map((dx) => area.place(new Shape().box([0, 0, 0], [0.8, 1.1, 0.07], '#3f5a7a', 'wood').mesh(prop), -6 + dx * 1.25, Y + 8.85, -16.12));
  show(area, new Shape().box([-6.69, Y + 8.85, -16.18], [0.84, 1.1, 0.05], '#ffcf7a', 'none').box([-5.31, Y + 8.85, -16.18], [0.84, 1.1, 0.05], '#ffcf7a', 'none'), 0.7);
  const figures = new Shape();
  ['#8f2f3a', '#2f5a94', '#c9a14a', '#4a7a4c', '#7a4a8a', '#c87a4a'].forEach((color, k) => figures.cone([k * 0.5, 0, 0], 0.15, 0.08, 0.5, 8, () => color, 'none').ball([k * 0.5, 0.58, 0], 0.09, 1, () => '#f0d2b0', 'none', 4, 8, 0));
  const parade = area.place(figures.mesh(prop), -9, Y + 8.9, -16.13);
  parade.visible = false;
  area.lamp(-6, 7, -13.4, { color: '#ffdca0', power: 22, reach: 13 });

  // 겨울 시장
  const booths = [...row(area, [node('xmas-stall')], { from: [-32, 1.4], step: [0, 5.4], count: 4, heading: Math.PI / 2, solid: [1.9, 0.9], colors: ['#ffffff', '#ffe2d6', '#e4f2e0'] }), ...row(area, [node('xmas-stall')], { from: [-17.6, 4.4], step: [0, 5.4], count: 3, heading: -Math.PI / 2, solid: [1.9, 0.9] })];
  booths.forEach((booth) => area.lamp(...beside(booth, 0, 1.5, Y + 2.4), { power: 8, reach: 7 }));
  bulbs(area, [0, 1, 2, 3].map((k) => [[-31, 4.2, 0.6 + k * 5.2], [-18.4, 4.2, 2 + k * 5.2], 0.8] as const), { colors: ['#ffd08a', '#ff9a7a'] });
  area.many(snowyPine(prop, 0.6), [[-10.8, Y, 4, 0, 1.9]]);
  area.post(-10.8, 4, 1.7);
  glimmer(area, [-10.8, 4.6, 4], 2.6, 60, ['#ffe2a0', '#ff9a8a', '#9fd0ff'], 0.8);
  area.lamp(-10.8, 2.6, 6.6, { color: '#ffd89a', power: 13, reach: 9 });

  // 굴뚝빵 화덕
  const oven: [number, number, number] = [-25, 18.6, Math.PI];
  const grill = new Shape().box([-25, Y, 18.6], [2.6, 0.74, 0.8], '#5a4a40', 'stone').box([-25, Y + 0.74, 18.6], [2.4, 0.05, 0.6], '#ff8a3a', 'none');
  for (const x of [-26.2, -23.8]) grill.box([x, Y + 0.74, 18.6], [0.12, 0.5, 0.8], '#4a4f58', 'metal');
  show(area, grill);
  area.box(-25, 18.6, 1.4, 0.5);
  area.lamp(-25, 1.6, 17.6, { color: '#ff9a4a', power: 12, reach: 6, always: true });
  area.steam([[-25, Y + 1.5, 18.6, 0.3]]);
  const rolls = [-0.8, -0.27, 0.27, 0.8].map((dx) => {
    const roll = new Shape();
    for (let k = 0; k < 7; k++) roll.cone([0, -0.21 + k * 0.06, 0], 0.1 + (k % 2) * 0.012, 0.1 + ((k + 1) % 2) * 0.012, 0.062, 12, () => (k % 2 ? '#c98a4a' : '#dba262'), 'none');
    roll.cone([0, -0.34, 0], 0.03, 0.03, 0.68, 7, () => '#d8c0a0', 'wood');
    const mesh = area.place(roll.mesh(prop), oven[0] + dx, Y + 1.06, oven[1]);
    mesh.rotation.x = Math.PI / 2;
    return mesh;
  });

  area.many(roundTree(prop, ['#dfe7f0', '#c8d3e0'], '#5a4a40', 8), scatter(area, 70, [-108, 108, -98, 98], (x, z) => (x > -46 && x < 15 && z > -52 && z < 34) || (x > 14 && Math.abs(x - 50) < 38) || (x > 88 && Math.abs(z) < 34), 3));
  streetLamps(area, [[-13, -8], [1, -8], [1, 10], [-13, 13], [-34, -8], [-26, -8]], { color: '#ffd29a' });
  crowd(area, [[-29.4, Y, 2, -1.5], [-29.2, Y, 7.4, -1.4], [-20.4, Y, 10, 1.4], [-20.2, Y, 4.8, 1.6], [-23, Y, -9.6, 0.4], [-2.6, Y, -8, 2.9], [-9.6, Y, -9.6, 2.9], [-10.4, Y, -9, 2.7]], { hats: true, bounce: 0.02, beat: 0.6, seed: 19 });
  crowd(area, [[31, top, -2.1, Math.PI], [40.2, top, 2.2, 0], [58, top, -2.1, Math.PI]], { hats: true, bounce: 0.02, beat: 0.5, seed: 21 });
  const birds = new Shape();
  for (let k = 0; k < 9; k++) birds.box([Math.sin(k * 5) * 5, Math.cos(k * 3) * 1.4, Math.sin(k * 2.3) * 5], [0.5, 0.03, 0.12], '#4a5058', 'none', k).box([Math.sin(k * 5) * 5 + 0.1, Math.cos(k * 3) * 1.4 + 0.02, Math.sin(k * 2.3) * 5], [0.12, 0.05, 0.34], '#4a5058', 'none', k);
  passing(area, area.place(birds.mesh(prop), 0, 0, 0), [[30, 14, -40], [70, 18, -10], [50, 15, 40], [10, 20, 30]], 4.5, { bob: 0.6 });
  gateway(area, -2.6, 18.6, Math.PI + 0.7, Y);
  const snow = falling(area, 'snow', 200);
  snow.level = 0.35;

  area.bench({ id: 'prague-bridge', label: '다리 턱에 앉기', seats: [[34.65, 2.55], [35.35, 2.55]], y: top + 0.42, heading: Math.PI, distance: 4 });
  show(area, new Shape().box([35, top, 2.62], [1.7, 0.42, 0.42], '#8f887c', 'stone'));

  let baking = 0;
  area.doing({
    id: 'prague/market',
    label: '굴뚝빵 굽기',
    at: [-25, Y, 16.6],
    reach: 2.2,
    places: [
      { at: [-24.6, Y, 17.3], heading: 0 },
      { at: [-25.4, Y, 17.3], heading: 0 },
    ],
    view: { eye: [-22.4, 1.9, 15], look: [-25.2, 1.15, 18.2] },
    line: '나무 막대에 감은 반죽이 숯불 위에서 돌아가요.',
    steps: [
      { label: '막대 돌리기', game: timing({ title: '고르게 굽기', guide: '노릇해진 순간에 돌려요.', button: '돌리기', rounds: 4, pace: 1.4 }), line: (result) => `${result.split('/')[0]}번 알맞게 돌렸어요. 설탕이 반짝거려요.`, sound: 'sizzle', clip: 'reach', wait: 1.8, run: () => (baking = 1) },
      { label: '겉에 묻힐 것 고르기', game: choose('무엇을 묻힐까요?', [{ name: '계피 설탕', color: '#b8743a' }, { name: '다진 호두', color: '#a8855a' }, { name: '코코아', color: '#5a3322' }, { name: '바닐라 설탕', color: '#fff3dc' }]), line: (result) => `${josa(result, '을/를')} 듬뿍 묻혔어요.`, sound: 'ornament', wait: 1.6 },
      { label: '돌돌 풀어 나눠 먹기', line: '한 줄로 길게 풀리는 빵을 양쪽에서 먹어요.', item: 'bun', clip: 'reach', hearts: true, wait: 2.6, view: { eye: [-25.2, 1.6, 14], look: [-25, 1.25, 17.6] } },
      { label: '김 나는 빵으로 손 녹이기', line: '겉은 바삭하고 속은 폭신해요.', wait: 2 },
    ],
    finish: '목도리에 설탕 가루가 반짝여요.',
    reset: () => (baking = 0),
  });

  area.doing({
    id: 'prague/bridge',
    label: '돌다리에서 새벽 기다리기',
    at: [41.4, top, -1.4],
    reach: 2.8,
    places: [
      { at: [41.05, top, -2.3], heading: Math.PI - 0.7 },
      { at: [41.75, top, -2.3], heading: Math.PI - 0.7 },
    ],
    view: { eye: [38.2, top + 1.9, 0.9], look: [42.6, top + 1.35, -3.2] },
    line: '아무도 없는 다리 위로 안개가 넘어와요.',
    steps: [
      { label: '석상에 손 얹기', line: '반질반질해진 자리에 손을 대면 다시 돌아온대요.', clip: 'reach', wait: 2 },
      { label: '소원 말하기', game: write('마음속 소원 한 줄', '강물에 말하기'), line: (result) => `“${result}”`, clip: 'heart-left', hearts: true, wait: 2 },
      { label: '첫 햇살 보기', line: '탑 끝부터 금빛으로 물들어요. 가스등이 하나씩 꺼져요.', wait: 4.4, view: { eye: [36.6, top + 1.55, -0.4], look: [47, top + 1.9, -2.6] }, sound: 'sparkle', run: () => area.stage.setClock(7 * 60 + 29, 0.03) },
      { label: '강 내려다보기', line: '안개 사이로 백조 두 마리가 지나갔어요.', wait: 3, view: { eye: [39.2, top + 1.9, -5.4], look: [41.5, top + 1.15, -1.8], still: true } },
    ],
    finish: '다리 끝까지 우리 발자국만 남았어요.',
  });

  let striking = 0;
  area.doing({
    id: 'prague/clock',
    label: '정각 기다리기',
    at: [-6, Y, -9.4],
    reach: 2.6,
    places: [
      { at: [-6.4, Y, -10.4], heading: Math.PI },
      { at: [-5.6, Y, -10.4], heading: Math.PI },
    ],
    view: { eye: [-4, 1.5, -5.2], look: [-6.2, 4.6, -15] },
    line: '다들 고개를 젖히고 위를 보고 있어요.',
    steps: [
      { label: '몇 초 남았는지 맞히기', game: quiz({ title: '시계 읽기', questions: [{ text: '금빛 바늘이 가리키는 것은?', options: ['하루의 시간', '오늘의 기온'] }, { text: '아래쪽 둥근 판에 그려진 것은?', options: ['열두 달', '열두 나라'] }, { text: '정각에 열리는 창은 몇 개?', options: ['두 개', '열 개'] }] }), line: '안내하는 분이 고개를 끄덕여요. 이제 곧이래요.' },
      { label: '셋, 둘, 하나!', line: '창이 스르르 열리고 작은 사람들이 줄지어 지나가요!', sound: 'bell', wait: 6, view: { eye: [-4.6, 3.4, -7], look: [-6, 8, -16] }, run: () => { striking = 0.001; [0, 1, 2, 3, 4].forEach((k) => setTimeout(() => sound.bell(0.9), k * 1000)); } },
      { label: '인형 흉내 내기', line: '우리도 뻣뻣하게 한 바퀴. 지나가던 사람들이 웃었어요.', clip: 'wave', hearts: true, wait: 2.4, view: { eye: [-7.6, 1.6, -13.6], look: [-5.9, 1.3, -10] } },
    ],
    finish: '다음 정각까지는 따뜻한 데 들어가 있어요.',
    reset: () => (striking = 0),
  });

  area.onUpdate((dt, time) => {
    hand.rotation.z = -time * 0.03 - 0.7;
    for (const [k, roll] of rolls.entries()) roll.rotation.y = time * (baking ? 1.8 : 0.7) + k;
    if (striking > 0) striking = Math.min(1, striking + dt / 9);
    const open = striking > 0 && striking < 1 ? Math.min(1, striking * 9, (1 - striking) * 9) : 0;
    shutters.forEach((shutter, k) => (shutter.position.x = -6 + (k ? 0.69 : -0.69) * (1 + open * 1.24)));
    parade.visible = open > 0.3;
    parade.position.x = -9.4 + striking * 4.2;
  });
};
