"""Frames and signs with some depth to them, for build_tube.py and build_station.py. n = the way it faces (nx, ny); w to the viewer's right; cx, cy on the wall; z = the foot"""
BARS = dict(bt=None, gl=None, bar=None, back=None)
def _P(cx, cy, n, w): r = (-n[1], n[0]); return lambda u, z, o=0.: (cx + r[0] * (u - w / 2) + n[0] * o, cy + r[1] * (u - w / 2) + n[1] * o, z)
def _rim(m, t, r, P, w, z0, z1, d, under=True):
    m.quad(t, P(0, z0), P(0, z0, d), P(0, z1, d), P(0, z1), r); m.quad(t, P(w, z0, d), P(w, z0), P(w, z1), P(w, z1, d), r); m.quad(t, P(0, z1, d), P(w, z1, d), P(w, z1), P(0, z1), r)
    if under: m.quad(t, P(0, z0), P(w, z0), P(w, z0, d), P(0, z0, d), r)
def framed(m, tex, r, cx, cy, n, w, h, z, b=.05, d=.05, cut=.8, bar=None):
    """a picture w x h set back in a metal frame"""
    t, br = BARS['bt'](), bar or BARS['bar']; W = w + 2 * b; P = _P(cx, cy, n, W); q = lambda u0, z0, u1, z1, o, T, R, c=0: m.quad(T, P(u0, z0, o), P(u1, z0, o), P(u1, z1, o), P(u0, z1, o), R, c)
    q(b, z, b + w, z + h, d - .018, tex, r, cut); q(0, z - b, W, z, d, t, br, 1.2); q(0, z + h, W, z + h + b, d, t, br, 1.2); q(0, z, b, z + h, d, t, br, 1.2); q(b + w, z, W, z + h, d, t, br, 1.2); _rim(m, t, BARS['back'], P, W, z - b, z + h + b, d)
def psign(m, r, cx, cy, n, w, z0, z1, d=.05, b=.03, two=False):
    """an enamel sign in a dark tray, on a wall; two = hung clear, lettered on both sides, cx cy its middle"""
    t = BARS['bt'](); W = w + 2 * b
    for k, nn in enumerate((n, (-n[0], -n[1])) if two else (n,)): P = _P(cx, cy, nn, W); m.quad(t, P(0, z0 - b, d), P(W, z0 - b, d), P(W, z1 + b, d), P(0, z1 + b, d), BARS['back']); m.quad(BARS['gl'](), P(b, z0, d + .006), P(b + w, z0, d + .006), P(b + w, z1, d + .006), P(b, z1, d + .006), r); _rim(m, t, BARS['back'], P, W, z0 - b, z1 + b, d)
sheetr = lambda W, H: (lambda x, y, w, h: ((x + .7) / W, 1 - (y + h - .7) / H, (x + w - .7) / W, 1 - (y + .7) / H)); _s = sheetr(1024, 1024)
POST = lambda i: _s(i % 4 * 256, i % 8 // 4 * 480, 256, 480)     # w : h = .533
CARD = lambda i: _s(i % 2 * 512, i % 8 // 2 * 128, 512, 128)      # 4 : 1
BIG = lambda i: _s(i % 2 * 512, 512 + i % 4 // 2 * 256, 512, 256)  # 2 : 1
WHOLE = (0, 0, 1, 1)
