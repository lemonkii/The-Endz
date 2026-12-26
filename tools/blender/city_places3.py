# Part of city.py: more places by kind (see city_places.py): football and cricket grounds, and the fronts of theatres, cinemas, museums, libraries, police and fire stations.
SB = lambda i, u0, u1, v0=0., v1=1.: (u0, 1 - (i + 1 - v0) / 4 + .004, u1, 1 - (i + 1 - v1) / 4 - .004)          # a stretch of one of the four strips of lit_stand, 16 m to the whole width
NOBOWL = ('The O2', 'London Aquatics Centre', 'Lee Valley VeloPark'); PL_STAGE = []; PL_FAITH = []; PL_STNS = []
def pl_wayin(ST_, P):                                      # stands that close right round the pitch, one or many: one way in, at the side nearest a road where nothing else is in front of it
    c = P.centroid; R_ = [g for g in parts_of(shapely.union_all([b['q'].buffer(1.3) for b in SOL if b['c'] != 'roof' and b['mh'] < 2 and b['q'].distance(P) < 45]).buffer(-.6)) if any(Polygon(h).contains(c) for h in g.interiors)] if ST_ else []
    if not R_: return
    mine = {id(b) for b in ST_}; rest = [b['q'] for b in SOL if id(b) not in mine and b['c'] != 'roof' and b['mh'] < 2 and b['q'].distance(R_[0]) < 60]; best = None
    for p in Polygon(R_[0].exterior).exterior.segmentize(8).coords:
        L = math.dist(p, (c.x, c.y)); u = ((p[0] - c.x) / L, (p[1] - c.y) / L); w = LineString([(p[0] + u[0] * 14, p[1] + u[1] * 14), (c.x, c.y)]).buffer(2.4, cap_style='flat'); v = road.distance(Point(p)) + sum(200 + 9 * g.intersection(w).area for g in rest if g.intersects(w)) + .4 * sum(b['q'].intersection(w).area for b in ST_) / 4.8
        if best is None or v < best[0]: best = (v, w)
    for b in list(ST_):
        k = sorted((g for g in parts_of(b['q'].difference(best[1])) if g.area > 12), key=lambda g: -g.area)
        if k and b['q'].intersects(best[1]): b['q'] = k[0]; SOL.extend({**b, 'q': g} for g in k[1:])
def pl_tag3():
    T = STRtree([b['q'] for b in SOL]); n = 0; k_ = 0
    for e in pl_('stadium'):
        if e.get('n') in NOBOWL: continue
        O = pl_poly(e).buffer(4); P_ = [g for q in pl_('pitch') + pl_('track') for g in [pl_poly(q)] if g.geom_type == 'Polygon' and O.contains(g.centroid)]
        if not P_: continue
        P = max(P_, key=lambda g: g.area); P = Polygon(P.exterior); ST_ = []
        for j in T.query(O):
            b = SOL[j]; q = b['q']
            if q.intersection(O).area < .7 * q.area or q.area < 170 or b['mh'] > 1 or b['c'] == 'stone' or q.distance(P) > 40 or q.difference(P).area < 100: continue
            b['c'] = 'ware'; b['sty'] = ('stand', 'lit_ware'); b['pit'] = P; b['h'] = max(11., min(36., b['h'] if b['h'] not in (5, 16) else 13 + q.area ** .5 / 14)); b['roof'] = None; b['plq'] = e; n += 1; ST_.append(b)
        pl_wayin(ST_, P)
    drop = set()
    for e in pl_('chim') + pl_('tank') + pl_('shel'):
        g = pl_poly(e).buffer(.5); drop |= {j for j in T.query(g) if SOL[j]['q'].intersection(g).area > .7 * SOL[j]['q'].area}
    for e in pl_('stage'):                                 # on the building it is in, or, for a dot on the map, the building round the dot
        g = pl_poly(e); c = g.representative_point(); best = None
        for j in T.query(g.buffer(3)):
            if j in drop: continue
            b = SOL[j]; a = b['q'].intersection(g).area if g.geom_type == 'Polygon' else 1 if b['q'].distance(g) < .5 else 0
            if a > 0 and b['mh'] < 1 and b['c'] != 'roof' and not b.get('x') and 'stage' not in b and (best is None or a > best[0]): best = (a, b)
        if best: best[1]['stage'] = e; PL_STAGE.append(best[1]); k_ += 1
    for k in ('faith', 'stn'):                             # mosques, temples and synagogues; the small stations' own buildings
        for e in pl_(k):
            g = pl_poly(e); best = None
            for j in T.query(g):
                b = SOL[j]; a = b['q'].intersection(g).area
                if j in drop or a < .5 * b['q'].area or a < 50 or b['mh'] > 1 or b['c'] == 'roof' or b.get('x') or b['h'] > (24 if k == 'faith' else 13) or 'stage' in b or b.get('sty', ('',))[0] in ('boat', 'church', 'stand'): continue
                if best is None or a > best[0]: best = (a, b)
            if best and k == 'faith': best[1]['faith'] = e; PL_FAITH.append(best[1])
            elif best: b = best[1]; b['c'] = 'ware'; b['sty'] = ('stn', 'lit_ware'); b['h'] = max(6.4, b['h']); b['stn'] = e; b['roof'] = None; PL_STNS.append(b)
    if drop: SOL[:] = [b for j, b in enumerate(SOL) if j not in drop]
    log('places: stands', n, 'theatres, museums, libraries and the like', k_)
PLF['stand'] = lambda *a: None
def pl_stand(b):
    q, H, P = b['q'], b['h'], b['pit']; D_ = P.distance; T_ = L_('lit_stand'); G_ = L_('wall_grey'); V = [c for r_ in [q.exterior, *q.interiors] for c in r_.coords]; ds = [D_(Point(c)) for c in V]; d0, d1 = min(ds), max(ds); d1 = max(d1, d0 + 6); Hs = min(H - 4.2, 1.2 + (d1 - d0) * .62); tint = int(b['tint'] * .9)
    y_ = lambda x, z: 1.2 + max(0., min(1., (D_(Point(x, z)) - d0) / (d1 - d0))) * (Hs - 1.2); ring = P.exterior; tw = 7.; n = max(1, math.ceil((d1 - d0) / tw)); st = (d1 - d0) / n; prev = P.buffer(d0) if d0 > .01 else P
    for k in range(n):                                     # the seats, in belts seven metres deep, full of people
        a = d0 + k * st; belt = P.buffer(a + st + (.05 if k == n - 1 else 0), quad_segs=6).difference(prev).intersection(q); prev = P.buffer(a + st, quad_segs=6)
        for pc in parts_of(belt):
            if pc.area < .5: continue
            pc = pc.simplify(.15); x0, z0, x1, z1 = pc.bounds; m = 24
            for i in range(int(x0 // m), int(x1 // m) + 1):
                for j in range(int(z0 // m), int(z1 // m) + 1):
                    for c in parts_of(pc.intersection(shapely.box(i * m, j * m, i * m + m, j * m + m))):
                        if c.area < .2: continue
                        o = ring.project(c.centroid); w = lambda x, z, o=o: (lambda s: o + (s - o + ring.length / 2) % ring.length - ring.length / 2)(ring.project(Point(x, z)))
                        st_slope(T_, tri(c), y_, lambda x, z, a=a: (w(x, z) / 16, 1 - (1 - max(0., min(1., (D_(Point(x, z)) - a) / st))) / 4 * .97 - .004), tint=126, flag=8)
    for a, c, L, nx, nz in st_ring_edges(q):
        m_ = max(1, round(L / 8))
        for i, j in st_cut_edge(a, c, L, m_):
            mx, mz = (i[0] + j[0]) / 2, (i[1] + j[1]) / 2; dm = D_(Point(mx, mz)); do = D_(Point(mx + nx, mz + nz)) - dm; l = L / m_; u = R.random()
            if do < -.55 or dm < d0 + 1.5: wall(T_, i, j, 0, 1.25, SB(1, u, u + l / 16), lap=False, flag=8); continue                      # hoardings along the touchline
            back = do > .55; top = H if back else max(y_(*i), y_(*j)) + 1.2; hb = min(4., top)
            wall(T_, i, j, 0, hb, SB(2, u, u + l / 16), lap=False, g='s', tint=tint, flag=3)
            if top > hb: wall(G_, i, j, hb, top, (0, .22, l / 4, .22 + (top - hb) / 4), lap=False, g='s', tint=tint)
            if back and top > hb + 5: st_bar((i[0] + nx * .3, i[1] + nz * .3), (j[0] + nx * .3, j[1] + nz * .3), H - 1.6, H + .5, .5, T_, SB(3, u, u + l / 16), flag=3)
            if not back: quad(G_, (j[0], top, j[1]), (i[0], top, i[1]), (i[0] - nx * .3, top, i[1] - nz * .3), (j[0] - nx * .3, top, j[1] - nz * .3), (0, .3, l / 4, .35), tint=tint)
            elif b['plq'].get('s') != 'x': [box(L_('river_bits'), i[0] + nx * .35, 0, i[1] + nz * .35, .5, H, .5, 0, sw('char'), g='s', skip='tb')] if R.random() < .6 else None
    if q.area > 400 and d1 - d0 > 9:                        # the roof: over the back two thirds, lamps along its lip
        cut_ = P.buffer(d0 + (d1 - d0) * .3, quad_segs=5); rf = q.buffer(.4).difference(cut_).simplify(.2)
        for c in pl_chunks(rf): flat(L_('felt'), tri(c), H + .1, tint=84); st_tris(L_('canopy_under'), tri(c), H - .25, up=False, flag=6, tint=100)
        for r_ in parts_of(rf):
            for a, c, L, nx, nz in st_ring_edges(r_):
                m_ = max(1, round(L / 8))
                for i, j in st_cut_edge(a, c, L, m_):
                    mx, mz = (i[0] + j[0]) / 2, (i[1] + j[1]) / 2; u = R.random(); do = D_(Point(mx + nx, mz + nz)) - D_(Point(mx, mz))
                    wall(T_, i, j, H - 1.3, H + .5, SB(3, u, u + L / m_ / 16), lap=False, g='s', flag=8)
                    if do < -.5 and R.random() < .35: LIGHTS.append((mx + nx * 14, mz + nz * 14, 7.5, 2600, .9, .95, 1., 44))
    else: flat(L_('felt'), tri(q), 0, tint=60)
PLR['stand'] = pl_stand
def pl_chunks(g, m=48):
    x0, z0, x1, z1 = g.bounds; return [c for i in range(int(x0 // m), int(x1 // m) + 1) for j in range(int(z0 // m), int(z1 // m) + 1) for c in parts_of(g.intersection(shapely.box(i * m, j * m, i * m + m, j * m + m))) if c.area > .1]
def pl_station(b, a, c, y0, y1, front, maj, free_, r):    # the small stations: arched windows in brick or stone, the same hand as the big ones
    L = math.dist(a, c); k = dict(tint=min(132, b['tint'] + 8), warm=b['warm'], flag=3)
    if y0 > 1 or not free_ or L < 2.6: tiled(L_('tb_stone'), a, c, y0, y1, tint=k['tint'], warm=k['warm']); return
    n = max(1, round(L / 6.2)); T_ = L_('lit_stn_front' if front or b['stn']['i'] % 3 == 0 else 'lit_stn_side'); hb = min(y1 - y0, 7.4)
    for p, q in st_cut_edge(a, c, L, n): wall(T_, p, q, y0, y0 + hb, (0, 0, 1, 1), **k)
    if y1 - y0 > hb + .1: tiled(L_('tb_stone'), a, c, y0 + hb, y1, tint=k['tint'], warm=k['warm'])
PLF['stn'] = pl_station
def pl_front(b):                                           # the wall of a building that people come to: long, on the street, nothing in its way
    best = None; q = b['q']
    for a, c, L, nx, nz in st_ring_edges(q.simplify(.4)):
        if L < 4.5: continue
        m = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2); K = [at(m[0] + nx * d, m[1] + nz * d) for d in (1.2, 2.5, 4, 6, 8, 11, 15, 20)]; s = next((i for i, k in enumerate(K) if k == 3), 9)
        if s < 3: continue
        v = min(L, 24) + (14 if 1 in K[:s] else 0) + (6 if 1 in K[:min(s, 5)] else 0) + (4 if K[2] == 0 else 0)
        if best is None or v > best[0]: best = (v, a, c, L, nx, nz, m)
    return best
def pl_stages():
    T_ = L_('lit_stage'); n = {}; rm = STRtree([LineString([(r_[0], r_[1]), (r_[0] + r_[3] * math.cos(r_[2]), r_[1] - r_[3] * math.sin(r_[2]))]) for r_ in ROOMS]) if ROOMS else None
    for b in PL_STAGE:
        f = pl_front(b); e = b['stage']; t = e.get('t'); R_ = PL_R(e)
        if f is None or b.get('sty', ('',))[0] in ('boat', 'church', 'stand'): continue
        _, a, c, L, nx, nz, m = f; H = b['h']; r = math.atan2(-(c[1] - a[1]), c[0] - a[0]); P = lambda u, d=.05: ((a[0] + c[0]) / 2 + (c[0] - a[0]) / L * u + nx * d, (a[1] + c[1]) / 2 + (c[1] - a[1]) / L * u + nz * d); n[t] = n.get(t, 0) + 1
        clear = lambda u, w: rm is None or not len(rm.query(Point(P(u)).buffer(w), 'intersects'))
        W3 = lambda i, u0, u1, y0, y1, d=.06, fl=0, uv=None, **k: wall(T_, P(u0, d), P(u1, d), y0, y1, uv or PB(i), lap=False, flag=fl, **k)
        deep = next((d for d in (2.4, 1.7, 1.1) if all(at(*P(u, d + .5)) in (0, 4) for u in (-3, 0, 3))), 0)
        if t in ('theatre', 'cinema', 'venue', 'arts', 'hall'):
            w = min(L - .6, 11. if t != 'arts' else 6.); y0 = 3.35
            if deep and w > 3 and H > 5:                    # the canopy with its bulbs, and what is on tonight
                k = max(1, round(w / 4)); d = deep; yt = 4.25
                for i in range(k): u0, u1 = -w / 2 + w * i / k, -w / 2 + w * (i + 1) / k; wall(T_, P(u0, d), P(u1, d), y0, yt, PB(0), lap=False, flag=8, g='s'); quad(T_, *[(p[0], y0 + .02, p[1]) for p in (P(u0, d), P(u0, .0), P(u1, .0), P(u1, d))][::-1], PB(1), flag=8); quad(T_, *[(p[0], y0 + .02, p[1]) for p in (P(u0, d), P(u0, .0), P(u1, .0), P(u1, d))], PB(1), flag=8)
                for s in (-1, 1): p, q_ = P(s * w / 2, 0), P(s * w / 2, d); (lambda i, j: wall(T_, i, j, y0, yt, PB(0, 0, 0, .55, 1), lap=False, flag=8, g='s'))(*((p, q_) if s < 0 else (q_, p)))
                quad(L_('felt'), *[(p[0], yt - .1, p[1]) for p in (P(-w / 2, d), P(w / 2, d), P(w / 2, 0), P(-w / 2, 0))], (0, 0, 1, 1), tint=80); LIGHTS.append((*P(0, d * .7), 3.0, 620, 1, .84, .56, 18))
                if t == 'cinema' and H > 7.4: wall(T_, P(-min(w, 6) / 2, .3), P(min(w, 6) / 2, .3), yt + .3, yt + .3 + min(w, 6) / 2, PB(7), lap=False, flag=8, g='s'); box(L_('river_bits'), *(P(0, .14)[0], yt + .25, P(0, .14)[1]), min(w, 6) + .1, min(w, 6) / 2 + .1, .26, r, sw('char'), g='s')
                elif t in ('theatre', 'venue') and H > 9: [W3(R_.choice((2, 3, 8, 9)), u - .8, u + .8, yt + .6, yt + 3., fl=3) for u in ((-w / 3, w / 3) if w > 7 else (0,))]
            if clear(0, 5.5) and w > 5: W3(4, -1.9, 1.9, PAVE, 3.2, fl=3)
            k = 0
            for u in (-w / 2 + .8, w / 2 - .8, -w / 2 - 1.1, w / 2 + 1.1):
                if abs(u) < L / 2 - .7 and clear(u, 2.2): box(L_('river_bits'), *(P(u, .05)[0], .62, P(u, .05)[1]), 1.36, 2.06, .1, r, sw('amber'), g='d'); W3((2, 3, 8, 9)[(e['i'] + k) % 4], u - .6, u + .6, .7, 2.6, .12, 8); k += 1
        elif t in ('museum', 'gallery', 'court'):
            w = min(L - 1, 26); yb = min(H - .8, 11.); nb = max(2, int(w / 5.5)) if t != 'court' else 0
            if H > 6.5: [W3(5, u - .75, u + .75, max(3.6, yb - 5.2), yb, .32, 3) for i in range(nb) for u in [-w / 2 + w * (i + .5) / nb]]
            if L > 13 and H > 8 and b['q'].area > 420 and all(at(*P(u, 3.4)) in (0, 4) for u in (-4.5, 0, 4.5)) and clear(0, 7):      # a portico with a pediment
                hc = min(7.2, H - 2.2); d = 2.3; S_ = L_('pier_stone'); w = min(12., L - 1)
                for i in range(4): u = -w / 2 + .8 + (w - 1.6) * i / 3; x, z = P(u, d - .5); ring_ = pl_ngon(x, z, .46, 8, .39); pl_ringw(T_, ring_, .5, hc, PB(12, .3, 0, .5, 1), g='s', flag=3); box(S_, x, 0, z, 1.15, .55, 1.15, r, fit=2.6, g='s', skip='b', flag=3); box(S_, x, hc - .3, z, 1.15, .32, 1.15, r, fit=2.6, g='s', flag=3); solid(x, z, 1., 1., r, 0, hc)
                x, z = P(0, d / 2 + .05); box(S_, x, hc, z, w + .4, .8, d + .3, r, fit=2.6, g='s', flag=3); A, B_, C_ = P(-w / 2 - .2, d + .2), P(w / 2 + .2, d + .2), P(0, d + .2); A0, B0, C0 = P(-w / 2 - .2, 0), P(w / 2 + .2, 0), P(0, 0); yh = hc + .8; yp = yh + w * .17; f3 = lambda p, y: (p[0], y, p[1])
                quad(S_, f3(A, yh), f3(B_, yh), f3(C_, yp), f3(C_, yp), (0, 0, w / 2.6, .8, 'gable'), flag=3); quad(S_, f3(B_, yh), f3(B0, yh), f3(C0, yp), f3(C_, yp), (0, 0, .9, 2.2), tint=110); quad(S_, f3(A0, yh), f3(A, yh), f3(C_, yp), f3(C0, yp), (0, 0, .9, 2.2), tint=110)
                for i in range(2): x, z = P(0, d * .5 + .45 - i * .35); box(S_, x, 0, z, w + 1 - i * .7, .17 + i * .16, d + .9 - i * .7, r, fit=2.6, g='s', skip='b'); solid(x, z, w + 1 - i * .7, d + .9 - i * .7, r, -1, .17 + i * .16)
                W3(4, -1.8, 1.8, .33, 3.6, .07, 3); [LIGHTS.append((*P(u, 3.6), .4, 260, 1, .86, .62, 13)) for u in (-w / 3, w / 3)]
            else: LIGHTS.append((*P(0, 1.6), 3.2, 240, 1, .84, .6, 13))
        elif t == 'library':
            k = max(1, min(4, int((L - 1) / 3.4))); [W3(6, u - 1.45, u + 1.45, .75, 3.1, .07, 8) for i in range(k) for u in [(i - (k - 1) / 2) * 3.4] if clear(u, 3.4)]; st_sign(P(0, .12), r, 3.35, 3.2, PB(13, .1, .1, .9, .22), T_, two=False, h=.2, flag=3); LIGHTS.append((*P(0, 1.4), 2.6, 220, 1, .86, .6, 12))
        elif t == 'police':
            for u in (-1.5, 1.5):
                if abs(u) < L / 2: x, z = P(u, .45); box(L_('river_bits'), *(P(u, .22)[0], 3.2, P(u, .22)[1]), .07, .07, .5, r, sw('char')); box(T_, x, 2.75, z, .34, .5, .34, r, PB(10), flag=8)
            LIGHTS.append((*P(0, 1.2), 2.8, 210, .35, .5, 1, 13)); clear(0, 3) and W3(14, -1.3, 1.3, PAVE, 2.6, .07, 3)
        elif t == 'fire':
            k = max(1, min(5, int((L - 1) / 4.3))); [W3(11, u - 1.95, u + 1.95, PAVE, 4.2, .08, 3) for i in range(k) for u in [(i - (k - 1) / 2) * 4.3] if clear(u, 3.6)]; LIGHTS.append((*P(0, 2), 4.2, 360, 1, .7, .5, 16))
    log('places: fronts', n)
def pl_taper(layer, x, z, r0, r1, y0, y1, n=10, ts=4., **k):            # a round thing that narrows on its way up
    a, b = pl_ngon(x, z, r0, n), pl_ngon(x, z, r1, n); l = 2 * math.pi * r0 / n
    for i in range(n): j = (i + 1) % n; quad(layer, (a[j][0], y0, a[j][1]), (a[i][0], y0, a[i][1]), (b[i][0], y1, b[i][1]), (b[j][0], y1, b[j][1]), (i * l / ts, 0, (i + 1) * l / ts, (y1 - y0) / ts), **k)
def pl_works():                                            # factory chimneys, storage tanks, park shelters
    n = [0, 0, 0]
    for e in pl_('chim'):
        g = pl_poly(e); h = e.get('h') or 24.; R_ = max(.7, min(3.4, math.sqrt(g.area / math.pi))); x, z = g.centroid.x, g.centroid.y
        if h > 99 or not all(at(x + math.cos(k) * R_, z + math.sin(k) * R_) in (0, 3, 4) for k in range(7)): continue            # the four at Battersea are built with the power station
        n[0] += 1; pl_taper(L_('stock'), x, z, R_, R_ * .66, 0, h, g='s', tint=104); [pl_taper(L_('stock'), x, z, R_ * f, R_ * f, h - a, h - b, g='d', tint=84) for f, a, b in ((.8, 2.2, 1.7), (.78, .6, 0.))]; pl_taper(L_('pier_stone'), x, z, R_ * 1.16, R_ * 1.1, 0, 1.6, ts=2.6, g='s', tint=110); flat(L_('river_bits'), tri(Polygon(pl_ngon(x, z, R_ * .78, 10))), h - .05, tint=40); solid(x, z, R_ * 1.8, R_ * 1.8, 0, -1, h)
        for t in range(3): a = t * 2.1; pl_tube((x + math.cos(a) * R_, h * .5, z + math.sin(a) * R_), (x + math.cos(a) * R_ * .7, h - 3, z + math.sin(a) * R_ * .7), .07, 'char')
    for e in pl_('tank'):
        g = pl_poly(e); R_ = math.sqrt(g.area / math.pi); x, z = g.centroid.x, g.centroid.y; h = min(16., e.get('h') or max(4., min(11., R_ * 1.5)))
        if not all(at(x + math.cos(k) * R_, z + math.sin(k) * R_) in (0, 3, 4) for k in range(7)): continue
        n[1] += 1; m = 12 if R_ < 6 else 18; q = pl_ngon(x, z, R_, m); l = 2 * math.pi * R_ / m; pl_ringw(L_('wall_grey'), q, 0, h, (0, 0, l / 3, h / 3), g='s', tint=138); [pl_ringw(L_('wall_grey'), pl_ngon(x, z, R_ + .07, m), h * f, h * f + .22, (0, 0, l / 3, .06), g='d', tint=96) for f in (.02, .33, .66, .965)]; flat(L_('felt'), tri(Polygon(q)), h, tint=120); st_cover(Polygon(q), -1, h, 0, .3)
        a = e['i'] % 6; c, s_ = math.cos(a), math.sin(a); P = lambda u, v: (x + c * u - s_ * v, z + s_ * u + c * v); [pl_tube((*P(R_ + .3, v)[:1], .2, P(R_ + .3, v)[1]), (P(R_ + .3, v)[0], h + 1, P(R_ + .3, v)[1]), .06, 'amber') for v in (-.25, .25)]; [pl_tube((P(R_ + .3, -.25)[0], .5 + i * .5, P(R_ + .3, -.25)[1]), (P(R_ + .3, .25)[0], .5 + i * .5, P(R_ + .3, .25)[1]), .05, 'amber') for i in range(int(h * 2))]
    for e in pl_('shel'):
        g = pl_poly(e); x, z, L, W, r = pl_obb(g); P = pl_at(x, z, r); y = 2.45
        if not all(at(*P(u, v)) in (0, 3, 4) for u in (-L / 2, 0, L / 2) for v in (-W / 2, W / 2)) or min(L, W) < 1.6: continue
        n[2] += 1; W_ = L_('river_bits'); k = max(1, round(L / 2.6)); D3 = L_('deck'); flat(L_('slabs_hs'), tri(g), PAVE + .02, tint=112)
        for i in range(k + 1):
            for v in (-1, 1): c = P(-L / 2 + .12 + (L - .24) * i / k, v * (W / 2 - .12)); box(W_, *(c[0], PAVE, c[1]), .13, y, .13, r, sw('oak'), g='d', skip='tb'); solid(*c, .16, .16, r, 0, y)
        c = P(0, -W / 2 + .1); box(D3, c[0], PAVE, c[1], L, 1.5, .08, r, fit=2.4, g='s', skip='b', tint=112); solid(*c, L, .16, r, 0, 1.6); c = P(0, -W / 2 + .5); box(D3, c[0], PAVE + .4, c[1], L - .5, .07, .44, r, fit=2.4, g='d', tint=140); solid(*c, L - .5, .44, r, 0, .47)
        C = [P(u, v) for u, v in ((-L / 2 - .4, W / 2 + .4), (L / 2 + .4, W / 2 + .4), (L / 2 + .4, -W / 2 - .4), (-L / 2 - .4, -W / 2 - .4))]; o = max(0, L / 2 - W / 2); T1, T2 = P(-o, 0), P(o, 0); H = y + PAVE + min(1.7, W * .42); f = lambda p, h: (p[0], h, p[1]); y0 = y + PAVE; sl = W / 2 / 4 * 1.2; tl = L_('slate') if 'slate' in ORDER else L_('felt')
        quad(tl, f(C[0], y0), f(C[1], y0), f(T2, H), f(T1, H), (0, 0, L / 4, sl)); quad(tl, f(C[2], y0), f(C[3], y0), f(T1, H), f(T2, H), (0, 0, L / 4, sl)); quad(tl, f(C[1], y0), f(C[2], y0), f(T2, H), f(T2, H), (0, 0, W / 4, sl, 'gable')); quad(tl, f(C[3], y0), f(C[0], y0), f(T1, H), f(T1, H), (0, 0, W / 4, sl, 'gable')); st_tris(D3, tri(Polygon(C)), y0, up=False, flag=5, tint=90)
    log('places: chimneys, tanks, park shelters', n)
def pl_plinth(k, x, z, r, h, i):                           # memorial crosses, obelisks, inscribed stones, and modern sculpture. A few shapes each, chosen by where it stands
    S_ = L_('pier_stone'); B = lambda w, y0, y1, d=None, t=124, **o: box(S_, x, PAVE + y0, z, w, y1 - y0, d or w, r, fit=2.6, g='d', tint=t, **o); c, s_ = math.cos(r), math.sin(r); P = lambda u, v=0.: (x + u * c + v * s_, z - u * s_ + v * c); M = L_('river_bits')
    if k == 'cross':
        B(2.6, 0, .22); B(1.9, .22, .44); B(1.1, .44, 1.5); B(.8, 1.5, 1.66, t=140); pl_taper(S_, x, z, .24, .17, PAVE + 1.66, PAVE + 4.4, 8, 2.6, g='d', tint=134); box(S_, x, PAVE + 4.4, z, .3, 1.35, .24, r, fit=2.6, g='d', tint=138); box(S_, x, PAVE + 4.95, z, 1.05, .3, .22, r, fit=2.6, g='d', tint=138)
        for u in (-.42, 0, .42): p = P(u, .72); box(M, p[0], PAVE + .44, p[1], .34, .1, .34, r, sw('red'), g='d')
        solid(x, z, 1.9, 1.9, r, 0, 4)
    elif k == 'obelisk':
        H = min(14., h or 6. + i % 3); w = H * .11; B(w * 3.2, 0, .3); B(w * 2.2, .3, 1.7); B(w * 2.5, 1.7, 1.86, t=140); a, b = (pl_ngon(x, z, w * f, 4, .785 - r) for f in (.95, .62)); y0, y1 = PAVE + 1.86, PAVE + H
        for j in range(4): q = (j + 1) % 4; quad(S_, (a[q][0], y0, a[q][1]), (a[j][0], y0, a[j][1]), (b[j][0], y1, b[j][1]), (b[q][0], y1, b[q][1]), (0, 0, w / 2, H / 2.6), g='s', tint=(126, 112, 134, 118)[j]); quad(S_, (b[q][0], y1, b[q][1]), (b[j][0], y1, b[j][1]), (x, y1 + w, z), (x, y1 + w, z), (0, 0, .2, .3, 'gable'), g='d', tint=130)
        solid(x, z, w * 2.4, w * 2.4, r, 0, H)
    elif k == 'stone':
        B(1.5, 0, .2, .9); B(.95, .2, 1.75, .34, t=132); a, b = P(-.38, .182), P(.38, .182); wall(M, a, b, PAVE + .6, PAVE + 1.5, sw('char'), lap=False, g='d'); a, b = P(-.32, .19), P(.32, .19); [wall(M, a, b, PAVE + 1.36 - .16 * j, PAVE + 1.41 - .16 * j, sw('amber'), lap=False, g='d', tint=110) for j in range(4)]; solid(x, z, 1.3, .8, r, 0, 1.8)
    else:
        H = min(7., h or 2.6 + i % 3 * .5); m = i % 5; col = ('red', 'char', 'white', 'blue', 'amber', 'lilac', 'redwood')[i // 5 % 7]; B(1.7, 0, .35); y = PAVE + .35; R_ = H / 2.3
        if m == 0:                                          # a big hoop
            pts = [(P(math.cos(t) * R_), y + R_ + math.sin(t) * R_ + .1) for t in np.linspace(-1.57, 4.71, 15)]; [pl_tube((a[0], ya, a[1]), (b[0], yb, b[1]), .26, col, 90 + 8 * (j % 4)) for j, ((a, ya), (b, yb)) in enumerate(zip(pts, pts[1:]))]
        elif m == 1: [box(M, x, y + j * H / 4, z, H * .3 * (1 - j * .12), H / 4, H * .3 * (1 - j * .12), r + j * .42, sw(col), g='d', tint=128 - j * 10) for j in range(4)]                                # a stack of blocks, each turned a little
        elif m == 2:                                        # three leaning blades
            for j in range(3): p, q = P((j - 1) * .5, 0), P((j - 1) * .95, .2 * (j - 1)); [pl_tube((p[0] + o, y, p[1]), (q[0] + o, y + H * (.7 + .15 * j), q[1]), .2, col, 100 + 14 * j) for o in (0, .12)]
        elif m == 3:                                        # a ball that has rolled to a stop
            R_ = min(1.1, H * .3); ys = np.linspace(-1.5, 1.5, 7); [pl_taper(M, x, z, max(.02, math.cos(a) * R_), max(.02, math.cos(b) * R_), y + R_ + math.sin(a) * R_, y + R_ + math.sin(b) * R_, 10, 40., g='d', tint=int(84 + 40 * j / 6)) for j, (a, b) in enumerate(zip(ys, ys[1:]))] if 0 else [box(M, x, y + R_ + math.sin(a) * R_ - .001, z, 2 * math.cos((a + b) / 2) * R_ * .92, (math.sin(b) - math.sin(a)) * R_, 2 * math.cos((a + b) / 2) * R_ * .92, r + j * .39, sw(col), g='d', tint=int(84 + 40 * j / 6)) for j, (a, b) in enumerate(zip(ys, ys[1:]))]
        else: [box(M, *(P(u * H * .3)[0], y, P(u * H * .3)[1]), .3, H * .8, .3, r, sw(col), g='d', tint=104) for u in (-1, 1)]; box(M, x, y + H * .8, z, H * .85, .34, .42, r + .12, sw(col), g='d', tint=134)                                       # two posts and a lintel, called something like Untitled
        solid(x, z, 1.7, 1.7, r, 0, min(4, H))
def pl_stations():                                         # a canopy, a clock and the word TRAINS on the street side of every small station
    n = 0
    for b in PL_STNS:
        f = pl_front(b)
        if f is None: continue
        _, a, c, L, nx, nz, m = f; H = b['h']; r = math.atan2(-(c[1] - a[1]), c[0] - a[0]); P = lambda u, d=.05: (m[0] + (c[0] - a[0]) / L * u + nx * d, m[1] + (c[1] - a[1]) / L * u + nz * d); n += 1; w = min(L - .5, 13.); d = next((d for d in (2.2, 1.5) if all(at(*P(u, d + .4)) in (0, 4) for u in (-w / 2, 0, w / 2))), 0)
        if d and w > 3.4 and H > 5.5:
            y = 3.5; C = [P(-w / 2, d), P(w / 2, d), P(w / 2, 0), P(-w / 2, 0)]; g = Polygon(C); st_tris(L_('stn_glass'), tri(g), y + .1, flag=6, tint=120); st_tris(L_('stn_glass'), tri(g), y + .06, up=False, flag=6, tint=128); st_bar(P(-w / 2, d), P(w / 2, d), y - .22, y + .16, .1, L_('lit_stn_bits'), BC(6), flag=0)
            for i in range(round(w / 3) + 1): u = -w / 2 + .1 + (w - .2) * i / round(w / 3); p, q = P(u, 0), P(u, d); st_bar(p, q, y - .1, y + .05, .07, L_('river_bits'), DARKM, flag=0); pl_tube((p[0], y - 1., p[1]), (q[0], y - .1, q[1]), .06, 'char')
            for sd in (-1, 1): st_bar(P(sd * w / 2, 0), P(sd * w / 2, d), y - .22, y + .16, .08, L_('lit_stn_bits'), BC(6), flag=0)
        wn = min(5.2, w * .7); st_sign(P(0, .16), r, 4.0, wn, SN(SNN.index('TRAINS')), L_('lit_stn_names'), two=False, flag=2, th=.12)
        if H > 6.2: wall(L_('lit_stn_bits'), P(-.62, .14), P(.62, .14), 4.5, 5.74, BC(0), lap=False, flag=8)
        LIGHTS.append((*P(0, max(.8, d * .7)), 3.1, 420, 1, .86, .6, 15))
    if PL_STNS: log('places: small stations', n)
def pl_dome(x, z, R_, y, layer, tint=128, bulge=1.12, n=12):      # rings of a dome that swells a little before it closes to a point, a ball and a spike on top
    K = [(1., 0), (bulge, .28), (bulge * .97, .55), (.82, .88), (.5, 1.18), (.18, 1.38), (.03, 1.56)]
    for i, ((f0, h0), (f1, h1)) in enumerate(zip(K, K[1:])): pl_taper(layer, x, z, R_ * f0, R_ * f1, y + h0 * R_, y + h1 * R_, n, 3., g='s', tint=int(tint * (.86 + .04 * i)), flag=3 if i < 3 else 0)
    t = y + 1.56 * R_; box(L_('river_bits'), x, t - .1, z, .12, max(.9, R_ * .4), .12, 0, sw('amber'), skip='b'); return t + max(.9, R_ * .4)
def pl_faiths():
    n = {}; W_ = L_('river_bits'); S_ = L_('pier_stone')
    for b in PL_FAITH:
        e, q, H = b['faith'], b['q'], b['h']; rel = e.get('r') or ''; x, z, L, W, r = pl_obb(q); c = q.centroid if q.buffer(-2).contains(q.centroid) else q.representative_point(); room = q.exterior.distance(c); f = pl_front(b); n[rel] = n.get(rel, 0) + 1; P = pl_at(c.x, c.y, r); gold = e['i'] % 3 == 0; D_ = W_ if gold else S_; tn = 118 if gold else 150
        dome = lambda x, z, R_, y: pl_dome(x, z, R_, y, S_, 150)
        if room < 1.4: continue
        if rel in ('muslim', 'sikh'):
            R_ = min(6.5, room * .62); pl_taper(S_, c.x, c.y, R_ * 1.08, R_ * 1.02, H - .3, H + R_ * .45, 12, 2.6, g='s', tint=134, flag=3); t = dome(c.x, c.y, R_, H + R_ * .45); LIGHTS.append((c.x + R_ + 2, c.y, H + 1.2, 260, 1, .9, .7, 14))
            if rel == 'muslim': [box(W_, c.x + o * .22, t + .1 + abs(o) * .16, c.y, .1, .34, .08, 0, sw('amber'), skip='') for o in (-1, 0, 1)]
            if room > 4: [dome(*P(i * room * .78, j * room * .78), max(.7, R_ * .24), H + .2) for i in (-1, 1) for j in (-1, 1) if q.contains(Point(P(i * room * .78, j * room * .78)))]
            if rel == 'muslim' and q.area > 220 and f:         # a minaret at the corner by the street
                k = min(q.buffer(-1.5).exterior.coords, key=lambda v: math.dist(v, f[6]) - math.dist(v, (c.x, c.y)) * .6) if q.buffer(-1.5).geom_type == 'Polygon' and not q.buffer(-1.5).is_empty else None
                if k: hm = H + min(22., 7 + q.area ** .5 * .45); pl_taper(S_, *k, 1.25, .95, H - .2, hm, 8, 2.6, g='s', tint=138, flag=3); pl_taper(S_, *k, 1.0, 1.7, hm, hm + .5, 8, 2.6, g='s', tint=146); pl_taper(S_, *k, 1.7, 1.7, hm + .5, hm + 1.3, 8, 2.6, g='s', tint=128); pl_taper(S_, *k, .8, .75, hm + .5, hm + 3.2, 8, 2.6, g='s', tint=138); dome(*k, .95, hm + 3.2); LIGHTS.append((k[0], k[1], hm + 1.8, 200, .6, 1, .7, 12))
        elif rel == 'hindu':                                # a stepped tower, each storey a little smaller, with a gold pot on top
            w = min(9., room * 1.5); y = H - .2
            for i in range(6): h = w * .24; box(S_, c.x, y, c.y, w * (1 - i * .15), h, w * (1 - i * .15), r, fit=2.6, g='s', skip='b', tint=140 - i % 2 * 26, flag=3); box(S_, c.x, y + h - .16, c.y, w * (1 - i * .15) + .4, .2, w * (1 - i * .15) + .4, r, fit=2.6, g='d', tint=150); y += h
            pl_dome(c.x, c.y, w * .12, y, W_, 120); LIGHTS.append((c.x + w * .8, c.y, H + 1, 240, 1, .8, .5, 13))
        elif rel == 'buddhist':                              # three tiers of curling eaves
            w = min(8., room * 1.5); y = H - .2
            for i in range(3): s = w * (1 - i * .24); box(W_, c.x, y, c.y, s * .7, 1.9, s * .7, r, sw('redwood'), g='s', skip='b', flag=3); pl_taper(L_('slates'), c.x, c.y, s * .78, s * .34, y + 1.8, y + 2.7, 4, 4., g='s', tint=120); y += 2.4
            box(W_, c.x, y, c.y, .16, 2., .16, r, sw('amber'), g='s')
        elif f:                                             # synagogues and the rest: a raised gable over the street front with a round window lit from behind
            _, a, d, l, nx, nz, m = f; w = min(l - .4, 9.); u = ((d[0] - a[0]) / l, (d[1] - a[1]) / l); Q = lambda v, o=0.: (m[0] + u[0] * v + nx * o, m[1] + u[1] * v + nz * o); T_ = L_('tb_stone'); rr = math.atan2(-u[1], u[0]); y = H + 1.; st_bar(Q(-w / 2, -.25), Q(w / 2, -.25), H - .1, y, .6, T_, (0, 0, w / 4, .28), flag=3, g='s', tint=140); f3 = lambda p, h: (p[0], h, p[1]); rise = w * .32
            for o, s in ((.05, 1), (-.55, -1)): A, B_ = Q(-w / 2, o), Q(w / 2, o); A, B_ = (A, B_) if s > 0 else (B_, A); M_ = Q(0, o); quad(T_, f3(A, y), f3(B_, y), f3(M_, y + rise), f3(M_, y + rise), (0, 0, w / 4, rise / 4, 'gable'), flag=3, tint=140)
            for s in (-1, 1): A, B_, C_, D0 = Q(s * w / 2, .05), Q(s * w / 2, -.55), Q(0, -.55), Q(0, .05); quad(T_, *([f3(A, y), f3(B_, y), f3(C_, y + rise), f3(D0, y + rise)] if s > 0 else [f3(B_, y), f3(A, y), f3(D0, y + rise), f3(C_, y + rise)]), (0, 0, .15, w / 8), tint=120)
            R_ = min(1.5, w * .17); cy = H - R_ - .5; p = Q(0, .1)
            if H > 6: [quad(W_, (Q(math.cos(t0) * R_, .1)[0], cy + math.sin(t0) * R_, Q(math.cos(t0) * R_, .1)[1]), (Q(math.cos(t1) * R_, .1)[0], cy + math.sin(t1) * R_, Q(math.cos(t1) * R_, .1)[1]), (p[0], cy, p[1]), (p[0], cy, p[1]), (*sw(('amber', 'blue', 'amber', 'red')[i % 4]), 'gable'), flag=8, g='d') for i in range(12) for t0, t1 in [(i * math.pi / 6, (i + 1) * math.pi / 6)]]; LIGHTS.append((*Q(0, 1.6), cy, 180, 1, .8, .5, 11))
    if n: log('places: mosques, temples, synagogues', n)
