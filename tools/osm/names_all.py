"""Real names of landmarks, parks and public places over the whole map (never shops or companies), for the big map. Keeps what names.py found round home and adds the other blocks. Writes js/data/sights.js. python names_all.py"""
import glob, gzip, json, math, re, shapely
from concurrent.futures import ProcessPoolExecutor
from grid import P, rect
from sights_out import poly
F = '../../js/data/sights.js'
SIGHTS = {'Buckingham Palace', 'Palace of Westminster', 'BT Tower', "Nelson's Column", 'Admiralty Arch', 'Horse Guards', 'Harrods', 'One Canada Square', 'Battersea Power Station', 'Centre Point', 'Somerset House', 'The O2', 'Tate Modern', 'Tate Britain', 'Lancaster House', "St James's Palace", 'Royal Albert Hall', 'Royal Festival Hall', 'Royal Opera House', 'The Old Bailey', 'Barbican Centre', 'Selfridges'} - {'Harrods', 'Selfridges'}
def kind(t):
    if t.get('amenity') == 'place_of_worship' or t.get('building') in ('church', 'cathedral'): return 'worship'
    if t.get('building') == 'train_station' or t.get('railway') == 'station': return 'station'
    if t.get('name') in SIGHTS or t.get('tourism') in ('attraction', 'museum', 'gallery'): return 'sight'
    if t.get('amenity') in ('hospital', 'theatre', 'townhall', 'library', 'marketplace', 'university') or t.get('building') in ('museum', 'palace'): return 'public'
    if t.get('leisure') in ('park', 'garden', 'common', 'stadium') or t.get('place') == 'square': return 'park'
LEAST = dict(worship=900, station=2500, sight=250, public=2200, park=5000)
def one(f):
    O = []
    for e in json.load(gzip.open(f, 'rt', encoding='utf8'))['elements']:
        t = e.get('tags', {}); n = t.get('name')
        if e['type'] == 'node' or not n or len(n) > 34 or t.get('highway') or t.get('access') in ('private', 'no') or not n.isascii() and not all(ord(c) < 0x250 or c in '’–' for c in n): continue
        k = kind(t); q = poly(e) if k else None
        if q is None or q.is_empty or q.area < LEAST[k]: continue
        c = q.representative_point(); n = {'Kia Oval': 'The Oval', 'Emirates Stadium': 'Highbury stadium'}.get(n, n); n != 'Harrods' and not re.search('Brewery|Cleveland Clinic', n) and O.append([n, round(c.x), round(c.y), k, round(q.area)])
    return O
if __name__ == '__main__':
    s = open(F, encoding='utf8').read(); home = [v for v in json.loads(s[s.index('['):].rstrip().rstrip(';')) if abs(v[1]) < 1004.7 and abs(v[2]) < 1077.8]; B = sorted(glob.glob('raw/b_*.json.gz')); best = {}
    with ProcessPoolExecutor(6) as ex:
        for O in ex.map(one, B):
            for v in O:
                if abs(v[1]) < 1004.7 and abs(v[2]) < 1077.8: continue
                if v[0] not in best or best[v[0]][4] < v[4]: best[v[0]] = v
    BR = {'Westminster Bridge': (51.5009, -.1220), 'Waterloo Bridge': (51.5086, -.1169), 'Blackfriars Bridge': (51.5097, -.1044), 'Southwark Bridge': (51.5086, -.0940), 'Millennium Bridge': (51.5095, -.0985), 'Lambeth Bridge': (51.4944, -.1232), 'Vauxhall Bridge': (51.4875, -.1268), 'Chelsea Bridge': (51.4848, -.1501), 'Albert Bridge': (51.4823, -.1667), 'Battersea Bridge': (51.4811, -.1726), 'London Eye': (51.5033, -.1196), 'Big Ben': (51.5007, -.1246), 'Trafalgar Square': (51.5080, -.1281), 'Piccadilly Circus': (51.5100, -.1345), 'Leicester Square': (51.5103, -.1301), 'Covent Garden': (51.5119, -.1235), 'Oxford Circus': (51.5152, -.1419), 'Marble Arch': (51.5131, -.1589), 'Wellington Arch': (51.5025, -.1508), "Nelson's Column": (51.5077, -.1279)}
    for n, (a, b) in BR.items(): x, z = P(a, b); best[n] = [n, round(x), round(z), 'sight', 9999]
    K = []; [K.append(v) for v in sorted([*best.values(), *home], key=lambda v: -v[4]) if all(math.hypot(v[1] - w[1], v[2] - w[2]) > (34 if v in home else 60) for w in K)]
    open(F, 'w', encoding='utf8', newline='\n').write('// real names of landmarks and public places, from OpenStreetMap (ODbL). Made by tools/osm/names.py and names_all.py: name, x, z, kind, size\nexport default ' + json.dumps(K, ensure_ascii=False, separators=(',', ':')) + ';\n'); print(len(home), '->', len(K), [v[0] for v in K][:120])
