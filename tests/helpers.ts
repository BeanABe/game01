// Author: Vu Le Minh
// Simulated players and small worlds, shared by the tests.
import { ENEMIES, WAVES, WEAPONS, type EnemyKind, type Group, type PlaceId, type UpgradeId, type VisitorKind, type WeaponId } from '../src/config/tuning';
import { hintFor } from '../src/logic/fit';
import { dist, keepInYard, nearest, towards } from '../src/logic/geometry';
import type { Enemy, KidInput } from '../src/logic/types';
import { World, type Setup } from '../src/logic/world';

export const DT = 1 / 60;
export const IDLE: KidInput = { move: { x: 0, y: 0 }, fire: false, aim: null };
export const HOLD_FIRE: KidInput = { ...IDLE, fire: true };
export const KINDS = Object.keys(ENEMIES) as EnemyKind[];

export function seeded(seed: number) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** A world with nobody coming except the enemies a test adds. */
export function quiet(seed = 1, setup: Setup = {}) {
  const w = new World('bean', seeded(seed), setup);
  Object.assign(w, { queue: [], bossTimer: 0 });
  return w;
}
/** Hold an enemy still at a spot. */
export function pin(w: World, kind: VisitorKind, x: number, y: number): Enemy {
  const e = w.addEnemy(kind);
  Object.assign(e, { state: 'steal', timer: 9999, pos: { x, y } });
  return e;
}

/** A so-so player: picks up treats, otherwise walks up to visitors or waits by the gate. */
export function casual(w: World): KidInput {
  const me = w.kids[w.hero];
  const treat = nearest(me.pos, w.pickups);
  const foe = nearest(me.pos, w.enemies);
  const reach = WEAPONS[w.chosen].range;
  const goal = foe && dist(me.pos, foe.pos) < 3 && WEAPONS[w.chosen].type === 'melee' ? foe.pos
    : treat?.pos ?? (foe ? keepInYard(foe.pos) : { x: 3, y: 6 });
  const stop = goal === treat?.pos ? 0.2 : Math.min(reach - 0.4, 2);
  return { move: dist(goal, me.pos) > stop ? towards(me.pos, goal) : { x: 0, y: 0 }, fire: true, aim: null, special: w.enemies.length >= 3 || !!w.boss };
}

/** The same player aiming by hand: up to 25 degrees off, and firing 60% of the time. */
export function handAimed(seed: number) {
  const rnd = seeded(seed * 7);
  let off = 0;
  let firing = true;
  let next = 0;
  return (w: World): KidInput => {
    const plan = casual(w);
    next -= DT;
    if (next <= 0) { next = 0.4; off = (rnd() - 0.5) * 2 * (25 * Math.PI / 180); firing = rnd() < 0.6; }
    const me = w.kids[w.hero];
    const foe = nearest(me.pos, w.enemies);
    if (!foe) return { ...plan, fire: false };
    const a = towards(me.pos, foe.pos);
    const [c, s] = [Math.cos(off), Math.sin(off)];
    return { ...plan, fire: firing, aim: { x: a.x * c - a.y * s, y: a.x * s + a.y * c } };
  };
}

export const WISHES: UpgradeId[] = ['sprinkler', 'house', 'weapon', 'tower', 'lamp', 'cannon'];

export function playAll(seed: number, player: (w: World) => KidInput, shops = true, place: PlaceId = 'garden', newest = shops) {
  const w = new World('bean', seeded(seed), { place });
  let time = 0;
  const timeouts = WAVES.map(() => 0);
  const met = new Set<VisitorKind>();
  const used = new Set<WeaponId>();
  const bossTime: number[] = WAVES.map(() => 0);
  while (w.phase !== 'won' && time < 1800) {
    if (w.phase === 'timeout') { timeouts[w.wave]++; w.retryWave(); }
    if (w.phase === 'cleared') {
      if (shops) for (const id of WISHES) w.upgrade(id, (seed % 2) as 0 | 1);
      const found = Object.keys(w.arsenal) as WeaponId[];
      if (newest) w.choose(found[found.length - 1]); // a child tries the newest toy
      w.nextWave();
    }
    w.step(DT, { [w.hero]: player(w) });
    time += DT;
    for (const e of w.enemies) met.add(e.kind);
    if (w.boss) bossTime[w.wave] += DT;
    used.add(w.kids.be.weapon);
  }
  return { w, time, timeouts, met, used, bossTime };
}
export const report = (name: string, runs: ReturnType<typeof playAll>[]) =>
  console.log(name, runs.map((r) => `${Math.round(r.time)}s to${r.timeouts.join('')} f${r.w.fence.hearts}/${r.w.fence.max} w${Object.keys(r.w.arsenal).length} b${Object.values(r.w.buildings).join('')} c${r.w.coins} boss${r.bossTime.map(Math.round)} npc${r.used.size} stars${r.w.stars.join('')}`).join(' | '));

/** Uses one weapon as soon as it is found. */
export const only = (id: WeaponId) => (w: World) => { w.choose(w.arsenal[id] === undefined ? 'blaster' : id); return casual(w); };

/** Changes the weapon when the bar shows a hint, a second after it lights up. */
export function follower() {
  let since = 0;
  return (w: World) => {
    const me = w.kids[w.hero];
    const foe = nearest(me.pos, w.enemies.filter((e) => e.hp > 0));
    const hint = foe && !w.boss ? hintFor(foe, dist(foe.pos, me.pos), w.chosen, Object.keys(w.arsenal) as WeaponId[]) : null;
    since = hint ? since + DT : 0;
    if (hint && since > 1) { w.choose(hint); since = 0; }
    return casual(w);
  };
}

/** A whole game, and how long an ordinary visitor stayed on average. */
export function measure(seed: number, player: (w: World) => KidInput, place: PlaceId, newest = false) {
  const born = new Map<number, number>();
  const lives: number[] = [];
  let clock = 0;
  const run = playAll(seed, (w) => {
    clock += DT;
    const here = new Set(w.enemies.map((e) => e.id));
    for (const e of w.enemies) if (e.kind in ENEMIES && !born.has(e.id)) born.set(e.id, clock);
    for (const [id, t] of born) if (!here.has(id)) { lives.push(clock - t); born.delete(id); }
    return player(w);
  }, true, place, newest);
  return { ...run, life: mean(lives), lost: run.timeouts.reduce((a, b) => a + b) };
}
export const mean = (list: number[]) => list.reduce((a, b) => a + b, 0) / list.length;
export const median = (list: number[]) => [...list].sort((a, b) => a - b)[list.length >> 1];

/** The weapon that the bar would light up right now. */
export const hinted = (w: World): WeaponId => {
  const me = w.kids[w.hero];
  const foe = nearest(me.pos, w.enemies.filter((e) => e.hp > 0));
  return (foe && !w.boss && hintFor(foe, dist(foe.pos, me.pos), w.chosen, Object.keys(w.arsenal) as WeaponId[])) || w.chosen;
};

const AT_WORK = ['ram', 'throw', 'hunt', 'prowl', 'hover'];
/** Seconds Bean needs with these weapons, changing them as the bar says, from the moment the visitors of one wave entry have reached their place until all are gone. */
export function duel(group: Group, ...bag: WeaponId[]): number {
  const times: number[] = [];
  for (const kind of KINDS.filter((k) => ENEMIES[k].group === group)) for (let seed = 0; seed < 5; seed++) {
    const w = quiet(seed);
    Object.assign(w, { queue: [kind], spawnTimer: 0 });
    w.kids.bean.pos = { x: 5.2, y: 5.2 };
    w.arsenal = Object.fromEntries(bag.map((id) => [id, 0]));
    w.choose(bag[0]);
    const step = (input: KidInput) => { w.kids.be.rest = w.kids.bean.grace = 99; w.step(DT, { bean: input }); };
    while (!w.enemies.length || !w.enemies.every((e) => AT_WORK.includes(e.state))) step(IDLE);
    let t = 0;
    for (; w.enemies.length && t < 60; t += DT) { w.fence.hearts = w.fence.max; w.pickups = []; if (bag.length > 1) w.choose(hinted(w)); step({ ...casual(w), special: false }); }
    times.push(t);
  }
  return mean(times);
}
