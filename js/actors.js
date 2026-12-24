// People, traffic, the night bus and the train.
import * as THREE from 'three';
import { rng, pick, mkCanvas, toTex } from './textures.js';
import { Builder, box, ps2, col } from './builder.js';
import { M, carGeo, CAR_COLS, CELLS } from './world.js';
const getCell = k => CELLS[k];

const JACKET = ['#151515', '#1a1a24', '#2a2a2e', '#3a3d42', '#1e2a44', '#4a4a3a', '#5a1a1a', '#b8b8b8', '#2a3a2a', '#6a6a70', '#101010', '#3a2a1a', '#e0e0e0', '#7a5a2a'];
const TROUSER = ['#1a1a1a', '#2a2a30', '#3a4a6a', '#5a5a60', '#2a2a3a', '#4a4038', '#111111', '#7a7a80'];
const SHOE = ['#f0f0f0', '#f0f0f0', '#f4f4f4', '#111111', '#e0e0e0', '#3a3a3a', '#8a6a4a'];
const SKIN = ['#f0c8a8', '#d8a888', '#b07a58', '#8a5a3a', '#5a3a26', '#3a2618', '#e8b898', '#c89070'];
const HAIR = ['#111111', '#2a1a10', '#5a3a20', '#b08850', '#1a1a1a', '#0a0a0a'];
const HAT = ['#111111', '#c02020', '#1a2a5a', '#2a2a2a', '#6a6a6a'];

// part: [w,h,d, pivotY offset applied to geometry]
const PARTS = {
  legL: [0.17, 0.84, 0.2, -0.42], legR: [0.17, 0.84, 0.2, -0.42],
  shoeL: [0.19, 0.11, 0.3, 0], shoeR: [0.19, 0.11, 0.3, 0],
  torso: [0.44, 0.62, 0.25, 0.31],
  armL: [0.13, 0.6, 0.15, -0.3], armR: [0.13, 0.6, 0.15, -0.3],
  handL: [0.1, 0.11, 0.11, 0], handR: [0.1, 0.11, 0.11, 0],
  head: [0.22, 0.26, 0.24, 0.13],
  hat: [0.25, 0.1, 0.27, 0],
};

// face wrapped round a sphere head: the front (+z) sits at u = 0.25
function faceTex() {
  const [c, g] = mkCanvas(64, 32);
  g.fillStyle = '#ffffff'; g.fillRect(0, 0, 64, 32);
  const fx = 16;
  g.fillStyle = 'rgba(0,0,0,0.22)'; g.fillRect(fx - 6, 11, 4, 1); g.fillRect(fx + 2, 11, 4, 1);
  g.fillStyle = '#1a1a1a'; g.fillRect(fx - 5, 13, 2, 2); g.fillRect(fx + 3, 13, 2, 2);
  g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(fx - 1, 15, 2, 3);
  g.fillStyle = 'rgba(90,30,30,0.5)'; g.fillRect(fx - 2, 20, 4, 1);
  g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(fx - 9, 22, 18, 4);
  return toTex(c, { mip: false });
}
// smooth low-poly body parts (tapered limbs, shaped torso, round head) instead of boxes
function partGeo(k, w, h, d) {
  let g;
  if (k.startsWith('leg')) g = new THREE.CylinderGeometry(w * 0.52, w * 0.56, h, 8);
  else if (k.startsWith('arm')) g = new THREE.CylinderGeometry(w * 0.55, w * 0.42, h, 7);
  else if (k === 'torso') { g = new THREE.CylinderGeometry(w * 0.5, w * 0.43, h, 12); g.scale(1, 1, (d / w) * 1.15); }
  else if (k === 'head') { g = new THREE.SphereGeometry(0.5, 12, 9); g.scale(w, h, d); }
  else if (k.startsWith('hand')) { g = new THREE.SphereGeometry(0.5, 6, 5); g.scale(w, h, d); }
  else if (k === 'hat') { g = new THREE.SphereGeometry(0.5, 10, 6, 0, Math.PI * 2, 0, Math.PI * 0.6); g.scale(w * 1.02, h * 2.4, d); g.translate(0, -h * 0.55, 0); }
  else { g = new THREE.BoxGeometry(w, h, d); }
  return g;
}

export class Peds {
  constructor(scene, world, count = 70) {
    const R = this.R = rng(555);
    this.list = [];
    this.mesh = {};
    const n = count + world.idleSpots.length + 1;
    const ft = faceTex();
    for (const k in PARTS) {
      const [w, h, d, py] = PARTS[k];
      const g = partGeo(k, w, h, d); g.translate(0, py, 0);
      const m = ps2(new THREE.MeshLambertMaterial({ color: 0xffffff, map: k === 'head' ? ft : null }));
      const im = new THREE.InstancedMesh(g, m, n);
      im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      im.frustumCulled = false;
      scene.add(im); this.mesh[k] = im;
    }
    const mk = (opts = {}) => {
      const p = {
        jacket: opts.jacket || pick(R, JACKET), trousers: opts.trousers || pick(R, TROUSER), shoes: opts.shoes || pick(R, SHOE),
        skin: opts.skin || pick(R, SKIN), hat: opts.hat || (R() < 0.45 ? 'hood' : R() < 0.5 ? pick(R, HAT) : pick(R, HAIR)),
        bulk: opts.bulk ?? (R() < 0.45 ? 1.15 : 1), height: opts.height ?? (0.92 + R() * 0.14),
        pos: new THREE.Vector3(), yaw: 0, phase: R() * 10, speed: 0, idle: false, visible: true, swing: 0,
      };
      const i = this.list.length; p.i = i; this.list.push(p);
      const c = new THREE.Color();
      const setC = (k, hex) => this.mesh[k].setColorAt(i, c.set(hex));
      setC('legL', p.trousers); setC('legR', p.trousers); setC('shoeL', p.shoes); setC('shoeR', p.shoes);
      setC('torso', p.jacket); setC('armL', p.jacket); setC('armR', p.jacket); setC('handL', p.skin); setC('handR', p.skin);
      setC('head', p.skin); setC('hat', p.hat === 'hood' ? p.jacket : p.hat);
      return p;
    };
    // player first
    this.player = mk({ jacket: '#141414', trousers: '#4a4a52', shoes: '#f2f2f2', skin: '#c89070', hat: '#141414', bulk: 1.15, height: 1 });
    // walkers
    const paths = this.paths = world.pedPaths.filter(p => p.length >= 2);
    // big maps: start everyone on paths near the spawn; they get recycled around the player as you move
    const sp = world.spawn, near0 = sp && paths.length > 200 ? paths.filter(q => q.cx !== undefined && Math.hypot(q.cx - sp.x, q.cz - sp.z) < 260) : paths;
    for (let k = 0; k < count; k++) {
      const p = mk();
      const path = (near0.length ? near0 : paths)[(R() * (near0.length || paths.length)) | 0];
      p.path = path; p.dir = R() < 0.5 ? 1 : -1; p.seg = (R() * (path.open ? path.length - 1 : path.length)) | 0; p.t = R();
      p.lane = (R() - 0.5) * 1.1; p.walk = 1.1 + R() * 0.5; p.speed = p.walk;
      const a = path[p.seg], b = path[(p.seg + 1) % path.length];
      p.pos.set(a[0] + (b[0] - a[0]) * p.t, 0.15, a[1] + (b[1] - a[1]) * p.t);
    }
    // idlers
    for (const [x, z, r] of world.idleSpots) {
      const p = mk(); p.idle = true; p.pos.set(x + (R() - 0.5) * 0.6, 0.15, z + (R() - 0.5) * 0.6);
      p.yaw = r + (R() - 0.5) * 1.6; p.talk = R() < 0.5;
    }
    for (const k in this.mesh) this.mesh[k].instanceColor.needsUpdate = true;
    this.m4 = new THREE.Matrix4(); this.base = new THREE.Matrix4(); this.tmp = new THREE.Matrix4(); this.zero = new THREE.Matrix4().makeScale(0, 0, 0);
    this.q = new THREE.Quaternion(); this.e = new THREE.Euler(); this.v = new THREE.Vector3(); this.s = new THREE.Vector3();
  }
  // compose part matrix
  _part(name, i, x, y, z, rx = 0, rz = 0, extra) {
    const m = this.tmp;
    this.e.set(rx, 0, rz); this.q.setFromEuler(this.e);
    m.compose(this.v.set(x, y, z), this.q, this.s.set(1, 1, 1));
    if (extra) m.multiply(extra);
    this.m4.multiplyMatrices(this.base, m);
    this.mesh[name].setMatrixAt(i, this.m4);
  }
  pose(p) {
    const i = p.i;
    if (!p.visible) { for (const k in this.mesh) this.mesh[k].setMatrixAt(i, this.zero); return; }
    const sc = p.height, bk = p.bulk;
    this.q.setFromAxisAngle(this.v.set(0, 1, 0), p.yaw);
    const bob = Math.abs(Math.sin(p.phase)) * 0.04 * Math.min(1, p.swing * 2);
    this.base.compose(this.v.set(p.pos.x, p.pos.y + bob, p.pos.z), this.q, this.s.set(sc * (bk > 1 ? 1.04 : 1), sc, sc));
    const sw = Math.sin(p.phase) * 0.62 * p.swing;
    const breathe = p.idle ? Math.sin(p.phase * 0.5) * 0.03 : 0;
    const talkArm = p.idle && p.talk ? Math.max(0, Math.sin(p.phase * 0.7)) * 0.5 : 0;
    this._part('legL', i, -0.1, 0.9, 0, sw); this._part('legR', i, 0.1, 0.9, 0, -sw);
    const shoe = this.tmp2 || (this.tmp2 = new THREE.Matrix4());
    // shoes follow legs
    this.e.set(sw, 0, 0); this.q.setFromEuler(this.e);
    const legM = new THREE.Matrix4().compose(this.v.set(-0.1, 0.9, 0), this.q, this.s.set(1, 1, 1));
    shoe.makeTranslation(0, -0.86, 0.05); legM.multiply(shoe); this.m4.multiplyMatrices(this.base, legM); this.mesh.shoeL.setMatrixAt(i, this.m4);
    this.e.set(-sw, 0, 0); this.q.setFromEuler(this.e);
    legM.compose(this.v.set(0.1, 0.9, 0), this.q, this.s.set(1, 1, 1)); legM.multiply(shoe); this.m4.multiplyMatrices(this.base, legM); this.mesh.shoeR.setMatrixAt(i, this.m4);
    const tsc = new THREE.Matrix4().makeScale(bk, 1, bk);
    this._part('torso', i, 0, 0.9, 0, 0.04 * p.swing + breathe * 0.3, 0, tsc);
    const ax = 0.24 * bk + 0.04;
    const armSw = -sw * 0.8;
    this._part('armL', i, -ax, 1.48, 0, armSw - (p.idle ? 0.1 : 0), 0.08);
    this._part('armR', i, ax, 1.48, 0, -armSw - talkArm, -0.08);
    const hand = new THREE.Matrix4().makeTranslation(0, -0.64, 0);
    this._part('handL', i, -ax, 1.48, 0, armSw - (p.idle ? 0.1 : 0), 0.08, hand);
    this._part('handR', i, ax, 1.48, 0, -armSw - talkArm, -0.08, hand);
    this._part('head', i, 0, 1.53, 0.0, p.idle ? Math.sin(p.phase * 0.3) * 0.08 : 0, 0);
    if (p.hat === 'hood') { const hm = new THREE.Matrix4().compose(this.v.set(0, 0.176, -0.03), this.q.identity(), this.s.set(1.12, 1.75, 1.0)); this._part('hat', i, 0, 1.53, 0, 0, 0, hm); }
    else this._part('hat', i, 0, 1.79, 0, 0, 0);
  }
  // move a far-away walker onto a random pavement near the camera (out of sight distance-wise)
  _recycle(p, cam) {
    const R = this.R, cand = [];
    for (let k = 0; k < 40; k++) { const q = this.paths[(R() * this.paths.length) | 0]; const d = Math.hypot(q.cx - cam.x, q.cz - cam.z); if (d < 200) cand.push(q); if (cand.length > 4) break; }
    if (!cand.length) return;
    const q = cand[(R() * cand.length) | 0]; p.path = q; p.seg = (R() * (q.length - 1)) | 0; p.t = R(); p.dir = R() < 0.5 ? 1 : -1;
    const a = q[p.seg], b = q[p.seg + 1]; p.pos.set(a[0] + (b[0] - a[0]) * p.t, 0.15, a[1] + (b[1] - a[1]) * p.t);
  }
  update(dt, cam, player, cars) {
    let budget = this.paths && this.paths.length > 200 ? 3 : 0;
    for (const p of this.list) {
      if (p === this.player) continue;
      let d2 = (p.pos.x - cam.x) ** 2 + (p.pos.z - cam.z) ** 2;
      if (budget > 0 && !p.idle && d2 > 230 * 230) { budget--; this._recycle(p, cam); d2 = (p.pos.x - cam.x) ** 2 + (p.pos.z - cam.z) ** 2; }
      p.visible = d2 < 190 * 190;
      if (!p.visible) { if (p.dirty !== false) { this.pose(p); p.dirty = false; } if (!p.idle) this._advance(p, dt * 0.5, player, true); continue; }
      p.dirty = true;
      if (p.idle) { p.phase += dt * 2; p.swing = 0; }
      else this._advance(p, dt, player, false);
      this.pose(p);
    }
    this.pose(this.player);
    for (const k in this.mesh) this.mesh[k].instanceMatrix.needsUpdate = true;
  }
  _advance(p, dt, player, cheap) {
    const path = p.path, n = path.length;
    let a = path[p.seg], b = path[(p.seg + 1) % n];
    if (p.dir < 0) { a = path[(p.seg + 1) % n]; b = path[p.seg]; }
    if (path.open && p.seg >= n - 1) { p.seg = n - 2; }
    const dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz) || 1;
    // blocked by player?
    let want = p.walk;
    if (!cheap) {
      const px = player.x - p.pos.x, pz = player.z - p.pos.z, pd = Math.hypot(px, pz);
      const fwd = (px * dx + pz * dz) / len;
      if (pd < 1.6 && fwd > 0) want = 0;
    }
    p.speed += (want - p.speed) * Math.min(1, dt * 4);
    p.t += (p.speed * dt) / len;
    if (p.t >= 1) {
      p.t = 0;
      if (path.open) { const ns = p.seg + (p.dir > 0 ? 1 : -1); if (ns < 0 || ns > n - 2) p.dir *= -1; else p.seg = ns; }
      else p.seg = (p.seg + (p.dir > 0 ? 1 : n - 1)) % n;
    }
    const nx = -dz / len, nz = dx / len;
    const tx = a[0] + dx * p.t + nx * p.lane, tz = a[1] + dz * p.t + nz * p.lane;
    p.pos.x += (tx - p.pos.x) * Math.min(1, dt * 6); p.pos.z += (tz - p.pos.z) * Math.min(1, dt * 6);
    p.pos.y = 0.15;
    const yaw = Math.atan2(dx, dz);
    let dy = yaw - p.yaw; while (dy > Math.PI) dy -= 2 * Math.PI; while (dy < -Math.PI) dy += 2 * Math.PI;
    p.yaw += dy * Math.min(1, dt * 5);
    p.swing = Math.min(1, p.speed / 1.2);
    p.phase += dt * p.speed * 5.2;
  }
}

// ---------------------------------------------------------------- traffic
function roundLoop(pts, rad = 5) {
  const out = [];
  const n = pts.length;
  for (let i = 0; i < n; i++) {
    const p = pts[i], a = pts[(i + n - 1) % n], b = pts[(i + 1) % n];
    const d1 = [p[0] - a[0], p[1] - a[1]], l1 = Math.hypot(...d1); d1[0] /= l1; d1[1] /= l1;
    const d2 = [b[0] - p[0], b[1] - p[1]], l2 = Math.hypot(...d2); d2[0] /= l2; d2[1] /= l2;
    const s = [p[0] - d1[0] * rad, p[1] - d1[1] * rad], e = [p[0] + d2[0] * rad, p[1] + d2[1] * rad];
    for (let k = 0; k <= 4; k++) { const t = k / 4; const u = 1 - t; out.push([u * u * s[0] + 2 * u * t * p[0] + t * t * e[0], u * u * s[1] + 2 * u * t * p[1] + t * t * e[1]]); }
  }
  const cum = [0];
  for (let i = 1; i <= out.length; i++) { const a = out[i - 1], b = out[i % out.length]; cum.push(cum[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1])); }
  return { pts: out, cum, len: cum[cum.length - 1] };
}
function sample(loop, d) {
  d = ((d % loop.len) + loop.len) % loop.len;
  let lo = 0, hi = loop.cum.length - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (loop.cum[m] <= d) lo = m; else hi = m; }
  const a = loop.pts[lo], b = loop.pts[(lo + 1) % loop.pts.length], t = (d - loop.cum[lo]) / (loop.cum[lo + 1] - loop.cum[lo] || 1);
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, Math.atan2(b[0] - a[0], b[1] - a[1])];
}
const rectLoop = (x0, x1, z0, z1, off = 3.5) => roundLoop([[x1 + off, z0 - off], [x0 - off, z0 - off], [x0 - off, z1 + off], [x1 + off, z1 + off]]);

function beam(b, len = 11, w = 6) {
  // additive headlight wash on the road ahead
  const m = M.pool;
  b.quad(m, [w / 2, 0.03, 2], [-w / 2, 0.03, 2], [-w / 2, 0.03, 2 + len], [w / 2, 0.03, 2 + len], [[0.9, 0.5], [0.1, 0.5], [0.1, 1], [0.9, 1]], col(0x5a5040));
}

export class Traffic {
  constructor(scene, world = {}) {
    const R = this.R = rng(909);
    this.cars = [];
    const big = !!world.carLoops;
    this.loops = world.carLoops || null;
    // real road network: loops along actual streets, started near the spawn and recycled around the player
    const sp = world.spawn || { x: 0, z: 0 }, nearL = big ? world.carLoops.filter(l => Math.hypot(l.cx - sp.x, l.cz - sp.z) < 450) : null;
    const loops = big ? Array.from({ length: 34 }, () => (nearL.length ? nearL : world.carLoops)[(R() * (nearL.length || world.carLoops.length)) | 0])
      : [rectLoop(-75, 50, -195, -5), rectLoop(60, 165, -195, -5), rectLoop(-75, -5, 5, 105), rectLoop(60, 165, 5, 50), rectLoop(5, 165, 60, 105)];
    const per = big ? loops.map(() => 1) : [3, 3, 2, 2, 3];
    loops.forEach((loop, li) => {
      for (let k = 0; k < per[li]; k++) {
        const type = pick(R, ['hatch', 'saloon', 'saloon', 'cab', 'van', 'hatch']);
        const g = new THREE.Group();
        const b = new Builder(false);
        const [w, l] = carGeo(b, 0, 0, 0, 0, type === 'cab' ? '#141416' : type === 'van' ? '#e8e8e4' : pick(R, CAR_COLS), type, true);
        beam(b);
        b.build(g, { static: false });
        scene.add(g);
        this.cars.push({ g, loop, d: big ? R() * loop.len : (k / per[li]) * loop.len + R() * 10, speed: 0, max: 8 + R() * 3, w, l, x: 0, z: 0, yaw: 0, h: type === 'van' ? 2.3 : 1.5 });
      }
    });
    // red double-deckers on the bigger loops
    const busLoops = big ? (world.busLoops.length ? world.busLoops : world.carLoops).slice().sort((a, b) => Math.hypot(a.cx - sp.x, a.cz - sp.z) - Math.hypot(b.cx - sp.x, b.cz - sp.z)).slice(0, 4).map(l => [l, R() * l.len])
      : [[rectLoop(-75, 165, -195, -5), 30], [rectLoop(-75, 165, -195, -5), 230], [rectLoop(5, 165, 60, 105), 60]];
    for (const [loop, d] of busLoops) {
      const bus = new THREE.Group(), bb = new Builder(false);
      box(bb, 0, 0.35, 0, 2.5, 4.0, 10.4, { m: M.paint, tint: '#c8101e', ao: 0.8, faces: { e: { m: M.atlas2, uv: busUV(M) }, w: { m: M.atlas2, uv: busUV(M) }, s: { m: M.atlas2, uv: CELLSref('busFront') }, n: { m: M.paint, tint: '#a00c18' }, t: { m: M.paint, tint: '#e8e8e8' } } });
      box(bb, 0, 0.3, 0, 2.52, 0.5, 10.42, { m: M.paint, tint: '#1a1a1a', top: false }); // dark skirt
      for (const [x, z] of [[-1.25, 3.4], [1.25, 3.4], [-1.25, -3.2], [1.25, -3.2]]) box(bb, x, 0, z, 0.3, 0.9, 0.9, { m: M.paint, tint: '#0e0e0e' });
      for (const s2 of [-1, 1]) { box(bb, s2 * 0.9, 0.7, 5.21, 0.35, 0.18, 0.04, { m: M.glow, tint: '#fff8e0' }); box(bb, s2 * 0.95, 0.8, -5.21, 0.3, 0.25, 0.04, { m: M.glow, tint: '#ff2020' }); }
      beam(bb, 13, 7);
      bb.build(bus, { static: false }); scene.add(bus);
      this.cars.push({ g: bus, loop, d, speed: 0, max: 7, w: 2.5, l: 10.4, x: 0, z: 0, yaw: 0, h: 4.4, bus: true });
    }
  }
  update(dt, player) {
    let budget = this.loops ? 2 : 0;
    for (const c of this.cars) {
      if (budget > 0 && Math.hypot(c.x - player.x, c.z - player.z) > 300) {
        // respawn on a road near the player, at the far side of it
        for (let k = 0; k < 30; k++) { const l = this.loops[(this.R() * this.loops.length) | 0]; if (!c.bus || l.len > 200) if (Math.hypot(l.cx - player.x, l.cz - player.z) < 230) { c.loop = l; c.d = this.R() * l.len; break; } }
        budget--;
      }
      let want = c.max;
      const [x, z, yaw] = sample(c.loop, c.d);
      const [x2, z2, yaw2] = sample(c.loop, c.d + 8);
      let turn = Math.abs(yaw2 - yaw); if (turn > Math.PI) turn = 2 * Math.PI - turn;
      if (turn > 0.3) want = Math.min(want, 4.5);
      const fx = Math.sin(yaw), fz = Math.cos(yaw);
      const check = (ox, oz, dist, lat) => { const dx = ox - x, dz = oz - z; const f = dx * fx + dz * fz, s = Math.abs(dx * fz - dz * fx); return f > 0 && f < dist && s < lat; };
      if (check(player.x, player.z, 9 + c.l / 2, 2.0)) want = 0;
      for (const o of this.cars) if (o !== c && check(o.x, o.z, 7 + c.l / 2 + o.l / 2, 1.6)) { want = Math.min(want, 0); break; }
      c.speed += (want - c.speed) * Math.min(1, dt * (want < c.speed ? 3 : 0.8));
      c.d += c.speed * dt;
      c.x = x; c.z = z;
      let dy = yaw - c.yaw; while (dy > Math.PI) dy -= 2 * Math.PI; while (dy < -Math.PI) dy += 2 * Math.PI;
      c.yaw += dy * Math.min(1, dt * 6);
      c.g.position.set(x, 0, z); c.g.rotation.y = c.yaw;
    }
  }
}
function CELLSref(k) { return getCell(k); }
function busUV() { return getCell('busWin'); }

export class Train {
  constructor(scene) {
    this.g = new THREE.Group();
    const b = new Builder(false);
    const win = getCell('trainWin');
    for (let i = 0; i < 4; i++) {
      const z = 0, x = i * 20.6;
      box(b, x, 0.4, z, 20, 3.3, 2.8, { m: M.paint, tint: '#e8e8e4', ao: 0.8, faces: { s: { m: M.atlas2, uv: win }, n: { m: M.atlas2, uv: win }, t: { m: M.paint, tint: '#8a8e94' } } });
      box(b, x, 0, z, 18, 0.45, 2.4, { m: M.paint, tint: '#1a1a1a' });
    }
    for (const [x, s] of [[-10.05, -1], [61.85 + 10.05 - 0.0, 1]]) {
      box(b, x, 0.4, 0, 0.12, 3.3, 2.8, { m: M.paint, tint: '#ff7a1a', faces: { e: { m: M.paint, tint: '#ff7a1a' }, w: { m: M.paint, tint: '#ff7a1a' } } });
      box(b, x + s * 0.06, 2.2, -0.8, 0.05, 0.25, 0.4, { m: M.glow, tint: '#fff8e0' }); box(b, x + s * 0.06, 2.2, 0.8, 0.05, 0.25, 0.4, { m: M.glow, tint: '#fff8e0' });
    }
    b.build(this.g, { static: false });
    scene.add(this.g);
    this.x = -800; this.dir = 1; this.wait = 5; this.speed = 17;
    this.g.position.set(this.x, 8.62, -89);
  }
  update(dt) {
    if (this.wait > 0) { this.wait -= dt; this.g.visible = false; return; }
    this.g.visible = true;
    this.x += this.dir * this.speed * dt;
    if (Math.abs(this.x) > 820) { this.dir *= -1; this.wait = 25 + Math.random() * 40; this.g.position.z = this.dir > 0 ? -89 : -91; }
    this.g.position.x = this.x - (this.dir < 0 ? 62 : 0);
  }
}

// train that runs along a real track polyline (viaduct), carriages following the curve
export class PathTrain {
  constructor(scene, path, y) {
    this.path = path; this.y = y; this.cum = [0];
    for (let i = 1; i < path.length; i++) this.cum.push(this.cum[i - 1] + Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]));
    this.len = this.cum[this.cum.length - 1];
    this.cars = []; this.g = new THREE.Group(); scene.add(this.g);
    const win = getCell('trainWin');
    for (let i = 0; i < 4; i++) {
      const g = new THREE.Group(), b = new Builder(false);
      box(b, 0, 0.4, 0, 2.8, 3.3, 19.6, { m: M.paint, tint: '#e8e8e4', ao: 0.8, faces: { e: { m: M.atlas2, uv: win }, w: { m: M.atlas2, uv: win }, t: { m: M.paint, tint: '#8a8e94' } } });
      box(b, 0, 0, 0, 2.4, 0.45, 18, { m: M.paint, tint: '#1a1a1a' });
      if (i === 0 || i === 3) { const s = i === 0 ? 1 : -1; box(b, 0, 0.4, s * 9.86, 2.8, 3.3, 0.12, { m: M.paint, tint: '#ff7a1a' }); for (const x of [-0.8, 0.8]) box(b, x, 2.2, s * 9.93, 0.4, 0.25, 0.05, { m: M.glow, tint: '#fff8e0' }); }
      b.build(g, { static: false }); this.g.add(g); this.cars.push(g);
    }
    this.d = 0; this.dir = 1; this.wait = 4; this.speed = 15;
  }
  at(d) {
    d = Math.max(0, Math.min(this.len, d)); let lo = 0, hi = this.cum.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (this.cum[m] <= d) lo = m; else hi = m; }
    const a = this.path[lo], b = this.path[lo + 1] || a, t = (d - this.cum[lo]) / ((this.cum[lo + 1] - this.cum[lo]) || 1);
    return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  }
  update(dt) {
    if (this.wait > 0) { this.wait -= dt; this.g.visible = false; return; }
    this.g.visible = true; this.d += this.dir * this.speed * dt;
    if (this.d > this.len + 90 || this.d < -90) { this.dir *= -1; this.wait = 20 + Math.random() * 30; }
    for (let i = 0; i < this.cars.length; i++) {
      const c = this.d - this.dir * i * 20.4, p = this.at(c - 9.8), q = this.at(c + 9.8);
      const g = this.cars[i]; g.visible = c > -10 && c < this.len + 10;
      g.position.set((p[0] + q[0]) / 2, this.y, (p[1] + q[1]) / 2); g.rotation.y = Math.atan2(q[0] - p[0], q[1] - p[1]);
    }
    this.pos = this.cars[0].position;
  }
  dist(x, z) { return this.g.visible && this.pos ? Math.hypot(this.pos.x - x, this.pos.z - z) : 999; }
}
