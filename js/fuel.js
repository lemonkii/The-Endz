// BRIMFUL, the petrol station on the corner of Abbey Street, and its shop, TANKS A LOT (from the user's petrol station video). The doors slide open and you walk in.
// Model and plan: tools/blender/build_fuel.py. Its walls and lights are part of the city's own plan; this file is what moves, and what is under cover.
import * as THREE from 'three';
import F from './data/fuel.js';

const P = Math.PI, D = P / 180;
export class Fuel {
  constructor(scene, kit, folk, all) {
    const [X, Z, A] = F.place, p = A * D, c = Math.cos(p), s = Math.sin(p); this.x = X; this.z = Z; this.k = 0;
    this.to = (x, y) => [X + x * c + y * s, Z + x * s - y * c]; this.from = (x, z) => [(x - X) * c + (z - Z) * s, (x - X) * s - (z - Z) * c]; this.yaw = a => a * D + P / 2 - p; // a: degrees, 0 along the street, 90 away from the road
    const g = this.g = new THREE.Group(); g.position.set(X, 0, Z); g.rotation.y = -p; g.name = 'fuel'; for (const [n, o] of Object.entries(kit.parts)) if (!n.startsWith('fox_')) g.add(o); scene.add(g); g.updateMatrixWorld(true);
    this.doors = [0, 1].map(i => { const o = kit.parts['fuel_door_' + i]; o.userData.moves = true; return [o, o.position.x, i ? 1 : -1]; }); this.inside = [kit.parts.fuel_in, kit.parts.fuel_ground_puddle, kit.parts.fuel_ground_paint].filter(Boolean);
    const put = (who, [x, y, a], pose, role, h = .05) => { const [px, pz] = this.to(x, y), q = folk.add(who, { x: px, z: pz, yaw: this.yaw(a), y: h, pose }); q.role = role; all.push(q); return q; };
    this.people = [put('check', F.keeper, 'stand', 'fuel'), put('puffer', F.shopper, 'pocket', 'shopper'), put('parka', F.waiter, 'phone')];
    const [fx, fz] = this.to(F.fox[0], F.fox[1]); this.seat = [fx, fz, this.yaw(-105)];
    const see = (x, y, tx, ty, pitch, h = .3) => { const [a, b] = this.to(x, y), [q, r] = this.to(tx, ty); const yaw = Math.atan2(-(q - a), -(r - b)); return { pos: [a, h + 1.32, b], yaw, pitch, fov: 62, walk: [a, b, h, yaw, pitch] }; }; this.see = see;
    this.ref = see(-13.6, 5.6, .5, 24, .06);
  }
  near(x, z, r) { return Math.abs(x - this.x) < r && Math.abs(z - this.z) < r; }
  // in the shop?
  indoors(x, z, y) { if (y > 2.7 || !this.near(x, z, 50)) return false; const [u, v] = this.from(x, z), [a, b, c, d] = F.room; return u > a && u < c && v > b && v < d; }
  // out of the rain?
  dry(x, z, y) { if (!this.near(x, z, 50)) return false; const [u, v] = this.from(x, z), [a, b, c, d, h] = F.canopy, q = F.block; return y < h && u > a && u < c && v > b && v < d || y < 12 && u > q[0] && u < q[2] && v > q[1] && v < q[3]; }
  on(x, z) { if (!this.near(x, z, 50)) return false; const [u, v] = this.from(x, z); return u > -15 && u < 19 && v > 7.5 && v < 36; }
  // the two dropped kerbs slope down to the road
  base(x, z) { if (!this.near(x, z, 24)) return; const [u, v] = this.from(x, z); for (const [a, y0, b, y1] of F.drops) if (u > a && u < b && v > y0 && v < y1) return -.08 + .13 * (v - y0) / (y1 - y0); }
  tick(dt, me, cam) {
    const d = Math.hypot(cam.x - this.x, cam.z - this.z); for (const o of this.inside) o.visible = d < 110; if (d > 120) return;
    const [X, Z] = this.to((F.door[0] + F.door[1]) / 2, F.door[2]), w = me && me.y < 2 && Math.hypot(me.x - X, me.z - Z) < 2.6 ? 1 : 0; if (this.k !== w) { this.k = w ? Math.min(1, this.k + dt * 2.2) : Math.max(0, this.k - dt * 1.1); const e = this.k * this.k * (3 - 2 * this.k); for (const [o, x, s] of this.doors) o.position.x = x + s * e * .88; }
  }
}
