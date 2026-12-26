"""Leaf sprays and bark for treelib.py, from photos (LeafSet010, bark_brown_02). A spray is one leafy twig: it grows from the middle of the bottom edge."""
from texlib import *
import math
CO, OP = photo('LeafSet010_Color'), photo('LeafSet010_Opacity'); LV = []
for i in range(2):
    for j in range(2):
        c = crop(CO, j * .5, i * .5, .5, .5, 300, 300); o = crop(OP, j * .5, i * .5, .5, .5, 300, 300)[..., 0]; y, x = np.where(o > .5); y0, y1, x0, x1 = y.min(), y.max(), x.min(), x.max(); LV.append((c[y0:y1, x0:x1], o[y0:y1, x0:x1]))
MEAN = dict(cut_autumn=(.549, .399, .091), cut_tree=(.105, .124, .036))      # keeps the brightness the scenes were tuned for
def spray(name, cols, seed, size=256, lo=.42, hi=1.35, big=(84, 118), n=150):
    N = 640; r = np.random.default_rng(seed); C = np.zeros((N, N, 3), np.float32); A = np.zeros((N, N), np.float32); BRK = (.20, .15, .10); tw = []
    def line(p, q, w): cv2.line(C, tuple(map(int, p)), tuple(map(int, q)), BRK, w); cv2.line(A, tuple(map(int, p)), tuple(map(int, q)), 1., w)
    pts = [(N * .5 + math.sin(t * 2.6) * 22, N - t * N * .80) for t in np.linspace(0, 1, 9)]; [line(a, b, 13 - i) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    for k in range(9):                                     # side twigs, longest in the middle
        t = .08 + k * .10; i = min(7, int(t * 8)); p = pts[i]; s = 1 if k % 2 else -1; L = N * .42 * math.sin(math.pi * min(.97, t + .10)) ** .6; a = math.radians(52 - 22 * t) * s; q = (p[0] + math.sin(a) * L, p[1] - math.cos(a) * L); line(p, q, 6); tw += [(*q, a), (p[0] + (q[0] - p[0]) * .55, p[1] + (q[1] - p[1]) * .55, a + .5 * s)]
    tw += [(*pts[-1], 0), (*pts[-3], .5), (*pts[-3], -.5), (*pts[-5], 1.), (*pts[-5], -1.), (*pts[-7], .9), (*pts[-7], -.9)]
    for i in range(n):
        x, y, a = tw[i % len(tw)]; f = i / n; lc, lo_ = LV[r.integers(4)]; s = r.uniform(*big); h, w = lc.shape[:2]; k = s / h; x += r.normal(0, 34); y += r.normal(0, 30); b = -a + r.normal(0, .55); v = lo + (hi - lo) * f * r.uniform(.55, 1.); col = np.array(cols[r.integers(len(cols))], np.float32) / 255
        M = cv2.getRotationMatrix2D((w / 2, h * .97), math.degrees(b), k); M[0, 2] += x - w / 2; M[1, 2] += y - h * .97; o = cv2.warpAffine(lo_, M, (N, N)); g = tint(lc, (128, 128, 128), 1.5, .25) * 2; g = cv2.warpAffine(g, M, (N, N)); m = o > .5; e = m & ~(cv2.erode(m.astype(np.uint8), np.ones((5, 5))) > 0); C[m] = (g[m] * col * v); C[e] *= .6; A[m] = 1
    m = A > .5; t_ = np.array(MEAN[name]); print(name, 'cover', round(float(m.mean()), 2), 'mean', C[m].mean(0).round(3), 'was', t_.round(3)); C[m] *= t_.mean() / C[m].mean(); C[~m] = t_ * .6; finish(np.clip(C, 0, 1), name, size, alpha=A)
spray('cut_autumn', [(196, 142, 30), (166, 122, 30), (196, 118, 28), (128, 106, 30), (182, 150, 44)], 11)
spray('cut_tree', [(34, 44, 13), (28, 38, 12), (42, 48, 15), (24, 32, 12)], 5, n=330, big=(56, 84))
b = tint(crop(photo('bark_brown_02'), .30, 0, .5, 1, 256, 512), (86, 72, 58), 1.25, .45); b = b * (.78 + .44 * noise(512, 256, 70, 3))[..., None]; w = np.linspace(0, 1, 40)[None, :, None]; b[:, :40] = b[:, :40] * w + b[:, -40:] * (1 - w); b[:36] = b[:36] * w.reshape(-1, 1, 1)[:36] + b[-36:] * (1 - w.reshape(-1, 1, 1)[:36]); finish(b, 'bark', (96, 192))

# the same bark on the square the London street trees use
im = cv2.imread(HERE + '/tex/lit_props_l.png', -1); q = cv2.imread(HERE + '/tex/bark.png')[:128, :96]; q = cv2.resize(q, (128, 128), interpolation=cv2.INTER_AREA); im[384:512, 256:384, :3] = q; im[384:512, 256:384, 3] = 255; cv2.imwrite(HERE + '/tex/lit_props_l.png', im)
