// Author: Vu Le Minh
// A model that moves. It blends between the movements stored in its file, and its body follows with
// some weight: it leans into a run, squashes after a hit, and hair, ears and capes swing behind.
import { AnimationClip, AnimationMixer, LoopOnce, MathUtils, Object3D, Quaternion, SkinnedMesh, Vector3, type AnimationAction } from 'three';
import type { Vec } from '../logic/types';
import type { Look, Paint, PaintOptions } from './material';
import { boxOf, clipsOf, discard, spawn } from './models';

/** The yard is seen from 31 degrees up. Figures lean back a little, or caps would hide the faces. */
const LEAN = new Quaternion().setFromAxisAngle(new Vector3(1, 0, -1).normalize(), -MathUtils.degToRad(11));
export const UP = new Vector3(0, 1, 0);
export const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
/** The turn that makes a figure look along a direction on the ground. */
export const turnOf = (d: Vec) => Math.atan2(d.x, d.y);

/** A value on a spring: it overshoots a little and comes to rest. */
class Spring {
  x = 0;
  v = 0;
  constructor(private stiff: number, private damp: number) {}
  step(goal: number, dt: number) {
    for (let left = dt; left > 1e-6; left -= 1 / 60) {
      const h = Math.min(left, 1 / 60);
      this.v += ((goal - this.x) * this.stiff - this.v * this.damp) * h;
      this.x += this.v * h;
    }
    if (Math.abs(this.x - goal) < 2e-4 && Math.abs(this.v) < 2e-3) { this.x = goal; this.v = 0; }
    return this.x;
  }
}
const { clamp } = MathUtils;
const [t1, t2] = [new Vector3(), new Vector3()];
const [r1, r2] = [new Quaternion(), new Quaternion()];

export interface Move { name: string; pace?: number; blend?: number }

export class Actor {
  /** Stands on the ground of the yard: x and z are tiles. */
  readonly group = new Object3D();
  /** Turns and stretches; its feet are at the middle. */
  readonly figure = new Object3D();
  /** Between the two: how the body leans and squashes by itself. */
  private body = new Object3D();
  readonly bones: Record<string, Object3D> = {};
  readonly look: Look;
  private paint: Paint;
  private model: Object3D;
  private mixer: AnimationMixer;
  private actions = new Map<string, AnimationAction>();
  private bent = new Map<Object3D, { q: Quaternion; p: Vector3; s: Vector3 }>(); // bones as the movement left them
  private turnTo: number | null = null;
  private was: Vector3 | null = null; // place and speed in the picture before
  private speed = new Vector3();
  private flat = new Spring(380, 13);
  private lean = [new Spring(130, 11), new Spring(130, 11)] as const;
  private tail = [new Spring(150, 7), new Spring(150, 7)] as const; // what hangs loose
  private headBone = -1;

  /** `half` splits every movement in two, "walk:low" for legs and "walk:high" for the rest, to be mixed freely. */
  constructor(name: string, { size = 1, lean = true, half = false, ...look }: { size?: number; lean?: boolean; half?: boolean } & Pick<PaintOptions, 'line' | 'lamps' | 'water'> = {}) {
    const { root, paint } = spawn(name, look);
    this.model = root;
    this.look = this.paint = paint;
    root.traverse((o) => { if ('isBone' in o) this.bones[o.name] = o; });
    this.figure.add(root);
    this.group.add(this.body);
    this.body.add(this.figure);
    if (lean) this.group.quaternion.copy(LEAN);
    this.group.scale.setScalar(size);
    root.traverse((o) => { if (o instanceof SkinnedMesh && this.bones.neck) this.headBone = o.skeleton.bones.indexOf(this.bones.head as never); });
    if (this.headBone < 0) paint.tip.set(0, 1 / (boxOf(name).max.y * size), 0, 0);
    this.mixer = new AnimationMixer(root);
    for (const c of clipsOf(name)) for (const clip of half ? halves(c) : [c]) {
      this.actions.set(clip.name, this.mixer.clipAction(clip).play().setEffectiveWeight(0));
    }
  }

  /** Seconds into a movement, as a share of its length. */
  phase(name: string) { const a = this.actions.get(name); return a ? a.time / a.getClip().duration : 0; }

  /** Squashes the body flat for a moment; it springs back and up. 1 is a small bump, 6 a hard one. */
  squash(kick: number) { this.flat.v += kick * 1.2; }

  can(name: string) { return this.actions.has(name); }
  lengthOf(name: string) { return this.actions.get(name)?.getClip().duration ?? 0; }

  at(p: Vec, lift = 0) { this.group.position.set(p.x, lift, p.y); }

  /** Turns towards an angle, faster with a bigger `speed`. */
  face(angle: number, dt: number, speed = 12) {
    this.turnTo = this.turnTo === null ? angle : this.turnTo + wrap(angle - this.turnTo) * (1 - Math.exp(-speed * dt));
    this.figure.rotation.y = this.turnTo;
  }
  get turn() { return this.turnTo ?? 0; }

  /** Starts a movement that plays once, from its first frame. */
  restart(name: string, seconds?: number) {
    const a = this.actions.get(name);
    if (!a) return;
    a.reset().setLoop(LoopOnce, 1).setEffectiveWeight(a.getEffectiveWeight());
    a.clampWhenFinished = true;
    a.setEffectiveTimeScale(seconds ? a.getClip().duration / seconds : 1);
  }

  /** Blends towards these movements. Clips named with ":" are blended within their own half. */
  play(moves: Move[], dt: number) {
    for (const [bone, was] of this.bent) { bone.quaternion.copy(was.q); bone.position.copy(was.p); bone.scale.copy(was.s); }
    this.bent.clear();
    const sums: Record<string, number> = {};
    for (const [name, a] of this.actions) {
      const move = moves.find((m) => m.name === name);
      const goal = move ? 1 : 0;
      const now = a.getEffectiveWeight();
      const half = name.split(':')[1] ?? '';
      const blend = move?.blend ?? moves.find((m) => (m.name.split(':')[1] ?? '') === half)?.blend ?? 14;
      let w = MathUtils.damp(now, goal, blend, dt);
      if (Math.abs(w - goal) < 0.004) w = goal; // a clip at zero costs nothing
      a.setEffectiveWeight(w);
      sums[half] = (sums[half] ?? 0) + w;
      if (move?.pace !== undefined) a.setEffectiveTimeScale(move.pace);
    }
    for (const [name, a] of this.actions) a.setEffectiveWeight(a.getEffectiveWeight() / (sums[name.split(':')[1] ?? ''] || 1));
    this.mixer.update(dt);
    this.settle(dt);
  }

  /** Lets the body and all that hangs on it follow the way the figure just moved. */
  private settle(dt: number) {
    const { position } = this.group;
    if (!this.was) { this.was = position.clone(); return; }
    if (dt <= 0) return;
    const now = t1.copy(position).sub(this.was).divideScalar(dt);
    this.was.copy(position);
    if (now.length() > 25) now.set(0, 0, 0); // put somewhere else, not moved
    // Landing presses it flat, flying up and down makes it long.
    if (this.speed.y < -1.6 && now.y > -0.4) this.squash(Math.min(6, -this.speed.y * 1.1));
    const flat = clamp(this.flat.step(-clamp(Math.abs(now.y) * 0.025, 0, 0.16), dt), -0.28, 0.46);
    this.body.scale.set(1 + flat * 0.55, 1 - flat, 1 + flat * 0.55);

    const [lx, lz] = [this.lean[0].step(clamp(now.x * 0.045, -0.2, 0.2), dt), this.lean[1].step(clamp(now.z * 0.045, -0.2, 0.2), dt)];
    this.body.quaternion.setFromAxisAngle(t2.set(lz, 0, -lx).normalize(), Math.min(0.4, Math.hypot(lx, lz)));
    this.tail[0].v -= (now.x - this.speed.x) * 0.32;
    this.tail[1].v -= (now.z - this.speed.z) * 0.32;
    this.speed.copy(now);
    const [tx, tz] = [this.tail[0].step(-now.x * 0.012, dt), this.tail[1].step(-now.z * 0.012, dt)];
    const far = Math.hypot(tx, tz);
    const { flop, tip, head } = this.look;
    if (far < 1e-3) { flop.set(0, 0, 0); return; }
    const k = Math.min(1, 0.17 / far) * this.group.scale.x;
    flop.set(tx * k, far * k * 0.25, tz * k);
    if (this.headBone >= 0) {
      const bone = this.bones.head;
      bone.getWorldPosition(t2);
      const size = this.group.scale.x;
      tip.set(t2.x, t2.y + 0.13 * size, t2.z, 0.155 * size);
      head.set(this.headBone, Math.sin(this.turn), Math.cos(this.turn), 0);
    } else tip.x = position.y;
    if (this.bones.cape) this.swing(tx, tz, far);
  }

  /** The cape is a flap on the back: it lifts when the figure runs away from it, never through the body. */
  private swing(x: number, z: number, far: number) {
    const ahead = (x * Math.sin(this.turn) + z * Math.cos(this.turn)) / far;
    const angle = Math.min(1, far * 4.5) * clamp(0.35 - ahead, 0, 1) + (this.speed.length() > 0.8 ? Math.sin(performance.now() / 70) * 0.06 : 0);
    const cape = this.bend('cape');
    cape.parent!.getWorldQuaternion(r1);
    r2.setFromAxisAngle(t2.set(-z, 0, x).normalize(), angle); // turns "down" towards where it hangs
    cape.quaternion.premultiply(r2.premultiply(r1.clone().invert()).multiply(r1));
  }

  /** Remembers a bone before it is moved by hand; the next play() starts from there. */
  bend(name: string): Object3D {
    const bone = this.bones[name];
    if (!this.bent.has(bone)) this.bent.set(bone, { q: bone.quaternion.clone(), p: bone.position.clone(), s: bone.scale.clone() });
    return bone;
  }

  destroy() {
    this.mixer.stopAllAction();
    discard(this.group, this.paint);
    void this.model;
  }
}

const LOW = /^(root|hips|leg|foot)/;
const cache = new Map<AnimationClip, AnimationClip[]>();
function halves(clip: AnimationClip) {
  if (!cache.has(clip)) {
    const pick = (low: boolean) => new AnimationClip(`${clip.name}:${low ? 'low' : 'high'}`, clip.duration, clip.tracks.filter((t) => LOW.test(t.name) === low));
    cache.set(clip, [pick(true), pick(false)]);
  }
  return cache.get(clip)!;
}
