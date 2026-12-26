// Shops you can walk into. From far off an open front on the street is a picture of a Blender room; as you come near, the wall opens up and the room itself
// (assets/london/rooms.glb) stands behind a real front with a door that swings. Nobody is ever moved: you just walk in, and out again.
import * as THREE from 'three';
import { Phys } from './builder.js';
import { HOLE, OPEN, holed, roomed, lampLit, litBy } from './assets.js';
import { LITE } from './device.js';
import { Nears } from './flow.js';
import { touch } from './life.js';
import ROOMS from './data/rooms.js';

const P = Math.PI, D = P / 180, FLOOR = .07, CEIL = 2.78;
const STAFF = { grocer: 'check', offy: 'polo', pound: 'tracky', dots: 'wrap', maureen: 'skirt', chips: 'polo', kebab: 'denim', barber: 'leather', fone: 'puffer', pub: 'leather', books: 'mac', cabs: 'parka', cash: 'parka', saffron: 'check', tailor: 'mac', records: 'hoodie', bistro: 'wrap', sarnie: 'check', brew: 'denim', firm: 'suit_a', bar: 'leather', pizza: 'polo', hotel: 'suit_b', boutique: 'wrap', bakery: 'skirt', sushi: 'navy', burger: 'tracky', chemist: 'mac', jewel: 'suit_c', gallery: 'jacket', curry: 'check', bikes: 'hoodie', super: 'polo', salon: 'velour', optic: 'mac', bank: 'suit_d', bookie: 'check', hardware: 'washed', charity: 'skirt', moto: 'leather', shoes: 'jacket', butcher: 'check', florist: 'wrap', estate: 'suit_b', gym: 'tracky', copy: 'hoodie', vape: 'hoodie' };
const HANDS = { grocer: ['check', 'denim', 'velour'], offy: ['polo', 'hoodie', 'leather'], pound: ['tracky', 'velour'], dots: ['wrap', 'check'], maureen: ['skirt', 'wrap', 'denim'], chips: ['polo', 'check', 'tracky'], kebab: ['denim', 'polo', 'tracky'], barber: ['leather', 'denim', 'polo'], fone: ['puffer', 'hoodie', 'tracky'], pub: ['leather', 'check', 'velour'], books: ['mac', 'denim', 'skirt'], cabs: ['parka', 'puffer', 'leather'], cash: ['parka', 'polo'], saffron: ['check', 'velour', 'denim'], tailor: ['mac', 'skirt', 'velour'], records: ['hoodie', 'leather', 'check'], bistro: ['wrap', 'skirt', 'denim'], sarnie: ['check', 'polo', 'hoodie'], brew: ['denim', 'check', 'hoodie'], firm: ['suit_a', 'suit_c', 'navy'], bar: ['leather', 'check', 'wrap'], pizza: ['polo', 'check', 'denim'], hotel: ['suit_b', 'suit_d', 'skirt'], boutique: ['wrap', 'skirt', 'jacket'], bakery: ['skirt', 'check', 'wrap'], sushi: ['navy', 'polo', 'denim'], burger: ['tracky', 'hoodie', 'polo'], chemist: ['mac', 'check', 'skirt'], jewel: ['suit_c', 'suit_a', 'skirt'], gallery: ['jacket', 'mac', 'wrap'], curry: ['check', 'navy', 'velour'], bikes: ['hoodie', 'washed', 'denim'], super: ['polo', 'tracky', 'check'], salon: ['velour', 'skirt', 'wrap'], optic: ['mac', 'suit_d', 'skirt'], bank: ['suit_d', 'suit_b', 'skirt'], bookie: ['check', 'leather', 'tracky'], hardware: ['washed', 'check', 'parka'], charity: ['skirt', 'mac', 'check'], moto: ['leather', 'bomber', 'washed'], shoes: ['jacket', 'mac', 'skirt'], butcher: ['check', 'polo', 'washed'], florist: ['wrap', 'skirt', 'denim'], estate: ['suit_b', 'suit_d', 'navy'], gym: ['tracky', 'trackie', 'hoodie'], copy: ['hoodie', 'check', 'polo'], vape: ['hoodie', 'puffer', 'tracky'] }; // who may stand behind the till; the same shop always has the same face
const GUEST = ['denim', 'velour', 'mac', 'puffer', 'polo', 'wrap', 'leather'];

// ---- the estate's shops are built where they stand: walls with a gap for the door, shelves and counters to walk round, doors that swing open for you. Axes: the estate's own
export function shopBoxes(shops, put) {
  const box = (x0, z0, x1, z1, y0, y1) => put((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, 0, y0, y1);
  for (const s of Object.values(shops)) { const [x0, z0, x1, z1] = s.box; box(x1, z0 - .03, 10.36, z1 + .03, 0, 10.6); box(x0, z0 - .03, x1, z1 + .03, CEIL + .05, 10.6); box(x0, z0 - .04, x1, z0 + .02, 0, 3); box(x0, z1 - .02, x1, z1 + .04, 0, 3); for (const [a, b, c, d, y0, y1] of s.solids) box(a, b, c, d, y0, y1); }
}
export const inShop = (shops, x, z) => { for (const s of Object.values(shops)) { const b = s.box; if (x > b[0] && x < b[2] && z > b[1] && z < b[3]) return true; } return false; };
export function shopDoors(shops, parts) { // returns tick(dt, x, z): each leaf opens inwards as you come near, and shuts behind you
  const L = []; for (const [k, s] of Object.entries(shops)) s.leaves.forEach((side, j) => { const o = parts[`door_${k}_${j}`]; if (o) L.push({ o, side, x: s.door[0], z: s.door[1], a: 0, q: o.quaternion.clone() }); });
  const t = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  return (dt, x, z) => { for (const l of L) { const w = Math.hypot(x - l.x, z - l.z) < 2.3 ? 1 : 0; if (l.a === w) continue; l.a = w ? Math.min(1, l.a + dt * 2.6) : Math.max(0, l.a - dt * 1.3); const e = l.a * l.a * (3 - 2 * l.a); l.o.quaternion.copy(l.q).multiply(t.setFromAxisAngle(up, l.side * e * 82 * D)); } };
}
export function shopStaff(shops, add) { let n = 0; for (const [k, s] of Object.entries(shops)) { const p = add(STAFF[k], ...s.keeper), g = n++ % 2 === 0 && s.guest ? add(GUEST[n % GUEST.length], ...s.guest) : null; if (p) p.role = k; if (g) g.role = 'shopper'; } }

// people who stand about do it beside a shop door, not in it
export function clearDoors(idle, rooms, phys) {
  const doors = rooms.map(([x, z, a, w, , k]) => { const R = ROOMS[k], u = (R.dx + R.dw / 2) * w / R.W; return [x + u * Math.cos(a), z - u * Math.sin(a), Math.cos(a), -Math.sin(a), u < w / 2 ? 1 : -1]; }), by = (x, z) => doors.find(d => Math.hypot(x - d[0], z - d[1]) < 1.5), p = { x: 0, z: 0 };
  return idle.map(([x, z, ...q]) => { const d = by(x, z); if (!d) return [x, z, ...q]; const t = (x - d[0]) * d[2] + (z - d[1]) * d[3]; for (const e of [d[4], -d[4]]) { const X = x + d[2] * (e * 1.7 - t), Z = z + d[3] * (e * 1.7 - t); p.x = X; p.z = Z; phys.resolve(p, .3, .05, 1.8); if (!by(X, Z) && Math.hypot(p.x - X, p.z - Z) < .02) return [X, Z, ...q]; } return null; }).filter(Boolean);
}

// ---- street shops. list: [x, z, angle, width, depth, kind], x z = the left end of the front as you look at it
const NEAR = LITE ? 24 : 38, FAR = NEAR + 5, MOST = OPEN; // metres from the door at which a room is stood up and taken away again; how many at a time
class Walls { // the street's own walls everywhere, except in the open rooms and their doorways
  constructor(out) { this.out = out; this.rooms = []; }
  open(s) { if (!s.walls) { const p = s.walls = new Phys(), R = s.R, add = (x0, y0, x1, y1, z0, z1) => { const [x, z] = s.to((x0 + x1) / 2, (y0 + y1) / 2); p.add(x, z, (x1 - x0) * s.sx, (y1 - y0) * s.sy, s.a, z0, z1, 'room'); }; p.base = () => FLOOR; for (const c of new Set([...this.out.near(s.dx, s.dz), ...this.out.near(...s.to(R.dx, -1.5)), ...this.out.near(...s.to(R.dx + R.dw, -1.5))])) if (c.hw < 1.3 && c.hd < 1.3 && c.y0 < 1.5) { const [u, v] = s.from(c.x, c.z); if (v < -.1 && v > -3 && u > -2 && u < R.W + 2) p.add(c.x, c.z, c.hw * 2, c.hd * 2, c.r, c.y0, c.y1, c.tag); } // posts and bins outside the door still count in the doorway
      add(-1, -.1, 0, R.D + 1, -1, 4); add(R.W, -.1, R.W + 1, R.D + 1, -1, 4); add(-1, R.D, R.W + 1, R.D + 1, -1, 4); add(-1, -.6, R.W + 1, R.D + 1, CEIL + FLOOR, 4); for (const [a, b, c, d, z0, z1] of R.solids) add(a, b, c, d, z0 + .05, z1 + .05); } this.rooms.push(s); }
  shut(s) { this.rooms = this.rooms.filter(r => r !== s); }
  at(x, z, y = 0) { const t = this.tube?.at(x, z, y); if (t) return t; const c = this.club?.at(x, z, y); if (c) return c; if (y < 2.6 && y > -.6) for (const s of this.rooms) { const [u, v] = s.from(x, z), R = s.R; if (v > -.02 ? u > -.02 && u < R.W + .02 && v < R.D + .1 : v > -.62 && u > R.dx - .06 && u < R.dx + R.dw + .06) return s.walls; } return this.out; }
  near(x, z) { return this.at(x, z).near(x, z); } local(c, x, z) { return this.out.local(c, x, z); }
  ground(x, z, f, s) { return this.at(x, z, f).ground(x, z, f, s); } ceiling(x, z, f) { return this.at(x, z, f).ceiling(x, z, f); }
  resolve(p, ...a) {
    const w = this.at(p.x, p.z, a[1]), s = this.rooms.find(q => q.walls === w), x = p.x, z = p.z; if (s) a[2] = Math.min(a[2], CEIL + FLOOR); /* a head against the ceiling stops going up; it is not pushed sideways out of the whole ceiling */ const out = w.resolve(p, ...a); if (!s) return out;
    // somebody wedged between a counter and the wall must not be squeezed out through the wall: the nearest free bit of floor in the same room instead
    const R = s.R, ru = a[0] / s.sx, rv = a[0] / s.sy, [u0, v0] = s.from(x, z), [u1, v1] = s.from(p.x, p.z), bad = u1 < ru - .05 || u1 > R.W - ru + .05 || v1 > R.D - rv + .05 || v1 < -.05 && (u1 < R.dx - .1 || u1 > R.dx + R.dw + .1); if (v0 < rv || !bad) return out;
    const q = { x: 0, z: 0 }, U = Math.max(ru, Math.min(R.W - ru, u0)), V = Math.max(rv, Math.min(R.D - rv, v0));
    for (let d = 0; d < 2.6; d += .1) for (let k = 0; k < (d ? 16 : 1); k++) { const u = U + Math.cos(k * P / 8) * d / s.sx, v = V + Math.sin(k * P / 8) * d; if (u < ru - .001 || u > R.W - ru + .001 || v < rv - .001 || v > R.D - rv + .001) continue; const [X, Z] = s.to(u, v); q.x = X; q.z = Z; w.resolve(q, ...a); if (Math.hypot(q.x - X, q.z - Z) < .01) { p.x = X; p.z = Z; return out; } }
    [p.x, p.z] = s.to(U, V); return out;
  } solidAt(x, y, z) { return this.at(x, z, y).solidAt(x, y, z); }
}
export class Shops {
  constructor(scene, kit, list, phys, lights, crowd, all) { // kind = the name over the door (grocer, grocer2...): each has a room of its own
    this.scene = scene; this.lights = lights; this.crowd = crowd; this.all = all; this.phys = phys; this.in = null; this.on = []; this.world = null; this.folk = []; this.shell = new Walls(phys); this.near = new Nears(); this.wait = 0; this.held = null; this.list = []; this.load('', list);
    const light = litBy(lights, 2.1, .045); this.rooms = {}; for (const [k, R] of Object.entries(ROOMS)) { const g = new THREE.Group(), q = new THREE.Group(), outer = new THREE.Group(); q.position.x = -R.n * 20; g.add(q); q.add(outer); const doors = [], at = new THREE.Vector4(), size = new THREE.Vector2(); for (const [n, o] of Object.entries(kit.parts)) { if (n === 'room_' + k) { o.traverse(m => { if (m.isMesh) m.material = roomed(m.material, at, size); }); q.add(o); } else if (n === 'front_' + k || n.startsWith('door_' + k + '_')) { o.traverse(m => { if (m.isMesh) m.material = lampLit(m.material); }); outer.add(o); if (n[0] === 'd') doors.push([o, 2 * Math.atan2(o.quaternion.y, o.quaternion.w)]); } } // Blender leaves the doors standing open
      g.visible = false; g.name = 'inside_' + k; scene.add(g); this.rooms[k] = { g, doors, at, size, swing: 0, relight: light(outer) }; }
    this.maps = new Set(); for (const o of Object.values(kit.parts)) o.traverse(m => { const t = m.isMesh && m.material.uniforms?.map?.value; if (t) this.maps.add(t); }); this.maps = [...this.maps];
  }
  load(t, list) { const N = this.near.part(t); this.list.push(...list.map(([x, z, a, w, d, kind]) => { const R = ROOMS[kind], c = Math.cos(a), n = Math.sin(a), sx = w / R.W, sy = (d || 4.25) / 4.25, s = { x, z, a, w, kind, R, sx, sy, to: (u, v) => [x + u * sx * c - v * sy * n, z - u * sx * n - v * sy * c], from: (X, Z) => [((X - x) * c - (Z - z) * n) / sx, (-(X - x) * n - (Z - z) * c) / sy], into: (vx, vz) => -vx * n - vz * c }; [s.dx, s.dz] = s.to(R.dx + R.dw / 2, 0); s.tile = t; N.add(s.dx, s.dz, s); return s; })); }
  unload(t) { for (const s of [...this.on]) if (s.tile === t) this.leave(s); this.near.drop(t); this.list = this.list.filter(s => s.tile !== t); if (this.held?.tile === t) this.held = null; }
  // the map's own walls come and go with the tiles
  wall(m, on) { if (!this.still) return; if (on) { const q = this.still_(m); if (q) this.still.push(q); } else this.gone = true; for (const s of this.on) s.hits = null; this.stale = true; }
  clash(a, b) { if (a.kind === b.kind) return true; const box = s => { const [x, z] = s.to(s.R.W / 2, 2.12); return { x, z, yaw: s.a, w: s.w - .3, l: 4.25 * s.sy - .3 }; }; return touch(box(a), box(b)) > 0; } // one of each name, and two shops on a corner take turns: their rooms share the same space
  person(name, s, q) { let p = this.folk.find(f => f.name === name && !f.busy); if (!p) { p = this.crowd.add(name, { x: 0, z: 0, yaw: 0, y: -60 }); this.folk.push(p); if (!this.all.includes(p)) this.all.push(p); } const [x, z] = s.to(q[0], q[1]); p.busy = true; p.pose = q[3]; p.home = { x, z, y: FLOOR, yaw: q[2] * D + P / 2 + s.a, pose: q[3] }; p.out = false; this.crowd.reset(p); return p; }
  // the room is stood up behind the front, and the picture of it cut away
  enter(s) {
    if (this.on.includes(s)) return; const r = this.rooms[s.kind], g = r.g, R = s.R; if (this.on.length >= MOST) this.leave(this.on[0] === this.in ? this.on[1] : this.on[0]); g.position.set(s.x, .05, s.z); g.rotation.y = s.a; g.scale.set(s.sx, 1, s.sy); g.visible = true; g.updateMatrixWorld(true); r.at.set(s.x, s.z, Math.cos(s.a), Math.sin(s.a)); r.size.set(s.w, R.D * s.sy); this.on.push(s); this.shell.open(s); r.swing = 0; this.turn(r); r.relight();
    const H = HANDS[s.kind.replace(/[2-9]$/, '')], who = H[(Math.abs(s.x * 3 + s.z) | 0) % H.length], G = GUEST.filter(n => n !== who); s.folk = [this.person(who, s, R.keeper)]; if (R.guest && (Math.abs(s.x * 7 + s.z * 3) | 0) % 3) s.folk.push(this.person(G[(Math.abs(s.x + s.z) | 0) % G.length], s, R.guest)); s.folk.forEach((p, i) => { p.role = i ? 'shopper' : s.kind.replace(/[2-9]$/, ''); p.talk = p.was = null; p.turned = 0; }); this.cut(); this.light();
  }
  leave(s) { // no name: every one of them
    for (const q of s ? [s] : [...this.on]) { this.on = this.on.filter(r => r !== q); this.rooms[q.kind].g.visible = false; this.shell.shut(q); for (const p of q.folk || []) { p.busy = false; p.home.y = -60; p.pos.y = -60; p.out = true; } if (this.in === q) this.in = null; } this.cut(); this.light();
  }
  // everything built that never moves, with the space it takes up: worked out once
  still_(o) { if (!(o.isMesh && !o.isSkinnedMesh && !o.isInstancedMesh && o.geometry?.attributes.position && !Array.isArray(o.material))) return null; const m = holed(o.material); if (m === o.material) return null; if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); return [o, o.material, m, new THREE.Box3().copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld)]; }
  fixed() { if (this.still) { if (this.gone) { this.gone = false; this.still = this.still.filter(q => q[0].parent); } return this.still; } const v = new Set(Object.values(this.rooms).map(r => r.g)), L = this.still = []; this.gone = false; this.scene.updateMatrixWorld(); const go = o => { if (v.has(o) || o.userData.moves || o.name === 'club') return; const q = this.still_(o); if (q) L.push(q); for (const c of o.children) go(c); }; go(this.scene); return L; }
  cut() { // only what stands where a room goes wears the cut-out shader
    const L = this.fixed(), want = new Set(); this.stale = false; this.on.forEach(s => { if (!s.hits) { const B = new THREE.Box3(), v = new THREE.Vector3(); for (const [u, w] of [[-.5, -.5], [s.R.W + .5, -.5], [-.5, 4.8], [s.R.W + .5, 4.8]]) { const [x, z] = s.to(u, w); B.expandByPoint(v.set(x, -.5, z)); B.expandByPoint(v.set(x, 3, z)); } s.hits = L.filter(q => q[3].intersectsBox(B)); } for (const q of s.hits) want.add(q); });
    for (const q of this.worn || []) if (!want.has(q)) q[0].material = q[1]; for (const q of want) q[0].material = q[2]; this.worn = want; for (let i = 0; i < OPEN; i++) { const s = this.on[i]; if (s) { HOLE.value[i].set(s.x, s.z, Math.cos(s.a), Math.sin(s.a)); HOLE.size[i].set(s.w, 4.25 * s.sy, 1); } else HOLE.size[i].z = 0; }
  }
  // get the cut-out shader and the rooms' pictures onto the graphics card a little at a time, so nothing jumps when the first room opens
  warm(renderer, camera) { if (!renderer || this.ready) return; if (!this.made) { this.made = true; const g = new THREE.Group(), seen = new Set(); for (const [o, , m] of this.fixed()) if (!seen.has(m)) { seen.add(m); g.add(new THREE.Mesh(o.geometry, m)); } for (const r of Object.values(this.rooms)) r.g.traverse(o => { if (o.isMesh && !seen.has(o.material)) { seen.add(o.material); g.add(new THREE.Mesh(o.geometry, o.material)); } }); renderer.compile(g, camera, this.scene); return; } const t = this.maps.pop(); if (t) renderer.initTexture(t); else this.ready = true; }
  light() { const L = this.lights; for (let i = L.length - 1; i >= 0; i--) if (L[i].room) L.splice(i, 1); for (const s of this.on) for (const [x, y, z, e, r, g, b] of s.R.lights) { const [X, Z] = s.to(x, y), l = [X, z + .05, Z, e * 2, r, g, b, 0]; l.room = true; L.push(l); } for (const s of this.on) this.rooms[s.kind].relight(); }
  turn(r) { const e = r.swing * r.swing * (3 - 2 * r.swing); for (const [o, a] of r.doors) o.rotation.set(0, a * e, 0); }
  tick(dt, me, cam) {
    if (this.world && this.world.phys !== this.shell) this.world.phys = this.shell; const c = cam || me; if (!c) return;
    if (this.stale && this.on.length) this.cut(); if (this.held) { if (Math.hypot(c.x - this.held.dx, c.z - this.held.dz) > FAR) this.held = null; } // tests can hold one shop open
    for (const s of [...this.on]) if (s !== this.held && Math.hypot(c.x - s.dx, c.z - s.dz) > FAR) this.leave(s);
    if ((this.wait -= dt) <= 0) { this.wait = .05; const L = []; for (const s of this.near.in(c.x, c.z, NEAR)) { const d = Math.hypot(c.x - s.dx, c.z - s.dz); if (d < NEAR && s.from(c.x, c.z)[1] < s.R.D + .5) L.push([s === this.in ? -9 : s === this.held ? -8 : d - (this.on.includes(s) ? .8 : 0), s]); } L.sort((a, b) => a[0] - b[0]); const best = []; for (const [, s] of L) if (best.length < MOST && !best.some(q => this.clash(q, s))) best.push(s); // the nearest few that can stand open together
      const add = best.find(s => !this.on.includes(s)); if (add) { for (const q of [...this.on]) if (q !== this.in && !best.includes(q) && (this.clash(q, add) || this.on.length >= MOST)) this.leave(q); if (this.on.length < MOST && !this.on.some(q => this.clash(q, add))) this.enter(add); } } // one at a time, so no single frame has much to do
    let inn = null; for (const s of this.on) { const r = this.rooms[s.kind], d = me ? Math.hypot(me.x - s.dx, me.z - s.dz) : 9, w = d < 2.4 && me.y < 2 && me.y > -.6 ? 1 : 0; if (r.swing !== w) { r.swing = w ? Math.min(1, r.swing + dt * 3) : Math.max(0, r.swing - dt * 1.3); this.turn(r); } if (me && me.y < 2 && me.y > -.6) { const [u, v] = s.from(me.x, me.z); if (v > .1 && v < s.R.D + .1 && u > -.05 && u < s.R.W + .05) inn = s; } } this.in = inn;
  }
}
