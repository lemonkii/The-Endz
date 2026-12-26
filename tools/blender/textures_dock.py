"""Riverside sheds and roadside flats, remade: real window frames, shutters and doors cut from photos. Run after textures_r.py, which still writes the old plain ones."""
import sys
from streetlib import *
def steel(s, x, z0, w, h, nx, nz, seed, lit=None):
    """a steel factory window: small panes, some lit, some dirty, a soldier course over it and a stone sill"""
    r = np.random.default_rng(seed); s.dark(x - .08, z0 - .06, x + w + .08, z0 + h + .08, .5, .07); s.fill(x - .12, z0 + h, x + w + .12, z0 + h + .24, ph('brick_wall_09', 200, 20, (120, 66, 48), 1.2, .5, .4)); pw_, ph_ = w / nx, h / nz
    for i in range(nx):
        for j in range(nz):
            a, b = max(3, int(pw_ * s.p)), max(3, int(ph_ * s.p)); y = np.linspace(1, .72, b)[:, None, None]
            if lit is not None: k = (.62 + .38 * (j + 1) / nz) * r.uniform(.86, 1.06); q = np.ones((b, a, 3), np.float32) * np.array(lit) / 255 * k * y; g = 1. if r.random() > .06 else 0.
            else: q = np.ones((b, a, 3), np.float32) * np.array((52, 56, 66)) / 255 * r.uniform(.55, 1.35) * (1.7 - y); g = 0.
            if g == 0 and lit is not None: q = np.ones((b, a, 3), np.float32) * .16
            s.fill(x + i * pw_, z0 + j * ph_, x + (i + 1) * pw_, z0 + (j + 1) * ph_, q, g)
    bar = lambda a, b, c, d: s.fill(a, b, c, d, (46, 50, 50), 0.)
    for i in range(nx + 1): t = .035 if i % 3 else .06; bar(x + i * pw_ - t / 2, z0, x + i * pw_ + t / 2, z0 + h)
    for j in range(nz + 1): bar(x, z0 + j * ph_ - .018, x + w, z0 + j * ph_ + .018)
    s.fill(x - .14, z0 - .14, x + w + .14, z0, ph('concrete_wall_007', 200, 12, (148, 136, 118), .7, .3)); s.dark(x - .1, z0 - .24, x + w + .1, z0 - .14, .45, .03)
def roller(s, x, w, h, rgb, sign=None):
    s.dark(x - .1, 0, x + w + .1, h + .5, .5, .08); s.fill(x, 0, x + w, h, ph('rusty_metal_shutter', int(w * s.p), int(h * s.p), rgb, 1.2, .5, .9)); s.fill(x - .08, h, x + w + .08, h + .38, ph('metal_plate', int(w * s.p), 24, (62, 64, 68), .6, .3)); s.im[s.Z(h):s.Z(h - .16), s.X(x):s.X(x + w)] *= .5
    for a in (x - .1, x + w): s.fill(a, 0, a + .1, h, (40, 42, 44))
    if sign: s.fill(x + .3, h + .62, x + w - .3, h + 1.22, ph('plywood', 200, 40, (34, 54, 66), .4, .2)); s.text(x + w / 2, h + .92, sign, 'ROCKB.TTF', .34, (222, 212, 186))
P = 64; s = Wall(30, 9, P, stock(30 * P, 9 * P, P, (112, 70, 52), 77, 1.2, 'brick_wall_09', .5)); WARM_ = (250, 200, 116)
for i in range(6): steel(s, 1.35 + i * 4.75, 5.05, 2.9, 1.9, 6, 4, 20 + i, WARM_ if i in (1, 4) else None)
roller(s, 1.2, 3.8, 3.5, (84, 104, 110), 'UNIT 4'); steel(s, 6.6, 1.2, 4.4, 2.1, 9, 4, 31, (252, 212, 140)); s.door(12.1, 1.05, 2.25, (58, 84, 72), 3); s.fill(12.2, 2.5, 13.05, 2.66, (255, 222, 160), 1.)
steel(s, 14.6, 1.2, 4.4, 2.1, 9, 4, 33); roller(s, 20.2, 3.8, 3.5, (112, 74, 58), 'BOATS & BITS'); steel(s, 25.1, 1.2, 3.7, 2.1, 7, 4, 35, (246, 190, 100))
for x in (.35, 13.95, 29.4): s.pipe(x, 0, 8.5)
s.fill(0, 8.5, 30, 8.72, ph('concrete_wall_007', 1200, 12, (138, 122, 104), .8, .3)); s.dark(0, 8.32, 30, 8.5, .45, .04); s.fill(0, 8.72, 30, 9, ph('metal_plate', 1200, 14, (70, 68, 68), .5, .3)); e = s.em.copy(); k = s.im.copy(); s.soot(4, .4); s.im = np.where(e[..., None] > 0, k, s.im); s.save('lit_shed', (1024, 308))
P = 56; s = Wall(20, 11, P, ph('concrete_wall_007', 20 * P, 11 * P, (134, 118, 100), 1.0, .3)); r = np.random.default_rng(3)
for f in range(3):
    z = 1.05 + f * 3.4
    s.fill(0, 3.72 + f * 3.4, 20, 4.12 + f * 3.4, ph('concrete_wall_007', 1000, 24, (120, 108, 92), .9, .3)); s.dark(0, 3.6 + f * 3.4, 20, 3.72 + f * 3.4, .5, .04)
    for i in range(6):
        x = .85 + i * 3.2
        if f == 0 and i == 2: continue
        l = YEL[(i + f) % 4] if (i + f * 2) % 5 == 0 else None; s.sash(x, z, z + 1.65, 1.9, 60 + i + f * 7, lit=l, panes=(3, 1), frame=(206, 204, 198), sill=(150, 144, 132))
        if i % 2 == 0: s.fill(x + 2.12, z - .1, x + 2.9, z + 1.75, ph('blue_metal_plate', 50, 100, (70, 92, 108), .7, .4)) if f else None
s.door(7.9, 1.05, 2.25, (92, 44, 38), 5); s.fill(8.0, 2.5, 8.85, 2.66, (255, 222, 160), 1.); [s.fill(7.2 + k * 2.1, .9, 7.6 + k * 2.1, 1.5, ph('metal_plate', 24, 36, (120, 122, 124), .5, .2)) for k in (0,)]
for x in (.3, 13.15): s.pipe(x, 0, 11, .1, (60, 58, 56))
e = s.em.copy(); k = s.im.copy(); s.soot(5, .4); s.im = np.where(e[..., None] > 0, k, s.im); s.save('lit_flats', (720, 396))
if len(sys.argv) > 1: a, b = (cv2.imread(f'{HERE}/tex/{n}.png')[..., :3] for n in ('lit_shed', 'lit_flats')); cv2.imwrite(sys.argv[1], np.vstack([a, b]))
