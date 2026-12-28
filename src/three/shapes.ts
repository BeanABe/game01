// Author: Vu Le Minh
// The small shapes that smoke, water, fire, ice and stars are made of. About one metre across.
import {
  BoxGeometry, BufferAttribute, BufferGeometry, ConeGeometry, CylinderGeometry, ExtrudeGeometry, IcosahedronGeometry, LatheGeometry, OctahedronGeometry, PlaneGeometry, Shape, SphereGeometry, TorusGeometry, Vector2, Vector3,
} from 'three';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

export type Style = 'toon' | 'glow' | 'cool' | 'glass' | 'halo';
interface Form { make(): BufferGeometry; style: Style; most: number; line?: number; gloss?: number; shadow?: boolean }

/** Joins parts; only corners and normals are kept. */
function join(parts: BufferGeometry[]) {
  return mergeGeometries(parts.map((p) => {
    const g = p.index ? p.toNonIndexed() : p;
    for (const name of Object.keys(g.attributes)) if (name !== 'position' && name !== 'normal') g.deleteAttribute(name);
    return g;
  }));
}
/** Smooth all over, whatever it was made from. */
function smooth(g: BufferGeometry) {
  for (const name of Object.keys(g.attributes)) if (name !== 'position') g.deleteAttribute(name);
  const whole = mergeVertices(g, 1e-4);
  whole.computeVertexNormals();
  return whole;
}
const flat = (g: BufferGeometry) => { const f = g.index ? g.toNonIndexed() : g; f.computeVertexNormals(); return f; };
/** Moves every corner. */
function bend(g: BufferGeometry, how: (p: Vector3) => void) {
  const at = g.attributes.position;
  const p = new Vector3();
  for (let i = 0; i < at.count; i++) { how(p.fromBufferAttribute(at, i)); at.setXYZ(i, p.x, p.y, p.z); }
  return g;
}

function cloud() {
  const lobes = [[0, 0, 0, 0.36], [0.24, 0.07, 0.1, 0.25], [-0.23, 0.1, 0.08, 0.26], [0.05, 0.25, -0.05, 0.25], [-0.04, -0.12, 0.25, 0.24], [0.08, 0.02, -0.26, 0.25], [-0.12, -0.2, -0.1, 0.22]];
  return join(lobes.map(([x, y, z, r]) => smooth(new IcosahedronGeometry(r, 2)).translate(x, y, z)));
}
/** Round in front, pointed behind; flies along +Z. */
function drop() {
  const side = Array.from({ length: 13 }, (_, i) => { const a = (i / 12) * Math.PI; return new Vector2(0.36 * Math.sin(a) * Math.sin(a / 2) ** 1.3, -0.5 * Math.cos(a)); });
  return smooth(new LatheGeometry(side, 12).rotateX(Math.PI / 2));
}
/** A flame stands on its base and leans at the top. */
function flame() {
  const side = [[0, -0.3], [0.2, -0.24], [0.31, -0.08], [0.29, 0.1], [0.18, 0.32], [0.08, 0.52], [0, 0.7]].map(([x, y]) => new Vector2(x, y));
  return smooth(bend(new LatheGeometry(side, 10), (p) => { p.x += Math.max(0, p.y) ** 2 * 0.28; }));
}
/** The blue fire of a fox: one tall tongue with a small one on each side. */
function foxflame() {
  const tongue = (x: number, y: number, size: number, lean: number) => flame().rotateZ(lean).scale(size, size, size).translate(x, y, 0);
  return join([tongue(0, 0, 1, 0), tongue(-0.25, -0.06, 0.52, 0.42), tongue(0.27, -0.04, 0.46, -0.3)]);
}
function extruded(shape: Shape, depth: number, bevel: number) {
  return new ExtrudeGeometry(shape, { depth, bevelEnabled: true, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 2, curveSegments: 8 }).translate(0, 0, -depth / 2);
}
function star() {
  const s = new Shape();
  for (let i = 0; i < 10; i++) { const [a, r] = [(i * Math.PI) / 5, i % 2 ? 0.2 : 0.42]; s[i ? 'lineTo' : 'moveTo'](Math.sin(a) * r, Math.cos(a) * r); }
  return extruded(s, 0.1, 0.06);
}
function heart() {
  const s = new Shape().moveTo(0, -0.42).bezierCurveTo(-0.2, -0.24, -0.46, -0.06, -0.42, 0.18).bezierCurveTo(-0.38, 0.42, -0.08, 0.42, 0, 0.18).bezierCurveTo(0.08, 0.42, 0.38, 0.42, 0.42, 0.18).bezierCurveTo(0.46, -0.06, 0.2, -0.24, 0, -0.42);
  return extruded(s, 0.1, 0.07);
}
/** A flower with five petals. */
function blossom() {
  const s = new Shape();
  for (let i = 0; i <= 60; i++) { const a = (i / 60) * Math.PI * 2; const r = 0.2 + 0.24 * Math.abs(Math.cos(a * 2.5)) ** 0.6; s[i ? 'lineTo' : 'moveTo'](Math.sin(a) * r, Math.cos(a) * r); }
  return join([extruded(s, 0.05, 0.035), smooth(new SphereGeometry(0.12, 10, 8)).scale(1, 1, 0.8).translate(0, 0, 0.05), smooth(new SphereGeometry(0.12, 10, 8)).scale(1, 1, 0.8).translate(0, 0, -0.05)]);
}
/** A snowflake with six arms. */
function flake() {
  const arm = (long: number, x: number, y: number, turn: number) => new BoxGeometry(0.075, long, 0.07).translate(0, long / 2, 0).rotateZ(turn).translate(x, y, 0);
  const one = join([arm(0.48, 0, 0, 0), arm(0.16, 0, 0.26, 0.9), arm(0.16, 0, 0.26, -0.9)]);
  return flat(join([0, 1, 2, 3, 4, 5].map((i) => one.clone().rotateZ((i * Math.PI) / 3))));
}
/** A maple leaf with its stem. */
function maple() {
  const half = [[0, 0.5], [0.09, 0.3], [0.17, 0.33], [0.15, 0.14], [0.3, 0.27], [0.33, 0.17], [0.47, 0.17], [0.38, 0.03], [0.43, -0.03], [0.16, -0.2], [0.18, -0.29], [0.02, -0.25], [0.02, -0.48]];
  const s = new Shape();
  [...half, ...half.map(([x, y]) => [-x, y]).reverse()].forEach(([x, y], i) => s[i ? 'lineTo' : 'moveTo'](x, y));
  return extruded(s, 0.04, 0.02);
}
const leaf = (long: number, wide: number, curl: number) => bend(smooth(new SphereGeometry(0.5, 12, 8)), (p) => { p.x *= wide * (1 - 0.5 * p.z); p.z *= long; p.y = p.y * 0.12 + curl * p.z * p.z; });
function crystals() {
  const one = (r: number, high: number, x: number, z: number, lean: number) => {
    const g = join([new CylinderGeometry(r * 0.92, r, high, 6, 1), new ConeGeometry(r * 0.92, r * 0.9, 6, 1).translate(0, high / 2 + r * 0.45, 0)]).translate(0, high / 2, 0);
    return g.rotateZ(lean).translate(x, 0, z);
  };
  return flat(join([one(0.42, 0.74, 0, 0, 0), one(0.24, 0.5, 0.36, 0.16, -0.22), one(0.22, 0.42, -0.36, 0.14, 0.26), one(0.2, 0.34, 0.06, 0.4, 0.05), one(0.2, 0.5, -0.12, -0.36, 0.1)]));
}
function coin() {
  const disc = new CylinderGeometry(0.5, 0.5, 0.12, 24).rotateX(Math.PI / 2);
  const mark = star().scale(0.55, 0.55, 0.9);
  return join([disc, new TorusGeometry(0.44, 0.06, 6, 24).translate(0, 0, 0.05), new TorusGeometry(0.44, 0.06, 6, 24).translate(0, 0, -0.05), mark]);
}
const fish = () => join([
  bend(smooth(new SphereGeometry(0.5, 14, 10)), (p) => { p.x *= 0.36; p.y *= 0.55 * (1 - p.z * 0.4); }),
  smooth(new ConeGeometry(0.26, 0.34, 8)).scale(0.3, 1, 1).rotateX(Math.PI / 2).translate(0, 0, -0.58), new BoxGeometry(0.04, 0.2, 0.2).translate(0, 0.27, 0),
]);
const peel = () => join([0, 1, 2, 3].map((i) => leaf(0.62, 0.36, -0.5).translate(0, 0.16, 0.3).rotateY((i * Math.PI) / 2)).concat(smooth(new CylinderGeometry(0.05, 0.08, 0.2, 8)).translate(0, 0.24, 0)));
/** A blade of light on the ground plane: thick in the middle, sharp at both ends. It sweeps around the middle, facing +Z. */
function crescent() {
  const [n, wide] = [28, 0.3];
  const at: number[] = [];
  const index: number[] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const a = (t - 0.5) * 2.5;
    const half = wide * Math.sin(t * Math.PI) ** 0.8;
    for (const [r, y] of [[1, 0], [1 - half * 0.45, 0.08 * Math.sin(t * Math.PI)], [1 - half, 0]]) at.push(Math.sin(a) * r, y, Math.cos(a) * r);
    if (i < n) for (const k of [0, 1]) { const b = i * 3 + k; index.push(b, b + 3, b + 1, b + 1, b + 3, b + 4); }
  }
  const g = new BufferGeometry().setAttribute('position', new BufferAttribute(new Float32Array(at), 3));
  g.setIndex(index);
  g.computeVertexNormals();
  return g;
}

export const SHAPES = {
  cloud: { make: cloud, style: 'toon', most: 160, line: 0.02, shadow: true },
  ball: { make: () => smooth(new IcosahedronGeometry(0.5, 3)), style: 'toon', most: 60, line: 0.014, gloss: 1, shadow: true },
  drop: { make: drop, style: 'toon', most: 260, line: 0.012, gloss: 1 },
  star: { make: star, style: 'toon', most: 120, line: 0.014, gloss: 0.6 },
  heart: { make: heart, style: 'toon', most: 40, line: 0.014, gloss: 0.8 },
  petal: { make: () => leaf(0.9, 0.62, 0.35), style: 'toon', most: 80, line: 0.008 },
  blossom: { make: blossom, style: 'toon', most: 60, line: 0.008 },
  flake: { make: flake, style: 'toon', most: 60, line: 0.006 },
  maple: { make: maple, style: 'toon', most: 60, line: 0.008 },
  feather: { make: () => leaf(1.3, 0.34, 0.22), style: 'toon', most: 60, line: 0.01 },
  shard: { make: () => flat(new OctahedronGeometry(0.5).scale(0.5, 1, 0.5)), style: 'toon', most: 140, line: 0.01, gloss: 1 },
  coin: { make: coin, style: 'toon', most: 90, line: 0.018, gloss: 0.7, shadow: true },
  fish: { make: fish, style: 'toon', most: 12, line: 0.016, gloss: 0.7, shadow: true },
  peel: { make: peel, style: 'toon', most: 12, line: 0.016, shadow: true },
  flame: { make: flame, style: 'glow', most: 200 },
  foxflame: { make: foxflame, style: 'cool', most: 60 },
  spark: { make: () => flat(new OctahedronGeometry(0.5).scale(0.3, 1, 0.3)), style: 'glow', most: 120 },
  slash: { make: crescent, style: 'glow', most: 8 },
  beam: { make: () => new CylinderGeometry(0.5, 0.5, 1, 18, 1, false).rotateX(Math.PI / 2).translate(0, 0, 0.5), style: 'glow', most: 8 },
  ring: { make: () => new TorusGeometry(1, 0.045, 8, 40).rotateX(Math.PI / 2), style: 'glow', most: 16 },
  hoop: { make: () => new TorusGeometry(0.8, 0.2, 12, 32).rotateX(Math.PI / 2), style: 'glow', most: 12 },
  bubble: { make: () => new SphereGeometry(0.5, 26, 18), style: 'glass', most: 90, gloss: 1 },
  ice: { make: crystals, style: 'glass', most: 20, gloss: 1 },
  halo: { make: () => new PlaneGeometry(1, 1), style: 'halo', most: 90 },
} satisfies Record<string, Form>;
export type ShapeId = keyof typeof SHAPES;
export const formOf = (id: ShapeId): Form => SHAPES[id];
