// dev helper, never published: pictures from any point of a video shot's own plot. V = { name: ['P', x, y, height, heading in the shot's own degrees, pitch] }
export async function look(V, mood = 'dusk', W = 960, H = 540) {
  const cv = document.querySelector('canvas'), w0 = innerWidth, h0 = innerHeight, S = v => { Object.defineProperty(window, 'innerWidth', { value: v[0], configurable: true }); Object.defineProperty(window, 'innerHeight', { value: v[1], configurable: true }); };
  S([W, H]); __ends.mode(0); __ends.mood(mood); const out = {};
  for (const [k, [n, x, y, h, a, pitch = 0]] of Object.entries(V)) { const t = __W.shots.T[n], [X, Z] = n === 'map' ? [x, y] : t.to(x, y), yaw = a * Math.PI / 180 - Math.PI / 2 - (t ? t.p : 0); const go = () => __ends.view(X, h, Z, yaw, 66, pitch);
    go(); __ends.frame(3); __W.refill(X, Z); __W.small.forEach(q => q[0].visible = true); go(); out[k] = [X, Z].map(v => +v.toFixed(1)).join(); await fetch('http://127.0.0.1:8799/t_' + k + '.png', { method: 'POST', body: cv.toDataURL('image/png') }); }
  S([w0, h0]); __ends.mode(0); return JSON.stringify(out);
}
