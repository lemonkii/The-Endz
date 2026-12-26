"""The real outlines of the big sights, for the models in tools/blender/shot_x.py and the space the city leaves for them. python sights_out.py -> sights.json"""
import gzip, json, glob, math
from grid import *
from shapely.geometry import Polygon, LineString, MultiPolygon
from shapely.ops import unary_union, polygonize
WANT = {'palace': ['Buckingham Palace'], 'gallery': ['National Gallery'], 'nelson': ["Nelson's Column"], 'btt': ['BT Tower'], 'tate': ['Tate Modern'], 'globe': ["Shakespeare's Globe"], 'batt': ['Battersea Power Station'], 'marble': ['Marble Arch'], 'welling': ['Wellington Arch'], 'albert': ['Royal Albert Hall'], 'panc': ['St Pancras Renaissance London Hotel'], 'shed': ['St Pancras International Station'], 'nhm': ['Natural History Museum'], 'kings': ["King's Cross Station", "King's Cross", "London King's Cross"], 'bm': ['British Museum'], 'abbey': ['Westminster Abbey'], 'stpauls': ["St Paul's Cathedral"], 'parliament': ['Palace of Westminster', 'Elizabeth Tower', 'Victoria Tower'], 'admiralty': ['Admiralty Arch'], 'centre': ['Centre Point Tower'], 'canada': ['One Canada Square'], 'horse': ['Horse Guards'], 'va': ['Victoria and Albert Museum'], 'harrods': ['Harrods'], 'cath': ['Westminster Cathedral'], 'whiteT': ['White Tower'], 'albertm': ['Albert Memorial'], 'monument': ['The Monument', 'Monument to the Great Fire of London', 'Monument'], 'oxo': ['OXO Tower'], 'o2': ['The O2']}
pt = lambda e: [P(q['lat'], q['lon']) for q in e]
def poly(e):
    if e['type'] == 'way': g = Polygon(pt(e['geometry'])) if len(e.get('geometry', [])) > 3 else None
    elif e['type'] == 'relation':
        L = {r: [LineString(pt(m['geometry'])) for m in e['members'] if m.get('role') == r and len(m.get('geometry', [])) > 1] for r in ('outer', 'inner')}; o = unary_union(list(polygonize(unary_union(L['outer'])))) if L['outer'] else None; g = o.difference(unary_union(list(polygonize(unary_union(L['inner']))))) if o is not None and L['inner'] else o
    else: return None
    return g.buffer(0) if g is not None and not g.is_empty else None
if __name__ == '__main__':
    OUT, seen, parts = {}, set(), {}
    A = [e for f in glob.glob('raw/b_*.json.gz') for e in json.load(gzip.open(f, 'rt', encoding='utf8'))['elements'] if e['type'] != 'node' and 'tags' in e]
    U = {}; [U.setdefault((e['type'], e['id']), e) for e in A]
    for k, N in WANT.items():
        G = [(e, poly(e)) for e in U.values() if e['tags'].get('name') in N and any(t in e['tags'] for t in ('building', 'historic', 'man_made', 'building:part'))]; G = [(e, g) for e, g in G if g is not None]
        if not G: print(k, 'NOT FOUND'); continue
        g = unary_union([g for _, g in G]); g = max(g.geoms, key=lambda q: q.area) if g.geom_type == 'MultiPolygon' and k not in ('parliament',) else g
        ps = []
        for e in U.values():
            t = e['tags']
            if t.get('building:part', 'no') != 'no' and (b := e.get('bounds')):
                x, z = P((b['minlat'] + b['maxlat']) / 2, (b['minlon'] + b['maxlon']) / 2)
                if abs(x - g.centroid.x) < 300 and abs(z - g.centroid.y) < 300 and (q := poly(e)) is not None and g.buffer(2).contains(q.representative_point()): ps.append(([[round(v, 1) for v in p] for p in max(getattr(q, 'geoms', [q]), key=lambda s: s.area).simplify(.3).exterior.coords], t.get('height') or t.get('building:levels'), t.get('min_height') or t.get('building:min_level'), t.get('roof:shape'), t.get('building:material') or t.get('building:colour')))
        L = [q.simplify(.35) for q in getattr(g, 'geoms', [g])]; OUT[k] = dict(p=[[[round(v, 2) for v in p] for p in q.exterior.coords] for q in L], holes=[[[round(v, 2) for v in p] for p in r.coords] for q in L for r in q.interiors], parts=ps)
        print(k, 'area', round(g.area), 'pts', sum(len(q.exterior.coords) for q in L), 'holes', sum(len(q.interiors) for q in L), 'centre', round(g.centroid.x, 1), round(g.centroid.y, 1), 'parts', len(ps), sorted({str(p[1]) for p in ps})[:12])
    json.dump(OUT, open('sights.json', 'w'))
