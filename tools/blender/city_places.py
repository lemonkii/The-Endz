# Part of city.py: places by kind, from tools/osm/places/P_<i>_<j>.json (made by tools/osm/places.py). Read once, early; then called at each stage:
# pl_ground (what pitches are laid with), pl_tag (buildings that get their own front), pl_shore (where a slipway or a pier opens the river wall), pl_build (everything that stands up), pl_sweep (nothing scattered on top of it).
PLJ = json.load(open(f'{HERE}/../osm/places/P_{BLOCK[0]}_{BLOCK[1]}.json', encoding='utf8')) if os.path.exists(f'{HERE}/../osm/places/P_{BLOCK[0]}_{BLOCK[1]}.json') else {}
pl_ = lambda k: PLJ.get(k, []); PL_R = lambda e: random.Random(e['i'] * 7 + 1); PL_ZONE = []; PL_OPEN = Polygon(); PLF, PLR = {}, {}; PL_N = {}
def pl_poly(e): g = Polygon(e['p'], e.get('o', [])) if len(e['p']) > 2 and not e.get('l') else LineString(e['p']) if len(e['p']) > 1 else Point(e['p'][0]); return g if g.is_valid else max(parts_of(g.buffer(0)), key=lambda q: q.area, default=Polygon())
def pl_obb(g):                                             # middle, length, width, and the way the length runs
    c = list(g.minimum_rotated_rectangle.exterior.coords); a, b, d = c[0], c[1], c[2]; L, W = math.dist(a, b), math.dist(b, d)
    if L < W: a, b, L, W = b, d, W, L
    m = g.minimum_rotated_rectangle.centroid; return m.x, m.y, L, W, math.atan2(-(b[1] - a[1]), b[0] - a[0])
def pl_at(x, z, r): c, s = math.cos(r), math.sin(r); return lambda u, v: (x + u * c + v * s, z - u * s + v * c)
PB = lambda i, a=0., b=0., c=1., d=1.: ((i % 4 + a) / 4 + .003, 1 - (i // 4 + d) / 4 + .003, (i % 4 + c) / 4 - .003, 1 - (i // 4 + b) / 4 - .003)      # a square of a 4 x 4 board
PN = lambda i: (i % 2 / 2 + .003, 1 - (i // 2 + 1) / 16 + .003, i % 2 / 2 + .497, 1 - (i // 2) / 16 - .003)      # a name on a sheet of 32
PIERN = ['PUTNEY', 'GREENWICH', 'BLACKFRIARS', 'OLD SWAN', 'GROSVENOR', 'MUDLARKS', 'CHEYNE', 'CADOGAN', 'HOPE', 'BROOMHOUSE', 'LONDON BRIDGE CITY', 'BUTLERS WHARF', "ST KATHARINE'S", 'TOWER BRIDGE WHARF', 'CANARY WHARF', 'LAMBETH', 'CHELSEA HARBOUR', 'BATTERSEA POWER STATION', 'MILLBANK MILLENNIUM', 'GREENLAND', 'MASTHOUSE TERRACE', 'NORTH GREENWICH', 'BLACKWALL', 'WANDSWORTH RIVERSIDE QUARTER', 'CHERRY GARDEN', 'WAPPING', 'EMBANKMENT', 'LONDON EYE - WATERLOO', 'FESTIVAL', 'TEMPLE', 'BANKSIDE']
def pl_two(layer, a, b, y0, y1, uv, **k): wall(layer, a, b, y0, y1, uv, lap=False, **k); wall(layer, b, a, y0, y1, uv, lap=False, **k)
# ---------------------------------------------------------------- ground
def pl_surface(e, g):
    s, f, A = e.get('s', ''), e.get('f', ''), g.area; r = PL_R(e).random()
    if any(w in s for w in ('bowls', 'croquet', 'cricket', 'golf', 'baseball', 'softball')) and 'net' not in s: return 'g'
    if f in ('grass', 'ground', 'dirt', 'sand') or not f and (A > 2600 and s != 'tennis' or 'rugby' in s): return 'g'
    if 'artificial' in f or 'astro' in f or 'hockey' in s or 'soccer' in s and 'basket' not in s: return 't'
    if s in ('skateboard', 'bmx'): return 'c'
    return 'y' if f in ('tartan', 'rubber', 'clay') else 'p' if r < .5 else 'b' if r < .82 else 'y'
def pl_ground(green):
    L = [(g.area, pl_surface(e, g), g) for e in pl_('pitch') for g in [pl_poly(e)]] + [(g.area, 'y', g) for e in pl_('track') for g in [pl_poly(e)]]
    if not L: return green
    L.sort(key=lambda t: t[0]); Z = shapely.union_all([g for *_, g in L]); shapely.prepare(Z); o = [(k, g.difference(Z) if g.intersects(Z) else g) for k, g in green]; done = []
    T = STRtree([g for *_, g in L])
    for i, (A, k, g) in enumerate(L): q = g.difference(shapely.union_all([L[j][2] for j in T.query(g) if j < i])); o += [(k, p) for p in parts_of(q)]
    return o
# ---------------------------------------------------------------- buildings
def pl_tag():
    if not SOL: return
    T = STRtree([b['q'] for b in SOL]); drop = set(); seen = set()
    for e in pl_('boat') + pl_('church'):
        g = pl_poly(e); c = g.representative_point(); n_ = 'boat' if e in pl_('boat') else 'church'
        for j in T.query(g):
            b = SOL[j]
            if b['c'] == 'roof' or b['q'].intersection(g).area < .55 * b['q'].area or b['mh'] > 1 or b.get('x') or b['h'] > 30 and n_ == 'church': continue
            b['c'] = 'ware'; b['sty'] = (n_, 'lit_ware'); b['pl'] = e; PL_N[n_] = PL_N.get(n_, 0) + 1
            if n_ == 'boat': b['h'] = 8.2 if b['q'].area > 130 else 6.9; x, z, L, W, r = pl_obb(b['q']); b['roof'] = (x, z, L, W, r) if b['q'].area > .86 * L * W and W < 16 else None
            else: b['h'] = min(14., max(7.5, b['h'] if e.get('h') is None else e['h'] * .5)) if b['q'].area > 160 else min(b['h'], 8.); b['roof'] = None
    for b in sorted(SOL, key=lambda b: -b['q'].area):    # the biggest piece of a church has the roof and the tower
        if b.get('pl') and b['sty'][0] == 'church': i = b['pl']['i']; b['main'] = i not in seen; seen.add(i)
    for e in pl_('band') + pl_('gas'):
        g = pl_poly(e)
        for j in T.query(g):
            if SOL[j]['q'].intersection(g).area > .6 * SOL[j]['q'].area and SOL[j]['h'] < 30: drop.add(j)
    if drop: SOL[:] = [b for i, b in enumerate(SOL) if i not in drop]
    log('places: buildings with a front of their own', PL_N, 'cleared for bandstands and gasholders', len(drop))
def pl_boathouse(b, a, c, y0, y1, front, maj, free_, r):
    L = math.dist(a, c); e = b['pl']; R_ = PL_R(e); T_ = L_('lit_boathouse'); ox, oz = (c[1] - a[1]) / L, -(c[0] - a[0]) / L; m = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2); k = dict(tint=b['tint'], warm=b['warm'])
    if not free_ or y0 > 1: tiled(L_('stock'), a, c, y0, y1, **k); return
    big = front or any(at(m[0] + ox * d, m[1] + oz * d) == 2 for d in (6, 10, 14, 18, 24, 30))
    if not big or L < 4.2: bays(a, c, y0, y1, 'lit_ware', 0, 1, 7.5, **k) if L > 5 else tiled(L_('stock'), a, c, y0, y1, **k); return
    g = 3.7; n = max(1, round(L / 4.)); lv = R_.randrange(4); P = lambda t, d=0.: (a[0] + (c[0] - a[0]) * t / L + ox * d, a[1] + (c[1] - a[1]) * t / L + oz * d); op = {R_.randrange(n)} | {i for i in range(n) if R_.random() < .3}; w = L / n; r_ = math.atan2(-(c[1] - a[1]), c[0] - a[0]); D_ = 5.
    for i in range(n):
        p, q = P(i * w), P((i + 1) * w)
        if i in op and b['q'].buffer(-.2).contains(Polygon([P(i * w + .4, -.4), P((i + 1) * w - .4, -.4), P((i + 1) * w - .4, -D_), P(i * w + .4, -D_)])):      # doors folded back: racks of boats, and a light on
            p0, p1, q0, q1 = P(i * w + .3), P(i * w + .3, -D_), P((i + 1) * w - .3), P((i + 1) * w - .3, -D_); f = dict(lap=False, flag=8)
            wall(T_, p1, q1, y0, g - .3, PB(4), **f); wall(T_, p0, p1, y0, g - .3, PB(5), **f); wall(T_, q1, q0, y0, g - .3, PB(5), **f); [quad(L_('slabs_hs'), (q0[0], PAVE + .01, q0[1]), (q1[0], PAVE + .01, q1[1]), (p1[0], PAVE + .01, p1[1]), (p0[0], PAVE + .01, p0[1]), (0, 0, w / 3, D_ / 3), flag=8), quad(L_('canopy_under'), (p0[0], g - .3, p0[1]), (p1[0], g - .3, p1[1]), (q1[0], g - .3, q1[1]), (q0[0], g - .3, q0[1]), (0, 0, .5, .8), flag=8, tint=80)]
            wall(L_('stock'), p, p0, y0, g, (0, 0, .08, .9), lap=False, **k); wall(L_('stock'), q0, q, y0, g, (0, 0, .08, .9), lap=False, **k); wall(L_('stock'), p0, q0, g - .3, g, (0, .85, w / 4, .92), lap=False, **k)
            for s_, h_ in ((p0, -1), (q0, 1)): x, z = s_[0] + ox * .85, s_[1] + oz * .85; box(T_, x, ROAD, z, 1.7, g - .3 - ROAD, .1, r_ + math.pi / 2 + h_ * .16, PB(lv), skip='b', g='s')      # a leaf either side
            LIGHTS.append((*P((i + .5) * w, 1.2), 2.6, 300, 1, .82, .5, 14)); x, z = P((i + .5) * w, -.5); solid(x, z, w, .3, r_, 0, 3)
        else: wall(T_, p, q, y0, g, PB(lv), lap=False, **k)
    if y1 - g < 1.2: tiled(L_('stock'), a, c, g, y1, **k); return
    h = min(3.6, y1 - g); [wall(T_, P(i * w), P((i + 1) * w), g, g + h, PB((6, 11, 7, 6)[R_.randrange(4)]), lap=False, **k) for i in range(n)]
    if y1 > g + h + .02: tiled(L_('stock'), a, c, g + h, y1, **k)
    if L > 7 and front is not None:                         # the balcony, where the drinking is done: boards, posts, white rail, name, flag
        x, z = P(L / 2, .75); box(L_('deck'), x, g - .16, z, L - .5, .16, 1.5, r_, (0, 0, L / 3, .05), top=(0, 0, L / 3, .5), g='s'); pl_two(L_('cut_mesh'), P(.3, 1.45), P(L - .3, 1.45), g, g + 1.05, (0, .003, L / 5, .247), g='c', tint=220); box(L_('river_bits'), *(P(L / 2, 1.45)[0], g + 1.02, P(L / 2, 1.45)[1]), L - .5, .07, .09, r_, sw('white'))
        for t in np.linspace(.6, L - .6, max(2, round(L / 4)) + 1): x, z = P(t, 1.35); box(L_('river_bits'), x, ROAD, z, .14, g - ROAD - .1, .14, r_, sw('white'), skip='tb'); solid(x, z, .2, .2, r_, 0, 3)
        i = e['i'] % 16; ln = min(7., L * .7); st_sign(P(L / 2, .1), r_, y1 - .95 if y1 - g > 4.6 else g + 2.75, ln, PN(i), L_('lit_boat_names'), two=False, h=ln / 8, flag=3)
        x, z = P(L - .8, 1.2); box(L_('river_bits'), x, y1 - .3, z, .07, 4.6, .07, 0, sw('white'), skip='b'); pl_two(T_, (x, z), (x + math.cos(e['i']) * 1.7, z + math.sin(e['i']) * 1.7), y1 + 3., y1 + 4.2, PB(13), g='d')
        x, z = P(1.2, .12); wall(T_, P(.4, .06), P(1.9, .06), g + .6, g + 2.1, PB(8), lap=False, **k); i = 16 + e['i'] % 8; st_sign(P(L * .5, .12), r_, g - 1.02 if n not in op else g - .95, 2.6, PN(i), L_('lit_boat_names'), two=False, h=.325, flag=3) if len(op) < n else None
PLF['boat'] = pl_boathouse
def pl_roof(b, P_, H, rise, L, W, layer='slates', o=.3):  # a pitched roof: P_(u, v) the plan, u along the ridge
    P3 = lambda u, v, y: (P_(u, v)[0], y, P_(u, v)[1]); ts = SH[layer]['w']; sl = math.hypot(W / 2, rise) / ts; k = dict(tint=b['tint']); lay = L_(layer)
    quad(lay, P3(-L / 2 - o, W / 2 + o, H), P3(L / 2 + o, W / 2 + o, H), P3(L / 2 + o, 0, H + rise), P3(-L / 2 - o, 0, H + rise), (0, 0, L / ts, sl), **k); quad(lay, P3(L / 2 + o, -W / 2 - o, H), P3(-L / 2 - o, -W / 2 - o, H), P3(-L / 2 - o, 0, H + rise), P3(L / 2 + o, 0, H + rise), (0, 0, L / ts, sl), **k)
    quad(lay, P3(L / 2 + o, W / 2 + o, H - .1), P3(-L / 2 - o, W / 2 + o, H - .1), P3(-L / 2 - o, 0, H + rise - .1), P3(L / 2 + o, 0, H + rise - .1), (0, 0, 1, 1), tint=60); quad(lay, P3(-L / 2 - o, -W / 2 - o, H - .1), P3(L / 2 + o, -W / 2 - o, H - .1), P3(L / 2 + o, 0, H + rise - .1), P3(-L / 2 - o, 0, H + rise - .1), (0, 0, 1, 1), tint=60)
# ---------------------------------------------------------------- the water's edge
PL_SLIP, PL_PIER = [], []; PL_HOME = [pl_poly(e) for e in pl_("home")]; PL_HOME = [g for g in PL_HOME if g.geom_type == "Polygon"]
def pl_shore():
    """works out every slope down to the water: (region, where it meets the land, height at the land, how steep, lowest, kind)"""
    global PL_OPEN
    if water.is_empty: return
    wb = water.boundary; op = []
    for e in pl_('slip'):
        g = pl_poly(e)
        if g.distance(water) > 4: continue
        if e.get('l'):
            k = g.intersection(wb); x = [p for p in ([k] if k.geom_type == 'Point' else getattr(k, 'geoms', [])) if p.geom_type == 'Point']; c = list(g.coords)
            if not x: x = [shapely.shortest_line(g, wb).interpolate(1, normalized=True)]
            land = Point(c[0]) if not water.contains(Point(c[0])) else Point(c[-1]); far = Point(c[-1]) if land.equals(Point(c[0])) else Point(c[0]); p = min(x, key=lambda q: q.distance(land)); d = st_unit(far.x - p.x, far.y - p.y) if far.distance(p) > 2 else (0, 0)
            t = min(((math.cos(k), math.sin(k)) for k in np.arange(0, 6.28, .2)), key=lambda u: (0 if all(isw_(p.x + u[0] * s, p.y + u[1] * s) for s in (4, 10, 16, 23)) else 9) - (u[0] * d[0] + u[1] * d[1])); reg = LineString([(p.x - t[0] * 1.5, p.y - t[1] * 1.5), (p.x + t[0] * 25, p.y + t[1] * 25)]).buffer(3.2, cap_style='flat').intersection(water); con = wb.intersection(Point(p.x, p.y).buffer(4.2)); con = LineString([(p.x - t[1] * 4, p.y + t[0] * 4), (p.x + t[1] * 4, p.y - t[0] * 4)])
        else: con = wb.intersection(g.buffer(1.5)); reg = con.buffer(23).intersection(water).intersection(g.buffer(13)) if con.length > 5 else Polygon()
        reg = max(parts_of(reg), key=lambda q: q.area, default=Polygon())
        if reg.area < 25: continue
        reg = reg.simplify(.2); PL_SLIP.append((reg, con, PAVE, .205, -4.7, e)); op.append(wb.intersection(reg.buffer(.6)).buffer(.9) if not e.get('l') else con.buffer(.7).intersection(wb.buffer(1.2)))
    q = [pl_poly(e).buffer(max(1.0, (e.get('w') or 2.) / 2), cap_style='square') if e.get('l') else pl_poly(e) for e in pl_('pier')]; slip = shapely.union_all([s[0] for s in PL_SLIP]) if PL_SLIP else Polygon(); U = shapely.union_all([g.buffer(.15) for g in q if not g.is_empty]).intersection(water).difference(shapely.union_all([deck.buffer(1), slip])) if q else Polygon()
    for g in parts_of(U.buffer(-.15)):
        if g.area < 7: continue
        g = g.simplify(.25); own = [e for e, h in zip(pl_('pier'), q) if h.distance(g) < .5]; con = wb.intersection(g.buffer(1.7)); nm = next((e['n'] for e in own if e.get('n')), ''); con = max((getattr(con, 'geoms', [con])), key=lambda l: l.length, default=con)
        if con.is_empty or con.length < .5: PL_PIER.append([g, None, None, None, nm]); continue
        if con.length <= 11 and math.sqrt(g.area) > 4: j = con.buffer(1.9, cap_style='flat').intersection(water).intersection(g.buffer(1.9)); G_ = max(parts_of(shapely.union_all([g, j]).buffer(.1).buffer(-.1)), key=lambda t: t.area); PL_PIER.append([G_, con, G_, None, nm]); op.append(con.buffer(.7)); continue
        l = con if con.geom_type == 'LineString' else None; L0 = 13.5                 # it lies along the quay: a flight of steps down beside the wall
        if l is None or l.length < L0 + 2: PL_PIER.append([g, None, None, None, nm]); continue
        u0 = max(0, l.length / 2 - L0 / 2); s = shapely.ops.substring(l, u0, u0 + L0); st = s.buffer(1.7, cap_style='flat').intersection(water); st = max(parts_of(st), key=lambda t: t.area, default=Polygon()); p0 = Point(s.coords[0]); p1 = s.interpolate(2.)
        if st.area < 12: PL_PIER.append([g, None, None, None, nm]); continue
        PL_PIER.append([g.difference(st), None, st, p0, nm]); op.append(shapely.ops.substring(l, max(0, u0 - .2), u0 + 1.5).buffer(.8))
    PL_OPEN = shapely.union_all(op) if op else Polygon(); shapely.prepare(PL_OPEN); log('places: slipways', len(PL_SLIP), [tuple(round(v) for v in s[1].centroid.coords[0]) for s in PL_SLIP], 'piers', len(PL_PIER), 'you can walk down to', [tuple(round(v) for v in (p[1] or p[3]).centroid.coords[0]) for p in PL_PIER if p[2] is not None])
def isw_(x, z): return at(x, z) == 2
def pl_ramp(reg, con, y0, sl, ylo, draw, ang=0.):
    """a slope for walking on: steps of 17 cm to the physics, one smooth face to the eye. draw(polygon, height function)"""
    st = .17 / sl; n = math.ceil((y0 - ylo) / .17); prev = Polygon(); B_ = [con.buffer(st * (k + 1), quad_segs=5) for k in range(n)]
    for k in range(n):
        band = reg.intersection(B_[k]).difference(prev); prev = B_[k]
        if band.area > .02: st_cover(band.buffer(.06).intersection(reg), y0 - k * .17 - 1.6, y0 - k * .17, ang, .3, 30.)
    rest = reg.difference(prev)
    if rest.area > .3: st_cover(rest, ylo - 1.6, ylo, ang, .3, 30.)
    yf = lambda x, z: max(ylo, y0 - sl * con.distance(Point(x, z))); prev = Polygon()
    for k in range(0, n, 6): b = B_[min(n - 1, k + 5)]; [draw(q, yf) for q in parts_of(reg.intersection(b).difference(prev)) if q.area > .02]; prev = b
    [draw(q, yf) for q in parts_of(rest) if q.area > .02]; return yf
def pl_skirt(reg, yf, y_, layer, keep, th=None, **k):    # the sides of a slope or a deck, down to y_
    for a, b, L, nx, nz in st_ring_edges(reg):
        n = max(1, math.ceil(L / 3))
        for p, q in st_cut_edge(a, b, L, n):
            if not keep((p[0] + q[0]) / 2 + nx * .5, (p[1] + q[1]) / 2 + nz * .5): continue
            h0, h1 = yf(*p), yf(*q); l = L / n / SH[ORDER[layer]]['w']; b0, b1 = (y_, y_) if th is None else (h0 - th, h1 - th); quad(layer, (q[0], b1, q[1]), (p[0], b0, p[1]), (p[0], h0, p[1]), (q[0], h1, q[1]), (0, 0, l, (h0 - b0) / SH[ORDER[layer]]['w']), **k)
def pl_shell(x, z, y, r, L=17., col=0, up=True, roll=0.):  # a racing shell, right way up or upside down
    P = pl_at(x, z, r); T_ = L_('lit_boathouse'); S_ = [(-.5, .02), (-.36, .2), (-.14, .29), (.14, .29), (.36, .2), (.5, .02)]; h = .34; uv = lambda k: PB(9, k / 5, (.3, .62, .0)[col % 3], k / 5 + .2, (.58, .96, .2)[col % 3])
    for k in range(5):
        (u0, w0), (u1, w1) = S_[k], S_[k + 1]; u0 *= L; u1 *= L; e0, e1 = y + (h if up else 0), y + (h if up else 0); b_ = y if up else y + h; q = lambda u, v, Y: (P(u, v)[0], Y, P(u, v)[1])
        for sd in (1, -1): A, B_, C_, D__ = q(u0, sd * w0, e0), q(u1, sd * w1, e1), q(u1, 0, b_), q(u0, 0, b_); f = (A, B_, C_, D__) if (sd > 0) != up else (B_, A, D__, C_); quad(T_, *f, uv(k), g='d')
        if up: quad(T_, q(u0, w0, e0 - .05), q(u1, w1, e1 - .05), q(u1, -w1, e1 - .05), q(u0, -w0, e0 - .05), PB(15), g='d', tint=70)
def pl_dinghy(x, z, y, r, col=0, L=4.4):
    P = pl_at(x, z, r); T_ = L_('lit_boathouse'); S_ = [(-.5, .5), (-.1, .72), (.25, .6), (.5, .05)]; h = .5; q = lambda u, v, Y: (P(u, v)[0], Y, P(u, v)[1])
    for k in range(3):
        (u0, w0), (u1, w1) = S_[k], S_[k + 1]; u0 *= L; u1 *= L
        for sd in (1, -1): f = (q(u0, sd * w0 * .6, y), q(u1, sd * w1 * .6, y), q(u1, sd * w1, y + h), q(u0, sd * w0, y + h)); f = f if sd > 0 else (f[1], f[0], f[3], f[2]); quad(T_, *f, PB((0, 1, 2, 10)[col % 4], 0, .7, 1, .95), g='d'); quad(T_, *(f[1], f[0], f[3], f[2]), PB(15), g='d', tint=80)
        quad(T_, q(u0, w0 * .8, y + .12), q(u1, w1 * .8, y + .12), q(u1, -w1 * .8, y + .12), q(u0, -w0 * .8, y + .12), PB(15), g='d', tint=90)
    (a, b) = (q(-L / 2, .5, y), q(-L / 2, -.5, y)); quad(T_, b, a, (a[0], y + h, a[2]), (b[0], y + h, b[2]), PB(15), g='d'); [box(T_, *(P(u, 0)[0], y + .3, P(u, 0)[1]), .28, .05, 1.2, r, PB(15)) for u in (-.9, .5)]
def pl_river():
    """slipways, piers, boats"""
    for reg, con, y0, sl, ylo, e in PL_SLIP:
        W_ = SH['cobbles']['w']; R_ = PL_R(e); x, z, L, W, r = pl_obb(reg)
        draw = lambda q, yf: st_slope(L_('cobbles'), tri(q), yf, lambda a, b: (a / W_, b / W_), tint=int(170 if yf(*q.representative_point().coords[0]) > -2.6 else 104), warm=150 if yf(*q.representative_point().coords[0]) > -2.6 else 104, flag=5)
        yf = pl_ramp(reg, con, y0, sl, ylo, draw, r); pl_skirt(reg, yf, -6, L_('pier_stone'), lambda a, b: isw_(a, b) and Point(a, b).distance(con) > .8, tint=96)
        for a, b, l_, nx, nz in st_ring_edges(reg):        # a post at each corner of the foot, green with weed
            if yf(*a) < -3.4 and l_ > 3 and isw_(a[0] + nx, a[1] + nz): box(L_('lit_boathouse'), a[0], -6, a[1], .3, 4.4, .3, r, PB(15), tint=70); solid(*a, .3, .3, r, -6, -1.6)
        n = max(1, int(con.length / 26))
        for k in range(n):                                  # boats at the water's edge, and shells on trestles at the top
            p = con.interpolate((k + .5) / n, normalized=True); d = st_unit(reg.centroid.x - p.x, reg.centroid.y - p.y) if con.length < 30 else min(((math.cos(t), math.sin(t)) for t in np.arange(0, 6.28, .1)), key=lambda t: -con.distance(Point(p.x + t[0] * 12, p.y + t[1] * 12)) if reg.contains(Point(p.x + t[0] * 12, p.y + t[1] * 12)) else 99)
            t = (-d[1], d[0]); rt = math.atan2(-t[1], t[0]); u = 13.5 + R_.random() * 3; w = R_.uniform(-3, 3); c = (p.x + d[0] * u + t[0] * w, p.y + d[1] * u + t[1] * w)
            if reg.buffer(-.4).contains(Point(c)): y = yf(*c); pl_dinghy(*c, y + .02, rt + .3, k); solid(*c, 4.2, 1.3, rt + .3, y - .4, y + .5)
            c = (p.x + d[0] * 18.6 + t[0] * (w + 7), p.y + d[1] * 18.6 + t[1] * (w + 7))
            if reg.contains(Point(c)) and k % 2 == 0: pl_shell(*c, -4.2, rt, 17., k)
    for s in parts_line(water.boundary.intersection(PL_OPEN)) if not PL_OPEN.is_empty else []:      # the river wall carries on under the head of the slope, out of sight
        for a, b in zip(list(s.coords), list(s.coords)[1:]):
            if math.dist(a, b) > .05: box(L_("river_stone"), (a[0] + b[0]) / 2, -6, (a[1] + b[1]) / 2, math.dist(a, b) + .15, 5.9, .6, math.atan2(-(b[1] - a[1]), b[0] - a[0]), (0, 0, math.dist(a, b) / 3, 1.96), top=(0, 0, math.dist(a, b) / 3, .2), g='s', skip='b', tint=112)
    W_ = SH['deck']['w']; ST = L_('wall_grey')
    for g, con, reg, p0, nm in PL_PIER:
        R_ = random.Random(int(g.area * 10)); low = -3.45; big = bool(nm) or g.area > 260; lay = L_('deck'); draw = lambda q, yf: st_slope(lay, tri(q), yf, lambda a, b: (a / W_, b / W_), tint=118, flag=0); x, z, L, W, r = pl_obb(g)
        if con is not None: sl = min(.27, max(.09, (PAVE - low) / (.72 * max(con.distance(Point(c)) for c in g.exterior.coords)))); yf = pl_ramp(reg, con, PAVE, sl, low, draw, r); fl = g
        else:
            yf = lambda a, b: low; fl = g
            for q in parts_of(g): draw(q, yf); st_cover(q, low - 1.2, low, r, .3, 40.)
            if reg is not None: yf2 = pl_ramp(reg, p0, PAVE, .27, low, draw, pl_obb(reg)[4]); pl_skirt(reg, yf2, -6, L_('pier_stone'), lambda a, b: isw_(a, b) and not g.buffer(.4).contains(Point(a, b)), tint=100)
        pl_skirt(fl, yf, -5.4, ST, lambda a, b: isw_(a, b) and (reg is None or con is not None or reg.distance(Point(a, b)) > .3), th=.8, tint=70)
        for a, b, L_e, nx, nz in st_ring_edges(fl):        # rails on the way down and round a public pier; bare edges with rings where boats tie up
            for p, q in st_cut_edge(a, b, L_e, max(1, math.ceil(L_e / 2.6))):
                m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); h0, h1 = yf(*p), yf(*q); l = math.dist(p, q)
                if con is not None and con.distance(Point(m)) < 1.1 or not isw_(m[0] + nx * .8, m[1] + nz * .8) or reg is not None and con is None and reg.distance(Point(m)) < 1.: continue
                if min(h0, h1) > low + .05 or big and (nx * math.cos(1.1) + nz * math.sin(1.1) < .82 or L_e < 7):
                    i, j = (p[0] - nx * .1, p[1] - nz * .1), (q[0] - nx * .1, q[1] - nz * .1); M_ = L_('cut_mesh'); uv = (0, .003, l / 5, .247)
                    for A, B_, hA, hB in ((i, j, h0, h1), (j, i, h1, h0)): quad(M_, (B_[0], hB, B_[1]), (A[0], hA, A[1]), (A[0], hA + 1.1, A[1]), (B_[0], hB + 1.1, B_[1]), uv, g='c', tint=190)
                    solid((i[0] + j[0]) / 2, (i[1] + j[1]) / 2, l + .05, .12, math.atan2(-(q[1] - p[1]), q[0] - p[0]), min(h0, h1) - .3, max(h0, h1) + 1.1)
                elif R_.random() < .2: box(L_('river_bits'), m[0] - nx * .35, low, m[1] - nz * .35, .22, .34, .22, r, sw('dark')); 
        flat_ = g if con is None else g.difference(con.buffer((PAVE - low) / sl + 1)); f = max(parts_of(flat_), key=lambda t: t.area, default=Polygon())
        for q in parts_of(flat_)[:6]:                      # piles that hold it as the tide goes up and down, and boats alongside
            X, Z, l, w, rr = pl_obb(q); P = pl_at(X, Z, rr)
            for u in np.arange(-l / 2 + 1.5, l / 2, 17):
                for sd in (1, -1):
                    c = P(u, sd * (w / 2 + .45))
                    if isw_(*c) and not g.contains(Point(c)): box(L_('river_bits'), c[0], -7, c[1], .46, 9.2 if big else 6., .46, rr, sw('char'), g='s', skip='b'); box(L_('river_bits'), c[0], 2.2 if big else -1., c[1], .5, .2, .5, rr, sw('white'), skip='b'); solid(*c, .5, .5, rr, -7, 2); break
            if not nm:
                for u in np.arange(-l / 2 + 4, l / 2 - 3, 6.5):
                    c = P(u, (w / 2 + 1.) * (1 if R_.random() < .5 else -1))
                    if R_.random() < .5 and isw_(*c) and Point(c).distance(water.boundary) > 1.6 and Point(c).distance(g) > .7 and not any(h.distance(Point(c)) < 2 for h in PL_HOME): pl_dinghy(*c, -4.32, rr + (math.pi if R_.random() < .5 else 0), R_.randrange(4)) if R_.random() < .7 else pl_shell(*c, -4.25, rr, 9., R_.randrange(3))
        if big and f.area > 60:                            # a waiting room, a sign, lamps
            X, Z, l, w, rr = pl_obb(f); P = pl_at(X, Z, rr); s_ = min(8., l * .3); w_ = min(2.6, w * .45); T_ = L_('lit_boathouse')
            if w > 3.4 and l > 14:
                for a, b in ((P(-s_ / 2, w_ / 2), P(s_ / 2, w_ / 2)), (P(s_ / 2, w_ / 2), P(s_ / 2, -w_ / 2)), (P(s_ / 2, -w_ / 2), P(-s_ / 2, -w_ / 2)), (P(-s_ / 2, -w_ / 2), P(-s_ / 2, w_ / 2))):
                    n = max(1, round(math.dist(a, b) / 2.6))
                    for i, (p, q) in enumerate(st_cut_edge(a, b, 1, n)): wall(T_, *((p, q) if Polygon([P(0, 0), p, q]).exterior.is_ccw else (q, p)), low, low + 2.6, PB(6 if i % 3 else 7, .06, .1, .94, .98), lap=False, flag=3)
                box(ST, *(P(0, 0)[0], low + 2.6, P(0, 0)[1]), s_ + .8, .18, w_ + .8, rr, g='s'); solid(*P(0, 0), s_, w_, rr, low - .1, low + 2.8)
            for u in (-l * .36, l * .36): c = P(u, 0); box(L_('river_bits'), c[0], low, c[1], .1, 3.4, .1, rr, sw('char'), skip='b'); box(L_('glow_globe'), c[0], low + 3.3, c[1], .4, .46, .4, rr); LIGHTS.append((*c, .2, 420, 1, .74, .42, 24)); solid(*c, .2, .2, rr, low - .1, low + 3.4)
        if nm and con is not None:                         # a name arch over the way down
            p = con.interpolate(.5, normalized=True); c = min(((math.cos(t), math.sin(t)) for t in np.arange(0, 6.28, .1)), key=lambda t: -con.distance(Point(p.x + t[0] * 5, p.y + t[1] * 5)) if reg.contains(Point(p.x + t[0] * 5, p.y + t[1] * 5)) else 99); k_ = nm.upper().replace(' PIER', '').replace('’', "'"); i = PIERN.index(k_) if k_ in PIERN else 31; w = max(3.2, min(6., con.length)); rr = math.atan2(c[0], c[1]); q = (p.x - c[0] * .7, p.y - c[1] * .7)
            for sd in (-1, 1): v = (q[0] + c[1] * sd * (w / 2 + .1), q[1] - c[0] * sd * (w / 2 + .1)); box(L_('river_bits'), v[0], ROAD, v[1], .18, 3.4, .18, rr, sw('blue'), skip='b'); solid(*v, .2, .2, rr, 0, 3.3)
            st_sign(q, rr, 2.75, w, PN(i), L_('lit_pier_names'), h=min(.75, w / 8), flag=3)
    for g in PL_HOME:                                      # houseboats
        x, z, L, W, r = pl_obb(g); R_ = random.Random(int(x)); W = min(W, 6.); L = min(L, 40.); P = pl_at(x, z, r); T_ = L_('lit_boathouse')
        if not isw_(x, z): continue
        c = R_.choice(('char', 'dark', 'blue', 'redwood')); u = L * .36; pts = [P(-L / 2, W / 2), P(u, W / 2), P(L / 2, 0), P(u, -W / 2), P(-L / 2, -W / 2)]
        for a, b in zip(pts, pts[1:] + pts[:1]): wall(L_('river_bits'), a, b, -4.9, -3.4, sw(c), lap=False, g='s') if Polygon([(x, z), a, b]).exterior.is_ccw else wall(L_('river_bits'), b, a, -4.9, -3.4, sw(c), lap=False, g='s')
        flat(L_('deck'), tri(Polygon(pts)), -3.42, tint=96); l2, w2 = L * .68, W - 1.1; P2 = pl_at(*P(-L * .1, 0), r); H_ = 2.1 if W < 3.6 else 2.7; q = [P2(-l2 / 2, w2 / 2), P2(l2 / 2, w2 / 2), P2(l2 / 2, -w2 / 2), P2(-l2 / 2, -w2 / 2)]
        for a, b in zip(q, q[1:] + q[:1]):
            a, b = (a, b) if Polygon([(x, z), a, b]).exterior.is_ccw or Polygon([P2(0, 0), a, b]).exterior.is_ccw else (b, a); n = max(1, round(math.dist(a, b) / 2.6)); [wall(T_, i, j, -3.42, -3.42 + H_, PB(R_.choice((6, 7, 7, 11, 10)), .04, .08, .96, .98), lap=False, g='s', flag=3) for i, j in st_cut_edge(a, b, 1, n)]
        box(L_('river_bits'), *(P2(0, 0)[0], -3.42 + H_, P2(0, 0)[1]), l2 + .3, .14, w2 + .3, r, sw(R_.choice(('stone', 'milk', 'blue', 'char'))), g='s'); c = P2(l2 * .3, 0); box(L_('river_bits'), c[0], -3.3 + H_, c[1], .2, .8, .2, r, sw('dark'), skip='b'); solid(x, z, L * .86, W, r, -5, -3.42 + H_)
