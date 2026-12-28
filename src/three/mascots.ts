// Author: Vu Le Minh
// How every mascot moves on its card, and what flies around it. It goes with what the guide says about them:
// Daru-Kun tips over and pops up again, Shika-Ru bows, Pud-Din wiggles.
import type { SprayKind } from './Effects';

/** Metres and radians; a card is one metre tall. The mascot turns around its feet, or around its belly with `ball`. */
export interface Dance { x: number; y: number; z: number; roll: number; wide: number; tall: number; bend: number; bow: number; ball: boolean }
export const STILL: Dance = { x: 0, y: 0, z: 0, roll: 0, wide: 1, tall: 1, bend: 0, bow: 0, ball: false };
type Move = (t: number) => Partial<Dance>;

const { sin, cos, abs, exp, PI } = Math;
const smooth = (v: number) => { const k = Math.min(1, Math.max(0, v)); return k * k * (3 - 2 * k); };
/** Up between `from` and `to`, down again at the end. */
const hold = (v: number, from: number, to: number, soft: number) => smooth((v - from) / soft) * smooth((to - v) / soft);
/** Volume stays about the same: what gets flat gets wide. */
const squash = (k: number): Partial<Dance> => ({ tall: 1 - k, wide: 1 + k * 0.7 });

const MOVES = {
  flutter: (t) => ({ y: 0.03 + 0.022 * sin(t * 2.6), x: 0.018 * sin(t * 1.3), roll: 0.07 * sin(t * 1.3), wide: 1 + 0.045 * sin(t * 21) * hold(t % 1.9, 0.1, 1.3, 0.2) }),
  sway: (t) => ({ roll: 0.055 * sin(t * 1.7), bend: 0.3 * sin(t * 1.7 - 0.5), tall: 1 + 0.012 * sin(t * 3.4) }),
  rollAbout: (t) => { const x = 0.085 * sin(t * 1.5); return { x, roll: -x * 7.5, ball: true, y: 0.006 * abs(sin(t * 3)) }; },
  jelly: (t) => { const s = t % 2.1; const k = exp(-s * 2.1) * sin(s * 13); return { ...squash(0.13 * k), bend: 0.35 * exp(-s * 1.7) * sin(s * 9), y: 0.05 * Math.max(0, sin((s - 1.72) * PI / 0.38)) * Number(s > 1.72) }; },
  popUp: (t) => { const s = t % 3.3; return { roll: s < 0.5 ? 0.85 * smooth(s / 0.5) * (sin(t / 3.3 * PI) > 0 ? 1 : -1) : 0.85 * exp(-(s - 0.5) * 1.6) * cos((s - 0.5) * 7) * (sin(t / 3.3 * PI) > 0 ? 1 : -1) }; },
  bath: (t) => ({ y: 0.006 + 0.006 * sin(t * 1.9), roll: 0.04 * sin(t * 1.1), tall: 1 + 0.016 * sin(t * 1.9) }),
  boat: (t) => ({ roll: 0.1 * sin(t * 1.25), x: 0.03 * sin(t * 1.25 - 0.6), y: 0.014 + 0.014 * sin(t * 2.5) }),
  breathe: (t) => ({ ...squash(-0.028 * sin(t * 1.5)), roll: 0.018 * sin(t * 0.75) }),
  crunch: (t) => { const s = t % 2.6; const h = s < 1.8 ? (s % 0.6) / 0.6 : 0; const air = 4 * h * (1 - h); return { y: 0.075 * air, ...squash(h ? 0.12 * exp(-h * 14) - 0.05 * air : 0.03 * exp(-(s - 1.8) * 5) * cos((s - 1.8) * 16)), roll: 0.08 * sin(s * PI / 0.6) * Number(s < 1.8) }; },
  twirl: (t) => { const s = t % 4.2; const a = smooth(s / 1.3) * PI * 2; return { wide: cos(a), y: 0.03 * sin(Math.min(1, s / 1.3) * PI), roll: 0.045 * sin(t * 1.6) }; },
  prance: (t) => ({ x: 0.05 * sin(t * 1.3), y: 0.026 * abs(sin(t * 5.2)), roll: 0.07 * sin(t * 2.6), bend: 0.15 * sin(t * 5.2) }),
  bounce: (t) => { const x = 0.06 * sin(t * 2.2); const h = abs(sin(t * 4.4)); return { x, roll: -x * 4, ball: true, y: 0.045 * h, ...squash(0.09 * (1 - h) ** 3) }; },
  bowing: (t) => { const s = t % 3.6; return { bow: 0.75 * hold(s, 0.5, 2, 0.45), y: 0.012 * abs(sin(t * 4)) * Number(s > 2.3) }; },
  drift: (t) => ({ x: 0.045 * sin(t * 1.25), roll: 0.2 * sin(t * 1.25 + 0.7), y: 0.022 + 0.02 * sin(t * 2.5), ball: true }),
  burst: (t) => { const s = t % 2.5; const k = exp(-s * 3.2) * sin(s * 11 + 0.4); return { tall: 1 + 0.14 * k, wide: 1 + 0.12 * k, y: 0.05 * Math.max(0, sin(s * PI / 0.5)) * Number(s < 0.5), roll: 0.04 * sin(t * 2) }; },
  laugh: (t) => { const s = t % 3; const on = hold(s, 0.1, 1.7, 0.15); return { ...squash(0.045 * sin(t * 19) * on), y: 0.012 * abs(sin(t * 9.5)) * on, roll: 0.05 * sin(t * 2.1) }; },
} satisfies Record<string, Move>;

/** falls from above, rises from the head, or twinkles all around */
type Way = 'fall' | 'rise' | 'around';
export interface Company { kind: SprayKind; way: Way; size: number; every: number }
interface Mascot { move: keyof typeof MOVES; with: Company[] }

const fall = (kind: SprayKind, size = 0.075, every = 0.3): Company => ({ kind, way: 'fall', size, every });
const rise = (kind: SprayKind, size = 0.09, every = 0.34): Company => ({ kind, way: 'rise', size, every });
const around = (kind: SprayKind, size = 0.06, every = 0.35): Company => ({ kind, way: 'around', size, every });

const MASCOTS: Record<string, Mascot> = {
  'yuki-maru': { move: 'flutter', with: [fall('flake', 0.08, 0.2)] },
  'miso-pon': { move: 'sway', with: [rise('steam')] },
  'ringo-chan': { move: 'rollAbout', with: [fall('blossom', 0.07)] },
  'zunda-bo': { move: 'jelly', with: [around('bean', 0.045)] },
  'daru-kun': { move: 'popUp', with: [around('star', 0.06, 0.4)] },
  'yuzu-yu': { move: 'bath', with: [rise('steam', 0.08, 0.45), around('yuzu', 0.06, 0.9), around('bubble', 0.07, 0.6)] },
  'sakura-pi': { move: 'flutter', with: [fall('petal', 0.05, 0.13)] },
  'pao-chan': { move: 'boat', with: [around('bubble', 0.08, 0.35), rise('steam', 0.07, 0.7)] },
  'fuji-mon': { move: 'breathe', with: [around('spark', 0.09, 0.22)] },
  'ebi-piko': { move: 'crunch', with: [around('crumb', 0.05, 0.16)] },
  'kin-paka': { move: 'twirl', with: [fall('gold', 0.045, 0.12)] },
  'mat-cha': { move: 'breathe', with: [fall('maple', 0.08, 0.4), rise('steam', 0.07, 0.6)] },
  'kitsu-ne': { move: 'prance', with: [around('foxfire', 0.1, 0.35)] },
  'tako-boon': { move: 'bounce', with: [fall('party', 0.045, 0.14)] },
  'shika-ru': { move: 'bowing', with: [fall('petal', 0.045, 0.3), around('heart', 0.05, 0.8)] },
  'pud-din': { move: 'jelly', with: [around('star', 0.05, 0.4)] },
  'momi-ji': { move: 'drift', with: [fall('maple', 0.085, 0.24)] },
  'udo-nyan': { move: 'sway', with: [rise('steam'), around('heart', 0.05, 0.8)] },
  'menta-ko': { move: 'burst', with: [fall('blossom', 0.07, 0.35), around('heart', 0.05, 0.5)] },
  'shisa-po': { move: 'laugh', with: [fall('hibiscus', 0.085, 0.3)] },
};
const ANYBODY: Mascot = { move: 'breathe', with: [around('star')] };

export const companyOf = (id: string) => (MASCOTS[id] ?? ANYBODY).with;
export const danceOf = (id: string, t: number): Dance => ({ ...STILL, ...MOVES[(MASCOTS[id] ?? ANYBODY).move](t) });
