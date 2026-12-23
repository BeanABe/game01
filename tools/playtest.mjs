// Author: Vu Le Minh
// Plays whole games in a real browser with real key, mouse and touch input.
// Usage: npm run playtest [-- screenshot-folder]     Needs Google Chrome.
import { mkdirSync } from 'node:fs';
import { chromium } from 'playwright-core';
import { createServer } from 'vite';

const OUT = process.argv[2] ?? 'playtest-shots';
const ONLY = process.argv[3]; // e.g. "idle" runs just that check
const SPEED = 7;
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
    active, phase: w.phase, wave: w.wave, coins: w.coins, fence: w.fence, me: me.pos, kinds: w.enemies.map((e) => e.kind), boss: w.boss?.kind, mine: me.weapon, helper: w.kids[w.hero === 'bean' ? 'be' : 'bean'].weapon, moves: w.boss?.boss.act || w.zones.length > 0,
    charge: me.charge, love: w.love, parent: w.guardian?.form, landed: w.guardian?.enter <= 0, foes: w.enemies.length, stars: w.stars, needs: ['lamp', 'sprinkler', 'tower', 'cannon'].filter((id) => w.needsPath(id)), paths: w.paths, place: scene.setup.place, bonus: w.bonus?.kind,
    foe: near(w.enemies), treat: near(w.pickups), buildings: w.buildings, arsenal: w.arsenal, chosen: w.chosen,
    outfits: scene.setup.outfits, fps: game.loop.actualFps, paused: !!scene.pauseBox, shop: scene.shopOpen,
    can: ['weapon', 'house', 'lamp', 'sprinkler', 'tower', 'cannon'].filter((id) => w.canUpgrade(id)),
  };
});
const px = (p) => ({ x: 640 + (p.x - p.y) * 56, y: 158 + (p.x + p.y) * 29 });
const CARDS = ['weapon', 'house', 'lamp', 'sprinkler', 'tower', 'cannon'];
const card = (id) => { const i = CARDS.indexOf(id); return [310 + (i % 3) * 330, 244 + Math.floor(i / 3) * 236]; };
const slot = (i) => [424 + i * 72, 676];
const outfitCard = (n) => [160 + (n - 1) * 240, 390];
const PLACES = ['garden', 'rain', 'snow', 'school', 'park'];
const placeCard = (id) => [160 + PLACES.indexOf(id) * 240, 390];
const GAP = 450; // buttons ignore taps in their first moment

async function open(touch, query = '') {
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 }, hasTouch: touch, isMobile: touch });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('console', (m) => ['error', 'warning'].includes(m.type()) && errors.push(m.text()));
  await page.goto(url + query);
  await page.waitForFunction(() => window.phd?.game.scene.isActive('title'));
  await page.waitForTimeout(GAP);
  const tap = async (x, y) => { await (touch ? page.touchscreen.tap(x, y) : page.mouse.click(x, y)); await page.waitForTimeout(GAP); };
  return { context, page, errors, tap };
}

/** Pick a kid, dress both, choose the place and the mode. `wear` holds outfit numbers for the hero and the companion. */
async function begin({ tap }, { hero, mode, wear, place = 'garden' }, shot = async () => {}) {
  await shot('1-title');
  await tap(hero === 'bean' ? 270 : 1010, 400);
  await shot('2-dress-hero');
  await tap(...outfitCard(wear[0]));
  await shot('2-dress-friend');
  await tap(...outfitCard(wear[1]));
  await shot('2-place');
  await tap(...placeCard(place));
  await shot('2-mode');
  await tap(640, mode === 'easy' ? 300 : 480);
}

async function play(name, setup) {
  const { hero, mode, touch, wear } = setup;
  const session = await open(touch, setup.place ? '?unlock=all' : '');
  const { context, page, errors, tap } = session;
  const shot = (tag) => page.screenshot({ path: `${OUT}/${name}-${tag}.png` });
  const cdp = touch ? await context.newCDPSession(page) : null;
  const touches = (type, points) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: points });
  const must = (ok, what) => { if (!ok) throw new Error(`${name}: ${what}`); };
  let picked = 'blaster'; // the last weapon chosen by hand
  const until = async (test, ms = 8000) => {
    for (const end = Date.now() + ms; Date.now() < end; await page.waitForTimeout(50)) if (test(await read(page))) return;
    throw new Error(`${name}: waited too long; state ${JSON.stringify(await read(page))}`);
  };

  await begin(session, setup, shot);
  await until((s) => s.phase === 'playing');
  const other = hero === 'bean' ? 'be' : 'bean';
  const dressed = (await read(page)).outfits;
  must(dressed[hero] === `${hero}-${wear[0]}` && dressed[other] === `${other}-${wear[1]}`, `wrong outfits ${JSON.stringify(dressed)}`);
  await shot('3-start');
  await page.evaluate((v) => { window.phd.speed = v; }, SPEED);

  const held = new Set();
  const letGo = async () => {
    for (const k of held) await page.keyboard.up(k);
    held.clear();
    if (!touch) await page.mouse.up();
  };
  const seen = new Set();
  const kinds = new Set();
  const helper = new Set();
  const bossShots = new Set();
  const fps = [];
  const bonuses = new Set();
  let specials = 0;
  const parents = new Set();
  let calls = 0;
  let timeouts = 0;
  let breaks = 0;
  let midWave = 0;
  let s;
  for (const end = Date.now() + 150_000; ;) {
    s = await read(page);
    if (Date.now() > end) throw new Error(`${name}: not finished; ${JSON.stringify(s)}`);
    if (s.phase === 'won') break;
    if (s.phase === 'playing' || s.phase === 'bonus') {
      for (const k of s.kinds) if (k !== 'balloon') kinds.add(k);
      if (s.bonus && !bonuses.has(s.bonus) && (s.treat || s.foe)) { bonuses.add(s.bonus); await page.waitForTimeout(150); await shot(`4-bonus-${s.bonus}`); }
      if (s.charge >= 1 && (s.foes >= 2 || s.boss)) {
        if (touch) await tap(1204, 628);
        else await page.keyboard.press('e', { delay: 40 });
        if ((await read(page)).charge < 0.9) { specials++; if (specials < 4) await shot(`4-special${specials}`); }
      }
      if (s.love >= 1 && s.foes >= 1 && !s.parent && s.phase === 'playing') {
        const who = calls % 2 ? 'mom' : 'dad';
        if (touch) await tap(who === 'dad' ? 950 : 1054, 640);
        else await page.keyboard.press(who === 'dad' ? 'q' : 'r', { delay: 40 });
        if ((await read(page)).love < 0.9) calls++;
      }
      if (s.parent && s.landed && !parents.has(s.parent)) { parents.add(s.parent); await shot(`4-parent-${s.parent}`); }
      fps.push(s.fps);
      helper.add(s.helper);
      must(s.mine === s.chosen, `the weapon in hand changed by itself: ${s.mine} instead of ${s.chosen}`);
      if (s.boss && !bossShots.has(s.boss) && (s.moves || ['slime', 'frostking'].includes(s.boss))) { bossShots.add(s.boss); await shot(`4-boss-${s.boss}`); }
      if (!seen.has(s.wave) && s.kinds.length >= 3) { seen.add(s.wave); await shot(`4-wave${s.wave + 1}`); }
      // Once in every game: open the upgrades in the middle of a wave.
      if (!midWave && !touch && s.phase === 'playing' && s.can.length) {
        await letGo();
        await page.keyboard.press('Space');
        await page.waitForTimeout(GAP + 150);
        must((await read(page)).shop, 'the Space key did not open the shop');
        await shot('4-shop-midwave');
        const now = await read(page);
        const pick = now.can[0];
        if (pick) {
          await tap(...card(pick));
          must((await read(page)).coins < now.coins, 'buying mid-wave took no coins');
        }
        await page.keyboard.press('Space');
        await until((n) => !n.shop);
        midWave++;
        continue;
      }
      must(s.chosen === picked, `a pickup changed the weapon from ${picked} to ${s.chosen}`);
      // Use the newest weapon that was found, picked from the bar.
      const owned = Object.keys(s.arsenal);
      if (owned.at(-1) !== s.chosen && !touch) {
        const i = ['blaster', 'tomato', 'bat', 'marble', 'bow', 'bubble', 'radish'].indexOf(owned.at(-1));
        await letGo();
        if (i % 2) await tap(...slot(i));
        else await page.keyboard.press(String(i + 1));
        await until((n) => n.chosen === owned.at(-1) || !['playing', 'bonus'].includes(n.phase));
        picked = (await read(page)).chosen;
        continue;
      }
      const goal = s.treat ?? { x: 3.6, y: 6.4 };
      const [a, b] = [px(s.me), px(goal)];
      const [dx, dy] = [b.x - a.x, b.y - a.y];
      const go = Math.hypot(dx, dy) > 25;
      if (touch) {
        const d = Math.hypot(dx, dy) || 1;
        await touches('touchStart', [{ x: 200, y: 520 }]);
        if (go) await touches('touchMove', [{ x: 200 + (dx / d) * 60, y: 520 + (dy / d) * 60 }]);
        await page.waitForTimeout(60);
        await touches('touchEnd', []);
      } else {
        const want = new Set(go ? [dx > 15 && 'd', dx < -15 && 'a', dy > 10 && 's', dy < -10 && 'w'].filter(Boolean) : []);
        for (const k of held) if (!want.has(k)) { await page.keyboard.up(k); held.delete(k); }
        for (const k of want) if (!held.has(k)) { await page.keyboard.down(k); held.add(k); }
        if (mode === 'challenge' && s.foe) {
          const f = px(s.foe);
          await page.mouse.move(Math.max(340, Math.min(1275, f.x)), Math.max(140, Math.min(560, f.y - 40)));
          await page.mouse.down();
        }
        await page.waitForTimeout(25);
      }
    } else {
      await letGo();
      await page.waitForTimeout(GAP);
      if (s.phase === 'timeout') { timeouts++; await shot('5-timeout'); await tap(520, 575); }
      else {
        breaks++;
        await shot(`5-shop${s.wave + 1}`);
        const wish = ['house', 'tower', 'sprinkler', 'cannon', 'lamp', 'house', 'weapon', 'weapon', 'tower'];
        for (let n = 0; n < 8; n++) {
          const { can, buildings } = await read(page);
          const pick = wish.filter((id) => can.includes(id)).sort((x, y) => (buildings[x] ?? 0) - (buildings[y] ?? 0))[0];
          if (!pick) break;
          await tap(...card(pick));
          if ((await read(page)).needs.includes(pick) && (await read(page)).buildings[pick] === buildings[pick]) {
            if (!seen.has('path')) { seen.add('path'); await shot('5-path'); }
            await tap(n % 2 ? 880 : 400, 340);
            must((await read(page)).paths[pick] === n % 2, `the direction for ${pick} was not kept`);
          }
        }
        await tap(640, 642);
      }
      await until((n) => (n.phase === 'playing' && !n.shop) || n.phase === 'won');
    }
  }
  await letGo();
  must(breaks === 4, `saw ${breaks} upgrade screens instead of 4`);
  must(Object.keys(s.arsenal).length >= 5, `found only ${Object.keys(s.arsenal)}`);
  must(helper.size >= 3, `the companion only used ${[...helper]}`);
  must(bonuses.size === 2, `bonus rounds seen: ${[...bonuses]}`);
  must(calls >= 2, `Mom and Dad came only ${calls} times`);
  must(specials >= 2, `only ${specials} special moves`);
  must(s.stars.length === 5 && s.stars.every((n) => n >= 1), `stars ${s.stars}`);
  const said = await page.evaluate(async () => (await import('/src/audio/voice.ts')).spoken);
  must(new Set(said).size >= 8, `few voices: ${said}`);
  must(said.some((v) => /^(dad|mom)-hello/.test(v)), 'no parent spoke');
  const saved = await page.evaluate(() => JSON.parse(localStorage.getItem('phd-save')));
  must(saved.stars[s.place].every((n, i) => n >= s.stars[i]) && Object.keys(saved.met).length === (s.place === 'snow' ? 11 : 13), `save ${JSON.stringify(saved)}`);
  must(s.buildings.house > 0, 'the house was never upgraded');
  await page.waitForTimeout(900);
  await shot('6-win');
  await tap(520, 575); // Play again
  await until((n) => n.phase === 'playing' && n.wave === 0 && n.coins === 0);
  await page.evaluate(() => window.phd.game.events.emit('blur'));
  await until((n) => n.paused);
  await page.waitForTimeout(GAP);
  await shot('7-pause');
  await tap(640, 376);
  await until((n) => !n.paused);
  // The sticker book knows everyone from this game.
  await page.evaluate(() => { const { scene } = window.phd.game; scene.stop('game'); scene.start('title'); });
  await page.waitForTimeout(GAP);
  await tap(640, 632);
  await page.waitForTimeout(300);
  await shot('8-album');
  await tap(390, 52);
  await shot('8-album-snow');
  await tap(640, 652);
  await context.close();
  fps.sort((x, y) => x - y);
  console.log(`${name}: won, coins left ${s.coins}, fence ${s.fence.hearts}/${s.fence.max}, timeouts ${timeouts}, buildings ${JSON.stringify(s.buildings)}, weapons ${JSON.stringify(s.arsenal)}, median fps ${fps[fps.length >> 1]?.toFixed(0)}, stars ${s.stars}, specials ${specials}, parents ${calls} (${[...parents]}), voice lines ${said.length} (${new Set(said).size} different), errors ${errors.length}`);
  must(!errors.length, errors.slice(0, 5).join(' | '));
}

/** Nobody moves or shoots in Challenge: sooner or later the fence must give way to a kind Time Out. */
async function idle() {
  const session = await open(false);
  const { page, tap } = session;
  await begin(session, { hero: 'be', mode: 'challenge', wear: [1, 1] });
  await page.evaluate(() => { window.phd.speed = 8; });
  let s;
  for (const end = Date.now() + 60_000; (s = await read(page)).phase !== 'timeout'; await page.waitForTimeout(100)) {
    if (Date.now() > end || s.phase === 'won') throw new Error(`idle: no Time Out; state ${JSON.stringify(s)}`);
    // The companion can clear an early wave alone; go on without buying anything.
    if (s.phase === 'cleared') { await page.waitForTimeout(GAP); await tap(640, 642); }
  }
  await page.waitForTimeout(500);
  await page.screenshot({ path: `${OUT}/idle-timeout.png` });
  await tap(520, 575);
  await page.waitForFunction(() => { const w = window.phd.game.scene.getScene('game').world; return w.phase === 'playing' && w.fence.hearts > w.fence.max / 2; });
  await page.close();
  console.log(`idle: Time Out shown in wave ${s.wave + 1}, retry works`);
}

/** The Back button walks through the title steps in reverse. */
async function backButton() {
  const { page, tap } = await open(false);
  await tap(270, 400);
  await tap(...outfitCard(4));
  await tap(...outfitCard(2));
  await tap(...placeCard('park')); // still locked, so nothing happens
  await tap(...placeCard('garden'));
  for (let i = 0; i < 4; i++) await tap(100, 672);
  await page.screenshot({ path: `${OUT}/back.png` });
  await begin({ tap }, { hero: 'be', mode: 'easy', wear: [5, 3] });
  const { outfits } = await read(page);
  if (outfits?.be !== 'be-5' || outfits?.bean !== 'bean-3') throw new Error(`back: wrong outfits ${JSON.stringify(outfits)}`);
  await page.close();
  console.log('back: title steps work in both directions');
}

/** Every place opens with ?unlock=all; its first and last wave are photographed. */
async function places() {
  await Promise.all(PLACES.map(async (place) => {
    const { page, tap, errors } = await open(false, '?unlock=all');
    await begin({ tap }, { hero: 'bean', mode: 'easy', wear: [1, 1], place });
    await page.waitForTimeout(3200);
    if ((await read(page)).place !== place) throw new Error(`places: ${place} did not open`);
    await page.screenshot({ path: `${OUT}/place-${place}-1.png` });
    await page.evaluate(() => {
      const scene = window.phd.game.scene.getScene('game');
      Object.assign(scene.world.buildings, { house: 2, lamp: 2, tower: 2, cannon: 1, sprinkler: 1 });
      scene.world.startWave(4);
      scene.announceWave();
      scene.world.kids.bean.charge = 1;
    });
    await page.waitForTimeout(5500);
    await page.screenshot({ path: `${OUT}/place-${place}-5.png` });
    if (errors.length) throw new Error(`places: ${errors[0]}`);
    await page.close();
  }));
  console.log('places: all five open');
}

/** Each of the six outfits at work, on small visitors and on a boss, in three pictures each. */
async function parents() {
  await Promise.all(['shuttle', 'sword', 'laser', 'pan', 'fire', 'ice'].map(async (form, n) => {
    const { page, tap, errors } = await open(false, '?unlock=all');
    await begin({ tap }, { hero: n % 2 ? 'be' : 'bean', mode: 'easy', wear: [1, 1], place: PLACES[n % 5] });
    await page.waitForTimeout(2800);
    const stage = (kinds) => page.evaluate(([f, list]) => {
      const { world } = window.phd.game.scene.getScene('game');
      Object.assign(world, { queue: [], bossTimer: 0, enemies: [], guardian: null, love: 1 });
      list.forEach((kind, i) => {
        const e = world.addEnemy(kind);
        Object.assign(e, { hp: 14, maxHp: 14, pos: { x: 6.2 - i * 1.3, y: 5.4 + i * 0.9 } });
        if (e.boss) Object.assign(e, { hp: 200, maxHp: 200, state: 'boss' });
      });
      const who = ['shuttle', 'sword', 'laser'].includes(f) ? 'dad' : 'mom';
      const luck = world.random;
      world.lastForm = {};
      world.random = () => ({ shuttle: 0, sword: 0.4, laser: 0.7, pan: 0, fire: 0.4, ice: 0.7 })[f];
      world.call(who);
      world.random = luck;
    }, [form, kinds]);
    await stage(['zombie', 'thief', 'thug']);
    for (const [i, wait] of [450, 900, 800, 700, 800].entries()) { await page.waitForTimeout(wait); await page.screenshot({ path: `${OUT}/parent-${form}-${i + 1}.png` }); }
    if ((await read(page)).parent !== form) throw new Error(`parents: ${form} did not come`);
    await page.waitForTimeout(500);
    await stage(['trash']);
    await page.waitForTimeout(2600);
    await page.screenshot({ path: `${OUT}/parent-${form}-boss.png` });
    await page.waitForFunction(() => !window.phd.game.scene.getScene('game').world.guardian, null, { timeout: 25000 });
    await page.waitForTimeout(700);
    await page.screenshot({ path: `${OUT}/parent-${form}-bye.png` });
    if (errors.length) throw new Error(`parents: ${errors[0]}`);
    await page.close();
  }));
  console.log('parents: all six outfits work');
}

/** Carry a cannon with the mouse and with a finger, from the M key and from the shop. */
async function helpers() {
  for (const touch of [false, true]) {
    const { page, tap, errors, context } = await open(touch);
    await begin({ tap }, { hero: 'be', mode: 'challenge', wear: [1, 1] });
    await page.waitForTimeout(500);
    const spot = () => page.evaluate(() => { const w = window.phd.game.scene.getScene('game').world; return { ...w.spots.cannon, wave: w.kids.be.pos }; });
    await page.evaluate(() => { const { world } = window.phd.game.scene.getScene('game'); Object.assign(world.buildings, { cannon: 1, tower: 1, lamp: 1 }); world.coins = 50; });
    await page.waitForTimeout(500);
    if (touch) { await tap(1160, 102); await tap(292, 642); } else await page.keyboard.press('m');
    await page.waitForTimeout(300);
    const [a, b] = [px(await spot()), px({ x: 3, y: 6 })];
    const grab = { x: a.x, y: a.y - 30 };
    if (touch) {
      const cdp = await context.newCDPSession(page);
      const send = (type, p) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: p ? [p] : [] });
      await send('touchStart', grab); await page.waitForTimeout(60); await send('touchMove', { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }); await page.waitForTimeout(60); await send('touchMove', b);
      await page.waitForTimeout(120); await page.screenshot({ path: `${OUT}/helpers-touch.png` }); await send('touchEnd');
    } else {
      await page.mouse.move(grab.x, grab.y); await page.mouse.down(); await page.mouse.move(b.x, b.y, { steps: 6 });
      await page.waitForTimeout(120); await page.screenshot({ path: `${OUT}/helpers-mouse.png` }); await page.mouse.up();
    }
    const now = await spot();
    if (Math.hypot(now.x - 3, now.y - 6) > 0.3) throw new Error(`helpers: the cannon is at ${JSON.stringify(now)}`);
    if (touch) { await tap(640, 668); await page.screenshot({ path: `${OUT}/helpers-shop.png` }); if (!(await read(page)).shop) throw new Error('helpers: did not return to the shop'); }
    else { await page.keyboard.press('Space'); await page.waitForTimeout(200); if ((await read(page)).shop) throw new Error('helpers: Space opened the shop instead of finishing'); }
    if (errors.length) throw new Error(`helpers: ${errors[0]}`);
    await page.close();
  }
  console.log('helpers: moved by mouse and by touch');
}

const checks = {
  'easy-keys': (n) => play(n, { hero: 'be', mode: 'easy', touch: false, wear: [3, 4] }),
  'challenge-mouse': (n) => play(n, { hero: 'bean', mode: 'challenge', touch: false, wear: [2, 5], place: 'snow' }),
  'easy-touch': (n) => play(n, { hero: 'be', mode: 'easy', touch: true, wear: [2, 3], place: 'park' }),
  idle,
  back: backButton,
  parents,
  helpers,
  places,
};
const results = await Promise.allSettled(Object.entries(checks).filter(([n]) => !ONLY || n === ONLY).map(([n, run]) => run(n)));
await browser.close();
await server.close();
const failed = results.filter((r) => r.status === 'rejected');
for (const f of failed) console.error('FAILED', f.reason.message);
process.exit(failed.length ? 1 : 0);
