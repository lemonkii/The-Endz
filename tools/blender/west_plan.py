"""Where the extra things of Westminster, Soho and Mayfair go, from the map: theatre and cinema fronts, strings of lights across the narrow streets, the Chinatown gate, the pillar at Seven Dials, the Cenotaph, the gates of Downing Street and the market hall. Reads the block's plan, writes west_plan.json for shot_w.py and city.py. python west_plan.py"""
import gzip, json, math, pickle, os, shapely
from shapely.geometry import Polygon, Point, LineString
from shapely import STRtree
HERE = os.path.dirname(os.path.abspath(__file__)); KX = 111320 * math.cos(math.radians(51.50625)); P = lambda la, lo: ((lo + .0785) * KX, (51.50625 - la) * 110540)
E = json.load(gzip.open(HERE + '/../osm/raw/b_-2_0.json.gz')); E = E.get('elements', E); pl = pickle.load(open(HERE + '/../osm/blocks/plan_-2_0.pkl', 'rb')); C, PX, X0, Z0, X1, Z1 = [pl[k] for k in ('CLS', 'PX', 'X0', 'Z0', 'X1', 'Z1')]
at = lambda x, z: int(C[int((z - Z0) * PX), int((x - X0) * PX)]) if X0 < x < X1 and Z0 < z < Z1 else -1
S = [b for b in pl['SOL'] if b['c'] != 'roof' and b['mh'] < 1]; tr = STRtree([b['q'] for b in S]); O = dict(fronts=[], strings=[])
for e in E:                                                 # theatres and cinemas: the longest wall with a street in front of it
    t = e.get('tags', {}); g = e.get('geometry')
    if e['type'] != 'way' or not g or t.get('amenity') not in ('theatre', 'cinema') and t.get('name') not in ('Empire Cinemas', 'Prince of Wales Theatre') or not t.get('building'): continue
    q = Polygon([P(p['lat'], p['lon']) for p in g]).buffer(0)
    if q.is_empty or q.area < 180 or not (X0 + 30 < q.centroid.x < X1 - 30 and Z0 + 30 < q.centroid.y < Z1 - 30): continue
    near = [S[i] for i in tr.query(q) if S[i]['q'].intersection(q).area > .35 * min(q.area, S[i]['q'].area)]; best = None
    for b in near:                                          # the walls as the game has them, not as the map draws them
        c = list(shapely.geometry.polygon.orient(b['q'].simplify(.35), 1.).exterior.coords)
        for a, d in zip(c, c[1:]):
            L = math.dist(a, d); nx, nz = (d[1] - a[1]) / max(L, .01), -(d[0] - a[0]) / max(L, .01); m = ((a[0] + d[0]) / 2, (a[1] + d[1]) / 2); 
            if L < 5.5: continue
            cl = [at(m[0] + nx * k, m[1] + nz * k) for k in (1, 2, 3, 4, 5.5, 7, 9, 12)]; op = next((i for i, v in enumerate(cl) if v == 3), 8)
            if op < 4 or cl[0] == 1: continue
            s = min(L, 16) + (9 if 1 in cl[:op] else 0) + op
            if best is None or s > best[0]: best = (s, m[0], m[1], math.atan2(nx, nz), L, b['h'], next((k for k, v in zip((1, 2, 3, 4, 5.5, 7, 9, 12), cl) if v == 1), 9))
    if best: O['fronts'].append([round(v, 3) for v in best[1:]] + [t.get('amenity', 'cinema'), t.get('name', '-')])
def wall_at(x, z, dx, dz, far=16):                          # how far to the nearest wall that way
    l = LineString([(x, z), (x + dx * far, z + dz * far)]); d = [l.intersection(S[i]['q']).distance(Point(x, z)) for i in tr.query(l, predicate='intersects')]; return min(d) if d else None
def strings(names, step, kind):
    for e in E:
        t = e.get('tags', {})
        if e['type'] != 'way' or t.get('name') not in names or not t.get('highway'): continue
        l = LineString([P(p['lat'], p['lon']) for p in e['geometry']]); s = step / 2
        while s < l.length:
            a, b = l.interpolate(s), l.interpolate(min(l.length, s + .5)); s += step; L = a.distance(b) or 1; ux, uz = (b.x - a.x) / L, (b.y - a.y) / L; r, q = wall_at(a.x, a.y, -uz, ux), wall_at(a.x, a.y, uz, -ux)
            if r and q and 5 < r + q < 20 and at(a.x, a.y) not in (3, -1): O['strings'].append([kind, *[round(v, 2) for v in (a.x - uz * r, a.y + ux * r, a.x + uz * q, a.y - ux * q)]])
strings(('Gerrard Street', 'Lisle Street', 'Gerrard Place', 'Newport Place', 'Newport Court', 'Macclesfield Street'), 9, 'lantern'); strings(('Carnaby Street', 'Kingly Court', 'Ganton Street', 'Neal Street', 'Monmouth Street', 'South Molton Street', 'Berwick Street', 'Shepherd Market'), 14, 'bulbs')
gx, gz = -3694.3, -524.3; ux, uz = .37, .93; r, q = wall_at(gx, gz, -uz, ux, 25), wall_at(gx, gz, uz, -ux, 25); O['gate'] = [gx, gz, math.atan2(ux, uz), r, q]; O['dials'] = [-3360.3, -831.7]; O['cenotaph'] = [-3297.5, 392.4]; O['downing'] = [-3316, 339.5]
mk = next(e for e in E if e['id'] == 633369346); O['market'] = [[round(v, 2) for v in P(p['lat'], p['lon'])] for p in mk['geometry']]
D = json.load(open(HERE + '/../osm/built/D_-2_0.json')); MK = Polygon(O['market']).buffer(.6); low = []; O['halls'] = []; ring = None
for b in D['parts']:                                        # the market's own parts: what stands on the ground, the two glazed halls, the colonnade
    q = Polygon(b['p'][0], b['p'][1:]).buffer(0)
    if not MK.contains(q.centroid): continue
    if (b.get('mh') or 0) < 1: low.append(q)
    if b.get('mh') == 14:
        c = list(shapely.minimum_rotated_rectangle(q).exterior.coords); u, v = max(zip(c, c[1:]), key=lambda t: math.dist(*t)); O['halls'].append([round(q.centroid.x, 2), round(q.centroid.y, 2), round(math.atan2(-(v[1] - u[1]), v[0] - u[0]), 4)])
low = shapely.union_all(low); O['cols'] = []; l = Polygon(O['market']).buffer(-.55, join_style='mitre').exterior; s_ = 0
while s_ < l.length:
    p = l.interpolate(s_); s_ += 3.4
    if low.distance(p) > 1.3: O['cols'].append([round(p.x, 2), round(p.y, 2)])
json.dump(O, open(HERE + '/west_plan.json', 'w'))
if __name__ == '__main__':
    for f in O['fronts']: print(f[-1][:26].encode('ascii', 'replace').decode(), f[:6])
    import collections; print(collections.Counter(s[0] for s in O['strings']), 'gate', O['gate']); q = Polygon(O['market']); m = shapely.minimum_rotated_rectangle(q); c = list(m.exterior.coords); print('market', round(q.area), [round(v, 1) for v in (math.dist(c[0], c[1]), math.dist(c[1], c[2]))], [(round(x, 1), round(z, 1)) for x, z in c[:4]], len(O['market'])); print([(round(x), round(z)) for x, z in O['market']])
    print('halls', O['halls'], 'columns', len(O['cols']))
    for n in () and ('dials', 'cenotaph', 'downing'): x, z = O[n][:2]; print(n, [''.join(str(at(x + i * 2, z + j * 2)) for i in range(-10, 11)) for j in range(-8, 9)])
