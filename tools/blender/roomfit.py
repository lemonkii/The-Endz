"""How deep can each shop's room be before it comes out of the back or side of the buildings it stands in?"""
import pickle, json, struct, math, collections, shapely, sys
from shapely.geometry import Polygon; from shapely import STRtree
G = pickle.load(open('place_geo.pkl', 'rb')); W = G['wall']; T = STRtree(W); b = open('../../assets/london/city.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); J = J.get('extras', J); C = collections.Counter(); ex = {}
for x, z, a, w, d, k in J['rooms']:
    c, s = math.cos(a), math.sin(a); f = lambda u, v: (x + u * c - v * s, z - u * s - v * c)
    for D in (4.25, 3.9, 3.6, 3.3, 3.0, 2.7, 2.4, 0):
        if not D: break
        q = Polygon([f(.1, .25), f(w - .1, .25), f(w - .1, D), f(.1, D)]); u = shapely.union_all([W[i] for i in T.query(q)]).buffer(.06)
        if q.difference(u).area < .06: break
    C[D] += 1; ex.setdefault(D, []).append((round(x), round(z), k, round(w, 1)))
print(sorted(C.items())); print({k: v[:5] for k, v in ex.items() if k < 4})
