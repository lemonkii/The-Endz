from texlib import *
import sys
F = lambda n, s: ImageFont.truetype(FONTS + n, s)
X = lambda n: n + ('_Color' if n[0].isupper() else '')
def ph(n, w, h, rgb, con=1.2, sat=.5, x=0, y=0, s=1.0, t=None): return tint(crop(photo(X(n)), x, y, s, (t or s * h / w), w, h), rgb, con, sat)
def tile(im, k=.16):          # make a sheet repeat without a visible join: fade its edges into a half-shifted copy
    for ax in (0, 1):
        n = im.shape[ax]; t = np.abs(np.arange(n) - n / 2 + .5) / (n / 2); m = np.clip((1 - t) / k, 0, 1); m = (m * m * (3 - 2 * m)).reshape((-1, 1, 1) if ax == 0 else (1, -1, 1)); im = im * m + np.roll(im, n // 2, ax) * (1 - m)
    return im.astype(np.float32)
def D(im): p = pil(im); return p, ImageDraw.Draw(p)
def refl(k, w, h, x0, y0, x1, y1, rgb, con, blk=6, sat=.25):
    im = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), 'own', f'refl_{k}.png'))[y0:y1, x0:x1, ::-1].astype(np.float32) / 255; im = cv2.resize(cv2.resize(im, (w // blk, h // blk), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_NEAREST); return tint(im, rgb, con, sat)
W, H, PX = 1440, 672, 192   # default sheet: one 7.5 x 3.5 m shopfront
def grime(im, seed, k=.3, cell=120, col=(.10, .08, .06)): h, w = im.shape[:2]; return over(im, col, smooth(noise(h, w, cell, seed, 5), .45, .85) * k)
def lit(im, top=1.0, bot=.7): h = im.shape[0]; return np.clip(im * np.linspace(top, bot, h)[:, None, None], 0, 1)
def goods(w, h, rows, seed, pal, bg=(20, 18, 14), shelf=(120, 118, 110), fill=.93, lo=.45, hi=.95):
    """shelves of small boxed products, cut from photos and tinted: reads as stock at PS2 size"""
    r = np.random.default_rng(seed); base = ph('Cardboard004', w, h, bg, .5, .2); src = [ph('Paper001', w, h, c, 2.5, .3) for c in pal]; rh = h / rows
    for i in range(rows):
        y1 = int((i + 1) * rh - rh * .09); x = r.uniform(0, 6)
        while x < w - 4:
            bw = r.uniform(.18, .62) * rh; bh = r.uniform(lo, hi) * rh * .86
            if r.random() < fill:
                k = r.integers(0, len(pal)); a, b, c, d = int(x), int(min(w, x + bw)), int(y1 - bh), y1; m = r.uniform(.45, 1.1); base[c:d, a:b] = src[k][c:d, a:b] * m
                e = c + int((d - c) * r.uniform(.2, .6)); f = min(d, e + max(2, int((d - c) * r.uniform(.12, .35)))); base[e:f, a + 1:b - 1] = src[r.integers(0, len(pal))][e:f, a + 1:b - 1] * m
                base[c:d, max(a, b - 2):b] *= .45; base[c:c + 2, a:b] = np.clip(base[c:c + 2, a:b] * 1.4, 0, 1)
            x += bw + r.uniform(1, 4)
        base[y1:y1 + max(3, int(rh * .08))] = np.array(shelf) / 255 * .8
    return base
def label(w, h, bg, lines, src='Paper001', con=1):
    p, d = D(ph(src, w, h, bg, con, .2)); [d.text((x * w, y * h), t, font=F(f, int(s * h)), fill=c, anchor=a) for t, x, y, f, s, c, a in lines]; return arr(p)
def put(c, im, x, y): h, w = im.shape[:2]; c[y:y + h, x:x + w] = im; return c
def fit(im, w, h): return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)

