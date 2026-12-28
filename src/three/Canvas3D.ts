// Author: Vu Le Minh
// The one see-through surface that three.js draws yards on. The 2D game shows it as a picture.
import * as Phaser from 'phaser';
import { PCFShadowMap, WebGLRenderer, type Camera, type Scene } from 'three';
import { view } from '../view';
import { clock } from './material';

const PICTURE = 'yard-3d';
let renderer: WebGLRenderer | null = null;

export class Canvas3D {
  readonly image: Phaser.GameObjects.Image;

  /** `before` runs right before every picture. */
  constructor(private game: Phaser.Scene, depth: number, scene: Scene, camera: Camera, before: () => void) {
    if (!renderer) {
      renderer = new WebGLRenderer({ alpha: true, antialias: true, powerPreference: 'high-performance' });
      renderer.setPixelRatio(1);
      renderer.setClearColor(0, 0);
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = PCFShadowMap;
    }
    this.image = game.add.image(0, 0, '__DEFAULT').setOrigin(0).setDepth(depth);
    this.fit();
    const draw = () => {
      if (!game.sys.isVisible()) return;
      clock.value = performance.now() / 1000;
      before();
      renderer!.render(scene, camera);
      (this.image.texture.source[0] as unknown as { update(): void }).update();
    };
    game.game.events.on(Phaser.Core.Events.PRE_RENDER, draw);
    game.events.once(Phaser.Scenes.Events.SHUTDOWN, () => game.game.events.off(Phaser.Core.Events.PRE_RENDER, draw));
  }

  /** Makes the picture as big as the screen; called again when the screen changes. */
  fit() {
    const [w, h] = [Math.round(view.w * view.k), Math.round(view.h * view.k)];
    renderer!.setSize(w, h, false);
    const { textures } = this.game;
    this.image.setTexture('__DEFAULT');
    if (textures.exists(PICTURE)) textures.remove(PICTURE);
    textures.create(PICTURE, renderer!.domElement as never, w, h)!.add('__BASE', 0, 0, 0, w, h);
    this.image.setTexture(PICTURE).setPosition(640 - view.w / 2, 360 - view.h / 2).setScale(1 / view.k);
  }
}
