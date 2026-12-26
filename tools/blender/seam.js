// Walks, jumps and looks along the join between blocks. const m = await import('/tools/blender/seam.js?1'); m.go(RES)
const wait = ms => new Promise(r => setTimeout(r, ms));
let worst = 0;
export async function go(S, X = -1004.7) { const W = __W, E = __ends, T = W.tiles, p = E.player; S.at = 'go'; const mem = () => ({ geos: E.info().geos, tiles: T.all.size, cols: [...W.phys.out.grid.values()].reduce((a, l) => a + l.length, 0), lanes: (W.flow||W.life?.flow)?.lanes.length, js: Math.round(performance.memory.usedJSHeapSize / 1e6) });
  const settle = async (x, z) => { const t = performance.now(); while (!(T.whole(x, z, 200)) && performance.now() - t < 15000) { const f = performance.now(); E.frame(1); worst = Math.max(worst, performance.now() - f); await wait(12); } return Math.round(performance.now() - t); };
  S.mem0 = mem(); S.jumps = []; for (const [x, z] of [[X, 300], [X, -850], [X, 540], [-1500, 200], [-9.4, -18]]) { E.go(x, z); T.max = 0; worst = 0; const ms = await settle(x, z); S.jumps.push([x, z, ms, +T.max.toFixed(1), +worst.toFixed(1)]); } S.mem1 = mem();
  // steps in the ground across the join, and places where one side is solid and the other is not
  E.go(X, 0); await settle(X, 0); S.step = []; S.n = 0; for (let z = -1070; z < 1070; z += .5) { if (!T.ready(X, z)) { E.go(X, z); await settle(X, z); } const a = W.phys.out.base(X - .3, z), b = W.phys.out.base(X + .3, z), c = W.phys.out.base(X - .8, z), d = W.phys.out.base(X + .8, z); S.n++; if (Math.abs(a - b) > .05 && Math.abs(c - d) > .05) S.step.push([z, a, b]); }
  S.steps = S.step.length; S.step = S.step.slice(0, 12); E.go(-9.4, -18); await settle(-9.4, -18); S.mem2 = mem(); 
  // what is left behind after going far away and standing still for a while
  for (let i = 0; i < 260; i++) { E.frame(1); await wait(4); } S.mem3 = mem();
  // cars: does anything on wheels cross the join?
  S.at = 'cars'; E.go(X, -850); await settle(X, -850); const cars = W.life.traffic.cars, seen = new Map(); S.cross = 0; for (let i = 0; i < 2400; i++) { E.step(1 / 15); for (const c of cars) { const k = c.x < X - 3 ? -1 : c.x > X + 3 ? 1 : 0, q = seen.get(c); if (k) { if (q && q.k !== k && Math.hypot(q.x - c.x, q.z - c.z) < 30) S.cross++; seen.set(c, { k, x: c.x, z: c.z }); } } if (i % 60 === 0) await wait(1); }
  // on foot, both ways, at walking pace, along real pavements
  S.at = 'done'; return S; }
