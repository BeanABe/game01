// Author: Vu Le Minh
import * as Phaser from 'phaser';
import { YARD, type BuildingId } from '../config/tuning';
import type { Vec } from '../logic/types';
import { depthOf, toScreen } from './iso';

const LOOK = {
  lamp: { scale: 0.42, spots: [YARD.lamp, YARD.lamp2] },
  sprinkler: { scale: 0.5, spots: [YARD.sprinkler] },
  tower: { scale: 0.52, spots: [YARD.tower] },
  cannon: { scale: 0.46, spots: [YARD.cannon] },
} as const;
type Built = keyof typeof LOOK;

export class BuildingsView {
  private shown: Partial<Record<Built, number>> = {};
  private art: Partial<Record<Built, Phaser.GameObjects.Image[]>> = {};
  private stars: Partial<Record<Built, Phaser.GameObjects.Image[]>> = {};
  private glows: Phaser.GameObjects.Image[] = [];
  private night = 0;
  private lampRadius = 0;
  private cozy = false; // the healing lamp glows pink

  constructor(private scene: Phaser.Scene) {}

  update(levels: Record<BuildingId, number>, lampRadius: number, cozy: boolean) {
    this.lampRadius = lampRadius;
    this.cozy = cozy;
    for (const id of Object.keys(LOOK) as Built[]) {
      const level = levels[id];
      if (level === (this.shown[id] ?? 0)) continue;
      this.shown[id] = level;
      this.build(id, level);
    }
  }

  /** Lamps are faint by day and bright at night (0..1). */
  setNight(night: number) {
    this.night = night;
    for (const g of this.glows) g.setAlpha(0.3 + night * 0.7);
  }

  /** A small kick when a tower fires; returns where the shot starts on the screen. */
  fire(id: 'tower' | 'cannon' | 'sprinkler'): Vec {
    const img = this.art[id]?.[0];
    const p = toScreen(YARD[id]);
    if (img) {
      const s = LOOK[id].scale;
      this.scene.tweens.killTweensOf(img);
      img.setScale(s);
      this.scene.tweens.add({ targets: img, scaleX: s * 1.08, scaleY: s * 0.9, duration: 70, yoyo: true });
    }
    return { x: p.x, y: p.y - (id === 'tower' ? 100 : 62) };
  }

  private build(id: Built, level: number) {
    const { scale, spots } = LOOK[id];
    if (!this.art[id]) {
      this.art[id] = spots.map((at) => {
        const p = toScreen(at);
        this.scene.add.image(p.x, p.y, 'shadow').setScale(id === 'lamp' ? 0.7 : 1.3).setDepth(20);
        return this.scene.add.image(p.x, p.y + 10, id).setOrigin(0.5, 1).setScale(scale).setDepth(depthOf(at));
      });
      if (id === 'lamp') {
        this.glows = spots.map((at) => {
          const p = toScreen(at);
          return this.scene.add.image(p.x, p.y, 'glow').setDepth(701).setBlendMode(Phaser.BlendModes.ADD);
        });
      }
    }
    if (id === 'lamp') {
      const r = this.lampRadius * 56 * 1.42;
      for (const g of this.glows) g.setDisplaySize(r * 2, r * 1.05).setTint(this.cozy ? 0xff9fc0 : 0xffffff);
      this.setNight(this.night);
    }
    for (const img of this.art[id]!) {
      this.scene.tweens.add({ targets: img, scaleY: { from: scale * 0.2, to: scale }, duration: 350, ease: 'Back.out' });
    }
    // One star per level under each building.
    for (const s of this.stars[id] ?? []) s.destroy();
    const first = toScreen(spots[0]);
    this.stars[id] = Array.from({ length: level }, (_, i) =>
      this.scene.add.image(first.x + (i - (level - 1) / 2) * 17, first.y + 16, 'star').setScale(0.42).setDepth(depthOf(spots[0]) + 30));
  }
}
