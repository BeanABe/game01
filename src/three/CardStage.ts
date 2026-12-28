// Author: Vu Le Minh
// One reward card in 3D that can be turned with a finger. The mascot is a piece of its own in front of the
// card: it dances, jumps out towards the viewer, and has snow, steam or petals around it.
import * as Phaser from 'phaser';
import { Color, DoubleSide, FrontSide, Matrix4, Mesh, NoColorSpace, PerspectiveCamera, Scene, ShaderMaterial, Vector2, Vector3, Vector4, WebGLRenderer, type BufferAttribute, type MeshStandardMaterial } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import type { Rarity } from '../config/tuning';
import { cardKey, type Card } from '../logic/cards';
import { view } from '../view';
import { patiently } from '../patient';
import { Effects, type Sky } from './Effects';
import { companyOf, danceOf, STILL } from './mascots';

const PICTURE = 'card-3d';
/** On the 1280 x 720 sheet. A card is one metre tall. */
const [WIDE, HIGH] = [1040, 720];
const CARD = 450;
const AWAY = 4.2;
const FLOAT = 3; // the card hangs this high, so that nothing around it ever meets the ground
const KIND: Record<Rarity, number> = { common: 0, rare: 1, legendary: 2 };

const VERTEX = /* glsl */ `
attribute vec4 color;
uniform mat4 uOwn;
varying vec2 vUv;
varying vec3 vNormalW, vWorld, vAt;
varying vec4 vShade;
#ifdef MASCOT
  attribute vec2 uv1, uv2; // see art3d/scripts/cards.py
  uniform float uTime, uRoll, uBend, uBow, uBelly;
  uniform vec2 uSize;
  uniform vec3 uMove;
  vec2 turned(vec2 v, float a) { float s = sin(a), c = cos(a); return vec2(c * v.x - s * v.y, s * v.x + c * v.y); }
  vec3 dance(vec3 at) {
    vec2 pivot = vec2(uv1.x - 0.5, 1.0 - uv1.y);
    vec2 d = at.xy - pivot;
    if (uv2.x < 0.5) { // floats around the mascot
      float own = (1.0 - uv2.y) * 6.2831;
      d = turned(d, 0.28 * sin(uTime * 1.3 + own));
      return vec3(pivot + d + vec2(0.014 * sin(uTime * 0.9 + own), 0.02 * sin(uTime * 1.5 + own * 2.0)), at.z + 0.03 + 0.02 * sin(uTime * 1.1 + own));
    }
    d *= uSize;
    d.x += uBend * d.y * d.y;
    d = turned(d - vec2(0.0, uBelly), uRoll) + vec2(0.0, uBelly);
    float lean = max(0.0, d.y);
    d.y -= lean * (1.0 - cos(uBow));
    return vec3(pivot + d, at.z + lean * sin(uBow)) + uMove;
  }
#endif
void main() {
  vUv = uv;
  vShade = color;
  vAt = (uOwn * vec4(position, 1.0)).xyz;
  #ifdef MASCOT
    vec4 world = modelMatrix * vec4(dance(vAt), 1.0);
  #else
    vec4 world = modelMatrix * vec4(vAt, 1.0);
  #endif
  vWorld = world.xyz;
  vNormalW = normalize(mat3(modelMatrix) * mat3(uOwn) * normal);
  gl_Position = projectionMatrix * viewMatrix * world;
}
`;

const FRAGMENT = /* glsl */ `
uniform sampler2D uMap;
uniform float uTime, uKind;
uniform mat3 uUv;
uniform vec4 uFoot; // where the shadow of the mascot falls: x, y, half its width, how dark
uniform vec4 uCast; // its other shadow, on the picture behind it: how far it moved, how much it turned, how dark
uniform vec4 uPivot; // its feet, how high above them it turns, and how blurred that shadow is
uniform vec2 uSpan; // how wide and tall it is just now
varying vec2 vUv;
varying vec3 vNormalW, vWorld, vAt;
varying vec4 vShade;
/** Distance to a box with round corners, negative inside. In points of the drawing, as in art3d/scripts/cards.py. */
float box(vec2 p, vec4 b, float c) {
  vec2 q = abs(p - (b.xy + b.zw) * 0.5) - (b.zw - b.xy) * 0.5 + c;
  return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - c;
}
float chance(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void main() {
  vec2 at = (uUv * vec3(vUv, 1.0)).xy;
  vec4 drawn = texture2D(uMap, at);
  #ifdef MASCOT
    if (drawn.a < 0.03) discard;
    vec3 n = normalize(gl_FrontFacing ? vNormalW : -vNormalW);
    float kind = uKind;
  #else
    vec3 n = normalize(vNormalW);
    // The back looks the same on every card, so it gives nothing away.
    float kind = at.x < 0.33333 ? uKind : 0.0;
  #endif
  vec3 shade = vShade.rgb;
  #ifndef MASCOT
    vec2 spot = vec2(vAt.x * 485.5 + 174.5, 497.0 - vAt.y * 485.5);
    float wall = box(spot, vec4(31.0, 59.0, 317.0, 449.5), 19.0);
    // The model has the shadow of a mascot that stands still. This one moves, so its shadow is found anew.
    if (at.x < 0.33333 && wall < 0.0) {
      shade = vec3(1.0 - 0.3 * exp(wall / 5.0));
      vec2 p = vAt.xy - uCast.xy - uPivot.xy - vec2(0.0, uPivot.z);
      float s = sin(-uCast.z), k = cos(uCast.z);
      p = (vec2(k * p.x - s * p.y, s * p.x + k * p.y) + vec2(0.0, uPivot.z)) / uSpan + uPivot.xy;
      vec2 from = at + vec2((p.x - vAt.x) * 485.5 / 1050.0 + 0.66667, (vAt.y - p.y) * 485.5 / 508.0);
      float dark = 0.0;
      for (int i = 0; i < 12; i++) {
        float a = float(i) * 2.4, r = uPivot.w * sqrt((float(i) + 0.5) / 12.0);
        vec2 q = from + vec2(cos(a) * r / 3.0, sin(a) * r * 0.69);
        dark += texture2D(uMap, vec2(clamp(q.x, 0.67, 0.997), clamp(q.y, 0.0, 1.0))).a / 12.0;
      }
      shade *= 1.0 - dark * uCast.w * smoothstep(0.0, 2.0, box(spot, vec4(62.5, 426.0, 287.5, 474.0), 24.0));
    }
  #endif
  vec3 c = drawn.rgb * pow(shade, vec3(0.4545));
  #ifndef MASCOT
    if (at.x < 0.33333) {
      vec2 d = (vAt.xy - uFoot.xy) / vec2(uFoot.z, uFoot.z * 0.17);
      c *= 1.0 - uFoot.w * smoothstep(1.15, 0.55, length(d)) * vec3(0.75, 0.85, 0.72);
    }
  #endif
  vec3 eye = normalize(cameraPosition - vWorld);
  vec3 sun = normalize(vec3(-0.5, 0.75, 1.0));
  c *= 0.84 + 0.22 * max(dot(n, sun), 0.0);
  float shine = pow(max(dot(n, normalize(sun + eye)), 0.0), 70.0);
  // Where the light comes from after it left the card: this is what moves when the card is tilted.
  vec3 away = reflect(-eye, n);
  float slide = vAt.x * 0.9 + vAt.y * 0.75 + away.x * 1.1 + away.y * 0.9 + uTime * 0.05;
  float glitter = vShade.a;
  if (kind > 1.5) {
    vec3 rainbow = 0.5 + 0.5 * cos(6.2831 * (slide * 1.4 + vec3(0.0, 0.33, 0.67)));
    float band = 0.12 + 0.38 * pow(0.5 + 0.5 * cos(6.2831 * slide * 0.9), 4.0);
    c = 1.0 - (1.0 - c) * (1.0 - rainbow * band * glitter);
  } else if (kind > 0.5) {
    float band = pow(0.5 + 0.5 * cos(6.2831 * slide * 0.8), 14.0) + 0.5 * pow(0.5 + 0.5 * cos(6.2831 * (slide * 0.8 + 0.11)), 40.0);
    c = 1.0 - (1.0 - c) * (1.0 - vec3(0.75, 0.93, 1.0) * band * 0.6 * glitter);
  }
  if (kind > 0.5) { // small stars that light up one after the other
    vec2 grid = vAt.xy * (kind > 1.5 ? 17.0 : 11.0);
    vec2 cell = floor(grid);
    vec2 d = abs(fract(grid) - 0.5 - 0.3 * (vec2(chance(cell), chance(cell + 7.0)) - 0.5));
    float on = pow(max(cos(6.2831 * (chance(cell + 3.0) + slide * 0.8 + uTime * 0.12)), 0.0), 24.0);
    float spark = clamp(0.012 / (d.x * d.y * 16.0 + 0.012) - 0.16, 0.0, 1.0) * smoothstep(0.34, 0.05, max(d.x, d.y));
    c += spark * on * glitter * (kind > 1.5 ? 1.0 : 0.7);
  }
  c += shine * 0.4;
  gl_FragColor = vec4(c, drawn.a);
}
`;

let renderer: WebGLRenderer | null = null;
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const rnd = (a: number, b: number) => a + Math.random() * (b - a);
/** Plain daylight, whatever the hour is in the yard. */
const SKY: Sky = {
  eye: new Vector3(0, 0, 1), line: 0.24,
  uniforms: {
    uSun: { value: new Vector3(-0.5, 0.75, 1).normalize() }, uEye: { value: new Vector3(0, 0, 1) }, uSunLight: { value: new Color(1, 1, 1) }, uShadeLight: { value: new Color(1, 1, 1) }, uNight: { value: 0 },
    uLampAt: { value: [0, 1, 2, 3].map(() => new Vector4(0, 0, 0, 1)) }, uLampColor: { value: [0, 1, 2, 3].map(() => new Color(0, 0, 0)) },
  },
};

type Piece = Mesh<Mesh['geometry'], ShaderMaterial>;

export class CardStage {
  readonly image: Phaser.GameObjects.Image;
  /** Radians. Turned by half a circle it shows its back. */
  turn = Math.PI;
  tilt = 0;
  roll = 0;
  /** 0..1, how much of the dance is on. */
  lively = 0;
  /** 0..1, a jump out of the card and back. */
  leap = 0;
  private scene = new Scene();
  private camera = new PerspectiveCamera((2 * Math.atan(HIGH / CARD / 2 / AWAY) * 180) / Math.PI, WIDE / HIGH, 0.1, 20);
  private card: Piece | null = null;
  private mascot: Piece | null = null;
  private fx = new Effects(this.scene, SKY);
  private id = '';
  private foot = { x: 0, y: 0, half: 0.1, tall: 0.4 };
  private since: number[] = [];
  private age = 0;
  private last = 0;
  private gone = false;

  constructor(private game: Phaser.Scene, x: number, y: number) {
    if (!renderer) {
      renderer = new WebGLRenderer({ alpha: true, antialias: true });
      renderer.setPixelRatio(1);
      renderer.setClearColor(0, 0);
    }
    this.camera.position.set(0, FLOAT, AWAY);
    this.image = game.add.image(x, y, '__DEFAULT');
    this.fit();
    const draw = () => this.draw();
    game.game.events.on(Phaser.Core.Events.PRE_RENDER, draw);
    game.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.gone = true;
      game.game.events.off(Phaser.Core.Events.PRE_RENDER, draw);
      this.fx.destroy();
      this.free();
    });
  }

  /** Makes the picture as sharp as the screen; called again when the screen changes. */
  fit() {
    const [w, h] = [Math.round(WIDE * view.k), Math.round(HIGH * view.k)];
    renderer!.setSize(w, h, false);
    const { textures } = this.game;
    this.image.setTexture('__DEFAULT');
    if (textures.exists(PICTURE)) textures.remove(PICTURE);
    textures.create(PICTURE, renderer!.domElement as never, w, h)!.add('__BASE', 0, 0, 0, w, h);
    this.image.setTexture(PICTURE).setDisplaySize(WIDE, HIGH);
  }

  async load(card: Card) {
    this.id = card.id;
    const file = await patiently(() => loader.loadAsync(`${import.meta.env.BASE_URL}assets/cards/${cardKey(card)}.glb`));
    file.scene.updateMatrixWorld(true);
    file.scene.traverse((o) => {
      if (!(o instanceof Mesh)) return;
      const flat = o.material as MeshStandardMaterial;
      const loose = !!o.geometry.attributes.uv2;
      const map = flat.map!;
      map.colorSpace = NoColorSpace; // the paint works with the colours as they are drawn
      map.anisotropy = 8;
      map.updateMatrix();
      const paint = new ShaderMaterial({
        vertexShader: VERTEX, fragmentShader: FRAGMENT, defines: loose ? { MASCOT: '' } : {}, transparent: loose, side: loose ? DoubleSide : FrontSide,
        uniforms: {
          uMap: { value: map }, uUv: { value: map.matrix }, uTime: { value: 0 }, uKind: { value: KIND[card.rarity] }, uOwn: { value: o.matrixWorld.clone() }, uFoot: { value: new Vector4(0, 0, 0.1, 0) }, uCast: { value: new Vector4(0, 0, 0, 0.3) }, uPivot: { value: new Vector4(0, 0, 0, 0.03) }, uSpan: { value: new Vector2(1, 1) },
          uRoll: { value: 0 }, uBend: { value: 0 }, uBow: { value: 0 }, uBelly: { value: 0 }, uSize: { value: new Vector2(1, 1) }, uMove: { value: new Vector3() },
        },
      });
      flat.dispose();
      const piece: Piece = new Mesh(o.geometry, paint);
      piece.matrixAutoUpdate = false;
      piece.frustumCulled = false;
      if (loose) { this.mascot = piece; piece.renderOrder = 1; this.measure(o); }
      else this.card = piece;
    });
    if (this.gone) { this.free(); return; }
    this.since = companyOf(this.id).map(() => 0);
    this.scene.add(this.card!, this.mascot!);
  }

  /** Finds the feet of the mascot and how big it is. */
  private measure(o: Mesh) {
    const { position, uv1, uv2 } = o.geometry.attributes as Record<string, BufferAttribute>;
    const p = new Vector3();
    let [top, left, right] = [0, 9, -9];
    for (let i = 0; i < position.count; i++) {
      if (uv2.getX(i) < 0.5) continue;
      p.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld);
      [top, left, right] = [Math.max(top, p.y), Math.min(left, p.x), Math.max(right, p.x)];
      this.foot.x = uv1.getX(i) - 0.5;
      this.foot.y = 1 - uv1.getY(i);
    }
    this.foot.half = (right - left) * 0.36;
    this.foot.tall = top - this.foot.y;
  }

  /** Many of its little things at once. */
  burst(count: number) {
    companyOf(this.id).forEach(({ kind, size }, i) => {
      for (let n = 0; n < (i ? count / 3 : count); n++) {
        const a = rnd(0, Math.PI * 2);
        const v = rnd(0.7, 2.2);
        this.fx.drift(kind, { x: Math.cos(a) * 0.12, y: FLOAT + Math.sin(a) * 0.15, z: 0.12 }, { x: Math.cos(a) * v, y: Math.sin(a) * v + 0.5, z: rnd(0.2, 1.4) }, size * rnd(0.9, 1.5), rnd(1, 2.1));
      }
    });
  }

  private company(dt: number) {
    const { x, y, tall } = this.foot;
    companyOf(this.id).forEach(({ kind, way, size, every }, i) => {
      this.since[i] += dt * this.lively;
      if (this.since[i] < every) return;
      this.since[i] = rnd(-0.3, 0.3) * every;
      const s = size * rnd(0.75, 1.25);
      const low = FLOAT - 0.5 + y;
      if (way === 'fall') this.fx.drift(kind, { x: rnd(-0.62, 0.62), y: FLOAT + rnd(0.56, 0.74), z: rnd(-0.2, 0.42) }, { x: rnd(-0.25, 0.25), y: rnd(-0.5, -0.2), z: 0 }, s, rnd(3, 4.6));
      else if (way === 'rise') this.fx.drift(kind, { x: x + rnd(-0.09, 0.09), y: low + tall * 0.95, z: 0.09 }, { x: rnd(-0.05, 0.05), y: rnd(0.14, 0.26), z: 0.02 }, s, rnd(1.2, 1.9));
      else {
        const a = rnd(0, Math.PI * 2);
        this.fx.drift(kind, { x: Math.cos(a) * rnd(0.3, 0.52), y: FLOAT + Math.sin(a) * rnd(0.3, 0.55), z: rnd(0.08, 0.35) }, { x: rnd(-0.15, 0.15), y: rnd(0.1, 0.5), z: rnd(0, 0.2) }, s, rnd(1, 1.7));
      }
    });
  }

  private pose() {
    const d = danceOf(this.id, this.age);
    const k = this.lively;
    const mix = (v: number, still = 0) => still + (v - still) * k;
    const air = Math.sin(this.leap * Math.PI);
    const land = Math.max(0, 1 - Math.abs(this.leap - 0.94) / 0.06) * 0.14; // flat for a moment when it comes back
    const u = this.mascot!.material.uniforms;
    const [x, y] = [mix(d.x), mix(d.y)];
    u.uMove.value.set(x, y + air * 0.2, mix(d.z) + air * 1.25);
    u.uSize.value.set(mix(d.wide, STILL.wide) * (1 + land), mix(d.tall, STILL.tall) * (1 + air * 0.06 - land));
    u.uRoll.value = mix(d.roll) + Math.sin(this.leap * Math.PI * 2) * 0.12;
    u.uBend.value = mix(d.bend);
    u.uBow.value = mix(d.bow);
    u.uBelly.value = d.ball ? this.foot.tall * 0.45 : 0;
    const high = Math.min(1, (y + air * 0.4) * 5);
    const far = 0.03 + mix(d.z) + air * 0.12;
    const under = this.card!.material.uniforms;
    under.uCast.value.set(x + far * 0.5, y + air * 0.1 - far * 0.6, u.uRoll.value, 0.3 * (1 - air * 0.55));
    under.uPivot.value.set(this.foot.x, this.foot.y, u.uBelly.value, 0.022 + air * 0.05);
    const { x: wide, y: tall } = u.uSize.value as Vector2;
    under.uSpan.value.set(Math.sign(wide || 1) * Math.max(0.06, Math.abs(wide)), tall * Math.max(0.3, Math.cos(u.uBow.value)));
    under.uFoot.value.set(this.foot.x + x * 0.8, this.foot.y - 0.004, this.foot.half * (1 - high * 0.35), 0.24 * (1 - high * 0.6));
  }

  private draw() {
    const now = performance.now() / 1000;
    const dt = Math.min(0.1, now - (this.last || now));
    this.last = now;
    this.age += dt;
    if (!this.card || !this.mascot) renderer!.clear();
    else {
      this.pose();
      this.company(dt);
      const place = new Matrix4().makeTranslation(0, FLOAT, 0)
        .multiply(new Matrix4().makeRotationZ(this.roll)).multiply(new Matrix4().makeRotationX(this.tilt)).multiply(new Matrix4().makeRotationY(this.turn))
        .multiply(new Matrix4().makeTranslation(0, -0.5, 0));
      for (const piece of [this.card, this.mascot]) {
        piece.material.uniforms.uTime.value = now % 1000;
        piece.matrix.copy(place);
        piece.matrixWorldNeedsUpdate = true;
      }
      this.fx.update(dt);
      renderer!.render(this.scene, this.camera);
    }
    (this.image.texture.source[0] as unknown as { update(): void }).update();
  }

  private free() {
    for (const piece of [this.card, this.mascot]) {
      if (!piece) continue;
      (piece.material.uniforms.uMap.value as { dispose(): void }).dispose();
      piece.material.dispose();
      piece.geometry.dispose();
    }
    this.card = this.mascot = null;
  }
}
