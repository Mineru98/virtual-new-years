import { Mesh, MeshStandardMaterial, type DataArrayTexture, type Object3D } from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { air, tune } from './air';

/**
 * 3D Builds와 Blender에서 만든 모델이 함께 쓰는 재질.
 * 색과 가려짐은 정점 색에, 거칠기와 금속성, 발광, 질감 번호는 _surf 속성에 들어 있어서 모델 하나를 한 번에 그린다.
 */
export interface PropOptions {
  /** 천을 뚫고 들어오는 빛의 세기. 열기구처럼 얇은 천에만 준다. */
  cloth?: number;
  /** 방 안에서 쓴다. 전구가 시각과 관계없이 켜져 있다. */
  indoor?: boolean;
  /** 정점의 _light 속성에 미리 구워 둔 전등 빛(RGB)과 창빛(A)으로 밝힌다. */
  baked?: boolean;
}

export function createPropMaterial(surfaces: DataArrayTexture, { cloth = 0, indoor = false, baked = false }: PropOptions = {}): MeshStandardMaterial {
  return tune(
    new MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 1, emissive: '#fff', emissiveIntensity: cloth }),
    (shader) => {
      shader.uniforms.uSurf = { value: surfaces };
      if (indoor || baked) shader.uniforms.uLamps = air.uRoomGlow;
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec4 _surf;\nvarying vec4 vSurf;\nvarying vec3 vLocal;\nvarying vec3 vLocalN;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\n  vSurf = _surf;\n  vLocal = position * length(modelMatrix[0].xyz);\n  vLocalN = normal;');
      shader.fragmentShader = shader.fragmentShader
        .replace(
          '#include <common>',
          /* glsl */ `#include <common>
uniform mediump sampler2DArray uSurf;
uniform float uLamps;
uniform vec3 uSkyLight;
varying vec4 vSurf;
varying vec3 vLocal;
varying vec3 vLocalN;
vec3 propBend;`,
        )
        .replace(
          '#include <color_fragment>',
          /* glsl */ `
  diffuseColor.rgb *= vColor.rgb;
  propBend = vec3(0.0);
  float layer = floor(vSurf.a * 255.0 + 0.5);
  if (layer < 100.0) {
    vec3 n = abs(vLocalN);
    vec2 at = n.y > max(n.x, n.z) ? vLocal.xz : n.x > n.z ? vLocal.zy : vLocal.xy;
    float scale = layer == 9.0 ? 1.9 : layer == 4.0 || layer == 10.0 ? 1.3 : layer == 5.0 ? 0.62 : layer == 6.0 ? 0.42 : 0.5;
    vec3 s = texture(uSurf, vec3(at * scale, layer)).rgb;
    diffuseColor.rgb *= mix(1.0, s.b * 2.0, 0.85);
    vec2 t = (s.rg * 2.0 - 1.0) * 0.8;
    propBend = n.y > max(n.x, n.z) ? vec3(t.x, 0.0, -t.y) : n.x > n.z ? vec3(0.0, t.y, t.x) : vec3(t.x, t.y, 0.0);
  }`,
        )
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = roughness * vSurf.r;')
        .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = metalness * vSurf.g;')
        .replace('#include <normal_fragment_maps>', 'normal = normalize(normal + propTurn * propBend);')
        .replace('vec3 propBend;', 'vec3 propBend;\nvarying mat3 vPropTurn;\n#define propTurn vPropTurn')
        .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= diffuseColor.rgb * (uSkyLight + vec3(1.0, 0.5, 0.2) * uLamps);\ntotalEmissiveRadiance += diffuseColor.rgb * vSurf.b * (0.25 + 5.5 * uLamps);')
        .replace(
          '#include <aomap_fragment>',
          /* glsl */ `
  reflectedLight.indirectDiffuse *= vColor.a;
  reflectedLight.indirectSpecular *= mix(vColor.a, 1.0, 0.25);
  reflectedLight.directDiffuse *= 0.6 + 0.4 * vColor.a;`,
        );
      shader.vertexShader = shader.vertexShader
        .replace('varying vec3 vLocalN;', 'varying vec3 vLocalN;\nvarying mat3 vPropTurn;')
        .replace(
          '#include <project_vertex>',
          /* glsl */ `#include <project_vertex>
#ifdef USE_INSTANCING
  vPropTurn = normalMatrix * mat3(instanceMatrix);
#else
  vPropTurn = normalMatrix;
#endif`,
        );
      if (!baked) return;
      shader.vertexShader = shader.vertexShader
        .replace('attribute vec4 _surf;', 'attribute vec4 _surf;\nattribute vec4 _light;\nvarying vec4 vLight;')
        .replace('vSurf = _surf;', 'vSurf = _surf;\n  vLight = _light;');
      // 방은 움직이지 않으므로 둘레에서 오는 빛 대신 구워 둔 빛을 쓴다.
      shader.fragmentShader = shader.fragmentShader
        .replace('varying vec4 vSurf;', 'varying vec4 vSurf;\nvarying vec4 vLight;\nuniform float uRoomLamps;\nuniform vec3 uRoomSky;')
        .replace(
          'reflectedLight.indirectDiffuse *= vColor.a;',
          'reflectedLight.indirectDiffuse = diffuseColor.rgb * (1.0 - metalnessFactor) * (vLight.rgb * vLight.rgb * 4.0 * uRoomLamps + vLight.a * vLight.a * uRoomSky);',
        );
    },
    baked ? 'prop-baked' : 'prop',
  );
}

/** 불러온 모델의 재질을 모두 바꾸고 이름으로 찾을 수 있게 한다. baked는 빛을 구워 둔 부분에 쓰는 재질이다. */
export function dress(gltf: Pick<GLTF, 'scene'>, material: MeshStandardMaterial, shadow = true, baked = material): Map<string, Object3D> {
  const nodes = new Map<string, Object3D>();
  gltf.scene.traverse((node) => {
    nodes.set(node.name, node);
    if (!(node instanceof Mesh)) return;
    node.material = node.geometry.hasAttribute('_light') ? baked : material;
    node.castShadow = shadow;
    node.receiveShadow = shadow;
  });
  return nodes;
}
