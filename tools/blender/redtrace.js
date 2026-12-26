// test page helper: like sigtest obey(), but keeps the last 5 s of every car so a red-light runner can be explained.
// Run after boot.js: await trace(spots, seconds, seed, ms). Counts passes too, junctions (J) and crossings (P).
export async function trace(spots, sec, seed = 3, ms = 38000) {
  const R0 = Math.random; let q = seed; Math.random = () => { q = (q * 1664525 + 1013904223) >>> 0; return q / 4294967296; };
  const F = __W.life.traffic.flow || __W.life.traffic, T = __W.life.traffic, S = F.sig, cam = __ends.camera, n = { J: 0, P: 0, Jred: 0, Pred: 0 }, out = [], f2 = v => +v.toFixed(2), t0 = performance.now(); let done = 0;
  const st = F.start; F.start = function (c, ...a) { st.call(this, c, ...a); c.born = this.sig.t; };
  for (const [x, z] of spots) { if (performance.now() - t0 > ms) break; done++; cam.position.set(x, 1.7, z); T.camera = F.camera = cam; const H = new Map(), last = new Map();
    for (let i = 0; i < sec * 20; i++) { cam.rotation.set(0, i * .004, 0); cam.updateMatrixWorld(); T.update(.05, { x: 0, y: 50, z: 0 });
      for (const c of F.cars) { if (c.out) continue; const nose = c.s + c.l / 2, h = H.get(c) || H.set(c, []).get(c); const j = c.jx.find(k => !k.ch && S.lane.get(k.from) && k.s0 - nose > -1), L = j && S.lane.get(j.from);
        h.push([f2(S.t), f2(c.speed), j ? f2(j.s0 - nose) : null, j ? S.show(L.g, L.p) : null, j ? +j.J.in.has(j) : null, f2(Math.min(99, S.stop(c, c.l / 2)))]); if (h.length > 100) h.shift();
        for (const k of c.jx) { const g = S.lane.get(k.from); if (!g || k.ch) continue; const d = k.s0 - nose, w = k.d0; k.d0 = d; if (w > 0 && d <= 0) { n.J++; if (S.show(g.g, g.p) < 2) { n.Jred++; out.push({ kind: 'J', car: c.name, x: c.x | 0, z: c.z | 0, age: f2(S.t - c.born), w: f2(w), d: f2(d), h: h.filter((_, i) => (h.length - 1 - i) % 8 === 0).slice(-9) }); } } }
        for (const p of S.peds) for (const e of p.heads) { if (!e.on || Math.abs(e.x - c.x) + Math.abs(e.z - c.z) > 30) continue; const f = e.on, sx = Math.sin(c.yaw), sz = Math.cos(c.yaw), d = (f.x - c.x) * sx + (f.z - c.z) * sz - c.l / 2, side = Math.abs((f.x - c.x) * sz - (f.z - c.z) * sx), k = c.id + '|' + e.x + '|' + e.z, w = last.get(k); if (side < 2 && sx * e.tx + sz * e.tz > .8) { if (w > 0 && d <= 0 && w - d < 2) { n.P++; if (p.s < 2) { n.Pred++; out.push({ kind: 'P', car: c.name, x: c.x | 0, z: c.z | 0, age: f2(S.t - c.born), ps: p.s, pt: f2(p.t), side: f2(side), h: h.filter((_, i) => (h.length - 1 - i) % 8 === 0).slice(-9) }); } } last.set(k, d); } else last.delete(k); } }
    } await new Promise(r => setTimeout(r)); }
  F.start = st; Math.random = R0; return { done, of: spots.length, ...n, out };
}
