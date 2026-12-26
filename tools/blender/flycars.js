// Cars at the foot of every flyover ramp: do they touch a wall or each other?  run(from,to,sec) -> [[x,z,cars seen,overlap,walls,jams]]
export async function run(a = 0, b = 99, sec = 5) {
  const V = (await (await fetch('/tools/blender/cap/flyends.json?' + Date.now())).json()).slice(a, b), CV = await import('/tools/blender/cars.js?' + Date.now()), E = __ends, W = __W, out = window.FC = []; E.start?.(); E.active(true);
  for (const [x, z] of V) { E.go(x, z, 0, 0, .3); for (let i = 0; i < 400 && !W.tiles.whole(x, z, 120); i++) { E.frame(1); await new Promise(r => setTimeout(r, 4)); } for (let i = 0; i < 40; i++) E.frame(1); const r = await CV.drive([[x, z]], sec, 5, { x: 0, y: 50, z: 0 }); out.push([x, z, W.life.traffic.cars.filter(c => !c.out && Math.hypot(c.x - x, c.z - z) < 90).length, r.overlaps, r.walls, r.jams[0], r.list?.slice?.(0, 2)]); }
  return out; }
