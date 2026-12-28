// Author: Vu Le Minh
// Reward cards: which one comes out of a present.
import { CARD_ODDS, RARITIES, type Rarity } from '../config/tuning';

export interface Card { id: string; rarity: Rarity }
export const cardKey = (c: Card) => `${c.id}-${c.rarity}`;

/** First how rare, then who; everybody is as likely as the others. */
export function drawCard(ids: readonly string[], random: () => number = Math.random): Card {
  let left = random() * RARITIES.reduce((sum, r) => sum + CARD_ODDS[r], 0);
  const rarity = RARITIES.find((r) => (left -= CARD_ODDS[r]) < 0) ?? RARITIES[0];
  return { id: ids[Math.floor(random() * ids.length)], rarity };
}
