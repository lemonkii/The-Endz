"""Which walls face somewhere people walk, and which walls really have shops. Used by city.py before it dresses the walls.
fronts(...) -> (ped, SWALL): ped(x, z) is true on a pedestrian street, a public footpath or in a park; SWALL[(building, ring, side)] = [metres along that wall, ...] for the shops the map puts there."""
import gzip, json, math, os, collections, shapely
import numpy as np
from shapely.geometry import Point, LineString, Polygon
from shapely import STRtree
HERE = os.path.dirname(os.path.abspath(__file__)); KX = 111320 * math.cos(math.radians(51.50625)); P = lambda q: ((q['lon'] + .0785) * KX, (51.50625 - q['lat']) * 110540)
def walked(block, D):
    f = HERE + '/../osm/raw/b_%d_%d.json.gz' % tuple(block); A = [Polygon(g['p'][0], g['p'][1:]).buffer(0).buffer(1) for g in D['green'] if len(g['p'][0]) > 3]
    if os.path.exists(f):
        E = json.load(gzip.open(f)); E = E.get('elements', E)
        for e in E:
            t = e.get('tags', {}); h = t.get('highway'); g = e.get('geometry')
            if e['type'] != 'way' or not g or len(g) < 2 or h not in ('pedestrian', 'living_street', 'footway') or t.get('footway') in ('sidewalk', 'crossing') or t.get('tunnel') or t.get('indoor') or t.get('access') in ('private', 'no') or t.get('level', '0') not in ('0', '') or t.get('layer', '0') not in ('0', ''): continue
            q = [P(p) for p in g]
            if (t.get('area') == 'yes' or h == 'pedestrian' and q[0] == q[-1]) and len(q) > 3: A.append(Polygon(q).buffer(0).buffer(1))
            else: A.append(LineString(q).buffer(4.5 if h != 'footway' else 2.2))
    return A
def fronts(block, D, SOL, at, box, rings):
    X0, Z0, X1, Z1 = box; PX = 1; W, H = int(X1 - X0) + 2, int(Z1 - Z0) + 2; from PIL import Image, ImageDraw; im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    for a in walked(block, D):
        for g in getattr(a, 'geoms', [a]):
            if g.is_empty: continue
            d.polygon([(x - X0, z - Z0) for x, z in g.exterior.coords], fill=1)
    M = np.asarray(im); ped = lambda x, z: 0 <= x - X0 < W and 0 <= z - Z0 < H and bool(M[int(z - Z0), int(x - X0)])
    Ls, K = [], []
    for bi, b in enumerate(SOL):
        if b['c'] == 'roof' or b.get('x') or b['mh'] > 1 or b['h'] < 3.6: continue
        for ri, ring in enumerate(rings(b['q'])):
            for i in range(len(ring)):
                a, c = ring[i], ring[(i + 1) % len(ring)]; L = math.dist(a, c)
                if L < 3.2: continue
                nx, nz = (c[1] - a[1]) / L, -(c[0] - a[0]) / L; mx, mz = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2; cl = []
                for k in (1, 2, 3, 4.5, 6, 8, 10, 12):
                    v = at(mx + nx * k, mz + nz * k)
                    if v == 3: break
                    cl.append(1 if v == 1 else 2 if ped(mx + nx * k, mz + nz * k) and k <= 8 else 0)
                if len(cl) < 3 or not any(cl): continue
                Ls.append(LineString([a, c])); K.append((bi, ri, i, 0 if 1 in cl or 2 in cl[:4] else 3))
    tr = STRtree(Ls); SW = collections.defaultdict(list); lost = 0
    for x, z, k in D['shops']:
        p = Point(x, z); best = None
        for j in tr.query(p.buffer(18)):
            l = Ls[j]; s = l.distance(p) + K[j][3] - (5 if SOL[K[j][0]]['q'].contains(p) else 0)
            if best is None or s < best[0]: best = (s, j)
        if best is None: lost += 1; continue
        SW[K[best[1]][:3]].append((Ls[best[1]].project(p), k))
    return ped, dict(SW), lost
if __name__ == '__main__':                                  # python city_fronts.py -2,0 : what it would do, from the last plan
    import pickle, sys, time; t = time.time(); B = tuple(int(v) for v in sys.argv[1].split(',')); D = json.load(open(HERE + '/../osm/built/D_%d_%d.json' % B)); pl = pickle.load(open(HERE + '/../osm/blocks/plan_%d_%d.pkl' % B, 'rb')); C, PX, X0, Z0, X1, Z1 = [pl[k] for k in ('CLS', 'PX', 'X0', 'Z0', 'X1', 'Z1')]; h, w = C.shape
    at = lambda x, z: int(C[int((z - Z0) * PX), int((x - X0) * PX)]) if 0 <= (x - X0) * PX < w and 0 <= (z - Z0) * PX < h else 0
    rings = lambda q: [[tuple(c) for c in list(r.coords)[:-1]] for r in [q.exterior, *q.interiors]]
    ped, SW, lost = fronts(B, D, pl['SOL'], at, (X0, Z0, X1, Z1), rings); print('walls with shops', len(SW), 'shops placed', sum(map(len, SW.values())), 'nowhere', lost, 'seconds', round(time.time() - t, 1)); print(collections.Counter(pl['SOL'][k[0]]['style'][0] for k in SW), collections.Counter(min(6, len(v)) for v in SW.values()))
    for n, x, z in (('Gerrard', -3645, -610), ('Carnaby', -4170, -750), ('Piazza W', -3130, -625), ('Horse Guards', -3560, 250), ('Green Park', -4450, -20)): print(n, ped(x, z), 'shop walls within 40 m', sum(math.dist(pl['SOL'][k[0]]['q'].exterior.coords[0], (x, z)) < 40 for k in SW))
