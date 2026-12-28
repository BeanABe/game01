// Author: Vu Le Minh
import { describe, expect, it } from 'vitest';
import { BOSS_KINDS, ENEMIES, GROUPS, GROUP_IDS, PLACES, PLACE_IDS, WEAPON_IDS, YARD, type EnemyKind, type Group, type WeaponId } from '../src/config/tuning';
import { fitOf, hintFor, isInside, TIPS, tipFor } from '../src/logic/fit';
import { KINDS } from './helpers';

const IN = { x: 5.5, y: 6 };
const OUT = { x: 5.5, y: YARD.size + 0.65 };
const kindOf = (g: Group) => KINDS.find((k) => ENEMIES[k].group === g)!;

// giant, jumper, rammer, thief, flyer, thrower, swarm: inside, then outside
const TABLE: Record<WeaponId, [number[], number[]]> = {
  blaster: [[1, 1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1, 1]],
  tomato: [[1, 0.5, 1, 1, 1, 1.5, 1.5], [1, 0.5, 1, 1, 1, 1.5, 1.5]],
  bat: [[0.5, 1.5, 1.5, 1.5, 0.5, 1.5, 1.5], [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5]],
  marble: [[0.5, 1.5, 1, 1, 1, 1, 1.5], [0.5, 1.5, 1, 1, 1, 1, 1.5]],
  bow: [[1, 1, 1, 1, 1.5, 1.5, 1], [1, 1, 1, 1, 1.5, 1.5, 1]],
  bubble: [[1, 1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1, 1]],
  radish: [[1.5, 1, 1.5, 1.5, 0.5, 1.5, 1.5], [1.5, 1, 0.5, 0.5, 0.5, 0.5, 0.5]],
};

describe('how well a weapon fits', () => {
  it.each(WEAPON_IDS)('%s against every group, inside and outside', (id) => {
    const row = (pos: typeof IN) => GROUP_IDS.map((g) => fitOf(id, { kind: kindOf(g), pos }, 3));
    expect([row(IN), row(OUT)]).toEqual(TABLE[id]);
  });

  it('the bow is nearly useless close by, even against a boss', () => {
    for (const kind of ['alien', 'dog', 'trash'] as const) {
      expect(fitOf('bow', { kind, pos: IN }, 1.49)).toBe(0.2);
      expect(fitOf('bow', { kind, pos: IN }, 1.5)).toBeGreaterThanOrEqual(1);
    }
  });

  it('every weapon counts once against bosses and balloons', () => {
    for (const id of WEAPON_IDS) for (const kind of [...BOSS_KINDS, 'balloon'] as const) for (const pos of [IN, OUT]) expect(fitOf(id, { kind, pos }, 3)).toBe(1);
  });

  it('the fence itself still belongs to the yard', () => {
    expect([isInside({ x: YARD.size, y: YARD.size }), isInside({ x: YARD.size + 0.01, y: 3 }), isInside({ x: 3, y: YARD.size + 0.01 })]).toEqual([true, false, false]);
  });
});

describe('hints', () => {
  it('always name a found weapon: one that fits, or the blaster when the one in hand does little', () => {
    for (let bag = 1; bag < 2 ** WEAPON_IDS.length; bag += 2) { // the blaster is always there
      const owned = WEAPON_IDS.filter((_, i) => bag & (1 << i));
      for (const g of GROUP_IDS) for (const pos of [IN, OUT]) for (const gap of [0.5, 4]) for (const inHand of owned) {
        const e = { kind: kindOf(g), pos };
        const hint = hintFor(e, gap, inHand, owned);
        if (!hint) continue;
        expect(owned).toContain(hint);
        expect(hint).not.toBe(inHand);
        expect(fitOf(hint, e, gap)).toBe(hint === 'blaster' ? 1 : 1.5);
      }
    }
  });

  it('follow the table', () => {
    const hint = (g: Group, pos = OUT, gap = 4) => hintFor({ kind: kindOf(g), pos }, gap, 'blaster', WEAPON_IDS);
    expect(GROUP_IDS.map((g) => hint(g))).toEqual(['radish', 'marble', null, null, 'bow', 'bow', 'tomato']);
    expect([hint('jumper', IN), hint('thief', IN), hint('flyer', IN, 1), hint('thrower', OUT, 1)]).toEqual(['bat', 'bat', null, 'tomato']);
    expect(hintFor({ kind: 'trash', pos: IN }, 4, 'blaster', WEAPON_IDS)).toBeNull();
    // Melee weapons are no use against somebody who is still far away.
    const far = { x: 5.5, y: YARD.size + 5 };
    expect([hint('giant', far), hintFor({ kind: 'thug', pos: far }, 5, 'radish', WEAPON_IDS), hintFor({ kind: 'dog', pos: OUT }, 3, 'radish', WEAPON_IDS)]).toEqual([null, 'blaster', 'blaster']);
    expect([hintFor({ kind: 'dog', pos: OUT }, 3, 'tomato', WEAPON_IDS), hintFor({ kind: 'dog', pos: OUT }, 3, 'bubble', WEAPON_IDS)]).toEqual([null, null]);
  });

  it('show outside the fight only what is found', () => {
    expect([tipFor('cat'), tipFor('cat', ['blaster', 'marble']), tipFor('cat', ['blaster']), tipFor('dog'), tipFor('slime')]).toEqual(['bat', 'marble', null, null, null]);
    expect(Object.keys(TIPS)).toEqual(GROUP_IDS);
  });
});

describe('groups', () => {
  it('keep every kind within a fifth of its group', () => {
    for (const k of KINDS) {
      const [own, group] = [ENEMIES[k], GROUPS[ENEMIES[k].group]];
      for (const what of ['hits', 'speed'] as const) expect(Math.abs(own[what] / group[what] - 1), `${k} ${what}`).toBeLessThanOrEqual(0.2001);
      expect([own.style, own.power, own.coins, own.every]).toEqual([group.style, group.power, group.coins, group.every]);
      if (own.group === 'thrower') expect(own.lobs).toBeTruthy();
    }
  });

  it('have an order of their own', () => {
    const by = (f: (g: Group) => number) => [...GROUP_IDS].sort((a, b) => f(b) - f(a));
    expect([by((g) => GROUPS[g].hits)[0], by((g) => GROUPS[g].speed)[0], by((g) => GROUPS[g].speed).at(-1)]).toEqual(['giant', 'jumper', 'giant']);
    const harm = (g: Group) => (GROUPS[g].style === 'ram' ? (GROUPS[g].power * (GROUPS[g].trio ? 3 : 1)) / GROUPS[g].every! : 0);
    expect(by(harm)[0]).toBe('rammer');
  });

  it('meet the player place by place', () => {
    const cast = (place: keyof typeof PLACES, wave?: number) => new Set((wave === undefined ? PLACES[place].waves.flat() : PLACES[place].waves[wave]).map((k: EnemyKind) => ENEMIES[k].group));
    for (const place of PLACE_IDS) {
      const missing = GROUP_IDS.filter((g) => !cast(place).has(g));
      expect(missing).toEqual(place === 'garden' ? ['thrower'] : place === 'snow' ? ['rammer'] : []);
    }
    expect([...cast('garden', 0)].sort()).toEqual(['jumper', 'rammer', 'thief']);
  });
});
