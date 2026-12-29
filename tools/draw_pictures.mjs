// Author: Vu Le Minh
// Draws the flat pictures for menus, the shop and the sticker book from the 3D models, with the
// same paint as in the game. Usage: npm run draw-pictures [-- name ...]     Needs Google Chrome.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { chromium } from 'playwright-core';
import { createServer } from 'vite';

const OUT = 'public/assets/pictures';
const { models } = JSON.parse(readFileSync('art3d/catalog.json', 'utf8'));
const inside = (category) => Object.keys(models).filter((n) => models[n].category === category);
const isWeapon = /^(blaster|tomato|bat|marble|bow|bubble|radish)(-\d)?$/;
const FRONT = 0.42; // people and visitors look a little to the right
const YARD = -Math.PI / 4; // as they stand in the yard

/** name, model, height or width in pixels at most, turn and tilt in radians, and for faces the share of the height. */
const jobs = [
  ...inside('characters').map((n) => ({ name: n, box: [600, 800], turn: FRONT, tilt: 0.14, line: 4 })),
  ...inside('characters').map((n) => ({ name: `face-${n}`, model: n, box: [150, 150], turn: 0.3, tilt: 0.1, face: n.startsWith('be') ? 0.58 : 0.44 })),
  ...['zombie', 'kappa', 'penguin', 'notebook', 'donut', 'chochin'].map((n) => ({ name: `face-${n}`, model: n, box: [110, 110], turn: 0.3, tilt: 0.1, face: n === 'zombie' || n === 'penguin' || n === 'kappa' ? 0.6 : 1 })),
  ...inside('monsters').filter((n) => !n.startsWith('balloon-')).map((n) => ({ name: n, box: models[n].width > 1.7 || models[n].height > 1.7 ? [360, 330] : [240, 240], turn: FRONT, tilt: 0.16 })),
  ...inside('weapons').filter((n) => isWeapon.test(n)).map((n) => ({ name: n, box: [170, 170], turn: 1.15, tilt: 0.25, roll: /^(bat|radish|bow)/.test(n) ? 0.75 : 0.2 })),
  { name: 'milk', box: [120, 130], turn: 0.5, tilt: 0.25 },
  ...inside('helpers').map((n) => ({ name: n, box: [230, 250], turn: 0.55, tilt: 0.36 })),
  ...inside('buildings').filter((n) => !/^(ground|house-star)/.test(n)).map((n) => ({ name: n, box: [420, 380], turn: YARD, tilt: 0.45 })),
  ...['leaf-maple-red', 'leaf-maple-orange', 'leaf-ginkgo'].map((n) => ({ name: n, box: [64, 64], turn: 0, tilt: 1.3 })),
  ...inside('decor').filter((n) => n !== 'sakura').map((n) => ({ name: n, box: [240, 230], turn: 0.4, tilt: 0.42 })),
];

const only = process.argv.slice(2);
const wanted = only.length ? jobs.filter((j) => only.includes(j.name)) : jobs;

const server = await createServer({ server: { port: 0 }, logLevel: 'error' });
await server.listen();
const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage();
page.on('pageerror', (e) => console.error(String(e)));
// Pictures are larger than the figures in the game, so they are drawn from finer copies (see pack_models.mjs).
await page.route('**/assets/models/*.glb', (route) => {
  const path = `art3d/fine/${route.request().url().split('/').at(-1)}`;
  return existsSync(path) ? route.fulfill({ path }) : route.continue();
});
await page.goto(server.resolvedUrls.local[0]);
mkdirSync(OUT, { recursive: true });
const done = await page.evaluate(async (list) => {
  const T = await import('/node_modules/.vite/deps/three.js');
  const { loadModels } = await import('/src/three/models.ts');
  const { Actor } = await import('/src/three/Actor.ts');
  const { EYE, SUN } = await import('/src/three/material.ts');
  const BIG = 1400;
  const renderer = new T.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(BIG, BIG, false);
  renderer.shadowMap.enabled = true;
  await loadModels(list.map((j) => j.model ?? j.name));
  const out = [];
  for (const j of list) {
    const scene = new T.Scene();
    const actor = new Actor(j.model ?? j.name, { lean: false, line: 0 });
    scene.add(actor.group);
    actor.figure.rotation.set(j.roll ? -j.roll : 0, j.turn, 0, 'YXZ');
    actor.play([{ name: actor.can('idle') ? 'idle' : 'none' }], 1);
    scene.updateMatrixWorld(true);
    // The camera looks from the front, a little from above.
    EYE.set(0, Math.sin(j.tilt), Math.cos(j.tilt));
    SUN.set(-0.6, 0.9, 0.85).normalize();
    const camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.1, 100);
    camera.position.copy(EYE).multiplyScalar(40);
    camera.lookAt(0, 0, 0);
    camera.updateMatrixWorld();
    const [lo, hi] = [new T.Vector2(1e9, 1e9), new T.Vector2(-1e9, -1e9)];
    const v = new T.Vector3();
    actor.group.traverse((o) => {
      if (!o.isMesh || o.material.side === T.BackSide) return;
      const n = o.geometry.attributes.position.count;
      for (let i = 0; i < n; i++) {
        o.getVertexPosition(i, v).applyMatrix4(o.matrixWorld).applyMatrix4(camera.matrixWorldInverse);
        lo.min(v); hi.max(v);
      }
    });
    if (j.face) { lo.y = hi.y - (hi.y - lo.y) * j.face; const [m, r] = [(lo.x + hi.x) / 2, (hi.y - lo.y) / 2]; lo.x = m - r; hi.x = m + r; }
    // The outline is as thick on every picture.
    const fit = Math.min(j.box[0] / (hi.x - lo.x), j.box[1] / (hi.y - lo.y)) * 0.97;
    const line = (j.line ?? 2.1) / fit;
    actor.look.line.uniforms.uLine.value = line;
    lo.subScalar(line * 1.4); hi.addScalar(line * 1.4);
    const [w, h] = [Math.round((hi.x - lo.x) * fit), Math.round((hi.y - lo.y) * fit)];
    const side = Math.max(hi.x - lo.x, hi.y - lo.y);
    Object.assign(camera, { left: lo.x, right: lo.x + side, top: hi.y, bottom: hi.y - side });
    camera.updateProjectionMatrix();
    const sun = new T.DirectionalLight(0xffffff, 1);
    sun.position.copy(SUN).multiplyScalar(20);
    sun.castShadow = true;
    const r = side * 1.6;
    Object.assign(sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 1, far: 60 });
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.bias = -0.001;
    sun.shadow.normalBias = 0.01 * side;
    scene.add(sun);
    renderer.setClearColor(0, 0);
    renderer.render(scene, camera);
    const cut = document.createElement('canvas');
    cut.width = w; cut.height = h;
    const c = cut.getContext('2d');
    c.imageSmoothingQuality = 'high';
    const px = BIG / side;
    c.drawImage(renderer.domElement, 0, 0, (hi.x - lo.x) * px, (hi.y - lo.y) * px, 0, 0, w, h);
    out.push([j.name, cut.toDataURL('image/webp', 0.9).split(',')[1], w, h]);
    actor.destroy();
    sun.shadow.dispose();
  }
  return out;
}, wanted);
let bytes = 0;
for (const [name, data] of done) { const b = Buffer.from(data, 'base64'); bytes += b.length; writeFileSync(`${OUT}/${name}.webp`, b); }
console.log(`${done.length} pictures, ${(bytes / 1024).toFixed(0)} KB`);
await browser.close();
await server.close();
