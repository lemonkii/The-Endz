"""Second group: Buckingham Palace, the National Gallery, the British Museum, the Albert Hall, Battersea, King's Cross, St Pancras, the Natural History Museum, the two arches, and the monuments with figures. Run from inside shot_x.py after sights_a.py."""
NHM, KNG, PNC = T('lit_nhm'), T('lit_kings'), T('lit_panc'); LEAD = T('dome_lead'); FELT = T('felt')
pk = lambda *a: pq(*a, 512, 512); pp = lambda *a: pq(*a, 768, 1024); pn = lambda *a: pq(*a, 1024, 768)
KBR, KDL, KEV, KRF = pk(4, 262, 250, 508), pk(1, 1, 255, 255), pk(257, 258, 510, 350), pk(262, 356, 506, 508)
PBR, PCK, PSH, PBAY, PBAL, PRF, PSP = pp(196, 850, 380, 1020), pp(1, 1, 383, 261), pp(1, 263, 383, 821), pp(385, 1, 767, 699), pp(386, 701, 766, 827), pp(4, 824, 188, 980), pp(580, 832, 764, 1020)
def box_columns(k, dmax=1.5, hmin=6):                      # the map draws columns as thin eight-sided boxes: find them, so that real ones can stand there
    S = []
    for mt, p, uv_, y0 in G[k]['f']:
        if is_wall(p) and math.dist(p[0][:2], p[1][:2]) < dmax and p[2][2] - p[0][2] > hmin:
            x, y = (p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2
            for s in S:
                if math.hypot(s[0] / s[2] - x, s[1] / s[2] - y) < 1.6 and s[3] == p[0][2]: s[0] += x; s[1] += y; s[2] += 1; break
            else: S.append([x, y, 1, p[0][2], p[2][2]])
    return [(a / n, b / n, z0, z1) for a, b, n, z0, z1 in S if n >= 5]
def no_boxes(C, r=1.3): return lambda mt, q: (is_wall(q) and math.dist(q[0][:2], q[1][:2]) < 1.5 and any(math.hypot(q[0][0] - c[0], q[0][1] - c[1]) < r for c in C))
# ---- Buckingham Palace: the photographed front all round, the three pavilions stepping forward, balcony, flag
k = 'palace'; m = M[k]
dress(k, [dict(z=(0, None), m=PORT, uv=(0, .004, 1, 1), bay=4.6, per=4, only=lambda q, d: q[2][2] > 16), dict(z=(0, None), m=PORT, uv=(0, .02, 1, .52), bay=4.6, per=4, only=lambda q, d: 9 < q[2][2] <= 16)], {'*': (FELT, None)}, (COLS, STONEP, 5.), [(-1.7, 1.0, .55, CORN), (6.0, .5, .3, CORN)])
m.at(52.9, 63.9, 0, 123.1); PF = lambda x, y, z=0: (x, y, z)
for x0, x1, big in ((-9.4, 9.4, 1), (-53.5, -40.1, 0), (40.4, 53.6, 0)):
    n = 4 if big else 3; h = 24.4 if big else 23.4; yf = -1.5
    for (a, b, nn) in (((x0, yf), (x1, yf), n), ((x1, yf), (x1, .3), 0), ((x0, .3), (x0, yf), 0)):
        if nn: m.quad(PORT, (*a, 0), (*b, 0), (*b, h - 1), (*a, h - 1), (0, .004, nn / 4, .925))
        else: m.quad(COLS, (*a, 0), (*b, 0), (*b, h - 1), (*a, h - 1), STONEP)
        strip(m, COLS, (*a, 0), (*b, 0), h - 3.6, 1.3, .7, CORN); strip(m, COLS, (*a, 0), (*b, 0), 5.8, .7, .5, CORN); strip(m, COLS, (*a, 0), (*b, 0), h - 1.2, .5, .3, CORN, 6)
    m.quad(FELT, (x0, yf, h - 1), (x1, yf, h - 1), (x1, 3, h - 1), (x0, 3, h - 1), (0, 0, 3, 1)); w = (x1 - x0) / n
    for i in range(n + 1): x = min(max(x0 + i * w, x0 + .8), x1 - .8); column(m, x, yf - .5, 6.5, h - 3.6, .55, n=8)
    strip(m, COLS, (x0, yf - .4, 0), (x1, yf - .4, 0), h - 3.6, 1.2, .9, CORN); pediment(m, (x0 + .3, yf - .5), (x1 - .3, yf - .5), h - 2.4, 3.0 if big else 2.3, .5, None, PEDI, 5)
    [statue(m, X, yf - .5, h + (.9 if u == .5 else -2.2), 2.4, -PI / 2) for u in ((.02, .5, .98) if big else (.5,)) for X in (x0 + (x1 - x0) * u,)]
m.box(COLS, -9.0, -4.0, 6.3, 9.0, -1.4, 6.75, CORN, CORN, STONEP, skip='')          # the balcony
for i in range(37): x = -8.8 + i * 17.6 / 36; m.box(COLS, x - .09, -3.95, 6.75, x + .09, -3.75, 7.75, STONEP, STONEP, STONEP, skip='db')
m.box(COLS, -9.0, -4.05, 7.7, 9.0, -3.65, 7.95, STONEP, STONEP, STONEP, skip='')
m.quad(COLS, (-.9, -1.56, 6.7), (.9, -1.56, 6.7), (.9, -1.56, 10.4), (-.9, -1.56, 10.4), SHADE); m.at(0, 0)
ca_, sa_ = math.cos(math.radians(123.1)), math.sin(math.radians(123.1)); wp = lambda x, y: (52.9 + x * ca_ - y * sa_, 63.9 + x * sa_ + y * ca_)
for x, w, h in ((-2.9 * 0, 3.6, 5.0), (-5.6, 2.6, 4.2), (5.6, 2.6, 4.2), (-24.8, 3.0, 4.6), (24.8, 3.0, 4.6)): gateway(m, *wp(x, -1.6 if abs(x) < 9 else -.1), 123.1 - 90, w, h, iron=True)
flagpole(m, *wp(0, 4), 23, 40, 6)
# ---- the National Gallery
k = 'gallery'; m = M[k]; C_ = box_columns(k); nb = no_boxes(C_)
dress(k, [dict(z=(0, None), m=GAL, uv=(0, .02, 1, .99), bay=14.5, narrow=.24, only=lambda q, d: q[2][2] > 15 and q[0][2] < 7)], {'dome_lead': (LEAD, None), '*': (FELT, None)}, (COLS, STONEP, 5.), [(12.9, 1.1, .5, CORN), (-1.0, .7, .3, CORN)], lambda mt, q: nb(mt, q) or (15 <= min(p[2] for p in q) and max(p[2] for p in q) <= 17.3 and all(25 < p[0] < 50 and p[1] < -28 for p in q)))
for x, y, z0, z1 in C_: column(m, x, y, z0, z1, .62)
pediment(m, (29.0, -41.3), (48.0, -36.2), 15.0, 3.0, .5, None, pq(0, 0, 40, 20), 10); strip(m, COLS, (28.5, -41.8, 0), (48.6, -36.6, 0), 13, 2, .5, CORN)
dx, dy = 35.8, -29.0; [prism(m, COLS, dx, dy, r0, r1, z0, z1, 16, u, per=p) for r0, r1, z0, z1, u, p in ((5.4, 5.4, 17.5, 22.6, STONEP, 4), (5.4, 5.8, 22.6, 23.1, STONEP, 4), (5.8, 5.2, 23.1, 23.5, STONEP, 4), (5.2, 4.8, 23.5, 25.6, SCALES, 2), (4.8, 3.6, 25.6, 27.6, SCALES, 2), (3.6, 1.2, 27.6, 29.0, SCALES, 2), (.95, .95, 28.8, 31.0, STONEP, 4), (1.15, .1, 31.0, 32.6, SCALES, 2))]
for i in range(8): t = 2 * PI * (i + .5) / 8; p_ = lambda u, z: (dx + math.cos(t) * 5.42 - math.sin(t) * u, dy + math.sin(t) * 5.42 + math.cos(t) * u, z); m.quad(COLS, p_(-.45, 18.6), p_(.45, 18.6), p_(.45, 21.6), p_(-.45, 21.6), SHADE)
# ---- the British Museum: 44 Ionic columns, the carved pediment, the glass roof stays
k = 'bm'; m = M[k]; C_ = box_columns(k); nb = no_boxes(C_); PA, PB = (43.0, -68.3), (74.1, -46.8)
dress(k, [dict(z=(0, None), m=GAL, uv=(0, .02, 1, .72), bay=14.5, narrow=.24, only=lambda q, d: q[2][2] > 9 and q[0][2] < 3)], {'dome_lead': (LEAD, None), 'lit_opale': (T('lit_opale'), None)}, (COLS, STONEP, 5.), [(-1.2, 1.0, .5, CORN), (17.0, .8, .45, CORN)], lambda mt, q: nb(mt, q) or (mt == 'dome_lead' and max(p[2] for p in q) < 2.05 and min(p[2] for p in q) < 1.5) or (min(p[2] for p in q) >= 16.9 and max(p[2] for p in q) > 20.5 and all(38 < p[0] < 78 and -70 < p[1] < -42 for p in q)))
for x, y, z0, z1 in C_: column(m, x, y, z0, z1, .78, IONIC, 12)
pediment(m, PA, PB, 20.0, 6.0, .7, None, PEDI, 26); strip(m, COLS, (*PA, 0), (*PB, 0), 17.0, 3.0, .5, CORN)
tb = math.atan2(PB[1] - PA[1], PB[0] - PA[0]); lb = math.dist(PA, PB); m.at(*PA, 0, math.degrees(tb))
for i in range(10): m.box(COLS, 3.3, -3.25 + i * .4, .2 * i, 34.9, .9, .2 * (i + 1), STONEP, STONEP, STONEP, skip='db')
m.at(0, 0); flagpole(m, (PA[0] + PB[0]) / 2 - 1.2, (PA[1] + PB[1]) / 2 + 1.7, 25, 38, 5)
# ---- the Royal Albert Hall
k = 'albert'; m = M[k]; AC = (-1.5, .8)
dress(k, [dict(z=(4, 24.6), m=ALB, uv=pk(1, 1, 255, 430), bay=9.4, narrow=.2, only=lambda q, d: q[0][2] < 1 and q[2][2] > 23), dict(z=(0, None), m=ALB, uv=pk(1, 1, 255, 505), bay=9.4, narrow=.12, only=lambda q, d: 9 < q[2][2] < 23), dict(z=(24.9, None), m=ALB, uv=pk(257, 6, 511, 116), bay=8., narrow=.1, only=lambda q, d: q[0][2] > 24 and q[2][2] < 32)], {'*': (LEAD, None)}, (ALB, pk(260, 304, 380, 402), 6.), [(24.2, 1.0, .7, pk(257, 242, 511, 298), ALB), (30.0, .8, .6, pk(257, 242, 511, 298), ALB), (-.5, .6, .4, pk(257, 242, 511, 298), ALB)], None, 1.0, 1.2, None, (AC[0], AC[1], 26))
for i in range(20):                                        # ribs of the glazed dome
    t = 2 * PI * i / 20; R_ = [(35.5, 31.2), (33, 34), (28.5, 37.5), (21, 40.4), (11, 42.6), (3.6, 43.4)]; [rod(m, (AC[0] + math.cos(t) * a * .92, AC[1] + math.sin(t) * a, za + .15), (AC[0] + math.cos(t) * b * .92, AC[1] + math.sin(t) * b, zb + .15), .22, STONEP, COLS) for (a, za), (b, zb) in zip(R_, R_[1:])]
# ---- Battersea Power Station
k = 'batt'; m = M[k]; BTW, BWN, BBR, BFL = pk(1, 1, 255, 511), pk(257, 1, 511, 511), pk(60, 300, 200, 480), pk(262, 26, 510, 120); CH = [(-43, -70.8), (4.2, -81.7), (-9.8, 80.8), (39.2, 70.8)]
chim = lambda mt, q: any(all(math.hypot(p[0] - x, p[1] - y) < 5.8 for p in q) for x, y in CH) and max(p[2] for p in q) > 60
dress(k, [dict(z=(0, None), m=BAT, uv=BTW, bay=21, narrow=.25, only=lambda q, d: q[2][2] > 49 and q[0][2] < 1), dict(z=(0, None), m=BAT, uv=BWN, bay=17, narrow=.4, only=lambda q, d: 28 < q[2][2] < 49)], {'*': (FELT, None)}, (BAT, BBR, 9.), [(-1.0, 1.0, .5, CORN)], chim)
for x, y in CH:
    turret(m, x, y, math.radians(-13), [(4, 7.2, 7.2, 54.6, 57.6, BFL, BAT), (4, 6.2, 6.2, 57.6, 60.2, BFL, BAT)]); prism(m, COLS, x, y, 5.5, 5.5, 60.2, 61.4, 20, CORN, per=4); prism(m, COLS, x, y, 4.75, 4.05, 61.4, 101.5, 20, (FLUTE[0] + .05, FLUTE[1] + .1, FLUTE[2] - .05, FLUTE[3] - .1), per=2); prism(m, COLS, x, y, 4.05, 4.5, 101.5, 102.2, 20, STONEP, per=4); prism(m, COLS, x, y, 4.5, 4.5, 102.2, 103.2, 20, STONEP, per=4); prism(m, COLS, x, y, 3.8, 3.7, 103.2, 102.0, 12, SHADE)
    m.quad(COLS, (x - 7.2, y - 7.2, 57.65), (x + 7.2, y - 7.2, 57.65), (x + 7.2, y + 7.2, 57.65), (x - 7.2, y + 7.2, 57.65), STONEP) if 0 else None
# ---- King's Cross: the two great arches, the clock turret between
k = 'kings'; m = M[k]
dress(k, (), {'*': (SL, None)}, (KNG, KBR, 7.), [(-.9, .8, .35, KEV, KNG)], lambda mt, q: 0); A, B_ = loc(k, -3139, -2728), loc(k, -3076, -2725); tr = math.atan2(B_[1] - A[1], B_[0] - A[0]); Lw = math.dist(A, B_); m.at((A[0] + B_[0]) / 2 + math.sin(tr) * .8, (A[1] + B_[1]) / 2 - math.cos(tr) * .8, 0, math.degrees(tr))
def big_arch(xc, r, sp, y):                                # rings of brick round the arch, stepping back, with the glazed screen behind
    N = 16
    for j, (r0, r1, yy) in enumerate(((r + 1.7, r + .9, y), (r + .9, r, y + .45))):
        for i in range(N):
            a, b = PI * i / N, PI * (i + 1) / N; p = lambda t, R, yv: (xc - math.cos(t) * R, yv, sp + math.sin(t) * R); m.quad(KNG, p(a, r1, yy), p(b, r1, yy), p(b, r0, yy), p(a, r0, yy), (KBR[0], KBR[1], KBR[0] + .2, KBR[1] + .1)); m.quad(KNG, p(a, r1, yy), p(a, r1, yy + 1.4), p(b, r1, yy + 1.4), p(b, r1, yy), KBR)
        for s_ in (-1, 1): x0, x1 = sorted((xc + s_ * r0, xc + s_ * r1)); m.quad(KNG, (x0, yy, 0), (x1, yy, 0), (x1, yy, sp), (x0, yy, sp), KBR); x = xc + s_ * r1; m.quad(KNG, *(((x, yy, 0), (x, yy + 1.4, 0), (x, yy + 1.4, sp), (x, yy, sp))[::1 if s_ < 0 else -1]), KBR)
    pts = [(xc - math.cos(PI * i / N) * r, sp + math.sin(PI * i / N) * r) for i in range(N + 1)]; GX = [-r + 2 * r * i / 18 for i in range(19)]; [m.poly(T('lit_tate'), [(xc + u0, y + .75, 0), (xc + u1, y + .75, 0), (xc + u1, y + .75, sp + math.sqrt(max(0, r * r - u1 * u1))), (xc + u0, y + .75, sp + math.sqrt(max(0, r * r - u0 * u0)))], [(w0, 1 - 490 / 512), (w0 + 26 / 512, 1 - 490 / 512), (w0 + 26 / 512, 1 - 490 / 512 + (sp + math.sqrt(max(0, r * r - u1 * u1))) / 22), (w0, 1 - 490 / 512 + (sp + math.sqrt(max(0, r * r - u0 * u0))) / 22)]) for i, (u0, u1) in enumerate(zip(GX, GX[1:])) for w0 in [(24 + 76 * (i // 2 % 3) + 28 * (i % 2)) / 512]]
    for i in range(9): u = -r + 2 * r * (i + .5) / 9; z = sp + math.sqrt(r * r - u * u); m.box(RB, xc + u - .16, y + .4, 0, xc + u + .16, y + .7, z, CHAR, CHAR, CHAR, skip='bdt')
    for z in (4.6, 9.2, sp): m.box(RB, xc - r, y + .42, z, xc + r, y + .68, z + .3, CHAR, CHAR, CHAR, skip='')
    for t in (.25, .5, .75): a = PI * t; rod(m, (xc, y + .55, sp), (xc - math.cos(a) * r, y + .55, sp + math.sin(a) * r), .16, CHAR, RB)
def wall_with(xs, h, y, step=1.1):                         # a flat front with round-headed holes: xs = (middle, radius, springing)
    n = round(Lw / step)
    for i in range(n):
        a, b = -Lw / 2 + Lw * i / n, -Lw / 2 + Lw * (i + 1) / n; lo = lambda x: max([s + math.sqrt(max(0, r * r - (x - c) ** 2)) if abs(x - c) < r - .01 else 0 for c, r, s in xs]); za, zb = lo(a), lo(b)
        if any(abs((a + b) / 2 - c) < r for c, r, s in xs): za, zb = za or 9.0, zb or 9.0
        m.poly(KNG, [(a, y, za), (b, y, zb), (b, y, h), (a, y, h)], [(KBR[0] + (KBR[2] - KBR[0]) * ((v[0] / 7) % 1 if j in (0, 3) else min(1, ((a / 7) % 1) + (b - a) / 7)), KBR[1] + (KBR[3] - KBR[1]) * v[1] / 22) for j, v in enumerate(((a, za), (b, zb), (b, h), (a, h)))])
wall_with([(-15.9, 11.7, 9.0), (15.9, 11.7, 9.0)], 22.5, 0); [big_arch(x, 10.6, 9.0, -.12) for x in (-15.9, 15.9)]; e_ = Lw / 2
strip(m, KNG, (-e_, 0, 0), (e_, 0, 0), 21.7, 1.4, .7, KEV, 5); m.quad(SL, (-e_, 0, 23), (e_, 0, 23), (e_, 6, 23.4), (-e_, 6, 23.4), (0, 0, 9, 1))
for x in (-e_ + 1.6, e_ - 1.6): m.box(KNG, x - 1.6, -.9, 0, x + 1.6, 2, 24.0, KBR, KBR, KRF, skip='d'); strip(m, KNG, (x - 1.6, -.9, 0), (x + 1.6, -.9, 0), 23, 1.2, .4, KEV, 5)
m.box(KNG, -3.4, -1.5, 0, 3.4, 5, 26, (KBR[0], KBR[1], KBR[2], KBR[3]), KBR, KRF, skip='d'); m.at(0, 0); kx, ky = (A[0] + B_[0]) / 2 + math.sin(tr) * .8 - math.sin(tr) * 1.75, (A[1] + B_[1]) / 2 - math.cos(tr) * .8 + math.cos(tr) * 1.75; m.at(kx, ky, 0, math.degrees(tr))
for t in range(4):
    fq(m, KNG, t, -3.1, 3.1, 3.1, 3.1, 25.5, 31.7, KDL); a, b = side4(t, -3.1, 3.1, 0), side4(t, 3.1, 3.1, 0); strip(m, KNG, a, b, 31.3, 1.5, 1.0, KEV, 2); strip(m, COLS, side4(t, -3.4, 3.4, 0), side4(t, 3.4, 3.4, 0), 25.2, .7, .4, CORN); fq(m, KNG, t, -4.1, 4.1, 4.1, .4, 32.8, 34.9, KRF, (-.4, .4))
rodg(m, 0, 0, 34.7, 39.6, .10, True); m.at(0, 0)
# ---- St Pancras: the hotel, its clock tower and west tower
k = 'panc'; m = M[k]; PT = []
dress(k, [dict(z=(0, None), m=PNC, uv=PBAY, bay=7.4, narrow=.35, only=lambda q, d: q[2][2] > 14)], {'*': (SL, None)}, (PNC, PBR, 6.), [(-1.6, 1.8, .6, PBAL, PNC)])
W0 = [w for w in G[k]['mk']['walls'] if w[0] > 80][0]; A, B_ = loc(k, *W0[1]), loc(k, *W0[2]); A, B_ = (A, B_) if A[0] < B_[0] else (B_, A); ang = math.atan2(B_[1] - A[1], B_[0] - A[0]); Lw = math.dist(A, B_); PW = lambda x, y: (A[0] + math.cos(ang) * x - math.sin(ang) * y, A[1] + math.sin(ang) * x + math.cos(ang) * y)
def panctower(x, y, o, zc, clock):                         # o = half width; zc = height of the clock stage's foot
    X, Y = PW(x, y); m.at(X, Y, 0, math.degrees(ang)); hs = o * 2 * 560 / 384; z = zc
    while z > .2: z0 = max(0, z - hs); [fq(m, PNC, t, -o, o, o, o, z0, z, (PSH[0], PSH[3] - (PSH[3] - PSH[1]) * (z - z0) / hs, PSH[2], PSH[3])) for t in range(4)]; z = z0
    hc = o * 2 * 262 / 384 * 1.12; o2 = o * 1.05; [strip(m, PNC, side4(t, -o, o, 0), side4(t, o, o, 0), zc - .8, 1.4, .8, PBAL, 5) for t in range(4)]
    for t in range(4):
        fq(m, PNC, t, -o2, o2, o2, o2, zc, zc + hc, PCK if clock else pp(1, 700, 383, 821)); g_ = o2 * .60; zt_ = zc + hc; m.poly(PNC, [side4(t, -g_, o2 + .15, zt_ - .4), side4(t, g_, o2 + .15, zt_ - .4), side4(t, 0, o2 + .15, zt_ + o2 * 1.25)], [(PBR[0], PBR[1]), (PBR[2], PBR[1]), ((PBR[0] + PBR[2]) / 2, PBR[3])])
        for s_ in (-1, 1): p, q = side4(t, s_ * g_, o2 + .15, zt_ - .4), side4(t, 0, o2 + .15, zt_ + o2 * 1.25); r0, r1 = side4(t, s_ * g_, o2 * .3, zt_ - .4), side4(t, 0, o2 * .3, zt_ + o2 * 1.25); m.quad(PNC, *((p, r0, r1, q) if s_ > 0 else (r0, p, q, r1)), PRF); m.quad(PNC, *((p, q, (*q[:2], q[2] + .5), (*p[:2], p[2] + .5)) if s_ < 0 else (q, p, (*p[:2], p[2] + .5), (*q[:2], q[2] + .5))), PBAL)
        a, b, _ = side4(t, o2 - .2, o2 - .2, 0); prism(m, PNC, a, b, 1.35, 1.35, zc - 2, zt_ + 3.2, 8, PBR, per=4); prism(m, PNC, a, b, 1.35, 1.65, zt_ + 3.2, zt_ + 3.7, 8, PBAL, per=4); prism(m, PNC, a, b, 1.45, .08, zt_ + 3.7, zt_ + 9.6, 8, PSP, per=2); rodg(m, a, b, zt_ + 9.4, zt_ + 10.8, .05, False)
        z1 = zt_ + o * 2.1; fq(m, PNC, t, -o2 + .8, o2 - .8, o2 - .8, o * .42, zt_, z1, PRF, (-o * .42, o * .42)); fq(m, PNC, t, -o * .42, o * .42, o * .42, o * .42, z1, z1 + 3.4, SHADE and pp(110, 270 + 230, 280, 263 + 520)); fq(m, PNC, t, -o * .48, o * .48, o * .48, o * .02, z1 + 3.4, z1 + 3.4 + o * 1.9, PRF, (-o * .02, o * .02))
    rodg(m, 0, 0, z1 + 3 + o * 1.9, z1 + 8.5 + o * 1.9, .1); m.at(0, 0)
panctower(Lw - 6.4, 7.0, 5.6, 46, True); panctower(6, 7.5, 6.2, 36, False)
m.at(*A, 0, math.degrees(ang)); zr = 26; m.quad(PNC, (13, -.2, zr), (Lw - 13, -.2, zr), (Lw - 13, 7.5, zr + 9.5), (13, 7.5, zr + 9.5), PRF); m.quad(PNC, (Lw - 13, 15, zr), (13, 15, zr), (13, 7.5, zr + 9.5), (Lw - 13, 7.5, zr + 9.5), PRF)
nd = 11
for i in range(nd):                                        # stepped rows of dormers, chimney stacks between
    x = 16 + i * (Lw - 32) / (nd - 1)
    if i % 4 == 2: w = 2.6; m.quad(PNC, (x - w, -.45, zr - 1), (x + w, -.45, zr - 1), (x + w, -.45, zr + 5.6), (x - w, -.45, zr + 5.6), (PBAY[0], .55, PBAY[2] - .25, .80)); m.poly(PNC, [(x - w, -.45, zr + 5.6), (x + w, -.45, zr + 5.6), (x, -.45, zr + 10.4)], [(PBR[0], PBR[1]), (PBR[2], PBR[1]), ((PBR[0] + PBR[2]) / 2, PBR[3])]); [m.quad(PNC, *q, PRF) for q in (((x + w, -.6, zr + 5.5), (x + w, 7, zr + 5.5), (x, 7, zr + 10.5), (x, -.6, zr + 10.5)), ((x - w, 7, zr + 5.5), (x - w, -.6, zr + 5.5), (x, -.6, zr + 10.5), (x, 7, zr + 10.5)))]; [m.quad(PNC, *q, PBR) for q in (((x + w, -.45, zr - 1), (x + w, 6, zr - 1), (x + w, 6, zr + 5.6), (x + w, -.45, zr + 5.6)), ((x - w, 6, zr - 1), (x - w, -.45, zr - 1), (x - w, -.45, zr + 5.6), (x - w, 6, zr + 5.6)))]
    else:
        for zz, yy in ((zr + .4, .3), (zr + 4.0, 3.2)):
            w = .95; m.quad(COLS, (x - w, yy, zz), (x + w, yy, zz), (x + w, yy, zz + 1.9), (x - w, yy, zz + 1.9), SHADE); m.poly(PNC, [(x - w - .2, yy - .02, zz + 1.8), (x + w + .2, yy - .02, zz + 1.8), (x, yy - .02, zz + 4.0)], [(PRF[0], PRF[1]), (PRF[2], PRF[1]), ((PRF[0] + PRF[2]) / 2, PRF[3])]); [m.quad(PNC, *q, PRF) for q in (((x + w + .2, yy, zz + 1.8), (x + w + .2, yy + 3, zz + 1.8), (x, yy + 3, zz + 4), (x, yy, zz + 4)), ((x - w - .2, yy + 3, zz + 1.8), (x - w - .2, yy, zz + 1.8), (x, yy, zz + 4), (x, yy + 3, zz + 4)), ((x + w, yy, zz), (x + w, yy + 2, zz), (x + w, yy + 2, zz + 1.8), (x + w, yy, zz + 1.8)), ((x - w, yy + 2, zz), (x - w, yy, zz), (x - w, yy, zz + 1.8), (x - w, yy + 2, zz + 1.8)))]
    if i % 3 == 1: m.box(PNC, x + 2.2, 6.2, zr + 6, x + 4.6, 8.4, zr + 14, PBR, PBR, PBR, skip='d'); m.box(PNC, x + 2.0, 6.0, zr + 13, x + 4.8, 8.6, zr + 13.8, PBAL, PBAL, PBR, skip=''); [prism(m, PNC, x + 2.8 + j * .6, 7.3, .25, .2, zr + 14, zr + 15.4, 6, PBR) for j in range(3)]
m.at(0, 0)
# ---- the Natural History Museum
k = 'nhm'; m = M[k]; NBAY, NDOR, NCOR, NSTN, NSLT = pn(641, 1, 895, 383), pn(646, 390, 800, 575), pn(641, 577, 1023, 639), pn(900, 200, 1020, 380), pn(836, 388, 1020, 572)
dress(k, [dict(z=(0, None), m=NHM, uv=NBAY, bay=6.6, narrow=.45, only=lambda q, d: q[2][2] > 12)], {'*': (NHM, NSLT)}, (NHM, NSTN, 5.), [(-1.4, 1.3, .5, NCOR, NHM)])
NA, NB = (-28.1, -64.5), (3.2, -60.3); ang = math.atan2(NB[1] - NA[1], NB[0] - NA[0]); X, Y = (NA[0] + NB[0]) / 2, (NA[1] + NB[1]) / 2; m.at(X, Y, 0, math.degrees(ang)); W_ = 40.; H_f = 48.; xf = lambda u: (u / 640 - .5) * W_; zf = lambda v: H_f * (1 - v / 768)
TWR_ = [(0, 182), (446, 640)]
def nq(u0, u1, v0, v1, y): m.quad(NHM, (xf(u0), y, zf(v1)), (xf(u1), y, zf(v1)), (xf(u1), y, zf(v0)), (xf(u0), y, zf(v0)), pn(u0, v0, u1, v1))
nq(182, 446, 330, 768, -4.6); nq(182, 446, 180, 330, -4.4) if 0 else m.poly(NHM, [(xf(182), -4.6, zf(330)), (xf(446), -4.6, zf(330)), (xf(446), -4.6, zf(200)), (xf(312), -4.6, zf(100)), (xf(182), -4.6, zf(200))], [(u / 1024, 1 - v / 768) for u, v in ((182, 330), (446, 330), (446, 200), (312, 100), (182, 200))])
gx0, gx1, gz, gt = xf(182), xf(446), zf(200), zf(98); gm = xf(312)
for a, b in (((gx0 - .3, gz - .3), (gm, gt + .2)), ((gm, gt + .2), (gx1 + .3, gz - .3))): m.quad(NHM, (a[0], -5.1, a[1]), (b[0], -5.1, b[1]), (b[0], 22, b[1]), (a[0], 22, a[1]), NSLT); m.quad(NHM, (a[0], -5.1, a[1] - .5), (b[0], -5.1, b[1] - .5), (b[0], -5.1, b[1] + .2), (a[0], -5.1, a[1] + .2), NCOR)
for i, (u0, u1) in enumerate(TWR_):
    x0, x1 = xf(u0), xf(u1); w = x1 - x0; xm = (x0 + x1) / 2; m.quad(NHM, (x0, -6.6, 0), (x1, -6.6, 0), (x1, -6.6, H_f), (x0, -6.6, H_f), pn(u0, 0, u1, 768)); [m.quad(NHM, *q, pn(8, 0, 178, 768)) for q in (((x1, -6.6, 0), (x1, -6.6 + w, 0), (x1, -6.6 + w, H_f), (x1, -6.6, H_f)), ((x0, -6.6 + w, 0), (x0, -6.6, 0), (x0, -6.6, H_f), (x0, -6.6 + w, H_f)), ((x1, -6.6 + w, 0), (x0, -6.6 + w, 0), (x0, -6.6 + w, H_f), (x1, -6.6 + w, H_f)))]
    ym = -6.6 + w / 2; h2 = w / 2
    for z in (12.6, 24.0, 33.0, H_f - 1.2): [strip(m, NHM, (xm + a[0] * h2, ym + a[1] * h2, 0), (xm + b[0] * h2, ym + b[1] * h2, 0), z, 1.0, .4, NCOR, 8) for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))]
    prism(m, NHM, xm, ym, h2 * 1.0, h2 * .95, H_f - .2, H_f + 6.5, 8, pn(20, 20, 160, 118), PI / 8, per=1); prism(m, NHM, xm, ym, h2 * 1.0, h2 * 1.0, H_f + 6.5, H_f + 7.2, 8, NCOR, PI / 8); prism(m, NHM, xm, ym, h2 * .98, .1, H_f + 7.2, H_f + 17, 8, NSLT, PI / 8); rodg(m, xm, ym, H_f + 16.6, H_f + 20, .1, False)
    for sx in (-1, 1):
        for sy in (-1, 1): a, b = xm + sx * (h2 - .9), ym + sy * (h2 - .9); prism(m, NHM, a, b, .95, .95, H_f - 1, H_f + 3.2, 8, NSTN, per=4); prism(m, NHM, a, b, 1.15, .06, H_f + 3.2, H_f + 6.6, 8, NSLT)
for i in range(9): z = .18 * (9 - i); m.box(COLS, -11 - i * .5, -7.0 - i * .42, 0, 11 + i * .5, -4.4, z, STONEP, STONEP, STONEP, skip='d')          # the steps
m.at(0, 0)
for mt, p, uv_, y0 in G[k]['f']:                           # dormers along the roof edge
    q = [tuple(v) for v in p]
    if not is_wall(q) or q[2][2] < 12: continue
    a, b = q[0], q[1]; d = math.dist(a[:2], b[:2]); n = int(d / 6.6)
    if n < 2: continue
    zt_ = min(q[2][2], q[3][2]); m.at(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    for i in range(n): x = d * (i + .5) / n; m.poly(NHM, [(x - 1.7, .1, zt_), (x + 1.7, .1, zt_), (x + 1.7, .1, zt_ + 2.6), (x, .1, zt_ + 4.3), (x - 1.7, .1, zt_ + 2.6)], [(NDOR[0], NDOR[1]), (NDOR[2], NDOR[1]), (NDOR[2], .36), ((NDOR[0] + NDOR[2]) / 2, NDOR[3]), (NDOR[0], .36)]); m.quad(NHM, (x + 1.8, 0, zt_ + 2.5), (x + 1.8, 5, zt_ + 2.5), (x, 5, zt_ + 4.4), (x, 0, zt_ + 4.4), NSLT); m.quad(NHM, (x - 1.8, 5, zt_ + 2.5), (x - 1.8, 0, zt_ + 2.5), (x, 0, zt_ + 4.4), (x, 5, zt_ + 4.4), NSLT); [m.quad(NHM, *r_, NSTN) for r_ in (((x + 1.7, .1, zt_), (x + 1.7, 5, zt_), (x + 1.7, 5, zt_ + 2.6), (x + 1.7, .1, zt_ + 2.6)), ((x - 1.7, 5, zt_), (x - 1.7, .1, zt_), (x - 1.7, .1, zt_ + 2.6), (x - 1.7, 5, zt_ + 2.6)))]
    m.quad(NHM, (0, .2, zt_), (d, .2, zt_), (d, 6, zt_ + 6.5), (0, 6, zt_ + 6.5), NSLT); m.at(0, 0)
