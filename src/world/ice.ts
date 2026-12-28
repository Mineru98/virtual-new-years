import { CircleGeometry, Mesh, MeshStandardMaterial } from 'three';
import { tune } from './air';
import { places } from './places';
import type { Terrain } from './terrain';

const RADIUS = 13.5;

const edge = (angle: number): number => RADIUS * (1 + 0.07 * Math.sin(angle * 2 + 0.6) + 0.05 * Math.sin(angle * 3 + 2));

/** 얼어붙은 못 위인지 확인한다. */
export function onPond(x: number, z: number): boolean {
  const dx = x - places.pond.x;
  const dz = z - places.pond.z;
  return Math.hypot(dx, dz) < edge(Math.atan2(dz, dx)) - 0.25;
}

/** 얼어붙은 못. 하늘이 비치고, 안쪽에 금과 갇힌 공기 방울이 보인다. */
export function createIce(terrain: Terrain): Mesh {
  const geometry = new CircleGeometry(1, 72, 0, Math.PI * 2).rotateX(-Math.PI / 2);
  const { position } = geometry.attributes;
  for (let i = 1; i < position.count; i++) {
    const angle = Math.atan2(position.getZ(i), position.getX(i));
    position.setXYZ(i, Math.cos(angle) * edge(angle), 0, Math.sin(angle) * edge(angle));
  }
  const material = tune(
    new MeshStandardMaterial({ color: '#9dbccb', roughness: 0.1, metalness: 0.1, envMapIntensity: 1.25 }),
    (shader) => {
      shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vPond;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  vPond = position.xz;');
      shader.fragmentShader = shader.fragmentShader
        .replace(
          '#include <common>',
          /* glsl */ `#include <common>
varying vec2 vPond;
uniform sampler2D uNoise;
float iceFrost;`,
        )
        .replace(
          '#include <color_fragment>',
          /* glsl */ `
  float a = texture2D(uNoise, vPond * 0.021).r;
  float b = texture2D(uNoise, vPond * 0.083 + 0.31).r;
  float c = texture2D(uNoise, vPond * 0.31 + 0.7).r;
  float line = abs(a + b * 0.42 - 0.71);
  float crack = smoothstep(0.012, 0.0, line) * 0.7 + smoothstep(0.006, 0.0, abs(b + c * 0.2 - 0.6)) * 0.35;
  float rim = smoothstep(9.0, 13.6, length(vPond));
  iceFrost = clamp(smoothstep(0.52, 0.8, b * 0.6 + a * 0.5) * 0.55 + rim * (0.35 + b * 0.7), 0.0, 1.0);
  diffuseColor.rgb = mix(vec3(0.1, 0.2, 0.26), vec3(0.72, 0.82, 0.88), clamp(iceFrost * 0.85 + crack, 0.0, 1.0));`,
        )
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(0.06, 0.72, iceFrost);');
    },
    'ice',
  );
  const ice = new Mesh(geometry, material);
  ice.position.set(places.pond.x, terrain.land.heightAt(places.pond.x, places.pond.z) + 0.05, places.pond.z);
  ice.receiveShadow = true;
  return ice;
}
