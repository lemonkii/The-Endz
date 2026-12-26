from texlib import *
import cv2, numpy as np
KIND = 'grocer offy pound dots maureen chips kebab barber fone pub books cabs cash saffron tailor records'.split()
VAR = 'grocer2 offy2 dots2 chips2 kebab2 kebab3 barber2 pub2 pub3 tailor2'.split(); VAR3 = 'grocer3 offy3 barber3 tailor3 pound2 maureen2 fone2 books2 cabs2 cash2 saffron2 records2'.split()    # rows of shop_signs2 and shop_signs3; each has its own room and picture
rd = lambda p: cv2.imread(p)[:, :, ::-1].astype(np.float32) / 255
def spray(b, t, fnt, size, cx, cy, col, edge, seed, rot=4):
    """a throw-up sprayed on the slats: soft edge, patchy fill, drips, and it takes the shutter's own light and shade"""
    h, w = b.shape[:2]; r = np.random.default_rng(seed); f = ImageFont.truetype('C:/Windows/Fonts/' + fnt, size); L = [np.zeros((h, w), np.float32) for _ in range(2)]; x = cx - f.getlength(t) * .44
    for i, ch in enumerate(t):
        g = Image.new('L', (w, h)); d = ImageDraw.Draw(g); d.text((x, cy + r.integers(-9, 9)), ch, font=f, fill=255, anchor='lm', stroke_width=3); g = g.rotate(float(r.uniform(-9, 9)) + rot, center=(x + size * .3, cy)); a = np.asarray(g, np.float32) / 255; L[0] = np.maximum(L[0], a); L[1] = np.maximum(L[1] * (1 - .0 * a), cv2.dilate(a, np.ones((9, 9)))); x += f.getlength(ch) * .88
    fill, out = (cv2.GaussianBlur(q, (0, 0), 1.6) for q in L); n = noise(h, w, 60, seed, 4, (2, .6)); shade = b.mean(2); shade = np.clip(shade / np.maximum(cv2.GaussianBlur(shade, (0, 0), 24), .02), .45, 1.5)[..., None]; lum = cv2.GaussianBlur(b.mean(2), (0, 0), 30)[..., None] * 1.7
    for _ in range(9):
        xx = int(r.uniform(cx - size * 1.4, cx + size * 1.4)); ys = np.where(out[:, min(w - 1, max(0, xx))] > .5)[0]
        if len(ys): y = ys[-1]; q = int(r.uniform(14, 60)); out[y:y + q, xx:xx + 2] = np.maximum(out[y:y + q, xx:xx + 2], np.linspace(.9, .2, len(out[y:y + q]))[:, None])
    over_ = lambda c, k, a: c * (1 - a[..., None]) + np.array(k, np.float32) / 255 * shade * lum * a[..., None]
    b = over_(b, edge, out * .92 * (.75 + .25 * n)); return over_(b, col, fill * np.clip(.45 + .75 * n, 0, .95))
def front(k, name, sgn=None):
    """one city shopfront: lit room (alpha 0 = glows), front in street light (alpha 1), sign between"""
    a, b, m = (rd(f'{HERE}/shop_raw/{k}_{q}.png') for q in ('in', 'out', 'mask')); m = m[..., 0]; h, w = m.shape
    if sgn is not None: s1 = cv2.resize(sgn[0], (w, 112), interpolation=cv2.INTER_AREA); s2 = cv2.resize(sgn[1], (w, 112), interpolation=cv2.INTER_AREA); r = b[3:109].mean((1, 2)) / np.maximum(s1[3:109].mean((1, 2)), .02); b[3:109] = np.clip(s2[3:109] * r[:, None, None], 0, 1)
    if k == 'shut0': b = spray(b, 'WONKY', 'ariblk.ttf', 150, w // 2, 330, (150, 190, 214), (44, 26, 40), 5)
    if k == 'shut1': b = spray(spray(b, 'plumb', 'comicz.ttf', 170, w // 2 + 40, 350, (206, 200, 190), (120, 34, 40), 8, -3), 'dregs', 'segoesc.ttf', 90, 230, 210, (30, 30, 34), (30, 30, 34), 9, 8)
    f = np.clip(m / .45, 0, 1)[..., None]; bl = cv2.GaussianBlur(a * (1 - f), (0, 0), 14) * .35      # a little bloom of shop light on the frame
    c = np.clip(a * 1.12, 0, 1) * (1 - f) + np.clip(b * 1.15 + bl, 0, 1) * f; c = cv2.resize(c, (512, 512), interpolation=cv2.INTER_AREA); m = cv2.resize(m, (512, 512), interpolation=cv2.INTER_AREA)
    c = np.clip(c + (c - cv2.GaussianBlur(c, (0, 0), 1)) * .45, 0, 1); q = pil(c).quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGBA'); q.putalpha(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8))); q.save(OUT + name + '.png'); print(name)
# --- city shopfronts
S1, S2 = rd(OUT + 'shop_signs.png'), rd(OUT + 'shop_signs2.png')
for i, k in ((10, 'shut0'), (11, 'shut1')): front(k, 'lit_shop_' + k, (S1[11 * 128:12 * 128], S2[i * 128:i * 128 + 128]))
[front(k, n) for k, n in (('offg', 'lit_offg'), ('stoneg', 'lit_stone_g'), ('lobby', 'lit_lobby'), ('wharf', 'lit_wharf'))]
[front(k, 'lit_shop_' + k) for k in KIND]; S3, S4 = rd(OUT + 'shop_signs3.png'), rd(OUT + 'shop_signs4.png'); VAR4 = 'kebab4 dots4 pound4 pub4 tailor4'.split()
for Q, L in ((S2, VAR), (S3, VAR3), (S4, VAR4)):
    for i, n in enumerate(L): j = KIND.index(n.rstrip('234')); front(n, 'lit_shop_' + n, (S1[j * 128:j * 128 + 128], Q[i * 128:i * 128 + 128]))
