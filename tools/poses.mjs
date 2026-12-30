// Author: Vu Le Minh
// Where the points of a figure go when it moves. Triangles may only be taken away where the shape stays right in these
// poses too; otherwise the clothes below come through a coat as soon as somebody walks.
const POSES = 8, TRIES = 6; // poses that are kept, and moments looked at in every movement

const times = (a, b) => { // column by column, as in glTF
  const out = new Array(16);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) out[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
  return out;
};
const matrix = ([x, y, z], [a, b, c, d], [i, j, k]) => [
  (1 - 2 * (b * b + c * c)) * i, 2 * (a * b + c * d) * i, 2 * (a * c - b * d) * i, 0,
  2 * (a * b - c * d) * j, (1 - 2 * (a * a + c * c)) * j, 2 * (b * c + a * d) * j, 0,
  2 * (a * c + b * d) * k, 2 * (b * c - a * d) * k, (1 - 2 * (a * a + b * b)) * k, 0, x, y, z, 1];

function valueAt(sampler, t) {
  const [keys, values] = [sampler.getInput().getArray(), sampler.getOutput()];
  let i = 0;
  while (i < keys.length - 1 && keys[i + 1] <= t) i++;
  const a = values.getElement(i, []);
  if (i === keys.length - 1 || t <= keys[0] || sampler.getInterpolation() === 'STEP') return a;
  const b = values.getElement(i + 1, []), f = (t - keys[i]) / (keys[i + 1] - keys[i]);
  const way = a.length === 4 && a.reduce((s, v, k) => s + v * b[k], 0) < 0 ? -1 : 1, mix = a.map((v, k) => v + (way * b[k] - v) * f);
  const long = a.length === 4 ? Math.hypot(...mix) : 1;
  return mix.map((v) => v / long);
}

/** For every primitive with bones: the places of its points in the poses that differ most, as [Float32Array, ...]. */
export function poses(doc) {
  const root = doc.getRoot(), out = new Map(), skinned = root.listNodes().filter((n) => n.getMesh() && n.getSkin());
  const above = new Map(root.listNodes().flatMap((n) => n.listChildren().map((c) => [c, n])));
  for (const node of skinned) {
    const joints = node.getSkin().listJoints(), back = node.getSkin().getInverseBindMatrices();
    const bones = (animation, t) => {
      const now = new Map();
      for (const c of animation.listChannels()) { const n = c.getTargetNode(); if (!now.has(n)) now.set(n, {}); now.get(n)[c.getTargetPath()] = valueAt(c.getSampler(), t); }
      const known = new Map();
      const world = (n) => {
        if (!known.has(n)) { const v = now.get(n) ?? {}, own = matrix(v.translation ?? n.getTranslation(), v.rotation ?? n.getRotation(), v.scale ?? n.getScale()); known.set(n, above.has(n) ? times(world(above.get(n)), own) : own); }
        return known.get(n);
      };
      return joints.map((j, i) => times(world(j), back.getElement(i, [])));
    };
    const all = root.listAnimations().flatMap((a) => { const end = Math.max(...a.listSamplers().map((s) => s.getInput().getArray().at(-1))); return Array.from({ length: TRIES }, (_, i) => bones(a, (end * i) / TRIES)); });
    for (const prim of node.getMesh().listPrimitives()) {
      const [place, joint, weight] = ['POSITION', 'JOINTS_0', 'WEIGHTS_0'].map((a) => prim.getAttribute(a)), n = place.getCount();
      const move = (m, step = 1) => {
        const to = new Float32Array(Math.ceil(n / step) * 3);
        for (let i = 0, k = 0; i < n; i += step, k += 3) {
          const [x, y, z] = place.getElement(i, []), js = joint.getElement(i, []), ws = weight.getElement(i, []);
          for (let q = 0; q < 4; q++) if (ws[q]) { const b = m[js[q]]; for (let r = 0; r < 3; r++) to[k + r] += ws[q] * (b[r] * x + b[4 + r] * y + b[8 + r] * z + b[12 + r]); }
        }
        return to;
      };
      // Always take the pose that is furthest from those taken before.
      const rough = all.map((m) => move(m, 23)), far = rough.map(() => Infinity), took = [];
      const apart = (a, b) => a.reduce((s, v, i) => s + (v - b[i]) ** 2, 0);
      for (let next = 0; took.length < Math.min(POSES, all.length);) {
        took.push(next);
        rough.forEach((r, i) => { far[i] = Math.min(far[i], apart(r, rough[next])); });
        next = far.indexOf(Math.max(...far));
        if (far[next] < 1e-6) break;
      }
      if (took.length) out.set(prim, took.map((i) => move(all[i])));
    }
  }
  return out;
}
