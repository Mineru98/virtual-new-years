import { Group, Mesh, PlaneGeometry, ShaderMaterial, Vector3, type Object3D } from 'three';
import { air, hazeChunk, outputChunk } from '../world/air';
import type { Landmarks } from '../world/landmarks';

/** 하늘을 나는 장면에 쓰는 비행기. 세워 둔 비행기의 복사본이다. */
export class Flyer {
  readonly group = new Group();
  private readonly gear: Object3D;
  private readonly fans: Object3D[] = [];
  /** 앞이 +z이다. */
  readonly forward = new Vector3(0, 0, 1);

  constructor(landmarks: Landmarks) {
    this.group.rotation.order = 'YXZ';
    this.group.add(landmarks.copy('plane'));
    this.gear = landmarks.copy('plane-gear');
    this.group.add(this.gear);
    for (const side of [1, -1]) {
      const fan = new Group();
      landmarks.when('plane-fan', (node) => {
        const copy = node.clone();
        copy.position.set(0, 0, 0);
        fan.add(copy);
      });
      fan.position.set(3.55 * side, 1.27, 3.25);
      this.fans.push(fan);
      this.group.add(fan);
    }
    this.group.visible = false;
  }

  /** heading은 0이 +z, pitch는 위로 드는 각도, roll은 오른쪽으로 기우는 각도 */
  pose(at: Vector3, heading: number, pitch: number, roll: number, wheels: boolean): void {
    this.group.position.copy(at);
    this.group.rotation.set(-pitch, heading, -roll);
    this.gear.visible = wheels;
    this.forward.set(Math.sin(heading) * Math.cos(pitch), Math.sin(pitch), Math.cos(heading) * Math.cos(pitch));
  }

  spin(dt: number, speed: number): void {
    for (const fan of this.fans) fan.rotation.z += dt * speed;
  }
}

/** 뱃길에 남는 하얀 물거품. 배의 뒤쪽(-z)으로 뻗는다. */
export function createWake(width: number, length: number): Mesh {
  const wake = new Mesh(
    new PlaneGeometry(width, length, 1, 12).rotateX(-Math.PI / 2).translate(0, 0.07, -length / 2),
    new ShaderMaterial({
      transparent: true,
      depthWrite: false,
      uniforms: { ...air, uPower: { value: 1 } },
      vertexShader: /* glsl */ `
varying vec2 vUv;
varying vec3 vWorld;
void main() {
  vUv = uv;
  vWorld = (modelMatrix * vec4(position, 1.0)).xyz;
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
}`,
      fragmentShader: /* glsl */ `
uniform sampler2D uNoise;
uniform float uTime, uPower;
uniform vec3 uSkyLight, uKeyColor;
varying vec2 vUv;
varying vec3 vWorld;
${hazeChunk}
void main() {
  float along = 1.0 - vUv.y;
  float side = abs(vUv.x - 0.5) * 2.0;
  float spread = mix(0.42, 1.0, along);
  float n = texture2D(uNoise, vec2(vUv.x * 1.3, vUv.y * 5.0 + uTime * 0.35)).g * 0.6 + texture2D(uNoise, vec2(vUv.x * 3.1, vUv.y * 11.0 + uTime * 0.6)).b * 0.5;
  float edge = exp(-pow((side - spread * 0.86) * 7.0, 2.0)) + 0.55 * smoothstep(spread * 0.5, 0.0, side);
  float a = edge * smoothstep(0.34, 0.7, n) * (1.0 - along) * uPower;
  vec3 color = vec3(0.9) * (uSkyLight * 0.95 + uKeyColor * 0.3);
  gl_FragColor = vec4(applyAir(color, vWorld), clamp(a, 0.0, 0.85));
  ${outputChunk}
}`,
    }),
  );
  wake.renderOrder = 3;
  return wake;
}

/** 물 위를 달리는 장면에 쓰는 여객선. 부두에 댄 배의 복사본이다. */
export class Sailer {
  readonly group = new Group();
  private readonly wake = createWake(15, 58);

  constructor(landmarks: Landmarks) {
    this.group.add(landmarks.copy('ship'), this.wake);
    for (const side of ['l', 'r'] as const) {
      landmarks.when(`ship-gate-${side}`, (node) => this.group.add(node.clone()));
    }
    this.wake.position.z = -14;
    this.group.visible = false;
  }

  pose(at: Vector3, heading: number, speed: number, time: number): void {
    this.group.position.set(at.x, at.y + Math.sin(time * 0.9) * 0.07, at.z);
    this.group.rotation.set(Math.sin(time * 0.7) * 0.008, heading, Math.sin(time * 0.55) * 0.012);
    (this.wake.material as ShaderMaterial).uniforms.uPower.value = Math.min(1, speed / 6);
  }
}
