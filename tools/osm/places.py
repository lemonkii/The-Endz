"""What the map says stands in each block, by kind, for tools/blender/city_places.py: places/P_<i>_<j>.json. A thing goes to the block its middle is in.  python places.py   (all blocks, about 20 s)
boat = boathouse, slip = slipway, pier, pitch, track, play = playground, band = bandstand, gas = gasholder, fount = fountain, grave = burial ground, church, stadium, home = houseboat, stage = theatre / cinema / museum / library and so on"""
import json, os, re, sys
from multiprocessing import Pool
import raws
from grid import rect
HERE = os.path.dirname(os.path.abspath(__file__))
def ring(g, t=.3):
    if g.geom_type == 'MultiPolygon': g = max(g.geoms, key=lambda q: q.area)
    g = g.simplify(t); c = (g.exterior if g.geom_type == 'Polygon' else g).coords; return [[round(x, 1), round(z, 1)] for x, z in (c[:-1] if g.geom_type == 'Polygon' else c)]
def holes(g, t=.3): g = max(g.geoms, key=lambda q: q.area) if g.geom_type == 'MultiPolygon' else g; return [[[round(x, 1), round(z, 1)] for x, z in r.simplify(t).coords[:-1]] for r in getattr(g, 'interiors', []) if r.length > 8]
num = lambda v: float(re.match(r'[\d.]+', v).group()) if v and re.match(r'\d', v) else None
STAGE = dict(theatre='theatre', cinema='cinema', library='library', fire_station='fire', police='police', arts_centre='arts', courthouse='court', townhall='hall', events_venue='venue', concert_hall='theatre', music_venue='venue')
def sort(t, g):
    b, l, m, a = t.get('building'), t.get('leisure'), t.get('man_made'), t.get('amenity'); poly = g.geom_type.endswith('Polygon'); A = g.area; low = (t.get('name', '') + t.get('club', '')).lower()
    if 'unnels)' in t.get('name', ''): return None
    if t.get('disused') == 'yes' or t.get('demolished') or 'proposed' in str(l): return None
    if poly and b not in (None, 'no', 'roof') and (b == 'boathouse' or ('rowing' in t.get('sport', '') or 'boat house' in low or 'boathouse' in low) and a not in ('pub', 'restaurant', 'cafe')): return 'boat', {}
    if l == 'slipway' or m in ('slip', 'slipway'): return ('slip', {}) if num(t.get('layer', '0')) is not None else None
    if m == 'pier' and b in (None, 'no'): return 'pier', dict(f=t.get('floating') != 'no', w=num(t.get('width')), n=t.get('name', '') if 'ier' in t.get('name', '') else '')
    if l == 'track' and poly and A > 300: return 'track', dict(s=t.get('sport', ''))
    if l == 'pitch' and poly and A > 20 and t.get('indoor') != 'yes' and b in (None, 'no'): return 'pitch', dict(s=t.get('sport', ''), f=t.get('surface', ''))
    if l == 'playground' and poly and A > 12 and t.get('indoor') != 'yes': return 'play', {}
    if poly and b == 'houseboat': return 'home', {}
    if poly and 'bandstand' in (l, a, b): return 'band', {}
    if poly and (m in ('gasometer', 'storage_tank') and 'gas' in str(t).lower() or b == 'gasometer' or 'gas holder' in low or 'gasholder' in low and 'park' not in low) and A > 400: return 'gas', dict(h=num(t.get('height')), n=t.get('name', ''))
    if poly and (m == 'chimney' or b == 'chimney') and A < 140: return 'chim', dict(h=num(t.get('height')))
    if poly and m in ('storage_tank', 'silo') and 12 < A < 900: return 'tank', dict(h=num(t.get('height')))
    if poly and a == 'shelter' and b not in (None, 'no', 'roof') and t.get('shelter_type') != 'public_transport' and 6 < A < 120: return 'shel', {}
    if poly and b in ('train_station', 'transportation') and 60 < A < 5000 and not ((num(t.get('layer')) or 0) >= 1 and not t.get('name') and not t.get('building:levels')): return 'stn', dict(n=t.get('name', ''))
    if a == 'fountain': return 'fount', {}
    if poly and (t.get('landuse') == 'cemetery' or a == 'grave_yard' or 'burial' in low or 'churchyard' in low) and b is None and A > 250: return 'grave', {}
    if poly and l == 'stadium' and A > 9000: return 'stadium', dict(n=t.get('name', ''), s=t.get('sport', ''))
    if poly and b not in (None, 'no') and A > 60 and (b in ('church', 'chapel', 'cathedral') or a == 'place_of_worship' and t.get('religion') == 'christian'): return 'church', dict(n=t.get('name', ''), h=num(t.get('height')), l=num(t.get('building:levels')))
    if poly and b not in (None, 'no') and A > 60 and (b in ('mosque', 'temple', 'synagogue') or a == 'place_of_worship'): return 'faith', dict(r=t.get('religion', ''), n=t.get('name', ''))
    if b not in (None, 'no') and poly and A > 80 and (a in STAGE or t.get('tourism') in ('museum', 'gallery')): return 'stage', dict(t=STAGE.get(a) or t['tourism'], n=t.get('name', ''))
    if g.geom_type == 'Point' and (a in ('theatre', 'cinema') or t.get('tourism') == 'museum') and t.get('name'): return 'stage', dict(t=STAGE.get(a) or 'museum', n=t['name'])
def one(b):
    r = rect(*b); o = {}
    for k, t, g, i in raws.shapes(*b):
        s = sort(t, g)
        if not s: continue
        c = g.representative_point()
        if not (r[0] <= c.x < r[2] and r[1] <= c.y < r[3]): continue
        k_, e = s; e = {a: v for a, v in e.items() if v not in (None, '')}; e['p'] = ring(g) if k != 'node' else [[round(g.x, 1), round(g.y, 1)]]; e['i'] = i % 100003
        if k == 'line': e['l'] = 1
        if holes(g) if k == 'poly' else 0: e['o'] = holes(g)
        o.setdefault(k_, []).append(e)
    json.dump(o, open(f'{HERE}/places/P_{b[0]}_{b[1]}.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); return {k: len(v) for k, v in o.items()}
if __name__ == '__main__':
    os.makedirs(HERE + '/places', exist_ok=True); B = [tuple(map(int, f[2:-8].split('_'))) for f in os.listdir(HERE + '/raw') if f.startswith('b_')]
    with Pool(4) as p: R = p.map(one, B)
    T = {}; [T.__setitem__(k, T.get(k, 0) + n) for r in R for k, n in r.items()]; print(len(B), 'blocks', T)
