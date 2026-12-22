// Author: Vu Le Minh
import * as Phaser from 'phaser';
import type { Kid } from '../logic/types';
import { depthOf, ISO, toScreen } from './iso';

const BARREL_TILT = 0.42; // the blaster is drawn pointing slightly up

export class KidView {
  private shadow: Phaser.GameObjects.Image;
  private body: Phaser.GameObjects.Image;
  private gun: Phaser.GameObjects.Image;
  private milk: Phaser.GameObjects.Image;
  private marker: Phaser.GameObjects.Triangle | null;
  private walk = 0;
  private left = false;

  constructor(scene: Phaser.Scene, readonly kid: Kid, isHero: boolean) {
    this.shadow = scene.add.image(0, 0, 'shadow').setScale(0.75);
    this.body = scene.add.image(0, 0, kid.id).setOrigin(0.5, 0.98).setScale(0.47);
    this.gun = scene.add.image(0, 0, 'blaster').setScale(0.33);
    this.milk = scene.add.image(0, 0, 'milk').setScale(0.3).setVisible(false);
    this.marker = isHero ? scene.add.triangle(0, 0, 0, 0, 22, 0, 11, 14, 0xf5c542).setStrokeStyle(3, 0x4a3528) : null;
  }

  update(kid: Kid, dt: number) {
    const p = toScreen(kid.pos);
    const depth = depthOf(kid.pos);
    const resting = kid.rest > 0;
    this.walk = kid.moving ? this.walk + dt * 11 : 0;
    const hop = Math.abs(Math.sin(this.walk)) * 6;
    // Aim direction as it looks on the screen.
    const ax = (kid.aim.x - kid.aim.y) * ISO.halfW;
    const ay = (kid.aim.x + kid.aim.y) * ISO.halfH;
    if (Math.abs(ax) > 6) this.left = ax < 0;

    this.shadow.setPosition(p.x, p.y).setDepth(20);
    this.body.setPosition(p.x, p.y - hop).setDepth(depth).setFlipX(this.left)
      .setRotation(Math.sin(this.walk) * 0.07)
      .setScale(0.47, resting ? 0.36 : 0.47)
      .setAlpha(kid.grace > 0 && !resting && Math.floor(kid.grace * 8) % 2 ? 0.55 : 1);

    const angle = Math.atan2(ay, ax);
    this.gun.setVisible(!resting).setFlipY(this.left)
      .setPosition(p.x + Math.cos(angle) * 20, p.y - 34 - hop + Math.sin(angle) * 12)
      .setRotation(angle + (this.left ? -BARREL_TILT : BARREL_TILT))
      .setDepth(depth + (ay < -8 ? -0.1 : 0.1));
    this.milk.setVisible(resting).setPosition(p.x + 16, p.y - 28).setDepth(depth + 0.1);
    this.marker?.setPosition(p.x, p.y - 108 - hop + Math.sin(performance.now() / 200) * 3).setDepth(depth + 0.2);
  }
}
