// how often do people share the same space? run at one spot for sec seconds of game time
export function crowdCheck(px, pz, sec = 60, lim = .42) {
  const L = __W.life, P = L.peds, F = L.traffic, cam = __ends.camera, pl = { x: px, y: 0, z: pz }, kinds = {}, ep = new Map(), seen = new Set(); let frames = 0, still = new Map(), far = 0, last = P.list.map(p => [p.pos.x, p.pos.z]), jump = 0, road = 0, wall = 0, tot = 0;
  for (let i = 0; i < sec * 20; i++) {
    cam.position.set(px, 1.7, pz); cam.rotation.set(0, i * .004, 0); cam.updateMatrixWorld(); if (F) { F.camera = cam; F.update(.05, pl); } P.update(.05, cam.position, pl, F?.cars || []); __W.tick?.(.05, cam.position);
    P.list.forEach((p, j) => { last[j] ||= [p.pos.x, p.pos.z]; const d = Math.hypot(p.pos.x - last[j][0], p.pos.z - last[j][1]); if (d > .2 && d < 4 && !p.att) jump++; last[j] = [p.pos.x, p.pos.z]; });
    if (i % 4 || i < 40) continue; frames++; const A = P.list.filter(p => !p.out && !p.att && p.pose !== 'ride' && p.pose !== 'pillion');
    for (const p of A) if (p.walk) { tot++; if (__W.at) { if (__W.at(p.pos.x, p.pos.z) === 1) road++; if (__W.at(p.pos.x, p.pos.z) === 3) wall++; } const k = p.swing < .1 ? (still.get(p) || 0) + .2 : 0; still.set(p, k); far = Math.max(far, k); }
    for (let a = 0; a < A.length; a++) for (let b = a + 1; b < A.length; b++) { const p = A[a], q = A[b]; if (Math.abs(p.pos.y - q.pos.y) > 1.2 || Math.hypot(p.pos.x - q.pos.x, p.pos.z - q.pos.z) > lim) continue; const k = !p.walk && !q.walk ? 'both standing' : p.walk && q.walk ? (p.walk !== q.walk ? 'crossing paths' : p.dir === q.dir ? 'same way' : 'opposite ways') : 'walker and stander'; const id = a + ',' + b; kinds[k] = (kinds[k] || 0) + .2; if (!seen.has(id)) { seen.add(id); ep.set(id, [k, +p.pos.x.toFixed(1), +p.pos.z.toFixed(1)]); } } }
  const V = {}; for (const [, e] of ep) V[e[0]] = (V[e[0]] || 0) + 1; return { people: P.list.length, seconds: kinds, pairs: V, eg: [...ep.values()].slice(0, 5), longestStop: +far.toFixed(1), jumps: jump, roadPct: +(road / tot * 100).toFixed(1), wallPct: +(wall / tot * 100).toFixed(1) };
}
