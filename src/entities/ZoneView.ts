// Author: Vu Le Minh
// A mark on the grass that fills up, with something falling towards it.
import * as Phaser from 'phaser';
import type { Zone } from '../logic/types';
import { ISO, toScreen } from './iso';

export class ZoneView {
  private mark: Phaser.GameObjects.Graphics;
  private item: Phaser.GameObjects.Image | null;

  constructor(scene: Phaser.Scene, zone: Zone) {
    const p = toScreen(zone.pos);
    this.mark = scene.add.graphics({ x: p.x, y: p.y }).setDepth(22);
    this.item = zone.look === 'stomp' ? null : scene.add.image(p.x, p.y, zone.look).setScale(0.5).setDepth(610);
  }

  update(z: Zone) {
    const t = Phaser.Math.Clamp(1 - z.timer / z.total, 0, 1);
    const [w, h] = [z.r * ISO.halfW * 2 * Math.SQRT2, z.r * ISO.halfH * 2 * Math.SQRT2];
    this.mark.clear().fillStyle(0xff6b4a, 0.35).fillEllipse(0, 0, w, h)
      .fillStyle(0xff6b4a, 0.5).fillEllipse(0, 0, w * t, h * t)
      .lineStyle(4, 0xe8584f, 0.9).strokeEllipse(0, 0, w, h);
    if (!this.item) return;
    // Thrown high by the boss, then straight down onto the mark.
    const [a, b] = [toScreen(z.from), toScreen(z.pos)];
    this.item.setPosition(a.x + (b.x - a.x) * t, a.y - 90 + (b.y - a.y + 80) * t - Math.sin(t * Math.PI) * 230).setRotation(t * 11);
  }

  destroy() {
    this.mark.destroy();
    this.item?.destroy();
  }
}
