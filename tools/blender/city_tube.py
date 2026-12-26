# Part of city.py: where each Tube station's stairs go down. Real entrances (tools/osm/fetch_tube.py), then the nearest bit of paving with room for them.
# Plan of a stair kiosk, in its own axes: u down the stairs, v across. It fills u -.3..8.6, v -1.95..1.95; the hole in the ground is u 0..7.4, v -1.45..1.45
TSITE = dict(BNK=('Bank', [(-736, -803), (-704, -780), (-667, -800), (-785, -768), (-722, -815)]), CST=('Cannon Street', [(-839, -569), (-822, -571)]), MON=('Monument', [(-555, -492), (-519, -468), (-565, -526)]), LBG=('London Bridge', [(-464.5, 200)]),
    BMY=('Bermondsey', [(975, 925), (975, 890)]), TWH=('Tower Hill', [(133, -423), (146, -400)]), ALE=('Aldgate East', [(442, -1008), (465, -981)]), ALD=('Aldgate', [(206, -873), (193, -890)]))
if not HOME:                                               # every Underground station in this block, at its real doors
    TSITE = {}; _en = [(q['x'], q['z']) for q in D['stations'] if q['k'] == 'subway_entrance']
    for q in D['stations']:
        if q['k'] != 'station' or not inb(q['x'], q['z'], -6) or not ('Underground' in q['net'] or q['s'] == 'subway') or not q['n']: continue
        k_ = ''.join(c for c in q['n'].upper() if c.isalpha())[:9]; n_ = sorted((math.hypot(a - q['x'], b - q['z']), a, b) for a, b in _en)[:4]
        if k_ not in TSITE: TSITE[k_] = (q['n'], [(a, b) for d, a, b in n_ if d < 190 and inb(a, b, -8)] + [(q['x'], q['z'])])
TUBES = []; _uv = lambda x, z, a, u, v: (x + u * math.cos(a) + v * math.sin(a), z - u * math.sin(a) + v * math.cos(a)); _bad = F.SREG.buffer(2) if HOME else shapely.union_all([F.SREG.buffer(2), viaA.buffer(.6), bed.buffer(.8), *[Point(o).buffer(.6) for o in _seen]])  # clear of the railway arches, the tracks at street level and the posts of canopies too
_tu = [(u, v) for u in np.arange(-3.4, 9.3, .5) for v in np.arange(-2.4, 2.45, .5)]; _tl = [(u, v) for u in np.arange(-1, 9.3, .6) for v in (-3.4, -4)]; _tr = [(u, -v) for u, v in _tl]; _dr2 = STRtree([Point(m_) for m_ in MOUTHS_] if 'MOUTHS_' in globals() else [Point(q[0] + q[3] / 2 * math.cos(q[2]), q[1] - q[3] / 2 * math.sin(q[2])) for q in ROOMS])
def _road_dir(x, z):
    i = STC.nearest(Point(x, z)); c, k = _cs[i]; a, b = CHN[c]['p'][k:k + 2]; return math.atan2(-(b[1] - a[1]), b[0] - a[0])
_wk, _wl = cv2.connectedComponents((cv2.distanceTransform((~np.isin(CLS, (2, 3))).astype(np.uint8), cv2.DIST_L2, 5) / PX > .45).astype(np.uint8)); _wn = np.bincount(_wl[(CLS == 1) & (_wl > 0)], minlength=_wk) / PX / PX      # ground you can walk to from a road, through gaps a metre wide
def _open(x, z): l_ = _wl[int((z - Z0) * PX), int((x - X0) * PX)]; return l_ > 0 and _wn[l_] > 4000
for key, (nm, ent) in TSITE.items():
    best = (0., *STN_KIOSK[key]) if key in STN_KIOSK else None          # inside a station, laid out by hand
    for R_ in (60, 140):                                   # nothing near the real doors: look further along the street
        if best is not None: break
        for ex, ez in ent:
            for dx in np.arange(-R_, R_ + .1, 1.5 if HOME else 2.):
                for dz in np.arange(-R_, R_ + .1, 1.5 if HOME else 2.):
                    x, z = ex + dx, ez + dz; d = math.hypot(dx, dz)
                    if d > R_ or not (X0 + 12 < x < X1 - 12 and Z0 + 12 < z < Z1 - 12) or at(x, z) != 0 or best and d > best[0] + 2: continue
                    rd = _road_dir(x, z) if key != 'LBG' else math.atan2(-(281 - 119), -505 + 424)
                    for t in range(4):
                        a = rd + t * math.pi / 2
                        if any(at(*_uv(x, z, a, *p)) != 0 for p in _tu): continue
                        if all(at(*_uv(x, z, a, *p)) in (2, 3) for p in _tl) or all(at(*_uv(x, z, a, *p)) in (2, 3) for p in _tr): continue      # somewhere to walk past it
                        if any(at(*_uv(x, z, a, *p)) == 3 for p in _tl) and any(at(*_uv(x, z, a, *p)) == 3 for p in _tr): continue
                        if not _open(*_uv(x, z, a, -1.8, 0)): continue                 # not in a closed back yard
                        g = Polygon([_uv(x, z, a, *p) for p in ((-3.4, -2.4), (9, -2.4), (9, 2.4), (-3.4, 2.4))])
                        if g.intersects(_bad) or _dr2.query(g.buffer(3.2), predicate='intersects').size: continue
                        s_ = d + (0 if t % 2 == 0 else 3)
                        if best is None or s_ < best[0]: best = (s_, x, z, a)
    if best is None: log('NO ROOM for', nm); continue
    _, x, z, a = best; TUBES.append((key, nm, round(x, 2), round(z, 2), round(a, 4), round(best[0], 1)))
log('tube stairs', [(t[1], t[2], t[3], t[5]) for t in TUBES])
TBOX = [Polygon([_uv(x, z, a, *p) for p in ((-.3, -1.95), (8.6, -1.95), (8.6, 1.95), (-.3, 1.95))]) for _, _, x, z, a, _ in TUBES]; TPIT = shapely.union_all([Polygon([_uv(x, z, a, *p) for p in ((0, -1.45), (7.4, -1.45), (7.4, 1.45), (0, 1.45))]) for _, _, x, z, a, _ in TUBES]); _apr = shapely.union_all([Polygon([_uv(x, z, a, *p) for p in ((-3.4, -2.2), (-.3, -2.2), (-.3, 2.2), (-3.4, 2.2))]) for _, _, x, z, a, _ in TUBES])
pv = pv.difference(TPIT); ppath = ppath.difference(TPIT); bed = bed.difference(TPIT)
for q in TBOX: paint(q, 3)
for _, _, x, z, a, _ in TUBES:
    for u, v, w, d in ((4.15, -1.7, 8.9, .5), (4.15, 1.7, 8.9, .5), (8.35, 0, .5, 3.9)): p_ = _uv(x, z, a, u, v); solid(*p_, w, d, a, -1, 3.0)
    p_ = _uv(x, z, a, -1.2, 0); LIGHTS.append((*p_, 2.5, 90, 1, .93, .78, 11))
def tube_clear():
    """nothing the city scattered about may stand on the stairs or in front of them"""
    z_ = shapely.union_all([*[q.buffer(.7) for q in TBOX], _apr]); shapely.prepare(z_); n = 0
    for k, v in PROPS.items(): m = [p for p in v if not z_.contains(Point(p[0], p[2]))]; n += len(v) - len(m); PROPS[k] = m
    own = {(round(_uv(x, z, a, u, v)[0], 2), round(_uv(x, z, a, u, v)[1], 2)) for _, _, x, z, a, _ in TUBES for u, v in ((4.15, -1.7), (4.15, 1.7), (8.35, 0))}
    m = [c for c in COL if (round(c[0], 2), round(c[1], 2)) in own or not (c[2] < 5 and c[3] < 5 and z_.contains(Point(c[0], c[1])))]; n += len(COL) - len(m); COL[:] = m; m = [l for l in LAMPS if not z_.contains(Point(l[0], l[2]))]; LAMPS[:] = m
    log('cleared off the tube stairs:', n)
