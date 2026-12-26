"""Can you walk from the door to the counter and the shelves? Checks each plan at several widths and draws them all."""
import json, cv2, numpy as np
from collections import deque
P = json.load(open('plans.json')); S = 80; C = []; G = .05
for k, p in P.items():
    W, D = p['W'], p['D']; bad = []
    for sx in ((4.45 / 6.2, .9, 1, 1.19) if not k.startswith('e_') else (1,)):
        nx, ny = int(W * sx / G), int((D + 1) / G); X, Y = np.meshgrid((np.arange(nx) + .5) * G, (np.arange(ny) + .5) * G - 1); f = (X > .32) & (X < W * sx - .32) & (Y < D - .32) | (Y < -.4)
        for x0, y0, x1, y1, z0, z1 in p['solids']:
            if z1 <= .45 or z0 > 1.75: continue
            dx = np.maximum(np.maximum(x0 * sx - X, X - x1 * sx), 0); dy = np.maximum(np.maximum(y0 - Y, Y - y1), 0); f &= dx * dx + dy * dy >= .32 ** 2
        seen = np.zeros_like(f); q = deque([(2, nx // 2)]); seen[2, nx // 2] = 1
        while q:
            j, i = q.popleft()
            for a, b in ((j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)):
                if 0 <= a < ny and 0 <= b < nx and f[a, b] and not seen[a, b]: seen[a, b] = 1; q.append((a, b))
        ins = seen & (Y > .3); area = ins.sum() * G * G; deep = Y[ins].max() if ins.any() else 0; bad.append((round(sx * W, 1), round(area, 1), round(deep, 1)))
        if sx == 1: keep = ins, X, Y
    im = np.full((int((D + .7) * S), int(8 * S), 3), 40, np.uint8); t = lambda x, y: (int((x + .2) * S), int((D + .1 - y) * S)); cv2.rectangle(im, t(0, 0), t(W, D), (90, 90, 90), -1); ins, X, Y = keep
    for x, y in zip(X[ins], Y[ins]): cv2.circle(im, t(x, y), 2, (60, 150, 60), -1)
    for x0, y0, x1, y1, z0, z1 in p['solids']: cv2.rectangle(im, t(x0, y0), t(x1, y1), (60, 110, 200) if z1 > 1.3 else (200, 150, 80), -1); cv2.rectangle(im, t(x0, y0), t(x1, y1), (0, 0, 0), 1)
    for q, c in ((p['keeper'], (60, 60, 255)), (p['guest'], (255, 80, 255))):
        if q: a = np.radians(q[2]); cv2.circle(im, t(*q[:2]), 18, c, -1); cv2.line(im, t(*q[:2]), t(q[0] + .45 * np.cos(a), q[1] + .45 * np.sin(a)), (255, 255, 255), 3)
    cv2.putText(im, k, (8, 30), 0, 1, (255, 255, 255), 2); C.append(im)
    hits = [n for n, q in (('keeper', p['keeper']), ('guest', p['guest'])) if q and any(x0 - .2 < q[0] < x1 + .2 and y0 - .2 < q[1] < y1 + .2 for x0, y0, x1, y1, z0, z1 in p['solids'] if z1 > .5)]; out = [r for r in p['solids'] if r[0] < -.03 or r[1] < -.06 or r[2] > W + .03 or r[3] > D + .03]
    print(k, bad, 'IN FURNITURE' if hits else '', hits or '', 'OUTSIDE' if out else '', out or '')
C += [np.zeros_like(C[0])] * (-len(C) % 6); cv2.imwrite('~/AppData/Local/Temp/claude/s/622770960702/scratchpad/plans.png', cv2.resize(np.vstack([np.hstack(C[i:i + 6]) for i in range(0, len(C), 6)]), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
