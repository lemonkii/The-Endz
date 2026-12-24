// Procedural low-res textures: everything is painted on canvases at load time.
import * as THREE from 'three';

export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const pick = (R, a) => a[Math.floor(R() * a.length) % a.length];
export function hexRGB(h) {
  h = h.replace('#', '');
  if (h.length === 3) h = h.split('').map(c => c + c).join('');
  const n = parseInt(h, 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}
export function rgba(h, a = 1) { const [r, g, b] = hexRGB(h); return `rgba(${r},${g},${b},${a})`; }
export function shade(h, f) {
  const [r, g, b] = hexRGB(h);
  const k = v => Math.max(0, Math.min(255, Math.round(f >= 0 ? v + (255 - v) * f : v * (1 + f))));
  return '#' + [k(r), k(g), k(b)].map(v => v.toString(16).padStart(2, '0')).join('');
}
export function mkCanvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d', { willReadFrequently: true });
  g.imageSmoothingEnabled = false;
  return [c, g];
}
export function toTex(c, o = {}) {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  // bilinear + trilinear mips like PS2-era PC ports; foliage keeps hard square texels (o.nearest)
  t.magFilter = o.nearest ? THREE.NearestFilter : THREE.LinearFilter;
  t.minFilter = o.mip === false ? (o.nearest ? THREE.NearestFilter : THREE.LinearFilter) : (o.nearest ? THREE.NearestMipmapLinearFilter : THREE.LinearMipmapLinearFilter);
  t.generateMipmaps = o.mip !== false;
  t.anisotropy = o.nearest ? 1 : 8;
  t.wrapS = t.wrapT = o.clamp ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping;
  return t;
}
// per-pixel noise; respects the context's scale/translate so it works on scaled facades and atlas cells
export function grain(g, w, h, amt, R, mono = true) {
  const t = g.getTransform(), x0 = Math.round(t.e), y0 = Math.round(t.f);
  const W = Math.max(1, Math.round(w * t.a)), H = Math.max(1, Math.round(h * t.d));
  const d = g.getImageData(x0, y0, W, H), p = d.data;
  for (let i = 0; i < p.length; i += 4) {
    if (p[i + 3] === 0) continue;
    const n = (R() - 0.5) * amt;
    p[i] += n; p[i + 1] += mono ? n : (R() - 0.5) * amt; p[i + 2] += mono ? n : (R() - 0.5) * amt;
  }
  g.putImageData(d, x0, y0);
}

// tileable value noise / fbm (period in lattice cells, so textures wrap seamlessly)
const NT = (() => { const R = rng(99), a = new Float32Array(65536); for (let i = 0; i < a.length; i++) a[i] = R(); return a; })();
function vnoise(x, y, per, seed = 0) {
  const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy;
  const sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
  const L = (i, j) => NT[((((i % per) + per) % per + seed * 31) & 255) * 256 + ((((j % per) + per) % per + seed * 17) & 255)];
  const a = L(ix, iy), b = L(ix + 1, iy), c = L(ix, iy + 1), e = L(ix + 1, iy + 1);
  return a + (b - a) * sx + (c - a) * sy + (a - b - c + e) * sx * sy;
}
export function fbm(u, v, base = 4, oct = 4, seed = 0) {
  let n = 0, amp = 0.5, f = base, tot = 0;
  for (let o = 0; o < oct; o++) { n += vnoise(u * f, v * f, f, seed + o) * amp; tot += amp; amp *= 0.5; f *= 2; }
  return n / tot;
}
// photographic "weathering": multiplies brightness by low-frequency blotches + fine grain
export function weather(g, w, h, R, { coarse = 0.22, fine = 0.08, base = 3, seed = 1, speck = 0 } = {}) {
  const t = g.getTransform(), x0 = Math.round(t.e), y0 = Math.round(t.f);
  const W = Math.round(w * t.a), H = Math.round(h * t.d);
  const d = g.getImageData(x0, y0, W, H), p = d.data;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = (y * W + x) * 4; if (p[i + 3] === 0) continue;
    const n = fbm(x / W, y / H, base, 4, seed);
    let m = 1 + (n - 0.5) * 2 * coarse + (R() - 0.5) * 2 * fine;
    if (speck && R() < speck) m *= 0.55 + R() * 0.9;
    p[i] *= m; p[i + 1] *= m; p[i + 2] *= m;
  }
  g.putImageData(d, x0, y0);
}
function blot(g, x, y, r, col, a) {
  const gr = g.createRadialGradient(x, y, 0, x, y, r);
  gr.addColorStop(0, rgba(col, a)); gr.addColorStop(1, rgba(col, 0));
  g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r);
}
export function blots(g, w, h, n, cols, aMax, rMin, rMax, R) {
  for (let i = 0; i < n; i++) {
    const x = R() * w, y = R() * h, r = rMin + R() * (rMax - rMin), col = pick(R, cols), a = aMax * (0.3 + R() * 0.7);
    for (const dx of [-w, 0, w]) for (const dy of [-h, 0, h]) blot(g, x + dx, y + dy, r, col, a);
  }
}
export function streaks(g, w, h, n, R, col = '#000', a = 0.18) {
  for (let i = 0; i < n; i++) {
    const x = (R() * w) | 0, len = h * (0.15 + R() * 0.7), y0 = R() < 0.5 ? 0 : R() * h * 0.5;
    const gr = g.createLinearGradient(0, y0, 0, y0 + len);
    gr.addColorStop(0, rgba(col, a)); gr.addColorStop(1, rgba(col, 0));
    g.fillStyle = gr; g.fillRect(x, y0, 1 + ((R() * 2) | 0), len);
  }
}
function cracks(g, w, h, n, R, col = '#1a1a1a', lw = 1) {
  g.fillStyle = col;
  for (let i = 0; i < n; i++) {
    let x = R() * w, y = R() * h, dx = R() - 0.5, dy = R() - 0.5;
    const len = 8 + R() * 30 * lw;
    for (let k = 0; k < len; k++) {
      g.fillRect(((x % w) + w) % w | 0, ((y % h) + h) % h | 0, lw, lw);
      dx += (R() - 0.5) * 0.6; dy += (R() - 0.5) * 0.6;
      const m = Math.hypot(dx, dy) || 1; x += dx / m * lw; y += dy / m * lw;
    }
  }
}
// weeds / moss tufts growing out of joints
function tufts(g, pts, R, cols = ['#3d5a26', '#4a6a2c', '#2e4a1e', '#5a7a34']) {
  for (const [x, y, s] of pts) for (let k = 0; k < 6 + s * 4; k++) {
    g.fillStyle = pick(R, cols); g.fillRect(x + (R() - 0.5) * s * 2.2 | 0, y + (R() - 0.5) * s * 1.4 | 0, 1 + (R() * 2 | 0), 1 + (R() * 2 | 0));
  }
}

// Realistic brickwork: per-brick colour, mottling, dark specks, lit top edge, shadowed mortar under each course.
export function brickPattern(R, { pal, mortar, w = 128, h = 128, bw = 16, bh = 4, grime = 0.25, seed = 3 }) {
  const [c, g] = mkCanvas(w, h);
  g.fillStyle = mortar; g.fillRect(0, 0, w, h);
  const rows = Math.round(h / bh);
  const id = new Int16Array(w * h).fill(-1), bc = [];
  for (let row = 0; row < rows; row++) {
    const off = (row % 2) * Math.round(bw / 2);
    for (let x = -bw; x < w + bw; x += bw) {
      let col = shade(pick(R, pal), (R() - 0.5) * 0.24);
      if (R() < 0.06) col = shade(col, -0.35); // over-fired brick
      bc.push(hexRGB(col)); const k = bc.length - 1;
      for (let yy = row * bh; yy < row * bh + bh - 1 && yy < h; yy++) for (let xx = x + off; xx < x + off + bw - 1; xx++) {
        const X = ((xx % w) + w) % w; id[yy * w + X] = k;
      }
    }
  }
  const d = g.getImageData(0, 0, w, h), p = d.data, mt = hexRGB(mortar);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = (y * w + x) * 4, k = id[y * w + x];
    let r, gg, b, m;
    if (k >= 0) {
      [r, gg, b] = bc[k];
      m = 1 + (fbm(x / w, y / h, 16, 2, seed) - 0.5) * 0.35 + (R() - 0.5) * 0.12;
      if (R() < 0.04) m *= 0.6;
      const top = y === 0 || id[(y - 1) * w + x] !== k, bot = y === h - 1 || id[(y + 1) * w + x] !== k;
      if (top) m *= 1.12; if (bot) m *= 0.82;
    } else {
      [r, gg, b] = mt;
      const above = y > 0 && id[(y - 1) * w + x] >= 0;
      m = (above ? 0.62 : 0.9) + (R() - 0.5) * 0.18;
    }
    p[i] = r * m; p[i + 1] = gg * m; p[i + 2] = b * m;
  }
  g.putImageData(d, 0, 0);
  if (grime) blots(g, w, h, 5, ['#000000'], grime * 0.4, w * 0.1, w * 0.3, R);
  return c;
}

export const PAL = {
  red: { pal: ['#8a3b2b', '#7a3326', '#94452f', '#6e2e22', '#9a4a36', '#82402e', '#6a3428'], mortar: '#8a8274' },
  stock: { pal: ['#9a8458', '#8c774f', '#a8916a', '#7d6a48', '#a08a5c', '#6f6248', '#8f7f5e', '#b09468', '#6a5a44'], mortar: '#9a9282' },
  dark: { pal: ['#4a3330', '#3f2c2a', '#553a35', '#3a2a28', '#5a4038', '#463431'], mortar: '#4c4540' },
  brown: { pal: ['#6b4a3a', '#5e4032', '#76523f', '#55392d', '#6f4e3c', '#7a5a44'], mortar: '#7d7468' },
};

// ---------- base tiling textures ----------
export function baseTextures() {
  const R = rng(1234);
  const T = {};
  const make = (w, h, fn, o) => { const [c, g] = mkCanvas(w, h); fn(g, w, h); return toTex(c, o); };
  // shared per-pixel painter
  const paint = (g, w, h, fn) => { const d = g.getImageData(0, 0, w, h), p = d.data;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; const c = fn(x, y, p[i], p[i + 1], p[i + 2]); p[i] = c[0]; p[i + 1] = c[1]; p[i + 2] = c[2]; p[i + 3] = 255; }
    g.putImageData(d, 0, 0); };

  // tarmac: dark aggregate, light stones, patch repairs, oil and cracks (4 m per tile)
  T.tarmac = make(256, 256, (g, w, h) => {
    g.fillStyle = '#313136'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 3; i++) { const x = R() * w, y = R() * h, pw = 40 + R() * 90, ph = 30 + R() * 70; g.fillStyle = rgba(R() < 0.5 ? '#2a2a2e' : '#37373c', 0.45); g.fillRect(x, y, pw, ph); g.fillStyle = 'rgba(20,20,24,0.6)'; g.fillRect(x, y, pw, 1); g.fillRect(x, y, 1, ph); }
    paint(g, w, h, (x, y, r, gg, b) => { const n = fbm(x / w, y / h, 3, 4, 4), f = fbm(x / w, y / h, 64, 2, 9);
      let m = 0.82 + n * 0.36 + (f - 0.5) * 0.25 + (R() - 0.5) * 0.3;
      if (R() < 0.05) m *= 1.5 + R() * 0.5; return [r * m, gg * m, b * m]; });
    blots(g, w, h, 5, ['#141416'], 0.35, 8, 26, R);
    cracks(g, w, h, 4, R, '#141418');
  });
  // 600 mm concrete slabs: per-slab tone, worn surface, dark joints with weeds, gum and stains (2.4 m = 4x4 slabs)
  T.pave = make(256, 256, (g, w, h) => {
    const S = 64, tone = [];
    for (let i = 0; i < 16; i++) tone.push(0.86 + R() * 0.22 - (R() < 0.15 ? 0.12 : 0));
    const base = hexRGB('#8c877c');
    paint(g, w, h, (x, y) => {
      const sx = x % S, sy = y % S, k = ((y / S) | 0) * 4 + ((x / S) | 0);
      if (sx < 2 || sy < 2) { const m = 0.32 + R() * 0.1; return [base[0] * m, base[1] * m, base[2] * m]; }
      const edge = Math.min(sx - 2, sy - 2, S - 1 - sx, S - 1 - sy);
      let m = tone[k] * (0.9 + fbm(x / w, y / h, 6, 3, 2) * 0.2) * (0.94 + fbm(x / w, y / h, 64, 2, 5) * 0.12) + (R() - 0.5) * 0.1;
      if (edge < 3) m *= 0.86 + edge * 0.04;
      if (sx === 2 || sy === 2) m *= 1.08;
      return [base[0] * m, base[1] * m, base[2] * m];
    });
    blots(g, w, h, 7, ['#2c2a26'], 0.3, 6, 22, R);
    for (let i = 0; i < 26; i++) { g.fillStyle = rgba(R() < 0.7 ? '#b8b4aa' : '#3a3834', 0.7); g.beginPath(); g.arc(R() * w, R() * h, 0.8 + R() * 1.4, 0, 7); g.fill(); }
    const tp = []; for (let i = 0; i < 14; i++) { const v = R() < 0.5; const a = ((R() * 4) | 0) * S + 1, b = R() * h; tp.push(v ? [a, b, 1 + R() * 2.5] : [b, a, 1 + R() * 2.5]); }
    tufts(g, tp, R);
    cracks(g, w, h, 2, R, '#3a3832');
  });
  T.kerb = make(128, 128, (g, w, h) => {
    g.fillStyle = '#9c998f'; g.fillRect(0, 0, w, h);
    paint(g, w, h, (x, y, r, gg, b) => { const m = 0.85 + fbm(x / w, y / h, 4, 4, 7) * 0.25 + (R() - 0.5) * 0.12; return [r * m, gg * m, b * m]; });
    g.fillStyle = '#55534c'; g.fillRect(0, 0, 2, h); g.fillRect(64, 0, 2, h);
    streaks(g, w, h, 8, R, '#2a2824', 0.25); blots(g, w, h, 3, ['#3a3a36'], 0.3, 6, 16, R);
  });
  T.grass = make(128, 128, (g, w, h) => {
    const cols = ['#33502a', '#3c5a2e', '#2d4424', '#466534', '#3a4f2a', '#52703a'].map(hexRGB);
    paint(g, w, h, (x, y) => { const c = pick(R, cols), m = 0.75 + fbm(x / w, y / h, 4, 3, 11) * 0.5; return [c[0] * m, c[1] * m, c[2] * m]; });
    blots(g, w, h, 6, ['#5a4a35'], 0.35, 6, 16, R); blots(g, w, h, 6, ['#1f2f18'], 0.35, 8, 20, R);
  });
  T.concrete = make(256, 256, (g, w, h) => {
    g.fillStyle = '#8a8780'; g.fillRect(0, 0, w, h);
    paint(g, w, h, (x, y, r, gg, b) => { const m = 0.8 + fbm(x / w, y / h, 3, 5, 13) * 0.38 + (R() - 0.5) * 0.1; return [r * m, gg * m, b * m]; });
    streaks(g, w, h, 26, R, '#2a2824', 0.22); blots(g, w, h, 6, ['#4a4842'], 0.3, 10, 30, R);
    for (let i = 0; i < 40; i++) { g.fillStyle = rgba('#3a3834', 0.6); g.fillRect(R() * w, R() * h, 1, 1); }
  });
  T.concreteDark = make(256, 256, (g, w, h) => {
    g.fillStyle = '#5a5955'; g.fillRect(0, 0, w, h);
    paint(g, w, h, (x, y, r, gg, b) => { const m = 0.78 + fbm(x / w, y / h, 3, 5, 17) * 0.4 + (R() - 0.5) * 0.12; return [r * m, gg * m, b * m]; });
    streaks(g, w, h, 22, R, '#141412', 0.28);
  });
  // natural slate: staggered courses, each slate a slightly different blue-grey, shadow under each course, lichen
  T.slate = make(256, 256, (g, w, h) => {
    g.fillStyle = '#1c1e24'; g.fillRect(0, 0, w, h);
    const CH = 16;
    for (let row = 0; row < h / CH; row++) { const off = (row % 2) * 12; for (let x = -24; x < w + 24; x += 24) {
      g.fillStyle = shade(pick(R, ['#3c404a', '#363a44', '#444852', '#30343c', '#3a3a42']), (R() - 0.5) * 0.2);
      g.fillRect(x + off + 1, row * CH + 1, 22, CH - 2);
      g.fillStyle = 'rgba(0,0,0,0.45)'; g.fillRect(x + off + 1, row * CH + CH - 3, 22, 2);
      g.fillStyle = 'rgba(255,255,255,0.06)'; g.fillRect(x + off + 1, row * CH + 1, 22, 1);
    } }
    paint(g, w, h, (x, y, r, gg, b) => { const m = 0.85 + fbm(x / w, y / h, 4, 4, 21) * 0.3 + (R() - 0.5) * 0.1; return [r * m, gg * m, b * m]; });
    for (let i = 0; i < 40; i++) { g.fillStyle = rgba(pick(R, ['#5a6a3a', '#7a7a50', '#8a8a6a']), 0.5); g.fillRect(R() * w | 0, R() * h | 0, 1 + (R() * 3 | 0), 1 + (R() * 2 | 0)); }
  });
  T.felt = make(128, 128, (g, w, h) => {
    g.fillStyle = '#2d2d31'; g.fillRect(0, 0, w, h);
    paint(g, w, h, (x, y, r, gg, b) => { const m = 0.75 + fbm(x / w, y / h, 3, 4, 23) * 0.5 + (R() - 0.5) * 0.25; return [r * m, gg * m, b * m]; });
  });
  // granite setts, rounded, wet-looking highlights, near-black joints (2 m per tile)
  T.cobble = make(256, 256, (g, w, h) => {
    g.fillStyle = '#0e0e10'; g.fillRect(0, 0, w, h);
    const rows = 14, rh = h / rows;
    for (let row = 0; row < rows; row++) { const sw = 22 + (row % 3) * 3, off = (row % 2) * sw / 2;
      for (let x = -sw; x < w + sw; x += sw) {
        const cx = x + off + sw / 2, cy = row * rh + rh / 2, c = shade(pick(R, ['#4a4a50', '#55534e', '#3e3e44', '#5a5650', '#48464a']), (R() - 0.5) * 0.25);
        for (const dx of [-w, 0, w]) {
          const gr = g.createRadialGradient(cx + dx - sw * 0.15, cy - rh * 0.2, 1, cx + dx, cy, sw * 0.6);
          gr.addColorStop(0, shade(c, 0.35)); gr.addColorStop(0.5, c); gr.addColorStop(1, shade(c, -0.45));
          g.fillStyle = gr; g.beginPath(); g.ellipse(cx + dx, cy, sw / 2 - 1.5, rh / 2 - 1.5, (R() - 0.5) * 0.2, 0, 7); g.fill();
        }
      } }
    paint(g, w, h, (x, y, r, gg, b) => { const m = 0.9 + (R() - 0.5) * 0.18; return [r * m, gg * m, b * m]; });
  });
  T.metal = make(64, 64, (g, w, h) => {
    g.fillStyle = '#878b90'; g.fillRect(0, 0, w, h);
    paint(g, w, h, (x, y, r, gg, b) => { const m = 0.85 + fbm(x / w, y / h, 3, 3, 25) * 0.3 + (R() - 0.5) * 0.08; return [r * m, gg * m, b * m]; });
    streaks(g, w, h, 6, R, '#4a3a2a', 0.22);
  });
  T.shutter = make(128, 128, (g, w, h) => {
    for (let y = 0; y < h; y += 6) { g.fillStyle = '#8b9097'; g.fillRect(0, y, w, 3); g.fillStyle = '#6a6e75'; g.fillRect(0, y + 3, w, 2); g.fillStyle = '#3c4046'; g.fillRect(0, y + 5, w, 1); }
    paint(g, w, h, (x, y, r, gg, b) => { const m = 0.8 + fbm(x / w, y / h, 3, 4, 27) * 0.35 + (R() - 0.5) * 0.08; return [r * m, gg * m, b * m]; });
    streaks(g, w, h, 12, R, '#5a3a22', 0.3); blots(g, w, h, 4, ['#1a1a1a'], 0.3, 8, 20, R);
  });
  T.wood = make(128, 128, (g, w, h) => {
    for (let x = 0; x < w; x += 16) { const c = hexRGB(shade('#5b4631', (R() - 0.5) * 0.25)), ph = R() * 10;
      for (let xx = x; xx < x + 15; xx++) for (let y = 0; y < h; y++) { const m = 0.85 + Math.sin((xx - x) * 0.9 + Math.sin(y * 0.05 + ph) * 3) * 0.08 + (R() - 0.5) * 0.1; g.fillStyle = `rgb(${c[0] * m | 0},${c[1] * m | 0},${c[2] * m | 0})`; g.fillRect(xx, y, 1, 1); }
      g.fillStyle = '#21190f'; g.fillRect(x + 15, 0, 1, h); }
    blots(g, w, h, 4, ['#1a140e'], 0.3, 6, 18, R);
  });
  T.stone = make(256, 256, (g, w, h) => {
    g.fillStyle = '#c3bba5'; g.fillRect(0, 0, w, h);
    paint(g, w, h, (x, y, r, gg, b) => { const m = 0.86 + fbm(x / w, y / h, 4, 4, 29) * 0.25 + (R() - 0.5) * 0.08; return [r * m, gg * m, b * m]; });
    g.fillStyle = '#958d78';
    for (let y = 0; y < h; y += 64) { g.fillRect(0, y, w, 2); const off = (y / 64) % 2 ? 64 : 0; for (let x = off; x < w; x += 128) g.fillRect(x, y, 2, 64); }
    blots(g, w, h, 6, ['#6b6556'], 0.25, 12, 36, R); streaks(g, w, h, 14, R, '#3a3528', 0.18);
  });
  T.vinyl = make(64, 64, (g, w, h) => {
    g.fillStyle = '#8e9aa0'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 600; i++) { g.fillStyle = pick(R, ['#6e7a80', '#b4bec2', '#7e6e8a', '#5e6a70']); g.fillRect(R() * w | 0, R() * h | 0, 1, 1); }
  });
  T.tile = make(64, 64, (g, w, h) => {
    g.fillStyle = '#8c8a86'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.fillStyle = (i + j) % 2 ? '#e6e2d8' : '#d8d3c8'; g.fillRect(i * 16, j * 16, 15, 15); }
    grain(g, w, h, 8, R);
  });
  T.wall = make(64, 64, (g, w, h) => { g.fillStyle = '#d6d2c6'; g.fillRect(0, 0, w, h); paint(g, w, h, (x, y, r, gg, b) => { const m = 0.92 + fbm(x / w, y / h, 3, 3, 31) * 0.12 + (R() - 0.5) * 0.06; return [r * m, gg * m, b * m]; }); });
  T.water = make(128, 128, (g, w, h) => {
    g.fillStyle = '#0b1622'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 260; i++) { g.fillStyle = pick(R, ['#16283a', '#1f3549', '#0e1c2a', '#2a4058']); g.fillRect(R() * w | 0, R() * h | 0, 3 + (R() * 10 | 0), 1); }
    grain(g, w, h, 6, R);
  });
  T.hedge = make(64, 64, (g, w, h) => {
    g.fillStyle = '#1d3319'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 420; i++) { g.fillStyle = pick(R, ['#2a4a22', '#335a28', '#18291a', '#3e6a2c', '#4a7a34']); g.fillRect(R() * w | 0, R() * h | 0, 2, 2); }
  });
  // foliage keeps big square texels like the footage's trees
  T.leaves = make(64, 64, (g, w, h) => {
    for (let i = 0; i < 160; i++) {
      g.fillStyle = pick(R, ['#3a5e2c', '#467034', '#2c4a24', '#557a3a', '#628a40', '#24401e']);
      const x = 6 + R() * (w - 12), y = 6 + R() * (h - 12), r = 2 + R() * 4;
      g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
    }
  }, { mip: false, nearest: true });
  T.chain = make(16, 16, (g, w, h) => {
    g.fillStyle = '#9aa0a6';
    for (let i = 0; i < 16; i++) { g.fillRect(i, i, 1, 1); g.fillRect(15 - i, i, 1, 1); }
  }, { mip: false });
  T.rail = make(32, 32, (g, w, h) => {
    g.fillStyle = '#141517';
    for (let x = 0; x < w; x += 8) g.fillRect(x, 0, 2, h);
    g.fillRect(0, 0, w, 2); g.fillRect(0, h - 5, w, 2);
  }, { mip: false });
  T.palisade = make(32, 32, (g, w, h) => {
    g.fillStyle = '#4b5a4e';
    for (let x = 0; x < w; x += 6) { g.fillRect(x, 3, 4, h - 3); g.fillRect(x + 1, 0, 2, 3); }
    g.fillRect(0, 8, w, 2); g.fillRect(0, h - 8, w, 2);
  }, { mip: false });
  T.rubber = make(64, 64, (g, w, h) => { g.fillStyle = '#5a2a26'; g.fillRect(0, 0, w, h); grain(g, w, h, 24, R); });
  T.muga = make(64, 64, (g, w, h) => { g.fillStyle = '#2d4a3a'; g.fillRect(0, 0, w, h); grain(g, w, h, 18, R); });
  T.dirt = make(64, 64, (g, w, h) => { g.fillStyle = '#4b3e30'; g.fillRect(0, 0, w, h); grain(g, w, h, 26, R); blots(g, w, h, 4, ['#2a2018'], 0.4, 4, 12, R); });
  T.gravel = make(64, 64, (g, w, h) => {
    g.fillStyle = '#4a4540'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 900; i++) { g.fillStyle = pick(R, ['#6a645c', '#3a3530', '#57524a', '#7a7368']); g.fillRect(R() * w | 0, R() * h | 0, 1 + (R() * 2 | 0), 1); }
  });
  T.white = make(4, 4, (g) => { g.fillStyle = '#fff'; g.fillRect(0, 0, 4, 4); });
  T.paint = make(32, 32, (g, w, h) => { g.fillStyle = '#e8e8e4'; g.fillRect(0, 0, w, h); grain(g, w, h, 22, R); });
  T.glass = make(32, 32, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#3a4a62'); gr.addColorStop(1, '#121822');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
  });
  T.radial = make(64, 64, (g, w, h) => {
    const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
  }, { clamp: true, mip: false });
  T.radial.magFilter = THREE.LinearFilter; T.radial.minFilter = THREE.LinearFilter;

  // 2 m tiles: ~9 bricks across, 26 courses (real brick proportions)
  for (const k of ['red', 'stock', 'dark', 'brown']) T['brick_' + k] = toTex(brickPattern(R, { ...PAL[k], w: 252, h: 260, bw: 28, bh: 10, grime: 0.2 }));
  return T;
}

// ---------- facades (windows painted in, lit windows on emissive map) ----------
const LIT = ['#ffd27a', '#ffc061', '#ffe6b0', '#ffb36b', '#fff0c8', '#ffd9a0', '#ffcc88', '#a9c4ff'];
const CURT = ['#7a2a2a', '#2a3a6a', '#6a5a2a', '#e0d8c0', '#3a5a3a', '#8a6a9a', '#a04a2a'];
export function win(g, e, x, y, w, h, R, o = {}) {
  x |= 0; y |= 0; w |= 0; h |= 0;
  const fr = o.frame || '#e4e2dc', ft = o.ft ?? 1;
  g.fillStyle = fr; g.fillRect(x - ft, y - ft, w + 2 * ft, h + 2 * ft);
  const lit = R() < (o.lit ?? 0.3);
  if (lit) {
    const col = pick(R, o.cols || LIT);
    g.fillStyle = col; g.fillRect(x, y, w, h);
    e.fillStyle = col; e.fillRect(x, y, w, h);
    const r = R();
    if (r < 0.45 && w > 4) {
      const cc = pick(R, CURT), cw = Math.max(1, (w * (0.12 + R() * 0.18)) | 0);
      g.fillStyle = cc; g.fillRect(x, y, cw, h); g.fillRect(x + w - cw, y, cw, h);
      e.fillStyle = shade(col, -0.6); e.fillRect(x, y, cw, h); e.fillRect(x + w - cw, y, cw, h);
    } else if (r < 0.7) {
      g.fillStyle = rgba('#000', 0.25); e.fillStyle = rgba('#000', 0.45);
      for (let yy = y + 1; yy < y + h; yy += 2) { g.fillRect(x, yy, w, 1); e.fillRect(x, yy, w, 1); }
    }
  } else {
    const gr = g.createLinearGradient(x, y, x + w * 0.6, y + h);
    gr.addColorStop(0, o.glassA || '#45506a'); gr.addColorStop(1, o.glassB || '#141a26');
    g.fillStyle = gr; g.fillRect(x, y, w, h);
    if (R() < (o.nets ?? 0.35)) { g.fillStyle = 'rgba(210,210,200,0.28)'; g.fillRect(x, y, w, h); }
  }
  if (!lit) { // faint sky reflection streak across dark glass
    g.fillStyle = 'rgba(160,170,200,0.10)'; g.beginPath(); g.moveTo(x + w * 0.15, y + h); g.lineTo(x + w * 0.55, y); g.lineTo(x + w * 0.75, y); g.lineTo(x + w * 0.35, y + h); g.fill();
  }
  if (o.mv) { g.fillStyle = fr; e.fillStyle = '#000'; for (let k = 1; k < o.mv; k++) { const xx = x + Math.round(w * k / o.mv); g.fillRect(xx, y, 1, h); e.fillRect(xx, y, 1, h); } }
  if (o.mh) { g.fillStyle = fr; e.fillStyle = '#000'; for (let k = 1; k < o.mh; k++) { const yy = y + Math.round(h * k / o.mh); g.fillRect(x, yy, w, 1); e.fillRect(x, yy, w, 1); } }
  // reveal: lintel shadow across the top and down one side gives the window depth; sill catches light below
  if (o.reveal !== false) {
    const ft2 = o.ft ?? 1;
    const sh = g.createLinearGradient(0, y - ft2, 0, y - ft2 + Math.max(2, h * 0.22)); sh.addColorStop(0, 'rgba(0,0,0,0.55)'); sh.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = sh; g.fillRect(x - ft2, y - ft2, w + 2 * ft2, Math.max(2, h * 0.22));
    g.fillStyle = 'rgba(0,0,0,0.3)'; g.fillRect(x - ft2, y - ft2, Math.max(1, w * 0.06), h + 2 * ft2);
    g.fillStyle = 'rgba(235,232,222,0.9)'; g.fillRect(x - ft2 - 1, y + h + ft2, w + 2 * ft2 + 2, 1.5);
    g.fillStyle = 'rgba(0,0,0,0.35)'; g.fillRect(x - ft2 - 1, y + h + ft2 + 1.5, w + 2 * ft2 + 2, 1);
  }
  return lit;
}

export const FK = {
  lowrise: { bayW: 4, floorH: 2.75, bays: 8, floors: 6, P: 24, k: 2 },
  tower: { bayW: 3.5, floorH: 2.75, bays: 8, floors: 22, P: 16, k: 2 },
  terrace: { bayW: 5, floorH: 3, bays: 8, floors: 2, P: 24, k: 2 },
  parade: { bayW: 6, floorH: 3, bays: 6, floors: 2, P: 24, k: 2 },
  office: { bayW: 3, floorH: 3.75, bays: 12, floors: 24, P: 12 },
  stone: { bayW: 3.5, floorH: 4, bays: 8, floors: 8, P: 16, k: 2 },
  warehouse: { bayW: 4, floorH: 3.5, bays: 6, floors: 5, P: 20, k: 2 },
  dock: { bayW: 4, floorH: 4, bays: 16, floors: 64, P: 8 },
};

export function facade(kind, seed, variant = {}) {
  const R = rng(seed);
  const K = FK[kind];
  const P = K.P, bw = K.bayW * P, fh = K.floorH * P;
  const W = Math.round(K.bays * bw), H = Math.round(K.floors * fh);
  // diffuse is drawn at k× resolution through a scale transform (layout code stays in P units); emissive stays 1×
  const k = K.k || 1;
  const [c, g] = mkCanvas(W * k, H * k), [ec, e] = mkCanvas(W, H);
  g.scale(k, k); g.imageSmoothingEnabled = true;
  e.fillStyle = '#000'; e.fillRect(0, 0, W, H);
  const fy = f => H - (f + 1) * fh; // top y of floor f (0 = ground)
  // real brick proportions at the hi-res scale: ~225 x 75 mm per brick + joint
  const ppm = P * k, bwp = Math.max(6, Math.round(0.225 * ppm)), bhp = Math.max(3, Math.round(0.075 * ppm));
  const brickFill = (pal, x, y, w, h) => {
    const p = g.createPattern(brickPattern(R, { ...PAL[pal], w: bwp * 8, h: bhp * 16, bw: bwp, bh: bhp, grime: 0.1, seed: (R() * 50) | 0 }), 'repeat');
    p.setTransform(new DOMMatrix().scale(1 / k));
    g.fillStyle = p; g.fillRect(x, y, w, h);
  };
  const brick = (pal) => brickFill(pal, 0, 0, W, H);
  if (kind === 'lowrise') {
    brick(variant.brick || 'brown');
    for (let f = 0; f < K.floors; f++) {
      const top = fy(f), bot = top + fh;
      g.fillStyle = '#8e8a80'; g.fillRect(0, bot - 6, W, 6); g.fillStyle = '#5e5a52'; g.fillRect(0, bot - 1, W, 1);
      for (let b = 0; b < K.bays; b++) {
        const x0 = b * bw;
        if (b % 3 === 1 && f > 0) {
          const dc = pick(R, ['#2b4a7a', '#7a2b2b', '#2b5a3a', '#222226', '#5a3a6a', '#8a6a2a']);
          g.fillStyle = '#d8d6ce'; g.fillRect(x0 + 8, bot - 6 - 50, 26, 50);
          g.fillStyle = dc; g.fillRect(x0 + 10, bot - 6 - 48, 22, 48);
          g.fillStyle = '#c0b070'; g.fillRect(x0 + 18, bot - 6 - 26, 6, 2);
          win(g, e, x0 + 46, bot - 6 - 48, 40, 22, R, { lit: 0.25, mv: 2 });
        } else {
          win(g, e, x0 + 18, bot - 6 - 52, 60, 30, R, { lit: variant.lit ?? 0.32, mv: 3 });
        }
      }
    }
    streaks(g, W, H, 30, R, '#000', 0.18);
  } else if (kind === 'tower') {
    g.fillStyle = variant.base || '#97958c'; g.fillRect(0, 0, W, H); grain(g, W, H, 14, R);
    blots(g, W, H, 40, ['#5a5852', '#b0aea6'], 0.25, 6, 30, R);
    for (let f = 0; f < K.floors; f++) {
      const top = fy(f), bot = top + fh;
      g.fillStyle = 'rgba(40,40,36,0.5)'; g.fillRect(0, bot - 1, W, 1);
      for (let b = 0; b < K.bays; b++) {
        const x0 = b * bw;
        g.fillStyle = 'rgba(40,40,36,0.35)'; g.fillRect(x0, top, 1, fh);
        if (f === 0 && (b === 3 || b === 4)) {
          g.fillStyle = '#2a2c30'; g.fillRect(x0 + 2, top + 6, bw - 4, fh - 6);
          win(g, e, x0 + 6, top + 10, bw - 12, fh - 12, R, { lit: 1, cols: ['#d8f0ff', '#fff4d8'], mv: 2, frame: '#444' });
          continue;
        }
        if ((b === 1 || b === 6) && f > 0) {
          g.fillStyle = '#26272a'; g.fillRect(x0 + 3, top + 3, bw - 6, fh - 4);
          win(g, e, x0 + 8, top + 6, bw - 16, 24, R, { lit: variant.lit ?? 0.34, mv: 3, frame: '#55585c' });
          g.fillStyle = '#84868a'; g.fillRect(x0 + 3, bot - 16, bw - 6, 15);
          g.fillStyle = '#5a5c60'; for (let xx = x0 + 5; xx < x0 + bw - 4; xx += 4) g.fillRect(xx, bot - 15, 1, 13);
          if (R() < 0.08) { g.fillStyle = '#f2f2f2'; g.fillRect(x0 + 10, bot - 16, 24, 14); g.fillStyle = '#c8102e'; g.fillRect(x0 + 20, bot - 16, 4, 14); g.fillRect(x0 + 10, bot - 11, 24, 4); }
          else if (R() < 0.15) { g.fillStyle = pick(R, CURT); g.fillRect(x0 + 8 + R() * 20, bot - 15, 10, 9); }
        } else {
          win(g, e, x0 + 7, top + 10, bw - 14, 22, R, { lit: variant.lit ?? 0.34, mv: 2, frame: '#5d6066', nets: 0.2 });
        }
      }
    }
    streaks(g, W, H, 60, R, '#1a1a18', 0.22);
  } else if (kind === 'terrace') {
    const pal = variant.brick || 'stock';
    brick(pal);
    for (let b = 0; b < K.bays; b++) {
      const x0 = b * bw;
      g.fillStyle = rgba(pick(R, ['#000000', '#ffffff', '#6a3a20']), 0.06 + R() * 0.08); g.fillRect(x0, 0, bw, H);
      const t0 = fy(0);
      if (R() < 0.35) { g.fillStyle = pick(R, ['#d8d0bd', '#e4e0d4', '#c9c0aa']); g.fillRect(x0, t0, bw, fh); g.fillStyle = 'rgba(0,0,0,0.12)'; for (let yy = t0 + 6; yy < H; yy += 6) g.fillRect(x0, yy, bw, 1); }
      g.fillStyle = '#2a2420'; g.fillRect(x0, 0, 2, H);
      // door
      const dc = pick(R, ['#1d2a44', '#6b1e1e', '#1e4a2e', '#222222', '#d8c25a', '#3a6a8a', '#7a3a6a', '#e6e1d6', '#3a2a22']);
      g.fillStyle = '#d5cfbd'; g.fillRect(x0 + 10, H - 62, 30, 62);
      g.fillStyle = dc; g.fillRect(x0 + 13, H - 55, 24, 55);
      g.fillStyle = shade(dc, -0.3); g.fillRect(x0 + 16, H - 50, 8, 18); g.fillRect(x0 + 26, H - 50, 8, 18); g.fillRect(x0 + 16, H - 28, 8, 22); g.fillRect(x0 + 26, H - 28, 8, 22);
      win(g, e, x0 + 14, H - 61, 22, 5, R, { lit: 0.4, frame: '#d5cfbd' });
      // ground bay/sash window
      g.fillStyle = '#d5cfbd'; g.fillRect(x0 + 52, H - 62, 58, 4); g.fillRect(x0 + 52, H - 16, 58, 3);
      win(g, e, x0 + 55, H - 57, 52, 40, R, { lit: variant.lit ?? 0.42, mv: 3, mh: 2, frame: '#ece9e0' });
      // upper sashes
      const t1 = fy(1);
      for (const wx of [24, 74]) {
        g.fillStyle = '#d5cfbd'; g.fillRect(x0 + wx - 3, t1 + 10, 30, 4); g.fillRect(x0 + wx - 3, t1 + 54, 30, 3);
        win(g, e, x0 + wx, t1 + 15, 24, 38, R, { lit: variant.lit ?? 0.38, mv: 2, mh: 2, frame: '#ece9e0' });
      }
    }
    streaks(g, W, H, 20, R, '#000', 0.15);
  } else if (kind === 'parade') {
    for (let b = 0; b < K.bays; b++) {
      const x0 = b * bw;
      brickFill(pick(R, ['red', 'stock', 'stock', 'brown']), x0, 0, bw, H);
      if (R() < 0.3) { g.fillStyle = pick(R, ['#d8d0bd', '#cfc6b0', '#b8b0a0']); g.fillRect(x0, 0, bw, H); }
      g.fillStyle = '#cfc8b4'; g.fillRect(x0, 0, bw, 5); g.fillStyle = '#2a2420'; g.fillRect(x0, 0, 1, H);
      for (let f = 0; f < K.floors; f++) {
        const top = fy(f);
        const boarded = R() < 0.06;
        for (const wx of [26, 88]) {
          if (boarded) { g.fillStyle = '#9a7e52'; g.fillRect(x0 + wx, top + 14, 30, 40); g.fillStyle = '#6a5636'; g.fillRect(x0 + wx, top + 30, 30, 2); continue; }
          g.fillStyle = '#d5cfbd'; g.fillRect(x0 + wx - 3, top + 54, 36, 3);
          win(g, e, x0 + wx, top + 14, 30, 40, R, { lit: variant.lit ?? 0.3, mv: 2, mh: R() < 0.5 ? 2 : 0 });
        }
      }
    }
    streaks(g, W, H, 24, R, '#000', 0.2);
  } else if (kind === 'office') {
    // 60s-90s office block: spandrel bands, mullioned glazing, individually lit panes in clusters, lit lobby
    const spand = variant.spand || '#1e2630', gA = variant.gA || '#2a3c56', gB = variant.gB || '#121a26';
    g.fillStyle = spand; g.fillRect(0, 0, W, H); grain(g, W, H, 8, R);
    const warm = ['#f6ecd0', '#fff2d8', '#ffe6b8'], cool = ['#dce8f6', '#e8f0ff', '#d0e4dc'];
    for (let f = 0; f < K.floors; f++) {
      const top = fy(f);
      if (f === 0) { // lobby glazing: some bays lit, most dim
        for (let x = 0; x < W; x += bw) { const on = R() < 0.35; g.fillStyle = on ? '#c8d4dc' : '#2a3440'; g.fillRect(x, top + 6, bw, fh - 6); e.fillStyle = on ? '#5a6670' : '#000'; e.fillRect(x, top + 6, bw, fh - 6); }
        g.fillStyle = '#1a1e24'; e.fillStyle = '#000'; for (let x = 0; x < W; x += bw / 2) { g.fillRect(x, top + 6, 2, fh - 6); e.fillRect(x, top + 6, 2, fh - 6); } continue; }
      const occ = R() < 0.25 ? 0.03 : Math.min(0.9, (variant.lit ?? 0.45) * (0.3 + R() * 1.3));
      const fcol = R() < 0.55 ? pick(R, cool) : pick(R, warm);
      const y = top + Math.round(fh * 0.2), wh = Math.round(fh * 0.6);
      let run = 0, on = false;
      for (let b2 = 0; b2 < K.bays * 2; b2++) {
        if (run <= 0) { on = R() < occ; run = 1 + (R() * 4 | 0); } run--;
        const x = Math.round(b2 * bw / 2) + 1, ww = Math.round(bw / 2) - 2;
        if (on) { g.fillStyle = fcol; e.fillStyle = shade(fcol, -0.2); g.fillRect(x, y, ww, wh); e.fillRect(x, y, ww, wh);
          g.fillStyle = 'rgba(0,0,0,0.2)'; g.fillRect(x, y, ww, 2); }
        else { const gr = g.createLinearGradient(x, y, x + ww, y + wh); gr.addColorStop(0, gA); gr.addColorStop(1, gB); g.fillStyle = gr; g.fillRect(x, y, ww, wh); }
      }
    }
  } else if (kind === 'stone') {
    g.fillStyle = '#c4bca6'; g.fillRect(0, 0, W, H); grain(g, W, H, 10, R);
    g.fillStyle = 'rgba(90,80,60,0.25)';
    for (let y = 0; y < H; y += 8) g.fillRect(0, y, W, 1);
    blots(g, W, H, 30, ['#6b6556'], 0.25, 8, 30, R); streaks(g, W, H, 40, R, '#2a261c', 0.18);
    for (let f = 0; f < K.floors; f++) {
      const top = fy(f);
      g.fillStyle = '#d6cfbb'; g.fillRect(0, top, W, 3); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(0, top + 3, W, 1);
      for (let b = 0; b < K.bays; b++) {
        const x0 = b * bw;
        if (f === 0) { g.fillStyle = 'rgba(70,60,45,0.5)'; for (let y = top + 8; y < top + fh; y += 8) g.fillRect(x0, y, bw, 2); }
        win(g, e, x0 + 16, top + 14, 24, f === 0 ? 46 : 40, R, { lit: variant.lit ?? 0.3, mv: 2, mh: 3, frame: '#e8e2d0', cols: ['#fff0d0', '#ffe2a8', '#f0f4ff'] });
        if (f === 1) { g.fillStyle = '#d6cfbb'; g.fillRect(x0 + 12, top + 8, 32, 4); }
      }
    }
  } else if (kind === 'warehouse') {
    brick(variant.brick || 'dark');
    for (let f = 0; f < K.floors; f++) {
      const top = fy(f);
      for (let b = 0; b < K.bays; b++) {
        const x0 = b * bw;
        g.fillStyle = '#3a2e28'; g.fillRect(x0 + 20, top + 10, 40, 5);
        win(g, e, x0 + 22, top + 16, 36, 44, R, { lit: variant.lit ?? 0.25, mv: 3, mh: 4, frame: '#2a2a2c', glassA: '#2a3444' });
      }
    }
    streaks(g, W, H, 30, R, '#000', 0.2);
  } else if (kind === 'dock') {
    // curtain-wall office tower: dark spandrels, two panes per bay, individually lit windows in office-like clusters
    g.fillStyle = variant.spand || '#0c1119'; g.fillRect(0, 0, W, H);
    const warm = ['#ffe8b8', '#fff0d0', '#ffdca0', '#f6eccc'], cool = ['#dce8ff', '#e8f0ff'];
    for (let f = 0; f < K.floors; f++) {
      const occ = R() < 0.12 ? 0.02 : Math.min(0.95, (variant.lit ?? 0.5) * (0.4 + R() * 1.2));
      const fcol = R() < 0.8 ? pick(R, warm) : pick(R, cool);
      const y = fy(f) + Math.round(fh * 0.18), wh = Math.round(fh * 0.62);
      let run = 0, on = false;
      for (let b = 0; b < K.bays * 2; b++) {
        if (run <= 0) { on = R() < occ; run = 1 + (R() * 5 | 0); } run--;
        const x = Math.round(b * bw / 2) + 1, ww = Math.round(bw / 2) - 2;
        if (on) { g.fillStyle = fcol; g.fillRect(x, y, ww, wh); e.fillStyle = fcol; e.fillRect(x, y, ww, wh);
          g.fillStyle = 'rgba(0,0,0,0.25)'; e.fillStyle = 'rgba(0,0,0,0.35)'; g.fillRect(x, y + wh - 3, ww, 3); e.fillRect(x, y + wh - 3, ww, 3); }
        else { g.fillStyle = R() < 0.5 ? '#18202c' : '#1e2836'; g.fillRect(x, y, ww, wh); }
      }
    }
  }
  if (k > 1) { // weathering: soot/damp blotches and fine grain over the whole elevation
    blots(g, W, H, Math.round(W * H / 4000), ['#000000', '#2a2418'], 0.14, P * 0.8, P * 3, R);
    grain(g, W, H, 9, R);
  }
  return { map: toTex(c), emis: toTex(ec), ...K };
}

// ---------- atlas (signs, shopfronts, graffiti, posters) ----------
export class Atlas {
  constructor(size = 2048) {
    [this.c, this.g] = mkCanvas(size, size);
    [this.ec, this.e] = mkCanvas(size, size);
    this.e.fillStyle = '#000'; this.e.fillRect(0, 0, size, size);
    this.size = size; this.x = 0; this.y = 0; this.rowH = 0;
  }
  add(w, h, draw) {
    const pad = 3;
    if (this.x + w + pad * 2 > this.size) { this.x = 0; this.y += this.rowH; this.rowH = 0; }
    const x = this.x + pad, y = this.y + pad;
    this.x += w + pad * 2; this.rowH = Math.max(this.rowH, h + pad * 2);
    for (const ctx of [this.g, this.e]) { ctx.save(); ctx.translate(x, y); ctx.beginPath(); ctx.rect(0, 0, w, h); ctx.clip(); }
    draw(this.g, this.e, w, h, x, y);
    this.g.restore(); this.e.restore();
    const S = this.size;
    return [x / S, 1 - (y + h) / S, (x + w) / S, 1 - y / S];
  }
  // copy diffuse region into emissive (for lit interiors / signs)
  glow(x, y, w, h, alpha = 0.85) {
    this.e.save(); this.e.globalAlpha = alpha; this.e.drawImage(this.c, x, y, w, h, x, y, w, h); this.e.restore();
  }
}

export function fitText(g, text, maxW, size, font, style = 'bold') {
  let s = size;
  g.font = `${style} ${s}px ${font}`;
  while (g.measureText(text).width > maxW && s > 6) { s -= 1; g.font = `${style} ${s}px ${font}`; }
  return s;
}

const TAGS = ['KRAY', 'SMOG', 'OI!', 'ZEZ', 'BRK', 'NYCE', 'DOZE', 'REKT', 'SE15', 'SKUM', 'TENZ', 'FUZE', 'KIRB', 'GRIM', 'ENDZ', 'BOWZ', 'RIP JAY', 'SOUP', 'MOSH', 'DREK', 'NOTHING HERE', 'WIKD', 'ROOKZ', 'JNR'];
export function drawTag(g, w, h, R, opt = {}) {
  const word = opt.word || pick(R, TAGS);
  const style = R();
  g.save();
  g.translate(w / 2, h / 2); g.rotate((R() - 0.5) * 0.3);
  const fills = ['#4aa8e0', '#e04ab0', '#c8c8d0', '#8ae04a', '#f0f0f0', '#f0c040', '#e05030', '#40e0c0', '#b080ff'];
  if (style < 0.55) {
    const s = fitText(g, word, w * 0.9, h * 0.55, '"Arial Black", Impact, sans-serif', 'italic 900');
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
    const fill = pick(R, fills);
    g.lineWidth = Math.max(3, s * 0.22); g.strokeStyle = pick(R, ['#111', '#1a1a40', '#fff']); g.strokeText(word, 0, 0);
    g.fillStyle = fill; g.fillText(word, 0, 0);
    g.fillStyle = shade(fill, -0.35); g.fillText(word, 2, 2); g.fillStyle = fill; g.fillText(word, 0, 0);
    g.fillStyle = shade(fill, 0.5); g.fillRect(-w * 0.3, -s * 0.25, w * 0.15, 2);
    g.fillStyle = fill;
    for (let i = 0; i < 4; i++) { const x = (R() - 0.5) * w * 0.7; g.fillRect(x, s * 0.3, 2, 4 + R() * h * 0.25); }
  } else {
    g.strokeStyle = pick(R, ['#111', '#e0e0e0', '#c02020', '#2040c0']); g.lineWidth = 2 + R() * 2; g.lineCap = 'round';
    const s = fitText(g, word, w * 0.85, h * 0.4, '"Brush Script MT", "Segoe Script", cursive', 'bold italic');
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = g.strokeStyle; g.fillText(word, 0, 0);
    g.beginPath(); g.moveTo(-w * 0.4, s * 0.5); g.quadraticCurveTo(0, s * 0.9, w * 0.42, s * 0.35); g.stroke();
  }
  g.restore();
}

const POSTERS = [
  ['GARAGE', 'CLASSICS', 'SAT 9PM - LATE', '#101010', '#f0d020'],
  ['GRIME', 'ALLDAYER', 'THE ARCHES', '#e02020', '#ffffff'],
  ['LOST CAT', 'ANSWERS TO "BISCUIT"', 'PLEASE CALL', '#ffffff', '#202020'],
  ['STOP', 'KNIFE CRIME', 'PUT IT DOWN', '#202020', '#ffffff'],
  ['CASH', 'FOR CARS', 'ANY CONDITION', '#f0e020', '#101010'],
  ['JUNGLE', 'REUNION', 'FRI - ALL NIGHT', '#2040c0', '#ffffff'],
  ['ROOM', 'TO LET', 'NO DSS', '#ffffff', '#c02020'],
  ['CHURCH', 'OF GOD', 'ALL WELCOME SUN 10AM', '#5a2a8a', '#f0e0a0'],
  ['DRILL', 'NIGHT', 'NO HOODS NO MASKS', '#101010', '#e04040'],
  ['MAN', 'WITH VAN', 'CHEAP RATES', '#20a040', '#ffffff'],
];
export function drawPoster(g, w, h, R, i) {
  const p = POSTERS[i % POSTERS.length];
  g.fillStyle = p[3]; g.fillRect(0, 0, w, h);
  g.fillStyle = p[4]; g.textAlign = 'center'; g.textBaseline = 'top';
  let s = fitText(g, p[0], w * 0.9, h * 0.24, 'Impact, "Arial Black", sans-serif', '900'); g.fillText(p[0], w / 2, h * 0.08);
  s = fitText(g, p[1], w * 0.9, h * 0.2, 'Impact, "Arial Black", sans-serif', '900'); g.fillText(p[1], w / 2, h * 0.36);
  s = fitText(g, p[2], w * 0.85, h * 0.09, 'Arial, sans-serif', 'bold'); g.fillText(p[2], w / 2, h * 0.68);
  g.fillStyle = rgba(p[4], 0.6); g.fillRect(w * 0.15, h * 0.85, w * 0.7, 2);
  g.fillStyle = 'rgba(0,0,0,0.15)'; for (let k = 0; k < 6; k++) g.fillRect(R() * w, 0, 1, h);
}
