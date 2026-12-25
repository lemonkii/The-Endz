// The other nine video shots, standing in the real London map (positions: tools/blender/shots_fit.py, pieces: assets/london/shots.glb).
// K, M  Tower Bridge Road.  J, I, O  under the viaduct by Crucifix Lane.  P  off College Hill.  N, Q  Chambers Wharf.  L  the docks, reached by the foot tunnel.
import * as THREE from 'three';
import { Crowd, Roads, path, bend, glows } from './life.js';
import { water, wet } from './river.js';
import { REFS as SREFS } from './streets.js';
import { REFS as RREFS } from './river.js';
import map from './data/shots-map.js';
import rmap from './data/river-map.js';

export const DOCK = 12000; map.PL.L = [map.PL.L[0], map.PL.L[1], DOCK, map.PL.L[3], map.PL.L[4]]; // the docks of the video stand apart from the real city, well to the east
const D = Math.PI / 180, P = Math.PI, A = rmap.pos, NF = A.N[2];
const T = Object.fromEntries(Object.entries(map.PL).map(([n, [x0, y0, X, Z, p]]) => { const c = Math.cos(p * D), s = Math.sin(p * D); return [n, { p: p * D, to: (x, y) => [X + (x - x0) * c + (y - y0) * s, Z + (x - x0) * s - (y - y0) * c], from: (X_, Z_) => { const a = X_ - X, b = Z_ - Z; return [x0 + a * c + b * s, y0 + a * s - b * c]; } }]; }));
export const TINTS = { bus_bits: 1.4, cut_tree: 1.8, cut_tree_s: 1.7, cut_tree_d: 2.2, road_hs_d: .62, cut_autumn: 1.7 };
const pF = (x, y, rot, u, v) => { const c = Math.cos(rot * D), s = Math.sin(rot * D); return [x + u * c - v * s, y + u * s + v * c]; };
const inPoly = (q, x, y) => { let r = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) if ((q[i][1] > y) !== (q[j][1] > y) && x < (q[j][0] - q[i][0]) * (y - q[i][1]) / (q[j][1] - q[i][1]) + q[i][0]) r = !r; return r; };

export function shots(scene, kit, people, cars, lights, phys, crowd, flow, rail, dot, reds, boats) {
  // ---- floors that are not at street level
  const base = (x, z) => { if (x > DOCK - 400) { const [a] = T.L.from(x, z); return a > 22.7 && a < 31.5 ? -.08 : .05; } if (x > 900 && z > 520 && z < 600) { const [a, b] = T.N.from(x, z); if (inPoly(map.N, a, b)) return NF; } return null; };
  // ---- camera spots
  const refs = {}, at = { K: 'K', M: 'M', J: 'JI', I: 'JI', P: 'P', O: 'O', N: 'N', Q: 'Q', L: 'L' };
  for (const [k, n] of Object.entries(at)) { const r = SREFS[k] || RREFS[k], t = T[n], w = r.walk, [x, z] = t.to(r.pos[0], -r.pos[2]), [u, v] = t.to(w[0], -w[1]); refs[k] = { ...r, pos: [x, r.pos[1], z], yaw: r.yaw - t.p, walk: [u, v, w[2], (w[3] ?? r.yaw) - t.p, w[4] ?? r.pitch] }; }

  // ---- people who belong to each shot
  const more = new Crowd(scene, people, lights, phys); more.wake = 190;
  const roads = new Roads(scene, cars, lights);
  flow.extra = roads.cars; roads.extra = flow.cars;
  const folk = n => { const t = T[n]; return { B: pts => path(pts.map(([x, y]) => t.to(x, y))), walk: (who, w, s, dir, speed) => more.add(who, { walk: w, s, dir, speed }), stand: (who, x, y, a, pose, z) => { const [X, Z] = t.to(x, y); return more.add(who, { x: X, z: Z, yaw: a - t.p, pose, y: z }); }, near: (w, x, y) => w.near(...t.to(x, y)), park: (who, x, y, a) => { const [X, Z] = t.to(x, y); return roads.add(who, { x: X, z: Z, yaw: a - t.p }); } }; };
  { const { B, walk, near, park } = folk('K'), eK = B([[8.0, -6.8], [8.1, 65]]), wK = B([[-2.6, -6.8], [-2.6, 74]]), at = y => near(eK, 8.05, y);
    walk('leather', eK, at(9.4), -1); walk('puffer', eK, at(14.9), 1); walk('hoodie', eK, at(17.2), 1); walk('denim', eK, at(26), -1); walk('check', eK, at(27.4), -1); walk('parka', eK, at(31.4), -1); walk('velour', eK, at(52), -1); walk('tracky', wK, 30, 1); walk('wrap', wK, 58, -1); }
  { const { B, walk, stand, park } = folk('M'), eM = B([[8.95, 94], [8.95, 190]]), wM = B([[-2.6, 94], [-2.6, 158]]);
    walk('hoodie', eM, 22, 1); walk('denim', eM, 48, -1); walk('skirt', eM, 74, 1); walk('polo', wM, 12, 1); walk('bomber', wM, 44, -1);
    for (const [n, x, y, a, pose] of [['doorman', 9.6, 207.85, -P / 2 - .55, 'folded'], ['halter', 8.95, 208.0, .25, 'stand'], ['jacket', 8.6, 207.72, -2.0, 'pocket'], ['washed', 9.22, 205.95, -2.5, 'stand'], ['trackie', 8.5, 205.95, 2.2, 'pocket'], ['denim', 8.75, 205.2, -2.6, 'talk'], ['boots', 8.2, 204.8, 2.5, 'hip'], ['bomber', 9.1, 203.9, -2.9, 'phone'], ['velour', 8.95, 202.7, .5, 'talk'], ['hoodie', 8.45, 201.6, 2.9, 'pocket'], ['puffer', 8.9, 200.9, -1.2, 'stand'], ['check', 8.2, 200.2, 2.7, 'talk'], ['parka', 8.75, 199.6, -2.8, 'phone'], ['polo', 8.0, 198.9, 3.0, 'pocket'], ['denim', 8.5, 198.0, .4, 'stand'], ['leather', 8.1, 196.9, 2.8, 'talk']]) { const p = stand(n, x, y, a, pose); if (n === 'doorman') p.role = 'bouncer'; } // the way to the club door is kept clear
    park('saloon00', 6.62, 205.45, P); park('hatch', 6.75, 178, P + .02); park('saloon80', 6.7, 150, 0); }
  let jcar; { const { B, walk, stand, near, park } = folk('JI'), arch = B([[78, 79.4], [146, 79.4]]), jl = B([[96.4, 7], [87.4, 26.4], [71.6, 57.6], [66.2, 69.6], [58, 69.6]]), jr = B([[89.1, 34.4], [79.1, 54.8], [76.4, 69.2]]);
    const iN = B([pF(157, 18.88, -15.77, -3.2, -1.3), pF(157, 18.88, -15.77, 30, -1.3)]), iF = B([pF(140.3, 24.7, 62.15, 4, -1.0), pF(140.3, 24.7, 62.15, 45, -1.0)]), iS = B([pF(157, 18.88, -15.77, -44, -10.4), pF(157, 18.88, -15.77, 26, -10.4)]);
    walk('parka', arch, 12, 1); walk('hoodie', arch, 40, -1); walk('check', arch, 62, 1); walk('bomber', jl, near(jl, 85.4, 28.9), 1); walk('tracky', jl, near(jl, 83.6, 34.5), -1); walk('parka', jl, near(jl, 80.0, 41.4), 1); walk('polo', jl, near(jl, 77.1, 47.8), 1); walk('velour', jr, 9, 1); walk('mac', iN, 20, 1); walk('puffer', iS, 30, -1); walk('leather', iF, 12, 1); walk('wrap', iF, 34, -1);
    stand('rider_a', 163.45, -2.0, P - .2, 'sit', 9.3); stand('rider_b', 164.25, -1.75, P + .5, 'sit', 9.3);
    park('cab', 120, 77.0, -P / 2); park('saloon80', 134, 77.0, -P / 2); { const [x, y] = pF(157, 18.88, -15.77, 14, -8.3); park('hatch', x, y, P / 2 + 15.77 * D); const [u, v] = pF(157, 18.88, -15.77, -30, -8.3); park('saloon80', u, v, -P / 2 + 15.77 * D); }
    const back = path(bend([[98.3, 6.0], [88.9, 27.6], [87.0, 33.0], [73.4, 64.0], [74.6, 76.4], [101, 76.8]].map(([x, y]) => T.JI.to(x, y)), 6)); jcar = roads.add('saloon80b', { path: back, s: near(back, 88.4, 28.6), speed: 5.5, hold: 22 }); } // comes down the hill when you do, then parks under the arches
  const face = a => a * D + P / 2;
  { const { stand } = folk('N'), nh = A.ang.NY * D, V = A.ang.NY, nd = (s, t) => [A.N[0] + s * Math.cos(nh) + t * Math.sin(nh), A.N[1] + s * Math.sin(nh) - t * Math.cos(nh)], [cx0, , , cy1] = A.canopy;
    for (const [n, s, t, a, p] of [['navy', 3.5, -.33, 4, 'pocket'], ['silver', 3.3, .22, 8, 'stand'], ['polo', 6.85, -2.85, 40, 'pocket'], ['boots', 7.0, -2.28, 60, 'hip'], ['leather', 10.6, -2.72, -150, 'talk'], ['denim', 10.9, -2.15, 170, 'stand'], ['velour', 9.9, -1.45, 80, 'talk'], ['check', 12.4, -1.75, -120, 'phone']]) stand(n, ...nd(s, t), face(V + a), p, NF);
    stand('mac', cx0 + 4, cy1 - 2.4, face(90), 'stand', NF); stand('hoodie', cx0 + 6.2, cy1 - 2.5, face(110), 'talk', NF); stand('doorman', cx0 + 8, cy1 - .72, face(-90), 'folded', NF); stand('puffer', -271, 168.3, face(-90), 'phone', NF); }
  { const { B, walk, stand } = folk('Q'), qh = A.ang.QH * D, qw = (s, t) => [A.Q[0] + s * Math.cos(qh) + t * Math.sin(qh), A.Q[1] + s * Math.sin(qh) - t * Math.cos(qh)], w = B([qw(-30, -3.2), qw(20, -3.2)]);
    stand('river', ...A.man, face(A.ang.YQ + 36), 'pocket'); walk('mac', w, 45, -1); walk('check', w, 14, 1); }
  { const { B, walk, park } = folk('L'), dE = B([[33.5, -22], [33.5, 242]]), dW = B([[18, -22], [18, 242]]), fq = B([[44, 175], [200, 175]]), pn = B([[78.9, 44], [78.9, 88], [176, 88]]);
    for (const [n, w, s, d] of [['mac', dE, 40, 1], ['leather', dE, 88, -1], ['velour', dE, 120, 1], ['bomber', dE, 170, -1], ['check', dE, 215, 1], ['parka', dW, 50, 1], ['polo', dW, 82, -1], ['wrap', dW, 128, 1], ['denim', dW, 190, -1], ['skirt', fq, 40, 1], ['mac', fq, 90, -1], ['puffer', pn, 30, 1], ['hoodie', pn, 100, -1]]) walk(n, w, s, d);
    const RD = pts => path(bend(pts.map(([x, y]) => T.L.to(x, y)), 7)), north = RD([[-4, -54.5], [25.80, -54.5], [25.80, 254.5], [-4, 254.5]]), south = RD([[-4, 259.5], [28.44, 259.5], [28.44, -59.5], [-4, -59.5]]); north.next = south; south.next = north;
    const go = (n, p, x, y) => roads.add(n, { path: p, s: p.near(...T.L.to(x, y)) }); go('saloon80b', south, 28.44, 77.2); go('saloon00', north, 25.80, 35.6); go('cab', south, 28.44, 160); go('bus', north, 25.80, 130); go('hatch', north, 25.80, 215); go('bus', south, 28.44, 232); go('saloon80', south, 28.44, 8); go('moped', north, 25.80, -20);
    park('saloon80', 23.58, 47, P); park('hatch', 23.58, 112, P); park('saloon80b', 30.64, 122, 0); park('saloon00', 30.64, 190, 0); }
  const riders = []; for (const c of [...flow.cars, ...roads.cars]) if (c.name === 'moped') for (const [n, pose, y, z] of [['rider_a', 'ride', -.17, -.04], ['rider_b', 'pillion', -.15, -.44]]) { const p = more.add(n, { x: 0, z: 0, yaw: 0, pose, y: 0 }); p.att = true; c.body.add(p.g); p.g.position.set(0, y, z); p.g.rotation.y = 0; riders.push(p); }
  const all = [...crowd.list, ...more.list.filter(p => !p.att)]; crowd.all = more.all = all;
  const peds = { list: all, player: crowd.player, get camera() { return crowd.camera; }, update(dt, cam, me, cs) { crowd.update(dt, cam, me, cs); more.update(dt, cam, me, cs); } };
  const traffic = { cars: [...flow.cars, ...roads.cars], flow, get camera() { return flow.camera; }, set camera(c) { flow.camera = roads.camera = c; }, update(dt, me) { flow.update(dt, me); jcar.max = Math.min(5.5, Math.max(0, (jcar.home.path.len - 1.2 - jcar.s) * .7)); roads.update(dt, me); } };

  // ---- water in the dock, the boat, the wet cobbles
  const [bx, bz] = T.L.to(151, 55), dock = water(scene, new THREE.PlaneGeometry(224, 236), [bx, -1.6, bz]); dock.near = cam => cam.position.x > DOCK - 400;
  const cob = new THREE.Group(); { const [x, z] = T.P.to(0, 0); cob.position.set(x, 0, z); cob.rotation.y = -T.P.p; scene.add(cob); } cob.updateMatrixWorld(true); const shine = wet(cob, new URL('../assets/river/height_cobbles.png', import.meta.url).href, cob);

  // the towers are 600 m off, so their size is set for each place they are seen from: the roof bar, the river, the docks themselves
  const far = kit.parts.L_far, tops = reds.map(([x, y, z]) => [x, y, z]), red = glows(scene, dot, reds.map(([x, y, z]) => [x, y, z, 7, 7, 1, .11, .11])), [fx, fz] = T.L.to(230, 250); let fs = 1;
  const size = s => { if (s === fs) return; fs = s; far.scale.setScalar(s); far.position.set(fx * (1 - s), 0, fz * (1 - s)); far.updateMatrixWorld(true); const p = red.geometry.attributes.position; tops.forEach(([x, y, z], i) => { if (y > 30) for (let j = 0; j < 4; j++) p.setXYZ(i * 4 + j, fx + (x - fx) * s, y * s, fz + (z - fz) * s); }); p.needsUpdate = true; };

  // ---- doors: the foot tunnel to the docks and the lift up to the bar
  const fade = document.createElement('div'); fade.style.cssText = 'position:fixed;inset:0;background:#000;opacity:0;pointer-events:none;transition:opacity .28s;z-index:4'; document.body.appendChild(fade);
  const door = (n, x, y, h, m, u, v, k, a) => { const [X, Z] = T[n].to(x, y), [U, V] = T[m].to(u, v); return { x: X, z: Z, y: h, to: [U, V, k, a * D - P / 2 - T[m].p] }; }, out = ([x, y, a], d) => [x + d * Math.cos(a * D), y + d * Math.sin(a * D)], [t0, t1] = A.tun, [b0, b1] = A.bar;
  const doors = [door('T', t0[0], t0[1], 0, 'L', ...out(t1, 1.5), .1, t1[2]), door('L', t1[0], t1[1], 0, 'T', ...out(t0, 1.5), .1, t0[2]), door('N', b0[0], b0[1] - .5, 0, 'N', b1[0], b1[1] - 1.2, NF + .05, -90), door('N', b1[0], b1[1] + .4, NF, 'N', b0[0], b0[1] + 1.6, .1, 90)]; let going = null;
  const tick = (dt, cam, me) => { if (cam.x > DOCK - 400) dock.material.uniforms.uTime.value += dt; if (!me) return;
    if (going) { going.t -= dt; if (going.t <= 0 && !going.done) { const [x, z, y, a] = going.to; me.x = x; me.z = z; me.y = y; me.vx = me.vz = me.vy = 0; me.yaw = a; going.done = true; fade.style.opacity = 0; } if (going.t < -.5) going = null; return; }
    for (const d of doors) if (Math.hypot(me.x - d.x, me.z - d.z) < .95 && Math.abs(me.y - d.y) < 1.5) { going = { to: d.to, t: .32 }; fade.style.opacity = 1; break; } };

  // ---- put people and traffic where the video has them; after that they carry on as normal
  const on = (n, list) => list.map(([who, x, y, x2, y2, off]) => { const [a, b] = T[n].to(x, y), [c, d] = T[n].to(x2, y2); return [who, a, b, Math.atan2(c - a, d - b), off]; });
  const DRIVE = { K: on('K', [['saloon80', 4.4, 18.4, 4.4, 0], ['moped', 4.4, 5.4, 4.4, 0, 1.5], ['bus', 4.4, 150, 4.4, 0], ['cab', 4.4, 100, 4.4, 0], ['hatch', .8, 29, .8, 60], ['bus', .8, 84, .8, 99]]), M: on('M', [['bus', 4.4, 150, 4.4, 0], ['cab', 4.4, 100, 4.4, 0], ['cab', .8, 159, .8, 200], ['hatch', .8, 40, .8, 90]]) };
  const TRAIN = { J: ['JI', 40, 100], I: ['JI', 118, 40], K: ['JI', 60, 0], M: ['JI', 60, 0] };
  const stage = s => { if (!refs[s]) return; for (const p of more.list) if (!p.att) more.reset(p); for (const v of roads.cars) roads.reset(v); flow.stage(DRIVE[s] || [], refs[s].pos[0], refs[s].pos[2]); if (s === 'J') jcar.go = true; if (TRAIN[s]) { const [n, a, b] = TRAIN[s]; rail.stage(...T[n].to(a, 85), ...T[n].to(b, 85)); } if (s === 'Q') boats.reset(); };
  const zone = (x, z, y) => { if (x > DOCK - 400) return x > DOCK + 45 ? 'Harbour Steps' : 'Canary Wharf Docks'; if (x > 900 && z > 500 && z < 620) { const [a, b] = T.N.from(x, z); if (inPoly(map.N, a, b)) return 'The Skylight'; if (z > 520) return 'Chambers Wharf'; } const [a, b] = T.JI.from(x, z); if (a > 49.4 && a < 188 && b > -20 && b < 80) return 'Arch Row'; const [c, d] = T.P.from(x, z); return c > -565 && c < -527 && d > 239 && d < 259 ? 'Lantern Court' : null; };
  return { T, refs, base, stage, tick, zone, peds, traffic, more, roads, dock, shine, red, doors, objs: [...more.list.filter(p => !p.att).map(p => p.g), ...roads.cars.map(c => c.g)], land: map.PL.L };
}
