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
    charing=dict(b=(-1, 0), at=(-3163, -171), n='CHARING CROSS', up=True, d=(.5, .87)),
    cannon=dict(b=(-1, 0), at=(-847, -458), n='CANNON STREET', up=True, d=(-.3, .95)),
    fenchurch=dict(b=(0, 0), at=(67, -560), n='FENCHURCH STREET', up=True, d=(.95, .3)),
    euston=dict(b=(-2, -1), at=(-3881, -2511), n='EUSTON', up=False, d=(-.6, -.8)),
    paddington=dict(b=(-3, -1), at=(-6848, -1205), n='PADDINGTON', up=False, d=(-.8, -.6)),
    liverpool=dict(b=(0, -1), at=(-207, -1366), n='LIVERPOOL STREET', up=False, d=(.1, -1)),
    victoria=dict(b=(-2, 0), at=(-4551, 1213), n='VICTORIA', up=False, d=(.2, 1)),
    marylebone=dict(b=(-3, -1), at=(-5864, -1810), n='MARYLEBONE', up=False, d=(-.5, -.87)))
def main():
    out = {}
    for k, s in PLAN.items():
        best = None; plats = []; ent = []
        for e, t, q in near(*s['at'], 330, s['b']):
            if e == 'poly' and t.get('building') in ('train_station', 'transportation', 'yes', 'roof') and q.contains(Point(s['at'])) and (best is None or q.area > best.area): best = q
            if 'platform' in (t.get('railway'), t.get('public_transport')) and 'bus' not in t and 'highway' not in t and not t.get('layer', '0').startswith('-') and t.get('tunnel') != 'yes' and not (t.get('level') or '0').startswith('-') and e in ('poly', 'line'): plats.append((e, t.get('ref') or t.get('name') or '', q))
            if e == 'node' and ('entrance' in t or t.get('railway') in ('subway_entrance', 'train_station_entrance')): ent.append((t.get('railway') or t.get('entrance'), t.get('name') or t.get('ref') or '', q))
        if best is None: print(k, 'NO OUTLINE'); continue
        o = best.buffer(2); P = []
        for e, n, q in plats:
            g = q if e == 'poly' else q.buffer(3.2, cap_style='flat')
            if g.distance(o) < 1 and g.length > 80 and g.area > 150: P.append((n, g))
        print(k, 'outline', round(best.area), 'platforms', [(n, round(g.area), round(g.length / 2)) for n, g in P]); print('   ', [(a, n, round(q.x, 1), round(q.y, 1), round(q.distance(best.exterior), 1)) for a, n, q in ent if q.distance(best) < 25])
        out[k] = dict(b=s['b'], n=s['n'], up=s['up'], d=s['d'], out=[[r1(v) for v in p] for p in best.exterior.coords[:-1]], plat=[[n, [[r1(v) for v in p] for p in g.simplify(.15).exterior.coords[:-1]]] for n, g in P])
    json.dump(out, open(HERE + '/stations.json', 'w'), separators=(',', ':'))
if __name__ == '__main__': main()
