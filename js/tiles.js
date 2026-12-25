// London, a piece at a time. tools/blender/tiles.py cuts the city into 512 m squares (assets/london/t/a_b.bin). The ones round you are fetched and unpacked by a worker,
// then put together a little per frame; the ones you leave behind are taken away again. Beyond them stands a skyline of plain boxes.
import { LITE } from './device.js';

function worker() { // runs by itself: fetches a tile, unpacks it, hands it over
  const grow = (src, at, n, k, w, T, out, step, m) => { // numbers were stored as steps from the one before, low bytes and high bytes apart
    const N = n * k, bits = w * 8; for (let c = 0; c < k; c++) { let v = 0; const o = at + c * n; for (let i = 0; i < n; i++) { let d = src[o + i]; for (let b = 1; b < w; b++) d |= src[o + i + b * N] << 8 * b; v = (v + d) | 0; if (bits < 32) v &= (1 << bits) - 1; out[i * step + c] = v; } } return at + N * w; };
  self.onmessage = async ({ data: { key, url } }) => { try {
    const r = await fetch(url); if (!r.ok) throw new Error(r.status + ' ' + url); const buf = await r.arrayBuffer(), n = new DataView(buf).getUint32(4, true);
    const [raw, light] = await Promise.all([new Response(new Blob([new Uint8Array(buf, 8, n)]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), createImageBitmap(new Blob([new Uint8Array(buf, 8 + n)], { type: 'image/webp' }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })]);
    const jl = new DataView(raw).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 4, jl))), B = 4 + jl, u8 = new Uint8Array(raw), move = [light], f32 = ([o, l]) => { const a = new Float32Array(raw.slice(B + o, B + o + l)); move.push(a.buffer); return a; };
    for (const c of J.chunks) { const V = c.n; let at = B + c.d[0]; c.P = new Int16Array(V * 4); c.N = new Int8Array(V * 4); c.U = new Int16Array(V * 2); c.A = new Uint8Array(V * 4); c.I = c.w === 2 ? new Uint16Array(c.i) : new Uint32Array(c.i);
      at = grow(u8, at, V, 3, 2, 0, c.P, 4); at = grow(u8, at, V, 3, 1, 0, c.N, 4); at = grow(u8, at, V, 2, 2, 0, c.U, 2); at = grow(u8, at, V, 4, 1, 0, c.A, 4); grow(u8, at, c.i, 1, c.w, 0, c.I, 1); move.push(c.P.buffer, c.N.buffer, c.U.buffer, c.A.buffer, c.I.buffer); }
    const cls = new Uint8Array(raw.slice(B + J.cls[0], B + J.cls[0] + J.cls[1])), W = Math.sqrt(cls.length); for (let i = W; i < cls.length; i++) cls[i] += cls[i - W]; J.cls = cls; J.wet = new Uint8Array(raw.slice(B + J.wet[0], B + J.wet[0] + J.wet[1])); move.push(cls.buffer, J.wet.buffer);
    J.col = f32(J.col); J.lights = f32(J.lights); for (const k in J.props) J.props[k] = f32(J.props[k]); J.light = light; self.postMessage({ key, J, size: buf.byteLength }, move);
  } catch (e) { self.postMessage({ key, err: String(e.message || e) }); } };
}

export const TL = 512, NEARBY = LITE ? 420 : 620, LEAVE = NEARBY + 110; // metres: how far round you the city is kept whole
export const key = (a, b) => a + '_' + b, tileOf = (x, z) => key(Math.floor(x / TL), Math.floor(z / TL));
const away = (t, x, z) => Math.hypot(Math.max(t.a * TL - x, 0, x - (t.a + 1) * TL), Math.max(t.b * TL - z, 0, z - (t.b + 1) * TL)); // from you to the nearest edge of a square

export class Tiles {
  // index: { 'a_b': [version, bytes] }. floor(tile): the ground and its walls, enough to know where you can stand. build(tile): a generator that puts up everything else, bit by bit. drop(tile): takes it all away
  constructor(url, index, { floor, build, drop, done }) {
    Object.assign(this, { url, index, floor, build, drop, done }); this.all = new Map(); this.job = null; this.waits = []; this.hold = []; this.ms = LITE ? 2.5 : 3.5; this.max = 0;
    const src = URL.createObjectURL(new Blob([`(${worker})()`], { type: 'text/javascript' })); this.pool = Array.from({ length: LITE ? 1 : 2 }, () => { const w = new Worker(src); w.busy = 0; w.onmessage = e => { w.busy--; this.got(e.data); }; return w; });
  }
  tile(x, z) { return this.all.get(tileOf(x, z)); }
  has(x, z) { return tileOf(x, z) in this.index; }
  ready(x, z) { const k = tileOf(x, z), t = this.all.get(k); return !(k in this.index) || !!t && t.state >= 2; } // can you stand there?
  whole(x, z, r) { for (const k of this.within(x, z, r)) if ((this.all.get(k)?.state || 0) < 3) return false; return true; }
  within(x, z, r) { const o = []; for (let a = Math.floor((x - r) / TL); a <= Math.floor((x + r) / TL); a++) for (let b = Math.floor((z - r) / TL); b <= Math.floor((z + r) / TL); b++) if (key(a, b) in this.index && away({ a, b }, x, z) < r) o.push(key(a, b)); return o; }
  ask(k) { if (this.all.has(k)) return; const [a, b] = k.split('_').map(Number), t = { k, a, b, state: 0, tries: 0 }; this.all.set(k, t); this.send(t); }
  send(t) { const w = this.pool.reduce((p, q) => q.busy < p.busy ? q : p); w.busy++; t.asked = performance.now(); w.postMessage({ key: t.k, url: `${this.url}${t.k}.bin?${this.index[t.k][0]}` }); }
  got({ key: k, J, err, size }) { const t = this.all.get(k); if (!t || t.state) { J?.light?.close?.(); return; } if (err) { console.warn('tile', k, err); if (++t.tries < 6) setTimeout(() => this.all.get(k) === t && this.send(t), 600 * t.tries); else this.all.delete(k); return; } this.bytes = (this.bytes || 0) + size; Object.assign(t, J, { state: 1 }); this.told?.(this); }
  // resolves once the squares within r of (x, z) are there: just the ground, or everything
  need(x, z, r, whole = false) { const L = this.within(x, z, r); L.forEach(k => this.ask(k)); return new Promise(ok => { this.waits.push({ L, whole, ok, x, z, r }); this.check(); }); }
  check() { this.waits = this.waits.filter(w => { for (const k of w.L) if (!this.all.has(k)) this.ask(k); if (w.L.some(k => (this.all.get(k)?.state || 0) < (w.whole ? 3 : 2))) return true; w.ok(true); return false; }); }
  lay(t) { this.floor(t); t.state = 2; } // the ground: quick, and all at once
  // called every frame. all = true: no saving time (used at the start, behind the loading screen)
  tick(x, z, all = false) {
    const t0 = performance.now(), ms = all ? 1e9 : this.ms, want = this.within(x, z, NEARBY).map(k => { const [a, b] = k.split('_').map(Number); return [away({ a, b }, x, z), k]; }).sort((p, q) => p[0] - q[0]);
    const flying = [...this.all.values()].filter(t => !t.state).length; let free = (all ? 99 : 4) - flying; for (const [, k] of want) if (free > 0 && !this.all.has(k)) { this.ask(k); free--; }
    for (const t of this.all.values()) if (t.state === 1 && performance.now() - t0 < ms) { this.lay(t); if (!all) break; }
    while (performance.now() - t0 < ms) {
      if (!this.job) { const next = want.map(([, k]) => this.all.get(k)).find(t => t?.state === 2); if (!next) break; this.job = { t: next, g: this.build(next) }; }
      const r = this.job.g.next(); if (r.done) { this.job.t.state = 3; this.job = null; this.dirty = true; if (!all) break; }
    }
    if (this.dirty && !this.job) { this.dirty = false; this.done?.(x, z); }
    if (!all && !this.job && performance.now() - t0 < 1) { const old = [...this.all.values()].find(t => t.state && away(t, x, z) > LEAVE && !this.waits.some(w => w.L.includes(t.k)) && !this.hold.includes(t.k)); if (old) { this.all.delete(old.k); this.drop(old); old.light?.close?.(); this.dirty = true; } }
    if (!(this.beat = (this.beat || 0) + 1 & 63)) for (const t of this.all.values()) if (!t.state && !t.tries && performance.now() - t.asked > 8000) this.send(t); // a download that never came back: ask again
    if (this.waits.length) this.check(); if (!all) this.max = Math.max(this.max * .999, performance.now() - t0);
  }
}
