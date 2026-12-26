# Part of city.py: what the first block never needed. Footbridges over water, roads carried over other roads, statues on their plinths.
def seg(p): return [(a, b, math.dist(a, b)) for a, b in zip(p, p[1:]) if math.dist(a, b) > .05]
for q in D.get('foot', []):
    p, w = q['p'], q['w']; s0 = 0; l_ = LineString(p); paint(l_.buffer(w / 2, cap_style='flat').intersection(CLIP), 0)
    for a, b, L in seg(p):
        r = math.atan2(-(b[1] - a[1]), b[0] - a[0]); nx, nz = (b[1] - a[1]) / L, -(b[0] - a[0]) / L; mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if q.get('own'):                                   # the Millennium, Golden Jubilee and Hammersmith bridges: a deck and walls to lean on here, the rest is in sights_br.py
            for q_ in chunks(LineString([a, b]).buffer(w / 2 - .02, cap_style='flat').intersection(CLIP)): flat(L_('road_hs' if w > 9 else 'slabs_hs'), tri(q_), PAVE - .008, tint=118 if w > 4.5 else 146)          # paving laid out flat, so it is not stretched along the bridge
            n = math.ceil(L / 24)
            for i in range(n):
                cx, cz = a[0] + (b[0] - a[0]) * (i + .5) / n, a[1] + (b[1] - a[1]) * (i + .5) / n
                if not inb(cx, cz): continue
                box(L_('road_hs' if w > 9 else 'slabs_hs'), cx, -.42, cz, L / n + .05, .45, w, r, g='s', fit=3, tint=118 if w > 4.5 else 142); [solid(cx + nx * sd * (w / 2 - .06), cz + nz * sd * (w / 2 - .06), L / n + .1, .14, r, -1, 1.35) for sd in (-1, 1) if isw(cx + nx * sd * (w / 2 + 1.2), cz + nz * sd * (w / 2 + 1.2))]
            continue
        box(L_('slabs_hs'), mx, -.42, mz, L + .1, .45, w, r, g='s', fit=3, tint=112)
        for sd in (-1, 1):
            x, z = mx + nx * sd * (w / 2 - .06), mz + nz * sd * (w / 2 - .06)
            if not isw(x + nx * sd * 1.2, z + nz * sd * 1.2) and L < 6: continue
            solid(x, z, L + .1, .14, r, -1, 1.35); box(L_('river_bits'), x, 1.05, z, L + .05, .07, .07, r, sw('pale')); n = max(1, round(L / 1.6)); [box(L_('river_bits'), a[0] + (b[0] - a[0]) * (i + .5) / n + nx * sd * (w / 2 - .06), .03, a[1] + (b[1] - a[1]) * (i + .5) / n + nz * sd * (w / 2 - .06), .06, 1.02, .06, r, sw('pale'), skip='tb') for i in range(n)]; box(L_('river_bits'), x, .55, z, L, .04, .03, r, sw('pale'), skip='ew')
    for t in np.arange(14, l_.length - 8, 26) if not q.get('own') else (): c = l_.interpolate(t); isw(c.x, c.y) and box(L_('pier_stone'), c.x, -7, c.y, 1.1, 6.6, min(w, 3), 0, (0, 0, .5, 2.5), g='s', skip='tb', tint=96)
exec(open(HERE + '/city_fly.py', encoding='utf8').read())
NST = 0
for x, z, n_, h_, *k5 in [(4486.2, 444.6, *q[2:]) if q[2] == 'Standing Figure (Man)' and abs(q[0] - 4486.8) < 1 else q for q in D.get('statues', [])]:          # one stood in the doorway of a chicken shop
    if at(x, z) not in (0, 4) or any(at(x + a, z + b) in (1, 2, 3) for a, b in ((1.1, 0), (-1.1, 0), (0, 1.1), (0, -1.1))) or near(x, z, 1.2): continue
    q = road_at(x, z, 40); r = math.atan2(q[1] - x, q[2] - z) if q else 0; NST += 1; k = dict(g='d', tint=112)
    if k5 and k5[0] not in ('man', 'bust'): pl_plinth(k5[0], x, z, r, h_, int(abs(x * 13 + z * 7))); continue          # crosses, obelisks, stones and sculpture (city_places3.py)
    box(L_('pier_stone'), x, PAVE, z, 1.9, .3, 1.9, r, fit=2.6, **k); box(L_('pier_stone'), x, PAVE + .3, z, 1.35, 1.75, 1.35, r, fit=2.6, **k); box(L_('pier_stone'), x, PAVE + 2.05, z, 1.55, .16, 1.55, r, fit=2.6, **k); y = PAVE + 2.21; B_ = dict(g='d', tint=74); c, s_ = math.cos(r), math.sin(r); P = lambda u, v: (x + u * c + v * s_, z - u * s_ + v * c)
    # a bronze figure: rings of eight round a body, arms and a head, so it reads as a person and not as boxes
    rs = random.Random(int(x * 7 + z * 13)); coat = rs.random() < .6; UVB = sw('char')
    def tube_(R_, m_=8):
        for (ya, ua, va, wa, da), (yb, ub, vb, wb, db) in zip(R_, R_[1:]):
            for k_ in range(m_):
                t0, t1 = 2 * math.pi * k_ / m_, 2 * math.pi * (k_ + 1) / m_; A0, A1, B1, B0 = P(ua + math.cos(t0) * wa, va + math.sin(t0) * da), P(ua + math.cos(t1) * wa, va + math.sin(t1) * da), P(ub + math.cos(t1) * wb, vb + math.sin(t1) * db), P(ub + math.cos(t0) * wb, vb + math.sin(t0) * db)
                quad(L_('river_bits'), (A1[0], y + ya, A1[1]), (A0[0], y + ya, A0[1]), (B0[0], y + yb, B0[1]), (B1[0], y + yb, B1[1]), UVB, g='d', tint=int(70 + 34 * max(0, math.sin((t0 + t1) / 2)) + 14 * math.cos(t0)))
    for sd in (-1, 1): tube_([(0, sd * .15, .06, .10, .17), (.1, sd * .15, .02, .085, .11), (.5, sd * .13, .02, .10, .11), (.98, sd * .1, 0, .13, .15)], 6)
    if coat: tube_([(.22, 0, -.05, .33, .22), (.6, 0, -.03, .27, .2), (1.02, 0, 0, .21, .16)])
    tube_([(.94, 0, 0, .21, .16), (1.12, 0, 0, .19, .14), (1.4, 0, .02, .26, .17), (1.55, 0, .01, .25, .15), (1.62, 0, 0, .1, .09), (1.7, 0, .01, .07, .07)]); tube_([(1.68, 0, .02, .07, .08), (1.76, 0, .03, .1, .12), (1.86, 0, .02, .115, .13), (1.95, 0, .01, .08, .09), (1.98, 0, .01, .01, .01)])
    if rs.random() < .3: tube_([(1.89, 0, .02, .22, .22), (1.92, 0, .02, .22, .22), (1.93, 0, .01, .12, .13), (2.06, 0, .01, .11, .12), (2.07, 0, .01, .01, .01)])
    pose = rs.randrange(3)
    for sd in (-1, 1): tube_([(1.0, sd * .34, .1, .05, .06), (1.24, sd * .34, -.01, .065, .07), (1.52, sd * .27, 0, .08, .09)] if sd < 0 or pose == 0 else [(1.18, sd * .12, .27, .05, .05), (1.2, sd * .33, .08, .065, .07), (1.52, sd * .27, 0, .08, .09)] if pose == 1 else [(1.5, sd * .5, .32, .05, .05), (1.44, sd * .38, .14, .06, .07), (1.54, sd * .26, 0, .08, .09)], 6)
    solid(x, z, 1.7, 1.7, r, 0, 4)
log('footbridges', len(D.get('foot', [])), 'flyovers', NFLY, 'statues', NST)
