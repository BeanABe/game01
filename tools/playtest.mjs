// Author: Vu Le Minh
// Plays whole games in a real browser with real key, mouse and touch input.
// Usage: npm run playtest [-- screenshot-folder]     Needs Google Chrome.
import { mkdirSync } from 'node:fs';
import { chromium } from 'playwright-core';
import { createServer } from 'vite';

const OUT = process.argv[2] ?? 'playtest-shots';
const SPEED = 4;
mkdirSync(OUT, { recursive: true });

const server = await createServer({ server: { port: 0 }, logLevel: 'error' });
await server.listen();
const url = server.resolvedUrls.local[0];
const browser = await chromium.launch({ channel: 'chrome' });

const read = (page) => page.evaluate(() => {
  const { game } = window.phd;
  const scene = game.scene.getScene('game');
  const w = scene?.world;
  const active = game.scene.getScenes(true).map((s) => s.sys.settings.key);
  if (!w || !active.includes('game')) return { active };
  const me = w.kids[w.hero];
  const near = (list) => [...list].sort((a, b) => Math.hypot(a.pos.x - me.pos.x, a.pos.y - me.pos.y) - Math.hypot(b.pos.x - me.pos.x, b.pos.y - me.pos.y))[0]?.pos;
  return {
    active, phase: w.phase, wave: w.wave, coins: w.coins, gate: w.gate.hearts, popped: w.popped, me: me.pos,
    foe: near(w.enemies), treat: near(w.pickups), levels: w.levels, fps: game.loop.actualFps, paused: !!scene.pauseBox,
  };
});
const px = (p) => ({ x: 640 + (p.x - p.y) * 50, y: 128 + (p.x + p.y) * 26 });

async function play(name, { hero, mode, touch }) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 }, hasTouch: touch, isMobile: touch });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('console', (m) => ['error', 'warning'].includes(m.type()) && errors.push(m.text()));
  const shot = (tag) => page.screenshot({ path: `${OUT}/${name}-${tag}.png` });
  const tap = (x, y) => (touch ? page.touchscreen.tap(x, y) : page.mouse.click(x, y));
  const cdp = touch ? await context.newCDPSession(page) : null;
  const touches = async (type, points) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: points });
  const until = async (test, ms = 8000) => {
    for (const end = Date.now() + ms; Date.now() < end; await page.waitForTimeout(50)) if (test(await read(page))) return;
    throw new Error(`${name}: waited too long; state ${JSON.stringify(await read(page))}`);
  };

  await page.goto(url);
  await page.waitForFunction(() => window.phd?.game.scene.isActive('title'));
  await page.waitForTimeout(500);
  await shot('1-title');
  await tap(hero === 'bean' ? 270 : 1010, 400);
  await page.waitForTimeout(400);
  await shot('2-mode');
  await tap(640, mode === 'easy' ? 516 : 636);
  await until((s) => s.phase === 'playing');
  await page.waitForTimeout(700);
  await shot('3-start');
  await page.evaluate((v) => { window.phd.speed = v; }, SPEED);

  const held = new Set();
  let wave = -1;
  let waveStart = 0;
  const seen = new Set();
  const fps = [];
  let timeouts = 0;
  let breaks = 0;
  let s;
  for (const end = Date.now() + 100_000; ;) {
    s = await read(page);
    if (Date.now() > end) throw new Error(`${name}: not finished; ${JSON.stringify(s)}`);
    if (s.phase === 'won') break;
    if (s.wave !== wave) { wave = s.wave; waveStart = Date.now(); }
    s.waveAge = (Date.now() - waveStart) / 1000;
    if (s.phase === 'playing') {
      fps.push(s.fps);
      if (!seen.has(s.wave) && s.foe && s.waveAge > 2.5 && Math.hypot(s.foe.x - s.me.x, s.foe.y - s.me.y) < 5) { seen.add(s.wave); await shot(`4-wave${s.wave + 1}`); }
      const goal = s.treat ?? { x: 4, y: 8.4 };
      const [a, b] = [px(s.me), px(goal)];
      const [dx, dy] = [b.x - a.x, b.y - a.y];
      const go = Math.hypot(dx, dy) > 25;
      if (touch) {
        const d = Math.hypot(dx, dy) || 1;
        await touches('touchStart', [{ x: 250, y: 500 }]);
        if (go) await touches('touchMove', [{ x: 250 + (dx / d) * 60, y: 500 + (dy / d) * 60 }]);
        await page.waitForTimeout(60);
        await touches('touchEnd', []);
      } else {
        const want = new Set(go ? [dx > 15 && 'd', dx < -15 && 'a', dy > 10 && 's', dy < -10 && 'w'].filter(Boolean) : []);
        for (const k of held) if (!want.has(k)) { await page.keyboard.up(k); held.delete(k); }
        for (const k of want) if (!held.has(k)) { await page.keyboard.down(k); held.add(k); }
        if (mode === 'challenge' && s.foe) {
          const f = px(s.foe);
          await page.mouse.move(Math.max(5, Math.min(1275, f.x)), Math.max(80, Math.min(715, f.y - 30)));
          await page.mouse.down();
        }
        await page.waitForTimeout(25);
      }
    } else {
      for (const k of held) await page.keyboard.up(k);
      held.clear();
      if (!touch) await page.mouse.up();
      await page.waitForTimeout(400);
      if (s.phase === 'timeout') { timeouts++; await shot('5-timeout'); await tap(520, 575); }
      else {
        breaks++;
        await shot(`5-break${s.wave + 1}`);
        if (mode === 'easy') await tap(s.levels.sprinkler ? 340 : 640, 372);
        else { await tap(340, 372); await page.waitForTimeout(450); await tap(640, 372); await page.waitForTimeout(450); await tap(640, 590); }
      }
      await until((n) => n.phase === 'playing' || n.phase === 'won');
    }
  }
  if (breaks !== 2) throw new Error(`${name}: an upgrade screen was dismissed by accident`);
  await page.waitForTimeout(1200);
  await shot('6-win');
  await tap(520, 575); // Play again
  await until((n) => n.phase === 'playing' && n.wave === 0 && n.coins === 0);
  await page.evaluate(() => window.phd.game.events.emit('blur'));
  await until((n) => n.paused);
  await shot('7-pause');
  await page.waitForTimeout(400);
  await tap(640, 376);
  await until((n) => !n.paused);
  await context.close();
  fps.sort((x, y) => x - y);
  console.log(`${name}: won, coins ${s.coins}, gate ${s.gate}, timeouts ${timeouts}, levels ${JSON.stringify(s.levels)}, median fps ${fps[fps.length >> 1]?.toFixed(0)}, errors ${errors.length}`);
  if (errors.length) throw new Error(`${name}: ${errors.slice(0, 5).join(' | ')}`);
}

/** Nobody touches the controls in Challenge: the gate must give way to a kind Time Out. */
async function idle() {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  await page.goto(url);
  await page.waitForFunction(() => window.phd?.game.scene.isActive('title'));
  await page.waitForTimeout(500); // buttons ignore taps in their first moment
  await page.mouse.click(1010, 400);
  await page.waitForTimeout(500);
  await page.mouse.click(640, 636);
  await page.waitForTimeout(300);
  await page.evaluate(() => { window.phd.speed = 5; });
  await page.waitForFunction(() => window.phd.game.scene.getScene('game').world.phase === 'timeout', null, { timeout: 60_000 });
  await page.waitForTimeout(500);
  await page.screenshot({ path: `${OUT}/idle-timeout.png` });
  await page.mouse.click(520, 575);
  await page.waitForFunction(() => { const w = window.phd.game.scene.getScene('game').world; return w.phase === 'playing' && w.gate.hearts === w.gate.max; });
  await page.close();
  console.log('idle: Time Out shown, retry works');
}

const results = await Promise.allSettled([
  play('easy-keys', { hero: 'be', mode: 'easy', touch: false }),
  play('challenge-mouse', { hero: 'bean', mode: 'challenge', touch: false }),
  play('easy-touch', { hero: 'be', mode: 'easy', touch: true }),
  idle(),
]);
await browser.close();
await server.close();
const failed = results.filter((r) => r.status === 'rejected');
for (const f of failed) console.error('FAILED', f.reason.message);
process.exit(failed.length ? 1 : 0);
