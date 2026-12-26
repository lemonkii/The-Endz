// dev helper: contact sheet of any views. V = [[label, x, h, z, yaw, pitch]] in world metres; est(x,z,yaw) turns the estate's own axes into world
export const est = async () => { const J = (await import('/js/estate.js')); return J; };
export async function snap(name, V, cols = 3, W = 640, H = 360, mood = 'dusk', fov = 66) {
  const cv = document.querySelector('canvas'), w0 = innerWidth, h0 = innerHeight, S = v => { Object.defineProperty(window, 'innerWidth', { value: v[0], configurable: true }); Object.defineProperty(window, 'innerHeight', { value: v[1], configurable: true }); };
  S([W, H]); __ends.mode(0); __ends.mood(mood); const c = document.createElement('canvas'); c.width = cols * W; c.height = Math.ceil(V.length / cols) * H; const g = c.getContext('2d'); g.font = '16px sans-serif';
  V.forEach(([l, x, h, z, yaw, pitch = 0], i) => { const go = () => __ends.view(x, h, z, yaw, fov, pitch); __ends.player.x = x; __ends.player.z = z; go(); __ends.frame(3); __W.refill?.(x, z); __W.small?.forEach(q => q[0].visible = true); go(); const u = i % cols * W, v = Math.floor(i / cols) * H; g.drawImage(cv, u, v, W, H); g.fillStyle = '#ff0'; g.fillText(l, u + 6, v + 18); });
  S([w0, h0]); __ends.mode(0); await fetch('http://127.0.0.1:8799/t_' + name + '.png', { method: 'POST', body: c.toDataURL('image/png') }); return V.length;
}
