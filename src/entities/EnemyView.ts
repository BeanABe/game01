// Author: Vu Le Minh
import * as Phaser from 'phaser';
import { ENEMY, type EnemyKind } from '../config/tuning';
import type { Enemy } from '../logic/types';
import { depthOf, toScreen } from './iso';

/** scale, how far it rocks, how high it hops, steps per second, drawn facing right? */
const LOOK: Record<EnemyKind, { scale: number; rock: number; hop: number; pace: number; right: boolean }> = {
  dog: { scale: 0.56, rock: 0.07, hop: 7, pace: 13, right: true },
  cat: { scale: 0.52, rock: 0.05, hop: 4, pace: 11, right: true },
  thief: { scale: 0.48, rock: 0.08, hop: 4, pace: 8, right: true },
  dizzy: { scale: 0.48, rock: 0.24, hop: 3, pace: 5, right: false },
  thug: { scale: 0.54, rock: 0.07, hop: 3, pace: 6, right: true },
  alien: { scale: 0.48, rock: 0.05, hop: 0, pace: 3, right: true },
  zombie: { scale: 0.48, rock: 0.1, hop: 2, pace: 5, right: false },
};

export class EnemyView {
  private shadow: Phaser.GameObjects.Image;
  private body: Phaser.GameObjects.Image;
  private loot: Phaser.GameObjects.Image;
  private stars: Phaser.GameObjects.Image;
  private bar: Phaser.GameObjects.Graphics;
  private flash = 0;
  private left: boolean;
  private lastX: number | null = null;

  constructor(scene: Phaser.Scene, private kind: EnemyKind) {
    this.shadow = scene.add.image(0, 0, 'shadow').setScale(kind === 'thug' ? 1.2 : 0.95);
    this.body = scene.add.image(0, 0, kind).setOrigin(0.5, 0.97);
    this.loot = scene.add.image(0, 0, 'coin').setScale(0.32).setVisible(false);
    this.stars = scene.add.image(0, 0, 'spiral').setVisible(false);
    this.bar = scene.add.graphics();
    this.left = false;
  }

  hit() { this.flash = 0.14; }

  update(e: Enemy, dt: number) {
    const look = LOOK[this.kind];
    this.flash = Math.max(0, this.flash - dt);
    const p = toScreen(e.pos);
    const dx = this.lastX === null ? (e.outward.x ? -1 : 1) : p.x - this.lastX;
    if (Math.abs(dx) > 0.12 && this.flash === 0) this.left = dx < 0;
    if (e.state === 'ram') this.left = e.outward.x > 0; // face the fence
    this.lastX = p.x;

    const still = e.stun > 0 || e.state === 'steal';
    const step = still ? 0 : Math.sin(e.age * look.pace);
    let lift = Math.abs(step) * look.hop;
    if (this.kind === 'alien') lift = 22 + Math.sin(e.age * 3) * 6; // floats
    if (e.state === 'climbIn' || e.state === 'climbOut') lift += Math.sin((e.timer / ENEMY.climbTime) * Math.PI) * 62;
    const lunge = e.state === 'ram' && e.timer < 0.25 && !still ? (0.25 - e.timer) * 60 : 0;
    const depth = depthOf(e.pos);
    const y = p.y - lift - lunge * 0.5;

    this.shadow.setPosition(p.x, p.y).setDepth(20);
    this.body.setPosition(p.x + (this.left ? -lunge : lunge), y).setDepth(depth)
      .setFlipX(this.left === look.right)
      .setRotation(step * look.rock + (this.flash > 0 ? 0.16 * (this.left ? -1 : 1) : 0))
      .setScale(look.scale * (1 + Math.abs(step) * 0.03), look.scale * (1 - Math.abs(step) * 0.04));
    if (this.flash > 0) this.body.setTint(0x9fdcff);
    else if (e.slow > 0) this.body.setTint(0xd8c8ff);
    else this.body.clearTint();

    const top = y - this.body.displayHeight;
    this.loot.setVisible(e.loot > 0).setPosition(p.x, top - 16).setDepth(depth + 0.1);
    this.stars.setVisible(e.stun > 0 || e.slow > 0).setPosition(p.x, top - 4).setRotation(Math.sin(e.age * 6) * 0.3).setDepth(depth + 0.1);
    this.bar.clear();
    if (e.hp < e.maxHp && e.hp > 0) {
      const w = this.kind === 'thug' ? 64 : 44;
      this.bar.setDepth(depth + 0.1).fillStyle(0x4a3528).fillRoundedRect(p.x - w / 2 - 2, top - 14, w + 4, 10, 5);
      this.bar.fillStyle(0x7ed957).fillRoundedRect(p.x - w / 2, top - 12, Math.max(6, (w * e.hp) / e.maxHp), 6, 3);
    }
  }

  destroy() {
    for (const o of [this.shadow, this.body, this.loot, this.stars, this.bar]) o.destroy();
  }
}
