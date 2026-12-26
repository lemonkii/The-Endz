// Walks every flyover down the middle of its deck, from the street up and over. run(from,to) -> {ok, bad:[[line, what, x, z, y, deck height]]}
export async function run(from = 0, to = 99) {
  const E = window.__ends, W = window.__W, L = (await (await fetch('/tools/blender/cap/flywalk.json?' + Date.now())).json()).slice(from, to), bad = []; let ok = 0, m = 0; E.start?.(); E.active(true);
  for (const [n, P] of L) {
    let [x, z] = P[0], fault = null; const me = E.player; await E.go(x, z); const load = async () => { for (let q = 0; q < 200 && !W.tiles.whole(me.x, me.z, 60); q++) { E.frame(1); await new Promise(r => setTimeout(r, 6)); } }; await load(); E.go(x, z, 0, 0, .3); E.key('KeyW', true);
    for (let i = 1; i < P.length && !fault; i++) {
      const [X, Z, H] = P[i]; let t = 0; const lim = Math.hypot(X - me.x, Z - me.z) / 2 * 30 + 30; if (i % 6 === 0) { E.key('KeyW', false); await load(); E.key('KeyW', true); }
      while (Math.hypot(X - me.x, Z - me.z) > .7 && t++ < lim) { me.yaw = Math.atan2(me.x - X, me.z - Z); E.sim(1, 1 / 30); }
      if (t >= lim) fault = 'stuck'; else if (Math.abs(me.y - H) > .75) fault = 'wrong height'; m += Math.hypot(X - P[i - 1][0], Z - P[i - 1][1]);
      if (fault) bad.push([n, fault, +me.x.toFixed(1), +me.z.toFixed(1), +me.y.toFixed(2), H]);
    }
    E.key('KeyW', false); if (!fault) ok++; (window.FW = window.FW || []).push([n, fault || 'ok']);
  }
  return { ok, m: Math.round(m), bad };
}
