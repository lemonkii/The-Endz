// Life for the big London map: only the people, cars and trains near the player exist; the rest are moved round out of sight.
import * as THREE from 'three';
import { Crowd, Roads, Track, bend, dress, path, stopAt, touch } from './life.js';
import { litBy } from './assets.js';

const TAU = Math.PI * 2, wrap = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI, pick = a => a[Math.floor(Math.random() * a.length)];
export class Near { // things filed by 64 m square
  constructor() { this.m = new Map(); }
  add(x, z, v) { const k = Math.floor(x / 64) * 4096 + Math.floor(z / 64); let l = this.m.get(k); if (!l) this.m.set(k, l = []); l.push(v); }
  *in(x, z, r) { const a = Math.floor((x - r) / 64), b = Math.floor((x + r) / 64), c = Math.floor((z - r) / 64), d = Math.floor((z + r) / 64); for (let i = a; i <= b; i++) for (let j = c; j <= d; j++) { const l = this.m.get(i * 4096 + j); if (l) yield* l; } }
}
const seen = (cam, x, z, far) => { if (!cam) return false; const dx = x - cam.position.x, dz = z - cam.position.z, e = cam.matrixWorld.elements, d = Math.hypot(dx, dz) || 1; return d < far && (-e[8] * dx - e[10] * dz) / d > .35; };

export class People extends Crowd {
  constructor(scene, kit, lights, phys, walks, idle, names, n = 46) {
    super(scene, kit, lights, phys); this.spots = new Near(); this.idle = new Near(); this.camera = null;
    this.paths = walks.map(w => { const p = []; for (let i = 0; i < w.length; i += 2) p.push([w[i], w[i + 1]]); return path(p); }); const o = {};
    this.paths.forEach(p => { for (let s = 3; s < p.len; s += 9) { p.at(s, o); this.spots.add(o.x, o.z, { x: o.x, z: o.z, p, s }); } }); idle.forEach(([x, z, a]) => this.idle.add(x, z, { x, z, a, by: null }));
    for (let i = 0; i < n; i++) { const p = this.make(names[i % names.length]); Object.assign(p, { pose: 'stand', home: { x: 0, z: 0, y: -60, yaw: 0 }, speed: 1.15 + Math.random() * .45, wait: 0, stay: i % 4 === 0, out: true }); p.pos.set(0, -60, 0); this.list.push(p); }
    this.turn = 0;
  }
  place(p, x, z, first) { // a new spot for someone who is out of sight
    if (p.spot) { p.spot.by = null; p.spot = null; } const c = []; const lo = first ? 6 : 42, hi = first ? 95 : 105;
    if (p.stay) { for (const s of this.idle.in(x, z, hi)) { const d = Math.hypot(s.x - x, s.z - z); if (!s.by && d > lo && d < hi && (first || !seen(this.camera, s.x, s.z, 80))) c.push(s); } if (c.length) { const s = pick(c); s.by = p; p.spot = s; p.walk = null; p.swing = 0; p.pose = pick(['stand', 'phone', 'folded', 'pocket', 'talk', 'hip']); p.home = { x: s.x, z: s.z, yaw: s.a + (Math.random() - .5) * 1.6, pose: p.pose }; this.reset(p); p.out = false; return; } }
    for (const s of this.spots.in(x, z, hi)) { const d = Math.hypot(s.x - x, s.z - z); if (d > lo && d < hi && (first || !seen(this.camera, s.x, s.z, 80)) && !(this.all || this.list).some(o => o !== p && !o.out && Math.hypot(o.pos.x - s.x, o.pos.z - s.z) < 1.4)) c.push(s); }
    if (!c.length) { p.walk = null; p.pos.y = -60; p.out = true; return; } const s = pick(c); p.home = { walk: s.p, s: s.s, dir: Math.random() < .5 ? 1 : -1 }; this.reset(p); p.out = false;
  }
  update(dt, cam, player, cars) {
    const x = cam.x, z = cam.z, jump = Math.hypot(x - (this.lx ?? 1e6), z - (this.lz ?? 1e6)) > 60; this.lx = x; this.lz = z;
    if (jump) { for (const p of this.list) p.out = true; for (const p of this.list) this.place(p, x, z, true); } else for (let k = 0; k < 4; k++) { const p = this.list[this.turn = (this.turn + 1) % this.list.length], d = Math.hypot(p.pos.x - x, p.pos.z - z); if (p.out || d > 118 || (d > 60 && Math.random() < .002 && !seen(this.camera, p.pos.x, p.pos.z, 118))) this.place(p, x, z); }
    super.update(dt, cam, player, cars); for (const p of this.list) if (p.out) p.visible = false;
  }
}

// Cars on the real road network. Every car carries a piece of path ahead of it and picks a turning at each junction; everyone keeps left.
// Nobody drives into a junction unless the way through it is clear and there is room to get out of it again.
export class Flow extends Roads {
  constructor(scene, kit, lights, edges, mix) {
    super(scene, kit, lights); this.lanes = []; this.out = new Map(); this.spots = new Near(); this.extra = [];
    for (const [a, b, w, one, major, speed, park, p] of edges) { const pts = []; for (let i = 0; i < p.length; i += 2) pts.push([p[i], p[i + 1]]); const side = park * .95, off = one ? 0 : w > 9 ? w / 4 : (w - (park ? 1.9 : 0)) / 4, n = this.lanes.length; this.lane(a, b, pts, off, side, major, speed, w); if (!one) this.lane(b, a, [...pts].reverse(), off, -side, major, speed, w); if (this.lanes.length === n + 2) { this.lanes[n].back = this.lanes[n + 1]; this.lanes[n + 1].back = this.lanes[n]; } }
    // how far back from each node the road stays clear: half the widest road there, and a bit
    this.clear = new Map(); for (const l of this.lanes) for (const k of [l.a, l.b]) this.clear.set(k, Math.max(this.clear.get(k) || 0, l.w * .5 + 2));
    for (const n of mix) { const c = this.add(n, { x: 0, z: 0, yaw: 0 }); c.home = {}; c.big = n === 'bus'; c.out = true; c.still = 0; c.g.position.y = -60; c.x = c.z = 1e5; } this.turn = 0;
  }
  // once everything solid is in place: leave out roads and turnings a car or bus cannot get through, then group the junctions
  ready(phys, x1 = 1000, z1 = 1070) { const T0 = performance.now();
    const o = {}, off = l => Math.abs(l.last[0]) > x1 || Math.abs(l.last[1]) > z1, gap = (l, r) => { let m = 99; for (let s = 1; s < l.path.len - 1; s += 1.5) { l.path.at(s, o); const x = o.x, z = o.z; r.path.at(r.path.near(x, z), o); m = Math.min(m, Math.hypot(o.x - x, o.z - z)); } return m; };
    const tight = [], bad = new Set(); for (const l of this.lanes) if (l.a === l.b) bad.add(l); else if (l.back && l.a < l.b) { const g = gap(l, l.back); if (g < 2.0) { if (l.path.len < 120) tight.push([l.a, l.b]); else { bad.add(l); bad.add(l.back); } } else if (l.major && g < 2.75) l.nobus = l.back.nobus = true; }
    const turns = [], solid = c => { for (const f of [-.5, 0, .5]) for (const k of phys.near(c.x + Math.sin(c.yaw) * c.l * f, c.z + Math.cos(c.yaw) * c.l * f)) if (k.y0 < 1.2 && k.y1 > .5 && touch(c, { x: k.x, z: k.z, yaw: k.r, w: k.hw * 2, l: k.hd * 2 }) > .05) return true; return false; };
    const t = { w: 1.8, l: 4.6 }, fits = (l, m, big) => { t.big = big; t.w = big ? 2.6 : 1.8; t.l = big ? 10.8 : 4.6; const n = this.next; this.next = q => q === l ? m : null; this.path0(t, l, Math.max(1, l.path.len - 24)); this.next = n; const B = [], M = [], e = t.turn ? t.turn[0] - t.l * .5 : 1e9; for (let s = t.l * .4; s < t.end - .5; s += 1) { if (solid(this.pose(t, s, o))) return false; if (s >= e && s < t.turn[1] + t.l * .5) B.push({ ...o }); else if (s >= e) M.push({ ...o }); } if (B.length) turns.push({ l, m, B, M }); return true; };
    for (const l of this.lanes) { l.go = [new Set(), new Set()]; for (const m of this.out.get(l.b) || []) if (!bad.has(m) && !(m === l.back)) { if (fits(l, m, false)) l.go[0].add(m); if (l.major && m.major && !l.nobus && !m.nobus && fits(l, m, true)) l.go[1].add(m); } }
    for (const big of [0, 1]) for (let again = true; again;) { again = false; for (const l of this.lanes) if (!(big ? l.dead1 : l.dead0) && (bad.has(l) || big && (!l.major || l.nobus) || !l.go[big].size && !off(l))) { if (big) l.dead1 = true; else l.dead0 = true; for (const k of this.lanes) k.go[big].delete(l); again = true; } }
    const outside = l => Math.abs(l.first[0]) > x1 || Math.abs(l.first[1]) > z1; for (const big of [0, 1]) for (const l of this.lanes) if (outside(l)) (l.into ||= [0, 0])[big] = 1; else for (const k of this.lanes) if (k.go[big].has(l)) { (l.into ||= [0, 0])[big] = 1; break; } // nobody appears on a stretch nobody could have reached
    const live = this.lanes.filter(l => !l.dead0), at = new Map(), deg = new Map(); for (const l of live) { at.set(l.a, l.first); at.set(l.b, l.last); for (const [p, q] of [[l.a, l.b], [l.b, l.a]]) { const s = deg.get(p) || new Set(); s.add(q); deg.set(p, s); } }
    // junctions: nodes with real choices; close ones, and the two ends of a stretch too narrow to pass on, count as one
    this.jn = new Map(); const ids = [...at.keys()].filter(k => deg.get(k).size > 2 || tight.some(t => t.includes(k))), up = new Map(ids.map(k => [k, k])), root = k => { while (up.get(k) !== k) k = up.get(k); return k; };
    for (const a of ids) for (const b of ids) if (a < b && Math.hypot(at.get(a)[0] - at.get(b)[0], at.get(a)[1] - at.get(b)[1]) < 14) up.set(root(a), root(b)); for (const [a, b] of tight) if (up.has(a) && up.has(b)) up.set(root(a), root(b));
    for (let round = 0; round < 6; round++) {
      this.jn.clear(); const all = new Map(); for (const k of up.keys()) { const r = root(k); if (!all.has(r)) all.set(r, { in: new Set(), wait: new Set() }); this.jn.set(k, all.get(r)); }
      // stop lines go back until nobody's turn swings through the vehicle waiting there; where a road is too short for that, nobody waits on it at all
      const group = new Map(); let more = 0; for (const u of turns) { const J = this.jn.get(u.l.b); if (!J || !u.l.go[0].has(u.m) && !u.l.go[1].has(u.m)) continue; if (!group.has(J)) group.set(J, []); group.get(J).push(u); }
      for (const l of live) { const J = this.jn.get(l.b), G = group.get(J); l.hold = 0; l.snag = 0; if (!G || this.jn.get(l.a) === J) continue; const end = l.path.len - this.cut(l, l.b), most = Math.max(0, end - this.cut(l, l.a) - 5); let best = 0, least = 1e9;
        for (let h = 0; h <= Math.min(14, most); h += 1) { const len = Math.min(l.dead1 ? 4.6 : 8, Math.max(2, end - h)); l.path.at(end - h - len / 2 - .3, o); const w = { x: o.x, z: o.z, yaw: o.a, w: l.dead1 ? 1.8 : 2.55, l: len }; let n = 0; for (const u of G) if (u.l !== l && (u.B.some(b => touch(b, w, .25)) || (this.jn.get(u.m.b) === J || u.m !== l.back) && u.M.some(b => touch(b, w, u.m === l.back ? .25 : .1)))) n++; if (n < least) { least = n; best = h; } if (!n) break; } l.hold = best; l.snag = least;
        if (least && l.path.len < 60) { if (!up.has(l.a)) up.set(l.a, l.a); if (root(l.a) !== root(l.b)) { up.set(root(l.a), root(l.b)); more++; } } }
      this.rounds = [round, more]; if (!more) break;
    }
    for (const l of this.lanes) l.inner = this.jn.has(l.a) && this.jn.get(l.a) === this.jn.get(l.b); for (const l of live) { if (l.inner) continue; const q = {}, a = this.cut(l, l.a) + 6, b = l.path.len - this.cut(l, l.b) - l.hold - 3; for (let s = a; s < b; s += 12) { l.path.at(s, q); this.spots.add(q.x, q.z, { l, s, x: q.x, z: q.z }); } }
    this.left = [this.lanes.length - live.length, tight.length, Math.round(performance.now() - T0)];
  }
  cut(l, k) { return Math.min(this.clear.get(k), l.path.len * .35); }
  lane(a, b, pts, off, side, major, speed, w) { // side = middle of the free road, to the right of the direction of travel; off = half the gap between the lanes
    const n = pts.length, P = [], N = i => { const [p, q] = [pts[Math.max(0, i - 1)], pts[Math.min(n - 1, i + 1)]], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return [(q[1] - p[1]) / l, -(q[0] - p[0]) / l]; }; // points left
    for (let i = 0; i < n; i++) { const [x, z] = N(i), o = off - side; P.push([pts[i][0] + x * o, pts[i][1] + z * o]); }
    const l = { a, b, path: path(n > 2 ? bend(P, 5) : P), major, speed, w, first: pts[0], last: pts[n - 1] }; if (!(l.path.len > .2)) return; const k = this.out.get(a) || []; k.push(l); this.out.set(a, k); this.lanes.push(l);
  }
  next(l, big, car) { const o = {}, a0 = l.path.at(l.path.len, o).a, seen = car?.been || []; let c = [...l.go[big ? 1 : 0]]; if (car?.not && c.length > 1) c = c.filter(m => m !== car.not); if (!c.length) return null; const w = c.map(m => { const t = Math.abs(wrap(m.path.at(0, o).a - a0)); return t > 2.2 ? .01 : (t < .5 ? 3 : 1) * (m.major ? 1.6 : 1) * (seen.includes(m) ? .04 : 1); }); let r = Math.random() * w.reduce((s, v) => s + v, 0); for (let i = 0; i < c.length; i++) if ((r -= w[i]) <= 0) return c[i]; return c[0]; }
  // glue the next lane on, with a rounded corner between the two
  grow(c) {
    while (c.end - c.s < 75 && !c.stop) {
      const m = this.next(c.lane, c.big, c); if (!m) { c.stop = true; break; } const o = {}, cut = this.cut(m, m.a), last = c.pts[c.pts.length - 1], q = m.path.at(cut, o), qx = q.x, qz = q.z, a1 = q.a, p2 = c.pts[c.pts.length - 2], a0 = Math.atan2(last[0] - p2[0], last[1] - p2[1]);
      const d = Math.hypot(qx - last[0], qz - last[1]), t = Math.abs(wrap(a1 - a0)), h = d * (t > 1.2 ? .55 : .4), A = [last[0] + Math.sin(a0) * h, last[1] + Math.cos(a0) * h], B = [qx - Math.sin(a1) * h, qz - Math.cos(a1) * h];
      for (let i = 1; i <= 8; i++) { const k = i / 8, e = 1 - k; c.pts.push([0, 1].map(j => e * e * e * last[j] + 3 * e * e * k * A[j] + 3 * e * k * k * B[j] + k * k * k * [qx, qz][j])); }
      const J = this.jn?.get(c.lane.b), s0 = c.end - (c.lane.hold || 0), from = c.lane; this.measure(c); const s1 = c.end; c.turn = [s0, s1]; this.trim(m, cut, c.pts); c.lane = m; if (c.been) { c.been.push(m); if (c.been.length > 14) c.been.shift(); } if (J) { const z = c.jx[c.jx.length - 1]; if (z && z.J === J && from.inner) { z.s1 = s1; z.sw = null; z.r.push(m); } else c.jx.push({ c, J, s0, s1, from, r: [m] }); } if (t > .5) c.slow.push([s1 - d - 2, s1]); this.measure(c);
    }
    while (c.pts.length > 4 && c.cum[2] < c.s - 14) { const d = c.cum[1]; c.pts.shift(); c.s -= d; if (c.tk) c.tk.s0 -= d; for (const w of c.slow) { w[0] -= d; w[1] -= d; } for (const j of c.jx) { j.s0 -= d; j.s1 -= d; } this.measure(c); } if (c.tk && c.s - c.tk.s0 > 40) c.tk.drop(Math.floor((c.s - c.tk.s0 - 16) / .4)); c.slow = c.slow.filter(w => w[1] > c.s - 8);
  }
  trim(m, from, out) { const P = m.path, L = P.len, cut = Math.max(from + .1, L - this.cut(m, m.b)); let s = 0; const o = {}; for (let i = 1; i < P.pts.length; i++) { s += Math.hypot(P.pts[i][0] - P.pts[i - 1][0], P.pts[i][1] - P.pts[i - 1][1]); if (s > from + .4 && s < cut - .4) out.push(P.pts[i]); } P.at(cut, o); out.push([o.x, o.z]); }
  measure(c) { c.cum = [0]; for (let i = 1; i < c.pts.length; i++) c.cum.push(c.cum[i - 1] + Math.hypot(c.pts[i][0] - c.pts[i - 1][0], c.pts[i][1] - c.pts[i - 1][1])); c.end = c.cum[c.cum.length - 1]; if (c.tk) { c.long = true; c.tk.sure = Math.min(c.tk.sure, Math.max(0, Math.floor((c.end - c.tk.look() - c.tk.s0) / .4))); } }
  free(c) { for (const j of c.jx || []) { j.J.in.delete(j); j.J.wait.delete(j); } c.jx = []; c.wait = 0; }
  on(c, s, o) { const L = c.cum, P = c.pts; let i = 1; while (i < L.length - 1 && s > L[i]) i++; const k = Math.min(1, Math.max(0, (s - L[i - 1]) / (L[i] - L[i - 1] || 1))); o.x = P[i - 1][0] + (P[i][0] - P[i - 1][0]) * k; o.z = P[i - 1][1] + (P[i][1] - P[i - 1][1]) * k; return o; }
  // where the whole vehicle is when it has got to s
  pose(c, s, o) { this.track(c).pose(s, o); o.w = c.w; o.l = c.l; return o; }
  track(c) {
    if (!c.tk) { c.hint = 1; c.tk = new Track((s, o) => { const L = c.cum, P = c.pts; let i = Math.min(c.hint, L.length - 1); while (i > 1 && s < L[i - 1]) i--; while (i < L.length - 1 && s > L[i]) i++; c.hint = i; const k = (s - L[i - 1]) / (L[i] - L[i - 1] || 1); o.x = P[i - 1][0] + (P[i][0] - P[i - 1][0]) * k; o.z = P[i - 1][1] + (P[i][1] - P[i - 1][1]) * k; return o; }, c, 0); c.long = true; }
    if (c.long) { c.long = false; c.tk.extend(c.end, c.end); } return c.tk;
  }
  // the room a car needs to get through a junction, as a row of boxes measured from its stop line
  sweep(c, j) { if (!j.sw) { j.sw = []; const L = j.s1 - j.s0 + c.l, n = Math.ceil(L / 1.6); for (let i = 0; i <= n; i++) { const d = L * i / n - c.l / 2; j.sw.push(Object.assign(this.pose(c, j.s0 + d, {}), { d })); } } return j.sw; }
  cross(c, j, o, k) { const A = this.sweep(c, j), B = this.sweep(o, k), from = o.s - k.s0 - 1.7; for (const b of B) if (b.d >= from) for (const a of A) if (touch(a, b, .3)) return true; return false; }
  // two from the same road only follow each other, unless they part and meet again
  same(j, k) { if (j.from !== k.from) return false; let i = 0; while (i < j.r.length && j.r[i] === k.r[i]) i++; return !j.r.slice(i).some(m => k.r.indexOf(m) >= i); }
  // may this car go into the junction? Not while anyone in it still has to cross its way, or someone who crosses it has waited much longer
  way(c, j) {
    for (const k of j.J.in) if (k.c !== c && !this.same(j, k) && this.cross(c, j, k.c, k)) return false;
    for (const k of j.J.wait) { const o = k.c; if (o.red) continue; const w = o.wait || 0; if (o !== c && !this.same(j, k) && w > (c.wait || 0) + 4 && (o.room || w > 9 && w < 24) && this.cross(c, j, o, k)) return false; }
    // nor while someone's tail is still across it, whoever they are
    const S = this.sweep(c, j); for (const v of this.around(c, 60)) { if (v.go !== true && v.home && !v.lane && !v.home.path) continue; for (const b of S) if (b.d > 1 && Math.cos(v.yaw - b.yaw) < .5 && touch(b, v, .1)) return false; }
    return true;
  }
  // everything it has to take in one go: this junction, and any straight after it with no room to stop between
  chain(c, i) { const l = [c.jx[i]]; while (c.jx[i + 1] && c.jx[i + 1].s0 - c.jx[i].s1 < c.l + 1.5) l.push(c.jx[++i]); return l; }
  // is there space to stop on the far side? Everyone already on the way to the next stop line needs some of it
  room(c, s0, s1, nx) {
    const end = Math.min(c.end - 1.5, nx ? nx.s0 : s1 + c.l + 2), used = new Set(), o = {}, n = {}, b = { w: c.w, l: 1.6 }, V = [...this.around(c, 90)]; let need = c.l + 1.5;
    for (let s = s0 + 1; s < end; s += 1.5) { this.on(c, s, o); this.on(c, s + 1, n); b.x = o.x; b.z = o.z; b.yaw = Math.atan2(n.x - o.x, n.z - o.z); for (const v of V) if (!used.has(v) && Math.cos(v.yaw - b.yaw) > .3 && touch(b, v, .1)) { if (v.speed < 1.2 && s < s1 + c.l + 1.5) return false; used.add(v); if (!(c.wait > 14 && v.speed > 2)) need += v.l + 2; } }
    return !nx || !used.size || end - s1 >= need;
  }
  // waited long enough with no room ahead: take another turning
  rethink(c, i) { const j = c.jx[i], at = j.s0 + (j.from.hold || 0), o = this.on(c, at, {}); if (j.from.go[c.big ? 1 : 0].size < 2) return; for (const q of c.jx.slice(i)) { q.J.in.delete(q); q.J.wait.delete(q); } c.jx.length = i; let n = 0; while (n < c.cum.length && c.cum[n] < at - .05) n++; if (n < 2) return; c.pts.length = n; c.pts.push([o.x, o.z]); c.lane = j.from; c.slow = c.slow.filter(w => w[0] < at - 3); c.stop = false; c.not = j.r[0]; this.measure(c); this.grow(c); c.not = null; }
  *around(c, r = 50) { for (const o of this.cars) if (o !== c && !o.out && Math.abs(o.x - c.x) + Math.abs(o.z - c.z) < r) yield o; for (const o of this.extra) if (Math.abs(o.x - c.x) + Math.abs(o.z - c.z) < r) yield o; }
  // how far it is, along its own path, to the first thing in the way
  ahead(c, player) {
    const L = [...this.around(c)], reach = Math.min(22, 7 + c.speed * c.speed / 6), p = player.y < 3 && Math.abs(player.x - c.x) + Math.abs(player.z - c.z) < 40 ? { x: player.x, z: player.z, yaw: 0, w: .7, l: .7 } : null; if (p) L.push(p); if (!L.length) return [99, null];
    const nose = c.s + c.l / 2, a = {}, b = {}, box = { w: c.w, l: .8 }; for (let d = .4; d < reach; d += .8) { this.on(c, nose + d - .4, a); this.on(c, nose + d + .4, b); box.x = (a.x + b.x) / 2; box.z = (a.z + b.z) / 2; box.yaw = Math.atan2(b.x - a.x, b.z - a.z); for (const o of L) if (touch(box, o, o === p ? .45 : o.home && !o.home.path && !o.lane ? .03 : Math.cos(o.yaw - box.yaw) < -.7 ? .08 : .2)) return [d - .4, o]; } return [99, null];
  }
  spawn(c, x, z, first, min = 14) { this.free(c);
    const S = [], big = c.big; for (const s of this.spots.in(x, z, 250)) { const d = Math.hypot(s.x - x, s.z - z); if (d > (first ? min : 70) && d < 250 && s.l.into?.[big ? 1 : 0] && !(big && s.l.dead1) && (first || d > 170 || !seen(this.camera, s.x, s.z, 170))) S.push(s); }
    for (let t = 0; t < 8 && S.length; t++) { const s = pick(S); if (this.cars.some(o => o !== c && !o.out && Math.hypot(o.x - s.x, o.z - s.z) < (o.l + c.l) / 2 + 9)) continue;
      this.start(c, s.l, s.s); if (this.touching(c)) { this.free(c); c.out = true; continue; } return; }
    c.out = true; c.x = c.z = 1e5; c.speed = 0; c.g.visible = false;
  }
  touching(c) { for (const o of this.around(c)) if (touch(c, o)) return true; return false; }
  path0(c, l, s) { const o = l.path.at(s, {}); c.pts = [[o.x - Math.sin(o.a) * 7, o.z - Math.cos(o.a) * 7], [o.x, o.z]]; this.trim(l, s, c.pts); c.tk = null; c.lane = l; this.free(c); c.slow = []; c.turn = null; c.stop = false; c.s = 7; this.measure(c); this.grow(c); }
  start(c, l, s) { c.been = [l]; c.block = 0; this.path0(c, l, s); c.still = 0; c.off = 0; c.speed = Math.min(l.speed * .7, this.track(c).max(c.s, 0)); c.out = false; c.lean = c.dip = 0; this.lay(c); this.ease(c); c.v0 = c.speed; if (c.body) dress(c, 0, 0); }
  // put down just before a light that is not green: no faster than it can stop from
  ease(c) { const S = this.sig, j = c.jx[0]; if (!S) return; const d = j ? j.s0 - c.s - c.l / 2 : 1e9; c.speed = Math.min(c.speed, stopAt(S.stop(c, c.l / 2) - .4)); if (j && d > -.3 && S.lane.has(j.from) && !S.green(j.from)) c.speed = Math.min(c.speed, stopAt(d - .3)); }
  // put named vehicles on the lanes nearest to given spots, and everyone else further off: [name, x, z, heading, sideways]
  stage(list, x, z) { this.lx = x; this.lz = z; for (const c of this.cars) { this.free(c); c.out = true; c.x = c.z = 1e5; } const used = new Set(), o = {};
    for (const [n, X, Z, a, off] of list) { const c = this.cars.find(v => v.name === n && !used.has(v)); let best = null, bd = 6; for (const l of this.lanes) { if (l.dead0) continue; const s = l.path.near(X, Z); l.path.at(s, o); const d = Math.hypot(o.x - X, o.z - Z); if (d < bd && Math.cos(o.a - a) > .8) { bd = d; best = [l, s]; } } if (c && best) { used.add(c); this.start(c, ...best); c.off = off || 0; this.lay(c); } }
    for (const c of this.cars) if (!used.has(c)) this.spawn(c, x, z, true, list.length ? 200 : 60); }
  lay(c) { this.pose(c, c.s, c); const k = c.off || 0; if (k) { c.x -= Math.cos(c.yaw) * k; c.z += Math.sin(c.yaw) * k; c.yaw += Math.atan(k / 16); } c.g.position.set(c.x, -.08, c.z); c.g.rotation.y = c.yaw; }
  update(dt, player) {
    const cam = this.camera; if (!cam) return; this.sig?.tick(dt, player.y < 3 ? player.x : 1e6, player.z); const x = cam.position.x, z = cam.position.z, jump = Math.hypot(x - (this.lx ?? 1e6), z - (this.lz ?? 1e6)) > 90; this.lx = x; this.lz = z;
    if (jump) { for (const c of this.cars) { this.free(c); c.out = true; c.x = c.z = 1e5; } for (const c of this.cars) this.spawn(c, x, z, true); }
    else { const c = this.cars[this.turn = (this.turn + 1) % this.cars.length], d = Math.hypot(c.x - x, c.z - z); if (c.out || d > 275 || (c.still > (c.red ? 40 : 12) && !seen(cam, c.x, c.z, 200))) this.spawn(c, x, z); }
    for (const c of this.cars) {
      if (c.out) { c.g.visible = false; continue; } c.g.visible = Math.hypot(c.x - x, c.z - z) < 265; if (c.g.visible) c.relight(); let want = c.lane.speed * (c.big ? .85 : 1);
      const [gap, who] = this.ahead(c, player); if (who) want = Math.min(want, stopAt(gap - (who.big || who.name === 'bus' ? 3 : 1.6))); want = Math.min(want, this.track(c).max(c.s, c.speed));
      for (const [a, b] of c.slow) if (c.s < b) want = Math.min(want, Math.sqrt((c.big ? 9 : 16) + 4 * Math.max(0, a - c.s)));
      const nose = c.s + c.l / 2, sig = this.sig; c.red = false; if (sig) want = Math.min(want, stopAt(sig.stop(c, c.l / 2) - .4));
      for (let i = 0; i < c.jx.length; i++) { const j = c.jx[i]; if (c.s - c.l / 2 > j.s1) { j.J.in.delete(j); j.J.wait.delete(j); j.gone = true; continue; } const red = sig && nose < j.s0 + .3 && !sig.go(j.from, j.s0 - nose, c.speed); if (j.J.in.has(j)) { if (!red || j.ch) continue; for (const q of this.chain(c, i)) q.J.in.delete(q); } if (nose + c.speed * c.speed / 4.4 + 5 < j.s0) break;
        if (red) { c.red = true; c.block = 0; want = Math.min(want, stopAt(j.s0 - nose - .3)); if (c.speed < 1) j.J.wait.add(j); break; } // at a red light
        const l = this.chain(c, i); c.room = nose > j.s0 + .3 || this.room(c, j.s0, l[l.length - 1].s1, c.jx[i + l.length]);
        if (nose > j.s0 + .3 || c.room && l.every(q => this.way(c, q))) { for (const q of l) { q.J.in.add(q); q.J.wait.delete(q); q.ch = q !== j; } c.wait = c.block = 0; } else { want = Math.min(want, stopAt(j.s0 - nose - .3)); if (c.speed < 1) { for (const q of l) q.J.wait.add(q); c.wait = (c.wait || 0) + dt; if (!c.room && (c.block = (c.block || 0) + dt) > 9) { c.block = -4; this.rethink(c, i); } } break; } }
      if (c.jx.length && c.jx[0].gone) c.jx = c.jx.filter(j => !j.gone);
      c.still = c.speed < .15 ? c.still + dt : 0;
      if (c.stop && c.end - c.s < c.l * .5 + 1) { this.free(c); c.out = true; c.x = c.z = 1e5; continue; }
      c.speed += Math.max(-(gap < c.speed * c.speed / 7 + 1.5 || c.jx.some(j => !j.J.in.has(j) && j.s0 > nose && j.s0 - nose < c.speed * c.speed / 8) ? 9 : 4.5) * dt, Math.min((c.big ? 1.5 : 2.2) * dt, want - c.speed)); if (c.speed < .02) { c.speed = 0; if (!want) { dress(c, dt, 0); continue; } }
      const s0 = c.s, was = { x: c.x, z: c.z, yaw: c.yaw, w: c.w, l: c.l }; c.s += Math.max(0, c.speed) * dt; if (c.off) c.off = Math.abs(c.off) < .02 ? 0 : c.off * (1 - Math.min(1, (c.s - s0) / 16)); this.lay(c);
      for (const o of this.around(c, 26)) { const t = touch(c, o); if (t && t > touch(was, o)) { c.s = s0; c.speed = 0; this.lay(c); break; } } dress(c, dt, c.s - s0); // never into anybody, whatever happens
      this.grow(c);
    }
  }
}

// a train that runs back and forth along any line of points
export class Line {
  constructor(scene, kit, lights, flat, y, n = 8) {
    const p = []; for (let i = 0; i < flat.length; i += 2) p.push([flat[i], flat[i + 1]]); this.path = path(p); this.y = y; this.n = n; this.dir = 1; this.blue = true; this.s = this.path.len * .3; this.wait = 0; this.speed = 14; this.g = new THREE.Group(); scene.add(this.g); this.c = []; const light = litBy(lights);
    for (let i = 0; i < n; i++) { const h = new THREE.Group(); const k = i === 0 || i === n - 1 ? '_cab' : '_mid', a = kit.parts['train' + k].clone(), b = kit.parts['trainr' + k].clone(); h.add(a, b); h.ways = [a, b]; this.g.add(h); this.c.push(h); light(h); } this.place();
  }
  place() { const L = this.path.len, o = {}; for (let i = 0; i < this.n; i++) { const h = this.c[i], s = this.s - 10 - i * 20, u = this.dir > 0 ? s : L - s; if (s < 9 || s > L - 9) { h.visible = false; continue; } h.visible = true; h.ways[0].visible = this.dir > 0 === this.blue; h.ways[1].visible = !h.ways[0].visible; const a = this.path.at(Math.min(L, u + 7), o), ax = a.x, az = a.z, b = this.path.at(Math.max(0, u - 7), o); h.position.set((ax + b.x) / 2, this.y, (az + b.z) / 2); h.rotation.y = Math.atan2(ax - b.x, az - b.z) + (this.dir > 0 ? 0 : Math.PI) + (i === this.n - 1 ? Math.PI : 0); } }
  stage(x, z, x2, z2) { const o = {}, u = this.path.near(x, z), a = this.path.at(u, o).a; this.dir = Math.sin(a) * (x2 - x) + Math.cos(a) * (z2 - z) > 0 ? 1 : -1; this.s = (this.dir > 0 ? u : this.path.len - u) + 20; this.wait = 0; this.place(); } // front of the train at x, z, heading for x2, z2
  dist(x, z) { let d = 999; if (this.wait <= 0) for (const h of this.c) if (h.visible) d = Math.min(d, Math.hypot(h.position.x - x, h.position.z - z)); return d; }
  update(dt) { if (this.wait > 0) { this.wait -= dt; return; } this.s += this.speed * dt; if (this.s > this.path.len + this.n * 20 + 20) { this.s = 0; this.dir *= -1; this.wait = 10 + Math.random() * 15; } this.place(); }
}
