// Author: Vu Le Minh
// Which 3D model stands for what in the game, and what each place has to load.
import { castOf, DECOR, FORM_IDS, FORMS, helpersOf, WEAPON_IDS, type BuildingId, type DecorId, type FormId, type ParentId, type PathId, type PlaceId, type VisitorKind, type WeaponId } from './tuning';

export type BuildingModel = 'house' | 'schoolhouse' | 'sweet-shop' | 'kiosk';
export type Level = 0 | 1 | 2;

/** The family house changes with every level; the other buildings only get a star on the roof. */
export const houseModel = (building: BuildingModel, level: number, snowy: boolean) =>
  (building !== 'house' ? building : `house${level ? `-${level + 1}` : ''}${snowy ? '-snow' : ''}`);

const FENCES = ['wood', 'stone', 'steel'];
const GATES = ['gate-wood', 'gate-blue', 'gate-steel'];
export function fenceModels(level: number, snowy: boolean, building?: BuildingModel) {
  if (building === 'schoolhouse') { // a low wall with wire mesh, and two thick pillars beside a sliding gate
    const s = level ? `-${level + 1}` : '';
    return { panel: `school-fence${s}`, post: `school-post${s}`, front: `school-post${s}`, gate: `school-gate${s}`, pillars: [`school-pillar${s}`, `school-pillar-crest${s}`] as const };
  }
  const kind = FENCES[level];
  const end = snowy && level < 2 ? '-snow' : '';
  return { panel: `fence-${kind}${end}`, post: `post-${kind}${end}`, front: level === 1 ? `post-lantern${end}` : `post-${kind}${end}`, gate: GATES[level], pillars: null };
}

const WAYS: Record<PathId, [string, string]> = { lamp: ['wide', 'cozy'], sprinkler: ['splash', 'ice'], tower: ['double', 'giant'], cannon: ['huge', 'sneezy'] };
export const helperModel = (id: Exclude<BuildingId, 'house'>, level: number, way: 0 | 1 = 0) => (level < 2 ? id : `${id}-${level}-${WAYS[id][way]}`);

export const weaponModel = (id: WeaponId, level = 0) => (level ? `${id}-${level + 1}` : id);

/** Outfit and weapon of each parent. The weapon grows with the waves. */
const PARENTS: Record<FormId, [string, string]> = {
  slugger: ['teacher-1', 'slugger'], squirter: ['teacher-1', 'squirter'], ruler: ['teacher-2', 'ruler'], chalk: ['teacher-2', 'chalk'],
  shuttle: ['dad-1', 'racket'], sword: ['dad-2', 'katana'], laser: ['dad-3', 'laser-lamp'], pan: ['mom-1', 'pan'], fire: ['mom-2', 'fire-staff'], ice: ['mom-3', 'ice-staff'],
};
export const parentModel = (form: FormId) => PARENTS[form][0];
export const parentWeapon = (form: FormId, wave: number) => `${PARENTS[form][1]}${wave < 2 ? '' : wave < 4 ? '-2' : '-3'}`;

/** The face on the button that calls them. */
export const FACE_OF: Record<ParentId, string> = { dad: 'dad-1', mom: 'mom-1', sir: 'teacher-1', miss: 'teacher-2' };

/** The tree of the yard goes with the season: cherry blossom in spring, a maple or a ginkgo in autumn, a snowy tree in winter. */
export function decorModel(id: DecorId, place: PlaceId) {
  if (id === 'sakura') return place === 'snow' ? 'sakura-snow' : place === 'park' ? 'maple-autumn' : place === 'school' ? 'ginkgo-autumn' : 'sakura-spring';
  return `${id === 'lantern' ? 'stone-lantern' : id}${place === 'snow' ? '-snow' : ''}`;
}

const BALLOONS = ['balloon', 'balloon-blue', 'balloon-green', 'balloon-yellow', 'balloon-purple'];
export const visitorModel = (kind: VisitorKind, id = 0) => (kind === 'balloon' ? BALLOONS[id % BALLOONS.length] : kind);

const GRASS = ['grass-small', 'grass-tuft', 'grass-large'];
const LEAVES = ['leaf-maple-red', 'leaf-maple-orange', 'leaf-ginkgo', 'leaf-maple-yellow', 'leaf-sprig'];
/** What grows and lies around the yard: three kinds everywhere, the others now and then. */
export const PLANTS: Record<PlaceId, { often: readonly string[]; rare: readonly string[] }> = {
  garden: { often: GRASS, rare: ['daisy', 'flower-pink', 'flower-white', 'flower-yellow', 'buttercups'] },
  rain: { often: GRASS, rare: ['clover-flower', 'daisy', 'flower-white'] },
  snow: { often: [], rare: [] },
  school: { often: GRASS, rare: ['leaf-ginkgo', 'leaf-maple-red', 'leaf-ginkgo', 'leaf-maple-orange', 'daisy'] },
  sweets: { often: GRASS, rare: ['flower-pink', 'flower-white', 'clover-flower'] },
  park: { often: LEAVES.slice(0, 3), rare: [...LEAVES.slice(3), 'grass-tuft', 'buttercups'] },
};
/** What falls from the tree and lies on the grass. */
export const FALLEN: Partial<Record<PlaceId, readonly string[]>> = { garden: ['sakura-petal', 'sakura-petal', 'sakura-flower'], park: LEAVES, school: ['leaf-ginkgo', 'leaf-ginkgo', 'leaf-maple-red', 'leaf-ginkgo', 'leaf-maple-orange'] };
/** Trees that belong to the grounds themselves and cannot be put away. */
export const TREES: Partial<Record<PlaceId, readonly { name: string; x: number; z: number; size: number; turn: number }[]>> = {
  school: [{ name: 'ginkgo-autumn', x: 4.2, z: 0.3, size: 0.86, turn: 0.4 }, { name: 'maple-autumn', x: 6.75, z: 0.35, size: 0.82, turn: 0.9 }],
};

export interface Neighbour { name: string; x: number; z: number; turn: number; size?: number }
/** People of the town beside the lawn: a stall under the big tree and somebody who would like to buy. They only look on. */
export const TOWN: Partial<Record<PlaceId, { stall?: Neighbour; folk: readonly Neighbour[] }>> = {
  garden: { stall: { name: 'stall-5', x: 10.1, z: 0.5, turn: 0.12, size: 0.8 }, folk: [{ name: 'grandma', x: 8.95, z: 1.3, turn: 1.7 }, { name: 'boy', x: 9.65, z: 1.65, turn: 2.7 }] },
  rain: { stall: { name: 'stall-4', x: 10.1, z: 0.5, turn: 0.12, size: 0.8 }, folk: [{ name: 'worker', x: 9.5, z: 1.85, turn: 2.6 }] },
  snow: { stall: { name: 'stall-8', x: 10.1, z: 0.5, turn: 0.12, size: 0.84 }, folk: [{ name: 'police', x: 9.5, z: 1.6, turn: 2.6 }] },
  school: { folk: [{ name: 'guard', x: 0.15, z: 8.75, turn: 0.75 }] },
  sweets: { stall: { name: 'stall-6', x: 10.1, z: 0.5, turn: 0.12, size: 0.8 }, folk: [{ name: 'girl', x: 9.5, z: 1.75, turn: 2.5 }, { name: 'shopper', x: 10.6, z: 1.7, turn: 3.4 }] },
  park: { stall: { name: 'stall-9', x: 10.1, z: 0.2, turn: 0.35, size: 0.76 }, folk: [{ name: 'farmer', x: 9.15, z: 1.35, turn: 0.6 }] },
};

const fenceNames = ({ pillars, ...rest }: ReturnType<typeof fenceModels>) => [...Object.values(rest), ...(pillars ?? [])];
/** Everything a game in this place can show. */
export function modelsFor(place: PlaceId, building: BuildingModel, outfits: string[]): string[] {
  const snowy = place === 'snow';
  const s = snowy ? '-snow' : '';
  return [
    ...[0, 1, 2].flatMap((l) => [houseModel(building, l, snowy), ...fenceNames(fenceModels(l, snowy, building))]),
    'roof-star', ...['bush', 'mailbox', 'flower-box'].map((n) => n + s), ...PLANTS[place].often, ...PLANTS[place].rare, ...(FALLEN[place] ?? []), ...(place === 'park' || place === 'school' ? ['leaf-pile'] : []), ...(TREES[place] ?? []).map((t) => t.name), ...(TOWN[place] ? [TOWN[place].stall?.name ?? [], TOWN[place].folk.map((f) => f.name)].flat() : []),
    ...(Object.keys(DECOR) as DecorId[]).map((d) => decorModel(d, place)),
    ...(Object.keys(WAYS) as PathId[]).flatMap((id) => [id, ...[2, 3].flatMap((l) => ([0, 1] as const).map((way) => helperModel(id, l, way)))]),
    ...outfits, ...WEAPON_IDS.flatMap((id) => [0, 1, 2, 3].map((l) => weaponModel(id, l))), 'milk', 'arrow', 'shuttlecock',
    ...FORM_IDS.filter((f) => (helpersOf(place) as readonly ParentId[]).includes(FORMS[f].who)).flatMap((f) => [parentModel(f), ...[0, 2, 4].map((w) => parentWeapon(f, w))]),
    ...castOf(place), ...BALLOONS,
  ];
}
