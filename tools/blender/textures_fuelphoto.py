"""Petrol station pictures cut from real photographs (Wikimedia Commons, CC0 or public domain, listed in SOURCES.md): the pump's face and side, the paint, the cash machine.
Real makers' names, prices and stickers are painted out. python textures_fuelphoto.py -> tex/fuel_pump.png"""
from texlib import *
CREAM, TEAL, ORNG, DARK = (232, 226, 206), (18, 96, 104), (232, 112, 36), (26, 28, 32)
_p = {}
def ph(n):
    if n not in _p:                                        # turned the way the camera was held
        from PIL import ImageOps; _p[n] = arr(ImageOps.exif_transpose(Image.open(SRC + 'wm_' + n + '.jpg')))
    return _p[n]
def cut(n, x0, y0, x1, y1, W, H): im = ph(n); h, w = im.shape[:2]; return cv2.resize(im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)], (int(W), int(H)), interpolation=cv2.INTER_AREA)
def warp(n, quad, W, H):                                   # four corners in the photo (fractions: top left, top right, bottom right, bottom left) pulled square
    im = ph(n); h, w = im.shape[:2]; q = np.float32([(x * w, y * h) for x, y in quad]); s = max(1, int(np.hypot(*(q[1] - q[0])) / W)); M = cv2.getPerspectiveTransform(q, np.float32([(0, 0), (W * s, 0), (W * s, H * s), (0, H * s)])); return cv2.resize(cv2.warpPerspective(im, M, (int(W * s), int(H * s)), flags=cv2.INTER_LINEAR), (int(W), int(H)), interpolation=cv2.INTER_AREA)
def paint(rgb, W, H, x=.44, y=.52, w=.24, h=.27, k=1.5):   # the scuffed white panel of a real pump, sprayed another colour
    a = cut('pump5', x, y, x + w, y + h, W, H); g = a.mean(2); g = g / cv2.GaussianBlur(g, (0, 0), max(W, H) / 5); return np.clip(np.array(rgb, np.float32) / 255 * (1 + (g - 1) * k)[..., None], 0, 1)
def grime(im, seed, k=.4, base=.0):                        # dirt that gathers low down and round the edges, and hand marks; no rust blotches
    h, w = im.shape[:2]; y = np.linspace(0, 1, h)[:, None]; n = noise(h, w, max(24, w // 4), seed, 5); im = mul(im, smooth(n, .40, 1.0) * (.35 + .65 * y), k * .55); im = mul(im, smooth(y + (n - .5) * .3, .86, 1.05) * np.ones((1, w), np.float32), .45 + base); return drips(im, seed + 1, max(4, w // 16), .22)
F = lambda n, s: ImageFont.truetype(FONTS + n, s)
def write(im, L):
    p = pil(im); d = ImageDraw.Draw(p); [d.text(xy, s, font=F(f, z), fill=c, anchor=a) for xy, s, f, z, c, a in L]; return arr(p)
# where each nozzle sits in its photograph: x0, x1 of the strip, and the middle of the round badge
NOZ = dict(a=(42, 208, 97, 325, 50), b=(325, 491, 403, 322, 50), c=(510, 676, 642, 330, 47)); PW, PH_ = 800, 602.4
def nozzle(k, label, W, H, tone=None, flip=False):
    x0, x1, cx, cy, r = NOZ[k]; w, h = 332, 1010; a = cut('nozzles', x0 / PW, 0, x1 / PW, 505 / PH_, w, h); s = w / (x1 - x0); c = (int((cx - x0) * s), int(cy * s)); R = int(r * s)
    g = a.mean(2, keepdims=True); sat = a.max(2, keepdims=True) - a.min(2, keepdims=True); m = smooth(sat, .16, .34)
    if tone is not None: a = a * (1 - m) + np.clip(np.array(tone, np.float32) / 255 * (g / .42), 0, 1) * m        # the same nozzle in another colour
    if flip: a = a[:, ::-1].copy(); c = (w - 1 - c[0], c[1])
    disc = np.zeros((h, w), np.float32); cv2.circle(disc, c, int(R * .86), 1., -1, cv2.LINE_AA); col = np.median(a[max(0, c[1] + R):c[1] + R + 40, max(0, c[0] - 30):c[0] + 30].reshape(-1, 3), 0); a = over(a, np.clip(np.array((.93, .92, .88)) * (.86 + .14 * cv2.GaussianBlur(g[..., 0], (0, 0), 14)[..., None] / max(g.mean(), .01)), 0, 1), disc)
    a = write(a, [(c, label, 'arialbd.ttf', int(R * (.95 if len(label) < 3 else .62)), (24, 26, 28), 'mm')]); return cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
ORDER = [('a', 'DERV', (34, 34, 38), True), ('a', '95', None, False), ('b', '95', None, False), ('c', '98', None, False)]
HOSE = [round((k + f) / 4, 4) for k, f in enumerate((1 - (130 - 42) / 166, (130 - 42) / 166, (400 - 325) / 166, (607 - 510) / 166))]      # where the hoses leave the picture, across the face
def face(W=310, H=512):
    k = 2; W, H = W * k, H * k; S = np.zeros((H, W, 3), np.float32); y = lambda v: int(v * H / 512)
    S[:y(46)] = paint(TEAL, W, y(46)); S[y(40):y(46)] = paint(ORNG, W, y(46) - y(40)); S[:] = write(S, [((W // 2, y(21)), 'BRIMFUL', 'ariblk.ttf', 54, CREAM, 'mm')])
    hd = cut('pump5', (905 - 806) / 490, 132 / 740, (1228 - 806) / 490, 238 / 740, W, y(150) - y(46)); sx = W / 323; sy = (y(150) - y(46)) / 106; c_ = hd[int(8 * sy):int(14 * sy), int(20 * sx):int(60 * sx)].mean((0, 1)); hd = hd.copy()
    q = lambda a, b, c, e: (slice(int(b * sy), int(e * sy)), slice(int(a * sx), int(c * sx)))
    hd[q(82, 15, 98, 26)] = hd[int(13 * sy), int(94 * sx)]; hd[q(81, 46, 107, 52)] = hd[q(100, 46, 140, 52)] = (.10, .12, .16); hd[q(162, 46, 180, 52)] = (.10, .12, .16); hd[q(80, 86, 134, 95)] = np.median(hd[q(140, 86, 170, 94)].reshape(-1, 3), 0)
    hd = write(np.clip(hd ** .8 * 1.45, 0, 1), [((int(90 * sx), int(21 * sy)), '£', 'arialbd.ttf', int(12 * sy), (232, 232, 226), 'mm')] + [((int(v * sx), int(49 * sy)), 'a litre', 'arial.ttf', int(6 * sy), (214, 214, 208), 'mm') for v in (91, 111, 130, 171)]); S[y(46):y(150)] = hd
    S[y(150):y(172)] = paint((224, 222, 212), W, y(172) - y(150)); cw = W // 4; tags = (('DERV', (26, 26, 28)), ('UNLEADED', (24, 116, 74)), ('UNLEADED', (24, 116, 74)), ('POSH', (206, 150, 20))); p = pil(S); d = ImageDraw.Draw(p)
    for i, (t, c) in enumerate(tags): d.rectangle((i * cw + 8, y(153), (i + 1) * cw - 8, y(169)), fill=c); d.text((i * cw + cw // 2, y(161)), t, font=F('arialbd.ttf', 24 if len(t) > 5 else 28), fill=(246, 246, 240), anchor='mm')
    S = arr(p).copy()
    for i, (k_, l, t, f) in enumerate(ORDER): S[y(172):y(404), i * cw:(i + 1) * cw] = nozzle(k_, l, cw, y(404) - y(172), t, f); S[y(172):y(404), max(0, i * cw - 2):i * cw + 2] *= .35
    b = y(404); S[b:] = paint(ORNG, W, H - b, .44, .56, .24, .2); S[b:b + y(5)] = .16; S[b + y(5):b + y(17)] = paint(CREAM, W, y(12) + 1)[:y(17) - y(5)] if y(12) + 1 >= y(17) - y(5) else paint(CREAM, W, y(17) - y(5)); S[-y(18):] = paint((40, 42, 46), W, y(18))
    S = write(S, [((W // 2, b + y(56)), 'pay before you look at the total', 'arialbd.ttf', 30, (250, 240, 222), 'mm')]); S = grime(S, 5, .30); e = np.minimum(np.arange(W), np.arange(W)[::-1]); return S * (.72 + .28 * np.clip(e / 10., 0, 1))[None, :, None]
def side(W=152, H=512):
    k = 2; W, H = W * k, H * k; y = lambda v: int(v * H / 512); S = paint((226, 222, 208), W, H, .47, .53, .16, .25); S[:y(46)] = paint(TEAL, W, y(46)); S[y(40):y(46)] = paint(ORNG, W, y(46) - y(40)); S[y(404):] = paint(ORNG, W, H - y(404)); S[y(404):y(409)] = .16; S[-y(18):] = .16
    p = pil(S); d = ImageDraw.Draw(p); d.rectangle((40, y(120), W - 40, y(200)), fill=(236, 234, 226), outline=(176, 30, 28), width=6); d.text((W // 2, y(147)), 'NO SMOKING', font=F('arialbd.ttf', 32), fill=(176, 30, 28), anchor='mm'); d.text((W // 2, y(176)), 'not even that', font=F('ariali.ttf', 30), fill=(60, 60, 60), anchor='mm'); return grime(arr(p), 11, .42)
def plate(col, W, H, seed, k=.4): return grime(paint(col, W, H, .47 + .015 * (seed % 3), .54 + .02 * (seed % 4), .11, .1), seed, k)
def cash(W=256, H=256):
    """a cash machine put together from a real ticket machine: its paint, key pad, card slot, tray and dark screen"""
    k = 2; W, H = W * k, H * k; f = lambda x0, y0, x1, y1, w, h: cut('stroud', (x0 - 1302) / 555, y0 / 740, (x1 - 1302) / 555, y1 / 740, w, h)
    S = cv2.resize(f(1405, 606, 1765, 660, 256, 64), (W, H), interpolation=cv2.INTER_LINEAR); S = paint((26, 84, 116), W, H); S[132:312, 40:340] = f(1428, 322, 1570, 422, 300, 180); S[120:470, 372:484] = f(1697, 310, 1762, 506, 112, 350); S[336:474, 30:350] = f(1424, 452, 1684, 566, 320, 138)
    p = pil(S); d = ImageDraw.Draw(p); d.rectangle((24, 20, W - 24, 100), fill=(238, 238, 230)); d.rectangle((66, 154, 316, 292), fill=(34, 74, 168)); d.rectangle((44, 436, 336, 470), fill=(196, 198, 200))
    for xy, s, z, c in (((W // 2, 60), 'CASH (£1.85 a go)', 48, (24, 74, 96)), ((191, 200), 'HAVE YOU', 38, (240, 240, 240)), ((191, 246), 'TRIED SAVING?', 30, (240, 240, 240)), ((190, 455), 'Counted twice, by nobody', 20, (50, 50, 54))): d.text(xy, s, font=F('arialbd.ttf', z), fill=c, anchor='mm')
    return grime(arr(p), 17, .3)
if __name__ == '__main__':
    S = np.zeros((512, 512, 3), np.float32); S[:, :310] = cv2.resize(face().astype(np.float32), (310, 512), interpolation=cv2.INTER_AREA); S[:, 310:462] = cv2.resize(side().astype(np.float32), (152, 512), interpolation=cv2.INTER_AREA); S[:, 462:] = cv2.resize(plate((206, 202, 190), 100, 1024, 4).astype(np.float32), (50, 512), interpolation=cv2.INTER_AREA)
    finish(S, 'fuel_pump', 512); print('HOSE', HOSE)
    pil(np.hstack([cv2.resize(face().astype(np.float32), (620, 1024)), cv2.resize(side().astype(np.float32), (304, 1024)), cv2.resize(np.vstack([cash().astype(np.float32), np.zeros((512, 512, 3), np.float32)]), (512, 1024))])).save('cap/x_pump.png')
