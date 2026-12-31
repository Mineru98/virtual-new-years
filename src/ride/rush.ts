import { AdditiveBlending, BoxGeometry, DynamicDrawUsage, InstancedMesh, Matrix4, MeshBasicMaterial, Quaternion, Vector3 } from 'three';
import { MOVING_LAYER } from '../core/engine';

const COUNT = 46;
const AHEAD = 46;
const BEHIND = 4;

/** 빨리 달릴 때 옆으로 스쳐 가는 바람 줄기. 제자리에 떠 있어서 달리는 만큼 뒤로 흘러간다. */
export class Rush {
  readonly mesh = new InstancedMesh(
    new BoxGeometry(0.012, 0.012, 1),
    new MeshBasicMaterial({ color: '#fff4e2', transparent: true, opacity: 0, blending: AdditiveBlending, depthWrite: false, fog: false }),
    COUNT,
  );
  private readonly at = Array.from({ length: COUNT }, () => new Vector3(0, -1000, 0));
  private readonly forward = new Vector3();
  private readonly side = new Vector3();
  private readonly offset = new Vector3();
  private readonly turn = new Quaternion();
  private readonly up = new Vector3(0, 1, 0);
  private readonly scale = new Vector3(1, 1, 1);
  private readonly matrix = new Matrix4();
  private level = 0;

  constructor() {
    this.mesh.instanceMatrix.setUsage(DynamicDrawUsage);
    this.mesh.frustumCulled = false;
    this.mesh.visible = false;
    this.mesh.layers.set(MOVING_LAYER);
  }

  /** wish는 0에서 1 사이의 세기이다. */
  update(dt: number, center: Vector3, heading: number, speed: number, wish: number): void {
    this.level += (wish - this.level) * (1 - Math.exp(-3 * dt));
    const visible = this.level > 0.02;
    if (visible && !this.mesh.visible) for (const at of this.at) at.y = -1000;
    this.mesh.visible = visible;
    if (!visible) return;
    this.forward.set(Math.sin(heading), 0, Math.cos(heading));
    this.side.set(this.forward.z, 0, -this.forward.x);
    this.turn.setFromAxisAngle(this.up, heading);
    this.scale.set(1, 1, Math.min(5, 0.8 + speed * 0.12));
    this.mesh.material.opacity = this.level * 0.42;
    this.at.forEach((at, i) => {
      const fresh = at.y < -900;
      const along = this.offset.subVectors(at, center).dot(this.forward);
      const across = this.offset.dot(this.side);
      // 곡선을 돌다가 차와 카메라 앞을 가로지르게 된 줄기는 치운다.
      const crossing = along < 9 && Math.hypot(across, this.offset.y - 1) < 2.3;
      if (fresh || crossing || along < -BEHIND || along > AHEAD + 8 || Math.abs(across) > 14) {
        // 차에 너무 가까우면 눈에 거슬리므로 둘레에만 둔다.
        const angle = Math.random() * Math.PI;
        const away = 3 + Math.random() * 5;
        const front = fresh ? -BEHIND + Math.random() * (AHEAD + BEHIND) : AHEAD * (0.7 + Math.random() * 0.3);
        at.copy(center).addScaledVector(this.forward, front).addScaledVector(this.side, Math.cos(angle) * away);
        at.y = center.y + 0.35 + Math.sin(angle) * away * 0.8;
      }
      this.mesh.setMatrixAt(i, this.matrix.compose(at, this.turn, this.scale));
    });
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}
