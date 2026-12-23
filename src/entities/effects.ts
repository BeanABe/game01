// Author: Vu Le Minh
// Pictures of what Mom and Dad's weapons do: swings, beams, trails and the way a visitor leaves.
import * as Phaser from 'phaser';
import type { FormId } from '../config/tuning';
import type { Vec } from '../logic/types';

/** The little things that fly around when a weapon hits. */
export const SPARKS: Record<FormId, string> = { shuttle: 'feather', sword: 'petal', laser: 'glint', pan: 'star', fire: 'flame', ice: 'snowflake' };
export const isForm = (look: string): look is FormId => look in SPARKS;

/** A bright curved sweep in front of a parent. */
export function sweep(scene: Phaser.Scene, form: 'sword' | 'pan', at: Vec, angle: number, depth: number) {
  const big = form === 'sword';
  const g = scene.add.graphics({ x: at.x, y: at.y }).setDepth(depth).setRotation(angle);
  const reach = big ? 128 : 104;
  const show = { t: 0 };
  scene.tweens.add({
    targets: show, t: 1, duration: big ? 210 : 260, ease: 'Quad.out',
    onUpdate: () => {
      const [from, to] = [-1.25 + show.t * 1.1, -1.25 + Math.min(1, show.t * 1.5) * 2.5];
      g.clear();
      for (const [w, color, a] of (big ? [[30, 0xffe08a, 0.45], [16, 0xffffff, 0.95]] : [[44, 0xffc56b, 0.35], [20, 0xfff3cf, 0.8]])) {
        g.lineStyle(w * (1 - show.t * 0.8), color, a).beginPath().arc(0, 0, reach, from, to).strokePath();
      }
    },
    onComplete: () => g.destroy(),
  });
}

/** Rings that spread from a hit with the frying pan. */
export function gong(scene: Phaser.Scene, at: Vec, depth: number) {
  for (const delay of [0, 110]) {
    const ring = scene.add.ellipse(at.x, at.y, 60, 38).setStrokeStyle(7, 0xffe08a, 0.95).setDepth(depth).setVisible(false);
    scene.tweens.add({ targets: ring, scale: 3, alpha: 0, delay, duration: 420, ease: 'Quad.out', onStart: () => ring.setVisible(true), onComplete: () => ring.destroy() });
  }
}

/** The flashlight beam, wide and soft outside, white inside. */
export function beam(scene: Phaser.Scene, a: Vec, b: Vec, depth: number) {
  const g = scene.add.graphics().setDepth(depth);
  const angle = Math.atan2(b.y - a.y, b.x - a.x);
  const [nx, ny] = [-Math.sin(angle), Math.cos(angle)];
  for (const [near, far, color, alpha] of [[12, 40, 0x4fe3ef, 0.28], [8, 24, 0x7df3fa, 0.5], [4, 10, 0xffffff, 0.95]]) {
    g.fillStyle(color, alpha).fillPoints([
      { x: a.x + nx * near, y: a.y + ny * near }, { x: b.x + nx * far, y: b.y + ny * far }, { x: b.x - nx * far, y: b.y - ny * far }, { x: a.x - nx * near, y: a.y - ny * near },
    ] as Phaser.Math.Vector2[], true);
  }
  scene.tweens.add({ targets: g, alpha: 0, duration: 280, ease: 'Quad.in', onComplete: () => g.destroy() });
}

/** One bit of flame or frost left in the air behind a flying shot. */
export function trail(scene: Phaser.Scene, form: 'fire' | 'ice', at: Vec) {
  const img = scene.add.image(at.x + (Math.random() - 0.5) * 16, at.y + (Math.random() - 0.5) * 16, SPARKS[form]).setScale(0.55).setDepth(598).setAlpha(0.9).setRotation(form === 'ice' ? Math.random() * 6 : 0);
  scene.tweens.add({ targets: img, scale: 0.1, alpha: 0, y: img.y - (form === 'fire' ? 26 : -12), duration: 420, onComplete: () => img.destroy() });
}

/** A visitor leaves the way the weapon sends it. `picture` is a copy standing on its feet. */
export function sendOff(scene: Phaser.Scene, form: FormId, picture: Phaser.GameObjects.Image, puff: (x: number, y: number) => void) {
  const { x, y, scaleX: sx, scaleY: sy } = picture;
  const middle = y - picture.displayHeight / 2;
  const done = () => { picture.destroy(); extra?.destroy(); };
  let extra: Phaser.GameObjects.Image | null = null;
  const twinkle = (tx: number, ty: number) => {
    const s = scene.add.image(tx, ty, 'star').setDepth(705).setScale(0);
    scene.tweens.add({ targets: s, scale: 1.3, angle: 180, duration: 200, yoyo: true, onComplete: () => s.destroy() });
  };
  switch (form) {
    case 'shuttle': { // over the fence and far away
      const side = x < 640 ? -1 : 1;
      const to = { x: Phaser.Math.Clamp(x + side * 330, 50, 1230), y: 60 };
      picture.setOrigin(0.5, 0.5).setPosition(x, middle).setDepth(690);
      scene.tweens.add({ targets: picture, x: to.x, y: to.y, scaleX: sx * 0.12, scaleY: sy * 0.12, angle: side * 900, duration: 700, ease: 'Quad.out', onComplete: () => { twinkle(to.x, to.y); done(); } });
      break;
    }
    case 'sword': // a white line, a short pause, then petals
      extra = scene.add.image(x, middle, 'slash').setDepth(picture.depth + 1).setRotation(-0.6).setScale(0, 1);
      scene.tweens.add({ targets: extra, scaleX: 1.5, duration: 110 });
      scene.tweens.add({ targets: [picture, extra], alpha: 0, delay: 260, duration: 220, onStart: () => puff(x, middle), onComplete: done });
      break;
    case 'laser': // shrinks to nothing in a blue light
      picture.setTintMode(Phaser.TintModes.FILL).setTint(0x7df3fa);
      scene.tweens.add({ targets: picture, scaleX: 0, scaleY: 0, y: middle, angle: 200, duration: 480, ease: 'Back.in', onComplete: () => { puff(x, middle); done(); } });
      break;
    case 'pan': // flat as a pancake
      scene.tweens.add({ targets: picture, scaleY: sy * 0.14, scaleX: sx * 1.6, duration: 130, ease: 'Quad.out' });
      scene.tweens.add({ targets: picture, alpha: 0, delay: 620, duration: 180, onStart: () => puff(x, y - 10), onComplete: done });
      break;
    case 'fire': // a hot seat: up it jumps, covered in soot
      picture.setTint(0x5a463e);
      scene.tweens.add({ targets: picture, y: y - 130, angle: 25, duration: 360, ease: 'Quad.out', onComplete: () => { puff(x, middle - 130); done(); } });
      break;
    case 'ice': { // stands frozen, then the ice breaks
      picture.setTint(0x9fdcff);
      const h = picture.displayHeight * 1.15;
      extra = scene.add.image(x, y + 6, 'ice-block').setOrigin(0.5, 1).setDisplaySize(Math.max(h * 0.8, picture.displayWidth * 1.15), h).setDepth(picture.depth + 1).setAlpha(0.85);
      scene.tweens.add({ targets: [picture, extra], x: x + 4, duration: 45, yoyo: true, repeat: 3, delay: 330, onComplete: () => { puff(x, middle); done(); } });
      break;
    }
  }
}
