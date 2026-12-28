// Author: Vu Le Minh
// Turns keys, mouse and touch into a KidInput. One Controls object drives one kid;
// a second player can be added later by giving the other kid its own source.
import * as Phaser from 'phaser';
import { toGround, toScreen } from '../entities/iso';
import type { KidInput, Vec } from '../logic/types';

const REACH = 62; // how far the knob goes
const DEAD = 0.18; // a resting thumb trembles
const AIM_FROM = 0.45; // pushing the fire button this far aims by hand

interface Stick { pointer: Phaser.Input.Pointer; base: Vec }

export class Controls {
  private keys: Record<string, Phaser.Input.Keyboard.Key>;
  private move: Stick | null = null;
  private shoot: Stick | null = null;
  private mouse: Phaser.Input.Pointer | null = null;
  private ring: Phaser.GameObjects.Graphics;
  private knob: Phaser.GameObjects.Graphics;
  private rest: Vec = { x: 0, y: 0 };
  off = false; // true while a finger means something else, such as carrying a helper

  /** With `touch` a joystick is always there, and it comes to the thumb wherever the left half is touched. */
  constructor(scene: Phaser.Scene, private touch: boolean) {
    this.keys = (scene.input.keyboard?.addKeys('W,A,S,D,UP,DOWN,LEFT,RIGHT,F,E,Q,R') ?? {}) as Record<string, Phaser.Input.Keyboard.Key>;
    scene.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => { if (!over.length) this.press(p); });
    scene.input.on('pointerup', (p: Phaser.Input.Pointer) => this.release(p));
    scene.input.on('pointerupoutside', (p: Phaser.Input.Pointer) => this.release(p));
    this.ring = scene.add.graphics().setDepth(790);
    this.ring.fillStyle(0xffffff, 0.35).fillCircle(0, 0, 82).lineStyle(6, 0x356953, 0.75).strokeCircle(0, 0, 82);
    this.ring.fillStyle(0x356953, 0.55);
    for (let i = 0; i < 4; i++) { // four little arrows
      const at = (r: number, side: number) => { const a = (i * Math.PI) / 2; return [Math.cos(a) * r - Math.sin(a) * side, Math.sin(a) * r + Math.cos(a) * side] as const; };
      this.ring.fillTriangle(...at(72, 0), ...at(58, -11), ...at(58, 11));
    }
    this.knob = scene.add.graphics().setDepth(791);
    this.knob.fillStyle(0x356953, 0.9).fillCircle(0, 0, 36).fillStyle(0xffffff, 0.25).fillCircle(-9, -11, 13);
    this.show();
  }

  /** Where the joystick waits for the thumb. */
  restAt(at: Vec) {
    this.rest = at;
    this.show();
  }

  /** The fire button was pressed: hold to shoot at the nearest visitor, drag to aim by hand. */
  fire(pointer: Phaser.Input.Pointer) {
    if (!this.off) this.shoot ??= { pointer, base: { x: pointer.worldX, y: pointer.worldY } };
  }
  get firing() { return !!this.shoot; }
  /** Which way the thumb pushes the fire button, if it does. */
  get push(): Vec | null {
    const p = this.pull(this.shoot);
    return p && p.push > AIM_FROM ? { x: p.sx, y: p.sy } : null;
  }

  read(hero: Vec): KidInput {
    this.dropLostPointers();
    const down = (...names: string[]) => names.some((n) => this.keys[n]?.isDown);
    let sx = (down('D', 'RIGHT') ? 1 : 0) - (down('A', 'LEFT') ? 1 : 0);
    let sy = (down('S', 'DOWN') ? 1 : 0) - (down('W', 'UP') ? 1 : 0);
    let push = sx || sy ? 1 : 0;
    const drag = this.pull(this.move);
    if (drag && drag.push > DEAD) ({ sx, sy, push } = drag);
    const dir = toGround(sx, sy);
    const move = { x: dir.x * push, y: dir.y * push };
    this.show();

    let aim: Vec | null = null;
    let fire = down('F');
    if (this.shoot) {
      fire = true;
      const by = this.push;
      if (by) aim = toGround(by.x, by.y);
    } else if (this.mouse) {
      fire = true;
      const p = toScreen(hero);
      aim = toGround(this.mouse.worldX - p.x, this.mouse.worldY - (p.y - 46));
      if (!aim.x && !aim.y) aim = null;
    }
    return { move, fire, aim, special: down('E'), call: down('Q') ? 0 : down('R') ? 1 : undefined };
  }

  reset() {
    this.move = this.shoot = this.mouse = null;
    this.show();
    for (const k of Object.values(this.keys)) k.reset();
  }

  private press(p: Phaser.Input.Pointer) {
    if (this.off) return;
    if (!p.wasTouch) { this.mouse = p; return; }
    if (p.worldX < 640) this.move ??= { pointer: p, base: { x: p.worldX, y: p.worldY } };
    else this.fire(p);
  }

  private release(p: Phaser.Input.Pointer) {
    if (this.mouse === p) this.mouse = null;
    if (this.move?.pointer === p) this.move = null;
    if (this.shoot?.pointer === p) this.shoot = null;
  }

  /** A call or a system gesture can swallow the "up" event. */
  private dropLostPointers() {
    for (const p of [this.mouse, this.move?.pointer, this.shoot?.pointer]) if (p && !p.isDown) this.release(p);
  }

  private pull(s: Stick | null) {
    if (!s) return null;
    const [dx, dy] = [s.pointer.worldX - s.base.x, s.pointer.worldY - s.base.y];
    return { sx: dx, sy: dy, push: Math.min(1, Math.hypot(dx, dy) / REACH) };
  }

  private show() {
    const held = this.pull(this.move);
    const base = this.move?.base ?? this.rest;
    const shown = this.touch || !!held;
    this.ring.setVisible(shown).setPosition(base.x, base.y).setAlpha(held ? 1 : 0.7);
    this.knob.setVisible(shown).setAlpha(held ? 1 : 0.75);
    const k = held ? held.push / (Math.hypot(held.sx, held.sy) || 1) * REACH : 0;
    this.knob.setPosition(base.x + (held?.sx ?? 0) * k, base.y + (held?.sy ?? 0) * k);
  }
}
