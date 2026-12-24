// Test area: shot F of the reference footage, built from Blender assets (tools/blender/shot_f.py).
import * as THREE from 'three';
import { worldBegin, worldFinish, kit } from './world.js';
import { loadKit, AMBIENT } from './assets.js';

const LAMP = [6.935, 3.29, -7.5], WALL = -7.5; // wall light, in game axes (z = -Blender y)
export const REF = { pos: [0, 1.6, 0], yaw: -Math.asin(0.682), fov: 60.03 }; // the camera of the reference frame
export function glow(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), im = g.createImageData(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const v = Math.max(0, Math.min(1, draw((x + .5) / w, (y + .5) / h))); im.data.set([255, 255, 255, 255].map((k, i) => i < 3 ? v * 255 : 255), (y * w + x) * 4); }
  g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); return t; }
const ss = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };

export const makeFan = () => glow(128, 128, (u, v) => { const a = Math.abs(u - .5) * 2, e = .05 + v * .95; return (1 - ss(e * .62, e, a)) * (1 - ss(.35, 1, v)) * ss(0, .015, v) * (.72 + .28 * Math.pow(1 - v, 4)); });
// beam on the wall: a soft additive fan under the lamp, plus a small halo
export function wallBeam(scene) {
  const add = (w, h, x, y, z, tex, col, order = 2) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(...col), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false })); m.position.set(x, y, z); m.renderOrder = order; scene.add(m); return m; };
  add(7.0, 3.3, LAMP[0], LAMP[1] - 1.66, WALL + .03, makeFan(), [0.088, 0.092, 0.024]);
  add(.6, .6, LAMP[0], LAMP[1] - .08, WALL + .17, glow(64, 64, (u, v) => Math.pow(Math.max(0, 1 - Math.hypot(u - .5, v - .5) * 2), 2.2)), [0.55, 0.42, 0.08], 3);
  return add;
}

export async function buildYard(scene, textures) {
  worldBegin(textures); const W = worldFinish(scene), phys = W.phys;
  const k = await loadKit(new URL('../assets/yard/yard.glb', import.meta.url).href, true); scene.add(k.scene);
  AMBIENT.uSide.value.set(0.036, 0.051, 0.058); AMBIENT.uUp.value.set(0.044, 0.044, 0.036);
  wallBeam(scene);
  // simple collision boxes
  const box = (x0, z0, x1, z1, y1, y0 = 0) => phys.add((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, 0, y0, y1, 'yard');
  phys.base = (x) => x < 3.36 ? 0.05 : 0;
  box(-8, -15, 10.36, WALL, 9); box(10.36, -8.2, 20, WALL - .06, 3.2); box(19, -8, 20, 6, 3.2); box(-8, 5, 20, 6, 3.2); box(-7, -8, -6, 6, 4.2);
  box(3.25, WALL, 3.4, -4.93, 1.7); box(7.4, -7.3, 11.3, -5.75, 1.2); box(4.45, -7.3, 5.5, -6.4, .15); box(4.8, -6.85, 5.3, -6.4, .56);
  const [c, g] = [document.createElement('canvas')].map(c => { c.width = c.height = 60; return [c, c.getContext('2d')]; })[0];
  g.fillStyle = '#55535a'; g.fillRect(20, 20, 26, 16); g.fillStyle = '#7a6a58'; g.fillRect(20, 20, 9, 16); c.OX = 26; c.OZ = 30;
  return { ...W, chunks: null, zones: [{ x0: -99, x1: 99, z0: -99, z1: 99, name: 'The Yard' }], blocks: [], mapCanvas: c, labels: [], spawn: { x: 0, z: 0, yaw: REF.yaw }, study: true, raw: true };
}
