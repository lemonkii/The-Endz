// People, traffic and trains for the Blender-made places. Same contract main.js expects: peds.list, peds.player, traffic.cars, train.g.
// Everything here faces +Z at yaw 0, so a yaw of a points along (sin a, cos a).
import * as THREE from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { litBy } from './assets.js';
import { heed } from './talk.js';

const TAU = Math.PI * 2, wrap = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI;
// a polyline in game x/z with lengths, so walkers and cars can be placed by distance
export function path(pts) {
  const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const at = (s, o) => { let i = 1; while (i < L.length - 1 && s > L[i]) i++; const a = pts[i - 1], b = pts[i], k = (s - L[i - 1]) / (L[i] - L[i - 1]); o.x = a[0] + (b[0] - a[0]) * k; o.z = a[1] + (b[1] - a[1]) * k; o.a = Math.atan2(b[0] - a[0], b[1] - a[1]); return o; };
  return { pts, len: L[L.length - 1], at, near(x, z) { let best = 1e9, s = 0; for (let i = 1; i < pts.length; i++) { const [ax, az] = pts[i - 1], [bx, bz] = pts[i], l = L[i] - L[i - 1], t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / l / l)), d = Math.hypot(ax + (bx - ax) * t - x, az + (bz - az) * t - z); if (d < best) { best = d; s = L[i - 1] + l * t; } } return s; } };
}

// round off the corners of a list of [x, z] points
export function bend(pts, r) { const out = [pts[0]]; for (let i = 1; i < pts.length - 1; i++) { const p = pts[i], u = (q, k) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]), d = Math.min(k, l * .5); return [p[0] + (q[0] - p[0]) / l * d, p[1] + (q[1] - p[1]) / l * d]; }, a = u(pts[i - 1], r), b = u(pts[i + 1], r); for (let t = 0; t <= 6; t++) { const k = t / 6; out.push([0, 1].map(j => (1 - k) ** 2 * a[j] + 2 * k * (1 - k) * p[j] + k * k * b[j])); } } out.push(pts[pts.length - 1]); return out; }

const BONES = ['root', 'spine', 'chest', 'head', 'armL', 'foreL', 'handL', 'armR', 'foreR', 'handR', 'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR', 'skirtF', 'skirtB'];
// standing poses: [bone, x, y, z] in radians
const POSE = {
  stand: [['armL', -.06, .12, -.03], ['armR', .02, -.12, .03], ['foreL', .28, 0, .05], ['foreR', .34, 0, -.05], ['handL', .10, 0, 0], ['handR', .10, 0, 0], ['head', -.03, 0, 0]],
  folded: [['armL', .62, 0, .06], ['armR', .48, 0, -.04], ['foreL', .10, -.12, 1.64], ['foreR', .10, .06, -1.52], ['handL', 0, 0, -.16], ['handR', 0, 0, -.12], ['thighL', 0, 0, -.08], ['thighR', 0, 0, .08], ['footL', 0, 0, .08], ['footR', 0, 0, -.08]],
  phone: [['armL', .05, 0, -.10], ['armR', .55, 0, .06], ['foreL', .15, 0, 0], ['foreR', 1.5, 0, -.35], ['head', -.28, 0, 0]],
  pocket: [['armL', -.10, 0, -.12], ['armR', -.10, 0, .12], ['foreL', .42, 0, .22], ['foreR', .42, 0, -.22], ['thighL', .05, 0, -.05], ['thighR', -.04, 0, .06]],
  hip: [['armL', -.10, 0, -.55], ['armR', .05, 0, .10], ['foreL', .4, 0, 1.35], ['foreR', .15, 0, 0], ['thighL', .1, 0, -.08], ['thighR', 0, 0, .03]],
  talk: [['armL', .05, 0, -.12], ['armR', .5, 0, .18], ['foreL', .3, 0, 0], ['foreR', 1.2, 0, -.1], ['head', 0, .3, 0]],
  strap: [['armR', 2.78, 0, .10], ['foreR', .30, 0, -.1], ['armL', -.04, 0, .04], ['foreL', .22, 0, .05], ['thighL', .03, 0, -.10], ['thighR', -.03, 0, .10], ['head', .06, .2, 0]],
  dance: [['foreL', .16, 0, .05], ['foreR', .2, 0, -.05]],
  cycle: [['spine', -.24, 0, 0], ['chest', -.08, 0, 0], ['head', .24, 0, 0], ['armL', .74, 0, .10], ['armR', .74, 0, -.10], ['foreL', .62, 0, -.06], ['foreR', .62, 0, .06], ['handL', -.2, 0, 0], ['handR', -.2, 0, 0]],
  sit: [['thighL', 1.45, 0, -.12], ['thighR', 1.5, 0, .14], ['shinL', -1.35, 0, 0], ['shinR', -1.2, 0, 0], ['armL', .55, 0, -.12], ['armR', .5, 0, .12], ['foreL', .75, 0, .2], ['foreR', .85, 0, -.2], ['spine', .16, 0, 0]],
  // sitting on the ground, in a deckchair, holding a pint, taking a picture
  lounge: [['spine', .06, 0, 0], ['head', -.42, 0, 0], ['armL', -1.10, 0, -.16], ['armR', -1.10, 0, .16], ['thighL', .86, 0, -.10], ['thighR', 1.50, 0, .12], ['shinL', -.06, 0, 0], ['shinR', -1.55, 0, 0], ['footL', .2, 0, 0], ['footR', .5, 0, 0]],
  cross: [['spine', -.16, 0, 0], ['chest', -.10, 0, 0], ['head', .10, 0, 0], ['armL', .55, 0, -.10], ['armR', .50, 0, .10], ['foreL', .62, 0, .35], ['foreR', .70, 0, -.35], ['thighL', 1.36, 0, -.80], ['thighR', 1.36, 0, .80], ['shinL', -2.05, 0, 0], ['shinR', -2.05, 0, 0]],
  deck: [['spine', .02, 0, 0], ['head', -.40, 0, 0], ['armL', .18, 0, -.10], ['armR', .15, 0, .10], ['foreL', .92, 0, .28], ['foreR', .98, 0, -.28], ['thighL', 1.02, 0, -.09], ['thighR', 1.06, 0, .10], ['shinL', -1.12, 0, 0], ['shinR', -1.24, 0, 0], ['footL', -.06, 0, 0]],
  pint: [['armL', -.08, 0, -.12], ['foreL', .40, 0, .22], ['armR', .30, 0, .10], ['foreR', 1.42, 0, -.22], ['handR', 0, 0, 0]],
  // a living statue with one hand out for the hat; a guitar player; somebody on a skateboard
  statue: [['armL', .30, 0, -.50], ['foreL', .20, 0, 1.30], ['armR', .95, 0, .28], ['foreR', .70, 0, -.10], ['handR', .30, 0, 0], ['head', .06, -.35, .05], ['thighR', .20, 0, .10], ['shinR', -.30, 0, 0]],
  strum: [['armL', .42, 0, -.42], ['foreL', 1.62, 0, .10], ['armR', .16, 0, .30], ['foreR', 1.28, 0, -.72], ['head', -.16, .25, 0], ['thighL', .06, 0, -.07], ['thighR', 0, 0, .06]],
  skate: [['root', 0, 0, 0], ['spine', -.22, .5, 0], ['chest', -.10, .25, 0], ['head', .12, .55, 0], ['armL', .35, 0, -.75], ['armR', .20, 0, .70], ['foreL', .55, 0, 0], ['foreR', .60, 0, 0], ['thighL', .62, 0, -.26], ['thighR', .50, 0, .26], ['shinL', -.86, 0, 0], ['shinR', -.80, 0, 0], ['footL', .26, 0, 0], ['footR', .30, 0, 0]],
  snap: [['armL', 1.05, 0, .10], ['armR', 1.05, 0, -.10], ['foreL', 1.62, 0, .42], ['foreR', 1.62, 0, -.42], ['head', -.02, 0, 0], ['thighL', .08, 0, -.05]],
  ride: [['thighL', 1.5, 0, -.16], ['thighR', 1.5, 0, .16], ['shinL', -1.45, 0, 0], ['shinR', -1.45, 0, 0], ['armL', .33, 0, -.33], ['armR', .33, 0, .33], ['foreL', 1.20, 0, .2], ['foreR', 1.20, 0, -.2], ['spine', .12, 0, 0]],
  pillion: [['thighL', 1.35, 0, -.36], ['thighR', 1.35, 0, .36], ['shinL', -1.6, 0, 0], ['shinR', -1.6, 0, 0], ['armL', .46, 0, -.11], ['armR', .46, 0, .11], ['foreL', .98, 0, .47], ['foreR', .98, 0, -.47], ['spine', .08, 0, 0]],
};
const LOW = { lounge: [.12, 0, .70], cross: [.12, 0, 0], deck: [.36, -.10, .52] }; // poses near the ground: height of the hips, how far forward, how far they lean back
export const BEAT = { v: 0 }; // where the club's music has got to, in beats
const WALK = 1.36; // metres in one full cycle of two steps
const LANE = .28; // people keep to one side of the path
const SGN = -1; // the rig's bones rotate the other way round from Blender's pose numbers

export class Crowd {
  constructor(scene, kit, lights, phys) {
    this.scene = scene; this.kit = kit; this.light = litBy(lights); this.phys = phys; this.list = []; this.o = {};
    this.player = this.make('bomber'); this.player.visible = false; this.player.isPlayer = true;
  }
  make(name) {
    const g = clone(this.kit.parts[name + '_rig']), b = {}; g.traverse(o => { const n = o.name.replace(/_\d+$/, ''); if (o.isBone && BONES.includes(n)) b[n] = o; if (o.isSkinnedMesh) o.frustumCulled = false; });
    this.scene.add(g); const rnd = Math.random; let vis = true; const at = n => b[n].getWorldPosition(new THREE.Vector3()).y - g.position.y; g.updateMatrixWorld(true);
    const hip = at('thighL'), knee = at('shinL'), ank = at('footL'), rig = { root: b.root.position.y, a: hip - knee, b: knee - ank, hip: hip - ank, top: hip - b.root.position.y, ank }; // everyone stands at their own height
    const p = { name, g, b, rig, pos: g.position, yaw: 0, swing: 0, phase: rnd() * TAU, seed: rnd() * 100, pose: 'stand', speed: 0, relight: this.light(g) };
    Object.defineProperty(p, 'visible', { get: () => vis, set: v => { vis = v; g.visible = v; } }); return p;
  }
  // at: {x, z, yaw, y?, pose?}  or  {walk: path, s, dir, speed}
  add(name, at) {
    const p = this.make(name); Object.assign(p, { pose: at.pose || 'stand', home: at, speed: at.speed ?? 1.25 + Math.random() * .3, wait: 0 }); this.list.push(p); this.reset(p); return p;
  }
  reset(p) {
    const h = p.home; if (h.walk) { p.walk = h.walk; p.s = h.s; p.dir = h.dir || 1; const q = h.walk.at(p.s, this.o); p.lat = p.dir * LANE; p.pa = q.a; const x = q.x - Math.cos(q.a) * p.lat, z = q.z + Math.sin(q.a) * p.lat; p.pos.set(x, this.phys.ground(x, z, (h.walk.up ?? 0) + .3), z); p.yaw = q.a + (p.dir < 0 ? Math.PI : 0); p.phase = h.ph ?? p.phase; p.sp = 0; p.held = 0; }
    else { p.pos.set(h.x, h.y ?? this.phys.ground(h.x, h.z, .3), h.z); p.yaw = h.yaw; }
  }
  pose_(p, t) {
    const b = p.b, s = p.swing, set = (n, x, y = 0, z = 0) => { b[n].rotation.set(SGN * x, y, z); };
    for (const n of BONES) b[n].rotation.set(0, 0, 0);
    const br = Math.sin(t * 1.5 + p.seed) * .5, sway = Math.sin(t * .55 + p.seed * 3);
    if (s < .98) for (const [n, x, y, z] of POSE[p.pose]) set(n, x * (1 - s), y * (1 - s), z * (1 - s));
    const R = p.rig; b.root.position.set(0, R.root, 0);
    if (s > .02) this.walk_(p, s);
    else if (p.pose === 'statue') { const k = p.bow || 0; b.spine.rotation.x += SGN * -k * .55; b.chest.rotation.x += SGN * -k * .35; b.head.rotation.x += SGN * -k * .2; b.armR.rotation.x += SGN * -k * .5; } // not a breath, until somebody comes close: then a slow bow
    else if (p.pose === 'skate') { b.root.position.y = R.root - .085; b.root.rotation.y = 1.25; b.spine.rotation.z += Math.sin(t * 1.7 + p.seed) * .06; }
    else if (p.pose === 'cycle') { b.root.position.y = .97 - R.top; b.root.position.z = -.20; b.root.rotation.z = -(p.tilt || 0); for (const [n, o] of [['L', 0], ['R', Math.PI]]) { const th = p.phase + o, f = .16 + .165 * Math.sin(th), h = .97 - .30 - .165 * Math.cos(th) - R.ank * .85, d = Math.min(Math.hypot(f, h), (R.a + R.b) * .9985), hip = Math.atan2(f, h) + Math.acos(Math.min(1, (R.a * R.a + d * d - R.b * R.b) / (2 * R.a * d))), bend = Math.PI - Math.acos(Math.max(-1, (R.a * R.a + R.b * R.b - d * d) / (2 * R.a * R.b))); set('thigh' + n, hip, 0, n === 'L' ? -.03 : .03); set('shin' + n, -bend); set('foot' + n, bend - hip - .12 * Math.sin(th)); } }
    else { const low = LOW[p.pose]; if (p.pose === 'sit') b.root.position.y = .50; if (low) { b.root.position.set(0, low[0], low[1]); b.root.rotation.x = -low[2]; } b.chest.rotation.x += br * .018; if (!low && p.pose !== 'sit' && p.pose !== 'ride' && p.pose !== 'pillion') { this.weight_(p, t, sway); }
      if (p.pose === 'dance') { this.dance_(p); return; }
      if (p.pose === 'pint') { const u = (t * .075 + p.seed) % 1, k = p.sip = u < .16 ? Math.sin(u / .16 * Math.PI) ** .7 : 0; b.armR.rotation.x -= k * .42; b.foreR.rotation.x -= k * .62; b.head.rotation.x -= k * .16; } b.head.rotation.y += Math.sin(t * .31 + p.seed * 7) * (p.pose === 'snap' ? .02 : p.sip ? .05 : .28); if (p.pose === 'talk') b.foreR.rotation.x += Math.sin(t * 2.1 + p.seed) * .18; }
  }
  // nobody stands like a post: the weight is on one leg, that hip is up and out, the other knee is soft and its foot a little forward, and the shoulders tip back the other way. Every so often it changes over
  weight_(p, t, sway) {
    const b = p.b, R = p.rig, q = p.seed % 1, k = Math.sin(t * (.10 + q * .06) + p.seed * 5), side = Math.max(-1, Math.min(1, k * 5)), amt = (.55 + .45 * (p.seed * 3 % 1)) * (p.pose === 'talk' || p.pose === 'phone' ? .8 : 1), out = side * .034 * amt + sway * .006, drop = .010 + .012 * amt;
    b.root.position.x = out; b.root.position.y = R.root - drop; b.root.rotation.z = side * .050 * amt; b.root.rotation.y += side * -.07 * amt; b.spine.rotation.z -= side * .050 * amt; b.chest.rotation.z -= side * .035 * amt; b.chest.rotation.x += SGN * -.045 * (.4 + q); b.chest.rotation.y += side * .05 * amt; b.head.rotation.z += side * .030 * amt; b.head.rotation.x += SGN * .03;
    for (const n of ['L', 'R']) { const o = n === 'L' ? -1 : 1, rest = Math.max(0, -side * o) * amt, f = .02 * o * (q - .5) + rest * .10, wide = .098 + rest * .055, hipY = R.hip - drop + b.root.rotation.z * .092 * o, dx = o * (wide - .092) - out, h = Math.hypot(hipY, dx), d = Math.min(Math.hypot(f, h), (R.a + R.b) * .9985), a = Math.atan2(f, h) + Math.acos(Math.min(1, (R.a * R.a + d * d - R.b * R.b) / (2 * R.a * d))), e = Math.PI - Math.acos(Math.max(-1, (R.a * R.a + R.b * R.b - d * d) / (2 * R.a * R.b))), z = Math.atan2(dx, hipY); b['thigh' + n].rotation.set(SGN * a, 0, z - b.root.rotation.z); b['shin' + n].rotation.set(SGN * -e, 0, 0); b['foot' + n].rotation.set(SGN * (e - a), o * (.10 + rest * .30), -z); }
  }
  // on the beat: knees give, weight goes from foot to foot, and the arms do whatever this one thinks is dancing
  dance_(p) {
    const b = p.b, R = p.rig, k = BEAT.v + (p.seed % 1) * .10 - .05, st = p.style || 0, hit = .5 + .5 * Math.cos(k * TAU), sd = Math.sin(k * TAU / 4), sw = Math.sin(k * TAU / 2), big = .7 + (p.seed * 7 % 1) * .5, drop = (.022 + .042 * hit) * big, side = sd * .055 * big; b.root.rotation.z = 0; b.root.position.set(side, R.root - drop, 0);
    for (const n of ['L', 'R']) { const o = n === 'L' ? 1 : -1, up = st === 3 ? Math.max(0, sw * o) * .16 * big : Math.max(0, -sd * o) * .035, h = R.hip - drop - up, d = Math.min(h, (R.a + R.b) * .9985), a = Math.acos(Math.min(1, (R.a * R.a + d * d - R.b * R.b) / (2 * R.a * d))), e = Math.PI - Math.acos(Math.max(-1, (R.a * R.a + R.b * R.b - d * d) / (2 * R.a * R.b))), z = Math.atan2(side, R.hip); b['thigh' + n].rotation.set(SGN * a, 0, -z + .05 * o * -1); b['shin' + n].rotation.set(SGN * -e, 0, 0); b['foot' + n].rotation.set(SGN * (e - a), 0, z); }
    const set = (n, x, y, z) => b[n].rotation.set(SGN * x, y, z), q = .5 + .5 * sw; b.spine.rotation.set(SGN * .06, sd * .10, -sd * .05); b.chest.rotation.set(SGN * (.04 + .05 * hit), sd * .16, sd * .04); b.head.rotation.set(SGN * -(.02 + .15 * hit), -sd * .12, 0);
    if (st === 1) { set('armR', 2.45 + .22 * hit, 0, .22); set('foreR', .55 + .35 * hit, 0, -.1); set('armL', .25, 0, -.18); set('foreL', 1.25 + .2 * hit, 0, .3); }
    else if (st === 2) { for (const [n, o] of [['L', 1], ['R', -1]]) { const w = Math.sin(k * TAU / 2 + (o > 0 ? 0 : Math.PI)); set('arm' + n, .75 + .3 * w, 0, -.12 * o); set('fore' + n, 1.35 - .35 * w, 0, .35 * o); } }
    else if (st === 4) { set('armL', .72, 0, .06); set('foreL', .62 + .06 * hit, 0, .05); set('armR', .70 + .05 * sd, 0, -.05); set('foreR', .66, 0, -.05 + .1 * sd); b.head.rotation.x = SGN * -(.22 + .14 * hit); }     // the DJ looks at the decks
    else { set('armL', .30 + .35 * q, 0, -.14); set('foreL', 1.15 + .3 * hit, 0, .25); set('armR', .30 + .35 * (1 - q), 0, .14); set('foreR', 1.15 + .3 * hit, 0, -.25); }
  }
  // one step after another: each foot lands on the heel, stays where it is while the body passes over it, rolls off the toe and swings through
  walk_(p, k) {
    const b = p.b, R = p.rig, C = p.stride || WALK, duty = Math.min(.6, .84 * R.hip / .83 / C), S = duty * C, fast = Math.min(1, Math.max(0, C - 1.4)), sm = v => v * v * (3 - 2 * v), mix = (n, x, y, z) => { const r = b[n].rotation; r.x += (SGN * x - r.x) * k; r.y += (y - r.y) * k; r.z += (z - r.z) * k; };
    const c2 = Math.cos((p.phase / TAU - duty / 2) * 2 * TAU), drop = (.030 - .016 * c2 + fast * .03) * k, side = Math.cos((p.phase / TAU - duty / 2) * TAU), q = (p.seed % 1), arm = .22 + q * .20 + fast * .25, slouch = .02 + (p.seed * 7 % 1) * .07, roll = .7 + (p.seed * 11 % 1) * .9;
    b.root.position.y = R.root - drop; b.root.position.x = -side * .018 * roll * k; b.root.rotation.z += side * .030 * roll * k; b.spine.rotation.z -= side * .026 * roll * k; const down = R.hip - drop; let top = 0; const th = {};
    for (const n of ['L', 'R']) {
      const u = (((p.phase / TAU + (n === 'R' ? .5 : 0)) % 1) + 1) % 1; let f, y = 0, pitch = 0;
      if (u < duty) { const v = u / duty; f = S * (.5 - v); if (v < .16) pitch = .30 * (1 - v / .16); if (v > .62) { const w = sm((v - .62) / .38); pitch = -.62 * w; y = .115 * Math.sin(.62 * w) * 1.15; f += .035 * w; } }
      else { const v = (u - duty) / (1 - duty), e = sm(v); f = S * (e - .5) + .035 * (1 - e); y = .077 * (1 - v) * (1 - v) + Math.sin(Math.PI * v) * (.055 + fast * .10); pitch = v < .45 ? -.62 + 1.0 * v / .45 * .6 : -.02 + .32 * (v - .45) / .55; }
      const h = down - y, d = Math.min(Math.hypot(f, h), (R.a + R.b) * .9985), hipA = Math.atan2(f, h) + Math.acos(Math.min(1, (R.a * R.a + d * d - R.b * R.b) / (2 * R.a * d))), bend = Math.PI - Math.acos(Math.max(-1, (R.a * R.a + R.b * R.b - d * d) / (2 * R.a * R.b)));
      mix('thigh' + n, hipA, 0, 0); mix('shin' + n, -bend, 0, 0); mix('foot' + n, pitch - hipA + bend, 0, 0); th[n] = f / (S / 2);
    }
    const tw = (th.L - th.R) * .5; b.root.rotation.y = tw * .07 * k; b.chest.rotation.y -= tw * .16 * k; b.head.rotation.y += tw * .09 * k; b.chest.rotation.x += SGN * -(slouch + fast * .10) * k; b.head.rotation.x += SGN * slouch * .7 * k;
    for (const n of ['L', 'R']) { const w = -th[n], o = n === 'L' ? 1 : -1; const own = 1 + (n === 'L' ? .25 : -.25) * (q - .5) * 2; mix('arm' + n, w * arm * own - .04, .12 * o, -.02 * o); mix('fore' + n, .26 + Math.max(0, w) * .34 + fast * .8, 0, .06 * o); mix('hand' + n, .12 - w * .10, 0, 0); }
  }
  // long coats and skirts: the front panel goes with the leading leg, the back panel with the trailing one
  skirt_(p) { const b = p.b; if (!b.skirtF) return; const l = SGN * b.thighL.rotation.x, r = SGN * b.thighR.rotation.x, z = b.root.rotation.z; b.skirtF.rotation.set(SGN * Math.max(0, l, r) * .98, 0, -z); b.skirtB.rotation.set(SGN * Math.min(0, l, r) * 1.0, 0, -z); }
  // is this spot on the same bit of pavement, clear of walls?
  clear(x, z, y) { return Math.abs(this.phys.ground(x, z, y + .1) - y) < .06 && ![[.28, 0], [-.28, 0], [0, .28], [0, -.28]].some(([a, b]) => this.phys.near(x + a, z + b).some(c => { if (c.y1 < y + .3 || c.y0 > y + 1.6) return false; const [u, v] = this.phys.local(c, x + a, z + b); return Math.abs(u) < c.hw && Math.abs(v) < c.hd; })); }
  // walk along the path: keep left, keep a gap to whoever is ahead, step round people standing or coming the other way, turn back if there is no way past
  stroll(p, dt, player) {
    const W = p.walk, q = W.at(p.s, this.o), qx = q.x, qz = q.z, qa = q.a; p.pa += wrap(qa - p.pa) * Math.min(1, dt * 5); const cs = Math.cos(p.pa), sn = Math.sin(p.pa), d = p.dir;
    let want = p.wait > 0 ? 0 : p.speed, lat = d * LANE; p.wait = Math.max(0, p.wait - dt); const near = [];
    const see = (x, y, z, o) => { const dx = x - p.pos.x, dz = z - p.pos.z, r = dx * dx + dz * dz; if (r < 9 && Math.abs(y - p.pos.y) < 1.2) near.push([dx, dz, (dx * sn + dz * cs) * d, (z - qz) * sn - (x - qx) * cs, o, o ? .5 : .66, Math.sqrt(r)]); };
    if (player) see(player.x, player.y, player.z, null); for (const o of this.all || this.list) if (o !== p && !o.out && !o.att) see(o.pos.x, o.pos.y, o.pos.z, o);
    near.sort((a, b) => a[2] - b[2]);
    for (const [, , f, l, o, r] of near) { if (f < -.1 || Math.abs(l - lat) > r + .1) continue; const along = o && o.walk && o.sp > .2 ? Math.cos(o.yaw - p.yaw) : 0;
      if (along > .5) { if (f < 1.15) want = Math.min(want, o.sp * (f < .8 ? .7 : 1)); continue; }                    // same way: fall in behind
      const L = [l - r - .14, l + r + .14].filter(v => Math.abs(v) < 1.35).sort((a, b) => Math.abs(a - lat) - Math.abs(b - lat)).find(v => near.every(n => n[4] === o || n[2] < -.1 || n[2] > f + .6 || Math.abs(n[3] - v) > n[5]) && [0, .5, 1].every(k => { const u = Math.max(0, f) * k * d; return this.clear(qx + sn * u - cs * v, qz + cs * u + sn * v, p.pos.y); }));
      if (L !== undefined) { lat = L; if (Math.abs(p.lat - L) > .3 && f < 1.1) want = Math.min(want, .35); } else if (f < 1.3) want = 0; break; }
    p.sp += (want - p.sp) * Math.min(1, dt * 7); if (p.sp < .03 && !want) p.sp = 0;
    const s1 = Math.max(0, Math.min(W.len, p.s + p.sp * d * dt)), l1 = p.lat + Math.max(-.8 * dt, Math.min(.8 * dt, lat - p.lat)); let moved = 0;
    for (const [s, l] of [[s1, l1], [s1, p.lat], [p.s, l1]]) { const a = W.at(s, this.o), x = a.x - cs * l, z = a.z + sn * l, ex = x - p.pos.x, ez = z - p.pos.z; // never step into someone
      if (near.some(n => { const e = Math.hypot(n[0] - ex, n[1] - ez); return e < n[5] && e < n[6] - 1e-5; })) continue; moved = Math.abs(s - p.s) / dt; p.s = s; p.lat = l; p.pos.x = x; p.pos.z = z; break; }
    p.pos.y = this.phys.ground(p.pos.x, p.pos.z, p.pos.y + .1); p.held = p.wait > 0 || moved > .15 ? 0 : p.held + dt;
    if ((p.s <= 0 && d < 0) || (p.s >= W.len && d > 0) || p.held > 2.2 + p.seed % 1.5) { p.dir = -d; p.wait = .6; p.held = 0; }
    p.yaw += wrap(qa + (p.dir < 0 ? Math.PI : 0) - p.yaw) * Math.min(1, dt * 5); p.swing += ((moved > .15 ? 1 : 0) - p.swing) * Math.min(1, dt * 6); p.phase += dt * moved * TAU / WALK;
  }
  update(dt, cam, player, cars) {
    this.t = (this.t || 0) + dt; const t = this.t;
    for (const p of this.list) {
      const dx = p.pos.x - cam.x, dz = p.pos.z - cam.z, d2 = dx * dx + dz * dz; if (!p.att) p.visible = d2 < 170 * 170;
      if (p.walk && !p.talk && (!this.wake || d2 < this.wake * this.wake)) this.stroll(p, dt, player); heed(p, dt);
      if (!p.att) p.g.rotation.y = p.yaw; if (d2 < 85 * 85 || (p.n = (p.n || 0) + 1) % 5 === 0) { this.pose_(p, t); this.skirt_(p); p.relight(); }
    }
    const q = this.player; if (q.visible) { q.g.rotation.y = q.yaw; this.pose_(q, t); this.skirt_(q); q.relight(); }
  }
}

// two boxes on the ground: how far they overlap, 0 if they are apart (boxes face yaw, w across, l along)
export const touch = (a, b, pad = 0) => {
  const dx = b.x - a.x, dz = b.z - a.z, R = (a.l + b.l + a.w + b.w) / 2 + pad; if (dx > R || dx < -R || dz > R || dz < -R) return 0;
  const as = Math.sin(a.yaw), ac = Math.cos(a.yaw), bs = Math.sin(b.yaw), bc = Math.cos(b.yaw), c = Math.abs(as * bs + ac * bc), n = Math.abs(as * bc - ac * bs), al = a.l / 2, aw = a.w / 2 + pad, bl = b.l / 2, bw = b.w / 2;
  let m = al + bl * c + bw * n - Math.abs(dx * as + dz * ac); if (m <= 0) return 0; m = Math.min(m, aw + bl * n + bw * c - Math.abs(dx * ac - dz * as)); if (m <= 0) return 0;
  m = Math.min(m, bl + al * c + aw * n - Math.abs(dx * bs + dz * bc)); if (m <= 0) return 0; m = Math.min(m, bw + al * n + aw * c - Math.abs(dx * bc - dz * bs)); return m > 0 ? m : 0;
};

// vehicles that follow a path, stop for the player and for each other, and take turns wherever two paths swing into each other
const SIZE = { bus: [2.55, 10.8, 4.4], cab: [1.8, 4.6, 1.8], hatch: [1.65, 3.9, 1.45], saloon80: [1.72, 4.5, 1.42], saloon80b: [1.72, 4.5, 1.42], saloon00: [1.76, 4.5, 1.42], moped: [.75, 1.8, 1.7] };
// axles: how far in front of and behind the middle, wheel radius, middle of the wheel out from the centre line
const AXLE = { saloon80: [1.38, -1.25, .31, .73], saloon80b: [1.38, -1.25, .31, .73], saloon00: [1.45, -1.27, .32, .77], hatch: [1.19, -1.23, .31, .69], cab: [1.5, -1.32, .31, .77], bus: [2.9, -2.2, .48, 1.085], moped: [.66, -.58, .235, 0] };
export const axle = c => AXLE[c.name] || (c.l > 8 ? AXLE.bus : AXLE.saloon80);
// a whole vehicle: the body, and wheels that can turn. turn(roll, steer) moves them
export function vehicle(kit, name) {
  const g = new THREE.Group(), [f, b, R, x] = AXLE[name], W = []; g.add(kit.parts[name].clone());
  for (const [z, front] of [[f, true], [b, false]]) for (const s of x ? [1, -1] : [1]) { const hub = new THREE.Group(), spin = new THREE.Group(), w = kit.parts['wheel_' + name].clone(); w.position.set(0, 0, 0); if (s < 0) w.rotation.y = Math.PI; spin.add(w); hub.add(spin); hub.position.set(x * s, R, z); g.add(hub); W.push([hub, spin, front]); }
  g.turn = (roll, steer) => { for (const [hub, spin, front] of W) { spin.rotation.x = roll / R % TAU; if (front && x) hub.rotation.y = steer; } }; return g;
}
let shade = null; // the dark patch under a vehicle, so it sits on the road
export function shadeMat() { return shade ||= new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexShader: 'attribute vec2 half_; varying vec2 vP; varying vec2 vH; varying float vD; void main(){ vP = position.xz; vH = half_; vec4 p = vec4(position, 1.0);\n#ifdef USE_INSTANCING\np = instanceMatrix * p;\n#endif\nvec4 m = modelViewMatrix * p; vD = -m.z; gl_Position = projectionMatrix * m; }', fragmentShader: 'varying vec2 vP; varying vec2 vH; varying float vD; void main(){ vec2 d = abs(vP) - vH; float a = (1.0 - smoothstep(-.12, .34, d.x)) * (1.0 - smoothstep(-.12, .34, d.y)); gl_FragColor = vec4(0.0, 0.0, 0.0, .8 * a * (1.0 - smoothstep(60.0, 150.0, vD))); }' }); }
export function shadeGeo(w, l) { const g = new THREE.PlaneGeometry(w + .7, l + .7); g.rotateX(-Math.PI / 2); g.translate(0, .016, 0); g.setAttribute('half_', new THREE.Float32BufferAttribute([0, 1, 2, 3].flatMap(() => [w / 2 - .06, l / 2 - .08]), 2)); return g; }

// Where a vehicle really goes along a line: the front wheels are steered round it, a little wide on bends as a driver would, and the back wheels
// follow without ever slipping sideways. It depends on the line alone, so any place on it can be asked for in advance
const DS = .4;
export class Track {
  constructor(at, c, s0) { [this.f, this.b] = axle(c); this.L = this.f - this.b; this.at = at; this.s0 = s0; this.n = 0; this.X = []; this.Z = []; this.Y = []; this.K = []; this.big = c.l > 8; this.W = Math.max(2.5, this.L * .6); this.o = {}; }
  look() { return this.f + this.W + 2.1; } // how far past a place the line has to be known
  extend(end, sure) { // sure: as far as the line will not change any more
    const { at, o, L, W } = this; if (this.sure !== undefined && this.n > this.sure) this.n = Math.max(0, this.sure);
    for (let i = this.n; ; i++) { const s = this.s0 + i * DS; if (s > end + DS) break; const u = s + this.f; let x = 0, z = 0; for (const [d, k] of [[-2, 1], [-1, 2], [0, 2], [1, 2], [2, 1]]) { at(u + d, o); x += o.x * k; z += o.z * k; } x /= 8; z /= 8;
      at(u - W, o); const ax = o.x, az = o.z; at(u, o); const bx = o.x, bz = o.z; at(u + W, o); const y1 = Math.atan2(bx - ax, bz - az), y2 = Math.atan2(o.x - bx, o.z - bz), k = Math.hypot(bx - ax, bz - az) > .3 && Math.hypot(o.x - bx, o.z - bz) > .3 ? wrap(y2 - y1) / W : 0, m = (y1 + wrap(y2 - y1) / 2), w = Math.max(-.9, Math.min(.9, k * L * L / 4)); x -= w * Math.cos(m); z += w * Math.sin(m);
      let yaw; if (i) yaw = Math.atan2(x - this.X[i - 1], z - this.Z[i - 1]); else { at(u - L, o); yaw = Math.hypot(x - o.x, z - o.z) > .2 ? Math.atan2(x - o.x, z - o.z) : y2; }
      this.X[i] = x - Math.sin(yaw) * L; this.Z[i] = z - Math.cos(yaw) * L; this.Y[i] = yaw; this.K[i] = i ? wrap(yaw - this.Y[i - 1]) / DS : 0; this.n = i + 1; }
    this.sure = Math.max(0, Math.floor((sure - this.look() - this.s0) / DS)); this.end = end;
  }
  drop(k) { k = Math.min(k, this.n - 2); if (k < 1) return; for (const a of [this.X, this.Z, this.Y, this.K]) a.splice(0, k); this.n -= k; this.s0 += k * DS; this.sure = Math.max(0, this.sure - k); }
  pose(s, o) { const q = Math.max(0, Math.min(this.n - 1.001, (s - this.s0) / DS)), i = Math.floor(q), k = q - i, y = this.Y[i] + wrap(this.Y[i + 1] - this.Y[i]) * k; o.yaw = y; o.x = this.X[i] + (this.X[i + 1] - this.X[i]) * k - Math.sin(y) * this.b; o.z = this.Z[i] + (this.Z[i + 1] - this.Z[i]) * k - Math.cos(y) * this.b; o.k = this.K[i + 1]; return o; }
  // the fastest it may go here, so that no bend ahead is taken too hard
  max(s, v) { const g = this.big ? 1.5 : 2.3, far = v * v / 4 + 4; let m = 99; for (let i = Math.max(1, Math.floor((s - this.s0) / DS)), e = Math.min(this.n - 1, i + far / DS); i < e; i++) { const k = Math.abs(this.K[i] + this.K[i + 1]) / 2; if (k < .012) continue; const d = Math.max(0, this.s0 + i * DS - s); m = Math.min(m, Math.sqrt(g / k + 4 * d)); } return Math.max(1.6, m); }
}
// speed to be doing d metres before a place to stop: brakes gently, and early
export const stopAt = d => d <= 0 ? 0 : Math.min(d * .8, Math.sqrt(4.4 * d));
// wheels, leaning and dipping, from how it has just moved
export function dress(c, dt, ds) {
  c.roll = (c.roll || 0) + ds; const v = c.speed, k = v > .05 || ds ? c.k || 0 : 0, [f, b] = axle(c), st = Math.max(-.6, Math.min(.6, Math.atan((c.k || 0) * (f - b)))), e = Math.min(1, dt * 7), acc = dt ? Math.max(-4, Math.min(3, (v - (c.v0 ?? v)) / dt)) : 0; c.v0 = v;
  c.st = (c.st || 0) + (st - (c.st || 0)) * e; c.lean = (c.lean || 0) + ((c.name === 'moped' ? -Math.atan(v * v * k / 9.8) : v * v * k * (c.big || c.l > 8 ? .010 : .012)) - (c.lean || 0)) * Math.min(1, dt * 4); c.dip = (c.dip || 0) + (-acc * (c.name === 'moped' ? .004 : .0065) - (c.dip || 0)) * Math.min(1, dt * 5);
  c.body.rotation.set(c.dip, 0, c.lean); c.body.turn(c.roll, c.st);
}
export class Roads {
  constructor(scene, kit, lights) { this.scene = scene; this.kit = kit; this.light = litBy(lights); this.cars = []; this.o = {}; this.fr = new THREE.Frustum(); this.m = new THREE.Matrix4(); this.v = new THREE.Vector3(); this.extra = []; }
  add(name, at) { this.zones = null;
    const g = new THREE.Group(), body = vehicle(this.kit, name), [w, l, h] = SIZE[name], sh = new THREE.Mesh(shadeGeo(w, l), shadeMat()); sh.renderOrder = 2; g.userData.moves = true; g.add(body); this.scene.add(g);
    const c = { name, g, body, w, l, h, x: 0, z: 0, yaw: 0, speed: 0, max: at.speed || (name === 'bus' ? 7.5 : 8.5), home: at, id: this.cars.length, off: at.off || 0 }; this.cars.push(c); c.relight = this.light(g); g.add(sh); this.reset(c); return c;
  }
  reset(c) { this.leave(c); c.out = false; const h = c.home = c.home0 || (c.home0 = c.home); c.go = false; if (h.path) { c.s = h.s; c.speed = c.max * .8; c.off = h.off || 0; this.put(c, true); } else { c.x = h.x; c.z = h.z; c.yaw = h.yaw; c.g.position.set(c.x, -.08, c.z); c.g.rotation.y = c.yaw; } c.k = c.lean = c.dip = 0; c.v0 = c.speed; dress(c, 0, 0); }
  leave(c) { for (const z of this.zones || []) z.in.delete(c); }
  track(c, P) { const k = axle(c).join(); P.tk ||= new Map(); let t = P.tk.get(k); if (!t) { t = new Track((s, o) => { P.at(Math.max(0, Math.min(P.len, s)), o); const e = s < 0 ? s : s > P.len ? s - P.len : 0; if (e) { o.x += Math.sin(o.a) * e; o.z += Math.cos(o.a) * e; } return o; }, c, 0); t.extend(P.len, P.len + 99); P.tk.set(k, t); } return t; }
  pose(c, P, s, off, o) { this.track(c, P).pose(s, o); if (off) { o.x -= Math.cos(o.yaw) * off; o.z += Math.sin(o.yaw) * off; } o.w = c.w; o.l = c.l; return o; }
  put(c) { this.pose(c, c.home.path, c.s, c.off, c); if (c.off) c.yaw += Math.atan(c.off / 16); c.g.position.set(c.x, -.08, c.z); c.g.rotation.y = c.yaw; }
  // where the paths come too close for two vehicles at once: [path, from, to] for each side
  plan() {
    this.zones = []; const S = new Map(); for (const c of this.cars) for (let P = (c.home0 || c.home).path, i = 0; P && i < 4; P = i++ ? P.next : (c.home0 || c.home).next || P.next) { const v = S.get(P) || { w: 0, l: 0 }; v.w = Math.max(v.w, c.w); v.l = Math.max(v.l, c.l); S.set(P, v); }
    const L = [...S].map(([P, v]) => { const B = []; for (let s = 0; s <= P.len; s += 1) B.push({ s, ...this.pose(v, P, s, 0, {}) }); return { P, l: v.l, B }; });
    for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { let z = null; const put = () => { if (z) this.zones.push({ side: [[L[i].P, z[0] - 1, z[1] + 1], [L[j].P, z[2] - 1, z[3] + 1]], in: new Set() }); z = null; };
      for (const a of L[i].B) { let lo = 1e9, hi = -1; for (const b of L[j].B) if (Math.cos(a.yaw - b.yaw) < .97 && touch(a, b, .05)) { lo = Math.min(lo, b.s); hi = Math.max(hi, b.s); } if (hi < 0) { if (z && a.s - z[1] > 8) put(); continue; } if (z && (lo > z[3] + 25 || hi < z[2] - 25)) put(); if (z) { z[1] = a.s; z[2] = Math.min(z[2], lo); z[3] = Math.max(z[3], hi); } else z = [a.s, a.s, lo, hi]; } put(); }
  }
  ahead(c, player) {
    const P = c.home.path, L = []; for (const l of [this.cars, this.extra]) for (const o of l) if (o !== c && !o.out && Math.abs(o.x - c.x) + Math.abs(o.z - c.z) < 50) L.push(o); const me = player.y < 3 && Math.abs(player.x - c.x) + Math.abs(player.z - c.z) < 40 ? { x: player.x, z: player.z, yaw: 0, w: .7, l: .7 } : null; if (me) L.push(me); if (!L.length) return [99, null];
    const nose = c.s + c.l / 2, box = { w: c.w, l: .8 }, reach = Math.min(22, 7 + c.speed * c.speed / 6); for (let d = .4; d < reach; d += .8) { if (nose + d > P.len) break; const q = P.at(nose + d, this.o); box.yaw = q.a; box.x = q.x - Math.cos(q.a) * c.off; box.z = q.z + Math.sin(q.a) * c.off; for (const o of L) if (touch(box, o, o === me ? .45 : o.home && !o.home.path && !o.lane ? .03 : Math.cos(o.yaw - box.yaw) < -.7 ? .03 : .2)) return [d - .4, o]; } return [99, null];
  }
  update(dt, player) {
    const cam = this.camera; if (cam) { this.cx = cam.position.x; this.cz = cam.position.z; } if (!this.zones) this.plan();
    for (const c of this.cars) {
      if (c.out) { const P = c.home.path, N = c.home.next || P.next || P, q = this.pose({ w: c.w, l: c.l }, N, c.l, 0, {}); q.l += 9; if (this.cars.some(o => o !== c && !o.out && touch(q, o, .2)) || player.y < 3 && touch(q, { x: player.x, z: player.z, yaw: 0, w: .7, l: .7 }, .5)) continue; if (N !== P) c.home = { ...c.home, path: N, next: null, hold: 0 }; c.out = false; c.s = c.l; c.speed = 6; c.off = 0; this.put(c); }
      c.g.visible = Math.hypot(c.x - this.cx, c.z - this.cz) < 260; if (c.g.visible) c.relight(); if (!c.home.path) continue; const P = c.home.path, left = P.len - c.s; let want = c.max;
      const [gap, who] = this.ahead(c, player); if (who) want = Math.min(want, stopAt(gap - (who.name === 'bus' ? 2.6 : 1.6)));
      want = Math.min(want, this.track(c, P).max(c.s, c.speed));
      for (const z of this.zones) { const q = z.side.find(v => v[0] === P); if (!q) continue; const from = q[1] - c.l / 2, to = q[2] + c.l / 2; if (c.s > to || c.s < from - 20) { z.in.delete(c); continue; } if (z.in.has(c)) continue; let free = true; for (const o of z.in) if (o.home.path !== P) free = false; if (free && c.s > from - 3 - c.speed * c.speed / 5) z.in.add(c); else if (!free) want = Math.min(want, stopAt(from - c.s - .3)); }
      if (c.home.hold && !c.go) { if (player.y < 3 && Math.hypot(player.x - c.x, player.z - c.z) < c.home.hold) c.go = true; else want = 0; }
      c.speed += Math.max(-(gap < c.speed * c.speed / 7 + 1.5 ? 9 : 4.5) * dt, Math.min(2.2 * dt, want - c.speed)); if (c.speed < .02 && !want) c.speed = 0; const s0 = c.s, off0 = c.off, was = { x: c.x, z: c.z, yaw: c.yaw, w: c.w, l: c.l }; c.s = Math.min(P.len, c.s + c.speed * dt); c.off *= 1 - Math.min(1, (c.s - s0) / 16);
      if (left < .5) { this.leave(c); c.out = true; c.g.visible = false; c.x = c.z = 1e5; c.speed = 0; continue; } // both ends of every path are out of sight round a corner: gone, until there is room to start again
      this.put(c); for (const l of [this.cars, this.extra]) for (const o of l) if (o !== c && !o.out && Math.abs(o.x - c.x) + Math.abs(o.z - c.z) < 26) { const t = touch(c, o); if (t && t > touch(was, o)) { c.s = s0; c.off = off0; c.speed = 0; this.put(c); } } dress(c, dt, c.s - s0); // never into anybody
    }
  }
}

// a train that runs each way in turn along the viaduct (parallel to X), coach by coach so it can slide in and out at the ends
export class Viaduct {
  constructor(scene, kit, lights, { x0, x1, y, near, far, n = 5 }) {
    Object.assign(this, { x0, x1, y, near, far, n, dir: -1, s: 0, wait: 4, speed: 15 }); this.g = new THREE.Group(); this.g.userData.moves = true; scene.add(this.g); const light = litBy(lights); this.c = [];
    for (let i = 0; i < n; i++) { const m = kit.parts[i === 0 || i === n - 1 ? 'train_cab' : 'train_mid'].clone(); const h = new THREE.Group(); h.add(m); this.g.add(h); this.c.push(h); light(h); } this.place();
  }
  stage(dir, x) { this.dir = dir; this.wait = 0; this.s = dir < 0 ? this.x1 - x : x - this.x0; this.place(); }
  place() { for (let i = 0; i < this.n; i++) { const s = this.s - 10 - i * 20, x = this.dir < 0 ? this.x1 - s : this.x0 + s, h = this.c[i]; h.visible = s > 10 && s < this.x1 - this.x0 - 10; h.position.set(x, this.y, this.dir < 0 ? this.near : this.far); h.rotation.y = (this.dir < 0 ? -1 : 1) * Math.PI / 2 + (i === this.n - 1 ? Math.PI : 0); } this.front = this.dir < 0 ? this.x1 - this.s : this.x0 + this.s; }
  dist(x, z) { return this.wait > 0 ? 999 : Math.hypot(Math.max(0, Math.abs(x - this.front - (this.dir < 0 ? 50 : -50)) - 50), z - this.near); }
  update(dt) { if (this.wait > 0) { this.wait -= dt; return; } this.s += this.speed * dt; if (this.s > this.x1 - this.x0 + this.n * 20 + 10) { this.s = 0; this.dir *= -1; this.wait = 14 + Math.random() * 14; } this.place(); }
}

// camera-facing glows drawn in one go: list of [x, y, z, width, height, r, g, b, hang] (hang = 1 hangs down from the point)
export function glows(scene, tex, list) {
  const n = list.length, c = new Float32Array(n * 12), k = new Float32Array(n * 12), uv = new Float32Array(n * 8), col = new Float32Array(n * 12), ix = [];
  list.forEach(([x, y, z, w, h, r, g, b, hang], i) => { for (let j = 0; j < 4; j++) { const u = j === 1 || j === 2 ? 1 : 0, v = j > 1 ? 1 : 0, o = i * 12 + j * 3; c.set([x, y, z], o); k.set([(u - .5) * w, (hang ? v - 1 : v - .5) * h, 0], o); uv.set([u, v], i * 8 + j * 2); col.set([r, g, b], o); } const q = i * 4; ix.push(q, q + 1, q + 2, q, q + 2, q + 3); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(c, 3)); g.setAttribute('aK', new THREE.BufferAttribute(k, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('aC', new THREE.BufferAttribute(col, 3)); g.setIndex(ix);
  const m = new THREE.ShaderMaterial({ uniforms: { map: { value: tex }, uAmt: { value: 1 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'attribute vec3 aK; attribute vec3 aC; varying vec2 vUv; varying vec3 vC; void main(){ vUv = uv; vC = aC; vec4 p = viewMatrix * modelMatrix * vec4(position, 1.0); p.xyz += aK + normalize(-p.xyz) * 0.25; gl_Position = projectionMatrix * p; }', fragmentShader: 'uniform sampler2D map; uniform float uAmt; varying vec2 vUv; varying vec3 vC; void main(){ gl_FragColor = vec4(texture2D(map, vUv).rgb * vC * uAmt, 1.0); }' });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 3; scene.add(o); return o;
}
