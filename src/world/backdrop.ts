import { BufferAttribute, BufferGeometry, Group, Mesh, ShaderMaterial } from 'three';
import { air, hazeChunk, outputChunk } from './air';
import { fbm, smoothstep } from './noise';

/** 멀리 겹겹이 보이는 산. 바다가 있는 동쪽은 비워 둔다. */
export function createBackdrop(): Group {
  const group = new Group();
  const material = new ShaderMaterial({
    uniforms: air,
    vertexShader: /* glsl */ `
attribute float tall;
varying vec3 vWorld;
varying float vTall;
void main() {
  vWorld = position;
  vTall = tall;
  gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.0);
}`,
    fragmentShader: /* glsl */ `
uniform vec3 uSkyLight, uKeyColor;
uniform sampler2D uNoise;
varying vec3 vWorld;
varying float vTall;
${hazeChunk}
void main() {
  float a = atan(vWorld.z, vWorld.x);
  float n = texture2D(uNoise, vec2(a * 5.0, vWorld.y * 0.007)).r;
  float snow = smoothstep(0.52, 0.78, vTall + (n - 0.5) * 0.7);
  vec3 albedo = mix(vec3(0.075, 0.09, 0.085), vec3(0.72, 0.76, 0.84), snow);
  vec3 color = albedo * (uSkyLight * 0.95 + uKeyColor * (0.2 + 0.7 * n));
  vec3 ray = vWorld - cameraPosition;
  float f = 1.0 - exp(-length(ray) * uFogDensity * 0.62);
  f = mix(f, 1.0, 0.45 * smoothstep(60.0, 0.0, vWorld.y));
  gl_FragColor = vec4(mix(color, hazeColor(ray), f), 1.0);
  ${outputChunk}
}`,
  });
  const layers: [number, number, number][] = [
    [470, 74, 5],
    [720, 128, 9],
    [1080, 215, 14],
  ];
  for (const [radius, height, seed] of layers) {
    const count = 150;
    const position = new Float32Array((count + 1) * 6);
    const tall = new Float32Array((count + 1) * 2);
    const index: number[] = [];
    for (let i = 0; i <= count; i++) {
      // 북동쪽에서 서쪽을 돌아 남동쪽까지
      const t = i / count;
      const a = 0.95 + t * (Math.PI * 2 - 1.9);
      const ends = smoothstep(0, 0.14, t) * smoothstep(1, 0.86, t);
      const peak = fbm(a * 3.4 + seed, seed, 5);
      const h = height * ends * (0.35 + 1.25 * Math.max(0, peak - 0.2));
      const x = Math.cos(a) * radius - 60;
      const z = Math.sin(a) * radius;
      position.set([x, -12, z, x, h, z], i * 6);
      tall.set([0, h / (height * 1.05)], i * 2);
      if (i === count) continue;
      const k = i * 2;
      index.push(k, k + 1, k + 2, k + 1, k + 3, k + 2);
    }
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', new BufferAttribute(position, 3));
    geometry.setAttribute('tall', new BufferAttribute(tall, 1));
    geometry.setIndex(index);
    const mesh = new Mesh(geometry, material);
    mesh.material.side = 2;
    mesh.frustumCulled = false;
    mesh.matrixAutoUpdate = false;
    group.add(mesh);
  }
  return group;
}
