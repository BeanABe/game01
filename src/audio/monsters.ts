// Author: Vu Le Minh
// The scary side of the visitors: growls, ghostly wails, cackles and rattling machines, a little like in
// an anime. Spooky, but soft and short; what they say when they pop stays funny (see sfx.ts).
import type { BossKind, VisitorKind } from '../config/tuning';
import { audio, drum, growl, noise, tone, wail } from './engine';

type Kin = 'beast' | 'ghost' | 'imp' | 'goo' | 'machine' | 'frost';
/** Which voice, and its pitch in Hz: the smaller the number, the bigger the monster. */
const VOICE: Record<VisitorKind, readonly [Kin, number]> = {
  dog: ['beast', 150], cat: ['beast', 230], fox: ['beast', 210], bear: ['beast', 72], thug: ['beast', 84], thief: ['imp', 175], dizzy: ['ghost', 260], zombie: ['ghost', 175],
  alien: ['machine', 190], jelly: ['goo', 190], balloon: ['ghost', 420], frostling: ['frost', 240], imp: ['imp', 250], penguin: ['imp', 200], spirit: ['ghost', 340],
  pencil: ['imp', 270], eraser: ['goo', 170], notebook: ['ghost', 290], gluestick: ['goo', 140], scissors: ['imp', 300], paperplane: ['ghost', 380], schoolbag: ['beast', 92], painttube: ['goo', 125], setsquare: ['imp', 220], chalkboard: ['beast', 76],
  donut: ['beast', 165], cookie: ['beast', 125], cupcake: ['imp', 280], gummybear: ['imp', 240], pudding: ['goo', 200], macaron: ['imp', 290], lollipop: ['ghost', 310], croissant: ['beast', 115], cottoncandy: ['ghost', 330], waffle: ['beast', 80],
  slime: ['goo', 66], trash: ['machine', 70], pumpkin: ['ghost', 120], ufo: ['machine', 88], robot: ['machine', 98], frostking: ['frost', 78], snowman: ['frost', 70], yeti: ['beast', 62], golem: ['frost', 56], snowbot: ['machine', 92],
  bellmecha: ['machine', 84], cakeking: ['beast', 68], aquadragon: ['beast', 60],
  tokkuri: ['goo', 92], tanuki: ['beast', 88], yukionna: ['ghost', 210], kawataro: ['imp', 105], daruma: ['beast', 64], fuji: ['frost', 54], komainu: ['beast', 74], shisa: ['beast', 82],
  takoyaki: ['goo', 80], onigiri: ['beast', 78], taiyaki: ['goo', 100], ramen: ['goo', 72], oni: ['beast', 56], tengu: ['ghost', 112], nekomata: ['beast', 110], kyubi: ['ghost', 150],
  chochin: ['imp', 235], getas: ['imp', 205], nurikabe: ['beast', 70], azuki: ['imp', 190], moonface: ['ghost', 280], karakasa: ['ghost', 240], hinotama: ['ghost', 370], kitsunebi: ['beast', 220], kodama: ['imp', 260], yatai: ['beast', 88], andon: ['ghost', 92],
  kappa: ['imp', 185], rainboy: ['ghost', 300], terubozu: ['ghost', 360], kasa: ['imp', 215], toad: ['goo', 95], amabie: ['ghost', 400], sawagani: ['beast', 140], umibozu: ['goo', 78], namazu: ['beast', 74], shizuku: ['goo', 230],
};

const ahead = (s: number) => ({ at: (audio()?.currentTime ?? 0) + s });
/** `v` is the volume, `k` stretches the time. */
const SPEAK: Record<Kin, (f: number, v: number, k: number) => void> = {
  beast: (f, v, k) => growl({ path: [[0, f * 0.8], [0.12 * k, f * 1.15], [0.4 * k, f], [0.7 * k, f * 0.62]], mouth: [420 + f * 1.6, 1150 + f * 3], volume: v, rough: 0.8, rattle: 24 + f * 0.05 }),
  ghost: (f, v, k) => {
    wail([[0, f * 1.6], [0.3 * k, f * 2.4], [0.65 * k, f * 2.1], [1.05 * k, f * 1.3]], v * 0.22);
    growl({ path: [[0, f * 0.5], [0.4 * k, f * 0.62], [1 * k, f * 0.4]], mouth: [360, 820], volume: v * 0.5, rough: 0.35, breath: 0.9, rattle: 15 });
  },
  imp: (f, v, k) => { // ke-ke-ke
    for (let i = 0; i < 4; i++) growl({ path: [[0, f * (1.5 - i * 0.11)], [0.035, f * (1.75 - i * 0.12)], [0.095 * k, f * (1.1 - i * 0.08)]], mouth: [900, 2300], volume: v * (0.95 - i * 0.12), rough: 0.4, rattle: 46, breath: 0.35, at: i * 0.115 * k });
  },
  goo: (f, v, k) => {
    growl({ path: [[0, f * 0.7], [0.25 * k, f * 1.1], [0.75 * k, f * 0.55]], mouth: [300 + f, 760 + f], volume: v * 0.9, rough: 1, rattle: 13, breath: 0.15 });
    for (let i = 0; i < 4; i++) tone(f * (1.2 + i * 0.3), f * (2.6 + i * 0.4), 0.1, v * 0.16, ahead((0.08 + i * 0.13) * k));
  },
  machine: (f, v, k) => {
    growl({ path: [[0, f], [0.1 * k, f * 1.5], [0.45 * k, f * 1.42], [0.75 * k, f * 0.7]], mouth: [700, 1900], volume: v * 0.75, rough: 1, rattle: 61, breath: 0.12 });
    tone(f * 7.1, f * 4.9, 0.5 * k, v * 0.07, { type: 'square', vibrato: 70 });
  },
  frost: (f, v, k) => {
    growl({ path: [[0, f * 0.9], [0.3 * k, f * 1.2], [0.9 * k, f * 0.6]], mouth: [330, 1350], volume: v * 0.8, rough: 0.55, rattle: 19, breath: 1 });
    for (let i = 0; i < 4; i++) noise(5200 - i * 500, 2600, 0.05, v * 0.45, 'bandpass', (0.05 + i * i * 0.045) * k, 5);
  },
};

const speak = (kind: VisitorKind, volume: number, stretch: number, pitch = 1) => {
  const [kin, f] = VOICE[kind];
  SPEAK[kin](f * pitch * (0.93 + Math.random() * 0.14), volume, stretch);
};

/** Somebody out there is coming closer. */
export const menace = (kind: VisitorKind) => speak(kind, 0.3, 1.15);
/** A short snarl with every blow against the fence. */
export const snarl = (kind: VisitorKind) => speak(kind, 0.34, 0.6, 1.12);
/** Beaten: the scary voice slides away into the distance. */
export const fade = (kind: VisitorKind) => speak(kind, 0.36, 0.75, 1.3);

/** Hyuuu... doro doro doro: the flute and the drums that bring the ghosts in old Japanese tales. */
export function omen() {
  wail([[0, 880], [0.35, 1320], [0.8, 1180], [1.5, 740]], 0.1, 0.03);
  noise(1500, 900, 1.3, 0.05, 'bandpass', 0, 6);
  for (let i = 0; i < 13; i++) drum(0.1 + i * 0.013, 0.35 + i * 0.13 - i * i * 0.0022, i % 2 ? 58 : 66);
  for (const [f, v] of [[73.4, 0.1], [77.8, 0.08], [103.8, 0.07]]) tone(f, f * 0.97, 2.4, v, { type: 'sawtooth', attack: 0.9 }); // notes that do not like each other
  drum(0.5, 2.05, 48);
}

/** The boss shows itself: one drum, one roar that shakes the yard. */
export function roar(kind: BossKind) {
  const [kin, f] = VOICE[kind];
  drum(0.55, 0, 46);
  growl({ path: [[0, f * 0.75], [0.16, f * 1.5], [0.6, f * 1.35], [1.25, f * 0.6]], mouth: [560, 1500], volume: 0.62, rough: 0.9, rattle: 26, breath: 0.25, echo: 0.9 });
  growl({ path: [[0, f * 1.5], [0.2, f * 3.1], [0.6, f * 2.7], [1.1, f * 1.2]], mouth: [980, 2700], volume: 0.2, rough: 0.7, rattle: 37, breath: 0.3, echo: 0.9, at: 0.05 });
  SPEAK[kin](f * 1.4, 0.3, 1.5);
  noise(240, 70, 1.1, 0.35, 'lowpass', 0.05);
}

/** The last blow: a bright cut, a held breath, then the bang. */
export function lastBlow() {
  tone(3100, 3500, 0.7, 0.07, { type: 'triangle' });
  noise(7000, 2600, 0.22, 0.4);
  noise(300, 4200, 0.5, 0.2, 'bandpass', 0.1);
  drum(0.6, 0.52, 44);
  noise(1600, 90, 0.9, 0.6, 'lowpass', 0.52);
}
