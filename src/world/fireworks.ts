import { AdditiveBlending, BufferAttribute, BufferGeometry, Color, DynamicDrawUsage, Points, ShaderMaterial, Vector3 } from 'three';
import { air, outputChunk } from './air';
import { seeded } from './noise';

const SHELLS = 14;
const SPARKS = 200;
/** 불티마다 조금씩 늦게 따라오는 잔상. 빛줄기처럼 이어져 보인다. */
const ECHOES = [1, 0.5, 0.3, 0.18, 0.1];
const ECHO_GAP = 0.055;
const TAIL = 16;
const EACH = SPARKS * ECHOES.length + TAIL;
/** 땅에서 터질 때까지 올라가는 시간(초) */
const RISE = 1.5;

const palettes = [
  ['#ffc24a', '#ff8a1f'],
  ['#ff4a36', '#ffb27a'],
  ['#4aa8ff', '#bfe6ff'],
  ['#ff5a9e', '#ffc6df'],
  ['#5dffa0', '#ffe27a'],
  ['#9a6bff', '#ffcf8a'],
];

/** 바다 위의 불꽃놀이. 불티의 자리는 셰이더가 시간으로 계산하고, 터뜨릴 때만 값을 채운다. */
export class Fireworks {
  readonly points: Points;
  private readonly origin: BufferAttribute;
  private readonly velocity: BufferAttribute;
  private readonly tint: BufferAttribute;
  private readonly spark: BufferAttribute;
  private cursor = 0;

  constructor(pointScale: () => number) {
    const count = SHELLS * EACH;
    const attribute = (size: number) => new BufferAttribute(new Float32Array(count * size), size).setUsage(DynamicDrawUsage);
    const geometry = new BufferGeometry();
    this.origin = attribute(3);
    this.velocity = attribute(3);
    this.tint = attribute(3);
    this.spark = attribute(3);
    this.spark.array.fill(-1000);
    geometry.setAttribute('position', this.origin);
    geometry.setAttribute('velocity', this.velocity);
    geometry.setAttribute('tint', this.tint);
    geometry.setAttribute('spark', this.spark);
    const material = new ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: AdditiveBlending,
      uniforms: { uTime: air.uTime, uNight: air.uNight, uScale: { value: 1 } },
      vertexShader: /* glsl */ `
attribute vec3 velocity, tint, spark;
uniform float uTime, uScale, uNight;
varying vec3 vColor;
void main() {
  // spark: 시작한 시각, 이어지는 시간, 0은 꼬리이고 1은 불티, 그 사이는 잔상
  float age = uTime - spark.x;
  float life = clamp(age / spark.y, 0.0, 1.0);
  float drag = 1.35;
  vec3 p = position + velocity * (1.0 - exp(-drag * max(age, 0.0))) / drag;
  p.y -= step(0.5, spark.z) * 1.7 * age * age * 0.5;
  vec4 view = viewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * view;
  float size = mix(1.3, 2.4 - 1.1 * life, step(0.5, spark.z)) * mix(0.8, 1.0, step(0.9, spark.z));
  gl_PointSize = clamp(size * uScale / max(-view.z, 1.0), 2.5, 34.0);
  float twinkle = 0.7 + 0.3 * sin(uTime * 26.0 + position.x * 3.1 + velocity.x * 17.0);
  float light = smoothstep(0.0, 0.03, life) * mix(0.4, 1.0, smoothstep(0.02, 0.2, life)) * pow(1.0 - life, 1.4) * mix(1.0, twinkle, smoothstep(0.35, 0.7, life));
  vColor = mix(vec3(1.0, 0.96, 0.88) * max(tint.r, max(tint.g, tint.b)), tint, smoothstep(0.0, 0.16, life)) * light * mix(0.9, 0.8, uNight);
  if (age < 0.0 || life >= 1.0) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}`,
      fragmentShader: /* glsl */ `
varying vec3 vColor;
void main() {
  float d = length(gl_PointCoord * 2.0 - 1.0);
  gl_FragColor = vec4(vColor * (pow(max(1.0 - d, 0.0), 2.0) * 0.7 + smoothstep(0.42, 0.0, d) * 1.5), 1.0);
  ${outputChunk}
}`,
    });
    this.points = new Points(geometry, material);
    this.points.frustumCulled = false;
    this.points.renderOrder = 7;
    this.points.onBeforeRender = () => {
      material.uniforms.uScale.value = pointScale();
    };
  }

  /** at에서 height까지 올라가서 터진다. 터지는 순간까지 남은 시간을 돌려준다. */
  launch(at: Vector3, height: number, seed: number): number {
    const random = seeded(Math.floor(seed) + 1);
    const base = (this.cursor++ % SHELLS) * EACH;
    const now = air.uTime.value + 0.05;
    const palette = palettes[Math.floor(random() * palettes.length)];
    const inner = new Color(palette[0]);
    const outer = new Color(palette[1]);
    const kind = Math.floor(random() * 4);
    const power = 26 + random() * 14;
    const top = new Vector3(at.x + (random() - 0.5) * 8, at.y + height, at.z + (random() - 0.5) * 8);
    const direction = new Vector3();
    for (let i = 0; i < SPARKS; i++) {
      // 구의 겉면에 고르게 흩뿌린다.
      const y = 1 - (2 * (i + 0.5)) / SPARKS;
      const angle = i * 2.39996 + random() * 0.2;
      const flat = Math.sqrt(1 - y * y);
      direction.set(Math.cos(angle) * flat, y, Math.sin(angle) * flat);
      let speed = power * (0.92 + random() * 0.16);
      let life = 2.4 + random() * 0.9;
      if (kind === 1) speed *= i % 2 ? 1 : 0.55;
      if (kind === 2) {
        // 버드나무처럼 길게 늘어진다.
        speed *= 0.72;
        life += 1.5;
      }
      if (kind === 3) {
        // 하트 모양. 보는 쪽에서 모양이 보이도록 남북으로 펼친다.
        const t = (i / SPARKS) * Math.PI * 2;
        direction.set(random() * 0.12 - 0.06, (13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t) + 2) / 16, Math.sin(t) ** 3);
        speed = power * (0.95 + random() * 0.05);
      }
      const color = (kind === 1 ? i % 2 === 0 : random() < 0.5) ? inner : outer;
      ECHOES.forEach((dim, echo) => {
        const slot = base + i * ECHOES.length + echo;
        this.origin.setXYZ(slot, top.x, top.y, top.z);
        this.velocity.setXYZ(slot, direction.x * speed, direction.y * speed, direction.z * speed);
        this.tint.setXYZ(slot, color.r * dim, color.g * dim, color.b * dim);
        this.spark.setXYZ(slot, now + RISE + echo * ECHO_GAP, life, echo ? 0.7 : 1);
      });
    }
    for (let i = 0; i < TAIL; i++) {
      const slot = base + SPARKS * ECHOES.length + i;
      const at01 = i / TAIL;
      this.origin.setXYZ(slot, at.x + (top.x - at.x) * at01, at.y + height * at01, at.z + (top.z - at.z) * at01);
      this.velocity.setXYZ(slot, 0, 0, 0);
      this.tint.setXYZ(slot, 1, 0.72, 0.4);
      this.spark.setXYZ(slot, now + RISE * at01 ** 1.6, 0.55, 0);
    }
    for (const attribute of [this.origin, this.velocity, this.tint, this.spark]) {
      attribute.addUpdateRange(base * 3, EACH * 3);
      attribute.needsUpdate = true;
    }
    return RISE;
  }
}
