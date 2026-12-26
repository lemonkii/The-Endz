"""Convert OpenStreetMap extracts into the game's compact city data (a JS module).

Usage: python -P convert.py <city-id> <south> <west> <north> <east> [raw.json raw_river.json landmarks.json]
Data © OpenStreetMap contributors, ODbL 1.0. The output keeps that notice in its header.

Local coordinates: metres, x = east, z = south (north is -z), origin at the bbox centre.
"""
import json, math, sys, zlib
from collections import defaultdict
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box as sbox, mapping
from shapely.ops import unary_union, polygonize, linemerge
from shapely.geometry.polygon import orient
from shapely import minimum_rotated_rectangle, STRtree
sys.stdout.reconfigure(encoding='utf-8')

city = sys.argv[1]
S, W, N, E = map(float, sys.argv[2:6])
RAW = sys.argv[6] if len(sys.argv) > 6 else 'raw.json'
RIVER = sys.argv[7] if len(sys.argv) > 7 else 'raw3.json'
LMK = sys.argv[8] if len(sys.argv) > 8 else 'landmarks.json'
lat0, lon0 = (S + N) / 2, (W + E) / 2
KX, KZ = 111320 * math.cos(math.radians(lat0)), 110540
def P(lat, lon): return ((lon - lon0) * KX, (lat0 - lat) * KZ)
X0, Z0 = P(N, W); X1, Z1 = P(S, E)
CLIP = sbox(X0, Z0, X1, Z1)
print('extent m', round(X1 - X0), round(Z1 - Z0))

els = json.load(open(RAW, encoding='utf-8'))['elements'] + json.load(open(RIVER, encoding='utf-8'))['elements']
ways = {}
for e in els:
    if e['type'] == 'way' and 'geometry' in e: ways.setdefault(e['id'], e)
nodes = [e for e in els if e['type'] == 'node']
rels = {e['id']: e for e in els if e['type'] == 'relation' and 'members' in e}
def line(g): return [P(p['lat'], p['lon']) for p in g if p]
def num(v, d=None):
    try: return float(str(v).replace('m', '').replace(';', ' ').split()[0])
    except Exception: return d
r1 = lambda v: round(v, 1)
def ring(coords): return [[r1(x), r1(z)] for x, z in coords][:-1]
def polys_of(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    if isinstance(g, MultiPolygon): return list(g.geoms)
    return [p for p in getattr(g, 'geoms', []) if isinstance(p, Polygon)]
def enc(poly, tol=0.3):
    poly = orient(poly.simplify(tol), 1.0)  # exterior CCW, holes CW (in x/z maths orientation)
    if poly.is_empty or poly.area < 1: return None
    return [ring(poly.exterior.coords)] + [ring(h.coords) for h in poly.interiors if Polygon(h).area > 2]

# ---------------------------------------------------------------- water (Thames + docks)
# the river relation's member ways (outer banks + bridge piers) come from the separate river extract
river_lines = [LineString(line(e['geometry'])) for e in json.load(open(RIVER, encoding='utf-8'))['elements'] if e['type'] == 'way' and len(e.get('geometry', [])) > 1]
faces = list(polygonize(unary_union(river_lines + [CLIP.exterior])))
mids = [P(51.5055, -0.0754), P(51.5083, -0.0877), P(51.5069, -0.0822), P(51.5040, -0.0700), P(51.5087, -0.0930)]
water = [f for f in faces if any(f.contains(Point(m)) for m in mids)]
for w in ways.values():
    t = w.get('tags', {})
    if t.get('natural') == 'water' and t.get('water') not in ('fountain',) and len(w['geometry']) > 3:
        pg = Polygon(line(w['geometry']))
        if pg.is_valid and pg.area > 30: water.append(pg)
WATER = unary_union(water).intersection(CLIP)
print('water m2', round(WATER.area))

# ---------------------------------------------------------------- roads
SKIP_HW = {'footway', 'cycleway', 'path', 'steps', 'corridor', 'platform', 'proposed', 'construction', 'bridleway', 'track', 'elevator', 'bus_stop', 'raceway', 'services', 'rest_area', 'pedestrian'}
WID = {'motorway': 14, 'trunk': 13, 'primary': 11.5, 'secondary': 10, 'tertiary': 9, 'residential': 7, 'unclassified': 7, 'living_street': 5.5, 'service': 4.5, 'road': 7}
MAJOR = {'trunk', 'primary', 'secondary', 'tertiary', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link'}
road_lines, road_out, buffers, major_lines = [], [], [], []
for w in ways.values():
    t = w.get('tags', {}); k = t.get('highway')
    if not k or k in SKIP_HW: continue
    if t.get('tunnel') in ('yes', 'building_passage') or num(t.get('layer'), 0) < 0 or t.get('area') == 'yes': continue
    if k == 'service' and t.get('service') in ('parking_aisle', 'drive-through'): continue
    base = k.replace('_link', '')
    wd = WID.get(base, 6.5) * (0.75 if k.endswith('_link') else 1)
    if 'lanes' in t and num(t['lanes']): wd = max(wd * 0.7, min(18, num(t['lanes']) * 3.2 + 0.8))
    if k == 'service' and t.get('service') == 'driveway': wd = 3.5
    ls = LineString(line(w['geometry']))
    if ls.length < 1: continue
    buffers.append(ls.buffer(wd / 2, cap_style=2 if t.get('bridge') else 1, join_style=1, resolution=4))
    if k in MAJOR: major_lines.append(ls)
    c = ls.intersection(CLIP.buffer(30))
    for part in ([c] if isinstance(c, LineString) else getattr(c, 'geoms', [])):
        if isinstance(part, LineString) and part.length > 2:
            road_out.append({'k': base, 'w': r1(wd), 'p': [[r1(x), r1(z)] for x, z in part.simplify(0.6).coords],
                             'n': t.get('name', ''), 'o': 1 if t.get('oneway') in ('yes', '1') else (-1 if t.get('oneway') == '-1' else 0),
                             'b': 1 if t.get('bridge') else 0})
ROADS = unary_union(buffers).intersection(CLIP)
print('roads', len(road_out), 'm2', round(ROADS.area))
MAJOR_U = unary_union(major_lines)

# ---------------------------------------------------------------- open spaces
GREEN = {'park': 'g', 'garden': 'g', 'common': 'g', 'grass': 'g', 'recreation_ground': 'g', 'village_green': 'g', 'cemetery': 'g', 'pitch': 'p', 'playground': 'y', 'wood': 'g', 'scrub': 'g'}
greens = defaultdict(list)
for w in ways.values():
    t = w.get('tags', {})
    k = t.get('leisure') or t.get('landuse') or (t.get('natural') if t.get('natural') in ('wood', 'scrub') else None)
    if k in GREEN and len(w['geometry']) > 3:
        pg = Polygon(line(w['geometry']))
        if pg.is_valid and pg.area > 20: greens[GREEN[k]].append(pg)

# ---------------------------------------------------------------- buildings
LANDMARK_NAMES = {'The Shard': 'shard', '30 St Mary Axe': 'gherkin', 'The Leadenhall Building': 'cheesegrater', '20 Fenchurch Street': 'walkie',
                  'Tower Bridge North Tower': 'tbN', 'Tower Bridge South Tower': 'tbS'}
estates = [(e['tags']['name'], Point(P(e['lat'], e['lon']))) for e in nodes if 'Estate' in e.get('tags', {}).get('name', '') and 'place' in e.get('tags', {})]
print('estates', [n for n, _ in estates])
def rel_polys(r):
    outer = [LineString(line(ways[m['ref']]['geometry'] if m['ref'] in ways else m.get('geometry', []))) for m in r['members'] if m['type'] == 'way' and m.get('role') == 'outer' and (m.get('geometry') or m['ref'] in ways)]
    inner = [LineString(line(m.get('geometry', []))) for m in r['members'] if m['type'] == 'way' and m.get('role') == 'inner' and m.get('geometry')]
    po = list(polygonize(unary_union(outer))) if outer else []
    pi = list(polygonize(unary_union(inner))) if inner else []
    g = unary_union(po)
    for h in pi: g = g.difference(h)
    return polys_of(g)

raw_b, parts = [], []
for w in ways.values():
    t = w.get('tags', {}); g = w['geometry']
    if len(g) < 4: continue
    if 'building:part' in t and t['building:part'] not in ('no',):
        pg = Polygon(line(g))
        if pg.is_valid and pg.area > 4: parts.append((pg, t, w['id']))
    elif 'building' in t and t['building'] not in ('no', 'houseboat', 'construction'):
        if num(t.get('layer'), 0) < 0 or t.get('location') == 'underground': continue
        pg = Polygon(line(g))
        if not pg.is_valid: pg = pg.buffer(0)
        for p in polys_of(pg): raw_b.append((p, t, w['id']))
for r in rels.values():
    t = r.get('tags', {})
    if 'building' in t:
        for p in rel_polys(r): raw_b.append((p, t, r['id']))
print('buildings', len(raw_b), 'parts', len(parts))

def levels_h(t):
    if 'height' in t and num(t['height']): return num(t['height'])
    if 'building:levels' in t and num(t['building:levels']) is not None: return num(t['building:levels']) * 3.1 + (num(t.get('roof:levels'), 0) or 0) * 2.5
    return None
def min_h(t):
    if 'min_height' in t and num(t['min_height']) is not None: return num(t['min_height'])
    if 'building:min_level' in t and num(t['building:min_level']) is not None: return num(t['building:min_level']) * 3.1
    return 0

def classify(pg, t, wid):
    b = t.get('building', t.get('building:part', 'yes'))
    h = levels_h(t)
    c = pg.centroid
    on_major = MAJOR_U.distance(pg) < 13 if not MAJOR_U.is_empty else False
    in_estate = any(c.distance(pt) < 190 for _, pt in estates)
    if b in ('castle', 'church', 'cathedral', 'chapel', 'fort') or t.get('historic') in ('castle', 'tower'): return 'stone', h or (14 if b == 'castle' else 16)
    if b in ('garages', 'garage', 'shed', 'service', 'kiosk', 'hut', 'carport'): return 'garage', h or 3
    if b == 'roof': return 'roof', h or 4
    if b in ('house', 'terrace', 'semidetached_house', 'detached'): return 'terrace', h or 7.5
    if b in ('train_station', 'transportation'): return 'roof', 13  # station sheds: a canopy over the platforms
    if b in ('office', 'hotel') or (b == 'commercial' and (h or 0) >= 18): return 'office', h or 30
    if b in ('apartments', 'residential', 'council_flats', 'dormitory'):
        if (h or 0) >= 24: return 'tower', h
        if on_major and (h or 12) <= 18 and not in_estate: return 'parade', h or 10.2
        return 'lowrise', h or (13 if in_estate else 12)
    if b in ('retail', 'commercial', 'supermarket', 'shop'): return 'parade', h or 9.5
    if b in ('school', 'hospital', 'university', 'college', 'public', 'civic'): return 'lowrise', h or 11
    if b in ('industrial', 'warehouse'): return 'warehouse', h or 12
    # building=yes: infer from context
    if (h or 0) >= 30: return 'office', h
    if c.y < -420 and pg.area > 250: return 'office', h or (22 + (wid % 5) * 4)  # the City, north of the river
    if on_major and (h or 10) <= 20 and pg.area < 2500: return 'parade', h or 10.2
    if in_estate: return 'lowrise', h or 12
    if pg.area < 90: return 'terrace', h or 7
    return 'warehouse', h or (11 + (wid % 5) * 3.1)

buildings, landmarks = [], []
b_polys = [p for p, _, _ in raw_b]
# corridors that our own landmark models replace (OSM's 3D parts of Tower Bridge would clash with ours)
tbp = {t.get('name'): pg.centroid for pg, t, _ in raw_b if t.get('name') in ('Tower Bridge North Tower', 'Tower Bridge South Tower')}
REPLACED = None
if len(tbp) == 2:
    a, b = tbp['Tower Bridge North Tower'], tbp['Tower Bridge South Tower']
    dx, dz = b.x - a.x, b.y - a.y; L = math.hypot(dx, dz); ux, uz = dx / L, dz / L
    REPLACED = LineString([(a.x - ux * 70, a.y - uz * 70), (b.x + ux * 70, b.y + uz * 70)]).buffer(20)
def replaced(pg): return REPLACED is not None and REPLACED.contains(pg.representative_point())
tree = STRtree(b_polys)
has_parts = set()
for pg, t, wid in parts:
    for i in tree.query(pg.representative_point()):
        if b_polys[i].contains(pg.representative_point()): has_parts.add(i)
LM_ZONES = []
for pg, t, wid in raw_b:
    if LANDMARK_NAMES.get(t.get('name', '')) in ('shard', 'gherkin', 'cheesegrater'): LM_ZONES.append(pg.buffer(4))
for i, (pg, t, wid) in enumerate(raw_b):
    name = t.get('name', '')
    if name in LANDMARK_NAMES:
        mrr = minimum_rotated_rectangle(pg); cs = list(mrr.exterior.coords)
        ex = [cs[1][0] - cs[0][0], cs[1][1] - cs[0][1]]
        landmarks.append({'id': LANDMARK_NAMES[name], 'x': r1(pg.centroid.x), 'z': r1(pg.centroid.y), 'r': round(math.atan2(-ex[1], ex[0]), 3),
                          'w': r1(math.hypot(*ex)), 'd': r1(math.hypot(cs[2][0] - cs[1][0], cs[2][1] - cs[1][1])), 'h': levels_h(t)})
        continue
    if not CLIP.intersects(pg) or replaced(pg): continue
    if pg.intersection(WATER).area > 0.5 * pg.area: continue  # bridge structures, moored vessels
    if pg.area < 6000 and any(z.contains(pg.representative_point()) for z in LM_ZONES): continue
    pg = pg.intersection(CLIP)
    cls, h = classify(pg, t, wid)
    for p in polys_of(pg):
        e = enc(p, 0.35)
        if not e: continue
        item = {'c': cls, 'h': r1(h), 'p': e, 's': wid % 997}
        if i in has_parts: item['x'] = 1  # outline only: collision, parts render
        if cls == 'terrace':
            mrr = minimum_rotated_rectangle(p)
            if p.area / max(1, mrr.area) > 0.82:
                cs = list(mrr.exterior.coords); a = [cs[1][0] - cs[0][0], cs[1][1] - cs[0][1]]; b2 = [cs[2][0] - cs[1][0], cs[2][1] - cs[1][1]]
                if math.hypot(*a) < math.hypot(*b2): a, b2 = b2, a
                item['roof'] = [r1(mrr.centroid.x), r1(mrr.centroid.y), r1(math.hypot(*a)), r1(math.hypot(*b2)), round(math.atan2(-a[1], a[0]), 3)]
        buildings.append(item)
lm_ids = {l['id'] for l in landmarks}
lm_zones = [Point(l['x'], l['z']).buffer(max(l['w'], l['d']) * 0.75 + 8) for l in landmarks if l['id'] in ('shard', 'gherkin', 'cheesegrater')]
part_out = []
for pg, t, wid in parts:
    if t.get('name', '') in LANDMARK_NAMES: continue
    if any(z.contains(pg.representative_point()) for z in lm_zones): continue
    owner = next((i for i in tree.query(pg.representative_point()) if b_polys[i].contains(pg.representative_point())), None)
    if owner is not None and raw_b[owner][1].get('name', '') in LANDMARK_NAMES: continue
    if not CLIP.intersects(pg) or replaced(pg) or pg.intersection(WATER).area > 0.5 * pg.area: continue
    cls = classify(raw_b[owner][0], raw_b[owner][1], raw_b[owner][2])[0] if owner is not None else 'office'
    h = levels_h(t) or 10; mh = min_h(t)
    if h - mh < 1: continue
    for p in polys_of(pg.intersection(CLIP)):
        e = enc(p, 0.35)
        if e: part_out.append({'c': cls, 'h': r1(h), 'mh': r1(mh), 'p': e, 's': wid % 997})
print('landmarks found', [l['id'] for l in landmarks])

# ---------------------------------------------------------------- ground surfaces
LAND = CLIP.difference(WATER)
PAVE = LAND.difference(ROADS)
green_out = []
for k, lst in greens.items():
    g = unary_union(lst).intersection(PAVE)
    for p in polys_of(g):
        e = enc(p, 0.5)
        if e: green_out.append({'k': k, 'p': e})
def enc_all(g, tol): return [e for e in (enc(p, tol) for p in polys_of(g)) if e]
roads_poly = enc_all(ROADS, 0.25)
pave_poly = enc_all(PAVE, 0.25)
water_poly = enc_all(WATER, 0.5)
# embankment walls: water boundary edges, minus the bbox edge and minus where roads cross (bridges)
edges = []
inner_clip = CLIP.buffer(-0.5)
bridges = unary_union([b for b in buffers]).intersection(WATER.buffer(2))
for p in polys_of(WATER):
    for rg in [p.exterior] + list(p.interiors):
        ls = LineString(rg.coords).simplify(0.5)
        seg = ls.intersection(inner_clip).difference(bridges)
        for s in ([seg] if isinstance(seg, LineString) else getattr(seg, 'geoms', [])):
            if isinstance(s, LineString) and s.length > 1: edges.append([[r1(x), r1(z)] for x, z in s.coords])

# ---------------------------------------------------------------- rail
rail = []
for w in ways.values():
    t = w.get('tags', {})
    if t.get('railway') not in ('rail', 'light_rail'): continue
    if t.get('tunnel') or num(t.get('layer'), 0) < 0: continue
    ls = LineString(line(w['geometry'])).intersection(CLIP.buffer(20))
    v = 1 if (t.get('bridge') in ('viaduct', 'yes') or num(t.get('layer'), 0) >= 1) else 0
    for part in ([ls] if isinstance(ls, LineString) else getattr(ls, 'geoms', [])):
        if isinstance(part, LineString) and part.length > 3: rail.append({'v': v, 'p': [[r1(x), r1(z)] for x, z in part.simplify(0.8).coords]})

# viaducts: rail on bridges merges into brick masses; where roads or water run beneath, it becomes a deck
via = []
for w in ways.values():
    t = w.get('tags', {})
    if t.get('railway') in ('rail', 'light_rail') and not t.get('tunnel') and (t.get('bridge') in ('viaduct', 'yes') or num(t.get('layer'), 0) >= 1):
        via.append(LineString(line(w['geometry'])).buffer(2.7, cap_style=2, join_style=2))
VIA = unary_union(via).intersection(CLIP).simplify(0.5)
UNDER = ROADS.buffer(0.8).union(WATER)
via_mass = [e for e in enc_all(VIA.difference(UNDER), 0.4) if Polygon(e[0]).area > 12]
via_deck = [e for e in enc_all(VIA.intersection(UNDER), 0.4) if Polygon(e[0]).area > 6]
print('viaduct mass', len(via_mass), 'decks', len(via_deck))

# ---------------------------------------------------------------- points
def pts(pred):
    out = []
    for e in nodes:
        t = e.get('tags', {})
        if pred(t):
            x, z = P(e['lat'], e['lon'])
            if X0 <= x <= X1 and Z0 <= z <= Z1: out.append([r1(x), r1(z)])
    return out
SHOPMAP = {'fast_food': 'food', 'restaurant': 'food', 'cafe': 'cafe', 'pub': 'pub', 'pharmacy': 'pharmacy', 'convenience': 'offlicence', 'alcohol': 'offlicence', 'newsagent': 'offlicence',
           'hairdresser': 'barber', 'beauty': 'barber', 'mobile_phone': 'phone', 'laundry': 'laundry', 'dry_cleaning': 'laundry', 'bookmaker': 'bookie', 'betting': 'bookie', 'vacant': 'shut', 'supermarket': 'offlicence'}
shops = []
for e in nodes:
    t = e.get('tags', {}); k = t.get('shop') or t.get('amenity')
    if k and (t.get('shop') or k in ('fast_food', 'restaurant', 'cafe', 'pub', 'pharmacy')):
        x, z = P(e['lat'], e['lon'])
        if X0 <= x <= X1 and Z0 <= z <= Z1: shops.append([r1(x), r1(z), SHOPMAP.get(k, 'misc')])
places = []
for e in nodes:
    t = e.get('tags', {})
    if 'place' in t and t.get('name'):
        x, z = P(e['lat'], e['lon']); places.append({'n': t['name'], 'x': r1(x), 'z': r1(z), 'k': t['place']})
far = {}
for k, (la, lo) in json.load(open(LMK, encoding='utf-8')).items():
    x, z = P(la, lo); far[k] = [r1(x), r1(z)]

data = {
    'attribution': '© OpenStreetMap contributors (ODbL)', 'city': city, 'bbox': [S, W, N, E], 'origin': [lat0, lon0], 'extent': [r1(X0), r1(Z0), r1(X1), r1(Z1)],
    'roads': road_out, 'roadPoly': roads_poly, 'pavePoly': pave_poly, 'water': water_poly, 'banks': edges, 'green': green_out,
    'buildings': buildings, 'parts': part_out, 'viaMass': via_mass, 'viaDeck': via_deck, 'landmarks': landmarks, 'far': far, 'rail': rail,
    'trees': pts(lambda t: t.get('natural') == 'tree'), 'lamps': pts(lambda t: t.get('highway') == 'street_lamp'),
    'signals': pts(lambda t: t.get('highway') == 'traffic_signals'), 'crossings': pts(lambda t: t.get('highway') == 'crossing' and t.get('crossing') in ('zebra', 'uncontrolled', 'marked', 'traffic_signals')),
    'busStops': pts(lambda t: t.get('highway') == 'bus_stop'), 'benches': pts(lambda t: t.get('amenity') == 'bench'), 'postBoxes': pts(lambda t: t.get('amenity') == 'post_box'),
    'phones': pts(lambda t: t.get('amenity') == 'telephone'), 'bins': pts(lambda t: t.get('amenity') == 'waste_basket'), 'shops': shops, 'places': places,
}
js = '// Map data © OpenStreetMap contributors, licensed under the ODbL 1.0 (openstreetmap.org/copyright).\n// Generated by tools/osm/convert.py: do not edit by hand.\nexport default ' + json.dumps(data, separators=(',', ':'), ensure_ascii=False) + ';\n'
out = f'../../js/data/{city}.js'
open(out, 'w', encoding='utf-8').write(js)
print('wrote', out, round(len(js.encode()) / 1e6, 2), 'MB', 'gzip≈', round(len(zlib.compress(js.encode(), 6)) / 1e6, 2), 'MB')
print({k: len(v) for k, v in data.items() if isinstance(v, list)})
json.dump({'water': mapping(WATER), 'roads': mapping(ROADS)}, open('debug_geo.json', 'w'))
