"""Buildings standing inside each other: footprints that overlap while their heights do too, and walls that share a place. Run after a build: python dupaudit.py
x = the outline of a building that is drawn by its parts; it is never drawn itself, so it is left out."""
import pickle, numpy as np
from shapely.strtree import STRtree
G = pickle.load(open('plan_dump.pkl', 'rb')); S = [b for b in G['SOL'] if b['c'] != 'roof' and not b['x']]; Q = [b['q'] for b in S]; T = STRtree(Q); I, J = T.query(Q, predicate='intersects'); out = []
for i, j in zip(I, J):
    if i >= j: continue
    a, b = S[i], S[j]; h = min(a['h'], b['h']) - max(a['mh'], b['mh'])
    if h < .3: continue
    A = Q[i].intersection(Q[j]).area; m = min(Q[i].area, Q[j].area)
    if A > 1.5 or A > .1 * m: c = Q[i].intersection(Q[j]).centroid; out.append((round(A, 1), round(A / m, 2), round(h, 1), (round(c.x), round(c.y)), (a['c'], a['style'][0], round(a['mh'], 1), round(a['h'], 1)), (b['c'], b['style'][0], round(b['mh'], 1), round(b['h'], 1))))
out.sort(key=lambda t: -t[0]); print(len(out), 'pairs of buildings inside each other; near-twins', sum(o[1] > .8 for o in out)); [print(o) for o in out[:45]]
