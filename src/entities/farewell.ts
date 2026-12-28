// Author: Vu Le Minh
// How a visitor leaves: with a hop and a puff, the way a grown-up's weapon sends it, or as a beaten boss.
import * as Phaser from 'phaser';
import type { FormId } from '../config/tuning';
import type { Vec } from '../logic/types';
import { Actor } from '../three/Actor';
import type { Point } from '../three/Effects';
import { boxOf } from '../three/models';
import type { Stage } from '../three/Stage';

export type Exit = FormId | 'pop' | 'boss';

export class Farewell {
  private actor: Actor;
  private show = { x: 0, z: 0, lift: 0, wide: 1, tall: 1, spin: 0, tip: 0, ice: 0 };
  private alive = true;
  private girth: number;
  private high: number;

  /** `puff` is called where the visitor disappears. */
  constructor(private scene: Phaser.Scene, private stage: Stage, form: Exit, model: string, size: number, at: Vec, private turn: number, puff: (at: Point) => void) {
    this.actor = new Actor(model, { size });
    stage.add(this.actor.group);
    const { show } = this;
    Object.assign(show, { x: at.x, z: at.y });
    const box = boxOf(model);
    const high = (this.high = box.max.y * size);
    this.girth = Math.min(box.max.x - box.min.x, 1.7) * size;
    const { tweens } = scene;
    const { wash } = this.actor.look;
    const { fx } = stage;
    const middle = (): Point => ({ x: show.x, y: show.lift + (high * show.tall) / 2, z: show.z });
    const cloud = () => puff(middle());
    const done = () => this.destroy();
    switch (form) {
      case 'pop': // flat, then up and away
        tweens.add({ targets: show, tall: 0.55, wide: 1.3, duration: 85, ease: 'Quad.out' });
        tweens.add({ targets: show, tall: { from: 1.25, to: 0.2 }, wide: { from: 0.85, to: 0.2 }, lift: 1.1, spin: 5, delay: 85, duration: 210, ease: 'Quad.out', onComplete: () => { cloud(); done(); } });
        break;
      case 'boss': // holds its breath, stretches up to the sky and bursts into stars
        wash.set(1, 1, 1, 0.35);
        tweens.add({ targets: show, tall: 0.62, wide: 1.28, duration: 150, ease: 'Quad.out' });
        tweens.add({ targets: show, tall: { from: 1.3, to: 0.5 }, wide: { from: 0.8, to: 0.4 }, lift: 1.5, spin: 6.5, delay: 150, duration: 240, ease: 'Quad.out', onComplete: () => { cloud(); done(); } });
        break;
      case 'slugger': case 'shuttle': { // over the fence and far away
        const side = stage.toScreen(middle()).x < 640 ? -1 : 1;
        tweens.add({ targets: show, x: at.x + side * 3.4, z: at.y - side * 3.4, lift: 5.2, wide: 0.12, tall: 0.12, spin: side * 14, tip: side * 9, duration: 700, ease: 'Quad.out', onComplete: () => { const p = stage.toScreen(middle()); this.twinkle(p.x, p.y); done(); } });
        break;
      }
      case 'sword': // a flash of the blade, a short pause, then petals
        fx.slash({ ...middle(), y: high * 0.55 }, turn, high * 0.9, 0xffe08a, { time: 0.3, tip: -0.7 });
        tweens.add({ targets: show, tall: 0.96, delay: 200, duration: 60, onComplete: () => { cloud(); done(); } });
        break;
      case 'laser': // shrinks to nothing in a blue light
        wash.set(0.2, 0.85, 0.95, 0.85);
        tweens.add({ targets: show, wide: 0.01, tall: 0.01, lift: high * 0.5, spin: 4, duration: 480, ease: 'Back.in', onUpdate: () => fx.halo(middle(), high * 1.8 * show.tall, 0x5fe8f6, 0.7), onComplete: () => { cloud(); done(); } });
        break;
      case 'squirter': { // washed away, over and over
        const side = stage.toScreen(middle()).x < 640 ? -1 : 1;
        tweens.add({ targets: show, x: at.x + side * 2.2, z: at.y - side * 2.2, lift: 0.5, wide: 0.25, tall: 0.25, spin: side * 6, tip: side * 7, duration: 560, ease: 'Quad.out', onUpdate: () => fx.spray('water', middle(), { count: 1, reach: 0.5, size: 0.24, time: 0.45, up: 0.6 }), onComplete: () => { cloud(); done(); } });
        break;
      }
      case 'ruler': // stands up straight, bows, and is dismissed
        tweens.add({ targets: show, tall: 1.28, wide: 0.72, duration: 110, ease: 'Back.out' });
        tweens.add({ targets: show, tip: 0.7, delay: 260, duration: 170, yoyo: true, hold: 60, onComplete: () => { cloud(); done(); } });
        break;
      case 'chalk': // white all over, a sneeze, and only the dust is left
        wash.set(1, 1, 1, 0.8);
        tweens.add({ targets: show, tall: 1.18, wide: 0.9, duration: 230, ease: 'Quad.out' });
        tweens.add({ targets: show, tall: 0.5, wide: 1.4, delay: 260, duration: 90, ease: 'Quad.in', onComplete: () => { cloud(); done(); } });
        break;
      case 'pan': // flat as a pancake
        tweens.add({ targets: show, tall: 0.1, wide: 1.5, duration: 130, ease: 'Quad.out' });
        tweens.add({ targets: show, wide: 0.01, delay: 640, duration: 160, onStart: cloud, onComplete: done });
        break;
      case 'fire': // a hot seat: up it jumps, covered in soot
        wash.set(0.05, 0.03, 0.03, 0.75);
        fx.spray('flame', { x: at.x, y: 0.2, z: at.y }, { count: 10, reach: 0.6, size: 0.55, time: 0.5, up: 1.2 });
        tweens.add({ targets: show, lift: 2, tip: 0.4, duration: 360, ease: 'Quad.out', onComplete: () => { cloud(); done(); } });
        break;
      case 'ice': // stands frozen, then the ice breaks
        wash.set(0.36, 0.75, 1, 0.6);
        show.ice = 1;
        tweens.add({ targets: show, x: at.x + 0.06, duration: 45, yoyo: true, repeat: 3, delay: 330, onComplete: () => { cloud(); done(); } });
        break;
    }
    this.update(0);
  }

  /** One frame of the show. Returns false when it is over. */
  part(dt: number): boolean {
    if (this.alive) this.update(dt);
    return this.alive;
  }

  private update(dt: number) {
    const { x, z, lift, wide, tall, spin, tip, ice } = this.show;
    const { figure } = this.actor;
    this.actor.at({ x, y: z }, lift);
    figure.rotation.set(0, this.turn + spin, tip);
    figure.scale.set(wide, tall, wide);
    this.actor.play([{ name: 'hurt', pace: ice ? 0 : 1 }], dt);
    if (ice) this.stage.fx.show('ice', { x, y: 0, z }, { size: [this.girth * 1.25, this.high * 1.05, this.girth * 1.25], color: 0x9fdcff, alpha: 1 });
  }

  private twinkle(x: number, y: number) {
    const s = this.scene.add.image(Phaser.Math.Clamp(x, 40, 1240), Math.max(50, y), 'star').setDepth(705).setScale(0);
    this.scene.tweens.add({ targets: s, scale: 1.3, angle: 180, duration: 200, yoyo: true, onComplete: () => s.destroy() });
  }

  private destroy() {
    if (!this.alive) return;
    this.alive = false;
    this.actor.destroy();
  }
}
