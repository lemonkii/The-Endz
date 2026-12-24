// London landmarks seen across and along the river: Westminster with Elizabeth Tower, the City cluster,
// Tower Bridge, the London Eye and the Shard. Low-poly models with painted textures, floodlit at night.
// Built once by world.js (farBank) with a context of shared lists so lights, halos and reflections join in.
import * as THREE from 'three';
import { mkCanvas, toTex, rng, grain, shade, pick } from './textures.js';
import { Builder, box, cyl, dome, ps2 } from './builder.js';

let R, ctx;

// ---------------------------------------------------------------- textures
function pair(w, h) { const [c, g] = mkCanvas(w, h), [ec, e] = mkCanvas(w, h); e.fillStyle = '#000'; e.fillRect(0, 0, w, h); return { c, g, ec, e, w, h }; }
function mat(P, o = {}) {
  const { ts = 1, ...rest } = o;
  const m = new THREE.MeshLambertMaterial({ map: toTex(P.c), emissiveMap: toTex(P.ec), emissive: 0xffffff, vertexColors: true, fog: false, side: THREE.DoubleSide, ...rest });
  m.userData.ts = ts; ps2(m); ctx.nightMats.push(m); return m;
}
// floodlit gothic stone: buttresses, string courses, pointed lancet windows (tile = 8 m square)
function gothicTex({ stone = '#c9b68c', lit = 0.18, flood = 0.6, floodCol = '#ffc870', win = 1 } = {}) {
  const P = pair(128, 128), { g, e, w, h } = P;
  g.fillStyle = stone; g.fillRect(0, 0, w, h); grain(g, w, h, 16, R);
  for (let x = 0; x < w; x += 16) { g.fillStyle = shade(stone, -0.28); g.fillRect(x, 0, 3, h); g.fillStyle = shade(stone, 0.18); g.fillRect(x + 3, 0, 1, h); }
  for (let y = 0; y < h; y += 64) { g.fillStyle = shade(stone, -0.32); g.fillRect(0, y, w, 3); g.fillStyle = shade(stone, 0.12); g.fillRect(0, y + 3, w, 1); }
  for (let y = 0; y < h; y += 8) { g.fillStyle = 'rgba(0,0,0,0.06)'; g.fillRect(0, y, w, 1); }
  // floodlight = the stone itself glowing warm
  e.globalAlpha = flood; e.drawImage(P.c, 0, 0); e.globalAlpha = 1;
  e.globalCompositeOperation = 'multiply'; e.fillStyle = floodCol; e.fillRect(0, 0, w, h); e.globalCompositeOperation = 'source-over';
  for (let x = 0; x < w; x += 16) for (let y = 0; y < h; y += 64) {
    if (R() > win) { g.fillStyle = shade(stone, -0.12); g.fillRect(x + 5, y + 18, 9, 30); g.fillStyle = shade(stone, 0.08); g.fillRect(x + 6, y + 19, 7, 28); continue; }
    const on = R() < lit, cg = on ? pick(R, ['#ffe0a0', '#ffd890', '#fff0c8']) : '#22242c';
    const wx = x + 6, wy = y + 14, ww = 7, wh = 38;
    for (const [ctx2, col2] of [[g, cg], [e, on ? cg : '#000']]) {
      ctx2.fillStyle = col2; ctx2.fillRect(wx, wy + 4, ww, wh - 4);
      ctx2.beginPath(); ctx2.moveTo(wx, wy + 4); ctx2.lineTo(wx + ww / 2, wy - 1); ctx2.lineTo(wx + ww, wy + 4); ctx2.fill();
    }
    g.fillStyle = shade(stone, -0.1); g.fillRect(wx, wy + 22, ww, 1); g.fillRect(wx + 3, wy + 4, 1, wh - 4);
  }
  return P;
}
// lit clock dial; hands at 1:12
function clockTex() {
  const P = pair(128, 128), { g, e } = P;
  for (const c of [g, e]) {
    c.fillStyle = '#2a2418'; c.fillRect(0, 0, 128, 128);
    c.fillStyle = '#a88a40'; c.fillRect(4, 4, 120, 120);
    c.fillStyle = '#1a1610'; c.fillRect(10, 10, 108, 108);
    c.fillStyle = '#f2e8c8'; c.beginPath(); c.arc(64, 64, 50, 0, 7); c.fill();
    c.strokeStyle = '#1a1610'; c.lineWidth = 3; c.beginPath(); c.arc(64, 64, 50, 0, 7); c.stroke();
    c.fillStyle = '#1a1610';
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; c.save(); c.translate(64 + Math.sin(a) * 42, 64 - Math.cos(a) * 42); c.rotate(a); c.fillRect(-2, -5, 4, 10); c.restore(); }
    const hand = (a, len, wd) => { c.save(); c.translate(64, 64); c.rotate(a); c.fillRect(-wd / 2, -len, wd, len + 6); c.restore(); };
    hand((1 + 12 / 60) / 12 * Math.PI * 2, 26, 5); hand(12 / 60 * Math.PI * 2, 38, 3);
  }
  return P;
}
// curtain-wall glass with floor bands; lit panes in clusters (tile = 16 m x 32 m)
function glassTex({ glass = '#3a4858', mull = '#1a222c', lit = 0.3, cols = ['#e8f0ff', '#dce8f6', '#fff2d8'] } = {}) {
  const P = pair(64, 128), { g, e, w, h } = P;
  g.fillStyle = glass; g.fillRect(0, 0, w, h);
  const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, 'rgba(255,255,255,0.08)'); gr.addColorStop(1, 'rgba(0,0,0,0.15)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 16) {
    const occ = R() < 0.3 ? 0.03 : lit * (0.4 + R() * 1.2), c = pick(R, cols);
    let run = 0, on = false;
    for (let x = 0; x < w; x += 6) {
      if (run <= 0) { on = R() < occ; run = 1 + (R() * 4 | 0); } run--;
      if (on) { g.fillStyle = c; e.fillStyle = shade(c, -0.15); g.fillRect(x, y + 3, 6, 11); e.fillRect(x, y + 3, 6, 11); }
    }
    g.fillStyle = mull; g.fillRect(0, y, w, 2);
  }
  for (let x = 0; x < w; x += 6) { g.fillStyle = mull; e.fillStyle = '#000'; g.fillRect(x, 0, 1, h); e.fillRect(x, 0, 1, h); }
  return P;
}
// diagrid with dark spiral bands (Gherkin)
function diagridTex() {
  const P = pair(128, 128), { g, e, w, h } = P;
  g.fillStyle = '#2c3844'; g.fillRect(0, 0, w, h);
  for (let k = -h; k < w + h; k += 64) { g.fillStyle = '#121a22'; g.beginPath(); g.moveTo(k, 0); g.lineTo(k + 22, 0); g.lineTo(k + 22 + h, h); g.lineTo(k + h, h); g.fill(); }
  for (let i = 0; i < 90; i++) { const x = (R() * 8 | 0) * 16, y = (R() * 8 | 0) * 16; const c = pick(R, ['#e8f0ff', '#fff0d0', '#d8e8ff']); g.fillStyle = c; e.fillStyle = c; g.fillRect(x + 4, y + 4, 8, 8); e.fillRect(x + 4, y + 4, 8, 8); }
  g.strokeStyle = '#4e5c6a'; g.lineWidth = 1.5; e.strokeStyle = '#000';
  for (let k = -h; k <= w + h; k += 16) for (const c2 of [g]) { c2.beginPath(); c2.moveTo(k, 0); c2.lineTo(k + h, h); c2.stroke(); c2.beginPath(); c2.moveTo(k, 0); c2.lineTo(k - h, h); c2.stroke(); }
  return P;
}
// painted steel lattice (Tower Bridge walkways, Eye rim): lit at night
function steelTex(base = '#7aa8d0', glowA = 0.5) {
  const P = pair(64, 32), { g, e, w, h } = P;
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  g.strokeStyle = shade(base, -0.45); g.lineWidth = 2;
  for (let x = 0; x < w; x += 16) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 16, h); g.moveTo(x + 16, 0); g.lineTo(x, h); g.stroke(); }
  g.fillStyle = shade(base, -0.5); g.fillRect(0, 0, w, 3); g.fillRect(0, h - 3, w, 3);
  e.globalAlpha = glowA; e.drawImage(P.c, 0, 0); e.globalAlpha = 1;
  return P;
}

// ---------------------------------------------------------------- geometry helpers
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const nrm = (a, s = 1) => { const l = Math.hypot(...a) || 1; return [a[0] / l * s, a[1] / l * s, a[2] / l * s]; };
const add = (...v) => v.reduce((p, q) => [p[0] + q[0], p[1] + q[1], p[2] + q[2]]);
// square-section beam between two points
function beam(B, m, a, b, t, tint) {
  const d = sub(b, a), up = Math.abs(d[1]) > Math.hypot(d[0], d[2]) * 4 ? [1, 0, 0] : [0, 1, 0];
  const s1 = nrm(crs(d, up), t), s2 = nrm(crs(d, s1), t);
  const C = (p, i, j) => add(p, i ? s1 : s1.map(v => -v), j ? s2 : s2.map(v => -v));
  const L = Math.hypot(...d);
  const corners = [[0, 0], [1, 0], [1, 1], [0, 1]];
  for (let k = 0; k < 4; k++) { const [i0, j0] = corners[k], [i1, j1] = corners[(k + 1) % 4];
    B.quad(m, C(a, i0, j0), C(a, i1, j1), C(b, i1, j1), C(b, i0, j0), [0, 0, 1, L / (m.userData.ts || 1)], tint); }
}
// lathe: rings [[r, y], ...] around a vertical axis
function lathe(B, m, x, z, rings, seg, y0, uRep = 4, vRep = 4) {
  const H = rings[rings.length - 1][1];
  for (let j = 0; j < rings.length - 1; j++) for (let i = 0; i < seg; i++) {
    const [ra, ya] = rings[j], [rb, yb] = rings[j + 1], a0 = i / seg * Math.PI * 2, a1 = (i + 1) / seg * Math.PI * 2;
    const p = (r, y, a) => [x + Math.cos(a) * r, y0 + y, z - Math.sin(a) * r];
    B.quad(m, p(ra, ya, a0), p(ra, ya, a1), p(rb, yb, a1), p(rb, yb, a0), [i / seg * uRep, ya / H * vRep, (i + 1) / seg * uRep, yb / H * vRep]);
  }
}
function pyramid(B, m, x, y, z, hw, hd, h, tint) {
  const A = [x, y + h, z], c = [[x - hw, y, z + hd], [x + hw, y, z + hd], [x + hw, y, z - hd], [x - hw, y, z - hd]];
  for (let i = 0; i < 4; i++) B.tri(m, c[i], c[(i + 1) % 4], A, [[0, 0], [1, 0], [0.5, 1]], tint);
}
// tapered quad face from a base edge to a top edge (for leaning facades)
function face(B, m, a, b, c, d, ts) { const w = Math.hypot(...sub(b, a)), hgt = Math.hypot(...sub(d, a)); B.quad(m, a, b, c, d, [0, a[1] / ts, w / ts, a[1] / ts + hgt / ts]); }

// ---------------------------------------------------------------- landmarks (each built around its own base centre)
// Placement X = { x, y, z, r, s }: world = position + rotY(r) * scale * local. Lights and reflections go through pt().
let X = { x: 0, y: 0, z: 0, r: 0, s: 1 };
function pt(lx, ly, lz) { const c = Math.cos(X.r), sn = Math.sin(X.r); return [X.x + (lx * c + lz * sn) * X.s, X.y + ly * X.s, X.z + (-lx * sn + lz * c) * X.s]; }
const H = (lx, ly, lz, c) => ctx.halos.push(...pt(lx, ly, lz), c);
const BLINK = (lx, ly, lz) => ctx.blinkers.push(pt(lx, ly, lz));
const REFL = (lx, lz, c, w, len = 2000) => { if (ctx.noRefl) return; const p = pt(lx, 0, lz); ctx.reflAnchors.push([p[0], p[2], c, w * X.s, len]); };
const MATS = {};
const once = (k, f) => MATS[k] || (MATS[k] = f());

function westminster(B) {
  const stone = once('wStone', () => mat(gothicTex({ lit: 0.08, flood: 0.42, floodCol: '#f2cc98' }), { ts: 8 }));
  const roof = once('wRoof', () => mat(steelTex('#4a5258', 0.08), { ts: 6 })), clock = once('clock', () => mat(clockTex()));
  const gold = once('gold', () => mat(steelTex('#b89a50', 0.5), { ts: 4 }));
  box(B, 0, 0, 0, 190, 24, 30, { m: stone, top: roof, ao: 1 });
  box(B, -10, 0, 28, 150, 20, 26, { m: stone, top: roof, ao: 1 });
  for (let x = -92; x <= 92; x += 8) for (const dz of [-15, 15]) box(B, x, 24, dz, 1.4, 5 + (x % 16 === 0 ? 3 : 0), 1.4, { m: stone, ao: 1 });
  for (const x of [-60, -20, 20, 60]) { box(B, x, 0, -15.5, 10, 30, 6, { m: stone, ao: 1 }); pyramid(B, roof, x, 30, -15.5, 5, 3, 6); }
  cyl(B, stone, 0, 24, 10, 7, 7, 30, 8); cyl(B, roof, 0, 54, 10, 7, 0.3, 34, 8);
  const vx = 108; box(B, vx, 0, 6, 22, 92, 22, { m: stone, top: roof, ao: 1 });
  for (const [dx, dz] of [[-10, -10], [10, -10], [10, 10], [-10, 10]]) { cyl(B, stone, vx + dx, 92, 6 + dz, 1.6, 1.4, 10, 6); cyl(B, gold, vx + dx, 102, 6 + dz, 1.4, 0.1, 5, 6); }
  box(B, vx, 92, 6, 0.3, 14, 0.3, { m: roof });
  // Elizabeth Tower: shaft, clock stage (dials at 1:12), belfry, spire
  const ex = -105, ez = -8, s = 12;
  box(B, ex, 0, ez, s, 56, s, { m: stone, ao: 1 });
  box(B, ex, 56, ez, s + 1.6, 17, s + 1.6, { m: stone, ao: 1 });
  for (const [dx, dz, r] of [[0, (s + 1.6) / 2 + 0.05, 0], [0, -(s + 1.6) / 2 - 0.05, Math.PI], [(s + 1.6) / 2 + 0.05, 0, Math.PI / 2], [-(s + 1.6) / 2 - 0.05, 0, -Math.PI / 2]]) {
    const cs = Math.cos(r), sn = Math.sin(r), hw = 5.6, px = ex + dx, pz = ez + dz;
    const T = (lx, ly) => [px + lx * cs, ly, pz - lx * sn];
    B.quad(clock, T(-hw, 58.5), T(hw, 58.5), T(hw, 69.7), T(-hw, 69.7), [0, 0, 1, 1]);
    H(px + Math.sin(r) * 0.6, 64, pz + Math.cos(r) * 0.6, 0xfff0c8);
  }
  box(B, ex, 73, ez, s - 1, 9, s - 1, { m: gold, ao: 1 });
  pyramid(B, roof, ex, 82, ez, s / 2, s / 2, 16);
  for (const [dx, dz] of [[-5, -5], [5, -5], [5, 5], [-5, 5]]) cyl(B, gold, ex + dx, 82, ez + dz, 0.9, 0.1, 9, 6);
  cyl(B, gold, ex, 98, ez, 0.6, 0.05, 6, 6);
  for (let x = -110; x <= 110; x += 22) REFL(x, -30, 0xffcf80, 9);
}
function gherkin(B) {
  const dg = once('dg', () => mat(diagridTex(), { ts: 1 }));
  lathe(B, dg, 0, 0, [[15, 0], [20, 18], [25, 45], [27, 70], [26, 95], [23, 120], [18, 145], [11, 165], [5, 176], [0, 181]], 28, 0, 6, 10);
  BLINK(0, 183, 0);
}
function walkie(B) {
  const g = once('glassA', () => mat(glassTex({ lit: 0.35 }), { ts: 32 })), Hh = 160;
  const b = [[-22, 0, 13], [22, 0, 13], [22, 0, -13], [-22, 0, -13]], t = [[-30, Hh, 20], [30, Hh, 20], [30, Hh - 12, -15], [-30, Hh - 12, -15]];
  for (let i = 0; i < 4; i++) face(B, g, b[i], b[(i + 1) % 4], t[(i + 1) % 4], t[i], 32);
  B.quad(g, t[0], t[1], t[2], t[3], [0, 0, 1, 1]);
}
function cheesegrater(B) {
  const g = once('glassB', () => mat(glassTex({ glass: '#4a5a52', lit: 0.3, cols: ['#e8f4e8', '#fff0d8'] }), { ts: 32 })), Hh = 225;
  const b = [[-25, 0, 22], [25, 0, 22], [25, 0, -22], [-25, 0, -22]], t = [[-25, Hh, -14], [25, Hh, -14], [25, Hh, -22], [-25, Hh, -22]];
  for (let i = 0; i < 4; i++) face(B, g, b[i], b[(i + 1) % 4], t[(i + 1) % 4], t[i], 32);
  B.quad(g, t[0], t[1], t[2], t[3], [0, 0, 1, 1]);
  BLINK(0, Hh + 2, -18);
}
// Tower Bridge along local z: towers at ±span/2, side spans out to the banks. deckY = road level, waterY = pier base.
function towerBridge(B, o = {}) {
  const span = o.span ?? 82, sideA = o.sideA ?? 116, sideB = o.sideB ?? 120, deckY = o.deckY ?? 11, waterY = o.waterY ?? -4, wk = deckY + 31;
  const stone = once('tbStone', () => mat(gothicTex({ stone: '#b8b0a0', lit: 0.03, flood: 0.5, floodCol: '#ffe8c8', win: 0.3 }), { ts: 8 }));
  const steel = once('tbSteel', () => mat(steelTex('#6a9ccc', 0.65), { ts: 4 })), slate = once('tbSlate', () => mat(steelTex('#3a4048', 0.05), { ts: 6 }));
  const top = deckY + 41;
  for (const tz of [-span / 2, span / 2]) {
    box(B, 0, waterY, tz, 24, deckY - 2 - waterY, 28, { m: stone, ao: 1 });
    // the road runs through the tower between two legs, under a solid upper block
    for (const lx of [-6.4, 6.4]) { box(B, lx, deckY - 2, tz, 3.2, 9.5, 20, { m: stone, ao: 1 }); if (ctx.phys) { const [wx, , wz] = pt(lx, 0, tz); ctx.phys.add(wx, wz, 3.2 * X.s, 20 * X.s, X.r, -6, deckY + 8); } }
    box(B, 0, deckY + 7.5, tz, 16, top - deckY - 7.5, 20, { m: stone, ao: 1, bottom: stone });
    pyramid(B, slate, 0, top, tz, 8, 10, 12);
    for (const [dx, dz] of [[-7, -9], [7, -9], [7, 9], [-7, 9]]) { cyl(B, stone, dx, deckY - 2, tz + dz, 2.3, 2.1, top - deckY + 8, 8); cyl(B, slate, dx, top + 6, tz + dz, 2.4, 0.1, 7, 8); }
    cyl(B, slate, 0, top + 12, tz, 0.6, 0.05, 6, 6);
    REFL(0, tz, 0xffe2b0, 14);
    for (const [dx, dz] of [[-8.6, -10.6], [8.6, -10.6], [8.6, 10.6], [-8.6, 10.6]]) H(dx, deckY + 19, tz + dz, 0xfff0d0);
  }
  const inner = span - 20;
  for (const dx of [-5, 5]) box(B, dx, wk, 0, 2.6, 4, inner, { m: steel, ao: 1 });
  box(B, 0, deckY - 1.9, 0, 13, 1.85, inner, { m: steel, top: o.deckTop === false ? false : slate, ao: 1 });
  const a0 = -span / 2 - 10, b0 = span / 2 + 10;
  box(B, 0, deckY - 1.9, a0 - (sideA - 10) / 2, 13, 1.85, sideA - 10, { m: steel, top: o.deckTop === false ? false : slate, ao: 1 });
  box(B, 0, deckY - 1.9, b0 + (sideB - 10) / 2, 13, 1.85, sideB - 10, { m: steel, top: o.deckTop === false ? false : slate, ao: 1 });
  // sagging suspension chains on the side spans, with hangers
  for (const dx of [-6.2, 6.2]) for (const [z0, z1] of [[a0, a0 - sideA + 12], [b0, b0 + sideB - 12]]) {
    let prev = null;
    for (let k = 0; k <= 12; k++) { const t = k / 12, z = z0 + (z1 - z0) * t, y = deckY + 25 - 23 * t - 6 * Math.sin(t * Math.PI);
      const p = [dx, y, z]; if (prev) beam(B, steel, prev, p, 0.55); prev = p;
      if (k % 2 === 0 && k > 0 && k < 12) beam(B, steel, p, [dx, deckY, z], 0.12);
      if (k % 3 === 0) H(dx, y + 0.6, z, 0x9ac8ff);
    }
  }
  for (let z = a0 - sideA + 14; z < b0 + sideB - 14; z += 18) { H(6.5, deckY + 1.2, z, 0xffe8c0); H(-6.5, deckY + 1.2, z, 0xffe8c0); }
}
function londonEye(B) {
  const white = once('eyeW', () => mat(steelTex('#e6ecf2', 0.35), { ts: 3 })), pod = once('eyeP', () => mat(steelTex('#d0e0ec', 0.8), { ts: 3 }));
  const C = [0, 70, 0], Rr = 60;
  const n = nrm([1, 0, 0.9]), h = nrm([n[2], 0, -n[0]]), up = [0, 1, 0];
  const P = (a, r, off = 0) => add(C, h.map(v => v * Math.cos(a) * r), up.map(v => v * Math.sin(a) * r), n.map(v => v * off));
  const N = 64;
  for (let i = 0; i < N; i++) {
    const a0 = i / N * Math.PI * 2, a1 = (i + 1) / N * Math.PI * 2;
    for (const off of [-2.2, 2.2]) beam(B, white, P(a0, Rr, off), P(a1, Rr, off), 0.35);
    if (i % 2 === 0) { beam(B, white, P(a0, Rr, -2.2), P(a0, Rr, 2.2), 0.18); H(...P(a0, Rr + 0.6), 0x6ab8ff); }
  }
  for (let i = 0; i < 32; i++) beam(B, white, C, P(i / 32 * Math.PI * 2, Rr), 0.08);
  for (let i = 0; i < 32; i++) { const a = i / 32 * Math.PI * 2 + 0.05, p = P(a, Rr + 2.6); beam(B, pod, add(p, n.map(v => v * -2.4)), add(p, n.map(v => v * 2.4)), 1.3); }
  beam(B, white, add(C, n.map(v => -4)), add(C, n.map(v => 4)), 2.2);
  for (const off of [-14, 14]) beam(B, white, add([0, 0.5, -24], n.map(v => v * off)), C, 1.1);
  REFL(0, 4, 0x6ab8ff, 30);
}
function shard(B) {
  const g = once('shardG', () => mat(glassTex({ glass: '#5a6a7c', mull: '#2a3440', lit: 0.4 }), { ts: 32 }));
  const hb = 26, base = [[-hb, 0, hb], [hb, 0, hb], [hb, 0, -hb], [-hb, 0, -hb]], tops = [300, 288, 306, 294];
  for (let i = 0; i < 4; i++) {
    const a = base[i], b = base[(i + 1) % 4], mid = [(a[0] + b[0]) / 2, 0, (a[2] + b[2]) / 2];
    const out = nrm([mid[0], 0, mid[2]], 2.2), along = nrm(sub(b, a), 3.5), ht = tops[i];
    face(B, g, a, b, [out[0] + along[0], ht, out[2] + along[2]], [out[0] - along[0], ht, out[2] - along[2]], 32);
  }
  H(0, 285, 0, 0xffffff); H(0, 270, 0, 0xe8f0ff); BLINK(0, 309, 0);
}
function stPauls(B) {
  const stone = once('spStone', () => mat(gothicTex({ stone: '#d4cbb4', lit: 0.02, flood: 0.6, floodCol: '#fff0d0' }), { ts: 8 }));
  const lead = once('spLead', () => mat(steelTex('#7a828c', 0.35), { ts: 6 })), gold = once('gold', () => mat(steelTex('#b89a50', 0.5), { ts: 4 }));
  box(B, 0, 0, 0, 150, 30, 38, { m: stone, top: lead, ao: 1 }); box(B, 30, 0, 0, 36, 30, 76, { m: stone, top: lead, ao: 1 });
  for (const dz of [-14, 14]) { box(B, -70, 0, dz, 14, 52, 14, { m: stone, ao: 1 }); cyl(B, lead, -70, 52, dz, 5, 0.3, 14, 8); }
  cyl(B, stone, 30, 30, 0, 22, 22, 16, 24); cyl(B, stone, 30, 46, 0, 18, 18, 10, 24);
  dome(B, lead, 30, 56, 0, 18, 1.15, 24, 8);
  cyl(B, stone, 30, 76, 0, 3.5, 3.5, 10, 10); cyl(B, gold, 30, 86, 0, 2.2, 0.3, 6, 8); box(B, 30, 92, 0, 0.5, 4, 0.5, { m: gold }); box(B, 30, 93.6, 0, 2.2, 0.5, 0.5, { m: gold });
  H(30, 88, 0, 0xffe8b0);
}
function canaryWharf(B) {
  const g = once('cwG', () => mat(glassTex({ glass: '#3a4656', lit: 0.5, cols: ['#fff2d8', '#ffe8c0', '#e8f0ff'] }), { ts: 32 }));
  const twr = (x, z, w, d, h, pyr) => { box(B, x, 0, z, w, h, d, { m: g, ao: 1 }); if (pyr) { pyramid(B, g, x, h, z, w / 2, d / 2, w * 0.45); BLINK(x, h + w * 0.45 + 1, z); } else BLINK(x, h + 1, z); };
  twr(0, 0, 50, 50, 235, true); twr(-70, 25, 42, 42, 200); twr(68, -15, 42, 42, 200); twr(-120, -30, 34, 30, 150); twr(120, 30, 34, 34, 160); twr(-30, -80, 36, 30, 120); twr(40, 70, 30, 30, 110);
}
const BUILD = { westminster, gherkin, walkie, cheesegrater, towerBridge, londonEye, shard, stPauls, canaryWharf };
// place one landmark: id, { x, y, z, r, s }, context { nightMats, halos, blinkers, reflAnchors, noRefl }, extra options
export function makeLandmark(scene, id, place, context, opts) {
  ctx = context; R = R || rng(1851); X = { x: 0, y: 0, z: 0, r: 0, s: 1, ...place };
  const B = new Builder(false); BUILD[id](B, opts);
  const g = new THREE.Group(); B.build(g); g.position.set(X.x, X.y, X.z); g.rotation.y = X.r; g.scale.setScalar(X.s);
  g.updateMatrixWorld(true); scene.add(g); return g;
}

// a continuous south bank beyond the hand-built map, so the river has two edges all the way along
function southBank(B) {
  const conc = ctx.M.concrete, stoneW = ctx.M.stone;
  for (const [x0, x1] of [[-1500, -330], [330, 1500]]) {
    const cx = (x0 + x1) / 2, w = x1 - x0;
    box(B, cx, -2, 80, w, 3.5, 110, { m: ctx.M.concreteDark, ao: 1 });
    box(B, cx, -3.5, 135.2, w, 5, 0.6, { m: stoneW, top: conc, ao: 0.6 });
    for (let x = x0 + 12; x < x1 - 12; x += 24 + R() * 18) {
      if (Math.abs(x - 440) < 45 || Math.abs(x + 430) < 30) continue;
      const h = 12 + R() * (R() < 0.25 ? 60 : 26), w2 = 18 + R() * 16, d2 = 16 + R() * 14;
      ctx.building(x, 50 + R() * 50, w2, d2, h, (R() * 3) | 0);
    }
  }
}
// the hand-built London: landmarks at fixed spots around its river
export function buildLandmarks(scene, context) {
  ctx = { ...context, scene }; R = rng(1851);
  makeLandmark(scene, 'westminster', { x: -480, y: 1.5, z: 492 }, ctx);
  makeLandmark(scene, 'gherkin', { x: -200, y: 1.5, z: 720 }, ctx);
  makeLandmark(scene, 'walkie', { x: -105, y: 1.5, z: 690 }, ctx);
  makeLandmark(scene, 'cheesegrater', { x: -165, y: 1.5, z: 795 }, ctx);
  makeLandmark(scene, 'towerBridge', { x: 480, y: 0, z: 299 }, ctx);
  makeLandmark(scene, 'londonEye', { x: -430, y: 0, z: 150 }, ctx);
  makeLandmark(scene, 'shard', { x: 440, y: 0.15, z: 20 }, ctx);
  ctx = { ...context, scene };
  for (const [x, z, w, d, h, f] of [[-265, 760, 30, 28, 150, 0], [-55, 745, 28, 28, 125, 1], [-245, 665, 26, 24, 95, 2], [-140, 650, 24, 24, 80, 0], [-300, 700, 22, 22, 70, 1], [-20, 690, 22, 26, 88, 2]]) ctx.tower(x, z, w, d, h, f);
  const B = new Builder(false); southBank(B); B.build(scene);
}
