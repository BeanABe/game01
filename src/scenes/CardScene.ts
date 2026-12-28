// Author: Vu Le Minh
// A reward card, large and in 3D: as a present that has to be turned over, or from the sticker book.
// Beside it a page tells in English and Japanese who the mascot is.
import * as Phaser from 'phaser';
import { sfx } from '../audio/sfx';
import { TEXT } from '../config/text';
import type { Rarity } from '../config/tuning';
import { mascotOf } from '../cards';
import { button, COLOR, confetti, label, panel, wrapJapanese } from '../entities/look';
import { cardKey, type Card } from '../logic/cards';
import { CardStage } from '../three/CardStage';
import { COVER, frame, view } from '../view';

export interface CardShow { card: Card; count: number; /** Still wrapped up. */ present: boolean; done?: () => void }

const [X, Y] = [640, 344];
/** Where the card goes to make room for the page, and the page. */
const ASIDE = 366;
const PAGE = { x: 900, w: 590, h: 480, pad: 42 };
const GLOW: Record<Rarity, [number, number]> = { common: [0xdff2c8, 0.16], rare: [0x8fdcff, 0.34], legendary: [0xffdf7a, 0.5] };
const NAME: Record<Rarity, string> = { common: '#cdeaa8', rare: '#8fdcff', legendary: '#ffd75a' };
const INK: Record<Rarity, number> = { common: 0x4d7d3a, rare: 0x2f7fb5, legendary: 0xb8741a };
/** Looking around the card by hand, in radians for a point of the sheet. */
const HAND = 0.011;
/** A press that moves less than this is a tap: the mascot jumps. */
const TAP = 12;

export class CardScene extends Phaser.Scene {
  private show!: CardShow;
  private stage!: CardStage;
  /** hidden: waits for a tap. turning: on its way. open: may be looked at from all sides. */
  private state: 'loading' | 'hidden' | 'turning' | 'open' = 'loading';
  private hand: { x: number; y: number; turn: number; tilt: number; far: number } | null = null;
  private hint: Phaser.GameObjects.Text | null = null;
  private rays!: Phaser.GameObjects.Graphics;

  constructor() { super('card'); }

  create(show: CardShow) {
    this.show = show;
    this.state = 'loading';
    this.hand = null;
    this.add.rectangle(X, 360, COVER.w, COVER.h, 0x1d2b26, 0.86).setInteractive();
    this.rays = this.drawRays(show.card.rarity).setAlpha(0);
    this.stage = new CardStage(this, X, Y);
    this.stage.image.setDepth(4);
    let k = view.k;
    frame(this, () => { if (k !== view.k) { k = view.k; this.stage.fit(); } });
    this.hint = label(this, X, 640, TEXT.loading, 30, '#ffffff');
    this.stage.load(show.card).then(() => this.ready(), (e) => {
      console.warn('The card did not arrive.', e);
      if (this.scene.isActive()) this.flat();
    });
    this.input.on('pointerdown', (p: Phaser.Input.Pointer) => this.press(p));
    this.input.on('pointermove', (p: Phaser.Input.Pointer) => this.push(p));
    this.input.on('pointerup', () => this.release());
    this.input.on('pointerupoutside', () => this.release());
  }

  private ready() {
    if (!this.scene.isActive()) return;
    const { image } = this.stage;
    if (!this.show.present) {
      this.stage.turn = -1.1;
      this.tweens.add({ targets: this.stage, turn: 0, duration: 600, ease: 'Back.out' });
      this.rays.setAlpha(1);
      image.x = this.rays.x = ASIDE;
      this.open();
      return;
    }
    this.state = 'hidden';
    this.hint!.setText(TEXT.tapCard);
    this.tweens.add({ targets: this.hint, scale: 1.08, duration: 450, yoyo: true, repeat: -1 });
    image.y = -360;
    this.tweens.add({ targets: image, y: Y, duration: 700, ease: 'Bounce.out' });
  }

  update(time: number) {
    if (this.rays) this.rays.rotation = time / 5200;
    if (this.state === 'hidden') {
      this.stage.turn = Math.PI + Math.sin(time / 520) * 0.3;
      this.stage.tilt = Math.sin(time / 760) * 0.1;
      this.stage.roll = Math.sin(time / 90) * 0.02 * Math.max(0, Math.sin(time / 640)); // something wants to come out
    } else if (this.state === 'open' && !this.hand && !this.tweens.isTweening(this.stage)) {
      this.stage.turn = Math.sin(time / 900) * 0.26;
      this.stage.tilt = Math.sin(time / 1300) * 0.12;
    }
  }

  private press(p: Phaser.Input.Pointer) {
    const at = p.positionToCamera(this.cameras.main) as Phaser.Math.Vector2;
    if (Math.abs(at.x - this.stage.image.x) > 230 || Math.abs(at.y - Y) > 260) return;
    if (this.state === 'hidden') this.reveal();
    else if (this.state === 'open') {
      this.tweens.killTweensOf(this.stage);
      this.hand = { x: at.x, y: at.y, turn: this.stage.turn, tilt: this.stage.tilt, far: 0 };
    }
  }
  private push(p: Phaser.Input.Pointer) {
    if (!this.hand) return;
    const at = p.positionToCamera(this.cameras.main) as Phaser.Math.Vector2;
    this.hand.far = Math.max(this.hand.far, Math.hypot(at.x - this.hand.x, at.y - this.hand.y));
    this.stage.turn = this.hand.turn + (at.x - this.hand.x) * HAND;
    this.stage.tilt = Phaser.Math.Clamp(this.hand.tilt + (at.y - this.hand.y) * HAND * 0.6, -0.8, 0.8);
  }
  private release() {
    if (!this.hand) return;
    const tapped = this.hand.far < TAP;
    this.hand = null;
    if (tapped) this.jump();
    // Back to the front, the short way round.
    this.stage.turn = Phaser.Math.Angle.Wrap(this.stage.turn);
    const now = this.time.now + 700;
    this.tweens.add({ targets: this.stage, turn: Math.sin(now / 900) * 0.26, tilt: Math.sin(now / 1300) * 0.12, duration: 700, ease: 'Back.out' });
  }

  /** The mascot jumps out of its card, with a shower of whatever is around it. */
  private jump() {
    if (this.stage.leap > 0) return;
    sfx.boing();
    this.stage.burst(9);
    this.tweens.add({ targets: this.stage, leap: { from: 0, to: 1 }, duration: 820, ease: 'Sine.inOut', onComplete: () => { this.stage.leap = 0; } });
  }

  private reveal() {
    const { rarity } = this.show.card;
    this.state = 'turning';
    this.tweens.killTweensOf(this.hint!);
    this.hint!.setVisible(false);
    sfx.cardTurn();
    const turns = { common: 1, rare: 2, legendary: 3 }[rarity];
    const long = 700 + turns * 420;
    this.stage.roll = 0;
    this.stage.turn += Math.PI * 2 * turns; // the front is at 0
    const { image } = this.stage;
    const scale = image.scale;
    this.tweens.add({ targets: image, scale: scale * 0.86, duration: long * 0.6, ease: 'Sine.inOut' });
    this.tweens.add({ targets: this.stage, turn: 0, tilt: 0, duration: long, ease: 'Cubic.inOut' });
    this.time.delayedCall(long * 0.78, () => {
      this.tweens.add({ targets: image, scale, duration: 420, ease: 'Back.out' });
      this.tweens.add({ targets: this.rays, alpha: 1, duration: 300 });
      sfx.card(rarity);
      this.sparkle(rarity);
    });
    this.time.delayedCall(long, () => this.open());
  }

  private sparkle(rarity: Rarity) {
    const n = { common: 10, rare: 26, legendary: 60 }[rarity];
    const p = this.add.particles(X, Y, 'star', { speed: { min: 200, max: rarity === 'legendary' ? 760 : 520 }, scale: { start: 1, end: 0 }, rotate: { min: 0, max: 360 }, lifespan: 1100, gravityY: 240, emitting: false }).setDepth(3);
    p.explode(n);
    this.stage.burst({ common: 10, rare: 18, legendary: 30 }[rarity]);
    if (rarity === 'legendary') { confetti(this, 1); this.cameras.main.flash(260, 255, 246, 214); }
  }

  /** The card moves aside for the page about its mascot. Then comes the way out. */
  private open() {
    const { card, present, done } = this.show;
    this.state = 'open';
    this.hint?.destroy();
    this.hint = null;
    const title = label(this, X, 50, TEXT.rarities[card.rarity], 52, NAME[card.rarity]).setStroke('#4a3528', 10).setDepth(6);
    const page = this.page();
    this.tweens.add({ targets: this.stage, lively: 1, duration: 600, delay: present ? 500 : 200 });
    if (present) {
      title.setScale(0.2);
      this.tweens.add({ targets: title, scale: 1, duration: 380, ease: 'Back.out' });
      this.tweens.add({ targets: [this.stage.image, this.rays], x: ASIDE, duration: 520, ease: 'Cubic.inOut' });
      page.setPosition(PAGE.x + 90, Y).setAlpha(0);
      this.tweens.add({ targets: page, x: PAGE.x, alpha: 1, duration: 420, delay: 260, ease: 'Back.out' });
      this.time.delayedCall(760, () => { if (this.state === 'open') this.jump(); });
    }
    button(this, X, 664, 240, 72, present ? 0xcdeaa8 : COLOR.cream, [label(this, 0, 0, present ? TEXT.keepCard : TEXT.back, 30)], () => {
      sfx.tap();
      this.scene.stop();
      done?.();
    }).setDepth(6);
  }

  /** Name, home and a few words in both languages. */
  private page() {
    const { card, count, present } = this.show;
    const who = mascotOf(card.id);
    const { w, h, pad } = PAGE;
    const [left, top, wide] = [-w / 2 + pad, -h / 2, w - pad * 2];
    const text = (y: number, words: string, size: number, color = '#4a3528') => label(this, left, top + y, words, size, color).setOrigin(0, 0).setAlign('left');
    const line = (y: number) => {
      const g = this.add.graphics().fillStyle(INK[card.rarity], 0.55);
      for (let x = left; x <= left + wide; x += 14) g.fillCircle(x, top + y, 2.2);
      return g;
    };
    const pin = this.add.graphics({ x: left + 12, y: top + 116 }).fillStyle(COLOR.red).fillCircle(0, -5, 11).fillTriangle(-10, 0, 10, 0, 0, 16).fillStyle(0xffffff).fillCircle(0, -5, 4.5);
    const stars = Array.from({ length: { common: 1, rare: 2, legendary: 3 }[card.rarity] }, (_, i) => this.add.image(left + wide - 18 - i * 38, top + 58, 'star'));
    const words = [
      text(28, who.name, 50, `#${INK[card.rarity].toString(16).padStart(6, '0')}`),
      text(97, `${who.region}  ${who.regionJa}`, 26, '#356953').setX(left + 34),
      text(158, who.intro, 25).setWordWrapWidth(wide).setLineSpacing(3).setFontStyle('500'),
      text(306, wrapJapanese(who.introJa, 24, wide), 24).setLineSpacing(9),
      label(this, 0, h / 2 - 30, present && count === 1 ? TEXT.newCard : TEXT.cardCount(count), 21, '#8a7565'),
    ];
    return this.add.container(PAGE.x, Y, [panel(this, 0, 0, w, h, COLOR.cream, 34), line(148), line(292), pin, ...stars, ...words]).setDepth(5);
  }

  /** Without the 3D model there is still the picture from the sticker book. */
  private flat() {
    this.stage.image.setVisible(false);
    this.add.image(ASIDE, Y, cardKey(this.show.card)).setScale(1.3).setDepth(4);
    this.rays.setAlpha(1).setX(ASIDE);
    this.open();
    this.state = 'loading'; // nothing to turn around
  }

  private drawRays(rarity: Rarity) {
    const [color, strong] = GLOW[rarity];
    const g = this.add.graphics({ x: X, y: Y });
    const n = 12;
    const w = Math.PI / n / 1.9;
    const [step, far] = [22, 680];
    for (let r = 0; r < far; r += step) { // every beam fades out on its way
      g.fillStyle(color, strong * (1 - r / far) ** 1.4);
      for (let i = 0; i < n; i++) {
        const a = (i * 2 * Math.PI) / n;
        const at = (radius: number, angle: number) => new Phaser.Math.Vector2(Math.cos(angle) * radius, Math.sin(angle) * radius);
        g.fillPoints([at(r, a - w), at(r + step, a - w), at(r + step, a + w), at(r, a + w)], true);
      }
      g.fillStyle(color, strong * 0.035).fillCircle(0, 0, 420 - r * 0.6 > 0 ? 420 - r * 0.6 : 0);
    }
    return g;
  }
}
