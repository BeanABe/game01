// Author: Vu Le Minh
import type { EnemyKind, UpgradeId } from '../config/tuning';

export interface Vec { x: number; y: number }
export type KidId = 'bean' | 'be';

/** What a person asks a kid to do this frame, in tile directions. */
export interface KidInput {
  move: Vec; // length 0..1
  fire: boolean;
  aim: Vec | null; // null = aim at the nearest enemy
}

export interface Kid {
  id: KidId;
  pos: Vec;
  aim: Vec;
  moving: boolean;
  hearts: number;
  rest: number; // seconds of rest left; 0 = up and running
  grace: number;
  cooldown: number;
  milkCooldown: number;
}

export type EnemyState = 'approach' | 'ram' | 'jumpIn' | 'prowl' | 'steal' | 'flee' | 'jumpOut' | 'leave';

export interface Enemy {
  id: number;
  kind: EnemyKind;
  pos: Vec;
  hp: number;
  state: EnemyState;
  timer: number;
  entry: Vec; // the spot at the gate or fence this enemy heads for
  outward: Vec; // direction pointing away from the yard
  push: Vec; // knock-back speed
  loot: number;
}

export interface Shot { id: number; pos: Vec; vel: Vec; life: number; damage: number }
export interface Pickup { id: number; kind: 'coin' | 'milk'; pos: Vec; from: Vec; age: number }

export type Phase = 'playing' | 'cleared' | 'timeout' | 'won';

export type GameEvent =
  | { type: 'shoot'; kid: KidId }
  | { type: 'hit'; pos: Vec; enemy: number }
  | { type: 'pop'; pos: Vec; kind: EnemyKind }
  | { type: 'gateHit' | 'sprinkle' | 'coin' | 'milk' | 'jump' | 'steal' | 'cleared' | 'timeout' | 'won' }
  | { type: 'bump' | 'rest' | 'rise' | 'heal'; kid: KidId }
  | { type: 'upgrade'; id: UpgradeId };
