// Boats on the water: some go round on long loops, some lie at their moorings. All modelled in tools/blender/boats.py, bow towards +x.
import * as THREE from 'three';
import { path, bend, glows } from './life.js';
import { loadKit } from './assets.js';
import LAMPS from './data/boats.js';
const P = Math.PI, C = { r: [1.1, .75, .10, .06], g: [1.1, .10, .62, .26], w: [1.5, .62, .54, .40], a: [2.8, .34, .20, .06], p: [3.4, .20, .18, .13], b: [1.3, .10, .20, .72], f: [0, 0, 0, 0] };
export const SIZE = { boat: [9.4, 2.8], riverbus: [25, 7.2], tug: [16, 5.3], bargeA: [24, 6.7], bargeB: [24, 6.7], narrowA: [17, 2.3], narrowB: [17, 2.3], houseboat: [22, 5.2], launch: [9, 2.9], pontoon: [14, 3.4], buoy: [2, 2], belfast: [187, 19.4] };
export const fleetKit = () => loadKit(new URL('../assets/river/boats.glb', import.meta.url).href, true);
// trips: [{ pts: [[x, z], ...] a closed loop, r: how wide it turns, v: metres a second, s: where it starts (0..1) or [x, z], tow: [[name, metres behind], ...] }], moored: [[name, x, z, heading in degrees]]
export function fleet(scene, kit, dot, level, trips, moored) {
  const lamps = [], wakes = [], all = [], hot = kit.parts.wake, foam = new Set(); hot.traverse(o => { if (o.isMesh) { o.material.polygonOffset = true; o.material.polygonOffsetFactor = -2; o.material.polygonOffsetUnits = -12; o.renderOrder = 2; o.material.uniforms.uTint.value = 3.2; foam.add(o.material); } });
  for (const o of Object.values(kit.parts)) o.removeFromParent();
  const make = (name, moving) => {
    const g = kit.parts[name].clone(), [L, W] = SIZE[name], l = LAMPS[name].filter(q => C[q[3]][0]).map(([x, y, z, k]) => [x, y, z, C[k][0], C[k][0] * (k === 'a' || k === 'p' ? .7 : 1), ...C[k].slice(1)]);
    if (l.length) { const h = glows(scene, dot, l); g.add(h); lamps.push(h); }
    if (moving) for (const [x, len, w] of moving > 3 ? [[-L / 2 + .5, L * 1.9, W * 1.7], [L * .46, L * 1.1, W * 1.9]] : [[-L / 2 + .3, L * 1.5, W * 1.35], [L * .44, L * .95, W * 1.6]]) { const k = hot.clone(); k.position.set(x, .10, 0); k.scale.set(len, 1, w); g.add(k); wakes.push(k); }
    g.rotation.order = 'YXZ'; scene.add(g); const b = { name, g, L, W, x: 0, z: 0, a: 0, ph: all.length * 1.7 }; all.push(b); return b;
  };
  const a = {}, b = {}, T = trips.map(t => { const w = path(bend(t.pts, t.r)), s0 = Array.isArray(t.s) ? w.near(...t.s) : (t.s || 0) * w.len; return { w, v: t.v, s: s0, s0, cars: (t.tow || []).map(([n, d], i) => ({ ...make(n, i ? 1 : t.v), d })) }; });
  T.forEach(t => t.cars.forEach(c => { all[all.findIndex(q => q.g === c.g)] = c; }));
  const lay = (c, time) => { const calm = c.L > 60 ? 0 : 1; c.g.position.set(c.x, level + .02 + Math.sin(time * .9 + c.ph) * .035 * calm, c.z); c.g.rotation.set(Math.sin(time * .7 + c.ph * 2) * .10 / Math.max(3, c.W) * calm, c.a, Math.sin(time * .55 + c.ph) * .06 / Math.max(6, c.L) * calm); };
  let time = 0;
  const put = t => { for (const c of t.cars) { const at = s => ((s % t.w.len) + t.w.len) % t.w.len, h = c.L * .38; t.w.at(at(t.s - c.d + h), a); t.w.at(at(t.s - c.d - h), b); c.x = (a.x + b.x) / 2; c.z = (a.z + b.z) / 2; c.a = Math.atan2(-(a.z - b.z), a.x - b.x); lay(c, time); } };      // bow and stern both ride the line, so it swings round a bend instead of snapping
  const M = moored.map(([n, x, z, d]) => { const c = make(n, 0); c.x = x; c.z = z; c.a = -d * P / 180; return c; });
  const tick = dt => { time += dt; for (const t of T) { t.s = (t.s + t.v * dt) % t.w.len; put(t); } for (const c of M) lay(c, time); }; tick(0);
  return { tick, all, trips: T, wakes, reset() { for (const t of T) t.s = t.s0; tick(0); }, lights(v) { for (const m of foam) m.uniforms.uTint.value = v ? 3.2 : 1.9; for (const l of lamps) l.material.uniforms.uAmt.value = v; } };
}
