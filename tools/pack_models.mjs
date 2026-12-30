// Author: Vu Le Minh
// Makes the 3D models small enough for the web: paints the palette into the vertices, removes
// triangles too small to see in the game, and packs the numbers tightly. A model that has a finer
// second version (ver02) is packed from its light copy, see light_models.mjs, or if it moves from the full one,
// so that its clothes stay whole in every pose, see poses.mjs. The name stays the same.
// Usage: npm run pack-models [-- name ...]     Reads art3d/glb, writes public/assets/models.
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { Logger, NodeIO } from '@gltf-transform/core';
import { EXTMeshoptCompression, EXTTextureWebP, KHRMeshQuantization } from '@gltf-transform/extensions';
import { compactPrimitive, dedup, prune, quantize, reorder, resample, simplify, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import { poses } from './poses.mjs';

const FROM = 'art3d';
const TO = 'public/assets/models';
const FOR_PICTURES = 'art3d/fine'; // finer copies that only draw_pictures.mjs uses
const CARDS = 'public/assets/cards'; // reward cards keep their own picture
const CELLS = 64; // the palette is a square of this many colours a side
const DETAIL = { characters: 0.0022, monsters: 0.0025, weapons: 0.004, helpers: 0.0025, buildings: 0.0009, decor: 0.0022, fence: 0.003, roads: 0.003, plants: 0.004 };
/** For ver02: how far a surface may move, as a share of the size of the model, and the most triangles. */
const FINER = { characters: [0.0016, 16000], monsters: [0.0016, 20000], weapons: [0.0045, 3000], helpers: [0.0032, 7000], buildings: [0.0012, 52000], decor: [0.003, 24000], fence: [0.0035, 2600], plants: [0.007, 1000] };
/** Models without a first version, from the shared library: group, share of movement, most triangles, how rough, and the movements the game uses. */
const LIBRARY = process.env.MODEL_LIBRARY ?? 'D:/SOURCES/3DChars_GAME';
const PEOPLE = ['npcs', 0.0016, 16000, 1, ['idle', 'walk', 'wave', 'cheer']];
const NEWCOMERS = {
  ...Object.fromEntries(['boy', 'girl', 'grandma', 'worker', 'police', 'guard', 'shopper', 'farmer'].map((n) => [n, PEOPLE])),
  'police-car': ['vehicles', 0.0028, 14000, 0.55, ['drive']],
  // Their many faces are thin and lie close together, so little may move.
  min: ['mascots', 0.0007, 60000, 0.7, ['idle', 'wave', 'play', 'laugh']], mico: ['mascots', 0.0007, 60000, 0.6, ['idle', 'wave', 'hum', 'laugh']],
  ...Object.fromEntries([4, 5, 6, 8, 9].map((n) => [`stall-${n}`, ['stalls', 0.0022, 20000, 1, []]])),
};
const [COLOR, NORMAL, MOVED] = [0.15, 0.008, 1.5], PATTERNS = 0.4; // PATTERNS: COLOR for the townspeople, whose clothes have dots and stripes; how much a change of colour, of the light on it, or of the shape in one of its poses counts beside a change of shape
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
mkdirSync(FOR_PICTURES, { recursive: true });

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
/** The window of the ice cream shop has a thin line. Only panes without one light up at night (see glowing() in material.ts). */
function clearPanes(doc) {
  for (const p of doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives())) {
    const color = p.getAttribute('COLOR_0');
    for (let i = 0; i < color.getCount(); i++) {
      const [r, g, b, a] = color.getElement(i, []);
      if (a < 0.55 && b > 0.66 && g > 0.74 * b && g < 0.995 * b && b - r > 0.045) color.setElement(i, [r, g, b, 0]);
    }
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
  const [full, light] = ['', '-light'].map((end) => `${FROM}/${m.glb.replace(/\.glb$/, `-ver02${end}.glb`)}`);
  if (existsSync(light)) {
    await packFiner(`${TO}/${name}`, m, /^(characters|monsters)$/.test(m.category) ? full : light, ...FINER[m.category]);
    if (FINE.test(name)) await packFiner(`${TO}/${name}-fine`, m, full, 0.0006, 45000);
    await packFiner(`${FOR_PICTURES}/${name}`, m, /^(characters|monsters|weapons)$/.test(m.category) ? full : light, 0.0005, 60000);
    continue;
  }
  const copies = FINE.test(name) ? [[name, DETAIL[m.category]], [`${name}-fine`, 0.0003]] : [[name, DETAIL[m.category]]];
  for (const [file, error] of copies) await pack(file, m, error);
}

for (const [name, [group, error, most, rough, moves]] of Object.entries(NEWCOMERS)) {
  const from = `${LIBRARY}/glb/${group}/${name}-ver02${group === 'npcs' ? '' : '-light'}.glb`;
  if ((only.length && !only.includes(name)) || !existsSync(from)) continue;
  await packFiner(`${TO}/${name}`, { category: group, glb: from }, from, error, most, rough, moves);
}

/** Takes triangles away where neither the shape nor the painted colours need them. */
function thin(doc, error, most, paint = COLOR) {
  const moved = poses(doc);
  for (const prim of doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives())) {
    const [place, normal, color] = ['POSITION', 'NORMAL', 'COLOR_0'].map((a) => prim.getAttribute(a));
    const n = place.getCount(), points = new Float32Array(n * 3), there = moved.get(prim) ?? [], wide = 6 + 3 * there.length, looks = new Float32Array(n * wide);
    for (let i = 0; i < n; i++) {
      points.set(place.getElement(i, []), i * 3);
      looks.set(color.getElement(i, []).slice(0, 3), i * wide); // as the eye sees it
      looks.set(normal.getElement(i, []), i * wide + 3);
      there.forEach((to, k) => { for (let r = 0; r < 3; r++) looks[i * wide + 6 + k * 3 + r] = to[i * 3 + r]; });
    }
    const size = MeshoptSimplifier.getScale(points, 3);
    const all = new Uint32Array(prim.getIndices().getArray());
    let indices = all;
    const weights = [paint, paint, paint, NORMAL, NORMAL, NORMAL, ...there.flatMap(() => [MOVED / size, MOVED / size, MOVED / size])];
    for (let e = error; ; e *= 1.2) {
      [indices] = MeshoptSimplifier.simplifyWithAttributes(all, points, 3, looks, wide, weights, null, 0, e);
      if (indices.length / 3 <= most || e > 0.06) break;
    }
    prim.setIndices(doc.createAccessor().setType('SCALAR').setArray(indices).setBuffer(prim.getIndices().getBuffer()));
    compactPrimitive(prim);
  }
}

async function packFiner(to, m, from, error, most, rough, moves) {
  const doc = await io.read(from);
  doc.setLogger(quiet);
  const before = triangles(doc);
  // How much it shines is written only in the first version.
  rough ??= (await io.read(`${FROM}/${m.glb}`)).getRoot().listMaterials()[0].getRoughnessFactor();
  for (const material of doc.getRoot().listMaterials()) material.setRoughnessFactor(rough);
  if (moves) for (const a of doc.getRoot().listAnimations()) if (!moves.includes(a.getName())) a.dispose();
  paint(doc);
  if (m.category === 'plants') stiffen(doc);
  if (/kiosk/.test(m.glb)) clearPanes(doc);
  await doc.transform(weld());
  thin(doc, error, most, m.category === 'npcs' ? PATTERNS : COLOR);
  await doc.transform(resample(), dedup(), prune(), reorder({ encoder: MeshoptEncoder }), quantize({ quantizePosition: 14, quantizeNormal: 8, quantizeColor: 8 }));
  await write(`${to}.glb`, doc, to.startsWith(TO) ? m.category : 'for pictures', before);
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
