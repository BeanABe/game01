// Author: Vu Le Minh
import '@fontsource/fredoka/latin-500.css';
import '@fontsource/fredoka/latin-700.css';
import * as Phaser from 'phaser';
import { AlbumScene } from './scenes/AlbumScene';
import { BootScene } from './scenes/BootScene';
import { GameScene } from './scenes/GameScene';
import { ResultScene } from './scenes/ResultScene';
import { ShopScene } from './scenes/ShopScene';
import { TitleScene } from './scenes/TitleScene';

async function start() {
  // Canvas text needs the font ready first; a missing font only means a plainer look.
  await Promise.allSettled([document.fonts.load('500 20px Fredoka'), document.fonts.load('700 20px Fredoka')]);
  const game = new Phaser.Game({
    type: Phaser.AUTO,
    parent: 'game',
    width: 1280,
    height: 720,
    backgroundColor: '#a9d478',
    scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH },
    input: { activePointers: 3 },
    scene: [BootScene, TitleScene, GameScene, ShopScene, ResultScene, AlbumScene],
  });
  if (import.meta.env.DEV) Object.assign(window, { phd: { game, speed: 1 } }); // used by tools/playtest.mjs
}

void start();
