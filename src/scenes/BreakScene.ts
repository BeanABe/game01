// Author: Vu Le Minh
// Between waves: one free pick in Easy, a small shop in Challenge.
import * as Phaser from 'phaser';
import { sfx } from '../audio/sfx';
import { TEXT } from '../config/text';
import type { UpgradeId } from '../config/tuning';
import { button, label, panel } from '../entities/look';
import { UPGRADES, type World } from '../logic/world';
import type { GameScene } from './GameScene';

const ICON: Record<UpgradeId, [string, number]> = { blaster: ['blaster', 0.95], sprinkler: ['sprinkler', 0.7], gate: ['heart', 2.4] };

export class BreakScene extends Phaser.Scene {
  constructor() { super('break'); }

  create() { this.render(); }

  private get host() { return this.scene.get('game') as GameScene; }

  private render() {
    this.children.removeAll(true);
    const w: World = this.host.world;
    const free = w.mode.freeUpgrade;
    this.add.rectangle(640, 360, 1280, 720, 0x2d3b2a, 0.4).setInteractive();
    panel(this, 640, free ? 325 : 375, 960, free ? 470 : 570);
    label(this, 640, 140, TEXT.waveClear, 52, '#356953');
    label(this, 640, 194, free ? TEXT.pickOne : TEXT.shop, 32);
    UPGRADES.forEach((id, i) => this.card(w, id, 340 + i * 300, free));
    if (free) return;
    this.add.image(300, 590, 'coin').setScale(0.55);
    label(this, 360, 590, String(w.coins), 38);
    button(this, 640, 590, 280, 80, 0xcdeaa8, [label(this, 0, 0, TEXT.next, 34)], () => this.leave());
  }

  private card(w: World, id: UpgradeId, x: number, free: boolean) {
    const cost = w.upgradeCost(id);
    const ok = w.canUpgrade(id);
    const [icon, scale] = ICON[id];
    const parts: Phaser.GameObjects.GameObject[] = [
      this.add.image(0, -56, icon).setScale(scale),
      label(this, 0, 42, TEXT.upgrades[id], 28),
      label(this, 0, 74, TEXT.upgradeHints[id], 19),
    ];
    if (cost === null) parts.push(label(this, 0, 114, TEXT.full, 28, '#356953'));
    else if (!free) parts.push(this.add.image(-26, 114, 'coin').setScale(0.34), label(this, 16, 114, String(cost), 28));
    const card = button(this, x, 372, 270, 290, ok ? 0xfff3cf : 0xe9e4da, parts, () => {
      if (!w.upgrade(id)) { sfx.bump(); return; }
      if (free) this.leave();
      else { this.flush(); this.render(); }
    });
    if (!ok) card.setAlpha(0.6);
  }

  /** The game scene draws new things as soon as they are bought. */
  private flush() {
    for (const e of this.host.world.takeEvents()) if (e.type === 'upgrade') this.host.showUpgrade(e.id);
  }

  private leave() {
    this.flush();
    this.host.continueGame('next');
    this.scene.stop();
  }
}
