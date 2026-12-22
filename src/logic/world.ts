// Author: Vu Le Minh
// The whole game as plain data and rules. No graphics, sound or timers in here:
// a scene calls step() every frame, draws the state and reacts to the events.
import {
  BLASTER, COMPANION, COST, ENEMY, GATE_REPAIR, KID, MODES, SPRINKLER, YARD,
  type Difficulty, type EnemyKind, type Mode, type UpgradeId,
} from '../config/tuning';
import { dist, keepInYard, nearest, towards } from './geometry';
import type { Enemy, GameEvent, Kid, KidId, KidInput, Phase, Pickup, Shot, Vec } from './types';

export const UPGRADES: readonly UpgradeId[] = ['blaster', 'sprinkler', 'gate'];

const CLEAR_DELAY = 1.2;

export class World {
  readonly mode: Mode;
  phase: Phase = 'playing';
  wave = 0;
  kids: Record<KidId, Kid>;
  enemies: Enemy[] = [];
  shots: Shot[] = [];
  pickups: Pickup[] = [];
  gate: { hearts: number; max: number };
  coins = 0;
  popped = 0;
  levels: Record<UpgradeId, number> = { blaster: 0, sprinkler: 0, gate: 0 };

  private queue: EnemyKind[] = [];
  private spawnTimer = 0;
  private sprinkleTimer = 0;
  private clearTimer = 0;
  private nextId = 1;
  private events: GameEvent[] = [];
  private upgradedThisBreak = false;

  constructor(
    readonly difficulty: Difficulty,
    readonly hero: KidId,
    private readonly random: () => number = Math.random,
  ) {
    this.mode = MODES[difficulty];
    this.gate = { hearts: this.mode.gateHearts, max: this.mode.gateHearts };
    this.kids = { bean: this.newKid('bean'), be: this.newKid('be') };
    this.startWave(0);
  }

  get waveCount() { return this.mode.waves.length; }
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

  /** After a Time Out: same wave, full gate, coins and upgrades kept. */
  retryWave() {
    if (this.phase !== 'timeout') return;
    this.gate.hearts = this.gate.max;
    this.startWave(this.wave);
  }

  private startWave(index: number) {
    this.wave = index;
    this.phase = 'playing';
    this.enemies = [];
    this.shots = [];
    this.pickups = [];
    this.kids = { bean: this.newKid('bean'), be: this.newKid('be') };
    const { dog, cat } = this.mode.waves[index];
    this.queue = mix(dog, cat);
    this.spawnTimer = 1.5;
    this.clearTimer = CLEAR_DELAY;
    this.upgradedThisBreak = false;
  }

  private newKid(id: KidId): Kid {
    return {
      id, pos: id === 'bean' ? { x: 5, y: 7.6 } : { x: 3.6, y: 8 }, aim: { x: 0, y: 1 }, moving: false,
      hearts: this.mode.kidHearts, rest: 0, grace: 0, cooldown: 0, milkCooldown: 0,
    };
  }

  // ---- upgrades ---------------------------------------------------------

  upgradeCost(id: UpgradeId): number | null {
    if (id === 'gate') return COST.gate[0];
    return COST[id][this.levels[id]] ?? null; // null = already at the top level
  }

  canUpgrade(id: UpgradeId): boolean {
    const cost = this.upgradeCost(id);
    if (this.phase !== 'cleared' || cost === null) return false;
    return this.mode.freeUpgrade ? !this.upgradedThisBreak : this.coins >= cost;
  }

  upgrade(id: UpgradeId): boolean {
    if (!this.canUpgrade(id)) return false;
    if (this.mode.freeUpgrade) this.upgradedThisBreak = true;
    else this.coins -= this.upgradeCost(id)!;
    this.levels[id]++;
    if (id === 'gate') {
      this.gate.max += GATE_REPAIR.extraMax;
      this.gate.hearts = Math.min(this.gate.max, this.gate.hearts + GATE_REPAIR.heal);
    }
    this.events.push({ type: 'upgrade', id });
    return true;
  }

  // ---- simulation -------------------------------------------------------

  /** Kids missing from `inputs` play by themselves as the companion. */
  step(dt: number, inputs: Partial<Record<KidId, KidInput>>) {
    if (this.phase !== 'playing') return;
    this.spawn(dt);
    for (const kid of [this.kids.bean, this.kids.be]) this.stepKid(kid, dt, inputs[kid.id]);
    this.stepShots(dt);
    this.stepSprinkler(dt);
    for (const e of this.enemies) this.stepEnemy(e, dt);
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
    let entry: Vec;
    let outward: Vec = { x: 0, y: 1 };
    if (kind === 'dog') {
      const lane = (this.nextId % 3) - 1; // three dogs fit side by side at the gate
      entry = { x: YARD.gate.x + lane * 0.8, y: YARD.size + 0.7 };
    } else if (this.random() < 0.5) {
      entry = { x: 5.5 + this.random() * 3.5, y: YARD.size };
    } else {
      entry = { x: YARD.size, y: 3 + this.random() * 6 };
      outward = { x: 1, y: 0 };
    }
    const enemy: Enemy = {
      id: this.nextId++, kind, hp: this.mode.hits[kind], state: 'approach', timer: 0, entry, outward,
      pos: { x: entry.x + outward.x * ENEMY.spawnDistance, y: entry.y + outward.y * ENEMY.spawnDistance },
      push: { x: 0, y: 0 }, loot: 0,
    };
    this.enemies.push(enemy);
    return enemy;
  }

  private stepKid(kid: Kid, dt: number, input: KidInput | undefined) {
    kid.grace = Math.max(0, kid.grace - dt);
    kid.cooldown = Math.max(0, kid.cooldown - dt);
    kid.milkCooldown = Math.max(0, kid.milkCooldown - dt);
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
      const k = (KID.speed * dt) / Math.max(1, len);
      kid.pos = keepInYard({ x: kid.pos.x + plan.move.x * k, y: kid.pos.y + plan.move.y * k });
      kid.moving = true;
    }
    this.fire(kid, plan, input === undefined);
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

  private fire(kid: Kid, plan: KidInput, isCompanion: boolean) {
    const target = nearest(kid.pos, this.enemies, BLASTER.range);
    if (plan.aim) kid.aim = plan.aim;
    else if (target) kid.aim = towards(kid.pos, target.pos);
    else if (kid.moving) kid.aim = towards({ x: 0, y: 0 }, plan.move);
    const auto = isCompanion || this.mode.autoFire;
    const wants = auto ? target !== null : plan.fire;
    if (!wants || kid.cooldown > 0) return;
    kid.cooldown = 1 / (BLASTER.shotsPerSecond * (isCompanion ? COMPANION.fireRateFactor : 1));
    this.shots.push({
      id: this.nextId++, pos: { ...kid.pos },
      vel: { x: kid.aim.x * BLASTER.shotSpeed, y: kid.aim.y * BLASTER.shotSpeed },
      life: BLASTER.range / BLASTER.shotSpeed, damage: BLASTER.damageByLevel[this.levels.blaster],
    });
    this.events.push({ type: 'shoot', kid: kid.id });
  }

  private stepShots(dt: number) {
    for (const s of this.shots) {
      s.pos = { x: s.pos.x + s.vel.x * dt, y: s.pos.y + s.vel.y * dt };
      s.life -= dt;
      const enemy = nearest(s.pos, this.enemies.filter((e) => e.hp > 0), BLASTER.hitRadius);
      if (!enemy) continue;
      s.life = 0;
      this.hurt(enemy, s.damage, { x: s.vel.x * 0.25, y: s.vel.y * 0.25 });
    }
    this.shots = this.shots.filter((s) => s.life > 0);
  }

  private stepSprinkler(dt: number) {
    const interval = SPRINKLER.intervalByLevel[this.levels.sprinkler];
    if (!interval) return;
    this.sprinkleTimer -= dt;
    if (this.sprinkleTimer > 0) return;
    const wet = this.enemies.filter((e) => e.hp > 0 && dist(e.pos, YARD.sprinkler) < SPRINKLER.radius);
    if (!wet.length) return;
    this.sprinkleTimer = interval;
    this.events.push({ type: 'sprinkle' });
    for (const e of wet) {
      const away = towards(YARD.sprinkler, e.pos);
      this.hurt(e, SPRINKLER.damage, { x: away.x * 2.5, y: away.y * 2.5 });
    }
  }

  private hurt(e: Enemy, damage: number, push: Vec) {
    e.hp -= damage;
    e.push = push;
    this.events.push({ type: 'hit', pos: { ...e.pos }, enemy: e.id });
    if (e.hp > 0) return;
    this.popped++;
    this.events.push({ type: 'pop', pos: { ...e.pos }, kind: e.kind });
    const def = ENEMY[e.kind];
    for (let i = 0; i < def.coins + e.loot; i++) this.drop('coin', e.pos);
    if (this.random() < def.milkChance) this.drop('milk', e.pos);
  }

  /** Treats always land inside the yard, even if the enemy was outside the fence. */
  private drop(kind: Pickup['kind'], from: Vec) {
    const jitter = () => (this.random() - 0.5) * 1.6;
    const inner = Math.min(YARD.size - 1.2, from.y);
    const pos = keepInYard({ x: Math.min(YARD.size - 1.2, from.x) + jitter(), y: inner + jitter() });
    this.pickups.push({ id: this.nextId++, kind, pos, from: { ...from }, age: 0 });
  }

  private stepEnemy(e: Enemy, dt: number) {
    if (e.hp <= 0) return;
    const def = ENEMY[e.kind];
    const speed = def.speed * this.mode.speed;
    e.pos = { x: e.pos.x + e.push.x * dt, y: e.pos.y + e.push.y * dt };
    const fade = Math.exp(-6 * dt);
    e.push = { x: e.push.x * fade, y: e.push.y * fade };

    switch (e.state) {
      case 'approach':
        if (!this.walk(e, e.entry, speed, dt)) break;
        if (e.kind === 'dog') { e.state = 'ram'; e.timer = ENEMY.ramInterval / 2; }
        else { e.state = 'jumpIn'; e.timer = ENEMY.jumpTime; this.events.push({ type: 'jump' }); }
        break;
      case 'ram':
        if (dist(e.pos, e.entry) > 0.3) { this.walk(e, e.entry, speed, dt); break; }
        e.timer -= dt;
        if (e.timer <= 0) {
          e.timer = ENEMY.ramInterval;
          this.gate.hearts = Math.max(0, this.gate.hearts - 1);
          this.events.push({ type: 'gateHit' });
        }
        break;
      case 'jumpIn':
      case 'jumpOut': {
        const dir = e.state === 'jumpIn' ? -1 : 1;
        const v = (1.6 / ENEMY.jumpTime) * dir;
        e.pos = { x: e.pos.x + e.outward.x * v * dt, y: e.pos.y + e.outward.y * v * dt };
        e.timer -= dt;
        if (e.timer > 0) break;
        if (dir < 0) e.state = 'prowl';
        else { e.state = 'leave'; e.timer = 4; }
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
        if (e.timer > 0) break;
        {
          const taken = Math.min(ENEMY.stealAmount, this.coins);
          this.coins -= taken;
          this.grab(e, taken);
          e.state = 'flee';
        }
        break;
      case 'flee': {
        const edge = { x: e.entry.x - e.outward.x * 0.6, y: e.entry.y - e.outward.y * 0.6 };
        if (this.walk(e, edge, speed * 1.15, dt)) {
          e.state = 'jumpOut';
          e.timer = ENEMY.jumpTime;
          this.events.push({ type: 'jump' });
        }
        break;
      }
      case 'leave':
        e.timer -= dt;
        e.pos = { x: e.pos.x + e.outward.x * speed * 1.5 * dt, y: e.pos.y + e.outward.y * speed * 1.5 * dt };
        break;
    }
    if (e.state === 'prowl' || e.state === 'steal' || e.state === 'flee') e.pos = keepInYard(e.pos);
    this.bumpKids(e);
  }

  private grab(e: Enemy, coins: number) {
    e.loot += coins;
    if (coins > 0) this.events.push({ type: 'steal' });
    if (e.loot >= ENEMY.stealAmount) e.state = 'flee';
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

  private stepPickups(dt: number) {
    for (const p of this.pickups) p.age += dt;
    for (const kid of [this.kids.bean, this.kids.be]) {
      if (kid.rest > 0) continue;
      this.pickups = this.pickups.filter((p) => {
        if (p.age < 0.4) return true;
        const d = dist(p.pos, kid.pos);
        if (d < KID.pickupRadius) { this.collect(p, kid); return false; }
        if (d < KID.magnetRadius) {
          const dir = towards(p.pos, kid.pos);
          p.pos = { x: p.pos.x + dir.x * 5 * dt, y: p.pos.y + dir.y * 5 * dt };
        }
        return true;
      });
    }
  }

  private collect(p: Pickup, kid: Kid) {
    if (p.kind === 'coin') {
      this.coins++;
      this.events.push({ type: 'coin' });
    } else {
      this.events.push({ type: 'milk' });
      this.heal(this.kids.bean === kid ? this.kids.bean : this.kids.be, 2);
    }
  }

  private heal(kid: Kid, hearts: number) {
    kid.hearts = Math.min(this.mode.kidHearts, kid.hearts + hearts);
    this.events.push({ type: 'heal', kid: kid.id });
  }

  private checkEnd(dt: number) {
    if (this.gate.hearts <= 0) {
      this.phase = 'timeout';
      this.events.push({ type: 'timeout' });
      return;
    }
    if (this.remaining > 0) return;
    this.clearTimer -= dt;
    if (this.clearTimer > 0) return;
    this.coins += this.pickups.filter((p) => p.kind === 'coin').length; // nothing is left behind
    this.pickups = [];
    this.phase = this.wave + 1 < this.waveCount ? 'cleared' : 'won';
    this.events.push({ type: this.phase === 'won' ? 'won' : 'cleared' });
  }
}

/** Spread two kinds evenly through one queue. */
function mix(dogs: number, cats: number): EnemyKind[] {
  const total = dogs + cats;
  const out: EnemyKind[] = [];
  let placed = 0;
  for (let i = 1; i <= total; i++) {
    const due = Math.floor((i * cats) / total);
    out.push(due > placed ? 'cat' : 'dog');
    placed = due;
  }
  return out;
}
