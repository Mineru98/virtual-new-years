import { BufferAttribute, CylinderGeometry, DynamicDrawUsage, Euler, InstancedMesh, Matrix4, MeshLambertMaterial, Quaternion, Vector3 } from 'three';
import { tune } from './air';
import { ROAD_HALF, type Landscape } from './landscape';
import { pads } from './places';
import type { Terrain } from './terrain';

const EVERY = 10;
const HEIGHT = 0.82;
const TOUCH = 1.15;

interface Post {
  at: Vector3;
  /** 눕는 방향과 정도 */
  toward: number;
  lean: number;
  speed: number;
}

/**
 * 해안 도로 양옆에 늘어선 흰 기둥. 가까이에서 줄지어 지나가므로 빠르기가 눈에 보인다.
 * 말랑한 재질이라 부딪히면 휘었다가 다시 선다.
 */
export class RoadPosts {
  readonly mesh: InstancedMesh;
  private readonly posts: Post[] = [];
  private readonly moving = new Set<number>();
  private readonly matrix = new Matrix4();
  private readonly turn = new Quaternion();
  private readonly euler = new Euler();
  private readonly one = new Vector3(1, 1, 1);

  constructor(land: Landscape, terrain: Terrain) {
    const { points, tangents, length } = land.loop;
    const probe = new Vector3();
    const step = EVERY / (length / points.length);
    for (let k = 0; k < points.length - step / 2; k += step) {
      const i = Math.round(k) % points.length;
      for (const side of [-1, 1]) {
        const x = points[i].x - tangents[i].z * side * (ROAD_HALF + 0.55);
        const z = points[i].z + tangents[i].x * side * (ROAD_HALF + 0.55);
        // 광장이나 갈림길, 건물 앞에는 세우지 않는다.
        if (pads.some((pad) => Math.hypot(pad.x - x, pad.z - z) < pad.r + 1) || land.cape.points.some((point) => Math.hypot(point.x - x, point.z - z) < ROAD_HALF + 0.5)) continue;
        if (terrain.resolve(probe.set(x, 0, z), 0.7) > 0) continue;
        this.posts.push({ at: new Vector3(x, terrain.heightAt(x, z) - 0.04, z), toward: 0, lean: 0, speed: 0 });
      }
    }
    const geometry = new CylinderGeometry(0.045, 0.06, HEIGHT, 6, 6, false).translate(0, HEIGHT / 2, 0);
    const position = geometry.getAttribute('position');
    const color = new Float32Array(position.count * 3);
    for (let i = 0; i < position.count; i++) {
      const y = position.getY(i) / HEIGHT;
      color.set(y > 0.62 && y < 0.88 ? [0.95, 0.24, 0.06] : [0.86, 0.85, 0.8], i * 3);
    }
    geometry.setAttribute('color', new BufferAttribute(color, 3));
    // 주황색 띠는 반사판이라서 밤에도 보인다.
    const material = tune(new MeshLambertMaterial({ vertexColors: true }), (shader) => {
      shader.fragmentShader = shader.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance += vColor.rgb * mix(0.03, 0.62, smoothstep(0.6, 0.3, vColor.g));');
    });
    this.mesh = new InstancedMesh(geometry, material, this.posts.length);
    this.mesh.instanceMatrix.setUsage(DynamicDrawUsage);
    this.mesh.frustumCulled = false;
    this.posts.forEach((_, i) => this.place(i));
  }

  private place(i: number): void {
    const { at, toward, lean } = this.posts[i];
    this.turn.setFromEuler(this.euler.set(Math.cos(toward) * lean, 0, -Math.sin(toward) * lean));
    this.mesh.setMatrixAt(i, this.matrix.compose(at, this.turn, this.one));
  }

  /** 지나가는 차에 스친 기둥을 눕히고, 누운 기둥은 흔들리며 다시 세운다. 새로 부딪힌 기둥이 있으면 true이다. */
  update(dt: number, x: number, z: number, heading: number, speed: number): boolean {
    let hit = false;
    if (Math.abs(speed) > 0.5) {
      const sin = Math.sin(heading);
      const cos = Math.cos(heading);
      this.posts.forEach((post, i) => {
        const dx = post.at.x - x;
        const dz = post.at.z - z;
        const along = dx * sin + dz * cos;
        const across = dx * cos - dz * sin;
        if (Math.abs(along) > 1.9 || Math.abs(across) > TOUCH) return;
        if (!this.moving.has(i)) hit = true;
        post.toward = heading;
        post.lean = Math.sign(speed) * 1.45;
        post.speed = 0;
        this.moving.add(i);
      });
    }
    for (const i of this.moving) {
      const post = this.posts[i];
      post.speed += (-post.lean * 120 - post.speed * 5.5) * dt;
      post.lean = Math.max(-1.45, Math.min(1.45, post.lean + post.speed * dt));
      if (Math.abs(post.lean) < 0.004 && Math.abs(post.speed) < 0.05) {
        post.lean = 0;
        this.moving.delete(i);
      }
      this.place(i);
      this.mesh.instanceMatrix.needsUpdate = true;
    }
    return hit;
  }
}
