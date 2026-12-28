import { CanvasTexture, DoubleSide, Mesh, ShaderMaterial, Vector3, type Matrix4, type MeshStandardMaterial, type Object3D, type Texture } from 'three';
import type { WorldEvent } from '../net/messages';
import { wishWriter } from '../ui/sheets';
import { outputChunk } from '../world/air';
import { coast, places } from '../world/places';
import type { World } from '../world/world';
import { flatDistance, type Activity, type Prompt, type Stage, type Tool } from './activity';
import type { Shot } from '../player/camera-rig';
import { burst, skyView } from './bell';
import type { Rest } from './rest';

const REACH = 2.4;
const HOLD_SECONDS = 1;
const LIFE = 150;
const WATCH_SECONDS = 7.5;
const LIMIT = 24;
const HANDWRITING = "'Nanum Pen Script', 'Gowun Dodum', sans-serif";

interface PaperLantern {
  body: Object3D;
  ink: CanvasTexture;
  glow: { value: number };
}

interface Lantern extends PaperLantern {
  age: number;
  seed: number;
  start: Vector3;
}

/** 등불에 손글씨로 쓸 소원. 글씨가 있는 곳만 불투명하다. */
function inkTexture(wish: string): CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 256;
  const context = canvas.getContext('2d') as CanvasRenderingContext2D;
  const texture = new CanvasTexture(canvas);
  texture.anisotropy = 4;
  const write = () => {
    context.clearRect(0, 0, 512, 256);
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    let size = 150;
    do {
      context.font = `${size}px ${HANDWRITING}`;
      size -= 6;
    } while (context.measureText(wish).width > 480 && size > 40);
    context.fillText(wish, 256, 128);
    texture.needsUpdate = true;
  };
  write();
  // 상대 휴대폰에서는 손글씨 글꼴이 아직 없을 수 있으므로 받은 뒤에 다시 쓴다.
  void document.fonts.load(`40px ${HANDWRITING}`, wish).then(write);
  return texture;
}

/** 안에서 촛불이 비치는 한지. 앞쪽(+Z)에 글씨가 놓이고, 글씨가 있는 곳은 빛이 덜 새어 나온다. */
function paperMaterial(paper: Texture | null, ink: Texture, glow: { value: number }, place: Matrix4): ShaderMaterial {
  return new ShaderMaterial({
    side: DoubleSide,
    uniforms: { uPaper: { value: paper }, uInk: { value: ink }, uGlow: glow, uPlace: { value: place } },
    vertexShader: /* glsl */ `
uniform mat4 uPlace;
varying vec2 vUv;
varying vec3 vPlace;
void main() {
  vUv = uv;
  vPlace = (uPlace * vec4(position, 1.0)).xyz;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`,
    fragmentShader: /* glsl */ `
uniform sampler2D uPaper, uInk;
uniform float uGlow;
varying vec2 vUv;
varying vec3 vPlace;
void main() {
  vec3 color = texture2D(uPaper, vUv).rgb * uGlow;
  // 등불을 감싸는 각도를 글씨의 가로 위치로 쓴다.
  vec2 at = vec2(atan(vPlace.x, vPlace.z) / 1.9 + 0.5, (vPlace.y - 0.19) / 0.3);
  float ink = texture2D(uInk, at).a * step(abs(at.x - 0.5), 0.5) * step(abs(at.y - 0.5), 0.5);
  if (gl_FrontFacing) color *= 1.0 - ink * 0.88;
  gl_FragColor = vec4(color, 1.0);
  ${outputChunk}
}`,
  });
}

function createLantern(world: World, wish: string): PaperLantern {
  const body = world.prop('wish-lantern');
  const ink = inkTexture(wish);
  const glow = { value: 0 };
  body.updateMatrixWorld(true);
  body.traverse((node) => {
    if (!(node instanceof Mesh)) return;
    node.material = paperMaterial((node.material as MeshStandardMaterial).emissiveMap, ink, glow, node.matrixWorld.clone());
    node.castShadow = false;
  });
  return { body, ink, glow };
}

/** 소원 등불과 불꽃놀이, 광장에서 한꺼번에 띄우는 천등 */
export class SkyShow implements Activity {
  private readonly flying: Lantern[] = [];
  private watching: { lantern: Lantern; left: number } | null = null;
  private readonly look = { position: new Vector3(), target: new Vector3() };
  private readonly lanternAt: Vector3;
  private readonly fireworkAt: Vector3;
  private readonly swarmAt: Vector3;
  private cooldown = 0;
  /** 쏘아 올린 불꽃을 더 올려다볼 시간(초) */
  private gazing = 0;
  private readonly sky = { position: new Vector3(), target: new Vector3() };

  constructor(
    private readonly stage: Stage,
    private readonly rest: Rest,
  ) {
    const { landmarks } = stage.world;
    this.lanternAt = landmarks.at('lantern', 0, 0, 0);
    this.fireworkAt = landmarks.at('firework', 0, 0, 0);
    this.swarmAt = new Vector3(places.plaza.x - 2, 0, places.plaza.z + 1).setY(stage.world.terrain.heightAt(places.plaza.x - 2, places.plaza.z + 1));
  }

  get view(): Shot | null {
    return this.gazing > 0 ? skyView(this.stage, this.sky) : null;
  }

  get spots(): Vector3[] {
    return [this.lanternAt, this.fireworkAt, this.swarmAt];
  }

  prompts(player: Vector3): Prompt[] {
    if (this.watching || this.stage.held) return [];
    const near = (at: Vector3, label: string, act: () => void): Prompt[] => {
      const distance = flatDistance(player, at);
      return distance > REACH ? [] : [{ label, at: at.clone().add(new Vector3(0, 1.8, 0)), distance, act }];
    };
    return [
      ...near(this.lanternAt, '소원 등불 띄우기', () => this.write()),
      ...near(this.fireworkAt, '불꽃 쏘아 올리기', () => this.fire()),
      ...near(this.swarmAt, '천등 한꺼번에 띄우기', () => this.swarm()),
    ];
  }

  tools(): Tool[] {
    if (!this.rest.at?.id.startsWith('bench') || this.stage.motion.position.x < 30) return [];
    return [{ icon: 'firework', label: '불꽃 쏘기', act: () => this.fire() }];
  }

  /** 낮이면 밤으로 바꾼 뒤에 쏜다. */
  private fire(): void {
    const { stage } = this;
    if (this.cooldown > 0) return;
    this.cooldown = 0.5;
    if (stage.world.daylight.elevation > -3) {
      stage.setClock(23 * 60 + 30);
      stage.say('불꽃이 잘 보이도록 밤이 되었어요.');
      this.cooldown = 2.6;
      return;
    }
    const { x, z } = stage.motion.position;
    const across = z + (Math.random() - 0.5) * 60;
    const at = new Vector3(Math.max(coast(across) + 70, x + 85) + Math.random() * 35, 0, across);
    const seed = Math.floor(Math.random() * 1e6);
    burst(stage, at, seed);
    stage.sync.sendEvent({ type: 'firework', at: [Math.round(at.x), 0, Math.round(at.z)], seed });
    stage.stamp('firework');
    this.gazing = 6.5;
  }

  private swarm(): void {
    const { stage } = this;
    if (this.cooldown > 0) return;
    this.cooldown = 20;
    const seed = Math.floor(Math.random() * 1e6);
    if (stage.world.daylight.elevation > -3) stage.setClock(19 * 60 + 40);
    this.releaseAll(seed);
    stage.sync.sendEvent({ type: 'show', name: `lanterns:${seed}` });
    stage.say('광장 가득 천등이 떠올라요. 하늘을 올려다보세요.');
    stage.rig.pitch = 0.3;
    stage.stamp('lanterns');
  }

  private releaseAll(seed: number): void {
    const { world, sound } = this.stage;
    world.lanterns.release(this.swarmAt, 19, 80, seed, (x, z) => world.terrain.heightAt(x, z));
    sound.sparkle();
  }

  private write(): void {
    this.stage.open((close) =>
      wishWriter(
        '소원 등불',
        '등불 띄우기',
        (wish) => {
          close();
          this.release(wish);
        },
        close,
      ),
    );
  }

  private release(wish: string): void {
    const { me, motion, sync, sound, rig } = this.stage;
    me.playOnce('release');
    // 바다를 바라보며 띄우고, 뒤에서 살짝 비켜난 곳에서 떠오르는 모습을 본다.
    const heading = 1.45;
    motion.heading = heading;
    const ahead = new Vector3(Math.sin(heading), 0, Math.cos(heading));
    const aside = new Vector3(ahead.z, 0, -ahead.x);
    const at = motion.position.clone().addScaledVector(ahead, 0.42).add(new Vector3(0, 0.72, 0));
    this.look.position.copy(at).addScaledVector(ahead, -3.6).addScaledVector(aside, 0.8).setY(motion.position.y + 0.9);
    this.look.target.copy(at);
    // 혼자 둘러볼 때는 상대가 등불을 가리지 않게 옆으로 비켜선다.
    const beside = motion.position.clone().addScaledVector(aside, -0.85).addScaledVector(ahead, 0.1);
    this.stage.companion?.strike({ at: beside.setY(this.stage.world.terrain.heightAt(beside.x, beside.z)).toArray(), heading: heading + 0.25, clip: 'idle' });
    const lantern = this.launch(at, wish, this.look.position);
    sync.sendEvent({ type: 'lantern', at: [at.x, at.y, at.z], wish });
    sound.sparkle();
    this.watching = { lantern, left: WATCH_SECONDS };
    rig.shot = this.look;
    this.stage.stamp('lantern');
  }

  onEvent(event: WorldEvent): void {
    const { stage } = this;
    if (event.type === 'firework') burst(stage, new Vector3(...event.at), event.seed);
    if (event.type === 'show' && event.name.startsWith('lanterns:')) {
      this.releaseAll(Number(event.name.slice(9)) || 1);
      stage.say(`${stage.partnerName} 님이 광장에서 천등을 띄웠어요.`);
    }
    if (event.type !== 'lantern') return;
    this.launch(new Vector3(...event.at), event.wish, stage.engine.camera.position);
    stage.sound.sparkle();
    stage.say(`${stage.partnerName} 님이 소원 등불을 띄웠어요.`);
  }

  /** 글씨가 viewer를 향하도록 띄운다. */
  private launch(at: Vector3, wish: string, viewer: Vector3): Lantern {
    const { body, ink, glow } = createLantern(this.stage.world, wish);
    body.position.copy(at);
    body.rotation.y = Math.atan2(viewer.x - at.x, viewer.z - at.z);
    this.stage.world.group.add(body);
    const lantern = { body, ink, glow, age: 0, seed: Math.random() * 10, start: at.clone() };
    this.flying.push(lantern);
    if (this.flying.length > LIMIT) this.remove(this.flying[0]);
    return lantern;
  }

  private remove(lantern: Lantern): void {
    this.flying.splice(this.flying.indexOf(lantern), 1);
    this.stage.world.group.remove(lantern.body);
    lantern.ink.dispose();
    lantern.body.traverse((node) => {
      if (node instanceof Mesh) (node.material as ShaderMaterial).dispose();
    });
  }

  update(dt: number, time: number): void {
    this.cooldown = Math.max(0, this.cooldown - dt);
    this.gazing = this.stage.motion.speed > 0.6 ? 0 : this.gazing - dt;
    for (const lantern of [...this.flying]) {
      lantern.age += dt;
      const air = Math.max(0, lantern.age - HOLD_SECONDS);
      const climb = air < 4 ? 0.09 * air * air : 1.44 + (air - 4) * 0.72;
      const { body, seed, start } = lantern;
      body.position.set(start.x + Math.sin(time * 0.5 + seed) * Math.min(1, air * 0.08) + air * 0.14, start.y + climb, start.z + Math.cos(time * 0.42 + seed) * Math.min(1, air * 0.08) - air * 0.05);
      body.rotation.z = Math.sin(time * 0.8 + seed) * 0.05;
      const flicker = 1 + 0.09 * Math.sin(time * 9 + seed * 7) + 0.06 * Math.sin(time * 17 + seed);
      lantern.glow.value = 2.3 * flicker * Math.min(1, lantern.age * 2.5);
      if (lantern.age > LIFE) this.remove(lantern);
    }
    if (!this.watching) return;
    this.watching.left -= dt;
    this.look.target.lerp(this.watching.lantern.body.position, 1 - Math.exp(-3 * dt));
    if (this.watching.left > 0 && this.stage.motion.speed < 0.6) return;
    this.watching = null;
    this.stage.companion?.relax();
    if (this.stage.rig.shot === this.look) this.stage.rig.shot = null;
  }
}
