"""Raw map data -> one block's plan (blocks/D_i_j.json), the same form city.py has always read, with some more in it. python blocks.py i,j [i,j ...]
A building belongs whole to the block its middle is in; the neighbour gets its outline ('foreign'), so nothing is ever cut at a seam."""
import json, gzip, math, sys, os
from collections import defaultdict, Counter
import shapely
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box as sbox
from shapely.ops import unary_union, polygonize
from shapely.geometry.polygon import orient
from shapely import STRtree, minimum_rotated_rectangle
from grid import *; import districts
HERE = os.path.dirname(os.path.abspath(__file__)); r1 = lambda v: round(v, 1)
def num(v, d=None):
    try: return float(str(v).replace('m', '').replace(';', ' ').replace(',', '.').split()[0])
    except Exception: return d
line = lambda g: [P(p['lat'], p['lon']) for p in g if p]
def polys(g): return [] if g is None or g.is_empty else [g] if g.geom_type == 'Polygon' else [p for q in getattr(g, 'geoms', []) for p in polys(q)]
def fix(q): return q if q.is_valid else q.buffer(0)
def enc(q, tol=.3):
    q = orient(q.simplify(tol), 1.)
    return None if q.is_empty or q.geom_type != 'Polygon' or q.area < 1 else [[[r1(x), r1(z)] for x, z in r.coords][:-1] for r in [q.exterior, *[h for h in q.interiors if Polygon(h).area > 2]]]
def encs(g, tol): return [e for e in (enc(p, tol) for p in polys(g)) if e]
def rel_poly(r):
    o = [LineString(line(m['geometry'])) for m in r['members'] if m.get('geometry') and len(m['geometry']) > 1 and m.get('role') in ('outer', '', 'outline')]; i = [LineString(line(m['geometry'])) for m in r['members'] if m.get('geometry') and len(m['geometry']) > 1 and m.get('role') == 'inner']
    g = unary_union(list(polygonize(unary_union(o)))) if o else Polygon(); h = unary_union(list(polygonize(unary_union(i)))) if i else Polygon(); return fix(g.difference(h)) if not g.is_empty else g
_riv = None
def thames():
    global _riv
    if _riv is None:
        f = HERE + '/blocks/thames.wkb'
        if os.path.exists(f): _riv = shapely.from_wkb(open(f, 'rb').read())
        else: E = json.load(gzip.open(HERE + '/raw/river.json.gz', 'rt', encoding='utf8'))['elements']; _riv = unary_union([fix(rel_poly(e)) for e in E if e['type'] == 'relation'] + [fix(Polygon(line(e['geometry']))) for e in E if e['type'] == 'way' and len(e.get('geometry', [])) > 3 and e['geometry'][0] == e['geometry'][-1]]); open(f, 'wb').write(shapely.to_wkb(_riv))
    return _riv
SKIP = {'footway', 'cycleway', 'path', 'steps', 'corridor', 'platform', 'proposed', 'construction', 'bridleway', 'track', 'elevator', 'bus_stop', 'raceway', 'services', 'rest_area', 'pedestrian'}; WID = {'motorway': 14, 'trunk': 13, 'primary': 11.5, 'secondary': 10, 'tertiary': 9, 'residential': 7, 'unclassified': 7, 'living_street': 5.5, 'service': 4.5, 'road': 7}; MAJ = {'trunk', 'primary', 'secondary', 'tertiary'}
SHOPMAP = {'fast_food': 'food', 'restaurant': 'food', 'cafe': 'cafe', 'pub': 'pub', 'bar': 'pub', 'pharmacy': 'pharmacy', 'convenience': 'offlicence', 'alcohol': 'offlicence', 'newsagent': 'offlicence', 'hairdresser': 'barber', 'beauty': 'barber', 'mobile_phone': 'phone', 'laundry': 'laundry', 'dry_cleaning': 'laundry', 'bookmaker': 'bookie', 'betting': 'bookie', 'vacant': 'shut', 'supermarket': 'offlicence'}
import landmarks as LMK
def block_(a): return block(*a)
def block(i, j):
    X0, Z0, X1, Z1 = rect(i, j); CLIP = sbox(X0, Z0, X1, Z1); NEAR = CLIP.buffer(85, join_style='mitre'); E = json.load(gzip.open(f'{HERE}/raw/b_{i}_{j}.json.gz', 'rt', encoding='utf8'))['elements']; ways = {e['id']: e for e in E if e['type'] == 'way' and e.get('geometry')}; nodes = [e for e in E if e['type'] == 'node']; rels = [e for e in E if e['type'] == 'relation' and 'members' in e]
    closed = lambda w: len(w['geometry']) > 3 and w['geometry'][0] == w['geometry'][-1]; T = lambda e: e.get('tags', {})
    # ---- water: the tideway and the docks lie deep, lakes and canals just below the grass
    deep, pond = [thames().intersection(NEAR)], []
    for e in [w for w in ways.values() if closed(w)] + rels:
        t = T(e)
        if t.get('natural') != 'water' or t.get('water') in ('fountain', 'river'): continue
        q = fix(Polygon(line(e['geometry']))) if e['type'] == 'way' else rel_poly(e); q = q.intersection(NEAR)
        if q.area < 30: continue
        (deep if t.get('water') in ('dock', 'harbour', 'basin', 'lock') and P(51.5, -.06)[0] < q.centroid.x or t.get('water') == 'dock' or 'Dock' in t.get('name', '') else pond).append(q)
    DEEP = unary_union(deep).buffer(0); POND = unary_union(pond).difference(DEEP.buffer(1)).buffer(0) if pond else Polygon()
    for w in ways.values():                                   # canals drawn only as a line
        if T(w).get('waterway') == 'canal' and T(w).get('tunnel') not in ('yes',): l = LineString(line(w['geometry'])); POND = POND.union(l.buffer(5.5, cap_style='flat').intersection(NEAR).difference(DEEP)) if l.difference(POND.buffer(3)).length > 12 else POND
    # ---- roads. What crosses over other streets becomes a flyover; what crosses water or railway stays level
    roads, fly, foot, paths = [], [], [], []; RL = []
    for w in ways.values():
        t = T(w); k = t.get('highway')
        if not k or len(w['geometry']) < 2: continue
        l = LineString(line(w['geometry'])); br = t.get('bridge') not in (None, 'no'); lay = num(t.get('layer'), 0) or 0
        if l.length < 1 or not l.intersects(NEAR): continue
        if k in SKIP:
            if k in ('footway', 'pedestrian', 'path', 'cycleway', 'steps') and t.get('area') != 'yes' and t.get('tunnel') is None and t.get('indoor') is None:
                if br and l.intersection(DEEP.union(POND)).length > 6: foot.append((l, max(2.6, min(8, num(t.get('width'), 4) or 4)), t.get('name', '')))
                elif not br and lay >= 0 and k != 'steps': paths.append((l, 1.5 if k != 'pedestrian' else 3))
            continue
        if k.replace('_link', '') not in WID or t.get('tunnel') in ('yes', 'building_passage') or lay < 0 or t.get('area') == 'yes' or k == 'service' and t.get('service') in ('parking_aisle', 'drive-through') or t.get('covered') == 'yes' and k == 'service': continue
        b = k.replace('_link', ''); wd = WID.get(b, 6.5) * (.75 if k.endswith('_link') else 1); wd = max(wd * .7, min(18, num(t['lanes']) * 3.2 + .8)) if num(t.get('lanes')) else wd; wd = 3.5 if k == 'service' and t.get('service') == 'driveway' else wd; RL.append((l, b, wd, t, br, lay, w['id']))
    tr = STRtree([r[0] for r in RL]) if RL else None
    # a pavement mapped as its own bridge beside a road bridge is part of that bridge, not a second one with railings of its own
    _rb = [(r[0], r[2]) for r in RL if r[4] and r[0].intersects(DEEP)]; _n = len(foot)
    if _rb: _rz = unary_union([l.buffer(w / 2 + 6.5, cap_style='flat') for l, w in _rb]); foot[:] = [f for f in foot if f[0].intersection(DEEP).difference(_rz).length > .35 * f[0].intersection(DEEP).length]
    if len(foot) < _n: print((i, j), 'pavements joined to their bridges', _n - len(foot))
    # a flyover needs room to climb and come down (the land is flat here): 130 m or more in one line. Shorter road bridges (Holborn Viaduct, the ends of Waterloo Bridge) are level crossings of two streets
    _wet = [r[0] for r in RL if r[4] and r[0].intersects(DEEP)]
    FC = {n: l for n, (l, b, wd, t, br, lay, wid) in enumerate(RL) if br and b != 'service' and not l.intersects(DEEP) and (lay >= 1 and any(m != n and not RL[m][4] and RL[m][1] != 'service' and RL[m][0].crosses(l) for m in tr.query(l)) or b == 'motorway') and not any(l.touches(q) for q in _wet)}
    _fm = shapely.line_merge(shapely.MultiLineString(list(FC.values()))) if FC else None; _long = [g for g in getattr(_fm, 'geoms', [_fm] if FC else []) if g.length >= 130]; FC = {n for n, l in FC.items() if any(g.distance(l.interpolate(.5, normalized=True)) < .05 for g in _long)}
    for n, (l, b, wd, t, br, lay, wid) in enumerate(RL):
        if n in FC: fly.append(dict(p=[[r1(x), r1(z)] for x, z in l.simplify(.4).coords], w=r1(wd), id=wid)); continue
        c = l.simplify(.6) if l.intersects(CLIP) else Polygon()                       # the whole line, so both blocks find the same point on their shared edge
        for q in ([c] if c.geom_type == 'LineString' else [g for g in getattr(c, 'geoms', []) if g.geom_type == 'LineString']):
            if q.length > 1: roads.append(dict(k='trunk' if b == 'motorway' else b, w=r1(wd), p=[[r1(x), r1(z)] for x, z in q.coords], n=t.get('name', ''), o=1 if t.get('oneway') in ('yes', '1') or t.get('junction') == 'roundabout' else -1 if t.get('oneway') == '-1' else 0, b=1 if br and l.intersects(DEEP) else 0))
    major = unary_union([l for l, b, *_ in RL if b in MAJ]) if RL else Polygon(); ROADS = unary_union([LineString(r['p']).buffer(r['w'] / 2, cap_style='flat' if r['b'] else 'round', quad_segs=4) for r in roads if len(r['p']) > 1]).intersection(CLIP) if roads else Polygon()
    # ---- buildings
    B, PT = [], []
    for e in [w for w in ways.values() if closed(w)] + rels:
        t = T(e); part = t.get('building:part') not in (None, 'no'); bl = t.get('building') not in (None, 'no', 'houseboat', 'construction', 'bridge', 'static_caravan')
        if not part and not bl or bl and not part and ((num(t.get('layer'), 0) or 0) < 0 or t.get('location') == 'underground'): continue
        if t.get('attraction') == 'big_wheel' or 'unnels)' in t.get('name', ''): continue          # "Victoria Tube Station (buildings and tunnels)": the outline of what is underground, not a building
        g = fix(Polygon(line(e['geometry']))) if e['type'] == 'way' else rel_poly(e)
        if part and not g.is_empty and g.distance(Point(-2853, 321)) < 80 and g.area < 120: continue          # the legs and cables of the Eye: it has its own model
        for q in polys(g):
            if q.area > 4: (PT if part else B).append((q, t, e['id']))
    own = lambda q: (lambda c: X0 <= c.x < X1 and Z0 <= c.y < Z1)(q.representative_point()); bt = STRtree([q for q, *_ in B]) if B else None; hasp = set(); lz = LMK.zones(i, j)
    for q, t, _ in PT:
        c = q.representative_point()
        for n in bt.query(c, predicate='within') if bt else (): hasp.add(int(n))
    def height(t):
        if num(t.get('height')): return min(330, num(t['height']))
        n = num(t.get('building:levels'))
        return None if n is None else max(2.8, n * 3.15 + (num(t.get('roof:levels'), 0) or 0) * 2.5)
    low_h = lambda t: num(t.get('min_height')) if num(t.get('min_height')) is not None else (num(t.get('building:min_level')) or 0) * 3.15
    def kind(q, t, wid, h):
        b = t.get('building', t.get('building:part', 'yes')); c = q.centroid; dn, dv = districts.of(c.x, c.y); a = q.area; near = major.distance(q) < 13 if not major.is_empty else False; nz = (wid % 5 - 2) * .06 + 1
        if b in ('castle', 'church', 'cathedral', 'chapel', 'fort', 'temple', 'mosque', 'synagogue') or t.get('historic') in ('castle', 'tower', 'church') or t.get('amenity') == 'place_of_worship' and a > 90: return 'stone', h or 14
        if b in ('garages', 'garage', 'shed', 'service', 'kiosk', 'hut', 'carport', 'toilets', 'greenhouse', 'boathouse', 'outbuilding') or a < 14: return 'garage', min(h or 2.9, 4.5)
        if b in ('roof', 'canopy') or t.get('building:part') == 'roof': return 'roof', h or 5
        if a > 60 and (t.get('building:material') == 'glass' or t.get('building:facade:material') == 'glass' or b == 'train_station' and dn in ('Canary Wharf', 'City')) and a < 5000: return 'office', h or 8
        if b in ('train_station', 'transportation') and num(t.get('layer'), 0) >= 1 and not t.get('name') and not num(t.get('building:levels')) and 200 < a < 5000: return 'roof', h or 6.          # a canopy over a bus or tram station
        if b in ('train_station', 'transportation'): return ('roof', max(9, h or 12)) if a > 5000 else ('ware', h or 8)
        if b in ('stadium', 'grandstand', 'sports_hall', 'sports_centre'): return 'office', h or 16
        if (h or 0) >= 62: return 'tower' if b in ('apartments', 'residential', 'dormitory') else 'office', h
        if b in ('house', 'terrace', 'semidetached_house', 'detached', 'semi'): return (dv['small'] if dv['small'] in ('geo', 'stuc') and (h or dv['hs']) > 7.4 else 'terrace'), h or dv['hs'] * nz
        if b in ('apartments', 'residential', 'council_flats', 'dormitory', 'flats'):
            if (h or 0) >= 26: return 'tower', h
            if a < 210 or dv['small'] in ('geo', 'stuc') and a < 330: return (dv['small'] if dv['small'] in ('geo', 'stuc', 'mans') else 'terrace'), h or dv['hs'] * nz
            return ('mans' if dv['big'] in ('mans', 'stone') else 'lowrise'), h or dv['h'] * nz
        if b in ('office', 'hotel', 'government') or b == 'commercial' and a > 900: return ('office' if dv['big'] in ('office', 'lowrise', 'warehouse') or (h or 0) > 34 else dv['big']), h or max(15, dv['h'] * nz)
        if b in ('school', 'hospital', 'university', 'college', 'public', 'civic', 'museum'): return ('stone' if dv['big'] in ('stone', 'mans') else 'lowrise'), h or 12.5
        if b in ('industrial', 'warehouse'): return 'warehouse', h or 9.5
        if b in ('retail', 'commercial', 'supermarket', 'shop') or near and a < 700 and (h or 12) < 21: return 'parade', h or min(16, dv['hs'] * nz)
        if (h or 0) >= 30: return ('office' if dv['big'] != 'lowrise' else 'tower'), h
        if a < 240: return dv['small'], h or dv['hs'] * nz
        return dv['big'], h or dv['h'] * nz
    STY = dict(geo=('town', 'lit_geo'), stuc=('town', 'lit_stuc'), mans=('town', 'lit_mans')); out, foreign, parts = [], [], []; cnt = Counter()
    def item(q, t, wid, **o):
        k, h = kind(q, t, wid, height(t)); e = enc(q, .3)
        if not e: return None
        d = dict(c=k if k not in STY else 'town', h=r1(h), p=e, s=wid % 997, **o); cnt[k] += 1
        if k in STY: d['sty'] = STY[k]
        if k == 'parade': u = districts.of(q.centroid.x, q.centroid.y)[1]; u = u['small'] if u['small'] in STY else u['big'] if u['big'] in STY else None; u and d.update(up=STY[u][1])
        return d
    for n, (q, t, wid) in enumerate(B):
        if q.intersection(DEEP).area > .5 * q.area or any(z.contains(q.representative_point()) for z in lz): continue
        if not own(q):
            if q.intersects(CLIP) and (e := enc(q, .3)): k, h = kind(q, t, wid, height(t)); k != 'roof' and foreign.append(dict(p=e, h=r1(h)))
            continue
        d = item(q, t, wid)
        if not d: continue
        if n in hasp: d['x'] = 1
        if d['c'] == 'terrace':
            m = minimum_rotated_rectangle(q)
            if q.area / max(1, m.area) > .82: cs = list(m.exterior.coords); a = [cs[1][0] - cs[0][0], cs[1][1] - cs[0][1]]; b2 = [cs[2][0] - cs[1][0], cs[2][1] - cs[1][1]]; a, b2 = (b2, a) if math.hypot(*a) < math.hypot(*b2) else (a, b2); d['roof'] = [r1(m.centroid.x), r1(m.centroid.y), r1(math.hypot(*a)), r1(math.hypot(*b2)), round(math.atan2(-a[1], a[0]), 3)]
        out.append(d)
    for q, t, wid in PT:
        o = next((B[int(n)] for n in (bt.query(q.representative_point(), predicate='within') if bt else ())), None); h = height(t) or (height(o[1]) if o else None) or 10; mh = low_h(t)
        if h - mh < 1 or not own(o[0] if o else q) or q.intersection(DEEP).area > .5 * q.area or any(z.contains(q.representative_point()) for z in lz): continue
        k = kind(*o, height(o[1]) or h)[0] if o else 'office'; e = enc(q, .3)
        if e: d = dict(c=k if k not in STY else 'town', h=r1(h), mh=r1(mh), p=e, s=wid % 997); d.update(sty=STY[k]) if k in STY else None; parts.append(d)
    # ---- open space, railway, points
    GREEN = {'park': 'g', 'garden': 'g', 'common': 'g', 'grass': 'g', 'recreation_ground': 'g', 'village_green': 'g', 'cemetery': 'g', 'forest': 'g', 'pitch': 'p', 'track': 'p', 'playground': 'y', 'wood': 'g', 'scrub': 'g'}; G = defaultdict(list); woods = []; parks = []
    for e in [w for w in ways.values() if closed(w)] + rels:
        t = T(e); k = t.get('leisure') or t.get('landuse') or t.get('natural')
        if k not in GREEN: continue
        q = (fix(Polygon(line(e['geometry']))) if e['type'] == 'way' else rel_poly(e)).intersection(CLIP)
        if q.area > 20: G[GREEN[k]].append(q); k in ('wood', 'forest') and woods.append(q); k in ('park', 'common', 'cemetery', 'garden') and q.area > 1500 and parks.append(q)
    LAND = CLIP.difference(DEEP).difference(POND); PAVE = LAND.difference(ROADS); green = [dict(k=k, p=e) for k, L in G.items() for e in encs(unary_union(L).intersection(PAVE), .5)]; big = unary_union(parks) if parks else Polygon(); PATH = unary_union([l.buffer(w, cap_style='flat', quad_segs=3) for l, w in paths if l.intersects(big)]).intersection(big).intersection(PAVE) if parks and paths else Polygon()
    rail, bed, via = [], [], []
    for w in ways.values():
        t = T(w)
        if t.get('railway') not in ('rail', 'light_rail', 'subway') or t.get('tunnel') not in (None, 'no') or (num(t.get('layer'), 0) or 0) < 0 and t.get('covered') == 'yes' or t.get('service') == 'yard' and w['id'] % 2: continue
        l = LineString(line(w['geometry'])); v = 1 if t.get('bridge') not in (None, 'no') or (num(t.get('layer'), 0) or 0) >= 1 or t.get('embankment') == 'yes' and 0 else 0; c = l.intersection(CLIP.buffer(20)); (via if v else bed).append(l.buffer(2.7 if v else 2.9, cap_style='flat', join_style='mitre'))
        for q in ([c] if c.geom_type == 'LineString' else getattr(c, 'geoms', [])):
            if q.geom_type == 'LineString' and q.length > 3: rail.append(dict(v=v, p=[[r1(x), r1(z)] for x, z in q.simplify(.8).coords]))
    VIA = unary_union(via).intersection(CLIP).simplify(.5) if via else Polygon(); UNDER = ROADS.buffer(.8).union(DEEP).union(POND); BED = unary_union(bed).buffer(1.2).buffer(-1.2).intersection(PAVE).difference(VIA) if bed else Polygon()
    def pts(f): return [[r1(x), r1(z)] for e in nodes if f(T(e)) for x, z in [P(e['lat'], e['lon'])] if X0 <= x < X1 and Z0 <= z < Z1]
    trees = pts(lambda t: t.get('natural') == 'tree'); import random; R = random.Random(i * 100 + j); tn = STRtree([Point(p) for p in trees]) if trees else None; wood = unary_union(woods) if woods else Polygon(); no = PATH.buffer(1.5) if not PATH.is_empty else Polygon()
    for q, d in [(q, 95) for q in polys(wood.intersection(PAVE))] + [(q, 620) for q in polys(big.difference(wood).intersection(PAVE))]:        # the map marks few of the trees in woods and parks
        have = len(tn.query(q)) if tn else 0; a, b, c, e = q.bounds
        for _ in range(int(max(0, min(1200, q.area / d) - have))):
            p = Point(R.uniform(a, c), R.uniform(b, e))
            if q.contains(p) and not no.contains(p) and q.exterior.distance(p) > 2.5: trees.append([r1(p.x), r1(p.y)])
    shops = [[r1(x), r1(z), SHOPMAP.get(k, 'misc')] for e in nodes for t in [T(e)] for k in [t.get('shop') or t.get('amenity')] if k and (t.get('shop') or k in ('fast_food', 'restaurant', 'cafe', 'pub', 'bar', 'pharmacy')) for x, z in [P(e['lat'], e['lon'])] if X0 <= x < X1 and Z0 <= z < Z1]
    PLN = ('suburb', 'neighbourhood', 'quarter', 'city', 'town', 'locality', 'square', 'island', 'village'); places = [dict(n=T(e)['name'], x=r1(x), z=r1(z), k=T(e)['place']) for e in nodes if T(e).get('place') in PLN and T(e).get('name') for x, z in [P(e['lat'], e['lon'])] if X0 <= x < X1 and Z0 <= z < Z1]
    st = [dict(n=T(e).get('name', ''), k=T(e)['railway'], s=T(e).get('station', ''), net=T(e).get('network', ''), line=T(e).get('line', ''), x=r1(x), z=r1(z)) for e in nodes if T(e).get('railway') in ('station', 'subway_entrance') for x, z in [P(e['lat'], e['lon'])]]
    def stk(t):                                           # what sort of thing stands on the plinth
        m, w, n = t.get('memorial'), t.get('artwork_type'), t.get('name', '').lower()
        if m == 'statue' or w == 'statue' or 'statue' in n or 'figure' in n: return 'man'
        if m == 'bust' or w == 'bust': return 'bust'
        if m == 'obelisk' or 'obelisk' in n or 'column' in n: return 'obelisk'
        if m in ('war_memorial', 'cross') or 'cross' in n or 'war mem' in n: return 'cross'
        if m == 'sculpture' or w == 'sculpture': return 'art'
        return 'stone'
    statues = [[r1(x), r1(z), T(e).get('name', '')[:40], num(T(e).get('height'), 0), stk(T(e))] for e in nodes if (T(e).get('historic') in ('monument', 'memorial') and T(e).get('memorial') in (None, 'statue', 'obelisk', 'bust', 'war_memorial', 'sculpture', 'cross', 'stele', 'stone')) or T(e).get('artwork_type') in ('statue', 'sculpture') for x, z in [P(e['lat'], e['lon'])] if X0 <= x < X1 and Z0 <= z < Z1 and not any(q.contains(Point(x, z)) for q in lz)]
    ed = []; inner = CLIP.buffer(-.5); brg = unary_union([LineString(r['p']).buffer(r['w'] / 2, cap_style='flat') for r in roads if r['b']]) if roads else Polygon()
    for p in polys(DEEP.intersection(CLIP)):
        for rg in [p.exterior, *p.interiors]:
            s = LineString(rg.coords).simplify(.5).intersection(inner).difference(brg)
            for q in ([s] if s.geom_type == 'LineString' else getattr(s, 'geoms', [])):
                if q.geom_type == 'LineString' and q.length > 1: ed.append([[r1(x), r1(z)] for x, z in q.coords])
    D = dict(attribution='© OpenStreetMap contributors (ODbL)', block=[i, j], extent=[r1(v) for v in (X0, Z0, X1, Z1)], roads=roads, roadPoly=encs(ROADS, .25), pavePoly=encs(PAVE.difference(BED), .25), water=encs(DEEP.intersection(CLIP), .5), pond=encs(POND.intersection(CLIP), .4), banks=ed, green=green, paths=encs(PATH, .3), bed=encs(BED, .4), buildings=out, parts=parts, foreign=foreign, fly=[f for f in fly if LineString(f['p']).intersects(CLIP)],
        foot=[dict(p=[[r1(x), r1(z)] for x, z in l.simplify(.4).coords], w=w, n=n) for l, w, n in foot if own(l)], viaMass=[e for e in encs(VIA.difference(UNDER), .4) if Polygon(e[0]).area > 12], viaDeck=[e for e in encs(VIA.intersection(UNDER), .4) if Polygon(e[0]).area > 6], landmarks=[], sights=LMK.solids(i, j), piers=LMK.piers(i, j), far={}, rail=rail, trees=trees, lamps=pts(lambda t: t.get('highway') == 'street_lamp'), signals=pts(lambda t: t.get('highway') == 'traffic_signals'),
        crossings=pts(lambda t: t.get('highway') == 'crossing' and t.get('crossing') in ('zebra', 'uncontrolled', 'marked', 'traffic_signals')), busStops=pts(lambda t: t.get('highway') == 'bus_stop'), benches=pts(lambda t: t.get('amenity') == 'bench'), postBoxes=pts(lambda t: t.get('amenity') == 'post_box'), phones=pts(lambda t: t.get('amenity') == 'telephone'), bins=pts(lambda t: t.get('amenity') == 'waste_basket'), shops=shops, places=places, stations=st, statues=statues)
    if (i, j) == (0, 0):                                      # the first block was tuned by hand: its own buildings, greens and furniture stay, except along the new seams
        o = open(HERE + '/../../js/data/london-se1.js', encoding='utf8').read(); O = json.loads(o[o.index('{'):].rstrip().rstrip(';')); rim = CLIP.buffer(-1.2); at_rim = lambda b: not rim.contains(Polygon(b['p'][0]).buffer(0))
        for k in ('buildings', 'parts'): D[k] = [b for b in O[k] if not at_rim(b) and not (b.get('p') and any(z.contains(Polygon(b['p'][0]).buffer(0).representative_point()) for z in lz))] + [b for b in D[k] if at_rim(b)]
        for k in ('green', 'trees', 'lamps', 'signals', 'crossings', 'busStops', 'benches', 'postBoxes', 'phones', 'bins', 'shops', 'places', 'viaMass', 'viaDeck', 'rail'): D[k] = O[k]
        D['pond'], D['paths'], D['statues'], D['bed'] = [], [], [], []; D['water'] = O['water']; D['banks'] = O['banks']
    json.dump(D, open(f'{HERE}/blocks/D_{i}_{j}.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); return (i, j), {k: len(v) for k, v in D.items() if isinstance(v, list) and k not in ('extent', 'block')}, dict(cnt), round(os.path.getsize(f'{HERE}/blocks/D_{i}_{j}.json') / 1e6, 1)
if __name__ == '__main__':
    os.makedirs(HERE + '/blocks', exist_ok=True); L = [tuple(map(int, a.split(','))) for a in sys.argv[1:]] or [c[:2] for c in cells() if os.path.exists(f'{HERE}/raw/b_{c[0]}_{c[1]}.json.gz')]; thames()
    from multiprocessing import Pool
    with Pool(min(6, len(L))) as p:
        for r in p.imap_unordered(block_, L): print(*r, flush=True)
