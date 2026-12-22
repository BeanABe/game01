// Author: Vu Le Minh
import '@fontsource/fredoka/latin-500.css';
import '@fontsource/fredoka/latin-700.css';
import * as Phaser from 'phaser';
import { BootScene } from './scenes/BootScene';
import { BreakScene } from './scenes/BreakScene';
import { GameScene } from './scenes/GameScene';
import { ResultScene } from './scenes/ResultScene';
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
    scene: [BootScene, TitleScene, GameScene, BreakScene, ResultScene],
  });
  if (import.meta.env.DEV) Object.assign(window, { phd: { game, speed: 1 } }); // used by tools/playtest.mjs
}

void start();
