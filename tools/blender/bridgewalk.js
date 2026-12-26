// Walks both pavements and the road of every bridge with the real keys: gets across, never in the water, never stuck. run(from, to) -> results in window.BW
export async function run(a = 0, b = 1e9) {
  const L = (await (await fetch('/tools/blender/cap/bridgewalk.json?' + Date.now())).json()).slice(a, b), E = __ends, P = E.player, W = __W, R = window.BW = { ok: 0, bad: [], done: 0, n: L.length }; E.start?.(); E.active(true);
  for (const [n, k, c] of L) {
    let [x, z] = c[0]; const go = (x, z) => E.go(x, z, 0, 0, .3); go(x, z); for (let i = 0; i < 700 && W.tiles && !W.tiles.whole(x, z, 60); i++) { E.frame(1); await new Promise(r => setTimeout(r, 4)); } go(x, z); E.sim(4);
    let low = 9, why = null, held = 0, side = 0; const x0 = P.x, z0 = P.z; if (Math.hypot(P.x - x, P.z - z) > 3) why = 'start blocked';
    for (let i = 1; i < c.length && !why; i++) { const [X, Z] = c[i]; let last = Math.hypot(X - P.x, Z - P.z), t = 0;
      while (last > 1.2 && !why) { if (t % 40 === 0 && W.tiles && !W.tiles.whole(P.x, P.z, 50)) for (let q = 0; q < 300 && !W.tiles.whole(P.x, P.z, 50); q++) { E.frame(1); await new Promise(r => setTimeout(r, 4)); }
        P.yaw = Math.atan2(-(X - P.x), -(Z - P.z)) + side; E.key('KeyW', true); E.sim(15); low = Math.min(low, P.y); const d = Math.hypot(X - P.x, Z - P.z); t++; if (d > last - .2) { held++; side = side > 0 ? -.9 : .9; if (held > 14) why = 'stuck'; } else side *= .4; last = d; if (P.y < -.6) why = 'fell'; if (t > 700) why = 'slow'; } }
    E.key('KeyW', false); if (why || held > 6) R.bad.push([n, k, why || 'slalom ' + held, +P.x.toFixed(1), +P.z.toFixed(1), +low.toFixed(2)]); else R.ok++; R.done++; await new Promise(r => setTimeout(r)); }
  R.end = 1; return R; }
