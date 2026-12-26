"""The big railway stations as they stand on the map: outline, platforms, which way the tracks run. python stations.py  writes stations.json, which city.py reads (city_station.py builds them).
Only what the map knows is taken from it; where the doors are and how each hall is laid out is in PLAN below."""
import json, math, os, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from raws import near, HERE
r1 = lambda v: round(v, 2)
# key: block, a point inside, name, True = the tracks are up on arches, which way the tracks leave (x, z)
PLAN = dict(
    waterloo=dict(b=(-1, 0), at=(-2433, 423), n='WATERLOO', up=True, d=(-.64, .77)),
    charing=dict(b=(-2, 0), at=(-3163, -171), n='CHARING CROSS', up=True, d=(.766, .643)),
    cannon=dict(b=(0, 0), at=(-847, -458), n='CANNON STREET', up=True, d=(-.292, .956)),
    fenchurch=dict(b=(0, 0), at=(67, -560), n='FENCHURCH STREET', up=True, d=(.956, .292)),
    euston=dict(b=(-2, -1), at=(-3881, -2511), n='EUSTON', up=False, d=(-.574, -.819)),
    paddington=dict(b=(-3, -1), at=(-6848, -1205), n='PADDINGTON', up=False, d=(-.649, -.760)),
    liverpool=dict(b=(0, -1), at=(-207, -1366), n='LIVERPOOL STREET', up=False, d=(.326, -.946), low=True),
    victoria=dict(b=(-2, 1), at=(-4551, 1213), n='VICTORIA', up=False, d=(-.454, .891), more=[(-4540, 1244), (-4508, 1270), (-4648, 1302), (-4535, 1091)], long=400),
    marylebone=dict(b=(-3, -1), at=(-5864, -1810), n='MARYLEBONE', up=False, d=(-.276, -.961), more=[(-5883, -1926), (-5855, -1911), (-5815.9, -1808.3)]))
def main():
    out = {}
    for k, s in PLAN.items():
        best = None; plats = []; ent = []
        more = []
        for e, t, q in near(*s['at'], s.get('long', 330), s['b']):
            if e == 'poly' and 'building' in t and any(q.distance(Point(m)) < 1 for m in s.get('more', [])) and q.area < 20000: more.append(q)
            if e == 'poly' and t.get('building') in ('train_station', 'transportation', 'yes', 'roof') and q.contains(Point(s['at'])) and (best is None or q.area > best.area): best = q
            if 'platform' in (t.get('railway'), t.get('public_transport')) and 'bus' not in t and 'highway' not in t and (s.get('low') and t.get('layer') == '-1' and e == 'poly' or not t.get('layer', '0').startswith('-') and t.get('tunnel') != 'yes' and not (t.get('level') or '0').startswith('-')) and e in ('poly', 'line'): plats.append((e, t.get('ref') or t.get('name') or '', q))
            if e == 'node' and ('entrance' in t or t.get('railway') in ('subway_entrance', 'train_station_entrance')): ent.append((t.get('railway') or t.get('entrance'), t.get('name') or t.get('ref') or '', q))
        if best is None: print(k, 'NO OUTLINE'); continue
        if more: best = unary_union([best, *more]).buffer(1.5, join_style='mitre').buffer(-1.5, join_style='mitre'); best = max(getattr(best, 'geoms', [best]), key=lambda g: g.area); best = Polygon(best.exterior)
        o = best.buffer(2); P = []
        for e, n, q in plats:
            g = q if e == 'poly' else q.buffer(3.2, cap_style='flat')
            if g.distance(o) < 1 and g.length > 200 and g.area > 150: P.append((n, g))
        rl = []                                            # its own tracks, where the map calls them covered or in a tunnel and blocks.py therefore leaves them out
        for e, t, q in near(*s['at'], s.get('long', 330), s['b']):
            if e == 'line' and t.get('railway') == 'rail' and not s['up'] and (t.get('tunnel') not in (None, 'no') or (t.get('layer') or '0').startswith('-')) and t.get('layer', '0') in ('0', '-1') and any(q.distance(g) < 4 for n, g in P):
                rl += [[[r1(a), r1(b)] for a, b in g.coords] for g in getattr(q.intersection(best.buffer(6)), 'geoms', [q.intersection(best.buffer(6))]) if g.geom_type == 'LineString' and g.length > 2]
        print(k, 'outline', round(best.area), 'platforms', [(n, round(g.area), round(g.length / 2)) for n, g in P]); print('   ', [(a, n, round(q.x, 1), round(q.y, 1), round(q.distance(best.exterior), 1)) for a, n, q in ent if q.distance(best) < 25])
        out[k] = dict(b=s['b'], n=s['n'], up=s['up'], d=s['d'], rail=rl, out=[[r1(v) for v in p] for p in best.exterior.coords[:-1]], plat=[[n, [[r1(v) for v in p] for p in g.simplify(.15).exterior.coords[:-1]]] for n, g in P])
    json.dump(out, open(HERE + '/stations.json', 'w'), separators=(',', ':'))
if __name__ == '__main__': main()
