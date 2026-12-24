// The map: estates, high road, terraces, the City, railway arches, cathedral, riverside, skyline.
import * as THREE from 'three';
import { rng, pick, rgba, shade, toTex, facade, Atlas, fitText, drawTag, drawPoster } from './textures.js';
import { Builder, box, cyl, gable, dome, flat, panel, Phys, ps2, col } from './builder.js';
import { buildLandmarks } from './landmarks.js';

export const M = {};
export const nightMats = []; // emissive materials dimmed in daylight
let B, phys, R, A, T;
const lamps = [], halos = [], pools = [], wires = [], foot = [], reflAnchors = [], blinkers = [], cones = [];
const pedPaths = [], idleSpots = [];
let shopIdx = 0;

const hash = s => { let h = 2166136261; for (const ch of s) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return h >>> 0; };

// ---------------------------------------------------------------- materials
function L(key, map, ts, o = {}) {
  const m = new THREE.MeshLambertMaterial({ map, vertexColors: true, ...o });
  m.userData.ts = ts; ps2(m); M[key] = m; return m;
}
function makeMaterials() {
  L('tarmac', T.tarmac, 4); L('pave', T.pave, 2.4); L('kerb', T.kerb, 1); L('grass', T.grass, 4);
  L('concrete', T.concrete, 3); L('concreteDark', T.concreteDark, 3); L('slate', T.slate, 2.5); L('felt', T.felt, 4);
  L('cobble', T.cobble, 2); L('metal', T.metal, 1); L('shutter', T.shutter, 3); L('wood', T.wood, 2);
  L('stone', T.stone, 2.5); L('wall', T.wall, 2); L('hedge', T.hedge, 2); L('rubber', T.rubber, 2);
  L('muga', T.muga, 3); L('dirt', T.dirt, 2); L('gravel', T.gravel, 2); L('paint', T.paint, 1); L('glass', T.glass, 1);
  for (const k of ['red', 'stock', 'dark', 'brown']) L('brick_' + k, T['brick_' + k], 2);
  L('leaves', T.leaves, 1, { alphaTest: 0.5, side: THREE.DoubleSide, emissive: 0x0b1208 });
  L('chain', T.chain, 0.9, { alphaTest: 0.5, side: THREE.DoubleSide });
  L('rail', T.rail, 1.1, { alphaTest: 0.5, side: THREE.DoubleSide });
  L('palisade', T.palisade, 1.4, { alphaTest: 0.5, side: THREE.DoubleSide });
  L('mark', T.paint, 1, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
  L('pathTop', T.pave, 2.4, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  L('decalGround', T.cobble, 2, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  { // wet setts: phong highlights from the lamps, like the rain-slick cobbles in the footage
    const m = new THREE.MeshPhongMaterial({ map: T.cobble, vertexColors: true, specular: 0x8a8a90, shininess: 70, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    m.userData.ts = 2; ps2(m); M.decalGround = m; }
  L('rubberTop', T.rubber, 2, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  L('grassTop', T.grass, 4, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  L('mugaTop', T.muga, 3, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  L('tileInt', T.tile, 1, { emissive: 0x505050, emissiveMap: T.tile, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  L('vinylInt', T.vinyl, 1.5, { emissive: 0x5a6068, emissiveMap: T.vinyl, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  L('wallInt', T.wall, 2, { emissive: 0x606058, emissiveMap: T.wall });
  L('stoneLit', T.stone, 2.5, { emissive: 0xa08a66, emissiveMap: T.stone }); // floodlit portland stone (emissive follows the texture)
  L('domeLead', T.concrete, 3, { emissive: 0x6a7078, emissiveMap: T.concrete, color: 0xb8bcc4 });
  L('canopyUnder', T.concrete, 3, { emissive: 0x7a7670, emissiveMap: T.concrete }); // lit from below by the shopfronts
  nightMats.push(M.tileInt, M.vinylInt, M.wallInt, M.stoneLit, M.domeLead);
  M.glow = ps2(new THREE.MeshBasicMaterial({ vertexColors: true }));
  M.glow.userData.ts = 1;
  M.beacon = ps2(new THREE.MeshBasicMaterial({ color: 0xff9a20 })); M.beacon.userData.ts = 1;
  M.planeLight = new THREE.MeshBasicMaterial({ color: 0xff2020 });
  M.pool = new THREE.MeshBasicMaterial({ map: T.radial, vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8 });
  M.pool.userData.ts = 1; M.pool.userData.order = 2;
  // atlas
  A = new Atlas(2048);
  A.tex = toTex(A.c, { clamp: true }); A.etex = toTex(A.ec, { clamp: true });
  M.atlas = L('atlas', A.tex, 1, { emissiveMap: A.etex, emissive: 0xffffff, alphaTest: 0.5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -3 });
  M.atlas2 = L('atlas2', A.tex, 1, { emissiveMap: A.etex, emissive: 0xffffff, alphaTest: 0.5, side: THREE.DoubleSide });
  nightMats.push(M.atlas, M.atlas2);
}

const FV = {
  lowrise: [{ brick: 'brown' }, { brick: 'red' }, { brick: 'stock' }],
  tower: [{ base: '#97958c' }, { base: '#a8a296', lit: 0.3 }, { base: '#8a8c90', lit: 0.38 }],
  terrace: [{ brick: 'stock' }, { brick: 'stock', lit: 0.5 }, { brick: 'red' }],
  parade: [{}, { lit: 0.35 }],
  office: [{}, { spand: '#262a24', gA: '#2a4440', gB: '#101a18' }, { spand: '#2a2420', gA: '#4a3a2a', gB: '#1a140e', lit: 0.35 }],
  stone: [{}, { lit: 0.4 }],
  warehouse: [{ brick: 'dark' }, { brick: 'red' }, { brick: 'stock', lit: 0.04 }],
  dock: [{}, { spand: '#101820', lit: 0.42 }, { lit: 0.7 }],
};
const FAC = {};
function fac(kind, v = 0, far = false) {
  const key = kind + v + far;
  if (FAC[key]) return FAC[key];
  const f = facade(kind, 100 + hash(key), FV[kind][v % FV[kind].length]);
  const m = new THREE.MeshLambertMaterial({ map: f.map, emissiveMap: f.emis, emissive: 0xffffff, vertexColors: true, fog: !far });
  if (far) { m.color.set(0x8890a0); m.emissive.setHex(0xb0a898); }
  ps2(m); m.userData.ts = 1; nightMats.push(m);
  return (FAC[key] = { m, ...f });
}
const fuv = (F, width, floors, uo = 0) => [uo, 0, uo + width / (F.bayW * F.bays), floors / F.floors];

// ---------------------------------------------------------------- helpers
const sbox = (x, y, z, w, h, d, o = {}) => { box(B, x, y, z, w, h, d, o); phys.add(x, z, w, d, o.r || 0, y, y + h); };
const frame = (cx, cz, r) => { const cs = Math.cos(r), sn = Math.sin(r); return (lx, lz) => [cx + lx * cs + lz * sn, cz - lx * sn + lz * cs]; };
const fp = (x, z, w, d, r, c) => foot.push({ x, z, w, d, r, c });

function edges(b) {
  return {
    N: { p0: [b.x0, b.z0], t: [1, 0], n: [0, 1], len: b.x1 - b.x0, r: Math.PI },
    S: { p0: [b.x1, b.z1], t: [-1, 0], n: [0, -1], len: b.x1 - b.x0, r: 0 },
    W: { p0: [b.x0, b.z1], t: [0, -1], n: [1, 0], len: b.z1 - b.z0, r: -Math.PI / 2 },
    E: { p0: [b.x1, b.z0], t: [0, 1], n: [-1, 0], len: b.z1 - b.z0, r: Math.PI / 2 },
  };
}
const ept = (e, s, inset) => [e.p0[0] + e.t[0] * s + e.n[0] * inset, e.p0[1] + e.t[1] * s + e.n[1] * inset];

// ---------------------------------------------------------------- atlas content
export const CELLS = {};
const PROD = ['#c02020', '#2050c0', '#20a040', '#e0c020', '#e07020', '#8020a0', '#f0f0f0', '#202020', '#40c0e0'];
const INSIDE = { chicken: '#fff4e0', kebab: '#fff0dc', fish: '#eef6ff', chinese: '#fff0d8', jerk: '#fff4d0', vape: '#2a1040', phone: '#f4f8ff', food: '#f6f8f4', barber: '#e8eef4', laundry: '#e8f4fa', bookie: '#1a2a5a', nails: '#ffe4f0', cafe: '#fff2d8', pound: '#fffbe0', pharmacy: '#f4fff8', minicab: '#b8b098', cash: '#fff4c0', cleaner: '#f4f0f8', charity: '#f8f0e8', agent: '#ffffff' };
function interior(g, type, x, y, w, h, Rr) {
  g.fillStyle = INSIDE[type] || '#eeeeee'; g.fillRect(x, y, w, h);
  const take = ['chicken', 'kebab', 'fish', 'chinese', 'jerk', 'cafe'].includes(type);
  if (take) {
    g.fillStyle = 'rgba(0,0,0,0.08)'; for (let yy = y; yy < y + h; yy += 6) g.fillRect(x, yy, w, 1); for (let xx = x; xx < x + w; xx += 6) g.fillRect(xx, y, 1, h);
    for (let i = 0; i < 4; i++) {
      const mx = x + 6 + i * ((w - 12) / 4); g.fillStyle = '#1a1a1a'; g.fillRect(mx, y + 4, (w - 12) / 4 - 3, 18);
      for (let k = 0; k < 3; k++) { g.fillStyle = pick(Rr, ['#e08a20', '#c05a10', '#f0c040', '#a03010', '#e0e0e0']); g.beginPath(); g.arc(mx + 6 + k * 9, y + 11, 3, 0, 7); g.fill(); }
      g.fillStyle = '#f0f0f0'; g.fillRect(mx + 2, y + 17, (w - 12) / 4 - 8, 2);
    }
    g.fillStyle = '#9aa0a6'; g.fillRect(x, y + h - 22, w, 22);
    g.fillStyle = '#d8f0ff'; g.fillRect(x, y + h - 24, w, 3);
    g.fillStyle = '#e09030'; g.fillRect(x + 8, y + h - 20, w * 0.35, 8);
    if (Rr() < 0.7) { g.fillStyle = '#1a1a1a'; g.fillRect(x + w * 0.6, y + h - 40, 8, 18); g.fillStyle = '#c89070'; g.fillRect(x + w * 0.6 + 1, y + h - 46, 6, 6); }
  } else if (type === 'laundry') {
    g.fillStyle = 'rgba(0,80,140,0.12)'; for (let yy = y; yy < y + h; yy += 5) g.fillRect(x, yy, w, 1);
    for (let row = 0; row < 2; row++) for (let i = 0; i < 6; i++) {
      const cx = x + 10 + i * ((w - 20) / 6) + 6, cy = y + h - 14 - row * 26;
      g.fillStyle = row ? '#b8bcc0' : '#e8e8e8'; g.fillRect(cx - 9, cy - 11, 18, 22);
      g.fillStyle = '#555'; g.beginPath(); g.arc(cx, cy, 7, 0, 7); g.fill();
      g.fillStyle = '#8ab0d0'; g.beginPath(); g.arc(cx, cy, 5, 0, 7); g.fill();
    }
  } else if (type === 'vape') {
    for (let yy = y + 8; yy < y + h - 6; yy += 10) { g.fillStyle = '#6a40a0'; g.fillRect(x, yy, w, 1); for (let xx = x + 2; xx < x + w - 3; xx += 3) { g.fillStyle = pick(Rr, ['#ff40a0', '#40f0ff', '#f0f040', '#80ff60', '#ff8040']); g.fillRect(xx, yy - 6, 2, 5); } }
    g.fillStyle = '#ff40c0'; g.fillRect(x + 4, y + 3, w - 8, 2); g.fillStyle = '#40f0ff'; g.fillRect(x + 4, y + h - 4, w - 8, 2);
  } else if (type === 'barber') {
    for (let i = 0; i < 3; i++) { const mx = x + 10 + i * (w / 3.4); g.fillStyle = '#a8bccc'; g.fillRect(mx, y + 8, 26, 30); g.fillStyle = '#1a1a1a'; g.fillRect(mx + 4, y + 44, 18, 20); g.fillStyle = '#c02020'; g.fillRect(mx + 4, y + 44, 18, 4); }
    g.fillStyle = '#202020'; g.fillRect(x + w - 40, y + 6, 30, 16); g.fillStyle = '#4060c0'; g.fillRect(x + w - 38, y + 8, 26, 12);
  } else if (type === 'bookie') {
    for (let r = 0; r < 3; r++) for (let i = 0; i < 6; i++) { g.fillStyle = pick(Rr, ['#20a040', '#2060d0', '#10c060', '#e0e0e0']); g.fillRect(x + 6 + i * 26, y + 6 + r * 16, 22, 12); }
    g.fillStyle = '#6a1010'; g.fillRect(x, y + h - 12, w, 12);
  } else if (type === 'nails') {
    for (let i = 0; i < 3; i++) { g.fillStyle = '#ffffff'; g.fillRect(x + 12 + i * 50, y + h - 30, 34, 8); g.fillStyle = '#d04080'; g.fillRect(x + 20 + i * 50, y + h - 44, 10, 14); }
    for (let xx = x + 4; xx < x + w - 4; xx += 4) { g.fillStyle = pick(Rr, ['#ff6090', '#c02050', '#ffb0d0', '#a020a0']); g.fillRect(xx, y + 8, 2, 6); }
  } else if (type === 'agent') {
    for (let r = 0; r < 3; r++) for (let i = 0; i < 6; i++) { const cx = x + 6 + i * 27, cy = y + 6 + r * 25; g.fillStyle = '#e8e8e8'; g.fillRect(cx, cy, 22, 20); g.fillStyle = pick(Rr, ['#80a0c0', '#a09070', '#709060']); g.fillRect(cx + 2, cy + 2, 18, 10); g.fillStyle = '#c02020'; g.fillRect(cx + 2, cy + 14, 12, 2); }
  } else if (type === 'minicab') {
    g.fillStyle = '#5a5040'; g.fillRect(x, y + h - 16, w, 16);
    for (let i = 0; i < 5; i++) { g.fillStyle = '#2050a0'; g.fillRect(x + 8 + i * 18, y + h - 30, 12, 14); }
    g.fillStyle = '#202020'; g.fillRect(x + w - 60, y + 10, 46, 30); g.fillStyle = '#ffcc00'; g.fillRect(x + w - 56, y + 14, 38, 4);
  } else {
    for (let yy = y + 9; yy < y + h - 4; yy += 11) {
      g.fillStyle = '#8a8a8a'; g.fillRect(x, yy, w, 1);
      for (let xx = x + 2; xx < x + w - 4; xx += 3 + Rr() * 3) { g.fillStyle = pick(Rr, PROD); g.fillRect(xx, yy - 7 + Rr() * 2, 2 + Rr() * 2, 7); }
    }
    if (type === 'food') { g.fillStyle = '#e8f4ff'; g.fillRect(x + w - 36, y, 32, h); for (let yy = y + 6; yy < y + h; yy += 8) for (let xx = x + w - 34; xx < x + w - 6; xx += 3) { g.fillStyle = pick(Rr, PROD); g.fillRect(xx, yy, 2, 6); } }
    if (type === 'pharmacy') { g.fillStyle = '#10a050'; g.fillRect(x + 10, y + 8, 6, 18); g.fillRect(x + 4, y + 14, 18, 6); }
  }
}
const STICK = [['OPEN', '#c00000', '#fff'], ['OPEN LATE', '#000', '#ff0'], ['WE BUY GOLD', '#ff0', '#000'], ['2 FOR £5', '#ff0', '#c00'], ['CARDS ACCEPTED', '#fff', '#00a'], ['HALAL', '#080', '#fff'], ['CCTV', '#ff0', '#000']];
function shopCell(s, enter = false) {
  const [name, sub, bg, fg, type] = s;
  let door = [0.7, 0.9];
  const uv = A.add(192, 128, (g, e, w, h, ax, ay) => {
    const Rr = rng(hash(name) + shopIdx * 7);
    g.fillStyle = '#2b2724'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#3a3530'; g.fillRect(0, 0, 5, h); g.fillRect(w - 5, 0, 5, h);
    const F = 30;
    g.fillStyle = bg; g.fillRect(4, 2, w - 8, F - 3);
    g.fillStyle = 'rgba(0,0,0,.35)'; g.fillRect(4, F - 2, w - 8, 2);
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = fg;
    if (type !== 'closed') {
      fitText(g, name, w - 20, sub ? 17 : 22, 'Impact, "Arial Narrow", sans-serif', '900'); g.fillText(name, w / 2, sub ? 12 : 16);
      if (sub) { fitText(g, sub, w - 24, 7, 'Arial, sans-serif', 'bold'); g.fillText(sub, w / 2, 24); }
    }
    if (type !== 'shut' && type !== 'closed') A.glow(ax + 4, ay + 2, w - 8, F - 3, 0.95);
    const gx = 6, gy = F + 3, gw = w - 12, gh = h - F - 15;
    if (type === 'shut') {
      for (let yy = gy; yy < gy + gh + 12; yy += 4) { g.fillStyle = '#80848a'; g.fillRect(gx, yy, gw, 2); g.fillStyle = '#5a5e64'; g.fillRect(gx, yy + 2, gw, 2); }
      g.fillStyle = '#3a3a3a'; g.fillRect(gx, gy, gw, 4);
      g.save(); g.translate(gx, gy + 6); drawTag(g, gw, gh, Rr); g.restore();
      return;
    }
    if (type === 'closed') {
      g.fillStyle = '#d8d4c8'; g.fillRect(gx, gy, gw, gh);
      g.fillStyle = 'rgba(160,150,130,0.5)'; for (let i = 0; i < 30; i++) g.fillRect(gx + Rr() * gw, gy + Rr() * gh, 10 + Rr() * 20, 2);
      g.fillStyle = '#fff'; g.fillRect(w / 2 - 34, gy + 14, 68, 36); g.strokeStyle = '#c00000'; g.lineWidth = 2; g.strokeRect(w / 2 - 34, gy + 14, 68, 36);
      g.fillStyle = '#c00000'; fitText(g, 'TO LET', 60, 16, 'Impact, sans-serif', '900'); g.fillText('TO LET', w / 2, gy + 28);
      fitText(g, 'FOXLEY & CO', 60, 7, 'Arial', 'bold'); g.fillText('FOXLEY & CO', w / 2, gy + 42);
      g.fillStyle = '#2a2a2a'; g.fillRect(gx, gy + gh, gw, 12);
      return;
    }
    interior(g, type, gx, gy, gw, gh, Rr);
    const dw = enter ? 46 : 36, dx = gx + gw - dw - 4;
    door = [(dx - 2) / w, (dx + dw + 2) / w];
    for (let i = 0; i < 2; i++) { const st = pick(Rr, STICK); const sx = gx + 6 + Rr() * (dx - gx - 50), sy = gy + gh - 12 - Rr() * 20; g.fillStyle = st[1]; g.fillRect(sx, sy, 36, 9); g.fillStyle = st[2]; fitText(g, st[0], 34, 7, 'Arial', 'bold'); g.fillText(st[0], sx + 18, sy + 5); }
    A.glow(ax + gx, ay + gy, gw, gh, 0.78);
    const bars = [[gx, gy, gw, 2], [dx - 2, gy, 2, gh], [dx + dw, gy, 2, gh], [gx + ((dx - gx) / 2 | 0), gy, 2, gh]];
    if (!enter) bars.push([dx, gy + gh * 0.55, dw, 2]);
    g.fillStyle = '#18181a'; e.fillStyle = '#000';
    for (const b of bars) { g.fillRect(...b); e.fillRect(...b); }
    g.fillStyle = pick(Rr, ['#2a2a2a', '#5a1a1a', '#1a2a4a', '#3a3a3a', '#7a7a7a']); g.fillRect(gx, gy + gh, gw, 12);
    if (enter) { g.fillStyle = '#111'; g.fillRect(dx, gy + 2, dw, gh + 12); }
  });
  shopIdx++;
  uv.door = door;
  return uv;
}
function cell(key, w, h, fn) { if (!CELLS[key]) CELLS[key] = A.add(w, h, fn); return CELLS[key]; }
function makeCells() {
  const Rr = rng(77);
  const sign = (key, text, bg, fg, sub, border) => cell(key, 160, 40, (g, e, w, h) => {
    g.fillStyle = border || '#111'; g.fillRect(0, 0, w, h); g.fillStyle = bg; g.fillRect(2, 2, w - 4, h - 4);
    g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
    fitText(g, text, w - 14, sub ? 18 : 22, 'Arial, Helvetica, sans-serif', 'bold'); g.fillText(text, w / 2, sub ? 16 : h / 2 + 1);
    if (sub) { g.fillStyle = '#c00000'; fitText(g, sub, w - 20, 8, 'Arial', 'bold'); g.fillText(sub, w / 2, 32); }
  });
  for (const [k, n] of [['sHigh', 'PECKHAM HIGH ST'], ['sMarlowe', 'MARLOWE ROAD'], ['sAsh', 'CAMBERWELL GROVE'], ['sVic', 'VICTORIA GROVE'], ['sChapel', 'CHAPEL STREET'], ['sRiver', "QUEEN'S WALK"], ['sCannon', 'CANNON LANE'], ['sMill', 'MILL ROAD'], ['sStation', 'STATION APPROACH']])
    sign(k, n, '#f4f4f0', '#111', 'LONDON BOROUGH OF SOUTHWARK  SE15');
  cell('noball', 96, 64, (g, e, w, h) => {
    g.fillStyle = '#c00000'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.fillRect(4, 4, w - 8, h - 8);
    g.fillStyle = '#111'; g.textAlign = 'center'; g.textBaseline = 'middle';
    fitText(g, 'NO BALL', w - 16, 20, 'Arial', 'bold'); g.fillText('NO BALL', w / 2, 22); fitText(g, 'GAMES', w - 16, 20, 'Arial', 'bold'); g.fillText('GAMES', w / 2, 44);
  });
  const est = (k, n) => cell(k, 192, 96, (g, e, w, h) => {
    g.fillStyle = '#123a7a'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.fillRect(0, h - 24, w, 24);
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff';
    fitText(g, n, w - 20, 26, 'Arial', 'bold'); g.fillText(n, w / 2, 26); fitText(g, 'Blocks A – F', w - 20, 14, 'Arial', ''); g.fillText('Blocks A – F', w / 2, 52);
    g.fillStyle = '#123a7a'; fitText(g, 'NORTHFIELD HOMES · REPORT REPAIRS 0800', w - 16, 10, 'Arial', 'bold'); g.fillText('NORTHFIELD HOMES · REPORT REPAIRS 0800', w / 2, h - 12);
    g.save(); g.translate(20, 10); g.globalAlpha = 0.9; drawTag(g, w - 40, 60, Rr); g.restore();
  });
  est('estN', 'NORTHFIELD ESTATE'); est('estM', 'MARLOWE ESTATE');
  for (const [k, n] of [['hHollis', 'HOLLIS HOUSE'], ['hBrecon', 'BRECON HOUSE'], ['hTaylor', 'TAYLOR HOUSE'], ['hKeats', 'KEATS HOUSE']])
    cell(k, 128, 24, (g, e, w, h) => { g.fillStyle = '#e8e4d8'; g.fillRect(0, 0, w, h); g.fillStyle = '#123a7a'; g.textAlign = 'center'; g.textBaseline = 'middle'; fitText(g, n, w - 10, 16, 'Arial', 'bold'); g.fillText(n, w / 2, h / 2 + 1); });
  cell('washer', 64, 64, (g, e, w, h) => {
    g.fillStyle = '#e4e4e0'; g.fillRect(0, 0, w, h); g.fillStyle = '#b0b0b0'; g.fillRect(0, 0, w, 12); g.fillStyle = '#30c030'; g.fillRect(6, 3, 8, 5); e.fillStyle = '#30c030'; e.fillRect(6, 3, 8, 5);
    g.fillStyle = '#707478'; g.beginPath(); g.arc(32, 38, 20, 0, 7); g.fill(); g.fillStyle = '#2a3440'; g.beginPath(); g.arc(32, 38, 15, 0, 7); g.fill();
    g.fillStyle = 'rgba(200,220,255,0.35)'; g.beginPath(); g.arc(28, 33, 7, 0, 7); g.fill();
  });
  cell('dryer', 64, 64, (g, e, w, h) => {
    g.fillStyle = '#9aa0a6'; g.fillRect(0, 0, w, h); g.fillStyle = '#6a7076'; g.fillRect(0, 0, w, 10);
    g.fillStyle = '#3a3e44'; g.beginPath(); g.arc(32, 36, 22, 0, 7); g.fill(); g.fillStyle = '#ffb040'; g.beginPath(); g.arc(32, 36, 17, 0, 7); g.fill();
    e.fillStyle = '#a06010'; e.beginPath(); e.arc(32, 36, 17, 0, 7); e.fill();
    g.fillStyle = '#c87830'; for (let i = 0; i < 6; i++) g.fillRect(20 + Rr() * 20, 26 + Rr() * 18, 6, 4);
  });
  cell('menu', 192, 48, (g, e, w, h, ax, ay) => {
    g.fillStyle = '#111'; g.fillRect(0, 0, w, h);
    const items = ['2 WINGS & CHIPS £2.99', '5 HOT WINGS £3.49', 'FILLET BURGER MEAL £4.99', 'FAMILY BUCKET £9.99'];
    for (let i = 0; i < 4; i++) {
      const x = 4 + i * 47; g.fillStyle = '#c8102e'; g.fillRect(x, 2, 44, 44);
      for (let k = 0; k < 3; k++) { g.fillStyle = pick(Rr, ['#e08a20', '#c05a10', '#f0c040']); g.beginPath(); g.arc(x + 10 + k * 12, 18, 6, 0, 7); g.fill(); }
      g.fillStyle = '#ffd200'; g.textAlign = 'center'; fitText(g, items[i], 40, 7, 'Arial', 'bold'); g.fillText(items[i], x + 22, 38);
    }
    A.glow(ax, ay, w, h, 1);
  });
  cell('fridge', 64, 128, (g, e, w, h, ax, ay) => {
    g.fillStyle = '#1a1a1a'; g.fillRect(0, 0, w, h); g.fillStyle = '#e8f4ff'; g.fillRect(4, 10, w - 8, h - 14);
    g.fillStyle = '#c00000'; g.fillRect(0, 0, w, 9);
    for (let yy = 16; yy < h - 6; yy += 16) for (let xx = 6; xx < w - 6; xx += 5) { g.fillStyle = pick(Rr, PROD); g.fillRect(xx, yy, 4, 12); }
    A.glow(ax, ay, w, h, 0.9);
  });
  cell('ac', 32, 24, (g) => {
    g.fillStyle = '#c8c8c0'; g.fillRect(0, 0, 32, 24); g.fillStyle = '#5a5a56'; g.beginPath(); g.arc(20, 12, 9, 0, 7); g.fill();
    g.strokeStyle = '#a0a09a'; g.beginPath(); g.moveTo(11, 12); g.lineTo(29, 12); g.moveTo(20, 3); g.lineTo(20, 21); g.stroke();
    g.fillStyle = 'rgba(80,60,30,0.5)'; g.fillRect(0, 20, 32, 4);
  });
  cell('phone', 64, 160, (g, e, w, h, ax, ay) => {
    g.fillStyle = '#b0141e'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#111'; g.fillRect(6, 6, w - 12, 14); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle';
    fitText(g, 'TELEPHONE', w - 16, 10, 'Arial', 'bold'); g.fillText('TELEPHONE', w / 2, 13); A.glow(ax + 6, ay + 6, w - 12, 14, 1);
    for (let r = 0; r < 6; r++) for (let c = 0; c < 3; c++) { g.fillStyle = '#f0e8c0'; g.fillRect(8 + c * 16, 26 + r * 19, 14, 17); }
    A.glow(ax + 8, ay + 26, 48, 112, 0.6);
    g.fillStyle = '#b0141e'; for (let r = 0; r < 6; r++) { e.fillStyle = '#000'; }
    for (let c = 0; c < 4; c++) { g.fillRect(6 + c * 16, 24, 2, 116); e.fillStyle = '#000'; e.fillRect(6 + c * 16, 24, 2, 116); }
    for (let r = 0; r < 7; r++) { g.fillRect(6, 24 + r * 19, 52, 2); e.fillRect(6, 24 + r * 19, 52, 2); }
  });
  cell('clothes', 64, 48, (g, e, w, h) => {
    g.fillStyle = '#1a4fa0'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle';
    fitText(g, 'CLOTHES', w - 6, 14, 'Impact, Arial', '900'); g.fillText('CLOTHES', w / 2, 12); fitText(g, '& SHOES', w - 6, 14, 'Impact, Arial', '900'); g.fillText('& SHOES', w / 2, 28);
    fitText(g, 'RECYCLE HERE', w - 10, 6, 'Arial', 'bold'); g.fillText('RECYCLE HERE', w / 2, 41);
  });
  cell('bus', 48, 48, (g, e, w, h) => {
    g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#d01818'; g.beginPath(); g.arc(24, 24, 22, 0, 7); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(24, 24, 15, 0, 7); g.fill(); g.fillStyle = '#1a3a8a'; g.fillRect(2, 19, 44, 10);
    g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; fitText(g, 'BUS STOP', 40, 8, 'Arial', 'bold'); g.fillText('BUS STOP', 24, 24);
  });
  cell('cctv', 48, 32, (g, e, w, h) => {
    g.fillStyle = '#f0d000'; g.fillRect(0, 0, w, h); g.fillStyle = '#111'; g.textAlign = 'center'; g.textBaseline = 'middle';
    fitText(g, 'CCTV', w - 8, 13, 'Arial', 'bold'); g.fillText('CCTV', w / 2, 11); fitText(g, 'IN OPERATION', w - 8, 7, 'Arial', 'bold'); g.fillText('IN OPERATION', w / 2, 24);
  });
  cell('pub', 96, 112, (g, e, w, h) => {
    g.fillStyle = '#1a1a1a'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a3a5a'; g.fillRect(4, 4, w - 8, h - 8);
    g.fillStyle = '#d4a020'; g.beginPath(); g.moveTo(28, 52); g.lineTo(28, 30); g.lineTo(38, 40); g.lineTo(48, 26); g.lineTo(58, 40); g.lineTo(68, 30); g.lineTo(68, 52); g.fill();
    g.fillStyle = '#7a5020'; g.fillRect(44, 56, 8, 28); g.fillRect(32, 62, 32, 4); g.beginPath(); g.arc(48, 84, 14, 0, Math.PI); g.lineWidth = 4; g.strokeStyle = '#7a5020'; g.stroke();
    g.fillStyle = '#f0e0b0'; g.textAlign = 'center'; fitText(g, 'CROWN & ANCHOR', w - 12, 10, 'Georgia, serif', 'bold'); g.fillText('CROWN & ANCHOR', w / 2, 16);
  });
  cell('pubF', 256, 32, (g, e, w, h, ax, ay) => {
    g.fillStyle = '#0e2a1e'; g.fillRect(0, 0, w, h); g.fillStyle = '#e8c870'; g.textAlign = 'center'; g.textBaseline = 'middle';
    fitText(g, 'THE CROWN & ANCHOR', w - 20, 20, 'Georgia, "Times New Roman", serif', 'bold'); g.fillText('THE CROWN & ANCHOR', w / 2, h / 2 + 1); A.glow(ax, ay, w, h, 0.6);
  });
  cell('pubW', 96, 96, (g, e, w, h, ax, ay) => {
    g.fillStyle = '#1a120c'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffb860'; g.fillRect(6, 6, w - 12, h - 30);
    g.fillStyle = '#6a3a18'; g.fillRect(6, h - 44, w - 12, 20); for (let i = 0; i < 4; i++) { g.fillStyle = '#2a1a10'; g.fillRect(14 + i * 20, h - 64, 8, 20); }
    A.glow(ax + 6, ay + 6, w - 12, h - 30, 0.8);
    g.fillStyle = '#1a120c'; e.fillStyle = '#000'; for (const xx of [w / 2 - 1]) { g.fillRect(xx, 6, 2, h - 30); e.fillRect(ax * 0 + xx, 6, 2, h - 30); }
    g.fillStyle = '#3a1a10'; g.fillRect(0, h - 24, w, 24);
  });
  for (const [k, n, s, bg, fg] of [['arch0', 'A1 MOTORS', 'MOT · SERVICING · REPAIRS', '#f0d000', '#111'], ['arch1', 'TYRES 24/7', 'PART WORN FROM £20', '#111', '#ffd000'], ['arch2', 'HAND CAR WASH', 'VALET £15', '#1a60c0', '#fff'], ['arch3', 'ARCH 42 BOXING', 'CLUB · ALL AGES', '#c00000', '#fff'], ['arch4', 'MAMA JOY BAKERY', 'PATTIES · HARDO BREAD', '#108030', '#ffd800'], ['arch5', 'PECKHAM TILES', 'TRADE COUNTER', '#2a2a6a', '#fff']])
    cell(k, 192, 40, (g, e, w, h, ax, ay) => {
      g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
      fitText(g, n, w - 12, 20, 'Impact, sans-serif', '900'); g.fillText(n, w / 2, 14); fitText(g, s, w - 20, 9, 'Arial', 'bold'); g.fillText(s, w / 2, 31);
      A.glow(ax, ay, w, h, 0.5);
    });
  for (let i = 0; i < 18; i++) cell('tag' + i, 128, 64, (g, e, w, h) => drawTag(g, w, h, Rr));
  for (let i = 0; i < 10; i++) cell('post' + i, 64, 96, (g, e, w, h) => drawPoster(g, w, h, Rr, i));
  for (let i = 0; i < 4; i++) cell('ad' + i, 96, 160, (g, e, w, h, ax, ay) => {
    const sets = [['#e8e0d0', '#c02060', 'NEW', 'FLAVOUR', 'FIZZ'], ['#101828', '#40e0ff', 'FIBRE', 'BROADBAND', '£22/MO'], ['#f0d020', '#101010', 'FLIGHTS', 'TO LAGOS', 'FROM £399'], ['#2a1a40', '#ff80c0', 'NIGHT', 'BUS N19', 'EVERY 10 MIN']][i];
    g.fillStyle = sets[0]; g.fillRect(0, 0, w, h); g.fillStyle = sets[1];
    g.beginPath(); g.arc(w / 2, h * 0.38, 28, 0, 7); g.fill();
    g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let k = 2; k < 5; k++) { fitText(g, sets[k], w - 12, 18, 'Impact, sans-serif', '900'); g.fillText(sets[k], w / 2, h * 0.62 + (k - 2) * 20); }
    A.glow(ax, ay, w, h, 0.9);
  });
  cell('awning', 64, 32, (g) => { for (let x = 0; x < 64; x += 16) { g.fillStyle = '#1a6a3a'; g.fillRect(x, 0, 8, 32); g.fillStyle = '#f0ece0'; g.fillRect(x + 8, 0, 8, 32); } });
  cell('door', 48, 96, (g, e, w, h) => { g.fillStyle = '#2a2a2e'; g.fillRect(0, 0, w, h); g.fillStyle = '#3c3c42'; g.fillRect(4, 4, w - 8, h - 8); g.fillStyle = '#88888c'; g.fillRect(w - 12, h / 2, 6, 3); g.fillStyle = '#222'; g.fillRect(8, 12, w - 16, 26); });
  cell('trainWin', 256, 32, (g, e, w, h, ax, ay) => {
    g.fillStyle = '#e8e8e4'; g.fillRect(0, 0, w, h); g.fillStyle = '#ff7a1a'; g.fillRect(0, h - 7, w, 4);
    for (let x = 6; x < w - 10; x += 26) { g.fillStyle = '#fff6d8'; g.fillRect(x, 6, 20, 14); }
    for (let x = 60; x < w; x += 120) { g.fillStyle = '#2a2a2a'; g.fillRect(x, 3, 14, h - 6); }
    A.glow(ax, ay, w, h - 10, 0.7);
  });
  cell('busWin', 256, 64, (g, e, w, h, ax, ay) => {
    g.fillStyle = '#c8101e'; g.fillRect(0, 0, w, h);
    for (let x = 6; x < w - 8; x += 30) { g.fillStyle = '#fff4d0'; g.fillRect(x, 4, 26, 22); g.fillRect(x, 36, 26, 20); }
    A.glow(ax, ay, w, h, 0.65);
    g.fillStyle = '#c8101e'; e.fillStyle = '#000'; g.fillRect(0, 28, w, 6); e.fillRect(ax * 0, 28, w, 6);
  });
  cell('busFront', 64, 96, (g, e, w, h, ax, ay) => {
    g.fillStyle = '#c8101e'; g.fillRect(0, 0, w, h); g.fillStyle = '#101010'; g.fillRect(4, 4, w - 8, 12);
    g.fillStyle = '#ffb000'; g.textAlign = 'center'; g.textBaseline = 'middle'; fitText(g, 'N63 PECKHAM', w - 10, 9, 'Arial', 'bold'); g.fillText('N63 PECKHAM', w / 2, 10); A.glow(ax + 4, ay + 4, w - 8, 12, 1);
    g.fillStyle = '#fff4d0'; g.fillRect(4, 20, w - 8, 26); g.fillStyle = '#2a3440'; g.fillRect(4, 52, w - 8, 26);
    A.glow(ax + 4, ay + 20, w - 8, 26, 0.6);
  });
}

// ---------------------------------------------------------------- props
function addLamp(x, y, z, color, intensity = 1, poolR = 6, prio = 0) {
  lamps.push({ x, y, z, color, intensity, prio });
  halos.push(x, y, z, color);
  if (poolR > 0) pools.push([x, z, poolR, color]);
}
function streetLamp(x, z, dirx, dirz, type = 'sodium') {
  if (type === 'victorian') {
    cyl(B, M.paint, x, 0.15, z, 0.2, 0.14, 0.9, 6, { tint: '#151515' });
    cyl(B, M.paint, x, 1.05, z, 0.08, 0.06, 2.8, 6, { tint: '#151515' });
    box(B, x, 3.85, z, 0.42, 0.6, 0.42, { m: M.glow, tint: '#ffe2a0' });
    cyl(B, M.paint, x, 4.45, z, 0.32, 0.02, 0.35, 4, { tint: '#151515' });
    phys.add(x, z, 0.35, 0.35, 0, 0, 4);
    addLamp(x, 4.1, z, 0xffd890, 0.8, 4.5);
    cones.push([x, 3.6, z, 0.25, 1.8, 3.45, 0xffd890, 0.55]);
    return;
  }
  const h = type === 'led' ? 7 : 8;
  cyl(B, M.metal, x, 0.15, z, 0.11, 0.07, h, 6, { tint: type === 'led' ? '#9aa0a8' : '#7a7e84' });
  phys.add(x, z, 0.25, 0.25, 0, 0, h);
  const ax = x + dirx * 0.7, az = z + dirz * 0.7, r = Math.atan2(dirx, dirz);
  box(B, ax, h + 0.05, az, 0.12, 0.1, 1.4, { m: M.metal, r, tint: '#6a6e74' });
  const hx = x + dirx * 1.35, hz = z + dirz * 1.35;
  box(B, hx, h - 0.1, hz, 0.36, 0.18, 0.75, { m: M.metal, r, tint: '#4a4e54' });
  const c = type === 'led' ? 0xe8f0ff : 0xffa850;
  box(B, hx, h - 0.16, hz, 0.28, 0.06, 0.6, { m: M.glow, r, tint: type === 'led' ? '#f0f6ff' : '#ffc070' });
  addLamp(hx, h - 0.3, hz, c, 1, 7);
  cones.push([hx, h - 0.22, hz, 0.22, 3.2, h - 0.22, type === 'led' ? 0xb8c8e0 : 0xffb050, 1]);
}
function bin(x, z) { cyl(B, M.paint, x, 0.15, z, 0.28, 0.3, 0.95, 7, { tint: '#1a1a1c' }); cyl(B, M.paint, x, 1.1, z, 0.32, 0.25, 0.1, 7, { tint: '#2a2a2c' }); phys.add(x, z, 0.6, 0.6, 0, 0, 1.2); }
function wheelie(x, z, r, c, y = 0.15) {
  box(B, x, y + 0.08, z, 0.6, 0.95, 0.72, { m: M.paint, r, tint: c }); box(B, x, y + 1.03, z + 0.0, 0.64, 0.06, 0.78, { m: M.paint, r, tint: shade(c, -0.25) });
  phys.add(x, z, 0.62, 0.74, r, 0, y + 1.1);
}
function dumpster(x, z, r, c = '#3a4a5a', tagged = true) {
  box(B, x, 0.3, z, 2.0, 1.1, 1.1, { m: M.metal, r, tint: c });
  box(B, x, 1.4, z, 2.1, 0.12, 1.2, { m: M.metal, r, tint: shade(c, -0.3) });
  for (const [lx, lz] of [[-0.85, -0.4], [0.85, -0.4], [-0.85, 0.4], [0.85, 0.4]]) { const [wx, wz] = frame(x, z, r)(lx, lz); cyl(B, M.paint, wx, 0.15, wz, 0.08, 0.08, 0.15, 5, { tint: '#111' }); }
  phys.add(x, z, 2.0, 1.1, r, 0, 1.52);
  if (tagged && R() < 0.6) { const [px, pz] = frame(x, z, r)(0, 0.56); panel(B, M.atlas, px, 0.45, pz, 1.7, 0.85, r, CELLS['tag' + ((R() * 18) | 0)]); }
  for (let i = 0; i < 3; i++) if (R() < 0.6) { const [px, pz] = frame(x, z, r)((R() - 0.5) * 3, 1 + R() * 0.8); bag(px, pz); }
}
function bag(x, z) { const s = 0.4 + R() * 0.25; box(B, x, 0.15, z, s, s * 0.9, s, { m: M.paint, r: R() * 3, tint: R() < 0.8 ? '#121214' : '#2a3a2a' }); }
function litter(x, z, n = 3, spread = 1.5) {
  for (let i = 0; i < n; i++) {
    const lx = x + (R() - 0.5) * spread * 2, lz = z + (R() - 0.5) * spread * 2;
    const t = R();
    if (t < 0.4) box(B, lx, 0.15, lz, 0.07, 0.12, 0.07, { m: M.paint, r: R() * 3, tint: pick(R, ['#c02020', '#e0e0e0', '#20a040', '#2040c0', '#d0b020']) });
    else if (t < 0.75) flat(B, M.mark, lx, 0.165, lz, 0.25, 0.2, R() * 3, [0, 0, 0.2, 0.2], pick(R, ['#e8e4d8', '#c02020', '#f0d040', '#a0a0a0']));
    else box(B, lx, 0.15, lz, 0.2, 0.08, 0.14, { m: M.paint, r: R() * 3, tint: pick(R, ['#c02020', '#f0f0f0', '#e07020']) });
  }
}
function bench(x, z, r) {
  const F = frame(x, z, r);
  box(B, x, 0.6, z, 1.8, 0.08, 0.45, { m: M.wood, r });
  const [bx, bz] = F(0, -0.22); box(B, bx, 0.75, bz, 1.8, 0.4, 0.06, { m: M.wood, r });
  for (const lx of [-0.75, 0.75]) { const [px, pz] = F(lx, 0); box(B, px, 0.15, pz, 0.08, 0.45, 0.4, { m: M.paint, r, tint: '#1a1a1a' }); }
  phys.add(x, z, 1.8, 0.5, r, 0, 0.68);
}
function bollard(x, z) { cyl(B, M.paint, x, 0.15, z, 0.1, 0.1, 0.85, 6, { tint: '#151515' }); phys.add(x, z, 0.2, 0.2, 0, 0, 1); }
function tree(x, z, s = 1, y = 0.15) {
  const h = 3.5 * s;
  cyl(B, M.concreteDark, x, y, z, 0.2 * s, 0.14 * s, h, 6, { tint: '#6a5a48' });
  phys.add(x, z, 0.4 * s, 0.4 * s, 0, 0, h);
  const cr = 2.6 * s, cy = y + h - 0.6 * s;
  const a0 = R() * Math.PI;
  for (let k = 0; k < 4; k++) { const a = a0 + k * Math.PI / 4; panel(B, M.leaves, x, cy - cr * 0.5, z, cr * 2, cr * 2.1, a, [0, 0, 1, 1], pick(R, ['#ffffff', '#d8e0d0', '#c0c8b8'])); }
  for (let k = 0; k < 2; k++) { const a = a0 + Math.PI / 8 + k * Math.PI / 2; panel(B, M.leaves, x, cy + cr * 0.5, z, cr * 1.3, cr * 1.3, a, [0, 0, 1, 1], '#e0e8d8'); }
}
function cone(x, z) { cyl(B, M.paint, x, 0.15, z, 0.18, 0.03, 0.7, 6, { tint: '#f05a10' }); box(B, x, 0.15, z, 0.42, 0.04, 0.42, { m: M.paint, tint: '#f05a10' }); }
function cabinet(x, z, r) { box(B, x, 0.15, z, 1.1, 1.25, 0.45, { m: M.paint, r, tint: '#2c4a3a' }); phys.add(x, z, 1.1, 0.45, r, 0, 1.4); if (R() < 0.7) { const [px, pz] = frame(x, z, r)(0, 0.235); panel(B, M.atlas, px, 0.3, pz, 1.0, 0.6, r, CELLS['tag' + ((R() * 18) | 0)]); } }
function postbox(x, z) { cyl(B, M.paint, x, 0.15, z, 0.27, 0.27, 1.35, 8, { tint: '#c8101e' }); cyl(B, M.paint, x, 1.5, z, 0.31, 0.2, 0.18, 8, { tint: '#b00e1a' }); phys.add(x, z, 0.55, 0.55, 0, 0, 1.7); }
function phonebox(x, z, r) {
  box(B, x, 0.15, z, 1.0, 2.5, 1.0, { m: M.atlas2, r, faces: { s: { m: M.atlas2, uv: CELLS.phone }, n: { m: M.atlas2, uv: CELLS.phone }, e: { m: M.atlas2, uv: CELLS.phone }, w: { m: M.atlas2, uv: CELLS.phone }, t: false } });
  box(B, x, 2.65, z, 1.1, 0.25, 1.1, { m: M.paint, r, tint: '#b0141e' });
  phys.add(x, z, 1.0, 1.0, r, 0, 2.9);
  addLamp(x, 2.2, z, 0xfff0c0, 0.25, 2.2, -1);
}
function busStop(x, z, r) {
  const F = frame(x, z, r);
  const [bx, bz] = F(0, -0.6); box(B, bx, 0.15, bz, 3.6, 2.3, 0.06, { m: M.glass, r });
  box(B, x, 2.45, z, 3.9, 0.12, 1.5, { m: M.metal, r, tint: '#5a5e66' });
  for (const lx of [-1.8, 1.8]) { const [px, pz] = F(lx, -0.6); box(B, px, 0.15, pz, 0.08, 2.3, 0.08, { m: M.metal, r }); }
  const [ex, ez] = F(1.85, 0); box(B, ex, 0.3, ez, 0.12, 1.9, 1.2, { m: M.atlas, r, faces: { e: { m: M.atlas, uv: CELLS['ad' + ((R() * 4) | 0)] }, w: { m: M.atlas, uv: CELLS['ad' + ((R() * 4) | 0)] }, s: { m: M.metal }, n: { m: M.metal }, t: { m: M.metal } } });
  const [sx, sz] = F(0, -0.35); box(B, sx, 0.6, sz, 2.4, 0.06, 0.3, { m: M.metal, r, tint: '#8a8e94' });
  phys.add(bx, bz, 3.6, 0.2, r, 0, 2.5); phys.add(ex, ez, 0.2, 1.2, r, 0, 2.3);
  const [fx, fz] = F(-2.4, 0.4); cyl(B, M.metal, fx, 0.15, fz, 0.05, 0.05, 2.8, 5); panel(B, M.atlas2, fx, 2.5, fz, 0.5, 0.5, r, CELLS.bus);
  addLamp(x, 2.3, z, 0xe8f0ff, 0.35, 3, -1);
  litter(x, z + 0.5, 3, 1.5);
}
function clothesBank(x, z, r) {
  box(B, x, 0.15, z, 1.4, 1.9, 1.2, { m: M.paint, r, tint: '#1a4fa0', faces: { s: { m: M.atlas, uv: CELLS.clothes } } });
  box(B, x, 2.05, z, 1.5, 0.12, 1.3, { m: M.paint, r, tint: '#143e80' });
  phys.add(x, z, 1.4, 1.2, r, 0, 2.2);
  const [fx, fz] = frame(x, z, r)(0, 0.8);
  for (let i = 0; i < 4; i++) box(B, fx + (R() - 0.5) * 1.6, 0.15, fz + (R() - 0.3) * 0.8, 0.5 + R() * 0.3, 0.12 + R() * 0.15, 0.4 + R() * 0.3, { m: M.paint, r: R() * 3, tint: pick(R, ['#6a7a9a', '#c8c0b0', '#3a5a8a', '#8a3a3a', '#e8e4dc']) });
}
function sign(x, z, r, key, w = 1.6, h = 0.4, y = 1.4) {
  const F = frame(x, z, r);
  for (const lx of [-w / 2 + 0.1, w / 2 - 0.1]) { const [px, pz] = F(lx, -0.03); cyl(B, M.metal, px, 0.15, pz, 0.04, 0.04, y + h, 5, { tint: '#3a3a3a' }); }
  panel(B, M.atlas2, x, y, z, w, h, r, CELLS[key]);
}
function tag(x, y, z, r, w = 2.4, h = 1.2) { panel(B, M.atlas, x, y, z, w, h, r, CELLS['tag' + ((R() * 18) | 0)]); }
function poster(x, y, z, r, n = 1) { for (let i = 0; i < n; i++) panel(B, M.atlas, x + Math.cos(r) * i * 0.62, y + (R() - 0.5) * 0.1, z - Math.sin(r) * i * 0.62, 0.6, 0.9, r, CELLS['post' + ((R() * 10) | 0)]); }
function acUnit(x, y, z, r) { box(B, x, y, z, 0.8, 0.6, 0.35, { m: M.paint, r, tint: '#c8c8c0', faces: { s: { m: M.atlas, uv: CELLS.ac } } }); }
function dish(x, y, z, r) { const [px, pz] = [x + Math.sin(r) * 0.25, z + Math.cos(r) * 0.25]; cyl(B, M.paint, px, y, pz, 0.32, 0.36, 0.08, 8, { tint: '#d8d8d4' }); box(B, x, y - 0.1, z, 0.06, 0.2, 0.4, { m: M.metal, r }); }
function railingRun(x1, z1, x2, z2, h = 1.1, m = M.rail, solid = true) {
  const len = Math.hypot(x2 - x1, z2 - z1), r = Math.atan2(-(z2 - z1), x2 - x1);
  const cx = (x1 + x2) / 2, cz = (z1 + z2) / 2, ts = m.userData.ts;
  panel(B, m, cx, 0.15, cz, len, h, r, [0, 0, len / ts, h / ts], null, true);
  if (solid) phys.add(cx, cz, len, 0.15, r, 0, h + 0.15);
}
function fenceWood(x1, z1, x2, z2, h = 1.8) {
  const len = Math.hypot(x2 - x1, z2 - z1), r = Math.atan2(-(z2 - z1), x2 - x1);
  sbox((x1 + x2) / 2, 0.15, (z1 + z2) / 2, len, h, 0.08, { m: M.wood, r, top: false, tint: pick(R, ['#ffffff', '#d8c8b0', '#b8a890']) });
}
function wallRun(x1, z1, x2, z2, h, m) {
  const len = Math.hypot(x2 - x1, z2 - z1), r = Math.atan2(-(z2 - z1), x2 - x1);
  sbox((x1 + x2) / 2, 0.15, (z1 + z2) / 2, len, h, 0.3, { m, r, top: M.concrete });
}
function tpole(x, z) { cyl(B, M.wood, x, 0.15, z, 0.14, 0.11, 9, 6, { tint: '#6a5038' }); box(B, x, 8.4, z, 1.2, 0.12, 0.12, { m: M.wood, tint: '#5a4030' }); phys.add(x, z, 0.3, 0.3, 0, 0, 9); return [x, 8.5, z]; }
function wire(a, b, sag = 0.6) {
  const N = 6;
  for (let i = 0; i < N; i++) {
    const t0 = i / N, t1 = (i + 1) / N;
    const p = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t];
    wires.push(...p(t0), ...p(t1));
  }
}

// ---------------------------------------------------------------- vehicles (static parked)
export const CAR_COLS = ['#1a1a1c', '#c8c8c8', '#2a3a6a', '#7a1010', '#e8e8e4', '#3a3a3e', '#5a6a7a', '#2a4a2a', '#8a8a90', '#1a2a4a', '#6a2a5a', '#c0a060'];
export function carGeo(b, x, y, z, r, c, type = 'hatch', lit = false) {
  const F = frame(x, z, r);
  const dims = { hatch: [1.75, 3.9, 0.75, 0.62, 2.1, 0.15], saloon: [1.8, 4.6, 0.72, 0.6, 2.4, -0.1], van: [2.0, 5.2, 1.0, 1.1, 3.2, 0.9], cab: [1.8, 4.5, 0.8, 0.8, 2.4, -0.1] }[type];
  const [w, l, bh, ch, cl, co] = dims;
  box(b, x, y + 0.3, z, w, bh, l, { m: M.paint, r, tint: c, ao: 0.7 });
  const [cx, cz] = F(0, co * -1 + (type === 'van' ? -0.9 : 0));
  box(b, cx, y + 0.3 + bh, cz, w * 0.92, ch, type === 'van' ? l - 1.0 : cl, { m: M.paint, r, tint: c, ao: 1, faces: { s: { m: M.glass }, n: { m: M.glass }, e: { m: M.glass }, w: { m: M.glass }, t: { m: M.paint, tint: c } } });
  if (type === 'van') { const [vx, vz] = F(0, 0.2); box(b, vx, y + 0.3 + bh, vz, w * 0.93, ch, l - 1.6, { m: M.paint, r, tint: c, ao: 1 }); }
  for (const [lx, lz] of [[-w / 2, l * 0.32], [w / 2, l * 0.32], [-w / 2, -l * 0.32], [w / 2, -l * 0.32]]) {
    const [px, pz] = F(lx, lz); box(b, px, y, pz, 0.22, 0.62, 0.62, { m: M.paint, r, tint: '#0e0e0e' });
  }
  const [hx, hz] = F(0, l / 2 + 0.01), [tx, tz] = F(0, -l / 2 - 0.01);
  for (const s of [-1, 1]) {
    const [a, bb] = F(s * w * 0.36, l / 2 + 0.02); box(b, a, y + 0.6, bb, 0.32, 0.14, 0.04, { m: lit ? M.glow : M.paint, r, tint: lit ? '#fff8e0' : '#d8d8d0' });
    const [c2, d2] = F(s * w * 0.38, -l / 2 - 0.02); box(b, c2, y + 0.65, d2, 0.3, 0.14, 0.04, { m: lit ? M.glow : M.paint, r, tint: lit ? '#ff2020' : '#7a1010' });
  }
  box(b, hx, y + 0.35, hz, 0.52, 0.12, 0.03, { m: M.paint, r, tint: '#f0f0f0' });
  box(b, tx, y + 0.4, tz, 0.52, 0.12, 0.03, { m: M.paint, r, tint: '#f0d020' });
  if (type === 'cab') { const [sx, sz] = F(0, -0.1); box(b, sx, y + 0.3 + bh + ch, sz, 0.5, 0.14, 0.2, { m: M.glow, r, tint: '#ffa020' }); }
  return [w, l];
}
function parked(x, z, r) {
  const type = pick(R, ['hatch', 'hatch', 'saloon', 'saloon', 'van', 'cab']);
  const [w, l] = carGeo(B, x, 0, z, r, type === 'van' ? pick(R, ['#e8e8e4', '#e8e8e4', '#3a3a3e']) : type === 'cab' ? '#151517' : pick(R, CAR_COLS), type);
  phys.add(x, z, w, l, r, 0, type === 'van' ? 2.3 : 1.45, 'car');
}

function mergeGeos(gs) {
  if (!gs.length) return new THREE.BufferGeometry();
  let n = 0, idx = 0; for (const g of gs) { n += g.attributes.position.count; idx += g.index.count; }
  const out = new THREE.BufferGeometry(), names = Object.keys(gs[0].attributes), arrs = {};
  for (const k of names) arrs[k] = new Float32Array(n * gs[0].attributes[k].itemSize);
  const I = new Uint32Array(idx); let vo = 0, io = 0;
  for (const g of gs) { for (const k of names) arrs[k].set(g.attributes[k].array, vo * g.attributes[k].itemSize);
    for (let i = 0; i < g.index.count; i++) I[io + i] = g.index.array[i] + vo; vo += g.attributes.position.count; io += g.index.count; }
  for (const k of names) out.setAttribute(k, new THREE.BufferAttribute(arrs[k], gs[0].attributes[k].itemSize));
  out.setIndex(new THREE.BufferAttribute(I, 1)); return out;
}
// ---------------------------------------------------------------- buildings
function tower(x, z, w, d, floors, r, v, nameKey) {
  const F = fac('tower', v), h = floors * F.floorH;
  const uv = (len, o) => fuv(F, len, floors, o);
  sbox(x, 0, z, w, h, d, { m: F.m, r, faces: { s: { m: F.m, uv: uv(w, 0) }, n: { m: F.m, uv: uv(w, 0.5) }, e: { m: F.m, uv: uv(d, 0.25) }, w: { m: F.m, uv: uv(d, 0.75) }, t: M.felt }, ao: 0.8 });
  const P = frame(x, z, r);
  for (const [lx, lz, pw, pd] of [[0, d / 2 - 0.15, w, 0.3], [0, -d / 2 + 0.15, w, 0.3], [w / 2 - 0.15, 0, 0.3, d], [-w / 2 + 0.15, 0, 0.3, d]]) { const [px, pz] = P(lx, lz); box(B, px, h, pz, pw, 0.9, pd, { m: M.concrete, r, top: M.concrete, ao: 1 }); }
  const [px, pz] = P(w * 0.2, 0); box(B, px, h, pz, 7, 3.2, 5, { m: M.concrete, r, top: M.felt });
  const [qx, qz] = P(-w * 0.25, -d * 0.1); box(B, qx, h, qz, 4, 2.2, 4, { m: M.concreteDark, r, top: M.felt });
  for (let i = 0; i < 3; i++) { const [ax, az] = P(-w * 0.35 + i * 1.2, d * 0.2); box(B, ax, h, az, 0.05, 3 + R() * 2, 0.05, { m: M.metal, r }); }
  const [cx, cz] = P(0, d / 2 + 1.5);
  box(B, cx, 3.2, cz, 7, 0.3, 3, { m: M.concrete, r, bottom: M.concrete });
  box(B, cx, 3.05, cz, 2.5, 0.12, 1.2, { m: M.glow, r, tint: '#f0f4ff' });
  addLamp(cx, 2.9, cz, 0xe8f0ff, 0.7, 5);
  if (nameKey) { const [nx, nz] = P(0, d / 2 + 3.05); panel(B, M.atlas2, nx, 3.25, nz, 4, 0.75, r, CELLS[nameKey]); }
  blinkers.push([x, h + 3.4, z]);
  fp(x, z, w, d, r, '#5a5a5e');
  for (let i = 0; i < 2; i++) { const [tx, tz] = P(-w / 2 + 3 + R() * (w - 6), d / 2 + 0.02); tag(tx, 0.5, tz, r, 2.6, 1.3); }
}
function lowrise(x, z, len, floors, r, v, nameKey) {
  const F = fac('lowrise', v), fh = F.floorH, h = floors * fh, d = 9;
  const uv = (l, o) => fuv(F, l, floors, o);
  const brick = M['brick_' + FV.lowrise[v % 3].brick];
  sbox(x, 0, z, len, h, d, { m: brick, r, faces: { s: { m: F.m, uv: uv(len, 0) }, n: { m: F.m, uv: uv(len, 0.37) }, t: M.felt }, ao: 0.75 });
  box(B, x, h, z, len + 0.4, 0.6, d + 0.4, { m: M.concrete, r, top: M.felt, ao: 1 });
  const P = frame(x, z, r);
  for (let f = 1; f < floors; f++) {
    const y = f * fh - 0.25;
    const [dx, dz] = P(0, d / 2 + 0.8); box(B, dx, y, dz, len, 0.25, 1.6, { m: M.concrete, r, bottom: M.concreteDark, top: M.concrete });
    const [px, pz] = P(0, d / 2 + 1.55); box(B, px, y + 0.25, pz, len, 1.0, 0.15, { m: M.concrete, r, top: M.concrete });
    for (let s = -len / 2 + 4; s < len / 2 - 2; s += 8) {
      const [lx, lz] = P(s, d / 2 + 0.03); box(B, lx, y + 2.35, lz, 0.25, 0.15, 0.08, { m: M.glow, r, tint: R() < 0.8 ? '#ffd090' : '#f0f6ff' });
      if (R() < 0.3) addLamp(lx, y + 2.2, lz, 0xffc880, 0.35, 0, -1);
      halos.push(lx, y + 2.3, lz, 0xffc080);
    }
    if (R() < 0.5) { const [tx, tz] = P(-len / 2 + 5 + R() * (len - 10), d / 2 + 1.64); tag(tx, y + 0.35, tz, r, 2.2, 0.8); }
  }
  // stair core at one end
  const [sx, sz] = P(len / 2 + 2.5, 0);
  sbox(sx, 0, sz, 5, h + 1.4, 6, { m: brick, r, top: M.felt });
  for (let f = 0; f < floors; f++) { const [wx, wz] = P(len / 2 + 2.5, 3.02); box(B, wx, f * fh + 1.2, wz, 0.6, 1.4, 0.05, { m: M.glow, r, tint: '#c8d8c0' }); }
  const [dx2, dz2] = P(len / 2 + 2.5, 3.01); panel(B, M.atlas, dx2, 0.15, dz2, 1.1, 2.2, r, CELLS.door);
  if (nameKey) { const [nx, nz] = P(len / 2 + 2.5, 3.03); panel(B, M.atlas, nx, 2.6, nz, 2.8, 0.55, r, CELLS[nameKey]); }
  for (let i = 0; i < 3; i++) { const [tx, tz] = P(-len / 2 + 3 + R() * (len - 6), d / 2 + 0.03); tag(tx, 0.4, tz, r, 2.4, 1.2); }
  fp(x, z, len, d, r, '#6a5048'); fp(sx, sz, 5, 6, r, '#6a5048');
}
function garages(x, z, n, r) {
  const w = n * 3, P = frame(x, z, r);
  sbox(x, 0, z, w, 2.5, 6, { m: M.brick_brown, r, faces: { s: { m: M.shutter, uv: [0, 0, n, 2.5 / 3] } }, top: M.felt });
  box(B, x, 2.5, z, w + 0.3, 0.3, 6.3, { m: M.concrete, r, top: M.felt });
  for (let i = 0; i <= n; i++) { const [px, pz] = P(-w / 2 + i * 3, 3.05); box(B, px, 0, pz, 0.3, 2.5, 0.12, { m: M.brick_brown, r }); }
  for (let i = 0; i < n; i++) if (R() < 0.55) { const [tx, tz] = P(-w / 2 + 1.5 + i * 3, 3.08); tag(tx, 0.3, tz, r, 2.6, 1.3); }
  fp(x, z, w, 6, r, '#5a4a40');
}
function playground(x, z) {
  flat(B, M.rubberTop, x, 0.16, z, 18, 14);
  railingRun(x - 9, z - 7, x + 9, z - 7, 1.0, M.palisade); railingRun(x - 9, z + 7, x - 1, z + 7, 1.0, M.palisade); railingRun(x + 1, z + 7, x + 9, z + 7, 1.0, M.palisade);
  railingRun(x - 9, z - 7, x - 9, z + 7, 1.0, M.palisade); railingRun(x + 9, z - 7, x + 9, z + 7, 1.0, M.palisade);
  // swings
  for (const lx of [-6, -2]) cyl(B, M.paint, x + lx, 0.15, z - 3, 0.07, 0.07, 2.4, 5, { tint: '#c03020' });
  box(B, x - 4, 2.5, z - 3, 4.4, 0.12, 0.12, { m: M.paint, tint: '#c03020' });
  for (const lx of [-5, -3]) { box(B, x + lx, 0.6, z - 3, 0.5, 0.06, 0.25, { m: M.paint, tint: '#111' }); box(B, x + lx - 0.2, 0.66, z - 3, 0.02, 1.85, 0.02, { m: M.metal }); box(B, x + lx + 0.2, 0.66, z - 3, 0.02, 1.85, 0.02, { m: M.metal }); }
  phys.add(x - 4, z - 3, 4.6, 0.4, 0, 0, 2.6);
  // slide
  sbox(x + 4, 0.15, z + 2, 1.2, 1.8, 1.2, { m: M.paint, tint: '#2060c0' });
  const a = [x + 4.6, 1.95, z + 2], b2 = [x + 3.4, 1.95, z + 2];
  B.quad(M.paint, [x + 3.4, 0.3, z + 5.5], [x + 4.6, 0.3, z + 5.5], a, b2, [0, 0, 1, 1], col('#e0c020'));
  B.quad(M.paint, [x + 4.6, 0.3, z + 5.5], [x + 3.4, 0.3, z + 5.5], b2, a, [0, 0, 1, 1], col('#a08010'));
  cyl(B, M.paint, x + 2, 0.15, z + 3, 0.6, 0.6, 0.3, 8, { tint: '#20a040' });
  bench(x, z + 8.5, 0); bin(x + 2.5, z + 8.5);
  sign(x - 6, z + 7.3, 0, 'noball', 0.9, 0.6, 1.2);
}
function binStore(x, z, r) {
  const P = frame(x, z, r);
  for (const [lx, lz, w, d] of [[0, -2, 7, 0.3], [-3.5, 0, 0.3, 4], [3.5, 0, 0.3, 4]]) { const [px, pz] = P(lx, lz); sbox(px, 0.15, pz, w, 1.9, d, { m: M.brick_brown, r, top: M.concrete }); }
  for (const lx of [-2, 0.3, 2.4]) { const [px, pz] = P(lx, -0.6); dumpster(px, pz, r, pick(R, ['#3a4a5a', '#4a5a3a', '#5a5a5a']), false); }
  const [tx, tz] = P(0, -1.83); tag(tx, 0.5, tz, r, 3, 1.3);
}
function grassPatch(x, z, w, d, trees = 2, noBall = true) {
  flat(B, M.grassTop, x, 0.16, z, w, d);
  for (let i = 0; i < trees; i++) tree(x + (R() - 0.5) * (w - 4), z + (R() - 0.5) * (d - 4), 0.8 + R() * 0.5, 0.15);
  if (noBall) sign(x - w / 2 + 1.5, z + d / 2 - 0.5, 0, 'noball', 0.9, 0.6, 1.2);
  litter(x, z, 4, Math.min(w, d) / 2);
}

// --- rows along block edges ---
function terraceRow(e, s0, s1, v = 0, garden = 9) {
  const n = Math.floor((s1 - s0) / 5); if (n < 2) return;
  const L = n * 5, sc = s0 + L / 2, inset = 6.5, d = 9;
  const [cx, cz] = ept(e, sc, inset + d / 2), r = e.r;
  const F = fac('terrace', v);
  const brick = M['brick_' + FV.terrace[v % 3].brick];
  const uo = Math.floor(R() * 8) / 8;
  sbox(cx, 0, cz, L, 6, d, { m: brick, r, faces: { s: { m: F.m, uv: [uo, 0, uo + n / 8, 1] }, n: { m: F.m, uv: [uo + 0.5, 0, uo + 0.5 + n / 8, 1] }, t: false }, ao: 0.7 });
  gable(B, M.slate, brick, cx, 6, cz, L, d, 2.7, r);
  const P = frame(cx, cz, r);
  for (let k = 0; k <= n; k += 2) {
    const [chx, chz] = P(-L / 2 + k * 5, 0);
    box(B, chx, 7.4, chz, 0.9, 2.0, 1.6, { m: brick, r, top: M.concrete });
    for (let p = 0; p < 3; p++) { const [ppx, ppz] = P(-L / 2 + k * 5, -0.5 + p * 0.5); cyl(B, M.paint, ppx, 9.4, ppz, 0.12, 0.1, 0.45, 5, { tint: '#9a4a2a' }); }
    if (R() < 0.4) { const [ax, az] = P(-L / 2 + k * 5, 0.3); box(B, ax, 9.4, az, 0.04, 1.4, 0.04, { m: M.metal, r }); box(B, ax, 10.5, az, 1.0, 0.04, 0.04, { m: M.metal, r }); }
  }
  for (let k = 0; k < n; k++) {
    const sDoor = s0 + k * 5 + 5 - 1.05;
    // front garden wall with gate gap
    const wa = s0 + k * 5, wb = s0 + k * 5 + 5;
    const hedge = R() < 0.3;
    for (const [a, b] of [[wa, sDoor - 0.6], [sDoor + 0.6, wb]]) {
      if (b - a < 0.2) continue;
      const [p1x, p1z] = ept(e, a, 4.8), [p2x, p2z] = ept(e, b, 4.8);
      const len = b - a, mx = (p1x + p2x) / 2, mz = (p1z + p2z) / 2;
      if (hedge) sbox(mx, 0.15, mz, len, 1.0, 0.6, { m: M.hedge, r, top: M.hedge });
      else sbox(mx, 0.15, mz, len, 0.65, 0.25, { m: brick, r, top: M.concrete });
    }
    // garden paving + bins
    const [gx, gz] = ept(e, wa + 2.5, 5.7); flat(B, M.pathTop, gx, 0.16, gz, 5, 1.6, r, null, '#8a8a8a');
    if (R() < 0.65) { const [bx, bz] = ept(e, wa + 1.2, 5.6); wheelie(bx, bz, r, pick(R, ['#2a4a2a', '#1a1a1a', '#3a5a8a', '#6a6a6a'])); if (R() < 0.5) { const [b2x, b2z] = ept(e, wa + 2.0, 5.6); wheelie(b2x, b2z, r, pick(R, ['#2a4a2a', '#1a1a1a', '#3a5a8a'])); } }
    if (R() < 0.15) { const [dx, dz] = ept(e, wa + 2.5, inset - 0.05); dish(dx, 4.6, dz, r); }
    // rear garden
    const [f1x, f1z] = ept(e, wa, inset + d), [f2x, f2z] = ept(e, wa, inset + d + garden);
    fenceWood(f1x, f1z, f2x, f2z, 1.7);
    const [gx2, gz2] = ept(e, wa + 2.5, inset + d + garden / 2); flat(B, M.grassTop, gx2, 0.16, gz2, 5, garden, r);
    if (R() < 0.25) { const [shx, shz] = ept(e, wa + 2.5, inset + d + garden - 1.4); sbox(shx, 0.15, shz, 2.2, 2.0, 1.8, { m: M.wood, r, top: M.felt }); }
  }
  const [f1x, f1z] = ept(e, s0 + L, inset + d), [f2x, f2z] = ept(e, s0 + L, inset + d + garden); fenceWood(f1x, f1z, f2x, f2z, 1.7);
  const [b1x, b1z] = ept(e, s0, inset + d + garden), [b2x, b2z] = ept(e, s0 + L, inset + d + garden); fenceWood(b1x, b1z, b2x, b2z, 1.9);
  fp(cx, cz, L, d, r, '#6a5a48');
  // telegraph poles + wires
  for (let k = 0; k < n; k += 6) {
    const [tx, tz] = ept(e, s0 + k * 5 + 2, 0.6); const top = tpole(tx, tz);
    for (let j = 0; j < 6 && k + j < n; j++) { const [hx, hz] = ept(e, s0 + (k + j) * 5 + 2.5, inset - 0.05); wire(top, [hx, 5.6, hz], 0.4); }
  }
}
const SHOPS = [
  ['GOLDEN WINGS', 'FRIED CHICKEN · BURGERS · RIBS', '#c8102e', '#ffd200', 'chicken'],
  ['CLOUD 9 VAPES', 'E-LIQUIDS · DISPOSABLES · CBD', '#161616', '#f2d200', 'vape'],
  ['FONE FIX', 'UNLOCKING · REPAIRS · TOP UP', '#1689c8', '#ffffff', 'phone'],
  ['AMIR FOOD & WINE', 'OFF LICENCE · OPEN LATE', '#0e5a2a', '#ffffff', 'food'],
  ['FRESH CUTZ', 'BARBERS · WALK INS WELCOME', '#111111', '#e0e0e0', 'barber'],
  ['ISTANBUL GRILL', 'KEBAB · PIZZA · FREE DELIVERY', '#a01010', '#ffffff', 'kebab'],
  ['LUCKY STAR BETS', '', '#0a2a6a', '#ffd000', 'bookie'],
  ['VIDEO WORLD', '', '#3a3a3a', '#aaaaaa', 'shut'],
  ['ANGEL NAILS', 'NAILS · LASHES · BROWS', '#e85aa0', '#ffffff', 'nails'],
  ["ROSIE'S CAFE", 'FULL ENGLISH ALL DAY', '#f4f0e0', '#1a4020', 'cafe'],
  ['EVERYTHING £1', '& MORE', '#e8d000', '#c00000', 'pound'],
  ['HIGH ROAD PHARMACY', 'NHS PRESCRIPTIONS', '#0a7a4a', '#ffffff', 'pharmacy'],
  ['STAR CARS', 'MINICABS 24HR · AIRPORTS', '#101010', '#ffcc00', 'minicab'],
  ['', '', '#ffffff', '#c00000', 'closed'],
  ['CASH 4 GOLD', 'WE BUY · WE SELL · PAWN', '#d4a017', '#101010', 'cash'],
  ['GOLDEN DRAGON', 'CHINESE TAKEAWAY', '#b01818', '#ffd700', 'chinese'],
  ['OCEAN FISH BAR', 'FISH & CHIPS · KEBABS', '#1060c0', '#ffffff', 'fish'],
  ['JJ DISCOUNT', '', '#2a2a2a', '#888888', 'shut'],
  ['IRIE JERK SHACK', 'CARIBBEAN TAKEAWAY', '#108030', '#ffd800', 'jerk'],
  ['POLSKI SKLEP', 'DELIKATESY', '#ffffff', '#c81030', 'food'],
  ['SUPREME DRY CLEANERS', 'ALTERATIONS · SHOE REPAIR', '#2a2a5a', '#ffffff', 'cleaner'],
  ['HOSPICE SHOP', 'CHARITY · DONATIONS WELCOME', '#5a2a7a', '#ffffff', 'charity'],
  ['MOBILE WORLD', 'PHONES · ACCESSORIES · SIM', '#ff6a00', '#101010', 'phone'],
  ["KING'S FADE", 'GENTS BARBER', '#1a1a1a', '#d4af37', 'barber'],
  ['24/7 EXPRESS', 'GROCERIES · LOTTERY · PAYPOINT', '#002a7a', '#ff2a2a', 'food'],
  ['VAPE KINGZ', '', '#3a0a5a', '#4af0ff', 'vape'],
  ['TOTAL TILES', '', '#3a3a3a', '#999999', 'shut'],
  ['CRISPY CORNER', 'CHICKEN · WINGS · SHAKES', '#ff7a00', '#ffffff', 'chicken'],
  ['FOXLEY & CO', 'ESTATE AGENTS · LETTINGS', '#ffffff', '#1a2a4a', 'agent'],
  ["MO'S PIZZA & CHICKEN", '', '#0a5a2a', '#ffffff', 'chicken'],
  ['ANTEP OCAKBASI', 'CHARCOAL GRILL', '#2a1a10', '#f0c070', 'kebab'],
  ['', '', '#ffffff', '#c00000', 'closed'],
  ['SPEEDY PRINT', 'KEYS CUT · PRINTING · PHOTOS', '#e0e0e0', '#c00000', 'cleaner'],
];
const SHOP_LIGHT = { chicken: 0xfff4e0, vape: 0xc060ff, phone: 0xe8f4ff, food: 0xf0fff0, barber: 0xe8f0ff, kebab: 0xfff0d8, bookie: 0x6080ff, nails: 0xffc0e0, cafe: 0xffe8c0, pound: 0xfff8d0, pharmacy: 0xd0ffe0, minicab: 0xffe0a0, cash: 0xfff0b0, chinese: 0xfff0d0, fish: 0xe8f4ff, jerk: 0xfff0c0, cleaner: 0xf8f0ff, charity: 0xfff0e0, agent: 0xffffff, laundry: 0xe0f4ff };
let shopCursor = 0;
function paradeRow(e, s0, s1, opts = {}) {
  const n = Math.floor((s1 - s0) / 6); if (n < 1) return;
  const L = n * 6, d = 12, inset = 4.5, r = e.r;
  const F = fac('parade', (R() * 2) | 0);
  const brick = M[pick(R, ['brick_stock', 'brick_red', 'brick_brown'])];
  const [ux, uz] = ept(e, s0 + L / 2, inset + d / 2);
  sbox(ux, 4.2, uz, L, 6, d, { m: brick, r, faces: { s: { m: F.m, uv: [0, 0, n / 6, 1] }, n: { m: F.m, uv: [0.5, 0, 0.5 + n / 6, 1] }, t: M.felt }, ao: 1 });
  const PU = frame(ux, uz, r);
  for (const lz of [d / 2 - 0.15, -d / 2 + 0.15]) { const [px, pz] = PU(0, lz); box(B, px, 10.2, pz, L, 0.8, 0.3, { m: brick, r, top: M.concrete }); }
  // deep 1960s concrete canopy over the shopfronts (flats above), stained underside, dirty lip
  { const cd = 2.3, [px, pz] = PU(0, d / 2 + cd / 2);
    box(B, px, 3.95, pz, L, 0.32, cd, { m: M.concrete, r, top: M.felt, bottom: M.canopyUnder, tint: '#b0aca4', ao: 0.4 });
    const [lx, lz] = PU(0, d / 2 + cd - 0.06); box(B, lx, 4.27, lz, L, 0.14, 0.12, { m: M.concrete, r, tint: '#8a867e' });
    for (let k = 0; k < n; k++) if (R() < 0.35) { const [tx, tz] = PU(-L / 2 + 3 + k * 6 + (R() - 0.5) * 3, d / 2 + cd - 0.3); box(B, tx, 4.27, tz, 0.5 + R(), 0.12, 0.3, { m: M.hedge, r, tint: '#6a7a4a' }); }
  }
  for (let k = 0; k < n; k++) {
    const sc = s0 + k * 6 + 3;
    let shop;
    if (opts.special && opts.special[k]) shop = opts.special[k];
    else { shop = SHOPS[shopCursor % SHOPS.length]; shopCursor++; }
    const enter = !!shop.enter;
    const uv = shopCell(shop, enter);
    const [cx, cz] = ept(e, sc, inset + d / 2);
    const P = frame(cx, cz, r);
    if (!enter) {
      sbox(cx, 0, cz, 6, 4.2, d, { m: brick, r, faces: { s: { m: M.atlas, uv: [uv[0], uv[1], uv[2], uv[1] + (uv[3] - uv[1])] } }, top: false });
    } else hollowShop(P, r, uv, shop, brick);
    // rear details
    const [ax, az] = PU(L / 2 - 3 - k * 6, -d / 2 - 0.2);
    if (R() < 0.7) acUnit(ax + (R() - 0.5) * 2, 2.6 + R() * 2, az, r + Math.PI);
    if (k % 2 === 1 || R() < 0.25) { const [wx, wz] = PU(L / 2 - 4.2 - k * 6, -d / 2 - 0.2), [cx2, cz2] = PU(L / 2 - 4.2 - k * 6, -d / 2 - 0.7);
      box(B, wx, 3.1, wz, 0.32, 0.22, 0.3, { m: M.metal, r, tint: '#3a3a3a' }); box(B, wx, 3.06, wz, 0.24, 0.05, 0.22, { m: M.glow, r, tint: '#e8f0a0' });
      lamps.push({ x: cx2, y: 2.8, z: cz2, color: 0xd8e0a0, intensity: 0.6, prio: 0 }); halos.push(wx, 3.02, wz, 0xd8e098);
      cones.push([cx2, 3.0, cz2, 0.16, 1.5, 3.0, 0xd0d890, 0.9]); pools.push([cx2, cz2, 3, 0xc8d090]); }
    if (R() < 0.5) { const [tx, tz] = PU(L / 2 - 3 - k * 6, -d / 2 - 0.03); tag(tx, 0.5, tz, r + Math.PI, 2.6, 1.3); }
    const [rdx, rdz] = PU(L / 2 - 1.5 - k * 6, -d / 2 - 0.02); panel(B, M.atlas, rdx, 0.15, rdz, 1.0, 2.1, r + Math.PI, CELLS.door);
    if (R() < 0.45) { const [bx, bz] = PU(L / 2 - 3 - k * 6 + (R() - 0.5) * 2, -d / 2 - 1.8); dumpster(bx, bz, r, pick(R, ['#3a4a5a', '#4a5a3a', '#5a5a5a', '#2a3a6a'])); }
    if (R() < 0.35) { const [bx, bz] = PU(L / 2 - 3 - k * 6, -d / 2 - 0.8); wheelie(bx, bz, r, pick(R, ['#2a4a2a', '#1a1a1a'])); }
    if (R() < 0.3) { const [dx, dz] = PU(L / 2 - 3 - k * 6, d / 2 + 0.05); dish(dx, 8.4, dz, r); }
    // light spill from open shops
    const typ = shop[4];
    if (typ !== 'shut' && typ !== 'closed') {
      const [lx, lz] = ept(e, sc, inset - 1.6);
      const c = SHOP_LIGHT[typ] || 0xffffff;
      pools.push([lx, lz, 3.6, c]);
      if (k % 2 === 0 || enter) lamps.push({ x: lx, y: 2.6, z: lz, color: c, intensity: 0.55, prio: enter ? 1 : -0.5 });
      if (['chicken', 'kebab', 'food', 'chinese', 'fish', 'jerk'].includes(typ) && R() < 0.6) idleSpots.push([lx, lz, r]);
      // projecting signs
      if (typ === 'barber') { const [bx, bz] = ept(e, sc - 2.6, inset - 0.3); cyl(B, M.glow, bx, 2.0, bz, 0.12, 0.12, 0.9, 6, { tint: '#f0f0f0', ao: false }); for (let i = 0; i < 3; i++) cyl(B, M.glow, bx, 2.1 + i * 0.28, bz, 0.125, 0.125, 0.1, 6, { tint: '#d02020', ao: false }); }
      if (typ === 'pharmacy') { const [bx, bz] = ept(e, sc - 2.7, inset - 0.5); box(B, bx, 3.0, bz, 0.15, 0.8, 0.25, { m: M.glow, r, tint: '#10e060' }); box(B, bx, 3.28, bz, 0.15, 0.25, 0.8, { m: M.glow, r, tint: '#10e060' }); }
      if (typ === 'cafe' || (typ === 'food' && R() < 0.5)) { const [awx, awz] = ept(e, sc, inset - 0.7); const a = frame(awx, awz, r); const p1 = a(-3, -0.7), p2 = a(3, -0.7), p3 = a(3, 0.7), p4 = a(-3, 0.7); B.quad(M.atlas2, [p1[0], 2.7, p1[1]], [p2[0], 2.7, p2[1]], [p3[0], 3.4, p3[1]], [p4[0], 3.4, p4[1]], CELLS.awning); }
    }
  }
  fp(ux, uz, L, d, r, '#7a6a58');
  return { L, d };
}
function hollowShop(P, r, uv, shop, brick) {
  const W = 6, D = 12, H = 4.2;
  const [u0, v0, u1, v1] = uv, du = u1 - u0, dv = v1 - v0;
  const [dl, dr] = uv.door; // fractions
  const bx = (lx, lz) => P(lx, lz);
  const add = (lx, y, lz, w, h, d, o) => { const [x, z] = bx(lx, lz); sbox(x, y, z, w, h, d, { r, ...o }); };
  // walls
  add(0, 0, -D / 2 + 0.15, W, H, 0.3, { m: M.wallInt, faces: { n: brick }, top: false });
  add(-W / 2 + 0.15, 0, 0, 0.3, H, D, { m: M.wallInt, top: false });
  add(W / 2 - 0.15, 0, 0, 0.3, H, D, { m: M.wallInt, top: false });
  { const [x, z] = bx(0, 0); box(B, x, 3.6, z, W, 0.6, D, { m: M.wallInt, r, bottom: M.wallInt, top: false, faces: { s: false, n: false, e: false, w: false } }); }
  // front pieces with atlas sub-uvs. door spans [dl,dr] of width (viewer left->right = local -x -> +x)
  const fx = f => -W / 2 + f * W;
  const fy = 4.2 * 30 / 128; // fascia height fraction from top => compute in metres
  const fasciaH = H * (30 / 128);
  const glassTop = H - fasciaH;
  const piece = (fa, fb, y0, y1) => {
    const lx = (fx(fa) + fx(fb)) / 2, w = (fb - fa) * W;
    const sub = [u0 + fa * du, v0 + (y0 / H) * dv, u0 + fb * du, v0 + (y1 / H) * dv];
    add(lx, y0, D / 2 - 0.1, w, y1 - y0, 0.2, { m: M.glass, faces: { s: { m: M.atlas, uv: sub }, n: M.glass, e: brick, w: brick }, top: false });
  };
  piece(0, dl, 0, glassTop); piece(dr, 1, 0, glassTop); piece(0, 1, glassTop, H); piece(dl, dr, 2.7, glassTop);
  // floor + lights
  const type = shop[4];
  { const [x, z] = bx(0, 0); flat(B, type === 'laundry' ? M.vinylInt : M.tileInt, x, 0.16, z, W - 0.6, D - 0.6, r); }
  for (const lz of [-3, 1.5]) { const [x, z] = bx(0, lz); box(B, x, 3.5, z, 0.3, 0.08, 2.4, { m: M.glow, r, tint: '#f4fbff' }); }
  if (type === 'laundry') {
    for (let i = 0; i < 5; i++) { const [x, z] = bx(-W / 2 + 0.75, -D / 2 + 1.6 + i * 0.85); sbox(x, 0.15, z, 0.75, 0.9, 0.8, { m: M.paint, r: r + Math.PI / 2, tint: '#e8e8e4', faces: { s: { m: M.atlas, uv: CELLS.washer } } }); }
    for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) { const [x, z] = bx(W / 2 - 0.75, -D / 2 + 1.6 + i * 0.9); box(B, x, 0.15 + j * 0.95, z, 0.8, 0.95, 0.85, { m: M.paint, r: r - Math.PI / 2, tint: '#9aa0a6', faces: { s: { m: M.atlas, uv: CELLS.dryer } } }); }
    { const [x, z] = bx(W / 2 - 0.75, -D / 2 + 3.0); phys.add(x, z, 0.85, 3.8, r, 0, 2); }
    for (let i = 0; i < 4; i++) { const [x, z] = bx(-W / 2 + 0.75, -D / 2 + 6.0 + i * 0.85); sbox(x, 0.15, z, 0.75, 0.9, 0.8, { m: M.paint, r: r + Math.PI / 2, tint: '#e8e8e4', faces: { s: { m: M.atlas, uv: CELLS.washer } } }); }
    { const [x, z] = bx(0.3, 0); bench(x, z, r + Math.PI / 2); }
    { const [x, z] = bx(0, -D / 2 + 0.6); sbox(x, 0.15, z, 2.4, 0.95, 0.8, { m: M.wood, r, top: M.paint }); }
    { const [x, z] = bx(1.6, 3.8); cyl(B, M.paint, x, 0.15, z, 0.25, 0.3, 0.55, 8, { tint: '#2050c0' }); }
    { const [x, z] = bx(-1.0, -D / 2 + 0.33); panel(B, M.atlas, x, 1.5, z, 1.0, 1.5, r, CELLS['post' + 3]); }
  } else {
    { const [x, z] = bx(0, -D / 2 + 2.6); sbox(x, 0.15, z, W - 0.6, 1.05, 0.9, { m: M.metal, r, top: M.glass, tint: '#b8bcc0' }); }
    { const [x, z] = bx(0, -D / 2 + 0.33); panel(B, M.atlas, x, 2.2, z, 4.8, 1.2, r, CELLS.menu); }
    { const [x, z] = bx(W / 2 - 0.55, -D / 2 + 4.5); sbox(x, 0.15, z, 0.8, 2.0, 0.8, { m: M.paint, r: r - Math.PI / 2, tint: '#202020', faces: { s: { m: M.atlas, uv: CELLS.fridge } } }); }
    for (const lz of [1.2, 3.4]) {
      const [x, z] = bx(-1.6, lz); sbox(x, 0.15, z, 0.9, 0.75, 0.9, { m: M.paint, r, tint: '#d0d0c8' });
      for (const dx of [-0.85, 0.85]) { const [sx, sz] = bx(-1.6 + dx, lz); cyl(B, M.paint, sx, 0.15, sz, 0.18, 0.18, 0.45, 6, { tint: '#c8102e' }); }
    }
    { const [x, z] = bx(1.5, 2); litter(x, z, 3, 1.5); }
  }
}
function cityRow(e, s0, s1) {
  let s = s0;
  while (s < s1 - 10) {
    const w = Math.min(s1 - s, 14 + R() * 18);
    if (s1 - s - w < 10) { /* absorb remainder */ }
    const ww = (s1 - s - w < 10) ? s1 - s : w;
    const isOffice = R() < 0.6;
    const kind = isOffice ? 'office' : 'stone';
    const F = fac(kind, (R() * 3) | 0);
    const floors = isOffice ? 6 + ((R() * 14) | 0) : 4 + ((R() * 4) | 0);
    const h = floors * F.floorH, d = 16 + R() * 8;
    const [cx, cz] = ept(e, s + ww / 2, 4.5 + d / 2), r = e.r;
    const uo = Math.floor(R() * 4) / F.bays;
    const uv = len => fuv(F, len, floors, uo);
    sbox(cx, 0, cz, ww, h, d, { m: F.m, r, faces: { s: { m: F.m, uv: uv(ww) }, n: { m: F.m, uv: uv(ww) }, e: { m: F.m, uv: uv(d) }, w: { m: F.m, uv: uv(d) }, t: M.felt }, ao: 0.85 });
    const P = frame(cx, cz, r);
    box(B, cx, h, cz, ww + 0.3, 0.8, d + 0.3, { m: isOffice ? M.concreteDark : M.stone, r, top: M.felt, ao: 1 });
    if (R() < 0.7) { const [px, pz] = P((R() - 0.5) * ww * 0.5, (R() - 0.5) * d * 0.4); box(B, px, h + 0.8, pz, 4 + R() * 5, 2 + R() * 2, 3 + R() * 4, { m: M.metal, r, top: M.felt, tint: '#8a8e94' }); }
    if (h > 45) blinkers.push([cx, h + 1.2, cz]);
    const [dx, dz] = P(0, d / 2 + 0.03);
    if (!isOffice) { panel(B, M.atlas, dx, 0.15, dz, 1.6, 2.6, r, CELLS.door); addLamp(dx, 3.2, dz, 0xfff0d0, 0.4, 3, -1); halos.push(dx, 3.0, dz, 0xffe0a0); box(B, dx, 2.9, dz + 0, 0.3, 0.4, 0.3, { m: M.glow, r, tint: '#ffe0a0' }); }
    else { pools.push([...ept(e, s + ww / 2, 3.2), 4, 0xd8e8ff]); }
    fp(cx, cz, ww, d, r, isOffice ? '#4a5260' : '#8a8270');
    s += ww;
  }
}

// ---------------------------------------------------------------- blocks
const BL = [
  { id: 'W1', x0: -310, x1: -85, z0: -320, z1: -100, kind: 'estate1', zone: 'Northfield Estate' },
  { id: 'W2', x0: -310, x1: -85, z0: -80, z1: -5, kind: 'estate2', zone: 'Northfield Estate' },
  { id: 'W3', x0: -310, x1: -85, z0: 5, z1: 105, kind: 'estate3', zone: 'Marlowe Estate' },
  { id: 'M1', x0: -75, x1: 50, z0: -320, z1: -205, kind: 'terrace', fronts: 'SWE', zone: 'Camberwell' },
  { id: 'M2', x0: -75, x1: 50, z0: -195, z1: -100, kind: 'terrace', fronts: 'NWE', zone: 'Camberwell' },
  { id: 'M3', x0: -75, x1: 50, z0: -80, z1: -5, kind: 'parade', fronts: 'S', sides: 'WE', zone: 'Peckham High Street', special: 'chicken' },
  { id: 'M4', x0: -75, x1: -5, z0: 5, z1: 105, kind: 'park', zone: 'Marlowe Rec' },
  { id: 'M5', x0: 5, x1: 50, z0: 5, z1: 50, kind: 'parade', fronts: 'N', back: 'S', zone: 'Peckham High Street' },
  { id: 'M6', x0: 5, x1: 50, z0: 60, z1: 105, kind: 'terrace', fronts: 'NS', zone: 'Victoria Grove', pub: true },
  { id: 'C1', x0: 60, x1: 165, z0: -320, z1: -205, kind: 'city', fronts: 'SWE', zone: 'Borough' },
  { id: 'C2', x0: 60, x1: 165, z0: -195, z1: -100, kind: 'city', fronts: 'NWE', zone: 'Borough' },
  { id: 'C3', x0: 60, x1: 165, z0: -80, z1: -5, kind: 'parade', fronts: 'S', sides: 'WE', zone: 'Peckham High Street' },
  { id: 'C4', x0: 60, x1: 165, z0: 5, z1: 50, kind: 'parade', fronts: 'N', back: 'S', zone: 'Peckham High Street', special: 'laundry' },
  { id: 'C5', x0: 60, x1: 165, z0: 60, z1: 105, kind: 'terrace', fronts: 'NS', zone: 'Victoria Grove' },
  { id: 'E1', x0: 175, x1: 310, z0: -320, z1: -205, kind: 'cathedral', fronts: 'SW', zone: "St Paul's" },
  { id: 'E2', x0: 175, x1: 310, z0: -195, z1: -100, kind: 'city', fronts: 'NW', zone: 'Borough' },
  { id: 'E3', x0: 175, x1: 310, z0: -80, z1: -5, kind: 'parade', fronts: 'S', sides: 'W', zone: 'Peckham High Street' },
  { id: 'E4', x0: 175, x1: 310, z0: 5, z1: 50, kind: 'terrace', fronts: 'NS', zone: 'Victoria Grove' },
  { id: 'E5', x0: 175, x1: 310, z0: 60, z1: 105, kind: 'terrace', fronts: 'NS', zone: 'Victoria Grove' },
  { id: 'V1', x0: -310, x1: -85, z0: -100, z1: -80, kind: 'strip', zone: 'The Arches' },
  { id: 'V2', x0: -75, x1: 50, z0: -100, z1: -80, kind: 'strip', zone: 'The Arches' },
  { id: 'V3', x0: 60, x1: 165, z0: -100, z1: -80, kind: 'strip', zone: 'The Arches' },
  { id: 'V4', x0: 175, x1: 310, z0: -100, z1: -80, kind: 'strip', zone: 'The Arches' },
  { id: 'P', x0: -310, x1: 310, z0: 115, z1: 135, kind: 'prom', zone: 'South Bank' },
];
export const NS = [{ x: -80, z0: -320, z1: 110 }, { x: 55, z0: -320, z1: 110 }, { x: 170, z0: -320, z1: 110 }, { x: 0, z0: 0, z1: 110 }];
export const EW = [{ z: 0, x0: -310, x1: 310 }, { z: 110, x0: -310, x1: 310 }, { z: -200, x0: -80, x1: 310 }, { z: 55, x0: 0, x1: 310 }];
const STREET_SIGN = { 'z0': 'sHigh', 'z110': 'sRiver', 'z-200': 'sMill', 'z55': 'sVic', 'x-80': 'sMarlowe', 'x55': 'sAsh', 'x170': 'sChapel', 'x0': 'sCannon' };

function slab(b) {
  const w = b.x1 - b.x0, d = b.z1 - b.z0;
  box(B, (b.x0 + b.x1) / 2, 0, (b.z0 + b.z1) / 2, w, 0.15, d, { m: M.pave, side: M.kerb, ao: 0.8 });
  phys.add((b.x0 + b.x1) / 2, (b.z0 + b.z1) / 2, w, d, 0, -1, 0.15, 'slab');
}

function streetFurniture(b, e, side) {
  // lamps, bins, bollards, etc along the kerb of a street-facing edge
  const len = e.len;
  const busy = b.kind === 'parade';
  for (let s = 8; s < len - 6; s += busy ? 22 : 26) {
    const [x, z] = ept(e, s, 0.7);
    streetLamp(x, z, -e.n[0], -e.n[1], b.kind === 'city' || b.kind === 'cathedral' ? 'led' : 'sodium');
  }
  for (let s = 14; s < len - 8; s += 18 + R() * 12) {
    const [x, z] = ept(e, s, 0.8); const t = R();
    if (t < 0.35) bin(x, z);
    else if (t < 0.5) cabinet(x, z, e.r);
    else if (t < 0.6 && busy) postbox(x, z);
    else if (t < 0.75) tree(x, z, 0.9 + R() * 0.4);
    else if (t < 0.85) { bollard(x, z); const [x2, z2] = ept(e, s + 1.5, 0.8); bollard(x2, z2); }
    litter(x, z, 2, 1.5);
  }
  if (busy) {
    const [x, z] = ept(e, len * 0.4, 1.2); busStop(x, z, e.r);
    const [px, pz] = ept(e, len * 0.62, 1.1); phonebox(px, pz, e.r);
  }
  // street name plate near start
  const key = side === 'N' || side === 'S' ? STREET_SIGN['z' + (side === 'N' ? b.z0 - 5 : b.z1 + 5)] : STREET_SIGN['x' + (side === 'W' ? b.x0 - 5 : b.x1 + 5)];
  if (key) { const [x, z] = ept(e, 5, 3.9); sign(x, z, e.r, key, 1.9, 0.48, 1.6); }
  // ped path along this edge handled per block
}

function blockContent(b) {
  const E = edges(b);
  const fronts = b.fronts || '';
  if (b.kind !== 'prom' && b.kind !== 'strip') pedPaths.push([[b.x0 + 2.4, b.z0 + 2.4], [b.x1 - 2.4, b.z0 + 2.4], [b.x1 - 2.4, b.z1 - 2.4], [b.x0 + 2.4, b.z1 - 2.4]]);
  // street furniture on sides adjacent to roads
  for (const side of 'NSWE') {
    const e = E[side];
    const roadAdj = (side === 'N' && b.z0 > -315 && !(b.kind === 'strip')) || (side === 'S' && b.z1 < 110 && b.kind !== 'strip') || (side === 'W' && b.x0 > -305) || (side === 'E' && b.x1 < 305);
    const viaductEdge = (side === 'N' && b.z0 === -80) || (side === 'S' && b.z1 === -100);
    if (roadAdj && !viaductEdge && b.kind !== 'prom' && b.kind !== 'strip') streetFurniture(b, e, side);
  }
  if (b.kind === 'terrace') {
    const hasNS = fronts.includes('N') || fronts.includes('S');
    for (const side of fronts) {
      const e = E[side];
      if (side === 'N' || side === 'S') {
        const g = Math.min(9, (b.z1 - b.z0) / 2 - 15.6);
        let s0 = 6, s1 = e.len - 6;
        if (b.pub && side === 'N') s0 = 22;
        terraceRow(e, s0, s1, (R() * 3) | 0, g);
      } else {
        const trim = hasNS ? 26 : 6;
        const g = Math.min(9, (b.x1 - b.x0) / 2 - 15.6);
        const s0 = fronts.includes(side === 'W' ? 'S' : 'N') ? trim : 6;
        const s1 = e.len - (fronts.includes(side === 'W' ? 'N' : 'S') ? trim : 6);
        terraceRow(e, s0, s1, (R() * 3) | 0, g);
      }
    }
    if (b.pub) pub(b);
  } else if (b.kind === 'parade') {
    const e = E[fronts[0]];
    let special = null;
    if (b.special === 'chicken') special = { 4: [...SHOPS[0], 'x'].slice(0, 5) };
    if (b.special === 'laundry') special = { 6: ['BRIGHTWASH', 'LAUNDERETTE · SERVICE WASHES', '#1a4fa0', '#ffffff', 'laundry'] };
    if (special) for (const k in special) special[k].enter = true;
    const res = paradeRow(e, 0, e.len, { special });
    // rear service yard props
    for (let s = 10; s < e.len - 10; s += 14) {
      const [x, z] = ept(e, s, 20 + R() * 3);
      if (R() < 0.5) dumpster(x, z, e.r + Math.PI, pick(R, ['#3a4a5a', '#5a5a5a'])); else litter(x, z, 4, 2);
    }
    if (b.sides) for (const side of b.sides) {
      const ee = E[side];
      const fromS = side === 'W' ? (fronts === 'S') : (fronts === 'N');
      const s0 = fromS ? 20 : 6, s1 = ee.len - (fromS ? 8 : 20);
      terraceRow(ee, s0, s1, (R() * 3) | 0, 7);
    }
    if (b.back) { terraceRow(E[b.back], 6, E[b.back].len - 6, (R() * 3) | 0, 0.1); }
    // the high road also gets a zebra crossing handled in roads()
    if (fronts === 'S') {
      // viaduct-side yard: lock-up area / parking
      for (let x = b.x0 + 18; x < b.x1 - 18; x += 9) if (R() < 0.45) parked(x, b.z0 + 9, Math.PI / 2 + (R() - 0.5) * 0.2);
    }
  } else if (b.kind === 'city') {
    const hasNS = fronts.includes('N') || fronts.includes('S');
    for (const side of fronts) {
      const e = E[side];
      if (side === 'N' || side === 'S') cityRow(e, 4.5, e.len - 4.5);
      else { const t1 = fronts.includes(side === 'W' ? 'S' : 'N') ? 30 : 4.5, t2 = fronts.includes(side === 'W' ? 'N' : 'S') ? 30 : 4.5; cityRow(e, t1, e.len - t2); }
    }
    // service yard vans
    const cx = (b.x0 + b.x1) / 2, cz = (b.z0 + b.z1) / 2;
    parked(cx - 6, cz, R() * 3); dumpster(cx + 5, cz + 3, 0.3); litter(cx, cz, 5, 4);
  } else if (b.kind === 'cathedral') cathedral(b, E);
  else if (b.kind === 'park') park(b);
  else if (b.kind === 'estate1') estate1(b);
  else if (b.kind === 'estate2') estate2(b);
  else if (b.kind === 'estate3') estate3(b);
}

function pub(b) {
  const x = b.x0 + 12, z = b.z0 + 12, w = 16, d = 16;
  sbox(x, 0, z, w, 10, d, { m: M.brick_red, r: 0, faces: { t: M.felt } });
  // ground floor green tiles & windows, facing north and west
  for (const [r, off] of [[Math.PI, [0, -d / 2 - 0.02]], [-Math.PI / 2, [-w / 2 - 0.02, 0]]]) {
    const cx = x + off[0], cz = z + off[1];
    box(B, cx, 0.15, cz, 15.5, 3.6, 0.05, { m: M.paint, r, tint: '#0e3a26', top: false });
    const P = frame(cx, cz, r);
    for (const lx of [-5, 0, 5]) { const [px, pz] = P(lx, 0.04); panel(B, M.atlas, px, 0.6, pz, 3.6, 2.6, r, CELLS.pubW); }
    const [fx, fz] = P(0, 0.05); panel(B, M.atlas, fx, 3.75, fz, 14, 0.85, r, CELLS.pubF);
    const [lx, lz] = P(0, 1.8); pools.push([lx, lz, 6, 0xffb060]); lamps.push({ x: lx, y: 3, z: lz, color: 0xffb060, intensity: 0.8, prio: 0 });
    for (const sx of [-6.8, 6.8]) { const [hx, hz] = P(sx, 0.3); box(B, hx, 3.0, hz, 0.3, 0.45, 0.3, { m: M.glow, r, tint: '#ffd090' }); halos.push(hx, 3.2, hz, 0xffc070); }
  }
  // hanging sign on bracket at corner
  box(B, x - w / 2 - 0.6, 5.2, z - d / 2 - 0.6, 0.08, 0.08, 1.3, { m: M.paint, r: Math.PI / 4, tint: '#111' });
  panel(B, M.atlas2, x - w / 2 - 0.9, 3.8, z - d / 2 - 0.9, 1.1, 1.3, Math.PI * 0.75, CELLS.pub, null, true);
  const F = fac('parade', 1);
  for (const [r, off] of [[Math.PI, [0, -d / 2 - 0.03]], [-Math.PI / 2, [-w / 2 - 0.03, 0]]]) {
    const cx = x + off[0], cz = z + off[1];
    box(B, cx, 4.2, cz, 15.5, 5.8, 0.05, { m: F.m, r, faces: { s: { m: F.m, uv: [0, 0, 15.5 / 36, 1] } }, top: false });
  }
  idleSpots.push([x - 4, z - d / 2 - 2.5, Math.PI], [x - w / 2 - 2.5, z + 3, -Math.PI / 2], [x + 2, z - d / 2 - 3, Math.PI]);
  fp(x, z, w, d, 0, '#7a3a30');
}

function park(b) {
  const x0 = b.x0 + 4.5, x1 = b.x1 - 4.5, z0 = b.z0 + 4.5, z1 = b.z1 - 4.5, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
  flat(B, M.grassTop, cx, 0.16, cz, x1 - x0, z1 - z0);
  // paths
  const path = (ax, az, bx, bz, w = 2.5) => { const len = Math.hypot(bx - ax, bz - az), r = Math.atan2(-(bz - az), bx - ax); flat(B, M.pathTop, (ax + bx) / 2, 0.17, (az + bz) / 2, len, w, r, null, '#a8a49c'); return [len, r]; };
  path(x0, z0, x1, z1); path(x1, z0, x0, z1); path(cx, z0, cx, z1, 3);
  // railings with gates
  const gap = 2.2;
  railingRun(x0, z0, cx - gap, z0); railingRun(cx + gap, z0, x1, z0); railingRun(x0, z1, cx - gap, z1); railingRun(cx + gap, z1, x1, z1);
  railingRun(x0, z0 + gap, x0, cz - gap); railingRun(x0, cz + gap, x0, z1 - gap); railingRun(x1, z0 + gap, x1, z1 - gap);
  // MUGA cage
  const mx = cx, mz = cz + 22, mw = 30, md = 18;
  flat(B, M.mugaTop, mx, 0.17, mz, mw, md);
  for (const [ax, az, bx, bz] of [[mx - mw / 2, mz - md / 2, mx + mw / 2, mz - md / 2], [mx - mw / 2, mz + md / 2, mx + mw / 2, mz + md / 2], [mx - mw / 2, mz - md / 2, mx - mw / 2, mz - 2], [mx - mw / 2, mz + 2, mx - mw / 2, mz + md / 2], [mx + mw / 2, mz - md / 2, mx + mw / 2, mz + md / 2]]) railingRun(ax, az, bx, bz, 4, M.chain);
  for (const sx of [-1, 1]) { const gx = mx + sx * (mw / 2 - 0.6); box(B, gx, 0.15, mz, 0.1, 2.2, 3.4, { m: M.paint, tint: '#e8e8e8', faces: { e: false, w: false } }); box(B, gx, 2.3, mz, 0.1, 0.1, 3.4, { m: M.paint, tint: '#e8e8e8' }); }
  for (let i = 0; i < 4; i++) streetLamp(mx - mw / 2 - 1 + (i % 2) * (mw + 2), mz - md / 2 + Math.floor(i / 2) * md, 0, 0, 'led');
  tag(mx - 5, 0.4, mz - md / 2 - 0.05, Math.PI, 3, 1.4);
  // trees, benches, lamps
  for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; const tx = cx + Math.cos(a) * (x1 - x0) * 0.42, tz = cz - 12 + Math.sin(a) * (z1 - z0) * 0.3; tree(tx, tz, 1.1 + R() * 0.5); }
  for (let i = 0; i < 4; i++) { bench(cx - 3 + (i % 2) * 6, z0 + 14 + Math.floor(i / 2) * 12, Math.PI / 2 * (i % 2 ? 1 : -1)); }
  for (const [lx, lz] of [[cx, z0 + 8], [cx, cz - 6], [cx - 15, z0 + 14], [cx + 15, z0 + 14]]) streetLamp(lx, lz, 1, 0, 'sodium');
  bin(cx + 2, z0 + 8); litter(cx, cz, 6, 10);
  sign(cx + 3, z0 + 1, 0, 'noball', 0.9, 0.6, 1.2);
  pedPaths.push([[cx, b.z0 + 2.4], [cx, cz], [x0 + 3, z0 + 3], [cx, cz], [cx, b.z1 - 2.4], [cx, cz]]);
  idleSpots.push([mx - mw / 2 - 1.5, mz + 3, -Math.PI / 2], [mx + 3, mz - md / 2 - 1.5, Math.PI]);
}

function estateLamps(b, n) {
  let placed = 0, tries = 0;
  while (placed < n && tries < n * 30) {
    tries++;
    const x = b.x0 + 8 + R() * (b.x1 - b.x0 - 16), z = b.z0 + 8 + R() * (b.z1 - b.z0 - 16);
    if (foot.some(f => Math.abs(f.x - x) < f.w / 2 + 6 + Math.abs(Math.sin(f.r)) * (f.d - f.w) / 2 && Math.abs(f.z - z) < f.d / 2 + 6 + Math.abs(Math.sin(f.r)) * (f.w - f.d) / 2)) continue;
    streetLamp(x, z, R() < 0.5 ? 1 : -1, 0, R() < 0.5 ? 'led' : 'sodium'); placed++;
    if (R() < 0.4) litter(x, z, 3, 2);
  }
}
function estate1(b) {
  tower(-250, -255, 24, 16, 21, 0, 0, 'hHollis');
  tower(-150, -205, 24, 16, 17, Math.PI / 2, 1, 'hBrecon');
  lowrise(-195, -300, 80, 4, 0, 0, 'hTaylor');
  lowrise(-295, -185, 64, 4, Math.PI / 2, 1, 'hKeats');
  lowrise(-200, -132, 72, 3, Math.PI, 2);
  garages(-100, -288, 8, -Math.PI / 2);
  playground(-245, -205);
  grassPatch(-195, -250, 44, 26, 4);
  grassPatch(-120, -150, 26, 26, 2);
  binStore(-222, -248, 0); binStore(-138, -180, Math.PI / 2);
  for (let i = 0; i < 7; i++) parked(-280 + i * 3, -226, Math.PI / 2 * (R() < 0.5 ? 1 : -1) + (R() - 0.5) * 0.1);
  for (let i = 0; i < 5; i++) parked(-170 + i * 3, -165, Math.PI / 2 + (R() - 0.5) * 0.1);
  clothesBank(-160, -262, 0); clothesBank(-158.4, -262, 0);
  // community hall
  sbox(-125, 0, -250, 16, 3.6, 10, { m: M.brick_brown, r: 0, faces: { s: { m: M.shutter, ts: 3 } }, top: M.felt }); tag(-125, 0.6, -244.97, 0, 4, 1.8); fp(-125, -250, 16, 10, 0, '#5a4a40');
  sign(-91, -160, Math.PI / 2, 'estN', 3.2, 1.6, 0.8);
  sign(-150, -103, 0, 'estN', 3.2, 1.6, 0.8);
  estateLamps(b, 22);
  idleSpots.push([-240, -245.5, Math.PI], [-243, -245, Math.PI], [-100, -280, -Math.PI / 2], [-160, -260, 0]);
  pedPaths.push([[-250, -244], [-195, -238], [-150, -190], [-120, -150], [-150, -125], [-200, -118], [-260, -150], [-250, -205]]);
  // boundary fence at the north edge
  railingRun(b.x0, b.z0 + 1, b.x1, b.z0 + 1, 2.4, M.palisade);
  railingRun(b.x0 + 1, b.z0, b.x0 + 1, b.z1, 2.4, M.palisade);
}
function estate2(b) {
  lowrise(-225, -27, 96, 4, 0, 1);
  lowrise(-130, -27, 56, 3, 0, 0);
  railingRun(-280, -15, -98, -15, 1.0, M.rail);
  flat(B, M.grassTop, -190, 0.16, -18.3, 184, 5.8);
  garages(-240, -66, 12, Math.PI);
  garages(-170, -66, 8, Math.PI);
  clothesBank(-120, -60, Math.PI); dumpster(-110, -58, Math.PI, '#2a3a6a');
  for (let i = 0; i < 4; i++) parked(-200 + i * 3.2, -48, Math.PI / 2);
  estateLamps(b, 8);
  idleSpots.push([-205, -45, 0], [-125, -50, Math.PI / 2]);
  railingRun(b.x0 + 1, b.z0, b.x0 + 1, b.z1, 2.4, M.palisade);
}
function estate3(b) {
  tower(-160, 60, 24, 16, 19, 0, 2, 'hKeats');
  lowrise(-250, 32, 80, 5, Math.PI, 0, 'hTaylor');
  lowrise(-282, 82, 36, 3, Math.PI / 2, 2);
  playground(-215, 85);
  grassPatch(-120, 30, 30, 20, 3);
  binStore(-180, 85, 0); binStore(-250, 52, Math.PI);
  for (let i = 0; i < 6; i++) parked(-130 + i * 3.1, 92, Math.PI / 2 * (R() < 0.5 ? 1 : -1));
  sign(-91, 50, Math.PI / 2, 'estM', 3.2, 1.6, 0.8);
  sign(-150, 8.5, Math.PI, 'estM', 3.2, 1.6, 0.8);
  estateLamps(b, 12);
  idleSpots.push([-160, 71, 0], [-157, 71.5, 0], [-215, 76, 0]);
  railingRun(b.x0 + 1, b.z0, b.x0 + 1, b.z1, 2.4, M.palisade);
}

function cathedral(b, E) {
  // City rows on the south and west edges, with an alley gap leading to the dome
  const e = E.S; // s runs from x1 towards x0
  const alleyS = b.x1 - 245; // s at x = 245
  brickAlleyBuilding(e, alleyS - 3 - 14, 14); brickAlleyBuilding(e, alleyS + 3, 14);
  cityRow(e, 4.5, alleyS - 3 - 14); cityRow(e, alleyS + 17, e.len - 30);
  cityRow(E.W, 30, E.W.len - 4.5);
  const cx = 245, cz = -268;
  flat(B, M.decalGround, cx, 0.165, cz + 5, 104, 76, 0, null, '#c0c0c8');
  flat(B, M.decalGround, cx, 0.165, -236, 6, 32, 0, null, '#c0c0c8');
  // nave + transept
  const st = M.stoneLit;
  sbox(cx, 0, cz, 64, 20, 20, { m: st, top: M.felt });
  sbox(cx, 0, cz, 20, 20, 46, { m: st, top: M.felt });
  gable(B, M.domeLead, st, cx, 20, cz, 64, 20, 6, 0, 0.4);
  gable(B, M.domeLead, st, cx, 20, cz, 46, 20, 6, Math.PI / 2, 0.4);
  for (const dz of [-10.05, 10.05]) for (let i = -7; i <= 7; i++) if (Math.abs(i) > 1) { box(B, cx + i * 4, 5, cz + dz, 1.6, 7, 0.05, { m: M.glow, tint: R() < 0.5 ? '#3a3020' : '#6a5030', top: false }); }
  for (const dx of [-10.05, 10.05]) for (let i = -5; i <= 5; i++) if (Math.abs(i) > 2) box(B, cx + dx, 5, cz + i * 4, 0.05, 7, 1.6, { m: M.glow, tint: '#4a3a24', top: false });
  // portico + west towers (facing west)
  const wx = cx - 32;
  sbox(wx - 4, 0, cz, 8, 18, 30, { m: st, top: M.stone });
  for (let i = 0; i < 8; i++) cyl(B, st, wx - 9, 0.15, cz - 9.5 + i * 2.7, 0.55, 0.5, 10, 8);
  box(B, wx - 9.5, 10.1, cz, 2.4, 1.5, 22, { m: st, top: st });
  gable(B, st, st, wx - 9.5, 11.6, cz, 2.4, 22, 3, Math.PI / 2, 0.2);
  for (const dz of [-12, 12]) {
    sbox(wx - 4, 18, cz + dz, 8, 14, 7, { m: st, top: st });
    cyl(B, st, wx - 4, 32, cz + dz, 3, 2.6, 5, 10); dome(B, M.domeLead, wx - 4, 37, cz + dz, 2.6, 1.4, 10, 4);
    cyl(B, M.glow, wx - 4, 40.6, cz + dz, 0.25, 0.05, 1.6, 5, { tint: '#ffd870' });
  }
  // drum, colonnade, dome, lantern
  const dy = 26;
  cyl(B, st, cx, 20, cz, 12, 12, dy - 20 + 1, 20);
  for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2; cyl(B, st, cx + Math.cos(a) * 13.4, dy, cz + Math.sin(a) * 13.4, 0.45, 0.4, 8, 6); }
  cyl(B, st, cx, dy - 0.5, cz, 14.2, 14.2, 0.6, 24);
  cyl(B, st, cx, dy + 8, cz, 14.4, 14.4, 1.6, 24);
  cyl(B, st, cx, dy + 9.6, cz, 12.2, 11.6, 3, 20);
  dome(B, M.domeLead, cx, dy + 12.6, cz, 12, 1.25, 20, 8);
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; box(B, cx + Math.cos(a) * 6, dy + 12.6 + 11.5, cz + Math.sin(a) * 6, 0.4, 0.4, 0.4, { m: M.glow, tint: '#5a5040' }); }
  const ly = dy + 12.6 + 15;
  cyl(B, st, cx, ly - 0.3, cz, 2.6, 2.4, 5, 10);
  dome(B, M.domeLead, cx, ly + 4.7, cz, 2.4, 1.2, 10, 4);
  cyl(B, M.glow, cx, ly + 7.5, cz, 0.6, 0.6, 1.2, 8, { tint: '#d8b050' });
  box(B, cx, ly + 8.7, cz, 0.25, 3.0, 0.25, { m: M.glow, tint: '#d8b050' });
  box(B, cx, ly + 10.3, cz, 1.4, 0.25, 0.25, { m: M.glow, tint: '#d8b050' });
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; halos.push(cx + Math.cos(a) * 30, 1.2, cz + Math.sin(a) * 22, 0xfff0d0); }
  fp(cx, cz, 64, 20, 0, '#b0a890'); fp(cx, cz, 20, 46, 0, '#b0a890'); fp(wx - 4, cz, 8, 30, 0, '#b0a890');
  // courtyard props
  for (let i = 0; i < 6; i++) { streetLamp(cx - 40 + i * 16, cz + 32, 0, 1, 'victorian'); }
  streetLamp(242, -222, 1, 0, 'victorian'); streetLamp(248, -232, -1, 0, 'victorian');
  for (const tx of [-36, -20, 20, 36]) tree(cx + tx, cz + 25, 1.2);
  for (const bx of [-32, -16, 16, 32]) bench(cx + bx, cz + 30, Math.PI);
  lamps.push({ x: cx, y: 6, z: cz + 16, color: 0xfff0d0, intensity: 2.2, prio: 1 });
  lamps.push({ x: cx - 40, y: 6, z: cz, color: 0xfff0d0, intensity: 2.2, prio: 1 });
  idleSpots.push([cx - 10, cz + 30, Math.PI], [cx + 12, cz + 31, Math.PI]);
  pedPaths.push([[245, -207], [245, -238], [cx - 40, cz + 30], [cx + 40, cz + 30], [245, -238]]);
}
function brickAlleyBuilding(e, s, w) {
  // old London-stock warehouse walls, mostly dark sash windows, lit by wall lanterns (the footage's dome alley)
  const F = fac('warehouse', 2), d = 22, floors = 4, h = floors * F.floorH;
  const [cx, cz] = ept(e, s + w / 2, 4.5 + d / 2), r = e.r;
  const brick = M.brick_stock;
  sbox(cx, 0, cz, w, h, d, { m: brick, r, faces: { s: { m: F.m, uv: fuv(F, w, floors) }, e: { m: F.m, uv: fuv(F, d, floors, 0.3) }, w: { m: F.m, uv: fuv(F, d, floors, 0.6) }, t: M.felt } });
  box(B, cx, h, cz, w + 0.2, 0.7, d + 0.2, { m: brick, r, top: M.felt });
  const P = frame(cx, cz, r);
  for (const lz of [-6, 4]) { for (const side of [-1, 1]) { const [lx, lzz] = P(side * (w / 2 + 0.25), lz), [ox, oz] = P(side * (w / 2 + 1.6), lz); box(B, lx, 3.6, lzz, 0.3, 0.5, 0.3, { m: M.glow, r, tint: '#ffd890' }); halos.push(lx, 3.85, lzz, 0xffd890); lamps.push({ x: ox, y: 3.2, z: oz, color: 0xffd8a8, intensity: 0.75, prio: 1 }); pools.push([ox, oz, 3.5, 0xffc880]); } }
  for (const side of [-1, 1]) { const [px, pz] = P(side * (w / 2 + 0.06), -2); box(B, px, 0.15, pz, 0.1, h - 0.2, 0.15, { m: M.paint, r, tint: '#1a1a1a' }); }
  fp(cx, cz, w, d, r, '#5a4038');
}

// ---------------------------------------------------------------- roads
function roads() {
  box(B, 0, -0.3, -95, 660, 0.3, 470, { m: M.tarmac, side: false, ao: 1 });
  const crossings = [];
  for (const a of NS) for (const b of EW) if (a.x >= b.x0 && a.x <= b.x1 && b.z >= a.z0 && b.z <= a.z1) crossings.push([a.x, b.z]);
  const nearX = (x, z) => crossings.some(c => Math.abs(c[0] - x) < 9 && Math.abs(c[1] - z) < 9);
  const W = M.mark;
  for (const a of NS) for (let z = a.z0 + 2; z < a.z1 - 3; z += 9) if (!nearX(a.x, z) && !nearX(a.x, z + 3)) flat(B, W, a.x, 0.012, z + 1.5, 0.15, 3, 0, [0, 0, 1, 1], '#e8e8e0');
  for (const b of EW) for (let x = b.x0 + 2; x < b.x1 - 3; x += 9) if (!nearX(x, b.z) && !nearX(x + 3, b.z)) flat(B, W, x + 1.5, 0.012, b.z, 3, 0.15, 0, [0, 0, 1, 1], '#e8e8e0');
  // double yellows along the high road and a few others
  for (const zz of [-4.6, -4.35, 4.35, 4.6]) for (let x = -305; x < 305; x += 4) if (!nearX(x, 0) && !nearX(x + 4, 0)) flat(B, W, x + 2, 0.013, zz, 4, 0.1, 0, [0, 0, 1, 1], '#d8b020');
  for (const a of NS.slice(0, 3)) for (const xx of [-4.6, -4.35, 4.35, 4.6]) for (let z = -95; z < -80; z += 4) flat(B, W, a.x + xx, 0.013, z + 2, 0.1, 4, 0, [0, 0, 1, 1], '#d8b020');
  // stop lines at junctions
  for (const [cx, cz] of crossings) {
    flat(B, W, cx - 2.5, 0.013, cz - 6, 4.6, 0.3, 0, [0, 0, 1, 1], '#e8e8e0'); flat(B, W, cx + 2.5, 0.013, cz + 6, 4.6, 0.3, 0, [0, 0, 1, 1], '#e8e8e0');
    flat(B, W, cx - 6, 0.013, cz + 2.5, 0.3, 4.6, 0, [0, 0, 1, 1], '#e8e8e0'); flat(B, W, cx + 6, 0.013, cz - 2.5, 0.3, 4.6, 0, [0, 0, 1, 1], '#e8e8e0');
  }
  // zebra crossings on the high road with belisha beacons
  for (const zx of [-20, 110, 230, -200]) {
    for (let i = 0; i < 8; i++) flat(B, W, zx, 0.014, -4.4 + 0.6 + i * 1.12, 3, 0.55, 0, [0, 0, 1, 1], '#f0f0ea');
    for (const zz of [-5.6, 5.6]) for (const dx of [-1.8, 1.8]) {
      const x = zx + dx;
      for (let k = 0; k < 6; k++) cyl(B, M.paint, x, 0.15 + k * 0.42, zz, 0.07, 0.07, 0.42, 6, { tint: k % 2 ? '#f0f0f0' : '#111111', ao: false });
      box(B, x, 2.7, zz, 0.34, 0.34, 0.34, { m: M.beacon });
      phys.add(x, zz, 0.2, 0.2, 0, 0, 3);
      halos.push(x, 2.87, zz, 0xff9a20);
    }
  }
  // traffic lights at a few junctions
  for (const [cx, cz] of crossings) {
    if (cz !== 0 && cz !== -200) continue;
    for (const [dx, dz, r, c] of [[-5.6, -5.6, Math.PI, '#20ff60'], [5.6, 5.6, 0, '#20ff60'], [-5.6, 5.6, -Math.PI / 2, '#ff2020'], [5.6, -5.6, Math.PI / 2, '#ff2020']]) {
      const x = cx + dx, z = cz + dz;
      cyl(B, M.paint, x, 0.15, z, 0.07, 0.07, 3.2, 6, { tint: '#1a1a1a' }); phys.add(x, z, 0.2, 0.2, 0, 0, 3.3);
      box(B, x, 2.4, z, 0.35, 1.0, 0.3, { m: M.paint, r, tint: '#111' });
      const F = frame(x, z, r); const [lx, lz] = F(0, 0.16);
      const yy = c === '#20ff60' ? 2.55 : 3.15;
      box(B, lx, yy, lz, 0.2, 0.2, 0.04, { m: M.glow, r, tint: c });
      halos.push(lx, yy + 0.1, lz, c === '#20ff60' ? 0x20ff60 : 0xff2020);
    }
  }
  // speed humps on terrace streets
  for (const z of [-260, -150, 80]) for (const x of [-80, 55]) box(B, x, 0, z, 9.6, 0.08, 1.4, { m: M.tarmac, ao: 1 });
  // road-end barriers
  for (const a of NS) if (a.z0 <= -320) { for (let i = -4; i <= 4; i += 2) { box(B, a.x + i, 0, -318, 1.9, 1.0, 0.4, { m: M.paint, tint: i % 4 ? '#e8e8e8' : '#c02020' }); } phys.add(a.x, -318, 10, 0.5, 0, 0, 1.1); }
  for (const b of EW) if (b.x1 >= 310) { box(B, 309, 0, b.z, 0.4, 1.0, 9, { m: M.paint, tint: '#e8e8e8' }); phys.add(309, b.z, 0.5, 10, 0, 0, 1.1); }
  for (const b of EW) if (b.x0 <= -310) { box(B, -309, 0, b.z, 0.4, 1.0, 9, { m: M.paint, tint: '#e8e8e8' }); phys.add(-309, b.z, 0.5, 10, 0, 0, 1.1); }
}

// ---------------------------------------------------------------- viaduct + arches
function viaduct() {
  const zN = -94.5, zS = -85.5, deck = 8.5;
  const spans = NS.filter(a => a.z0 < -90 && a.z1 > -90).map(a => a.x).sort((a, b) => a - b);
  const segs = []; let xa = -330;
  for (const sx of spans) { segs.push([xa, sx - 10]); xa = sx + 10; }
  segs.push([xa, 330]);
  const brick = M.brick_dark;
  const tsB = brick.userData.ts;
  const q = (m, a, b, c, d) => B.quad(m, a, b, c, d, [[a[0] / tsB + a[2] / tsB, a[1] / tsB], [b[0] / tsB + b[2] / tsB, b[1] / tsB], [c[0] / tsB + c[2] / tsB, c[1] / tsB], [d[0] / tsB + d[2] / tsB, d[1] / tsB]]);
  let archN = 0;
  for (const [x0, x1] of segs) {
    const n = Math.max(1, Math.round((x1 - x0) / 10)), sp = (x1 - x0) / n;
    phys.add((x0 + x1) / 2, -90, x1 - x0, 6, 0, 0, deck + 1);
    for (const face of [1, -1]) {
      const zf = face > 0 ? zS : zN, zb = zf - face * 1.6;
      const P = (x, y, z = zf) => [x, y, z];
      // order helper: face>0 => left is -x
      const Q = (m, xa, ya, xb, yb, xc, yc, xd, yd, z = zf) => face > 0 ? q(m, P(xa, ya, z), P(xb, yb, z), P(xc, yc, z), P(xd, yd, z)) : q(m, P(xb, yb, z), P(xa, ya, z), P(xd, yd, z), P(xc, yc, z));
      Q(brick, x0, 6.9, x1, 6.9, x1, deck, x0, deck);
      for (let i = 0; i <= n; i++) {
        const px = x0 + i * sp, pw = (i === 0 || i === n) ? 1.5 : 1;
        const pa = Math.max(x0, px - pw), pb = Math.min(x1, px + pw);
        Q(brick, pa, 0, pb, 0, pb, 6.9, pa, 6.9);
        if (i < n) phys.add(px, -90, pw * 2, 9, 0, 0, 7);
      }
      for (let i = 0; i < n; i++) {
        const ca = x0 + i * sp + (i === 0 ? 1.5 : 1), cb = x0 + (i + 1) * sp - (i === n - 1 ? 1.5 : 1);
        const c = (ca + cb) / 2, half = (cb - ca) / 2, spring = 6.6 - half;
        const N = 8;
        for (let k = 0; k < N; k++) {
          const t0 = Math.PI - k / N * Math.PI, t1 = Math.PI - (k + 1) / N * Math.PI;
          const xa2 = c + Math.cos(t0) * half, ya2 = spring + Math.sin(t0) * half, xb2 = c + Math.cos(t1) * half, yb2 = spring + Math.sin(t1) * half;
          Q(brick, xa2, ya2, xb2, yb2, xb2, 6.9, xa2, 6.9);
          // soffit
          const A2 = [xa2, ya2, zf], B2 = [xb2, yb2, zf], C2 = [xb2, yb2, zb], D2 = [xa2, ya2, zb];
          if (face > 0) q(brick, D2, C2, B2, A2); else q(brick, A2, B2, C2, D2);
        }
        // reveals
        if (face < 0) { q(brick, [ca, 0, zb], [ca, 0, zf], [ca, spring, zf], [ca, spring, zb]); q(brick, [cb, 0, zf], [cb, 0, zb], [cb, spring, zb], [cb, spring, zf]); }
        else { q(brick, [ca, 0, zf], [ca, 0, zb], [ca, spring, zb], [ca, spring, zf]); q(brick, [cb, 0, zb], [cb, 0, zf], [cb, spring, zf], [cb, spring, zb]); }
        // back wall: shutters / businesses / bricked up
        const crown = spring + half, kind = R();
        const bw = cb - ca;
        const BW = (m, y0, y1, uv, tint) => { const a = [ca, y0, zb], b = [cb, y0, zb], cc = [cb, y1, zb], d = [ca, y1, zb]; const U = uv || [0, y0 / 3, bw / 3, y1 / 3]; if (face > 0) B.quad(m, a, b, cc, d, U, tint ? col(tint) : undefined); else B.quad(m, b, a, d, cc, U, tint ? col(tint) : undefined); };
        if (kind < 0.55) {
          BW(M.shutter, 0, 3.6); BW(brick, 3.6, crown, [0, 3.6 / tsB, bw / tsB, crown / tsB]);
          const sx = c, sz = zb + face * 0.03; tag(sx, 0.4, sz, face > 0 ? 0 : Math.PI, Math.min(5, bw - 1.5), 2);
          if (R() < 0.6) { panel(B, M.atlas, c, 3.75, zb + face * 0.03, Math.min(6, bw - 1), 1.1, face > 0 ? 0 : Math.PI, CELLS['arch' + (archN++ % 6)]); }
          if (R() < 0.5) poster(ca + 0.8, 1.0, zf + face * 0.02, face > 0 ? 0 : Math.PI, 2 + ((R() * 3) | 0));
        } else if (kind < 0.8) {
          BW(brick, 0, crown, [0, 0, bw / tsB, crown / tsB]);
          panel(B, M.atlas, c - 1.5, 0.15, zb + face * 0.03, 1.1, 2.2, face > 0 ? 0 : Math.PI, CELLS.door);
          box(B, c + 1.5, 1.2, zb + face * 0.03, 2.4, 1.6, 0.04, { m: M.glow, tint: R() < 0.5 ? '#ffd890' : '#3a3a3a' });
          tag(c + 1.2, 2.9, zb + face * 0.04, face > 0 ? 0 : Math.PI, 3, 1.4);
        } else {
          BW(brick, 0, crown, [0, 0, bw / tsB, crown / tsB], '#4a4040');
          railingRun(ca + 0.1, zf - face * 0.3, cb - 0.1, zf - face * 0.3, 2.6, M.palisade, false);
          litter(c, zf - face * 0.8, 5, 1.5);
        }
        const [lx, lz] = [c, zf + face * 0.25];
        box(B, lx, 5.3, lz, 0.35, 0.35, 0.3, { m: M.glow, tint: '#ffb060' }); addLamp(lx, 5.1, lz + face * 0.3, 0xffa850, 0.7, 4.5);
        if (R() < 0.35) { const vx = c + (R() - 0.5) * 3, vz = zf + face * 3.2; parked(vx, vz, Math.PI / 2 * (R() < 0.5 ? 1 : -1)); }
        else if (R() < 0.3) { for (let t = 0; t < 4; t++) cyl(B, M.paint, c + 2 + t * 0.05, 0.15 + t * 0.22, zf + face * 1.2, 0.33, 0.33, 0.21, 8, { tint: '#151515' }); }
        if (R() < 0.6) tag(ca - 1.5 + (face > 0 ? 0 : 0), 0.3, zf + face * 0.02, face > 0 ? 0 : Math.PI, 2.2, 1.2);
      }
    }
    // cornice + parapet + deck
    box(B, (x0 + x1) / 2, 6.9, -90, x1 - x0, 0.3, 9.6, { m: M.stone, top: false, ao: 1, tint: '#8a8070' });
    box(B, (x0 + x1) / 2, deck, -90, x1 - x0, 0.01, 9, { m: M.gravel, side: false, ao: 1 });
    for (const z of [zN + 0.2, zS - 0.2]) box(B, (x0 + x1) / 2, deck, z, x1 - x0, 1.0, 0.4, { m: brick, top: M.concrete, ao: 1 });
    fp((x0 + x1) / 2, -90, x1 - x0, 9, 0, '#3a2a28');
  }
  // steel bridges over the roads
  for (const sx of spans) {
    box(B, sx, 5.6, -90, 20, 2.9, 9.4, { m: M.metal, tint: '#3a4a40', bottom: M.metal, top: M.gravel, ao: 1 });
    for (const z of [zN + 0.2, zS - 0.2]) box(B, sx, deck, z, 20, 1.1, 0.3, { m: M.metal, tint: '#3a4a40' });
    for (let i = -9; i <= 9; i += 1.5) for (const z of [zN - 0.04, zS + 0.04]) box(B, sx + i, 5.6, z, 0.15, 2.9, 0.08, { m: M.metal, tint: '#2a3a30' });
    phys.add(sx, -90, 20, 9.4, 0, 5.6, 9.6);
    tag(sx - 3, 6.2, zS + 0.1, 0, 4, 1.4);
    panel(B, M.atlas, sx + 4, 6.4, zS + 0.1, 3, 0.8, 0, CELLS.cctv);
    addLamp(sx - 4, 5.2, -90, 0xffa850, 0.8, 5); addLamp(sx + 4, 5.2, -90, 0xffa850, 0.8, 5);
    box(B, sx - 4, 5.45, -90, 0.5, 0.15, 0.5, { m: M.glow, tint: '#ffc070' }); box(B, sx + 4, 5.45, -90, 0.5, 0.15, 0.5, { m: M.glow, tint: '#ffc070' });
  }
  // rails
  for (const z of [-91.8, -90.4, -89.6, -88.2]) box(B, 0, deck, z, 660, 0.15, 0.08, { m: M.metal, tint: '#a0a4a8', ao: 1 });
  for (let x = -330; x < 330; x += 1.2) { for (const zc of [-91, -89]) box(B, x, deck, zc, 0.25, 0.08, 2.4, { m: M.wood, tint: '#5a4a3a', side: M.wood, top: M.wood }); }
  // pedestrian path under the arches
  pedPaths.push([[-300, -82.3], [300, -82.3]]);
  pedPaths.push([[300, -97.7], [-300, -97.7]]);
}

// ---------------------------------------------------------------- river & far bank
function river(scene) {
  const wall = M.stone;
  box(B, 0, -3.5, 135.2, 660, 3.65, 0.4, { m: wall, top: M.concrete, ao: 0.5 });
  railingRun(-310, 134.6, 310, 134.6, 1.15, M.rail);
  box(B, 0, 1.25, 134.6, 620, 0.08, 0.12, { m: M.paint, tint: '#151515' });
  for (let x = -300; x <= 300; x += 20) streetLamp(x, 133.8, 0, -1, 'victorian');
  for (let x = -290; x <= 290; x += 30) bench(x + 10, 132.6, 0);
  for (let x = -305; x <= 305; x += 20) tree(x, 117.5, 1.2);
  for (let x = -280; x < 300; x += 55) bin(x + 5, 133);
  pedPaths.push([[-300, 129], [300, 129]]);
  pedPaths.push([[300, 125], [-300, 125]]);
  idleSpots.push([-40, 133.6, 0], [-38.8, 133.7, 0], [80, 133.6, 0], [150, 133.6, 0], [151.2, 133.7, 0]);
  // water
  const wtex = T.water; wtex.repeat.set(1, 1);
  M.water = new THREE.MeshLambertMaterial({ map: wtex, color: 0x8090a8, emissive: 0x050a14 });
  ps2(M.water);
  const wg = new THREE.PlaneGeometry(3000, 900, 150, 45); wg.rotateX(-Math.PI / 2);
  const uv = wg.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 300, uv.getY(i) * 90);
  const wm = new THREE.Mesh(wg, M.water); wm.position.set(0, -1.4, 135 + 450); scene.add(wm);
  // moored boat
  const bx = 60, bz = 150;
  box(B, bx, -1.6, bz, 26, 1.8, 6, { m: M.paint, tint: '#e8e8e8', top: M.wood, ao: 0.8 });
  box(B, bx - 2, 0.2, bz, 16, 2.2, 5, { m: M.paint, tint: '#2a3a5a', faces: { s: { m: M.glow, tint: '#ffe6b0' }, n: { m: M.glow, tint: '#ffe6b0' } }, ao: 1 });
  box(B, bx - 2, 2.4, bz, 16.4, 0.2, 5.4, { m: M.paint, tint: '#e8e8e8' });
  reflAnchors.push([bx - 6, bz + 3.5, 0xffe0a0, 3, 18], [bx + 2, bz + 3.5, 0xffe0a0, 3, 18]);
  addLamp(bx, 3, bz - 3, 0xffe0a0, 0.6, 0);
  // jetty
  box(B, bx, -0.2, 140.5, 4, 0.35, 10, { m: M.wood, ao: 1 }); phys.add(bx, 140.5, 4, 10, 0, -1, 0.15);
  for (const x of [-310, 310]) {}
  for (let x = -300; x <= 300; x += 20) reflAnchors.push([x, 138, 0xffc870, 1.5, 22]);
}

function farBank(scene) {
  const FB = new Builder(false);
  const fm = M.farGround = new THREE.MeshLambertMaterial({ color: 0x20232a, fog: false }); fm.userData.ts = 4; ps2(fm);
  M.farGround.map = T.concreteDark; M.farGround.vertexColors = true;
  box(FB, 0, -2, 700, 3000, 3.5, 480, { m: fm, ao: 1 });
  const facs = [fac('dock', 0, true), fac('dock', 1, true), fac('dock', 2, true)];
  const tw = (x, z, w, d, h, fi, top) => {
    const F = facs[fi % 3];
    const floors = h / F.floorH;
    const uv = len => [R(), 0, R() + len / (F.bayW * F.bays), floors / F.floors];
    box(FB, x, 1.5, z, w, h, d, { m: F.m, faces: { s: { m: F.m, uv: uv(w) }, n: { m: F.m, uv: uv(w) }, e: { m: F.m, uv: uv(d) }, w: { m: F.m, uv: uv(d) }, t: fm }, ao: 1 });
    if (top === 'pyr') {
      const y = h + 1.5, hw = w / 2, hd = d / 2, apex = [x, y + w * 0.45, z];
      FB.tri(fm, [x - hw, y, z + hd], [x + hw, y, z + hd], apex, [[0, 0], [1, 0], [0.5, 1]], col('#8a909a'));
      FB.tri(fm, [x + hw, y, z + hd], [x + hw, y, z - hd], apex, [[0, 0], [1, 0], [0.5, 1]], col('#6a707a'));
      FB.tri(fm, [x + hw, y, z - hd], [x - hw, y, z - hd], apex, [[0, 0], [1, 0], [0.5, 1]], col('#8a909a'));
      FB.tri(fm, [x - hw, y, z - hd], [x - hw, y, z + hd], apex, [[0, 0], [1, 0], [0.5, 1]], col('#6a707a'));
      blinkers.push([x, y + w * 0.45 + 1, z]);
    } else if (h > 90) blinkers.push([x, h + 2.5, z]);
    reflAnchors.push([x, 462, 0xffe6c0, w * 0.4, 2000]);
  };
  // the cluster
  // the cluster sits well back from the water behind a low waterfront, as in the footage
  const Z = 260;
  tw(120, 540 + Z, 50, 50, 235, 2, 'pyr');
  tw(55, 560 + Z, 42, 42, 195, 0); tw(190, 555 + Z, 42, 42, 195, 1);
  tw(10, 600 + Z, 36, 30, 150, 2); tw(250, 600 + Z, 34, 34, 160, 0); tw(150, 620 + Z, 40, 30, 140, 1);
  tw(-40, 560 + Z, 30, 30, 110, 1); tw(300, 560 + Z, 30, 30, 120, 2); tw(90, 640 + Z, 30, 26, 120, 0);
  for (let i = 0; i < 26; i++) { const x = -350 + R() * 900, z = 500 + R() * 360, h = 30 + R() * 70; if ((Math.abs(x - 120) < 70 && z > 740) || (x > -330 && x < -20 && z > 620) || x < -330) continue; tw(x, z, 18 + R() * 20, 18 + R() * 20, h, i); }
  for (let x = -800; x < 900; x += 30 + R() * 20) { if ((x > -610 && x < -350) || Math.abs(x - 480) < 22) continue; tw(x, 470, 26, 14, 18 + R() * 16, (x | 0) & 3); }
  // distant ring of estates / city everywhere else
  for (let i = 0; i < 90; i++) {
    const a = Math.PI * (0.05 + R() * 0.9) + Math.PI; // north half
    const dist = 650 + R() * 500;
    const x = Math.cos(a) * dist * 1.2, z = -95 + Math.sin(a) * dist;
    const h = 20 + R() * (R() < 0.2 ? 110 : 45);
    const w = 16 + R() * 26;
    const F = facs[i % 3]; const floors = h / F.floorH;
    box(FB, x, 0, z, w, h, w * (0.5 + R() * 0.6), { m: F.m, r: R() * 3, faces: { s: { m: F.m, uv: [R(), 0, R() + 0.6, floors / F.floors] }, n: { m: F.m, uv: [R(), 0, R() + 0.6, floors / F.floors] }, e: { m: F.m, uv: [R(), 0, R() + 0.6, floors / F.floors] }, w: { m: F.m, uv: [R(), 0, R() + 0.6, floors / F.floors] }, t: fm }, ao: 1 });
    if (h > 90) blinkers.push([x, h + 1, z]);
  }
  for (const side of [-1, 1]) for (let i = 0; i < 18; i++) {
    const x = side * (380 + R() * 400), z = -300 + R() * 420, h = 15 + R() * 50, w = 16 + R() * 22;
    const F = facs[i % 3]; const floors = h / F.floorH;
    box(FB, x, 0, z, w, h, w, { m: F.m, faces: { s: { m: F.m, uv: [R(), 0, R() + 0.5, floors / F.floors] }, n: { m: F.m, uv: [R(), 0, R() + 0.5, floors / F.floors] }, e: { m: F.m, uv: [R(), 0, R() + 0.5, floors / F.floors] }, w: { m: F.m, uv: [R(), 0, R() + 0.5, floors / F.floors] }, t: fm }, ao: 1 });
  }
  // London's landmarks along the river (Westminster, the City, Tower Bridge, the Eye, the Shard)
  buildLandmarks(scene, { nightMats, halos, blinkers, reflAnchors, M, tower: tw,
    building: (x, z, w, d, h, v) => {
      const F = fac(h > 40 ? 'office' : 'lowrise', v, true), fl = Math.max(1, Math.round(h / F.floorH)), H = fl * F.floorH;
      const fc = len => ({ m: F.m, uv: fuv(F, len, fl, Math.floor(R() * 8) / 8) });
      box(FB, x, 1.5, z, w, H, d, { m: F.m, faces: { s: fc(w), n: fc(w), e: fc(d), w: fc(d), t: fm }, ao: 1 });
    } });
  FB.build(scene);
}

// filler at the map edges so you never see the void
function edgeFiller() {
  const F = fac('lowrise', 0), Ft = fac('tower', 1);
  for (let x = -300; x < 310; x += 40) { const h = 4 * F.floorH; box(B, x + 18, 0, -333, 36, h, 14, { m: M.brick_brown, faces: { s: { m: F.m, uv: fuv(F, 36, 4) } }, top: M.felt }); }
  for (let z = -320; z < 110; z += 40) { const h = 4 * F.floorH; box(B, -333, 0, z + 18, 14, h, 36, { m: M.brick_brown, faces: { e: { m: F.m, uv: fuv(F, 36, 4) } }, top: M.felt }); box(B, 333, 0, z + 18, 14, h, 36, { m: M.brick_brown, faces: { w: { m: F.m, uv: fuv(F, 36, 4) } }, top: M.felt }); }
  for (const [x, z] of [[-360, -380], [-200, -390], [0, -400], [200, -385], [380, -300], [-390, -150], [400, -60]]) { const fl = 14 + ((R() * 8) | 0); box(B, x, 0, z, 22, fl * Ft.floorH, 16, { m: Ft.m, faces: { s: { m: Ft.m, uv: fuv(Ft, 22, fl) }, n: { m: Ft.m, uv: fuv(Ft, 22, fl) }, e: { m: Ft.m, uv: fuv(Ft, 16, fl) }, w: { m: Ft.m, uv: fuv(Ft, 16, fl) }, t: M.felt } }); blinkers.push([x, fl * Ft.floorH + 1, z]); }
  // invisible boundary walls
  phys.add(0, -322, 700, 2, 0, -5, 50); phys.add(-312, -100, 2, 500, 0, -5, 50); phys.add(312, -100, 2, 500, 0, -5, 50);
}

// ---------------------------------------------------------------- build
// Shared setup / finish so other city builders (e.g. the OpenStreetMap one) reuse materials, props and lighting.
export function worldBegin(textures, seed = 20061) {
  T = textures; R = rng(seed);
  B = new Builder(true); phys = new Phys();
  for (const a of [lamps, halos, pools, wires, foot, reflAnchors, blinkers, cones, pedPaths, idleSpots]) a.length = 0;
  makeMaterials(); makeCells();
}
export function buildWorld(scene, textures) {
  worldBegin(textures);
  roads();
  for (const b of BL) slab(b);
  for (const b of BL) blockContent(b);
  viaduct(); river(scene); edgeFiller();
  farBank(scene);
  const W = worldFinish(scene);
  const zones = BL.map(b => ({ x0: b.x0 - 5, x1: b.x1 + 5, z0: b.z0 - 5, z1: b.z1 + 5, name: b.zone })).sort((a, b) => (a.name === 'Peckham High Street' ? -1 : 0) - (b.name === 'Peckham High Street' ? -1 : 0));
  zones.unshift({ x0: -320, x1: 320, z0: -5, z1: 5, name: 'Peckham High Street' });
  zones.push({ x0: -2000, x1: 2000, z0: 135, z1: 2000, name: 'The Thames' });
  return { ...W, zones, blocks: BL };
}
export function worldFinish(scene, opts = {}) {
  const chunks = B.build(scene);
  A.tex.needsUpdate = true; A.etex.needsUpdate = true;

  // light pools (additive decals)
  const PB = new Builder(false);
  for (const [x, z, r, c] of pools) flat(PB, M.pool, x, 0.17, z, r * 2, r * 2, 0, [0, 0, 1, 1], new THREE.Color(c).multiplyScalar(0.32).getHex());
  const poolMeshes = PB.build(scene);
  // visible light cones under lamp heads (additive, brighter where the cone is thicker)
  const coneMat = new THREE.ShaderMaterial({
    uniforms: { uAmt: { value: 1 } },
    vertexShader: `attribute float aT; attribute vec3 color; varying float vT; varying vec3 vCol; varying float vFace; varying float vDist;
      void main(){ vT = aT; vCol = color; vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vec3 n = normalize(normalMatrix * normal); vFace = abs(dot(n, normalize(-mv.xyz))); vDist = -mv.z; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform float uAmt; varying float vT; varying vec3 vCol; varying float vFace; varying float vDist;
      void main(){ float a = pow(clamp(vT, 0.0, 1.0), 1.6) * vFace * vFace * 0.16 * uAmt;
        a *= smoothstep(1.5, 5.0, vDist) * (1.0 - smoothstep(90.0, 160.0, vDist));
        gl_FragColor = vec4(vCol * a, 1.0); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  });
  const cgeos = [];
  for (const [x, y, z, rTop, rBot, h, c, k] of cones) {
    const g = new THREE.CylinderGeometry(rTop, rBot, h, 14, 1, true); g.translate(x, y - h / 2, z);
    const pos = g.attributes.position, n = pos.count, aT = new Float32Array(n), col = new Float32Array(n * 3), cc = new THREE.Color(c).multiplyScalar(k);
    for (let i = 0; i < n; i++) { aT[i] = (pos.getY(i) - (y - h)) / h; col[i * 3] = cc.r; col[i * 3 + 1] = cc.g; col[i * 3 + 2] = cc.b; }
    g.setAttribute('aT', new THREE.BufferAttribute(aT, 1)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.deleteAttribute('uv');
    cgeos.push(g);
  }
  const coneMesh = new THREE.Mesh(mergeGeos(cgeos), coneMat); coneMesh.renderOrder = 5; coneMesh.frustumCulled = false; scene.add(coneMesh);
  // halos: one Points cloud
  const hg = new THREE.BufferGeometry();
  const hp = [], hc = [];
  for (let i = 0; i < halos.length; i += 4) { hp.push(halos[i], halos[i + 1], halos[i + 2]); const c = new THREE.Color(halos[i + 3]); hc.push(c.r, c.g, c.b); }
  hg.setAttribute('position', new THREE.Float32BufferAttribute(hp, 3)); hg.setAttribute('color', new THREE.Float32BufferAttribute(hc, 3));
  const haloMat = new THREE.PointsMaterial({ size: 2.6, map: T.radial, vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true, opacity: 0.75 });
  const haloPts = new THREE.Points(hg, haloMat); haloPts.renderOrder = 3; scene.add(haloPts);
  // blinking aircraft lights
  const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute(blinkers.flat(), 3));
  const blinkMat = new THREE.PointsMaterial({ size: 4, map: T.radial, color: 0xff2020, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false });
  const blinkPts = new THREE.Points(bg, blinkMat); scene.add(blinkPts);
  // wires
  const wg = new THREE.BufferGeometry(); wg.setAttribute('position', new THREE.Float32BufferAttribute(wires, 3));
  scene.add(new THREE.LineSegments(wg, new THREE.LineBasicMaterial({ color: 0x0c0c10 })));
  // water reflections (camera-facing streaks)
  const refl = reflections(scene, opts.reflY ?? -1.15);
  return { phys, lamps, pedPaths, idleSpots, foot, haloMat, blinkMat, poolMeshes, refl, beacon: M.beacon, coneMat, chunks };
}

function reflections(scene, reflY = -1.15) {
  const n = reflAnchors.length;
  const pos = new Float32Array(n * 4 * 3), corner = new Float32Array(n * 4 * 2), colr = new Float32Array(n * 4 * 3), size = new Float32Array(n * 4 * 2);
  const idx = [];
  reflAnchors.forEach(([x, z, c, w, len], i) => {
    const cc = new THREE.Color(c);
    for (let k = 0; k < 4; k++) {
      pos.set([x, reflY, z], (i * 4 + k) * 3);
      corner.set([k % 2 ? 1 : -1, k < 2 ? 0 : 1], (i * 4 + k) * 2);
      colr.set([cc.r, cc.g, cc.b], (i * 4 + k) * 3);
      size.set([w, len], (i * 4 + k) * 2);
    }
    idx.push(i * 4, i * 4 + 1, i * 4 + 3, i * 4, i * 4 + 3, i * 4 + 2);
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('corner', new THREE.BufferAttribute(corner, 2));
  g.setAttribute('rcol', new THREE.BufferAttribute(colr, 3)); g.setAttribute('rsize', new THREE.BufferAttribute(size, 2)); g.setIndex(idx);
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -16, // sits just above the water: keep it in front at 300 m+
    uniforms: { uCam: { value: new THREE.Vector3() }, uTime: { value: 0 }, uAmt: { value: 1 } },
    vertexShader: `attribute vec2 corner; attribute vec3 rcol; attribute vec2 rsize; uniform vec3 uCam; varying vec2 vC; varying vec3 vCol;
      void main(){ vec2 a = position.xz; vec2 dir = normalize(uCam.xz - a); vec2 side = vec2(-dir.y, dir.x);
        float D = length(uCam.xz - a), L = min(rsize.y, D * 0.97); float taper = (D - corner.y * L) / D; // constant screen width
        vec2 p = a + side * corner.x * rsize.x * 0.5 * taper + dir * corner.y * L;
        vC = corner; vCol = rcol; gl_Position = projectionMatrix * viewMatrix * vec4(p.x, position.y, p.y, 1.0); }`,
    fragmentShader: `uniform float uTime; uniform float uAmt; varying vec2 vC; varying vec3 vCol;
      float h(float n){ return fract(sin(n)*43758.5453); }
      void main(){ float along = vC.y; float rip = mix(0.2, 1.0, step(0.42, h(floor(along*55.0 + uTime*2.5) + floor(vC.x*4.0 + sin(along*30.0 + uTime)*0.6)*7.0)));
        float fade = mix(1.0, 0.3, along) * (1.0 - abs(vC.x)); gl_FragColor = vec4(vCol * fade * rip * 0.5 * uAmt, 1.0); }`,
  });
  const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.renderOrder = 4; scene.add(m);
  return mat;
}

// everything a city builder needs from this module (live getters for the per-build state)
export const kit = {
  get B() { return B; }, get phys() { return phys; }, get R() { return R; }, get T() { return T; }, get A() { return A; },
  fac, fuv, sbox, frame, fp, addLamp, streetLamp, bin, wheelie, dumpster, bag, litter, bench, bollard, tree, cone, cabinet, postbox, phonebox,
  busStop, clothesBank, tag, poster, acUnit, dish, railingRun, wallRun, shopCell, SHOPS, SHOP_LIGHT, FV, hash,
  lamps, halos, pools, wires, foot, reflAnchors, blinkers, cones, pedPaths, idleSpots,
};
