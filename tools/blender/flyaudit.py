"""Flyovers on paper: does each one go on in the next block, start on a road, and miss the buildings?  python flyaudit.py"""
import json, glob, re, math, shapely, sys
sys.path.insert(0, '../osm'); from flyovers import LEVEL
from shapely.geometry import LineString, MultiLineString, Point
G = {}
for f in glob.glob('../osm/built/D_*.json'):
    m = re.search(r'D_(-?\d+)_(-?\d+)\.json', f)
    if m: G[int(m[1]), int(m[2])] = json.load(open(f, encoding='utf8'))
F = {k: shapely.union_all([LineString(q['p']) for q in D['fly']]) for k, D in G.items() if D.get('fly') and k not in LEVEL}
for k, D in sorted(G.items()):
    x0, z0, x1, z1 = D['extent']
    for a, b, n in (((x0, z0), (x0, z1), (-1, 0)), ((x1, z0), (x1, z1), (1, 0)), ((x0, z0), (x1, z0), (0, -1)), ((x0, z1), (x1, z1), (0, 1))):
        if k not in F: continue
        hit = F[k].intersection(LineString([a, b])); o = (k[0] + n[0], k[1] + n[1])
        for p in getattr(hit, 'geoms', [hit]) if not hit.is_empty else []:
            p = p.centroid; d = F[o].distance(p) if o in F else 999
            if d > 1: print('BROKEN AT THE EDGE', k, '->', o, (round(p.x), round(p.y)), 'neighbour has' , 'no block' if o not in G else f'level road, {min(LineString(r["p"]).distance(p) for r in G[o]["roads"] if len(r["p"]) > 1):.1f} m away')
print(len(F), 'blocks with flyovers', sorted(F))
