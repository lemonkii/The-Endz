// Working traffic lights. Each signalled junction gives way to one pair of approaches at a time; crossings away from a junction
// stay green until somebody wants to walk over. Flow asks go(lane) before letting a car in.
import * as THREE from 'three';

const GREEN = [13, 9], AMBER = 3, CLEAR = 2.5, READY = 2, REST = AMBER + CLEAR + READY; // seconds
const LENS = [[2.97, 1, .07, .03], [2.673, 1, .5, .04], [2.377, .08, 1, .42]]; // height and colour: red, amber, green
const near2 = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);

export class Signals {
  // rows: x, y, z, facing, size for every signal. on: which lane each one stops and where, if that is known already. old: the signals this replaces, so nobody sees them change
  constructor(scene, dot, rows, flow, light = true, on = null, old = null) {
    this.heads = []; this.groups = []; this.peds = []; this.flow = flow; this.t = 0; this.lane = new Map(); const o = {};
    for (let i = 0; i < rows.length; i += 5) this.heads.push({ x: rows[i], y: rows[i + 1], z: rows[i + 2], a: rows[i + 3], tx: -Math.sin(rows[i + 3]), tz: -Math.cos(rows[i + 3]), now: -1 });
    // which lane does each one stop? The one that passes just to its right, going away from its face
    if (on) this.heads.forEach((h, i) => { const l = flow.byId.get(on[i][0]); h.on = null; if (l) { l.path.at(on[i][1], o); h.on = { l, s: on[i][1], x: o.x, z: o.z }; } }); else for (const h of this.heads) { let best = null, bd = 7; for (const l of flow.lanes) { if (l.dead0) continue; const f = l.first, b = l.last; if (Math.min(f[0], b[0]) - 30 > h.x || Math.max(f[0], b[0]) + 30 < h.x || Math.min(f[1], b[1]) - 30 > h.z || Math.max(f[1], b[1]) + 30 < h.z) continue; const s = l.path.near(h.x, h.z); l.path.at(s, o); const d = Math.hypot(o.x - h.x, o.z - h.z); if (d < bd && Math.sin(o.a) * h.tx + Math.cos(o.a) * h.tz > .8) { bd = d; best = { l, s, x: o.x, z: o.z }; } } h.on = best; }
    const at = new Map(), J = new Map(); // junctions with lights, close ones worked as one
    for (const l of flow.lanes) if (!l.dead0 && !l.inner && flow.jn.has(l.b)) { const j = flow.jn.get(l.b); (at.get(j) || at.set(j, []).get(j)).push(l); }
    for (const h of this.heads) { const q = h.on; if (!q) continue; const j = flow.jn.get(q.l.b), end = q.l.path.len - q.s; if (j && at.has(j) && end < 26) { h.j = j; if (!J.has(j)) J.set(j, { js: [j], lanes: at.get(j), heads: [] }); J.get(j).heads.push(h); } }
    const L = [...new Set(J.values())]; for (let i = 0; i < L.length; i++) for (let k = i + 1; k < L.length; k++) if (L[i] !== L[k] && L[i].heads.some(a => L[k].heads.some(b => near2(a, b) < 26))) { L[i].lanes = [...L[i].lanes, ...L[k].lanes]; L[i].heads.push(...L[k].heads); L.splice(k, 1); k = i; }
    for (const g of L) { const dir = l => { l.path.at(Math.max(0, l.path.len - 6), o); return o.a; }, main = [...g.lanes].sort((a, b) => (b.major ? 100 : 0) + b.w - (a.major ? 100 : 0) - a.w)[0], a0 = dir(main); g.n = [0, 0]; g.turn = 0;
      for (const l of g.lanes) { const p = Math.abs(Math.cos(dir(l) - a0)) > .7 ? 0 : 1; g.n[p]++; this.lane.set(l, { g, p }); } for (const h of g.heads) { h.p = this.lane.get(h.on.l)?.p ?? (Math.abs(Math.cos(h.a - a0)) > .7 ? 0 : 1); h.g = g; }
      g.len = [GREEN[0], g.n[1] ? GREEN[1] : 5]; g.round = g.len[0] + g.len[1] + 2 * REST; g.off = Math.abs(Math.sin(main.last[0] * 12.9 + main.last[1] * 78.2)) * g.round; this.groups.push(g); }
    // the rest are crossings: heads close together work as one
    const rest = this.heads.filter(h => h.p === undefined); for (const h of rest) { let c = this.peds.find(c => c.heads.some(q => near2(q, h) < 20)); if (!c) this.peds.push(c = { heads: [], t: -20 - Math.random() * 40, ask: 0, s: 2 }); c.heads.push(h); h.ped = c; }
    if (old) { this.t = old.t; for (const c of this.peds) { const q = old.peds.find(p => near2(p.heads[0], c.heads[0]) < 1); if (q) { c.t = q.t; c.ask = q.ask; c.s = q.s; } } if (old.mesh) { scene.remove(old.mesh); old.mesh.geometry.dispose(); old.mesh.material.dispose(); } }
    if (light && this.heads.length) this.draw(scene, dot);
  }
  // what phase p of a junction shows: 0 red, 1 red and amber, 2 green, 3 amber
  show(g, p) { let t = (this.t + g.off) % g.round; if (p) { t -= g.len[0] + REST; if (t < 0) t += g.round; } return t < g.len[p] ? 2 : t < g.len[p] + AMBER ? 3 : t > g.round - READY ? 1 : 0; }
  green(lane) { const q = this.lane.get(lane); return !q || this.show(q.g, q.p) === 2; }
  // may a car on this lane, d metres from the line at speed v, go through? On amber only one that can no longer stop
  go(lane, d, v) { const q = this.lane.get(lane); if (!q) return true; const s = this.show(q.g, q.p); return s === 2 || s === 3 && d < v * v / 8; }
  // distance to a red crossing ahead of car c, measured along the way it is going to drive, so one just round a bend counts too
  stop(c, nose) {
    let best = 1e9, W = null; const far = Math.min(34, c.speed * c.speed / 3 + 8);
    for (const p of this.peds) { if (p.s === 2 || Math.abs(p.heads[0].x - c.x) + Math.abs(p.heads[0].z - c.z) > 75) continue;
      if (!W) { W = []; const s0 = c.s + nose - .5; for (let s = s0; s < s0 + far; s += 1) W.push(this.flow.on(c, s, {})); }
      for (const h of p.heads) { const f = h.on; if (!f || Math.abs(f.x - c.x) + Math.abs(f.z - c.z) > 60) continue;
        for (let i = 1; i < W.length; i++) { const a = W[i - 1], b = W[i], L = Math.hypot(b.x - a.x, b.z - a.z) || 1, sx = (b.x - a.x) / L, sz = (b.z - a.z) / L, u = (f.x - a.x) * sx + (f.z - a.z) * sz; if (u < 0 || u > 1 || sx * h.tx + sz * h.tz < .7 || Math.abs((f.x - a.x) * sz - (f.z - a.z) * sx) > 3) continue;
          const d = i - 1.5 + u; if (d < best && !(p.s === 3 && d < c.speed * c.speed / 8)) best = d; break; } } }
    return best;
  }
  tick(dt, x, z) {
    this.t += dt;
    for (const c of this.peds) { c.t += dt; if (!c.ask && c.s === 2 && (c.heads.some(h => Math.hypot(h.x - x, h.z - z) < 2.4) || c.t > 45 && Math.random() < dt * .03)) c.ask = Math.max(this.t + 1.5, this.t + 9 - c.t); if (c.ask && this.t > c.ask && c.s === 2) { c.s = 3; c.t = 0; c.ask = 0; } else if (c.s === 3 && c.t > AMBER) { c.s = 0; c.t = 0; } else if (c.s === 0 && c.t > 9) { c.s = 1; c.t = 0; } else if (c.s === 1 && c.t > READY) { c.s = 2; c.t = 0; } }
    if (!this.mesh) return; let ch = false; for (let i = 0; i < this.heads.length; i++) { const h = this.heads[i], s = h.ped ? h.ped.s : this.show(h.g, h.p); if (s === h.now) continue; h.now = s; ch = true; for (let k = 0; k < 3; k++) { const on = k === 0 ? s < 2 : k === 1 ? s === 1 || s === 3 : s === 2, [, r, g, b] = LENS[k]; for (let q = 0; q < 8; q++) { const f = on ? q < 4 ? 1 : .55 : 0, j = ((i * 3 + k) * 8 + q) * 3; this.col[j] = r * f; this.col[j + 1] = g * f; this.col[j + 2] = b * f; } } } if (ch) this.mesh.geometry.attributes.aC.needsUpdate = true;
  }
  draw(scene, dot) { // for each lens a small bright disc and a soft glow round it, seen from in front only
    const n = this.heads.length * 24, c = new Float32Array(n * 3), k = new Float32Array(n * 4), f = new Float32Array(n * 2), uv = new Float32Array(n * 2), ix = []; this.col = new Float32Array(n * 3); let v = 0;
    for (const h of this.heads) for (const [y] of LENS) for (const [w, bright] of [[.22, 1], [1.1, 0]]) { for (let j = 0; j < 4; j++, v++) { const U = j === 1 || j === 2 ? 1 : 0, V = j > 1 ? 1 : 0; c.set([h.x - h.tx * .24, h.y + y, h.z - h.tz * .24], v * 3); k.set([(U - .5) * w, (V - .5) * w, bright, 0], v * 4); f.set([-h.tx, -h.tz], v * 2); uv.set([U, V], v * 2); } ix.push(v - 4, v - 3, v - 2, v - 4, v - 2, v - 1); }
    const g = new THREE.BufferGeometry(); for (const [name, a, s] of [['position', c, 3], ['aK', k, 4], ['aF', f, 2], ['uv', uv, 2], ['aC', this.col, 3]]) g.setAttribute(name, new THREE.BufferAttribute(a, s)); g.setIndex(ix); g.attributes.aC.setUsage(THREE.DynamicDrawUsage);
    const m = new THREE.ShaderMaterial({ uniforms: { map: { value: dot } }, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
      vertexShader: 'attribute vec4 aK; attribute vec2 aF; attribute vec3 aC; varying vec2 vUv; varying vec3 vC; varying float vB; void main(){ vUv = uv; vB = aK.z; vec3 w = (modelMatrix * vec4(position, 1.0)).xyz; vec2 d = normalize(cameraPosition.xz - w.xz); vC = aC * smoothstep(.05, .3, dot(d, aF)); vec4 p = viewMatrix * vec4(w, 1.0); if (vB > .5) p = viewMatrix * vec4(w + vec3(aF.y * aK.x, aK.y, -aF.x * aK.x), 1.0); else { p.xy += aK.xy * max(1.0, -p.z / 90.0); p.xyz += normalize(-p.xyz) * .3; } gl_Position = dot(vC, vC) > 0.0001 ? projectionMatrix * p : vec4(2.0, 2.0, 2.0, 1.0); }',
      fragmentShader: 'uniform sampler2D map; varying vec2 vUv; varying vec3 vC; varying float vB; void main(){ float r = length(vUv - .5) * 2.0; vec3 c = vB > .5 ? vC * step(r, 1.0) * 1.15 : texture2D(map, vUv).rgb * vC * .5; gl_FragColor = vec4(c, 1.0); }' });
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 3; this.mesh.name = 'signals'; scene.add(this.mesh);
  }
}
