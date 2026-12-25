// The streets: shots I, J, K and M of the reference footage joined into one place, built from Blender assets (tools/blender/shot_s.py).
import * as THREE from 'three';
import { worldBegin, worldFinish } from './world.js';
import { loadKit, TINT } from './assets.js';
import { glow } from './yard.js';
import { Shops } from './shops.js';
import HSHOPS from './data/street-shops.js';
import { Crowd, Roads, Viaduct, path, bend, glows } from './life.js';
import map from './data/streets-map.js';

const D = Math.PI / 180, P = Math.PI;
// cameras solved from the video frames: Blender [x, y, z, yaw from +X, pitch], mood, and where WASD puts you down [x, z, start height, yaw, pitch]
const CAMS = { K: [0, 0, 3.7, 59.38, -10.48, 'violet', [1.2, -.5]], M: [7.03, 213, 1.75, -77.40, -.43, 'night', [7.2, -214.2]], J: [105, 7.5, 26, 135.49, -18.68, 'purple', [92.4, -18.6, .3, 26 * D, 0]], I: [165, -5, 13.3, 109.73, -10.38, 'magenta', [166.5, 6, 9.4]] };
export const REFS = Object.fromEntries(Object.entries(CAMS).map(([k, [x, y, z, a, p, mood, walk]]) => [k, { pos: [x, z, -y], yaw: a * D - P / 2, pitch: p * D, fov: 2 * Math.atan(640 / 1065) / D, mood, walk }]));
const PALE = [1, .80, .48], SOD = [1, .52, .12];

export async function buildStreets(scene, textures) {
  TINT.cut_tree = 1.7; worldBegin(textures); const W = worldFinish(scene), phys = W.phys; const url = n => new URL(`../assets/${n}/${n}.glb`, import.meta.url).href;
  const [k, people, cars, rk] = await Promise.all([loadKit(url('streets'), true), loadKit(url('people')), loadKit(url('vehicles')), loadKit(new URL('../assets/london/rooms.glb', import.meta.url).href, true)]); scene.add(k.scene);
  for (const [x, y, w, d, r, z0, z1] of map.col) phys.add(x, -y, w, d, r, z0, z1, 'street');
  // pavements stand 13 cm above the road
  const pave = map.pave.map(q => { const xs = [q[0], q[2], q[4], q[6]], ys = [q[1], q[3], q[5], q[7]]; return { q: [[q[0], q[1]], [q[2], q[3]], [q[4], q[5]], [q[6], q[7]]], x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) }; });
  const inside = (q, x, y) => { let s = 0; for (let i = 0; i < 4; i++) { const a = q[i], b = q[(i + 1) % 4], c = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]); if (c > 1e-6) { if (s < 0) return false; s = 1; } else if (c < -1e-6) { if (s > 0) return false; s = -1; } } return true; };
  phys.base = (x, z) => { const y = -z; for (const p of pave) if (x >= p.x0 && x <= p.x1 && y >= p.y0 && y <= p.y1 && inside(p.q, x, y)) return .05; return -.08; };
  // lights for whatever moves: the same lamps that were baked into the streets
  const lamps = map.lamps.filter(l => l[3] !== 'red'), L = lamps.map(([x, y, h, c]) => [x, h, -y, c === 'pale' ? 330 : 800, ...(c === 'pale' ? PALE : SOD), 1]);
  for (const [y, e] of [[33, 60], [20.8, 60], [13.2, 70], [5, 30], [40, 60], [196, 90], [188, 60], [180, 40], [173, 40]]) L.push([8.9, 2.2, -y, e * .8, 1, .78, .45, 0]);
  L.push([9.1, 2.75, -207.6, 95, 1, .08, .05, 1], [9.4, 1.5, -206.9, 10, 1, .06, .04, 0]);
  const dot = glow(64, 64, (u, v) => Math.pow(Math.max(0, 1 - Math.hypot(u - .5, v - .5) * 2), 2.4));
  const halo = glows(scene, dot, lamps.map(([x, y, h, c]) => c === 'pale' ? [x, h, -y, 1.1, 1.1, .32, .25, .13] : [x, h, -y, 2.5, 2.5, .72, .31, .035]));
  const red = glows(scene, dot, map.lamps.filter(l => l[3] === 'red').map(([x, y, h]) => [x, h, -y, 9, 9, 1, .10, .10]));

  const crowd = new Crowd(scene, people, L, phys), roads = new Roads(scene, cars, L), rail = new Viaduct(scene, cars, L, { x0: -94, x1: 297, y: 9.98, near: -83.0, far: -87.0 });
  const B = pts => path(pts.map(([x, y]) => [x, -y])), G = (x, y) => [x, -y]; // Blender X/Y in, game x/z out
  // --- pavements people stroll along
  const eK = B([[8.0, -6.8], [8.1, 65]]), wK = B([[-2.6, -6.8], [-2.6, 218.6]]), eM = B([[8.95, 94], [8.95, 190]]), arch = B([[12, 79.4], [186, 79.4]]), jl = B([[96.4, 7], [87.4, 26.4], [82.45, 31.0], [71.6, 57.6], [66.2, 69.6], [58, 69.6]].filter((p, i) => i !== 2)), jr = B([[89.6, 34.6], [79.6, 55.0], [76.6, 69.2]]);
  const iN = B([pF(157, 18.88, -15.77, -5.6, -1.3), pF(157, 18.88, -15.77, 30, -1.3)]), iF = B([pF(140.3, 24.7, 62.15, 4, -1.0), pF(140.3, 24.7, 62.15, 45, -1.0)]), iS = B([pF(157, 18.88, -15.77, -44, -10.8), pF(157, 18.88, -15.77, 26, -10.8)]);
  const walk = (n, w, s, dir, ph, speed) => crowd.add(n, { walk: w, s, dir, ph, speed }), stand = (n, x, y, a, pose, z) => crowd.add(n, { x, z: -y, yaw: a, pose, y: z });
  const at = (w, y) => w.near(...G(8.05, y));
  walk('leather', eK, at(eK, 9.4), -1, .9); walk('puffer', eK, at(eK, 14.9), 1, 2.2); walk('hoodie', eK, at(eK, 17.2), 1, .5); walk('denim', eK, at(eK, 26), -1, 1.4); walk('check', eK, at(eK, 27.4), -1, 3); walk('parka', eK, at(eK, 31.4), -1, 4); walk('velour', eK, at(eK, 52), -1); walk('mac', eK, at(eK, 61), 1);
  walk('tracky', wK, 30, 1); walk('wrap', wK, 58, -1); walk('polo', wK, 96, 1); walk('bomber', wK, 131, -1); walk('puffer', wK, 160, 1); walk('mac', wK, 196, -1); walk('hoodie', eM, 22, 1); walk('denim', eM, 48, -1); walk('skirt', eM, 74, 1); walk('leather', eM, 60, 1);
  walk('parka', arch, 30, 1); walk('hoodie', arch, 78, -1); walk('check', arch, 130, 1);
  walk('bomber', jl, jl.near(...G(85.4, 28.9)), 1, 1); walk('tracky', jl, jl.near(...G(83.6, 34.5)), -1, 2); walk('parka', jl, jl.near(...G(80.0, 41.4)), 1, 3); walk('polo', jl, jl.near(...G(77.1, 47.8)), 1, 4); walk('velour', jr, 9, 1);
  walk('mac', iN, 20, 1); walk('puffer', iS, 30, -1); walk('leather', iF, 12, 1); walk('wrap', iF, 34, -1);
  // --- the queue outside the club. s = metres down the street from the camera, t = metres towards the road
  const q = (n, x, y, a, pose) => stand(n, x, y, a, pose); // yaw 0 faces on down the street, pi back towards the camera, -pi/2 the road
  q('doorman', 9.6, 207.85, -P / 2 - .55, 'folded'); q('halter', 8.95, 208.0, .25, 'stand'); q('jacket', 8.72, 207.3, -2.0, 'pocket'); q('washed', 9.2, 206.6, -2.5, 'stand'); q('trackie', 8.55, 206.2, 2.2, 'pocket'); q('denim', 8.75, 205.2, -2.6, 'talk'); q('boots', 8.2, 204.8, 2.5, 'hip'); q('bomber', 9.1, 203.9, -2.9, 'phone'); q('velour', 8.95, 202.7, .5, 'talk');
  q('hoodie', 8.45, 201.6, 2.9, 'pocket'); q('puffer', 8.9, 200.9, -1.2, 'stand'); q('check', 8.2, 200.2, 2.7, 'talk'); q('parka', 8.75, 199.6, -2.8, 'phone'); q('polo', 8.0, 198.9, 3.0, 'pocket'); q('denim', 8.5, 198.0, .4, 'stand'); q('leather', 8.1, 196.9, 2.8, 'talk');
  // --- up on the flat roof, with the view
  stand('rider_a', 163.45, -2.0, P - .2, 'sit', 9.3); stand('rider_b', 164.25, -1.75, P + .5, 'sit', 9.3);
  // --- traffic keeps left
  const R = (pts, r = 7) => path(bend(pts.map(([x, y]) => [x, -y]), r)), east = [[4.45, -22], [50, -22]], stN = [[-46, -22], [.75, -22]];
  const south = R([[50, 234], [4.3, 234], [4.3, 98], [4.45, 80], ...east]), north = R([...stN, [.75, 84], [1.0, 100], [1.0, 234], [-46, 234]]), back = R([[98.3, 6.0], [88.9, 27.6], [87.0, 33.0], [71.2, 69.0], [67.6, 74.3], [14, 74.3], [4.45, 74.3], ...east]);
  const drive = (n, p, s, o = {}) => roads.add(n, { path: p, s, ...o }), sY = y => south.near(4.4, -y), sN = y => north.near(.9, -y);
  drive('saloon80', south, sY(18.4)); const mop = drive('moped', south, sY(5.4), { off: 1.5, speed: 7 }); drive('bus', south, sY(150)); drive('cab', south, sY(100)); drive('hatch', north, sN(29)); drive('bus', north, sN(84)); const jcar = drive('saloon80b', back, back.near(...G(88.4, 28.6)), { speed: 5.5, hold: 22, next: north }); drive('cab', north, sN(159)); drive('saloon00', south, sY(200));
  const park = (n, x, y, a) => roads.add(n, { x, z: -y, yaw: a }); park('saloon00', 6.62, 205.45, P); park('hatch', 6.75, 178, P + .02); park('saloon80', 6.7, 150, 0); park('hatch', 20, 71.95, P / 2); park('cab', 120, 77.0, -P / 2); park('saloon80', 134, 77.0, -P / 2); { const [x, y] = pF(157, 18.88, -15.77, 14, -8.3); park('hatch', x, y, P / 2 + 15.77 * D); const [u, v] = pF(157, 18.88, -15.77, -30, -8.3); park('saloon80', u, v, -P / 2 + 15.77 * D); }
  for (const [n, pose, y, z] of [['rider_a', 'ride', -.17, -.04], ['rider_b', 'pillion', -.15, -.44]]) { const p = crowd.add(n, { x: 0, z: 0, yaw: 0, pose, y: 0 }); p.att = true; mop.body.add(p.g); p.g.position.set(0, y, z); p.g.rotation.y = 0; }

  const c = document.createElement('canvas'); c.width = 230; c.height = 285; const g = c.getContext('2d'); g.fillStyle = '#26301c'; g.fillRect(0, 0, 230, 270); c.OX = 25; c.OZ = 240;
  const poly = (pts, col) => { g.fillStyle = col; g.beginPath(); pts.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x + c.OX, -y + c.OZ)); g.fill(); }, r = (x0, y0, x1, y1, col) => poly([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], col);
  r(-1, -30, 8, 243, '#34333a'); r(-24, -30, 56, -16, '#34333a'); r(-24, 230, 56, 243, '#34333a'); r(8, 66, 190, 81, '#34333a'); r(50, 0, 188, 66, '#34333a'); for (const p of pave) poly(p.q, '#55535a');
  for (const [x, y, w, d, a] of map.col) if (w * d > 12) { const cs = Math.cos(a), sn = Math.sin(a); poly([[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]].map(([u, v]) => [x + u * cs - v * sn, y + u * sn + v * cs]), w > 100 || d < 9 && w > 80 ? '#5e4a40' : '#7a6a58'); }
  const shops = new Shops(scene, rk, HSHOPS.map(([, x, y, rot, w, kind]) => [x, -y, rot * D, w, 0, kind]), phys, L, crowd, crowd.list);
  return shops.world = { ...W, lampList: L, shops, tick: (dt, cam, me) => shops.tick(dt, me, cam), chunks: null, kit: k, zones: [{ x0: 144, x1: 200, z0: -.5, z1: 20, name: 'The Flat Roof' }, { x0: -20, x1: 11, z0: -300, z1: -90, name: 'Dray Street, North End' }, { x0: -20, x1: 11, z0: -90, z1: 40, name: 'Dray Street' }, { x0: 11, x1: 300, z0: -90, z1: -66, name: 'Arch Row' }, { x0: 60, x1: 112, z0: -66, z1: 10, name: 'Tanyard Road' }, { x0: 11, x1: 300, z0: -90, z1: 40, name: 'Saddler Street' }],
    blocks: [], mapCanvas: c, labels: [], spawn: { x: 8, z: 4, yaw: .12 }, raw: true, refs: REFS, mood: 'violet', life: { peds: crowd, traffic: roads, train: rail },
    onMood(n, p) { const v = p.lamps > .5 ? 1 : 0; halo.material.uniforms.uAmt.value = v; red.material.uniforms.uAmt.value = v; },
    // put the people and traffic where the video has them; after that they carry on as normal
    stage(s) { for (const p of crowd.list) if (!p.att) crowd.reset(p); for (const v of roads.cars) roads.reset(v); if (s === 'J') { rail.stage(1, 26); jcar.go = true; } if (s === 'I') rail.stage(-1, 118); if (s === 'K' || s === 'M') rail.stage(-1, 60); } };
}
function pF(x, y, rot, u, v) { const c = Math.cos(rot * D), s = Math.sin(rot * D); return [x + u * c - v * s, y + u * s + v * c]; }
