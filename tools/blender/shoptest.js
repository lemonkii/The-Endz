// Every shop, walked the way a player does: in through the door, to the staff, out again.
const W = () => window.__W, E = () => window.__ends, step = (n = 1, dt = 1 / 30) => { for (let i = 0; i < n; i++) { E().sim(1, dt); W().shops.tick(dt, E().player); } };
export async function through(list, every = 1, off = 0) { // walks into every door from the pavement, up to the counter, and out again; watches every frame for a jump
  const S = W().shops, me = E().player, bad = [], dt = 1 / 30; let n = 0, most = 0, held = 0; const up = v => E().key('KeyW', v); let px, pz, jump; const go = () => { px = me.x; pz = me.z; step(); const d = Math.hypot(me.x - px, me.z - pz), lim = Math.max(3.2, Math.hypot(me.vx, me.vz)) * dt + .06; if (d > lim) jump = Math.max(jump, d); most = Math.max(most, d); };
  for (const s of (list || S.list).filter((_, i) => i % every === off)) { n++; jump = 0; const D = v => s.to(s.R.dx + s.R.dw / 2, v / s.sy), [x, z] = D(-3), clear = !W().phys.near(...D(-1.6)).length || true, yaw = s.a; E().go(x, z, yaw, 0, .3); step(8); if (!S.on.includes(s)) { for (let i = 0; i < 12 && !S.on.includes(s); i++) step(3); if (!S.on.includes(s)) { bad.push(['never opened', s.kind, s.x | 0, s.z | 0]); continue; } }
    up(true); let i = 0; for (; i < 90 && !(S.in === s && s.from(me.x, me.z)[1] > .7); i++) go(); up(false); if (S.in !== s) { const [a, b] = D(-1); E().go(a, b, yaw, 0, .3); step(4); up(true); for (i = 0; i < 60 && S.in !== s; i++) go(); up(false); if (S.in !== s) { bad.push(['cannot enter', s.kind, s.x | 0, s.z | 0, s.from(me.x, me.z).map(v => +v.toFixed(2)).join()]); continue; } held++; }
    for (i = 0; i < 6; i++) go(); { const [x1, z1] = D(-3), a = Math.atan2(me.x - D(.3)[0], me.z - D(.3)[1]); me.yaw = a; up(true); for (i = 0; i < 25 && s.from(me.x, me.z)[1] > .45; i++) go(); me.yaw = yaw + Math.PI; for (i = 0; i < 60 && s.from(me.x, me.z)[1] * s.sy > -.75; i++) go(); up(false); }
    const [u, v] = s.from(me.x, me.z); if (S.in || v * s.sy > -.6) bad.push(['cannot leave', s.kind, s.x | 0, s.z | 0, u.toFixed(2), v.toFixed(2)]); else if (Math.abs(me.y) > .4) bad.push(['left to a bad place', s.kind, me.y]); if (jump) bad.push(['JUMP', s.kind, s.x | 0, s.z | 0, jump.toFixed(2)]); if (n % 25 === 0) await new Promise(r => setTimeout(r)); }
  return { shops: n, bad: bad.length, mostInAFrame: +most.toFixed(3), hadToStepRound: held, list: bad.slice(0, 25) };
}
// pictures of many rooms on one sheet laid over the page. views: [kind, i, u, v, yaw, pitch]
export function sheet(views, cols = 4, w = 256, h = 192) {
  const S = W().shops, c = document.getElementById('sheet_') || document.body.appendChild(Object.assign(document.createElement('canvas'), { id: 'sheet_' })); c.style.cssText = 'position:fixed;left:0;top:0;z-index:99'; c.width = cols * w; c.height = Math.ceil(views.length / cols) * h; const g = c.getContext('2d'); g.font = '13px sans-serif';
  views.forEach(([kind, i, u, v, yaw, pitch = -.08], n) => { const s = S.list.filter(q => q.kind === kind)[i], R = s.R; S.leave(); const [x, z] = s.to(u ?? R.dx + R.dw / 2, v / s.sy); S.held = s; S.enter(s); E().go(x, z, s.a + yaw, pitch, .1); for (let k = 0; k < 3; k++) E().frame(1); g.drawImage(E().stats && (E().stats(), E().renderer.domElement), n % cols * w, Math.floor(n / cols) * h, w, h); g.fillStyle = '#fff'; g.fillText(kind, n % cols * w + 5, Math.floor(n / cols) * h + 14); });
  return views.length;
}
export const clear = () => document.getElementById('sheet_')?.remove();
export async function along(every = 5) { // walks past shop fronts hugging the wall: nobody should be pulled in, or catch on anything
  const S = W().shops, me = E().player; let n = 0; const bad = [], slow = [];
  for (const s of S.list.filter((_, i) => i % every === 0)) for (const d of [1, -1]) { n++; const [x, z] = s.to(d > 0 ? -.6 : s.R.W + .6, -.6 / s.sy); E().go(x, z, s.a - d * Math.PI / 2 - d * -.12, 0, .3); step(8); E().key('KeyW', true); for (let i = 0; i < 80; i++) { step(); if (S.in) { bad.push([s.kind, s.x | 0, s.z | 0, d]); break; } } E().key('KeyW', false); const m = Math.hypot(me.x - x, me.z - z); if (m < 4 && !S.in) slow.push([s.kind, s.x | 0, s.z | 0, d, +m.toFixed(1), s.from(me.x, me.z).map(v => +v.toFixed(2)).join()]); if (n % 30 === 0) await new Promise(r => setTimeout(r)); }
  return { walks: n, pulled: bad.length, stopped: slow.length, bad: bad.slice(0, 6), slow: slow.slice(0, 12) };
}
export function inside(view = 6) { // how much of the picture is nothing at all (sky clear colour) or changes when nothing moves: checked by RUN in boot.js at the spots this returns
  const o = []; for (const k of Object.keys(W().shops.rooms)) { const s = W().shops.list.find(q => q.kind === k); o.push(s); } return o;
}
export async function audit(RUN) { // see-through and flicker inside one shop of every trade: 8 directions from 2 spots, plus the view up and down
  window.SK = o => o.isSkinnedMesh; const S = W().shops, o = {}, nm = h => h ? [h[0], A_.nameOf(E().scene, Math.floor(h[1])), A_.nameOf(E().scene, Math.ceil(h[1]))] : 0; for (const k of Object.keys(S.rooms)) { const s = S.list.filter(q => q.kind === k)[3] || S.list.find(q => q.kind === k); S.leave(); S.held = s; S.enter(s); const V = []; for (const [u, v] of [[s.R.dx + s.R.dw / 2, .9], s.R.guest]) { const [x, z] = s.to(u, v); for (let a = 0; a < 8; a++) V.push([x, 1.69, z, s.a + a * Math.PI / 4, a % 2 ? -.35 : .12]); } const r = await RUN(V); const b = r.filter(q => q.back > 12 || q.fight > 12 || q.hole > 3); if (b.length) o[k] = b.map(q => [q.back, nm(q.bAt), q.fight, nm(q.fAt), q.hole, +(q.v[3] - s.a).toFixed(2), q.v[4]]).slice(0, 4); }
  S.leave(); return o;
}
