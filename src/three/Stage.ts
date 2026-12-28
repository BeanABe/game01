// Author: Vu Le Minh
// Draws the yard and everyone in it with three.js, on a see-through picture that the 2D game shows
// between the lawn and the hearts, sparks and buttons. One tile is one metre.
import * as Phaser from 'phaser';
import { DirectionalLight, Mesh, Object3D, OrthographicCamera, PlaneGeometry, Scene, ShadowMaterial, Vector3 } from 'three';
import { ISO } from '../entities/iso';
import type { Vec } from '../logic/types';
import { view } from '../view';
import { Canvas3D } from './Canvas3D';
import { Daylight } from './daylight';
import { Decals } from './Decals';
import { Effects, type Point } from './Effects';
import { EYE, SUN } from './material';

/** Screen pixels for a metre along the ground, and for a metre straight up. */
const SCALE = ISO.halfW * Math.SQRT2;
const RISE = Math.asin(ISO.halfH / ISO.halfW);
export const PER_METER = SCALE * Math.cos(RISE);

export class Stage {
  readonly scene = new Scene();
  readonly camera: OrthographicCamera;
  readonly fx: Effects;
  readonly decals: Decals;
  readonly daylight = new Daylight();
  private canvas: Canvas3D;
  private floor: Mesh;
  private sun: DirectionalLight;
  /** The part of the sheet that the picture shows: its middle and how much nearer it is. */
  private lens = { x: 640, y: 360, zoom: 1 };

  constructor(game: Phaser.Scene, depth: number) {
    // The same view as iso.ts: tile (0,0) lies on the screen at (ISO.x, ISO.y).
    this.camera = new OrthographicCamera(-1, 1, 1, -1, 1, 80);
    EYE.set(Math.cos(RISE) * Math.SQRT1_2, Math.sin(RISE), Math.cos(RISE) * Math.SQRT1_2);
    this.camera.position.copy(EYE).multiplyScalar(40);
    this.camera.lookAt(0, 0, 0);
    this.camera.updateMatrixWorld();

    const sun = (this.sun = new DirectionalLight(0xffffff, 1));
    const middle = new Vector3(4, 0, 4);
    sun.target.position.copy(middle);
    sun.castShadow = true;
    Object.assign(sun.shadow.camera, { left: -16, right: 16, top: 13, bottom: -13, near: 1, far: 56 });
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.bias = -0.0008;
    sun.shadow.normalBias = 0.03;
    sun.shadow.radius = 2;
    this.scene.add(sun, sun.target);

    this.floor = new Mesh(new PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new ShadowMaterial({ color: 0x23391a, opacity: 0.3 }));
    this.floor.position.set(4, 0, 4);
    this.floor.receiveShadow = true;
    this.scene.add(this.floor);

    this.fx = new Effects(this.scene);
    this.decals = new Decals(this.scene);
    this.canvas = new Canvas3D(game, depth, this.scene, this.camera, () => sun.position.copy(SUN).multiplyScalar(25).add(middle));
    this.look(640, 360, 1);
    game.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.fx.destroy();
      this.decals.destroy();
      (this.floor.material as ShadowMaterial).dispose();
      this.floor.geometry.dispose();
      sun.shadow.dispose();
    });
  }

  /** Makes the picture as big as the screen; called again when the screen changes. */
  fit() {
    this.canvas.fit();
    this.look(640, 360, 1);
  }

  /** Draws just the part around (x, y) of the sheet, as sharp as ever. The 2D camera has to look there too. */
  look(x: number, y: number, zoom: number) {
    this.lens = { x, y, zoom };
    const [w, h] = [view.w / zoom / 2, view.h / zoom / 2];
    Object.assign(this.camera, { left: (x - w - ISO.x) / SCALE, right: (x + w - ISO.x) / SCALE, top: (ISO.y - y + h) / SCALE, bottom: (ISO.y - y - h) / SCALE });
    this.camera.updateProjectionMatrix();
    this.canvas.image.setPosition(x - w, y - h).setScale(1 / view.k / zoom);
  }

  /** For slow devices: coarser shadows. */
  simplify() {
    const { shadow } = this.sun;
    if (shadow.mapSize.x <= 1024) return;
    shadow.mapSize.set(1024, 1024);
    shadow.map?.dispose();
    shadow.map = null;
  }

  add(o: Object3D) { this.scene.add(o); }

  /** Where a point of the 3D yard is on the screen. */
  toScreen(p: Point): Vec {
    const v = new Vector3(p.x, p.y, p.z).project(this.camera);
    const { x, y, zoom } = this.lens;
    return { x: x + (v.x / 2) * (view.w / zoom), y: y - (v.y / 2) * (view.h / zoom) };
  }
}

