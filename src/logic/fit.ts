// Author: Vu Le Minh
// Which weapon fits which visitor. Damage, the companion, the hint in the weapon bar, the card
// of a wave and the Sticker Book all ask here, so a hint can never disagree with the rules.
import { BOSSES, FIT, VISITORS, WEAPONS, YARD, type Group, type VisitorKind, type WeaponId } from '../config/tuning';
import { dist, keepInYard } from './geometry';
import type { Vec } from './types';

type Target = { kind: VisitorKind; pos: Vec };

export const groupOf = (kind: VisitorKind): Group | undefined => VISITORS[kind].group;
export const isInside = ({ x, y }: Vec) => x <= YARD.size && y <= YARD.size;

/** The factor of one hit. `gap` runs from the kid to the edge of the visitor. The first rule that applies counts. */
export function fitOf(weapon: WeaponId, e: Target, gap = Infinity): number {
  if (weapon === 'bow' && gap < FIT.bowNear) return FIT.bowNearFactor;
  const group = groupOf(e.kind);
  if (e.kind in BOSSES || !group) return 1;
  return FIT.against[weapon]?.[group] ?? (WEAPONS[weapon].type !== 'melee' ? 1 : isInside(e.pos) ? FIT.good : FIT.bad);
}

/** What works well against each group, the best first. */
export const TIPS: Record<Group, readonly WeaponId[]> = {
  giant: ['radish'], jumper: ['bat', 'marble'], rammer: [], thief: ['bat', 'radish'],
  flyer: ['bow'], thrower: ['bow', 'tomato'], swarm: ['tomato', 'marble'],
};

/** The first found weapon that works well against this kind, for the pictures outside the fight. */
export function tipFor(kind: VisitorKind, owned?: readonly WeaponId[]): WeaponId | null {
  const group = groupOf(kind);
  return (group && TIPS[group].find((id) => !owned || owned.includes(id))) ?? null;
}

/** Can this weapon hit a visitor there from some spot on the grass? */
const reaches = (id: WeaponId, { pos }: Target) => WEAPONS[id].type === 'shot' || dist(keepInYard(pos), pos) <= WEAPONS[id].range;

/** The found weapon to change to for this visitor, or null when the one in hand is as good.
 *  When nothing special fits and the one in hand does less than the trusty blaster, that is the one. */
export function hintFor(e: Target, gap: number, inHand: WeaponId, owned: readonly WeaponId[]): WeaponId | null {
  const group = groupOf(e.kind);
  if (!group || e.kind in BOSSES) return null;
  const fit = (id: WeaponId) => (reaches(id, e) ? fitOf(id, e, gap) : 0);
  const now = fit(inHand);
  if (now >= FIT.good) return null;
  const best = TIPS[group].find((id) => owned.includes(id) && fit(id) >= FIT.good);
  if (best) return best;
  const worth = (id: WeaponId) => WEAPONS[id].damage * WEAPONS[id].rate * fit(id);
  // The bubble gun is there to hold and to slow down, so its small damage does not count against it.
  return now < 1 || (inHand !== 'bubble' && worth(inHand) < worth('blaster')) ? 'blaster' : null;
}
