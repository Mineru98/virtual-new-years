import { BufferAttribute, BufferGeometry, Group, Mesh, MeshLambertMaterial, type DataArrayTexture } from 'three';
import { tune } from './air';
import { ROAD_HALF, type Landscape, type RoadLine } from './landscape';

const LIFT = 0.05;

function ribbon(road: RoadLine, land: Landscape, lift: number): BufferGeometry {
  const { points, tangents, closed } = road;
  const across = [-1.18, -1, 0, 1, 1.18];
  const count = points.length + (closed ? 1 : 0);
  const position = new Float32Array(count * across.length * 3);
  const uv = new Float32Array(count * across.length * 2);
  const index: number[] = [];
  const step = road.length / (closed ? points.length : points.length - 1);
  for (let i = 0; i < count; i++) {
    const point = points[i % points.length];
    const tangent = tangents[i % points.length];
    across.forEach((side, k) => {
      const at = i * across.length + k;
      const x = point.x - tangent.z * side * ROAD_HALF;
      const z = point.z + tangent.x * side * ROAD_HALF;
      const edge = Math.abs(side) > 1.1;
      // 가장자리는 땅에 묻어서 끝이 떠 보이지 않게 한다.
      position.set([x, (edge ? Math.min(land.heightAt(x, z), point.y) - 0.12 : Math.max(point.y, land.heightAt(x, z))) + lift, z], at * 3);
      uv.set([side * ROAD_HALF, i * step], at * 2);
      if (i === count - 1 || k === across.length - 1) return;
      const next = at + across.length;
      index.push(at, at + 1, next, at + 1, next + 1, next);
    });
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new BufferAttribute(position, 3));
  geometry.setAttribute('uv', new BufferAttribute(uv, 2));
  geometry.setIndex(index);
  geometry.computeVertexNormals();
  return geometry;
}

export function createRoads(land: Landscape, surfaces: DataArrayTexture): Group {
  const material = tune(
    new MeshLambertMaterial({ transparent: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
    (shader) => {
      shader.uniforms.uSurf = { value: surfaces };
      shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vRoad;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  vRoad = uv;');
      shader.fragmentShader = shader.fragmentShader
        .replace(
          '#include <common>',
          /* glsl */ `#include <common>
varying vec2 vRoad;
uniform mediump sampler2DArray uSurf;
uniform sampler2D uNoise;
uniform vec3 uSkyLight, uGroundLight;`,
        )
        .replace(
          '#include <map_fragment>',
          /* glsl */ `
  vec3 tar = texture(uSurf, vec3(vAir.xz * 0.36, 4.0)).rgb;
  vec4 big = texture2D(uNoise, vAir.xz * 0.045);
  float side = abs(vRoad.x);
  // 바퀴가 자주 지나간 자리는 조금 밝고 매끄럽다.
  float track = exp(-pow((side - 0.85) * 1.9, 2.0)) + exp(-pow((side - 2.55) * 1.9, 2.0));
  vec3 color = vec3(0.105, 0.105, 0.112) * (0.62 + tar.b * 0.8) * (0.85 + 0.3 * big.r) * (1.0 + 0.16 * track);
  float wear = smoothstep(0.25, 0.75, big.g * 0.5 + tar.b * 0.75);
  float px = fwidth(vRoad.x) + 0.004;
  float dash = smoothstep(0.0, 0.1, fract(vRoad.y / 9.0)) * smoothstep(0.56, 0.46, fract(vRoad.y / 9.0));
  float middle = smoothstep(0.075 + px, 0.075 - px, side) * dash;
  float border = smoothstep(0.065 + px, 0.065 - px, abs(side - 3.18));
  color = mix(color, vec3(0.78, 0.56, 0.14), middle * wear * 0.9);
  color = mix(color, vec3(0.72, 0.72, 0.70), border * wear * 0.85);
  diffuseColor.rgb = color;
  // 길섶은 모래와 흙에 불규칙하게 덮인다.
  float ragged = big.b * 0.45 + texture2D(uNoise, vAir.xz * 0.21).r * 0.5;
  diffuseColor.a = smoothstep(4.05, 3.5, side + ragged - 0.1);`,
        )
        .replace(
          '#include <lights_fragment_end>',
          /* glsl */ `#include <lights_fragment_end>
  reflectedLight.indirectDiffuse += diffuseColor.rgb * uSkyLight;`,
        );
    },
    'road',
  );
  const group = new Group();
  for (const [road, lift] of [[land.loop, LIFT], [land.cape, LIFT + 0.025]] as const) {
    const mesh = new Mesh(ribbon(road, land, lift), material);
    mesh.receiveShadow = true;
    mesh.matrixAutoUpdate = false;
    group.add(mesh);
  }
  return group;
}
