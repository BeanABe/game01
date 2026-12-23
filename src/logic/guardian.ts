// Author: Vu Le Minh
// Mom or Dad in the yard: how they move and what their weapons do.
import { FORMS, GUARDIAN, YARD, type FormId } from '../config/tuning';
import { route } from './companion';
import { dist, towards } from './geometry';
import type { Enemy, GameEvent, Guardian, Vec } from './types';

/** The parts of the World a parent needs. */
export interface GuardianHost {
  enemies: readonly Enemy[];
  home: Vec; // where to wait: next to the kids
  power: number; // damage of a standard blow in this wave
  emit(e: GameEvent): void;
  hurt(e: Enemy, damage: number, push: Vec, form: FormId): void;
  shoot(from: Vec, dir: Vec, form: FormId, damage: number): void;
}

/** What a weapon leaves behind on a visitor. */
export function afflict(e: Enemy, form: FormId, power: number) {
  const f = FORMS[form];
  e.fx = { kind: form, time: f.time, tick: e.fx?.kind === form ? e.fx.tick : GUARDIAN.burnEvery, burn: f.burn * power };
  e.stun = Math.max(e.stun, e.boss ? f.bossStun : f.stun);
  e.slow = Math.max(e.slow, f.slow);
}

/** Parents may run anywhere but through the house, also outside the fence, as far as the screen shows. */
export function roam(p: Vec): Vec {
  const far = YARD.size + GUARDIAN.roam;
  let x = Math.min(far, Math.max(YARD.margin, p.x));
  let y = Math.min(far, Math.max(YARD.margin, p.y));
  const low = x + y - GUARDIAN.lowest; // below this line are the buttons
  if (low > 0) { x -= low / 2; y -= low / 2; }
  const { house } = YARD;
  if (x < house.x && y < house.y) { if (house.x - x < house.y - y) x = house.x; else y = house.y; }
  return { x, y };
}

/** Nobody stops on top of the fence. */
function besideFence(p: Vec): Vec {
  const clear = (v: number, other: number) => (other < YARD.size + 0.5 && Math.abs(v - YARD.size) < 0.6 ? YARD.size + (v < YARD.size ? -0.6 : 0.6) : v);
  return { x: clear(p.x, p.y), y: clear(p.y, p.x) };
}

function run(g: Guardian, goal: Vec, step: number) {
  const to = besideFence(roam(goal));
  const d = dist(g.pos, to);
  if (d < 0.12) return;
  const way = route(g.pos, to);
  const dir = towards(g.pos, way);
  const s = Math.min(dist(g.pos, way), step);
  g.pos = roam({ x: g.pos.x + dir.x * s, y: g.pos.y + dir.y * s });
  g.moving = true;
}

export function stepGuardian(g: Guardian, w: GuardianHost, dt: number) {
  if (g.enter > 0) {
    g.enter -= dt;
    if (g.enter > 0) return;
    w.emit({ type: 'guardLand', pos: { ...g.pos } });
    for (const e of w.enemies) {
      if (e.hp <= 0 || dist(e.pos, g.pos) - e.size > GUARDIAN.landRadius) continue;
      const away = towards(g.pos, e.pos);
      e.push = e.boss ? e.push : { x: away.x * GUARDIAN.landPush, y: away.y * GUARDIAN.landPush };
      if (!e.boss) e.stun = Math.max(e.stun, GUARDIAN.landStun);
    }
    return;
  }
  const f = FORMS[g.form];
  g.cooldown = Math.max(0, g.cooldown - dt);
  g.moving = false;
  const near = w.enemies.filter((e) => e.hp > 0 && dist(roam(e.pos), e.pos) < 1.2);
  g.time -= dt * (near.length ? 1 : GUARDIAN.idleClock);
  if (!near.length) { run(g, w.home, f.speed * 0.6 * dt); return; }
  const gap = (e: Enemy) => dist(e.pos, g.pos) - e.size;
  let target = near.find((e) => e.id === g.target);
  if (!target || g.blows >= GUARDIAN.blows) {
    // Everybody gets a turn, the closest first; a lone visitor is attacked from a new side.
    const rest = near.filter((e) => e !== target);
    let others = rest.filter((e) => !g.met.includes(e.id));
    if (!others.length) { others = rest; g.met = []; }
    target = (others.length ? others : near).reduce((a, b) => (gap(b) < gap(a) ? b : a));
    g.target = target.id;
    g.met.push(target.id);
    g.blows = 0;
    const { x, y } = target.pos;
    const [right, front] = [x > YARD.size, y > YARD.size];
    g.turn = right || front
      ? Math.atan2(front ? 1 : 0, right ? 1 : 0) - 0.5 // out over the fence, to the same side
      : Math.atan2(g.pos.y - y, g.pos.x - x) + (others.length ? 0 : 1.1);
  }
  g.turn += 1.4 * dt; // always circling, never standing still
  g.aim = towards(g.pos, target.pos);
  const reach = target.size + f.near;
  run(g, { x: target.pos.x + Math.cos(g.turn) * reach, y: target.pos.y + Math.sin(g.turn) * reach }, f.speed * dt);
  // They run up to a visitor first, even with a weapon that reaches further.
  // Where the house or the fence is in the way, they strike from there or try another side.
  if (!g.moving && gap(target) > f.range) g.turn += 4 * dt;
  if (g.cooldown > 0 || gap(target) > (g.moving ? Math.min(f.range, f.near + 0.5) : f.range)) return;
  g.cooldown = f.every;
  g.blows++;
  const damage = f.power * w.power;
  const hit = (e: Enemy, dir: Vec) => {
    afflict(e, g.form, w.power);
    w.hurt(e, damage, { x: dir.x * f.push, y: dir.y * f.push }, g.form);
  };
  w.emit({ type: 'guardAct', form: g.form, from: { ...g.pos }, to: { ...target.pos } });
  if (f.style === 'shot') { w.shoot(g.pos, g.aim, g.form, damage); return; }
  for (const e of w.enemies) {
    if (e.hp <= 0) continue;
    if (f.style === 'melee') { if (gap(e) <= f.range) hit(e, towards(g.pos, e.pos)); continue; }
    // The beam goes through everyone in its line.
    const [dx, dy] = [e.pos.x - g.pos.x, e.pos.y - g.pos.y];
    const along = dx * g.aim.x + dy * g.aim.y;
    const aside = Math.abs(dx * g.aim.y - dy * g.aim.x);
    if (along > -0.2 && along < f.range && aside <= GUARDIAN.beamWidth + e.size) hit(e, g.aim);
  }
}
