// Author: Vu Le Minh
// A mark on the grass that fills up, with something falling towards it.
import { MathUtils } from 'three';
import type { Zone } from '../logic/types';
import type { Decal } from '../three/Decals';
import type { SprayKind } from '../three/Effects';
import type { Stage } from '../three/Stage';
import type { ShapeId } from '../three/shapes';

interface Look {
  shape: ShapeId; color: number; size: number;
  way: 'tumble' | 'nose' | 'spin' | 'flicker'; // turns over; nose first; around itself; stands up like a flame
  trail?: [SprayKind, number]; // what it loses on the way, and how big
  glow?: number;
}
const THING: Record<Exclude<Zone['look'], 'stomp'>, Look> = {
  peel: { shape: 'peel', color: 0xffd93b, size: 0.62, way: 'tumble' },
  fish: { shape: 'fish', color: 0x7fb3d9, size: 0.95, way: 'tumble', trail: ['water', 0.13] },
  snowball: { shape: 'ball', color: 0xf6fbff, size: 0.52, way: 'tumble', trail: ['snowdust', 0.24] },
  icicle: { shape: 'shard', color: 0x9fdcff, size: 0.85, way: 'spin', trail: ['ice', 0.12], glow: 0x8fd8ff },
  paint: { shape: 'blob', color: 0x74d63a, size: 0.66, way: 'nose', trail: ['green', 0.15] },
  cream: { shape: 'swirl', color: 0xfff1dc, size: 0.72, way: 'spin', trail: ['cream', 0.13] },
  water: { shape: 'splash', color: 0x35b6e8, size: 0.72, way: 'nose', trail: ['water', 0.14] },
  soup: { shape: 'soup', color: 0xf7a42e, size: 0.74, way: 'tumble', trail: ['broth', 0.15] },
  beans: { shape: 'ball', color: 0x9c3b32, size: 0.26, way: 'tumble' },
  flame: { shape: 'foxflame', color: 0x2f7dff, size: 0.85, way: 'flicker', trail: ['foxfire', 0.3], glow: 0x3f8cff },
  splash: { shape: 'waterballoon', color: 0x4fb4f0, size: 0.6, way: 'nose' },
};
const EVERY = 0.05; // seconds between two bits of the trail

export class ZoneView {
  private mark: Decal | null;
  private next = 0;

  constructor(private stage: Stage, zone: Zone) { this.mark = stage.decals.ring(zone.look === 'splash'); }

  update(z: Zone, dt: number) {
    const t = MathUtils.clamp(1 - z.timer / z.total, 0, 1);
    // Turns slowly, and beats faster and faster.
    const beat = Math.sin(t * t * 26) * 0.03 * t;
    this.mark?.spot(z.pos, z.r * 2.12 * (0.7 + 0.3 * Math.min(1, t * 7)) * (1 + beat), z.id + t * 1.3).light(Math.min(1, 0.3 + t * 7), t);
    if (z.look === 'stomp') return;
    // Thrown high, then straight down onto the mark.
    const { fx } = this.stage;
    const { shape, color, size, way, trail, glow } = THING[z.look];
    const at = (k: number) => ({ x: z.from.x + (z.pos.x - z.from.x) * k, y: 1.5 * (1 - k) + Math.sin(k * Math.PI) * 3.2 + 0.15, z: z.from.y + (z.pos.y - z.from.y) * k });
    const p = at(t);
    const late = z.id * 2 + t * 40;
    if (glow) fx.halo(p, size * 2.6, glow, 0.6);
    if (way === 'nose') {
      const q = at(t + 0.02);
      const long = 1 + 0.08 * Math.sin(late);
      fx.show(shape, p, { size: [size / long, size / long, size * long], color, along: { x: q.x - p.x, y: q.y - p.y, z: q.z - p.z || 1e-4 } });
    } else if (way === 'flicker') fx.show(shape, p, { size: [size, size * (1.25 + 0.2 * Math.sin(late)), size], color, turn: Math.PI / 4, roll: Math.sin(late * 0.6) * 0.22 });
    else if (way === 'spin') fx.show(shape, p, { size: shape === 'shard' ? [size * 0.65, size, size * 0.65] : size, color, turn: z.id + t * 9, tip: Math.sin(t * 9) * 0.2 });
    else fx.show(shape, p, { size, color, turn: z.id + t * 5, tip: t * 9 });
    if (z.look === 'beans') for (const [x, y] of [[0.2, 0.1], [-0.16, 0.18], [0.02, -0.2]]) fx.show('ball', { x: p.x + x, y: p.y + y, z: p.z - x }, { size: size * 0.85, color });
    if (z.look === 'soup') fx.show('naruto', { x: p.x + Math.cos(t * 9) * 0.42, y: p.y + 0.1 + Math.sin(t * 9) * 0.3, z: p.z - Math.cos(t * 9) * 0.42 }, { size: 0.42, color: 0xfffaf2, turn: Math.PI / 4 + Math.sin(t * 8) * 0.6, roll: t * 8 });
    this.next -= dt;
    if (!trail || this.next > 0 || dt === 0 || t > 0.94) return;
    this.next = EVERY;
    const off = () => (Math.random() - 0.5) * 0.7;
    fx.drift(trail[0], p, { x: off(), y: off() + 0.2, z: off() }, trail[1] * (0.75 + Math.random() * 0.5), 0.5);
  }

  destroy() { this.stage.decals.remove(this.mark); }
}
