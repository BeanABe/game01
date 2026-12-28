// Author: Vu Le Minh
// Short steps: pick a kid, dress both kids, pick a place.
import * as Phaser from 'phaser';
import { audio, isOff, unlockAudio } from '../audio/engine';
import { playSong } from '../audio/music';
import { sfx } from '../audio/sfx';
import { greet, loadVoices } from '../audio/voice';
import { TEXT } from '../config/text';
import { OUTFITS, PLACES, PLACE_IDS, type PlaceId } from '../config/tuning';
import { button, COLOR, fit, fullIcon, label, panel } from '../entities/look';
import { THEMES } from '../entities/themes';
import { canFill, edge, frame, toggleFullScreen, view } from '../view';
import type { KidId } from '../logic/types';
import { HomeYard, KID_X } from '../three/HomeYard';
import { placeOpen, placeStars, totalStars } from '../save';

export type Outfits = Record<KidId, string>;
export interface GameSetup { hero: KidId; outfits: Outfits; place: PlaceId }

/** The name of the game: how high it hangs and how large it is. */
const SIGN = { large: { y: 104, scale: 0.37 }, small: { y: 52, scale: 0.18 } };

export class TitleScene extends Phaser.Scene {
  private back: Phaser.GameObjects.Container | null = null;
  private step: Phaser.GameObjects.Container | null = null;
  private outfits: Outfits = { bean: 'bean-1', be: 'be-1' };
  private yard!: HomeYard;
  private logo!: Phaser.GameObjects.Image;
  private logoAt = SIGN.small;
  private papa: Phaser.GameObjects.Text | null = null; // the line in the corner of the first page
  private credits: Phaser.GameObjects.Container | null = null; // the button in the other corner
  private sources: Phaser.GameObjects.Container | null = null; // the sheet that names everything the game uses

  private waiting = false; // for the first tap, which lets the music begin

  constructor() { super('title'); }

  create() {
    this.step = this.back = this.papa = this.credits = this.sources = null;
    this.logoAt = SIGN.small;
    this.yard = new HomeYard(this, 0, this.outfits);
    // The name of the game, drawn by tools/draw_title.mjs: large on the first page, a small sign on the others.
    this.logo = this.add.image(640, 0, 'title').setDepth(2);
    const full = canFill(this) ? button(this, 0, 0, 64, 56, COLOR.cream, [fullIcon(this)], () => { sfx.tap(); toggleFullScreen(this); }) : null;
    let { k, w, h } = view;
    frame(this, () => {
      full?.setPosition(edge.right - 52, edge.top + 48);
      if (k !== view.k || w !== view.w || h !== view.h) { ({ k, w, h } = view); this.yard.fit(); }
      this.corners();
    });
    this.input.on('pointerdown', () => { unlockAudio(); void loadVoices(); });
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => void greet(null));
    playSong('title');
    this.waiting = !audio() && !isOff('all');
    if (this.waiting) this.welcome();
    else this.pickHero();
  }

  /** The first page of all, while the browser still forbids sound: one tap, and the music and the menu begin together. */
  private welcome() {
    const [ja, en] = TEXT.tapToStart;
    const big = label(this, 640, 560, ja, 56, '#ffffff').setStroke('#2b4196', 16).setShadow(0, 5, 'rgba(20, 29, 69, 0.45)', 6, true, false);
    const small = label(this, 640, 612, en, 25).setStroke('#ffffff', 8);
    this.yard.show('kids');
    this.step = this.add.container(0, 0, [big, small, ...this.smallPrint()]);
    this.sign(true);
    this.corners();
    this.tweens.add({ targets: big, scale: 1.07, duration: 620, yoyo: true, repeat: -1, ease: 'Sine.inOut' });
    const go = () => { unlockAudio(); void loadVoices(); this.enter(); };
    this.input.on('pointerup', go);
    this.input.keyboard?.on('keydown', go);
  }
  /** The owner of the game in one corner of the first page, a button for all the others who had a part in it in the other. */
  private smallPrint() {
    this.papa = label(this, 0, 0, TEXT.copyright, 17, '#35542a').setStroke('#e9f5d3', 5).setOrigin(1, 0.5);
    this.credits = button(this, 0, 0, 104, 40, null, [panel(this, 0, 0, 96, 32, COLOR.cream, 16), label(this, 0, 0, TEXT.credits, 18)], () => this.showSources());
    this.credits.on('pointerdown', () => { if (this.waiting) this.showSources(); }); // before the tap starts the game
    return [this.papa, this.credits];
  }

  private showSources() {
    if (this.sources) return;
    sfx.tap();
    const close = () => { if (!this.sources) return; this.sources.destroy(); this.sources = null; sfx.tap(); };
    const shade = this.add.rectangle(640, 360, 4000, 4000, 0x2a3a2a, 0.55).setInteractive();
    const parts: Phaser.GameObjects.GameObject[] = [shade, panel(this, 640, 360, 940, 600), label(this, 640, 104, TEXT.credits, 40, '#356953')];
    let y = 150;
    for (const [what, who] of TEXT.sources) {
      const text = label(this, 405, y, who, 20).setOrigin(0, 0).setAlign('left').setLineSpacing(5);
      parts.push(label(this, 378, y, what, 20, '#356953').setOrigin(1, 0), text);
      y += text.height + 20;
    }
    parts.push(button(this, 640, 612, 180, 60, 0xcdebb0, [label(this, 0, 0, TEXT.close, 28)], close));
    this.sources = this.add.container(0, 0, parts).setDepth(5);
    this.input.keyboard?.once('keydown-ESC', close);
  }

  private enter() {
    if (!this.waiting || this.sources) return;
    this.waiting = false;
    sfx.tap();
    this.pickHero();
  }

  private show(question: string, y: number, size: number, parts: Phaser.GameObjects.GameObject[], back: (() => void) | null) {
    this.step?.destroy();
    this.papa = this.credits = null;
    const all = [label(this, 640, y, question, size).setStroke('#ffffff', 8), ...parts];
    this.back = back && button(this, 0, 0, 150, 62, COLOR.cream, [label(this, 0, 0, TEXT.back, 28)], () => { sfx.tap(); back(); });
    if (this.back) all.push(this.back);
    this.step = this.add.container(0, 0, all);
    this.corners();
  }

  update(_time: number, delta: number) {
    this.yard.update(delta);
    if (audio()) this.enter(); // sound came on by itself
  }

  private corners() {
    this.back?.setPosition(edge.left + 100, edge.bottom - 48);
    this.papa?.setPosition(edge.right - 16, edge.bottom - 20);
    this.credits?.setPosition(edge.left + 66, edge.bottom - 24);
    const { y, scale } = this.logoAt;
    this.logo.setPosition(640, y + (this.logoAt === SIGN.large ? edge.top * 0.5 : 0)).setScale(scale); // tall screens have more sky
  }

  private sign(large: boolean) {
    const next = large ? SIGN.large : SIGN.small;
    if (next === this.logoAt) return;
    const from = this.logo.scale;
    this.logoAt = next;
    this.corners();
    this.tweens.add({ targets: this.logo, scale: { from, to: next.scale }, duration: 520, ease: 'Back.out' });
  }

  private tap(next: () => void) {
    return () => { unlockAudio(); void loadVoices(); sfx.tap(); next(); };
  }

  private pickHero() {
    const cards = (['bean', 'be'] as KidId[]).map((id, i) => {
      // The kid itself stands in the yard behind this page; here is only its name.
      const plate = [panel(this, 0, 252, 220, 68, i ? 0xfdd3df : 0xcdebd8, 30), label(this, 0, 252, TEXT.names[id], 42)];
      const box = button(this, KID_X[id], 400, 320, 500, null, plate, this.tap(() => { void greet(id); this.yard.cheer(id); this.dress(id, id); }));
      box.on('pointerover', () => { this.yard.greet(id); void greet(id); }).on('pointerout', () => { this.yard.greet(null); void greet(null); });
      return box;
    });
    const book = button(this, 640, 632, 330, 76, 0xffe08a, [
      label(this, -44, 0, TEXT.book, 30), this.add.image(88, 0, 'star').setScale(0.9), label(this, 128, 0, String(totalStars()), 28),
    ], this.tap(() => this.scene.start('album')));
    this.yard.show('kids');
    this.show(TEXT.pickHero, 540, 33, [...cards, book], null);
    this.sign(true);
    this.step!.add(this.smallPrint());
    this.corners();
  }

  /** First the player's own kid, then the companion. */
  private dress(hero: KidId, who: KidId) {
    this.yard.show('near');
    this.sign(false);
    const other: KidId = hero === 'bean' ? 'be' : 'bean';
    const cards = [1, 2, 3, 4, 5].map((n, i) => {
      const outfit = `${who}-${n}`;
      return button(this, 160 + i * 240, 390, 222, 420, who === 'be' ? 0xfde3ea : 0xdcefe4,
        [fit(this.add.image(0, -44, outfit), 228, 304), label(this, 0, 142, TEXT.outfits[outfit], 28), label(this, 0, 178, TEXT.perks[OUTFITS[outfit]], 17, '#356953').setWordWrapWidth(200)],
        this.tap(() => {
          this.outfits[who] = outfit;
          this.yard.dress(who, outfit);
          if (who === hero) this.dress(hero, other);
          else this.pickPlace(hero);
        }));
    });
    this.show(TEXT.dress(TEXT.names[who]), 130, 38, cards, () => (who === hero ? this.pickHero() : this.dress(hero, hero)));
  }

  /** Wind and rain over the picture of the Rainy Day, so that nobody mistakes it for the Home Garden. */
  private storm(house: Phaser.GameObjects.Image) {
    house.setTint(0xb9c9e6).setY(-78);
    const air = this.add.graphics().fillStyle(0x52688c, 0.34).fillRoundedRect(-88, -192, 176, 206, 18);
    air.fillStyle(0x6fa3c9, 0.9).fillEllipse(-34, -3, 74, 15).fillEllipse(50, 0, 50, 11).fillStyle(0xd6ecfa, 0.95).fillEllipse(-42, -5, 26, 4).fillEllipse(46, -1, 16, 3);
    const clouds = this.add.graphics();
    for (const [dx, dy, color] of [[0, 3, 0x46566f], [0, 0, 0x7d8da8], [-3, -5, 0xa3b1c8]]) {
      clouds.fillStyle(color);
      for (const [x, y, r] of [[-62, -170, 19], [-36, -178, 25], [-8, -170, 20], [28, -173, 22], [56, -179, 24], [76, -168, 14]]) clouds.fillCircle(Phaser.Math.Clamp(x + dx, -86 + r, 86 - r), Math.max(y + dy, -190 + r), dy < 0 ? r - 7 : r);
    }
    const drops = [0, 1].map((half) => { // two showers that take turns
      const g = this.add.graphics();
      for (let i = 0; i < 17; i++) {
        const [x, y] = [-70 + ((i * 47 + half * 23) % 152), -142 + ((i * 61 + half * 37) % 118)];
        g.lineStyle(3, i % 3 ? 0xe4f4ff : 0x9fd2f5, 0.95).lineBetween(x, y, x - 8, y + 20);
      }
      this.tweens.add({ targets: g, x: { from: 6, to: -4 }, y: { from: -14, to: 12 }, alpha: { from: 0.15, to: 1 }, duration: 420, delay: half * 210, repeat: -1, yoyo: false });
      return g;
    });
    const wind = this.add.graphics().lineStyle(4, 0xffffff, 0.95);
    for (const [x, y, long, r] of [[-78, -112, 74, 9], [-20, -58, 70, 8], [-80, -36, 48, 7]]) { // gusts with a curl at the end
      wind.beginPath().moveTo(x, y).lineTo(x + long, y).arc(x + long, y - r, r, Math.PI / 2, -Math.PI * 0.95, true).strokePath();
    }
    this.tweens.add({ targets: wind, x: { from: -5, to: 12 }, alpha: { from: 1, to: 0.45 }, duration: 900, yoyo: true, repeat: -1, ease: 'Sine.inOut' });
    return [air, ...drops, wind, clouds] as never[];
  }

  private pickPlace(hero: KidId) {
    this.yard.show('garden');
    const other: KidId = hero === 'bean' ? 'be' : 'bean';
    const cards = PLACE_IDS.map((id, i) => {
      const open = placeOpen(id);
      const { grass, building } = THEMES[id];
      const lawn = this.add.graphics().fillStyle(grass).fillRoundedRect(-88, -192, 176, 206, 18);
      const house = fit(this.add.image(0, -88, id === 'snow' ? 'house-snow' : building), 160, 165);
      const parts = [lawn, house, ...(id === 'rain' ? this.storm(house) : []), label(this, 0, 46, TEXT.places[id], 25), label(this, 0, 92, TEXT.placeHints[id], 17).setWordWrapWidth(176)];
      if (open) parts.push(this.add.image(-42, 160, 'star').setScale(0.9) as never, label(this, 26, 161, TEXT.starsOf(placeStars(id), PLACES[id].waves.length * 3), 24));
      else {
        house.setTint(0x8a8a8a);
        parts.push(this.add.image(0, -88, 'lock').setScale(1.7) as never, label(this, -14, 161, TEXT.needStars(PLACES[id].stars), 23), this.add.image(68, 159, 'star').setScale(0.8) as never);
      }
      const card = button(this, 120 + i * 208, 390, 198, 420, open ? COLOR.cream : 0xe4dfd4, parts, () => {
        if (open) this.tap(() => this.scene.start('load', { hero, place: id, outfits: { ...this.outfits } } satisfies GameSetup))();
        else sfx.no();
      });
      return card;
    });
    this.show(TEXT.pickPlace, 130, 38, cards, () => this.dress(hero, other));
    this.step!.add([this.add.image(1130, 672, 'star'), label(this, 1180, 673, String(totalStars()), 32).setStroke('#ffffff', 8)]);
  }
}
