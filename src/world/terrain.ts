import type { Vector3 } from 'three';
import { slotAt } from '../areas/slots';
import type { Landscape } from './landscape';

/** 땅의 높이를 알려 주는 것 */
export interface Land {
  heightAt(x: number, z: number): number;
}

export type Collider =
  | { type: 'circle'; x: number; z: number; r: number }
  | { type: 'box'; x: number; z: number; hx: number; hz: number; ry: number };

/** 걸어서 오르내리는 바닥. 부두나 전망대처럼 땅 위에 놓인 평평한 면이다. */
export interface Deck {
  x: number;
  z: number;
  hx: number;
  hz: number;
  ry: number;
  y: number;
  /** 길이 방향(+z)으로 이만큼 높아진다. 계단이나 경사로에 쓴다. */
  rise?: number;
}

const CELL = 12;
const WALK_LIMIT = { west: -346, north: -338, south: 338 };
/** 발목까지만 들어갈 수 있다. */
const WADE = -0.22;

const key = (x: number, z: number): number => Math.floor((x + 600) / CELL) * 1000 + Math.floor((z + 600) / CELL);

/** 걸어 다니는 바닥과 벽. 방과 다른 나라는 멀리 떨어진 자리에 저마다의 바닥(patches)을 가진다. */
export class Terrain<L extends Land = Landscape> {
  /** 자리 번호별로 나눈, 방과 다른 나라의 바닥 */
  readonly patches = new Map<number, Terrain<Land>>();
  /** 카메라가 방 밖으로 나가지 않게 한다. */
  cage: ((goal: Vector3, focus: Vector3) => void) | null = null;
  private readonly cells = new Map<number, Collider[]>();
  private readonly decks: Deck[] = [];
  private readonly seats: Vector3[] = [];

  constructor(
    readonly land: L,
    /** 걸어 다닐 수 있는 범위. 없으면 섬의 범위를 쓴다. */
    private readonly within: ((x: number, z: number) => boolean) | null = null,
  ) {}

  private patch(x: number, z: number): Terrain<Land> | null {
    return this.patches.size > 0 ? (this.patches.get(slotAt(x, z)) ?? null) : null;
  }

  add(colliders: Collider[]): void {
    for (const collider of colliders) {
      const reach = collider.type === 'circle' ? collider.r : Math.hypot(collider.hx, collider.hz);
      for (let x = collider.x - reach; x <= collider.x + reach + CELL; x += CELL) {
        for (let z = collider.z - reach; z <= collider.z + reach + CELL; z += CELL) {
          const at = key(Math.min(x, collider.x + reach), Math.min(z, collider.z + reach));
          const list = this.cells.get(at);
          if (!list) this.cells.set(at, [collider]);
          else if (!list.includes(collider)) list.push(collider);
        }
      }
    }
  }

  addDeck(deck: Deck): void {
    this.decks.push(deck);
  }

  /** 앉는 자리의 발밑 높이를 알려 둔다. 상대의 화면에서도 같은 높이에 앉아 보이게 한다. */
  addSeat(at: Vector3): void {
    this.seats.push(at);
  }

  /** 앉는 자리를 치운다. */
  dropSeats(seats: readonly Vector3[]): void {
    for (const seat of seats) {
      const at = this.seats.indexOf(seat);
      if (at >= 0) this.seats.splice(at, 1);
    }
  }

  seatAt(x: number, z: number): number | null {
    return this.seats.find((seat) => Math.abs(seat.x - x) < 0.25 && Math.abs(seat.z - z) < 0.25)?.y ?? null;
  }

  private deckAt(x: number, z: number): number | null {
    let best: number | null = null;
    for (const deck of this.decks) {
      const dx = x - deck.x;
      const dz = z - deck.z;
      if (Math.abs(dx) > 90 || Math.abs(dz) > 90) continue;
      const cos = Math.cos(deck.ry);
      const sin = Math.sin(deck.ry);
      const lx = dx * cos - dz * sin;
      const lz = dx * sin + dz * cos;
      if (Math.abs(lx) > deck.hx || Math.abs(lz) > deck.hz) continue;
      const y = deck.y + (deck.rise ?? 0) * ((lz + deck.hz) / (deck.hz * 2));
      if (best === null || y > best) best = y;
    }
    return best;
  }

  heightAt(x: number, z: number): number {
    const patch = this.patch(x, z);
    if (patch) return patch.heightAt(x, z);
    const ground = this.land.heightAt(x, z);
    const deck = this.deckAt(x, z);
    return deck === null ? ground : Math.max(ground, deck);
  }

  /** 발을 디딜 수 있는 곳인지 확인한다. */
  open(x: number, z: number): boolean {
    const patch = this.patch(x, z);
    if (patch) return patch.open(x, z);
    if (this.within) return this.within(x, z) && this.heightAt(x, z) > WADE;
    if (x < WALK_LIMIT.west || z < WALK_LIMIT.north || z > WALK_LIMIT.south) return false;
    return this.heightAt(x, z) > WADE;
  }

  private near(x: number, z: number): readonly Collider[] {
    return this.cells.get(key(x, z)) ?? [];
  }

  /** 반지름이 radius인 원이 장애물과 겹치면 바깥으로 밀어낸다. 밀려난 거리를 돌려준다. */
  resolve(position: Vector3, radius: number): number {
    const patch = this.patch(position.x, position.z);
    if (patch) return patch.resolve(position, radius);
    const startX = position.x;
    const startZ = position.z;
    const seen = new Set<Collider>();
    for (const [ox, oz] of [[0, 0], [radius, 0], [-radius, 0], [0, radius], [0, -radius]]) {
      for (const collider of this.near(startX + ox, startZ + oz)) {
        if (seen.has(collider)) continue;
        seen.add(collider);
        this.push(position, radius, collider);
      }
    }
    return Math.hypot(position.x - startX, position.z - startZ);
  }

  private push(position: Vector3, radius: number, collider: Collider): void {
    const dx = position.x - collider.x;
    const dz = position.z - collider.z;
    if (collider.type === 'circle') {
      const distance = Math.hypot(dx, dz);
      const reach = collider.r + radius;
      if (distance >= reach) return;
      const scale = distance > 1e-5 ? reach / distance : 0;
      position.x = collider.x + (scale ? dx * scale : reach);
      position.z = collider.z + (scale ? dz * scale : 0);
      return;
    }
    const cos = Math.cos(collider.ry);
    const sin = Math.sin(collider.ry);
    let lx = dx * cos - dz * sin;
    let lz = dx * sin + dz * cos;
    const nearX = Math.max(-collider.hx, Math.min(collider.hx, lx));
    const nearZ = Math.max(-collider.hz, Math.min(collider.hz, lz));
    const gapX = lx - nearX;
    const gapZ = lz - nearZ;
    const gap = Math.hypot(gapX, gapZ);
    if (gap >= radius) return;
    if (gap > 1e-5) {
      lx = nearX + (gapX / gap) * radius;
      lz = nearZ + (gapZ / gap) * radius;
    } else if (collider.hx - Math.abs(lx) < collider.hz - Math.abs(lz)) {
      lx = Math.sign(lx || 1) * (collider.hx + radius);
    } else {
      lz = Math.sign(lz || 1) * (collider.hz + radius);
    }
    position.x = collider.x + lx * cos + lz * sin;
    position.z = collider.z - lx * sin + lz * cos;
  }

  /** 카메라가 건물이나 언덕 속으로 들어가지 않도록 목표 지점까지 갈 수 있는 거리의 비율을 구한다. */
  clearance(from: Vector3, to: Vector3, margin: number): number {
    const patch = this.patch(from.x, from.z);
    if (patch) return patch.clearance(from, to, margin);
    const steps = 12;
    for (let i = 2; i <= steps; i++) {
      const t = i / steps;
      const x = from.x + (to.x - from.x) * t;
      const y = from.y + (to.y - from.y) * t;
      const z = from.z + (to.z - from.z) * t;
      const ground = this.land.heightAt(x, z);
      // 건물보다 높이 떠 있으면 벽을 신경 쓰지 않는다.
      if (ground > y - 0.15 || (y < ground + 8 && this.blocked(x, z, margin))) return (i - 1) / steps;
    }
    return 1;
  }

  /** 방 안에서는 카메라를 벽 안쪽에 둔다. */
  confine(goal: Vector3, focus: Vector3): void {
    const patch = this.patch(focus.x, focus.z);
    if (patch) patch.confine(goal, focus);
    else this.cage?.(goal, focus);
  }

  private blocked(x: number, z: number, margin: number): boolean {
    return this.near(x, z).some((collider) => {
      const dx = x - collider.x;
      const dz = z - collider.z;
      if (collider.type === 'circle') return collider.r > 1 && Math.hypot(dx, dz) < collider.r + margin;
      if (Math.min(collider.hx, collider.hz) < 1) return false;
      const cos = Math.cos(collider.ry);
      const sin = Math.sin(collider.ry);
      return Math.abs(dx * cos - dz * sin) < collider.hx + margin && Math.abs(dx * sin + dz * cos) < collider.hz + margin;
    });
  }
}
