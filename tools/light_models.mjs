// Author: Vu Le Minh
// A light copy of the finely made ver02 figures, for games: the same bones, movements and colours,
// far fewer triangles. The copy lies next to the original as <name>-light.glb.
// Usage: node tools/light_models.mjs <triangles> <file.glb> ...
// SEEN=1 first takes away what no one can ever see (the inside of walls, the undersides of roof tiles).
// It is meant for buildings and other things that stand still: a moving figure could show those places.
import { statSync } from 'node:fs';
import { Logger, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { compactPrimitive, dedup, prune, resample, weld } from '@gltf-transform/functions';
import { MeshoptSimplifier } from 'meshoptimizer';

const [most, ...files] = process.argv.slice(2);
await MeshoptSimplifier.ready;
const io = new NodeIO().setLogger(new Logger(Logger.Verbosity.WARN)).registerExtensions(ALL_EXTENSIONS);
const triangles = (doc) => doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).reduce((n, p) => n + p.getIndices().getCount() / 3, 0);

// Fewer triangles where shape and painted colours are even; stripes and freckles keep theirs.
function simplify(doc, ratio, error) {
  for (const prim of doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives())) {
    const place = prim.getAttribute('POSITION'), paint = prim.getAttribute('COLOR_0'), index = prim.getIndices();
    const n = place.getCount(), points = new Float32Array(n * 3), looks = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      points.set(place.getElement(i, []), i * 3);
      if (paint) looks.set(paint.getElement(i, []).slice(0, 3).map((v) => Math.sqrt(Math.max(v, 0))), i * 3);
    }
    const target = Math.max(3, Math.floor((index.getCount() * ratio) / 3) * 3);
    const [indices] = MeshoptSimplifier.simplifyWithAttributes(new Uint32Array(index.getArray()), points, 3, looks, 3, [COLOR, COLOR, COLOR], null, target, error);
    prim.setIndices(doc.createAccessor().setType('SCALAR').setArray(indices).setBuffer(index.getBuffer()));
    compactPrimitive(prim);
  }
}

// Draws the model from many sides, without colours, and keeps the triangles that show up in any of the drawings.
function onlySeen(doc, views = 48, size = 1500) {
  const parts = doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).map((prim) => {
    const place = prim.getAttribute('POSITION'), n = place.getCount(), points = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) points.set(place.getElement(i, []), i * 3);
    const index = new Uint32Array(prim.getIndices().getArray());
    return { prim, points, index, n, seen: new Uint8Array(index.length / 3) };
  });
  const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
  for (const { points } of parts) for (let i = 0; i < points.length; i++) { lo[i % 3] = Math.min(lo[i % 3], points[i]); hi[i % 3] = Math.max(hi[i % 3], points[i]); }
  const mid = lo.map((v, k) => (v + hi[k]) / 2), scale = (size - 4) / Math.hypot(...lo.map((v, k) => hi[k] - v));
  const depth = new Float32Array(size * size), who = new Int32Array(size * size);
  for (let v = 0; v < views; v++) {
    const up = 1 - (1.35 * (v + 0.5)) / views, turn = v * 2.39996, flat = Math.sqrt(1 - up * up); // from straight above to a little below
    const d = [flat * Math.cos(turn), up, flat * Math.sin(turn)], a = [-Math.sin(turn), 0, Math.cos(turn)];
    const b = [a[1] * d[2] - a[2] * d[1], a[2] * d[0] - a[0] * d[2], a[0] * d[1] - a[1] * d[0]];
    depth.fill(-Infinity);
    who.fill(-1);
    let first = 0;
    for (const { points, index, n } of parts) {
      const at = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) {
        const x = points[i * 3] - mid[0], y = points[i * 3 + 1] - mid[1], z = points[i * 3 + 2] - mid[2];
        at[i * 3] = (x * a[0] + y * a[1] + z * a[2]) * scale + size / 2;
        at[i * 3 + 1] = (x * b[0] + y * b[1] + z * b[2]) * scale + size / 2;
        at[i * 3 + 2] = x * d[0] + y * d[1] + z * d[2];
      }
      for (let t = 0; t < index.length; t += 3) {
        const p = index[t] * 3, q = index[t + 1] * 3, r = index[t + 2] * 3;
        const px = at[p], py = at[p + 1], qx = at[q], qy = at[q + 1], rx = at[r], ry = at[r + 1];
        const area = (qx - px) * (ry - py) - (qy - py) * (rx - px);
        if (area === 0) continue;
        const right = Math.floor(Math.max(px, qx, rx)), top = Math.floor(Math.max(py, qy, ry));
        for (let y = Math.ceil(Math.min(py, qy, ry)); y <= top; y++) {
          for (let x = Math.ceil(Math.min(px, qx, rx)); x <= right; x++) {
            const g = ((x - px) * (ry - py) - (y - py) * (rx - px)) / area, h = ((qx - px) * (y - py) - (qy - py) * (x - px)) / area;
            if (g < 0 || h < 0 || g + h > 1) continue;
            const deep = at[p + 2] + g * (at[q + 2] - at[p + 2]) + h * (at[r + 2] - at[p + 2]), cell = y * size + x;
            if (deep > depth[cell]) { depth[cell] = deep; who[cell] = first + t / 3; }
          }
        }
      }
      first += index.length / 3;
    }
    for (let i = 0; i < who.length; i++) {
      let t = who[i];
      if (t < 0) continue;
      for (const part of parts) { if (t < part.seen.length) { part.seen[t] = 1; break; } t -= part.seen.length; }
    }
  }
  for (const { prim, index, n, seen } of parts) {
    const near = new Uint8Array(n); // neighbours stay too, so that no thin gap opens at an edge
    seen.forEach((yes, t) => { if (yes) near[index[t * 3]] = near[index[t * 3 + 1]] = near[index[t * 3 + 2]] = 1; });
    const kept = index.filter((_, i) => { const t = i - (i % 3); return near[index[t]] || near[index[t + 1]] || near[index[t + 2]]; });
    prim.setIndices(doc.createAccessor().setType('SCALAR').setArray(kept).setBuffer(prim.getIndices().getBuffer()));
    compactPrimitive(prim);
  }
}

const COLOR = Number(process.env.COLOR ?? 0.2); // how much a change of colour counts beside a change of shape
for (const file of files) {
  const doc = await io.read(file);
  doc.setLogger(new Logger(Logger.Verbosity.WARN));
  const before = triangles(doc);
  await doc.transform(weld());
  if (process.env.SEEN) onlySeen(doc);
  const shown = triangles(doc);
  for (const error of [0.004, 0.012, 0.03, 0.08]) { // many small parts need a freer hand
    if (triangles(doc) > most * 1.05) simplify(doc, Number(most) / triangles(doc), error);
  }
  await doc.transform(resample(), dedup(), prune({ keepAttributes: true }));
  const out = file.replace(/\.glb$/, '-light.glb');
  await io.write(out, doc);
  console.log(out, before, shown < before * 0.99 ? `(${shown} can be seen)` : '', '->', triangles(doc), 'triangles', Math.round(statSync(out).size / 1024), 'KB');
}
