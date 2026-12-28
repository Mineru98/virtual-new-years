import { CylinderGeometry, InstancedBufferAttribute, InstancedMesh, Matrix4, ShaderMaterial, Vector3 } from 'three';
import { air, hazeChunk, outputChunk } from './air';
import { seeded } from './noise';

const COUNT = 90;
const LIFE = 95;

/** 한꺼번에 떠오르는 천등. 자리는 셰이더가 시간으로 계산한다. */
export class SkyLanterns {
  readonly mesh: InstancedMesh;
  private readonly start: InstancedBufferAttribute;
  private cursor = 0;

  constructor() {
    const geometry = new CylinderGeometry(0.42, 0.3, 0.86, 10, 3, true).translate(0, 0.43, 0);
    this.start = new InstancedBufferAttribute(new Float32Array(COUNT * 4).fill(-1000), 4);
    geometry.setAttribute('start', this.start);
    const material = new ShaderMaterial({
      side: 2,
      uniforms: { ...air },
      vertexShader: /* glsl */ `
attribute vec4 start;
uniform float uTime;
varying float vUp, vFade, vSeed;
varying vec3 vWorld;
void main() {
  float age = uTime - start.w;
  float seed = fract(start.x * 12.7 + start.z * 7.3);
  float climb = age < 3.0 ? 0.16 * age * age : 1.44 + (age - 3.0) * (0.95 + seed * 0.5);
  vec3 p = position;
  p.xz *= 1.0 + 0.16 * sin(p.y * 3.4);
  float turn = age * (0.16 + seed * 0.2) + seed * 6.0;
  p.xz = mat2(cos(turn), sin(turn), -sin(turn), cos(turn)) * p.xz;
  vec3 at = vec3(start.x, start.y + climb, start.z);
  float drift = min(age * 0.05, 1.0);
  at.x += sin(age * 0.35 + seed * 20.0) * 1.6 * drift + age * 0.16;
  at.z += cos(age * 0.3 + seed * 30.0) * 1.6 * drift - age * 0.09;
  vUp = position.y / 0.86;
  vSeed = seed;
  vFade = age < 0.0 ? 0.0 : smoothstep(0.0, 0.8, age) * (1.0 - smoothstep(${LIFE - 20}.0, ${LIFE}.0, age));
  vWorld = at + p * smoothstep(0.0, 0.7, vFade);
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
  if (vFade <= 0.0) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}`,
      fragmentShader: /* glsl */ `
uniform float uTime, uNight;
varying float vUp, vFade, vSeed;
varying vec3 vWorld;
${hazeChunk}
void main() {
  float flicker = 0.9 + 0.1 * sin(uTime * (7.0 + vSeed * 5.0) + vSeed * 40.0);
  vec3 paper = mix(vec3(1.0, 0.52, 0.2), vec3(0.95, 0.24, 0.1), step(0.6, vSeed) * 0.75);
  vec3 color = paper * (0.45 + 1.7 * pow(1.0 - vUp, 1.6)) * flicker * mix(0.8, 1.5, uNight) * vFade;
  gl_FragColor = vec4(applyAir(color, vWorld), 1.0);
  ${outputChunk}
}`,
    });
    this.mesh = new InstancedMesh(geometry, material, COUNT);
    const identity = new Matrix4();
    for (let i = 0; i < COUNT; i++) this.mesh.setMatrixAt(i, identity);
    this.mesh.frustumCulled = false;
    this.mesh.visible = false;
  }

  /** at 둘레에서 count개를 차례로 띄운다. */
  release(at: Vector3, spread: number, count: number, seed: number, ground: (x: number, z: number) => number): void {
    const random = seeded(Math.floor(seed) + 3);
    for (let i = 0; i < Math.min(count, COUNT); i++) {
      const slot = this.cursor++ % COUNT;
      const angle = random() * Math.PI * 2;
      const r = 2.5 + Math.sqrt(random()) * spread;
      const x = at.x + Math.cos(angle) * r;
      const z = at.z + Math.sin(angle) * r;
      this.start.setXYZW(slot, x, Math.max(0, ground(x, z)) + 0.6, z, air.uTime.value + (i / count) * 16 * random() + i * 0.05);
    }
    this.start.needsUpdate = true;
    this.mesh.visible = true;
  }
}
