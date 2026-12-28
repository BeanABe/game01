// Author: Vu Le Minh
// The camera of the yard. It can go close to somebody while the buttons stay where they are, which is
// why these have a second camera of their own.
import * as Phaser from 'phaser';
import type { Point } from '../three/Effects';
import type { Stage } from '../three/Stage';
import { edge, view } from '../view';

export class YardCamera {
  private main: Phaser.Cameras.Scene2D.Camera;
  private flat: Phaser.Cameras.Scene2D.Camera;
  private near = 0; // 0 = the whole yard, 1 = as close as it goes
  private spot = { x: 640, y: 360 };
  private goal: { at: () => Point; zoom: number } | null = null;
  private zoom = 1.4;
  private lines: Phaser.GameObjects.Graphics;
  private bars: Phaser.GameObjects.Graphics;
  private rush = 0; // how strong the speed lines are

  /** Everything from this depth on belongs to the buttons. */
  constructor(scene: Phaser.Scene, private stage: Stage, hud: number, private fade: Phaser.GameObjects.Container[]) {
    this.main = scene.cameras.main;
    this.flat = scene.cameras.add(0, 0, this.main.width, this.main.height);
    this.bars = scene.add.graphics().setDepth(hud - 2);
    this.lines = scene.add.graphics().setDepth(hud - 1);
    const sort = () => {
      for (const o of scene.children.list as (Phaser.GameObjects.GameObject & { depth: number })[]) o.cameraFilter = o.depth >= hud - 2 ? this.main.id : this.flat.id;
    };
    scene.events.on(Phaser.Scenes.Events.PRE_RENDER, sort);
    scene.events.once(Phaser.Scenes.Events.SHUTDOWN, () => scene.events.off(Phaser.Scenes.Events.PRE_RENDER, sort));
    this.fit();
  }

  /** After the screen changed. */
  fit() {
    this.flat.setSize(this.main.width, this.main.height).setZoom(view.k).centerOn(640, 360);
    this.aim();
  }

  /** Goes close to something until leave() is called. */
  visit(at: () => Point, zoom: number) { this.goal = { at, zoom }; }
  leave() { this.goal = null; }

  /** Lines that shoot towards the middle, as in a comic. */
  thrill(strength = 1) { this.rush = strength; }

  shake(ms: number, strength: number) { this.main.shake(ms, strength); }

  update(dt: number) {
    if (!this.goal && this.near === 0 && this.rush === 0) return;
    if (this.goal) {
      const p = this.stage.toScreen(this.goal.at());
      // On the first look go straight for it, then follow softly.
      const k = this.near < 0.02 ? 1 : 1 - Math.exp(-dt * 7);
      this.spot.x += (p.x - this.spot.x) * k;
      this.spot.y += (p.y - this.spot.y) * k;
      this.zoom = this.goal.zoom;
    }
    this.near += ((this.goal ? 1 : 0) - this.near) * (1 - Math.exp(-dt * (this.goal ? 7 : 5)));
    if (!this.goal && this.near < 0.004) this.near = 0;
    this.rush = Math.max(0, this.rush - dt * 1.5);
    this.aim();
    this.comic();
    for (const c of this.fade) c.setAlpha(Math.max(0.02, 1 - this.near * 1.15)); // at 0 they would not feel a tap
  }

  private aim() {
    const zoom = 1 + (this.zoom - 1) * this.near;
    const [w, h] = [view.w / zoom / 2, view.h / zoom / 2];
    const between = (v: number, low: number, high: number) => Math.min(Math.max(v, low), high);
    const x = between(640 + (this.spot.x - 640) * this.near, edge.left + w, edge.right - w);
    const y = between(360 + (this.spot.y - 360) * this.near, edge.top + h, edge.bottom - h);
    this.main.setZoom(view.k * zoom).centerOn(x, y);
    this.stage.look(x, y, zoom);
  }

  private comic() {
    this.bars.clear();
    const high = 62 * this.near;
    if (high > 0.5) this.bars.fillStyle(0x2b1d18).fillRect(edge.left - 2, edge.top - 2, view.w + 4, high + 2).fillRect(edge.left - 2, edge.bottom - high, view.w + 4, high + 4);
    this.lines.clear();
    if (this.rush <= 0) return;
    const p = { x: (this.spot.x - this.main.midPoint.x) * (this.main.zoom / view.k) + 640, y: (this.spot.y - this.main.midPoint.y) * (this.main.zoom / view.k) + 360 };
    this.lines.fillStyle(0xffffff, 0.75 * Math.min(1, this.rush * 2));
    const far = Math.hypot(view.w, view.h) / 2 + 80;
    for (let i = 0; i < 46; i++) {
      const a = ((i + Math.random() * 0.8) / 46) * Math.PI * 2;
      const from = 270 + Math.random() * 150;
      const wide = 0.008 + Math.random() * 0.014;
      this.lines.fillTriangle(p.x + Math.cos(a) * from, p.y + Math.sin(a) * from * 0.72, p.x + Math.cos(a - wide) * far * 1.4, p.y + Math.sin(a - wide) * far * 1.4, p.x + Math.cos(a + wide) * far * 1.4, p.y + Math.sin(a + wide) * far * 1.4);
    }
  }
}
