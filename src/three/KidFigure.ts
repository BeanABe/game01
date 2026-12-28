// Author: Vu Le Minh
// A kid: legs follow the walk, the body follows the aim, and both hands reach for the weapon.
import { MathUtils, Matrix4, Mesh, Object3D, Quaternion, Vector3 } from 'three';
import { weaponModel } from '../config/models';
import type { WeaponId } from '../config/tuning';
import { Actor, UP, wrap } from './Actor';
import type { Paint } from './material';
import { boxOf, discard, spawn } from './models';

export interface KidPose {
  aim: number; // where the body looks
  heading: number | null; // where the feet go, or null when standing
  pace: number;
  weapon: WeaponId;
  level: number;
  sinceAttack: number;
  ready: number; // 0..1, winding up for the next blow
  resting: boolean;
}

const SWING_TIME = 0.28;
const GUN_SIZE = 1.25; // toys look best a bit too big
const GUNS = new Set<string>(['blaster', 'marble', 'bubble']);
const HIPS = 0.36; // everything below is measured on Bean, whose hips are this high
const PALM = 0.053; // wrist to the middle of the hand
const EYE_TURN = Math.PI / 4; // the aim that looks at the viewer
/** Where the string rests behind the middle of each bow. */
const STRING_BACK = [0.135, 0.14, 0.15, 0.17];
const DRAWN = 0.13; // how far it is pulled
const easeOut = (t: number) => 1 - (1 - t) ** 3;

const [v1, v2, v3, v4] = [new Vector3(), new Vector3(), new Vector3(), new Vector3()];
const [q1, q2, q3] = [new Quaternion(), new Quaternion(), new Quaternion()];

/** Finds the middle of a bow's string, so that it can follow the hand. The mesh becomes this bow's own. */
function loosen(root: Object3D, back: number) {
  let mesh!: Mesh;
  root.traverse((o) => { if (o instanceof Mesh && !mesh) mesh = o; });
  const geometry = mesh.geometry.clone();
  mesh.parent!.traverse((o) => { if (o instanceof Mesh) o.geometry = geometry; });
  mesh.updateMatrix();
  const [there, home] = [mesh.matrix, new Matrix4().copy(mesh.matrix).invert()];
  const points = geometry.attributes.position;
  const middle: { i: number; at: Vector3 }[] = [];
  for (let i = 0; i < points.count; i++) {
    const at = new Vector3().fromBufferAttribute(points, i).applyMatrix4(there);
    if (Math.abs(at.y) < 0.03 && Math.abs(at.x) < 0.012 && Math.abs(at.z + back) < 0.02) middle.push({ i, at });
  }
  return {
    pull(far: number) {
      for (const { i, at } of middle) { v1.copy(at).setZ(at.z - far).applyMatrix4(home); points.setXYZ(i, v1.x, v1.y, v1.z); }
      points.needsUpdate = true;
    },
    free: () => geometry.dispose(),
  };
}

export class KidFigure extends Actor {
  private rig = new Object3D(); // as big as the kid
  private hand = new Object3D(); // the weapon's place, moving with the body
  private props = new Map<string, { root: Object3D; paint: Paint }>();
  private strings = new Map<string, ReturnType<typeof loosen>>();
  private legs = 0;
  private ready = 0;
  private bob = 0;
  /** A foot has just come down. */
  onStep: () => void = () => {};
  private held = '';
  private left = new Vector3();
  private right = new Vector3();
  private hips: number;

  constructor(outfit: string, size: number) {
    super(outfit, { size });
    this.hips = this.bones.hips.position.y;
    this.rig.scale.setScalar(this.hips / HIPS);
    this.figure.add(this.rig);
    this.rig.add(this.hand);
  }

  update(p: KidPose, dt: number) {
    this.face(p.aim, dt, 18);
    // Feet walk where the kid goes, or step backwards when that is behind.
    let turn = p.heading === null ? 0 : wrap(p.heading - this.turn);
    const back = Math.abs(turn) > 1.75;
    if (back) turn = wrap(turn + Math.PI);
    this.legs = MathUtils.damp(this.legs, MathUtils.clamp(turn, -1.1, 1.1), 14, dt);
    this.play([{ name: p.resting ? 'sit' : p.heading === null ? 'idle' : 'walk', pace: p.heading === null || p.resting ? 1 : back ? -p.pace : p.pace }], dt);
    this.run(p, dt);
    this.bend('hips').quaternion.premultiply(q1.setFromAxisAngle(UP, this.legs));
    this.bend('spine').quaternion.premultiply(q1.setFromAxisAngle(UP, -this.legs));

    this.hold(p.resting ? 'milk' : weaponModel(p.weapon, p.level));
    const twist = this.place(p);
    this.bend('spine').quaternion.premultiply(q1.setFromAxisAngle(UP, twist));
    const archer = p.weapon === 'bow' && !p.resting;
    if (archer) this.bend('head').quaternion.premultiply(q1.setFromAxisAngle(UP, -twist * 0.9)); // the eyes stay on the target
    this.hand.position.y += (this.bones.hips.position.y - this.hips) / this.rig.scale.y; // bobs along with the walk
    this.group.updateMatrixWorld(true);
    this.reach('R', this.right, archer);
    if (p.weapon !== 'tomato' || p.resting) this.reach('L', this.left);
  }

  /** Bounces from foot to foot, winds up before a blow and goes along with it. */
  private run(p: KidPose, dt: number) {
    const going = p.heading !== null && !p.resting;
    const before = this.bob;
    this.bob = going ? this.phase('walk') : 0;
    const high = MathUtils.damp(this.figure.position.y, going ? Math.abs(Math.sin(this.bob * Math.PI * 2)) * 0.045 : 0, 30, dt);
    if (going && Math.floor(before * 2) !== Math.floor(this.bob * 2)) this.onStep();
    this.ready = MathUtils.damp(this.ready, p.resting ? 0 : p.ready, 26, dt);
    const t = p.sinceAttack / SWING_TIME;
    const melee = p.weapon === 'bat' || p.weapon === 'radish' || p.weapon === 'tomato';
    const lunge = (t < 1 ? Math.sin(t * Math.PI) : 0) * (melee ? 0.11 : -0.035) - this.ready * (melee ? 0.07 : 0.02);
    this.figure.position.set(Math.sin(this.turn) * lunge, high, Math.cos(this.turn) * lunge);
    const crouch = this.ready * (melee ? 0.07 : 0.03);
    this.figure.scale.set(1 + crouch * 0.6, 1 - crouch, 1 + crouch * 0.6);
  }

  private prop(name: string) {
    let prop = this.props.get(name);
    if (!prop) {
      prop = spawn(name, { line: 0.013 });
      if (GUNS.has(name.split('-')[0])) prop.root.scale.setScalar(GUN_SIZE);
      if (name.startsWith('bow')) this.strings.set(name, loosen(prop.root, STRING_BACK[Number(name.split('-')[1] ?? 1) - 1]));
      this.props.set(name, prop);
    }
    return prop.root;
  }

  private hold(name: string) {
    if (name === this.held) return;
    this.hand.clear();
    this.hand.add(this.prop(name));
    if (name.startsWith('bow')) this.hand.add(this.prop('arrow'));
    this.held = name;
  }

  /** Puts the weapon and both hand targets in front of the body. Returns how far the chest turns along. */
  private place(p: KidPose): number {
    const { hand, left, right } = this;
    const t = Math.min(1, p.sinceAttack / SWING_TIME);
    hand.rotation.set(0, 0, 0);
    if (p.resting) {
      const sip = Math.max(0, Math.sin(performance.now() / 700)) ** 0.5;
      hand.position.set(0, 0.5 + 0.1 * sip, 0.235 - 0.02 * sip);
      left.set(0.062, -0.01, 0);
      right.set(-0.062, -0.01, 0);
      return 0;
    }
    if (p.weapon === 'bat' || p.weapon === 'radish') {
      // Ready over the shoulder, then one wide sweep across the front.
      const k = easeOut(t);
      const w = this.ready;
      const around = t < 1 ? -1.75 + 3.0 * k : -0.95 - 0.95 * w;
      hand.rotation.set(t < 1 ? -0.45 * (1 - k) + 0.05 : -0.75 + 0.3 * w, around, 0, 'YXZ');
      hand.position.set(Math.sin(around) * 0.2, 0.52, 0.07 + Math.cos(around) * 0.17);
      left.set(0, 0, 0.055);
      right.set(0, 0, -0.03);
      return around * 0.35;
    }
    if (p.weapon === 'tomato') {
      const k = easeOut(t);
      if (t < 1) hand.position.set(-0.17 + 0.1 * k, 0.78 - 0.24 * k, -0.02 + 0.32 * k);
      else hand.position.set(-0.25 + 0.06 * this.ready, 0.66 + 0.14 * this.ready, 0.12 - 0.17 * this.ready);
      hand.children[0].visible = t >= 1 || t < 0.2; // it has just been thrown
      left.set(0, 0, 0);
      right.set(0, -0.06, -0.01);
      return t < 1 ? 0.35 * (k * 2 - 1) : -0.25 - 0.2 * this.ready;
    }
    if (p.weapon === 'bow') {
      // Like an archer: one shoulder to the front, one arm straight, the other one draws the string.
      const back = STRING_BACK[p.level] ?? STRING_BACK[0];
      const pull = DRAWN * (t < 1 ? MathUtils.smoothstep(t, 0.35, 1) : 1);
      const side = wrap(this.turn - EYE_TURN);
      // The bow leans over the more, the more it points at the viewer, who would only see its edge otherwise.
      hand.rotation.z = Math.PI / 2 - 1.15 * Math.sin(side);
      hand.position.set(0.01, 0.56, 0.4);
      this.strings.get(this.held)?.pull(pull);
      const arrow = this.prop('arrow');
      arrow.position.z = -back - pull;
      arrow.visible = t > 0.35;
      left.set(0, 0, 0);
      right.set(0, 0, -back - pull);
      return -0.95;
    }
    const kick = t < 1 ? 1 - t : 0;
    hand.position.set(-0.045, 0.5 + 0.012 * kick, 0.215 - 0.06 * kick - 0.02 * this.ready);
    hand.rotation.x = -0.26 * kick + 0.05 * this.ready;
    left.set(0.012, 0.035, 0.1);
    right.set(0, 0, 0);
    return 0;
  }

  /** The end of the weapon, where shots come from. */
  muzzle(): Vector3 {
    const gun = GUNS.has(this.held.split('-')[0]);
    const z = boxOf(this.held).max.z;
    return this.hand.localToWorld(new Vector3(0, gun ? 0.1 * GUN_SIZE : 0, gun ? z * GUN_SIZE : z));
  }

  /** Bends an arm so that its palm lands on a point given in the weapon's space. All in the figure's own space. */
  private reach(side: 'L' | 'R', target: Vector3, high = false) {
    const up = this.bend(`armUp${side}`);
    const low = this.bend(`armLow${side}`);
    const wrist = this.bend(`hand${side}`);
    const goal = this.figure.worldToLocal(this.hand.localToWorld(v1.copy(target)));
    const from = this.figure.worldToLocal(up.getWorldPosition(v2));
    const [a, b] = [low.position.length(), wrist.position.length() + PALM];
    const line = goal.sub(from);
    const far = line.length();
    const stretch = MathUtils.clamp(far / (a + b) + 0.01, 1, 1.35);
    const d = Math.min(far, (a + b) * stretch * 0.999);
    line.normalize();
    // The elbow hangs down and out, or is lifted to draw a bow.
    const [A, B] = [a * stretch, b * stretch];
    const cos = MathUtils.clamp((A * A + d * d - B * B) / (2 * A * d), -1, 1);
    const out = v3.set(side === 'L' ? 0.75 : -0.75, high ? 0.15 : -1, high ? -0.6 : -0.35);
    out.addScaledVector(line, -out.dot(line)).normalize();
    const elbow = v4.copy(line).multiplyScalar(cos).addScaledVector(out, Math.sqrt(1 - cos * cos));
    this.aim(up, elbow);
    up.scale.y = stretch;
    up.updateMatrixWorld(true);
    const at = this.figure.worldToLocal(low.getWorldPosition(elbow));
    this.aim(low, line.multiplyScalar(d).add(from).sub(at).normalize());
    wrist.quaternion.identity();
    low.updateMatrixWorld(true);
  }

  /** Turns a bone, which lies along its own Y axis, to point along a direction of the figure. */
  private aim(bone: Object3D, dir: Vector3) {
    bone.parent!.getWorldQuaternion(q1);
    q1.premultiply(this.figure.getWorldQuaternion(q3).invert());
    const local = dir.clone().applyQuaternion(q1.invert());
    const now = UP.clone().applyQuaternion(bone.quaternion);
    bone.quaternion.premultiply(q2.setFromUnitVectors(now, local));
  }

  override destroy() {
    for (const s of this.strings.values()) s.free();
    for (const { root, paint } of this.props.values()) discard(root, paint);
    super.destroy();
  }
}
