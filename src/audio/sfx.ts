// Author: Vu Le Minh
// Every sound effect, synthesised on the spot, so the game ships no effect files.
import { VISITORS, type FormId, type Rarity, type VisitorKind, type WeaponId } from '../config/tuning';
import type { ShotLook } from '../logic/types';
import { audio, cry, noise, tone } from './engine';
import { fade, lastBlow, menace, omen, roar, snarl } from './monsters';

const tune = (notes: number[], step = 0.12, volume = 0.12) => {
  const now = audio()?.currentTime ?? 0;
  notes.forEach((n, i) => tone(n, n, step * 2, volume, { type: 'triangle', at: now + i * step }));
};
const later = (s: number) => ({ at: (audio()?.currentTime ?? 0) + s });

/** Leaves out sounds that come too soon after the same one. */
const last = new Map<string, number>();
function once(key: string, gap: number, play: () => void) {
  const now = performance.now();
  if (now - (last.get(key) ?? -1e9) < gap * 1000) return;
  last.set(key, now);
  play();
}

const ATTACK: Record<WeaponId, () => void> = {
  blaster: () => { noise(3200, 1100, 0.12, 0.2); tone(760, 300, 0.09, 0.04); }, // squirt
  tomato: () => { noise(500, 1500, 0.16, 0.22); tone(330, 520, 0.12, 0.05); }, // toss
  bat: () => { noise(500, 2200, 0.18, 0.4); }, // swish
  marble: () => { tone(1500, 700, 0.045, 0.09, { type: 'square' }); noise(4000, 2500, 0.03, 0.12); }, // click
  bow: () => { tone(210, 105, 0.22, 0.22, { type: 'triangle' }); tone(420, 215, 0.12, 0.08); noise(1800, 4200, 0.12, 0.1); }, // twang
  bubble: () => { tone(330, 760, 0.1, 0.1); tone(480, 1050, 0.1, 0.08, later(0.07)); }, // blub-blub
  radish: () => { noise(250, 1100, 0.26, 0.5); tone(120, 210, 0.2, 0.1); }, // heavy swing
};
const splash = () => { noise(4200, 1300, 0.13, 0.26); noise(900, 400, 0.1, 0.18, 'lowpass'); tone(620, 260, 0.07, 0.05); };
const plop = () => { tone(260, 900, 0.07, 0.16); tone(900, 500, 0.05, 0.07, later(0.06)); };
const HIT: Record<ShotLook, () => void> = {
  blaster: splash,
  tomato: () => { noise(1300, 220, 0.2, 0.5, 'lowpass'); tone(230, 80, 0.14, 0.2); }, // splat
  bat: () => { tone(980, 520, 0.05, 0.2, { type: 'square' }); noise(2500, 900, 0.06, 0.35); tone(190, 90, 0.12, 0.25, { type: 'triangle' }); }, // tock
  marble: () => { tone(2300, 1700, 0.05, 0.1, { type: 'triangle' }); tone(3100, 2600, 0.04, 0.05, later(0.03)); }, // tick
  bow: plop,
  bubble: () => { tone(800, 1900, 0.05, 0.12); noise(3000, 5000, 0.04, 0.08); }, // pop
  radish: () => { tone(300, 95, 0.22, 0.32, { type: 'triangle' }); tone(610, 240, 0.1, 0.1); noise(700, 250, 0.12, 0.3, 'lowpass'); }, // bonk
  arrow: plop,
  giant: () => { plop(); tone(170, 70, 0.2, 0.25, { type: 'triangle' }); },
  smoke: () => noise(600, 150, 0.2, 0.25, 'lowpass'),
  shuttle: () => { tone(1250, 480, 0.05, 0.16, { type: 'square' }); noise(2600, 900, 0.07, 0.3); }, // pok
  sword: () => { tone(2600, 3400, 0.18, 0.07, { type: 'triangle' }); noise(5200, 2400, 0.09, 0.22); }, // shing
  laser: () => { tone(1900, 700, 0.09, 0.05, { type: 'square' }); noise(6000, 3500, 0.06, 0.1); }, // bzzt
  pan: () => { for (const [f, v] of [[620, 0.26], [1010, 0.16], [1630, 0.1]]) tone(f, f * 0.98, 0.7, v, { type: 'triangle' }); noise(2200, 600, 0.05, 0.4); }, // bong
  fire: () => { noise(700, 1900, 0.2, 0.28); tone(170, 90, 0.15, 0.14); }, // whoof
  ice: () => { [2093, 2637, 3136, 2349].forEach((f, i) => tone(f, f, 0.16, 0.06, { type: 'triangle', ...later(i * 0.035) })); noise(6500, 4000, 0.1, 0.12); }, // tinkle
  slugger: () => { tone(1150, 560, 0.06, 0.24, { type: 'square' }); noise(2900, 900, 0.08, 0.45); tone(210, 85, 0.2, 0.3, { type: 'triangle' }); tone(500, 2100, 0.4, 0.06, later(0.08)); }, // tock, and up into the sky
  squirter: splash,
  ruler: () => { tone(1500, 900, 0.05, 0.2, { type: 'square' }); noise(3600, 1500, 0.06, 0.4); for (let i = 0; i < 4; i++) tone(260 - i * 18, 240 - i * 18, 0.05, 0.12 - i * 0.025, { type: 'triangle', ...later(0.06 + i * 0.05) }); }, // slap, and the wood hums
  chalk: () => { tone(2700, 2100, 0.04, 0.14, { type: 'triangle' }); noise(5200, 2600, 0.09, 0.26); }, // tick, and a puff of dust
};
/** What Mom and Dad's weapons sound like when they are used. */
const GUARD: Record<FormId, () => void> = {
  shuttle: () => { noise(700, 2800, 0.12, 0.3); tone(900, 1500, 0.05, 0.1, later(0.06)); },
  sword: () => { noise(1200, 6000, 0.2, 0.4); tone(1400, 2900, 0.16, 0.05, { type: 'triangle' }); },
  laser: () => { tone(1500, 500, 0.24, 0.07, { type: 'square', vibrato: 60 }); tone(750, 250, 0.24, 0.08); },
  pan: () => noise(300, 1400, 0.22, 0.45),
  fire: () => { noise(350, 1600, 0.4, 0.45); tone(130, 260, 0.3, 0.12); },
  ice: () => { noise(3000, 7000, 0.35, 0.2); tone(1200, 2400, 0.25, 0.06, { type: 'triangle' }); },
  slugger: () => noise(350, 1900, 0.24, 0.48),
  squirter: () => { noise(3400, 1200, 0.16, 0.26); tone(820, 340, 0.1, 0.05); },
  ruler: () => { noise(900, 4200, 0.16, 0.42); },
  chalk: () => { noise(800, 2600, 0.12, 0.28); tone(500, 900, 0.07, 0.06); },
};
/** Ice falling to pieces. */
function chime(top: number, n: number) {
  for (let i = 0; i < n; i++) tone(top - i * 130, top - i * 130 - 60, 0.16, 0.05, { type: 'triangle', ...later(0.08 + i * 0.07) });
}
/** Wood or plastic hitting the floor a few times. */
function rattle(top: number, n: number) {
  for (let i = 0; i < n; i++) tone(top - i * 160, (top - i * 160) * 0.7, 0.04, 0.09, { type: 'square', ...later(i * 0.06) });
}
/** Crumbs. */
function crumble(n: number) {
  for (let i = 0; i < n; i++) noise(1900 - i * 160, 700, 0.06, 0.32, 'bandpass', i * 0.06);
}
/** Drops falling into water. */
function drip(top: number, n: number, gap = 0.09) {
  for (let i = 0; i < n; i++) tone(top - i * 90, (top - i * 90) * 1.9, 0.07, 0.11, later(i * gap));
}
/** A big splash. */
function splosh(at: number, v: number) {
  noise(700, 2600, 0.12, v, 'bandpass', at); noise(2400, 500, 0.45, v * 0.8, 'lowpass', at + 0.06);
}
const CRY: Record<VisitorKind, () => void> = {
  dog: () => { cry([[0, 420], [0.05, 720], [0.12, 380]], 1300, 0.5); setTimeout(() => cry([[0, 480], [0.05, 820], [0.13, 400]], 1500, 0.45), 150); },
  cat: () => cry([[0, 620], [0.12, 980], [0.28, 880], [0.45, 480]], 1700, 0.42),
  thief: () => cry([[0, 330], [0.1, 420], [0.4, 170]], 900, 0.5),
  dizzy: () => cry([[0, 260], [0.12, 340], [0.24, 230], [0.36, 310], [0.55, 150]], 800, 0.5),
  thug: () => cry([[0, 150], [0.15, 190], [0.5, 75]], 500, 0.7),
  alien: () => tone(1500, 420, 0.5, 0.11, { vibrato: 120 }),
  zombie: () => cry([[0, 120], [0.25, 165], [0.65, 80]], 620, 0.65),
  jelly: () => { tone(300, 820, 0.12, 0.13); tone(760, 330, 0.16, 0.1, later(0.1)); },
  balloon: () => { noise(2500, 900, 0.07, 0.55); tone(520, 180, 0.06, 0.15, { type: 'square' }); },
  slime: () => { for (let i = 0; i < 4; i++) tone(200 + i * 60, 520 + i * 90, 0.16, 0.14, later(i * 0.1)); },
  trash: () => { for (let i = 0; i < 5; i++) { tone(700 - i * 60, 500 - i * 60, 0.12, 0.09, { type: 'square', ...later(i * 0.08) }); noise(3000, 1200, 0.1, 0.2, 'bandpass', i * 0.08); } },
  pumpkin: () => { cry([[0, 180], [0.3, 260], [0.9, 70]], 700, 0.8); noise(900, 200, 0.4, 0.4, 'lowpass', 0.4); },
  ufo: () => { tone(1800, 120, 1.1, 0.14, { vibrato: 90 }); noise(400, 1800, 0.6, 0.25, 'bandpass', 0.5); },
  robot: () => { cry([[0, 700], [0.2, 1100], [0.7, 380]], 1800, 0.5); for (let i = 0; i < 5; i++) tone(900 - i * 140, 200, 0.12, 0.06, { type: 'square', ...later(0.3 + i * 0.1) }); },
  frostling: () => { tone(500, 1200, 0.12, 0.11); chime(1900, 2); },
  imp: () => cry([[0, 520], [0.08, 760], [0.16, 560], [0.24, 820], [0.4, 420]], 1500, 0.45),
  fox: () => { cry([[0, 700], [0.06, 1150], [0.15, 620]], 1900, 0.42); setTimeout(() => cry([[0, 760], [0.06, 1250], [0.2, 560]], 2000, 0.38), 170); },
  penguin: () => { cry([[0, 300], [0.08, 460], [0.18, 290]], 1100, 0.55); setTimeout(() => cry([[0, 340], [0.1, 500], [0.32, 210]], 1100, 0.5), 200); },
  spirit: () => { tone(900, 380, 0.7, 0.09, { vibrato: 60 }); chime(2300, 3); },
  bear: () => cry([[0, 130], [0.2, 175], [0.6, 70]], 460, 0.75),
  frostking: () => { for (let i = 0; i < 4; i++) tone(180 + i * 60, 480 + i * 90, 0.16, 0.14, later(i * 0.1)); chime(1700, 5); },
  snowman: () => { cry([[0, 220], [0.25, 290], [0.8, 90]], 720, 0.7); noise(1500, 300, 0.5, 0.4, 'lowpass', 0.35); },
  yeti: () => { cry([[0, 260], [0.15, 420], [0.5, 330], [0.95, 120]], 900, 0.75); },
  golem: () => { noise(700, 150, 0.7, 0.45, 'lowpass'); chime(2600, 7); },
  snowbot: () => { for (let i = 0; i < 5; i++) tone(980 - i * 150, 220, 0.12, 0.06, { type: 'square', ...later(i * 0.1) }); noise(500, 3500, 0.7, 0.3, 'bandpass', 0.35); },
  // school things: wood, paper, rubber and metal
  pencil: () => { rattle(1500, 4); cry([[0, 600], [0.06, 880], [0.16, 520]], 1700, 0.35); },
  eraser: () => { tone(420, 900, 0.09, 0.12); tone(880, 360, 0.12, 0.1, later(0.09)); cry([[0, 240], [0.3, 150]], 700, 0.4); },
  notebook: () => { for (let i = 0; i < 5; i++) noise(3800, 1800, 0.05, 0.3, 'bandpass', i * 0.05); cry([[0, 420], [0.1, 560], [0.3, 330]], 1200, 0.35); },
  gluestick: () => { tone(160, 520, 0.2, 0.16); tone(520, 140, 0.22, 0.12, later(0.2)); },
  scissors: () => { for (const t of [0, 0.12]) { noise(5200, 3000, 0.05, 0.3, 'bandpass', t); tone(2600, 3300, 0.06, 0.06, later(t)); } cry([[0, 700], [0.1, 980], [0.25, 560]], 1900, 0.3); },
  paperplane: () => { noise(1500, 5000, 0.45, 0.25); tone(1300, 500, 0.45, 0.07); },
  schoolbag: () => { noise(700, 180, 0.3, 0.5, 'lowpass'); cry([[0, 170], [0.15, 210], [0.5, 85]], 560, 0.65); rattle(1100, 3); },
  painttube: () => { noise(900, 250, 0.3, 0.45, 'lowpass'); tone(260, 700, 0.12, 0.12); tone(640, 240, 0.16, 0.1, later(0.12)); },
  setsquare: () => { rattle(1900, 3); cry([[0, 380], [0.1, 470], [0.35, 210]], 1000, 0.45); },
  chalkboard: () => { tone(2300, 2900, 0.16, 0.05, { type: 'triangle' }); cry([[0, 140], [0.2, 180], [0.55, 75]], 480, 0.7); },
  // sweets: wobbles, crumbs and bubbles
  donut: () => { tone(320, 640, 0.1, 0.12); cry([[0, 400], [0.08, 540], [0.26, 300]], 1200, 0.42); },
  cookie: () => { crumble(4); cry([[0, 330], [0.12, 420], [0.35, 210]], 1000, 0.4); },
  cupcake: () => { tone(420, 980, 0.14, 0.11); cry([[0, 560], [0.1, 760], [0.3, 470]], 1600, 0.35); },
  gummybear: () => { tone(300, 760, 0.1, 0.13); tone(700, 300, 0.12, 0.11, later(0.09)); cry([[0, 520], [0.1, 700], [0.25, 430]], 1400, 0.3); },
  pudding: () => { for (let i = 0; i < 3; i++) tone(240 + i * 50, 460 + i * 70, 0.14, 0.13, later(i * 0.1)); },
  macaron: () => { for (let i = 0; i < 4; i++) cry([[0, 480 + i * 40], [0.05, 620]], 1500, 0.3); crumble(2); },
  lollipop: () => { tone(700, 1500, 0.25, 0.09, { vibrato: 30 }); cry([[0, 500], [0.1, 640], [0.3, 380]], 1400, 0.32); },
  croissant: () => { crumble(5); cry([[0, 260], [0.15, 330], [0.45, 160]], 800, 0.45); },
  cottoncandy: () => { noise(2500, 900, 0.35, 0.2); tone(980, 520, 0.4, 0.08, { vibrato: 50 }); },
  waffle: () => { crumble(5); cry([[0, 150], [0.2, 190], [0.55, 80]], 520, 0.7); },
  // water spirits: drops, splashes and croaks
  kappa: () => { cry([[0, 420], [0.05, 640], [0.14, 380]], 1500, 0.45); setTimeout(() => cry([[0, 460], [0.05, 700], [0.18, 330]], 1500, 0.4), 150); drip(700, 2); },
  rainboy: () => { cry([[0, 480], [0.12, 640], [0.24, 560], [0.45, 360]], 1400, 0.38); drip(900, 3); },
  terubozu: () => { tone(980, 420, 0.6, 0.09, { vibrato: 45 }); drip(1100, 4, 0.07); },
  kasa: () => { noise(1200, 3600, 0.12, 0.35, 'bandpass'); rattle(1000, 3); cry([[0, 520], [0.1, 720], [0.35, 300]], 1300, 0.38); },
  toad: () => { for (const t of [0, 170]) setTimeout(() => cry([[0, 130], [0.06, 210], [0.13, 120]], 620, 0.6), t); drip(520, 2); },
  amabie: () => { cry([[0, 620], [0.15, 880], [0.45, 560]], 1800, 0.3); drip(1300, 3); },
  sawagani: () => { rattle(1700, 4); cry([[0, 250], [0.1, 320], [0.35, 150]], 850, 0.42); },
  umibozu: () => { cry([[0, 140], [0.2, 200], [0.6, 90]], 520, 0.55); splosh(0.1, 0.4); },
  namazu: () => { noise(120, 60, 0.5, 0.5, 'lowpass'); cry([[0, 120], [0.2, 165], [0.6, 65]], 440, 0.7); splosh(0.25, 0.3); },
  shizuku: () => { drip(620, 4, 0.07); cry([[0.05, 640], [0.12, 820], [0.25, 560]], 1700, 0.25); },
  aquadragon: () => { cry([[0, 230], [0.2, 360], [0.55, 280], [1.05, 95]], 820, 0.75); splosh(0.15, 0.5); splosh(0.6, 0.45); drip(760, 5); },
  // spirits of the evening: wood, paper, small flames and a festival bell
  chochin: () => { rattle(1300, 3); cry([[0, 460], [0.1, 640], [0.32, 340]], 1300, 0.42); },
  getas: () => { for (const [i, t] of [0, 0.13, 0.26, 0.36].entries()) tone(i % 2 ? 760 : 980, i % 2 ? 610 : 800, 0.05, 0.2, { type: 'square', ...later(t) }); cry([[0.05, 520], [0.15, 680], [0.35, 400]], 1500, 0.3); },
  nurikabe: () => { noise(420, 110, 0.5, 0.55, 'lowpass'); cry([[0, 115], [0.2, 150], [0.65, 62]], 430, 0.75); },
  azuki: () => { for (let i = 0; i < 9; i++) noise(3200 + (i % 3) * 700, 2200, 0.035, 0.3, 'bandpass', i * 0.045); cry([[0.05, 360], [0.15, 500], [0.4, 260]], 1100, 0.42); },
  moonface: () => { cry([[0, 540], [0.2, 700], [0.55, 420]], 1500, 0.3); chime(1500, 3); },
  karakasa: () => { noise(1000, 3200, 0.14, 0.35, 'bandpass'); cry([[0, 420], [0.08, 760], [0.2, 520], [0.42, 260]], 1300, 0.42); },
  hinotama: () => { tone(620, 1250, 0.35, 0.08, { vibrato: 40 }); noise(900, 2600, 0.35, 0.16, 'bandpass'); },
  kitsunebi: () => { cry([[0, 820], [0.06, 1250], [0.16, 700]], 2000, 0.4); noise(700, 2200, 0.28, 0.2, 'bandpass', 0.12); },
  kodama: () => { rattle(1050, 4); cry([[0.04, 640], [0.12, 860], [0.3, 520]], 1700, 0.3); },
  yatai: () => { rattle(1500, 5); noise(700, 200, 0.35, 0.4, 'lowpass'); cry([[0, 160], [0.15, 205], [0.5, 85]], 560, 0.6); },
  andon: () => { cry([[0, 260], [0.25, 400], [0.6, 320], [1.15, 120]], 900, 0.7); for (const t of [0, 0.4]) for (const [f, v] of [[523, 0.13], [1244, 0.06]]) tone(f, f * 0.985, 1, v, { type: 'triangle', ...later(t) }); noise(500, 2400, 0.7, 0.2, 'bandpass', 0.3); },
  // folk tales and snacks, as big as a house door
  tokkuri: () => { drip(420, 5, 0.09); cry([[0, 240], [0.15, 340], [0.35, 260], [0.8, 110]], 800, 0.65); },
  tanuki: () => { for (const t of [0, 0.14, 0.34]) tone(150, 70, 0.16, 0.3, { type: 'triangle', ...later(t) }); cry([[0.4, 260], [0.55, 380], [1, 140]], 900, 0.6); }, // pom poko pom
  yukionna: () => { tone(880, 420, 1, 0.09, { vibrato: 35 }); noise(900, 3200, 0.8, 0.18, 'bandpass'); chime(2100, 6); },
  kawataro: () => { cry([[0, 300], [0.08, 460], [0.25, 320], [0.85, 120]], 1000, 0.7); splosh(0.1, 0.45); drip(640, 4); },
  daruma: () => { rattle(800, 5); cry([[0, 200], [0.2, 270], [0.75, 85]], 620, 0.75); noise(500, 120, 0.4, 0.4, 'lowpass', 0.4); },
  fuji: () => { noise(160, 60, 0.9, 0.55, 'lowpass'); cry([[0, 150], [0.3, 210], [1, 70]], 520, 0.75); chime(1900, 4); },
  komainu: () => { cry([[0, 190], [0.12, 310], [0.4, 230], [0.9, 85]], 760, 0.75); for (const [f, v] of [[1320, 0.08], [1980, 0.05]]) tone(f, f * 0.99, 0.7, v, { type: 'triangle', ...later(0.25) }); }, // its bell
  shisa: () => { cry([[0, 230], [0.15, 390], [0.45, 300], [1, 95]], 860, 0.8); rattle(1200, 4); },
  takoyaki: () => { noise(3800, 5200, 0.6, 0.18); for (let i = 0; i < 3; i++) tone(260 + i * 70, 520 + i * 90, 0.13, 0.13, later(i * 0.1)); cry([[0.2, 260], [0.4, 330], [0.9, 110]], 820, 0.6); },
  onigiri: () => { cry([[0, 210], [0.2, 280], [0.8, 90]], 660, 0.72); noise(600, 150, 0.35, 0.45, 'lowpass', 0.35); },
  taiyaki: () => { crumble(4); splosh(0.15, 0.3); cry([[0, 300], [0.12, 420], [0.4, 280], [0.85, 130]], 950, 0.65); },
  ramen: () => { drip(480, 6, 0.08); splosh(0.2, 0.4); cry([[0, 220], [0.25, 310], [0.95, 95]], 760, 0.68); },
  oni: () => { cry([[0, 140], [0.18, 230], [0.55, 180], [1.1, 60]], 560, 0.85); noise(420, 90, 0.5, 0.5, 'lowpass', 0.5); },
  tengu: () => { noise(700, 4200, 0.5, 0.35, 'bandpass'); cry([[0, 360], [0.12, 540], [0.4, 400], [0.9, 150]], 1200, 0.6); },
  nekomata: () => { cry([[0, 420], [0.2, 720], [0.5, 640], [1, 210]], 1400, 0.62); tone(1100, 480, 0.7, 0.06, { vibrato: 50, ...later(0.3) }); },
  kyubi: () => { cry([[0, 520], [0.1, 860], [0.3, 600], [0.9, 220]], 1600, 0.55); noise(700, 2400, 0.6, 0.22, 'bandpass', 0.2); chime(1700, 5); },
  bellmecha: () => { for (const t of [0, 0.35, 0.7]) for (const [f, v] of [[784, 0.16], [1568, 0.08], [2093, 0.05]]) tone(f, f * 0.99, 0.6, v, { type: 'triangle', ...later(t) }); cry([[0.1, 200], [0.4, 260], [1, 80]], 700, 0.6); },
  cakeking: () => { cry([[0, 210], [0.25, 300], [0.5, 240], [1, 85]], 760, 0.8); crumble(6); for (let i = 0; i < 4; i++) tone(500 + i * 120, 900 + i * 150, 0.12, 0.08, later(0.4 + i * 0.09)); },
};

export const sfx = {
  attack: (w: WeaponId) => once(`a-${w}`, 0.05, ATTACK[w]),
  hit: (look: ShotLook) => once(`h-${look}`, 0.06, HIT[look]),
  /** On top of the hit: this weapon is just right. */
  good: () => once('good', 0.09, () => { tone(880, 1760, 0.09, 0.13, { type: 'triangle' }); tone(1319, 2637, 0.1, 0.06, { type: 'triangle', ...later(0.04) }); }),
  /** Instead of the hit: it hardly feels a thing. */
  weak: () => once('weak', 0.09, () => { tone(150, 95, 0.1, 0.2, { type: 'triangle' }); noise(420, 160, 0.08, 0.3, 'lowpass'); }),
  bounce: () => once('bounce', 0.09, () => { tone(300, 860, 0.13, 0.15, { type: 'triangle' }); tone(620, 380, 0.16, 0.08, { type: 'triangle', ...later(0.12) }); }), // boing
  step: () => once('step', 0.3, () => { tone(78, 38, 0.16, 0.2, { type: 'triangle' }); noise(260, 90, 0.1, 0.16, 'lowpass'); }), // a giant
  crouch: () => once('crouch', 0.2, () => { for (let i = 0; i < 4; i++) tone(240 + i * 45, 300 + i * 45, 0.05, 0.08, { type: 'square', ...later(i * 0.12) }); }), // prrrt
  whoosh: () => once('whoosh', 0.1, () => { noise(600, 3800, 0.22, 0.36); tone(320, 900, 0.16, 0.07); }),
  pop: (kind: VisitorKind) => { if (VISITORS[kind].trio) tone(700, 1700, 0.1, 0.12); /* squeak */ tone(200, 700, 0.12, 0.12); noise(1200, 300, 0.18, 0.2, 'lowpass'); once(`p-${kind}`, 0.15, CRY[kind]); once('fade', 0.25, () => fade(kind)); },
  menace: (kind: VisitorKind) => once('menace', 1.2, () => menace(kind)),
  snarl: (kind: VisitorKind) => once('snarl', 0.5, () => snarl(kind)),
  roar,
  finish: () => { lastBlow(); setTimeout(() => sfx.clear(), 1300); },
  guard: (form: FormId) => once(`g-${form}`, 0.1, GUARD[form]),
  parent: () => { tune([392, 523, 659, 784, 1047], 0.09, 0.14); noise(300, 5000, 0.7, 0.16); }, // help is on the way
  tower: (id: 'tower' | 'cannon') => (id === 'tower'
    ? once('tower', 0.08, () => { tone(260, 130, 0.14, 0.1, { type: 'triangle' }); noise(1500, 3500, 0.08, 0.07); })
    : once('cannon', 0.1, () => { tone(130, 45, 0.3, 0.3, { type: 'triangle' }); noise(700, 120, 0.25, 0.4, 'lowpass'); })),
  boom: () => once('boom', 0.1, () => { tone(110, 40, 0.35, 0.28, { type: 'triangle' }); noise(900, 120, 0.4, 0.45, 'lowpass'); }),
  spray: () => once('spray', 0.2, () => noise(5200, 2600, 0.35, 0.14)),
  gate: () => once('gate', 0.08, () => { tone(150, 65, 0.18, 0.32, { type: 'triangle' }); noise(1400, 350, 0.09, 0.4); tone(90, 60, 0.15, 0.15, later(0.09)); }),
  crash: () => { tone(160, 45, 0.4, 0.35, { type: 'triangle' }); noise(2400, 200, 0.45, 0.6, 'lowpass'); tune([1319, 1175, 1319, 1175], 0.09, 0.04); },
  stomp: () => { tone(95, 32, 0.45, 0.5, { type: 'triangle' }); noise(500, 80, 0.35, 0.6, 'lowpass'); },
  splat: () => once('splat', 0.06, () => { noise(1100, 220, 0.16, 0.4, 'lowpass'); tone(240, 90, 0.12, 0.14, { type: 'triangle' }); }),
  waterBalloon: () => once('wb', 0.05, () => { tone(1100, 500, 0.05, 0.1); noise(3800, 700, 0.3, 0.45); noise(700, 250, 0.2, 0.35, 'lowpass'); }),
  special: () => { tune([523, 784, 1047, 1568], 0.06, 0.1); noise(400, 5000, 0.5, 0.2); },
  bubbles: () => { for (let i = 0; i < 9; i++) tone(300 + Math.random() * 500, 900 + Math.random() * 700, 0.14, 0.07, later(i * 0.07)); },
  boss: omen,
  call: () => tune([392, 523, 392], 0.1),
  ring: () => once('ring', 0.15, () => tone(700, 1500, 0.3, 0.06, { vibrato: 60 })),
  coin: () => once('coin', 0.04, () => { tone(988, 988, 0.07, 0.07, { type: 'triangle' }); tone(1319, 1319, 0.18, 0.07, { type: 'triangle', ...later(0.06) }); }),
  milk: () => tune([523, 659, 784], 0.07),
  jump: () => once('jump', 0.1, () => tone(280, 640, 0.2, 0.1)),
  steal: () => once('steal', 0.2, () => tune([784, 659, 523], 0.07, 0.07)),
  bump: () => { tone(340, 150, 0.18, 0.18, { type: 'triangle' }); noise(900, 300, 0.08, 0.25); },
  tap: () => tone(600, 820, 0.07, 0.1),
  no: () => tone(220, 170, 0.12, 0.1, { type: 'triangle' }),
  upgrade: () => tune([523, 659, 784, 1047], 0.08),
  star: (i: number) => tune([[784, 1047], [988, 1319], [1175, 1568, 2093]][i], 0.09, 0.14),
  clear: () => tune([523, 587, 659, 784, 1047]),
  cardTurn: () => { for (let i = 0; i < 5; i++) noise(700 + i * 300, 2600 + i * 500, 0.16, 0.22, 'bandpass', i * 0.13); },
  card: (rarity: Rarity) => {
    if (rarity === 'common') { tune([659, 784, 1047], 0.1); return; }
    tune(rarity === 'rare' ? [523, 784, 1047, 1319, 1568] : [523, 659, 784, 1047, 1319, 1568, 2093, 1568, 2093], 0.09, 0.15);
    noise(3000, 7000, rarity === 'rare' ? 0.5 : 1, 0.14);
    if (rarity === 'legendary') for (let i = 0; i < 8; i++) tone(2093 + Math.random() * 1800, 2093 + Math.random() * 1800, 0.2, 0.04, { type: 'triangle', ...later(0.7 + i * 0.09) });
  },
  boing: () => { tone(420, 980, 0.16, 0.11, { type: 'triangle' }); tone(780, 1560, 0.12, 0.05, later(0.06)); tone(300, 180, 0.09, 0.08, { type: 'triangle', ...later(0.76) }); }, // boing, and down again
  timeout: () => tune([523, 440, 392], 0.2),
  win: () => tune([523, 523, 659, 784, 659, 784, 1047, 1047], 0.13),
};
