"""Is every street object standing where it should? Reads the finished city.glb: footprints against the ground map, each other and the shop doors.
python propaudit.py [file] -> counts, and the worst in propaudit.json"""
import json, struct, sys, os, gzip, math, io, collections
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else HERE + '/../../assets/london/city.glb'
b = open(F, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); J = J.get('extras', J); part = lambda k: b[28 + n + J['files'][k][0]:28 + n + J['files'][k][0] + J['files'][k][1]]; raw = gzip.decompress(part('gz')); arr = lambda r, t: np.frombuffer(raw, t, count=r[1] // np.dtype(t).itemsize, offset=r[0])
cls = cv2.imdecode(np.frombuffer(arr(J['img']['cls'], np.uint8).tobytes(), np.uint8), cv2.IMREAD_UNCHANGED); cls = cls if cls.ndim == 2 else cls[:, :, 0]; X0, Z0, X1, Z1 = J['extent']; PX = cls.shape[1] / (X1 - X0)
vals, cnt = np.unique(cls, return_counts=True); print('map', cls.shape, PX, dict(zip(vals.tolist(), cnt.tolist())))
sc = max(1, vals.max() // 4) if vals.max() > 8 else 1; C = cls // sc
def at(x, z): i, j = int((z - Z0) * PX), int((x - X0) * PX); return int(C[i, j]) if 0 <= i < C.shape[0] and 0 <= j < C.shape[1] else 9
SIZE = dict(cabinet=(1.0, .5), bin=(.5, .5), shelter=(3.4, 1.4), bench=(1.8, .6), postbox=(.5, .5), phonebox=(.95, .95), wheelie=(.6, .75), wheelie2=(.6, .75), eurobin=(1.3, 1.05), bags=(1.1, .8), lamp_sod=(.2, .2), lamp_pale=(.2, .2), lamp_low=(.2, .2), lamp_globe=(.2, .2), belisha=(.15, .15), signal=(.25, .25), tree_a=(.4, .4), tree_b=(.4, .4), tree_c=(.4, .4), barrier=(2.0, .5))
P = {k: arr(r[0], np.float32).reshape(-1, 5) for k, r in J['props'].items()}; bad = collections.defaultdict(list); G = collections.defaultdict(list); allp = []
rooms = J['rooms']; PL = json.loads(open(HERE + '/../../js/data/rooms.js', encoding='utf8').read().split('export default', 1)[1].strip().rstrip(';')); doors = []
for x, z, a, w, d, k in rooms: o = PL[k]; u = (o['dx'] + o['dw'] / 2) * w / o['W']; doors.append((x + u * math.cos(a), z - u * math.sin(a), a, o['dw'] * w / o['W']))
def rect(k, x, z, a, s=1, pad=0): w, d = SIZE[k]; w, d = w * s / 2 + pad, d * s / 2 + pad; c, n_ = math.cos(a), math.sin(a); return [(x + u * c + v * n_, z - u * n_ + v * c) for u, v in ((-w, -d), (w, -d), (w, d), (-w, d))]
def edge(r, n=4): return [(p[0] + (q[0] - p[0]) * t / n, p[1] + (q[1] - p[1]) * t / n) for p, q in zip(r, r[1:] + r[:1]) for t in range(n)]
def hit(p, q):
    for r in (p, q):
        for (ax, az), (bx, bz) in zip(r, r[1:] + r[:1]):
            nx, nz = bz - az, ax - bx; a = [u * nx + v * nz for u, v in p]; c = [u * nx + v * nz for u, v in q]
            if max(a) <= min(c) or max(c) <= min(a): return False
    return True
import pickle, shapely
from shapely.geometry import Polygon; from shapely import STRtree
GEO = pickle.load(open(HERE + '/place_geo.pkl', 'rb')); T = {k: (GEO[k], STRtree(GEO[k])) for k in ('road', 'wall', 'water')}
SIZE.update(cabinet=(1.1, .4), shelter=(3.6, 1.37), phonebox=(1, 1)); CAR = (1.75, 4.2); tot = collections.Counter(); L_ = []
for k, L in P.items():
    if k in SIZE or k.startswith('car_'): L_ += [(k, *q) for q in L.tolist()]
def box(k, x, z, a): w, d = SIZE.get(k, CAR); return Polygon(rect2(x, z, w, d, a))
def rect2(x, z, w, d, a): c, n_ = math.cos(a), math.sin(a); return [(x + u * c + v * n_, z - u * n_ + v * c) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
B = [box(k, x, z, a) for k, x, y, z, a, s in L_]; BT = STRtree(B); D_ = [Polygon(rect2(x + math.sin(a) * .7, z + math.cos(a) * .7, w, 1.35, a)) for x, z, a, w in doors]; DT = STRtree(D_)
for i, (k, x, y, z, a, s) in enumerate(L_):
    tot[k] += 1; g = B[i]; car = k.startswith('car_')
    for n_, what in (('road', 'in the road'), ('wall', 'in a wall'), ('water', 'in the water')):
        if n_ == 'road' and (car or k == 'barrier'): continue
        q, t = T[n_]; A_ = sum(g.intersection(q[j]).area for j in t.query(g))
        if A_ > .01: bad[what].append((k, x, z, round(A_, 2)))
    for j in BT.query(g):
        if j > i and g.intersection(B[j]).area > .01: bad['into another object'].append((k + '+' + L_[j][0], x, z, 1))
    if any(g.intersection(D_[j]).area > .01 for j in DT.query(g)): bad['blocking a shop door'].append((k, x, z, 1))
    if car and y < 0 and not any(g.buffer(-.2).within(q) for q in [shapely.union_all([T['road'][0][j] for j in T['road'][1].query(g.buffer(1))])]): bad['parked off the road'].append((k, x, z, round(a, 2)))
print('objects', sum(tot.values()), dict(tot))
for k, v in bad.items(): print(k, len(v), dict(collections.Counter(q[0] for q in v).most_common(9)))
json.dump({k: v for k, v in bad.items()}, open(HERE + '/propaudit.json', 'w'))
