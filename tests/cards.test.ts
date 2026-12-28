// Author: Vu Le Minh
import { describe, expect, it } from 'vitest';
import { CARD_ODDS, RARITIES } from '../src/config/tuning';
import { ALL_CARDS, CARD_IDS, MASCOTS } from '../src/cards';
import { cardKey, drawCard } from '../src/logic/cards';
import { companyOf, danceOf, STILL } from '../src/three/mascots';

const IDS = Array.from({ length: 12 }, (_, i) => `hero-${i}`);
/** The same row of chances every time. */
function luck(seed: number) {
  let s = seed;
  return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

describe('reward cards', () => {
  it('come 60, 30 and 10 times out of a hundred', () => {
    expect(CARD_ODDS).toEqual({ common: 60, rare: 30, legendary: 10 });
    const n = 60_000;
    const random = luck(7);
    const seen: Record<string, number> = {};
    for (let i = 0; i < n; i++) { const c = drawCard(IDS, random); seen[c.rarity] = (seen[c.rarity] ?? 0) + 1; seen[cardKey(c)] = (seen[cardKey(c)] ?? 0) + 1; }
    for (const r of RARITIES) {
      expect((seen[r] / n) * 100).toBeCloseTo(CARD_ODDS[r], 0);
      // Everybody is as likely as the others.
      for (const id of IDS) expect(seen[`${id}-${r}`] / seen[r]).toBeCloseTo(1 / IDS.length, 1);
    }
  });

  it('change kind exactly at 60 and 90', () => {
    const kind = (chance: number) => drawCard(IDS, () => chance).rarity;
    expect([0, 0.5999, 0.6001, 0.8999, 0.9001, 0.99999].map(kind)).toEqual(['common', 'common', 'rare', 'rare', 'legendary', 'legendary']);
  });

  it('show twenty mascots with a page in two languages, a dance and something around them', () => {
    expect(new Set(CARD_IDS).size).toBe(20);
    expect(ALL_CARDS).toHaveLength(60);
    for (const m of MASCOTS) {
      for (const words of [m.name, m.region, m.intro]) expect(words).toMatch(/[A-Za-z]/);
      for (const words of [m.regionJa, m.introJa]) expect(words).toMatch(/[\u3040-\u30ff\u4e00-\u9fff]/);
      expect([0.4, 1.1, 2.3].some((t) => JSON.stringify(danceOf(m.id, t)) !== JSON.stringify(STILL)), m.id).toBe(true);
      expect(companyOf(m.id).length).toBeGreaterThan(0);
    }
  });

  it('have a model and a picture for every card', () => {
    const files = Object.keys(import.meta.glob('../public/assets/cards/*')).map((f) => f.split('/').pop());
    for (const c of ALL_CARDS) for (const end of ['glb', 'webp']) expect(files).toContain(`${cardKey(c)}.${end}`);
    expect(files).toHaveLength(121); // and the back
  });
});
