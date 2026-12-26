"""Spray paint for the estate walls: soft edges, patchy fill and drips over the wall behind (blended, not cut out)."""
import numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
from texlib import noise
def put(col, a, c, m): m = m[..., None]; A = a[..., None]; o = m + A * (1 - m); return (np.array(c, np.float32) * m + col * A * (1 - m)) / np.maximum(o, 1e-4), o[..., 0]
def drips(m, n, r, lo=18, hi=80):
    h, w = m.shape
    for _ in range(n):
        x = int(r.uniform(w * .08, w * .92)); y = np.where(m[:, x] > .6)[0]
        if len(y): y = y[-1]; q = int(r.uniform(lo, hi)); s = m[y:y + q, x:x + 3]; s[:] = np.maximum(s, np.linspace(.85, .15, len(s))[:, None])
    return m
def save(n, col, a, wh):
    im = np.dstack([col[..., ::-1], a * 255]).clip(0, 255).astype(np.uint8); im = cv2.resize(im, wh, interpolation=cv2.INTER_AREA); p = im[..., :3].reshape(-1, 3); q = Image.fromarray(im[..., :3]).quantize(64).convert('RGB'); cv2.imwrite(f'tex/{n}.png', np.dstack([np.asarray(q), (im[..., 3] // 12) * 12]))
r = np.random.default_rng(4); W, H = 1024, 768                       # a marker-quick tag: strokes thin out as the can speeds up
m = np.zeros((H, W), np.float32); P = np.array([(40, 600), (240, 240), (340, 580), (460, 220), (500, 600), (660, 180), (600, 500), (800, 260), (760, 600), (980, 120), (880, 460), (400, 680), (1000, 660)], float)
t = np.linspace(0, len(P) - 1.001, 2600); i = t.astype(int); f = t - i; g = f * f * (3 - 2 * f); X = P[i] * (1 - g[:, None]) + P[i + 1] * g[:, None]; v = np.hypot(*np.gradient(X, axis=0).T); wd = np.clip(19 - v * 2.2, 7, 17)
for (x, y), w_ in zip(X, wd): cv2.circle(m, (int(x), int(y)), int(w_), 1, -1, cv2.LINE_AA)
cv2.ellipse(m, (370, 390), (190, 270), 0, 30, 260, 1, 20, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 4); halo = cv2.GaussianBlur(m, (0, 0), 15) * .32; m = drips(np.maximum(m * (.72 + .28 * noise(H, W, 30, 3, 3)), halo * noise(H, W, 5, 8, 2)), 7, r)
save('spray_tag', np.zeros((H, W, 3), np.float32) + (24, 23, 28), np.clip(m, 0, .93), (256, 192))
W, H = 1536, 768; col = np.zeros((H, W, 3), np.float32); a = np.zeros((H, W), np.float32); fo = ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf', 430); x = 110; fill = np.zeros((H, W), np.float32); out = fill.copy()
for k, ch in enumerate('MUGZ'):
    g = Image.new('L', (W, H)); ImageDraw.Draw(g).text((x, 370 + (-22, 18, -10, 20)[k]), ch, font=fo, fill=255, anchor='lm', stroke_width=16); g = np.asarray(g.rotate((5, -4, 3, -6)[k], center=(x + 150, 370)), np.float32) / 255; g = (cv2.GaussianBlur(g, (0, 0), 6) > .5).astype(np.float32); ring = np.clip(cv2.dilate(g, np.ones((27, 27))) - cv2.erode(g, np.ones((9, 9))), 0, 1); fill = np.maximum(fill, g); out = np.maximum(out * (1 - g), ring); x += fo.getlength(ch) * .86
b = lambda q, s=3.5: cv2.GaussianBlur(q, (0, 0), s); n = noise(H, W, 70, 6, 4); grad = np.linspace(1.08, .62, H)[:, None, None]
sh = np.roll(np.roll(cv2.dilate(fill, np.ones((27, 27))), 22, 1), 22, 0); col, a = put(col, a, (38, 40, 48), b(sh) * .8 * (.7 + .3 * n)); col, a = put(col, a, (0, 0, 0), b(fill) * 0); m2 = b(fill) * np.clip(.62 + .5 * n, 0, .96); M = m2[..., None]; c2 = np.array((158, 170, 176), np.float32) * grad; A = a[..., None]; O = M + A * (1 - M); col = (c2 * M + col * A * (1 - M)) / np.maximum(O, 1e-4); a = O[..., 0]
col, a = put(col, a, (30, 28, 40), drips(b(out) * (.78 + .22 * noise(H, W, 30, 9, 3)), 10, r, 20, 90)); hl = np.roll(cv2.erode(fill, np.ones((41, 41))) - cv2.erode(fill, np.ones((53, 53))), -4, 0); hl[380:] = 0; col, a = put(col, a, (226, 232, 234), b(np.clip(hl, 0, 1), 2) * .55 * (n > .45)); save('spray_mugz', col, np.clip(a, 0, .97), (512, 256))
W, H = 1024, 900; L = Image.new('L', (W, H)); d = ImageDraw.Draw(L)      # the alley question, in a shaky capital hand
for y, t, z in ((170, "WHO'S", 250), (430, 'ASKIN', 258), (690, '? ..', 270)): d.text((W / 2, y), t, font=ImageFont.truetype('C:/Windows/Fonts/Inkfree.ttf', z), fill=255, anchor='mm', stroke_width=9, stroke_fill=255)
m = b(np.asarray(L, np.float32) / 255, 4.5); halo = b(m, 16) * .4; m = drips(np.maximum(m * (.68 + .32 * noise(H, W, 34, 13, 3)), halo * noise(H, W, 5, 14, 2)), 9, r, 24, 100)
save('spray_who', np.zeros((H, W, 3), np.float32) + (26, 24, 30), np.clip(m, 0, .94), (256, 224))
S = "~/AppData/Local/Temp/claude/s/622770960702/scratchpad/"; o = []; bg = cv2.resize(cv2.imread('tex/wall_grey.png')[..., :3], (768, 384))
for q in ('spray_tag', 'spray_mugz', 'spray_who'): im = cv2.resize(cv2.imread(f'tex/{q}.png', -1), (768, 384) if 'mugz' in q else (512, 384), interpolation=cv2.INTER_NEAREST).astype(np.float32); A = im[..., 3:] / 255; o.append(im[..., :3] * A + bg[:, :im.shape[1]] * (1 - A))
cv2.imwrite(S + 'sp.png', np.hstack(o))
