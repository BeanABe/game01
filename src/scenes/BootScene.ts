// Author: Vu Le Minh
import * as Phaser from 'phaser';
import { decorModel, helperModel, houseModel, parentModel, weaponModel } from '../config/models';
import { TEXT } from '../config/text';
import { DECOR, FORM_IDS, OUTFITS, VISITORS, WEAPON_IDS, type DecorId, type PathId } from '../config/tuning';
import { label, makeTextures } from '../entities/look';
import { ALL_CARDS } from '../cards';
import { cardKey } from '../logic/cards';
import { FIRST_MODELS } from '../three/HomeYard';
import { loadModels } from '../three/models';
import { frame } from '../view';

const HELPERS: PathId[] = ['lamp', 'sprinkler', 'tower', 'cannon'];
/** Drawn from the 3D models by tools/draw_pictures.mjs. */
const FROM_MODELS = [
  ...Object.keys(OUTFITS), ...Object.keys(OUTFITS).map((n) => `face-${n}`), ...FORM_IDS.map((f) => `face-${parentModel(f)}`),
  ...Object.keys(VISITORS), ...['zombie', 'kappa', 'penguin', 'notebook', 'donut', 'chochin'].map((n) => `face-${n}`),
  ...WEAPON_IDS.flatMap((id) => [0, 1, 2, 3].map((l) => weaponModel(id, l))), 'milk',
  ...HELPERS.flatMap((id) => [id, ...[2, 3].flatMap((l) => ([0, 1] as const).map((way) => helperModel(id, l, way)))]),
  ...[0, 1, 2].flatMap((l) => [false, true].map((snowy) => houseModel('house', l, snowy))), 'schoolhouse', 'sweet-shop', 'kiosk',
  'leaf-maple-red', 'leaf-maple-orange', 'leaf-ginkgo', // these sail through the air
  ...(Object.keys(DECOR) as DecorId[]).flatMap((d) => (['garden', 'park', 'school', 'snow'] as const).map((p) => decorModel(d, p))),
];
const DRAWN = ['coin', 'energy', 'wand', 'gift', 'water-balloon'];
const PICTURES = [...FROM_MODELS, ...DRAWN, 'title'];

export class BootScene extends Phaser.Scene {
  constructor() { super('boot'); }

  preload() {
    frame(this);
    label(this, 640, 360, TEXT.loading, 36);
    for (const name of FROM_MODELS) this.load.image(name, `assets/pictures/${name}.webp`);
    for (const name of DRAWN) this.load.image(name, `assets/${name}.png`);
    for (const card of ALL_CARDS) this.load.image(cardKey(card), `assets/cards/${cardKey(card)}.webp`);
    this.load.image('title', 'assets/title.webp');
    this.load.image('card-back', 'assets/cards/back.webp');
    this.load.on('loaderror', (file: { key: string }) => console.warn(`Picture not found: ${file.key}. Using a placeholder.`));
  }

  create() {
    makeTextures(this);
    // The game stays playable even if a picture is missing.
    for (const name of PICTURES) {
      if (!this.textures.exists(name)) this.textures.addImage(name, this.textures.get('missing').getSourceImage() as HTMLImageElement);
    }
    // The house and the kids stand on the first page. If they take too long, the page opens without them.
    const late = new Promise((r) => { setTimeout(r, 12_000); });
    void Promise.race([loadModels(FIRST_MODELS), late]).catch(() => {}).then(() => this.scene.start('title'));
  }
}
