# Top-down render of the converted data for checking orientation and classification
import json, sys, cv2, numpy as np
city = sys.argv[1]
s = open(f'../../js/data/{city}.js', encoding='utf-8').read()
d = json.loads(s[s.index('export default ') + 15:].rstrip().rstrip(';'))
x0, z0, x1, z1 = d['extent']; SC = 0.5
W, H = int((x1 - x0) * SC), int((z1 - z0) * SC)
img = np.full((H, W, 3), (70, 80, 88), np.uint8)
T = lambda r: np.array([[(x - x0) * SC, (z - z0) * SC] for x, z in r], np.int32)
def fill(polys, col):
    for p in polys:
        cv2.fillPoly(img, [T(p[0])], col)
        for h in p[1:]: cv2.fillPoly(img, [T(h)], (70, 80, 88))
fill(d['roadPoly'], (40, 40, 44))
fill(d['water'], (120, 60, 20))
for g in d['green']: fill([g['p']], {'g': (50, 110, 50), 'p': (60, 140, 90), 'y': (40, 60, 160)}[g['k']])
COL = {'terrace': (60, 140, 220), 'lowrise': (40, 70, 200), 'tower': (20, 20, 160), 'parade': (40, 200, 230), 'office': (200, 160, 120), 'stone': (200, 220, 230), 'warehouse': (40, 90, 140), 'garage': (120, 120, 120), 'roof': (160, 160, 160)}
for b in d['buildings'] + d['parts']: fill([b['p']], COL.get(b['c'], (255, 0, 255)))
for r in d['rail']: cv2.polylines(img, [T(r['p'])], False, (0, 0, 255) if r['v'] else (0, 150, 255), 2)
for l in d['landmarks']: cv2.circle(img, tuple(T([[l['x'], l['z']]])[0]), 12, (0, 255, 0), 3); cv2.putText(img, l['id'], tuple(T([[l['x'] + 10, l['z']]])[0]), 0, 0.6, (0, 255, 0), 2)
for p in d['places']: cv2.putText(img, p['n'], tuple(T([[p['x'], p['z']]])[0]), 0, 0.45, (255, 255, 255), 1)
cv2.putText(img, 'N', (W - 40, 40), 0, 1.2, (255, 255, 255), 2); cv2.arrowedLine(img, (W - 30, 90), (W - 30, 50), (255, 255, 255), 2)
cv2.imwrite(f'preview_{city}.png', img); print(W, H)
