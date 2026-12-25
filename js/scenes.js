// Three scenes from the London video, standing in their real places: deckchairs and a picnic by the lake in St James's Park, an after-work crowd outside a Soho pub, and a tourist
// photographing friends by a red phone box on Parliament Square. Places: tools/blender/west_scenes.json. Things they hold: assets/london/west.glb.
import * as THREE from 'three';
import S from './data/scenes.js';

export function scenes(scene, parts, add, own, lights) {
  const q = new THREE.Quaternion(), e = new THREE.Euler(), held = [], v = new THREE.Vector3();
  const prop = n => { const o = parts[n].clone(); o.traverse(m => { if (m.isMesh) m.material = own(m.material); }); return o; };
  // a glass stays upright whatever the hand does; a camera points where its owner looks
  const hold = (p, n) => { const o = prop(n), h = new THREE.Group(); h.add(o); scene.add(h); held.push([p, h, n]); };
  for (const k of ['park', 'pub', 'phone']) for (const [who, x, z, yaw, pose] of S[k]) { const p = add(who, { x, z, yaw, pose }); p.scene = k; if (pose === 'pint') hold(p, 'w_pint'); if (pose === 'snap') hold(p, 'w_camera'); }
  const swans = []; for (const [x, z, r, r2] of S.swans) for (let i = 0; i < 2; i++) { const g = new THREE.Group(); g.add(prop('w_swan')); scene.add(g); swans.push({ g, x, z, r, r2, t: Math.random() * 6 + i * .22, sp: (.16 + Math.random() * .05) / r }); swans.at(-1).sp = i ? swans.at(-2).sp : swans.at(-1).sp; if (i) swans.at(-1).t = swans.at(-2).t + 1.5 / r; }
  let t = 0;
  return {
    refs: S,
    tick(dt, cam) {
      t += dt;
      for (const [p, h, n] of held) {
        const near = h.visible = p.visible && Math.hypot(p.pos.x - cam.x, p.pos.z - cam.z) < 70; if (!near) continue;
        const b = n === 'w_pint' ? p.b.handR : p.b.head; b.updateWorldMatrix(true, false); if (n === 'w_pint') { h.position.set(0, -.085, .035).applyMatrix4(b.matrixWorld); h.position.y -= .07; const tip = p.sip || 0; q.setFromEuler(e.set(-tip * 1.0, p.yaw, 0, 'YXZ')); h.quaternion.copy(q); }
        else { h.position.set(0, .045, .215).applyMatrix4(b.matrixWorld); b.getWorldQuaternion(h.quaternion); }
      }
      for (const s of swans) { const far = Math.hypot(s.x - cam.x, s.z - cam.z) > 260; s.g.visible = !far; if (far) continue; s.t += dt * s.sp; const c = Math.cos(s.t), n = Math.sin(s.t); s.g.position.set(s.x + c * s.r, -.36 + Math.sin(t * 1.3 + s.t * 9) * .008, s.z + n * s.r2); s.g.rotation.y = Math.atan2(-n * s.r, c * s.r2); }
    },
  };
}
