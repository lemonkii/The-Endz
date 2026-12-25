// The estate: shots A-G of the reference footage as one walkable place, built from Blender assets (tools/blender/shot_e.py).
import * as THREE from 'three';
import { worldBegin, worldFinish } from './world.js';
import { loadKit, AMBIENT, TINT } from './assets.js';
import { wallBeam, makeFan, glow } from './yard.js';
import { shopBoxes, shopDoors, shopStaff, inShop } from './shops.js';
import { Crowd, Roads, path } from './life.js';
import SHOPS from './data/estate-shops.js';

// cameras solved from the video frames: Blender [x, y, z, yaw from +X, pitch, ln(focal px / 1108.5)]
const CAMS = { A: [-12.03, 21.268, 2.511, -1.248, .030, -.407], B: [-.051, -26.0, 1.665, 1.075, .019, .034], C: [-12.108, -16.444, 3.421, .806, .022, .093], D: [23.985, 23.325, 1.538, 4.292, .084, -.015],
  E: [-3.609, -18.022, 1.781, -.945, -.006, .038], F: [0, 0, 1.6, Math.PI / 2 - Math.asin(0.682), 0, 0], G: [-15.636, 27.208, 2.768, -.403, -.029, .052], H: [3.9, 20.4, .95, 65.4 * Math.PI / 180, .0075, -.04] };
export const REFS = Object.fromEntries(Object.entries(CAMS).map(([k, [x, y, z, a, p, f]]) => [k, { pos: [x, z, -y], yaw: a - Math.PI / 2, pitch: p, fov: 2 * Math.atan(640 / (1108.5 * Math.exp(f))) * 180 / Math.PI }]));
export const LAMPS = [[-8.43, 30], [-8.43, -2.05], [-8.43, -34], [20, -40], [30, 4]];

// ground height and collision boxes in the estate's own axes (box corners in Blender X/Y); london.js uses them too, turned to fit Mill Street
export const estateIndoors = (x, z) => x > 3.36 && x < 10.36 && (inShop(SHOPS, x, z) || z > -28.5 && z < -15.4);
export const estateBase = (x, z) => x > 3.36 && x < 8.8 && inShop(SHOPS, x, z) ? .07 : z > 56 ? -0.08 : x < -13 ? 0.06 : x < -7.6 ? 0.05 : x < -.15 ? -0.08 : x < 3.36 ? 0.05 : (x < 5.37 && z > 15 && z < 22.15) || (x < 10.36 && z < -15 && z > -28.5) ? 0.055 : 0;
export function estateBoxes(put) {
  const box = (x0, y0, x1, y1, h, z0 = 0) => put((x0 + x1) / 2, -(y0 + y1) / 2, x1 - x0, y1 - y0, 0, z0, h), phys = { add: put };
  shopBoxes(SHOPS, put); box(3.36, -23.1, 10.36, -22.15, 10.6); box(3.36, -30.4, 10.36, -29.35, 10.6); box(3.36, -22.15, 5.38, -15, 10.6, 3.4); box(3.36, 7.5, 10.36, 15.4, 10.6); box(3.36, 20.97, 10.36, 28.47, 10.6, 3.5); box(3.36, 15.4, 7.26, 20.97, 10.6, 2.95); box(7.26, 15.4, 10.36, 20.97, 10.6);
  box(3.3, 16.42, 3.42, 28.47, 3.5); box(3.3, 20.6, 3.68, 21.4, 3.5); box(10.3, 20.97, 10.4, 28.47, 3.5); box(5.5, 21.0, 7.3, 21.74, .79); box(3.36, 15.4, 4.4, 15.52, 2.4); // the launderette's walls; the way in is Y 15.5-16.4
  box(4.84, 24.4, 8.2, 26.12, 1.2); box(8.12, 21.3, 9.0, 24.8, 1.2); box(4.84, 27.6, 9.85, 28.47, 1.2); box(3.44, 22.3, 4.36, 23.15, .5); box(5.74, 18.85, 6.5, 20.6, 1.05); box(6.34, 15.88, 7.26, 18.46, 1.2); box(6.86, 18.95, 7.26, 20.55, 2.05, 1.2); phys.add(5.4, -23.84, .4, .4, 0, 0, .45, 'estate');
  box(10.36, -36, 14.42, -4.2, 3.5); box(11.3, -4.2, 14.2, -3.2, 1.6); phys.add(15.39, -17.2, 17.8, 4.7, 74 * Math.PI / 180, 0, 3.16, 'estate'); box(3.3, -46, 3.42, -37.6, 2.3); box(13, -52, 47, -46, 3); box(3.3, -52, 13, -46, 3); box(47, -46, 53, 34, 3); box(10.36, 34, 47, 34.3, 3.2); box(10.3, 34, 10.5, 43.5, 3.2);
  box(3.25, 4.93, 3.4, 7.5, 1.7); box(3.36, .3, 8.6, .4, 1.7); box(7.4, 5.75, 11.3, 7.3, 1.2); box(4.45, 6.4, 5.5, 7.3, .15); box(10.2, -4.1, 12.6, -2.3, 1.2);
  box(-8.52, 14.75, -7.92, 15.35, 1.1); box(.45, -13.7, 1.05, -13.1, 1.1); box(-9.25, 10, -8.6, 11.9, .5); box(-9.05, -2.25, -8.4, -.35, .5); box(-10.45, 22.1, -8.45, 23.85, 2.1); phys.add(-9.21, 12.62, 2.1, 2.5, 8 * Math.PI / 180, 0, 2.4, 'estate'); box(.12, -22.52, .52, -21.78, 1.2);
  box(16.1, -7.9, 18.8, -2.4, 2.4); box(17.4, 14.5, 18.5, 16.7, .5); for (const y of [5.57, -26, 38]) box(-8.4, y - .13, -8.14, y + .13, 8); for (const [x, y] of LAMPS) box(x - .1, y - .1, x + .1, y + .1, 5);
}

export async function buildEstate(scene, textures) {
  TINT.cut_tree = 1.8; worldBegin(textures); const W = worldFinish(scene), phys = W.phys;
  const [k, people, cars] = await Promise.all([loadKit(new URL('../assets/estate/estate.glb', import.meta.url).href, true), loadKit(new URL('../assets/people/people.glb', import.meta.url).href), loadKit(new URL('../assets/vehicles/vehicles.glb', import.meta.url).href)]); scene.add(k.scene);
  AMBIENT.uSide.value.set(0.036, 0.051, 0.058); AMBIENT.uUp.value.set(0.044, 0.044, 0.036);
  wallBeam(scene); const fan = makeFan();
  const dot = glow(64, 64, (u, v) => Math.pow(Math.max(0, 1 - Math.hypot(u - .5, v - .5) * 2), 2.4)); // street lamp halos
  const lit = []; for (const [x, y] of LAMPS) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dot, color: new THREE.Color(.75, .36, .05), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false })); s.position.set(x + .5, 5.22, -y); s.scale.setScalar(1.5); s.renderOrder = 3; scene.add(s);
    const f = new THREE.Sprite(new THREE.SpriteMaterial({ map: fan, color: new THREE.Color(.62, .24, .015), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false })); f.center.set(.5, 1); f.position.set(x + .5, 5.25, -y); f.scale.set(2.3, 2.6, 1); f.renderOrder = 3; scene.add(f); lit.push(s, f); }
  phys.base = estateBase; estateBoxes((x, z, w, d, r, y0, y1) => phys.add(x, z, w, d, r, y0, y1, 'estate'));
  const box = (x0, y0, x1, y1, h, z0 = 0) => phys.add((x0 + x1) / 2, -(y0 + y1) / 2, x1 - x0, y1 - y0, 0, z0, h, 'estate');
  box(-49, -70, -19.75, 62, 6); box(-49, -70, 60, -63.35, 6); box(-49, 60.1, 60, 64, 6); box(3.36, 43.5, 60, 62, 6); box(47.9, -70, 60, -46, 6);
  const lights = [...LAMPS.map(([x, y]) => [x + .5, 5.2, -y, 430, 1, .52, .12, 1]), ...Object.values(SHOPS).flatMap(s => s.lights.map(([x, y, z, ...q]) => [x, y, z, ...q, 0]))], folk = new Crowd(scene, people, lights, phys), swing = shopDoors(SHOPS, k.parts); shopStaff(SHOPS, (who, x, z, a, pose) => folk.add(who, { x, z, yaw: a * Math.PI / 180 + Math.PI / 2, y: .07, pose }));
  // people who live here, up and down both pavements. The street is a dead end, so the only cars are parked ones
  const way = pts => path(pts.map(([x, y]) => [x, -y])), west = way([[-11.2, -53], [-11.2, 53]]), east = way([[1.55, -53], [1.55, 53]]), walk = (n, w, s, dir, ph) => folk.add(n, { walk: w, s, dir, ph });
  walk('parka', west, 14, 1, .4); walk('velour', west, 41, -1, 2); walk('puffer', west, 72, 1, 3.1); walk('check', west, 95, -1, 1.2); walk('mac', east, 9, 1, .8); walk('hoodie', east, 38, -1, 2.7); walk('denim', east, 66, 1, 1.9); walk('skirt', east, 88, -1, .2); walk('tracky', east, 101, -1, 3.6);
  const road = new Roads(scene, cars, lights), park = (n, x, y, a) => road.add(n, { x, z: -y, yaw: a }); park('hatch', -6.55, 36.2, Math.PI + .02); park('saloon80', -6.5, 43.1, Math.PI); park('cab', -1.25, 48.6, -.02); park('saloon80b', -6.5, -45, Math.PI - .01); park('saloon00', 43.6, 9.5, -Math.PI / 2 + .05);
  const c = document.createElement('canvas'); c.width = 110; c.height = 130; const g = c.getContext('2d'); g.fillStyle = '#26301c'; g.fillRect(0, 0, 110, 130); c.OX = 50; c.OZ = 66;
  const r = (x0, y0, x1, y1, col) => { g.fillStyle = col; g.fillRect(x0 + c.OX, -y1 + c.OZ, x1 - x0, y1 - y0); };
  r(-13, -60, 48, 62, '#55535a'); r(-7.6, -60, -.15, 62, '#34333a'); r(3.36, -37.5, 10.36, 0, '#7a6a58'); r(3.36, 7.5, 10.36, 43.5, '#7a6a58'); r(10.36, -36, 14.4, -4.2, '#5e4a40'); r(16.5, 7.5, 22.6, 27, '#5e4a40'); r(47, -46, 53, 34, '#5e4a40'); r(3.3, -52, 47, -46, '#5e4a40');
  return { ...W, lampList: lights, indoors: (x, z, y) => y < 2.5 && estateIndoors(x, z), chunks: null, life: { peds: folk, traffic: road, train: { update() {} } }, tick: (dt, cam, me) => { k.parts.spin_drum.rotation.z -= dt * 3.4; if (me) swing(dt, me.x, me.z); }, zones: [{ x0: 3.36, x1: 10.36, z0: -28.5, z1: -15.4, name: 'The Launderette' }, { x0: 10.36, x1: 99, z0: -99, z1: 99, name: 'The Garages' }, { x0: 3.36, x1: 10.36, z0: -7.5, z1: 0, name: 'The Yard' }, { x0: -99, x1: 99, z0: -99, z1: 99, name: 'Northfield Parade' }],
    blocks: [], mapCanvas: c, labels: [], spawn: { x: -9.4, z: -18, yaw: -.75 }, study: true, raw: true, refs: REFS, onMood(n, p) { for (const s of lit) s.visible = p.lamps > .5; } };
}
