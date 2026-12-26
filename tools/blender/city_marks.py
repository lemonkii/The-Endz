# Part of city.py: road markings, drawn along the kerb and the street plan, never piece by piece, so no two can cross.
def ribbon(p, o0, o1, uv, y=ROAD + .009, closed=False, **k):
    m = mitre(p, closed); p = np.asarray(p, float); A_, B_ = p + m * o0, p + m * o1; v0, v1 = uv[1], uv[3]
    for i in range(len(p) - 1):
        L = math.dist(p[i], p[i + 1])
        if L < .02: continue
        a, b, c, d = A_[i], A_[i + 1], B_[i + 1], B_[i]; f = ((b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])) > 0; q = (d, c, b, a) if f else (a, b, c, d); quad(L_('paint_hs'), *[(v[0], y, v[1]) for v in q], (0, v0, L / 4, v1), g='p', **k)
def part(c, s0, s1, off=0.):                               # a stretch of a street's middle line, moved sideways (+ = right of the drawing direction)
    s = [s0, *[q for q in c['s'] if s0 + .05 < q < s1 - .05], s1]; P = np.array([on(c, q)[:2] for q in s]); return P + mitre(P) * off if off else P
def line(c, s0, s1, off, w, uv=WHI): P = part(c, s0, s1); ribbon(P, off - w / 2, off + w / 2, uv)
def bar(c, s, o0, o1, w, uv=WHI): x, z, tx, tz = on(c, s); P = [(x - tz * o0, z + tx * o0), (x - tz * o1, z + tx * o1)]; ribbon(P, -w / 2, w / 2, uv)
ne = lambda c, s, m=0: MREG.distance(Point(on(c, s)[:2])) > m
_in = lambda c, s: MREG.distance(Point(on(CHN[c], s)[:2])) < 3
ZEB = [q for q in ZEB if not _in(*q[:2])]; MIDS = [q for q in MIDS if not _in(*q[:2])]; HEADS = [q for q in HEADS if not _in(*q[:2])]; BUS = [q for q in BUS if not (_in(q[0], q[1]) or _in(q[0], q[2]))]; BAYS = [q for q in BAYS if not (_in(q[0], q[1]) or _in(q[0], q[2]))]
def mouth(c, s):                                           # both kerbs of the street are where they should be at this point
    x, z, tx, tz = on(c, s); o = c['w'] / 2 + 1.1; return all(at(x - tz * o * sd, z + tx * o * sd) != 1 for sd in (-1, 1))
_gw = [0, 0, 0]
for ci, c in enumerate(CHN):
    h = c['w'] / 2
    if c['w'] >= 5.6 and not c['o'] and c['k'] != 'living_street':
        ln, gap, off = (4, 2, 0) if c['maj'] and c['w'] > 8 else (2, 4, 0); off = c.get('park', 0) * .95; s = 1.5
        while s + ln < c['L'] - 1:
            if not any(a < s + ln + .3 and b > s - .3 for a, b in c['off']) and ne(c, s, 1) and ne(c, s + ln, 1): line(c, s, s + ln, -off, .1)
            s += ln + gap
    for s, d, kind in c['stops']:                          # d = which way the arm leaves the junction; traffic comes the other way and keeps left
        sgn = d; o0, o1 = (.35 - h, h - .35) if c['o'] else sorted((sgn * .12, sgn * (h - .35)))
        if not ne(c, s, 1): continue
        if kind == 'give' and not mouth(c, s):
            s = next((s + d * k for k in np.arange(.5, 9.1, .5) if 1.5 < s + d * k < c['L'] - 1.5 and mouth(c, s + d * k)), None); _gw[1 if s else 2] += 1
            if s is None: continue
        elif kind == 'give': _gw[0] += 1
        if kind == 'stop': bar(c, s, o0, o1, .3)
        else:
            for k in (0, .32):
                o = o0
                while o + .6 <= o1 + .1: bar(c, s + d * k, o, min(o + .6, o1), .16); o += .9
log('give-way lines: in the mouth of the street, moved there, left out', _gw)
for ci, s, x, z in ZEB:
    c = CHN[ci]; h = c['w'] / 2; o = -h + .45; X, Z, tx, tz = on(c, s); r = math.atan2(-tz, tx)
    while o < h - .3: strip(X - tz * o, Z + tx * o, 2.6, .5, r, WHI, ROAD + .011); o += 1.
    for d in (-1, 1):
        o = -h + .3
        while o + .5 < h - .2: bar(c, s + d * 1.75, o, o + .5, .16); o += .8
        for off in (-h + .5, h - .5, *(() if c['o'] or h < 3.2 else (0,))):               # zig-zags: no stopping, no overtaking
            P = [np.array(on(c, s + d * (2.4 + 2 * i))[:2]) + np.array((-tz, tx)) * (off + (.14 if i % 2 else -.14)) for i in range(5)]; ribbon(P, -.05, .05, WHI)
for ci, s, x, z in MIDS:
    c = CHN[ci]; h = c['w'] / 2
    for d in (-1, 1):
        o = -h + .4
        while o < h - .3: bar(c, s + d * 1.4, o, o + .14, .14); o += .5
for ci, s0, s1, sd in BAYS:
    c = CHN[ci]; h = c['w'] / 2; o = sd * (h - 1.95); s = s0
    while s + .6 < s1: line(c, s, s + .6, o, .08); s += 1.2
    for e in (s0, s1): bar(c, e, *sorted((o, sd * (h - .05))), .08)
for ci, s0, s1, sd, x, z in BUS:
    c = CHN[ci]; h = c['w'] / 2; o = sd * (h - 2.7); s = s0
    while s + 1 < s1: line(c, s, s + 1, o, .14, YEL); s += 1.6
    for e in (s0, s1): bar(c, e, *sorted((o, sd * (h - .15))), .14, YEL)
# ---- yellow lines follow the kerb itself. Double on through roads and round every junction, single along quiet streets, none where parking, stopping or crossing is marked
NOY = STRtree(_z := [*ZPOLY, *[flank(CHN[a], s0 - .3, s1 + .3, sd, -1, 2.4) for a, s0, s1, sd in BAYS], *[flank(CHN[a], s0 - .2, s1 + .2, sd, -1, 2.8) for a, s0, s1, sd, *_ in BUS]]); YB = []
def rule(x, z):                                            # how many yellow lines belong at this bit of kerb
    if min(x - X0, X1 - x, z - Z0, Z1 - z) < 2.5 or EREG.distance(Point(x, z)) < 1 or F.ROADKM.distance(Point(x, z)) < .3 or len(NOY.query(Point(x, z), predicate='intersects')): return 0
    q = nearest(x, z, 11)
    if not q or q[2] > CHN[q[0]]['w'] / 2 + 3.2 or CHN[q[0]]['b'] or CHN[q[0]]['w'] < 4.4 or CHN[q[0]]['k'] == 'living_street': return 0
    c = CHN[q[0]]; sv = SVC.query(Point(x, z).buffer(1.2), predicate='intersects')
    if len(sv) and q[2] > c['w'] / 2 + 1.2: return 0
    return 2 if c['maj'] or c['k'] == 'unclassified' or np.hypot(JP_[:, 0] - x, JP_[:, 1] - z).min() < 14 else 1
SVC = STRtree([LineString(r['p']).buffer(r['w'] / 2 + .3) for r in D['roads'] if r['k'] == 'service'])
_in = road.buffer(-.36, quad_segs=3); _len = [0, 0, 0]
for q in parts_of(_in):
    for r_ in [q.exterior, *q.interiors]:
        l = LineString(r_.coords); n = max(3, int(l.length / 1.5)); P = [l.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)]; U = [rule(*p) for p in P[:-1]]; U.append(U[0])
        for i in range(1, n):                              # no confetti: a lone point takes its neighbours' rule
            if U[i - 1] == U[i + 1 if i + 1 <= n else 0] != U[i]: U[i] = U[i - 1]
        i = 0
        while i < n:
            if not U[i]: i += 1; continue
            e = i
            while e < n and U[e + 1] == U[i]: e += 1
            if e - i >= 3:
                s0, s1 = i / n * l.length, e / n * l.length; g = shapely.ops.substring(l, s0, s1); g = g.simplify(.03); p = list(g.coords); inner = 1 if Polygon(r_).exterior.is_ccw == (r_ is q.exterior) else -1; full = i == 0 and e == n
                hit = [_z[j] for j in NOY.query(g.buffer(.45), predicate='intersects')]; gs = [g]
                if hit: d_ = g.difference(shapely.union_all(hit).buffer(.45)); gs = [c_ for c_ in getattr(d_, 'geoms', [d_]) if c_.geom_type == 'LineString' and c_.length > .8]; full = full and len(gs) == 1 and gs[0].length > g.length - .01
                for g in gs:                               # the line stops short of any crossing, bay or bus stop
                    for k in range(U[i]): ribbon(list(g.coords), inner * (k * .19 - .045), inner * (k * .19 + .045), YEL, closed=full); YB.append((g, inner, k))
                if not gs: i = max(e, i + 1); continue
                p = list(gs[-1].coords); full = full or p[-1] != list(shapely.ops.substring(l, s0, s1).coords)[-1]
                _len[U[i]] += s1 - s0
                if not full and e < n and not U[e + 1 if e + 1 <= n else 0]: ribbon([p[-1], (p[-1][0] + (p[-1][0] - p[-2][0]) / max(math.dist(p[-1], p[-2]), .01) * .09, p[-1][1] + (p[-1][1] - p[-2][1]) / max(math.dist(p[-1], p[-2]), .01) * .09)], inner * -.12, inner * (.12 + .19 * (U[i] - 1)), YEL)
            i = max(e, i + 1)
log('yellow lines: double', round(_len[2]), 'm, single', round(_len[1]), 'm')
# ---- proof: no yellow line may touch another one, or a crossing, bay or bus stop
_YR = [(g.parallel_offset(abs(k * .19), 'left' if inner > 0 else 'right') if k else g).buffer(.045, cap_style='flat') for g, inner, k in YB]; _yt = STRtree(_YR); _i, _j = _yt.query(_YR, predicate='intersects'); _bad = []
for a, b in zip(_i, _j):
    if a < b:
        q = _YR[a].intersection(_YR[b])
        if q.area > .004: _bad.append((round(q.area, 3), round(q.centroid.x), round(q.centroid.y)))
_on = sum(_YR[a].intersection(_z[b]).area > .15 for a, b in zip(*NOY.query(_YR, predicate='intersects'))); log('yellow lines touching another line', len(_bad), sorted(_bad)[-6:], '| running into a crossing, bay or stop', _on, [(round(_YR[a].centroid.x), round(_YR[a].centroid.y)) for a, b in zip(*NOY.query(_YR, predicate='intersects')) if _YR[a].intersection(_z[b]).area > .15])
for v_ in BR.near(CLIP):                                    # two carriageways joined on a bridge: a double white line keeps them apart
    if v_['k'] in ('waterloo', 'blackfriars', 'london'):
        _q = shapely.get_coordinates(v_['l'].intersection(CLIP))
        for o_ in (-.14, .14): ribbon([tuple(p) for p in _q], o_ - .05, o_ + .05, WHI)
