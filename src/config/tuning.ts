// Author: Vu Le Minh
// Every gameplay number lives here. Distances are in yard tiles, times in seconds.

export type Difficulty = 'easy' | 'challenge';
export type EnemyKind = 'dog' | 'cat';
export type UpgradeId = 'blaster' | 'sprinkler' | 'gate';

export const YARD = {
  size: 10,
  margin: 0.45, // how close kids may get to the fence
  gate: { x: 3.5, y: 10 },
  house: { x: 4.1, y: 5.7 }, // the house fills the back corner from (0,0) to here
  porch: { x: 4.6, y: 4 }, // where cats look for the piggy bank
  sprinkler: { x: 5.3, y: 8.6 },
} as const;

export const KID = {
  speed: 3.6,
  restTime: 4,
  bumpGrace: 2, // no second bump for this long
  pickupRadius: 0.5,
  magnetRadius: 1.4,
} as const;

export const COMPANION = {
  fireRateFactor: 0.45,
  followDistance: 2,
  personalSpace: 1.2, // steps aside when closer than this
  seekPickupRadius: 4.5,
  milkCooldown: 20,
  milkHeal: 2,
} as const;

export const BLASTER = {
  range: 5.5,
  shotSpeed: 9,
  shotsPerSecond: 3,
  hitRadius: 0.6,
  damageByLevel: [1, 1.5, 2, 2.5],
} as const;

export const SPRINKLER = {
  radius: 3.2,
  damage: 0.5,
  intervalByLevel: [0, 1.4, 0.8], // level 0 = not built
} as const;

export const ENEMY = {
  dog: { speed: 1.5, coins: 2, milkChance: 0.2 },
  cat: { speed: 1.9, coins: 2, milkChance: 0.15 },
  spawnDistance: 8,
  ramInterval: 2,
  jumpTime: 0.6,
  stealTime: 1.2,
  stealAmount: 3,
  bumpRadius: 0.6,
} as const;

export const GATE_REPAIR = { heal: 4, extraMax: 1 } as const;

export interface Mode {
  gateHearts: number;
  kidHearts: number;
  hits: Record<EnemyKind, number>; // basic water shots needed
  speed: number;
  autoFire: boolean;
  freeUpgrade: boolean;
  spawnEvery: number;
  waves: { dog: number; cat: number }[];
}

export const MODES: Record<Difficulty, Mode> = {
  easy: {
    gateHearts: 8,
    kidHearts: 6,
    hits: { dog: 3, cat: 2 },
    speed: 0.7,
    autoFire: true,
    freeUpgrade: true,
    spawnEvery: 6,
    waves: [{ dog: 4, cat: 0 }, { dog: 0, cat: 5 }, { dog: 4, cat: 3 }],
  },
  challenge: {
    gateHearts: 5,
    kidHearts: 4,
    hits: { dog: 5, cat: 4 },
    speed: 1,
    autoFire: false,
    freeUpgrade: false,
    spawnEvery: 3.4,
    waves: [{ dog: 7, cat: 0 }, { dog: 0, cat: 9 }, { dog: 8, cat: 5 }],
  },
};

// Price of the next level, in coins. Used in Challenge only.
export const COST: Record<UpgradeId, readonly number[]> = {
  blaster: [8, 14, 20],
  sprinkler: [10, 14],
  gate: [6],
};
