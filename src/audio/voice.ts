// Author: Vu Le Minh
// The Japanese shouts of the two kids. The clips live in tools/voices.
import type { KidId } from '../logic/types';
import { audio, bus, isOff } from './engine';
import { VOICES } from './voiceList';

export type Line = (typeof VOICES)[number];
const clips = new Map<string, AudioBuffer>();
const freeAt: Record<KidId, number> = { bean: 0, be: 0 }; // when each kid has finished talking
export const spoken: string[] = []; // for the browser test
let asked = false;

/** Call after the first tap, when the browser allows sound. */
export async function loadVoices() {
  const c = audio();
  if (!c || asked) return;
  asked = true;
  try {
    const pack = (await (await fetch('voices.json')).json()) as Record<string, string>;
    await Promise.all(Object.entries(pack).map(async ([name, data]) => {
      const bytes = Uint8Array.from(atob(data), (ch) => ch.charCodeAt(0));
      clips.set(name, await c.decodeAudioData(bytes.buffer));
    }));
  } catch (e) { console.warn('The voices could not be loaded; the game goes on without them.', e); }
}

/** Say a line. Everyday lines wait politely; important ones cut in. */
export function say(kid: KidId, line: Line, { chance = 1, rest = 0.6, urgent = false, delay = 0 } = {}) {
  const c = audio();
  if (!c || isOff('all') || isOff('voice') || Math.random() > chance) return;
  const clip = clips.get(`${kid}-${line}`);
  if (!clip) { void loadVoices(); return; }
  const now = c.currentTime + delay;
  const other = kid === 'bean' ? 'be' : 'bean';
  if (!urgent && (now < freeAt[kid] || now < freeAt[other] - 0.3)) return;
  const src = c.createBufferSource();
  src.buffer = clip;
  src.connect(bus('voice'));
  src.start(now);
  freeAt[kid] = now + clip.duration + rest;
  spoken.push(`${kid}-${line}`);
  if (spoken.length > 200) spoken.shift();
}
