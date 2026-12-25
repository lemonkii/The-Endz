// The real London map (OpenStreetMap), dressed with the Blender kit. tools/blender/city.py compiles it into assets/london/city.glb:
// walls, ground and markings in map squares, one stack of texture sheets, a lamp-light map, collision, props and routes.
import * as THREE from 'three';
import { worldBegin, worldFinish } from './world.js';
import { AMBIENT, loadKit, TINT, HOLE } from './assets.js';
import { EASE, LITE, model } from './device.js';
import { glow, wallBeam } from './yard.js';
import { water } from './river.js';
import { fleet, fleetKit } from './boats.js';
import { estateBase, estateIndoors, estateBoxes, LAMPS as ELAMPS, REFS as EREFS } from './estate.js';
import { glows, path, vehicle, shadeMat, shadeGeo } from './life.js';
import { People, Flow, Line, Near } from './flow.js';
import { shots, TINTS } from './shots.js';
import { Shops, shopDoors, shopStaff, clearDoors } from './shops.js';
import { Signals } from './signals.js';
import { Club } from './club.js';
import { Fuel } from './fuel.js';
import { Foxes } from './fox.js';
import { WET, WET_GLSL, Wet, Cones } from './wet.js';
import ESHOPS from './data/estate-shops.js';
import HSHOPS from './data/street-shops.js';

const YOUNG = [[-218.4, 514.5, .5]]; // street trees kept small, so they don't hide what a saved view is about: x, z, size
const SIGHTS = [['the arches', -194.1, 442.7, 1.17, .08], ['Tower Bridge', -21, 115, -1.34, .07], ["the Eye, Big Ben and St Paul's", -645.6, -194.3, 1.36, .13], ['the City', -30, 108, .5, .1], ['Canary Wharf', 957.3, 560.8, -1.68, .07]]; // [name, x, z, yaw, pitch]
const P = Math.PI, WATER = -4.2;
// moored boats: name, x, z, heading (tools/blender/boatberths.py lays them against the quays)
const BERTHS = [["belfast",-165,16,12],["narrowA",460.0,-182.0,24],["narrowB",405.0,-206.5,24],["narrowB",575.0,-176.5,170],["narrowA",499.0,-95.0,4],["houseboat",618.0,-37.5,154],["houseboat",370.0,-66.0,14],["houseboat",646.0,477.0,10],["narrowB",710.0,509.5,28],["houseboat",584.0,463.0,16],["launch",-394.0,-23.5,10],["narrowA",-544.0,-37.0,12],["bargeA",752,474,24],["bargeB",779,486,24],["buoy",736,466,0],["buoy",797,494,0]];
export const MOODS = ['dusk', 'violet', 'magenta', 'indigo', 'plum', 'navy', 'night', 'purple', 'grey'];
const HALO = { sod: [2.5, .72, .36, .06], low: [1.9, .62, .31, .05], pale: [1.8, .46, .34, .16], globe: [1.1, .5, .3, .1], tube: [1.0, .34, .31, .24], beacon: [1.0, .6, .32, .03], red: [.7, .7, .06, .03], green: [.7, .05, .5, .22],
  gas: [1.7, .62, .46, .24], dot: [.9, .5, .38, .2], blue: [.75, .10, .16, .7], cube: [.55, .08, .2, .4], avi: [7, 1, .11, .11] };

async function unpack(url, tex) { // the city's shapes in one file, its pictures in another
  const open = async u => { const buf = await model(u), v = new DataView(buf), n = v.getUint32(12, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, n))).extras; return { J, part: k => new Uint8Array(buf, 28 + n + J.files[k][0], J.files[k][1]) }; };
  const pic = b => createImageBitmap(new Blob([b], { type: b[0] === 82 ? 'image/webp' : 'image/png' }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
  const [{ J, part }, T] = await Promise.all([open(url), open(tex)]), data = await new Response(new Blob([part('gz')]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), arr = ([o, l], T) => new T(data, o, l / T.BYTES_PER_ELEMENT);
  const [atlas, mask, light, cls] = await Promise.all([pic(T.part('atlas')), pic(T.part('mask')), pic(part('light')), J.img.plain ? { width: J.img.plain[0], height: J.img.plain[1], plain: arr(J.img.cls, Uint8Array) } : pic(arr(J.img.cls, Uint8Array))]); return { J, arr, atlas, mask, light, cls };
}
function pixels(im, x = 0, y = 0, w = im.width, h = im.height) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, -x, -y); return g.getImageData(0, 0, w, h).data; }
function sheets({ J, atlas, mask }) {
  const N = J.sheets.length, S = atlas.width / J.cols, out = new Uint8Array(N * S * S * 4);
  for (let i = 0; i < N; i++) { const x = i % J.cols * S, y = Math.floor(i / J.cols) * S, a = pixels(atlas, x, y, S, S), m = pixels(mask, x, y, S, S), o = i * S * S * 4; for (let k = 0; k < S * S * 4; k += 4) { out[o + k] = a[k]; out[o + k + 1] = a[k + 1]; out[o + k + 2] = a[k + 2]; out[o + k + 3] = m[k]; } }
  atlas.close?.(); mask.close?.();
  const t = new THREE.DataArrayTexture(out, S, S, N); t.format = THREE.RGBAFormat; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = LITE ? 2 : 8; t.needsUpdate = true; if (LITE) t.onUpdate = () => { t.image.data = null; }; return t; // a phone cannot spare the second copy once the graphics chip has it
}
const VERT = `attribute vec4 aA; varying float vFl; uniform vec3 uSheet[LAYERS]; flat varying float vGain; flat varying float vCut; varying vec2 vUv; varying vec3 vW; varying vec3 vN; varying float vD; varying vec3 vTint; flat varying float vLay; uniform float uUs; uniform vec3 uSc;
  void main(){
    #ifdef USE_INSTANCING
      mat4 M = modelMatrix * instanceMatrix; vec4 w = M * vec4(position * uSc, 1.0); vN = normalize(mat3(M) * normal);
    #else
      vec4 w = modelMatrix * vec4(position * uSc, 1.0); vN = normal;
    #endif
    vW = w.xyz; vLay = floor(aA.x * 255.0 + .5); float t = aA.y * 255.0 / 128.0, k = (aA.z * 255.0 - 128.0) / 128.0; vec3 sheet = uSheet[int(vLay)]; vCut = sheet.y; vGain = sheet.z; vTint = t * vec3(1.0 + k * .30, 1.0, 1.0 - k * .30);
    float fl = floor(aA.w * 255.0 + .5); vFl = fl > 2.5 ? .45 : fl > 1.5 ? 1.0 : 0.0; vUv = fl > .5 && fl < 1.5 ? vec2(w.x, -w.z) / sheet.x : uv * uUs; vec4 mv = viewMatrix * w; vD = -mv.z; gl_Position = projectionMatrix * mv; }`;
const FRAG = `precision highp sampler2DArray; uniform sampler2DArray map; uniform sampler2D uLM; uniform vec4 uExt; flat varying float vGain; uniform vec3 uSide; uniform vec3 uUp; uniform float uOwn; uniform float uTexel; uniform vec3 fogColor; uniform float fogNear; uniform float fogFar; uniform float uLamp;
  varying float vFl; varying vec2 vUv; varying vec3 vW; varying vec3 vN; varying float vD; varying vec3 vTint; flat varying float vLay; flat varying float vCut; uniform vec4 uHole[3]; uniform vec3 uHoleS[3];
  #ifdef WETTED
  ${WET_GLSL}
  #endif
  void main(){ 
    #ifdef HOLED
      for (int i = 0; i < 3; i++) if (uHoleS[i].z > .5 && vW.y < 2.80) { vec2 h = vW.xz - uHole[i].xy; float a = h.x * uHole[i].z - h.y * uHole[i].w, b = -h.x * uHole[i].w - h.y * uHole[i].z; if (a > .03 && a < uHoleS[i].x - .03 && b > -.03 && b < uHoleS[i].y - .03) { vec3 n = vN; float na = n.x * uHole[i].z - n.z * uHole[i].w, nb = -n.x * uHole[i].w - n.z * uHole[i].z; if (!(vW.y < .062 && n.y > .7 || gl_FrontFacing && (a < .7 && na < -.6 || a > uHoleS[i].x - .7 && na > .6 || b > uHoleS[i].y - .7 && nb > .6))) discard; } }
    #endif
    vec2 p = vUv * SHEET, w = max(fwidth(p), vec2(1e-4)), seam = floor(p + 0.5), s = seam + clamp((p - seam) / w, -0.5, 0.5);
    vec4 t = textureGrad(map, vec3(mix(vUv, s / SHEET, uTexel), vLay), dFdx(vUv), dFdy(vUv)); vec3 n = normalize(vN); float gain = vGain;
    #ifdef CUT
      if (vCut > .5) { if (t.a < .5) discard; t.rgb *= gain; t.a = 1.0; }
    #endif
    float up = clamp(n.y, 0.0, 1.0), flatness = abs(n.y); vec2 q = (vW.xz + n.xz * NEARBY - uExt.xy) / uExt.zw; vec3 e = texture2D(uLM, q).rgb; e = e * e * 1.6;
    // ground takes the lamp straight on; walls take it from the side, strongest below the lamp head
    float h = vW.y, k = flatness > .6 ? (n.y > 0.0 ? 1.0 - smoothstep(1.4, 3.4, h) : .45 * (1.0 - smoothstep(3.0, 7.0, h))) : 1.15 * (1.0 - smoothstep(3.6, 9.5, h)) * (.80 + .20 * smoothstep(0.0, 1.6, h));
    float ao = flatness > .6 ? 1.0 : mix(.74, 1.0, smoothstep(-.1, 1.5, h));
    vec3 L = mix(uSide, uUp, up) * ao + (e * k + vFl * vec3(.62, .46, .26) * (1.15 - .75 * smoothstep(0.0, 34.0, h))) * uOwn * uLamp; vec3 c = t.rgb * mix(vec3(gain) * (0.35 + 0.65 * uOwn), L * vTint, t.a);
    #ifdef BACKS
      if (!gl_FrontFacing) c *= .16; // the inside of a wall, seen through a hairline crack: dark like a joint, not bright sky
    #endif
    #ifdef WETTED
      if (uWet > .001 && n.y > .92 && vW.y < .4) c = wetGround(c, vW, vD);
    #endif
    c = mix(c, fogColor, smoothstep(fogNear, fogFar, vD)); gl_FragColor = vec4(c, 1.0); }`;

// one instanced mesh per kind of prop, refilled with whatever stands near the camera
const REACH = { lamp_sod: 420, lamp_low: 360, lamp_pale: 420, lamp_globe: 420, tree_a: 520, tree_b: 480, tree_c: 540, belisha: 220, signal: 220, aerial: 230, ac: 150, bin: 130, bags: 110, barrier: 260, shelter: 260, phonebox: 260 };
function stock(kind, src, layer, list, mat, cut, isCut) { // cut: the material for see-through sheets, drawn apart so the solid parts never need 'discard'
  const P = [], Nn = [], U = [], A = [], I = [], IC = []; src.updateMatrixWorld(true); src.traverse(o => { if (!o.isMesh) return; const g = o.geometry, k = P.length / 3, q = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(o.matrixWorld), l = layer(o.material.name); for (let i = 0; i < g.attributes.position.count; i++) { q.fromBufferAttribute(g.attributes.position, i).applyMatrix4(o.matrixWorld); P.push(q.x, q.y, q.z); q.fromBufferAttribute(g.attributes.normal, i).applyMatrix3(nm).normalize(); Nn.push(q.x, q.y, q.z); U.push(g.attributes.uv.getX(i), 1 - g.attributes.uv.getY(i)); A.push(l, 128, 128, 0); } for (const i of g.index.array) (isCut(l) ? IC : I).push(i + k); }); const nSolid = I.length; for (const i of IC) I.push(i);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(Nn, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('aA', new THREE.BufferAttribute(new Uint8Array(A), 4, true)); g.setIndex(I); if (nSolid) g.addGroup(0, nSolid, 0); if (IC.length) g.addGroup(nSolid, IC.length, 1);
  const n = list.length / 5, near = new Near(), M = new Float32Array(n * 16), m4 = new THREE.Matrix4(), e = new THREE.Euler(), v = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
  for (let i = 0; i < n; i++) { const [x, y, z, a, s] = list.subarray(i * 5, i * 5 + 5); m4.compose(v.set(x, y, z), q.setFromEuler(e.set(0, a, 0)), sc.setScalar(s)); M.set(m4.elements, i * 16); near.add(x, z, i); }
  const im = new THREE.InstancedMesh(g, [mat, cut], Math.min(n, 900)), far = REACH[kind] || (kind.startsWith('car_') ? 330 : 150); im.frustumCulled = false; im.count = 0; im.name = 'prop_' + kind; im.far = far;
  im.fill = (x, z) => { let c = 0; const a = im.instanceMatrix.array, cap = a.length / 16, far = im.far * EASE.reach; for (const i of near.in(x, z, far)) { const dx = M[i * 16 + 12] - x, dz = M[i * 16 + 14] - z; const d = Math.sqrt(dx * dx + dz * dz); if (c < cap && d < far) { a.set(M.subarray(i * 16, i * 16 + 16), c * 16); const k = Math.min(1, (far - d) / (far * .16)); if (k < 1) for (let j = 0; j < 11; j++) a[c * 16 + j] *= k; c++; } } im.count = c; im.visible = c > 0; im.instanceMatrix.clearUpdateRanges?.(); im.instanceMatrix.needsUpdate = true; };
  return im;
}

export async function buildLondon(scene, textures, D) {
  Object.assign(TINT, TINTS);
  worldBegin(textures); const W = worldFinish(scene), phys = W.phys, url = f => new URL(`../assets/london/${f}`, import.meta.url).href, up = f => new URL(`../assets/${f}/${f}.glb`, import.meta.url).href, [K, props, land, people, cars, est, sk, rk, dk, bk, ck, fk] = await Promise.all([unpack(url('city.glb'), url('sheets.glb')), loadKit(url('props.glb')), loadKit(url('landmarks.glb'), true), loadKit(up('people')), loadKit(up('vehicles')), loadKit(up('estate'), true), loadKit(url('shots.glb'), true), loadKit(url('rooms.glb'), true), loadKit(url('docks.glb'), true), fleetKit(), loadKit(url('club.glb')), loadKit(url('fuel.glb'), true)]), { J, arr } = K, [X0, Z0, X1, Z1] = J.extent, N = J.sheets.length;
  const map = sheets(K), lm = new THREE.DataTexture(new Uint8Array(pixels(K.light).buffer), K.light.width, K.light.height, THREE.RGBAFormat); lm.magFilter = lm.minFilter = THREE.LinearFilter; lm.needsUpdate = true;
  const defs = { LAYERS: N, NEARBY: '1.1', SHEET: map.image.width.toFixed(1) }, shared = { map: { value: map }, uLM: { value: lm }, uExt: { value: new THREE.Vector4(X0, Z0, K.light.width, K.light.height) }, uSheet: { value: J.sheets.map(s => new THREE.Vector3(s[1], s[3], s[2])) }, uLamp: { value: 1 }, uHole: HOLE, uHoleS: { value: HOLE.size }, fogColor: { value: new THREE.Color() }, fogNear: { value: 1 }, fogFar: { value: 100 } }, mats = new Map();
  const mat = (g, s, us) => { const k = g + s + us; if (mats.has(k)) return mats.get(k); const m = new THREE.ShaderMaterial({ defines: { ...defs, BACKS: 1, WETTED: 1 }, side: THREE.DoubleSide, vertexShader: VERT, fragmentShader: FRAG, fog: true, uniforms: { ...shared, uUs: { value: us * 32767 }, uSc: { value: new THREE.Vector3().setScalar(s) } }, polygonOffset: g === 'p', polygonOffsetFactor: -2, polygonOffsetUnits: -4 }); Object.assign(m.uniforms, AMBIENT, WET); mats.set(k, m); return m; };
  const city = new THREE.Group(); city.name = 'city'; scene.add(city); const small = [];
  for (const c of J.chunks) {
    const g = new THREE.BufferGeometry(), at = (r, T, n, norm) => new THREE.BufferAttribute(arr(r, T), n, norm);
    const pos = new THREE.BufferAttribute(arr(c.P, Int16Array), 4, false); g.setAttribute('position', pos); g.setAttribute('normal', at(c.N, Int8Array, 4, true)); g.setAttribute('uv', at(c.U, Int16Array, 2, true)); g.setAttribute('aA', at(c.A, Uint8Array, 4, true)); g.setIndex(new THREE.BufferAttribute(arr(c.I, c.n > 65535 ? Uint32Array : Uint16Array), 1));
    // positions are whole centimetres from the square's middle; the bounds below are in the same units
    const lo = new THREE.Vector3(...c.lo), hi = new THREE.Vector3(...c.hi), mid = lo.clone().add(hi).multiplyScalar(.5); g.boundingBox = new THREE.Box3(lo, hi); g.boundingSphere = new THREE.Sphere(mid, hi.distanceTo(mid));
    const m = new THREE.Mesh(g, mat(c.g, c.s, c.us)); m.position.set(c.o[0], 0, c.o[1]); m.updateMatrix(); m.matrixAutoUpdate = false; m.renderOrder = c.g === 'p' ? 1 : 0; city.add(m); if (c.g !== 's') small.push([m, c.o[0], c.o[1], c.g === 'p' ? 460 : 330]);
  }
  // ---- ground heights and collision
  const CW = K.cls.width, CH = K.cls.height, cls = K.cls.plain || new Uint8Array(CW * CH); if (!K.cls.plain) { const p = pixels(K.cls); for (let i = 0; i < cls.length; i++) cls[i] = p[i * 4]; }
  const at = (x, z) => { const i = Math.floor((z - Z0) * 2), j = Math.floor((x - X0) * 2); return i >= 0 && i < CH && j >= 0 && j < CW ? cls[i * CW + j] : 0; };
  // ---- the finished estate (video shots A-H) stands on Mill Street, in place of the real blocks there
  const [ex, ez, er] = J.estate, ec = Math.cos(er), es = Math.sin(er), eOut = (x, z) => [ex + x * ec + z * es, ez - x * es + z * ec], eIn = (x, z) => [(x - ex) * ec - (z - ez) * es, (x - ex) * es + (z - ez) * ec], inEstate = (x, z) => x > -13 && x < 3.4 && z > -43.6 && z < 44 || x > 3.3 && x < 53 && z > -34 && z < 52 || x > 3.3 && x < 10.6 && z > -43.6 && z < -33;
  const eg = new THREE.Group(); eg.position.set(ex, 0, ez); eg.rotation.y = er; scene.add(eg); for (const [n, o] of Object.entries(est.parts)) if (!/^(far_|tree_far|tree_big_[0-6]|kit_edges|prop_parkrail|kit_ground_north)/.test(n)) eg.add(o);
  { const m = est.parts.kit_ground_street; m.traverse(o => { if (!o.isMesh) return; const g = o.geometry, p = g.attributes.position, ix = g.index.array, keep = []; for (let i = 0; i < ix.length; i += 3) { let x = 0, z = 0; for (let k = 0; k < 3; k++) { x += p.getX(ix[i + k]) / 3; z += p.getZ(ix[i + k]) / 3; } if (inEstate(x, z)) keep.push(ix[i], ix[i + 1], ix[i + 2]); } g.setIndex(keep); }); } wallBeam(eg);
  estateBoxes((x, z, w, d, r, y0, y1) => { const [a, b] = eOut(x, z); phys.add(a, b, w, d, r + er, y0, y1, 'estate'); });
  phys.base = (x, z) => { if (Math.abs(x - ex) < 80 && Math.abs(z - ez) < 80) { const [a, b] = eIn(x, z); if (inEstate(a, b)) return estateBase(a, b); } const c = at(x, z); return c === 1 ? -.08 : c === 2 ? (at(x + .9, z) !== 2 || at(x - .9, z) !== 2 || at(x, z + .9) !== 2 || at(x, z - .9) !== 2 || at(x + .7, z + .7) !== 2 || at(x - .7, z - .7) !== 2 || at(x + .7, z - .7) !== 2 || at(x - .7, z + .7) !== 2 ? .05 : WATER) : c === 4 ? .05 : .05; };
  { const a = arr(J.col, Float32Array); for (let i = 0; i < a.length; i += 7) phys.add(a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4], a[i + 5], a[i + 6], 'city'); }
  // ---- the Thames
  const wt = arr(J.water, Float32Array), wp = new Float32Array(wt.length / 2 * 3), wg = new THREE.BufferGeometry(); for (let i = 0; i < wt.length / 6; i++) { const a = [0, 1, 2].map(k => [wt[i * 6 + k * 2], -wt[i * 6 + k * 2 + 1]]), cw = (a[1][0] - a[0][0]) * (a[2][1] - a[0][1]) - (a[2][0] - a[0][0]) * (a[1][1] - a[0][1]) < 0; (cw ? [0, 2, 1] : [0, 1, 2]).forEach((k, j) => wp.set([a[k][0], a[k][1], 0], i * 9 + j * 3)); }
  wg.setAttribute('position', new THREE.BufferAttribute(wp, 3)); wg.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(wp.length).map((_, i) => i % 3 === 2 ? 1 : 0), 3));
  const wat = water(scene, wg, [0, WATER, 0]), G = 16, gw = Math.ceil((X1 - X0) / G), gh = Math.ceil((Z1 - Z0) / G), wd = new Float32Array(gw * gh).fill(999); // how far the water is from each 16 m square
  for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) if (at(X0 + (i + .5) * G, Z0 + (j + .5) * G) === 2) wd[j * gw + i] = 0;
  for (const s of [1, -1]) for (let a = 0; a < gw * gh; a++) { const q = s > 0 ? a : gw * gh - 1 - a, i = q % gw, j = (q - i) / gw; for (const [u, v, d] of [[-s, 0, 1], [0, -s, 1], [-s, -s, 1.41], [s, -s, 1.41]]) if (i + u >= 0 && i + u < gw && j + v >= 0 && j + v < gh) wd[q] = Math.min(wd[q], wd[(j + v) * gw + i + u] + d * G); }
  const wet = (x, z) => wd[Math.max(0, Math.min(gh - 1, Math.floor((z - Z0) / G))) * gw + Math.max(0, Math.min(gw - 1, Math.floor((x - X0) / G)))]; wat.near = cam => cam.position.y > 14 || wet(cam.position.x, cam.position.z) < 90;
  wat.hide.push(...small.map(s => s[0]));
  // ---- street props and parked cars
  const layer = n => { const i = J.sheets.findIndex(s => s[0] === n); if (i < 0) console.warn('no sheet for', n); return Math.max(0, i); }, [pm, pmc] = [{}, { CUT: 1 }].map(d => new THREE.ShaderMaterial({ defines: { ...defs, NEARBY: '.25', ...d }, vertexShader: VERT, fragmentShader: FRAG, fog: true, side: THREE.DoubleSide, uniforms: { ...shared, uUs: { value: 1 }, uSc: { value: new THREE.Vector3(1, 1, 1) } } })); Object.assign(pm.uniforms, AMBIENT); Object.assign(pmc.uniforms, AMBIENT);
  const young = (k, A) => { if (k.startsWith('tree_')) for (let i = 0; i < A.length; i += 5) for (const [x, z, m] of YOUNG) if (Math.hypot(A[i] - x, A[i + 2] - z) < 2) A[i + 4] = Math.min(A[i + 4], m); return A; };
  const stocks = Object.entries(J.props).map(([k, [ref]]) => stock(k, k.startsWith('car_') ? vehicle(cars, k.slice(4)) : props.parts[k], layer, young(k, arr(ref, Float32Array)), pm, pmc, l => J.sheets[l][3] > .5)); for (const s of stocks) scene.add(s); { // a dark patch under every parked car
    const P = Object.entries(J.props).filter(([k]) => k.startsWith('car_')).flatMap(([k, [ref]]) => [...arr(ref, Float32Array)].map((v, i) => i % 5 === 4 ? (k === 'car_hatch' ? .84 : k === 'car_cab' ? 1.04 : 1) : v)), n = P.length / 5, near = new Near(), im = new THREE.InstancedMesh(shadeGeo(1.7, 4.4), shadeMat(), 260), o = new THREE.Object3D(); for (let i = 0; i < n; i++) near.add(P[i * 5], P[i * 5 + 2], i); im.frustumCulled = false; im.renderOrder = 2; im.name = 'prop_shade';
    im.fill = (x, z) => { let c = 0; for (const i of near.in(x, z, 150)) { if (c >= 260) break; const [X, Y, Z, a, k] = P.slice(i * 5, i * 5 + 5); if (Math.hypot(X - x, Z - z) > 150) continue; o.position.set(X, Y, Z); o.rotation.y = a; o.scale.z = k; o.updateMatrix(); im.setMatrixAt(c++, o.matrix); } im.count = c; im.visible = c > 0; im.instanceMatrix.needsUpdate = true; }; stocks.push(im); scene.add(im); } wat.hide.push(...stocks.filter(s => !/tree|lamp/.test(s.name)));
  // ---- landmarks. The far ones stand on their true bearings, but nearer and smaller by the same amount, so they stay inside the view
  const LM = Object.fromEntries(D.landmarks.map(l => [l.id, l])), farMats = [], big = new Map(), own = m => { if (!big.has(m)) { const c = m.clone(); c.uniforms.map.value = m.uniforms.map.value; Object.assign(c.uniforms, AMBIENT); c.fog = false; big.set(m, c); farMats.push(c); } return big.get(m); };
  const put = (names, x, z, r = 0, s = 1, y = 0) => { const g = new THREE.Group(); for (const n of names) g.add(land.parts[n]); g.traverse(o => { if (o.isMesh) o.material = own(o.material); }); g.position.set(x, y, z); g.rotation.y = r; g.scale.setScalar(s); scene.add(g); return g; };
  put(['shard'], LM.shard.x, LM.shard.z, LM.shard.r); put(['gherkin'], LM.gherkin.x, LM.gherkin.z, LM.gherkin.r); put(['cheesegrater'], LM.cheesegrater.x, LM.cheesegrater.z, LM.cheesegrater.r); put(['tb_towers', 'tb_iron'], 217.2, 81.1, Math.atan2(75.4, 32.3));
  // Westminster, the Eye and Canary Wharf are moved from their true bearings to the ends of the visible river: otherwise the buildings hide them
  put(['westminster'], -1920, -365, -Math.PI / 2, .85); put(['eye'], -1650, -85, 1.75, .9); Object.assign(sk.parts, dk.parts); scene.add(sk.scene, dk.scene); // the docks and St Paul's come with the video shots: from its true place the dome cannot be seen over the City
  for (const n of ['L_far', 'P_dome']) sk.parts[n].traverse(o => { if (o.isMesh) o.material = own(o.material); });
  // ---- lamp glows
  const dot = glow(64, 64, (u, v) => Math.pow(Math.max(0, 1 - Math.hypot(u - .5, v - .5) * 2), 2.4)), halo = glows(scene, dot, [...J.lamps.filter(l => !['avi', 'red', 'green'].includes(l[3])), ...ELAMPS.map(([x, y]) => { const [a, b] = eOut(x + .5, -y); return [a, 5.22, b, 'low']; })].map(([x, y, z, k]) => { const [s, r, g, b] = HALO[k]; return [x, y, z, s, s, r, g, b]; }));

  // ---- map screen: 1 px = 1 m
  const mc = document.createElement('canvas'); mc.width = 1610 - X0; mc.height = Z1 - Z0; { const g = mc.getContext('2d'), im = g.createImageData(X1 - X0, mc.height), C = [[0x55, 0x53, 0x5a], [0x34, 0x33, 0x3a], [0x16, 0x30, 0x4e], [0x7a, 0x6a, 0x58], [0x2c, 0x44, 0x2a]]; for (let y = 0; y < mc.height; y++) for (let x = 0; x < im.width; x++) { const c = C[cls[Math.min(CH - 1, y * 2) * CW + Math.min(CW - 1, x * 2)]] || C[0]; im.data.set([...c, 255], (y * im.width + x) * 4); } g.fillStyle = '#26301c'; g.fillRect(0, 0, mc.width, mc.height); g.fillStyle = '#16304e'; g.beginPath(); for (const [x, z] of [[1000, 313], [1326, 313], [1326, 1078], [1072, 1078], [1072, 800], [1040, 690], [1000, 608]]) g.lineTo(x - X0, z - Z0); g.fill(); g.putImageData(im, 0, 0); g.save(); g.translate(1330 - X0, 909 - Z0); g.scale(1, -1); for (const [col, x0, y0, x1, y1] of [['#16304e', 40.6, -60, 262, 170], ['#55535a', 12.8, -52, 40.6, 252], ['#34333a', 22.7, -62, 31.5, 262], ['#55535a', 40.6, 170, 260, 180], ['#26301c', 76.5, -80, 262, 96], ['#55535a', 76.5, 38, 85, 96], ['#55535a', 85, 80, 260, 96], ['#8a8890', 129, 96, 133, 170]]) { g.fillStyle = col; g.fillRect(x0, y0, x1 - x0, y1 - y0); } g.restore(); g.save(); g.translate(ex - X0, ez - Z0); g.rotate(-er); for (const [col, ...r] of [['#34333a', -7.6, -43.6, 7.5, 87.6], ['#7a6a58', 3.36, 0, 7, 37.5], ['#7a6a58', 3.36, -43.5, 7, 36], ['#5e4a40', 10.4, 4.2, 4, 31.8], ['#5e4a40', 47, -34, 6, 80]]) { g.fillStyle = col; g.fillRect(...r); } g.restore(); } mc.OX = -X0; mc.OZ = -Z0;
  const named = D.roads.filter(r => r.n);
  const zoneAt = (x, z) => { const zn = SH.zone(x, z); if (zn) return zn; { const [a, b] = eIn(x, z); if (inEstate(a, b)) return a > 3.36 && a < 10.36 && b > -28.5 && b < -15.4 ? 'The Launderette' : 'Northfield Parade'; } if (z < -150 && z > -350 && x < 150 && at(x, z) === 2) return 'The Thames'; let b = null, bd = 1e9; for (const p of D.places) { const d = Math.hypot(p.x - x, p.z - z); if (d < bd) { bd = d; b = p; } } return b ? b.n : ''; };
  const streetAt = (x, z) => { let b = '', bd = 18; for (const r of named) for (let i = 1; i < r.p.length; i++) { const [ax, az] = r.p[i - 1], [bx, bz] = r.p[i], l = (bx - ax) ** 2 + (bz - az) ** 2 || 1, t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / l)), d = Math.hypot(ax + (bx - ax) * t - x, az + (bz - az) * t - z); if (d < bd) { bd = d; b = r.n; } } return b; };
  const LA = arr(J.lights, Float32Array), LN = new Near(), lights = []; for (let i = 0; i < LA.length; i += 8) LN.add(LA[i], LA[i + 2], [...LA.subarray(i, i + 8)]); for (const [x, y] of ELAMPS) { const [a, b] = eOut(x + .5, -y); LN.add(a, b, [a, 5.2, b, 430, 1, .52, .12, 1]); }
  const NAMES = ['mac', 'hoodie', 'puffer', 'denim', 'check', 'parka', 'polo', 'leather', 'tracky', 'velour', 'wrap', 'skirt', 'bomber', 'navy', 'trackie', 'river', 'jacket', 'washed'], crowd = new People(scene, people, lights, phys, J.walk, clearDoors(J.idle, J.rooms, phys), NAMES), flow = new Flow(scene, cars, lights, J.roads, ['bus', 'cab', 'hatch', 'saloon00', 'cab', 'saloon80', 'bus', 'hatch', 'moped', 'saloon80b', 'saloon00', 'cab', 'hatch', 'bus', 'saloon00', 'hatch', 'saloon80', 'cab', 'moped', 'saloon80b']), rail = new Line(scene, cars, lights, J.train, J.trainY);
  // ---- boats: loops that keep to one reach each (nothing tall fits under the bridges), HMS Belfast at her berth, others tied up
  const boats = fleet(scene, bk, dot, WATER, [
    { pts: [[1078, 700], [1072, 611], [1088, 520], [1150, 440], [1250, 470], [1270, 600], [1240, 740], [1120, 760], [1078, 700]], r: 26, v: 2.6, s: [1072, 614], tow: [['boat', 0]] },
    { pts: [[-320, -180], [-150, -138], [40, -52], [112, 0], [70, 66], [-60, 8], [-190, -44], [-330, -72], [-520, -100], [-535, -205], [-320, -180]], r: 38, v: 5.5, s: .45, tow: [['riverbus', 0]] },
    { pts: [[-300, -145], [-170, -108], [30, -18], [20, 4], [-160, -76], [-320, -112], [-470, -132], [-480, -165], [-300, -145]], r: 16, v: 2.2, s: .1, tow: [['boat', 0]] },
    { pts: [[480, 112], [640, 205], [800, 282], [935, 340], [930, 452], [780, 432], [640, 385], [520, 272], [400, 214], [300, 180], [318, 62], [480, 112]], r: 50, v: 2.4, s: .1, tow: [['tug', 0], ['bargeA', 28], ['bargeB', 56]] },
    { pts: [[500, 165], [640, 243], [800, 322], [880, 352], [880, 402], [790, 390], [660, 345], [545, 252], [455, 208], [398, 192], [392, 130], [455, 136], [500, 165]], r: 24, v: 5, s: .6, tow: [['riverbus', 0]] },
    { pts: [[-780, -236], [-725, -236], [-712, -140], [-850, -150], [-845, -240], [-780, -236]], r: 26, v: 3.4, s: .2, tow: [['launch', 0]] }],
    BERTHS);
  const SH = shots(scene, sk, people, cars, lights, phys, crowd, flow, rail, dot, J.lamps.filter(l => l[3] === 'avi'), boats), base0 = phys.base; const fuel = new Fuel(scene, fk, SH.more, SH.peds.list); phys.base = (x, z) => SH.base(x, z) ?? fuel.base(x, z) ?? base0(x, z); flow.ready(phys); flow.sig = new Signals(scene, dot, arr(J.props.signal[0], Float32Array), flow);
  // ---- shops: the estate's own rooms, and one room per trade for every open front on the streets
  const swing = shopDoors(ESHOPS, est.parts); shopStaff(ESHOPS, (who, x, z, a, pose) => { const [X, Z] = eOut(x, z), p = SH.more.add(who, { x: X, z: Z, yaw: a * P / 180 + P / 2 + er, y: .07, pose }); SH.peds.list.push(p); return p; });
  for (const s of Object.values(ESHOPS)) for (const [x, y, z, e, r, g, b] of s.lights) { const [a, c] = eOut(x, z); LN.add(a, c, [a, y, c, e, r, g, b, 0]); }
  const HS = HSHOPS.filter(h => h[0]).map(([n, x, y, rot, w, k]) => { const t = SH.T[n], [a, b] = t.to(x, y); return [a, b, rot * P / 180 - t.p, w, 0, k]; }), shops = new Shops(scene, rk, [...J.rooms, ...HS], phys, lights, SH.more, SH.peds.list);
  const club = shops.shell.club = new Club(scene, ck, people, SH.T.M, SH.peds.list, crowd.player);
  crowd.camera = { position: new THREE.Vector3(), matrixWorld: new THREE.Matrix4() }; wat.hide.push(...crowd.list.map(p => p.g), ...flow.cars.map(c => c.g), ...SH.objs, SH.shine, ...boats.wakes, ...Object.entries(sk.parts).filter(([n]) => /^(K|M|JI|O|P)_(?!dome)|_ground|_decal/.test(n)).map(([, o]) => o)); SH.dock.hide.push(...wat.hide, wat, city); wat.hide.push(SH.dock); { const n0 = wat.near; wat.near = cam => cam.position.x > 1290 ? cam.position.x < 1372 : n0(cam); }
  // saved viewpoints for the number keys: the estate's video shots, then real London sights (walk: where you stand when you move off)
  const refs = {}; for (const k of ['A', 'B', 'G', 'H']) { const r = EREFS[k], [a, b] = eOut(r.pos[0], r.pos[2]), [c, d] = eOut(k === 'H' ? r.pos[0] : Math.max(-12.5, r.pos[0]), r.pos[2]); refs[k] = { ...r, pos: [a, r.pos[1], b], yaw: r.yaw + er, walk: [c, d, .3, r.yaw + er, 0] }; }
  for (const [n, x, z, yaw, pitch] of SIGHTS) refs[n] = { pos: [x, phys.ground(x, z, .3) + 1.62, z], yaw, pitch, fov: 62, walk: [x, z, .3, yaw, pitch] };
  Object.assign(refs, SH.refs); refs['Basement Nine'] = club.ref; refs['petrol station'] = fuel.ref; { const w = refs.J.walk, y = w[3], x = w[0] - Math.sin(y) * 1.5 + Math.cos(y) * .9, z = w[1] - Math.cos(y) * 1.5 - Math.sin(y) * .9; refs['a fox in the rain'] = { pos: [x, 1.55, z], yaw: y, pitch: -.05, fov: 62, mood: 'night', weather: 1, walk: [x, z, .1, y, -.05] }; } // Shift + number: the other nine video shots
  const puddles = new Wet(phys), cones = new Cones(scene); wat.hide.push(cones.mesh, cones.moths); const foxes = new Foxes(scene, fk, lights, phys, crowd, fuel.seat); foxes.avoid = (x, z, y) => fuel.indoors(x, z, y); wat.hide.push(...foxes.list.map(f => f.g), fuel.g);
  let fx = 1e9, fz = 1e9, lt = 0; const refill = (x, z) => { fx = x; fz = z; for (const s of stocks) s.fill(x, z); }, relit = (x, z) => { lights.length = 0; for (const l of LN.in(x, z, 150)) lights.push(l); };
  // after any drop too high to climb back up: is there still a way out, walking, jumping or dropping further? Closed back yards, slots between walls and sunken roofs have none, so you go back to where you jumped from (unless you can walk back there yourself)
  const shut = (X, Z, Y, S, max, back) => { const seen = new Set(['0,0']), q = [[0, 0, Y]], p = { x: 0, z: 0 }; for (let h = 0; h < q.length; h++) { if (q.length > max) return false; const [i, j, y] = q[h]; if (back && Math.abs(X + i * S - back[0]) <= S && Math.abs(Z + j * S - back[2]) <= S && Math.abs(y - back[1]) < .5) return false; for (const [a, b] of [[i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]]) { const k = a + ',' + b; if (seen.has(k)) continue; const x = X + a * S, z = Z + b * S; p.x = x; p.z = z; phys.resolve(p, .31, y + .72, y + 2.4); if (Math.hypot(p.x - x, p.z - z) > .03) continue; const g = phys.ground(x, z, y + .72); if (g < -1) continue; seen.add(k); q.push([a, b, g]); } } return true; };
  let stood = null, was = null; const landed = me => { if (was && Math.hypot(me.x - was[0], me.z - was[1]) > 3) stood = null; was = [me.x, me.z]; if (!me.grounded) return; if (stood && stood[1] - me.y > 1.2 && me.y > -1 && shut(me.x, me.z, me.y, .8, 12000, stood) && shut(me.x, me.z, me.y, .3, 40000, stood)) { [me.x, me.y, me.z] = stood; was = [me.x, me.z]; me.vx = me.vy = me.vz = 0; return; } stood = [me.x, me.y, me.z]; };
  let cull = 0, dry = null; const tick = (dt, cam, me) => { const below = me && club.where(me.x, me.z, me.y); if (me) { if (!below) landed(me); if (me.y < -2 && dry && !below) { me.x = dry[0]; me.z = dry[1]; me.y = .3; me.vx = me.vy = me.vz = 0; } else if (me.grounded && me.y > -.3 && !below) dry = [me.x, me.z]; } est.parts.spin_drum.rotation.z -= dt * 3.4; if (Math.hypot(cam.x - fx, cam.z - fz) > 7) refill(cam.x, cam.z); if ((lt -= dt) < 0) { lt = 1; relit(cam.x, cam.z); shops.light(); } if (me) { const [a, b] = eIn(me.x, me.z); swing(dt, a, b); } shops.tick(dt, me, cam); if (flow.camera) crowd.camera = flow.camera; SH.tick(dt, cam, me); fuel.tick(dt, me, cam); club.tick(dt, me, cam, flow.camera, lights, world.beat?.()); if (club.left) { club.left = false; lt = 0; } { const e = flow.camera?.matrixWorld.elements, h = e ? Math.hypot(e[8], e[10]) || 1 : 1; if (e && !club.deep) { puddles.tick(dt, cam, -e[8] / h, -e[10] / h, lights, shared.uLamp.value > .5, flow.cars, flow.sig?.heads); cones.tick(dt, cam, lights, WET.uWet.value > .95); foxes.on = shared.uLamp.value > .5; foxes.tick(dt, cam, me, [-e[8] / h, -e[10] / h]); } } boats.tick(dt); wat.material.uniforms.uTime.value += dt; if ((cull -= dt) <= 0) { cull = .25; for (const [m, x, z, d] of small) m.visible = Math.max(Math.abs(cam.x - x), Math.abs(cam.z - z)) - 64 < d; } };
  const world = { ...W, boats, shops, club, fuel, foxes, dry: (x, z, y) => club.dry(x, z) && y < 9 || fuel.dry(x, z, y) || shops.on.some(s => { const [u, v] = s.from(x, z); return v > .05 && v < s.R.D && u > 0 && u < s.R.W && y < 6; }) || Math.abs(x - ex) < 60 && Math.abs(z - ez) < 60 && y < 6 && estateIndoors(...eIn(x, z)), indoors: (x, z, y) => { if (club.where(x, z, y)) return 'club'; if (fuel.indoors(x, z, y)) return true; if (y > 2.5 || Math.abs(x - ex) > 80 || Math.abs(z - ez) > 80) return false; const [a, b] = eIn(x, z); return estateIndoors(a, b); }, wet: (x, z) => x > 1300 ? 30 : wet(x, z), chunks: null, city, zoneAt: (x, z) => club.in ? 'Basement Nine' : fuel.on(x, z) ? 'Brimful Services' : zoneAt(x, z), streetAt: (x, z) => club.in ? 'Under ' + streetAt(x, z) : streetAt(x, z), at, blocks: [], zones: [], mapCanvas: mc, labels: D.places.map(p => ({ name: p.n, x: p.x, z: p.z })), attribution: D.attribution, bounds: [X0 + 2, X1 - 2, Z0 + 2, Z1 - 2], spawn: { x: eOut(-9.4, -18)[0], z: eOut(-9.4, -18)[1], yaw: er - .75 }, refs, raw: true, mood: 'dusk', shut, boundsAt: x => x > 1150 ? [1325, 1592, 649, 969] : null, stage: s => { if (s !== 'a fox in the rain') return SH.stage(s); const [x, z, , y] = refs[s].walk, at = (f, r) => [x - Math.sin(y) * f + Math.cos(y) * r, z - Math.cos(y) * f - Math.sin(y) * r], a = at(8.2, -2.1), b = at(7.2, 2.6); foxes.show(...a, Math.atan2(b[0] - a[0], b[1] - a[1]), path([a, b, at(30, 2.4)])); }, shots: SH, life: { peds: SH.peds, traffic: SH.traffic, train: rail }, stocks, small, refill, sheetNames: J.sheets.map(s => s[0]), tick, water: wat,
    onMood(n, p) { club.mood(p); const v = p.lamps > .5 ? 1 : 0; for (const m of farMats) { m.uniforms.fogColor.value.set(p.fog); m.uniforms.fogNear.value = p.near * 3; m.uniforms.fogFar.value = p.far * 3.2; } for (const o of [halo, SH.shine, SH.red]) o.material.uniforms.uAmt.value = v; boats.lights(v); shared.uLamp.value = v; cones.amt.value = v; { const f = new THREE.Color(p.fog); v ? WET.uWS.value.set(f.r, f.g, f.b).multiplyScalar(1.1) : WET.uWS.value.set(f.r, f.g, f.b).multiplyScalar(.24); } for (const w of [wat, SH.dock]) { const u = w.material.uniforms; u.uBoost.value = v ? n === 'violet' || n === 'magenta' || n === 'purple' ? .35 : w === wat ? 2.6 : 3.4 : 0; u.uBase.value.set(...(v ? n === 'violet' || n === 'magenta' || n === 'purple' ? [.03, .022, .04] : n === 'navy' || n === 'indigo' ? [.004, .007, .014] : [.010, .009, .013] : [.09, .10, .10])); } } };
  return shops.world = world;
}
