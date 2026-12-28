// Author: Vu Le Minh
// Loads the packed models and hands out copies ready to be drawn.
import { DoubleSide, InstancedMesh, Matrix4, Mesh, MeshStandardMaterial, Object3D, SkinnedMesh, Vector3, type AnimationClip, type Box3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { patiently } from '../patient';
import { makePaint, type Paint, type PaintOptions } from './material';

interface Model { scene: Object3D; clips: AnimationClip[]; gloss: number; open: boolean; box: Box3 }
const models = new Map<string, Model>();
const coming = new Map<string, Promise<void>>();
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);

async function load(name: string) {
  const file = await patiently(() => loader.loadAsync(`${import.meta.env.BASE_URL}assets/models/${name}.glb`));
  file.scene.updateMatrixWorld(true);
  let gloss = 0;
  let open = false;
  let box!: Box3;
  file.scene.traverse((o) => {
    if (!(o instanceof Mesh)) return;
    const flat = o.material as MeshStandardMaterial;
    gloss = (1 - flat.roughness) / 0.7;
    open = flat.side === DoubleSide;
    flat.dispose();
    if (o instanceof SkinnedMesh) { o.computeBoundingBox(); box = o.boundingBox!.clone(); }
    else { o.geometry.computeBoundingBox(); box = o.geometry.boundingBox!.clone(); }
    box.applyMatrix4(o.matrixWorld);
  });
  models.set(name, { scene: file.scene, clips: file.animations, gloss, open, box });
}

/** Loads what is not here yet. `done` counts files, for a progress bar. */
export async function loadModels(names: Iterable<string>, done: () => void = () => {}) {
  await Promise.all([...new Set(names)].map((n) => {
    if (!coming.has(n)) coming.set(n, load(n).catch((e) => { coming.delete(n); throw e; }));
    return coming.get(n)!.then(done);
  }));
}

function get(name: string): Model {
  const m = models.get(name);
  if (!m) throw new Error(`The model ${name} is not loaded`);
  return m;
}
export const clipsOf = (name: string) => get(name).clips;
export const boxOf = (name: string) => get(name).box;

/** One copy with paint of its own, so it can flash or freeze alone. */
export function spawn(name: string, options: Omit<PaintOptions, 'gloss' | 'open'> = {}): { root: Object3D; paint: Paint } {
  const { scene, gloss, open } = get(name);
  const root = clone(scene);
  const paint = makePaint({ ...options, gloss, open });
  const meshes: Mesh[] = [];
  root.traverse((o) => { if (o instanceof Mesh) meshes.push(o); });
  for (const mesh of meshes) {
    let edge: Mesh;
    if (mesh instanceof SkinnedMesh) {
      edge = new SkinnedMesh(mesh.geometry, paint.line);
      (edge as SkinnedMesh).bind(mesh.skeleton, mesh.bindMatrix);
    } else edge = new Mesh(mesh.geometry, paint.line);
    edge.position.copy(mesh.position);
    edge.quaternion.copy(mesh.quaternion);
    edge.scale.copy(mesh.scale);
    edge.frustumCulled = mesh.frustumCulled = false;
    mesh.material = paint.body;
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.parent!.add(edge);
  }
  return { root, paint };
}

/** Frees what a copy had for itself. The meshes stay for the next one. */
export function discard(root: Object3D, paint?: Paint) {
  root.removeFromParent();
  root.traverse((o) => { if (o instanceof SkinnedMesh) o.skeleton.dispose(); });
  paint?.body.dispose();
  paint?.line.dispose();
}

export interface Spot { x: number; z: number; turn?: number; size?: number }

/** Many copies of one still model, drawn in one go. */
export class Batch {
  readonly root = new Object3D();
  private meshes: InstancedMesh[];
  private paint: Paint;
  private own: Matrix4;

  constructor(name: string, private spots: Spot[], options: Omit<PaintOptions, 'gloss' | 'open'> = {}) {
    const { scene, gloss, open } = get(name);
    let mesh!: Mesh;
    scene.traverse((o) => { if (o instanceof Mesh) mesh = o; });
    this.own = mesh.matrixWorld;
    this.paint = makePaint({ gloss, open, ...options });
    this.meshes = [this.paint.body, this.paint.line].map((m) => new InstancedMesh(mesh.geometry, m, spots.length));
    this.meshes[0].castShadow = this.meshes[0].receiveShadow = true;
    for (const m of this.meshes) { m.frustumCulled = false; this.root.add(m); }
    spots.forEach((_, i) => this.move(i, 0, 0));
  }

  /** Puts copy `i` a little beside its place. */
  move(i: number, dx: number, dz: number, high = 1) {
    const s = this.spots[i];
    const at = new Matrix4().makeRotationY(s.turn ?? 0).scale(new Vector3(s.size ?? 1, (s.size ?? 1) * high, s.size ?? 1)).setPosition(s.x + dx, 0, s.z + dz).multiply(this.own);
    for (const m of this.meshes) { m.setMatrixAt(i, at); m.instanceMatrix.needsUpdate = true; }
  }

  /** All copies at once, as if they grew out of the ground. */
  stretch(high: number) { this.spots.forEach((_, i) => this.move(i, 0, 0, high)); }

  destroy() {
    for (const m of this.meshes) m.dispose();
    discard(this.root, this.paint);
  }
}
