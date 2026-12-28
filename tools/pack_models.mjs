// Author: Vu Le Minh
// Makes the 3D models small enough for the web: paints the palette into the vertices, removes
// triangles too small to see in the game, and packs the numbers tightly.
// Usage: npm run pack-models [-- name ...]     Reads art3d/glb, writes public/assets/models.
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { Logger, NodeIO } from '@gltf-transform/core';
import { EXTMeshoptCompression, EXTTextureWebP, KHRMeshQuantization } from '@gltf-transform/extensions';
import { dedup, prune, quantize, reorder, resample, simplify, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';

const FROM = 'art3d';
const TO = 'public/assets/models';
const CARDS = 'public/assets/cards'; // reward cards keep their own picture
const CELLS = 64; // the palette is a square of this many colours a side
const DETAIL = { characters: 0.0022, monsters: 0.0025, weapons: 0.004, helpers: 0.0025, buildings: 0.0009, decor: 0.0022, fence: 0.003, roads: 0.003, plants: 0.004 };
const FINE = /^be(an)?-\d$/; // the kids stand close to the viewer on the first page: a second, finer copy for that
const LEFT_OUT = /^(ground|ground-snow|lawn|autumn-ground|house-star|sakura|stepping-stones|stepping-stones-snow|road-.*)$/; // the game draws its own lawn and road, and has trees for every season

const { models } = JSON.parse(readFileSync(`${FROM}/catalog.json`, 'utf8'));
const palette = JSON.parse(readFileSync(`${FROM}/palette.json`, 'utf8')).map((c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16) / 255));
const linear = (v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
const srgb = (v) => (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055);

await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const quiet = new Logger(Logger.Verbosity.WARN);
const io = new NodeIO().setLogger(quiet).registerExtensions([EXTMeshoptCompression, EXTTextureWebP, KHRMeshQuantization]).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
mkdirSync(TO, { recursive: true });
mkdirSync(CARDS, { recursive: true });

/** One colour per corner instead of a picture: the palette colour, darkened where the model says so. Alpha keeps the outline. */
function paint(doc) {
  for (const mesh of doc.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
    const [uv, shade] = [p.getAttribute('TEXCOORD_0'), p.getAttribute('COLOR_0')];
    const out = new Uint8Array(uv.getCount() * 4);
    for (let i = 0; i < uv.getCount(); i++) {
      const [u, v] = uv.getElement(i, []);
      const color = palette[Math.floor(v * CELLS) * CELLS + Math.floor(u * CELLS)];
      if (!color) throw new Error(`no colour at ${u}, ${v}`);
      const s = shade.getElement(i, []);
      for (let k = 0; k < 3; k++) out[i * 4 + k] = Math.round(srgb(linear(color[k]) * s[k]) * 255);
      out[i * 4 + 3] = Math.round(s[3] * 255);
    }
    p.setAttribute('COLOR_0', doc.createAccessor().setType('VEC4').setArray(out).setNormalized(true).setBuffer(uv.getBuffer()));
    p.setAttribute('TEXCOORD_0', null);
    p.getMaterial().setBaseColorTexture(null);
  }
}
/** Plants are drawn many at a time and sway in the shader, so they need no bones. */
function stiffen(doc) {
  const root = doc.getRoot();
  for (const n of root.listNodes()) if (n.getMesh()) n.setSkin(null);
  for (const p of root.listMeshes().flatMap((m) => m.listPrimitives())) p.setAttribute('JOINTS_0', null).setAttribute('WEIGHTS_0', null);
  for (const x of [...root.listAnimations(), ...root.listSkins()]) x.dispose();
}
const triangles = (doc) => doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).reduce((n, p) => n + p.getIndices().getCount() / 3, 0);

async function write(path, doc, category, before) {
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
  await io.write(path, doc);
  const t = (totals[category] ??= { models: 0, before: 0, after: 0, KB: 0 });
  t.models++; t.before += before; t.after += triangles(doc); t.KB += Math.round(statSync(path).size / 1024);
}

const only = process.argv.slice(2);
const totals = {};
for (const [name, m] of Object.entries(models)) {
  if (LEFT_OUT.test(name) || (only.length && !only.includes(name))) continue;
  const copies = FINE.test(name) ? [[name, DETAIL[m.category]], [`${name}-fine`, 0.0003]] : [[name, DETAIL[m.category]]];
  for (const [file, error] of copies) await pack(file, m, error);
}

async function pack(name, m, error) {
  const doc = await io.read(`${FROM}/${m.glb}`);
  doc.setLogger(quiet);
  const before = triangles(doc);
  if (m.category === 'cards') {
    await doc.transform(weld(), dedup(), prune({ keepAttributes: true }), reorder({ encoder: MeshoptEncoder }), quantize({ quantizePosition: 14, quantizeNormal: 8, quantizeTexcoord: 14, quantizeColor: 8 }));
    await write(`${CARDS}/${name.slice(5)}.glb`, doc, m.category, before);
    return;
  }
  paint(doc);
  if (m.category === 'plants') stiffen(doc);
  await doc.transform(
    weld(), simplify({ simplifier: MeshoptSimplifier, ratio: 0, error }), resample(), dedup(), prune(),
    reorder({ encoder: MeshoptEncoder }), quantize({ quantizePosition: 14, quantizeNormal: 8, quantizeColor: 8 }),
  );
  await write(`${TO}/${name}.glb`, doc, m.category, before);
}
// The small pictures of the cards for the sticker book.
if (existsSync(`${FROM}/cards`)) for (const f of readdirSync(`${FROM}/cards`)) if (f.endsWith('.webp')) copyFileSync(`${FROM}/cards/${f}`, `${CARDS}/${f}`);
console.table(totals);
