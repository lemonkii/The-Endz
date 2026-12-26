"""Dresses the map's own walls with photographed bays, mouldings and columns, and adds what the map does not know (porticoes, clock towers, statues). Run from inside shot_x.py.
dress(k, bands): every wall of sight k is cut at the bands' heights; each band = dict(z=(from, to), m=sheet, uv=(u0, v0, u1, v1), bay=metres one copy of the picture covers, only=test). Outside the bands: plain stone."""
STP, ABB, ABN, PORT, COLS, GAL, BAT, ALB = T('lit_stp'), T('lit_abbey'), T('lit_abbeyb'), T('lit_port'), T('sight_cols'), T('lit_gall'), T('lit_batt'), T('lit_albert')
pq = lambda x0, y0, x1, y1, W=512, H=512: (x0 / W, 1 - y1 / H, x1 / W, 1 - y0 / H)
STONEP, FLUTE, IONIC, CORIN, CORN, SCALES, SHADE, PEDI = pq(130, 260, 382, 510), pq(8, 130, 104, 510), pq(130, 130, 254, 190), pq(130, 194, 254, 254), pq(262, 140, 506, 246), pq(386, 260, 510, 382), pq(456, 392, 504, 504), pq(0, 0, 512, 128); DOORP = pq(384, 384, 448, 512)
SPL, SPD, SPE = pq(516, 262, 764, 508, 1024), pq(512, 0, 704, 192, 1024), pq(516, 194, 1020, 254, 1024)
def strip(m, mt, a, b, z, h, out, uv_=CORN, per=4., ends=True, slope=.35):    # a moulding along the wall a->b: underside, face, sloping top; it runs on past the corners so that neighbours meet
    L = math.dist(a[:2], b[:2]); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = uy, -ux; e = out if ends else 0; n = max(1, round(L / per / 3)) if L > per * 3 else 1; h2 = h * (1 - slope)
    P = lambda t, o, z_: (a[0] + ux * t + nx * o, a[1] + uy * t + ny * o, z_); u = lambda t: uv_[0] + (uv_[2] - uv_[0]) * t
    for i in range(n):
        t0, t1 = L * i / n - (e if i == 0 else 0), L * (i + 1) / n + (e if i == n - 1 else 0); s0, s1 = L * i / n, L * (i + 1) / n; k = min(1, (t1 - t0) / (per * 3)); r = (uv_[0], uv_[1], u(k), uv_[3])
        m.quad(mt, P(s0, 0, z), P(s1, 0, z), P(t1, out, z + h * .18), P(t0, out, z + h * .18), (r[0], r[1], r[2], r[1] + (r[3] - r[1]) * .2)); m.quad(mt, P(t0, out, z + h * .18), P(t1, out, z + h * .18), P(t1, out, z + h2), P(t0, out, z + h2), r); m.quad(mt, P(t0, out, z + h2), P(t1, out, z + h2), P(s1, 0, z + h), P(s0, 0, z + h), (r[0], r[3] - (r[3] - r[1]) * .1, r[2], r[3]))
def column(m, x, y, z0, z1, r, cap=CORIN, n=10, flute=FLUTE, base=True):      # base, fluted shaft that thins upwards, carved head, square top
    hc = r * (2.3 if cap is CORIN else 1.2); zb = z0 + (r * .7 if base else 0); c = lambda i: (math.cos(2 * PI * i / n), math.sin(2 * PI * i / n))
    def band(ra, za, rb, zb_, uv_, half=True):
        for i in range(n): a, b = c(i), c(i + 1); t = (i % (n // 2)) / (n // 2), (i % (n // 2) + 1) / (n // 2); u = [uv_[0] + (uv_[2] - uv_[0]) * v for v in t]; m.quad(COLS, (x + a[0] * ra, y + a[1] * ra, za), (x + b[0] * ra, y + b[1] * ra, za), (x + b[0] * rb, y + b[1] * rb, zb_), (x + a[0] * rb, y + a[1] * rb, zb_), (u[0], uv_[1], u[1], uv_[3]))
    if base: m.box(COLS, x - r * 1.35, y - r * 1.35, z0, x + r * 1.35, y + r * 1.35, z0 + r * .35, STONEP, STONEP, STONEP, skip='d'); band(r * 1.28, z0 + r * .35, r * 1.02, zb, STONEP)
    band(r, zb, r * .86, z1 - hc - r * .25, flute); band(r * .86, z1 - hc - r * .25, r * 1.22, z1 - r * .25, cap); m.box(COLS, x - r * 1.3, y - r * 1.3, z1 - r * .25, x + r * 1.3, y + r * 1.3, z1, STONEP, STONEP, STONEP, skip='t')
def pilaster(m, a, b, t, z0, z1, w, out=.28, cap=CORIN):                      # flat column on the wall a->b, t metres along
    L = math.dist(a[:2], b[:2]); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; P = lambda s, o, z: (a[0] + ux * (t + s) + uy * o, a[1] + uy * (t + s) - ux * o, z); zc = z1 - w * 1.05
    for (s0, o0), (s1, o1) in (((-w / 2, out), (w / 2, out)), ((-w / 2, 0), (-w / 2, out)), ((w / 2, out), (w / 2, 0))): m.quad(COLS, P(s0, o0, z0), P(s1, o1, z0), P(s1, o1, zc), P(s0, o0, zc), FLUTE)
    e = w * .14; m.quad(COLS, P(-w / 2, out, zc), P(w / 2, out, zc), P(w / 2 + e, out + e, z1), P(-w / 2 - e, out + e, z1), cap); [m.quad(COLS, P(s, 0 if s < 0 else out, zc), P(s, out if s < 0 else 0, zc), P(s, out if s < 0 else 0, z1), P(s, 0 if s < 0 else out, z1), cap) for s in (-w / 2, w / 2)]
def pediment(m, a, b, z, h, out, mt=None, uv_=PEDI, back=6.):                 # low triangle over a portico: carved face, raking mouldings, little roof running back into the building
    L = math.dist(a[:2], b[:2]); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; P = lambda t, o, z_: (a[0] + ux * t + uy * o, a[1] + uy * t - ux * o, z_); mt = mt or COLS; U = lambda u, v: (uv_[0] + (uv_[2] - uv_[0]) * u, uv_[1] + (uv_[3] - uv_[1]) * v)
    m.poly(mt, [P(0, 0, z), P(L, 0, z), P(L / 2, 0, z + h)], [U(0, 0), U(1, 0), U(.5, 1)]); t_ = h * .16
    for s in (0, 1):
        p0, p1 = (P(-out if s == 0 else L + out, out, z), P(L / 2, out, z + h)); q0, q1 = (P(-out if s == 0 else L + out, 0, z), P(L / 2, 0, z + h)); up = lambda p, d: (*p[:2], p[2] + d); A, B = (p0, p1) if s == 0 else (p1, p0); C, D = (q0, q1) if s == 0 else (q1, q0)
        m.quad(COLS, A, B, up(B, t_), up(A, t_), CORN); m.quad(COLS, C, D, B, A, STONEP); E, F = P(-out if s == 0 else L + out, -back, z + t_), P(L / 2, -back, z + h + t_); E, F = (E, F) if s == 0 else (F, E); m.quad(T('dome_lead'), up(A, t_), up(B, t_), F, E, (0, 0, L / 8, back / 4))
    m.quad(COLS, P(-out, 0, z), P(-out, out, z), P(L + out, out, z), P(L + out, 0, z), STONEP)
def statue(m, x, y, z, s, a=0., mt=None, r=None, wings=False, arm=0, seat=False):      # a robed figure turned from round rings: folds, shoulders, head; s metres tall, facing angle a
    mt, r = mt or COLS, r or (STONEP[0], STONEP[1], STONEP[0] + .06, STONEP[1] + .09); k = s / 1.8; c, d = math.cos(a), math.sin(a); P = lambda f, g, h: (x + (f * c - g * d) * k, y + (f * d + g * c) * k, z + h * k)
    if seat: R_ = [(.12, 0, 0, .34, .30), (.16, 0, .30, .36, .32), (.10, 0, .52, .38, .32), (0, 0, .62, .22, .28), (-.02, 0, .95, .19, .27), (-.02, 0, 1.10, .10, .13)]; H = 1.27
    else: R_ = [(0, 0, 0, .25, .30), (.03, 0, .35, .20, .25), (0, 0, .82, .16, .21), (0, 0, 1.05, .15, .19), (0, 0, 1.38, .16, .27), (0, 0, 1.48, .08, .10)]; H = 1.64
    def tube(rings, n=8):                                  # rings: middle (f, g, h) and half sizes along f and g
        q = [[P(f + math.cos(2 * PI * i / n) * u, g + math.sin(2 * PI * i / n) * v, h) for i in range(n)] for f, g, h, u, v in rings]
        for A_, B_ in zip(q, q[1:]): [m.quad(mt, A_[i], A_[(i + 1) % n], B_[(i + 1) % n], B_[i], r) for i in range(n)]
        m.poly(mt, q[-1], [(r[0], r[1])] * n)
    tube(R_); tube([(.01, 0, H - .16, .07, .07), (.02, 0, H - .06, .11, .10), (.01, 0, H + .06, .11, .10), (0, 0, H + .15, .05, .05)], 6)
    for q in (-1, 1):
        if arm == q: sh, el, ha = (0, q * .24, H - .28), (.10, q * .36, H - .02), (.14, q * .34, H + .34)
        else: sh, el, ha = (0, q * .24, H - .28), (-.02, q * .33, H - .58), (.20, q * .20, H - .72)
        for A_, B_, w in ((sh, el, .075), (el, ha, .06)):
            q1, q2 = P(*A_), P(*B_); [m.quad(mt, tuple(q1[j] + v0[j] for j in range(3)), tuple(q1[j] + v1[j] for j in range(3)), tuple(q2[j] + v1[j] for j in range(3)), tuple(q2[j] + v0[j] for j in range(3)), r) for v0, v1 in ((lambda W: list(zip(W, W[1:] + W[:1])))([(w * k * u, w * k * v, 0) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))]
    if wings:
        for q in (-1, 1):
            W = [(-.10, q * .06, H - .30), (-.22, q * .42, H + .22), (-.30, q * .78, H + .62), (-.34, q * .92, H + .40), (-.28, q * .80, H - .12), (-.18, q * .42, H - .62), (-.10, q * .08, H - .86)]; [m.poly(mt, [P(*v) for v in W][::e], [(r[0] + .02 * (i % 2), r[1] + .02 * (i % 3)) for i in range(7)]) for e in (1, -1)]
def turret(m, x, y, a, tiers, mt=None):                                       # square or many-sided stages piled up: (sides, half width below, above, z0, z1, uv, metres per copy or None)
    for n, r0, r1, z0, z1, uv_, mt_ in tiers: f = 1 / math.cos(PI / n); prism(m, mt_ or COLS, x, y, r0 * f, max(r1 * f, 0), z0, z1, n, uv_, a + PI / n)
def is_wall(q): return len(q) == 4 and abs(q[0][0] - q[3][0]) < .01 and abs(q[0][1] - q[3][1]) < .01 and abs(q[1][0] - q[2][0]) < .01 and abs(q[1][1] - q[2][1]) < .01 and math.dist(q[0][:2], q[1][:2]) > .04
def dress(k, bands=(), roofs=None, plain=(None, STONEP, 5.), rings_=(), skip=None, narrow=.45, minring=1.2, pil=None, arc=None):
    """rings_: (height, how high, how far out, uv) mouldings on every wall that reaches them; pil: (z0, z1, width, spacing) flat columns"""
    m = M[k]; pm, puv, per = plain; pm = pm or COLS; roofs = roofs or {}; nq = 0
    for mt, p, uv_, y0 in G[k]['f']:
        q = [tuple(v) for v in p]
        if skip and skip(mt, q): continue
        if not is_wall(q):
            r = roofs.get(mt, roofs.get('*'))
            if r and r[1]: xs, ys = min(v[0] for v in q), min(v[1] for v in q); m.poly(r[0], q, [(r[1][0] + (r[1][2] - r[1][0]) * min(1, (v[0] - xs) / 12), r[1][1] + (r[1][3] - r[1][1]) * min(1, (v[1] - ys + v[2] - q[0][2]) / 12)) for v in q])
            else: m.poly(r[0] if r else T(mt), q, [tuple(v) for v in uv_])
            continue
        a, b = q[0], q[1]; d = math.dist(a[:2], b[:2]); zb, zt = max(a[2], b[2]), min(q[2][2], q[3][2]); hi = max(q[2][2], q[3][2]); at = lambda t, z: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z); cuts = []; ph = ((a[0] * .37 + a[1] * .61) % 1)
        def flatq(t0, t1, z0, z1):                         # plain stone in pieces no bigger than the picture
            for i in range(max(1, math.ceil((t1 - t0) * d / per - .05))):
                n = max(1, math.ceil((t1 - t0) * d / per - .05)); s0, s1 = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n; nz = max(1, math.ceil((z1 - z0) / per - .05)); w = min(1, (s1 - s0) * d / per); u0 = puv[0] + (puv[2] - puv[0]) * (1 - w) * ph
                for j in range(nz): y_0, y_1 = z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz; m.quad(pm, at(s0, y_0), at(s1, y_0), at(s1, y_1), at(s0, y_1), (u0, puv[1], u0 + (puv[2] - puv[0]) * w, puv[1] + (puv[3] - puv[1]) * min(1, (y_1 - y_0) / per)))
        z = zb; rd = arc and (((a[0] + b[0]) / 2 - arc[0]) * (b[0] - a[0]) + ((a[1] + b[1]) / 2 - arc[1]) * (b[1] - a[1])) / max(.01, d * math.hypot((a[0] + b[0]) / 2 - arc[0], (a[1] + b[1]) / 2 - arc[1])); round_ = arc and abs(rd) < .5
        for bd in sorted(bands, key=lambda b_: (b_['z'] or (0,))[0]):
            b0, b1 = bd['z'] or (zb, zt); b1 = zt if b1 is None else b1
            if b0 < zb - .8 or b1 > zt + .8 or b1 <= z + .3 or (d < bd['bay'] * narrow and not round_) or (bd.get('only') and not bd['only'](q, d)): continue
            b0, b1 = max(b0, z), min(b1, zt)
            if b0 > z + .05: flatq(0, 1, z, b0)
            if round_:                                         # a curved wall in short pieces: carry the picture on round the curve
                an = lambda v: math.atan2(v[1] - arc[1], v[0] - arc[0]) / (2 * PI) * bd.get('n', arc[2]); g0, g1 = an(a), an(b); N_ = bd.get('n', arc[2]); g1 += N_ * round((g0 - g1) / N_); u = bd['uv']
                if g1 < g0: g0, g1 = g1, g0; rv = True
                else: rv = False
                C_ = [g0] + [float(i) for i in range(math.floor(g0) + 1, math.ceil(g1)) if g0 + 1e-6 < i < g1 - 1e-6] + [g1]
                for h0, h1 in zip(C_, C_[1:]):
                    t0, t1 = (h0 - g0) / (g1 - g0), (h1 - g0) / (g1 - g0); f0 = h0 - math.floor(h0 + 1e-6); f1 = f0 + h1 - h0; fu = lambda f: u[0] + (u[2] - u[0]) * min(1, max(0, f))
                    if rv: t0, t1, f0, f1 = 1 - t1, 1 - t0, 1 - f1, 1 - f0
                    m.quad(bd['m'], at(t0, b0), at(t1, b0), at(t1, b1), at(t0, b1), (fu(f0), u[1], fu(f1), u[3])); nq += 1
                z = b1; continue
            n = max(1, round(d / bd['bay'])); u = bd['uv']; c = bd.get('per', 1); s_ = int(ph * c) if c > 1 else 0            # c = how many bays the picture holds
            for i in range(n): j = (i + s_) % c; m.quad(bd['m'], at(i / n, b0), at((i + 1) / n, b0), at((i + 1) / n, b1), at(i / n, b1), (u[0] + (u[2] - u[0]) * j / c, u[1], u[0] + (u[2] - u[0]) * (j + 1) / c, u[3])); nq += 1
            z = b1
        if zt > z + .02: flatq(0, 1, z, zt)
        if hi > zt + .02: m.poly(pm, [at(0, zt), at(1, zt), q[2], q[3]] if q[2][2] > zt + .02 and q[3][2] > zt + .02 else [at(0, zt), at(1, zt), q[2]] if q[2][2] > zt + .02 else [at(0, zt), at(1, zt), q[3]], [(puv[0], puv[1]), (puv[2], puv[1]), (puv[2], puv[3]), (puv[0], puv[3])][:4 if q[2][2] > zt + .02 and q[3][2] > zt + .02 else 3])
        if d > minring:
            for zr, h, out, ruv, *rm in rings_:
                zz = zt + zr if zr <= 0 else zr
                if zb + .5 < zz and zz + h * .5 <= zt + .6: strip(m, rm[0] if rm else COLS, a, b, zz, h, out, ruv or CORN)
            if pil and d > pil[3] * .8:
                for (z0, z1, w, sp) in ([pil] if not isinstance(pil[0], tuple) else pil):
                    if z0 >= zb - .3 and z1 <= zt + .3: n = max(1, round(d / sp)); [pilaster(m, a, b, min(max(d * i / n, w * .6), d - w * .6), z0, z1, w) for i in range(n + 1)]
    print('dressed', k, 'bays', nq, 'polys', len(m.f), flush=True)
