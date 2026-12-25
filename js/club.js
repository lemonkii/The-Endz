// Basement Nine, the club under the high street (video shot M). The door is open and a real staircase goes down: nobody is ever moved.
// Model and plan: tools/blender/build_club.py. Axes of the plan: u into the building from the door, v along the street, y up.
import * as THREE from 'three';
import { Phys } from './builder.js';
import { AMBIENT } from './assets.js';
import { Crowd, BEAT } from './life.js';
import { LITE } from './device.js';
import C from './data/club.js';

const P = Math.PI, D = P / 180, F = C.F, [R0, V0, R1, V1] = C.room, BPM = 132;
const FLOORS = ['trackie', 'halter', 'denim', 'velour', 'hoodie', 'boots', 'polo', 'skirt', 'jacket', 'puffer', 'wrap', 'washed', 'bomber', 'leather', 'silver', 'check'];
const COLS = [[1, .10, .12], [.16, .30, 1], [1, .12, .70], [1, .58, .16], [.10, .85, .95]];
const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// the stairs as a smooth slope, so the view does not bump on every step
const fall = u => u <= C.U0 ? .055 : u >= C.U1 ? F : .055 + (F - .055) * (u - C.U0) / (C.U1 - C.U0);

export class Club {
  // T: where the high street stands on the map (shots.js); all: everyone the player can meet
  constructor(scene, kit, people, T, all, player) {
    const [ox, oz] = T.to(10, 206.84), cs = Math.cos(T.p), sn = Math.sin(T.p); this.x = ox; this.z = oz; this.p = T.p; this.k = 0; this.t = 0; this.on = false; this.deep = false; this.base = null;
    this.to = (u, v) => [ox + u * cs + v * sn, oz + u * sn - v * cs]; this.from = (x, z) => { const a = x - ox, b = z - oz; return [a * cs + b * sn, a * sn - b * cs]; };
    // ---- walls, floors and everything you can bump into
    const ph = this.phys = new Phys(); for (const [a, b, c, d, y0, y1] of C.solids) { const [x, z] = this.to((a + c) / 2, (b + d) / 2); ph.add(x, z, c - a, d - b, -T.p, y0, y1, 'club'); } ph.base = (x, z) => { const [u, v] = this.from(x, z); return v > -.9 ? fall(u) : F; };
    // ---- the model: its light is its own, whatever the time of day upstairs
    const g = this.g = new THREE.Group(); g.position.set(ox, 0, oz); g.rotation.y = -T.p; g.name = 'club'; const U = this.U = { uSide: { value: new THREE.Vector3(.02, .014, .02) }, uUp: { value: new THREE.Vector3(.02, .014, .02) }, uOwn: { value: 1.25 }, uAdd: { value: new THREE.Vector3() }, uKey: { value: new THREE.Vector3() }, uKeyDir: { value: new THREE.Vector3(0, 1, 0) }, fogColor: { value: new THREE.Color(.05, .008, .03) }, fogNear: { value: 5 }, fogFar: { value: 60 } };
    const still = { ...U, uAdd: { value: new THREE.Vector3() }, uKey: { value: new THREE.Vector3() } }, seen = new Map();
    for (const [n, o] of Object.entries(kit.parts)) { o.traverse(m => { if (!m.isMesh) return; const key = n + m.material.name; if (!seen.has(key)) { const c = m.material.clone(); c.uniforms = { ...m.material.uniforms, ...(n === 'club_room' ? U : still) }; c.fog = false; seen.set(key, c); } m.material = seen.get(key); }); g.add(o); }
    scene.add(g); this.room = kit.parts.club_room; this.room.visible = false;
    // ---- lamps on the truss: a soft beam each, and the patch it throws on the floor
    const cone = new THREE.CylinderGeometry(.07, .62, 1, LITE ? 10 : 16, 1, true); cone.translate(0, -.5, 0); const disc = new THREE.CircleGeometry(.95, 20); disc.rotateX(-P / 2);
    const lamp = frag => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { uC: { value: new THREE.Vector3() } }, vertexShader: 'varying vec2 vUv; varying vec3 vN; varying vec3 vE; varying float vD; void main(){ vUv = uv; vec4 m = modelViewMatrix * vec4(position, 1.0); vD = length(m.xyz); vE = normalize(-m.xyz); vN = normalize(normalMatrix * normal); gl_Position = projectionMatrix * m; }', fragmentShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vE; varying float vD; uniform vec3 uC; void main(){ ${frag} gl_FragColor = vec4(uC * a, 1.0); }` });
    this.beams = C.heads.map(([u, v, y], i) => { const b = new THREE.Mesh(cone, lamp('float a = pow(abs(dot(normalize(vN), normalize(vE))), 1.6) * vUv.y * vUv.y * .20 * smoothstep(.7, 2.6, vD);')), s = new THREE.Mesh(disc, lamp('float a = .34 * pow(max(0.0, 1.0 - length(vUv - .5) * 2.0), 1.4);')); b.position.set(u, y, -v); s.position.set(u, F + .012, -v); b.renderOrder = s.renderOrder = 4; b.frustumCulled = false; this.room.add(b, s); return { b, s, u, v, y, i, c: new THREE.Vector3() }; });
    // ---- the people: a crowd of its own, awake only while you are down here
    this.lights = C.lights.map(([u, v, y, e, r, q, b]) => { const [x, z] = this.to(u, v); return [x, y, z, e * 1.5, r, q, b, 0]; }); this.moving = [0, 1, 2, 3].map(() => { const l = [ox, F + 2.2, oz, 0, 1, 1, 1, 0]; this.lights.push(l); return l; });
    const den = this.den = new Crowd(scene, people, this.lights, ph); den.player.g.removeFromParent(); const put = (who, u, v, a, pose, role, y = F) => { const [x, z] = this.to(u, v), p = den.add(who, { x, z, yaw: a * D + P / 2 - T.p, pose, y }); p.role = role; p.out = true; p.visible = false; return p; };
    const [f0, w0, f1, w1] = C.floor; let n = 0; for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const w = FLOORS[n++]; if (LITE && (i + j) % 2) continue; const h = Math.sin(n * 12.9898) * 43758.5453 % 1, q = Math.sin(n * 78.233) * 12543.123 % 1, p = put(w, Math.min(f1 - .75, f0 + .85 + i * 1.62 + (j % 2 ? .35 : 0) + h * .28), w0 + .95 + j * 1.55 + q * .3, -90 + h * 70 + (n % 5 === 0 ? 150 : 0), 'dance', 'clubber'); p.style = n % 4; }
    C.guests.forEach(([u, v, a, pose], i) => { if (!LITE || i % 2 === 0) put(['velour', 'parka', 'mac', 'tracky', 'denim', 'halter', 'navy', 'leather'][i], u, v, a, pose, 'drinker'); });
    C.bar.forEach(([u, v, a], i) => put(['polo', 'boots'][i], u, v, a, ['stand', 'hip'][i], 'barstaff')); { const [u, v, a, st] = C.dj, p = put('hoodie', u, v, a, 'dance', 'dj', st); p.style = 4; }
    for (const p of den.list) all.push(p); for (const o of [g, ...den.list.map(p => p.g), player.g]) o.traverse(m => m.layers.enable(1));
    const [vx, vz] = this.to(7.72, -1.75); this.ref = { pos: [vx, F + 1.62, vz], yaw: -P - T.p, pitch: 0, fov: 62, walk: [vx, vz, F + .1, -P - T.p, 0] };
  }
  // 0 = upstairs, 1 = on the stairs, 2 = in the room
  where(x, z, y) { if (y > 2.6 || Math.abs(x - this.x) > 20 || Math.abs(z - this.z) > 20) return 0; const [u, v] = this.from(x, z); return v > -.92 ? u > .1 && u < 8.7 && v < .85 ? 1 : 0 : y < -.2 && u > R0 - .1 && u < R1 + .1 && v > V0 - .1 ? 2 : 0; }
  // the collision that counts here, or null for the street's own
  at(x, z, y) { if (y > 3.3 || Math.abs(x - this.x) > 20 || Math.abs(z - this.z) > 20) return null; const [u, v] = this.from(x, z); return (y < -.2 ? u > -.9 && u < 14.5 && v > -14.2 && v < 1.88 : u >= 0 ? u < 9.7 && v < 1.88 && v > -1.88 : u > -.62 && v < .56 && v > -.56) ? this.phys : null; }
  // is this spot under the club's roof? (rain)
  dry(x, z) { const [u, v] = this.from(x, z); return u > -.05 && u < 9 && v < .8 && v > -.8; }
  // what the club sounds like from here: how loud, and how much of the top is left
  hear(x, z, y) { const w = this.where(x, z, y); if (w === 2) return { v: .60, hz: 16000, deep: 1 }; if (w) { const [u] = this.from(x, z), k = smooth(.5, 7.6, u); return { v: .13 + .37 * k, hz: 260 * Math.pow(16, k), deep: k }; } const d = Math.hypot(x - this.x, z - this.z); return d < 26 && y > -1 ? { v: .13 * (1 - d / 26) ** 2, hz: 230, deep: 0 } : null; }
  tick(dt, me, cam, camera, lights, beat) {
    this.t += dt; const wc = this.where(cam.x, cam.z, cam.y), wm = me ? this.where(me.x, me.z, me.y) : 0, on = wc > 0; this.in = wm; BEAT.v = beat ?? this.t * BPM / 60;
    const [u, v] = this.from(cam.x, cam.z); this.room.visible = on || u < .2 && u > -22 && Math.abs(v) < 1 - u * .6 && cam.y < 3.5; // from the street a sliver of it shows at the foot of the stairs
    if (on !== this.on) { this.on = on; for (const p of this.den.list) { p.out = !on; p.visible = on; } if (!on) { this.left = true; if (camera) camera.layers.set(0); this.deep = false; } }
    // the light upstairs gives way to the club's as you go down, and comes back as you climb out
    const k = on ? wc === 2 ? 1 : smooth(1.6, 7, u) : 0; if (this.base && (k > 0 || this.k > 0)) { const [s, q, o] = this.base; AMBIENT.uSide.value.set(s[0] + (.030 - s[0]) * k, s[1] + (.020 - s[1]) * k, s[2] + (.032 - s[2]) * k); AMBIENT.uUp.value.set(q[0] + (.030 - q[0]) * k, q[1] + (.020 - q[1]) * k, q[2] + (.032 - q[2]) * k); AMBIENT.uOwn.value = o + (1.15 - o) * k; } this.k = k;
    if (!on) return; lights.length = 0; for (const l of this.lights) lights.push(l);
    // well inside, nothing of the street can be seen, so nothing of it is drawn
    const deep = wc === 2 && v < -1.6; if (camera && deep !== this.deep) { this.deep = deep; camera.layers.set(deep ? 1 : 0); }
    const b = BEAT.v, bar = Math.floor(b / 4), hit = Math.pow(1 - (b % 1 + 1) % 1, 2), [f0, w0, f1, w1] = C.floor, cu = (f0 + f1) / 2, cv = (w0 + w1) / 2, A = new THREE.Vector3(), dn = new THREE.Vector3(0, -1, 0); this.U.uAdd.value.set(0, 0, 0);
    this.beams.forEach((h, i) => { const f = b * P / 8 + i * 1.05, m = Math.floor(bar / 4) % 3, tu = m === 1 ? cu + Math.sin(f) * 2.8 : h.u + Math.sin(f * (m ? 1.5 : 1)) * 1.7, tv = m === 1 ? cv + Math.cos(f) * 2.8 : h.v + Math.cos(f * .75 + i) * 1.8 + (cv - h.v) * .5; A.set(tu - h.u, F - h.y, -(tv - h.v)); const l = A.length(), c = COLS[(bar + i * 2) % COLS.length], e = .75 + .55 * hit; h.b.scale.set(1, l, 1); h.b.quaternion.setFromUnitVectors(dn, A.multiplyScalar(1 / l)); h.s.position.set(tu, F + .012, -tv); h.c.lerp(A.set(c[0], c[1], c[2]), Math.min(1, dt * 5)); h.b.material.uniforms.uC.value.copy(h.c).multiplyScalar(e); h.s.material.uniforms.uC.value.copy(h.c).multiplyScalar(e); this.U.uAdd.value.addScaledVector(h.c, .010 * e);
      if (i < 4) { const L = this.moving[i], [x, z] = this.to(tu, tv); L[0] = x; L[2] = z; L[3] = 95 * e; L[4] = h.c.x; L[5] = h.c.y; L[6] = h.c.z; } });
    this.den.update(dt, cam, me, []);
  }
  mood(p) { this.base = p.amb ? [p.amb[0], p.amb[1], p.own ?? 1] : null; this.k = 1; }
}
