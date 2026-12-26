"""Real names of public places and landmarks inside the map (never shops or companies), for the big map. Writes js/data/sights.js"""
import json, math
from shapely.geometry import Polygon
d = json.load(open('raw.json', encoding='utf8')); P = lambda la, lo: ((lo + .0785) * 111320 * math.cos(math.radians(51.50625)), (51.50625 - la) * 111270); X, Z = 1004.7, 1077.8; O = {}
for e in d['elements']:
    t = e.get('tags', {}); n = t.get('name'); g = e.get('geometry') or [p for m in e.get('members', []) if m.get('role') == 'outer' for p in m.get('geometry', [])]
    if not n or len(g) < 4 or t.get('highway') or len(n) > 34: continue
    k = 'worship' if t.get('amenity') == 'place_of_worship' or t.get('building') in ('church', 'cathedral', 'chapel') else 'station' if t.get('building') == 'train_station' else 'public' if t.get('amenity') in ('hospital', 'theatre', 'townhall', 'library', 'marketplace', 'fire_station', 'police', 'arts_centre', 'university') or t.get('building') in ('hospital', 'civic', 'castle', 'museum') else 'sight' if t.get('historic') or t.get('tourism') in ('attraction', 'museum', 'gallery') or n in ('The Shard', '30 St Mary Axe', 'The Leadenhall Building', '20 Fenchurch Street', "Hay's Galleria", 'City Hall', "Lloyd's Building", 'Tower 42', '22 Bishopsgate', 'The Royal Exchange', 'Old Billingsgate Market', 'Custom House', 'Leadenhall Market') else 'park' if t.get('leisure') == 'park' else None
    if not k: continue
    q = Polygon([P(p['lat'], p['lon']) for p in g]).buffer(0); c = q.representative_point(); a = q.area
    if a < (120 if k != 'park' else 1500) or abs(c.x) > X or abs(c.y) > Z: continue
    if n in ('Library', 'Chapel', 'Northern Gate', 'Southern Gate', 'Tower Wing', 'Emblem House', 'Nuffield House', 'Tower Link', 'Munro Clinic', 'Tower Bridge Piazza'): continue
    if n not in O or O[n][3] < a: O[n] = [round(c.x), round(c.y), k, round(a)]
for n, (la, lo) in {'Tower Bridge': (51.5055, -.0754), 'London Bridge': (51.5079, -.0877)}.items(): x, z = P(la, lo); O[n] = [round(x), round(z), 'sight', 9999]
L = sorted(([n, *v] for n, v in O.items()), key=lambda v: -v[4]); K = []
for v in L:
    if all(math.hypot(v[1] - w[1], v[2] - w[2]) > 34 for w in K): K.append(v)
open('../../js/data/sights.js', 'w', encoding='utf8').write('// real names of landmarks and public places, from OpenStreetMap (ODbL). Made by tools/osm/names.py: name, x, z, kind, size\nexport default ' + json.dumps(K, ensure_ascii=False, separators=(',', ':')) + ';\n'); print(len(K)); print([v[0] for v in K][:90])
