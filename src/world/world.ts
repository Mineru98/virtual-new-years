import { Group, Mesh, Vector3, type DataArrayTexture, type Object3D, type Points } from 'three';
import type { Assets } from '../core/assets';
import type { Engine } from '../core/engine';
import { air } from './air';
import { createBackdrop } from './backdrop';
import { Daylight } from './daylight';
import { createMotes, Hearts, SnowBursts, SnowMarks } from './effects';
import { Flora } from './flora';
import { createGrass } from './grass';
import { Ground } from './ground';
import { createIce, onPond } from './ice';
import { Landmarks } from './landmarks';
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
  readonly landmarks: Landmarks;
  readonly hearts: Hearts;
  readonly bursts: SnowBursts;
  readonly prints = new SnowMarks('foot', 90);
  private readonly pointScale: () => number;
  private motes: Points | null = null;
  private readonly props = new Map<string, Object3D>();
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
    this.pointScale = pointScale;
    this.hearts = new Hearts(pointScale);
    this.bursts = new SnowBursts(pointScale);
    this.daylight = new Daylight(renderer, scene, quality);
    const heights = land.heightTexture();
    const cover = land.coverTexture();
    this.ground = new Ground(land, surfaces, cover);
    this.flora = new Flora(land, surfaces, quality.trees);
    this.grass = createGrass(quality.grass, heights, cover);
    this.terrain.add(this.flora.colliders);
    const prop = createPropMaterial(surfaces);
    this.car = dress(models.car, prop);
    this.landmarks = new Landmarks(this.terrain, prop);
    this.group.add(this.landmarks.group, createIce(this.terrain), this.hearts.points, this.bursts.points, this.prints.mesh);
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

  /** 들어온 뒤에 건물과 소품을 내려받아 놓는다. */
  async furnish(assets: Assets): Promise<void> {
    await Promise.all([
      this.landmarks.load(assets),
      assets.model('activity-props.glb').then(({ scene }) => {
        for (const node of scene.children) this.props.set(node.name, node);
      }),
    ]);
  }

  /** 놀거리에서 쓰는 작은 물건의 복사본. 아직 내려받는 중이면 빈 묶음이다. */
  prop(name: string): Object3D {
    const source = this.props.get(name);
    if (!source) return new Group();
    const copy = source.clone();
    copy.position.set(0, 0, 0);
    copy.traverse((node) => {
      if (node instanceof Mesh) node.castShadow = true;
    });
    return copy;
  }

  onIce(x: number, z: number): boolean {
    return onPond(x, z);
  }

  /** 해 볼 만한 것이 있는 곳에 반짝임을 띄운다. */
  mark(places: Vector3[]): void {
    if (this.motes) this.group.remove(this.motes);
    this.motes = createMotes(places, this.pointScale);
    this.group.add(this.motes);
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
