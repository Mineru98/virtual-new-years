import { CatmullRomCurve3, Mesh, MeshStandardMaterial, TubeGeometry, Vector3, type Object3D } from 'three';
import { tune } from '../../world/air';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { bump, fbm, smoothstep } from '../../world/noise';
import type { Area } from '../area';
import { bulbs, crowd, falling, gateway, recolor } from '../decor';
import { lump, Shape, snowyPine } from '../plants';
import { Ride } from '../ride';
import { beside, passing, scatter, show, streetLamps, within, Y } from '../scape';

/** 북쪽으로 높아지는 눈 산, 줄에 매달린 리프트, 스키 언덕과 유르트 마을 */
export default async (area: Area): Promise<void> => {
  const [camp, boats, cable] = await Promise.all([area.model('kazakh'), area.model('boats'), area.model('cablecar')]);
  const node = (name: string) => (camp.get(name) ?? boats.get(name) ?? cable.get(name)) as Object3D;
  const { prop } = area.stage.world.materials;
  const { sound } = area.stage;
  const { mix, quiz } = games(sound);

  area.hour = 9 * 60 + 40;
  area.arrive = [0, 18, Math.PI];
  area.walk = [[-34, 34, -9, 30]];
  area.floor = 'snow';
  area.snow = () => 1;
  area.flight = { from: [120, 86, -60], to: [-110, 46, 10], eye: [0, 5, 30] };

  // 산. x가 0에 가까운 골짜기로 스키 길이 내려온다.
  const slope = (x: number, z: number) => {
    const up = smoothstep(-8, -92, z);
    const side = smoothstep(26, 90, Math.abs(x));
    const run = 24 * up + 20 * smoothstep(-70, -110, z);
    const rough = (fbm(x / 30 + 3, z / 30, 4) - 0.35) * 26 * Math.max(up * smoothstep(15, 44, Math.abs(x)), side * 0.8);
    return Y + run + rough + side * 10 * smoothstep(60, -30, z) + 0.35 * fbm(x / 8, z / 8, 2) * smoothstep(-6, -20, z) * smoothstep(5, 12, Math.abs(x + 14));
  };
  area.ground({
    width: 230,
    depth: 230,
    height: slope,
    paint: (x, z, y) => {
      if (y > 27 + 6 * fbm(x / 12, z / 12, 2) && fbm(x / 7, z / 7, 3) > 0.56) return { color: '#8d94a3', layer: 'stone' };
      const track = z < -4 ? bump(x + 14, 0, 5.5) : 0;
      const walked = bump(x, 0, 3) * smoothstep(24, 18, z) + within(x, z, [-20, 20, 6, 10], 2);
      return { color: track > 0.4 ? '#dfe9f7' : walked > 0.5 ? '#ccd8e8' : '#f2f6fc', layer: 'snow' };
    },
  });

  // 산장
  const lodge: [number, number, number] = [-22, 18, Math.PI / 2 + 0.3];
  area.place(node('chalet'), lodge[0], Y, lodge[1], lodge[2]);
  area.box(...(beside(lodge, 0, -0.6).filter((_, i) => i !== 1) as [number, number]), 4.9, 3.1, lodge[2]);
  const deckAt = beside(lodge, 0, 3);
  area.deck(deckAt[0], deckAt[2], 3.9, 0.5, Y + 0.5, 0, lodge[2]);
  const stepAt = beside(lodge, -1.75, 3.95);
  area.deck(stepAt[0], stepAt[2], 0.6, 0.4, Y, 0.5, lodge[2] + Math.PI);
  area.lamp(...beside(lodge, 0, 4, Y + 2.8), { power: 9, reach: 10 });

  // 유르트 마을
  const yurt: [number, number, number] = [20, 14, -0.35];
  area.place(node('yurt'), yurt[0], Y, yurt[1], yurt[2]);
  for (let k = 0; k < 9; k++) {
    const a = yurt[2] + Math.PI * (0.18 + (k / 8) * 1.64);
    area.post(yurt[0] + Math.sin(a) * 3, yurt[1] + Math.cos(a) * 3, 0.75);
  }
  area.lamp(20, 2.2, 13.6, { power: 15, reach: 6, color: '#ffc58a', always: true });
  for (const [x, z, turn, tint] of [[29.5, 21, -0.9, '#ffe9d8'], [30, 8, -1.5, '#e2ecff'], [11.5, 25, 0.2, '#fff3d0']] as const) {
    area.place(recolor(node('yurt'), tint), x, Y, z, turn, 0.92);
    area.post(x, z, 3.1);
  }
  area.fire(14, Y + 0.12, 8.4, 0.5);
  const logs = new Shape();
  for (let k = 0; k < 6; k++) logs.cone([14 + 0.42 * Math.cos(k), Y, 8.4 + 0.42 * Math.sin(k)], 0.09, 0.06, 0.4, 6, () => '#5d4736', 'bark');
  for (const a of [0.4, 2.2, 4.1]) logs.box([14 + 1.9 * Math.cos(a), Y, 8.4 + 1.9 * Math.sin(a)], [0.5, 0.4, 1.5], '#7a5d45', 'bark', -a);
  show(area, logs);
  area.post(14, 8.4, 0.6);

  // 리프트
  const from: [number, number] = [6, -6];
  const line = (t: number) => from[1] - 78 * t;
  // 타는 곳에서는 낮고, 떠나면 곧 높아진다.
  const cableY = (z: number) => slope(8, z) + 2.72 + 3.7 * smoothstep(-5, -20, z);
  const steel = new Shape();
  for (let k = 1; k < 6; k++) {
    const z = line(k / 5);
    const y = slope(8, z);
    steel.cone([8, y - 0.6, z], 0.22, 0.16, 7.2, 9, () => '#7d8694', 'metal').box([8, y + 6.45, z], [4.6, 0.2, 0.3], '#7d8694', 'metal');
  }
  steel.box([8, Y, -3.6], [7.4, 0.2, 6.4], '#8a7a66', 'wood').box([8, Y + 4.1, -5], [7, 0.26, 5], '#b5473c', 'metal').box([8, Y + 4.36, -5], [7.2, 0.26, 5.2], '#f2f6fc', 'snow').cone([8, Y, -5.4], 0.3, 0.26, 4.1, 10, () => '#7d8694', 'metal').cone([8, Y + 2.8, -5.4], 1.9, 1.9, 0.16, 20, () => '#59616e', 'metal');
  show(area, steel);
  const wire = tune(new MeshStandardMaterial({ color: '#3f4651', roughness: 0.6, metalness: 0.4 }), undefined, 'plain');
  for (const x of [6, 10]) area.group.add(new Mesh(new TubeGeometry(new CatmullRomCurve3(Array.from({ length: 24 }, (_, k) => new Vector3(x, cableY(line(k / 23)), line(k / 23)))), 60, 0.035, 4), wire));
  area.post(8, -5.4, 0.6);
  const rope = (t: number): [number, number, number] => {
    // 0에서 1: 올라갔다가 꼭대기에서 돌아 내려온다.
    const u = t < 0.5 ? t * 2 : 2 - t * 2;
    const turn = t > 0.485 && t < 0.515 ? (t - 0.485) / 0.03 : t < 0.5 ? 0 : 1;
    const z = line(u);
    return [6 + 4 * turn, cableY(z), z];
  };
  const loop = Array.from({ length: 41 }, (_, k) => rope(k / 41));
  for (let k = 1; k < 8; k++) passing(area, area.place(node('ski-lift-chair'), 0, 0, 0), loop, 2.6, { loop: true, start: k / 8 });
  const seat = node('ski-lift-chair');
  const path = Array.from({ length: 33 }, (_, k) => rope(0.004 + (k / 32) * 0.985));
  area.add(
    new Ride(area, {
      id: 'kazakh/gondola',
      label: '리프트 타기',
      at: [6, Y, -4],
      reach: 2.6,
      exit: { at: [10, Y, -1.2], heading: 0 },
      vehicle: seat,
      path,
      seconds: 62,
      seats: [
        { at: [0.325, -2, -0.03] },
        { at: [-0.325, -2, -0.03] },
      ],
      sway: (time) => [0.02 * Math.sin(time * 1.4), 0.035 * Math.sin(time * 0.9)],
      line: '의자가 뒤에서 스르르 다가와 두 사람을 태웠어요.',
      start: '안전대 내리기',
      views: [
        { until: 0.14, eye: [4.6, -1.2, 5.6], look: [0, -1.7, 0] },
        { until: 0.3, eye: [1.1, -1.25, 2.6], look: [-0.1, -1.6, 0] },
        { until: 0.48, eye: [0.2, -0.9, -2.8], look: [0, -1.5, 6] },
        { until: 0.72, eye: [-1.6, -1.1, 2.9], look: [0.1, -1.65, 0] },
        { until: 1, eye: [2.9, -0.7, 4.4], look: [0, -1.7, 0] },
      ],
      notes: [
        { when: 0.08, line: '발끝 아래로 전나무 숲이 지나가요.', sound: 'whoosh' },
        { when: 0.32, line: '귀가 먹먹해졌어요. 침을 꿀꺽 삼켜요.' },
        { when: 0.47, line: '꼭대기예요! 산이 끝도 없이 이어져요.', sound: 'sparkle' },
        { when: 0.7, line: '내려가는 길에는 마을이 장난감처럼 보여요.' },
      ],
      tools: [{ icon: 'hand', label: '손 흔들기', act: () => {}, clip: 'wave' }],
      finish: '땅이 다시 단단하게 느껴져요.',
    }),
  );

  // 스키. 두 사람이 나란히 구불구불 내려온다.
  const skis = new Shape();
  for (const x of [-0.58, 0.58]) for (const dx of [-0.13, 0.13]) skis.box([x + dx, 0, 0.1], [0.1, 0.035, 1.55], x < 0 ? '#3f7fd0' : '#e2574a', 'metal').box([x + dx, 0.035, 0.9], [0.1, 0.05, 0.16], '#f2f6fc', 'metal');
  const plank = skis.mesh(prop);
  const steer = (t: number) => -14 + 4.6 * Math.sin(t * Math.PI * 5) * smoothstep(0, 0.12, t) * smoothstep(1, 0.86, t);
  const powder = new Shape();
  for (let k = 0; k < 7; k++) powder.ball([(k % 3) * 0.5 - 0.5, 0.05, -0.9 - k * 0.22], 0.07 + 0.015 * k, 0.8, () => '#ffffff', 'snow', 4, 7, 0.3);
  const spray = powder.mesh(prop);
  plank.add(spray);
  area.add(
    new Ride(area, {
      id: 'kazakh/ski',
      label: '스키 신기',
      at: [-14, Y, -3.4],
      reach: 3,
      exit: { at: [-14, Y, 2.6], heading: 0 },
      vehicle: plank,
      path: Array.from({ length: 25 }, (_, k) => {
        const t = k / 24;
        const z = -66 + 68 * t;
        const x = steer(t);
        return [x, Math.max(slope(x - 0.6, z), slope(x + 0.6, z), slope(x, z + 0.8)) + 0.05, z] as const;
      }),
      seconds: 24,
      seats: [
        { at: [0.58, 0.05, 0], clip: 'idle' },
        { at: [-0.58, 0.05, 0], clip: 'idle' },
      ],
      tilt: true,
      line: '리프트로 올라와서 나란히 섰어요. 발을 여덟 팔 자로!',
      start: '하나, 둘, 출발',
      views: [
        { until: 0.12, eye: [2.6, 1.9, 4.6], look: [0, 0.9, 0] },
        { until: 0.4, eye: [-0.8, 2.3, -5], look: [0.2, 0.7, 4] },
        { until: 0.75, eye: [1.6, 1.4, 4.8], look: [0, 0.85, 0] },
        { until: 1, eye: [-3.6, 2.2, 4.6], look: [0, 0.8, 0] },
      ],
      notes: [
        { when: 0.1, line: '으악, 생각보다 빨라요!', sound: 'whoosh' },
        { when: 0.38, line: '무릎을 굽히고, 가고 싶은 쪽을 봐요.', sound: 'whoosh' },
        { when: 0.66, line: '손을 놓지 않고 세 번을 돌았어요.', sound: 'whoosh' },
        { when: 0.94, line: '멈췄어요! 안 넘어졌어요!', sound: 'cheer' },
      ],
      tools: [{ icon: 'hand', label: '만세 하기', act: () => {}, clip: 'cheer' }],
      update: (_, t, moving) => {
        spray.visible = moving && t > 0.04 && t < 0.97;
        spray.scale.setScalar(0.8 + 0.4 * Math.abs(Math.sin(t * 90)));
      },
      finish: '강사님이 둘 다 합격이래요.',
    }),
  );
  spray.visible = false;

  // 차 상
  const spread = new Shape();
  const table = beside(yurt, 0, -0.35, Y + 0.43);
  for (const [dx, dz, c] of [[0.26, 0.1, '#8a4a2a'], [-0.26, 0.1, '#8a4a2a']] as const) spread.cone([table[0] + dx, table[1], table[2] + dz], 0.06, 0.08, 0.05, 12, () => '#f7f3ea', 'none').cone([table[0] + dx, table[1] + 0.045, table[2] + dz], 0.066, 0.066, 0.004, 10, () => c, 'none');
  spread.cone([table[0], table[1], table[2] - 0.12], 0.1, 0.13, 0.1, 12, () => '#c08a3c', 'metal').cone([table[0], table[1] + 0.1, table[2] - 0.12], 0.13, 0.05, 0.12, 12, () => '#c08a3c', 'metal').cone([table[0], table[1], table[2] + 0.24], 0.16, 0.18, 0.02, 14, () => '#f1e7d2', 'none');
  for (let k = 0; k < 6; k++) spread.ball([table[0] + 0.08 * Math.cos(k), table[1] + 0.05 + (k % 2) * 0.03, table[2] + 0.24 + 0.08 * Math.sin(k)], 0.05, 0.8, () => '#e0a04f', 'none', 4, 7, 0.1);
  show(area, spread);
  const steam = area.steam([[table[0], table[1] + 0.3, table[2] - 0.1, 0.2]]);
  const seatA = beside(yurt, -0.38, -1.25, Y + 0.17);
  const seatB = beside(yurt, 0.38, -1.25, Y + 0.17);
  area.doing({
    id: 'kazakh/yurt',
    label: '유르트에 들어가 차 마시기',
    at: beside(yurt, 0, 3.4) as [number, number, number],
    reach: 2.6,
    places: [
      { at: seatA, heading: yurt[2], clip: 'sit' },
      { at: seatB, heading: yurt[2], clip: 'sit' },
    ],
    view: { eye: beside(yurt, 0.7, 1.75, Y + 1.5), look: beside(yurt, -0.05, -1.3, Y + 0.72), still: true },
    line: '안은 색색의 융단으로 가득해요. 밖의 바람 소리가 뚝 끊겼어요.',
    steps: [
      { label: '차 따라 주기', line: '잔을 반만 채워요. 자주 따라 주려는 마음이래요.', item: 'cup', sound: 'pour', clip: 'reach', wait: 2 },
      { label: '차에 넣을 것 고르기', game: mix('우리 차 만들기', '두 가지를 골라요.', [{ name: '우유', color: '#fff8ea' }, { name: '꿀', color: '#f0b040' }, { name: '산딸기 잼', color: '#c83a4a' }, { name: '소금 조금', color: '#eef2f6' }], 2, '젓기'), line: (result) => `${josa(result, '이/가')} 들어가니 속까지 따뜻해요.`, clip: 'reach', wait: 2 },
      { label: '튀긴 빵 나눠 먹기', line: '폭신한 빵을 찢어 꿀에 콕 찍어요.', item: 'bun', clip: 'reach', hearts: true, wait: 2.2, view: { eye: beside(yurt, -0.9, 0.9, Y + 1.15), look: beside(yurt, 0.12, -1.25, Y + 0.72), still: true } },
      { label: '수수께끼 풀기', game: quiz({ title: '주인 할머니의 수수께끼', questions: [{ text: '열면 하늘, 닫으면 천장인 것은?', options: ['지붕의 둥근 창', '이불'] }, { text: '겨울에만 자라고 봄이면 우는 것은?', options: ['고드름', '늑대'] }, { text: '나눌수록 커지는 것은?', options: ['웃음', '빵'] }] }), line: '할머니가 껄껄 웃으며 차를 한 잔 더 주셨어요.', clip: 'cheer' },
      { label: '천장의 하늘 보기', line: '둥근 창으로 구름이 천천히 지나가요.', wait: 3, view: { eye: beside(yurt, 0.5, 0.4, Y + 0.7), look: beside(yurt, 0, -0.4, Y + 3.2), still: true } },
    ],
    finish: '문을 나서자 눈빛에 눈이 부셔요.',
  });

  const pines = [...scatter(area, 120, [-104, 104, -104, -14], (x, _, y) => Math.abs(x + 14) < 10 || Math.abs(x - 8) < 5.4 || y > 30, 31, [0.8, 1.7]), ...scatter(area, 70, [-104, 104, 4, 100], (x, z) => within(x, z, [-36, 36, -8, 32], 1) > 0, 12, [0.8, 1.7])];
  area.many(snowyPine(prop, 0.75), pines);
  area.many(lump(prop, '#f0f5fc', 'snow', 0.5), [[-31, Y, 6, 0, 2], [-8, Y, 24, 1, 1.4], [30, Y, -4, 2, 2.2], [-27, Y, -4, 3, 1.8], [6, Y, 27, 0, 1.6]]);
  crowd(area, [[-19.4, Y, -2.4, 0.6], [-18.4, Y, -2.8, -0.4], [2.4, Y, -2.2, 2.9], [1.4, Y, -1.8, 2.6], [12.6, Y, 10.4, 2.4], [16.2, Y, 9.6, -2], [-13, Y, 12, 0.4], [9, Y, 14, 2]], { hats: true, bounce: 0.02, beat: 0.8 });
  streetLamps(area, [[-4, 5], [4, 12], [-12, 10], [24, 6]], {});
  bulbs(area, [[[12, 4.2, 20], [20, 5, 19], 0.6], [[20, 5, 19], [28, 4.2, 16], 0.6]], { colors: ['#ff8a5a', '#ffd257', '#6fb0ff'] });
  gateway(area, -6.4, 19, Math.PI - 0.7, Y);
  const snow = falling(area, 'snow', 220);
  snow.level = 0.3;
  area.onUpdate((_, time) => (steam.rotation.y = time * 0.1));
};
