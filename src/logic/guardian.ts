// Author: Vu Le Minh
// Mom or Dad in the yard: how they move and what their weapons do.
import { FORMS, GUARDIAN, YARD, type FormId } from '../config/tuning';
import { dist, keepInYard, towards } from './geometry';
import type { Enemy, GameEvent, Guardian, Vec } from './types';

/** The parts of the World a parent needs. */
export interface GuardianHost {
  enemies: readonly Enemy[];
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
  // Parents leave the ones still far down the road alone.
  const edge = YARD.size + (f.style === 'melee' ? 1 : 2.5);
  const near = w.enemies.filter((e) => e.hp > 0 && e.pos.x < edge && e.pos.y < edge);
  g.time -= dt * (near.length ? 1 : GUARDIAN.idleClock);
  if (!near.length) return;
  const gap = (e: Enemy) => dist(e.pos, g.pos) - e.size;
  const target = near.reduce((a, b) => (gap(b) < gap(a) ? b : a));
  g.aim = towards(g.pos, target.pos);
  const reach = f.style === 'melee' ? f.range * 0.75 : f.range * 0.6;
  if (gap(target) > reach) {
    const step = Math.min(gap(target) - reach, f.speed * dt);
    const to = keepInYard({ x: g.pos.x + g.aim.x * step, y: g.pos.y + g.aim.y * step });
    g.moving = dist(to, g.pos) > 1e-3;
    g.pos = to;
  }
  if (g.cooldown > 0 || gap(target) > f.range) return;
  g.cooldown = f.every;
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
