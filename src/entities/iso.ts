// Author: Vu Le Minh
// Yard tiles <-> screen pixels. Tile (0,0) is the back corner of the yard.
import type { Vec } from '../logic/types';

export const ISO = { x: 640, y: 158, halfW: 56, halfH: 29 } as const;

export const toScreen = (p: Vec): Vec => ({
  x: ISO.x + (p.x - p.y) * ISO.halfW,
  y: ISO.y + (p.x + p.y) * ISO.halfH,
});

/** The yard tile under a point on the screen. */
export function toTile(x: number, y: number): Vec {
  const [a, b] = [(x - ISO.x) / ISO.halfW, (y - ISO.y) / ISO.halfH];
  return { x: (a + b) / 2, y: (b - a) / 2 };
}

/** A direction on the screen as a unit direction on the ground (length capped at 1). */
export function toGround(sx: number, sy: number): Vec {
  const x = sx / ISO.halfW / 2 + sy / ISO.halfH / 2;
  const y = sy / ISO.halfH / 2 - sx / ISO.halfW / 2;
  const len = Math.hypot(x, y);
  return len < 1e-6 ? { x: 0, y: 0 } : { x: x / len, y: y / len };
}

/** Things nearer the viewer are drawn later. */
export const depthOf = (p: Vec) => 100 + (p.x + p.y) * 10;
