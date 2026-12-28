// Author: Vu Le Minh
// Pictures that lie flat on the grass: the ring where something will land, the arrows of a charge, the
// furrow and the splats it leaves behind. They stay inside the fence, and figures stand on top of them.
import { ClampToEdgeWrapping, LinearMipmapLinearFilter, Mesh, NoColorSpace, PlaneGeometry, RepeatWrapping, ShaderMaterial, TextureLoader, Vector3, Vector4, type Object3D, type Texture } from 'three';
import { YARD } from '../config/tuning';
import type { Vec } from '../logic/types';
import { COLORS, day } from './material';

/** Pictures in public/assets/effects, made by art3d/scripts/effect_pictures.py. */
const LANES = { 'lane-arrows': 128 / 192, 'lane-track': 1024 / 256 } as const; // length of one repeat for a width of 1
const SPOTS = ['mark-danger', 'crack', 'splat-cream', 'splat-peel', 'splat-fish', 'splat-snowball', 'splat-icicle', 'splat-paint', 'splat-water', 'splat-flame', 'splat-soup', 'splat-tomato', 'puddle', 'ring-wind', 'ring-snow', 'ring-sound'] as const;
type LaneId = keyof typeof LANES;
export type SpotId = (typeof SPOTS)[number];

const textures = new Map<string, Texture>();

/** Fetches the pictures once. A missing one is left out; the game goes on without it. */
export async function loadDecals() {
  const loader = new TextureLoader();
  await Promise.all([...Object.keys(LANES), ...SPOTS].filter((n) => !textures.has(n)).map(async (name) => {
    try {
      const t = await loader.loadAsync(`assets/effects/${name}.webp`);
      t.colorSpace = NoColorSpace; // the shader works out the light itself
      t.wrapS = name in LANES ? RepeatWrapping : ClampToEdgeWrapping;
      t.minFilter = LinearMipmapLinearFilter;
      t.anisotropy = 4;
      textures.set(name, t);
    } catch { console.warn(`Effect picture not found: ${name}.`); }
  }));
}
export const hasSpot = (name: string): name is SpotId => textures.has(name);

/** How far from the middle line of the fence everything ends. */
const RIM = 0.17;
const VERTEX = /* glsl */ `
varying vec2 vUv, vAt;
void main() {
  vUv = uv;
  vec4 at = modelMatrix * vec4(position, 1.0);
  vAt = at.xz;
  gl_Position = projectionMatrix * viewMatrix * at;
}
`;
const FRAGMENT = /* glsl */ `
#include <common>
${COLORS}
uniform sampler2D uPicture;
uniform vec4 uKind; // 1 for: our own mark (blue), snow, glows in the dark, a mark that fills up
uniform vec3 uLane; // length and one repeat in widths, 0 when it is no lane; how far the pattern has moved
uniform float uAlpha, uFill;
uniform float uOut; // 1 for something that lies in front of the fence
uniform vec3 uSunLight;
varying vec2 vUv, vAt;
void main() {
  vec2 inside = min(vAt, vec2(${YARD.size.toFixed(2)}) - vAt) - ${RIM.toFixed(2)};
  float rim = min(inside.x, inside.y); // nothing crosses the fence
  float keep = uOut > 0.5 ? smoothstep(0.0, 0.07, -rim - 0.3) : smoothstep(0.0, 0.07, rim);
  if (keep <= 0.0) discard;
  vec2 uv = vUv;
  float strength = 1.0;
  if (uLane.x > 0.0) {
    float s = vUv.x * uLane.x;
    uv.x = (s - uLane.x) / uLane.y - uLane.z;
    float side = vUv.y * 2.0 - 1.0;
    float cap = 0.5 * (1.0 - sqrt(max(0.0, 1.0 - side * side)));
    strength = smoothstep(0.0, 0.1, s - cap) * smoothstep(0.0, 0.1, uLane.x - s - cap); // round ends
    if (uKind.z > 0.5) strength *= smoothstep(0.1, 0.9, s) * mix(0.62, 1.0, smoothstep(0.0, 0.5, uFill * (uLane.x + 0.5) - s));
  }
  // The pattern jumps back at every repeat; the plain coordinate tells how big a pixel is.
  vec4 c = textureGrad(uPicture, uv, dFdx(vUv) * vec2(uLane.x > 0.0 ? uLane.x / uLane.y : 1.0, 1.0), dFdy(vUv) * vec2(uLane.x > 0.0 ? uLane.x / uLane.y : 1.0, 1.0));
  if (uKind.w > 0.5) { // the ring, and the warm light in it that grows until the bang
    float d = length(vUv - 0.5) * 2.0;
    float light = 0.24 * step(d, 0.86) + 0.36 * smoothstep(0.03, 0.0, d - uFill * 0.84);
    vec3 warm = mix(vec3(1.0, 0.3, 0.16), vec3(1.0, 0.62, 0.2), smoothstep(uFill * 0.5, uFill * 0.84, d));
    c = vec4(mix(warm, c.rgb, c.a), c.a + light * (1.0 - c.a));
  }
  if (uKind.x > 0.5) c.rgb = c.bgr + vec3(0.08, 0.34, 0.0) * c.r; // red turns into the blue of water
  if (uKind.y > 0.5) c.rgb = mix(vec3(0.3, 0.45, 0.68), vec3(0.93, 0.97, 1.0), smoothstep(0.1, 0.78, dot(c.rgb, vec3(0.3, 0.59, 0.11))));
  float alpha = c.a * strength * keep * uAlpha;
  if (alpha < 0.004) discard;
  gl_FragColor = vec4(toScreen(toLinear(c.rgb) * mix(uSunLight, vec3(1.0), uKind.z)), alpha);
}
`;

const PLANE = new PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
const MOST = 26; // splats and furrows at the same time; the oldest go first
const LOW = 0.012; // metres above the ground

/** One picture on the grass. */
export class Decal {
  readonly mesh: Mesh<PlaneGeometry, ShaderMaterial>;
  size = 1;
  age = 0;
  /** How strong it is at its best. */
  full = 1;
  /** Our own small marks give way first when there are too many. */
  small = false;
  /** Seconds it stays and seconds it takes to fade; null while somebody still holds it. */
  leaving: { stay: number; fade: number } | null = null;
  private pop = false;
  private grows: { to: number; time: number } | null = null;

  constructor(name: SpotId | LaneId, private lane: number, kind: Vector4) {
    this.mesh = new Mesh(PLANE, new ShaderMaterial({
      vertexShader: VERTEX, fragmentShader: FRAGMENT, transparent: true, depthWrite: false,
      uniforms: { uPicture: { value: textures.get(name) }, uKind: { value: kind }, uLane: { value: new Vector3() }, uAlpha: { value: 1 }, uFill: { value: 0 }, uOut: { value: 0 }, uSunLight: day.sun },
    }));
    this.mesh.renderOrder = -1; // shadows fall on it
  }

  private get u() { return this.mesh.material.uniforms; }

  /** Lies around `pos`. */
  spot(pos: Vec, size: number, turn = 0) {
    this.size = size;
    this.mesh.position.set(pos.x, LOW, pos.y);
    this.mesh.rotation.y = turn;
    this.mesh.scale.set(size, 1, size);
    return this;
  }

  /** Reaches from one point to another. */
  stretch(from: Vec, to: Vec, wide: number, moved = 0) {
    const long = Math.hypot(to.x - from.x, to.y - from.y);
    this.mesh.visible = long > 0.05;
    this.mesh.position.set((from.x + to.x) / 2, LOW, (from.y + to.y) / 2);
    this.mesh.rotation.y = -Math.atan2(to.y - from.y, to.x - from.x);
    this.mesh.scale.set(long, 1, wide);
    (this.u.uLane.value as Vector3).set(long / wide, this.lane, moved);
    return this;
  }

  light(alpha: number, fill = 0) { this.u.uAlpha.value = alpha; this.u.uFill.value = fill; return this; }

  /** Lies on the other side of the fence. */
  outside() { this.u.uOut.value = 1; return this; }

  /** Gets wider and fainter, then it is gone. */
  spread(to: number, time: number) { this.grows = { to, time }; return this; }

  /** Falls onto the grass with a little bounce. */
  splash() { this.pop = true; this.mesh.scale.setScalar(0.01); return this; }

  /** Stays a moment by itself, then fades away. */
  leave(stay: number, fade: number) { this.leaving = { stay, fade }; this.age = 0; return this; }

  /** False when it has gone. */
  update(dt: number) {
    this.age += dt;
    if (this.pop) {
      const t = Math.min(1, this.age / 0.2);
      const k = 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2; // a little too big, then right
      this.mesh.scale.set(this.size * k, 1, this.size * k);
      if (t === 1) this.pop = false;
    }
    if (this.grows) {
      const t = Math.min(1, this.age / this.grows.time);
      const wide = this.size + (this.grows.to - this.size) * (1 - (1 - t) ** 2.2);
      this.mesh.scale.set(wide, 1, wide);
      this.u.uAlpha.value = this.full * Math.min(1, (1 - t) * 2);
      return t < 1;
    }
    if (!this.leaving) return true;
    const { stay, fade } = this.leaving;
    this.u.uAlpha.value = this.full * Math.max(0, 1 - Math.max(0, this.age - stay) / fade);
    return this.age < stay + fade;
  }

  destroy() { this.mesh.removeFromParent(); this.mesh.material.dispose(); }
}

export class Decals {
  private all: Decal[] = [];
  /** White furrows and cracks on a snowy day. */
  snow = false;

  constructor(private root: Object3D) {}

  private add(name: SpotId | LaneId, lane: number, [ours, snow, glows, fills]: boolean[]) {
    if (!textures.has(name)) return null;
    const d = new Decal(name, lane, new Vector4(+ours, +snow, +glows, +fills));
    this.all.push(d);
    this.root.add(d.mesh);
    const old = this.all.filter((o) => o.leaving);
    if (old.length > MOST) this.remove(old.find((o) => o.small) ?? old[0]);
    return d;
  }

  /** A ring that fills up: red is dangerous, blue is ours. */
  ring(ours: boolean) { return this.add('mark-danger', 0, [ours, false, true, true]); }
  arrows() { return this.add('lane-arrows', LANES['lane-arrows'], [false, false, true, false]); }
  furrow() { return this.add('lane-track', LANES['lane-track'], [false, this.snow, false, false]); }

  /** A picture that somebody else moves around. */
  lay(name: SpotId, glows = false) { return this.add(name, 0, [false, false, glows, false]); }

  /** A ring that runs over the grass around whoever blows. */
  wave(name: SpotId, pos: Vec, to: number, time: number) { this.lay(name, true)?.spot(pos, 0.8, Math.random() * 6).spread(to, time); }

  /** What a bang leaves behind. `small`: from the kids' own weapons, fainter, and the first to go. */
  stain(name: SpotId, pos: Vec, size: number, { stay = 1.6, fade = 1.2, strength = 1, small = false, outside = false } = {}) {
    const turn = name === 'splat-fish' ? Math.PI / 4 + (Math.random() - 0.5) * 0.8 : Math.random() * Math.PI * 2; // the fish does not lie upside down
    const d = this.add(name, 0, [false, this.snow && name === 'crack', name === 'splat-flame', false]);
    if (!d) return;
    Object.assign(d, { small, full: strength });
    if (outside) d.outside();
    d.spot(pos, size, turn).splash().leave(stay, fade);
  }

  remove(d: Decal | null) {
    if (!d) return;
    this.all = this.all.filter((o) => o !== d);
    d.destroy();
  }

  update(dt: number) { for (const d of [...this.all]) if (!d.update(dt)) this.remove(d); }

  destroy() { for (const d of this.all) d.destroy(); this.all = []; }
}
