// Author: Vu Le Minh
// Fills the whole screen, whatever its shape. Everything is laid out on a sheet of 1280 x 720 whose
// middle stays in the middle of the screen; wide and tall screens just see more of the lawn around it.
import * as Phaser from 'phaser';

const [W, H] = [1280, 720];
const TALLEST = 1.2; // width to height; anything beyond keeps a plain border
const WIDEST = 2.4;
const CHANGED = 'view';
/** Covers every screen from the middle of the sheet. */
export const COVER = { w: 1800, h: 1100 } as const;

let sharp = 1.5; // picture points for a point of the sheet, at most
export const view = { w: W, h: H, k: 1 };
/** The edges of the screen on the sheet. */
export const edge = {
  get left() { return (W - view.w) / 2; },
  get right() { return (W + view.w) / 2; },
  get top() { return (H - view.h) / 2; },
  get bottom() { return (H + view.h) / 2; },
};

function measure() {
  const box = document.getElementById('game')!.getBoundingClientRect();
  const shape = Phaser.Math.Clamp((box.width || W) / (box.height || H), TALLEST, WIDEST);
  const even = (n: number) => Math.round(n / 2) * 2;
  const w = shape > W / H ? even(H * shape) : W;
  const h = shape > W / H ? H : even(W / shape);
  const fine = Math.min(box.width / w, box.height / h) * window.devicePixelRatio;
  const k = Phaser.Math.Clamp(Math.round(fine * 20) / 20 || 1, 1, sharp);
  return { w, h, k };
}

function refit(game: Phaser.Game) {
  const next = measure();
  if (next.w === view.w && next.h === view.h && next.k === view.k) return;
  Object.assign(view, next);
  game.scale.setGameSize(Math.round(view.w * view.k), Math.round(view.h * view.k));
  game.events.emit(CHANGED);
}

export function firstSize() {
  Object.assign(view, measure());
  return { width: Math.round(view.w * view.k), height: Math.round(view.h * view.k) };
}
export function watchScreen(game: Phaser.Game) {
  new ResizeObserver(() => refit(game)).observe(document.getElementById('game')!);
}
/** For devices that cannot keep up with the finest picture. */
export function drawCoarser(game: Phaser.Game) {
  if (view.k <= 1) return;
  sharp = 1;
  refit(game);
}

/** Points the scene's camera at the sheet, now and whenever the screen changes. `place` puts things at the edges. */
export function frame(scene: Phaser.Scene, place: () => void = () => {}) {
  const fit = () => {
    scene.cameras.main.setZoom(view.k).centerOn(W / 2, H / 2);
    place();
  };
  fit();
  scene.game.events.on(CHANGED, fit);
  scene.events.once(Phaser.Scenes.Events.SHUTDOWN, () => scene.game.events.off(CHANGED, fit));
}

/** iPhones have no full screen for web pages; there the game can be put on the Home Screen instead. */
export const canFill = (scene: Phaser.Scene) => scene.sys.game.device.fullscreen.available;
/** Call this from a "pointerup", or the browser says no. */
export function toggleFullScreen(scene: Phaser.Scene) {
  scene.scale.toggleFullscreen();
}
