// Author: Vu Le Minh
// Small original tunes, played note by note. Each token is one eighth: a note, "-" to hold, "." for silence.
import type { PlaceId } from '../config/tuning';
import { audio, bus, isOff, noise, tone } from './engine';

export type SongId = 'title' | PlaceId | 'boss' | 'finalBoss' | 'bonus';
interface Song { bpm: number; lead: string; chords: string; voice: OscillatorType; drums: 'soft' | 'march' | 'drive' | 'none'; volume?: number }

const SONGS: Record<SongId, Song> = {
  title: {
    bpm: 96, voice: 'triangle', drums: 'none', chords: 'C Am F G C Am F C',
    lead: 'E5 - G5 - E5 D5 C5 -  A4 - C5 - E5 - - -  F5 - A5 - G5 F5 E5 -  D5 - - - G4 - - -  E5 - G5 - C6 B5 A5 -  G5 - E5 - C5 - - -  A4 - C5 F5 E5 - D5 -  C5 - - - . . . .',
  },
  garden: {
    bpm: 116, voice: 'triangle', drums: 'soft', chords: 'C C Am G F C G C',
    lead: 'E5 G5 . G5 A5 G5 E5 .  C5 D5 E5 . G5 - - .  A5 . A5 G5 E5 . C5 .  D5 E5 D5 . B4 - - .  F5 A5 . A5 G5 F5 E5 .  E5 G5 . E5 C5 - . .  D5 E5 F5 D5 G5 . B4 .  C5 . E5 . C5 - - .',
  },
  rain: {
    bpm: 98, voice: 'sine', drums: 'soft', chords: 'Am F C G Am F G C',
    lead: 'A4 . C5 . E5 . C5 .  F5 . E5 . C5 - - .  G5 . E5 . C5 . E5 .  D5 - - . B4 . D5 .  A4 . C5 . E5 . A5 .  G5 . F5 . C5 - - .  B4 . D5 . G5 . F5 .  E5 - - - . . . .',
  },
  snow: {
    bpm: 104, voice: 'sine', drums: 'none', chords: 'F C Dm Bb F C Bb F',
    lead: 'C6 . A5 . F5 . A5 .  G5 . E5 . C5 - - .  D5 . F5 . A5 . D6 .  C6 - Bb5 - A5 . G5 .  C6 . A5 . F5 . A5 .  G5 . C6 . E5 - - .  D5 F5 Bb5 . A5 . G5 .  F5 - - - . . . .',
  },
  school: {
    bpm: 126, voice: 'square', drums: 'march', chords: 'G G C D G Em D G', volume: 0.55,
    lead: 'D5 . G5 G5 B5 . G5 .  A5 B5 A5 G5 D5 - . .  E5 . G5 . C6 . B5 .  A5 - . D5 A5 - . .  B5 . B5 A5 G5 . D5 .  E5 . G5 . B4 - . .  A5 . F#5 . D5 E5 F#5 .  G5 . D5 . G5 - . .',
  },
  sweets: {
    bpm: 120, voice: 'triangle', drums: 'soft', chords: 'F Bb C F Dm Gm C F',
    lead: 'C5 F5 . A5 . F5 C5 .  D5 F5 . Bb5 . F5 D5 .  E5 G5 . C6 . Bb5 G5 .  A5 . F5 . C5 - . .  F5 A5 . D6 . A5 F5 .  G5 Bb5 . D6 . Bb5 G5 .  C6 Bb5 A5 G5 E5 . G5 .  F5 . A5 . F5 - . .',
  },
  park: {
    bpm: 110, voice: 'triangle', drums: 'soft', chords: 'Dm Dm Gm A Dm Bb A Dm',
    lead: 'D5 . F5 . A5 . F5 .  G5 F5 E5 . D5 - . .  Bb4 . D5 . G5 . F5 .  E5 - C#5 - A4 - . .  D5 . F5 . A5 . D6 .  C6 . Bb5 . F5 - . .  E5 . G5 . C#5 . E5 .  D5 - - - . . . .',
  },
  boss: {
    bpm: 148, voice: 'square', drums: 'drive', chords: 'Am Am F G Am Am Dm E', volume: 0.6,
    lead: 'A4 . A4 C5 . A4 E5 .  D5 C5 A4 . G4 A4 . .  F4 . A4 C5 . A4 F5 .  E5 D5 B4 . G4 B4 . .  A4 . A4 C5 . A4 A5 .  G5 E5 C5 . A4 C5 . .  D5 . F5 A5 . F5 D5 .  E5 . G#4 . B4 . E5 .',
  },
  finalBoss: {
    bpm: 160, voice: 'square', drums: 'drive', chords: 'Dm Bb C A Dm Bb Gm A', volume: 0.6,
    lead: 'D5 . D5 F5 . D5 A5 .  G5 F5 D5 . Bb4 D5 . .  E5 . E5 G5 . E5 C6 .  A5 . C#5 . E5 . A5 .  D6 . A5 F5 . A5 D5 .  F5 . D5 . Bb4 D5 F5 .  G5 . Bb5 A5 . G5 F5 .  E5 . C#5 . A4 - . .',
  },
  bonus: {
    bpm: 152, voice: 'triangle', drums: 'march', chords: 'C F G C',
    lead: 'C5 E5 G5 C6 G5 E5 G5 .  A5 F5 C5 F5 A5 C6 A5 .  B5 G5 D5 G5 B5 D6 B5 .  C6 G5 E5 G5 C6 . . .',
  },
};

const STEP: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const semis = (name: string) => STEP[name[0]] + (name[1] === '#' ? 1 : name[1] === 'b' ? -1 : 0);
const hertz = (midi: number) => 440 * 2 ** ((midi - 69) / 12);
const parse = (song: Song) => {
  const tokens = song.lead.trim().split(/\s+/);
  const lead = tokens.map((t, i) => {
    if (t === '.' || t === '-') return null;
    let length = 1;
    while (tokens[i + length] === '-') length++;
    return { hz: hertz(semis(t) + 12 * (Number(t.at(-1)) + 1)), length };
  });
  const chords = song.chords.split(' ').map((c) => {
    const root = 36 + semis(c);
    const third = c.endsWith('m') ? 3 : 4;
    return { bass: hertz(root), fifth: hertz(root + 7), notes: [root + 24, root + 24 + third, root + 31].map(hertz) };
  });
  return { ...song, lead, chords };
};
export const songs = Object.fromEntries(Object.entries(SONGS).map(([k, s]) => [k, parse(s)])) as Record<SongId, ReturnType<typeof parse>>;

let current: SongId | null = null;
let paused = false;
let step = 0;
let nextAt = 0;
let timer = 0;

function schedule() {
  const c = audio();
  if (!c || !current || paused || isOff('all') || isOff('music')) { nextAt = 0; return; }
  if (nextAt < c.currentTime) nextAt = c.currentTime + 0.05; // first note, or back from a long sleep
  const song = songs[current];
  const beat = 30 / song.bpm; // an eighth
  const out = bus('music');
  const v = song.volume ?? 1;
  while (nextAt < c.currentTime + 0.3) {
    const i = step % song.lead.length;
    const chord = song.chords[Math.floor(i / 8) % song.chords.length];
    const at = nextAt;
    const note = song.lead[i];
    if (note) tone(note.hz, note.hz, beat * note.length * 0.95 + 0.08, 0.13 * v, { type: song.voice, at, out, attack: 0.012 });
    const k = i % 8;
    if (k === 0 || k === 4) tone(k ? chord.fifth : chord.bass, k ? chord.fifth : chord.bass, beat * 2.6, 0.2, { type: 'triangle', at, out });
    if (song.drums === 'drive' && k % 2 === 0) tone(chord.bass * 2, chord.bass * 2, beat * 0.9, 0.08, { type: 'square', at, out });
    if (k % 2 === 1) for (const hz of chord.notes) tone(hz, hz, beat * 0.9, 0.028, { type: 'triangle', at, out });
    const wait = at - c.currentTime;
    if (song.drums !== 'none') {
      if (k % 4 === 0) tone(120, 45, 0.12, song.drums === 'soft' ? 0.12 : 0.26, { at, out });
      if (k % 4 === 2) noise(2200, 1500, 0.09, song.drums === 'soft' ? 0.05 : 0.14, 'bandpass', wait, 0.8, out);
      if (song.drums !== 'soft' || k % 2) noise(8000, 7000, 0.035, 0.05, 'highpass', wait, 0.7, out);
    }
    step++;
    nextAt += beat;
  }
}

export function playSong(id: SongId | null) {
  if (id === current) return;
  current = id;
  step = 0;
  nextAt = 0;
  if (id && !timer) timer = window.setInterval(schedule, 80);
}
export const pauseMusic = (on: boolean) => { paused = on; };
export const currentSong = () => current;
