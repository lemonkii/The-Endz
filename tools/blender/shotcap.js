// test page helper: a video shot exactly as the player meets it. People, cars and trains are put in place right before the picture, or they have already moved on
export async function shot(list, W = 720, H = 1280) {
  const cv = document.querySelector('canvas'), w0 = innerWidth, h0 = innerHeight, S = v => { Object.defineProperty(window, 'innerWidth', { value: v[0], configurable: true }); Object.defineProperty(window, 'innerHeight', { value: v[1], configurable: true }); }, out = {};
  S([W, H]); __ends.mode(0);
  for (const k of list) { const r = __W.refs[k], go = () => __ends.view(...r.pos, r.yaw, r.fov, r.pitch); if (r.mood !== undefined) __ends.mood(r.mood); __ends.player.x = r.pos[0]; __ends.player.z = r.pos[2]; go(); __ends.frame(40); __W.stage?.(k); go(); __ends.frame(1); __W.refill?.(r.pos[0], r.pos[2]); __W.small?.forEach(q => q[0].visible = true); __W.stage?.(k); out[k] = go().rgb?.join(); await fetch('http://127.0.0.1:8799/' + k + '.png', { method: 'POST', body: cv.toDataURL('image/png') }); }
  S([w0, h0]); return JSON.stringify(out);
}
