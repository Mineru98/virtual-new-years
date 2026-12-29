import { AdditiveBlending, BufferAttribute, BufferGeometry, Color, Points, ShaderMaterial } from 'three';
import { outputChunk } from '../../world/air';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { seeded } from '../../world/noise';
import { bulbs, crowd, glimmer, timeline } from '../decor';
import { Shape } from '../plants';
import { show } from '../scape';
import { E, fullMoon, N, stroll, type Outside } from './ground';

export const FIELD = [54, 64] as const;
export const GARDEN = [-16, -46] as const;

/** 드론이 그리는 그림. 글자와 그림을 작은 칸에 그려서 켜진 칸을 드론의 자리로 쓴다. */
function formation(count: number, paint: (c: CanvasRenderingContext2D, w: number, h: number) => void, seed: number): Float32Array {
  const canvas = document.createElement('canvas');
  canvas.width = 120;
  canvas.height = 72;
  const c = canvas.getContext('2d') as CanvasRenderingContext2D;
  c.fillStyle = '#fff';
  c.strokeStyle = '#fff';
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  paint(c, 120, 72);
  const { data } = c.getImageData(0, 0, 120, 72);
  const lit: [number, number][] = [];
  for (let y = 0; y < 72; y++) for (let x = 0; x < 120; x++) if (data[(y * 120 + x) * 4 + 3] > 120) lit.push([x, y]);
  const random = seeded(seed);
  const at = new Float32Array(count * 3);
  for (let k = 0; k < count; k++) {
    const [x, y] = lit[Math.floor(((k + random() * 0.6) / count) * lit.length) % lit.length] ?? [60, 36];
    // 바다 쪽(+x)을 보는 화면이라 그림의 가로는 z가 된다.
    at.set([(random() - 0.5) * 1.6, 40 - y * 0.42 + (random() - 0.5) * 0.12, (x - 60) * 0.42 + (random() - 0.5) * 0.12], k * 3);
  }
  return at;
}

/** 밤에 어울리는 일: 달집태우기, 드론쇼, 빛 정원 */
export async function night(out: Outside): Promise<void> {
  const { area, g, zone } = out;
  const { stage } = area;
  const { sound, world } = stage;
  const { prop } = world.materials;
  const { choose, timing, write } = games(sound);
  const { later, clear } = timeline(area);

  // 달집
  const [mx, mz] = FIELD;
  const my = g(mx, mz);
  const pyre = new Shape();
  // 짚단을 네 겹으로 둘러 쌓는다.
  for (const [y, low, high, tall] of [[0, 1.95, 1.4, 1.6], [1.35, 1.62, 1.0, 1.55], [2.65, 1.22, 0.58, 1.5], [3.9, 0.8, 0.06, 1.7]]) pyre.cone([mx, my + y, mz], low, high, tall, 30, (up, side) => ['#d2ad63', '#b48c46', '#c49c52'][Math.floor(side * 30) % 3 ^ (up > 0.5 ? 1 : 0)] ?? '#b48c46', 'grass', 0.05);
  pyre.box([mx + 1.72, my, mz], [0.3, 1.25, 0.75], '#3a2a1c', 'none');
  for (let k = 0; k < 12; k++) {
    const a = (k / 12) * N * 2;
    pyre.box([mx + Math.cos(a) * 1.4, my, mz + Math.sin(a) * 1.4], [0.09, 3.6, 0.09], '#4f7a3f', 'bark', a).ball([mx + Math.cos(a) * 1.05, my + 2.3 + 0.2 * (k % 3), mz + Math.sin(a) * 1.05], 0.34, 0.7, () => ['#3f7040', '#4f8248'][k % 2], 'grass', 4, 7, 0.2);
  }
  pyre.box([mx, my + 3.5, mz], [2.3, 0.06, 0.06], '#d8b46a', 'none', 0.7).box([mx, my + 2.9, mz], [2.9, 0.06, 0.06], '#d8b46a', 'none', 0.7);
  const papers = new Shape();
  for (let k = 0; k < 26; k++) {
    const a = (k / 26) * N * 2;
    papers.box([mx + Math.cos(a) * 1.72, my + 1.0 + 0.3 * (k % 4), mz + Math.sin(a) * 1.72], [0.03, 0.42, 0.13], ['#ffffff', '#ffd9d9', '#fff0b8', '#d9ecff'][k % 4], 'fabric', -a);
  }
  zone(mx, mz, 200, () => {
    show(area, pyre);
    show(area, papers);
  });
  area.post(mx, mz, 2.1);
  const fires = [[-1.75, 0.2, 0.9, 2.1], [-1.9, 0.1, -0.7, 2.4], [-0.4, 0.2, 1.9, 2.2], [1.1, 0.2, 1.4, 2], [-0.5, 0.2, -1.8, 2], [-1.25, 1.9, 0.3, 2.6], [-0.75, 3.1, -0.4, 2.6], [0.1, 4.6, 0.1, 3.4]].map(([x, y, z, size]) => ({ fire: area.fire(mx + x, my + y, mz + z, 0.01), size }));
  const embers = glimmer(area, [mx, my + 4.5, mz], 3.4, 60, ['#ffb35a', '#ff7a3a', '#ffd89a'], 0.12);
  embers.visible = false;
  const glow = area.lamp(mx, my + 2.6, mz, { color: '#ff8a3c', power: 0, reach: 24, flicker: true, always: true });
  const smoke = area.steam([[mx, my + 5.2, mz, 2.2]]);
  smoke.visible = false;
  const moon = fullMoon(out, mx + 200, my + 62, mz - 34, 70);
  let burning = false;
  let dancing = 0;
  let turn = 0;
  const ring = Array.from({ length: 15 }, (_, k): [number, number, number, number] => {
    const a = N + 0.62 + (k / 14) * (N * 2 - 1.24);
    return [Math.cos(a) * 6.3, 0, Math.sin(a) * 6.3, -a - N / 2];
  });
  const circle = crowd(area, ring, { hats: true, bounce: 0.05, beat: 1.3, seed: 8, coats: ['#f4efe4', '#c8456a', '#3f7a9a', '#e8b84a', '#6a9a6a'] });
  circle.position.set(mx, my, mz);
  const front = { eye: [mx - 6.6, my + 1.7, mz + 1.5], look: [mx - 0.4, my + 2.3, mz - 0.2] } as const;
  area.doing({
    id: 'moonfire',
    label: '달집에 소원 태우기',
    at: [mx - 3.4, my, mz],
    reach: 2.2,
    places: [
      { at: [mx - 3.3, my, mz + 0.4], heading: E },
      { at: [mx - 3.3, my, mz - 0.4], heading: E },
    ],
    view: { eye: [mx - 5.6, my + 1.55, mz + 2.5], look: [mx - 2.7, my + 1.35, mz - 0.4] },
    line: '짚과 소나무로 쌓은 집채만 한 달집이에요. 문은 달이 뜨는 쪽을 봐요.',
    steps: [
      { label: '소원지 묶기', game: write('달집에 묶을 소원', '새끼줄에 묶기'), line: '하얀 종이들 사이에 우리 소원도 하나 끼웠어요.', clip: 'reach', wait: 2 },
      { label: '달이 뜨면 불 놓기', line: '“달 떴다!” 불길이 하늘로 솟구쳐요. 탁, 타닥!', sound: 'thud', wait: 6, view: front, run: () => { stage.setClock(18 * 60 + 40, 0.6); burning = true; later(1.6, () => (moon.visible = true)); } },
      { label: '손잡고 강강술래 돌기', game: timing({ title: '강강술래', guide: '발을 맞춰 한 걸음씩 돌아요.', button: '강강술래!', rounds: 4, pace: 1.1 }), line: '모르는 사람들과 손을 잡고 크게, 더 크게 돌아요.', clip: 'cheer', sound: 'cheer', wait: 5, view: { eye: [mx - 9.8, my + 4.6, mz + 7.4], look: [mx, my + 2.0, mz] }, run: () => (dancing = 1) },
      { label: '타는 소원 바라보기', line: '묵은 걱정은 다 타고, 소원만 연기를 타고 올라가요.', hearts: true, wait: 4, run: () => { dancing = 0; turn = 0; }, view: { eye: [mx - 5.7, my + 1.35, mz - 1.4], look: [mx - 1.2, my + 2.2, mz + 0.4] } },
    ],
    finish: '옷에 밴 연기 냄새까지 좋았어요.',
    reset: () => {
      burning = false;
      moon.visible = false;
      dancing = 0;
    },
  });

  // 드론쇼
  const COUNT = 900;
  const heart = (c: CanvasRenderingContext2D, x: number, y: number, r: number) => {
    c.beginPath();
    for (let k = 0; k <= 60; k++) {
      const t = (k / 60) * N * 2;
      c.lineTo(x + (16 * Math.sin(t) ** 3 * r) / 16, y - ((13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t)) * r) / 16);
    }
    c.fill();
  };
  const shapes: Record<string, Float32Array> = {
    땅: new Float32Array(COUNT * 3).map((_, k) => (k % 3 === 0 ? ((k / 3) % 30) * 0.7 - 10 : k % 3 === 1 ? 0 : Math.floor(k / 90) * 0.7 - 10)),
    2027: formation(COUNT, (c, w, h) => { c.font = '900 50px sans-serif'; c.fillText('2027', w / 2, h / 2 + 2); }, 3),
    양: formation(COUNT, (c, w, h) => {
      for (let k = 0; k < 9; k++) { c.beginPath(); c.arc(w / 2 - 4 + Math.cos(k * 0.7) * 17, h / 2 - 2 + Math.sin(k * 0.7) * 10, 10, 0, 7); c.fill(); }
      c.beginPath(); c.ellipse(w / 2 + 27, h / 2 - 9, 8, 11, 0.2, 0, 7); c.fill();
      for (const x of [-20, -9, 4, 14]) c.fillRect(w / 2 + x - 2, h / 2 + 12, 5, 17);
      c.globalCompositeOperation = 'destination-out'; c.beginPath(); c.arc(w / 2 + 29, h / 2 - 12, 2.6, 0, 7); c.fill();
    }, 4),
    하트: formation(COUNT, (c, w, h) => heart(c, w / 2, h / 2 - 2, 32), 5),
    해돋이: formation(COUNT, (c, w, h) => {
      c.beginPath(); c.arc(w / 2, h * 0.6, 19, N, 0); c.fill();
      for (let k = 0; k < 7; k++) { const a = N + ((k + 0.5) / 7) * N; c.save(); c.translate(w / 2, h * 0.6); c.rotate(a); c.fillRect(24, -1.8, 13, 3.6); c.restore(); }
      for (let k = 0; k < 3; k++) for (let x = 0; x < w; x += 2) c.fillRect(x, h * 0.68 + k * 8 + 2 * Math.sin(x * 0.16 + k), 2, 2.6);
    }, 6),
    우리: formation(COUNT, (c, w, h) => {
      for (const s of [-1, 1]) { c.beginPath(); c.arc(w / 2 + s * 17, h * 0.32, 11, 0, 7); c.fill(); c.beginPath(); c.moveTo(w / 2 + s * 17, h * 0.42); c.lineTo(w / 2 + s * 17 - 13, h * 0.92); c.lineTo(w / 2 + s * 17 + 13, h * 0.92); c.fill(); }
      c.fillRect(w / 2 - 9, h * 0.62, 18, 4); heart(c, w / 2, h * 0.14, 7);
    }, 7),
  };
  const paints: Record<string, string[]> = { 땅: ['#8fd0ff'], 2027: ['#ffd35a', '#ff9a5a'], 양: ['#ffffff', '#e8f0ff'], 하트: ['#ff5a80', '#ff9ab8'], 해돋이: ['#ff8a4a', '#ffd35a', '#5ab8ff'], 우리: ['#ffc0cc', '#9ad0ff'] };
  const geometry = new BufferGeometry();
  const now = new BufferAttribute(shapes['땅'].slice(), 3);
  const next = new BufferAttribute(shapes['땅'].slice(), 3);
  const tone = new BufferAttribute(new Float32Array(COUNT * 3).fill(1), 3);
  geometry.setAttribute('position', now);
  geometry.setAttribute('goal', next);
  geometry.setAttribute('tone', tone);
  geometry.setAttribute('seed', new BufferAttribute(new Float32Array(COUNT).map((_, k) => ((k * 0.618) % 1)), 1));
  const drones = new Points(geometry, new ShaderMaterial({
    transparent: true, depthWrite: false, blending: AdditiveBlending,
    uniforms: { uTime: { value: 0 }, uGo: { value: 1 }, uLevel: { value: 0 }, uScale: { value: 600 } },
    vertexShader: `attribute vec3 goal, tone; attribute float seed; uniform float uTime, uGo, uLevel, uScale; varying vec3 vTone;
void main() {
  float k = smoothstep(seed * 0.35, 0.65 + seed * 0.35, uGo);
  vec3 p = mix(position, goal, k); p.y += sin(k * 3.1416) * (3.0 * seed - 1.0) + 0.08 * sin(uTime * 1.7 + seed * 40.0); p.x += sin(k * 3.1416) * 4.0 * (seed - 0.5);
  vec4 at = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * at;
  gl_PointSize = clamp(uScale * 0.42 / -at.z, 1.5, 14.0); vTone = tone * uLevel * (0.8 + 0.2 * sin(uTime * 3.0 + seed * 50.0));
}`,
    fragmentShader: `varying vec3 vTone; void main() { float a = smoothstep(1.0, 0.0, length(gl_PointCoord * 2.0 - 1.0)); gl_FragColor = vec4(vTone * a * a * 1.7, 1.0);\n${outputChunk}\n}`,
  }));
  drones.position.set(118, 6, -42);
  drones.frustumCulled = false;
  drones.visible = false;
  area.group.add(drones);
  const uniforms = drones.material.uniforms;
  const swatch = new Color();
  const form = (name: string) => {
    // 지금 있는 자리에서 다음 그림으로 날아간다.
    now.array.set(next.array);
    next.array.set(shapes[name]);
    const colors = paints[name];
    for (let k = 0; k < COUNT; k++) swatch.set(colors[Math.min(colors.length - 1, Math.floor(((shapes[name][k * 3 + 1] + 60) % 7) / (7 / colors.length)))]).toArray(tone.array, k * 3);
    now.needsUpdate = next.needsUpdate = tone.needsUpdate = true;
    uniforms.uGo.value = 0;
  };
  let flying = false;
  const [dx, dz] = [60, -42];
  const dy = g(dx, dz);
  const up = { eye: [dx - 3.6, dy + 1.7, dz + 0.1], look: [dx + 8, dy + 5.2, dz], still: true } as const;
  const faces = { eye: [dx + 2.6, dy + 1.5, dz + 1.7], look: [dx, dy + 1.1, dz] } as const;
  zone(dx, dz, 90, () => {
    const mat = new Shape();
    for (let k = 0; k < 6; k++) mat.box([dx, dy, dz - 1.1 + k * 0.44], [1.9, 0.03, 0.44], k % 2 ? '#3f5a8a' : '#e8dcc6', 'fabric');
    show(area, mat);
  });
  area.doing({
    id: 'drones',
    label: '바닷가에서 드론쇼 보기',
    at: [dx - 1.6, dy, dz],
    reach: 2.2,
    places: [
      { at: [dx, dy + 0.05, dz + 0.4], heading: E, clip: 'sit' },
      { at: [dx, dy + 0.05, dz - 0.4], heading: E, clip: 'sit' },
    ],
    view: faces,
    line: '수평선 위에 별 같은 불빛이 줄지어 떠올라요.',
    steps: [
      { label: '쇼 시작 기다리기', line: '구백 대가 한꺼번에 떠올라 2027을 그렸어요!', sound: 'sparkle', wait: 6, view: up, run: () => { stage.setClock(20 * 60, 0.4); flying = true; form('2027'); } },
      { label: '다음 그림 맞히기', game: choose('다음은 무슨 그림일까요?', [{ name: '양', color: '#ffffff' }, { name: '고래', color: '#5ab8ff' }, { name: '기차', color: '#ffd35a' }]), line: (result) => (result === '양' ? '정답! 뭉게뭉게 양 한 마리가 하늘을 걸어요.' : `${josa(result, '은/는')} 아니었어요. 커다란 양이에요!`), sound: 'ornament', wait: 6, view: up, run: () => { form('양'); later(7, () => form('해돋이')); } },
      { label: '마지막 그림 고르기', game: choose('마지막 그림을 골라요.', [{ name: '하트', color: '#ff5a80' }, { name: '우리 둘', color: '#ffc0cc' }]), line: '바다에도 똑같은 그림이 하나 더 비쳤어요.', sound: 'cheer', hearts: true, wait: 7, view: up, run: (result) => { clear(); form(result === '우리 둘' ? '우리' : '하트'); } },
      { label: '감상 나누기', line: '“내년엔 우리 이름을 써 달라고 하자.”', clip: 'heart-left', hearts: true, wait: 2.6, view: faces },
    ],
    finish: '불빛들이 한 줄로 집에 돌아가요.',
    reset: () => {
      flying = false;
      clear();
    },
  });

  // 빛 정원
  const [gx, gz] = GARDEN;
  const walk: [number, number][] = [[gx + 14, gz + 9], [gx + 7, gz + 8], [gx - 2, gz + 9], [gx - 10, gz + 4], [gx - 11, gz - 4], [gx - 4, gz - 9], [gx + 5, gz - 8], [gx + 9, gz - 2], [gx + 13, gz + 5]];
  zone(gx, gz, 170, () => {
    const frames = new Shape();
    const lit = new Shape();
    // 빛 터널: 처음 네 걸음 위를 덮는 아치
    for (let k = 0; k < 9; k++) {
      const x = gx + 12.6 - k * 1.3;
      const z = gz + 8.7 - 0.06 * k;
      const y = g(x, z);
      for (let q = 0; q <= 14; q++) {
        const a = (q / 14) * N;
        lit.ball([x, y + Math.sin(a) * 2.7, z + Math.cos(a) * 1.7], 0.045, 1, () => ['#ffb84a', '#ffe0a0', '#ff8aa8'][(k + q) % 3], 'none', 3, 5, 0);
      }
      frames.box([x, y, z - 1.72], [0.05, 0.9, 0.05], '#4a4f5a', 'metal').box([x, y, z + 1.72], [0.05, 0.9, 0.05], '#4a4f5a', 'metal');
    }
    // 빛나는 나무
    const palette = [['#3fb0ff', '#a8e0ff'], ['#ff5aa8', '#ffb0d4'], ['#ffb020', '#ffe08a'], ['#4ae89a', '#b8ffd8'], ['#a060ff', '#dcc0ff']];
    for (let k = 0; k < 13; k++) {
      const a = k * 2.4;
      const r = 3.0 + (k % 4) * 3.4;
      const x = gx + Math.cos(a) * r - 1;
      const z = gz + Math.sin(a) * r * 0.62;
      if (walk.some(([wx, wz]) => Math.hypot(wx - x, wz - z) < 2.6)) continue;
      const y = g(x, z);
      const tall = 2.6 + (k % 3) * 0.7;
      frames.cone([x, y - 0.1, z], 0.13, 0.07, tall * 0.7, 7, () => '#5a4a44', 'bark');
      for (let q = 0; q < 84; q++) {
        const b = q * 2.4;
        const h = q / 84;
        lit.ball([x + Math.cos(b) * (1.15 - h) * 0.95, y + tall * 0.42 + h * tall * 0.72, z + Math.sin(b) * (1.15 - h) * 0.95], 0.036, 1, () => palette[k % 5][q % 2], 'none', 3, 4, 0);
      }
      area.post(x, z, 0.35);
    }
    // 빛의 꽃밭과 빛의 양 세 마리
    for (let k = 0; k < 230; k++) {
      const a = k * 2.4;
      const r = 1.2 + 0.56 * Math.sqrt(k);
      const x = gx - 1 + Math.cos(a) * r;
      const z = gz - 0.4 + Math.sin(a) * r * 0.72;
      lit.ball([x, g(x, z) + 0.28 + 0.1 * Math.sin(k), z], 0.045, 0.7, () => ['#ff4a80', '#ffd050', '#4aa8ff', '#ff9a4a'][k % 4], 'none', 3, 5, 0);
    }
    for (const [sx, sz, s] of [[gx + 2.4, gz + 3.4, 1], [gx - 4, gz + 3.8, 0.8], [gx + 0.4, gz - 4.6, 0.9]]) {
      const y = g(sx, sz);
      for (let q = 0; q < 60; q++) {
        const b = q * 2.4;
        const h = 1 - (2 * (q + 0.5)) / 60;
        const f = Math.sqrt(1 - h * h);
        lit.ball([sx + Math.cos(b) * f * 0.85 * s, y + (0.95 + h * 0.5) * s, sz + Math.sin(b) * f * 0.6 * s], 0.045, 1, () => '#ffe6b0', 'none', 3, 5, 0);
      }
      frames.ball([sx + 0.95 * s, y + 1.2 * s, sz], 0.24 * s, 1.15, () => '#5a4a44', 'fabric', 6, 9, 0);
      for (const [lx, lz] of [[-0.45, 0.26], [0.45, 0.26], [-0.45, -0.26], [0.45, -0.26]]) frames.cone([sx + lx * s, y, sz + lz * s], 0.05, 0.05, 0.55 * s, 6, () => '#5a4a44', 'none');
      area.post(sx, sz, 0.9 * s);
    }
    show(area, frames);
    area.group.add(lit.glow(prop, 0.26));
    bulbs(area, [[[gx + 12, g(gx, gz) + 4.4, gz - 8], [gx - 12, g(gx, gz) + 4.4, gz + 6], 0.9], [[gx - 12, g(gx, gz) + 4.4, gz - 8], [gx + 12, g(gx, gz) + 4.4, gz + 4], 0.9]], { colors: ['#ffe0a8', '#ffc0cc', '#bfe4ff'] });
  });
  for (const [x, z, color] of [[gx, gz, '#ffc8dc'], [gx - 8, gz + 1, '#a8dcff'], [gx + 8, gz + 5, '#ffdca0']] as const) area.lamp(x, g(x, z) + 1.6, z, { color, power: 12, reach: 13 });
  stroll(out, walk, {
    id: 'lights',
    label: '빛 정원 걷기',
    reach: 3,
    seconds: 40,
    line: '입구부터 천장까지 온통 작은 전구예요.',
    start: '손잡고 들어가기',
    views: [
      { until: 0.2, eye: [0.3, 1.6, -3.1], look: [0, 1.35, 2] },
      { until: 0.4, eye: [2.3, 1.75, -2.3], look: [-1.4, 1.0, 1.0] },
      { until: 0.6, eye: [2.2, 1.7, 1.8], look: [-0.9, 0.95, -0.4] },
      { until: 0.8, eye: [2.7, 1.9, -1.4], look: [-1.6, 1.0, 0.6] },
      { until: 1, eye: [1.9, 1.6, 2.4], look: [-0.8, 1.0, -0.6] },
    ],
    notes: [
      { when: 0.02, line: '하나, 둘, 셋. 정원에 불이 켜졌어요!', sound: 'sparkle', run: () => stage.setClock(18 * 60 + 30, 0.6) },
      { when: 0.3, line: '빛으로 된 양 세 마리가 풀을 뜯고 있어요.', sound: 'ornament' },
      { when: 0.58, line: '꽃밭에 앉으면 우리도 반짝일 것 같아요.' },
      { when: 0.84, line: '사진보다 눈으로 보는 게 더 예뻐요.', sound: 'sparkle' },
    ],
    tools: [{ icon: 'hand', label: '하트 만들기', act: () => {}, clip: 'heart-left' }],
    finish: '눈을 감아도 불빛이 아른거려요.',
  });

  let heat = 0;
  area.onUpdate((dt, time) => {
    heat += ((burning ? 1 : 0) - heat) * Math.min(1, dt * 0.6);
    for (const { fire, size } of fires) {
      fire.visible = heat > 0.02;
      fire.scale.setScalar(Math.max(0.01, size * heat));
    }
    glow.power = 70 * heat;
    embers.visible = smoke.visible = heat > 0.1;
    turn += dt * dancing * 0.35;
    circle.rotation.y = -turn;
    uniforms.uTime.value = time;
    // 세로 화면에서도 그림이 다 들어오게 줄인다.
    const fit = Math.min(1, Math.max(0.5, stage.engine.camera.aspect * 1.4));
    drones.scale.setScalar(fit);
    drones.position.y = 6 + 18 * (1 - fit);
    uniforms.uScale.value = window.innerHeight * Math.min(2, window.devicePixelRatio);
    uniforms.uGo.value = Math.min(1, uniforms.uGo.value + dt / 4.2);
    uniforms.uLevel.value += ((flying ? 1 : 0) - uniforms.uLevel.value) * Math.min(1, dt * 0.8);
    drones.visible = uniforms.uLevel.value > 0.02;
  });
}
