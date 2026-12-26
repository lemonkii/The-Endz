"""Texture helpers that follow the tutorial's workflow: photo base -> crop/rip -> tint -> grime and painted parts
-> shrink with nearest-style sampling, sharpen 0.10, 256-colour median-cut palette (no dither)."""
import cv2, numpy as np, os, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/src_textures/'; OUT = HERE + '/tex/'
os.makedirs(OUT, exist_ok=True)
FONTS = 'C:/Windows/Fonts/'

def photo(name, ext='jpg'): return cv2.imread(f'{SRC}{name}.{ext}')[:, :, ::-1].astype(np.float32) / 255
def crop(im, x, y, w, h, W, H):
    """x,y,w,h as fractions of the photo (wraps), resized to W x H"""
    n, m = im.shape[:2]; ys = (np.arange(int(y*n), int((y+h)*n)) % n); xs = (np.arange(int(x*m), int((x+w)*m)) % m)
    return cv2.resize(im[ys][:, xs], (W, H), interpolation=cv2.INTER_AREA)
def tint(im, rgb, contrast=1.0, sat=0.4):
    """keep the photo's detail, move its average to rgb (0-255)"""
    g = im.mean(2, keepdims=True); d = (g + (im - g) * sat); d = d / np.maximum(d.mean((0, 1)), 1e-3)
    return np.clip(np.array(rgb, np.float32) / 255 * (1 + (d - 1) * contrast), 0, 1)
def noise(h, w, cell, seed, octs=4, stretch=(1, 1)):
    """smooth 0-1 mask noise, only ever used to place grime"""
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1; t = 0
    for k in range(octs):
        c = cell / 2**k; n = r.random((max(2, int(h / (c * stretch[1])) + 2), max(2, int(w / (c * stretch[0])) + 2))).astype(np.float32)
        o += a * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .5
    return np.clip(o / t, 0, 1)
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def over(base, top, m):
    m = m[..., None] if m.ndim == 2 else m; return base * (1 - m) + np.asarray(top, np.float32) * m
def mul(base, m, k): return base * (1 - (m[..., None] if m.ndim == 2 else m) * k)
def edge_dark(im, k=.35, w=.06):
    """worn, darkened borders on a panel"""
    h, W = im.shape[:2]; y = np.minimum(np.arange(h), np.arange(h)[::-1]) / h; x = np.minimum(np.arange(W), np.arange(W)[::-1]) / W
    d = np.minimum(y[:, None], x[None]); return mul(im, 1 - smooth(d, 0, w), k)
def rust(im, seed, amount=.5, cell=60):
    h, w = im.shape[:2]; n = noise(h, w, cell, seed) * .6 + noise(h, w, 6, seed + 1, 2) * .4
    m = smooth(n, .62 - amount * .2, .72 - amount * .15)
    r = tint(crop(photo('rusty_metal_sheet'), .1, .1, .6, .6, w, h), (112, 62, 32), 1.3, 1)
    return over(im, r, m * .8)
def drips(im, seed, n=30, k=.35, top=0.0, col=(.16, .13, .1), length=.5):
    h, w = im.shape[:2]; r = np.random.default_rng(seed); m = np.zeros((h, w), np.float32)
    for _ in range(n):
        x = r.integers(0, w); y0 = int((top + r.random() * .5 * (1 - top)) * h); L = int(h * length * (.2 + r.random() * .8)); ww = r.integers(1, max(2, w // 90) + 1)
        y = np.arange(y0, min(h, y0 + L)); m[y, x:x + ww] = np.maximum(m[y, x:x + ww], ((1 - (y - y0) / L) * r.uniform(.3, 1))[:, None])
    return over(im, col, cv2.GaussianBlur(m, (0, 0), .8) * k)
def pil(im): return Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
def arr(p): return np.asarray(p.convert('RGB')).astype(np.float32) / 255
def text(im, xy, s, font, size, fill, anchor='mm'):
    p = pil(im); ImageDraw.Draw(p).text(xy, s, font=ImageFont.truetype(FONTS + font, size), fill=fill, anchor=anchor); return arr(p)
def finish(im, name, size, colors=256, sharpen=.10, alpha=None):
    """the 'img2pixel' step: resize, sharpen, median-cut palette"""
    W, H = size if isinstance(size, tuple) else (size, size)
    im = cv2.resize(im.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    im = np.clip(im + (im - cv2.GaussianBlur(im, (0, 0), 1)) * sharpen * 5, 0, 1)
    q = pil(im).quantize(colors, method=Image.Quantize.MEDIANCUT, kmeans=8 if name.startswith('person_') else 0, dither=Image.Dither.NONE).convert('RGB')
    if name.startswith('person_'): [q.paste(pil(im[y:y + h, x:x + 256]).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=8, dither=Image.Dither.NONE).convert('RGB'), (x, y)) for x, y, h in ((256, 160, 256), (0, 352, 160))]        # the face and the hair have palettes of their own
    if alpha is not None:
        a = cv2.resize(alpha.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) > .45
        q = q.convert('RGBA'); q.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    q.save(OUT + name + '.png'); print(name, q.size, os.path.getsize(OUT + name + '.png') // 1024, 'KB')
