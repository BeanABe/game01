// Author: Vu Le Minh
// A loose thing in the yard that does not move by itself: an arrow in the air, a box of milk.
import { Object3D } from 'three';
import type { Vec } from '../logic/types';
import type { Paint } from './material';
import { discard, spawn } from './models';
import type { Stage } from './Stage';

export class Thing {
  private holder = new Object3D();
  private paint: Paint;

  constructor(stage: Stage, model: string, size: number) {
    const { root, paint } = spawn(model, { line: 0.013 });
    this.paint = paint;
    this.holder.add(root);
    this.holder.scale.setScalar(size);
    this.holder.rotation.order = 'YXZ';
    stage.add(this.holder);
  }

  /** `turn` is the way it looks, `tumble` rolls it forward. */
  put(at: Vec, height: number, turn = 0, tumble = 0) {
    this.holder.position.set(at.x, height, at.y);
    this.holder.rotation.set(tumble, turn, 0);
  }

  /** Where it is, for sparks around it. */
  get at() { return this.holder.position; }

  destroy() { discard(this.holder, this.paint); }
}
