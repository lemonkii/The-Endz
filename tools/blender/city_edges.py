# Part of city.py: parked cars, works barriers where roads leave the map, and streets of buildings beyond the edge so the city never just stops.
FR = random.Random(77); ncar = 0; CARS = ['car_hatch', 'car_saloon00', 'car_hatch', 'car_saloon80', 'car_saloon00', 'car_saloon80b', 'car_cab']
for ci, s0, s1, sd in BAYS:                                 # parked cars, inside their bays
    c = CHN[ci]; s = s0 + 2.7
    while s < s1 - 2.6:
        x, z, tx, tz = on(c, s); o = sd * (c['w'] / 2 - 1.0); x, z = x - tz * o, z + tx * o
        if FR.random() < (.62 if c['k'] == 'residential' else .4) and not clear(x, z): yaw = math.atan2(tx, tz) + (math.pi if sd > 0 else 0); prop(FR.choice(CARS), x, ROAD, z, yaw); solid(x, z, 1.75, 4.4, yaw, 0, 1.4); ncar += 1
        s += 5.5 + FR.random() * .5
# where roads cross the edge of the map
EXITS = []
for rd in D['roads']:
    if rd['w0'] < 5: continue
    for p, q in ((rd['p'][0], rd['p'][1]), (rd['p'][-1], rd['p'][-2])):
        for ax, side, v in ((0, -1, X0), (0, 1, X1), (1, -1, Z0), (1, 1, Z1)):
            if abs(p[ax] - v) < 1.5: L = math.dist(p, q) or 1; EXITS.append((ax, side, p[1 - ax], rd['w0'], (p[0] - q[0]) / L, (p[1] - q[1]) / L, rd['k']))
RING = []; WETS = [q for q in parts_of(water)]
def outside(ax, side, u, o): v = (X0, X1, Z0, Z1)[ax * 2 + (side > 0)] + side * o; return (v, u) if ax == 0 else (u, v)      # u along the edge, o metres out
def ends(ax, side, back):                                    # how far along the edge our scenery may run: past the corner only if nobody else builds there, short of it where a real block stands round the corner (its own scenery fills that bit)
    o = []
    for e, v in zip((-1, 1), SPAN[ax]):
        beside, diag = ((BLOCK[0], BLOCK[1] + e), (BLOCK[0] + side, BLOCK[1] + e)) if ax == 0 else ((BLOCK[0] + e, BLOCK[1]), (BLOCK[0] + e, BLOCK[1] + side)); o.append(v if ax == 0 or beside in NEXT and diag not in NEXT else v - e * back if diag in NEXT else v + e * 300)
    return o
SPAN = {0: (Z0, Z1), 1: (X0, X1)}; WEDGE = {}
nb = lambda ax, side: ((BLOCK[0] + side, BLOCK[1]) if ax == 0 else (BLOCK[0], BLOCK[1] + side)) in NEXT      # real streets carry on there
for side in (-1, 1):                                       # the Thames carries on
    if nb(0, side): continue
    e = X0 if side < 0 else X1; zs = [Z0 + i for i in range(0, int(Z1 - Z0)) if at(e - side * 1.5, Z0 + i) == 2]
    if zs:
        runs = [[zs[0]]]; [runs[-1].append(b) if b - a < 3 else runs.append([b]) for a, b in zip(zs, zs[1:])]; zs = max(runs, key=len); z0 = zs[0]; z1 = zs[-1]; WEDGE[side] = (z0, z1); x = sorted((e, e + side * 900)); bend = F.BEND(z0, z1) if side > 0 else sbox(x[0], z0, x[1], z1); water = shapely.union_all([water, bend.difference(CLIP)])
        if side > 0: _b = [(1004.7, z1), (1040, 690), (1072, 800), (1072, 1410)]; [box(L_('river_stone'), a_[0] + (b_[0] - a_[0]) * (i + .5) / n_, -6, a_[1] + (b_[1] - a_[1]) * (i + .5) / n_, math.dist(a_, b_) / n_ + .3, 6.45, .6, math.atan2(-(b_[1] - a_[1]), b_[0] - a_[0]), (0, 0, math.dist(a_, b_) / n_ / 3, 2.15), g='s', skip='b', tint=112) for a_, b_ in zip(_b, _b[1:]) for n_ in [math.ceil(math.dist(a_, b_) / 30)] for i in range(n_)]; [box(L_('river_stone'), 1072 + 15 + i * 30, -6, 1410, 30.2, 6.45, .6, 0, (0, 0, 10, 2.15), g='s', skip='b', tint=112) for i in range(28)]
        for z, d in ((z0, 1), (z1, -1)) if side < 0 else ((z0, 1),): a, b = (e, z), (e + side * 330, z); p_, q_ = (a, b) if (d * side) > 0 else (b, a); [box(L_('river_stone'), e + side * (15 + i * 30), -6, z, 30.2, 6.45, .6, 0, (0, 0, 10, 2.15), g='s', skip='b', tint=112) for i in range(11)]
        for z, d in ((z0, -1), (z1, 1)) if side < 0 else ((z0, -1),): [lamp(e + side * (12 + i * 30), z + d * 1.4, 0, 1, 'globe') for i in range(10)]
_dp = F.W('P'); NORING = shapely.union_all([water.difference(CLIP).buffer(6), Point(F.DOME).buffer(54), Polygon([_dp(*p) for p in ((-560, 214), (-560, 280), (-640, 300), (-640, 190))])])       # nothing stands in the river, or between the alley and the cathedral
for ax in (0, 1):
    for side in (-1, 1):
        if nb(ax, side): continue
        ex = sorted((u, w) for a, s_, u, w, *_ in EXITS if (a, s_) == (ax, side)); lo, hi = SPAN[ax]; wet = WEDGE.get(side) if ax == 0 else None
        (ea, eb), (ga, gb) = ends(ax, side, 245), ends(ax, side, 330); base = [outside(ax, side, ga, 0), outside(ax, side, gb, 0), outside(ax, side, gb, 330), outside(ax, side, ga, 330)]; g_ = Polygon(base).buffer(0)
        if wet: g_ = g_.difference(sbox(-9e3, wet[0], 9e3, wet[1]))
        g_ = g_.difference(water)
        for q in chunks(g_): flat(L_('road_hs'), tri(q), ROAD - .01)
        for row, (o, dep) in enumerate(((3.5, 11), (40, 12), (78, 13), (122, 14), (170, 14), (220, 16))):
            u = ea
            while u < eb - 9:
                w = min(FR.uniform(18, 46), eb - u); c = u + w / 2; hit = [e for e in ex if u - e[1] / 2 - 4 < e[0] < u + w + e[1] / 2 + 4] if row < 6 else []
                if hit:
                    e = hit[0]
                    if e[0] - e[1] / 2 - 4 - u > 9: w = e[0] - e[1] / 2 - 4 - u; c = u + w / 2
                    else: u = max(u + 1, e[0] + e[1] / 2 + 4); continue
                if wet and u < wet[1] + 7 and u + w > wet[0] - 7: u = max(u + 1, wet[1] + 7.5) if u + w > wet[0] - 7 and wet[0] - 7 - u < 9 else u + 1; continue
                if NORING.intersects(Polygon([outside(ax, side, u, o), outside(ax, side, u + w, o), outside(ax, side, u + w, o + dep), outside(ax, side, u, o + dep)])): u += 6; continue
                x, z = outside(ax, side, c, o + dep / 2); city = isCity(x, z); r = FR.random()
                h, cl = (FR.uniform(16, 38), 'office' if r < .7 else 'stone') if city else (FR.uniform(12, 24), 'office') if r < .12 else (FR.choice((28, 34, 46)), 'tower') if r < .2 and row > 0 else (FR.uniform(9, 14), 'lowrise') if r < .55 else (FR.uniform(7.6, 10.5), 'terrace') if r < .8 else (FR.uniform(8.5, 12), 'parade')
                a, b_, c_, d_ = outside(ax, side, u, o), outside(ax, side, u + w, o), outside(ax, side, u + w, o + dep), outside(ax, side, u, o + dep); q = orient(Polygon([a, b_, c_, d_]), 1.); b = dict(q=q, h=h, mh=0., c=cl, s=len(RING) + 9000, roof=None, x=None, part=False); b['style'] = style(b); b['tint'] = int(128 * FR.uniform(.74, 1.05)); b['warm'] = int(128 + FR.uniform(-1, 1) * 30); b['deck'] = FR.random() < .4; b['plain'] = 'river_stone' if b['style'][0] == 'stone' else 'stock'; RING.append(b)
                if cl in ('terrace',): L = w; ang_ = 0 if ax else math.pi / 2; b['roof'] = [x, z, L, dep, ang_]
                rr = random.Random(len(RING)); cs = list(q.exterior.coords)
                for p, q2 in zip(cs, cs[1:]):
                    if math.dist(p, q2) > .5: facade(b, p, q2, ROAD, h, row < 5 and math.dist(p, q2) > dep + 2, cl == 'parade', True, rr)
                if b['roof']: gable(b)
                else: flat(L_('felt'), tri(q), h, tint=100)
                if row == 0: pass
                u += w + (FR.uniform(0, 2) if FR.random() < .7 else FR.uniform(5, 12))
        for u, w in ex:                                    # works barriers: this is as far as you can walk
            n = max(3, int((w + 4) / 2.1))
            for i in range(n): x, z = outside(ax, side, u + (i - (n - 1) / 2) * 2.1, -1.2); prop('barrier', x, ROAD if at(x, z) == 1 else PAVE, z, (math.pi / 2 if ax == 0 else 0))
        for u in np.arange(lo, hi, 26):                    # lamps on the first street out there
            x, z = outside(ax, side, u, 28)
            if not (wet and wet[0] - 5 < z < wet[1] + 5) and not NORING.contains(Point(x, z)): LAMPS.append((x, 5, z, 'low')); prop('lamp_low', x, ROAD, z, FR.random() * 6)
PROPS['aerial'] = PROPS['aerial'][:]; log('edges', len(RING), 'buildings beyond the map,', ncar, 'parked cars,', len(EXITS), 'roads out,', 'river', WEDGE)
