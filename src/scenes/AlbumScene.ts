// Author: Vu Le Minh
// The sticker book: everyone met so far, and the garden decorations that stars have brought.
import * as Phaser from 'phaser';
import { sfx } from '../audio/sfx';
import { TEXT } from '../config/text';
import { BOSS_KINDS, DECOR, ENEMIES, type BossKind, type DecorId, type EnemyKind, type VisitorKind } from '../config/tuning';
import { button, COLOR, label, panel } from '../entities/look';
import { decorOpen, decorShown, met, toggleDecor, totalStars } from '../save';

const KINDS = [...(Object.keys(ENEMIES) as EnemyKind[]), 'jelly', ...BOSS_KINDS] as (EnemyKind | 'jelly' | BossKind)[];
const fit = (img: Phaser.GameObjects.Image, w: number, h: number) => img.setScale(Math.min(w / img.width, h / img.height));

export class AlbumScene extends Phaser.Scene {
  constructor() { super('album'); }

  create() { this.render(); }

  private render() {
    this.children.removeAll(true);
    this.add.rectangle(640, 360, 1280, 720, 0xb6de83);
    panel(this, 640, 356, 1220, 680);
    label(this, 640, 52, TEXT.book, 44, '#356953');
    this.add.image(1130, 52, 'star').setScale(1.1);
    label(this, 1180, 53, String(totalStars()), 34);
    KINDS.forEach((kind, i) => {
      const row = i < 7 ? 0 : 1;
      this.sticker(kind, (row ? 205 : 122) + (row ? i - 7 : i) * 173, 162 + row * 166);
    });
    label(this, 640, 432, TEXT.decorHint, 21);
    (Object.keys(DECOR) as DecorId[]).forEach((id, i) => this.decoration(id, 205 + i * 174, 532));
    button(this, 640, 652, 210, 62, 0xcdeaa8, [label(this, 0, 0, TEXT.back, 28)], () => { sfx.tap(); this.scene.start('title'); });
  }

  private sticker(kind: VisitorKind & keyof typeof TEXT.visitors | BossKind, x: number, y: number) {
    const times = met(kind);
    panel(this, x, y, 162, 156, times ? 0xfff3cf : 0xe9e3d8, 18);
    const img = fit(this.add.image(x, y - 20, kind), 130, 92);
    if (!times) img.setTintMode(Phaser.TintModes.FILL).setTint(0xb7ada0);
    const name = kind in TEXT.bosses ? TEXT.bosses[kind as BossKind] : TEXT.visitors[kind as keyof typeof TEXT.visitors];
    label(this, x, y + 42, times ? name : TEXT.notMet, 17);
    if (times) label(this, x, y + 62, TEXT.metTimes(times), 15, '#356953');
  }

  private decoration(id: DecorId, x: number, y: number) {
    const open = decorOpen(id);
    const shown = decorShown(id);
    const img = fit(this.add.image(0, -20, id), 120, 92);
    const parts: Phaser.GameObjects.GameObject[] = [img];
    if (open) {
      img.setAlpha(shown ? 1 : 0.35);
      parts.push(label(this, 0, 54, TEXT.decor[id], 20));
    } else {
      img.setTintMode(Phaser.TintModes.FILL).setTint(0xb7ada0);
      parts.push(label(this, -12, 54, TEXT.needStars(DECOR[id]), 18), this.add.image(52, 53, 'star').setScale(0.6));
    }
    button(this, x, y, 162, 158, shown ? 0xdcefe4 : open ? COLOR.cream : 0xe9e3d8, parts, () => {
      if (!open) { sfx.no(); return; }
      sfx.tap();
      toggleDecor(id);
      this.render();
    });
  }
}
