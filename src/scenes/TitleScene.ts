// Author: Vu Le Minh
import * as Phaser from 'phaser';
import { TEXT } from '../config/text';
import type { Difficulty } from '../config/tuning';
import { sfx, unlockAudio } from '../audio/sfx';
import { button, label, panel } from '../entities/look';
import type { KidId } from '../logic/types';

export class TitleScene extends Phaser.Scene {
  constructor() { super('title'); }

  create() {
    const g = this.add.graphics();
    g.fillStyle(0xd8effa).fillRect(0, 0, 1280, 430);
    g.fillStyle(0xfff3c4).fillCircle(1130, 110, 56);
    g.fillStyle(0xb6de83).fillEllipse(300, 520, 1100, 330).fillEllipse(1000, 530, 1100, 300).fillRect(0, 500, 1280, 220);
    this.add.image(640, 480, 'house').setOrigin(0.5, 1).setScale(0.88);
    for (const [x, y, s] of [[170, 110, 0.9], [930, 90, 0.7]] as const) {
      for (const [dx, dy, r] of [[-40, 6, 0.9], [0, -10, 1.3], [42, 6, 0.9]]) this.add.image(x + dx * s, y + dy * s, 'cloud').setScale(r * s).setAlpha(0.95);
    }
    label(this, 640, 62, TEXT.title, 60, '#356953').setStroke('#ffffff', 12);
    this.pickHero();
    this.input.on('pointerdown', unlockAudio);
  }

  private pickHero() {
    const question = label(this, 640, 536, TEXT.pickHero, 36);
    const cards = (['bean', 'be'] as KidId[]).map((id, i) => {
      const x = i ? 1010 : 270;
      const kid = this.add.image(0, -36, `${id}-big`).setScale(0.86);
      this.tweens.add({ targets: kid, y: -46, duration: 700, yoyo: true, repeat: -1, ease: 'Sine.inOut', delay: i * 250 });
      const card = button(this, x, 400, 320, 500, i ? 0xfde3ea : 0xdcefe4, [kid, label(this, 0, 208, TEXT[id], 48)], () => {
        unlockAudio();
        sfx.tap();
        question.destroy();
        cards.forEach((c, k) => {
          c.disableInteractive();
          this.tweens.killTweensOf(c);
          c.setScale(1);
          if (k !== i) this.tweens.add({ targets: c, alpha: 0.55, scale: 0.82, duration: 200 });
        });
        this.pickMode(id);
      });
      return card;
    });
  }

  private pickMode(hero: KidId) {
    panel(this, 640, 575, 400, 262);
    const go = (difficulty: Difficulty) => () => { sfx.tap(); this.scene.start('game', { hero, difficulty }); };
    const row = (icon: string, title: string, hint: string) => [
      this.add.image(-135, 0, icon).setDisplaySize(58, 58),
      label(this, 28, -14, title, 34), label(this, 28, 20, hint, 20),
    ];
    button(this, 640, 516, 360, 104, 0xcdeaa8, row('star', TEXT.easy, TEXT.easyHint), go('easy'));
    button(this, 640, 636, 360, 104, 0xffe08a, row('blaster', TEXT.challenge, TEXT.challengeHint), go('challenge'));
  }
}
