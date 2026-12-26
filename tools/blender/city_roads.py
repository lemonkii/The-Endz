# Part of city.py: the carriageway. Buildings are surveyed and road widths are guesses, so the road gives way to the buildings
# and keeps a footway. Then the plan for the markings: junctions, who gives way, zebras, parking bays, bus stops.
RANK = {'trunk': 5, 'primary': 5, 'secondary': 4, 'tertiary': 3, 'unclassified': 2, 'residential': 1, 'living_street': 1}; MAJ = {'trunk', 'primary', 'secondary', 'tertiary'}
low_ = shapely.union_all([b['q'] for b in SOL if b['mh'] < 4 and b['c'] != 'roof'] + [Polygon(v) for v in [[(LM[k]['x'] + a * w / 2 * math.cos(LM[k]['r']) + e * d / 2 * math.sin(LM[k]['r']), LM[k]['z'] - a * w / 2 * math.sin(LM[k]['r']) + e * d / 2 * math.cos(LM[k]['r'])) for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, (w, d) in dict(shard=(54, 46), gherkin=(46, 46), cheesegrater=(46, 56)).items()]] + [viaM, *FOREIGN])
log('roads start'); _main = shapely.union_all([LineString(r['p']).buffer(min(r['w'] / 2, 2.6), cap_style='flat') for r in D['roads'] if r['k'] != 'service'])
_all = shapely.union_all([LineString(r['p']).buffer(min(r['w'] / 2, 1.5), cap_style='flat') for r in D['roads']])
log('strips'); _b0 = road.area; road0 = road; road = shapely.from_wkb(open(OUTB + f'road_{TAG}.wkb', 'rb').read()).intersection(CLIP).difference(pond)
log('trimmed')
road = shapely.union_all([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 14]) for q in parts_of(road) if q.area > 25]).difference(low_.buffer(.3)).intersection(CLIP); road = shapely.simplify(snapped(road), .04)
road = shapely.union_all([q for q in parts_of(road) if q.area > 25 and not (q.area < 160 and 2 * q.area / q.length < 2.3)]); road = shapely.union_all([road.difference(F.CORR), F.ROADKM]).difference(F.SREG.buffer(-.01)).difference(F.ADDREG.buffer(.5)); road = shapely.union_all([q for q in parts_of(road) if q.area > 25]); road = road if HOME else road.intersection(CLIP); road = BR.shape(road, water, D['roads'], CLIP); road = shapely.simplify(shapely.union_all([road, FL.FOOT.intersection(CLIP).difference(water)]).buffer(.3, join_style='mitre').buffer(-.3, join_style='mitre'), .04) if not FL.FOOT.is_empty else road
_c = parts_of(road.buffer(.5).buffer(-.52).difference(road).difference(water.buffer(1)).difference(BRZ)); _c = [g for g in _c if g.area > .8 and 6 < g.length < 60 and road.intersection(g.buffer(.8).difference(g)).area > .72 * g.buffer(.8).difference(g).area]          # short strips of pavement under a metre wide, left over between two bits of road: nothing anyone would build. Long ones are the middles of dual carriageways and stay
if _c: road = shapely.union_all([road, *[g.buffer(.06, join_style='mitre') for g in _c]]).difference(water).buffer(.02, join_style='mitre').buffer(-.02, join_style='mitre'); road = shapely.simplify(road, .04)
log('stray strips of pavement taken out', len(_c), [(round(g.centroid.x), round(g.centroid.y)) for g in _c][:6]); _edge = road.boundary; shapely.prepare(road); _seg = [LineString(c) for q in parts_of(road) for r_ in [q.exterior, *q.interiors] for c in zip(list(r_.coords)[:-1], list(r_.coords)[1:])]; _seg = [q for q in _seg if not any(abs(q.coords[0][k] - v) < .03 and abs(q.coords[1][k] - v) < .03 for k, v in ((0, X0), (0, X1), (1, Z0), (1, Z1)))]; _ST2 = STRtree(_seg)
_smp = {}
def halves(P, w):                                          # distance from each point to the kerb, all at once
    P = shapely.points(P); d = np.full(len(P), w / 2); i, j = _ST2.query_nearest(P, max_distance=w / 2 + .5, return_distance=False, all_matches=False); d[i] = shapely.distance(P[i], np.array(_seg, dtype=object)[j]); return np.where(shapely.contains(road, P), np.minimum(d, w / 2), 0)
log('smoothed'); nar = 0
for r in D['roads']:
    ln = LineString(r['p']); v = halves(shapely.get_coordinates(shapely.line_interpolate_point(ln, np.arange(min(1, ln.length / 2), ln.length, 3))), r['w']); e = 2 * float(np.percentile(v, 15)) if len(v) else r['w']; r['w0'] = r['w']
    if e < r['w'] - .2: r['w'] = max(2.4, round(e, 2)); nar += 1
log('widths'); log('carriageway', round(_b0), '->', round(road.area), 'm2;', nar, 'roads narrowed; buildings still in it:', sum(b['q'].intersection(road).area > 1 for b in SOL if b['mh'] < 4 and b['c'] != 'roof' and road.intersects(b['q'])))
CLS[:] = 0; GR = {k: shapely.union_all(v).intersection(CLIP).difference(road.buffer(.2)).difference(water).difference(pond).difference(low_.buffer(-.05)) for k, v in GK.items()}
GR['g'] = GR['g'].difference(shapely.union_all([GR[k] for k in GR if k != 'g']))      # courts and playgrounds are cut into the grass, not laid over it
if 'p' in GR and 'y' in GR: GR['p'] = GR['p'].difference(GR['y'])
for k in GR: paint(GR[k], 4)
bpave = bridge.difference(road).intersection(water.buffer(3)); deck = shapely.union_all([road, bpave]); paint(water, 2); paint(pond, 2); paint(bpave, 0); paint(road, 1)
for b in SOL:
    if b['mh'] < 2.3 and b['c'] != 'roof': paint(b['q'], 3)
[paint(q_, 3) for q_ in FOREIGN]
stn_paint(); log('repainted')
# ---- whole streets: pieces of the same road joined end to end
_grp = {}
for r in D['roads']:
    if r['k'] != 'service' and r['w'] > 3.4: _grp.setdefault((r['k'], round(r['w0'], 1), r['o'], r['b'], r['n']), []).append(r)
ONE = {(round(a[0], 1), round(a[1], 1), round(b[0], 1), round(b[1], 1)) for r in D['roads'] if r['o'] for a, b in zip(r['p'], r['p'][1:])}; CHN = []; RK = lambda p: (round(p[0], 1), round(p[1], 1))
for (k, w0, o, br, nm), v in _grp.items():
    g = shapely.line_merge(shapely.MultiLineString([r['p'] for r in v]))
    for l in ([g] if g.geom_type == 'LineString' else g.geoms):
        p = [tuple(c) for c in l.coords]
        if o and (*RK(p[0]), *RK(p[1])) not in ONE: p = p[::-1]
        l = LineString(p); v_ = halves(shapely.get_coordinates(shapely.line_interpolate_point(l, np.arange(min(1, l.length / 2), l.length, 3))), w0); w = min(w0, max(2.6, 2 * float(np.percentile(v_, 12)))) if len(v_) else w0
        CHN.append(dict(k=k, w=w, o=o, b=br, n=nm, p=p, l=l, L=l.length, s=[l.project(Point(c)) for c in p] if len(p) < 3 else [0, *np.cumsum([math.dist(a, b) for a, b in zip(p, p[1:])])], off=[], stops=[], maj=k in MAJ, rank=RANK[k]))
def on(c, s):                                              # point and direction at s metres along a street
    s = min(max(s, 0), c['L']); i = min(max(int(np.searchsorted(c['s'], s, 'right')) - 1, 0), len(c['p']) - 2); a, b = c['p'][i], c['p'][i + 1]; L = max(math.dist(a, b), 1e-6); t = (s - c['s'][i]) / L; tx, tz = (b[0] - a[0]) / L, (b[1] - a[1]) / L; return a[0] + tx * L * t, a[1] + tz * L * t, tx, tz
log('chains'); ARM = {}
for ci, c in enumerate(CHN):
    for i, p in enumerate(c['p']):
        for d in (-1, 1):
            if 0 <= i + d < len(c['p']): ARM.setdefault(RK(p), []).append((ci, c['s'][i], d))
SIG_ = np.array(D['signals'], np.float32); JUNC = []; HEADS = []
def outdir(ci, s, d): x, z, tx, tz = on(CHN[ci], s + d * 4); X, Z, *_ = on(CHN[ci], s); L = math.hypot(x - X, z - Z) or 1; return (x - X) / L, (z - Z) / L
for k, arms in ARM.items():
    if len(arms) < 3: continue
    dirs = [outdir(*a) for a in arms]; n = len(arms); sg = len(SIG_) and np.hypot(SIG_[:, 0] - k[0], SIG_[:, 1] - k[1]).min() < 16; JUNC.append((k[0], k[1], bool(sg)))
    pr = max(((min(CHN[arms[i][0]]['rank'], CHN[arms[j][0]]['rank']) * 10 + (3 if arms[i][0] == arms[j][0] else 0) - 4 * (dirs[i][0] * dirs[j][0] + dirs[i][1] * dirs[j][1]), i, j) for i in range(n) for j in range(i)))
    for i, (ci, s, d) in enumerate(arms):
        thru = i in pr[1:]
        if thru and not sg: continue
        c = CHN[ci]; cross = [CHN[arms[j][0]]['w'] / 2 / max(.5, abs(dirs[i][0] * dirs[j][1] - dirs[i][1] * dirs[j][0])) for j in range(n) if j != i and abs(dirs[i][0] * dirs[j][1] - dirs[i][1] * dirs[j][0]) > .35]; r_ = min(9, max(cross, default=3)) + 1.1
        c['off'].append(sorted((s, s + d * r_)))
        end = s + d * r_
        if 0 < end < c['L'] and (c['L'] - end if d > 0 else end) > 5 and not (c['o'] and d > 0) and c['w'] > 4.6: c['stops'].append((end, d, 'stop' if sg else 'give')); HEADS.append((ci, end, d, thru)) if sg else 0
JP_ = np.array([j[:2] for j in JUNC], np.float32); _cs = [(i, k) for i, c in enumerate(CHN) for k in range(len(c['p']) - 1)]; STC = STRtree([LineString(CHN[i]['p'][k:k + 2]) for i, k in _cs])
def nearest(x, z, mx=8):
    i, d = STC.query_nearest(Point(x, z), max_distance=mx, return_distance=True, all_matches=False)
    if not len(i): return None
    ci, k = _cs[i[0]]; c = CHN[ci]; a, b = c['p'][k], c['p'][k + 1]; L = max(math.dist(a, b), 1e-6); return ci, c['s'][k] + min(L, max(0, ((x - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / L)), float(d[0])
ZEB = []; PEL = []; ZPOLY = []; TACT = []
def across(c, s0, s1, m=.0): a, b = on(c, s0), on(c, s1); return LineString([a[:2], *[on(c, s)[:2] for s in np.arange(s0 + 2, s1, 2)], b[:2]]).buffer(c['w'] / 2 + m, cap_style='flat')
for x, z in D['crossings']:
    q = nearest(x, z, 5)
    if not q: continue
    ci, s, _ = q; c = CHN[ci]
    if c['w'] < 5 or c['b'] or c['L'] < 12: continue
    x, z, tx, tz = on(c, s)
    if len(SIG_) and np.hypot(SIG_[:, 0] - x, SIG_[:, 1] - z).min() < 20 or any(math.hypot(a - x, b - z) < 34 for *_, a, b in ZEB): continue
    dj = np.hypot(JP_[:, 0] - x, JP_[:, 1] - z).min()
    if dj < 11: s += (11 - dj) * (1 if s + 14 < c['L'] else -1); x, z, tx, tz = on(c, s)
    if not 6 < s < c['L'] - 6 or np.hypot(JP_[:, 0] - x, JP_[:, 1] - z).min() < 9 or any(at(x + sd * (-tz) * (c['w'] / 2 + 1), z + sd * tx * (c['w'] / 2 + 1)) != 0 for sd in (-1, 1)): continue
    ZEB.append((ci, s, x, z)); c['off'].append((s - 11.2, s + 11.2)); ZPOLY.append(across(c, max(0, s - 11.2), min(c['L'], s + 11.2), 1.5))
MIDS = []; _ms = [0, 0]
def kerbed(c, s, sd):                                      # is there a pavement to step onto at this side of the street?
    x, z, tx, tz = on(c, s); return any(at(x - tz * sd * o, z + tx * sd * o) != 1 for o in np.arange(c['w'] / 2 - .5, c['w'] / 2 + 3, .25))
def otherside(ci, s, sd):                                  # the other carriageway of the same road, level with this point
    c = CHN[ci]; x, z, tx, tz = on(c, s); best = None
    for i in STC.query(Point(x, z).buffer(16)):
        cj, _ = _cs[i]; e = CHN[cj]
        if cj == ci or e['w'] < 3: continue
        t = float(e['l'].project(Point(x, z))); X, Z, ux, uz = on(e, t); o = ((X - x) * -tz + (Z - z) * tx) * sd
        if 6 < t < e['L'] - 6 and 3 < o < 16 and abs((X - x) * tx + (Z - z) * tz) < 3 and abs(ux * tx + uz * tz) > .85 and (best is None or o < best[0]): best = (o, cj, t, X, Z)
    return best and best[1:]
for x, z in D['signals']:                                  # lights away from a junction: a signalled crossing
    q = nearest(x, z, 6)
    if not q or np.hypot(JP_[:, 0] - x, JP_[:, 1] - z).min() < 16: continue
    ci, s, _ = q; c = CHN[ci]; x, z, *_ = on(c, s)
    if c['w'] < 5 or not 6 < s < c['L'] - 6 or any(math.hypot(a - x, b - z) < 22 for *_, a, b in MIDS): continue
    new_ = [(ci, s, x, z)]; ok_ = True
    for sd in (-1, 1):                                     # a crossing runs from pavement to pavement: over both carriageways, or not at all
        if kerbed(c, s, sd): continue
        q = otherside(ci, s, sd); e = q and CHN[q[0]]; tx, tz = on(c, s)[2:]
        if not q or not any(math.hypot(a - q[2], b - q[3]) < 8 for *_, a, b in MIDS) and not kerbed(e, q[1], sd * (1 if on(e, q[1])[2] * tx + on(e, q[1])[3] * tz > 0 else -1)): ok_ = False; break
        if not any(math.hypot(a - q[2], b - q[3]) < 8 for *_, a, b in MIDS): new_.append(q)
    _ms[0] += ok_ and len(new_) > 1; _ms[1] += not ok_
    for ci, s, x, z in new_ if ok_ else (): c = CHN[ci]; MIDS.append((ci, s, x, z)); c['off'].append((s - 3.6, s + 3.6)); ZPOLY.append(across(c, s - 3.4, s + 3.4, 1.5)); [c['stops'].append((s + d * 3.2, d, 'stop')) for d in (-1, 1) if not (c['o'] and d > 0)]
log('crossings carried over the other carriageway, left out for having no far side', _ms)
BUS = []
for x, z in D['busStops']:                                 # a marked cage where the bus pulls in, on the side of the shelter
    q = nearest(x, z, 12)
    if not q or CHN[q[0]]['w'] < 7 or CHN[q[0]]['b']: continue
    c = CHN[q[0]]; s = q[1]; X, Z, tx, tz = on(c, s); sd = 1 if (x - X) * -tz + (z - Z) * tx > 0 else -1; s0, s1 = s - 9, s + 9
    if s0 < 2 or s1 > c['L'] - 2 or any(m.intersects(Point(on(c, u)[:2])) for m in ZPOLY for u in (s0, s, s1)) or np.hypot(JP_[:, 0] - X, JP_[:, 1] - Z).min() < 15 or any(math.dist((X, Z), b[4:]) < 24 for b in BUS): continue
    BUS.append((q[0], s0, s1, sd, X, Z))
def flank(c, s0, s1, sd, a, b):                             # the strip a..b metres from the kerb on one side
    P = [on(c, s) for s in [*np.arange(s0, s1, 2.), s1]]; h = c['w'] / 2; return Polygon([(x - tz * sd * (h - a), z + tx * sd * (h - a)) for x, z, tx, tz in P] + [(x - tz * sd * (h - b), z + tx * sd * (h - b)) for x, z, tx, tz in P[::-1]]).buffer(0)
log('crossings')
# ---- parking bays: quieter streets, one side only, clear of junctions, crossings, bus stops and doors to yards
def inroad(c, a, b, sd):                                  # a bay must lie on the carriageway, all of it
    o = lambda s, d: (lambda x, z, tx, tz: (x - tz * sd * d, z + tx * sd * d))(*on(c, s)); S_ = np.linspace(a, b, max(2, int(b - a))); q = Polygon([o(s, c['w'] / 2 - .1) for s in S_] + [o(s, c['w'] / 2 - 2.2) for s in S_[::-1]]).buffer(0); k = Polygon([o(s, c['w'] / 2 - .9) for s in S_] + [o(s, c['w'] / 2 - 2.9) for s in S_[::-1]]).buffer(0); return q.difference(road).area < .5 and not k.buffer(.3).intersects(_edge)
KT_ = STRtree(_seg)
def kerbed(c, s, sd):                                      # the bay's outer line lies on the real kerb, and the street is not bending here
    P_ = [on(c, min(c['L'], max(0, s + k))) for k in (-1.5, 0, 1.5)]; x, z, tx, tz = P_[1]; h = c['w'] / 2
    return len(KT_.query(Point(x - tz * sd * h, z + tx * sd * h), predicate='dwithin', distance=.3)) > 0 and P_[0][2] * P_[2][2] + P_[0][3] * P_[2][3] > .97
BAYS = []; XN_ = np.array([(q[2], q[3]) for q in ZEB + MIDS] or [(9e9, 9e9)], np.float32)
for ci, c in enumerate(CHN):
    if c['k'] not in ('residential', 'unclassified', 'tertiary') or c['w'] < 6.3 or c['b'] or c['L'] < 16: continue
    sd = -1 if sum(map(ord, c['n'] or 'x')) % 2 else 1; run = None; got = False
    for s in [*np.arange(2, c['L'] - 1, 1.), 9e9]:
        ok = False
        if s < 9e8: x, z, tx, tz = on(c, s); nx, nz = -tz * sd, tx * sd; h = c['w'] / 2; ok = np.hypot(JP_[:, 0] - x, JP_[:, 1] - z).min() > 13 and np.hypot(XN_[:, 0] - x, XN_[:, 1] - z).min() > 14 and at(x + nx * (h + .8), z + nz * (h + .8)) in (0, 4) and at(x + nx * (h - .4), z + nz * (h - .4)) == 1 and at(x + nx * (h - 1.9), z + nz * (h - 1.9)) == 1 and at(x - nx * (h - .5), z - nz * (h - .5)) == 1 and EREG.distance(Point(x, z)) > 6 and not any(b[0] == ci and b[1] - 3 < s < b[2] + 3 for b in BUS) and kerbed(c, s, sd)
        if ok and run is None: run = s
        if not ok and run is not None:
            if e_ - run > 6 and inroad(c, run, e_, sd): BAYS.append((ci, run, e_, sd)); got = True
            run = None
        e_ = s
    if got: c['park'] = sd
_cm = [(LineString(r['p']).interpolate(.5, normalized=True), r) for r in D['roads'] if r['k'] != 'service']
for P, r in _cm:                                           # tell the traffic which side the parked cars are on
    q = nearest(P.x, P.y, 1)
    if q and CHN[q[0]].get('park'): _, _, tx, tz = on(CHN[q[0]], q[1]); a, b = r['p'][0], r['p'][-1]; r['park'] = CHN[q[0]]['park'] * (1 if (b[0] - a[0]) * tx + (b[1] - a[1]) * tz > 0 else -1)
log('streets', len(CHN), 'junctions', len(JUNC), 'zebras', len(ZEB), 'signalled crossings', len(MIDS), 'bus stops', len(BUS), 'parking bays', len(BAYS))
