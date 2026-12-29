import { CircleGeometry, Color, DirectionalLight, Group, Mesh, MeshBasicMaterial, PMREMGenerator, Scene, Vector3, type Texture, type WebGLRenderer } from 'three';
import type { Quality } from '../core/quality';
import { air } from './air';
import { clamp, smoothstep } from './noise';
import { createMood, readMood } from './palette';
import { createDome } from './sky';

/** 해가 뜨는 방향. 바다가 있는 동쪽에서 남쪽으로 조금 치우친다. */
const SUNRISE_AZIMUTH = 0.24;
const MOON = new Vector3(-0.42, 0.62, 0.5).normalize();
/** 달빛에서 여명의 빛으로 바뀌는 해의 고도 */
const HANDOVER = -9;

/** 새해 첫 해가 뜨는 시각(분) */
export const SUNRISE = 7 * 60 + 31;

/** 해가 지는 시각(분) */
export const SUNSET = 17 * 60 + 24;

/** 시각(분)에 맞는 해의 고도(도). 해는 12분에 약 2.2도씩 떠오르고, 저녁에는 거꾸로 내려간다. */
export const elevationAt = (minutes: number): number => clamp(Math.min(minutes - SUNRISE, SUNSET - minutes) * 0.185, -20, 24);

/** 방 안의 빛 */
export interface Indoor {
  /** 전등을 켠 정도. 1이 보통이고, 0이면 창빛만 남는다. */
  lamps: number;
  /** 창으로 들어오는 하늘빛의 세기 */
  sky: number;
  /** 두 사람에게 비치는 방의 풍경 */
  reflection: Texture | null;
  /** 얼굴 쪽에서 비추는 빛의 색 */
  fill: Color;
}

/** 시각에 따라 하늘과 빛을 바꾼다. */
export class Daylight {
  /** 안개의 짙기. 1이 보통이다. */
  mist = 1;
  readonly group = new Group();
  /** 방 안에 있으면 해 대신 방의 빛을 쓴다. */
  indoor: Indoor | null = null;
  readonly mood = createMood();
  elevation = -20;
  private readonly key = new DirectionalLight('#ffffff', 1);
  private readonly scenery = new Scene();
  private readonly floor = new MeshBasicMaterial();
  private readonly generator: PMREMGenerator;
  private environment: Texture | null = null;
  private baked = Infinity;
  private sinceBake = Infinity;
  private readonly right = new Vector3();
  private readonly up = new Vector3();

  constructor(
    private readonly renderer: WebGLRenderer,
    private readonly scene: Scene,
    private readonly quality: Quality,
  ) {
    const { shadowSize, shadowReach } = quality;
    this.key.castShadow = true;
    this.key.shadow.mapSize.set(shadowSize, shadowSize);
    this.key.shadow.bias = -0.0006;
    this.key.shadow.normalBias = 0.045;
    this.key.shadow.radius = 2.2;
    const lens = this.key.shadow.camera;
    lens.left = lens.bottom = -shadowReach;
    lens.right = lens.top = shadowReach;
    lens.near = 1;
    lens.far = 260;
    this.group.add(this.key, this.key.target);
    this.generator = new PMREMGenerator(renderer);
    const floor = new Mesh(new CircleGeometry(300, 32).rotateX(-Math.PI / 2), this.floor);
    floor.position.y = -6;
    this.scenery.add(createDome(), floor);
  }

  /** minutes는 하루의 시각(분)이다. */
  update(dt: number, minutes: number, focus: Vector3): void {
    const e = elevationAt(minutes);
    this.elevation = e;
    const mood = readMood(e, this.mood);
    const rise = (e * Math.PI) / 180;
    // 낮에는 남쪽을 지나 저녁에 서쪽 산 너머로 진다.
    const swing = SUNRISE_AZIMUTH + Math.max(0, e) * 0.018;
    const azimuth = swing + (Math.PI - swing * 2) * smoothstep(SUNRISE + 130, SUNSET - 130, minutes);
    air.uSunDir.value.set(Math.cos(azimuth) * Math.cos(rise), Math.sin(rise), Math.sin(azimuth) * Math.cos(rise));
    air.uDisc.value.copy(mood.disc).multiplyScalar(mood.discGain);
    air.uZenith.value.copy(mood.zenith);
    air.uMid.value.copy(mood.mid);
    air.uHorizon.value.copy(mood.horizon);
    air.uGlow.value.copy(mood.glow).multiplyScalar(mood.glowGain);
    air.uCloudLit.value.copy(mood.cloudLit);
    air.uCloudDark.value.copy(mood.cloudDark);
    air.uNight.value = mood.night;
    air.uFogDensity.value = mood.fog * this.mist;
    air.uLamps.value = mood.lamps;
    air.uSkyLight.value.copy(mood.sky).multiplyScalar(0.62);
    air.uGroundLight.value.copy(mood.ground).multiplyScalar(0.62);

    const moonlit = e < HANDOVER;
    const direction = air.uKeyDir.value;
    if (moonlit) direction.copy(MOON);
    else {
      const low = Math.max(rise, (5 * Math.PI) / 180);
      direction.set(Math.cos(azimuth) * Math.cos(low), Math.sin(low), Math.sin(azimuth) * Math.cos(low));
    }
    const gain = mood.keyGain * smoothstep(0, 1.6, Math.abs(e - HANDOVER));
    this.key.color.copy(mood.key);
    this.key.intensity = gain;
    air.uKeyColor.value.copy(mood.key).multiplyScalar(gain / Math.PI);
    this.follow(focus, direction);
    this.renderer.toneMappingExposure = mood.exposure;
    this.bake(dt, e);
    this.shade();
  }

  /** 방 안에서는 햇빛을 끄고 방의 빛으로 두 사람을 비춘다. */
  private shade(): void {
    const { indoor, mood, scene } = this;
    air.uInside.value = indoor ? 1 : 0;
    this.renderer.shadowMap.autoUpdate = !indoor;
    if (!indoor) {
      air.uFill.value.copy(air.uSkyLight.value);
      scene.environment = this.environment;
      scene.environmentIntensity = 0.95 * mood.ambient;
      return;
    }
    // 바깥의 노출이 시각마다 달라도 방 안의 밝기는 같아 보이게 한다.
    const even = 1 / mood.exposure;
    this.key.intensity = 0;
    air.uRoomLamps.value = indoor.lamps * even;
    air.uRoomGlow.value = (0.04 + 0.5 * indoor.lamps) * even;
    air.uRoomSky.value.copy(air.uSkyLight.value).multiplyScalar(2.1 * indoor.sky);
    air.uRoomSky.value.r += mood.key.r * mood.keyGain * 0.16 * indoor.sky;
    air.uRoomSky.value.g += mood.key.g * mood.keyGain * 0.16 * indoor.sky;
    air.uRoomSky.value.b += mood.key.b * mood.keyGain * 0.16 * indoor.sky;
    air.uFill.value.copy(indoor.fill).multiplyScalar((0.25 + 0.75 * indoor.lamps) * even);
    scene.environment = indoor.reflection ?? this.environment;
    scene.environmentIntensity = indoor.reflection ? 1 : even;
  }

  /** 그림자를 그리는 범위를 따라 옮긴다. 화소 단위로 끊어 옮겨야 그림자 가장자리가 떨리지 않는다. */
  private follow(focus: Vector3, direction: Vector3): void {
    const { shadowReach, shadowSize } = this.quality;
    const texel = (shadowReach * 2) / shadowSize;
    this.right.set(direction.z, 0, -direction.x).normalize();
    this.up.crossVectors(direction, this.right).normalize();
    const { target } = this.key;
    const a = Math.round(focus.dot(this.right) / texel) * texel;
    const b = Math.round(focus.dot(this.up) / texel) * texel;
    const c = focus.dot(direction);
    target.position.set(0, 0, 0).addScaledVector(this.right, a).addScaledVector(this.up, b).addScaledVector(direction, c);
    this.key.position.copy(target.position).addScaledVector(direction, 120);
  }

  /** 그 자리에서 본 둘레를 찍어서 물건을 비추는 빛으로 만든다. */
  capture(scene: Scene, position: Vector3): Texture {
    return this.generator.fromScene(scene, 0.03, 0.1, 100, { size: 128, position }).texture;
  }

  /** 캐릭터와 자동차에 비치는 풍경. 하늘이 눈에 띄게 달라졌을 때만 다시 굽는다. */
  private bake(dt: number, e: number): void {
    this.sinceBake += dt;
    const change = Math.abs(e - this.baked);
    if (change < 0.55 || (this.sinceBake < 1.4 && this.baked !== Infinity)) return;
    this.sinceBake = 0;
    this.baked = e;
    const { mood } = this;
    this.floor.color.copy(mood.ground).lerp(new Color('#ffffff').multiply(mood.sky), 0.2).multiplyScalar(0.55);
    // 해의 원반이 너무 밝으면 반사광에 얼룩이 생기므로 굽는 동안만 낮춘다.
    const disc = air.uDisc.value.clone();
    air.uDisc.value.multiplyScalar(0.6);
    const { texture } = this.generator.fromScene(this.scenery, 0.02, 0.1, 800);
    air.uDisc.value.copy(disc);
    this.environment?.dispose();
    this.environment = texture;
  }
}
