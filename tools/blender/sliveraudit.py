"""Thin strips of pavement left standing in the middle of a road (under 1 m wide, over 5 m long).  python sliveraudit.py [i_j ...]"""
import pickle, glob, re, sys, shapely
from concurrent.futures import ProcessPoolExecutor
def one(a):
    t, f = a; q = pickle.load(open(f, 'rb')); r = q['road']; w = q['water']; c = r.buffer(.5).buffer(-.52).difference(r).difference(w.buffer(1)); out = []
    for g in getattr(c, 'geoms', [c]):
        if g.geom_type == 'Polygon' and g.area > 1.2 and g.length > 10 and r.intersection(g.buffer(.8).difference(g)).area > .8 * g.buffer(.8).difference(g).area: p = g.representative_point(); out.append((t, round(p.x), round(p.y), round(g.length / 2, 1), round(2 * g.area / g.length, 2)))
    return out
if __name__ == '__main__':
    F = [('0_0', 'plan_dump.pkl')] + [(re.search(r'plan_(-?\d+_-?\d+)', f)[1], f) for f in sorted(glob.glob('../osm/blocks/plan_*.pkl')) if not f.endswith('plan_0_0.pkl')]; F = [a for a in F if not sys.argv[1:] or a[0] in sys.argv[1:]]
    with ProcessPoolExecutor(6) as X: R = [r for o in X.map(one, F) for r in o]
    R.sort(key=lambda r: -r[3]); print(len(R), 'slivers in', len(F), 'blocks'); [print(*r) for r in R[:40]]
