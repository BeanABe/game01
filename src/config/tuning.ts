// Author: Vu Le Minh
// Every gameplay number lives here. Distances are in yard tiles, times in seconds.

export type EnemyKind = 'dog' | 'cat' | 'thief' | 'dizzy' | 'thug' | 'alien' | 'zombie'
  | 'frostling' | 'imp' | 'fox' | 'penguin' | 'spirit' | 'bear' // these six live in the snow
  | 'pencil' | 'eraser' | 'notebook' | 'gluestick' | 'scissors' | 'paperplane' | 'schoolbag' | 'painttube' | 'setsquare' | 'chalkboard' // at school
  | 'donut' | 'cookie' | 'cupcake' | 'gummybear' | 'pudding' | 'macaron' | 'lollipop' | 'croissant' | 'cottoncandy' | 'waffle' // in the sweet shop
  | 'kappa' | 'rainboy' | 'terubozu' | 'kasa' | 'toad' | 'amabie' | 'sawagani' | 'umibozu' | 'namazu' | 'shizuku' // water spirits of the rainy day
  | 'chochin' | 'getas' | 'nurikabe' | 'azuki' | 'moonface' | 'karakasa' | 'hinotama' | 'kitsunebi' | 'kodama' | 'yatai'; // spirits of the evening festival
export type BossKind = 'slime' | 'trash' | 'pumpkin' | 'ufo' | 'robot' | 'frostking' | 'snowman' | 'yeti' | 'golem' | 'snowbot' | 'bellmecha' | 'cakeking' | 'aquadragon' | 'andon'
  | 'kawataro' | 'tanuki' | 'tokkuri' | 'yukionna' | 'daruma' | 'fuji' | 'komainu' | 'shisa'
  | 'takoyaki' | 'taiyaki' | 'onigiri' | 'ramen' | 'oni' | 'tengu' | 'nekomata' | 'kyubi';
export type VisitorKind = EnemyKind | BossKind | 'jelly' | 'balloon'; // jelly = the slime's little helpers; balloon = bonus round
export type WeaponId = 'blaster' | 'radish' | 'tomato' | 'bow' | 'bat' | 'marble' | 'bubble';
export type BuildingId = 'house' | 'lamp' | 'sprinkler' | 'tower' | 'cannon';
export type UpgradeId = 'weapon' | BuildingId; // "weapon" = the one in hand

export const YARD = {
  size: 7.5,
  margin: 0.45, // how close kids may get to the fence
  gate: { x: 2.3, y: 7.5 },
  house: { x: 3.5, y: 4.9 }, // the house fills the back corner from (0,0) to here
  porch: { x: 4, y: 3.4 }, // where thieves look for the piggy bank
} as const;

/** Where helpers stand at first. The player can carry them anywhere on the grass. */
export const SPOTS = {
  lamp: { x: 0.8, y: 6.8 },
  lamp2: { x: 6.9, y: 6.9 },
  sprinkler: { x: 4.4, y: 6.7 },
  tower: { x: 6.7, y: 1.5 },
  cannon: { x: 6.6, y: 4.6 },
} as const;
export type SpotId = keyof typeof SPOTS;
export const SPOT_OWNER = { lamp: 'lamp', lamp2: 'lamp', sprinkler: 'sprinkler', tower: 'tower', cannon: 'cannon' } as const satisfies Record<SpotId, BuildingId>;
export const SPOT_GAP = 0.9; // room between two helpers

export const KID = {
  speed: 3.3,
  restTime: 4,
  bumpGrace: 2, // no second bump for this long
  pickupRadius: 0.5,
  magnetRadius: 1.3,
  slowFactor: 0.45, // after an alien ring
  slowTime: 2,
} as const;

export const COMPANION = {
  fireRateFactor: 0.5,
  personalSpace: 1.1,
  seekCalm: 9, // how far it walks for a treat when nothing is urgent
  seekBusy: 1.8,
  post: { x: 4.6, y: 5.6 }, // where it waits when there is nothing to do
  milkCooldown: 20,
  milkHeal: 2,
} as const;

export interface Weapon {
  type: 'shot' | 'melee';
  damage: number; // 1 = one basic water shot
  rate: number; // attacks per second
  range: number;
  speed: number; // flight speed of shots
  push: number;
  hitRadius?: number;
  splash?: number; // hurts everyone this close to the hit
  stun?: number;
  slow?: number; // slows and makes dizzy
  bounce?: number; // jumps to this many more enemies
}

export const WEAPONS: Record<WeaponId, Weapon> = {
  blaster: { type: 'shot', damage: 1, rate: 3, range: 5.2, speed: 9, push: 2 },
  tomato: { type: 'shot', damage: 2.2, rate: 1.5, range: 5, speed: 8.5, push: 1, splash: 1.1, stun: 0.9 },
  bat: { type: 'melee', damage: 2.8, rate: 2.2, range: 1.7, speed: 0, push: 5 },
  marble: { type: 'shot', damage: 0.65, rate: 6, range: 5, speed: 11, push: 1, bounce: 1 },
  bow: { type: 'shot', damage: 2.1, rate: 1, range: 6.5, speed: 14, push: 3 },
  bubble: { type: 'shot', damage: 0.8, rate: 2.4, range: 4.5, speed: 4.5, push: 0, hitRadius: 0.8, slow: 2.5 },
  radish: { type: 'melee', damage: 4, rate: 1.3, range: 2.1, speed: 0, push: 7 },
};
export const WEAPON_IDS = Object.keys(WEAPONS) as WeaponId[]; // also the order they are found in
export const WEAPON_TOP = 3;
export const weaponPower = (level: number) => 1 + level * 0.5;
export const HIT_RADIUS = 0.6;

export const TOWERS = {
  // One entry per level; level 0 = not built.
  sprinkler: { radius: 3, damage: [0, 0.6, 1, 1.4], interval: [0, 1.4, 1.1, 0.8] },
  tower: { range: 8, damage: [0, 2, 2.6, 3.2], interval: [0, 1.7, 1.3, 0.9] },
  cannon: { range: 7.5, damage: [0, 2.5, 3.5, 5], interval: [0, 3, 2.6, 2.2], splash: 1.4 },
  lamp: { radius: [0, 2, 2.6, 3.2], slow: [1, 0.8, 0.7, 0.6], rangeBonus: 1.2 },
} as const;

export const HOUSE_HEARTS = 3; // extra fence hearts per house level
export const BREAK_REPAIR = 2; // fence hearts mended after each wave

/** Seven kinds of character. The group decides how a visitor behaves and which weapon fits. */
export type Group = 'giant' | 'jumper' | 'rammer' | 'thief' | 'flyer' | 'thrower' | 'swarm';

export interface EnemyDef {
  group?: Group; // bosses and balloons have none
  hits: number; // basic water shots needed
  speed: number;
  coins: number;
  /** ram: bump the fence; sneak: climb in, steal, run; hover: fly in and shoot slow rings;
   *  jump: leap over the fence and pounce on the kids; lob: stay outside and throw */
  style: 'ram' | 'sneak' | 'hover' | 'jump' | 'lob' | 'boss' | 'drift';
  power: number; // fence hearts per bump, or coins a thief can carry
  every?: number; // seconds between two bumps
  gate?: true; // always goes for the gate
  small?: true; // drops nothing special
  trio?: true; // one entry of a wave brings three, and the three count as one visitor
  sways?: true; // walks in a zigzag
  lobs?: 'snowball' | 'paint' | 'cream' | 'water' | 'beans'; // what a thrower throws
  lucky?: true; // often drops the magic wand
}

export const GROUPS: Record<Group, EnemyDef> = {
  giant: { hits: 28, speed: 0.65, coins: 7, style: 'ram', power: 1, every: 3, gate: true },
  jumper: { hits: 4, speed: 2.4, coins: 2, style: 'jump', power: 0 },
  rammer: { hits: 7, speed: 1.5, coins: 3, style: 'ram', power: 2, every: 2.2 },
  thief: { hits: 6, speed: 1.3, coins: 4, style: 'sneak', power: 6 },
  flyer: { hits: 8, speed: 1.2, coins: 5, style: 'hover', power: 0 },
  thrower: { hits: 5, speed: 1, coins: 3, style: 'lob', power: 0 },
  swarm: { hits: 2, speed: 1.7, coins: 1, style: 'ram', power: 1, every: 5, small: true, trio: true },
};
export const GROUP_IDS = Object.keys(GROUPS) as Group[];

/** One visitor of a group, and what is special about it: up to 20% more or less health and speed. */
const one = (group: Group, own: Partial<EnemyDef> = {}): EnemyDef & { group: Group } => ({ ...GROUPS[group], ...own, group });

export const ENEMIES: Record<EnemyKind, EnemyDef & { group: Group }> = {
  // Home Garden
  dog: one('rammer', { hits: 6, speed: 1.7, gate: true }),
  dizzy: one('rammer', { hits: 8, speed: 1.3, sways: true }),
  cat: one('jumper'),
  thief: one('thief'),
  thug: one('giant'),
  alien: one('flyer', { hits: 9, speed: 1.1, lucky: true }),
  zombie: one('swarm', { hits: 2.4, speed: 1.4 }),
  // Snowy Day
  bear: one('giant', { hits: 30, speed: 0.7 }),
  fox: one('jumper', { speed: 2.6, sways: true }),
  penguin: one('thief', { hits: 7, speed: 1.2 }),
  spirit: one('flyer', { hits: 9, speed: 1.1, lucky: true }),
  imp: one('thrower', { speed: 1.1, lobs: 'snowball' }),
  frostling: one('swarm'),
  // School Yard
  schoolbag: one('giant', { hits: 24, speed: 0.75 }),
  chalkboard: one('giant', { hits: 32, speed: 0.6 }),
  scissors: one('jumper'),
  notebook: one('rammer', { speed: 1.4, sways: true }),
  gluestick: one('rammer', { hits: 8.4, speed: 1.2 }),
  eraser: one('thief', { hits: 7, speed: 1.1 }),
  setsquare: one('thief'),
  paperplane: one('flyer', { hits: 7, speed: 1.4, lucky: true }),
  painttube: one('thrower', { lobs: 'paint' }),
  pencil: one('swarm', { speed: 1.9 }),
  // Sweet Shop
  waffle: one('giant', { hits: 31, speed: 0.6 }),
  pudding: one('giant', { hits: 24, speed: 0.7 }),
  gummybear: one('jumper', { hits: 4.5, speed: 2.2 }),
  donut: one('rammer', { hits: 6, speed: 1.7, gate: true }),
  macaron: one('rammer', { sways: true }),
  croissant: one('rammer', { hits: 8, speed: 1.3, sways: true }),
  lollipop: one('thief'),
  cottoncandy: one('flyer', { hits: 9, speed: 1.1, lucky: true }),
  cupcake: one('thrower', { lobs: 'cream' }),
  cookie: one('swarm', { hits: 2.4, speed: 1.6 }),
  // Rainy Day
  umibozu: one('giant', { hits: 26, speed: 0.7 }),
  namazu: one('giant', { hits: 31, speed: 0.6 }),
  kasa: one('jumper', { speed: 2.2 }),
  rainboy: one('rammer', { hits: 6 }),
  sawagani: one('rammer', { hits: 8, speed: 1.3, sways: true }),
  kappa: one('thief'),
  terubozu: one('flyer', { hits: 9, speed: 1.1, lucky: true }),
  amabie: one('flyer', { hits: 7, speed: 1.4 }),
  toad: one('thrower', { lobs: 'water' }),
  shizuku: one('swarm', { speed: 1.9 }),
  // Evening Park
  nurikabe: one('giant', { hits: 33, speed: 0.55 }),
  yatai: one('giant', { hits: 24, speed: 0.75 }),
  kitsunebi: one('jumper', { hits: 3.5, speed: 2.6 }),
  getas: one('rammer', { sways: true }),
  kodama: one('rammer', { hits: 8, speed: 1.3 }),
  karakasa: one('thief'),
  moonface: one('flyer'),
  hinotama: one('flyer', { hits: 9, speed: 1.1, lucky: true }),
  azuki: one('thrower', { lobs: 'beans' }),
  chochin: one('swarm'),
};

/** toss: things fall on marked spots; stomp: shakes the fence; charge: runs in a straight line;
 *  rings: slowing rings all around; call: more visitors come */
export type BossAct = 'toss' | 'stomp' | 'charge' | 'rings' | 'call';
export interface BossDef extends EnemyDef {
  size: number; // added to every hit and bump distance
  acts: readonly BossAct[];
  calls: readonly VisitorKind[];
  throws: 'peel' | 'fish' | 'snowball' | 'icicle' | 'paint' | 'cream' | 'water' | 'soup' | 'flame';
  splits?: true; // little ones hop out of it twice
}

/** Shots needed by whichever boss closes wave 1, 2, ... */
export const BOSS_HITS: readonly number[] = [
  60, 135, 230, 300, 440,
];

/** Bosses share BOSS_HITS, so any of them can close any wave. */
export const BOSSES: Record<BossKind, BossDef> = {
  slime: { hits: BOSS_HITS[0], speed: 1.5, coins: 5, style: 'ram', power: 1, every: 4.5, size: 0.55, acts: [], calls: ['jelly', 'jelly'], throws: 'peel', splits: true },
  trash: { hits: BOSS_HITS[0], speed: 1.1, coins: 6, style: 'boss', power: 1, size: 0.5, acts: ['toss', 'toss', 'stomp'], calls: [], throws: 'peel' },
  pumpkin: { hits: BOSS_HITS[0], speed: 1.2, coins: 7, style: 'boss', power: 1, size: 0.55, acts: ['charge', 'charge', 'stomp'], calls: [], throws: 'peel' },
  ufo: { hits: BOSS_HITS[0], speed: 1.3, coins: 8, style: 'boss', power: 1, size: 0.6, acts: ['rings', 'call', 'stomp'], calls: ['dog', 'alien'], throws: 'peel' },
  robot: { hits: BOSS_HITS[0], speed: 1.2, coins: 10, style: 'boss', power: 1, size: 0.65, acts: ['toss', 'charge', 'stomp', 'call', 'toss'], calls: ['cat', 'cat'], throws: 'fish' },
  frostking: { hits: BOSS_HITS[0], speed: 1.5, coins: 5, style: 'ram', power: 1, every: 4.5, size: 0.55, acts: [], calls: ['frostling', 'frostling'], throws: 'snowball', splits: true },
  snowman: { hits: BOSS_HITS[0], speed: 1, coins: 6, style: 'boss', power: 1, size: 0.5, acts: ['toss', 'toss', 'stomp'], calls: [], throws: 'snowball' },
  yeti: { hits: BOSS_HITS[0], speed: 1.4, coins: 7, style: 'boss', power: 1, size: 0.5, acts: ['charge', 'stomp', 'charge'], calls: [], throws: 'snowball' },
  golem: { hits: BOSS_HITS[0], speed: 1, coins: 8, style: 'boss', power: 1, size: 0.6, acts: ['toss', 'rings', 'stomp'], calls: [], throws: 'icicle' },
  snowbot: { hits: BOSS_HITS[0], speed: 1.2, coins: 10, style: 'boss', power: 1, size: 0.6, acts: ['rings', 'charge', 'toss', 'call', 'stomp'], calls: ['fox', 'frostling'], throws: 'snowball' },
  bellmecha: { hits: BOSS_HITS[0], speed: 1.2, coins: 10, style: 'boss', power: 1, size: 0.65, acts: ['rings', 'charge', 'stomp', 'call', 'toss'], calls: ['pencil', 'scissors'], throws: 'paint' },
  cakeking: { hits: BOSS_HITS[0], speed: 1, coins: 10, style: 'boss', power: 1, size: 0.65, acts: ['toss', 'stomp', 'call', 'toss', 'rings'], calls: ['donut', 'cupcake'], throws: 'cream' },
  aquadragon: { hits: BOSS_HITS[0], speed: 1.1, coins: 10, style: 'boss', power: 1, size: 0.65, acts: ['toss', 'rings', 'charge', 'call', 'stomp'], calls: ['shizuku', 'toad'], throws: 'water' },
  andon: { hits: BOSS_HITS[0], speed: 1.1, coins: 10, style: 'boss', power: 1, size: 0.65, acts: ['rings', 'toss', 'call', 'charge', 'stomp'], calls: ['chochin', 'kitsunebi'], throws: 'flame' },
  // the river in the rain
  tokkuri: { hits: BOSS_HITS[0], speed: 1.1, coins: 6, style: 'boss', power: 1, size: 0.5, acts: ['toss', 'toss', 'stomp'], calls: [], throws: 'water' },
  tanuki: { hits: BOSS_HITS[0], speed: 1.3, coins: 7, style: 'boss', power: 1, size: 0.55, acts: ['charge', 'stomp', 'charge'], calls: [], throws: 'peel' },
  kawataro: { hits: BOSS_HITS[0], speed: 1.2, coins: 8, style: 'boss', power: 1, size: 0.55, acts: ['toss', 'charge', 'call'], calls: ['kappa', 'shizuku'], throws: 'fish' },
  yukionna: { hits: BOSS_HITS[0], speed: 1.1, coins: 8, style: 'boss', power: 1, size: 0.5, acts: ['rings', 'toss', 'stomp'], calls: [], throws: 'icicle' },
  // lucky charms and guardians at the school gate
  daruma: { hits: BOSS_HITS[0], speed: 1.2, coins: 6, style: 'boss', power: 1, size: 0.55, acts: ['charge', 'charge', 'stomp'], calls: [], throws: 'paint' },
  fuji: { hits: BOSS_HITS[0], speed: 1, coins: 7, style: 'boss', power: 1, size: 0.6, acts: ['stomp', 'toss', 'stomp'], calls: [], throws: 'snowball' },
  komainu: { hits: BOSS_HITS[0], speed: 1.4, coins: 8, style: 'boss', power: 1, size: 0.6, acts: ['charge', 'rings', 'charge'], calls: [], throws: 'paint' },
  shisa: { hits: BOSS_HITS[0], speed: 1.3, coins: 9, style: 'boss', power: 1, size: 0.6, acts: ['rings', 'charge', 'call'], calls: ['notebook', 'pencil'], throws: 'paint' },
  // the snack stand of the sweet shop
  takoyaki: { hits: BOSS_HITS[0], speed: 1.2, coins: 6, style: 'boss', power: 1, size: 0.55, acts: ['charge', 'charge', 'toss'], calls: [], throws: 'cream' },
  onigiri: { hits: BOSS_HITS[0], speed: 1.1, coins: 7, style: 'boss', power: 1, size: 0.55, acts: ['stomp', 'toss', 'stomp'], calls: [], throws: 'cream' },
  taiyaki: { hits: BOSS_HITS[0], speed: 1.3, coins: 8, style: 'boss', power: 1, size: 0.55, acts: ['charge', 'toss', 'call'], calls: ['gummybear', 'donut'], throws: 'cream' },
  ramen: { hits: BOSS_HITS[0], speed: 1, coins: 9, style: 'boss', power: 1, size: 0.6, acts: ['toss', 'rings', 'stomp'], calls: [], throws: 'soup' },
  // legends of the evening
  oni: { hits: BOSS_HITS[0], speed: 1.2, coins: 6, style: 'boss', power: 1, size: 0.6, acts: ['stomp', 'charge', 'stomp'], calls: [], throws: 'flame' },
  tengu: { hits: BOSS_HITS[0], speed: 1.3, coins: 7, style: 'boss', power: 1, size: 0.55, acts: ['rings', 'toss', 'stomp'], calls: [], throws: 'flame' },
  nekomata: { hits: BOSS_HITS[0], speed: 1.4, coins: 8, style: 'boss', power: 1, size: 0.6, acts: ['charge', 'call', 'toss'], calls: ['hinotama', 'chochin'], throws: 'fish' },
  kyubi: { hits: BOSS_HITS[0], speed: 1.3, coins: 9, style: 'boss', power: 1, size: 0.6, acts: ['toss', 'rings', 'call', 'stomp'], calls: ['kitsunebi', 'hinotama'], throws: 'flame' },
};
export const BOSS_KINDS = Object.keys(BOSSES) as BossKind[];

export const VISITORS: Record<VisitorKind, EnemyDef> = {
  ...ENEMIES, ...BOSSES,
  jelly: { group: 'swarm', hits: 3, speed: 1.4, coins: 1, style: 'ram', power: 1, every: 5, small: true },
  balloon: { hits: 0.5, speed: 1.7, coins: 2, style: 'drift', power: 0 },
};

export const BOSS = {
  enterDelay: 3.4, // time to read its name; meanwhile a sign shows where it will come
  door: 2.3, // how far in front of the gate it turns up
  mend: 2, // fence hearts mended just before it comes
  warn: 1.2, // seconds between the mark on the ground and the bang
  pause: 1.6,
  angryPace: 1.6, // moves come faster below half health
  chargeSpeed: 6.5,
  dizzyTime: 2.6, // after running into the fence
  dizzyDamage: 1.5, // hits count more meanwhile
} as const;

export const ENEMY = {
  spawnDistance: 6.5,
  climbTime: 0.7,
  stealTime: 1.2,
  bumpRadius: 0.6,
  ringEvery: 3.2,
  ringSpeed: 2.6,
  ringRange: 5,
  giantPush: 0.2, // how far a giant slides, compared with the others
} as const;

/** Cat, fox and friends. */
export const JUMPER = {
  leapTime: 0.4, // over the fence
  near: 1.8, // crouches this close to a kid
  crouch: 0.6, // the kid sees it coming
  speed: 7,
  far: 2.2, // longest pounce
  radius: 0.6, // a kid this close to it loses a heart
  rest: 1.2,
} as const;

/** They stay out of reach of the bat and the radish. */
export const THROWER = {
  stand: 2.5, // tiles outside the fence
  first: 1.6,
  every: 3.2,
  r: 0.7, timer: 1.4, // the red mark
} as const;

/** How much a weapon counts. Only one factor applies to a hit, see src/logic/fit.ts. */
export const FIT = {
  good: 1.5, bad: 0.5,
  bowNear: 1.5, bowNearFactor: 0.2, // arrows need room to fly
  against: {
    tomato: { swarm: 1.5, thrower: 1.5, jumper: 0.5 },
    bat: { flyer: 0.5, giant: 0.5 },
    marble: { swarm: 1.5, jumper: 1.5, giant: 0.5 },
    bow: { flyer: 1.5, thrower: 1.5 },
    radish: { giant: 1.5, flyer: 0.5, jumper: 1 },
  } as Partial<Record<WeaponId, Partial<Record<Group, number>>>>,
} as const;

/** What a weapon does besides damage. */
export const TRICKS = {
  hush: 3, // a tomato keeps a thrower from throwing
  fling: { out: 1.5, time: 0.35, dizzy: 1 }, // the bat sends jumpers and thieves back over the fence
  bubble: { hold: 1.5, pause: 3 }, // the bubble gun holds them, but not without end
} as const;

export const ITEM = {
  energyTime: 7,
  energyRate: 1.8,
  dazzle: 3.5, // the magic wand stops everyone for this long
  dropChance: { milk: 0.15, energy: 0.1, gift: 0.04, wand: 0.03 },
  weaponAtPop: 3, // the third visitor popped in every wave drops a new weapon
} as const;

/** What a game starts with. */
export const RULES = {
  fenceHearts: 6, kidHearts: 4,
  spawnEvery: 2.9, // seconds between visitors
  extra: 0.4, // visitors added to each wave, as a share of its list
} as const;

/** Each Time Out makes the next try a little easier. */
export const RETRY = { softer: 0.85, floor: 0.55 } as const;

export const WAVES: readonly (readonly EnemyKind[])[] = [
  ['dog', 'cat', 'thief', 'dog', 'dizzy', 'cat', 'thief'],
  ['dizzy', 'cat', 'zombie', 'thief', 'dog', 'alien', 'dizzy', 'cat'],
  ['thief', 'dog', 'zombie', 'thug', 'cat', 'dizzy', 'alien', 'zombie'],
  ['alien', 'zombie', 'cat', 'zombie', 'thief', 'alien', 'dog', 'zombie', 'thug'],
  ['zombie', 'thief', 'alien', 'thug', 'cat', 'dizzy', 'zombie', 'dog', 'alien', 'thief', 'thug'],
];

// Price of the next level, in coins.
export const COST: Record<UpgradeId, readonly number[]> = {
  weapon: [12, 22, 34],
  house: [22, 40],
  lamp: [12, 22, 32],
  sprinkler: [14, 24, 36],
  tower: [20, 32, 46],
  cannon: [24, 36, 50],
};

/** From level 2 on, each of these grows in one of two directions. The choice is final for that game. */
export type PathId = 'lamp' | 'sprinkler' | 'tower' | 'cannon';
export const PATHS = {
  lamp: { wide: 1.35, healEvery: 7 }, // a wider light, or one that heals kids standing in it
  sprinkler: { wide: 1.35, slow: 2 }, // reaches further, or icy water
  tower: { arrows: 2, giant: 1.9 }, // two arrows at once, or one giant arrow
  cannon: { wide: 1.55, stun: 1.3 }, // a huge cloud, or one that makes visitors sneeze
} as const;
export const isPath = (id: string): id is PathId => id in PATHS;

// ---- outfits

/** charge: special move fills faster; fast: runs faster; dry: never slowed; rest: short breaks;
 *  quick: attacks faster; magnet: treats fly over from further away; heart: one more heart */
export type Perk = 'charge' | 'fast' | 'dry' | 'rest' | 'quick' | 'magnet' | 'heart';
export const OUTFITS: Record<string, Perk> = {
  'bean-1': 'charge', 'bean-2': 'fast', 'bean-3': 'dry', 'bean-4': 'rest', 'bean-5': 'quick',
  'be-1': 'charge', 'be-2': 'fast', 'be-3': 'magnet', 'be-4': 'dry', 'be-5': 'heart',
};
export const PERK = { charge: 1.4, fast: 1.15, rest: 0.4, quick: 1.15, magnet: 2, heart: 1 } as const;

// ---- special moves

export const SPECIAL = {
  fillTime: 42, // seconds to fill the meter by itself
  perPop: 0.07,
  companionFill: 0.6,
  balloons: 6, // Bean: water balloons rain on visitors
  balloonRadius: 1.15,
  balloonDamage: [3, 5, 8, 10, 12], // per wave
  bubbleRange: 5, // Be: visitors float in bubbles
  bubbleTime: 3.2,
  bubbleDamage: [4, 7, 12, 16, 20],
  teamDistance: 2.2, // both kids this close: both moves at once, and the fence is mended
  teamMend: 2,
} as const;

// ---- Mom and Dad, and the two teachers who come instead of them in the School Yard

export type ParentId = 'dad' | 'mom' | 'sir' | 'miss';
/** Mom and Dad come in one of three outfits, a teacher with one of two weapons, picked by luck. The name is also the name of the weapon. */
export type FormId = 'shuttle' | 'sword' | 'laser' | 'pan' | 'fire' | 'ice' | 'slugger' | 'squirter' | 'ruler' | 'chalk';
export const GUARDIAN = {
  fillTime: 110, // seconds for the family meter to fill by itself
  perPop: 0.06,
  perSlip: 0.06, // every lost fence heart brings Mom and Dad closer
  enter: 0.8,
  stay: 7,
  roam: 3.4, // how far beyond the fence they run
  lowest: 14.6,
  blows: 2, // then on to the next visitor
  idleClock: 0.3, // time passes slowly while there is nobody to chase
  power: [2.2, 3, 5, 6.5, 9], // per wave
  landRadius: 2.6, landPush: 7, landStun: 0.8,
  beamWidth: 0.6,
  burnEvery: 0.5,
} as const;

export interface Form {
  who: ParentId;
  style: 'shot' | 'melee' | 'beam';
  every: number; // seconds between attacks
  power: number; // times GUARDIAN.power
  range: number;
  near: number; // the distance they like to fight from
  speed: number; // how fast the parent runs
  push: number;
  stun: number;
  bossStun: number;
  slow: number;
  time: number; // how long the effect shows
  burn: number; // extra damage every burnEvery, times GUARDIAN.power
  shotSpeed?: number;
  splash?: number;
  bounce?: number;
}
export const FORMS: Record<FormId, Form> = {
  shuttle: { who: 'dad', style: 'shot', every: 0.5, power: 0.8, range: 8, near: 1.6, speed: 6, push: 7, stun: 1, bossStun: 0, slow: 0, time: 1, burn: 0, shotSpeed: 13, bounce: 2 },
  sword: { who: 'dad', style: 'melee', every: 0.65, power: 0.8, range: 2, near: 1.1, speed: 9, push: 3, stun: 1.2, bossStun: 0.2, slow: 0, time: 1.2, burn: 0 },
  laser: { who: 'dad', style: 'beam', every: 0.3, power: 0.45, range: 8.5, near: 1.8, speed: 5.5, push: 0.5, stun: 0, bossStun: 0, slow: 2.5, time: 2.5, burn: 0 },
  pan: { who: 'mom', style: 'melee', every: 0.8, power: 0.95, range: 1.9, near: 1, speed: 8.5, push: 1.5, stun: 1.6, bossStun: 0.4, slow: 0, time: 1.6, burn: 0 },
  fire: { who: 'mom', style: 'shot', every: 0.75, power: 0.7, range: 7, near: 1.7, speed: 5.5, push: 2, stun: 0, bossStun: 0, slow: 0, time: 3, burn: 0.12, shotSpeed: 8, splash: 1.3 },
  ice: { who: 'mom', style: 'shot', every: 0.85, power: 0.9, range: 7, near: 1.5, speed: 5.5, push: 0, stun: 2.6, bossStun: 0.5, slow: 3.5, time: 2.6, burn: 0, shotSpeed: 9, splash: 1.5 },
  slugger: { who: 'sir', style: 'melee', every: 0.7, power: 0.85, range: 2.1, near: 1.1, speed: 8.5, push: 9, stun: 1, bossStun: 0.3, slow: 0, time: 1, burn: 0 },
  squirter: { who: 'sir', style: 'shot', every: 0.24, power: 0.36, range: 8, near: 1.8, speed: 6, push: 2.5, stun: 0, bossStun: 0, slow: 2.5, time: 2.5, burn: 0, shotSpeed: 14 },
  ruler: { who: 'miss', style: 'melee', every: 0.7, power: 0.8, range: 2.3, near: 1.2, speed: 8.5, push: 1.5, stun: 1.8, bossStun: 0.4, slow: 0, time: 1.8, burn: 0 },
  chalk: { who: 'miss', style: 'shot', every: 0.4, power: 0.65, range: 8, near: 1.7, speed: 6, push: 2, stun: 0.7, bossStun: 0, slow: 2, time: 2, burn: 0, shotSpeed: 12, bounce: 2 },
};
export const FORM_IDS = Object.keys(FORMS) as FormId[];

// ---- stars, treats between waves

/** One star for finishing a wave, one for a strong fence, one for using the special move. */
/** Reward cards: how often each kind comes out of a present, in percent. */
export const RARITIES = ['common', 'rare', 'legendary'] as const;
export type Rarity = (typeof RARITIES)[number];
export const CARD_ODDS: Record<Rarity, number> = { common: 60, rare: 30, legendary: 10 };

export const STARS = { fenceLoss: 2 } as const; // most fence hearts lost for the fence star

export type BonusKind = 'coins' | 'balloons';
export const BONUS = {
  after: { 1: 'coins', 3: 'balloons' } as Partial<Record<number, BonusKind>>, // after the 2nd and the 4th wave
  time: 10,
  coinEvery: 0.45,
  coinFall: 0.9,
  coinStay: 2.6,
  balloonEvery: 0.85,
} as const;

// ---- places

export type PlaceId = 'garden' | 'rain' | 'snow' | 'school' | 'sweets' | 'park';
export interface Place {
  stars: number; // total stars needed to open it
  waves: readonly (readonly EnemyKind[])[];
  bosses: readonly BossKind[];
  water: number; // strength of water weapons and the sprinkler
  foeSpeed: number;
  push: number; // how far visitors slide when hit
  coins: number; // chance of an extra coin per visitor
  helpers?: readonly [ParentId, ParentId]; // who can be called; Dad and Mom if not said
}

const LETTERS: Record<string, EnemyKind> = { d: 'dog', c: 'cat', t: 'thief', y: 'dizzy', g: 'thug', a: 'alien', z: 'zombie', l: 'frostling', i: 'imp', f: 'fox', p: 'penguin', s: 'spirit', b: 'bear' };
const CLASS: Record<string, EnemyKind> = { p: 'pencil', e: 'eraser', n: 'notebook', g: 'gluestick', s: 'scissors', a: 'paperplane', b: 'schoolbag', t: 'painttube', q: 'setsquare', c: 'chalkboard' };
const SWEETS: Record<string, EnemyKind> = { d: 'donut', k: 'cookie', c: 'cupcake', g: 'gummybear', p: 'pudding', m: 'macaron', l: 'lollipop', r: 'croissant', a: 'cottoncandy', w: 'waffle' };
const RAIN: Record<string, EnemyKind> = { k: 'kappa', r: 'rainboy', t: 'terubozu', u: 'kasa', f: 'toad', a: 'amabie', c: 'sawagani', b: 'umibozu', n: 'namazu', s: 'shizuku' };
const EVENING: Record<string, EnemyKind> = { c: 'chochin', g: 'getas', n: 'nurikabe', a: 'azuki', m: 'moonface', k: 'karakasa', h: 'hinotama', f: 'kitsunebi', l: 'kodama', y: 'yatai' };
const from = (letters: Record<string, EnemyKind>, ...waves: string[]) => waves.map((w) => [...w].map((l) => letters[l]));
const list = (...waves: string[]) => from(LETTERS, ...waves);

export const PLACES: Record<PlaceId, Place> = {
  garden: {
    stars: 0, waves: WAVES, bosses: ['slime', 'trash', 'pumpkin', 'ufo', 'robot'], water: 1, foeSpeed: 1, push: 1, coins: 0,
  },
  rain: {
    stars: 5, waves: from(RAIN, 'rukcsru', 'fcsturbk', 'nkrbufas', 'tbsfckrun', 'nbktfscaurn'), bosses: ['tokkuri', 'tanuki', 'yukionna', 'kawataro', 'aquadragon'],
    water: 1.3, foeSpeed: 1.08, push: 1, coins: 0,
  },
  snow: {
    stars: 12, waves: list('lipfilp', 'iplsfilp', 'pilbfslp', 'sipblfsib', 'bipslfbispl'), bosses: ['frostking', 'snowman', 'yeti', 'golem', 'snowbot'],
    water: 1, foeSpeed: 0.9, push: 2.2, coins: 0,
  },
  school: {
    stars: 20, waves: from(CLASS, 'pesnqpe', 'tpsagneq', 'sbpgtqan', 'agcstnpbe', 'cgtabsqpnce'), bosses: ['daruma', 'fuji', 'komainu', 'shisa', 'bellmecha'],
    water: 1, foeSpeed: 1, push: 1, coins: 0.4, helpers: ['sir', 'miss'],
  },
  sweets: {
    stars: 25, waves: from(SWEETS, 'dkgmldk', 'cdgapmrl', 'gwdpclam', 'apwgcrdlk', 'wpcagmlrdkw'), bosses: ['takoyaki', 'onigiri', 'taiyaki', 'ramen', 'cakeking'],
    water: 1.15, foeSpeed: 1, push: 1.1, coins: 0.2,
  },
  park: {
    stars: 30, waves: from(EVENING, 'cfglckf', 'lkahcgfm', 'ngfmackl', 'mhylafgkc', 'ynahmfgkclh'), bosses: ['oni', 'tengu', 'nekomata', 'kyubi', 'andon'],
    water: 1, foeSpeed: 1, push: 1, coins: 0.2,
  },
};
/** Everybody who can come to a place, bosses and their little helpers included. */
export const castOf = (id: PlaceId): VisitorKind[] => {
  const { waves, bosses } = PLACES[id];
  return [...new Set<VisitorKind>([...waves.flat(), ...bosses.flatMap((b) => BOSSES[b].calls), ...bosses])];
};
export const helpersOf = (id: PlaceId) => PLACES[id].helpers ?? (['dad', 'mom'] as const);
export const PLACE_IDS = Object.keys(PLACES) as PlaceId[];

/** Garden decorations and the total stars that bring them. */
export const DECOR = { sakura: 0, pond: 3, lantern: 6, shrine: 10, kennel: 25, rocket: 50 } as const;
export type DecorId = keyof typeof DECOR;
