// Author: Vu Le Minh
// The upgrade screen. Opens after every wave and any time during one.
import * as Phaser from 'phaser';
import { sfx } from '../audio/sfx';
import { TEXT } from '../config/text';
import { COST, type UpgradeId } from '../config/tuning';
import { button, COLOR, label, panel } from '../entities/look';
import { BUILDINGS } from '../logic/world';
import type { GameScene } from './GameScene';

const ICON: Record<string, number> = { house: 0.3, lamp: 0.42, sprinkler: 0.6, tower: 0.42, cannon: 0.52 };

export class ShopScene extends Phaser.Scene {
  constructor() { super('shop'); }

  create() { this.render(); }

  private get host() { return this.scene.get('game') as GameScene; }

  private render() {
    this.children.removeAll(true);
    const w = this.host.world;
    const between = w.phase === 'cleared';
    this.add.rectangle(640, 360, 1280, 720, 0x2d3b2a, 0.45).setInteractive();
    panel(this, 640, 362, 1060, 680);
    label(this, 640, 62, between ? TEXT.waveClear : TEXT.shop, 46, '#356953');
    if (w.freePicks > 0) label(this, 640, 108, TEXT.freePick, 28, '#d9622b');
    this.add.image(990, 66, 'coin').setScale(0.5);
    label(this, 1050, 66, String(w.coins), 36);
    (['weapon', ...BUILDINGS] as UpgradeId[]).forEach((id, i) => this.card(id, 310 + (i % 3) * 330, 244 + Math.floor(i / 3) * 236));
    button(this, 640, 642, 320, 76, 0xcdeaa8, [label(this, 0, 0, between ? TEXT.next : TEXT.keepPlaying, 32)], () => {
      sfx.tap();
      this.scene.stop();
      this.host.closeShop();
    });
  }

  private card(id: UpgradeId, x: number, y: number) {
    const w = this.host.world;
    const cost = w.upgradeCost(id);
    const level = w.levelOf(id);
    const ok = w.canUpgrade(id);
    const isWeapon = id === 'weapon';
    const name = isWeapon ? TEXT.weapons[w.chosen] : TEXT.buildings[id];
    const icon = this.add.image(-96, -14, isWeapon ? w.chosen : id).setScale(isWeapon ? 0.66 : ICON[id]);
    const parts: Phaser.GameObjects.GameObject[] = [
      icon, label(this, 54, -78, name, name.length > 13 ? 21 : 25), label(this, 54, -48, TEXT.hints[id], 18),
    ];
    const top = COST[id].length;
    for (let i = 0; i < top; i++) {
      parts.push(this.add.image(54 + (i - (top - 1) / 2) * 34, -10, 'star').setScale(0.75).setTint(i < level ? 0xffffff : 0x9a9288).setAlpha(i < level ? 1 : 0.35));
    }
    if (cost === null) parts.push(label(this, 54, 50, TEXT.max, 30, '#356953'));
    else {
      const chip = this.add.graphics().fillStyle(ok ? 0x6cc04a : 0xc9c1b4).fillRoundedRect(-14, 24, 136, 50, 18).lineStyle(3, COLOR.outline).strokeRoundedRect(-14, 24, 136, 50, 18);
      parts.push(chip);
      if (w.freePicks > 0) parts.push(label(this, 54, 49, TEXT.free, 28, '#ffffff').setStroke('#4a3528', 5));
      else parts.push(this.add.image(24, 49, 'coin').setScale(0.36), label(this, 72, 49, String(cost), 28, '#ffffff').setStroke('#4a3528', 5));
    }
    const card = button(this, x, y, 312, 212, ok ? 0xfff3cf : 0xefeae0, parts, () => {
      if (!w.upgrade(id)) { sfx.bump(); return; }
      this.host.afterPurchase();
      this.render();
    });
    if (!ok && cost !== null) card.setAlpha(0.75);
  }
}
