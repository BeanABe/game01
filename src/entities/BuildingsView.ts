// Author: Vu Le Minh
// The helpers in the yard: lamps, sprinkler, tower and cannon. Each one can be carried to another spot.
import * as Phaser from 'phaser';
import { SPOT_OWNER, SPOTS, type SpotId } from '../config/tuning';
import type { Vec } from '../logic/types';
import type { World } from '../logic/world';
import { depthOf, ISO, toScreen } from './iso';

const SCALE: Record<SpotId, number> = { lamp: 0.42, lamp2: 0.42, sprinkler: 0.5, tower: 0.52, cannon: 0.46 };
const IDS = Object.keys(SPOTS) as SpotId[];

interface Piece { level: number; art: Phaser.GameObjects.Image; shadow: Phaser.GameObjects.Image; glow: Phaser.GameObjects.Image | null; stars: Phaser.GameObjects.Image[] }

export class BuildingsView {
  private pieces = new Map<SpotId, Piece>();
  private night = 0;
  private range: Phaser.GameObjects.Graphics;

  constructor(private scene: Phaser.Scene, private world: World) {
    this.range = scene.add.graphics().setDepth(22);
  }

  update() {
    for (const id of IDS) {
      const level = this.world.buildings[SPOT_OWNER[id]];
      if (!level) continue;
      const piece = this.pieces.get(id) ?? this.build(id);
      if (piece.level !== level) this.grow(id, piece, level);
      this.place(id, piece);
    }
  }

  /** Lamps are faint by day and bright at night (0..1). */
  setNight(night: number) { this.night = night; }

  /** A small kick when a tower fires; returns where the shot starts on the screen. */
  fire(id: 'tower' | 'cannon' | 'sprinkler'): Vec {
    const img = this.pieces.get(id)?.art;
    const p = toScreen(this.world.spots[id]);
    if (img) {
      const s = SCALE[id];
      this.scene.tweens.killTweensOf(img);
      img.setScale(s);
      this.scene.tweens.add({ targets: img, scaleX: s * 1.08, scaleY: s * 0.9, duration: 70, yoyo: true });
    }
    return { x: p.x, y: p.y - (id === 'tower' ? 100 : 62) };
  }

  /** The helper under a finger, if any. */
  at(x: number, y: number): SpotId | null {
    let best: SpotId | null = null;
    let top = 75;
    for (const [id, piece] of this.pieces) {
      const d = Math.hypot(piece.art.x - x, piece.art.y - piece.art.displayHeight / 2 - y);
      if (d < top) { best = id; top = d; }
    }
    return best;
  }

  /** While helpers are being moved they hop a little, and the held one shows how far it reaches. */
  arrange(on: boolean, held: SpotId | null) {
    this.range.clear();
    const t = this.scene.time.now / 160;
    for (const [id, { art }] of this.pieces) {
      const lift = !on ? 0 : id === held ? 14 : Math.abs(Math.sin(t)) * 6;
      art.setY(toScreen(this.world.spots[id]).y + 10 - lift).setTint(id === held ? 0xfff0a8 : 0xffffff);
    }
    if (!on || !held) return;
    const p = toScreen(this.world.spots[held]);
    const r = this.world.reachOf(held);
    const [w, h] = [r * ISO.halfW * 2 * Math.SQRT2, r * ISO.halfH * 2 * Math.SQRT2];
    this.range.fillStyle(0xfff3a8, 0.28).fillEllipse(p.x, p.y, w, h).lineStyle(4, 0xe08a1e, 0.9).strokeEllipse(p.x, p.y, w, h);
  }

  private build(id: SpotId): Piece {
    const lamp = SPOT_OWNER[id] === 'lamp';
    const piece: Piece = {
      level: 0, stars: [],
      shadow: this.scene.add.image(0, 0, 'shadow').setScale(lamp ? 0.7 : 1.3).setDepth(20),
      art: this.scene.add.image(0, 0, SPOT_OWNER[id]).setOrigin(0.5, 1).setScale(SCALE[id]),
      glow: lamp ? this.scene.add.image(0, 0, 'glow').setDepth(701).setBlendMode(Phaser.BlendModes.ADD) : null,
    };
    this.pieces.set(id, piece);
    return piece;
  }

  private grow(id: SpotId, piece: Piece, level: number) {
    piece.level = level;
    this.scene.tweens.add({ targets: piece.art, scaleY: { from: SCALE[id] * 0.2, to: SCALE[id] }, duration: 350, ease: 'Back.out' });
    for (const s of piece.stars) s.destroy();
    piece.stars = Array.from({ length: level }, () => this.scene.add.image(0, 0, 'star').setScale(0.42)); // one star per level
  }

  private place(id: SpotId, piece: Piece) {
    const at = this.world.spots[id];
    const p = toScreen(at);
    piece.shadow.setPosition(p.x, p.y);
    piece.art.setPosition(p.x, p.y + 10).setDepth(depthOf(at));
    piece.stars.forEach((s, i) => s.setPosition(p.x + (i - (piece.level - 1) / 2) * 17, p.y + 16).setDepth(depthOf(at) + 0.5));
    if (!piece.glow) return;
    const r = this.world.lampRadius * 56 * 1.42;
    // The healing lamp glows pink.
    piece.glow.setPosition(p.x, p.y).setDisplaySize(r * 2, r * 1.05).setTint(this.world.paths.lamp === 1 ? 0xff9fc0 : 0xffffff).setAlpha(0.3 + this.night * 0.7);
  }
}
