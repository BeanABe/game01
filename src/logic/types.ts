// Author: Vu Le Minh
import type { BonusKind, BossAct, BossKind, BuildingId, FormId, ParentId, VisitorKind, WeaponId } from '../config/tuning';

export interface Vec { x: number; y: number }
export type KidId = 'bean' | 'be';

/** What a person asks a kid to do this frame, in tile directions. */
export interface KidInput {
  move: Vec; // length 0..1
  fire: boolean;
  aim: Vec | null; // null = aim at the nearest enemy
  special?: boolean; // use the special move if the meter is full
  call?: 0 | 1; // call one of the two grown-ups if the family meter is full
}

export interface Kid {
  id: KidId;
  pos: Vec;
  aim: Vec;
  moving: boolean;
  weapon: WeaponId; // the one in hand right now
  hearts: number;
  maxHearts: number;
  charge: number; // special move meter, 0..1
  rest: number; // seconds of rest left; 0 = up and running
  grace: number;
  slow: number;
  energy: number;
  cooldown: number;
  milkCooldown: number;
  target: number; // the visitor the companion is after
  switchIn: number;
}

export type EnemyState = 'approach' | 'ram' | 'climbIn' | 'prowl' | 'steal' | 'flee' | 'climbOut' | 'leave' | 'hover' | 'boss' | 'drift'
  | 'hunt' | 'crouch' | 'pounce' // a jumper after a kid
  | 'throw' // a thrower outside the fence
  | 'flung'; // on its way out, sent by the bat

export interface BossState {
  act: BossAct | null; // the move being prepared or done
  turn: number;
  wind: number;
  windTotal: number;
  rest: number;
  lane: Vec | null; // where a charge will end
  helpers: number; // times it has called little ones
}

export interface Enemy {
  id: number;
  kind: VisitorKind;
  size: number; // extra body radius of a boss
  boss?: BossState;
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
  bubble: number; // seconds left inside a bubble
  loot: number;
  aim: Vec | null; // where a pounce or a fling will end
  hush: number; // seconds in which a thrower cannot throw
  held: number; // seconds until a bubble can hold it again
  /** What a parent's weapon did to this visitor. */
  fx: { kind: FormId; time: number; tick: number; burn: number } | null;
}

/** A grown-up helping in the yard. */
export interface Guardian {
  who: ParentId; form: FormId; pos: Vec; aim: Vec; moving: boolean;
  enter: number; // seconds until landing
  time: number; // seconds left
  cooldown: number;
  target: number; // the visitor being dealt with
  met: number[]; // visitors already dealt with in this round
  blows: number; // since the last change of target
  turn: number; // from which side they come, as an angle
}

export type ShotLook = WeaponId | FormId | 'arrow' | 'giant' | 'smoke';
export interface Shot {
  id: number; look: ShotLook; from: Vec; pos: Vec; vel: Vec; life: number; damage: number;
  push: number; hitRadius: number; splash: number; stun: number; slow: number; bounce: number; hit: number[]; form?: FormId; /** it has touched somebody */ met?: boolean;
}
/** A marked spot on the ground where something lands when the timer runs out. */
export interface Zone { id: number; pos: Vec; from: Vec; r: number; timer: number; total: number; look: 'peel' | 'fish' | 'snowball' | 'icicle' | 'paint' | 'cream' | 'water' | 'soup' | 'beans' | 'flame' | 'stomp' | 'splash' /* our own water balloon */ }
export interface Ring { id: number; /** who blew it */ by: VisitorKind; pos: Vec; vel: Vec; life: number; /** over the lawn: from now on it ends at the fence and the house */ home?: boolean }

export type ItemKind = 'coin' | 'milk' | 'energy' | 'wand' | 'gift' | 'weapon';
export interface Pickup { id: number; kind: ItemKind; weapon?: WeaponId; pos: Vec; from: Vec; age: number; falling?: boolean }

export type Phase = 'playing' | 'bonus' | 'cleared' | 'timeout' | 'won';

export type GameEvent =
  | { type: 'attack'; kid: KidId; weapon: WeaponId }
  | { type: 'hit'; pos: Vec; enemy: number; look: ShotLook; fit: number }
  | { type: 'leap' | 'crouch' | 'pounce' | 'fling' | 'scatter'; pos: Vec }
  | { type: 'boom'; pos: Vec; look: ShotLook }
  | { type: 'pop'; pos: Vec; kind: VisitorKind; look: ShotLook }
  | { type: 'guardian' | 'guardBye'; who: ParentId; form: FormId }
  | { type: 'guardLand'; pos: Vec }
  | { type: 'guardAct'; form: FormId; from: Vec; to: Vec }
  | { type: 'ram'; pos: Vec; atGate: boolean }
  | { type: 'towerShot'; from: 'tower' | 'cannon' }
  | { type: 'sprinkle' | 'coin' | 'milk' | 'energy' | 'wand' | 'climb' | 'steal' | 'timeout' }
  | { type: 'ring'; pos: Vec; by: VisitorKind }
  | { type: 'miss'; pos: Vec; look: ShotLook } // water or a tomato that only met the grass
  | { type: 'cleared' | 'won'; stars: number }
  | { type: 'bonus'; kind: BonusKind }
  | { type: 'special'; kid: KidId; team: boolean }
  | { type: 'bump' | 'rest' | 'rise' | 'heal' | 'slowed'; kid: KidId }
  | { type: 'boss'; kind: BossKind }
  | { type: 'crash'; pos: Vec }
  | { type: 'splat'; pos: Vec; look: Zone['look'] }
  | { type: 'fizzle'; pos: Vec } // a ring that met the fence or the house
  | { type: 'call' }
  | { type: 'newWeapon'; weapon: WeaponId }
  | { type: 'levelUp'; what: WeaponId | BuildingId; gift: boolean };
