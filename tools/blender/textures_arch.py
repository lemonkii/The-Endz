"""Two more viaduct sheets: arches let to businesses, bricked up or shuttered. Interiors are modelled (render_arch.py), fronts cut from photos."""
import sys
from streetlib import *
def arch(name, seed, makers):
    s = Wall(18, 10.7, 72, stock(1296, 770, 72, (112, 70, 52), seed, src='brick_wall_09')); yy, xx = np.mgrid[:s.h, :s.w]; X_, Z_ = xx / 72, 10.7 - yy / 72
    for i, mk in enumerate(makers):
        cx = 4.5 + 9 * i; rad = 3.3; inside = lambda R_: ((np.hypot(X_ - cx, Z_ - 4.0) < R_) & (Z_ >= 4.0)) | ((np.abs(X_ - cx) < R_) & (Z_ < 4.0)); ring = inside(rad + .55) & ~inside(rad); q = ph('brick_wall_09', s.w, s.h, (134, 76, 54), 1.2, .5, .9); s.im[ring] = (q * (.8 + .35 * (np.floor(np.arctan2(Z_ - 4, X_ - cx) * 14) % 2))[..., None])[ring]
        v = Wall(18, 10.7, 72, np.zeros((s.h, s.w, 3), np.float32)); mk(v, cx); m = inside(rad); s.im[m] = v.im[m]; s.em[m] = v.em[m]; e = inside(rad) & ~inside(rad - .14); s.im[e] *= .4; s.em[e] = 0
    s.fill(0, 9.0, 18, 9.3, ph('concrete_wall_007', 600, 12, (138, 108, 88), .8, .3)); s.im[s.Z(9.0):s.Z(8.9)] *= .5; s.fill(0, 10.45, 18, 10.7, ph('concrete_wall_007', 600, 12, (146, 116, 96), .8, .3))
    e = s.em.copy(); k = s.im.copy(); s.soot(seed, .5, .1); s.im = grime(s.im, seed + 1, .4, 150); s.im = np.where(e[..., None] > 0, k, s.im); s.em = e; s.save(name, (1024, 608))
def unit(pic, sign, sub, bg, fg, frame):
    """a let arch: glazed doors in a steel frame, a painted board across the spring of the arch, the modelled room behind"""
    def mk(v, cx):
        im = cv2.imread(f'{HERE}/shop_raw/arch_{pic}.png')[..., ::-1].astype(np.float32) / 255; v.fill(cx - 3.3, 0, cx + 3.3, 7.3, np.clip(im * 1.25, 0, 1), 1.)
        st = lambda w, h: ph('painted_metal_shutter', max(4, w), max(4, h), frame, .6, .3)
        for x in (-3.3, -2.2, -1.1, 0, 1.1, 2.2, 3.3): v.fill(cx + x - .05, 0, cx + x + .05, 7.3, st(8, 526))
        for z, h in ((0, .22), (1.0, .07), (3.0, .1), (5.3, .07)): v.fill(cx - 3.3, z, cx + 3.3, z + h, st(475, 8))
        for x in (-.16, .1): v.fill(cx + x, 1.15, cx + x + .06, 1.75, (196, 190, 176))
        v.fill(cx - 3.3, 3.1, cx + 3.3, 4.05, ph('plywood', 475, 68, bg, .5, .25)); v.fill(cx - 3.3, 3.06, cx + 3.3, 3.1, (20, 18, 18)); v.text(cx, 3.66, sign, 'ROCKB.TTF', .50, fg); v.text(cx, 3.27, sub, 'ROCK.TTF', .20, fg)
        for x in (-2.4, 2.4): v.fill(cx + x - .09, 4.05, cx + x + .09, 4.16, (30, 30, 32)); v.fill(cx + x - .16, 3.98, cx + x + .16, 4.05, (255, 226, 170), 1.)
    return mk
def shutter(v, cx):
    v.fill(cx - 3.3, 0, cx + 3.3, 7.3, ph('concrete_wall_007', 475, 526, (118, 108, 102), 1., .3)); v.fill(cx - 2.6, 0, cx + 2.6, 4.3, ph('rusty_metal_shutter', 374, 310, (92, 96, 100), 1.3, .5, .9)); v.fill(cx - 2.7, 4.3, cx + 2.7, 4.75, ph('metal_plate', 389, 32, (70, 72, 76), .9, .3)); v.im[v.Z(4.3):v.Z(4.12)] *= .55
    for x in (-2.7, 2.6): v.fill(cx + x, 0, cx + x + .1, 4.3, (44, 44, 48))
    v.fill(cx - 1.5, 5.05, cx + 1.5, 5.75, ph('plywood', 216, 50, (206, 198, 176), .4, .2)); v.text(cx, 5.53, 'NO PARKING', 'ariblk.ttf', .30, (150, 30, 26)); v.text(cx, 5.22, 'ACCESS NEEDED, ALLEGEDLY', 'arialbd.ttf', .155, (40, 36, 34)); scrawl(v, cx - .7, 1.7, 'bosh', .8, (176, 60, 52), 'segoepr.ttf', .6)
def bricked(v, cx):
    v.im[:] = stock(v.w, v.h, 72, (96, 72, 56), 88, 1.2, 'brick_wall_11'); v.fill(cx - .55, 0, cx + .55, 2.3, ph('rusty_painted_metal', 79, 165, (62, 84, 80), 1.1, .5)); v.fill(cx - .62, 2.3, cx + .62, 2.5, ph('concrete_wall_007', 89, 14, (140, 130, 118), .8, .3)); v.fill(cx - .22, 2.62, cx + .22, 2.78, (255, 214, 140), 1.); v.im[v.box(cx - .55, 0, cx + .55, .1)] *= .6
    for x in (-2.1, 1.1): v.fill(cx + x, 3.6, cx + x + 1., 4.7, ph('metal_plate', 72, 79, (58, 60, 64), 1.1, .3)); v.fill(cx + x - .06, 3.5, cx + x + 1.06, 3.6, ph('concrete_wall_007', 80, 8, (150, 140, 126), .8, .3))
    v.fill(cx + .8, 1.3, cx + 1.2, 1.75, (222, 196, 60)); v.text(cx + 1., 1.55, '!', 'ariblk.ttf', .36, (20, 18, 16))
arch('lit_viaduct2', 43, (unit('motors', 'BIG END MOTORS', 'MOT, TYRES & SUCKING OF TEETH', (28, 58, 104), (232, 226, 206), (34, 40, 52)), shutter))
arch('lit_viaduct3', 47, (bricked, unit('brewery', 'FLAT & WARM', 'BREWING CO.  EST. LAST TUESDAY', (38, 62, 48), (226, 200, 132), (26, 28, 28))))
a = np.hstack([cv2.imread(f'{HERE}/tex/lit_viaduct{i}.png')[..., :3] for i in (2, 3)]); cv2.imwrite(sys.argv[1], a) if len(sys.argv) > 1 else None
