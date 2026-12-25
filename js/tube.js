// The Underground. Real stairs go down from the street at eight real station entrances; below there is one platform and one line, The Loop, that calls at all of them in turn.
// The same station model is moved to whichever stop you are at. A ride is one continuous movement: only in the dark of the tunnel, where every ten metres look alike, do the stops change over.
// Model and plan: tools/blender/build_tube.py. Axes of the plan: x down the stairs, y along the platform (trains run towards +y), heights as they are.
import * as THREE from 'three';
import { Phys } from './builder.js';
import { AMBIENT } from './assets.js';
import { Crowd } from './life.js';
import { LITE } from './device.js';
import C from './data/tube.js';

const P = Math.PI, { F, TR, X0, X1, PX0, PX1, TX, HW, HL, PL } = C, CARS = [-16.1, 0, 16.1], SPAN = 300, HALF = SPAN / 2, TOP = 15, ORDER = ['BNK', 'CST', 'MON', 'LBG', 'BMY', 'TWH', 'ALE', 'ALD'];
const fall = u => u <= X0 ? .05 : u >= X1 ? F : .05 + (F - .05) * (u - X0) / (X1 - X0), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), wrap = a => ((a + P) % (2 * P) + 2 * P) % (2 * P) - P;
class Below extends Phys { constructor() { super(); this.list = []; this.moving = []; } near() { return this.both; } get both() { return this.moving.length ? this.all_ || (this.all_ = [...this.list, ...this.moving]) : this.list; } }

export class Tube {
  // sites: [key, name, x, z, angle] from the city's build; all: everyone the player can meet
  constructor(scene, kit, people, sites, all, player) {
    this.stops = ORDER.map(k => sites.find(s => s[0] === k)).filter(Boolean).map(([key, name, x, z, a]) => ({ key, name, x, z, a, c: Math.cos(a), s: Math.sin(a) })); this.i = 0; this.inside = false; this.deep = false; this.k = 0; this.t = 0; this.wait = 5; this.doors = 0; this.state = 'away'; this.y = -170; this.v = 0; this.riding = false; this.base = null; this.told = ''; this.say = null; this.bell = 0; this.cues = [];
    const part = kit.parts, far = o => { o.traverse(m => { m.layers.enable(1); m.userData.moves = true; }); return o; };
    // ---- on the street
    this.kiosks = this.stops.map(q => { const g = new THREE.Group(); g.name = 'kiosk_' + q.key; g.add(part.kiosk.clone(), part['kname_' + q.key]); g.position.set(q.x, 0, q.z); g.rotation.y = q.a; g.userData.moves = true; const lid = new THREE.Mesh(new THREE.PlaneGeometry(7.5, 2.94), new THREE.MeshBasicMaterial({ color: 0x0b0a0a })); lid.rotation.x = -P / 2; lid.position.set(3.7, -.4, 0); lid.name = 'lid'; g.add(lid); g.lid = lid; scene.add(g); return g; }); // from far off the stairs are not drawn, only the dark they go down into
    // ---- below: its light is its own, whatever the time of day upstairs
    const U = this.U = { uSide: { value: new THREE.Vector3(.075, .070, .058) }, uUp: { value: new THREE.Vector3(.09, .085, .07) }, uOwn: { value: 1.15 }, uAdd: { value: new THREE.Vector3() }, uKey: { value: new THREE.Vector3() }, uKeyDir: { value: new THREE.Vector3(0, 1, 0) }, fogColor: { value: new THREE.Color(.006, .006, .007) }, fogNear: { value: 26 }, fogFar: { value: 150 } }, seen = new Map();
    const own = o => { o.traverse(m => { if (!m.isMesh) return; if (!seen.has(m.material)) { const c = m.material.clone(); c.uniforms = { ...m.material.uniforms, ...U }; c.fog = false; seen.set(m.material, c); } m.material = seen.get(m.material); }); return far(o); };
    const g = this.g = new THREE.Group(); g.name = 'tube'; g.userData.moves = true; scene.add(g); this.shaft = own(part.shaft); g.add(this.shaft); const low = this.low = new THREE.Group(); g.add(low); low.add(own(part.hall), own(part.platform)); this.signs = Object.fromEntries(this.stops.map(q => [q.key, own(part['name_' + q.key])])); for (const o of Object.values(this.signs)) low.add(o);
    const seg = own(part.tunnel), holes = this.holes = new THREE.Group(); low.add(holes); for (let i = 0; i < 17; i++) for (const y of [PL + i * 10, -PL - 10 - i * 10]) { const o = seg.clone(); o.position.z = -y; holes.add(o); }
    // ---- the train: three cars, a cab at each end, and the doors on the platform side
    const tr = this.train = new THREE.Group(); low.add(tr); own(part.car); own(part.door_l); own(part.door_r); own(part.cab); this.leaves = [];
    for (const c of CARS) { const k = part.car.clone(); k.position.set(TX, F, -c); tr.add(k); for (const d of C.doors) for (const [n, o] of [['door_l', -1], ['door_r', 1]]) for (const side of [1, -1]) { const l = part[n].clone(); l.position.set(TX, F, -c - d); if (side < 0) l.rotation.y = P; tr.add(l); if (side > 0) this.leaves.push([l, -c - d, o]); } }
    for (const [y, r] of [[CARS[0] - HL, 0], [CARS[2] + HL, P]]) { const k = part.cab.clone(); k.position.set(TX, F, -y); k.rotation.y = r; tr.add(k); }
    // ---- everything you can bump into
    const ph = this.phys = new Below(); ph.base = (x, z) => { const [u, y] = this.from(x, z); return u < X1 ? fall(u) : u < PX1 ? F : u < PX1 + .45 ? F - .5 : TR; }; this.mk = [];
    const car = []; for (const c of CARS) { const b = (x0, y0, x1, y1, z0, z1, tag) => car.push([x0, c + y0, x1, c + y1, z0, z1, tag]); b(PX1 - .04, -HL, TX + HW, HL, F - .5, F); b(PX1 + .1, -HL, TX + HW, HL, F + 2.2, F + 2.6); b(TX + HW - .1, -HL, TX + HW + .1, HL, F, F + 2.2); for (const e of [-1, 1]) b(TX - HW, e * HL - .3, TX + HW, e * HL + .3, F, F + 2.3); for (const [a, d] of C.segs) { b(TX - HW - .02, a, TX - HW + .1, d, F, F + 2.2); for (const s of [-1, 1]) b(...(s < 0 ? [TX - HW, a] : [TX + HW - .6, a]), ...(s < 0 ? [TX - HW + .6, d] : [TX + HW, d]), F, F + .47); } for (const d of C.doors) b(TX - HW - .02, d - .75, TX - HW + .1, d + .75, F, F + 2.2, 'door'); } this.carBoxes = car;
    // ---- people: some waiting, some already aboard
    this.lights = []; const den = this.den = new Crowd(scene, people, this.lights, ph); den.player.g.removeFromParent(); this.wait_ = []; this.aboard = []; const yaw = (dx, dy) => [dx, dy], add = (who, x, y, d, pose, on, h = F) => { const p = den.add(who, { x: 0, z: 0, yaw: 0, pose, y: -90 }); Object.assign(p, { u: x, w: y, d, h, on, out: true, role: on ? 'commuter' : 'waiting' }); p.visible = false; (on ? this.aboard : this.wait_).push(p); return p; };
    const W = [['mac', 25.2, -21, [1, .1], 'phone'], ['denim', 26.2, -13.4, [1, -.2], 'pocket'], ['velour', 25.6, -12.6, [.2, -1], 'talk'], ['hoodie', 26.1, 5.4, [1, 0], 'phone'], ['check', 25.4, 9.6, [1, .3], 'stand'], ['leather', 26.3, 17.2, [1, -.1], 'folded'], ['wrap', 25.1, 22.5, [.4, 1], 'hip'], ['parka', 26.0, -27.8, [1, .2], 'pocket'], ['polo', 13.6, 4.2, [-1, 0], 'stand'], ['skirt', 18.4, -4.6, [0, 1], 'phone']]; W.forEach((w, i) => { if (!LITE || i % 2 === 0) add(w[0], w[1], w[2], w[3], w[4], false); });
    const L = TX - HW + .36, R = TX + HW - .36, S = [['navy', R, -3.2, [-1, 0], 'sit'], ['jacket', R, 1.5, [-1, 0], 'sit'], ['mac', L, 2.6, [1, 0], 'sit'], ['tracky', L, -2.1, [1, 0], 'sit'], ['washed', R, 6.4, [-1, 0], 'sit'], ['hoodie', TX + .32, .5, [-1, -.4], 'strap'], ['denim', TX - .28, 5.3, [.5, 1], 'strap'], ['puffer', R, -16.1 + 2.2, [-1, 0], 'sit'], ['leather', TX + .3, -16.1 - 4.6, [-1, .2], 'strap'], ['check', L, -16.1 - 2.4, [1, 0], 'sit'], ['river', R, 16.1 - 1.6, [-1, 0], 'sit'], ['velour', L, 16.1 + 2.9, [1, 0], 'sit'], ['bomber', TX - .3, 16.1 + .4, [1, .3], 'strap']]; S.forEach((w, i) => { if (!LITE || i % 2 === 0) add(w[0], w[1], w[2], w[3], w[4], true); });
    for (const p of den.list) all.push(p); for (const p of den.list) p.g.traverse(m => m.layers.enable(1)); player.g.traverse(m => m.layers.enable(1));
    this.move(0); this.low.visible = false; for (const q of this.stops) { const [x, z] = this.toAt(q, -2.2, 0); q.fx = x; q.fz = z; }
    const [x, z] = this.toAt(this.stops[2], -3, 0), a = this.stops[2].a; this.ref = { pos: [x, 1.67, z], yaw: a - P / 2, pitch: -.12, fov: 62, walk: [x, z, .1, a - P / 2, -.12] };
  }
  toAt(q, u, y) { return [q.x + u * q.c - y * q.s, q.z - u * q.s - y * q.c]; }
  to(u, y) { return this.toAt(this.stops[this.i], u, y); }
  from(x, z) { const q = this.stops[this.i], a = x - q.x, b = z - q.z; return [a * q.c - b * q.s, -a * q.s - b * q.c]; }
  face(d) { const q = this.stops[this.i]; return Math.atan2(d[0] * q.c - d[1] * q.s, -d[0] * q.s - d[1] * q.c); }
  // stand the station up at stop i
  move(i) {
    // walls: everything but the stops across the tunnel mouths, which only count on foot
    this.i = i; const q = this.stops[i]; this.g.position.set(q.x, 0, q.z); this.g.rotation.y = q.a; for (const [k, o] of Object.entries(this.signs)) o.visible = k === q.key; const keep = new Phys(), mk = b => { const [x, z] = this.to((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); return keep.add(x, z, b[2] - b[0], b[3] - b[1], q.a, b[4], b[5], b[6] || 'tube'); };
    this.still = C.solids.map(mk); this.walls = this.still.filter((_, j) => C.solids[j][0] < PX1 - .2 || C.solids[j][1] > -PL - .45 && C.solids[j][3] < PL + .45 && C.solids[j][3] - C.solids[j][1] > 1); this.phys.list = this.still; this.trainBoxes = this.carBoxes.map(b => { const c = mk(b); c.w = [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2]; return c; }); this.phys.all_ = null; this.lights.length = 0; for (const [x, y, z, e, r, g, b] of C.lights) { const [X, Z] = this.to(x, y); this.lights.push([X, z, Z, e * 1.1, r, g, b, 0]); } for (const c of CARS) for (const o of [-4, 0, 4]) { const l = [0, F + 1.9, 0, 26, 1, .93, .76, 0]; l.car = c + o; this.lights.push(l); }
    for (const p of this.wait_) { const [x, z] = this.to(p.u, p.w); p.pos.set(x, p.h, z); p.yaw = this.face(p.d); p.home.x = x; p.home.z = z; p.home.y = p.h; p.home.yaw = p.yaw; } this.place();
  }
  // everything that goes with the train
  place() {
    this.phys.list = this.riding ? this.walls : this.still; const here = this.state !== 'away'; this.train.position.z = -this.y; this.train.visible = here; const e = this.doors * this.doors * (3 - 2 * this.doors); for (const [l, z, o] of this.leaves) l.position.z = z - o * e * .70; const M = [];
    if (here) for (const c of this.trainBoxes) { if (c.tag === 'door' && this.doors > .55) continue; const [x, z] = this.to(c.w[0], c.w[1] + this.y); c.x = x; c.z = z; M.push(c); } this.phys.moving = M; this.phys.all_ = null;
    for (const p of this.aboard) { if (!here) { p.pos.y = -90; continue; } const [x, z] = this.to(p.u, p.w + this.y); p.pos.set(x, p.h, z); p.yaw = this.face(p.d); } for (const l of this.lights) if (l.car !== undefined) { const [x, z] = this.to(TX, l.car + this.y); l[0] = x; l[2] = z; l[3] = here ? 26 : 0; }
  }
  // the collision that counts here, or null for the street's own
  at(x, z, y) { if (this.inside && y < -.25) return this.phys; const [u, w] = this.from(x, z); return u > -.28 && u < 8.1 && Math.abs(w) < C.W + .02 && y < 2.6 ? this.phys : null; }
  inCar(u, y) { return u > TX - HW - .05 && u < TX + HW && Math.abs(y - this.y) < CARS[2] + HL; }
  // called before anyone moves, so you and the train go along together
  before(dt, me) {
    if (!this.inside || !me) return; const [u, y] = this.from(me.x, me.z), aboard = this.state !== 'away' && me.y > F - .3 && this.inCar(u, y); this.riding = aboard; let dy = 0;
    if (this.state === 'away') { const onTrack = u > PX1 && !aboard; if ((this.wait -= dt) <= 0 && u > PX0 - 9 && !onTrack) { this.state = 'in'; this.y = -190; this.v = 14; this.doors = 0; } }
    else if (this.state === 'in') { this.v = Math.min(14, Math.max(.35, Math.sqrt(2 * 1.05 * Math.max(0, -this.y)))); if (!aboard && u > PX1 && me.y < F - .2) this.v = 0; dy = Math.min(-this.y, this.v * dt); if (this.y > -48 && !this.squeal) { this.squeal = true; this.cues.push('stop'); } if (-this.y < .02) { dy = -this.y; this.state = 'stop'; this.v = 0; this.hold = aboard ? 11 : 14; this.say?.(aboard ? 'This is ' + this.stops[this.i].name : 'Mind the gap'); } }
    else if (this.state === 'stop') { this.hold -= dt; const mid = u > PX1 - .35 && u < TX - HW + .45 && this.doors > 0; if (this.hold < 1.4 && mid) this.hold = 1.4; const open = this.hold > 1.3; this.doors = clamp(this.doors + (open ? dt : -dt) / 1.1, 0, 1); if (this.hold <= 2.4 && !this.bell) { this.bell = 1; this.cues.push('pips'); } if (this.hold <= 0 && this.doors <= 0) { this.bell = 0; this.squeal = false; this.cues.push('go'); this.state = 'out'; this.v = 0; if (aboard) this.say?.('Next stop: ' + this.stops[(this.i + 1) % this.stops.length].name); } }
    else if (this.state === 'out') { this.v = Math.min(14, this.v + 1.0 * dt); dy = this.v * dt; if (this.y + dy > HALF) { if (aboard) { this.y += dy; const o = this.stops[this.i], nu = u, ny = y + dy - SPAN; this.y -= SPAN; dy = 0; this.move((this.i + 1) % this.stops.length); const n = this.stops[this.i], r = n.a - o.a, [x, z] = this.to(nu, ny), c = Math.cos(r), s = Math.sin(r), vx = me.vx, vz = me.vz; me.x = x; me.z = z; me.yaw = me.yaw + r; me.vx = vx * c + vz * s; me.vz = -vx * s + vz * c; this.state = 'in'; this.jumped = true; } else if (this.y > HALF + 26) { this.state = 'away'; this.wait = 9; } } }
    if (dy) { this.y += dy; if (aboard) { const q = this.stops[this.i]; me.x -= q.s * dy; me.z -= q.c * dy; } }
    this.place();
  }
  hear() { return this.inside ? { v: this.state === 'away' ? 0 : this.v / 14, d: this.riding ? 0 : Math.abs(this.y), riding: this.riding, cues: this.cues } : null; }
  leave() { this.inside = false; this.riding = false; this.low.visible = false; if (this.deep && this.cam) this.cam.layers.set(0); this.deep = false; this.state = 'away'; this.wait = 5; this.y = -190; this.doors = 0; for (const p of this.den.list) { p.out = true; p.visible = false; } if (this.base) this.light(0); this.place(); }
  light(k) { const [s, q, o] = this.base, A = AMBIENT, m = (v, a, b) => v.set(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k); m(A.uSide.value, s, [.10, .095, .08]); m(A.uUp.value, q, [.12, .115, .095]); A.uOwn.value = o + (1.1 - o) * k; this.k = k; }
  tick(dt, me, cam, camera, lights) {
    this.t += dt; this.cam = camera; const was = this.inside; if (me) { if (this.inside) { if (me.y > -.25) this.inside = false; } else if (me.y < -.3 && this.at(me.x, me.z, me.y)) this.inside = true; }
    for (let i = 0; i < this.stops.length; i++) this.kiosks[i].lid.visible = !(i === this.i && this.g.visible), this.kiosks[i].visible = Math.hypot(cam.x - this.stops[i].x, cam.z - this.stops[i].z) < 260;
    if (!this.inside) { let b = this.i, d = 1e9; this.stops.forEach((q, i) => { const e = Math.hypot(cam.x - q.x, cam.z - q.z); if (e < d) { d = e; b = i; } }); if (b !== this.i) this.move(b); this.g.visible = d < 45; }
    else this.g.visible = true;
    const [u] = this.from(cam.x, cam.z), on = this.inside; this.low.visible = on || this.g.visible && u > -9 && u < 9 && cam.y < 12;
    if (on !== was) { for (const p of this.den.list) { p.out = !on; p.visible = on; } if (!on) { this.left = true; if (camera) camera.layers.set(0); this.deep = false; this.state = 'away'; this.wait = 5; this.y = -190; this.place(); } else this.wait = Math.max(this.wait, 4); }
    const k = on ? clamp((u - 1.5) / 7, 0, 1) : 0; if (this.base && (k > 0 || this.k > 0)) this.light(k); if (!on) return;
    lights.length = 0; for (const l of this.lights) if (l[3] > 0 && Math.hypot(l[0] - cam.x, l[2] - cam.z) < 40) lights.push(l);
    const deep = u > 13.2; if (camera && deep !== this.deep) { this.deep = deep; camera.layers.set(deep ? 1 : 0); }
    this.holes.visible = u > PX0 - 4; this.den.update(dt, cam, me, []);
  }
  name() { const q = this.stops[this.i], n = this.stops[(this.i + 1) % this.stops.length], p = this.stops[(this.i + this.stops.length - 1) % this.stops.length]; return this.riding && Math.abs(this.y) > 40 ? (this.state === 'out' ? 'Next: ' + n.name : 'Next: ' + q.name) : q.name + ' station'; }
  mood(p) { this.base = p.amb ? [p.amb[0], p.amb[1], p.own ?? 1] : null; if (this.inside && this.base) this.light(this.k); }
}
