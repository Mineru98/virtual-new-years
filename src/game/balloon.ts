import { Quaternion, Vector3, type Object3D } from 'three';
import type { WorldEvent } from '../net/messages';
import { layout } from '../world/landmarks';
import { smoothstep } from '../world/noise';
import { flatDistance, type Activity, type Prompt, type Quit, type Stage } from './activity';

const REACH = 3.4;
/** 떠올라서 섬을 한 바퀴 돌고 내려오는 시간(초) */
const FLIGHT = 130;
const HEIGHT = 58;
/** 도는 원의 중심이 이륙한 곳에서 떨어진 정도 */
const CENTER: [number, number] = [74, -52];
/** messages.ts의 rideNames에서 열기구의 번호 */
const BALLOON = 3;

/** 둘이 타는 열기구. 떠오른 시각을 나눠서 두 화면이 같은 자리를 지난다. */
export class Balloon implements Activity {
  private seat: number | null = null;
  /** 떠오른 순간의 Date.now(). 땅에 있으면 null이다. */
  private began: number | null = null;
  private readonly group: Object3D;
  private readonly home: Vector3;
  private readonly turn = new Quaternion();
  private flame: Object3D | null = null;
  private sinceBlow = 9;
  private said = 0;
  focus: Vector3 | null = null;

  constructor(private readonly stage: Stage) {
    const { landmarks } = stage.world;
    this.group = landmarks.spots.get('balloon') as Object3D;
    this.home = this.group.position.clone();
    landmarks.when('balloon-flame', (node) => (this.flame = node));
  }

  get ride(): number {
    return this.seat === null ? 0 : BALLOON * 2 + this.seat;
  }

  private get flying(): number | null {
    if (this.began === null) return null;
    const t = (Date.now() - this.began) / 1000;
    return t < FLIGHT ? Math.max(0, t) : null;
  }

  onPartner(): void {
    const { companion } = this.stage;
    if (companion && this.seat !== null) companion.ride = BALLOON * 2 + (1 - this.seat);
  }

  prompts(player: Vector3): Prompt[] {
    if (this.seat !== null) return [];
    const distance = flatDistance(player, this.home);
    if (distance > REACH) return [];
    const { partner } = this.stage;
    const at = this.home.clone().add(new Vector3(0, 2.3, 0));
    if (partner?.real && partner.ride >> 1 === BALLOON) return [{ label: '상대 옆에 타기', at, distance: distance - 1, act: () => this.board() }];
    if (this.flying !== null) return [];
    return [{ label: '열기구 타기', at, distance: distance - 1, act: () => this.board() }];
  }

  quit(): Quit | null {
    return this.seat === null ? null : { label: this.flying === null ? '내리기' : '바로 내려가기', act: () => this.stop() };
  }

  private board(): void {
    const { stage } = this;
    stage.dropEverything();
    const { partner, companion } = stage;
    const theirs = partner && partner.ride >> 1 === BALLOON ? partner.ride & 1 : null;
    this.seat = theirs === null ? 0 : 1 - theirs;
    if (companion) companion.ride = BALLOON * 2 + (1 - this.seat);
    this.focus = new Vector3();
    const tall = stage.engine.camera.aspect < 1;
    stage.rig.chase = { distance: tall ? 9.5 : 8.2, height: 1.1, look: 1.4, turn: 0, widen: 6 };
    stage.rig.yaw = 1.2;
    stage.rig.pitch = -0.14;
    this.said = 0;
    if (theirs !== null && this.flying !== null) return;
    this.began = Date.now() + 2500;
    stage.sync.sendEvent({ type: 'ride', name: 'balloon', step: 'go', at: this.began });
    stage.say('버너에 불을 붙였어요. 곧 떠올라요.');
  }

  stop(): void {
    if (this.seat === null) return;
    const { stage } = this;
    const { companion } = stage;
    this.seat = null;
    this.focus = null;
    stage.rig.chase = null;
    const out = this.spot(0.5, 2.1);
    stage.motion.place(out.x, out.z, layout.balloon[2]);
    if (companion) {
      companion.ride = 0;
      companion.position.copy(this.spot(-0.5, 2.1));
    }
    // 함께 탄 사람이 남아 있으면 열기구는 계속 난다.
    if (!stage.partner?.real || stage.partner.ride >> 1 !== BALLOON) {
      this.began = null;
      stage.sync.sendEvent({ type: 'ride', name: 'balloon', step: 'stop', at: 0 });
    }
  }

  private spot(x: number, z: number): Vector3 {
    const heading = layout.balloon[2];
    return new Vector3(this.home.x + Math.cos(heading) * x + Math.sin(heading) * z, 0, this.home.z - Math.sin(heading) * x + Math.cos(heading) * z);
  }

  onEvent(event: WorldEvent): void {
    if (event.type !== 'ride' || event.name !== 'balloon') return;
    this.began = event.step === 'go' ? Math.min(event.at, Date.now() + 5000) : null;
  }

  update(dt: number, time: number): void {
    const { stage, group } = this;
    const t = this.flying;
    if (t === null) {
      if (this.began !== null) {
        this.began = null;
        if (this.seat !== null) stage.say('땅에 내려왔어요.');
      }
      group.position.lerp(this.home, 1 - Math.exp(-2 * dt));
      group.rotation.set(Math.sin(time * 0.6) * 0.008, layout.balloon[2], Math.cos(time * 0.5) * 0.008);
    } else {
      const lift = smoothstep(0, 22, t) * (1 - smoothstep(FLIGHT - 24, FLIGHT, t));
      const round = smoothstep(8, FLIGHT - 10, t) * Math.PI * 2;
      const [cx, cz] = CENTER;
      // 이륙한 곳에서 출발해서 중심 둘레를 한 바퀴 돈다.
      group.position.set(this.home.x + cx - cx * Math.cos(round) + cz * Math.sin(round), 0, this.home.z + cz - cz * Math.cos(round) - cx * Math.sin(round));
      const ground = Math.max(0, stage.world.land.heightAt(group.position.x, group.position.z));
      const height = this.home.y + (HEIGHT + 3 * Math.sin(t * 0.21)) * lift;
      group.position.y = Math.max(height, lift > 0.5 ? ground + 14 : 0);
      group.rotation.set(Math.sin(time * 0.5) * 0.014, layout.balloon[2] + Math.sin(t * 0.05) * 0.3, Math.cos(time * 0.42) * 0.014);
      this.narrate(t);
    }
    group.updateMatrixWorld(true);

    const burning = t !== null && (t < 20 || (t < FLIGHT - 28 && t % 13 < 2.2));
    if (this.flame) {
      const size = burning ? 1.1 + 0.25 * Math.sin(time * 31) : 0.0001;
      this.flame.scale.set(Math.min(1, size), size, Math.min(1, size));
      this.flame.visible = burning;
    }
    this.sinceBlow += dt;
    if (burning && this.sinceBlow > 0.9) {
      this.sinceBlow = 0;
      stage.sound.blow(1 / (1 + (flatDistance(stage.motion.position, group.position) / 14) ** 2));
    }

    const { partner } = stage;
    if (partner && partner.ride >> 1 === BALLOON) {
      this.stand(partner.avatar.group, partner.ride & 1);
      partner.position.copy(partner.avatar.group.position);
    }
    if (this.seat === null || !this.focus) return;
    this.stand(stage.me.group, this.seat);
    this.focus.copy(group.position).setY(group.position.y + 0.1);
    stage.motion.position.copy(this.focus);
    stage.motion.speed = 0;
  }

  private narrate(t: number): void {
    if (this.seat === null) return;
    const { stage } = this;
    const lines: [number, string][] = [
      [20, '마을과 관람차가 작아졌어요. 화면을 끌어서 둘러보세요.'],
      [48, '해안 도로를 따라 바다 쪽으로 가고 있어요.'],
      [84, '눈 덮인 산과 얼음 못이 보여요.'],
    ];
    const next = lines[this.said];
    if (next && t > next[0]) {
      this.said++;
      stage.say(next[1]);
      if (this.said === 2) {
        stage.stamp('balloon');
        stage.me.playOnce('cheer');
        stage.companion?.avatar.playOnce('cheer');
      }
    }
  }

  private stand(group: Object3D, seat: number): void {
    group.position.set(seat === 0 ? 0.4 : -0.4, 0.08, 0).applyMatrix4(this.group.matrixWorld);
    // 둘 다 바다가 있는 동쪽을 바라본다.
    group.quaternion.copy(this.group.quaternion).multiply(this.turn.setFromAxisAngle(up, Math.PI / 2 - layout.balloon[2]));
  }
}

const up = new Vector3(0, 1, 0);
