"""dev helper: python where.py x z  -> what the map holds round a point (fast: only nearby shapes are built)"""
import sys, json, math
from shapely.geometry import Polygon, Point
import os; s = open(os.path.dirname(os.path.abspath(__file__)) + '/../../js/data/london-se1.js', encoding='utf8').read(); D = json.loads(s[s.index('{'):].rstrip().rstrip(';')); X, Z = map(float, sys.argv[1:3])
def P(p): q = Polygon(p[0], p[1:]); return q if q.is_valid else q.buffer(0)
def nearby(L, k=None): return [(o, P(o[k] if k else o)) for o in L if (lambda r: min(a[0] for a in r) < X + 60 and max(a[0] for a in r) > X - 60 and min(a[1] for a in r) < Z + 60 and max(a[1] for a in r) > Z - 60)((o[k] if k else o)[0])]
S = [('W', nearby(D['water'])), ('r', nearby(D['roadPoly'])), ('B', nearby(D['buildings'], 'p')), ('g', nearby(D['green'], 'p')), ('p', nearby(D['pavePoly']))]
for dz in range(-48, 49, 6): print(''.join(next((c for c, L in S if any(q.contains(Point(X + dx, Z + dz)) for _, q in L)), '.') for dx in range(-60, 61, 3)))
for b, q in S[2][1]:
    if q.distance(Point(X, Z)) < 45: print(b['c'], b['h'], b.get('x'), [round(v) for v in q.bounds], round(q.area), sum(1 for p in D['parts'] if q.contains(Point(sum(a[0] for a in p['p'][0]) / len(p['p'][0]), sum(a[1] for a in p['p'][0]) / len(p['p'][0])))))
