// Author: Vu Le Minh
import { describe, expect, it } from 'vitest';
import { ENEMIES, ITEM, JUMPER, SPECIAL, THROWER, TRICKS, WEAPONS, YARD, type EnemyKind, type VisitorKind, type WeaponId } from '../src/config/tuning';
import { dist, keepInYard } from '../src/logic/geometry';
import type { Enemy, KidInput } from '../src/logic/types';
import type { World } from '../src/logic/world';
import { DT, HOLD_FIRE, IDLE, KINDS, pin, quiet } from './helpers';

const kinds = (group: string) => KINDS.filter((k) => ENEMIES[k].group === group);
const steps = (w: World, seconds: number, bean: KidInput = IDLE, each: () => void = () => {}) => {
  for (let t = 0; t < seconds; t += DT) { w.step(DT, { bean, be: IDLE }); each(); }
};
/** One hit of this weapon by Bean, with Be far away. */
function strike(w: World, weapon: WeaponId, e: Enemy) {
  w.arsenal[weapon] = 0;
  w.choose(weapon);
  w.kids.bean.cooldown = 0;
  const { hp } = e;
  for (let t = 0; t < 1.5 && e.hp === hp; t += DT) w.step(DT, { bean: HOLD_FIRE, be: IDLE });
  return hp - e.hp;
}

describe('jumpers', () => {
  it.each(kinds('jumper'))('%s crouches first, and hurts only a kid who stays', (kind) => {
    for (const walk of [0, 1]) {
      const w = quiet(3);
      w.kids.be.rest = 9999;
      const e = w.addEnemy(kind);
      e.hp = 1e9;
      const seen: Record<string, number> = {};
      let k = 0; // to which side
      let pounces = 0;
      let bumps = 0;
      for (let t = 0; t < 12; t += DT) {
        const kid = w.kids.bean;
        if (!walk) kid.hearts = kid.maxHearts;
        // Sideways, towards the middle of the grass, as soon as it crouches.
        const d = e.aim ? { x: e.aim.x - e.pos.x, y: e.aim.y - e.pos.y } : null;
        const n = d ? Math.hypot(d.x, d.y) || 1 : 1;
        if (!d) k = 0;
        else k ||= (kid.pos.x - 5.5) * -d.y + (kid.pos.y - 6) * d.x > 0 ? -1 : 1;
        w.step(DT, { bean: walk && d ? { ...IDLE, move: { x: (-d.y / n) * k, y: (d.x / n) * k } } : IDLE, be: IDLE });
        seen[e.state] = (seen[e.state] ?? 0) + DT;
        for (const ev of w.takeEvents()) { if (ev.type === 'pounce') pounces++; if (ev.type === 'bump') bumps++; }
      }
      expect(pounces).toBeGreaterThan(1);
      expect(seen.crouch / pounces).toBeGreaterThan(JUMPER.crouch - 0.05);
      expect(bumps > 0).toBe(!walk);
      expect(w.fence.hearts).toBe(w.fence.max);
    }
  });

  it('find their way round the house and wait at the porch while both kids rest', () => {
    const w = quiet(2);
    w.kids.be.rest = 9999;
    w.kids.bean.pos = { x: 0.6, y: 6.8 };
    const e = w.addEnemy('cat');
    Object.assign(e, { hp: 1e9, state: 'hunt', pos: { x: 6.8, y: 0.6 } });
    steps(w, 6);
    expect(w.kids.bean.hearts).toBeLessThan(w.kids.bean.maxHearts);
    w.kids.bean.rest = 9999;
    steps(w, 6);
    expect(dist(e.pos, YARD.porch)).toBeLessThan(0.5);
  });

  it('are run into without harm between two pounces', () => {
    const w = quiet();
    w.kids.be.rest = 9999;
    const e = w.addEnemy('cat');
    Object.assign(e, { hp: 1e9, state: 'hunt', timer: 99, pos: { ...w.kids.bean.pos } });
    steps(w, 2);
    expect(w.kids.bean.hearts).toBe(w.kids.bean.maxHearts);
  });

  it('forget the pounce when they get dizzy', () => {
    const w = quiet();
    const e = w.addEnemy('cat');
    Object.assign(e, { hp: 1e9, state: 'crouch', timer: 0.3, pos: { x: 5, y: 6 }, aim: { x: 6, y: 6 }, stun: 0.5 });
    w.step(DT, { bean: IDLE, be: IDLE });
    expect([e.state, e.aim]).toEqual(['hunt', null]);
  });

  it('do not catch the companion', () => {
    const w = quiet(4);
    w.kids.bean.rest = 9999;
    w.addEnemy('cat').hp = 1e9;
    let bumps = 0;
    for (let t = 0; t < 30; t += DT) { w.step(DT, { bean: IDLE }); bumps += w.takeEvents().filter((e) => e.type === 'bump').length; }
    expect(bumps).toBeLessThanOrEqual(2);
  });
});

describe('throwers', () => {
  it.each(kinds('thrower'))('%s stands where the blaster reaches it and the bat does not', (kind) => {
    for (let seed = 0; seed < 6; seed++) {
      const w = quiet(seed);
      const e = w.addEnemy(kind);
      e.hp = 1e9;
      w.kids.bean.rest = w.kids.be.rest = 9999;
      steps(w, 12);
      expect(e.state).toBe('throw');
      const gap = dist(keepInYard(e.pos), e.pos);
      expect(gap).toBeLessThan(WEAPONS.blaster.range);
      for (const id of ['bat', 'radish'] as const) expect(gap).toBeGreaterThan(WEAPONS[id].range + 0.2);
      expect(w.fence.hearts).toBe(w.fence.max);
    }
  });

  it('throw at a mark, and a tomato keeps them quiet for a while', () => {
    const w = quiet();
    w.kids.be.rest = 9999;
    const e = w.addEnemy('imp');
    e.hp = 1e9;
    let throws: number[] = [];
    let clock = 0;
    const seen = new Set<number>();
    const run = (s: number) => steps(w, s, IDLE, () => {
      clock += DT;
      w.kids.bean.hearts = 4;
      for (const z of w.zones) if (!seen.has(z.id)) { seen.add(z.id); throws.push(clock); }
    });
    run(20);
    expect(throws.length).toBeGreaterThan(2);
    expect(throws[1] - throws[0]).toBeCloseTo(THROWER.every, 1);
    expect(w.takeEvents().some((ev) => ev.type === 'bump')).toBe(true); // Bean stood still
    throws = [];
    e.timer = 0.1;
    const hit = clock;
    w.shots.push({ id: 999, look: 'tomato', from: { x: 5, y: 6 }, pos: { ...e.pos }, vel: { x: 0, y: 0 }, life: 1, damage: 1, push: 0, hitRadius: 1, splash: 0, stun: 0, slow: 0, bounce: 0, hit: [] });
    run(5);
    expect(throws[0] - hit).toBeGreaterThanOrEqual(TRICKS.hush - 0.05);
  });
});

describe('swarms', () => {
  it.each(kinds('swarm'))('%s comes in threes that count as one', (kind) => {
    const w = quiet();
    Object.assign(w, { queue: [kind, 'dog'] as EnemyKind[], spawnTimer: 0 });
    expect(w.remaining).toBe(4);
    w.step(DT, { bean: IDLE, be: IDLE });
    expect(w.enemies.map((e) => e.kind)).toEqual([kind, kind, kind]);
    expect(w.remaining).toBe(4);
    const [a, b, c] = w.enemies;
    expect(new Set([a, b, c].map((e) => `${e.entry.x.toFixed(2)},${e.entry.y.toFixed(2)}`)).size).toBe(3);
    w.kids.bean.charge = 0;
    for (const e of w.enemies) { e.hp = 0.01; w.shots.push({ id: 900 + e.id, look: 'blaster', from: { ...e.pos }, pos: { ...e.pos }, vel: { x: 0, y: 0 }, life: 1, damage: 1, push: 0, hitRadius: 0.1, splash: 0, stun: 0, slow: 0, bounce: 0, hit: [] }); }
    w.step(DT, { bean: IDLE, be: IDLE });
    expect(w.enemies).toHaveLength(0);
    expect(w.kids.bean.charge).toBeCloseTo(SPECIAL.perPop + DT / SPECIAL.fillTime, 3);
  });

  it('three swarms bring one weapon', () => {
    const w = quiet();
    for (let i = 0; i < ITEM.weaponAtPop * 3; i++) {
      const e = pin(w, 'zombie', 5.5, 6);
      e.hp = 0.01;
      w.kids.bean.pos = { x: 1, y: 6.8 };
      w.shots.push({ id: 900 + i, look: 'blaster', from: { ...e.pos }, pos: { ...e.pos }, vel: { x: 0, y: 0 }, life: 1, damage: 1, push: 0, hitRadius: 0.1, splash: 0, stun: 0, slow: 0, bounce: 0, hit: [] });
      w.kids.be.rest = 9999;
      w.step(DT, { bean: IDLE });
      expect(w.pickups.filter((p) => p.kind === 'weapon')).toHaveLength(i === ITEM.weaponAtPop * 3 - 1 ? 1 : 0);
    }
  });
});

describe('what weapons do besides damage', () => {
  const facing = (kind: VisitorKind, x = 6, y = 6) => {
    const w = quiet();
    w.kids.be.rest = 9999;
    w.kids.bean.pos = { x: 5, y: 6 };
    const e = pin(w, kind, x, y);
    e.hp = 100;
    return { w, e };
  };

  it('the bat sends a thief over the fence and its coins stay here', () => {
    const { w, e } = facing('thief');
    e.loot = 5;
    expect(strike(w, 'bat', e)).toBeCloseTo(WEAPONS.bat.damage * 1.5);
    expect([e.state, e.loot, w.pickups.filter((p) => p.kind === 'coin').length]).toEqual(['flung', 0, 5]);
    steps(w, TRICKS.fling.time + 0.05);
    expect(Math.max(e.pos.x, e.pos.y)).toBeCloseTo(YARD.size + TRICKS.fling.out, 1);
    expect(e.stun).toBeGreaterThan(0.5);
    steps(w, 4);
    expect(Math.max(e.pos.x, e.pos.y)).toBeLessThan(YARD.size); // back again
  });

  it('the bat does not fling anybody else, and the blaster nobody', () => {
    for (const [kind, id] of [['alien', 'bat'], ['zombie', 'bat'], ['thief', 'blaster']] as const) {
      const { w, e } = facing(kind);
      strike(w, id, e);
      expect(e.state).not.toBe('flung');
    }
  });

  it('a bubble holds a jumper or a thief, but not without a pause', () => {
    for (const kind of ['cat', 'thief'] as const) {
      const { w, e } = facing(kind, 7, 6);
      w.arsenal.bubble = 0;
      w.choose('bubble');
      let held = 0;
      let longest = 0;
      let total = 0;
      steps(w, 12, HOLD_FIRE, () => { e.hp = 100; held = e.bubble > 0 ? held + DT : 0; total += e.bubble > 0 ? DT : 0; longest = Math.max(longest, held); w.kids.bean.hearts = 4; });
      expect(longest).toBeGreaterThan(1.3);
      expect(longest).toBeLessThan(TRICKS.bubble.hold + 0.1);
      expect(total).toBeLessThan(6);
      expect(e.slow).toBe(0);
    }
  });

  it('a bubble makes everybody else slow', () => {
    const { w, e } = facing('thug', 7, 6);
    strike(w, 'bubble', e);
    expect([e.slow > 0, e.bubble]).toEqual([true, 0]);
  });

  it('an arrow counts from where it started', () => {
    const near = facing('alien', 6, 6);
    const far = facing('alien', 7, 4);
    far.w.kids.bean.pos = { x: 4, y: 6.5 };
    expect(strike(near.w, 'bow', near.e)).toBeCloseTo(WEAPONS.bow.damage * 0.2);
    expect(strike(far.w, 'bow', far.e)).toBeCloseTo(WEAPONS.bow.damage * 1.5);
  });

  it('a giant hardly moves', () => {
    const slide = (kind: VisitorKind) => {
      const { w, e } = facing(kind, 5.8, 6);
      strike(w, 'radish', e);
      return Math.hypot(e.push.x, e.push.y);
    };
    expect(slide('thug') / slide('dog')).toBeCloseTo(0.2, 1);
  });
});
