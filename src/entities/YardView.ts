// Author: Vu Le Minh
// The lawn, the building and the fence. All of it changes with the house level: wooden pickets,
// then a stone wall with flower boxes and lanterns, then steel plates and a shield on the roof.
import * as Phaser from 'phaser';
import { decorModel, FALLEN, fenceModels, houseModel, PLANTS, TOWN, TREES, type BuildingModel, type Level } from '../config/models';
import { YARD, type DecorId, type PlaceId } from '../config/tuning';
import type { Vec } from '../logic/types';
import { COVER } from '../view';
import { Actor } from '../three/Actor';
import type { Point } from '../three/Effects';
import { Batch, boxOf, type Spot } from '../three/models';
import type { Stage } from '../three/Stage';
import { toScreen, toTile } from './iso';
import { THEMES, type Theme } from './themes';

const N = YARD.size;
const PANELS = 5; // on every side, 1.5 tiles each
const PANEL = N / PANELS;
const GATE_PANEL = 1;
/** Where the building stands, and how big it is so that the roof stays on the screen. */
const HOUSE = { x: 1.85, y: 2.85 };
const SCHOOL = { x: 1.8, y: 2.98 }; // its porch reaches further
const HOUSE_SIZE: Record<BuildingModel, number> = { house: 0.78, schoolhouse: 0.8, kiosk: 0.86, 'sweet-shop': 0.72 };
/** Where the golden star of a finished building stands on its roof, in metres of the model. */
const STAR_AT: Record<Exclude<BuildingModel, 'house'>, [number, number, number]> = { schoolhouse: [0, 4.37, 1.5], kiosk: [-1.2, 2.14, 1.4], 'sweet-shop': [0, 4, 0] };
/** Where the picture of the road lies on the sheet, and how big: CUT and SHARP in art3d/scripts/road.py. */
const ROAD = { x: -264, y: 366, scale: 0.5 };
/** The curved rows of stones along the road: the first one behind the gate, and how far apart they are. */
const BAYS = { first: 1.1, step: 2.2, count: 5 };
/** Puddles in the rain: painted ones, and [x, y] of those in the picture of the road that reach into the lawn. */
const PUDDLES = [[5.4, 5.7, 1], [6.2, 3, 0.7], [1, 5.9, 0.6], [9.2, 5, 1], [4.9, 9.6, 0.8]];
const ROAD_PUDDLES = [1, 2, 3, 4, 5].map((k) => [YARD.gate.x + (k % 2 ? 1.18 : -1.18), YARD.size + k * BAYS.step]);
type G = Phaser.GameObjects.Graphics;

/** Decorations stand on the free lawn on both sides of the house, and turn to the viewer. */
const DECOR_SPOTS: Record<DecorId, Vec & { size: number; turn: number }> = {
  pond: { x: -2.6, y: 6.7, size: 0.9, turn: 0.4 }, rocket: { x: -1.7, y: 4.4, size: 1.05, turn: 0.8 }, kennel: { x: -1.9, y: 2.35, size: 1, turn: 0.9 },
  shrine: { x: 3.7, y: -1.5, size: 1, turn: 0.6 }, lantern: { x: 5.6, y: -1.1, size: 0.95, turn: 0.8 }, sakura: { x: 8.8, y: -1.2, size: 1.1, turn: 0.5 },
};

/** The big trees of the school hide what stands behind them, so the lantern moves out in front. */
const decorSpot = (id: DecorId, place: PlaceId) => (id === 'lantern' && place === 'school' ? { ...DECOR_SPOTS.lantern, x: 9.5, y: 0.75 } : DECOR_SPOTS[id]);

interface Piece { batch: Batch; index: number; mid: Vec; side: boolean }

export class YardView {
  private fence: Batch[] = [];
  private panels: Piece[] = [];
  private gate: Actor | null = null;
  private house: Actor | null = null;
  private star: Actor | null = null;
  private living: { actor: Actor; move: string }[] = [];
  private folk: { actor: Actor; next: number; left: number }[] = [];
  private extras: Batch[] = [];
  private level = -1;
  private glows: { at: Point; size: number; color: number }[] = [];
  private night = 0;
  private goal = 0;
  private theme: Theme;
  private snowy: boolean;
  private home: Vec; // the middle of the building

  constructor(private scene: Phaser.Scene, private stage: Stage, private place: PlaceId, decor: DecorId[]) {
    this.theme = THEMES[place];
    this.snowy = place === 'snow';
    this.home = this.theme.building === 'schoolhouse' ? SCHOOL : HOUSE;
    this.ground();
    this.road();
    const s = this.snowy ? '-snow' : '';
    this.scatter(`bush${s}`, [{ x: 0.55, z: 5.7, size: 1.15 }, ...(TREES[place] ? [] : [{ x: 5.1, z: 0.6, size: 1.2 }, { x: 6.9, z: 0.5, size: 0.95 }])]);
    this.scatter(`mailbox${s}`, [{ x: 0.95, z: 7.95, turn: 0.35, size: 1.15 }]);
    this.plants();
    this.fallen();
    for (const { name, x, z, size, turn } of TREES[place] ?? []) this.grow(new Actor(name, { size, lean: false }), { x, y: z }, turn);
    this.town();
    for (const id of decor) {
      const at = decorSpot(id, place);
      const name = decorModel(id, place);
      const actor = new Actor(name, { size: at.size, lean: false, lamps: id === 'lantern' || id === 'kennel', water: id === 'pond' });
      this.grow(actor, at, at.turn);
    }
    this.setLevel(0);
  }

  private grow(actor: Actor, at: Vec, turn: number) {
    actor.at(at);
    actor.figure.rotation.y = turn;
    this.stage.add(actor.group);
    const move = ['swim', 'sway'].find((m) => actor.can(m));
    if (move) this.living.push({ actor, move });
  }

  /** A stall and people of the town, who wave now and then. */
  private town() {
    const { stall, folk = [] } = TOWN[this.place] ?? {};
    if (stall) this.grow(new Actor(stall.name, { size: stall.size, lean: false, lamps: true }), { x: stall.x, y: stall.z }, stall.turn);
    for (const f of folk) {
      const actor = new Actor(f.name, { size: f.size, lean: false });
      this.grow(actor, { x: f.x, y: f.z }, f.turn);
      this.folk.push({ actor, next: 2 + Math.random() * 6, left: 0 });
    }
  }

  setLevel(level: number) {
    if (level === this.level) return;
    const upgraded = this.level >= 0;
    this.level = level;
    this.clear();
    this.buildHouse(level as Level, upgraded);
    this.buildFence(level as Level);
    if (!upgraded) return;
    const grow = { k: 0.25 };
    this.scene.tweens.add({
      targets: grow, k: 1, duration: 450, ease: 'Back.out',
      onUpdate: () => { if (this.level === level) for (const b of this.fence) b.stretch(grow.k); },
    });
  }

  update(dt: number) {
    this.night += (this.goal - this.night) * (1 - Math.exp(-dt * 1.6));
    for (const g of this.glows) this.stage.fx.halo(g.at, g.size, g.color, 0.06 + this.night * 0.62);
    for (const { actor, move } of this.living) actor.play([{ name: move }], dt);
    for (const f of this.folk) {
      f.left -= dt;
      if ((f.next -= dt) < 0) { f.left = 2; f.next = 7 + Math.random() * 9; }
      f.actor.play([{ name: f.left > 0 ? 'wave' : 'idle', blend: 7 }], dt);
    }
    this.gate?.play([], dt);
    if (this.star) this.star.figure.rotation.y += dt * 0.9;
  }

  /** Lanterns are faint by day and bright at night (0..1). */
  setNight(night: number) { this.goal = night; }

  /** Shake whatever was bumped; both leaves of the gate count as one piece. */
  shake(at: Vec, atGate: boolean) {
    const near = this.panels.reduce((a, b) => (Math.hypot(a.mid.x - at.x, a.mid.y - at.y) < Math.hypot(b.mid.x - at.x, b.mid.y - at.y) ? a : b));
    const { gate } = this;
    const show = { k: 0 };
    const place = () => {
      const push = -show.k * 0.13;
      if (atGate) gate?.group.position.set(PANEL * (GATE_PANEL + 0.5), 0, N + push);
      else if (this.panels.includes(near)) near.batch.move(near.index, near.side ? push : 0, near.side ? 0 : push);
    };
    this.scene.tweens.add({ targets: show, k: { from: 0, to: 1 }, duration: 50, yoyo: true, repeat: 3, onUpdate: place, onComplete: () => { show.k = 0; place(); } });
  }

  private clear() {
    for (const b of this.fence) b.destroy();
    for (const a of [this.gate, this.house, this.star]) a?.destroy();
    this.fence = [];
    this.glows = [];
    this.panels = [];
    this.gate = this.house = this.star = null;
  }

  private scatter(name: string, spots: Spot[], options: { line?: number; sway?: number } = {}) {
    if (!spots.length) return;
    const batch = new Batch(name, spots, options);
    this.stage.add(batch.root);
    this.extras.push(batch);
    return batch;
  }

  // ---- lawn

  private quad(g: G, pts: Vec[], fill: number) { g.fillStyle(fill).fillPoints(pts as Phaser.Math.Vector2[], true); }

  private ground() {
    const g = this.scene.add.graphics().setDepth(0);
    const c = this.theme;
    this.scene.add.rectangle(640, 360, COVER.w, COVER.h, c.field).setDepth(-0.2);
    this.patches();
    const area = (x0: number, y0: number, x1: number, y1: number) =>
      [{ x: x0, y: y0 }, { x: x1, y: y0 }, { x: x1, y: y1 }, { x: x0, y: y1 }].map(toScreen);
    this.quad(g, area(-0.3, -0.3, N + 0.3, N + 0.3), c.edge);
    this.quad(g, area(0, 0, N, N), c.grass);
    // Hide the hairline where the two halves of the diamond meet.
    const [west, east] = [toScreen({ x: 0, y: N }), toScreen({ x: N, y: 0 })];
    g.lineStyle(3, c.grass).lineBetween(west.x, west.y, east.x, east.y);
    for (let i = 0; i < N; i += 2) this.quad(g, area(i, 0, Math.min(N, i + 1), N), c.stripe);
    this.placeMarks(g);
  }

  /** Soft lighter and darker spots, so that the field is not one flat colour. The yard is drawn over them. */
  private patches() {
    const { patches } = this.theme;
    const rnd = new Phaser.Math.RandomDataGenerator(['patches']);
    for (let i = 0; i < 64; i++) {
      const size = rnd.realInRange(0.9, 2.6);
      this.scene.add.image(rnd.realInRange(640 - COVER.w / 2, 640 + COVER.w / 2), rnd.realInRange(360 - COVER.h / 2, 360 + COVER.h / 2), 'patch')
        .setScale(size * rnd.realInRange(1, 1.6), size * 0.5).setTint(patches[i % 2]).setAlpha(rnd.realInRange(0.25, 0.5)).setDepth(-0.1);
    }
  }

  /** The road to the gate and the slabs behind it: a picture for every place, made by art3d/scripts/road.py from where the camera stands. */
  private road() {
    if (!this.scene.textures.exists(`road-${this.place}`)) return;
    this.scene.add.image(ROAD.x, ROAD.y, `road-${this.place}`).setOrigin(0).setScale(ROAD.scale).setDepth(0.5);
  }

  /** Puddles in the rain, a painted ring in the school yard. */
  private placeMarks(g: G) {
    if (this.place === 'rain') {
      for (const [x, y, r] of PUDDLES) { // like those on the road
        const p = toScreen({ x, y });
        g.fillStyle(0x5a6b52, 0.55).fillEllipse(p.x, p.y + 1, 116 * r, 52 * r).fillStyle(0x7cb8de).fillEllipse(p.x, p.y, 108 * r, 45 * r).fillStyle(0x93cbec).fillEllipse(p.x, p.y, 78 * r, 32 * r);
        g.lineStyle(1.5, 0xe2f3fb, 0.9).strokeEllipse(p.x + 8 * r, p.y, 30 * r, 13 * r).strokeEllipse(p.x + 8 * r, p.y, 54 * r, 23 * r);
      }
    } else if (this.place === 'school') {
      const p = toScreen({ x: 5.6, y: 5.2 });
      g.lineStyle(5, 0xffffff, 0.75).strokeEllipse(p.x, p.y, 190, 98).strokeEllipse(p.x, p.y, 60, 31);
    }
  }

  /** Grass, flowers or leaves around the yard, never on the path or under a decoration. */
  private plants() {
    const { often, rare } = PLANTS[this.place];
    if (!often.length) return;
    const rnd = new Phaser.Math.RandomDataGenerator(['garden']);
    const spots = new Map<string, Spot[]>([...often, ...rare].map((k) => [k, []]));
    const free = (x: number, y: number) => {
      const inside = x > -0.4 && y > -0.4 && x < N + 0.4 && y < N + 0.4;
      const onPath = Math.abs(x - YARD.gate.x) < 1.35 && y > 0;
      const { stall } = TOWN[this.place] ?? {};
      if (stall && Math.hypot(stall.x - x, stall.z + 0.3 - y) < 1.5) return false;
      return !inside && !onPath && !this.inPuddle(x, y) && !(Object.keys(DECOR_SPOTS) as DecorId[]).map((id) => decorSpot(id, this.place)).some((d) => Math.hypot(d.x - x, d.y - y) < 1.35);
    };
    for (let i = 0; i < (this.place === 'park' ? 230 : 330); i++) {
      const { x, y: z } = toTile(rnd.realInRange(640 - COVER.w / 2, 640 + COVER.w / 2), rnd.realInRange(-100, 340 + COVER.h / 2));
      if (!free(x, z)) continue;
      const kind = i % 5 < 3 ? often[i % often.length] : rare[(2 * Math.floor(i / 5) + i % 5 - 3) % rare.length];
      const big = kind.startsWith('leaf') ? 1.35 : 1;
      spots.get(kind)!.push({ x, z, turn: rnd.realInRange(0, 6.28), size: big * rnd.realInRange(0.85, 1.25) });
    }
    this.verge(rnd, often, rare, spots);
    if (spots.has('grass-small')) spots.get('grass-small')!.push(...[4.4, 5.9].map((x) => ({ x, z: 0.45, size: 0.9 })));
    for (const [kind, list] of spots) this.scatter(kind, list, { line: 0.012, sway: 0.09 });
  }

  private inPuddle(x: number, y: number) {
    return this.place === 'rain' && (PUDDLES.some(([a, b, r]) => Math.hypot(a - x, b - y) < 1.15 * r) || ROAD_PUDDLES.some(([a, b]) => Math.hypot(a - x, b - y) < 0.6));
  }

  /** Bunches of grass and flowers behind the curved rows of stones, where the road meets the lawn. */
  private verge(rnd: Phaser.Math.RandomDataGenerator, often: readonly string[], rare: readonly string[], spots: Map<string, Spot[]>) {
    for (let k = 0; k < BAYS.count; k++) {
      for (const side of [-1, 1]) {
        if (k === 0 && side < 0) continue; // the mailbox
        const mid = N + BAYS.first + k * BAYS.step + rnd.realInRange(-0.2, 0.2);
        for (let i = 0; i < 3 + (k + side + 1) % 2; i++) {
          const kind = i % 3 === 1 ? rare[(k * 2 + (side > 0 ? 1 : 0)) % rare.length] : often[(i + k) % often.length];
          const [x, z] = [YARD.gate.x + side * rnd.realInRange(0.95, 1.4), mid + rnd.realInRange(-0.42, 0.42)];
          const [turn, size] = [rnd.realInRange(0, 6.28), rnd.realInRange(0.6, 0.9)];
          if (!this.inPuddle(x, z)) spots.get(kind)!.push({ x, z, turn, size });
        }
      }
    }
  }

  /** Petals or leaves under the tree, and a few that the wind carried into the yard. */
  private fallen() {
    const kinds = FALLEN[this.place];
    if (!kinds) return;
    const rnd = new Phaser.Math.RandomDataGenerator(['wind']);
    const autumn = this.place === 'park' || this.place === 'school';
    const trees = [DECOR_SPOTS.sakura, ...(TREES[this.place] ?? []).map((t) => ({ x: t.x, y: t.z }))];
    const spots = new Map<string, Spot[]>(kinds.map((k) => [k, []]));
    const drop = (x: number, z: number, size: number) => spots.get(rnd.pick([...kinds]))!.push({ x, z, turn: rnd.realInRange(0, 6.28), size: size * rnd.realInRange(0.8, 1.2) });
    const size = autumn ? 1.15 : 1.3;
    for (let i = 0; i < (autumn ? 46 : 34) * trees.length; i++) {
      const tree = trees[i % trees.length];
      const [a, r] = [rnd.realInRange(0, 6.28), 0.5 + 2.2 * Math.sqrt(rnd.frac())];
      const at = { x: tree.x + Math.cos(a) * r, y: tree.y + Math.sin(a) * r };
      if (at.y < -0.35 || at.x > N + 0.35 || (tree !== trees[0] && at.y > 0.2 && at.x > 3.8 && at.x < N - 0.2)) drop(at.x, at.y, size);
    }
    for (let i = 0; i < (autumn ? 34 : 16); i++) { // blown against the fences on the far side
      const [along, near] = [rnd.realInRange(0.4, N - 0.3), 0.25 + 1.1 * rnd.frac() ** 2];
      const [x, z] = i % 2 ? [Math.max(along, 3.9), near] : [near, Math.max(along, 5.2)];
      drop(x, z, size * 0.85);
    }
    for (const [kind, list] of spots) this.scatter(kind, list, { line: 0.008 });
    if (autumn) this.scatter('leaf-pile', [this.place === 'park' ? { x: 6.9, z: 0.75, size: 0.62, turn: 0.4 } : { x: 5.9, z: 0.45, size: 0.6, turn: 0.4 }, { x: 8.9, z: 8.3, size: 1, turn: 1.1 }, { x: -1.2, z: 9.3, size: 0.95, turn: 2.2 }, ...(TOWN[this.place]?.stall ? [] : [{ x: 10.6, z: 1.2, size: 0.8, turn: 3 }])], { line: 0.01 });
  }

  // ---- house and fence

  private buildHouse(level: Level, upgraded: boolean) {
    const { building } = this.theme;
    this.house = new Actor(houseModel(building, level, this.snowy), { size: HOUSE_SIZE[building], lean: false, line: 0.02, lamps: true });
    this.house.at(this.home);
    this.stage.add(this.house.group);
    const { figure } = this.house;
    if (upgraded) this.scene.tweens.add({ targets: figure.scale, y: { from: 0.7, to: 1 }, x: { from: 1.06, to: 1 }, z: { from: 1.06, to: 1 }, duration: 500, ease: 'Back.out' });
    if (building === 'house' || level < 2) return;
    this.star = new Actor('roof-star', { lean: false, size: 1.2 });
    const [x, y, z] = STAR_AT[building].map((v) => v * HOUSE_SIZE[building]);
    this.star.at({ x: this.home.x + x, y: this.home.y + z }, y);
    this.stage.add(this.star.group);
  }

  private buildFence(level: Level) {
    const { panel, post, front, gate, pillars } = fenceModels(level, this.snowy, this.theme.building);
    const middle = (i: number) => PANEL * (i + 0.5);
    const all = [...Array(PANELS).keys()];
    const quarter = Math.PI / 2;
    const spots: Spot[] = [
      ...all.map((i) => ({ x: middle(i), z: 0, turn: Math.PI })), ...all.map((i) => ({ x: 0, z: middle(i), turn: -quarter })),
      ...all.map((i) => ({ x: N, z: middle(i), turn: quarter })), ...all.filter((i) => i !== GATE_PANEL).map((i) => ({ x: middle(i), z: N, turn: 0 })),
    ];
    const add = (name: string, list: Spot[]) => {
      const batch = new Batch(name, list, { line: 0.016, lamps: (name === front || !!pillars?.some((p) => p === name)) && level === 1 });
      this.stage.add(batch.root);
      this.fence.push(batch);
      return batch;
    };
    const panels = add(panel, spots);
    this.panels = spots.map((s, index) => ({ batch: panels, index, mid: { x: s.x, y: s.z }, side: Math.abs(Math.sin(s.turn ?? 0)) > 0.5 }));
    const posts: Spot[] = [];
    const lamps: Spot[] = [];
    for (let i = 0; i <= PANELS; i++) {
      const p = i * PANEL;
      if (!pillars || (i !== GATE_PANEL && i !== GATE_PANEL + 1)) lamps.push({ x: p, z: N });
      if (i < PANELS) lamps.push({ x: N, z: p });
      posts.push({ x: p, z: 0 });
      if (i > 0 && i < PANELS) posts.push({ x: 0, z: p });
    }
    const corner = (s: Spot) => s.x === N && s.z === 0;
    pillars?.forEach((name, i) => add(name, [{ x: (GATE_PANEL + i) * PANEL, z: N }]));
    if (front === post) add(post, [...posts, ...lamps.filter((s) => !corner(s))]);
    else { add(post, posts); add(front, lamps.filter((s) => !corner(s))); }
    if (level > 0) {
      const top = boxOf(front).max.y - 0.16;
      for (const s of lamps) {
        this.glows.push({ at: { x: s.x, y: top, z: s.z }, size: level > 1 ? 0.9 : 1.15, color: level > 1 ? 0x7fdcff : 0xffc058 });
      }
      if (pillars) for (const i of [0, 1]) this.glows.push({ at: { x: (GATE_PANEL + i) * PANEL, y: boxOf(pillars[i]).max.y - 0.12, z: N }, size: 1.3, color: level > 1 ? 0x7fdcff : 0xffc058 });
      add(`flower-box${this.snowy ? '-snow' : ''}`, [{ x: 4.5, z: N + 0.3 }, { x: 6, z: N + 0.3 }, { x: N + 0.3, z: 2.25, turn: quarter }, { x: N + 0.3, z: 5.25, turn: quarter }]);
    }
    if (level > 1 && this.theme.building === 'house') {
      this.glows.push({ at: { x: HOUSE.x - 0.05 * HOUSE_SIZE.house, y: 5.42 * HOUSE_SIZE.house, z: HOUSE.y + 0.55 * HOUSE_SIZE.house }, size: 2.6, color: 0x7fdcff });
    }
    this.gate = new Actor(gate, { lean: false, line: 0.016 });
    this.gate.at({ x: middle(GATE_PANEL), y: N });
    this.stage.add(this.gate.group);
  }
}
