// Author: Vu Le Minh
// A jointed paper doll: legs walk, and both arms reach for the weapon in hand.
import * as Phaser from 'phaser';
import { DOLLS, DOLL_FRAME } from '../config/dolls';
import { WEAPONS } from '../config/tuning';
import type { Kid, Vec } from '../logic/types';
import { depthOf, ISO, toScreen } from './iso';
import { HOLDS } from './weaponLook';

const SCALE = 0.46;
const ARM = 43.5; // shoulder to palm in doll pixels
const SHOULDER_IN_ARM = 15;
const PART = { body: 0, legL: 1, legR: 2, arm: 3, cape: 4 } as const;
const SWING_TIME = 0.26;

export class KidView {
  private shadow: Phaser.GameObjects.Image;
  private doll: Phaser.GameObjects.Container;
  private upper: Phaser.GameObjects.Container; // everything above the hips
  private legL: Phaser.GameObjects.Image;
  private legR: Phaser.GameObjects.Image;
  private cape: Phaser.GameObjects.Image;
  private armL: Phaser.GameObjects.Image;
  private armR: Phaser.GameObjects.Image;
  private weapon: Phaser.GameObjects.Image;
  private marker: Phaser.GameObjects.Triangle | null;
  private spark: Phaser.GameObjects.Image;
  private joints: { left: Vec; right: Vec; hip: number };
  private walk = 0;
  private sinceAttack = 9;
  private faceLeft = false;

  constructor(scene: Phaser.Scene, outfit: string, isHero: boolean) {
    const d = DOLLS[outfit];
    const { w, h, feetX, feetY } = DOLL_FRAME;
    const local = (x: number, y: number): Vec => ({ x: x - feetX, y: y - feetY });
    this.joints = { left: local(...d.left), right: local(...d.right), hip: d.hip - feetY };
    const part = (frame: number, x: number, y: number) =>
      scene.add.image(x - feetX, y - feetY, `${outfit}-parts`, frame).setOrigin(x / w, y / h);
    const hipL = (d.left[0] + feetX) / 2;
    const hipR = (d.right[0] + feetX) / 2;
    this.legL = part(PART.legL, hipL, d.hip);
    this.legR = part(PART.legR, hipR, d.hip);
    this.cape = part(PART.cape, feetX, d.left[1]);
    const body = part(PART.body, feetX, d.hip);
    const arm = (at: Vec) => scene.add.image(at.x, at.y, `${outfit}-parts`, PART.arm).setOrigin(SHOULDER_IN_ARM / w, SHOULDER_IN_ARM / h);
    this.armL = arm(this.joints.left);
    this.armR = arm(this.joints.right);
    this.weapon = scene.add.image(0, 0, 'blaster');
    this.upper = scene.add.container(0, 0, [body, this.weapon, this.armL, this.armR]);
    this.shadow = scene.add.image(0, 0, 'shadow').setScale(0.95);
    this.doll = scene.add.container(0, 0, [this.cape, this.legL, this.legR, this.upper]).setScale(SCALE);
    this.spark = scene.add.image(0, 0, 'star').setScale(0.5).setVisible(false);
    this.marker = isHero ? scene.add.triangle(0, 0, 0, 0, 24, 0, 12, 15, 0xf5c542).setStrokeStyle(3, 0x4a3528) : null;
  }

  attack() { this.sinceAttack = 0; }

  /** Where the weapon ends on the screen, so shots leave from there. */
  muzzle(kid: Kid): Vec {
    const p = toScreen(kid.pos);
    const a = screenAngle(kid.aim);
    const r = 26 + HOLDS[kid.weapon].muzzle;
    return { x: p.x + Math.cos(a) * r, y: p.y - 52 + Math.sin(a) * r };
  }

  update(kid: Kid, dt: number) {
    const p = toScreen(kid.pos);
    const depth = depthOf(kid.pos);
    const resting = kid.rest > 0;
    this.sinceAttack += dt;
    this.walk = kid.moving ? this.walk + dt * (kid.slow > 0 ? 6 : 12) : 0;
    const stride = Math.sin(this.walk);

    const angle = screenAngle(kid.aim);
    if (Math.abs(Math.cos(angle)) > 0.12) this.faceLeft = Math.cos(angle) < 0;
    // Inside the doll everything points right; facing left mirrors the whole doll.
    const level = this.faceLeft ? Math.atan2(Math.sin(angle), -Math.cos(angle)) : angle;
    const aim = Phaser.Math.Clamp(level, -0.45, 0.85); // steeper than this would hide the weapon or the face

    this.shadow.setPosition(p.x, p.y).setDepth(20);
    this.doll.setPosition(p.x, p.y).setDepth(depth).setScale(this.faceLeft ? -SCALE : SCALE, SCALE)
      .setAlpha(kid.grace > 0 && !resting && Math.floor(kid.grace * 8) % 2 ? 0.55 : 1);

    if (resting) this.sit();
    else {
      // Seen from the front: one foot steps out while the other one is lifted.
      const step = kid.moving ? Math.cos(this.walk) : 0;
      this.legL.setRotation(stride * (stride > 0 ? 0.36 : 0.2)).setY(this.joints.hip - Math.max(0, step) * 9);
      this.legR.setRotation(-stride * (stride < 0 ? 0.36 : 0.2)).setY(this.joints.hip - Math.max(0, -step) * 9);
      this.upper.setY(-Math.abs(stride) * 4).setRotation(stride * 0.03);
      this.cape.setRotation(stride * 0.08 - (kid.moving ? 0.12 : 0)).setY(this.joints.left.y - Math.abs(stride) * 4);
      this.hold(kid, aim);
    }
    this.marker?.setPosition(p.x, p.y - 134 + Math.sin(performance.now() / 200) * 3).setDepth(depth + 0.2);
    this.spark.setVisible(kid.energy > 0 && !resting)
      .setPosition(p.x + Math.cos(performance.now() / 150) * 36, p.y - 60 + Math.sin(performance.now() / 150) * 14).setDepth(depth + 0.2);
  }

  /** Sitting on the grass with a box of milk. */
  private sit() {
    const drop = 46;
    this.legL.setRotation(1.15).setY(this.joints.hip + drop);
    this.legR.setRotation(-1.15).setY(this.joints.hip + drop);
    this.upper.setY(drop).setRotation(Math.sin(performance.now() / 500) * 0.03);
    this.cape.setY(this.joints.left.y + drop).setRotation(0);
    const at = { x: 4, y: this.joints.right.y + 30 };
    this.weapon.setTexture('milk').setOrigin(0.5, 0.5).setScale(0.55).setRotation(0).setPosition(at.x, at.y).setVisible(true);
    this.reach(this.armL, this.joints.left, { x: at.x - 20, y: at.y + 6 });
    this.reach(this.armR, this.joints.right, { x: at.x + 20, y: at.y + 6 });
  }

  private hold(kid: Kid, aim: number) {
    const look = HOLDS[kid.weapon];
    const melee = WEAPONS[kid.weapon].type === 'melee';
    const t = Math.min(1, this.sinceAttack / SWING_TIME);
    let turn = aim;
    let back = 0;
    if (melee) turn += t < 1 ? -1.5 + 2.6 * easeOut(t) : -0.75; // wound up over the shoulder, then a wide swing
    else if (kid.weapon === 'tomato') turn += t < 1 ? -1.6 + 1.6 * easeOut(t) : -0.5;
    else back = t < 1 ? (1 - t) * 9 : 0; // recoil

    const { left, right } = this.joints;
    const dir = { x: Math.cos(turn), y: Math.sin(turn) };
    const out = ARM * (kid.weapon === 'bow' ? 1.15 : look.twoHands ? 0.78 : 1) - back;
    const hand = { x: right.x - 4 + dir.x * out, y: right.y + (look.twoHands ? 12 : 2) + dir.y * out };
    this.weapon.setTexture(kid.weapon).setOrigin(...look.grip).setScale(look.scale / SCALE)
      .setRotation(turn + look.tilt).setPosition(hand.x, hand.y)
      .setVisible(kid.weapon !== 'tomato' || t > 0.6 || t < 0.25); // the tomato has just been thrown
    this.reach(this.armR, right, hand);
    if (look.twoHands) {
      // The bow's string hand pulls back; otherwise the second hand sits right behind the first.
      const gap = kid.weapon === 'bow' ? 30 * (t < 1 ? t : 1) + 4 : 15;
      this.reach(this.armL, left, { x: hand.x - dir.x * gap - 2, y: hand.y - dir.y * gap + 5 });
    } else {
      this.reach(this.armL, left, { x: left.x - 16 - Math.sin(this.walk) * 8, y: left.y + 38 });
    }
  }

  /** Point an arm from its shoulder to a hand position, stretching it slightly if needed. */
  private reach(arm: Phaser.GameObjects.Image, from: Vec, to: Vec) {
    const dx = to.x - from.x;
    const dy = to.y - from.y;
    arm.setRotation(Math.atan2(dy, dx)).setScale(Phaser.Math.Clamp(Math.hypot(dx, dy) / ARM, 0.6, 1.7), 1);
  }
}

const easeOut = (t: number) => 1 - (1 - t) ** 3;
const screenAngle = (d: Vec) => Math.atan2((d.x + d.y) * ISO.halfH, (d.x - d.y) * ISO.halfW);
