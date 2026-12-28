// Author: Vu Le Minh
// Water, smoke, fire, ice, stars and light as solid little things in the yard. They stand behind and in
// front of the figures, take the light of the hour, and share one mesh for each shape.
import {
  AddEquation, BackSide, Color, CustomBlending, DoubleSide, DynamicDrawUsage, FrontSide, InstancedBufferAttribute, InstancedMesh, MathUtils, Matrix4, NoBlending, NormalBlending, Object3D, OneFactor, Quaternion, ShaderMaterial, Vector3, ZeroFactor,
} from 'three';
import { YARD } from '../config/tuning';
import { COLORS, EYE, LIGHT, LIGHT_UNIFORMS, lights } from './material';
import { formOf, SHAPES, type ShapeId, type Style } from './shapes';

export interface Point { x: number; y: number; z: number }

const VERTEX = /* glsl */ `
attribute vec4 aColor;
attribute float aMark;
uniform float uLine;
varying float vMark; // 1 on the parts with the second colour
varying vec4 vColor;
varying vec3 vNormalW, vWorld;
varying vec2 vAt;
#ifdef GROUND
  varying float vHome; // 1 for a ring on the grass that began inside the fence
#endif
void main() {
  mat3 m = mat3(instanceMatrix);
  vec3 size = vec3(dot(m[0], m[0]), dot(m[1], m[1]), dot(m[2], m[2]));
  vNormalW = normalize(m * (normal / max(size, vec3(1e-6))));
  vec4 at = instanceMatrix * vec4(position, 1.0);
  #ifdef EDGE
    #ifdef FLAT
      at.xyz += normalize(m * position + 1e-5) * uLine;
    #else
      at.xyz += vNormalW * uLine;
    #endif
  #endif
  vColor = aColor;
  vMark = aMark;
  vWorld = at.xyz;
  vAt = position.xy * 2.0;
  gl_Position = projectionMatrix * viewMatrix * at;
  #ifdef GROUND
    vec3 mid = instanceMatrix[3].xyz;
    vHome = step(0.0, min(mid.x, mid.z)) * step(max(mid.x, mid.z), YARD) * step(mid.y, 0.4);
  #endif
}
`;
const HEAD = /* glsl */ `
#include <common>
${COLORS}
${LIGHT}
uniform float uGloss;
uniform vec3 uMark;
varying float vMark;
varying vec4 vColor;
varying vec3 vNormalW, vWorld;
varying vec2 vAt;
#ifdef GROUND
  varying float vHome;
#endif
`;
const FRAGMENT: Record<Style | 'edge', string> = {
  toon: `${HEAD}
void main() {
  vec3 n = normalize(vNormalW);
  vec3 c = toLinear(vMark > 0.5 ? uMark : vColor.rgb);
  float light = max(0.0, dot(n, uSun));
  gl_FragColor = vec4(toScreen(shaded(c, light) + shine(n, light) * uGloss + nearby(c, n, vWorld)), 1.0);
}`,
  edge: `${HEAD}
void main() { gl_FragColor = vec4(toScreen((toLinear(vColor.rgb) * 0.2 + vec3(0.027, 0.011, 0.012)) * uShadeLight), 1.0); }`,
  // Light needs no sun: white hot in the middle, the colour towards the rim, darker when it cools (alpha).
  glow: `${HEAD}
void main() {
  #ifdef GROUND
    vec2 inside = min(vWorld.xz, vec2(YARD) - vWorld.xz);
    if (vHome > 0.5 && min(inside.x, inside.y) < 0.15) discard; // it ends at the fence
  #endif
  float facing = abs(dot(normalize(vNormalW), uEye));
  float heat = facing * (0.45 + 0.55 * vColor.a);
  vec3 c = toLinear(vColor.rgb);
  vec3 look = c * mix(0.55, 1.0, smoothstep(0.0, 0.5, vColor.a));
  look = mix(look, mix(c, vec3(1.0, 0.86, 0.42) * max(max(c.r, c.g), c.b), 0.55) * 1.15, step(0.46, heat));
  look = mix(look, mix(c, vec3(1.0), 0.86), step(0.76, heat));
  gl_FragColor = vec4(toScreen(look), 1.0);
}`,
  // Magic fire: a dark rim, one clear colour, and a pale flame inside.
  cool: `${HEAD}
void main() {
  float facing = abs(dot(normalize(vNormalW), uEye));
  vec3 c = toLinear(vMark > 0.5 ? uMark : vColor.rgb);
  vec3 look = vMark > 0.5 ? c : c * mix(0.3, 1.0, step(0.62, facing));
  gl_FragColor = vec4(toScreen(look), 1.0);
}`,
  glass: `${HEAD}
void main() {
  vec3 n = normalize(gl_FrontFacing ? vNormalW : -vNormalW);
  float rim = 1.0 - abs(dot(n, uEye));
  vec3 c = toLinear(vColor.rgb);
  float light = max(0.0, dot(n, uSun));
  float spot = shine(n, light) * 1.8 + smoothstep(0.955, 0.985, dot(n, normalize(vec3(-uSun.x * 0.4, 0.55, uSun.z)))) * 0.3;
  vec3 look = mix(c, vec3(1.0), 0.25 + 0.45 * smoothstep(0.55, 0.95, rim)) * mix(uShadeLight, uSunLight, 0.4 + 0.6 * light) + spot + nearby(c, n, vWorld);
  gl_FragColor = vec4(toScreen(look), clamp(vColor.a * (0.16 + 0.75 * smoothstep(0.35, 0.95, rim)) + spot, 0.0, 1.0));
}`,
  halo: `${HEAD}
void main() {
  float d = max(0.0, 1.0 - length(vAt));
  gl_FragColor = vec4(vColor.rgb * vColor.a * (d * d * 0.75 + pow(d, 6.0) * 0.5), 0.0);
}`,
};

const BLENDING = {
  toon: { blending: NoBlending }, glow: { blending: NoBlending, side: DoubleSide }, cool: { blending: NoBlending, side: DoubleSide },
  glass: { blending: NormalBlending, transparent: true, depthWrite: false },
  halo: { blending: CustomBlending, blendEquation: AddEquation, blendSrc: OneFactor, blendDst: OneFactor, blendSrcAlpha: ZeroFactor, blendDstAlpha: OneFactor, transparent: true, depthWrite: false },
};
const FLAT = new Set<ShapeId>(['star', 'heart', 'shard', 'coin', 'peel', 'naruto', 'slip', 'gear']);

/** All copies of one shape. */
class Swarm {
  readonly meshes: InstancedMesh[] = [];
  private tone: InstancedBufferAttribute;
  private n = 0;

  constructor(id: ShapeId, private most: number, sky: Sky) {
    const { make, style, line = 0, gloss = 0, shadow, mark = 0xffffff } = { shadow: false, ...formOf(id) };
    const geometry = make();
    this.tone = new InstancedBufferAttribute(new Float32Array(most * 4), 4).setUsage(DynamicDrawUsage);
    geometry.setAttribute('aColor', this.tone);
    const uniforms = { ...sky.uniforms, uGloss: { value: gloss }, uLine: { value: line * sky.line }, uMark: { value: new Color().setHex(mark, '') } };
    const paints = [new ShaderMaterial({ vertexShader: VERTEX, fragmentShader: FRAGMENT[style], uniforms, side: FrontSide, ...BLENDING[style], defines: id === 'ring' && sky.fenced ? { GROUND: '', YARD: YARD.size.toFixed(2) } : {} })];
    if (line) paints.push(new ShaderMaterial({ vertexShader: VERTEX, fragmentShader: FRAGMENT.edge, uniforms, side: BackSide, blending: NoBlending, defines: { EDGE: '', ...(FLAT.has(id) && { FLAT: '' }) } }));
    for (const paint of paints) {
      const mesh = new InstancedMesh(geometry, paint, most);
      if (this.meshes[0]) mesh.instanceMatrix = this.meshes[0].instanceMatrix;
      else mesh.instanceMatrix.setUsage(DynamicDrawUsage);
      mesh.frustumCulled = false;
      mesh.renderOrder = style === 'halo' ? 3 : style === 'glass' ? 2 : 0;
      this.meshes.push(mesh);
    }
    this.meshes[0].castShadow = shadow;
    this.done();
  }

  put(at: Matrix4, r: number, g: number, b: number, a: number) {
    if (this.n >= this.most) return;
    this.meshes[0].setMatrixAt(this.n, at);
    this.tone.setXYZW(this.n++, r, g, b, a);
  }

  /** Everything for this picture is there. */
  done() {
    for (const m of this.meshes) { m.count = this.n; m.visible = this.n > 0; }
    if (this.n) { this.meshes[0].instanceMatrix.needsUpdate = true; this.tone.needsUpdate = true; }
    this.n = 0;
  }

  destroy() {
    this.meshes[0].geometry.dispose();
    for (const m of this.meshes) { (m.material as ShaderMaterial).dispose(); m.removeFromParent(); m.dispose(); }
  }
}

/** How a thing is shown for one picture. */
export interface Pose {
  size?: number | readonly [number, number, number];
  color?: number;
  alpha?: number; // glass and halos: how strong; glowing things: how hot
  turn?: number; // around the upright axis
  tip?: number; // forward
  roll?: number;
  along?: Point; // looks along this direction instead
}

type Way = 'fade' | 'swell' | 'pop'; // shrinks away; grows, then shrinks; grows and stays until it bursts
interface Bit {
  shape: ShapeId; at: Vector3; v: Vector3; fall: number; drag: number; size: number; way: Way; age: number; life: number;
  color: Color; spin: number; axis: Vector3; angle: number; along: boolean; floor: boolean; stretch: number;
}
export interface Spray {
  count: number;
  reach: number; // metres
  size: number;
  time: number;
  up?: number; // 0 = flat on the ground, 1 = mostly upwards
  aim?: Point; // everything flies this way, more or less
}

/** Everything that can fly around after a hit. */
type Recipe = Pick<Bit, 'shape'> & Partial<Pick<Bit, 'fall' | 'drag' | 'way' | 'along' | 'floor' | 'stretch'>> & { colors: number[]; spin?: number };
const WATER = [0x4fb8f2, 0x7fd0fa, 0x3fa4e4];
const RECIPES = {
  water: { shape: 'drop', colors: WATER, fall: 9, drag: 1, along: true, floor: true, stretch: 0.5 },
  juice: { shape: 'drop', colors: [0xe8443a, 0xf26a4c, 0xd8342f], fall: 9, drag: 1, along: true, floor: true, stretch: 0.4 },
  paint: { shape: 'drop', colors: [0xff6b6b, 0x5bb8ec, 0x7ed957, 0xf5c542, 0xb784e8], fall: 9, drag: 1, along: true, floor: true, stretch: 0.4 },
  cream: { shape: 'drop', colors: [0xfff3df, 0xffd9e4, 0xffe9c2], fall: 8, drag: 1.4, along: true, floor: true, stretch: 0.2 },
  smoke: { shape: 'cloud', colors: [0xffffff, 0xf3f0fa, 0xe9e4f2], fall: -0.5, drag: 4.5, way: 'swell', spin: 1 },
  soot: { shape: 'cloud', colors: [0xb4aebd, 0xcdc8d5, 0x9b95a8], fall: -0.9, drag: 4, way: 'swell', spin: 1.2 },
  dust: { shape: 'cloud', colors: [0xf2e8d2, 0xe6d9bd], fall: -0.3, drag: 5, way: 'swell', spin: 1 },
  snowdust: { shape: 'cloud', colors: [0xffffff, 0xe6f1fb], fall: -0.2, drag: 5, way: 'swell', spin: 1 },
  star: { shape: 'star', colors: [0xffd447, 0xffc02e], fall: 5, drag: 1.8, spin: 9 },
  heart: { shape: 'heart', colors: [0xf26d8f, 0xff8fae], fall: -1.2, drag: 2.5, spin: 2, way: 'swell' },
  petal: { shape: 'petal', colors: [0xffb7cf, 0xffd3e1, 0xff9fbe], fall: 1.6, drag: 2.6, spin: 5 },
  feather: { shape: 'feather', colors: [0xffffff, 0xf1f4f8], fall: 1.1, drag: 3, spin: 3 },
  ice: { shape: 'shard', colors: [0xbfe9ff, 0xe8f8ff, 0x8fd2f6], fall: 8, drag: 1.2, spin: 10 },
  flame: { shape: 'flame', colors: [0xff7a1f, 0xff5a1a, 0xff931f], fall: -4.5, drag: 3, way: 'swell' },
  glint: { shape: 'spark', colors: [0x56e6f5, 0x8ff3fb], drag: 3, spin: 8, fall: 0 },
  spark: { shape: 'spark', colors: [0xffd45a, 0xffb02e], drag: 2, fall: 5, along: true, stretch: 0.8 },
  bubble: { shape: 'bubble', colors: [0xa9e2ff, 0xd8c8ff, 0xbff3ec], drag: 2.6, fall: -1.2, way: 'pop' },
  // Around the mascots on the reward cards.
  flake: { shape: 'flake', colors: [0xffffff, 0xdff3ff, 0xbfe6ff], drag: 2, fall: 0.5, spin: 1.6 },
  steam: { shape: 'cloud', colors: [0xffffff, 0xfdf7ee], drag: 0.6, fall: -0.1, way: 'swell', spin: 0.8 },
  maple: { shape: 'maple', colors: [0xe4572e, 0xf28c28, 0xd9402a, 0xf2b134], drag: 2.2, fall: 0.7, spin: 2.4 },
  blossom: { shape: 'blossom', colors: [0xffffff, 0xfff4f7, 0xffd3e1], drag: 2, fall: 0.6, spin: 2 },
  hibiscus: { shape: 'blossom', colors: [0xf2545b, 0xffa62b, 0xff7f9c], drag: 2, fall: 0.6, spin: 2 },
  bean: { shape: 'ball', colors: [0x9ccc5a, 0x86b94a, 0xb5dd78], drag: 1.6, fall: 1.4, spin: 2 },
  yuzu: { shape: 'ball', colors: [0xffc72e, 0xffd75a, 0xf7b21c], drag: 1.4, fall: 1.2 },
  crumb: { shape: 'shard', colors: [0xf0a83c, 0xe08f2a, 0xffc766], drag: 1.6, fall: 1.9, spin: 6 },
  gold: { shape: 'shard', colors: [0xffd447, 0xffe58a, 0xf5b81f], drag: 2, fall: 0.7, spin: 5 },
  // What flies off a beaten boss, and trails behind the things they throw.
  broth: { shape: 'drop', colors: [0xf7a42e, 0xffbf4a, 0xe98a1e], fall: 9, drag: 1, along: true, floor: true, stretch: 0.4 },
  green: { shape: 'drop', colors: [0x74d63a, 0x97e85c, 0x58b82c], fall: 9, drag: 1, along: true, floor: true, stretch: 0.4 },
  naruto: { shape: 'naruto', colors: [0xfffaf2], fall: 7, drag: 1.4, spin: 7 },
  noodle: { shape: 'noodle', colors: [0xffe58a, 0xffd964], fall: 6, drag: 1.6, spin: 5 },
  seaweed: { shape: 'petal', colors: [0x2f6b3a, 0x3f8748, 0x25552f], fall: 1.5, drag: 2.2, spin: 5 },
  leaf: { shape: 'petal', colors: [0x6cc04a, 0x86d45c, 0x52a53a], fall: 1.6, drag: 2.2, spin: 5 },
  rice: { shape: 'ball', colors: [0xffffff, 0xfdf6e6], fall: 7, drag: 1.4 },
  jelly: { shape: 'ball', colors: [0x86d95a, 0xa5ea78, 0x6cc447], fall: 7, drag: 1.4 },
  clod: { shape: 'ball', colors: [0x8a5a34, 0xa26c40, 0x744826], fall: 8, drag: 1.2 },
  rock: { shape: 'shard', colors: [0x9aa3ae, 0x7f8894, 0xb8c0c9], fall: 9, drag: 1.2, spin: 7 },
  charm: { shape: 'slip', colors: [0xfff7df, 0xffd447, 0xfffdf4], fall: 1.4, drag: 2.2, spin: 4 },
  scrap: { shape: 'gear', colors: [0xaeb9c6, 0xffc23a, 0x8794a3], fall: 8, drag: 1.2, spin: 8 },
  fish: { shape: 'fish', colors: [0x7fb3d9, 0x9fd0e8], fall: 7, drag: 1.4, spin: 5 },
  peel: { shape: 'peel', colors: [0xffd93b], fall: 7, drag: 1.4, spin: 5 },
  icing: { shape: 'swirl', colors: [0xfff3df, 0xffd3e1], fall: 7, drag: 1.4, spin: 4 },
  donut: { shape: 'donut', colors: [0xff9fc4, 0xffd08a, 0xb98a5e], fall: 7, drag: 1.4, spin: 5 },
  foxfire: { shape: 'foxflame', colors: [0x2f7dff, 0x4a9dff, 0x3a5cff], drag: 1.6, fall: -0.5, way: 'swell' },
  party: { shape: 'petal', colors: [0xff6b6b, 0x5bb8ec, 0x7ed957, 0xf5c542, 0xb784e8], drag: 2, fall: 0.9, spin: 6 },
} satisfies Record<string, Recipe>;
export type SprayKind = keyof typeof RECIPES;

const FORWARD = new Vector3(0, 0, 1);
const [m, p, q, q2, s, v] = [new Matrix4(), new Vector3(), new Quaternion(), new Quaternion(), new Vector3(), new Vector3()];
const tint = new Color();
const rnd = (a: number, b: number) => a + Math.random() * (b - a);
/** Colours stay as they are on the screen; the shader does the rest. */
const plain = (hex: number, into = new Color()) => into.setHex(hex, '');

interface Growing { ring: 'ring' | 'slash' | 'beam'; along?: Point; at: Vector3; from: number; to: number; age: number; life: number; color: number; turn: number; sweep: number; tip: number }

/** The light things are painted with, and where the viewer is. The yard and the card table each have their own. */
export interface Sky { uniforms: typeof LIGHT_UNIFORMS; eye: Vector3; /** how thick the dark lines are */ line: number; /** rings on the ground stop at the fence */ fenced?: boolean }

export class Effects {
  private swarms = new Map<ShapeId, Swarm>();
  private bits: Bit[] = [];
  private grows: Growing[] = [];
  private flashes: { slot: number; color: Color; age: number; life: number }[] = [];
  private nextFlash = 0;
  private facing = new Quaternion();

  constructor(private root: Object3D, private sky: Sky = { uniforms: LIGHT_UNIFORMS, eye: EYE, line: 1, fenced: true }) {}

  private swarm(id: ShapeId) {
    let w = this.swarms.get(id);
    if (!w) {
      this.swarms.set(id, (w = new Swarm(id, SHAPES[id].most, this.sky)));
      this.root.add(...w.meshes);
    }
    return w;
  }

  /** Shows something for this one picture. Call it again for the next. */
  show(shape: ShapeId, at: Point, { size = 1, color = 0xffffff, alpha = 1, turn = 0, tip = 0, roll = 0, along }: Pose = {}) {
    if (along) q.setFromUnitVectors(FORWARD, v.set(along.x, along.y, along.z).normalize());
    else q.setFromAxisAngle(v.set(0, 1, 0), turn);
    if (tip) q.multiply(q2.setFromAxisAngle(v.set(1, 0, 0), tip));
    if (roll) q.multiply(q2.setFromAxisAngle(v.set(0, 0, 1), roll));
    if (typeof size === 'number') s.setScalar(size); else s.set(size[0], size[1], size[2]);
    plain(color, tint);
    this.swarm(shape).put(m.compose(p.set(at.x, at.y, at.z), q, s), tint.r, tint.g, tint.b, alpha);
  }

  /** A soft light around something bright. */
  halo(at: Point, size: number, color: number, strength = 1) {
    plain(color, tint);
    p.set(at.x, at.y, at.z).addScaledVector(this.sky.eye, 0.5); // a little nearer, so that the thing itself does not cut it
    this.swarm('halo').put(m.compose(p, this.facing, s.setScalar(size)), tint.r, tint.g, tint.b, strength);
  }

  /** Many bits that fly apart. */
  spray(kind: SprayKind, at: Point, { count, reach, size, time, up = 0.45, aim }: Spray) {
    const r: Recipe = RECIPES[kind];
    for (let i = 0; i < count; i++) {
      const a = (i / count) * Math.PI * 2 + rnd(0, 0.6);
      const climb = up * rnd(0.3, 1.5);
      const life = time * rnd(0.75, 1.25);
      const drag = r.drag ?? 2;
      const speed = (reach * rnd(0.55, 1) * drag) / (1 - Math.exp(-drag * life));
      const to = new Vector3(Math.cos(a), climb, Math.sin(a)).normalize();
      if (aim) to.multiplyScalar(0.4).add(v.set(aim.x, aim.y, aim.z).normalize()).normalize();
      this.bits.push({
        shape: r.shape, at: new Vector3(at.x, at.y, at.z).addScaledVector(to, size * 0.25), v: to.multiplyScalar(speed), fall: r.fall ?? 0, drag, size: size * rnd(0.65, 1.2), way: r.way ?? 'fade', age: 0, life,
        color: plain(r.colors[Math.floor(Math.random() * r.colors.length)]), spin: (r.spin ?? 0) * rnd(-1, 1), axis: new Vector3(rnd(-1, 1), rnd(0.2, 1), rnd(-1, 1)).normalize(), angle: rnd(0, 6), along: !!r.along, floor: !!r.floor, stretch: r.stretch ?? 0,
      });
    }
    if (this.bits.length > 600) this.bits.splice(0, this.bits.length - 600);
  }

  /** One bit that starts with this speed and sails on. */
  drift(kind: SprayKind, at: Point, speed: Point, size: number, time: number) {
    const r: Recipe = RECIPES[kind];
    this.bits.push({
      shape: r.shape, at: new Vector3(at.x, at.y, at.z), v: new Vector3(speed.x, speed.y, speed.z), fall: r.fall ?? 0, drag: r.drag ?? 2, size, way: r.way ?? 'fade', age: 0, life: time,
      color: plain(r.colors[Math.floor(Math.random() * r.colors.length)]), spin: (r.spin ?? 0) * rnd(-1, 1), axis: new Vector3(rnd(-0.6, 0.6), rnd(-0.6, 0.6), 1).normalize(), angle: rnd(0, 6), along: !!r.along, floor: !!r.floor, stretch: r.stretch ?? 0,
    });
  }

  /** A bright ring that spreads over the ground. */
  ring(at: Point, to: number, color: number, time = 0.45, from = 0.25) {
    this.grows.push({ ring: 'ring', at: new Vector3(at.x, at.y, at.z), from, to, age: 0, life: time, color, turn: 0, sweep: 0, tip: 0 });
  }

  /** The bright trail of a wide blow. */
  slash(at: Point, turn: number, reach: number, color: number, { time = 0.24, tip = 0, sweep = 2.2 } = {}) {
    this.grows.push({ ring: 'slash', at: new Vector3(at.x, at.y, at.z), from: reach * 0.8, to: reach, age: 0, life: time, color, turn, sweep, tip });
  }

  /** A beam of light from `at` in direction `along`, as long as that. */
  beam(at: Point, along: Point, wide: number, color: number, time = 0.3) {
    this.grows.push({ ring: 'beam', at: new Vector3(at.x, at.y, at.z), along, from: wide, to: wide, age: 0, life: time, color, turn: 0, sweep: 0, tip: 0 });
  }

  /** Lights up everything around for a moment. */
  flash(at: Point, reach: number, color: number, time = 0.3, strength = 1) {
    const slot = 2 + (this.nextFlash++ % 2);
    this.flashes = this.flashes.filter((f) => f.slot !== slot);
    lights.at.value[slot].set(at.x, at.y, at.z, reach);
    this.flashes.push({ slot, color: new Color(color).multiplyScalar(strength), age: 0, life: time });
  }

  /** One of the garden lamps. */
  lamp(slot: 0 | 1, at: Point, reach: number, color: number, strength: number) {
    lights.at.value[slot].set(at.x, at.y, at.z, reach);
    lights.color.value[slot].set(color).multiplyScalar(strength);
  }

  /** Moves everything on and hands the picture over. */
  update(dt: number) {
    this.facing.setFromUnitVectors(FORWARD, this.sky.eye);
    for (const f of this.flashes) {
      f.age += dt;
      lights.color.value[f.slot].copy(f.color).multiplyScalar(Math.max(0, 1 - f.age / f.life));
    }
    this.flashes = this.flashes.filter((f) => f.age < f.life);

    let kept = 0;
    for (const b of this.bits) {
      b.age += dt;
      if (b.age >= b.life) continue;
      b.v.multiplyScalar(Math.exp(-b.drag * dt));
      b.v.y -= b.fall * dt;
      b.at.addScaledVector(b.v, dt);
      if (b.at.y < 0.03) {
        if (b.floor) continue; // drops end on the grass
        b.at.y = 0.03;
        b.v.set(b.v.x * 0.6, Math.abs(b.v.y) * 0.45, b.v.z * 0.6);
      }
      this.bits[kept++] = b;
      this.drawBit(b);
    }
    this.bits.length = kept;

    for (const g of this.grows) {
      g.age += dt;
      const t = Math.min(1, g.age / g.life);
      const out = 1 - (1 - t) ** 3;
      const r = g.from + (g.to - g.from) * out;
      if (g.ring === 'ring') this.show('ring', g.at, { size: [r, 5 * (1 - t) ** 1.5 + 0.01, r], color: g.color, alpha: 1 - t });
      else if (g.ring === 'beam') {
        const w = g.from * (1 - t) ** 0.6 * (1 + Math.sin(g.age * 90) * 0.12);
        const long = Math.hypot(g.along!.x, g.along!.y, g.along!.z);
        this.show('beam', g.at, { along: g.along, size: [w, w, long], color: g.color });
        for (const k of [0, 0.25, 0.5, 0.75, 1]) this.halo({ x: g.at.x + g.along!.x * k, y: g.at.y + g.along!.y * k, z: g.at.z + g.along!.z * k }, long * 0.42 * (1 - t), g.color, 0.55);
      } else this.show('slash', g.at, { size: [r, r * (1 - t * 0.6), r], color: g.color, alpha: 1.6 - t, turn: g.turn + (out - 0.6) * g.sweep, tip: g.tip });
    }
    this.grows = this.grows.filter((g) => g.age < g.life);
    for (const w of this.swarms.values()) w.done();
  }

  private drawBit(b: Bit) {
    const t = b.age / b.life;
    const k = b.way === 'fade' ? 1 - t ** 2.5 : b.way === 'pop' ? Math.min(1, t * 5) : t < 0.2 ? 0.45 + 0.55 * Math.sin((t / 0.2) * (Math.PI / 2)) : 1 - ((t - 0.2) / 0.8) ** 2;
    const size = b.size * k;
    if (size < 0.004) return;
    s.setScalar(size);
    if (b.along) {
      q.setFromUnitVectors(FORWARD, v.copy(b.v).normalize());
      s.z *= 1 + b.stretch * Math.min(2, b.v.length() * 0.25);
    } else if (b.shape === 'flame') q.setFromAxisAngle(v.set(0, 1, 0), b.angle + b.age * 3);
    else if (b.shape === 'foxflame') q.copy(this.facing).multiply(q2.setFromAxisAngle(v.set(0, 0, 1), Math.sin(b.angle + b.age * 9) * 0.22)); // flickers, tip up
    else q.setFromAxisAngle(b.axis, b.angle + b.spin * b.age);
    this.swarm(b.shape).put(m.compose(b.at, q, s), b.color.r, b.color.g, b.color.b, b.shape === 'bubble' ? 0.9 : MathUtils.clamp(1.25 - t * 1.3, 0, 1));
  }

  destroy() {
    for (const w of this.swarms.values()) w.destroy();
    this.swarms.clear();
    this.bits = [];
  }
}
