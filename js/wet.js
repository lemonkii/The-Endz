// Rain on the ground: roads and paving go dark, puddles gather, and every lamp, car and traffic light leaves a long broken streak in them.
// Shared by the city's own shader (london.js) and every kit's ground materials (assets.js). At uWet 0 nothing at all is changed.
import * as THREE from 'three';
import { LITE } from './device.js';
const NL = LITE ? 5 : 8, NC = LITE ? 2 : 4, NS = LITE ? 1 : 3, N = NL + NC + NS;
export const WET = { uWet: { value: 0 }, uWP: { value: Array.from({ length: N }, () => new THREE.Vector4(0, -99, 0, 0)) }, uWC: { value: Array.from({ length: N }, () => new THREE.Vector3()) }, uWS: { value: new THREE.Vector3() } };
export const WET_GLSL = `uniform float uWet; uniform vec4 uWP[${N}]; uniform vec3 uWC[${N}]; uniform vec3 uWS;
  float wHash(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float wNoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(wHash(i), wHash(i + vec2(1., 0.)), f.x), mix(wHash(i + vec2(0., 1.)), wHash(i + vec2(1., 1.)), f.x), f.y); }
  vec3 wetGround(vec3 c, vec3 W, float dist){
    vec3 v = cameraPosition - W; float dl = length(v); v /= dl; vec2 p = W.xz; float fade = 1.0 - smoothstep(9.0, 46.0, dist);
    float pool = smoothstep(.50, .70, wNoise(p * .31) * .72 + wNoise(p * 1.13 + 7.7) * .28); // where the water stands
    vec2 g = floor(p * 40.0) / 40.0; vec2 b = (vec2(wNoise(g * 19.0), wNoise(g * 19.0 + 41.3)) - .5) * 1.15 + (vec2(wNoise(g * 5.3 + 11.0), wNoise(g * 5.3 + 77.0)) - .5) * .6;
    vec3 n = normalize(vec3(b.x, 1.0 / (mix(.25, .085, pool) * (.35 + .65 * fade)), b.y));
    float up = clamp(v.y, 0.0, 1.0), fr = .05 + .95 * pow(1.0 - up, 4.0), k = uWet * mix(.55, 1.0, pool); vec3 s = vec3(0.0);
    for (int i = 0; i < ${N}; i++) { float a = uWP[i].w; if (a < .004) continue; vec3 l = uWP[i].xyz - W; l = normalize(l); float nh = max(dot(n, normalize(l + v)), 0.0), nh2 = nh * nh; nh2 *= nh2; nh2 *= nh2; float m = pow(nh2, 9.0), t = pow(nh2, 75.0); s += uWC[i] * a * (t * 2.4 + m * .24); }
    return c * (1.0 - uWet * mix(.40, .56, pool)) + (s * mix(.75, 1.1, pool) + uWS * mix(1.3, 2.6, pool)) * fr * k; }`;
const lum = (r, g, b) => Math.max(r, g, b, .001), v3 = new THREE.Vector3();
// chooses which lights are worth a streak just now, and fades them in and out so none ever pops
export class Wet {
  constructor(phys) { this.phys = phys; this.seen = new Map(); this.slots = Array.from({ length: NL }, () => ({ l: null, a: 0 })); this.t = 0; }
  // is there a clear line to it? A lamp post is too thin to hide a light
  clear(c, x, y, z) { const key = x.toFixed(1) + ',' + z.toFixed(1), k = this.seen.get(key), n = this.now; if (k && n - k[1] < 1.2 && Math.hypot(c.x - k[2], c.z - k[3]) < 1.5) return k[0]; const d = Math.hypot(x - c.x, z - c.z), m = Math.min(60, Math.ceil(d / .9)); let ok = true; const nx = -(z - c.z) / (d || 1) * .4, nz = (x - c.x) / (d || 1) * .4; for (let i = 1; i < m - 1 && ok; i++) { const f = i / m; const X = c.x + (x - c.x) * f, Y = c.y + (y - c.y) * f, Z = c.z + (z - c.z) * f; if (this.phys.solidAt(X, Y, Z) && this.phys.solidAt(X + nx, Y, Z + nz) && this.phys.solidAt(X - nx, Y, Z - nz)) ok = false; } if (this.seen.size > 500) this.seen.clear(); this.seen.set(key, [ok, n, c.x, c.z]); return ok; }
  tick(dt, cam, fx, fz, lights, on, cars, heads) {
    this.now = (this.now || 0) + dt; if (WET.uWet.value <= 0) return; const P = WET.uWP.value, C = WET.uWC.value, ahead = (x, z, d) => ((x - cam.x) * fx + (z - cam.z) * fz) / Math.max(d, 1);
    if ((this.t -= dt) <= 0) { this.t = .2; const L = []; if (on) for (const l of lights) { const d = Math.hypot(l[0] - cam.x, l[2] - cam.z); if (d > 110 || l[1] < .4 || l[1] > 14) continue; const f = ahead(l[0], l[2], d); if (d > 7 && f < .1) continue; L.push([Math.min(l[3], 420) * (l[7] ? 1 : .8) / (d * d + 260), l]); }
      L.sort((a, b) => b[0] - a[0]); const want = []; for (const [, l] of L) { if (want.length >= NL) break; if (want.some(w => Math.hypot(w[0] - l[0], w[2] - l[2]) < 1.2)) continue; if (this.clear(cam, l[0], l[1] - .3, l[2])) want.push(l); }
      for (const s of this.slots) { s.keep = !!s.l && want.some(w => w[0] === s.l[0] && w[2] === s.l[2]); if (s.keep) want.splice(want.findIndex(w => w[0] === s.l[0] && w[2] === s.l[2]), 1); } this.want = want; }
    for (let i = 0; i < NL; i++) { const s = this.slots[i]; if (!s.keep && s.a <= 0 && this.want.length) { s.l = this.want.shift(); s.keep = true; } s.a = Math.max(0, Math.min(1, s.a + (s.keep ? dt : -dt) * 4)); if (!s.l) { P[i].w = 0; continue; } const [x, y, z, e, r, g, b] = s.l, d = Math.hypot(x - cam.x, z - cam.z), m = lum(r, g, b); P[i].set(x, y, z, s.a * (1 - THREE.MathUtils.smoothstep(d, 70, 110)) * Math.min(1.25, .35 + e / 420)); C[i].set(r / m, Math.pow(g / m, 1.35), Math.pow(b / m, 1.5)); }
    // cars: white from in front, red from behind
    const near = []; for (const c of cars || []) { const x = c.x ?? c.g?.position.x, z = c.z ?? c.g?.position.z; if (x === undefined || c.g && !c.g.visible || c.y > 1) continue; const d = Math.hypot(x - cam.x, z - cam.z); if (d < 75 && d > 1.5 && ahead(x, z, d) > .1) near.push([d, c, x, z]); } near.sort((a, b) => a[0] - b[0]);
    for (let i = 0; i < NC; i++) { const q = near[i], j = NL + i; if (!q || !on) { P[j].w = 0; continue; } const [d, c, x, z] = q, sx = Math.sin(c.yaw), sz = Math.cos(c.yaw), to = (sx * (x - cam.x) + sz * (z - cam.z)) / d, back = to > 0, o = (c.l || 4.4) / 2 * (back ? -1 : 1); P[j].set(x + sx * o, .72, z + sz * o, Math.min(1, Math.abs(to) * 1.6) * (1 - THREE.MathUtils.smoothstep(d, 50, 75)) * (back ? .8 : 1.0)); back ? C[j].set(1, .05, .02) : C[j].set(1, .90, .68); }
    // traffic lights
    const S = []; for (const h of heads || []) { if (h.ped) continue; const d = Math.hypot(h.x - cam.x, h.z - cam.z); if (d > 70 || ahead(h.x, h.z, d) < .1) continue; if ((h.x - cam.x) * h.tx + (h.z - cam.z) * h.tz < d * .3) continue; S.push([d, h]); } S.sort((a, b) => a[0] - b[0]);
    for (let i = 0; i < NS; i++) { const q = S[i], j = NL + NC + i; if (!q) { P[j].w = 0; continue; } const [d, h] = q, s = h.now; P[j].set(h.x, h.y + (s === 2 ? -.3 : .3), h.z, .75 * (1 - THREE.MathUtils.smoothstep(d, 45, 70))); s === 2 ? C[j].set(.05, 1, .5) : s === 3 ? C[j].set(1, .5, .05) : C[j].set(1, .05, .03); }
  }
}
// the light you can see under a street lamp on a damp night, and the moths that live in it. Reads the same live light list as everything else: [x, y, z, watts, r, g, b, down]
export class Cones {
  constructor(scene) {
    this.wait = 0; this.n = LITE ? 8 : 22; const g = new THREE.CylinderGeometry(.16, 1.05, 3.0, LITE ? 8 : 12, 1, true); g.translate(0, -1.62, 0); this.amt = { value: 1 };
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { uAmt: this.amt }, vertexShader: 'varying float vK; varying vec3 vC; varying float vD; void main(){ vK = uv.y; vec4 p = modelViewMatrix * instanceMatrix * vec4(position, 1.0); vD = length(p.xyz); vC = instanceColor; gl_Position = projectionMatrix * p; }', fragmentShader: 'uniform float uAmt; varying float vK; varying vec3 vC; varying float vD; void main(){ gl_FragColor = vec4(vC * (vK * vK * .34 + pow(vK, 9.0) * .5) * uAmt * smoothstep(.8, 4.0, vD) * (1.0 - smoothstep(55.0, 85.0, vD)), 1.0); }' });
    this.mesh = new THREE.InstancedMesh(g, m, this.n); this.mesh.setColorAt(0, new THREE.Color()); this.mesh.frustumCulled = false; this.mesh.renderOrder = 3; this.mesh.name = 'cones'; this.mesh.count = 0; scene.add(this.mesh);
    const K = this.k = LITE ? 24 : 70, pg = new THREE.BufferGeometry(); this.mp = new Float32Array(K * 3).fill(-999); pg.setAttribute('position', new THREE.BufferAttribute(this.mp, 3)); this.moths = new THREE.Points(pg, new THREE.PointsMaterial({ color: 0xfff0d0, size: .035, sizeAttenuation: true, transparent: true, opacity: .8, depthWrite: false })); this.moths.frustumCulled = false; this.moths.name = 'moths'; scene.add(this.moths); this.t = 0; this.near = [];
  }
  tick(dt, cam, lights, rain) {
    this.t += dt; const on = this.amt.value > 0; this.mesh.visible = on; this.moths.visible = on && !rain; if (!on) return;
    if ((this.wait -= dt) <= 0) { this.wait = .3; const L = []; for (const l of lights) { if (!l[7] || l[1] < 4 || l[1] > 9.5 || l[4] < l[6] * 1.8) continue; const d = Math.hypot(l[0] - cam.x, l[2] - cam.z); if (d < 88) L.push([d, l]); } L.sort((a, b) => a[0] - b[0]); const o = new THREE.Matrix4(), c = new THREE.Color(); this.mesh.count = Math.min(this.n, L.length); for (let i = 0; i < this.mesh.count; i++) { const l = L[i][1], s = l[1] > 6 ? 1.15 : .85; o.makeScale(s, s, s).setPosition(l[0], l[1], l[2]); this.mesh.setMatrixAt(i, o); this.mesh.setColorAt(i, c.setRGB(1, .52 * l[5] / l[4] + .16, .06)); } this.mesh.instanceMatrix.needsUpdate = true; this.mesh.instanceColor.needsUpdate = true; this.near = L.slice(0, 7).filter(q => q[0] < 45).map(q => q[1]); }
    if (!this.moths.visible) return; const m = this.near.length; for (let i = 0; i < this.k; i++) { if (!m) { this.mp[i * 3 + 1] = -999; continue; } const l = this.near[i % m], a = this.t * (.7 + (i * .37 % 1) * 1.7) * (i % 2 ? 1 : -1) + i * 2.4, r = .25 + (i * .618 % 1) * 1.0; this.mp[i * 3] = l[0] + Math.sin(a) * r + Math.sin(a * 3.7 + i) * .14; this.mp[i * 3 + 1] = l[1] - .15 - (i * .29 % 1) * 1.6 + Math.sin(a * 2.3 + i) * .22; this.mp[i * 3 + 2] = l[2] + Math.cos(a * .9) * r; } this.moths.geometry.attributes.position.needsUpdate = true;
  }
}
