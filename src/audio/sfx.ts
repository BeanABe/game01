// Author: Vu Le Minh
// Every sound effect, synthesised on the spot, so the game ships no effect files.
import type { FormId, VisitorKind, WeaponId } from '../config/tuning';
import type { ShotLook } from '../logic/types';
import { audio, cry, noise, tone } from './engine';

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
};
/** What Mom and Dad's weapons sound like when they are used. */
const GUARD: Record<FormId, () => void> = {
  shuttle: () => { noise(700, 2800, 0.12, 0.3); tone(900, 1500, 0.05, 0.1, later(0.06)); },
  sword: () => { noise(1200, 6000, 0.2, 0.4); tone(1400, 2900, 0.16, 0.05, { type: 'triangle' }); },
  laser: () => { tone(1500, 500, 0.24, 0.07, { type: 'square', vibrato: 60 }); tone(750, 250, 0.24, 0.08); },
  pan: () => noise(300, 1400, 0.22, 0.45),
  fire: () => { noise(350, 1600, 0.4, 0.45); tone(130, 260, 0.3, 0.12); },
  ice: () => { noise(3000, 7000, 0.35, 0.2); tone(1200, 2400, 0.25, 0.06, { type: 'triangle' }); },
};
/** Ice falling to pieces. */
function chime(top: number, n: number) {
  for (let i = 0; i < n; i++) tone(top - i * 130, top - i * 130 - 60, 0.16, 0.05, { type: 'triangle', ...later(0.08 + i * 0.07) });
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
};

export const sfx = {
  attack: (w: WeaponId) => once(`a-${w}`, 0.05, ATTACK[w]),
  hit: (look: ShotLook) => once(`h-${look}`, 0.06, HIT[look]),
  pop: (kind: VisitorKind) => { tone(200, 700, 0.12, 0.12); noise(1200, 300, 0.18, 0.2, 'lowpass'); once(`p-${kind}`, 0.15, CRY[kind]); },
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
  boss: () => { tune([147, 139, 131, 98], 0.24, 0.3); noise(200, 90, 1, 0.35, 'lowpass'); },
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
  timeout: () => tune([523, 440, 392], 0.2),
  win: () => tune([523, 523, 659, 784, 659, 784, 1047, 1047], 0.13),
};
