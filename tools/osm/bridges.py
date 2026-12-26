"""The Thames bridges, one table for everybody: city.py takes the deck, kerbs and piers from here, sights_br.py the looks (through bridges_geo.json).
c = centre line from bank to bank (the map draws several of them as two roads side by side), cw = carriageway, dw = whole deck, piers = where the map has them. python bridges.py -> bridges_geo.json"""
import json, math, os, glob, shapely; from shapely.geometry import LineString, Polygon, Point; HERE = os.path.dirname(os.path.abspath(__file__))
R = {                                                      # roads. Widths from the listings (Survey of London, Structurae, Historic England)
 'Waterloo Bridge': dict(k='waterloo', c=[(-2763, -443.5), (-2688.5, -313), (-2551.5, -65.5)], cw=17.6, dw=25, piers=[(-2714, -354), (-2676, -287), (-2639, -220), (-2601, -154)]),
 'Blackfriars Bridge': dict(k='blackfriars', c=[(-1791, -512), (-1795.2, -247)], cw=19, dw=32, n=4),
 'Southwark Bridge': dict(k='southwark', c=[(-1118, -183), (-1040, -393)], cw=10.4, dw=17, piers=[(-1100, -229), (-1085, -270), (-1068, -314), (-1053, -356)]),
 'London Bridge': dict(k='london', c=[(-672.7, -33), (-653.9, -112), (-612.1, -302)], cw=20.4, dw=32, piers=[(-646, -148), (-624, -249)]),
 'Lambeth Bridge': dict(k='lambeth', c=[(-3202, 1273.5), (-2967, 1312)], cw=11, dw=18.3, piers=[(-3161, 1281), (-3112, 1289), (-3058, 1298), (-3008, 1306)]),
 'Vauxhall Bridge': dict(k='vauxhall', c=[(-3468, 1986), (-3319, 2092), (-3256, 2141)], cw=16.8, dw=24.4, piers=[(-3424, 2017), (-3384, 2045), (-3343, 2074), (-3303, 2102)]),
 'Chelsea Bridge': dict(k='chelsea', c=[(-4953, 2295), (-4925, 2524)], cw=11.5, dw=19.6, piers=[(-4947, 2349), (-4934, 2455)]),
 'Albert Bridge': dict(k='albert', c=[(-6142.5, 2552), (-6077.5, 2758)], cw=8.2, dw=12.6, at=(.235, .47, .53, .765)),
 'Battersea Bridge': dict(k='battersea', c=[(-6570, 2678), (-6452, 2886)], cw=8.4, dw=13, piers=[(-6549, 2716), (-6526, 2757), (-6500, 2804), (-6477, 2845)]),
 'Wandsworth Bridge': dict(k='wandsworth', c=[(-7643, 4448), (-7623, 4482), (-7511, 4668)], cw=11.6, dw=18.3, piers=[(-7600, 4523), (-7554, 4601)]),
 'Putney Bridge': dict(k='putney', c=[(-9254, 4257), (-9345, 4390), (-9368, 4420), (-9377, 4433)], cw=12, dw=22, piers=[(-9278, 4295), (-9304, 4331), (-9333, 4372), (-9358, 4409)])}
W = {                                                      # for walkers. Hammersmith Bridge has been shut to traffic since 2019, so it is one here
 'jubilee_w': dict(c=[(-2743, 54), (-3028, -86)], dw=4.7, n=5, names=('Golden Jubilee Bridge',)), 'jubilee_e': dict(c=[(-2763, 95), (-3054, -45)], dw=4.7, n=5, names=('Golden Jubilee Bridge',)),
 'millennium': dict(c=[(-1392, -260), (-1381, -531)], dw=4, at=(.36, .80), names=('Millennium Bridge',)), 'hammersmith': dict(c=[(-10575, 2068), (-10449, 1877)], dw=13, at=(.225, .775), names=('Hammersmith Bridge', ''))}
T = {                                                      # railways, on the viaduct's own deck: a point near the middle, spans
 'hungerford': ((-2888, 10), 6), 'cannon': ((-920, -235), 5), 'blackrail': ((-1716, -388), 5), 'grosvenor': ((-4775, 2392), 4), 'cremorne': ((-6950, 3680), 5), 'fulham': ((-9088, 4467), 5)}
LAMP = dict(waterloo=(33, 6.2), blackfriars=(27, 4.6), southwark=(24, 4.4), london=(30, 6.2), lambeth=(25, 4.6), vauxhall=(33, 6.6), chelsea=(26, 4.6), albert=(19, 3.6), battersea=(27, 4.6), wandsworth=(34, 6.6), putney=(27, 4.8), hammersmith=(24, 4.2))          # one every so many metres on both parapets, height of the light
for v in [*R.values(), *W.values()]: v['l'] = LineString(v['c'])
def longer(p, e=7):                                        # a bridge often ends on the map a few metres short of the bank
    (ax, az), (bx, bz), (cx, cz), (dx, dz) = p[0], p[1], p[-2], p[-1]; l_, k_ = math.dist(p[0], p[1]) or 1, math.dist(p[-2], p[-1]) or 1; return [(ax + (ax - bx) / l_ * e, az + (az - bz) / l_ * e), *map(tuple, p[1:-1]), (dx + (dx - cx) / k_ * e, dz + (dz - cz) / k_ * e)]
strip = lambda p, w, e=0: LineString(longer(p, e) if e else p).buffer(w / 2, cap_style='flat', join_style='mitre')
UNDER = ('Waterloo Bridge', 'London Bridge', 'Newham Way', 'Barking Road')
def through(D):                                            # low buildings the map puts underneath these raised roads (the cinema below Waterloo Bridge, the vaults at Tooley Street): the ground is flat here, so the road and its pavements go straight through them
    if D.get('block') == [2, 0]: D['roads'].append(dict(k='unclassified', w=13.6, n='Great Wharf Bridge', o=0, b=1, p=[[4279.6, 46.4], [4285.2, 8.6]]))          # the map leaves out the middle of this bridge
    rs = [strip(r['p'], r['w'] + 6.4, 2) for r in D['roads'] if r['n'] in UNDER and r['w'] > 5 and len(r['p']) > 1]; n = 0
    if not rs: return 0
    U = shapely.union_all(rs).buffer(3).buffer(-3); X = [LineString(r['p']).buffer(2) for r in D['roads'] if r['n'] in UNDER and r['w'] > 5]
    for k in ('buildings', 'parts'):
        out = []
        for b in D[k]:
            g = Polygon(b['p'][0], b['p'][1:]).buffer(0)
            if b['h'] < 8 and b.get('mh', 0) < 4 and any(g.intersection(x).area > 12 for x in X):
                n += 1; out += [{**b, 'p': [[list(c) for c in r.coords][:-1] if b['p'][0][0] != b['p'][0][-1] else [list(c) for c in r.coords] for r in (q.exterior, *q.interiors)]} for q in (lambda d: getattr(d, 'geoms', [d]))(g.difference(U).simplify(.1)) if q.geom_type == 'Polygon' and q.area > 25 and not q.buffer(-1.5).is_empty]
            else: out.append(b)
        D[k] = out
    return n
def near(clip): return [v for v in R.values() if v['l'].distance(clip) < 40]
def zone(clip, m=3): z = [strip(v['c'], v['dw'] + 2 * m, 9) for v in near(clip)]; return shapely.union_all(z) if z else Polygon()          # where a bridge brings its own parapets, piers and lamps
def shape(road, water, roads, clip):                       # the carriageway over the water: one straight ribbon for the big bridges, no gap between the two halves of the others
    for v in near(clip):
        z = strip(v['c'], v['dw'] + 26, 9).intersection(water.buffer(1.5)); road = shapely.union_all([road.difference(z), strip(v['c'], v['cw'], 9).intersection(z).intersection(clip)])
        for e in (v['c'][0], v['c'][-1]):                  # where it meets the bank the kerb runs over in a slant, not in a step
            d = Point(e).buffer(30); q = road.intersection(d); road = shapely.union_all([road, q.buffer(5).buffer(-5).intersection(d.buffer(-6)).difference(water.difference(z))]).intersection(clip)
    zn = zone(clip); s = [strip(r['p'], r['w'], 1) for r in roads if r['b'] and r['w'] > 5 and len(r['p']) > 1]; s = [q for q in s if not zn.contains(q.centroid)]
    if s: u = shapely.union_all(s); f = u.buffer(3.2, join_style='mitre').buffer(-3.2, join_style='mitre').difference(u); road = shapely.union_all([road, f.intersection(water.buffer(8)), u.intersection(water.buffer(3))]).intersection(clip)
    for near_, c in (([v['l'].buffer(45) for v in near(clip)], 1.3), ([LineString(r['p']).buffer(45) for r in roads if r['b'] and r['w'] > 5 and len(r['p']) > 1], .5)):          # no slivers of pavement down the middle where a bridge comes ashore (real central reservations of the big roads stay)
        if near_: E = shapely.union_all(near_).intersection(clip); road = shapely.union_all([road, road.intersection(E).buffer(c, join_style='mitre').buffer(-c, join_style='mitre').difference(water).intersection(E.buffer(-3))]).intersection(clip)
    return road
def decks(roads, clip):                                    # all bridge decks for vehicles, pavements included
    zn = zone(clip); return shapely.union_all([strip(v['c'], v['dw'], 9) for v in near(clip)] + [strip(r['p'], r['w'] + 5.2, 0 if r['n'] == 'Tower Bridge' else 3 if r['n'] == 'Westminster Bridge' else 10) for r in roads if r['b'] and r['w'] > 5 and not zn.contains(LineString(r['p']).interpolate(.5, normalized=True))])
def feet(foot, clip):                                      # pavements the map draws as bridges of their own belong to the road bridge; the great footbridges become one line each
    out = []; zn = zone(clip, 6)
    for q in foot:
        l = LineString(q['p']); g = next((n for n, v in W.items() if q['n'] in v['names'] and l.intersection(v['l'].buffer(9)).length > .6 * l.length and l.length > 60), None)
        if g or l.intersection(zn).length > .55 * l.length: continue
        out.append(q)
    return out + [dict(p=[list(p) for p in v['c']], w=v['dw'], n=n, own=1) for n, v in W.items() if v['l'].intersection(clip).length > 1]
def main():
    import pickle; c_ = HERE + '/bridges_river.pkl'; BL = {(-1, 0), (0, 0), (-2, 0), (-1, 1), (-2, 1), (-3, 1), (-4, 2), (-4, 1), (-5, 2), (-5, 1), (-3, 2)}          # the blocks along the Thames from Hammersmith to the Tower
    if not os.path.exists(c_):
        WA, V, IS = [], [], []
        for i, j in BL:
            D = json.load(open(f'{HERE}/built/D_{i}_{j}.json', encoding='utf8')); WA += [Polygon(w[0], w[1:]).buffer(0) for w in D['water']]; V += [Polygon(v[0], v[1:]).buffer(0) for v in D['viaDeck'] + D['viaMass']]; IS += [Polygon(k) for w in D['water'] for k in w[1:] if 60 < Polygon(k).area < 1500]
        TH = max(shapely.union_all(WA).buffer(.3).geoms, key=lambda g: g.area); TH = Polygon(TH.exterior, [i for i in TH.interiors if Polygon(i).area > 1500]); pickle.dump((TH, shapely.union_all(V).buffer(.6).buffer(-.6), IS), open(c_, 'wb'))
    TH, V, IS = pickle.load(open(c_, 'rb')); TH4 = TH.buffer(4); shapely.prepare(TH4); OUT = {}
    at = lambda l, s: (lambda p, q: (p.x, p.y, (q.x - p.x) / 1, (q.y - p.y) / 1))(l.interpolate(min(s, l.length - 1)), l.interpolate(min(s, l.length - 1) + 1)) if s < l.length - 1 else (lambda p, q: (p.x + (q.x - p.x) * (s - l.length), p.y + (q.y - p.y) * (s - l.length), q.x - p.x, q.y - p.y))(l.interpolate(l.length), LineString([l.interpolate(l.length - 1), l.interpolate(l.length)]).interpolate(1))
    for n, v in {**{a['k']: a for a in R.values()}, **W}.items():
        l = LineString(longer(v['c'], 9)); L = l.length; ST = [i * L / round(L / 1) for i in range(round(L / 1) + 1)]; wet = {}; h = v['dw'] / 2
        for sd in (-1, 1):                                 # sd = +1: to the right hand, walking from the first point (x east, z south)
            w = [s for s in ST for x, z, tx, tz in [at(l, s)] if TH4.contains(Point(x - tz * sd * (h + .3), z + tx * sd * (h + .3)))]; wet[sd] = (min(w), max(w))
        s0, s1 = max(a[0] for a in wet.values()) + 4, min(a[1] for a in wet.values()) - 4; P = [l.project(Point(p)) for p in v.get('piers', ())] or [s0 + (s1 - s0) * t for t in (v['at'] if 'at' in v else [i / (v['n'] + 1) for i in range(1, v['n'] + 1)])]
        c = l.interpolate(L / 2); OUT[n] = dict(o=[round(c.x, 1), round(c.y, 1)], l=[[round(a, 2) for a in p] for p in l.coords], h=h, cw=v.get('cw', v['dw']), wet=[[round(a, 1) for a in wet[k]] for k in (-1, 1)], piers=sorted(round(p, 1) for p in P))
        if n in LAMP: e, y = LAMP[n]; k = max(1, round((s1 - s0) / e)); OUT[n]['lamps'] = [[round(s0 + (s1 - s0) * (i + .5) / k, 1), sd, y, *(lambda q: (round(q[0] - q[3] * sd * (h + .15), 2), round(q[1] + q[2] * sd * (h + .15), 2)))(at(l, s0 + (s1 - s0) * (i + .5) / k))] for i in range(k) for sd in (-1, 1) if min([abs(s0 + (s1 - s0) * (i + .5) / k - p) for p in P] or [99]) > (4 if n in ('chelsea', 'albert', 'hammersmith') else 0)]
        print(n, 'length', round(L), 'over water', round(s0), round(s1), 'piers', OUT[n]['piers'])
    for n, ((x, z), sp) in T.items():
        q = V.intersection(TH.buffer(1)); q = min(getattr(q.buffer(4).buffer(-4), 'geoms', [q]), key=lambda g: g.distance(Point(x, z))); r = q.minimum_rotated_rectangle; c = list(r.exterior.coords); a, b = (0, 1) if math.dist(c[0], c[1]) > math.dist(c[1], c[2]) else (1, 2)
        across = LineString([c[a], c[b]]); o = LineString([c[(a + 3) % 4], c[(b + 1) % 4]]); o = o if math.dist(o.coords[0], across.coords[0]) < math.dist(o.coords[1], across.coords[0]) else LineString(list(o.coords)[::-1]); l = LineString([((p[0] + e[0]) / 2, (p[1] + e[1]) / 2) for p, e in zip(across.coords, o.coords)]); L = l.length; E = []
        for i in range(25):                                # how far out the two sides stand, every twenty-fourth of the way
            s = min(max(L * i / 24, 1.5), L - 1.5); px, pz, tx, tz = at(l, s); k = LineString([(px + tz * 60, pz - tx * 60), (px - tz * 60, pz + tx * 60)]).intersection(q); b_ = [(-(e[0] - px) * tz + (e[1] - pz) * tx) for g in getattr(k, 'geoms', [k]) for e in g.coords] or [0]; E.append([round(min(b_), 2), round(max(b_), 2)])
        c_ = l.interpolate(L / 2); OUT[n] = dict(o=[round(c_.x, 1), round(c_.y, 1)], l=[[round(a_, 2) for a_ in p] for p in l.coords], e=E, piers=[round(L * i / sp, 1) for i in range(1, sp)], rail=1); print(n, 'length', round(L), 'sides', E[0], E[12], E[-1])
        g = [l.project(i.centroid) for i in IS if i.centroid.distance(q) < 6]; print('   pier islands at', sorted(round(v) for v in g)); OUT[n]['piers'] = sorted({round(v, 1) for v in g if 8 < v < L - 8}) or OUT[n]['piers']
    json.dump(OUT, open(HERE + '/bridges_geo.json', 'w'), separators=(',', ':'))
if __name__ == '__main__': main()
