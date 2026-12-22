// Author: Vu Le Minh
// Every gameplay number lives here. Distances are in yard tiles, times in seconds.

export type Difficulty = 'easy' | 'challenge';
export type EnemyKind = 'dog' | 'cat' | 'thief' | 'dizzy' | 'thug' | 'alien' | 'zombie';
export type BossKind = 'slime' | 'trash' | 'pumpkin' | 'ufo' | 'robot';
export type VisitorKind = EnemyKind | BossKind | 'jelly'; // jelly = the slime's little helpers
export type WeaponId = 'blaster' | 'radish' | 'tomato' | 'bow' | 'bat' | 'marble' | 'bubble';
export type BuildingId = 'house' | 'lamp' | 'sprinkler' | 'tower' | 'cannon';
export type UpgradeId = 'weapon' | BuildingId; // "weapon" = the one in hand

export const YARD = {
  size: 7.5,
  margin: 0.45, // how close kids may get to the fence
  gate: { x: 2.3, y: 7.5 },
  house: { x: 3.5, y: 4.9 }, // the house fills the back corner from (0,0) to here
  porch: { x: 4, y: 3.4 }, // where thieves look for the piggy bank
  lamp: { x: 0.8, y: 6.8 },
  lamp2: { x: 6.9, y: 6.9 },
  sprinkler: { x: 4.4, y: 6.7 },
  tower: { x: 6.7, y: 1.5 },
  cannon: { x: 6.6, y: 4.6 },
} as const;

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
  tomato: { type: 'shot', damage: 2.2, rate: 1.5, range: 5, speed: 7, push: 1, splash: 1.1, stun: 0.9 },
  bat: { type: 'melee', damage: 2.2, rate: 2.2, range: 1.7, speed: 0, push: 5 },
  marble: { type: 'shot', damage: 0.75, rate: 6, range: 5, speed: 11, push: 1, bounce: 1 },
  bow: { type: 'shot', damage: 4.5, rate: 1, range: 8, speed: 14, push: 3 },
  bubble: { type: 'shot', damage: 0.8, rate: 2.4, range: 4.5, speed: 4.5, push: 0, hitRadius: 0.8, slow: 2.5 },
  radish: { type: 'melee', damage: 4, rate: 1.3, range: 2.1, speed: 0, push: 7 },
};
export const WEAPON_IDS = Object.keys(WEAPONS) as WeaponId[]; // also the order they are found in
export const WEAPON_TOP = 3;
export const weaponPower = (level: number) => 1 + level * 0.5;
export const HIT_RADIUS = 0.6;

export const TOWERS = {
  // One entry per level; level 0 = not built.
  sprinkler: { radius: 2.8, damage: [0, 0.6, 1, 1.4], interval: [0, 1.4, 1.1, 0.8] },
  tower: { range: 6, damage: [0, 2, 2.6, 3.2], interval: [0, 1.7, 1.3, 0.9] },
  cannon: { range: 5.5, damage: [0, 2.5, 3.5, 5], interval: [0, 3, 2.6, 2.2], splash: 1.4 },
  lamp: { radius: [0, 2, 2.6, 3.2], slow: [1, 0.8, 0.7, 0.6], rangeBonus: 1.2 },
} as const;

export const HOUSE_HEARTS = 3; // extra fence hearts per house level
export const BREAK_REPAIR = 2; // fence hearts mended after each wave

export interface EnemyDef {
  hits: Record<Difficulty, number>; // basic water shots needed
  speed: number;
  coins: number;
  /** ram: bump the fence; sneak: climb in, steal, run; hover: fly in and shoot slow rings */
  style: 'ram' | 'sneak' | 'hover' | 'boss';
  power: number; // fence hearts per bump, or coins a thief can carry
}

export const ENEMIES: Record<EnemyKind, EnemyDef> = {
  dog: { hits: { easy: 3, challenge: 4 }, speed: 1.5, coins: 2, style: 'ram', power: 1 },
  cat: { hits: { easy: 2, challenge: 4 }, speed: 1.9, coins: 2, style: 'sneak', power: 3 },
  thief: { hits: { easy: 4, challenge: 6 }, speed: 1.3, coins: 4, style: 'sneak', power: 6 },
  dizzy: { hits: { easy: 4, challenge: 7 }, speed: 1.1, coins: 3, style: 'ram', power: 1 },
  thug: { hits: { easy: 10, challenge: 18 }, speed: 0.8, coins: 6, style: 'ram', power: 2 },
  alien: { hits: { easy: 5, challenge: 9 }, speed: 1.1, coins: 5, style: 'hover', power: 0 },
  zombie: { hits: { easy: 5, challenge: 9 }, speed: 0.75, coins: 3, style: 'ram', power: 1 },
};

/** toss: things fall on marked spots; stomp: shakes the fence; charge: runs in a straight line;
 *  rings: slowing rings all around; call: more visitors come */
export type BossAct = 'toss' | 'stomp' | 'charge' | 'rings' | 'call';
export interface BossDef extends EnemyDef {
  size: number; // added to every hit and bump distance
  acts: readonly BossAct[];
  calls: readonly VisitorKind[];
  throws: 'peel' | 'fish';
}

/** One boss closes each wave, in this order. */
export const BOSSES: Record<BossKind, BossDef> = {
  slime: { hits: { easy: 38, challenge: 28 }, speed: 1.5, coins: 5, style: 'ram', power: 1, size: 0.55, acts: [], calls: ['jelly', 'jelly'], throws: 'peel' },
  trash: { hits: { easy: 75, challenge: 120 }, speed: 1.1, coins: 6, style: 'boss', power: 1, size: 0.5, acts: ['toss', 'toss', 'stomp'], calls: [], throws: 'peel' },
  pumpkin: { hits: { easy: 160, challenge: 210 }, speed: 1.2, coins: 7, style: 'boss', power: 1, size: 0.55, acts: ['charge', 'charge', 'stomp'], calls: [], throws: 'peel' },
  ufo: { hits: { easy: 210, challenge: 290 }, speed: 1.3, coins: 8, style: 'boss', power: 1, size: 0.6, acts: ['rings', 'call', 'stomp'], calls: ['dog', 'alien'], throws: 'peel' },
  robot: { hits: { easy: 320, challenge: 460 }, speed: 1.2, coins: 10, style: 'boss', power: 1, size: 0.65, acts: ['toss', 'charge', 'stomp', 'call', 'toss'], calls: ['cat', 'cat'], throws: 'fish' },
};
export const BOSS_ORDER = Object.keys(BOSSES) as BossKind[];

export const VISITORS: Record<VisitorKind, EnemyDef> = {
  ...ENEMIES, ...BOSSES,
  jelly: { hits: { easy: 2, challenge: 3 }, speed: 1.4, coins: 1, style: 'ram', power: 1 },
};

export const BOSS = {
  enterDelay: 2.6, // time to read its name
  mend: 2, // fence hearts mended just before it comes
  ramInterval: 4.5, // the slime needs a breather between hops
  helperRamInterval: 5, // the little jellies tire quickly
  warn: 1.2, // seconds between the mark on the ground and the bang
  pause: 1.6,
  angryPace: 1.6, // moves come faster below half health
  chargeSpeed: 6.5,
  dizzyTime: 2.6, // after running into the fence
  dizzyDamage: 1.5, // hits count more meanwhile
} as const;

export const ENEMY = {
  spawnDistance: 6.5,
  ramInterval: 2.2,
  climbTime: 0.7,
  stealTime: 1.2,
  bumpRadius: 0.6,
  ringEvery: 3.2,
  ringSpeed: 2.6,
  ringRange: 5,
} as const;

export const ITEM = {
  energyTime: 7,
  energyRate: 1.8,
  dazzle: 3.5, // the magic wand stops everyone for this long
  dropChance: { milk: 0.15, energy: 0.1, gift: 0.08, wand: 0.03 },
  weaponAtPop: 3, // the third visitor popped in every wave drops a new weapon
} as const;

export interface Mode {
  fenceHearts: number;
  kidHearts: number;
  speed: number;
  autoFire: boolean;
  freePick: boolean; // one free upgrade after every wave
  priceFactor: number;
  spawnEvery: number;
  extra: number; // visitors added to each wave, as a share of its list
}

export const MODES: Record<Difficulty, Mode> = {
  easy: { fenceHearts: 8, kidHearts: 6, speed: 0.7, autoFire: true, freePick: true, priceFactor: 0.6, spawnEvery: 4.4, extra: 0 },
  challenge: { fenceHearts: 6, kidHearts: 4, speed: 1, autoFire: false, freePick: false, priceFactor: 1, spawnEvery: 2.9, extra: 0.4 },
};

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
  weapon: [8, 14, 22],
  house: [15, 28],
  lamp: [8, 12, 16],
  sprinkler: [10, 16, 22],
  tower: [16, 22, 30],
  cannon: [20, 28, 36],
};
