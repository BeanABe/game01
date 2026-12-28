// Author: Vu Le Minh
// Draws the name of the game in Japanese, the way game boxes and shop signs in Japan do it, with the English name on a ribbon.
// Usage: node tools/draw_title.mjs [font] [output]     Needs Google Chrome and npm install.
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { chromium } from 'playwright-core';

const FONT = process.argv[2] ?? 'mochiy-pop-one';
const OUT = process.argv[3] ?? new URL('../public/assets/title.webp', import.meta.url);
const from = process.env.FONTS ?? 'node_modules';
const css = (dir) => readFileSync(`${dir}/index.css`, 'utf8').replace(/url\(\.\/files\/([^)]+\.woff2)\)/g, (_, f) => `url(data:font/woff2;base64,${readFileSync(`${dir}/files/${f}`).toString('base64')})`);
const latin = (dir) => readFileSync(`${dir}/files/${readdirSync(`${dir}/files`).find((f) => /latin-700-normal\.woff2$/.test(f) && !/ext/.test(f))}`).toString('base64');

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage();
await page.setContent(`<style>${css(`${from}/@fontsource/${FONT}`)}
@font-face { font-family: Ribbon; font-weight: 700; src: url(data:font/woff2;base64,${latin('node_modules/@fontsource/fredoka')}); }</style>`);
const data = await page.evaluate(async (font) => {
  const family = [...document.fonts].find((f) => f.family !== 'Ribbon').family;
  const [W, H, K] = [820, 270, 2];
  await Promise.all([document.fonts.load(`100px ${family}`, 'まもれ！へいわなおうち'), document.fonts.load('700 30px Ribbon', 'Peaceful')]);
  const canvas = Object.assign(document.createElement('canvas'), { width: W * K, height: H * K });
  const c = canvas.getContext('2d');
  c.scale(K, K);
  c.lineJoin = 'round';
  c.textAlign = 'center';
  c.textBaseline = 'alphabetic';

  // One letter: where it stands, how big, how far it leans, and its light and dark colour.
  const letters = [
    ['へ', 100, 0.03, '#ff9d5c', '#e8372c'], ['い', 98, -0.06, '#ffd45e', '#f07f13'], ['わ', 104, 0.04, '#ffe86b', '#f2a80c'], ['な', 100, -0.04, '#b8ec63', '#2f9e3f'],
    ['お', 124, -0.03, '#8fe3ff', '#1f7fd6'], ['う', 122, 0.03, '#b9b4ff', '#6a48cf'], ['ち', 124, 0.05, '#ffb3d1', '#e83e7f'],
  ];
  const GAP = 0.97;
  let x = 0;
  const spots = letters.map(([ch, size, lean, light, dark]) => { const w = size * GAP; const s = { ch, size, lean, light, dark, x: x + w / 2 }; x += w; return s; });
  for (const s of spots) { s.x += W / 2 - x / 2; const t = (s.x - W / 2) / (W / 2); s.y = 180 + t * t * 12 + (s.size > 110 ? 5 : 0); }
  const each = (paint, dy = 0) => { for (const s of spots) { c.save(); c.translate(s.x, s.y + dy); c.rotate(s.lean); c.font = `${s.size}px ${family}`; paint(s); c.restore(); } };
  const outline = (width, color, dy = 0) => each((s) => { c.lineWidth = width; c.strokeStyle = color; c.strokeText(s.ch, 0, 0); }, dy);

  // From back to front: soft shadow, the thick side of the letters, dark rim, white rim, colour, shine.
  c.save(); c.shadowColor = 'rgba(30, 24, 60, 0.45)'; c.shadowBlur = 14 * K; c.shadowOffsetY = 8 * K; outline(30, '#1d2a5e', 6); c.restore();
  for (let d = 9; d >= 1; d--) outline(30, d > 7 ? '#141d45' : '#23357a', d);
  outline(30, '#2b4196');
  outline(19, '#ffffff');
  each((s) => { // a warm edge between white and colour
    c.lineWidth = 6; c.strokeStyle = s.dark; c.strokeText(s.ch, 0, 0);
    const g = c.createLinearGradient(0, -s.size * 0.82, 0, s.size * 0.08);
    g.addColorStop(0, s.light); g.addColorStop(0.42, s.light); g.addColorStop(1, s.dark);
    c.fillStyle = g; c.fillText(s.ch, 0, 0);
  });
  // The shine: the upper part of every letter, cut off by a soft curve.
  const shine = Object.assign(document.createElement('canvas'), { width: W * K, height: H * K });
  const h = shine.getContext('2d');
  h.scale(K, K); h.textAlign = 'center';
  for (const s of spots) {
    h.save(); h.translate(s.x, s.y); h.rotate(s.lean); h.font = `${s.size}px ${family}`; h.fillStyle = '#fff'; h.fillText(s.ch, 0, 0);
    h.restore();
  }
  h.globalCompositeOperation = 'destination-in';
  h.beginPath();
  for (const s of spots) h.ellipse(s.x, s.y - s.size * 0.74, s.size * 0.62, s.size * 0.34, s.lean, 0, 7);
  h.fill();
  c.globalAlpha = 0.42; c.drawImage(shine, 0, 0, W, H); c.globalAlpha = 1;

  // The roof over "ouchi", the home.
  const [first, last] = [spots[4], spots[6]];
  const [l, r, mid] = [first.x - 66, last.x + 60, (first.x + last.x) / 2];
  const roof = (grow, color, dy = 0) => { c.beginPath(); c.moveTo(l, 60 + dy); c.lineTo(mid, 22 + dy); c.lineTo(r, 60 + dy); c.lineWidth = 13 + grow; c.lineCap = 'round'; c.strokeStyle = color; c.stroke(); };
  const smoke = (grow, color, dy = 0) => { c.lineWidth = grow; c.strokeStyle = c.fillStyle = color; c.beginPath(); c.roundRect(r - 66, 13 + dy, 18, 30, 3); c.fill(); if (grow) c.stroke(); };
  for (let d = 6; d >= 1; d--) { smoke(22, '#23357a', d); roof(22, '#23357a', d); }
  smoke(22, '#2b4196'); roof(22, '#2b4196');
  smoke(11, '#ffffff'); roof(11, '#ffffff');
  smoke(0, '#c9713a'); roof(0, '#e8372c');
  c.beginPath(); c.moveTo(l + 2, 57); c.lineTo(mid, 19); c.lineTo(r - 2, 57); c.lineWidth = 4; c.strokeStyle = 'rgba(255,255,255,0.55)'; c.stroke();

  // "Mamore!" - protect it! - on a red burst, like the price tags of a shop.
  c.save();
  c.translate(132, 55); c.rotate(-0.12);
  const burst = (rx, ry, color, dy = 0) => { c.beginPath(); const n = 18; for (let i = 0; i < n * 2; i++) { const a = (i / (n * 2)) * Math.PI * 2; const k = i % 2 ? 0.86 : 1; c.lineTo(Math.cos(a) * rx * k, Math.sin(a) * ry * k + dy); } c.closePath(); c.fillStyle = color; c.fill(); };
  burst(113, 50, '#23357a', 6); burst(113, 50, '#2b4196'); burst(106, 44, '#ffffff'); burst(99, 38, '#e5281f');
  c.font = `42px ${family}`;
  c.lineWidth = 9; c.strokeStyle = '#8f1010'; c.strokeText('まもれ！', 7, 16);
  const gold = c.createLinearGradient(0, -20, 0, 20); gold.addColorStop(0, '#fffbd0'); gold.addColorStop(0.5, '#ffe14d'); gold.addColorStop(1, '#ffb914');
  c.fillStyle = gold; c.fillText('まもれ！', 7, 16);
  c.restore();

  // The English name on a ribbon.
  const [cx, cy, half, tall] = [W / 2, 237, 184, 18];
  const tail = (side) => { c.beginPath(); c.moveTo(cx + side * (half - 14), cy - tall + 7); c.lineTo(cx + side * (half + 38), cy - tall + 7); c.lineTo(cx + side * (half + 24), cy + 7); c.lineTo(cx + side * (half + 38), cy + tall + 7); c.lineTo(cx + side * (half - 14), cy + tall + 7); c.closePath(); };
  c.lineWidth = 5; c.strokeStyle = '#141d45';
  for (const side of [-1, 1]) { tail(side); c.stroke(); c.fillStyle = '#b81d18'; c.fill(); }
  c.beginPath(); c.roundRect(cx - half, cy - tall, half * 2, tall * 2, 7); c.stroke();
  const red = c.createLinearGradient(0, cy - tall, 0, cy + tall); red.addColorStop(0, '#ff5a45'); red.addColorStop(1, '#d9261c');
  c.fillStyle = red; c.fill();
  c.lineWidth = 1.5; c.strokeStyle = 'rgba(255, 236, 170, 0.9)'; c.beginPath(); c.roundRect(cx - half + 5, cy - tall + 4, half * 2 - 10, tall * 2 - 8, 4); c.stroke();
  c.font = '700 25px Ribbon'; c.fillStyle = '#fff'; c.strokeStyle = '#8f1010'; c.lineWidth = 4;
  c.strokeText('Peaceful House Defense', cx, cy + 8.5); c.fillText('Peaceful House Defense', cx, cy + 8.5);

  // A few cherry petals.
  for (const [px, py, size, turn] of [[22, 150, 11, 0.4], [799, 140, 12, 2.2], [768, 226, 8, 4], [66, 226, 9, 5.2], [292, 34, 9, 1.2], [352, 62, 6, 3]]) {
    c.save(); c.translate(px, py); c.rotate(turn);
    c.beginPath(); c.moveTo(0, size); c.bezierCurveTo(-size * 1.2, size * 0.2, -size * 0.7, -size, -size * 0.2, -size * 0.9); c.lineTo(0, -size * 0.55); c.lineTo(size * 0.2, -size * 0.9); c.bezierCurveTo(size * 0.7, -size, size * 1.2, size * 0.2, 0, size); c.closePath();
    c.lineWidth = 4; c.strokeStyle = '#fff'; c.stroke(); c.fillStyle = '#ff9dc0'; c.fill(); c.restore();
  }
  return canvas.toDataURL('image/webp', 0.92);
}, FONT);
writeFileSync(OUT, Buffer.from(data.split(',')[1], 'base64'));
await browser.close();
console.log(`${FONT}: ${Math.round(data.length * 0.75 / 1024)} KB`);
