# Part of city.py: the carriageway, drawn the way kerbs are really laid. Each street is a strip along its centre line. Its two kerbs run dead straight or bend gently:
# where buildings pinch, the whole stretch gets narrower (never a notch), and corners at junctions have one clean radius.
import numpy as np, math, shapely
from shapely.geometry import Polygon, LineString, Point
from shapely import STRtree
def strips(roads, blocks, step=2., win=22., foot=1.7):
    KEY = lambda p: (round(p[0], 1), round(p[1], 1)); grp = {}; deg = {}
    for r in roads:
        if len(r['p']) > 1: grp.setdefault((r['k'], round(r['w'], 1), r['b'], r['n']), []).append(r)
        for a, b in zip(r['p'], r['p'][1:]): deg[KEY(a)] = deg.get(KEY(a), 0) + 1; deg[KEY(b)] = deg.get(KEY(b), 0) + 1
    T = STRtree(blocks); BL = np.array(blocks, dtype=object); C = []
    fat = shapely.buffer(BL, .2); FT = STRtree(fat); ends = lambda l: [Point(l.coords[0]), Point(l.coords[-1])]
    def trim(l):
        hard = cutout(l)
        if hard is None: return [l]
        d = l.difference(hard); return [y for y in getattr(d, 'geoms', [d]) if y.length > 14 or y.length > .5 and not any(hard.distance(e) < .05 for e in ends(y))]
    def cutout(l):                                         # the parts of a line that are not inside a building
        h = FT.query(l, predicate='intersects'); return None if not len(h) else shapely.union_all(fat[h])
    for (k, w, br, nm), v in grp.items():
        g = shapely.line_merge(shapely.MultiLineString([r['p'] for r in v]))
        g = [g] if g.geom_type == 'LineString' else list(g.geoms)
        if k == 'service': g = [z for l in g for z in trim(l)]    # a way through a building: no stub of tarmac running into its wall
        for l in g:
            p = [tuple(c) for c in l.coords]; q = [p[0]]                                   # ease the bends in the centre line
            for a, b, c in zip(p, p[1:], p[2:]):
                L1, L2 = math.dist(a, b), math.dist(b, c)
                if L1 < .05 or L2 < .05: continue
                t = abs((math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi) % (2 * math.pi) - math.pi)
                if t < .03: continue
                if t < 1.2 and deg.get(KEY(b), 0) < 3:
                    d = min(7, L1 * .48, L2 * .48); A = [b[i] + (a[i] - b[i]) / L1 * d for i in (0, 1)]; E = [b[i] + (c[i] - b[i]) / L2 * d for i in (0, 1)]
                    for j in range(5): u = j / 4; q.append(tuple((1 - u) ** 2 * A[i] + 2 * u * (1 - u) * b[i] + u * u * E[i] for i in (0, 1)))
                else: q.append(b)
            q.append(p[-1]); q = [x for i, x in enumerate(q) if not i or math.dist(x, q[i - 1]) > .05]
            if len(q) > 1: C.append((k, w, br, np.array(q)))
    # how much room there is on each side, every couple of metres
    P, Nn, W, ID, S = [], [], [], [], []
    for ci, (k, w, br, q) in enumerate(C):
        d = np.diff(q, axis=0); L = np.hypot(*d.T); cum = np.r_[0, np.cumsum(L)]; n = max(2, int(cum[-1] / step) + 1); s = np.linspace(0, cum[-1], n); i = np.clip(np.searchsorted(cum, s, 'right') - 1, 0, len(L) - 1); u = d[i] / L[i][:, None]
        P.append(q[i] + u * (s - cum[i])[:, None]); Nn.append(np.c_[-u[:, 1], u[:, 0]]); W.append(np.full(n, w)); ID.append(np.full(n, ci)); S.append(s)
    P, Nn, W, ID, S = map(np.concatenate, (P, Nn, W, ID, S)); ROOM = []
    for sd in (1, -1):
        E = P + Nn * sd * (W / 2 + foot)[:, None]; rays = shapely.linestrings(np.stack([P, E], 1)); i, j = T.query(rays, predicate='intersects'); d = W / 2 + foot
        if len(i): x = shapely.intersection(rays[i], BL[j]); np.minimum.at(d, i, shapely.distance(shapely.points(P[i]), x))
        ROOM.append(d)
    out = []; at0 = np.searchsorted(ID, np.arange(len(C) + 1))
    for ci, (k, w, br, q) in enumerate(C):
        s = S[at0[ci]:at0[ci + 1]]; LL = s[-1]; low = min(w / 2, 1.5 if k == 'service' else 2.5); nk = max(1, round(LL / win)); kn = np.linspace(0, LL, nk + 1); O = []
        for sd in (0, 1):
            room = ROOM[sd][at0[ci]:at0[ci + 1]]; a = np.maximum(np.minimum(room - foot, w / 2), np.minimum(low, room - .4)); a = np.where(room < .3, low * .8, a)          # a building right on the line: the line is wrong, not the building
            h = kn[1] if nk else LL; m = np.array([np.min(a[(s >= x - h - .01) & (s <= x + h + .01)]) for x in kn]); m = np.where(m > w / 2 - .25, w / 2, np.floor(m / .35) * .35); m = np.maximum(m, .6)
            for e in range(1, nk): m[e] = min(m[e], max(m[e - 1], m[e + 1]))
            O.append(m)
        cum = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; ts = np.unique(np.round(np.r_[cum, kn], 3)); ts = ts[np.r_[True, np.diff(ts) > .04]]; X = np.c_[np.interp(ts, cum, q[:, 0]), np.interp(ts, cum, q[:, 1])]
        d = np.diff(X, axis=0); d /= np.hypot(*d.T)[:, None]; nn = np.c_[-d[:, 1], d[:, 0]]; a, b = np.vstack([nn[:1], nn]), np.vstack([nn, nn[-1:]]); m = a + b; l = np.hypot(*m.T); l[l < .2] = .2; m /= l[:, None]; cs = np.clip((m * a).sum(1), .72, 1); m /= cs[:, None]
        ol, or_ = np.interp(ts, kn, O[0]), np.interp(ts, kn, O[1]); A, B = X + m * ol[:, None], X - m * or_[:, None]
        for i in range(len(X) - 1): z = Polygon([A[i], A[i + 1], B[i + 1], B[i]]); out.append(z if z.is_valid else z.convex_hull)
        for i in range(len(X)):                                                            # a full turn at every sharp corner and wherever another street carries on
            tip = i in (0, len(X) - 1); sharp = not tip and (a[i] * b[i]).sum() < .9
            if sharp or tip and deg.get(KEY(X[i]), 0) > 1: out.append(Point(X[i]).buffer(min(ol[i], or_[i]) * .995, quad_segs=6))
    return shapely.set_precision(np.array(out, dtype=object), .001), np.array([k for k, n in deg.items() if n > 2] or [(9e9, 9e9)])
def shape(out, J, CLIP):
    """the strips that reach CLIP, joined up: one clean radius at the corners, no spikes. Worked a little wider than CLIP, so the next block comes to the same line"""
    W = CLIP.buffer(24, join_style='mitre'); g = shapely.union_all(out[shapely.intersects(out, W)]); near = shapely.union_all(shapely.buffer(shapely.points(J[(J[:, 0] > W.bounds[0] - 14) & (J[:, 0] < W.bounds[2] + 14) & (J[:, 1] > W.bounds[1] - 14) & (J[:, 1] < W.bounds[3] + 14)]), 13, quad_segs=3))
    ease = g.buffer(3.2, quad_segs=6).buffer(-3.2, quad_segs=6).intersection(near); g = shapely.union_all([g, ease]).buffer(.35, quad_segs=2).buffer(-.95, quad_segs=3).buffer(.6, quad_segs=4)
    return shapely.simplify(g, .05).intersection(CLIP)
