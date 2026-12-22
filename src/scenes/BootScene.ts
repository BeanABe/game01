// Author: Vu Le Minh
import * as Phaser from 'phaser';
import { TEXT } from '../config/text';
import { label, makeTextures } from '../entities/look';

export const PICTURES = ['bean', 'bean-big', 'be', 'be-big', 'dog', 'cat', 'house', 'blaster', 'sprinkler', 'milk', 'coin'];

export class BootScene extends Phaser.Scene {
  constructor() { super('boot'); }

  preload() {
    label(this, 640, 360, TEXT.loading, 36);
    for (const name of PICTURES) this.load.image(name, `assets/${name}.png`);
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
