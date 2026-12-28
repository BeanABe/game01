// Author: Vu Le Minh
// The sticker book: everyone met so far, the reward cards, and the garden decorations that stars have brought.
import * as Phaser from 'phaser';
import { sfx } from '../audio/sfx';
import { TEXT } from '../config/text';
import { BOSSES, castOf, DECOR, RARITIES, type BossKind, type DecorId, type PlaceId, type VisitorKind } from '../config/tuning';
import { tipFor } from '../logic/fit';
import { decorModel } from '../config/models';
import { button, COLOR, fit, label, panel } from '../entities/look';
import { CARD_IDS } from '../cards';
import { cardKey, type Card } from '../logic/cards';
import { cardShown, decorOpen, decorShown, met, toggleDecor, totalStars } from '../save';
import { COVER, frame } from '../view';
import type { CardShow } from './CardScene';

type Page = keyof typeof TEXT.pages | 'cards';
const inOrder = (kinds: VisitorKind[]) => [...new Set(kinds)].sort((a, b) => Number(a in BOSSES) - Number(b in BOSSES));
const home = inOrder(castOf('garden'));
/** The other pages leave out whoever is already at home. */
const others = (place: PlaceId) => inOrder(castOf(place)).filter((k) => !home.includes(k));
const PAGES: Record<keyof typeof TEXT.pages, VisitorKind[]> = { home, rain: others('rain'), snow: others('snow'), school: others('school'), sweets: others('sweets'), park: others('park') };

const COLUMNS = 10; // mascots on one page of cards

export class AlbumScene extends Phaser.Scene {
  private page: Page = 'home';
  private from = 0; // the first mascot on the page of cards

  constructor() { super('album'); }

  create() {
    frame(this);
    this.render();
  }

  private render() {
    this.children.removeAll(true);
    this.add.rectangle(640, 360, COVER.w, COVER.h, 0xb6de83);
    panel(this, 640, 356, 1220, 680);
    label(this, 924, 52, TEXT.book, 40, '#356953');
    this.add.image(1130, 52, 'star').setScale(1.1);
    label(this, 1180, 53, String(totalStars()), 34);
    ([...Object.keys(PAGES), 'cards'] as Page[]).forEach((page, i) => {
      const here = page === this.page;
      button(this, 88 + i * 103, 52, 97, 48, here ? 0xffe08a : 0xe9e3d8, [label(this, 0, 0, page === 'cards' ? TEXT.cards : TEXT.pages[page], 18)], () => {
        if (here) return;
        sfx.tap();
        this.page = page;
        this.render();
      });
    });
    button(this, 640, 652, 210, 62, 0xcdeaa8, [label(this, 0, 0, TEXT.back, 28)], () => { sfx.tap(); this.scene.start('title'); });
    if (this.page === 'cards') { this.cards(); return; }
    const kinds = PAGES[this.page];
    const top = Math.ceil(kinds.length / 2);
    const step = Math.min(170, 1192 / top);
    kinds.forEach((kind, i) => {
      const [row, n] = i < top ? [0, top] : [1, kinds.length - top];
      this.sticker(kind, 640 + ((row ? i - top : i) - (n - 1) / 2) * step, 162 + row * 166, step - 12);
    });
    label(this, 640, 432, TEXT.decorHint, 21);
    (Object.keys(DECOR) as DecorId[]).forEach((id, i) => this.decoration(id, 205 + i * 174, 532));
  }

  /** One row for every kind, the rarest on top. */
  private cards() {
    const ids = CARD_IDS.slice(this.from, this.from + COLUMNS);
    const step = 106;
    [...RARITIES].reverse().forEach((rarity, row) => {
      const y = 176 + row * 177;
      const have = CARD_IDS.filter((id) => cardShown({ id, rarity })).length;
      label(this, 640, y - 84, `${TEXT.rows[rarity]}  ${TEXT.starsOf(have, CARD_IDS.length)}`, 21, ['#b8741a', '#2f7fb5', '#5a8a3c'][row]);
      ids.forEach((id, i) => this.card({ id, rarity }, 640 + (i - (COLUMNS - 1) / 2) * step, y));
    });
    label(this, 1000, 652, TEXT.cardPage(this.from + 1, this.from + ids.length, CARD_IDS.length), 21, '#356953');
    for (const [x, way] of [[840, -1], [1160, 1]] as const) {
      const to = this.from + way * COLUMNS;
      const there = to >= 0 && to < CARD_IDS.length;
      const arrow = this.add.graphics().fillStyle(there ? COLOR.outline : 0xc4b9aa).fillTriangle(way * 11, 0, way * -8, -13, way * -8, 13);
      button(this, x, 652, 70, 58, there ? 0xffe08a : 0xe9e3d8, [arrow], () => {
        if (!there) return;
        sfx.tap();
        this.from = to;
        this.render();
      });
    }
  }

  private card(card: Card, x: number, y: number) {
    const count = cardShown(card);
    const img = fit(this.add.image(x, y, count ? cardKey(card) : 'card-back'), 94, 134);
    if (!count) { img.setTintMode(Phaser.TintModes.FILL).setTint(0xd9d1c4); label(this, x, y, '?', 40, '#a89c8b'); return; }
    if (count > 1) { this.add.circle(x + 34, y - 54, 15, COLOR.red).setStrokeStyle(3, COLOR.outline); label(this, x + 34, y - 54, String(count), 17, '#ffffff'); }
    img.setInteractive({ useHandCursor: true }).on('pointerup', () => {
      sfx.tap();
      this.scene.launch('card', { card, count, present: false } satisfies CardShow);
      this.scene.bringToTop('card');
    });
  }

  private sticker(kind: VisitorKind, x: number, y: number, wide: number) {
    const times = met(kind);
    panel(this, x, y, wide, 156, times ? 0xfff3cf : 0xe9e3d8, 18);
    const img = fit(this.add.image(x, y - 20, kind), wide - 28, 92);
    if (!times) img.setTintMode(Phaser.TintModes.FILL).setTint(0xb7ada0);
    const name = kind in TEXT.bosses ? TEXT.bosses[kind as BossKind] : TEXT.visitors[kind as keyof typeof TEXT.visitors];
    const words = label(this, x, y + 42, times ? name : TEXT.notMet, 17);
    if (words.width > wide - 12) words.setScale((wide - 12) / words.width);
    if (!times) return;
    label(this, x, y + 62, TEXT.metTimes(times), 15, '#356953');
    const tip = tipFor(kind);
    if (!tip) return;
    const side = x + wide / 2 - 21;
    this.add.circle(side, y - 56, 20, 0xffe08a).setStrokeStyle(3, COLOR.outline);
    fit(this.add.image(side, y - 56, tip), 28, 27);
  }

  private decoration(id: DecorId, x: number, y: number) {
    const open = decorOpen(id);
    const shown = decorShown(id);
    const img = fit(this.add.image(0, -20, decorModel(id, this.page === 'snow' ? 'snow' : 'garden')), 120, 92);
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
