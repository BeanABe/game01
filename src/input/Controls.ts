// Author: Vu Le Minh
// Turns keys, mouse and touch into a KidInput. One Controls object drives one kid;
// a second player can be added later by giving the other kid its own source.
import * as Phaser from 'phaser';
import { toGround, toScreen } from '../entities/iso';
import type { KidInput, Vec } from '../logic/types';

const STICK_RADIUS = 60;

interface Stick { pointer: Phaser.Input.Pointer; base: Vec; ring: Phaser.GameObjects.Arc; knob: Phaser.GameObjects.Arc }

export class Controls {
  private keys: Record<string, Phaser.Input.Keyboard.Key>;
  private moveStick: Stick | null = null;
  private aimStick: Stick | null = null;
  private mouse: Phaser.Input.Pointer | null = null;
  off = false; // true while a finger means something else, such as carrying a helper

  /** With manualAim off, dragging anywhere moves the kid. */
  constructor(private scene: Phaser.Scene, private manualAim: boolean) {
    this.keys = (scene.input.keyboard?.addKeys('W,A,S,D,UP,DOWN,LEFT,RIGHT,F,E,Q,R') ?? {}) as Record<string, Phaser.Input.Keyboard.Key>;
    scene.input.on('pointerdown', (p: Phaser.Input.Pointer, over: unknown[]) => { if (!over.length) this.press(p); });
    scene.input.on('pointerup', (p: Phaser.Input.Pointer) => this.release(p));
    scene.input.on('pointerupoutside', (p: Phaser.Input.Pointer) => this.release(p));
  }

  read(hero: Vec): KidInput {
    this.dropLostPointers();
    const down = (...names: string[]) => names.some((n) => this.keys[n]?.isDown);
    let sx = (down('D', 'RIGHT') ? 1 : 0) - (down('A', 'LEFT') ? 1 : 0);
    let sy = (down('S', 'DOWN') ? 1 : 0) - (down('W', 'UP') ? 1 : 0);
    let push = sx || sy ? 1 : 0;
    const drag = this.pull(this.moveStick);
    if (drag && drag.push > 0.2) ({ sx, sy, push } = drag);
    const dir = toGround(sx, sy);
    const move = { x: dir.x * push, y: dir.y * push };

    let aim: Vec | null = null;
    let fire = down('F');
    const aimDrag = this.pull(this.aimStick);
    if (aimDrag) {
      fire = true;
      if (aimDrag.push > 0.2) aim = toGround(aimDrag.sx, aimDrag.sy);
    } else if (this.mouse) {
      fire = true;
      const p = toScreen(hero);
      aim = toGround(this.mouse.worldX - p.x, this.mouse.worldY - (p.y - 46));
      if (!aim.x && !aim.y) aim = null;
    }
    return { move, fire, aim, special: down('E'), call: down('Q') ? 'dad' : down('R') ? 'mom' : undefined };
  }

  reset() {
    this.clear(this.moveStick);
    this.clear(this.aimStick);
    this.moveStick = this.aimStick = this.mouse = null;
    for (const k of Object.values(this.keys)) k.reset();
  }

  private press(p: Phaser.Input.Pointer) {
    if (this.off) return;
    if (this.manualAim && !p.wasTouch) { this.mouse = p; return; }
    if (!this.manualAim || p.x < 640) this.moveStick ??= this.stick(p, 0x356953);
    else this.aimStick ??= this.stick(p, 0x5bb8ec);
  }

  private release(p: Phaser.Input.Pointer) {
    if (this.mouse === p) this.mouse = null;
    if (this.moveStick?.pointer === p) { this.clear(this.moveStick); this.moveStick = null; }
    if (this.aimStick?.pointer === p) { this.clear(this.aimStick); this.aimStick = null; }
  }

  /** A call or a system gesture can swallow the "up" event. */
  private dropLostPointers() {
    for (const p of [this.mouse, this.moveStick?.pointer, this.aimStick?.pointer]) if (p && !p.isDown) this.release(p);
  }

  private stick(pointer: Phaser.Input.Pointer, color: number): Stick {
    const ring = this.scene.add.circle(pointer.x, pointer.y, STICK_RADIUS + 14, 0xffffff, 0.35).setStrokeStyle(5, color, 0.8).setDepth(900);
    const knob = this.scene.add.circle(pointer.x, pointer.y, 30, color, 0.85).setDepth(901);
    return { pointer, base: { x: pointer.x, y: pointer.y }, ring, knob };
  }

  private clear(s: Stick | null) {
    s?.ring.destroy();
    s?.knob.destroy();
  }

  private pull(s: Stick | null) {
    if (!s) return null;
    const dx = s.pointer.x - s.base.x;
    const dy = s.pointer.y - s.base.y;
    const len = Math.hypot(dx, dy);
    const k = len > STICK_RADIUS ? STICK_RADIUS / len : 1;
    s.knob.setPosition(s.base.x + dx * k, s.base.y + dy * k);
    return { sx: dx, sy: dy, push: Math.min(1, len / STICK_RADIUS) };
  }
}
