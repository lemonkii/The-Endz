// Foxes. They come out when the lamps do: trot along the pavements, stop to look at you, and are off if you get too close. One sits outside the petrol station.
// Model: tools/blender/build_fuel.py, in pieces that each turn about their own joint. Faces +Z at yaw 0.
import * as THREE from 'three';
import { lampLit, litBy } from './assets.js';
import { LITE } from './device.js';

const TAU = Math.PI * 2, wrap = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI, LEGS = ['fl', 'fr', 'bl', 'br'], clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export class Foxes {
  // people: the crowd whose footpaths they use; home: where one of them likes to sit [x, z, yaw]
  constructor(scene, kit, lights, phys, people, home) {
    this.phys = phys; this.people = people; this.on = true; this.list = []; const light = litBy(lights, 1.5, .02), at = {}; for (const [n, o] of Object.entries(kit.parts)) if (n.startsWith('fox_')) at[n.slice(4)] = o.position.clone();
    const make = seat => { const g = new THREE.Group(), body = new THREE.Group(), j = {}; g.name = 'fox'; g.userData.moves = true; g.add(body); body.position.copy(at.body); const part = (n, up, from) => { const o = kit.parts['fox_' + n].clone(); o.traverse(m => { if (m.isMesh) m.material = lampLit(m.material); }); o.position.copy(at[n]).sub(from); up.add(o); return j[n] = o; };
      const b = kit.parts.fox_body.clone(); b.traverse(m => { if (m.isMesh) m.material = lampLit(m.material); }); b.position.set(0, 0, 0); body.add(b); part('head', body, at.body); part('tail', body, at.body); for (const l of LEGS) { part(l + '_a', body, at.body); part(l + '_b', j[l + '_a'], at[l + '_a']); }
      scene.add(g); const f = { g, body, j, seat, pos: g.position, yaw: 0, mode: 'out', ph: Math.random() * 6, t: 0, sp: 0, sit: 0, look: 0, relight: light(g) }; this.out(f); this.list.push(f); };
    make(home); for (let i = 0; i < (LITE ? 1 : 2); i++) make(null);
  }
  out(f) { f.mode = 'out'; f.g.visible = false; f.pos.y = -60; f.t = f.seat ? 0 : 3 + Math.random() * 9; f.sp = 0; }
  put(f, x, z, yaw, mode) { f.pos.set(x, this.phys.ground(x, z, .4), z); f.yaw = yaw; f.mode = mode; f.t = 0; f.sp = mode === 'trot' ? 1.5 : 0; f.sit = mode === 'sit' ? 1 : 0; f.g.visible = true; f.n = 0; }
  // which way is open, and best away from you
  clearest(f, from) { let best = f.yaw + Math.PI, m = -1e9; const p = { x: 0, z: 0 }; for (let i = 0; i < 16; i++) { const a = from + i * TAU / 16, s = Math.sin(a), c = Math.cos(a); let d = 0; for (; d < 9; d += .6) { const x = f.pos.x + s * (d + .6), z = f.pos.z + c * (d + .6); p.x = x; p.z = z; this.phys.resolve(p, .2, f.pos.y + .75, f.pos.y + 1.1); if (Math.hypot(p.x - x, p.z - z) > .05 || this.phys.ground(x, z, f.pos.y + .8) < f.pos.y - .6 || this.avoid?.(x, z, f.pos.y)) break; } const v = d + 4 * Math.cos(a - from); if (v > m) { m = v; best = a; } } return best; }
  // for the saved view and for tests: one fox trotting across at this spot
  show(x, z, yaw, path) { const f = this.list[1]; this.put(f, x, z, yaw, 'trot'); f.walk = path || null; f.s = .3; f.dir = 1; f.stop = path ? 1.1 : 2.4; }
  tick(dt, cam, me, ahead) { // ahead: [x, z] the way the camera looks
    const o = this.o ||= {}, p = this.p ||= { x: 0, z: 0 }; dt = Math.min(dt, .1);
    for (const f of this.list) {
      const cx = f.pos.x - cam.x, cz = f.pos.z - cam.z, dc = Math.hypot(cx, cz), seen = dc < 1 || (cx * ahead[0] + cz * ahead[1]) / dc > .3;
      if (f.mode === 'out') { if (!this.on) continue; if (f.seat) { const d = Math.hypot(f.seat[0] - cam.x, f.seat[1] - cam.z); if (d < 130 && d > (f.fled ? 48 : 0)) { f.fled = false; this.put(f, ...f.seat, 'sit'); } continue; }
        if ((f.t -= dt) > 0) continue; f.t = 2; const c = []; for (const s of this.people.spots.in(cam.x, cam.z, 62)) { const dx = s.x - cam.x, dz = s.z - cam.z, d = Math.hypot(dx, dz); if (d > 24 && d < 62 && (dx * ahead[0] + dz * ahead[1]) / d < .2) c.push(s); } if (!c.length) continue;
        const s = c[Math.random() * c.length | 0]; f.walk = s.p; f.s = s.s; s.p.at(s.s, o); f.dir = Math.sin(o.a) * (cam.x - s.x) + Math.cos(o.a) * (cam.z - s.z) > 0 ? 1 : -1; f.stop = 6 + Math.random() * 14; this.put(f, s.x, s.z, o.a + (f.dir < 0 ? Math.PI : 0), 'trot'); continue; }
      if (!this.on && !seen || dc > (f.seat ? 150 : 85)) { this.out(f); continue; }
      f.t += dt; const mx = me ? me.x - f.pos.x : 99, mz = me ? me.z - f.pos.z : 99, md = Math.hypot(mx, mz), same = me && Math.abs(me.y - f.pos.y) < 2.5; let want = 0, turn = null, look = 0;
      if (same && md < (f.mode === 'sit' ? 2.8 : 3.6) && f.mode !== 'run') { f.mode = 'run'; f.t = 0; f.away = Math.atan2(-mx, -mz) + (Math.random() - .5) * .7; f.fled = true; f.stuck = 0; }
      if (f.mode === 'sit') { if (same && md < 16) look = wrap(Math.atan2(mx, mz) - f.yaw); else look = Math.sin(f.t * .35) * Math.max(0, Math.sin(f.t * .13)) * 1.1; }
      else if (f.mode === 'look') { look = wrap(Math.atan2(mx, mz) - f.yaw); if (Math.abs(look) > 1.2) turn = f.yaw + look * .6; if (f.t > f.hold) { f.mode = 'trot'; f.t = 0; f.stop = 9 + Math.random() * 16; } }
      else if (f.mode === 'run') { want = 6.2; turn = f.away; if (f.t > 5 && (!seen || dc > 45)) { this.out(f); continue; } if (f.t > 9 && md > 14) { f.mode = 'trot'; f.t = 0; f.stop = 20; f.walk = null; } }
      else { want = 1.55; if (f.walk) { f.s += f.dir * f.sp * dt; if (f.s < .3 || f.s > f.walk.len - .3) { if (!seen || dc > 30) { this.out(f); continue; } f.dir = -f.dir; f.s = clamp(f.s, .3, f.walk.len - .3); } f.walk.at(clamp(f.s + f.dir * 1.2, 0, f.walk.len), o); const X = o.x - Math.cos(o.a) * .5, Z = o.z + Math.sin(o.a) * .5; turn = Math.atan2(X - f.pos.x, Z - f.pos.z); } if (f.t > f.stop && same && md < 28 && md > 4) { f.mode = 'look'; f.t = 0; f.hold = 2.5 + Math.random() * 3; } }
      if (turn !== null) f.yaw += clamp(wrap(turn - f.yaw), -dt * 5, dt * 5); f.sp += clamp(want - f.sp, -dt * 9, dt * 9);
      if (f.sp > .02) { const sx = Math.sin(f.yaw) * f.sp * dt, sz = Math.cos(f.yaw) * f.sp * dt, x0 = f.pos.x, z0 = f.pos.z; p.x = x0 + sx; p.z = z0 + sz; const hop = f.mode === 'run' ? .75 : .25; this.phys.resolve(p, .2, f.pos.y + hop, f.pos.y + hop + .35); const g = this.phys.ground(p.x, p.z, f.pos.y + (hop > .5 ? .8 : .4)), hit = Math.hypot(p.x - x0, p.z - z0) < f.sp * dt * .35 || Math.abs(g - f.pos.y) > (hop > .5 ? 1.1 : .5) || this.avoid?.(p.x, p.z, f.pos.y); if (!hit) { f.pos.x = p.x; f.pos.z = p.z; f.pos.y += (g - f.pos.y) * Math.min(1, dt * 14); f.stuck = 0; } else { f.stuck = (f.stuck || 0) + dt; if (f.mode === 'run') { if (f.stuck < .3 && f.turned > f.t - .3) continue; f.turned = f.t; f.away = this.clearest(f, me ? Math.atan2(-mx, -mz) : f.yaw); f.sp *= .5; } else if (f.stuck > .8) { if (!seen || dc > 25) { this.out(f); continue; } f.dir = -(f.dir || 1); f.walk ||= null; f.yaw += Math.PI * .7; f.stuck = 0; } } }
      f.sit += clamp((f.mode === 'sit' ? 1 : 0) - f.sit, -dt * 5, dt * 2); f.look += clamp(clamp(look, -1.25, 1.25) - f.look, -dt * 4, dt * 4); this.pose(f, dt); f.relight();
    }
  }
  pose(f, dt) {
    const { j, body } = f, run = clamp((f.sp - 2) / 3, 0, 1), go = clamp(f.sp / 1.2, 0, 1), s = f.sit * f.sit * (3 - 2 * f.sit), mix = (a, b) => a + (b - a) * s; f.ph += dt * (f.sp * (run ? 3.4 : 5.4)); f.n = (f.n || 0) + dt; f.g.rotation.y = f.yaw; const PH = .70 * s, gal = run * Math.sin(f.ph) * .10;
    body.position.y = mix(.36 + Math.abs(Math.sin(f.ph)) * .014 * go + run * Math.sin(f.ph) * .03, .24) + Math.sin(f.n * 1.7) * .002; body.position.z = 0; body.rotation.x = -PH + gal;
    LEGS.forEach((l, i) => { const back = i > 1, d = (i === 0 || i === 3 ? 0 : Math.PI), q = f.ph + d * (1 - run) + run * (back ? 2.4 : 0) + run * (i % 2) * .5, sw = Math.sin(q) * (.42 + run * .45) * go, up = Math.max(0, Math.cos(q)) * (.75 + run * .6) * go; if (back) { j[l + '_a'].rotation.x = mix(-sw, -1.40 + PH); j[l + '_b'].rotation.x = mix(up, 2.43); } else { j[l + '_a'].rotation.x = mix(-sw, PH); j[l + '_b'].rotation.x = mix(up, 0); } });
    j.tail.rotation.set(mix(.10 + run * .28 + Math.sin(f.ph * 2) * .05 * go, PH + .36), mix(Math.sin(f.n * 1.3) * .08, .75 + Math.sin(f.n * .8) * .06), 0);
    j.head.rotation.set(PH - gal + (f.mode === 'trot' ? .10 : -.06), f.look, 0, 'YXZ');
  }
}
