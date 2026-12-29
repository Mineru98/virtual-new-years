import { CatmullRomCurve3, Group, Mesh, MeshStandardMaterial, TubeGeometry, Vector3, type Object3D } from 'three';
import { createWake } from '../../travel/vehicles';
import { tune } from '../../world/air';
import type { Point } from '../area';
import { bulbs, recolor } from '../decor';
import { Shape } from '../plants';
import { Ride } from '../ride';
import { beside, show } from '../scape';
import { E, N, shuttle, W, type Outside } from './ground';

/** 케이블카의 두 역. 바람 언덕과 별 언덕을 잇는다. */
export const CABLE = { low: [-124, 2], high: [-212, -52] } as const;
export const RAIL = { x: 12, north: -150, south: 146, station: 14, bike: -34 } as const;
/** 바다 위로 난 나무다리의 끝에 있는 정자 */
export const PIER = { x: 104, z: 92, from: 60, y: 1.55 } as const;

export async function travel(out: Outside): Promise<void> {
  const { area, g, zone } = out;
  const { stage } = area;
  const { sound, world } = stage;
  const { prop } = world.materials;
  const [cable, rail, boats] = await Promise.all([area.model('cablecar'), area.model('train'), area.model('boats')]);

  // 케이블카
  {
    const [ax, az] = CABLE.low;
    const [bx, bz] = CABLE.high;
    const turn = Math.atan2(bx - ax, bz - az);
    const long = Math.hypot(bx - ax, bz - az);
    const base = [g(ax, az), g(bx, bz)];
    const towers = [0.2, 0.5, 0.79].map((t) => ({ t: t * long, x: ax + (bx - ax) * t, z: az + (bz - az) * t }));
    // 줄의 높이: 역에서는 낮고, 기둥마다 높아진다.
    const marks: [number, number][] = [[-3, base[0] + 4.32], [3.5, base[0] + 4.32], ...towers.map(({ t, x, z }): [number, number] => [t, g(x, z) + 10.25]), [long - 3.5, base[1] + 4.32], [long + 3, base[1] + 4.32]];
    const lines = [1, -1].map((side) => new CatmullRomCurve3(marks.map(([d, y]) => new Vector3(...beside([ax, az, turn], 1.9 * side, d, y))), false, 'centripetal'));
    const arc = (center: number, y: number, from: number): Point[] => Array.from({ length: 5 }, (_, k) => {
      const a = from + ((k + 1) / 6) * Math.PI;
      return beside([ax, az, turn], Math.cos(a) * 1.9, center + Math.sin(a) * 1.9, y);
    });
    const points = (curve: CatmullRomCurve3, flip: boolean): Point[] => {
      const list = curve.getSpacedPoints(26).slice(1, -1).map(({ x, y, z }): Point => [x, y, z]);
      return flip ? list.reverse() : list;
    };
    const path = [...points(lines[0], false), ...arc(long + 0.75, base[1] + 4.32, 0), ...points(lines[1], true), ...arc(-0.75, base[0] + 4.32, Math.PI)];
    const loop = new CatmullRomCurve3(path.map((point) => new Vector3(...point)), true, 'centripetal');
    const wire = tune(new MeshStandardMaterial({ color: '#30363f', roughness: 0.6, metalness: 0.4 }), undefined, 'plain');
    area.group.add(new Mesh(new TubeGeometry(loop, 130, 0.03, 4, true), wire));
    area.many(cable.get('cable-tower'), towers.map(({ x, z }) => [x, g(x, z) - 0.5, z, turn] as const));
    for (const { x, z } of towers) area.post(x, z, 0.8);
    for (const [k, [x, z, heading]] of ([[ax, az, turn], [bx, bz, turn + N]] as const).entries()) {
      area.place(cable.get('cable-station'), x, base[k], z, heading);
      area.deck(x, z + 0, 3.6, 2.8, base[k] + 0.4, 0, heading);
      for (const s of [-1, 1]) {
        const [dx, , dz] = beside([x, z, heading], s * 1.2, 3.35);
        area.deck(dx, dz, 1.4, 0.5, base[k], 0.4, heading + N);
        const [px, , pz] = beside([x, z, heading], s * 3.7, -2.4);
        area.post(px, pz, 0.3);
      }
      const [wx, , wz] = beside([x, z, heading], 0, -0.75);
      area.post(wx, wz, 0.8);
      area.lamp(...beside([x, z, heading], 0, 1, base[k] + 3), { power: 9, reach: 10 });
    }
    const cabin = cable.get('cable-cabin') as Object3D;
    const tints = ['#ffffff', '#ffd8a8', '#a8dcf0', '#ffc0cc', '#c8f0c0'];
    const others = tints.slice(1).map((tint) => area.place(recolor(cabin, tint), 0, 0, 0));
    const at = new Vector3();
    const way = new Vector3();
    area.add(
      new Ride(area, {
        id: 'cable',
        label: '케이블카 타기',
        at: beside([ax, az, turn], 2.9, 1.2, base[0] + 0.4),
        reach: 2.6,
        exit: { at: beside([ax, az, turn], 3.1, 1.4, base[0] + 0.4), heading: turn },
        vehicle: cabin,
        path,
        loop: true,
        seconds: 74,
        seats: [
          { at: [0.33, -3.33, -0.42] },
          { at: [-0.33, -3.33, -0.42] },
        ],
        sway: (time) => [0, 0.03 * Math.sin(time * 1.1)],
        line: '덜컹, 문이 닫혔어요. 둘만의 작은 방이에요.',
        start: '올라가기',
        views: [
          { until: 0.1, eye: [3.4, -2.2, 5.4], look: [0, -2.8, -0.2] },
          { until: 0.27, eye: [0.62, -2.2, 0.84], look: [-0.06, -2.75, -0.5] },
          { until: 0.44, eye: [-0.1, -1.95, -0.92], look: [0.1, -2.75, 3] },
          { until: 0.56, eye: [-6.5, -0.6, 7.5], look: [0, -2.4, 0] },
          { until: 0.8, eye: [-0.66, -2.2, 0.82], look: [0.06, -2.75, -0.5] },
          { until: 1, eye: [4.8, -1, 8.5], look: [0, -2.6, 0] },
        ],
        notes: [
          { when: 0.06, line: '발밑으로 양 농장이 작아져요.', sound: 'whoosh' },
          { when: 0.24, line: '귀가 먹먹해요. 침을 꿀꺽!' },
          { when: 0.42, line: '저기 천문대의 둥근 지붕이 보여요.', sound: 'sparkle' },
          { when: 0.54, line: '꼭대기 역이에요. 바다까지 한눈에 들어와요.', sound: 'bell' },
          { when: 0.8, line: '내려가는 줄이 살랑살랑 흔들려요.' },
        ],
        tools: [{ icon: 'hand', label: '손 흔들기', act: () => {}, clip: 'wave' }],
        update: (_, t, moving) => {
          const run = moving ? t : 0;
          others.forEach((group, k) => {
            const u = (run + (k + 1) / tints.length) % 1;
            loop.getPointAt(u, at);
            loop.getTangentAt(u, way);
            group.position.copy(at);
            group.rotation.y = Math.atan2(way.x, way.z);
          });
        },
        finish: '문이 열리자 찬 공기가 상쾌해요.',
      }, 'cable'),
    );
  }

  // 해안 열차와 레일바이크가 함께 쓰는 선로
  const { x: rx, north, south, station: stop, bike } = RAIL;
  const height = (z: number): number => {
    let sum = 0;
    for (let k = -4; k <= 4; k++) sum += g(rx, z + k * 5);
    return sum / 9 + 0.16;
  };
  const pieces: [number, number, number, number][] = [];
  const bed = new Shape();
  for (let z = north; z <= south; z += 4) {
    pieces.push([rx, height(z), z, 0]);
    bed.box([rx, height(z) - 0.9, z], [2.7, 0.9, 4.04], '#8a857c', 'stone');
  }
  // 멀리 있는 조각은 그리지 않도록 나누어 놓는다.
  for (let k = 0; k < pieces.length; k += 25) {
    const some = pieces.slice(k, k + 25);
    zone(rx, some[Math.floor(some.length / 2)][2], 170, () => area.many(rail.get('rail'), some, false));
  }
  show(area, bed);

  const plat = [rx - 3.12, stop, E] as const;
  const top = height(stop) + 0.55;
  zone(rx, stop, 190, () => {
    area.place(rail.get('station'), plat[0], height(stop), plat[1], E);
    bulbs(area, [[[plat[0], top + 2.1, stop - 3.6], [plat[0], top + 2.1, stop + 3.6], 0.12]], { colors: ['#ffd89a'] });
  });
  area.deck(plat[0], plat[1], 6, 1.5, top, 0, E);
  area.deck(plat[0], stop + 6.75, 0.95, 0.8, height(stop) - 0.05, 0.6, N);
  area.box(plat[0] - 1.45, stop, 0.1, 5.8);
  area.lamp(plat[0], top + 2.2, stop, { power: 10, reach: 10 });
  const train = rail.get('train') as Object3D;
  area.add(
    new Ride(area, {
      id: 'train',
      label: '해안 열차 타기',
      at: [plat[0] + 0.7, top, stop],
      reach: 2.4,
      exit: { at: [plat[0] + 0.6, top, stop], heading: W },
      vehicle: train,
      path: Array.from({ length: 33 }, (_, k): Point => [rx, height(stop + k * 3.9), stop + k * 3.9]),
      pace: shuttle,
      seconds: 78,
      seats: [
        { at: [0.12, 1.12, 0.67], heading: E },
        { at: [0.12, 1.12, 1.33], heading: E },
      ],
      sway: (time) => [0.012 * Math.sin(time * 7), 0.006 * Math.sin(time * 3.1)],
      line: '의자가 바다를 보고 있어요. 창틀에 귤을 올려 뒀어요.',
      start: '출발 신호 보내기',
      views: [
        { until: 0.1, eye: [6.4, 2.6, 6.4], look: [0, 1.7, 0.6] },
        { until: 0.3, eye: [-1.05, 2.3, 1.0], look: [3.4, 1.7, 1.02] },
        { until: 0.46, eye: [3.3, 2.05, 1.7], look: [0, 1.7, 1.0] },
        { until: 0.6, eye: [9.5, 3.4, -7], look: [0, 1.7, 0.6] },
        { until: 0.82, eye: [1.1, 2.15, -0.45], look: [0.1, 1.68, 1.15] },
        { until: 1, eye: [5.6, 2.4, -4.4], look: [0, 1.6, 0.8] },
      ],
      notes: [
        { when: 0.03, line: '뿌우! 열차가 천천히 미끄러져요.', run: () => sound.horn() },
        { when: 0.18, line: '창 하나가 통째로 바다예요. 말수가 줄어요.', sound: 'sparkle' },
        { when: 0.34, line: '이어폰을 한쪽씩 나눠 꼈어요. 이 노래, 누가 골랐죠?' },
        { when: 0.5, line: '끝 역이에요. 이번에는 거꾸로 달려요.', sound: 'bell' },
        { when: 0.72, line: '귤껍질 냄새와 햇볕. 꾸벅꾸벅 졸려요.' },
      ],
      tools: [{ icon: 'hand', label: '창밖에 손 흔들기', act: () => {}, clip: 'wave' }],
      finish: '바다만 보고 왔는데 하루가 꽉 찼어요.',
    }, 'train'),
  );

  zone(rx, bike, 150, () => {
    const shed = new Shape();
    shed.box([rx - 3.2, height(bike) - 0.2, bike], [2.6, 0.45, 4], '#a8835c', 'wood').box([rx - 3.9, height(bike) + 0.25, bike - 1.4], [0.9, 1.0, 0.7], '#5f8f9a', 'wood');
    for (const s of [-1, 1]) shed.cone([rx - 4.3, height(bike) + 0.25, bike + s * 1.8], 0.05, 0.05, 2.3, 7, () => '#6a4a34', 'wood').cone([rx - 2.2, height(bike) + 0.25, bike + s * 1.8], 0.05, 0.05, 2.3, 7, () => '#6a4a34', 'wood');
    shed.box([rx - 3.2, height(bike) + 2.55, bike], [2.9, 0.1, 4.4], '#e2574a', 'fabric');
    show(area, shed);
  });
  area.deck(rx - 3.2, bike, 1.3, 2, height(bike) + 0.25);
  const pedal = rail.get('railbike') as Object3D;
  const far = north + 6;
  const there = Array.from({ length: 27 }, (_, k): Point => {
    const z = bike + ((far - bike) * k) / 26;
    return [rx, height(z), z];
  });
  area.add(
    new Ride(area, {
      id: 'railbike',
      label: '철길 자전거 타기',
      at: [rx - 2.6, height(bike) + 0.25, bike],
      reach: 2.4,
      vehicle: pedal,
      // 끝의 회전판에서 자전거를 돌려 되돌아온다.
      path: [...there, [rx + 0.5, height(far), far - 0.9], [rx + 0.9, height(far), far - 0.2], ...[...there].reverse().slice(1)],
      seconds: 66,
      seats: [
        { at: [0.33, 0.87, -0.05] },
        { at: [-0.33, 0.87, -0.05] },
      ],
      sway: (time) => [0.01 * Math.sin(time * 9), 0.006 * Math.sin(time * 4.3)],
      line: '페달이 네 개. 한 사람만 쉬면 금방 들켜요.',
      start: '페달 밟기',
      views: [
        { until: 0.12, eye: [3.4, 1.9, 4.4], look: [0, 1.2, 0] },
        { until: 0.32, eye: [-0.9, 1.8, 2.7], look: [0.05, 1.25, 0] },
        { until: 0.46, eye: [0.5, 2.6, -3.6], look: [0, 1.1, 4] },
        { until: 0.6, eye: [4.8, 2.6, 2.4], look: [0, 1.1, 0] },
        { until: 0.84, eye: [1.1, 1.75, 2.6], look: [-0.05, 1.25, 0] },
        { until: 1, eye: [-4.4, 2.4, 3.8], look: [0, 1.1, 0] },
      ],
      notes: [
        { when: 0.05, line: '으쌰, 으쌰. 생각보다 무거워요!', sound: 'clack' },
        { when: 0.22, line: '속도가 붙었어요. 바람이 짭짤해요.', sound: 'whoosh' },
        { when: 0.4, line: '지금 안 밟는 사람, 누구예요?' },
        { when: 0.52, line: '회전판에서 빙글. 이제 돌아가요.', sound: 'thud' },
        { when: 0.86, line: '허벅지가 후끈후끈해요.' },
      ],
      tools: [{ icon: 'hand', label: '만세 하기', act: () => {}, clip: 'cheer' }, { icon: 'horn', label: '따르릉', act: () => sound.bell(0.5) }],
      finish: '다리가 풀렸으니 붕어빵 하나씩 먹어야겠어요.',
    }),
  );

  // 바다 위의 나무다리와 정자
  const { x: px, z: pz, from, y: deckY } = PIER;
  area.deck((from + px) / 2, pz, 1.55, (px - from) / 2 + 0.4, deckY, 0, E);
  area.deck(from - 1.4, pz, 1.55, 1.2, g(from - 2.4, pz) - 0.02, deckY - g(from - 2.4, pz) + 0.04, E);
  area.deck(px, pz, 4, 4, deckY + 0.02);
  zone(84, pz, 230, () => {
    const wood = new Shape();
    for (let x = from - 2.2; x < px - 3.6; x += 0.62) wood.box([x, x < from ? g(from - 2.4, pz) + (deckY - g(from - 2.4, pz)) * Math.max(0, (x - from + 2.6) / 2.6) - 0.12 : deckY - 0.12, pz], [0.58, 0.12, 3.1], ['#a8835c', '#b48f66', '#9c7852'][Math.round(x * 3) % 3], 'wood');
    for (let x = from; x < px - 3; x += 4) for (const s of [-1, 1]) wood.cone([x, -3, pz + s * 1.4], 0.14, 0.12, deckY + 2.9, 7, () => '#6a4a34', 'wood').box([x, deckY, pz + s * 1.5], [0.12, 0.95, 0.12], '#7a4a34', 'wood');
    for (const s of [-1, 1]) for (const h of [0.5, 0.92]) wood.box([(from + px - 3.6) / 2, deckY + h, pz + s * 1.5], [px - 3.6 - from, 0.07, 0.08], '#8a5a3c', 'wood');
    // 정자
    wood.box([px, deckY - 0.12, pz], [8.2, 0.14, 8.2], '#a8835c', 'wood');
    for (const a of [-3.6, 3.6]) for (const b of [-3.6, 3.6]) wood.cone([px + a, -3, pz + b], 0.2, 0.18, deckY + 2.9, 8, () => '#6a4a34', 'wood').cone([px + a, deckY, pz + b], 0.15, 0.14, 2.9, 10, () => '#a8402f', 'wood');
    for (const s of [-1, 1]) wood.box([px, deckY + 2.8, pz + s * 3.6], [7.6, 0.24, 0.2], '#3f7a68', 'wood').box([px + s * 3.6, deckY + 2.8, pz], [0.2, 0.24, 7.6], '#3f7a68', 'wood');
    for (let k = 0; k < 7; k++) {
      const w = 10.2 - k * 1.36;
      wood.box([px, deckY + 3.02 + k * 0.3 + 0.05 * k * k * 0.4, pz], [w, 0.34 + 0.02 * k, w], k % 2 ? '#434c52' : '#4b555c', 'shingle');
    }
    wood.ball([px, deckY + 5.9, pz], 0.3, 1.3, () => '#c9a24a', 'metal', 6, 10, 0);
    show(area, wood);
    bulbs(area, [[[from, deckY + 1.0, pz - 1.5], [px - 4, deckY + 1.0, pz - 1.5], 0.2], [[from, deckY + 1.0, pz + 1.5], [px - 4, deckY + 1.0, pz + 1.5], 0.2]], { colors: ['#ffd89a', '#ffe9c4'] });
  });
  for (const s of [-1, 1]) area.lamp(px + s * 2, deckY + 2.5, pz, { power: 12, reach: 11 });

  // 달 모양 배
  const moon = new Group();
  moon.add(boats.get('moon-boat') as Object3D);
  const halo = new Shape();
  halo.ball([1.3, 1.32, 0], 0.16, 1, () => '#fff0b8', 'none', 6, 9, 0);
  moon.add(halo.glow(prop, 1));
  const ring = (cx: number, cz: number, r: number, from0: number): Point[] => Array.from({ length: 13 }, (_, k): Point => [cx + Math.cos(from0 + (k / 12) * N * 2) * r, 0, cz + Math.sin(from0 + (k / 12) * N * 2) * r]);
  area.add(
    new Ride(area, {
      id: 'moonboat',
      label: '달 모양 배 타기',
      at: [px, deckY, pz + 3.2],
      reach: 2,
      exit: { at: [px, deckY, pz + 2.6], heading: N },
      vehicle: moon,
      path: [[px, 0, pz + 5.6], ...ring(px + 4, pz + 27, 16, -1.9).slice(1, -1), [px - 1, 0, pz + 8]],
      seconds: 60,
      seats: [
        { at: [0.34, 0.3, -0.16] },
        { at: [-0.34, 0.3, -0.16] },
      ],
      sway: (time) => [0.05 * Math.sin(time * 1.2), 0.05 * Math.sin(time * 0.9)],
      line: '초승달에 걸터앉았어요. 별 하나가 머리 위에 매달려 있어요.',
      start: '물 위로 나가기',
      views: [
        { until: 0.16, eye: [2.6, 1.7, 4.4], look: [0, 0.9, 0] },
        { until: 0.42, eye: [-1.2, 1.3, 2.9], look: [0.05, 0.85, -0.1] },
        { until: 0.64, eye: [5.6, 2.6, 6.6], look: [0, 1, 0] },
        { until: 0.86, eye: [1.3, 1.25, 2.8], look: [-0.05, 0.85, -0.1] },
        { until: 1, eye: [-4.4, 2.4, 5.4], look: [0, 0.9, 0] },
      ],
      notes: [
        { when: 0.04, line: '하늘이 어두워지자 배에 불이 켜졌어요.', sound: 'sparkle', run: () => stage.setClock(19 * 60 + 30, 1) },
        { when: 0.3, line: '노를 젓지 않아도 살살 떠가요.', sound: 'pour' },
        { when: 0.55, line: '물에 비친 정자가 하나 더 있어요.' },
        { when: 0.8, line: '이대로 달까지 가도 좋겠어요.' },
      ],
      tools: [{ icon: 'hand', label: '별 만지기', act: () => sound.sparkle(), clip: 'reach' }],
      finish: '내렸는데도 땅이 조금 출렁여요.',
    }),
  );

  // 유람선
  const ferry = new Group();
  ferry.add(boats.get('long-boat') as Object3D);
  const wake = createWake(3, 16);
  wake.position.z = -5;
  ferry.add(wake);
  area.add(
    new Ride(area, {
      id: 'cruise',
      label: '작은 유람선 타기',
      at: [px, deckY, pz - 3.2],
      reach: 2,
      exit: { at: [px, deckY, pz - 2.6], heading: 0 },
      vehicle: ferry,
      path: [[px, 0, pz - 6.2], [px + 6, 0, pz - 18], [px + 10, 0, 40], [100, 0, 6], [94, 0, -26], [112, 0, -44], [138, 0, -20], [142, 0, 40], [134, 0, 100], [124, 0, 118], [114, 0, 108], [112, 0, 92], [px + 3, 0, pz - 8]],
      seconds: 78,
      seats: [
        { at: [0.33, 0.385, 0] },
        { at: [-0.33, 0.385, 0] },
      ],
      sway: (time) => [0.05 * Math.sin(time * 1.1), 0.03 * Math.sin(time * 0.8)],
      line: '선장님이 담요를 하나 건네줬어요. 하나면 충분하대요.',
      start: '닻 올리기',
      views: [
        { until: 0.12, eye: [4.6, 2.4, 6.2], look: [0, 1.1, 0] },
        { until: 0.36, eye: [-1.1, 1.55, 2.9], look: [0.1, 0.95, 0] },
        { until: 0.56, eye: [0.2, 1.7, -2.5], look: [0, 1.0, 5] },
        { until: 0.8, eye: [1.2, 1.5, 2.8], look: [-0.1, 0.95, 0] },
        { until: 1, eye: [-7, 3.6, 7], look: [0, 1.1, 0] },
      ],
      notes: [
        { when: 0.05, line: '통통통통. 갈매기가 따라와요.', run: () => sound.horn() },
        { when: 0.3, line: '해변의 모닥불이 점처럼 작아졌어요.', sound: 'pour' },
        { when: 0.5, line: '뱃머리에 앉으니 섬이 한눈에 들어와요.', sound: 'sparkle' },
        { when: 0.78, line: '담요 속에서 손을 꼭 잡았어요.' },
      ],
      tools: [{ icon: 'hand', label: '손 흔들기', act: () => {}, clip: 'wave' }],
      update: (_, _t, moving) => (wake.visible = moving),
      finish: '정자에 다시 닿았어요. 콧등이 빨개요.',
    }),
  );
}
