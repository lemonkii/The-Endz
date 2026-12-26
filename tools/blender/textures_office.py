"""London's office fronts: the rooms are modelled (render_office.py), the walls round them cut from photos. Four bays by four floors each, every half bay a whole window, so walls can be cut on any half bay."""
import sys
from streetlib import *
ROOM = {k: cv2.imread(f'{HERE}/shop_raw/office_{k}.png')[..., ::-1].astype(np.float32) / 255 for k in ('lit', 'dark', 'lobby')}
def pane(s, x, z, w, h, zr, lit, n, u, tint=(1, 1, 1), k=1.):
    """glass at x, z (metres on the sheet); zr = height above that room's floor, u = how far along the 4 m room it starts"""
    A = ROOM['lit' if lit else 'dark']; q = A.shape[1] / 32; H = A.shape[0]; a = A[max(0, int(H - (zr + h) * q)):int(H - zr * q), int((n * 4 + u) * q):int((n * 4 + u + w) * q)]; hh, ww = max(2, int(h * s.p)), max(2, int(w * s.p)); a = cv2.resize(a, (ww, hh), interpolation=cv2.INTER_AREA)
    yy = np.linspace(0, 1, hh)[:, None, None]; sky = np.array((.42, .47, .54)) * (1.05 - .75 * yy); cl = cv2.resize(noise(64, 64, 12, n * 7 + int(x * 3), 3), (ww, hh))[..., None]
    warm = ((1, .84, .56), (1, .88, .64), (1, .80, .48), (1, .95, .82))[(n + int(x * 1.7)) % 4]
    a = np.clip(a * 1.25 * k, 0, 1) * np.array(tint) * np.array(warm) if lit else a * .62 * np.array(tint) + sky * np.array(tint) * (.16 + .30 * cl); s.fill(x, z, x + w, z + h, np.clip(a, 0, 1).astype(np.float32), 1. if lit else 0.)
def frame(s, x, z, w, h, n, c, t=.06, tr=None):
    """metal frame, n lights across, a transom at tr"""
    for i in range(n + 1): a = x + w * i / n; s.fill(a - t / 2, z, a + t / 2, z + h, c, 0.)
    for b in (z, z + h - t, *([z + tr] if tr else [])): s.fill(x, b, x + w, b + t, c, 0.)
    e = s.box(x + t / 2, z + h - t - .07, x + w - t / 2, z + h - t); s.im[e] *= .55
def lights(seed, on, run):
    """who is still at work: runs of lit bays along a floor"""
    r = np.random.default_rng(seed); g = np.zeros((4, 4), bool); L = r.random() < on
    for f in range(4):
        for b in range(4): L = r.random() < on if r.random() > run else L; g[f, b] = L
    return g, r
def front(name, bay, fh, base, seed, on, run, draw, soot=.3):
    P = 72; s = Wall(4 * bay, 4 * fh, P, base(int(4 * bay * P), int(4 * fh * P))); g, r = lights(seed, on, run); rooms = np.array([r.permutation(8) for _ in range(4)])
    for f in range(4):
        for b in range(4): draw(s, b * bay, f * fh, bool(g[f, b]), int(rooms[f, b]), f, b)
    e = s.em.copy(); k = s.im.copy(); s.im = grime(s.im, seed + 1, soot, 150); s.im = np.where(e[..., None] > 0, k, s.im); s.em = e; s.save(name, (512, 512)); return s
C = lambda w, h, c, a=.9, b=.3, src='concrete_wall_007': ph(src, max(4, w), max(4, h), c, a, b)
# concrete frame, deep windows, pebbled panels underneath
def conc(s, x, z, lit, n, f, b):
    p = s.p; s.fill(x + .2, z + .12, x + 3.6, z + .95, C(245, 60, (112, 102, 92), 1.3, .3, 'concrete_debris')); s.dark(x + .2, z + .85, x + 3.6, z + .95, .55, .03)
    for i in (0, 1): u = x + .22 + i * 1.72; pane(s, u, z + .98, 1.64, 1.78, .9, lit, n, .2 + i * 1.85); frame(s, u, z + .98, 1.64, 1.78, 2, (148, 146, 140), .06, 1.32); s.fill(u - .02, z + .92, u + 1.66, z + .99, C(120, 6, (168, 160, 146)))
    s.fill(x - .19, z, x + .19, z + 3.1, C(27, 223, (168, 156, 140), .9, .3)); s.im[s.box(x + .19, z, x + .27, z + 3.1)] *= .55; s.fill(x + 3.61, z, x + 3.8, z + 3.1, C(14, 223, (168, 156, 140), .9, .3)); s.fill(x, z + 2.84, x + 3.8, z + 3.1, C(273, 18, (160, 148, 132), .9, .3)); s.im[s.box(x + .2, z + 2.76, x + 3.6, z + 2.84)] *= .5
# blue panels and ribbon windows
def pod(s, x, z, lit, n, f, b):
    for i in (0, 1): s.fill(x + i * 2 + .02, z + .02, x + i * 2 + 1.98, z + .96, C(141, 66, (70, 86, 104), .9, .25, 'blue_metal_plate')); s.fill(x + i * 2, z, x + i * 2 + .02, z + .98, (24, 30, 38))
    pane(s, x, z + 1.0, 4., 1.8, .85, lit, n, 0); frame(s, x, z + 1.0, 4., 1.8, 4, (44, 50, 58), .07, None); s.fill(x, z + .95, x + 4, z + 1.02, (134, 144, 152)); s.fill(x, z + 2.8, x + 4, z + 3.1, C(288, 21, (58, 72, 88), .9, .25, 'blue_metal_plate')); s.im[s.box(x, z + 2.72, x + 4, z + 2.8)] *= .5
# pale stone, tall windows in pairs
def pale(s, x, z, lit, n, f, b):
    s.fill(x, z + 2.86, x + 3, z + 3.1, C(216, 17, (190, 176, 150), .8, .25)); s.im[s.box(x, z + 2.79, x + 3, z + 2.86)] *= .6
    for i in (0, 1): u = x + .25 + i * 1.5; s.dark(u - .07, z + .72, u + 1.07, z + 2.72, .5, .06); pane(s, u, z + .78, 1.0, 1.9, .7, lit, n, .4 + i * 1.7); frame(s, u, z + .78, 1.0, 1.9, 2, (58, 52, 46), .06, 1.3); s.fill(u - .1, z + .66, u + 1.1, z + .78, C(86, 8, (204, 192, 166), .7, .25)); s.im[s.box(u - .1, z + .58, u + 1.1, z + .66)] *= .6
# dark metal cladding with pale fins
def near(s, x, z, lit, n, f, b):
    s.fill(x + .2, z + 1.0, x + 3.8, z + 1.04, (30, 28, 30))
    for i in (0, 1): u = x + .3 + i * 1.74; pane(s, u, z + 1.05, 1.66, 1.95, .85, lit, n, .2 + i * 1.8); frame(s, u, z + 1.05, 1.66, 1.95, 2, (36, 36, 40), .07)
    for a, w in ((x, .22), (x + 3.78, .22)): s.fill(a, z, a + w, z + 3.45, C(int(w * 72), 248, (172, 160, 146), .8, .25))
    s.im[s.box(x + .22, z, x + .32, z + 3.45)] *= .5; s.fill(x + .22, z + 3.05, x + 3.78, z + 3.09, (28, 26, 28))
# floor-to-ceiling glass, slate blue; and green glass with bright ledges
def glass(tint, bar, ledge):
    def draw(s, x, z, lit, n, f, b):
        s.fill(x, z, x + 3, z + .42, C(216, 30, tuple(int(v * 92) for v in tint), .7, .3, 'Plastic006')); pane(s, x, z + .42, 3., 2.38, .3, lit, n, .5, tuple(.35 + .65 * v for v in tint) if lit else tint); frame(s, x, z + .42, 3., 2.38, 2, bar, .07, None if ledge else 1.75); s.fill(x, z + 2.8, x + 3, z + 3., C(216, 14, tuple(int(v * 70) for v in tint), .7, .3, 'Plastic006'))
        if ledge: s.fill(x, z + .36, x + 3, z + .46, (150, 160, 156)); s.im[s.box(x, z + .24, x + 3, z + .36)] *= .55
    return draw
block = lambda w, h: ph('sandstone_blocks_08', w, h, (166, 152, 126), 1.0, .3)
front('lit_oconc', 3.8, 3.1, lambda w, h: C(w, h, (140, 128, 114)), 5, .30, .5, conc); front('lit_opod', 4., 3.1, lambda w, h: C(w, h, (58, 72, 88), .9, .25, 'blue_metal_plate'), 8, .46, .75, pod); front('lit_opale', 3., 3.1, block, 12, .36, .45, pale)
front('lit_onear', 4., 3.45, lambda w, h: C(w, h, (74, 70, 74), .7, .3, 'blue_metal_plate'), 21, .34, .4, near); front('lit_ot1', 3., 3., lambda w, h: C(w, h, (50, 62, 76)), 33, .42, .7, glass((.72, .88, 1.), (38, 44, 52), False)); front('lit_ot2', 3., 3., lambda w, h: C(w, h, (46, 66, 62)), 41, .42, .6, glass((.74, 1., .92), (54, 66, 64), True))
# a second lobby for the ground floors: lifts, gates and a desk behind black steel and glass
s = Wall(8, 4.4, 110, np.zeros((484, 880, 3), np.float32)); s.fill(0, 0, 8, 4.4, np.clip(ROOM['lobby'] * .80, 0, 1), 1.); st = (26, 26, 30)
for x in (0, 2, 4, 6, 8): s.fill(x - .06, 0, x + .06, 3.75, st, 0.)
for x in (1, 7): s.fill(x - .025, 0, x + .025, 3.75, st, 0.)
for z, h in ((0, .12), (2.55, .08), (3.7, .1)): s.fill(0, z, 8, z + h, st, 0.)
for x in (2., 4.): s.fill(x + .95, 0, x + 1.05, 2.55, st, 0.); [s.fill(x + a, .95, x + a + .035, 1.55, (206, 200, 186), 0.) for a in (.86, 1.105)]
s.fill(0, 3.78, 8, 4.4, ph('blue_metal_plate', 880, 68, (52, 52, 58), .6, .3), 0.); s.fill(0, 3.78, 8, 3.84, (150, 150, 152), 0.); s.fill(0, 4.3, 8, 4.4, (120, 118, 114), 0.)
for x in (0, 7.72): s.fill(x, 0, x + .28, 3.8, ph('granite_tile', 31, 418, (92, 84, 82), 1., .4), 0.)
s.save('lit_offg2', (512, 512))
if len(sys.argv) > 1: t = [cv2.resize(cv2.imread(f'{HERE}/tex/{n}.png')[..., :3], (512, 400)) for n in ('lit_oconc', 'lit_opod', 'lit_opale', 'lit_onear', 'lit_ot1', 'lit_ot2', 'lit_offg2')]; t.append(np.zeros_like(t[0])); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(t[:4]), np.hstack(t[4:])]))
