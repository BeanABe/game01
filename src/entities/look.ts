// Author: Vu Le Minh
// Shared colours, text styles and small drawn textures.
import * as Phaser from 'phaser';
import { edge } from '../view';

const TAP_DELAY = 350; // ms

export const COLOR = {
  outline: 0x4a3528, cream: 0xfaf7f2, green: 0x356953, pink: 0xf3a8bd, gold: 0xf5c542,
  water: 0x5bb8ec, red: 0xe8584f, wood: 0xb9793f, woodLight: 0xd29a5b, stone: 0xcfc6b8, grey: 0xb8b0a6,
} as const;

/** Latin letters come from Fredoka, Japanese ones from the font of tools/pack_font.py. */
export const FONT = 'Fredoka, "M PLUS Rounded JA", "Trebuchet MS", sans-serif';

export function label(scene: Phaser.Scene, x: number, y: number, text: string, size: number, color = '#4a3528') {
  return scene.add
    .text(x, y, text, { fontFamily: FONT, fontStyle: '700', fontSize: size, color, align: 'center' })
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

/** A picture made as large as fits into a box. */
export const fit = <T extends Phaser.GameObjects.Image>(img: T, w: number, h: number): T => img.setScale(Math.min(w / img.width, h / img.height)) as T;

/** Breaks Japanese between words, which have no spaces, and never starts a line with a comma or a full stop. */
export function wrapJapanese(text: string, size: number, width: number) {
  const pen = document.createElement('canvas').getContext('2d')!;
  pen.font = `700 ${size}px ${FONT}`;
  const words = 'Segmenter' in Intl ? [...new Intl.Segmenter('ja', { granularity: 'word' }).segment(text)].map((s) => s.segment) : [...text];
  const parts: string[] = [];
  for (const w of words) {
    const before = parts.at(-1);
    // Short endings belong to the word before them, a polite "o" to the word after it.
    const ending = /^[ぁ-ん]{1,2}$/.test(w) && w !== 'お' && !/[、。！？]$/.test(before ?? '');
    const same = before === 'お' || (/[ァ-ヶー]$/.test(before ?? '') && /^[ァ-ヶー]/.test(w));
    if (before && (ending || same || /^[、。！？」』）ー…・]/.test(w) || /[「『（]$/.test(before))) parts[parts.length - 1] += w;
    else parts.push(w);
  }
  const lines = [''];
  for (const p of parts) {
    if (lines.at(-1) && pen.measureText(lines.at(-1) + p).width > width) lines.push('');
    lines[lines.length - 1] += p;
  }
  return lines.join('\n');
}

/** A big friendly button. Everything in `children` is placed relative to its centre. Without a colour only they are seen. */
export function button(
  scene: Phaser.Scene, x: number, y: number, w: number, h: number, fill: number | null,
  children: Phaser.GameObjects.GameObject[], onTap: () => void,
) {
  const box = scene.add.container(x, y, fill === null ? children : [panel(scene, 0, 0, w, h, fill), ...children]);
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

/** Four corners: the sign for full screen. */
export function fullIcon(scene: Phaser.Scene, x = 0, y = 0) {
  const g = scene.add.graphics({ x, y }).lineStyle(5, COLOR.outline);
  for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) g.strokePoints([{ x: a * 5, y: b * 12 }, { x: a * 14, y: b * 12 }, { x: a * 14, y: b * 4 }] as Phaser.Math.Vector2[]);
  return g;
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
  draw('heart', 40, 40, (g) => heart(g, COLOR.red));
  draw('heart-empty', 40, 40, (g) => heart(g, 0xe6ded2));
  draw('star', 40, 40, (g) => { g.fillStyle(COLOR.gold).lineStyle(3, COLOR.outline); star(g, 20, 21, 17); });
  draw('cloud', 64, 64, (g) => {
    g.fillStyle(0xb9b9c2).fillCircle(32, 32, 30);
    g.fillStyle(0xffffff).fillCircle(32, 32, 27);
    g.fillStyle(0xe9e9ef).fillEllipse(34, 46, 34, 12);
  });
  draw('bubble-ball', 48, 48, (g) => {
    g.fillStyle(0xd9f3ff, 0.55).fillCircle(24, 24, 20).lineStyle(3, 0x7fb9dd).strokeCircle(24, 24, 20);
    g.fillStyle(0xffffff, 0.95).fillCircle(17, 16, 5);
  });
  draw('glow', 256, 256, (g) => { for (let r = 126; r > 0; r -= 6) g.fillStyle(0xffd978, 0.022).fillCircle(128, 128, r); });
  if (!scene.textures.exists('patch')) { // a soft spot that takes any colour
    const canvas = scene.textures.createCanvas('patch', 128, 128)!;
    const spot = canvas.context.createRadialGradient(64, 64, 0, 64, 64, 64);
    for (const [at, a] of [[0, 1], [0.35, 0.8], [0.7, 0.25], [1, 0]]) spot.addColorStop(at, `rgba(255,255,255,${a})`);
    canvas.context.fillStyle = spot;
    canvas.context.fillRect(0, 0, 128, 128);
    canvas.refresh();
  }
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
  draw('petal', 26, 20, (g) => g.fillStyle(0xd9688a).fillEllipse(13, 10, 24, 17).fillStyle(0xffc4d6).fillEllipse(13, 10, 19, 12).fillStyle(0xffe6ee).fillEllipse(10, 8, 8, 4));
  draw('flake', 12, 12, (g) => g.fillStyle(0xffffff).fillCircle(6, 6, 5));
  draw('rain', 6, 34, (g) => g.fillStyle(0xdff2ff, 0.8).fillRoundedRect(1, 0, 3, 34, 1.5));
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
  const p = scene.add.particles(0, edge.top - 20, 'confetti', {
    x: { min: edge.left, max: edge.right }, speedY: { min: 140, max: 300 }, speedX: { min: -60, max: 60 },
    rotate: { min: 0, max: 360 }, lifespan: 5000, frequency: 45, quantity: 2,
    tint: [COLOR.red, COLOR.gold, COLOR.water, COLOR.pink, COLOR.green],
  });
  return p.setDepth(depth);
}
