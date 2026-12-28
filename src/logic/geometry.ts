// Author: Vu Le Minh
import { YARD } from '../config/tuning';
import type { Vec } from './types';

export const dist = (a: Vec, b: Vec) => Math.hypot(a.x - b.x, a.y - b.y);

export function towards(from: Vec, to: Vec): Vec {
  const d = dist(from, to);
  return d < 1e-6 ? { x: 0, y: 0 } : { x: (to.x - from.x) / d, y: (to.y - from.y) / d };
}

const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

/** Keep a point on the grass: inside the fence and outside the house. */
export function keepInYard(p: Vec): Vec {
  const x = clamp(p.x, YARD.margin, YARD.size - YARD.margin);
  const y = clamp(p.y, YARD.margin, YARD.size - YARD.margin);
  const { house } = YARD;
  if (x >= house.x || y >= house.y) return { x, y };
  return house.x - x < house.y - y ? { x: house.x, y } : { x, y: house.y };
}

/** On the grass, where kids can walk. */
export const onLawn = (p: Vec) => dist(keepInYard(p), p) < 1e-6;

export function nearest<T extends { pos: Vec }>(from: Vec, items: readonly T[], maxDist = Infinity): T | null {
  let best: T | null = null;
  let bestD = maxDist;
  for (const item of items) {
    const d = dist(from, item.pos);
    if (d <= bestD) { best = item; bestD = d; }
  }
  return best;
}

/** True when the house stands between two spots. */
export function houseBetween(from: Vec, to: Vec): boolean {
  const { house } = YARD;
  const left = (p: Vec) => p.x < house.x;
  const back = (p: Vec) => p.y < house.y;
  return (left(from) && back(to)) || (back(from) && left(to));
}

/** Straight there, or round the corner of the house when it is in the way. */
export function route(from: Vec, to: Vec): Vec {
  const { house } = YARD;
  if (houseBetween(from, to)) {
    const corner = { x: house.x + 0.5, y: house.y + 0.5 };
    if (dist(from, corner) > 0.5) return corner;
  }
  return to;
}
