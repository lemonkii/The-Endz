"""What the map data says stands in London that the game may not show.  python placecount.py   |   python placecount.py <x> <z> <metres> : everything named near a point"""
import gzip, json, glob, math, os, re, sys, collections
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); KX = 111320 * math.cos(math.radians(51.50625))
KEYS = ('leisure', 'sport', 'club', 'tourism', 'historic', 'amenity', 'railway', 'man_made', 'waterway', 'natural', 'landuse', 'playground', 'attraction', 'public_transport')
def pos(e):
    g = e.get('geometry') or [p for m in e.get('members', []) for p in (m.get('geometry') or [])]
    if 'lat' in e: g = [e]
    g = [p for p in g if p]
    return None if not g else ((sum(p['lon'] for p in g) / len(g) + .0785) * KX, (51.50625 - sum(p['lat'] for p in g) / len(g)) * 110540)
def one(f):
    E = json.load(gzip.open(f)); E = E.get('elements', E) if isinstance(E, dict) else E; out = {}
    for e in E:
        t = e.get('tags') or {}; k = [(a, t[a]) for a in KEYS if a in t]
        if k or 'name' in t and 'building' in t:
            p = pos(e)
            if p: out[e['type'], e['id']] = (round(p[0]), round(p[1]), t.get('name', ''), k, t.get('building:levels', ''), t.get('building', ''))
    return out
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8'); A = {}
    with ProcessPoolExecutor(6) as X: [A.update(o) for o in X.map(one, glob.glob(H + '/raw/b_*.json.gz'))]
    if len(sys.argv) > 3:
        x, z, r = map(float, sys.argv[1:4]); [print(*v) for v in sorted(A.values(), key=str) if math.dist(v[:2], (x, z)) < r and (v[2] or v[3][0][0] not in ('amenity', 'natural'))]
    else: C = collections.Counter(k for v in A.values() for k in v[3]); print(len(A), 'things'); print(*[f'{a}={b} {n}' for (a, b), n in C.most_common(110)], sep=', ')
