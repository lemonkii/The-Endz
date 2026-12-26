// Every shop door in one block, a square at a time, without holding the page up: run('B', x0, z0, x1, z1); then look at window.B (done, shops, bad, list).
import { through } from './shoptest.js';
export async function run(key, x0, z0, x1, z1, step = 170) {
  const o = window[key] = { shops: 0, bad: 0, list: [], cells: 0, sec: 0 }, seen = new Set(), t0 = performance.now();
  for (let z = z0 + step / 2; z < z1 + step / 2; z += step) for (let x = x0 + step / 2; x < x1 + step / 2; x += step) {
    await __ends.go(x, z); for (let q = 0; q < 200 && !__W.tiles.whole(x, z, step * .75); q++) { __ends.frame(1); await new Promise(r => setTimeout(r, 15)); }
    const L = __W.shops.list.filter(s => { const k = s.kind + s.x.toFixed(1) + s.z.toFixed(1); if (seen.has(k) || Math.abs(s.x - x) > step / 2 || Math.abs(s.z - z) > step / 2 || s.x < x0 || s.x > x1 || s.z < z0 || s.z > z1) return false; seen.add(k); return true; });
    const r = await through(L); o.shops += r.shops; o.bad += r.bad; o.list.push(...r.list); o.cells++; o.sec = Math.round((performance.now() - t0) / 1000); await new Promise(r => setTimeout(r)); if (o.stop) break;
  }
  o.done = true; return o;
}
