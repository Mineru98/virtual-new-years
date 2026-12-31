import { AdditiveBlending, CylinderGeometry, Group, Mesh, MeshStandardMaterial, PlaneGeometry, ShaderMaterial, Vector3, type DataArrayTexture, type Object3D, type Points } from 'three';
import type { Area } from '../areas/area';
import type { Assets } from '../core/assets';
import type { Engine } from '../core/engine';
import { air, hazeChunk, outputChunk, tune } from './air';
import { createBackdrop } from './backdrop';
import { createBlossom } from './blossom';
import { Daylight } from './daylight';
import { createFire, createMotes, createSmoke, Hearts, SnowBursts, SnowMarks } from './effects';
import { Fireworks } from './fireworks';
import { Flora } from './flora';
import { createGrass } from './grass';
import { Ground } from './ground';
import { createIce, onPond } from './ice';
import { Landmarks } from './landmarks';
import { Landscape } from './landscape';
import { NightLights } from './night-lights';
import { createPavement } from './pavement';
import { RoadPosts } from './posts';
import { createPropMaterial, dress } from './props';
import { createRoads } from './road';
import { createSky } from './sky';
import { SkyLanterns } from './sky-lanterns';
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
  /** 섬에 놓는 연기, 불, 반짝임처럼 모델이 아닌 것 */
  readonly scenery = new Group();
  readonly fireworks: Fireworks;
  readonly lanterns = new SkyLanterns();
  readonly lights: NightLights;
  /** 해안 도로 양옆의 기둥 */
  readonly posts: RoadPosts;
  private readonly beam: Mesh;
  /** 등대의 불이 켜져 있으면 1에 가까워진다. */
  private beaconLevel = 0;
  beacon = false;
  private readonly pointScale: () => number;
  private motes: Points | null = null;
  private readonly props = new Map<string, Object3D>();
  private readonly ground: Ground;
  private readonly flora: Flora;
  private readonly grass;
  /** 방과 다른 나라의 모델이 함께 쓰는 재질 */
  readonly materials: { prop: MeshStandardMaterial; indoor: MeshStandardMaterial; baked: MeshStandardMaterial; cloth: MeshStandardMaterial };
  /** 섬에만 있는 것. 방이나 다른 나라에 있는 동안은 그리지 않는다. */
  private readonly island: Object3D[];
  /** 지금 들어와 있는 방이나 나라. 섬이면 null이다. */
  area: Area | null = null;
  /** 섬의 바깥에 더한 놀거리. 들어온 뒤에 따로 내려받는다. */
  private outdoors: Area | null = null;

  private constructor(
    private readonly engine: Engine,
    readonly assets: Assets,
    surfaces: DataArrayTexture,
    models: { car: Awaited<ReturnType<Assets['model']>> },
  ) {
    const { land } = this;
    const { quality, renderer, scene } = engine;
    const pointScale = () => engine.pointScale;
    this.pointScale = pointScale;
    this.hearts = new Hearts(pointScale);
    this.bursts = new SnowBursts(pointScale);
    this.fireworks = new Fireworks(pointScale);
    this.lights = new NightLights(quality.lights);
    this.beam = createBeam();
    this.daylight = new Daylight(renderer, scene, quality);
    const heights = land.heightTexture();
    const cover = land.coverTexture();
    this.ground = new Ground(land, surfaces, cover);
    this.flora = new Flora(land, surfaces, quality.trees);
    this.grass = createGrass(quality.grass, heights, cover);
    this.terrain.add(this.flora.colliders);
    const prop = createPropMaterial(surfaces);
    this.car = dress(models.car, prop);
    const cloth = createPropMaterial(surfaces, { cloth: 0.34 });
    this.materials = { prop, cloth, indoor: createPropMaterial(surfaces, { indoor: true }), baked: createPropMaterial(surfaces, { baked: true }) };
    this.landmarks = new Landmarks(this.terrain, prop, cloth);
    this.decorate();
    this.posts = new RoadPosts(land, this.terrain);
    this.group.add(this.fireworks.points, this.lanterns.mesh, this.lights.group, this.beam);
    this.island = [this.landmarks.group, this.scenery, createIce(this.terrain), createBackdrop(), this.ground.group, createRoads(land, surfaces), this.posts.mesh, createPavement(land, prop), this.flora.group, this.grass, createSea(heights)];
    this.group.add(...this.island, this.hearts.points, this.bursts.points, this.prints.mesh, createSky(pointScale), this.daylight.group);
    scene.add(this.group);
  }

  static async load(engine: Engine, assets: Assets): Promise<World> {
    const [surfaces, car] = await Promise.all([
      loadSurfaces(assets.url('surfaces.webp'), engine.quality.surface, Math.min(8, engine.renderer.capabilities.getMaxAnisotropy())),
      assets.model('car.glb'),
    ]);
    assets.done('surfaces.webp');
    return new World(engine, assets, surfaces, { car });
  }

  /** 불, 김, 꽃처럼 모델에 없는 것을 더한다. */
  private decorate(): void {
    const { landmarks, lights } = this;
    for (const lamp of landmarks.lights) lights.add(lamp);
    const fireAt = landmarks.at('bonfire', 0, 0, 0);
    lights.add({ at: landmarks.at('bonfire', 0, 0.9, 0), color: '#ff8a3c', power: 26, reach: 13, flicker: true, always: true });
    lights.add({ at: landmarks.at('brazier', 0, 0.9, 0), color: '#ff7a30', power: 9, reach: 7, flicker: true, always: true });
    this.scenery.add(createFire(fireAt, this.pointScale));
    addLogs(landmarks.spots.get('bonfire') as Group);
    const steam = [
      { at: landmarks.at('homeA', 4.95, 2.52, -0.55), size: 1 },
      { at: landmarks.at('homeB', 4.95, 2.52, -0.55), size: 1 },
      { at: landmarks.at('soup', -0.6, 1.05, 0.02), size: 0.3 },
      { at: landmarks.at('bun', -0.4, 1, 0.2), size: 0.2 },
      { at: landmarks.at('soban', 0, 0.75, 0.15), size: 0.16 },
      ...[-0.9, -0.2, 0.5, 1.1].map((x, i) => ({ at: landmarks.at('onsen', x, 0.2, i % 2 ? 0.4 : -0.3), size: 0.42 })),
    ];
    this.scenery.add(createSmoke(steam));
    (landmarks.spots.get('onsen') as Group).add(createPool());
    createBlossom(landmarks.spots.get('blossom') as Group, this.pointScale);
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

  /** 지금 있는 곳의 놀거리 묶음. 섬이면 바깥 놀거리이고, 아직 내려받는 중이면 null이다. */
  get here(): Area | null {
    return this.area ?? this.outdoors;
  }

  /** 섬의 바깥 놀거리를 놓는다. */
  spread(outdoors: Area): void {
    this.outdoors = outdoors;
    for (const lamp of outdoors.lamps) this.lights.add(lamp);
    this.group.add(outdoors.group, outdoors.effects);
    outdoors.visible = this.area === null;
  }

  onIce(x: number, z: number): boolean {
    return this.area ? this.area.icy(x, z) : onPond(x, z);
  }

  /** 눈이 쌓인 정도. 0에서 1 사이이다. */
  snowAt(x: number, z: number): number {
    return this.area ? this.area.snowy(x, z) : this.land.snowAt(x, z);
  }

  /** 방이나 다른 나라로 옮겨 간다. null이면 섬으로 돌아온다. */
  enter(area: Area | null): void {
    if (this.area === area) return;
    if (this.area) this.area.visible = false;
    this.area = area;
    if (area) {
      this.group.add(area.group, area.effects);
      area.visible = true;
    }
    for (const part of this.island) part.visible = area === null;
    if (this.motes) this.motes.visible = area === null;
    if (this.outdoors) this.outdoors.visible = area === null;
    this.daylight.indoor = area?.indoor ?? null;
    this.daylight.mist = area?.mist ?? 1;
    const { camera } = this.engine;
    camera.near = area?.indoor ? 0.08 : 0.2;
    camera.far = area?.indoor ? 260 : 3200;
    camera.updateProjectionMatrix();
  }

  /** 점 입자의 크기를 정할 때 쓴다. */
  get scale(): () => number {
    return this.pointScale;
  }

  /** 해 볼 만한 것이 있는 곳에 반짝임을 띄운다. */
  mark(places: Vector3[]): void {
    if (this.motes) this.group.remove(this.motes);
    this.motes = createMotes(places, this.pointScale);
    this.motes.visible = this.area === null;
    this.group.add(this.motes);
  }

  update(dt: number, time: number, focus: Vector3): void {
    const { camera } = this.engine;
    air.uTime.value = time;
    this.daylight.update(dt, this.minutes, focus);
    if (this.area) {
      this.lights.update(dt, time, focus, camera.position, this.area.lamps, this.area.indoor !== null);
      this.beam.visible = false;
      return;
    }
    this.ground.update(camera.position);
    this.flora.update(dt, camera);
    this.lights.update(dt, time, focus, camera.position);
    this.turnBeacon(dt, time);
    const { uFocus, uPlayer } = (this.grass.material as unknown as { uniforms: Record<'uFocus' | 'uPlayer', { value: Vector3 }> }).uniforms;
    uFocus.value.copy(camera.position);
    uPlayer.value.copy(focus);
  }

  /** 등대의 불빛이 천천히 돈다. */
  private turnBeacon(dt: number, time: number): void {
    this.beaconLevel += ((this.beacon ? 1 : 0) - this.beaconLevel) * (1 - Math.exp(-2 * dt));
    const { beam, landmarks } = this;
    beam.visible = this.beaconLevel > 0.02;
    const angle = time * 0.55;
    const lamp = landmarks.parts.get('lighthouse-lamp');
    if (lamp && this.beaconLevel > 0.02) lamp.rotation.y = angle;
    if (!beam.visible) return;
    beam.position.copy(landmarks.at('lighthouse', 0, 11.96, 0));
    beam.rotation.y = angle;
    (beam.material as ShaderMaterial).uniforms.uPower.value = this.beaconLevel;
  }
}

/** 모닥불의 장작 */
function addLogs(place: Group): void {
  const logs = new Group();
  const bark = tune(new MeshStandardMaterial({ color: '#4a3324', roughness: 0.95 }), undefined, 'plain');
  const stone = tune(new MeshStandardMaterial({ color: '#7d7b7c', roughness: 0.9 }), undefined, 'plain');
  for (let i = 0; i < 5; i++) {
    const log = new Mesh(new CylinderGeometry(0.055, 0.07, 0.8, 7), bark);
    const angle = (i / 5) * Math.PI * 2;
    log.position.set(Math.cos(angle) * 0.17, 0.2, Math.sin(angle) * 0.17);
    log.rotation.set(Math.sin(angle) * -0.95, 0, Math.cos(angle) * 0.95);
    log.castShadow = true;
    logs.add(log);
  }
  for (let i = 0; i < 9; i++) {
    const rock = new Mesh(new CylinderGeometry(0.09, 0.14, 0.17, 6), stone);
    const angle = (i / 9) * Math.PI * 2;
    rock.position.set(Math.cos(angle) * 0.56, 0.05, Math.sin(angle) * 0.56);
    rock.rotation.set(0.2, angle * 3, 0.15);
    rock.castShadow = true;
    logs.add(rock);
  }
  place.add(logs);
}

/** 노천탕의 물 */
function createPool(): Mesh {
  const water = new Mesh(
    new PlaneGeometry(2.66, 1.86, 1, 1).rotateX(-Math.PI / 2),
    tune(
      new MeshStandardMaterial({ color: '#7fc4bd', roughness: 0.08, metalness: 0, transparent: true, opacity: 0.82, envMapIntensity: 1.2 }),
      (shader) => {
        shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vPool;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  vPool = position.xz;');
        shader.fragmentShader = shader.fragmentShader
          .replace('#include <common>', '#include <common>\nvarying vec2 vPool;\nuniform sampler2D uNoise;\nuniform float uTime;')
          .replace(
            '#include <normal_fragment_maps>',
            `vec2 ripple = texture2D(uNoise, vPool * 0.35 + uTime * vec2(0.02, 0.013)).rg + texture2D(uNoise, vPool * 0.8 - uTime * vec2(0.03, 0.02)).gr - 1.0;
  normal = normalize(normal + vec3(ripple * 0.16, 0.0));`,
          );
      },
      'pool',
    ),
  );
  water.position.y = 0.18;
  water.renderOrder = 9;
  return water;
}

/** 등대에서 뻗어 나가는 빛줄기 */
function createBeam(): Mesh {
  const geometry = new CylinderGeometry(9, 0.5, 170, 20, 1, true).rotateX(Math.PI / 2).translate(0, 0, 85);
  const beam = new Mesh(
    geometry,
    new ShaderMaterial({
      transparent: true,
      depthWrite: false,
      side: 2,
      blending: AdditiveBlending,
      uniforms: { ...air, uPower: { value: 0 } },
      vertexShader: /* glsl */ `
varying float vFar, vEdge;
varying vec3 vWorld;
void main() {
  vFar = position.z / 170.0;
  vec4 world = modelMatrix * vec4(position, 1.0);
  vWorld = world.xyz;
  vec3 out_ = normalize(mat3(modelMatrix) * vec3(position.xy, 0.0));
  vec3 axis = normalize(mat3(modelMatrix) * vec3(0.0, 0.0, 1.0));
  vec3 look = normalize(cameraPosition - world.xyz);
  vec3 side = normalize(look - axis * dot(look, axis) + 1e-5);
  vEdge = abs(dot(out_, side));
  gl_Position = projectionMatrix * viewMatrix * world;
}`,
      fragmentShader: /* glsl */ `
uniform float uPower, uNight, uLamps;
varying float vFar, vEdge;
varying vec3 vWorld;
${hazeChunk}
void main() {
  float light = pow(vEdge, 2.2) * pow(1.0 - vFar, 1.6) * uPower * (0.05 + 0.24 * uLamps);
  gl_FragColor = vec4(vec3(1.0, 0.86, 0.62) * light, 1.0);
  ${outputChunk}
}`,
    }),
  );
  beam.frustumCulled = false;
  beam.renderOrder = 27;
  beam.visible = false;
  return beam;
}
