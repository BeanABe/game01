// Author: Vu Le Minh
// How each weapon picture sits in a hand. Rotating by `tilt` makes it point right.
import type { WeaponId } from '../config/tuning';

export interface Hold {
  scale: number;
  grip: [number, number]; // where the hand holds it, as a share of the picture
  tilt: number;
  twoHands: boolean;
  muzzle: number; // screen pixels from the grip to where shots appear
}

export const HOLDS: Record<WeaponId, Hold> = {
  blaster: { scale: 0.4, grip: [0.42, 0.72], tilt: 0.4, twoHands: true, muzzle: 40 },
  marble: { scale: 0.4, grip: [0.3, 0.74], tilt: 0.42, twoHands: true, muzzle: 44 },
  bubble: { scale: 0.42, grip: [0.36, 0.76], tilt: 0.25, twoHands: true, muzzle: 40 },
  bow: { scale: 0.4, grip: [0.66, 0.42], tilt: 0.79, twoHands: true, muzzle: 24 },
  bat: { scale: 0.52, grip: [0.14, 0.88], tilt: 0.86, twoHands: true, muzzle: 60 },
  radish: { scale: 0.46, grip: [0.76, 0.24], tilt: -2.2, twoHands: true, muzzle: 60 },
  tomato: { scale: 0.28, grip: [0.5, 0.62], tilt: 0, twoHands: false, muzzle: 14 },
};
