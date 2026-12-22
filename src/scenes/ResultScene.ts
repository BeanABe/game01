// Author: Vu Le Minh
// The gentle "Time Out!" and the final celebration.
import * as Phaser from 'phaser';
import { playSong } from '../audio/music';
import { sfx } from '../audio/sfx';
import { TEXT } from '../config/text';
import { button, COLOR, confetti, label, panel } from '../entities/look';
import type { GameScene } from './GameScene';

export class ResultScene extends Phaser.Scene {
  constructor() { super('result'); }

  create({ won }: { won: boolean }) {
    const host = this.scene.get('game') as GameScene;
    this.add.rectangle(640, 360, 1280, 720, 0x2d3b2a, 0.4).setInteractive();
    if (won) panel(this, 640, 370, 900, 540);
    else this.cloud();
    label(this, 640, won ? 160 : 190, won ? TEXT.win : TEXT.timeOut, 64, '#356953');
    label(this, 640, won ? 220 : 246, won ? TEXT.winHint : TEXT.timeOutHint, 28);
    (['bean', 'be'] as const).forEach((id, i) => {
      const x = i ? 750 : 530;
      const kid = this.add.image(x, 505, host.setup.outfits[id]).setOrigin(0.5, 1).setScale(0.57);
      if (won) this.tweens.add({ targets: kid, y: 478, duration: 320, yoyo: true, repeat: -1, ease: 'Quad.out', delay: i * 160 });
      else this.add.image(x + 46, 440, 'milk').setScale(0.6);
    });
    if (won) {
      confetti(this, 5);
      const { stars, waveCount } = host.world;
      this.add.image(850, 330, 'star').setScale(1.3);
      label(this, 950, 330, TEXT.starsOf(stars.reduce((a, b) => a + b, 0), waveCount * 3), 40);
      this.add.image(850, 410, 'coin').setScale(0.62);
      label(this, 950, 410, String(host.world.coins), 40);
      if (host.unlocked) label(this, 335, 370, host.unlocked, 27, '#d9622b').setWordWrapWidth(230);
    }
    const main = () => {
      sfx.tap();
      if (won) host.scene.restart(host.setup);
      else host.retry();
      this.scene.stop();
    };
    button(this, 520, 575, 270, 84, 0xcdeaa8, [label(this, 0, 0, won ? TEXT.playAgain : TEXT.tryAgain, 34)], main).setDepth(6);
    button(this, 790, 575, 210, 84, COLOR.cream, [label(this, 0, 0, TEXT.home, 32)], () => {
      sfx.tap();
      host.scene.stop();
      playSong(null);
      this.scene.start('title');
    }).setDepth(6);
  }

  private cloud() {
    const g = this.add.graphics();
    const blobs = [[640, 380, 260], [400, 400, 190], [880, 400, 190], [500, 260, 170], [780, 260, 170], [640, 220, 170], [520, 520, 150], [780, 520, 150]];
    for (const [grow, color] of [[6, COLOR.outline], [0, 0xffffff]] as const) {
      g.fillStyle(color);
      for (const [x, y, r] of blobs) g.fillCircle(x, y, r + grow);
    }
  }
}
