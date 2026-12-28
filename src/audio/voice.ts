// Author: Vu Le Minh
// The Japanese shouts of the family. The clips live in tools/voices.
import type { ParentId } from '../config/tuning';
import { patiently } from '../patient';
import type { KidId } from '../logic/types';
import { audio, bus, context, hush, isOff } from './engine';
import { PARENT_VOICES, VOICES } from './voiceList';

export type Line = (typeof VOICES)[number];
export type ParentLine = (typeof PARENT_VOICES)[number];
type Speaker = KidId | ParentId;
const clips = new Map<string, AudioBuffer>();
const freeAt: Record<Speaker, number> = { bean: 0, be: 0, dad: 0, mom: 0, sir: 0, miss: 0 }; // when each one has finished talking
export const spoken: string[] = []; // for the browser test
let loading: Promise<void> | null = null;
let hello: { src: AudioBufferSourceNode; loud: GainNode } | null = null; // the last greeting on the first page
const greeted = new Set<KidId>(); // once is enough: a hello at every touch would be noisy
let guest: KidId | null = null; // the pointer is on this kid

/** Call after the first tap, when the browser allows sound. */
export function loadVoices(): Promise<void> {
  const c = context();
  return c ? (loading ??= unpack(c)) : Promise.resolve();
}
async function unpack(c: AudioContext) {
  try {
    const pack = await patiently(async () => (await (await fetch('voices.json')).json()) as Record<string, string>);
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
  if (who !== 'bean' && who !== 'be') hush(delay + clip.duration);
  freeAt[who] = now + clip.duration + rest;
  spoken.push(`${who}-${line}`);
  if (spoken.length > 200) spoken.shift();
}

/** How long a line takes, in seconds. */
export const lengthOf = (who: Speaker, line: Line | ParentLine) => clips.get(`${who}-${line}`)?.duration ?? 2.4;

/**
 * On the first page: this kid says hello, once until the page is loaded again, or nobody is pointed at. Browsers stay silent until the first tap,
 * so a kid who could not speak yet does so as soon as sound is possible.
 */
export async function greet(kid: KidId | null) {
  guest = kid;
  if (!kid) return;
  const c = context();
  if (!c) return;
  await Promise.all([loadVoices(), c.resume()]);
  const clip = clips.get(`${kid}-hi`);
  if (guest !== kid || !clip || isOff('all') || isOff('voice')) return;
  if (greeted.has(kid)) return;
  greeted.add(kid);
  if (hello) { hello.loud.gain.setTargetAtTime(0, c.currentTime, 0.04); hello.src.stop(c.currentTime + 0.25); }
  const [src, loud] = [c.createBufferSource(), c.createGain()];
  src.buffer = clip;
  src.connect(loud).connect(bus('voice'));
  src.start();
  hush(clip.duration);
  hello = { src, loud };
  freeAt[kid] = c.currentTime + clip.duration + 0.4;
  spoken.push(`${kid}-hi`);
}
