// Author: Vu Le Minh
import { describe, expect, it } from 'vitest';
import { COST, ENEMY, KID, MODES, YARD, type Difficulty } from '../src/config/tuning';
import { keepInYard, nearest, towards } from '../src/logic/geometry';
import type { KidInput } from '../src/logic/types';
import { World } from '../src/logic/world';

const DT = 1 / 60;
const IDLE: KidInput = { move: { x: 0, y: 0 }, fire: false, aim: null };

function seeded(seed: number) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** A so-so player: picks up treats, otherwise waits by the gate or chases cats. */
function casual(w: World): KidInput {
  const me = w.kids[w.hero];
  const treat = nearest(me.pos, w.pickups);
  const cat = nearest(me.pos, w.enemies.filter((e) => e.kind === 'cat'));
  const goal = treat?.pos ?? (cat && w.gate.hearts > 2 ? keepInYard(cat.pos) : { x: 4, y: 8.6 });
  const far = Math.hypot(goal.x - me.pos.x, goal.y - me.pos.y) > (treat ? 0.2 : 2);
  return { move: far ? towards(me.pos, goal) : { x: 0, y: 0 }, fire: true, aim: null };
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

function run(w: World, player: (w: World) => KidInput | undefined, limit = 600) {
  let t = 0;
  for (; w.phase === 'playing' && t < limit; t += DT) {
    const input = player(w);
    w.step(DT, input ? { [w.hero]: input } : {});
  }
  return t;
}

function playAll(difficulty: Difficulty, seed: number, player: (w: World) => KidInput) {
  const w = new World(difficulty, 'bean', seeded(seed));
  let time = 0;
  let timeouts = 0;
  while (w.phase !== 'won' && timeouts < 5 && time < 1200) {
    time += run(w, player);
    if (w.phase === 'timeout') { timeouts++; w.retryWave(); }
    if (w.phase === 'cleared') {
      w.upgrade('blaster');
      w.upgrade('sprinkler');
      w.nextWave();
    }
  }
  return { w, time, timeouts };
}

describe('yard', () => {
  it('keeps points inside the fence and out of the house', () => {
    expect(keepInYard({ x: 50, y: -3 })).toEqual({ x: YARD.size - YARD.margin, y: YARD.margin });
    const p = keepInYard({ x: 2, y: 3 });
    expect(p.x >= YARD.house.x || p.y >= YARD.house.y).toBe(true);
  });
});

describe('water blaster', () => {
  it.each(['easy', 'challenge'] as const)('needs the planned number of hits (%s)', (d) => {
    for (const kind of ['dog', 'cat'] as const) {
      const w = new World(d, 'bean', seeded(1));
      (w as unknown as { queue: string[] }).queue = []; // only the enemy under test
      const e = w.addEnemy(kind);
      e.state = 'steal'; // hold it still, in range
      e.timer = 9999;
      e.pos = { x: 6, y: 8 };
      let hits = 0;
      for (let i = 0; i < 1200 && e.hp > 0; i++) {
        w.shots = w.shots.slice(0, 1);
        w.step(DT, { bean: { ...IDLE, fire: true }, be: { ...IDLE, fire: true } });
        hits += w.takeEvents().filter((ev) => ev.type === 'hit' && ev.enemy === e.id).length;
      }
      expect(hits).toBe(MODES[d].hits[kind]);
    }
  });

  it('shoots by itself in Easy but not in Challenge', () => {
    for (const d of ['easy', 'challenge'] as const) {
      const w = new World(d, 'bean', seeded(2));
      const dog = w.addEnemy('dog');
      dog.pos = { x: 4, y: 10.6 };
      w.step(DT, { bean: IDLE, be: IDLE });
      expect(w.shots.length > 0).toBe(d === 'easy');
    }
  });
});

describe('dogs and the gate', () => {
  it('knock hearts off the gate until Time Out, then retry keeps the coins', () => {
    const w = new World('challenge', 'bean', seeded(3));
    w.coins = 7;
    run(w, () => IDLE); // player idles; the companion alone cannot hold seven dogs
    if (w.phase !== 'timeout') { w.gate.hearts = 0; w.phase = 'playing'; w.step(DT, {}); }
    expect(w.phase).toBe('timeout');
    const coins = w.coins;
    w.retryWave();
    expect([w.phase, w.wave, w.coins, w.gate.hearts]).toEqual(['playing', 0, coins, w.gate.max]);
  });
});

describe('cats', () => {
  it('steal from the piggy bank and give it back when popped', () => {
    const w = new World('easy', 'bean', seeded(4));
    w.coins = 5;
    const cat = w.addEnemy('cat');
    cat.pos = { ...YARD.porch };
    cat.state = 'steal';
    cat.timer = 0.01;
    w.kids.bean.rest = w.kids.be.rest = 99;
    w.step(DT * 2, {});
    expect([w.coins, cat.loot, cat.state]).toEqual([2, ENEMY.stealAmount, 'flee']);
    cat.hp = 0.5;
    w.shots.push({ id: 999, pos: { ...cat.pos }, vel: { x: 0, y: 0 }, life: 1, damage: 1 });
    w.step(DT, {});
    expect(w.pickups.filter((p) => p.kind === 'coin')).toHaveLength(ENEMY.cat.coins + ENEMY.stealAmount);
  });

  it('go home if nobody stops them', () => {
    const w = new World('easy', 'bean', seeded(5));
    const cat = w.addEnemy('cat');
    w.kids.bean.rest = w.kids.be.rest = 9999;
    for (let i = 0; i < 60 * 60 && w.enemies.includes(cat); i++) w.step(DT, {});
    expect(w.enemies).not.toContain(cat);
  });
});

describe('kids', () => {
  it('sit down to rest at zero hearts and get up with full hearts', () => {
    const w = new World('easy', 'be', seeded(6));
    const cat = w.addEnemy('cat');
    cat.hp = 9999;
    cat.state = 'steal';
    cat.timer = 9999;
    cat.pos = { x: 8, y: 8 };
    w.kids.be.pos = { x: 8, y: 8 };
    w.kids.be.hearts = 1;
    w.kids.bean.milkCooldown = 99; // no rescue milk from the companion
    w.step(DT, { be: IDLE });
    expect(w.kids.be.rest).toBeGreaterThan(0);
    for (let t = 0; t < KID.restTime + 0.1; t += DT) w.step(DT, { be: IDLE });
    expect([w.kids.be.rest, w.kids.be.hearts]).toEqual([0, MODES.easy.kidHearts]);
  });

  it('can both be controlled by people', () => {
    const w = new World('easy', 'bean', seeded(7));
    const a = { ...w.kids.bean.pos };
    const b = { ...w.kids.be.pos };
    w.step(0.1, { bean: { ...IDLE, move: { x: 1, y: 0 } }, be: { ...IDLE, move: { x: -1, y: 0 } } });
    expect(w.kids.bean.pos.x).toBeGreaterThan(a.x);
    expect(w.kids.be.pos.x).toBeLessThan(b.x);
  });
});

describe('companion', () => {
  it('stays near the player without standing on top of them', () => {
    const w = new World('easy', 'bean', seeded(8));
    w.kids.be.pos = { ...w.kids.bean.pos };
    for (let t = 0; t < 1.2; t += DT) w.step(DT, { bean: IDLE });
    const gap = Math.hypot(w.kids.be.pos.x - w.kids.bean.pos.x, w.kids.be.pos.y - w.kids.bean.pos.y);
    expect(gap).toBeGreaterThan(1);
    expect(gap).toBeLessThan(2.2);
  });
});

describe('upgrades', () => {
  it('Easy gives one free pick per break', () => {
    const w = new World('easy', 'bean');
    w.phase = 'cleared';
    expect(w.upgrade('blaster')).toBe(true);
    expect(w.upgrade('sprinkler')).toBe(false);
    expect(w.coins).toBe(0);
  });

  it('Challenge charges coins and refuses when short', () => {
    const w = new World('challenge', 'bean');
    w.phase = 'cleared';
    expect(w.upgrade('blaster')).toBe(false);
    w.coins = COST.blaster[0] + 1;
    expect(w.upgrade('blaster')).toBe(true);
    expect([w.coins, w.levels.blaster]).toEqual([1, 1]);
  });

  it('stops at the top level', () => {
    const w = new World('challenge', 'bean');
    w.phase = 'cleared';
    w.coins = 999;
    while (w.upgrade('sprinkler'));
    expect(w.levels.sprinkler).toBe(COST.sprinkler.length);
  });
});

describe('balance', () => {
  const seeds = Array.from({ length: 12 }, (_, i) => i + 10);

  it('Easy is won without a Time Out by a so-so player', () => {
    const runs = seeds.map((s) => playAll('easy', s, casual));
    console.log('easy     ', runs.map((r) => `${Math.round(r.time)}s/${r.timeouts}/g${r.w.gate.hearts}/c${r.w.coins}`).join(' '));
    for (const r of runs) expect([r.w.phase, r.timeouts]).toEqual(['won', 0]);
  });

  it('Easy is won even by a child who only stands still', () => {
    for (const s of seeds) expect(playAll('easy', s, () => IDLE).w.phase).toBe('won');
  });

  it('Challenge can be won, and needs the player to do something', () => {
    const runs = seeds.map((s) => playAll('challenge', s, handAimed(s)));
    console.log('challenge', runs.map((r) => `${Math.round(r.time)}s/${r.timeouts}/g${r.w.gate.hearts}/c${r.w.coins}`).join(' '));
    for (const r of runs) expect(r.w.phase).toBe('won');
    const idle = seeds.map((s) => playAll('challenge', s, () => IDLE));
    console.log('idle     ', idle.map((r) => `${r.w.phase}/${r.timeouts}`).join(' '));
    expect(idle.some((r) => r.timeouts > 0)).toBe(true);
  });
});
