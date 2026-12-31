import {
  AnimationMixer,
  Bone,
  Group,
  LoopOnce,
  Mesh,
  Quaternion,
  Vector3,
  type AnimationAction,
  AnimationClip,
  type MeshStandardMaterial,
  type Object3D,
} from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { MOVING_LAYER } from '../core/engine';
import { tune } from '../world/air';
import { createContactShadow } from '../world/contact-shadow';

/** 해를 등지고 서도 얼굴이 보이도록 보는 쪽에서 옅은 빛을 더하고, 해 쪽 가장자리를 밝힌다. */
const figure = (material: MeshStandardMaterial): MeshStandardMaterial =>
  tune(
    material,
    (shader) => {
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', '#include <common>\nuniform vec3 uFill, uKeyDir, uKeyColor;\nuniform float uInside;')
        .replace(
          '#include <aomap_fragment>',
          `#include <aomap_fragment>
  vec3 look = normalize(vViewPosition);
  float face = max(dot(normal, look), 0.0);
  reflectedLight.indirectDiffuse += diffuseColor.rgb * (uFill * 0.3 + uKeyColor * 0.1 * (1.0 - uInside)) * face * face;
  vec3 sunView = normalize((viewMatrix * vec4(uKeyDir, 0.0)).xyz);
  float rim = pow(1.0 - face, 3.0) * max(dot(-look, sunView) * 0.5 + 0.5, 0.0) * max(dot(normal, sunView) + 0.35, 0.0);
  reflectedLight.indirectSpecular += uKeyColor * rim * 0.75 * (1.0 - uInside);`,
        );
    },
    'figure',
  );

export const clipNames = [
  'idle',
  'walk',
  'run',
  'skate',
  'sit',
  'heart-left',
  'heart-right',
  'roll',
  'roast',
  'wave',
  'throw',
  'reach',
  'pull',
  'push',
  'cheer',
  'release',
] as const;

export type ClipName = (typeof clipNames)[number];

export type Side = 'left' | 'right';

/** 이동 속도 1배로 재생할 때의 속도(m/s) */
const clipSpeed: Partial<Record<ClipName, number>> = { walk: 1.5, run: 3.6, roll: 1, skate: 4 };

const FADE = 0.22;
const BOW_SECONDS = 2.8;
/** 뛰어오르기 전에 웅크리는 시간과 내려앉은 뒤 무릎을 펴는 시간(초) */
const CROUCH = 0.09;
const LAND = 0.26;
const LEAP_SPEED = 4.7;
const LEAP_GRAVITY = 13.5;

/** 웃는 얼굴로 하는 동작 */
const happyClips = new Set<ClipName | null>(['heart-left', 'heart-right', 'wave', 'cheer']);

/** 캐릭터 모델 하나와 그 동작을 관리한다. */
export class Avatar {
  readonly group = new Group();
  private readonly mixer: AnimationMixer;
  private readonly actions = new Map<ClipName, AnimationAction>();
  private readonly holdPose: Record<Side, Map<Bone, Quaternion>> = { left: new Map(), right: new Map() };
  private readonly holdWeight: Record<Side, number> = { left: 0, right: 0 };
  private readonly bones = new Map<string, Object3D>();
  private readonly face: Mesh[] = [];
  private base: ClipName = 'idle';
  private once: ClipName | null = null;
  private onceAction: AnimationAction | undefined;
  /** 앉은 채로 하는 동작. 다리는 앉은 자세이고 팔과 머리만 움직인다. */
  private readonly seated = new Map<ClipName, AnimationAction>();
  private blinkAt = 2;
  private smile = 0;
  private time = 0;
  /** 절을 시작한 뒤 지난 시간. 절하고 있지 않으면 null이다. */
  private bowing: number | null = null;
  holding: Side | null = null;
  /** 뛰는 중이면 그 상태. time은 지금 단계에 들어선 뒤 지난 시간이다. */
  private leaping: { phase: 'crouch' | 'air' | 'land'; time: number; y: number; v: number; spin: boolean } | null = null;
  private readonly body: Object3D;
  /** 방금 땅에 내려앉았으면 true. 소리와 발자국에 쓰고 나서 false로 되돌린다. */
  landed = false;

  constructor(gltf: Pick<GLTF, 'scene' | 'animations'>) {
    this.body = gltf.scene;
    this.group.add(gltf.scene, createContactShadow(0.92, 0.68));
    this.mixer = new AnimationMixer(gltf.scene);
    this.group.traverse((node) => node.layers.set(MOVING_LAYER));
    gltf.scene.traverse((node) => {
      if (node instanceof Bone || node.name.startsWith('hand-')) this.bones.set(node.name, node);
      if (!(node instanceof Mesh)) return;
      node.frustumCulled = false;
      node.castShadow = true;
      node.receiveShadow = true;
      node.material = figure(node.material as MeshStandardMaterial);
      if (node.morphTargetDictionary) this.face.push(node);
    });
    for (const clip of gltf.animations) this.register(clip);
    this.mixer.addEventListener('finished', () => this.finishOnce());
    this.actions.get('idle')?.play();
  }

  private register(clip: AnimationClip): void {
    if (clip.name === 'hold-left' || clip.name === 'hold-right') {
      this.readHoldPose(clip, clip.name === 'hold-left' ? 'left' : 'right');
      return;
    }
    const name = clipNames.find((candidate) => candidate === clip.name);
    if (!name) return;
    const action = this.mixer.clipAction(clip);
    if (clipNames.indexOf(name) >= clipNames.indexOf('wave')) {
      action.setLoop(LoopOnce, 1);
      action.clampWhenFinished = true;
    }
    this.actions.set(name, action);
  }

  /** 손잡기 자세에서 그쪽 팔의 회전만 가져온다. */
  private readHoldPose(clip: AnimationClip, side: Side): void {
    const suffix = side === 'left' ? '-l' : '-r';
    for (const track of clip.tracks) {
      const match = /^(.+)\.quaternion$/.exec(track.name);
      const bone = match ? this.bones.get(match[1]) : undefined;
      if (bone instanceof Bone && bone.name.endsWith(suffix) && /arm|hand|shoulder/.test(bone.name)) {
        this.holdPose[side].set(bone, new Quaternion().fromArray(track.values as unknown as number[], 0));
      }
    }
  }

  get clip(): ClipName {
    return this.base;
  }

  /** 반복 동작을 바꾼다. speed는 이동 속도(m/s)이며 걸음 속도를 맞추는 데 사용한다. */
  setBase(name: ClipName, speed = 0): void {
    const action = this.actions.get(name);
    const natural = clipSpeed[name];
    if (action) action.timeScale = natural && speed > 0 ? Math.max(0.55, Math.min(1.7, speed / natural)) : 1;
    if (name === this.base) return;
    const previous = this.actions.get(this.base);
    this.base = name;
    if (this.once) return;
    this.swap(previous, action, FADE);
  }

  /** 한 번 하는 동작이나 절을 한다. */
  act(name: ClipName | 'bow'): void {
    if (name === 'bow') this.bowing = 0;
    else this.playOnce(name);
  }

  /** 허리를 숙였다가 일어난다. 동작 파일에 없는 자세라서 뼈를 직접 굽힌다. */
  private bend(dt: number): void {
    if (this.bowing === null) return;
    this.bowing += dt;
    const t = this.bowing / BOW_SECONDS;
    if (t >= 1) {
      this.bowing = null;
      return;
    }
    const depth = Math.min(1, Math.min(t / 0.3, (1 - t) / 0.3));
    const angle = depth * depth * (3 - 2 * depth);
    for (const [name, amount] of [['spine', 0.62], ['chest', 0.32], ['neck', 0.22]] as const) this.bones.get(name)?.rotateX(angle * amount);
  }

  /** 발이 땅에서 떨어져 있으면 true */
  get airborne(): boolean {
    return this.leaping?.phase === 'air';
  }

  /** 제자리에서 뛰어오른다. 이미 뛰고 있으면 false이다. spin이면 공중에서 한 바퀴 돈다. */
  leap(spin = false): boolean {
    if (this.leaping && this.leaping.phase !== 'land') return false;
    this.leaping = { phase: 'crouch', time: 0, y: 0, v: 0, spin };
    return true;
  }

  /** 뛰는 높이와 자세를 계산한다. 캐릭터의 자리는 그대로 두고 몸만 띄우므로 그림자는 땅에 남는다. */
  private fly(dt: number): void {
    const leap = this.leaping;
    if (!leap) return;
    leap.time += dt;
    let bend = 0;
    let tuck = 0;
    let arms = 0;
    if (leap.phase === 'crouch') {
      bend = Math.min(1, leap.time / CROUCH) * 0.8;
      arms = -0.35 * bend;
      if (leap.time >= CROUCH) Object.assign(leap, { phase: 'air', time: 0, v: LEAP_SPEED });
    } else if (leap.phase === 'air') {
      leap.v -= LEAP_GRAVITY * dt;
      leap.y += leap.v * dt;
      const t = Math.min(1, (leap.time * LEAP_GRAVITY) / (2 * LEAP_SPEED));
      tuck = Math.sin(Math.PI * t) ** 0.8;
      arms = Math.min(1, t * 5) * (1 - 0.35 * t);
      if (leap.y <= 0 && leap.v < 0) {
        Object.assign(leap, { phase: 'land', time: 0, y: 0 });
        this.landed = true;
      }
    } else {
      const t = leap.time / LAND;
      bend = Math.sin(Math.PI * Math.min(1, 0.25 + t * 0.75)) * 0.9;
      arms = 0.65 * (1 - Math.min(1, t));
      if (t >= 1) this.leaping = null;
    }
    const legs = bend * 0.62 + tuck * 0.72;
    for (const side of ['l', 'r'] as const) {
      const more = side === 'l' ? 1 : 0.72;
      const flex = legs * (tuck > 0 ? more : 1);
      this.bones.get(`upper-leg-${side}`)?.rotateX(-flex);
      this.bones.get(`lower-leg-${side}`)?.rotateX(flex * (tuck > 0 ? 1.7 : 2));
      this.bones.get(`foot-${side}`)?.rotateX(tuck > 0 ? tuck * 0.5 : -flex);
    }
    this.bones.get('spine')?.rotateX(bend * 0.34 + tuck * 0.1);
    this.raise(arms);
    this.body.position.y = leap.y - (1 - Math.cos(bend * 0.62)) * 0.62;
    const { spin, phase, time } = leap;
    this.body.rotation.y = spin && phase === 'air' ? Math.min(1, (time * LEAP_GRAVITY) / (2 * LEAP_SPEED)) * Math.PI * 2 : 0;
    if (!this.leaping) this.body.position.y = 0;
  }

  /** 두 팔을 옆으로 벌려 든다. 손을 잡고 있는 팔은 그대로 둔다. */
  private raise(amount: number): void {
    for (const side of ['left', 'right'] as const) {
      const weight = 1 - this.holdWeight[side];
      const arm = this.bones.get(side === 'left' ? 'upper-arm-l' : 'upper-arm-r');
      if (!arm?.parent || weight < 0.05) continue;
      // 몸을 기준으로 옆으로 드는 축을 팔의 좌표로 옮겨서 돌린다.
      const axis = new Vector3(0, 0, side === 'left' ? 1 : -1).applyQuaternion(this.group.getWorldQuaternion(new Quaternion()));
      const turn = new Quaternion().setFromAxisAngle(axis.applyQuaternion(arm.parent.getWorldQuaternion(new Quaternion()).invert()).normalize(), amount * 1.15 * weight);
      arm.quaternion.premultiply(turn);
    }
  }

  /** 한 번 재생하고 원래 동작으로 돌아간다. */
  playOnce(name: ClipName): void {
    const action = this.base === 'sit' ? this.whileSitting(name) : this.actions.get(name);
    if (!action) return;
    const previous = this.once ? this.onceAction : this.actions.get(this.base);
    this.once = name;
    this.onceAction = action;
    action.reset();
    this.swap(previous === action ? undefined : previous, action, 0.12);
  }

  private whileSitting(name: ClipName): AnimationAction | undefined {
    const made = this.seated.get(name);
    if (made) return made;
    const clip = this.actions.get(name)?.getClip();
    const sit = this.actions.get('sit')?.getClip();
    if (!clip || !sit) return undefined;
    const below = (track: string) => /^(hips|hem|upper-leg|lower-leg|foot|toe)/.test(track);
    const action = this.mixer.clipAction(new AnimationClip(`${name}-sit`, clip.duration, [...clip.tracks.filter((track) => !below(track.name)), ...sit.tracks.filter((track) => below(track.name)).map((track) => track.clone())]));
    action.setLoop(LoopOnce, 1);
    action.clampWhenFinished = true;
    this.seated.set(name, action);
    return action;
  }

  private finishOnce(): void {
    if (!this.once) return;
    const done = this.onceAction;
    this.once = null;
    this.swap(done, this.actions.get(this.base), FADE);
  }

  private swap(from: AnimationAction | undefined, to: AnimationAction | undefined, seconds: number): void {
    if (!to) return;
    to.enabled = true;
    to.setEffectiveWeight(1);
    if (!to.isRunning()) to.play();
    if (from && from !== to) to.crossFadeFrom(from, seconds, false);
  }

  attach(object: Object3D, side: Side): void {
    (this.bones.get(side === 'left' ? 'hand-l' : 'hand-r') ?? this.group).add(object);
  }

  /** 손에 든 막대(+Y로 뻗은 물건)가 손목의 회전과 관계없이 앞쪽을 향하게 한다. lift는 위로 드는 각도이다. */
  pointForward(held: Object3D, lift: number): void {
    if (!held.parent) return;
    const hand = held.parent.getWorldQuaternion(new Quaternion()).invert();
    const forward = new Quaternion().setFromAxisAngle(new Vector3(1, 0, 0), Math.PI / 2 - lift);
    held.quaternion.copy(hand).multiply(this.group.quaternion).multiply(forward);
  }

  handPosition(side: Side, target: Vector3): Vector3 {
    const bone = this.bones.get(side === 'left' ? 'hand-l' : 'hand-r');
    if (bone) return bone.getWorldPosition(target);
    return target.set(side === 'left' ? 0.36 : -0.36, 0.75, 0.1).applyMatrix4(this.group.matrixWorld);
  }

  update(dt: number): void {
    this.time += dt;
    // 공중에서는 걸음이 멈춘 듯이 다리를 벌린 채로 난다.
    this.mixer.update(this.airborne && this.base !== 'sit' ? dt * 0.2 : dt);
    for (const side of ['left', 'right'] as const) {
      const target = this.holding === side ? 1 : 0;
      this.holdWeight[side] += (target - this.holdWeight[side]) * (1 - Math.exp(-7 * dt));
      if (this.holdWeight[side] < 0.01) continue;
      for (const [bone, rotation] of this.holdPose[side]) bone.quaternion.slerp(rotation, this.holdWeight[side]);
    }
    this.bend(dt);
    this.fly(dt);
    this.blink();
    this.updateSmile(dt);
  }

  private blink(): void {
    if (this.time > this.blinkAt + 0.16) this.blinkAt = this.time + 1.8 + Math.random() * 3.4;
    const closed = this.time > this.blinkAt ? Math.sin(((this.time - this.blinkAt) / 0.16) * Math.PI) : 0;
    this.setFace('blink', Math.max(0, closed));
  }

  /** 손을 잡고 있거나 즐거운 동작을 할 때 웃는다. */
  private updateSmile(dt: number): void {
    const happy = this.holding !== null || happyClips.has(this.base) || happyClips.has(this.once);
    this.smile += ((happy ? 1 : 0) - this.smile) * (1 - Math.exp(-6 * dt));
    this.setFace('smile', this.smile);
  }

  private setFace(name: 'blink' | 'smile', value: number): void {
    for (const mesh of this.face) {
      const index = mesh.morphTargetDictionary?.[name];
      if (index !== undefined && mesh.morphTargetInfluences) mesh.morphTargetInfluences[index] = value;
    }
  }
}
