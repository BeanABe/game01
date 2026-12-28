// Author: Vu Le Minh
// Mom, Dad or a teacher, as big as a boss, with a weapon in the right hand. They only speak aloud: nothing written covers the yard.
import * as Phaser from 'phaser';
import { Vector3, type Object3D } from 'three';
import { parentModel, parentWeapon } from '../config/models';
import { GUARDIAN, YARD, type FormId } from '../config/tuning';
import type { Guardian, Vec } from '../logic/types';
import { Actor, turnOf } from '../three/Actor';
import type { Paint } from '../three/material';
import { boxOf, discard, spawn } from '../three/models';
import type { Stage } from '../three/Stage';
import { depthOf, toScreen } from './iso';

const SIZE = 1.95;
const TOY = 1.25; // the weapon, compared with the hand
const GLOW: Record<FormId, number> = { shuttle: 0xffffff, sword: 0xffd978, laser: 0x7df3fa, pan: 0xffd978, fire: 0xff9a4a, ice: 0xa9e4ff, slugger: 0xffd978, squirter: 0x9fdcff, ruler: 0xffe9a8, chalk: 0xffffff };
const BLOW: Record<FormId, { move: string; time: number }> = {
  shuttle: { move: 'swing', time: 0.42 }, sword: { move: 'swing', time: 0.4 }, pan: { move: 'swing', time: 0.46 },
  laser: { move: 'shoot', time: 0.3 }, fire: { move: 'cheer', time: 0.5 }, ice: { move: 'cheer', time: 0.5 },
  slugger: { move: 'swing', time: 0.46 }, ruler: { move: 'swing', time: 0.44 }, chalk: { move: 'swing', time: 0.34 }, squirter: { move: 'shoot', time: 0.22 },
};

export class GuardianView {
  private actor: Actor;
  private weapon: { root: Object3D; paint: Paint };
  private tipAt: Vector3;
  private glow: Phaser.GameObjects.Image;
  private hop = 0;
  private age = 0;
  private steps = 0;
  private swing = 9; // seconds since the last blow began
  private pos: Vec = { x: 0, y: 0 };
  private leaving = 0; // seconds since saying goodbye
  private gone = false;

  constructor(private scene: Phaser.Scene, private stage: Stage, readonly form: FormId, wave: number) {
    this.actor = new Actor(parentModel(form), { size: SIZE, half: true });
    const name = parentWeapon(form, wave);
    this.weapon = spawn(name);
    this.weapon.root.scale.setScalar(TOY);
    this.actor.bones.gripR.add(this.weapon.root);
    const { max } = boxOf(name);
    this.tipAt = (max.y > max.z ? new Vector3(0, max.y, 0) : new Vector3(0, 0, max.z)).multiplyScalar(TOY);
    stage.add(this.actor.group);
    this.glow = scene.add.image(0, 0, 'glow').setTint(GLOW[form]).setBlendMode(Phaser.BlendModes.ADD).setScale(1.5);
  }

  /** The tip of the weapon in the yard. */
  tip(): Vector3 {
    const bone = this.actor.bones.gripR;
    bone.updateWorldMatrix(true, false);
    return bone.localToWorld(this.tipAt.clone());
  }

  attack() {
    this.swing = 0;
    this.actor.squash(1.4);
    const { move, time } = BLOW[this.form];
    this.actor.restart(`${move}:high`, time);
  }

  update(g: Guardian, dt: number) {
    this.age += dt;
    this.swing += dt;
    this.pos = { ...g.pos };
    const drop = Math.max(0, g.enter) / GUARDIAN.enter;
    // Over the fence in one big jump.
    const [fx, fy] = [Math.abs(g.pos.x - YARD.size), Math.abs(g.pos.y - YARD.size)];
    const gap = Math.min(g.pos.y < YARD.size + 0.5 ? fx : 9, g.pos.x < YARD.size + 0.5 ? fy : 9);
    const jump = gap < 0.6 ? Math.cos((gap / 0.6) * (Math.PI / 2)) * 1.2 : 0;
    this.hop += (jump - this.hop) * Math.min(1, dt * 22);
    const lift = drop * drop * 7.5 + this.hop;

    const { move, time } = BLOW[this.form];
    const busy = this.swing < time;
    const calm = this.form === 'laser' || this.form === 'squirter' ? 'aim' : 'hold';
    const { actor } = this;
    actor.at(g.pos, lift);
    if (g.moving) {
      const step = actor.phase('walk:low');
      actor.figure.position.y = Math.abs(Math.sin(step * Math.PI * 2)) * 0.04;
      if (Math.floor(step * 2) !== this.steps) { this.steps = Math.floor(step * 2); this.stage.fx.spray('dust', { x: g.pos.x, y: 0.08, z: g.pos.y }, { count: 2, reach: 0.4, size: 0.22, time: 0.4, up: 0.25 }); }
    }
    actor.face(turnOf(g.aim), dt, 14);
    actor.play([{ name: g.moving ? 'walk:low' : 'idle:low', pace: g.moving ? 2.1 : 1 }, { name: `${busy ? move : calm}:high`, blend: busy ? 40 : 14 }], dt);
    // Flickers a little just before going home.
    actor.look.wash.set(1, 1, 1, g.time < 1 && Math.sin(this.age * 18) > 0 ? 0.35 : 0);
    const p = toScreen(g.pos);
    this.glow.setPosition(p.x, p.y - 100 - lift * 60).setDepth(depthOf(g.pos) - 60).setAlpha(0.3 + Math.sin(this.age * 4) * 0.08);
    if (this.form === 'laser' || this.form === 'fire' || this.form === 'ice') this.stage.fx.halo(this.tip(), 0.9 + Math.sin(this.age * 9) * 0.08, GLOW[this.form], 0.75);
  }

  /** Waves goodbye and floats away; cleans up after itself. Call part() every frame meanwhile. */
  leave() {
    this.leaving = 0.0001;
    this.scene.tweens.add({ targets: this.glow, alpha: 0, duration: 1300 });
  }

  /** One frame of the goodbye. Returns false when it is over. */
  part(dt: number): boolean {
    if (this.gone) return false;
    this.leaving += dt;
    const up = Math.max(0, this.leaving - 1.5);
    this.actor.look.wash.set(1, 1, 1, 0);
    this.actor.at(this.pos, up * up * 7);
    this.actor.face(Math.PI / 4, dt, 10);
    this.actor.play([{ name: 'idle:low' }, { name: 'wave:high', pace: 1.4 }], dt);
    if (this.leaving > 3.2) { this.destroy(); return false; }
    return true;
  }

  destroy() {
    if (this.gone) return;
    this.gone = true;
    discard(this.weapon.root, this.weapon.paint);
    this.actor.destroy();
    this.glow.destroy();
  }
}
