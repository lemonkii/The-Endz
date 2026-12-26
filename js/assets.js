// Loads Blender-made GLBs and gives every mesh the PS2-style material.
// COLOR_0 from Blender: RGB = the asset's own baked light (stored at 1/BAKE), A = ambient occlusion.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { LITE, model } from './device.js';
import { WET, WET_GLSL } from './wet.js';

const BAKE = 0.5;
export const OPEN = LITE ? 4 : 7; // how many shops can stand open round you at once
const SLOTS = Array.from({ length: OPEN });
// sheets named glow_* are painted at the brightness you see (lit shops, windows, far towers); this scales single ones
export const GLOW = { glow_shop_fone: 0.34, glow_shop_grocer: 0.85, glow_vape_glass: 1.8, glow_laund_wall: 0.42, glow_washer: 0.5, glow_laund_sign: 0.85, glow_laund_sill: 0.7, glow_tower_a: 0.36, glow_tower_b: 0.36, glow_shop_pound: 0.6, glow_shop_offy: 0.6, lit_far: 1.6, lit_slab: 0.85, glow_train: 0.4, glow_train_r: 0.4, glow_train_r_face: 0.7 };
// ambient light by direction, set per mood; shared by every asset material
export const AMBIENT = { uSide: { value: new THREE.Vector3() }, uUp: { value: new THREE.Vector3() }, uOwn: { value: 1 }, uTexel: { value: 1 } };
const VERT = `attribute vec4 color; varying vec2 vUv; varying vec3 vL; varying float vD; varying vec3 vWP; uniform vec3 uSide; uniform vec3 uUp; uniform float uOwn; uniform vec3 uAdd; uniform vec3 uKey; uniform vec3 uKeyDir;
  #include <common>
  #include <skinning_pars_vertex>
  void main(){ vUv = uv; vec3 objectNormal = normal; vec3 transformed = position;
    #include <skinbase_vertex>
    #include <skinnormal_vertex>
    #include <skinning_vertex>
    vec3 n = normalize(mat3(modelMatrix) * objectNormal); float ao = mix(0.74, 1.0, color.a);
    vL = mix(uSide, uUp, clamp(n.y, 0.0, 1.0)) * ao + color.rgb * ${BAKE.toFixed(2)} * uOwn + (uAdd * (0.65 + 0.35 * n.y) + uKey * max(0.0, dot(n, uKeyDir))) * ao * uOwn;
    #ifdef USE_SKINNING // people: the lamp wraps round them, so a face turned away from it is dim, not black
      vL += (uKey * (.26 + .20 * clamp(dot(n, uKeyDir), -1.0, 0.0)) + uAdd * .25) * ao * uOwn; vL = max(vL, vec3(.045, .043, .050));
    #endif
    vWP = (modelMatrix * vec4(transformed, 1.0)).xyz; vec4 mv = modelViewMatrix * vec4(transformed, 1.0); vD = -mv.z; gl_Position = projectionMatrix * mv; }`;
// texel-snapped sampling: hard "Closest" pixels up close (as in the tutorial), mipmaps far away so nothing shimmers
// 'discard' only where it is needed: on some graphics cards a shader that merely contains one drops random square patches of solid walls
const FRAG = `uniform sampler2D map; uniform float uCut; uniform float uGlow; uniform float uLit; uniform float uTint; uniform float uOwn; uniform float uTexel; uniform vec2 uSize; uniform vec3 fogColor; uniform float fogNear; uniform float fogFar;
  varying vec2 vUv; varying vec3 vL; varying float vD; varying vec3 vWP; uniform vec4 uRoom; uniform vec2 uRoomS; uniform vec4 uHole[${OPEN}]; uniform vec3 uHoleS[${OPEN}];
  #ifdef WETTED
  ${WET_GLSL}
  #endif
  void main(){ 
    #ifdef ROOM
      { vec2 c = cameraPosition.xz - uRoom.xy, h = vWP.xz - uRoom.xy; float ca = c.x * uRoom.z - c.y * uRoom.w, cb = -c.x * uRoom.w - c.y * uRoom.z, a = h.x * uRoom.z - h.y * uRoom.w, b = -h.x * uRoom.w - h.y * uRoom.z; // a room is seen from inside it, or through its own front: never through the side of the block
        if (cb < .1) { float x = mix(ca, a, clamp((.1 - cb) / max(b - cb, .001), 0., 1.)); if (b > .1 && (x < 0. || x > uRoomS.x)) discard; } else if (ca < -.02 || ca > uRoomS.x + .02 || cb > uRoomS.y + .02) discard; }
    #endif
    #ifdef HOLED
      for (int i = 0; i < ${OPEN}; i++) if (uHoleS[i].z > .5 && vWP.y < 2.80) { vec2 h = vWP.xz - uHole[i].xy; float a = h.x * uHole[i].z - h.y * uHole[i].w, b = -h.x * uHole[i].w - h.y * uHole[i].z; if (a > .03 && a < uHoleS[i].x - .03 && b > -.03 && b < uHoleS[i].y - .03) { vec3 n = normalize(cross(dFdx(vWP), dFdy(vWP))); float na = n.x * uHole[i].z - n.z * uHole[i].w, nb = -n.x * uHole[i].w - n.z * uHole[i].z; if (!(vWP.y < .062 && n.y > .7 || gl_FrontFacing && (a < .7 && na < -.6 || a > uHoleS[i].x - .7 && na > .6 || b > uHoleS[i].y - .7 && nb > .6))) discard; } }
    #endif
    vec2 p = vUv * uSize, w = max(fwidth(p), vec2(1e-4)), seam = floor(p + 0.5), s = seam + clamp((p - seam) / w, -0.5, 0.5);
    vec4 t = textureGrad(map, mix(vUv, s / uSize, uTexel), dFdx(vUv), dFdy(vUv));
    #ifdef CUT
      if (t.a < uCut) discard;
    #endif
    vec3 c = t.rgb * (uGlow > 0.0 ? vec3(uGlow) : uLit > 0.0 ? mix(vec3(uLit) * (0.35 + 0.65 * uOwn), vL, t.a) : vL * uTint);
    #ifdef WETTED
      if (uWet > .001) { vec3 gn = cross(dFdx(vWP), dFdy(vWP)); if (abs(gn.y) > .92 * length(gn)) c = wetGround(c, vWP, vD); }
    #endif
    c = mix(c, fogColor, smoothstep(fogNear, fogFar, vD)); gl_FragColor = vec4(c, uCut > 0.0 || uLit > 0.0 ? 1.0 : t.a); }`;
export const HOLE = { value: SLOTS.map(() => new THREE.Vector4()), size: SLOTS.map(() => new THREE.Vector3()) }; // the open shops round you: x, z, cos, sin of its front; width, depth, on. Everything but the room itself is left out of that space
// the same material with the shop you are in cut out of it; only the few meshes that touch that shop ever wear it
const HOLED = new Map();
export function holed(m) { if (!m.uniforms?.uHole || m.uniforms.uHoleS.value === NOHOLE) return m; if (!HOLED.has(m)) { const c = m.clone(); c.uniforms = m.uniforms; c.defines = { ...m.defines, HOLED: 1 }; c.plain = m; HOLED.set(m, c); } return HOLED.get(m); }
export const TINT = {}; // per-place darkening of single sheets
const GROUND = /^(road|slabs|flags_|cobbles|kerb|ground_|paint_hs|street_[ab]$|deck_tile|felt)/; // what the rain gets to
const cache = new Map(), NOHOLE = SLOTS.map(() => new THREE.Vector3());
function material(src) {
  if (cache.has(src.name)) return cache.get(src.name);
  const map = src.map; map.magFilter = THREE.LinearFilter; map.minFilter = THREE.LinearMipmapLinearFilter; map.anisotropy = LITE ? 2 : 4; map.generateMipmaps = true; map.needsUpdate = true;
  const alpha = (src.transparent || src.alphaTest > 0) && !src.name.startsWith('lit_'), mesh = /^(chainlink|cut_railing|glass_.*|spray_.*)$/.test(src.name); // thin mesh blends, so it fades instead of flickering with distance
  const m = new THREE.ShaderMaterial({ name: src.name, defines: { ...(alpha && !mesh ? { CUT: 1 } : {}), ...(GROUND.test(src.name) ? { WETTED: 1 } : {}) }, vertexShader: VERT, fragmentShader: FRAG, side: alpha ? THREE.DoubleSide : THREE.FrontSide, fog: true, transparent: mesh, depthWrite: !mesh,
    uniforms: { map: { value: map }, uCut: { value: alpha && !mesh ? 0.5 : 0 }, uGlow: { value: /^glow_/.test(src.name) ? (GLOW[src.name] || 1) : 0 }, uLit: { value: /^lit_/.test(src.name) ? (GLOW[src.name] || 0.9) : 0 }, uTint: { value: TINT[src.name] || 1 }, uAdd: { value: new THREE.Vector3() }, uKey: { value: new THREE.Vector3() }, uKeyDir: { value: new THREE.Vector3(0, 1, 0) }, uHole: HOLE, uHoleS: { value: /^(shop_|cut_goods|glow_shoptube|glow_embers)/.test(src.name) ? NOHOLE : HOLE.size }, uSize: { value: new THREE.Vector2(map.image.width, map.image.height) }, fogColor: { value: new THREE.Color() }, fogNear: { value: 1 }, fogFar: { value: 100 } } });
  Object.assign(m.uniforms, AMBIENT); if (GROUND.test(src.name)) Object.assign(m.uniforms, WET); // shared by reference
  cache.set(src.name, m); return m;
}
// gives every solid surface a back (1.5 cm off the front, so the two never fight): nothing built from single sheets is ever see-through. Same mesh, no extra draw calls
const GET = ['getX', 'getY', 'getZ', 'getW'];
function seal(g) {
  const ix = g.index ? g.index.array : null, nv = g.attributes.position.count, nt = ix ? ix.length : nv, o = new THREE.BufferGeometry(), N = g.attributes.normal;
  for (const [k, a] of Object.entries(g.attributes)) { const s = a.itemSize, src = a.isInterleavedBufferAttribute ? Float32Array.from({ length: nv * s }, (_, i) => a[GET[i % s]](i / s | 0)) : a.array, d = new src.constructor(nv * s * 2); d.set(src); d.set(src, nv * s);
    if (k === 'position') for (let i = 0; i < nv; i++) { d[(nv + i) * 3] += N.getX(i) * .015; d[(nv + i) * 3 + 1] += N.getY(i) * .015; d[(nv + i) * 3 + 2] += N.getZ(i) * .015; } else if (k === 'normal') for (let i = nv * 3; i < d.length; i++) d[i] = -d[i];
    o.setAttribute(k, new THREE.BufferAttribute(d, s, a.isInterleavedBufferAttribute ? false : a.normalized)); }
  const I = new Uint32Array(nt * 2); for (let i = 0; i < nt; i += 3) { const [a, b, c] = ix ? [ix[i], ix[i + 1], ix[i + 2]] : [i, i + 1, i + 2]; I[i] = a; I[i + 1] = b; I[i + 2] = c; I[nt + i] = a + nv; I[nt + i + 1] = c + nv; I[nt + i + 2] = b + nv; }
  o.setIndex(new THREE.BufferAttribute(I, 1)); o.computeBoundingSphere(); o.userData.sealed = true; return o;
}
// paint and paving lie flat, so any piece facing the ground is turned over
function faceUp(g) { const p = g.attributes.position, n = g.attributes.normal, I = g.index.array; for (let i = 0; i < I.length; i += 3) { const a = I[i], b = I[i + 1], c = I[i + 2], y = (p.getZ(b) - p.getZ(a)) * (p.getX(c) - p.getX(a)) - (p.getX(b) - p.getX(a)) * (p.getZ(c) - p.getZ(a)), h = Math.abs(p.getY(a) - p.getY(b)) + Math.abs(p.getY(a) - p.getY(c)); if (y < 0 && h < .02) { I[i + 1] = c; I[i + 2] = b; for (const k of [a, b, c]) n.setXYZ(k, 0, 1, 0); } } }
export async function loadKit(url, solid = false) {
  const g = await new GLTFLoader().parseAsync(await model(url), ''); const out = {};
  g.scene.updateMatrixWorld(true);
  g.scene.traverse(o => { if (o.isMesh) { o.material = material(o.material); if (o.isSkinnedMesh) o.material.uniforms.uHoleS = { value: NOHOLE }; if (solid && o.material.side === THREE.FrontSide && !o.isSkinnedMesh) { const nm = o.name + (o.parent?.name || ''); if (o.geometry.index && /ground|pave|decal_lines|paint_/.test(nm)) faceUp(o.geometry); if (!/decal/.test(nm)) o.geometry = seal(o.geometry); } if (o.material.name.startsWith('decal') || /graffiti|tag|spray/.test(o.material.name)) o.renderOrder = 1; } });
  for (const c of g.scene.children) out[c.name] = c;
  return { scene: g.scene, parts: out };
}

// Things that move have no baked light, so the lamps near them are summed up and passed in just before each one is drawn.
// lights: [x, y, z, watts, r, g, b, down] in game axes; down = 1 for street lamps that only shine downwards
export function roomed(m, at, size) { const c = m.clone(); c.uniforms = { ...m.uniforms, uRoom: { value: at }, uRoomS: { value: size } }; c.defines = { ...m.defines, ROOM: 1 }; return c; }
// a copy of a material that takes the light of the lamps near it (shopfronts stand wherever they are needed, so nothing is baked into their outsides)
const LIT = new Map();
export function lampLit(m) { if (!LIT.has(m)) { const c = m.clone(); c.uniforms = { ...m.uniforms, uAdd: { value: new THREE.Vector3() }, uKey: { value: new THREE.Vector3() }, uKeyDir: { value: new THREE.Vector3(0, 1, 0) } }; LIT.set(m, c); } return LIT.get(m); }
export function litBy(lights, gain = 1, least = 0) {
  const d = new THREE.Vector3(), p = new THREE.Vector3();
  return obj => {
    const st = { add: new THREE.Vector3(), key: new THREE.Vector3(), dir: new THREE.Vector3(0, 1, 0), t: 0 };
    const update = () => {
      obj.getWorldPosition(p); st.add.set(0, 0, 0); st.key.set(0, 0, 0); let best = 0; const y = p.y + 1.1;
      for (const [x, ly, z, e, r, g, b, down] of lights) {
        d.set(x - p.x, ly - y, z - p.z); const q = Math.max(1.2, d.lengthSq()); if (q > 700) continue; d.divideScalar(Math.sqrt(q)); if (down && d.y < .25) continue;
        const k = e / 39.5 / q * (down ? Math.min(1, (d.y - .25) * 2.2) : 1); st.add.x += r * k * .42; st.add.y += g * k * .42; st.add.z += b * k * .42; if (k > best) { best = k; st.key.set(r * k * .6, g * k * .6, b * k * .6); st.dir.copy(d); }
      }
      if (gain !== 1) { st.add.multiplyScalar(gain).addScalar(least); st.key.multiplyScalar(gain); }
    };
    let n = 0; const hook = function (rd, sc, cam, geo, mat) { const u = mat.uniforms; if (!u) return; u.uAdd.value.copy(st.add); u.uKey.value.copy(st.key); u.uKeyDir.value.copy(st.dir); mat.uniformsNeedUpdate = true; };
    obj.traverse(o => { if (o.isMesh) o.onBeforeRender = hook; }); update(); return () => { if (n++ % 6 === 0) update(); };
  };
}
