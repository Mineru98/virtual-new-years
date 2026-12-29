import { AdditiveBlending, BufferAttribute, BufferGeometry, CatmullRomCurve3, CircleGeometry, Color, Euler, Group, InstancedMesh, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, NormalBlending, Points, Quaternion, ShaderMaterial, SphereGeometry, TubeGeometry, Vector3, type Object3D } from 'three';
import { air, hazeChunk, outputChunk, tune } from '../world/air';
import { seeded } from '../world/noise';
import type { Area, Point } from './area';
import { Shape } from './plants';

// 다른 나라와 방을 채우는 것들. 모두 이곳의 좌표로 적는다.

/** 돌아가는 비행기를 타는 표지판. 앞면이 heading 쪽을 보고, 그 앞이 area.gate가 된다. */
export function gateway(area: Area, x: number, z: number, heading: number, y = 0): Group {
  const { prop } = area.stage.world.materials;
  const group = new Group();
  const frame = new Shape();
  for (const side of [-1.15, 1.15]) frame.cone([side, 0, 0], 0.07, 0.06, 2.75, 8, () => '#3c4660', 'none').cone([side, 0, 0], 0.19, 0.15, 0.16, 8, () => '#8d8f99', 'stone');
  const mesh = frame.mesh(prop);
  mesh.castShadow = true;
  const board = area.sign('✈  우리 섬으로 돌아가는 길', { width: 2.5, height: 0.52, back: '#223055', color: '#ffe2ad', size: 0.5 });
  const back = board.clone();
  board.position.set(0, 2.42, 0.03);
  back.position.set(0, 2.42, -0.03);
  back.rotation.y = Math.PI;
  group.add(mesh, board, back);
  group.position.set(x, y, z);
  group.rotation.y = heading;
  area.group.add(group);
  area.lamp(x + Math.sin(heading) * 0.8, y + 2.2, z + Math.cos(heading) * 0.8, { power: 7, reach: 6 });
  for (const side of [-1.15, 1.15]) area.post(x + Math.cos(heading) * side, z - Math.sin(heading) * side, 0.16);
  area.gate = [x + Math.sin(heading) * 0.9, y, z + Math.cos(heading) * 0.9];
  return group;
}

/** 줄에 매단 전구. 줄마다 [시작, 끝, 처지는 길이] */
export function bulbs(area: Area, lines: readonly (readonly [Point, Point, number])[], { color = '#ffd08a', gap = 0.55, size = 0.055, colors }: { color?: string; colors?: string[]; gap?: number; size?: number } = {}): void {
  const spots: Vector3[] = [];
  for (const [from, to, sag] of lines) {
    const a = new Vector3(...from);
    const b = new Vector3(...to);
    const curve = new CatmullRomCurve3([0, 0.25, 0.5, 0.75, 1].map((t) => a.clone().lerp(b, t).setY(a.y + (b.y - a.y) * t - sag * 4 * t * (1 - t))));
    const wire = new Mesh(new TubeGeometry(curve, 14, 0.008, 3), tune(new MeshStandardMaterial({ color: '#2a2a30', roughness: 0.9 }), undefined, 'plain'));
    area.group.add(wire);
    const count = Math.max(2, Math.round(curve.getLength() / gap));
    for (let i = 0; i <= count; i++) spots.push(curve.getPointAt(i / count).setY(curve.getPointAt(i / count).y - size));
  }
  // 밤에는 환하고 낮에는 은은하다.
  const material = new MeshBasicMaterial({ color: '#ffffff', toneMapped: false });
  const mesh = new InstancedMesh(new SphereGeometry(size, 7, 5), material, spots.length);
  const palette = (colors ?? [color]).map((hex) => new Color(hex));
  const matrix = new Matrix4();
  spots.forEach((at, i) => {
    mesh.setMatrixAt(i, matrix.makeTranslation(at));
    mesh.setColorAt(i, palette[i % palette.length]);
  });
  mesh.computeBoundingSphere();
  area.group.add(mesh);
  area.onUpdate(() => material.color.setScalar(0.75 + 1.25 * air.uNight.value));
}

/** 등불마다 바닥에 번지는 빛. 진짜 빛은 가까운 몇 개만 비추므로, 나머지는 이것으로 밝아 보인다. */
export function pools(area: Area): void {
  const spots = area.lamps.flatMap(({ at, color, reach }) => {
    const { x, z } = area.local(at);
    const ground = area.terrain.heightAt(at.x, at.z);
    return at.y - ground < 7 ? [{ x, z, y: ground + 0.05, color, r: Math.min(8, reach * 0.62) }] : [];
  });
  if (spots.length === 0) return;
  const material = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    polygonOffset: true,
    polygonOffsetFactor: -4,
    polygonOffsetUnits: -8,
    uniforms: { ...air },
    vertexShader: /* glsl */ `
varying vec2 vAt;
varying vec3 vTint, vWorld;
void main() {
  vAt = position.xz;
  vTint = instanceColor;
  vec4 world = modelMatrix * instanceMatrix * vec4(position, 1.0);
  vWorld = world.xyz;
  gl_Position = projectionMatrix * viewMatrix * world;
}`,
    fragmentShader: /* glsl */ `
uniform float uNight;
varying vec2 vAt;
varying vec3 vTint, vWorld;
${hazeChunk}
void main() {
  float d = length(vAt);
  float light = pow(max(1.0 - d, 0.0), 2.0) * 0.5 * uNight;
  // 진짜 빛이 닿는 가까운 곳에서는 옅어진다.
  light *= smoothstep(3.0, 22.0, length(vWorld - cameraPosition));
  if (light < 0.004) discard;
  gl_FragColor = vec4(vTint * light, 1.0);
  ${outputChunk}
}`,
  });
  const mesh = new InstancedMesh(new CircleGeometry(1, 20).rotateX(-Math.PI / 2), material, spots.length);
  const matrix = new Matrix4();
  spots.forEach(({ x, y, z, r, color }, i) => {
    mesh.setMatrixAt(i, matrix.makeScale(r, 1, r).setPosition(x, y, z));
    mesh.setColorAt(i, new Color(color));
  });
  mesh.frustumCulled = false;
  mesh.renderOrder = 2;
  area.group.add(mesh);
}

/** 모델의 색과 빛나는 정도를 바꾼 복사본. 같은 등이나 깃발을 여러 색으로 쓸 때 부른다. */
export function recolor(node: Object3D, color: string, glow = 1): Object3D {
  const copy = node.clone();
  const tint = new Color(color);
  copy.traverse((child) => {
    if (!(child instanceof Mesh) || !child.geometry.attributes._surf) return;
    child.geometry = child.geometry.clone();
    const { color: colors, _surf } = child.geometry.attributes;
    for (let i = 0; i < colors.count; i++) {
      colors.setXYZ(i, colors.getX(i) * tint.r, colors.getY(i) * tint.g, colors.getZ(i) * tint.b);
      _surf.setZ(i, _surf.getZ(i) * glow);
    }
  });
  return copy;
}

export type Falling = 'snow' | 'petal' | 'confetti';

const falls: Record<Falling, { colors: string[]; size: number; speed: number; sway: number }> = {
  snow: { colors: ['#ffffff', '#eef4ff'], size: 0.07, speed: 0.95, sway: 0.5 },
  petal: { colors: ['#ffd3de', '#ffb3c7', '#fff0f3'], size: 0.13, speed: 0.75, sway: 0.9 },
  confetti: { colors: ['#ff5f57', '#ffc93d', '#4fc3ff', '#9b6bff', '#5fd98a', '#ff8ac0'], size: 0.14, speed: 1.1, sway: 0.7 },
};

/** 카메라 둘레에 계속 내리는 눈, 꽃잎, 색종이. 돌려준 값의 level(0에서 1)로 세기를 바꾼다. */
export function falling(area: Area, kind: Falling, count = 420): { level: number } {
  const { colors, size, speed, sway } = falls[kind];
  const state = { level: 1 };
  const random = seeded(11);
  const position = new Float32Array(count * 3).map(() => random());
  const seed = new Float32Array(count).map(() => random());
  const tint = new Float32Array(count * 3);
  const color = new Color();
  for (let i = 0; i < count; i++) color.set(colors[i % colors.length]).toArray(tint, i * 3);
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(position, 3));
  geometry.setAttribute('seed', new BufferAttribute(seed, 1));
  geometry.setAttribute('tint', new BufferAttribute(tint, 3));
  const material = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: NormalBlending,
    uniforms: { ...air, uScale: { value: 1 }, uLevel: { value: 1 } },
    vertexShader: /* glsl */ `
attribute float seed;
attribute vec3 tint;
uniform float uTime, uScale, uLevel, uNight;
uniform vec3 uSkyLight;
varying vec4 vColor;
varying float vTurn;
void main() {
  vec3 box = vec3(26.0, 15.0, 26.0);
  vec3 p = position * box;
  p.y -= uTime * ${speed.toFixed(2)} * (0.7 + 0.6 * seed);
  p.x += sin(uTime * (0.5 + seed) + seed * 40.0) * ${sway.toFixed(2)} + uTime * 0.35;
  p.z += cos(uTime * (0.4 + seed * 0.7) + seed * 60.0) * ${sway.toFixed(2)};
  vec3 at = cameraPosition + mod(p - cameraPosition, box) - box * 0.5;
  vec4 view = viewMatrix * vec4(at, 1.0);
  gl_Position = projectionMatrix * view;
  float far = -view.z;
  gl_PointSize = clamp(${size.toFixed(3)} * (0.6 + 0.8 * seed) * uScale / max(far, 0.3), 1.0, 26.0);
  vTurn = uTime * (2.0 + seed * 3.0) + seed * 30.0;
  float light = clamp(dot(uSkyLight, vec3(0.333)) * 1.6, 0.34, 1.0);
  vColor = vec4(tint * mix(light, max(light, 0.55), uNight), step(seed, uLevel) * smoothstep(0.6, 2.2, far) * (1.0 - smoothstep(10.0, 13.0, far)));
  if (vColor.a <= 0.0 || at.y < 0.02) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}`,
    fragmentShader: /* glsl */ `
varying vec4 vColor;
varying float vTurn;
void main() {
  vec2 q = gl_PointCoord * 2.0 - 1.0;
  ${kind === 'snow' ? 'float a = smoothstep(1.0, 0.25, length(q));' : `q = mat2(cos(vTurn * 0.4), sin(vTurn * 0.4), -sin(vTurn * 0.4), cos(vTurn * 0.4)) * q;
  q.x /= 0.25 + 0.75 * abs(sin(vTurn));
  float a = ${kind === 'petal' ? 'smoothstep(1.0, 0.8, length(q * vec2(1.35, 1.0)))' : 'step(abs(q.x), 0.62) * step(abs(q.y), 0.86)'};`}
  if (a * vColor.a < 0.03) discard;
  gl_FragColor = vec4(vColor.rgb, a * vColor.a);
  ${outputChunk}
}`,
  });
  const points = new Points(geometry, material);
  points.frustumCulled = false;
  points.renderOrder = 6;
  points.onBeforeRender = () => {
    material.uniforms.uScale.value = area.stage.world.scale();
    material.uniforms.uLevel.value = state.level;
  };
  area.effects.add(points);
  return state;
}

/** 허공에 떠서 반짝이는 빛. [x, y, z] 둘레 r m에 흩어진다. 정원의 불빛이나 반딧불에 쓴다. */
export function glimmer(area: Area, [x, y, z]: Point, r: number, count: number, colors: string[] = ['#ffd58a'], size = 0.16): Points {
  const random = seeded(Math.round(x * 7 + z * 13) + 5);
  const at = new Float32Array(count * 3);
  const tint = new Float32Array(count * 3);
  const color = new Color();
  for (let i = 0; i < count; i++) {
    const a = random() * Math.PI * 2;
    const far = Math.sqrt(random()) * r;
    area.at(x + Math.cos(a) * far, y + (random() - 0.5) * r * 0.5, z + Math.sin(a) * far).toArray(at, i * 3);
    color.set(colors[i % colors.length]).toArray(tint, i * 3);
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(at, 3));
  geometry.setAttribute('tint', new BufferAttribute(tint, 3));
  const material = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    uniforms: { uTime: air.uTime, uNight: air.uNight, uScale: { value: 1 } },
    vertexShader: /* glsl */ `
attribute vec3 tint;
uniform float uTime, uScale, uNight;
varying vec3 vTint;
void main() {
  float s = fract(position.x * 3.7 + position.z * 9.1);
  vec3 p = position + 0.12 * vec3(sin(uTime * 0.7 + s * 40.0), sin(uTime * 0.9 + s * 70.0), cos(uTime * 0.6 + s * 50.0));
  vec4 view = viewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * view;
  gl_PointSize = clamp(${size.toFixed(3)} * uScale / max(-view.z, 0.5), 2.0, 40.0);
  vTint = tint * (0.45 + 0.55 * sin(uTime * (1.0 + s * 2.0) + s * 60.0)) * (0.2 + 1.3 * uNight);
}`,
    fragmentShader: /* glsl */ `
varying vec3 vTint;
void main() {
  float d = length(gl_PointCoord * 2.0 - 1.0);
  gl_FragColor = vec4(vTint * (pow(max(1.0 - d, 0.0), 2.4) + smoothstep(0.3, 0.0, d)), 1.0);
  ${outputChunk}
}`,
  });
  const points = new Points(geometry, material);
  points.frustumCulled = false;
  points.onBeforeRender = () => {
    material.uniforms.uScale.value = area.stage.world.scale();
  };
  area.effects.add(points);
  return points;
}

/** 멀리서 보는 불길. spots마다 불꽃이 하나씩 일렁이고, [x, y, z, 번지는 차례(0에서 1)]의 차례대로 level에 맞춰 켜진다. */
export function blaze(area: Area, spots: readonly (readonly [number, number, number, number])[], size = 2.4): { level: number } {
  const state = { level: 0 };
  const at = new Float32Array(spots.length * 3);
  const turn = new Float32Array(spots.length);
  spots.forEach(([x, y, z, order], i) => {
    area.at(x, y, z).toArray(at, i * 3);
    turn[i] = order;
  });
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(at, 3));
  geometry.setAttribute('turn', new BufferAttribute(turn, 1));
  const material = new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    uniforms: { uTime: air.uTime, uScale: { value: 1 }, uLevel: { value: 0 } },
    vertexShader: /* glsl */ `
attribute float turn;
uniform float uTime, uScale, uLevel;
varying float vHeat, vSeed;
void main() {
  vSeed = fract(position.x * 1.37 + position.z * 2.71);
  float age = uLevel * 1.25 - turn;
  // 번져 갈 때 가장 환하고, 지나간 자리는 잉걸불로 남는다.
  vHeat = smoothstep(0.0, 0.04, age) * mix(0.16, 1.0, exp(-max(age - 0.05, 0.0) * 7.0));
  float flick = 0.8 + 0.2 * sin(uTime * (7.0 + vSeed * 6.0) + vSeed * 50.0);
  vec4 view = viewMatrix * vec4(position + vec3(0.0, ${(size * 0.32).toFixed(2)}, 0.0), 1.0);
  gl_Position = projectionMatrix * view;
  gl_PointSize = clamp(${size.toFixed(2)} * (0.6 + 0.7 * vSeed) * flick * uScale / max(-view.z, 1.0), 2.0, 90.0);
  vHeat *= flick;
  if (vHeat < 0.01) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}`,
    fragmentShader: /* glsl */ `
uniform float uTime;
varying float vHeat, vSeed;
void main() {
  vec2 p = gl_PointCoord * 2.0 - 1.0;
  p.x += 0.22 * sin(uTime * 5.0 + vSeed * 40.0 + p.y * 3.0) * (0.5 - p.y * 0.5);
  float d = length(vec2(p.x * (1.5 - 0.6 * p.y), p.y * 0.85 - 0.1));
  float body = pow(max(1.0 - d, 0.0), 1.5);
  gl_FragColor = vec4(mix(vec3(1.0, 0.2, 0.03), vec3(1.0, 0.72, 0.28), body) * body * vHeat * 1.25, 1.0);
  ${outputChunk}
}`,
  });
  const points = new Points(geometry, material);
  points.frustumCulled = false;
  points.onBeforeRender = () => {
    material.uniforms.uScale.value = area.stage.world.scale();
    material.uniforms.uLevel.value = state.level;
  };
  area.effects.add(points);
  return state;
}

export interface CrowdOptions {
  /** 서 있기, 두 팔 들고 환호하기, 앉기 */
  pose?: 'stand' | 'cheer' | 'sit';
  coats?: string[];
  /** 겨울 모자 */
  hats?: boolean;
  /** 위아래로 들썩이는 높이(m)와 빠르기 */
  bounce?: number;
  beat?: number;
  seed?: number;
}

const skins = ['#f3cfb3', '#e8b88f', '#c98f63', '#8f5f3f', '#f6d9c4'];

/**
 * 멀찍이 서 있는 사람들. 단순한 모양이라서 두 사람에게서 3 m쯤 떨어진 자리에 둔다.
 * spots는 [x, y, z, 바라보는 방향]. 돌려준 묶음을 움직이면 행렬처럼 함께 움직인다.
 */
export function crowd(area: Area, spots: readonly (readonly [number, number, number, number])[], { pose = 'stand', coats = ['#b5473c', '#2f4f7a', '#d9a441', '#4d6b4f', '#6a4c7d', '#d8d2c4', '#36414f'], hats = false, bounce = 0, beat = 2, seed = 4 }: CrowdOptions = {}): Group {
  const { prop } = area.stage.world.materials;
  // 두 주인공처럼 머리가 크고 몸이 작다. 앉으면 엉덩이가 내려앉는 만큼 낮아진다.
  const drop = pose === 'sit' ? 0.12 : 0;
  const body = new Shape();
  if (pose === 'sit') {
    for (const side of [-0.09, 0.09]) body.cone([side, 0, 0.3], 0.075, 0.08, 0.4, 7, () => '#54535c', 'fabric');
    body.ball([0, 0.4, 0.14], 0.22, 0.45, () => '#54535c', 'fabric', 4, 9, 0);
  } else for (const side of [-0.09, 0.09]) body.cone([side, 0, 0], 0.078, 0.095, 0.5, 7, () => '#54535c', 'fabric').ball([side, 0.05, 0.03], 0.085, 0.7, () => '#3b332f', 'none', 3, 7, 0);
  body.cone([0, 0.42 - drop, 0], 0.235, 0.15, 0.5, 11, () => '#ffffff', 'fabric').ball([0, 0.9 - drop, 0], 0.155, 0.5, () => '#ffffff', 'fabric', 4, 11, 0);
  body.cone([0, 0.93 - drop, 0], 0.13, 0.12, 0.09, 10, () => '#d8cfc0', 'fabric');
  for (const side of [-1, 1]) {
    if (pose === 'cheer') body.cone([side * 0.2, 0.86 - drop, 0], 0.055, 0.05, 0.36, 7, () => '#f2f2f2', 'fabric').ball([side * 0.2, 1.26 - drop, 0], 0.06, 1, () => '#e9c4a4', 'none', 4, 7, 0);
    else body.cone([side * 0.21, 0.5 - drop, 0.02], 0.05, 0.062, 0.4, 7, () => '#f2f2f2', 'fabric').ball([side * 0.21, 0.48 - drop, 0.02], 0.058, 1, () => '#e9c4a4', 'none', 4, 7, 0);
  }
  if (hats) body.ball([0, 1.33 - drop, -0.015], 0.25, 0.86, (up) => (up > -0.15 ? '#ffffff' : '#e4e4e4'), 'fabric', 5, 12, 0).ball([0, 1.57 - drop, 0], 0.07, 1, () => '#fff7ee', 'fabric', 4, 7, 0);
  const head = new Shape().ball([0, 1.2 - drop, 0.015], 0.225, 0.95, () => '#ffffff', 'none', 7, 13, 0);
  for (const side of [-1, 1]) head.ball([side * 0.085, 1.19 - drop, 0.218], 0.024, 1.25, () => '#2a211e', 'none', 4, 6, 0).ball([side * 0.14, 1.12 - drop, 0.18], 0.035, 0.7, () => '#f2a593', 'none', 3, 6, 0);
  head.ball([0, 1.245 - drop, -0.03], 0.24, 0.98, () => '#4a3730', 'none', 6, 13, 0.02);
  const group = new Group();
  const count = spots.length;
  const meshes = [body.mesh(prop), head.mesh(prop)].map(({ geometry }) => {
    const mesh = new InstancedMesh(geometry, prop, count);
    mesh.castShadow = true;
    mesh.frustumCulled = false;
    group.add(mesh);
    return mesh;
  });
  const random = seeded(seed);
  const people = spots.map(([x, y, z, heading]) => ({ at: new Vector3(x, y, z), heading, tall: 0.94 + random() * 0.18, phase: random() * 7 }));
  const tint = new Color();
  people.forEach((_, i) => {
    meshes[0].setColorAt(i, tint.set(coats[Math.floor(random() * coats.length)]));
    meshes[1].setColorAt(i, tint.set(skins[Math.floor(random() * skins.length)]));
  });
  const matrix = new Matrix4();
  const turn = new Quaternion();
  const euler = new Euler();
  const size = new Vector3();
  const at = new Vector3();
  const place = (time: number) => {
    people.forEach((person, i) => {
      const wave = Math.sin(time * beat * Math.PI + person.phase);
      at.copy(person.at);
      at.y += bounce * Math.max(0, wave);
      turn.setFromEuler(euler.set(0, person.heading + 0.09 * Math.sin(time * 0.8 + person.phase), 0.03 * wave));
      matrix.compose(at, turn, size.setScalar(person.tall));
      for (const mesh of meshes) mesh.setMatrixAt(i, matrix);
    });
    for (const mesh of meshes) mesh.instanceMatrix.needsUpdate = true;
  };
  place(0);
  if (bounce > 0) area.onUpdate((_, time) => place(time));
  area.group.add(group);
  return group;
}

/** 불꽃을 쏘아 올리고 소리를 낸다. 나란히 있는 두 사람에게 같은 불꽃이 보이도록 번호로 모양을 정한다. */
export function firework(area: Area, [x, y, z]: Point, height: number, seed: number): void {
  const { sound, world } = area.stage;
  const wait = world.fireworks.launch(area.at(x, y, z), height, seed);
  sound.launch(0.6);
  setTimeout(() => sound.boom(0.7), wait * 1000 + 180);
}

/** 놀거리의 연출을 시간에 맞춰 이어 준다. clear를 부르면 남은 것을 모두 취소한다. */
export function timeline(area: Area): { later: (seconds: number, run: () => void) => void; clear: () => void } {
  let waiting: { left: number; run: () => void }[] = [];
  area.onUpdate((dt) => {
    if (waiting.length === 0) return;
    const due = waiting.filter((item) => (item.left -= dt) <= 0);
    waiting = waiting.filter((item) => item.left > 0);
    due.forEach(({ run }) => run());
  });
  return { later: (seconds, run) => void waiting.push({ left: seconds, run }), clear: () => (waiting = []) };
}

/** 방 모델에서 따로 만든 부분을 주어진 축을 중심으로 돌리고 옮길 수 있게 묶는다. */
export function pivot(area: Area, node: Object3D, x: number, y: number, z: number): Group {
  const holder = new Group();
  holder.position.set(x, y, z);
  area.group.add(holder, node);
  area.group.updateWorldMatrix(true, true);
  holder.attach(node);
  return holder;
}
