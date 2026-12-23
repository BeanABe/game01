// Author: Vu Le Minh
// The Japanese shouts of the family. The clips live in tools/voices.
import type { ParentId } from '../config/tuning';
import type { KidId } from '../logic/types';
import { audio, bus, isOff } from './engine';
import { PARENT_VOICES, VOICES } from './voiceList';

export type Line = (typeof VOICES)[number];
export type ParentLine = (typeof PARENT_VOICES)[number];
type Speaker = KidId | ParentId;
const clips = new Map<string, AudioBuffer>();
const freeAt: Record<Speaker, number> = { bean: 0, be: 0, dad: 0, mom: 0 }; // when each one has finished talking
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

interface How { chance?: number; rest?: number; urgent?: boolean; delay?: number }

/** Say a line. Everyday lines wait politely; important ones cut in. */
export function say(kid: KidId, line: Line, how?: How): void;
export function say(parent: ParentId, line: ParentLine, how?: How): void;
export function say(who: Speaker, line: Line | ParentLine, { chance = 1, rest = 0.6, urgent = false, delay = 0 }: How = {}) {
  const c = audio();
  if (!c || isOff('all') || isOff('voice') || Math.random() > chance) return;
  const clip = clips.get(`${who}-${line}`);
  if (!clip) { void loadVoices(); return; }
  const now = c.currentTime + delay;
  const others = Math.max(...Object.entries(freeAt).map(([id, t]) => (id === who ? 0 : t)));
  if (!urgent && (now < freeAt[who] || now < others - 0.3)) return;
  const src = c.createBufferSource();
  src.buffer = clip;
  src.connect(bus('voice'));
  src.start(now);
  freeAt[who] = now + clip.duration + rest;
  spoken.push(`${who}-${line}`);
  if (spoken.length > 200) spoken.shift();
}
