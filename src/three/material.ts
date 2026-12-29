// Author: Vu Le Minh
// The cartoon paint of every model: soft steps of light, deeper colours in the shade, a shine on
// smooth things, and a dark line around every part. The colours come from the corners of the mesh.
import { BackSide, Color, DoubleSide, FrontSide, ShaderMaterial, UniformsLib, UniformsUtils, Vector3, Vector4 } from 'three';

/** From the thing to the sun. Light falls from the left of the screen. */
export const SUN = new Vector3(-0.5, 1.05, 0.85).normalize();
/** Towards the camera; everything is drawn without perspective, so it is the same everywhere. */
export const EYE = new Vector3();
/** Seconds, for grass in the wind. */
export const clock = { value: 0 };
/** The hour of the day, the same for everything: see daylight.ts. */
export const day = { sun: { value: new Color(1, 1, 1) }, shade: { value: new Color(1, 1, 1) }, night: { value: 0 } };
/** Lights close by: where, how far (metres) and which colour. The first two belong to the garden lamps. */
export const lights = {
  at: { value: [0, 1, 2, 3].map(() => new Vector4(0, 0, 0, 1)) },
  color: { value: [0, 1, 2, 3].map(() => new Color(0, 0, 0)) },
};

const COMMON_VERTEX = /* glsl */ `
#include <common>
#include <skinning_pars_vertex>
attribute vec4 color;
uniform float uTime, uSway;
#ifdef USE_SKINNING
  uniform vec3 uFlop; // where loose ends hang to, in metres
  uniform vec4 uTip, uHead; // the middle of the head and its size; the bone and where the face looks
  /** Hair and ears swing on a person, the whole soft body on the others. */
  float loose(vec3 at) {
    if (uTip.w <= 0.0) { float h = clamp((at.y - uTip.x) * uTip.y, 0.0, 1.0); return h * h; }
    float w = dot(step(abs(skinIndex - uHead.x), vec4(0.5)), skinWeight);
    vec3 d = at - uTip.xyz;
    return w * smoothstep(uTip.w, uTip.w * 1.9, length(d)) * smoothstep(0.35, -0.25, dot(normalize(d.xz + 1e-4), uHead.yz));
  }
#endif
void place(out vec4 at, out vec3 n) {
  vec3 objectNormal = normal;
  vec3 transformed = position;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
  mat4 m = modelMatrix;
  #ifdef USE_INSTANCING
    m = m * instanceMatrix;
  #endif
  at = m * vec4(transformed, 1.0);
  n = normalize(mat3(m) * objectNormal);
  #ifdef USE_SKINNING
    at.xyz += uFlop * loose(at.xyz);
  #endif
  at.x += sin(uTime * 1.7 + at.x * 1.3 + at.z * 0.8) * at.y * uSway;
}
`;

const PAINT_VERTEX = /* glsl */ `
${COMMON_VERTEX}
#include <shadowmap_pars_vertex>
varying vec4 vPaint;
varying vec3 vNormalW, vWorld;
void main() {
  vec4 worldPosition;
  vec3 worldNormal;
  place(worldPosition, worldNormal);
  vPaint = color;
  vNormalW = worldNormal;
  vWorld = worldPosition.xyz;
  vec3 transformedNormal = (viewMatrix * vec4(worldNormal, 0.0)).xyz;
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
  #include <shadowmap_vertex>
}
`;

export const COLORS = /* glsl */ `
vec3 toLinear(vec3 c) { return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }
vec3 toScreen(vec3 c) { c = clamp(c, 0.0, 1.0); return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)); }
`;

/** Shared with the smoke, water and fire of Effects.ts. */
export const LIGHT = /* glsl */ `
uniform vec3 uSun, uEye, uSunLight, uShadeLight;
uniform float uNight;
uniform vec4 uLampAt[4];
uniform vec3 uLampColor[4];
vec3 shaded(vec3 c, float light) {
  float lit = smoothstep(0.03, 0.12, light) * 0.72 + smoothstep(0.12, 0.5, light) * 0.08 + smoothstep(0.5, 0.85, light) * 0.2;
  vec3 shade = c * (c * 0.42 + vec3(0.31, 0.25, 0.36)) * uShadeLight;
  return mix(shade, c * vec3(1.06, 1.05, 1.03) * uSunLight, lit);
}
float shine(vec3 n, float light) {
  return smoothstep(0.3, 0.9, pow(max(0.0, dot(n, normalize(uSun + uEye))), 34.0)) * 0.5 * step(0.1, light);
}
vec3 nearby(vec3 c, vec3 n, vec3 at) {
  vec3 sum = vec3(0.0);
  for (int i = 0; i < 4; i++) {
    vec3 d = uLampAt[i].xyz - at;
    float far = length(d);
    float near = max(0.0, 1.0 - far / uLampAt[i].w);
    sum += uLampColor[i] * near * near * (0.35 + 0.65 * smoothstep(-0.1, 0.5, dot(n, d / max(far, 0.01))));
  }
  return c * sum;
}
`;
export const LIGHT_UNIFORMS = {
  uSun: { value: SUN }, uEye: { value: EYE }, uSunLight: day.sun, uShadeLight: day.shade, uNight: day.night, uLampAt: lights.at, uLampColor: lights.color,
};

const PAINT_FRAGMENT = /* glsl */ `
#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
${COLORS}
uniform vec3 uTint;
uniform vec4 uWash;
${LIGHT}
uniform float uGloss, uTime;
varying vec4 vPaint;
varying vec3 vNormalW, vWorld;
#ifdef LAMPS
  /** Window panes and lanterns are the parts without a line in the colours of glass and light. */
  vec4 glowing(vec4 p) {
    float bare = 1.0 - step(0.02, p.a);
    float pane = step(0.66, p.b) * step(0.74 * p.b, p.g) * step(p.g, 0.995 * p.b) * step(0.045, p.b - p.r); // from deep to pale blue, never teal
    float lamp = step(0.93, p.r) * step(0.68, p.g) * step(0.05, p.r - p.b) * (1.0 - pane);
    return vec4(mix(vec3(1.0, 0.5, 0.14), vec3(1.0, 0.8, 0.4), max(lamp, step(0.8, p.r))), bare * max(pane * 0.9, lamp));
  }
#endif
#ifdef WATER
  float dice(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  /** Little crosses of light that come and go on the water. */
  float glitter(vec2 at) {
    float sum = 0.0;
    for (int i = 0; i < 2; i++) {
      vec2 p = at * (4.2 + float(i) * 2.3) + float(i) * 7.3 + vec2(uTime * 0.12, 0.0);
      float h = dice(floor(p));
      vec2 d = abs(fract(p) - 0.5);
      float cross = smoothstep(0.012, 0.0, d.x * d.y) * smoothstep(0.42, 0.05, length(d));
      sum += cross * pow(max(0.0, sin(uTime * (1.2 + h * 2.2) + h * 60.0)), 10.0) * step(0.35, h);
    }
    return sum;
  }
#endif
void main() {
  vec3 n = normalize(gl_FrontFacing ? vNormalW : -vNormalW);
  vec3 c = toLinear(vPaint.rgb) * uTint;
  float light = max(0.0, dot(n, uSun)) * getShadowMask();
  vec3 look = shaded(c, light) + shine(n, light) * uGloss + nearby(c, n, vWorld);
  #ifdef USE_SKINNING
    look += c * uSunLight * smoothstep(0.62, 0.8, 1.0 - max(0.0, dot(n, uEye))) * smoothstep(0.1, 0.4, light) * 0.35; // the sun catches the edge
    look *= 1.0 + vec3(0.62, 0.42, 0.14) * uNight; // figures stay easy to see in the dark
  #endif
  #ifdef WATER
    float wet = step(0.18, vPaint.b - vPaint.r) * step(0.7, n.y);
    float ripple = sin(vWorld.x * 9.0 + uTime * 1.3 + sin(vWorld.z * 7.0 + uTime)) * sin(vWorld.z * 8.0 - uTime * 1.1);
    look += wet * (smoothstep(0.55, 0.95, ripple) * 0.1 * uSunLight + glitter(vWorld.xz) * mix(vec3(1.0), uSunLight + 0.35, 0.5));
  #endif
  #ifdef LAMPS
    vec4 g = glowing(vPaint);
    look = mix(look, g.rgb, g.a * uNight);
  #endif
  look = mix(look, uWash.rgb * mix(vec3(1.0), uSunLight, 0.6), uWash.a);
  gl_FragColor = vec4(toScreen(look), 1.0);
}
`;

const LINE_VERTEX = /* glsl */ `
${COMMON_VERTEX}
uniform float uLine;
varying vec4 vPaint;
void main() {
  vec4 at;
  vec3 n;
  place(at, n);
  at.xyz += n * uLine * color.a;
  vPaint = color;
  gl_Position = projectionMatrix * viewMatrix * at;
}
`;

const LINE_FRAGMENT = /* glsl */ `
#include <common>
${COLORS}
uniform vec3 uTint, uShadeLight;
uniform vec4 uWash;
varying vec4 vPaint;
void main() {
  if (vPaint.a < 0.01) discard; // glass and decals have no line
  vec3 look = (toLinear(vPaint.rgb) * uTint * 0.08 + vec3(0.027, 0.011, 0.008)) * uShadeLight;
  gl_FragColor = vec4(toScreen(mix(look, uWash.rgb, uWash.a * 0.8)), 1.0);
}
`;

export interface Look {
  /** Multiplies the colours. */
  readonly tint: Color;
  /** Covers them: red, green, blue and how much. */
  readonly wash: Vector4;
  /** How far loose ends hang to one side, and what counts as loose (see the shader). */
  readonly flop: Vector3;
  readonly tip: Vector4;
  readonly head: Vector4;
}
export interface Paint extends Look { body: ShaderMaterial; line: ShaderMaterial }
export interface PaintOptions {
  gloss?: number; line?: number; sway?: number;
  open?: boolean; // shows both sides of thin sheets
  lamps?: boolean; // windows and lanterns light up at night
  water?: boolean; // blue parts glitter
}

/** Paint for one figure or one kind of thing. All paints share the same few shaders. */
export function makePaint({ gloss = 0, line = 0.017, sway = 0, open = false, lamps = false, water = false }: PaintOptions = {}): Paint {
  const look: Look = { tint: new Color(1, 1, 1), wash: new Vector4(1, 1, 1, 0), flop: new Vector3(), tip: new Vector4(), head: new Vector4() };
  const shared = {
    uTint: { value: look.tint }, uWash: { value: look.wash }, uFlop: { value: look.flop }, uTip: { value: look.tip }, uHead: { value: look.head },
    uTime: clock, uSway: { value: sway }, uShadeLight: day.shade,
  };
  const body = new ShaderMaterial({
    vertexShader: PAINT_VERTEX, fragmentShader: PAINT_FRAGMENT, lights: true, side: open ? DoubleSide : FrontSide,
    defines: { ...(lamps && { LAMPS: '' }), ...(water && { WATER: '' }) },
    uniforms: { ...UniformsUtils.clone(UniformsLib.lights), ...LIGHT_UNIFORMS, ...shared, uGloss: { value: gloss } },
  });
  const edge = new ShaderMaterial({ vertexShader: LINE_VERTEX, fragmentShader: LINE_FRAGMENT, side: BackSide, uniforms: { ...shared, uLine: { value: line } } });
  return { ...look, body, line: edge };
}
