"""Compiles the real London map (js/data/london-se1.js, from OpenStreetMap) into assets/london/city.glb:
fitted facades, ground, lamps, a lamp-light map with building shadows, collision, props and routes.
Map axes: x east, z south, metres. Run from tools/blender:  python city.py"""
import ctypes, os; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40) if os.name == 'nt' else os.nice(10)      # lowest priority: the PC stays free for whatever else is running
import json, math, struct, gzip, io, time, os, sys, random
import numpy as np, cv2, shapely, shapely.ops
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely import STRtree
from shapely.geometry.polygon import orient
def _sure(nm):                                             # a few shapes make GEOS give up: then clean both, put them on a fine grid and try once more
    old = getattr(shapely, nm)
    def f(a, b, *r, **k):
        try: return old(a, b, *r, **k)
        except shapely.errors.GEOSException: c = lambda g: shapely.make_valid(shapely.set_precision(shapely.make_valid(g), .005)); print('  tried again:', nm, flush=True); return old(c(a), c(b), grid_size=.005)
    return f
for _n in ('intersection', 'difference'): setattr(shapely, _n, _sure(_n)); setattr(shapely.geometry.base.BaseGeometry, _n, (lambda g: lambda self, o, *r, **k: g(self, o))(getattr(shapely, _n)))
snapped = lambda g: shapely.set_precision(shapely.set_precision(g, .01), 0)          # points on a 1 cm grid, but no grid left on the shape: with one, buffer(-x) wipes whole buildings out
T0 = time.time(); HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = HERE + '/../../'
def log(*a): print(f'{time.time() - T0:5.1f}s', *a, flush=True)
BLOCK = tuple(int(v) for v in os.environ.get('BLOCK', '0,0').split(',')); HOME = BLOCK == (0, 0); TAG = '%d_%d' % BLOCK; OUTB = HERE + '/../osm/blocks/'          # which 2 km block of London this run builds (tools/osm/grid.py). (0,0) is the first one, with the video's own places in it
s = open(ROOT + 'js/data/london-se1.js', encoding='utf8').read(); D0 = json.loads(s[s.index('{'):].rstrip().rstrip(';')); D = json.load(open(OUTB + f'D_{TAG}.json', encoding='utf8')); D['landmarks'] = D0['landmarks']; sys.path.insert(0, HERE + '/../osm'); import grid, districts, landmarks as OWNL, bridges as BR, flyovers as FL; BR.through(D); FL.clear(D)
NEXT = {(a, b) for a, b, *_ in grid.cells()} if not os.environ.get('ALONE') else set()          # the blocks that exist round it
X0, Z0, X1, Z1 = D['extent']; R = random.Random(1851 + BLOCK[0] * 131 + BLOCK[1] * 17); CITYP = next(q for n, q, v in districts.POLY if n == 'City'); isCity = (lambda x, z: z < -420) if HOME else (lambda x, z: CITYP.contains(Point(x, z)) or districts.of(x, z)[1]['big'] in ('stone', 'office') and districts.of(x, z)[0] != 'Nine Elms')
_e = sbox(X0, Z0, X1, Z1); D['roads'] = [{**r, 'p': [list(c) for c in g.coords]} for r in D['roads'] for i_ in [LineString(r['p']).intersection(_e)] for g in ([i_] if i_.geom_type == 'LineString' else getattr(i_, 'geoms', [])) if g.geom_type == 'LineString' and g.length > .5]
ROAD, PAVE, GREEN, WATER = -.08, .05, .05, -4.2; CH = 128
# ---------------------------------------------------------------- sheets: name, metres wide, metres high, units across, storeys, gain for lit parts
SH = {}; ORDER = []
def sheet(n, w, h=None, u=1, gain=.9): SH[n] = dict(i=len(ORDER), w=w, h=h or w, u=u, gain=gain); ORDER.append(n)
for k in 'abc': sheet('lit_terr2_' + k, 9.2, 5.6, 2)
for k in 'abc': sheet('lit_terr3_' + k, 8.8, 7.3, 2)
sheet('lit_rear', 8.8, 7.3, 2)
for k in 'abcd': sheet('lit_upper_' + k, 7.5, 4.6)
for k in 'abw': sheet('lit_council_' + k, 7.5, 5.4)
sheet('lit_deck', 7.5, 5.4); sheet('lit_panel', 7.5, 5.4, 3); sheet('lit_lobby', 7.5, 2.7); sheet('lit_modern', 8, 6); sheet('lit_ware', 9, 7); sheet('lit_stone', 8, 7.2, 4); sheet('lit_stone_g', 8, 4.6, 2); sheet('lit_offg', 8, 4.4, 4); sheet('garage_row', 7.5, 2.7, 3); sheet('lit_back', 7.5, 3.4)
sheet('lit_wharf', 34, 22, 4); sheet('lit_onear', 16, 13.8, 4); sheet('lit_oconc', 15.2, 12.4, 4); sheet('lit_opod', 16, 12.4, 4); sheet('lit_opale', 12, 12.4, 4); sheet('lit_offg2', 8, 4.4, 4); sheet('lit_ot1', 12, 12, 4); sheet('lit_ot2', 12, 12, 4)
sheet('lit_viaduct', 18, 10.7, 2)
SHOPS = 'grocer offy pound dots maureen chips kebab barber fone pub books cabs cash saffron tailor records grocer2 offy2 dots2 chips2 kebab2 kebab3 barber2 pub2 pub3 tailor2 grocer3 offy3 barber3 tailor3 pound2 maureen2 fone2 books2 cabs2 cash2 saffron2 records2'.split(); WSHOPS = 'kebab4 dots4 pound4 pub4 tailor4'.split()    # modelled in shopkit.py, pictured by render_shops.py
SF = ['lit_shop_shut0', 'lit_shop_shut1'] + ['lit_shop_' + k for k in SHOPS]; GS = {}
for n in SF: sheet(n, 6.2, 3.4)
for n, g in GS.items(): sheet(n, 6.2, 3.4, gain=g)
for n, w in dict(stock=4, brick_alley=2.6, river_stone=3, pier_stone=2.6, felt=6, slates=4, road_hs=5, slabs_hs=3, flags_river=3, cobbles=2.6, grass=5, canopy_under=5, court=6, rubber=5, ballast=3, shutter_grey=3, river_bits=1, roofbits=1, paint_hs=1, wall_grey=4, canopy_edge=4).items(): sheet(n, w)
for n, g in dict(lit_props_l=.95, street_a=1, cut_tree=2.5, cut_autumn=.92, glow_globe=1, foliage=1.5, car_cab=1, car_hatch=1, car_saloon00=1, car_saloon80=1, car_saloon80b=1).items(): sheet(n, 1, gain=g)
sheet('tb_stone', 4); sheet('lit_viaduct2', 18, 10.7, 2); sheet('lit_viaduct3', 18, 10.7, 2); SH['lit_offg']['gain'] = .8
for n in ('lit_geo', 'lit_stuc', 'lit_mans', 'lit_stuc_p', 'lit_stuc_b', 'lit_stuc_y'): sheet(n, 10, 14, 2, .85)      # new sheets always go last: finished blocks remember their numbers
for n in WSHOPS: sheet('lit_shop_' + n, 6.2, 3.4)
for n, w, g in (('lit_stn_front', 12, .8), ('lit_stn_side', 12, .7), ('stn_glass', 6, .9), ('stn_floor', 4, .9), ('lit_stn_bits', 1, .9), ('lit_stn_board', 5.2, 1.), ('lit_stn_shop', 11.4, .95), ('lit_stn_names', 8, .9), ('lit_stn_train', 20, .8), ('lit_stn_nums', 1, .9)): sheet(n, w, gain=g)          # railway stations (textures_places.py)
for n, w, g in (('lit_boathouse', 4, .95), ('lit_boat_names', 8, .95), ('lit_pier_names', 8, .95), ('deck', 3, .9), ('turf', 6, .8), ('court_b', 6, .9), ('cut_mesh', 5, .9), ('lit_church', 5, .95), ('lit_stand', 16, .95), ('lit_stage', 4, .95)): sheet(n, w, gain=g)          # places by kind (textures_places2.py)
L_ = lambda n: SH[n]['i']
# river_bits is a 4 x 4 board of plain colours; this picks a square
SW = dict(white=(0, 0), char=(1, 0), redwood=(2, 0), black=(3, 0), pale=(0, 1), lilac=(1, 1), oak=(2, 1), blue=(3, 1), night=(0, 2), milk=(1, 2), straw=(2, 2), amber=(3, 2), stone=(0, 3), mud=(1, 3), red=(2, 3), dark=(3, 3))
def sw(n): a, b = SW[n]; return (a / 4 + .02, 1 - (b + 1) / 4 + .02, a / 4 + .23, 1 - b / 4 - .02)
COP, POT, LEAD = (.02, .77, .98, .98), (.02, .27, .98, .73), (.02, .14, .98, .23)      # strips on roofbits
YEL, WHI, KRB = (.0, .77, 1, .98), (.0, .52, 1, .73), (0, .27, 1, .48)                   # strips on paint_hs
# ---------------------------------------------------------------- mesh store, one bucket per map square and group
class Bucket:
    __slots__ = ('p', 'n', 'uv', 'a', 'ix', 'nv')
    def __init__(b): b.p, b.n, b.uv, b.a, b.ix, b.nv = [], [], [], [], [], 0
BK = {}
def inb(x, z, m=0.): return X0 - m <= x < X1 + m and Z0 - m <= z < Z1 + m
TRASH = Bucket()
def bucket(x, z, g):
    if not inb(x, z, 260): TRASH.__init__(); return TRASH
    k = (min(15, max(0, int((x - X0) // CH))), min(16, max(0, int((z - Z0) // CH))), g); b = BK.get(k)
    if b is None: b = BK[k] = Bucket()
    return b
def quad(layer, a, b, c, d, uv=(0, 0, 1, 1), g='s', tint=128, warm=128, flag=0):
    """a b c d anticlockwise seen from the front; uv = u0 v0 u1 v1, plus 'gable' when c and d are one point above the middle"""
    q = bucket((a[0] + c[0]) / 2, (a[2] + c[2]) / 2, g); ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; vx, vy, vz = d[0] - a[0], d[1] - a[1], d[2] - a[2]; nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx; l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1; n = (nx / l, ny / l, nz / l)
    q.p += (a, b, c, d); q.n += (n, n, n, n); u0, v0, u1, v1 = uv[:4]; um = (u0 + u1) / 2; q.uv += ((u0, v0), (u1, v0), (u1, v1), (u0, v1)) if len(uv) == 4 else ((u0, v0), (u1, v0), (um, v1), (um, v1)); t = (layer, tint, warm, flag); q.a += (t, t, t, t); i = q.nv; q.ix += (i, i + 1, i + 2, i, i + 2, i + 3); q.nv += 4
def wall(layer, a, b, y0, y1, uv, lap=True, **k):
    quad(layer, (b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), uv, **k)   # outward face of an anticlockwise ring edge a -> b
    if lap and y0 > .2:                                    # a strip behind the join with the wall below, tall enough to be there when you look steeply up: closes hairline cracks without two faces ever sharing a place
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; ix, iz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; p = q = .05; v = uv[1] + (uv[3] - uv[1]) * .01
        quad(layer, (b[0] + ix * p, y0 - .06, b[1] + iz * p), (a[0] + ix * p, y0 - .06, a[1] + iz * p), (a[0] + ix * q, y0 + .25, a[1] + iz * q), (b[0] + ix * q, y0 + .25, b[1] + iz * q), (uv[0], uv[1], uv[2], v), **k)
def tiled(layer, a, b, y0, y1, **k):
    ts = SH[ORDER[layer]]['w']
    if ORDER[layer] == 'wall_grey' and (y0 > .5 or y1 - y0 > 3.95):       # its bottom fifth is mossy: only the piece on the ground shows that
        y = y0; first = True
        while y < y1 - .001:
            low = y0 <= .5 and first; h = min(3.9 if low else 3., y1 - y); v0 = max(0, y / ts) if low else .25; L = math.dist(a, b); n = max(1, math.ceil(L / ts / 24))
            for i in range(n): p, q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (i / n, (i + 1) / n)]; wall(layer, p, q, y, y + h, (0, v0, L / n / ts, min(.995, v0 + h / ts)), **{'lap': first, **k})
            y += h; first = False
        return
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, math.ceil(L / ts / 24))
    for i in range(n): p, q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (i / n, (i + 1) / n)]; wall(layer, p, q, y0, y1, (0, y0 / ts, L / n / ts, y1 / ts), **k)
def flat(layer, tris, y, g='s', up=True, tint=128, warm=128, ts=None):
    ts = ts or SH[ORDER[layer]]['w']; e = 8 / ts; q = None
    for t in tris:
        cx, cz = t[:, 0].mean(), t[:, 1].mean(); q = bucket(cx, cz, g); ar = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1]); o = (0, 1, 2) if (ar < 0) == up else (0, 2, 1); i = q.nv
        for j in o: q.p.append((t[j, 0], y, t[j, 1])); q.n.append((0, 1 if up else -1, 0)); q.uv.append((e, 0)); q.a.append((layer, tint, warm, 1))
        q.ix += (i, i + 1, i + 2); q.nv += 3
def tri(pg):
    if pg.is_empty: return []
    k = hashlib.sha1(shapely.to_wkb(pg)).digest(); o = TRIS.get(k)              # same shape as last build: same triangles
    if o is None: r = shapely.constrained_delaunay_triangles(pg); o = np.array([np.array(t.exterior.coords)[:3, :2] for t in r.geoms if t.area > .003]).reshape(-1, 3, 2); TRIS_NEW[0] += 1
    TRIS[k] = USED[k] = o; return list(o)
import hashlib, pickle
_tc = HERE + '/cache_tri.pkl'; TRIS = pickle.load(open(_tc, 'rb')) if os.path.exists(_tc) else {}; USED = {}; TRIS_NEW = [0]
def box(layer, x, y, z, w, h, d, r=0, uv=(0, 0, 1, 1), top=None, g='d', skip='', fit=0, **k):
    """x z = centre, y = bottom, w along the direction r (radians, x towards -z)"""
    if fit: top = (0, 0, w / fit, d / fit)
    c, s_ = math.cos(r), math.sin(r); P = lambda a, b: (x + a * c + b * s_, z - a * s_ + b * c); q = [P(-w / 2, -d / 2), P(w / 2, -d / 2), P(w / 2, d / 2), P(-w / 2, d / 2)]   # anticlockwise in x/z
    for i, nm in enumerate('nesw'):
        if nm not in skip: wall(layer, q[i], q[(i + 1) % 4], y, y + h, (0, 0, (d if i % 2 else w) / fit, h / fit) if fit else uv, g=g, lap=False, **k)
    if 't' not in skip: a, b, c_, e = q; quad(layer, (*a[:1], y + h, a[1]), (e[0], y + h, e[1]), (c_[0], y + h, c_[1]), (b[0], y + h, b[1]), top or uv, g=g, **k)
    if 'b' not in skip and y > .07: a, b, c_, e = q; quad(layer, (a[0], y, a[1]), (b[0], y, b[1]), (c_[0], y, c_[1]), (e[0], y, e[1]), top or uv, g=g, **k)
# ---------------------------------------------------------------- polygons
def poly(p):
    q = Polygon(p[0], p[1:]) if len(p[0]) > 2 else Polygon(); return q if q.is_valid else q.buffer(0)
def parts_of(g): return [q for q in ([g] if g.geom_type == 'Polygon' else getattr(g, 'geoms', [])) if q.geom_type == 'Polygon' and q.area > .05]
CLIP = sbox(X0, Z0, X1, Z1); import shots_fit as F       # where the video shots stand
for r_ in D['roads']:
    r_['p'] = [F.snap(p_) for p_ in r_['p']]
    if r_['o'] == -1: r_['p'].reverse(); r_['o'] = 1        # one-way against the way it was drawn
road = shapely.union_all([poly(p) for p in D['roadPoly']]).intersection(CLIP); pave = shapely.union_all([poly(p) for p in D['pavePoly']]).intersection(CLIP); water = shapely.union_all([poly(p) for p in D['water']]).intersection(CLIP).difference(F.PIER); pond = shapely.union_all([poly(p) for p in D.get('pond', [])]).intersection(CLIP) if D.get('pond') else Polygon(); ppath = shapely.union_all([poly(p) for p in D.get('paths', [])]).intersection(CLIP) if D.get('paths') else Polygon(); bed = shapely.union_all([poly(p) for p in D.get('bed', [])]).intersection(CLIP) if D.get('bed') else Polygon(); water = shapely.union_all([water]).difference(pond); _pb = shapely.union_all([BR.strip(r['p'], r['w'] + 6.4, 5) for r in D['roads'] if r['b'] and r['w'] > 5 and len(r['p']) > 1]).intersection(pond) if not pond.is_empty else Polygon(); water, pond = shapely.union_all([water, _pb]), pond.difference(_pb); road = road.difference(pond); green = [(g['k'], poly(g['p'])) for g in D['green']]
# the two ends of the estate's street: London's road eases into the estate's own kerb lines (x -7.6 and -.15 there), so the kerbs meet
_e = lambda x, z: (433.66 + x * math.cos(2.321) + z * math.sin(2.321), 625.01 - x * math.sin(2.321) + z * math.cos(2.321))
for z0_, z1_, l_, r_ in ((44, 49.0, -7.14, -.11), (-43.6, -52, -8.26, -1.17)):
    s_ = 1 if z1_ > z0_ else -1; road = road.difference(Polygon([_e(*q) for q in ((-10.5, z0_ - s_ * 3), (2, z0_ - s_ * 3), (2, z1_), (-10.5, z1_))])).union(Polygon([_e(*q) for q in ((-7.6, z0_ - s_ * 3.02), (-.15, z0_ - s_ * 3.02), (-.15, z0_), (r_, z1_), (r_, z1_ + s_ * .05), (l_, z1_ + s_ * .05), (l_, z1_), (-7.6, z0_))]).buffer(.002)) if s_ < 0 else road.difference(Polygon([_e(*q) for q in ((-10.5, z0_ - 3), (2, z0_ - 3), (2, 48.4), (-7.4, 48.4), (-10.5, 48.6))])).union(Polygon([_e(*q) for q in ((-7.6, z0_ - 3.02), (-.15, z0_ - 3.02), (-.15, z0_), (r_, z1_), (l_, z1_), (-7.6, z0_))]).buffer(.002))
NARROW = shapely.union_all([BR.strip(r['p'], r['w'] + 9, 4) for r in D['roads'] if r['b'] and r['w'] > 5 and len(r['p']) > 1 and r['n'] != 'Tower Bridge']).difference(BR.zone(CLIP, 9)).intersection(water.buffer(3)); shapely.prepare(NARROW)
for k_ in ('busStops', 'benches', 'postBoxes', 'phones', 'bins'): D[k_] = [q for q in D.get(k_, []) if not NARROW.contains(Point(q[0], q[1]))]          # nothing to squeeze past on the narrow pavements of the small bridges
D['foot'] = BR.feet(D.get('foot', []), CLIP); road = BR.shape(road, water, D['roads'], CLIP); BRZ = BR.zone(CLIP); shapely.prepare(BRZ)          # the Thames bridges: one straight deck each (tools/osm/bridges.py)
for r_ in D['roads']:
    if r_['b'] and not r_['o']:
        for v_ in BR.near(CLIP): r_['w'] = v_['cw'] if r_['w'] > 5 and v_['l'].distance(Point(LineString(r_['p']).interpolate(.5, normalized=True))) < 3 else r_['w']
# class raster, 2 px a metre: 0 pavement, 1 road, 2 water, 3 building, 4 green
PX = 2; RW, RH = int((X1 - X0) * PX), int((Z1 - Z0) * PX); CLS = np.zeros((RH, RW), np.uint8)
def paint(g, v, im=None):
    im = CLS if im is None else im
    for q in parts_of(g): r = [np.round((np.array(c.coords) - (X0, Z0)) * PX * 16).astype(np.int32) for c in [q.exterior, *q.interiors]]; cv2.fillPoly(im, r, v, shift=4)
exec(open(HERE + '/city_places.py', encoding='utf8').read()); exec(open(HERE + '/city_places2.py', encoding='utf8').read()); green = pl_ground(green); GK = {}; [GK.setdefault(k, []).append(g) for k, g in green]; GK = {k: [shapely.union_all(v).difference(pond).difference(ppath).difference(bed)] for k, v in GK.items()}; GR = {k: shapely.union_all(v).intersection(CLIP).difference(road).difference(water) for k, v in GK.items()}
for k in GR: paint(GR[k], 4)
_isl = Polygon()
if 1:                                                      # the map draws a bridge's piers as little islands: they are not land to walk on
    _nb = shapely.union_all([LineString(r['p']).buffer(r['w'] / 2 + 12) for r in D['roads'] if r['b'] and r['w'] > 5 and r['n'] != 'Tower Bridge'] + [BR.zone(CLIP, 9)] + [poly(p).buffer(9) for p in D['viaDeck']] + [LineString(q['p']).buffer(q['w'] / 2 + 6) for q in D['foot'] if q.get('own')]); _is = [g for g in getattr(CLIP.difference(water), 'geoms', []) if g.geom_type == 'Polygon' and g.area < 1500 and g.intersects(_nb) and g.intersection(_nb).area > .3 * g.area and g.intersection(water.buffer(.5)).area > 0 and g.boundary.intersection(water.buffer(.3)).length > .55 * g.length]
    if _is: _isl = shapely.union_all(_is).buffer(1.5); water = shapely.union_all([water, *[g.buffer(.05) for g in _is]]).intersection(CLIP); print('bridge piers taken off the land', len(_is), [[round(g.centroid.x), round(g.centroid.y), round(g.area)] for g in _is][:12])
bridge = BR.decks(D['roads'], CLIP).intersection(CLIP).buffer(1).buffer(-1); BRWAY = shapely.union_all([BR.strip(r['p'], r['w'] - 1.2, 8) for r in D['roads'] if r['b'] and r['w'] > 5 and r['n'] not in ('Tower Bridge', 'Westminster Bridge')]); shapely.prepare(BRWAY); bpave = bridge.difference(road).intersection(water.buffer(3)); deck = shapely.union_all([road, bpave])
paint(water, 2); paint(pond, 2); paint(bpave, 0); paint(road, 1)
FOOTD = shapely.union_all([LineString(q['p']).buffer(q['w'] / 2, cap_style='flat') for q in D.get('foot', [])]) if D.get('foot') else Polygon()          # footbridges
EXTRA = json.load(open(HERE + '/city_edits.json')) if os.path.exists(HERE + '/city_edits.json') else {}
EP, ER = (433.66, 625.01), 2.321; EW = lambda x, z: (EP[0] + x * math.cos(ER) + z * math.sin(ER), EP[1] - x * math.sin(ER) + z * math.cos(ER)); EREG = shapely.union_all([Polygon([EW(*p) for p in q]) for q in (((-13, -43.6), (3.4, -43.6), (3.4, 44), (-13, 44)), ((3.3, -34), (53, -34), (53, 52), (3.3, 52)), ((3.3, -43.6), (10.6, -43.6), (10.6, -33), (3.3, -33)))])
ESTR = EREG; EREG = shapely.union_all([ESTR, F.SREG]); MREG = shapely.union_all([EREG, F.ROADKM]); shapely.prepare(MREG)       # ESTR the estate's plot, EREG every plot, MREG also the high street, which brings its own paint
REMOVE = [ESTR.buffer(-.3), F.OPEN] + [Polygon([(217.2 + k * x * .3938 - y * .9192, 81.1 - k * x * .9192 - y * .3938) for x, y in ((127, -15), (146, -15), (146, 15), (127, 15))]) for k in (-1, 1)] + [Polygon(p) for p in EXTRA.get('remove', [])]
def gone(q): return any(z.intersects(q) and z.intersection(q).area > .12 * q.area or z.contains(q.centroid) for z in REMOVE)
# buildings that render: whole outlines, or their parts. What a shot's plot cuts off is walled up and kept, if enough is left
def left(q):
    if not q.intersects(F.SREG): return [(q, False)]
    r = q.difference(F.SREG.buffer(.12, join_style='mitre'))
    if r.area > .985 * q.area: return [(q, False)]
    return [(orient(g.simplify(.05), 1.), True) for g in parts_of(r.buffer(-1.6, join_style='mitre').buffer(1.6, join_style='mitre').intersection(r)) if g.geom_type == 'Polygon' and not g.interiors and g.area > 45]
FOREIGN = [q_ for b in D.get('foreign', []) for q_ in parts_of(poly(b['p']))]
SOL = []
for b in D['buildings']:
    q = orient(poly(b['p']), 1.) if poly(b['p']).geom_type == 'Polygon' else None
    if q is None or q.area < 4 or gone(q): continue
    for g_, cut in left(q): SOL.append(dict(q=g_, h=b['h'], mh=0., c=b['c'], s=b['s'], roof=None if cut else b.get('roof'), x=None if cut else b.get('x'), part=False, **{k_: tuple(b[k_]) if k_ == 'sty' else b[k_] for k_ in ('sty', 'up') if k_ in b}))
for b in D['parts']:
    g = poly(b['p'])
    for q in parts_of(g):
        for g_, cut in left(q) if q.area > 3 and not gone(q) else (): SOL.append(dict(q=orient(g_, 1.), h=b['h'], mh=b.get('mh', 0) or 0., c='office' if b['c'] == 'roof' and b['h'] > 14 else b['c'], s=b['s'], roof=None, x=None, part=True, **({'sty': tuple(b['sty'])} if 'sty' in b else {})))
WEST_P = json.load(open(HERE + '/west_plan.json')) if BLOCK == (-2, 0) else None
MKT = lambda x, z: False
if WEST_P:                                                 # Covent Garden's market: the map has its halls, glazed roofs and colonnade as separate parts. Halls get shops, the rest is roof (shot_w.py adds the glass and the columns)
    _mk = Polygon(WEST_P['market']).buffer(.6); _k = []; _mkp = shapely.prepared.prep(_mk); MKT = lambda x, z: _mkp.contains(Point(x, z))
    for b in SOL:
        if _mk.contains(b['q'].centroid):
            if not b['part'] or b['mh'] >= 8 or b['mh'] > 4 and (b['h'] > 8.2 or b['h'] < 5.6): continue
            b.update(c='roof', mh=2.4) if b['mh'] > 4 else b.update(sty=('parade', 'b'), up='lit_stuc', h=min(b['h'], 9.), mkt=True)
        _k.append(b)
    SOL = _k
_gr = shapely.union_all([poly(g['p']) for g in D['green']]); shapely.prepare(_gr); _n = 0
for b in SOL:                                              # little buildings in parks and squares are huts and shelters, not fifteen-metre towers
    if not b['part'] and not b['x'] and b['h'] > 6 and b['q'].area < 260 and _gr.contains(b['q'].centroid): b.update(h=3.7, roof=None); _n += 1
log('park huts brought down to size', _n)
# the Tower of London's two real gateways, under the Byward Tower and under the Bloody Tower: the building carries on overhead
GATES = [((28, -177.6), (37.6, -173.6), (52.5, -168.4)), ((111.2, -144.2), (119.8, -165.8))]; GATEH = 4.2; _gt = shapely.union_all([LineString(p_).buffer(1.9, cap_style='flat', join_style='mitre') for p_ in GATES]); _sol = []
for b in SOL:
    if not b['q'].intersects(_gt) or b['mh'] >= GATEH: _sol.append(b); continue
    for g_ in parts_of(b['q'].difference(_gt)):
        if g_.area > 3: _sol.append({**b, 'q': orient(g_, 1.), 'roof': None})
    for g_ in parts_of(b['q'].intersection(_gt)):
        if b['h'] > GATEH + 1.2 and g_.area > 1: _sol.append({**b, 'q': orient(g_, 1.), 'mh': GATEH, 'roof': None})
SOL = _sol
# low neighbours, so the two rooftop views keep their terraces, arches and skyline
for b in SOL:
    c_ = b['q'].representative_point()
    for g_, h_, k_ in F.CAPS:
        if g_.contains(c_) and b['h'] > h_ and not b['x']: b.update(h=h_, roof=None); b['c'] = k_ or b['c']; b['mh'] = 0. if b['mh'] >= h_ - 2.4 else b['mh']; break
for b in SOL:                                              # the roof the water tank stands on
    if b['q'].contains(Point(F.TANK)) and not b['x']: b.update(h=10.4, roof=None, c='warehouse', mh=0.); log('tank stands on', [round(v) for v in b['q'].bounds], 'edge', round(b['q'].exterior.distance(Point(F.TANK)), 1))
for i_, (g_, h_, k_, sh_, to_) in enumerate(F.ADD): SOL.append(dict(q=orient(g_, 1.), h=h_, mh=0., c=k_, s=9100 + i_, roof=None, x=None, part=False, sty=('flats', sh_), tone=to_))
# upper parts whose supports are missing from the map data come down onto whatever is really beneath them
_T = STRtree([b['q'] for b in SOL]); _n = 0; _drop = []
for b in sorted((b for b in SOL if b['mh'] > 2.5), key=lambda b: b['mh']):
    top = [SOL[i]['h'] for i in _T.query(b['q']) if SOL[i] is not b and not SOL[i]['x'] and SOL[i]['h'] <= b['mh'] + .6 and SOL[i]['q'].intersection(b['q']).area > .2 * b['q'].area]
    if top and max(top) < b['mh'] - .3: b['mh'] = max(top); _n += 1
    elif not top and b['mh'] > 9: _n += 1; (_drop.append(id(b)) if b['c'] == 'roof' or b['h'] - b['mh'] < 1.5 else b.update(mh=0.))
SOL = [b for b in SOL if id(b) not in _drop]; log('floating parts settled:', _n, 'dropped', len(_drop))
def at(x, z): i, j = int((z - Z0) * PX), int((x - X0) * PX); return CLS[i, j] if 0 <= i < RH and 0 <= j < RW else 0
HV = 7.4; CAN = 5.0                                       # viaduct deck height; how far station canopies stand above it
def straight(q, tol=.16):
    """join near-straight edges so bays fit whole walls"""
    out = []
    for r in [q.exterior, *q.interiors]:
        p = [c for c in np.array(r.coords)[:-1]]; ch = True
        while ch and len(p) > 4:
            ch = False
            for i in range(len(p)):
                a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; l = math.hypot(*(c - a))
                if l < .01 or abs((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / l < (tol if min(math.hypot(*(b - a)), math.hypot(*(c - b))) > 1.2 else tol * 1.9): p.pop(i); ch = True; break
        out.append([tuple(c) for c in p])
    return out
def tidy(g, m=3., tol=.16):                                         # polygons worth keeping, slivers gone
    g = snapped(g); g = g.buffer(-.12, join_style='mitre').buffer(.12, join_style='mitre', mitre_limit=2.5); out = []
    for q in parts_of(g):
        if q.area < m: continue
        r = straight(orient(q, 1.), tol); w = Polygon(r[0], r[1:]); w = w if w.is_valid else q
        if w.geom_type == 'Polygon' and w.area > m: out.append(orient(w, 1.))
    return out
HALL_ = (-424., 119.), (-505., 281.); STHALL = LineString(HALL_).buffer(15, cap_style='flat'); _ps = lambda g: [[[list(c) for c in q.exterior.coords[:-1]], *[[list(c) for c in h.coords[:-1]] for h in q.interiors]] for q in parts_of(g)]
STOUT = max((poly(b['p']) for b in D0['buildings'] if b['c'] == 'roof' and b['p'][0] and poly(b['p']).area > 40000), key=lambda q: q.area)          # the station's own outline on the map
D['viaDeck'] = D['viaDeck'] + _ps(shapely.union_all([poly(p) for p in D['viaMass']]).intersection(STHALL)); D['viaMass'] = _ps(shapely.union_all([poly(p) for p in D['viaMass']]).difference(STHALL)); STEDGE = []
exec(open(HERE + '/city_station.py', encoding='utf8').read()); stn_plan(); pl_tag(); SBODY = shapely.union_all([s_['S'] for s_ in STN]) if STN else Polygon(); shapely.prepare(SBODY)          # the big stations: their ground is taken out of the plain viaducts
for s_ in STN:
    if s_['up']: D['viaDeck'] = _ps(shapely.union_all([poly(p) for p in D['viaDeck']]).difference(s_['S'])); D['viaMass'] = _ps(shapely.union_all([poly(p) for p in D['viaMass']]).difference(s_['S']))
viaM = shapely.union_all([poly(p) for p in D['viaMass']]); viaD = shapely.union_all([poly(p) for p in D['viaDeck']]).difference(viaM); viaA = shapely.union_all([viaM, viaD, *[s_['S'] for s_ in STN if s_['up']]]); shapely.prepare(viaA)
SOL = [b for b in SOL if not (b['c'] == 'roof' and b['q'].intersects(SBODY) and b['q'].intersection(SBODY).area > .4 * b['q'].area)]
IN = [b for b in SOL if b['c'] != 'roof']; CANS = [b for b in SOL if b['c'] == 'roof']; SOL = []; _c = dict(viaduct=0, inside=0, cut=0, stacked=0, gone=0)
for b in IN:
    q = b['q']
    if not b['x'] and q.intersects(viaA) and b['mh'] < HV + 1.5:
        a = q.intersection(viaA).area
        if a > .5:
            _c['viaduct'] += 1; q = q.difference(viaA.buffer(.1, join_style='mitre'))
            if q.area < .35 * b['q'].area and b['h'] < HV + 2.5 or q.area < 6: _c['inside'] += 1; continue
    for w in tidy(q): SOL.append({**b, 'q': snapped(w.buffer(.09, join_style='mitre', mitre_limit=2))})      # a touch bigger, so neighbours meet instead of leaving a crack
SOL = [b for b in SOL if b['q'].geom_type == 'Polygon' and not b['q'].is_empty]
SOL.sort(key=lambda b: (bool(b['x']), -b['h'], -b['q'].area)); done_ = []; TT = STRtree([b['q'] for b in SOL]); LIVE = {}                 # tallest first: lower ones give way, raised ones sit on what is beneath
for i, b in enumerate(SOL):
    todo = [dict(b)]
    if not b['x']:
        for j in sorted(TT.query(b['q'], predicate='intersects')):
            if j >= i: continue
            for a in LIVE.get(j, ()):
                if a['x']: continue
                nx_ = []
                for t in todo:
                    if min(a['h'], t['h']) - max(a['mh'], t['mh']) < .05 or t['q'].intersection(a['q']).area < .05: nx_.append(t); continue
                    if a['mh'] > t['mh'] + .4 and a['mh'] < t['h'] - .05:                    # the taller one is raised: it rests on this one where they meet
                        k_ = a['q'].intersection(t['q']); _c['stacked'] += 1
                        if k_.area > .8 * a['q'].area: a['mh'] = t['h']; nx_.append(t); continue
                    _c['cut'] += 1; r_ = tidy(t['q'].difference(a['q']), 3., .012); nx_ += [{**t, 'q': w} for w in r_]
                todo = nx_
    if not todo: _c['gone'] += 1
    LIVE[i] = todo
SOL = [b for v in LIVE.values() for b in v]
for b in SOL: b['q'] = orient(b['q'], 1.)              # walls face outwards only if every outline runs the same way
def wall_height(b): return b['h'] - b['mh']
SOL = [b for b in SOL if b['x'] or wall_height(b) > .4]
# canopies: merge the ones that touch, and lift the station's above the tracks
_g = {}
for b in CANS: over_ = b['q'].intersection(viaA).area > .3 * b['q'].area; _g.setdefault(round(max(b['h'], HV + CAN) if over_ else b['h'], 0), []).append(b)
_done = shapely.union_all([b['q'] for b in SOL if b['h'] > 14 and b['mh'] < 14])
for h_, v in sorted(_g.items(), reverse=True):
    m_ = shapely.union_all([b['q'].buffer(.05) for b in v]).difference(_done)
    for w in tidy(m_, 6.): SOL.append({**v[0], 'q': w, 'h': float(h_), 'mh': 0., 'c': 'roof', 'roof': None, 'x': None})
    _done = _done.union(m_)
if WEST_P:                                                 # the market's colonnade: a low roof all the way round, on the columns of shot_w.py
    _lo = shapely.union_all([b['q'] for b in SOL if b['c'] != 'roof' and not b['x'] and b['q'].intersects(_mk)])
    for w in tidy(_mk.buffer(-.75, join_style='mitre').difference(_mk.buffer(-4.2, join_style='mitre')).difference(_lo), 4.): SOL.append(dict(q=orient(w, 1.), h=4.95, mh=0., c='roof', s=171, roof=None, x=None, part=False))
for b in SOL:                                              # pitched roofs only where the roof fits the walls
    if b['roof']:
        cx, cz, w, d, r = b['roof']; c, s_ = math.cos(r), math.sin(r); rq = Polygon([(cx + a * c + e * s_, cz - a * s_ + e * c) for a, e in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])
        if rq.intersection(b['q']).area / rq.union(b['q']).area < .93: b['roof'] = None; _c['roofs'] = _c.get('roofs', 0) + 1
_kt = STRtree([b['q'] for b in SOL]); _nk = [0, 0]
for i, b in enumerate(SOL):
    if b['c'] == 'roof' or b['x'] or b['q'].intersects(_gt): continue
    e_ = list(b['q'].minimum_rotated_rectangle.exterior.coords); thin = b['q'].area / max(math.dist(e_[0], e_[1]), math.dist(e_[1], e_[2])); edge = min(b['q'].bounds[0] - X0, X1 - b['q'].bounds[2], b['q'].bounds[1] - Z0, Z1 - b['q'].bounds[3]) < 4; near_ = [SOL[j] for j in _kt.query(b['q'].buffer(.3)) if j != i and SOL[j]['c'] != 'roof' and SOL[j]['q'].distance(b['q']) < .25]
    if b['mh'] < 1 and not edge and b['h'] > 4 and not near_ and (b['q'].area < 20 or thin < 2.6): b.update(h=2.9, roof=None, c='warehouse', sty=('ware', 'lit_ware')); _nk[0] += 1
    if 1 <= b['mh'] < 6 and b['q'].area < 60 and b['q'].intersection(road).area < .1 * b['q'].area and not b['q'].intersects(viaA) and sum(a['q'].intersection(b['q']).area for a in near_ if a['h'] >= b['mh'] - .7 and a['mh'] < b['mh']) < .12 * b['q'].area: b['mh'] = 0.; _nk[1] += 1
    elif 1 <= b['mh'] < 2.9 and b['h'] > 6 and b['q'].intersection(road).area > .1 * b['q'].area: b['mh'] = 2.9      # a building across an alley: room to walk under it
log('buildings cleaned', _c, len(SOL), '| small ones made kiosks, floating scraps set down', _nk)
for b in SOL:
    if b['mh'] < 2.3 and b['c'] != 'roof': paint(b['q'], 3)
[paint(q_, 3) for q_ in FOREIGN]
stn_paint()
LM = {l['id']: l for l in D['landmarks']}; exec(open(HERE + '/city_roads.py', encoding='utf8').read()); pl_shore(); LBASE = dict(shard=(54, 46), gherkin=(48, 48), cheesegrater=(46, 56))
for k, (w, d) in LBASE.items():
    l = LM[k]; c, s_ = math.cos(l['r']), math.sin(l['r']); paint(Polygon([(l['x'] + a * w / 2 * c + b * d / 2 * s_, l['z'] - a * w / 2 * s_ + b * d / 2 * c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) if k != 'gherkin' else Point(l['x'], l['z']).buffer(25.5), 3)
SIGHTQ = [(Polygon(r_[0], r_[1:]).buffer(0), h_) for r_, h_ in D.get('sights', [])]; [paint(q_, 3) for q, _ in SIGHTQ for q_ in parts_of(q)]          # the big sights have models of their own: here they are only solid
log('polygons', len(SOL), 'buildings and parts')
free = lambda x, z: at(x, z) in (0, 4)
# majors for shopfronts
MAJ = {'trunk', 'primary', 'secondary', 'tertiary'}; major = shapely.union_all([LineString(r['p']).buffer(r['w'] / 2 + 5) for r in D['roads'] if r['k'] in MAJ]); shapely.prepare(major)
MJ = np.zeros((RH, RW), np.uint8); paint(major, 1, MJ)
# ---------------------------------------------------------------- lights gathered as buildings and roads are made: x, z, height, watts, r g b, range
LIGHTS = []; LAMPS = []; PROPS = {}; COL = []
def prop(n, x, y, z, yaw=0, sc=1.): PROPS.setdefault(n, []).append((x, y, z, yaw, sc))
def solid(x, z, w, d, r, y0, y1): COL.append((x, z, w, d, r, y0, y1))
solid(LM['shard']['x'], LM['shard']['z'], 52, 40, LM['shard']['r'], 0, 300); solid(LM['cheesegrater']['x'], LM['cheesegrater']['z'], 46, 56, LM['cheesegrater']['r'], 0, 220)
for i in range(6): solid(LM['gherkin']['x'], LM['gherkin']['z'], 49, 13, i * math.pi / 6, 0, 170)
for r_, h_ in D.get('sights', []):
    for c_ in r_:
        for a, b in zip(c_, c_[1:]):
            L = math.dist(a, b)
            if L > .1: k_ = round(max(1, L / 30)); [solid(a[0] + (b[0] - a[0]) * (i + .5) / k_, a[1] + (b[1] - a[1]) * (i + .5) / k_, L / k_ + .3, .7, math.atan2(-(b[1] - a[1]), b[0] - a[0]), -1, h_) for i in range(k_)]
for x_, z_, r_, S_, d_ in D.get('piers', []): [(solid(x_ + u * math.cos(r_), z_ - u * math.sin(r_), w_, d_, r_, -1, 20), paint(Polygon([(x_ + (u + i * w_ / 2) * math.cos(r_) + j * d_ / 2 * math.sin(r_), z_ - (u + i * w_ / 2) * math.sin(r_) + j * d_ / 2 * math.cos(r_)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), 3)) for u, w_ in S_]
for x_, z_, w_, d_, r_, y0_, y1_ in OWNL.boxes(*BLOCK): solid(x_, z_, w_, d_, r_, y0_, y1_); paint(Polygon([(x_ + i * w_ / 2 * math.cos(r_) + j * d_ / 2 * math.sin(r_), z_ - i * w_ / 2 * math.sin(r_) + j * d_ / 2 * math.cos(r_)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), 3)          # monuments, their steps and plinths
TBC = (217.2, 81.1); TBR = math.atan2(75.4, 32.3); TBP = lambda x, y: (TBC[0] + x * math.cos(TBR) - y * math.sin(TBR), TBC[1] - x * math.sin(TBR) - y * math.cos(TBR))
for sx in (-1, 1):
    for sy in (-1, 1): solid(*TBP(sx * 41, sy * 9.6), 17, 4.6, TBR, -1, 9); solid(*TBP(sx * 128, sy * 9), 6.4, 3.4, TBR, -1, 9); [solid(*TBP(sx * 41 + a * 8, sy * 11), 3.6, 3.6, TBR, -1, 40) for a in (-1, 1)]
DOORS = []; ROOMS = []
SPB = dict(grocer=(1, .97, .88, 80), offy=(1, .84, .62, 65), pound=(.95, .97, 1, 80), dots=(1, .84, .56, 62), maureen=(1, .84, .56, 62), chips=(.92, .97, 1, 80), kebab=(1, .86, .62, 85), barber=(1, .93, .82, 65), fone=(.86, .94, 1, 70), pub=(1, .68, .3, 75), books=(1, .8, .5, 45), cabs=(1, .84, .56, 55), cash=(.95, .96, 1, 75), saffron=(1, .84, .56, 65), tailor=(1, .84, .60, 50), records=(1, .78, .48, 50))
SPILL = {'lit_shop_' + k: SPB[k.rstrip('234')] for k in SHOPS + WSHOPS}
BAR = []
if WEST_P:                                                 # theatre doors, lanterns and gates come from shot_w.py; here they are solid, light the street, and keep shops off their steps
    for q_ in json.load(open(HERE + '/west_solid.json')): solid(*q_)
    for x_, z_, a_, L_f, h_, pv_, k_, n_ in WEST_P['fronts']: BAR.append((x_, z_, min(L_f - .8, 14.) / 2 + 3.3)); LIGHTS.append((x_ + math.sin(a_) * 2., z_ + math.cos(a_) * 2., 3.0, 110, 1, .78, .46, 14))
    for k_, ax_, az_, bx_, bz_ in WEST_P['strings']: LIGHTS.append(((ax_ + bx_) / 2, (az_ + bz_) / 2, 4.3, 60, 1, .34, .14, 11) if k_ == 'lantern' else ((ax_ + bx_) / 2, (az_ + bz_) / 2, 4.8, 46, 1, .82, .52, 11))
    gx_, gz_ = WEST_P['gate'][:2]; LIGHTS.append((gx_, gz_, 4.2, 120, 1, .5, .22, 13))
if WEST_P: BAR += [(-3842.8, -688.5, 1.6), (-3687.0, -525.7, 1.6), (-4739.9, -44.4, 1.6), (-4770.2, -828.0, 1.6)]          # doors that a gate post or the wall next door stands in front of (blockdoors.js)
barred = lambda m: any(math.hypot(m[0] - x_, m[1] - z_) < r_ for x_, z_, r_ in BAR)
# what each real trade on the map becomes; unknown shops take any retail trade
WANT = dict(food='chips chips2 kebab kebab2 kebab3 dots2', cafe='dots maureen dots2 maureen2', pharmacy='grocer grocer2 grocer3', offlicence='offy offy2 offy3 grocer grocer2 grocer3 cash cash2', barber='barber barber2 barber3', phone='fone fone2', laundry='tailor2', bookie='shut0 shut1', shut='shut0 shut1', pub='pub pub2 pub3')
RETAIL = 'grocer grocer2 grocer3 offy offy2 offy3 pound pound2 fone fone2 books books2 cash cash2 saffron saffron2 tailor tailor2 tailor3 records records2 cabs cabs2 barber barber2 barber3 dots maureen maureen2 shut0 shut1'.split()
WEST_W = dict(food='kebab4 dots4 dots2 kebab2 chips2 saffron', cafe='dots4 dots dots2 maureen2', pub='pub pub2 pub3 pub4', offlicence='offy2 offy3 grocer2 cash', phone='fone fone2', laundry='tailor2', pharmacy='grocer2 grocer3')      # the West End: hardly a minicab office or a cash and carry in it
WEST_R = 'tailor4 tailor tailor4 tailor3 tailor2 books books2 records records2 pound4 pound4 dots4 grocer2 saffron2 barber3 offy2 fone2 pub4'.split(); WEST = lambda x, z: -4850 < x < -2950 and -1150 < z < 420; CHINA = lambda x, z: -3730 < x < -3520 and -700 < z < -520
SHX = np.array([(a[0], a[1]) for a in D['shops']]); SHK = [a[2] for a in D['shops']]; SEEN = {}; TRADE = {}
def shop(x, z, rnd):
    """matches the real trade within 16 m, and never puts the same name twice within 110 m if anything else fits"""
    d = np.abs(SHX - (x, z)).sum(1); i = int(d.argmin()); w_ = WEST(x, z); RT = WEST_R if w_ else RETAIL; o = (WEST_W.get(SHK[i], WANT.get(SHK[i], '')) if w_ else WANT.get(SHK[i], '')).split() if d[i] < 16 else []; o = ['kebab4'] if CHINA(x, z) and o and SHK[i] == 'food' and rnd.random() < .5 else o; near = lambda k: min((math.hypot(x - a, z - b) for a, b in SEEN.get(k, [])), default=1e9)
    for C, lim in ((o, 28 if o == ['kebab4'] else 60 if w_ else 110), (RT, 60 if w_ else 110), (o + RT, 0)):
        c = [k for k in C if near(k) > (45 if k.startswith('shut') else lim)]
        if c: k = rnd.choice(c) if lim else max(c, key=near); break
    SEEN.setdefault(k, []).append((x, z)); t = SHK[i] if d[i] < 16 else '-'; q = TRADE.setdefault(t, [0, 0]); q[0] += 1; q[1] += k in o; return 'lit_shop_' + k
# ---------------------------------------------------------------- one stretch of wall
E = .5 / 512
_c = [(5.2, 0, .985), (3.3, .03, .55), (2.4, .60, .925)]; CROP = dict(lit_council_a=_c, lit_council_b=_c, lit_council_w=_c, lit_rear=[(2.4, .02, .25)], lit_ware=[(6., 0, .985), (3.9, .03, .66), (2.4, .03, .355)], lit_upper=[(3.4, .03, .67), (2.4, .34, .67)], lit_modern=[(5., 0, 1), (2.4, .45, .9)])
ARCHES = {}; AR = random.Random(77); ARCHSHOP = []
def arches(a, b, ox, oz):
    """a run of viaduct arches: most are plain doors, some are let. The same business never turns up twice within 260 m"""
    for p, q in bays(a, b, ROAD, HV, 'lit_viaduct', 0, 1, 9, plain='brick_alley', tint=112, only=1):
        x, z = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; far = lambda k: min((math.hypot(x - u, z - v) for u, v in ARCHES.get(k, [])), default=1e9); ok = [k for k, lim in (('motors', 105), ('brewery', 125)) if far(k) > lim]; k = AR.choice(ok) if ok and AR.random() < .5 else max(('shut', 'brick', 'skeg', 'ruble'), key=lambda k: min(far(k), 60) * AR.uniform(.5, 1)); ARCHES.setdefault(k, []).append((x, z))
        if k in ('motors', 'brewery'):                      # let arches: a real shop front set in the brick, with its room behind
            L = math.dist(p, q); P = lambda t: (p[0] + (q[0] - p[0]) * t / L, p[1] + (q[1] - p[1]) * t / L); m = P(L / 2); e = (L - 6.2) / 2; u, v = P(e), P(L - e)
            if e > .3 and not viaM.intersects(Polygon([(u[0] + ox * .15, u[1] + oz * .15), (v[0] + ox * .15, v[1] + oz * .15), (v[0] + ox * 3.2, v[1] + oz * 3.2), (u[0] + ox * 3.2, u[1] + oz * 3.2)])) and all(at(m[0] + ox * d_, m[1] + oz * d_) in ((0, 4) if d_ < 1 else (0, 1, 4)) for d_ in (.6, .9, 1.6, 2.6)) and X0 + 14 < m[0] < X1 - 14 and Z0 + 14 < m[1] < Z1 - 14 and viaM.contains(Polygon([(u[0] - ox * .3, u[1] - oz * .3), (v[0] - ox * .3, v[1] - oz * .3), (v[0] - ox * 4.6, v[1] - oz * 4.6), (u[0] - ox * 4.6, u[1] - oz * 4.6)])):
                s_ = shop(*m, AR)
                while s_ not in SPILL: s_ = 'lit_shop_' + AR.choice([w_ for w_ in RETAIL if 'shut' not in w_])
                tiled(L_('brick_alley'), p, u, ROAD, 3.4, tint=112); tiled(L_('brick_alley'), v, q, ROAD, 3.4, tint=112); wall(L_(s_), u, v, ROAD, 3.4, (0, 0, 1, 1), warm=128); wall(L_('lit_viaduct3'), p, q, 3.4, HV, (E, .47, .5 - E, 1), tint=112)
                ROOMS.append((round(v[0], 3), round(v[1], 3), round(math.atan2(v[1] - u[1], u[0] - v[0]), 4), round(math.dist(u, v), 3), 4.25, s_[9:], 3.4)); cr, cg, cb, wt = SPILL[s_]; LIGHTS.append((m[0] + ox * 1.1, m[1] + oz * 1.1, 2.3, wt, cr, cg, cb, 9)); ARCHSHOP.append(m); continue
            k = 'brick'
        sh, h = dict(motors=('lit_viaduct2', 0), shut=('lit_viaduct2', 1), brick=('lit_viaduct3', 0), brewery=('lit_viaduct3', 1), skeg=('lit_viaduct', 0), ruble=('lit_viaduct', 1))[k]
        wall(L_(sh), p, q, ROAD, HV, (h / 2 + E, 0, h / 2 + .5 - E, 1), tint=122 if k in ('motors', 'brewery') else 112)
        if k in ('motors', 'brewery'): LIGHTS.append((x + ox * 1.6, z + oz * 1.6, 2.6, 95, 1, .84 if k == 'brewery' else .96, .58 if k == 'brewery' else .9, 11))
def round_face(b, a, c, y0, y1, s0, s1, Lc, front):
    """one short piece of a rounded wall: the windows run on round the bend. s0..s1 = where this piece lies along the bend, Lc = its whole length"""
    st, sh = b['style']; k = dict(tint=b['tint'], warm=b['warm'])
    def band(sheet, y0, y1, v0, v1, per, hh, W, f=None):
        f = f or SH[sheet]['u']; m = max(1, round(Lc / W)); u0, u1 = s0 / Lc * m / f, s1 / Lc * m / f; n = max(1, round((y1 - y0) / hh)); h = (y1 - y0) / n; i = 0
        while i < n: q = min(per, n - i); wall(L_(sheet), a, c, y0 + i * h, y0 + (i + q) * h, (u0 + (SHIFT(sheet, i, b['s']) if sheet in OFFICE else 0), v0, u1 + (SHIFT(sheet, i, b['s']) if sheet in OFFICE else 0), v0 + (v1 - v0) * q / per - (E if q < per else 0)), **k); i += q
    if sh in OFFICE:
        v0, v1, per, hh, W = OFFICE[sh]
        if y0 < 1 and y1 - y0 > 9 and sh != 'lit_wharf': band('lit_offg' if b['s'] % 2 else 'lit_offg2', y0, y0 + 4.4, 0, 1, 1, 4.4, 2); y0 += 4.4
        W = W / 2 if W > 8 and SH[sh]['u'] >= 4 else W; band(sh, y0, y1, v0 + E, v1 - E, per, hh, W, SH[sh]['w'] / W); return
    if st == 'stone':
        if y0 < 1 and y1 - y0 > 7: band('lit_stone_g', y0, y0 + 4.6, 0, 1, 1, 4.6, 4); y0 += 4.6
        band('lit_stone', y0, y1, 0, 1, 2, 3.6, 2); return
    band(*{'flats': (sh, y0, y1, 0, 1, 2, 3. if sh == 'lit_modern' else 2.7, 8 if sh == 'lit_modern' else 2.5 if sh == 'lit_panel' else 7.5), 'estate': (sh, y0, y1, 0, 1, 2, 2.7, 7.5), 'ware': ('lit_ware', y0, y1, 0, 1, 2, 3.5, 9)}.get(st, ('lit_rear', y0, y1, 0, 1, 2, 3.1, 4.4)))
def bays(a, b, y0, y1, sh, v0, v1, W, off=0, plain='stock', tint=128, warm=128, g='s', only=None, flag=0):
    """whole bays of width W (78 to 115 %) between a and b, plain brick at the ends if they can't fill it. Returns the bay ends."""
    S_ = SH[sh]; L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / W)); n -= L / n < .78 * W; w = min(1.15 * W, L / n) if n else 0
    P = lambda t: (a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L); k = dict(tint=tint, warm=warm, g=g, flag=flag)
    if n == 0:                                             # too narrow for a whole bay: the part of one that holds whole windows
        c_ = next((c for c in CROP.get(sh, CROP.get(sh[:9], ())) if L >= c[0]), None)
        if c_ and only is None:
            e = max(0, L - 1.15 * (c_[2] - c_[1]) * S_['w']) / 2; e = e if e > .12 else 0
            if e: tiled(L_(plain), a, P(e), y0, y1, **k); tiled(L_(plain), P(L - e), b, y0, y1, **k)
            wall(S_['i'], P(e), P(L - e), y0, y1, (c_[1], v0, c_[2], v1), **k)
        else: tiled(L_(plain), a, b, y0, y1, **k)
        return []
    e = (L - n * w) / 2
    if e > .02: tiled(L_(plain), a, P(e), y0, y1, **k); tiled(L_(plain), P(L - e), b, y0, y1, **k)
    if only is None: u = S_['u']; wall(S_['i'], P(e), P(L - e), y0, y1, (off / u, v0, (off + n) / u, v1), **k)
    return [(P(e + i * w), P(e + (i + 1) * w)) for i in range(n)]
def storeys(a, b, y0, y1, sh, v0, v1, per, H, W, **k):
    """repeat a band of `per` storeys (v0..v1, H metres each) from y0 to y1, stretched to fit"""
    n = max(1, round((y1 - y0) / H)); h = (y1 - y0) / n; i = 0
    if v0 <= .001 and v1 >= .999: bays(a, b, y0, y1, sh, 0, n / per, W, **k); return
    while i < n: c = min(per, n - i); bays(a, b, y0 + i * h, y0 + (i + c) * h, sh, v0 + E, v0 + (v1 - v0) * c / per - E, W, **k); i += c
OFFICE = dict(lit_oconc=(0, 1, 4, 3.1, 3.8), lit_opod=(0, 1, 4, 3.1, 4), lit_opale=(0, 1, 4, 3.1, 3), lit_onear=(0, 1, 4, 3.45, 4), lit_wharf=(4.8 / 22, 1, 5, 3.4, 8.5), lit_t0=(2 / 122, 119 / 122, 44, 3, 19), lit_ot1=(0, 1, 4, 3, 3), lit_ot2=(0, 1, 4, 3, 3))
SHIFT = lambda sh, i, s_: ((i // 4 * 3 + s_) % 4) / 4 if SH[sh]['u'] == 4 and SH[sh]['w'] < 17 else 0        # each four floors start on another bay, so the same lit rooms don't stack up
PAINTED = [(Polygon([districts.P(*c) for c in q]), n) for q, n in (([(51.5205, -.2130), (51.5205, -.1960), (51.5095, -.1920), (51.5075, -.2060)], .62), ([(51.5440, -.1610), (51.5440, -.1380), (51.5370, -.1380), (51.5370, -.1610)], .45))]      # Notting Hill; Primrose Hill and Camden Town
def painted(sh, s_, x, z):
    """the coloured houses of Notting Hill and Primrose Hill"""
    if sh != 'lit_stuc': return sh
    n = next((n for q, n in PAINTED if q.contains(Point(x, z))), 0); r = random.Random(s_ * 4409 + int(x * 3)); return 'lit_stuc_' + r.choice('pby') if r.random() < n else sh
def style(b):
    """which sheets a building wears"""
    c_ = b['q'].centroid
    if b.get('up'): b['up'] = painted(b['up'], b['s'], c_.x, c_.y)
    if b.get('sty'): return (b['sty'][0], painted(b['sty'][1], b['s'], c_.x, c_.y))
    c, h, s_ = b['c'], b['h'] - b['mh'], b['s']; r = random.Random(s_ * 7919 + int(b['q'].centroid.x)); cx, cz = b['q'].centroid.x, b['q'].centroid.y; city = isCity(cx, cz)
    if 30 < cx < 310 and -330 < cz < -100 and (c == 'stone' or c == 'office' or c == 'terrace' and 110 < cx < 275 and cz > -200 or c == 'warehouse' and not (120 < cx < 226 and -276 < cz < -242)): return 'castle', None      # the Tower of London, all but its barracks
    if c == 'terrace': return 'terrace', r.choice('abc')
    if c == 'parade': return ('estate', r.choice(['lit_council_a', 'lit_council_b', 'lit_council_w'])) if r.random() < (.12 if city else .38) else ('parade', r.choice('abcd'))
    if c == 'lowrise': return 'flats', r.choice(['lit_council_a', 'lit_council_a', 'lit_council_b', 'lit_council_w', 'lit_council_b', 'lit_modern'])
    if c == 'tower': return ('flats', r.choice(['lit_panel', 'lit_panel', 'lit_council_b'])) if h < 75 else ('office', r.choice(['lit_onear', 'lit_ot2']))
    if c == 'office':
        if h > 62: return 'office', r.choice(['lit_ot2', 'lit_ot1', 'lit_ot2', 'lit_ot1'])
        if city and h < 36 and r.random() < .5: return 'stone', None
        return 'office', r.choice(['lit_oconc', 'lit_opod', 'lit_opale', 'lit_onear', 'lit_opod'])
    if c == 'stone' and not HOME and not b.get('x') and h > 6:                                   # big plain blocks away from home: Portland stone, red mansion brick, cream stucco or pale post-war stone
        q_ = r.random()
        if q_ > .42: return ('town', 'lit_mans') if q_ < .64 else ('town', 'lit_stuc') if q_ < .82 else ('town', 'lit_geo') if q_ < .90 or h > 45 else ('office', 'lit_opale')
    if c == 'warehouse': return ('stone', None) if city and r.random() < .5 else ('ware', r.choice(['lit_ware', 'lit_ware', 'lit_wharf']) if b['q'].area > 120 else 'lit_ware')
    return {'stone': 'stone', 'garage': 'garage' if h < 4.6 else 'ware'}.get(c, 'ware'), 'lit_ware'
_lw = parts_of(low_); _lt = STRtree(_lw)
def deep(p, q, ox, oz):                                     # how deep a shop's room can go before it comes out of the other side of the block
    L = math.dist(p, q); tx, tz = (p[0] - q[0]) / L * .1, (p[1] - q[1]) / L * .1
    for d in (4.25, 3.9, 3.6, 3.3, 3.):
        g = Polygon([(q[0] + tx - ox * .25, q[1] + tz - oz * .25), (p[0] - tx - ox * .25, p[1] - tz - oz * .25), (p[0] - tx - ox * d, p[1] - tz - oz * d), (q[0] + tx - ox * d, q[1] + tz - oz * d)])
        if g.difference(shapely.union_all([_lw[i] for i in _lt.query(g)]).buffer(.06)).area < .06: return d
    return 0
def office_ground(b, a, c, y0, gs, front, ox, oz, off, r, k, sw=(), gh=4.4, bw=2, band='wall_grey', alt=True):
    """the ground floor of an office. Along a street every other stretch is a shop you can go into; the rest is glass with the blinds down (textures_closed.py), so nothing looks open that is not"""
    L = math.dist(a, c); n = int(L / (6.5 if sw else 7.3)) if front else 0; P = lambda t: (a[0] + (c[0] - a[0]) * t / L, a[1] + (c[1] - a[1]) * t / L); G = dict(tint=70, warm=128) if band == 'wall_grey' else dict(tint=b['tint'], warm=b['warm']); hit = lambda i: any(abs(t - (i + .5) * L / n) < L / n / 2 + 2 for t in sw)
    if not n: bays(a, c, y0, y0 + gh, gs, 0, 1, bw, **k); return
    w = L / n; run = None                                    # run = where a stretch of closed glass began
    for i in range(n + 1):
        s_ = None
        if i < n and not barred(P((i + .5) * w)) and (hit(i) or alt and (n == 1 or (i + off) % 2 == 0)):
            m = P((i + .5) * w); u, v = P((i + .5) * w - 3.1), P((i + .5) * w + 3.1)
            if X0 + 14 < m[0] < X1 - 14 and Z0 + 14 < m[1] < Z1 - 14 and deep(u, v, ox, oz) and all(at(e[0] + ox * d_, e[1] + oz * d_) not in (2, 3) for e in (u, m, v) for d_ in (.9, 1.8, 2.8)) and all(at(e[0] + ox * d_, e[1] + oz * d_) in (0, 4) for e in (P((i + .5) * w - 1.6), m, P((i + .5) * w + 1.6)) for d_ in (.6, 1.3)): s_ = shop(*m, r)          # with paving outside the door
        if (s_ or i == n) and run is not None: bays(P(run * w), P(i * w), y0, y0 + gh, gs, 0, 1, bw, **k); run = None
        if not s_:
            if run is None and i < n: run = i
            continue
        e = (w - 6.2) / 2; p, q = P(i * w), P((i + 1) * w)
        if e > .02: tiled(L_(band), p, u, y0, y0 + gh, **G); tiled(L_(band), v, q, y0, y0 + gh, **G)
        wall(L_(s_), u, v, y0, y0 + 3.4, (0, 0, 1, 1), warm=128); tiled(L_(band), u, v, y0 + 3.4, y0 + gh, **G)
        if s_ in SPILL: cr, cg, cb, wt = SPILL[s_]; ROOMS.append((round(v[0], 3), round(v[1], 3), round(math.atan2(v[1] - u[1], u[0] - v[0]), 4), round(math.dist(u, v), 3), deep(u, v, ox, oz), s_[9:], 3.4)); LIGHTS.append((m[0] + ox * 1.1, m[1] + oz * 1.1, 2.3, wt, cr, cg, cb, 9)); OFFSHOP.append((round(m[0], 1), round(m[1], 1)))
OFFSHOP = []
TV = (0, 3.9 / 14, 7.6 / 14, 10.9 / 14, 1)
def town(a, c, y0, y1, sh, whole, front, **k):
    """Georgian, stucco and mansion fronts (textures_town.py): a ground floor with its doors, a tall first floor, as many plain floors as it takes, and a top with its cornice"""
    H = y1 - y0; L = math.dist(a, c)
    if not front or L < 2.8: storeys(a, c, y0, y1, 'lit_rear', 0, 1, 2, 3.3, 4.4, **k) if sh != 'lit_mans' or not whole else storeys(a, c, y0, y1, sh, TV[2], TV[3], 1, 3.3, 5, **k); return
    if whole:
        g = 3.9 if H > 9.6 else H * .40 if H > 5 else H; bays(a, c, y0, y0 + g, sh, 0, TV[1] - E, 5, **k); y0 += g; H -= g
        if H < 1.2: tiled(L_(k.get('plain', 'stock')), a, c, y0, y1, tint=k['tint'], warm=k['warm']) if H > .02 else None; return
    n = max(1, round(H / 3.3)); h = H / n
    for i in range(n): v0, v1 = (TV[3], TV[4]) if i == n - 1 else (TV[1], TV[2]) if i == 0 and whole else (TV[2], TV[3]); bays(a, c, y0 + i * h, y0 + (i + 1) * h, sh, v0 + E, v1 - E, 5, **k)
def facade(b, a, c, y0, y1, front, maj, free_, r, arc=None, sw=()):
    """dress the visible part y0..y1 of one wall; whole = it stands on the ground"""
    L = math.hypot(c[0] - a[0], c[1] - a[1]); st, sh = b['style']; k = dict(tint=b['tint'], warm=b['warm']); whole = y0 < 1.; H = y1 - y0; pl = b['plain']; off = r.randrange(4); ox, oz = (c[1] - a[1]) / L, -(c[0] - a[0]) / L; mx, mz = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
    if L < .02 or H < .02: return
    if st in PLF: PLF[st](b, a, c, y0, y1, front, maj, free_, r); return
    if st == 'office' and (L < 2.4 or not free_): k['tint'] = 66
    if arc and free_ and H >= 2 and st not in ('castle', 'garage'): round_face(b, a, c, y0, y1, *arc, front); return
    if not free_ and L >= 2.4 and y0 < 1 and H > 6.5 and st not in ('castle', 'garage'): tiled(L_(pl), a, c, y0, y0 + 3.6, **k); return facade(b, a, c, y0 + 3.6, y1, False, maj, True, r)
    if st == 'castle':
        keep_ = b['h'] > 20; tiled(L_('tb_stone'), a, c, y0, y1, tint=int(b['tint'] * (.96 if keep_ else .84)), warm=150, flag=3 if keep_ else 0)
        if not free_ or H < 2: return
        n = max(1, round(L / (4.6 if keep_ else 6.5))) if L > (3 if keep_ else 2.2) else 0; tx, tz = (c[0] - a[0]) / L, (c[1] - a[1]) / L
        for fl in ((3.2, 8.2, 13.4, 18.) if keep_ else (3., 7.2) if y1 > 9 else (2.6,) if y1 > 5.5 and b['q'].area < 420 else ()):        # leaded windows in the keep, narrow slits in the towers and none in the long walls
            if fl < y0 + .6 or fl + 2.6 > y1: continue
            for i in range(n):
                t = (i + .5) / n * L; w_, h_ = (1.05, 2.1) if keep_ and fl > 4 else (.42, 1.5); lit_ = r.random() < (.34 if keep_ else .3); P = lambda s_, o_: (a[0] + tx * (t + s_) + ox * o_, a[1] + tz * (t + s_) + oz * o_)
                box(L_('tb_stone'), *(lambda q_: (q_[0], fl - .22, q_[1]))(P(0, .03)), w_ + .44, h_ + .44, .14, math.atan2(-tz, tx), (0, 0, w_ / 4, h_ / 4), tint=150, warm=150, flag=3 if keep_ else 0)
                wall(L_('lit_stone'), P(-w_ / 2, .112), P(w_ / 2, .112), fl, fl + h_, (.582, .62, .672, .89) if lit_ else (.085, .62, .175, .89), lap=False, tint=112)
        if y0 < 1:
            for i in range(max(1, round(L / 9))): t = (i + .5) / max(1, round(L / 9)) * L; q_ = (a[0] + tx * t + ox * 1.9, a[1] + tz * t + oz * 1.9); LIGHTS.append((*q_, 1.3, 85 if keep_ else 62, 1, .78, .46, 14)) if at(*q_) in (0, 4) and L > 2 else None
        return
    if L < 2.4 or H < 2 or not free_: tiled(L_(pl), a, c, y0, y1, **k); return
    k['plain'] = pl; k['off'] = off
    if st == 'terrace':
        if front and whole:
            if H <= 6.8: bays(a, c, y0, y1, 'lit_terr2_' + sh, 0, 1, 4.6, **k)
            elif H <= 9: bays(a, c, y0, y1, 'lit_terr3_' + sh, 0, 1, 4.4, **k)
            else: s3 = 'lit_terr3_' + sh; h = H / (1 + round((H - 2.4) / 2.6)); bays(a, c, y0, y0 + h, s3, 0, .335, 4.4, **k); storeys(a, c, y0 + h, y1, s3, .345, .985, 2, 2.6, 4.4, **k)
        else: storeys(a, c, y0, y1, 'lit_rear', 0, 1, 2, 3., 4.4, **k)
        return
    if st in ('parade', 'estate'):
        g = min(3.4, H)
        def ground(p, q):                                   # the ground floor of a street front with no shop in it: a house or office door, not a service door
            if st == 'estate': bays(p, q, y0, y0 + g, 'lit_back', 0, 1, 7.5, **k)
            elif b.get('up'): bays(p, q, y0, y0 + g, b['up'], 0, TV[1] - E, 5, **k)
            else: bays(p, q, y0, y0 + g, 'lit_terr3_' + (b['was'][1] if b.get('was') else 'abc'[b['s'] % 3]), 0, .335, 4.4, **k)
        if whole and (H > 5.5 or sw and H > 3.6):
            maj = maj == 2 or maj and not b.get('was')      # a house or mansion block only has the shops the map gives it, unless the whole street is shops (2)
            if front and (maj or sw) and L > 4.4:
                n = max(1, round(L / 6.2)); P = lambda t: (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t)
                for i in range(n):
                    if barred(P((i + .5) / n)) or not maj and len(sw) * 9 < L and not any(abs(t - (i + .5) * L / n) < L / n / 2 + 2.5 for t in sw): ground(P(i / n), P((i + 1) / n)); continue
                    p, q = P(i / n), P((i + 1) / n); w = L / n; m = P((i + .5) / n); s_ = shop(*m, r)
                    if s_ in SPILL and (math.hypot(m[0] + 249, m[1] - 503.6) < 2.5 or not (X0 + 14 < m[0] < X1 - 14 and Z0 + 14 < m[1] < Z1 - 14) or not deep(p, q, ox, oz) or any(at(m[0] + ox * d_, m[1] + oz * d_) == 3 for d_ in (1.2, 2, 2.8))): s_ = 'lit_shop_shut%d' % (i % 2)      # by the edge of the map nobody can get to the door, and some corners are too thin for a room: shut
                    if w > 7.4: tiled(L_(pl), p, P((i + .5 - 3.7 / w) / n), y0, y0 + g, **{**k, 'plain': 0} if 0 else dict(tint=b['tint'], warm=b['warm'])); tiled(L_(pl), P((i + .5 + 3.7 / w) / n), q, y0, y0 + g, tint=b['tint'], warm=b['warm']); p, q = P((i + .5 - 3.7 / w) / n), P((i + .5 + 3.7 / w) / n)
                    wall(L_(s_), p, q, y0, y0 + g, (0, 0, 1, 1), warm=128)
                    if s_ in SPILL:                                              # can you go in? the room (shopkit.py, 4.2 m deep) must stand inside this building. Seen from the street q is the left end
                        w_ = math.dist(p, q); fit = deep(p, q, ox, oz); ROOMS.append((round(q[0], 3), round(q[1], 3), round(math.atan2(q[1] - p[1], p[0] - q[0]), 4), round(w_, 3), fit, s_[9:], round(g, 2)))
                    if s_ in SPILL: cr, cg, cb, wt = SPILL[s_]; LIGHTS.append((m[0] + ox * 1.1, m[1] + oz * 1.1, 2.3, wt, cr, cg, cb, 9)); b['shops'] = b.get('shops', 0) + 1
                rr = math.atan2(-(c[1] - a[1]), c[0] - a[0])
                dp_ = min(2.4, min(road.distance(Point(*q_)) for q_ in (a, c, (mx, mz))) - .5) if st == 'estate' else 0
                while dp_ > .8 and any(at(P_[0] + ox * dp_, P_[1] + oz * dp_) == 3 for P_ in (a, c, (mx, mz))): dp_ -= .4
                if dp_ > .8: box(L_('roofbits'), mx + ox * dp_ / 2, y0 + 3.36, mz + oz * dp_ / 2, L, .3, dp_, rr, (0, .79, L / 2, .97), g='s', skip='tb', tint=120); box(L_('canopy_under'), mx + ox * dp_ / 2, y0 + 3.36, mz + oz * dp_ / 2, L, .3, dp_, rr, g='s', skip='nesw', fit=5, tint=112)
                else: box(L_('roofbits'), mx + ox * .1, y0 + 3.32, mz + oz * .1, L, .2, .3, rr, (0, .8, L / 2, .9), g='s')
            elif front: ground(a, c)
            else: bays(a, c, y0, y0 + g, 'lit_back', 0, 1, 7.5, **k)
            y0 += g
        if y1 - y0 < 1.9: tiled(L_(pl), a, c, y0, y1, tint=b['tint'], warm=b['warm']); return
        if st == 'estate': storeys(a, c, y0, y1, sh, 0, 1, 2, 2.7, 7.5, **k)
        elif front and b.get('was', ('',))[0] == 'terrace': storeys(a, c, y0, y1, 'lit_terr3_' + b['was'][1], .345, .985, 2, 2.6, 4.4, **k)
        elif front and b.get('up'): town(a, c, y0, y1, b['up'], False, True, **k)
        elif front: n = max(1, round((y1 - y0) / 3.3)); h = (y1 - y0) / n; [bays(a, c, y0 + i * h, y0 + (i + 1) * h, 'lit_upper_' + sh, 0, 1 if i == n - 1 else .84, 6.2, **k) for i in range(n)]
        else: storeys(a, c, y0, y1, 'lit_rear', 0, 1, 2, 3.2, 4.4, **k)
        return
    if st == 'flats':
        per, hh, W = (2, 3., 8) if sh == 'lit_modern' else (2, 2.7, 2.5 if sh == 'lit_panel' else 7.5)
        if whole and H > 5 and L > 12 and front:
            h = H / max(1, round(H / hh)); B_ = bays(a, c, y0, y0 + h, sh, 0, .5, W, only=1, **k); n = len(B_); W3 = 3 if W < 3 else 1; j = 0; lob = r.randrange(max(1, n // W3)) if n else 0; mid = n // W3
            for i in range(mid):
                p, q = B_[i * W3][0], B_[i * W3 + W3 - 1][1]
                if i == lob or (mid > 5 and i == (lob + mid // 2) % mid): wall(L_('lit_lobby'), p, q, y0, y0 + h, (0, 0, 1, 1), tint=b['tint']); LIGHTS.append(((p[0] + q[0]) / 2 + ox * 1.2, (p[1] + q[1]) / 2 + oz * 1.2, 2.2, 34, 1, .8, .5, 7)); DOORS.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, ox, oz))
                else: wall(L_(sh), p, q, y0, y0 + h, (0, 0, 1, .5), tint=b['tint'], warm=b['warm'])
            for i in range(mid * W3, n): wall(L_(sh), *B_[i], y0, y0 + h, (0, 0, 1 / 3, .5), tint=b['tint'], warm=b['warm'])
            y0 += h; storeys(a, c, y0, y1, 'lit_deck' if b['deck'] and not maj and sh != 'lit_panel' else sh, 0, 1, per, hh, W, **k); return
        storeys(a, c, y0, y1, 'lit_deck' if b['deck'] and not front and L > 14 and sh not in ('lit_panel', 'lit_modern') else sh, 0, 1, per, hh, W, **k); return
    if st == 'stone':
        if whole and H > 7: (office_ground(b, a, c, y0, 'lit_stone_g', front, ox, oz, off, r, k, sw, 4.6, 4, 'river_stone', maj == 2) if front and (sw or maj == 2) and L > 6.6 else bays(a, c, y0, y0 + 4.6, 'lit_stone_g', 0, 1, 4, **k)); y0 += 4.6; LIGHTS.append((mx + ox * 1.2, mz + oz * 1.2, 2.4, 40, 1, .76, .42, 8)) if front else 0
        storeys(a, c, y0, y1, 'lit_stone', 0, 1, 2, 3.6, 2, **{**k, 'flag': 3 if b.get('flood') and front else 0}); return
    if st == 'town': town(a, c, y0, y1, sh, whole, front, **k); return
    if st == 'garage': bays(a, c, y0, y1, 'garage_row', 0, 1, 2.5, **k) if L > 4 else tiled(L_(pl), a, c, y0, y1, tint=b['tint'], warm=b['warm']); return
    if sh in OFFICE:
        v0, v1, per, hh, W = OFFICE[sh]
        if whole and H > 9: gs = ('lit_offg' if b['s'] % 2 else 'lit_offg2') if sh != 'lit_wharf' else None; (office_ground(b, a, c, y0, gs, front, ox, oz, off, r, k, sw, alt=maj) if gs else bays(a, c, y0, y0 + 4.4, 'lit_wharf', 0, 4.75 / 22, 8.5, **k)); y0 += 4.4; LIGHTS.append((mx + ox * 1.4, mz + oz * 1.4, 2.6, 34, 1, .82, .55, 10)) if front and L > 8 else 0
        if L < W * .8 or y1 - y0 < 2: W = W / 2 if L < W * .8 and SH[sh]['u'] >= 4 else W
        L0 = L / W
        if L0 < .7: tiled(L_('wall_grey' if sh != 'lit_wharf' else 'stock'), a, c, y0, y1, tint=70 if sh != 'lit_wharf' else b['tint']); return
        if 1.22 < L0 < 1.5:                                 # one bay on a wall too wide for it: solid piers either side, not a stretched window
            t_ = (1 - 1.15 / L0) / 2; p, q = [(a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t) for t in (t_, 1 - t_)]; [tiled(L_('wall_grey' if sh != 'lit_wharf' else 'stock'), *e, y0, y1, tint=70 if sh != 'lit_wharf' else b['tint']) for e in ((a, p), (q, c))]; a, c, L = p, q, L * 1.15 / L0
        u = SH[sh]['u']; n = max(1, round(L / W)); f = SH[sh]['w'] / W; k['plain'] = 'wall_grey' if sh != 'lit_wharf' else pl
        n = max(1, round((y1 - y0) / hh)); h = (y1 - y0) / n; i = 0; un = max(1, round(L / W)) / f; o = off / f
        while i < n: q = min(per, n - i); wall(L_(sh), a, c, y0 + i * h, y0 + (i + q) * h, (o + SHIFT(sh, i, b['s']), v0 + E, o + SHIFT(sh, i, b['s']) + un, v0 + (v1 - v0) * q / per - E), tint=b['tint'], warm=b['warm']); i += q
        return
    storeys(a, c, y0, y1, 'lit_ware', 0, 1, 2, 3.5, 9 if L > 7 else 4.5 if 0 else 9, **k)
# ---------------------------------------------------------------- which bits of which wall can be seen
def rings(q): return [[tuple(c) for c in list(r.coords)[:-1]] for r in [q.exterior, *q.interiors]]
simplify = rings
edges = []
for bi, b in enumerate(SOL):
    b['style'] = style(b)
    r = random.Random(b['s'] * 31 + bi); b['tint'] = int(128 * r.uniform(.78, 1.1)); b['warm'] = int(128 + r.uniform(-1, 1) * 34); b['deck'] = r.random() < .45; b['flood'] = r.random() < .3; b.update(b.get('tone') or {}); b['plain'] = {'lit_stuc': 'wall_grey', 'lit_stuc_p': 'wall_grey', 'lit_stuc_b': 'wall_grey', 'lit_stuc_y': 'wall_grey', 'lit_mans': 'brick_alley', 'lit_geo': 'stock'}.get(b['style'][1]) or {'stone': 'river_stone', 'castle': 'tb_stone'}.get(b['style'][0], 'brick_alley' if b['style'][1] == 'lit_council_a' else 'wall_grey' if b['style'][1] in ('lit_council_w', 'lit_panel') or b['style'][0] == 'office' and b['style'][1] != 'lit_wharf' else 'stock')
import city_fronts                                          # shops go on the walls the map gives them, and pedestrian streets, squares and parks count as somewhere to face
PED, SWALL, _nw = city_fronts.fronts(BLOCK, D, SOL, at, (X0, Z0, X1, Z1), rings); log('walls the map puts shops on', len(SWALL), 'shops', sum(map(len, SWALL.values())), 'nowhere near a street', _nw)
for bi in sorted({k[0] for k in SWALL}):
    b = SOL[bi]; st, sh = b['style']
    if st in ('town', 'terrace'): b['was'] = (st, sh); b['style'] = ('parade', 'abcd'[b['s'] % 4]); b['up'] = sh if st == 'town' else None
MAIN = lambda x, z: bool(MJ[min(RH - 1, max(0, int((z - Z0) * PX))), min(RW - 1, max(0, int((x - X0) * PX)))])
SHOPST = lambda x, z, main=False: bool((np.hypot(SHX[:, 0] - x, SHX[:, 1] - z) < (50 if main else 35)).sum() > 8)   # shops all along here
for b in SOL:                                              # a house in a shopping street that has no cars is a shop too
    if b['style'][0] in ('town', 'terrace') and b['mh'] < 1 and b['c'] != 'roof' and not b['x']:
        for a_, c_ in zip(b['q'].exterior.coords, b['q'].exterior.coords[1:]):
            L_w = math.dist(a_, c_)
            if L_w < 4: continue
            nx_, nz_ = (c_[1] - a_[1]) / L_w, -(c_[0] - a_[0]) / L_w; mx_, mz_ = (a_[0] + c_[0]) / 2, (a_[1] + c_[1]) / 2
            mn = any(MAIN(mx_ + nx_ * d, mz_ + nz_ * d) for d in (4, 6, 8)) and at(mx_ + nx_ * 2, mz_ + nz_ * 2) != 3
            if SHOPST(mx_, mz_, mn) and (mn or all(at(mx_ + nx_ * d, mz_ + nz_ * d) == 0 and PED(mx_ + nx_ * d, mz_ + nz_ * d) for d in (2, 3))): st, sh = b['style']; b['was'] = (st, sh); b['style'] = ('parade', 'abcd'[b['s'] % 4]); b['up'] = sh if st == 'town' else None; break
NB = [b['q'] if b['c'] != 'roof' and not b['x'] else Polygon() for b in SOL]; NBG = NB; tree = STRtree(NBG)
def cut(lo, hi, hs):
    iv = [(lo, hi)]
    for a, b in hs: iv = [q for x, y in iv for q in ((x, min(y, a)), (max(x, b), y)) if q[1] - q[0] > .02]
    return tuple(iv)
RUNS = 0; ROUND = 0
def chains(P):
    """runs of short pieces that bend gently: rounded corners and curved fronts. {edge: (start along the run, length of the run)}"""
    global ROUND; n = len(P); E_ = [(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]; Q = [math.hypot(*e) for e in E_]
    on = [i for i in range(n) if .02 < Q[i] < 4.4]; ok = lambda i, j: i in S_ and j in S_ and (E_[i][0] * E_[j][0] + E_[i][1] * E_[j][1]) / Q[i] / Q[j] > .74; S_ = set(on); o = {}; done = set()
    st = [i for i in on if not ok((i - 1) % n, i)] or on[:1]
    for i in st:
        c = [i]
        while ok(c[-1], (c[-1] + 1) % n) and (c[-1] + 1) % n not in c: c.append((c[-1] + 1) % n)
        T = sum(Q[j] for j in c)
        if len(c) < 2 or T < 2.6: continue
        s = 0
        for j in c: o[j] = (s, T); s += Q[j]
        ROUND += 1
    return o
NPAR = 0
for bi, b in enumerate(SOL):
    if b['c'] == 'roof' or b['x']: continue
    lo, hi = max(b['mh'], 0), b['h'] + (0 if b['roof'] else .35); lo = lo if lo > .5 else ROAD; r = random.Random(bi * 97 + 5)
    for ri, ring in enumerate(rings(b['q'])):
        ARC = chains(ring)
        for i in range(len(ring)):
            a, c = ring[i], ring[(i + 1) % len(ring)]; L = math.hypot(c[0] - a[0], c[1] - a[1])
            if L < .02: continue
            nx, nz = (c[1] - a[1]) / L, -(c[0] - a[0]) / L; ln = LineString([(a[0] + nx * .015, a[1] + nz * .015), (c[0] + nx * .015, c[1] + nz * .015)]); at_L = {0., 1.}; hid = []
            for j in tree.query(ln, predicate='intersects'):
                if j == bi or SOL[j]['h'] <= lo or SOL[j]['mh'] >= hi: continue
                k_ = NBG[j].intersection(ln)
                for g in ([k_] if k_.geom_type == 'LineString' else getattr(k_, 'geoms', [])):
                    if g.geom_type != 'LineString' or g.length < .05: continue
                    t0, t1 = sorted(((p[0] - a[0]) * (c[0] - a[0]) + (p[1] - a[1]) * (c[1] - a[1])) / L / L for p in (g.coords[0], g.coords[-1])); 
                    if t1 - t0 > .1 / L: hid.append((t0, t1, SOL[j]['mh'] if SOL[j]['mh'] > .5 else -1, SOL[j]['h'])); at_L |= {t0, t1}
            if hi > b['h']:                                  # a part standing on this one with the same outline: its wall starts here, so no parapet in the same place
                li = LineString([(a[0] - nx * .06, a[1] - nz * .06), (c[0] - nx * .06, c[1] - nz * .06)])
                for j in tree.query(li, predicate='intersects'):
                    if j == bi or not b['h'] - .6 < SOL[j]['mh'] < hi or SOL[j]['h'] < hi: continue
                    k_ = NBG[j].intersection(li)
                    for g in ([k_] if k_.geom_type == 'LineString' else getattr(k_, 'geoms', [])):
                        if g.geom_type != 'LineString' or g.length < .05: continue
                        t0, t1 = sorted(max(0., min(1., ((p[0] - a[0]) * (c[0] - a[0]) + (p[1] - a[1]) * (c[1] - a[1])) / L / L)) for p in (g.coords[0], g.coords[-1])); t0 = 0. if t0 < .1 / L else t0; t1 = 1. if t1 > 1 - .1 / L else t1
                        if t1 - t0 > .1 / L: hid.append((t0, t1, SOL[j]['mh'], SOL[j]['h'])); at_L |= {t0, t1}; NPAR += 1
            T_ = sorted(at_L); any_low = False; vis_ = []
            for t0, t1 in zip(T_, T_[1:]):
                if t1 - t0 < 1e-6: continue
                m = (t0 + t1) / 2; v = cut(lo, hi, [(q[2], q[3]) for q in hid if q[0] - 1e-9 <= m <= q[1] + 1e-9])
                if vis_ and vis_[-1][2] == v: vis_[-1] = (vis_[-1][0], t1, v)
                else: vis_.append((t0, t1, v))
            if lo < 1.5 and any(v and v[0][0] < 2.5 for *_, v in vis_): solid((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, L + .2, .4, math.atan2(-(c[1] - a[1]), c[0] - a[0]), 0, b['h'] + (3 if b['roof'] else 0))
            for t0, t1, v in vis_:
                p, q = [(a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t) for t in (t0, t1)]; mx, mz = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
                for y0, y1 in v:
                    RUNS += 1; cl = [at(mx + nx * d, mz + nz * d) for d in (1, 2, 3, 4.5, 6, 8, 10, 12)]; st = next((i for i, w in enumerate(cl) if w == 3), 9); front = 1 in cl[:st] or any(PED(mx + nx * d, mz + nz * d) for d in (1, 2, 3, 4.5, 6, 8)[:st]); front = front and (st > 1 or y0 > 4); f = 3 not in cl[:2] or y0 > 4; mj = any(MJ[min(RH - 1, max(0, int((mz + nz * d - Z0) * PX))), min(RW - 1, max(0, int((mx + nx * d - X0) * PX)))] for d in (1, 3, 5)) if front else False; mj = 2 if front and y0 < 1 and ((np.hypot(SHX[:, 0] - mx, SHX[:, 1] - mz) < 25).sum() > 4 or SHOPST(mx, mz, mj) and (mj or 1 not in cl[:3])) else mj; front, mj = (True, 2) if b.get('mkt') and y0 < 1 and st > 1 else (front, mj)
                    facade(b, p, q, y0, y1, front, mj, f, r, i in ARC and (ARC[i][0] + t0 * L, ARC[i][0] + t1 * L, ARC[i][1]) or None, [t - t0 * L for t, _ in SWALL.get((bi, ri, i), ()) if t0 * L - 1 <= t <= t1 * L + 1])
log('walls', RUNS, 'runs', ROUND, 'rounded | parapets left off under an upper part', NPAR); log('open shops', len(ROOMS), 'deep enough', sum(r[4] > 4 for r in ROOMS), 'shallow', sum(0 < r[4] < 4 for r in ROOMS), 'no room', sum(r[4] == 0 for r in ROOMS), 'narrow (<5 m)', sum(r[3] < 5 for r in ROOMS), 'low', sum(r[6] < 3.3 for r in ROOMS)); log('shopfronts: trade on the map, number, fitted to that trade', {k: v for k, v in sorted(TRADE.items(), key=lambda t: -t[1][0])}, '| names', len(SEEN), '| closest repeat of an open shop', round(min(math.dist(p, q) for k, v in SEEN.items() if not k.startswith('shut') for i, p in enumerate(v) for q in v[:i])), 'm')
# ---------------------------------------------------------------- roofs, chimneys, parapets, things on flat roofs
def gable(b):
    cx, cz, w, d, r = b['roof']; r = r; H = b['h']; rise = min(3.2, d * .42); c, s_ = math.cos(r), math.sin(r); P = lambda a, e, y: (cx + a * c + e * s_, y, cz - a * s_ + e * c); o = .18; W, Dd = w / 2, d / 2; k = dict(tint=b['tint']); u = w / 4; v = math.hypot(Dd, rise) / 4; sl, br = L_('slates'), L_(b['plain'])
    quad(sl, P(-W, Dd + o, H - .1), P(W, Dd + o, H - .1), P(W, 0, H + rise), P(-W, 0, H + rise), (0, 0, u, v), **k); quad(sl, P(W, -Dd - o, H - .1), P(-W, -Dd - o, H - .1), P(-W, 0, H + rise), P(W, 0, H + rise), (0, 0, u, v), **k)
    quad(sl, P(W, Dd + o, H - .2), P(-W, Dd + o, H - .2), P(-W, 0, H + rise - .1), P(W, 0, H + rise - .1), (0, 0, u, v), tint=60); quad(sl, P(-W, -Dd - o, H - .2), P(W, -Dd - o, H - .2), P(W, 0, H + rise - .1), P(-W, 0, H + rise - .1), (0, 0, u, v), tint=60); quad(L_('wall_grey'), P(-W, Dd + o, H - .2), P(W, Dd + o, H - .2), P(W, Dd + o, H - .1), P(-W, Dd + o, H - .1), (0, 0, u, .03), tint=70); quad(L_('wall_grey'), P(W, -Dd - o, H - .2), P(-W, -Dd - o, H - .2), P(-W, -Dd - o, H - .1), P(W, -Dd - o, H - .1), (0, 0, u, .03), tint=70); flat(L_('wall_grey'), tri(b['q']), H - .02, tint=60)
    for sg in (-1, 1): e = [P(sg * W, -Dd * sg * -1, H), P(sg * W, Dd * sg * -1, H), P(sg * W, 0, H + rise)]; quad(br, e[0], e[1], e[2], e[2], (0, 0, d / SH[b['plain']]['w'], rise / SH[b['plain']]['w'], 'gable'), **k)
    n = max(1, round(w / 9)); rr = random.Random(b['s'])
    for i in range(n + 1): a = -W + .45 + (w - .9) * i / n; x, _, z = P(a, 0, 0); stack(x, H + rise - .9, z, r, rr)
def stack(x, y, z, r, rr, h=2.2):
    box(L_('stock'), x, y, z, .62, h, 1.3, r, (0, 0, .3, h / 4), tint=104, skip='tb'); box(L_('roofbits'), x, y + h, z, .74, .16, 1.42, r, (0, .8, .4, .9)); c, s_ = math.cos(r), math.sin(r)
    for q in range(rr.choice((2, 3, 3, 4))): e = -.45 + q * .3; box(L_('roofbits'), x + e * s_, y + h + .16, z + e * c, .19, .48, .19, r, POT, skip='b')
    if rr.random() < .4: prop('aerial', x, y + h, z, rr.random() * 6.28)
import shapely.prepared
POSTED = []; PLANT = []; _hb = [b for b in SOL if b['c'] != 'roof']; _hq = [b['q'] for b in _hb]; _hs = STRtree(_hq)
for bi, b in enumerate(SOL):
    if b['x']: continue
    q, r = b['q'], random.Random(bi * 13 + 5); H = b['h']; st = b['style'][0]
    if b['c'] == 'roof': t = tri(q); flat(L_('canopy_under'), t, H, tint=110); flat(L_('canopy_under'), t, H - .35, up=False, tint=84); [tiled(L_('wall_grey'), a, c, H - .35, H, tint=80) for ring in simplify(q) for a, c in zip(ring, ring[1:] + ring[:1])]; POSTED.append((q, H)); continue
    if b['mh'] > .5: flat(L_('tb_stone' if st == 'castle' else 'canopy_under'), tri(q), b['mh'], up=False, tint=84)
    if st in PLR: PLR[st](b); continue
    if b['roof'] and st in ('terrace', 'parade', 'flats', 'ware'): gable(b); continue
    if b['roof']: b['roof'] = None
    flat(L_('felt') if st not in ('stone', 'castle') else L_('ballast'), tri(q), H + .3, tint=int(b['tint'] * .9))
    if st == 'castle': 
        for ring in simplify(q):
            for a, c in zip(ring, ring[1:] + ring[:1]):
                L = math.hypot(c[0] - a[0], c[1] - a[1]); n = int(L / 1.7); rr = math.atan2(-(c[1] - a[1]), c[0] - a[0])
                if not n: continue
                nx_, nz_ = -(c[1] - a[1]) / L * .27, (c[0] - a[0]) / L * .27
                for i in range(n):                         # set back flush with the wall, and closed underneath
                    t = (i + .5) / n; x_, z_ = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t; sg = 1 if q.contains(Point(x_ + nx_, z_ + nz_)) else -1
                    box(L_('tb_stone'), x_ + nx_ * sg, H + .24, z_ + nz_ * sg, .95, .86, .5, rr, (0, 0, .24, .22), tint=b['tint'], warm=b['warm'])
        continue
    ar = q.area; e_ = list(q.minimum_rotated_rectangle.exterior.coords); e_ = max(zip(e_, e_[1:]), key=lambda t: math.dist(*t)); al = math.atan2(-(e_[1][1] - e_[0][1]), e_[1][0] - e_[0][0]); put_ = [_hq[j] for j in _hs.query(q) if _hb[j] is not b and _hb[j]['h'] > H + .4 and _hb[j]['mh'] < H + 4]      # al = the way its long side runs; put_ = what is already up there
    def stands(x, z, w, d, m=.9):
        c, s_ = math.cos(al), math.sin(al); g = Polygon([(x + u * c + v * s_, z - u * s_ + v * c) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])
        if not q.buffer(-1.3).contains(g) or g.distance(Point(F.TANK)) < 6 or any(g.distance(p) < m for p in put_): return False
        put_.append(g); PLANT.append((b, x, z, w, d, al)); return True
    if ar > 140 and st not in ('garage',) and H > 6:
        for _ in range(min(5, 1 + int(ar / 500))):
            w, d, h = (r.uniform(3, 5), r.uniform(2.6, 4), 2.5) if r.random() < .5 else (r.uniform(1.4, 2.4), 1.2, 1.1)
            for _t in range(6):
                u, v = r.uniform(-1, 1) * math.sqrt(ar) * .42, r.uniform(-1, 1) * math.sqrt(ar) * .42; x, z = q.centroid.x + u, q.centroid.y + v
                if stands(x, z, w, d): box(L_('wall_grey' if h < 2 else b['plain']), x, H + .3, z, w, h, d, al, g='s' if h > 2 else 'd', tint=100, fit=SH['wall_grey' if h < 2 else b['plain']]['w']); break
    if st in ('parade', 'estate') and r.random() < .7:
        c = q.centroid
        if stands(c.x, c.y, .74, 1.42, .5): stack(c.x, H + .2, c.y, al, r, 1.7)
log('roofs')
# ---- solid roofs: walls alone let you drop through any roof you can jump to, so every building within a running jump of the two climbable roofs is filled in
def fill(q, y0, y1):                                       # a footprint as boxes, cut across its longest side
    r = list(q.minimum_rotated_rectangle.exterior.coords); a, b, c = r[0], r[1], r[2]
    if math.dist(a, b) < math.dist(b, c): a, b, c = b, c, r[3]
    L, D_ = math.dist(a, b), math.dist(b, c); ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L; vx, vz = (c[0] - b[0]) / D_, (c[1] - b[1]) / D_; n = max(1, round(L / .5)); w = L / n; run = []
    for i in range(n + 1):
        t = (i + .5) * w; iv = []
        if i < n:
            g = q.intersection(LineString([(a[0] + ux * t - vx, a[1] + uz * t - vz), (a[0] + ux * t + vx * (D_ + 1), a[1] + uz * t + vz * (D_ + 1))]))
            for l in ([g] if g.geom_type == 'LineString' else getattr(g, 'geoms', [])):
                if l.geom_type == 'LineString' and l.length > .3: iv.append(tuple(sorted((p[0] - a[0]) * vx + (p[1] - a[1]) * vz for p in (l.coords[0], l.coords[-1]))))
        keep = []
        for i0, lo, hi in run:
            m = next((v for v in iv if abs(v[0] - lo) < .12 and abs(v[1] - hi) < .12), None)
            if m: iv.remove(m); keep.append((i0, lo, hi))
            else: s0, s1 = i0 * w, i * w; u, v = (s0 + s1) / 2, (lo + hi) / 2; solid(a[0] + ux * u + vx * v, a[1] + uz * u + vz * v, s1 - s0, hi - lo, math.atan2(-uz, ux), y0, y1)
        run = keep + [(i, *v) for v in iv]
_hi = [b for b in SOL if b['c'] != 'roof' and not b['x']]; _ht = STRtree([b['q'] for b in _hi]); _on = {}; _todo = [(q, 9.9) for n in ('JI', 'J3', 'OR') for q in parts_of(F.REG[n])] + [(Polygon([F.W('O')(*p) for p in ((-564, 206), (-535, 206), (-535, 239.5), (-564, 239.5))]), 9.9)]; _nc = len(COL)
while _todo:
    q, h = _todo.pop()
    for i in _ht.query(q.buffer(16)):
        b = _hi[i]; drop = h - b['h']
        if i in _on or b['q'].distance(q) > (6.5 * (.8 + math.sqrt(2 * drop / 15)) if drop > 0 else 5.5): continue
        _on[i] = 1; fill(b['q'], b['mh'], b['h'] + (3 if b['roof'] else .3))
        if drop > -1.2 and not b['roof'] and b['mh'] < 2.5: _todo.append((b['q'], b['h'] + .3))
for b, x, z, w, d, r in PLANT:                             # and what stands on those roofs is solid too
    if any(_hi[i] is b for i in _on): solid(x, z, w, d, r, b['h'], b['h'] + (2.8 if w > 2.5 else 1.4))
log('roof plant', len(PLANT)); log('solid roofs', len(_on), 'boxes', len(COL) - _nc, 'of', len(COL))
# ---------------------------------------------------------------- ground
def chunks(g, i0=None, i1=None, j0=None, j1=None):         # cut to map squares by halving, so big shapes stay quick
    if g.is_empty: return
    if i0 is None:                                         # cut the same way last time? reuse it
        k = b'c' + hashlib.sha1(shapely.to_wkb(g)).digest(); o = TRIS.get(k)
        if o is None: o = shapely.to_wkb(list(chunks(g, *[int(v) for v in ((g.bounds[0] - X0) // CH, (g.bounds[2] - X0) // CH + 1, (g.bounds[1] - Z0) // CH, (g.bounds[3] - Z0) // CH + 1)])))
        TRIS[k] = USED[k] = o; yield from shapely.from_wkb(o); return
    if i0 is None: x0, z0, x1, z1 = g.bounds; i0, i1, j0, j1 = int((x0 - X0) // CH), int((x1 - X0) // CH) + 1, int((z0 - Z0) // CH), int((z1 - Z0) // CH) + 1
    if i1 - i0 == 1 and j1 - j0 == 1: yield from parts_of(g); return
    if i1 - i0 >= j1 - j0: m = (i0 + i1) // 2; B = ((i0, m, j0, j1), (m, i1, j0, j1))
    else: m = (j0 + j1) // 2; B = ((i0, i1, j0, m), (i0, i1, m, j1))
    for u0, u1, v0, v1 in B: yield from chunks(g.intersection(sbox(X0 + u0 * CH, Z0 + v0 * CH, X0 + u1 * CH, Z0 + v1 * CH)), u0, u1, v0, v1)
_ST = [b['q'] for b in SOL if b['mh'] < 20 and b['c'] != 'roof']; _SQ = STRtree(_ST); _np = 0; _seen = []; _rb = shapely.prepared.prep(road.buffer(.5))
_way = LineString([(HALL_[0][0] + 81 * .16, HALL_[0][1] - 162 * .16), (HALL_[1][0] - 81 * .16, HALL_[1][1] + 162 * .16)]).buffer(10.5, cap_style='flat') if HOME else Polygon()      # none in the mouths of London Bridge station, in front of its name
_rmf = [Polygon([(q[0] + u * math.cos(q[2]) + v * math.sin(q[2]), q[1] - u * math.sin(q[2]) + v * math.cos(q[2])) for u, v in ((0, -.3), (q[3], -.3), (q[3], 1.8), (0, 1.8))]) for q in ROOMS]; _rmt = STRtree(_rmf) if _rmf else None          # and never in front of a shop door
for q, H in POSTED:                                        # canopies stand on steel posts, wherever there is open ground beneath
    rim = q.buffer(-.9); ring = max(rim.geoms, key=lambda g: g.area).exterior if rim.geom_type == 'MultiPolygon' else rim.exterior
    if ring.length < 6: continue
    k = max(4, round(ring.length / 11))
    for i in range(k):
        t = ring.interpolate(i / k, normalized=True)
        if _rb.contains(t) or water.contains(t) or _way.contains(t) and not viaA.contains(t) or any(_ST[j].contains(t) for j in _SQ.query(t)) or any(math.dist((t.x, t.y), o) < 5 for o in _seen) or _rmt is not None and any(_rmf[j].contains(t) for j in _rmt.query(t)): continue
        y_ = HV if viaA.contains(t) else ROAD; box(L_('wall_grey'), t.x, y_, t.y, .34, H - .35 - y_, .34, 0, (0, 0, .1, 1), tint=74, skip='tb'); solid(t.x, t.y, .4, .4, 0, y_, H - .35) if y_ < 1 else 0; _seen.append((t.x, t.y)); _np += 1
log('canopies', len(POSTED), 'posts', _np)
_npi = 0
for b in SOL if not HOME else []:                          # upper floors that stand out over open ground: the columns under them are seldom on the map, so they are put in here
    if b['x'] or b['c'] == 'roof' or not 2.4 < b['mh'] <= 9.5 or b['q'].area < 14: continue
    rim = b['q'].buffer(-.45, join_style='mitre')
    for g in parts_of(rim):
        L_r = g.exterior.length
        if L_r < 5: continue
        k = max(4, round(L_r / 4.6)); th = .55 if b['mh'] < 6 else .8
        for i in range(k):
            t = g.exterior.interpolate(i / k, normalized=True); c_ = at(t.x, t.y)
            if c_ not in (0, 4) or _rb.contains(t) or water.contains(t) or any(_ST[j].distance(t) < .5 for j in _SQ.query(t.buffer(.5)) if _ST[j] is not b['q'] and not _ST[j].equals(b['q'])) or any(math.dist((t.x, t.y), o) < 2.6 for o in _seen): continue
            box(L_('wall_grey'), t.x, ROAD, t.y, th, b['mh'] - ROAD, th, 0, (0, 0, .15, 1), tint=150, warm=134, skip='tb'); solid(t.x, t.y, th, th, 0, ROAD, b['mh']); _seen.append((t.x, t.y)); _npi += 1
log('columns under upper floors', _npi)
_fr = shapely.union_all([Polygon([(q[0] + u * math.cos(q[2]) + v * math.sin(q[2]), q[1] - u * math.sin(q[2]) + v * math.cos(q[2])) for u, v in ((-.4, -.3), (q[3] + .4, -.3), (q[3] + .4, 3.2), (-.4, 3.2))]) for q in ROOMS]).difference(road).difference(water).intersection(CLIP); paint(_fr.intersection(shapely.union_all(list(GR.values()))), 0); GR = {k: g.difference(_fr) for k, g in GR.items()}
allg = shapely.union_all(list(GR.values())); isl = shapely.union_all([Point(TBP(sx * 41, 0)).buffer(36) for sx in (-1, 1)]).difference(water).difference(deck).difference(pave); paint(isl, 0); pv = shapely.union_all([isl, shapely.union_all([pave, road0, road.buffer(4)]).intersection(CLIP).difference(road).difference(water).difference(allg).difference(pond).difference(ppath).difference(bed), bpave, _fr]).difference(EREG); road = road.difference(EREG.buffer(-.02)); GR = {k: g.difference(EREG) for k, g in GR.items()}
pv = pv.difference(SBODY.buffer(-.05)) if STN else pv
exec(open(HERE + '/city_tube.py', encoding='utf8').read())
stone_z = sbox(X0, Z0, X1, -360) if HOME else shapely.union_all([q for n, q, v in districts.POLY if v['big'] in ('stone', 'office')]).buffer(1).intersection(CLIP)
_fl = [b['q'].buffer(-.3) for b in SOL if b['mh'] < .5 and b['c'] != 'roof' and not b['x']] + [q_.buffer(-.3) for q_ in FOREIGN]; _ft = STRtree(_fl)
def bare(g):                                               # a surface with the buildings cut out, square by square
    for q in chunks(g): h = [_fl[i] for i in _ft.query(q, predicate='intersects')]; yield from (parts_of(q.difference(shapely.union_all(h))) if h else [q])
_ns = shapely.union_all([c['l'].buffer(c['w'] / 2 + 2.5) for c in CHN]).intersection(road); foot_ = shapely.union_all([_ns.buffer(3.4, quad_segs=3), shapely.union_all([c['l'].buffer(c['w'] / 2 + 5, quad_segs=3) for c in CHN if c['maj']]), bpave, isl, water.buffer(7, quad_segs=3), stone_z, viaA.buffer(4, quad_segs=3), *[LineString(r['p']).buffer(r['w'] / 2 + 2.6, quad_segs=3) for r in D['roads'] if r['k'] == 'service' and r['w'] > 5]])
_home = [b['q'] for b in SOL if b['c'] in ('lowrise', 'tower', 'terrace') and b['mh'] < 1]; _shop = shapely.union_all([b['q'].buffer(1.2, join_style='mitre') for b in SOL if b['mh'] < 1 and b['c'] not in ('lowrise', 'tower', 'terrace', 'roof')]); behind = pv.difference(foot_); lawn = shapely.union_all([q.buffer(9, quad_segs=2) for q in _home]).intersection(behind).difference(shapely.union_all([q.buffer(1.3, join_style='mitre') for q in _home])).difference(_shop).difference(_fr).difference(shapely.union_all([LineString([(x, z), (x + nx * 15, z + nz * 15)]).buffer(1.2, cap_style='flat') for x, z, nx, nz in DOORS])).difference(road.buffer(.3)).buffer(-.5, quad_segs=2).buffer(.5, quad_segs=2)
lawn = shapely.union_all([q for q in parts_of(lawn) if q.area > 35 and 2 * q.area / q.length > 1.1]); yard = behind.difference(lawn).difference(shapely.union_all([q.buffer(1.4, join_style='mitre') for q in _home])).buffer(-.6, quad_segs=2).buffer(.6, quad_segs=2); yard = shapely.union_all([q for q in parts_of(yard) if q.area > 20 and not (q.area < 200 and 2 * q.area / q.length < 3)]).difference(lawn); pv = pv.difference(lawn).difference(yard); paint(lawn, 4); paint(F.SREG, 0); [paint(Polygon([F.W('JI')(*p_) for p_ in q_]), 1) for q_ in F.LOCAL['JI']]; [paint(Polygon([F.W('JI')(q_[i], q_[i + 1]) for i in (0, 2, 4, 6)]).intersection(F.REG['JI']), 0) for q_ in F.ST['pave']]; [paint(Polygon([(c_[0] + (u * c_[2] * math.cos(c_[4]) + v * c_[3] * math.sin(c_[4])) / 2, c_[1] + (-u * c_[2] * math.sin(c_[4]) + v * c_[3] * math.cos(c_[4])) / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), 3) for c_ in F.cols() if c_[7] != 'L' and c_[6] > 3 and c_[5] < 2 and c_[2] * c_[3] > 9 and c_[7] != 'Q']; [paint(b['q'], 3) for b in SOL if b['mh'] < 2.3 and b['c'] != 'roof']; log('ground: footway', round(pv.area), 'lawn', round(lawn.area), 'yard', round(yard.area))
# tarmac is for places a vehicle can and may go. Riversides, the squares between offices and closed courtyards are paved; the Tower is cobbled
_off = shapely.union_all([b['q'].buffer(18, quad_segs=2) for b in SOL if b['mh'] < 1 and b['style'][0] in ('office', 'stone')]); _oth = shapely.union_all([b['q'].buffer(13, quad_segs=2) for b in SOL if b['mh'] < 1 and b['style'][0] not in ('office', 'stone', 'castle') and b['c'] != 'roof']); _tow = shapely.union_all([b['q'] for b in SOL if b['style'][0] == 'castle']).convex_hull if HOME else Polygon()
_y0 = yard.area; plaza = yard.intersection(shapely.union_all([_off.difference(_oth), water.buffer(16, quad_segs=2)])).buffer(-1.5, quad_segs=1).buffer(1.5, quad_segs=1); plaza = shapely.union_all([q for q in parts_of(plaza) if q.area > 60]); yard = yard.difference(plaza); cobb = shapely.union_all([yard, pv, plaza]).intersection(_tow).buffer(-.3).buffer(.3) if HOME else Polygon(); yard = yard.difference(_tow) if HOME else yard
_db, _dr = [cv2.distanceTransform((~np.isin(CLS, v)).astype(np.uint8), cv2.DIST_L2, 5) / PX for v in ((2, 3, 4), (1,))]; _ym = np.zeros((RH, RW), np.uint8); paint(yard, 1, _ym); _k, _cl = cv2.connectedComponents(((_db > 1.3) & ((CLS == 1) | (_ym > 0) | (_dr < 6.5))).astype(np.uint8)); _nr = np.bincount(_cl[(CLS == 1) & (_cl > 0)], minlength=_k); ACC = _nr[_cl] > 4000        # where a car could drive to: 2.6 m clear all the way, over one footway at most
_keep = []; _shut = []
for q in parts_of(yard): m_ = np.zeros((RH, RW), np.uint8); paint(q, 1, m_) if 0 else None; x0_, z0_, x1_, z1_ = q.bounds; j0, i0 = int((x0_ - X0) * PX), int((z0_ - Z0) * PX); m_ = np.zeros((int((z1_ - z0_) * PX) + 3, int((x1_ - x0_) * PX) + 3), np.uint8); [cv2.fillPoly(m_, [np.round((np.array(c.coords) - (X0 + j0 / PX, Z0 + i0 / PX)) * PX).astype(np.int32) for c in [q.exterior, *q.interiors]], 1)]; m_ = m_[:RH - i0, :RW - j0] > 0; (_keep if q.area > 40 and (ACC[i0:i0 + m_.shape[0], j0:j0 + m_.shape[1]] & m_).sum() > .12 * m_.sum() else _shut).append(q)
yard = shapely.union_all(_keep); pv = shapely.union_all([pv, plaza, *_shut]).difference(cobb).difference(yard); log('tarmac kept for vehicles', round(yard.area), 'of', round(_y0), '| paved squares', round(plaza.area), 'closed courts', round(sum(q.area for q in _shut)), 'cobbles', round(cobb.area))
for q in bare(cobb.difference(TPIT)): flat(L_('cobbles'), tri(q), PAVE, tint=118)
for q in bare(lawn): flat(L_('grass'), tri(q), PAVE, tint=70, warm=170)
for q in bare(yard): flat(L_('road_hs'), tri(q), PAVE, tint=112)
for g, l in ((pv.intersection(stone_z), 'flags_river'), (pv.difference(stone_z), 'slabs_hs')):
    for q in bare(g): flat(L_(l), tri(q), PAVE)
for q in chunks(pond): flat(L_('road_hs'), tri(q), -.34, tint=70); BK[(min(15, max(0, int((q.centroid.x - X0) // CH))), min(16, max(0, int((q.centroid.y - Z0) // CH))), 's')].a[-3 * len(tri(q)):] = [(L_('road_hs'), 70, 128, 4)] * (3 * len(tri(q)))
for q in bare(ppath.difference(road).difference(water).difference(EREG)): flat(L_('slabs_hs'), tri(q), PAVE)
for q in bare(bed.difference(road).difference(water)): flat(L_('ballast'), tri(q), PAVE - .02)
for q in chunks(road): flat(L_('road_hs'), tri(q), ROAD)
_ld = CLIP.difference(water.buffer(.4)).difference(pond.buffer(-.3)).simplify(.4).difference(F.CLUBPIT).difference(TPIT); shapely.prepare(_ld)   # a plain layer 10 cm down, tiled out of step with the ground above, so no hairline between tiles shows the sky
for x in np.arange(X0 - 40, X1, 90):
    for z in np.arange(Z0 - 40, Z1, 90):
        for q in parts_of(_ld.intersection(sbox(x, z, x + 90.05, z + 90.05))): flat(L_('road_hs'), tri(q), ROAD - .1, tint=100)
_u = ESTR.boundary.buffer(1.8); _r = Polygon([EW(*p) for p in ((-7.65, -60), (-.12, -60), (-.12, 60), (-7.65, 60))])          # hides the jagged edge of the estate's own ground
_y = Polygon([EW(*p) for p in ((3.37, -60), (60, -60), (60, 60), (3.37, 60))])
for q in chunks(_u.difference(_r).difference(_y).intersection(ESTR)): flat(L_('slabs_hs'), tri(q), PAVE - .012)
for q in chunks(_u.intersection(_y).intersection(ESTR)): flat(L_('road_hs'), tri(q), -.03)
for q in chunks(_u.intersection(_r).intersection(ESTR)): flat(L_('road_hs'), tri(q), ROAD - .012)
for k, g in GR.items():
    for q in bare(g): flat(L_({'g': 'grass', 'p': 'court', 'y': 'rubber', 't': 'turf', 'b': 'court_b', 'c': 'slabs_hs'}[k]), tri(q), GREEN, tint=74 if k == 'g' else 104, warm=176 if k == 'g' else 128)
log('ground, new shapes', TRIS_NEW[0], 'of', len(USED)); pickle.dump(USED, open(_tc, 'wb'), 4)
# kerbs, and parapets where a road runs over water
def mitre(p, closed=False):
    """unit offsets to the left at each point of a line, stretched at corners so parallel lines keep their distance"""
    p = np.asarray(p, float); d = np.diff(p, axis=0); d /= np.maximum(np.hypot(d[:, 0], d[:, 1])[:, None], 1e-6); n = np.stack([-d[:, 1], d[:, 0]], 1); a = np.vstack([n[-1:] if closed else n[:1], n]); b = np.vstack([n, n[:1] if closed else n[-1:]]); m = a + b; k = (m * m).sum(1); return 2 * m / np.maximum(k, .9)[:, None]
def isw(x, z): return at(x, z) == 2
ELINE = ESTR.boundary.buffer(.3); ELINE = shapely.intersection(ELINE, Polygon([EW(*p) for p in ((-7.8, -50), (0, -50), (0, 60), (-7.8, 60))])); ELINE = shapely.union_all([ELINE, F.SREG.boundary.buffer(.3)]); shapely.prepare(ELINE)
for g_ in parts_of(F.SREG.union(F.ROADKM).difference(F.PIER)):          # where a plot meets the city, a low edge closes the step between the two grounds, seen from either side
    for r_ in [g_.exterior, *g_.interiors]:
        for a, b in zip(list(r_.coords), list(r_.coords)[1:]):
            n_ = max(1, math.ceil(math.dist(a, b) / 4)); P_ = [(a[0] + (b[0] - a[0]) * i / n_, a[1] + (b[1] - a[1]) * i / n_) for i in range(n_ + 1)]
            for p_, q_ in zip(P_, P_[1:]):
                if F.DROPEDGE.contains(Point((p_[0] + q_[0]) / 2, (p_[1] + q_[1]) / 2)): continue          # a dropped kerb: the petrol station's own slope meets the road
                if F.SREG.distance(Point((p_[0] + q_[0]) / 2, (p_[1] + q_[1]) / 2)) > .05: continue          # along the high street itself the road's own kerb does this
                if at((p_[0] + q_[0]) / 2, (p_[1] + q_[1]) / 2) != 1 or not F.ROADKM.buffer(.2).contains(Point(*p_)): [quad(L_('slabs_hs'), (a_[0] + ox_, ROAD - .1, a_[1] + oz_), (b_[0] + ox_, ROAD - .1, b_[1] + oz_), (b_[0] + ox_, PAVE - .002, b_[1] + oz_), (a_[0] + ox_, PAVE - .002, a_[1] + oz_), (0, 0, math.dist(p_, q_) / 3, .06), g='s', tint=96) for a_, b_, k_ in ((p_, q_, .006), (q_, p_, .006)) for ox_, oz_ in [(-(b_[1] - a_[1]) / math.dist(a_, b_) * k_, (b_[0] - a_[0]) / math.dist(a_, b_) * k_)]]
WBD = shapely.union_all([LineString(r['p']).buffer(16) for r in D['roads'] if r['b'] and r['n'] == 'Westminster Bridge']); DROPCUT = shapely.union_all([F.fpoly((q[0], q[1] - .6, q[2], q[1] + .6)) for q in F.FUEL['drops']]); parts_line = lambda g: [h for h in getattr(g, 'geoms', [g]) if h.geom_type == 'LineString']
for kerb, q0 in [(1, q) for q in parts_of(road)] + [(0, q) for q in parts_of(deck.intersection(water.buffer(4)))]:
    q0 = orient(q0, 1.)
    for r_ in [q0.exterior, *q0.interiors]:
        p = list(r_.coords)
        if kerb and r_.intersects(DROPCUT): _l = LineString(p); p = [(v[0], v[1]) for _, v in sorted({round(_l.project(Point(*v)), 4): v for v in p[:-1] + [w[:2] for h in parts_line(_l.intersection(DROPCUT)) for w in (h.coords[0], h.coords[-1])]}.items())]; p.append(p[0])          # cut where a dropped kerb starts and ends
        kt = np.asarray(p, float) - mitre(p, True) * .16
        for i_, (a, b) in enumerate(zip(p, p[1:])):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < .02: continue
            nx, nz = (b[1] - a[1]) / L, -(b[0] - a[0]) / L; mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if any(abs(a[k_] - v_) < .03 and abs(b[k_] - v_) < .03 for k_, v_ in ((0, X0), (0, X1), (1, Z0), (1, Z1))): continue          # the edge of the block is no kerb
            if ELINE.contains(Point(mx, mz)) or kerb and DROPCUT.contains(Point(mx, mz)): continue
            r = math.atan2(-(b[1] - a[1]), b[0] - a[0])
            if not kerb and not isw(mx + nx * 1.2, mz + nz * 1.2): continue
            if kerb and isw(mx + nx * 1.2, mz + nz * 1.2): continue
            if not kerb and abs((mx - TBC[0]) * math.cos(TBR) - (mz - TBC[1]) * math.sin(TBR)) < 132 and math.hypot(mx - TBC[0], mz - TBC[1]) < 140: box(L_('river_bits'), mx + nx * .2, -1.1, mz + nz * .2, L + .1, 1.35, .4, r, sw('white'), g='s', skip='b', tint=90); box(L_('river_bits'), mx + nx * .2, .25, mz + nz * .2, L + .1, .8, .12, r, sw('blue'), g='s', skip='b', tint=150); box(L_('river_bits'), mx + nx * .2, 1.05, mz + nz * .2, L + .1, .1, .3, r, sw('white'), g='s', skip='b', tint=110); solid(mx + nx * .2, mz + nz * .2, L + .1, .45, r, -7, 3); continue
            if not kerb and (BRWAY.contains(Point(mx, mz))): continue          # never a wall across the road where a bridge meets the bank
            if not kerb and PL_OPEN.intersects(LineString([a, b])): [(box(L_('pier_stone'), *(lambda m_: (m_.x + nx * .2, -1.1, m_.y + nz * .2))(s_.interpolate(.5, normalized=True)), s_.length + .1, 2.2, .45, r, (0, 0, s_.length / 2.6, .8), top=(0, 0, s_.length / 2.6, .2), g='s', skip='b'), solid(*(lambda m_: (m_.x + nx * .2, m_.y + nz * .2))(s_.interpolate(.5, normalized=True)), s_.length + .1, .45, r, -7, 3)) for s_ in parts_line(LineString([a, b]).difference(PL_OPEN)) if s_.length > .1]; continue          # open at the head of a slipway
            if not kerb and (WBD.contains(Point(mx, mz)) or BRZ.contains(Point(mx, mz))): solid(mx + nx * .2, mz + nz * .2, L + .1, .45, r, -7, 3); continue          # these bridges bring their own parapets
            if not kerb: box(L_('pier_stone'), mx + nx * .2, -1.1, mz + nz * .2, L + .1, 2.2, .45, r, (0, 0, L / 2.6, .8), top=(0, 0, L / 2.6, .2), g='s', skip='b'); solid(mx + nx * .2, mz + nz * .2, L + .1, .45, r, -7, 3); continue
            quad(L_('paint_hs'), (a[0], ROAD, a[1]), (b[0], ROAD, b[1]), (b[0], PAVE, b[1]), (a[0], PAVE, a[1]), (0, .28, L / 2, .36), g='p')          # face, seen from the road
            w = .16; quad(L_('paint_hs'), (a[0], PAVE + .008, a[1]), (b[0], PAVE + .008, b[1]), (kt[i_ + 1][0], PAVE + .008, kt[i_ + 1][1]), (kt[i_][0], PAVE + .008, kt[i_][1]), (0, .36, L / 2, .46), g='p')
for q in chunks(deck.intersection(water)): flat(L_('canopy_under'), tri(q), -1.1, up=False, tint=60)
for r in D['roads']:                                      # piers under the bridges, except where Tower Bridge has its own
    if r['b'] and r['w'] > 5 and r['n'] not in ('Tower Bridge', 'Westminster Bridge'):
        a, b = r['p'][0], r['p'][-1]; L = math.dist(a, b)
        for t in np.arange(17, L, 34) / L:
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            if water.contains(Point(x, z)) and not BRZ.contains(Point(x, z)): box(L_('pier_stone'), x, -6, z, 4, 4.95, r['w'] + 9, math.atan2(-(b[1] - a[1]), b[0] - a[0]), g='s', skip='b', fit=2.6)
shapely.prepare(EREG)
SRC_ = {'sod': (800, 1, .52, .12, 34), 'pale': (430, 1, .80, .48, 30), 'gas': (95, 1, .74, .40, 14), 'globe': (60, 1, .62, .26, 12), 'dot': (26, 1, .80, .50, 8), 'blue': (30, .26, .30, 1, 8), 'cube': (9, .30, .60, 1, 5)}
for c_ in F.cols(): solid(*c_[:7])                          # the shots' own walls, lamps and lights
SLAMP = F.lamps(); [paint(q_, 3) for q_ in F.FBLOCK]; LIGHTS += [(*F.W('F')(x, y), z, e, r_, g_, b_, 15 if z > 3 else 7) for x, y, z, e, r_, g_, b_, _ in F.FUEL['lights']]
for x, z, h, k, n in SLAMP:
    LAMPS.append((x, h, z, 'avi' if k == 'red' else k))
    if k in SRC_: LIGHTS.append((x, z, h, SRC_[k][0], *SRC_[k][1:4], SRC_[k][4]))
_mw = F.W('M'); LIGHTS.append((*_mw(9.0, 207.6), 2.7, 120, 1, .08, .05, 14)); [LIGHTS.append((*F.W(n_)(8.7, y_), 2.6, e_ * 1.6, 1, .78, .45, 9)) for n_, y_, e_ in (('K', 33, 60), ('K', 20.8, 60), ('K', 13.2, 70), ('K', 5, 30), ('K', 40, 60), ('M', 196, 90), ('M', 188, 60), ('M', 180, 40), ('M', 173, 40))]
def strip(x, z, L, w, r, uv, y=ROAD + .009):
    if MREG.distance(Point(x, z)) < min(L, 5) / 2: return
    c, s_ = math.cos(r) * L / 2, math.sin(r) * L / 2; e, f = math.sin(r) * w / 2, math.cos(r) * w / 2; quad(L_('paint_hs'), (x - c + e, y, z + s_ + f), (x + c + e, y, z - s_ + f), (x + c - e, y, z - s_ - f), (x - c - e, y, z + s_ - f), uv, g='p')
# ---------------------------------------------------------------- road markings and lamps
LG = {}
def near(x, z, d): return any((x - a) ** 2 + (z - b) ** 2 < d * d for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in LG.get((int(x // 32) + i, int(z // 32) + j), ()))
def lamp(x, z, dx, dz, kind):
    LG.setdefault((int(x // 32), int(z // 32)), []).append((x, z)); h = {'sod': 7.4, 'pale': 8.2, 'globe': 3.3, 'low': 5.0}[kind]; reach = {'sod': 1.5, 'pale': 1.7, 'globe': 0, 'low': .9}[kind]; hx, hz = x + dx * reach, z + dz * reach
    LAMPS.append((hx, h, hz, kind)); wt, c = {'sod': (800, (1, .52, .12)), 'low': (430, (1, .52, .12)), 'pale': (560, (1, .80, .50)), 'globe': (210, (1, .70, .34))}[kind]; LIGHTS.append((hx, hz, h, wt, *c, 34)); prop('lamp_' + kind, x, PAVE, z, math.atan2(dx, dz)); solid(x, z, .22, .22, 0, 0, 6)
for _x in range(-190, 191, 20):                            # lamps along Tower Bridge
    if min(abs(_x - q) for q in (-128, -41, 41, 128)) > 13: [lamp(*TBP(_x + _s * 3, _s * 7.6), 0, 1, 'globe') for _s in (-1, 1) if at(*TBP(_x + _s * 3, _s * 7.6)) == 0]
DZ = [EREG.buffer(1.5), MREG] + [Polygon(p) for p in EXTRA.get('clear', [])]
clear = lambda x, z: any(q.contains(Point(x, z)) for q in DZ)
for rd in D['roads']:
    p = rd['p']; side = R.choice((-1, 1)); acc = R.random() * 20; dash = 0; mj = rd['k'] in MAJ
    for a, b in zip(p, p[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz)
        if L < .3: continue
        tx, tz = dx / L, dz / L; nx, nz = -tz, tx; r = math.atan2(-dz, dx)
        if rd['k'] != 'service' or rd['w'] > 5:
            acc += L; gap = 27 if mj else 25
            while acc > gap:
                acc -= gap; t = max(0, L - acc) / L; cx, cz = a[0] + dx * t, a[1] + dz * t
                for sd in (side, -side):
                    o = next((q for q in np.arange(rd['w'] / 2 - .4, rd['w0'] / 2 + 2.5, .25) if at(cx + nx * q * sd, cz + nz * q * sd) != 1), rd['w'] / 2) + .45; x, z = cx + nx * o * sd, cz + nz * o * sd
                    if not free(x, z) or near(x, z, 15) or clear(x, z) or BRZ.contains(Point(x, z)) and water.buffer(2).contains(Point(x, z)): continue
                    lamp(x, z, -nx * sd, -nz * sd, ('pale' if isCity(x, z) and R.random() < .6 else 'sod') if mj or rd['w'] > 7 else 'low'); side = -side
                    if not free(x + tx * 1.4 + nx * sd * 1.7, z + tz * 1.4 + nz * sd * 1.7) or not free(x + tx * 1.4, z + tz * 1.4): pass      # keep a clear walking width
                    elif R.random() < .16 and not NARROW.contains(Point(x + tx * 1.3, z + tz * 1.3)): prop('bin', x + tx * 1.3, PAVE, z + tz * 1.3, math.atan2(-nx * sd, -nz * sd)); 
                    elif R.random() < .10: prop('cabinet', x + tx * 1.6, PAVE, z + tz * 1.6, math.atan2(-nx * sd, -nz * sd)); solid(x + tx * 1.6, z + tz * 1.6, .7, .7, 0, 0, 1.2)
                    break
for v_ in json.load(open(HERE + '/../osm/bridges_geo.json')).values():                # the bridges' own lamps stand on their parapets
    for _, _, y_, x_, z_ in v_.get('lamps', ()):
        if inb(x_, z_): LAMPS.append((x_, y_, z_, 'globe' if y_ < 5 else 'pale')); LIGHTS.append((x_, z_, y_, *((230, 1, .74, .40) if y_ < 5 else (520, 1, .80, .50)), 34)); LG.setdefault((int(x_ // 32), int(z_ // 32)), []).append((x_, z_))
RT = STRtree([LineString(r['p']) for r in D['roads']])
def road_at(x, z, mx):
    P = Point(x, z); best = None
    for i in RT.query(P.buffer(mx)):
        rd = D['roads'][i]
        for a, b in zip(rd['p'], rd['p'][1:]):
            dx, dz = b[0] - a[0], b[1] - a[1]; l2 = dx * dx + dz * dz or 1; t = min(1, max(0, ((x - a[0]) * dx + (z - a[1]) * dz) / l2)); d = math.hypot(a[0] + dx * t - x, a[1] + dz * t - z)
            if d < mx and (best is None or d < best[0]): best = (d, a[0] + dx * t, a[1] + dz * t, dx / math.sqrt(l2), dz / math.sqrt(l2), rd)
    return best
log('kerbs and lamps'); exec(open(HERE + '/city_marks.py', encoding='utf8').read())
for ci, s, x, z in ZEB:
    c = CHN[ci]; X, Z, tx, tz = on(c, s)
    for sd in (-1, 1):
        o = sd * (c['w'] / 2 + .5); a, b = X - tz * o + tx * 1.7 * sd, Z + tx * o + tz * 1.7 * sd
        if free(a, b): prop('belisha', a, PAVE, b); LAMPS.append((a, 2.75, b, 'beacon')); solid(a, b, .2, .2, 0, 0, 3)
def head(ci, s, d, red):                                   # a signal on the near left kerb, facing the traffic that has to stop
    c = CHN[ci]; x, z, tx, tz = on(c, s); o = d * (c['w'] / 2 + .5); a, b = x - tz * o, z + tx * o
    if free(a, b): fx, fz = tx * d, tz * d; prop('signal', a, PAVE, b, math.atan2(fx, fz)); LAMPS.append((a + fx * .16, 2.95 if red else 2.35, b + fz * .16, 'red' if red else 'green')); solid(a, b, .2, .2, 0, 0, 3)
for ci, s, d, thru in HEADS: head(ci, s, d, not thru)
for ci, s, x, z in MIDS: [head(ci, s + d * 3.2, d, False) for d in (-1, 1) if not (CHN[ci]['o'] and d > 0)]
# ---------------------------------------------------------------- the river: walls, railings, lamps
acc = 0; BANKR = [[], 0]
def longer(p, e=7):                                        # a bridge often ends on the map a few metres short of the bank: carry it on, so no river wall stands across the road there
    (ax, az), (bx, bz), (cx, cz), (dx, dz) = p[0], p[1], p[-2], p[-1]; l_, k_ = math.dist(p[0], p[1]) or 1, math.dist(p[-2], p[-1]) or 1; return [(ax + (ax - bx) / l_ * e, az + (az - bz) / l_ * e), *map(tuple, p[1:-1]), (dx + (dx - cx) / k_ * e, dz + (dz - cz) / k_ * e)]
_bends = Polygon() if HOME else shapely.union_all([LineString(longer(r['p'])).buffer(r['w'] / 2 + 2.4, cap_style='flat') for r in D['roads'] if r['b'] and r['w'] > 5])
_bc = shapely.union_all([bridge.buffer(.35), F.PIER.buffer(.3), FOOTD.buffer(.35), _isl, _bends, PL_OPEN]); D['banks'] = D['banks'] + [[F.W('Q')(*F.qw(s_, t_)) for s_, t_ in ((-26.4, F.QL - .32), (F.Q1 + .32, F.QL - .32), (F.Q1 + .32, F.QR))]]; [box(L_('river_stone'), *(lambda p_: (p_[0], -6, p_[1]))(F.W('Q')(*F.qw(s_ + 2, F.QR - .42))), 4.05, 5.9, .7, -math.radians(F.PL['Q'][4]) + math.radians(F.QH), (0, 0, 1.33, 1.97), g='s', skip='bt', tint=112) for s_ in np.arange(-30, F.Q1 - 1, 4)]                                  # river walls stop at a bridge, so no wall or railing crosses its footway
for ln in [list(g.coords) for l_ in D['banks'] if len(l_) > 1 for g in (lambda q: getattr(q, 'geoms', [q]))(LineString(l_).difference(_bc)) if g.geom_type == 'LineString' and len(g.coords) > 1]:
    for a, b in zip(ln, ln[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < .2: continue
        nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; wet = 1 if isw(mx + nx * 1.5, mz + nz * 1.5) else -1; r = math.atan2(-(b[1] - a[1]), b[0] - a[0]); solid(mx, mz, L + .2, .5, r, -7, 3)
        if at(mx - nx * wet, mz - nz * wet) == 1:            # a road at the bank: no wall only where it carries on over the water as a bridge
            if at(mx + nx * wet * 2, mz + nz * wet * 2) == 1: BANKR[1] += 1; continue
            BANKR[0].append((round(mx), round(mz), round(L)))
        pier = min(math.hypot(mx - TBP(sx * 41, 0)[0], mz - TBP(sx * 41, 0)[1]) for sx in (-1, 1)) < 42
        if not pier: box(L_('river_stone'), mx, -6, mz, L + .15, 6.45, .6, r, (0, 0, L / 3, 2.15), top=(0, 0, L / 3, .2), g='s', skip='b', tint=112)
        box(L_('river_bits'), mx, 1.05, mz, L + .05, .09, .09, r, sw('black')); n = max(1, round(L / 1.9))
        for i in range(n): t = (i + .5) / n; box(L_('river_bits'), a[0] + (b[0] - a[0]) * t, .45, a[1] + (b[1] - a[1]) * t, .07, .62, .07, r, sw('black'), skip='tb')
        box(L_('river_bits'), mx, .74, mz, L, .05, .04, r, sw('black'), skip='ew'); acc += L
        if acc > 22 and L > 1:
            x, z = mx - nx * wet * .9, mz - nz * wet * .9
            if free(x, z) and not near(x, z, 12): acc = 0; lamp(x, z, 0, 1, 'globe')
log('river walls beside a road: closed, left open for a bridge', BANKR)
# ---------------------------------------------------------------- railway: arches, deck, rails
for p in D['viaMass']:
    q = poly(p)
    for q in parts_of(q):
        q = orient(q, 1.)
        for ring in simplify(q):
            for a, b in zip(ring, ring[1:] + ring[:1]):
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                if L < .05: continue
                mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; nx, nz = (b[1] - a[1]) / L, -(b[0] - a[0]) / L; r = math.atan2(-(b[1] - a[1]), b[0] - a[0])
                if STN and SBODY.contains(Point(mx + nx * .8, mz + nz * .8)): continue          # the tracks run on into a station
                solid(mx, mz, L + .2, .4, r, 0, HV)
                if _isl.contains(Point(mx, mz)): tiled(L_('pier_stone'), a, b, -6, HV, tint=104); continue          # a pier of a railway bridge standing in the river: stone, no arches or brick wall
                if STOUT.buffer(4).contains(Point(mx, mz)):      # the station's walls: plain brick here, its real fronts are in station.glb
                    tiled(L_('stock'), a, b, ROAD, HV, tint=112); STEDGE.append((round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2), int(STHALL.buffer(1.5).contains(Point(mx, mz)) or STOUT.buffer(-9).contains(Point(mx, mz)))))
                else: arches(a, b, nx, nz) if L > 6 else tiled(L_('brick_alley'), a, b, ROAD, HV, tint=104); box(L_('brick_alley'), mx - nx * .15, HV, mz - nz * .15, L, .95, .3, r, (0, 0, L / 2.6, .365), top=(0, 0, L / 2.6, .115), g='s', skip='b', tint=104)
        flat(L_('ballast'), tri(q), HV); paint(q, 3)
for p in D['viaDeck']:
    for q in parts_of(poly(p)):
        q = orient(q, 1.); t = tri(q); flat(L_('ballast'), t, HV); flat(L_('canopy_under'), t, HV - 1.2, up=False, tint=54)
        for ring in simplify(q):
            for a, b in zip(ring, ring[1:] + ring[:1]):
                mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; L = math.hypot(b[0] - a[0], b[1] - a[1])
                nx, nz = (b[1] - a[1]) / (L or 1), -(b[0] - a[0]) / (L or 1); on_ = viaA.contains(Point(mx + nx * .8, mz + nz * .8))          # no parapet across the tracks where the deck joins the arches
                if L > .3: wall(L_('river_bits'), a, b, HV - 1.2, HV - .02 if on_ else HV + .9, sw('blue'), tint=100)
stn_build(); pl_build()
for r_ in D['rail']:                                       # tracks on the ground
    for a, b in zip(r_['p'], r_['p'][1:]) if not r_['v'] else ():
        L = math.dist(a, b)
        if L < .3: continue
        nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; r = math.atan2(-(b[1] - a[1]), b[0] - a[0])
        for o in (-.72, .72): box(L_('river_bits'), (a[0] + b[0]) / 2 + nx * o, PAVE - .02, (a[1] + b[1]) / 2 + nz * o, L, .15, .08, r, sw('lilac'), skip='b')
rails = [r for r in D['rail'] if r['v']]
for r_ in rails:
    for a, b in zip(r_['p'], r_['p'][1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < .3: continue
        nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; r = math.atan2(-(b[1] - a[1]), b[0] - a[0])
        for o in (-.72, .72): box(L_('river_bits'), (a[0] + b[0]) / 2 + nx * o, HV, (a[1] + b[1]) / 2 + nz * o, L, .15, .08, r, sw('lilac'), skip='b')
log('roads, river, railway', len(LAMPS), 'lamps')
# ---------------------------------------------------------------- street furniture from the map
def face(x, z, d=14): q = road_at(x, z, d); return math.atan2(q[1] - x, q[2] - z) if q else R.random() * 6
for x, z in D['trees']:
    if HOME and min(math.dist((x, z), TBP(q_, 0)) for q_ in (-41, 41)) < 42: continue          # none on the piers of Tower Bridge
    if free(x, z) and not clear(x, z) and not MKT(x, z): big = R.random(); prop('tree_a' if big < .4 else 'tree_b' if big < .75 else 'tree_c', x, PAVE, z, R.random() * 6.28, .8 + R.random() * .45); solid(x, z, .35, .35, 0, 0, 5)
for k, n, c in (('busStops', 'shelter', (3.4, 1.3, 2.6)), ('benches', 'bench', (1.8, .6, .5)), ('postBoxes', 'postbox', (.5, .5, 1.6)), ('phones', 'phonebox', (.95, .95, 2.5)), ('bins', 'bin', (.5, .5, 1.))):
    for x, z in D[k]:
        if not free(x, z) or clear(x, z): continue
        a = face(x, z); prop(n, x, PAVE, z, a); solid(x, z, c[0], c[1], a, 0, c[2])
        if n == 'shelter': LIGHTS.append((x, z, 2.3, 45, .9, .95, 1, 7))
        if n == 'phonebox': LIGHTS.append((x, z, 2.2, 14, 1, .9, .7, 5))
PLAN_ = json.loads(open(ROOT + 'js/data/rooms.js', encoding='utf8').read().split('export default', 1)[1].strip().rstrip(';')); BINS_ = 0; MOUTHS = []
for q in ROOMS: o_ = PLAN_[q[5]]; u_ = (o_['dx'] + o_['dw'] / 2) * q[3] / o_['W']; MOUTHS.append((q[0] + u_ * math.cos(q[2]), q[1] - u_ * math.sin(q[2])))
for bi, b in enumerate(SOL):          # bins and bags behind flats and shops
    if b['part'] or b['x'] or b['style'][0] not in ('flats', 'parade', 'estate'): continue
    r = random.Random(bi); c = list(b['q'].exterior.coords)
    for i in range(len(c) - 1):
        a, e = c[i], c[i + 1]; L = math.hypot(e[0] - a[0], e[1] - a[1])
        if L < 5 or r.random() > .22: continue
        nx, nz = (e[1] - a[1]) / L, -(e[0] - a[0]) / L; t = r.uniform(.2, .8); x, z = a[0] + (e[0] - a[0]) * t + nx * .75, a[1] + (e[1] - a[1]) * t + nz * .75
        if free(x, z) and free(x + nx, z + nz) and at(x + nx * 2.5, z + nz * 2.5) != 1:
            n = r.choice(['wheelie', 'wheelie2', 'eurobin', 'bags']); turn_ = r.uniform(-.2, .2)
            if any(abs(x - a_) < 2 and abs(z - b_) < 2 for a_, b_ in MOUTHS): BINS_ += 1 # never across a shop's door
            else: prop(n, x, PAVE, z, math.atan2(nx, nz) + turn_); solid(x, z, 1.2, 1.2, 0, 0, 1.1) if n != 'bags' else 0
        if r.random() < .5 and b['h'] > 4.8 and b['mh'] < 2: prop('ac', a[0] + (e[0] - a[0]) * t * .7 + nx * .02, 2.9 + r.random(), a[1] + (e[1] - a[1]) * t * .7 + nz * .02, math.atan2(nx, nz))
for p_ in GATES:                                            # a portcullis drawn up into the arch, and a lantern under it
    g_ = LineString(p_); L_g = g_.length; A_, B_ = g_.interpolate(L_g * .5 - .3), g_.interpolate(L_g * .5 + .3); r_ = math.atan2(-(B_.y - A_.y), B_.x - A_.x); nx_, nz_ = math.sin(r_), math.cos(r_)
    for i_ in range(9): o_ = (i_ - 4) * .42; box(L_('river_bits'), A_.x + nx_ * o_, 3.25 - (i_ % 2) * .08, A_.y + nz_ * o_, .09, .97, .09, r_, sw('black'))
    for y_ in (3.45, 3.85): box(L_('river_bits'), A_.x, y_, A_.y, .07, .07, 3.6, r_, sw('black'))
    LIGHTS.append((A_.x, A_.y, 3.0, 120, 1, .74, .40, 13)); [LIGHTS.append((q_.x, q_.y, 3.0, 70, 1, .74, .40, 10)) for q_ in (g_.interpolate(3), g_.interpolate(L_g - 3))]
log('bins kept off shop doors', BINS_); exec(open(HERE + '/city_commons.py', encoding='utf8').read()) if not os.environ.get('BARE') else None; exec(open(HERE + '/city_edges.py', encoding='utf8').read()); exec(open(HERE + '/city_place.py', encoding='utf8').read())
for k_, x_, y_, a_, h_ in F.FUEL['cars']: q_ = F.W('F')(x_, y_); r_ = math.radians(a_ - F.PL['F'][4]); prop(k_, q_[0], h_, q_[1], r_); solid(*q_, 1.72, 4.3, r_, 0, 1.42)      # filling up
if 1:                                                    # the finished plan, for planaudit.py. DUMP=1 stops here
    pickle.dump({k: globals()[k] for k in 'ACC cobb PLANT SOL PROPS COL CHN JUNC HEADS ZEB MIDS BAYS BUS GR road water viaA viaD deck DOORS MOUTHS ROOMS LAMPS LIGHTS lawn yard pv CLS X0 Z0 X1 Z1 PX POSTED ESTR EREG MREG RING EXITS'.split()} | dict(ROADS=D['roads']), open(HERE + ('/plan_dump.pkl' if HOME else f'/../osm/blocks/plan_{TAG}.pkl'), 'wb')); os._exit(0) if os.environ.get('DUMP') else 0
# ---------------------------------------------------------------- bridges for walkers, flyovers, statues, then everything is filed for tiles.py
exec(open(HERE + '/city_more.py', encoding='utf8').read())
pl_sweep(); exec(open(HERE + '/city_routes.py', encoding='utf8').read()); stn_people()
exec(open(HERE + '/city_out.py', encoding='utf8').read())
