// The river: shots L, N, O, P and Q of the reference footage joined into one place, built from Blender assets (tools/blender/shot_r.py).
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { worldBegin, worldFinish } from './world.js';
import { loadKit, TINT, GLOW } from './assets.js';
import { EASE, LITE } from './device.js';
import { fleet, fleetKit } from './boats.js';
import { glow } from './yard.js';
import { Crowd, Roads, path, bend, glows } from './life.js';
import map from './data/river-map.js';

const D = Math.PI / 180, P = Math.PI, A = map.pos, WATER = -1.6;
const hz = v => -Math.atan((640 - v) / 1065) / D; // pitch from the horizon line
// cameras solved from the video frames: Blender [x, y, z, yaw from +X, pitch], mood, and where WASD puts you down [x, z, start height, yaw, pitch]
const CAMS = {
  L: [0, 0, 25, 57.0, hz(556), 'navy', [17.6, -8, .3]], N: [...A.N.slice(0, 2), A.N[2] + 1.85, A.ang.NY, hz(635), 'indigo', [A.N[0], -A.N[1], A.N[2] + .1]],
  O: [A.O[0], A.O[1], A.O[2] + 1.7, 226.2, hz(632), 'indigo', [A.O[0], -A.O[1], A.O[2] + .1]], P: [A.P[0], A.P[1], .9, 190.1, hz(986), 'plum', [A.P[0], -A.P[1], .3, null, .1]], Q: [A.Q[0], A.Q[1], 1.9, A.ang.YQ, hz(563), 'plum', [A.Q[0], -A.Q[1]]] };
export const REFS = Object.fromEntries(Object.entries(CAMS).map(([k, [x, y, z, a, p, mood, w]]) => { const yaw = a * D - P / 2; if (w[3] === null) w[3] = yaw; return [k, { pos: [x, z, -y], yaw, pitch: p * D, fov: 2 * Math.atan(640 / 1065) / D, mood, walk: w }]; }));
const LIGHTS = { sod: [1150, 1, .50, .13, 1], pale: [500, 1, .80, .50, 1], gas: [95, 1, .74, .40, 0], globe: [60, 1, .62, .26, 0], dot: [26, 1, .80, .50, 0], blue: [30, .26, .30, 1, 0], cube: [9, .30, .60, 1, 0] };
const HALO = { sod: [2.6, .72, .36, .06], pale: [1.5, .4, .3, .16], gas: [1.7, .62, .46, .24], globe: [.95, .42, .24, .07], dot: [.9, .5, .38, .2], blue: [.75, .10, .16, .7], cube: [.55, .08, .2, .4] };
export const MOODS = ['navy', 'indigo', 'plum', 'violet', 'grey'];

// Thames water: a mirrored picture of the scene, broken up by small waves. A wave tilts the mirror, which smears lights into long vertical streaks.
export function water(scene, shape = new THREE.PlaneGeometry(1500, 1900), at = [-255, WATER, -205]) {
  const n = 256, c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'), im = g.createImageData(n, n), h = new Float32Array(n * n); let sd = 5; const R = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < 70; k++) { const f = 2 + Math.floor(R() * R() * 26), a = R() * P * 2, u = Math.round(Math.cos(a) * f), v = Math.round(Math.sin(a) * f), q = R() * 6.28, m = 1 / Math.max(1, Math.hypot(u, v)); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) h[y * n + x] += m * Math.sin((u * x + v * y) / n * P * 2 + q); }
  let mx = 0; const sx = new Float32Array(n * n), sy = new Float32Array(n * n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = y * n + x; sx[i] = h[y * n + (x + 1) % n] - h[y * n + (x + n - 1) % n]; sy[i] = h[((y + 1) % n) * n + x] - h[((y + n - 1) % n) * n + x]; mx = Math.max(mx, Math.abs(sx[i]), Math.abs(sy[i])); }
  for (let i = 0; i < n * n; i++) im.data.set([127.5 + sx[i] / mx * 127, 127.5 + sy[i] / mx * 127, 0, 255], i * 4); g.putImageData(im, 0, 0);
  const wave = new THREE.CanvasTexture(c); wave.wrapS = wave.wrapT = THREE.RepeatWrapping; wave.anisotropy = 8;
  const m = new Reflector(shape, { textureWidth: LITE ? 320 : 640, textureHeight: LITE ? 320 : 640, clipBias: 0.003, multisample: 0, shader: {
    name: 'Thames', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, uWave: { value: null }, uTime: { value: 0 }, uBase: { value: new THREE.Color(.012, .010, .014) }, uEye: { value: new THREE.Vector3() }, uGain: { value: 1 }, uBoost: { value: 5 } },
    vertexShader: 'uniform mat4 textureMatrix; varying vec4 vP; varying vec3 vW; void main(){ vP = textureMatrix * vec4(position, 1.0); vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform sampler2D tDiffuse; uniform sampler2D uWave; uniform float uTime; uniform vec3 uBase; uniform vec3 uEye; uniform float uGain; uniform float uBoost; varying vec4 vP; varying vec3 vW;
      vec2 sl(vec2 p, float d){ vec2 a = texture2D(uWave, p / 9.0 + vec2(uTime * .022, uTime * .014)).rg - .5, b = texture2D(uWave, p.yx / 3.1 - vec2(uTime * .05, uTime * .031)).rg - .5, c = texture2D(uWave, p / 19.0 + vec2(-uTime * .012, uTime * .009)).rg - .5; return (a * .9 + b * .8 + c * .8); }
      void main(){ vec3 v = uEye - vW; float d = length(v), up = clamp(v.y / d, 0.0, 1.0); vec2 f = -normalize(v.xz); vec2 s = sl(vW.xz, d); float ahead = dot(s, f), side = dot(s, vec2(-f.y, f.x));
        vec2 uv = vP.xy / vP.w; float blur = mix(.020, .052, smoothstep(4.0, 160.0, d)); vec3 c = vec3(0.0); float W = 0.0;
        vec2 o = vec2(side * .10 * (up + .04), ahead * .24 * (.35 + .65 * smoothstep(0.0, 60.0, d)));
        for (int i = 0; i < 9; i++) { float k = (float(i) - 4.0) / 4.0, w = exp(-k * k * 1.6); vec2 q = uv + o + vec2(0.0, k * blur * 1.5); vec3 t = min(texture2D(tDiffuse, clamp(q, .002, .998)).rgb, vec3(1.4)); c += (t * .42 + max(t - .10, 0.0) * uBoost) * w; W += w; }
        c /= W; float fr = .035 + .68 * pow(1.0 - up, 5.5); float glint = .72 + 1.3 * clamp(ahead + .12, 0.0, 1.0);
        gl_FragColor = vec4(uBase * max(.45, 1.0 + ahead * 1.6) + c * fr * glint * uGain, 1.0); }` } });
  m.material.uniforms.uWave.value = wave; m.rotation.x = -P / 2; m.position.set(...at); m.name = 'water'; scene.add(m);
  // only big things need a reflection: people, leaves and small props are left out to save time
  const inner = m.onBeforeRender; m.hide = []; m.near = null; m.onBeforeRender = (r, s, cam) => { if (!EASE.mirror && m.drawn || m.near && !m.near(cam)) return; m.drawn = true; m.material.uniforms.uEye.value.setFromMatrixPosition(cam.matrixWorld); const h = m.hide.filter(o => o.visible); for (const o of h) o.visible = false; inner.call(m, r, s, cam); for (const o of h) o.visible = true; };
  return m;
}
// wet cobbles: the lamp's shine, broken up by the stones' own bumps
export function wet(scene, url, place) { // place: the group it stands in, if the alley has been moved
  const t = new THREE.TextureLoader().load(url); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; const x0 = A.P[0] - 23, y0 = A.P[1] - 3.0, w = 36.2, d = 3.68, g = new THREE.PlaneGeometry(w, d);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uH: { value: t }, uL: { value: new THREE.Vector3(A.gas[0], A.gas[2] + .05, -A.gas[1]) }, uO: { value: new THREE.Vector2(x0, y0) }, uAmt: { value: 1 }, uInv: { value: place ? place.matrixWorld.clone().invert() : new THREE.Matrix4() } },
    vertexShader: 'uniform mat4 uInv; varying vec3 vW; varying vec3 vC; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = (uInv * w).xyz; vC = (uInv * vec4(cameraPosition, 1.0)).xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `varying vec3 vC; uniform sampler2D uH; uniform vec3 uL; uniform vec2 uO; uniform float uAmt; varying vec3 vW;
      void main(){ vec2 u = (vec2(vW.x, -vW.z) - uO) / 2.6; float e = 1.0 / 128.0, h = texture2D(uH, u).r; vec2 g = vec2(texture2D(uH, u + vec2(e, 0.)).r - h, texture2D(uH, u + vec2(0., e)).r - h);
        vec3 n = normalize(vec3(-g.x * 1.5, 1.0, g.y * 1.5)), v = normalize(vC - vW), l = uL - vW; float r2 = dot(l, l); l = normalize(l); vec3 hv = normalize(l + v); float nh = max(dot(n, hv), 0.0);
        float s = pow(nh, 240.0) * 2.6 + pow(nh, 40.0) * .20; s *= (.25 + .75 * pow(1.0 - max(v.y, 0.0), 3.0)) * smoothstep(.12, .55, h) * 1.5 * (1.0 - smoothstep(40.0, 210.0, r2)); gl_FragColor = vec4(vec3(1.0, .90, .70) * s * uAmt, 1.0); }` });
  const o = new THREE.Mesh(g, m); o.rotation.x = -P / 2; o.position.set(x0 + w / 2, .056, -(y0 + d / 2)); o.renderOrder = 1; scene.add(o); return o;
}

export async function buildRiver(scene, textures) {
  TINT.cut_tree = 2.2; TINT.road_hs = .62; TINT.cut_autumn = 1.7; worldBegin(textures); const W = worldFinish(scene), phys = W.phys; const url = (n, f) => new URL(`../assets/${n}/${f || n + '.glb'}`, import.meta.url).href;
  const [k, people, cars, bk] = await Promise.all([loadKit(url('river'), true), loadKit(url('people')), loadKit(url('vehicles')), fleetKit()]); scene.add(k.scene);
  for (const [x, y, w, d, r, z0, z1] of map.col) phys.add(x, -y, w, d, r, z0, z1, 'river');
  const [rx0, rx1, ry0, ry1] = A.roof, NF = A.N[2]; phys.base = (x, z) => { const y = -z; if (x > 22.7 && x < 31.5) return -.08; if (x > -279 && x < -243 && y > 157 && y < 185) return NF; return .05; };
  const L = map.lamps.filter(l => LIGHTS[l[3]]).map(([x, y, h, c]) => [x, h, -y, ...LIGHTS[c]]); L.push([-262, NF + 6, -172, 260, .40, .38, 1, 0], [A.O[0] - 5, A.O[2] + 5.5, -(A.O[1] + 5), 130, .62, .50, .95, 0]);
  const dot = glow(64, 64, (u, v) => Math.pow(Math.max(0, 1 - Math.hypot(u - .5, v - .5) * 2), 2.4)), by = c => map.lamps.filter(l => l[3] === c);
  const halo = glows(scene, dot, Object.entries(HALO).flatMap(([c, [s, r, g, b]]) => by(c).map(([x, y, h]) => [x, h, -y, x < 0 && x > -10 ? 5 : s, x < 0 && x > -10 ? 5 : s, r, g, b]))), red = glows(scene, dot, by('red').map(([x, y, h]) => [x, h, -y, 6.5, 6.5, 1, .12, .12]));
  const wat = water(scene), shine = wet(scene, url('river', 'height_cobbles.png'));

  const crowd = new Crowd(scene, people, L, phys), roads = new Roads(scene, cars, L), B = pts => path(pts.map(([x, y]) => [x, -y]));
  const [hx, bx, wl] = A.bay, qh = A.ang.QH * D, qw = (s, t) => [A.Q[0] + s * Math.cos(qh) + t * Math.sin(qh), A.Q[1] + s * Math.sin(qh) - t * Math.cos(qh)];
  const nh = A.ang.NY * D, nd = (s, t) => [A.N[0] + s * Math.cos(nh) + t * Math.sin(nh), A.N[1] + s * Math.sin(nh) - t * Math.cos(nh)];
  const walk = (n, w, s, dir, speed) => crowd.add(n, { walk: w, s, dir, speed }), stand = (n, [x, y], a, pose, z) => crowd.add(n, { x, z: -y, yaw: a, pose, y: z }), face = a => a * D + P / 2; // heading from +X in Blender -> yaw of someone looking that way
  // --- the roof bar: a couple at the glass, friends under the canopy
  const V = A.ang.NY; stand('navy', nd(3.5, -.33), face(V + 4), 'pocket', NF); stand('silver', nd(3.3, .22), face(V + 8), 'stand', NF);
  for (const [n, s, t, a, p] of [['polo', 6.85, -2.85, 40, 'pocket'], ['skirt', 7.0, -2.28, 60, 'hip'], ['leather', 10.6, -2.72, -150, 'talk'], ['denim', 10.9, -2.15, 170, 'stand'], ['velour', 9.9, -1.45, 80, 'talk'], ['check', 12.4, -1.75, -120, 'phone']]) stand(n, nd(s, t), face(V + a), p, NF);
  const [cx0, cx1, cy0, cy1] = A.canopy; stand('mac', [cx0 + 4, cy1 - 2.4], face(90), 'stand', NF); stand('hoodie', [cx0 + 6.2, cy1 - 2.5], face(110), 'talk', NF); stand('doorman', [cx0 + 8, cy1 - .72], face(-90), 'folded', NF); stand('puffer', [-271, 168.3], face(-90), 'phone', NF);
  // --- the riverside walk and the quays
  stand('river', A.man, face(A.ang.YQ + 36), 'pocket');
  const walkQ = B([qw(-30, -3.2), qw(30, -3.2)]), bay = B([[bx - 5, 212], [bx - 5, 328]]), sq = B([[-505, wl - 5], [-284, wl - 5]]), dE = B([[33.5, -22], [33.5, 242]]), dW = B([[18, -22], [18, 242]]), fq = B([[44, 175], [200, 175]]), pn = B([[78.9, 44], [78.9, 88], [176, 88]]);
  walk('mac', walkQ, 45, -1); walk('check', walkQ, 52, 1); walk('parka', walkQ, 10, 1); walk('denim', bay, 30, 1); walk('wrap', bay, 74, -1); walk('hoodie', bay, 96, 1); walk('puffer', sq, 60, 1); walk('skirt', sq, 120, -1); walk('polo', sq, 170, 1); walk('tracky', sq, 205, -1);
  for (const [n, w, s, d] of [['mac', dE, 40, 1], ['leather', dE, 88, -1], ['velour', dE, 120, 1], ['bomber', dE, 170, -1], ['check', dE, 215, 1], ['parka', dW, 50, 1], ['polo', dW, 82, -1], ['wrap', dW, 128, 1], ['denim', dW, 190, -1], ['skirt', fq, 40, 1], ['mac', fq, 90, -1], ['puffer', pn, 30, 1], ['hoodie', pn, 100, -1]]) walk(n, w, s, d);
  // --- traffic keeps left, round a loop that leaves the map behind the buildings at each end
  const RD = pts => path(bend(pts.map(([x, y]) => [x, -y]), 7)), north = RD([[-4, -54.5], [25.80, -54.5], [25.80, 254.5], [-4, 254.5]]), south = RD([[-4, 259.5], [28.44, 259.5], [28.44, -59.5], [-4, -59.5]]);
  north.next = south; south.next = north; // turn round behind the buildings at each end
  const go = (n, p, x, y, o = {}) => roads.add(n, { path: p, s: p.near(x, -y), ...o }); go('saloon80b', south, 28.44, 77.2); go('saloon00', north, 25.80, 35.6); go('cab', south, 28.44, 160); go('bus', north, 25.80, 130); go('hatch', north, 25.80, 215); go('bus', south, 28.44, 232); go('saloon80', south, 28.44, 8); go('moped', north, 25.80, -20);
  for (const [n, x, y, a] of [['saloon80', 23.58, 47, P], ['hatch', 23.58, 112, P], ['saloon80b', 30.64, 122, 0], ['saloon00', 30.64, 190, 0]]) roads.add(n, { x, z: -y, yaw: a });
  // --- boats: the cabin boat of the video on its old round, a river bus and a tug with its lighters out on the main river, others tied up along Baltic Quay
  const boats = fleet(scene, bk, dot, WATER, [
    { pts: [[-300, -278], [-405, -302], [-424, -345], [-392, -430], [-260, -520], [-90, -500], [-70, -330], [-110, -262], [-300, -278]], r: 26, v: 2.6, s: [-426, -345], tow: [['boat', 0]] },
    { pts: [[-120, 25], [-165, 25], [-165, -190], [-75, -190], [-75, 25], [-120, 25]], r: 40, v: 6, s: .3, tow: [['riverbus', 0]] },
    { pts: [[-120, 62], [-207, 62], [-207, -226], [-34, -226], [-34, 62], [-120, 62]], r: 70, v: 2.4, s: .2, tow: [['tug', 0], ['bargeB', 28], ['bargeA', 56]] }],
    [['narrowA', -478, -207.4, 0], ['narrowB', -455, -207.4, 180], ['houseboat', -424, -209, 0], ['launch', -399, -207.7, 0], ['bargeB', -470, -286, 92], ['buoy', -452, -262, 0]]);
  // out of the reflection: anything small, or far from the water
  wat.hide.push(...Object.entries(k.parts).filter(([n]) => /^(o_|p_|n_props|n_deck|q_walk|q_bench|pave_|paint|ground_road|dk_flats)/.test(n)).map(([, o]) => o), shine, ...boats.wakes);
  const peopleObjs = () => crowd.list.map(p => p.g); wat.hide.push(...peopleObjs(), ...roads.cars.map(c => c.g));

  // --- doors: the foot tunnel under the river and the lift up to the bar. Step in, fade, step out at the other end
  const fade = document.createElement('div'); fade.style.cssText = 'position:fixed;inset:0;background:#000;opacity:0;pointer-events:none;transition:opacity .28s;z-index:4'; document.body.appendChild(fade);
  const out = ([x, y, a], d) => [x + d * Math.cos(a * D), y + d * Math.sin(a * D)], [t0, t1] = A.tun, b0 = A.bar[0], b1 = A.bar[1], [i0, i1] = [out(t0, 1.5), out(t1, 1.5)];
  const doors = [{ x: t0[0], y: t0[1], z: 0, to: [...i1, .1, t1[2]] }, { x: t1[0], y: t1[1], z: 0, to: [...i0, .1, t0[2]] }, { x: b0[0], y: b0[1] - .5, z: 0, to: [b1[0], b1[1] - 1.2, NF + .05, -90] }, { x: b1[0], y: b1[1] + .4, z: NF, to: [b0[0], b0[1] + 1.6, .1, 90] }]; let trip_ = null;
  const tick = (dt, cam, pl) => { wat.material.uniforms.uTime.value += dt; boats.tick(dt); if (!pl) return;
    if (trip_) { trip_.t -= dt; if (trip_.t <= 0 && !trip_.done) { const [x, y, z, a] = trip_.to; pl.x = x; pl.z = -y; pl.y = z; pl.vx = pl.vz = pl.vy = 0; pl.yaw = a * D - P / 2; trip_.done = true; fade.style.opacity = 0; } if (trip_.t < -.5) trip_ = null; return; }
    for (const d of doors) if (Math.hypot(pl.x - d.x, -pl.z - d.y) < .95 && Math.abs(pl.y - d.z) < 1.5) { trip_ = { to: d.to, t: .32 }; fade.style.opacity = 1; break; } };

  const c = document.createElement('canvas'); c.width = 880; c.height = 520; const g = c.getContext('2d'); g.fillStyle = '#16304e'; g.fillRect(0, 0, 880, 520); c.OX = 620; c.OZ = 440;
  const poly = (pts, col) => { g.fillStyle = col; g.beginPath(); pts.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x + c.OX, -y + c.OZ)); g.fill(); }, r = (x0, y0, x1, y1, col) => poly([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], col);
  r(-620, -80, -279, wl, '#26301c'); r(-620, -80, bx, 440, '#26301c'); poly([[bx, 334], qw(-36, 2), qw(34, 2), [-440, 440], [bx, 440]], '#26301c'); r(-279, 157, -243, wl, '#26301c'); r(-6, -80, 40.6, 440, '#26301c'); r(40.6, 170, 260, 440, '#26301c'); r(76.5, 38, 260, 96, '#26301c'); r(85, -80, 260, 40, '#26301c');
  r(12.8, -52, 40.6, 252, '#55535a'); r(40.6, 57, 46.5, 72, '#55535a'); r(40.6, 105, 50, 118, '#55535a'); r(22.7, -62, 31.5, 262, '#34333a'); r(40.6, 170, 260, 180, '#55535a'); r(76.5, 38, 85, 96, '#55535a'); r(85, 80, 260, 96, '#55535a'); r(129, 96, 133, 170, '#8a8890'); r(hx, wl - 15, bx, 334, '#55535a'); r(bx, wl - 15, -279, wl, '#55535a'); r(-279, 185, -262, wl, '#55535a'); poly([qw(-36, -9.5), qw(34, -9.5), qw(34, 2), qw(-36, 2)], '#55535a');
  for (const [x, y, w, d, a] of map.col) if (w * d > 12 && Math.min(w, d) > 1) { const cs = Math.cos(a), sn = Math.sin(a); poly([[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]].map(([u, v]) => [x + u * cs - v * sn, y + u * sn + v * cs]), '#7a6a58'); }
  const Z = (x0, x1, y0, y1, name) => ({ x0, x1, z0: -y1, z1: -y0, name });
  // how far the water is, read off the map (1 pixel = 1 m, water is the colour it starts with)
  const mapPx = g.getImageData(0, 0, 880, 520).data, sea = (x, z) => { const i = Math.round(x + c.OX), j = Math.round(z + c.OZ); if (i < 0 || j < 0 || i > 879 || j > 519) return false; const q = (j * 880 + i) * 4; return mapPx[q] === 22 && mapPx[q + 1] === 48 && mapPx[q + 2] === 78; };
  const shoreDist = (x, z) => { for (const r of [0, 3, 6, 10, 15, 22, 30, 40, 55]) for (let k = 0; k < 12; k++) if (sea(x + r * Math.cos(k * P / 6), z + r * Math.sin(k * P / 6))) return r; return 999; };
  return { ...W, lampList: L, boats, sea, wet: shoreDist, chunks: null, kit: k, zones: [Z(-279, -243, 157, 185, 'The Skylight'), Z(rx0 - 2, rx1, ry0, ry1, 'Over the Rooftops'), Z(-600, hx, 200, 260, 'Lantern Court'), Z(bx, -240, wl - 16, wl, 'Baltic Quay'), Z(hx, bx, wl - 16, 334, 'Baltic Quay'), Z(-560, -430, 326, 420, 'The River Walk'), Z(40.7, 260, 168, 182, 'Harbour Steps'), Z(76, 260, 38, 170, 'Harbour Steps'), Z(-10, 40.7, -60, 260, 'Millwall Docks')],
    blocks: [], mapCanvas: c, labels: [{ name: 'River Thames', x: -160, z: -300 }], bounds: [-640, 262, -450, 70], spawn: { x: A.Q[0], z: -A.Q[1], yaw: REFS.Q.yaw }, raw: true, refs: REFS, mood: 'plum', life: { peds: crowd, traffic: roads, train: { g: { visible: false }, update() {}, dist: () => 999 } }, tick, water: wat,
    onMood(n, p) { const v = p.lamps > .5 ? 1 : 0; halo.material.uniforms.uAmt.value = v; red.material.uniforms.uAmt.value = v; boats.lights(v); shine.material.uniforms.uAmt.value = v; const day = v ? 0 : 1; wat.material.uniforms.uBoost.value = day ? 0 : n === 'violet' ? .35 : 3.4; wat.material.uniforms.uBase.value.set(...(day ? [.09, .10, .10] : { navy: [.003, .006, .014], indigo: [.004, .008, .014] }[n] || [.010, .008, .011])); },
    stage(s) { for (const p of crowd.list) crowd.reset(p); for (const v of roads.cars) roads.reset(v); if (s === 'Q') boats.reset(); } };
}
