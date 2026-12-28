// Author: Vu Le Minh
// Fetches the 3D models of a place, with a bar that fills up.
import * as Phaser from 'phaser';
import { modelsFor } from '../config/models';
import { TEXT } from '../config/text';
import { button, COLOR, fit, label } from '../entities/look';
import { THEMES } from '../entities/themes';
import { loadDecals } from '../three/Decals';
import { loadModels } from '../three/models';
import { COVER, frame } from '../view';
import type { GameSetup } from './TitleScene';

const WIDE = 460;

export class LoadScene extends Phaser.Scene {
  constructor() { super('load'); }

  create(setup: GameSetup) {
    frame(this);
    this.children.removeAll(true);
    const { grass, building } = THEMES[setup.place];
    this.add.rectangle(640, 360, COVER.w, COVER.h, grass);
    label(this, 640, 200, TEXT.places[setup.place], 54, '#356953').setStroke('#ffffff', 12);
    const kids = (['bean', 'be'] as const).map((id, i) => this.add.image(560 + i * 160, 470, setup.outfits[id]).setOrigin(0.5, 1)).map((kid) => fit(kid, 150, 200));
    this.tweens.add({ targets: kids, y: 455, duration: 380, yoyo: true, repeat: -1, ease: 'Quad.out', delay: this.tweens.stagger(190, {}) });
    const names = [...new Set(modelsFor(setup.place, building, Object.values(setup.outfits)))];
    const bar = this.add.graphics();
    let done = 0;
    const draw = () => bar.clear().fillStyle(COLOR.outline).fillRoundedRect(640 - WIDE / 2 - 4, 516, WIDE + 8, 34, 17).fillStyle(COLOR.cream).fillRoundedRect(640 - WIDE / 2, 520, WIDE, 26, 13)
      .fillStyle(0x7ed957).fillRoundedRect(640 - WIDE / 2, 520, Math.max(26, (WIDE * done) / names.length), 26, 13);
    draw();
    const words = label(this, 640, 586, TEXT.loading, 28).setStroke('#ffffff', 8);
    let here = true;
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => { here = false; });
    Promise.all([loadModels(names, () => { done++; if (here) draw(); }), loadDecals(), this.road(setup.place)]).then(
      () => { if (here) this.scene.start('game', setup); },
      (e) => {
        console.warn('A model did not arrive.', e);
        if (!here) return;
        words.setText(TEXT.loadFailed);
        button(this, 640, 656, 240, 66, 0xcdeaa8, [label(this, 0, 0, TEXT.tryAgain, 28)], () => this.scene.restart(setup));
      },
    );
  }

  /** The picture of the road of this place. The game stays playable without it. */
  private road(place: GameSetup['place']) {
    const key = `road-${place}`;
    if (this.textures.exists(key)) return Promise.resolve();
    return new Promise<void>((resolve) => {
      this.load.once(Phaser.Loader.Events.FILE_LOAD_ERROR, () => console.warn(`Picture not found: ${key}. There is only grass.`));
      this.load.once(Phaser.Loader.Events.COMPLETE, () => resolve());
      this.load.image(key, `assets/roads/${place}.webp`);
      this.load.start();
    });
  }
}
