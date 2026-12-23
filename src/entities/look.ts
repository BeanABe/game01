// Author: Vu Le Minh
// Shared colours, text styles and small drawn textures.
import * as Phaser from 'phaser';

const TAP_DELAY = 350; // ms

export const COLOR = {
  outline: 0x4a3528, cream: 0xfaf7f2, green: 0x356953, pink: 0xf3a8bd, gold: 0xf5c542,
  water: 0x5bb8ec, red: 0xe8584f, wood: 0xb9793f, woodLight: 0xd29a5b, stone: 0xcfc6b8, grey: 0xb8b0a6,
} as const;

export function label(scene: Phaser.Scene, x: number, y: number, text: string, size: number, color = '#4a3528') {
  return scene.add
    .text(x, y, text, { fontFamily: 'Fredoka, "Trebuchet MS", sans-serif', fontStyle: '700', fontSize: size, color, align: 'center' })
    .setOrigin(0.5)
    .setResolution(2);
}

export function panel(scene: Phaser.Scene, x: number, y: number, w: number, h: number, fill: number = COLOR.cream, radius = 28) {
  const g = scene.add.graphics({ x, y });
  g.fillStyle(COLOR.outline, 0.18).fillRoundedRect(-w / 2, -h / 2 + 8, w, h, radius);
  g.fillStyle(fill).fillRoundedRect(-w / 2, -h / 2, w, h, radius);
  g.lineStyle(4, COLOR.outline).strokeRoundedRect(-w / 2, -h / 2, w, h, radius);
  return g;
}

/** A big friendly button. Everything in `children` is placed relative to its centre. */
export function button(
  scene: Phaser.Scene, x: number, y: number, w: number, h: number, fill: number,
  children: Phaser.GameObjects.GameObject[], onTap: () => void,
) {
  const box = scene.add.container(x, y, [panel(scene, 0, 0, w, h, fill), ...children]);
  box.setSize(w, h).setInteractive({ useHandCursor: true });
  box.on('pointerover', () => scene.tweens.add({ targets: box, scale: 1.04, duration: 90 }));
  box.on('pointerout', () => scene.tweens.add({ targets: box, scale: 1, duration: 90 }));
  // A tap counts only if it also began here, on a button that has been visible for a moment.
  // Otherwise a finger still dragging the stick would pick whatever card pops up under it.
  const shownAt = performance.now();
  let pressed = false;
  box.on('pointerdown', () => { pressed = performance.now() - shownAt > TAP_DELAY; });
  box.on('pointerout', () => { pressed = false; });
  box.on('pointerup', () => { if (pressed) { pressed = false; onTap(); } });
  return box;
}

function star(g: Phaser.GameObjects.Graphics, cx: number, cy: number, r: number) {
  const pts: Phaser.Math.Vector2[] = [];
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + (i * Math.PI) / 5;
    const d = i % 2 ? r * 0.48 : r;
    pts.push(new Phaser.Math.Vector2(cx + Math.cos(a) * d, cy + Math.sin(a) * d));
  }
  g.fillPoints(pts, true).strokePoints(pts, true, true);
}

function heart(g: Phaser.GameObjects.Graphics, fill: number) {
  // The same plump shape twice: a dark one, then a smaller coloured one on top.
  for (const [grow, color] of [[3.5, COLOR.outline], [0, fill]] as const) {
    g.fillStyle(color).fillCircle(13.2, 14.5, 7.6 + grow).fillCircle(26.8, 14.5, 7.6 + grow);
    g.fillTriangle(6.6 - grow * 0.95, 18.5 + grow * 0.3, 33.4 + grow * 0.95, 18.5 + grow * 0.3, 20, 33 + grow * 1.2);
    g.fillRect(13, 12, 14, 9);
  }
  g.fillStyle(0xffffff, 0.75).fillCircle(12, 12.5, 2.4);
}

/** Small shapes drawn once and reused as textures. */
export function makeTextures(scene: Phaser.Scene) {
  const draw = (key: string, w: number, h: number, paint: (g: Phaser.GameObjects.Graphics) => void) => {
    if (scene.textures.exists(key)) return;
    const g = scene.make.graphics({}, false);
    paint(g);
    g.generateTexture(key, w, h);
    g.destroy();
  };
  draw('shadow', 80, 32, (g) => g.fillStyle(0x2d4a1e, 0.25).fillEllipse(40, 16, 78, 30));
  draw('heart', 40, 40, (g) => heart(g, COLOR.red));
  draw('heart-empty', 40, 40, (g) => heart(g, 0xe6ded2));
  draw('drop', 24, 24, (g) => {
    g.fillStyle(COLOR.water).fillCircle(12, 12, 9).lineStyle(2.5, 0x2f7fb5).strokeCircle(12, 12, 9);
    g.fillStyle(0xffffff, 0.9).fillCircle(9, 9, 3);
  });
  draw('star', 40, 40, (g) => { g.fillStyle(COLOR.gold).lineStyle(3, COLOR.outline); star(g, 20, 21, 17); });
  draw('cloud', 64, 64, (g) => {
    g.fillStyle(0xb9b9c2).fillCircle(32, 32, 30);
    g.fillStyle(0xffffff).fillCircle(32, 32, 27);
    g.fillStyle(0xe9e9ef).fillEllipse(34, 46, 34, 12);
  });
  draw('arrow', 60, 24, (g) => {
    g.lineStyle(6, COLOR.outline).lineBetween(6, 12, 44, 12).lineStyle(3, COLOR.woodLight).lineBetween(6, 12, 44, 12);
    g.fillStyle(COLOR.outline).fillTriangle(40, 12, 58, 0, 58, 24).fillStyle(0xe9683f).fillTriangle(44, 12, 55, 4, 55, 20);
  });
  draw('marble-ball', 24, 24, (g) => {
    g.fillStyle(0xffffff).fillCircle(12, 12, 9).lineStyle(2.5, 0x555555).strokeCircle(12, 12, 9);
  });
  draw('bubble-ball', 48, 48, (g) => {
    g.fillStyle(0xd9f3ff, 0.55).fillCircle(24, 24, 20).lineStyle(3, 0x7fb9dd).strokeCircle(24, 24, 20);
    g.fillStyle(0xffffff, 0.95).fillCircle(17, 16, 5);
  });
  draw('smoke', 40, 40, (g) => g.fillStyle(0x4d5a73).fillCircle(20, 20, 16).fillStyle(0x8fa0bd).fillCircle(15, 14, 5));
  draw('juice', 32, 32, (g) => g.fillStyle(0xd93a2b).fillCircle(16, 16, 13).fillStyle(0xff8a6b).fillCircle(12, 12, 4));
  draw('ring', 80, 48, (g) => g.lineStyle(7, 0x5a9e34).strokeEllipse(40, 24, 66, 34).lineStyle(3, 0xc9f59b).strokeEllipse(40, 24, 66, 34));
  draw('ring-ice', 80, 48, (g) => g.lineStyle(8, 0x3f8fc4).strokeEllipse(40, 24, 66, 34).lineStyle(3, 0xe2f7ff).strokeEllipse(40, 24, 66, 34));
  draw('glow', 256, 256, (g) => { for (let r = 126; r > 0; r -= 6) g.fillStyle(0xffd978, 0.022).fillCircle(128, 128, r); });
  draw('fence-icon', 40, 40, (g) => {
    for (const x of [5, 16, 27]) {
      g.fillStyle(COLOR.woodLight).fillRect(x, 12, 8, 24).fillTriangle(x, 12, x + 8, 12, x + 4, 4);
      g.lineStyle(2.5, COLOR.outline).strokeRect(x, 12, 8, 24).lineBetween(x, 12, x + 4, 4).lineBetween(x + 4, 4, x + 8, 12);
    }
    g.fillStyle(COLOR.wood).fillRect(2, 20, 36, 7).lineStyle(2.5, COLOR.outline).strokeRect(2, 20, 36, 7);
  });
  draw('up', 40, 40, (g) => {
    g.fillStyle(COLOR.outline).fillTriangle(20, 1, 1, 23, 39, 23).fillRect(9, 20, 22, 19);
    g.fillStyle(0x6cc04a).fillTriangle(20, 6, 8, 20, 32, 20).fillRect(13, 19, 14, 16);
  });
  draw('spiral', 40, 24, (g) => {
    g.lineStyle(3, 0xf5c542);
    for (const x of [10, 30]) { g.strokeCircle(x, 12, 8).strokeCircle(x + 1, 12, 4); }
  });
  draw('feather', 18, 34, (g) => g.fillStyle(0x7c8796).fillEllipse(9, 16, 15, 31).fillStyle(0xffffff).fillEllipse(9, 16, 11, 27).lineStyle(2, 0x9aa5b5).lineBetween(9, 5, 9, 33));
  draw('petal', 26, 20, (g) => g.fillStyle(0xd9688a).fillEllipse(13, 10, 24, 17).fillStyle(0xffc4d6).fillEllipse(13, 10, 19, 12).fillStyle(0xffe6ee).fillEllipse(10, 8, 8, 4));
  draw('glint', 36, 36, (g) => {
    g.fillStyle(0x36cfe0).fillTriangle(18, 0, 23, 18, 13, 18).fillTriangle(18, 36, 23, 18, 13, 18).fillTriangle(0, 18, 18, 13, 18, 23).fillTriangle(36, 18, 18, 13, 18, 23);
    g.fillStyle(0xffffff).fillCircle(18, 18, 5);
  });
  draw('flame', 40, 52, (g) => {
    for (const [c, k] of [[0xd9481c, 1], [0xff8a2a, 0.82], [0xffd75a, 0.5]]) {
      g.fillStyle(c).fillCircle(20, 51 - 19 * k, 18 * k).fillTriangle(20 - 17 * k, 48 - 22 * k, 20 + 17 * k, 48 - 22 * k, 20 + 4 * k, 51 - 51 * k);
    }
  });
  draw('fireball', 72, 60, (g) => { // flies to the right
    for (const [c, k] of [[0xd9481c, 1], [0xff8a2a, 0.8], [0xffe07a, 0.5]]) {
      g.fillStyle(c).fillCircle(46, 30, 24 * k).fillTriangle(44, 30 - 23 * k, 44, 30 + 23 * k, 44 - 44 * k, 30 - 6 * k);
    }
    g.fillStyle(0xffffff, 0.9).fillCircle(50, 27, 6);
  });
  draw('snowflake', 44, 44, (g) => {
    for (const [w, c] of [[8, 0x4f9fd0], [4, 0xf2fbff]]) {
      g.lineStyle(w, c);
      for (let i = 0; i < 6; i++) {
        const a = (i * Math.PI) / 3;
        const at = (r: number, b = a) => [22 + Math.cos(b) * r, 22 + Math.sin(b) * r] as const;
        g.lineBetween(22, 22, ...at(18)).lineBetween(...at(10), ...at(16, a + 0.42)).lineBetween(...at(10), ...at(16, a - 0.42));
      }
    }
  });
  draw('ice-block', 120, 140, (g) => {
    const shape = [[16, 22], [48, 4], [92, 10], [114, 40], [116, 112], [98, 136], [20, 136], [4, 108], [6, 48]].map(([x, y]) => new Phaser.Math.Vector2(x, y));
    g.fillStyle(0x9adcff, 0.55).fillPoints(shape, true).lineStyle(5, 0x4f9fd0).strokePoints(shape, true, true);
    g.fillStyle(0xffffff, 0.6).fillTriangle(18, 28, 46, 12, 22, 74).fillTriangle(100, 60, 106, 104, 88, 122);
    g.lineStyle(3, 0xffffff, 0.8).lineBetween(52, 12, 70, 44).lineBetween(70, 44, 60, 66).lineBetween(70, 44, 96, 50);
  });
  draw('slash', 150, 26, (g) => {
    g.fillStyle(0xffd75a).fillTriangle(0, 13, 75, 2, 150, 13).fillTriangle(0, 13, 75, 24, 150, 13);
    g.fillStyle(0xffffff).fillTriangle(8, 13, 75, 7, 142, 13).fillTriangle(8, 13, 75, 19, 142, 13);
  });
  draw('flake', 12, 12, (g) => g.fillStyle(0xffffff).fillCircle(6, 6, 5));
  draw('rain', 6, 34, (g) => g.fillStyle(0xdff2ff, 0.8).fillRoundedRect(1, 0, 3, 34, 1.5));
  draw('leaf', 18, 12, (g) => g.fillStyle(0xf3a8bd).fillEllipse(9, 6, 16, 9));
  draw('star-empty', 40, 40, (g) => { g.fillStyle(0xe2dacd).lineStyle(3, 0x9b8f80); star(g, 20, 21, 17); });
  draw('lock', 40, 44, (g) => {
    g.lineStyle(6, COLOR.outline).beginPath().arc(20, 18, 10, Math.PI, 0).strokePath();
    g.fillStyle(COLOR.gold).fillRoundedRect(6, 18, 28, 22, 6).lineStyle(3, COLOR.outline).strokeRoundedRect(6, 18, 28, 22, 6);
    g.fillStyle(COLOR.outline).fillCircle(20, 28, 4);
  });
  draw('confetti', 14, 10, (g) => g.fillStyle(0xffffff).fillRoundedRect(0, 0, 14, 10, 3));
  draw('missing', 80, 80, (g) => g.fillStyle(0xd9b3ff).fillRoundedRect(4, 4, 72, 72, 18).lineStyle(4, COLOR.outline).strokeRoundedRect(4, 4, 72, 72, 18));
}

export function confetti(scene: Phaser.Scene, depth: number) {
  const p = scene.add.particles(0, -20, 'confetti', {
    x: { min: 0, max: 1280 }, speedY: { min: 140, max: 300 }, speedX: { min: -60, max: 60 },
    rotate: { min: 0, max: 360 }, lifespan: 5000, frequency: 45, quantity: 2,
    tint: [COLOR.red, COLOR.gold, COLOR.water, COLOR.pink, COLOR.green],
  });
  return p.setDepth(depth);
}
