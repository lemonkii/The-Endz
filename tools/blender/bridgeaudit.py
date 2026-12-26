"""Every road bridge over water in London, walked on paper: is there road all the way across, does a wall, lamp or patch of pavement stand in it?  python bridgeaudit.py [i_j ...]   (after a build, or DUMP=1)"""
import sys, pickle, glob, os, math, numpy as np, cv2, shapely; from shapely.geometry import LineString, Point, Polygon
from multiprocessing import Pool
sys.path.insert(0, '../osm'); import bridges as BR
def one(f):
    b = '0_0' if 'dump' in f else os.path.basename(f)[5:-4]; q = pickle.load(open(f, 'rb')); C, X0, Z0, X1, Z1, PX, RD = (q[k] for k in ('CLS', 'X0', 'Z0', 'X1', 'Z1', 'PX', 'ROADS')); water = q['water']; out = []
    at = lambda x, z: int(C[int((z - Z0) * PX), int((x - X0) * PX)]) if X0 <= x < X1 - .6 and Z0 <= z < Z1 - .6 else 1
    B = [r for r in RD if r['b'] and r.get('w0', r['w']) > 5 and len(r['p']) > 1]; col = q['COL']; cc = shapely.points([(c[0], c[1]) for c in col]) if col else []; CT = shapely.STRtree(cc) if len(cc) else None; LP = shapely.points([(l[0], l[2]) for l in q['LAMPS']]) if q['LAMPS'] else []
    for r in B:
        l = LineString(BR.longer(r['p'], 12)); w = min(r['w'], r.get('w0', r['w'])); bad = {}
        for s in np.arange(0, l.length, 1.):
            p, e = l.interpolate(s), l.interpolate(min(l.length, s + .5)); d = math.dist((p.x, p.y), (e.x, e.y)) or 1; tx, tz = (e.x - p.x) / d, (e.y - p.y) / d
            for o in np.linspace(-w / 2 + .7, w / 2 - .7, 5):
                k = at(p.x - tz * o, p.y + tx * o)
                if k != 1 and (3 < s < l.length - 3): bad[k] = bad.get(k, 0) + 1
        way = l.buffer(w / 2 - .7, cap_style='flat'); n = 0
        if CT is not None:
            for i in CT.query(way.buffer(12)):
                c = col[i]; a = c[4]; ca, sa = math.cos(a), math.sin(a); h, k = c[2] / 2, c[3] / 2
                if (c[5] if len(c) > 5 else 0) > 2.2 or (c[6] if len(c) > 6 else 3) < .25: continue
                n += way.intersects(Polygon([(c[0] + u * ca + v * sa, c[1] - u * sa + v * ca) for u, v in ((-h, -k), (h, -k), (h, k), (-h, k))]))
        lm = sum(way.contains(p) for p in LP) if len(LP) else 0; m = l.interpolate(.5, normalized=True)
        if bad or n or lm: out.append((b, r['n'], round(m.x), round(m.y), {('pavement', 'road', 'water', 'building', 'grass')[k] if k < 5 else k: v for k, v in bad.items()}, 'walls', n, 'lamps', lm))
    if B:                                                  # small paved patches cut off by road or water beside a bridge
        U = shapely.union_all([LineString(r['p']).buffer(26) for r in B]); shapely.prepare(U); n_, L_, S_, G_ = cv2.connectedComponentsWithStats((C == 0).astype(np.uint8), connectivity=4)
        for i in range(1, n_):
            a = S_[i, 4] / PX / PX; x, z = X0 + G_[i][0] / PX, Z0 + G_[i][1] / PX
            if 3 < a < 260 and U.contains(Point(x, z)):
                g = L_[max(0, S_[i, 1] - 2):S_[i, 1] + S_[i, 3] + 2, max(0, S_[i, 0] - 2):S_[i, 0] + S_[i, 2] + 2]; cl = C[max(0, S_[i, 1] - 2):S_[i, 1] + S_[i, 3] + 2, max(0, S_[i, 0] - 2):S_[i, 0] + S_[i, 2] + 2]; rim = cl[(cv2.dilate((g == i).astype(np.uint8), np.ones((3, 3))) > 0) & (g != i)]
                if (rim == 2).mean() > .15: out.append((b, 'patch', round(x), round(z), round(a)))
    return out
if __name__ == '__main__':
    F = [f'../osm/blocks/plan_{b}.pkl' if b != '0_0' else 'plan_dump.pkl' for b in sys.argv[1:]] or glob.glob('../osm/blocks/plan_*.pkl') + ['plan_dump.pkl']
    with Pool(6) as p: R = [x for r in p.imap_unordered(one, F) for x in r]
    [print(*x) for x in sorted(R, key=str)]; print('FAULTS', len(R), 'patches', sum(x[1] == 'patch' for x in R), 'walls', sum(x[6] for x in R if len(x) > 6))
