import { BufferAttribute, DoubleSide, InstancedBufferAttribute, InstancedBufferGeometry, Mesh, ShaderMaterial, Vector3, type Texture } from 'three';
import { air, hazeChunk, outputChunk } from './air';
import { gridChunk } from './landscape';
import { seeded, solidEdges } from './noise';

const REACH = 44;

/** 마른 풀(왼쪽)과 억새(오른쪽)를 그린다. */
function drawBlades(): Texture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 256;
  const c = canvas.getContext('2d') as CanvasRenderingContext2D;
  const random = seeded(4);
  c.lineCap = 'round';
  const blade = (x: number, height: number, lean: number, width: number, color: string) => {
    c.strokeStyle = color;
    c.lineWidth = width;
    c.beginPath();
    c.moveTo(x, 256);
    c.quadraticCurveTo(x + lean * 0.2, 256 - height * 0.62, x + lean, 256 - height);
    c.stroke();
  };
  const tone = (l: number) => `hsl(${36 + random() * 10} ${34 + random() * 16}% ${l}%)`;
  for (let i = 0; i < 46; i++) blade(22 + random() * 212, 60 + random() * 150, (random() - 0.5) * 90, 2.4 + random() * 2.6, tone(34 + random() * 26));
  for (let i = 0; i < 30; i++) blade(300 + random() * 170, 60 + random() * 110, (random() - 0.5) * 80, 2.4 + random() * 2.4, tone(34 + random() * 22));
  for (let i = 0; i < 9; i++) {
    const x = 316 + random() * 136;
    const height = 176 + random() * 66;
    const lean = (random() - 0.35) * 54;
    blade(x, height, lean, 2.6, tone(48));
    // 억새의 흰 이삭
    for (let k = 0; k < 44; k++) {
      const t = k / 44;
      const px = x + lean * (0.62 + 0.38 * t) + (random() - 0.5) * 2;
      const py = 256 - height * (0.7 + 0.32 * t);
      c.strokeStyle = `hsl(${38 + random() * 8} ${30 + random() * 14}% ${70 + random() * 20}%)`;
      c.lineWidth = 1.9;
      c.beginPath();
      c.moveTo(px, py);
      c.lineTo(px + (6 + random() * 11) * (lean > 0 ? 1 : -1) * (1 - t * 0.5), py + 5 + random() * 9);
      c.stroke();
    }
  }
  return solidEdges(canvas);
}

/**
 * 카메라 둘레에만 풀을 심는다. 카메라가 움직이면 멀어진 풀이 반대편에서 다시 나오므로,
 * 월드가 넓어도 그리는 양이 일정하다.
 */
export function createGrass(count: number, heights: Texture, cover: Texture): Mesh {
  const geometry = new InstancedBufferGeometry();
  const position: number[] = [];
  const uv: number[] = [];
  const index: number[] = [];
  for (let q = 0; q < 2; q++) {
    const a = (q * Math.PI) / 2;
    const base = q * 4;
    for (const [side, up] of [[-0.5, 0], [0.5, 0], [-0.5, 1], [0.5, 1]]) {
      position.push(Math.cos(a) * side, up, Math.sin(a) * side);
      uv.push(side + 0.5, up);
    }
    index.push(base, base + 1, base + 2, base + 1, base + 3, base + 2);
  }
  geometry.setAttribute('position', new BufferAttribute(new Float32Array(position), 3));
  geometry.setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2));
  geometry.setIndex(index);
  const random = seeded(9);
  const seeds = new Float32Array(count * 4);
  for (let i = 0; i < seeds.length; i++) seeds[i] = random();
  geometry.setAttribute('seed', new InstancedBufferAttribute(seeds, 4));
  geometry.instanceCount = count;

  const material = new ShaderMaterial({
    side: DoubleSide,
    uniforms: { ...air, uMap: { value: drawBlades() }, uHeights: { value: heights }, uCover: { value: cover }, uFocus: { value: new Vector3() }, uPlayer: { value: new Vector3() } },
    vertexShader: /* glsl */ `
attribute vec4 seed;
uniform sampler2D uHeights, uCover, uNoise;
uniform vec3 uFocus, uPlayer;
uniform float uTime;
varying vec2 vUv;
varying vec3 vWorld;
varying float vTone;
${gridChunk}
void main() {
  vec2 at = seed.xy * ${(REACH * 2).toFixed(1)};
  at = mod(at - uFocus.xz, ${(REACH * 2).toFixed(1)}) - ${REACH.toFixed(1)} + uFocus.xz;
  vec2 g = gridUv(at);
  vec4 cov = textureLod(uCover, g, 0.0);
  float patchy = textureLod(uNoise, at * 0.021, 0.0).r;
  float tall = smoothstep(0.5, 0.62, patchy);
  float far = distance(at, uFocus.xz);
  float keep = step(0.3 + seed.z * 0.5, cov.r * (0.65 + 0.5 * patchy)) * step(cov.g, 0.42 + seed.w * 0.2) * smoothstep(${REACH.toFixed(1)}, ${(REACH * 0.72).toFixed(1)}, far);
  float size = keep * mix(0.62, 1.25, seed.w) * mix(0.72, 1.32, tall);
  // 카메라와 캐릭터 사이의 풀은 눕혀서 두 사람을 가리지 않게 한다.
  vec2 sight = uPlayer.xz - uFocus.xz;
  float along = clamp(dot(at - uFocus.xz, sight) / max(dot(sight, sight), 0.01), 0.0, 1.0);
  size *= mix(0.16, 1.0, smoothstep(0.7, 2.1, distance(at, uFocus.xz + sight * along)));
  float a = seed.z * 6.283;
  vec3 p = position * vec3(1.35, 1.0, 1.35) * size;
  p.xz = mat2(cos(a), -sin(a), sin(a), cos(a)) * p.xz;
  float gust = textureLod(uNoise, at * 0.013 - vec2(uTime * 0.03, uTime * 0.008), 0.0).r;
  float sway = (gust - 0.35) * 0.65 + sin(uTime * 2.1 + seed.x * 40.0) * 0.05;
  p.xz += vec2(-0.8, 0.25) * sway * position.y * position.y * size;
  vWorld = vec3(at.x, textureLod(uHeights, g, 0.0).r - 0.04, at.y) + p;
  vUv = vec2((uv.x + step(0.45, tall * (0.4 + seed.w * 0.7))) * 0.5, uv.y);
  vTone = 0.72 + 0.4 * seed.w + 0.18 * gust;
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
}`,
    fragmentShader: /* glsl */ `
uniform sampler2D uMap;
uniform vec3 uSkyLight, uGroundLight, uKeyDir, uKeyColor;
varying vec2 vUv;
varying vec3 vWorld;
varying float vTone;
${hazeChunk}
void main() {
  vec4 tex = texture2D(uMap, vUv);
  if (tex.a < 0.38) discard;
  vec3 view = normalize(vWorld - cameraPosition);
  // 해를 등진 풀은 빛이 비쳐 보여서 테두리가 빛난다.
  float through = pow(max(dot(view, uKeyDir), 0.0), 5.0);
  float up = vUv.y;
  vec3 light = mix(uGroundLight, uSkyLight, 0.35 + 0.6 * up) * (0.4 + 0.6 * up) + uKeyColor * (0.2 + 1.15 * through) * (0.15 + 0.85 * up);
  vec3 color = tex.rgb * vTone * light;
  gl_FragColor = vec4(applyAir(color, vWorld), 1.0);
  ${outputChunk}
}`,
  });
  const grass = new Mesh(geometry, material);
  grass.frustumCulled = false;
  grass.matrixAutoUpdate = false;
  return grass;
}
