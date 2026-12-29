import { Group, Vector3, type Object3D } from 'three';
import { flatDistance } from '../../game/activity';
import { games } from '../../ui/games';
import type { Area } from '../area';
import { falling, timeline } from '../decor';
import { Ride } from '../ride';

const N = Math.PI;

/** 실내 놀이관: 회전목마, 인형 뽑기, 카트 내기, 카운트다운 파티, 숨은 정령 찾기 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-arcade');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(part('arcade'));
  const { stage } = area;
  const { sound } = stage;
  const { claw, rhythm } = games(sound);
  const { later, clear } = timeline(area);

  area.arrive = [0, 5.9, N];
  area.walk = [[-9.1, 9.1, -5.2, 7.1]];
  area.cage = [[-9.2, 9.2, -7.1, 7.1, 5.3]];
  area.post(-4.2, -0.4, 2.85);
  area.box(5.6, -3.7, 0.85, 0.8);
  area.box(8.1, -5.7, 1.0, 0.5);
  area.post(4.7, 2.6, 0.7);
  area.box(-3.6, 6.4, 1.15, 0.35);
  area.post(-7.4, 5.3, 0.45);
  area.box(-0.2, -6.4, 3.65, 1.05);

  /** 부품을 (x, y, z)를 축으로 하는 묶음에 넣는다. */
  const hold = (name: string, x: number, y: number, z: number) => {
    const holder = new Group();
    holder.position.set(x, y, z);
    area.group.add(holder);
    const node = part(name);
    area.group.add(node);
    area.group.updateWorldMatrix(true, true);
    holder.attach(node);
    return holder;
  };

  // 회전목마
  const center = [-4.2, -0.4] as const;
  const table = hold('carousel', center[0], 0, center[1]);
  const seatHolder = new Group();
  const lap = (t: number) => {
    const a = -t * Math.PI * 2;
    return [center[0] + Math.cos(a) * 1.8, 0, center[1] - Math.sin(a) * 1.8] as const;
  };
  const spot = new Vector3();
  area.add(
    new Ride(area, {
      id: 'arcade/carousel',
      label: '회전목마 타기',
      at: [-1.0, 0, -0.4],
      reach: 1.7,
      exit: { at: [-0.8, 0, -0.4], heading: Math.PI / 2 },
      vehicle: seatHolder,
      path: Array.from({ length: 73 }, (_, k) => lap((k / 72) * 3)),
      seconds: 32,
      seats: [
        { at: [0.35, 1.04, -0.02] },
        { at: [-0.35, 1.04, -0.02] },
      ],
      line: '바깥쪽 양은 네 자리, 안쪽 말은 내 자리.',
      start: '종 울리기',
      views: [
        { until: 0.22, eye: [2.7, 1.9, 2.3], look: [0, 1.3, 0] },
        { until: 0.5, eye: [1.3, 1.75, 2.5], look: [-0.1, 1.35, -0.2] },
        { until: 0.76, eye: [2.6, 1.5, -1.6], look: [-0.2, 1.4, 0.4] },
        { until: 1, eye: [2.6, 2.2, 1.9], look: [0, 1.3, 0] },
      ],
      notes: [
        { when: 0.02, line: '오르골 소리와 함께 천천히 돌기 시작해요.', sound: 'bell', run: () => sound.play('waltz') },
        { when: 0.35, line: '전구가 별처럼 줄지어 지나가요.' },
        { when: 0.7, line: '손을 뻗으면 옆의 손이 닿아요.', sound: 'sparkle' },
        { when: 0.97, run: () => sound.play(null) },
      ],
      tools: [{ icon: 'hand', label: '손 흔들기', act: () => {}, clip: 'wave' }],
      update: () => {
        seatHolder.getWorldPosition(spot);
        const at = area.local(spot);
        table.rotation.y = Math.atan2(-(at.z - center[1]), at.x - center[0]);
      },
      finish: '세상이 아직도 조금 돌고 있어요.',
    }),
  );

  // 인형 뽑기
  const hook = hold('claw', 5.6, 2.32, -3.8);
  const prize = hold('prize', 5.6, 1.5, -3.8);
  prize.visible = false;
  let drop = 9;
  let won = false;
  area.doing({
    id: 'arcade/claw',
    label: '인형 뽑기',
    at: [5.6, 0, -2.0],
    reach: 1.7,
    places: [
      { at: [5.25, 0, -2.55], heading: N },
      { at: [5.98, 0, -2.55], heading: N },
    ],
    view: { eye: [3.5, 1.85, -0.9], look: [5.7, 1.35, -3.4] },
    line: '양 인형들이 유리 너머에서 우리를 보고 있어요.',
    steps: [
      { label: '동전 넣고 집게 내리기', game: claw({ title: '양 인형 뽑기', guide: '집게가 인형 위에 왔을 때 멈춰요.', prizes: [{ name: '하얀 양', color: '#fbf3e2' }, { name: '분홍 양', color: '#f7c6d2' }, { name: '하늘색 양', color: '#cfe6f2' }] }), line: (result) => (result ? `${result} 인형이 데구루루 굴러 나왔어요!` : '아깝다! 귀에 걸렸다가 떨어졌어요.'), sound: 'clack', wait: 3, run: (result) => { drop = 0; won = result !== ''; } },
      { label: '한 번 더 도전하기', game: claw({ title: '이번에는 꼭', guide: '한 박자 먼저 누르는 게 비결이에요.', prizes: [{ name: '노란 양', color: '#f6dfa0' }, { name: '커다란 양', color: '#fbf3e2' }, { name: '분홍 양', color: '#f7c6d2' }] }), line: (result) => (result ? `${result}까지 식구가 늘었어요.` : '사장님이 안쓰러웠는지 하나를 꺼내 주셨어요.'), sound: 'clack', wait: 3, run: () => { drop = 0; won = true; } },
      { label: '품에 안겨 주기', line: '이름은 뭘로 할까요? 벌써 정이 들었어요.', clip: 'reach', hearts: true, wait: 2, view: { eye: [5.6, 1.5, 0.4], look: [5.6, 1.1, -2.6] } },
    ],
    finish: '가방이 인형으로 꽉 찼어요.',
    reset: () => (prize.visible = won = false),
  });

  // 카트 내기
  const pair = new Group();
  for (const [name, z] of [['kart-a', 0.72], ['kart-b', -0.72]] as const) {
    const kart = area.place(part(name), 0, 0, 0);
    kart.removeFromParent();
    kart.position.set(0, 0.03, z);
    pair.add(kart);
  }
  const track = (t: number) => {
    const a = -t;
    const c = Math.cos(a);
    return [4.7 + Math.sign(c) * 1.9 * Math.abs(c) ** 0.6, 0, 2.6 + Math.sin(a) * 1.5] as const;
  };
  area.add(
    new Ride(area, {
      id: 'arcade/race',
      label: '카트에 타기',
      at: [4.7, 0, 5.2],
      reach: 1.8,
      exit: { at: [4.7, 0, 5.4], heading: N },
      vehicle: pair,
      path: Array.from({ length: 97 }, (_, k) => track(-Math.PI / 2 + (k / 96) * Math.PI * 6)),
      seconds: 24,
      seats: [
        { at: [0, 0.36, 0.6] },
        { at: [0, 0.36, -0.84] },
      ],
      line: '진 사람이 저녁 사기. 세 바퀴예요!',
      start: '초록 불, 출발!',
      views: [
        { until: 0.2, eye: [2.6, 1.7, 2.6], look: [0, 0.6, 0] },
        { until: 0.45, eye: [0.3, 1.9, -3.4], look: [0, 0.5, 1.4] },
        { until: 0.7, eye: [-1.4, 1.1, 2.9], look: [0, 0.6, -0.2] },
        { until: 1, eye: [2.8, 2.4, -1.6], look: [0, 0.4, 0.4] },
      ],
      notes: [
        { when: 0.02, line: '부아앙! 뒤에서 바짝 따라와요.', sound: 'whoosh' },
        { when: 0.34, line: '두 바퀴째! 굽이에서 바퀴가 끼익 울어요.', sound: 'whoosh' },
        { when: 0.66, line: '마지막 바퀴! 지금 앞지를까요?', sound: 'bell' },
        { when: 0.95, line: '거의 동시에 들어왔어요!', sound: 'cheer' },
      ],
      tools: [{ icon: 'horn', label: '빵빵', act: () => {}, line: '비켜 주세요!' }, { icon: 'hand', label: '만세 하기', act: () => {}, clip: 'cheer' }],
      finish: '사진 판독 결과, 저녁은 반반 내기로 했어요.',
    }),
  );

  // 카운트다운 무대
  let left = 0;
  let party = false;
  let since = 0;
  let drawn = '';
  const board = area.canvas(6.4, 3.4, () => {}, { glow: true, detail: 90 });
  area.put(board.mesh, -0.2, 2.35, -7.29);
  const colors = ['#ff6f8a', '#ffd257', '#6fd8c8', '#a89af0', '#ff9f5a'];
  const paint = () => {
    const key = party ? `${Math.ceil(left)}-${Math.floor(since * 10)}` : `idle-${Math.floor(since * 2)}`;
    if (key === drawn) return;
    drawn = key;
    board.redraw((c, w, h) => {
      const back = c.createLinearGradient(0, 0, 0, h);
      back.addColorStop(0, '#26295a');
      back.addColorStop(1, '#5a3a7a');
      c.fillStyle = back;
      c.fillRect(0, 0, w, h);
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      for (let k = 0; k < 46; k++) {
        c.fillStyle = colors[k % 5];
        const fall = party && left <= 0 ? since * 90 : 0;
        c.fillRect((k * 61) % w, (k * 37 + fall * (1 + (k % 3) * 0.4)) % h, 7, 11);
      }
      c.fillStyle = '#fff6dc';
      if (!party) {
        c.font = `800 ${h * 0.17}px sans-serif`;
        c.fillText('카운트다운 파티', w / 2, h * 0.42);
        c.font = `600 ${h * 0.09}px sans-serif`;
        c.fillStyle = colors[Math.floor(since * 2) % 5];
        c.fillText('무대 앞으로 모여 주세요', w / 2, h * 0.64);
      } else if (left > 0) {
        c.font = `900 ${h * (0.62 + 0.16 * (left % 1))}px sans-serif`;
        c.fillText(String(Math.ceil(left)), w / 2, h * 0.54);
      } else {
        c.font = `900 ${h * 0.34}px sans-serif`;
        c.fillText('2027', w / 2, h * 0.4 + Math.sin(since * 5) * h * 0.02);
        c.font = `800 ${h * 0.13}px sans-serif`;
        c.fillStyle = '#ffd257';
        c.fillText('새해 복 많이 받으세요', w / 2, h * 0.7);
      }
    });
  };
  const confetti = falling(area, 'confetti', 320);
  confetti.level = 0;
  area.doing({
    id: 'arcade/parade',
    label: '무대 앞에서 함께 세기',
    at: [-0.2, 0, -3.6],
    reach: 1.9,
    places: [
      { at: [0.2, 0.02, -4.4], heading: N },
      { at: [-0.6, 0.02, -4.4], heading: N },
    ],
    view: { eye: [0.9, 1.9, -0.6], look: [-0.3, 1.8, -6.2] },
    line: '북소리가 점점 빨라지고 있어요.',
    steps: [
      { label: '응원 막대 두드리기', game: rhythm({ title: '퍼레이드 북', guide: '내려오는 점에 맞춰 두드려요.', lanes: 3, notes: Array.from({ length: 18 }, (_, k): [number, number, number] => [1.2 + k * 0.38, [0, 1, 0, 2][k % 4], [131, 196, 131, 262][k % 4]]) }), line: (result) => `${result.split('/')[0]}번! 무대 위의 사람이 우리를 가리켰어요.`, clip: 'cheer', sound: 'thud' },
      { label: '열부터 거꾸로 세기', line: '열! 아홉! 여덟! 다 같이 소리쳐요.', clip: 'cheer', sound: 'tick', wait: 7, view: { eye: [-0.2, 1.6, -1.2], look: [-0.2, 2.2, -6.8], still: true }, run: () => { party = true; left = 6; for (let k = 0; k < 6; k++) later(k, () => sound.tick(0.8)); later(6, () => { confetti.level = 1; sound.applause(); }); } },
      { label: '색종이 속에서 안아 주기', line: '새해 첫 포옹이에요. 머리 위에 색종이가 한가득.', clip: 'cheer', hearts: true, sound: 'cheer', wait: 2.6, view: { eye: [1.6, 1.4, -5.1], look: [-0.3, 1.15, -4.2], still: true } },
    ],
    finish: '바닥의 색종이를 한 장 주워 간직했어요.',
    reset: () => {
      party = false;
      confetti.level = 0;
      clear();
    },
  });

  // 숨은 정령
  const hiding: [number, number, number, number][] = [[-8.5, 0, -5.0, 0.5], [7.9, 0, -4.7, 0.2], [8.6, 0, 6.5, -2.4], [-3.6, 1.0, 6.4, N], [4.7, 0.82, 2.6, 0.6]];
  const sprites = hiding.map(([x, y, z, turn]) => area.place(part('sprite'), x, y, z, turn));
  const found = new Set<number>();
  const code = 'arcade/mission';
  let calm = 0;
  const find = (which: number, mine: boolean) => {
    if (found.has(which)) return;
    found.add(which);
    sound.sparkle();
    stage.say(found.size < 5 ? `${mine ? '찾았어요!' : `${stage.partnerName} 님이 찾았어요!`} 남은 정령은 ${5 - found.size}마리예요.` : '다섯을 다 찾았어요! 정령들이 춤을 춰요.');
    if (found.size < 5) return;
    stage.stamp(code);
    stage.me.playOnce('cheer');
    stage.world.hearts.emit(stage.motion.position, 1.6, 10);
    calm = 12;
  };
  area.add({
    named: new Map([[code, area.at(-0.4, 0, 1.6)]]),
    spots: hiding.map(([x, y, z]) => area.at(x, y, z)),
    update: (dt) => {
      if (calm > 0 && (calm -= dt) <= 0) found.clear();
    },
    prompts: (player) => hiding.flatMap(([x, y, z], which) => {
      const at = area.at(x, y, z);
      const distance = flatDistance(player, at);
      if (found.has(which) || distance > 1.7) return [];
      return [{ label: '정령 톡 건드리기', at: at.setY(y + 0.4), distance, act: () => { find(which, true); stage.sync.sendEvent({ type: 'doing', id: code, step: which }); } }];
    }),
    onEvent: (event) => {
      if (event.type === 'doing' && event.id === code) find(event.step, false);
    },
  });

  area.bench({ id: 'arcade-table', label: '잠깐 쉬기', seats: [[-6.9, 4.6], [-7.9, 4.6]], y: 0.45, heading: N, distance: 3.4 });
  area.onUpdate((dt, time) => {
    since += dt;
    if (party && left > 0) left -= dt;
    if (stage.world.area === area) paint();
    drop += dt;
    const down = drop < 1.2 ? drop / 1.2 : drop < 2.4 ? 1 - (drop - 1.2) / 1.2 : 0;
    hook.position.y = 2.32 - 0.36 * down;
    prize.visible = won && drop > 1.2;
    prize.position.y = 1.5 - 0.36 * down + 0.1;
    sprites.forEach((sprite, k) => {
      const seen = found.has(k);
      sprite.position.y = hiding[k][1] + (seen ? 0.5 + 0.18 * Math.abs(Math.sin(time * 4 + k)) : 0.03 * Math.sin(time * 2 + k));
      sprite.rotation.y = hiding[k][3] + (seen ? time * 3 : 0.3 * Math.sin(time * 0.8 + k));
    });
  });
};
