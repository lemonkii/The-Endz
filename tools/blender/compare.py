"""Side by side: python compare.py F hard.png smooth.png [x0 y0 x1 y1]   (run in tools/blender)
Captures must be 720x1280. Writes comparisons/F.png (video | hard | smooth), F_bright.png (same, 1.6x brighter) and, with a crop box, F_edges.png."""
import cv2, sys, numpy as np
s, *fs = sys.argv[1:4]; box = [int(v) for v in sys.argv[4:8]]; O = f'../../comparisons/{s}'
ims = [cv2.imread(f'../../reference/{s}.png')] + [cv2.imread(f) for f in fs]
for f, i in zip([s] + fs, ims): assert i is not None and i.shape == (1280, 720, 3), (f, None if i is None else i.shape)
names = ['VIDEO', 'GAME, hard edges', 'GAME, smooth edges']
def lab(i, t): i = i.copy(); [cv2.putText(i, t, (16, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, c, w, cv2.LINE_AA) for c, w in (((0, 0, 0), 6), ((255, 255, 255), 2))]; return i
br = lambda i: cv2.convertScaleAbs(i, alpha=1.6)
cv2.imwrite(O + '.png', np.hstack([lab(i, n) for i, n in zip(ims, names)])); cv2.imwrite(O + '_bright.png', np.hstack([lab(br(i), n) for i, n in zip(ims, names)]))
if box: x0, y0, x1, y1 = box; cv2.imwrite(O + '_edges.png', np.hstack([lab(cv2.resize(br(i)[y0:y1, x0:x1], None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST), n) for i, n in zip(ims, names)]))
for n, i in zip(names, ims): L = i @ np.array([.0722, .7152, .2126]); print(n, 'mean', [round(float(x)) for x in i.reshape(-1, 3).mean(0)[::-1]], 'p5/50/95', [round(float(x)) for x in np.percentile(L, [5, 50, 95])])
