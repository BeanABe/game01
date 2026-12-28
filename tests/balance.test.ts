// Author: Vu Le Minh
// Whole games by simulated players. The goals come from section 5 of the design of version 0.14.
import { describe, expect, it, vi } from 'vitest';
import { GROUP_IDS, PLACES, PLACE_IDS, WEAPON_IDS, type PlaceId, type VisitorKind } from '../src/config/tuning';
import { TIPS } from '../src/logic/fit';
import { casual, duel, follower, handAimed, HOLD_FIRE, measure, median, only, playAll, report } from './helpers';

const seeds = Array.from({ length: 8 }, (_, i) => i + 10);
const many = Array.from({ length: 24 }, (_, i) => i + 10); // how long visitors stay differs a lot from game to game
/** Seconds for a whole game of the so-so player before the weapons had characters. */
const BEFORE: Record<PlaceId, number> = { garden: 312, rain: 295, snow: 301, school: 285, sweets: 295, park: 287 };

vi.setConfig({ testTimeout: 60_000 }); // whole games take a while on a busy computer

describe('balance', () => {
  it.each(PLACE_IDS)('%s: a so-so player with the newest weapon wins in about the same time as before', (place) => {
    const runs = seeds.map((s) => measure(s, casual, place, true));
    report(`${place} button`, runs);
    console.log(`TIME ${place}`, median(runs.map((r) => r.time)).toFixed(0), 'before', BEFORE[place]);
    for (const r of runs) {
      expect([r.w.phase, r.timeouts[0]]).toEqual(['won', 0]);
      expect(r.lost).toBeLessThanOrEqual(3);
      expect(Object.keys(r.w.arsenal)).toHaveLength(WEAPON_IDS.length);
    }
    expect(Math.abs(median(runs.map((r) => r.time)) / BEFORE[place] - 1)).toBeLessThanOrEqual(0.2);
    // Everybody comes. Only the helpers that a boss calls may be missing: some bosses are beaten before they call anyone.
    const met = new Set(runs.flatMap((r) => [...r.met]));
    expect([...PLACES[place].waves.flat(), ...PLACES[place].bosses, 'balloon'].filter((k) => !met.has(k as VisitorKind))).toEqual([]);
  });

  it.each(PLACE_IDS)('%s: every way of playing wins, and the bow is not the answer to everything', (place) => {
    const [blaster, bow, hints] = [() => only('blaster'), () => only('bow'), follower].map((p) => many.map((s) => measure(s, p(), place)));
    const life = (runs: typeof blaster) => median(runs.map((r) => r.life));
    console.log(`LIFE ${place}`, 'blaster', life(blaster).toFixed(2), 'bow', life(bow).toFixed(2), 'hints', life(hints).toFixed(2), 'lost', [blaster, bow, hints].map((runs) => runs.map((r) => r.lost).join('')).join(' '));
    for (const r of [...blaster, ...bow, ...hints]) {
      expect([r.w.phase, r.timeouts[0]]).toEqual(['won', 0]);
      expect(r.lost).toBeLessThanOrEqual(4);
    }
    expect(life(bow)).toBeGreaterThan(life(blaster) * 0.9); // it was 0.73 to 0.88 when the bow was the best at everything
  });

  it('the weapon the bar names beats the blaster by 15% or more', () => {
    for (const g of GROUP_IDS) {
      const plain = duel(g, 'blaster');
      const row = TIPS[g].map((id) => [id, duel(g, 'blaster', id)] as const);
      console.log(`DUEL ${g}`, 'blaster', plain.toFixed(2), row.map(([id, t]) => `${id} ${t.toFixed(2)} (${Math.round((t / plain - 1) * 100)}%)`).join('  '), '| bow only', duel(g, 'bow').toFixed(2));
      for (const [id, t] of row) expect(t, `${id} against ${g}`).toBeLessThanOrEqual(plain * 0.85);
      if (!TIPS[g].includes('bow')) expect(duel(g, 'bow'), `bow against ${g}`).toBeGreaterThan(plain);
    }
  });

  it.each(PLACE_IDS)('%s: hard but fair when aiming by hand, and nobody is stuck in wave 1', (place) => {
    const runs = seeds.slice(0, place === 'garden' ? 8 : 4).map((s) => playAll(s, handAimed(s), true, place));
    report(`${place} by hand`, runs);
    for (const r of runs) {
      expect([r.w.phase, r.timeouts[0]]).toEqual(['won', 0]);
      expect(r.timeouts.reduce((a, b) => a + b)).toBeLessThanOrEqual(4);
    }
  });

  it('a child who only stands still and holds the button still gets through', () => {
    const runs = seeds.map((s) => playAll(s, () => HOLD_FIRE));
    report('standing still', runs);
    for (const r of runs) expect([r.w.phase, r.timeouts[0] <= 1]).toEqual(['won', true]);
  });
});
