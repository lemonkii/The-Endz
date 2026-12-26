"""Council decks, newer flats and back walls: rooms from render_flats.py behind real frames, doors and brick cut from photos. Run after render_flats.py."""
from streetlib import *
ROOM = {k: cv2.imread(f'{HERE}/shop_raw/flats_{k}.png')[..., ::-1].astype(np.float32) / 255 for k in ('lit', 'dark')}
def room(s, x, z, w, h, n, lit, side=0, k=1.3, zr=.72):
    A = ROOM['lit' if lit else 'dark']; q = A.shape[1] / 32; H = A.shape[0]; W_ = min(3.9, w * k); u = .05 if side == 0 else 3.95 - W_ if side == 1 else (4 - W_) / 2; hr = min(h * k, 2.44 - zr); a = A[int(H - (zr + hr) * q):int(H - zr * q), int((n * 4 + u) * q):int((n * 4 + u + W_) * q)]; hh, ww = max(2, int(h * s.p)), max(2, int(w * s.p)); a = cv2.resize(a, (ww, hh), interpolation=cv2.INTER_AREA)
    yy = np.linspace(0, 1, hh)[:, None, None]; a = np.clip(a * 1.35 * np.array((1, .88, .66)), 0, 1) if lit else a * .62 + np.array((.42, .47, .55)) * (.20 - .14 * yy); s.fill(x, z, x + w, z + h, a.astype(np.float32), 1. if lit else 0.)
def pvc(s, x, z, w, h, cols, n, lit, side, c=(198, 194, 184), sill=True, top=.32):
    """white plastic window: cols = where the uprights go; the first light has a small opener"""
    s.dark(x - .06, z - .06, x + w + .06, z + h + .06, .5, .06); room(s, x, z, w, h, n, lit, side); c = tuple(int(v * (.78 if lit else 1)) for v in c); b = lambda x0, z0, x1, z1: s.fill(x0, z0, x1, z1, c, 0.)
    b(x, z, x + w, z + .06); b(x, z + h - .06, x + w, z + h); b(x, z, x + .06, z + h); b(x + w - .06, z, x + w, z + h); [b(x + a - .03, z, x + a + .03, z + h) for a in cols]; e = cols[0] if cols else w; b(x, z + h - top - .03, x + e, z + h - top + .03)
    q = s.box(x + .06, z + h - .13, x + w - .06, z + h - .06); s.im[q] *= .6
    if sill: s.fill(x - .08, z - .09, x + w + .08, z, ph('concrete_wall_007', 140, 8, (176, 168, 152), .6, .3)); s.im[s.box(x - .08, z - .16, x + w + .08, z - .09)] *= .5
def flat_door(s, x, z, w, h, rgb, num, lit):
    """council front door: frame, wired-glass panel over, letterbox, number, scuffs"""
    s.dark(x - .1, z, x + w + .1, z + h + .1, .5, .07); s.fill(x - .07, z, x + w + .07, z + h + .07, (150, 144, 132)); s.fill(x, z, x + w, z + h, ph('worn_shutter' if 0 else 'Paper001', int(w * 130), int(h * 130), rgb, 1.0, .35)); lo = tuple(int(v * .5) for v in rgb); hi = tuple(min(255, int(v * 1.4) + 10) for v in rgb); b = s.fill
    b(x + .14, z + 1.12, x + w - .14, z + h - .16, (40, 38, 40)); g = np.ones((60, 50, 3), np.float32) * (np.array((.94, .70, .36)) if lit else np.array((.30, .31, .34))); g[::8] *= .6; g[:, ::8] *= .6; b(x + .17, z + 1.15, x + w - .17, z + h - .19, g, 1. if lit else 0.)
    for a, c, d_, e in ((.12, .16, w - .12, .19), (.12, .82, w - .12, .85)): b(x + a, z + c, x + d_, z + e, lo); b(x + a, z + c + .03, x + d_, z + e + .015, hi)
    b(x + .12, z + .16, x + .15, z + .85, lo); b(x + w - .15, z + .16, x + w - .12, z + .85, hi); b(x + w / 2 - .15, z + .96, x + w / 2 + .15, z + 1.02, (170, 160, 130)); b(x + w - .11, z + 1.02, x + w - .05, z + 1.12, (176, 168, 140)); s.text(x + w / 2, z + h - .09, str(num), 'arialbd.ttf', .13, (214, 206, 180)); s.dark(x, z, x + w, z + .12, .6, .04)
brick = lambda w, h, c, src='brick_wall_09': ph(src, w, h, c, 1.15, .4)
# --- council deck: concrete balcony fronts, front doors, kitchen and sitting-room windows, bulkhead lamps
P = 120; s = Wall(7.5, 5.4, P, stock(900, 648, P, (96, 64, 48), 14)); D_ = ((38, 74, 52), (150, 138, 118), (40, 66, 108), (118, 30, 28)); r = np.random.default_rng(3)
for f in (0, 1):
    z = f * 2.7; s.dark(0, z + 2.0, 7.5, z + 2.7, .55, .3)
    for h in (0, 1):
        o = h * 3.75; k = f * 2 + h; flat_door(s, o + .32, z + .32, .86, 2.02, D_[k], 14 + k * 2 + f * 20, k == 1); pvc(s, o + 1.5, z + 1.12, 1.55, 1.2, (.52,), k + (0, 1, 3, 2)[k], k in (1, 2), h, sill=False)
        s.fill(o + 1.24, z + 2.12, o + 1.42, z + 2.27, (255, 226, 160), 1.); s.fill(o + 3.35, z + .9, o + 3.6, z + 2.0, ph('Paper001', 30, 130, (116, 112, 104), 1, .4)); s.fill(o + 3.36, z + 1.5, o + 3.59, z + 1.52, (60, 58, 56))
    s.fill(0, z, 7.5, z + 1.02, ph('concrete_wall_007', 900, 122, (140, 130, 114), 1.0, .3)); [s.fill(a - .012, z, a + .012, z + 1.02, (64, 58, 52)) for a in (1.875, 3.75, 5.625)]; s.fill(0, z + .98, 7.5, z + 1.06, ph('concrete_wall_007', 900, 10, (176, 166, 146), .7, .3)); s.fill(0, z + 2.5, 7.5, z + 2.7, ph('concrete_wall_007', 900, 24, (112, 104, 94), .9, .3)); s.fill(0, z, 7.5, z + .05, (38, 34, 32)); s.im[s.box(0, z + 2.36, 7.5, z + 2.5)] *= .5
    for a in (.9, 4.9): s.fill(a, z + .16, a + .12, z + .26, (44, 40, 38)); s.dark(a, z + .02, a + .12, z + .16, .5, .03)
e = s.em.copy(); k = s.im.copy(); s.im = grime(s.im, 5, .3, 150); s.im = np.where(e[..., None] > 0, k, s.im); s.soot(6, .3); s.em = e; s.save('lit_deck', (512, 512))
# --- newer flats, 8 x 6 m: buff brick, wide sliding doors behind a steel balcony, tall windows with a grey panel
P = 110; s = Wall(8, 6, P, stock(880, 660, P, (150, 124, 92), 23)); G_ = (52, 54, 60)
def alu(s, x, z, w, h, n, u, lit, side, tr=None):
    s.dark(x - .06, z - .04, x + w + .06, z + h + .06, .5, .06); room(s, x, z, w, h, u, lit, side, 1.15, .1 if h > 1.7 else .72); [s.fill(x + w * i / n - .035, z, x + w * i / n + .035, z + h, G_, 0.) for i in range(n + 1)]; s.fill(x - .03, z, x + w + .03, z + .07, G_, 0.); s.fill(x - .03, z + h - .07, x + w + .03, z + h, G_, 0.); s.im[s.box(x + .04, z + h - .16, x + w - .04, z + h - .07)] *= .6
    if tr: s.fill(x, z + tr - .03, x + w, z + tr + .03, G_, 0.)
for f in (0, 1):
    z = f * 3.; L = ((1, 0, 0), (0, 0, 1))[f]; alu(s, .5, z + .28, 2.7, 2.2, 3, (1, 6)[f], L[0], 2); alu(s, 4.0, z + .28, 1.1, 2.2, 2, (4, 0)[f], L[1], 0); alu(s, 5.7, z + .28, 1.1, 2.2, 2, (2, 5)[f], L[2], 1)
    for x in (4.0, 5.7): s.fill(x, z + .28, x + 1.1, z + .85, ph('Paper001', 120, 62, (92, 96, 104), .8, .3), 0.); s.fill(x, z + .83, x + 1.1, z + .9, G_, 0.)
    bar = (96, 104, 114); s.fill(.3, z + .12, 3.4, z + .30, ph('Paper001', 340, 20, (84, 88, 96), .8, .3), 0.); s.dark(.3, z + .0, 3.4, z + .12, .5, .05); [s.fill(x, z + .3, x + .025, z + 1.22, bar, 0.) for x in np.arange(.32, 3.4, .11)]; s.fill(.28, z + 1.2, 3.42, z + 1.28, (128, 134, 142), 0.); s.fill(0, z + 2.82, 8, z + 3., ph('concrete_wall_007', 880, 20, (150, 142, 128), .8, .3)); s.im[s.box(0, z + 2.74, 8, z + 2.82)] *= .6
s.pipe(7.5, 0, 6, .1, (44, 44, 48)); e = s.em.copy(); k = s.im.copy(); s.im = grime(s.im, 9, .22, 150); s.im = np.where(e[..., None] > 0, k, s.im); s.em = e; s.save('lit_modern', (512, 384))
# --- the back of a building, 7.5 x 3.4 m: steel fire door, bulkhead lamp, gas-meter cupboard, louvre, barred window, old patch of paint
P = 130; s = Wall(7.5, 3.4, P, stock(975, 442, P, (112, 78, 54), 41)); s.fill(2.4, .0, 4.2, 1.1, ph('concrete_wall_007', 234, 143, (118, 104, 92), .9, .4)); m = noise(442, 975, 60, 8, 4); s.im = s.im * (1 - .22 * smooth(m, .55, .7))[..., None]
s.dark(.92, 0, 2.05, 2.3, .5, .07); s.fill(.95, 0, 2.02, 2.24, (92, 88, 84)); s.fill(1.02, 0, 1.95, 2.17, ph('rusty_painted_metal', 121, 282, (62, 84, 92), 1.1, .5)); [s.fill(a, b, c, d, (30, 34, 38)) for a, b, c, d in ((1.10, 1.05, 1.87, 1.08), (1.02, .02, 1.95, .05), (1.78, .98, 1.86, 1.2))]; s.fill(1.1, 1.09, 1.87, 1.115, (120, 134, 136)); s.fill(1.32, 1.5, 1.66, 1.68, (206, 200, 180)); s.text(1.49, 1.59, 'KEEP CLEAR', 'arialbd.ttf', .055, (150, 30, 26))
s.fill(1.18, 2.42, 1.8, 2.56, (60, 58, 58)); s.fill(1.21, 2.44, 1.77, 2.53, (255, 222, 150), 1.)
s.dark(3.12, .55, 3.98, 1.62, .55, .06); s.fill(3.18, .62, 3.92, 1.56, ph('Paper001', 96, 122, (150, 142, 124), 1.1, .4)); [s.fill(3.22, .68 + i * .1, 3.88, .70 + i * .1, (92, 86, 76)) for i in range(3)]; s.fill(3.80, 1.08, 3.86, 1.18, (50, 48, 46)); s.fill(3.3, 1.22, 3.62, 1.42, (200, 170, 40)); s.text(3.46, 1.32, 'GAS', 'arialbd.ttf', .12, (30, 28, 26)); s.fill(3.50, 0, 3.56, .62, (150, 130, 50))
s.dark(5.15, 2.0, 5.8, 2.62, .5, .05); s.fill(5.2, 2.05, 5.75, 2.57, (66, 64, 64)); [s.fill(5.23, 2.08 + i * .075, 5.72, 2.115 + i * .075, (112, 108, 102)) for i in range(6)]; s.dark(5.2, 1.2, 5.75, 2.05, .75, .1)
s.sash(4.35, 1.75, 2.75, .62, 3, panes=(2, 1), curtain=False); [s.fill(x, 1.72, x + .025, 2.78, (34, 32, 34)) for x in (4.42, 4.55, 4.68, 4.81, 4.92)]
s.pipe(6.42, 0, 3.4, .1); s.pipe(6.9, 1.9, 3.4, .06, (70, 66, 62)); s.fill(6.55, .25, 6.62, 3.4, (40, 38, 40)); e = s.em.copy(); s.soot(9, .4); s.em = e; s.save('lit_back', (512, 232))
# --- council blocks: windows stay where the first sheets had them, because city.py cuts narrow walls at those places
def council(name, base, seed, rooms, band=(150, 140, 124), frame_=(198, 194, 184)):
    P = 120; s = Wall(7.5, 5.4, P, base(900, 648)); r = np.random.default_rng(seed); s.im = s.im * (1 - .25 * smooth(noise(648, 900, 90, seed, 4), .55, .8))[..., None]
    for f in (0, 1):
        z = f * 2.7; s.fill(0, z + 2.34, 7.5, z + 2.56, ph('concrete_wall_007', 900, 26, band, .9, .3)); s.im[s.box(0, z + 2.26, 7.5, z + 2.34)] *= .55; s.im[s.box(0, z + 2.54, 7.5, z + 2.57)] *= .7
        for i, (x, w, zz, h, cols) in enumerate(((.60, 1.90, .57, 1.27, (.55, 1.22)), (3.16, .72, .57, 1.06, ()), (4.77, 1.88, .57, 1.27, (.62, 1.28)))):
            n, lit = rooms[f][i]; pvc(s, x, z + zz, w, h, cols, n, lit, (0, 2, 1)[i], frame_, top=.36 if cols else .4)
            if not cols: q = s.box(x + .06, z + zz + .06, x + w - .06, z + zz + h - .46); s.im[q] = cv2.GaussianBlur(s.im[q], (0, 0), 9) * 1.1 + .03                                # frosted bathroom glass
        if r.random() < .8: s.fill(4.02, z + 1.5, 4.24, z + 1.72, ph('Paper001', 30, 30, (150, 146, 136), .8, .3)); s.dark(4.02, z + .9, 4.24, z + 1.5, .8, .08)          # boiler flue
    s.pipe(7.22, 0, 5.4, .13); [s.fill(7.19, a, 7.38, a + .05, (54, 50, 50)) for a in (.7, 2.0, 3.4, 4.7)]; s.fill(6.93, .3, 6.97, 5.4, (52, 48, 48)); e = s.em.copy(); k = s.im.copy(); s.im = grime(s.im, seed + 3, .26, 150); s.im = np.where(e[..., None] > 0, k, s.im); s.soot(seed + 5, .35); s.em = e; s.save(name, (512, 512))
council('lit_council_a', lambda w, h: stock(w, h, 120, (118, 62, 44), 31), 11, (((0, 0), (5, 0), (4, 1)), ((1, 1), (3, 0), (6, 0))))
council('lit_council_b', lambda w, h: stock(w, h, 120, (114, 82, 54), 37), 12, (((2, 1), (3, 1), (5, 0)), ((7, 0), (1, 0), (0, 1))))
council('lit_council_w', lambda w, h: ph('concrete_wall_007', w, h, (168, 164, 152), 1.0, .3), 13, (((6, 0), (4, 0), (1, 1)), ((5, 1), (6, 1), (2, 0))), band=(140, 136, 126), frame_=(208, 206, 198))
# --- system-built block: concrete panels with sealed joints, a coloured pebbledash panel under each window
P = 120; s = Wall(7.5, 5.4, P, ph('concrete_wall_007', 900, 648, (124, 116, 112), 1.1, .3)); LIT_ = {(0, 1): 0, (1, 2): 5, (0, 2): None}
for f in (0, 1):
    z = f * 2.7
    for i in range(3):
        x = i * 2.5; w0, h0 = 1.72, 1.18; k = LIT_.get((f, i)); s.fill(x + .4, z + .2, x + 2.1, z + .8, ph('concrete_debris', 204, 72, ((84, 108, 124), (112, 110, 104))[f], 1.3, .35)); s.im[s.box(x + .4, z + .72, x + 2.1, z + .8)] *= .5; s.dark(x + .38, z + .17, x + 2.12, z + .2, .5, .02)
        pvc(s, x + .39, z + .9, w0, h0, ((.55,), (.62, 1.18), (1.15,))[i], k if k is not None else (3, 6, 4, 2, 7, 1)[f * 3 + i], k is not None, i, top=.34)
        s.fill(x - .02, z, x + .02, z + 2.7, (58, 54, 54)); s.im[s.box(x + .02, z, x + .05, z + 2.7)] *= 1.15
    s.fill(0, z + 2.66, 7.5, z + 2.7, (56, 52, 52)); s.fill(0, z + 2.63, 7.5, z + 2.66, (150, 142, 136)); [s.dark(a, z + 1.9, a + .05, z + 2.6, .7, .06) for a in (.2, 2.3, 4.9, 7.2)]
e = s.em.copy(); k = s.im.copy(); s.im = grime(s.im, 17, .28, 150); s.im = np.where(e[..., None] > 0, k, s.im); s.soot(19, .4); s.em = e; s.save('lit_panel', (512, 512))
