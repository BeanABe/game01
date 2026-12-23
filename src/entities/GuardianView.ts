// Author: Vu Le Minh
// Mom or Dad, as big as a boss: a body and a weapon arm that swings, plus a speech bubble.
import * as Phaser from 'phaser';
import { PARENT_ART } from '../config/parents';
import { GUARDIAN, YARD, type FormId } from '../config/tuning';
import type { Guardian, Vec } from '../logic/types';
import { depthOf, toScreen } from './iso';
import { COLOR, label } from './look';

const SCALE = 0.5;
const GLOW: Record<FormId, number> = { shuttle: 0xffffff, sword: 0xffd978, laser: 0x7df3fa, pan: 0xffd978, fire: 0xff9a4a, ice: 0xa9e4ff };
/** How far the arm winds up and swings, and how long that takes. */
const SWING: Record<FormId, { back: number; out: number; time: number }> = {
  shuttle: { back: 0.45, out: 1.1, time: 0.36 }, sword: { back: 0.5, out: 1.7, time: 0.38 }, laser: { back: 0, out: 0.75, time: 0.4 },
  pan: { back: 0.4, out: 1.5, time: 0.42 }, fire: { back: 0.15, out: 0.42, time: 0.45 }, ice: { back: 0.15, out: 0.42, time: 0.45 },
};

export class GuardianView {
  private shadow: Phaser.GameObjects.Image;
  private glow: Phaser.GameObjects.Image;
  private doll: Phaser.GameObjects.Container;
  private arm: Phaser.GameObjects.Image;
  private legs: Phaser.GameObjects.Image[];
  private walk = 0;
  private hop = 0;
  private bubble: Phaser.GameObjects.Container | null = null;
  private bubbleLeft = 0;
  private age = 0;
  private swing = 9; // seconds since the last blow began
  private readonly weaponSide: 1 | -1; // where the weapon is in the picture
  private flip = 1;
  private head: Vec = { x: 640, y: 200 };

  constructor(private scene: Phaser.Scene, readonly form: FormId) {
    const art = PARENT_ART[form];
    const put = (img: Phaser.GameObjects.Image, [x, y]: number[]) => img.setOrigin(x / img.width, y / img.height);
    const body = put(scene.add.image(0, 0, `parent-${form}`), art.feet);
    this.arm = put(scene.add.image(art.joint[0] - art.feet[0], art.joint[1] - art.feet[1], `parent-${form}-arm`), art.grip);
    this.legs = art.legs.map(({ hip, top }, i) => put(scene.add.image(hip[0] - art.feet[0], hip[1] - art.feet[1], `parent-${form}-leg-${i ? 'r' : 'l'}`), top));
    const trunk = art.front ? [body, ...this.legs] : [...this.legs, body];
    this.doll = scene.add.container(0, 0, art.behind ? [this.arm, ...trunk] : [...trunk, this.arm]);
    this.shadow = scene.add.image(0, 0, 'shadow').setDepth(20);
    this.glow = scene.add.image(0, 0, 'glow').setTint(GLOW[form]).setBlendMode(Phaser.BlendModes.ADD).setScale(1.5);
    this.weaponSide = art.tip[0] + art.joint[0] < art.feet[0] ? -1 : 1;
  }

  /** The tip of the weapon on the screen. */
  tip(): Vec {
    const { tip } = PARENT_ART[this.form];
    const [c, s] = [Math.cos(this.arm.rotation), Math.sin(this.arm.rotation)];
    const [x, y] = [this.arm.x + tip[0] * c - tip[1] * s, this.arm.y + tip[0] * s + tip[1] * c];
    return { x: this.doll.x + x * this.doll.scaleX, y: this.doll.y + y * this.doll.scaleY };
  }

  attack() { this.swing = 0; }

  say(text: string, seconds = 2.8) {
    this.bubble?.destroy();
    const words = label(this.scene, 0, 0, text, 25);
    const [w, h] = [words.width + 44, 58];
    const g = this.scene.add.graphics();
    g.fillStyle(0xffffff).lineStyle(4, COLOR.outline).fillRoundedRect(-w / 2, -h / 2, w, h, 26).strokeRoundedRect(-w / 2, -h / 2, w, h, 26);
    g.fillStyle(0xffffff).fillTriangle(-13, h / 2 - 5, 13, h / 2 - 5, 0, h / 2 + 17).lineBetween(-13, h / 2 - 1, 0, h / 2 + 17).lineBetween(13, h / 2 - 1, 0, h / 2 + 17);
    this.bubble = this.scene.add.container(0, 0, [g, words]).setSize(w, h).setDepth(760).setScale(0);
    this.scene.tweens.add({ targets: this.bubble, scale: 1, duration: 220, ease: 'Back.out' });
    this.bubbleLeft = seconds;
    this.placeBubble();
  }

  update(g: Guardian, dt: number) {
    this.age += dt;
    const p = toScreen(g.pos);
    const drop = Math.max(0, g.enter) / GUARDIAN.enter;
    const to = toScreen({ x: g.pos.x + g.aim.x, y: g.pos.y + g.aim.y });
    if (Math.abs(to.x - p.x) > 8) this.flip = (to.x > p.x ? 1 : -1) * this.weaponSide;
    this.walk = g.moving ? this.walk + dt * 15 : 0;
    const step = Math.sin(this.walk);
    this.stepLegs(step, g.moving ? Math.cos(this.walk) : 0);
    // Over the fence in one big jump.
    const [fx, fy] = [Math.abs(g.pos.x - YARD.size), Math.abs(g.pos.y - YARD.size)];
    const gap = Math.min(g.pos.y < YARD.size + 0.5 ? fx : 9, g.pos.x < YARD.size + 0.5 ? fy : 9);
    const jump = gap < 0.6 ? Math.cos((gap / 0.6) * (Math.PI / 2)) * 80 : 0;
    this.hop += (jump - this.hop) * Math.min(1, dt * 22);
    const breath = Math.sin(this.age * 3) * 0.012;
    const lift = drop * drop * 520 + Math.abs(step) * 5 + this.hop;
    const squash = drop === 0 ? Math.max(0, 0.18 - Math.max(0, this.age - GUARDIAN.enter)) : 0; // lands with bent knees

    this.swing += dt;
    const { back, out, time } = SWING[this.form];
    const t = this.swing / time;
    let turn = Math.sin(this.age * 2.4) * 0.04;
    if (t < 1) turn = t < 0.25 ? -back * (t / 0.25) : t < 0.5 ? -back + (back + out) * ((t - 0.25) / 0.25) : out * (1 - (t - 0.5) / 0.5);
    if (this.form === 'laser') turn = this.swing < 0.5 ? out : out * Math.max(0, 1 - (this.swing - 0.5) * 3); // keeps the light on
    this.arm.setRotation(turn * this.weaponSide);

    const lean = t < 1 ? Math.sin(t * Math.PI) * 0.09 * this.weaponSide : 0;
    this.doll.setPosition(p.x, p.y - lift).setDepth(depthOf(g.pos)).setRotation((step * 0.05 + lean) * this.flip)
      .setScale(SCALE * this.flip * (1 + squash), SCALE * (1 + breath - squash));
    this.shadow.setPosition(p.x, p.y).setScale(2 * (1 - drop * 0.6)).setAlpha(1 - drop * 0.7);
    this.glow.setPosition(p.x, p.y - lift - 110).setDepth(depthOf(g.pos) - 0.1).setAlpha(0.5 + Math.sin(this.age * 4) * 0.12);
    // Fades a little just before going home.
    this.doll.setAlpha(g.time < 1 && Math.sin(this.age * 18) > 0 ? 0.75 : 1);
    this.follow(dt);
  }

  private stepLegs(stride: number, lift: number) {
    const { legs, front } = PARENT_ART[this.form];
    const k = front ? 0.55 : 1;
    this.legs.forEach((leg, i) => {
      const s = i ? -stride : stride;
      leg.setRotation(s * (s > 0 ? 0.42 : 0.24) * k).setY(legs[i].hip[1] - PARENT_ART[this.form].feet[1] - Math.max(0, i ? -lift : lift) * (front ? 7 : 22));
    });
  }

  /** Waves goodbye and floats away; cleans up after itself. */
  leave(text: string) {
    this.doll.setAlpha(1);
    this.arm.setRotation(0);
    this.stepLegs(0, 0);
    this.say(text, 9);
    const { scene } = this;
    scene.tweens.add({ targets: this.arm, rotation: 0.35 * this.weaponSide, duration: 170, yoyo: true, repeat: 3 });
    scene.tweens.add({ targets: this.glow, alpha: 0, duration: 1300 });
    scene.tweens.add({ targets: this.bubble, alpha: 0, delay: 2100, duration: 300 });
    scene.tweens.add({ targets: this.shadow, alpha: 0, delay: 1400, duration: 400 });
    scene.tweens.add({ targets: this.doll, y: this.doll.y - 260, alpha: 0, delay: 1400, duration: 900, ease: 'Quad.in', onComplete: () => this.destroy() });
  }

  private follow(dt: number) {
    if (!this.bubble) return;
    this.bubbleLeft -= dt;
    if (this.bubbleLeft <= 0) { this.bubble.destroy(); this.bubble = null; return; }
    this.placeBubble();
  }

  private placeBubble() {
    if (!this.bubble) return;
    this.head = { x: this.doll.x, y: this.doll.y - 262 };
    const half = this.bubble.width / 2 + 12;
    this.bubble.setPosition(Phaser.Math.Clamp(this.head.x, half, 1280 - half), Math.max(172, this.head.y));
  }

  destroy() {
    for (const o of [this.shadow, this.glow, this.doll]) o.destroy();
    this.bubble?.destroy();
    this.bubble = null;
  }
}
