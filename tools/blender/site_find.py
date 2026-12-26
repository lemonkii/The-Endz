"""Where could a petrol station stand? Rectangles beside real roads with no building, grass, water, railway or video plot on them. python site_find.py"""
import pickle, math, shapely, numpy as np, json
from shapely.geometry import Polygon, LineString, Point; from shapely import STRtree
G = pickle.load(open('plan_dump.pkl', 'rb')); globals().update(G); Q = [b['q'] for b in SOL]; T = STRtree(Q); out = []
W_, D_ = 36., 27.
bad = shapely.union_all([water.buffer(6), viaA.buffer(3), EREG.buffer(6)]); shapely.prepare(bad); shapely.prepare(lawn); shapely.prepare(road)
for r in ROADS:
    if r.get('k') in ('service', 'track', 'footway', 'steps', 'path') : continue
    L = LineString(r['p']); hw = r.get('w', 7) / 2
    for s in np.arange(18, L.length - 18, 6):
        a, b = L.interpolate(s - 18), L.interpolate(s + 18); m = L.interpolate(s); dx, dz = b.x - a.x, b.y - a.y; l = math.hypot(dx, dz)
        if l < 35.5: continue
        dx /= l; dz /= l
        for sd in (1, -1):
            nx, nz = -dz * sd, dx * sd; f = hw + 2.6; P = lambda u, v: (m.x + dx * u + nx * (f + v), m.y + dz * u + nz * (f + v)); q = Polygon([P(-W_ / 2, 0), P(W_ / 2, 0), P(W_ / 2, D_), P(-W_ / 2, D_)])
            if q.intersects(bad) or not (X0 + 30 < m.x < X1 - 30 and Z0 + 30 < m.y < Z1 - 30): continue
            rd = q.intersection(road).area
            if rd > 25: continue
            B = [i for i in T.query(q, predicate='intersects') if SOL[i]['c'] != 'roof' and SOL[i]['mh'] < 2.5]; ba = sum(Q[i].intersection(q).area for i in B); g = q.intersection(lawn).area
            out.append((ba + g * .35 + rd * 2, round(ba), round(g), round(rd), len(B), max([SOL[i]['h'] for i in B] or [0]), round(m.x, 1), round(m.y, 1), sd, r.get('n'), r.get('k'), round(math.degrees(math.atan2(dz, dx)), 1), round(math.hypot(m.x - 0, m.y - 400))))
out.sort(key=lambda o: o[0] + o[-1] * .08); seen = []
for o in out:
    if any(math.hypot(o[6] - s[6], o[7] - s[7]) < 40 for s in seen): continue
    seen.append(o); print(o)
    if len(seen) > 22: break
print(len(out), ROADS[0].keys(), SOL[0].keys())
