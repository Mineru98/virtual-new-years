import {
  BufferGeometry,
  CatmullRomCurve3,
  Color,
  DynamicDrawUsage,
  Euler,
  Float32BufferAttribute,
  Frustum,
  Group,
  InstancedMesh,
  Matrix4,
  MeshDepthMaterial,
  MeshLambertMaterial,
  Quaternion,
  RGBADepthPacking,
  Sphere,
  Vector3,
  type Camera,
  type DataArrayTexture,
  type Texture,
} from 'three';
import { tune } from './air';
import type { Landscape } from './landscape';
import { bump, seeded, smoothstep, solidEdges, valueNoise } from './noise';
import { coast, pads, spared } from './places';
import type { Collider } from './terrain';

/** 솔잎 뭉치(왼쪽 위), 동백 잎과 꽃(오른쪽 위), 마른 가지(왼쪽 아래)를 그린 그림 */
function drawLeaves(): Texture {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 512;
  const c = canvas.getContext('2d') as CanvasRenderingContext2D;
  const random = seeded(8);
  c.lineCap = 'round';
  // 솔잎: 가지 끝마다 부챗살처럼 퍼진다.
  for (let tuft = 0; tuft < 30; tuft++) {
    const a = random() * Math.PI * 2;
    const r = Math.sqrt(random()) * 88;
    const x = 128 + Math.cos(a) * r;
    const y = 132 + Math.sin(a) * r * 0.82;
    const facing = Math.atan2(y - 170, x - 128);
    for (let i = 0; i < 26; i++) {
      const b = facing + (random() - 0.5) * 2.7;
      const l = 19 + random() * 17;
      c.strokeStyle = `hsl(${88 + random() * 34} ${28 + random() * 20}% ${17 + random() * 24}%)`;
      c.lineWidth = 1.7 + random() * 1.2;
      c.beginPath();
      c.moveTo(x, y);
      c.quadraticCurveTo(x + Math.cos(b) * l * 0.6, y + Math.sin(b) * l * 0.6 - 2, x + Math.cos(b) * l, y + Math.sin(b) * l + 1);
      c.stroke();
    }
  }
  // 동백: 두꺼운 잎과 붉은 꽃
  for (let i = 0; i < 150; i++) {
    const a = random() * Math.PI * 2;
    const r = Math.sqrt(random()) * 104;
    c.save();
    c.translate(384 + Math.cos(a) * r, 128 + Math.sin(a) * r);
    c.rotate(random() * 6.28);
    c.fillStyle = `hsl(${104 + random() * 26} ${32 + random() * 18}% ${13 + random() * 20}%)`;
    c.beginPath();
    c.ellipse(0, 0, 14 + random() * 5, 6.5 + random() * 2, 0, 0, 6.3);
    c.fill();
    c.restore();
  }
  for (let i = 0; i < 9; i++) {
    const a = random() * Math.PI * 2;
    const r = Math.sqrt(random()) * 92;
    const x = 384 + Math.cos(a) * r;
    const y = 128 + Math.sin(a) * r;
    for (let p = 0; p < 6; p++) {
      const b = (p / 6) * 6.283 + random() * 0.4;
      c.fillStyle = `hsl(${350 + random() * 8} 72% ${36 + random() * 12}%)`;
      c.beginPath();
      c.ellipse(x + Math.cos(b) * 7, y + Math.sin(b) * 7, 8.5, 7, b, 0, 6.3);
      c.fill();
    }
    c.fillStyle = '#e9b93c';
    c.beginPath();
    c.arc(x, y, 4.2, 0, 6.3);
    c.fill();
  }
  // 나무껍질처럼 꽉 찬 색
  c.fillStyle = '#6a5344';
  c.fillRect(256, 256, 256, 256);
  return solidEdges(canvas);
}

interface Shape {
  position: number[];
  normal: number[];
  uv: number[];
  /** R 가려짐, G 바람, B 나무껍질이면 1 */
  color: number[];
  index: number[];
}

const newShape = (): Shape => ({ position: [], normal: [], uv: [], color: [], index: [] });

function toGeometry({ position, normal, uv, color, index }: Shape): BufferGeometry {
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new Float32BufferAttribute(position, 3));
  geometry.setAttribute('normal', new Float32BufferAttribute(normal, 3));
  geometry.setAttribute('uv', new Float32BufferAttribute(uv, 2));
  geometry.setAttribute('color', new Float32BufferAttribute(color, 3));
  geometry.setIndex(index);
  geometry.computeBoundingSphere();
  return geometry;
}

function addLimb(shape: Shape, points: Vector3[], radius: (t: number) => number, segments: number, sides: number): void {
  const curve = new CatmullRomCurve3(points);
  const base = shape.position.length / 3;
  const frames = curve.computeFrenetFrames(segments);
  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const p = curve.getPoint(t);
    for (let s = 0; s <= sides; s++) {
      const a = (s / sides) * Math.PI * 2;
      const n = frames.normals[i].clone().multiplyScalar(Math.cos(a)).addScaledVector(frames.binormals[i], Math.sin(a));
      const q = p.clone().addScaledVector(n, radius(t));
      shape.position.push(q.x, q.y, q.z);
      shape.normal.push(n.x, n.y, n.z);
      shape.uv.push(0.75, 0.25);
      shape.color.push(0.5 + 0.35 * Math.min(1, p.y / 2), 0, 1);
      if (i === segments || s === sides) continue;
      const k = base + i * (sides + 1) + s;
      shape.index.push(k, k + 1, k + sides + 1, k + 1, k + sides + 2, k + sides + 1);
    }
  }
}

/** 잎이 그려진 카드 여러 장을 구름처럼 모은다. 법선은 뭉치의 중심에서 바깥으로 향해서 둥글게 보인다. */
function addPuff(shape: Shape, random: () => number, center: Vector3, size: Vector3, cards: number, cell: [number, number], flat: number): void {
  const turn = new Quaternion();
  for (let i = 0; i < cards; i++) {
    const a = (i / cards) * Math.PI * 2 + random() * 0.8;
    const lift = (random() - 0.35) * 0.9;
    const out = new Vector3(Math.cos(a) * (0.35 + random() * 0.4), lift * 0.55, Math.sin(a) * (0.35 + random() * 0.4));
    const middle = center.clone().add(out.clone().multiply(size));
    turn.setFromEuler(new Euler(-Math.PI / 2 * flat + (random() - 0.5) * 1.1, a, (random() - 0.5) * 0.9, 'YXZ'));
    const half = Math.max(size.x, size.z) * (0.62 + random() * 0.22);
    const base = shape.position.length / 3;
    for (const [u, v] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      const q = new Vector3(u * half, v * half * 0.86, 0).applyQuaternion(turn).add(middle);
      const n = q.clone().sub(center).divide(size).add(new Vector3(0, 0.55, 0)).normalize();
      shape.position.push(q.x, q.y, q.z);
      shape.normal.push(n.x, n.y, n.z);
      shape.uv.push((cell[0] + (u + 1) / 2) * 0.5, (cell[1] + (v + 1) / 2) * 0.5);
      const height = (q.y - center.y) / size.y;
      shape.color.push(0.42 + 0.58 * smoothstep(-0.9, 0.7, height), 0.5 + 0.5 * random(), 0);
    }
    shape.index.push(base, base + 1, base + 2, base + 1, base + 3, base + 2);
  }
}

/** 해송. 바닷바람에 줄기가 휘고, 잎은 층을 이룬 구름 모양이다. */
function createPine(seed: number, near: boolean): BufferGeometry {
  const random = seeded(seed);
  const shape = newShape();
  const height = 5.4 + random() * 1.4;
  const lean = 0.8 + random() * 1.1;
  const points = [new Vector3(0, -0.4, 0), new Vector3(-lean * 0.1, height * 0.25, 0.1), new Vector3(-lean * 0.55, height * 0.55, -0.15), new Vector3(-lean * 0.8, height * 0.8, 0.2), new Vector3(-lean * 1.25, height, 0)];
  addLimb(shape, points, (t) => 0.23 * (1 - t * 0.78) + 0.09 * Math.exp(-t * 14), near ? 9 : 3, near ? 7 : 4);
  const trunk = new CatmullRomCurve3(points);
  const levels = 7;
  for (let i = 0; i < levels; i++) {
    const t = 0.44 + (i / (levels - 1)) * 0.56;
    const from = trunk.getPoint(Math.min(1, t));
    const a = i * 2.4 + random() * 0.9;
    const reach = i === levels - 1 ? 0.15 : (1.9 - t * 0.9) * (0.75 + random() * 0.6);
    const to = from.clone().add(new Vector3(Math.cos(a) * reach - 0.25, 0.42 + random() * 0.3, Math.sin(a) * reach));
    if (near && reach > 0.4) addLimb(shape, [from, from.clone().lerp(to, 0.55).add(new Vector3(0, -0.12, 0)), to], (k) => 0.075 * (1 - k * 0.6), 3, 4);
    const wide = (1.6 - t * 0.45) * (0.85 + random() * 0.4);
    addPuff(shape, random, to.add(new Vector3(0, 0.2, 0)), new Vector3(wide, wide * 0.42, wide), near ? 9 : 3, [0, 1], near ? 0.72 : 0.8);
  }
  return toGeometry(shape);
}

/** 겨울에 피는 동백 덤불 */
function createCamellia(seed: number): BufferGeometry {
  const random = seeded(seed);
  const shape = newShape();
  addPuff(shape, random, new Vector3(0, 0.62, 0), new Vector3(0.78, 0.66, 0.78), 9, [1, 1], 0.35);
  addPuff(shape, random, new Vector3(0.1, 1.02, 0.05), new Vector3(0.52, 0.42, 0.52), 5, [1, 1], 0.5);
  return toGeometry(shape);
}

interface Spot {
  matrix: Matrix4;
  center: Vector3;
  shade: Color;
}

const NEAR = 62;
const FAR = 420;

/** 같은 모양을 모아 그리되, 카메라에 가까운 것은 자세한 모양으로 바꾼다. */
class Grove {
  readonly meshes: InstancedMesh[];
  private readonly sphere = new Sphere();

  constructor(
    private readonly spots: Spot[],
    shapes: [BufferGeometry, BufferGeometry | null],
    material: MeshLambertMaterial,
    depth: MeshDepthMaterial,
    private readonly radius: number,
    private readonly nearLimit: number,
    private readonly farLimit: number,
  ) {
    this.meshes = shapes
      .filter((shape): shape is BufferGeometry => shape !== null)
      .map((shape, i) => {
        const mesh = new InstancedMesh(shape, material, spots.length);
        mesh.instanceMatrix.setUsage(DynamicDrawUsage);
        spots.forEach(({ shade }, k) => mesh.setColorAt(k, shade));
        mesh.frustumCulled = false;
        mesh.count = 0;
        mesh.castShadow = i === 0;
        mesh.receiveShadow = i === 0;
        mesh.customDepthMaterial = depth;
        return mesh;
      });
  }

  update(camera: Vector3, frustum: Frustum): void {
    const counts = this.meshes.map(() => 0);
    for (const { matrix, center, shade } of this.spots) {
      const distance = Math.hypot(center.x - camera.x, center.z - camera.z);
      if (distance > this.farLimit) continue;
      const level = this.meshes.length === 1 || distance < this.nearLimit ? 0 : 1;
      // 그림자가 화면 안으로 들어올 수 있으므로 가까운 나무는 화면 밖이어도 그린다.
      this.sphere.set(center, this.radius);
      if (distance > 34 && !frustum.intersectsSphere(this.sphere)) continue;
      const mesh = this.meshes[level];
      const at = counts[level]++;
      mesh.setMatrixAt(at, matrix);
      mesh.setColorAt(at, shade);
    }
    this.meshes.forEach((mesh, i) => {
      mesh.count = counts[i];
      mesh.visible = counts[i] > 0;
      mesh.instanceMatrix.needsUpdate = true;
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    });
  }
}

export class Flora {
  readonly group = new Group();
  readonly colliders: Collider[] = [];
  private readonly groves: Grove[] = [];
  private readonly frustum = new Frustum();
  private readonly view = new Matrix4();
  private since = Infinity;

  constructor(land: Landscape, surfaces: DataArrayTexture, dense: number) {
    const map = drawLeaves();
    const material = this.leafMaterial(map, surfaces);
    const depth = new MeshDepthMaterial({ depthPacking: RGBADepthPacking, map, alphaTest: 0.4 });
    const { pines, shrubs } = this.plant(land, dense);
    const kinds = [1, 2, 3];
    kinds.forEach((seed, k) => {
      const spots = pines.filter((_, i) => i % kinds.length === k);
      this.groves.push(new Grove(spots, [createPine(seed * 17, true), createPine(seed * 17, false)], material, depth, 6, NEAR, FAR));
    });
    this.groves.push(new Grove(shrubs, [createCamellia(5), null], material, depth, 1.6, 90, 90));
    for (const grove of this.groves) this.group.add(...grove.meshes);
  }

  private leafMaterial(map: Texture, surfaces: DataArrayTexture): MeshLambertMaterial {
    return tune(
      new MeshLambertMaterial({ map, alphaTest: 0.4, side: 2, vertexColors: true }),
      (shader) => {
        shader.uniforms.uSurf = { value: surfaces };
        shader.vertexShader = shader.vertexShader
          .replace('#include <common>', '#include <common>\nuniform float uTime;\nvarying vec3 vMask;\nvarying vec3 vLeafN;\nvarying float vBarkY;')
          .replace(
            '#include <begin_vertex>',
            /* glsl */ `#include <begin_vertex>
  vMask = color;
  vLeafN = normalize(mat3(instanceMatrix) * normal);
  vec3 root = instanceMatrix[3].xyz;
  float swing = sin(uTime * 1.3 + root.x * 0.4 + position.y) * 0.035 + sin(uTime * 3.1 + position.x * 3.0 + root.z) * 0.014;
  transformed.xz += swing * color.g * vec2(1.0, 0.4) * step(color.b, 0.5);
  vBarkY = position.y;`,
          )
          .replace('#include <color_vertex>', '#include <color_vertex>\n#ifdef USE_INSTANCING_COLOR\n  vColor.xyz = instanceColor.xyz;\n#endif');
        shader.fragmentShader = shader.fragmentShader
          .replace(
            '#include <common>',
            /* glsl */ `#include <common>
uniform mediump sampler2DArray uSurf;
uniform vec3 uSkyLight, uGroundLight, uKeyDir, uKeyColor;
varying vec3 vMask;
varying vec3 vLeafN;
varying float vBarkY;`,
          )
          .replace(
            '#include <map_fragment>',
            /* glsl */ `#include <map_fragment>
  if (vMask.b > 0.5) {
    float bark = texture(uSurf, vec3((vAir.x + vAir.z) * 0.7, vBarkY * 0.5, 12.0)).b;
    diffuseColor = vec4(mix(vec3(0.13, 0.095, 0.075), vec3(0.27, 0.165, 0.11), smoothstep(0.5, 4.0, vBarkY)) * bark * 2.2, 1.0);
  }`,
          )
          // 카드의 뒷면도 뭉치의 바깥쪽을 향한 법선을 그대로 쓴다.
          .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n  normal = normalize((viewMatrix * vec4(vLeafN, 0.0)).xyz);')
          .replace(
            '#include <lights_fragment_end>',
            /* glsl */ `#include <lights_fragment_end>
  vec3 leafN = normalize(vLeafN);
  reflectedLight.indirectDiffuse += diffuseColor.rgb * mix(uGroundLight, uSkyLight, 0.5 + 0.5 * leafN.y) * vMask.r;
  reflectedLight.directDiffuse *= 0.55 + 0.45 * vMask.r;
  // 해를 마주 보면 잎 가장자리로 빛이 새어 나온다.
  float through = pow(max(dot(normalize(vAir - cameraPosition), uKeyDir), 0.0), 6.0) * (1.0 - vMask.b);
  reflectedLight.indirectDiffuse += diffuseColor.rgb * uKeyColor * through * 0.8 * vMask.r;`,
          );
      },
      'flora',
    );
  }

  private plant(land: Landscape, dense: number): { pines: Spot[]; shrubs: Spot[] } {
    const random = seeded(2027);
    const pines: Spot[] = [];
    const shrubs: Spot[] = [];
    const taken: [number, number, number][] = [];
    const free = (x: number, z: number, gap: number) => taken.every(([a, b, r]) => Math.hypot(a - x, b - z) > Math.max(r, gap));
    const clearOfPads = (x: number, z: number, margin: number) => pads.every((pad) => Math.hypot(pad.x - x, pad.z - z) > pad.r + margin) && spared.every(([sx, sz, r]) => Math.hypot(sx - x, sz - z) > r);
    const up = new Vector3(0, 1, 0);
    const put = (list: Spot[], x: number, z: number, scale: number, height: number, tint: number) => {
      const y = land.heightAt(x, z);
      const turn = new Quaternion().setFromAxisAngle(up, random() * Math.PI * 2);
      const matrix = new Matrix4().compose(new Vector3(x, y - 0.05, z), turn, new Vector3(scale, scale * (0.9 + random() * 0.25), scale));
      list.push({ matrix, center: new Vector3(x, y + height, z), shade: new Color().setHSL(0.24 + random() * 0.06, 0.12, tint + random() * 0.24) });
    };
    for (let i = 0; i < 9000 && pines.length < dense; i++) {
      const x = -352 + random() * 560;
      const z = -344 + random() * 688;
      const inland = coast(z) - x;
      if (inland < 26) continue;
      // 바닷가에는 드문드문, 산에는 빽빽하게 심는다.
      const forest = smoothstep(0.42, 0.62, valueNoise(x / 46 + 9, z / 46)) * smoothstep(90, 190, inland);
      const shore = bump(inland, 62, 26) * 0.24;
      if (random() > forest * 0.9 + shore + 0.02) continue;
      if (land.roadAt(x, z) < 7 || !clearOfPads(x, z, 1.5) || land.rockAt(x, z) > 0.5 || !free(x, z, 3.1)) continue;
      const scale = 0.78 + random() * 0.55;
      taken.push([x, z, 3]);
      put(pines, x, z, scale, 4 * scale, 0.55);
      this.colliders.push({ type: 'circle', x, z, r: 0.28 * scale });
    }
    for (let i = 0; i < 5000 && shrubs.length < dense * 0.32; i++) {
      const x = -300 + random() * 420;
      const z = -300 + random() * 600;
      const road = land.roadAt(x, z);
      const inland = coast(z) - x;
      const byRoad = bump(road, 7.4, 1.6);
      const byPad = pads.some((pad) => Math.abs(Math.hypot(pad.x - x, pad.z - z) - pad.r - 2) < 2.4) ? 0.45 : 0;
      if (inland < 36 || road < 5.6 || !clearOfPads(x, z, 0.4) || random() > byRoad * 0.3 + byPad || !free(x, z, 1.5)) continue;
      taken.push([x, z, 1.4]);
      put(shrubs, x, z, 0.8 + random() * 0.6, 0.7, 0.62);
    }
    return { pines, shrubs };
  }

  update(dt: number, camera: Camera): void {
    this.since += dt;
    if (this.since < 0.2) return;
    this.since = 0;
    this.view.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    this.frustum.setFromProjectionMatrix(this.view);
    for (const grove of this.groves) grove.update(camera.position, this.frustum);
  }
}
