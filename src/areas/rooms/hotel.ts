import {
  AdditiveBlending,
  BackSide,
  BufferAttribute,
  BufferGeometry,
  Color,
  ConeGeometry,
  CylinderGeometry,
  DoubleSide,
  Group,
  IcosahedronGeometry,
  InstancedMesh,
  LatheGeometry,
  Matrix4,
  Mesh,
  MeshStandardMaterial,
  PlaneGeometry,
  ShaderMaterial,
  SphereGeometry,
  TorusGeometry,
  Vector2,
  Vector4,
  type Object3D,
} from 'three';
import type { Note, Song } from '../../core/songs';
import { h } from '../../ui/dom';
import { games, type MiniGame } from '../../ui/games';
import { josa } from '../../ui/josa';
import { sheet } from '../../ui/sheets';
import { air, hazeChunk, outputChunk, tune } from '../../world/air';
import type { Area } from '../area';

const N = Math.PI;
const S = 0;
const E = Math.PI / 2;
const W = -Math.PI / 2;

/** 물의 높이와 물속 의자에 앉는 높이 */
const WATER = -0.14;
const BENCH = -0.46;
/** 카운트다운을 세는 시간(초) */
const COUNT = 10;

const melody = (text: string): Note[] => text.trim().split(/\s+/).map((token): Note => [token.split(':')[0], Number(token.split(':')[1])]);
const chords = (text: string): string[][] => text.trim().split(/\s*\|\s*/).map((bar) => bar.split(' '));

/** 바에서 흐르는 새 춤곡 */
const lounge: Song = {
  beat: 0.27,
  melody: melody(`
    E5:1 G5:1 A5:1 G5:1 E5:2 C5:1 D5:1 E5:1 E5:1 D5:1 C5:1 A4:4
    F4:1 A4:1 C5:1 D5:1 C5:2 A4:1 C5:1 D5:1 D5:1 E5:1 D5:1 G4:4
    E5:1 G5:1 A5:1 C6:1 A5:2 G5:1 E5:1 G5:1 E5:1 D5:1 C5:1 D5:4
    F5:1 E5:1 D5:1 C5:1 D5:2 E5:1 G5:1 C5:3 G4:1 C5:4`),
  bars: { length: 4, chords: chords('C3 G3 E4 | C3 G3 E4 | A3 E4 C4 | A3 E4 C4 | F3 C4 A3 | F3 C4 A3 | G3 D4 B3 | G3 D4 B3 | C3 G3 E4 | F3 C4 A3 | C3 G3 E4 | G3 D4 B3 | F3 C4 A3 | G3 D4 B3 | C3 G3 E4 | C3 G3 E4') },
};

const seed = (n: number): number => {
  const x = Math.sin(n * 127.1 + 11.7) * 43758.5453;
  return x - Math.floor(x);
};

/** 창밖의 풍경: 북쪽은 바다와 지나가는 배, 남쪽은 언덕을 따라 불이 켜진 마을. 불꽃과 아침 해도 여기에 그린다. */
function createOutside(even: { value: number }): { mesh: Mesh; dawn: { value: number }; fire: { value: number } } {
  const dawn = { value: 0 };
  const fire = { value: 0 };
  const mesh = new Mesh(
    new CylinderGeometry(70, 70, 90, 40, 1, true),
    new ShaderMaterial({
      side: BackSide,
      transparent: true,
      depthWrite: false,
      uniforms: { ...air, uEven: even, uDawn: dawn, uFire: fire },
      vertexShader: /* glsl */ `
varying vec3 vWorld;
void main() {
  vWorld = (modelMatrix * vec4(position, 1.0)).xyz;
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
}`,
      fragmentShader: /* glsl */ `
uniform sampler2D uNoise;
uniform vec3 uSkyLight;
uniform float uTime, uNight, uLamps, uEven, uDawn, uFire;
varying vec3 vWorld;
${hazeChunk}
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void main() {
  vec3 d = normalize(vWorld - cameraPosition);
  float az = atan(d.x, -d.z);
  float el = asin(d.y);
  float south = smoothstep(1.15, 1.75, abs(az));
  vec3 haze = hazeColor(vec3(d.x, 0.02, d.z));
  vec3 color = vec3(0.0);
  float alpha = 0.0;

  // 아침 하늘과 해
  float rise = mix(-0.05, 0.17, smoothstep(0.1, 1.0, uDawn));
  float off = az - 2.98;
  off -= 6.28318 * floor(off / 6.28318 + 0.5);
  vec2 toSun = vec2(off, el - rise);
  float near = exp(-length(toSun) * 3.2);
  vec3 morning = mix(vec3(1.0, 0.46, 0.2), vec3(0.98, 0.68, 0.5), smoothstep(0.0, 0.14, el));
  morning = mix(morning, vec3(0.36, 0.55, 0.86), smoothstep(0.1, 0.6, el));
  morning = (morning * 0.85 + vec3(1.0, 0.55, 0.22) * near * 1.1) * uEven;
  morning += vec3(4.4, 2.9, 1.5) * uEven * smoothstep(0.062, 0.052, length(toSun));
  if (el > 0.0) { color = morning; alpha = uDawn; }

  // 바다
  if (el <= 0.0) {
    float far = 30.0 / max(-d.y, 0.004);
    vec2 p = d.xz * far;
    float n = texture2D(uNoise, p * 0.011 + uTime * vec2(0.004, 0.002)).r + texture2D(uNoise, p.yx * 0.037 - uTime * 0.006).g - 1.0;
    float mirror = clamp(exp(el * 6.5) * 0.75 + n * 0.22, 0.0, 1.0);
    color = mix(vec3(0.03, 0.12, 0.17) * (uSkyLight * 1.2 + 0.03), haze * 0.9, mirror);
    vec3 warm = mix(vec3(0.16, 0.2, 0.28), vec3(1.0, 0.56, 0.32), clamp(mirror + n * 0.4, 0.0, 1.0)) * uEven;
    warm += vec3(2.4, 1.3, 0.55) * uEven * exp(-off * off * 60.0) * smoothstep(0.0, 0.35, n + 0.16);
    color = mix(color, warm, uDawn);
    alpha = 1.0;
    // 지나가는 배
    float ship = az + 0.42 - 0.3 * sin(uTime * 0.021);
    float hull = smoothstep(0.05, 0.045, abs(ship)) * smoothstep(-0.047, -0.043, el) * smoothstep(-0.02, -0.024, el);
    float bulbs = smoothstep(0.35, 0.15, length(fract(vec2(ship * 150.0, el * 150.0)) - 0.5));
    color = mix(color, vec3(0.02, 0.025, 0.05) * uEven, hull * 0.85);
    color += vec3(1.0, 0.72, 0.36) * hull * bulbs * 1.5 * uEven * (0.25 + 0.75 * uLamps);
    color += vec3(1.0, 0.6, 0.28) * uLamps * uEven * 0.35 * smoothstep(0.05, 0.0, abs(ship)) * smoothstep(-0.14, -0.05, el) * step(el, -0.046) * smoothstep(-0.1, 0.4, n);
  }

  // 마을: 바닷가 언덕의 불빛과 낮은 건물들
  float coast = -0.13 - 0.05 * (texture2D(uNoise, vec2(az * 0.21, 0.4)).r - 0.5);
  float hill = 0.035 + 0.12 * (texture2D(uNoise, vec2(az * 0.16, 0.17)).r - 0.32);
  if (south > 0.0 && el > coast * south && el < hill * south) {
    vec3 land = mix(vec3(0.03, 0.045, 0.075), vec3(0.17, 0.15, 0.17), uDawn) * uEven * 0.6 + haze * 0.1;
    vec2 g = vec2(az * 95.0, el * 95.0);
    float r = hash(floor(g));
    vec2 c = fract(g) - 0.5 - 0.5 * (vec2(hash(floor(g) + 3.1), hash(floor(g) + 7.7)) - 0.5);
    float lamp = step(0.66, r) * smoothstep(0.24, 0.04, length(c));
    vec3 tone = r > 0.94 ? vec3(0.55, 0.85, 1.0) : r > 0.87 ? vec3(1.0, 0.5, 0.36) : vec3(1.0, 0.76, 0.42);
    float blink = 0.8 + 0.2 * sin(uTime * (1.0 + r * 3.0) + r * 60.0);
    color = mix(color, land, 0.94) + tone * lamp * blink * 2.1 * uEven * max(uLamps, 0.12) * (1.0 - uDawn * 0.85);
    alpha = 1.0;
  }
  float cell = floor(az * 21.0);
  float tall = (0.03 + 0.12 * pow(hash(vec2(cell, 3.0)), 2.4)) * south;
  float side = abs(fract(az * 21.0) - 0.5);
  if (el > -0.03 * south && el < tall && side < 0.4 && hash(vec2(cell, 9.0)) > 0.35) {
    vec2 g = vec2((fract(az * 21.0) - 0.1) / 0.8 * 5.0, el * 118.0);
    float r = hash(floor(g) + cell * 1.7);
    vec2 c = abs(fract(g) - 0.5);
    float pane = smoothstep(0.36, 0.28, c.x) * smoothstep(0.38, 0.3, c.y);
    vec3 wall = mix(vec3(0.05, 0.06, 0.1), vec3(0.42, 0.34, 0.34), uDawn) * uEven + haze * 0.12;
    vec3 tone = mix(vec3(1.0, 0.74, 0.4), vec3(0.7, 0.86, 1.0), step(0.86, hash(floor(g) + 2.3)));
    color = wall + tone * pane * step(0.42, r) * 1.25 * uEven * max(uLamps, 0.06) * (1.0 - uDawn * 0.85);
    alpha = 1.0;
  }

  // 불꽃
  if (uFire > 0.0 && el > -0.02) {
    for (int i = 0; i < 6; i++) {
      float k = float(i);
      float t = uTime * 0.42 + k * 0.39;
      float turn = floor(t);
      float age = fract(t);
      vec2 at = vec2((hash(vec2(turn, k)) - 0.5) * 1.5, 0.12 + 0.2 * hash(vec2(k, turn + 4.0)));
      vec2 q = vec2(az - at.x, el - at.y + 0.05 * age * age);
      float len = length(q);
      float reach = 0.17 * sqrt(age);
      float spokes = pow(0.5 + 0.5 * cos(atan(q.y, q.x) * (12.0 + 2.0 * mod(k, 3.0)) + k), 6.0);
      float spark = exp(-pow((len - reach) / 0.011, 2.0)) + 0.55 * step(len, reach) * exp((len - reach) * 26.0);
      vec3 tone = k < 1.0 ? vec3(1.0, 0.74, 0.36) : k < 2.0 ? vec3(1.0, 0.42, 0.52) : k < 3.0 ? vec3(0.5, 0.78, 1.0) : k < 4.0 ? vec3(0.98, 0.9, 0.72) : k < 5.0 ? vec3(0.78, 0.55, 1.0) : vec3(0.5, 1.0, 0.72);
      vec3 light = tone * (spark * spokes + 0.35 * exp(-len * 40.0) * step(age, 0.12)) * pow(1.0 - age, 1.3) * 3.4 * uFire * uEven;
      color += light;
      alpha = max(alpha, clamp(max(light.r, max(light.g, light.b)) / uEven, 0.0, 1.0));
    }
  }
  if (alpha < 0.004) discard;
  gl_FragColor = vec4(color, alpha);
  ${outputChunk}
}`,
    }),
  );
  mesh.frustumCulled = false;
  mesh.renderOrder = 7;
  return { mesh, dawn, fire };
}

/** 바닥이 비치는 온수. 물빛, 번지는 물결, 바닥의 그물 무늬 빛을 함께 그린다. */
function createWater(width: number, depth: number, even: { value: number }) {
  const tint = { value: new Color('#4fd6cf') };
  const rings = { value: Array.from({ length: 5 }, () => new Vector4(0, 0, -99, 0)) };
  const mesh = new Mesh(
    new PlaneGeometry(width, depth).rotateX(-Math.PI / 2),
    new ShaderMaterial({
      transparent: true,
      depthWrite: false,
      uniforms: { ...air, uEven: even, uTint: tint, uRings: rings },
      vertexShader: /* glsl */ `
varying vec3 vWorld;
varying vec2 vPool;
void main() {
  vPool = position.xz;
  vWorld = (modelMatrix * vec4(position, 1.0)).xyz;
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
}`,
      fragmentShader: /* glsl */ `
uniform sampler2D uNoise;
uniform vec3 uTint, uSkyLight;
uniform vec4 uRings[5];
uniform float uTime, uEven;
varying vec3 vWorld;
varying vec2 vPool;
${hazeChunk}
float net(vec2 p) {
  float a = texture2D(uNoise, p * 0.17 + uTime * vec2(0.011, 0.007)).r;
  float b = texture2D(uNoise, p.yx * 0.19 - uTime * vec2(0.009, 0.012) + 0.37).g;
  return pow(clamp(1.0 - abs(a - b) * 4.2, 0.0, 1.0), 5.0);
}
void main() {
  vec3 V = normalize(cameraPosition - vWorld);
  vec2 slope = (texture2D(uNoise, vPool * 0.13 + uTime * vec2(0.014, 0.01)).rg + texture2D(uNoise, vPool.yx * 0.29 - uTime * vec2(0.021, 0.014)).gr - 1.0) * 0.3;
  float crest = 0.0;
  for (int i = 0; i < 5; i++) {
    float age = uTime - uRings[i].z;
    if (age < 0.0 || age > 6.0) continue;
    vec2 away = vPool - uRings[i].xy;
    float dist = length(away) - age * 0.95;
    float wave = sin(dist * 17.0) * exp(-dist * dist * 9.0) * exp(-age * 0.55) * uRings[i].w;
    slope += normalize(away + 1e-4) * wave * 0.5;
    crest += max(wave, 0.0);
  }
  vec3 normal = normalize(vec3(-slope.x, 1.0, -slope.y));
  float fresnel = 0.03 + 0.97 * pow(1.0 - max(dot(normal, V), 0.0), 5.0);
  vec3 R = reflect(-V, normal);
  R.y = abs(R.y);
  // 창 쪽으로 튄 빛은 하늘, 나머지는 나무 천장의 따뜻한 빛
  float open = smoothstep(0.1, 0.45, -R.z) * smoothstep(0.75, 0.35, R.y);
  vec3 mirror = mix(vec3(0.5, 0.33, 0.2) * uEven * 0.55, hazeColor(vec3(R.x, 0.05, R.z)) * 1.1 + 0.02, open);
  vec3 bent = refract(-V, normal, 0.75);
  vec2 floor_ = vPool + bent.xz / max(-bent.y, 0.25) * 0.85;
  float glow = net(floor_ * 2.2) * 0.75 + net(vPool * 1.5 + 4.0) * 0.16;
  vec3 body = uTint * uEven * (0.17 + 0.62 * glow) + uTint * uSkyLight * 0.12;
  vec3 color = mix(body, mirror, fresnel) + vec3(0.9, 0.96, 1.0) * crest * 0.42 * uEven;
  gl_FragColor = vec4(color, clamp(mix(0.46, 0.94, fresnel) + glow * 0.18 + crest * 0.3, 0.0, 1.0));
  ${outputChunk}
}`,
    }),
  );
  mesh.renderOrder = 9;
  let next = 0;
  return {
    mesh,
    tint,
    /** 물 위의 한 점에서 물결이 번진다. 좌표는 물 가운데가 기준이다. */
    ripple: (x: number, z: number, strength = 1, delay = 0) => rings.value[next++ % 5].set(x, z, air.uTime.value + delay, strength),
  };
}

/** 색종이. 천장에서 흔들리며 내려와 바닥에 남는다. */
function createConfetti([x0, x1, z0, z1, top]: readonly [number, number, number, number, number], count: number, colors: string[], even: { value: number }) {
  const at = new Float32Array(count * 12);
  const corner = new Float32Array(count * 8);
  const mix = new Float32Array(count * 16);
  const tone = new Float32Array(count * 12);
  const index: number[] = [];
  const color = new Color();
  for (let i = 0; i < count; i++) {
    color.set(colors[i % colors.length]);
    for (let k = 0; k < 4; k++) {
      at.set([x0 + seed(i) * (x1 - x0), top, z0 + seed(i + 900) * (z1 - z0)], (i * 4 + k) * 3);
      corner.set([k % 2 ? 1 : -1, k > 1 ? 1 : -1], (i * 4 + k) * 2);
      mix.set([seed(i + 100), seed(i + 200), seed(i + 300), seed(i + 400)], (i * 4 + k) * 4);
      color.toArray(tone, (i * 4 + k) * 3);
    }
    index.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 1, i * 4 + 3, i * 4 + 2);
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(at, 3));
  geometry.setAttribute('corner', new BufferAttribute(corner, 2));
  geometry.setAttribute('mixed', new BufferAttribute(mix, 4));
  geometry.setAttribute('tone', new BufferAttribute(tone, 3));
  geometry.setIndex(index);
  const start = { value: 0 };
  const mesh = new Mesh(
    geometry,
    new ShaderMaterial({
      side: DoubleSide,
      uniforms: { uTime: air.uTime, uStart: start, uEven: even },
      vertexShader: /* glsl */ `
attribute vec2 corner;
attribute vec4 mixed;
attribute vec3 tone;
uniform float uTime, uStart;
varying vec3 vTone;
varying float vShade;
void main() {
  float age = uTime - uStart - mixed.x * 5.0;
  float drop = max(age, 0.0) * (0.55 + 0.5 * mixed.y);
  float y = max(position.y - drop, 0.02 + mixed.z * 0.012);
  float flying = step(0.04, y);
  vec3 p = vec3(position.x + sin(age * 2.0 + mixed.z * 6.3) * 0.16 * flying, y, position.z + cos(age * 1.7 + mixed.w * 6.3) * 0.16 * flying);
  float a = mixed.w * 6.28 + age * 3.0 * flying;
  float b = (mixed.z * 6.28 + age * 5.0) * flying;
  vec3 u = vec3(cos(a), 0.0, sin(a));
  vec3 v = vec3(-sin(a) * cos(b), sin(b), cos(a) * cos(b));
  float size = age < 0.0 ? 0.0 : 1.0;
  p += (u * corner.x * 0.026 + v * corner.y * 0.04) * size;
  vTone = tone;
  vShade = 0.55 + 0.45 * abs(cos(b));
  gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
}`,
      fragmentShader: /* glsl */ `
uniform float uEven;
varying vec3 vTone;
varying float vShade;
void main() {
  gl_FragColor = vec4(vTone * vShade * uEven, 1.0);
  ${outputChunk}
}`,
    }),
  );
  mesh.frustumCulled = false;
  mesh.visible = false;
  return {
    mesh,
    burst: () => {
      start.value = air.uTime.value;
      mesh.visible = true;
    },
    clear: () => (mesh.visible = false),
  };
}

const plain = (color: string, roughness = 0.4, metalness = 0, more: ConstructorParameters<typeof MeshStandardMaterial>[0] = {}): MeshStandardMaterial => tune(new MeshStandardMaterial({ color, roughness, metalness, ...more }), undefined, 'plain');

/** 동그란 띠를 돌려서 빛깔을 고른다. 결과는 0에서 359 사이의 각도이다. */
const hueDial =
  (tick: (pitch: number) => void): MiniGame =>
  (done, close) => {
    const canvas = h('canvas', { attrs: { 'aria-label': '빛깔 띠. 손가락으로 돌려서 고르세요.' } });
    canvas.width = canvas.height = 600;
    const context = canvas.getContext('2d') as CanvasRenderingContext2D;
    let hue = 176;
    const paint = () => {
      context.clearRect(0, 0, 600, 600);
      for (let i = 0; i < 120; i++) {
        context.beginPath();
        context.strokeStyle = `hsl(${i * 3} 72% 60%)`;
        context.lineWidth = 74;
        context.arc(300, 300, 236, ((i - 0.6) / 120) * Math.PI * 2, ((i + 0.6) / 120) * Math.PI * 2);
        context.stroke();
      }
      const pool = context.createRadialGradient(300, 260, 20, 300, 300, 172);
      pool.addColorStop(0, `hsl(${hue} 80% 86%)`);
      pool.addColorStop(1, `hsl(${hue} 62% 52%)`);
      context.fillStyle = pool;
      context.beginPath();
      context.arc(300, 300, 172, 0, 7);
      context.fill();
      context.strokeStyle = 'rgba(255, 255, 255, 0.55)';
      context.lineWidth = 5;
      for (const [x, y, r] of [[250, 290, 40], [250, 290, 68], [366, 336, 30], [366, 336, 54]]) {
        context.beginPath();
        context.ellipse(x, y, r, r * 0.42, 0, 0, 7);
        context.stroke();
      }
      const a = (hue / 180) * Math.PI;
      context.beginPath();
      context.fillStyle = '#fffaf0';
      context.strokeStyle = '#2a3350';
      context.lineWidth = 8;
      context.arc(300 + Math.cos(a) * 236, 300 + Math.sin(a) * 236, 32, 0, 7);
      context.fill();
      context.stroke();
    };
    paint();
    const turn = (event: PointerEvent) => {
      if (event.buttons === 0) return;
      const box = canvas.getBoundingClientRect();
      const next = Math.round(((Math.atan2(event.clientY - box.top - box.height / 2, event.clientX - box.left - box.width / 2) * 180) / Math.PI + 360) % 360);
      if (Math.floor(next / 24) !== Math.floor(hue / 24)) tick(0.9 + next / 600);
      hue = next;
      paint();
    };
    canvas.onpointerdown = (event) => {
      canvas.setPointerCapture(event.pointerId);
      turn(event);
    };
    canvas.onpointermove = turn;
    return sheet({ title: '물빛 고르기', onClose: close, body: h('div', { class: 'draw square' }, h('p', { class: 'lead' }, '띠를 돌려서 물속 등의 빛깔을 골라요.'), canvas), action: { label: '이 빛으로 켜기', run: () => done(String(hue)) } });
  };

const hueName = (hue: number): string => ['노을 분홍', '귤빛', '햇살 노랑', '새싹 연두', '숲속 초록', '산호 바다빛', '바다 파랑', '밤하늘 파랑', '라벤더 보라', '진달래 분홍'][Math.round(((hue + 6) % 360) / 36) % 10];

/** 해돋이 호텔: 행운 카드, 딸기 뷔페, 온수 풀, 카운트다운 파티, 하룻밤 */
export default async (area: Area): Promise<void> => {
  const [nodes, farm] = await Promise.all([area.model('room-hotel'), area.model('farm')]);
  const { sound, engine } = area.stage;
  const { choose, mix, timing, rhythm, scratch, quiz } = games(sound);
  const even = { value: 1 };

  /** 떼어 움직일 물건을 제자리의 묶음에 넣는다. */
  const loose = (name: string, x: number, y: number, z: number): Group => {
    const node = nodes.get(name) as Object3D;
    const group = new Group();
    group.position.set(x, y, z);
    area.group.add(group, node);
    group.updateMatrixWorld(true);
    node.updateMatrixWorld(true);
    group.attach(node);
    return group;
  };
  area.group.add(nodes.get('hotel') as Object3D);

  /** 톡 튀어나오며 나타나는 물건들 */
  const popping = new Map<Object3D, number>();
  const pop = (thing: Object3D, delay = 0) => {
    thing.visible = true;
    thing.scale.setScalar(0.001);
    popping.set(thing, -delay);
  };
  const hide = (...things: Object3D[]) => {
    for (const thing of things) {
      thing.visible = false;
      popping.delete(thing);
    }
  };

  const outside = createOutside(even);
  area.put(outside.mesh, 2, 6, -0.5);

  // 로비, 풀, 바, 객실
  const rooms = {
    lobby: { cage: [-7.5, 5.5, 0.5, 8, 3.9], fill: '#ffe9d2' },
    pool: { cage: [-9, 0, -9, -0.5, 3.9], fill: '#e9f2ea' },
    bar: { cage: [1, 10, -9, -0.5, 3.9], fill: '#ffc9ea' },
    suite: { cage: [6.5, 13, 0.5, 8, 2.8], fill: '#ffe6cf' },
  } satisfies Record<string, { cage: [number, number, number, number, number]; fill: string }>;
  type RoomName = keyof typeof rooms;
  const names = Object.keys(rooms) as RoomName[];
  let here: RoomName = 'lobby';
  area.arrive = [0.2, 6.35, N];
  area.walk = [[-7.3, 5.3, 0.7, 7.8], [-8.8, -0.2, -8.8, -0.7], [1.2, 9.8, -8.8, -0.7], [6.7, 12.8, 0.7, 7.8], [-5.35, -3.65, -1.2, 1.2], [2.3, 4.0, -1.2, 1.2], [4.8, 7.2, 1.05, 2.25]];
  area.cage = names.map((name) => rooms[name].cage);
  const wake = new Color(rooms.lobby.fill);
  /** 들어간 방에 맞춰 두 사람을 비추는 빛을 바꾼다. */
  const look = () => {
    const { x, z } = area.local(area.stage.motion.position);
    const at = names.find((name) => {
      const [x0, x1, z0, z1] = rooms[name].cage;
      return x > x0 && x < x1 && z > z0 && z < z1;
    });
    if (!at || at === here) return;
    here = at;
    area.cage = [rooms[at].cage, ...names.filter((name) => name !== at).map((name) => rooms[name].cage)];
    wake.set(rooms[at].fill);
    area['seen'].lamps = -1;
  };

  const solids: [number, number, number, number][] = [
    [-5.85, 3.3, 0.42, 1.75], [-7.3, 3.3, 0.3, 1.7], [-7.15, 6.75, 0.5, 1], [-4.9, 6.75, 0.5, 1.02], [-2.45, 7.3, 0.4, 0.34], [2.7, 4.25, 1.76, 0.53],
    [-4.6, -6.42, 3.35, 2.35], [-0.15, -6.4, 0.2, 1.7], [-1.05, -0.8, 0.78, 0.26], [-7.08, -2.1, 0.9, 0.9],
    [5.5, -7.75, 2.2, 1.08], [8.35, -4.3, 0.42, 2.3], [9.8, -4.3, 0.3, 2.2], [2.15, -8.35, 0.76, 0.4], [8.85, -8.35, 0.76, 0.4],
    [9.9, 6.72, 1.1, 1.22], [8.48, 7.55, 0.27, 0.25], [11.32, 7.55, 0.27, 0.25], [6.85, 4.4, 0.34, 0.86], [6.85, 6.35, 0.32, 0.7], [12.6, 5.6, 0.38, 0.42],
  ];
  for (const solid of solids) area.box(...solid);
  const rounds: [number, number, number][] = [
    [-1.3, 4.4, 0.54], [-7, 5.35, 0.26], [5, 7.45, 0.3], [5, 2.95, 0.27], [-3.05, 1.15, 0.24], [-8.45, -1.1, 0.36], [-0.6, -8.45, 0.3], [-2.4, -1.05, 0.28], [-8.4, -3.7, 0.2], [-0.75, -3.6, 0.2],
    [5.5, -3.5, 0.4], [4.05, -6.12, 0.36], [7.45, -5.9, 0.2], [7.45, -4.95, 0.2], [7.45, -3.65, 0.2], [7.45, -2.7, 0.2], [9.9, 4.72, 0.44], [12.45, 7.25, 0.3], [9.55, 0.95, 0.2],
  ];
  for (const round of rounds) area.post(...round);

  // ───────── 프런트: 행운 카드 ─────────
  const bell = loose('bell', -5.78, 1.036, 3.22);
  const key = loose('key', -5.72, 1.04, 2.7);
  let rang = 9;
  const tag = area.canvas(0.074, 0.134, () => {}, { detail: 1400 });
  tag.mesh.rotation.set(-Math.PI / 2, 0, 0);
  const tagHolder = new Group().add(tag.mesh);
  tagHolder.position.set(-5.72, 1.0565, 2.88);
  tagHolder.rotation.y = -Math.PI / 2;
  key.attach(area.group.add(tagHolder) && tagHolder);
  const views: Record<string, [string, string]> = { '바다가 보이는 방': ['#2f6f8c', '바다'], '별이 보이는 방': ['#3a3f78', '별'], '정원이 보이는 방': ['#4f7f4a', '정원'] };
  const label = (name: string) =>
    tag.redraw((context, w, height) => {
      const [color, text] = views[name] ?? views['바다가 보이는 방'];
      context.fillStyle = color;
      context.fillRect(0, 0, w, height);
      context.strokeStyle = '#f3d9a0';
      context.lineWidth = w * 0.06;
      context.strokeRect(w * 0.08, w * 0.08, w * 0.84, height - w * 0.16);
      context.fillStyle = '#fff6e3';
      context.textAlign = 'center';
      context.font = `${w * 0.36}px 'Gowun Batang', serif`;
      context.fillText('26', w / 2, height * 0.42);
      context.font = `${w * 0.3}px 'Gowun Batang', serif`;
      context.fillText(text, w / 2, height * 0.74);
    });
  const card = area.canvas(0.56, 0.34, () => {}, { detail: 900 });
  const cardHolder = new Group().add(card.mesh);
  card.mesh.rotation.x = -0.32;
  card.mesh.position.y = 0.17;
  cardHolder.position.set(-5.84, 1.045, 3.3);
  cardHolder.rotation.y = W;
  area.group.add(cardHolder);
  const print = (prize: string) =>
    card.redraw((context, w, height) => {
      const paper = context.createLinearGradient(0, 0, w, height);
      paper.addColorStop(0, '#fff3d6');
      paper.addColorStop(1, '#ffd7b0');
      context.fillStyle = paper;
      context.fillRect(0, 0, w, height);
      context.strokeStyle = '#c8913f';
      context.lineWidth = w * 0.014;
      context.strokeRect(w * 0.03, w * 0.03, w * 0.94, height - w * 0.06);
      // 해와 햇살
      context.save();
      context.translate(w / 2, height * 0.38);
      context.fillStyle = '#ef7d45';
      context.beginPath();
      context.arc(0, 0, height * 0.15, Math.PI, 0);
      context.fill();
      context.lineWidth = w * 0.01;
      context.strokeStyle = '#ef9a56';
      for (let i = 0; i < 9; i++) {
        const a = Math.PI + (i / 8) * Math.PI;
        context.beginPath();
        context.moveTo(Math.cos(a) * height * 0.19, Math.sin(a) * height * 0.19);
        context.lineTo(Math.cos(a) * height * 0.26, Math.sin(a) * height * 0.26);
        context.stroke();
      }
      context.restore();
      context.fillStyle = '#a14a34';
      context.textAlign = 'center';
      context.font = `${height * 0.1}px 'Gowun Batang', serif`;
      context.fillText('오늘의 행운', w / 2, height * 0.55);
      context.fillStyle = '#3a2c22';
      let size = height * 0.2;
      context.font = `${size}px 'Gowun Batang', serif`;
      size *= Math.min(1, (w * 0.84) / context.measureText(prize).width);
      context.font = `${size}px 'Gowun Batang', serif`;
      context.fillText(prize, w / 2, height * 0.79);
    });
  const goldDust = createConfetti([-6.3, -4.6, 2.3, 4.3, 3.1], 90, ['#ffd27a', '#ffb45a', '#fff0c8', '#ff9d7a'], even);
  area.put(goldDust.mesh);
  const clearDesk = () => {
    hide(key, cardHolder);
    goldDust.clear();
  };
  clearDesk();
  const prizes = [
    { name: '늦은 체크아웃', note: '내일은 정오까지 늦잠 자도 돼요' },
    { name: '딸기 한 접시 더', note: '뷔페에서 한 번 더 담을 수 있어요' },
    { name: '발 마사지 십 분', note: '서로에게 해 주기' },
    { name: '소원 하나 들어주기', note: '올해 안에 꼭 쓰세요' },
    { name: '수평선이 보이는 자리', note: '첫해를 맨 앞에서 봐요' },
    { name: '설거지 면제권', note: '집에 가서 쓰세요' },
  ];
  area.doing({
    id: 'hotel/scratch',
    label: '프런트에서 행운 카드 받기',
    at: [-4.75, 0, 3.3],
    places: [
      { at: [-4.98, 0, 2.92], heading: W },
      { at: [-4.98, 0, 3.66], heading: W },
    ],
    view: { still: true, eye: [-6.72, 1.72, 3.0], look: [-4.98, 1.12, 3.3] },
    line: '프런트에 아무도 안 보여요. 종을 울려 볼까요?',
    steps: [
      { label: '종 울리기', line: '맑은 소리가 로비에 퍼졌어요. 어서 오세요.', clip: 'reach', wait: 1.8, view: { still: true, eye: [-6.7, 1.66, 2.75], look: [-5.3, 1.1, 3.22] }, run: () => { rang = 0; sound.bell(0.8); } },
      { label: '방 고르기', game: choose('어떤 방에 묵을까요?', [{ name: '바다가 보이는 방', color: '#2f6f8c', note: '파도 소리에 잠들어요' }, { name: '별이 보이는 방', color: '#3a3f78', note: '천장에 별이 흘러요' }, { name: '정원이 보이는 방', color: '#4f7f4a', note: '아침에 새가 울어요' }]), line: (result) => `${josa(result, '으로/로')} 정했어요. 열쇠를 받았어요.`, sound: 'ornament', wait: 2, view: { still: true, eye: [-6.7, 1.66, 2.6], look: [-5.45, 1.08, 2.98] }, run: (result) => { label(result); pop(key); } },
      { label: '행운 카드 긁기', game: scratch('행운 카드', '손님께만 드리는 새해 카드예요. 은박을 긁어 보세요.', prizes), line: (result) => `‘${result}’에 당첨됐어요.`, sound: 'cheer', clip: 'cheer', wait: 2.6, view: { still: true, eye: [-6.72, 1.75, 3.05], look: [-5.2, 1.2, 3.3] }, run: (result) => { print(result); pop(cardHolder); goldDust.burst(); } },
      { label: '카드 나눠 갖기', line: '반으로 접어서 서로의 주머니에 넣어 주었어요.', clip: 'reach', hearts: true, wait: 2, view: { still: true, eye: [-6.72, 1.72, 3.0], look: [-4.98, 1.12, 3.3] }, run: () => hide(cardHolder) },
    ],
    finish: '열쇠도 행운도 챙겼어요. 이제 호텔을 둘러봐요.',
    reset: clearDesk,
  });

  // ───────── 딸기 뷔페 ─────────
  const [bx, bz] = [2.7, 4.25];
  const sweets: Record<string, [string, number, number]> = { '딸기 케이크': ['cake', -0.105, -0.035], '딸기 타르트': ['tart', 0.1, -0.055], '딸기 마카롱': ['macaron', 0, 0.1], '초콜릿 딸기': ['choco', -0.105, 0.085], '딸기 우유 푸딩': ['pudding', 0.115, 0.075], '딸기 샌드위치': ['sandwich', 0.005, -0.12] };
  const dish = new Map(Object.entries(sweets).map(([name, [part, dx, dz]]) => [name, loose(part, bx + 0.02 + dx, 0.862, bz + 0.2 + dz)]));
  const chocolate = createChocolate(even);
  area.put(chocolate.mesh, bx + 1.2, 0, bz);
  // 초콜릿을 입힌 딸기 세 알이 놓이는 접시
  const dipped = Array.from({ length: 3 }, (_, i) => {
    const berry = new Group();
    const fruit = new Mesh(new LatheGeometry([[0, 0], [0.02, 0.014], [0.031, 0.04], [0.026, 0.058], [0, 0.062]].map(([x, y]) => new Vector2(x, y)), 10), plain('#d7222c', 0.3));
    const coat = new Mesh(new LatheGeometry([[0, -0.002], [0.0225, 0.014], [0.034, 0.04], [0.0325, 0.045], [0, 0.046]].map(([x, y]) => new Vector2(x, y)), 10), plain('#3f1f13', 0.12));
    const leaf = new Mesh(new ConeGeometry(0.02, 0.01, 5), plain('#5f9a48', 0.7));
    leaf.position.y = 0.064;
    berry.add(fruit, coat, leaf);
    berry.position.set(bx + 0.62 + i * 0.105, 0.853, bz + 0.33 - (i % 2) * 0.05);
    berry.rotation.z = 0.2 * (i - 1);
    area.group.add(berry);
    return berry;
  });
  const saucer = new Mesh(new CylinderGeometry(0.2, 0.17, 0.014, 30), plain('#fffaf2', 0.12));
  saucer.scale.z = 0.62;
  area.put(saucer, bx + 0.725, 0.852, bz + 0.31);
  const clearTable = () => {
    hide(...dish.values(), ...dipped);
    chocolate.flow.value = 0;
  };
  clearTable();
  area.doing({
    id: 'hotel/buffet',
    label: '딸기 뷔페 담기',
    at: [2.7, 0, 3.2],
    reach: 2.1,
    places: [
      { at: [2.38, 0, 3.42], heading: S },
      { at: [3.08, 0, 3.42], heading: S },
    ],
    view: { eye: [2.35, 1.85, 6.2], look: [2.72, 0.98, 3.75] },
    line: '딸기로 만든 디저트가 층층이 놓여 있어요. 접시는 하나만 들었어요.',
    steps: [
      { label: '세 가지 담기', game: mix('한 접시 고르기', '둘이 나눠 먹을 디저트를 세 가지까지 골라요.', Object.keys(sweets).map((name, i) => ({ name, color: ['#f0d49c', '#cf944f', '#ee97a6', '#4a2618', '#fbd3d6', '#fff2e0'][i] })), 3, '접시에 담기'), line: (result) => `${josa(result, '을/를')} 담았어요.`, sound: 'ornament', wait: 2.4, view: { eye: [2.86, 1.62, 5.35], look: [2.72, 0.9, 4.2] }, run: (result) => { const picked = [...dish.keys()].filter((name) => result.includes(name)); (picked.length > 0 ? picked : ['딸기 케이크', '딸기 타르트', '초콜릿 딸기']).forEach((name, i) => pop(dish.get(name) as Group, i * 0.28)); } },
      { label: '초콜릿 분수 켜기', line: '따뜻한 초콜릿이 세 층을 타고 흘러내려요.', sound: 'pour', wait: 2.6, view: { eye: [3.75, 1.66, 5.75], look: [3.45, 1.08, 3.95] }, run: () => (chocolate.flow.value = 1) },
      { label: '딸기에 초콜릿 입히기', game: timing({ title: '초콜릿 입히기', guide: '초콜릿이 가장 도톰하게 흐를 때 딸기를 담가요.', button: '담그기', rounds: 3 }), line: (result) => (result.startsWith('3') ? '세 알 모두 반들반들하게 입혔어요.' : '조금 얇게 입었지만 더 달콤해요.'), clip: 'reach', item: 'strawberry', wait: 2, run: () => dipped.forEach((berry, i) => pop(berry, i * 0.22)) },
      { label: '서로 먹여 주기', line: '한 입씩 바꿔 먹었어요. 입가에 크림이 묻었네요.', clip: 'reach', hearts: true, wait: 2.2, view: { eye: [2.55, 1.62, 5.55], look: [2.73, 1.06, 3.55] } },
      { label: '접시 비우기', line: '마지막 딸기까지 반으로 나눠 먹었어요.', item: 'fork', clip: 'cheer', sound: 'sparkle', wait: 2, run: () => hide(...dish.values(), ...dipped) },
    ],
    finish: '배는 부른데 딸기는 또 들어가요.',
    reset: clearTable,
  });

  // ───────── 온수 풀 ─────────
  const water = createWater(6.2, 4.25, even);
  const [px, pz] = [-4.6, -6.425];
  area.put(water.mesh, px, WATER, pz);
  area.steam([[-6.4, -0.05, -7.6, 0.5], [-4.6, -0.05, -7.9, 0.55], [-2.7, -0.05, -7.4, 0.5], [-6.9, -0.05, -5.6, 0.42], [-2.3, -0.05, -5.4, 0.42], [-4.4, -0.05, -6.7, 0.5]]);
  const fall = new Mesh(new PlaneGeometry(1.35, 1.75, 1, 1), createFall(even));
  area.put(fall, -0.62, 0.68, -6.4, W);
  fall.renderOrder = 10;
  const citrus = new Group();
  const peel = plain('#f7c02f', 0.55);
  const stem = plain('#6f9a44', 0.7);
  const fruits = Array.from({ length: 9 }, (_, i) => {
    const fruit = new Group();
    const body = new Mesh(new SphereGeometry(0.085, 14, 10), peel);
    body.scale.y = 0.86;
    const cap = new Mesh(new ConeGeometry(0.022, 0.016, 6), stem);
    cap.position.y = 0.074;
    fruit.add(body, cap);
    fruit.position.set((seed(i + 5) - 0.5) * 4.4, 0.01, -0.9 + seed(i + 50) * 1.9);
    citrus.add(fruit);
    return fruit;
  });
  citrus.position.set(px, WATER, pz);
  area.group.add(citrus);
  const tint = new Color('#4fd6cf');
  const calm = () => {
    citrus.visible = false;
    tint.set('#4fd6cf');
  };
  calm();
  area.doing({
    id: 'hotel/pool',
    label: '온수 풀에 들어가기',
    at: [-4.6, 0, -3.55],
    reach: 2.4,
    places: [
      { at: [-4.98, BENCH, -4.62], heading: N, clip: 'sit' },
      { at: [-4.22, BENCH, -4.62], heading: N, clip: 'sit' },
    ],
    view: { eye: [-4.0, 0.95, -7.35], look: [-4.6, 0.12, -4.75] },
    line: '어깨까지 따뜻해요. 김 사이로 바다가 보여요.',
    steps: [
      { label: '물빛 고르기', game: hueDial((pitch) => sound.tick(pitch)), line: (result) => `물속 등이 ${josa(hueName(Number(result) || 176), '으로/로')} 켜졌어요.`, sound: 'sparkle', wait: 2.2, view: { eye: [-3.5, 1.55, -7.9], look: [-4.6, 0.0, -5.0] }, run: (result) => tint.setHSL((Number(result) || 176) / 360, 0.72, 0.55) },
      { label: '유자 띄우기', line: '노란 유자가 동동 떠요. 물에서 새콤한 향이 나요.', sound: 'pour', clip: 'push', wait: 2.4, view: { eye: [-4.3, 1.15, -7.7], look: [-4.6, 0.02, -5.1] }, run: () => { pop(citrus); fruits.slice(0, 5).forEach((fruit, i) => water.ripple(fruit.position.x, fruit.position.z, 0.8, i * 0.12)); } },
      { label: '물결 보내기', line: '한 사람이 보낸 물결이 다른 사람에게 닿았어요.', sound: 'whoosh', clip: 'push', hearts: true, wait: 3, view: { eye: [-4.75, 1.7, -7.3], look: [-4.6, -0.05, -5.0] }, run: () => { water.ripple(-0.38, 1.35, 1.6); water.ripple(0.38, 1.35, 1.6, 0.5); water.ripple(0, 0.9, 1.2, 1.1); } },
      { label: '어깨 기대고 바다 보기', line: '불 켠 배 한 척이 천천히 수평선을 지나가요.', hearts: true, wait: 4, view: { eye: [-2.35, 1.05, -3.9], look: [-5.3, 0.32, -6.6] } },
    ],
    finish: '손끝이 쪼글쪼글해질 때까지 있었어요.',
    reset: calm,
  });

  // ───────── 바와 카운트다운 파티 ─────────
  const party = { on: false, since: 0, dance: 0, left: -1, glow: 0 };
  const lights = createLights(even);
  area.put(lights.floor, 5.5, 0.022, -4.6);
  lights.beams.forEach((beam, i) => {
    beam.position.set([3.3, 4.8, 6.2, 7.7][i], 3.72, -6.7);
    area.group.add(beam);
  });
  const mirrorBall = new Mesh(new IcosahedronGeometry(0.3, 2), plain('#e8ecf6', 0.12, 1, { flatShading: true }));
  area.put(mirrorBall, 5.5, 3.5, -4.9);
  const cord = new Mesh(new CylinderGeometry(0.008, 0.008, 0.7, 5), plain('#888a9a', 0.4, 0.7));
  area.put(cord, 5.5, 4.05, -4.9);

  // 디제이 양
  const dj = new Group();
  const part = (name: string) => (farm.get(name) as Object3D).clone();
  const djHead = part('sheep-head');
  const phones = new Group();
  const band = new Mesh(new TorusGeometry(0.15, 0.014, 8, 20, Math.PI), plain('#20222e', 0.35));
  band.position.set(0, 0.1, 0.07);
  phones.add(band);
  for (const side of [-1, 1]) {
    const cup = new Mesh(new CylinderGeometry(0.052, 0.052, 0.045, 16).rotateZ(Math.PI / 2), plain('#ff5fb8', 0.35));
    cup.position.set(side * 0.15, 0.09, 0.07);
    phones.add(cup);
  }
  djHead.add(phones);
  dj.add(part('sheep-body'), djHead);
  dj.scale.setScalar(1.35);
  dj.position.set(5.5, 0.72, -8.02);
  area.group.add(dj);
  const pivot = djHead.position.clone();

  const drinks: Record<string, string> = { '딸기 에이드': '#ff5d6c', '유자 토닉': '#ffd34a', '포도 스파클링': '#9b6bff', '무알코올 샴페인': '#ffd9a0' };
  const glasses = [-0.15, 0.15].map((x) => {
    const glass = new Group();
    const drink = new Mesh(new LatheGeometry([[0, 0.1], [0.03, 0.115], [0.043, 0.165], [0.045, 0.19], [0, 0.19]].map(([a, b]) => new Vector2(a, b)), 16), plain('#ffd9a0', 0.15, 0, { emissive: '#ffd9a0', emissiveIntensity: 0.5 }));
    const cup = new Mesh(new LatheGeometry([[0, 0], [0.042, 0], [0.04, 0.006], [0.006, 0.014], [0.006, 0.092], [0.034, 0.112], [0.05, 0.17], [0.048, 0.235]].map(([a, b]) => new Vector2(a, b)), 18), plain('#eaf4ff', 0.05, 0, { transparent: true, opacity: 0.34, side: DoubleSide, depthWrite: false }));
    cup.renderOrder = 12;
    glass.add(drink, cup);
    glass.position.set(5.5 + x, 0.697, -3.56);
    area.group.add(glass);
    return { glass, drink: drink.material as MeshStandardMaterial };
  });
  const tower = createTower();
  area.put(tower.mesh, 4.05, 0.62, -6.12);
  const stand = new Mesh(new CylinderGeometry(0.3, 0.34, 0.62, 28), plain('#ded0ea', 0.9));
  area.put(stand, 4.05, 0.31, -6.12);

  const screen = area.canvas(2.94, 1.26, () => {}, { glow: true, detail: 200 });
  area.put(screen.mesh, 5.5, 3.07, -8.555);
  let shown = '';
  const paint = (time: number) => {
    const frame = Math.floor(time * (party.on ? 8 : 3));
    const text = `${party.left}/${frame}`;
    if (text === shown || (here !== 'bar' && shown)) return;
    shown = text;
    screen.redraw((context, w, height) => {
      const back = context.createLinearGradient(0, 0, w, height);
      back.addColorStop(0, party.left === 0 ? '#5a1f4e' : '#17143a');
      back.addColorStop(1, party.left === 0 ? '#b8553c' : '#3a1b52');
      context.fillStyle = back;
      context.fillRect(0, 0, w, height);
      const bars = 24;
      for (let i = 0; i < bars; i++) {
        const level = (party.on ? 0.2 + 0.7 * seed(i * 3.1 + frame * 1.7) : 0.12 + 0.1 * Math.sin(i * 0.7 + frame * 0.4)) * height * 0.42;
        context.fillStyle = `hsl(${300 - i * 6} 90% ${party.on ? 62 : 46}%)`;
        context.globalAlpha = party.left >= 0 ? 0.4 : 0.9;
        for (let y = 0; y < level; y += height * 0.05) context.fillRect((i + 0.15) * (w / bars), height - y - height * 0.045, (w / bars) * 0.7, height * 0.034);
      }
      context.globalAlpha = 1;
      context.fillStyle = '#fff3dc';
      context.textAlign = 'center';
      context.textBaseline = 'middle';
      if (party.left > 0) {
        context.shadowColor = '#ff7fc4';
        context.shadowBlur = height * 0.12;
        context.font = `${height * 0.86}px 'Gowun Batang', serif`;
        context.fillText(String(party.left), w / 2, height * 0.54);
        context.shadowBlur = 0;
      } else if (party.left === 0) {
        context.font = `${height * 0.4}px 'Gowun Batang', serif`;
        context.fillText('2027', w / 2, height * 0.34);
        context.font = `${height * 0.17}px 'Gowun Batang', serif`;
        context.fillText('새해 복 많이 받으세요', w / 2, height * 0.68);
      } else {
        context.font = `${height * 0.2}px 'Gowun Batang', serif`;
        context.fillText(party.on ? '다 같이 춤춰요' : '26층 해돋이 라운지', w / 2, height * 0.32);
      }
    });
  };
  const paper = createConfetti([2.6, 8.4, -8.2, -1.6, 4.1], 320, ['#ff6f9f', '#ffd166', '#6fd6ff', '#fff3dc', '#b28bff', '#ff9d5c'], even);
  area.put(paper.mesh);
  const clearParty = () => {
    if (party.on) sound.play(null);
    Object.assign(party, { on: false, since: 0, dance: 0, left: -1 });
    outside.fire.value = 0;
    paper.clear();
    hide(...glasses.map(({ glass }) => glass));
    shown = '';
  };
  clearParty();
  const notes = [[0, 0, 523], [0.54, 1, 659], [1.08, 2, 784], [1.62, 1, 659], [2.16, 3, 880], [2.7, 2, 784], [3.24, 0, 523], [3.51, 1, 587], [3.78, 2, 659], [4.32, 3, 1047]] as [number, number, number][];
  area.doing({
    id: 'hotel/bar',
    label: '카운트다운 파티 시작하기',
    at: [5.5, 0, -4.4],
    reach: 2.3,
    places: [
      { at: [5.13, 0.02, -4.35], heading: S },
      { at: [5.87, 0.02, -4.35], heading: S },
    ],
    view: { eye: [5.5, 1.5, -1.75], look: [5.5, 1.16, -4.5] },
    line: '26층 바에 왔어요. 양 디제이가 헤드폰을 고쳐 써요.',
    steps: [
      { label: '잔 고르기', game: choose('무엇을 마실까요?', [{ name: '딸기 에이드', color: '#ff5d6c', note: '생딸기를 으깨 넣었어요' }, { name: '유자 토닉', color: '#ffd34a', note: '새콤하고 톡 쏴요' }, { name: '포도 스파클링', color: '#9b6bff', note: '열두 알을 띄웠어요' }, { name: '무알코올 샴페인', color: '#ffd9a0', note: '거품이 오래가요' }]), line: (result) => `${josa(result, '이/가')} 나왔어요. 잔이 은은하게 빛나요.`, sound: 'pour', wait: 2, view: { eye: [5.5, 1.42, -2.0], look: [5.5, 0.98, -4.1] }, run: (result) => glasses.forEach(({ glass, drink }, i) => { drink.color.set(drinks[result] ?? '#ffd9a0'); drink.emissive.copy(drink.color); pop(glass, i * 0.2); }) },
      { label: '건배하기', line: '쨍, 잔이 부딪히자 잔 탑에도 불이 켜졌어요.', sound: 'ornament', clip: 'reach', item: 'glass', hearts: true, wait: 1.8, view: { eye: [6.1, 1.6, -2.2], look: [5.2, 1.05, -4.5] }, run: () => (party.glow = 1) },
      { label: '디제이와 장단 맞추기', game: rhythm({ title: '장단 맞추기', guide: '내려오는 빛이 선에 닿을 때 그 줄을 눌러요.', notes }), line: '음악이 켜지고 바닥에 불이 들어왔어요.', sound: 'cheer', wait: 2.4, view: { eye: [5.5, 1.35, -1.25], look: [5.5, 1.62, -5.4] }, run: () => { Object.assign(party, { on: true, since: 0 }); sound.play(lounge); } },
      { label: '춤추기', line: '발밑의 불빛을 밟으며 빙그르르 돌아요.', clip: 'cheer', item: 'none', hearts: true, wait: 7, view: { eye: [5.5, 2.15, -1.35], look: [5.5, 1.05, -4.6] }, run: () => (party.dance = 1) },
      { label: '카운트다운 세기', line: '다 함께 거꾸로 세요. 열, 아홉, 여덟…', wait: COUNT + 4, view: { eye: [5.5, 1.12, -1.15], look: [5.5, 1.75, -5.2] }, run: () => { Object.assign(party, { dance: 0, left: COUNT, since: 0 }); sound.tick(1.1); } },
    ],
    finish: '색종이가 내려앉은 바닥에서 올해의 첫 춤을 췄어요.',
    update: (_dt, step, since) => {
      const { motion, companion, me, sync } = area.stage;
      // 잔을 부딪친다.
      const clink = step === 2 ? Math.max(0, Math.sin(Math.min(since, 0.9) * 3.5)) : 0;
      glasses.forEach(({ glass }, i) => (glass.rotation.z = (i ? 1 : -1) * -clink * 0.32));
      const spin = step === 4 ? since : 0;
      const beat = party.on ? Math.abs(Math.sin((party.since * Math.PI) / (lounge.beat * 2))) : 0;
      const seat = area.doings['now']?.seat ?? 0;
      const spots = [0, 1].map((k) => {
        const turn = spin > 0 && spin < 6.6 ? (spin / 6.6) * Math.PI * 2 : 0;
        const side = k ? 1 : -1;
        return { at: area.at(5.5 + Math.cos(turn) * 0.37 * side, 0.02 + (step >= 3 ? beat * 0.045 : 0), -4.35 + Math.sin(turn) * 0.37 * side), heading: S + (turn > 0 ? Math.sin(turn * 2) * 0.6 : 0) + (step >= 3 ? Math.sin(party.since * 2.9 + k * 2) * 0.16 : 0) };
      });
      const mine = spots[seat];
      motion.position.copy(mine.at);
      motion.heading = mine.heading;
      const other = spots[1 - seat];
      companion?.strike({ at: other.at.toArray(), heading: other.heading, clip: 'idle' });
      if (spin > 0 && Math.floor(spin / 2.1) !== party.dance - 1 && party.dance < 4) {
        party.dance++;
        const clip = party.dance % 2 ? 'cheer' : 'wave';
        me.act(clip);
        companion?.avatar.act(clip);
        sync.sendEvent({ type: 'pose', clip });
      }
    },
    reset: () => {
      clearParty();
      party.glow = 0;
    },
  });

  // ───────── 객실의 하룻밤 ─────────
  const blanket = loose('blanket', 9.9, 0.5, 5.6);
  const breakfast = loose('breakfast', 9.9, 0.436, 4.72);
  const night = createStars(even);
  area.put(night.mesh, 9.75, 3.06, 4.25);
  const beams = createSunbeam(even);
  area.put(beams.mesh, 9.75, 0.035, 5.1);
  const sleep = { dawn: 0, stars: 0, bright: 0 };
  let hums = 0;
  const clearNight = () => {
    hide(blanket, breakfast);
    Object.assign(sleep, { dawn: 0, stars: 0, bright: 0 });
    hums = 0;
    area.dim(1, 1);
  };
  clearNight();
  const faces = { eye: [10.75, 1.5, 2.95], look: [9.9, 0.98, 5.5] } as const;
  area.doing({
    id: 'hotel/night',
    label: '침대에 걸터앉기',
    at: [9.9, 0, 3.9],
    reach: 2.2,
    places: [
      { at: [9.55, 0.52, 5.5], heading: N - 0.12, clip: 'sit' },
      { at: [10.25, 0.52, 5.5], heading: N - 0.12, clip: 'sit' },
    ],
    view: faces,
    line: '폭신한 침대 끝에 나란히 앉았어요. 창밖에 불빛이 가득해요.',
    steps: [
      { label: '담요 덮고 야경 보기', line: '담요 하나를 같이 덮고 켜진 창을 세어 봤어요.', sound: 'whoosh', hearts: true, wait: 2.6, view: { eye: [9.0, 1.28, 3.2], look: [10.25, 1.18, 5.9] }, run: () => pop(blanket) },
      { label: '잠들기 전 세 가지 묻기', game: quiz({ title: '잠들기 전에', questions: [{ text: '오늘 가장 좋았던 순간은?', options: ['같이 걸을 때', '맛있는 걸 먹을 때', '지금 이 순간'] }, { text: '내일은 몇 시에 일어날까요?', options: ['해 뜨기 전에', '배고플 때', '깨우지 마세요'] }, { text: '꿈에서 어디로 갈까요?', options: ['눈 오는 마을', '따뜻한 바다', '우리 집 거실'] }] }), line: (result) => `“${result}” 라고 속삭였어요.`, hearts: true, wait: 2.4, view: { eye: [10.3, 1.4, 3.35], look: [9.9, 1.05, 5.5] } },
      { label: '불 끄고 잠들기', line: '불을 끄니 천장에 별이 떴어요. 잘 자요.', sound: 'click', wait: 7, view: { eye: [10.6, 1.2, 2.6], look: [9.9, 1.42, 5.6] }, run: () => { area.dim(0.05, 1.6); Object.assign(sleep, { stars: 1, dawn: 0 }); hums = 0; } },
      { label: '늦은 아침 맞기', line: '커튼 사이로 해가 들어왔어요. 늦잠 자기 성공이에요.', sound: 'sparkle', clip: 'cheer', wait: 5, view: { eye: [10.45, 1.42, 2.7], look: [9.9, 1.32, 5.8] }, run: () => { area.dim(0.75, 3); Object.assign(sleep, { stars: 0, dawn: 1 }); } },
      { label: '아침 고르기', game: mix('늦은 아침', '방으로 가져다줄 아침을 두 가지 골라요.', [{ name: '딸기 토스트', color: '#d99c4e' }, { name: '달걀 프라이', color: '#ffb52e' }, { name: '따뜻한 코코아', color: '#6b4028' }, { name: '사과 한 알', color: '#c8402f' }, { name: '옥수수 수프', color: '#f4d58a' }], 2, '주문하기'), line: (result) => `${josa(result, '이/가')} 왔어요. 잠옷 바람으로 천천히 먹었어요.`, sound: 'bell', item: 'fork', hearts: true, wait: 2.6, view: { eye: [10.6, 1.62, 3.0], look: [9.9, 0.78, 5.1] }, run: () => pop(breakfast) },
    ],
    finish: '체크아웃은 천천히 해도 된대요.',
    update: (_dt, step, since) => {
      if (step !== 3) return;
      const tune = [392, 330, 294, 330, 262, 294, 262];
      if (hums < tune.length && since > 0.6 + hums * 0.8) sound.note(tune[hums++], 2.2);
    },
    reset: clearNight,
  });

  // 쉬는 자리
  area.fire(-6.92, 0.12, 6.75, 0.62);
  area.bench({ id: 'hotel-fire', label: '벽난로 앞에서 몸 녹이기', seats: [[-5.1, 6.38], [-5.1, 7.12]], y: 0.46, heading: W, distance: 3.2 });
  area.bench({ id: 'hotel-sunbed', label: '선베드에 기대기', seats: [[-6.55, -2.35], [-7.6, -2.35]], y: 0.38, heading: N, distance: 3.4 });
  area.bench({ id: 'hotel-stool', label: '바 의자에 앉기', seats: [[7.45, -4.95], [7.45, -3.65]], y: 0.72, heading: E, distance: 3 });

  // 매 프레임
  const sky = area.indoor;
  area.onUpdate((dt, time) => {
    even.value = 1 / Math.max(0.05, engine.renderer.toneMappingExposure);
    look();
    if (sky) sky.fill.lerp(wake, 1 - Math.exp(-3 * dt));
    for (const [thing, since] of popping) {
      const t = since + dt;
      popping.set(thing, t);
      const k = Math.max(0, Math.min(1, t / 0.45));
      thing.scale.setScalar(Math.max(0.001, 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2));
      if (k >= 1) popping.delete(thing);
    }
    // 종
    rang += dt;
    bell.position.y = 1.036 - (rang < 0.12 ? 0.012 : 0);
    bell.rotation.z = rang < 1.4 ? Math.sin(rang * 46) * 0.05 * (1 - rang / 1.4) : 0;
    // 물
    water.tint.value.lerp(tint, 1 - Math.exp(-2.2 * dt));
    if (citrus.visible) {
      fruits.forEach((fruit, i) => {
        fruit.position.y = 0.012 + Math.sin(time * 1.3 + i * 1.9) * 0.014;
        fruit.position.x += Math.sin(time * 0.31 + i * 2.2) * 0.0009;
        fruit.rotation.set(Math.sin(time * 0.9 + i) * 0.16, i * 1.3 + time * 0.08, Math.cos(time * 0.8 + i * 2) * 0.16);
      });
    }
    // 파티
    party.since += dt;
    const power = party.on ? 1 : 0;
    lights.power.value += (power - lights.power.value) * (1 - Math.exp(-2.5 * dt));
    lights.beams.forEach((beam, i) => beam.rotation.set(0.34 + Math.sin(time * 0.9 + i * 1.7) * 0.3, 0, Math.sin(time * 0.7 + i * 2.1) * 0.42));
    mirrorBall.rotation.y = time * (party.on ? 0.9 : 0.15);
    tower.glow(party.glow, time, dt);
    const beat = party.on ? Math.sin((party.since * Math.PI) / lounge.beat) : Math.sin(time * 1.1) * 0.25;
    djHead.position.y = pivot.y + beat * 0.012;
    djHead.rotation.set(0.12 + beat * 0.13, Math.sin(time * 0.6) * 0.25, 0);
    dj.rotation.y = party.on ? Math.sin(party.since * 2.3) * 0.08 : 0;
    if (party.left > 0) {
      const left = Math.max(0, Math.ceil(COUNT - party.since));
      if (left !== party.left) {
        party.left = left;
        if (left > 0) sound.tick(left < 4 ? 1.6 : 1.15);
        else {
          sound.applause();
          sound.sparkle();
          outside.fire.value = 1;
          paper.burst();
          area.stage.me.act('cheer');
          area.stage.companion?.avatar.act('cheer');
        }
      }
    }
    paint(time);
    // 객실의 밤과 아침
    outside.dawn.value += Math.sign(sleep.dawn - outside.dawn.value) * Math.min(Math.abs(sleep.dawn - outside.dawn.value), dt / (sleep.dawn ? 4.5 : 0.8));
    night.power.value += (sleep.stars - night.power.value) * (1 - Math.exp(-1.6 * dt));
    beams.power.value = outside.dawn.value ** 2;
    if (sky) {
      // 밤에도 창으로 아침 빛이 들어오게 한다.
      const { r, g, b } = air.uSkyLight.value;
      const want = Math.min(60, (1.5 * even.value) / Math.max(0.002, (r + g + b) * 0.7));
      sky.sky = 1 + (Math.max(1, want) - 1) * Math.round(outside.dawn.value * 4) * 0.25;
    }
  });
};

/** 세 층을 타고 흘러내리는 초콜릿 */
function createChocolate(even: { value: number }) {
  const flow = { value: 0 };
  const profile = [[0.02, 1.47], [0.062, 1.43], [0.08, 1.41], [0.084, 1.29], [0.09, 1.27], [0.115, 1.285], [0.131, 1.27], [0.136, 1.13], [0.142, 1.112], [0.166, 1.122], [0.187, 1.108], [0.193, 0.99], [0.2, 0.952]];
  const mesh = new Mesh(
    new LatheGeometry(profile.map(([x, y]) => new Vector2(x, y)), 30),
    new ShaderMaterial({
      side: DoubleSide,
      uniforms: { uTime: air.uTime, uNoise: air.uNoise, uFlow: flow, uEven: even },
      vertexShader: /* glsl */ `
varying vec2 vAt;
varying vec3 vN, vV;
void main() {
  vAt = uv;
  vec4 view = modelViewMatrix * vec4(position, 1.0);
  vN = normalMatrix * normal;
  vV = -view.xyz;
  gl_Position = projectionMatrix * view;
}`,
      fragmentShader: /* glsl */ `
uniform sampler2D uNoise;
uniform float uTime, uFlow, uEven;
varying vec2 vAt;
varying vec3 vN, vV;
void main() {
  float depth = 1.0 - vAt.y;
  float edge = texture2D(uNoise, vec2(vAt.x * 2.0, 0.3)).r * 0.1;
  if (vAt.y > uFlow * 1.2 - edge) discard;
  float a = texture2D(uNoise, vec2(vAt.x * 3.0, vAt.y * 0.32 - uTime * 0.16)).r;
  float b = texture2D(uNoise, vec2(vAt.x * 7.0, vAt.y * 0.5 - uTime * 0.23)).g;
  vec3 n = normalize(vN + vec3((a - 0.5) * 1.3, 0.0, (b - 0.5) * 0.9));
  vec3 v = normalize(vV);
  if (dot(n, v) < 0.0) n = -n;
  float face = max(dot(n, v), 0.0);
  float shine = pow(max(dot(n, normalize(v + vec3(0.3, 0.9, 0.25))), 0.0), 34.0);
  vec3 color = mix(vec3(0.045, 0.014, 0.006), vec3(0.21, 0.08, 0.034), face * (0.55 + 0.6 * a));
  gl_FragColor = vec4((color + vec3(1.0, 0.82, 0.62) * shine * 0.55 + vec3(0.18, 0.09, 0.05) * pow(1.0 - face, 3.0)) * uEven, 1.0);
  ${outputChunk}
}`,
    }),
  );
  // 켜면 위에서부터 차오른다.
  const shown = { value: 0 };
  (mesh.material as ShaderMaterial).uniforms.uFlow = shown;
  mesh.onBeforeRender = () => {
    shown.value += (flow.value - shown.value) * (flow.value > 0 ? 0.03 : 0.2);
  };
  return { mesh, flow };
}

/** 벽에서 풀로 떨어지는 얇은 물줄기 */
const createFall = (even: { value: number }): ShaderMaterial =>
  new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: DoubleSide,
    uniforms: { uTime: air.uTime, uNoise: air.uNoise, uEven: even },
    vertexShader: /* glsl */ `
varying vec2 vAt;
void main() {
  vAt = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position + vec3(0.0, 0.0, 0.16 * (1.0 - uv.y) * (1.0 - uv.y)), 1.0);
}`,
    fragmentShader: /* glsl */ `
uniform sampler2D uNoise;
uniform float uTime, uEven;
varying vec2 vAt;
void main() {
  float a = texture2D(uNoise, vec2(vAt.x * 1.4, vAt.y * 0.22 + uTime * 0.42)).r;
  float b = texture2D(uNoise, vec2(vAt.x * 3.7, vAt.y * 0.4 + uTime * 0.61)).g;
  float veil = smoothstep(0.3, 0.85, a * 0.6 + b * 0.55) * smoothstep(0.0, 0.06, vAt.x) * smoothstep(1.0, 0.94, vAt.x);
  gl_FragColor = vec4(vec3(0.8, 0.93, 0.96) * uEven * (0.45 + 0.6 * veil), 0.14 + 0.6 * veil);
  ${outputChunk}
}`,
  });

/** 불이 들어오는 춤 바닥과 천장에서 내려오는 색 빛줄기 */
function createLights(even: { value: number }) {
  const power = { value: 0 };
  const floor = new Mesh(
    new PlaneGeometry(4.3, 3.3).rotateX(-Math.PI / 2),
    new ShaderMaterial({
      uniforms: { uTime: air.uTime, uPower: power, uEven: even },
      vertexShader: /* glsl */ `
varying vec2 vAt;
void main() {
  vAt = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`,
      fragmentShader: /* glsl */ `
uniform float uTime, uPower, uEven;
varying vec2 vAt;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.99, 78.23))) * 43758.5453); }
void main() {
  vec2 g = vAt * vec2(8.0, 6.0);
  vec2 cell = floor(g);
  vec2 q = abs(fract(g) - 0.5);
  float tile = smoothstep(0.47, 0.42, max(q.x, q.y));
  float beat = floor(uTime / 0.54);
  float on = mix(hash(cell + beat), hash(cell + beat + 1.0), smoothstep(0.6, 1.0, fract(uTime / 0.54)));
  float wave = 0.5 + 0.5 * sin(length(cell - vec2(3.5, 2.5)) * 1.3 - uTime * 4.0);
  float hue = hash(cell + 9.0) * 0.35 + 0.72 + uTime * 0.02;
  vec3 tone = 0.55 + 0.45 * cos(6.2831 * (hue + vec3(0.0, 0.33, 0.67)));
  float level = mix(0.07, 0.12 + 0.95 * on * on + 0.35 * wave, uPower);
  vec3 color = tone * level * tile * (0.75 + 0.5 * (1.0 - max(q.x, q.y) * 2.0)) + vec3(0.01, 0.008, 0.02);
  // 거울 공에서 튄 빛 점
  vec2 spin = mat2(cos(uTime * 0.3), sin(uTime * 0.3), -sin(uTime * 0.3), cos(uTime * 0.3)) * (vAt * vec2(4.3, 3.3) - vec2(2.15, 1.65));
  vec2 dot_ = fract(spin * 1.7) - 0.5;
  color += vec3(1.0, 0.95, 0.85) * smoothstep(0.17, 0.09, length(dot_)) * 0.5 * uPower * step(0.45, hash(floor(spin * 1.7)));
  gl_FragColor = vec4(color * uEven, 1.0);
  ${outputChunk}
}`,
    }),
  );
  const beams = ['#ff5fb8', '#ffd166', '#54d8ff', '#a98bff'].map((color) => {
    const beam = new Mesh(
      new ConeGeometry(0.72, 4.3, 24, 1, true).translate(0, -2.15, 0),
      new ShaderMaterial({
        transparent: true,
        depthWrite: false,
        side: DoubleSide,
        blending: AdditiveBlending,
        uniforms: { uPower: power, uTone: { value: new Color(color) }, uEven: even },
        vertexShader: /* glsl */ `
varying float vDown, vEdge;
void main() {
  vDown = -position.y / 4.3;
  vec4 view = modelViewMatrix * vec4(position, 1.0);
  vEdge = abs(dot(normalize(normalMatrix * normal), normalize(-view.xyz)));
  gl_Position = projectionMatrix * view;
}`,
        fragmentShader: /* glsl */ `
uniform float uPower, uEven;
uniform vec3 uTone;
varying float vDown, vEdge;
void main() {
  float a = pow(vEdge, 1.6) * (1.0 - vDown) * (0.06 + 0.5 * uPower);
  gl_FragColor = vec4(uTone * a * 0.55 * uEven, 1.0);
  ${outputChunk}
}`,
      }),
    );
    beam.renderOrder = 14;
    return beam;
  });
  return { floor, beams, power };
}

/** 층층이 쌓은 유리잔 */
function createTower() {
  const spots: [number, number, number][] = [];
  [4, 3, 2, 1].forEach((side, level) => {
    for (let i = 0; i < side; i++) for (let j = 0; j < side; j++) spots.push([(i - (side - 1) / 2) * 0.105, level * 0.118, (j - (side - 1) / 2) * 0.105]);
  });
  const material = plain('#fff2d6', 0.06, 0, { emissive: '#ffbe62', emissiveIntensity: 0.06, transparent: true, opacity: 0.72 });
  const mesh = new InstancedMesh(new LatheGeometry([[0, 0], [0.026, 0], [0.004, 0.008], [0.004, 0.05], [0.03, 0.068], [0.05, 0.105], [0.046, 0.116], [0, 0.1]].map(([x, y]) => new Vector2(x, y)), 10), material, spots.length);
  spots.forEach(([x, y, z], i) => mesh.setMatrixAt(i, new Matrix4().makeTranslation(x, y, z)));
  mesh.renderOrder = 11;
  let level = 0;
  return {
    mesh,
    glow: (goal: number, time: number, dt: number) => {
      level += (goal - level) * (1 - Math.exp(-2 * dt));
      material.emissiveIntensity = 0.06 + level * (0.75 + 0.2 * Math.sin(time * 2.4));
    },
  };
}

/** 불을 끄면 천장에 흐르는 별 */
function createStars(even: { value: number }) {
  const power = { value: 0 };
  const mesh = new Mesh(
    new PlaneGeometry(6.4, 7.4).rotateX(Math.PI / 2),
    new ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: AdditiveBlending,
      uniforms: { uTime: air.uTime, uNoise: air.uNoise, uPower: power, uEven: even },
      vertexShader: /* glsl */ `
varying vec2 vAt;
void main() {
  vAt = position.xz;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`,
      fragmentShader: /* glsl */ `
uniform sampler2D uNoise;
uniform float uTime, uPower, uEven;
varying vec2 vAt;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void main() {
  float a = uTime * 0.025;
  vec2 p = mat2(cos(a), sin(a), -sin(a), cos(a)) * (vAt - vec2(-1.2, 3.1));
  vec3 color = vec3(0.0);
  for (int i = 0; i < 2; i++) {
    float size = i == 0 ? 3.4 : 6.1;
    vec2 g = p * size;
    float r = hash(floor(g) + float(i) * 17.0);
    vec2 c = fract(g) - 0.5 - 0.6 * (vec2(hash(floor(g) + 3.0), hash(floor(g) + 5.0)) - 0.5);
    color += mix(vec3(1.0, 0.86, 0.6), vec3(0.62, 0.8, 1.0), step(0.5, fract(r * 7.0))) * smoothstep(0.13, 0.02, length(c)) * step(0.45, r) * (0.65 + 0.35 * sin(uTime * (1.0 + r * 2.0) + r * 40.0)) * (i == 0 ? 1.6 : 0.8);
  }
  float cloud = texture2D(uNoise, p * 0.06 + 0.2).r;
  color += mix(vec3(0.1, 0.16, 0.42), vec3(0.36, 0.14, 0.4), texture2D(uNoise, p * 0.04).g) * smoothstep(0.35, 0.8, cloud) * 0.5;
  gl_FragColor = vec4(color * uPower * uEven, 1.0);
  ${outputChunk}
}`,
    }),
  );
  mesh.renderOrder = 13;
  return { mesh, power };
}

/** 아침에 창에서 들어와 바닥과 침대에 떨어지는 햇빛 */
function createSunbeam(even: { value: number }) {
  const power = { value: 0 };
  const mesh = new Mesh(
    new PlaneGeometry(4.6, 3.6).rotateX(-Math.PI / 2),
    new ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: AdditiveBlending,
      uniforms: { uPower: power, uEven: even },
      vertexShader: /* glsl */ `
varying vec2 vAt;
void main() {
  vAt = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`,
      fragmentShader: /* glsl */ `
uniform float uPower, uEven;
varying vec2 vAt;
void main() {
  vec2 q = vec2(vAt.x + (vAt.y - 0.5) * 0.22, vAt.y);
  float panes = 0.0;
  for (int i = 0; i < 3; i++) {
    float c = 0.2 + float(i) * 0.3;
    panes += smoothstep(0.135, 0.115, abs(q.x - c));
  }
  float a = panes * smoothstep(0.02, 0.12, q.y) * smoothstep(1.0, 0.7, q.y);
  gl_FragColor = vec4(vec3(1.0, 0.62, 0.32) * a * uPower * 0.5 * uEven, 1.0);
  ${outputChunk}
}`,
    }),
  );
  mesh.renderOrder = 13;
  return { mesh, power };
}
