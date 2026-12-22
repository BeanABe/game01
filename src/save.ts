// Author: Vu Le Minh
// What stays between games: best stars, stickers and garden decorations. Kept on this device only.
import { DECOR, PLACES, PLACE_IDS, type DecorId, type PlaceId, type VisitorKind } from './config/tuning';

const KEY = 'phd-save';
interface Save { stars: Partial<Record<PlaceId, number[]>>; met: Partial<Record<VisitorKind, number>>; hidden: DecorId[] }

let save: Save = { stars: {}, met: {}, hidden: [] };
try {
  const old = JSON.parse(localStorage.getItem(KEY) ?? 'null') as Partial<Save> | null;
  if (old) save = { stars: old.stars ?? {}, met: old.met ?? {}, hidden: old.hidden ?? [] };
} catch { /* a broken or blocked save starts fresh */ }
const store = () => { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* not important */ } };

/** Add ?unlock=all to the address to open everything. */
const unlockAll = new URLSearchParams(location.search).get('unlock') === 'all';

export const placeStars = (id: PlaceId) => (save.stars[id] ?? []).reduce((a, b) => a + (b ?? 0), 0);
export const totalStars = () => PLACE_IDS.reduce((n, id) => n + placeStars(id), 0);
export const placeOpen = (id: PlaceId) => unlockAll || totalStars() >= PLACES[id].stars;
export const decorOpen = (id: DecorId) => unlockAll || totalStars() >= DECOR[id];
export const decorShown = (id: DecorId) => decorOpen(id) && !save.hidden.includes(id);
export const met = (kind: VisitorKind) => save.met[kind] ?? 0;

export function toggleDecor(id: DecorId) {
  save.hidden = save.hidden.includes(id) ? save.hidden.filter((d) => d !== id) : [...save.hidden, id];
  store();
}
export function countVisitor(kind: VisitorKind) {
  save.met[kind] = met(kind) + 1; // written to disk with the next stars, or right away when it is a new sticker
  if (save.met[kind] === 1) store();
}

/** Keep the best result of a wave; returns what the new stars opened. */
export function keepStars(place: PlaceId, wave: number, stars: number): { places: PlaceId[]; decor: DecorId[] } {
  const before = { places: PLACE_IDS.filter(placeOpen), decor: (Object.keys(DECOR) as DecorId[]).filter(decorOpen) };
  const list = [...(save.stars[place] ?? [])];
  for (let i = 0; i <= wave; i++) list[i] ??= 0;
  list[wave] = Math.max(list[wave], stars);
  save.stars[place] = list;
  store();
  return {
    places: PLACE_IDS.filter((p) => placeOpen(p) && !before.places.includes(p)),
    decor: (Object.keys(DECOR) as DecorId[]).filter((d) => decorOpen(d) && !before.decor.includes(d)),
  };
}
