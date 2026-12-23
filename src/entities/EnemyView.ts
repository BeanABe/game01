// Author: Vu Le Minh
import * as Phaser from 'phaser';
import { BOSS, BOSSES, ENEMY, FORMS, VISITORS, castOf, type VisitorKind } from '../config/tuning';
import type { Enemy } from '../logic/types';
import { SPARKS } from './effects';
import { depthOf, toScreen } from './iso';

/** scale, how far it rocks, how high it hops, steps per second, drawn facing right?
 *  floats: height above the ground; rolls: tumbles over when it charges */
export const LOOK: Record<VisitorKind, { scale: number; rock: number; hop: number; pace: number; right: boolean; floats?: number; rolls?: true }> = {
  dog: { scale: 0.56, rock: 0.07, hop: 7, pace: 13, right: true },
  cat: { scale: 0.52, rock: 0.05, hop: 4, pace: 11, right: true },
  thief: { scale: 0.48, rock: 0.08, hop: 4, pace: 8, right: true },
  dizzy: { scale: 0.48, rock: 0.24, hop: 3, pace: 5, right: false },
  thug: { scale: 0.54, rock: 0.07, hop: 3, pace: 6, right: true },
  alien: { scale: 0.48, rock: 0.05, hop: 0, pace: 3, right: true, floats: 22 },
  zombie: { scale: 0.48, rock: 0.1, hop: 2, pace: 5, right: false },
  jelly: { scale: 0.17, rock: 0.04, hop: 14, pace: 7, right: true },
  balloon: { scale: 0.6, rock: 0.08, hop: 6, pace: 3, right: true },
  slime: { scale: 0.46, rock: 0.03, hop: 22, pace: 5, right: true },
  trash: { scale: 0.46, rock: 0.07, hop: 5, pace: 7, right: true },
  pumpkin: { scale: 0.46, rock: 0.09, hop: 7, pace: 7, right: true, rolls: true },
  ufo: { scale: 0.5, rock: 0.05, hop: 0, pace: 2, right: true, floats: 46 },
  robot: { scale: 0.5, rock: 0.04, hop: 5, pace: 6, right: true },
  frostling: { scale: 0.5, rock: 0.04, hop: 14, pace: 7, right: true },
  imp: { scale: 0.52, rock: 0.09, hop: 9, pace: 10, right: true },
  fox: { scale: 0.52, rock: 0.05, hop: 7, pace: 13, right: false },
  penguin: { scale: 0.48, rock: 0.13, hop: 3, pace: 8, right: true },
  spirit: { scale: 0.5, rock: 0.06, hop: 0, pace: 3, right: false, floats: 24 },
  bear: { scale: 0.54, rock: 0.07, hop: 4, pace: 6, right: true },
  frostking: { scale: 0.92, rock: 0.03, hop: 22, pace: 5, right: true },
  snowman: { scale: 0.64, rock: 0.05, hop: 12, pace: 6, right: true },
  yeti: { scale: 0.76, rock: 0.08, hop: 9, pace: 8, right: true, rolls: true },
  golem: { scale: 0.72, rock: 0.05, hop: 4, pace: 5, right: true },
  snowbot: { scale: 0.6, rock: 0.02, hop: 2, pace: 12, right: true },
};

const BALLOONS = [0xff7b7b, 0x6fc3f2, 0x8fdc6b, 0xf7cf55, 0xd59bf0];
const PALE = new Set(castOf('snow')); // white fur turns blue all over with the usual tint
const isBig = (kind: VisitorKind) => kind in BOSSES;

export class EnemyView {
  private shadow: Phaser.GameObjects.Image;
  private body: Phaser.GameObjects.Image;
  private loot: Phaser.GameObjects.Image;
  private stars: Phaser.GameObjects.Image;
  private bar: Phaser.GameObjects.Graphics;
  private lane: Phaser.GameObjects.Graphics;
  private bubble: Phaser.GameObjects.Image;
  private ice: Phaser.GameObjects.Image;
  private bits: Phaser.GameObjects.Image[]; // flames, petals and so on around the body
  private flash = 0;
  private left: boolean;
  private lastX: number | null = null;

  constructor(scene: Phaser.Scene, private kind: VisitorKind) {
    this.shadow = scene.add.image(0, 0, 'shadow').setScale(isBig(kind) ? 2.1 : VISITORS[kind].heavy ? 1.2 : 0.95);
    this.body = scene.add.image(0, 0, kind).setOrigin(0.5, 0.97);
    this.loot = scene.add.image(0, 0, 'coin').setScale(0.32).setVisible(false);
    this.stars = scene.add.image(0, 0, 'spiral').setVisible(false);
    this.bar = scene.add.graphics();
    this.lane = scene.add.graphics().setDepth(21);
    this.bubble = scene.add.image(0, 0, 'bubble-ball').setVisible(false);
    this.ice = scene.add.image(0, 0, 'ice-block').setOrigin(0.5, 1).setVisible(false);
    this.bits = [0, 1, 2].map(() => scene.add.image(0, 0, 'flame').setVisible(false));
    this.left = false;
  }

  get faceLeft() { return this.left; }

  hit() { this.flash = 0.14; }

  update(e: Enemy, dt: number) {
    const look = LOOK[this.kind];
    this.flash = Math.max(0, this.flash - dt);
    const p = toScreen(e.pos);
    const dx = this.lastX === null ? (e.outward.x ? -1 : 1) : p.x - this.lastX;
    if (Math.abs(dx) > 0.12 && this.flash === 0) this.left = dx < 0;
    if (e.state === 'ram') this.left = e.outward.x > 0; // face the fence
    this.lastX = p.x;

    const still = e.stun > 0 || e.state === 'steal';
    const step = still ? 0 : Math.sin(e.age * look.pace);
    let lift = Math.abs(step) * look.hop;
    if (look.floats) lift = look.floats + Math.sin(e.age * 2.7) * 7;
    if (this.kind === 'balloon') lift = 38 + Math.sin(e.age * 3) * 8;
    if (e.bubble > 0) lift += 16 + Math.sin(e.age * 5) * 4 + Math.min(1, e.bubble * 2) * 8;
    if (e.state === 'climbIn' || e.state === 'climbOut') lift += Math.sin((e.timer / ENEMY.climbTime) * Math.PI) * 62;
    const lunge = e.state === 'ram' && e.timer < 0.25 && !still ? (0.25 - e.timer) * 60 : 0;
    const depth = depthOf(e.pos);
    let [wide, tall] = [1 + Math.abs(step) * 0.03, 1 - Math.abs(step) * 0.04];
    let turn = step * look.rock;
    const b = e.boss;
    if (b && !still) {
      const wound = b.act ? Phaser.Math.Clamp(1 - b.wind / b.windTotal, 0, 1) : 0;
      if (b.act === 'stomp') { // up in the air, then down with a bang
        lift += Math.sin(wound * Math.PI) * 90;
        if (wound > 0.8) { wide *= 1.12; tall *= 0.85; }
      } else if (b.act === 'charge') {
        if (b.wind > 0) { wide *= 1 + wound * 0.12; tall *= 1 - wound * 0.14; turn = Math.sin(e.age * 40) * 0.03; } // crouches and shivers
        else turn = look.rolls ? this.body.rotation + (this.left ? -1 : 1) * dt * 14 : (this.left ? -0.25 : 0.25);
      }
    }
    if (e.state === 'ram' && b && !still) {
      const t = 1 - Math.min(1, e.timer / 0.7);
      lift += Math.sin(t * Math.PI) * 60;
    }
    this.drawLane(e, p);
    const fx = e.fx?.kind;
    if (fx) { // what Mom or Dad's weapon does to it, softer on a boss
      const k = Math.min(1, e.fx!.time * 4, (FORMS[fx].time - e.fx!.time) * 8 + 0.3) * (b ? 0.4 : 1);
      if (fx === 'laser') { wide *= 1 - 0.45 * k; tall *= 1 - 0.45 * k; turn += Math.sin(e.age * 50) * 0.05; }
      if (fx === 'pan') { wide *= 1 + 0.4 * k; tall *= 1 - 0.58 * k; lift = 0; }
      if (fx === 'shuttle') turn += Math.sin(e.age * 16) * 0.35 * k;
      if (fx === 'fire') { lift += Math.abs(Math.sin(e.age * 13)) * 20 * k; turn += Math.sin(e.age * 26) * 0.08; }
    }
    const y = p.y - lift - lunge * 0.5;

    this.shadow.setPosition(p.x, p.y).setDepth(20);
    this.body.setPosition(p.x + (this.left ? -lunge : lunge), y).setDepth(depth)
      .setFlipX(this.left === look.right)
      .setRotation(turn + (this.flash > 0 ? (b ? 0.03 : 0.16) * (this.left ? -1 : 1) : 0))
      .setScale(look.scale * wide, look.scale * tall);
    if (fx === 'ice') this.body.setTint(0x9fdcff);
    else if (fx === 'laser') this.body.setTint(Math.sin(e.age * 40) > 0 ? 0x5fe9f5 : 0xc8fbff);
    else if (fx === 'fire') this.body.setTint(Math.sin(e.age * 20) > 0 ? 0xff9a6b : 0xffcf9a);
    else if (this.flash > 0) this.body.setTint(PALE.has(this.kind) ? 0xd9f0ff : 0x9fdcff);
    else if (e.slow > 0) this.body.setTint(0xd8c8ff);
    else if (b && e.hp < e.maxHp / 2 && Math.sin(e.age * 7) > 0) this.body.setTint(0xffc2b0); // angry
    else if (this.kind === 'balloon') this.body.setTint(BALLOONS[e.id % BALLOONS.length]);
    else this.body.clearTint();

    const top = y - this.body.displayHeight;
    const round = Math.max(this.body.displayWidth, this.body.displayHeight) * 1.25;
    this.ice.setVisible(fx === 'ice').setPosition(p.x, y + 8).setDepth(depth + 0.06).setAlpha(b ? 0.6 : 0.85)
      .setDisplaySize(this.body.displayWidth * 1.15, this.body.displayHeight * 1.12);
    this.bits.forEach((bit, i) => {
      bit.setVisible(!!fx && fx !== 'ice' && fx !== 'pan');
      if (!bit.visible) return;
      const a = e.age * (fx === 'fire' ? 0 : 4) + (i * Math.PI * 2) / 3;
      const [w, h] = [this.body.displayWidth, this.body.displayHeight];
      bit.setTexture(SPARKS[fx!]).setDepth(depth + 0.07);
      if (fx === 'fire') bit.setOrigin(0.5, 1).setPosition(p.x + (i - 1) * w * 0.27, top + h * (0.13 + 0.06 * (i % 2))).setScale((b ? 1.25 : 0.7) * (0.85 + Math.sin(e.age * 17 + i * 2) * 0.2)).setRotation(Math.sin(e.age * 9 + i) * 0.15);
      else bit.setOrigin(0.5).setPosition(p.x + Math.cos(a) * w * 0.55, top + h * 0.4 + Math.sin(a) * h * 0.18).setScale(b ? 1 : 0.7).setRotation(a);
    });
    this.bubble.setVisible(e.bubble > 0).setPosition(p.x, y - this.body.displayHeight * 0.48).setDisplaySize(round, round).setDepth(depth + 0.05);
    this.loot.setVisible(e.loot > 0).setPosition(p.x, top - 16).setDepth(depth + 0.1);
    this.stars.setVisible(e.stun > 0 || e.slow > 0).setPosition(p.x, top - 4).setRotation(Math.sin(e.age * 6) * 0.3).setDepth(depth + 0.1);
    this.bar.clear();
    if (e.hp < e.maxHp && e.hp > 0 && !b) { // a boss has its own big bar
      const w = VISITORS[this.kind].heavy ? 64 : 44;
      this.bar.setDepth(depth + 0.1).fillStyle(0x4a3528).fillRoundedRect(p.x - w / 2 - 2, top - 14, w + 4, 10, 5);
      this.bar.fillStyle(0x7ed957).fillRoundedRect(p.x - w / 2, top - 12, Math.max(6, (w * e.hp) / e.maxHp), 6, 3);
    }
  }

  /** Shows where a charge will go. */
  private drawLane(e: Enemy, from: { x: number; y: number }) {
    this.lane.clear();
    if (!e.boss?.lane) return;
    const to = toScreen(e.boss.lane);
    const a = Math.atan2(to.y - from.y, to.x - from.x);
    const [nx, ny] = [-Math.sin(a) * 40, Math.cos(a) * 26];
    const glow = 0.42 + 0.15 * Math.sin(e.age * 12) + 0.2 * (1 - Math.max(0, e.boss.wind) / BOSS.warn);
    this.lane.fillStyle(0xff6b4a, glow).fillPoints([
      { x: from.x + nx, y: from.y + ny }, { x: to.x + nx, y: to.y + ny }, { x: to.x + Math.cos(a) * 34, y: to.y + Math.sin(a) * 34 },
      { x: to.x - nx, y: to.y - ny }, { x: from.x - nx, y: from.y - ny },
    ] as Phaser.Math.Vector2[], true);
  }

  destroy() {
    for (const o of [this.shadow, this.body, this.loot, this.stars, this.bar, this.lane, this.bubble, this.ice, ...this.bits]) o.destroy();
  }
}
