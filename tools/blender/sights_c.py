"""Third group: the arches, the monuments with figures, Harrods, Westminster Cathedral, Tate Modern, the BT Tower. Run from inside shot_x.py after sights_b.py."""
MEMO, HAR, CTH, TAT, BTT_, TENT = T('sight_memo'), T('lit_harr'), T('lit_cath'), T('lit_tate'), T('lit_btt'), T('sight_tent')
GILT, MARB, BRNZ, GABL, SPIR, FRIZ, CLUS, RELB, RELM = pk(4, 388, 124, 508), pk(132, 388, 252, 508), pk(260, 388, 380, 508), pk(0, 0, 256, 320), pk(262, 4, 380, 318), pk(2, 322, 382, 382), pk(388, 2, 508, 250), pk(386, 268, 510, 380), pk(386, 396, 510, 508)
fig = lambda m, x, y, z, s, a=0., r=MARB, **o: statue(m, x, y, z, s, a, MEMO, r, **o)
def horse(m, x, y, z, L, t, rear=0., r=BRNZ):              # L metres nose to tail; rear = how far the front is off the ground, radians
    s_ = L / 2.6; c, d = math.cos(t), math.sin(t); cr, sr = math.cos(rear), math.sin(rear)
    def P(a, b, h): a2, h2 = -.8 + (a + .8) * cr - (h - 1.) * sr, 1. + (a + .8) * sr + (h - 1.) * cr; return (x + (a2 * c - b * d) * s_, y + (a2 * d + b * c) * s_, z + h2 * s_)
    LF = lambda q, n=6: loft(m, MEMO, P, q, n, r)
    LF([(-1.02, 0, 1.15, .14, .16), (-.85, 0, 1.18, .30, .33), (-.45, 0, 1.14, .30, .34), (.1, 0, 1.12, .29, .33), (.5, 0, 1.16, .30, .38), (.72, 0, 1.22, .20, .30)], 8); LF([(.52, 0, 1.30, .16, .30), (.78, 0, 1.58, .12, .24), (.96, 0, 1.86, .09, .17), (1.02, 0, 2.02, .08, .10)]); LF([(.92, 0, 1.98, .10, .13), (1.14, 0, 1.90, .10, .12), (1.38, 0, 1.76, .07, .08), (1.46, 0, 1.72, .06, .06)]); LF([(-1.0, 0, 1.25, .06, .08), (-1.25, 0, 1.15, .07, .10), (-1.38, 0, .75, .05, .08)], 5)
    for q in (-1, 1):
        LF([(.98, q * .06, 2.05, .02, .03), (.96, q * .07, 2.2, .01, .02)], 4)
        for A in ([(-.78, q * .17, 1.05), (-.70, q * .18, .72), (-.92, q * .18, .42), (-.86, q * .18, .03)], [(.52, q * .16, 1.02), (.62 + (.28 if q > 0 or rear else 0), q * .16, .72 + (.16 if q > 0 or rear else 0)), (.58 + (.16 if q > 0 or rear else 0), q * .16, .40 + (.1 if q > 0 or rear else 0)), (.60, q * .16, .06 + (.2 if q > 0 or rear else 0))]):
            for (p, q_), w in zip(zip(A, A[1:]), (.11, .07, .055)): rod(m, P(*p), P(*q_), w * 2 * s_, (r[0] + .02, r[1] + .02, r[2] - .08, r[3] - .06), MEMO)
def cube(m, x0, y0, z0, x1, y1, z1, u=STONEP, top=STONEP, mt=None, skip='d'): m.box(mt or COLS, x0, y0, z0, x1, y1, z1, u, u, top, skip=skip)
def ring4(m, w, d, z, h, out, u=CORN, mt=None, per=4):     # a moulding round a block w x d standing on the middle
    C4 = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]; [strip(m, mt or COLS, (*a, 0), (*b, 0), z, h, out, u, per) for a, b in zip(C4, C4[1:] + C4[:1])]
def panel(m, x, z0, w, h, y, u, mt=None, s=1):             # a carved panel on the front (s = 1) or the back (s = -1), with a raised frame
    a, b = (x - w / 2, x + w / 2) if s > 0 else (x + w / 2, x - w / 2); y *= s; m.quad(mt or COLS, (a, -y, z0), (b, -y, z0), (b, -y, z0 + h), (a, -y, z0 + h), u)
    for x0, x1, za, zb in ((x - w / 2 - .14, x + w / 2 + .14, z0 - .14, z0), (x - w / 2 - .14, x + w / 2 + .14, z0 + h, z0 + h + .14), (x - w / 2 - .14, x - w / 2, z0, z0 + h), (x + w / 2, x + w / 2 + .14, z0, z0 + h)): cube(m, x0, min(-y, -y - .1 * s), za, x1, max(-y, -y - .1 * s), zb, skip='')
def gates(m, x0, x1, h, y):                                # bronze gates standing open against the sides of the arch
    for x, sgn in ((x0, 1), (x1, -1)):
        w = (x1 - x0) / 2 * .92
        for i in range(8): v = y + w * i / 7; m.box(MEMO, x + sgn * .08 - .04, v - .04, .1, x + sgn * .08 + .04, v + .04, h * (.94 + .06 * (i % 2)), BRNZ, BRNZ, BRNZ, skip='db')
        for z in (.15, h * .32, h * .62, h * .9): m.box(MEMO, x + sgn * .08 - .05, y, z, x + sgn * .08 + .05, y + w, z + .14, BRNZ, BRNZ, BRNZ, skip='')
        for z in (h * .16, h * .47, h * .76): [m.quad(MEMO, *([(x + sgn * .08, v - .22, z), (x + sgn * .08, v + .22, z), (x + sgn * .08, v + .22, z + .5), (x + sgn * .08, v - .22, z + .5)][::e]), RELB) for v in (y + w * .27, y + w * .72) for e in (1, -1)]
def archivolt(m, x0, x1, ch, y, mt=None):                  # raised stone ring and keystone round an opening
    r = (x1 - x0) / 2; X = (x0 + x1) / 2; sp = ch - r; N = 12
    for s in (-1, 1):
        for i in range(N): a, b = PI * i / N, PI * (i + 1) / N; p = lambda t, R, o: (X - math.cos(t) * R, s * (y + o), sp + math.sin(t) * R); q = [p(a, r, .12), p(b, r, .12), p(b, r + .5, .12), p(a, r + .5, .12)]; m.quad(COLS, *(q if s < 0 else q[::-1]), (STONEP[0], STONEP[1], STONEP[0] + .1, STONEP[1] + .1)); q = [p(a, r + .5, .12), p(b, r + .5, .12), p(b, r + .5, 0), p(a, r + .5, 0)]; m.quad(COLS, *(q if s < 0 else q[::-1]), STONEP)
        cube(m, X - .28, min(s * y, s * (y + .3)), ch - .1, X + .28, max(s * y, s * (y + .3)), ch + .85, skip=''); [cube(m, x - .5 if x == x0 else x, min(s * y, s * (y + .16)), sp - .3, x if x == x0 else x + .5, max(s * y, s * (y + .16)), sp, CORN, skip='') for x in (x0, x1)]
# ---- Marble Arch
k = 'marble'; m = M[k]; X, Y, w, d, a = turn(k, G[k]['mk']['rect']); m.at(X, Y, 0, a); SP = ((-7.4, -4.6, 4.9), (-2.3, 2.3, 8.2), (4.6, 7.4, 4.9)); arches(m, 18, 9, 9.6, SP, 2.4, DS); [archivolt(m, *q, 4.5) for q in SP]
for s in (-1, 1):
    for x in (-8.35, -3.45, 3.45, 8.35): cube(m, x - .85, min(s * 4.4, s * 6.0), 0, x + .85, max(s * 4.4, s * 6.0), 1.5); column(m, x, s * 5.2, 1.5, 9.5, .52); cube(m, x - .75, min(s * 4.4, s * 5.95), 9.5, x + .75, max(s * 4.4, s * 5.95), 10.4, skip=''); cube(m, x - .8, min(s * 3.9, s * 5.4), 10.7, x + .8, max(s * 3.9, s * 5.4), 12.7, skip='')
    for x in (-6.0, 6.0): panel(m, x, 5.75, 3.0, 1.5, 4.54, (FRIZ[0] + (.0 if x < 0 else .36), FRIZ[1], FRIZ[0] + (.36 if x < 0 else .73), FRIZ[3]), MEMO, -s); [fig(m, x + q * .8, s * 4.75, 7.9, 1.5, s * PI / 2) for q in (-1, 1)] if 0 else None
    for x in (-1, 1): fig(m, x * 1.55, s * 4.72, 7.35, 1.7, s * PI / 2, wings=True)
ring4(m, 18, 9, 9.3, 1.1, .75); ring4(m, 17.4, 8.4, 12.2, .8, .5); [gates(m, q[0], q[1], 4.2 if q[1] - q[0] > 3 else 3.0, -1.5) for q in SP]; m.at(0, 0)
# ---- Wellington Arch: four horses, the chariot and the angel of peace
k = 'welling'; m = M[k]; X, Y, w, d, a = turn(k, G[k]['mk']['rect']); m.at(X, Y, 0, a); arches(m, 21, 12, 13.2, ((-3.2, 3.2, 10.6),), 5.2, DS); archivolt(m, -3.2, 3.2, 10.6, 6)
for s in (-1, 1):
    for x in (-9.3, -5.0, 5.0, 9.3): cube(m, x - 1.1, min(s * 5.9, s * 7.7), 0, x + 1.1, max(s * 5.9, s * 7.7), 2.0); column(m, x, s * 6.75, 2.0, 13.1, .72, n=12)
    for x0, x1 in ((-10.3, -4.0), (4.0, 10.3)): cube(m, x0, min(s * 5.9, s * 7.75), 13.1, x1, max(s * 5.9, s * 7.75), 14.6, skip='')
    for x in (-7.15, 7.15): m.quad(COLS, *[(x + u * s, s * 6.03, z) for u, z in ((.7, 3.8), (-.7, 3.8), (-.7, 6.8), (.7, 6.8))], SHADE); panel(m, x, 8.4, 2.4, 2.4, 6.05, RELM, MEMO, -s)
    panel(m, 0, 15.6, 9, 2.2, 6.3 if 0 else 5.72, FRIZ, MEMO, -s)
ring4(m, 21, 12, 13.6, 1.4, .95); ring4(m, 20.4, 11.4, 18.4, 1.0, .6); gates(m, -3.2, 3.2, 6.2, -2.5); cube(m, -5, -4.6, 19.2, 5, 4.4, 20.6); ring4(m, 10, 9, 20.1, .6, .3)
for i, x in enumerate((-3.1, -1.05, 1.05, 3.1)): horse(m, x, -2.0 + abs(x) * .28, 20.7, 4.3, -PI / 2 + x * .07, .34 + .05 * (i % 2))
prism(m, MEMO, 0, 2.0, 1.5, 1.7, 21.6, 23.2, 10, BRNZ); prism(m, MEMO, 0, 2.0, .3, 1.5, 21.4, 21.6, 10, BRNZ); [prism(m, MEMO, x, 2.4, .1, .1, 20.7, 21.8, 6, BRNZ) for x in (-1.4, 1.4)]
for x in (-1.75, 1.75):
    for i in range(12): t0, t1 = 2 * PI * i / 12, 2 * PI * (i + 1) / 12; rod(m, (x, 2.4 + math.cos(t0) * 1.1, 21.8 + math.sin(t0) * 1.1), (x, 2.4 + math.cos(t1) * 1.1, 21.8 + math.sin(t1) * 1.1), .16, BRNZ, MEMO); (i % 2 == 0) and rod(m, (x, 2.4, 21.8), (x, 2.4 + math.cos(t0) * 1.1, 21.8 + math.sin(t0) * 1.1), .09, BRNZ, MEMO)
statue(m, 0, 1.7, 23.0, 5.8, -PI / 2, MEMO, BRNZ, wings=True, arm=1); m.at(0, 0)
# ---- Nelson's Column
k = 'nelson'; m = M[k]; X, Y, w, d, a = turn(k, G[k]['mk']['rect']); column(m, X, Y, 14.0, 43.6, 1.95, n=14); tw = math.degrees(math.atan2(-2.6 + 4.5, 4.4 + 2.5)); m.at(X, Y, 0, tw)
for t in range(4): P = lambda u, o, z: side4(t, u, o, z); m.quad(MEMO, P(-1.9, 2.72, 6.0), P(1.9, 2.72, 6.0), P(1.9, 2.72, 10.4), P(-1.9, 2.72, 10.4), RELB); [m.quad(COLS, P(u0, 2.80, z0), P(u1, 2.80, z0), P(u1, 2.80, z1), P(u0, 2.80, z1), STONEP) for u0, u1, z0, z1 in ((-2.2, 2.2, 5.6, 6.0), (-2.2, 2.2, 10.4, 10.8), (-2.2, -1.9, 6.0, 10.4), (1.9, 2.2, 6.0, 10.4))]
ring4(m, 5.3, 5.3, 4.7, .9, .35); ring4(m, 5.3, 5.3, 11.4, 1.3, .75); prism(m, COLS, 0, 0, 1.5, 1.3, 44.0, 46.0, 14, STONEP, per=4); statue(m, 0, 0, 46.0, 5.4, -PI / 2, COLS); m.box(COLS, -.95, -.45, 50.95, .95, .45, 51.35, STONEP, STONEP, STONEP, skip=''); m.box(COLS, -.5, -.38, 51.3, .5, .38, 51.75, STONEP, STONEP, STONEP, skip='d'); rod(m, (-.9, -.35, 49.2), (-1.0, -.2, 46.1), .16, STONEP, COLS); m.at(0, 0)
for i in range(4): t = math.radians(a) + PI / 4 + i * PI / 2; x, y = X + math.cos(t) * 13.6, Y + math.sin(t) * 13.6; m.at(x, y, 0, a); cube(m, -2.1, -2.1, 0, 2.1, 2.1, 2.3); ring4(m, 4.2, 4.2, 1.8, .55, .22); ring4(m, 4.2, 4.2, 0, .5, .2); m.at(0, 0); lion(m, x, y, 2.3, 6.2, t)
# ---- Victoria Memorial
k = 'victoria'; m = M[k]; lathe(m, DS, 0, 0, [(11.5, 0), (11.5, .5), (10.4, .5), (10.4, 1.0), (9.2, 1.0), (9.2, 1.5)], 24, 8); m.quad(DS, (-6.5, -6.5, 1.5), (6.5, -6.5, 1.5), (6.5, 6.5, 1.5), (-6.5, 6.5, 1.5), (0, 0, 3, 3)); m.at(0, 0, 0, -40)
prism(m, COLS, 0, 0, 5.4, 5.2, 1.5, 5.4, 16, STONEP, per=4); prism(m, COLS, 0, 0, 5.2, 5.7, 5.4, 5.9, 16, CORN, per=4); m.poly(COLS, [(math.cos(2 * PI * i / 16) * 5.7, math.sin(2 * PI * i / 16) * 5.7, 5.9) for i in range(16)], [(STONEP[0] + .2, STONEP[1] + .2)] * 16)
cube(m, -2.2, -2.2, 5.9, 2.2, 2.2, 15.0); ring4(m, 4.4, 4.4, 5.9, .8, .3); ring4(m, 4.4, 4.4, 12.6, .5, .25); ring4(m, 4.4, 4.4, 14.2, 1.1, .7); cube(m, -1.6, -1.6, 15.2, 1.6, 1.6, 17.2); ring4(m, 3.2, 3.2, 16.6, .6, .3)
for t in range(4):
    P = lambda u, o, z: side4(t, u, o, z); N = 8; m.poly(COLS, [P(-1.15, 2.23, 6.6), P(1.15, 2.23, 6.6)] + [P(math.cos(PI * i / N) * 1.15, 2.23, 10.6 + math.sin(PI * i / N) * 1.15) for i in range(N + 1)], [((SHADE[0] + SHADE[2]) / 2 + .02 * math.cos(i), (SHADE[1] + SHADE[3]) / 2 + .02 * math.sin(i)) for i in range(N + 3)]); [pilaster(m, P(-2.2, 2.2, 0), P(2.2, 2.2, 0), u, 6.6, 12.6, .55) for u in (.45, 3.95)]
    q = P(0, 3.4, 5.9); an_ = -PI / 2 + t * PI / 2
    if t == 0: fig(m, q[0], q[1], 6.0, 6.2, an_, seat=True); cube(m, q[0] - 1.35, q[1] + .3, 5.9, q[0] + 1.35, q[1] + 1.2, 10.2, skip='d')
    else: fig(m, q[0], q[1], 5.9, 5.0, an_, wings=True); [fig(m, P(u, 3.9, 0)[0], P(u, 3.9, 0)[1], 5.9, 2.9, an_, seat=u < 0) for u in (-1.5, 1.5)]
    e = P(4.6, 4.6, 0); fig(m, e[0], e[1], 1.5, 2.7, an_ + PI / 4, seat=True); g = side4(t, 1.15, 1.15, 0); fig(m, g[0], g[1], 17.2, 2.4, an_ + PI / 4, GILT, seat=True)
    b = P(7.4, 7.4, 0) if 0 else (math.cos(an_ + PI / 4) * 10.2, math.sin(an_ + PI / 4) * 10.2); cube(m, b[0] - 1.1, b[1] - 1.1, 0, b[0] + 1.1, b[1] + 1.1, 2.9); lion(m, b[0], b[1], 2.9, 3.0, an_ + PI / 4); statue(m, b[0] + math.cos(an_ - PI / 4) * .75, b[1] + math.sin(an_ - PI / 4) * .75, 2.9, 3.4, an_ + PI / 4, MEMO, BRNZ, arm=1)
prism(m, MEMO, 0, 0, .7, .9, 17.2, 18.6, 10, GILT); prism(m, MEMO, 0, 0, .9, .3, 18.6, 19.2, 10, GILT); fig(m, 0, 0, 19.1, 5.4, -PI / 2, GILT, wings=True, arm=1); m.at(0, 0)
# ---- Eros: the bronze fountain and the archer on one foot
k = 'eros'; m = M[k]; lathe(m, DS, 0, 0, [(4.6, 0), (4.6, .2), (4.1, .2), (4.1, .42), (3.6, .42), (3.6, .6)], 8, 4); [prism(m, MEMO, 0, 0, r0, r1, z0, z1, n, BRNZ, per=p) for r0, r1, z0, z1, n, p in ((2.9, 3.2, .6, 1.15, 8, 1), (3.2, 2.9, 1.15, 1.3, 8, 1), (1.7, 1.2, 1.25, 2.0, 8, 1), (1.2, 1.9, 2.0, 2.5, 8, 1), (1.9, 1.75, 2.5, 2.75, 8, 1), (.95, .6, 2.75, 3.5, 8, 1), (.6, .5, 3.5, 4.9, 8, 1), (.5, 1.05, 4.9, 5.4, 8, 1), (1.05, .95, 5.4, 5.6, 8, 1), (.5, .26, 5.6, 6.4, 8, 1), (.26, .3, 6.4, 6.8, 8, 1))]
for z, r in ((1.3, 2.9), (2.75, 1.75), (5.6, .95)): m.poly(MEMO, [(math.cos(2 * PI * i / 8) * r, math.sin(2 * PI * i / 8) * r, z) for i in range(8)], [(BRNZ[0] + .02 * (i % 4), BRNZ[1] + .02 * (i % 3)) for i in range(8)])
for i in range(8): t = 2 * PI * (i + .5) / 8; statue(m, math.cos(t) * 1.62, math.sin(t) * 1.62, 2.7, .95, t, MEMO, BRNZ, seat=i % 2 == 0)
ALU = pk(150, 395, 250, 500); s_ = 2.5 / 1.8; PE = lambda f, g, h: ((f * math.cos(.5) - g * math.sin(.5)) * s_, (f * math.sin(.5) + g * math.cos(.5)) * s_, 6.8 + h * s_); LE = lambda q, n=6: loft(m, MEMO, PE, q, n, ALU); RE = lambda p, q, w: rod(m, PE(*p), PE(*q), w * s_, (ALU[0], ALU[1], ALU[0] + .06, ALU[1] + .08), MEMO)
RE((.02, .04, .0), (.06, .05, .42), .10); RE((.06, .05, .42), (.05, .08, .86), .15); RE((.05, -.08, .86), (-.18, -.10, .52), .15); RE((-.18, -.10, .52), (-.62, -.12, .56), .10); RE((-.62, -.12, .56), (-.76, -.12, .50), .07)
prism(m, MEMO, *PE(.08, 0, 0)[:2], .20, .16, PE(0, 0, .82)[2], PE(0, 0, 1.08)[2], 7, ALU); prism(m, MEMO, *PE(.14, 0, 0)[:2], .19, .25, PE(0, 0, 1.08)[2], PE(0, 0, 1.40)[2], 7, ALU); prism(m, MEMO, *PE(.22, 0, 0)[:2], .10, .14, PE(0, 0, 1.44)[2], PE(0, 0, 1.58)[2], 7, ALU); prism(m, MEMO, *PE(.22, 0, 0)[:2], .15, .07, PE(0, 0, 1.58)[2], PE(0, 0, 1.72)[2], 7, ALU)
RE((.16, .20, 1.36), (.45, .30, 1.42), .08); RE((.45, .30, 1.42), (.78, .22, 1.46), .065); RE((.16, -.20, 1.36), (-.02, -.42, 1.30), .08); RE((-.02, -.42, 1.30), (.22, -.30, 1.46), .065); BW = [(.62 + .24 * math.cos(v), .22, 1.46 + .52 * math.sin(v)) for v in (-1.4, -.9, -.4, 0, .4, .9, 1.4)]; [RE(p, q, .035) for p, q in zip(BW, BW[1:])]
for q in (-1, 1): W_ = [(0, q * .08, 1.34), (-.26, q * .34, 1.86), (-.50, q * .56, 2.02), (-.62, q * .62, 1.72), (-.44, q * .44, 1.30), (-.16, q * .16, 1.08)]; [m.poly(MEMO, [PE(*v) for v in W_][::e], [(ALU[0] + .03 * (i % 3), ALU[1] + .04 * (i % 4)) for i in range(6)]) for e in (1, -1)]
# ---- Albert Memorial: steps, carved podium, clustered columns, mosaic gables, the tall gilt spire
k = 'albertm'; m = M[k]; m.at(0, 0, 0, 3); [bx_(m, DS, 0, 0, i * .45, 34 - i * 3.2, 34 - i * 3.2, .45) for i in range(5)]
cube(m, -7.2, -7.2, 2.25, 7.2, 7.2, 6.4); ring4(m, 14.4, 14.4, 2.25, .6, .3); ring4(m, 14.4, 14.4, 5.9, .6, .4); cube(m, -5.6, -5.6, 6.4, 5.6, 5.6, 7.0)
for t in range(4):
    P = lambda u, o, z: side4(t, u, o, z); an_ = -PI / 2 + t * PI / 2; m.quad(MEMO, P(-7.1, 7.24, 3.1), P(7.1, 7.24, 3.1), P(7.1, 7.24, 5.7), P(-7.1, 7.24, 5.7), FRIZ); m.quad(MEMO, P(-5.6, 5.62, 14.6), P(5.6, 5.62, 14.6), P(5.6, 5.62, 28.6 - 5), P(-5.6, 5.62, 28.6 - 5), (GABL[0], GABL[1], GABL[2], .69)) if 0 else None
    e = side4(t, 4.7, 4.7, 0); [prism(m, MEMO, e[0] + a_ * .62, e[1] + b_ * .62, .52, .52, 7.0, 16.6, 8, CLUS, per=4) for a_ in (-1, 1) for b_ in (-1, 1)]; cube(m, e[0] - 1.35, e[1] - 1.35, 7.0, e[0] + 1.35, e[1] + 1.35, 7.7); cube(m, e[0] - 1.4, e[1] - 1.4, 16.4, e[0] + 1.4, e[1] + 1.4, 17.4, CORN, skip='')
    uv5 = lambda u, z: (GABL[0] + (GABL[2] - GABL[0]) * (u + 5.9) / 11.8, 1 - (6 + (31.6 - z) / 16.4 * 314) / 512); N = 10; arc_ = [(math.copysign(3.35 * (1 - abs(1 - 2 * i / N) ** 1.0 * 0) * abs(math.cos(PI * i / N)), math.cos(PI * i / N)), 16.6 + 4.6 * math.sin(PI * i / N) ** .8) for i in range(N + 1)]          # the gabled front with its arch cut out
    for (u0, z0), (u1, z1) in zip(arc_, arc_[1:]): m.poly(MEMO, [P(u1, 5.9, z1), P(u0, 5.9, z0), P(u0, 5.9, 23.4), P(u1, 5.9, 23.4)], [uv5(u1, z1), uv5(u0, z0), uv5(u0, 23.4), uv5(u1, 23.4)]); m.quad(MEMO, P(u0, 5.9, z0), P(u1, 5.9, z1), P(u1, 4.4, z1), P(u0, 4.4, z0), GILT)
    [m.poly(MEMO, [P(u0, 5.9, 16.6), P(u1, 5.9, 16.6), P(u1, 5.9, 23.4), P(u0, 5.9, 23.4)], [uv5(u0, 16.6), uv5(u1, 16.6), uv5(u1, 23.4), uv5(u0, 23.4)]) for u0, u1 in ((-5.9, -3.35), (3.35, 5.9))]; m.poly(MEMO, [P(-5.9, 5.9, 23.4), P(5.9, 5.9, 23.4), P(0, 5.9, 31.4)], [uv5(-5.9, 23.4), uv5(5.9, 23.4), uv5(0, 31.4)])
    for q in (-1, 1): a_, b_ = P(q * 6.2, 6.2, 23.1), P(0, 6.2, 31.8); c_, d_ = P(q * 6.2, 5.2, 23.1), P(0, 5.2, 31.8); up = lambda v: (*v[:2], v[2] + .5); m.quad(MEMO, *((a_, up(a_), up(b_), b_) if q < 0 else (b_, up(b_), up(a_), a_))[::-1 if q else 1], GILT); r0, r1 = P(q * 6.2, 0, 23.6), P(0, 0, 32.3); m.quad(SL, *((up(a_), r0, r1, up(b_)) if q > 0 else (r0, up(a_), up(b_), r1)), (0, 0, 2, 3))
    prism(m, MEMO, e[0] * 1.24, e[1] * 1.24, .55, .5, 17.4, 26, 8, SPIR, per=4); prism(m, MEMO, e[0] * 1.24, e[1] * 1.24, .6, .05, 26, 30.5, 8, SPIR, per=4); rodg(m, e[0] * 1.24, e[1] * 1.24, 30.2, 31.8, .06, False)
    fig(m, e[0] * 1.42, e[1] * 1.42, 6.4, 3.4, an_ + PI / 4); [fig(m, e[0] * 1.42 + math.cos(an_ + PI / 4 + q) * 1.0, e[1] * 1.42 + math.sin(an_ + PI / 4 + q) * 1.0, 6.4, 2.5, an_ + PI / 4 + q * .5, seat=True) for q in (-1.4, 1.4)]
    o = (math.cos(an_ + PI / 4) * 17.6, math.sin(an_ + PI / 4) * 17.6); cube(m, o[0] - 2.0, o[1] - 2.0, 0, o[0] + 2.0, o[1] + 2.0, 2.6); ring4(m, 0, 0, 0, 0, 0) if 0 else None; fig(m, o[0], o[1], 2.6, 3.8, an_ + PI / 4, seat=True); [fig(m, o[0] + math.cos(an_ + PI / 4 + q) * 1.3, o[1] + math.sin(an_ + PI / 4 + q) * 1.3, 2.6, 2.7, an_ + PI / 4 + q * .6) for q in (-1.5, 1.5, 3.1)]
[turret(m, 0, 0, 0, [(4, w0, w1, z0, z1, SPIR, None)], MEMO) if 0 else prism(m, MEMO, 0, 0, w0 * 1.42, w1 * 1.42, z0, z1, 4, SPIR, PI / 4) for w0, w1, z0, z1 in ((2.4, 2.2, 28, 35), (1.75, 1.6, 35, 41), (1.2, 1.0, 41, 46.5), (.7, .1, 46.5, 52))]
for z, w_, s_, n in ((31.5, 2.7, 2.6, 4), (35.0, 2.1, 2.4, 4), (41.0, 1.4, 1.9, 4)): [fig(m, math.cos(PI / 4 + i * PI / 2) * w_ * 1.25, math.sin(PI / 4 + i * PI / 2) * w_ * 1.25, z, s_, PI / 4 + i * PI / 2, GILT, wings=z > 34) for i in range(n)]
prism(m, MEMO, 0, 0, .1, .5, 51.6, 52.1, 8, GILT); prism(m, MEMO, 0, 0, .5, .1, 52.1, 52.6, 8, GILT); m.box(MEMO, -.12, -.12, 52.5, .12, .12, 55.4, GILT, GILT, GILT, skip=''); m.box(MEMO, -.8, -.1, 54.2, .8, .1, 54.45, GILT, GILT, GILT, skip='')
cube(m, -1.8, -1.8, 7.0, 1.8, 1.8, 9.2); ring4(m, 3.6, 3.6, 8.8, .5, .25); fig(m, 0, .3, 9.2, 6.6, -PI / 2, GILT, seat=True); m.box(MEMO, -1.3, .5, 9.2, 1.3, 1.6, 12.6, GILT, GILT, GILT, skip='d'); m.at(0, 0)
# ---- Tate Modern: the long brick front, tall steel windows, the chimney
k = 'tate'; m = M[k]; TWN, TPL = pk(2, 2, 250, 508), pk(262, 40, 508, 508)
dress(k, [dict(z=(0, 25), m=TAT, uv=TWN, bay=12.6, narrow=.55, only=lambda q, d: 24 < q[2][2] < 29 and q[0][2] < 1 and q[0][1] > 0)], {'*': (FELT, None)}, (TAT, TPL, 12.), [(-.9, .8, .25, STONEP)])
m.at(-69, 48.1, 0, math.degrees(math.atan2(34.8 - 48.1, 94.8 + 69))); LT = math.dist((-69, 48.1), (94.8, 34.8)); m.box(BTT_, 5, -19, 26, LT - 5, -7, 35.0, (0, .02, 9, .49), (0, .02, 1, .49), skip='d'); m.box(COLS, 4.4, -19.6, 35.0, LT - 4.4, -6.4, 35.7, STONEP, STONEP, STONEP, skip=''); m.at(0, 0)
[m.quad(RB, (12.2 + u + .55, 45.9, 28), (12.2 + u - .55, 45.9, 28), (12.2 + u - .55, 45.9, 88), (12.2 + u + .55, 45.9, 88), BR) for u in (-3.2, 0, 3.2)]
# ---- BT Tower
k = 'btt'; m = M[k]; dress(k, [dict(z=(0, None), m=BTT_, uv=(0, .01, .5, .5), bay=6, narrow=.3, only=lambda q, d: q[2][2] - q[0][2] < 9), dict(z=(24, 100), m=RB, uv=BR, bay=90, narrow=0, only=lambda q, d: 0)], {'*': (FELT, None)}, (COLS, STONEP, 6.), [(-.5, .5, .25, STONEP)], lambda mt, q: is_wall(q) and q[0][2] > 20 and q[2][2] < 101)
prism(m, BTT_, 0, 0, 8.3, 8.3, 30, 110, 20, (0, 0, 1, 1), per=5) if 0 else [prism(m, BTT_, 0, 0, 8.3, 8.3, 30 + i * 13.34, 30 + (i + 1) * 13.34, 20, (0, .005, 1, .995), per=5) for i in range(6)]; lathe(m, T('glow_blue'), 0, 0, [(10.4, 158), (10.4, 165)], 18, 1); [prism(m, COLS, 0, 0, 8.6, 8.6, z, z + .5, 18, STONEP, per=3) for z in (112, 119, 126, 133, 141)]
[lathe(m, COLS, math.cos(t) * 7.4, math.sin(t) * 7.4, [(.3, z), (1.7, z + .4), (1.7, z + 3.2), (.3, z + 3.6)], 9, .1, .05) for z in (114, 121, 128, 136) for t in (.3, 1.6, 2.8, 4.1, 5.3)]; rod(m, (0, 0, 176), (0, 0, 191), .8, BR, RB); bx_(m, T('glow_red'), 0, 0, 191, .7, .7, .7)
# ---- Harrods: terracotta over shop windows with green blinds, the dome, corner cupolas
k = 'harrods'; m = M[k]; HUP, HGR, HCR, HBR = pk(1, 1, 255, 404), pk(257, 4, 511, 250), pk(258, 404, 510, 440), pk(262, 320, 505, 396)
dress(k, [dict(z=(0, 5.6), m=HAR, uv=HGR, bay=6.4, narrow=.3), dict(z=(5.6, 25.9), m=HAR, uv=HUP, bay=9.0, narrow=.25)], {'*': (FELT, None)}, (HAR, HBR, 6.), [(5.3, .9, .5, HCR, HAR), (14.6, .7, .35, HCR, HAR), (-1.0, 1.3, .8, HCR, HAR)])
[prism(m, mt_, 0, 0, r0, r1, z0, z1, 20, u, per=p) for r0, r1, z0, z1, u, p, mt_ in ((9, 9, 26, 32, pk(4, 30, 252, 200), 4, HAR), (9, 9.6, 32, 32.6, HCR, 4, HAR), (9.6, 9.0, 32.6, 33, HCR, 4, HAR), (9.0, 8.2, 33, 36, SCALES, 2, COLS), (8.2, 6.2, 36, 39, SCALES, 2, COLS), (6.2, 2.4, 39, 41.4, SCALES, 2, COLS), (1.9, 1.9, 41.2, 44.4, STONEP, 4, COLS), (2.3, .2, 44.4, 46.6, SCALES, 2, COLS))]; rodg(m, 0, 0, 46.4, 50, .12)
HB = [loc(k, *p) for p in G[k]['base'][:-1]]
def corners(B, n=6):                                       # the sharpest turns of the outline
    A = [(abs(math.pi - abs((math.atan2(B[(i + 2) % len(B)][1] - B[(i + 1) % len(B)][1], B[(i + 2) % len(B)][0] - B[(i + 1) % len(B)][0]) - math.atan2(B[(i + 1) % len(B)][1] - B[i][1], B[(i + 1) % len(B)][0] - B[i][0])) % (2 * PI) - math.pi)), B[(i + 1) % len(B)]) for i in range(len(B))]; O = []
    for v, p in sorted(A, key=lambda v: -v[0]):
        if v > .3 and all(math.dist(p, o) > 22 for o in O): O.append(p)
    return O[:n]
for x, y in corners(HB): f = 1 - 3.4 / math.hypot(x, y); x, y = x * f, y * f; [prism(m, mt_, x, y, r0, r1, z0, z1, 10, u, per=p) for r0, r1, z0, z1, u, p, mt_ in ((3.0, 3.0, 26, 31, pk(4, 30, 128, 200), 2, HAR), (3.0, 3.5, 31, 31.5, HCR, 5, HAR), (3.4, 2.6, 31.5, 33.6, SCALES, 2, COLS), (2.6, .5, 33.6, 35.6, SCALES, 2, COLS), (.5, .1, 35.6, 37.4, STONEP, 2, COLS))]
for i, (x, y) in enumerate(corners(HB)): flagpole(m, x * .93, y * .93, 26, 38, 3.2)
# ---- Westminster Cathedral: striped brick and stone, the campanile, the great west doorway
k = 'cath'; m = M[k]; CPL, CWN, CLU = pk(2, 6, 250, 506), pk(258, 6, 510, 506), pk(258, 6, 510, 262)
dress(k, [dict(z=(0, None), m=CTH, uv=CWN, bay=11, narrow=.5, only=lambda q, d: q[0][2] < 1 and q[2][2] > 20 and q[2][2] < 40)], {'*': (LEAD, None)}, (CTH, CPL, 9.), [(-1.0, 1.0, .5, CORN), (12.0, .6, .3, CORN)])
CW = [q for mt, q, u_, y0 in G[k]['f'] if q[2][2] > 80 and is_wall([tuple(v) for v in q])]; cx, cy = sum(q[0][0] for q in CW) / len(CW), sum(q[0][1] for q in CW) / len(CW); ca = math.degrees(math.atan2(CW[0][1][1] - CW[0][0][1], CW[0][1][0] - CW[0][0][0])); m.at(cx, cy, 0, ca); hw = math.dist(CW[0][0][:2], CW[0][1][:2]) / 2
for t in range(4):
    for u in (-.5, 0, .5): P = lambda a_, z: side4(t, u * hw + a_, hw + .05, z); [m.quad(COLS, P(-.55, z0), P(.55, z0), P(.55, z1), P(-.55, z1), SHADE) for z0, z1 in ((30, 40), (44, 54), (60, 71))]
    a_ = side4(t, hw - .9, hw - .9, 0); prism(m, CTH, *a_[:2], 1.1, 1.1, 78, 85.5, 8, CPL, per=8); prism(m, COLS, *a_[:2], 1.3, .1, 85.5, 87.6, 8, SCALES)
[ring4(m, hw * 2, hw * 2, z, h, o) for z, h, o in ((26, 1, .4), (57, 1, .5), (74, 1.4, .9), (81, 1.2, .7))]; prism(m, CTH, 0, 0, hw * .72, hw * .72, 82, 87, 12, CPL, per=12); prism(m, COLS, 0, 0, hw * .8, hw * .2, 87, 91, 12, SCALES); rodg(m, 0, 0, 90.6, 95, .14); m.at(0, 0)
gx, gy = -20.5, 47.5; gateway(m, -28.5 + .5 * -.6, 45.0 + .6, 121, 9, 13, iron=False) if 0 else None

# ---- Westminster Bridge: seven shallow green iron arches, granite piers, pierced parapet, triple lamps. Only looks: the walls to bump into are the map's
k = 'wbridge'; m = M[k] = land(k, flood((1, .86, .62), .75, .5, 12)); WBR = T('sight_wbr'); WPA, WSP, WIR, WGR = pq(0, 0, 256, 96, 256, 256), pq(0, 96, 256, 192, 256, 256), pq(4, 196, 124, 252, 256, 256), pq(132, 196, 252, 252, 256, 256); WGL = T('glow_globe'); WC = (-3000, 597)
WBC = lambda x: float(np.interp(x, [-3123.3, -3086.2, -3019.2, -2875.3], [589.9, 592.5, 596.3, 602.6])); WBH = lambda x: float(np.interp(x, [-3091, -3084], [8.6, 9.65])); WN, WS = lambda x: WBC(x) - WBH(x), lambda x: WBC(x) + WBH(x)          # along the edges of the city's own deck
PX_ = [-3123, -3090, -3054, -3018, -2979, -2940, -2904, -2873]
for f, o in ((WN, 1), (WS, -1)):                           # o = +1: this side looks north (local +y)
    L = lambda x, z, e=0.: (x - WC[0], -(f(x) - WC[1]) + o * e, z)
    face = lambda a, b, z0a, z0b, z1, e, u, mt=WBR: m.poly(mt, *(lambda V, U: (V, U) if o < 0 else (V[::-1], U[::-1]))([L(a, z0a, e), L(b, z0b, e), L(b, z1, e), L(a, z1, e)], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])]))
    for a, b in zip(PX_, PX_[1:]):
        n = 6
        for i in range(n):                                 # parapet, outside, inside and top rail
            x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; face(x0, x1, -1.25, -1.25, 1.28, .40, WPA); V = [L(x1, -.05, -.32), L(x0, -.05, -.32), L(x0, 1.28, -.32), L(x1, 1.28, -.32)]; U = [(0, WPA[1]), (1, WPA[1]), (1, WPA[3]), (0, WPA[3])]; m.poly(WBR, V if o < 0 else V[::-1], U if o < 0 else U[::-1]); V = [L(x0, 1.28, .5), L(x1, 1.28, .5), L(x1, 1.40, 0), L(x0, 1.40, 0)]; m.poly(WBR, V if o < 0 else V[::-1], [(.02, .02), (.4, .02), (.4, .2), (.02, .2)]); V = [L(x1, 1.28, -.42), L(x0, 1.28, -.42), L(x0, 1.40, 0), L(x1, 1.40, 0)]; m.poly(WBR, V if o < 0 else V[::-1], [(.02, .02), (.4, .02), (.4, .2), (.02, .2)])
        c, r = (a + b) / 2, (b - a) / 2 - 2.0; N = 12; ar = lambda x: -3.95 + 2.35 * math.sqrt(max(0, 1 - ((x - c) / r) ** 2))
        for i in range(N):
            x0, x1 = c - r + 2 * r * i / N, c - r + 2 * r * (i + 1) / N; z0, z1 = ar(x0), ar(x1); uz = lambda z: WSP[1] + (WSP[3] - WSP[1]) * (z + 4) / 2.8; q = [L(x0, z0, .1), L(x1, z1, .1), L(x1, -1.2, .1), L(x0, -1.2, .1)]; U = [(i / 6, uz(z0)), ((i + 1) / 6, uz(z1)), ((i + 1) / 6, uz(-1.2)), (i / 6, uz(-1.2))]; m.poly(WBR, q if o < 0 else q[::-1], U if o < 0 else U[::-1])
            q = [L(x0, z0 - .28, .3), L(x1, z1 - .28, .3), L(x1, z1 + .06, .3), L(x0, z0 + .06, .3)]; m.quad(WBR, *(q if o < 0 else q[::-1]), WIR); q = [L(x0, z0 - .28, -1.1), L(x1, z1 - .28, -1.1), L(x1, z1 - .28, .3), L(x0, z0 - .28, .3)]; m.quad(WBR, *(q if o < 0 else q[::-1]), WIR)
    for j, x in enumerate(PX_):                            # piers: a pointed granite cutwater, an eight-sided pedestal up to the parapet, the lamp on top
        X_, Y_, _ = L(x, 0, .5); prism(m, WBR, X_, Y_ + o * .6, 2.5, 2.5, -6, -2.2, 8, WGR); prism(m, WBR, X_, Y_ + o * .6, 2.5, 1.35, -2.2, -1.2, 8, WGR); prism(m, WBR, X_, Y_, 1.25, 1.25, -1.2, 1.5, 8, WGR); prism(m, WBR, X_, Y_, 1.45, 1.35, 1.5, 1.75, 8, WGR); m.poly(WBR, [(X_ + 1.35 * math.cos(2 * PI * i / 8), Y_ + 1.35 * math.sin(2 * PI * i / 8), 1.75) for i in range(8)], [(.6, .1)] * 8)
        if 0 < j < len(PX_) - 1:
            prism(m, WBR, X_, Y_, .34, .16, 1.75, 2.6, 8, WIR); prism(m, WBR, X_, Y_, .11, .09, 2.6, 5.1, 6, WIR); t_ = math.atan(-.05)
            for u, zz in ((-.85, 4.7), (.85, 4.7), (0, 5.4)):
                gx, gy = X_ + u * math.cos(t_), Y_ + u * math.sin(t_); u and rod(m, (X_, Y_, 4.1), (gx, gy, zz - .25), .08, WIR, WBR); [prism(m, WGL, gx, gy, r0, r1, zz + z0, zz + z1, 6, (.2, .2, .8, .8)) for r0, r1, z0, z1 in ((.14, .30, -.22, .12), (.30, .20, .12, .46))]; prism(m, WBR, gx, gy, .26, .03, zz + .46, zz + .8, 6, WIR)
