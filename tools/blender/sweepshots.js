// dev helper, never published: contact sheets of London. topdown() = straight down plans, street() = eye-level views along and across the roads
const cvs = () => document.querySelector('canvas');
async function sheet(name, V, cols, W, H, each) {
  const cv = cvs(), w0 = innerWidth, h0 = innerHeight, S = (w, h) => { Object.defineProperty(window, 'innerWidth', { value: w, configurable: true }); Object.defineProperty(window, 'innerHeight', { value: h, configurable: true }); };
  S(W, H); __ends.mode(0); const c = document.createElement('canvas'); c.width = cols * W; c.height = Math.ceil(V.length / cols) * H; const g = c.getContext('2d'); g.font = 'bold 15px sans-serif';
  for (let i = 0; i < V.length; i++) { each(V[i]); g.drawImage(cv, i % cols * W, (i / cols | 0) * H, W, H); g.fillStyle = '#000'; g.fillRect(i % cols * W, (i / cols | 0) * H, 150, 18); g.fillStyle = '#ff0'; g.fillText(V[i][0], i % cols * W + 4, (i / cols | 0) * H + 14); }
  S(w0, h0); __ends.mode(0); await fetch('http://127.0.0.1:8799/t_' + name + '.png', { method: 'POST', body: c.toDataURL('image/png') }); return V.length;
}
const all = () => __W.small?.forEach(q => q[0].visible = true);
export const street = (name, V, cols = 4, W = 480, H = 300, mood = 'grey') => { __ends.mood(mood); return sheet(name, V, cols, W, H, ([l, x, h, z, yaw, p = 0]) => { __ends.go(x, z, yaw, p, h - 1.62); __ends.view(x, h, z, yaw, 66, p); __W.refill?.(x, z); __ends.frame(2); all(); __ends.view(x, h, z, yaw, 66, p); }); };
export const plan = (name, V, cols = 3, W = 640, H = 640, mood = 'grey') => { __ends.mood(mood); return sheet(name, V, cols, W, H, ([l, x, z, y = 120]) => { __ends.go(x, z); __W.refill?.(x, z); __ends.view(x, y, z, 0, 45, -Math.PI / 2 + .0001); __ends.frame(1); all(); __ends.view(x, y, z, 0, 45, -Math.PI / 2 + .0001); }); };
