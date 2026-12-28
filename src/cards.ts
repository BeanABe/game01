// Author: Vu Le Minh
// The mascots on the reward cards: who they are and where in Japan they come from.
import mascots from './config/mascots.json';
import { RARITIES } from './config/tuning';
import type { Card } from './logic/cards';

export interface Mascot { id: string; name: string; region: string; regionJa: string; intro: string; introJa: string }

/** In the order of the sticker book. */
export const MASCOTS: readonly Mascot[] = mascots;
export const CARD_IDS: readonly string[] = MASCOTS.map((m) => m.id);
export const mascotOf = (id: string) => MASCOTS.find((m) => m.id === id)!;
export const ALL_CARDS: readonly Card[] = RARITIES.flatMap((rarity) => CARD_IDS.map((id) => ({ id, rarity })));
