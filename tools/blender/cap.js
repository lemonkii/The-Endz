// dev helper, never published: await import('/tools/blender/cap.js').then(m => m.cap('ABC')) sends the video-camera views to the local receiver
export async function fresh(files) { for (const f of files) await fetch(f, { cache: 'reload' }); }
export async function cap(shots, W = 720, H = 1280, prefix = '') {
  const out = {}, cv = document.querySelector('canvas');
  for (const s of shots) {
    const w0 = innerWidth, h0 = innerHeight; Object.defineProperty(window, 'innerWidth', { value: W, configurable: true }); Object.defineProperty(window, 'innerHeight', { value: H, configurable: true });
    __ends.mode(0); const r = __W.refs[s]; if (r.mood !== undefined && __ends.mood) __ends.mood(r.mood); __ends.view(...r.pos, r.yaw, r.fov, r.pitch); __ends.frame(70); if (__W.stage) { __W.stage(s); __ends.frame(2); }
    out[s] = __ends.view(...r.pos, r.yaw, r.fov, r.pitch).rgb.join() + ' calls ' + __ends.info().calls + ' tris ' + __ends.info().tris;
    const u = cv.toDataURL('image/png'); await fetch('http://127.0.0.1:8799/' + prefix + s + '.png', { method: 'POST', body: u });
    Object.defineProperty(window, 'innerWidth', { value: w0, configurable: true }); Object.defineProperty(window, 'innerHeight', { value: h0, configurable: true });
  }
  __ends.mode(0); return out;
}
