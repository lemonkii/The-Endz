# Part of city.py, read by city_station.py: one whole station, from its shapes.
def stn_build():
    for s in STN: s['col'] = [len(COL)]; st_stn(s); s['col'].append(len(COL))
    if STN: log('stations built', [s['n'] for s in STN])
def st_stn(s):
    S, SM, SB, out, conc, d, t, r, rt, B, PY, C, EV, up = (s[k] for k in ('S', 'SM', 'SB', 'out', 'conc', 'd', 't', 'r', 'rt', 'B', 'PY', 'C', 'EV', 'up')); al, la, back = s['al'], s['la'], s['back']; R_ = random.Random(len(s['n']) * 7 + 1); B_ = L_('lit_stn_bits'); prep = shapely.prepared.prep; T = lambda u, v, o: (o[0] + d[0] * u + t[0] * v, o[1] + d[1] * u + t[1] * v)
    voids = shapely.union_all([e['void'] for e in s['doors']]); rooms_ = shapely.union_all([e['room'] for e in s['doors']]) if up else Polygon(); other = shapely.union_all([poly(p) for p in D['viaMass']] + [poly(p) for p in D['viaDeck']]).buffer(.05) if up else bed.buffer(2.); po, pOut, pc = prep(other), prep(out.buffer(.3)), prep(conc.buffer(1.)); PLU = shapely.union_all([p.buffer(.4, join_style='mitre') for n, p in s['plat']]).buffer(-.4, join_style='mitre').intersection(S.buffer(.5)); shed = S.difference(conc)
    TRK = shapely.ops.linemerge([LineString(q['p']) for q in D['rail'] if bool(q['v']) == up and len(q['p']) > 1 and LineString(q['p']).distance(S) < 60]); TRK = list(getattr(TRK, 'geoms', [TRK]))
    rem_ = [g for g in parts_of(shed.difference(PLU.buffer(.05)).difference(shapely.union_all(TRK).buffer(1.9)).buffer(-.15).buffer(.35)) if g.distance(PLU) < .6 and g.area / (g.length / 2) < 2.4]          # strips too narrow for a track are paved, level with the platform beside them
    if rem_: PLU = shapely.union_all([PLU, *[g.intersection(shed) for g in rem_]]).buffer(.15, join_style='mitre').buffer(-.15, join_style='mitre')
    # ---- outside walls. Street doors are cut out of them first
    gaps = [(e, LineString([e['P'](0, -e['W'] / 2 + .05), e['P'](0, e['W'] / 2 - .05)]).buffer(2.2, cap_style='flat')) for e in s['doors']]; FR, WL, OPEN_ = [], [], []
    for a, b, L, nx, nz in st_ring_edges(S):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); n = max(1, round(L / 40)) if L > 60 else 1
        for a, b in st_cut_edge(a, b, L, n):
            l = LineString([a, b])
            for g in ([l.difference(shapely.union_all([z for e, z in gaps]))] if any(z.intersects(l) for e, z in gaps) else [l]):
                for k in ([g] if g.geom_type == 'LineString' else getattr(g, 'geoms', [])):
                    if k.length < .05: continue
                    p, q = k.coords[0], k.coords[-1]; h = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); o = Point(h[0] + nx * 1.5, h[1] + nz * 1.5); i_ = Point(h[0] - nx * 1.2, h[1] - nz * 1.2); roofed = pOut.contains(i_); isf = pc.contains(i_) and al(h) < min(x[1] for x in s['heads']) + 40
                    if po.contains(o) and not (isf and not up): OPEN_.append((p, q, nx, nz, roofed))
                    else: (FR if isf else WL).append((p, q, nx, nz, roofed))
    pr = prep(SB.buffer(.3)); Lx = L_('lit_stn_front'), L_('lit_stn_side'), L_('stock'), L_('lit_stone_g'), L_('tb_stone'); ft = EV + 3.; low = HV if up else ROAD
    for k, W_ in ((0, FR), (1, WL)):
        for a, b, nx, nz, roofed in W_:
            L = math.dist(a, b); rr = math.atan2(-(b[1] - a[1]), b[0] - a[0]); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); onb = pr.contains(Point(m[0] - nx * 1., m[1] - nz * 1.)); n = max(1, round(L / 10.6)); ww = L / n; top = ft if k == 0 else EV + .7
            solid(*m, L + .3, .5, rr, HV - 1.2 if onb else -1, top if roofed else HV + 3.2)
            if up and not onb:                              # the part below the tracks
                if k == 0:
                    if L > 3.2: bays(a, b, ROAD, low + 1., 'lit_stone_g', 0, 1, 8, plain='tb_stone', tint=128, flag=3)
                    else: tiled(Lx[4], a, b, ROAD, low + 1., tint=124, flag=3)
                else: tiled(Lx[2], a, b, ROAD, low, tint=116); box(L_('pier_stone'), m[0] + nx * .06, low - .5, m[1] + nz * .06, L, .5, .3, rr, (0, 0, L / 3, .16), g='s', tint=118)
            elif onb: wall(L_('river_bits'), a, b, HV - 1.2, HV + .05, sw('blue'), tint=100)
            if not roofed: box(L_('brick_alley'), m[0] - nx * .15, HV, m[1] - nz * .15, L, .95, .3, rr, (0, 0, L / 2.6, .365), top=(0, 0, L / 2.6, .115), g='s', skip='b', tint=104); continue
            y0 = low + (1. if k == 0 and up else 0); y1 = ft if k == 0 else EV + .7; sh = Lx[k]; v0, v1 = (0., 1.) if k == 0 else (.12 if up else 0., 1.)
            if L > 6.4:                                     # whole bays, seen from the street and from inside
                for p, q in st_cut_edge(a, b, L, n):
                    wall(sh, p, q, y0, y1, (0, v0, 1, v1), flag=3); p2, q2 = (p[0] - nx * .42, p[1] - nz * .42), (q[0] - nx * .42, q[1] - nz * .42); yi = C if k == 0 or not up else HV; wall(sh, q2, p2, yi, EV + .3, (0, v0 + (v1 - v0) * (yi - y0) / (y1 - y0), 1, v0 + (v1 - v0) * (EV + .3 - y0) / (y1 - y0)), lap=False, flag=8 if k == 0 else 7, tint=122 if k == 0 else 108)
            else:
                ly = Lx[4 if k == 0 else 2]; tiled(ly, a, b, y0, y1, flag=3 if k == 0 else 0, tint=124); p2, q2 = (a[0] - nx * .42, a[1] - nz * .42), (b[0] - nx * .42, b[1] - nz * .42); tiled(ly, q2, p2, C if k == 0 or not up else HV, EV + .3, flag=7, lap=False)
            box(Lx[4 if k == 0 else 2] if k == 0 else L_('pier_stone'), m[0] - nx * .2, y1, m[1] - nz * .2, L, .35, .9, rr, (0, 0, L / 4, .09), g='s', skip='', tint=120)
    for e in s['doors']: st_archway(e, ft, ROAD, s['n'], True)
    for a, b, nx, nz, roofed in OPEN_:                      # where the tracks go out: nobody walks past here, and the roof ends in a glazed screen
        L = math.dist(a, b); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); solid(*m, L + .2, .4, math.atan2(-(b[1] - a[1]), b[0] - a[0]), B - .5, B + 9)
    pR = prep(out.buffer(-1.4))
    for a, b, L, nx, nz in st_ring_edges(out):                 # the ends of the roof
        m = ((a[0] + b[0]) / 2 + nx * 1.5, (a[1] + b[1]) / 2 + nz * 1.5)
        if L > .5 and (S.contains(Point(m)) or po.contains(Point(m))):
            for p, q in st_cut_edge(a, b, L, max(1, round(L / 24))): l = math.dist(p, q); [wall(L_('stn_glass'), p2, q2, EV - 1.5, EV + 1.6, (0, 0, l / 6, .52), lap=False, flag=7, tint=140) for p2, q2 in ((p, q), (q, p))]; st_bar(p, q, EV - 1.75, EV - 1.45, .26, B_, BC(6))
    # ---- track bed, concourse floor, platforms
    vf = voids.buffer(.02); cf = conc.difference(vf)
    if up:
        for q in chunks(shed): flat(L_('ballast'), tri(q), HV, tint=104)
        for q in chunks(SB): flat(L_('canopy_under'), tri(q), HV - 1.2, up=False, tint=54)
        st_cover(shed, HV - .5, HV, r, .5, 48)
    for q in chunks(cf): st_tris(L_('stn_floor'), tri(q), C, flag=6)
    if up: st_cover(cf, C - .42, C, r, .3, 40)
    for a, b, L, nx, nz in st_ring_edges(PLU):                 # platform sides and their painted edges
        for p, q in st_cut_edge(a, b, L, max(1, round(L / 24))):
            l = math.dist(p, q); wall(L_('brick_alley'), p, q, B, PY - .12, (0, 0, l / 2.6, .34), lap=False, flag=7, tint=76); wall(L_('pier_stone'), (p[0] + nx * .05, p[1] + nz * .05), (q[0] + nx * .05, q[1] + nz * .05), PY - .12, PY, (0, 0, l / 2.6, .05), lap=False, flag=7, tint=150)
            if L > 7: w = 1.15; p2, q2 = (p[0] - nx * w, p[1] - nz * w), (q[0] - nx * w, q[1] - nz * w); p, q = ((c[0] + nx * .05, c[1] + nz * .05) for c in (p, q)); n = max(1, round(l / 1.6)); u0, v0, u1, v1 = BC(13); [quad(B_, (f[0], PY + .012, f[1]), (g[0], PY + .012, g[1]), (g2[0], PY + .012, g2[1]), (f2[0], PY + .012, f2[1]), (u0, v1, u1, v0), g='d', flag=8, tint=126) for (g, f), (g2, f2) in zip(st_cut_edge(p, q, l, n), st_cut_edge(p2, q2, l, n))]
    for q in chunks(PLU): st_tris(L_('slabs_hs'), tri(q), PY, flag=5, tint=112)
    st_cover(PLU, B - .3, PY, r, .22, 26, over=False)
    if PY - C > .5:                                         # platforms higher than the floor in front of them: one broad step all along their ends, behind the gates
        for a, b, L, nx, nz in st_ring_edges(PLU):
            if L < .6 or nx * d[0] + nz * d[1] > -.45 or not conc.buffer(2.5).contains(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)): continue
            for p, q in st_cut_edge(a, b, L, max(1, round(L / 5))):
                l = math.dist(p, q); m = ((p[0] + q[0]) / 2 + nx * .42, (p[1] + q[1]) / 2 + nz * .42); q_ = math.atan2(-(q[1] - p[1]), q[0] - p[0]); h = (PY - C) / 2; box(L_('pier_stone'), m[0], C, m[1], l, h, .84, q_, (0, 0, l / 2.6, .14), g='d', skip='b', flag=7, tint=140); solid(*m, l, .84, q_, C - .2, C + h)
                e = (m[0] + nx * .36, m[1] + nz * .36); box(B_, e[0], C + h, e[1], l, .012, .1, q_, BC(13), g='d', skip='b', flag=8)
    # ---- shops along the outside walls of the concourse, and what the doors keep clear
    keep = shapely.union_all([*[st_rect(e['P'], -3, e['stair']['u1'] + 9 if up else 12, -e['W'] / 2 - 1.2, e['W'] / 2 + 1.2) for e in s['doors']], LineString(s['H']).buffer(17)]); fl = shapely.union_all([LineString([a, b]).buffer(6.2, cap_style='square', join_style='mitre') for a, b, nx, nz, z in FR]); strip = conc.intersection(fl).difference(keep).buffer(-1.2, join_style='mitre').buffer(1.2, join_style='mitre'); strip = shapely.union_all([g for g in parts_of(strip) if g.area > 45]); inner = conc.difference(strip); pin = prep(inner); sh = 0; SW_ = L_('lit_stn_shop')
    for a, b, L, nx, nz in st_ring_edges(strip):
        m = Point((a[0] + b[0]) / 2 + nx * .5, (a[1] + b[1]) / 2 + nz * .5)
        if not pin.contains(m) or L < .3: continue
        n = int(L / 6.1)
        if n:
            for p, q in st_cut_edge(a, b, L, n):
                l = math.dist(p, q); f = lambda k: (p[0] + (q[0] - p[0]) * k / l, p[1] + (q[1] - p[1]) * k / l); i = (sh * 3 + sh // 4) % 4; sh += 1; e0, e1 = f(l / 2 - 2.85), f(l / 2 + 2.85); wall(SW_, e0, e1, C, C + 3.6, (i % 2 / 2 + .003, .503 - i // 2 / 2, i % 2 / 2 + .497, .997 - i // 2 / 2), lap=False, flag=8)
                for g, h in ((p, e0), (e1, q)): math.dist(g, h) > .05 and wall(L_('tb_stone'), g, h, C, C + 3.6, (0, 0, math.dist(g, h) / 4, .9), lap=False, flag=8, tint=126)
        else: wall(L_('tb_stone'), a, b, C, C + 3.6, (0, 0, L / 4, .9), lap=False, flag=8, tint=126)
        rr = math.atan2(-(b[1] - a[1]), b[0] - a[0]); box(B_, (a[0] + b[0]) / 2 + nx * .1, C + 3.6, (a[1] + b[1]) / 2 + nz * .1, L + .2, .45, .5, rr, BC(7), g='s', flag=8); solid((a[0] + b[0]) / 2 - nx * .2, (a[1] + b[1]) / 2 - nz * .2, L, .4, rr, C - .3, C + 4)
    for q in chunks(strip): st_tris(L_('stn_floor'), tri(q), C + 4.02, flag=5, tint=90)
    # ---- the gate line in front of the platforms
    OUT_ = []                                                # things already standing about, as circles
    clear_ = lambda x, z, m: all(math.hypot(x - a, z - b) > m + c for a, b, c in OUT_)
    G0 = 2.4; hs = [h for h in s['heads'] if conc.buffer(4).contains(Point(back(h[1] - 1, h[0])))]; posts = []; pconc = prep(conc.buffer(-.6))
    for i, (l, a, p, *_) in enumerate(hs):
        w = min(8., max(4.2, p.intersection(LineString([back(a + 14, l - 12), back(a + 14, l + 12)])).length)); posts.append((l - w / 2, l + w / 2, a - G0)); P = lambda v, u=0.: back(a - G0 + u, l + v); n = max(2, int((w - 1.3) / .9)); x0 = -(n * .9 + 1.3) / 2; op = 1 + i % max(1, n - 1); v = x0
        for k in range(n + 1):                              # n slim gates and one wide one that stands open
            c = P(v); box(B_, *(c[0], C, c[1]), .22, 1.05, 1.5, rt, BC(1), top=BC(5), g='d', flag=8); solid(*c, .22, 1.5, rt, C - .2, C + 1.1); g = 1.3 if k == op else .9
            if k < n and k != op: c = P(v + g / 2); box(B_, c[0], C + .28, c[1], g - .22, .72, .05, rt, BC(2), g='d', flag=8, skip='tb'); solid(*c, g, .16, rt, C - .2, C + 1.6)
            v += g
        for k in (-1, 1):                                   # what is left of the platform's width: a glass screen
            u0, u1 = (-w / 2, x0 - .1) if k < 0 else (v - g + .1, w / 2)
            if u1 - u0 > .25: st_bar(P(u0), P(u1), C, C + 1.1, .06, B_, BC(2)); solid(*P((u0 + u1) / 2), u1 - u0, .16, rt, C - .2, C + 1.6)
        q = P(0, 1.2); num = int(''.join(c_ for c_ in s['plat'][[id(z[1]) for z in s['plat']].index(id(p))][0].split(';')[0] if c_.isdigit()) or i + 1); num = num if 0 < num < 33 else i + 1; st_sign(q, rt, C + 3.1, .9, SNO(num), L_('lit_stn_nums'), hang=0, h=1.5); [box(B_, P(k, 1.2)[0], C, P(k, 1.2)[1], .1, 4.75, .1, rt, BC(6), g='d', skip='tb', flag=7) for k in (-.6, .6)]; OUT_.append((*q, 3.6))
    ends = sorted(posts); mid = np.polyfit([h[0] for h in s['heads']], [h[1] for h in s['heads']], 1); row = [((ends[0][0] - 40, float(np.polyval(mid, ends[0][0] - 40)) - G0), (ends[0][0], ends[0][2]))] + [((a[1], a[2]), (b[0], b[2])) for a, b in zip(ends, ends[1:])] + [((ends[-1][1], ends[-1][2]), (ends[-1][1] + 40, float(np.polyval(mid, ends[-1][1] + 40)) - G0))]
    for (l0, a0), (l1, a1) in row:                          # between them, low walls of posters and timetables
        g = LineString([back(a0, l0), back(a1, l1)]).intersection(S.buffer(-.1)); g = max(getattr(g, 'geoms', [g]), key=lambda k: k.length)
        if l1 - l0 < .3 or g.is_empty or g.geom_type != 'LineString' or g.length < .3: continue
        p, q = g.coords[0], g.coords[-1]; L = math.dist(p, q); solid((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, L, .3, math.atan2(-(q[1] - p[1]), q[0] - p[0]), C - .2, C + 2.3); st_bar(p, q, C, C + .5, .22, B_, BC(6)); st_bar(p, q, C + 2.1, C + 2.2, .2, B_, BC(6)); n = max(1, round(L / 1.7))
        for k, (e, f) in enumerate(st_cut_edge(p, q, L, n)): st_bar(e, f, C + .5, C + 2.1, .1, B_, BC(9) if k % 3 == 0 else BC(8, .5 * (k % 2), .5 * (k // 2 % 2), .5 * (k % 2) + .5, .5 * (k // 2 % 2) + .5), flag=8, skip='tb')
    # ---- tracks end in buffers; some have a train in
    run = []; f = ROOT + 'assets/london/world.json'
    if os.path.exists(f): run = [LineString(list(zip(v[::2], v[1::2]))) for v in json.load(open(f))['trains']]; run = [v for v in run if v.distance(S) < 1]
    hl = LineString(s['H']); TG = []; nT = 0; used = []; ty = B + .15
    for l in TRK:
        for e in (0, -1):
            p = Point(l.coords[e])
            if p.distance(hl) > (75 if 'ext' in s['G'] else 22) or not S.buffer(1).contains(p) or any(math.dist((p.x, p.y), v) < 2.4 for v in used): continue
            l_ = l if e == 0 else LineString(l.coords[::-1]); x = l_.intersection(hl.buffer(1.6)); s0 = max([l_.project(Point(c)) for g in getattr(x, 'geoms', [x]) for c in g.coords], default=0.) + 1.2
            if l_.length < s0 + 60 or al(l_.interpolate(s0 + 30).coords[0]) < al(l_.interpolate(s0).coords[0]): continue
            used.append((p.x, p.y)); a, b = l_.interpolate(s0), l_.interpolate(s0 + 1); q = math.atan2(-(b.y - a.y), b.x - a.x); w = lambda u, v: (a.x + math.cos(q) * u + math.sin(q) * v, a.y - math.sin(q) * u + math.cos(q) * v)
            box(B_, a.x, B + .75, a.y, .34, .55, 2.5, q, BC(3), g='d', flag=8); [(box(B_, *(w(0, k)[0], B, w(0, k)[1]), .2, 1.3, .16, q, BC(6), g='d', skip='b', flag=7), box(B_, *(w(-.7, k)[0], B, w(-.7, k)[1]), 1.2, .5, .14, q, BC(6), g='d', skip='b', flag=7)) for k in (-.85, .85)]; solid(a.x, a.y, .5, 2.5, q, B - .1, B + 1.4)
            near_p = [z for n_, z in s['plat'] if z.distance(l_.interpolate(s0 + 40)) < 4]; far = l_.interpolate(min(l_.length - 1, s0 + 60))
            if not near_p or any(v.distance(far) < 1.3 for v in run) or R_.random() < .36: continue
            n = 0
            while n < R_.choice((8, 8, 10)) and s0 + 1.4 + (n + 1) * 20 < l_.length and near_p[0].distance(l_.interpolate(s0 + 1.4 + (n + 1) * 20)) < 3: n += 1
            if n > 1: st_train(l_, s0 + 1.4, n, ty, R_.random() < .3); nT += 1; TG.append(shapely.ops.substring(l_, s0, s0 + 2 + n * 20))
    gp = sorted(ends); gp = [(0, gp[0][0] - 1.6), *gp, (gp[-1][1] + 1.6, 0)]
    for a, b in zip(gp, gp[1:]):                            # a way back up for anyone who steps off between the platforms
        for l in ((a[1] + b[0]) / 2, a[1] + .8, b[0] - .8) if b[0] - a[1] > 2.4 else ((a[1] + b[0]) / 2,):
          h = float(np.interp(l, [k[0] for k in s['heads']], [k[1] for k in s['heads']]))
          for k in range(2): c = back(h + .35 + k * .4, l); y = PY - .34 * (k + 1); box(L_('pier_stone'), c[0], B, c[1], 1.0, y - B, .42, rt, (0, 0, .4, .2), g='d', skip='b', flag=7); solid(*c, 1.0, .42, rt, B - .2, y)
    tl = shapely.union_all([*TG, *run]) if TG or run else LineString()
    for a, b, L, nx, nz in st_ring_edges(PLU):             # and here and there along a platform, where no train stands close
        for k in range(int(L / 22) + (L > 5)):
            t_ = (k + .5) * L / (int(L / 22) + 1); c = (a[0] + (b[0] - a[0]) * t_ / L + nx * .3, a[1] + (b[1] - a[1]) * t_ / L + nz * .3)
            if tl.distance(Point(c)) < 2.0 or not S.buffer(-1).contains(Point(c)) or conc.contains(Point(c)): continue
            q = math.atan2(-(b[1] - a[1]), b[0] - a[0])
            for j in range(2): w = (c[0] + nx * .36 * j, c[1] + nz * .36 * j); y = PY - .34 * (j + 1); box(L_('pier_stone'), w[0], B, w[1], 1.1, y - B, .38, q, (0, 0, .4, .2), g='d', skip='b', flag=7); solid(*w, 1.1, .42, q, B - .2, y)
    # ---- roof: long ridges of glass on iron, columns, ties, lamps
    W_ = 12.; lo_, hi_ = min(map(la, out.exterior.coords)), max(map(la, out.exterior.coords)); a0, a1 = min(map(al, out.exterior.coords)) - 5, max(map(al, out.exterior.coords)) + 5; n0, n1 = math.floor(lo_ / (W_ / 2)), math.ceil(hi_ / (W_ / 2)); RI = 2.4; yf = lambda x, z: EV + .4 + RI * (1 - abs((la((x, z)) / W_) % 1 - .5) * 2); uvf = lambda x, z: (al((x, z)) / 6., (la((x, z)) % (W_ / 2)) / 6.)
    for i in range(n0, n1):
        h = i * W_ / 2; g = Polygon([back(a0, h), back(a1, h), back(a1, h + W_ / 2), back(a0, h + W_ / 2)]).intersection(out)
        for q in chunks(g):
            k = tri(q); st_slope(L_('stn_glass'), k, yf, uvf, tint=128, flag=7); st_slope(L_('stn_glass'), k, lambda x, z: yf(x, z) - .1, uvf, up=False, flag=8, tint=112)
    pv_ = prep(voids.buffer(2.4)); ps = prep(strip.buffer(.7)); pi_ = prep(out.buffer(-1.)); gate = hl.buffer(6.); pg = prep(gate); CO = []
    for n_, p in s['plat']:                                 # along the middle of every platform
        A = [al(c) for c in p.exterior.coords]; m0 = min(A) + 13
        for k in range(int((max(A) - m0) / 18) + 1):
            g = p.intersection(LineString([back(m0 + k * 18, lo_ - 9), back(m0 + k * 18, hi_ + 9)])); g = max(getattr(g, 'geoms', [g]), key=lambda v: v.length) if not g.is_empty else None
            if g is None or g.length < 2.6 or g.length > 26: continue
            c = g.interpolate(.5, normalized=True)
            if pi_.contains(c) and not any(math.dist((c.x, c.y), v) < 7 for v in CO): st_column(c.x, c.y, PY, EV + .1, r); CO.append((c.x, c.y)); OUT_.append((c.x, c.y, .6))
    np_ = len(CO); pk = prep(conc.buffer(-3.))
    for i in range(int(a0 // 18), int(a1 // 18) + 1):
        for j in range(int(lo_ // 18), int(hi_ // 18) + 1):
            c = back(i * 18 + 9, j * 18); q = Point(c)
            if pk.contains(q) and not pv_.contains(q) and not ps.contains(q) and not pg.contains(q): st_column(*c, C, EV + .1, r); CO.append(c); OUT_.append((*c, .8))
    for i in range(int(a0 // 9), int(a1 // 9) + 1):       # ties across under the glass, a lamp under every ridge
        g = LineString([back(i * 9., lo_ - 5), back(i * 9., hi_ + 5)]).intersection(out.buffer(-.3))
        for k in getattr(g, 'geoms', [g]):
            if k.length < 3: continue
            p, q = k.coords[0], k.coords[-1]
            for e, f in st_cut_edge(p, q, k.length, max(1, round(k.length / 60))): st_bar(e, f, EV - .05, EV + .2, .16, B_, BC(6), g='s', skip='')
            for j in range(math.ceil(min(la(p), la(q)) / W_ - .5), math.floor(max(la(p), la(q)) / W_ - .5) + 1) if i % 2 == 0 else ():
                c = back(i * 9., (j + .5) * W_)
                if not pi_.contains(Point(c)): continue
                box(B_, c[0], EV - 2.0, c[1], .7, .22, .7, r, BC(14), top=BC(6), g='d', flag=7); box(B_, c[0], EV - 1.78, c[1], .06, 1.8, .06, r, BC(6), g='d', skip='tb', flag=7)
                if al(c) < float(np.polyval(mid, la(c))) + 12 or (i // 2 + j) % 2 == 0: LIGHTS.append((*c, EV - 2.4, 1150, 1, .92, .78, 26))          # these light the people
    # ---- the street doors: stairs, or a hall with stairs in it
    for e in s['doors'] if up else (): st_door(s, e, voids)
    # ---- what stands about on the concourse
    free_ = prep(inner.buffer(-1.6).difference(voids.buffer(2.2)).difference(gate)); cen = LineString(s['H']).parallel_offset(1, 'left'); spot = []; pc_ = inner.difference(voids.buffer(3)).difference(gate)
    for l in np.arange(lo_, hi_, 3.):
        for a in np.arange(a0, a1, 3.):
            c = back(a, l)
            if free_.contains(Point(c)): spot.append(c)
    R_.shuffle(spot); DD = lambda x, z: min((math.hypot(x - e['P'](8, 0)[0], z - e['P'](8, 0)[1]) for e in s['doors']), default=99)
    def place(rad, ok=lambda c: True):
        for c in spot:
            if clear_(*c, rad) and ok(c): OUT_.append((*c, rad)); return c
    hv = lambda c: float(np.polyval(mid, la(c))) - al(c)   # how far in front of the platforms
    bw = 5.2; nb = max(2, min(5, round((hs[-1][0] - hs[0][0]) / 45))) if len(hs) > 1 else 1
    for i in range(nb):                                     # departure boards, hung in front of the gates
        l = hs[0][0] + (hs[-1][0] - hs[0][0]) * (i + .5) / nb; c = back(float(np.polyval(mid, l)) - 13, l)
        if inner.contains(Point(c)) and not voids.buffer(2).contains(Point(c)):
            for k in (-1, 1): q = T(0, k * (bw / 2 + .05), c); st_sign(q, rt, C + 4.2, bw, (0, .502 if k < 0 else .002, 1, .998 if k < 0 else .498), L_('lit_stn_board'), h=2.6, hang=EV - C - 6.8, flag=8, th=.35)
    c = place(4., lambda c: hv(c) > 22) or place(4.)
    if c:                                                   # the clock everyone meets under: four faces on a post
        box(B_, c[0], C, c[1], 1.3, .7, 1.3, r, BC(7), g='d', flag=8, skip='b'); box(B_, c[0], C + .7, c[1], .3, 2.9, .3, r, BC(6), g='d', skip='tb', flag=7); box(B_, c[0], C + 3.6, c[1], 1.7, 1.7, 1.7, r, BC(0), top=BC(6), g='d', flag=8); solid(*c, 1.3, 1.3, r, C - .2, C + 4)
    ar = inner.area
    for i in range(min(13, max(2, int(ar / 900)))):         # islands: little shops with a front on every side
        c = place(5.6, lambda c: 9 < hv(c))
        if c is None: break
        k = R_.randrange(4); uv = lambda k: (k % 2 / 2 + .003, .503 - k // 2 / 2, k % 2 / 2 + .497, .997 - k // 2 / 2); w_, dp_ = 5.6, 3.6; q = rt if i % 2 else r; box(SW_, c[0], C, c[1], w_, 3.3, dp_, q, uv(k), top=(.01, .52, .03, .54), g='s', skip='tb', flag=8); box(B_, c[0], C + 3.3, c[1], w_ + .5, .2, dp_ + .5, q, BC(6), g='s', flag=7); solid(*c, w_, dp_, q, C - .2, C + 3.5)
    for i in range(min(30, max(3, int(ar / 400)))):         # benches back to back, machines, flowers, a help point
        c = place(2.4); k = i % 6
        if c is None: break
        if k in (0, 2, 4): [(box(B_, *(T(0, sd * .34, c)[0], C + .42, T(0, sd * .34, c)[1]), 2.6, .07, .5, r, BC(4), g='d', flag=8), box(B_, *(T(0, sd * .06, c)[0], C + .5, T(0, sd * .06, c)[1]), 2.6, .5, .06, r, BC(4), g='d', flag=8)) for sd in (-1, 1)]; [box(B_, *(T(u, 0, c)[0], C, T(u, 0, c)[1]), .08, .42, 1.1, r, BC(6), g='d', skip='tb', flag=7) for u in (-1.1, 1.1)]; solid(*c, 2.6, 1.2, r, C - .2, C + .5)
        elif k == 1: [box(B_, *(T(u, 0, c)[0], C, T(u, 0, c)[1]), 1.1, 2.0, .9, r, BC(10), top=BC(5), g='d', skip='b', flag=8) for u in (-1.15, 0, 1.15)]; solid(*c, 3.4, .9, r, C - .2, C + 2)
        elif k == 3: box(B_, c[0], C, c[1], 2.8, 1.25, 1.5, r, BC(11), g='d', skip='b', flag=8); solid(*c, 2.8, 1.5, r, C - .2, C + 1.2)
        else: box(B_, c[0], C, c[1], 1.5, 2.3, .5, rt, BC(15), top=BC(5), g='d', skip='b', flag=8); solid(*c, 1.5, .5, rt, C - .2, C + 2.2)
    for n_, p in s['plat']:                                 # and on the platforms: benches, numbers, timetables
        A = [al(c) for c in p.exterior.coords]
        for k in range(int((max(A) - min(A) - 30) / 36)):
            a = min(A) + 22 + k * 36; g = p.intersection(LineString([back(a, lo_ - 9), back(a, hi_ + 9)])); g = max(getattr(g, 'geoms', [g]), key=lambda v: v.length) if not g.is_empty else None
            if g is None or not 4.4 < g.length < 26 or not pi_.contains(g.interpolate(.5, normalized=True)): continue
            c = g.interpolate(.5, normalized=True); g2 = p.intersection(LineString([back(a + 6, lo_ - 9), back(a + 6, hi_ + 9)])); c2 = max(getattr(g2, 'geoms', [g2]), key=lambda v: v.length).interpolate(.5, normalized=True) if not g2.is_empty else Point(back(a + 6, la((c.x, c.y)))); q = math.atan2(-(c2.y - c.y), c2.x - c.x); c = (c.x, c.y); OUT_.append((*c, 1.6))
            if k % 2 == 0: box(B_, c[0], PY + .42, c[1], 2.6, .07, .52, q, BC(4), g='d', flag=8); [box(B_, c[0] + math.cos(q) * u, PY, c[1] - math.sin(q) * u, .08, .42, .5, q, BC(6), g='d', skip='tb', flag=7) for u in (-1.1, 1.1)]; solid(*c, 2.6, .52, q, B, PY + .5)
            else: box(B_, c[0], PY + .55, c[1], 1.5, 1.5, .16, q, BC(9), g='d', skip='tb', flag=8); [box(B_, c[0] + math.cos(q) * u, PY, c[1] - math.sin(q) * u, .08, 2.1, .1, q, BC(6), g='d', skip='tb', flag=7) for u in (-.75, .75)]; solid(*c, 1.6, .2, q, B, PY + 2.1)
    s['spots'] = [c for c in spot if clear_(*c, .7)]; s['inner'] = pc_; s['trains'] = nT; log(s['n'], 'trains', nT, 'columns', len(CO), 'on platforms', np_, 'shops', sh, 'edges open', len(OPEN_), 'fronts', len(FR), 'walls', len(WL), 'boxes', len(COL))
def st_door(s, e, voids):
    P, ri, rt, C, st = e['P'], e['ri'], e['rt'], s['C'], e['stair']; hh = e.get('hall'); y0 = PAVE + .012; ce = C - .45; W_ = L_('stock'); hole = e['void']; st_stairs(P, ri, rt, st, y0, C)
    if hh: D_, H_ = hh; rm = st_rect(P, .4, D_, -H_, H_)
    else: D_, H_ = st['u1'], st['w'] / 2 + .4; rm = st_rect(P, .4, D_, -H_, H_)
    vc, hw = st['vc'], st['w'] / 2 + .4
    for q in chunks(st_rect(P, -1.2, D_, -H_, H_).difference(TPIT)): st_tris(L_('stn_floor'), tri(q), y0, flag=6)
    for a, b in ((P(D_, -H_), P(.4, -H_)), (P(.4, H_), P(D_, H_)), (P(D_, H_), P(D_, -H_))):      # walls round the hall, facing in
        a, b = b, a; L = math.dist(a, b); rr = math.atan2(-(b[1] - a[1]), b[0] - a[0]); m = P(D_ / 2, 0); nx, nz = (b[1] - a[1]) / L, -(b[0] - a[0]) / L; a, b = (a, b) if nx * (m[0] - a[0]) + nz * (m[1] - a[1]) > 0 else (b, a); nx, nz = (b[1] - a[1]) / L, -(b[0] - a[0]) / L; e_ = (a, b, L, nx, nz, rr)
        if hh and L > D_ - 1 and e.get('shops') and (P(1, -1)[0] - P(1, 0)[0]) * nx + (P(1, -1)[1] - P(1, 0)[1]) * nz < 0: st_hallshops(e, *e_, y0, ce); continue
        wall(L_('tb_stone'), a, b, y0, y0 + 1.1, (0, 0, L / 4, .27), lap=False, flag=8, tint=108); n = max(1, round(L / 6))
        for i, (p, q) in enumerate(st_cut_edge(a, b, L, n)):
            wall(L_('lit_stone_g') if L > 7 and i % 2 == 0 else L_('tb_stone'), p, q, y0 + 1.1, ce, (0, 0, .75, 1) if L > 7 and i % 2 == 0 else (0, 0, 1.4, 1.5), lap=False, flag=8, tint=124)
            if i % 2 and hh: c = ((p[0] + q[0]) / 2 + nx * .06, (p[1] + q[1]) / 2 + nz * .06); k = i // 2 % 2; w0, w1 = ((c[0] + (p[0] - q[0]) / 6 * j, c[1] + (p[1] - q[1]) / 6 * j) for j in (.9, -.9)); wall(L_('lit_stn_bits'), w0, w1, y0 + 1.5, y0 + 3.3, BC(8) if k else BC(9), lap=False, flag=8)
        solid((a[0] + b[0]) / 2 - nx * .2, (a[1] + b[1]) / 2 - nz * .2, L + .4, .4, rr, -1, C - .02)
    for q in chunks(rm.difference(hole)): st_tris(L_('slabs_hs'), tri(q), ce, up=False, flag=6, tint=138)
    rc = list(orient(hole, 1.).exterior.coords)             # the edge of the opening, seen from inside, and the balustrade round it on the floor above
    for a, b, L, nx, nz in st_ring_edges(hole):
        wall(L_('tb_stone'), b, a, ce, C, (0, 0, L / 4, .12), lap=False, flag=8, tint=140); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); top = math.dist(m, P(st['u1'], vc)) < 1.2
        if top: continue
        k = .06; st_rail((a[0] + nx * k, a[1] + nz * k), (b[0] + nx * k, b[1] + nz * k), C)
    if hh:                                                  # columns down the hall, lamps, signs
        for u in np.arange(12.5, D_ - 2, 7.):               # beside the stair, clear of the way in from the door
            for v in (1.75,):
                c = P(u, v)
                if TPIT.distance(Point(c)) > 1.6: st_column(*c, y0, ce, ri, False)
        for u in np.arange(3.5, D_, 6.):
            for v in (-H_ / 2, H_ / 2):
                c = P(u, v)
                if not hole.buffer(.6).contains(Point(c)): box(L_('lit_stn_bits'), c[0], ce - .14, c[1], 2.4, .13, .3, rt, BC(14), top=BC(6), g='d', flag=7)
                LIGHTS.append((*c, ce - .6, 230, 1, .92, .76, 15))
        st_sign(P(st['u0'] - .6, vc), rt, 4.1, 4.4, SN(12), L_('lit_stn_names'), hang=0 if 0 else ce - 4.4, h=.36); st_sign(P(st['u0'] - .6, vc), rt, 3.75, 4.4, SN(SNN.index(s['n'])), L_('lit_stn_names'), h=.3)
        if e.get('tube'): st_sign(P(12.8, -5.6), rt, 4.1, 4.6, SN(13), L_('lit_stn_names'), hang=ce - 4.5, h=.4)
        st_sign(P(1.2, 0), rt, 6.2, 5.2, SN(11), L_('lit_stn_names'), hang=0, h=.42)
        for v in (-2.2, 2.2) if not e.get('tube') else (): pass
    else: LIGHTS.append((*P(9, 0), ce - .4, 260, 1, .92, .76, 16)); st_sign(P(4.2, 0), rt, 5.6, 4.6, SN(12), L_('lit_stn_names'), hang=C - 1.2 - 5.9, h=.42) if 0 else None
    st_sign(P(st['u1'] + 1.2, vc), rt, C + 3.2, 4.2, SN(11), L_('lit_stn_names'), h=.36); [box(L_('lit_stn_bits'), *(P(st['u1'] + 1.2, vc + k * 2.15)[0], C, P(st['u1'] + 1.2, vc + k * 2.15)[1]), .1, 3.6, .1, rt, BC(6), g='d', skip='tb', flag=7) for k in (-1, 1)]; [solid(*P(st['u1'] + 1.2, vc + k * 2.15), .2, .2, rt, C - .2, C + 3.5) for k in (-1, 1)]
def st_hallshops(e, a, b, L, nx, nz, rr, y0, ce):            # real shops with rooms behind, let into one wall of the hall
    K = e['shops']; w = 6.2; n = len(K); gap = (L - 2.4 - n * w) / n; f = lambda k: (a[0] + (b[0] - a[0]) * k / L, a[1] + (b[1] - a[1]) * k / L); T_ = L_('tb_stone'); pos = 1.2 + gap / 2; last = 0.
    for k_ in K:
        u, v = f(pos), f(pos + w); g0 = f(last); wall(T_, g0, u, y0, 3.4, (0, 0, (pos - last) / 4, .85), lap=False, flag=8, tint=124); solid((g0[0] + u[0]) / 2 - nx * .2, (g0[1] + u[1]) / 2 - nz * .2, pos - last, .4, rr, -1, 7.9); wall(L_('lit_shop_' + k_), u, v, ROAD, 3.4, (0, 0, 1, 1), flag=3)
        ROOMS.append((round(v[0], 3), round(v[1], 3), round(math.atan2(v[1] - u[1], u[0] - v[0]), 4), round(math.dist(u, v), 3), 4.25, k_, 3.4)); solid((u[0] + v[0]) / 2 - nx * .2, (u[1] + v[1]) / 2 - nz * .2, w, .4, rr, 3.0, 7.9); m = ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2); LIGHTS.append((m[0] + nx * 1.1, m[1] + nz * 1.1, 2.3, 60, 1, .86, .62, 9)); DOORS.append(m) if 0 else None; last = pos + w; pos = last + gap
    g0 = f(last); wall(T_, g0, b, y0, 3.4, (0, 0, (L - last) / 4, .85), lap=False, flag=8, tint=124); solid((g0[0] + b[0]) / 2 - nx * .2, (g0[1] + b[1]) / 2 - nz * .2, L - last, .4, rr, -1, 7.9); wall(T_, a, b, 3.4, ce, (0, .85, L / 4, ce / 4), lap=False, flag=8, tint=124); box(L_('lit_stn_bits'), (a[0] + b[0]) / 2 + nx * .1, 3.42, (a[1] + b[1]) / 2 + nz * .1, L, .3, .3, rr, BC(7), g='s', flag=8)
def stn_sweep():                                           # what the map scatters about has no business inside a station
    if not STN: return
    z = shapely.union_all([g for s in STN for g in ([e['room'] for e in s['doors']] if s['up'] else [s['S']]) + [st_rect(e['P'], -11, 0, -e['w'] / 2 - 2, e['w'] / 2 + 2) for e in s['doors']]]).buffer(.5); shapely.prepare(z); own = {id(c) for s in STN for c in COL[s['col'][0]:s['col'][1]]} | {id(c) for c in COL if c[6] > 2.95 and c[5] == -1}; n = 0
    for k, v in PROPS.items(): m = [p for p in v if p[1] > 6 or not z.contains(Point(p[0], p[2]))]; n += len(v) - len(m); PROPS[k] = m
    m = [c for c in COL if id(c) in own or c[2] > 5 or c[3] > 5 or not z.contains(Point(c[0], c[1]))]; n += len(COL) - len(m); COL[:] = m; LAMPS[:] = [l for l in LAMPS if not z.contains(Point(l[0], l[2]))]; log('swept out of the stations', n)
def stn_people():                                          # people on the concourse and the platforms: standing about, and walking between the doors and the trains
    stn_sweep()
    for s in STN:
        R_ = random.Random(5); C, PY, al, la, back = s['C'], s['PY'], s['al'], s['la'], s['back']; sp = s['spots'][:]; R_.shuffle(sp); y = round(C, 2)
        for c in sp[:min(70, len(sp) // 3)]: IDLE.append([round(c[0], 1), round(c[1], 1), round(R_.uniform(-3.1, 3.1), 2), y])
        for l, a, p, *_ in s['heads']:
            A = [al(c) for c in p.exterior.coords]
            for k in range(9):
                g = p.buffer(-1.5).intersection(LineString([back(min(A) + 8 + k * 17 + R_.uniform(-3, 3), -9e4), back(min(A) + 8 + k * 17 + R_.uniform(-3, 3), 9e4)]))
                if not g.is_empty and s['out'].contains(g): c = g.interpolate(R_.random(), normalized=True); q = p.exterior.interpolate(p.exterior.project(c)); IDLE.append([round(c.x, 1), round(c.y, 1), round(math.atan2(q.x - c.x, q.y - c.y), 2), round(PY, 2)])
        pI = shapely.prepared.prep(s['inner'].buffer(-1.0)); E = [e['P'](e['stair']['u1'] + 4 if s['up'] else 8, e['stair']['vc'] if s['up'] else 0) for e in s['doors']]; n = 0; hs = s['heads']; tg = [back(h[1] - 7.5, h[0]) for h in hs]; pts_ = [*E, *tg, *sp[:60]]
        for i, a in enumerate(pts_):
            for b in pts_[i + 1:]:
                if 25 < math.dist(a, b) < 95 and (i < len(E) or R_.random() < .06) and pI.contains(LineString([a, b])) and n < 60: WALK.append([y, *[round(v, 1) for v in (*a, *b)]]); n += 1
        log(s['n'], 'walks', n, 'spots', len(sp))
