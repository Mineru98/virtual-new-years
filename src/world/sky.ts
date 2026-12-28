import { AdditiveBlending, BackSide, BufferAttribute, BufferGeometry, Group, IcosahedronGeometry, Mesh, Points, ShaderMaterial, Vector3 } from 'three';
import { air, hazeChunk, outputChunk, skyChunk } from './air';
import { seeded } from './noise';

const STAR_COUNT = 900;
const RADIUS = 380;

/** 카메라를 따라다니며 항상 가장 멀리 그려지는 하늘 */
const farVertex = /* glsl */ `
varying vec3 vDir;
void main() {
  vDir = position;
  gl_Position = (projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.0)).xyww;
}`;

const domeFragment = /* glsl */ `
uniform vec3 uDisc, uCloudLit, uCloudDark;
uniform float uTime, uCloudCover, uNight;
uniform sampler2D uNoise;
varying vec3 vDir;
${hazeChunk}
${skyChunk}
float cloudAt(vec2 p) {
  float a = texture2D(uNoise, p * 0.62).r;
  float b = texture2D(uNoise, p * vec2(1.7, 2.3) + vec2(0.31, 0.17)).r;
  float c = texture2D(uNoise, p * vec2(4.1, 5.3) + 0.5).g;
  return a * 0.56 + b * 0.31 + c * 0.13;
}
void main() {
  vec3 d = normalize(vDir);
  vec3 color = skyColor(d);
  float sun = dot(d, uSunDir);

  // 해. 수평선 가까이에서는 공기 때문에 크고 붉게 보인다.
  float edge = acos(clamp(sun, -1.0, 1.0));
  float size = mix(0.043, 0.027, smoothstep(0.02, 0.17, uSunDir.y));
  float disc = smoothstep(size, size * 0.93, edge);
  float above = smoothstep(-0.003, 0.003, d.y);
  float core = sqrt(max(1.0 - edge * edge / (size * size), 0.0));
  color += (uDisc * 0.05 * exp(-edge * 24.0) + uGlow * 0.26 * exp(-edge * 13.0)) * above;
  color = mix(color, uDisc * (0.8 + 0.3 * core) + uGlow * 0.5 * core, disc * above);

  // 구름. 해 쪽으로 조금 옮긴 자리와 두께를 비교해서 빛이 닿는 면을 찾는다.
  if (d.y > 0.012) {
    vec2 p = d.xz / (d.y + 0.13);
    vec2 uv = p * vec2(0.034, 0.05) + vec2(uTime * 0.00035, uTime * 0.0001);
    float n = cloudAt(uv);
    float cover = 1.0 - uCloudCover;
    float body = smoothstep(cover, cover + 0.3, n);
    vec2 toSun = normalize(uSunDir.xz - d.xz * 0.6 + 1e-4) * vec2(0.034, 0.05) * 0.55;
    float thicker = smoothstep(cover, cover + 0.3, cloudAt(uv + toSun));
    float lit = clamp(0.55 + (body - thicker) * 1.3 - body * 0.32, 0.0, 1.0);
    float near = pow(max(sun, 0.0), 3.0);
    vec3 bright = uCloudLit * (0.7 + 0.9 * near) + uGlow * near * 0.55;
    vec3 cloud = mix(uCloudDark, bright, lit);
    cloud += uDisc * 0.1 * pow(max(sun, 0.0), 60.0) * (1.0 - body * 0.7);
    float fade = smoothstep(0.012, 0.13, d.y);
    color = mix(color, mix(hazeColor(d), cloud, fade), body * (0.35 + 0.5 * fade));
  }
  // 매끄러운 색에 띠가 생기지 않게 한다.
  color += (texture2D(uNoise, gl_FragCoord.xy / 256.0).a - 0.5) / 200.0;
  gl_FragColor = vec4(max(color, 0.0), 1.0);
  ${outputChunk}
}`;

export function createDome(): Mesh {
  const dome = new Mesh(
    new IcosahedronGeometry(RADIUS, 4),
    new ShaderMaterial({ side: BackSide, depthWrite: false, uniforms: air, vertexShader: farVertex, fragmentShader: domeFragment }),
  );
  dome.frustumCulled = false;
  dome.renderOrder = 5;
  return dome;
}

export function createSky(pointScale: () => number): Group {
  const group = new Group();
  group.add(createDome(), createStars(pointScale));
  return group;
}

function createStars(pointScale: () => number): Points {
  const positions = new Float32Array(STAR_COUNT * 3);
  const seeds = new Float32Array(STAR_COUNT * 2);
  const random = seeded(11);
  const v = new Vector3();
  for (let i = 0; i < STAR_COUNT; i++) {
    const y = 0.03 + 0.97 * random();
    // 은하수처럼 한쪽 띠에 조금 더 모은다.
    const a = random() < 0.45 ? 2.4 + (random() + random() - 1) * 0.6 + y * 0.8 : random() * Math.PI * 2;
    const r = Math.sqrt(1 - y * y);
    v.set(Math.cos(a) * r, y, Math.sin(a) * r).multiplyScalar(RADIUS * 0.98);
    v.toArray(positions, i * 3);
    seeds[i * 2] = random();
    seeds[i * 2 + 1] = 0.35 + random() ** 5 * 2.6;
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(positions, 3));
  geometry.setAttribute('seed', new BufferAttribute(seeds, 2));
  const material = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    uniforms: { uTime: air.uTime, uNight: air.uNight, uScale: { value: 1 } },
    vertexShader: /* glsl */ `
attribute vec2 seed;
uniform float uTime, uScale, uNight;
varying float vLight;
void main() {
  gl_Position = (projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.0)).xyww;
  gl_PointSize = max(seed.y * uScale * 0.0026, 1.7);
  float twinkle = 0.72 + 0.28 * sin(uTime * (1.0 + seed.x * 2.0) + seed.x * 40.0);
  vLight = twinkle * min(seed.y, 1.5) * smoothstep(0.02, 0.3, position.y / 380.0) * smoothstep(0.1 + seed.x * 0.4, 0.5 + seed.x * 0.4, uNight);
}`,
    fragmentShader: /* glsl */ `
varying float vLight;
void main() {
  float a = smoothstep(1.0, 0.1, length(gl_PointCoord * 2.0 - 1.0));
  gl_FragColor = vec4(vec3(0.94, 0.95, 1.0) * a * vLight, 1.0);
  ${outputChunk}
}`,
  });
  const stars = new Points(geometry, material);
  stars.frustumCulled = false;
  stars.renderOrder = 6;
  stars.onBeforeRender = () => {
    material.uniforms.uScale.value = pointScale();
  };
  return stars;
}
