// Geometry batching (merged per material + chunk), primitive helpers, collision world.
import * as THREE from 'three';

// --- PS2-style vertex snapping, shared by every world material ---
export const SNAP = { value: new THREE.Vector2(240, 180) };
export function ps2(m) {
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uSnap = SNAP;
    sh.vertexShader = 'uniform vec2 uSnap;\n' + sh.vertexShader.replace(
      '#include <project_vertex>',
      `#include <project_vertex>
      { vec4 sp = gl_Position; if (sp.w > 0.0) { sp.xy = floor(sp.xy / sp.w * uSnap + 0.5) / uSnap * sp.w; gl_Position = sp; } }`);
  };
  m.customProgramCacheKey = () => 'ps2';
  return m;
}

let CHUNK = 96;
export function setChunk(v) { CHUNK = v; }
let SEG = 6;
export function setSeg(v) { SEG = v; } // max polygon edge before tessellation (only matters with vertex wobble)
const _c = new THREE.Color();
export function col(hex) { _c.set(hex); return [_c.r, _c.g, _c.b]; }

export class Builder {
  constructor(chunked = true) { this.g = new Map(); this.chunked = chunked; }
  _a(mat, x, z) {
    const k = this.chunked ? mat.id + '|' + Math.floor(x / CHUNK) + '|' + Math.floor(z / CHUNK) : mat.id;
    let a = this.g.get(k);
    if (!a) { a = { mat, p: [], n: [], u: [], c: [] }; this.g.set(k, a); }
    return a;
  }
  // a,b,c,d counter-clockwise seen from the front. uv: [u0,v0,u1,v1] or [[u,v]x4]. cl: [r,g,b] or [[r,g,b]x4]
  quad(mat, a, b, c, d, uv, cl) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
    const vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    let U;
    if (uv.length === 4 && typeof uv[0] === 'number') U = [[uv[0], uv[1]], [uv[2], uv[1]], [uv[2], uv[3]], [uv[0], uv[3]]];
    else U = uv;
    const C = !cl ? [ONE, ONE, ONE, ONE] : (typeof cl[0] === 'number' ? [cl, cl, cl, cl] : cl);
    // Vertex snapping moves each corner by up to a pixel, which tilts a big polygon's plane by a lot
    // in its middle (ground poking through pavements). Tessellate so no polygon is larger than SEG.
    const lu = Math.max(Math.hypot(ux, uy, uz), Math.hypot(c[0] - d[0], c[1] - d[1], c[2] - d[2]));
    const lv = Math.max(Math.hypot(vx, vy, vz), Math.hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2]));
    const nu = Math.min(64, Math.max(1, Math.ceil(lu / SEG))), nv = Math.min(64, Math.max(1, Math.ceil(lv / SEG)));
    const Q = [a, b, c, d];
    const lerp4 = (arr, s, t, k) => (arr[0][k] * (1 - s) + arr[1][k] * s) * (1 - t) + (arr[3][k] * (1 - s) + arr[2][k] * s) * t;
    const pt = (s, t) => [lerp4(Q, s, t, 0), lerp4(Q, s, t, 1), lerp4(Q, s, t, 2), lerp4(U, s, t, 0), lerp4(U, s, t, 1), lerp4(C, s, t, 0), lerp4(C, s, t, 1), lerp4(C, s, t, 2)];
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
      const s0 = i / nu, s1 = (i + 1) / nu, t0 = j / nv, t1 = (j + 1) / nv;
      const V = [pt(s0, t0), pt(s1, t0), pt(s1, t1), pt(s0, t1)];
      const A = this._a(mat, (V[0][0] + V[2][0]) / 2, (V[0][2] + V[2][2]) / 2);
      for (const k of [0, 1, 2, 0, 2, 3]) {
        const P = V[k];
        A.p.push(P[0], P[1], P[2]); A.n.push(nx, ny, nz); A.u.push(P[3], P[4]); A.c.push(P[5], P[6], P[7]);
      }
    }
  }
  tri(mat, a, b, c, uv, cl) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
    const vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    const A = this._a(mat, (a[0] + b[0] + c[0]) / 3, (a[2] + b[2] + c[2]) / 3);
    const P = [a, b, c];
    for (let i = 0; i < 3; i++) {
      A.p.push(P[i][0], P[i][1], P[i][2]); A.n.push(nx, ny, nz); A.u.push(uv[i][0], uv[i][1]);
      const cc = cl || [1, 1, 1]; A.c.push(cc[0], cc[1], cc[2]);
    }
  }
  build(parent, opts = {}) {
    const meshes = [];
    for (const a of this.g.values()) {
      if (!a.p.length) continue;
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(a.p, 3));
      geo.setAttribute('normal', new THREE.Float32BufferAttribute(a.n, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(a.u, 2));
      geo.setAttribute('color', new THREE.Float32BufferAttribute(a.c, 3));
      geo.computeBoundingSphere();
      const m = new THREE.Mesh(geo, a.mat);
      if (a.mat.userData.order) m.renderOrder = a.mat.userData.order;
      if (opts.static !== false) { m.matrixAutoUpdate = false; m.updateMatrix(); }
      parent.add(m); meshes.push(m);
    }
    this.g.clear();
    return meshes;
  }
}

// ---------- primitives ----------
const ONE = [1, 1, 1];
function mul(c, k) { return [c[0] * k, c[1] * k, c[2] * k]; }

// Box with base at y. o: { m, side, top, bottom, faces:{s,n,e,w,t}, r, tint, ao, uo }
export function box(B, x, y, z, w, h, d, o = {}) {
  const r = o.r || 0, cs = Math.cos(r), sn = Math.sin(r), hw = w / 2, hd = d / 2, y0 = y, y1 = y + h;
  const T = (lx, ly, lz) => [x + lx * cs + lz * sn, ly, z - lx * sn + lz * cs];
  const tint = o.tint ? (typeof o.tint === 'number' || typeof o.tint === 'string' ? col(o.tint) : o.tint) : ONE;
  const ao = o.ao ?? (y0 < 1 ? 0.62 : 0.9);
  const bot = mul(tint, ao), topc = tint;
  const F = [['s', [-hw, hd], [hw, hd], w], ['n', [hw, -hd], [-hw, -hd], w], ['e', [hw, hd], [hw, -hd], d], ['w', [-hw, -hd], [-hw, hd], d]];
  for (const [k, L, Rr, fw] of F) {
    let f = o.faces && k in o.faces ? o.faces[k] : (o.side ?? o.m);
    if (f === false || f == null) continue;
    if (f.isMaterial) f = { m: f };
    const m = f.m || o.side || o.m;
    const ts = f.ts || m.userData.ts || 1;
    let uv;
    if (f.uv) uv = f.uv;
    else { const uo = f.uo ?? o.uo ?? 0; uv = [uo, y0 / ts, uo + fw / ts, y1 / ts]; }
    const cl = f.tint ? (() => { const t = col(f.tint); return [mul(t, ao), mul(t, ao), t, t]; })() : [bot, bot, topc, topc];
    B.quad(m, T(L[0], y0, L[1]), T(Rr[0], y0, Rr[1]), T(Rr[0], y1, Rr[1]), T(L[0], y1, L[1]), uv, cl);
  }
  const tf = o.faces && 't' in o.faces ? o.faces.t : (o.top ?? o.m);
  if (tf) {
    const f = tf.isMaterial ? { m: tf } : tf;
    const m = f.m, ts = f.ts || m.userData.ts || 1;
    const P = [T(-hw, y1, hd), T(hw, y1, hd), T(hw, y1, -hd), T(-hw, y1, -hd)];
    const uv = f.uv || P.map(p => [p[0] / ts, -p[2] / ts]);
    B.quad(m, P[0], P[1], P[2], P[3], uv, f.tint ? col(f.tint) : topc);
  }
  if (o.bottom) {
    const m = o.bottom, ts = m.userData.ts || 1;
    const P = [T(-hw, y0, -hd), T(hw, y0, -hd), T(hw, y0, hd), T(-hw, y0, hd)];
    B.quad(m, P[0], P[1], P[2], P[3], P.map(p => [p[0] / ts, p[2] / ts]), mul(tint, 0.8));
  }
}

// Cylinder / cone frustum
export function cyl(B, m, x, y, z, r0, r1, h, seg = 8, o = {}) {
  const ts = m.userData.ts || 1, tint = o.tint ? col(o.tint) : ONE;
  const circ = 2 * Math.PI * Math.max(r0, r1);
  for (let i = 0; i < seg; i++) {
    const a0 = (i / seg) * Math.PI * 2, a1 = ((i + 1) / seg) * Math.PI * 2;
    const p = (a, r, yy) => [x + Math.cos(a) * r, yy, z - Math.sin(a) * r];
    const u0 = (i / seg) * circ / ts, u1 = ((i + 1) / seg) * circ / ts;
    B.quad(m, p(a0, r0, y), p(a1, r0, y), p(a1, r1, y + h), p(a0, r1, y + h), o.uv || [u0, y / ts, u1, (y + h) / ts], o.ao === false ? tint : [mul(tint, 0.75), mul(tint, 0.75), tint, tint]);
    if (o.cap !== false && r1 > 0.001) B.tri(o.capM || m, [x, y + h, z], p(a0, r1, y + h), p(a1, r1, y + h), [[0.5, 0.5], [0.5 + Math.cos(a0) * 0.5, 0.5 + Math.sin(a0) * 0.5], [0.5 + Math.cos(a1) * 0.5, 0.5 + Math.sin(a1) * 0.5]], tint);
  }
}

// Gable roof, ridge along local x
export function gable(B, mRoof, mWall, x, y, z, w, d, h, r = 0, ov = 0.3, tint) {
  const cs = Math.cos(r), sn = Math.sin(r), hw = w / 2, hd = d / 2;
  const T = (lx, ly, lz) => [x + lx * cs + lz * sn, ly, z - lx * sn + lz * cs];
  const ts = mRoof.userData.ts || 2, sl = Math.hypot(hd + ov, h);
  const tc = tint ? col(tint) : ONE;
  B.quad(mRoof, T(-hw - ov, y - ov * 0.4, hd + ov), T(hw + ov, y - ov * 0.4, hd + ov), T(hw + ov, y + h, 0), T(-hw - ov, y + h, 0), [0, 0, (w + 2 * ov) / ts, sl / ts], tc);
  B.quad(mRoof, T(hw + ov, y - ov * 0.4, -hd - ov), T(-hw - ov, y - ov * 0.4, -hd - ov), T(-hw - ov, y + h, 0), T(hw + ov, y + h, 0), [0, 0, (w + 2 * ov) / ts, sl / ts], tc);
  if (mWall) {
    const wt = mWall.userData.ts || 2;
    B.tri(mWall, T(hw, y, hd), T(hw, y, -hd), T(hw, y + h, 0), [[0, y / wt], [d / wt, y / wt], [d / 2 / wt, (y + h) / wt]]);
    B.tri(mWall, T(-hw, y, -hd), T(-hw, y, hd), T(-hw, y + h, 0), [[0, y / wt], [d / wt, y / wt], [d / 2 / wt, (y + h) / wt]]);
  }
}

// Hemisphere-ish dome
export function dome(B, m, x, y, z, r, sy = 1, seg = 16, rings = 6, o = {}) {
  const tint = o.tint ? col(o.tint) : ONE;
  for (let j = 0; j < rings; j++) {
    const t0 = (j / rings) * Math.PI / 2, t1 = ((j + 1) / rings) * Math.PI / 2;
    for (let i = 0; i < seg; i++) {
      const a0 = (i / seg) * Math.PI * 2, a1 = ((i + 1) / seg) * Math.PI * 2;
      const p = (a, t) => [x + Math.cos(a) * Math.cos(t) * r, y + Math.sin(t) * r * sy, z - Math.sin(a) * Math.cos(t) * r];
      const uv = [i / seg * 4, j / rings * 2, (i + 1) / seg * 4, (j + 1) / rings * 2];
      if (j === rings - 1) B.tri(m, p(a0, t0), p(a1, t0), [x, y + r * sy, z], [[uv[0], uv[1]], [uv[2], uv[1]], [(uv[0] + uv[2]) / 2, uv[3]]], tint);
      else B.quad(m, p(a0, t0), p(a1, t0), p(a1, t1), p(a0, t1), uv, tint);
    }
  }
}

// Flat quad on ground (or any horizontal plane)
export function flat(B, m, x, y, z, w, d, r = 0, uv, tint) {
  const cs = Math.cos(r), sn = Math.sin(r), hw = w / 2, hd = d / 2;
  const T = (lx, lz) => [x + lx * cs + lz * sn, y, z - lx * sn + lz * cs];
  const P = [T(-hw, hd), T(hw, hd), T(hw, -hd), T(-hw, -hd)];
  const ts = m.userData.ts || 1;
  B.quad(m, P[0], P[1], P[2], P[3], uv || P.map(p => [p[0] / ts, -p[2] / ts]), tint ? col(tint) : ONE);
}

// Vertical quad (decal/sign/fence). Centered at x,z with base y, facing local +z rotated by r
export function panel(B, m, x, y, z, w, h, r = 0, uv, tint, double = false) {
  const cs = Math.cos(r), sn = Math.sin(r), hw = w / 2;
  const T = (lx, ly) => [x + lx * cs, ly, z - lx * sn];
  const ts = m.userData.ts || 1;
  const U = uv || [0, y / ts, w / ts, (y + h) / ts];
  const c = tint ? col(tint) : ONE;
  B.quad(m, T(-hw, y), T(hw, y), T(hw, y + h), T(-hw, y + h), U, c);
  if (double) B.quad(m, T(hw, y), T(-hw, y), T(-hw, y + h), T(hw, y + h), [U[2], U[1], U[0], U[3]], c);
}

// ---------- collision ----------
export class Phys {
  constructor() { this.cell = 16; this.grid = new Map(); this.n = 0; this.base = null; } // base(x,z): terrain height (kerbs, roads)
  add(x, z, w, d, r, y0, y1, tag) {
    const c = { x, z, hw: w / 2, hd: d / 2, r, cs: Math.cos(r), sn: Math.sin(r), y0, y1, tag, id: this.n++ };
    const ex = Math.abs(c.hw * c.cs) + Math.abs(c.hd * c.sn), ez = Math.abs(c.hw * c.sn) + Math.abs(c.hd * c.cs);
    const S = this.cell;
    for (let i = Math.floor((x - ex) / S); i <= Math.floor((x + ex) / S); i++)
      for (let j = Math.floor((z - ez) / S); j <= Math.floor((z + ez) / S); j++) {
        const k = i * 73856 + j; let l = this.grid.get(k); if (!l) { l = []; this.grid.set(k, l); } l.push(c);
      }
    return c;
  }
  remove(c) { const ex = Math.abs(c.hw * c.cs) + Math.abs(c.hd * c.sn), ez = Math.abs(c.hw * c.sn) + Math.abs(c.hd * c.cs), S = this.cell; for (let i = Math.floor((c.x - ex) / S); i <= Math.floor((c.x + ex) / S); i++) for (let j = Math.floor((c.z - ez) / S); j <= Math.floor((c.z + ez) / S); j++) { const k = i * 73856 + j, l = this.grid.get(k), n = l ? l.indexOf(c) : -1; if (n < 0) continue; if (l.length === 1) this.grid.delete(k); else { l[n] = l[l.length - 1]; l.pop(); } } }
  near(x, z) { return this.grid.get(Math.floor(x / this.cell) * 73856 + Math.floor(z / this.cell)) || []; }
  local(c, x, z) { const dx = x - c.x, dz = z - c.z; return [dx * c.cs - dz * c.sn, dx * c.sn + dz * c.cs]; }
  ground(x, z, feet, step = 0.45) {
    let g = this.base ? this.base(x, z) : 0;
    for (const c of this.near(x, z)) {
      if (c.y1 > feet + step || c.y1 <= g) continue;
      const [lx, lz] = this.local(c, x, z);
      if (Math.abs(lx) <= c.hw && Math.abs(lz) <= c.hd) g = c.y1;
    }
    return g;
  }
  ceiling(x, z, feet) {
    let cl = 1e9;
    for (const c of this.near(x, z)) {
      if (c.y0 < feet + 0.5) continue;
      const [lx, lz] = this.local(c, x, z);
      if (Math.abs(lx) <= c.hw && Math.abs(lz) <= c.hd) cl = Math.min(cl, c.y0);
    }
    return cl;
  }
  // push circle out of boxes it overlaps vertically
  resolve(p, rad, feet, head, step = 0.45) {
    for (let it = 0; it < 3; it++) {
      let moved = false;
      const seen = new Set();
      for (const off of [[0, 0], [rad, 0], [-rad, 0], [0, rad], [0, -rad]]) {
        for (const c of this.near(p.x + off[0], p.z + off[1])) {
          if (seen.has(c.id)) continue; seen.add(c.id);
          if (c.y1 <= feet + step || c.y0 >= head) continue;
          let [lx, lz] = this.local(c, p.x, p.z);
          const cx = Math.max(-c.hw, Math.min(c.hw, lx)), cz = Math.max(-c.hd, Math.min(c.hd, lz));
          let dx = lx - cx, dz = lz - cz; const d2 = dx * dx + dz * dz;
          if (d2 >= rad * rad) continue;
          if (d2 > 1e-9) { const d = Math.sqrt(d2); lx = cx + dx / d * rad; lz = cz + dz / d * rad; }
          else {
            const px = c.hw - Math.abs(lx), pz = c.hd - Math.abs(lz);
            if (px < pz) lx = Math.sign(lx || 1) * (c.hw + rad); else lz = Math.sign(lz || 1) * (c.hd + rad);
          }
          p.x = c.x + lx * c.cs + lz * c.sn; p.z = c.z - lx * c.sn + lz * c.cs; moved = true;
        }
      }
      if (!moved) break;
    }
  }
  // is a point inside something solid (for camera)
  solidAt(x, y, z) {
    for (const c of this.near(x, z)) {
      if (y < c.y0 || y > c.y1) continue;
      const [lx, lz] = this.local(c, x, z);
      if (Math.abs(lx) <= c.hw && Math.abs(lz) <= c.hd) return true;
    }
    return false;
  }
}
