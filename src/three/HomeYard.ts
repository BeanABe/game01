// Author: Vu Le Minh
// The living picture behind the first page: the family house seen from the street, about as high as a
// child's eyes. Bean and Be stand in front, their parents, Min and Mico are in the garden, and visitors stroll by.
import * as Phaser from 'phaser';
import { DirectionalLight, MathUtils, Mesh, PerspectiveCamera, PlaneGeometry, Scene, ShaderMaterial, ShadowMaterial, Texture, TextureLoader, Vector3 } from 'three';
import { decorModel, fenceModels } from '../config/models';
import type { KidId } from '../logic/types';
import { patiently } from '../patient';
import { drawCoarser, view } from '../view';
import { Actor, UP, type Move } from './Actor';
import { Canvas3D } from './Canvas3D';
import { Daylight } from './daylight';
import { Effects } from './Effects';
import { clock, EYE, SUN } from './material';
import { Batch, loadModels, type Spot } from './models';

export type Look = 'kids' | 'near' | 'garden';

/** Half the height of the sheet for every metre into the picture. */
const HALF = Math.tan(MathUtils.degToRad(17));
const EYES = 0.82;
/** Where the camera stands and what it looks at on each page. */
const VIEWS: Record<Look, [Vector3, Vector3]> = {
  kids: [new Vector3(0, EYES, 0), new Vector3(0, EYES, -10)],
  near: [new Vector3(0.2, 3.2, -6), new Vector3(0.1, 3.05, -17)],
  garden: [new Vector3(-2.4, 3.5, -5.2), new Vector3(1.6, 3.3, -17)],
};
const KID_Z = -3.75;
/** Three steps of the sheet make a metre where the kids stand. */
const sheetToYard = (x: number, z: number) => ((x - 640) / 360) * HALF * -z;
export const KID_X: Record<KidId, number> = { bean: 270, be: 1010 };

const HOUSE = { x: 0.25, z: -17.2, turn: -0.52 };
const FENCE_Z = -12.6;
const SIDE = 1.5; // one panel
/** The road to the door: `size` metres for one of its picture, which shows it from `from` to `to`, `wide` across. See TITLE in art3d/scripts/road.py. */
const ROAD = { size: 0.8, from: 2.5, to: 19, wide: 3.5, half: 1.1, end: 15.2 };
/** Middles of the curved rows of stones. */
const ROWS = [1, 3, 5, 7].map((k) => k * 2.2 + 1.1);
const ROW_SIZE = 0.71;
/** It winds a little on its way: where its middle is, `far` metres from the viewer. The shader of the ground does the same. */
const middleOf = (far: number) => 0.32 * Math.sin(far * 0.42) * MathUtils.smoothstep(far, 3, 8) - 0.25 * MathUtils.smoothstep(far, 9, 15);
/** Along the street in front of the fence. */
const PARADE = ['zombie', 'grandma', 'cat', 'boy', 'jelly', 'police-car', 'dog', 'worker', 'alien', 'shopper', 'thief', 'police', 'penguin', 'girl', 'donut', 'farmer', 'guard'];
/** They drive, so they are faster and nobody else walks through them. */
const CARS = ['police-car'];
const PARADE_Z = -10.9;
const SKY_GUESTS = ['balloon', 'balloon-blue', 'balloon-yellow'];

/** What has to be there before the page opens. */
export const FIRST_MODELS = ['house', 'bean-1-fine', 'be-1-fine'];

const SKY_VERTEX = /* glsl */ `
varying vec2 vAt;
void main() { vAt = position.xy; gl_Position = vec4(position.xy * 2.0, 0.9999, 1.0); }
`;
const SKY_FRAGMENT = /* glsl */ `
uniform vec2 uHalf; // half the picture, for one metre of depth
uniform float uTilt, uTime;
varying vec2 vAt;
void main() {
  vec2 at = vAt * 2.0 * uHalf;
  float up = at.y + uTilt;
  vec3 c = mix(vec3(0.99, 0.96, 0.85), vec3(0.66, 0.87, 0.98), smoothstep(-0.02, 0.17, up));
  c = mix(c, vec3(0.36, 0.69, 0.94), smoothstep(0.1, 0.46, up));
  vec2 d = at - vec2(0.41, 0.2 - uTilt);
  float far = length(d);
  c = mix(c, vec3(1.0, 0.97, 0.8), 0.75 * exp(-far * 9.0));
  float beam = 0.5 + 0.5 * sin(atan(d.y, d.x) * 14.0 + uTime * 0.12);
  c += vec3(1.0, 0.94, 0.7) * 0.1 * beam * exp(-far * 4.0) * smoothstep(0.03, 0.1, far);
  c = mix(c, vec3(1.0, 0.985, 0.9), smoothstep(0.036, 0.033, far));
  gl_FragColor = vec4(c, 1.0);
}
`;
const GROUND_VERTEX = /* glsl */ `
varying vec3 vAt;
void main() { vec4 at = modelMatrix * vec4(position, 1.0); vAt = at.xyz; gl_Position = projectionMatrix * viewMatrix * at; }
`;
/** Lawn with softer patches, the street and the road to the door; hills are painted the same way. */
const GROUND_FRAGMENT = /* glsl */ `
uniform float uHill, uShown;
uniform sampler2D uRoad; // the gravel from above
varying vec3 vAt;
float dice(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float cloud(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + vec2(1, 1)), f.x), f.y);
}
void main() {
  float far = -vAt.z;
  float soft = clamp(fwidth(vAt.x) + fwidth(vAt.z) * 0.6, 0.001, 0.6);
  vec3 c = vec3(0.64, 0.83, 0.42);
  if (uHill < 0.5) {
    float patches = cloud(vAt.xz * 0.55) * 0.65 + cloud(vAt.xz * 1.7) * 0.35;
    c = mix(vec3(0.56, 0.78, 0.36), vec3(0.72, 0.88, 0.47), smoothstep(0.25, 0.75, patches));
    float fine = cloud(vec2(vAt.x * 26.0, vAt.z * 9.0));
    c *= 1.0 + (fine - 0.5) * 0.16 * smoothstep(9.0, 3.0, far);
    // The street, and the road that winds a little on its way to the door.
    float middle = 0.32 * sin(far * 0.42) * smoothstep(3.0, 8.0, far) - 0.25 * smoothstep(9.0, 15.0, far);
    float off = abs(far - 10.9) - 0.72 - 0.22 * (cloud(vec2(vAt.x * 1.3, 2.0)) - 0.4) - 0.16 * (cloud(vAt.xz * vec2(6.0, 5.0)) - 0.5);
    vec3 gravel = mix(vec3(0.83, 0.76, 0.67), vec3(0.73, 0.66, 0.56), cloud(vAt.xz * vec2(2.4, 3.2)));
    gravel *= 1.0 + 0.28 * (cloud(vAt.xz * vec2(30.0, 16.0)) - 0.5);
    c = mix(c, vec3(0.56, 0.62, 0.36), smoothstep(0.16 + soft, 0.0, off) * 0.7);
    c = mix(c, gravel, smoothstep(0.03 + soft, -0.05 - soft, off));
    vec2 at = vec2((vAt.x - middle) / ${ROAD.size.toFixed(2)} / ${ROAD.wide.toFixed(2)} + 0.5, 1.0 - (far / ${ROAD.size.toFixed(2)} - ${ROAD.from.toFixed(2)}) / ${(ROAD.to - ROAD.from).toFixed(2)});
    vec4 road = texture2D(uRoad, at) * uShown; // its colours are already multiplied with how clear it is
    road *= step(abs(at.x - 0.5), 0.5) * step(abs(at.y - 0.5), 0.5) * smoothstep(${ROAD.end.toFixed(1)}, ${(ROAD.end - 0.3).toFixed(1)}, far);
    c = c * (1.0 - road.a) + road.rgb;
  } else c = mix(vec3(0.50, 0.75, 0.40), vec3(0.66, 0.85, 0.50), smoothstep(-0.5, 3.6, vAt.y + 0.6 * cloud(vAt.xz * 0.25)));
  c = mix(c, vec3(0.78, 0.91, 0.80), smoothstep(16.0, 90.0, far) * 0.75); // hazy far away
  gl_FragColor = vec4(c, 1.0);
}
`;

interface Walker { actor: Actor; way: 1 | -1; fly: boolean; speed: number; y: number; z: number; age: number }

export class HomeYard {
  private scene = new Scene();
  private camera = new PerspectiveCamera(34, 16 / 9, 0.1, 160);
  private canvas: Canvas3D;
  private fx: Effects;
  private sun = new DirectionalLight(0xffffff, 1);
  private sky: ShaderMaterial;
  private ground = { uRoad: { value: new Texture() }, uShown: { value: 0 } };
  private kids = {} as Record<KidId, { actor: Actor; outfit: string; act: string; left: number }>;
  private living: { actor: Actor; moves: Move[]; spin?: number }[] = [];
  private family: { actor: Actor; next: number; left: number }[] = [];
  private batches: Batch[] = [];
  private everyone = new Set<Actor>();
  private walkers: Walker[] = [];
  private nextWalker = 1.2;
  private nextBalloon = 0.5;
  private nextPetal = 0;
  private turnOf = 0; // whose turn it is in the parade
  private at = VIEWS.kids[0].clone();
  private to = VIEWS.kids[1].clone();
  private goal: Look = 'kids';
  private near: KidId | null = null;
  private pointer = { x: 640, y: 360 };
  private slow = 0;
  private gone = false;
  /** Only once everything has arrived may visitors walk by. */
  private full = false;

  constructor(private game: Phaser.Scene, depth: number, outfits: Record<KidId, string>) {
    EYE.set(0, 0.08, 1).normalize();
    new Daylight(); // a bright morning
    const { sun, scene } = this;
    const middle = new Vector3(0, 0, -11);
    sun.target.position.copy(middle);
    sun.castShadow = true;
    Object.assign(sun.shadow.camera, { left: -11, right: 11, top: 9, bottom: -7, near: 1, far: 50 });
    sun.shadow.mapSize.set(4096, 4096);
    sun.shadow.bias = -0.0006;
    sun.shadow.normalBias = 0.018;
    sun.shadow.radius = 2;
    scene.add(sun, sun.target);

    this.sky = new ShaderMaterial({ vertexShader: SKY_VERTEX, fragmentShader: SKY_FRAGMENT, depthTest: false, depthWrite: false, uniforms: { uHalf: { value: { x: 1, y: 1 } }, uTilt: { value: 0 }, uTime: clock } });
    const sky = new Mesh(new PlaneGeometry(1, 1), this.sky);
    sky.frustumCulled = false;
    sky.renderOrder = -10;
    const lawn = new Mesh(new PlaneGeometry(260, 124).rotateX(-Math.PI / 2), this.paint(false));
    lawn.position.z = -58;
    lawn.renderOrder = -8;
    const shade = new Mesh(new PlaneGeometry(30, 26).rotateX(-Math.PI / 2), new ShadowMaterial({ color: 0x23391a, opacity: 0.32, depthWrite: false }));
    shade.position.set(0, 0.004, -11);
    shade.receiveShadow = true;
    shade.renderOrder = -7;
    scene.add(sky, lawn, shade);
    this.hills();

    this.fx = new Effects(scene);
    this.canvas = new Canvas3D(game, depth, scene, this.camera, () => sun.position.copy(SUN).multiplyScalar(22).add(middle));
    this.fit();
    game.events.once(Phaser.Scenes.Events.SHUTDOWN, () => this.destroy());
    game.input.on('pointermove', (p: Phaser.Input.Pointer) => { this.pointer = { x: p.worldX, y: p.worldY }; });

    void this.house();
    for (const id of ['bean', 'be'] as const) this.dress(id, outfits[id]);
    void this.fill();
  }

  private paint(hill: boolean) {
    return new ShaderMaterial({ vertexShader: GROUND_VERTEX, fragmentShader: GROUND_FRAGMENT, uniforms: { uHill: { value: hill ? 1 : 0 }, ...this.ground }, depthWrite: hill });
  }

  /** Round hills at the edge of the world. */
  private hills() {
    const shape = new PlaneGeometry(1, 1, 90, 1);
    const { position } = shape.attributes;
    for (let i = 0; i < position.count; i++) {
      const x = position.getX(i);
      const top = position.getY(i) > 0;
      position.setXYZ(i, x * 170, top ? 2.9 + 1.7 * Math.sin(x * 9 + 0.6) + 1.1 * Math.sin(x * 21 + 2) : -0.5, 0);
    }
    const hill = new Mesh(shape, this.paint(true));
    hill.position.z = -78;
    hill.renderOrder = -9;
    const nearer = new Mesh(shape, hill.material);
    nearer.position.set(26, -1.6, -56);
    nearer.renderOrder = -9;
    for (const h of [hill, nearer]) { h.frustumCulled = false; this.scene.add(h); }
  }

  private async house() {
    try { await loadModels(['house']); } catch (e) { console.warn('The house did not arrive.', e); return; }
    if (!this.gone) this.stand('house', HOUSE.x, HOUSE.z, HOUSE.turn, { line: 0.022, lamps: true });
  }

  private stand(name: string, x: number, z: number, turn: number, options: ConstructorParameters<typeof Actor>[1] = {}) {
    const actor = new Actor(name, { lean: false, ...options });
    actor.at({ x, y: z });
    actor.figure.rotation.y = turn;
    this.scene.add(actor.group);
    this.everyone.add(actor);
    return actor;
  }
  private leave(actor: Actor) { this.everyone.delete(actor); actor.destroy(); }

  /** The gravel fades in, then the stones pop up on it like the rest of the garden. */
  private async road() {
    const picture = await patiently(() => new TextureLoader().loadAsync(`${import.meta.env.BASE_URL}assets/roads/title.webp`));
    if (this.gone) { picture.dispose(); return; }
    picture.anisotropy = 16;
    picture.premultiplyAlpha = true;
    this.ground.uRoad.value = picture;
    this.game.tweens.add({ targets: this.ground.uShown, value: 1, duration: 350 });
    const { size, half } = ROAD;
    const at = (u: number, v: number) => ({ x: middleOf(v * size) + u * size, z: -v * size });
    const rnd = new Phaser.Math.RandomDataGenerator(['road']);
    const slabs: Spot[][] = [[], [], []];
    const step = 1.02;
    for (let i = 3; i * step * size < ROAD.end - 0.2; i++) {
      slabs[i % 3].push({ ...at(0.17 * (i % 2 ? 1 : -1) * rnd.realInRange(0.6, 1.2), i * step), size: size * rnd.realInRange(1.05, 1.2), turn: (i % 2) * Math.PI + rnd.realInRange(-0.1, 0.1) });
    }
    // From so low down high stones would hide the gravel, so they are sunk into it.
    slabs.forEach((spots, i) => this.many(`path-slab-${i + 1}`, spots, { line: 0.007 }, 0.5));
    this.many('path-row', ROWS.flatMap((v) => [{ ...at(half, v), size }, { ...at(-half, v), size, turn: Math.PI }]), { line: 0.007 }, 0.72);
  }

  /** Whether this is the road, where no plants grow. They do behind its rows of stones, where the viewer can see that they are behind them. */
  private onRoad(x: number, z: number) {
    const u = Math.abs(x - middleOf(-z)) / ROAD.size;
    return u < ROAD.half + 0.12 && !(z > -8 && ROWS.some((v) => Math.hypot(u - ROAD.half, -z / ROAD.size - v) < ROW_SIZE - 0.22));
  }

  /** Everything that may come a little later. */
  private async fill() {
    const { panel, post, front } = fenceModels(0, false);
    const lantern = fenceModels(1, false).front;
    const plants = ['grass-small', 'grass-tuft', 'grass-large', 'daisy', 'flower-pink', 'flower-white', 'flower-yellow', 'buttercups'];
    const [tree, stone] = [decorModel('sakura', 'garden'), decorModel('lantern', 'garden')];
    try {
      await loadModels([panel, post, front, lantern, 'bush', 'mailbox', 'flower-box', 'path-slab-1', 'path-slab-2', 'path-slab-3', 'path-row', tree, stone, 'pond', 'kennel', 'rocket', 'shrine', 'tower', 'cannon', 'sprinkler', 'lamp', 'mom-1', 'dad-1', 'min', 'mico', ...plants]);
      if (this.gone) return;
      this.fence(panel, post, lantern);
      this.garden(tree, stone);
      this.lawn(plants);
      await this.road();
      await loadModels([...PARADE, ...SKY_GUESTS]);
      if (!this.gone) this.full = true;
    } catch (e) { console.warn('Some of the garden did not arrive.', e); }
  }

  private many(name: string, spots: Spot[], options: { line?: number; sway?: number } = {}, high = 1) {
    if (!spots.length) return;
    const batch = new Batch(name, spots, options);
    if (high !== 1) batch.stretch(high);
    this.scene.add(batch.root);
    this.batches.push(batch);
  }

  /** Two rows with an opening for the path. */
  private fence(panel: string, post: string, lantern: string) {
    const spots: Spot[] = [];
    const posts: Spot[] = [];
    for (const side of [-1, 1]) for (let i = 0; i < 9; i++) {
      spots.push({ x: side * (1.15 + SIDE * (i + 0.5)), z: FENCE_Z });
      posts.push({ x: side * (1.15 + SIDE * (i + 1)), z: FENCE_Z });
    }
    this.many(panel, spots, { line: 0.016 });
    this.many(post, posts, { line: 0.016 });
    this.many(lantern, [-1.15, 1.15].map((x) => ({ x, z: FENCE_Z, size: 1.1 })), { line: 0.016 });
  }

  private put(name: string, x: number, z: number, turn = 0, size = 1, options: { water?: boolean; lamps?: boolean } = {}) {
    const actor = this.stand(name, x, z, turn, { size, ...options });
    const move = ['sway', 'swim', 'spin', 'idle'].find((m) => actor.can(m));
    if (move) this.living.push({ actor, moves: [{ name: move }], spin: name === 'sprinkler' ? 1 : undefined });
    actor.figure.scale.setScalar(0.01);
    this.game.tweens.add({ targets: actor.figure.scale, x: 1, y: 1, z: 1, duration: 420, delay: Math.random() * 260, ease: 'Back.out' });
    return actor;
  }

  private garden(tree: string, stone: string) {
    this.put(tree, -5.1, -14.3, 0.4, 1.45);
    this.put(tree, 6.6, -18.6, 2.1, 1.5);
    this.put(tree, -10.4, -21, 1.2, 1.5);
    this.put(stone, 3.6, -14.2, 0.3, 1);
    this.put('shrine', 5.4, -14.8, -0.5, 1);
    this.put('pond', 1.9, -7.3, 0.2, 0.62, { water: true });
    this.put('kennel', -3.15, -6.6, 0.75, 0.8);
    this.put('tower', -2.55, -9.2, 0.45);
    this.put('cannon', 3.35, -7.9, -0.55, 0.95);
    this.put('lamp', -1.95, -8.6, 0, 0.92, { lamps: true });
    this.put('sprinkler', 2.75, -9.35, 0, 0.95);
    this.put('rocket', 4.9, -9.3, -0.3, 1.1);
    this.put('mailbox', 1.42, -11.95, -0.2, 1.1);
    for (const [name, x, z, turn] of [['mom-1', -1.02, -8.6, 0.12], ['dad-1', 1.18, -8.9, -0.14], ['min', -1.28, -7, 0.3], ['mico', 1.2, -6.2, -0.3]] as const) {
      const actor = this.stand(name, x, z, turn, { line: 0.015 });
      this.family.push({ actor, next: 1.5 + Math.random() * 3, left: 0 });
    }
    this.many('bush', [[-7.6, -13.4, 1.7], [-3.6, -13.5, 1.3], [2.5, -13.5, 1.15], [7.7, -13.4, 1.7], [-3.1, -4.6, 0.8], [3.1, -4.5, 0.8], [-9, -17, 2.2], [9.6, -17.5, 2.4]].map(([x, z, size]) => ({ x, z, size, turn: x * 3 })));
    this.many('flower-box', [-3.4, 3.4, 6.4, -6.4].map((x) => ({ x, z: FENCE_Z + 0.32 })));
  }

  /** Grass and flowers, thicker towards the viewer, never on the path. */
  private lawn(kinds: string[]) {
    const rnd = new Phaser.Math.RandomDataGenerator(['home']);
    const spots = new Map<string, Spot[]>(kinds.map((k) => [k, []]));
    for (let i = 0; i < 420; i++) {
      const z = -1.9 - 13 * rnd.frac() ** 1.5;
      const x = rnd.realInRange(-1, 1) * (0.8 - z * 0.72);
      if (this.onRoad(x, z) || Math.abs(z - PARADE_Z) < 1.05) continue;
      if (Math.hypot(x - 1.9, z + 7.3) < 1.1) continue; // the pond
      if (z > KID_Z - 0.35 && Math.abs(Math.abs(x) - sheetToYard(KID_X.be, KID_Z)) < (z > KID_Z ? 0.62 : 0.4)) continue; // the shoes of the kids
      const flower = i % 3 === 0;
      spots.get(flower ? kinds[3 + rnd.integerInRange(0, 4)] : kinds[i % 3])!.push({ x, z, turn: rnd.realInRange(-0.7, 0.7), size: rnd.realInRange(0.4, 0.68) * (z < -7 ? 1.2 : 1) });
    }
    for (const [kind, list] of spots) this.many(kind, list, { line: 0.007, sway: 0.09 });
  }

  /** Puts a kid into other clothes. */
  dress(id: KidId, outfit: string) {
    if (this.kids[id]?.outfit === outfit) return;
    const fine = `${outfit}-fine`; // so close, round eyes have to be round
    void loadModels([fine]).then(() => {
      if (this.gone) return;
      if (this.kids[id]) this.leave(this.kids[id].actor);
      const actor = this.stand(fine, sheetToYard(KID_X[id], KID_Z), KID_Z, id === 'bean' ? 0.26 : -0.26, { line: 0.0085 });
      this.kids[id] = { actor, outfit, act: 'wave', left: id === 'bean' ? 2.4 : 3.4 };
    }, (e) => console.warn('The clothes did not arrive.', e));
  }

  /** The pointer is over this kid. */
  greet(id: KidId | null) {
    this.near = id;
    const kid = id && this.kids[id];
    if (kid && kid.act === 'idle') { kid.act = 'wave'; kid.left = 2; }
  }
  cheer(id: KidId) { const kid = this.kids[id]; if (kid) { kid.act = 'cheer'; kid.left = 2.1; } }

  show(look: Look) { this.goal = look; }

  update(delta: number) {
    const dt = Math.min(0.1, delta / 1000);
    const k = 1 - Math.exp(-dt * 3.2);
    const [at, to] = VIEWS[this.goal];
    this.at.lerp(at, k);
    this.to.lerp(to, k);
    // It breathes a little, and follows the pointer by a hand's width.
    const t = clock.value;
    const sway = this.goal === 'kids' ? 0.035 : 0.12;
    this.camera.position.set(this.at.x + Math.sin(t * 0.33) * sway + (this.pointer.x - 640) * 0.00006, this.at.y + Math.sin(t * 0.47) * sway * 0.3, this.at.z);
    this.camera.lookAt(this.to);
    this.sky.uniforms.uTilt.value = (this.to.y - this.at.y) / (this.at.z - this.to.z);

    for (const id of ['bean', 'be'] as const) this.moveKid(id, dt);
    for (const p of this.family) {
      p.left -= dt;
      if ((p.next -= dt) < 0) { p.left = 2; p.next = 6 + Math.random() * 6; }
      p.actor.play([{ name: p.left > 0 ? 'wave' : 'idle', blend: 7 }], dt);
    }
    for (const { actor, moves, spin } of this.living) {
      actor.play(moves, dt);
      if (spin && Math.random() < dt * 22) this.fx.spray('water', { x: actor.group.position.x, y: 0.72, z: actor.group.position.z }, { count: 1, reach: 0.9, size: 0.09, time: 0.7, up: 0.8 });
    }
    if (this.full) this.parade(dt);
    this.air(dt);
    this.fx.update(dt);
    this.watchSpeed(delta);
  }

  private moveKid(id: KidId, dt: number) {
    const kid = this.kids[id];
    if (!kid) return;
    kid.left -= dt;
    if (kid.left < 0) {
      const rest = kid.act !== 'idle';
      kid.act = rest && this.near !== id ? 'idle' : 'wave';
      kid.left = kid.act === 'idle' ? 5 + Math.random() * 5 : 2;
    }
    kid.actor.play([{ name: kid.act, blend: 8 }], dt);
    // The eyes follow the pointer.
    const side = MathUtils.clamp((this.pointer.x - KID_X[id]) / 900, -0.5, 0.5) - kid.actor.figure.rotation.y * 0.6;
    kid.actor.bend('head').rotateOnAxis(UP, side);
  }

  /** Visitors cross the street behind the kids, balloons sail over the roof. */
  private parade(dt: number) {
    if ((this.nextWalker -= dt) < 0 && this.goal === 'kids') {
      const name = PARADE[this.turnOf++ % PARADE.length];
      this.nextWalker = 5.5;
      this.send(name, false);
    }
    if ((this.nextBalloon -= dt) < 0) { this.nextBalloon = 13; this.send(SKY_GUESTS[Math.floor(Math.random() * SKY_GUESTS.length)], true); }
    for (const w of this.walkers) {
      w.age += dt;
      const { position } = w.actor.group;
      position.x += w.way * w.speed * dt;
      if (w.fly) position.y = w.y + Math.sin(w.age * 0.9) * 0.22;
      w.actor.play([{ name: ['walk', 'drive'].find((m) => w.actor.can(m)) ?? 'idle' }], dt);
      if (Math.abs(position.x) > 12.5) { this.leave(w.actor); w.age = -1; }
    }
    this.walkers = this.walkers.filter((w) => w.age >= 0);
  }

  private send(name: string, fly: boolean) {
    const way = Math.random() < 0.5 ? 1 : -1;
    const [y, z] = fly ? [3.4 + Math.random() * 1.1, -14.4] : [0, PARADE_Z + (Math.random() - 0.5) * 0.7];
    const actor = this.stand(name, way * -(fly ? 9.5 : 8), z, way * (fly ? 0.5 : 1.25), { line: 0.015, size: fly ? 1.15 : 1 });
    actor.group.position.y = y;
    this.walkers.push({ actor, way, fly, speed: fly ? 0.42 : CARS.includes(name) ? 2.1 : 0.85, y, z, age: 0 });
  }

  /** Clouds in the sky and petals in the wind. */
  private air(dt: number) {
    const t = clock.value;
    for (const [i, x, y, z, size, speed] of [[0, -17, 11.5, -52, 5.2, 0.2], [1, 17, 13, -60, 6.6, 0.15], [2, 1, 15.5, -64, 5, 0.18], [3, 34, 9.4, -58, 4.4, 0.2], [4, -36, 14, -62, 6, 0.16]]) {
      const cx = ((x + t * speed + 46) % 92) - 46;
      for (const [dx, dy, r] of [[-0.78, -0.12, 0.66], [0, 0.12, 1], [0.8, -0.1, 0.72], [1.36, -0.24, 0.44], [-1.3, -0.24, 0.42]]) {
        this.fx.show('cloud', { x: cx + dx * size, y: y + dy * size, z: z + dx }, { size: [r * size * 1.25, r * size * 0.86, r * size * 0.8], turn: i * 1.7 + dx * 2, color: 0xffffff });
      }
    }
    if ((this.nextPetal -= dt) < 0) {
      this.nextPetal = 0.16;
      const z = -2.4 - Math.random() * 10;
      this.fx.drift('petal', { x: Math.random() * 1.6 * -z * HALF * 2 - 0.5, y: 0.9 - z * HALF * 1.05, z }, { x: -0.3 - Math.random() * 0.4, y: -0.1, z: 0 }, 0.05 + Math.random() * 0.045, 11);
    }
  }

  fit() {
    this.canvas.fit();
    const { camera } = this;
    const high = (HALF * view.h) / 720;
    camera.fov = MathUtils.radToDeg(2 * Math.atan(high));
    camera.aspect = view.w / view.h;
    camera.updateProjectionMatrix();
    Object.assign(this.sky.uniforms.uHalf.value, { x: high * camera.aspect, y: high });
  }

  /** On slow devices first the picture gets coarser, then the shadows. */
  private watchSpeed(delta: number) {
    this.slow = delta > 30 && delta < 200 ? this.slow + delta / 1000 : Math.max(0, this.slow - delta / 500);
    if (this.slow < 2.5) return;
    this.slow = 0;
    if (view.k > 1) { drawCoarser(this.game.game); return; }
    const { shadow } = this.sun;
    if (shadow.mapSize.x <= 1024) return;
    shadow.mapSize.multiplyScalar(0.5);
    shadow.map?.dispose();
    shadow.map = null;
  }

  private destroy() {
    this.gone = true;
    this.fx.destroy();
    for (const b of this.batches) b.destroy();
    for (const a of this.everyone) a.destroy();
    for (const o of this.scene.children) if (o instanceof Mesh) { o.geometry.dispose(); (o.material as ShaderMaterial).dispose(); }
    this.ground.uRoad.value.dispose();
    this.sun.shadow.dispose();
  }
}
