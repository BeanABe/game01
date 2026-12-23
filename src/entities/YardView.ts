// Author: Vu Le Minh
// Draws the ground, house, fence and gate. The fence and garden change with the house level:
// wooden pickets, then a stone wall with flower boxes, then lanterns and a star on the roof.
import * as Phaser from 'phaser';
import { YARD, type DecorId, type PlaceId } from '../config/tuning';
import type { Vec } from '../logic/types';
import { depthOf, ISO, toScreen } from './iso';
import { COLOR } from './look';
import { THEMES, type Theme } from './themes';

const N = YARD.size;
const GATE_HALF = 1.05;
const SLOPE = ISO.halfH / ISO.halfW;
type G = Phaser.GameObjects.Graphics;
/** Decorations wear snow on a snowy day. */
export const decorPicture = (id: DecorId, snowy: boolean) => (snowy ? `${id}-snow` : id);
/** Decorations stand on the free lawn on both sides of the house. */
const DECOR_SPOTS: Record<DecorId, { x: number; y: number; scale: number }> = {
  pond: { x: 104, y: 326, scale: 0.6 }, rocket: { x: 232, y: 292, scale: 0.55 }, kennel: { x: 330, y: 256, scale: 0.75 },
  shrine: { x: 915, y: 262, scale: 0.55 }, lantern: { x: 1048, y: 296, scale: 0.33 }, sakura: { x: 1186, y: 330, scale: 0.54 },
};

export class YardView {
  private fence: Phaser.GameObjects.GameObject[] = [];
  private gate!: Phaser.GameObjects.Container;
  private gateHome = toScreen(YARD.gate);
  private panels: { mid: Vec; g: G }[] = [];
  private level = -1;
  private glows: Phaser.GameObjects.Image[] = [];
  private night = 0;

  private theme: Theme;

  constructor(private scene: Phaser.Scene, private place: PlaceId, decor: DecorId[]) {
    this.theme = THEMES[place];
    this.ground();
    // The wall corner nearest the viewer sits at pixel (202, 362) of the picture.
    const corner = toScreen({ x: 2.95, y: 4.5 });
    scene.add.image(corner.x, corner.y, this.theme.building).setOrigin(202 / 379, 362 / 374).setScale(0.88).setDepth(50);
    this.bush({ x: 0.6, y: 4.85 }, 1);
    this.bush({ x: 6.9, y: 0.5 }, 0.8);
    for (const id of decor) {
      const at = DECOR_SPOTS[id];
      scene.add.image(at.x, at.y, decorPicture(id, place === 'snow')).setOrigin(0.5, 1).setScale(at.scale).setDepth(1 + at.y / 100);
    }
    this.setLevel(0);
  }

  setLevel(level: number) {
    if (level === this.level) return;
    const upgraded = this.level >= 0;
    this.level = level;
    for (const o of this.fence) o.destroy();
    this.fence = [];
    this.glows = [];
    this.panels = [];
    this.buildFence();
    if (level >= 1) this.flowerBoxes();
    if (level >= 2) this.roofStar();
    this.setNight(this.night);
    if (upgraded) {
      for (const o of this.fence) {
        if (!(this.glows as unknown[]).includes(o)) this.scene.tweens.add({ targets: o, alpha: { from: 0, to: 1 }, duration: 350 });
      }
    }
  }

  /** Lanterns are faint by day and bright at night (0..1). */
  setNight(night: number) {
    this.night = night;
    for (const g of this.glows) g.setAlpha(0.15 + night * 0.85);
  }

  private glow(x: number, y: number, scale: number, depth: number) {
    this.glows.push(this.keep(this.scene.add.image(x, y, 'glow').setScale(scale).setDepth(depth).setBlendMode(Phaser.BlendModes.ADD)));
  }

  /** Shake whatever was bumped; both leaves of the gate count as one piece. */
  shake(at: Vec, atGate: boolean) {
    const panel = this.panels.reduce((a, b) => (Math.hypot(a.mid.x - at.x, a.mid.y - at.y) < Math.hypot(b.mid.x - at.x, b.mid.y - at.y) ? a : b));
    const target = atGate ? this.gate : panel.g;
    const home = atGate ? this.gateHome : { x: 0, y: 0 };
    this.scene.tweens.killTweensOf(target);
    target.setPosition(home.x, home.y).setAlpha(1);
    this.scene.tweens.add({ targets: target, x: home.x + 7, y: home.y - 4, duration: 50, yoyo: true, repeat: 3 });
  }

  private keep<T extends Phaser.GameObjects.GameObject>(o: T): T {
    this.fence.push(o);
    return o;
  }

  private quad(g: G, pts: Vec[], fill: number, line = true) {
    g.fillStyle(fill).fillPoints(pts as Phaser.Math.Vector2[], true);
    if (line) g.lineStyle(2.5, COLOR.outline).strokePoints(pts as Phaser.Math.Vector2[], true, true);
  }

  private ground() {
    const g = this.scene.add.graphics().setDepth(0);
    const c = this.theme;
    g.fillStyle(c.field).fillRect(0, 0, 1280, 720);
    const area = (x0: number, y0: number, x1: number, y1: number) =>
      [{ x: x0, y: y0 }, { x: x1, y: y0 }, { x: x1, y: y1 }, { x: x0, y: y1 }].map(toScreen);
    this.quad(g, area(YARD.gate.x - 0.8, N, YARD.gate.x + 0.8, N + 9), c.path, false); // path to the street
    this.quad(g, area(-0.3, -0.3, N + 0.3, N + 0.3), c.edge, false);
    this.quad(g, area(0, 0, N, N), c.grass, false);
    // Hide the hairline where the two halves of the diamond meet.
    const [west, east] = [toScreen({ x: 0, y: N }), toScreen({ x: N, y: 0 })];
    g.lineStyle(3, c.grass).lineBetween(west.x, west.y, east.x, east.y);
    for (let i = 0; i < N; i += 2) this.quad(g, area(i, 0, Math.min(N, i + 1), N), c.stripe, false);
    this.placeMarks(g);
    for (const [x, y] of [[2.25, 6.9], [2.1, 6.3], [1.9, 5.7], [1.7, 5.15]]) {
      const p = toScreen({ x, y });
      g.fillStyle(COLOR.stone).fillEllipse(p.x, p.y, 54, 25).lineStyle(2, 0x9b9184).strokeEllipse(p.x, p.y, 54, 25);
    }
    const rnd = new Phaser.Math.RandomDataGenerator(['garden']);
    for (let i = 0; i < 70; i++) {
      const p = { x: rnd.between(10, 1270), y: rnd.between(70, 710) };
      g.lineStyle(2, c.tuft, 0.8).lineBetween(p.x, p.y, p.x - 4, p.y - 8).lineBetween(p.x + 3, p.y, p.x + 5, p.y - 9);
      if (i % 5 === 0 && this.place !== 'snow') g.fillStyle(rnd.pick([0xffffff, COLOR.pink, COLOR.gold])).fillCircle(p.x + 14, p.y - 4, 4);
    }
  }

  /** Puddles in the rain, a painted ring in the school yard. */
  private placeMarks(g: G) {
    if (this.place === 'rain') {
      for (const [x, y, r] of [[5.4, 5.7, 1], [6.2, 3, 0.7], [1, 5.9, 0.6], [9.2, 5, 1], [3.4, 9.4, 0.8]]) {
        const p = toScreen({ x, y });
        g.fillStyle(0x7fb4cf, 0.75).fillEllipse(p.x, p.y, 110 * r, 46 * r).fillStyle(0xd3ecf7, 0.8).fillEllipse(p.x - 18 * r, p.y - 6 * r, 34 * r, 9 * r);
      }
    } else if (this.place === 'school') {
      const p = toScreen({ x: 5.6, y: 5.2 });
      g.lineStyle(5, 0xffffff, 0.75).strokeEllipse(p.x, p.y, 190, 98).strokeEllipse(p.x, p.y, 60, 31);
    }
  }

  private bush(at: Vec, scale: number) {
    const p = toScreen(at);
    const g = this.scene.add.graphics({ x: p.x, y: p.y }).setDepth(depthOf(at)).setScale(scale);
    for (const [r, c] of [[1, COLOR.outline], [0.9, this.place === 'snow' ? 0xe9f1f8 : 0x5f9e45]] as const) {
      g.fillStyle(c).fillCircle(-20, -14, 21 * r).fillCircle(20, -14, 21 * r).fillCircle(0, -28, 25 * r).fillCircle(0, -10, 22 * r);
    }
    g.fillStyle(this.place === 'snow' ? 0xffffff : 0x86c363).fillCircle(-6, -36, 8).fillCircle(16, -22, 6);
  }

  // ---- fence

  private buildFence() {
    const runs: [Vec, Vec][] = [
      [{ x: 0, y: 0 }, { x: N, y: 0 }], [{ x: 0, y: 0 }, { x: 0, y: N }], [{ x: N, y: 0 }, { x: N, y: N }],
      [{ x: 0, y: N }, { x: YARD.gate.x - GATE_HALF, y: N }], [{ x: YARD.gate.x + GATE_HALF, y: N }, { x: N, y: N }],
    ];
    for (const [a, b] of runs) {
      const parts = Math.max(1, Math.round(Math.hypot(b.x - a.x, b.y - a.y) / 1.9));
      const at = (t: number): Vec => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
      for (let i = 0; i < parts; i++) this.panel(at(i / parts), at((i + 1) / parts));
      for (let i = 0; i <= parts; i++) this.post(at(i / parts));
    }
    this.gate = this.keep(this.makeGate());
  }

  private panel(a: Vec, b: Vec) {
    const mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
    const back = mid.x === 0 || mid.y === 0;
    const g = this.keep(this.scene.add.graphics().setDepth(back ? 10 : depthOf(mid)));
    const [p, q] = [toScreen(a), toScreen(b)];
    const at = (t: number, up: number): Vec => ({ x: p.x + (q.x - p.x) * t, y: p.y + (q.y - p.y) * t - up });
    const strip = (lo: number, hi: number, fill: number) => this.quad(g, [at(0, lo), at(1, lo), at(1, hi), at(0, hi)], fill);
    if (this.level === 0) {
      strip(9, 15, COLOR.wood);
      strip(23, 29, COLOR.wood);
      const count = 6;
      for (let i = 0; i < count; i++) {
        const t = (i + 0.5) / count;
        const w = 0.055;
        this.quad(g, [at(t - w, 1), at(t + w, 1), at(t + w, 32), at(t, 39), at(t - w, 32)], COLOR.woodLight);
      }
    } else {
      strip(0, 32, COLOR.stone);
      g.fillStyle(0xa79d90);
      for (let i = 0; i < 9; i++) {
        const s = at(0.08 + ((i * 0.37) % 0.86), 7 + ((i * 11) % 20));
        g.fillEllipse(s.x, s.y, 15, 9);
      }
      strip(32, 39, COLOR.woodLight);
    }
    this.panels.push({ mid, g });
  }

  private post(at: Vec) {
    const p = toScreen(at);
    const back = at.x === 0 || at.y === 0;
    const depth = back ? 11 : depthOf(at) + 1;
    const g = this.keep(this.scene.add.graphics({ x: p.x, y: p.y }).setDepth(depth));
    const stone = this.level > 0;
    const w = stone ? 11 : 6;
    const h = w * SLOPE;
    const top = stone ? 46 : 42;
    const [light, dark, cap] = stone ? [0xd9d1c4, COLOR.grey, 0xf1ebe0] : [COLOR.woodLight, COLOR.wood, 0xe3b67c];
    this.quad(g, [{ x: -w, y: 0 }, { x: 0, y: h }, { x: 0, y: h - top }, { x: -w, y: -top }], light);
    this.quad(g, [{ x: w, y: 0 }, { x: 0, y: h }, { x: 0, y: h - top }, { x: w, y: -top }], dark);
    this.quad(g, [{ x: -w, y: -top }, { x: 0, y: h - top }, { x: w, y: -top }, { x: 0, y: -h - top }], cap);
    if (this.level < 2) return;
    this.glow(p.x, p.y - top - 12, 0.4, 702);
    g.fillStyle(0xffe08a).fillRect(-6, -top - 18, 12, 16).lineStyle(2.5, COLOR.outline).strokeRect(-6, -top - 18, 12, 16);
    g.fillStyle(COLOR.outline).fillTriangle(-11, -top - 18, 11, -top - 18, 0, -top - 28);
  }

  private flowerBoxes() {
    for (const [x, y] of [[4.6, N + 0.25], [6.4, N + 0.25], [N + 0.25, 2.4], [N + 0.25, 5.6]]) {
      const p = toScreen({ x, y });
      const alongX = y > N;
      const s = alongX ? SLOPE : -SLOPE;
      const g = this.keep(this.scene.add.graphics({ x: p.x, y: p.y }).setDepth(depthOf({ x, y }) + 3));
      this.quad(g, [{ x: -24, y: -24 * s }, { x: 24, y: 24 * s }, { x: 24, y: 24 * s - 13 }, { x: -24, y: -24 * s - 13 }], COLOR.wood);
      [-17, -6, 6, 17].forEach((fx, i) => {
        g.fillStyle(0x5f9e45).fillCircle(fx, fx * s - 16, 8);
        g.fillStyle([COLOR.red, COLOR.gold, COLOR.pink, 0xffffff][i]).fillCircle(fx, fx * s - 20, 5.5);
      });
    }
  }

  private roofStar() {
    const [x, y] = this.theme.building === 'school' ? [540, 58] : this.theme.building === 'kiosk' ? [545, 52] : [604, 64];
    this.glow(x, y, 0.75, 51);
    const star = this.keep(this.scene.add.image(x, y, 'star').setScale(1.5).setDepth(52));
    this.scene.tweens.add({ targets: star, angle: { from: -8, to: 8 }, duration: 900, yoyo: true, repeat: -1, ease: 'Sine.inOut' });
  }

  private makeGate() {
    const g = this.scene.add.graphics();
    const half = GATE_HALF * ISO.halfW - 8;
    const boards = 8;
    const [c1, c2] = this.level === 0 ? [COLOR.wood, COLOR.woodLight] : [0x4f7fa8, 0x6699c2];
    for (let i = 0; i < boards; i++) {
      const x0 = -half + (i * 2 * half) / boards;
      const x1 = x0 + (2 * half) / boards;
      const arch = (x: number) => 42 + 12 * Math.cos((x / half) * 1.4);
      this.quad(g, [
        { x: x0, y: x0 * SLOPE - 3 }, { x: x1, y: x1 * SLOPE - 3 },
        { x: x1, y: x1 * SLOPE - arch(x1) }, { x: x0, y: x0 * SLOPE - arch(x0) },
      ], i % 2 ? c1 : c2);
    }
    g.fillStyle(COLOR.gold).fillCircle(7, -20, 4).lineStyle(2, COLOR.outline).strokeCircle(7, -20, 4);
    return this.scene.add.container(this.gateHome.x, this.gateHome.y, [g]).setDepth(depthOf(YARD.gate) + 0.5);
  }
}
