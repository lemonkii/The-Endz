"""dev helper: scores real places for the video shots. K/M want a straight street, J/I a block against the south-west face of the viaduct"""
import json, math, numpy as np, os, sys
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, linemerge
from shapely import STRtree
s = open(os.path.dirname(os.path.abspath(__file__)) + '/../../js/data/london-se1.js', encoding='utf8').read(); D = json.loads(s[s.index('{'):].rstrip().rstrip(';'))
def P(p): q = Polygon(p[0], p[1:]); return q if q.is_valid else q.buffer(0)
B = [(b, P(b['p'])) for b in D['buildings']]; T = STRtree([q for _, q in B]); RL = [LineString(r['p']) for r in D['roads']]; RT = STRtree(RL); W = unary_union([P(p) for p in D['water']]); V = unary_union([P(p) for p in D['viaMass'] + D['viaDeck']]); GR = unary_union([P(g['p'] if isinstance(g, dict) else g) for g in D['green']])
cost = {'parade': .5, 'lowrise': .3, 'garage': .2, 'warehouse': .6, 'terrace': .4, 'office': 1.2, 'stone': 2.5, 'tower': 4, 'roof': 1}
def judge(q, own=()):
    hit = [(B[i][0], B[i][1].intersection(q).area, B[i][1].area) for i in T.query(q) if B[i][1].intersects(q)]; cut = sum(1 for _, i, a in hit if .05 < i / a < .95); sc = sum(cost.get(b['c'], 1) * i for b, i, _ in hit) / 100
    rd = 0; nm = set()
    for i in RT.query(q):
        r = D['roads'][i]
        if r['n'] in own and r['n']: continue
        L = RL[i].intersection(q).length
        if L > 1: rd += L * (.25 if r['k'] == 'service' else 1.); nm.add((r['n'] or r['k'], round(L)))
    return sc + cut * 1.5 + rd * .6, cut, round(rd), max([b['h'] for b, _, _ in hit] + [0]), nm
if __name__ == '__main__':
    by = {}
    for r in D['roads']:
        if r['k'] in ('service',) or r['b'] or not 6 < r['w'] < 13.5: continue
        by.setdefault(r['n'] or id(r), []).append(r)
    for tag, y0, y1, sides in (('K', -16, 77, ((-14.5, -4.8, .35), (9.8, 19.5, 1))), ('M', 92, 229, ((-14.5, -4.8, .6), (9.8, 19.5, 1))), ('KM', -16, 200, ((-14.5, -4.8, .5), (9.8, 19.5, 1)))):
        out = []; LL = y1 - y0
        for n, rs in by.items():
            m = linemerge([LineString(r['p']) for r in rs]) if len(rs) > 1 else LineString(rs[0]['p'])
            for ln in (m.geoms if hasattr(m, 'geoms') else [m]):
                for t in np.arange(0, max(0, ln.length - LL) + .1, 6):
                    if ln.length < LL * .97: continue
                    a, b = ln.interpolate(t), ln.interpolate(min(ln.length, t + LL)); d = a.distance(b); C = LineString([a, b])
                    if d < LL * .985: continue
                    dev = max(ln.interpolate(t + k).distance(C) for k in np.arange(0, LL, 6))
                    if dev > 2.2: continue
                    for fl in (0, 1):
                        p, q = (a, b) if not fl else (b, a); dx, dz = (q.x - p.x) / d, (q.y - p.y) / d; rx, rz = -dz, dx       # facing along +Y, right hand = +X of the scene
                        f = lambda x, y: (p.x + dx * (y - y0) + rx * (x - 3.5), p.y + dz * (y - y0) + rz * (x - 3.5)); sc = dev * 3; inf = []
                        for x0, x1, k in sides: v = judge(Polygon([f(x0, y0), f(x1, y0), f(x1, y1), f(x0, y1)]), (n,)); sc += v[0] * k; inf.append(v[1:4])
                        full = Polygon([f(-14.5, y0), f(19.5, y0), f(19.5, y1), f(-14.5, y1)])
                        if full.intersects(W) or full.intersection(V).area > 3 or min(abs(v) for v in (1004 - max(abs(c[0]) for c in full.exterior.coords), 1077 - max(abs(c[1]) for c in full.exterior.coords))) < 5: continue
                        if max(abs(c[0]) for c in full.exterior.coords) > 1000: continue
                        out.append((round(sc), n, rs[0]['w'], rs[0]['k'], [round(v) for v in (p.x, p.y, q.x, q.y)], round(math.degrees(math.atan2(dz, dx))), round(dev, 1), inf))
        out.sort(key=lambda o: o[0]); print(tag); seen = {}
        for o in out:
            if seen.get(o[1], 0) < 2: seen[o[1]] = seen.get(o[1], 0) + 1; print('  ', o)
            if sum(seen.values()) > 13: break
    # J/I: walk along the straight part of the south-west face
    f = V.simplify(2); out = []
    u = np.array((780, 640.)) / math.hypot(780, 640); nrm = np.array((u[1], -u[0]))     # nrm points from the south-west towards the viaduct
    for t in np.arange(0, 1010, 5):
        c = np.array((-150, 430.)) + u * t; ray = LineString([c - nrm * 90, c + nrm * 60]).intersection(V)
        if ray.is_empty: continue
        g = min((np.dot(np.array(p) - c, nrm) for q in (ray.geoms if hasattr(ray, 'geoms') else [ray]) for p in q.coords)); o = c + nrm * g       # the face
        for x0, x1 in ((50, 190), (50, 182)):
            loc = lambda x, y: tuple(o + u * (x - 120) + nrm * (y - 80.2)); q = Polygon([loc(x0, -19), loc(x1, -19), loc(x1, 78), loc(x0, 78)])
            if max(abs(p[0]) for p in q.exterior.coords) > 998 or max(abs(p[1]) for p in q.exterior.coords) > 1070 or q.intersects(W): continue
            v = judge(q); out.append((round(v[0]), round(v[0] + q.intersection(V).area), t, [round(k) for k in o], (x0, x1), v[1:4], round(q.intersection(GR).area), v[4]))
    out.sort(key=lambda o: o[1]); print('JI'); [print('  ', o) for o in out[:10]]
