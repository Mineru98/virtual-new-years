import { AdditiveBlending, BackSide, BufferAttribute, BufferGeometry, Color, CylinderGeometry, DoubleSide, Euler, Group, InstancedMesh, LatheGeometry, Matrix4, Mesh, MeshStandardMaterial, PlaneGeometry, Points, Quaternion, RingGeometry, Shape as Outline, ShaderMaterial, ShapeGeometry, Vector2, Vector3, type IUniform, type Object3D } from 'three';
import { games, heart } from '../../ui/games';
import { josa } from '../../ui/josa';
import { air, outputChunk, tune } from '../../world/air';
import { seeded, smoothstep } from '../../world/noise';
import type { Area } from '../area';
import { recolor } from '../decor';

const N = Math.PI;
const S = 0;
const W = -Math.PI / 2;

/** 터널의 가운데와 반지름, 둥근 부분이 시작하는 높이, 큰 수조의 앞면 */
const TX = -3;
const TR = 1.4;
const TY = 0.95;
const FRONT = -0.9;

/** 물결이 바닥과 수면에 만드는 그물 모양의 빛 */
const caustic = /* glsl */ `
uniform sampler2D uNoise;
uniform float uTime, uEven;
float net(vec2 at) {
  vec2 p = mod(at, 6.2832) - 250.0;
  vec2 i = p;
  float c = 1.0;
  for (int n = 0; n < 3; n++) {
    float t = uTime * 0.45 * (1.0 - 3.5 / float(n + 1));
    i = p + vec2(cos(t - i.x) + sin(t + i.y), sin(t - i.y) + cos(t + i.x));
    c += 1.0 / length(vec2(p.x * 0.006 / sin(i.x + t), p.y * 0.006 / cos(i.y + t)));
  }
  c = clamp(1.17 - pow(c / 3.0, 1.4), 0.0, 1.2);
  return min(c * c * c * c * c * c * 2.0, 1.6);
}`;

/** 압축한 모델을 실수 좌표로 풀어서, 흔들리는 셰이더와 여러 개를 그리는 데 쓴다. */
function solid(node: Object3D): BufferGeometry {
  node.updateWorldMatrix(true, true);
  let found: Mesh | null = null;
  node.traverse((child) => {
    if (child instanceof Mesh) found = child;
  });
  const mesh = found as Mesh | null;
  if (!mesh) return new BufferGeometry();
  const source = mesh.geometry as BufferGeometry;
  const geometry = new BufferGeometry();
  for (const name of ['position', 'normal', 'color', '_surf']) {
    const from = source.getAttribute(name);
    if (!from) continue;
    const size = name === 'normal' ? 3 : from.itemSize;
    const values = new Float32Array(from.count * size);
    for (let i = 0; i < from.count; i++) for (let k = 0; k < size; k++) values[i * size + k] = from.getComponent(i, k);
    geometry.setAttribute(name, new BufferAttribute(values, size));
  }
  geometry.setIndex(source.index);
  geometry.applyMatrix4(mesh.matrixWorld);
  return geometry;
}

/** 물고기 한 마리. 머리가 +z이고 길이는 1이다. */
function fishShape(): BufferGeometry {
  const rings: [number, number, number][] = [[0.5, 0.015, 0.02], [0.36, 0.075, 0.13], [0.12, 0.11, 0.2], [-0.14, 0.08, 0.15], [-0.32, 0.022, 0.05]];
  const at: number[] = [];
  const shade: number[] = [];
  const point = (ring: number, k: number) => {
    const [z, w, h] = rings[ring];
    const a = (k / 6) * Math.PI * 2;
    return [Math.cos(a) * w, Math.sin(a) * h, z];
  };
  const push = (a: number[], b: number[], c: number[], tone: (p: number[]) => number) => {
    for (const p of [a, b, c]) {
      at.push(...p);
      const t = tone(p);
      shade.push(t, t, t, 1);
    }
  };
  const skin = (p: number[]) => (p[1] < -0.04 ? 1.25 : p[2] > 0.3 && p[2] < 0.4 ? 0.7 : 1);
  for (let j = 0; j < rings.length - 1; j++) for (let k = 0; k < 6; k++) {
    const quad = [point(j, k), point(j + 1, k), point(j + 1, k + 1), point(j, k + 1)];
    push(quad[0], quad[1], quad[2], skin);
    push(quad[0], quad[2], quad[3], skin);
  }
  const fin = (a: number[], b: number[], c: number[]) => {
    push(a, b, c, () => 0.82);
    push(a, c, b, () => 0.82);
  };
  fin([0, 0, -0.28], [0, 0.17, -0.52], [0, 0.02, -0.43]);
  fin([0, 0, -0.28], [0, -0.17, -0.52], [0, -0.02, -0.43]);
  fin([0, 0.17, 0.16], [0, 0.29, -0.1], [0, 0.12, -0.16]);
  fin([0, -0.14, 0.02], [0, -0.24, -0.14], [0, -0.1, -0.16]);
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(new Float32Array(at), 3));
  geometry.setAttribute('color', new BufferAttribute(new Float32Array(shade), 4));
  geometry.computeVertexNormals();
  return geometry;
}

/** 물속에서 움직이는 동물의 재질. motion은 정점을 흔드는 셰이더이다. */
const swimmer = (uniforms: Record<string, IUniform>, motion: string, haze = 0.075): ShaderMaterial =>
  new ShaderMaterial({
    uniforms,
    vertexShader: /* glsl */ `
attribute vec4 color;
uniform float uTime, uWarm;
varying vec3 vTint, vWay, vAt;
void main() {
  vec3 p = position;
  vTint = color.rgb;
  float id = 0.0;
  mat4 place = modelMatrix;
#ifdef USE_INSTANCING
  place = modelMatrix * instanceMatrix;
  id = float(gl_InstanceID);
#endif
#ifdef USE_INSTANCING_COLOR
  vTint *= instanceColor;
#endif
  ${motion}
  vWay = normalize(mat3(place) * normal);
  vec4 world = place * vec4(p, 1.0);
  vAt = world.xyz;
  gl_Position = projectionMatrix * viewMatrix * world;
}`,
    fragmentShader: /* glsl */ `
${caustic}
uniform float uLit;
varying vec3 vTint, vWay, vAt;
void main() {
  vec3 n = normalize(vWay);
  vec3 light = mix(vec3(0.30, 0.50, 0.66), vec3(0.80, 1.02, 1.08), n.y * 0.5 + 0.5) + vec3(0.5, 0.8, 0.9) * net(vAt.xz * 2.2) * max(n.y, 0.0);
  vec3 color = vTint * light;
  float far = 1.0 - exp(-length(vAt - cameraPosition) * ${haze.toFixed(3)});
  color = mix(color, vec3(0.03, 0.26, 0.46), far * 0.8);
  gl_FragColor = vec4(color * uEven * uLit, 1.0);
  ${outputChunk}
}`,
  });

interface Lion {
  root: Group;
  body: Group;
  head: Group;
  arms: [Group, Group];
  home: Vector3;
}

/** 달빛 수족관: 바닷속 터널, 한복 바다사자, 펭귄, 해파리 기둥, 불가사리 물가 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-aquarium');
  const part = (name: string) => nodes.get(name) as Object3D;
  const { sound, world } = area.stage;
  const { indoor } = world.materials;
  const { choose, timing, pairs, write, quiz, trace, mix, rhythm } = games(sound);
  area.group.add(part('aquarium'));
  area.indoor?.fill.set('#cfe2ff');

  area.arrive = [1.9, 3.1, N];
  area.walk = [[-4.45, 7.8, -0.5, 5.8], [-7.8, -4.4, -0.55, 0.2], [TX - 1.12, TX + 1.12, -5.7, -0.4], [1.9, 7.8, -2, 0]];
  area.cage = [[-7.9, 7.9, -0.3, 5.9, 4.2], [2.7, 7.9, -5.4, 0.2, 4.2], [-7.2, 0.7, -5.2, -0.9, 3.9]];
  area.box(-0.45, 2.15, 1.75, 0.92);
  area.box(4.8, -1.2, 0.8, 0.25);
  area.box(4.8, -0.05, 1.8, 0.25);
  area.box(-0.55, 5.75, 1.2, 0.32);
  area.box(-2.85, 4.95, 1.1, 0.3);
  for (const [x, z] of [[4.35, 5.25], [5.75, 5.35], [7.1, 4.95], [7.3, 3.45], [7.1, 1.95]]) area.post(x, z, 0.68);
  for (const x of [TX - TR - 0.42, TX + TR + 0.42]) area.box(x, FRONT, 0.3, 0.3);

  // 함께 쓰는 값. uEven은 시각이 달라져도 방 안의 밝기를 같게 한다.
  const uEven = { value: 1 };
  const uLit = { value: 1 };
  const uMoon = { value: 0 };
  const water = { uTime: air.uTime, uNoise: air.uNoise, uEven, uLit, uMoon };
  const { mood } = world.daylight;
  let lit = 1;
  let moon = 0;
  area.onUpdate((dt) => {
    uEven.value = 1 / mood.exposure;
    uLit.value += (lit - uLit.value) * Math.min(1, dt * 1.6);
    uMoon.value += (moon - uMoon.value) * Math.min(1, dt * 1.2);
  });

  // ───── 큰 수조의 물빛 ─────
  const back = new BufferGeometry();
  {
    // 세 벽을 한 번에 그린다. uv에는 가로 거리와 높이(m)를 담는다.
    const at: number[] = [];
    const uv: number[] = [];
    const wall = (x0: number, z0: number, x1: number, z1: number, from: number) => {
      const long = Math.hypot(x1 - x0, z1 - z0);
      for (const [t, y] of [[0, 0.3], [1, 0.3], [1, 4.4], [0, 0.3], [1, 4.4], [0, 4.4]]) {
        at.push(x0 + (x1 - x0) * t, y, z0 + (z1 - z0) * t);
        uv.push(from + long * t, y);
      }
    };
    wall(-7.96, FRONT, -7.96, -5.96, 0);
    wall(-7.96, -5.96, 1.36, -5.96, 5.06);
    wall(1.36, -5.96, 1.36, FRONT, 14.4);
    back.setAttribute('position', new BufferAttribute(new Float32Array(at), 3));
    back.setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2));
  }
  area.group.add(
    new Mesh(
      back,
      new ShaderMaterial({
        uniforms: water,
        vertexShader: 'varying vec2 vAt; void main() { vAt = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
        fragmentShader: /* glsl */ `
${caustic}
uniform float uLit, uMoon;
varying vec2 vAt;
void main() {
  float h = clamp(vAt.y / 4.4, 0.0, 1.0);
  vec3 color = mix(vec3(0.004, 0.045, 0.13), vec3(0.015, 0.20, 0.42), smoothstep(0.0, 0.62, h));
  color = mix(color, vec3(0.12, 0.58, 0.82), smoothstep(0.55, 1.0, h));
  // 위에서 비스듬히 내려오는 빛줄기
  float slant = vAt.x + (4.4 - vAt.y) * 0.34;
  float shaft = texture2D(uNoise, vec2(slant * 0.075 + uTime * 0.0035, uTime * 0.012)).r * texture2D(uNoise, vec2(slant * 0.19 - uTime * 0.005, 0.4)).r;
  color += vec3(0.16, 0.55, 0.70) * smoothstep(0.24, 0.62, shaft) * smoothstep(0.05, 0.95, h) * (0.75 + uMoon);
  // 멀리 보이는 바위 언덕과 물풀
  float hill = 0.55 + 1.5 * texture2D(uNoise, vec2(vAt.x * 0.035, 0.13)).r;
  float near = 0.25 + 1.25 * texture2D(uNoise, vec2(vAt.x * 0.06 + 0.4, 0.61)).r;
  color = mix(color, vec3(0.010, 0.115, 0.24), 0.75 * smoothstep(0.10, -0.10, vAt.y - hill - 0.25));
  color = mix(color, vec3(0.004, 0.055, 0.13), 0.85 * smoothstep(0.06, -0.06, vAt.y - near - 0.1));
  gl_FragColor = vec4(color * uEven * uLit * 1.25, 1.0);
  ${outputChunk}
}`,
      }),
    ),
  );

  // 아래에서 올려다본 수면과 달
  const surface = new Mesh(
    new PlaneGeometry(9.4, 5.1).rotateX(Math.PI / 2),
    new ShaderMaterial({
      uniforms: water,
      vertexShader: 'varying vec2 vAt; void main() { vAt = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: /* glsl */ `
${caustic}
uniform float uLit, uMoon;
varying vec2 vAt;
void main() {
  vec2 sway = vec2(texture2D(uNoise, vAt * 0.09 + uTime * 0.012).r, texture2D(uNoise, vAt * 0.09 - uTime * 0.01).b) - 0.5;
  float light = net(vAt * 1.5 + sway);
  vec3 color = vec3(0.025, 0.26, 0.47) + vec3(0.40, 0.80, 0.90) * light;
  // 물결에 일렁이는 달
  float d = length(vAt - vec2(0.3, -0.35) + sway * 0.55);
  color += vec3(1.0, 0.95, 0.76) * (smoothstep(0.66, 0.54, d) * 1.3 + 0.35 * exp(-d * 1.5)) * (0.45 + 1.3 * uMoon);
  gl_FragColor = vec4(color * uEven * max(uLit, uMoon * 0.8), 1.0);
  ${outputChunk}
}`,
    }),
  );
  surface.position.set(-3.3, 4.32, -3.45);
  area.group.add(surface);

  // 바닥에 어른거리는 물결 빛. 수조에서 멀수록 옅다.
  const shimmer = new Mesh(
    new PlaneGeometry(15.9, 11.8).rotateX(-Math.PI / 2),
    new ShaderMaterial({
      uniforms: water,
      transparent: true,
      depthWrite: false,
      blending: AdditiveBlending,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      polygonOffsetUnits: -4,
      vertexShader: 'varying vec2 vAt; void main() { vAt = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: /* glsl */ `
${caustic}
uniform float uLit;
varying vec2 vAt;
void main() {
  float near = exp(-max(vAt.y + 0.9, 0.0) * 0.30) * smoothstep(4.6, 1.6, vAt.x);
  float light = net(vAt * 1.9) * near;
  if (light < 0.004) discard;
  gl_FragColor = vec4(vec3(0.16, 0.52, 0.66) * light * uEven * uLit, 1.0);
  ${outputChunk}
}`,
    }),
  );
  shimmer.position.y = 0.012;
  shimmer.renderOrder = 3;
  area.group.add(shimmer);

  // ───── 유리: 수조의 앞면과 둥근 터널 ─────
  const glass = new ShaderMaterial({
    uniforms: water,
    transparent: true,
    depthWrite: false,
    side: DoubleSide,
    blending: AdditiveBlending,
    vertexShader: /* glsl */ `
varying vec3 vWay, vAt;
void main() {
  vec4 world = modelMatrix * vec4(position, 1.0);
  vAt = world.xyz;
  vWay = normalize(mat3(modelMatrix) * normal);
  gl_Position = projectionMatrix * viewMatrix * world;
}`,
    fragmentShader: /* glsl */ `
uniform float uEven, uLit;
varying vec3 vWay, vAt;
void main() {
  float edge = 1.0 - abs(dot(normalize(vWay), normalize(cameraPosition - vAt)));
  float streak = smoothstep(0.86, 1.0, sin((vAt.x + vAt.y * 0.8 + vAt.z * 0.3) * 1.4)) * 0.035;
  gl_FragColor = vec4(vec3(0.35, 0.72, 0.88) * (0.012 + 0.42 * pow(edge, 3.5) + streak) * uEven * (0.4 + 0.6 * uLit), 1.0);
  ${outputChunk}
}`,
  });
  const pane = new Outline([new Vector2(-8, 0.5), new Vector2(TX - TR, 0.5), new Vector2(TX - TR, TY)]);
  pane.absarc(TX, TY, TR, Math.PI, 0, true);
  for (const [x, y] of [[TX + TR, 0.5], [1.4, 0.5], [1.4, 3.95], [-8, 3.95]]) pane.lineTo(x, y);
  const window_ = new Mesh(new ShapeGeometry(pane, 12), glass);
  window_.position.z = FRONT;
  const arch: Vector2[] = [new Vector2(-TR, 0.45), new Vector2(-TR, TY), ...Array.from({ length: 15 }, (_, i) => new Vector2(-TR * Math.cos(((i + 1) * Math.PI) / 16), TY + TR * Math.sin(((i + 1) * Math.PI) / 16))), new Vector2(TR, TY), new Vector2(TR, 0.45)];
  const vault = new BufferGeometry();
  {
    const at: number[] = [];
    const way: number[] = [];
    for (let i = 0; i < arch.length - 1; i++) for (const [k, z] of [[i, FRONT], [i + 1, FRONT], [i + 1, -6], [i, FRONT], [i + 1, -6], [i, -6]]) {
      const { x, y } = arch[k];
      at.push(TX + x, y, z);
      const n = new Vector2(x, Math.max(0, y - TY)).normalize();
      way.push(n.x, n.y, 0);
    }
    vault.setAttribute('position', new BufferAttribute(new Float32Array(at), 3));
    vault.setAttribute('normal', new BufferAttribute(new Float32Array(way), 3));
  }
  const tunnel = new Mesh(vault, glass);
  window_.renderOrder = tunnel.renderOrder = 14;
  area.group.add(window_, tunnel);

  // 물풀: 바닥에서 흔들리는 띠
  {
    const random = seeded(8);
    const at: number[] = [];
    const color: number[] = [];
    const tint = new Color();
    for (let k = 0; k < 46; k++) {
      const left = k % 2 === 0;
      const x = left ? -7.6 + random() * 2.7 : -1.25 + random() * 2.4;
      const z = -5.6 + random() * 4.2;
      const tall = 0.8 + random() * 1.6;
      const wide = 0.05 + random() * 0.04;
      const turn = random() * 3;
      tint.set(['#3f8f62', '#5aa86a', '#2f7a63', '#86a94e'][k % 4]);
      for (let j = 0; j < 5; j++) {
        const [a, b] = [j / 5, (j + 1) / 5];
        const edge = (t: number, side: number) => [x + Math.cos(turn) * wide * side * (1 - t * 0.8), 0.42 + t * tall, z + Math.sin(turn) * wide * side * (1 - t * 0.8)];
        for (const p of [edge(a, -1), edge(a, 1), edge(b, 1), edge(a, -1), edge(b, 1), edge(b, -1)]) {
          at.push(...p);
          color.push(tint.r, tint.g, tint.b, 1);
        }
      }
    }
    const weed = new BufferGeometry();
    weed.setAttribute('position', new BufferAttribute(new Float32Array(at), 3));
    weed.setAttribute('color', new BufferAttribute(new Float32Array(color), 4));
    weed.setAttribute('normal', new BufferAttribute(new Float32Array(at.length).map((_, i) => (i % 3 === 1 ? 1 : 0)), 3));
    const material = swimmer(water, 'float lift = max(p.y - 0.42, 0.0); p.x += lift * lift * 0.16 * sin(uTime * 0.8 + p.x * 3.0 + p.z * 2.0 - lift); p.z += lift * lift * 0.10 * sin(uTime * 0.6 + p.x * 2.0); vTint *= 0.55 + 0.35 * lift;', 0.05);
    material.side = DoubleSide;
    area.group.add(new Mesh(weed, material));
  }

  // ───── 물고기 떼 ─────
  const SCHOOL = 66;
  const COUNT = 104;
  const uWarm = { value: 0 };
  const fish = new InstancedMesh(fishShape(), swimmer({ ...water, uWarm }, `p.x += sin(uTime * 8.0 + id * 1.7 + p.z * 6.0) * 0.07 * (0.55 - p.z);\n  if (id < ${SCHOOL}.0) vTint = mix(vTint, vec3(1.5, 0.42, 0.30), uWarm);`), COUNT);
  fish.frustumCulled = false;
  const outline = Array.from({ length: SCHOOL }, (_, i) => heart(i / SCHOOL));
  /** 떼가 하트를 이루는 정도와 그 자리 */
  const form = { now: 0, goal: 0 };
  {
    const random = seeded(2027);
    const colors = ['#cfe6f4', '#a9d3ee', '#e8f4fa'];
    const small = Array.from({ length: COUNT }, (_, i) => ({ a: random(), b: random(), c: random(), size: i < SCHOOL ? 0.2 + random() * 0.06 : i < SCHOOL + 26 ? 0.26 + random() * 0.12 : 0.17 + random() * 0.03 }));
    const tint = new Color();
    small.forEach((_, i) => fish.setColorAt(i, tint.set(i < SCHOOL ? colors[i % 3] : i < SCHOOL + 26 ? ['#ffd23f', '#5b8ff0', '#ffd23f', '#ff9f6b', '#c58bf0'][i % 5] : '#ff8a3c')));
    const place = (i: number, t: number, out: Vector3): Vector3 => {
      const { a, b, c } = small[i];
      if (i < SCHOOL) {
        const s = t * 0.24 - a * 0.34;
        return out.set(-3.2 + 3.35 * Math.cos(s) + (b - 0.5) * 0.7, 3.05 + 0.32 * Math.sin(s * 1.7) + (c - 0.5) * 0.85 + 0.05 * Math.sin(t * 2 + a * 40), -3.45 + 1.45 * Math.sin(s * 2) * (0.75 + 0.25 * b) + (a - 0.5) * 0.35);
      }
      const left = i % 2 === 0;
      const reef = i >= SCHOOL + 26;
      const s = (t * (0.16 + b * 0.14) + a * 6.28) * (c > 0.5 ? 1 : -1);
      const r = reef ? 0.35 + 0.3 * b : 0.55 + 0.45 * b;
      return out.set((left ? -6.2 : -0.12) + r * (left ? 1.25 : 0.95) * Math.cos(s), (reef ? 0.95 : 1.3) + c * (reef ? 0.4 : 1.7) + 0.1 * Math.sin(t * 0.7 + a * 20), -3.4 + r * 1.95 * Math.sin(s));
    };
    const at = new Vector3();
    const next = new Vector3();
    const way = new Vector3();
    const turn = new Quaternion();
    const euler = new Euler(0, 0, 0, 'YXZ');
    const size = new Vector3();
    const matrix = new Matrix4();
    const mark = new Vector3();
    area.onUpdate((dt, time) => {
      form.now += Math.max(-dt * 0.45, Math.min(dt * 0.45, form.goal - form.now));
      const pull = smoothstep(0, 1, form.now);
      uWarm.value = pull;
      for (let i = 0; i < COUNT; i++) {
        place(i, time, at);
        place(i, time + 0.12, next);
        way.subVectors(next, at);
        let yaw = Math.atan2(way.x, way.z);
        let pitch = -Math.atan2(way.y, Math.hypot(way.x, way.z)) * 0.7;
        if (i < SCHOOL && pull > 0) {
          const [hx, hy] = outline[(i + Math.floor(time * 1.2)) % SCHOOL];
          const [nx, ny] = outline[(i + 1 + Math.floor(time * 1.2)) % SCHOOL];
          const f = (time * 1.2) % 1;
          const grow = 1 + 0.05 * Math.sin(time * 2.4);
          mark.set(TX + (hx + (nx - hx) * f - 0.5) * 1.75 * grow, 3.38 - (hy + (ny - hy) * f - 0.5) * 1.5 * grow, -4.7 + 0.05 * Math.sin(i * 2.1 + time));
          at.lerp(mark, pull);
          // 모두 하트를 따라 헤엄치듯 비스듬히 선다.
          yaw += (Math.PI / 2 * Math.sign(nx - hx || 1) - yaw) * pull;
          pitch += (Math.max(-0.9, Math.min(0.9, (ny - hy) * 26)) - pitch) * pull;
        }
        matrix.compose(at, turn.setFromEuler(euler.set(pitch, yaw, 0)), size.setScalar(small[i].size));
        fish.setMatrixAt(i, matrix);
      }
      fish.instanceMatrix.needsUpdate = true;
    });
  }
  area.group.add(fish);

  // ───── 가오리와 거북 ─────
  const rays = new InstancedMesh(solid(part('ray')), swimmer(water, 'float wing = abs(p.x); p.y += 0.30 * sin(uTime * 2.1 + id * 2.3 - wing * 1.5) * pow(wing, 1.7); p.x *= 1.0 - 0.05 * wing;', 0.05), 2);
  rays.frustumCulled = false;
  const turtle = new Mesh(solid(part('turtle')), swimmer(water, 'float oar = max(abs(p.x) - 0.26, 0.0); float beat = sin(uTime * 1.8 + (p.z > 0.0 ? 0.0 : 1.6)); p.y += oar * 0.75 * beat; p.z += oar * 0.35 * cos(uTime * 1.8);', 0.05));
  turtle.frustumCulled = false;
  area.group.add(rays, turtle);
  /** 손님이 터널 위로 다가오는 정도 */
  const visit = { ray: 0, rayGoal: 0, turtle: 0, turtleGoal: 0 };
  {
    const at = new Vector3();
    const next = new Vector3();
    const turn = new Quaternion();
    const hello = new Quaternion();
    const euler = new Euler(0, 0, 0, 'YXZ');
    const size = new Vector3();
    const matrix = new Matrix4();
    const path = (k: number, t: number, out: Vector3) => out.set(-3.2 + 3.1 * Math.cos(t * 0.21 + k * 3.1), 3.2 + 0.22 * Math.sin(t * 0.33 + k), -3.4 + 1.15 * Math.sin(t * 0.42 + k * 1.3));
    const ease = (now: number, goal: number, dt: number) => now + Math.max(-dt * 0.4, Math.min(dt * 0.4, goal - now));
    area.onUpdate((dt, time) => {
      visit.ray = ease(visit.ray, visit.rayGoal, dt);
      visit.turtle = ease(visit.turtle, visit.turtleGoal, dt);
      for (let k = 0; k < 2; k++) {
        path(k, time, at);
        path(k, time + 0.2, next).sub(at);
        turn.setFromEuler(euler.set(-Math.atan2(next.y, Math.hypot(next.x, next.z)), Math.atan2(next.x, next.z), 0.12 * Math.sin(time * 0.5 + k)));
        if (k === 0 && visit.ray > 0) {
          // 유리에 배를 대고 웃는 얼굴을 보여 준다.
          const pull = smoothstep(0, 1, visit.ray);
          at.lerp(next.set(TX + 0.18 * Math.sin(time * 0.9), 3.0 + 0.08 * Math.sin(time * 1.3), -4.3), pull);
          turn.slerp(hello.setFromEuler(euler.set(-1.18, 0.12 * Math.sin(time * 0.7), 0)), pull);
        }
        matrix.compose(at, turn, size.setScalar(k === 0 ? 0.92 : 0.7));
        rays.setMatrixAt(k, matrix);
      }
      rays.instanceMatrix.needsUpdate = true;
      const s = time * 0.13;
      at.set(-6.2 + 0.95 * Math.cos(s), 2.15 + 0.5 * Math.sin(s * 1.3), -3.4 + 1.6 * Math.sin(s));
      next.set(-0.95 * Math.sin(s), 0.65 * Math.cos(s * 1.3), 1.6 * Math.cos(s));
      turn.setFromEuler(euler.set(-Math.atan2(next.y, Math.hypot(next.x, next.z)), Math.atan2(next.x, next.z), 0));
      if (visit.turtle > 0) {
        const pull = smoothstep(0, 1, visit.turtle);
        at.lerp(next.set(TX + 0.15 * Math.sin(time * 0.8), 2.95 + 0.07 * Math.sin(time * 1.1), -3.95), pull);
        turn.slerp(hello.setFromEuler(euler.set(0.05 + 0.08 * Math.sin(time), 0.1 * Math.sin(time * 0.6), 0.1 * Math.sin(time * 0.8))), pull);
      }
      turtle.position.copy(at);
      turtle.quaternion.copy(turn);
    });
  }

  // 공기 방울. 소원을 빌면 한꺼번에 올라간다.
  const wishAt = { value: -100 };
  {
    const random = seeded(55);
    const count = 150;
    const at = new Float32Array(count * 3);
    const kind = new Float32Array(count);
    for (let i = 0; i < count; i++) {
      const wish = i >= 60;
      const [x, z] = wish ? [TX + (random() < 0.5 ? -1 : 1) * (1.55 + random() * 0.5), -5.3 + random() * 3] : [[-6.9, -4.1], [-5.1, -2.6], [0.6, -4.7], [-0.7, -2.9]][i % 4].map((v) => v + (random() - 0.5) * 0.25);
      area.at(x, random(), z).toArray(at, i * 3);
      kind[i] = wish ? 1 : 0;
    }
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', new BufferAttribute(at, 3));
    geometry.setAttribute('kind', new BufferAttribute(kind, 1));
    const material = new ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: AdditiveBlending,
      uniforms: { ...water, uWish: wishAt, uScale: { value: 1 } },
      vertexShader: /* glsl */ `
attribute float kind;
uniform float uTime, uScale, uWish;
varying float vOn;
void main() {
  float s = position.y;
  float age = uTime - uWish - s * 2.2;
  float rise = kind > 0.5 ? clamp(age / 4.2, 0.0, 1.0) : fract(uTime * (0.10 + 0.05 * s) + s * 7.0);
  vOn = (kind > 0.5 ? step(0.0, age) * step(age, 4.2) : 1.0) * smoothstep(0.0, 0.06, rise) * smoothstep(1.0, 0.92, rise);
  vec3 p = vec3(position.x + 0.07 * sin(uTime * 2.0 + s * 40.0), 0.5 + rise * 3.75, position.z + 0.06 * cos(uTime * 1.7 + s * 30.0));
  vec4 view = viewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * view;
  gl_PointSize = clamp((0.035 + 0.055 * fract(s * 13.0)) * (kind > 0.5 ? 1.7 : 1.0) * uScale / max(-view.z, 0.4), 1.5, 46.0);
}`,
      fragmentShader: /* glsl */ `
uniform float uEven;
varying float vOn;
void main() {
  vec2 p = gl_PointCoord * 2.0 - 1.0;
  float d = length(p);
  float light = smoothstep(1.0, 0.86, d) * smoothstep(0.45, 0.95, d) * 0.5 + smoothstep(0.34, 0.0, length(p - vec2(-0.35, -0.38)));
  if (light * vOn < 0.01) discard;
  gl_FragColor = vec4(vec3(0.65, 0.95, 1.0) * light * vOn * uEven, 1.0);
  ${outputChunk}
}`,
    });
    const points = new Points(geometry, material);
    points.frustumCulled = false;
    points.renderOrder = 13;
    points.onBeforeRender = () => {
      material.uniforms.uScale.value = world.scale();
    };
    area.effects.add(points);
  }

  // ───── 터널 ─────
  const calm = () => {
    form.goal = visit.rayGoal = visit.turtleGoal = moon = 0;
    lit = 1;
    area.dim(1);
  };
  const upward = { eye: [TX + 0.1, 0.98, -0.85], look: [TX, 1.78, -3.6] } as const;
  area.lamp(TX, 2.1, -2.2, { color: '#a9dcff', power: 3.2, reach: 4.5 });
  area.doing({
    id: 'aquarium/tunnel',
    label: '바닷속 터널에 서기',
    at: [TX, 0, -2.6],
    reach: 2,
    places: [
      { at: [TX - 0.36, 0, -3.5], heading: S + 0.12 },
      { at: [TX + 0.36, 0, -3.5], heading: S - 0.12 },
    ],
    view: upward,
    line: '머리 위로 바다가 지나가요. 가만히 기다려 볼까요?',
    steps: [
      { label: '가오리 부르기', line: '가오리가 배를 보이며 웃어요. 웃는 건 우리뿐이 아니네요.', clip: 'wave', sound: 'whoosh', wait: 4, run: () => (visit.rayGoal = 1) },
      {
        label: '거북이 내는 바다 문제 풀기',
        game: quiz({
          title: '거북의 바다 문제',
          questions: [
            { text: '가오리의 웃는 얼굴에서 눈처럼 보이는 것은?', options: ['콧구멍', '진짜 눈', '점무늬'] },
            { text: '아빠가 배에 새끼를 품어 키우는 바다 친구는?', options: ['복어', '해마', '문어'] },
            { text: '펭귄이 마음에 드는 상대에게 건네는 선물은?', options: ['얼음 조각', '물고기', '조약돌'] },
          ],
        }),
        line: (result) => {
          const right = ['콧구멍', '해마', '조약돌'].filter((answer) => result.includes(answer)).length;
          return right === 3 ? '세 문제를 다 맞혔어요. 거북이 지느러미로 손뼉을 쳐요.' : right > 0 ? `${right}개 맞혔어요. 거북이 고개를 끄덕여요.` : '정답은 콧구멍, 해마, 조약돌이에요.';
        },
        wait: 3.4,
        run: () => {
          visit.rayGoal = 0;
          visit.turtleGoal = 1;
        },
      },
      {
        label: '손끝으로 물고기 떼 모으기',
        game: trace('물고기 떼 모으기', '유리에 손가락으로 하트를 그려요.', '모으기', heart, '#5fb4dc'),
        line: '물고기 떼가 하트를 그리며 돌아요.',
        sound: 'sparkle',
        hearts: true,
        wait: 4.5,
        run: () => {
          visit.turtleGoal = 0;
          form.goal = 1;
        },
      },
      {
        label: '달빛에 소원 빌기',
        game: write('달빛에 비는 소원', '방울에 담기'),
        line: (result) => `‘${result}’, 방울에 담아 올려 보냈어요.`,
        sound: 'ornament',
        wait: 4,
        run: () => {
          area.dim(0.4);
          lit = 0.55;
          moon = 1;
          wishAt.value = air.uTime.value;
        },
      },
      { label: '손잡고 올려다보기', line: '방울이 달까지 올라갔어요. 올해도 이렇게 나란히 있어요.', clip: 'heart-left', hearts: true, view: { eye: [TX + 0.75, 1.25, -1.5], look: [TX, 1.35, -3.6] } },
    ],
    finish: '바닷속에서 맞는 새해도 참 좋아요.',
    reset: calm,
  });

  // ───── 바다사자 ─────
  const pool = (width: number, depth: number, color: string, opacity: number, shape: BufferGeometry = new PlaneGeometry(width, depth).rotateX(-Math.PI / 2)): Mesh => {
    const mesh = new Mesh(
      shape,
      tune(
        new MeshStandardMaterial({ color, roughness: 0.08, transparent: true, opacity, envMapIntensity: 1.1 }),
        (shader) => {
          shader.uniforms.uEven = uEven;
          shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vPool;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  vPool = position.xz;');
          shader.fragmentShader = shader.fragmentShader
            .replace('#include <common>', `#include <common>\nvarying vec2 vPool;${caustic}`)
            .replace(
              '#include <normal_fragment_maps>',
              `vec2 ripple = texture2D(uNoise, vPool * 0.35 + uTime * vec2(0.02, 0.013)).rg + texture2D(uNoise, vPool * 0.8 - uTime * vec2(0.03, 0.02)).gr - 1.0;
  normal = normalize(normal + vec3(ripple * 0.2, 0.0));`,
            )
            .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += vec3(0.30, 0.52, 0.54) * net(vPool * 2.6) * uEven;');
        },
        'aquarium-pool',
      ),
    );
    mesh.renderOrder = 9;
    return mesh;
  };
  area.put(pool(6.4, 2.3, '#58bfd2', 0.62), 4.8, 0.27, -3.5);
  // 물에 퍼지는 동그라미
  const rings = Array.from({ length: 3 }, () => {
    const mesh = new Mesh(new RingGeometry(0.94, 1, 32).rotateX(-Math.PI / 2), new ShaderMaterial({ transparent: true, depthWrite: false, blending: AdditiveBlending, uniforms: { uEven, uOn: { value: 0 } }, vertexShader: 'void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: `uniform float uOn, uEven; void main() { gl_FragColor = vec4(vec3(0.6, 0.9, 0.95) * uOn * uEven, 1.0); ${outputChunk} }` }));
    mesh.renderOrder = 10;
    mesh.visible = false;
    area.group.add(mesh);
    return { mesh, age: 9, size: 1 };
  });
  let ring = 0;
  const splash = (x: number, y: number, z: number, size: number) => {
    const one = rings[ring++ % rings.length];
    one.mesh.position.set(x, y, z);
    one.age = 0;
    one.size = size;
  };
  area.onUpdate((dt) => {
    for (const one of rings) {
      one.age += dt;
      one.mesh.visible = one.age < 1.3;
      if (!one.mesh.visible) continue;
      one.mesh.scale.setScalar(one.size * (0.15 + 0.85 * Math.sqrt(one.age / 1.3)));
      (one.mesh.material as ShaderMaterial).uniforms.uOn.value = 0.3 * (1 - one.age / 1.3);
    }
  });

  const makeLion = (x: number, tint: string, hat: string): Lion => {
    const root = new Group();
    const body = new Group();
    const head = new Group();
    head.position.set(0, 1.04, 0.12);
    head.add(part('lion-head').clone(), part(hat).clone());
    const arms = [1, -1].map((side) => {
      const arm = new Group();
      arm.position.set(side * 0.2, 0.72, 0.04);
      arm.scale.x = side;
      arm.add(part('lion-flipper').clone());
      return arm;
    }) as [Group, Group];
    body.add(part('lion').clone(), recolor(part('lion-robe'), tint), head, ...arms);
    root.add(body);
    const home = new Vector3(x, 0.55, -5.05);
    root.position.copy(home);
    area.group.add(root);
    return { root, body, head, arms, home };
  };
  const lions = [makeLion(4.15, '#3f6fb8', 'hat-gat'), makeLion(5.45, '#e87f98', 'hat-jokduri')];
  const act = { bow: 0, clap: 0, juggle: 0, hop: 0, treat: 0, side: 0, sideGoal: 0 };
  const beach = new Mesh(new LatheGeometry(Array.from({ length: 11 }, (_, i) => new Vector2(0.17 * Math.sin((i * Math.PI) / 10) + 1e-4, -0.17 * Math.cos((i * Math.PI) / 10))), 18), tune(new MeshStandardMaterial({ vertexColors: true, roughness: 0.35 }), undefined, 'plain'));
  {
    const { position } = beach.geometry.attributes;
    const color = new Float32Array(position.count * 3);
    const tint = new Color();
    for (let i = 0; i < position.count; i++) tint.set(['#e2513f', '#fdf6e6', '#f2c14e', '#fdf6e6', '#3f7fc0', '#fdf6e6'][Math.floor(((Math.floor(i / 11) % 18) / 18) * 6)]).toArray(color, i * 3);
    beach.geometry.setAttribute('color', new BufferAttribute(color, 3));
  }
  area.group.add(beach);
  const beside = [new Vector3(3.93, 0, -1.62), new Vector3(5.67, 0, -1.62)];
  area.onUpdate((dt, time) => {
    act.side += Math.max(-dt * 0.7, Math.min(dt * 0.7, act.sideGoal - act.side));
    lions.forEach(({ root, body, head, arms, home }, k) => {
      const bow = act.bow;
      const breath = Math.sin(time * 1.7 + k * 2);
      const clap = act.clap > 0 ? Math.max(0, Math.sin(time * 13 + k)) : 0;
      const go = smoothstep(0, 1, act.side);
      root.position.lerpVectors(home, beside[k], go);
      root.position.y += Math.sin(go * Math.PI) * 1.15 + (act.treat > 0 ? 0.16 * Math.abs(Math.sin(time * 7 + k)) : 0);
      // 무대에서는 객석을, 옆에 오면 둘과 함께 무대 쪽을 본다.
      root.rotation.y = go * Math.PI * (k === 0 ? 1 : -1) + (1 - go) * (k === 0 ? 0.14 : -0.14) + go * (k === 0 ? -0.5 : 0.5);
      root.scale.setScalar(1 - 0.14 * go);
      body.rotation.x = 0.4 * bow + 0.02 * breath;
      body.position.set(0, -0.02 * bow, 0.12 * bow);
      const nose = act.juggle > 0 ? -0.5 : 0;
      head.rotation.set(0.62 * bow + nose + 0.03 * breath - 0.35 * go * Math.max(0, Math.sin(time * 0.9 + k * 2)), 0.16 * Math.sin(time * 0.6 + k * 3) * (1 - bow), 0.08 * Math.sin(time * 0.9 + k));
      for (const arm of arms) {
        arm.rotation.x = -0.75 * bow - clap * 0.5;
        arm.rotation.z = -0.25 * bow - clap * 0.75 + 0.03 * breath;
      }
    });
    act.clap = Math.max(0, act.clap - dt);
    act.treat = Math.max(0, act.treat - dt);
    if (act.juggle > 0) {
      act.juggle -= dt;
      const beat = (time * 0.8) % 2;
      const [from, to] = beat < 1 ? [0, 1] : [1, 0];
      const t = beat % 1;
      const a = lions[from].root.position;
      const b = lions[to].root.position;
      beach.position.set(a.x + (b.x - a.x) * t, 2.02 + Math.sin(t * Math.PI) * 0.75, -4.72);
      beach.rotation.set(time * 4, 0, time * 3);
    } else {
      beach.position.set(6.7, 0.72, -5.2);
    }
  });
  let bowing = 0;
  area.lamp(4.8, 2.9, -3.2, { color: '#ffdcb8', power: 7, reach: 6 });
  const stageView = { eye: [4.75, 1.95, -2], look: [4.8, 1.05, -5.05] } as const;
  const faces = { eye: [4.45, 1.45, -3.35], look: [4.8, 0.95, -1.2] } as const;
  area.doing({
    id: 'aquarium/sealion',
    label: '물가 객석에 앉기',
    at: [4.8, 0, -0.65],
    places: [
      { at: [5.15, 0.5, -1.2], heading: N, clip: 'sit' },
      { at: [4.45, 0.5, -1.2], heading: N, clip: 'sit' },
    ],
    view: faces,
    line: '맨 앞자리에 앉았어요. 한복을 입은 바다사자가 나와요.',
    steps: [
      { label: '세배 받기', line: '두 바다사자가 지느러미를 모으고 세배해요.', wait: 3.4, sound: 'ornament', view: stageView, run: () => (bowing = 3) },
      {
        label: '덕담 해 주기',
        game: choose('바다사자에게 어떤 덕담을 할까요?', [{ name: '올해도 생선 많이 먹어요', color: '#7fb6d8' }, { name: '아프지 말고 건강해요', color: '#8fce9c' }, { name: '둘이 오래오래 사이좋게', color: '#f0a3b4' }]),
        line: (result) => `“${result}” 바다사자가 손뼉을 쳐요.`,
        sound: 'cheer',
        wait: 2.6,
        run: () => (act.clap = 3),
      },
      {
        label: '공 던져 주기',
        game: timing({ title: '공 던져 주기', guide: '바다사자가 코를 들었을 때 던져요.', button: '던지기', rounds: 3, zone: 0.26 }),
        line: (result) => (result.startsWith('3') ? '코끝에서 코끝으로 공이 떨어질 줄 몰라요.' : '아슬아슬했지만 코끝으로 받아 냈어요.'),
        sound: 'whoosh',
        wait: 4.2,
        run: () => (act.juggle = 9),
      },
      {
        label: '세뱃돈으로 생선 주기',
        line: '세뱃돈 대신 생선을 받고 신이 났어요.',
        clip: 'throw',
        item: 'fish',
        wait: 2.6,
        run: () => {
          act.juggle = 0;
          act.treat = 2.4;
          splash(4.7, 0.29, -4, 0.7);
        },
      },
      {
        label: '넷이서 기념사진 찍기',
        line: '찰칵. 새해 첫 가족사진 같아요.',
        item: 'none',
        hearts: true,
        sound: 'click',
        wait: 3,
        view: { eye: [4.8, 1.35, -4.35], look: [4.8, 0.88, -1.3] },
        run: () => {
          act.sideGoal = 1;
          splash(4, 0.29, -3.4, 0.9);
          splash(5.6, 0.29, -3.4, 0.9);
        },
      },
    ],
    finish: '바다사자에게 세배를 받았어요. 올해 복은 두 배예요.',
    update: (dt) => {
      bowing = Math.max(0, bowing - dt);
      act.bow += ((bowing > 0.7 ? 1 : 0) - act.bow) * Math.min(1, dt * 3.2);
    },
    reset: () => {
      bowing = act.bow = act.clap = act.juggle = act.treat = act.sideGoal = 0;
    },
  });
  area.bench({ id: 'aquarium-back', label: '뒷줄에 앉아 무대 보기', seats: [[5.15, -0.05], [4.45, -0.05]], y: 0.43, heading: N, distance: 3.4 });

  // ───── 펭귄 ─────
  const birds = new InstancedMesh(solid(part('penguin')), indoor, 7);
  birds.castShadow = true;
  birds.frustumCulled = false;
  area.group.add(birds);
  const snack = new InstancedMesh(fish.geometry, tune(new MeshStandardMaterial({ color: '#b9cddb', roughness: 0.25, metalness: 0.3, vertexColors: true }), undefined, 'plain'), 6);
  snack.frustumCulled = false;
  snack.visible = false;
  area.group.add(snack);
  const bucket = area.place(part('bucket'), -4.3, 0, 4.25);
  bucket.visible = false;
  // 집에서 쉬는 자리, 물가로 나온 자리. [x, z]
  const flock = [[-7.1, 1.7, -6.2, 2.45], [-6.6, 2.4, -6.3, 2.95], [-7.05, 3.2, -6.2, 3.42], [-6.5, 3.85, -6.3, 3.9], [-7.05, 4.35, -6.75, 2.75], [-6.4, 1.4, -6.8, 3.3], [-6.35, 4.75, -6.15, 4.72]];
  const party = { near: 0, goal: 0, feed: 9, march: 0 };
  {
    const matrix = new Matrix4();
    const turn = new Quaternion();
    const euler = new Euler(0, 0, 0, 'YXZ');
    const at = new Vector3();
    const size = new Vector3();
    area.onUpdate((dt, time) => {
      party.near += Math.max(-dt * 0.55, Math.min(dt * 0.55, party.goal - party.near));
      party.feed += dt;
      party.march = Math.max(0, party.march - dt);
      const moving = Math.abs(party.goal - party.near) > 0.01;
      flock.forEach(([hx, hz, fx, fz], i) => {
        const t = smoothstep(0, 1, party.near);
        const baby = i === 6;
        const mill = 0.12 * Math.sin(time * 0.35 + i * 2) * (1 - t);
        at.set(hx + (fx - hx) * t + mill, 0.5, hz + (fz - hz) * t + 0.12 * Math.cos(time * 0.3 + i));
        // 먹이가 날아오면 하나씩 폴짝 뛴다.
        const hop = party.feed - 0.55 - (i % 6) * 0.32;
        if (hop > 0 && hop < 0.5 && party.goal === 1 && !baby) at.y += Math.sin((hop / 0.5) * Math.PI) * 0.34;
        const march = party.march > 0;
        if (march) at.z += Math.sin(time * 0.9) * 0.28;
        const step = moving || march ? 1 : 0.18;
        const heading = Math.PI / 2 + (1 - t) * Math.sin(i * 2.3 + time * 0.12) * 1.5 + 0.12 * Math.sin(time * 0.7 + i);
        turn.setFromEuler(euler.set(-0.1 * t * Math.max(0, Math.sin(time * 1.9 + i)), heading, 0.2 * step * Math.sin(time * (step > 0.5 ? 8.5 : 2) + i)));
        matrix.compose(at, turn, size.setScalar(baby ? 0.62 : 1 + 0.05 * Math.sin(i * 5)));
        birds.setMatrixAt(i, matrix);
      });
      birds.instanceMatrix.needsUpdate = true;
      snack.visible = party.feed < 3;
      if (!snack.visible) return;
      for (let i = 0; i < 6; i++) {
        const t = Math.max(0, Math.min(1, (party.feed - i * 0.32) / 0.72));
        const [, , fx, fz] = flock[i];
        at.set(-4.5 + (fx + 0.12 + 4.5) * t, 1.15 + (1.25 - 1.15) * t + Math.sin(t * Math.PI) * 0.75, 3.25 + (fz - 3.25) * t);
        turn.setFromEuler(euler.set(t * 5, -Math.PI / 2, 0));
        matrix.compose(at, turn, size.setScalar(t <= 0 || t >= 1 ? 0 : 0.24));
        snack.setMatrixAt(i, matrix);
      }
      snack.instanceMatrix.needsUpdate = true;
    });
  }
  const label = (name: string) => (context: CanvasRenderingContext2D, w: number, h: number) => {
    context.fillStyle = '#f6ead2';
    context.fillRect(0, 0, w, h);
    context.strokeStyle = '#a97f52';
    context.lineWidth = h * 0.05;
    context.strokeRect(h * 0.05, h * 0.05, w - h * 0.1, h * 0.9);
    context.fillStyle = '#2d4a68';
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    context.font = `${h * 0.2}px 'Gowun Batang', serif`;
    context.fillText(name ? '우리 막내' : '새해에 태어난 막내', w / 2, h * 0.27);
    const size = Math.min(h * 0.4, (w * 1.35) / Math.max(4, name.length || 4));
    context.font = `${size}px 'Gowun Batang', serif`;
    context.fillText(name || '이름을 기다려요', w / 2, h * 0.65, w * 0.88);
  };
  const plate = area.canvas(0.78, 0.44, label(''), { detail: 360 });
  area.put(plate.mesh, -5.98, 0.86, 5.05, Math.PI / 2 + 0.25);
  const post = new Mesh(new CylinderGeometry(0.02, 0.02, 0.4, 6), tune(new MeshStandardMaterial({ color: '#a97f52', roughness: 0.7 }), undefined, 'plain'));
  post.position.set(-6.02, 0.55, 5.06);
  area.group.add(post);
  area.lamp(-5.1, 2.5, 2.7, { color: '#eaf6ff', power: 13, reach: 6 });
  area.doing({
    id: 'aquarium/penguin',
    label: '펭귄에게 먹이 주기',
    at: [-3.9, 0, 3.25],
    places: [
      { at: [-4.12, 0, 2.9], heading: W },
      { at: [-4.12, 0, 3.6], heading: W },
    ],
    view: { eye: [-6.5, 1.5, 2.55], look: [-4.6, 0.95, 3.3] },
    line: '펭귄들이 이쪽을 힐끔힐끔 봐요.',
    steps: [
      {
        label: '물고기 양동이 들기',
        line: '냄새를 맡은 펭귄들이 뒤뚱뒤뚱 모여들어요.',
        item: 'fish',
        sound: 'click',
        wait: 2.4,
        view: { eye: [-4.7, 1.55, 1.85], look: [-6.2, 0.78, 3.25] },
        run: () => {
          party.goal = 1;
          bucket.visible = true;
        },
      },
      {
        label: '물고기 던지기',
        game: timing({ title: '물고기 던지기', guide: '펭귄이 입을 벌렸을 때 던져요.', button: '던지기', rounds: 4, zone: 0.24, pace: 1.5 }),
        line: (result) => (result.startsWith('4') ? '하나도 떨어뜨리지 않고 다 받아먹었어요.' : '폴짝 뛰어서 모두 맛있게 먹었어요.'),
        clip: 'throw',
        sound: 'whoosh',
        wait: 3.2,
        run: () => (party.feed = 0),
      },
      {
        label: '막내 이름 지어 주기',
        game: write('막내 펭귄의 이름', '이름표에 적기'),
        line: (result) => `${josa(result, '이/가')} 제 이름을 알아듣고 날개를 파닥여요.`,
        sound: 'ornament',
        item: 'none',
        hearts: true,
        wait: 2.6,
        view: { eye: [-4.55, 1.45, 3.7], look: [-6.15, 0.82, 4.9] },
        run: (result) => plate.redraw(label(result)),
      },
      { label: '뒤뚱뒤뚱 따라 걷기', line: '날개를 붙이고 다 같이 뒤뚱뒤뚱 걸었어요.', clip: 'walk', wait: 3.4, view: { eye: [-6.7, 1.6, 2.4], look: [-4.7, 0.9, 3.3] }, run: () => (party.march = 7) },
    ],
    finish: '펭귄들이 배를 두드리며 쉬러 가요.',
    reset: () => {
      party.goal = party.march = 0;
      party.feed = 9;
      bucket.visible = false;
      plate.redraw(label(''));
    },
  });

  // ───── 해파리 ─────
  const tones: Record<string, string> = { 새벽빛: '#7fb4ff', 산호빛: '#ff8a7a', 달빛: '#fff0b8', 물빛: '#57e6d4', 제비꽃빛: '#b58cff', 동백빛: '#ff5f9a' };
  const glow = { a: new Color('#7fb4ff'), b: new Color('#b58cff'), goalA: new Color('#7fb4ff'), goalB: new Color('#b58cff'), pulse: 0, pulseGoal: 0, lift: 0, liftGoal: 0 };
  const jellyWater = { ...water, uA: { value: glow.a }, uB: { value: glow.b }, uPulse: { value: 0 }, uLift: { value: 0 }, uGlow: { value: 1 } };
  const columns: [number, number, number][] = [[4.35, 5.25, 2.9], [5.75, 5.35, 3.4], [7.1, 4.95, 3.1], [7.3, 3.45, 3.4], [7.1, 1.95, 2.9]];
  {
    const shell = new CylinderGeometry(0.55, 0.55, 1, 26, 1, true).translate(0, 0.5, 0);
    const vertexShader = /* glsl */ `
varying vec3 vAt, vWay;
varying float vKind, vUp;
void main() {
  mat4 place = modelMatrix * instanceMatrix;
  vKind = mod(float(gl_InstanceID), 2.0);
  vUp = position.y;
  vec4 world = place * vec4(position, 1.0);
  vAt = world.xyz;
  vWay = normalize(mat3(modelMatrix) * normal);
  gl_Position = projectionMatrix * viewMatrix * world;
}`;
    const inside = new InstancedMesh(
      shell,
      new ShaderMaterial({
        uniforms: jellyWater,
        side: BackSide,
        vertexShader,
        fragmentShader: /* glsl */ `
${caustic}
uniform vec3 uA, uB;
uniform float uPulse, uGlow;
varying vec3 vAt, vWay;
varying float vKind, vUp;
void main() {
  vec3 tone = mix(uA, uB, clamp(vKind * 0.75 + 0.25 * vUp + 0.12 * sin(uTime * 0.5 + vUp * 3.0), 0.0, 1.0));
  float light = 0.10 + 0.34 * pow(1.0 - vUp, 2.0) + 0.24 * pow(vUp, 3.0);
  light *= 1.0 + 0.7 * uPulse * sin(uTime * 5.0 - vUp * 7.0);
  vec3 color = tone * tone * light + vec3(0.004, 0.012, 0.03);
  color += tone * net(vec2(atan(vWay.x, vWay.z) * 1.3, vAt.y * 0.7)) * 0.16;
  gl_FragColor = vec4(color * uEven * uGlow, 1.0);
  ${outputChunk}
}`,
      }),
      columns.length,
    );
    const outside = new InstancedMesh(
      shell,
      new ShaderMaterial({
        uniforms: jellyWater,
        transparent: true,
        depthWrite: false,
        blending: AdditiveBlending,
        vertexShader,
        fragmentShader: /* glsl */ `
uniform float uEven;
varying vec3 vAt, vWay;
varying float vKind, vUp;
void main() {
  float face = abs(dot(normalize(vWay.xz), normalize(cameraPosition.xz - vAt.xz)));
  float light = pow(1.0 - face, 3.0) * 0.32 + smoothstep(0.045, 0.0, abs(face - 0.82)) * 0.05;
  gl_FragColor = vec4(vec3(0.75, 0.88, 1.0) * light * uEven, 1.0);
  ${outputChunk}
}`,
      }),
      columns.length,
    );
    const matrix = new Matrix4();
    columns.forEach(([x, z, h], i) => {
      matrix.makeScale(1, h - 0.33, 1).setPosition(x, 0.34, z);
      inside.setMatrixAt(i, matrix);
      outside.setMatrixAt(i, matrix);
    });
    inside.frustumCulled = outside.frustumCulled = false;
    outside.renderOrder = 16;
    // 해파리: 갓과 하늘거리는 촉수
    const at: number[] = [];
    const push = (...points: number[][]) => {
      for (const p of points) at.push(...p);
    };
    const bell = [[0.001, 0.1], [0.05, 0.092], [0.09, 0.066], [0.112, 0.028], [0.108, -0.006]];
    for (let j = 0; j < bell.length - 1; j++) for (let k = 0; k < 12; k++) {
      const point = (r: number[], i: number) => [Math.cos((i / 12) * Math.PI * 2) * r[0], r[1], Math.sin((i / 12) * Math.PI * 2) * r[0]];
      const quad = [point(bell[j], k), point(bell[j + 1], k), point(bell[j + 1], k + 1), point(bell[j], k + 1)];
      push(quad[0], quad[1], quad[2], quad[0], quad[2], quad[3]);
    }
    for (let k = 0; k < 7; k++) {
      const a = (k / 7) * Math.PI * 2;
      const r = k % 2 ? 0.04 : 0.085;
      const long = k % 2 ? 0.34 : 0.24;
      for (let j = 0; j < 5; j++) {
        const edge = (t: number, side: number) => [Math.cos(a) * r - Math.sin(a) * 0.011 * side * (1 - t * 0.6), -t * long, Math.sin(a) * r + Math.cos(a) * 0.011 * side * (1 - t * 0.6)];
        const [p, q, m, n] = [edge(j / 5, -1), edge(j / 5, 1), edge((j + 1) / 5, 1), edge((j + 1) / 5, -1)];
        push(p, q, m, p, m, n);
      }
    }
    const jelly = new BufferGeometry();
    jelly.setAttribute('position', new BufferAttribute(new Float32Array(at), 3));
    jelly.computeVertexNormals();
    const swarm = new InstancedMesh(
      jelly,
      new ShaderMaterial({
        uniforms: jellyWater,
        transparent: true,
        depthWrite: false,
        side: DoubleSide,
        blending: AdditiveBlending,
        vertexShader: /* glsl */ `
uniform float uTime, uPulse, uLift;
varying vec3 vWay, vAt;
varying float vKind, vDown;
void main() {
  float id = float(gl_InstanceID);
  float s = fract(id * 0.618);
  float tall = instanceMatrix[1][1];
  float beat = sin(uTime * (1.7 + s) + id * 1.3);
  beat = mix(beat, sin(uTime * 5.0), uPulse * 0.7);
  vec3 p = position;
  float squeeze = 1.0 - 0.17 * beat * smoothstep(0.1, -0.02, p.y);
  p.xz *= squeeze;
  vDown = max(-p.y, 0.0) * 3.0;
  p.x += vDown * 0.05 * sin(uTime * 2.1 + id + p.y * 14.0);
  p.z += vDown * 0.05 * cos(uTime * 1.8 + id * 2.0 + p.y * 12.0);
  p *= 0.85 + 0.75 * s;
  float rise = fract(id * 0.377 + uTime * (0.012 + 0.012 * s) + uLift);
  float y = 0.42 + rise * (tall - 0.62) + 0.03 * beat;
  float a = id * 2.4 + uTime * 0.12;
  vec3 at = vec3(instanceMatrix[3].x + cos(a) * 0.24 * (0.4 + 0.6 * s), y + 0.34, instanceMatrix[3].z + sin(a) * 0.24 * (0.4 + 0.6 * s));
  vKind = mod(floor(id / 6.0), 2.0);
  vec4 world = modelMatrix * vec4(at + p, 1.0);
  vAt = world.xyz;
  vWay = normalize(normal);
  gl_Position = projectionMatrix * viewMatrix * world;
}`,
        fragmentShader: /* glsl */ `
uniform vec3 uA, uB;
uniform float uEven, uPulse, uTime, uGlow;
varying vec3 vWay, vAt;
varying float vKind, vDown;
void main() {
  float edge = 1.0 - abs(dot(normalize(vWay), normalize(cameraPosition - vAt)));
  vec3 tone = mix(mix(uA, uB, vKind), vec3(1.0), 0.16);
  float light = vDown > 0.02 ? 0.16 * exp(-vDown * 1.4) : 0.08 + 0.36 * edge * edge;
  light *= 1.0 + 0.6 * uPulse * sin(uTime * 5.0);
  gl_FragColor = vec4(tone * light * uEven * (0.6 + 0.6 * uGlow), 1.0);
  ${outputChunk}
}`,
      }),
      columns.length * 6,
    );
    for (let i = 0; i < columns.length * 6; i++) {
      const [x, z, h] = columns[Math.floor(i / 6)];
      swarm.setMatrixAt(i, matrix.makeScale(1, h - 0.33, 1).setPosition(x, 0, z));
    }
    swarm.frustumCulled = false;
    swarm.renderOrder = 15;
    area.group.add(inside, swarm, outside);
  }
  const lamps = [area.lamp(4.5, 1.7, 4.6, { power: 6, reach: 4.5 }), area.lamp(4.5, 1.7, 2.4, { power: 6, reach: 4.5 })];
  const hum = { left: 0, at: 0 };
  let bright = 1;
  area.onUpdate((dt) => {
    const ease = Math.min(1, dt * 1.6);
    glow.a.lerp(glow.goalA, ease);
    glow.b.lerp(glow.goalB, ease);
    glow.pulse += (glow.pulseGoal - glow.pulse) * ease;
    glow.lift += glow.liftGoal * dt * 0.05;
    jellyWater.uPulse.value = glow.pulse;
    jellyWater.uLift.value = glow.lift;
    jellyWater.uGlow.value += (bright - jellyWater.uGlow.value) * ease;
    lamps[0].color = `#${glow.a.getHexString()}`;
    lamps[1].color = `#${glow.b.getHexString()}`;
    if (hum.left <= 0) return;
    hum.at -= dt;
    if (hum.at > 0) return;
    hum.at = 0.36;
    sound.note([523, 659, 784, 988, 1047, 784][--hum.left % 6], 1.2);
  });
  const options = Object.entries(tones).map(([name, color]) => ({ name, color }));
  const pick = (result: string, fallback: string) => tones[Object.keys(tones).find((name) => result.includes(name)) ?? ''] ?? fallback;
  const jellyView = { eye: [3, 1.5, 3.05], look: [5.95, 1.25, 3.62] } as const;
  area.doing({
    id: 'aquarium/jelly',
    label: '해파리 방에 서기',
    at: [5, 0, 3.5],
    places: [
      { at: [5.45, 0, 3.92], heading: W - 0.35 },
      { at: [5.45, 0, 3.2], heading: W + 0.1 },
    ],
    view: jellyView,
    line: '해파리가 숨 쉬듯 떠다녀요. 어떤 색이 좋을까요?',
    steps: [
      {
        label: '내가 좋아하는 색 고르기',
        game: choose('기둥에 물들일 첫 번째 색', options.slice(0, 5)),
        line: (result) => `${josa(result, '으로/로')} 물들었어요. 이제 한 가지 더 골라요.`,
        sound: 'sparkle',
        wait: 2,
        run: (result) => {
          glow.goalA.set(pick(result, '#57e6d4'));
          glow.goalB.set(pick(result, '#57e6d4'));
        },
      },
      {
        label: '둘의 색 섞기',
        game: mix('둘의 색 섞기', '두 사람이 하나씩 골라요.', options, 2, '물들이기'),
        line: (result) => `${josa(result.replace(', ', '과 '), '이/가')} 번갈아 빛나요.`.replace('빛과 ', '빛과 '),
        sound: 'sparkle',
        hearts: true,
        wait: 2.4,
        run: (result) => {
          const [first = '', second = first] = result.split(', ');
          glow.goalA.set(pick(first, '#ff8a7a'));
          glow.goalB.set(pick(second, '#b58cff'));
        },
      },
      {
        label: '해파리와 박자 맞추기',
        game: rhythm({
          title: '해파리와 박자 맞추기',
          guide: '내려오는 빛이 줄에 닿을 때 눌러요.',
          lanes: 3,
          notes: [[0, 0, 523], [0.7, 1, 659], [1.4, 2, 784], [2.1, 1, 659], [2.8, 0, 523], [3.5, 2, 784], [4.2, 1, 698], [4.9, 0, 587], [5.6, 1, 659], [6.3, 2, 1047]],
        }),
        line: '기둥이 박자에 맞춰 커졌다 작아졌다 해요.',
        wait: 3.2,
        run: () => {
          glow.pulseGoal = 1;
          hum.left = 12;
          hum.at = 0;
        },
      },
      {
        label: '불 끄고 바라보기',
        line: '해파리만 남았어요. 서로의 얼굴이 두 가지 색으로 물들어요.',
        clip: 'heart-left',
        hearts: true,
        wait: 3,
        view: { eye: [3.3, 1.3, 3.1], look: [5.95, 1.2, 3.62] },
        run: () => {
          glow.pulseGoal = 0.15;
          glow.liftGoal = 1;
          bright = 1.5;
          area.dim(0.3);
        },
      },
    ],
    finish: '둘이 고른 색이 오래 남았으면 좋겠어요.',
    reset: () => {
      glow.goalA.set('#7fb4ff');
      glow.goalB.set('#b58cff');
      glow.pulseGoal = glow.liftGoal = hum.left = 0;
      bright = 1;
      area.dim(1);
    },
  });

  // ───── 불가사리 물가 ─────
  const basin = new RingGeometry(0.001, 1, 34, 1).rotateX(-Math.PI / 2).scale(1.6, 1, 0.78);
  area.put(pool(0, 0, '#8fd6d6', 0.42, basin), -0.45, 0.535, 2.15);
  const stars = ([['#ff8c5a', -0.85, 1.9, 0.4, 1.35], ['#f0628a', -0.08, 1.92, 1.1, 1.35], ['#ffc34d', -0.35, 2.4, 2, 1.1], ['#a583e0', 0.45, 2.45, 0.2, 1], ['#ff8c5a', -1.05, 2.5, 1.6, 0.9]] as const).map(([color, x, z, turn, size]) => {
    const holder = new Group();
    holder.add(recolor(part('star'), color));
    holder.position.set(x, 0.375, z);
    holder.rotation.y = turn;
    holder.scale.setScalar(size);
    area.group.add(holder);
    return { holder, x, z, turn };
  });
  const conch = new Group();
  conch.add(part('conch'));
  area.group.add(conch);
  const sea = { hello: 0, helloGoal: 0, shell: 0, shellGoal: 0, wave: 0, drip: 0 };
  area.onUpdate((dt, time) => {
    const ease = Math.min(1, dt * 2.6);
    sea.hello += (sea.helloGoal - sea.hello) * ease;
    sea.shell += (sea.shellGoal - sea.shell) * ease;
    sea.wave = Math.max(0, sea.wave - dt);
    // 두 마리는 손 위로 올라와 얼굴을 보이고, 나머지는 바닥을 천천히 기어 다닌다.
    stars.forEach(({ holder, x, z, turn }, i) => {
      const up = i < 2 ? sea.hello : 0;
      const goalX = i === 0 ? -0.68 : -0.22;
      holder.position.set(x + (goalX - x) * up + (1 - up) * 0.05 * Math.sin(time * 0.13 + i * 2), 0.375 + up * 0.5 + up * 0.02 * Math.sin(time * 2 + i), z + (1.5 - z) * up);
      holder.rotation.set(up * 1.25, turn * (1 - up) + (1 - up) * 0.1 * Math.sin(time * 0.2 + i), up * 0.18 * Math.sin(time * 3 + i * 1.5));
    });
    conch.position.set(-0.45 + 0.68 * sea.shell, 0.42 + 0.6 * sea.shell, 2.2 - 1.05 * sea.shell);
    conch.rotation.set(1.2 - 1.5 * sea.shell, 0.4, 0.9 * sea.shell);
    if (sea.wave > 0) {
      sea.drip -= dt;
      if (sea.drip <= 0) {
        sea.drip = 0.42;
        splash(-0.45 + 0.6 * Math.sin(time * 5), 0.545, 2.1 + 0.18 * Math.cos(time * 7), 0.55);
      }
    }
  });
  area.lamp(-0.45, 2.3, 2.6, { color: '#ffe2ba', power: 4.5, reach: 4 });
  const overPool = { eye: [-0.3, 1.95, 4.5], look: [-0.45, 0.92, 1.55] } as const;
  area.doing({
    id: 'aquarium/touch',
    label: '얕은 물에 손 넣기',
    at: [-0.45, 0, 0.9],
    places: [
      { at: [-0.82, 0, 1.02], heading: S },
      { at: [-0.08, 0, 1.02], heading: S },
    ],
    view: overPool,
    line: '물이 맑아서 바닥까지 다 보여요.',
    steps: [
      { label: '손끝부터 살살 넣기', line: '차가워요. 물결이 동그랗게 퍼져 나가요.', clip: 'reach', sound: 'pour', wait: 2.4, run: () => (sea.wave = 5) },
      {
        label: '바다 친구 찾기',
        game: pairs({ title: '바다 친구 찾기', guide: '같은 친구를 두 장씩 찾아요.', faces: [{ name: '불가사리', color: '#ffb08a' }, { name: '소라게', color: '#f2cf9a' }, { name: '성게', color: '#c3a6e0' }, { name: '해마', color: '#ffe08f' }, { name: '조개', color: '#f3c3cf' }, { name: '새우', color: '#a9d8d2' }] }),
        line: (result) => `${/^\d+$/.test(result) ? `${result}번 만에 ` : ''}여섯 친구를 모두 찾았어요.`,
        sound: 'sparkle',
        wait: 2,
        run: () => (sea.wave = 2),
      },
      { label: '불가사리와 인사하기', line: '두 불가사리가 손바닥에 올라와 팔을 흔들어요.', clip: 'reach', hearts: true, wait: 2.6, view: { eye: [-0.4, 1.35, 3.45], look: [-0.45, 1.08, 1.4] }, run: () => (sea.helloGoal = 1) },
      {
        label: '소라에 귀 대 보기',
        line: '소라 안에서 새해 첫 파도 소리가 들려요.',
        sound: 'whoosh',
        wait: 3,
        run: () => {
          sea.helloGoal = 0;
          sea.shellGoal = 1;
          sound.blow(0.35);
        },
      },
    ],
    finish: '바다 친구들이 다시 모래로 돌아갔어요.',
    reset: () => {
      sea.helloGoal = sea.shellGoal = sea.wave = 0;
    },
  });

  // 달 의자
  area.bench({ id: 'aquarium-moon', label: '달 의자에 앉아 바다 보기', seats: [[-2.5, 4.8], [-3.2, 4.8]], y: 0.5, heading: N, distance: 3.6 });
  area.lamp(-2.8, 1.9, 4.2, { color: '#ffe0a0', power: 3.5, reach: 4 });
  // 터널 앞의 이름
  const title = area.sign('달빛 수족관', { width: 2.2, height: 0.5, color: '#eaf8ff', glow: true });
  area.put(title, TX, 4.12, FRONT + 0.2, S);
};
