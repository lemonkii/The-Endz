"""The traffic's streets again, for blocks that are already built: runs the first half of city_routes.py on the saved plans. python routes.py [i_j ...] (then nets.py). Saves an hour when only the rule for which streets carry cars has changed."""
import sys, os, pickle, glob, math, json, io, contextlib, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); O = HERE + '/../osm/blocks/'; sys.path.insert(0, HERE); sys.path.insert(0, HERE + '/../osm')
def one(t):
    import shapely; from shapely import STRtree; from shapely.geometry import LineString, Point, Polygon; import shots_fit as F
    q = pickle.load(open(HERE + '/plan_dump.pkl' if t == '0_0' else O + f'plan_{t}.pkl', 'rb')); f = O + f'g_{t}.pkl'; g = pickle.load(open(f, 'rb')); s = open(HERE + '/city_routes.py', encoding='utf8').read(); s = s[:s.index('WALK = []')]
    G = dict(globals(), shapely=shapely, STRtree=STRtree, LineString=LineString, Point=Point, Polygon=Polygon, F=F, SOL=q['SOL'], D=dict(roads=q['ROADS']), **{k: q[k] for k in ('X0', 'X1', 'Z0', 'Z1')})
    with contextlib.redirect_stdout(io.StringIO()): exec(s, G)
    n = [len(g['ROUTE']), len(G['ROUTE']), g['ROUTE'] == G['ROUTE']]
    if '--dry' not in sys.argv: g['ROUTE'] = G['ROUTE']; pickle.dump(g, open(f + '.tmp', 'wb'), protocol=4); os.replace(f + '.tmp', f)
    return t, *n
if __name__ == '__main__':
    T = [a for a in sys.argv[1:] if a[-1].isdigit()] or [os.path.basename(f)[2:-4] for f in sorted(glob.glob(O + 'g_*.pkl'))]
    with Pool(4) as p: R = p.map(one, T)
    print(len(R), 'blocks; streets', sum(r[1] for r in R), '->', sum(r[2] for r in R), 'unchanged in', sum(r[3] for r in R)); [print(*r) for r in R if len(R) < 6]
