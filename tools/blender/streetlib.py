"""painters shared by the street textures. In sheets named lit_* the alpha channel marks what glows (0 = lit window or sign, 1 = ordinary surface)."""
from peoplelib import ph, D, F, X, folds
from texlib import *
import math
def tile(im, k=.16):          # make a sheet repeat without a visible join: fade its edges into a half-shifted copy
    for ax in (0, 1):
        n = im.shape[ax]; t = np.abs(np.arange(n) - n / 2 + .5) / (n / 2); m = np.clip((1 - t) / k, 0, 1); m = (m * m * (3 - 2 * m)).reshape((-1, 1, 1) if ax == 0 else (1, -1, 1)); im = im * m + np.roll(im, n // 2, ax) * (1 - m)
    return im.astype(np.float32)
def stock(w, h, ppm, rgb=(128, 100, 66), seed=1, con=1.25, src='brick_wall_11', blot=1.):
    """London stock brick: courses 75 mm high"""
    span = dict(brick_wall_11=2.9, brick_wall_07=1.55, brick_wall_09=2.2, brick_wall_02=1.75)[src]; q = crop(photo(src), 0, 0, w / ppm / span, h / ppm / span, w, h); q = tint(q, rgb, con, .55)
    q = q * (1 + (noise(h, w, int(1.3 * ppm), seed) - .5) * .75 * blot)[..., None]; q = over(q, np.array(rgb) / 255 * (.34, .30, .30), smooth(noise(h, w, int(1.6 * ppm), seed + 3, 5), .5, .9) * .34 * blot); return over(q, (.62, .50, .34), smooth(noise(h, w, int(.22 * ppm), seed + 5, 2), .66, .8) * .3)
class Wall:
    def __init__(s, wm, hm, ppm, base): s.p = ppm; s.W, s.H = wm, hm; s.w, s.h = int(wm * ppm), int(hm * ppm); s.im = base if base.shape[:2] == (s.h, s.w) else cv2.resize(base, (s.w, s.h)); s.em = np.zeros((s.h, s.w), np.float32)
    def X(s, x): return int(round(x * s.p))
    def Z(s, z): return int(round((s.H - z) * s.p))
    def box(s, x0, z0, x1, z1): return slice(max(0, s.Z(z1)), max(0, s.Z(z0))), slice(max(0, s.X(x0)), max(0, s.X(x1)))
    def fill(s, x0, z0, x1, z1, im, glow=0.):
        r = s.box(x0, z0, x1, z1); hh, ww = s.im[r].shape[:2]
        if hh < 1 or ww < 1: return
        s.im[r] = cv2.resize(im.astype(np.float32), (ww, hh), interpolation=cv2.INTER_AREA) if isinstance(im, np.ndarray) and im.ndim == 3 else np.array(im, np.float32) / 255; s.em[r] = glow
    def dark(s, x0, z0, x1, z1, k, blur=.05): m = np.zeros((s.h, s.w), np.float32); m[s.box(x0, z0, x1, z1)] = 1; m = cv2.GaussianBlur(m, (0, 0), max(.6, blur * s.p)); s.im = mul(s.im, m, k)
    def draw(s, fn): p, d = D(s.im); fn(d); s.im = arr(p)
    def sash(s, x, z0, z1, w, seed=0, lit=None, panes=(3, 2), frame=(196, 188, 172), lintel=None, sill=(150, 138, 118), curtain=True, sw=.06):
        """sliding sash window: reveal, two sashes, glazing bars, curtains. lit = glow colour or None"""
        r = np.random.default_rng(seed); p = s.p; s.dark(x - .05, z0 - .06, x + w + .05, z1 + .05, .5, .06)
        if lintel: s.fill(x - .13, z1 + .02, x + w + .13, z1 + .24, ph('concrete_wall_007', 64, 16, lintel, .8, .3))
        ww, hh = max(8, s.X(w)), max(8, int((z1 - z0) * p)); yy, xx = np.mgrid[:hh, :ww] / np.array([hh, ww])[:, None, None]
        if lit is not None:
            g = np.ones((hh, ww, 3), np.float32) * np.array(lit) / 255 * (1.12 - .45 * yy)[..., None]; c = (.80 + .20 * np.sin(xx * r.uniform(26, 40) + r.uniform(0, 6)))[..., None]; side_ = np.clip((np.abs(xx - .5) - r.uniform(.12, .5)) / .1, 0, 1)[..., None]; g = g * (1 - side_ * .45) * (c * .5 + .5)
        else:
            g = np.ones((hh, ww, 3), np.float32) * np.array((62, 58, 68)) / 255 * (1.4 - .7 * yy)[..., None]
            if curtain and r.random() < .75: c = (.75 + .25 * np.sin(xx * r.uniform(30, 44)))[..., None] * np.array((112, 102, 104)) / 255 * (1.1 - .4 * yy)[..., None]; m = np.clip((np.abs(xx - .5) - r.uniform(0, .3)) / .05, 0, 1)[..., None]; g = g * (1 - m * .8) + c * m * .8
        s.fill(x, z0, x + w, z1, g, 1. if lit is not None else 0.); f = tuple(int(v * (.62 if lit is not None else 1)) for v in frame); t = max(1, int(sw * p)); b = max(1, int(.022 * p)); em = s.em
        x0, x1, y0, y1 = s.X(x), s.X(x + w), s.Z(z1), s.Z(z0); ym = (y0 + y1) // 2; bars = [(x0, y0, x1, y0 + t), (x0, y1 - t, x1, y1), (x0, y0, x0 + t, y1), (x1 - t, y0, x1, y1), (x0, ym - t // 2, x1, ym + t // 2 + 1)]
        for i in range(1, panes[0]): a = x0 + (x1 - x0) * i // panes[0]; bars.append((a, y0, a + b, y1))
        for k in range(2):
            for i in range(1, panes[1]): a = (y0 if not k else ym) + (ym - y0) * i // panes[1]; bars.append((x0, a, x1, a + b))
        for a, c, e, g_ in bars: s.im[c:g_, a:e] = np.array(f) / 255; em[c:g_, a:e] = 0
        s.im[y0 + t:y0 + t + max(1, int(.05 * p)), x0 + t:x1 - t] *= .55
        if sill: s.fill(x - .07, z0 - .10, x + w + .07, z0, ph('concrete_wall_007', 64, 8, sill, .6, .3)); s.im[s.Z(z0 - .10):s.Z(z0 - .15), s.X(x - .07):s.X(x + w + .07)] *= .45
    def door(s, x, w, z1, rgb, seed=0, fan=None, number=None):
        s.dark(x - .08, 0, x + w + .08, z1 + .1, .5, .07); s.fill(x - .09, 0, x + w + .09, z1 + .09, (178, 166, 146)); q = ph('Paper001', 90, 210, rgb, .8, .3); p, d = D(q); dk, lt = tuple(int(v * .45) for v in rgb), tuple(min(255, int(v * 1.35) + 8) for v in rgb)
        for a, b, c, e in ((12, 18, 40, 86), (50, 18, 78, 86), (12, 104, 40, 192), (50, 104, 78, 192)): d.rectangle((a, b, c, e), outline=dk, width=3); d.line((a + 3, e - 2, c - 2, e - 2, c - 2, b + 3), fill=lt, width=2)
        d.rectangle((38, 94, 52, 99), fill=(190, 170, 110)); d.ellipse((76, 98, 84, 106), fill=(200, 176, 110)); top = z1 - (.32 if fan else 0); s.fill(x, 0, x + w, top, arr(p))
        if fan: s.fill(x, top + .03, x + w, z1, fan, 1.)
    def pipe(s, x, z0, z1, w=.09, rgb=(30, 28, 32)): a = s.X(x); ww = max(2, s.X(w)); r = (slice(s.Z(z1), s.Z(z0)), slice(a, a + ww)); s.im[r] = (np.array(rgb) / 255 * (np.linspace(.6, 1.5, ww))[None, :, None]); s.em[r] = 0; s.im[r[0], a + ww:a + ww * 2] *= .55
    def text(s, x, z, t, font, size, fill, anchor='mm', glow=False):
        a = s.im.copy(); s.draw(lambda d: d.text((x * s.p, (s.H - z) * s.p), t, font=F(font, max(4, int(size * s.p))), fill=fill, anchor=anchor))
        if glow: s.em[np.abs(s.im - a).sum(2) > .06] = 1
    def soot(s, seed, k=.35, top=.0): s.im = drips(s.im, seed, 26, k, top, (.10, .08, .07)); y = np.arange(s.h) / s.h; s.im = s.im * (1 - .30 * smooth(y, .9, 1))[:, None, None]
    def save(s, name, size): finish(np.clip(s.im, 0, 1), name, size, sharpen=.06, alpha=1 - s.em)
YEL = [(246, 178, 60), (240, 164, 46), (252, 196, 92), (232, 150, 44)]
def frontage(w, stall, frame, seed, goods_fn=None, door=None, warm=(214, 170, 96), sign=None, text=None, tcol=(230, 226, 214), font='arialbd.ttf', size=.42, sub=None, bars=3, H=3.4, awn=None, ppm=150, dim=1., lights=True):
    """a shopfront 'w' metres wide and 3.4 high: pilasters, stall riser, glazing with a lit interior, door, fascia"""
    s = Wall(w, H, ppm, ph('Paper001', int(w * ppm), int(H * ppm), frame, 1.2, .4)); r = np.random.default_rng(seed); g0, g1 = .25, w - .25
    if door: dx = door; a, b = (g0, dx - .08) if dx > w / 2 else (dx + 1.0, g1)
    else: a, b = g0, g1
    ww, hh = int((b - a) * ppm), int(1.85 * ppm); inn = goods_fn(ww, hh, r) if goods_fn else np.ones((hh, ww, 3), np.float32) * np.array(warm) / 255; yy = np.linspace(1.12, .62, hh)[:, None, None]; s.fill(a, .55, b, 2.4, np.clip(inn * yy * dim, 0, 1), 1.); s.fill(a, .08, b, .5, ph('Paper001', 64, 32, stall, 1, .4))
    def bar(x0, z0, x1, z1, c=tuple(int(v * .7) for v in frame)): s.fill(x0, z0, x1, z1, c)
    for i in range(bars + 1): x = a + (b - a) * i / bars; bar(x - .03, .5, x + .03, 2.45)
    bar(a, .5, b, .57); bar(a, 2.38, b, 2.46)
    if door: s.fill(dx, .06, dx + .92, 2.4, np.ones((8, 8, 3), np.float32) * np.array(warm) / 255 * .55 * dim, 1.); [bar(*q) for q in ((dx - .02, .05, dx + .10, 2.45), (dx + .82, .05, dx + .94, 2.45), (dx, .05, dx + .92, .35), (dx, 2.05, dx + .92, 2.13), (dx, 1.0, dx + .92, 1.05))]
    s.fill(0, 2.62, w, 3.22, ph('Paper001', 128, 32, sign or frame, .7, .3)); s.im[s.Z(2.62):s.Z(2.5)] *= .5; s.im[s.Z(3.24):s.Z(3.18)] *= 1.35
    if text: s.text(w / 2, 2.94 + (.09 if sub else 0), text, font, size, tcol)
    if sub: s.text(w / 2, 2.72, sub, 'arial.ttf', .15, tcol)
    for x in (0, w - .2): s.fill(x, 0, x + .2, 3.4, ph('Paper001', 16, 128, tuple(int(v * .85) for v in frame), 1.2, .3)); s.im[:, s.X(x + .19):s.X(x + .21)] *= .5
    s.im = grime(s.im, seed); return s
def grime(im, seed, k=.3, cell=90, col=(.08, .06, .05)): h, w = im.shape[:2]; return over(im, col, smooth(noise(h, w, cell, seed, 5), .48, .85) * k)
def posters(w, h, r):
    q = np.ones((h, w, 3), np.float32) * (.70, .50, .27); p, d = D(q); C = [(44, 40, 46), (150, 46, 36), (206, 190, 150), (56, 84, 104), (186, 120, 44), (92, 70, 92), (28, 30, 36), (216, 206, 186), (70, 96, 70)]
    for j in range(4):
        x = 4
        while x < w - 10:
            a = int(r.uniform(.10, .15) * h * 1.5); b = int(a * r.uniform(1.0, 1.35)); y = int(j * h * .25 + r.uniform(2, 9)); c = C[r.integers(0, 9)]; e = C[r.integers(0, 9)]; d.rectangle((x, y, x + a, y + b), fill=c, outline=(24, 20, 20)); k = r.integers(0, 4)
            if k == 0: d.ellipse((x + a * .2, y + b * .25, x + a * .8, y + b * .75), fill=e)
            elif k == 1: d.rectangle((x + a * .15, y + b * .55, x + a * .85, y + b * .9), fill=e)
            elif k == 2: d.polygon([(x + a * .1, y + b * .9), (x + a * .5, y + b * .2), (x + a * .9, y + b * .9)], fill=e)
            else: [d.line((x + 4, y + t, x + a - 4, y + t), fill=e, width=3) for t in range(8, b - 4, 9)]
            x += a + int(r.uniform(3, 12))
    return arr(p)
def shelves(w, h, r, pal=((190, 90, 50), (210, 170, 70), (90, 120, 80), (200, 196, 180), (70, 90, 130)), rows=5, bg=(.62, .47, .24)):
    q = np.ones((h, w, 3), np.float32) * bg; p, d = D(q); rh = h / rows
    for j in range(rows):
        x = 0; y1 = int((j + 1) * rh - 6)
        while x < w: a = r.uniform(.12, .4) * rh; b = r.uniform(.45, .85) * rh; m = r.uniform(.6, 1.1); d.rectangle((x, y1 - b, x + a, y1), fill=tuple(int(min(255, v * m)) for v in pal[r.integers(0, len(pal))]), outline=(40, 30, 22)); x += a + r.uniform(1, 4)
        d.rectangle((0, y1, w, y1 + 5), fill=(70, 52, 34))
    return arr(p)
def boxes(w, h, r):
    """cash and carry: big cartons, tins and bottles"""
    q = np.ones((h, w, 3), np.float32) * (.60, .55, .42); p, d = D(q); rh = h / 4; P = ((196, 60, 44), (232, 196, 70), (60, 110, 160), (226, 220, 206), (80, 140, 80), (170, 120, 70))
    for j in range(4):
        x = 2; y1 = int((j + 1) * rh - 5); k = j % 2
        while x < w:
            c = P[r.integers(0, 6)]; a = rh * (r.uniform(.5, 1.0) if k else .20); b = rh * (r.uniform(.5, .8) if k else r.uniform(.5, .72)); n = 1 if k else int(r.integers(4, 9))
            for i in range(n): X = x + i * (a + 1); d.rectangle((X, y1 - b, X + a, y1), fill=c, outline=(50, 36, 26)); d.rectangle((X + a * .2, y1 - b * .7, X + a * .8, y1 - b * .35), fill=tuple(int(v * .45 + 130) for v in c))
            x += n * (a + 1) + 4
        d.rectangle((0, y1, w, y1 + 5), fill=(74, 66, 60))
    return arr(p)
def sacks(w, h, r):
    """grocer: jars above, open sacks and crates of veg below"""
    q = np.ones((h, w, 3), np.float32) * (.66, .46, .22); p, d = D(q); P = ((214, 120, 34), (196, 160, 60), (150, 50, 34), (110, 90, 44), (226, 206, 150))
    for j in range(3):
        y1 = int(h * (.19 + .19 * j)); x = 3
        while x < w: a = h * r.uniform(.05, .08); d.rounded_rectangle((x, y1 - h * .13, x + a, y1), 3, fill=P[r.integers(0, 5)], outline=(60, 40, 24)); d.rectangle((x, y1 - h * .145, x + a, y1 - h * .12), fill=(200, 60, 40)); x += a + 3
        d.rectangle((0, y1, w, y1 + 4), fill=(80, 54, 32))
    x = 0; V = ((210, 60, 40), (90, 140, 50), (226, 150, 40), (230, 206, 90), (120, 60, 110))
    while x < w:
        a = h * .30; d.rectangle((x, h * .74, x + a, h), fill=(120, 86, 50), outline=(50, 34, 20)); c = V[r.integers(0, 5)]
        for _ in range(26): X, Y = x + r.uniform(.05, .85) * a, h * r.uniform(.64, .74); d.ellipse((X, Y, X + a * .17, Y + a * .17), fill=tuple(int(v * r.uniform(.7, 1.1)) for v in c))
        x += a + 4
    return arr(p)
def rail(w, h, r):
    """tailor: a rail of jackets and shirts, a dummy in the middle"""
    q = np.ones((h, w, 3), np.float32) * (.70, .58, .40); p, d = D(q); d.rectangle((0, h * .20, w, h * .22), fill=(60, 50, 50)); x = 4; P = ((44, 46, 70), (120, 40, 50), (200, 190, 180), (70, 90, 70), (150, 120, 80), (90, 80, 110))
    while x < w: c = P[r.integers(0, 6)]; a = h * r.uniform(.10, .16); b = h * r.uniform(.40, .60); d.polygon([(x + a * .5, h * .22), (x + a, h * .30), (x + a * .95, h * .22 + b), (x + a * .05, h * .22 + b), (x, h * .30)], fill=c, outline=(36, 28, 30)); x += a * .8
    d.rectangle((0, h * .88, w, h), fill=(96, 70, 50)); return arr(p)
def throwup(s, x, z, t, size, fill, edge, glow, font='COOPBL.TTF', seed=1, tilt=0):
    """bubble-letter piece painted straight on the brick"""
    n = 1024; p = Image.new('L', (n, n), 0); d = ImageDraw.Draw(p); f = F(font, 300); x_ = 40; L = []; r = np.random.default_rng(seed)
    for ch in t: L.append((ch, x_, int(r.uniform(-34, 34)))); x_ += int(d.textlength(ch, font=f) * .86)
    def layer(st):
        p = Image.new('L', (x_ + 120, 560), 0); d = ImageDraw.Draw(p); [d.text((a + 30, 250 + b), c, font=f, fill=255, stroke_width=st, anchor='lm') for c, a, b in L]; return np.asarray(p).astype(np.float32) / 255
    A, B, C = layer(46), layer(26), layer(12); k = size * s.p / 330; rs = lambda m: cv2.resize(m, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); A, B, C = map(rs, (A, B, C)); hh, ww = A.shape; y0, x0 = s.Z(z) - hh // 2, s.X(x) - ww // 2; ys, xs = slice(max(0, y0), min(s.h, y0 + hh)), slice(max(0, x0), min(s.w, x0 + ww)); cut = lambda m: m[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0, None]
    a = s.im[ys, xs]; h, w = a.shape[:2]; lum = a.mean(2); shade = np.clip(lum / np.maximum(cv2.GaussianBlur(lum, (0, 0), max(4, s.p * .3)), .02), .5, 1.5)[..., None]; A, B, C = (cv2.GaussianBlur(cut(m)[..., 0], (0, 0), max(.8, s.p * .012)) for m in (A, B, C))      # sprayed: soft edge, the wall's own relief shows through
    A = cv2.GaussianBlur(A, (0, 0), max(1, s.p * .05)) * .55; n1, n2 = noise(h, w, max(10, s.p * .9), seed, 4, (2, .6)), noise(h, w, max(4, s.p * .14), seed + 7, 3, (3, .5)); worn = np.clip(.55 + .7 * n1, 0, .95) * (1 - .55 * smooth(n2, .62, .8))
    for _ in range(int(3 + len(t) * 2)):                                                                          # runs of paint under the outline
        xx = int(r.uniform(w * .08, w * .92)); on = np.where(B[:, xx] > .5)[0]
        if len(on): y = on[-1]; q = B[y:y + int(s.p * r.uniform(.12, .55)), xx:xx + max(1, int(s.p * .02))]; q[:] = np.maximum(q, np.linspace(.85, .1, len(q))[:, None])
    tone = np.linspace(1.18, .74, h)[:, None] * (.86 + .28 * n1); hi = np.clip(C - np.roll(np.roll(C, int(max(1, s.p * .035)), 0), int(max(1, s.p * .035)), 1), 0, 1) * .5
    for m, c, tt in ((A, glow, 1.), (B, edge, 1.), (C, fill, tone)): m = (m * worn)[..., None]; a = a * (1 - m) + np.array(c, np.float32) / 255 * (tt[..., None] if isinstance(tt, np.ndarray) else tt) * shade * m
    a = np.clip(a + (hi * worn)[..., None] * .5, 0, 1)
    s.im[ys, xs] = a
def scrawl(s, x, z, t, size, col, font='segoesc.ttf', k=.8): a = s.im.copy(); s.text(x, z, t, font, size, col); s.im = a * (1 - k) + s.im * k
