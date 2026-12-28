// Author: Vu Le Minh
// The kid nobody is steering. It guards the yard on its own: picks the most urgent visitor,
// keeps the right distance for its weapon, steps out of danger and changes weapons to fit.
import { COMPANION, ENEMY, VISITORS, WEAPONS, type WeaponId } from '../config/tuning';
import { fitOf } from './fit';
import { dist, houseBetween, keepInYard, nearest, route, towards } from './geometry';
import { isBoss } from './boss';
import type { Enemy, Kid, Pickup, Vec, Zone } from './types';

export interface Scene {
  kid: Kid;
  friend: Kid;
  enemies: readonly Enemy[];
  pickups: readonly Pickup[];
  zones: readonly Zone[];
  owned: readonly WeaponId[];
}

/** How badly a visitor needs attention, from where this kid stands. */
function urgency(e: Enemy, s: Scene): number {
  const def = VISITORS[e.kind];
  let u = 3;
  if (e.state === 'flee' || e.state === 'climbOut') u = e.loot > 0 ? 9 : 2; // running off with the coins
  else if (e.state === 'steal' || e.state === 'prowl') u = 8;
  else if (e.state === 'hunt' || e.state === 'crouch' || e.state === 'pounce') u = 7; // after one of the kids
  else if (e.state === 'ram') u = 6 + def.power;
  else if (e.state === 'throw') u = 6.5;
  else if (e.state === 'boss' || e.state === 'hover') u = 6;
  else if (e.state === 'leave') return -99;
  else u = 5 - 0.5 * dist(e.pos, e.entry); // still on the way
  u -= 0.55 * dist(s.kid.pos, e.pos);
  // Share the work: leave a visitor that the friend is already dealing with, except a boss.
  if (!isBoss(e) && s.friend.rest === 0 && dist(s.friend.pos, e.pos) < 2.5) u -= 2.5;
  if (e.id === s.kid.target) u += 1.5; // finish what was started
  return u;
}

export function pickTarget(s: Scene): Enemy | null {
  let best: Enemy | null = null;
  let top = -20;
  for (const e of s.enemies) {
    if (e.hp <= 0) continue;
    const u = urgency(e, s);
    if (u > top) { best = e; top = u; }
  }
  return best;
}

/** The found weapon that should work best against this target. */
export function pickWeapon(s: Scene, e: Enemy): WeaponId {
  const near = keepInYard(e.pos);
  const reach = dist(near, e.pos) - e.size; // how far it stays from any grass
  const gap = Math.max(reach, dist(s.kid.pos, e.pos) - e.size);
  const holds = VISITORS[e.kind].group === 'jumper' || VISITORS[e.kind].group === 'thief';
  const crowd = (r: number) => s.enemies.filter((o) => o.hp > 0 && dist(o.pos, e.pos) <= r).length;
  let best: WeaponId = 'blaster';
  let top = 0;
  for (const id of s.owned) {
    const w = WEAPONS[id];
    if (w.type === 'melee' && (reach > w.range - 0.3 || e.state === 'approach')) continue;
    let hits = 1;
    if (w.splash) hits = Math.min(3, crowd(w.splash));
    else if (w.bounce) hits = Math.min(2, crowd(3));
    let score = Math.min(w.damage, Math.max(0.5, e.hp)) * w.rate * hits * fitOf(id, e, gap);
    if (w.type === 'shot') score *= 0.7 + w.range * 0.05;
    if (w.slow && (holds ? e.held : e.slow) === 0 && !isBoss(e)) score += e.state === 'flee' ? 5 : holds ? 1.5 : 1.5 * crowd(1.5);
    if (id === s.kid.weapon) score *= 1.1; // no fidgeting
    if (score > top) { best = id; top = score; }
  }
  return best;
}

/** A push away from everything that hurts; zero when the spot is safe. */
function danger(s: Scene): Vec {
  const me = s.kid.pos;
  const out = { x: 0, y: 0 };
  const flee = (from: Vec, k: number) => {
    const d = towards(from, me);
    out.x += (d.x || 0.7) * k;
    out.y += (d.y || 0.7) * k;
  };
  /** Sideways out of the way of a charge or a pounce. */
  const aside = (from: Vec, to: Vec, width: number) => {
    const dir = towards(from, to);
    const along = (me.x - from.x) * dir.x + (me.y - from.y) * dir.y;
    const side = (me.x - from.x) * -dir.y + (me.y - from.y) * dir.x;
    if (along < -0.5 || along > dist(from, to) + 1 || Math.abs(side) >= width) return;
    const k = side >= 0 ? 4 : -4;
    out.x += -dir.y * k;
    out.y += dir.x * k;
  };
  for (const z of s.zones) if (z.look !== 'splash' && dist(z.pos, me) < z.r + 0.35) flee(z.pos, 4);
  for (const e of s.enemies) {
    if (e.hp <= 0 || e.bubble > 0 || e.kind === 'balloon') continue;
    if (VISITORS[e.kind].group === 'jumper') { // only the pounce hurts: step aside when it crouches
      if (e.aim && (e.state === 'crouch' || e.state === 'pounce')) aside(e.pos, e.aim, 1);
      continue;
    }
    const d = dist(e.pos, me) - e.size;
    const close = ENEMY.bumpRadius + 0.35;
    if (d < close) flee(e.pos, 3 * (1 - d / close) + 0.6);
    if (e.boss?.lane) aside(e.pos, e.boss.lane, 1.6);
  }
  return out;
}

/** Where to go and what to shoot. Movement has length 0..1. */
export function planCompanion(s: Scene): { move: Vec; target: Enemy | null } {
  const me = s.kid.pos;
  const target = pickTarget(s);
  const calm = !target || (target.state === 'approach' && dist(target.pos, target.entry) > 2);
  const hurt = s.kid.hearts <= s.kid.maxHearts / 2;

  let goal: Vec;
  let stop = 0.25;
  const milk = hurt ? nearest(me, s.pickups.filter((p) => p.kind === 'milk')) : null;
  const treat = milk ?? nearest(me, s.pickups.filter((p) => !p.falling || p.age > 0.2), calm ? COMPANION.seekCalm : COMPANION.seekBusy);
  if (treat) goal = treat.pos;
  else if (target) {
    const w = WEAPONS[s.kid.weapon];
    const want = target.size + (w.type === 'melee' ? w.range * 0.7 : Math.min(3, w.range * 0.6)) + (hurt && w.type === 'shot' ? 0.6 : 0);
    const dir = towards(target.pos, me);
    goal = keepInYard({ x: target.pos.x + dir.x * want, y: target.pos.y + dir.y * want });
    stop = 0.3;
    // Seen from behind the house, that spot can lie inside the wall: walk round first.
    const near = keepInYard(target.pos);
    if (houseBetween(me, near)) goal = near;
  } else goal = { ...COMPANION.post };

  let move: Vec = { x: 0, y: 0 };
  if (dist(me, goal) > stop) move = towards(me, route(me, goal));
  // Do not stand on top of the other kid.
  const room = dist(me, s.friend.pos);
  if (room < COMPANION.personalSpace && !treat && !houseBetween(me, goal)) { // squeezing past at the corner is fine
    const d = room < 0.05 ? { x: 1, y: 0 } : towards(s.friend.pos, me);
    move = { x: move.x * 0.5 + d.x, y: move.y * 0.5 + d.y };
  }
  const scare = danger(s);
  move = { x: move.x + scare.x, y: move.y + scare.y };
  const len = Math.hypot(move.x, move.y);
  if (len > 1) move = { x: move.x / len, y: move.y / len };
  return { move: len < 0.15 ? { x: 0, y: 0 } : move, target };
}

/** Seconds between two looks at the weapon bag. */
export const SWITCH_EVERY = 1.2;
