import { Group, type DataArrayTexture, type Object3D, type Vector3 } from 'three';
import type { Assets } from '../core/assets';
import type { Engine } from '../core/engine';
import { air } from './air';
import { createBackdrop } from './backdrop';
import { Daylight } from './daylight';
import { Flora } from './flora';
import { createGrass } from './grass';
import { Ground } from './ground';
import { Landscape } from './landscape';
import { createPropMaterial, dress } from './props';
import { createRoads } from './road';
import { createSky } from './sky';
import { loadSurfaces } from './surfaces';
import { Terrain } from './terrain';
import { createSea } from './water';

export class World {
  readonly group = new Group();
  readonly land = new Landscape();
  readonly terrain = new Terrain(this.land);
  readonly daylight: Daylight;
  /** 하루의 시각(분). 자정을 넘기면 0으로 돌아가지 않고 이어서 센다. */
  minutes = 7 * 60 + 4;
  readonly car: Map<string, Object3D>;
  private readonly ground: Ground;
  private readonly flora: Flora;
  private readonly grass;

  private constructor(
    private readonly engine: Engine,
    surfaces: DataArrayTexture,
    models: { car: Awaited<ReturnType<Assets['model']>> },
  ) {
    const { land } = this;
    const { quality, renderer, scene } = engine;
    const pointScale = () => engine.pointScale;
    this.daylight = new Daylight(renderer, scene, quality);
    const heights = land.heightTexture();
    const cover = land.coverTexture();
    this.ground = new Ground(land, surfaces, cover);
    this.flora = new Flora(land, surfaces, quality.trees);
    this.grass = createGrass(quality.grass, heights, cover);
    this.terrain.add(this.flora.colliders);
    const prop = createPropMaterial(surfaces);
    this.car = dress(models.car, prop);
    this.group.add(createSky(pointScale), createBackdrop(), this.ground.group, createRoads(land, surfaces), this.flora.group, this.grass, createSea(heights), this.daylight.group);
    scene.add(this.group);
  }

  static async load(engine: Engine, assets: Assets): Promise<World> {
    const [surfaces, car] = await Promise.all([
      loadSurfaces(assets.url('surfaces.webp'), engine.quality.surface, Math.min(8, engine.renderer.capabilities.getMaxAnisotropy())),
      assets.model('car.glb'),
    ]);
    assets.done('surfaces.webp');
    return new World(engine, surfaces, { car });
  }

  update(dt: number, time: number, focus: Vector3): void {
    const { camera } = this.engine;
    air.uTime.value = time;
    this.daylight.update(dt, this.minutes, focus);
    this.ground.update(camera.position);
    this.flora.update(dt, camera);
    (this.grass.material as unknown as { uniforms: { uFocus: { value: Vector3 } } }).uniforms.uFocus.value.copy(camera.position);
  }
}
