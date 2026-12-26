"""Downloads the map data for every block (OpenStreetMap, ODbL) from the public Overpass servers, one at a time with a rest between. Skips what is already here. python -P fetch_grid.py [i,j ...]"""
import subprocess, sys, os, json, time, gzip
from grid import *
Q = '''[out:json][timeout:180][maxsize:900000000];(
way["building"]({b});relation["building"]({b});way["building:part"]({b});relation["building:part"]({b});way["highway"]({b});way["railway"~"^(rail|light_rail|subway|platform|station)$"]({b});
way["leisure"~"^(park|garden|pitch|playground|common|marina|stadium|track)$"]({b});relation["leisure"~"^(park|garden|common|stadium)$"]({b});way["landuse"~"^(grass|recreation_ground|cemetery|village_green|forest)$"]({b});relation["landuse"~"^(grass|recreation_ground|cemetery|forest)$"]({b});
way["natural"~"^(water|scrub|wood)$"]({b});relation["natural"~"^(water|wood)$"]({b});way["waterway"~"^(dock|canal|river)$"]({b});way["amenity"~"^(parking|fountain|place_of_worship|theatre|marketplace|hospital|university)$"]({b});way["place"="square"]({b});way["man_made"~"^(pier|bridge|tower|chimney|monument|obelisk)$"]({b});
way["historic"~"^(monument|memorial|castle|palace|building|city_gate)$"]({b});way["tourism"~"^(attraction|museum|gallery)$"]({b});
node["natural"="tree"]({b});node["highway"~"^(street_lamp|bus_stop|traffic_signals|crossing)$"]({b});node["amenity"~"^(bench|post_box|telephone|waste_basket|pub|fast_food|restaurant|cafe|pharmacy|bar|theatre|cinema|fountain)$"]({b});node["shop"]({b});node["place"]({b});node["railway"~"^(station|subway_entrance)$"]({b});node["historic"~"^(monument|memorial)$"]({b});node["man_made"~"^(tower|obelisk|monument)$"]({b});node["tourism"~"^(attraction|museum|gallery|artwork)$"]({b});
);out geom qt;'''
U = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']; os.makedirs('raw', exist_ok=True)
def get(q, f):
    for k in range(7):
        open('raw/q.txt', 'w').write(q); r = subprocess.run(['curl', '-sS', '-m', '240', '--compressed', '-A', 'game-map-builder/1.0', '--data-urlencode', 'data@raw/q.txt', U[0], '-o', 'raw/tmp.json'], capture_output=True, text=True)
        try:
            d = json.load(open('raw/tmp.json', encoding='utf8'))
            if d.get('remark') and 'error' in d['remark']: raise ValueError(d['remark'][:120])
            with gzip.open(f, 'wt', encoding='utf8') as o: json.dump(d, o)
            return len(d['elements'])
        except Exception as e: print('  again', k, str(e)[:100], r.stderr[:100], flush=True); time.sleep(60 * 2 ** k)          # the server asks for this: wait, then twice as long each time
    return None
if not os.path.exists('raw/river.json.gz'): s, w = LL(rect(-6, 3)[0], rect(0, 3)[3]); n, e = LL(rect(3, 0)[2], rect(0, -4)[1]); print('river', get(f'[out:json][timeout:180];(relation["natural"="water"]["water"~"river|canal"]({s},{w},{n},{e});way["natural"="water"]["water"="river"]({s},{w},{n},{e}););out geom;', 'raw/river.json.gz'), flush=True); time.sleep(60)
todo = [tuple(map(int, a.split(','))) for a in sys.argv[1:]] or [c[:2] for c in cells()]
for i, j in todo:
    f = f'raw/b_{i}_{j}.json.gz'
    if os.path.exists(f): continue
    x0, z0, x1, z1 = rect(i, j); s, w = LL(x0 - 90, z1 + 90); n, e = LL(x1 + 90, z0 - 90); t = time.time(); k = get(Q.replace('{b}', f'{s:.6f},{w:.6f},{n:.6f},{e:.6f}'), f); print((i, j), k, round(time.time() - t), 's', os.path.getsize(f) // 1024 if k else 0, 'KB', flush=True); time.sleep(60)
print('DONE', len([f for f in os.listdir('raw') if f.startswith('b_')]))
