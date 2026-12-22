// Author: Vu Le Minh
import * as Phaser from 'phaser';
import { ENEMY } from '../config/tuning';
import type { Enemy } from '../logic/types';
import { depthOf, toScreen } from './iso';

export class EnemyView {
  private shadow: Phaser.GameObjects.Image;
  private body: Phaser.GameObjects.Image;
  private loot: Phaser.GameObjects.Image;
  private flash = 0;
  private lastX: number | null = null;
  private left = false;
  private clock = Math.random() * 6;

  constructor(scene: Phaser.Scene, kind: Enemy['kind']) {
    this.shadow = scene.add.image(0, 0, 'shadow').setScale(0.85);
    this.body = scene.add.image(0, 0, kind).setOrigin(0.5, 0.94).setScale(kind === 'dog' ? 0.58 : 0.52);
    this.loot = scene.add.image(0, 0, 'coin').setScale(0.3).setVisible(false);
  }

  hit() { this.flash = 0.15; }

  update(e: Enemy, dt: number) {
    this.clock += dt * 10;
    this.flash = Math.max(0, this.flash - dt);
    const p = toScreen(e.pos);
    const dx = this.lastX === null ? 0 : p.x - this.lastX;
    if (Math.abs(dx) > 0.15 && this.flash === 0) this.left = dx < 0;
    if (e.state === 'ram') this.left = false; // face the gate
    this.lastX = p.x;

    let lift = Math.abs(Math.sin(this.clock)) * 5;
    let lunge = 0;
    if (e.state === 'jumpIn' || e.state === 'jumpOut') lift = Math.sin((e.timer / ENEMY.jumpTime) * Math.PI) * 60;
    if (e.state === 'ram' && e.timer < 0.25) lunge = (0.25 - e.timer) * 50;
    if (e.state === 'steal') lift = 0;

    this.shadow.setPosition(p.x, p.y).setDepth(20);
    this.body.setPosition(p.x + lunge, p.y - lift - lunge * 0.5).setDepth(depthOf(e.pos)).setFlipX(this.left)
      .setRotation(Math.sin(this.clock) * 0.06 + (this.flash > 0 ? 0.18 : 0));
    if (this.flash > 0) this.body.setTint(0x9fdcff);
    else this.body.clearTint();
    this.loot.setVisible(e.loot > 0).setPosition(p.x, p.y - 78 - lift).setDepth(depthOf(e.pos) + 0.1);
  }

  destroy() {
    this.shadow.destroy();
    this.body.destroy();
    this.loot.destroy();
  }
}
