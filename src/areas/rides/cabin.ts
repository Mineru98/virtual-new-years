import { Mesh, PlaneGeometry, ShaderMaterial, type Object3D } from 'three';
import { trip } from '../../travel/trip';
import { games } from '../../ui/games';
import { josa } from '../../ui/josa';
import { air, hazeChunk, outputChunk } from '../../world/air';
import type { Area } from '../area';

/** 창밖에 깔리는 구름. 비행기가 나아가는 만큼 뒤로 흐른다. */
function createClouds(): Mesh {
  const clouds = new Mesh(
    new PlaneGeometry(2400, 2400).rotateX(-Math.PI / 2),
    new ShaderMaterial({
      uniforms: air,
      vertexShader: /* glsl */ `
varying vec3 vWorld;
void main() {
  vWorld = (modelMatrix * vec4(position, 1.0)).xyz;
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
}`,
      fragmentShader: /* glsl */ `
uniform sampler2D uNoise;
uniform float uTime;
uniform vec3 uCloudLit, uCloudDark, uKeyDir;
varying vec3 vWorld;
${hazeChunk}
void main() {
  vec2 p = vWorld.xz * 0.0021 + vec2(0.0, uTime * 0.011);
  float a = texture2D(uNoise, p).r * 0.6 + texture2D(uNoise, p * 2.7 + 0.3).g * 0.28 + texture2D(uNoise, p * 7.1).b * 0.14;
  vec2 to = normalize(uKeyDir.xz + 1e-4) * 0.012;
  float b = texture2D(uNoise, p + to).r * 0.6 + texture2D(uNoise, (p + to) * 2.7 + 0.3).g * 0.28 + texture2D(uNoise, (p + to) * 7.1).b * 0.14;
  float body = smoothstep(0.36, 0.62, a);
  float lit = clamp(0.62 + (a - b) * 4.2, 0.0, 1.0);
  vec3 sea = uHorizon * vec3(0.36, 0.46, 0.6);
  vec3 color = mix(sea, mix(uCloudDark, uCloudLit * 1.05, lit), body);
  vec3 ray = vWorld - cameraPosition;
  float f = smoothstep(120.0, 1050.0, length(ray));
  gl_FragColor = vec4(mix(color, hazeColor(ray), f), 1.0);
  ${outputChunk}
}`,
    }),
  );
  clouds.position.y = -52;
  clouds.frustumCulled = false;
  return clouds;
}

/** 비행기 안. 나란히 앉아 창밖을 보고, 기내식을 먹고, 기대어 잠든다. */
export default async (area: Area): Promise<void> => {
  const nodes = await area.model('cabin');
  const node = (name: string) => nodes.get(name) as Object3D;
  area.group.add(node('cabin'));
  area.group.add(createClouds());
  area.shell = { top: '#fff3df', side: '#c9b79e', floor: '#54483e' };
  area.arrive = [0, 0.6, 0];
  area.walk = [[-0.3, 0.3, -3.9, 3.9]];
  area.cage = [[-0.5, 0.5, -3.6, 3.6, 2.1]];
  area.lamp(1, 1.9, 0.6, { color: '#ffe2ba', power: 2.4, reach: 4, always: true });

  const trays = [1.3, 0.66].map((x) => {
    area.place(node('cabin-table'), x, 0.66, 0.79);
    return area.place(node('tray'), x, 0.664, 0.52, Math.PI);
  });
  const cart = area.place(node('cabin-cart'), 0, 0, -3.4);
  const rest = () => {
    for (const tray of trays) tray.visible = false;
    cart.position.z = -3.4;
    area.dim(1);
  };
  rest();
  let serving = false;

  const screen = area.canvas(1.26, 0.71, () => {}, { glow: true, detail: 330 });
  area.put(screen.mesh, 0, 1.63, 4.12, Math.PI);
  let drawn = -1;
  const map = () => {
    const now = Math.round(trip.progress * 200);
    if (now === drawn) return;
    drawn = now;
    screen.redraw((context, w, h) => {
      const sea = context.createLinearGradient(0, 0, 0, h);
      sea.addColorStop(0, '#16335a');
      sea.addColorStop(1, '#0f2342');
      context.fillStyle = sea;
      context.fillRect(0, 0, w, h);
      context.fillStyle = '#35607a';
      for (const [x, y, rx, ry] of [[0.14, 0.62, 0.13, 0.17], [0.3, 0.28, 0.2, 0.12], [0.84, 0.36, 0.14, 0.2], [0.72, 0.8, 0.12, 0.08], [0.5, 0.86, 0.07, 0.05]] as const) {
        context.beginPath();
        context.ellipse(w * x, h * y, w * rx, h * ry, x * 3, 0, 7);
        context.fill();
      }
      const from: [number, number] = [w * 0.16, h * 0.62];
      const to: [number, number] = [w * 0.84, h * 0.4];
      const mid: [number, number] = [w * 0.5, h * 0.1];
      const at = (t: number): [number, number] => [0, 1].map((k) => (1 - t) ** 2 * from[k] + 2 * t * (1 - t) * mid[k] + t * t * to[k]) as [number, number];
      context.lineWidth = 4;
      context.setLineDash([9, 8]);
      context.strokeStyle = 'rgba(255, 220, 170, 0.55)';
      context.beginPath();
      context.moveTo(...from);
      context.quadraticCurveTo(...mid, ...to);
      context.stroke();
      context.setLineDash([]);
      context.strokeStyle = '#ffb469';
      context.beginPath();
      for (let i = 0; i <= 24; i++) context.lineTo(...at((trip.progress * i) / 24));
      context.stroke();
      context.fillStyle = '#ffe9c8';
      for (const spot of [from, to]) {
        context.beginPath();
        context.arc(...spot, 7, 0, 7);
        context.fill();
      }
      const [x, y] = at(trip.progress);
      const [nx, ny] = at(Math.min(1, trip.progress + 0.02));
      context.save();
      context.translate(x, y);
      context.rotate(Math.atan2(ny - y, nx - x));
      context.fillStyle = '#ffffff';
      context.beginPath();
      context.moveTo(17, 0);
      context.lineTo(-10, 5);
      context.lineTo(-4, 0);
      context.lineTo(-10, -5);
      context.moveTo(5, 0);
      context.lineTo(-6, 16);
      context.lineTo(-1, 0);
      context.lineTo(-6, -16);
      context.fill();
      context.restore();
      context.font = `${h * 0.085}px 'Gowun Batang', serif`;
      context.textAlign = 'center';
      context.fillText(trip.fromName, from[0] + w * 0.02, from[1] + h * 0.14);
      context.fillText(trip.toName, Math.min(w * 0.8, to[0]), to[1] + h * 0.14);
    });
  };
  map();

  const { choose } = games(area.stage.sound);
  area.doing({
    id: 'cabin/seat',
    label: '자리에 앉기',
    at: [0, 0, -0.05],
    places: [
      { at: [1.3, 0.42, -0.05], heading: 0, clip: 'sit' },
      { at: [0.66, 0.42, -0.05], heading: 0, clip: 'sit' },
    ],
    view: { eye: [0.12, 1.6, 1.5], look: [1.06, 0.82, -0.25] },
    line: '창가 자리에 나란히 앉았어요.',
    steps: [
      { label: '창밖 보기', line: '구름이 발아래로 흘러가요.', wait: 5, view: { eye: [1.38, 1.25, 1.06], look: [1.8, 1.07, 1.5] } },
      {
        label: '기내식 고르기',
        game: choose('무엇을 드릴까요?', [{ name: '비빔밥', note: '고추장은 두 개 드릴게요' }, { name: '소고기 덮밥', note: '따뜻한 국과 함께' }, { name: '과일과 치즈', note: '가볍게 먹고 싶을 때' }]),
        line: (result) => `${josa(result, '이/가')} 나왔어요.`,
        wait: 3.4,
        view: { eye: [0.3, 1.62, 1.05], look: [1.02, 0.72, 0.3] },
        run: () => {
          serving = true;
          for (const tray of trays) tray.visible = true;
        },
      },
      { label: '한 입씩 바꿔 먹기', line: '하늘에서 먹는 밥은 더 맛있어요.', clip: 'reach', item: 'fork', hearts: true, wait: 2.6, view: { eye: [0.12, 1.6, 1.5], look: [1.06, 0.82, -0.25] } },
      { label: '지도 화면 보기', line: () => `${josa(trip.toName, '이/가')} 가까워지고 있어요.`, item: 'none', wait: 4, view: { eye: [0.42, 1.5, 1.3], look: [0, 1.52, 4.1] } },
      {
        label: '기대어 잠깐 자기',
        line: '불이 꺼지고, 어깨에 머리를 기댔어요.',
        wait: 6,
        hearts: true,
        view: { eye: [0.12, 1.5, 1.45], look: [1.02, 0.84, -0.2] },
        run: () => {
          for (const tray of trays) tray.visible = false;
          area.dim(0.18, 2.5);
        },
      },
      { label: '눈 뜨기', line: '곧 도착해요.', wait: 2, run: () => area.dim(1, 1.5) },
    ],
    finish: '도착할 때까지 창밖을 봐요.',
    reset: () => {
      serving = false;
      rest();
    },
  });

  area.onUpdate((dt) => {
    if (serving) cart.position.z += (Math.min(0.4, cart.position.z + 2) - cart.position.z) * (1 - Math.exp(-1.2 * dt));
    map();
    area.stage.sound.setJet(0.3);
  });
};
