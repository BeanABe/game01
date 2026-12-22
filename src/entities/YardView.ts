// Author: Vu Le Minh
// Draws the ground, path, fence and gate, and places the house.
import * as Phaser from 'phaser';
import { YARD } from '../config/tuning';
import type { Vec } from '../logic/types';
import { depthOf, toScreen } from './iso';
import { COLOR } from './look';

const N = YARD.size;
const GATE_HALF = 1.2;

export class YardView {
  private gate: Phaser.GameObjects.Container;
  private gateHome: Vec;

  constructor(private scene: Phaser.Scene) {
    this.ground();
    this.fence();
    const mid = toScreen(YARD.gate);
    this.gateHome = mid;
    this.gate = this.makeGate(mid);
    // The wall corner nearest the viewer sits at pixel (202, 362) of the picture.
    const corner = toScreen({ x: 3.4, y: 5.2 });
    scene.add.image(corner.x, corner.y, 'house').setOrigin(202 / 379, 362 / 374).setScale(0.9).setDepth(50);
    this.bush({ x: 0.75, y: 5.6 }, 1);
    this.bush({ x: 9.2, y: 0.8 }, 0.9);
    this.bush({ x: 8.5, y: 0.6 }, 0.7);
  }

  gateScreen() { return this.gateHome; }

  shakeGate(health: number) {
    this.scene.tweens.killTweensOf(this.gate);
    this.gate.setPosition(this.gateHome.x, this.gateHome.y);
    this.scene.tweens.add({ targets: this.gate, x: this.gateHome.x + 7, y: this.gateHome.y - 4, duration: 50, yoyo: true, repeat: 3 });
    this.setHealth(health);
  }

  /** The gate leans a little more as it loses hearts. */
  setHealth(health: number) {
    this.gate.setAngle((1 - health) * -5);
  }

  private quad(g: Phaser.GameObjects.Graphics, pts: Vec[], fill: number, line = true) {
    g.fillStyle(fill).fillPoints(pts as Phaser.Math.Vector2[], true);
    if (line) g.lineStyle(2.5, COLOR.outline).strokePoints(pts as Phaser.Math.Vector2[], true, true);
  }

  private ground() {
    const g = this.scene.add.graphics().setDepth(0);
    g.fillStyle(0xa9d478).fillRect(0, 0, 1280, 720);
    const area = (x0: number, y0: number, x1: number, y1: number) =>
      [{ x: x0, y: y0 }, { x: x1, y: y0 }, { x: x1, y: y1 }, { x: x0, y: y1 }].map(toScreen);
    // Path from the street to the gate.
    this.quad(g, area(YARD.gate.x - 0.8, N, YARD.gate.x + 0.8, N + 9), 0xe6d3a8, false);
    // The lawn, with a soft darker rim.
    this.quad(g, area(-0.35, -0.35, N + 0.35, N + 0.35), 0x86b957, false);
    this.quad(g, area(0, 0, N, N), 0xb6de83, false);
    for (let i = 0; i < N; i += 2) {
      g.fillStyle(0xadd77a).fillPoints(area(i, 0, i + 1, N) as Phaser.Math.Vector2[], true);
    }
    // Stepping stones to the front door.
    for (const [x, y] of [[3.4, 9.2], [3.2, 8.4], [2.9, 7.6], [2.6, 6.8], [2.3, 6.1]]) {
      const p = toScreen({ x, y });
      g.fillStyle(COLOR.stone).fillEllipse(p.x, p.y, 52, 24).lineStyle(2, 0x9b9184).strokeEllipse(p.x, p.y, 52, 24);
    }
    const rnd = new Phaser.Math.RandomDataGenerator(['garden']);
    for (let i = 0; i < 70; i++) {
      const p = { x: rnd.between(10, 1270), y: rnd.between(70, 710) };
      g.lineStyle(2, 0x7fae4e, 0.8).lineBetween(p.x, p.y, p.x - 4, p.y - 8).lineBetween(p.x + 3, p.y, p.x + 5, p.y - 9);
      if (i % 5 === 0) {
        g.fillStyle(rnd.pick([0xffffff, COLOR.pink, COLOR.gold])).fillCircle(p.x + 14, p.y - 4, 4);
      }
    }
  }

  private bush(at: Vec, scale: number) {
    const p = toScreen(at);
    const g = this.scene.add.graphics({ x: p.x, y: p.y }).setDepth(depthOf(at)).setScale(scale);
    for (const [r, c] of [[1, COLOR.outline], [0.9, 0x5f9e45]] as const) {
      g.fillStyle(c).fillCircle(-20, -14, 21 * r).fillCircle(20, -14, 21 * r).fillCircle(0, -28, 25 * r).fillCircle(0, -10, 22 * r);
    }
    g.fillStyle(0x86c363).fillCircle(-6, -36, 8).fillCircle(16, -22, 6);
  }

  private fence() {
    const corners: [Vec, Vec][] = [
      [{ x: 0, y: 0 }, { x: N, y: 0 }], [{ x: 0, y: 0 }, { x: 0, y: N }],
      [{ x: N, y: 0 }, { x: N, y: N }],
      [{ x: 0, y: N }, { x: YARD.gate.x - GATE_HALF, y: N }], [{ x: YARD.gate.x + GATE_HALF, y: N }, { x: N, y: N }],
    ];
    for (const [a, b] of corners) {
      const len = Math.hypot(b.x - a.x, b.y - a.y);
      const parts = Math.max(1, Math.round(len / 2));
      const at = (t: number): Vec => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
      for (let i = 0; i < parts; i++) this.fencePanel(at(i / parts), at((i + 1) / parts));
      for (let i = 0; i <= parts; i++) this.post(at(i / parts), 40);
    }
  }

  private fencePanel(a: Vec, b: Vec) {
    const mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
    const back = a.x + b.x === 0 || a.y + b.y === 0;
    const g = this.scene.add.graphics().setDepth(back ? 10 : depthOf(mid));
    const [p, q] = [toScreen(a), toScreen(b)];
    const strip = (lo: number, hi: number, fill: number) =>
      this.quad(g, [{ x: p.x, y: p.y - lo }, { x: q.x, y: q.y - lo }, { x: q.x, y: q.y - hi }, { x: p.x, y: p.y - hi }], fill);
    strip(0, 12, COLOR.stone);
    strip(13, 22, COLOR.wood);
    strip(23, 32, COLOR.woodLight);
  }

  private post(at: Vec, height: number) {
    const p = toScreen(at);
    const back = at.x === 0 || at.y === 0;
    const g = this.scene.add.graphics({ x: p.x, y: p.y }).setDepth(back ? 11 : depthOf(at) + 1);
    const w = 9;
    const h = w * 0.52;
    this.quad(g, [{ x: -w, y: 0 }, { x: 0, y: h }, { x: 0, y: h - height }, { x: -w, y: -height }], 0xd9d1c4);
    this.quad(g, [{ x: w, y: 0 }, { x: 0, y: h }, { x: 0, y: h - height }, { x: w, y: -height }], COLOR.grey);
    this.quad(g, [{ x: -w, y: -height }, { x: 0, y: h - height }, { x: w, y: -height }, { x: 0, y: -h - height }], 0xf1ebe0);
  }

  private makeGate(mid: Vec) {
    const g = this.scene.add.graphics();
    const slope = 0.52;
    const half = GATE_HALF * 50 - 8;
    const boards = 8;
    for (let i = 0; i < boards; i++) {
      const x0 = -half + (i * 2 * half) / boards;
      const x1 = x0 + (2 * half) / boards;
      const arch = (x: number) => 40 + 12 * Math.cos((x / half) * 1.4);
      this.quad(g, [
        { x: x0, y: x0 * slope - 3 }, { x: x1, y: x1 * slope - 3 },
        { x: x1, y: x1 * slope - arch(x1) }, { x: x0, y: x0 * slope - arch(x0) },
      ], i % 2 ? COLOR.wood : COLOR.woodLight);
    }
    g.fillStyle(COLOR.gold).fillCircle(7, -20, 4).lineStyle(2, COLOR.outline).strokeCircle(7, -20, 4);
    return this.scene.add.container(mid.x, mid.y, [g]).setDepth(depthOf(YARD.gate) + 0.5);
  }
}
