// Author: Vu Le Minh
// How each place looks: ground colours, the building, the light in every wave and the weather.
import * as Phaser from 'phaser';
import type { BuildingModel } from '../config/models';
import type { PlaceId } from '../config/tuning';
import { COVER, edge } from '../view';

export interface Theme {
  patches: [number, number]; // lighter and darker spots in the field
  field: number; edge: number; grass: number; stripe: number; tuft: number;
  building: BuildingModel;
  sky: [number, number][]; // colour and strength of the light in each wave
  night: number[]; // how bright the lamps look, 0..1
}

const DAY: [number, number][] = [[0xffffff, 0], [0xffe0b0, 0.6], [0xffbf90, 0.65], [0x9aa4e0, 0.7], [0x7480cc, 0.8]];
const NIGHT = [0, 0.25, 0.5, 0.75, 1];

export const THEMES: Record<PlaceId, Theme> = {
  garden: { patches: [0xc4e592, 0x8fc05e], field: 0xa9d478, edge: 0x86b957, grass: 0xb6de83, stripe: 0xadd77a, tuft: 0x7fae4e, building: 'house', sky: DAY, night: NIGHT },
  rain: {
    patches: [0xa6d29c, 0x79aa74], field: 0x8fbf86, edge: 0x6f9f68, grass: 0x9ccb90, stripe: 0x93c388, tuft: 0x6a9a5c, building: 'house',
    sky: [[0xc9d6ea, 0.7], [0xbccbe4, 0.75], [0xaebfdd, 0.8], [0x8f9fcc, 0.8], [0x7583bd, 0.85]], night: [0.3, 0.4, 0.55, 0.8, 1],
  },
  snow: {
    patches: [0xffffff, 0xc6d6e6], field: 0xe4edf5, edge: 0xbfd0e0, grass: 0xf4f8fc, stripe: 0xe9f1f8, tuft: 0xb4c6d8, building: 'house',
    sky: [[0xffffff, 0], [0xffe9d2, 0.6], [0xffcdb8, 0.6], [0xa9b4ea, 0.7], [0x808cd8, 0.75]], night: NIGHT,
  },
  school: { patches: [0xd8e09c, 0xaab868], field: 0xc3cf84, edge: 0xb08f5e, grass: 0xe3c791, stripe: 0xdcbe85, tuft: 0x8fae5a, building: 'schoolhouse', sky: DAY, night: NIGHT },
  sweets: {
    patches: [0xcbeab8, 0x98c688], field: 0xb4dba0, edge: 0xe0a9bd, grass: 0xf9dfe6, stripe: 0xf4d2dc, tuft: 0x86b86f, building: 'sweet-shop',
    sky: [[0xffffff, 0], [0xffe3d0, 0.6], [0xffc4c0, 0.6], [0xb9a4e4, 0.7], [0x8b86d4, 0.75]], night: NIGHT,
  },
  park: { // autumn
    patches: [0xe6d286, 0xbd9f50], field: 0xd3bd6c, edge: 0x9a7440, grass: 0xdfca80, stripe: 0xd6bf72, tuft: 0xa8893c, building: 'kiosk',
    sky: [[0xffcfa0, 0.65], [0xe8a9b8, 0.65], [0xa79be0, 0.7], [0x7f86d2, 0.8], [0x6a73c4, 0.85]], night: [0.4, 0.6, 0.8, 0.95, 1],
  },
};

export function addWeather(scene: Phaser.Scene, place: PlaceId) {
  if (place === 'rain') {
    scene.add.particles(0, edge.top - 30, 'rain', {
      x: { min: 640 - COVER.w / 2, max: 800 + COVER.w / 2 }, speedY: { min: 820, max: 980 }, speedX: -130, rotate: 8, lifespan: 1250, frequency: 10, quantity: 1, alpha: 0.6,
    }).setDepth(705);
  } else if (place === 'snow') {
    scene.add.particles(0, edge.top - 10, 'flake', {
      x: { min: 640 - COVER.w / 2, max: 640 + COVER.w / 2 }, speedY: { min: 45, max: 95 }, speedX: { min: -25, max: 25 }, scale: { min: 0.3, max: 0.95 },
      lifespan: 18000, frequency: 80, quantity: 1, alpha: 0.9, advance: 18000,
    }).setDepth(705);
  } else {
    // The tree lets go of petals in spring and of leaves in autumn.
    const autumn = place === 'park' || place === 'school';
    if (!autumn && place !== 'garden') return;
    for (const key of autumn ? ['leaf-maple-red', 'leaf-maple-orange', 'leaf-ginkgo'] : ['petal']) {
      scene.add.particles(0, 360 - COVER.h / 2, key, {
        x: { min: 640 - COVER.w / 2, max: 900 + COVER.w / 2 }, speedY: { min: 35, max: 70 }, speedX: { min: -65, max: -20 }, rotate: { start: 0, end: 540 },
        scale: autumn ? { min: 0.36, max: 0.6 } : { min: 0.35, max: 0.65 }, lifespan: 24000, frequency: place === 'park' ? 1000 : autumn ? (key === 'leaf-ginkgo' ? 1100 : 3200) : 620, quantity: 1, advance: 24000,
      }).setDepth(705);
    }
  }
}
