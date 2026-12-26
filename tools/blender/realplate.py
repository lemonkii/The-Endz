"""Blank enamel sign plates cut from a photograph of a real one (the 1930 nameplate at the Wolfsonian museum, Wikimedia Commons, CC0): its enamel, its bronze frame and screws, its chips.
The lettering is lifted off and the red ring is never used (that shape is Transport for London's trade mark). Gill Sans, a near relation of the real lettering, is written on afterwards."""
from texlib import *
_b = {}
def _blank(H):
    if H not in _b:
        im = photo('wm_enamel'); q = np.float32([(40 + 2 * x, 700 + 2 * y) for x, y in ((18, 22), (1474, 14), (1470, 276), (23, 284))]); W = int(H * 5.52); big = cv2.warpPerspective(im, cv2.getPerspectiveTransform(q, np.float32([(0, 0), (2916, 0), (2916, 528), (0, 528)])), (2916, 528)); a = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA)
        m = np.zeros((H, W), np.uint8); y0, y1, x0, x1 = int(H * .24), int(H * .78), int(W * .05), int(W * .955); m[y0:y1, x0:x1] = (a[y0:y1, x0:x1].min(2) > .20) * 255; m = cv2.dilate(m, np.ones((max(3, H // 22) | 1,) * 2, np.uint8)); u = cv2.inpaint((a * 255).astype(np.uint8), m, max(3, H // 20), cv2.INPAINT_TELEA).astype(np.float32) / 255
        g = np.random.default_rng(5).normal(0, .012, (H, W, 1)).astype(np.float32); soft_ = cv2.GaussianBlur(u, (0, 0), H / 14); k = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 1.5)[..., None]; _b[H] = np.clip(u * (1 - k) + (soft_ + g) * k, 0, 1)
    return _b[H]
def blank(w, h, col=None, seed=0, frame=True):
    """a plate w x h, the ends kept whole and the middle carried on. col: another enamel colour (0-255)"""
    s = 2; H = h * s; W = w * s; a = _blank(H); e = min(int(H * 1.35), W // 2); n = W - 2 * e; mid = a[:, min(e, a.shape[1] // 3):a.shape[1] - min(e, a.shape[1] // 3)]; mid = np.concatenate([mid, mid[:, ::-1]], 1); r = np.random.default_rng(seed).integers(0, mid.shape[1]); v = min(int(H * .5), e - 2); mid = np.concatenate([mid] * ((n + 2 * v) // mid.shape[1] + 2), 1)[:, r:r + n + 2 * v]; o = np.concatenate([a[:, :e], np.zeros((H, n, 3), np.float32), a[:, -e:]], 1); fx = np.ones(n + 2 * v, np.float32); fx[:v] = smooth(np.arange(v), 0, v); fx[-v:] = fx[:v][::-1]; o[:, e - v:W - e + v] = o[:, e - v:W - e + v] * (1 - fx[None, :, None]) + mid * fx[None, :, None]
    if seed % 2: o = o[:, ::-1]
    f = max(2, int(H * .078)); ins = np.zeros((H, W), np.float32); ins[f:-f, f:-f] = 1
    if col is not None: g = o.mean(2); b = np.median(g[f:-f, f:-f]); blue = smooth(o[..., 2] - o[..., 0], .08, .2) * ins; o = o * (1 - blue[..., None]) + np.clip(np.array(col, np.float32) / 255 * (1 + (g / b - 1) * .45)[..., None], 0, 1) * blue[..., None]
    else: o = np.where(ins[..., None] > 0, np.clip(o ** .92 * 1.18, 0, 1), o)
    return o.astype(np.float32)
def sign(w, h, L=(), col=None, seed=0, rects=(), polys=(), dirt=.3):
    """L: (words, x, y, font, size, colour, anchor) at the finished size"""
    o = blank(w, h, col, seed); m = Image.fromarray((o * 255).astype(np.uint8)); d = ImageDraw.Draw(m); [d.rectangle([v * 2 for v in r], fill=c) for r, c in rects]; [d.polygon([(x * 2, y * 2) for x, y in q], fill=c) for q, c in polys]
    for s, x, y, f, z, c, an in L: d.text((x * 2, y * 2), s, font=ImageFont.truetype(FONTS + f, int(z * 2)), fill=c, anchor=an)
    a = cv2.resize(arr(m), (w, h), interpolation=cv2.INTER_AREA); a = mul(a, smooth(noise(h, w, max(30, h), 600 + seed, 5, (2, 1)), .52, 1.), dirt); return drips(a.astype(np.float32), 700 + seed, max(3, w // 60), dirt * .5)
if __name__ == '__main__':
    W_ = (238, 236, 226); K = (24, 24, 26); Y = (236, 178, 30)
    s = np.vstack([sign(1024, 72, [('LEICESTER SQUARE', 512, 37, 'GILB____.TTF', 46, W_, 'mm')], None, 1), sign(1024, 72, [('LEICESTER SQUARE', 512, 37, 'GIL_____.TTF', 46, W_, 'mm')], None, 2), sign(1024, 72, [('WAY OUT', 512, 37, 'GILB____.TTF', 46, K, 'mm')], Y, 3), sign(1024, 100, [('UNDERGROUND', 512, 51, 'GILB____.TTF', 70, W_, 'mm')], None, 4), sign(1024, 74, [('LONDON BRIDGE STATION', 512, 38, 'arialbd.ttf', 46, W_, 'mm')], (30, 34, 42), 5)]); pil(s).save(HERE + '/cap/x_plate.png')
