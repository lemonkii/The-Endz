import * as THREE from 'three';
import { baseTextures, mkCanvas, toTex, rng, rgba } from './textures.js';
import { SNAP } from './builder.js';
import { nightMats, M } from './world.js';
import { AMBIENT } from './assets.js';
import { WET, Wet, Cones } from './wet.js';
import { EASE, LITE, TOUCH } from './device.js';
import { CITIES, cityById } from './cities.js';
// which place to build: picked on the page, else #name (the only part of the address an artifact passes on), else ?city=name
const city = cityById(window.__city || (CITIES.some(c => c.id === location.hash.slice(1)) && location.hash.slice(1)) || new URLSearchParams(location.search).get('city') || 'london');
import { Peds, Traffic, Train, PathTrain } from './actors.js';
import { Sound } from './sound.js';
import { Talk } from './talk.js';

const $ = id => document.getElementById(id);
const status = t => { const el = $('loadmsg'); if (el) el.textContent = t; };
const frame = () => new Promise(r => { const go = () => setTimeout(r, 0); requestAnimationFrame(go); setTimeout(go, 150); }); // keeps loading even when the tab is in the background

// ---------------------------------------------------------------- renderer + post
// Default look matches the footage: native-res, anti-aliased, bilinear textures, soft bloom, filmic grade.
// P cycles to optional retro modes (480p soft, 360p crunchy with dither); J toggles vertex wobble.
const canvas = $('game');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
// render-to-float needs EXT_color_buffer_float (missing on some mobile GPUs): fall back to 8-bit, no MSAA
const floatOK = renderer.extensions.has('EXT_color_buffer_float') || renderer.extensions.has('EXT_color_buffer_half_float');
const RT_TYPE = floatOK ? THREE.HalfFloatType : THREE.UnsignedByteType;
const MODES = [
  { name: 'Clean', h: 0, dither: 0, levels: 0, msaa: 0 },
  { name: 'PS2 480p', h: 480, dither: 0.25, levels: 63, msaa: 0 },
  { name: 'Crunchy 360p', h: 360, dither: 0.9, levels: 31, msaa: 0 },
];
let resIdx = 0;
let rt = null, bloomA = null, bloomB = null;
const FSV = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const brightMat = new THREE.ShaderMaterial({
  uniforms: { tDiffuse: { value: null }, px: { value: new THREE.Vector2() }, uThresh: { value: 0.7 } },
  vertexShader: FSV,
  fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 px; uniform float uThresh; varying vec2 vUv;
    void main(){ vec3 c = vec3(0.0);
      for (int i = 0; i < 4; i++) { vec2 o = vec2(float(i - (i/2)*2) - 0.5, float(i/2) - 0.5) * px; c += texture2D(tDiffuse, vUv + o).rgb; }
      c *= 0.25; c = clamp(c, vec3(0.0), vec3(32.0)); if (c.r != c.r || c.g != c.g || c.b != c.b) c = vec3(0.0); float l = max(c.r, max(c.g, c.b));
      gl_FragColor = vec4(c * smoothstep(uThresh, uThresh + 0.6, l), 1.0); }`,
  depthTest: false, depthWrite: false,
});
const blurMat = new THREE.ShaderMaterial({
  uniforms: { tDiffuse: { value: null }, dir: { value: new THREE.Vector2() } },
  vertexShader: FSV,
  fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 dir; varying vec2 vUv;
    void main(){ vec3 c = texture2D(tDiffuse, vUv).rgb * 0.2270;
      c += (texture2D(tDiffuse, vUv + dir * 1.3846).rgb + texture2D(tDiffuse, vUv - dir * 1.3846).rgb) * 0.3162;
      c += (texture2D(tDiffuse, vUv + dir * 3.2308).rgb + texture2D(tDiffuse, vUv - dir * 3.2308).rgb) * 0.0703;
      gl_FragColor = vec4(c, 1.0); }`,
  depthTest: false, depthWrite: false,
});
const post = new THREE.ShaderMaterial({
  uniforms: {
    tDiffuse: { value: null }, tBloom: { value: null }, res: { value: new THREE.Vector2() }, uTime: { value: 0 }, uRain: { value: 0 }, uFlash: { value: 0 },
    uBloom: { value: 0.9 }, uExpo: { value: 1 }, uSat: { value: 1 }, uTint: { value: new THREE.Vector3(1, 1, 1) }, uLift: { value: new THREE.Vector3() },
    uDither: { value: 0 }, uLevels: { value: 0 }, uRaw: { value: 0 },
  },
  vertexShader: FSV,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform sampler2D tBloom; uniform vec2 res; uniform float uTime; uniform float uRain; uniform float uFlash;
    uniform float uBloom; uniform float uExpo; uniform float uSat; uniform vec3 uTint; uniform vec3 uLift; uniform float uDither; uniform float uLevels; uniform float uRaw;
    varying vec2 vUv;
    float bayer(vec2 p){ vec2 q = mod(floor(p), 4.0); int i = int(q.x + q.y*4.0);
      float m[16]; m[0]=0.;m[1]=8.;m[2]=2.;m[3]=10.;m[4]=12.;m[5]=4.;m[6]=14.;m[7]=6.;m[8]=3.;m[9]=11.;m[10]=1.;m[11]=9.;m[12]=15.;m[13]=7.;m[14]=13.;m[15]=5.;
      for(int k=0;k<16;k++){ if(k==i) return m[k]; } return 0.; }
    vec3 aces(vec3 x){ return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14), 0.0, 1.0); }
    void main(){
      vec3 c = texture2D(tDiffuse, vUv).rgb;
      c += texture2D(tBloom, vUv).rgb * uBloom;
      if (uRaw > 0.5) { gl_FragColor = vec4(pow(clamp(c, 0.0, 1.0), vec3(1.0/2.2)), 1.0); return; } // Blender-lit scenes are already graded
      c *= uExpo * uTint;
      c = aces(c);
      c = pow(c, vec3(1.0/2.2));
      float l = dot(c, vec3(0.299, 0.587, 0.114));
      c = mix(vec3(l), c, uSat);
      c += uLift * (1.0 - l);
      vec2 d = vUv - 0.5; c *= 1.0 - dot(d, d) * 0.6;
      c = mix(c, c * vec3(0.9, 0.95, 1.05), uRain);
      c += uFlash;
      if (uLevels > 0.0) {
        float bb = (bayer(floor(vUv * res)) / 16.0 - 0.5) * uDither;
        c = floor(c * uLevels + 0.5 + bb) / uLevels;
      }
      gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
    }`,
  depthTest: false, depthWrite: false,
});
const postScene = new THREE.Scene(), postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const postQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), post);
postScene.add(postQuad);
function fsPass(mat, target) { postQuad.material = mat; renderer.setRenderTarget(target); renderer.render(postScene, postCam); }

const camera = new THREE.PerspectiveCamera(62, 16 / 9, 0.12, 3200);
const scene = new THREE.Scene();

let wobble = 0;
function resize() {
  const W = window.innerWidth, H = window.innerHeight;
  renderer.setSize(W, H, false);
  const mode = MODES[resIdx];
  const h = Math.round((mode.h ? mode.h : Math.min(H, 1080)) * EASE.scale), w = Math.round(h * W / H);
  for (const t of [rt, bloomA, bloomB]) if (t) t.dispose();
  const lin = { type: RT_TYPE, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false };
  rt = new THREE.WebGLRenderTarget(w, h, { ...lin, depthBuffer: true, samples: floatOK ? mode.msaa : 0 });
  if (mode.h) { rt.texture.minFilter = rt.texture.magFilter = THREE.NearestFilter; }
  const bw = Math.max(2, w >> 2), bh = Math.max(2, h >> 2);
  bloomA = new THREE.WebGLRenderTarget(bw, bh, lin); bloomB = new THREE.WebGLRenderTarget(bw, bh, lin);
  brightMat.uniforms.tDiffuse.value = rt.texture; brightMat.uniforms.px.value.set(1 / w, 1 / h);
  post.uniforms.tDiffuse.value = rt.texture; post.uniforms.tBloom.value = bloomA.texture; post.uniforms.res.value.set(w, h);
  post.uniforms.uDither.value = mode.dither; post.uniforms.uLevels.value = mode.levels;
  camera.aspect = W / H; camera.updateProjectionMatrix();
  SNAP.value.set(w / 2 * [9999, 1, 0.5][wobble], h / 2 * [9999, 1, 0.5][wobble]);
  if (world) { world.haloMat.size = 1.3 * h / H; world.blinkMat.size = 3 * h / H; }
}
function renderFrame() {
  renderer.setRenderTarget(rt); const t0 = performance.now(); renderer.render(scene, camera);
  lastInfo = { calls: renderer.info.render.calls, tris: renderer.info.render.triangles, ms: performance.now() - t0 };
  fsPass(brightMat, bloomA);
  for (let i = 0; i < 2; i++) {
    blurMat.uniforms.tDiffuse.value = bloomA.texture; blurMat.uniforms.dir.value.set((1 + i) / bloomA.width, 0); fsPass(blurMat, bloomB);
    blurMat.uniforms.tDiffuse.value = bloomB.texture; blurMat.uniforms.dir.value.set(0, (1 + i) / bloomA.height); fsPass(blurMat, bloomA);
  }
  fsPass(post, null);
}

// ---------------------------------------------------------------- sky + atmosphere
const PRESETS = {
  // first clip: overcast mauve sky with streaky cloud, warm-brown grade, yellow-green sodium
  dusk: { name: 'Mauve dusk', top: '#1c1824', mid: '#372c3e', hor: '#5c4454', cloud: '#2a2430', hl: '#6c5868', fog: '#2c2430', hs: '#86848c', hg: '#38322c', hi: 1.35, dc: '#c89a9a', di: 0.25, dp: [-1, 0.25, 0.3], near: 70, far: 560, lamps: 1, win: 1, stars: 0.5, streak: 1, cloudAmt: 1,
    expo: 1.05, sat: 0.92, tint: [0.97, 1.0, 0.88], lift: [0.004, 0.0, 0.01], bloom: 0.75, lampCol: 0xffc070 },
  // second clip, terrace rooftops / high street: clear lavender sky fading to pink
  violet: { name: 'Violet evening', top: '#2a2270', mid: '#6650a8', hor: '#d88a9e', cloud: '#5a4a90', hl: '#e8a0b0', fog: '#5a4a78', hs: '#a898d0', hg: '#2a2026', hi: 1.15, dc: '#ffb0a0', di: 0.45, dp: [-1, 0.18, 0.4], near: 90, far: 650, lamps: 1, win: 1, stars: 0, streak: 0.6, cloudAmt: 0.5,
    expo: 1.1, sat: 1.0, tint: [1.0, 0.97, 1.0], lift: [0.01, 0.0, 0.02], bloom: 0.7, lampCol: 0xffa850 },
  // second clip, city / river: near-flat deep navy, crisp lit towers, orange lamps
  night: { name: 'Navy night', top: '#0a0c20', mid: '#141a3c', hor: '#262c58', cloud: '#0c143a', hl: '#2a2a5a', fog: '#0e1434', hs: '#4a5a9a', hg: '#1a1612', hi: 0.95, dc: '#8090ff', di: 0.16, dp: [0.4, 0.8, -0.3], near: 90, far: 700, lamps: 1, win: 1, stars: 0.55, streak: 0.4, cloudAmt: 0.35,
    expo: 1.3, sat: 0.8, tint: [0.98, 0.99, 1.04], lift: [0.006, 0.006, 0.014], bloom: 0.9, lampCol: 0xffa850 },
  grey: { name: 'Grey afternoon', top: '#6a6f7a', mid: '#8c9099', hor: '#b2b4b8', cloud: '#7a7e87', hl: '#c6c8cc', fog: '#8e9298', hs: '#c0c4cc', hg: '#4a4640', hi: 1.6, dc: '#ffffff', di: 0.7, dp: [0.3, 1, 0.4], near: 60, far: 480, lamps: 0.12, win: 0.22, stars: 0, streak: 0.3, cloudAmt: 1.2,
    expo: 1.0, sat: 0.85, tint: [1, 1, 1], lift: [0, 0, 0], bloom: 0.3, lampCol: 0xffa850 },
};
if (city.raw) Object.assign(PRESETS.dusk, { top: '#24212e', mid: '#2d2938', hor: '#4a2028', cloud: '#1e1c30', hl: '#73505f', fog: '#2c2028', bloom: 0.12, near: 60, far: 1500, cloudAmt: 1.35, streak: 0.9, stars: 0.4 });
if (city.raw) { // the Blender-made places: skies and ambient light [side, up] measured from the clips
  PRESETS.dusk.amb = [[.036, .051, .058], [.044, .044, .036]];
  Object.assign(PRESETS.violet, { top: '#4a4aa8', mid: '#7a62b4', hor: '#e08c98', grad: [[0, '#5650b8'], [.62, '#6b67c8'], [.76, '#7a6ccc'], [.86, '#9c74c4'], [.94, '#c47fae'], [1, '#e08f98']], cloud: '#8c72cc', hl: '#ff9a96', fog: '#6a4c62', near: 45, far: 950, bloom: .16, cloudAmt: .52, streak: .8, amb: [[.30, .25, .285], [.33, .27, .29]] });
  Object.assign(PRESETS.night, { top: '#0c0e2c', mid: '#12183e', hor: '#1c2c50', cloud: '#0c1234', hl: '#1e2648', fog: '#10162c', near: 40, far: 420, bloom: .22, grad: [[0, '#0a0e2c'], [.6, '#0f1436'], [.85, '#111a3c'], [1, '#182444']], stars: .06, cloudAmt: .1, amb: [[.075, .070, .095], [.075, .068, .085]] });
  PRESETS.purple = { ...PRESETS.night, name: 'Purple night', top: '#1e0628', mid: '#2c0a34', hor: '#4a1448', cloud: '#260830', hl: '#4a1a4a', fog: '#2a1026', grad: [[0, '#200628'], [.75, '#260a2e'], [.9, '#30103a'], [1, '#48184a']], near: 90, far: 1900, stars: 0, bloom: .22, cloudAmt: .2, amb: [[.120, .076, .090], [.178, .112, .128]] };
  // the river's skies: deep blue over the docks, indigo over the rooftops, plum by the water
  PRESETS.magenta = { ...PRESETS.violet, name: 'Magenta sunset', hor: '#a86ab4', grad: [[0, '#4a42a8'], [.66, '#564eb2'], [.78, '#5b51b6'], [.82, '#6055b8'], [.855, '#6b59bc'], [.895, '#775fbe'], [.92, '#8d66bc'], [1, '#b070b4']], cloud: '#6e58ba', hl: '#d478b0', fog: '#54405e', cloudAmt: .3, bloom: .22, amb: [[.205, .165, .200], [.235, .185, .215]] }; // over the rooftops, half an hour after the high street
  for (const k of ['night', 'purple']) PRESETS[k].toe = 1;
  PRESETS.navy = { ...PRESETS.night, name: 'Deep navy night', grad: [[0, '#040938'], [.55, '#050a3a'], [.8, '#080d3c'], [.93, '#0a0e3c'], [1, '#17183a']], hor: '#17183a', cloud: '#050a38', hl: '#080d3c', fog: '#141226', near: 150, far: 2600, stars: .35, cloudAmt: .05, bloom: .2, amb: [[.066, .060, .078], [.070, .062, .080]] };
  PRESETS.indigo = { ...PRESETS.night, name: 'Indigo night', grad: [[0, '#0c1030'], [.5, '#0f1434'], [.75, '#111738'], [.92, '#1b2242'], [1, '#28304c']], cloud: '#1c2444', hl: '#3a4266', fog: '#1a2038', near: 120, far: 2400, stars: .05, streak: 1.4, cloudAmt: .26, bloom: .2, amb: [[.085, .078, .108], [.082, .078, .118]] };
  PRESETS.plum = { ...PRESETS.night, name: 'Plum night', hor: '#34203a', grad: [[0, '#14102a'], [.45, '#15122c'], [.7, '#18163a'], [.88, '#201a3c'], [1, '#2a2038']], cloud: '#1c1534', hl: '#3c1a38', fog: '#1c1626', near: 140, far: 2400, stars: .05, streak: 1.6, cloudAmt: .32, bloom: .24, amb: [[.062, .046, .050], [.066, .048, .048]] };
  PRESETS.grey.amb = [[.34, .35, .36], [.44, .45, .46]]; PRESETS.grey.own = .25;
}
const ORDER = city.moods || (city.raw ? ['dusk', 'violet', 'magenta', 'purple', 'night', 'grey'] : ['dusk', 'violet', 'night', 'grey']);
let presetIdx = 0;
const skyCanvas = mkCanvas(1024, 512);
const skyTex = toTex(skyCanvas[0], { mip: false });
skyTex.wrapT = THREE.ClampToEdgeWrapping;
const sky = new THREE.Mesh(new THREE.SphereGeometry(2000, 24, 12), new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide, fog: false, depthWrite: false, depthTest: false })); // drawn first and behind everything. It must not test depth: on some cards that breaks the depth shortcut for all that follows, and small blocks of walls drop out
sky.renderOrder = -10; scene.add(sky);
// pin-prick stars: screen-sized points on a far sphere (a sky texel would be several pixels wide)
const starMat = new THREE.PointsMaterial({ size: 1.6, sizeAttenuation: false, color: 0xe6e8ff, transparent: true, opacity: 0.8, fog: false, depthWrite: false });
const stars = (() => { const R = rng(7), p = [];
  for (let i = 0; i < 700; i++) { const a = R() * Math.PI * 2, el = Math.asin(0.12 + R() * 0.88); p.push(Math.cos(a) * Math.cos(el) * 1800, Math.sin(el) * 1800, Math.sin(a) * Math.cos(el) * 1800); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  const pts = new THREE.Points(g, starMat); pts.renderOrder = -9; pts.frustumCulled = false; scene.add(pts); return pts; })();
function paintSky(P) {
  const [c, g] = skyCanvas, W = 1024, H = 512, R = rng(42);
  const gr = g.createLinearGradient(0, 0, 0, H / 2);
  if (P.grad) for (const [v, c2] of P.grad) gr.addColorStop(v, c2); else { gr.addColorStop(0, P.top); gr.addColorStop(0.62, P.mid); gr.addColorStop(1, P.hor); }
  g.fillStyle = gr; g.fillRect(0, 0, W, H / 2);
  g.fillStyle = P.fog; g.fillRect(0, H / 2, W, H / 2);

  // fbm clouds, periodic horizontally, thick near the horizon
  const img = g.getImageData(0, 0, W, H / 2), d = img.data;
  const toe = v => { const l = Math.pow(v / 255, 2.2); return 255 * (l < .0031308 ? 12.92 * l : 1.055 * Math.pow(l, 1 / 2.4) - .055); };
  const hx = h => { h = h.replace('#', ''); const n = parseInt(h, 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
  const cc = hx(P.cloud), hc = hx(P.hl);
  const lat = (ix, iy, per) => { ix = ((ix % per) + per) % per; let h = (ix * 374761393 + iy * 668265263) | 0; h = (h ^ (h >>> 13)) * 1274126177; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  const vn = (x, y, per) => { const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    const a = lat(ix, iy, per), b = lat(ix + 1, iy, per), c2 = lat(ix, iy + 1, per), e = lat(ix + 1, iy + 1, per);
    return a + (b - a) * sx + (c2 - a) * sy + (a - b - c2 + e) * sx * sy; };
  for (let y = 0; y < H / 2; y++) for (let x = 0; x < W; x++) {
    const v = y / (H / 2), u = x / W;
    let n = 0, amp = 0.55, fq = 4;
    const sy = 1.6 + P.streak * 4.5; // stretch: wispy horizontal streaks like the footage
    for (let o = 0; o < 5; o++) { n += vn(u * fq, v * fq * sy + o * 13.1, fq) * amp; amp *= 0.5; fq *= 2; }
    n = n * (0.75 + 0.25 * P.cloudAmt) + (P.cloudAmt - 1) * 0.15;
    const band = Math.min(1, Math.max(0, (v - 0.12) / 0.4)) * (1 - Math.max(0, (v - 0.9) / 0.1) * 0.6);
    const dens = Math.min(1, Math.max(0, (n - 0.4) * 4.2)) * band;
    const i = (y * W + x) * 4, lit = Math.min(1, Math.pow(v, 2.2) * 0.8 + Math.max(0, n - 0.75) * 1.5);
    for (let k = 0; k < 3; k++) { let q = d[i + k] * (1 - dens * 0.92) + (cc[k] * (1 - lit) + hc[k] * lit) * dens * 0.92; if (P.toe) q = Math.floor(toe(q) + lat(x * 3 + k, y, 9973)); d[i + k] = q; } // the screen lifts the darkest tones a little: take that back out, with a grain so it doesn't band
  }
  g.putImageData(img, 0, 0);
  // sparse pin-prick stars over the cloud, as in the footage
  const glow = g.createLinearGradient(0, H * 0.4, 0, H * 0.5); glow.addColorStop(0, 'rgba(0,0,0,0)'); glow.addColorStop(1, rgba(P.hor, 0.6));
  g.fillStyle = glow; g.fillRect(0, H * 0.4, W, H * 0.1);
  skyTex.needsUpdate = true;
}
const hemi = new THREE.HemisphereLight(0xffffff, 0x222222, 1);
const sun = new THREE.DirectionalLight(0xffffff, 1);
scene.add(hemi, sun);
scene.fog = new THREE.Fog(0x000000, 30, 300);
const POOL_N = 10;
const pointPool = [];
for (let i = 0; i < POOL_N; i++) { const l = new THREE.PointLight(0xffa850, 0, 18, 2); scene.add(l); pointPool.push(l); }
let lampLevel = 1;
function applyPreset() {
  const P = PRESETS[ORDER[presetIdx]];
  paintSky(P);
  scene.fog.color.set(P.fog); scene.fog.near = P.near; scene.fog.far = P.far;
  hemi.color.set(P.hs); hemi.groundColor.set(P.hg); hemi.intensity = P.hi;
  sun.color.set(P.dc); sun.intensity = P.di; sun.position.set(...P.dp).multiplyScalar(100);
  lampLevel = P.lamps;
  for (const m of nightMats) m.emissiveIntensity = P.win;
  starMat.opacity = 0.75 * P.stars; stars.visible = P.stars > 0;
  post.uniforms.uExpo.value = P.expo; post.uniforms.uSat.value = P.sat; post.uniforms.uBloom.value = P.bloom;
  post.uniforms.uTint.value.set(...P.tint); post.uniforms.uLift.value.set(...P.lift);
  if (world) {
    world.haloMat.opacity = 0.75 * P.lamps; world.blinkMat.opacity = Math.max(0.3, P.lamps);
    world.coneMat.uniforms.uAmt.value = P.lamps > 0.5 ? 1 : 0;
    for (const pm of world.poolMeshes) pm.visible = P.lamps > 0.5;
    world.refl.uniforms.uAmt.value = P.lamps > 0.5 ? 1 : 0.15;
  }
  if (M.glow) M.glow.color.setScalar(P.lamps > 0.5 ? 1 : 0.55);
  if (M.water) M.water.color.set(P.lamps > 0.5 ? 0x8090a8 : 0xb8c0c8);
  if (P.amb) { AMBIENT.uSide.value.set(...P.amb[0]); AMBIENT.uUp.value.set(...P.amb[1]); AMBIENT.uOwn.value = P.own ?? 1; if (world && world.onMood) world.onMood(ORDER[presetIdx], P); if (damp) { const f = new THREE.Color(P.fog), v = P.lamps > .5; WET.uWS.value.set(f.r, f.g, f.b).multiplyScalar(v ? 1.1 : .24); damp.on = v; damp.cones.amt.value = v ? 1 : 0; } }
  toast(P.name);
}

// ---------------------------------------------------------------- rain
const RAIN_N = 2400;
const rainGeo = new THREE.BufferGeometry();
const rainPos = new Float32Array(RAIN_N * 6);
rainGeo.setAttribute('position', new THREE.BufferAttribute(rainPos, 3));
const rain = new THREE.LineSegments(rainGeo, new THREE.LineBasicMaterial({ color: 0x9aa4bc, transparent: true, opacity: 0.45 }));
rain.frustumCulled = false; rain.visible = false; scene.add(rain);
const rainSeed = new Float32Array(RAIN_N * 3);
for (let i = 0; i < RAIN_N; i++) { rainSeed[i * 3] = Math.random() * 50 - 25; rainSeed[i * 3 + 1] = Math.random() * 30; rainSeed[i * 3 + 2] = Math.random() * 50 - 25; }
let damp = null; // puddles and lamp cones for the smaller places (London has its own)
let raining = false, weather = 0; // 0 dry, 1 raining, 2 wet: it has just stopped
// what the player picked (pause menu, or R): it then stays that way. null = as it comes, so the saved views may bring their own
let sky_ = null; try { const v = localStorage.getItem('ends.ground'); if (v !== null && +v >= 0 && +v <= 2) sky_ = +v; } catch (e) { }
function pickWeather(v) { sky_ = v; try { if (v === null) localStorage.removeItem('ends.ground'); else localStorage.setItem('ends.ground', v); } catch (e) { } if (v !== null) setWeather(v, true); showPick(); }
function showPick() { for (const b of $('pGround').children) b.classList.toggle('on', b.dataset.v === String(sky_)); }
const sceneWeather = v => setWeather(sky_ ?? v, true);
function setWeather(v, now) { weather = v; raining = v === 1; rain.visible = raining; if (now) WET.uWet.value = v === 1 ? 1 : v === 2 ? .85 : 0; }
function updateRain(dt, cx, cy, cz) {
  if (!raining || world.deep) return; const roof = world.dry && (world.shops?.on.length || world.indoors?.(cx, cz, cy)); // none under a roof
  for (let i = 0; i < RAIN_N; i++) {
    let y = rainSeed[i * 3 + 1] - dt * 22; if (y < 0) y += 30; rainSeed[i * 3 + 1] = y;
    const x = cx + rainSeed[i * 3], z = cz + rainSeed[i * 3 + 2], yy = roof && Math.abs(rainSeed[i * 3]) < 9 && Math.abs(rainSeed[i * 3 + 2]) < 9 && world.dry(x, z, cy - 8 + y) ? -900 : cy - 8 + y;
    rainPos.set([x, yy, z, x + 0.05, yy - 0.55, z + 0.02], i * 6);
  }
  rainGeo.attributes.position.needsUpdate = true;
}

// ---------------------------------------------------------------- HUD
let toastT = 0;
function toast(t) { const el = $('toast'); el.textContent = t; el.classList.add('on'); toastT = 1.8; }
let zoneName = '', zoneTick = 0, zoneCache = '', streetName = '', cullTick = 0;
let mapCanvas = null;
function drawMapBase(world) {
  if (world.mapCanvas) { mapCanvas = world.mapCanvas; return; }
  const [c, g] = mkCanvas(680, 560); // 1px = 1m, origin offset
  const OX = 340, OZ = 340;
  g.fillStyle = '#1c1c22'; g.fillRect(0, 0, 680, 560);
  g.fillStyle = '#34343c'; g.fillRect(-330 + OX, -330 + OZ, 660, 466);
  for (const b of world.blocks) {
    g.fillStyle = b.kind === 'park' ? '#2c4a2c' : b.kind === 'prom' ? '#4a4a50' : b.kind === 'strip' ? '#3a3236' : '#55535a';
    g.fillRect(b.x0 + OX, b.z0 + OZ, b.x1 - b.x0, b.z1 - b.z0);
  }
  g.fillStyle = '#16304e'; g.fillRect(0, 135 + OZ, 680, 560);
  for (const f of world.foot) {
    g.save(); g.translate(f.x + OX, f.z + OZ); g.rotate(-f.r); g.fillStyle = f.c; g.fillRect(-f.w / 2, -f.d / 2, f.w, f.d); g.fillStyle = 'rgba(255,255,255,0.22)'; g.fillRect(-f.w / 2, -f.d / 2, f.w, f.d); g.fillStyle = 'rgba(0,0,0,0.5)'; g.fillRect(-f.w / 2, f.d / 2 - 1, f.w, 1); g.restore();
  }
  g.fillStyle = '#5a3a30'; g.fillRect(-330 + OX, -94.5 + OZ, 660, 9);
  mapCanvas = c; mapCanvas.OX = OX; mapCanvas.OZ = OZ;
}
const radar = $('radar').getContext('2d');
function drawRadar(px, pz, yaw) {
  const S = 170, r = S / 2, scale = 0.9;
  radar.clearRect(0, 0, S, S);
  radar.save(); radar.beginPath(); radar.arc(r, r, r - 3, 0, 7); radar.clip();
  radar.fillStyle = '#16161c'; radar.fillRect(0, 0, S, S);
  radar.translate(r, r); radar.rotate(yaw); radar.scale(scale, scale);
  radar.imageSmoothingEnabled = false;
  if (mapCanvas.paint) mapCanvas.paint(radar, x => x - px, z => z - pz, 1, px, pz, 130); else radar.drawImage(mapCanvas, -(px + mapCanvas.OX), -(pz + mapCanvas.OZ));
  radar.restore();
  radar.strokeStyle = 'rgba(0,0,0,0.85)'; radar.lineWidth = 5; radar.beginPath(); radar.arc(r, r, r - 3, 0, 7); radar.stroke();
  radar.strokeStyle = 'rgba(240,240,240,0.9)'; radar.lineWidth = 1.5; radar.beginPath(); radar.arc(r, r, r - 5, 0, 7); radar.stroke();
  radar.fillStyle = '#fff'; radar.beginPath(); radar.moveTo(r, r - 7); radar.lineTo(r + 5, r + 6); radar.lineTo(r, r + 3); radar.lineTo(r - 5, r + 6); radar.closePath(); radar.fill();
  const nx = r + Math.sin(-yaw) * (r - 12) * -1, ny = r - Math.cos(yaw) * (r - 12);
  radar.fillStyle = '#111'; radar.beginPath(); radar.arc(nx, ny, 8, 0, 7); radar.fill();
  radar.fillStyle = '#fff'; radar.font = 'bold 11px Inter, Arial'; radar.textAlign = 'center'; radar.textBaseline = 'middle'; radar.fillText('N', nx, ny + 1);
}
// the big map: drag it, zoom with the wheel or two fingers, tap to put a marker down, then go there
const MAP = { on: false, x: 0, z: 0, s: 1, mark: null, msg: '', drag: null, pts: new Map() };
const mapFit = () => { const cv = $('bigmap'), W = Math.min(innerWidth - 24, 1100), H = Math.min(innerHeight - 96, 780); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; } return [W, H]; };
const mapLeast = () => { const [W, H] = mapFit(); return Math.min(W / mapCanvas.width, H / mapCanvas.height); };
function mapKeep() { const [W, H] = mapFit(), MW = mapCanvas.width, MH = mapCanvas.height; MAP.s = Math.max(mapLeast(), Math.min(6, MAP.s)); const hw = W / 2 / MAP.s, hh = H / 2 / MAP.s, k = (v, o, M, h) => { const a = v + o; return (M < 2 * h ? M / 2 : Math.max(h, Math.min(M - h, a))) - o; }; MAP.x = k(MAP.x, mapCanvas.OX, MW, hw); MAP.z = k(MAP.z, mapCanvas.OZ, MH, hh); }
const mapAt = (px, py) => { const [W, H] = mapFit(); return [MAP.x + (px - W / 2) / MAP.s, MAP.z + (py - H / 2) / MAP.s]; };
function mapZoom(k, px, py) { const [x, z] = mapAt(px, py); MAP.s = Math.max(mapLeast(), Math.min(6, MAP.s * k)); const [W, H] = mapFit(); MAP.x = x - (px - W / 2) / MAP.s; MAP.z = z - (py - H / 2) / MAP.s; mapKeep(); }
function openMap(on) {
  if (on === showMap) return; showMap = on; $('mapbox').classList.toggle('on', on);
  if (on) { sights(false); MAP.x = player.x; MAP.z = player.z; MAP.s = Math.max(mapLeast(), Math.min(innerWidth, 900) / (mapCanvas.paint ? 1300 : 900)); MAP.mark = null; MAP.msg = ''; mapKeep(); mapSay(); if (!touch) { picking = true; if (document.pointerLockElement) document.exitPointerLock(); } }
  else { MAP.pts.clear(); MAP.drag = null; }
}
function mapSay() { $('mGo').disabled = !MAP.mark; $('mMsg').textContent = MAP.msg || (MAP.mark ? (world.streetAt?.(MAP.mark.x, MAP.mark.z) || world.zoneAt?.(MAP.mark.x, MAP.mark.z) || 'Marked') : 'Drag to move, ' + (touch ? 'pinch' : 'scroll') + ' to zoom, ' + (touch ? 'tap' : 'click') + ' to put a marker down'); }
function mapPin(px, py) { let [x, z] = mapAt(px, py); for (const s of world.stops || []) if (Math.hypot(s.x - x, s.z - z) * MAP.s < 16) { x = s.x; z = s.z; } const T = world.tiles, set = () => { const q = world.safe ? world.safe(x, z) : null; MAP.mark = q && { x: q[0], z: q[1], y: q[2], yaw: q[3] }; MAP.msg = q ? '' : world.safe ? 'Nowhere to stand near there. Try a street.' : 'You can only walk here.'; mapSay(); };
  if (T && !world.inDocks(x)) { const n = MAP.asked = (MAP.asked || 0) + 1; MAP.mark = null; if (!T.has(x, z)) { MAP.msg = 'That is as far as the map goes. Try nearer the middle.'; return mapSay(); } T.hold = T.within(x, z, 70); MAP.msg = 'Looking for somewhere to stand…'; mapSay(); T.need(x, z, 70).then(() => { if (n === MAP.asked && showMap) set(); }); } else set(); }
function mapGo() { const m = MAP.mark; if (!m) return; if (world.tiles) world.tiles.hold = []; openMap(false); offBike(); world.leaveTube?.(); __ends.go(m.x, m.z, m.yaw, 0, m.y + .2); camera.fov = 62; camera.updateProjectionMatrix(); toast(world.streetAt?.(m.x, m.z) || world.zoneAt?.(m.x, m.z) || 'Here you are'); if (!touch) lock(); }
{ const cv = $('bigmap'), spot = e => { const b = cv.getBoundingClientRect(); return [(e.clientX - b.left) * cv.width / b.width, (e.clientY - b.top) * cv.height / b.height]; };
  cv.addEventListener('pointerdown', e => { const p = spot(e); try { cv.setPointerCapture(e.pointerId); } catch (x) { } MAP.pts.set(e.pointerId, p); if (MAP.pts.size === 1) MAP.drag = { p, moved: 0 }; else if (MAP.drag) MAP.drag.moved = 99; e.preventDefault(); });
  cv.addEventListener('pointermove', e => { const o = MAP.pts.get(e.pointerId); if (!o) return; const p = spot(e); if (MAP.pts.size === 1) { MAP.x -= (p[0] - o[0]) / MAP.s; MAP.z -= (p[1] - o[1]) / MAP.s; MAP.drag.moved += Math.hypot(p[0] - o[0], p[1] - o[1]); mapKeep(); }
    else { const q = [...MAP.pts].find(([i]) => i !== e.pointerId)[1], d0 = Math.hypot(o[0] - q[0], o[1] - q[1]), d1 = Math.hypot(p[0] - q[0], p[1] - q[1]); if (d0 > 8) mapZoom(d1 / d0, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2); } MAP.pts.set(e.pointerId, p); });
  const up = e => { const p = MAP.pts.get(e.pointerId); MAP.pts.delete(e.pointerId); if (p && !MAP.pts.size && MAP.drag && MAP.drag.moved < 7 && e.type === 'pointerup') mapPin(...p); }; cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  cv.addEventListener('wheel', e => { e.preventDefault(); mapZoom(Math.exp(-e.deltaY * .0015), ...spot(e)); }, { passive: false });
  $('mGo').addEventListener('click', mapGo); $('mMe').addEventListener('click', () => { MAP.x = player.x; MAP.z = player.z; mapKeep(); }); $('mIn').addEventListener('click', () => mapZoom(1.5, cv.width / 2, cv.height / 2)); $('mOut').addEventListener('click', () => mapZoom(1 / 1.5, cv.width / 2, cv.height / 2));
  $('mX').addEventListener('click', () => { openMap(false); if (!touch) lock(); }); }
function drawBigMap(px, pz, yaw) {
  const cv = $('bigmap'), g = cv.getContext('2d'), [W, H] = mapFit(), s = MAP.s, X = x => W / 2 + (x - MAP.x) * s, Z = z => H / 2 + (z - MAP.z) * s; mapKeep();
  g.fillStyle = '#0e0e12'; g.fillRect(0, 0, W, H); g.imageSmoothingEnabled = s < 1; if (mapCanvas.paint) mapCanvas.paint(g, X, Z, s, MAP.x, MAP.z, Math.max(W, H) / 2 / s); else g.drawImage(mapCanvas, X(-mapCanvas.OX), Z(-mapCanvas.OZ), mapCanvas.width * s, mapCanvas.height * s);
  g.textAlign = 'center'; g.textBaseline = 'middle'; const word = (t, x, y, c = 'rgba(255,255,255,.88)', f = 'bold 11px Inter, Arial') => { g.font = f; g.lineWidth = 3; g.strokeStyle = 'rgba(0,0,0,.7)'; g.strokeText(t, x, y); g.fillStyle = c; g.fillText(t, x, y); };
  const said = []; if (world.labels) for (const l of world.labels) { const x = X(l.x), y = Z(l.z), n = l.name.toUpperCase(); if (x < -60 || y < -10 || x > W + 60 || y > H + 10) continue; g.font = 'bold 11px Inter, Arial'; const w = g.measureText(n).width / 2 + 7; if (said.some(p => Math.abs(p[0] - x) < p[2] + w && Math.abs(p[1] - y) < 17)) continue; said.push([x, y, w]); word(n, x, y); } else { const seen = new Set(); for (const b of world.blocks) { const key = b.zone + Math.round((b.x0 + b.x1) / 300); if (seen.has(key)) continue; seen.add(key); word(b.zone.toUpperCase(), X((b.x0 + b.x1) / 2), Z((b.z0 + b.z1) / 2)); } }
  // landmarks and public places by their real names: the big ones first, more as you zoom in, and never one on top of another
  { const put = [...said]; for (const q of world.named || []) { const x = X(q.x), y = Z(q.z); if (q.a < 1500 / (s * s) || x < -60 || y < -10 || x > W + 60 || y > H + 10) continue; g.font = '600 11px Inter, Arial'; const w = g.measureText(q.name).width / 2 + 5; if (put.some(p => Math.abs(p[0] - x) < p[2] + w && Math.abs(p[1] - y) < 14) || (world.stops || []).some(p => Math.abs(X(p.x) - x) < w + 34 && Math.abs(Z(p.z) + 8 - y) < 18)) continue; put.push([x, y, w]); word(q.name, x, y, q.k === 'park' ? '#b9d9a8' : '#e9dcc0', '600 11px Inter, Arial'); } }
  for (const q of world.stops || []) { const x = X(q.x), y = Z(q.z); g.fillStyle = '#f4f0e6'; g.beginPath(); g.arc(x, y, s < .3 ? 3.5 : 7, 0, 7); g.fill(); g.lineWidth = s < .3 ? 2 : 3; g.strokeStyle = q.c || '#d0312d'; g.stroke(); if (s > .55) word(q.name, x, y + 16, '#ffd9a0', '600 11px Inter, Arial'); }
  if (MAP.mark) { const x = X(MAP.mark.x), y = Z(MAP.mark.z); g.fillStyle = '#ff5a3c'; g.strokeStyle = '#000'; g.lineWidth = 2; g.beginPath(); g.arc(x, y - 16, 8, Math.PI * .85, Math.PI * .15); g.lineTo(x, y); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y - 16, 3, 0, 7); g.fill(); }
  g.save(); g.translate(X(px), Z(pz)); g.rotate(-yaw); g.fillStyle = '#ffd200'; g.strokeStyle = '#000'; g.lineWidth = 2; g.beginPath(); g.moveTo(0, -11); g.lineTo(8, 9); g.lineTo(0, 5); g.lineTo(-8, 9); g.closePath(); g.stroke(); g.fill(); g.restore();
  if (world.attribution) { g.font = '11px Inter, Arial'; g.textAlign = 'right'; g.fillStyle = 'rgba(255,255,255,0.75)'; g.fillText(world.attribution, W - 10, H - 12); }
}

// ---------------------------------------------------------------- audio
const audio = { snd: null }, vol = { steps: 1, city: 1 };
try { const v = JSON.parse(localStorage.getItem('ends.vol') || '{}'); for (const k in vol) if (v[k] >= 0 && v[k] <= 1.5) vol[k] = v[k]; } catch (e) { }
function startAudio() { try { if (audio.snd) audio.snd.hush(false); else audio.snd = new Sound(vol); } catch (e) { audio.snd = null; } }
const hush = () => { if (audio.snd) audio.snd.hush(true); };
document.addEventListener('visibilitychange', () => { if (document.hidden) hush(); else if (started && !halted) startAudio(); });
const indoors = () => world.shops?.in ? world.shops.in.kind : (k => k === true ? 'shop' : k || null)(world.indoors?.(player.x, player.z, player.y));
let stepN = 0;
function footstep(v, run) { const S = audio.snd; if (S && !S.off) S.step(indoors() ? 'floor' : world.at && player.y > -1 && player.y < .3 && world.at(player.x, player.z) === 4 ? 'grass' : 'stone', v, stepN++ % 2 ? .07 : -.07, run); }
const HEAR = { x: 0, y: 0, z: 0, rx: 1, rz: 0, cars: [], people: [], train: 999, trainSide: 0, rain: false, water: 999, day: false, room: null, moving: false, club: null, tube: null, bike: 0 };
function listen(dt, speed) {
  const S = audio.snd; if (!S || S.off) return; const c = camera.position, e = camera.matrixWorld.elements, p = PRESETS[ORDER[presetIdx]];
  HEAR.x = c.x; HEAR.y = c.y; HEAR.z = c.z; HEAR.rx = e[0]; HEAR.rz = e[2]; HEAR.cars = traffic.cars; HEAR.people = peds.list; HEAR.rain = raining; HEAR.day = p.lamps < .5; HEAR.room = freeCam ? null : indoors(); HEAR.moving = speed > .3;
  HEAR.train = train.dist ? train.dist(c.x, c.z) : 999; HEAR.trainSide = 0; if (HEAR.train < 200 && train.c) { let n = null, m = 1e9; for (const h of train.c) { const d = Math.hypot(h.position.x - c.x, h.position.z - c.z); if (h.visible && d < m) { m = d; n = h; } } if (n) HEAR.trainSide = ((n.position.x - c.x) * e[0] + (n.position.z - c.z) * e[2]) / Math.max(m, 6); }
  HEAR.tube = world.tube?.hear() || null; HEAR.club = HEAR.tube ? null : world.club?.hear(c.x, c.z, c.y); HEAR.bike = bike.on ? Math.abs(bike.v) : 0; HEAR.water = world.wet ? world.wet(c.x, c.z) : 999; S.update(dt, HEAR);
}

// ---------------------------------------------------------------- input
const keys = {}, talk = new Talk();
let locked = false, halted = false, started = false, thirdPerson = false, showMap = false, hudOn = true;
const player = { x: city.spawn.x, y: 0.15, z: city.spawn.z, vy: 0, yaw: city.spawn.yaw, pitch: 0.02, grounded: true, dist: 0, vx: 0, vz: 0 };
addEventListener('keydown', e => {
  if (!started || halted) return;
  keys[e.code] = true;
  if (e.code === 'KeyE') { MODES[0].msaa = MODES[0].msaa ? 0 : 4; resize(); toast(MODES[0].msaa ? 'Smooth edges' : 'Hard edges'); }
  const shot = /^Digit[1-9]$/.test(e.code) && !e.repeat && world && world.refs && !(keys.KeyW || keys.KeyA || keys.KeyS || keys.KeyD) ? Object.keys(world.refs)[+e.code[5] - 1 + (e.shiftKey ? 9 : 0)] : null; // the video's own camera spots, until you move
  if (shot && started && shot.length > 1) { const r = world.refs[shot], w = r.walk; camera.fov = 62; camera.updateProjectionMatrix(); if (r.weather !== undefined) sceneWeather(r.weather); if (r.mood) __ends.mood(r.mood); __ends.go(w[0], w[1], w[3], w[4], w[2]); if (world.stage) world.stage(shot); toast(shot[0].toUpperCase() + shot.slice(1)); } // a sight: you stand there
  else if (shot && started) { lastShot = shot; sceneWeather(0); const r = world.refs[shot]; if (r.mood) __ends.mood(r.mood); if (world.stage) world.stage(shot); __ends.view(...r.pos, r.yaw, r.fov, r.pitch); toast('Video shot ' + shot); }
  if (freeCam && world && world.refs && /^(Key[WASD]|Arrow|Space)/.test(e.code)) { const p = camera.position; const w = (world.refs[lastShot] || {}).walk || [Math.max(-12.5, p.x), p.z]; __ends.go(w[0], w[1], w[3] ?? camera.rotation.y, w[4] ?? camera.rotation.x, w[2] ?? 0.3); camera.fov = 62; camera.updateProjectionMatrix(); }
  if (e.code === 'KeyF' && !freeCam && !e.repeat) talk.press(player, peds.list, raining) || world.tube?.pick();
  if (e.code === 'KeyV') { thirdPerson = !thirdPerson; toast(thirdPerson ? 'Third person' : 'First person'); }
  if (e.code === 'Escape' && picking) { picking = false; if (showMap) { openMap(false); lock(); } else pause(true); }
  if (e.code === 'KeyG' && !e.repeat && !touch) { if ($('goto').classList.contains('on')) { sights(false); lock(); } else { sights(true); if ($('goto').children.length) { picking = true; if (document.pointerLockElement) document.exitPointerLock(); } } }
  if (e.code === 'KeyT') { presetIdx = (presetIdx + 1) % ORDER.length; applyPreset(); }
  if (e.code === 'KeyR') { setWeather((weather + 1) % 3); sky_ = weather; try { localStorage.setItem('ends.ground', weather); } catch (e) { } showPick(); toast(['Drying up', 'Rain', 'Rain\'s stopped'][weather]); }
  if (e.code === 'KeyP') { resIdx = (resIdx + 1) % MODES.length; resize(); toast(MODES[resIdx].name); }
  if (e.code === 'KeyJ') { wobble = (wobble + 1) % 3; resize(); toast(['Vertex wobble off', 'Vertex wobble on', 'Vertex wobble heavy'][wobble]); }
  if (e.code === 'KeyM' && !e.repeat) { const to = !showMap; openMap(to); if (!to && !touch) lock(); }
  if (e.code === 'KeyB' && !e.repeat && !freeCam) bikeKey();
  if (e.code === 'KeyH') { hudOn = !hudOn; document.body.classList.toggle('nohud', !hudOn); }
  if (e.code === 'Space') e.preventDefault();
});
addEventListener('keyup', e => { keys[e.code] = false; });
addEventListener('blur', () => { for (const k in keys) keys[k] = false; });
document.addEventListener('pointerlockchange', () => { locked = document.pointerLockElement === canvas; if (locked) { mouse.skip = 2; mouse.avg = 0; picking = false; sights(false); pause(false); } else if (started && !touch && !picking) pause(true); }); let picking = false; // the list of places is open and wants the mouse
// Browsers now and then report one huge jump of the mouse that never happened (often right after the pointer is locked): those are thrown away, so the view never snaps round by itself
const mouse = { skip: 0, avg: 0, dropped: 0 };
addEventListener('mousemove', e => {
  if (!locked) return;
  const m = Math.hypot(e.movementX, e.movementY); if (mouse.skip > 0) { mouse.skip--; return; }
  const odd = m > 160 && m > 5 * (mouse.avg + 10); mouse.avg += (Math.min(m, 400) - mouse.avg) * .25; if (odd) { mouse.dropped++; return; } // a real flick builds up over several reports
  player.yaw -= e.movementX * 0.0022; player.pitch -= e.movementY * 0.0022;
  player.pitch = Math.max(-1.45, Math.min(1.45, player.pitch));
});
const letGo = () => { for (const k in keys) keys[k] = false; stick.id = look.id = null; stick.dx = stick.dy = 0; showStick(); };
function pause(on) { halted = on; $('paused').style.display = on ? 'flex' : 'none'; if (on) { openMap(false); $('goto').classList.remove('on'); letGo(); hush(); } else if (started) startAudio(); }
// the browser may say no for a second after Esc: ask once more, and until it says yes the pause screen stays up, so you are never stuck
let lockTry = 0;
function lock(again = true) { const no = () => { if (!started || locked || touch || picking || showMap) return; pause(true); clearTimeout(lockTry); if (again) lockTry = setTimeout(() => { if (started && halted && !locked) lock(false); }, 1300); }; try { const p = canvas.requestPointerLock(); if (p && p.catch) p.catch(no); } catch (e) { no(); } }
document.addEventListener('pointerlockerror', () => { if (started && !locked && !touch && !picking && !showMap) pause(true); });
function carryOn() { document.activeElement?.blur?.(); if (touch) pause(false); else { startAudio(); lock(); } }
// back to the title screen. The place you are in stays loaded, so you can carry on; another place loads from scratch
function mainMenu() { clearTimeout(lockTry); picking = false; $('goto').classList.remove('on'); started = false; halted = false; letGo(); hush(); openMap(false); $('paused').style.display = 'none'; document.body.classList.remove('playing'); $('start').style.display = 'flex'; $('go').textContent = 'Carry on'; status(''); if (document.pointerLockElement) document.exitPointerLock(); $('go').focus({ preventScroll: true }); }
// touch: left half = move stick, right half = look
let touch = TOUCH; document.body.classList.toggle('touch', touch); const stick = { id: null, x: 0, y: 0, dx: 0, dy: 0 }, look = { id: null, x: 0, y: 0 };
addEventListener('touchstart', e => {
  touch = true; document.body.classList.add('touch'); if (!started || halted) return;
  for (const t of e.changedTouches) {
    if (t.target.closest && t.target.closest('button,input,#paused,#start,#mapbox,#goto')) continue;
    if (t.clientX < innerWidth / 2 && stick.id === null) { stick.id = t.identifier; stick.x = t.clientX; stick.y = t.clientY; stick.dx = stick.dy = 0; showStick(); }
    else if (look.id === null) { look.id = t.identifier; look.x = t.clientX; look.y = t.clientY; }
  }
}, { passive: true });
addEventListener('touchmove', e => {
  for (const t of e.changedTouches) {
    if (t.identifier === stick.id) { stick.dx = Math.max(-1, Math.min(1, (t.clientX - stick.x) / 50)); stick.dy = Math.max(-1, Math.min(1, (t.clientY - stick.y) / 50)); showStick(); }
    if (t.identifier === look.id) { player.yaw -= (t.clientX - look.x) * 0.005; player.pitch -= (t.clientY - look.y) * 0.004; player.pitch = Math.max(-1.4, Math.min(1.4, player.pitch)); look.x = t.clientX; look.y = t.clientY; }
  }
}, { passive: true });
for (const n of ['touchend', 'touchcancel']) addEventListener(n, e => { for (const t of e.changedTouches) { if (t.identifier === stick.id) { stick.id = null; stick.dx = stick.dy = 0; showStick(); } if (t.identifier === look.id) look.id = null; } });
// the walking stick shows where your thumb went down
function showStick() { const s = $('stick'), on = stick.id !== null; s.classList.toggle('on', on); if (!on) return; s.style.left = stick.x + 'px'; s.style.top = stick.y + 'px'; const l = Math.max(1, Math.hypot(stick.dx, stick.dy)); s.firstElementChild.style.transform = `translate(${stick.dx / l * 34}px,${stick.dy / l * 34}px)`; }
// the saved views, for those without number keys
function sights(on) { const el = $('goto'); if (on && !el.children.length) for (const k of Object.keys(world.refs || {})) { const b = document.createElement('button'); b.type = 'button'; b.textContent = k.length > 1 ? k[0].toUpperCase() + k.slice(1) : VIEWS[k] || 'View ' + k; b.addEventListener('click', () => { sights(false); const r = world.refs[k], w = r.walk || [r.pos[0], r.pos[2], .3, r.yaw, r.pitch]; if (k.length < 2) sceneWeather(0); else if (r.weather !== undefined) sceneWeather(r.weather); if (r.mood) __ends.mood(r.mood); camera.fov = 62; camera.updateProjectionMatrix(); if (world.stage) world.stage(k); __ends.go(w[0], w[1], w[3] ?? r.yaw, w[4] ?? 0, w[2] ?? .3); toast(b.textContent); if (!touch) lock(); }); el.appendChild(b); } el.classList.toggle('on', on); }
const VIEWS = { A: 'Estate parade', B: 'Under the canopy', C: 'Electronics shop', D: 'Garage court', E: 'Barber and chip shop', F: 'Back alley', G: 'Clothes bank', H: 'Launderette', K: 'High street', M: 'Club queue', J: 'Terraces and arches', I: 'Rooftop', P: 'Cathedral alley', O: 'Rooftop with water tank', N: 'Roof bar', Q: 'River walk', L: 'Docks' };
$('tG').addEventListener('click', () => { if (started && !halted) sights(!$('goto').classList.contains('on')); });
for (const [id, code] of [['tV', 'KeyV'], ['tT', 'KeyT'], ['tR', 'KeyR'], ['tJ', 'Space'], ['tM', 'KeyM'], ['tF', 'KeyF'], ['tB', 'KeyB']]) {
  const el = $(id); if (!el) continue;
  el.addEventListener('touchstart', ev => { ev.preventDefault(); dispatchEvent(new KeyboardEvent('keydown', { code })); setTimeout(() => dispatchEvent(new KeyboardEvent('keyup', { code })), 120); });
}

// ---------------------------------------------------------------- player movement
// ---------------------------------------------------------------- the bike
// B gets you on wherever you are, and off again; it stays where you leave it. W pedals, S brakes, A and D steer. The mouse only looks: the view turns with the bike, and stays where you point it. It cannot come indoors.
const bike = { on: false, v: 0, h: 0, lean: 0, crank: 0, roll: 0, x: 0, z: 0, y: 0, g: null };
function placeBike(dt) { const g = bike.g; if (!g) return; if (bike.on) { bike.x = player.x; bike.z = player.z; bike.y = player.y + eyeOff; } g.g.position.set(bike.x, bike.y, bike.z); g.g.rotation.set(0, bike.h + Math.PI, bike.on ? bike.lean : -.16, 'YXZ'); g.wheels.forEach(w => { w.rotation.x = bike.roll; }); g.crank.rotation.x = bike.crank; g.steer.rotation.y = bike.on ? bike.turn || 0 : .35; g.relight?.(); }
function offBike() { if (!bike.on) return; bike.on = false; bike.v = 0; player.vx *= .3; player.vz *= .3; peds.player.pose = 'stand'; peds.player.tilt = 0; placeBike(0); }
function bikeKey() {
  if (!world.bike) return; if (bike.on) { offBike(); toast('Parked. B to get back on'); return; } if (world.deep || indoors()) { toast('Not in here'); return; } if (!player.grounded || player.y > 1.2) { toast('Not up here'); return; }
  const near = bike.g && bike.y > -50 && Math.hypot(bike.x - player.x, bike.z - player.z) < 3.5; bike.g ||= world.bike(); bike.on = true; bike.v = bike.w = 0; bike.h = player.yaw; if (near) { player.x += (bike.x - player.x) * .6; player.z += (bike.z - player.z) * .6; } peds.player.pose = 'cycle'; audio.snd?.once('bell', .22, { bus: audio.snd.stepBus }); toast(near ? 'Back on' : touch ? 'Hire bike: left thumb rides and steers, right thumb looks' : 'Hire bike: W pedal, S brake, A and D steer, mouse looks'); placeBike(0);
}
function steerBike(dt, fwd, strafe, run) {
  const sp = Math.abs(bike.v), aim = -Math.max(-1, Math.min(1, strafe)) * Math.min(1.9, .7 + sp * .4) * Math.min(1, 9.5 / Math.max(sp, 1)); bike.w = (bike.w || 0) + (aim - (bike.w || 0)) * Math.min(1, dt * 7); const w = Math.abs(bike.w) < .004 ? 0 : bike.w; bike.h += w * dt; player.yaw += w * dt;
  const top = run ? 10.5 : 7.2, a = fwd > .1 ? bike.v < top * fwd ? 3.4 * (1.15 - bike.v / top) : -1.2 : fwd < -.1 ? bike.v > .2 ? -8 : bike.v > -1.2 ? -1.6 : 0 : bike.v > 0 ? -.9 : 1.5; bike.v += a * dt; if (Math.abs(fwd) < .1 && Math.abs(bike.v) < .08) bike.v = 0;
  bike.lean += (Math.max(-.42, Math.min(.42, w * bike.v * .055)) - bike.lean) * Math.min(1, dt * 7); bike.turn = (bike.turn || 0) + (Math.max(-.6, Math.min(.6, w * .28)) - (bike.turn || 0)) * Math.min(1, dt * 9); bike.roll += bike.v * dt / .34; if (fwd > .1) bike.crank += bike.v * dt / .34 / 2.6; player.vx = -Math.sin(bike.h) * bike.v; player.vz = -Math.cos(bike.h) * bike.v;
}
let world, peds, traffic, train;
const camTarget = new THREE.Vector3();
let eyeOff = 0, camSide = .45; // what the eye still lags behind the feet after a step up or down
let bobT = 0, stepAcc = 0, wasGrounded = true, camDist = 3.4;
function updatePlayer(dt) {
  const fwd = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0) - stick.dy;
  const strafe = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0) + stick.dx;
  const run = keys.ShiftLeft || keys.ShiftRight || Math.hypot(stick.dx, stick.dy) > 0.95;
  const sp = run ? 6.6 : 3.1;
  const sy = Math.sin(player.yaw), cy = Math.cos(player.yaw);
  let mx = -sy * fwd + cy * strafe, mz = -cy * fwd - sy * strafe;
  const ml = Math.hypot(mx, mz); if (ml > 1) { mx /= ml; mz /= ml; }
  const k = Math.min(1, dt * (player.grounded ? 10 : 2.5));
  if (bike.on) steerBike(dt, fwd, strafe, run); else { player.vx += (mx * sp - player.vx) * k; player.vz += (mz * sp - player.vz) * k; }
  const p = { x: player.x + player.vx * dt, z: player.z + player.vz * dt };
  // jump / gravity
  if (keys.Space && player.grounded && !bike.on) { player.vy = 4.8; player.grounded = false; }
  player.vy -= 15 * dt;
  let ny = player.y + player.vy * dt;
  world.phys.resolve(p, 0.32, Math.max(player.y, ny), Math.max(player.y, ny) + 1.75);
  if (bike.on) { const s = bike.v < 0 ? -1 : 1, fx = -Math.sin(bike.h) * .62 * s, fz = -Math.cos(bike.h) * .62 * s, q = { x: p.x + fx, z: p.z + fz }, Y = Math.max(player.y, ny); world.phys.resolve(q, .22, Y, Y + 1.2); p.x += q.x - p.x - fx; p.z += q.z - p.z - fz; const t = { x: p.x, z: p.z }; world.phys.resolve(t, .3, Y, Y + 1.7); if (Math.hypot(t.x - p.x, t.z - p.z) > .04 || Math.hypot(p.x - player.x, p.z - player.z) > Math.abs(bike.v) * dt + .22) { p.x = player.x; p.z = player.z; bike.v *= -.25; bike.h += (Math.random() - .5) * .3; } } // the front wheel stops at walls too; in a gap too tight for a bike you bounce back out
  // people + cars push back
  for (const o of peds.list) { if (o === peds.player || !o.visible || Math.abs(o.pos.y - player.y) > 1.7) continue; const dx = p.x - o.pos.x, dz = p.z - o.pos.z, d = Math.hypot(dx, dz); if (d < 0.62 && d > 0.001) { p.x = o.pos.x + dx / d * 0.62; p.z = o.pos.z + dz / d * 0.62; if (world.shops?.in) world.phys.resolve(p, 0.32, Math.max(player.y, ny), Math.max(player.y, ny) + 1.75); } }      // nobody behind a counter can shove you through the wall
  for (const c of traffic.cars) {
    const cy = c.y || 0; if (ny > cy + c.h || ny < cy - 1.5) continue;
    const dx = p.x - c.x, dz = p.z - c.z; const cs = Math.cos(c.yaw), sn = Math.sin(c.yaw);
    let lx = dx * cs - dz * sn, lz = dx * sn + dz * cs; const hw = c.w / 2 + 0.3, hl = c.l / 2 + 0.3;
    if (Math.abs(lx) < hw && Math.abs(lz) < hl) { if (hw - Math.abs(lx) < hl - Math.abs(lz)) lx = Math.sign(lx) * hw; else lz = Math.sign(lz) * hl; p.x = c.x + lx * cs + lz * sn; p.z = c.z - lx * sn + lz * cs; }
  }
  const g = world.phys.ground(p.x, p.z, player.y);
  if (ny <= g) { ny = g; if (!player.grounded && player.vy < -3) footstep(.16); player.vy = 0; player.grounded = true; }
  else if (ny > g + 0.02) player.grounded = player.grounded && ny - g < 0.25 && player.vy <= 0 ? (ny = g, true) : false;
  const ceil = world.phys.ceiling(p.x, p.z, ny);
  if (ny + 1.8 > ceil) { ny = Math.min(ny, ceil - 1.8); player.vy = Math.min(player.vy, 0); }
  if (player.grounded && Math.abs(ny - player.y) < .6) eyeOff += player.y - ny; eyeOff *= Math.exp(-dt * 13); if (Math.abs(eyeOff) > .6) eyeOff = 0;
  const moved = Math.hypot(p.x - player.x, p.z - player.z);
  // the edge of the map only stops you going further out: it never moves you, which could put you inside a house standing on the line
  const b = (world.boundsAt && world.boundsAt(player.x, player.z)) || world.bounds || [-309, 309, -319, 134], stay = (v, was, lo, hi) => Math.max(Math.min(lo, was), Math.min(Math.max(hi, was), v));
  player.x = stay(p.x, player.x, b[0], b[1]); player.z = stay(p.z, player.z, b[2], b[3]); player.y = ny;
  // walk cycle + footsteps
  const speed = moved / Math.max(dt, 1e-4);
  if (bike.on) { if (speed < Math.abs(bike.v) * .6) bike.v *= Math.max(0, 1 - dt * 14); if (indoors() || world.deep || player.y < -.4) { const h = bike.h; offBike(); bike.x += Math.sin(h) * 1.6; bike.z += Math.cos(h) * 1.6; bike.y = world.phys.ground(bike.x, bike.z, .3); toast('No bikes inside'); } placeBike(dt); const q = peds.player; q.pos.set(player.x, player.y + eyeOff, player.z); q.yaw = bike.h + Math.PI; q.swing = 0; q.phase = bike.crank; q.tilt = bike.lean; stepAcc = .9; bobT = 0; return speed; }
  if (player.grounded && speed > 0.3) { const len = run ? 2.05 : 1.35; stepAcc += moved; bobT = stepAcc / len * Math.PI * 2; if (stepAcc > len) { stepAcc -= len; if (stepAcc > len) stepAcc = 0; footstep(run ? .16 : .115, run); } } else stepAcc = .9;
  const pp = peds.player;
  pp.pos.set(player.x, player.y, player.z); pp.yaw = player.yaw + Math.PI;
  pp.swing = Math.min(1, speed / 1.4) * (player.grounded ? 1 : 0.2); pp.stride = run ? 4.1 : 2.7; pp.phase += dt * speed * Math.PI * 2 / pp.stride;
  return speed;
}
// posts, trunks and lamps are too thin to push the camera about: it used to jump forward at every one you passed
const camSolid = (x, y, z) => { for (const c of world.phys.near(x, z)) { if (y < c.y0 || y > c.y1 || c.hw < .4 && c.hd < .4) continue; const [a, b] = world.phys.local(c, x, z); if (Math.abs(a) <= c.hw && Math.abs(b) <= c.hd) return true; } return false; };
function updateCamera(dt, speed) { if (freeCam) return;
  if (!thirdPerson) {
    const bob = -Math.cos(bobT) * 0.017 * Math.min(1, speed / 3);
    camera.position.set(player.x, player.y + 1.62 + bob + eyeOff, player.z);
    camera.rotation.set(player.pitch, player.yaw, 0, 'YXZ');
  } else {
    camTarget.set(player.x, player.y + 1.55 + eyeOff, player.z);
    const dir = new THREE.Vector3(Math.sin(player.yaw) * Math.cos(player.pitch), -Math.sin(player.pitch), Math.cos(player.yaw) * Math.cos(player.pitch));
    const far = bike.on ? 4.6 : 3.6; let want = far; const low = player.y < -.3 && world.phys.ground(player.x, player.z, player.y) < -.3; // below street level the floor is not at 0
    for (let d = .3; d <= far; d += .1) { const x = camTarget.x + dir.x * d, y = camTarget.y + dir.y * d + .3 * Math.min(1, d), z = camTarget.z + dir.z * d; if (camSolid(x, y, z) || y < (low ? world.phys.ground(x, z, y) + .2 : 0.3)) { want = Math.max(.5, d - .3); break; } }
    camDist = want < camDist ? want : camDist + (want - camDist) * Math.min(1, dt * 4); // never behind a wall, even for a moment; glides back out
    let side = .45; const cx = camTarget.x + dir.x * camDist, cy = camTarget.y + dir.y * camDist + .3 * Math.min(1, camDist), cz = camTarget.z + dir.z * camDist; while (side > 0 && camSolid(cx + Math.cos(player.yaw) * (side + .12), cy, cz - Math.sin(player.yaw) * (side + .12))) side = Math.max(0, side - .05); // over the shoulder, unless there is a wall there
    camSide = side < camSide ? side : camSide + (side - camSide) * Math.min(1, dt * 5);
    camera.position.set(cx + Math.cos(player.yaw) * camSide, Math.max(low ? -40 : 0.4, cy), cz - Math.sin(player.yaw) * camSide);
    camera.rotation.set(player.pitch, player.yaw, 0, 'YXZ');
  }
}
let poolTimer = 0;
// Lights stay on their lamp while it is wanted and fade in/out, so lit patches never pop.
const poolLamp = new Array(POOL_N).fill(null);
let lampGain = 14;
function lampFull(l) { return lampGain * (l.intensity ?? 1) * (l.prio > 1 ? 1 : lampLevel); }
function updateLightPool(dt) {
  const fade = Math.min(1, dt * 3);
  for (let i = 0; i < POOL_N; i++) {
    const L = pointPool[i], l = poolLamp[i];
    const target = l && l.want ? lampFull(l) : 0;
    L.intensity += (target - L.intensity) * fade;
    if (l && !l.want && L.intensity < 0.3) { L.intensity = 0; poolLamp[i] = null; }
  }
  poolTimer -= dt; if (poolTimer > 0) return; poolTimer = 0.25;
  const cx = camera.position.x, cz = camera.position.z;
  const scored = [];
  for (const l of world.lamps) {
    l.want = false;
    const d = Math.hypot(l.x - cx, l.z - cz);
    if (d > 60) continue;
    // lamps already lit get a bonus so ranking doesn't flip-flop between near-equal lamps
    scored.push([d - (l.prio || 0) * 6 - (poolLamp.includes(l) ? 8 : 0), l]);
  }
  scored.sort((a, b) => a[0] - b[0]);
  for (let i = 0; i < Math.min(POOL_N, scored.length); i++) scored[i][1].want = true;
  for (let i = 0; i < Math.min(POOL_N, scored.length); i++) {
    const l = scored[i][1];
    if (poolLamp.includes(l)) continue;
    const free = poolLamp.indexOf(null);
    if (free < 0) break; // waits until a leaving light has faded out
    const L = pointPool[free]; poolLamp[free] = l;
    L.position.set(l.x, l.y, l.z); L.color.set(l.color); L.distance = 20; L.intensity = 0;
  }
}

// ---------------------------------------------------------------- main loop
let lastShot = '', lastInfo = {}, debugActive = false, freeCam = false;
let last = performance.now(), fpsAt = last, fpsAcc = 0, fpsN = 0, t = 0;
// a phone that cannot keep up gets a little less to draw, one step at a time; it never goes back up, so nothing flickers between the two
let slowT = 0, slowN = 0;
function easeOff(real) {
  if (!LITE || !started || halted || document.hidden || real > 1) { slowT = slowN = 0; return; } slowT += real; slowN++; if (slowT < 4) return; const fps = slowN / slowT; slowT = slowN = 0; if (fps > 26 || EASE.step >= 3) return;
  EASE.step++; if (EASE.step === 1) { EASE.reach = .5; world.refill?.(camera.position.x, camera.position.z); } else if (EASE.step === 2) EASE.mirror = false; else { EASE.scale = .75; resize(); }
}
canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); if (started) mainMenu(); $('go').disabled = true; $('go').textContent = 'Out of memory'; status('This device ran out of graphics memory. Close other tabs and reload, or try one of the smaller places.'); });
function loop(now) {
  requestAnimationFrame(loop); easeOff((now - last) / 1000);
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  tick(dt);
}
// a place you have only just gone to: the picture stays dark until the streets round you are there, and you stand still until there is ground under you
const veil = document.createElement('div'); veil.style.cssText = 'position:fixed;inset:0;background:#0b0a0f;color:#cfc8bd;display:flex;align-items:center;justify-content:center;font:600 15px Inter,Arial;letter-spacing:.04em;opacity:0;pointer-events:none;transition:opacity .25s;z-index:3'; document.body.appendChild(veil); let going = 0;
function arriving() {
  const T = world.tiles; if (!T || world.inDocks(player.x)) { if (going) { going = 0; veil.style.opacity = 0; } return false; } const firm = T.ready(player.x, player.z);
  if (going && (T.whole(player.x, player.z, 140) || performance.now() - going > 20000 && firm)) { going = 0; veil.style.opacity = 0; if (player.y > -1 && player.y < 1.2) player.y = world.phys.ground(player.x, player.z, .3); player.vy = 0; world.refill?.(player.x, player.z); return false; }
  if (!firm && !going) { going = performance.now(); } if (going && veil.style.opacity !== '1') { veil.style.transition = 'none'; veil.textContent = world.zoneAt(player.x, player.z) || 'London'; veil.style.opacity = 1; veil.offsetWidth; veil.style.transition = 'opacity .25s'; } return !firm || !!going;
}
function tick(dt) {
  t += dt;
  { const n = performance.now(); fpsAcc += Math.min(2, (n - fpsAt) / 1000); fpsAt = n; } fpsN++; if (fpsAcc > 0.5) { $('fps').textContent = Math.round(fpsN / fpsAcc) + ' fps'; fpsAcc = 0; fpsN = 0; }
  const active = started && !halted && !showMap && (locked || touch || debugActive);
  peds.player.visible = thirdPerson;
  $('cross').style.visibility = thirdPerson ? 'hidden' : 'visible';
  if (active) world.before?.(dt, player);
  const speed = active && !arriving(dt) ? updatePlayer(dt) : 0;
  updateCamera(dt, speed);
  peds.update(dt, camera.position, player, traffic.cars); talk.update(dt, player, peds.list, world.phys, active && !freeCam && !showMap, world.tube?.canPick() && 'next train');
  traffic.camera = camera; traffic.update(dt, player);
  train.update(dt); if (world.tick) world.tick(dt, camera.position, active ? player : null); if (damp) { const e = camera.matrixWorld.elements, h = Math.hypot(e[8], e[10]) || 1; damp.wet.tick(dt, camera.position, -e[8] / h, -e[10] / h, world.lampList, damp.on, traffic.cars, null); damp.cones.tick(dt, camera.position, world.lampList, WET.uWet.value > .95); }
  updateLightPool(dt);
  sky.position.copy(camera.position); stars.position.copy(camera.position);
  if (M.water && M.water.map) M.water.map.offset.set(t * 0.004, t * 0.012);
  world.refl.uniforms.uCam.value.copy(camera.position); world.refl.uniforms.uTime.value = t;
  world.beacon.color.setHex(Math.sin(t * 4.2) > 0 ? 0xffa020 : 0x3a2008);
  world.blinkMat.opacity = (Math.sin(t * 2.5) > 0.3 ? 1 : 0.08) * (PRESETS[ORDER[presetIdx]].lamps > 0.5 ? 1 : 0.4);
  updateRain(dt, camera.position.x, camera.position.y, camera.position.z);
  { const w = WET.uWet, to = [0, 1, .85][weather]; w.value += Math.max(-dt * .12, Math.min(dt * .25, to - w.value)); if (w.value < .002 && !to) w.value = 0; }
  post.uniforms.uRain.value += ((raining ? 1 : 0) - post.uniforms.uRain.value) * dt;
  // zones
  let zn = '';
  if (world.zoneAt) { zoneTick -= dt; if (zoneTick <= 0) { zoneTick = 0.3; zoneCache = world.zoneAt(player.x, player.z); const st = world.streetAt(player.x, player.z); if (st !== streetName) { streetName = st; $('street').textContent = st; } } zn = zoneCache; }
  else for (const z of world.zones) if (player.x >= z.x0 && player.x <= z.x1 && player.z >= z.z0 && player.z <= z.z1) { zn = z.name; break; }
  // big maps: hide whole chunks past the fog
  if (world.chunks && (cullTick -= dt) <= 0) { cullTick = 0.3; const far2 = (scene.fog.far + 140) ** 2, cx = camera.position.x, cz = camera.position.z;
    for (const m of world.chunks) { if (m.material.fog === false) continue; const bs = m.geometry.boundingSphere; m.visible = (bs.center.x - cx) ** 2 + (bs.center.z - cz) ** 2 < far2 + bs.radius * bs.radius * 2; } }
  if (zn !== zoneName) zoneName = zn;
  if (toastT > 0) { toastT -= dt; if (toastT <= 0) $('toast').classList.remove('on'); }
  if (hudOn) drawRadar(player.x, player.z, player.yaw);
  if (showMap) drawBigMap(player.x, player.z, player.yaw);
  world.lightUp?.(renderer); listen(dt, speed); world.shops?.warm?.(renderer, camera);
  renderFrame();
}

// ---------------------------------------------------------------- boot
async function boot() {
  try {
    status('Pouring concrete…'); await frame();
    const T = baseTextures(); window.__T = T;
    status('Loading…'); await frame();
    world = await city.build(scene, T); window.__W = world; if (world.tube) world.tube.say = toast; world.beat = () => audio.snd?.beat(); world.amb = () => [...AMBIENT.uSide.value, ...AMBIENT.uUp.value, AMBIENT.uOwn.value]; post.uniforms.uRaw.value = world.raw ? 1 : 0;
    if (world.spawn) { player.x = world.spawn.x; player.z = world.spawn.z; player.yaw = world.spawn.yaw; player.y = world.phys.ground(player.x, player.z, 0.3); }
    status('Letting people out…'); await frame();
    if (world.mood) presetIdx = Math.max(0, ORDER.indexOf(world.mood));
    if (world.life) ({ peds, traffic, train } = world.life); else if (world.study) { // test areas have no people, cars or trains
      peds = { list: [], player: { pos: new THREE.Vector3(), visible: false, yaw: 0, swing: 0, phase: 0 }, update() {} }; traffic = { cars: [], update() {} };
      train = { g: { visible: false }, update() {} };
    } else { peds = new Peds(scene, world, 80); traffic = new Traffic(scene, world); }
    if (!train) train = world.trainPath ? new PathTrain(scene, world.trainPath, world.trainY) : new Train(scene);
    drawMapBase(world);
    if (world.lampList) damp = { wet: new Wet(world.phys), cones: new Cones(scene), on: true }; else if (world.fuel) sceneWeather(2); showPick(); if (sky_ !== null) setWeather(sky_, true); // London has just had a shower
    resize(); applyPreset(); $('toast').classList.remove('on');
    addEventListener('resize', resize);
    requestAnimationFrame(loop);
    status('');
    $('go').disabled = false; $('go').textContent = 'Press start';
    document.body.classList.add('ready');
  } catch (e) { console.error(e); status('Something broke: ' + e.message); }
}
{ // city picker: only built cities are selectable; the rest are listed as coming soon
  const el = $('cities'); el.textContent = '';
  for (const c of CITIES) {
    const b = document.createElement('button'); b.className = 'city' + (c.id === city.id ? ' on' : ''); b.disabled = !!c.soon || c.id === city.id;
    b.innerHTML = c.name + (c.soon ? ' <small>soon</small>' : '');
    b.addEventListener('click', () => { for (const o of el.children) o.disabled = true; $('go').disabled = true; $('go').textContent = 'Loading…'; status('Off to ' + c.name + '…'); try { sessionStorage.setItem('ends.place', c.id); } catch (e) { } location.hash = c.id; setTimeout(() => { status('Reload the page to switch to ' + c.name + '.'); CITIES.forEach((q, i) => { el.children[i].disabled = !!q.soon || q.id === city.id; }); $('go').disabled = false; $('go').textContent = 'Carry on'; }, 4000); setTimeout(() => location.reload(), 60); });
    el.appendChild(b);
  }
  $('kicker').textContent = city.kicker;
}
$('go').addEventListener('click', e => {
  if (e.pointerType === 'touch') { touch = true; document.body.classList.add('touch'); }
  started = true; $('start').style.display = 'none'; document.body.classList.add('playing'); pause(false); if (!touch) lock(); else if (!shown) { shown = true; toast('Left thumb walks, right thumb looks'); toastT = 4; }
}); let shown = false;
$('paused').addEventListener('click', e => { if (!e.target.closest('button,input,label,.prow')) carryOn(); });
for (const b of $('pGround').children) b.addEventListener('click', () => pickWeather(b.dataset.v === 'null' ? null : +b.dataset.v));
$('pGo').addEventListener('click', carryOn); $('pMenu').addEventListener('click', mainMenu); $('tP').addEventListener('click', () => { if (started) pause(true); });
for (const [id, k] of [['vSteps', 'steps'], ['vCity', 'city']]) { const el = $(id); el.value = Math.round(vol[k] * 100); el.addEventListener('input', () => { vol[k] = el.value / 100; if (audio.snd) audio.snd.setVol(k, vol[k]); try { localStorage.setItem('ends.vol', JSON.stringify(vol)); } catch (e) { } }); }
// tiny console hook for poking around: __ends.go(x, z, yaw)
window.__ends = { renderer, scene, audio, hear: HEAR, menu: mainMenu, state: () => ({ started, halted, locked, touch }),
  player, go(x, z, yaw = player.yaw, pitch = 0, y = 0.3) { freeCam = false; if (world.tiles && !world.inDocks(x) && !world.tiles.whole(x, z, 140)) going = performance.now(); if (y > -1) world.leaveTube?.(); player.x = x; player.z = z; player.yaw = yaw; player.pitch = pitch; player.y = world.phys.ground(x, z, y); player.vy = 0; player.vx = 0; player.vz = 0; eyeOff = 0; },
  bike, bikeKey, mouse, tp(v) { thirdPerson = v; }, time(i) { presetIdx = i; applyPreset(); }, mood(n) { const i = ORDER.indexOf(n); if (i >= 0 && i !== presetIdx) { presetIdx = i; applyPreset(); } }, rain(v) { setWeather(v ? 1 : 0, true); }, wet(v) { setWeather(v ? 2 : 0, true); },
  info() { return { ...lastInfo, geos: renderer.info.memory.geometries, zone: zoneName, meshes: scene.children.length }; },
  key(code, down) { keys[code] = down; },
  grab() { const b = new Uint16Array(rt.width * rt.height * 4); renderer.readRenderTargetPixels(rt, 0, 0, rt.width, rt.height, b); return { w: rt.width, h: rt.height, b }; },
  wob(v) { wobble = v; resize(); },
  mode(i) { resIdx = i; resize(); },
  get camera() { return camera; }, shot(x, y, z, tx, ty, tz) { freeCam = true; camera.position.set(x, y, z); camera.lookAt(tx, ty, tz); camera.updateMatrixWorld(); sky.position.copy(camera.position); stars.position.copy(camera.position); return this.stats(); },
  view(x, y, z, yaw, fov, pitch = 0) { freeCam = true; camera.fov = fov; camera.updateProjectionMatrix(); camera.position.set(x, y, z); camera.rotation.set(pitch, yaw, 0, 'YXZ'); camera.updateMatrixWorld(); sky.position.copy(camera.position); stars.position.copy(camera.position); return this.stats(); },
  msaa(n) { MODES[0].msaa = n; resize(); },
  lights() { return pointPool.map((L, i) => [+L.position.x.toFixed(1), +L.position.y.toFixed(1), +L.position.z.toFixed(1), +L.intensity.toFixed(1), poolLamp[i] ? poolLamp[i].prio : null]); },
  tune(o) { Object.assign(PRESETS[ORDER[presetIdx]], o); applyPreset(); }, get lampGain() { return lampGain; }, set lampGain(v) { lampGain = v; },
  // render one frame and measure the final image like the footage stats (mean rgb, HSV sat/val, p5/p95 of V)
  stats() {
    renderFrame(); const gl = renderer.getContext(), W = gl.drawingBufferWidth, H = gl.drawingBufferHeight;
    const b = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, b);
    let r = 0, g = 0, bl = 0, sat = 0, val = 0; const vs = new Uint32Array(256), n = W * H;
    for (let i = 0; i < b.length; i += 4) { const R = b[i], G = b[i + 1], B = b[i + 2], mx = Math.max(R, G, B), mn = Math.min(R, G, B);
      r += R; g += G; bl += B; val += mx; sat += mx ? (mx - mn) / mx * 255 : 0; vs[mx]++; }
    const pct = q => { let a = 0; for (let k = 0; k < 256; k++) { a += vs[k]; if (a >= n * q) return k; } return 255; };
    return { rgb: [r / n | 0, g / n | 0, bl / n | 0], sat: sat / n | 0, val: val / n | 0, p5: pct(0.05), p95: pct(0.95) };
  },
  frame(n = 1) { for (let i = 0; i < n; i++) tick(1 / 60); return 'ok'; }, step(dt) { world.before?.(dt, player); const speed = updatePlayer(dt); updateCamera(dt, speed); world.tick?.(dt, camera.position, player); }, // moves the game on without drawing it
  sim(n, dt = 1 / 60) { let maxY = 0; for (let i = 0; i < n; i++) { world.before?.(dt, player); updatePlayer(dt); traffic.update(dt, player); maxY = Math.max(maxY, player.y); } return { x: +player.x.toFixed(2), y: +player.y.toFixed(2), z: +player.z.toFixed(2), maxY: +maxY.toFixed(2), g: player.grounded }; }, active(v) { debugActive = v; },
  talk, start() { started = true; $('start').style.display = 'none'; document.body.classList.add('playing'); },
};
boot();
