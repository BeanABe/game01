// Author: Vu Le Minh
import * as Phaser from 'phaser';
import { DOLLS, DOLL_FRAME } from '../config/dolls';
import { TEXT } from '../config/text';
import { DECOR, FORM_IDS, VISITORS, WEAPON_IDS } from '../config/tuning';
import { label, makeTextures } from '../entities/look';

const PICTURES = [
  ...Object.keys(DOLLS), ...Object.keys(VISITORS), ...WEAPON_IDS,
  ...FORM_IDS.flatMap((f) => [`parent-${f}`, `parent-${f}-arm`, `parent-${f}-leg-l`, `parent-${f}-leg-r`]), 'shuttlecock',
  ...Object.keys(DECOR).flatMap((d) => [d, `${d}-snow`]), 'snowball', 'icicle', 'water-balloon', 'house-snow', 'school', 'kiosk',
  'house', 'lamp', 'sprinkler', 'tower', 'cannon', 'peel', 'fish', 'coin', 'milk', 'energy', 'wand', 'gift',
];

export class BootScene extends Phaser.Scene {
  constructor() { super('boot'); }

  preload() {
    label(this, 640, 360, TEXT.loading, 36);
    for (const name of PICTURES) this.load.image(name, `assets/${name}.png`);
    for (const name of Object.keys(DOLLS)) {
      this.load.spritesheet(`${name}-parts`, `assets/${name}-parts.png`, { frameWidth: DOLL_FRAME.w, frameHeight: DOLL_FRAME.h });
    }
    this.load.on('loaderror', (file: { key: string }) => console.warn(`Picture not found: ${file.key}. Using a placeholder.`));
  }

  create() {
    makeTextures(this);
    // The game stays playable even if a picture is missing.
    for (const name of PICTURES) {
      if (!this.textures.exists(name)) this.textures.addImage(name, this.textures.get('missing').getSourceImage() as HTMLImageElement);
    }
    this.scene.start('title');
  }
}
