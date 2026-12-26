// Scenes standing in their real places. The South Bank and Lower Marsh (tools/blender/town_people.py -> data/town.js): market traders, a living statue, a busker, skaters. And three from the London video, standing in their real places: deckchairs and a picnic by the lake in St James's Park, an after-work crowd outside a Soho pub, and a tourist
// photographing friends by a red phone box on Parliament Square. Places: tools/blender/west_scenes.json. Things they hold: assets/london/west.glb.
import * as THREE from 'three';
import S from './data/scenes.js';
import TOWN from './data/town.js';
import { LITE } from './device.js';

// metallic paint: the person's own photo, all in one silver, brighter where it was light
const painted = new Map(); function silver(m) {
  if (painted.has(m)) return painted.get(m); const c = m.clone(), old = m.uniforms.map.value, im = old.image, k = document.createElement('canvas'); k.width = im.width; k.height = im.height; const g = k.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, k.width, k.height), a = d.data; let s = 0; for (let i = 0; i < a.length; i += 4) s += a[i] * .3 + a[i + 1] * .59 + a[i + 2] * .11; s /= a.length / 4;
  for (let i = 0; i < a.length; i += 4) { const l = Math.min(1, Math.pow((a[i] * .3 + a[i + 1] * .59 + a[i + 2] * .11 + 26) / (s + 26), .55) * .56), n = ((i * 7919) % 101) / 101 * .05; a[i] = Math.min(255, (l + n) * 232); a[i + 1] = Math.min(255, (l + n) * 238); a[i + 2] = Math.min(255, (l + n) * 246); }
  g.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(k); t.flipY = old.flipY; t.colorSpace = old.colorSpace; t.magFilter = old.magFilter; t.minFilter = old.minFilter; t.wrapS = old.wrapS; t.wrapT = old.wrapT; t.channel = old.channel; c.uniforms = { ...m.uniforms, map: { value: t } }; painted.set(m, c); return c;
}

export function scenes(scene, parts, add, own, lights) {
  const q = new THREE.Quaternion(), e = new THREE.Euler(), held = [], v = new THREE.Vector3();
  const prop = n => { const o = parts[n].clone(); o.traverse(m => { if (m.isMesh) m.material = own(m.material); }); return o; };
  // a glass stays upright whatever the hand does; a camera points where its owner looks
  const hold = (p, n) => { const o = prop(n), h = new THREE.Group(); h.add(o); scene.add(h); held.push([p, h, n]); };
  for (const k of ['park', 'pub', 'phone']) for (const [who, x, z, yaw, pose] of S[k]) { const p = add(who, { x, z, yaw, pose }); p.scene = k; if (pose === 'pint') hold(p, 'w_pint'); if (pose === 'snap') hold(p, 'w_camera'); }
  const swans = []; for (const [x, z, r, r2] of S.swans) for (let i = 0; i < 2; i++) { const g = new THREE.Group(); g.add(prop('w_swan')); scene.add(g); swans.push({ g, x, z, r, r2, t: Math.random() * 6 + i * .22, sp: (.16 + Math.random() * .05) / r }); swans.at(-1).sp = i ? swans.at(-2).sp : swans.at(-1).sp; if (i) swans.at(-1).t = swans.at(-2).t + 1.5 / r; }
  // ---- the street life of the South Bank
  const on = (p, n, b, at, rot = [0, 0, 0], s = 1) => { const o = prop(n), h = new THREE.Group(); o.position.set(...at); o.rotation.set(...rot); o.scale.setScalar(s); h.add(o); scene.add(h); worn.push([p, h, b]); }, worn = []; let statue = null;
  TOWN.who.forEach(([who, x, z, yaw, pose, k, role, y], i) => { if (LITE && i % 2 && !role) return; const p = add(who, { x, z, yaw, pose, ...(y ? { y } : {}) }); p.scene = k; if (role) p.role = role; if (pose === 'pint') hold(p, 'w_pint'); if (pose === 'snap') { hold(p, 'w_camera'); on(p, 't_beret', 'head', [0, .165, -.01], [-.12, 0, -.16]); }
    if (pose === 'strum') on(p, 't_guitar', 'chest', [-.21, -.24, .25], [0, 0, -1.18]);
    if (pose === 'statue') { statue = p; p.bow = 0; p.g.traverse(m => { if (!m.isMesh) return; m.material = silver(m.material); }); } });
  const skaters = TOWN.skate.slice(0, LITE ? 1 : 3).map(([x0, z0, x1, z1], i) => { const p = add(['hoodie', 'washed', 'trackie'][i], { x: x0, z: z0, yaw: 0, pose: 'skate' }), d = new THREE.Group(); p.scene = 'skate'; d.add(prop('t_board')); scene.add(d); return { p, d, a: [x0, z0], u: [x1 - x0, z1 - z0], L: Math.hypot(x1 - x0, z1 - z0), s: i * 3, v: 0, dir: 1, rest: i * 1.7, hop: 0 }; });
  let t = 0, bow = 0;
  return {
    refs: S,
    tick(dt, cam) {
      t += dt;
      for (const [p, h, n] of held) {
        const near = h.visible = p.visible && Math.hypot(p.pos.x - cam.x, p.pos.z - cam.z) < 70; if (!near) continue;
        const b = n === 'w_pint' ? p.b.handR : p.b.head; b.updateWorldMatrix(true, false); if (n === 'w_pint') { h.position.set(0, -.085, .035).applyMatrix4(b.matrixWorld); h.position.y -= .07; const tip = p.sip || 0; q.setFromEuler(e.set(-tip * 1.0, p.yaw, 0, 'YXZ')); h.quaternion.copy(q); }
        else { h.position.set(0, .045, .215).applyMatrix4(b.matrixWorld); b.getWorldQuaternion(h.quaternion); }
      }
      if (statue && statue.visible) { const near = Math.hypot(statue.pos.x - cam.x, statue.pos.z - cam.z) < 5.5; bow = Math.max(0, near ? bow + dt : bow < 5 && bow > 0 ? bow + dt : 0); const u = bow < 1.2 ? 0 : bow < 5 ? Math.sin((bow - 1.2) / 3.8 * Math.PI) ** 2 : 0; statue.bow = u; if (bow > 22) bow = 0; }
      for (const s of skaters) { // push off, roll, turn round at the end; now and then a little jump
        const p = s.p; if (Math.abs(p.pos.x - cam.x) + Math.abs(p.pos.z - cam.z) > 200) { s.d.visible = false; continue; } s.d.visible = true; if (p.talk) s.v = 0;
        else if (s.rest > 0) { s.rest -= dt; s.v = 0; if (s.rest <= 0) s.dir = s.s > s.L / 2 ? -1 : 1; } else { const left = s.dir > 0 ? s.L - s.s : s.s; s.v += ((left < 3 ? .5 + left * 1.2 : 4.6) - s.v) * Math.min(1, dt * 1.4); s.s += s.dir * s.v * dt; if (left < .15) { s.s = Math.max(0, Math.min(s.L, s.s)); s.rest = 2 + Math.random() * 5; } if (!s.hop && left > 6 && s.v > 3 && Math.random() < dt * .25) s.hop = .001; }
        if (s.hop) { s.hop += dt / .55; if (s.hop >= 1) s.hop = 0; } const f = s.s / s.L, y = .05 + (s.hop ? Math.sin(s.hop * Math.PI) * .42 : 0); p.pos.x = s.a[0] + s.u[0] * f; p.pos.z = s.a[1] + s.u[1] * f; p.pos.y = y + .10; if (!p.talk) p.yaw = Math.atan2(s.u[0] * s.dir, s.u[1] * s.dir); s.d.position.set(p.pos.x, y, p.pos.z); s.d.rotation.set(s.hop ? Math.sin(s.hop * Math.PI * 2) * -.35 : 0, Math.atan2(s.u[0] * s.dir, s.u[1] * s.dir), 0, 'YXZ'); }
      for (const [p, h, b] of worn) { const near = h.visible = p.visible && Math.hypot(p.pos.x - cam.x, p.pos.z - cam.z) < 90; if (!near) continue; const B = p.b[b]; B.updateWorldMatrix(true, false); B.matrixWorld.decompose(h.position, h.quaternion, h.scale); }
      for (const s of swans) { const far = Math.hypot(s.x - cam.x, s.z - cam.z) > 260; s.g.visible = !far; if (far) continue; s.t += dt * s.sp; const c = Math.cos(s.t), n = Math.sin(s.t); s.g.position.set(s.x + c * s.r, -.36 + Math.sin(t * 1.3 + s.t * 9) * .008, s.z + n * s.r2); s.g.rotation.y = Math.atan2(-n * s.r, c * s.r2); }
    },
  };
}
