"""Do any walking routes cross the shots' own walls?"""
import json, math, struct, sys, numpy as np, shapely, shots_fit as F
from shapely.geometry import Polygon, LineString
b = open('../../assets/london/city.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n])
def find(o):
    if isinstance(o, dict):
        if 'walk' in o and 'extent' in o: return o
        for v in o.values():
            r = find(v)
            if r: return r
    if isinstance(o, list):
        for v in o:
            r = find(v)
            if r: return r
J = find(j); W = [LineString(np.array(w).reshape(-1, 2)) for w in J['walk']]; T = shapely.STRtree(W); tot = 0; hit = {}
for c in F.cols():
    x, z, w, d, r, lo, hi, p = c
    if lo > .9 or hi < .6: continue
    cs, sn = math.cos(r), math.sin(r); q = Polygon([(x + u * w / 2 * cs + v * d / 2 * sn, z - u * w / 2 * sn + v * d / 2 * cs) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]).buffer(-.02)
    for i in T.query(q, predicate='intersects'): L = W[i].intersection(q).length; hit.setdefault(p, []).append((int(i), round(L, 1), [round(x), round(z)], [round(w, 1), round(d, 1)]))
for p, h in hit.items(): print(p, len({a[0] for a in h}), 'routes', h[:14])
if not hit: print('no route crosses a wall')
