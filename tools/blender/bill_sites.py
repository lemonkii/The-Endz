"""Where billboards can stand: against side walls that look on to open ground near a main road, never on a front, a door, a tree or a lamp. Reads the finished plans of every block, writes js/data/bills.js: [x, z, yaw, design]
python bill_sites.py"""
import pickle, glob, math, os, sys, json, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MAIN = ('primary', 'secondary', 'tertiary', 'trunk', 'primary_link', 'trunk_link'); W, H, D = 6.5, 6.6, .62
def job(f):
    from shapely.geometry import LineString, Point, Polygon, box
    from shapely.strtree import STRtree
    d = pickle.load(open(f, 'rb')); C, PX, X0, Z0 = d['CLS'], d['PX'], d['X0'], d['Z0']; RH, RW = C.shape; at = lambda x, z: C[min(RH - 1, max(0, int((z - Z0) * PX))), min(RW - 1, max(0, int((x - X0) * PX)))]
    R = [(LineString(r['p']), r['w']) for r in d['ROADS'] if r['k'] in MAIN and len(r['p']) > 1]; rt = STRtree([r[0] for r in R]) if R else None; S = d['SOL']; tr = STRtree([b['q'] for b in S]); no = [d[k] for k in ('ESTR', 'EREG', 'MREG') if not d[k].is_empty]
    small = [(x, z) for x, z, w, dd, r, a, b in d['COL'] if max(w, dd) < 2.6] + [(a[0], a[1]) for a in d['MOUTHS']] + [(a[0], a[2]) for a in d['LAMPS']]; small += [(a[0], a[1] if n.startswith('car') is None else a[2]) for n, L in d['PROPS'].items() for a in L]; P = np.array(small, np.float32); DR = np.array([(a[0], a[1]) for a in d['DOORS']] + [(a[0], a[1]) for a in d['MOUTHS']] or [(1e9, 1e9)], np.float32); o = []
    if rt is None: return o
    for bi, b in enumerate(S):
        if b['x'] or b['c'] == 'roof' or b['mh'] > .5 or b['h'] < 7.4 or b['h'] > 24 or b['style'][0] not in ('parade', 'terrace', 'flats', 'ware', 'town', 'estate') or b['q'].geom_type != 'Polygon': continue
        q = list(b['q'].exterior.coords)[:-1]
        for i in range(len(q)):
            a, c = q[i], q[(i + 1) % len(q)]; L = math.dist(a, c)
            if not 7.2 < L < 17: continue
            nx, nz = (c[1] - a[1]) / L, -(c[0] - a[0]) / L; mx, mz = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2; ux, uz = (c[0] - a[0]) / L, (c[1] - a[1]) / L
            if at(mx + nx * 1.2, mz + nz * 1.2) == 3: nx, nz = -nx, -nz
            foot = [at(mx + ux * s + nx * k, mz + uz * s + nz * k) for s in (-3.3, -1.7, 0, 1.7, 3.3) for k in (.5, 1.0, 1.6, 2.4, 3.4)]
            if any(v not in (0, 4) for v in foot) or any(at(mx + nx * k, mz + nz * k) == 3 for k in (5, 7, 9)) or b['style'][0] in ('parade', 'terrace', 'town') and any(at(mx + ux * s + nx * k, mz + uz * s + nz * k) == 1 for s in (-3, 0, 3) for k in (2, 3, 4.5, 6, 8, 10, 12, 14)) or at(mx - nx * 1.5, mz - nz * 1.5) != 3: continue
            p = Point(mx + nx * 1.2, mz + nz * 1.2); j = rt.query_nearest(p); r, w = R[int(j[0])]; e = r.interpolate(r.project(p)); dist = math.dist((e.x, e.y), (p.x, p.y)); vx, vz = (e.x - p.x) / max(dist, .1), (e.y - p.y) / max(dist, .1)
            if not 6 < dist < 24 or vx * nx + vz * nz < -.1: continue
            see = 0                                          # who sees it: points along the road, up to 45 m off, with nothing in the way
            for s in range(-45, 46, 15):
                g = r.interpolate(r.project(p) + s); t = LineString([(p.x + nx * .6, p.y + nz * .6), (g.x, g.y)])
                if (g.x - p.x) * nx + (g.y - p.y) * nz > .30 * t.length and not len(tr.query(t, predicate='intersects')): see += 1
            if see < 4: continue
            cx, cz = mx + nx * .45, mz + nz * .45; rel = P - (cx, cz); u, v = rel @ (ux, uz), rel @ (nx, nz)
            if ((np.abs(u) < 4.2) & (v > -1) & (v < 3.4)).any() or (np.hypot(*(DR - (cx, cz)).T) < 5).any() or any(g.distance(Point(cx, cz)) < 12 for g in no): continue
            o.append((see + (24 - dist) / 24, round(mx + nx * (D / 2 + .06), 2), round(mz + nz * (D / 2 + .06), 2), round(math.atan2(nx, nz), 4)))
    return o
if __name__ == '__main__':
    F = [HERE + '/plan_dump.pkl'] + sorted(glob.glob(HERE + '/../osm/blocks/plan_*.pkl'))
    with ProcessPoolExecutor(6) as ex: A = [q for L in ex.map(job, F) for q in L]
    A.sort(reverse=True); K = []; [K.append(q) for q in A if all(math.dist(q[1:3], k[1:3]) > 260 for k in K)]; K.sort(key=lambda q: (q[1] // 400, q[2])); out = [[q[1], q[2], q[3], (i * 3 + int(q[1] // 400)) % 8] for i, q in enumerate(K)]
    open(HERE + '/../../js/data/bills.js', 'w', encoding='utf8', newline='\n').write('// billboards: x, z, yaw, design. Made by tools/blender/bill_sites.py\nexport default ' + json.dumps(out, separators=(',', ':')) + ';\n'); print(len(A), 'places,', len(K), 'kept'); print(K[::max(1, len(K) // 12)])
