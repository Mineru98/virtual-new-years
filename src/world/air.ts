import { Color, Vector3, type Material, type Texture, type WebGLProgramParametersWithUniforms } from 'three';
import { createNoiseTexture } from './noise';

/** 하늘, 바다, 땅이 함께 쓰는 공기와 빛의 값. 같은 객체를 uniform으로 공유하므로 한 번만 바꾸면 된다. */
export const air = {
  uTime: { value: 0 },
  uSunDir: { value: new Vector3(1, 0, 0.3).normalize() },
  /** 해의 원반 색(HDR) */
  uDisc: { value: new Color() },
  uZenith: { value: new Color() },
  uMid: { value: new Color() },
  uHorizon: { value: new Color() },
  uGlow: { value: new Color() },
  uCloudLit: { value: new Color() },
  uCloudDark: { value: new Color() },
  uCloudCover: { value: 0.5 },
  /** 1이면 별이 모두 보이는 밤 */
  uNight: { value: 0 },
  uFogDensity: { value: 0.0016 },
  /** 재질이 받는 하늘빛. 위쪽과 아래쪽 */
  uSkyLight: { value: new Color() },
  uGroundLight: { value: new Color() },
  /** 직접 비추는 해(밤에는 달)의 방향과 색 */
  uKeyDir: { value: new Vector3(1, 0.2, 0.3).normalize() },
  uKeyColor: { value: new Color() },
  /** 등불을 켠 정도. 밤에 1이다. */
  uLamps: { value: 0 },
  /** 두 사람의 얼굴 쪽에서 비추는 옅은 빛 */
  uFill: { value: new Color() },
  /** 방 안이면 1. 해가 직접 닿지 않는다. */
  uInside: { value: 0 },
  /** 방에 구워 둔 전등 빛의 세기, 창으로 들어오는 하늘빛, 전구의 밝기 */
  uRoomLamps: { value: 1 },
  uRoomSky: { value: new Color() },
  uRoomGlow: { value: 0.6 },
  uNoise: { value: createNoiseTexture() as Texture },
};

/** 지평선 가까이의 하늘색. 멀리 있는 물체는 이 색으로 녹아든다. */
export const hazeChunk = /* glsl */ `
uniform vec3 uSunDir, uHorizon, uGlow;
uniform float uFogDensity;
vec3 hazeColor(vec3 dir) {
  vec2 flat_ = dir.xz / max(length(dir.xz), 1e-4);
  float side = max(dot(flat_, normalize(uSunDir.xz)), 0.0);
  float s2 = side * side;
  float s8 = s2 * s2 * s2 * s2;
  return uHorizon * (0.62 + 0.38 * side) + uGlow * (0.22 * s2 * side + 0.42 * s8 * s8);
}
vec3 applyAir(vec3 color, vec3 world) {
  vec3 ray = world - cameraPosition;
  float dist = length(ray);
  float low = exp(-max(world.y + cameraPosition.y, 0.0) * 0.007);
  float f = 1.0 - exp(-pow(dist * uFogDensity * (0.35 + 0.65 * low), 1.25));
  return mix(color, hazeColor(ray), f);
}`;

/** 구름을 뺀 하늘 */
export const skyChunk = /* glsl */ `
uniform vec3 uZenith, uMid;
vec3 skyColor(vec3 d) {
  float h = max(d.y, 0.0);
  vec3 color = mix(hazeColor(d), uMid, smoothstep(0.0, 0.2, h));
  color = mix(color, uZenith, smoothstep(0.1, 0.72, h));
  float s = max(dot(d, uSunDir), 0.0);
  color += uGlow * (0.16 * pow(s, 5.0) + 0.3 * pow(s, 40.0)) * (1.0 - 0.5 * h);
  return color;
}`;

export const outputChunk = /* glsl */ `
#include <tonemapping_fragment>
#include <colorspace_fragment>`;

type Compile = (shader: WebGLProgramParametersWithUniforms) => void;

/** three의 기본 재질에 공기 원근을 더한다. extra로 셰이더를 더 바꿀 수 있다. */
export function tune<T extends Material>(material: T, extra?: Compile, key = ''): T {
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, air);
    // extra가 넣는 코드에서도 아래의 함수를 쓸 수 있도록 먼저 실행하고, 공통 부분을 그 앞에 끼워 넣는다.
    extra?.(shader);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vAir;')
      .replace(
        '#include <project_vertex>',
        /* glsl */ `#include <project_vertex>
  vec4 airWorld = vec4(transformed, 1.0);
#ifdef USE_INSTANCING
  airWorld = instanceMatrix * airWorld;
#endif
  vAir = (modelMatrix * airWorld).xyz;`,
      );
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vAir;\n${hazeChunk}`)
      .replace('#include <tonemapping_fragment>', 'gl_FragColor.rgb = applyAir(gl_FragColor.rgb, vAir);\n#include <tonemapping_fragment>');
  };
  material.customProgramCacheKey = () => `air:${key}`;
  return material;
}
