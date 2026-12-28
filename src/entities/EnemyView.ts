// Author: Vu Le Minh
// One visitor: which movement it shows in every situation, and the marks around it.
import * as Phaser from 'phaser';
import { visitorModel } from '../config/models';
import { BOSS, BOSSES, FIT, FORMS, THROWER, VISITORS, type VisitorKind } from '../config/tuning';
import type { Enemy, EnemyState, Vec } from '../logic/types';
import { climbTime } from '../logic/visitors';
import { Actor, turnOf, type Move } from '../three/Actor';
import type { Decal } from '../three/Decals';
import { boxOf } from '../three/models';
import type { Stage } from '../three/Stage';
import type { Pose } from './bossShow';
import { depthOf } from './iso';

const isBig = (kind: VisitorKind) => kind in BOSSES;
/** Small visitors are drawn a little bigger than life next to the house, so that children see them well. */
const SIZE: Partial<Record<VisitorKind, number>> = {
  dog: 1.55, cat: 1.5, fox: 1.5, jelly: 1.35, frostling: 1.4, balloon: 1.35, thug: 1.25, bear: 1.25, waffle: 1.25, thief: 1.3, dizzy: 1.35, zombie: 1.35, eraser: 1.3, cookie: 1.3, donut: 1.25, pudding: 1.4,
  kappa: 1.3, rainboy: 1.35, terubozu: 1.3, kasa: 1.2, toad: 1.25, amabie: 1.35, sawagani: 1.3, umibozu: 1.2, namazu: 1.25,
  slime: 1.15, frostking: 1.15, ufo: 1.15, snowman: 1.05, yeti: 1.15, golem: 1.1, snowbot: 1.05, robot: 1.1, trash: 1.2, pumpkin: 1.15, bellmecha: 1.15, cakeking: 1.05, aquadragon: 1.1,
  tokkuri: 1.1, tanuki: 1.1, yukionna: 1.1, kawataro: 1.05, daruma: 1.1, fuji: 1.05, komainu: 1.05, shisa: 1.05, takoyaki: 1.05, onigiri: 1.1, taiyaki: 1.1, ramen: 1.05, oni: 1.05, tengu: 1.1, nekomata: 1, kyubi: 1.05,
  nurikabe: 1.3, azuki: 1.3, moonface: 1.3, karakasa: 1.25, kodama: 1.35, yatai: 1.25, andon: 1,
};
const WINDUP = 0.35; // seconds of a thrower's swing before the throw
const SMALL = 0.7; // visitors who come in threes
export const sizeOf = (kind: VisitorKind) => (SIZE[kind] ?? 1.4) * (VISITORS[kind].trio ? SMALL : 1);
/** How fast the legs go for one tile per second. */
const PACE = 0.95;
const PRESS = 0.26;
const LANE = 1.15; // how wide the arrows and the furrow of a charge are, in tiles
const FURROW = 1;

export class EnemyView {
  private actor: Actor;
  private size: number;
  private high: number;
  private wide: number;
  private loot: Phaser.GameObjects.Image;
  private stars: Phaser.GameObjects.Image;
  private bar: Phaser.GameObjects.Graphics;
  private lane: Decal | null = null; // the arrows where a charge will go
  private furrow: Decal | null = null;
  private laneFrom: Vec | null = null;
  private smoke = 0; // seconds until the next flame or feather
  private roaring = 0;
  private steps = 0;
  private flash = 0;
  private jolt = 0; // seconds left of the jump after a hit
  private calm = 0; // seconds until it may jump again
  private blow = 0; // seconds left of a bump or a throw
  private last: Vec | null = null;
  private speed = 0;
  private heading = 0;
  private lastTimer = 0;
  private lastAct: string | null = null;
  private spin = 0;
  private pressed = 0; // seconds left of lying flat after a hit that fits
  private state: EnemyState | null = null;
  private whole = 1; // how long the current state lasts
  /** How it stands while it turns up; 'soon' = not to be seen yet. */
  pose: Pose | 'soon' | null = null;
  /** Called with every step of a giant. */
  onStep?: () => void;

  constructor(scene: Phaser.Scene, private stage: Stage, private kind: VisitorKind, id: number) {
    const name = visitorModel(kind, id);
    this.size = sizeOf(kind);
    this.actor = new Actor(name, { size: this.size });
    const box = boxOf(name);
    this.high = box.max.y * this.size;
    this.wide = Math.min(box.max.x - box.min.x, 1.7) * this.size * 79;
    stage.add(this.actor.group);
    this.loot = scene.add.image(0, 0, 'coin').setScale(0.32).setVisible(false);
    this.stars = scene.add.image(0, 0, 'spiral').setVisible(false);
    this.bar = scene.add.graphics();
  }

  /** Which way it looks, for whoever takes over from here. */
  get turn() { return this.actor.turn; }

  isAt(kind: VisitorKind, at: Vec) { return kind === this.kind && !!this.last && Math.hypot(this.last.x - at.x, this.last.y - at.y) < 0.3; }

  /** The way a boss says hello. */
  roar(seconds: number) {
    this.roaring = seconds;
    this.actor.restart('attack', seconds * 0.8);
    this.actor.squash(4);
  }

  /** `fit` is the factor of the weapon: a good hit squashes it flat, a bad one hardly shows. */
  hit(fit = 1) {
    if (fit < 1) { this.flash = 0.04; return; }
    this.flash = 0.12;
    if (fit >= FIT.good) this.pressed = PRESS;
    this.actor.squash(isBig(this.kind) ? 1.4 : 7);
    if (this.calm > 0 || this.blow > 0 || isBig(this.kind)) return;
    this.jolt = 0.3;
    this.calm = 0.75;
    this.actor.restart('hurt', 0.45);
  }

  update(e: Enemy, dt: number) {
    for (const k of ['flash', 'jolt', 'calm', 'blow', 'roaring', 'pressed'] as const) this[k] = Math.max(0, this[k] - dt);
    if (this.last && dt > 0) {
      const step = { x: e.pos.x - this.last.x, y: e.pos.y - this.last.y };
      const v = Math.hypot(step.x, step.y) / dt;
      this.speed += (v - this.speed) * Math.min(1, dt * 10);
      if (v > 0.15 && this.flash === 0) this.heading = turnOf(step);
    } else if (!this.last) this.heading = turnOf({ x: -e.outward.x, y: -e.outward.y });
    this.last = { ...e.pos };

    if (e.state !== this.state) { this.state = e.state; this.whole = Math.max(0.05, e.timer); }
    const b = e.boss;
    const giant = VISITORS[this.kind].group === 'giant';
    const still = e.stun > 0;
    const fx = e.fx?.kind;
    const { actor } = this;
    let lift = this.kind === 'balloon' ? 0.55 + Math.sin(e.age * 3) * 0.1 : 0;
    if (e.bubble > 0) lift += 0.25 + Math.sin(e.age * 5) * 0.06 + Math.min(1, e.bubble * 2) * 0.12;
    if (e.state === 'climbIn' || e.state === 'climbOut') lift += Math.sin((e.timer / climbTime(VISITORS[this.kind])) * Math.PI) * (VISITORS[this.kind].style === 'jump' ? 1.35 : 0.95);
    if (e.state === 'pounce') lift += Math.sin((e.timer / this.whole) * Math.PI) * 0.55;
    if (e.state === 'flung') lift += Math.sin((e.timer / this.whole) * Math.PI) * 2.3;
    let [wide, tall, lean] = [1, 1, 0];
    let goal = this.heading;
    let push = 0;

    // ---- the movement for what it is doing
    let move: Move = { name: 'walk', pace: Phaser.Math.Clamp((this.speed / this.size) * PACE, 0.7, 2.6) };
    if (['steal', 'hover', 'drift', 'crouch', 'throw'].includes(e.state) || this.speed < 0.12) move = { name: 'idle' };
    if (e.state === 'ram') {
      goal = turnOf({ x: -e.outward.x, y: -e.outward.y });
      // The timer jumps up at every bump: that is the moment to hit.
      if (e.timer > this.lastTimer + 0.5 && !still) { this.blow = 0.5; actor.restart('attack', 0.55); }
      // Leans back and crouches, then throws itself against the fence.
      const wind = still || this.blow > 0.2 ? 0 : Phaser.Math.Clamp((0.5 - e.timer) / 0.36, 0, 1);
      const lunge = this.blow > 0.3 ? Math.sin(((0.5 - this.blow) / 0.2) * Math.PI) : 0;
      push = lunge * 0.34 - wind * 0.2;
      wide *= 1 + wind * 0.08;
      tall *= 1 - wind * 0.15;
      lean = wind * Math.sin(e.age * 46) * 0.03;
      if (b && !still) lift += Math.sin((1 - Math.min(1, e.timer / 0.7)) * Math.PI) * 0.9;
    }
    if (e.aim && (e.state === 'crouch' || e.state === 'pounce')) {
      goal = turnOf({ x: e.aim.x - e.pos.x, y: e.aim.y - e.pos.y });
      if (e.state === 'pounce') { move = { name: actor.can('jump') ? 'jump' : 'walk', pace: 2.2, blend: 30 }; wide *= 0.9; tall *= 1.12; }
      else { // low on the ground, shivering more and more
        const wind = 1 - e.timer / this.whole;
        wide *= 1 + 0.2 * wind;
        tall *= 1 - 0.34 * wind;
        lean = Math.sin(e.age * 55) * 0.06 * wind;
      }
    }
    if (e.state === 'throw') {
      goal = turnOf({ x: -e.outward.x, y: -e.outward.y });
      // The arm swings a little before the thing leaves the hand.
      if (e.timer < WINDUP && this.lastTimer >= WINDUP && e.hush === 0 && !still) { this.blow = WINDUP * 2; actor.restart('attack', WINDUP * 2); }
      if (e.timer > THROWER.every - 0.2 && !still) push = 0.12;
    }
    if (e.state === 'flung') { this.spin += dt * 16; move = { name: 'hurt', blend: 30 }; }
    this.lastTimer = e.timer;
    if (this.pressed > 0) {
      const k = Math.sin((this.pressed / PRESS) * Math.PI) * (b ? 0.25 : giant ? 0.5 : 1);
      wide *= 1 + 0.38 * k;
      tall *= 1 - 0.52 * k;
    }
    if (b) {
      if (b.act !== this.lastAct && b.act) {
        if (b.act === 'stomp') actor.restart('jump', b.windTotal * 1.05);
        else if (b.act !== 'charge') { this.blow = Math.min(1, b.windTotal); actor.restart('attack', Math.min(1.1, b.windTotal)); }
      }
      this.lastAct = b.act;
      const wound = b.act ? Phaser.Math.Clamp(1 - b.wind / b.windTotal, 0, 1) : 0;
      if (b.act && b.act !== 'stomp' && b.act !== 'charge') { // deep breath, then up on the toes
        const breath = Math.sin(Math.min(1, wound * 1.25) * Math.PI * 1.5) * 0.12;
        wide *= 1 + breath * 0.6;
        tall *= 1 - breath;
      }
      if (b.act === 'stomp') { move = { name: 'jump', blend: 30 }; lift += Math.sin(wound * Math.PI) * 0.7; }
      if (b.act === 'charge') {
        if (b.lane) goal = turnOf({ x: b.lane.x - e.pos.x, y: b.lane.y - e.pos.y });
        if (b.wind > 0) { wide = 1 + wound * 0.12; tall = 1 - wound * 0.14; lean = Math.sin(e.age * 40) * 0.03; move = { name: 'idle' }; } // crouches and shivers
        else move = actor.can('roll') ? { name: 'roll', pace: 1.3, blend: 20 } : { name: 'walk', pace: 2.6 };
      } else if (this.speed < 0.3 && e.state === 'boss') goal = Math.PI / 4; // looks at the viewer
    }
    if (this.blow > 0 && move.name !== 'jump') move = { name: 'attack', blend: 30 };
    if (still) { move = { name: 'idle', pace: 1.6 }; goal = actor.turn; lean = Math.sin(e.age * 6) * 0.12; }
    if (this.jolt > 0) move = { name: 'hurt', blend: 30 };
    if (this.roaring > 0) {
      move = { name: 'attack', blend: 30 };
      goal = Math.PI / 4;
      const swell = Math.sin(Math.min(1, this.roaring * 2.5) * (Math.PI / 2));
      tall *= 1 + 0.12 * swell;
      wide *= 1 + 0.05 * swell + Math.sin(e.age * 60 + this.roaring * 70) * 0.012;
    }
    if (move.name === 'walk') { // hops and waddles along
      const step = actor.phase('walk');
      lift += Math.abs(Math.sin(step * Math.PI * 2)) * 0.05 * this.size;
      lean += Math.sin(step * Math.PI * 2) * (b ? 0.045 : 0.06);
      if (Math.floor(step * 2) !== this.steps) { this.steps = Math.floor(step * 2); if (giant) this.onStep?.(); if (b || giant) this.stage.fx.spray('dust', { x: e.pos.x, y: 0.1, z: e.pos.y }, { count: 3, reach: 0.7, size: 0.3, time: 0.45, up: 0.2 }); }
    }
    if (e.slow > 0 && move.pace) move.pace *= 0.6;
    if (fx === 'ice' || fx === 'ruler') move = { ...move, pace: 0 };

    // ---- what a grown-up's weapon does to it, softer on a boss
    if (fx) {
      const k = Math.min(1, e.fx!.time * 4, (FORMS[fx].time - e.fx!.time) * 8 + 0.3) * (b ? 0.4 : 1);
      if (fx === 'laser') { wide *= 1 - 0.45 * k; tall *= 1 - 0.45 * k; lean += Math.sin(e.age * 50) * 0.05; }
      if (fx === 'pan') { wide *= 1 + 0.4 * k; tall *= 1 - 0.58 * k; lift = 0; }
      if (fx === 'shuttle' || fx === 'slugger') this.spin += dt * 9 * k;
      if (fx === 'ruler') { wide *= 1 - 0.24 * k; tall *= 1 + 0.24 * k; } // stands up straight
      if (fx === 'chalk') lean += Math.sin(e.age * 38) * 0.05 * k;
      if (fx === 'fire') { lift += Math.abs(Math.sin(e.age * 13)) * 0.28 * k; lean += Math.sin(e.age * 26) * 0.08; }
    } else if (e.state !== 'flung') this.spin = 0;

    const { pose } = this;
    actor.group.visible = pose !== 'soon';
    if (pose && pose !== 'soon') { lift = pose.lift; wide *= pose.wide; tall *= pose.tall; goal = Math.PI / 4; }
    const { figure, look } = actor;
    actor.face(goal, dt, b ? 7 : 11);
    if (this.spin) figure.rotation.y = actor.turn + this.spin;
    if (pose && pose !== 'soon' && pose.spin) figure.rotation.y = actor.turn + pose.spin;
    figure.rotation.z = lean;
    figure.scale.set(wide, tall, wide);
    actor.at({ x: e.pos.x - e.outward.x * push, y: e.pos.y - e.outward.y * push }, lift);
    actor.play([move], dt);

    look.tint.setRGB(1, 1, 1);
    look.wash.set(1, 1, 1, 0);
    if (pose && pose !== 'soon') look.wash.set(0.2, 0.5, 1, pose.blue * 0.9);
    else if (fx === 'ice') look.wash.set(0.36, 0.75, 1, 0.5);
    else if (fx === 'laser') look.wash.set(0.2, 0.85, 0.95, Math.sin(e.age * 40) > 0 ? 0.6 : 0.3);
    else if (fx === 'fire') look.wash.set(1, 0.25, 0.05, Math.sin(e.age * 20) > 0 ? 0.4 : 0.2);
    else if (fx === 'squirter') look.wash.set(0.3, 0.62, 1, 0.34);
    else if (fx === 'chalk') look.wash.set(1, 1, 1, 0.55);
    else if (this.flash > 0) look.wash.set(1, 1, 1, b ? 0.22 : 0.45);
    else if (e.slow > 0) look.wash.set(0.55, 0.4, 1, 0.25);
    else if (b && e.hp < e.maxHp / 2 && Math.sin(e.age * 7) > 0) look.wash.set(1, 0.12, 0.05, 0.18); // angry

    this.wrapped(e, lift, tall, dt);
    this.marks(e, lift, tall);
    this.drawLane(e);
  }

  /** Bubble, ice, flames and feathers around the body. */
  private wrapped(e: Enemy, lift: number, tall: number, dt: number) {
    const { fx: show } = this.stage;
    const high = this.high * tall;
    const middle = { x: e.pos.x, y: lift + high * 0.5, z: e.pos.y };
    const girth = this.wide / 79;
    if (e.bubble > 0) {
      const wobble = Math.sin(e.age * 9) * 0.03;
      const r = Math.max(girth, high) * 1.32 * Math.min(1, 0.4 + e.age * 4);
      show.show('bubble', middle, { size: [r * (1 + wobble), r * (1 - wobble), r * (1 + wobble)], color: 0xbfe6ff });
    }
    const fx = e.fx?.kind;
    if (!fx) return;
    const big = e.boss ? 1.5 : 1;
    if (fx === 'ice') show.show('ice', { x: e.pos.x, y: lift, z: e.pos.y }, { size: [girth * 1.25, high * 1.05, girth * 1.25], color: 0x9fdcff, turn: e.id, alpha: 0.95 });
    this.smoke -= dt;
    if (this.smoke > 0) return;
    this.smoke = fx === 'fire' ? 0.035 : 0.09;
    const a = e.age * 7;
    const side = { x: e.pos.x + Math.cos(a) * girth * 0.45, y: lift + high * (0.25 + 0.6 * Math.random()), z: e.pos.y + Math.sin(a) * girth * 0.45 };
    if (fx === 'fire') {
      show.spray('flame', { ...side, y: lift + high * (0.3 + 0.6 * Math.random()) }, { count: 1, reach: 0.25, size: 0.42 * big, time: 0.5, up: 1.4 });
      show.halo(middle, high * 2.2, 0xff8a30, 0.5);
    } else if (fx !== 'pan') show.spray(({ shuttle: 'feather', sword: 'petal', laser: 'glint', ice: 'ice', slugger: 'star', squirter: 'water', ruler: 'star', chalk: 'snowdust' } as const)[fx], side, { count: 1, reach: 0.4, size: 0.22 * big, time: 0.6 });
  }

  /** The flat things around it: loot, stars and the health bar. */
  private marks(e: Enemy, lift: number, tall: number) {
    const { kind, loot, stars, bar } = this;
    const depth = depthOf(e.pos);
    const foot = this.stage.toScreen({ x: e.pos.x, y: lift, z: e.pos.y });
    const { y: top } = this.stage.toScreen({ x: e.pos.x, y: lift + this.high * tall * 0.97, z: e.pos.y });
    const { x } = foot;
    const big = !!e.boss;
    loot.setVisible(e.loot > 0).setPosition(x, top - 16).setDepth(depth + 0.1);
    stars.setVisible(e.stun > 0 || e.slow > 0 || e.hush > 0).setPosition(x, top - 6).setRotation(Math.sin(e.age * 6) * 0.3).setDepth(depth + 0.1);
    bar.clear();
    if (e.hp < e.maxHp && e.hp > 0 && !big) { // a boss has its own big bar
      const long = VISITORS[kind].group === 'giant' ? 64 : 44;
      bar.setDepth(depth + 0.1).fillStyle(0x4a3528).fillRoundedRect(x - long / 2 - 2, top - 16, long + 4, 10, 5);
      bar.fillStyle(0x7ed957).fillRoundedRect(x - long / 2, top - 14, Math.max(6, (long * e.hp) / e.maxHp), 6, 3);
    }
  }

  /** Arrows run along the way of a charge; the boss leaves a furrow behind. */
  private drawLane(e: Enemy) {
    const to = e.boss?.lane;
    if (!to) { this.endLane(); return; }
    const { decals } = this.stage;
    this.laneFrom ??= { ...e.pos };
    this.lane ??= decals.arrows();
    const wound = 1 - Math.max(0, e.boss!.wind) / BOSS.warn;
    const way = turnOf({ x: to.x - this.laneFrom.x, y: to.y - this.laneFrom.y });
    const tip = { x: to.x + Math.sin(way) * 0.55, y: to.y + Math.cos(way) * 0.55 }; // where its nose will bump
    this.lane?.stretch(e.pos, tip, LANE, e.age * (1.2 + wound * 1.6)).light(Math.min(1, wound * 6 + 0.2), wound);
    if (e.boss!.wind > 0) return;
    this.furrow ??= decals.furrow();
    this.furrow?.stretch(this.laneFrom, e.pos, FURROW);
  }

  private endLane() {
    this.stage.decals.remove(this.lane);
    this.furrow?.leave(1.2, 1.4);
    this.lane = this.furrow = this.laneFrom = null;
  }

  destroy() {
    this.actor.destroy();
    this.endLane();
    for (const o of [this.loot, this.stars, this.bar]) o.destroy();
  }
}
