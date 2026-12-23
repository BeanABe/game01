// Author: Vu Le Minh
import { describe, expect, it } from 'vitest';
import {
  BONUS, BOSS, BOSSES, COST, ENEMIES, FORMS, FORM_IDS, GUARDIAN, HOUSE_HEARTS, ITEM, KID, MODES, OUTFITS, PATHS, PLACES, PLACE_IDS, SPECIAL, WAVES, WEAPONS, WEAPON_IDS, YARD, castOf,
  type BossKind, type Difficulty, type EnemyKind, type FormId, type ParentId, type PathId, type PlaceId, type UpgradeId, type VisitorKind, type WeaponId,
} from '../src/config/tuning';
import { dist, keepInYard, nearest, towards } from '../src/logic/geometry';
import type { Enemy, KidInput } from '../src/logic/types';
import { World, type Setup } from '../src/logic/world';

const DT = 1 / 60;
const IDLE: KidInput = { move: { x: 0, y: 0 }, fire: false, aim: null };
const HOLD_FIRE: KidInput = { ...IDLE, fire: true };
const KINDS = Object.keys(ENEMIES) as EnemyKind[];

function seeded(seed: number) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** A world with nobody coming except the enemies a test adds. */
function quiet(d: Difficulty = 'easy', seed = 1, setup: Setup = {}) {
  const w = new World(d, 'bean', seeded(seed), setup);
  Object.assign(w, { queue: [], bossTimer: 0 });
  return w;
}
/** Hold an enemy still at a spot. */
function pin(w: World, kind: VisitorKind, x: number, y: number): Enemy {
  const e = w.addEnemy(kind);
  Object.assign(e, { state: 'steal', timer: 9999, pos: { x, y } });
  return e;
}

/** A so-so player: picks up treats, otherwise walks up to visitors or waits by the gate. */
function casual(w: World): KidInput {
  const me = w.kids[w.hero];
  const treat = nearest(me.pos, w.pickups);
  const foe = nearest(me.pos, w.enemies);
  const reach = WEAPONS[w.chosen].range;
  const goal = foe && dist(me.pos, foe.pos) < 3 && WEAPONS[w.chosen].type === 'melee' ? foe.pos
    : treat?.pos ?? (foe ? keepInYard(foe.pos) : { x: 3, y: 6 });
  const stop = goal === treat?.pos ? 0.2 : Math.min(reach - 0.4, 2);
  return { move: dist(goal, me.pos) > stop ? towards(me.pos, goal) : { x: 0, y: 0 }, fire: true, aim: null, special: w.enemies.length >= 3 || !!w.boss };
}

/** The same player aiming by hand: up to 25 degrees off, and firing 60% of the time. */
function handAimed(seed: number) {
  const rnd = seeded(seed * 7);
  let off = 0;
  let firing = true;
  let next = 0;
  return (w: World): KidInput => {
    const plan = casual(w);
    next -= DT;
    if (next <= 0) { next = 0.4; off = (rnd() - 0.5) * 2 * (25 * Math.PI / 180); firing = rnd() < 0.6; }
    const me = w.kids[w.hero];
    const foe = nearest(me.pos, w.enemies);
    if (!foe) return { ...plan, fire: false };
    const a = towards(me.pos, foe.pos);
    const [c, s] = [Math.cos(off), Math.sin(off)];
    return { ...plan, fire: firing, aim: { x: a.x * c - a.y * s, y: a.x * s + a.y * c } };
  };
}

const WISHES: UpgradeId[] = ['sprinkler', 'house', 'weapon', 'tower', 'lamp', 'cannon'];

function playAll(difficulty: Difficulty, seed: number, player: (w: World) => KidInput, shops = true, place: PlaceId = 'garden') {
  const w = new World(difficulty, 'bean', seeded(seed), { place });
  let time = 0;
  const timeouts = WAVES.map(() => 0);
  const met = new Set<VisitorKind>();
  const used = new Set<WeaponId>();
  const fights: number[] = WAVES.map(() => 0);
  while (w.phase !== 'won' && time < 1800) {
    if (w.phase === 'timeout') { timeouts[w.wave]++; w.retryWave(); }
    if (w.phase === 'cleared') {
      if (shops) for (const id of WISHES) w.upgrade(id, (seed % 2) as 0 | 1);
      const found = Object.keys(w.arsenal) as WeaponId[];
      if (shops) w.choose(found[found.length - 1]); // a child tries the newest toy
      w.nextWave();
    }
    w.step(DT, { [w.hero]: player(w) });
    time += DT;
    for (const e of w.enemies) met.add(e.kind);
    if (w.boss) fights[w.wave] += DT;
    used.add(w.kids.be.weapon);
  }
  return { w, time, timeouts, met, used, fights };
}
const report = (name: string, runs: ReturnType<typeof playAll>[]) =>
  console.log(name, runs.map((r) => `${Math.round(r.time)}s to${r.timeouts.join('')} f${r.w.fence.hearts}/${r.w.fence.max} w${Object.keys(r.w.arsenal).length} b${Object.values(r.w.buildings).join('')} c${r.w.coins} boss${r.fights.map(Math.round)} npc${r.used.size} stars${r.w.stars.join('')}`).join(' | '));

describe('yard', () => {
  it('keeps points inside the fence and out of the house', () => {
    expect(keepInYard({ x: 50, y: -3 })).toEqual({ x: YARD.size - YARD.margin, y: YARD.margin });
    const p = keepInYard({ x: 2, y: 3 });
    expect(p.x >= YARD.house.x || p.y >= YARD.house.y).toBe(true);
  });
});

describe('visitors', () => {
  it.each(PLACE_IDS)('%s: at least three kinds in every wave, and its whole cast appears', (place) => {
    const { waves, bosses } = PLACES[place];
    expect(waves).toHaveLength(5);
    expect(new Set(bosses).size).toBe(5);
    for (const wave of waves) {
      expect(new Set(wave).size).toBeGreaterThanOrEqual(3);
      for (let i = 1; i < wave.length; i++) expect(wave[i]).not.toBe(wave[i - 1]);
    }
    expect(new Set(waves.flat()).size).toBe(place === 'snow' ? 6 : 7);
  });

  it.each(KINDS)('%s does its own thing and never breaks the wave', (kind) => {
    const w = quiet('challenge', 5); // nobody shoots by themselves
    w.coins = 20;
    w.fence.hearts = w.fence.max = 1000;
    w.kids.bean.rest = w.kids.be.rest = ENEMIES[kind].style === 'hover' ? 0 : 9999;
    const e = w.addEnemy(kind);
    e.hp = 1e9;
    let rings = 0;
    for (let t = 0; t < 60; t += DT) {
      w.step(DT, { bean: IDLE, be: IDLE });
      rings += w.takeEvents().filter((ev) => ev.type === 'ring').length;
    }
    const style = ENEMIES[kind].style;
    if (style === 'ram') expect(w.fence.hearts).toBeLessThan(1000);
    if (style === 'sneak') { expect(w.enemies).not.toContain(e); expect(w.coins).toBe(20 - ENEMIES[kind].power); }
    if (style === 'hover') expect(rings).toBeGreaterThan(5);
  });

  it('drop what they stole when popped', () => {
    const w = quiet();
    w.coins = 10;
    const thief = pin(w, 'thief', YARD.porch.x, YARD.porch.y);
    thief.timer = 0.01;
    w.kids.bean.rest = w.kids.be.rest = 99;
    w.step(DT, {});
    expect([w.coins, thief.loot, thief.state]).toEqual([4, 6, 'flee']);
    w.shots.push({ id: 999, look: 'blaster', pos: { ...thief.pos }, vel: { x: 0, y: 0 }, life: 1, damage: 99, push: 0, hitRadius: 1, splash: 0, stun: 0, slow: 0, bounce: 0, hit: [] });
    w.step(DT, {});
    expect(w.pickups.filter((p) => p.kind === 'coin')).toHaveLength(ENEMIES.thief.coins + 6);
  });
});

describe('snowy day', () => {
  const snowy = PLACES.snow;
  it('has visitors and bosses of its own', () => {
    const others = PLACE_IDS.filter((p) => p !== 'snow').flatMap(castOf);
    expect(castOf('snow').filter((k) => others.includes(k))).toEqual([]);
    expect(castOf('snow')).toHaveLength(11);
    expect(snowy.bosses).toHaveLength(5);
  });

  it('the imp marks a spot, throws, then bumps the fence', () => {
    const w = quiet('challenge', 5, { place: 'snow' });
    w.fence.hearts = w.fence.max = 1000;
    const e = w.addEnemy('imp');
    e.hp = 1e9;
    let [thrown, bumpsBefore, hearts] = [false, 0, 0];
    for (let t = 0; t < 30 && w.fence.hearts === 1000; t += DT) {
      w.kids.bean.hearts = w.kids.be.hearts = hearts = 4;
      w.step(DT, { bean: IDLE, be: IDLE });
      const kinds = w.takeEvents();
      if (!thrown) bumpsBefore += kinds.filter((ev) => ev.type === 'ram').length;
      thrown ||= w.zones.some((z) => z.look === 'snowball');
      if (kinds.some((ev) => ev.type === 'splat')) expect(Math.min(w.kids.bean.hearts, w.kids.be.hearts)).toBe(hearts - 1); // they stood still
    }
    expect([thrown, bumpsBefore]).toEqual([true, 0]);
    expect(w.fence.hearts).toBe(999);
  });
});

describe('weapons', () => {
  it.each(WEAPON_IDS)('%s pops a visitor and gets stronger with levels', (id) => {
    const timeToPop = (level: number) => {
      const w = quiet('challenge');
      w.arsenal[id] = level;
      w.choose(id);
      w.kids.be.rest = 9999;
      w.kids.bean.pos = { x: 5, y: 6 };
      const e = pin(w, 'zombie', 6.3, 6);
      e.hp = 20;
      let t = 0;
      for (; e.hp > 0 && t < 60; t += DT) { e.pos = { x: 6.3, y: 6 }; e.stun = 0; w.kids.bean.hearts = 9; w.step(DT, { bean: HOLD_FIRE }); }
      return t;
    };
    const basic = timeToPop(0);
    expect(basic).toBeLessThan(30);
    expect(timeToPop(3)).toBeLessThan(basic * 0.75);
  });

  it('are dropped one by one and never change the weapon in hand', () => {
    const w = quiet();
    for (let i = 0; i < ITEM.weaponAtPop; i++) pin(w, 'dog', 4.4, 6).hp = 0.1;
    for (let t = 0; t < 1.5 && !w.arsenal.tomato && w.phase === 'playing'; t += DT) w.step(DT, { bean: HOLD_FIRE });
    for (let t = 0; t < 3; t += DT) w.step(DT, {});
    expect([w.arsenal.tomato, w.chosen]).toEqual([0, 'blaster']);
    expect(w.choose('tomato')).toBe(true);
    w.step(DT, { bean: IDLE });
    expect(w.kids.bean.weapon).toBe('tomato');
    expect(w.choose('bow')).toBe(false); // not found yet
    expect(w.choose('blaster')).toBe(true);
  });

  it('shoot by themselves in Easy only', () => {
    for (const d of ['easy', 'challenge'] as const) {
      const w = quiet(d);
      pin(w, 'dog', 5, 7);
      w.step(DT, { bean: IDLE, be: IDLE });
      expect(w.shots.length > 0).toBe(d === 'easy');
    }
  });
});

describe('kids', () => {
  it('sit down to rest at zero hearts and get up with full hearts', () => {
    const w = quiet();
    pin(w, 'cat', 5, 6).hp = 1e9;
    w.kids.bean.pos = { x: 5, y: 6 };
    w.kids.bean.hearts = 1;
    w.kids.be.milkCooldown = 99;
    w.step(DT, { bean: IDLE });
    expect(w.kids.bean.rest).toBeGreaterThan(0);
    for (let t = 0; t < KID.restTime + 0.1; t += DT) w.step(DT, { bean: IDLE });
    expect([w.kids.bean.rest, w.kids.bean.hearts]).toEqual([0, MODES.easy.kidHearts]);
  });

  it('can both be controlled by people', () => {
    const w = quiet();
    const [a, b] = [w.kids.bean.pos.x, w.kids.be.pos.x];
    w.step(0.1, { bean: { ...IDLE, move: { x: 1, y: 0 } }, be: { ...IDLE, move: { x: -1, y: 0 } } });
    expect(w.kids.bean.pos.x).toBeGreaterThan(a);
    expect(w.kids.be.pos.x).toBeLessThan(b);
  });

  it('the companion goes to the trouble instead of following the player', () => {
    const w = quiet();
    const thief = pin(w, 'thief', 6.8, 1);
    thief.hp = thief.maxHp = 6;
    w.kids.bean.pos = { x: 0.6, y: 6.9 };
    w.kids.be.pos = { x: 1.6, y: 6.9 };
    let t = 0;
    for (; thief.hp > 0 && t < 20; t += DT) w.step(DT, { bean: IDLE });
    expect(t).toBeLessThan(10);
    expect(w.kids.bean.pos).toEqual({ x: 0.6, y: 6.9 });
    expect(dist(w.kids.be.pos, w.kids.bean.pos)).toBeGreaterThan(4);
  });

  it('the companion finds its way round the house from anywhere', () => {
    for (let i = 0; i < 40; i++) {
      const rnd = seeded(i);
      const w = quiet('challenge', i);
      w.arsenal.bat = w.arsenal.radish = 0;
      w.chosen = 'bat';
      w.kids.bean.pos = { x: 4, y: 5.8 };
      w.kids.be.pos = i % 2 ? { x: 0.5 + rnd() * 3, y: 4.9 + rnd() * 2 } : { x: 3.5 + rnd() * 3, y: 0.5 + rnd() * 4 };
      const [x, y] = i % 2 ? [3.6 + rnd() * 3, 0.5 + rnd() * 4] : [0.5 + rnd() * 3, 5 + rnd() * 2];
      const e = pin(w, 'thief', x, y);
      let t = 0;
      for (; e.hp > 0 && t < 30; t += DT) w.step(DT, { bean: IDLE });
      expect(t, `start ${i}`).toBeLessThan(25);
    }
  });

  it('the companion steps out of marked spots and charges', () => {
    const w = quiet();
    pin(w, 'dog', 0.6, 30).hp = 1e9;
    w.kids.be.pos = { x: 5.5, y: 6 };
    w.zones.push({ id: 900, pos: { x: 5.5, y: 6 }, from: { x: 5, y: 3 }, r: 0.8, timer: 1, total: 1, look: 'peel' });
    for (let t = 0; t < 1.2; t += DT) w.step(DT, { bean: IDLE });
    expect(w.kids.be.hearts).toBe(MODES.easy.kidHearts);
  });

  it('the companion changes weapons without touching the choice of the player', () => {
    const w = quiet();
    for (const id of WEAPON_IDS) w.arsenal[id] = 0;
    const seen = new Set<WeaponId>();
    const look = (kinds: EnemyKind[], x: number, y: number) => {
      w.enemies = [];
      for (const k of kinds) pin(w, k, x, y);
      for (let t = 0; t < 4; t += DT) {
        for (const e of w.enemies) { e.hp = e.maxHp; e.pos = { x, y }; e.push = { x: 0, y: 0 }; }
        w.step(DT, { bean: IDLE });
        seen.add(w.kids.be.weapon);
        expect(w.kids.bean.weapon).toBe('blaster');
      }
    };
    look(['thug'], 5.5, 9.5);
    look(['dog', 'dog', 'cat'], 5.5, 9.5);
    look(['thief'], 5.5, 5.5);
    expect(seen.size).toBeGreaterThanOrEqual(3);
  });

  it('keep some room between them', () => {
    const w = quiet();
    pin(w, 'dog', 0.6, 20).hp = 1e9; // keeps the wave going, far away
    w.kids.be.pos = { ...w.kids.bean.pos };
    for (let t = 0; t < 1.2; t += DT) w.step(DT, { bean: IDLE });
    const gap = dist(w.kids.be.pos, w.kids.bean.pos);
    expect(gap).toBeGreaterThan(1);
  });
});

describe('bosses', () => {
  it('come alone, after everybody else, in every wave', () => {
    const w = quiet();
    Object.assign(w, { bossTimer: BOSS.enterDelay, wave: 2 });
    const dog = pin(w, 'dog', 6, 7);
    dog.hp = 1e9;
    for (let t = 0; t < 5; t += DT) w.step(DT, { bean: IDLE });
    expect(w.boss).toBeNull();
    dog.hp = 0.1;
    for (let t = 0; t < 6; t += DT) w.step(DT, { bean: IDLE });
    expect(w.boss?.kind).toBe(PLACES.garden.bosses[2]);
    expect(w.phase).toBe('playing');
  });

  it.each(Object.keys(BOSSES) as BossKind[])('%s uses all its moves, threatens the fence and can be beaten', (kind) => {
    const w = quiet('challenge', 3);
    w.fence.hearts = w.fence.max = 1000;
    const e = w.addEnemy(kind);
    e.hp = e.maxHp = 1e6;
    const seen = new Set<string>();
    const tick = () => { w.step(DT, { bean: IDLE, be: IDLE }); w.takeEvents().forEach((ev) => seen.add(ev.type)); };
    for (let t = 0; t < 40; t += DT) tick();
    const sign = { toss: 'splat', stomp: 'splat', charge: 'crash', rings: 'ring', call: 'call' };
    for (const act of BOSSES[kind].acts) expect(seen).toContain(sign[act]);
    expect(w.fence.hearts).toBeLessThan(1000);
    e.hp = 0.1;
    e.pos = { x: 5, y: 6 };
    w.shots.push({ id: 999, look: 'blaster', pos: { x: 5, y: 6 }, vel: { x: 0, y: 0 }, life: 1, damage: 9, push: 0, hitRadius: 1, splash: 0, stun: 0, slow: 0, bounce: 0, hit: [] });
    for (const o of w.enemies) if (o !== e) o.hp = 0;
    w.step(DT, { bean: IDLE, be: IDLE });
    expect(w.boss).toBeNull();
    expect(w.pickups.filter((p) => p.kind === 'coin').length).toBeGreaterThanOrEqual(BOSSES[kind].coins);
    expect(w.pickups.some((p) => p.kind === 'weapon')).toBe(true);
  });

  it.each(['slime', 'frostking'] as const)('%s splits into little ones twice', (kind) => {
    const w = quiet('easy');
    const e = w.addEnemy(kind);
    for (let t = 0; t < 60 && e.hp > 0; t += DT) { w.fence.hearts = 9; w.step(DT, { bean: { ...IDLE, move: { x: 0, y: 0 } } }); }
    expect([e.hp, e.boss!.helpers]).toEqual([0, 2]);
  });
});

describe('upgrades', () => {
  const ids = Object.keys(COST) as UpgradeId[];
  it.each(ids)('%s can be bought during a wave, up to the top level', (id) => {
    const w = quiet('challenge');
    expect(w.upgrade(id)).toBe(false); // no coins yet
    w.coins = 999;
    const before = w.fence.max;
    let n = 0;
    while (w.upgrade(id, 0)) n++;
    expect(n).toBe(COST[id].length);
    expect(w.coins).toBe(999 - COST[id].reduce((a, b) => a + b, 0));
    if (id === 'house') expect(w.fence.max).toBe(before + n * HOUSE_HEARTS);
  });

  it('Easy gives one free pick after a wave', () => {
    const w = quiet('easy');
    for (let t = 0; t < 2; t += DT) w.step(DT, {});
    expect([w.phase, w.freePicks]).toEqual(['cleared', 1]);
    expect([w.upgrade('cannon'), w.upgrade('cannon'), w.coins]).toEqual([true, false, 0]);
  });

  it.each(['sprinkler', 'tower', 'cannon'] as const)('the %s hurts visitors by itself', (id) => {
    const w = quiet();
    w.buildings[id] = 1;
    w.kids.bean.rest = w.kids.be.rest = 9999;
    const e = pin(w, 'thug', 5.8, 6);
    for (let t = 0; t < 4; t += DT) w.step(DT, {});
    expect(e.hp).toBeLessThan(e.maxHp);
  });
});

describe('building paths', () => {
  it('ask for a direction once, at the second level', () => {
    const w = quiet();
    w.coins = 999;
    expect(w.upgrade('tower')).toBe(true);
    expect([w.needsPath('tower'), w.upgrade('tower')]).toEqual([true, false]);
    expect(w.upgrade('tower', 1)).toBe(true);
    expect([w.paths.tower, w.needsPath('tower'), w.upgrade('tower')]).toEqual([1, false, true]);
    expect(w.needsPath('house')).toBe(false);
  });

  it.each((Object.keys(PATHS) as PathId[]).flatMap((id) => [[id, 0], [id, 1]] as [PathId, 0 | 1][]))('%s, direction %i, does something of its own', (id, path) => {
    const run = (p?: 0 | 1) => {
      const w = quiet('easy', 4);
      w.kids.be.rest = 9999;
      w.buildings[id] = 2;
      if (p !== undefined) w.paths[id] = p;
      w.kids.bean.pos = { x: 1.2, y: 6.2 };
      w.kids.bean.hearts = 1;
      w.kids.bean.grace = 999;
      w.arsenal = {}; // no shooting by hand
      Object.assign(w.kids.bean, { cooldown: 999 });
      const foes = [[4.4, 3.4], [5.2, 4.0], [6.9, 5.9], [6.2, 2.4]].map(([x, y]) => pin(w, 'thug', x, y));
      let stuns = 0;
      let slows = 0;
      for (let t = 0; t < 12; t += DT) {
        for (const e of foes) { stuns += e.stun > 0 ? 1 : 0; slows += e.slow > 0 ? 1 : 0; }
        w.step(DT, { bean: IDLE });
      }
      return [foes.map((e) => e.hp.toFixed(1)).join(), stuns, slows, w.kids.bean.hearts, w.lampRadius].join('|');
    };
    expect(run(path)).not.toBe(run());
    expect(run(path)).not.toBe(run(path ? 0 : 1));
  });
});

describe('moving helpers', () => {
  it('works only for what is built, stays on the grass and keeps some room', () => {
    const w = quiet();
    expect(w.moveHelper('cannon', { x: 5, y: 6 })).toBe(false);
    expect(w.hasHelpers).toBe(false);
    w.buildings.cannon = w.buildings.tower = 1;
    expect(w.moveHelper('cannon', { x: 5, y: 6 })).toBe(true);
    expect(w.spots.cannon).toEqual({ x: 5, y: 6 });
    expect(w.moveHelper('tower', { x: 5.2, y: 6 })).toBe(false); // the cannon stands there
    w.moveHelper('tower', { x: 1, y: 1 }); // the house is there
    expect(w.spots.tower.x >= YARD.house.x || w.spots.tower.y >= YARD.house.y).toBe(true);
    w.moveHelper('tower', { x: 20, y: 3 });
    expect(w.spots.tower.x).toBeLessThan(YARD.size);
  });

  it('a moved sprinkler sprays where it stands now', () => {
    const w = quiet();
    w.buildings.sprinkler = 1;
    for (const k of [w.kids.bean, w.kids.be]) k.rest = 99;
    const e = Object.assign(w.addEnemy('zombie'), { hp: 100, maxHp: 100, stun: 99, pos: { x: 7, y: 1 } });
    for (let i = 0; i < 180; i++) w.step(DT, { bean: IDLE });
    expect(e.hp).toBe(100);
    w.moveHelper('sprinkler', { x: 6, y: 2 });
    for (let i = 0; i < 180; i++) w.step(DT, { bean: IDLE });
    expect(e.hp).toBeLessThan(100);
  });

  it('tower and cannon reach the gate and both fences from their first spots', () => {
    const w = quiet();
    w.buildings.tower = w.buildings.cannon = 1;
    for (const p of [{ x: YARD.gate.x, y: YARD.size + 0.65 }, { x: 6.8, y: YARD.size + 0.65 }, { x: YARD.size + 0.65, y: 1.8 }]) {
      for (const id of ['tower', 'cannon'] as const) expect(dist(w.spots[id], p)).toBeLessThan(w.reachOf(id));
    }
  });
});

describe('outfits', () => {
  it('give every kid five different helps', () => {
    for (const kid of ['bean', 'be']) expect(new Set([1, 2, 3, 4, 5].map((n) => OUTFITS[`${kid}-${n}`])).size).toBe(5);
  });

  it('change the rules a little', () => {
    const run = (bean: string) => quiet('easy', 1, { outfits: { bean } });
    const go: KidInput = { ...IDLE, move: { x: 1, y: 0 } };
    const far = (o: string) => { const w = run(o); w.step(0.5, { bean: go }); return w.kids.bean.pos.x; };
    expect(far('bean-2')).toBeGreaterThan(far('bean-1'));
    const wet = run('bean-3');
    wet.rings.push({ id: 1, pos: { ...wet.kids.bean.pos }, vel: { x: 0, y: 0 }, life: 1 });
    wet.step(DT, { bean: IDLE });
    expect(wet.kids.bean.slow).toBe(0);
    expect(new World('easy', 'be', seeded(1), { outfits: { be: 'be-5' } }).kids.be.maxHearts).toBe(MODES.easy.kidHearts + 1);
  });
});

describe('special moves', () => {
  const ready = (hero: 'bean' | 'be', apart: boolean) => {
    const w = new World('challenge', hero, seeded(2));
    Object.assign(w, { queue: [], bossTimer: 0 });
    w.kids[hero].pos = { x: 5, y: 6 };
    w.kids[hero === 'bean' ? 'be' : 'bean'].pos = apart ? { x: 0.6, y: 5.2 } : { x: 5.8, y: 6 };
    w.kids[hero].charge = 1;
    w.fence.hearts = 1;
    const foes = [pin(w, 'thug', 5, 7), pin(w, 'thug', 7, 5)];
    for (let t = 0; t < 1.6; t += DT) w.step(DT, { bean: { ...IDLE, special: hero === 'bean' }, be: { ...IDLE, special: hero === 'be' } });
    return { w, foes };
  };
  it('water balloons hurt, bubbles hold', () => {
    const bean = ready('bean', true);
    expect(bean.foes.every((e) => e.hp < e.maxHp)).toBe(true);
    expect(bean.foes.some((e) => e.bubble > 0)).toBe(false);
    const be = ready('be', true);
    expect(be.foes.every((e) => e.bubble > 0 && e.stun > 0)).toBe(true);
    expect([bean.w.fence.hearts, be.w.fence.hearts]).toEqual([1, 1]);
    expect(be.w.kids.be.charge).toBeLessThan(0.3);
  });
  it('together they do both and mend the fence', () => {
    const { w, foes } = ready('bean', false);
    expect(foes.every((e) => e.bubble > 0 && e.hp < e.maxHp)).toBe(true);
    expect(w.fence.hearts).toBe(1 + SPECIAL.teamMend);
  });
});

describe('Mom and Dad', () => {
  const run = (w: World, seconds: number) => { for (let i = 0; i < seconds * 60; i++) w.step(DT, { bean: IDLE, be: IDLE }); };
  /** A parent in a chosen outfit, with one sturdy visitor in the yard. */
  function helped(form: FormId, kind: VisitorKind = 'zombie', hp = 1000) {
    const w = quiet('challenge');
    const e = w.addEnemy(kind);
    Object.assign(e, { hp, maxHp: hp, pos: { x: 5.5, y: 6 }, entry: { x: 5.5, y: 7.4 }, state: 'approach' });
    w.love = 1;
    expect(w.call(FORMS[form].who)).toBe(true);
    w.guardian!.form = form;
    return { w, e };
  }

  it('come only when the meter is full and somebody is there', () => {
    const w = quiet();
    w.love = 1;
    expect(w.call('mom')).toBe(false);
    expect(w.love).toBe(1); // not wasted
    w.addEnemy('dog');
    w.love = 0.9;
    expect(w.call('mom')).toBe(false);
    w.love = 1;
    w.step(DT, { bean: { ...IDLE, call: 'mom' }, be: IDLE });
    expect(w.guardian?.who).toBe('mom');
    expect(w.love).toBe(0);
    expect(w.call('dad')).toBe(false); // one at a time
  });

  it('never wear the same outfit twice in a row, and wear all three', () => {
    for (const who of ['dad', 'mom'] as ParentId[]) {
      const w = quiet();
      w.addEnemy('dog');
      const worn: FormId[] = [];
      for (let i = 0; i < 40; i++) { w.guardian = null; w.love = 1; w.call(who); worn.push(w.guardian!.form); }
      expect(worn.every((f, i) => FORMS[f].who === who && f !== worn[i - 1])).toBe(true);
      expect(new Set(worn).size).toBe(3);
    }
  });

  it.each(FORM_IDS)('%s hurts visitors and bosses and leaves its mark', (form) => {
    for (const kind of ['zombie', 'trash'] as const) {
      const { w, e } = helped(form, kind);
      const seen = new Set<string>();
      for (let i = 0; i < 6 * 60; i++) { w.step(DT, { bean: IDLE, be: IDLE }); if (e.fx) seen.add(e.fx.kind); }
      expect([...seen]).toEqual([form]);
      expect(e.maxHp - e.hp).toBeGreaterThan(GUARDIAN.power[0] * 3);
    }
  });

  it('go home after a while, with a goodbye, and the meter starts again', () => {
    const { w } = helped('laser');
    run(w, GUARDIAN.enter + GUARDIAN.stay + 0.2);
    expect(w.guardian).toBeNull();
    expect(w.takeEvents().filter((e) => e.type === 'guardBye')).toHaveLength(1);
    expect(w.love).toBeLessThan(0.1);
  });

  it.each(FORM_IDS)('%s is a big help against a boss but does not win alone', (form) => {
    const w = quiet('easy');
    w.fence = { hearts: 99, max: 99 };
    const boss = w.addEnemy('trash');
    Object.assign(boss, { pos: { x: 5.5, y: 6 }, state: 'boss' });
    for (const k of [w.kids.bean, w.kids.be]) k.rest = 99; // only the parent works
    w.love = 1;
    w.call(FORMS[form].who);
    w.guardian!.form = form;
    run(w, GUARDIAN.enter + GUARDIAN.stay + 1);
    const share = 1 - boss.hp / boss.maxHp;
    expect(share).toBeGreaterThan(0.2);
    expect(share).toBeLessThan(0.6);
  });

  it.each(FORM_IDS.flatMap((f) => [1, 2, 3, 4].map((seed) => [f, seed] as const)))('%s keeps moving, runs out over the fence and visits everybody (%i)', (form, seed) => {
    const w = quiet('challenge', seed);
    const spots = [{ x: 1.5 + seed * 0.8, y: 8.6 }, { x: 4.5 + seed * 0.4, y: 6.6 - seed * 0.5 }, { x: 8.7, y: 1.5 + seed }];
    const foes = spots.map(() => Object.assign(w.addEnemy('zombie'), { hp: 1000, maxHp: 1000 }));
    w.love = 1;
    w.call(FORMS[form].who);
    Object.assign(w.guardian!, { form });
    let walked = 0;
    let still = 0;
    let longest = 0;
    let outside = false;
    for (let i = 0; i < 7 * 60; i++) {
      foes.forEach((e, k) => { e.pos = { ...spots[k] }; });
      const before = { ...w.guardian!.pos };
      w.step(DT, { bean: IDLE, be: IDLE });
      if (!w.guardian) break;
      const { pos } = w.guardian;
      walked += dist(before, pos);
      still = w.guardian.enter > 0 || dist(before, pos) > 1e-3 ? 0 : still + DT;
      longest = Math.max(longest, still);
      outside ||= pos.x > YARD.size || pos.y > YARD.size;
      expect(pos.x < YARD.house.x - 0.01 && pos.y < YARD.house.y - 0.01).toBe(false); // never inside the house
    }
    expect(foes.every((e) => e.hp < 1000)).toBe(true);
    expect(longest).toBeLessThan(1);
    expect(walked).toBeGreaterThan(7);
    expect(outside).toBe(true);
  });

  it('can be called about once in every wave', () => {
    const w = new World('easy', 'bean', seeded(5));
    w.fence = { hearts: 999, max: 999 };
    let calls = 0;
    for (let i = 0; i < 60 * 1500 && w.phase !== 'won'; i++) {
      w.step(DT, { bean: { ...IDLE, call: 'dad' } });
      calls += w.takeEvents().filter((e) => e.type === 'guardian').length;
      if (w.phase === 'cleared') w.nextWave();
    }
    expect(calls).toBeGreaterThanOrEqual(3);
    expect(calls).toBeLessThanOrEqual(12);
  });
});

describe('stars and bonus rounds', () => {
  const finish = (slips: number, usedSpecial = false) => {
    const w = quiet();
    Object.assign(w, { slips, usedSpecial });
    for (let t = 0; t < 30 && w.phase !== 'cleared'; t += DT) w.step(DT, { bean: IDLE });
    return w;
  };
  it('come for finishing, for a strong fence and for the special move', () => {
    expect([finish(0, true), finish(1), finish(2, true), finish(2)].map((w) => w.stars[0])).toEqual([3, 2, 2, 1]);
  });
  it.each(Object.entries(BONUS.after))('after wave index %s comes a round of %s', (wave, kind) => {
    const w = quiet();
    Object.assign(w, { wave: Number(wave) });
    let time = 0;
    let seen: string | undefined;
    for (let t = 0; t < 40 && w.phase !== 'cleared'; t += DT) {
      if (w.phase === 'bonus') { time += DT; seen = w.bonus?.kind; }
      w.step(DT, { bean: casual(w) });
    }
    expect([w.phase, seen]).toEqual(['cleared', kind]);
    expect(time).toBeCloseTo(BONUS.time, 0);
    expect(w.coins).toBeGreaterThan(5);
    expect([w.enemies.length, w.pickups.length]).toEqual([0, 0]);
  });
});

describe('balance', () => {
  const seeds = Array.from({ length: 8 }, (_, i) => i + 10);

  it('Easy: a so-so player wins and finds every weapon', () => {
    const runs = seeds.map((s) => playAll('easy', s, casual));
    report('easy', runs);
    for (const r of runs) {
      expect(r.w.phase).toBe('won');
      expect(r.timeouts.reduce((a, b) => a + b)).toBeLessThanOrEqual(1);
      expect(r.met.size).toBe(castOf('garden').length + 1); // and the balloons
      expect(Object.keys(r.w.arsenal)).toHaveLength(WEAPON_IDS.length);
    }
  });

  it('Easy: a child who never moves or shops still gets past the first wave', () => {
    const runs = seeds.map((s) => playAll('easy', s, () => IDLE, false));
    report('easy idle', runs);
    for (const r of runs) expect([r.w.phase, r.timeouts[0]]).toEqual(['won', 0]);
  });

  it.each(PLACE_IDS)('%s can be won in both modes, and wave 1 is kind', (place) => {
    const easy = seeds.slice(0, 4).map((s) => playAll('easy', s, casual, true, place));
    const hard = seeds.slice(0, 4).map((s) => playAll('challenge', s, handAimed(s), true, place));
    report(place + ' easy', easy);
    report(place + ' challenge', hard);
    for (const r of [...easy, ...hard]) expect([r.w.phase, r.timeouts[0]]).toEqual(['won', 0]);
    for (const r of easy) expect(r.timeouts.reduce((a, b) => a + b)).toBeLessThanOrEqual(1);
    for (const r of hard) expect(r.timeouts.reduce((a, b) => a + b)).toBeLessThanOrEqual(4);
  });

  it('Challenge: hard but fair, and nobody is stuck in wave 1', () => {
    const hand = seeds.map((s) => playAll('challenge', s, handAimed(s)));
    report('challenge', hand);
    for (const r of hand) {
      expect(r.w.phase).toBe('won');
      expect(r.timeouts[0]).toBe(0);
      expect(r.timeouts.reduce((a, b) => a + b)).toBeLessThanOrEqual(4);
    }
    const lazy = seeds.map((s) => playAll('challenge', s, () => HOLD_FIRE)); // stands still, holds the fire key
    report('challenge standing still', lazy);
    for (const r of lazy) expect([r.w.phase, r.timeouts[0] <= 1]).toEqual(['won', true]);
  });
});
