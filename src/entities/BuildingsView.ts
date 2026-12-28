// Author: Vu Le Minh
// The helpers in the yard: lamps, sprinkler, tower and cannon. Each one can be carried to another
// spot, and looks different after every upgrade.
import * as Phaser from 'phaser';
import { helperModel } from '../config/models';
import { SPOT_OWNER, SPOTS, type SpotId } from '../config/tuning';
import type { Vec } from '../logic/types';
import type { World } from '../logic/world';
import { Actor, turnOf, UP, wrap } from '../three/Actor';
import type { Point } from '../three/Effects';
import { boxOf } from '../three/models';
import { PER_METER, type Stage } from '../three/Stage';
import { depthOf, ISO, toScreen } from './iso';

const SIZE: Record<SpotId, number> = { lamp: 1.05, lamp2: 1.05, sprinkler: 1.2, tower: 1.3, cannon: 1.35 };
const IDS = Object.keys(SPOTS) as SpotId[];
const REST_TURN = Math.PI / 5; // towards the street

interface Piece {
  name: string; actor: Actor; high: number; glow: Phaser.GameObjects.Image | null; stars: Phaser.GameObjects.Image[];
  turn: number; goal: number; sinceShot: number;
}

export class BuildingsView {
  private pieces = new Map<SpotId, Piece>();
  private night = 0;
  private range: Phaser.GameObjects.Graphics;

  constructor(private scene: Phaser.Scene, private stage: Stage, private world: World) {
    this.range = scene.add.graphics().setDepth(22);
  }

  update(dt = 0) {
    for (const id of IDS) {
      const owner = SPOT_OWNER[id];
      const level = this.world.buildings[owner];
      if (!level) continue;
      const name = helperModel(owner, level, this.world.paths[owner]);
      let piece = this.pieces.get(id);
      if (piece?.name !== name) piece = this.build(id, name, level);
      this.place(id, piece, dt);
    }
  }

  /** Lamps are faint by day and bright at night (0..1). */
  setNight(night: number) { this.night = night; }

  /** The movement of a shot. */
  fire(id: 'tower' | 'cannon' | 'sprinkler') {
    const piece = this.pieces.get(id);
    if (!piece) return;
    piece.sinceShot = 0;
    piece.actor.restart('fire');
    piece.actor.squash(id === 'cannon' ? 3.4 : 2);
    if (id === 'sprinkler') return;
    const at = this.world.spots[id];
    const far = id === 'tower' ? 0.55 : 0.95;
    const mouth = { x: at.x + Math.sin(piece.goal) * far, y: piece.high * 0.7, z: at.y + Math.cos(piece.goal) * far };
    const aim = { x: Math.sin(piece.goal), y: 0.15, z: Math.cos(piece.goal) };
    if (id === 'cannon') {
      this.stage.fx.spray('smoke', mouth, { count: 7, reach: 0.9, size: 0.42, time: 0.6, aim });
      this.stage.fx.flash(mouth, 3, 0xffb060, 0.18, 1.1);
    }
  }

  /** Turns a tower the way its shot flies; returns where the shot starts. */
  aim(id: 'tower' | 'cannon', dir: Vec): Point {
    const at = this.world.spots[id];
    const piece = this.pieces.get(id);
    if (piece) { piece.goal = piece.turn = turnOf(dir); piece.sinceShot = 0; } // or it would turn back to the street at once
    const d = Math.hypot(dir.x, dir.y) || 1;
    const out = id === 'tower' ? 0.55 : 0.75;
    return { x: at.x + (dir.x / d) * out, y: (piece?.high ?? 1) * (id === 'tower' ? 0.72 : 0.68), z: at.y + (dir.y / d) * out };
  }

  /** Where the water comes out. */
  head(): Point {
    const at = this.world.spots.sprinkler;
    return { x: at.x, y: (this.pieces.get('sprinkler')?.high ?? 1) * 0.85, z: at.y };
  }

  /** The helper under a finger, if any. */
  at(x: number, y: number): SpotId | null {
    let best: SpotId | null = null;
    let top = 75;
    for (const [id, piece] of this.pieces) {
      const at = this.world.spots[id];
      const p = this.stage.toScreen({ x: at.x, y: piece.high / 2, z: at.y });
      const d = Math.hypot(p.x - x, p.y - y);
      if (d < top) { best = id; top = d; }
    }
    return best;
  }

  /** While helpers are being moved they hop a little, and the held one shows how far it reaches. */
  arrange(on: boolean, held: SpotId | null) {
    this.range.clear();
    const t = this.scene.time.now / 160;
    for (const [id, { actor }] of this.pieces) {
      actor.group.position.y = !on ? 0 : id === held ? 0.22 : Math.abs(Math.sin(t)) * 0.09;
      actor.look.wash.set(1, 0.85, 0.35, on && id === held ? 0.35 : 0);
    }
    if (!on || !held) return;
    const p = toScreen(this.world.spots[held]);
    const r = this.world.reachOf(held);
    const [w, h] = [r * ISO.halfW * 2 * Math.SQRT2, r * ISO.halfH * 2 * Math.SQRT2];
    this.range.fillStyle(0xfff3a8, 0.28).fillEllipse(p.x, p.y, w, h).lineStyle(4, 0xe08a1e, 0.9).strokeEllipse(p.x, p.y, w, h);
  }

  private build(id: SpotId, name: string, level: number): Piece {
    const old = this.pieces.get(id);
    old?.actor.destroy();
    for (const s of old?.stars ?? []) s.destroy();
    const lamp = SPOT_OWNER[id] === 'lamp';
    const actor = new Actor(name, { size: SIZE[id], lean: false, lamps: lamp });
    this.stage.add(actor.group);
    this.scene.tweens.add({ targets: actor.figure.scale, y: { from: 0.2, to: 1 }, duration: 400, ease: 'Back.out' });
    const piece: Piece = {
      name, actor, high: boxOf(name).max.y * SIZE[id], turn: old?.turn ?? REST_TURN, goal: old?.goal ?? REST_TURN, sinceShot: 9,
      stars: Array.from({ length: level }, () => this.scene.add.image(0, 0, 'star').setScale(0.42)), // one star per level
      glow: lamp ? old?.glow ?? this.scene.add.image(0, 0, 'glow').setDepth(24).setBlendMode(Phaser.BlendModes.ADD) : null,
    };
    this.pieces.set(id, piece);
    return piece;
  }

  private place(id: SpotId, piece: Piece, dt: number) {
    const at = this.world.spots[id];
    const p = toScreen(at);
    const { actor } = piece;
    actor.at(at, actor.group.position.y);
    piece.sinceShot += dt;
    const shooting = piece.sinceShot < (actor.lengthOf('fire') || 0);
    if (piece.sinceShot > 4) piece.goal = REST_TURN;
    piece.turn += wrap(piece.goal - piece.turn) * Math.min(1, dt * 8);
    actor.play([{ name: shooting ? 'fire' : actor.can('spin') ? 'spin' : 'idle', blend: shooting ? 40 : 10, pace: actor.can('spin') ? (piece.sinceShot < 0.6 ? 3 : 0.7) : undefined }], dt);
    if (actor.bones.turn) { const bone = actor.bend('turn'); bone.rotateOnWorldAxis(UP, piece.turn); }
    piece.stars.forEach((s, i) => s.setPosition(p.x + (i - (piece.stars.length - 1) / 2) * 17, p.y + 22).setDepth(depthOf(at) + 0.5));
    if (!piece.glow) return;
    const r = this.world.lampRadius * 56 * 1.42;
    // The healing lamp glows pink. Its light falls on the lawn and on everyone who comes near.
    const pink = this.world.paths.lamp === 1;
    piece.glow.setPosition(p.x, p.y).setDisplaySize(r * 2, r * 1.05).setTint(pink ? 0xff9fc0 : 0xffffff).setAlpha(0.3 + this.night * 0.7);
    const { fx } = this.stage;
    const top = { x: at.x, y: piece.high * 0.76, z: at.y };
    fx.lamp(id === 'lamp' ? 0 : 1, top, r / PER_METER + 0.8, pink ? 0xff8fb4 : 0xffb454, this.night * 0.95);
    fx.halo(top, (1.3 + this.night * 1.1) * (1 + Math.sin(performance.now() / 900 + at.x) * 0.03), pink ? 0xff9fc0 : 0xffc766, 0.12 + this.night * 0.6);
  }
}
