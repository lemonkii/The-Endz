// Cars on the big bridges: do they touch walls or each other, and do all four wheels stay on tarmac?  run(sec) -> window.BC
export async function run(sec = 6, names = null) {
  const V = await (await fetch('/tools/osm/bridges_geo.json?' + Date.now())).json(), CV = await import('/tools/blender/cars.js?' + Date.now()), E = __ends, W = __W, out = window.BC = {}; E.start?.(); E.active(true);
  for (const k of names || Object.keys(V)) { const g = V[k]; if (g.rail || !g.lamps?.length || k === 'hammersmith') continue; const [x, z] = g.o; E.go(x, z, 0, 0, .3); for (let i = 0; i < 600 && !W.tiles.whole(x, z, 200); i++) { E.frame(1); await new Promise(r => setTimeout(r, 4)); }
    for (let i = 0; i < 40; i++) E.frame(1); const r = await CV.drive([[x, z]], sec, 5, { x: 0, y: 50, z: 0 }), T = W.life.traffic; let n = 0, off = []; for (const c of T.cars) { if (c.out || Math.hypot(c.x - x, c.z - z) > 130) continue; n++; for (const [f, s] of [[-.4, -.42], [-.4, .42], [.4, -.42], [.4, .42]]) { const X = c.x + Math.sin(c.yaw) * c.l * f + Math.cos(c.yaw) * c.w * s, Z = c.z + Math.cos(c.yaw) * c.l * f - Math.sin(c.yaw) * c.w * s; if (W.at(X, Z) !== 1) { off.push([c.name, Math.round(c.x), Math.round(c.z), W.at(X, Z)]); break; } } }
    out[k] = [n, 'min', r.carMin, 'overlap', r.overlaps, 'walls', r.walls, 'jam', r.jams[0], 'off', off.length, ...off.slice(0, 2)]; }
  out.end = 1; return out; }
