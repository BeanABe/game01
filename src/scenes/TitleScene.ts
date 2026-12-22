// Author: Vu Le Minh
// Three short steps: pick a kid, dress both kids, pick how to play.
import * as Phaser from 'phaser';
import { sfx, unlockAudio } from '../audio/sfx';
import { TEXT } from '../config/text';
import type { Difficulty } from '../config/tuning';
import { button, COLOR, label } from '../entities/look';
import type { KidId } from '../logic/types';

export type Outfits = Record<KidId, string>;
export interface GameSetup { hero: KidId; difficulty: Difficulty; outfits: Outfits }

export class TitleScene extends Phaser.Scene {
  private step: Phaser.GameObjects.Container | null = null;
  private outfits: Outfits = { bean: 'bean-1', be: 'be-1' };
  private house!: Phaser.GameObjects.Image;

  constructor() { super('title'); }

  create() {
    this.step = null;
    const g = this.add.graphics();
    g.fillStyle(0xd8effa).fillRect(0, 0, 1280, 430);
    g.fillStyle(0xfff3c4).fillCircle(1150, 100, 56);
    g.fillStyle(0xb6de83).fillEllipse(300, 520, 1100, 330).fillEllipse(1000, 530, 1100, 300).fillRect(0, 500, 1280, 220);
    for (const [x, y, s] of [[120, 110, 0.9], [1010, 130, 0.6]] as const) {
      for (const [dx, dy, r] of [[-40, 6, 0.9], [0, -10, 1.3], [42, 6, 0.9]]) this.add.image(x + dx * s, y + dy * s, 'cloud').setScale(r * s).setAlpha(0.95);
    }
    this.house = this.add.image(640, 480, 'house').setOrigin(0.5, 1).setScale(0.88);
    label(this, 640, 56, TEXT.title, 56, '#356953').setStroke('#ffffff', 12);
    this.input.on('pointerdown', unlockAudio);
    this.pickHero();
  }

  private show(question: string, y: number, size: number, parts: Phaser.GameObjects.GameObject[], back: (() => void) | null) {
    this.step?.destroy();
    this.house.setVisible(back === null);
    const all = [label(this, 640, y, question, size).setStroke('#ffffff', 8), ...parts];
    if (back) all.push(button(this, 100, 672, 150, 62, COLOR.cream, [label(this, 0, 0, TEXT.back, 28)], () => { sfx.tap(); back(); }) as never);
    this.step = this.add.container(0, 0, all);
  }

  private tap(next: () => void) {
    return () => { unlockAudio(); sfx.tap(); next(); };
  }

  private pickHero() {
    const cards = (['bean', 'be'] as KidId[]).map((id, i) => {
      const kid = this.add.image(0, -36, this.outfits[id]).setScale(0.93);
      this.tweens.add({ targets: kid, y: -46, duration: 700, yoyo: true, repeat: -1, ease: 'Sine.inOut', delay: i * 250 });
      return button(this, i ? 1010 : 270, 400, 320, 500, i ? 0xfde3ea : 0xdcefe4, [kid, label(this, 0, 208, TEXT.names[id], 48)],
        this.tap(() => this.dress(id, id)));
    });
    this.show(TEXT.pickHero, 540, 33, cards, null);
  }

  /** First the player's own kid, then the companion. */
  private dress(hero: KidId, who: KidId) {
    const other: KidId = hero === 'bean' ? 'be' : 'bean';
    const cards = [1, 2, 3, 4, 5].map((n, i) => {
      const outfit = `${who}-${n}`;
      return button(this, 160 + i * 240, 390, 222, 420, who === 'be' ? 0xfde3ea : 0xdcefe4,
        [this.add.image(0, -30, outfit).setScale(0.8), label(this, 0, 172, TEXT.outfits[outfit], 28)],
        this.tap(() => {
          this.outfits[who] = outfit;
          if (who === hero) this.dress(hero, other);
          else this.pickMode(hero);
        }));
    });
    this.show(TEXT.dress(TEXT.names[who]), 130, 38, cards, () => (who === hero ? this.pickHero() : this.dress(hero, hero)));
  }

  private pickMode(hero: KidId) {
    const other: KidId = hero === 'bean' ? 'be' : 'bean';
    const start = (difficulty: Difficulty) =>
      this.tap(() => this.scene.start('game', { hero, difficulty, outfits: { ...this.outfits } } satisfies GameSetup));
    const card = (y: number, fill: number, icon: string, title: string, hint: string, difficulty: Difficulty) =>
      button(this, 640, y, 600, 150, fill, [
        this.add.image(-230, 0, icon).setDisplaySize(84, 84), label(this, 40, -22, title, 44), label(this, 40, 28, hint, 23),
      ], start(difficulty));
    this.show(TEXT.pickMode, 150, 38, [
      this.add.image(170, 420, this.outfits[hero]).setScale(0.95), this.add.image(1110, 420, this.outfits[other]).setScale(0.95),
      card(300, 0xcdeaa8, 'star', TEXT.easy, TEXT.easyHint, 'easy'),
      card(480, 0xffe08a, 'blaster', TEXT.challenge, TEXT.challengeHint, 'challenge'),
    ], () => this.dress(hero, other));
  }
}
