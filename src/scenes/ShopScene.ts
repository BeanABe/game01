// Author: Vu Le Minh
// The upgrade screen. Opens after every wave and any time during one.
import * as Phaser from 'phaser';
import { sfx } from '../audio/sfx';
import { TEXT } from '../config/text';
import { COST, isPath, type PathId, type UpgradeId } from '../config/tuning';
import { button, COLOR, fit, label, panel } from '../entities/look';
import { helperModel, houseModel, weaponModel } from '../config/models';
import { THEMES } from '../entities/themes';
import { BUILDINGS } from '../logic/world';
import { COVER, frame } from '../view';
import type { GameScene } from './GameScene';

export class ShopScene extends Phaser.Scene {
  constructor() { super('shop'); }

  private rung = false;

  create({ again = false } = {}) {
    frame(this);
    this.rung = again; // the stars ring in only once
    this.render();
    const openedAt = performance.now();
    this.input.keyboard?.on('keydown', (e: KeyboardEvent) => {
      if (e.repeat || performance.now() - openedAt < 500) return; // the press that opened it does not close it
      if (e.code === 'Space') this.leave();
      if (e.code === 'KeyM' && this.host.world.hasHelpers) this.arrange();
    });
  }

  private leave() {
    sfx.tap();
    this.scene.stop();
    this.host.closeShop();
  }

  /** Off to the yard to carry the helpers around, then back here. */
  private arrange() {
    sfx.tap();
    this.scene.stop();
    this.host.arrange(true);
  }

  private get host() { return this.scene.get('game') as GameScene; }

  private render() {
    this.children.removeAll(true);
    const w = this.host.world;
    const between = w.phase === 'cleared';
    this.add.rectangle(640, 360, COVER.w, COVER.h, 0x2d3b2a, 0.45).setInteractive();
    panel(this, 640, 362, 1060, 680);
    if (between) this.starRow();
    label(this, 640, 62, between ? TEXT.waveClear : TEXT.shop, 46, '#356953');
    this.add.image(990, 66, 'coin').setScale(0.5);
    label(this, 1050, 66, String(w.coins), 36);
    (['weapon', ...BUILDINGS] as UpgradeId[]).forEach((id, i) => this.card(id, 310 + (i % 3) * 330, 244 + Math.floor(i / 3) * 236));
    if (between && this.host.unlocked) label(this, 985, 642, this.host.unlocked, 25, '#d9622b').setWordWrapWidth(330);
    button(this, 640, 642, 320, 76, 0xcdeaa8, [label(this, 0, 0, between ? TEXT.next : TEXT.keepPlaying, 32)], () => this.leave());
    if (w.hasHelpers) button(this, 292, 642, 300, 66, 0xffe08a, [label(this, 0, 0, this.host.touch ? TEXT.moveHelpersTouch : TEXT.moveHelpers, 25)], () => this.arrange());
  }

  /** Three goals, three stars. New ones ring in one after the other. */
  private starRow() {
    const { goals } = this.host.world;
    [true, goals.fence, goals.special].forEach((got, i) => {
      const x = 180 + i * 108;
      const img = this.add.image(x, 56, got ? 'star' : 'star-empty').setScale(1.15);
      label(this, x, 92, TEXT.starGoals[i], 15);
      if (!got || this.rung) return;
      this.tweens.add({ targets: img, scale: { from: 0, to: 1.15 }, delay: 200 + i * 320, duration: 300, ease: 'Back.out', onStart: () => sfx.star(i) });
    });
    this.rung = true;
  }

  /** From level 2 a building grows in one of two directions. */
  private choosePath(id: PathId) {
    this.children.removeAll(true);
    this.add.rectangle(640, 360, COVER.w, COVER.h, 0x2d3b2a, 0.45).setInteractive();
    panel(this, 640, 362, 1060, 600);
    label(this, 640, 124, TEXT.pickPath(TEXT.buildings[id]), 42, '#356953');
    TEXT.paths[id].forEach((way, i) => {
      button(this, 400 + i * 480, 340, 430, 320, i ? 0xfde3ea : 0xdcefe4, [
        fit(this.add.image(0, -50, helperModel(id, 2, i as 0 | 1)), 200, 180), label(this, 0, 74, way.name, 34), label(this, 0, 118, way.hint, 21),
      ], () => {
        this.host.world.upgrade(id, i as 0 | 1);
        this.host.afterPurchase();
        this.render();
      });
    });
    button(this, 640, 590, 200, 70, COLOR.cream, [label(this, 0, 0, TEXT.back, 28)], () => { sfx.tap(); this.render(); });
  }

  /** What the player has now, or what comes first. */
  private picture(id: UpgradeId, level: number, path?: 0 | 1) {
    const { chosen } = this.host.world;
    const { place } = this.host.setup;
    if (id === 'weapon') return weaponModel(chosen, level);
    return id === 'house' ? houseModel(THEMES[place].building, level, place === 'snow') : helperModel(id, level, path);
  }

  private card(id: UpgradeId, x: number, y: number) {
    const w = this.host.world;
    const cost = w.upgradeCost(id);
    const level = w.levelOf(id);
    const ok = w.canUpgrade(id);
    const isWeapon = id === 'weapon';
    const name = isWeapon ? TEXT.weapons[w.chosen] : TEXT.buildings[id];
    const path = isPath(id) ? w.paths[id] : undefined;
    const icon = fit(this.add.image(-96, -6, this.picture(id, level, path)), 112, 150);
    const hint = isPath(id) && path !== undefined ? TEXT.paths[id][path].name : isWeapon ? TEXT.weaponHints[w.chosen] : TEXT.hints[id];
    const parts: Phaser.GameObjects.GameObject[] = [
      icon, label(this, 54, -78, name, name.length > 13 ? 21 : 25), label(this, 54, -48, hint, 18),
    ];
    const top = COST[id].length;
    for (let i = 0; i < top; i++) {
      parts.push(this.add.image(54 + (i - (top - 1) / 2) * 34, -10, 'star').setScale(0.75).setTint(i < level ? 0xffffff : 0x9a9288).setAlpha(i < level ? 1 : 0.35));
    }
    if (cost === null) parts.push(label(this, 54, 50, TEXT.max, 30, '#356953'));
    else {
      const chip = this.add.graphics().fillStyle(ok ? 0x6cc04a : 0xc9c1b4).fillRoundedRect(-14, 24, 136, 50, 18).lineStyle(3, COLOR.outline).strokeRoundedRect(-14, 24, 136, 50, 18);
      parts.push(chip);
      parts.push(this.add.image(24, 49, 'coin').setScale(0.36), label(this, 72, 49, String(cost), 28, '#ffffff').setStroke('#4a3528', 5));
    }
    const card = button(this, x, y, 312, 212, ok ? 0xfff3cf : 0xefeae0, parts, () => {
      if (!ok) { sfx.no(); return; }
      if (w.needsPath(id)) { sfx.tap(); this.choosePath(id); return; }
      w.upgrade(id);
      this.host.afterPurchase();
      this.render();
    });
    if (!ok && cost !== null) card.setAlpha(0.75);
  }
}
