import { BoxGeometry, BufferGeometry, CircleGeometry, Color, ConeGeometry, CylinderGeometry, DoubleSide, Group, InstancedMesh, LatheGeometry, Mesh, MeshStandardMaterial, Object3D, ShaderMaterial, SphereGeometry, Vector2, Vector3, BackSide, AdditiveBlending, type Material } from 'three';
import type { Sound } from '../../core/sound';
import { h } from '../../ui/dom';
import { games, type MiniGame } from '../../ui/games';
import { josa } from '../../ui/josa';
import { sheet } from '../../ui/sheets';
import { air, hazeChunk, outputChunk, skyChunk, tune } from '../../world/air';
import type { Area } from '../area';

const N = Math.PI;
const S = 0;
const E = Math.PI / 2;
const W = -Math.PI / 2;

/** 모델에서 복제용 물건을 하나씩 떨어뜨려 둔 자리(m) */
const STOCK = { crab: 20, oyster: 21.5, cap: 23, set: 24.5, cockle: 27.5, kettle: 29, curtain: 33.5, wave: 36.5, diver: 39.5, harbor: 60, boat: 90 } as const;

const TABLE = { x: -0.3, y: 0.6, z: -2.95 };
const GRILL = { x: -4.35, y: 0.56, z: 0.75 };
const SOUP = { x: -4.2, y: 0.58, z: 3.2 };
const BAR = { x: 4.7, y: 0.58, z: -3.35 };
const POT = { x: -5.05, y: 1.335, z: -3.88 };
const STAGE = { x: 5.5, y: 0.38, z: 1.6 };

const plain = (color: string, roughness = 0.5, more: Partial<{ metalness: number; transparent: boolean; opacity: number; side: 0 | 1 | 2 }> = {}): MeshStandardMaterial => tune(new MeshStandardMaterial({ color, roughness, ...more }), undefined, 'plain');

const ease = (t: number): number => {
  const k = Math.max(0, Math.min(1, t));
  return k * k * (3 - 2 * k);
};

/** 항구 밥집: 제철 음식 한 상, 굴 굽기, 막걸리와 감와인, 해장국, 해녀 이야기 공연 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-eatery');
  const part = (name: string) => nodes.get(name) as Object3D;
  for (const [name, x] of Object.entries(STOCK)) part(name).position.x -= x;
  area.group.add(part('eatery'));
  const { sound } = area.stage;
  const { choose, timing, mix, write, rhythm } = games(sound);

  area.arrive = [0.2, 2.4, N];
  area.walk = [[-6.15, 6.15, -4.65, 4.65]];
  area.cage = [[-6.1, 6.1, -4.6, 4.6, 3.3]];
  area.box(-5.05, -4.0, 1.35, 0.9);
  area.box(TABLE.x, -3.25, 1.08, 0.86);
  area.box(1.98, -3.85, 0.58, 0.22);
  area.post(GRILL.x, GRILL.z, 0.74);
  area.post(GRILL.x - 0.95, GRILL.z - 0.44, 0.2);
  area.post(GRILL.x - 0.95, GRILL.z + 0.44, 0.2);
  area.post(GRILL.x + 0.82, GRILL.z + 0.72, 0.25);
  area.post(GRILL.x + 0.3, GRILL.z - 1.05, 0.2);
  area.post(-6.02, 1.95, 0.28);
  area.box(SOUP.x, 3.52, 0.83, 0.72);
  area.box(BAR.x, -3.66, 0.88, 0.72);
  area.post(5.95, -2.2, 0.38);
  area.post(5.98, -1.45, 0.3);
  area.post(5.4, -1.75, 0.24);
  area.box(5.58, STAGE.z, 0.85, 2.14);
  area.box(3.05, STAGE.z, 0.23, 0.86);
  area.box(3.3, 4.42, 1.14, 0.45);
  area.box(-1.65, 4.3, 0.9, 0.4);

  // 창밖의 바다와 항구
  const outside = view();
  const dressed = (node: Object3D): Object3D => {
    node.traverse((child) => {
      if (!(child instanceof Mesh)) return;
      child.material = outside.stuff;
      child.castShadow = child.receiveShadow = false;
    });
    return node;
  };
  area.group.add(outside.sea, dressed(part('harbor')));
  dressed(part('boat'));
  const boats = [
    area.place(part('boat'), -3.4, -1.4, -18, 0.25),
    area.place(part('boat'), 5.2, -1.4, -25, Math.PI + 0.35, 1.05),
    area.place(part('boat'), -26, -1.4, 5.5, 1.2),
  ];

  // 화덕, 찜통, 화로
  const lid = new Group();
  lid.add(part('lid'));
  area.group.add(lid);
  const boil = area.steam([[POT.x, POT.y + 0.1, POT.z, 0.3], [POT.x + 0.2, POT.y + 0.15, POT.z + 0.1, 0.22]]);
  const kitchen = area.steam([[-6.0, 0.98, -4.35, 0.14], [-4.12, 0.86, -4.4, 0.12]]);
  kitchen.visible = true;
  const embers = coals(0.33);
  area.put(embers.mesh, GRILL.x, GRILL.y - 0.034, GRILL.z);
  const haze = glow('#ff8a3c', 1.9, 1.9);
  haze.mesh.rotation.x = -Math.PI / 2;
  area.put(haze.mesh, GRILL.x, GRILL.y + 0.012, GRILL.z);
  const hearth = glow('#ff7a2e', 3.4, 2.4);
  hearth.mesh.rotation.x = -Math.PI / 2;
  area.put(hearth.mesh, POT.x, 0.012, -2.55);

  // 수조의 물고기
  const water = new Mesh(new BoxGeometry(2.1, 0.58, 0.7), plain('#8fd0dc', 0.06, { transparent: true, opacity: 0.26 }));
  water.renderOrder = 8;
  area.put(water, 3.3, 0.98, 4.42);
  const school = fishes(['#c9d3d8', '#e0a08a', '#b7c4b0', '#d9c08a', '#8fa6b8', '#e8b0a0', '#cfd6d2', '#a8b8c8', '#d8a898']);
  area.group.add(school);
  const seat = new Object3D();
  let warmth = 0.35;
  let warm = 0.35;
  area.onUpdate((dt, time) => {
    for (let i = 0; i < school.count; i++) {
      const pace = (0.32 + (i % 4) * 0.07) * (i % 2 ? 1 : -1);
      const at = time * pace + i * 2.1;
      seat.position.set(3.3 + Math.sin(at) * (0.72 + (i % 3) * 0.08), 0.84 + (i % 5) * 0.09 + Math.sin(time * 0.9 + i) * 0.02, 4.4 + Math.cos(at) * (0.12 + (i % 3) * 0.04));
      seat.rotation.set(0, Math.atan2(Math.cos(at) * 0.75 * Math.sign(pace), -Math.sin(at) * 0.14 * Math.sign(pace)) + Math.sin(time * 9 + i) * 0.09, 0);
      seat.scale.setScalar(0.85 + (i % 3) * 0.2);
      seat.updateMatrix();
      school.setMatrixAt(i, seat.matrix);
    }
    school.instanceMatrix.needsUpdate = true;
    boats.forEach((boat, i) => {
      boat.position.y = -1.44 + Math.sin(time * 0.9 + i * 2) * 0.07;
      boat.rotation.z = Math.sin(time * 0.7 + i) * 0.025;
      boat.rotation.x = Math.sin(time * 0.55 + i * 1.7) * 0.035;
    });
    warm += (warmth - warm) * (1 - Math.exp(-2.5 * dt));
    const flicker = 0.85 + 0.1 * Math.sin(time * 7.3) + 0.08 * Math.sin(time * 12.1 + 1);
    embers.heat.value = warm;
    haze.power.value = warm * flicker * 0.55;
    hearth.power.value = 0.34 * (0.9 + 0.12 * Math.sin(time * 5.1) + 0.07 * Math.sin(time * 9.7));
  });

  // 벽의 차림표
  const menu = area.canvas(5.6, 0.5, (context, w, height) => {
    const list = ['대게찜', '방어회', '꼬막무침', '굴구이', '곰치국', '황태국', '돼지국밥', '감와인'];
    const step = w / list.length;
    list.forEach((name, i) => {
      context.fillStyle = 'rgba(20, 10, 4, 0.35)';
      context.fillRect(i * step + step * 0.06 + 4, height * 0.08 + 5, step * 0.88, height * 0.84);
      context.fillStyle = ['#c79a66', '#d3a873', '#bd8e5a'][i % 3];
      context.fillRect(i * step + step * 0.06, height * 0.08, step * 0.88, height * 0.84);
      context.fillStyle = '#3a2418';
      context.textAlign = 'center';
      context.textBaseline = 'middle';
      context.font = `${height * (name.length > 3 ? 0.34 : 0.42)}px 'Gowun Batang', serif`;
      context.fillText(name, (i + 0.5) * step, height * 0.53);
    });
  }, { clear: true, detail: 180 });
  area.put(menu.mesh, TABLE.x, 3.07, -4.868, S);

  feast();
  oysters();
  tasting();
  soups();
  show();

  area.bench({ id: 'eatery-window', label: '창가에서 항구 보기', seats: [[1.62, -3.8], [2.34, -3.8]], y: 0.42, heading: N, view: N + 0.5, distance: 3, line: '고깃배가 물결에 흔들려요. 등대 불빛도 보여요.' });

  // ── 제철 음식 한 상 ──
  function feast(): void {
    const { x, y, z } = TABLE;
    const set = area.place(part('set'), x, y, z);
    const crabs = [area.place(part('crab'), x - 0.13, y + 0.02, z - 0.03, 0.45, 0.86), area.place(part('crab'), x + 0.14, y + 0.075, z + 0.07, -0.5, 0.86)];
    const inPot = [area.place(part('crab'), POT.x - 0.08, POT.y - 0.13, POT.z + 0.02, 0.3, 0.9), area.place(part('crab'), POT.x + 0.1, POT.y - 0.07, POT.z + 0.03, 2.6, 0.9)];
    const ring = (count: number, reach: number) => Array.from({ length: count }, (_, i) => [Math.cos(i * 2.4) * reach * Math.sqrt((i + 0.5) / count), Math.sin(i * 2.4) * reach * Math.sqrt((i + 0.5) / count)] as const);
    const cockles = area.many(part('cockle'), ring(34, 0.25).map(([a, b], i) => [x + a, y + 0.022 + 0.05 * (1 - i / 34), z + b, i * 1.7, 1.25]));
    const steamed = area.many(part('cockle'), ring(30, 0.32).map(([a, b], i) => [POT.x + a, POT.y - 0.13 + 0.03 * (i % 2), POT.z + b, i * 1.7, 1.4]));
    const slices = new Group();
    const pink = new InstancedMesh(new BoxGeometry(0.115, 0.016, 0.05), plain('#f2a593', 0.18), 24);
    const dark = new InstancedMesh(new BoxGeometry(0.116, 0.017, 0.014), plain('#a5383a', 0.22), 24);
    const spot = new Object3D();
    for (let i = 0; i < 24; i++) {
      const outer = i < 15;
      const a = (i / (outer ? 15 : 9)) * Math.PI * 2;
      const reach = outer ? 0.235 : 0.13;
      spot.position.set(x + Math.cos(a) * reach, y + (outer ? 0.042 : 0.066), z + Math.sin(a) * reach);
      spot.rotation.set(0, -a, outer ? 0.32 : 0.45, 'YXZ');
      spot.updateMatrix();
      pink.setMatrixAt(23 - i, spot.matrix);
      spot.translateZ(0.024);
      spot.updateMatrix();
      dark.setMatrixAt(23 - i, spot.matrix);
    }
    const radish = new Mesh(new SphereGeometry(0.085, 14, 8), plain('#f6f3e8', 0.8));
    radish.scale.y = 0.75;
    radish.position.set(x, y + 0.045, z);
    const leaf = new Mesh(new ConeGeometry(0.06, 0.07, 5), plain('#5f8a4a', 0.6));
    leaf.position.set(x, y + 0.125, z);
    slices.add(pink, dark, radish, leaf);
    area.group.add(slices);
    const rice = new Group();
    const mound = new Mesh(new SphereGeometry(0.17, 20, 10), tune(new MeshStandardMaterial({ color: '#dd7f3a', roughness: 0.55 }), undefined, 'plain'));
    mound.scale.y = 0.42;
    const yolk = new Mesh(new SphereGeometry(0.05, 14, 8), plain('#f6b52e', 0.12));
    yolk.scale.y = 0.6;
    yolk.position.y = 0.07;
    const white = new Mesh(new SphereGeometry(0.1, 16, 8), plain('#fbf6ea', 0.3));
    white.scale.y = 0.16;
    white.position.y = 0.063;
    rice.add(mound, white, yolk);
    for (let i = 0; i < 12; i++) {
      const seaweed = new Mesh(new BoxGeometry(0.04, 0.004, 0.008), plain('#22301f', 0.8));
      seaweed.position.set(Math.cos(i * 2.4) * 0.125, 0.05, Math.sin(i * 2.4) * 0.125);
      seaweed.rotation.y = i;
      rice.add(seaweed);
    }
    rice.position.set(x, y + 0.03, z);
    area.group.add(rice);
    const hot = area.steam([[x - 0.1, y + 0.12, z, 0.2], [x + 0.15, y + 0.12, z + 0.05, 0.16]]);

    let order = '';
    let open = 0;
    let goal = 0;
    /** 접시에 남은 정도. 0이면 빈 접시이다. */
    const serve = (left: number) => {
      crabs[0].visible = order === '대게' && left > 0;
      crabs[1].visible = order === '대게' && left > 0.6;
      slices.visible = order === '방어' && left > 0;
      pink.count = dark.count = Math.round(24 * left);
      cockles.visible = order === '꼬막' && left > 0;
      count(cockles, left);
    };
    const clear = () => {
      order = '';
      goal = 0;
      serve(0);
      for (const thing of [set, rice, hot, steamed, ...inPot]) thing.visible = false;
      warmth = 0.35;
    };
    clear();
    const table = { eye: [0.55, 1.62, -0.98], look: [x, 0.68, -3.14] } as const;
    area.doing({
      id: 'eatery/feast',
      label: '창가 상에서 제철 음식 먹기',
      at: [x, 0, -1.95],
      places: [
        { at: [x + 0.37, 0.45, -3.76], heading: S, clip: 'sit' },
        { at: [x - 0.37, 0.45, -3.76], heading: S, clip: 'sit' },
      ],
      view: table,
      line: '바다를 등지고 나란히 앉았어요. 겨울이 제철인 것만 모아 두었대요.',
      steps: [
        {
          label: '무엇을 먹을까요?',
          game: choose('무엇을 먹을까요?', [
            { name: '대게', note: '큰 찜통에서 통째로 쪄요', color: '#d9542b' },
            { name: '방어', note: '기름이 오른 겨울 방어회', color: '#f0a08c' },
            { name: '꼬막', note: '입을 벌릴 때까지만 살짝', color: '#8a6f58' },
          ]),
          line: (result) => (result === '대게' ? '뚜껑을 여니 빨갛게 쪄진 대게가 가득해요.' : result === '방어' ? '밥이 뜸 드는 동안 방어를 두툼하게 썰고 있어요.' : '김이 걷히자 꼬막이 하나둘 입을 벌렸어요.'),
          sound: 'sizzle',
          wait: 3.6,
          view: { eye: [-3.35, 2.1, -2.15], look: [-5.0, 1.22, -3.95] },
          run: (result) => {
            order = result === '방어' || result === '꼬막' ? result : '대게';
            goal = 1;
            for (const crab of inPot) crab.visible = order === '대게';
            steamed.visible = order === '꼬막';
          },
        },
        {
          label: '한 상 받기',
          line: () => (order === '대게' ? '다리가 꽉 찬 대게 두 마리와 반찬이 올라왔어요.' : order === '방어' ? '윤기가 도는 방어회가 꽃처럼 담겨 왔어요.' : '꼬막이 산처럼 쌓인 접시가 올라왔어요.'),
          sound: 'clack',
          wait: 2,
          view: table,
          run: () => {
            goal = 0;
            set.visible = true;
            hot.visible = order !== '방어';
            for (const thing of [steamed, ...inPot]) thing.visible = false;
            serve(1);
          },
        },
        {
          label: '서로 발라 주기',
          line: () => (order === '대게' ? '제일 통통한 다리 살은 서로에게 양보했어요.' : order === '방어' ? '김에 싸서 한 점씩 입에 넣어 줬어요.' : '껍데기를 까서 서로의 밥 위에 올려 줬어요.'),
          clip: 'reach',
          hearts: true,
          wait: 1.8,
          view: { eye: [0.15, 1.42, -1.55], look: [x, 0.78, -3.4] },
          run: () => serve(0.5),
        },
        {
          label: '밥까지 비벼 먹기',
          line: () => (order === '대게' ? '게장에 밥을 볶아 달걀까지 톡 올렸어요.' : order === '방어' ? '남은 방어를 밥에 올려 덮밥으로 비볐어요.' : '남은 꼬막에 참기름을 둘러 밥을 비볐어요.'),
          sound: 'sizzle',
          clip: 'reach',
          wait: 1.8,
          view: { eye: [0.5, 1.75, -1.55], look: [x, 0.62, -3.0] },
          run: () => {
            serve(0);
            rice.visible = hot.visible = true;
          },
        },
        {
          label: '한 상 비우기',
          line: '접시 바닥이 보일 때까지 먹었어요. 껍데기만 봐도 웃음이 나요.',
          clip: 'cheer',
          sound: 'sparkle',
          view: table,
          run: () => {
            rice.visible = hot.visible = false;
          },
        },
      ],
      finish: '다음 겨울에도 이 창가 자리에 앉기로 했어요.',
      reset: clear,
    });
    lid.position.set(0, 0, 0);
    boil.visible = false;
    area.onUpdate((dt) => {
      open += (goal - open) * (1 - Math.exp(-2.6 * dt));
      const up = ease(open);
      // 뚜껑은 뒤쪽 벽으로 들어 올려 비스듬히 세운다.
      lid.position.set(up * -0.12, up * 0.62, up * -0.42);
      boil.visible = open > 0.12;
    });
  }

  // ── 굴 굽기 ──
  function oysters(): void {
    const { x, y, z } = GRILL;
    const spots = Array.from({ length: 8 }, (_, i) => (i < 2 ? [i ? 0.075 : -0.075, i ? 0.03 : -0.03] : [Math.cos(((i - 2) / 6) * Math.PI * 2 + 0.3) * 0.225, Math.sin(((i - 2) / 6) * Math.PI * 2 + 0.3) * 0.225]));
    const shells = spots.map(([a, b], i) => area.place(part('oyster'), x + a, y + 0.036, z + b, i * 1.3, 1.22));
    const caps = spots.map(([a, b], i) => area.place(part('cap'), x + a, y + 0.068, z + b, i * 1.3, 1.22));
    const waste = area.many(part('cap'), Array.from({ length: 16 }, (_, i) => [x + 0.82 + Math.cos(i * 2.4) * 0.028 * Math.sqrt(i + 1), 0.24 + i * 0.011, z + 0.72 + Math.sin(i * 2.4) * 0.028 * Math.sqrt(i + 1), i * 1.1, 1.05]));
    const smoke = area.steam([[x, y + 0.08, z, 0.2], [x + 0.12, y + 0.06, z + 0.1, 0.14]]);
    let step = 0;
    let since = 0;
    let open = 0;
    const clear = () => {
      step = 0;
      open = 0;
      for (const thing of [...shells, ...caps, waste, smoke]) thing.visible = false;
      warmth = 0.35;
    };
    clear();
    const bin = new Vector3(x + 0.82, 0.42, z + 0.72);
    area.onUpdate((dt) => {
      if (step === 0) return;
      since += dt;
      caps.forEach((cap, i) => {
        const [a, b] = spots[i];
        if (step === 1) {
          // 올리면 굴이 하나씩 위에서 내려앉는다.
          const fall = ease((since - i * 0.13) / 0.35);
          shells[i].position.y = y + 0.036 + (1 - fall) * 0.4;
          cap.position.y = y + 0.068 + (1 - fall) * 0.4;
          shells[i].visible = cap.visible = since > i * 0.13;
          return;
        }
        if (step === 2) {
          // 익으면서 달그락거리고 뚜껑이 조금씩 벌어진다.
          const wide = ease((since - i * 0.1) / 0.8) * open;
          cap.rotation.set(0, i * 1.3, wide * 0.42 + Math.sin(since * 17 + i * 2) * 0.02);
          cap.position.set(x + a, y + 0.07 + wide * 0.03 + Math.abs(Math.sin(since * 13 + i)) * 0.004, z + b);
          return;
        }
        const t = ease((since - i * 0.14) / 0.55);
        cap.visible = step === 3 && t < 0.99;
        cap.position.set(x + a + (bin.x - x - a) * t, y + 0.1 + Math.sin(t * Math.PI) * 0.45 + (bin.y - y) * t, z + b + (bin.z - z - b) * t);
        cap.rotation.z = open * 0.42 + t * 5;
      });
      if (step === 3) count(waste, Math.min(8, Math.floor(since / 0.14)) / 16);
    });
    const face = { eye: [-2.55, 1.62, 1.0], look: [-4.75, 0.74, 0.74] } as const;
    const close = { eye: [-3.2, 1.62, 0.95], look: [-4.5, 0.56, 0.74] } as const;
    const go = (next: number) => {
      step = next;
      since = 0;
    };
    area.doing({
      id: 'eatery/oyster',
      label: '굴 구이 상에 앉기',
      at: [-3.1, 0, 0.55],
      places: [
        { at: [x - 0.95, 0.38, z + 0.44], heading: 2.0, clip: 'sit' },
        { at: [x - 0.95, 0.38, z - 0.44], heading: 1.14, clip: 'sit' },
      ],
      view: face,
      line: '숯이 발갛게 피었어요. 망태에 든 굴은 오늘 아침에 들어왔대요.',
      steps: [
        {
          label: '석쇠에 굴 올리기',
          line: '굴을 올리자 바다 냄새가 피어올라요.',
          clip: 'reach',
          sound: 'sizzle',
          wait: 2.2,
          view: close,
          run: () => {
            warmth = 0.8;
            smoke.visible = true;
            go(1);
          },
        },
        {
          label: '때를 맞춰 뒤집기',
          game: timing({ title: '굴 뒤집기', guide: '껍데기가 달그락거릴 때 눌러서 뒤집어요.', button: '뒤집기', rounds: 4, zone: 0.24, pace: 1.6 }),
          line: (result) => (Number.parseInt(result, 10) >= 3 ? '탁, 탁. 굴이 알맞게 입을 벌렸어요.' : '몇 개는 껍데기가 튀었지만 속은 촉촉해요.'),
          sound: 'sizzle',
          wait: 2.4,
          run: (result) => {
            open = Number.parseInt(result, 10) >= 3 ? 1 : 0.62;
            warmth = 1.15;
            go(2);
          },
        },
        {
          label: '껍데기 까기',
          line: '껍데기는 통에 던지고, 뽀얀 속살만 남겼어요.',
          clip: 'reach',
          sound: 'clack',
          wait: 2.4,
          run: () => {
            warmth = 0.7;
            waste.visible = true;
            count(waste, 0);
            go(3);
          },
        },
        {
          label: '초장 찍어 먹여 주기',
          line: '뜨거우니까 후후 불어서 하나씩 먹여 줬어요.',
          clip: 'reach',
          hearts: true,
          wait: 1.8,
          view: face,
          run: () => {
            shells.forEach((shell, i) => (shell.visible = i % 2 === 0));
            for (const cap of caps) cap.visible = false;
            waste.visible = true;
            count(waste, 0.75);
            go(4);
          },
        },
        {
          label: '마지막 하나 나눠 먹기',
          line: '하나 남은 굴은 서로 미루다가 결국 가위바위보를 했어요.',
          clip: 'cheer',
          sound: 'sparkle',
          run: () => {
            for (const shell of shells) shell.visible = false;
            count(waste, 1);
            smoke.visible = false;
            warmth = 0.4;
            go(5);
          },
        },
      ],
      finish: '손끝에 숯 냄새가 배었어요. 그래도 또 굽고 싶어요.',
      reset: clear,
    });
  }

  // ── 막걸리와 감와인 ──
  function tasting(): void {
    const { x, y, z } = BAR;
    const cup = (at: number, color: string, radius: number, height: number, foot: string) => {
      const group = new Group();
      const bowl = new Mesh(new LatheGeometry([new Vector2(0, 0.006), new Vector2(radius * 0.5, 0.004), new Vector2(radius * 0.94, height * 0.55), new Vector2(radius, height), new Vector2(radius * 0.92, height), new Vector2(radius * 0.84, height * 0.5), new Vector2(0, height * 0.2)], 20), plain(foot, 0.3, { side: DoubleSide, metalness: foot === '#dcb04a' ? 0.6 : 0 }));
      const drink = new Mesh(new CircleGeometry(radius * 0.88, 20).rotateX(-Math.PI / 2), plain(color, 0.12));
      group.add(bowl, drink);
      group.position.set(at, y, z);
      area.group.add(group);
      const fill = (level: number) => {
        drink.visible = level > 0.02;
        drink.position.y = height * (0.24 + 0.62 * level);
        drink.scale.setScalar(0.72 + 0.28 * level);
      };
      fill(0);
      return { group, fill };
    };
    const bowls = [cup(x - 0.3, '#f4efe0', 0.082, 0.062, '#dcb04a'), cup(x + 0.3, '#f4efe0', 0.082, 0.062, '#dcb04a')];
    const glasses = [cup(x - 0.12, '#e88a34', 0.045, 0.085, '#dfeaec'), cup(x + 0.12, '#e88a34', 0.045, 0.085, '#dfeaec')];
    for (const { group } of bowls) group.position.z += -0.16;
    for (const { group } of glasses) group.position.z += -0.14;
    const kettle = area.place(part('kettle'), x - 0.02, y, z + 0.12, 0.5, 1.1);
    const bottle = new Group();
    bottle.add(
      new Mesh(new LatheGeometry([[0, 0], [0.047, 0], [0.05, 0.01], [0.05, 0.19], [0.04, 0.225], [0.017, 0.26], [0.016, 0.33], [0.02, 0.334], [0.02, 0.35], [0, 0.352]].map(([a, b]) => new Vector2(a, b)), 20), plain('#a9541c', 0.1)),
    );
    const stopper = new Mesh(new CylinderGeometry(0.019, 0.019, 0.035, 12), plain('#c79a66', 0.8));
    stopper.position.y = 0.352;
    const wrap = new Mesh(new CylinderGeometry(0.0515, 0.0515, 0.09, 20, 1, true), plain('#f6ead0', 0.8));
    wrap.position.y = 0.1;
    bottle.add(stopper, wrap);
    area.group.add(bottle);
    const stream = new Mesh(new CylinderGeometry(0.006, 0.009, 1, 8).translate(0, -0.5, 0), plain('#f4efe0', 0.15));
    area.group.add(stream);
    const tag = area.canvas(0.62, 0.24, () => {}, { detail: 420 });
    const holder = new Group();
    const wood = new Mesh(new BoxGeometry(0.68, 0.3, 0.025), plain('#7e4f2e', 0.6));
    wood.position.z = -0.016;
    holder.add(wood, tag.mesh);
    holder.position.set(x - 0.02, y + 0.15, z + 0.3);
    holder.rotation.x = -0.22;
    area.group.add(holder);
    const naming = (text: string) =>
      tag.redraw((context, w, height) => {
        context.fillStyle = '#f8edd2';
        context.fillRect(0, 0, w, height);
        context.strokeStyle = '#c8402f';
        context.lineWidth = 5;
        context.strokeRect(9, 9, w - 18, height - 18);
        context.fillStyle = '#3a2418';
        context.textAlign = 'center';
        context.textBaseline = 'middle';
        context.font = `${Math.min(height * 0.46, (w * 0.88) / Math.max(3, text.length))}px 'Gowun Batang', serif`;
        context.fillText(text, w / 2, height * 0.54);
      });

    let scene = 0;
    let since = 0;
    const rest = { x: x - 0.02, z: z + 0.12 };
    const clear = () => {
      scene = 0;
      for (const { fill } of [...bowls, ...glasses]) fill(0);
      stream.visible = holder.visible = false;
      kettle.position.set(rest.x, y, rest.z);
      kettle.rotation.set(0, 0.5, 0);
      bottle.position.set(x - 0.42, y, z + 0.2);
      bottle.rotation.set(0, 0, 0);
      stopper.visible = true;
    };
    clear();
    /** 주전자나 병을 두 잔 위로 차례로 옮겨서 따른다. */
    const pouring = (vessel: Group, spout: readonly [number, number], targets: typeof bowls, home: readonly [number, number, number], color: string, tilt: number, top: number) => {
      const turn = Math.min(1, Math.floor(since / 1.9));
      const t = Math.min(1, (since - turn * 1.9) / 1.9);
      const lift = turn === 0 ? ease(t / 0.3) : turn === 1 && since < 3.8 ? 1 : 0;
      const back = ease((since - 3.7) / 0.5);
      const to = targets[turn].group.position;
      const from = turn === 0 ? home : ([targets[0].group.position.x + spout[0], y + spout[1], targets[0].group.position.z] as const);
      const go = ease(t / 0.3);
      const px = from[0] + (to.x + spout[0] - from[0]) * go;
      const py = from[1] + (y + spout[1] - from[1]) * (turn === 0 ? lift : 1);
      const pz = from[2] + (to.z - from[2]) * go;
      vessel.position.set(px + (home[0] - px) * back, py + (home[1] - py) * back, pz + (home[2] - pz) * back);
      const lean = ease((t - 0.25) / 0.2) * (1 - ease((t - 0.85) / 0.15)) * (1 - back);
      vessel.rotation.set(0, 0, lean * tilt);
      const flowing = lean > 0.75;
      stream.visible = flowing;
      (stream.material as MeshStandardMaterial).color.set(color);
      if (flowing) {
        stream.position.set(to.x, y + top, to.z);
        stream.scale.y = top - 0.02;
      }
      targets[turn].fill(turn === 0 || since < 3.8 ? ease((t - 0.35) / 0.5) : 1);
      if (turn === 1) targets[0].fill(1);
    };
    area.onUpdate((dt) => {
      if (scene === 0) return;
      since += dt;
      if (scene === 1 && since < 4.6) pouring(kettle, [0.245, 0.2], bowls, [rest.x, y, rest.z], '#f4efe0', 0.62, 0.24);
      if (scene === 3 && since < 4.6) pouring(bottle, [0.2, 0.19], glasses, [x - 0.42, y, z + 0.2], '#e88a34', 1.25, 0.2);
    });
    const front = { eye: [5.0, 1.52, -1.65], look: [x, 0.78, -3.72] } as const;
    const close = { eye: [4.85, 1.4, -2.15], look: [x, 0.68, -3.55] } as const;
    area.doing({
      id: 'eatery/makgeolli',
      label: '술독 앞에서 한 잔씩 맛보기',
      at: [4.55, 0, -2.3],
      places: [
        { at: [x + 0.37, 0.45, -4.05], heading: S, clip: 'sit' },
        { at: [x - 0.37, 0.45, -4.05], heading: S, clip: 'sit' },
      ],
      view: front,
      line: '노란 주전자와 감와인 한 병이 놓여 있어요.',
      steps: [
        {
          label: '막걸리 따르기',
          game: pour(sound),
          line: (result) => (result.startsWith('2') ? '넘치지도 모자라지도 않게 두 잔을 채웠어요.' : '찰랑찰랑, 조금 넘쳐도 정이라고 했어요.'),
          sound: 'pour',
          wait: 4.4,
          view: close,
          run: () => {
            scene = 1;
            since = 0;
          },
        },
        {
          label: '잔 부딪치고 맛보기',
          line: '새해 첫 잔이에요. 톡 쏘고 끝이 달아요.',
          item: 'bowl',
          clip: 'cheer',
          sound: 'ornament',
          hearts: true,
          wait: 2,
          view: front,
          run: () => {
            scene = 2;
            for (const { fill } of bowls) fill(0.12);
          },
        },
        {
          label: '감와인 따르기',
          line: '터널에서 오래 익혔다는 감와인이에요. 빛깔이 노을 같아요.',
          item: 'none',
          sound: 'pour',
          wait: 4.4,
          view: close,
          run: () => {
            scene = 3;
            since = 0;
            stopper.visible = false;
          },
        },
        {
          label: '이 술에 이름 붙이기',
          game: write('둘이서 붙이는 술 이름', '이름표 달기'),
          line: (result) => `이제 이 술의 이름은 ‘${result}’예요.`,
          sound: 'click',
          wait: 2.6,
          run: (result) => {
            scene = 4;
            for (const { fill } of glasses) fill(0.3);
            naming(result);
            holder.visible = true;
          },
        },
        {
          label: '감 안주 나눠 먹기',
          line: '말랑한 감을 반으로 갈라 나눠 먹었어요.',
          clip: 'reach',
          hearts: true,
          view: front,
          run: () => {
            for (const { fill } of glasses) fill(0);
          },
        },
      ],
      finish: '볼이 발그레해졌어요. 오늘은 손잡고 걸어서 돌아가요.',
      reset: clear,
    });
  }

  // ── 해장국 ──
  function soups(): void {
    const { x, y, z } = SOUP;
    const made = [x - 0.37, x + 0.37].map((at) => {
      const group = new Group();
      const pot = new Mesh(new LatheGeometry([[0, 0.012], [0.09, 0.01], [0.132, 0.055], [0.142, 0.112], [0.148, 0.118], [0.128, 0.121], [0.12, 0.07], [0, 0.055]].map(([a, b]) => new Vector2(a, b)), 26), plain('#3f2f28', 0.35, { side: DoubleSide }));
      const tray = new Mesh(new CylinderGeometry(0.15, 0.15, 0.014, 22), plain('#8c5d39', 0.7));
      const broth = new Mesh(new CircleGeometry(0.124, 26).rotateX(-Math.PI / 2), plain('#e9dcb4', 0.12));
      const solids = new Group();
      const extras = new Group();
      group.add(tray, pot, broth, solids, extras);
      group.position.set(at, y + 0.007, z + 0.02);
      area.group.add(group);
      return { group, broth, solids, extras };
    });
    const hot = area.steam(made.map(({ group }) => [group.position.x, y + 0.13, z + 0.02, 0.2] as const));
    const recipes: Record<string, { broth: string; pieces: [string, number, number, number][] }> = {
      곰치국: { broth: '#d8562e', pieces: [['#f3ece0', 5, 0.036, 0.6], ['#c8402f', 5, 0.026, 0.4], ['#6d8f4a', 4, 0.018, 0.4]] },
      황태국: { broth: '#efe3bd', pieces: [['#d9b877', 7, 0.032, 0.4], ['#fbf6ea', 4, 0.026, 0.7], ['#7fa055', 4, 0.018, 0.4]] },
      국밥: { broth: '#e6d3b0', pieces: [['#c99a80', 6, 0.036, 0.3], ['#fffaf0', 5, 0.026, 0.6], ['#6d8f4a', 5, 0.018, 0.4]] },
    };
    const toppings: Record<string, string> = { '다진 양념': '#a8281a', 부추: '#4f8a3a', '들깨 가루': '#cdb691', '청양고추': '#7fae3a', '김 가루': '#22301f' };
    const empty = (group: Group) => {
      for (const child of [...group.children] as Mesh[]) {
        child.geometry.dispose();
        (child.material as Material).dispose();
        group.remove(child);
      }
    };
    const level = (amount: number) => {
      for (const { broth, solids, extras } of made) {
        broth.visible = amount > 0;
        broth.position.y = 0.06 + 0.044 * amount;
        broth.scale.setScalar(0.9 + 0.1 * amount);
        solids.visible = extras.visible = amount > 0.2;
        solids.position.y = extras.position.y = broth.position.y;
        solids.scale.setScalar(amount > 0.8 ? 1 : 0.72);
      }
    };
    let kind = '';
    const clear = () => {
      kind = '';
      hot.visible = false;
      for (const { group, solids, extras } of made) {
        group.visible = false;
        empty(solids);
        empty(extras);
      }
    };
    clear();
    const front = { eye: [-3.45, 1.55, 1.42], look: [x, 0.76, 3.6] } as const;
    const close = { eye: [-3.75, 1.6, 2.25], look: [x, 0.62, 3.42] } as const;
    area.doing({
      id: 'eatery/soup',
      label: '해장국으로 아침 먹기',
      at: [x + 0.15, 0, 2.25],
      reach: 1.7,
      places: [
        { at: [x - 0.37, 0.45, 3.92], heading: N, clip: 'sit' },
        { at: [x + 0.37, 0.45, 3.92], heading: N, clip: 'sit' },
      ],
      view: front,
      line: '해돋이를 보고 오느라 언 손을 녹여요.',
      steps: [
        {
          label: '아침 고르기',
          game: choose('어떤 국으로 할까요?', [
            { name: '곰치국', note: '묵은지를 넣어 얼큰하게', color: '#d8562e' },
            { name: '황태국', note: '눈 맞고 마른 황태로 뽀얗게', color: '#efe3bd' },
            { name: '국밥', note: '고기 듬뿍, 든든하게', color: '#c99a80' },
          ]),
          line: (result) => `${josa(result, '이/가')} 뚝배기에서 보글보글 끓으며 나왔어요.`,
          sound: 'sizzle',
          wait: 2.2,
          view: close,
          run: (result) => {
            kind = result in recipes ? result : '국밥';
            const recipe = recipes[kind];
            for (const { group, broth, solids } of made) {
              empty(solids);
              (broth.material as MeshStandardMaterial).color.set(recipe.broth);
              recipe.pieces.forEach(([color, amount, size, flat], k) => {
                for (let i = 0; i < amount; i++) {
                  const piece = new Mesh(new SphereGeometry(size, 8, 6), plain(color, 0.4));
                  const a = i * 2.4 + k * 1.1;
                  const reach = 0.022 + 0.07 * Math.sqrt((i + 0.4 + k * 0.4) / (amount + 0.8));
                  piece.position.set(Math.cos(a) * reach, 0.003 + k * 0.002, Math.sin(a) * reach);
                  piece.scale.set(1, flat * 0.5, 0.75);
                  piece.rotation.y = a;
                  solids.add(piece);
                }
              });
              group.visible = true;
            }
            hot.visible = true;
            level(1);
          },
        },
        {
          label: '입맛대로 넣기',
          game: mix('입맛대로 넣기', '두 가지까지 골라 넣어요.', Object.entries(toppings).map(([name, color]) => ({ name, color })), 2, '뚝배기에 넣기'),
          line: (result) => `${josa(result.split(', ').slice(-1)[0], '을/를')} 솔솔 뿌리니 냄새가 더 좋아졌어요.`,
          sound: 'tick',
          wait: 1.8,
          run: (result) => {
            for (const { extras } of made) {
              empty(extras);
              result.split(', ').forEach((name, k) => {
                const color = toppings[name] ?? '#4f8a3a';
                const paste = name === '다진 양념';
                for (let i = 0; i < (paste ? 1 : 12); i++) {
                  const bit = new Mesh(paste ? new SphereGeometry(0.034, 10, 7) : new BoxGeometry(0.03, 0.005, 0.008), plain(color, 0.6));
                  const a = i * 2.4 + k * 2;
                  const reach = paste ? 0.02 : 0.012 * Math.sqrt(i + 1);
                  bit.position.set(Math.cos(a) * reach + (k ? -0.034 : 0.034), 0.022, Math.sin(a) * reach + (k ? 0.02 : -0.02));
                  bit.rotation.y = a * 1.7;
                  if (paste) bit.scale.y = 0.5;
                  extras.add(bit);
                }
              });
            }
          },
        },
        {
          label: '후후 불어 한 숟갈',
          line: () => (kind === '곰치국' ? '흐물흐물한 살이 입에서 녹아요. 얼큰해서 코끝이 찡해요.' : kind === '황태국' ? '뽀얀 국물이 속을 살살 달래 줘요.' : '진한 국물에 언 몸이 스르르 풀려요.'),
          clip: 'reach',
          item: 'bowl',
          hearts: true,
          wait: 2,
          view: front,
        },
        {
          label: '밥 말아서 반 비우기',
          line: '김치를 척 얹어서 서로의 숟가락에 올려 줬어요.',
          clip: 'reach',
          sound: 'tick',
          wait: 1.8,
          view: close,
          run: () => level(0.5),
        },
        {
          label: '뚝배기 비우기',
          line: '바닥까지 긁어 먹었어요. 이제 하루를 시작할 힘이 나요.',
          clip: 'cheer',
          item: 'none',
          sound: 'sparkle',
          view: front,
          run: () => {
            level(0);
            hot.visible = false;
          },
        },
      ],
      finish: '배가 따뜻하니 바깥바람도 견딜 만해요.',
      reset: clear,
    });
  }

  // ── 해녀 이야기 공연 ──
  function show(): void {
    const { y, z } = STAGE;
    const scenery = area.canvas(3.9, 2.05, () => {}, { glow: true, detail: 150 });
    area.put(scenery.mesh, 6.36, y + 1.03, z, W);
    const curtains = ([-1, 1] as const).map((side) => {
      const group = area.place(part('curtain'), 4.98, y, z, side < 0 ? 0 : Math.PI);
      return { group, side };
    });
    const waves = [area.place(part('wave'), 5.14, y - 0.06, z), area.place(part('wave'), 5.46, y + 0.02, z + 0.2), area.place(part('wave'), 5.82, y + 0.1, z - 0.15)];
    for (const wave of waves) wave.scale.set(1, 1, 0.86);
    const diver = area.place(part('diver'), 5.32, y, z, 0, 1.45);
    const catchy = area.place(part('oyster'), 0, 0, 0, 0, 1.1);
    diver.add(catchy);
    catchy.position.set(-0.17, 0.28, 0);
    catchy.rotation.set(0, Math.PI / 2, 1.1);
    const shoal = fishes(['#e8a04a', '#f0c860', '#e8784a', '#e8a04a', '#f0c860', '#e8784a', '#f0dca0']);
    area.group.add(shoal);
    // 뒤풀이 밥상
    const tray = new Group();
    const top = new Mesh(new CylinderGeometry(0.36, 0.36, 0.035, 26), plain('#8f5730', 0.35));
    const leg = new Mesh(new CylinderGeometry(0.22, 0.27, 0.4, 14), plain('#6b3f22', 0.6));
    top.position.y = 0.42;
    leg.position.y = 0.2;
    const seafood = part('cockle').clone();
    const plate = new Mesh(new CylinderGeometry(0.2, 0.15, 0.02, 24), plain('#f2ecdd', 0.25));
    plate.position.y = 0.45;
    tray.add(top, leg, plate);
    for (let i = 0; i < 12; i++) {
      const holder = new Group();
      holder.add(i ? seafood.clone() : seafood);
      holder.position.set(Math.cos(i * 2.4) * 0.036 * Math.sqrt(i), 0.465, Math.sin(i * 2.4) * 0.036 * Math.sqrt(i));
      holder.rotation.y = i;
      tray.add(holder);
    }
    for (const side of [-1, 1]) {
      const bowl = new Mesh(new LatheGeometry([[0, 0.004], [0.045, 0.004], [0.072, 0.05], [0.064, 0.05], [0, 0.036]].map(([a, b]) => new Vector2(a, b)), 16), plain('#4d6d83', 0.3, { side: DoubleSide }));
      const soup = new Mesh(new CircleGeometry(0.058, 16).rotateX(-Math.PI / 2), plain('#5f7a3c', 0.2));
      bowl.position.set(0.05, 0.44, side * 0.26);
      soup.position.set(0.05, 0.484, side * 0.26);
      tray.add(bowl, soup);
    }
    tray.position.set(3.68, 0, z);
    area.group.add(tray);
    const hot = area.steam([[3.7, 0.52, z, 0.14]]);

    let scene = 0;
    let since = 0;
    let open = 0;
    const paint = (deep: number) =>
      scenery.redraw((context, w, height) => {
        const sky = context.createLinearGradient(0, 0, 0, height);
        if (deep > 0) {
          sky.addColorStop(0, '#4fb0b8');
          sky.addColorStop(0.5, '#1f6d8a');
          sky.addColorStop(1, '#0f3558');
        } else {
          sky.addColorStop(0, scene >= 3 ? '#f0a072' : '#8fc4dc');
          sky.addColorStop(0.62, scene >= 3 ? '#ffd9a0' : '#e6eed8');
          sky.addColorStop(0.64, '#3d8aa0');
          sky.addColorStop(1, '#1f5f7c');
        }
        context.fillStyle = sky;
        context.fillRect(0, 0, w, height);
        if (deep > 0) {
          context.globalAlpha = 0.16;
          context.fillStyle = '#dff7f0';
          for (let i = 0; i < 6; i++) {
            context.beginPath();
            context.moveTo(w * (0.08 + i * 0.17), 0);
            context.lineTo(w * (0.15 + i * 0.17), 0);
            context.lineTo(w * (0.08 + i * 0.17), height);
            context.lineTo(w * (-0.04 + i * 0.17), height);
            context.fill();
          }
          context.globalAlpha = 1;
          for (let i = 0; i < 13; i++) {
            const x = w * ((i * 0.37) % 1);
            const tall = height * (0.22 + ((i * 7) % 5) * 0.06);
            context.strokeStyle = ['#2f6d4a', '#3f8a55', '#6a5a35'][i % 3];
            context.lineWidth = w * 0.014;
            context.beginPath();
            context.moveTo(x, height);
            context.bezierCurveTo(x + w * 0.03, height - tall * 0.4, x - w * 0.03, height - tall * 0.7, x + w * 0.015, height - tall);
            context.stroke();
          }
          context.fillStyle = '#23323c';
          for (const [x, r] of [[0.12, 0.1], [0.5, 0.07], [0.86, 0.13]] as const) {
            context.beginPath();
            context.ellipse(w * x, height, w * r, height * r * 1.5, 0, 0, 7);
            context.fill();
          }
          return;
        }
        // 해와 오름, 돌담이 있는 섬
        context.fillStyle = scene >= 3 ? '#ff7a4a' : '#fff4d0';
        context.beginPath();
        context.arc(w * 0.7, height * (scene >= 3 ? 0.5 : 0.24), height * 0.11, 0, 7);
        context.fill();
        context.fillStyle = scene >= 3 ? '#8a6a78' : '#7fa58a';
        context.beginPath();
        context.moveTo(0, height * 0.64);
        context.quadraticCurveTo(w * 0.2, height * 0.28, w * 0.44, height * 0.64);
        context.fill();
        context.fillStyle = scene >= 3 ? '#6d5468' : '#5f8a70';
        context.beginPath();
        context.moveTo(w * 0.22, height * 0.64);
        context.quadraticCurveTo(w * 0.36, height * 0.44, w * 0.58, height * 0.64);
        context.fill();
        context.fillStyle = 'rgba(255, 240, 210, 0.55)';
        for (let i = 0; i < 14; i++) context.fillRect(w * ((i * 0.31) % 1), height * (0.69 + ((i * 0.13) % 0.28)), w * 0.07, 3);
      });
    const clear = () => {
      scene = 0;
      since = 0;
      open = 0;
      paint(0);
      for (const thing of [diver, catchy, shoal, tray, hot]) thing.visible = false;
      diver.position.set(5.32, y, z);
      area.dim(1);
    };
    clear();
    area.onUpdate((dt, time) => {
      since += dt;
      const target = scene > 0 ? 1 : 0;
      open += (target - open) * (1 - Math.exp(-(scene > 0 ? 1.7 : 4) * dt));
      for (const { group, side } of curtains) {
        const width = 1 - 0.8 * open;
        group.scale.z = width;
        group.position.z = z + side * (1.97 - 1.99 * width);
      }
      if (open < 0.02) return;
      const deep = scene === 2 ? ease((since - 2.6) / 0.6) : 0;
      waves.forEach((wave, i) => {
        wave.position.z = z + Math.sin(time * (0.8 + i * 0.15) + i * 1.9) * 0.17;
        wave.position.y = y - 0.06 + i * 0.09 + Math.sin(time * 1.3 + i) * 0.03 + deep * (0.95 + i * 0.08);
      });
      if (!diver.visible) return;
      const sway = Math.sin(time * 1.6) * 0.1;
      if (scene === 1) {
        const come = ease(since / 2.4);
        diver.position.set(5.32, y + 0.08 + Math.sin(time * 1.5) * 0.04, z - 1.3 * (1 - come) + sway * 0.4);
        diver.rotation.set(0, 0, 0);
      } else if (scene === 2) {
        // 숨을 참고 곤두박질쳐서 바닥까지 갔다가 천천히 헤엄친다.
        const plunge = ease((since - 0.6) / 1.4);
        const swim = Math.max(0, since - 2.6);
        diver.position.set(5.36, y + 0.1 + Math.sin(plunge * Math.PI) * 0.42 - plunge * 0.12 + Math.sin(swim * 1.1) * 0.16 * Math.min(1, swim) + Math.min(1, swim) * 0.34, z + Math.sin(swim * 0.55) * 1.05);
        diver.rotation.set(Math.sin(swim * 0.55 + 1.5) * 0.5 * Math.min(1, swim), 0, -plunge * 0.5 * (1 - Math.min(1, swim * 0.6)));
      } else {
        diver.position.set(5.32, y + 0.12 + ease(since / 1.2) * 0.1 + Math.sin(time * 1.5) * 0.04, z + sway * 0.4);
        diver.rotation.set(0, 0, scene === 4 ? Math.max(0, Math.sin(since * 2.2)) * 0.3 : 0);
      }
      shoal.visible = deep > 0.5;
      if (!shoal.visible) return;
      for (let i = 0; i < shoal.count; i++) {
        const at = time * 0.5 + i * 0.32;
        seat.position.set(5.68 + Math.sin(i * 2) * 0.08, y + 0.95 + (i % 3) * 0.17 + Math.sin(time + i) * 0.05, z + Math.sin(at) * 1.5);
        seat.rotation.set(0, Math.cos(at) > 0 ? 0 : Math.PI, 0);
        seat.scale.setScalar(1.25);
        seat.updateMatrix();
        shoal.setMatrixAt(i, seat.matrix);
      }
      shoal.instanceMatrix.needsUpdate = true;
    });
    const stage = { eye: [2.35, 1.78, 1.4], look: [5.6, 1.2, 1.6] } as const;
    const faces = { eye: [4.7, 1.42, 0.85], look: [2.95, 0.92, 1.62] } as const;
    const go = (next: number) => {
      scene = next;
      since = 0;
    };
    const tune_: [number, number, number][] = [[0.6, 0, 392], [1.3, 1, 440], [2.0, 2, 523.3], [2.9, 3, 587.3], [3.7, 2, 523.3], [4.4, 1, 440], [5.1, 2, 523.3], [6.0, 0, 392], [6.7, 1, 440], [7.6, 3, 659.3], [8.4, 2, 587.3], [9.2, 1, 523.3]];
    area.doing({
      id: 'eatery/show',
      label: '해녀 이야기 공연 보기',
      at: [2.35, 0, z],
      places: [
        { at: [3.05, 0.44, z - 0.38], heading: E, clip: 'sit' },
        { at: [3.05, 0.44, z + 0.38], heading: E, clip: 'sit' },
      ],
      view: { eye: [0.95, 1.85, 0.7], look: [5.0, 1.15, 1.6] },
      line: '작은 무대 앞에 앉았어요. 곧 막이 올라요.',
      steps: [
        {
          label: '막이 오르길 기다리기',
          line: '“여든 해를 바다에서 살았주.” 해녀 할머니의 이야기가 시작돼요.',
          sound: 'cheer',
          wait: 3.4,
          view: stage,
          run: () => {
            area.dim(0.45);
            go(1);
            paint(0);
            diver.visible = true;
          },
        },
        {
          label: '바닷속으로 따라 들어가기',
          line: '숨을 꾹 참고 물질을 해요. 같이 숨을 참아 봐요.',
          sound: 'whoosh',
          wait: 7,
          run: () => {
            go(2);
            window.setTimeout(() => scene === 2 && paint(1), 2700);
            area.dim(0.3);
          },
        },
        {
          label: '숨비소리 맞춰 불기',
          game: rhythm({ title: '숨비소리', guide: '물 위로 올라온 해녀의 휘파람을 따라 눌러요.', notes: tune_ }),
          line: (result) => (Number.parseInt(result, 10) >= 8 ? '호오이. 둘의 숨비소리가 무대에 울렸어요.' : '호오이. 숨은 찼지만 전복을 하나 건졌어요.'),
          sound: 'sparkle',
          wait: 2.4,
          run: () => {
            go(3);
            paint(0);
            catchy.visible = diver.visible = true;
            shoal.visible = false;
            area.dim(0.55);
          },
        },
        {
          label: '커튼콜에 박수 치기',
          line: '할머니가 손을 흔들어요. 눈시울이 조금 뜨거워졌어요.',
          clip: 'cheer',
          sound: 'cheer',
          hearts: true,
          wait: 2.4,
          view: faces,
          run: () => go(4),
        },
        {
          label: '바다 밥상 받기',
          line: '무대에서 건진 해산물로 차린 밥상이에요. 톳국이 따끈해요.',
          clip: 'reach',
          sound: 'clack',
          wait: 2.2,
          view: { eye: [4.95, 1.55, 1.05], look: [3.05, 0.78, 1.62] },
          run: () => {
            area.dim(1);
            tray.visible = hot.visible = true;
          },
        },
      ],
      finish: '이야기를 듣고 먹으니 바다가 더 가까워졌어요.',
      reset: clear,
    });
  }
};

/** InstancedMesh로 놓은 물건을 앞에서부터 그만큼만 보여 준다. */
function count(group: Object3D, share: number): void {
  group.traverse((child) => {
    if (child instanceof InstancedMesh) child.count = Math.round((child.instanceMatrix.count as number) * Math.max(0, Math.min(1, share)));
  });
}

/** 헤엄치는 물고기 떼. 자리는 부르는 쪽에서 정한다. 머리가 +z */
function fishes(colors: string[]): InstancedMesh {
  const body = new SphereGeometry(0.05, 10, 7).scale(0.5, 0.95, 1.9);
  const tail = new ConeGeometry(0.045, 0.07, 4).rotateX(Math.PI / 2).scale(0.3, 1, 1).translate(0, 0, -0.115);
  const join = (a: BufferGeometry, b: BufferGeometry): BufferGeometry => {
    const [one, two] = [a.toNonIndexed(), b.toNonIndexed()];
    for (const name of ['position', 'normal', 'uv'] as const) {
      const first = one.getAttribute(name);
      const second = two.getAttribute(name);
      const all = new Float32Array(first.array.length + second.array.length);
      all.set(first.array, 0);
      all.set(second.array, first.array.length);
      one.setAttribute(name, new (first.constructor as new (array: Float32Array, size: number) => typeof first)(all, first.itemSize));
    }
    return one;
  };
  const mesh = new InstancedMesh(join(body, tail), plain('#ffffff', 0.3), colors.length);
  colors.forEach((color, i) => mesh.setColorAt(i, new Color(color)));
  mesh.frustumCulled = false;
  return mesh;
}

/** 재 속에서 숨 쉬듯 달아오르는 숯 */
function coals(radius: number): { mesh: Mesh; heat: { value: number } } {
  const heat = { value: 0.4 };
  const mesh = new Mesh(
    new CircleGeometry(radius, 36).rotateX(-Math.PI / 2),
    new ShaderMaterial({
      uniforms: { ...air, uHeat: heat },
      vertexShader: 'varying vec2 vAt;\nvoid main() {\n  vAt = position.xz;\n  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);\n}',
      fragmentShader: /* glsl */ `
uniform sampler2D uNoise;
uniform float uTime, uHeat;
varying vec2 vAt;
void main() {
  float lump = texture2D(uNoise, vAt * 1.9).r * 0.65 + texture2D(uNoise, vAt * 5.3).g * 0.35;
  float breath = texture2D(uNoise, vAt * 0.8 + uTime * vec2(0.021, 0.034)).b;
  float hot = smoothstep(0.36, 0.72, 1.0 - lump + (breath - 0.5) * 0.7) * uHeat;
  vec3 color = mix(vec3(0.016, 0.012, 0.011), vec3(0.09, 0.08, 0.075), smoothstep(0.55, 0.8, lump));
  color += vec3(1.0, 0.16, 0.025) * hot * 1.5 + vec3(1.0, 0.55, 0.16) * pow(hot, 3.0) * 1.5;
  gl_FragColor = vec4(color, 1.0);
  ${outputChunk}
}`,
    }),
  );
  return { mesh, heat };
}

/** 불 둘레에 번지는 빛 */
function glow(color: string, width: number, depth: number): { mesh: Mesh; power: { value: number } } {
  const power = { value: 0.4 };
  const mesh = new Mesh(
    new CircleGeometry(0.5, 32).scale(width, depth, 1),
    new ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: AdditiveBlending,
      uniforms: { uPower: power, uTint: { value: new Color(color) }, uHalf: { value: new Vector2(width / 2, depth / 2) } },
      vertexShader: 'uniform vec2 uHalf;\nvarying vec2 vAt;\nvoid main() {\n  vAt = position.xy / uHalf;\n  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);\n}',
      fragmentShader: `uniform vec3 uTint;\nuniform float uPower;\nvarying vec2 vAt;\nvoid main() {\n  float a = max(0.0, 1.0 - length(vAt));\n  gl_FragColor = vec4(uTint * a * a * uPower, 1.0);\n  ${outputChunk}\n}`,
    }),
  );
  mesh.renderOrder = 7;
  return { mesh, power };
}

/** 창밖의 풍경. 바다는 보는 방향으로 계산해서 끝없이 이어지고, 항구와 배는 바깥 빛을 받는다. */
function view(): { sea: Mesh; stuff: ShaderMaterial } {
  const sea = new Mesh(
    new CylinderGeometry(110, 110, 120, 48, 1, true).translate(0, -44, 0),
    new ShaderMaterial({
      side: BackSide,
      depthWrite: false,
      uniforms: air,
      vertexShader: 'varying vec3 vWorld;\nvoid main() {\n  vec4 world = modelMatrix * vec4(position, 1.0);\n  vWorld = world.xyz;\n  gl_Position = projectionMatrix * viewMatrix * world;\n}',
      fragmentShader: /* glsl */ `
uniform sampler2D uNoise;
uniform float uTime, uNight;
uniform vec3 uSkyLight;
varying vec3 vWorld;
${hazeChunk}
${skyChunk}
void main() {
  vec3 d = normalize(vWorld - cameraPosition);
  float turn = atan(d.x, -d.z);
  // 멀리 겹쳐 보이는 섬
  float isle = 0.03 * smoothstep(0.32, 0.0, abs(turn - 0.62)) + 0.045 * smoothstep(0.26, 0.0, abs(turn + 0.55)) + 0.03 * smoothstep(0.4, 0.0, abs(turn + 1.5));
  isle *= 0.75 + 0.5 * texture2D(uNoise, vec2(turn * 1.7, 0.3)).r;
  vec3 color;
  if (d.y > 0.0) {
    if (d.y > isle) discard;
    color = mix(vec3(0.05, 0.085, 0.13) * (uSkyLight * 2.2 + 0.02), hazeColor(d), 0.55);
  } else {
    float far = (cameraPosition.y + 1.4) / max(-d.y, 0.0025);
    vec2 p = cameraPosition.xz + d.xz * far;
    vec2 n = texture2D(uNoise, p * 0.035 + uTime * vec2(0.006, 0.009)).rg + texture2D(uNoise, p * 0.11 - uTime * vec2(0.013, 0.008)).gr - 1.0;
    n *= 1.0 / (1.0 + far * 0.012);
    vec3 r = normalize(vec3(d.x + n.x * 0.5, max(0.03, -d.y * 0.8 + abs(n.y) * 0.34), d.z + n.y * 0.5));
    float fresnel = 0.16 + 0.8 * pow(1.0 - clamp(-d.y, 0.0, 1.0), 6.0);
    vec3 deep = vec3(0.02, 0.105, 0.13) * (uSkyLight * 2.0 + 0.012) * (1.0 + n.x * 0.8);
    color = mix(deep, skyColor(r), fresnel);
    color = mix(color, hazeColor(d), smoothstep(80.0, 1100.0, far) * 0.7);
  }
  gl_FragColor = vec4(color, 1.0);
  ${outputChunk}
}`,
    }),
  );
  sea.renderOrder = -5;
  sea.frustumCulled = false;
  const stuff = new ShaderMaterial({
    uniforms: air,
    vertexShader: /* glsl */ `
attribute vec4 color, _surf;
varying vec4 vTint;
varying vec3 vWorld, vSide;
varying float vGlow;
void main() {
  vec4 world = modelMatrix * vec4(position, 1.0);
  vWorld = world.xyz;
  vSide = mat3(modelMatrix) * normal;
  vTint = color;
  vGlow = _surf.b;
  gl_Position = projectionMatrix * viewMatrix * world;
}`,
    fragmentShader: /* glsl */ `
uniform vec3 uSkyLight, uGroundLight, uKeyDir, uKeyColor;
uniform float uLamps;
varying vec4 vTint;
varying vec3 vWorld, vSide;
varying float vGlow;
${hazeChunk}
void main() {
  vec3 n = normalize(vSide);
  vec3 light = mix(uGroundLight, uSkyLight, n.y * 0.5 + 0.5) * 1.6 * vTint.a + uKeyColor * max(dot(n, uKeyDir), 0.0);
  vec3 color = vTint.rgb * (light + vGlow * (0.2 + 6.0 * uLamps));
  gl_FragColor = vec4(applyAir(color, vWorld), 1.0);
  ${outputChunk}
}`,
  });
  return { sea, stuff };
}

/** 누르고 있는 동안 술을 따르고, 금에 맞춰 손을 뗀다. 결과는 '맞춘 잔/2'이다. */
function pour(sound: Sound): MiniGame {
  return (done, close) => {
    const canvas = h('canvas', { attrs: { 'aria-label': '누르고 있으면 술을 따라요' } });
    const ratio = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = canvas.height = 320 * ratio;
    const context = canvas.getContext('2d') as CanvasRenderingContext2D;
    context.scale(ratio, ratio);
    const note = h('p', { class: 'lead' }, '누르고 있으면 술이 따라져요. 붉은 금에 닿을 때 손을 떼요.');
    const lines = [0.72, 0.58];
    let glass = 0;
    let level = 0;
    let hits = 0;
    let pressing = false;
    let locked = false;
    let tilt = 0;
    let gurgle = 0;
    const lift = () => {
      if (!pressing || locked) return;
      pressing = false;
      if (level < 0.12) return;
      locked = true;
      const good = Math.abs(level - lines[glass]) < 0.075;
      if (good) hits++;
      sound.tick(good ? 1.5 : 0.7);
      note.textContent = good ? '딱 좋아요.' : level > lines[glass] ? '조금 넘쳤어요. 그것도 정이죠.' : '조금 모자라요.';
      window.setTimeout(() => {
        glass++;
        if (glass === 2) {
          done(`${hits}/2`);
          return;
        }
        level = 0;
        locked = false;
        note.textContent = '이번에는 상대의 잔이에요.';
      }, 900);
    };
    canvas.onpointerdown = (event) => {
      canvas.setPointerCapture(event.pointerId);
      if (!locked) pressing = true;
    };
    canvas.onpointerup = canvas.onpointercancel = lift;
    const body = h('div', { class: 'rhythm' }, note, canvas);
    let last = performance.now();
    let shown = false;
    const draw = (now: number) => {
      if (canvas.isConnected) shown = true;
      else if (shown || now - last > 4000) return;
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      tilt += ((pressing ? 1 : 0) - tilt) * (1 - Math.exp(-12 * dt));
      if (pressing) {
        level = Math.min(1.02, level + dt * 0.34);
        gurgle -= dt;
        if (gurgle < 0) {
          gurgle = 0.55;
          sound.pour();
        }
        if (level >= 1.02) lift();
      }
      context.fillStyle = '#f3e2bf';
      context.fillRect(0, 0, 320, 320);
      context.fillStyle = '#a5703f';
      context.fillRect(0, 268, 320, 52);
      context.fillStyle = '#8f5e33';
      context.fillRect(0, 268, 320, 5);
      // 사발
      const wide = (t: number) => 46 + 44 * Math.sqrt(t);
      const y = (t: number) => 262 - t * 104;
      if (level > 0) {
        context.fillStyle = '#fbf6e8';
        context.beginPath();
        context.moveTo(160 - wide(0), y(0));
        for (let t = 0; t <= level; t += 0.04) context.lineTo(160 - wide(t), y(t));
        for (let t = level; t >= 0; t -= 0.04) context.lineTo(160 + wide(Math.max(0, t)), y(Math.max(0, t)));
        context.fill();
      }
      context.strokeStyle = '#c8402f';
      context.lineWidth = 3;
      context.setLineDash([8, 6]);
      context.beginPath();
      context.moveTo(160 - wide(lines[glass] ?? 0.6), y(lines[glass] ?? 0.6));
      context.lineTo(160 + wide(lines[glass] ?? 0.6), y(lines[glass] ?? 0.6));
      context.stroke();
      context.setLineDash([]);
      context.strokeStyle = '#c9982f';
      context.lineWidth = 9;
      context.lineCap = context.lineJoin = 'round';
      context.beginPath();
      for (let t = 1.04; t >= 0; t -= 0.04) context.lineTo(160 - wide(Math.max(0, t)), y(t));
      context.lineTo(160 - 42, 266);
      context.lineTo(160 + 42, 266);
      for (let t = 0; t <= 1.04; t += 0.04) context.lineTo(160 + wide(t), y(t));
      context.stroke();
      // 주전자
      if (tilt > 0.5) {
        context.strokeStyle = '#fbf6e8';
        context.lineWidth = 8;
        context.beginPath();
        context.moveTo(168, 92);
        context.quadraticCurveTo(160, 130, 160, y(level));
        context.stroke();
      }
      context.save();
      context.translate(236, 78);
      context.rotate(-0.12 - tilt * 0.38);
      context.fillStyle = '#dcb04a';
      context.beginPath();
      context.ellipse(0, 6, 48, 36, 0, 0, 7);
      context.fill();
      context.beginPath();
      context.moveTo(-36, 22);
      context.lineTo(-78, -14);
      context.lineTo(-68, -24);
      context.lineTo(-34, -6);
      context.fill();
      context.fillStyle = '#c9982f';
      context.fillRect(-26, -34, 52, 8);
      context.beginPath();
      context.arc(0, -40, 7, 0, 7);
      context.fill();
      context.strokeStyle = '#b98a28';
      context.lineWidth = 6;
      context.beginPath();
      context.arc(0, -16, 46, Math.PI * 1.12, Math.PI * 1.88);
      context.stroke();
      context.restore();
      requestAnimationFrame(draw);
    };
    requestAnimationFrame(draw);
    return sheet({ title: '한 잔 따르기', onClose: close, body });
  };
}
