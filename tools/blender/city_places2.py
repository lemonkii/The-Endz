# Part of city.py: more places by kind (see city_places.py): sports pitches, running tracks, playgrounds, bandstands, gasholders, fountains, burial grounds, churches.
def pl_ok(x, z): return at(x, z) in (0, 4)
def pl_line(P, u0, v0, u1, v1, w=.1, col=None, y=GREEN + .016):
    a, b = P(u0, v0), P(u1, v1); L = math.dist(a, b); w = max(w, .1)
    if L < .02 or not (pl_ok(*a) and pl_ok(*b)): return
    nx, nz = -(b[1] - a[1]) / L * w / 2, (b[0] - a[0]) / L * w / 2; q = [(a[0] - nx, y, a[1] - nz), (b[0] - nx, y, b[1] - nz), (b[0] + nx, y, b[1] + nz), (a[0] + nx, y, a[1] + nz)]; o = R.random(); quad(L_('paint_hs'), q[3], q[2], q[1], q[0], (o, .62, o + L / 3, .66) if col is None else (o, .86, o + L / 3, .9), g='p', tint=150, flag=3)
def pl_arc(P, u, v, r, a0, a1, w=.07, n=None, col=None):
    n = n or max(5, int(abs(a1 - a0) * r / 1.3)); q = [(u + math.cos(a0 + (a1 - a0) * k / n) * r, v + math.sin(a0 + (a1 - a0) * k / n) * r) for k in range(n + 1)]; [pl_line(P, *i, *j, w, col) for i, j in zip(q, q[1:])]
def pl_rect(P, u0, v0, u1, v1, w=.07, col=None): [pl_line(P, *q, w, col) for q in ((u0, v0, u1, v0), (u1, v0, u1, v1), (u1, v1, u0, v1), (u0, v1, u0, v0))]
def pl_post(x, z, h, col='white', t=.1, y=GREEN, hit=True): box(L_('river_bits'), x, y, z, t, h, t, 0, sw(col), skip='b'); solid(x, z, max(.16, t), max(.16, t), 0, y - .2, y + h) if hit else 0
def pl_tube(a, b, t=.07, col='white', tint=128):          # a pole between two points in space: a thin box if level or upright, else two crossed strips
    L = math.dist((a[0], a[2]), (b[0], b[2]))
    if L < .01: box(L_('river_bits'), a[0], min(a[1], b[1]), a[2], t, abs(b[1] - a[1]), t, 0, sw(col), skip='tb', tint=tint); return
    if abs(a[1] - b[1]) < .01: box(L_('river_bits'), (a[0] + b[0]) / 2, a[1] - t / 2, (a[2] + b[2]) / 2, L, t, t, math.atan2(-(b[2] - a[2]), b[0] - a[0]), sw(col), skip='ew', tint=tint); return
    nx, nz = -(b[2] - a[2]) / L * t / 2, (b[0] - a[0]) / L * t / 2
    for s in (1, -1): q = [(a[0] + nx * s, a[1] - t / 2, a[2] + nz * s), (b[0] + nx * s, b[1] - t / 2, b[2] + nz * s), (b[0] + nx * s, b[1] + t / 2, b[2] + nz * s), (a[0] + nx * s, a[1] + t / 2, a[2] + nz * s)]; quad(L_('river_bits'), *(q if s > 0 else (q[1], q[0], q[3], q[2])), sw(col), g='d', tint=tint)
    quad(L_('river_bits'), (a[0] + nx, a[1] + t / 2, a[2] + nz), (b[0] + nx, b[1] + t / 2, b[2] + nz), (b[0] - nx, b[1] + t / 2, b[2] - nz), (a[0] - nx, a[1] + t / 2, a[2] - nz), sw(col), g='d', tint=tint)
MESH_V = lambda k: (1 - (k + 1) / 4 + .004, 1 - k / 4 - .004)
def pl_net(a, b, y0, y1, k, scale=5., hit=True, th=.1, **o):
    L = math.dist(a, b)
    if L < .1: return
    v = MESH_V(k); pl_two(L_('cut_mesh'), a, b, y0, y1, (0, v[0], max(.05, L / scale), v[1]), g='c', **o)
    if hit: solid((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, L, th, math.atan2(-(b[1] - a[1]), b[0] - a[0]), y0 - .1, y1)
def pl_goal(P, u, sd, w, h, d, n=1):                       # posts, bar, net; sd = which way is behind it
    A, B_ = P(u, -w / 2), P(u, w / 2); C, D__ = P(u + sd * d, -w / 2), P(u + sd * d, w / 2)
    if not all(pl_ok(*q) for q in (A, B_, C, D__)): return
    for q in (A, B_): pl_post(*q, h, 'white', .11)
    pl_tube((*A[:1], GREEN + h, A[1]), (*B_[:1], GREEN + h, B_[1]), .11); v = MESH_V(1); s = 4.6; M = L_('cut_mesh'); hb = h * .82
    pl_net(C, D__, GREEN, GREEN + hb, 1, s); [pl_net(i, j, GREEN, GREEN + hb, 1, s) for i, j in ((A, C), (B_, D__))]; q = [(A[0], GREEN + h, A[1]), (B_[0], GREEN + h, B_[1]), (D__[0], GREEN + hb, D__[1]), (C[0], GREEN + hb, C[1])]; [quad(M, *f, (0, v[0], w / s, v[0] + (v[1] - v[0]) * min(1, d / 1.2)), g='c') for f in (q, q[::-1])]
def pl_hoop(P, u, sd):                                     # basketball: post behind the line, board, ring
    c = P(u + sd * 1.1, 0)
    if not pl_ok(*c): return
    pl_post(*c, 3.4, 'char', .16); a, b = P(u + sd * .05, -.9), P(u + sd * .05, .9); e = P(u + sd * 1.1, 0); f = P(u, 0); pl_tube((e[0], GREEN + 3.3, e[1]), (f[0], GREEN + 3.3, f[1]), .1, 'char'); st_bar(a, b, GREEN + 2.9, GREEN + 3.95, .06, L_('river_bits'), sw('white'), flag=0); a, b = P(u - sd * .02, -.3), P(u - sd * .02, .3); st_bar(a, b, GREEN + 3.05, GREEN + 3.5, .05, L_('river_bits'), sw('red'), flag=0)
    q = [P(u - sd * (.42 + math.cos(k * math.pi / 3) * .24), math.sin(k * math.pi / 3) * .24) for k in range(6)]; [pl_tube((*i[:1], GREEN + 3.05, i[1]), (*j[:1], GREEN + 3.05, j[1]), .035, 'red') for i, j in zip(q, q[1:] + q[:1])]
def pl_football(P, L, W, w=.1, goals=True):
    L -= 1; W -= 1; pl_rect(P, -L / 2, -W / 2, L / 2, W / 2, w); pl_line(P, 0, -W / 2, 0, W / 2, w); k = min(1., L / 100, W / 62); pl_arc(P, 0, 0, max(2.5, 9.15 * k), 0, 2 * math.pi, w)
    for s in (-1, 1):
        if L > 60: pl_rect(P, s * L / 2, -20.2 * k, s * (L / 2 - 16.5 * k), 20.2 * k, w); pl_rect(P, s * L / 2, -9.2 * k, s * (L / 2 - 5.5 * k), 9.2 * k, w); pl_arc(P, s * (L / 2 - 11 * k), 0, 9.15 * k, *((math.pi - .92, math.pi + .92) if s > 0 else (-.92, .92)), w)
        else: r = min(W * .36, 7); pl_arc(P, s * L / 2, 0, r, *((math.pi / 2, math.pi * 1.5) if s > 0 else (-math.pi / 2, math.pi / 2)), w)
        if goals: pl_goal(P, s * L / 2, s, 7.32 if L > 80 else 5. if L > 48 else 3.6, 2.44 if L > 80 else 2.1, 1.1 if L < 60 else 1.6)
def pl_tennis(P, L, W, R_, x, z, r):                       # as many courts as fit, side by side
    al_, ac = (L, W) if L >= 30 or W < 24 else (L, W); nl = max(1, round(W / 17.5)) if L < 48 else max(1, round(L / 17.5)); turn = L >= 48 and W > 22             # turn: the courts run across the long side
    n = nl if turn or L < 48 else 1; run, sp = (W, L / n) if turn else (L, W / n); k = min(1., (run - .3) / 23.8, (sp - .3) / 11.); k = max(.45, k); a, b, c, s_ = 11.885 * k, 5.485 * k, 6.4 * k, 4.115 * k
    for i in range(n):
        o = -(n - 1) / 2 * sp + i * sp; Q = (lambda u, v, o=o: P(v + o, u)) if turn else (lambda u, v, o=o: P(u, v + o)); pl_rect(Q, -a, -b, a, b, .06); [pl_line(Q, -a, v, a, v, .06) for v in (-s_, s_)]; [pl_line(Q, u, -s_, u, s_, .06) for u in (-c, c)]; pl_line(Q, -c, 0, c, 0, .06); i0, i1 = Q(0, -b - .5), Q(0, b + .5)
        if pl_ok(*i0) and pl_ok(*i1): [pl_post(*q, 1.1, 'char', .09) for q in (i0, i1)]; pl_net(i0, i1, GREEN + .02, GREEN + .98, 2, 6.)
def pl_basket(P, L, W, w=.06, col=None, hoops=True):
    L = min(L - 1.5, 28.); W = min(W - 1., 15.); half = L < 17; k = min(1, W / 15.); ends = (-1, 1) if not half else (1,); pl_rect(P, -L / 2, -W / 2, L / 2, W / 2, w, col); R3 = min(6.7 * k, W / 2 - .3)
    if not half: pl_line(P, 0, -W / 2, 0, W / 2, w, col); pl_arc(P, 0, 0, 1.8 * k, 0, 2 * math.pi, w, col=col)
    for s in ends:
        pl_rect(P, s * L / 2, -2.45 * k, s * (L / 2 - 5.8 * k), 2.45 * k, w, col); pl_arc(P, s * (L / 2 - 5.8 * k), 0, 1.8 * k, 0, 2 * math.pi, w, col=col); pl_arc(P, s * (L / 2 - 1.5), 0, R3, *((math.pi / 2, math.pi * 1.5) if s > 0 else (-math.pi / 2, math.pi / 2)), w, col=col); [pl_line(P, s * L / 2, v, s * (L / 2 - 1.5), v, w, col) for v in (-R3, R3)]
        if hoops: pl_hoop(P, s * (L / 2 - 1.2), s)
def pl_netball(P, L, W, w=.06):
    L = min(L - 1.5, 30.5); W = min(W - 1, 15.25); pl_rect(P, -L / 2, -W / 2, L / 2, W / 2, w); [pl_line(P, s * L / 6, -W / 2, s * L / 6, W / 2, w) for s in (-1, 1)]; pl_arc(P, 0, 0, .45, 0, 6.29, w, 8)
    for s in (-1, 1): pl_arc(P, s * L / 2, 0, W * .32, *((math.pi / 2, math.pi * 1.5) if s > 0 else (-math.pi / 2, math.pi / 2)), w); c = P(s * L / 2, 0); pl_ok(*c) and (pl_post(*c, 3.05, 'white', .08), pl_tube((c[0], GREEN + 3.02, c[1]), (*P(s * (L / 2 - .4), 0)[:1], GREEN + 3.02, P(s * (L / 2 - .4), 0)[1]), .05, 'red'))
def pl_table(x, z, r):
    B = L_('river_bits'); P = pl_at(x, z, r); box(B, x, GREEN + .68, z, 2.74, .08, 1.52, r, sw('blue'), top=sw('blue')); pl_net(P(0, -.8), P(0, .8), GREEN + .76, GREEN + .92, 2, 3., False); [box(B, *(P(u, 0)[0], GREEN, P(u, 0)[1]), .16, .68, 1.0, r, sw('stone'), skip='tb') for u in (-.8, .8)]; solid(x, z, 2.7, 1.5, r, 0, .8)
def pl_ramps(g, x, z, L, W, r, R_):                         # a skate park: banks and boxes, in concrete with steel edges
    C = L_('wall_grey'); P = pl_at(x, z, r); K = lambda u, v: g.buffer(-.4).contains(Point(P(u, v)))
    for s in (-1, 1):
        w = W * .55; n = 6; u = s * (L / 2 - 2.6)
        if not all(K(u + a, b) for a in (-2, 2) for b in (-w / 2, w / 2)): continue
        for i in range(n): c = P(u + s * (i * .5 - 1.25), 0); h = 1.5 * ((i + 1) / n) ** 1.7; box(C, c[0], GREEN, c[1], .52, h, w, r, (0, .3, .13, .5), top=(0, .3, .13, .3 + w / 4), g='s', skip='b', tint=112); solid(*c, .52, w, r, -.5, GREEN + h)
        a, b = P(u + s * 1.5, -w / 2), P(u + s * 1.5, w / 2); pl_net(a, b, GREEN + 1.5, GREEN + 2.5, 3, 5.)
    for k in range(max(1, int(L * W / 130))):
        u, v = R_.uniform(-L * .28, L * .28), R_.uniform(-W * .3, W * .3); h = R_.choice((.35, .45, .6)); l, w = R_.uniform(2, 4.4), R_.uniform(.8, 2)
        if K(u - l / 2, v) and K(u + l / 2, v): c = P(u, v); box(C, c[0], GREEN, c[1], l, h, w, r, (0, .3, l / 4, .42), top=(0, .3, l / 4, .3 + w / 4), g='s', skip='b', tint=128); solid(*c, l, w, r, -.5, GREEN + h); st_bar(P(u - l / 2, v - w / 2), P(u + l / 2, v - w / 2), GREEN + h - .03, GREEN + h + .03, .07, L_('river_bits'), sw('amber'), flag=0)
def pl_fence(U, h=3., k=0, gates=2, scale=9., sign=None):  # round one or more courts that lie together, with ways in
    for g in parts_of(U):
        E = sorted(st_ring_edges(g.simplify(.6)), key=lambda e: -e[2]); long = [e for e in E if e[2] > 6]; gs = {id(e) for e in long[:max(gates, sum(e[2] > 32 for e in long))]} if long else set()
        for e in E:
            a, b, L, nx, nz = e; ok = [pl_ok(a[0] + (b[0] - a[0]) * t + nx * .1, a[1] + (b[1] - a[1]) * t + nz * .1) for t in (.02, .5, .98)]
            pc = [(0, L)] if id(e) not in gs else [(0, L / 2 - 1.4), (L / 2 + 1.4, L)]
            for s0, s1 in pc:
                n = max(1, round((s1 - s0) / 12)); f = lambda s: (a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L)
                for i in range(n):
                    p, q = f(s0 + (s1 - s0) * i / n), f(s0 + (s1 - s0) * (i + 1) / n); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                    if not (pl_ok(*p) and pl_ok(*q) and pl_ok(*m)) or PL_WALLS(m, 0.05): continue
                    pl_net(p, q, GREEN, GREEN + h, k, scale)
            if id(e) in gs and h > 2: [box(L_('river_bits'), *(f(L / 2 + s * 1.4)[0], GREEN, f(L / 2 + s * 1.4)[1]), .1, h, .1, 0, sw('char'), skip='tb') for s in (-1, 1)]
            if id(e) in gs and sign is not None and e is long[0]: c = f(L / 2 + 2.9); st_sign((c[0] + nx * .08, c[1] + nz * .08), math.atan2(-(b[1] - a[1]), b[0] - a[0]), GREEN + 1.5, 2.4, PN(sign), L_('lit_boat_names'), h=.3, flag=0)
def PL_WALLS(p, d): return any(_fl[i].distance(Point(p)) < d for i in _ft.query(Point(p).buffer(d + .3)))
def pl_mast(x, z, h=9., tx=None, tz=None, wt=1500):         # a floodlight on a pole
    if not pl_ok(x, z): return
    pl_post(x, z, h, 'char', .2); r = math.atan2(tx - x, tz - z) if tx is not None else 0; box(L_('river_bits'), x, GREEN + h, z, 1.5, .5, .3, r, sw('char')); a, b = (x - math.cos(r) * .7 + math.sin(r) * .17, z + math.sin(r) * .7 + math.cos(r) * .17), (x + math.cos(r) * .7 + math.sin(r) * .17, z - math.sin(r) * .7 + math.cos(r) * .17); wall(L_('lit_stage'), a, b, GREEN + h + .06, GREEN + h + .44, PB(15), lap=False, g='d')
    LIGHTS.append((x + math.sin(r) * 5, z + math.cos(r) * 5, 6.5, wt, .92, .95, 1., 36))
def pl_sport():
    HARD = []; n = {}
    for e in pl_('pitch'):
        g = pl_poly(e); s, f = e.get('s', ''), e.get('f', ''); k = pl_surface(e, g); c_ = g.representative_point()
        if g.geom_type != 'Polygon' or g.area < 12 or not pl_ok(c_.x, c_.y): continue
        x, z, L, W, r = pl_obb(g); P = pl_at(x, z, r); R_ = PL_R(e); A = g.area; first = s.split(';')[0]; PL_ZONE.append(g.buffer(-.3))
        if first in ('table_tennis',):
            m = max(1, min(8, int(A / 18))); [pl_table(*q, r) for i in range(m) for q in [P((i - (m - 1) / 2) * 4.4, 0)] if g.buffer(.5).contains(Point(q))]; kind_ = 'tables'
        elif first in ('skateboard', 'bmx', 'roller_skating', 'scooter'): pl_ramps(g, x, z, L, W, r, R_); kind_ = 'skate'
        elif first == 'cricket_nets' or 'nets' in s:
            m = max(1, round(W / 3.7)); [pl_net(P(-L / 2 + .4, -W / 2 + W * i / m), P(L / 2 - 2.5, -W / 2 + W * i / m), GREEN, GREEN + 3.4, 1, 6.) for i in range(m + 1)]; pl_net(P(-L / 2 + .4, -W / 2), P(-L / 2 + .4, W / 2), GREEN, GREEN + 3.4, 1, 6.); kind_ = 'nets'
            for i in range(m): v = -W / 2 + W * (i + .5) / m; pl_line(P, -L / 2 + 2, v - 1.2, -L / 2 + 2, v + 1.2, .06); [pl_post(*P(-L / 2 + 1.2, v + j * .12), .72, 'straw', .05, hit=False) for j in (-1, 0, 1)]
        elif first == 'cricket' or first in ('baseball', 'softball', 'rounders'):      # the square, mown short, and the stumps
            q = Polygon([P(-10, -5), P(10, -5), P(10, 5), P(-10, 5)]); q = q.intersection(g); flat(L_('lit_boathouse') if 0 else L_('turf'), tri(q), GREEN + .010, g='p', tint=150, warm=190); pl_rect(P, -10, -1.5, 10, 1.5, .06); kind_ = 'cricket'
            for sd in (-1, 1): [pl_post(*P(sd * 10, j * .115), .72, 'straw', .05, hit=False) for j in (-1, 0, 1)]; pl_line(P, sd * 8.8, -1.8, sd * 8.8, 1.8, .06)
            o = g.buffer(-3); o = max(parts_of(o), key=lambda t: t.area, default=None)
            if o is not None: c = o.exterior; m = int(c.length / 9); [pl_line(lambda a, b: (a, b), *c.interpolate(i / m, normalized=True).coords[0], *c.interpolate((i + .35) / m, normalized=True).coords[0], .1) for i in range(m)]
        elif first in ('bowls', 'croquet', 'boules', 'petanque'):
            kind_ = 'bowls'; o = g.buffer(-1.2); [pl_line(lambda a, b: (a, b), *a, *b, .3, 1) for a, b, l, nx, nz in st_ring_edges(o)]; m = max(1, int(W / 5.5))
            for i in range(m + 1): [pl_post(*P(sd * (L / 2 - 1), -W / 2 + W * i / m), .35, 'white', .16, hit=False) for sd in (-1, 1)]
            for i in range(m): c = P(R_.uniform(-L * .3, L * .3), -W / 2 + W * (i + .5) / m); [box(L_('river_bits'), c[0] + R_.uniform(-1, 1), GREEN, c[1] + R_.uniform(-1, 1), .14, .12, .14, 0, sw(R_.choice(('dark', 'redwood', 'white'))), skip='b') for _ in range(4)]
        elif 'rugby' in first or first == 'american_football' or first == 'gaelic_games':
            l, w = min(L - 4, 120), min(W - 3, 70); kind_ = 'rugby'; pl_rect(P, -l / 2, -w / 2, l / 2, w / 2, .1); [pl_line(P, u * l, -w / 2, u * l, w / 2, .1) for u in (-.42, -.2, 0, .2, .42)]
            for sd in (-1, 1): a, b = P(sd * l * .42, -2.8), P(sd * l * .42, 2.8); pl_ok(*a) and pl_ok(*b) and ([pl_post(*q, 8.5, 'white', .13) for q in (a, b)], pl_tube((a[0], GREEN + 3, a[1]), (b[0], GREEN + 3, b[1]), .11))
        elif 'hockey' in first:
            l, w = min(L - 4, 91.4), min(W - 3, 55); kind_ = 'hockey'; pl_rect(P, -l / 2, -w / 2, l / 2, w / 2); [pl_line(P, u * l, -w / 2, u * l, w / 2) for u in (-.25, 0, .25)]; HARD.append(g)
            for sd in (-1, 1): pl_arc(P, sd * l / 2, 0, min(14.6, w * .27), *((math.pi / 2, math.pi * 1.5) if sd > 0 else (-math.pi / 2, math.pi / 2)), .08); pl_goal(P, sd * l / 2, sd, 3.66, 2.14, 1.2)
        elif first == 'tennis' or first == 'padel' or first == 'badminton': pl_tennis(P, L, W, R_, x, z, r); HARD.append(g); kind_ = 'tennis'
        elif first == 'netball': pl_netball(P, L, W); HARD.append(g); kind_ = 'netball'
        elif first in ('volleyball', 'beachvolleyball'): l, w = min(L - 2, 18), min(W - 2, 9); pl_rect(P, -l / 2, -w / 2, l / 2, w / 2); a, b = P(0, -w / 2 - .5), P(0, w / 2 + .5); [pl_post(*q, 2.5, 'char', .1) for q in (a, b)]; pl_net(a, b, GREEN + 1.4, GREEN + 2.4, 2, 6., False); kind_ = 'volley'
        elif 'basketball' in first and 'soccer' not in s: pl_basket(P, L, W); HARD.append(g); kind_ = 'basket'
        elif first in ('equestrian', 'climbing', 'chess', 'running', 'archery', 'golf'): kind_ = 'plain'
        elif 'soccer' in s or 'football' in s or 'five' in s or A > 1500 and L < W * 2.6:
            kind_ = 'football'; pl_football(P, L, W, .1 if L > 60 else .08)
            if L < 62 and k != 'g': HARD.append(g)
            if 'basketball' in s and L < 50: pl_basket(P, L, W, .05, 1)
        elif A > 90 and L < W * 3: kind_ = 'mixed'; pl_basket(P, L, W); L > 24 and W > 12 and pl_arc(P, 0, 0, min(W * .3, 4), 0, 6.29, .06, col=1); HARD.append(g)
        else: kind_ = 'plain'
        n[kind_] = n.get(kind_, 0) + 1
        if k in 'tbp' and A > 500 or 'soccer' in s and k == 't':
            for u, v in ((-.36, -.5), (.36, .5)) if A < 1600 else ((-.36, -.5), (.36, -.5), (-.36, .5), (.36, .5)): c = P(u * L, v * W - (.6 if v > 0 else -.6)); pl_mast(*c, 9. if A < 3000 else 13., x, z, 1300 if A < 3000 else 2400)
    if HARD:
        U = shapely.union_all([g.buffer(2.2, join_style='mitre') for g in HARD]).buffer(-1.9, join_style='mitre').intersection(CLIP.buffer(-1)); shapely.prepare(U); [pl_fence(g, 3., 0, 2, sign=(24 + int(abs(g.area)) % 4 * 0 + (3 if g.area < 900 else 4)) if 200 < g.area else None) for g in parts_of(U) if g.area > 60]
    for e in pl_('track'):                                  # eight lanes and a finishing line
        g = pl_poly(e); o = Polygon(g.exterior) if g.geom_type == 'Polygon' else g; c = g.representative_point()
        if g.area < 300 or not pl_ok(c.x, c.y): continue
        PL_ZONE.append(g); inn = [i for i in g.interiors if i.length > 60]; wd = (2 * g.area / (g.exterior.length + sum(i.length for i in inn))) if inn else 9.8; m = max(3, min(8, int(wd / 1.22)))
        for i in range(m + 1):
            q = o.buffer(-.3 - i * (wd - .5) / m)
            for w_ in parts_of(q): c = w_.exterior.simplify(.15); C = list(c.coords); [pl_line(lambda a, b: (a, b), *a, *b, .07) for a, b in zip(C, C[1:]) if math.dist(a, b) > .1]
        a = max(st_ring_edges(o.simplify(1.)), key=lambda q: q[2]); mx, mz = (a[0][0] * .3 + a[1][0] * .7), (a[0][1] * .3 + a[1][1] * .7); pl_line(lambda u, v: (u, v), mx - a[3] * .3, mz - a[4] * .3, mx - a[3] * (wd - .2), mz - a[4] * (wd - .2), .3); n['track'] = n.get('track', 0) + 1
    log('places: sports grounds', n)
# ---------------------------------------------------------------- playgrounds
def pl_swing(P, x, z, r):
    B = L_('river_bits'); H = 2.3
    for u in (-1.7, 1.7): [pl_tube((*P(u, v)[:1], GREEN, P(u, v)[1]), (*P(u, 0)[:1], GREEN + H, P(u, 0)[1]), .09, 'blue') for v in (-.8, .8)]; solid(*P(u, 0), .2, 1.4, r, 0, 2.3)
    pl_tube((*P(-1.7, 0)[:1], GREEN + H, P(-1.7, 0)[1]), (*P(1.7, 0)[:1], GREEN + H, P(1.7, 0)[1]), .09, 'red')
    for u in (-.75, .75): c = P(u, 0); box(B, c[0], GREEN + .5, c[1], .46, .05, .2, r, sw('black')); [box(B, *(P(u + k, 0)[0], GREEN + .55, P(u + k, 0)[1]), .02, H - .55, .02, r, sw('stone'), skip='tb') for k in (-.2, .2)]
def pl_slide(P, x, z, r):
    B = L_('river_bits'); S3 = lambda u, v, y: (P(u, v)[0], GREEN + y, P(u, v)[1]); c = P(-1.1, 0); box(B, c[0], GREEN + 1.4, c[1], 1.1, .1, 1.1, r, sw('oak')); [box(B, *(P(-1.1 + u, v)[0], GREEN, P(-1.1 + u, v)[1]), .1, 2.7, .1, r, sw('oak'), skip='b') for u in (-.5, .5) for v in (-.5, .5)]; quad(B, S3(-1.75, .7, 2.6), S3(-.45, .7, 2.6), S3(-.45, 0, 3.2), S3(-1.75, 0, 3.2), sw('red')); quad(B, S3(-.45, -.7, 2.6), S3(-1.75, -.7, 2.6), S3(-1.75, 0, 3.2), S3(-.45, 0, 3.2), sw('red'))
    f = [S3(-.55, .28, 1.45), S3(2.0, .28, .25), S3(2.0, -.28, .25), S3(-.55, -.28, 1.45)]; quad(B, *f, sw('pale'), tint=170); quad(B, *f[::-1], sw('pale'), tint=70); [pl_tube(S3(-.55, v, 1.56), S3(2.0, v, .36), .09, 'amber') for v in (-.3, .3)]
    for i in range(5): c = P(-2.6 + i * .2, 0); box(B, c[0], GREEN + .22 + i * .26, c[1], .2, .05, .8, r, sw('oak')); solid(*c, .22, .9, r, -.2, GREEN + .27 + i * .26)
    solid(*P(-1.1, 0), 1.1, 1.1, r, -.2, GREEN + 1.5)
    for i in range(6): solid(*P(-.35 + i * .42, 0), .44, .6, r, -.2, GREEN + 1.35 - i * .2)
def pl_round(P, x, z, r):
    B = L_('river_bits'); q = [P(math.cos(k * math.pi / 4) * 1.15, math.sin(k * math.pi / 4) * 1.15) for k in range(8)]; flat(L_('wall_grey'), tri(Polygon(q)), GREEN + .32, g='d', tint=110); [st_bar(a, b, GREEN + .1, GREEN + .32, .05, B, sw('red' if k % 2 else 'amber'), flag=0) for k, (a, b) in enumerate(zip(q, q[1:] + q[:1]))]; box(B, x, GREEN, z, .2, 1.1, .2, 0, sw('blue'), skip='b')
    for k in range(4): a = P(math.cos(k * math.pi / 2) * 1., math.sin(k * math.pi / 2) * 1.); pl_tube((a[0], GREEN + .3, a[1]), (a[0], GREEN + 1., a[1]), .06, 'blue'); pl_tube((a[0], GREEN + 1., a[1]), (x, GREEN + 1., z), .06, 'blue')
    solid(x, z, 1.9, 1.9, r, -.2, GREEN + .34)
def pl_saw(P, x, z, r):
    B = L_('river_bits'); a, b = P(-1.7, 0), P(1.7, 0); box(B, x, GREEN, z, .3, .55, .5, r, sw('char')); q = [(P(u, v)[0], GREEN + (.85 if u > 0 else .3), P(u, v)[1]) for u, v in ((-1.7, .14), (1.7, .14), (1.7, -.14), (-1.7, -.14))]; quad(B, *q, sw('red')); quad(B, *q[::-1], sw('red'), tint=80); [pl_tube((P(u, 0)[0], GREEN + y, P(u, 0)[1]), (P(u, 0)[0], GREEN + y + .4, P(u, 0)[1]), .05, 'char') for u, y in ((-1.3, .36), (1.3, .78))]; solid(x, z, 3.2, .3, r, -.2, .6)
def pl_frame(P, x, z, r):                                   # a climbing frame: three hoops of bars
    H = 2.; pt = lambda k, j: (*P(math.cos(k * math.pi / 3) * (1.7, 1.35, .7)[j], math.sin(k * math.pi / 3) * (1.7, 1.35, .7)[j]), (0, 1.1, 2.)[j]); f = lambda q: (q[0], GREEN + q[2], q[1])
    for k in range(6): [pl_tube(f(pt(k, j)), f(pt(k, j + 1)), .06, 'red') for j in (0, 1)]; [pl_tube(f(pt(k, j)), f(pt(k + 1, j)), .06, 'amber' if j == 1 else 'blue') for j in (1, 2)]
    solid(x, z, 2.6, 2.4, r, -.2, 1.1)
def pl_spring(P, x, z, r): B = L_('river_bits'); box(B, x, GREEN, z, .16, .4, .16, r, sw('char'), skip='tb'); box(B, x, GREEN + .4, z, .9, .42, .24, r, sw('amber')); box(B, *(P(.42, 0)[0], GREEN + .7, P(.42, 0)[1]), .26, .42, .22, r, sw('amber')); solid(x, z, .8, .3, r, -.2, .9)
def pl_playground():
    n = 0; K = [(pl_swing, 2.4), (pl_slide, 2.9), (pl_round, 1.7), (pl_saw, 2.1), (pl_frame, 2.2), (pl_spring, .9), (pl_spring, .9)]; Z = shapely.union_all([pl_poly(e) for e in pl_('pitch')]) if pl_('pitch') else Polygon()
    for e in pl_('play'):
        g = pl_poly(e); g = Polygon(g.coords) if g.geom_type == 'LineString' and len(g.coords) > 3 else g; g = g if g.is_valid else g.buffer(0); g = g.difference(Z); g = max(parts_of(g), key=lambda q: q.area, default=Polygon()); c = g.representative_point()
        if g.geom_type != 'Polygon' or g.area < 20 or not pl_ok(c.x, c.y): continue
        R_ = PL_R(e); x, z, L, W, r = pl_obb(g); P0 = pl_at(x, z, r); got = []; order = K[:]; R_.shuffle(order); want = max(2, min(9, int(g.area / 55))); PL_ZONE.append(g.buffer(-.2)); inn = g.buffer(-.8)
        for t in range(90):
            if len(got) >= want: break
            f, rad = order[len(got) % len(order)]; q = P0(R_.uniform(-L / 2, L / 2), R_.uniform(-W / 2, W / 2)); rr = r + R_.choice((0, math.pi / 2, math.pi))
            if not inn.contains(Point(q).buffer(rad, quad_segs=2)) or any(math.dist(q, p) < rad + b + .9 for p, b in got) or PL_WALLS(q, rad + 1) or not all(pl_ok(q[0] + math.cos(k) * rad, q[1] + math.sin(k) * rad) for k in range(6)): 
                if t % 14 == 13: order.append(order.pop(len(got) % len(order)))
                continue
            got.append((q, rad)); f(pl_at(*q, rr), *q, rr)
        if not got: continue
        n += 1; pl_fence(g.simplify(.8), 1.05, 3, 3 if g.length > 60 else 2, 4., 25 if g.area > 120 else None) if g.area > 60 else None; [LIGHTS.append((*q, 3.2, 160, 1, .78, .5, 16)) for q, b in got[:1]]
    log('places: playgrounds', n)
# ---------------------------------------------------------------- bandstands, gasholders, fountains, graves
def pl_ngon(x, z, R_, n, a0=0.): return [(x + math.cos(a0 + 2 * math.pi * k / n) * R_, z + math.sin(a0 + 2 * math.pi * k / n) * R_) for k in range(n)]
def pl_ringw(layer, q, y0, y1, uv, **k): [wall(layer, a, b, y0, y1, uv, lap=False, **k) for a, b in zip(q, q[1:] + q[:1])] if Polygon(q).exterior.is_ccw else [wall(layer, b, a, y0, y1, uv, lap=False, **k) for a, b in zip(q, q[1:] + q[:1])]
def pl_bandstand(g):
    x, z = g.centroid.x, g.centroid.y; R_ = max(2.4, math.sqrt(g.area / math.pi)); q = pl_ngon(x, z, R_, 8, .39); B = L_('river_bits'); fy = PAVE + .72; pl_ringw(L_('stock'), q, 0, fy, (0, 0, R_ * .77 / 4, .18), g='s', tint=112, flag=3); flat(L_('deck'), tri(Polygon(q)), fy, tint=120, warm=140); pc = pl_ngon(x, z, R_ - .3, 8, .39); E_ = fy + 3.1
    for k, (a, b) in enumerate(zip(pc, pc[1:] + pc[:1])):
        box(L_('lit_stn_bits'), a[0], fy, a[1], .16, 3.1, .16, 0, BC(7), skip='tb', flag=3); solid(*a, .22, .22, 0, 0, E_); st_bar(a, b, E_ - .22, E_, .1, L_('lit_stn_bits'), BC(7), flag=3)
        if k: pl_net(a, b, fy, fy + 1., 3, 5.)
        else: m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = st_unit(m[0] - x, m[1] - z); rr = math.atan2(-(b[1] - a[1]), b[0] - a[0]); [(box(L_('pier_stone'), m[0] + d[0] * (.4 + i * .36), 0, m[1] + d[1] * (.4 + i * .36), 1.7, fy - (i + 1) * .18, .36, rr, fit=2.6, skip='b', g='s'), solid(m[0] + d[0] * (.4 + i * .36), m[1] + d[1] * (.4 + i * .36), 1.7, .38, rr, -1, fy - (i + 1) * .18)) for i in range(3)]
    st_cover(Polygon(q), -1, fy, 0, .15); e_ = pl_ngon(x, z, R_ + .5, 8, .39); mid = pl_ngon(x, z, R_ * .45, 8, .39)
    for i in range(8):
        a, b, c, d = e_[i], e_[(i + 1) % 8], mid[(i + 1) % 8], mid[i]; y1, y2 = E_ + 1.0, E_ + 2.3; f = lambda p, y: (p[0], y, p[1]); S_ = L_('slates'); quad(S_, f(b, E_), f(a, E_), f(d, y1), f(c, y1), (0, 0, .5, .4), tint=128); quad(S_, f(c, y1), f(d, y1), (x, y2, z), (x, y2, z), (0, 0, .3, .4, 'gable'), tint=128); quad(L_('deck'), f(a, E_ - .02), f(b, E_ - .02), f(c, y1 - .06), f(d, y1 - .06), (0, 0, .5, .4), flag=8, tint=110); st_bar(a, b, E_ - .06, E_ + .06, .07, L_('lit_stn_bits'), BC(7), flag=3)
    box(B, x, E_ + 2.2, z, .12, 1.1, .12, 0, sw('amber'), skip='b'); LIGHTS.append((x, z, 3.3, 520, 1, .82, .52, 22)); box(L_('glow_globe'), x, E_ - .1, z, .4, .4, .4); PL_ZONE.append(g.buffer(1.4)); prop('bench', x + .8, fy, z, .6)
def pl_gas(e, g):                                           # the iron cage: columns, three rings of girders, crossed stays, and what is left of the bell
    x, z = g.centroid.x, g.centroid.y; R_ = math.sqrt(g.area / math.pi); n = 16 if R_ < 24 else 22; H = min(48., e.get('h') or R_ * 1.35); q = pl_ngon(x, z, R_ - .4, n); T_ = L_('lit_stn_bits')
    if shapely.union_all([Polygon(q)]).intersection(road).area > 8: return
    for k, (a, b) in enumerate(zip(q, q[1:] + q[:1])):
        rr = math.atan2(-(b[1] - a[1]), b[0] - a[0]); box(L_('stock'), a[0], 0, a[1], 1.5, 1.2, 1.5, rr, fit=4, g='s', skip='b'); [box(L_('river_bits'), a[0], 1.2 + (H - 1.2) * i / 3, a[1], .8 - i * .12, (H - 1.2) / 3, .8 - i * .12, rr, sw('redwood' if e['i'] % 2 else 'char'), g='s', skip='tb', tint=150) for i in range(3)]; solid(*a, 1.5, 1.5, rr, -.5, 8)
        for i in (1, 2, 3): st_bar(a, b, 1.2 + (H - 1.2) * i / 3 - .7, 1.2 + (H - 1.2) * i / 3, .3, L_('river_bits'), sw('redwood' if e['i'] % 2 else 'char'), flag=0, g='s', tint=140)
        for i in range(3): y0, y1 = 1.2 + (H - 1.2) * i / 3, 1.2 + (H - 1.2) * (i + 1) / 3 - .7; pl_tube((a[0], y0, a[1]), (b[0], y1, b[1]), .16, 'char'); pl_tube((b[0], y0, b[1]), (a[0], y1, a[1]), .16, 'char')
    w = pl_ngon(x, z, R_ - 2.2, 20); pl_ringw(L_('wall_grey'), w, 0, 5.5, (0, .22, 2, 1.55), g='s', tint=92); flat(L_('felt'), tri(Polygon(w)), 5.5, tint=90); st_cover(Polygon(w), -1, 5.5, 0, .5, 40.); PL_ZONE.append(g); box(L_('river_bits'), x, 5.5, z, .3, 2.2, .3, 0, sw('red'), skip='b')
def pl_fountain(e, g):
    x, z = (g.x, g.y) if g.geom_type == 'Point' else (g.centroid.x, g.centroid.y); R_ = 1.7 if g.geom_type == 'Point' else min(9., max(1.2, math.sqrt((g.area if g.geom_type == 'Polygon' else g.length ** 2 / 13) / math.pi)))
    if not all(pl_ok(x + math.cos(k) * (R_ + .5), z + math.sin(k) * (R_ + .5)) for k in range(7)) or PL_WALLS((x, z), R_ + .8) or any(math.dist((x, z), c[:2]) < R_ + 1.6 for c in PL_NEAR(x, z)): return 0
    q, w = pl_ngon(x, z, R_, 12), pl_ngon(x, z, R_ - .28, 12); S_ = L_('pier_stone'); l = R_ * .52 / 2.6; pl_ringw(S_, q, 0, PAVE + .52, (0, 0, l, .22), g='s', tint=140); pl_ringw(S_, w[::-1], PAVE + .3, PAVE + .52, (0, 0, l, .1), g='s', tint=110) if 0 else None
    for i in range(12): a, b, c, d = q[i], q[(i + 1) % 12], w[(i + 1) % 12], w[i]; quad(S_, (b[0], PAVE + .52, b[1]), (a[0], PAVE + .52, a[1]), (d[0], PAVE + .52, d[1]), (c[0], PAVE + .52, c[1]), (0, 0, l, .12), tint=150)
    flat(L_('river_bits'), tri(Polygon(w)), PAVE + .38, tint=128) if 0 else [quad(L_('river_bits'), (w[(i + 1) % 12][0], PAVE + .4, w[(i + 1) % 12][1]), (w[i][0], PAVE + .4, w[i][1]), (x, PAVE + .4, z), (x, PAVE + .4, z), (*sw('night')[:2], *sw('night')[2:], 'gable'), flag=4) for i in range(12)]
    st_cover(Polygon(q), -1, PAVE + .5, 0, .2); box(S_, x, PAVE, z, .5, 1.3, .5, .4, fit=2.6, g='s', skip='b'); b_ = pl_ngon(x, z, min(1.1, R_ * .5), 8); pl_ringw(S_, b_, PAVE + 1.3, PAVE + 1.55, (0, 0, .3, .1), g='s', tint=140); flat(S_, tri(Polygon(b_)), PAVE + 1.5, tint=130); box(S_, x, PAVE + 1.5, z, .24, .5, .24, .4, fit=2.6, skip='b')
    for k in range(4 if R_ < 3 else 8): a = k * math.pi / (2 if R_ < 3 else 4) + .4; r1 = min(1.1, R_ * .5); [box(L_('river_bits'), x + math.cos(a) * (r1 + i * .1), PAVE + .4 + (.8 - .4 * i) * (i < 2) * 0, z + math.sin(a) * (r1 + i * .1), .05, 1.1 - i * .25, .05, a, sw('pale'), skip='tb', tint=220, warm=90) for i in range(2)]
    LIGHTS.append((x, z, 1.2, 220, .7, .85, 1, 12)); PL_ZONE.append(Point(x, z).buffer(R_ + .4)); solid(x, z, .5, .5, 0, 0, 2); return 1
def pl_graves():
    n = 0; st, T_ = L_('pier_stone'), L_('tb_stone')
    for e in pl_('grave'):
        g = pl_poly(e)
        if g.geom_type != 'Polygon': continue
        R_ = PL_R(e); x, z, L, W, r = pl_obb(g); P = pl_at(x, z, r); sx, sz = 2.7, 1.7; cap = 1500; k = L * W / (sx * sz); th = min(.62, cap / max(1, k)); block = max(1, th ** .5)
        for i in range(int(L / sx)):
            for j in range(int(W / sz)):
                u, v = -L / 2 + i * sx + .8, -W / 2 + j * sz + .5
                if (i // 5 * 7 + j // 9 * 3) % 5 >= round(5 * min(1., th * 1.6)) or R_.random() > .62: continue
                c = P(u + R_.uniform(-.2, .2), v + R_.uniform(-.2, .2))
                if not inb(*c) or at(*c) != 4 or not g.contains(Point(c)) or R.random() < 0: continue
                rr = r + math.pi / 2 + R_.uniform(-.09, .09); h = R_.choice((.7, .85, 1., 1.15)); t = R_.random(); ti = R_.randrange(84, 140); n += 1
                if t < .82: box(st if t < .5 else T_, c[0], GREEN, c[1], .62, h, .13, rr, (0, 0, .24, h / 2.6), tint=ti, skip='b')
                elif t < .93: box(T_, c[0], GREEN, c[1], .7, .34, .5, rr, (0, 0, .2, .1), tint=ti, skip='b'); box(T_, c[0], GREEN + .34, c[1], .16, 1.25, .14, rr, (0, 0, .05, .3), tint=ti, skip='b'); box(T_, c[0], GREEN + 1.05, c[1], .72, .16, .13, rr, (0, 0, .2, .05), tint=ti)
                else: box(T_, c[0], GREEN, c[1], .95, .75, 2., rr, (0, 0, .3, .2), tint=ti, skip='b'); solid(*c, .95, 2., rr, -.2, GREEN + .75)
    if n: log('places: gravestones', n)
# ---------------------------------------------------------------- churches
CH_ = lambda i: (i % 2 / 2 + .003, 1 - (i // 2 + 1) / 2 + .003, i % 2 / 2 + .497, 1 - i // 2 / 2 - .003)
def pl_church(b, a, c, y0, y1, front, maj, free_, r):
    L = math.dist(a, c); T_ = L_('lit_church'); k = dict(tint=min(134, b['tint'] + 10), warm=b['warm'], lap=False)
    if y0 > 1 or not free_ or L < 2.4: tiled(L_('tb_stone'), a, c, y0, y1, tint=k['tint'], warm=k['warm']); return
    n = max(1, round(L / 4.4)); H = y1 - y0; P = lambda t: (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t); done = b.setdefault('west', False); hb = min(H, 7.2)
    for i in range(n):
        d = front and not done and (n < 3 or i == n // 2); u = CH_(2 if d else 1 if n > 2 and i % 4 == 3 else 0); wall(T_, P(i / n), P((i + 1) / n), y0, y0 + hb, u, **k)
        if d: b['west'] = True
    if H > hb: tiled(L_('tb_stone'), a, c, y0 + hb, y1, tint=k['tint'], warm=k['warm'])
    ox, oz = (c[1] - a[1]) / L, -(c[0] - a[0]) / L; r_ = math.atan2(-(c[1] - a[1]), c[0] - a[0])
    if L > 7 and not front:
        for i in range(1, n): p = P(i / n); x, z = p[0] + ox * .3, p[1] + oz * .3; at(p[0] + ox * 1.4, p[1] + oz * 1.4) in (0, 4) and (box(L_('tb_stone'), x, y0, z, .6, hb * .8, .6, r_, (0, 0, .15, hb * .2), g='s', skip='b', tint=k['tint']), solid(x, z, .6, .6, r_, 0, 4))
PLF['church'] = pl_church
def pl_nave(q):                                            # the longest straight run of roof that fits the plan of a church
    x, z, L, W, r = pl_obb(q); P = pl_at(x, z, r); best = (0, None); q_ = q.buffer(.35); shapely.prepare(q_)
    for l in (1, .92, .84, .74, .62, .5):
        for w in (1, .9, .8, .7, .6, .5, .42, .34):
            if l * w * L * W <= best[0] or w * W > 19 or w * W < 4: continue
            for u in (0, .5, -.5, 1, -1):
                for v in (0, .5, -.5, 1, -1):
                    cu, cv = u * (1 - l) * L / 2, v * (1 - w) * W / 2; a, c = l * L / 2, w * W / 2; R_ = Polygon([P(cu + i * a, cv + j * c) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                    if l * w * L * W > best[0] and (q_.contains(R_) or R_.difference(q_).area < .015 * R_.area): best = (l * w * L * W, (*P(cu, cv), l * L, w * W, r))
    if best[1] is None: return x, z, L, W, r, False
    x, z, L, W, r = best[1]; return (x, z, L, W, r, True) if L >= W * .8 else (x, z, W, L, r + math.pi / 2, True)
def pl_church_roof(b):
    q, H = b['q'], b['h']; e = b['pl']; x, z, L, W, r, ok = pl_nave(q) if b['main'] else (*pl_obb(q), False); T_ = L_('lit_church'); TS = L_('tb_stone'); tint = min(134, b['tint'] + 10); flat(L_('felt'), tri(q), H + .02, tint=int(b['tint'] * .8)); P = pl_at(x, z, r)
    if ok:
        rise = min(7., W * .62); pl_roof(b, P, H, rise, L - .4, W - .3, 'slates', .1)
        for sd in (-1, 1): f = [(*P(sd * (L / 2 - .2), sd * (W / 2 - .15))[:1], H, P(sd * (L / 2 - .2), sd * (W / 2 - .15))[1]), (*P(sd * (L / 2 - .2), -sd * (W / 2 - .15))[:1], H, P(sd * (L / 2 - .2), -sd * (W / 2 - .15))[1]), (*P(sd * (L / 2 - .2), 0)[:1], H + rise, P(sd * (L / 2 - .2), 0)[1])]; quad(TS, f[0], f[1], f[2], f[2], (0, 0, W / 4, rise / 4, 'gable'), tint=tint)
    if not b['main']: return
    if q.area < 170: 
        c = P(L / 2 - .5, 0); box(TS, c[0], H + (min(7., W * .62) if ok else 0) - .3, c[1], .9, 1.5, .5, r, fit=4, g='s', skip='b', tint=tint); return
    ends = [P(sd * (L / 2 - 2.9), v) for sd in (-1, 1) for v in (0, W / 2 - 3, -W / 2 + 3)]; w = min(6.2, max(4., W * .42)); ends = [c for c in ends if q.buffer(.25).contains(Polygon([pl_at(*c, r)(i, j) for i, j in ((-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2))]))]
    if not ends: return
    c = min(ends, key=lambda c: road.distance(Point(c)) + (0 if c in ends[:1] else 2)); t = PL_R(e).random(); hb = 5.2; ht = max(H + 2., min(24., H * 1.35 + (4 if q.area > 420 else 0))); C = pl_at(*c, r); s4 = [C(i * w / 2, j * w / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s4 = s4 if Polygon(s4).exterior.is_ccw else s4[::-1]
    for a_, b_ in zip(s4, s4[1:] + s4[:1]): tiled(TS, a_, b_, H - .4, ht, tint=tint); wall(T_, a_, b_, ht, ht + hb, CH_(3), lap=False, tint=tint)
    top = ht + hb; box(TS, c[0], top, c[1], w + .5, .5, w + .5, r, fit=4, g='s', tint=tint); big = q.area > 420
    if t < .68: hs = w * (2.6 if big else 1.9); o = w / 2; [quad(L_('slates' if t < .4 else 'tb_stone'), (j_[0], top + .5, j_[1]), (i_[0], top + .5, i_[1]), (c[0], top + .5 + hs, c[1]), (c[0], top + .5 + hs, c[1]), (0, 0, w / 4, hs / 4, 'gable'), tint=tint) for i_, j_ in zip(s4, s4[1:] + s4[:1])]; box(L_('river_bits'), c[0], top + .4 + hs, c[1], .1, 1.5, .1, r, sw('amber'), skip='b'); box(L_('river_bits'), c[0], top + 1.2 + hs, c[1], .7, .1, .1, r, sw('amber'))
    else: [box(TS, *(C(i * w / 2, j * w / 2)[0], top + .5, C(i * w / 2, j * w / 2)[1]), .8, 1.7, .8, r, fit=4, g='s', skip='b', tint=tint) for i in (-1, 1) for j in (-1, 1)]; [st_bar(a_, b_, top + .5, top + 1.1, .4, TS, (0, 0, w / 4, .15), flag=0, g='s', tint=tint) for a_, b_ in zip(s4, s4[1:] + s4[:1])]; x_ = C(0, 0); box(L_('river_bits'), x_[0], top + .5, x_[1], .1, 5., .1, 0, sw('white'), skip='b')
PLR['church'] = pl_church_roof
def pl_boat_roof(b):
    if b['roof']: x, z, L, W, r = b['roof']; P = pl_at(x, z, r); rise = min(3.4, W * .34); pl_roof(b, P, b['h'], rise, L, W, 'slates', .35); [quad(L_('lit_boathouse'), *f, (*PB(10)[:2], *PB(10)[2:], 'gable'), tint=b['tint']) for sd in (-1, 1) for A, B_, C_ in [((P(sd * L / 2, sd * W / 2)), P(sd * L / 2, -sd * W / 2), P(sd * L / 2, 0))] for f in [((A[0], b['h'], A[1]), (B_[0], b['h'], B_[1]), (C_[0], b['h'] + rise, C_[1]), (C_[0], b['h'] + rise, C_[1]))]]
    else: flat(L_('felt'), tri(b['q']), b['h'] + .3, tint=100)
PLR['boat'] = pl_boat_roof
_near = [None]
def PL_NEAR(x, z):
    if _near[0] is None: _near[0] = STRtree([Point(c[0], c[1]) for c in COL if c[2] < 6 and c[3] < 6 and c[5] < 1]); _near.append([c for c in COL if c[2] < 6 and c[3] < 6 and c[5] < 1])
    return [_near[1][i] for i in _near[0].query(Point(x, z).buffer(6))]
def pl_build():
    global PL_COL; n0 = len(COL); nq = sum(b.nv for b in BK.values()); pl_river(); pl_sport(); pl_playground()
    for e in pl_('band'): g = pl_poly(e); at(g.centroid.x, g.centroid.y) in (0, 3, 4) and pl_bandstand(g)
    for e in pl_('gas'): g = pl_poly(e); 'partment' in e.get('n', '') or pl_gas(e, g)
    nf = sum(pl_fountain(e, pl_poly(e)) for e in pl_('fount')); pl_graves(); pl_stages(); pl_works(); pl_stations(); pl_faiths(); PL_COL = (n0, len(COL)); log('places: fountains', nf, '| everything together', (sum(b.nv for b in BK.values()) - nq) // 4, 'quads', len(COL) - n0, 'boxes')
def pl_sweep():                                             # no bin, tree or lamp in the middle of a pitch, a swing or a slipway
    if not PL_ZONE and not PL_SLIP: return
    z = shapely.union_all([g for g in PL_ZONE if not g.is_empty] + [PL_OPEN.buffer(1.5)]); shapely.prepare(z); n = 0; own = {id(c) for c in COL[PL_COL[0]:PL_COL[1]]}; gone_ = set()
    for k, v in PROPS.items(): m = [p for p in v if p[1] > .3 or not z.contains(Point(p[0], p[2]))]; gone_ |= {(round(p[0], 2), round(p[2], 2)) for p in v if p[1] <= .3 and z.contains(Point(p[0], p[2]))}; n += len(v) - len(m); PROPS[k] = m
    COL[:] = [c for c in COL if id(c) in own or (round(c[0], 2), round(c[1], 2)) not in gone_]; LAMPS[:] = [l for l in LAMPS if (round(l[0], 2), round(l[2], 2)) not in gone_ and not z.contains(Point(l[0], l[2]))]; log('swept off pitches and playgrounds', n)
