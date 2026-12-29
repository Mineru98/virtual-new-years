import { AdditiveBlending, BackSide, BufferAttribute, BufferGeometry, CircleGeometry, Color, LineSegments, Mesh, Points, ShaderMaterial, SphereGeometry, TorusGeometry, MeshBasicMaterial, type Object3D } from 'three';
import { firstLight } from '../../core/songs';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { seeded } from '../../world/noise';
import type { Area } from '../area';
import { pivot, timeline } from '../decor';

const N = Math.PI;
const E = Math.PI / 2;
const W = -Math.PI / 2;
const BASE = 2.6;
const R = 6.36;
const FLAT = 0.64;
const END = '#include <tonemapping_fragment>\n#include <colorspace_fragment>';

/** 천장의 한 점. az는 북쪽에서 오른쪽으로 도는 각도, alt는 높이(모두 도). */
const over = (az: number, alt: number, r = R): [number, number, number] => {
  const a = (az * Math.PI) / 180;
  const b = (alt * Math.PI) / 180;
  return [Math.sin(a) * Math.cos(b) * r, BASE + Math.sin(b) * r * FLAT, -Math.cos(a) * Math.cos(b) * r];
};

interface Figure { az: number; alt: number; stars: [number, number, number][]; lines: [number, number][] }
/** 겨울 하늘의 별자리. 실제 별의 자리를 조금 단순하게 옮겼다. */
const figures: Record<string, Figure> = {
  오리온자리: { az: 0, alt: 40, stars: [[-6, 11, 2.2], [5, 9.5, 1.6], [-2, -1, 1.7], [0, 0, 1.7], [2, 1.2, 1.6], [-4.4, -11, 1.5], [6, -10, 2.3], [-0.4, 14.5, 1.1]], lines: [[0, 1], [0, 2], [1, 4], [2, 3], [3, 4], [2, 5], [4, 6], [0, 7], [1, 7]] },
  황소자리: { az: 33, alt: 54, stars: [[0, 0, 2.2], [3.4, -2.4, 1.3], [4.2, 0.4, 1.2], [2.4, 1.8, 1.1], [-15, 8, 1.7], [-16, 1, 1.3], [12, 6, 1], [12.8, 6.8, 1.1], [11.4, 7, 0.9], [12.4, 5.2, 0.9], [13.4, 5.8, 0.8]], lines: [[0, 1], [1, 2], [2, 3], [3, 4], [0, 5], [6, 7]] },
  쌍둥이자리: { az: -36, alt: 52, stars: [[2, 11, 1.8], [-3, 9, 2], [7, 3, 1.3], [11, 0, 1.3], [1, 0, 1.2], [8, -7, 1.6], [4.6, -3.6, 1]], lines: [[0, 1], [0, 2], [2, 3], [1, 4], [4, 6], [6, 5]] },
  큰개자리: { az: -30, alt: 19, stars: [[0, 6, 3], [5.6, 4.4, 1.5], [-5, -5, 1.6], [-1.6, -7, 1.7], [-9, -7, 1.3], [-3.4, 9, 1]], lines: [[1, 0], [0, 2], [2, 3], [2, 4], [0, 5]] },
  우리자리: { az: 2, alt: 32, stars: [[0, -9, 1.7], [-8, 0, 1.7], [-8.6, 5.4, 1.7], [-4.6, 8.6, 1.7], [0, 4.6, 2.2], [4.6, 8.6, 1.7], [8.6, 5.4, 1.7], [8, 0, 1.7]], lines: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 0]] },
};

/** 별 언덕 천문대 안: 큰 망원경, 천장의 별자리, 별똥별, 달 표면 */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('room-dome');
  const part = (name: string) => nodes.get(name) as Object3D;
  area.group.add(...['dome', 'steps'].map(part));
  const { sound } = area.stage;
  const { choose, timing, quiz, trace, write } = games(sound);
  const { later, clear } = timeline(area);

  area.arrive = [0, 4.5, N];
  area.walk = [[-4.4, 4.4, -4.4, 5.2], [-5.6, 5.6, -2.4, 2.4]];
  area.cage = [[-4.5, 4.5, -4.5, 5.6, 4.6], [-5.9, 5.9, -2.6, 2.6, 4.2]];
  area.post(0, -2.6, 1.5);
  area.post(4.0, 0.6, 1.9);
  area.box(0, 1.55, 1.0, 0.95);
  area.box(-4.6, 0.6, 0.5, 0.95);
  area.box(-4.5, -3.55, 1.0, 0.3, 0.9);
  for (const [x, z, r] of [[-3.85, 0.15, 0.2], [-3.85, 1.05, 0.2], [4.2, -3.9, 0.35], [-3.6, 4.3, 0.3]]) area.post(x, z, r);

  // 천장
  const sky = { uTime: { value: 0 }, uShow: { value: 0 }, uOpen: { value: 0 }, uFall: { value: 0 }, uSize: { value: 1 } };
  const dome = new Mesh(new SphereGeometry(R + 0.1, 44, 14, 0, Math.PI * 2, 0, Math.PI / 2), new ShaderMaterial({
    side: BackSide,
    uniforms: sky,
    vertexShader: 'varying vec3 vWay; void main() { vWay = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec3 vWay; uniform float uTime, uShow, uOpen;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.98, 78.23))) * 43758.5); }
float noise(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + 1.0), f.x), f.y); }
void main() {
  vec3 d = normalize(vWay); float az = atan(d.x, -d.z);
  float rib = smoothstep(0.985, 1.0, abs(cos(az * 12.0))) * (1.0 - smoothstep(0.9, 1.0, d.y));
  float ring = smoothstep(0.02, 0.0, abs(d.y - 0.5)) * 0.6;
  vec3 paint = mix(vec3(0.24, 0.3, 0.46), vec3(0.05, 0.07, 0.17), smoothstep(0.0, 0.9, d.y)) * (1.0 + 0.45 * rib + 0.3 * ring);
  paint += vec3(0.5, 0.3, 0.14) * pow(1.0 - d.y, 6.0) * 0.5;
  vec3 night = mix(vec3(0.075, 0.09, 0.2), vec3(0.012, 0.016, 0.05), smoothstep(0.0, 0.8, d.y));
  float band = exp(-pow(dot(d, normalize(vec3(0.75, 0.5, 0.45))) * 3.4, 2.0));
  float cloud = noise(d.xz * 5.0 + d.y * 3.0) * 0.6 + noise(d.xz * 13.0) * 0.4;
  night += vec3(0.16, 0.15, 0.24) * band * smoothstep(0.25, 0.9, cloud);
  vec3 color = mix(paint, night, uShow);
  float slit = smoothstep(0.02, 0.0, abs(d.x) - 0.17 * uOpen) * smoothstep(0.1, 0.12, d.y) * step(d.z, 0.25) * step(0.01, uOpen);
  vec2 cell = floor(vec2(d.x, d.y) * 46.0); float star = step(0.93, hash(cell)) * smoothstep(0.4, 0.05, length(fract(vec2(d.x, d.y) * 46.0) - 0.5));
  color = mix(color, vec3(0.03, 0.05, 0.13) + star * (0.7 + 0.3 * sin(uTime * 2.0 + cell.x)), slit * (1.0 - uShow * 0.6));
  color += vec3(0.75, 0.58, 0.28) * smoothstep(0.018, 0.0, abs(abs(d.x) - 0.17 * uOpen)) * step(0.1, d.y) * step(d.z, 0.25) * step(0.05, uOpen) * 0.5 * (1.0 - uShow);
  gl_FragColor = vec4(color * mix(0.34, 0.2, uShow), 1.0);
  ${END}
}`,
  }));
  dome.scale.y = FLAT;
  area.put(dome, 0, BASE, 0);

  const starDust = (list: { at: number[]; size: number; phase: number; tint: string }[], level: { value: number }): Points => {
    const geometry = new BufferGeometry();
    const tint = new Color();
    geometry.setAttribute('position', new BufferAttribute(new Float32Array(list.flatMap((star) => star.at)), 3));
    geometry.setAttribute('seed', new BufferAttribute(new Float32Array(list.flatMap((star) => [star.size, star.phase])), 2));
    geometry.setAttribute('color', new BufferAttribute(new Float32Array(list.flatMap((star) => { tint.set(star.tint); return [tint.r, tint.g, tint.b]; })), 3));
    const points = new Points(geometry, new ShaderMaterial({
      transparent: true, depthWrite: false, blending: AdditiveBlending, uniforms: { uTime: sky.uTime, uSize: sky.uSize, uLevel: level },
      vertexShader: 'attribute vec2 seed; attribute vec3 color; varying vec3 vColor; uniform float uTime, uSize, uLevel; void main() { vec4 at = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * at; gl_PointSize = max(1.6, seed.x * uSize * 0.055 / -at.z); vColor = color * uLevel * (0.75 + 0.25 * sin(uTime * (1.0 + seed.y * 2.0) + seed.y * 40.0)); }',
      fragmentShader: `varying vec3 vColor; void main() { float q = length(gl_PointCoord * 2.0 - 1.0); float a = smoothstep(1.0, 0.0, q); gl_FragColor = vec4(vColor * (a * a + smoothstep(0.35, 0.1, q)), 1.0); 
${END}
}`,
    }));
    points.frustumCulled = false;
    points.renderOrder = 4;
    area.group.add(points);
    return points;
  };
  const random = seeded(8);
  starDust(Array.from({ length: 460 }, (_, k) => ({ at: over(random() * 360, 3 + Math.asin(random() * 0.98) * 57.3), size: 0.35 + random() ** 3 * 1.1, phase: random(), tint: ['#cfdcff', '#ffffff', '#ffe6c4'][k % 3] })), sky.uShow);

  // 별자리는 고르면 선이 이어진다
  const drawn = Object.fromEntries(Object.entries(figures).map(([name, { az, alt, stars, lines }]) => {
    const at = stars.map(([x, y]) => over(az + x / Math.cos((alt * Math.PI) / 180), alt + y, R - 0.06));
    const level = { value: 0 };
    starDust(stars.map(([, , size], k) => ({ at: at[k], size: size * 1.35, phase: k * 0.13, tint: name === '우리자리' ? '#ffc0cc' : k === 0 && name !== '큰개자리' ? '#ffd0a0' : '#e4ecff' })), level);
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', new BufferAttribute(new Float32Array(lines.flatMap(([a, b]) => [...at[a], ...at[b]])), 3));
    const line = new LineSegments(geometry, new MeshBasicMaterial({ color: name === '우리자리' ? '#ff9ab0' : '#9ab8ff', transparent: true, opacity: 0, blending: AdditiveBlending, depthWrite: false }) as never);
    line.frustumCulled = false;
    line.renderOrder = 4;
    area.group.add(line);
    return [name, { level, line, stars: name === '우리자리' ? 0 : 1, on: 0, count: lines.length * 2 }];
  }));
  const names = Object.fromEntries(Object.entries(figures).map(([name, { az, alt }]) => {
    const board = area.canvas(2.6, 0.5, () => {}, { clear: true, glow: true, detail: 200 });
    board.mesh.visible = false;
    const [x, y, z] = over(az, alt - 15, R - 0.5);
    board.mesh.position.set(x, y, z);
    board.mesh.lookAt(0, 1.4, 1.5);
    area.group.add(board.mesh);
    return [name, board];
  }));
  const reveal = (name: string, title = name) => {
    drawn[name].on = 1;
    names[name].mesh.visible = true;
    names[name].redraw((c, w, h) => {
      c.fillStyle = '#dfe8ff';
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      let size = h * 0.66;
      do c.font = `${size}px 'Nanum Pen Script', cursive`; while (c.measureText(title).width > w * 0.94 && (size -= 2) > 8);
      c.fillText(title, w / 2, h / 2);
    });
  };
  const hide = () => {
    for (const figure of Object.values(drawn)) figure.on = 0;
    for (const board of Object.values(names)) board.mesh.visible = false;
  };

  // 별똥별
  const streak = new BufferGeometry();
  const corners: number[] = [];
  const from: number[] = [];
  const to: number[] = [];
  const COUNT = 14;
  for (let k = 0; k < COUNT; k++) {
    const az = -34 + random() * 68;
    const alt = 36 + random() * 26;
    const a = over(az, alt, R - 0.15);
    const b = over(az + (random() - 0.3) * 40, alt - 20 - random() * 14, R - 0.15);
    for (const [tail, side] of [[0, -1], [0, 1], [1, 1], [0, -1], [1, 1], [1, -1]]) {
      corners.push(tail, side, k / COUNT);
      from.push(...a);
      to.push(...b);
    }
  }
  streak.setAttribute('position', new BufferAttribute(new Float32Array(from), 3));
  streak.setAttribute('goal', new BufferAttribute(new Float32Array(to), 3));
  streak.setAttribute('corner', new BufferAttribute(new Float32Array(corners), 3));
  const meteors = new Mesh(streak, new ShaderMaterial({
    transparent: true, depthWrite: false, depthTest: false, blending: AdditiveBlending, uniforms: sky,
    vertexShader: `attribute vec3 goal, corner; uniform float uTime, uFall; varying vec2 vAt;
void main() {
  float t = fract(uTime * 0.085 + corner.z); float k = t / 0.12;
  float live = step(k, 1.0) * uFall;
  float head = clamp(k * 1.25 - corner.x * 0.4, 0.0, 1.0);
  vec3 p = mix(position, goal, head);
  vec4 at = modelViewMatrix * vec4(p, 1.0); vec4 way = modelViewMatrix * vec4(goal - position, 0.0);
  at.xyz += normalize(cross(way.xyz, at.xyz)) * corner.y * 0.05 * live;
  vAt = vec2(corner.y, (1.0 - corner.x) * live * sin(min(k, 1.0) * 3.1416));
  gl_Position = live > 0.01 ? projectionMatrix * at : vec4(2.0, 2.0, 2.0, 1.0);
}`,
    fragmentShader: `varying vec2 vAt; void main() { gl_FragColor = vec4(vec3(0.85, 0.92, 1.0) * vAt.y * vAt.y * (1.0 - abs(vAt.x)) * 2.4, 1.0); 
${END}
}`,
  }));
  meteors.frustumCulled = false;
  meteors.renderOrder = 5;
  area.group.add(meteors);

  // 망원경이 보는 것을 비추는 둥근 창
  const seen = { uKind: { value: 0 }, uLevel: { value: 0 }, uTime: sky.uTime };
  const lens = new Mesh(new CircleGeometry(1.25, 48), new ShaderMaterial({
    uniforms: seen, transparent: true,
    vertexShader: 'varying vec2 vAt; void main() { vAt = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec2 vAt; uniform float uKind, uLevel, uTime;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.98, 78.23))) * 43758.5); }
float noise(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + 1.0), f.x), f.y); }
vec3 jupiter(vec2 p, out float mask) {
  float r = 0.44; float q = length(p) / r; mask = smoothstep(1.0, 0.97, q); vec3 n = vec3(p / r, sqrt(max(0.0, 1.0 - q * q)));
  float x = asin(clamp(n.x / max(0.05, sqrt(1.0 - n.y * n.y)), -1.0, 1.0)) + uTime * 0.12;
  float wave = noise(vec2(x * 5.0, n.y * 16.0)) * 0.05; float b = sin((n.y + wave) * 21.0) * 0.5 + 0.5;
  vec3 c = mix(vec3(0.62, 0.36, 0.22), vec3(0.95, 0.84, 0.68), b); c = mix(c, vec3(0.8, 0.6, 0.44), smoothstep(0.55, 0.95, abs(n.y)));
  float spot = length((vec2(mod(x + 1.6, 3.2) - 1.6, n.y + 0.34)) * vec2(1.0, 1.9)); c = mix(c, vec3(0.78, 0.28, 0.16), smoothstep(0.2, 0.13, spot));
  return c * (0.18 + 0.95 * max(0.0, dot(n, normalize(vec3(0.35, 0.2, 0.9)))));
}
vec3 mars(vec2 p, out float mask) {
  float r = 0.38; float q = length(p) / r; mask = smoothstep(1.0, 0.965, q); vec3 n = vec3(p / r, sqrt(max(0.0, 1.0 - q * q)));
  float x = atan(n.x, n.z) + uTime * 0.08; float dark = noise(vec2(x * 2.4, n.y * 3.4)) * 0.6 + noise(vec2(x * 6.0, n.y * 8.0)) * 0.4;
  vec3 c = mix(vec3(0.86, 0.42, 0.2), vec3(0.42, 0.2, 0.14), smoothstep(0.45, 0.72, dark)); c = mix(c, vec3(0.97, 0.95, 0.92), smoothstep(0.84, 0.9, n.y + dark * 0.06));
  return c * (0.15 + 1.0 * max(0.0, dot(n, normalize(vec3(-0.4, 0.25, 0.85)))));
}
void main() {
  float edge = length(vAt); vec2 cell = floor(vAt * 16.0);
  vec3 color = vec3(0.008, 0.012, 0.03) + step(0.95, hash(cell)) * smoothstep(0.35, 0.0, length(fract(vAt * 16.0) - 0.5)) * 0.6;
  vec2 shake = vec2(sin(uTime * 1.3), cos(uTime * 1.7)) * 0.012; float mask = 0.0; vec3 disc;
  if (uKind > 0.5 && uKind < 1.5) {
    disc = jupiter(vAt + shake, mask);
    for (int i = 0; i < 4; i++) { float f = float(i); vec2 at = vec2(cos(uTime * (0.1 - f * 0.02) + f * 2.1) * (0.58 + f * 0.1), 0.04 * sin(f * 3.0)); color += vec3(1.0, 0.95, 0.85) * smoothstep(0.026, 0.012, length(vAt + shake - at)); }
    color = mix(color, disc, mask);
  } else if (uKind > 1.5) { disc = mars(vAt + shake, mask); color = mix(color, disc, mask); }
  color *= smoothstep(1.0, 0.8, edge);
  gl_FragColor = vec4(color * color * 0.75, uLevel);
  ${END}
}`,
  }));
  const [lx, ly, lz] = over(27, 24, R - 1.0);
  lens.position.set(lx, ly, lz);
  lens.lookAt(-0.6, 1.5, 1.2);
  const rim = new Mesh(new TorusGeometry(1.27, 0.045, 8, 48), new MeshBasicMaterial({ color: '#c9a24a', transparent: true }));
  rim.position.copy(lens.position);
  rim.quaternion.copy(lens.quaternion);
  lens.renderOrder = 6;
  rim.renderOrder = 6;
  area.group.add(lens, rim);

  const tube = pivot(area, part('tube'), 0, 1.72, -2.6);
  tube.rotation.order = 'YXZ';
  const aim = { yaw: 0, pitch: 0.32 };
  let open = 0;
  let show = 0;
  let fall = 0;
  let lensOn = 0;
  const lensView = { eye: [-1.5, 1.35, 0.9], look: [1.9, 2.9, -4.2] } as const;
  area.doing({
    id: 'dome/planets',
    label: '큰 망원경으로 행성 찾기',
    at: [0, 0, -0.75],
    reach: 1.6,
    places: [
      { at: [0.46, 0.18, -1.3], heading: W + 0.5 },
      { at: [-0.46, 0.18, -1.3], heading: E - 0.5 },
    ],
    view: { eye: [2.2, 1.7, 0.4], look: [-0.1, 1.45, -2.0] },
    line: '손잡이를 돌리면 이 큰 망원경이 스르르 움직여요.',
    steps: [
      { label: '지붕 열기', line: '드르륵. 지붕 틈으로 진짜 밤하늘이 들어왔어요.', clip: 'pull', sound: 'door', wait: 3.4, view: { eye: [1.2, 1.2, 1.4], look: [-0.1, 2.9, -3.4] }, run: () => { open = 1; area.dim(0.5, 2); } },
      { label: '목성 겨누기', game: timing({ title: '목성 겨누기', guide: '하얗고 가장 밝은 점이 가운데 올 때 멈춰요.', button: '멈춰!', rounds: 2, pace: 1.8 }), line: '줄무늬가 보여요! 옆에 붙은 점 넷은 목성의 달이에요.', clip: 'push', sound: 'sparkle', wait: 5, view: lensView, run: () => { Object.assign(aim, { yaw: -0.4, pitch: 0.62 }); seen.uKind.value = 1; lensOn = 1; } },
      { label: '화성 겨누기', game: timing({ title: '화성 겨누기', guide: '이번엔 붉은 점이에요. 조금 더 빨라요.', button: '멈춰!', rounds: 2, pace: 1.4 }), line: '붉은 구슬 같아요. 꼭대기의 하얀 건 얼음이래요.', clip: 'push', sound: 'sparkle', wait: 5, view: lensView, run: () => { Object.assign(aim, { yaw: 0.42, pitch: 0.48 }); seen.uKind.value = 2; } },
      { label: '하나씩 나눠 갖기', game: choose('어느 별을 선물할까요?', [{ name: '목성', note: '가장 크고 든든한 별', color: '#d8a878' }, { name: '화성', note: '가장 붉고 뜨거운 별', color: '#d86a3a' }]), line: (result) => `“${josa(result, '은/는')} 이제 네 거야.” 등기는 못 해 줘요.`, hearts: true, clip: 'heart-left', wait: 2.6, view: { eye: [0.1, 1.55, 0.6], look: [0, 1.2, -2.2] } },
    ],
    finish: '집에 가는 길에도 그 별이 따라왔어요.',
    reset: () => {
      open = 0;
      lensOn = 0;
      Object.assign(aim, { yaw: 0, pitch: 0.32 });
      area.dim(1, 1);
    },
  });

  const seats = [
    { at: [0.55, 0.38, 1.45], heading: N, clip: 'sit' },
    { at: [-0.55, 0.38, 1.45], heading: N, clip: 'sit' },
  ] as const;
  const up = { eye: [0, 1.5, 4.5], look: [0, 3.5, -4.0], still: true } as const;
  const faces = { eye: [0.6, 1.0, -0.6], look: [0, 1.15, 1.8] } as const;
  area.doing({
    id: 'dome/planetarium',
    label: '누워서 겨울 별자리 보기',
    at: [1.6, 0, 1.6],
    reach: 1.7,
    places: [seats[0], seats[1]],
    view: faces,
    line: '의자가 뒤로 스르르 넘어가요. 천장이 온통 하늘이에요.',
    steps: [
      { label: '불 끄기', line: '하나, 둘, 셋. 천장에 별이 쏟아져 나왔어요.', sound: 'tick', wait: 3.6, view: up, run: () => { show = 1; area.dim(0.12, 2); sound.play(firstLight); } },
      { label: '오리온자리 잇기', game: trace('오리온자리 잇기', '별과 별 사이를 손가락으로 이어요.', '다 이었어요', (t) => {
        const path = [[0.28, 0.12], [0.4, 0.5], [0.3, 0.88], [0.72, 0.84], [0.6, 0.46], [0.7, 0.16], [0.28, 0.12]];
        const at = Math.min(5.999, t * 6);
        const k = Math.floor(at);
        return [path[k][0] + (path[k + 1][0] - path[k][0]) * (at - k), path[k][1] + (path[k + 1][1] - path[k][1]) * (at - k)];
      }, '#9ab8ff'), line: '허리띠 별 셋이 나란해요. 겨울 하늘의 사냥꾼이래요.', sound: 'sparkle', wait: 3.4, view: up, run: () => reveal('오리온자리') },
      { label: '다음 별자리 고르기', game: choose('어느 별자리를 이을까요?', [{ name: '황소자리', note: '붉은 눈이 반짝여요', color: '#ffb08a' }, { name: '쌍둥이자리', note: '머리 별 둘이 꼭 붙어 있어요', color: '#c8d8ff' }, { name: '큰개자리', note: '밤하늘에서 가장 밝은 별', color: '#ffffff' }]), line: (result) => `${josa(result, '이/가')} 떠올랐어요. 이야기는 귓속말로.`, sound: 'sparkle', wait: 3.6, view: up, run: (result) => { for (const name of ['황소자리', '쌍둥이자리', '큰개자리']) if (name === result || !(result in figures)) reveal(name); } },
      { label: '우리 별자리 만들기', game: write('새 별자리의 이름은?', '하늘에 띄우기'), line: (result) => `세상에 없던 별자리, 「${result}」!`, hearts: true, sound: 'cheer', wait: 4, view: up, run: (result) => { hide(); reveal('우리자리', result || '우리자리'); } },
    ],
    finish: '불이 켜졌는데도 한참 천장을 봤어요.',
    reset: () => {
      show = 0;
      hide();
      area.dim(1, 1.6);
      sound.play(null);
    },
  });

  area.doing({
    id: 'dome/meteor',
    label: '별똥별 세기',
    at: [-1.6, 0, 1.6],
    reach: 1.7,
    places: [seats[0], seats[1]],
    view: faces,
    line: '새해 첫 주에는 별똥별이 유난히 많대요.',
    steps: [
      { label: '담요 덮고 기다리기', line: '눈이 어둠에 익숙해질 때까지 가만히.', sound: 'whoosh', wait: 3, view: up, run: () => { show = 1; area.dim(0.1, 2); later(1.5, () => { fall = 1; }); } },
      { label: '떨어질 때마다 세기', game: timing({ title: '별똥별 세기', guide: '별이 휙 지나가는 순간에 눌러요.', button: '봤다!', rounds: 5, pace: 1.3 }), line: (result) => `${result.split('/')[0]}개를 셌어요. 한 개는 서로 자기가 먼저 봤대요.`, sound: 'sparkle', wait: 5, view: up },
      { label: '소원 빌기', game: write('사라지기 전에, 소원 하나', '별에 싣기'), line: '빠르게 세 번 말하면 이루어진대요.', clip: 'reach', hearts: true, wait: 4, view: { eye: [0, 1.25, 3.7], look: [0, 3.3, -3.2], still: true } },
    ],
    finish: '소원은 말하지 않고 손만 꼭 잡았어요.',
    reset: () => {
      show = 0;
      fall = 0;
      clear();
      area.dim(1, 1.6);
    },
  });

  const steps = part('steps');
  steps.visible = false;
  const flash = area.lamp(2.2, 1.9, 2.4, { color: '#ffffff', power: 0, reach: 9, always: true });
  let glare = 0;
  area.doing({
    id: 'dome/moon',
    label: '달 표면 걸어 보기',
    at: [2.4, 0, 2.2],
    reach: 1.6,
    places: [
      { at: [4.3, 0.18, 0.95], heading: W + 0.6, clip: 'idle' },
      { at: [3.55, 0.18, 0.45], heading: W + 0.9, clip: 'idle' },
    ],
    view: { eye: [1.9, 1.55, 2.6], look: [4.2, 1.05, 0.3] },
    line: '여기서부터는 달이에요. 숨은 쉬어도 된대요.',
    steps: [
      { label: '달 퀴즈 풀기', game: quiz({ title: '달 여행 준비', questions: [{ text: '달에서 몸무게는 얼마나 될까요?', options: ['6분의 1쯤', '똑같아요'] }, { text: '달에서는 낮에도 하늘이 무슨 색일까요?', options: ['까만색', '파란색'] }, { text: '달은 지구를 며칠에 한 바퀴 돌까요?', options: ['약 27일', '하루'] }] }), line: '정답은 6분의 1쯤, 까만색, 약 27일이에요.', sound: 'ornament', wait: 2.4 },
      { label: '높이 뛰기', game: timing({ title: '달에서 높이 뛰기', guide: '가장 웅크렸을 때 눌러요.', button: '폴짝', rounds: 3, pace: 1.3 }), line: '붕 떠서 한참 만에 내려왔어요. 마음만은요.', clip: 'cheer', sound: 'whoosh', wait: 2 },
      { label: '첫 발자국 찍기', line: '꾹. 여섯 걸음이 나란히 남았어요.', clip: 'walk', sound: 'thud', wait: 2.8, view: { eye: [2.7, 1.5, 2.4], look: [3.8, 0.25, 0.8], still: true }, run: () => { steps.visible = true; } },
      { label: '지구를 배경으로 사진 찍기', line: '찰칵! 저 파란 별에 우리 집이 있어요.', clip: 'wave', sound: 'click', hearts: true, wait: 2.6, view: { eye: [2.5, 1.2, 1.9], look: [4.4, 1.35, -0.1] }, run: () => { glare = 1; } },
    ],
    finish: '달에 다녀온 사람은 이제 열네 명이에요.',
    reset: () => (steps.visible = false),
  });

  area.bench({ id: 'dome-map', label: '별 지도 펴 놓고 이야기하기', seats: [[-3.85, 0.15], [-3.85, 1.05]], y: 0.47, heading: W, distance: 3 });
  const toward = (value: number, goal: number, dt: number, rate: number) => value + (goal - value) * Math.min(1, dt * rate);
  area.onUpdate((dt, time) => {
    sky.uTime.value = time;
    sky.uSize.value = window.innerHeight * Math.min(2, window.devicePixelRatio);
    sky.uShow.value = toward(sky.uShow.value, show, dt, 1.2);
    sky.uOpen.value = toward(sky.uOpen.value, open, dt, 1);
    sky.uFall.value = toward(sky.uFall.value, fall, dt, 2);
    seen.uLevel.value = toward(seen.uLevel.value, lensOn, dt, 2.4);
    lens.visible = rim.visible = seen.uLevel.value > 0.02;
    rim.material.opacity = seen.uLevel.value;
    tube.rotation.y = toward(tube.rotation.y, aim.yaw, dt, 1.4);
    tube.rotation.x = toward(tube.rotation.x, aim.pitch, dt, 1.4);
    glare = Math.max(0, glare - dt * 3.2);
    flash.power = 40 * glare * glare;
    for (const figure of Object.values(drawn)) {
      figure.level.value = toward(figure.level.value, Math.max(figure.stars, figure.on) * sky.uShow.value, dt, 3);
      const material = figure.line.material as unknown as MeshBasicMaterial;
      material.opacity = toward(material.opacity, figure.on * sky.uShow.value * 0.75, dt, 1.4);
      figure.line.visible = material.opacity > 0.01;
    }
  });
};
