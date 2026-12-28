// Author: Vu Le Minh
// One of the two kids in the yard, with the marks that belong to the kid.
import * as Phaser from 'phaser';
import { WEAPONS } from '../config/tuning';
import type { Kid, Vec } from '../logic/types';
import { turnOf } from '../three/Actor';
import type { Point, SprayKind } from '../three/Effects';
import { KidFigure } from '../three/KidFigure';
import type { Stage } from '../three/Stage';
import { depthOf } from './iso';

const SIZE = 1.4;
const HEAD = 1.22;

export class KidView {
  private figure: KidFigure;
  private marker: Phaser.GameObjects.Triangle | null;
  private spark: Phaser.GameObjects.Image;
  private sinceAttack = 9;
  private last: Vec | null = null;
  private heading = 0;

  /** `dust` is what the feet kick up in this place. */
  constructor(scene: Phaser.Scene, private stage: Stage, outfit: string, isHero: boolean, dust: SprayKind) {
    this.figure = new KidFigure(outfit, SIZE);
    stage.add(this.figure.group);
    this.figure.onStep = () => {
      if (this.last) stage.fx.spray(dust, { x: this.last.x, y: 0.06, z: this.last.y }, { count: 2, reach: 0.28, size: 0.2, time: 0.42, up: 0.3 });
    };
    this.spark = scene.add.image(0, 0, 'star').setScale(0.5).setVisible(false);
    this.marker = isHero ? scene.add.triangle(0, 0, 0, 0, 24, 0, 12, 15, 0xf5c542).setStrokeStyle(3, 0x4a3528) : null;
  }

  attack(weapon: Kid['weapon']) {
    this.sinceAttack = 0;
    this.figure.squash(WEAPONS[weapon].type === 'melee' ? 1.6 : 0.7);
  }

  /** Something hit the kid. */
  bump() { this.figure.squash(4); }

  /** Where the weapon ends, so shots leave from there. */
  muzzle(): Point { return this.figure.muzzle(); }
  get turn() { return this.figure.turn; }

  update(kid: Kid, level: number, dt: number) {
    this.sinceAttack += dt;
    if (this.last) {
      const step = { x: kid.pos.x - this.last.x, y: kid.pos.y - this.last.y };
      if (Math.hypot(step.x, step.y) > 1e-4) this.heading = turnOf(step);
    }
    this.last = { ...kid.pos };
    const resting = kid.rest > 0;
    const wind = Math.min(0.2, 0.4 / WEAPONS[kid.weapon].rate); // seconds before the next blow
    const ready = this.sinceAttack < 1.5 && kid.cooldown > 0 && kid.cooldown < wind ? 1 : 0;
    this.figure.at(kid.pos);
    this.figure.update({
      aim: resting ? Math.PI / 4 : turnOf(kid.aim), heading: kid.moving ? this.heading : null, pace: kid.slow > 0 ? 0.8 : 1.6,
      weapon: kid.weapon, level, sinceAttack: this.sinceAttack, ready, resting,
    }, dt);
    this.figure.look.wash.set(1, 1, 1, kid.grace > 0 && !resting && Math.floor(kid.grace * 8) % 2 ? 0.5 : 0);

    const top = this.stage.toScreen({ x: kid.pos.x, y: HEAD * SIZE, z: kid.pos.y });
    const depth = depthOf(kid.pos);
    const now = performance.now();
    this.marker?.setPosition(top.x, top.y - 18 + Math.sin(now / 200) * 3).setDepth(depth + 0.2);
    this.spark.setVisible(kid.energy > 0 && !resting).setPosition(top.x + Math.cos(now / 150) * 38, top.y + 52 + Math.sin(now / 150) * 14).setDepth(depth + 0.2);
  }
}
