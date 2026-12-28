import type { Object3D } from 'three';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { fbm, seeded, smoothstep } from '../../world/noise';
import type { Area, Point } from '../area';
import { blaze, bulbs, crowd, falling, firework, gateway, recolor } from '../decor';
import { bush, roundTree, Shape } from '../plants';

const Y = 0.4;

/** 항구에서 시작해 빛의 문, 가게 거리, 등불 켜진 돌다리, 오층탑으로 이어지는 옛 도시 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('japan-city');
  const node = (name: string) => nodes.get(name) as Object3D;
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, timing, write, scratch } = games(sound);
  const random = seeded(21);

  area.hour = 17 * 60 + 31;
  area.arrive = [3.5, 26, -Math.PI / 2];
  area.walk = [[-41, 8.4, -28, 31], [7.6, 17.4, 2.9, 5.1], [16.6, 46, -20, 31]];
  area.waves = 0.35;
  area.flight = { from: [130, 60, -60], to: [-120, 24, 20], eye: [10, 6, 42] };
  area.sail = { from: [150, 0, 96], to: [34, 0, 52], eye: [6, 5, 34] };

  // 땅. 북쪽에 불을 놓는 산이 있고, 강이 마을을 가로질러 남쪽 바다로 나간다.
  const river = (x: number) => smoothstep(8.2, 9.4, x) * (1 - smoothstep(15.6, 16.8, x));
  const hill = (x: number, z: number) => 38 * Math.exp(-(((x + 34) / 42) ** 2) - ((z + 92) / 30) ** 2) + 24 * Math.exp(-(((x - 62) / 40) ** 2) - ((z + 84) / 34) ** 2);
  const height = (x: number, z: number) => {
    const rise = (hill(x, z) + 8 * fbm(x / 30, z / 30, 3) * smoothstep(48, 90, Math.abs(x)) + 3 * smoothstep(46, 80, Math.abs(x))) * smoothstep(26, 4, z);
    const shore = smoothstep(33, 42, z);
    return (Y + rise) * (1 - shore) - shore * 5 - river(x) * 2 * (1 - shore) * smoothstep(-120, -60, z);
  };
  const street = (x: number, z: number) =>
    Math.max(
      smoothstep(3.4, 2.6, Math.abs(x + 14)) * smoothstep(-25, -23, z) * smoothstep(24, 22, z),
      smoothstep(4.4, 3.4, Math.abs(z - 26)) * smoothstep(-39, -37, x),
      smoothstep(2.4, 1.7, Math.abs(z - 4)) * smoothstep(-17, -15, x),
      smoothstep(9, 7.6, Math.hypot(x - 34, z - 4)),
    );
  area.ground({
    width: 220,
    depth: 220,
    sea: true,
    height,
    paint: (x, z, y) => {
      if (y < 0.05) return { color: '#77786f', layer: 'stone' };
      if (z > 30) return { color: '#8c8a84', layer: 'concrete' };
      if (street(x, z) > 0.5) return { color: Math.abs(z - 4) < 2.4 || Math.abs(x + 14) < 3.4 ? '#a59b8d' : '#9a948b', layer: 'stone' };
      const dry = fbm(x / 14, z / 14, 2);
      return y > 6 ? { color: dry > 0.5 ? '#a08a52' : '#8f7f4c', layer: 'grass' } : { color: dry > 0.52 ? '#8f8a5a' : '#7c8052', layer: 'grass' };
    },
  });

  // 강둑과 부두의 돌벽
  const stone = new Shape();
  for (let k = 0; k < 28; k++) for (const x of [8.1, 16.9]) if (Math.abs(-25 + k * 2.1 - 4) > 1.9) stone.box([x, -1, -25 + k * 2.1], [0.6, 1.55 + Y, 2.08], k % 3 ? '#85827a' : '#767369', 'stone');
  for (let k = 0; k < 44; k++) if (Math.abs(-44 + k * 2.1 - 12.5) > 4.4) stone.box([-44 + k * 2.1, -2, 32.3], [2.08, 2.5 + Y, 0.8], k % 4 ? '#8a8780' : '#7c7a73', 'stone');
  const walls = stone.mesh(prop);
  walls.castShadow = walls.receiveShadow = true;
  area.group.add(walls);

  // 빛의 문이 이어진 바닷가 길
  const arches: [number, number, number, number][] = [];
  for (let k = 0; k < 9; k++) arches.push([-6 - k * 3, Y, 26, Math.PI / 2]);
  area.many(node('light-arch'), arches, false);
  for (const [x] of arches) for (const z of [22.95, 29.05]) area.post(x, z, 0.5);
  for (let k = 0; k < 5; k++) area.lamp(-6 - k * 6, 4.2, 26, { color: ['#ff9a6a', '#ffd36a', '#8fd0ff', '#ff8fb8', '#b8ff9a'][k], power: 8, reach: 9 });

  // 가게 거리
  const names = ['과자점', '찻집', '붓과 종이', '복주머니', '우산', '나무 인형'];
  names.forEach((name, i) => {
    const west = i < 3;
    const x = west ? -20.4 : -7.6;
    const z = -17 + (i % 3) * 8.4;
    const turn = west ? Math.PI / 2 : -Math.PI / 2;
    const shop = area.place(node('shop-front'), x, Y, z, turn);
    const board = area.sign(name, { width: 3.3, height: 0.44, back: '#3a2a20', color: '#ffe3b0', size: 0.66 });
    board.position.set(0, 2.99, 0.72);
    shop.add(board);
    area.box(x - Math.sin(turn) * 0.75, z, 2.0, 2.85, 0);
    area.lamp(x + Math.sin(turn) * 1.8, 2.5, z, { power: 7, reach: 7 });
  });
  const lines: [Point, Point, number][] = [];
  for (let k = 0; k < 6; k++) lines.push([[-19.4, Y + 4.2, -21 + k * 5.4], [-8.6, Y + 4.2, -19 + k * 5.4], 0.5]);
  bulbs(area, lines, { colors: ['#ffcf87', '#ff9a63', '#ffe6bd'] });
  const paper: [number, number, number, number?][] = [];
  for (const [[, y, z], [, , z2]] of lines) for (const t of [0.2, 0.4, 0.6, 0.8]) paper.push([-19.4 + 10.8 * t, y - 0.5 * 4 * t * (1 - t), z + (z2 - z) * t, t * 5]);

  // 돌다리
  area.put(node('stone-bridge'), 12.5, 0, 4);
  area.deck(12.5, 4, 1.98, 1.15, 2.02);
  area.deck(12.5 - 3.72, 4, 1.15, 1.78, Y, 1.62, Math.PI / 2);
  area.deck(12.5 + 3.72, 4, 1.15, 1.78, Y, 1.62, -Math.PI / 2);
  for (const z of [2.7, 5.3]) area.box(12.5, z, 5.4, 0.12);
  for (let k = 0; k < 7; k++) for (const z of [2.62, 5.38]) paper.push([9.1 + k * 1.13, 3.55 - 0.055 * (k - 3) ** 2, z, k]);
  area.lamp(12.5, 3.6, 5.6, { power: 9, reach: 8, always: true });
  area.lamp(12.5, 3.6, 2.4, { power: 9, reach: 8 });
  // 등은 세 가지 색을 번갈아 건다.
  ['#ff9a52', '#ffc58a', '#ff7f74'].forEach((color, k) => area.many(recolor(node('paper-lantern'), color, 0.5), paper.filter((_, i) => i % 3 === k), false));
  const poles = new Shape();
  for (let k = 0; k < 7; k += 2) for (const z of [2.62, 5.38]) poles.cone([9.1 + k * 1.13, 1, z], 0.035, 0.03, 2.75 - 0.055 * (k - 3) ** 2, 6, () => '#4a372a', 'wood');
  for (const z of [2.62, 5.38]) poles.box([12.5, 3.62, z], [7.4, 0.05, 0.05], '#4a372a', 'wood');
  for (const [, , z] of lines.map(([from]) => from)) for (const x of [-19.4, -8.6]) poles.cone([x, Y, z + (x > -10 ? 2 : 0)], 0.06, 0.045, 4.3, 7, () => '#4a372a', 'wood');
  const wood = poles.mesh(prop);
  wood.castShadow = true;
  area.group.add(wood);

  // 오층탑
  area.put(node('pagoda'), 35, Y, 4, -Math.PI / 2);
  area.box(35, 4, 3.1, 3.1);
  area.lamp(29.4, 2.6, 1.2, { power: 10, reach: 10 });
  area.lamp(29.4, 2.6, 6.8, { power: 10, reach: 10 });
  const lanterns = new Shape();
  for (const x of [20.5, 24.5, 28.5]) {
    for (const z of [1.6, 6.4]) {
      lanterns.cone([x, Y, z], 0.32, 0.26, 0.22, 6, () => '#8d8a83', 'stone').cone([x, Y + 0.2, z], 0.13, 0.11, 0.8, 6, () => '#9a978f', 'stone').cone([x, Y + 1, z], 0.16, 0.24, 0.12, 6, () => '#8d8a83', 'stone');
      lanterns.cone([x, Y + 1.4, z], 0.4, 0.04, 0.26, 6, () => '#8d8a83', 'stone');
      area.post(x, z, 0.3);
    }
  }
  const stands = lanterns.mesh(prop);
  stands.castShadow = true;
  area.group.add(stands);
  const cores = new Shape();
  for (const x of [20.5, 24.5, 28.5]) for (const z of [1.6, 6.4]) cores.box([x, Y + 1.12, z], [0.24, 0.28, 0.24], '#ffb066');
  area.group.add(cores.glow(prop, 0.45));

  // 나무와 덤불
  const greens: [number, number, number, number, number][] = [];
  const pinks: [number, number, number, number, number][] = [];
  const ground = (x: number, z: number) => area.terrain.heightAt(area.at(x, 0, z).x, area.at(x, 0, z).z);
  for (let k = 0; k < 120; k++) {
    const x = -98 + random() * 196;
    const z = -80 + random() * 104;
    if ((x > -43 && x < 48 && z > -30) || river(x) > 0 || hill(x, z) > 8) continue;
    greens.push([x, ground(x, z) - 0.1, z, random() * 6, 0.8 + random() * 0.7]);
  }
  for (const [x, z, s] of [[-26, -8, 1], [-28, 6, 1.1], [-34, 14, 0.9], [22, -9, 1.1], [30, -13, 1], [42, -6, 1.2], [43, 14, 1], [24, 18, 0.9], [38, 20, 1.1], [-36, -16, 1.2], [2, -14, 1]] as const) greens.push([x, Y, z, x, s]);
  for (const [x, z, s] of [[4.5, -4, 0.85], [20.5, 11, 0.9], [27, 12.5, 1], [5, 12, 0.8], [27.5, -5, 1]] as const) pinks.push([x, Y, z, x, s]);
  for (const [x, , z] of [...greens, ...pinks]) if (x > -42 && x < 47 && z > -29) area.post(x, z, 0.35);
  area.many(roundTree(prop, ['#5c7148', '#6d8052', '#50643f']), greens);
  area.many(roundTree(prop, ['#f3b6c6', '#f8ccd6', '#e99bb2'], '#5b4438', 9), pinks);
  area.many(bush(prop, ['#66774a', '#758555']), [[-24, Y, 18], [-31, Y, 20], [21, Y, -4], [38, Y, 12, 1], [31, Y, 18, 2], [-24.5, Y, -22, 1, 1.3], [3.5, Y, -20, 2, 1.2]]);

  // 산을 태우는 불길
  const fire: [number, number, number, number][] = [];
  for (let k = 0; k < 620; k++) {
    const a = random() * Math.PI * 2;
    const far = Math.sqrt(random());
    const x = -34 + Math.cos(a) * far * 40;
    const z = -90 + Math.sin(a) * far * 28;
    if (z < -100) continue;
    fire.push([x, ground(x, z), z, 1 - (ground(x, z) - 4) / 36 < 0 ? 0 : Math.max(0, Math.min(1, (ground(x, z) - 6) / 32 + 0.08 * random()))]);
  }
  const flames = blaze(area, fire, 3.4);
  let burning = 0;

  // 이어달리기 주자와 응원하는 사람들
  crowd(area, [[-33, Y, 18.6, Math.PI], [-31.6, Y, 18.9, Math.PI], [-30.4, Y, 18.5, Math.PI], [-24.4, Y, 18.8, Math.PI], [-23, Y, 18.4, Math.PI], [-5, Y, 18.7, Math.PI], [-3.6, Y, 18.4, Math.PI], [-2.2, Y, 18.9, Math.PI]], { pose: 'cheer', bounce: 0.05, beat: 1.4 });
  crowd(area, [[-16.6, Y, -11, 0.4], [-11.6, Y, -3, 2.4], [-12, Y, 6.6, -2.6], [-16.8, Y, 7.4, 0.8], [-24, Y, 27, 1.4], [-13, Y, 25, -1.6], [30.6, Y, 9.6, 2.5], [31.4, Y, 10, 2.7], [3.6, Y, 9.4, 0.6]], { bounce: 0.015, beat: 0.6, seed: 8 });
  const runners = crowd(area, [[0, 0, 0, Math.PI / 2], [-3.4, 0, 0.7, Math.PI / 2], [-9, 0, -0.4, Math.PI / 2], [-15, 0, 0.3, Math.PI / 2]], { pose: 'stand', coats: ['#d8483e', '#2f64b5', '#f0b429', '#ffffff'], bounce: 0.16, beat: 4.6, seed: 12 });
  runners.visible = false;
  let race = -1;

  gateway(area, 4.6, 21.4, 0.4, Y);
  const petals = falling(area, 'petal', 260);
  petals.level = 0.35;

  // 놀거리
  area.doing({
    id: 'japan/luminarie',
    label: '빛의 문 지나기',
    at: [-3.6, Y, 26],
    reach: 2.4,
    places: [
      { at: [-7.6, Y, 25.6], heading: -Math.PI / 2 },
      { at: [-7.6, Y, 26.4], heading: -Math.PI / 2 },
    ],
    view: { eye: [-3.4, 1.7, 26.9], look: [-14, 2.7, 25.6] },
    line: '손으로 켠 전구 수만 개가 머리 위에서 빛나요.',
    steps: [
      { label: '한 걸음씩 걸어 보기', line: '문을 하나 지날 때마다 색이 바뀌어요.', sound: 'sparkle', wait: 2.2, view: { eye: [-12.6, 1.5, 27.2], look: [-6, 1.6, 25.7] } },
      { label: '기억하고 싶은 사람 떠올리기', line: '이 빛은 떠난 이를 기억하려고 켜기 시작했대요. 잠깐 눈을 감아요.', wait: 3.5 },
      { label: '서로에게 약속하기', line: '내년에도 이 빛 아래를 같이 걸어요.', clip: 'heart-left', hearts: true, wait: 2.5, view: { eye: [-4, 2.4, 27.4], look: [-10, 2.2, 25.6] } },
    ],
    finish: '빛의 끝에서 바다 냄새가 나요.',
  });

  let opened = false;
  const bags = new Shape();
  for (const [x, z, color] of [[-9.25, -9.4, '#c8402f'], [-9.25, -8.6, '#e6b13a'], [-9.25, -7.8, '#3d6aa8']] as const) bags.box([x, Y + 0.7, z], [0.34, 0.4, 0.3], color, 'none').box([x, Y + 1.1, z], [0.06, 0.12, 0.2], '#fff2d8');
  const lucky = bags.mesh(prop);
  area.group.add(lucky);
  area.doing({
    id: 'japan/shop',
    label: '첫 장 보는 날 줄 서기',
    at: [-10.9, Y, -8.6],
    places: [
      { at: [-10.5, Y, -8.95], heading: Math.PI / 2 },
      { at: [-10.5, Y, -8.15], heading: Math.PI / 2 },
    ],
    view: { eye: [-13.6, 1.9, -5.4], look: [-8.8, 1.3, -9.2] },
    line: '새해 첫 장사 날이에요. 문이 열리기를 기다려요.',
    steps: [
      { label: '문 열리는 종 기다리기', line: '딸랑, 어서 오세요!', sound: 'bell', wait: 1.8 },
      { label: '복주머니 하나 고르기', game: choose('안에 뭐가 들었는지는 몰라요', [{ name: '빨간 주머니', color: '#c8402f' }, { name: '노란 주머니', color: '#e6b13a' }, { name: '파란 주머니', color: '#3d6aa8' }]), line: (result) => `${josa(result, '을/를')} 골랐어요.`, clip: 'reach', run: () => (opened = true) },
      { label: '열어 보기', game: scratch('복주머니 열기', '문질러서 무엇이 들었는지 봐요.', [{ name: '똑같은 털장갑 두 켤레' }, { name: '작은 찻잔 한 쌍' }, { name: '양이 그려진 손수건' }, { name: '달콤한 콩과자' }]), line: (result) => `${josa(result, '이/가')} 나왔어요!`, clip: 'cheer', hearts: true, sound: 'sparkle' },
    ],
    finish: '올해의 첫 쇼핑은 대성공이에요.',
    reset: () => (opened = false),
  });

  area.doing({
    id: 'japan/lantern',
    label: '돌다리에 등 걸기',
    at: [12.5, 2.02, 4],
    places: [
      { at: [12.1, 2.02, 4.6], heading: 0.15 },
      { at: [12.95, 2.02, 4.6], heading: -0.15 },
    ],
    view: { eye: [9.6, 3.5, 9.4], look: [13.2, 2.5, 3.6] },
    line: '다리가 물에 비쳐 동그란 안경처럼 보여요.',
    steps: [
      { label: '등 고르기', game: choose('어떤 등을 걸까요?', [{ name: '주황 등', note: '따뜻한 한 해' }, { name: '하얀 등', note: '아프지 않은 한 해' }, { name: '분홍 등', note: '설레는 한 해' }]), line: (result) => `${josa(result, '을/를')} 골랐어요.`, item: 'lantern' },
      { label: '소원 적기', game: write('등에 적을 소원', '등에 적기'), line: (result) => `“${result}”`, wait: 2 },
      { label: '난간에 걸기', line: '물 위에 불빛이 하나 더 늘었어요.', item: 'none', clip: 'reach', sound: 'sparkle', hearts: true, wait: 2 },
      { label: '강물 내려다보기', line: '등불이 물결을 따라 길게 늘어져요.', wait: 3, view: { eye: [12.5, 1.6, 15], look: [12.5, 2.2, 2] } },
    ],
    finish: '다리를 건너면 오층탑이 나와요.',
  });

  area.doing({
    id: 'japan/pagoda',
    label: '오층탑 앞에서 두 손 모으기',
    at: [28.4, Y, 4],
    reach: 2.4,
    places: [
      { at: [28.2, Y, 3.6], heading: Math.PI / 2 },
      { at: [28.2, Y, 4.4], heading: Math.PI / 2 },
    ],
    view: { eye: [22.6, 1.4, 4.9], look: [31, 4.4, 3.6] },
    line: '다섯 겹의 지붕이 저녁 하늘에 겹쳐 있어요.',
    steps: [
      { label: '두 손 모으기', line: '올해도 무사히, 둘이 함께.', clip: 'bow', sound: 'bell', wait: 3 },
      { label: '올해의 점괘 뽑기', game: scratch('새해 점괘', '종이를 문질러 읽어요.', [{ name: '대길', note: '바라던 일이 이루어져요' }, { name: '중길', note: '천천히 좋아져요' }, { name: '소길', note: '작은 기쁨이 잦아요' }, { name: '말길', note: '끝에 가서 웃어요' }]), line: (result) => `올해는 ‘${result}’이에요.` },
      { label: '꽃나무 아래 걷기', line: '성급한 꽃이 벌써 피었어요.', wait: 2.6, hearts: true, view: { eye: [26.2, 1.7, -0.4], look: [27.9, 2.5, 10] }, run: () => (petals.level = 1) },
    ],
    finish: '새해 산책이 끝났어요.',
    reset: () => (petals.level = 0.35),
  });

  area.bench({ id: 'japan-hill', label: '돗자리에 앉기', seats: [[-30.2, -24.4], [-29.4, -24.4]], y: Y + 0.2, heading: Math.PI, distance: 5 });
  const mat = new Shape().box([-34.4, Y - 0.02, -24.6], [2.6, 0.07, 1.8], '#b9503f', 'fabric').box([-29.8, Y - 0.02, -24.6], [2.4, 0.07, 1.7], '#3f5f83', 'fabric');
  for (const x of [-34.8, -34, -30.2, -29.4]) mat.ball([x, Y + 0.1, -24.4], 0.27, 0.45, () => '#e9dcc0', 'fabric', 4, 9, 0);
  area.group.add(mat.mesh(prop));
  area.doing({
    id: 'japan/firemountain',
    label: '산을 태우는 밤 보기',
    at: [-34.4, Y, -23.2],
    reach: 2.2,
    places: [
      { at: [-34.8, Y + 0.2, -24.4], heading: Math.PI, clip: 'sit' },
      { at: [-34, Y + 0.2, -24.4], heading: Math.PI, clip: 'sit' },
    ],
    view: { eye: [-32.2, 2.6, -18.2], look: [-35, 5, -50] },
    line: '마른 풀을 태워 봄을 부르는 밤이에요.',
    steps: [
      { label: '신호 불꽃 기다리기', line: '펑, 펑. 신호가 올랐어요.', wait: 4, run: () => [0, 1, 2].forEach((k) => setTimeout(() => firework(area, [-60 + k * 26, 2, -76], 52, 810 + k), k * 700)) },
      { label: '불 놓는 것 보기', line: '산 아래에서부터 불길이 번져 올라가요.', wait: 7, view: { eye: [-31, 3.4, -14], look: [-35, 14, -60] }, run: () => (burning = 1) },
      { label: '어깨 기대기', line: '얼굴이 발그레해질 만큼 환해요.', hearts: true, wait: 3, view: { eye: [-35.6, 1.7, -28.4], look: [-34.2, 1.1, -23.6] } },
      { label: '남은 불씨 바라보기', line: '산등성이에 불씨가 별처럼 남았어요.', wait: 3, view: { eye: [-32.2, 2.6, -18.2], look: [-35, 9, -50] } },
    ],
    finish: '봄이 되면 저 산이 가장 먼저 푸르러져요.',
    reset: () => {
      burning = 0;
      flames.level = 0;
    },
  });

  area.doing({
    id: 'japan/relay',
    label: '이어달리기 응원하기',
    at: [-27.6, Y, 17.6],
    reach: 2.4,
    places: [
      { at: [-28, Y, 17.8], heading: Math.PI },
      { at: [-27.2, Y, 17.8], heading: Math.PI },
    ],
    view: { eye: [-24.6, 2, 10.4], look: [-28.6, 1.2, 17] },
    line: '정초의 이어달리기가 곧 이 길을 지나가요.',
    steps: [
      { label: '깃발 흔들기', line: '저기 온다! 맨 앞 주자가 보여요.', clip: 'wave', wait: 1.6, run: () => (race = 0) },
      { label: '박자 맞춰 응원하기', game: timing({ title: '응원 박자', guide: '북소리에 맞춰 외쳐요.', button: '힘내라!', rounds: 4, pace: 1.1 }), line: (result) => `${result.split('/')[0]}번이나 딱 맞았어요. 주자가 손을 흔들어 줘요.`, clip: 'cheer', sound: 'cheer', hearts: true },
      { label: '마지막 주자에게 박수 보내기', line: '꼴찌에게 가장 큰 박수가 쏟아져요.', clip: 'cheer', sound: 'cheer', wait: 2.4, run: () => (race = 0) },
    ],
    finish: '응원만 했는데 우리도 숨이 차요.',
    reset: () => (race = -1),
  });

  area.onUpdate((dt) => {
    if (burning) flames.level = Math.min(1, flames.level + dt / 16);
    lucky.scale.y += ((opened ? 0.72 : 1) - lucky.scale.y) * Math.min(1, dt * 6);
    runners.visible = race >= 0 && race < 14;
    if (race >= 0) {
      race += dt;
      runners.position.set(-46 + race * 4.2, Y, 13.6);
    }
  });
};
