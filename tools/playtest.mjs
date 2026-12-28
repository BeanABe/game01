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
const PLACES = ['garden', 'rain', 'snow', 'school', 'sweets', 'park'];
const placeCard = (id) => [120 + PLACES.indexOf(id) * 208, 390];
const GAP = 450; // buttons ignore taps in their first moment

/** The first tap on the first page: it brings the menu and the music. */
async function enter(page, tap) {
  await page.waitForFunction(() => window.phd?.game.scene.isActive('title'));
  await page.waitForTimeout(GAP);
  const state = () => page.evaluate(async () => [window.phd.game.scene.getScene('title').waiting, !!(await import('/src/audio/engine.ts')).audio(), (await import('/src/audio/music.ts')).currentSong()].join());
  const before = await state();
  if (!['true,false,title', 'false,true,title'].includes(before)) throw new Error(`first page: ${before}`);
  if (process.env.WELCOME) await page.screenshot({ path: `${OUT}/welcome.png` });
  await tap(640, 330);
  // A busy computer may need a moment to start its sound device.
  for (const end = Date.now() + 5000; Date.now() < end && await state() !== 'false,true,title';) await page.waitForTimeout(100);
  if (await state() !== 'false,true,title') throw new Error(`no music after the first tap: ${await state()}`);
}

async function open(touch, query = '') {
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 }, hasTouch: touch, isMobile: touch });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  // Chrome says this whenever a page would like to play music before the first tap.
  page.on('console', (m) => ['error', 'warning'].includes(m.type()) && !/AudioContext was not allowed to start/.test(m.text()) && errors.push(m.text()));
  await page.goto(url + query);
  const tap = async (x, y) => { await (touch ? page.touchscreen.tap(x, y) : page.mouse.click(x, y)); await page.waitForTimeout(GAP); };
  await enter(page, tap);
  return { context, page, errors, tap };
}

/** Pick a kid, dress both, choose the place. `wear` holds outfit numbers for the hero and the companion. */
async function begin({ page, tap }, { hero, wear, place = 'garden' }, shot = async () => {}) {
  await shot('1-title');
  await tap(hero === 'bean' ? 270 : 1010, 400);
  await shot('2-dress-hero');
  await tap(...outfitCard(wear[0]));
  await shot('2-dress-friend');
  await tap(...outfitCard(wear[1]));
  await shot('2-place');
  await tap(...placeCard(place));
  await page.waitForFunction(() => window.phd.game.scene.isActive('game'), null, { timeout: 60000 }); // the models have to load first
}

async function play(name, setup) {
  const { hero, touch, wear, aim } = setup;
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
  let thumbs = 0;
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
        if (touch) await tap(1026, 652);
        else await page.keyboard.press('e', { delay: 40 });
        if ((await read(page)).charge < 0.9) { specials++; if (specials < 4) await shot(`4-special${specials}`); }
      }
      if (s.love >= 1 && s.foes >= 1 && !s.parent && s.phase === 'playing') {
        const who = calls % 2 ? 'mom' : 'dad';
        if (touch) await tap(...(who === 'dad' ? [1050, 528] : [1174, 456]));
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
        // One thumb on the joystick, the other one on the fire button.
        const d = Math.hypot(dx, dy) || 1;
        const fire = s.foe ? [{ x: 1168, y: 604, id: 2 }] : [];
        await touches('touchStart', [{ x: 150, y: 580, id: 1 }, ...fire]);
        await touches('touchMove', [{ x: 150 + (go ? (dx / d) * 60 : 0), y: 580 + (go ? (dy / d) * 60 : 0), id: 1 }, ...fire]);
        await page.waitForTimeout(90);
        if (!thumbs && s.foe && go) { thumbs++; await shot('4-thumbs'); }
        await touches('touchEnd', []);
      } else {
        const want = new Set(go ? [dx > 15 && 'd', dx < -15 && 'a', dy > 10 && 's', dy < -10 && 'w'].filter(Boolean) : []);
        for (const k of held) if (!want.has(k) && k !== 'f') { await page.keyboard.up(k); held.delete(k); }
        for (const k of want) if (!held.has(k)) { await page.keyboard.down(k); held.add(k); }
        if (aim === 'keys') {
          if (s.foe) { await page.keyboard.down('f'); held.add('f'); }
        } else if (s.foe) {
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
  must(said.some((v) => /^(dad|mom|sir|miss)-shout/.test(v)), 'no parent spoke');
  const saved = await page.evaluate(() => JSON.parse(localStorage.getItem('phd-save')));
  // Helpers that a boss calls may be missing: some bosses are beaten before they call anyone.
  const missed = await page.evaluate(async ([place, met]) => { const { waves, bosses } = (await import('/src/config/tuning.ts')).PLACES[place]; return [...waves.flat(), ...bosses].filter((k) => !met[k]); }, [s.place, saved.met]);
  must(saved.stars[s.place].every((n, i) => n >= s.stars[i]) && !missed.length, `save ${JSON.stringify(saved)}`);
  must(s.buildings.house > 0, 'the house was never upgraded');
  await page.waitForTimeout(900);
  await shot('6-present');
  const prize = await unwrap(session, shot);
  must(prize.count === 1 && Object.values(saved.cards).reduce((a, b) => a + b, 0) === 1, `cards ${JSON.stringify([prize, saved.cards])}`);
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
  for (const [i, tab] of ['rain', 'snow', 'school', 'sweets', 'park'].entries()) { await tap(191 + i * 103, 52); await shot(`8-album-${tab}`); }
  await tap(640, 652);
  await context.close();
  fps.sort((x, y) => x - y);
  console.log(`${name}: won, coins left ${s.coins}, fence ${s.fence.hearts}/${s.fence.max}, timeouts ${timeouts}, buildings ${JSON.stringify(s.buildings)}, weapons ${JSON.stringify(s.arsenal)}, median fps ${fps[fps.length >> 1]?.toFixed(0)}, stars ${s.stars}, specials ${specials}, parents ${calls} (${[...parents]}), voice lines ${said.length} (${new Set(said).size} different), errors ${errors.length}`);
  must(!errors.length, errors.slice(0, 5).join(' | '));
}

const cardIds = (page) => page.evaluate(async () => (await import('/src/cards.ts')).CARD_IDS);
const cardNow = (page) => page.evaluate(() => { const s = window.phd.game.scene.getScene('card'); return s?.scene.isActive() ? { state: s.state, turn: s.stage.turn, ...s.show.card, count: s.show.count } : null; });
const cardIs = (page, state) => page.waitForFunction((want) => { const s = window.phd.game.scene.getScene('card'); return want ? s?.scene.isActive() && s.state === want : !s?.scene.isActive(); }, state, { timeout: 15_000 });
/** Opens the present of a win, turns the card over and puts it into the book. */
async function unwrap({ page, tap }, shot = async () => {}) {
  await tap(640, 575);
  await cardIs(page, 'hidden');
  await page.waitForTimeout(900);
  await shot('6-card-back');
  await tap(640, 350);
  await cardIs(page, 'open');
  await page.waitForTimeout(500);
  await shot('6-card');
  const card = await cardNow(page);
  await tap(640, 664);
  await cardIs(page, null);
  await page.waitForTimeout(GAP);
  return card;
}

/** Presents after a win, every kind of card, turning one around by hand, the pages in the book, and what is left when the 3D models do not arrive. */
async function cards() {
  const win = (page) => page.evaluate(() => { const { world } = window.phd.game.scene.getScene('game'); world.phase = 'won'; world.events.push({ type: 'won', stars: 3 }); });
  const must = (ok, what) => { if (!ok) throw new Error(`cards: ${what}`); };
  const stored = (page) => page.evaluate(() => JSON.parse(localStorage.getItem('phd-save')).cards);
  const wins = async () => {
    const session = await open(true);
    const { page, tap, errors } = session;
    await begin(session, { hero: 'bean', wear: [1, 1] });
    const got = {};
    for (let i = 1; i <= 3; i++) {
      await page.waitForTimeout(600);
      await win(page);
      await page.waitForTimeout(700);
      await tap(520, 575); // where "Play again" will be: the present comes first
      await cardIs(page, 'hidden');
      await page.waitForTimeout(900);
      await tap(640, 350);
      await cardIs(page, 'open');
      const c = await cardNow(page);
      got[`${c.id}-${c.rarity}`] = (got[`${c.id}-${c.rarity}`] ?? 0) + 1;
      await page.waitForTimeout(GAP);
      await tap(640, 664);
      await cardIs(page, null);
      must(JSON.stringify(await stored(page)) === JSON.stringify(got), `book ${JSON.stringify(await stored(page))}, seen ${JSON.stringify(got)}`);
      await page.waitForTimeout(GAP);
      await tap(520, 575);
      await page.waitForFunction(() => { const g = window.phd.game.scene; return !g.isActive('result') && g.getScene('game').world.phase === 'playing'; });
    }
    must(!errors.length, errors[0]);
    await page.close();
  };
  const look = async () => {
    const { page, tap, errors } = await open(false);
    const all = await cardIds(page);
    must(all.length === 20, `${all.length} mascots`);
    await page.evaluate((ids) => {
      const cards = {};
      ids.forEach((id, i) => { cards[`${id}-common`] = 1 + (i % 3); if (i % 4 !== 1) cards[`${id}-rare`] = 1; if (i % 3 === 1) cards[`${id}-legendary`] = 1; });
      localStorage.setItem('phd-save', JSON.stringify({ stars: {}, met: {}, hidden: [], cards }));
    }, all);
    await page.reload();
    await enter(page, tap);
    await tap(640, 632);
    await tap(706, 52);
    await page.screenshot({ path: `${OUT}/cards-book.png` });
    const column = (col) => 640 + (col - 4.5) * 106;
    await tap(column(0), 176); // no card there yet
    must(!(await cardNow(page)), 'a card that is not there was opened');
    for (const [row, rarity] of ['legendary', 'rare', 'common'].entries()) {
      const col = { legendary: 1, rare: 4, common: 9 }[rarity];
      await tap(column(col), 176 + row * 177);
      await cardIs(page, 'open');
      await page.waitForTimeout(900);
      const now = await cardNow(page);
      must(now.rarity === rarity && now.id === all[col], `${JSON.stringify(now)} instead of ${all[col]}, ${rarity}`);
      await page.screenshot({ path: `${OUT}/cards-${rarity}.png` });
      await page.mouse.move(286, 350);
      await page.mouse.down();
      await page.mouse.move(366, 380, { steps: 5 });
      await page.waitForTimeout(100);
      await page.screenshot({ path: `${OUT}/cards-${rarity}-tilted.png` });
      await page.mouse.move(546, 350, { steps: 5 });
      const { turn } = await cardNow(page);
      must(turn > 2, `the hand does not turn the card: ${turn}`);
      await page.waitForTimeout(100);
      await page.screenshot({ path: `${OUT}/cards-${rarity}-behind.png` });
      await page.mouse.up();
      await page.waitForTimeout(1000);
      must(Math.abs((await cardNow(page)).turn) < 0.5, 'the card does not turn back');
      await tap(640, 664);
      await cardIs(page, null);
      must((await read(page)).active.includes('album'), 'the book is gone');
      await page.waitForTimeout(GAP);
    }
    await tap(1160, 652); // the other ten
    await page.screenshot({ path: `${OUT}/cards-book-2.png` });
    await tap(column(0), 176);
    await cardIs(page, 'open');
    must((await cardNow(page)).id === all[10], 'the second page shows somebody else');
    await tap(640, 664);
    await tap(840, 652);
    await tap(column(9), 176 + 2 * 177);
    await cardIs(page, 'open');
    must((await cardNow(page)).id === all[9], 'the way back to the first page does not work');
    must(!errors.length, errors[0]);
    await page.close();
  };
  const without = async () => {
    const context = await browser.newContext({ viewport: { width: 1280, height: 720 } });
    await context.route('**/assets/cards/*.glb', (r) => r.fulfill({ status: 404, body: '' }));
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', (e) => errors.push(String(e)));
    await page.goto(url);
    const tap = async (x, y) => { await page.mouse.click(x, y); await page.waitForTimeout(GAP); };
    await enter(page, tap);
    await begin({ page, tap }, { hero: 'be', wear: [1, 1] });
    await page.waitForTimeout(600);
    await win(page);
    await page.waitForTimeout(700);
    await tap(520, 575);
    await page.waitForTimeout(1200);
    await page.screenshot({ path: `${OUT}/cards-without.png` });
    await tap(640, 664);
    await cardIs(page, null);
    must(Object.keys(await stored(page)).length === 1, 'the flat card did not reach the book');
    must(!errors.length, errors[0]);
    await context.close();
  };
  await Promise.all([wins(), look(), without()]);
  console.log('cards: presents, both pages of the book and turning a card by hand work, and flat cards when a model is missing');
}

/** Nobody moves or shoots: sooner or later the fence must give way to a kind Time Out. */
async function idle() {
  const session = await open(false);
  const { page, tap } = session;
  await begin(session, { hero: 'be', wear: [1, 1] });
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
  const sheet = () => page.evaluate(() => !!window.phd.game.scene.getScene('title').sources);
  await tap(66, 696); // Credits
  await page.screenshot({ path: `${OUT}/credits.png` });
  if (!(await sheet())) throw new Error('back: no credits');
  await tap(270, 400); // the sheet covers the kid behind it
  if (!(await sheet())) throw new Error('back: the credits let a tap through');
  await tap(640, 612);
  if (await sheet()) throw new Error('back: the credits stay');
  await tap(270, 400);
  await tap(...outfitCard(4));
  await tap(...outfitCard(2));
  await tap(...placeCard('park')); // still locked, so nothing happens
  if (!(await read(page)).active.includes('title')) throw new Error('back: a locked place opened');
  for (let i = 0; i < 3; i++) await tap(100, 672);
  await page.screenshot({ path: `${OUT}/back.png` });
  await begin({ page, tap }, { hero: 'be', wear: [5, 3] });
  const { outfits } = await read(page);
  if (outfits?.be !== 'be-5' || outfits?.bean !== 'bean-3') throw new Error(`back: wrong outfits ${JSON.stringify(outfits)}`);
  await page.close();
  console.log('back: credits open and close, title steps work in both directions');
}

/** The seven groups: what they do, how a hit looks, the hint in the bar, and the pictures outside the fight. */
async function groups() {
  const { context, page, tap, errors } = await open(false, '?unlock=all');
  await begin({ page, tap }, { hero: 'bean', wear: [1, 1], place: 'rain' });
  const must = (ok, what) => { if (!ok) throw new Error(`groups: ${what}`); };
  const shot = (tag) => page.screenshot({ path: `${OUT}/groups-${tag}.png` });
  await page.waitForTimeout(2900);
  /** Sets the yard for one picture: who stands where, and what Bean holds. */
  const stage = (list, weapon, me = { x: 5, y: 6 }) => page.evaluate(([list, weapon, me]) => {
    const { world } = window.phd.game.scene.getScene('game');
    Object.assign(world, { queue: [], bossTimer: 0, enemies: [], zones: [], pickups: [], shots: [], phase: 'playing' });
    for (const id of ['blaster', 'tomato', 'bat', 'marble', 'bow', 'bubble', 'radish']) world.arsenal[id] = 0;
    world.kids.be.rest = 99;
    Object.assign(world.kids.bean, { pos: me, grace: 99, cooldown: 0, hearts: 4 });
    world.choose(weapon);
    for (const [kind, more] of list) { const e = world.addEnemy(kind); Object.assign(e, { hp: 60, maxHp: 60 }, more); }
  }, [list, weapon, me]);
  const wait = async (test, what, ms = 9000) => {
    for (const end = Date.now() + ms; Date.now() < end; await page.waitForTimeout(8)) if (await page.evaluate(test)) return;
    throw new Error(`groups: waited too long for ${what}`);
  };
  const first = (state) => `window.phd.game.scene.getScene('game').world.enemies[0]?.state === '${state}'`;
  const hint = () => page.evaluate(() => window.phd.game.scene.getScene('game').hint);

  // Everybody at once, to compare sizes.
  const still = { state: 'steal', timer: 99 };
  await stage([['umibozu', { ...still, pos: { x: 6.6, y: 2.2 } }], ['kasa', { ...still, pos: { x: 6.6, y: 3.4 } }], ['rainboy', { ...still, pos: { x: 6.6, y: 4.6 } }], ['kappa', { ...still, pos: { x: 6.6, y: 5.8 } }],
    ['amabie', { ...still, pos: { x: 5.2, y: 6.8 } }], ['toad', { ...still, pos: { x: 3.9, y: 6.8 } }], ['shizuku', { ...still, pos: { x: 2.8, y: 6.8 } }], ['shizuku', { ...still, pos: { x: 2.2, y: 6.8 } }], ['shizuku', { ...still, pos: { x: 1.6, y: 6.8 } }]], 'blaster', { x: 4.2, y: 5.4 });
  await page.waitForTimeout(500);
  await shot('all');

  await stage([['kasa', { state: 'climbIn', timer: 0.4, pos: { x: 6, y: 7.5 }, entry: { x: 6, y: 7.5 }, outward: { x: 0, y: 1 } }]], 'blaster');
  await page.waitForTimeout(150); await shot('jumper-1-leap');
  await wait(first('crouch'), 'a crouch'); await page.waitForTimeout(380); await shot('jumper-2-crouch');
  await wait(first('pounce'), 'a pounce'); await page.waitForTimeout(60); await shot('jumper-3-pounce');
  must((await hint()) === 'bat', `the hint for a jumper inside is ${await hint()}`);

  await stage([['toad', { state: 'throw', timer: 0.6, pos: { x: 5, y: 10 }, entry: { x: 5, y: 10 }, outward: { x: 0, y: 1 } }]], 'blaster');
  await page.waitForTimeout(480); await shot('thrower-1-swing');
  await wait(`window.phd.game.scene.getScene('game').world.zones.length > 0`, 'a throw'); await page.waitForTimeout(450); await shot('thrower-2-flight');
  await wait(`window.phd.game.scene.getScene('game').hint === 'bow'`, 'the hint for a thrower', 3000);
  await shot('hint-bow');

  // One hit of every kind: good, bad, from too near, and the bat with a thief.
  const strike = async (tag, kind, weapon, more, me, delay = 90) => {
    await stage([[kind, { ...still, ...more }]], weapon, me);
    await page.waitForTimeout(250);
    await page.keyboard.down('f');
    await wait(`(() => { const e = window.phd.game.scene.getScene('game').world.enemies[0]; return e && e.hp < 60; })()`, tag);
    await page.keyboard.up('f');
    await page.waitForTimeout(delay);
    await shot(tag);
  };
  await strike('hit-good', 'umibozu', 'radish', { pos: { x: 6.4, y: 6 } });
  await strike('hit-bad', 'umibozu', 'bat', { pos: { x: 6.4, y: 6 } });
  await strike('hit-bow-near', 'amabie', 'bow', { pos: { x: 6, y: 6 } }, undefined, 200);
  await strike('hit-bat-thief', 'kappa', 'bat', { pos: { x: 6, y: 6 }, loot: 5 }, undefined, 110);
  must(await page.evaluate(() => window.phd.game.scene.getScene('game').world.pickups.length >= 5), 'the thief kept its coins');
  await strike('bubble-thief', 'kappa', 'bubble', { pos: { x: 6.8, y: 5 } }, undefined, 500);

  // The bar stays quiet when the right weapon is in hand, and during a boss fight.
  await stage([['umibozu', { state: 'ram', timer: 3, pos: { x: 2.3, y: 8.15 }, entry: { x: 2.3, y: 8.15 }, outward: { x: 0, y: 1 } }]], 'blaster', { x: 2.3, y: 6 });
  await wait(`window.phd.game.scene.getScene('game').hint === 'radish'`, 'the hint for a giant', 3000);
  await tap(...slot(6));
  must((await hint()) === null, 'the hint stays after the change');
  await page.evaluate(() => { const { world } = window.phd.game.scene.getScene('game'); world.choose('blaster'); world.enemies = []; world.addEnemy('tanuki'); });
  await page.waitForTimeout(600);
  must((await hint()) === null, 'a hint during a boss fight');

  // The card of a wave, the upgrades and the Sticker Book.
  await page.evaluate(() => { const scene = window.phd.game.scene.getScene('game'); scene.world.enemies = []; scene.world.startWave(4); scene.announceWave(); });
  await page.waitForTimeout(900);
  await shot('wave-card');
  await page.waitForTimeout(1800);
  await page.evaluate(() => { window.phd.game.scene.getScene('game').world.choose('bubble'); });
  await page.keyboard.press('Space');
  await page.waitForTimeout(700);
  await shot('upgrades');
  await page.evaluate(() => {
    const save = JSON.parse(localStorage.getItem('phd-save') ?? '{}');
    localStorage.setItem('phd-save', JSON.stringify({ ...save, met: Object.fromEntries(['umibozu', 'namazu', 'kasa', 'rainboy', 'kappa', 'terubozu', 'toad', 'shizuku'].map((k) => [k, 3])) }));
  });
  await page.reload();
  await enter(page, tap);
  await tap(640, 632);
  await page.waitForTimeout(300);
  await tap(191, 52);
  await shot('album');
  must(!errors.length, errors[0]);
  await context.close();
  console.log('groups: crouch, pounce, throw, hits and hints are right');
}

/** Every place opens with ?unlock=all; its first and last wave are photographed. */
async function places() {
  await Promise.all(PLACES.map(async (place) => {
    const { page, tap, errors } = await open(false, '?unlock=all');
    await begin({ page, tap }, { hero: 'bean', wear: [1, 1], place });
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
  console.log('places: all six open');
}

const HELPERS = { shuttle: 'dad', sword: 'dad', laser: 'dad', pan: 'mom', fire: 'mom', ice: 'mom', slugger: 'sir', squirter: 'sir', ruler: 'miss', chalk: 'miss' };
/** Mom, Dad and the teachers with every weapon, on small visitors and on a boss, in several pictures each. */
const parents = (who) => async () => {
  await Promise.all(Object.keys(HELPERS).filter((f) => who.includes(HELPERS[f])).map(async (form, n) => {
    const place = who.includes('sir') ? 'school' : ['garden', 'rain', 'snow', 'sweets', 'park', 'garden'][n];
    const { page, tap, errors } = await open(false, '?unlock=all');
    await begin({ page, tap }, { hero: n % 2 ? 'be' : 'bean', wear: [1, 1], place });
    await page.waitForTimeout(2800);
    const { few, big } = await page.evaluate(async (place) => { const { waves, bosses } = (await import('/src/config/tuning.ts')).PLACES[place]; return { few: [...new Set(waves.flat())].slice(0, 3), big: bosses[1] }; }, place);
    const stage = (kinds) => page.evaluate(([f, who, luckOf, list]) => {
      const { world } = window.phd.game.scene.getScene('game');
      Object.assign(world, { queue: [], bossTimer: 0, enemies: [], guardian: null, love: 1 });
      world.fence.hearts = world.fence.max = 99; // nobody guards it here, and a Time Out would stop the show
      list.forEach((kind, i) => {
        const e = world.addEnemy(kind);
        const hp = i === 2 ? 90 : 14; // the last one stays, or the wave would end too soon
        Object.assign(e, { hp, maxHp: hp, pos: { x: 6.2 - i * 1.3, y: 5.4 + i * 0.9 } });
        if (e.boss) Object.assign(e, { hp: 200, maxHp: 200, state: 'boss' });
      });
      const luck = world.random;
      world.lastForm = {};
      world.random = () => luckOf[f];
      world.call(who);
      world.random = luck;
    }, [form, HELPERS[form], { shuttle: 0, sword: 0.4, laser: 0.7, pan: 0, fire: 0.4, ice: 0.7, slugger: 0, squirter: 0.6, ruler: 0, chalk: 0.6 }, kinds]);
    await stage(few);
    for (const [i, wait] of [450, 900, 800, 700, 800].entries()) { await page.waitForTimeout(wait); await page.screenshot({ path: `${OUT}/parent-${form}-${i + 1}.png` }); }
    const now = await read(page);
    if (now.parent !== form) throw new Error(`parents: ${form} did not come; ${JSON.stringify(now)}`);
    await page.waitForTimeout(500);
    await stage([big]);
    await page.waitForTimeout(2600);
    await page.screenshot({ path: `${OUT}/parent-${form}-boss.png` });
    await page.waitForFunction(() => !window.phd.game.scene.getScene('game').world.guardian, null, { timeout: 25000 });
    await page.waitForTimeout(700);
    await page.screenshot({ path: `${OUT}/parent-${form}-bye.png` });
    if (errors.length) throw new Error(`parents: ${errors[0]}`);
    await page.close();
  }));
  console.log(`${who.join(' and ')}: every weapon works`);
};

/** Carry a cannon with the mouse and with a finger, from the M key and from the shop. */
async function helpers() {
  for (const touch of [false, true]) {
    const { page, tap, errors, context } = await open(touch);
    await begin({ page, tap }, { hero: 'be', wear: [1, 1] });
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

/** Every kind of shot is seen where it really is, on its whole way, and a cannon or tower points along it. */
async function shots() {
  const { page, tap, errors } = await open(false, '?unlock=all');
  // Nobody can speak before the first tap; after it the kid under the pointer says hello, and then the other one.
  const spoken = () => page.evaluate(async () => (await import('/src/audio/voice.ts')).spoken.filter((v) => v.endsWith('-hi')).join());
  await page.mouse.move(270, 400);
  await tap(640, 300);
  for (const [x, said] of [[270, 'bean-hi'], [1010, 'bean-hi,be-hi']]) {
    await page.mouse.move(x, 400);
    await page.waitForTimeout(1500);
    if (await spoken() !== said) throw new Error(`shots: on the first page "${await spoken()}" was said instead of "${said}"`);
  }
  for (const x of [270, 640, 1010, 270]) { await page.mouse.move(x, 400); await page.waitForTimeout(400); }
  if (await spoken() !== 'bean-hi,be-hi') throw new Error(`shots: a kid said hello more than once: ${await spoken()}`);
  await begin({ page, tap }, { hero: 'bean', wear: [1, 1] });
  await page.waitForTimeout(2600);
  await page.mouse.move(700, 560);
  await page.mouse.down(); // keep shooting
  const looks = { blaster: 'drop', marble: 'ball', bubble: 'bubble', smoke: 'ball', tomato: null, bow: null, arrow: null };
  for (const [look, shape] of Object.entries(looks)) {
    await page.evaluate((look) => { // the helper has to stand there before it can aim
      const w = window.phd.game.scene.getScene('game').world;
      Object.assign(w, { queue: [], enemies: [], shots: [] });
      Object.assign(w.buildings, { cannon: look === 'smoke' ? 1 : 0, tower: look === 'arrow' ? 1 : 0 });
    }, look);
    await page.waitForTimeout(250);
    const r = await page.evaluate(([look, shape]) => new Promise((done) => {
      const g = window.phd.game.scene.getScene('game');
      const w = g.world;
      for (const pos of [{ x: 11.2, y: 5 }, { x: 5, y: 11.2 }]) Object.assign(w.addEnemy('zombie'), { hp: 900, maxHp: 900, pos });
      if (look !== 'smoke' && look !== 'arrow') { w.arsenal[look] ??= 0; w.chosen = look; for (const k of Object.values(w.kids)) k.weapon = look; }
      const { fx } = g.stage;
      let drawn = [];
      const show = fx.show;
      fx.show = function (s, at, pose) { if (s === shape) drawn.push([at.x, at.z]); return show.call(this, s, at, pose); };
      let [seen, worst, turned] = [0, 0, 0];
      const born = new Map();
      const check = () => {
        for (const s of w.shots.filter((x) => x.look === look)) {
          if (!born.has(s.id)) born.set(s.id, performance.now());
          if (performance.now() - born.get(s.id) < 220) continue; // it still glides from the muzzle onto its line
          const own = shape ? drawn : [g.shots.get(s.id)?.at].filter(Boolean).map((p) => [p.x, p.z]);
          worst = Math.max(worst, Math.min(9, ...own.map(([x, z]) => Math.hypot(x - s.pos.x, z - s.pos.y))));
          seen++;
          const piece = g.buildings.pieces.get(look === 'smoke' ? 'cannon' : 'tower');
          if (piece && (look === 'smoke' || look === 'arrow') && w.shots.filter((x) => x.look === look).length === 1) turned = Math.max(turned, 1 - Math.cos(piece.turn - Math.atan2(s.vel.x, s.vel.y)));
        }
        drawn = [];
      };
      g.events.on('postupdate', check);
      setTimeout(() => { g.events.off('postupdate', check); delete fx.show; done({ seen, worst, turned }); }, 2400);
    }), [look, shape]);
    if (r.seen < 5 || r.worst > 0.5 || r.turned > 0.05) throw new Error(`shots: ${look} is not drawn where it flies: ${JSON.stringify(r)}`);
  }
  if (errors.length) throw new Error(`shots: ${errors[0]}`);
  await page.close();
  console.log('shots: every kind is seen on its way');
}

/** Every shape of screen is filled, the buttons stay at the corners, and the full screen button works. */
async function screens() {
  const shapes = { 'ipad-air': [1180, 820, 2, true], 'ipad-old': [1024, 768, 2, true], 'phone': [844, 390, 3, true], 'monitor': [1920, 1080, 1, false], 'wide': [1720, 720, 1, false] };
  await Promise.all(Object.entries(shapes).map(async ([name, [width, height, dpr, touch]]) => {
    const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: dpr, hasTouch: touch, isMobile: touch });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', (e) => errors.push(String(e)));
    await page.goto(`${url}?unlock=all`);
    const must = (ok, what) => { if (!ok) throw new Error(`screens: ${name}: ${what}`); };
    // Points of the 1280 x 720 sheet on this screen; its middle is the middle of the screen.
    const k = Math.min(width / 1280, height / 720);
    const [right, bottom] = [640 + width / k / 2, 360 + height / k / 2];
    const spot = (x, y) => [width / 2 + (x - 640) * k, height / 2 + (y - 360) * k];
    const tap = async (x, y) => { await (touch ? page.touchscreen.tap(...spot(x, y)) : page.mouse.click(...spot(x, y))); await page.waitForTimeout(GAP); };
    await enter(page, tap);
    const box = await page.evaluate(() => { const r = document.querySelector('#game canvas').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; });
    must(box.every((v, i) => Math.abs(v - [0, 0, width, height][i]) < 3), `the picture covers ${box}`);
    await page.screenshot({ path: `${OUT}/screen-${name}-title.png` });
    await tap(right - 52, 720 - bottom + 48);
    await page.waitForFunction(() => !!document.fullscreenElement, null, { timeout: 5000 });
    await page.evaluate(() => document.exitFullscreen());
    await page.waitForTimeout(400);
    await begin({ page, tap }, { hero: 'bean', wear: [1, 1], place: 'park' });
    await page.waitForTimeout(3600);
    await page.screenshot({ path: `${OUT}/screen-${name}-play.png` });
    await tap(right - 182, 720 - bottom + 36);
    await page.waitForFunction(() => !!document.fullscreenElement, null, { timeout: 5000 });
    must((await read(page)).phase === 'playing' && !(await read(page)).paused, 'the full screen button stopped the game');
    await page.evaluate(() => document.exitFullscreen());
    await page.waitForTimeout(400);
    await tap(right - 120, 720 - bottom + 102);
    must((await read(page)).shop, 'the Upgrades button is not at its corner');
    await page.screenshot({ path: `${OUT}/screen-${name}-shop.png` });
    await tap(640, 642);
    await tap(right - 42, 720 - bottom + 36);
    must((await read(page)).paused, 'the pause button is not at its corner');
    await page.screenshot({ path: `${OUT}/screen-${name}-pause.png` });
    await tap(640, 376);
    if (touch) {
      const cdp = await context.newCDPSession(page);
      const send = (type, points) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: points.map(([id, x, y]) => ({ id, x: spot(x, y)[0], y: spot(x, y)[1] })) });
      const from = (await read(page)).me;
      const [stick, fire] = [[640 - (right - 640) + 150, bottom - 140], [right - 112, bottom - 116]];
      await send('touchStart', [[1, ...stick], [2, ...fire]]);
      await send('touchMove', [[1, stick[0] + 50, stick[1] + 20], [2, fire[0] + 50, fire[1] - 10]]);
      await page.waitForTimeout(500);
      const now = await page.evaluate(() => { const w = window.phd.game.scene.getScene('game').world; return { me: w.kids.bean.pos, aim: w.kids.bean.aim, shots: w.shots.length }; });
      await page.screenshot({ path: `${OUT}/screen-${name}-thumbs.png` });
      await send('touchEnd', []);
      must(px(now.me).x > px(from).x + 20, 'the joystick does not move the kid');
      must(now.shots > 0 && now.aim.x - now.aim.y > 0.5, `the fire button does not aim: ${JSON.stringify(now)}`);
    }
    // Turning the tablet or changing the window in the middle of a game.
    await page.setViewportSize({ width: Math.round(width * 0.9), height });
    await page.waitForTimeout(500);
    const after = await page.evaluate(() => document.querySelector('#game canvas').getBoundingClientRect().width);
    must(Math.abs(after - Math.round(width * 0.9)) < 3, `after a change the picture is ${after} wide`);
    await page.screenshot({ path: `${OUT}/screen-${name}-changed.png` });
    must(!errors.length, errors[0]);
    await context.close();
  }));
  console.log('screens: every shape is filled');
}

const checks = {
  screens,
  shots,
  keys: (n) => play(n, { hero: 'be', touch: false, aim: 'keys', wear: [3, 4] }),
  mouse: (n) => play(n, { hero: 'bean', touch: false, wear: [2, 5], place: 'snow' }),
  touch: (n) => play(n, { hero: 'be', touch: true, wear: [2, 3], place: 'park' }),
  sweets: (n) => play(n, { hero: 'bean', touch: false, wear: [4, 1], place: 'sweets' }),
  school: (n) => play(n, { hero: 'be', touch: true, wear: [5, 2], place: 'school' }),
  rain: (n) => play(n, { hero: 'be', touch: false, wear: [1, 4], place: 'rain' }),
  idle,
  back: backButton,
  parents: parents(['dad', 'mom']),
  teachers: parents(['sir', 'miss']),
  helpers,
  groups,
  places,
  cards,
};
const results = await Promise.allSettled(Object.entries(checks).filter(([n]) => !ONLY || n === ONLY).map(([n, run]) => run(n)));
await browser.close();
await server.close();
const failed = results.filter((r) => r.status === 'rejected');
for (const f of failed) console.error('FAILED', f.reason.message);
process.exit(failed.length ? 1 : 0);
