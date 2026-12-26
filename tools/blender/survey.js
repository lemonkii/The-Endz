// dev helper, never published: pictures and speed of London from chosen spots. views: {name: [x, z, yaw, pitch, y?]}
export async function survey(views, W = 960, H = 540, mood = 'dusk') {
  const out = {}, cv = document.querySelector('canvas'), w0 = innerWidth, h0 = innerHeight;
  Object.defineProperty(window, 'innerWidth', { value: W, configurable: true }); Object.defineProperty(window, 'innerHeight', { value: H, configurable: true }); __ends.mode(0); __ends.mood(mood); __ends.start();
  const gl = cv.getContext('webgl2'), px = new Uint8Array(4);
  for (const [n, [x, z, yaw, pitch = 0, y]] of Object.entries(views)) {
    if (y) { __ends.view(x, y, z, yaw, 62, pitch); __ends.frame(30); __ends.view(x, y, z, yaw, 62, pitch); } else { __ends.go(x, z, yaw, pitch); __ends.camera.fov = 62; __ends.camera.updateProjectionMatrix(); __ends.frame(30); }
    let ms = 0; for (let i = 0; i < 12; i++) { const t = performance.now(); y ? __ends.view(x, y, z, yaw, 62, pitch) : __ends.frame(1); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); if (i > 3) ms += performance.now() - t; }
    if (y) __ends.view(x, y, z, yaw, 62, pitch); else __ends.frame(1);
    const u = cv.toDataURL('image/png'); await fetch('http://127.0.0.1:8799/t_' + n + '.png', { method: 'POST', body: u }); const i = __ends.info(); out[n] = `${i.calls} calls ${Math.round(i.tris / 1000)}k tris ${(ms / 8).toFixed(1)} ms ${__ends.stats().rgb} ${i.zone}`;
  }
  Object.defineProperty(window, 'innerWidth', { value: w0, configurable: true }); Object.defineProperty(window, 'innerHeight', { value: h0, configurable: true }); __ends.mode(0); return out;
}
// n street spots spread over the map: middle of the pavement, looking along the road
export function spots(roads, names) { const o = {}; for (const [k, nm, f = .5, sd = 1, turn = 0] of names) { const r = roads.filter(r => r.n === nm).sort((a, b) => len(b.p) - len(a.p))[0]; if (!r) continue; let s = len(r.p) * f; for (let i = 1; i < r.p.length; i++) { const [a, b] = [r.p[i - 1], r.p[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (s > l && i < r.p.length - 1) { s -= l; continue; } const dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l; o[k] = [a[0] + dx * s - dz * (r.w / 2 + 1.3) * sd, a[1] + dz * s + dx * (r.w / 2 + 1.3) * sd, Math.atan2(-dx, -dz) + turn, .06]; break; } } return o; }
const len = p => p.slice(1).reduce((s, q, i) => s + Math.hypot(q[0] - p[i][0], q[1] - p[i][1]), 0);
