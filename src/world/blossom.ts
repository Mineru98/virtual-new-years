import { BufferAttribute, BufferGeometry, Color, Euler, Group, InstancedMesh, Matrix4, MeshLambertMaterial, PlaneGeometry, Points, Quaternion, ShaderMaterial, Vector3, type Texture } from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import tipsFile from '../../assets-src/3d-builds/abroad/blossom.json';
import { air, outputChunk, tune } from './air';
import { seeded, solidEdges } from './noise';

/** 다섯 잎 벚꽃이 모인 송이 그림 */
function drawBlossom(): Texture {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 256;
  const c = canvas.getContext('2d') as CanvasRenderingContext2D;
  const random = seeded(21);
  for (let i = 0; i < 46; i++) {
    const a = random() * Math.PI * 2;
    const r = Math.sqrt(random()) * 98;
    const x = 128 + Math.cos(a) * r;
    const y = 128 + Math.sin(a) * r;
    const size = 11 + random() * 8;
    const turn = random() * 6;
    c.fillStyle = `hsl(${342 + random() * 12} ${62 + random() * 24}% ${80 + random() * 13}%)`;
    for (let k = 0; k < 5; k++) {
      const b = turn + (k * Math.PI * 2) / 5;
      c.beginPath();
      c.ellipse(x + Math.cos(b) * size * 0.62, y + Math.sin(b) * size * 0.62, size * 0.62, size * 0.44, b, 0, Math.PI * 2);
      c.fill();
    }
    c.fillStyle = 'hsl(345 70% 62%)';
    c.beginPath();
    c.arc(x, y, size * 0.17, 0, 7);
    c.fill();
  }
  return solidEdges(canvas);
}

/** 벚나무의 꽃과 흩날리는 꽃잎 */
export function createBlossom(place: Group, pointScale: () => number): Group {
  const group = new Group();
  const { tips } = tipsFile as unknown as { tips: [number, number, number][] };
  const card = new PlaneGeometry(0.82, 0.82);
  const cluster = mergeGeometries([card.clone(), card.clone().rotateY(Math.PI / 2), card.clone().rotateX(Math.PI / 2)]);
  const material = tune(new MeshLambertMaterial({ map: drawBlossom(), alphaTest: 0.45, side: 2, color: '#fff2f5', emissive: new Color('#ff9fbb'), emissiveIntensity: 0.05 }), undefined, 'blossom');
  const random = seeded(5);
  const each = 5;
  const flowers = new InstancedMesh(cluster, material, tips.length * each);
  const matrix = new Matrix4();
  const euler = new Euler();
  tips.forEach(([x, y, z], i) => {
    for (let k = 0; k < each; k++) {
      const spread = k === 0 ? 0 : 0.62;
      const size = 0.75 + random() * 0.55;
      euler.set(random() * 6, random() * 6, random() * 6);
      matrix.compose(new Vector3(x + (random() - 0.5) * spread * 1.6, y + (random() - 0.35) * spread, z + (random() - 0.5) * spread * 1.6), new Quaternion().setFromEuler(euler), new Vector3(size, size, size));
      flowers.setMatrixAt(i * each + k, matrix);
    }
  });
  flowers.castShadow = true;
  flowers.computeBoundingSphere();
  group.add(flowers);

  const count = 90;
  const seeds = new Float32Array(count * 3).map(() => Math.random());
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(seeds, 3));
  const petals = new Points(
    geometry,
    new ShaderMaterial({
      transparent: true,
      depthWrite: false,
      uniforms: { uTime: air.uTime, uSkyLight: air.uSkyLight, uKeyColor: air.uKeyColor, uScale: { value: 1 } },
      vertexShader: /* glsl */ `
uniform float uTime, uScale;
varying float vTurn, vAlpha;
void main() {
  float life = fract(position.z + uTime * (0.05 + position.x * 0.03));
  float angle = position.x * 6.283;
  float r = sqrt(position.y) * 2.6;
  vec3 p = vec3(cos(angle) * r, 3.9 * (1.0 - life), sin(angle) * r);
  p.x += sin(uTime * 0.9 + position.x * 30.0) * 0.35 + life * 1.5;
  p.z += cos(uTime * 0.7 + position.y * 30.0) * 0.35;
  vec4 view = modelViewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * view;
  gl_PointSize = 0.085 * uScale / max(-view.z, 0.1);
  vTurn = uTime * (1.0 + position.x * 2.0) + position.y * 20.0;
  vAlpha = smoothstep(0.0, 0.08, life) * smoothstep(1.0, 0.94, life);
}`,
      fragmentShader: /* glsl */ `
uniform vec3 uSkyLight, uKeyColor;
varying float vTurn, vAlpha;
void main() {
  vec2 p = gl_PointCoord * 2.0 - 1.0;
  p = mat2(cos(vTurn), sin(vTurn), -sin(vTurn), cos(vTurn)) * p;
  p.x /= 0.35 + 0.65 * abs(sin(vTurn * 0.7));
  float a = smoothstep(1.0, 0.8, length(p * vec2(1.5, 1.0))) * vAlpha;
  if (a < 0.05) discard;
  gl_FragColor = vec4(vec3(1.0, 0.68, 0.76) * (uSkyLight * 1.7 + uKeyColor * 0.7 + 0.02), a);
  ${outputChunk}
}`,
    }),
  );
  petals.frustumCulled = false;
  petals.renderOrder = 24;
  petals.onBeforeRender = () => {
    (petals.material as ShaderMaterial).uniforms.uScale.value = pointScale();
  };
  group.add(petals);
  place.add(group);
  return group;
}
