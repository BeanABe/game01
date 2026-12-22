// Author: Vu Le Minh
import { describe, expect, it } from 'vitest';
import {
  BOSS, BOSSES, BOSS_ORDER, COST, ENEMIES, HOUSE_HEARTS, ITEM, KID, MODES, WAVES, WEAPONS, WEAPON_IDS, YARD,
  type BossKind, type Difficulty, type EnemyKind, type UpgradeId, type VisitorKind, type WeaponId,
} from '../src/config/tuning';
import { dist, keepInYard, nearest, towards } from '../src/logic/geometry';
import type { Enemy, KidInput } from '../src/logic/types';
import { World } from '../src/logic/world';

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
function quiet(d: Difficulty = 'easy', seed = 1) {
  const w = new World(d, 'bean', seeded(seed));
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
  return { move: dist(goal, me.pos) > stop ? towards(me.pos, goal) : { x: 0, y: 0 }, fire: true, aim: null };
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

function playAll(difficulty: Difficulty, seed: number, player: (w: World) => KidInput, shops = true) {
  const w = new World(difficulty, 'bean', seeded(seed));
  let time = 0;
  const timeouts = WAVES.map(() => 0);
  const met = new Set<VisitorKind>();
  const used = new Set<WeaponId>();
  const fights: number[] = WAVES.map(() => 0);
  while (w.phase !== 'won' && time < 1800) {
    if (w.phase === 'timeout') { timeouts[w.wave]++; w.retryWave(); }
    if (w.phase === 'cleared') {
      if (shops) for (const id of WISHES) w.upgrade(id);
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
  console.log(name, runs.map((r) => `${Math.round(r.time)}s to${r.timeouts.join('')} f${r.w.fence.hearts}/${r.w.fence.max} w${Object.keys(r.w.arsenal).length} b${Object.values(r.w.buildings).join('')} c${r.w.coins} boss${r.fights.map(Math.round)} npc${r.used.size}`).join(' | '));

describe('yard', () => {
  it('keeps points inside the fence and out of the house', () => {
    expect(keepInYard({ x: 50, y: -3 })).toEqual({ x: YARD.size - YARD.margin, y: YARD.margin });
    const p = keepInYard({ x: 2, y: 3 });
    expect(p.x >= YARD.house.x || p.y >= YARD.house.y).toBe(true);
  });
});

describe('visitors', () => {
  it('come in at least three kinds in every wave, and all seven kinds appear', () => {
    for (const wave of WAVES) {
      expect(new Set(wave).size).toBeGreaterThanOrEqual(3);
      for (let i = 1; i < wave.length; i++) expect(wave[i]).not.toBe(wave[i - 1]);
    }
    expect(new Set(WAVES.flat()).size).toBe(KINDS.length);
  });

  it.each(KINDS)('%s does its own thing and never breaks the wave', (kind) => {
    const w = quiet('challenge', 5); // nobody shoots by themselves
    w.coins = 20;
    w.fence.hearts = w.fence.max = 1000;
    w.kids.bean.rest = w.kids.be.rest = kind === 'alien' ? 0 : 9999;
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
    expect(BOSS_ORDER).toHaveLength(WAVES.length);
    const w = quiet();
    Object.assign(w, { bossTimer: BOSS.enterDelay, wave: 2 });
    const dog = pin(w, 'dog', 6, 7);
    dog.hp = 1e9;
    for (let t = 0; t < 5; t += DT) w.step(DT, { bean: IDLE });
    expect(w.boss).toBeNull();
    dog.hp = 0.1;
    for (let t = 0; t < 6; t += DT) w.step(DT, { bean: IDLE });
    expect(w.boss?.kind).toBe(BOSS_ORDER[2]);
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

  it('slime splits into little ones twice', () => {
    const w = quiet('easy');
    const e = w.addEnemy('slime');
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
    while (w.upgrade(id)) n++;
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

describe('balance', () => {
  const seeds = Array.from({ length: 8 }, (_, i) => i + 10);

  it('Easy: a so-so player wins and finds every weapon', () => {
    const runs = seeds.map((s) => playAll('easy', s, casual));
    report('easy', runs);
    for (const r of runs) {
      expect(r.w.phase).toBe('won');
      expect(r.timeouts.reduce((a, b) => a + b)).toBeLessThanOrEqual(1);
      expect(r.met.size).toBe(KINDS.length + BOSS_ORDER.length + 1); // and the little jellies
      expect(Object.keys(r.w.arsenal)).toHaveLength(WEAPON_IDS.length);
    }
  });

  it('Easy: a child who never moves or shops still gets past the first wave', () => {
    const runs = seeds.map((s) => playAll('easy', s, () => IDLE, false));
    report('easy idle', runs);
    for (const r of runs) expect([r.w.phase, r.timeouts[0]]).toEqual(['won', 0]);
  });

  it('Challenge: hard but fair, and nobody is stuck in wave 1', () => {
    const hand = seeds.map((s) => playAll('challenge', s, handAimed(s)));
    report('challenge', hand);
    for (const r of hand) {
      expect(r.w.phase).toBe('won');
      expect(r.timeouts[0]).toBe(0);
      expect(r.timeouts.reduce((a, b) => a + b)).toBeLessThanOrEqual(4);
    }
    const lazy = seeds.map((s) => playAll('challenge', s, () => HOLD_FIRE)); // stands still, holds Space
    report('challenge standing still', lazy);
    for (const r of lazy) expect(r.timeouts[0]).toBeLessThanOrEqual(1);
  });
});
