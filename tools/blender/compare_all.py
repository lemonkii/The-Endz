"""python compare_all.py CAPDIR out.png [bright] [shots]: video | game for several shots, at half size, plus mean colours. Saves full-size pairs in comparisons/."""
import cv2, sys, numpy as np, os
d, out, br, shots = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1, sys.argv[4] if len(sys.argv) > 4 else 'ABCDEFG'; here = os.path.dirname(os.path.abspath(__file__)) + '/../../'; c = []
for s in shots:
    r, g = cv2.imread(f'{here}reference/{s}.png'), cv2.imread(f'{d}/{s}.png'); assert g is not None and g.shape == r.shape, (s, None if g is None else g.shape); p = np.hstack([r, g]); q = p.copy()
    for t, x in (('VIDEO', 16), ('GAME', 736)): cv2.putText(q, t, (x, 40), 0, 1, (0, 0, 0), 6, 16); cv2.putText(q, t, (x, 40), 0, 1, (255, 255, 255), 2, 16)
    cv2.imwrite(f'{here}comparisons/{s}.png', q); c.append(cv2.resize(cv2.convertScaleAbs(p, alpha=br), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    m = lambda i: ([round(float(x)) for x in i.reshape(-1, 3).mean(0)[::-1]], [round(float(x)) for x in np.percentile(i.max(2), [5, 50, 95])]); print(s, 'video', *m(r), ' game', *m(g))
n = 2 if len(c) > 1 else 1
while len(c) % n: c.append(c[0] * 0)
cv2.imwrite(out, np.vstack([np.hstack(c[i:i + n]) for i in range(0, len(c), n)]))
