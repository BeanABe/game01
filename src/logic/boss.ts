// Author: Vu Le Minh
// What a boss does once it is in the yard. Every move is announced first, so kids can step aside.
import { BOSS, BOSSES, YARD, type BossKind, type VisitorKind } from '../config/tuning';
import { dist, keepInYard, towards } from './geometry';
import type { Enemy, GameEvent, Kid, Vec, Zone } from './types';

/** The parts of the World a boss needs. */
export interface BossHost {
  hero: Kid;
  friend: Kid;
  speed: number;
  random(): number;
  emit(e: GameEvent): void;
  addZone(z: Omit<Zone, 'id' | 'total'>): void;
  addRing(from: Vec, dir: Vec): void;
  call(kind: VisitorKind): void;
  hitFence(power: number, at: Vec, atGate: boolean): void;
}

export const isBoss = (e: { kind: VisitorKind }): e is { kind: BossKind } => e.kind in BOSSES;
export const isAngry = (e: Enemy) => e.hp <= e.maxHp / 2;

/** Where a charge from `from` in direction `dir` ends: at the fence or the house wall. */
export function laneEnd(from: Vec, dir: Vec): Vec {
  let p = from;
  for (let i = 0; i < 80; i++) {
    const q = { x: p.x + dir.x * 0.15, y: p.y + dir.y * 0.15 };
    if (dist(keepInYard(q), q) > 1e-6) break;
    p = q;
  }
  return p;
}

export function stepBoss(e: Enemy & { kind: BossKind }, w: BossHost, dt: number, slow: number) {
  const b = e.boss!;
  const def = BOSSES[e.kind];
  const target = w.hero.rest > 0 ? w.friend : w.hero;

  if (b.act === 'charge') {
    if (b.wind > 0) { b.wind -= dt * w.speed; return; }
    const step = Math.min(dist(e.pos, b.lane!), BOSS.chargeSpeed * w.speed * dt);
    const dir = towards(e.pos, b.lane!);
    e.pos = { x: e.pos.x + dir.x * step, y: e.pos.y + dir.y * step };
    if (dist(e.pos, b.lane!) > 0.05) return;
    // Bonk! Dizzy after running into something, which is the moment to hit back.
    const edge = YARD.size - YARD.margin - 0.2;
    const atFence = e.pos.x > edge || e.pos.y > edge;
    if (atFence) w.hitFence(1, { x: e.pos.x > edge ? YARD.size : e.pos.x, y: e.pos.y > edge ? YARD.size : e.pos.y }, false);
    w.emit({ type: 'crash', pos: { ...e.pos } });
    e.stun = BOSS.dizzyTime;
    b.act = null;
    b.lane = null;
    b.rest = BOSS.pause;
    return;
  }
  if (b.act === 'stomp') {
    b.wind -= dt * w.speed;
    if (b.wind > 0) return;
    w.hitFence(1, { x: YARD.gate.x, y: YARD.size }, true);
    b.act = null;
    b.rest = BOSS.pause;
    return;
  }

  // Between moves: wander after the kids.
  const gap = dist(e.pos, target.pos);
  if (gap > 2.6) {
    const dir = towards(e.pos, target.pos);
    const v = def.speed * w.speed * slow * dt;
    e.pos = keepInYard({ x: e.pos.x + dir.x * v, y: e.pos.y + dir.y * v });
  }
  b.rest -= dt * w.speed * (isAngry(e) ? BOSS.angryPace : 1);
  if (b.rest > 0) return;

  const act = def.acts[b.turn++ % def.acts.length];
  b.rest = BOSS.pause;
  switch (act) {
    case 'toss': {
      const spots = [w.hero.pos, w.friend.pos];
      for (let i = 0; i < (isAngry(e) ? 3 : 1); i++) spots.push({ x: 1 + w.random() * 6, y: 1 + w.random() * 6 });
      spots.forEach((p, i) => w.addZone({ pos: keepInYard(p), from: { ...e.pos }, r: 0.8, timer: (BOSS.warn + i * 0.15) / w.speed, look: def.throws }));
      break;
    }
    case 'stomp':
      b.act = 'stomp';
      b.wind = b.windTotal = BOSS.warn;
      w.addZone({ pos: { ...e.pos }, from: { ...e.pos }, r: 1.9, timer: BOSS.warn / w.speed, look: 'stomp' });
      break;
    case 'charge': {
      const dir = towards(e.pos, target.pos);
      b.act = 'charge';
      b.wind = b.windTotal = BOSS.warn;
      b.lane = laneEnd(e.pos, dir);
      break;
    }
    case 'rings': {
      const n = isAngry(e) ? 10 : 7;
      const start = w.random() * Math.PI;
      for (let i = 0; i < n; i++) {
        const a = start + (i / n) * Math.PI * 2;
        w.addRing(e.pos, { x: Math.cos(a), y: Math.sin(a) });
      }
      break;
    }
    case 'call':
      for (const kind of def.calls) w.call(kind);
      w.emit({ type: 'call' });
      break;
  }
}
