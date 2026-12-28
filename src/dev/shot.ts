import { Vector3 } from 'three';
import { Assets } from '../core/assets';
import { Engine } from '../core/engine';
import { detectQuality } from '../core/quality';
import { Avatar } from '../player/avatar';
import { Car } from '../ride/car';
import { World } from '../world/world';

/** 자동 캡처용 화면. 위치와 시각을 지정해서 한 장면만 그린다. */
const engine = new Engine(document.querySelector('#stage') as HTMLCanvasElement, detectQuality());
const assets = new Assets(engine.renderer);
await assets.init([]);
const [world, a, b] = await Promise.all([World.load(engine, assets), assets.model('character-a.glb'), assets.model('character-b.glb')]);
const people = [new Avatar(a), new Avatar(b)];
engine.scene.add(...people.map(({ group }) => group));
const car = new Car(world.car, world.terrain);
engine.scene.add(car.group);
let time = 40;
engine.renderer.info.autoReset = false;
Object.assign(window, {
  engine,
  world,
  people,
  car,
  Vector3,
  view(options: { from: number[]; to: number[]; minutes: number; people?: [number, number, number][]; car?: [number, number, number]; clip?: string; fov?: number; ground?: boolean }) {
    const { camera } = engine;
    world.minutes = options.minutes;
    const lift = (p: number[]) => new Vector3(p[0], options.ground === false ? p[1] : world.terrain.heightAt(p[0], p[2]) + p[1], p[2]);
    camera.position.copy(lift(options.from));
    camera.lookAt(lift(options.to));
    if (options.fov) camera.fov = options.fov;
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
    options.people?.forEach(([x, z, h], i) => {
      people[i].group.position.set(x, world.terrain.heightAt(x, z), z);
      people[i].group.rotation.y = h;
      if (options.clip) people[i].setBase(options.clip as never);
      for (let k = 0; k < 20; k++) people[i].update(0.05);
    });
    if (options.car) car.place(...options.car);
    time += 0.5;
    world.update(2, time, options.people ? people[0].group.position : lift(options.to));
    world.update(2, time, options.people ? people[0].group.position : lift(options.to));
    engine.renderer.info.reset();
    engine.renderer.render(engine.scene, camera);
    const { render, memory } = engine.renderer.info;
    return { calls: render.calls, triangles: render.triangles, textures: memory.textures, geometries: memory.geometries };
  },
});
document.documentElement.dataset.ready = 'true';
