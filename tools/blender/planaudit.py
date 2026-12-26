"""Planning and clipping audit of London, from the finished plan:  DUMP=1 bash run_city.sh 170; python planaudit.py
Heights, access and street sense: the things propaudit.py (footprints) does not look at. Worst places go to planaudit.json"""
import pickle, math, json, os, collections, numpy as np, cv2, shapely
from shapely.geometry import Point, Polygon, LineString; from shapely import STRtree
HERE = os.path.dirname(os.path.abspath(__file__)); G = pickle.load(open(HERE + '/plan_dump.pkl', 'rb')); globals().update(G); bad = collections.OrderedDict()
def say(k, L, n=None): bad[k] = L; print(f'{len(L):5d} {k}', f'(of {n})' if n else '', [tuple(round(v, 1) if isinstance(v, float) else v for v in q) for q in L[:3]])
IJ = lambda x, z: (int((z - Z0) * PX), int((x - X0) * PX)); H_, W_ = CLS.shape; at = lambda x, z: (lambda i, j: int(CLS[i, j]) if 0 <= i < H_ and 0 <= j < W_ else 9)(*IJ(x, z))
def rect(x, z, w, d, a): c, s = math.cos(a), math.sin(a); return Polygon([(x + u * c + v * s, z - u * s + v * c) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])
low = [b for b in SOL if b['mh'] < 2.5 and b['c'] != 'roof']; LT = STRtree([b['q'] for b in low]); AT = STRtree([b['q'] for b in SOL]); inmap = lambda x, z: X0 + 3 < x < X1 - 3 and Z0 + 3 < z < Z1 - 3
nearest = lambda T, P, m=40: (lambda r: float(r[1][0]) if len(r[1]) else 99.)(T.query_nearest(P, max_distance=m, return_distance=True, all_matches=False))
trees = [(k, *q) for k in ('tree_a', 'tree_b', 'tree_c') for q in PROPS.get(k, [])]; CR = dict(tree_a=3.1, tree_b=2.5, tree_c=3.6); TT = STRtree([Point(t[1], t[3]) for t in trees])
# 1 cars parked off the street: can a car get there? (2.6 m of clear width from a road, not across grass, water or steps)
shapely.prepare(viaA); ob = np.isin(CLS, (2, 3, 4)).astype(np.uint8)
for k, r in dict(tree_a=.3, tree_b=.3, tree_c=.3, bench=.8, shelter=1.5, cabinet=.6, phonebox=.6, postbox=.4, lamp_globe=.2, lamp_low=.2, lamp_sod=.2, lamp_pale=.2).items():
    for q in PROPS.get(k, []): i, j = IJ(q[0], q[2]); cv2.circle(ob, (j, i), max(0, int(r * PX)), 1, -1)
fr = (cv2.distanceTransform(1 - ob, cv2.DIST_L2, 5) / PX > 1.2).astype(np.uint8); n, lab = cv2.connectedComponents(fr); ids = np.unique(lab[(CLS == 1) & (fr > 0)], return_counts=True); okl = set(ids[0][ids[1] > 4000].tolist()) - {0}
cars = [(k, *q) for k, v in PROPS.items() if k.startswith('car_') for q in v if q[1] > 0]; reach = np.isin(lab, list(okl)) if 'ACC' not in G else (ACC & (fr > 0)); L = []; near_ = cv2.distanceTransform((~reach).astype(np.uint8), cv2.DIST_L2, 5) / PX
for c in cars:
    i, j = IJ(c[1], c[3]); 
    if near_[i, j] > 2.4: L.append((c[1], c[3]))
say('parked where no car could drive in', L, len(cars))
wat = cv2.distanceTransform((CLS != 2).astype(np.uint8), cv2.DIST_L2, 5) / PX; say('parked on the river walk (<14 m from water)', [(c[1], c[3]) for c in cars if wat[IJ(c[1], c[3])] < 14], len(cars)); say('parked inside the Tower of London', [(c[1], c[3]) for c in cars if 30 < c[1] < 310 and -330 < c[3] < -100])
# 2 trees
L = [(t[1], t[3], round(nearest(LT, Point(t[1], t[3])), 2)) for t in trees if inmap(t[1], t[3])]; say('tree trunk under 2 m from a wall', [q for q in L if q[2] < 2], len(trees))
heads = [(l[0], l[1], l[2], l[3]) for l in LAMPS if l[3] in ('sod', 'low', 'pale', 'globe')]; L = []
for x, y, z, k in heads:
    for i in TT.query(Point(x, z).buffer(3.4)):
        t = trees[i]; s = t[5]; d = math.hypot(t[1] - x, t[3] - z)
        if d < CR[t[0]] * s * .8 and 2.4 * s < y < 7.5 * s: L.append((x, z, k, t[0], round(d, 1))); break
say('lamp head inside a tree', L, len(heads)); L = []
for i, t in enumerate(trees):
    for j in TT.query(Point(t[1], t[3]).buffer(2.4)):
        if j > i and math.hypot(t[1] - trees[j][1], t[3] - trees[j][3]) < 2.2: L.append((t[1], t[3]))
say('trees grown into each other', L)
L = []
for t in trees:
    q = [p for p, H in POSTED if p.contains(Point(t[1], t[3])) and H < 9 * t[5]]
    if q or viaD.contains(Point(t[1], t[3])): L.append((t[1], t[3]))
say('tree under a canopy or deck', L)
# 3 street furniture that belongs by the kerb
KB = road.boundary; shapely.prepare(KB)
for k, m in dict(shelter=3.5, postbox=4.5, phonebox=6, signal=1.6, belisha=1.6).items(): say(f'{k} further than {m} m from any kerb', [(q[0], q[2], round(KB.distance(Point(q[0], q[2])), 1)) for q in PROPS.get(k, []) if KB.distance(Point(q[0], q[2])) > m], len(PROPS.get(k, [])))
allp = [(k, *q) for k, v in PROPS.items() if not k.startswith(('car_', 'lamp_', 'aerial', 'ac', 'belisha', 'signal', 'barrier')) for q in v]; PT = STRtree([Point(q[1], q[3]) for q in allp])
def on(c, s): s = min(max(s, 0), c['L']); i = min(max(int(np.searchsorted(c['s'], s, 'right')) - 1, 0), len(c['p']) - 2); a, b = c['p'][i], c['p'][i + 1]; L = max(math.dist(a, b), 1e-6); t = (s - c['s'][i]) / L; tx, tz = (b[0] - a[0]) / L, (b[1] - a[1]) / L; return a[0] + tx * L * t, a[1] + tz * L * t, tx, tz
L = []
for ci, s, *_ in ZEB + MIDS:
    c = CHN[ci]; x, z, tx, tz = on(c, s)
    for sd in (-1, 1):
        o = sd * (next((o for o in np.arange(c['w'] / 2 - .5, c['w'] / 2 + 6, .25) if at(x - tz * sd * o, z + tx * sd * o) != 1), c['w'] / 2) + 1.1); X, Z = x - tz * o, z + tx * o; g = rect(X, Z, 2.6, 2.2, math.atan2(-tz, tx)); q = [allp[i][0] for i in PT.query(g.buffer(.5)) if g.buffer(.3).contains(Point(allp[i][1], allp[i][3]))]
        if q: L.append((X, Z, q[0]))
        if at(X, Z) not in (0,): L.append((X, Z, 'no footway: class %d' % at(X, Z)))
say('crossing that lands on something', L, 2 * len(ZEB + MIDS))
# 4 buildings
say('building standing in the river', [(b['q'].centroid.x, b['q'].centroid.y, round(b['q'].intersection(water).area)) for b in SOL if b['c'] != 'roof' and not b['x'] and b['q'].intersects(water) and b['q'].intersection(water).area > 4])
say('building in the carriageway below 4.5 m', [(b['q'].centroid.x, b['q'].centroid.y, round(b['q'].intersection(road).area, 1), b['mh']) for b in SOL if b['mh'] < 4.5 and b['c'] != 'roof' and b['q'].intersection(road).area > 1])
L = []
for i, b in enumerate(SOL):
    if b['mh'] < 1 or b['c'] == 'roof' or b['q'].intersects(viaA.buffer(.5)): continue
    s = shapely.union_all([SOL[j]['q'].intersection(b['q']) for j in AT.query(b['q']) if j != i and SOL[j]['h'] >= b['mh'] - .7 and SOL[j]['mh'] < b['mh']]).area / b['q'].area
    if s < .12: L.append((b['q'].centroid.x, b['q'].centroid.y, round(b['mh'], 1), round(b['h'], 1), round(b['q'].area), round(s, 2)))
say('raised block resting on nothing', sorted(L, key=lambda q: -q[4]), sum(b['mh'] >= 1 for b in SOL))
say('building over the railway in the path of trains', [(b['q'].centroid.x, b['q'].centroid.y, round(b['mh'], 1), round(b['h'], 1)) for b in SOL if b['c'] != 'roof' and not b['x'] and b['h'] > 8 and b['mh'] < 12 and b['q'].intersection(viaA).area > 3])
say('sliver of a building (<9 m2, over 4 m high)', [(b['q'].centroid.x, b['q'].centroid.y, round(b['q'].area, 1), round(b['h'], 1)) for b in SOL if b['q'].area < 9 and b['h'] - b['mh'] > 4 and b['c'] != 'roof' and not b['x'] and b['style'][0] != 'castle'])
# 5 shop canopies (estate parades: 2.4 m deep at 3.36 m) and shopfronts
can = []
for x, z, a, w, d, k, *_ in ROOMS:
    cx, cz = x + w / 2 * math.cos(a), z - w / 2 * math.sin(a); f = lambda o: (cx + math.sin(a) * o, cz + math.cos(a) * o); c = [at(*f(o)) for o in (1, 2)]
    if c[0] != 0: can.append((cx, cz, k, 'opens onto class %d' % c[0]))
say('shop door that does not open onto paving', can, len(ROOMS))
say('flats entrance facing a wall within 2.5 m', [(x, z) for x, z, nx, nz in DOORS if any(at(x + nx * d, z + nz * d) == 3 for d in (1.2, 1.8, 2.4))], len(DOORS))
# 6 air-conditioning boxes
L = []
for x, y, z, a, s in PROPS.get('ac', []):
    i = AT.query_nearest(Point(x - math.sin(a) * .15, z - math.cos(a) * .15), max_distance=1.5, all_matches=False)
    if not len(i): L.append((x, z, y, 'no wall')); continue
    b = SOL[int(i[0])]
    if b['h'] < y + .7: L.append((x, z, round(y, 1), 'wall only %.1f high' % b['h']))
say('air-con box above its wall or on nothing', L, len(PROPS.get('ac', [])))
# 7 ground use
a_ = {k: round(g.area) for k, g in dict(footway=pv, lawn=lawn, yard=yard, road=road).items()}; print('ground m2', a_, 'parks', {k: round(g.area) for k, g in GR.items()}, '| buildings', round(sum(b['q'].area for b in low)))
big = sorted(((round(q.area), round(q.representative_point().x), round(q.representative_point().y)) for q in shapely.get_parts(yard)), reverse=True); print('biggest tarmac yards', big[:8])
json.dump(bad, open(HERE + '/planaudit.json', 'w'), default=float)
