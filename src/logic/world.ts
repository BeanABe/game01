// Author: Vu Le Minh
// The whole game as plain data and rules. No graphics, sound or timers in here:
// a scene calls step() every frame, draws the state and reacts to the events.
import {
  BREAK_REPAIR, COMPANION, COST, ENEMIES, ENEMY, HIT_RADIUS, HOUSE_HEARTS, ITEM, KID, MODES, RETRY, TOWERS,
  WAVES, WEAPONS, WEAPON_IDS, YARD, weaponPower,
  type BuildingId, type Difficulty, type EnemyKind, type Mode, type UpgradeId, type WeaponId,
} from '../config/tuning';
import { dist, keepInYard, nearest, towards } from './geometry';
import type { Enemy, GameEvent, Kid, KidId, KidInput, Phase, Pickup, Ring, Shot, Vec } from './types';

export const BUILDINGS: readonly BuildingId[] = ['house', 'lamp', 'sprinkler', 'tower', 'cannon'];
const CLEAR_DELAY = 1.2;

export class World {
  readonly mode: Mode;
  phase: Phase = 'playing';
  wave = 0;
  kids: Record<KidId, Kid>;
  enemies: Enemy[] = [];
  shots: Shot[] = [];
  rings: Ring[] = [];
  pickups: Pickup[] = [];
  fence: { hearts: number; max: number };
  coins = 0;
  popped = 0;
  freePicks = 0;
  buildings: Record<BuildingId, number> = { house: 0, lamp: 0, sprinkler: 0, tower: 0, cannon: 0 };
  /** Weapons found so far and their levels. */
  arsenal: Partial<Record<WeaponId, number>> = { blaster: 0 };
  chosen: WeaponId = 'blaster';

  private queue: EnemyKind[] = [];
  private spawnTimer = 0;
  private clearTimer = 0;
  private poppedInWave = 0;
  private softness = 1;
  private timers = { sprinkler: 0, tower: 0, cannon: 0 };
  private nextId = 1;
  private events: GameEvent[] = [];

  constructor(
    readonly difficulty: Difficulty,
    readonly hero: KidId,
    private readonly random: () => number = Math.random,
  ) {
    this.mode = MODES[difficulty];
    this.fence = { hearts: this.mode.fenceHearts, max: this.mode.fenceHearts };
    this.kids = { bean: this.newKid('bean'), be: this.newKid('be') };
    this.startWave(0);
  }

  get waveCount() { return WAVES.length; }
  /** Enemies still to deal with, on the field or waiting. */
  get remaining() { return this.queue.length + this.enemies.length; }

  takeEvents(): GameEvent[] {
    const out = this.events;
    this.events = [];
    return out;
  }

  // ---- flow -------------------------------------------------------------

  nextWave() {
    if (this.phase === 'cleared') this.startWave(this.wave + 1);
  }

  /** After a Time Out: same wave, whole fence, softer visitors; coins and upgrades stay. */
  retryWave() {
    if (this.phase !== 'timeout') return;
    this.fence.hearts = this.fence.max;
    this.softness = Math.max(RETRY.floor, this.softness * RETRY.softer);
    this.startWave(this.wave);
  }

  private startWave(index: number) {
    this.wave = index;
    this.phase = 'playing';
    this.enemies = [];
    this.shots = [];
    this.rings = [];
    this.pickups = [];
    this.freePicks = 0;
    this.poppedInWave = 0;
    this.kids = { bean: this.newKid('bean'), be: this.newKid('be') };
    const list = WAVES[index];
    this.queue = [...list, ...list.slice(0, Math.round(list.length * this.mode.extra))];
    this.spawnTimer = 1;
    this.clearTimer = CLEAR_DELAY;
  }

  private newKid(id: KidId): Kid {
    return {
      id, pos: id === 'bean' ? { x: 3.9, y: 5.8 } : { x: 2.4, y: 5.9 }, aim: { x: 0, y: 1 }, moving: false,
      weapon: id === this.hero ? this.chosen : 'blaster', hearts: this.mode.kidHearts,
      rest: 0, grace: 0, slow: 0, energy: 0, cooldown: 0, milkCooldown: 0,
    };
  }

  // ---- weapons and upgrades ---------------------------------------------

  choose(id: WeaponId): boolean {
    if (this.arsenal[id] === undefined) return false;
    this.chosen = id;
    this.kids[this.hero].weapon = id;
    return true;
  }

  levelOf(id: UpgradeId): number {
    return id === 'weapon' ? this.arsenal[this.chosen]! : this.buildings[id];
  }

  /** Coins for the next level, or null at the top level. */
  upgradeCost(id: UpgradeId): number | null {
    const price = COST[id][this.levelOf(id)];
    return price === undefined ? null : Math.ceil(price * this.mode.priceFactor);
  }

  canUpgrade(id: UpgradeId): boolean {
    const cost = this.upgradeCost(id);
    return cost !== null && (this.freePicks > 0 || this.coins >= cost);
  }

  upgrade(id: UpgradeId): boolean {
    if (!this.canUpgrade(id)) return false;
    if (this.freePicks > 0) this.freePicks--;
    else this.coins -= this.upgradeCost(id)!;
    this.raise(id === 'weapon' ? this.chosen : id, false);
    return true;
  }

  private raise(what: WeaponId | BuildingId, gift: boolean) {
    if (what in this.buildings) {
      const id = what as BuildingId;
      this.buildings[id]++;
      if (id === 'house') {
        this.fence.max += HOUSE_HEARTS;
        this.fence.hearts = this.fence.max;
      }
    } else this.arsenal[what as WeaponId]!++;
    this.events.push({ type: 'levelUp', what, gift });
  }

  /** A gift box lifts the weapon in hand, or a building once that weapon is at the top. */
  private openGift() {
    if (this.arsenal[this.chosen]! < COST.weapon.length) { this.raise(this.chosen, true); return; }
    const open = BUILDINGS.filter((b) => this.buildings[b] < COST[b].length);
    if (open.length) this.raise(open[Math.floor(this.random() * open.length)], true);
    else this.coins += 10;
  }

  // ---- simulation -------------------------------------------------------

  /** Kids missing from `inputs` play by themselves as the companion. */
  step(dt: number, inputs: Partial<Record<KidId, KidInput>>) {
    if (this.phase !== 'playing') return;
    this.spawn(dt);
    for (const kid of [this.kids.bean, this.kids.be]) this.stepKid(kid, dt, inputs[kid.id]);
    this.stepTowers(dt);
    this.stepShots(dt);
    for (const e of this.enemies) this.stepEnemy(e, dt);
    this.stepRings(dt);
    this.stepPickups(dt);
    this.enemies = this.enemies.filter((e) => e.hp > 0 && !(e.state === 'leave' && e.timer <= 0));
    this.checkEnd(dt);
  }

  private spawn(dt: number) {
    if (!this.queue.length) return;
    this.spawnTimer -= dt;
    if (this.spawnTimer > 0) return;
    this.spawnTimer = this.mode.spawnEvery;
    this.addEnemy(this.queue.shift()!);
  }

  addEnemy(kind: EnemyKind): Enemy {
    const N = YARD.size;
    let entry: Vec;
    let outward: Vec = { x: 0, y: 1 };
    const roll = this.random();
    const rammer = ENEMIES[kind].style === 'ram';
    if (rammer && (kind === 'dog' || kind === 'thug' || roll < 0.5)) {
      const lane = (this.nextId % 3) - 1; // three fit side by side at the gate
      entry = { x: YARD.gate.x + lane * 0.75, y: N + 0.65 };
    } else if (roll < (rammer ? 0.7 : 0.5)) {
      entry = { x: 4 + this.random() * 2.8, y: N + (rammer ? 0.65 : 0) };
    } else {
      entry = { x: N + (rammer ? 0.65 : 0), y: 1.8 + this.random() * 4.8 };
      outward = { x: 1, y: 0 };
    }
    const hp = ENEMIES[kind].hits[this.difficulty] * this.softness;
    const enemy: Enemy = {
      id: this.nextId++, kind, hp, maxHp: hp, state: 'approach', timer: 0, age: this.random() * 6, entry, outward,
      pos: { x: entry.x + outward.x * ENEMY.spawnDistance, y: entry.y + outward.y * ENEMY.spawnDistance },
      push: { x: 0, y: 0 }, stun: 0, slow: 0, loot: 0,
    };
    this.enemies.push(enemy);
    return enemy;
  }

  // ---- kids

  private stepKid(kid: Kid, dt: number, input: KidInput | undefined) {
    for (const t of ['grace', 'cooldown', 'milkCooldown', 'slow', 'energy'] as const) kid[t] = Math.max(0, kid[t] - dt);
    kid.moving = false;
    if (kid.rest > 0) {
      kid.rest = Math.max(0, kid.rest - dt);
      if (kid.rest === 0) {
        kid.hearts = this.mode.kidHearts;
        kid.grace = KID.bumpGrace;
        this.events.push({ type: 'rise', kid: kid.id });
      }
      return;
    }
    const plan = input ?? this.companionPlan(kid);
    const len = Math.hypot(plan.move.x, plan.move.y);
    if (len > 0.05) {
      const k = (KID.speed * (kid.slow > 0 ? KID.slowFactor : 1) * dt) / Math.max(1, len);
      kid.pos = keepInYard({ x: kid.pos.x + plan.move.x * k, y: kid.pos.y + plan.move.y * k });
      kid.moving = true;
    }
    this.attack(kid, plan, input === undefined);
  }

  private companionPlan(kid: Kid): KidInput {
    const friend = this.kids[kid.id === 'bean' ? 'be' : 'bean'];
    if (friend.rest === 0 && friend.hearts <= this.mode.kidHearts / 2 && kid.milkCooldown === 0) {
      kid.milkCooldown = COMPANION.milkCooldown;
      this.heal(friend, COMPANION.milkHeal);
    }
    const treat = nearest(kid.pos, this.pickups, COMPANION.seekPickupRadius);
    let move: Vec = { x: 0, y: 0 };
    if (treat) move = towards(kid.pos, treat.pos);
    else {
      const d = dist(kid.pos, friend.pos);
      if (d > COMPANION.followDistance) move = towards(kid.pos, friend.pos);
      else if (d < COMPANION.personalSpace) move = d < 0.05 ? { x: 1, y: 0 } : towards(friend.pos, kid.pos);
    }
    return { move, fire: true, aim: null };
  }

  private attack(kid: Kid, plan: KidInput, isCompanion: boolean) {
    const auto = isCompanion || this.mode.autoFire;
    const target = nearest(kid.pos, this.enemies.filter((e) => e.hp > 0));
    const gap = target ? dist(kid.pos, target.pos) : Infinity;
    let id: WeaponId = isCompanion ? 'blaster' : this.chosen;
    // With automatic shooting, a bat is swapped for water while everyone is out of reach.
    if (auto && WEAPONS[id].type === 'melee' && gap > WEAPONS[id].range) id = 'blaster';
    if (kid.cooldown === 0 || !auto) kid.weapon = id;
    const w = WEAPONS[id];

    if (plan.aim) kid.aim = plan.aim;
    else if (target && gap < w.range + 1) kid.aim = towards(kid.pos, target.pos);
    else if (kid.moving) kid.aim = towards({ x: 0, y: 0 }, plan.move);
    const wants = auto ? gap <= w.range : plan.fire;
    if (!wants || kid.cooldown > 0) return;

    const pace = (isCompanion ? COMPANION.fireRateFactor : 1) * (kid.energy > 0 ? ITEM.energyRate : 1);
    kid.cooldown = 1 / (w.rate * pace);
    const damage = w.damage * weaponPower(isCompanion ? this.arsenal[this.chosen]! : this.arsenal[id]!);
    this.events.push({ type: 'attack', kid: kid.id, weapon: id });
    if (w.type === 'melee') {
      for (const e of this.enemies) {
        const d = dist(kid.pos, e.pos);
        const dir = towards(kid.pos, e.pos);
        const ahead = dir.x * kid.aim.x + dir.y * kid.aim.y;
        if (e.hp > 0 && d <= w.range + 0.2 && (ahead > 0.2 || d < 0.5)) {
          this.hurt(e, damage, { x: dir.x * w.push, y: dir.y * w.push }, id);
        }
      }
      return;
    }
    this.shoot(id, kid.pos, kid.aim, {
      damage, speed: w.speed, range: w.range, push: w.push, hitRadius: w.hitRadius, splash: w.splash,
      stun: w.stun, slow: w.slow, bounce: w.bounce,
    });
  }

  private shoot(look: Shot['look'], from: Vec, dir: Vec, o: {
    damage: number; speed: number; range: number; push: number;
    hitRadius?: number; splash?: number; stun?: number; slow?: number; bounce?: number;
  }) {
    this.shots.push({
      id: this.nextId++, look, pos: { ...from }, vel: { x: dir.x * o.speed, y: dir.y * o.speed },
      life: o.range / o.speed, damage: o.damage, push: o.push, hitRadius: o.hitRadius ?? HIT_RADIUS,
      splash: o.splash ?? 0, stun: o.stun ?? 0, slow: o.slow ?? 0, bounce: o.bounce ?? 0, hit: [],
    });
  }

  private stepShots(dt: number) {
    for (const s of this.shots) {
      s.pos = { x: s.pos.x + s.vel.x * dt, y: s.pos.y + s.vel.y * dt };
      s.life -= dt;
      const open = this.enemies.filter((e) => e.hp > 0 && !s.hit.includes(e.id));
      const enemy = nearest(s.pos, open, s.hitRadius);
      if (!enemy) continue;
      const speed = Math.hypot(s.vel.x, s.vel.y) || 1;
      const push = { x: (s.vel.x / speed) * s.push, y: (s.vel.y / speed) * s.push };
      const wet = s.splash ? open.filter((e) => dist(e.pos, enemy.pos) <= s.splash) : [enemy];
      if (s.splash) this.events.push({ type: 'boom', pos: { ...enemy.pos }, look: s.look });
      for (const e of wet) {
        e.stun = Math.max(e.stun, s.stun);
        e.slow = Math.max(e.slow, s.slow);
        this.hurt(e, s.damage, push, s.look);
      }
      const next = s.bounce > 0 ? nearest(enemy.pos, open.filter((e) => e !== enemy && e.hp > 0), 3.5) : null;
      if (next) {
        s.bounce--;
        s.hit.push(enemy.id);
        const dir = towards(s.pos, next.pos);
        s.vel = { x: dir.x * speed, y: dir.y * speed };
        s.life = 0.5;
      } else s.life = 0;
    }
    this.shots = this.shots.filter((s) => s.life > 0);
  }

  private stepTowers(dt: number) {
    const { sprinkler, tower, cannon } = this.buildings;
    const t = this.timers;
    for (const k of ['sprinkler', 'tower', 'cannon'] as const) t[k] -= dt;
    const alive = this.enemies.filter((e) => e.hp > 0);
    if (sprinkler && t.sprinkler <= 0) {
      const wet = alive.filter((e) => dist(e.pos, YARD.sprinkler) < TOWERS.sprinkler.radius);
      if (wet.length) {
        t.sprinkler = TOWERS.sprinkler.interval[sprinkler];
        this.events.push({ type: 'sprinkle' });
        for (const e of wet) {
          const away = towards(YARD.sprinkler, e.pos);
          this.hurt(e, TOWERS.sprinkler.damage[sprinkler], { x: away.x * 2.5, y: away.y * 2.5 }, 'blaster');
        }
      }
    }
    const reach = this.buildings.lamp ? TOWERS.lamp.rangeBonus : 1;
    for (const id of ['tower', 'cannon'] as const) {
      const level = id === 'tower' ? tower : cannon;
      const range = TOWERS[id].range * reach;
      if (!level || t[id] > 0) continue;
      const target = nearest(YARD[id], alive, range);
      if (!target) continue;
      t[id] = TOWERS[id].interval[level];
      const isCannon = id === 'cannon';
      this.shoot(isCannon ? 'smoke' : 'arrow', YARD[id], towards(YARD[id], target.pos), {
        damage: TOWERS[id].damage[level], speed: isCannon ? 8 : 13, range: range + 0.5, push: isCannon ? 4 : 1.5,
        splash: isCannon ? TOWERS.cannon.splash : 0,
      });
      this.events.push({ type: 'towerShot', from: id });
    }
  }

  // ---- enemies

  private hurt(e: Enemy, damage: number, push: Vec, look: Shot['look']) {
    if (e.hp <= 0) return;
    e.hp -= damage;
    const heavy = e.kind === 'thug' ? 0.35 : 1;
    e.push = { x: push.x * heavy, y: push.y * heavy };
    this.events.push({ type: 'hit', pos: { ...e.pos }, enemy: e.id, look });
    if (e.hp > 1e-6) return;
    e.hp = 0;
    this.popped++;
    this.poppedInWave++;
    this.events.push({ type: 'pop', pos: { ...e.pos }, kind: e.kind });
    for (let i = 0; i < ENEMIES[e.kind].coins + e.loot; i++) this.drop('coin', e.pos);
    if (e.kind === 'thug' || this.poppedInWave === ITEM.weaponAtPop) this.dropWeapon(e.pos);
    const luck = this.random();
    const c = ITEM.dropChance;
    if (luck < c.milk) this.drop('milk', e.pos);
    else if (luck < c.milk + c.energy) this.drop('energy', e.pos);
    else if (luck < c.milk + c.energy + c.gift) this.drop('gift', e.pos);
    else if (luck < c.milk + c.energy + c.gift + c.wand * (e.kind === 'alien' ? 8 : 1)) this.drop('wand', e.pos);
  }

  /** The next weapon not found yet; a gift box once all are found. */
  private dropWeapon(from: Vec) {
    const lying = this.pickups.map((p) => p.weapon);
    const next = WEAPON_IDS.find((w) => this.arsenal[w] === undefined && !lying.includes(w));
    if (next) this.drop('weapon', from, next);
    else this.drop('gift', from);
  }

  /** Treats always land inside the yard, even if the enemy was outside the fence. */
  private drop(kind: Pickup['kind'], from: Vec, weapon?: WeaponId) {
    const jitter = () => (this.random() - 0.5) * 1.5;
    const edge = YARD.size - 1.1;
    const pos = keepInYard({ x: Math.min(edge, from.x) + jitter(), y: Math.min(edge, from.y) + jitter() });
    this.pickups.push({ id: this.nextId++, kind, weapon, pos, from: { ...from }, age: 0 });
  }

  private stepEnemy(e: Enemy, dt: number) {
    if (e.hp <= 0) return;
    e.age += dt;
    e.pos = { x: e.pos.x + e.push.x * dt, y: e.pos.y + e.push.y * dt };
    const fade = Math.exp(-6 * dt);
    e.push = { x: e.push.x * fade, y: e.push.y * fade };
    e.slow = Math.max(0, e.slow - dt);
    if (e.stun > 0) { e.stun = Math.max(0, e.stun - dt); return; }

    const def = ENEMIES[e.kind];
    const lamp = this.buildings.lamp;
    const lit = lamp > 0 && [YARD.lamp, YARD.lamp2].some((l) => dist(e.pos, l) < TOWERS.lamp.radius[lamp]);
    const speed = def.speed * this.mode.speed * (e.slow > 0 ? 0.4 : 1) * (lit ? TOWERS.lamp.slow[lamp] : 1);

    switch (e.state) {
      case 'approach':
        if (e.kind === 'dizzy') { // sways from side to side
          const sway = Math.cos(e.age * 2.4) * 1.3 * dt;
          e.pos = { x: e.pos.x + e.outward.y * sway, y: e.pos.y + e.outward.x * sway };
        }
        if (!this.walk(e, e.entry, speed, dt)) break;
        if (def.style === 'ram') { e.state = 'ram'; e.timer = ENEMY.ramInterval / 2; }
        else { e.state = 'climbIn'; e.timer = ENEMY.climbTime; this.events.push({ type: 'climb' }); }
        break;
      case 'ram':
        if (dist(e.pos, e.entry) > 0.3) { this.walk(e, e.entry, speed, dt); break; }
        e.timer -= dt * (e.slow > 0 ? 0.5 : 1);
        if (e.timer <= 0) {
          e.timer = ENEMY.ramInterval;
          this.fence.hearts = Math.max(0, this.fence.hearts - def.power);
          const atGate = e.outward.y > 0 && Math.abs(e.entry.x - YARD.gate.x) < 1;
          this.events.push({ type: 'ram', pos: { x: e.entry.x - e.outward.x * 0.65, y: e.entry.y - e.outward.y * 0.65 }, atGate });
        }
        break;
      case 'climbIn':
      case 'climbOut': {
        const dir = e.state === 'climbIn' ? -1 : 1;
        const v = (1.6 / ENEMY.climbTime) * dir;
        e.pos = { x: e.pos.x + e.outward.x * v * dt, y: e.pos.y + e.outward.y * v * dt };
        e.timer -= dt;
        if (e.timer > 0) break;
        if (dir > 0) { e.state = 'leave'; e.timer = 4; }
        else { e.state = def.style === 'hover' ? 'hover' : 'prowl'; e.timer = 1.5; }
        break;
      }
      case 'prowl': {
        const coin = nearest(e.pos, this.pickups.filter((p) => p.kind === 'coin' && p.age > 0.6));
        if (!this.walk(e, coin?.pos ?? YARD.porch, speed, dt)) break;
        if (coin) {
          this.pickups = this.pickups.filter((p) => p !== coin);
          this.grab(e, 1);
        } else { e.state = 'steal'; e.timer = ENEMY.stealTime; }
        break;
      }
      case 'steal':
        e.timer -= dt;
        if (e.timer <= 0) {
          const taken = Math.min(def.power - e.loot, this.coins);
          this.coins -= taken;
          this.grab(e, taken);
          e.state = 'flee';
        }
        break;
      case 'flee': {
        const edge = { x: e.entry.x - e.outward.x * 0.6, y: e.entry.y - e.outward.y * 0.6 };
        if (this.walk(e, edge, speed * 1.15, dt)) {
          e.state = 'climbOut';
          e.timer = ENEMY.climbTime;
          this.events.push({ type: 'climb' });
        }
        break;
      }
      case 'leave':
        e.timer -= dt;
        e.pos = { x: e.pos.x + e.outward.x * speed * 1.5 * dt, y: e.pos.y + e.outward.y * speed * 1.5 * dt };
        break;
      case 'hover': {
        const kid = nearest(e.pos, [this.kids.bean, this.kids.be].filter((k) => k.rest === 0));
        if (!kid) break;
        if (dist(e.pos, kid.pos) > 2.4) this.walk(e, kid.pos, speed, dt);
        e.timer -= dt;
        if (e.timer > 0) break;
        e.timer = ENEMY.ringEvery;
        const dir = towards(e.pos, kid.pos);
        this.rings.push({
          id: this.nextId++, pos: { ...e.pos }, vel: { x: dir.x * ENEMY.ringSpeed, y: dir.y * ENEMY.ringSpeed },
          life: ENEMY.ringRange / ENEMY.ringSpeed,
        });
        this.events.push({ type: 'ring' });
        break;
      }
    }
    if (['prowl', 'steal', 'flee', 'hover'].includes(e.state)) e.pos = keepInYard(e.pos);
    this.bumpKids(e);
  }

  private grab(e: Enemy, coins: number) {
    e.loot += coins;
    if (coins > 0) this.events.push({ type: 'steal' });
    if (e.loot >= ENEMIES[e.kind].power) e.state = 'flee';
  }

  /** Move towards a point; true once it is reached. */
  private walk(e: Enemy, to: Vec, speed: number, dt: number): boolean {
    const d = dist(e.pos, to);
    if (d < 0.25) return true;
    const dir = towards(e.pos, to);
    const s = Math.min(d, speed * dt);
    e.pos = { x: e.pos.x + dir.x * s, y: e.pos.y + dir.y * s };
    return false;
  }

  private bumpKids(e: Enemy) {
    for (const kid of [this.kids.bean, this.kids.be]) {
      if (kid.rest > 0 || kid.grace > 0 || dist(kid.pos, e.pos) > ENEMY.bumpRadius) continue;
      kid.hearts--;
      kid.grace = KID.bumpGrace;
      this.events.push({ type: 'bump', kid: kid.id });
      if (kid.hearts <= 0) {
        kid.rest = KID.restTime;
        this.events.push({ type: 'rest', kid: kid.id });
      }
    }
  }

  private stepRings(dt: number) {
    for (const r of this.rings) {
      r.pos = { x: r.pos.x + r.vel.x * dt, y: r.pos.y + r.vel.y * dt };
      r.life -= dt;
      const kid = nearest(r.pos, [this.kids.bean, this.kids.be].filter((k) => k.rest === 0), 0.5);
      if (!kid) continue;
      r.life = 0;
      kid.slow = KID.slowTime;
      this.events.push({ type: 'slowed', kid: kid.id });
    }
    this.rings = this.rings.filter((r) => r.life > 0);
  }

  // ---- treats

  private stepPickups(dt: number) {
    for (const p of this.pickups) p.age += dt;
    for (const kid of [this.kids.bean, this.kids.be]) {
      if (kid.rest > 0) continue;
      const taken: Pickup[] = [];
      for (const p of this.pickups) {
        if (p.age < 0.5) continue;
        const d = dist(p.pos, kid.pos);
        if (d < KID.pickupRadius) taken.push(p);
        else if (d < KID.magnetRadius) {
          const dir = towards(p.pos, kid.pos);
          p.pos = { x: p.pos.x + dir.x * 5 * dt, y: p.pos.y + dir.y * 5 * dt };
        }
      }
      if (!taken.length) continue;
      this.pickups = this.pickups.filter((p) => !taken.includes(p));
      for (const p of taken) this.collect(p, kid);
    }
  }

  private collect(p: Pickup, kid: Kid) {
    const hero = this.kids[this.hero];
    switch (p.kind) {
      case 'coin': this.coins++; this.events.push({ type: 'coin' }); break;
      case 'milk':
        this.events.push({ type: 'milk' });
        this.heal(kid, 2);
        this.heal(kid === this.kids.bean ? this.kids.be : this.kids.bean, 1);
        break;
      case 'energy': // boosts always help the player, whoever picks them up
        this.events.push({ type: 'energy' });
        hero.energy = ITEM.energyTime;
        this.heal(hero, 1);
        break;
      case 'wand':
        this.events.push({ type: 'wand' });
        hero.energy = ITEM.energyTime;
        for (const k of [this.kids.bean, this.kids.be]) this.heal(k, this.mode.kidHearts);
        for (const e of this.enemies) e.stun = Math.max(e.stun, ITEM.dazzle);
        break;
      case 'gift': this.openGift(); break;
      case 'weapon':
        this.arsenal[p.weapon!] ??= 0;
        this.events.push({ type: 'newWeapon', weapon: p.weapon! });
        this.choose(p.weapon!);
        break;
    }
  }

  private heal(kid: Kid, hearts: number) {
    if (kid.rest > 0 || kid.hearts >= this.mode.kidHearts) return;
    kid.hearts = Math.min(this.mode.kidHearts, kid.hearts + hearts);
    this.events.push({ type: 'heal', kid: kid.id });
  }

  private checkEnd(dt: number) {
    if (this.fence.hearts <= 0) {
      this.phase = 'timeout';
      this.events.push({ type: 'timeout' });
      return;
    }
    if (this.remaining > 0) return;
    this.clearTimer -= dt;
    if (this.clearTimer > 0) return;
    const left = this.pickups; // nothing is left behind
    this.pickups = [];
    for (const p of left) this.collect(p, this.kids[this.hero]);
    this.shots = [];
    this.rings = [];
    this.fence.hearts = Math.min(this.fence.max, this.fence.hearts + BREAK_REPAIR);
    this.softness = 1;
    if (this.wave + 1 < this.waveCount) {
      this.phase = 'cleared';
      this.freePicks = this.mode.freePick ? 1 : 0;
      this.events.push({ type: 'cleared' });
    } else {
      this.phase = 'won';
      this.events.push({ type: 'won' });
    }
  }
}
