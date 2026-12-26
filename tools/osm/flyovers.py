"""The flyovers of the whole map as one plan (the Westway, Hammersmith, Bricklayers Arms, Bow, Aspen Way, Silvertown ...), so that every block draws the same deck at its edges.
Heights: a free end lies flush with the road, 8.5 cm up a metre to 5.9 m; where a slip road joins, both have one height. Widths: two decks that lie closer than their widths meet in the middle, and share one barrier or none.
net() -> [line], line = dict(n=index, w=[widths], s=[metres along], p=[(x, z)], t=[(tx, tz)], h=[height], l=[half width on the left], r=[... right], wl=[wall on the left], wr=[...])     python flyovers.py prints it"""
import json, glob, math, re, os, heapq, shapely
from shapely.geometry import LineString, MultiLineString, Point, Polygon
from shapely.strtree import STRtree
HERE = os.path.dirname(os.path.abspath(__file__)); TOP, SLOPE, ROAD, DECK = 5.9, .085, -.08, 1.25
LEVEL = {(3, -1)}                                          # Newham Way at Canning Town: it stays level in the next block, where it crosses the Lea, so here as well
_N = None; FOOT = Polygon()                                # tarmac the decks need on the ground; city_roads.py adds it to the streets
def ways():
    W = {}
    for f in sorted(glob.glob(HERE + '/blocks/D_*.json')):
        m = re.search(r'D_(-?\d+)_(-?\d+)\.json$', f)
        if not m or (int(m[1]), int(m[2])) in LEVEL: continue
        s = open(f, encoding='utf8').read(); i = s.find('"fly"')
        if i < 0: continue
        for q in json.JSONDecoder().raw_decode(s, s.index('[', i))[0]: W[q['id']] = q
    return list(W.values())
def net():
    global _N
    if _N is not None: return _N
    W = ways(); key = lambda c: (round(c[0], 1), round(c[1], 1)); E = {}
    for q in W: a, b, L = key(q['p'][0]), key(q['p'][-1]), LineString(q['p']).length; E.setdefault(a, []).append((b, L)); E.setdefault(b, []).append((a, L))
    far = {n: 0. for n, v in E.items() if len(v) == 1}; Q = [(0., n) for n in far]; heapq.heapify(Q)          # metres to the nearest end that lies on the ground
    while Q:
        d, n = heapq.heappop(Q)
        if d > far.get(n, 1e9): continue
        for m, L in E[n]:
            if d + L < far.get(m, 1e9): far[m] = d + L; heapq.heappush(Q, (d + L, m))
    g = shapely.line_merge(MultiLineString([q['p'] for q in W])) if W else None; G = [l for l in getattr(g, 'geoms', [g] if g is not None else []) if l.length >= 24]
    wl = [LineString(q['p']) for q in W]; wt = STRtree(wl); gt = STRtree(G); _N = []
    for n, l in enumerate(G):
        L = l.length; a, b = key(l.coords[0]), key(l.coords[-1]); fa, fb = far.get(a, 1e9), far.get(b, 1e9); hh = lambda s: ROAD + .015 + min(TOP, SLOPE * min(fa + s, fb + L - s))
        S = [0.]
        while S[-1] < L - .01: S.append(min(L, S[-1] + (2.5 if hh(S[-1]) < TOP - .1 or hh(min(L, S[-1] + 5)) < TOP - .1 else 5.)))
        if len(S) > 2 and S[-1] - S[-2] < 1: S.pop(-2)
        P = [l.interpolate(s).coords[0] for s in S]; T = []
        for s in S: u, v = l.interpolate(max(0, s - 1.5)), l.interpolate(min(L, s + 1.5)); d = math.hypot(v.x - u.x, v.y - u.y) or 1; T.append(((v.x - u.x) / d, (v.y - u.y) / d))
        w = [wl_w(wt, wl, W, p) for p in P]; _N.append(dict(n=n, g=l, s=S, p=P, t=T, w=w, h=[hh(s) for s in S], hh=hh))
    for q in _N:                                           # who lies beside whom
        L = q['g'].length
        for sd, k, kw in ((1, 'l', 'wl'), (-1, 'r', 'wr')):
            H, V = [], []
            for s, (px, pz), (tx, tz), w, h in zip(q['s'], q['p'], q['t'], q['w'], q['h']):
                e = min(max(s, .6), L - .6); o = q['g'].interpolate(e); nx, nz = tz * sd, -tx * sd; ray = LineString([(o.x, o.y), (o.x + nx * 11, o.y + nz * 11)]); best = None
                for j in gt.query(ray):
                    if j == q['n']: continue
                    c = ray.intersection(_N[j]['g'])
                    if c.is_empty: continue
                    c = min((x for x in getattr(c, 'geoms', [c])), key=lambda x: x.distance(Point(o))).centroid; d = c.distance(Point(o)); sj = _N[j]['g'].project(c); wj = wl_w(wt, wl, W, (c.x, c.y)); u, v = _N[j]['g'].interpolate(max(0, sj - 1.5)), _N[j]['g'].interpolate(sj + 1.5); D = math.hypot(v.x - u.x, v.y - u.y) or 1
                    if d < (w + wj) / 2 + .6 and abs((v.x - u.x) * tx + (v.y - u.y) * tz) / D > .8 and (best is None or d < best[0]): best = (d, wj, _N[j]['hh'](sj), j)
                if best is None: H.append(w / 2); V.append(1)
                else: d, wj, hj, j = best; H.append(d * w / (w + wj)); V.append(1 if h > hj + .4 else 0 if hj > h + .4 or d < 5 else int(q['n'] < j))
            q[k], q[kw] = H, V
    return _N
def wl_w(wt, wl, W, p): return W[int(wt.nearest(Point(p)))]['w']
def strips(low=None):
    """the ground each stretch covers: [(polygon, height)]"""
    return [(Polygon([(p[0] + t[1] * l, p[1] - t[0] * l), (P[0] + T[1] * l2, P[1] - T[0] * l2), (P[0] - T[1] * r2, P[1] + T[0] * r2), (p[0] - t[1] * r, p[1] + t[0] * r)]).buffer(0), min(h, h2)) for q in net() for p, P, t, T, l, l2, r, r2, h, h2 in zip(q['p'], q['p'][1:], q['t'], q['t'][1:], q['l'], q['l'][1:], q['r'], q['r'][1:], q['h'], q['h'][1:])]
def clear(D):
    """buildings give way to the decks; what stood wholly beneath one keeps under it. Before anything is built."""
    global FOOT
    n = [0, 0, 0]
    if tuple(D['block']) in LEVEL:
        for q in D.get('fly', []): D['roads'].append(dict(k='trunk', w=q['w'], p=q['p'], n='Newham Way', o=1, b=0)); g = LineString(q['p']).buffer(q['w'] / 2, quad_segs=3); D['roadPoly'].append([[list(c) for c in g.exterior.coords[:-1]]]); n[2] += 1; FOOT = FOOT.union(g)
        D['fly'] = []
    x0, z0, x1, z1 = D['extent']; E = shapely.box(x0 - 40, z0 - 40, x1 + 40, z1 + 40); S = [(g, h) for g, h in strips() if g.intersects(E) and g.area > .01] if D.get('fly') else []
    if S:                                                  # tarmac runs from the street on to the foot of each ramp: no kerb or pavement across it
        foot = []
        for q in net():
            for e, d in ((0, -1), (-1, 1)):
                if q['h'][e] < 1 and E.contains(Point(q['p'][e])): (x, z), (tx, tz) = q['p'][e], q['t'][e]; cut = shapely.union_all([p for p, h in S if h < 2.2 and p.distance(Point(x, z)) < 18]); foot += [cut.buffer(.35, join_style='mitre'), LineString([(x + tx * d * 5, z + tz * d * 5), (x - tx * d, z - tz * d)]).buffer(max(.5, min(q['l'][e], q['r'][e]) - .1), cap_style='flat')]
        g = shapely.union_all(foot) if foot else Polygon(); FOOT = shapely.union_all([FOOT, g])
        U = shapely.union_all([g for g, h in S]).buffer(.7); RAMP = shapely.union_all([g for g, h in S if h < 5]).buffer(.7); shapely.prepare(U)
        for k in ('buildings', 'parts', 'foreign'):
            out = []
            for b in D.get(k) or []:
                if not isinstance(b, dict) or 'p' not in b: out.append(b); continue
                g = Polygon(b['p'][0], b['p'][1:]).buffer(0)
                if b.get('mh', 0) > 7 or not U.intersects(g) or U.intersection(g).area < .5 or b['h'] < 4.5 and not RAMP.intersects(g): out.append(b); continue
                if U.intersection(g).area > .5 * g.area and not RAMP.intersects(g): out.append({**b, 'h': min(b['h'], 4.5)}); n[1] += 1; continue
                n[0] += 1; d = g.difference(U).simplify(.1); out += [{**b, 'p': [[list(c) for c in r.coords] if b['p'][0][0] == b['p'][0][-1] else [list(c) for c in r.coords][:-1] for r in (q.exterior, *q.interiors)]} for q in getattr(d, 'geoms', [d]) if q.geom_type == 'Polygon' and q.area > 25 and not q.buffer(-1.5).is_empty]
            D[k] = out
    return n
if __name__ == '__main__':
    N = net(); print(len(N), 'lines', round(sum(q['g'].length for q in N)), 'm')
    for q in N: print(q['n'], round(q['g'].length), [round(v) for v in q['p'][0]], [round(v) for v in q['p'][-1]], 'ends at', round(q['h'][0], 1), round(q['h'][-1], 1), 'top', round(max(q['h']), 1), 'joined left', sum(x < w / 2 - .01 for x, w in zip(q['l'], q['w'])), 'right', sum(x < w / 2 - .01 for x, w in zip(q['r'], q['w'])), 'of', len(q['s']))
