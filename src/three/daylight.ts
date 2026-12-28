// Author: Vu Le Minh
// The hour of the day: a high sun in the morning, a low golden one in the afternoon, then the moon.
// Wave after wave the light glides on; lamps wake up when it gets dark.
import { Color, MathUtils, Vector3 } from 'three';
import { day, lights, SUN } from './material';

interface Hour { sun: Color; shade: Color; night: number; from: Vector3 }

/** Where the light comes from in the five waves. The last two are moonlight from the other side. */
const FROM = [[-0.5, 1.05, 0.85], [-0.66, 0.86, 0.84], [-0.86, 0.6, 0.72], [0.2, 0.9, 1.0], [0.34, 0.9, 0.92]].map(([x, y, z]) => new Vector3(x, y, z).normalize());

/** `veil` is the colour laid over the lawn and its strength, 0..1. Figures get it warmer in the sun and cooler in the shade. */
function hour(veil: readonly [number, number], night: number, wave: number): Hour {
  const flat = new Color(1, 1, 1).lerp(new Color().setHex(veil[0], ''), veil[1]); // as on the screen
  const warm = MathUtils.clamp((flat.r - flat.b) * 2.4, 0, 1);
  const cold = MathUtils.clamp((flat.b - flat.r) * 2.4, 0, 1);
  const sun = new Color(flat.r * (1 + 0.08 * warm), flat.g * (1 + 0.03 * warm), flat.b * (1 - 0.05 * warm + 0.06 * cold));
  const shade = new Color(flat.r * (1 - 0.06 * warm + 0.08 * cold), flat.g * (1 - 0.04 * warm + 0.08 * cold), Math.min(1.05, flat.b * (1 + 0.12 * warm + 0.08 * cold))); // faces must stay easy to see at night
  return { sun: sun.convertSRGBToLinear(), shade: shade.convertSRGBToLinear(), night, from: FROM[wave % FROM.length] };
}

export class Daylight {
  private goal: Hour | null = null;

  constructor() {
    lights.color.value.forEach((c) => c.setRGB(0, 0, 0));
    this.set([0xffffff, 0], 0, 0);
  }

  /** The first hour is there at once; later ones come slowly. */
  set(veil: readonly [number, number], night: number, wave: number, now = !this.goal) {
    this.goal = hour(veil, night, wave);
    if (now) this.glide(1);
  }

  update(dt: number) { this.glide(1 - Math.exp(-dt * 1.6)); }

  private glide(k: number) {
    const { sun, shade, night, from } = this.goal!;
    day.sun.value.lerp(sun, k);
    day.shade.value.lerp(shade, k);
    day.night.value += (night - day.night.value) * k;
    SUN.lerp(from, k).normalize();
  }
}
