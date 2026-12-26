# Part of city.py: the flyovers (tools/osm/flyovers.py has the plan of them all). A deck with its road, walls and underside; solid ramps that start flush with the street; piers; nothing growing up through it.
_flat = []; NFLY = 0; _q0 = quad
def qf(layer, p, uv, up, **k):                             # four corners in order, turned so that the front looks along `up`
    a, b, c = p[0], p[1], p[2]; u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    quad(layer, *(p if sum(x * y for x, y in zip(n, up)) > 0 else (p[1], p[0], p[3], p[2])), uv, **k)
for q in (FL.net() if D.get('fly') else []):
    if q['g'].distance(CLIP) > 12: continue
    NFLY += 1; S_, H_ = q['s'], q['h']; L_f = S_[-1]; TH = .24
    wh = lambda s: min(.95, .12 + min(s if H_[0] < 1 else 99, L_f - s if H_[-1] < 1 else 99) * .16)          # the walls rise out of the ground too
    side = lambda i, sd, off=0.: (lambda p, t, w: (p[0] + t[1] * sd * w, p[1] - t[0] * sd * w))(q['p'][i], q['t'][i], max(0, q['l' if sd > 0 else 'r'][i] - off))
    for i in range(len(S_) - 1):
        (ax, az), (bx, bz) = q['p'][i], q['p'][i + 1]; mx, mz = (ax + bx) / 2, (az + bz) / 2
        if not inb(mx, mz): continue
        L = math.hypot(bx - ax, bz - az) or .1; tx, tz = (bx - ax) / L, (bz - az) / L; r = math.atan2(-tz, tx); h0, h1 = H_[i], H_[i + 1]; ramp = min(h0, h1) < 3.2; lo0, lo1 = (ROAD - .03,) * 2 if ramp else (h0 - 1.25, h1 - 1.25)
        A, B, C, E_ = side(i, 1), side(i + 1, 1), side(i + 1, -1), side(i, -1); P3 = lambda p, y: (p[0], y, p[1]); wl, wr = (q['l'][i] + q['l'][i + 1]) / 2, (q['r'][i] + q['r'][i + 1]) / 2
        if wl + wr > .15:
            qf(L_('road_hs'), [P3(E_, h0), P3(C, h1), P3(B, h1), P3(A, h0)], (0, 0, 1, 1), (0, 1, 0), flag=1); _flat.append((Polygon([A, B, C, E_]).buffer(0), min(h0, h1), ramp))
            if not ramp: qf(L_('wall_grey'), [P3(E_, lo0), P3(C, lo1), P3(B, lo1), P3(A, lo0)], (0, 0, L / 4, (wl + wr) / 4), (0, -1, 0), tint=62)
            o = (wl - wr) / 2; solid(mx + tz * o, mz - tx * o, L + .06, wl + wr, r, 0 if ramp else min(lo0, lo1), (h0 + h1) / 2)
            for j, j2 in ((i, i - 1), (i + 1, i + 2)):       # where the solid ramp ends and the open part begins: its end wall
                if not ramp and 0 <= j2 < len(H_) and min(H_[j], H_[j2]) < 3.2: d_ = 1 if j2 > j else -1; qf(L_('wall_grey'), [P3(side(j, -1), ROAD), P3(side(j, 1), ROAD), P3(side(j, 1), H_[j] - 1.2), P3(side(j, -1), H_[j] - 1.2)], (0, 0, (wl + wr) / 3, 1), (-tx * d_, 0, -tz * d_), tint=78)
        for sd, kw, p0, p1 in ((1, 'wl', A, B), (-1, 'wr', E_, C)):
            nx, nz = tz * sd, -tx * sd; on = q[kw][i] or q[kw][i + 1]; k0, k1 = (wh(S_[i]), wh(S_[i + 1])) if on else (0, 0); u_ = S_[i] / 4
            qf(L_('wall_grey'), [P3(p0, lo0), P3(p1, lo1), P3(p1, h1 + k1), P3(p0, h0 + k0)], (u_, .3, u_ + L / 4, .3 + min(.6, (h0 - lo0 + k0) / 4)), (nx, 0, nz), tint=96)
            if not on: continue
            i0, i1 = side(i, sd, TH), side(i + 1, sd, TH); qf(L_('wall_grey'), [P3(i0, h0), P3(i1, h1), P3(i1, h1 + k1), P3(i0, h0 + k0)], (u_, .3, u_ + L / 4, .5), (-nx, 0, -nz), tint=88); qf(L_('wall_grey'), [P3(p0, h0 + k0), P3(p1, h1 + k1), P3(i1, h1 + k1), P3(i0, h0 + k0)], (u_, .3, u_ + L / 4, .35), (0, 1, 0), tint=112)
            solid((p0[0] + p1[0]) / 2 - nx * .1, (p0[1] + p1[1]) / 2 - nz * .1, L + .1, .3, r, min(lo0, lo1), max(h0, h1) + max(k0, k1) + .05)
        if int(S_[i + 1] / 11) != int(S_[i] / 11) and wl > 2 and wr > 2: d0, d1 = (ax + tx * .4, az + tz * .4), (ax + tx * min(L - .1, 2.4), az + tz * min(L - .1, 2.4)); y0, y1 = h0 + (h1 - h0) * .16 + .012, h0 + (h1 - h0) * min(1, 2.4 / L) + .012; qf(L_('paint_hs'), [(d0[0] - tz * .06, y0, d0[1] + tx * .06), (d1[0] - tz * .06, y1, d1[1] + tx * .06), (d1[0] + tz * .06, y1, d1[1] - tx * .06), (d0[0] + tz * .06, y0, d0[1] - tx * .06)], WHI, (0, 1, 0), g='p')
        if int(S_[i + 1] / 20) != int(S_[i] / 20) and min(h0, h1) > 4.4 and at(mx, mz) != 1 and wl + wr > 3: o = (wl - wr) / 2; X_, Z_ = mx + tz * o, mz - tx * o; box(L_('wall_grey'), X_, ROAD, Z_, 1.0, h0 - 1.2 - ROAD, min((wl + wr) * .5, 5), r, (0, .25, .25, .95), g='s', skip='tb', tint=92); solid(X_, Z_, 1.0, min((wl + wr) * .5, 5), r, 0, h0 - 1.2)
if _flat:                                                  # lamps, trees and street furniture that would stand in a ramp or come up through a deck
    _ft = STRtree([g for g, h, k in _flat]); _TALL = ('lamp_', 'tree_'); gone_ = []
    def _hit(n, x, z): p = Point(x, z).buffer(1.2 if n.startswith('tree_') else .5); return any(_flat[j][2] or n.startswith(_TALL) for j in _ft.query(p, 'intersects'))
    for n in list(PROPS):
        keep = []
        for v in PROPS[n]: (gone_ if _hit(n, v[0], v[2]) else keep).append(v)
        PROPS[n] = keep
    if gone_:
        _gt = STRtree([Point(v[0], v[2]) for v in gone_]); _g = lambda x, z, d=.7: len(_gt.query(Point(x, z).buffer(d), 'intersects')) > 0
        COL[:] = [c for c in COL if not (max(c[2], c[3]) < 5 and c[5] < 1 and c[6] < 9 and _g(c[0], c[1], .35) and _hit('', c[0], c[1]) or min(c[2], c[3]) < .7 and max(c[2], c[3]) < .8 and _g(c[0], c[1], .5))]
        LAMPS[:] = [l for l in LAMPS if not _g(l[0], l[2], 1.6)]; LIGHTS[:] = [l for l in LIGHTS if not (l[2] > 4 and _g(l[0], l[1], 1.6))]
    log('flyovers', NFLY, 'cleared off them', len(gone_))
