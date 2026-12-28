import { DataTexture, LinearFilter, LinearMipmapLinearFilter, Mesh, PlaneGeometry, RepeatWrapping, RGBAFormat, ShaderMaterial, UnsignedByteType, Vector2, type Texture } from 'three';
import { air, hazeChunk, outputChunk, skyChunk } from './air';
import { CELL, COLUMNS, NORTH, ROWS, WEST } from './landscape';
import { seeded } from './noise';

let waves: DataTexture | null = null;

/** 여러 방향의 잔물결을 더한 노멀. 이음새 없이 반복된다. */
function createWaves(size = 256): DataTexture {
  const random = seeded(33);
  const waves = Array.from({ length: 34 }, () => {
    const angle = (random() - 0.5) * 2.4;
    const k = 2 + Math.floor(random() ** 1.6 * 20);
    const kx = Math.round(Math.cos(angle) * k);
    const ky = Math.round(Math.sin(angle) * k);
    return { kx, ky, phase: random() * 6.283, gain: 1 / (1 + Math.hypot(kx, ky)) ** 0.75 };
  });
  const data = new Uint8Array(size * size * 4);
  const cos = waves.map(() => 0);
  void cos;
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      let dx = 0;
      let dy = 0;
      let h = 0;
      for (const { kx, ky, phase, gain } of waves) {
        const a = ((kx * x + ky * y) / size) * 6.283185 + phase;
        const c = Math.cos(a) * gain;
        dx += c * kx;
        dy += c * ky;
        h += Math.sin(a) * gain;
      }
      const at = (y * size + x) * 4;
      data[at] = Math.max(0, Math.min(255, 127.5 + dx * 9));
      data[at + 1] = Math.max(0, Math.min(255, 127.5 + dy * 9));
      data[at + 2] = Math.max(0, Math.min(255, 127.5 + h * 32));
      data[at + 3] = 255;
    }
  }
  const texture = new DataTexture(data, size, size, RGBAFormat, UnsignedByteType);
  texture.wrapS = texture.wrapT = RepeatWrapping;
  texture.magFilter = LinearFilter;
  texture.minFilter = LinearMipmapLinearFilter;
  texture.generateMipmaps = true;
  texture.anisotropy = 4;
  texture.needsUpdate = true;
  return texture;
}

/** 물 밑의 땅 높이를 담은 텍스처와 그 자리 */
export interface Shore {
  heights: Texture;
  /** 텍스처가 덮는 범위의 서북쪽 모서리와 크기(m), 한 칸의 크기 */
  west: number;
  north: number;
  columns: number;
  rows: number;
  cell: number;
  /** 바다가 펼쳐지는 자리의 가운데와 크기 */
  x: number;
  z: number;
  reach: number;
}

const island = (heights: Texture): Shore => ({ heights, west: WEST, north: NORTH, columns: COLUMNS, rows: ROWS, cell: CELL, x: 2300, z: 0, reach: 5200 });

export const createSea = (heights: Texture): Mesh => createWater(island(heights));

/** 흐르는 물결. 배를 타고 갈 때는 물을 뒤로 흘려서 나아가는 느낌을 낸다. */
export const drift = { value: new Vector2() };

export function createWater({ heights, west, north, columns, rows, cell, x, z, reach }: Shore): Mesh {
  const geometry = new PlaneGeometry(reach, reach, 1, 1).rotateX(-Math.PI / 2).translate(x, 0, z);
  const uv = `(p - vec2(${west.toFixed(2)}, ${north.toFixed(2)})) / ${cell.toFixed(3)}`;
  const sea = new Mesh(
    geometry,
    new ShaderMaterial({
      transparent: true,
      uniforms: { ...air, uHeights: { value: heights }, uWaves: { value: (waves ??= createWaves()) }, uDrift: drift },
      vertexShader: /* glsl */ `
varying vec3 vWorld;
void main() {
  vWorld = (modelMatrix * vec4(position, 1.0)).xyz;
  gl_Position = projectionMatrix * viewMatrix * vec4(vWorld, 1.0);
}`,
      fragmentShader: /* glsl */ `
uniform sampler2D uHeights, uWaves, uNoise;
uniform vec3 uDisc, uSkyLight, uKeyDir, uKeyColor, uCloudLit, uCloudDark;
uniform float uTime, uNight;
varying vec3 vWorld;
${hazeChunk}
${skyChunk}
uniform vec2 uDrift;
void main() {
  vec2 p = vWorld.xz;
  vec3 toEye = cameraPosition - vWorld;
  float dist = length(toEye);
  vec3 V = toEye / dist;

  vec2 g = ${uv} / vec2(${columns}.0, ${rows}.0);
  float inside = step(0.0, g.x) * step(g.x, 1.0) * step(0.0, g.y) * step(g.y, 1.0);
  float depth = mix(9.0, -texture2D(uHeights, (${uv} + 0.5) / vec2(${columns + 1}.0, ${rows + 1}.0)).r, inside);
  p += uDrift;

  // 가까이에서는 잔물결이, 멀리에서는 긴 너울이 보인다.
  float t = uTime;
  vec4 w1 = texture2D(uWaves, p * 0.071 + vec2(-t * 0.021, t * 0.006));
  vec4 w2 = texture2D(uWaves, p.yx * 0.163 + vec2(t * 0.027, -t * 0.034));
  vec4 w3 = texture2D(uWaves, p * 0.0113 + vec2(-t * 0.0062, 0.0));
  float close = exp(-dist * 0.011);
  vec2 slope = (w1.xy - 0.5) * (0.16 + 0.3 * close) + (w2.xy - 0.5) * 0.36 * close + (w3.xy - 0.5) * 0.24;
  slope *= smoothstep(-0.05, 0.9, depth) * 0.75 + 0.25;
  vec3 N = normalize(vec3(-slope.x, 1.0, -slope.y));

  float facing = max(dot(N, V), 0.0);
  float fresnel = 0.02 + 0.98 * pow(1.0 - facing, 5.0) * mix(0.92, 0.62, clamp(dist / 900.0, 0.0, 1.0));
  vec3 R = reflect(-V, N);
  R.y = abs(R.y) + 0.015;
  R = normalize(R);
  vec3 sky = skyColor(R);
  // 구름의 색이 수면에 번진다.
  vec2 cp = R.xz / (R.y + 0.16);
  float cloud = smoothstep(0.46, 0.7, texture2D(uNoise, cp * vec2(0.034, 0.05) + vec2(t * 0.00035, t * 0.0001)).r);
  sky = mix(sky, mix(uCloudDark, uCloudLit, 0.6), cloud * 0.35);

  // 물속의 색
  float murk = 1.0 - exp(-max(depth, 0.0) * 0.42);
  vec3 body = mix(vec3(0.20, 0.42, 0.40), vec3(0.012, 0.062, 0.095), murk);
  vec3 light = uSkyLight * 0.75 + uKeyColor * max(uKeyDir.y, 0.0) * 0.22 + uKeyColor * 0.035;
  vec3 color = mix(body * light, sky, fresnel);

  // 해 아래로 길게 이어지는 빛의 길. 물결마다 잘게 부서진다.
  vec2 sunFlat = normalize(uSunDir.xz);
  vec2 rayFlat = normalize(-toEye.xz);
  float along = max(dot(sunFlat, rayFlat), 0.0);
  float off = sqrt(max(1.0 - along * along, 0.0)) * sign(along - 0.2);
  float width = 0.035 + 0.16 * close + 0.06 * (w3.z - 0.5);
  float path = off < 0.0 ? 0.0 : exp(-(off * off) / (width * width));
  float sparkle = pow(clamp(w1.z * 0.65 + w2.z * 0.6 - 0.08, 0.0, 1.0), mix(2.5, 7.0, close)) * 2.2;
  float direct = pow(max(dot(R, uSunDir), 0.0), 180.0) * 1.4;
  float visible = smoothstep(-0.045, 0.02, uSunDir.y);
  color += (uDisc * (path * sparkle * 0.13 + direct * 0.16) + uGlow * path * 0.12) * visible;
  // 밤에는 달빛이 같은 방식으로 비친다.
  color += uKeyColor * uNight * 0.12 * pow(max(dot(R, uKeyDir), 0.0), 60.0);

  // 모래사장으로 밀려오는 거품
  float lace = texture2D(uNoise, p * 0.23 + slope * 0.3).g;
  float lace2 = texture2D(uNoise, p * 0.61 - vec2(t * 0.02, 0.0)).b;
  float roll = depth * 1.15 + t * 0.16 + (texture2D(uNoise, p * 0.018).r - 0.5) * 1.6;
  float crest = pow(fract(roll), 5.0) * smoothstep(1.9, 0.25, depth);
  float rim = smoothstep(0.17, 0.02, depth + (lace2 - 0.5) * 0.12);
  float foam = clamp(crest * smoothstep(0.32, 0.62, lace * 0.6 + lace2 * 0.5) * 1.3 + rim * smoothstep(0.3, 0.6, lace2 + 0.12), 0.0, 1.0);
  vec3 white = vec3(0.86) * (uSkyLight * 0.95 + uKeyColor * (0.16 + 0.3 * max(uKeyDir.y, 0.0)));
  color = mix(color, white, foam * 0.85);

  color = applyAir(color, vWorld);
  float alpha = max(smoothstep(-0.02, 0.5, depth) * (0.72 + 0.28 * murk), foam * smoothstep(-0.03, 0.05, depth));
  alpha = max(alpha, fresnel * smoothstep(0.0, 0.2, depth));
  gl_FragColor = vec4(color, alpha);
  ${outputChunk}
}`,
    }),
  );
  sea.matrixAutoUpdate = false;
  sea.renderOrder = 2;
  sea.frustumCulled = false;
  return sea;
}
