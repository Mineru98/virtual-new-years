import type { Object3D } from 'three';
import { createWake } from '../../travel/vehicles';
import { games } from '../../ui/games';
import { smoothstep } from '../../world/noise';
import type { Area } from '../area';
import { bulbs, crowd, falling, gateway, recolor } from '../decor';
import { bush, roundTree, Shape } from '../plants';
import { Ride } from '../ride';
import { headwear, hills, paved, row, scatter, show, streetLamps, within, Y } from '../scape';

/** 하얀 모래밭과 얕은 청록 바다, 야자나무 사이의 축제 마당 */
export default async (area: Area): Promise<void> => {
  const [island, palms] = await Promise.all([area.model('philippines'), area.model('palms')]);
  const node = (name: string) => (island.get(name) ?? palms.get(name)) as Object3D;
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { choose, rhythm } = games(sound);

  area.hour = 14 * 60 + 10;
  area.arrive = [0, 8, Math.PI];
  area.walk = [[-40, 40, -13.5, 30]];
  area.floor = 'sand';
  area.waves = 0.55;
  area.flight = { from: [130, 60, -90], to: [-110, 30, -50], eye: [2, 4, 22] };
  area.sail = { from: [-130, 0, -70], to: [-26, 0, -30], eye: [-2, 4, -4] };

  area.ground({
    width: 220,
    depth: 200,
    sea: true,
    height: (x, z) => {
      const shore = -14 + 3 * Math.sin(x / 17) + 0.02 * x;
      const slope = smoothstep(shore + 4, shore - 5, z);
      const deep = smoothstep(shore - 6, shore - 60, z);
      return (Y + hills(x, z, 44, 96, 20) * smoothstep(8, 40, z)) * (1 - slope) - slope * 0.75 - deep * 4;
    },
    paint: (x, z, y) => {
      if (y < -1.2) return { color: '#7fb9b4', layer: 'sand' };
      if (within(x, z, [-22, 4, 10, 28], 1.5) > 0.5) return paved('#d8c49c', 'sand');
      return z > 7 + 2 * Math.sin(x / 9) ? { color: '#7f9c56', layer: 'grass' } : { color: y < 0.15 ? '#d9cdb0' : '#f6ecd4', layer: 'sand' };
    },
  });

  // 대나무 집과 야자나무
  row(area, [node('bamboo-hut')], { from: [-18, 27], step: [9.2, 0], count: 3, heading: Math.PI, solid: [2.7, 2.2], colors: ['#ffffff', '#ffe6bd', '#e4f0d0'] });
  row(area, [node('bamboo-hut')], { from: [22, 22], step: [9, 2.4], count: 2, heading: Math.PI + 0.25, solid: [2.7, 2.2] });
  area.put(node('beach-bar'), 18, Y, 4.6, -0.5);
  area.box(18, 4.4, 2.6, 2, -0.5);
  const trees: [number, number, number, number, number][] = [[-33, Y, 2, 2.4, 1.1], [-27, Y, 6.5, 3.4, 1], [-11, Y, 3.6, 3.8, 0.9], [9, Y, 5.6, 2.6, 1.05], [27, Y, 3, 2.2, 1], [33, Y, 6.8, 3.1, 1.15], [38, Y, 1.4, 1.8, 0.95], [-38, Y, 8.6, 2.9, 1.05], [6.6, Y, 21, 0.4, 1], [14, Y, 14, 5, 1.1]];
  area.many(node('palm-a'), trees);
  for (const [x, , z] of trees) area.post(x, z, 0.35);
  const shade: [number, number, number][] = [[-29, -4, Math.PI], [-23, -5, Math.PI - 0.2], [25, -5, Math.PI + 0.2], [31.4, -4, Math.PI]];
  shade.forEach(([x, z, turn], i) => {
    area.place(recolor(node('parasol'), ['#ffffff', '#ffd9c0', '#cfeaf5', '#fff0b8'][i]), x, Y, z, turn);
    area.post(x, z, 0.7);
  });
  area.bench({ id: 'philippines-shade', label: '파라솔 아래 앉기', seats: [[-28.38, -4.02], [-29.62, -4.02]], y: Y + 0.39, heading: Math.PI, distance: 4.6 });
  area.many(bush(prop, ['#e8608a', '#5f9148', '#f29ab0']), [[-22.6, Y, 9, 0], [4.6, Y, 10.4, 1], [4.8, Y, 25, 2, 1.3], [-23, Y, 21.6, 3, 1.2], [13, Y, 24, 1, 1.4], [-34, Y, 14, 2, 1.5]]);
  area.many(node('bougain'), [[-13.4, Y, 24.4, 0], [-4.2, Y, 24.4, 1], [17.6, Y, 19.4, 2]]);
  area.many(roundTree(prop, ['#4f7f3f', '#6b9a48', '#44703a'], '#6b4d3a', 5), scatter(area, 100, [-104, 104, 24, 94], (x, z) => within(x, z, [-40, 42, -20, 33], 1) > 0, 5));
  const rocks = new Shape();
  for (const [x, z, r] of [[-62, -46, 9], [-74, -58, 13], [-54, -64, 6], [70, -54, 10], [84, -66, 14]]) rocks.ball([x, r * 0.35, z], r, 1.25, (up) => (up > 0.55 ? '#5f8248' : '#8a8478'), 'stone', 7, 10, 0.24);
  show(area, rocks);

  // 축제 마당
  const drums = [[-14.4, 15.2], [-13.6, 15.8], [-3.6, 15.4]] as const;
  area.many(node('drum'), drums.map(([x, z]) => [x, Y, z] as const));
  for (const [x, z] of drums) area.post(x, z, 0.3);
  const poles = new Shape();
  const corners: [number, number][] = [[-20, 11], [2.4, 11], [-20, 23], [2.4, 23]];
  for (const [x, z] of corners) {
    poles.cone([x, Y, z], 0.09, 0.07, 4.6, 7, () => '#a8854e', 'wood');
    area.post(x, z, 0.25);
  }
  show(area, poles);
  bulbs(area, [[[-20, 4.9, 11], [2.4, 4.9, 11], 0.9], [[-20, 4.9, 23], [2.4, 4.9, 23], 0.9], [[-20, 4.9, 11], [-20, 4.9, 23], 0.6], [[2.4, 4.9, 11], [2.4, 4.9, 23], 0.6]], { colors: ['#ff8a5a', '#ffd257', '#6fd0c0'] });
  const flags = new Shape();
  for (const [z, shift] of [[13.6, 0], [17, 2], [20.4, 1]]) for (let k = 0; k < 22; k++) {
    const t = k / 21;
    flags.box([-20 + 22.4 * t, 4.42 - 3.2 * t * (1 - t), z], [0.62, 0.42, 0.03], ['#ff5f57', '#ffc93d', '#3fb8a8', '#f77fb0', '#5f8fe8'][(k + shift) % 5], 'fabric');
  }
  show(area, flags);
  const dancers: [number, number, number, number][] = [[-15.6, Y, 19.6, 2.8], [-12.6, Y, 20.6, 3], [-9.6, Y, 20.8, Math.PI], [-6.6, Y, 20.5, -3], [-3.4, Y, 19.4, -2.8], [-17.4, Y, 17, 2.2], [-1.4, Y, 17, -2.2]];
  crowd(area, dancers, { pose: 'cheer', bounce: 0.13, beat: 2.2, coats: ['#ff5f57', '#ffc93d', '#3fb8a8', '#f77fb0', '#ff8f3f'], seed: 4 });
  area.many(node('feather-crown'), dancers.map(([x, y, z, turn], i) => [x, y + 1.02, z, turn, 0.62 + 0.04 * (i % 3)] as const), false);
  crowd(area, [[-16.6, Y, 12.4, 0.6], [-4.4, Y, 12.6, -0.3], [-2.6, Y, 13, -0.6], [14.6, Y, 6.2, 2.4], [20, Y, 8, -2.7], [-31, Y, -8, 2.9], [30, Y, -8, -2.8], [29, Y, -8.4, 2.9]], { bounce: 0.03, beat: 0.8, seed: 12, coats: ['#f4efe4', '#3fb8a8', '#ffb35c', '#f77fb0'] });
  streetLamps(area, [[-24, 9], [5.4, 9], [12, 9.6], [24, 8]], { color: '#ffd29a' });
  gateway(area, 6.4, 14.6, Math.PI + 0.9, Y);
  const confetti = falling(area, 'confetti', 280);
  confetti.level = 0;

  const colors: Record<string, string> = { '노을 빨강': '#ff8f7a', '바다 초록': '#8fe8d0', '해바라기 노랑': '#ffe08a' };
  let feather = '#ffffff';
  const crowns = headwear(area, () => recolor(node('feather-crown'), feather), { y: 1.26, scale: 0.86 });
  area.doing({
    id: 'philippines/dance',
    label: '축제 마당에서 춤추기',
    at: [-9, Y, 14.2],
    reach: 2.6,
    places: [
      { at: [-9.6, Y, 15.8], heading: Math.PI },
      { at: [-8.4, Y, 15.8], heading: Math.PI },
    ],
    view: { eye: [-7.6, 1.9, 10.4], look: [-9, 1.45, 17] },
    line: '북소리가 가슴까지 둥둥 울려요.',
    steps: [
      { label: '깃털 관 고르기', game: choose('어떤 색 깃털로 할까요?', [{ name: '노을 빨강', color: '#ff8f7a' }, { name: '바다 초록', color: '#8fe8d0' }, { name: '해바라기 노랑', color: '#ffe08a' }]), line: (result) => `${result} 깃털이 머리 위에서 활짝 펴졌어요.`, sound: 'ornament', wait: 1.8, run: (result) => { feather = colors[result] ?? '#ffffff'; crowns.on(); } },
      { label: '북 치기', game: rhythm({ title: '축제의 북', guide: '내려오는 점에 맞춰 두드려요.', lanes: 3, notes: Array.from({ length: 18 }, (_, k): [number, number, number] => [1.2 + k * 0.42 + (k % 4 === 3 ? 0.12 : 0), [0, 0, 1, 2][k % 4], [110, 110, 147, 196][k % 4]]) }), line: (result) => `${result.split('/')[0]}번 맞췄어요. 북잡이 아저씨가 윙크했어요.`, clip: 'push', sound: 'thud' },
      { label: '발 구르며 돌기', line: '앞으로 두 발, 뒤로 한 발. 다 같이 외쳐요!', clip: 'cheer', sound: 'cheer', hearts: true, wait: 3.4, view: { eye: [-11.6, 1.2, 12], look: [-8.8, 1.6, 17] }, run: () => (confetti.level = 1) },
      { label: '한 곡 더 추기', line: '모르는 사람들과 손을 잡고 원을 그려요.', clip: 'wave', wait: 3, view: { eye: [-9, 3.6, 8.6], look: [-9, 1.2, 17.4] } },
    ],
    finish: '깃털 관은 기념으로 가져가래요.',
    reset: () => {
      crowns.off();
      confetti.level = 0;
    },
  });

  const boat = node('outrigger');
  const wake = createWake(4, 18);
  wake.position.z = -4;
  boat.add(wake);
  area.add(
    new Ride(area, {
      id: 'philippines/beach',
      label: '돛배 타고 나가기',
      at: [2, Y, -11.6],
      reach: 3,
      exit: { at: [2, Y, -10.8], heading: 0 },
      vehicle: boat,
      path: [[2, 0, -21], [4, 0, -30], [22, 0, -46], [44, 0, -48], [40, 0, -72], [6, 0, -78], [-34, 0, -64], [-38, 0, -44], [-16, 0, -34], [-4, 0, -24]],
      seconds: 56,
      seats: [
        { at: [0.95, 0.74, 0.8], heading: 0.25 },
        { at: [-0.95, 0.74, 0.8], heading: -0.25 },
      ],
      sway: (time) => [0.09 * Math.sin(time * 1.0), 0.04 * Math.sin(time * 0.8)],
      line: '물이 얕아서 무릎까지 걸어 들어가 올라탔어요.',
      start: '돛 펴기',
      views: [
        { until: 0.18, eye: [9.5, 3.2, 8.5], look: [0, 1.8, 0] },
        { until: 0.45, eye: [0.4, 2.1, 5], look: [0, 1.05, 0.4] },
        { until: 0.68, eye: [-0.3, 2.5, -3.2], look: [0, 1.4, 6] },
        { until: 0.86, eye: [3.6, 1.7, 4], look: [-0.2, 1.05, 0.5] },
        { until: 1, eye: [-9, 4.4, 7], look: [0, 1.6, 0] },
      ],
      notes: [
        { when: 0.06, line: '그물 아래로 바닷물이 휙휙 지나가요.', sound: 'whoosh' },
        { when: 0.3, line: '물보라! 발끝이 시원해요.', sound: 'pour' },
        { when: 0.55, line: '바위섬 뒤로 해가 천천히 내려가요.', sound: 'sparkle' },
        { when: 0.84, line: '해변의 북소리가 다시 들려요.', sound: 'thud' },
      ],
      tools: [{ icon: 'hand', label: '두 팔 벌리기', act: () => {}, clip: 'cheer' }],
      finish: '젖은 발에 하얀 모래가 가득 묻었어요.',
    }),
  );
};
