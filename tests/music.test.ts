// Author: Vu Le Minh
import { expect, test } from 'vitest';
import { songs } from '../src/audio/music';

test('every tune fits its chords and has only real notes', () => {
  for (const [name, song] of Object.entries(songs)) {
    expect(song.lead.length, name).toBe(song.chords.length * 8);
    for (const note of song.lead) if (note) expect(note.hz > 150 && note.hz < 1300, `${name} ${note.hz}`).toBe(true);
    for (const c of song.chords) expect([c.bass, c.fifth, ...c.notes].every(Number.isFinite), name).toBe(true);
  }
});
