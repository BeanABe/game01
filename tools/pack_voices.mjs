// Author: Vu Le Minh
// Packs tools/voices/*.mp3 into public/voices.json. One JSON file, because download managers grab loose mp3 files.
// To use your own recordings, replace files in tools/voices and run: npm run pack-voices
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';

const dir = new URL('./voices/', import.meta.url);
const clips = Object.fromEntries(readdirSync(dir).filter((f) => f.endsWith('.mp3')).map((f) => [f.slice(0, -4), readFileSync(new URL(f, dir)).toString('base64')]));
writeFileSync(new URL('../public/voices.json', import.meta.url), JSON.stringify(clips));
console.log(`${Object.keys(clips).length} voice clips packed`);
