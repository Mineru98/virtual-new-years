import { BufferAttribute, BufferGeometry, Group, Mesh, MeshLambertMaterial, Sphere, Vector3, type DataArrayTexture, type Texture } from 'three';
import { air, skyChunk, tune } from './air';
import { CELL, COLUMNS, gridChunk, NORTH, ROWS, WEST, type Landscape } from './landscape';

const SPAN = 32;
const LEVELS = 3;
/** 이 거리보다 멀면 한 단계 성긴 메시를 쓴다. */
const RANGES = [95, 210];

/** 조각 하나의 삼각형 순서. 가장자리에는 틈을 가리는 치마를 두른다. */
function chunkIndex(step: number): BufferAttribute {
  const row = SPAN + 1;
  const list: number[] = [];
  for (let j = 0; j < SPAN; j += step) {
    for (let i = 0; i < SPAN; i += step) {
      const a = j * row + i;
      const b = a + step;
      const c = a + step * row;
      const d = c + step;
      list.push(a, c, b, b, c, d);
    }
  }
  const skirt = row * row;
  const edge = (at: (k: number) => number, base: number, flip: boolean) => {
    for (let k = 0; k < SPAN; k += step) {
      const a = at(k);
      const b = at(k + step);
      const c = skirt + base + k;
      const d = skirt + base + k + step;
      if (flip) list.push(a, b, c, b, d, c);
      else list.push(a, c, b, b, c, d);
    }
  };
  edge((k) => k, 0, true);
  edge((k) => SPAN * row + k, row, false);
  edge((k) => k * row, row * 2, false);
  edge((k) => k * row + SPAN, row * 3, true);
  return new BufferAttribute(new Uint16Array(list), 1);
}

function groundMaterial(surfaces: DataArrayTexture, cover: Texture): MeshLambertMaterial {
  return tune(
    new MeshLambertMaterial(),
    (shader) => {
      Object.assign(shader.uniforms, { uSurf: { value: surfaces }, uCover: { value: cover } });
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vFlat;')
        .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n  vFlat = normal;');
      shader.fragmentShader = shader.fragmentShader
        .replace(
          '#include <common>',
          /* glsl */ `#include <common>
varying vec3 vFlat;
uniform mediump sampler2DArray uSurf;
uniform sampler2D uCover, uNoise;
uniform vec3 uSkyLight, uGroundLight, uKeyDir, uKeyColor;
${skyChunk}
${gridChunk}
vec3 groundN;
float groundWet;`,
        )
        .replace(
          '#include <map_fragment>',
          /* glsl */ `
  vec2 p = vAir.xz;
  vec4 cov = texture2D(uCover, gridUv(p));
  vec4 big = texture2D(uNoise, p * 0.011);
  vec4 mid = texture2D(uNoise, p * 0.067 + 0.3);
  vec3 G = normalize(vFlat);
  vec3 sSand = texture(uSurf, vec3(p * 0.31, 0.0)).rgb;
  vec3 sGrass = texture(uSurf, vec3(p * 0.42 + big.rg * 0.6, 1.0)).rgb;
  // 바위는 동서와 남북에서 비춘 무늬를 섞는다. 경사 방향으로 돌리면 결이 소용돌이친다.
  float eastern = smoothstep(0.35, 0.65, abs(G.x) / max(abs(G.x) + abs(G.z), 1e-3));
  vec3 sRock = mix(texture(uSurf, vec3(p.x * 0.11 + p.y * 0.03, vAir.y * 0.14, 2.0)).rgb, texture(uSurf, vec3(p.y * 0.11 - p.x * 0.03, vAir.y * 0.14, 2.0)).rgb, eastern);
  vec3 sSnow = texture(uSurf, vec3(p * 0.19, 3.0)).rgb;

  float blotch = (mid.r - 0.5) * 0.7 + (sGrass.b - 0.5) * 0.5;
  float grass = smoothstep(0.32, 0.6, cov.r + blotch * step(0.02, cov.r));
  float worn = smoothstep(0.3, 0.68, cov.b + (mid.g - 0.45) * 0.5);
  float rock = smoothstep(0.35, 0.62, cov.a + (sRock.b - 0.5) * 0.5);
  float snow = smoothstep(0.38, 0.58, cov.g + (mid.r - 0.5) * 0.75 - (sGrass.b - 0.4) * 0.22 + (G.y - 0.95) * 0.8);

  vec3 sand = mix(vec3(0.56, 0.40, 0.235), vec3(0.68, 0.52, 0.33), big.r) * sSand.b * 2.0;
  vec3 dry = mix(vec3(0.27, 0.19, 0.075), vec3(0.45, 0.335, 0.145), big.g * 0.6 + mid.b * 0.5) * (0.45 + sGrass.b * 1.35);
  vec3 dirt = mix(vec3(0.30, 0.215, 0.135), vec3(0.42, 0.315, 0.205), mid.r) * (0.5 + sSand.b);
  vec3 stone = mix(vec3(0.20, 0.185, 0.17), vec3(0.32, 0.285, 0.25), big.r) * sRock.b * 2.1;
  vec3 white = vec3(0.80, 0.84, 0.90) * sSnow.b * 2.0;

  vec3 ground = mix(sand, dry, grass);
  vec2 bend = mix(sSand.rg, sGrass.rg, grass);
  ground = mix(ground, dirt, worn);
  bend = mix(bend, sSand.rg, worn * 0.6);
  ground = mix(ground, stone, rock);
  bend = mix(bend, sRock.rg, rock);
  ground = mix(ground, white, snow);
  bend = mix(bend, mix(vec2(0.5), sSnow.rg, 0.8), snow);

  // 파도가 적신 모래는 어둡고 하늘을 비춘다.
  float tide = 0.32 + 0.1 * sin(uTimeWet * 0.55 + p.y * 0.05) + (mid.r - 0.5) * 0.25;
  groundWet = smoothstep(tide + 0.3, tide - 0.12, vAir.y) * (1.0 - rock * 0.6);
  ground *= mix(1.0, 0.42, groundWet);
  diffuseColor.rgb = ground;

  vec2 tilt = (bend * 2.0 - 1.0) * vec2(1.0, -1.0) * mix(1.0, 0.25, groundWet);
  vec3 across = normalize(vec3(G.y, -G.x, 0.0) + 1e-4);
  vec3 along = cross(across, G);
  groundN = normalize(G + across * tilt.x * 0.9 + along * tilt.y * 0.9);`,
        )
        .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(groundN, 0.0)).xyz);')
        .replace(
          '#include <lights_fragment_end>',
          /* glsl */ `#include <lights_fragment_end>
  float open = 0.5 + 0.5 * groundN.y;
  reflectedLight.indirectDiffuse += diffuseColor.rgb * mix(uGroundLight, uSkyLight, open) * (0.7 + 0.3 * dot(groundN, normalize(vFlat)));
  {
    vec3 view = normalize(cameraPosition - vAir);
    vec3 R = reflect(-view, normalize(mix(groundN, vec3(0.0, 1.0, 0.0), 0.75)));
    float grazing = pow(1.0 - max(dot(view, vec3(0.0, 1.0, 0.0)), 0.0), 4.0);
    vec3 shine = skyColor(vec3(R.x, abs(R.y), R.z)) * (0.06 + 0.75 * grazing) + uKeyColor * 0.35 * pow(max(dot(R, uKeyDir), 0.0), 90.0);
    reflectedLight.indirectSpecular += shine * groundWet;
    // 눈 결정이 하나씩 반짝인다.
    float flake = texture2D(uNoise, p * 0.9).a;
    vec3 H = normalize(view + uKeyDir);
    reflectedLight.indirectSpecular += snow * uKeyColor * 0.9 * smoothstep(0.965, 1.0, flake * (0.9 + 0.1 * dot(H, groundN))) * pow(max(dot(H, groundN), 0.0), 6.0);
  }`,
        )
        .replace('float groundWet;', 'float groundWet;\nuniform float uTime;\n#define uTimeWet uTime');
    },
    'ground',
  );
}

/** 땅을 조각으로 나누어, 먼 곳은 성긴 메시로 그린다. */
export class Ground {
  readonly group = new Group();
  private readonly chunks: { mesh: Mesh; center: Vector3; levels: BufferGeometry[] }[] = [];

  constructor(land: Landscape, surfaces: DataArrayTexture, cover: Texture) {
    const material = groundMaterial(surfaces, cover);
    const indexes = Array.from({ length: LEVELS }, (_, level) => chunkIndex(1 << level));
    const row = COLUMNS + 1;
    const { heights } = land;
    const at = (i: number, j: number) => heights[Math.min(ROWS, Math.max(0, j)) * row + Math.min(COLUMNS, Math.max(0, i))];
    const side = SPAN + 1;
    for (let cj = 0; cj < ROWS / SPAN; cj++) {
      for (let ci = 0; ci < COLUMNS / SPAN; ci++) {
        const total = side * side + side * 4;
        const position = new Float32Array(total * 3);
        const normal = new Int8Array(total * 4);
        let low = Infinity;
        let high = -Infinity;
        const put = (k: number, i: number, j: number, drop: number) => {
          const gi = ci * SPAN + i;
          const gj = cj * SPAN + j;
          const h = at(gi, gj);
          low = Math.min(low, h);
          high = Math.max(high, h);
          position.set([WEST + gi * CELL, h - drop, NORTH + gj * CELL], k * 3);
          const nx = at(gi - 1, gj) - at(gi + 1, gj);
          const nz = at(gi, gj - 1) - at(gi, gj + 1);
          const size = Math.hypot(nx, CELL * 2, nz);
          normal.set([(nx / size) * 127, ((CELL * 2) / size) * 127, (nz / size) * 127, 0], k * 4);
        };
        for (let j = 0; j < side; j++) for (let i = 0; i < side; i++) put(j * side + i, i, j, 0);
        const skirt = side * side;
        for (let k = 0; k < side; k++) {
          put(skirt + k, k, 0, 3);
          put(skirt + side + k, k, SPAN, 3);
          put(skirt + side * 2 + k, 0, k, 3);
          put(skirt + side * 3 + k, SPAN, k, 3);
        }
        // 바다 밑으로 깊이 잠긴 조각은 보이지 않는다.
        if (high < -2.5) continue;
        const attributes = { position: new BufferAttribute(position, 3), normal: new BufferAttribute(normal, 4, true) };
        const center = new Vector3(WEST + (ci + 0.5) * SPAN * CELL, (low + high) / 2, NORTH + (cj + 0.5) * SPAN * CELL);
        const sphere = new Sphere(center, Math.hypot(SPAN * CELL * 0.71, (high - low) / 2 + 3));
        const levels = indexes.map((index) => {
          const geometry = new BufferGeometry();
          geometry.setAttribute('position', attributes.position);
          geometry.setAttribute('normal', attributes.normal);
          geometry.setIndex(index);
          geometry.boundingSphere = sphere;
          return geometry;
        });
        const mesh = new Mesh(levels[LEVELS - 1], material);
        mesh.receiveShadow = true;
        mesh.matrixAutoUpdate = false;
        this.group.add(mesh);
        this.chunks.push({ mesh, center, levels });
      }
    }
  }

  update(camera: Vector3): void {
    for (const { mesh, center, levels } of this.chunks) {
      const distance = Math.hypot(center.x - camera.x, center.z - camera.z);
      const level = distance < RANGES[0] ? 0 : distance < RANGES[1] ? 1 : 2;
      if (mesh.geometry !== levels[level]) mesh.geometry = levels[level];
    }
  }
}

export { air };
