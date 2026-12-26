"""Parliament in detail, run from inside shot_x.py: Big Ben's tower and the Victoria Tower built by hand to their real heights, and the map's own walls dressed with the photographed bays, buttresses and pinnacles."""
BEN, PAN, PRL, VIC, VTP, IRN, FLAG = T('lit_ben'), T('parl_pan'), T('lit_parl'), T('lit_vic'), T('vic_top'), T('iron_roof'), T('flag_union')
px = lambda x0, y0, x1, y1, W=1024: (x0 / W, 1 - y1 / W, x1 / W, 1 - y0 / W); GOLDP, DARKP, STONP = px(840, 744, 888, 792), px(904, 744, 952, 792), px(968, 744, 1016, 792); PSTONE = (.1, .3, .4, .5)
def side4(t, u, o, z): c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[t]; x, y = u, -o; return (x * c - y * s, x * s + y * c, z)          # side t of a square tower: u across (left to right from outside), o out from the middle
def fq(m, mt, t, u0, u1, o0, o1, z0, z1, uv_, w1=None): a, b = w1 or (u0, u1); m.quad(mt, side4(t, u0, o0, z0), side4(t, u1, o0, z0), side4(t, b, o1, z1), side4(t, a, o1, z1), uv_)
def ring(m, mt, o, z, h, out, uv_):                        # a moulding round a square tower: a sloped underside, a face, a sloped top
    for t in range(4): a, b = o, o + out; fq(m, mt, t, -a, a, a, b, z, z + h * .3, uv_, (-b, b)); fq(m, mt, t, -b, b, b, b, z + h * .3, z + h * .7, uv_); fq(m, mt, t, -b, b, b, a, z + h * .7, z + h, uv_, (-a, a))
def prism(m, mt, x, y, r0, r1, z0, z1, n, uv_, a0=None, per=1):                 # n-sided column; per = how many sides one picture covers
    a0 = PI / n if a0 is None else a0; p = lambda i, r, z: (x + math.cos(a0 + 2 * PI * i / n) * r, y + math.sin(a0 + 2 * PI * i / n) * r, z)
    for i in range(n):
        k_ = i % per; u0, u1 = uv_[0] + (uv_[2] - uv_[0]) * k_ / per, uv_[0] + (uv_[2] - uv_[0]) * (k_ + 1) / per
        if r1 < .02: m.poly(mt, [p(i, r0, z0), p(i + 1, r0, z0), (x, y, z1)], [(u0, uv_[1]), (u1, uv_[1]), ((u0 + u1) / 2, uv_[3])])
        else: m.quad(mt, p(i, r0, z0), p(i + 1, r0, z0), p(i + 1, r1, z1), p(i, r1, z1), (u0, uv_[1], u1, uv_[3]))
def pinn(m, x, y, z, w, h, mt=None, uv_=None, tip=True):   # a stone pinnacle: square shaft, little cornice, crocketed spike, gilt tip
    mt = mt or PAN; uv_ = uv_ or (0, .3, .5, .62); prism(m, mt, x, y, w * .7, w * .7, z, z + h * .45, 4, uv_, PI / 4); prism(m, mt, x, y, w * .7, w * .95, z + h * .45, z + h * .5, 4, uv_, PI / 4); prism(m, mt, x, y, w * .95, 0, z + h * .5, z + h, 4, uv_, PI / 4)
    if tip: prism(m, BEN, x, y, w * .16, 0, z + h * .93, z + h * 1.12, 4, GOLDP, 0)
def rodg(m, x, y, z0, z1, r=.07, cross=True):              # gilt vane: rod, ball, cross
    prism(m, BEN, x, y, r, r * .6, z0, z1, 4, GOLDP); prism(m, BEN, x, y, r * 1.2, r * 3.4, z0 + (z1 - z0) * .52, z0 + (z1 - z0) * .58, 4, GOLDP); prism(m, BEN, x, y, r * 3.4, 0, z0 + (z1 - z0) * .58, z0 + (z1 - z0) * .68, 4, GOLDP)
    if cross: zc = z0 + (z1 - z0) * .85; w = (z1 - z0) * .11; m.box(BEN, x - w, y - r * .6, zc - r, x + w, y + r * .6, zc + r, GOLDP, skip=''); m.box(BEN, x - r * .6, y - w, zc - r, x + r * .6, y + w, zc + r, GOLDP, skip='')
def flagpole(m, x, y, z0, z1, L=9.):
    prism(m, BEN, x, y, .16, .10, z0, z1, 6, STONP); prism(m, BEN, x, y, .28, 0, z1, z1 + .6, 4, GOLDP); N = 7; q = lambda i: (x + .15 + L * i / N, y + math.sin(i * 1.15) * .55 * min(1, i / 2), -.10 * i * i / N)
    for i in range(N): a, b = q(i), q(i + 1); m.quad(FLAG, (a[0], a[1], z1 - L / 2 + a[2]), (b[0], b[1], z1 - L / 2 + b[2]), (b[0], b[1], z1 + b[2]), (a[0], a[1], z1 + a[2]), (i / N, 0, (i + 1) / N, 1))
def bigben(m):                                             # 96.3 m; dials 55 m up, 6.9 m across; hands at the game's own time, 8:47
    def body(o, z0, z1, y0, y1, bw=2.0, rec=.45, c0=None, c1=None):          # a stage of the shaft: corner buttresses, the panelled middle set back between them
        i = o - bw; c0, c1 = (y0, y1) if c0 is None else (c0, c1)          # c0, c1: rows for the corners; lower down the photo has a deep shadow there
        for t in range(4):
            fq(m, BEN, t, -o, -i, o, o, z0, z1, px(2, c0, 43, c1)); fq(m, BEN, t, i, o, o, o, z0, z1, px(43, c0, 2, c1)); fq(m, BEN, t, -i, i, o - rec, o - rec, z0, z1, px(66, y0, 240, y1))
            for s_ in (-1, 1): a, b = side4(t, s_ * i, o, z0), side4(t, s_ * i, o - rec, z0); a, b = (a, b) if s_ < 0 else (b, a); m.quad(BEN, a, b, (*b[:2], z1), (*a[:2], z1), px(330, 964, 380, 1020))
    for t in range(4): fq(m, BEN, t, -7.05, 7.05, 7.05, 7.05, 0, 1.7, px(330, 964, 820, 1020)); fq(m, BEN, t, -7.05, 7.05, 7.05, 6.75, 1.7, 2.1, STONP, (-6.75, 6.75)); fq(m, BEN, t, -6.75, 6.75, 6.75, 6.4, 7., 7.7, STONP, (-6.4, 6.4)); fq(m, BEN, t, -6.4, 6.4, 6.4, 6.05, 19.6, 20.3, STONP, (-6.05, 6.05))
    body(6.75, 2.1, 7., 862, 960, c0=600, c1=698); body(6.4, 7.7, 19.6, 770, 1022, c0=463, c1=715); body(6.05, 20.3, 48, 4, 766)
    for z, h in ((6.6, .5), (13.2, .4), (19.2, .5), (28.0, .4), (29.9, .4), (37.1, .4), (38.9, .4), (47.0, .5)): ring(m, BEN, 6.75 if z < 7 else 6.4 if z < 20 else 6.05, z, h, .24, STONP)
    for t in range(4): a, b, z = side4(t, 5.95, 6.5, 0); pinn(m, a * .985, b * .985, 16.2, 1.25, 6.4, BEN, px(4, 610, 42, 690))
    Z = lambda y: 60.3 - 12.3 * y / 512; U = lambda x: (x - 320 - 256) / 512 * 13.4; ob, of, od = 6.75, 6.5, 6.95
    for t in range(4):
        fq(m, BEN, t, -6.05, 6.05, 6.05, 6.75, 47.4, 48.05, STONP, (-6.75, 6.75)); xl, xr = 392, 755
        fq(m, BEN, t, -ob, U(xl), ob, ob, Z(512), Z(0), px(320, 0, xl, 512)); fq(m, BEN, t, U(xr), ob, ob, ob, Z(512), Z(0), px(xr, 0, 832, 512)); fq(m, BEN, t, U(xl), U(xr), od, od, Z(398), Z(0), px(xl, 0, xr, 398)); fq(m, BEN, t, U(xl), U(xr), of, of, Z(512), Z(398), px(xl, 398, xr, 512))
        fq(m, BEN, t, U(xl), U(xr), of, od, Z(406), Z(398), DARKP)
        for s_, xe in ((-1, U(xl)), (1, U(xr))): a, b = side4(t, xe, ob, 0), side4(t, xe, od, 0); a, b = (a, b) if s_ < 0 else (b, a); m.quad(BEN, (*a[:2], Z(398)), (*b[:2], Z(398)), (*b[:2], Z(0)), (*a[:2], Z(0)), px(388, 0, 394, 398))
        for x0 in range(7): u = U(404 + x0 * 57); m.box(BEN, *[min(p, q) for p, q in zip(side4(t, u - .22, of, 0), side4(t, u + .22, od, 0))][:2], Z(480), *[max(p, q) for p, q in zip(side4(t, u - .22, of, 0), side4(t, u + .22, od, 0))][:2], Z(400), STONP, skip='t')          # corbels under the dial
        c = (U(573), Z(219))
        for th, L, w, tail in ((282, 3.05, .13, .85), (263.5, 1.95, .24, .55)):          # minute hand, hour hand
            s, k_ = math.sin(math.radians(th)), math.cos(math.radians(th)); P = lambda l, e, o: side4(t, c[0] + s * l + k_ * e, o, c[1] + k_ * l - s * e); o = od + (.16 if L > 3 else .10)
            m.poly(BEN, [P(-tail, -w, o), P(L * .55, -w * 1.25, o), P(L, 0, o), P(L * .55, w * 1.25, o), P(-tail, w, o)][::-1], [(DARKP[0], DARKP[1])] * 5)
        fq(m, BEN, t, -6.75, 6.75, 6.75, 6.15, 60.3, 60.35, STONP, (-6.15, 6.15)); fq(m, BEN, t, -6.15, 6.15, 6.15, 6.15, 60.3, 64.1, px(322, 512, 830, 656))
        fq(m, BEN, t, -6.15, 6.15, 6.15, 6.7, 64.1, 64.95, px(322, 690, 830, 718), (-6.7, 6.7)); fq(m, BEN, t, -6.7, 6.7, 6.7, 6.7, 64.95, 65.9, px(322, 657, 830, 690))
        R_ = [(65.0, 6.1), (66.9, 5.05), (69.4, 4.05), (72.2, 3.3)]
        for (z0, o0), (z1, o1) in zip(R_, R_[1:]): fq(m, BEN, t, -o0, o0, o0, o1, z0, z1, px(322, 960 - (z1 - 65) / 7.2 * 238, 830, 960 - (z0 - 65) / 7.2 * 238), (-o1, o1))
        fq(m, BEN, t, -3.3, 3.3, 3.3, 3.75, 72.2, 72.5, GOLDP, (-3.75, 3.75)); fq(m, BEN, t, -3.75, 3.75, 3.75, 3.75, 72.5, 73.5, px(834, 134, 1022, 174)); fq(m, BEN, t, -3.15, 3.15, 3.15, 3.15, 72.5, 77, px(834, 1, 1022, 134))
        fq(m, BEN, t, -3.15, 3.15, 3.15, 3.7, 77, 77.5, px(322, 690, 576, 718), (-3.7, 3.7)); fq(m, BEN, t, -3.7, 3.7, 3.7, 3.7, 77.5, 78.3, px(322, 657, 576, 690))
        S_ = [(77.6, 3.35, 555, 16, 176), (79.8, 2.45, 464, 32, 162), (83.2, 1.55, 323, 52, 141), (87.4, .78, 150, 72, 121), (91.4, .30, 6, 88, 104)]
        for (z0, o0, y0, a0, b0), (z1, o1, y1, a1, b1) in zip(S_, S_[1:]): V = lambda x, y: ((832 + x) / 1024, 1 - (176 + y) / 1024); m.poly(BEN, [side4(t, -o0, o0, z0), side4(t, o0, o0, z0), side4(t, o1, o1, z1), side4(t, -o1, o1, z1)], [V(a0, y0), V(b0, y0), V(b1, y1), V(a1, y1)])
        def crock(rows, n, s_):                            # gilt hooks up the corners of the roofs
            for i in range(n):
                f = (i + .5) / n; z = rows[0][0] + (rows[-1][0] - rows[0][0]) * f
                for r0, r1 in zip(rows, rows[1:]):
                    if r0[0] <= z <= r1[0]: o = r0[1] + (r1[1] - r0[1]) * (z - r0[0]) / (r1[0] - r0[0])
                a = side4(t, o, o, z); d = side4(t, o + s_, o + s_, z + s_ * 1.3); e = side4(t, o, o, z + s_ * 1.5); m.poly(BEN, [a, d, e], [(GOLDP[0], GOLDP[1])] * 3); m.poly(BEN, [a, e, d], [(GOLDP[0], GOLDP[1])] * 3)
        crock(R_, 9, .34); crock(S_, 14, .26)
        a, b, _ = side4(t, 6.35, 6.35, 0); pinn(m, a, b, 60.3, .85, 4.4, BEN, px(4, 610, 42, 690)); rodg(m, a * .99, b * .99, 64.9, 70.6, .085); a, b, _ = side4(t, 3.55, 3.55, 0); rodg(m, a, b, 77.4, 82.2, .06)
    prism(m, BEN, 0, 0, .35, .85, 91.2, 91.7, 8, GOLDP); prism(m, BEN, 0, 0, .85, .85, 91.7, 92.2, 8, GOLDP); prism(m, BEN, 0, 0, .85, .2, 92.2, 92.4, 8, GOLDP); rodg(m, 0, 0, 92.2, 96.3, .13)
    for i in range(6): t = PI * i / 3; [m.box(BEN, math.cos(t) * r - .09, math.sin(t) * r - .09, z, math.cos(t) * r + .09, math.sin(t) * r + .09, z + .2, GOLDP, skip='') for r, z in ((.45, 93.6), (.75, 93.9))]
def vic(m):                                                # the Victoria Tower: 75 m to the parapet, corner turrets to 98 m
    o, w = 11.3, 9.2
    for t in range(4):
        fq(m, VIC, t, -w, w, o, o, 28, 79.5, (0, 0, 1, 1)); fq(m, VIC, t, -w, w, o, o, 13.8, 28, (0, .0, 1, .24)); [fq(m, PAN, t, s_ * w if s_ < 0 else 4.6, -4.6 if s_ < 0 else w, o, o, 0, 13.8, (0, 0, 2, 1.4)) for s_ in (-1, 1)]
        N = 8; q = [(-4.6 + 9.2 * i / (2 * N), 6.6 + 6.4 * math.sin(math.pi / 2 * min(i, 2 * N - i) / N) ** .8) for i in range(2 * N + 1)]          # the great pointed doorway
        for (a, za), (b, zb) in zip(q, q[1:]): m.poly(PAN, [side4(t, a, o, za), side4(t, b, o, zb), side4(t, b, o, 13.8), side4(t, a, o, 13.8)], [(a / 5, za / 10), (b / 5, zb / 10), (b / 5, 1.38), (a / 5, 1.38)]); m.quad(PAN, side4(t, b, o, zb), side4(t, a, o, za), side4(t, a, o - 2, za), side4(t, b, o - 2, zb), PSTONE)
        for s_ in (-1, 1): a, b = side4(t, s_ * 4.6, o, 0), side4(t, s_ * 4.6, o - 2, 0); a, b = (a, b) if s_ < 0 else (b, a); m.quad(PAN, a, b, (*b[:2], 6.6), (*a[:2], 6.6), (0, 0, .5, .66))
        m.quad(BEN, side4(t, -4.6, o - 2, 0), side4(t, 4.6, o - 2, 0), side4(t, 4.6, o - 2, 13.1), side4(t, -4.6, o - 2, 13.1), DARKP)
        for i in range(1, 8): u = -4.6 + 9.2 * i / 8; fq(m, BEN, t, u - .09, u + .09, o - 1.9, o - 1.9, 0, 12.6, GOLDP if i == 4 else STONP)
        for z in (2.6, 5.2, 7.8): fq(m, BEN, t, -4.6, 4.6, o - 1.88, o - 1.88, z, z + .16, STONP)
        a, b, _ = side4(t, 10.3, 10.3, 0); prism(m, PAN, a, b, 3.25, 3.25, 0, 14, 8, (0, 0, 1, 1.4), per=2); prism(m, PAN, a, b, 3.0, 3.0, 14, 79, 8, (0, 0, 1, 6.5), per=2)
        for z in (13.6, 27.6, 42, 49.5, 65, 72, 78.6): prism(m, PAN, a, b, 3.05, 3.35, z, z + .3, 8, PSTONE); prism(m, PAN, a, b, 3.35, 3.35, z + .3, z + .6, 8, PSTONE); prism(m, PAN, a, b, 3.35, 3.0, z + .6, z + .8, 8, PSTONE); fq(m, PAN, t, -w, w, o + .3, o + .3, z + .1, z + .6, (0, .3, 4, .36)); fq(m, PAN, t, -w, w, o + .3, o, z + .6, z + .8, (0, .3, 4, .33))
        prism(m, VTP, a, b, 2.75, 2.6, 79.2, 92, 8, (.02, .02, .98, .98), per=4); prism(m, PAN, a, b, 2.6, 2.9, 91.6, 92.1, 8, PSTONE); prism(m, PAN, a, b, 2.2, 1.25, 92.1, 94.2, 8, (0, .3, .5, .5)); prism(m, PAN, a, b, 1.25, .12, 94.2, 98, 8, (0, .3, .5, .6)); rodg(m, a, b, 97.8, 101, .09, False)
        for i in range(8): r = 2.6; th = PI / 8 + i * PI / 4; pinn(m, a + math.cos(th) * r, b + math.sin(th) * r, 91.4, .42, 3.4, tip=False)
        for i in range(5): u = -7.2 + i * 3.6; x, y, _ = side4(t, u, o, 0); pinn(m, x, y, 78.8, .55, 4.0, tip=False)
        fq(m, IRN, t, -w, w, o - .8, 3., 77.5, 84.5, (0, 0, 4, 2), (-3., 3.)); fq(m, BEN, t, -3, 3, 3, 3, 84.5, 85.6, px(322, 657, 560, 690))
    flagpole(m, 0, 0, 84, 106, 10)
def parliament(g, m):
    X, Y, w_, d_, a = turn('parliament', g['mk']['clock']); VX, VY, _, _, va = turn('parliament', g['mk']['vic']); va = math.radians(va); ca = math.radians(a); nb = 0
    inn = lambda q, x, y, t, r: all(max(abs((p[0] - x) * math.cos(t) + (p[1] - y) * math.sin(t)), abs(-(p[0] - x) * math.sin(t) + (p[1] - y) * math.cos(t))) < r for p in q)
    pan = lambda d, h: (0, 0, max(1, round(d / 1.35)) / 2, h / 10); done = set()
    for mt, p, uv_, y0 in g['f']:
        if inn(p, X, Y, ca, 7.4) or inn(p, VX, VY, va, 13.4): continue
        q = [tuple(v) for v in p]; zs = [v[2] for v in q]; wall = len(q) == 4 and y0 < 90 and math.dist(q[0][:2], q[1][:2]) > .05 and abs(q[0][0] - q[3][0]) < .01 and abs(q[0][1] - q[3][1]) < .01
        if wall:
            d = math.dist(q[0][:2], q[1][:2]); z0, z1 = zs[0], max(zs); h = z1 - z0
            if d >= 3.3 and h >= 6.5:
                n = max(1, round(d / 5.1)); v0 = 0 if z0 < 3 and h > 15 else .22 if h > 15 else .40; s_ = round(q[0][0] + q[0][1]) % 4 / 4; vv = lambda z: v0 + (1 - v0) * (z - z0) / h; m.poly(PRL, q, [(s_, vv(q[0][2])), (s_ + n / 4, vv(q[1][2])), (s_ + n / 4, vv(q[2][2])), (s_, vv(q[3][2]))])
                if d >= 9 and h >= 9 and abs(zs[2] - zs[3]) < .1:                                       # buttresses between the bays
                    ux, uy = (q[1][0] - q[0][0]) / d, (q[1][1] - q[0][1]) / d; t = math.degrees(math.atan2(uy, ux))
                    for i in range(n + 1):
                        L = min(max(d * i / n, .45), d - .45); x, y = q[0][0] + ux * L, q[0][1] + uy * L; key = (round(x / 1.5), round(y / 1.5))
                        if key in done: continue
                        done.add(key); nb += 1; m.at(x, y, 0, t); m.box(PAN, -.5, -.62, z0, .5, .05, z0 + h * .62, (0, 0, .5, h * .062), (0, 0, .25, h * .062), PSTONE, skip='bd'); m.box(PAN, -.42, -.42, z0 + h * .62, .42, .05, z1 + .5, (0, 0, .5, h * .038), (0, 0, .25, h * .038), PSTONE, skip='bd'); m.at(0, 0); nx, ny = uy, -ux; hall = h < 17 or d > 40 and q[0][0] < -35; pinn(m, x + nx * .2, y + ny * .2, z1 + .3, .5 if hall else .62, 2.6 if hall else 5.2, tip=False)
                    m.at(q[0][0], q[0][1], 0, t); [m.box(PAN, 0, -.22, z, d, .03, z + .3, (0, .3, d / 4, .33), PSTONE, PSTONE, skip='b') for z in (z0 + h * .175, z0 + h * .40, z1 - .3)]; m.at(0, 0)
            else: r = pan(d, h); m.poly(PAN, q, [(0, 0), (r[2], 0), (r[2], (q[2][2] - z0) / 10), (0, (q[3][2] - z0) / 10)])
            continue
        A = 0
        if mt == 'slates': A = .5 * math.hypot(*[sum(q[i][j] * q[(i + 1) % len(q)][k_] - q[(i + 1) % len(q)][j] * q[i][k_] for i in range(len(q))) for j, k_ in ((0, 1), (1, 2), (2, 0))])
        if mt == 'slates' and len(q) == 3 and max(zs) - min(zs) > 1.2 and math.dist(q[0][:2], q[1][:2]) < 7.5: b_ = math.dist(q[0][:2], q[1][:2]); h_ = max(zs) - min(zs); m.poly(PAN, q, [(0, .3), (max(.25, round(b_ / 2.7 * 4) / 4), .3), (max(.125, b_ / 5.4), .3 + h_ / 10)]); continue          # turret caps and spires are stone
        if mt == 'slates' and A > 4: m.poly(IRN, q, [(u, v) for u, v in uv_])
        else: m.poly(PAN, q, [(u * .35, .3 + v * .1) for u, v in uv_])
    m.at(X, Y, 0, a); bigben(m); m.at(VX, VY, 0, math.degrees(va)); vic(m); m.at(0, 0); print('parliament buttresses', nb, 'polys', len(m.f))

def light_parl(p, n):                                      # soft uplights: a pool every 10 m along the walls, more on the two towers, the clock stage brightest of all
    g = G['parliament']; near = lambda k: max(abs(p[0] - loc('parliament', *g['mk'][k][:2])[0]), abs(p[1] - loc('parliament', *g['mk'][k][:2])[1])); z = max(0, p[2]); side = 1 if abs(n[2]) < .6 else .8 if n[2] > 0 else .9; shade = .86 + .14 * abs(n[0] * .8 + n[1] * .6)
    if near('clock') < 11: k_ = .92 - .30 * min(1, z / 40) + (.42 * min(1, max(0, z - 44) / 8)); c = (1, .93, .76)
    elif near('vic') < 17: k_ = .95 - .35 * min(1, z / 60) + .3 * min(1, max(0, z - 74) / 10); c = (1, .86, .62)
    else: k_ = .92 - .52 * min(1, z / 26) + (.25 if z > 34 else 0); c = (1, .84, .58)
    k_ *= side * shade; return tuple(v * k_ for v in c)
FL['parliament'] = light_parl
