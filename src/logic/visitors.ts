// Author: Vu Le Minh
// What ordinary visitors do, step by step: come, bump the fence, steal, hover, pounce or throw.
import { ENEMY, JUMPER, THROWER, TRICKS, VISITORS, YARD, type EnemyDef } from '../config/tuning';
import { dist, houseBetween, keepInYard, nearest, route, towards } from './geometry';
import type { Enemy, GameEvent, Kid, Pickup, Vec, Zone } from './types';

/** The parts of the World a visitor needs. */
export interface VisitorHost {
  /** Kids who are up and about. */
  readonly awake: readonly Kid[];
  readonly pickups: readonly Pickup[];
  emit(e: GameEvent): void;
  addZone(z: Omit<Zone, 'id' | 'total'>): void;
  addRing(from: Vec, dir: Vec): void;
  hitFence(power: number, at: Vec, atGate: boolean): void;
  hurtKid(kid: Kid): void;
  takeCoin(p: Pickup): void;
  /** Takes up to this many coins from the piggy bank and tells how many there were. */
  rob(most: number): number;
}

const INSIDE: readonly Enemy['state'][] = ['prowl', 'steal', 'flee', 'hover', 'boss', 'hunt', 'crouch', 'pounce'];
export const staysInYard = (e: Enemy) => INSIDE.includes(e.state);
export const climbTime = (def: EnemyDef) => (def.style === 'jump' ? JUMPER.leapTime : ENEMY.climbTime);
/** Jumpers hurt only while they pounce, everybody else with every touch. */
export const isHarmless = (e: Enemy) => VISITORS[e.kind].style === 'jump' || e.state === 'flung';

/** Move towards a point; true once it is reached. */
function walk(e: Enemy, to: Vec, speed: number, dt: number): boolean {
  const d = dist(e.pos, to);
  if (d < 0.25) return true;
  const dir = towards(e.pos, to);
  const s = Math.min(d, speed * dt);
  e.pos = { x: e.pos.x + dir.x * s, y: e.pos.y + dir.y * s };
  return false;
}

function grab(e: Enemy, coins: number, w: VisitorHost) {
  e.loot += coins;
  if (coins > 0) w.emit({ type: 'steal' });
  if (e.loot >= VISITORS[e.kind].power) e.state = 'flee';
}

/** The bat sends a visitor in a high arc over the nearest fence. It will come back. */
export function fling(e: Enemy) {
  const N = YARD.size;
  const side = N - e.pos.x < N - e.pos.y;
  const room = (v: number) => Math.min(N - 0.7, Math.max(0.6, v));
  e.outward = side ? { x: 1, y: 0 } : { x: 0, y: 1 };
  e.entry = side ? { x: N, y: room(e.pos.y) } : { x: room(e.pos.x), y: N };
  e.aim = { x: e.entry.x + e.outward.x * TRICKS.fling.out, y: e.entry.y + e.outward.y * TRICKS.fling.out };
  e.state = 'flung';
  e.timer = TRICKS.fling.time;
  e.push = { x: 0, y: 0 };
  e.stun = e.bubble = 0;
}

/** A dizzy visitor forgets what it was about to do. */
export function interrupt(e: Enemy) {
  if (e.state !== 'crouch' && e.state !== 'pounce') return;
  e.state = 'hunt';
  e.aim = null;
  e.timer = JUMPER.rest;
}

export function stepVisitor(e: Enemy, w: VisitorHost, dt: number, speed: number) {
  const def = VISITORS[e.kind];
  switch (e.state) {
    case 'approach':
      if (def.sways) {
        const sway = Math.cos(e.age * 2.4) * 1.3 * dt;
        e.pos = { x: e.pos.x + e.outward.y * sway, y: e.pos.y + e.outward.x * sway };
      }
      if (!walk(e, e.entry, speed, dt)) break;
      if (def.style === 'ram') { e.state = 'ram'; e.timer = def.every! / 2; break; }
      if (def.style === 'lob') { e.state = 'throw'; e.timer = THROWER.first; break; }
      e.state = 'climbIn';
      e.timer = climbTime(def);
      w.emit(def.style === 'jump' ? { type: 'leap', pos: { ...e.pos } } : { type: 'climb' });
      break;
    case 'ram':
      if (dist(e.pos, e.entry) > 0.3) { walk(e, e.entry, speed, dt); break; }
      e.timer -= dt * (e.slow > 0 ? 0.5 : 1);
      if (e.timer > 0) break;
      e.timer = def.every!;
      w.hitFence(def.power, { x: Math.min(YARD.size, e.entry.x), y: Math.min(YARD.size, e.entry.y) }, e.outward.y > 0 && Math.abs(e.entry.x - YARD.gate.x) < 1);
      break;
    case 'throw': {
      if (dist(e.pos, e.entry) > 0.3) { walk(e, e.entry, speed, dt); break; }
      e.timer -= dt * (e.slow > 0 ? 0.5 : 1);
      if (e.timer > 0 || e.hush > 0) break;
      const kid = nearest(e.pos, w.awake);
      if (!kid) break;
      e.timer = THROWER.every;
      w.addZone({ pos: { ...kid.pos }, from: { ...e.pos }, r: THROWER.r, timer: THROWER.timer, look: def.lobs ?? 'snowball' });
      break;
    }
    case 'climbIn':
    case 'climbOut': {
      const dir = e.state === 'climbIn' ? -1 : 1;
      const v = (1.6 / climbTime(def)) * dir;
      e.pos = { x: e.pos.x + e.outward.x * v * dt, y: e.pos.y + e.outward.y * v * dt };
      e.timer -= dt;
      if (e.timer > 0) break;
      if (dir > 0) { e.state = 'leave'; e.timer = 4; break; }
      e.state = ({ hover: 'hover', boss: 'boss', jump: 'hunt' } as const)[def.style as 'hover'] ?? 'prowl';
      e.timer = def.style === 'jump' ? 0 : 1.5;
      break;
    }
    case 'prowl': {
      const coin = nearest(e.pos, w.pickups.filter((p) => p.kind === 'coin' && p.age > 0.6));
      if (!walk(e, coin?.pos ?? YARD.porch, speed, dt)) break;
      if (coin) { w.takeCoin(coin); grab(e, 1, w); }
      else { e.state = 'steal'; e.timer = ENEMY.stealTime; }
      break;
    }
    case 'steal':
      e.timer -= dt;
      if (e.timer > 0) break;
      grab(e, w.rob(def.power - e.loot), w);
      e.state = 'flee';
      break;
    case 'flee': {
      const edge = { x: e.entry.x - e.outward.x * 0.6, y: e.entry.y - e.outward.y * 0.6 };
      if (!walk(e, edge, speed * 1.15, dt)) break;
      e.state = 'climbOut';
      e.timer = ENEMY.climbTime;
      w.emit({ type: 'climb' });
      break;
    }
    case 'leave':
      e.timer -= dt;
      e.pos = { x: e.pos.x + e.outward.x * speed * 1.5 * dt, y: e.pos.y + e.outward.y * speed * 1.5 * dt };
      break;
    case 'hover': {
      const kid = nearest(e.pos, w.awake);
      if (!kid) break;
      if (dist(e.pos, kid.pos) > 2.4) walk(e, kid.pos, speed, dt);
      e.timer -= dt;
      if (e.timer > 0) break;
      e.timer = ENEMY.ringEvery;
      w.addRing(e.pos, towards(e.pos, kid.pos));
      break;
    }
    // ---- cat, fox and friends
    case 'hunt': {
      e.timer = Math.max(0, e.timer - dt);
      if (e.timer > 0) break;
      const kid = nearest(e.pos, w.awake);
      if (!kid) { walk(e, route(e.pos, YARD.porch), speed, dt); break; }
      if (dist(e.pos, kid.pos) > JUMPER.near || houseBetween(e.pos, kid.pos)) { walk(e, route(e.pos, kid.pos), speed, dt); break; }
      e.state = 'crouch';
      e.timer = JUMPER.crouch;
      e.aim = { ...kid.pos };
      w.emit({ type: 'crouch', pos: { ...e.pos } });
      break;
    }
    case 'crouch':
      e.timer -= dt;
      if (e.timer > 0) break;
      e.state = 'pounce';
      e.timer = Math.min(JUMPER.far, dist(e.pos, e.aim!)) / JUMPER.speed;
      w.emit({ type: 'pounce', pos: { ...e.pos } });
      break;
    case 'pounce': {
      const dir = towards(e.pos, e.aim!);
      const step = Math.min(dist(e.pos, e.aim!), JUMPER.speed * dt);
      e.pos = { x: e.pos.x + dir.x * step, y: e.pos.y + dir.y * step };
      for (const kid of w.awake) if (dist(kid.pos, e.pos) <= JUMPER.radius) w.hurtKid(kid);
      e.timer -= dt;
      if (e.timer > 0) break;
      e.state = 'hunt';
      e.aim = null;
      e.timer = JUMPER.rest;
      break;
    }
    case 'flung': {
      const left = Math.max(e.timer, dt);
      const share = dt / left;
      e.pos = { x: e.pos.x + (e.aim!.x - e.pos.x) * share, y: e.pos.y + (e.aim!.y - e.pos.y) * share };
      e.timer -= dt;
      if (e.timer > 0) break;
      e.state = 'approach';
      e.aim = null;
      e.stun = TRICKS.fling.dizzy;
      break;
    }
  }
  if (staysInYard(e)) e.pos = keepInYard(e.pos);
}
