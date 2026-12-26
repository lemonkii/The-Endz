"""The raw map data, in the game's own metres. for kind, tags, shape in near(x, z, r): every tagged thing round a point. kind = node, line, poly (relations are joined up into polygons)"""
import gzip, json, os, functools
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from grid import P, cells, rect
HERE = os.path.dirname(os.path.abspath(__file__)); pts = lambda g: [P(p['lat'], p['lon']) for p in g if p]
fix = lambda q: q if q.is_valid else q.buffer(0)
@functools.lru_cache(4)
def load(i, j):
    f = f'{HERE}/raw/b_{i}_{j}.json.gz'; return json.load(gzip.open(f, 'rt', encoding='utf8'))['elements'] if os.path.exists(f) else []
def shapes(i, j, want=lambda t: True):                     # everything the raw file of one block holds
    for e in load(i, j):
        t = e.get('tags')
        if not t or not want(t): continue
        if e['type'] == 'node': yield 'node', t, Point(P(e['lat'], e['lon'])), e['id']; continue
        if e['type'] == 'way':
            g = pts(e.get('geometry') or [])
            if len(g) < 2: continue
            if len(g) > 3 and g[0] == g[-1] and t.get('area') != 'no' and not ('highway' in t and t.get('area') != 'yes') and 'barrier' not in t: yield 'poly', t, fix(Polygon(g)), e['id']
            else: yield 'line', t, LineString(g), e['id']
        elif e['type'] == 'relation':
            o = [LineString(pts(m['geometry'])) for m in e['members'] if m.get('geometry') and len(m['geometry']) > 1 and m.get('role') in ('outer', '', 'outline')]; n = [LineString(pts(m['geometry'])) for m in e['members'] if m.get('geometry') and len(m['geometry']) > 1 and m.get('role') == 'inner']
            g = unary_union(list(polygonize(unary_union(o)))) if o else Polygon(); h = unary_union(list(polygonize(unary_union(n)))) if n else Polygon()
            if not g.is_empty: yield 'poly', t, fix(g.difference(h)) if g.geom_type != 'GeometryCollection' else g, e['id']
def near(x, z, r, block):
    c = Point(x, z); seen = set()
    for k, t, q, n in shapes(*block):
        if (k, n) in seen or q.distance(c) > r: continue
        seen.add((k, n)); yield k, t, max(q.geoms, key=lambda g: g.area) if q.geom_type == 'MultiPolygon' else q
