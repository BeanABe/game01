// Author: Vu Le Minh
import '@fontsource/fredoka/latin-500.css';
import '@fontsource/fredoka/latin-700.css';
import * as Phaser from 'phaser';
import { unlockAudio } from './audio/engine';
import japanese from './fonts/m-plus-rounded-ja-700.woff2';
import { AlbumScene } from './scenes/AlbumScene';
import { BootScene } from './scenes/BootScene';
import { CardScene } from './scenes/CardScene';
import { GameScene } from './scenes/GameScene';
import { LoadScene } from './scenes/LoadScene';
import { ResultScene } from './scenes/ResultScene';
import { ShopScene } from './scenes/ShopScene';
import { TitleScene } from './scenes/TitleScene';
import { firstSize, watchScreen } from './view';

async function start() {
  // Music from the first moment where the browser permits it, otherwise from the first touch, even while loading.
  unlockAudio();
  for (const act of ['pointerup', 'keydown']) window.addEventListener(act, unlockAudio);
  // Canvas text needs the font ready first; a missing font only means a plainer look.
  const round = new FontFace('M PLUS Rounded JA', `url(${japanese})`, { weight: '700' });
  document.fonts.add(round);
  await Promise.allSettled([round.load(), document.fonts.load('500 20px Fredoka'), document.fonts.load('700 20px Fredoka')]);
  const game = new Phaser.Game({
    type: Phaser.AUTO,
    parent: 'game',
    ...firstSize(),
    backgroundColor: '#a9d478',
    scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH, fullscreenTarget: document.documentElement },
    input: { activePointers: 4 },
    scene: [BootScene, TitleScene, LoadScene, GameScene, ShopScene, ResultScene, AlbumScene, CardScene],
  });
  watchScreen(game);
  if (import.meta.env.DEV) Object.assign(window, { phd: { game, speed: 1 } }); // used by tools/playtest.mjs
}

void start();
