// Author: Vu Le Minh
// A mark on the grass that fills up, with something falling towards it.
import * as Phaser from 'phaser';
import type { Zone } from '../logic/types';
import type { Stage } from '../three/Stage';
import type { ShapeId } from '../three/shapes';
import { ISO, toScreen } from './iso';

const THING: Record<Exclude<Zone['look'], 'stomp'>, { shape: ShapeId; color: number; size: number | [number, number, number] }> = {
  peel: { shape: 'peel', color: 0xffd93b, size: 0.62 }, fish: { shape: 'fish', color: 0x7fb3d9, size: 0.95 }, snowball: { shape: 'ball', color: 0xf6fbff, size: 0.5 },
  icicle: { shape: 'shard', color: 0x9fdcff, size: [0.55, 0.85, 0.55] }, paint: { shape: 'ball', color: 0x5bc46a, size: 0.44 }, cream: { shape: 'cloud', color: 0xfff1dc, size: 0.6 },
  water: { shape: 'ball', color: 0x55d6dc, size: 0.6 },
  beans: { shape: 'ball', color: 0x9c3b32, size: 0.36 }, flame: { shape: 'flame', color: 0x46b4ff, size: [0.7, 0.95, 0.7] },
  splash: { shape: 'ball', color: 0x4fb4f0, size: 0.56 },
};

export class ZoneView {
  private mark: Phaser.GameObjects.Graphics;

  constructor(scene: Phaser.Scene, private stage: Stage, zone: Zone) {
    const p = toScreen(zone.pos);
    this.mark = scene.add.graphics({ x: p.x, y: p.y }).setDepth(22);
  }

  update(z: Zone) {
    const t = Phaser.Math.Clamp(1 - z.timer / z.total, 0, 1);
    const [w, h] = [z.r * ISO.halfW * 2 * Math.SQRT2, z.r * ISO.halfH * 2 * Math.SQRT2];
    const [fill, line] = z.look === 'splash' ? [0x5bb8ec, 0x2f7fb5] : [0xff6b4a, 0xe8584f]; // blue is ours, red is dangerous
    this.mark.clear().fillStyle(fill, 0.35).fillEllipse(0, 0, w, h)
      .fillStyle(fill, 0.5).fillEllipse(0, 0, w * t, h * t)
      .lineStyle(4, line, 0.9).strokeEllipse(0, 0, w, h);
    if (z.look === 'stomp') return;
    // Thrown high, then straight down onto the mark.
    const { shape, color, size } = THING[z.look];
    this.stage.fx.show(shape, {
      x: z.from.x + (z.pos.x - z.from.x) * t, y: 1.5 * (1 - t) + Math.sin(t * Math.PI) * 3.2 + 0.15, z: z.from.y + (z.pos.y - z.from.y) * t,
    }, { size, color, turn: z.id + t * 5, tip: z.look === 'icicle' || z.look === 'flame' ? 0 : t * 9 });
  }

  destroy() { this.mark.destroy(); }
}
