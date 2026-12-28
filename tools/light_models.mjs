// Author: Vu Le Minh
// A light copy of the finely made ver02 figures, for games: the same bones, movements and colours,
// far fewer triangles. The copy lies next to the original as <name>-light.glb.
// Usage: node tools/light_models.mjs <triangles> <file.glb> ...
import { statSync } from 'node:fs';
import { Logger, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, resample, simplify, weld } from '@gltf-transform/functions';
import { MeshoptSimplifier } from 'meshoptimizer';

const [most, ...files] = process.argv.slice(2);
await MeshoptSimplifier.ready;
const io = new NodeIO().setLogger(new Logger(Logger.Verbosity.WARN)).registerExtensions(ALL_EXTENSIONS);
const triangles = (doc) => doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).reduce((n, p) => n + p.getIndices().getCount() / 3, 0);
for (const file of files) {
  const doc = await io.read(file);
  doc.setLogger(new Logger(Logger.Verbosity.WARN));
  const before = triangles(doc);
  await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: Number(most) / before, error: 0.004 }), resample(), dedup(), prune({ keepAttributes: true }));
  const out = file.replace(/\.glb$/, '-light.glb');
  await io.write(out, doc);
  console.log(out, before, '->', triangles(doc), 'triangles', Math.round(statSync(out).size / 1024), 'KB');
}
