// Author: Vu Le Minh
import type { BuildingId, EnemyKind, WeaponId } from '../config/tuning';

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
  weapon: WeaponId; // the one in hand right now
  hearts: number;
  rest: number; // seconds of rest left; 0 = up and running
  grace: number;
  slow: number;
  energy: number;
  cooldown: number;
  milkCooldown: number;
}

export type EnemyState = 'approach' | 'ram' | 'climbIn' | 'prowl' | 'steal' | 'flee' | 'climbOut' | 'leave' | 'hover';

export interface Enemy {
  id: number;
  kind: EnemyKind;
  pos: Vec;
  hp: number;
  maxHp: number;
  state: EnemyState;
  timer: number;
  age: number;
  entry: Vec; // the spot at the gate or fence this enemy heads for
  outward: Vec; // direction pointing away from the yard
  push: Vec; // knock-back speed
  stun: number;
  slow: number;
  loot: number;
}

export type ShotLook = WeaponId | 'arrow' | 'smoke';
export interface Shot {
  id: number; look: ShotLook; pos: Vec; vel: Vec; life: number; damage: number;
  push: number; hitRadius: number; splash: number; stun: number; slow: number; bounce: number; hit: number[];
}
export interface Ring { id: number; pos: Vec; vel: Vec; life: number }

export type ItemKind = 'coin' | 'milk' | 'energy' | 'wand' | 'gift' | 'weapon';
export interface Pickup { id: number; kind: ItemKind; weapon?: WeaponId; pos: Vec; from: Vec; age: number }

export type Phase = 'playing' | 'cleared' | 'timeout' | 'won';

export type GameEvent =
  | { type: 'attack'; kid: KidId; weapon: WeaponId }
  | { type: 'hit'; pos: Vec; enemy: number; look: ShotLook }
  | { type: 'boom'; pos: Vec; look: ShotLook }
  | { type: 'pop'; pos: Vec; kind: EnemyKind }
  | { type: 'ram'; pos: Vec; atGate: boolean }
  | { type: 'towerShot'; from: 'tower' | 'cannon' }
  | { type: 'sprinkle' | 'coin' | 'milk' | 'energy' | 'wand' | 'climb' | 'steal' | 'ring' | 'cleared' | 'timeout' | 'won' }
  | { type: 'bump' | 'rest' | 'rise' | 'heal' | 'slowed'; kid: KidId }
  | { type: 'newWeapon'; weapon: WeaponId }
  | { type: 'levelUp'; what: WeaponId | BuildingId; gift: boolean };
