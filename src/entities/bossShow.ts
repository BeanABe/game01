// Author: Vu Le Minh
// What belongs to one boss only: how it turns up in front of the gate, the rings it blows and what flies off
// when it is beaten.
import type { BossKind, PlaceId, VisitorKind } from '../config/tuning';
import type { Ring, Vec } from '../logic/types';
import type { Decal, SpotId } from '../three/Decals';
import type { SprayKind } from '../three/Effects';
import type { ShapeId } from '../three/shapes';
import type { Stage } from '../three/Stage';

const TURN = Math.PI * 2;
const clamp = (t: number) => Math.min(1, Math.max(0, t));

// ---- rings ----------------------------------------------------------------

interface RingLook {
  shape: ShapeId; color: number; glow: number;
  riders?: [ShapeId, number, number][]; // what runs around on a band: shape, colour, size
  picture?: SpotId; // the big ring on the grass
}
const WIND: RingLook = { shape: 'band', color: 0xa8efcf, glow: 0x9ff0c8, picture: 'ring-wind', riders: [['maple', 0xf28c28, 0.4], ['petal', 0x6cc04a, 0.36], ['maple', 0xe4572e, 0.36], ['petal', 0x86d45c, 0.36]] };
const SNOW: RingLook = { shape: 'band', color: 0x9fdcff, glow: 0x8fd8ff, picture: 'ring-snow', riders: [['flake', 0xffffff, 0.5], ['shard', 0xd8f3ff, 0.34], ['flake', 0xffffff, 0.5], ['shard', 0xd8f3ff, 0.34]] };
const SOUND: RingLook = { shape: 'band', color: 0xffd23a, glow: 0xffd447, picture: 'ring-sound', riders: [['star', 0xfff0a0, 0.42], ['star', 0xffa62e, 0.42], ['star', 0xfff0a0, 0.42]] };
const WATER: RingLook = { shape: 'band', color: 0x35aeea, glow: 0x5cc4ff, riders: [['drop', 0xa9e2ff, 0.34], ['drop', 0xa9e2ff, 0.34], ['drop', 0xa9e2ff, 0.34]] };
const ROAR: RingLook = { shape: 'roar', color: 0xff8a1e, glow: 0xffa040 };
const FIRE: RingLook = { shape: 'foxflame', color: 0x2f7dff, glow: 0x3f8cff };
const RINGS: Partial<Record<VisitorKind, RingLook>> = {
  tengu: WIND, yukionna: SNOW, golem: SNOW, snowbot: SNOW, bellmecha: SOUND, komainu: ROAR, shisa: ROAR, kyubi: FIRE, andon: FIRE,
  ramen: { shape: 'naruto', color: 0xfffaf2, glow: 0xffc060 }, cakeking: { shape: 'donut', color: 0xff9fc4, glow: 0xffb3d0 }, aquadragon: WATER,
};
const HIGH = 0.5; // metres above the grass

/** One ring in flight. */
export function drawRing({ fx }: Stage, r: Ring, place: PlaceId) {
  const plain = place === 'snow' ? 0x6fcdf5 : 0x7bd84a;
  const look: RingLook = RINGS[r.by] ?? { shape: 'hoop', color: plain, glow: plain };
  const size = 0.42 + (1 - r.life / 2) * 0.24; // it grows on its way
  const at = { x: r.pos.x, y: HIGH, z: r.pos.y };
  const sway = Math.sin(r.life * 9) * 0.25;
  fx.halo(at, size * 3, look.glow, 0.35);
  if (look.shape === 'foxflame') { // little flames that run around in a circle
    for (let i = 0; i < 4; i++) {
      const a = (i / 4) * TURN + r.life * 4;
      const k = size * (0.95 + 0.12 * Math.sin(r.life * 31 + i * 2));
      fx.show('foxflame', { x: at.x + Math.cos(a) * size * 0.85, y: 0.42, z: at.z + Math.sin(a) * size * 0.85 }, { size: [k, k * 1.2, k], color: look.color, turn: Math.PI / 4, roll: Math.sin(r.life * 17 + i) * 0.2 });
    }
  } else if (look.shape === 'roar') fx.show('roar', at, { size: size * 1.05, color: look.color, turn: Math.atan2(r.vel.x, r.vel.y) });
  else if (look.shape === 'naruto') fx.show('naruto', at, { size: size * 2.1, color: look.color, tip: -Math.PI / 2 + 0.35 + sway, roll: r.life * 7 }); // lies flat like a disc and whirls
  else fx.show(look.shape, at, { size, color: look.color, turn: r.life * 4, tip: look.riders ? 0 : sway });
  look.riders?.forEach(([shape, color, big], i, all) => {
    const a = (i / all.length) * TURN + r.life * 5;
    fx.show(shape, { x: at.x + Math.cos(a) * size * 0.82, y: at.y + 0.12, z: at.z + Math.sin(a) * size * 0.82 }, { size: big * (0.8 + size * 0.5), color, turn: shape === 'drop' ? -a : Math.PI / 4, tip: shape === 'petal' || shape === 'drop' ? 0 : -0.5, roll: shape === 'drop' ? 0 : Math.sin(r.life * 6 + i) * 0.5 });
  });
}

/** The big ring that runs over the grass while a boss blows. */
export function blow(stage: Stage, by: BossKind, at: Vec) {
  const look = RINGS[by];
  if (look?.picture) stage.decals.wave(look.picture, at, 5, 0.75);
  else stage.fx.ring({ x: at.x, y: 0.1, z: at.y }, 2.6, look?.glow ?? 0x9be86a, 0.6);
}

// ---- coming ---------------------------------------------------------------

type Way = 'dig' | 'beam' | 'puddle' | 'drop' | 'whirl' | 'puff' | 'fire';
const WAYS: Record<PlaceId, Way> = { garden: 'dig', rain: 'puddle', snow: 'drop', school: 'whirl', sweets: 'puff', park: 'fire' };

/** How a figure stands while it turns up; 1 is its own size. */
export interface Pose { lift: number; wide: number; tall: number; spin: number; blue: number }
/** 0 at the start, then a little too big, then 1. */
const spring = (t: number) => (t <= 0 ? 0 : 1 - Math.cos(t * TURN * 1.25) * Math.exp(-5.5 * t));

export class Arrival {
  private way: Way;
  private at: { x: number; y: number; z: number };
  private pool: Decal | null = null;
  private clock = 0;
  private next = 0;
  private banged = false;

  /** `bang` is called in the moment that shakes the ground. */
  constructor(private stage: Stage, kind: BossKind, place: PlaceId, private pos: Vec, private bang: () => void) {
    this.way = kind === 'ufo' ? 'beam' : WAYS[place];
    this.at = { x: pos.x, y: 0.1, z: pos.y };
    if (this.way === 'puddle') this.pool = stage.decals.lay('puddle')?.outside() ?? null;
  }

  /** Several times a second something small happens. */
  private tick(dt: number, every: number) {
    this.clock += dt;
    this.next -= dt;
    if (this.next > 0 || dt === 0) return false;
    this.next = every;
    return true;
  }
  private near(r: number, y = 0.1) { const a = Math.random() * TURN; return { x: this.at.x + Math.cos(a) * r, y, z: this.at.z + Math.sin(a) * r }; }
  private puddle(size: number) { this.pool?.spot(this.pos, Math.max(0.05, size) * (1 + Math.sin(this.clock * 6) * 0.02), 0.6); }

  /** The sign before it comes; `t` runs from 0 to 1. */
  sign(t: number, dt: number) {
    const { fx } = this.stage;
    const now = this.tick(dt, 0.16 - 0.1 * t);
    if (this.way === 'puddle') {
      this.puddle(2.7 * clamp(t * 1.4));
      if (now) { fx.drift('bubble', this.near(0.7 * t), { x: 0, y: 0.7, z: 0 }, 0.16 + 0.12 * t, 0.7); if (Math.random() < 0.4) fx.spray('water', this.near(0.5 * t), { count: 2, reach: 0.3, size: 0.13, time: 0.4, up: 1.4 }); }
    } else if (this.way === 'fire') {
      const n = Math.ceil(t * 6);
      for (let i = 0; i < n; i++) this.wisp((i / 6) * TURN + this.clock * 1.7, 1.25 - 0.35 * t, 0.55 + 0.15 * Math.sin(this.clock * 3 + i), 0.5);
      fx.halo({ ...this.at, y: 0.6 }, 4 * t, 0x3f8cff, 0.6 * t);
    } else if (this.way === 'beam') {
      this.hoops(clamp(t * 3));
      if (now) fx.drift('glint', this.near(0.8), { x: 0, y: 2.4, z: 0 }, 0.16, 0.8);
    } else if (now) {
      if (this.way === 'dig') { fx.spray('clod', this.near(0.5 * t), { count: 2, reach: 0.35 + 0.3 * t, size: 0.11 + 0.05 * t, time: 0.5, up: 1.8 }); fx.spray('dust', this.near(0.5), { count: 1, reach: 0.3, size: 0.3, time: 0.45, up: 0.3 }); }
      if (this.way === 'drop') fx.drift('snowdust', this.near(0.9 * Math.random(), 5), { x: 0, y: -7.5, z: 0 }, 0.16 + 0.2 * t, 0.7);
      if (this.way === 'whirl') this.swirl(1.4, 2);
      if (this.way === 'puff') fx.drift('steam', this.near(0.6), { x: 0, y: 0.8, z: 0 }, 0.3 + 0.35 * t, 0.7);
    }
  }

  /** The light under a flying saucer: hoops that sink to the ground one after the other. */
  private hoops(strength: number, top = 6) {
    for (let i = 0; i < 6; i++) {
      const y = (1 - ((this.clock * 0.9 + i / 6) % 1)) * 6;
      const r = (1.25 - y * 0.12) * strength;
      if (y < top && r > 0.05) this.stage.fx.show('ring', { ...this.at, y: y + 0.05 }, { size: [r, 0.8, r], color: 0x8cff66, alpha: 0.7 });
    }
  }
  private wisp(a: number, r: number, y: number, size: number) {
    this.stage.fx.show('foxflame', { x: this.at.x + Math.cos(a) * r, y, z: this.at.z + Math.sin(a) * r }, { size: [size, size * (1.2 + 0.15 * Math.sin(this.clock * 23 + a)), size], color: 0x2f7dff, turn: Math.PI / 4, roll: Math.sin(this.clock * 13 + a) * 0.2 });
  }
  private swirl(r: number, n: number) {
    for (let i = 0; i < n; i++) {
      const p = this.near(r * (0.5 + Math.random() * 0.5), 0.2 + Math.random() * 1.6);
      const [x, z] = [p.x - this.at.x, p.z - this.at.z];
      this.stage.fx.drift((['petal', 'maple', 'charm'] as const)[Math.floor(Math.random() * 3)], p, { x: -z * 4.5 - x, y: 0.9, z: x * 4.5 - z }, 0.24, 0.7);
    }
  }
  private burst(kind: SprayKind, count: number, reach: number, size: number, time = 0.8, up = 0.8, y = 0.2) { this.stage.fx.spray(kind, { ...this.at, y }, { count, reach, size, time, up }); }

  /** The moment itself; `k` runs from 0 to 1. */
  come(k: number, dt: number): Pose {
    const { fx, decals } = this.stage;
    const now = this.tick(dt, 0.04);
    const pose: Pose = { lift: 0, wide: 1, tall: 1, spin: 0, blue: 0 };
    const first = (at: number) => { if (this.banged || k < at) return false; this.banged = true; this.bang(); return true; };
    switch (this.way) {
      case 'dig': case 'puddle': { // grows out of the ground
        const up = spring(clamp((k - 0.08) / 0.9));
        pose.tall = Math.max(0.03, up);
        pose.wide = 0.75 + 0.25 * up;
        this.puddle(2.7 + 0.3 * Math.sin(k * 9));
        if (!first(0.08)) break;
        if (this.way === 'dig') { this.burst('clod', 18, 1.7, 0.2, 0.9, 1.4); this.burst('dust', 14, 1.6, 0.55, 0.8, 0.3); decals.stain('crack', this.pos, 3, { stay: 2, fade: 1.5, outside: true }); }
        else { this.burst('water', 34, 1.9, 0.24, 0.8, 1.6); this.burst('bubble', 8, 1.2, 0.3, 0.9, 1); fx.ring(this.at, 1.9, 0x9fdcff, 0.6); }
        break;
      }
      case 'drop': { // falls from the sky
        const fall = clamp(k / 0.45);
        pose.lift = 8 * (1 - fall * fall);
        const s = clamp((k - 0.45) / 0.55);
        const flat = fall < 1 ? -0.18 : Math.cos(s * TURN * 1.2) * Math.exp(-4.5 * s) * 0.42;
        pose.tall = 1 - flat;
        pose.wide = 1 + flat * 0.7;
        if (now && fall < 1) fx.spray('snowdust', { ...this.at, y: pose.lift + 1 }, { count: 1, reach: 0.4, size: 0.4, time: 0.5 });
        if (first(0.45)) { this.burst('snowdust', 24, 2.4, 0.6, 0.9, 0.25); this.burst('ice', 10, 1.8, 0.24, 0.8, 1); decals.stain('crack', this.pos, 3.8, { stay: 2, fade: 1.5, outside: true }); }
        break;
      }
      case 'whirl': { // spins out of a whirlwind
        const out = 1 - (1 - k) ** 3;
        pose.spin = (1 - out) * TURN * 3;
        pose.wide = Math.max(0.05, out);
        pose.tall = 0.5 + 0.5 * out;
        pose.lift = 0.9 * (1 - out);
        if (now && k < 0.8) this.swirl(1.7, 2);
        if (k < 0.7) this.pool ??= decals.lay('ring-wind', true)?.outside() ?? null;
        this.pool?.spot(this.pos, 1.6 + 2.4 * out, -this.clock * 7).light(1 - k);
        if (first(0.6)) { this.burst('petal', 12, 2, 0.28, 1.2, 0.8, 0.8); this.burst('maple', 10, 2, 0.28, 1.2, 0.8, 0.8); this.burst('charm', 8, 1.8, 0.26, 1.2, 0.9, 0.8); }
        break;
      }
      case 'puff': { // pops up like something out of an oven
        const up = spring(clamp((k - 0.12) / 0.88));
        pose.tall = Math.max(0.03, up);
        pose.wide = Math.max(0.03, 1 + (up - 1) * (up > 1 ? -0.6 : 1));
        pose.lift = Math.sin(clamp((k - 0.12) / 0.4) * Math.PI) * 0.8;
        if (first(0.12)) { this.burst('steam', 14, 1.6, 0.65, 0.9, 0.6); this.burst('party', 26, 2.1, 0.24, 1.3, 1.1, 0.8); this.burst('icing', 6, 1.6, 0.28, 0.9, 1.4); }
        break;
      }
      case 'fire': { // the flames run together, and there it stands
        const out = clamp((k - 0.25) / 0.6);
        for (let i = 0; i < 6; i++) if (k < 0.75) this.wisp((i / 6) * TURN + this.clock * (1.7 + k * 9), 0.9 * (1 - clamp(k / 0.3)) + 1.5 * clamp((k - 0.3) / 0.45), 0.6 + k, 0.6 * (1 - clamp((k - 0.45) / 0.3)));
        fx.halo({ ...this.at, y: 1 }, 5, 0x3f8cff, 0.8 * (1 - out * 0.8));
        pose.wide = Math.max(0.03, spring(out));
        pose.tall = 1 + 0.5 * (1 - out);
        pose.blue = 1 - out;
        if (first(0.27)) { this.burst('foxfire', 16, 1.6, 0.5, 0.8, 1.1, 0.6); fx.flash({ ...this.at, y: 1 }, 6, 0x3f8cff, 0.5, 1.4); }
        break;
      }
      case 'beam': { // sinks down slowly in the light
        const down = 1 - (1 - k) ** 2;
        pose.lift = 5.5 * (1 - down);
        pose.spin = (1 - down) * 4;
        this.hoops(1 - k, pose.lift);
        if (now) fx.drift('glint', this.near(0.9), { x: 0, y: 2.4, z: 0 }, 0.16, 0.7);
        if (first(0.9)) { this.burst('dust', 12, 1.8, 0.5, 0.7, 0.15); fx.ring(this.at, 2, 0xc8ffa0, 0.6); }
        break;
      }
    }
    return pose;
  }

  /** The boss walks on; what lies there fades by itself. */
  end() {
    this.pool?.leave(0.8, 1.2);
    this.pool = null;
  }
  /** Gone at once. */
  destroy() { this.stage.decals.remove(this.pool); this.pool = null; }
}

// ---- beaten ---------------------------------------------------------------

const BITS: Record<BossKind, Partial<Record<SprayKind, number>>> = {
  slime: { jelly: 16, bubble: 6 }, trash: { peel: 6, fish: 5, scrap: 4, leaf: 6 }, pumpkin: { yuzu: 12, leaf: 12 }, ufo: { scrap: 8, glint: 14 }, robot: { scrap: 16, spark: 10 },
  tokkuri: { water: 22, seaweed: 6 }, tanuki: { leaf: 20, gold: 8 }, yukionna: { flake: 18, petal: 8 }, kawataro: { water: 14, seaweed: 8, fish: 5 }, aquadragon: { water: 26, bubble: 10 },
  frostking: { ice: 16, jelly: 6 }, snowman: { snowdust: 12, flake: 12 }, yeti: { snowdust: 10, flake: 14 }, golem: { ice: 22, rock: 6 }, snowbot: { scrap: 12, flake: 12 },
  daruma: { charm: 18, party: 16 }, fuji: { rock: 12, blossom: 16 }, komainu: { rock: 14, charm: 8 }, shisa: { hibiscus: 18, rock: 6 }, bellmecha: { scrap: 14, charm: 8, glint: 8 },
  takoyaki: { seaweed: 18, crumb: 14, icing: 5 }, onigiri: { rice: 24, seaweed: 10 }, taiyaki: { crumb: 16, bean: 6, icing: 6 }, ramen: { noodle: 14, naruto: 9, broth: 20 }, cakeking: { icing: 12, donut: 7, party: 16 },
  oni: { flame: 14, rock: 8, bean: 10 }, tengu: { feather: 18, maple: 14 }, nekomata: { fish: 7, foxfire: 10, petal: 8 }, kyubi: { foxfire: 18, maple: 12 }, andon: { charm: 14, foxfire: 12 },
};
const SIZE: Partial<Record<SprayKind, number>> = {
  foxfire: 0.45, flame: 0.5, snowdust: 0.45, water: 0.24, broth: 0.24, bubble: 0.3, fish: 0.42, peel: 0.42, naruto: 0.4, noodle: 0.5, icing: 0.34, donut: 0.2, scrap: 0.3, rice: 0.15, bean: 0.16, crumb: 0.2, jelly: 0.24, yuzu: 0.24, glint: 0.3, charm: 0.34,
};

/** Each boss falls apart into what it is made of. */
export function fallApart(stage: Stage, kind: BossKind, at: { x: number; y: number; z: number }) {
  for (const [bit, count] of Object.entries(BITS[kind]) as [SprayKind, number][]) stage.fx.spray(bit, at, { count, reach: 2.4, size: (SIZE[bit] ?? 0.28) * 1.15, time: 1.7, up: 1 });
}
