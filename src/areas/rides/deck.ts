import { BufferAttribute, BufferGeometry, Group, Mesh, MeshStandardMaterial, Vector3, type Object3D } from 'three';
import { createWake } from '../../travel/vehicles';
import { trip } from '../../travel/trip';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { tune } from '../../world/air';
import { drift } from '../../world/water';
import type { Area } from '../area';

/** 배를 따라오는 갈매기 */
class Gulls {
  readonly group = new Group();
  private readonly birds: { root: Group; wings: Mesh[]; phase: number; radius: number }[] = [];
  /** 과자를 던진 자리. 가까운 새가 받으러 온다. */
  treat: Vector3 | null = null;

  constructor(count: number) {
    const white = tune(new MeshStandardMaterial({ color: '#f4f3ef', roughness: 0.8, side: 2 }), undefined, 'plain');
    const wing = new BufferGeometry();
    wing.setAttribute('position', new BufferAttribute(new Float32Array([0, 0, 0.12, 0, 0, -0.14, 0.42, 0.05, -0.02, 0.42, 0.05, -0.02, 0, 0, -0.14, 0.78, 0, -0.16]), 3));
    wing.computeVertexNormals();
    const body = new BufferGeometry();
    body.setAttribute('position', new BufferAttribute(new Float32Array([0, 0.02, 0.3, -0.06, 0, 0, 0.06, 0, 0, 0, -0.05, 0.02, 0.06, 0, 0, -0.06, 0, 0, 0, 0.02, 0.3, 0, -0.05, 0.02, -0.06, 0, 0, 0, 0.02, 0.3, 0.06, 0, 0, 0, -0.05, 0.02, -0.06, 0, 0, -0.05, 0.02, -0.28, 0.06, 0, 0, 0.06, 0, 0, -0.05, 0.02, -0.28, 0.05, 0.02, -0.28]), 3));
    body.computeVertexNormals();
    for (let i = 0; i < count; i++) {
      const root = new Group();
      const right = new Mesh(wing, white);
      const left = new Mesh(wing, white);
      left.scale.x = -1;
      root.add(new Mesh(body, white), right, left);
      this.group.add(root);
      this.birds.push({ root, wings: [right, left], phase: i * 1.7, radius: 5.5 + (i % 3) * 1.8 });
    }
  }

  update(dt: number, time: number): void {
    this.birds.forEach(({ root, wings, phase, radius }, i) => {
      const angle = time * 0.22 + phase;
      const goal = new Vector3(Math.sin(angle) * radius, 6.2 + Math.sin(time * 0.6 + phase) * 1.1, 11 + Math.cos(angle * 1.3) * 5);
      if (this.treat && i < 3) goal.copy(this.treat).add(new Vector3((i - 1) * 0.7, 0.4 + i * 0.25, 0));
      const before = root.position.clone();
      root.position.lerp(goal, 1 - Math.exp(-(this.treat && i < 3 ? 2.6 : 1.4) * dt));
      const move = root.position.clone().sub(before);
      root.rotation.y = Math.atan2(move.x, move.z + 0.05 * dt * 20);
      const flap = Math.sin(time * (this.treat && i < 3 ? 11 : 6) + phase) * 0.55;
      wings[0].rotation.z = flap;
      wings[1].rotation.z = -flap;
    });
  }
}

/** 여객선 갑판. 배는 가만히 있고 바다가 뒤로 흐른다. */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('ship');
  for (const name of ['ship', 'ship-gate-l', 'ship-gate-r']) area.group.add(nodes.get(name) as Object3D);
  const flag = new Group();
  flag.position.set(0, 4.45, -17.1);
  area.group.add(flag);
  const cloth = nodes.get('ship-flag') as Object3D;
  flag.attach(cloth);
  area.openSea();
  area.floor = 'stone';
  area.waves = 0.7;
  area.arrive = [0, 9, 0];
  // 카메라가 선실 안으로 들어가지 않게 한다.
  area.cage = [[-9, 9, 5, 26, 12]];
  area.walk = [[-4, 4, 1.8, 6], [-3.75, 3.75, 5.9, 9], [-3.2, 3.2, 8.9, 11], [-2.4, 2.4, 10.9, 13], [-1.35, 1.35, 12.9, 14.9]];
  area.deck(0, 8.4, 4.5, 7.2, 1.9);
  area.box(1.75, 5.55, 1.02, 0.35);
  area.box(-1.75, 5.55, 1.02, 0.35);
  area.lamp(0, 4.6, 6, { power: 12, reach: 12 });
  area.bench({ id: 'deck-l', label: '뱃머리 보고 앉기', seats: [[2.08, 5.6], [1.42, 5.6]], y: 2.32, heading: 0, view: Math.PI - 0.5, distance: 4 });
  area.bench({ id: 'deck-r', label: '바다 보고 앉기', seats: [[-1.42, 5.6], [-2.08, 5.6]], y: 2.32, heading: 0, distance: 4 });

  const wake = createWake(16, 60);
  wake.position.z = -14;
  const bow = createWake(13, 34);
  bow.position.z = 15;
  area.group.add(wake, bow);

  const gulls = new Gulls(7);
  area.group.add(gulls.group);
  const { timing, choose } = games(area.stage.sound);

  area.doing({
    id: 'deck/bow',
    label: '뱃머리에 서기',
    at: [0, 1.9, 13.4],
    places: [
      { at: [0.35, 1.9, 13.8], heading: 0 },
      { at: [-0.35, 1.9, 13.8], heading: 0 },
    ],
    view: { eye: [2.4, 3.5, 17.6], look: [0, 2.75, 12.6] },
    line: '바람이 정면에서 불어와요.',
    steps: [
      { label: '두 팔 벌리기', line: '파도 위를 나는 것 같아요.', clip: 'cheer', hearts: true, wait: 2.2 },
      { label: '바다에 대고 외치기', game: choose('바다에 대고 뭐라고 외칠까요?', [{ name: '새해 복 많이 받으세요!' }, { name: '올해도 같이 놀자!' }, { name: '사랑해!' }, { name: '야호!' }]), line: (result) => `“${result}”`, clip: 'cheer', sound: 'cheer', wait: 2.6 },
      { label: '앞을 바라보기', line: () => `저 앞에 ${josa(trip.toName, '이/가')} 있어요.`, wait: 3, view: { eye: [0, 3.9, 10], look: [0, 2.6, 22] } },
    ],
    finish: '바람이 차요. 손을 꼭 잡아요.',
  });

  area.doing({
    id: 'deck/gulls',
    label: '갈매기에게 과자 주기',
    at: [3.3, 1.9, 7.6],
    places: [
      { at: [3.55, 1.9, 8.1], heading: Math.PI / 2 },
      { at: [3.55, 1.9, 7.2], heading: Math.PI / 2 },
    ],
    view: { eye: [-0.6, 3.6, 10.2], look: [4.4, 3.0, 7.4] },
    line: '새우 맛 과자를 꺼내자 갈매기가 모여들어요.',
    steps: [
      { label: '과자 내밀기', line: '손을 높이 들고 가만히 기다려요.', clip: 'wave', wait: 2.4, run: () => (gulls.treat = new Vector3(5.6, 4, 7.6)) },
      { label: '때 맞춰 던지기', game: timing({ title: '갈매기 간식', guide: '갈매기가 가까이 왔을 때 던져요.', button: '던지기', rounds: 3 }), line: (result) => `${result.split('/')[0]}번 받아먹었어요.`, clip: 'throw', sound: 'whoosh', hearts: true },
      { label: '손 흔들기', line: '배부른 갈매기가 한 바퀴 돌고 멀어져요.', clip: 'wave', run: () => (gulls.treat = null) },
    ],
    finish: '남은 과자는 우리가 먹어요.',
    reset: () => (gulls.treat = null),
  });

  area.onUpdate((dt, time) => {
    drift.value.y += dt * 7;
    gulls.update(dt, time);
    flag.rotation.y = Math.sin(time * 1.9) * 0.16;
    area.stage.sound.setJet(0.18);
  });
};
