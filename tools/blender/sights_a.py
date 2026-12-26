"""The Abbey, St Paul's, Admiralty Arch, Horse Guards and the Monument, dressed from the photographs. Run from inside shot_x.py after sights_dress.py."""
p1 = lambda *a: pq(*a, 1024, 1024); ps = lambda *a: pq(*a, 1024, 512)
ABST = (ABB, p1(516, 516, 1020, 1020), 9.); ABS1 = p1(520, 520, 600, 600)
# ---- Westminster Abbey
k = 'abbey'; m = M[k]; TW = [(-70.5, -3.45), (-68.7, 16.55)]; FA = math.radians(265.6); ca_, sa_ = math.cos(FA), math.sin(FA)
fl = lambda p, c=(-74.75, 6.9): ((p[0] - c[0]) * ca_ + (p[1] - c[1]) * sa_, -(p[0] - c[0]) * sa_ + (p[1] - c[1]) * ca_)
def old_west(mt, q): return any(all(max(abs(v) for v in fl(p, c)) < 8.4 for p in q) for c in TW) or all(fl(p)[1] < 3.5 for p in q)
PIN = []
def small_top(mt, q):                                      # the map gives buttress tops slates; they are stone, and most carry a pinnacle
    if is_wall(q) or mt != 'slates': return False
    x0, x1, y0, y1 = min(v[0] for v in q), max(v[0] for v in q), min(v[1] for v in q), max(v[1] for v in q); z = max(v[2] for v in q)
    if (x1 - x0) * (y1 - y0) > 16 or z > 34 or min(x1 - x0, y1 - y0) > 3.4: return False
    m.poly(ABB, q, [(.52 + (v[0] - x0) * .02, .05 + (v[1] - y0 + v[2] * .5) * .02) for v in q]); x, y = (x0 + x1) / 2, (y0 + y1) / 2
    if z > 9 and max(x1 - x0, y1 - y0) < 3.4 and all(math.dist((x, y), p[:2]) > 2.6 for p in PIN): PIN.append((x, y, z))
    return True
dress(k, [dict(z=None, m=ABN, uv=(0, .02, 1, 1), bay=5.6, per=2, only=lambda q, d: q[2][2] - q[0][2] > 13), dict(z=None, m=ABN, uv=(0, .60, 1, 1), bay=5.0, per=2, only=lambda q, d: 5 < q[2][2] - q[0][2] <= 13)], {'slates': (IRN, None)}, ABST, [(-.9, .7, .28, p1(262, 684, 506, 710))], lambda mt, q: old_west(mt, q) or small_top(mt, q))
for x, y, z in PIN: pinn(m, x, y, z - .3, .95, 5.0, ABB, p1(270, 720, 340, 860), tip=False)
print('dressed abbey pinnacles', len(PIN))
m.at(-74.75, 6.9, 0, 265.6); W_ = 33.; zf = lambda v: 34.5 * (1 - v / 680); xf = lambda u: (u / 640 - .5) * W_
def fp(u0, u1, v0, v1, o, o2=None): m.quad(ABB, (xf(u0), -o, zf(v1)), (xf(u1), -o, zf(v1)), (xf(u1), -(o if o2 is None else o2), zf(v0)), (xf(u0), -(o if o2 is None else o2), zf(v0)), p1(u0, v0, u1, v1))
CO = [(0, 84, 1.5), (84, 166, .2), (166, 234, 1.3), (234, 452, .0), (452, 470, 1.3), (470, 536, .2), (536, 640, 1.5)]
for i, (u0, u1, o) in enumerate(CO):
    fp(u0, u1, 0, 680, o)
    for u, o2, s_ in ((u0, CO[i - 1][2] if i else -6, 0), (u1, CO[i + 1][2] if i < len(CO) - 1 else -6, 1)):
        if o2 < o: a, b = (xf(u), -o2), (xf(u), -o); a, b = (a, b) if s_ == 0 else (b, a); m.quad(ABB, (*a, 0), (*b, 0), (*b, 34.5), (*a, 34.5), p1(20, 0, 60, 680))
x0, x1, zt_ = xf(234), xf(452), zf(400); fp(234, 452, 400, 680, 2.6); m.quad(ABB, (x0, -2.6, zt_), (x1, -2.6, zt_), (x1, 0, zt_ + 1.2), (x0, 0, zt_ + 1.2), ABS1); [m.quad(ABB, *(((x, 0, 0), (x, -2.6, 0), (x, -2.6, zt_), (x, 0, zt_)) if s_ else ((x, -2.6, 0), (x, 0, 0), (x, 0, zt_), (x, -2.6, zt_))), p1(236, 560, 284, 680)) for x, s_ in ((x0, 1), (x1, 0))]
for u in (42, 200, 461, 588): strip(m, ABB, (xf(u) - 2.1, -1.5, 0), (xf(u) + 2.1, -1.5, 0), 21.2, .8, .35, p1(262, 684, 506, 710)); strip(m, ABB, (xf(u) - 2.1, -1.5, 0), (xf(u) + 2.1, -1.5, 0), 10.2, .7, .35, p1(262, 684, 506, 710))
strip(m, ABB, (-W_ / 2, -1.5, 0), (W_ / 2, -1.5, 0), 33.6, 1.3, .7, p1(0, 0, 640, 22), 12); m.quad(ABB, (-W_ / 2, -2, 34.9), (W_ / 2, -2, 34.9), (W_ / 2, 12, 34.9), (-W_ / 2, 12, 34.9), ABS1)
gx0, gx1 = xf(226), xf(460); m.poly(ABB, [(gx0, 1.5, 34.9), (gx1, 1.5, 34.9), ((gx0 + gx1) / 2, 1.5, 43)], [(p1(20, 720, 230, 1000)[0], p1(20, 720, 230, 1000)[1]), (p1(20, 720, 230, 1000)[2], p1(20, 720, 230, 1000)[1]), (.12, .3)])
for s_ in (0, 1): a, b = ((gx0, 34.9), ((gx0 + gx1) / 2, 43)) if s_ else (((gx0 + gx1) / 2, 43), (gx1, 34.9)); m.quad(IRN, (a[0], 14, a[1]), (a[0], 1.4, a[1]), (b[0], 1.4, b[1]), (b[0], 14, b[1]), (0, 0, 3, 2))
for i, (tx, ty) in enumerate(TW):
    m.at(tx, ty, 0, 265.6); o = 5.75; top = 62.2
    for t in range(4):
        sh = 640 if (i == 1 and t in (0, 3)) or (i == 0 and t == 1) else 832; zt2 = lambda v: 34.5 + (top - 34.5) * (1 - v / 512); xt = lambda u: (u / 192 - .5) * 2 * o
        for u0, u1, oo in ((0, 62, o + .35), (62, 130, o - .25), (130, 192, o + .35)): fq(m, ABB, t, xt(u0), xt(u1), oo, oo, 34.5, top, p1(sh + u0 + .5, 0, sh + u1 - .5, 511))
        for u, s_ in ((62, 1), (130, 0)): a, b = side4(t, xt(u), o + .35, 0), side4(t, xt(u), o - .25, 0); a, b = (a, b) if s_ else (b, a); m.quad(ABB, (*a[:2], 34.5), (*b[:2], 34.5), (*b[:2], top), (*a[:2], top), p1(sh + 20, 0, sh + 40, 511))
        if t: fq(m, ABN, t, -o, o, o, o, 0, 34.5, (0, .02, 1, 1))
        for v in (22, 195, 398): a, b = side4(t, -o - .35, o + .35, 0), side4(t, o + .35, o + .35, 0); strip(m, ABB, a, b, zt2(v) - .5, 1.0, .45, p1(sh, 20, sh + 190, 40), 12)
        fq(m, ABB, t, -o, o, o + .2, o + .2, top, top + 1.5, p1(sh + 60, 0, sh + 130, 18)); a, b, _ = side4(t, o - .2, o - .2, 0); prism(m, ABB, a, b, 1.15, .95, top, top + 1.8, 4, ABS1, PI / 4); prism(m, ABB, a, b, 1.25, 1.25, top + 1.8, top + 2.2, 4, ABS1, PI / 4); prism(m, ABB, a, b, .9, .05, top + 2.2, top + 7.4, 8, p1(270, 720, 420, 1000), per=4)
    m.quad(IRN, (-o, -o, top + .1), (o, -o, top + .1), (o, o, top + .1), (-o, o, top + .1), (0, 0, 2, 2))
m.at(0, 0)
# ---- St Paul's
k = 'stpauls'; m = M[k]; TWR = [(-67.6, 13.3), (-63.2, -27.0)]; DC = (11.6, 1.4); rad = lambda q: math.hypot(q[0][0] - DC[0], q[0][1] - DC[1]); cl = []; stp_col = {}
def west_col(mt, q):
    if mt == 'port_ashlar' and max(p[0] for p in q) < -66 and math.dist(q[0][:2], q[1][:2]) < 1.5 and is_wall(q) and abs(q[0][2] - 2.5) < .1: stp_col.setdefault((round(sum(p[0] for p in q[:2]) / 2.8), round(sum(p[1] for p in q[:2]) / 2.8)), []).append(q); cl.append(((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2, q[2][2])); return True
    if any(all(math.hypot(p[0] - x, p[1] - y) < 8.2 for p in q) for x, y in TWR) and min(p[2] for p in q) >= 40.9 and not (mt == 'dome_lead' and max(p[2] for p in q) < 41.1): return True
    r_ = [math.hypot(p[0] - DC[0], p[1] - DC[1]) for p in q]
    if min(p[2] for p in q) > 40.9 and max(p[2] for p in q) < 52.1 and min(r_) > 17.4 and max(r_) < 20.7 and mt == 'port_ashlar' and (is_wall(q) or max(p[2] for p in q) < 41.2): return True          # the map's box columns
    if max(p[0] for p in q) < -70 and min(p[2] for p in q) >= 29.9 and max(p[2] for p in q) < 37: return True           # the old pediment
    return False
dress(k, [dict(z=(2.4, 14.6), m=STP, uv=ps(257, 2, 511, 254), bay=6.6), dict(z=(17.4, 29.2), m=STP, uv=ps(1, 2, 255, 254), bay=6.6), dict(z=(42.2, 51.8), m=STP, uv=ps(40, 40, 215, 252), bay=3.2, only=lambda q, d: rad(q) < 17.5), dict(z=(56.6, 64.6), m=STP, uv=ps(40, 40, 215, 252), bay=3.2, only=lambda q, d: rad(q) < 17.5), dict(z=(31.6, 40.4), m=STP, uv=ps(1, 40, 255, 254), bay=6.6, only=lambda q, d: q[2][2] > 40)], {'dome_lead': (T('dome_lead'), None), 'port_ashlar': (STP, SPL)}, (STP, SPL, 7.), [(15.2, 1.7, .55, SPE), (29.6, 1.4, .6, SPE), (-.7, .7, .35, CORN)], west_col, minring=1.2)
seen = []
for x, y, z in cl:
    for s_ in seen:
        if math.hypot(s_[0] / s_[3] - x, s_[1] / s_[3] - y) < 1.0: s_[0] += x; s_[1] += y; s_[3] += 1; s_[2] = max(s_[2], z); break
    else: seen.append([x, y, z, 1])
print('st pauls west columns', [(round(a / n, 1), round(b / n, 1), z) for a, b, z, n in seen])
for a, b, z, n in [s_ for s_ in seen if s_[0] / s_[3] < -71]: column(m, a / n, b / n, 2.5, 15., .78); z > 20 and column(m, a / n, b / n, 19., 30., .66)
A_, B_ = (-75.3, 3.3, 0), (-72.7, -18.7, 0); strip(m, COLS, (-75.9, 9.1, 0), (-72.1, -24.6, 0), 15., 2., .5, SPE and CORN, 6); strip(m, COLS, A_, B_, 30., 1.5, .6, CORN, 6); pediment(m, A_, B_, 31.5, 6.2, .7, STP, ps(6, 258, 506, 350), 20)
bx, by = -.12 * 0 + .994, .112; rec = lambda t, o, z: (A_[0] + (B_[0] - A_[0]) * t + bx * o, A_[1] + (B_[1] - A_[1]) * t + by * o, z)          # the back wall of the porches: doors below, a tall window above
for i in range(5):
    t0, t1 = -.14 + i * .256, -.14 + (i + 1) * .256; m.quad(STP, rec(t0, 5, 2.5), rec(t1, 5, 2.5), rec(t1, 5, 15.2), rec(t0, 5, 15.2), ps(257, 2, 511, 254)); w = .10 if i == 2 else .055; tm = (t0 + t1) / 2; m.quad(COLS, rec(tm - w, 4.9, 2.5), rec(tm + w, 4.9, 2.5), rec(tm + w, 4.9, 11 if i == 2 else 7.5), rec(tm - w, 4.9, 11 if i == 2 else 7.5), DOORP)
    if 0 < i < 4: t0, t1 = (i - 1) / 3, i / 3; m.quad(STP, rec(t0, 5, 17), rec(t1, 5, 17), rec(t1, 5, 31.4), rec(t0, 5, 31.4), ps(1, 2, 255, 254))
m.quad(COLS, rec(-.2, 0, 15.1), rec(-.2, 5, 15.1), rec(1.2, 5, 15.1), rec(1.2, 0, 15.1), STONEP); m.quad(COLS, rec(0, 0, 30.1), rec(0, 5, 30.1), rec(1, 5, 30.1), rec(1, 0, 30.1), STONEP)
for t, h in ((0, 32.6), (.5, 38.9), (1, 32.6)): x, y, _ = rec(t, .3, 0); m.box(COLS, x - .7, y - .7, h - 1.2, x + .7, y + .7, h, STONEP, STONEP, STONEP); statue(m, x, y, h, 3.4, math.pi)
for i in range(32):                                        # the ring of columns under the dome, every fourth gap filled with a niche
    t = 2 * PI * (i + .5) / 32; x, y = DC[0] + math.cos(t) * 19.4, DC[1] + math.sin(t) * 19.4; column(m, x, y, 41.6, 52, .62, n=8)
    if i % 4 == 0: a = 2 * PI * i / 32; p_ = lambda u, r, z: (DC[0] + math.cos(a) * r - math.sin(a) * u, DC[1] + math.sin(a) * r + math.cos(a) * u, z); m.quad(COLS, p_(-1.5, 19.3, 41.6), p_(1.5, 19.3, 41.6), p_(1.5, 19.3, 52), p_(-1.5, 19.3, 52), STONEP); m.quad(COLS, p_(-.8, 19.36, 43), p_(.8, 19.36, 43), p_(.8, 19.36, 49), p_(-.8, 19.36, 49), SHADE)
prism(m, COLS, *DC, 20.6, 20.6, 40.9, 41.7, 32, STONEP); prism(m, COLS, *DC, 20.6, 19.0, 41.7, 41.72, 32, STONEP); prism(m, BEN, DC[0] - 0, DC[1], .9, 1.35, 104.6, 106., 8, GOLDP); prism(m, BEN, *DC, 1.35, .2, 106., 107.4, 8, GOLDP)
for n_, (x, y) in enumerate(TWR):                          # the west towers above the clocks
    a0 = math.radians(-6.4)
    for t in range(4): m.at(x, y, 0, -6.4); (t in (0, 2, 3) or n_) and fq(m, STP, t, -2.9, 2.9, 7.2, 7.2, 33.0, 38.8, SPD); m.at(0, 0)
    for z0, z1, r0, r1, uv_ in ((41, 42.6, 6.5, 6.5, STONEP), (42.6, 43.0, 6.5, 5.9, STONEP), (52, 52.5, 5.7, 6.4, STONEP), (52.5, 53.5, 6.4, 6.4, STONEP), (53.5, 54.0, 6.4, 4.4, STONEP), (54.0, 57.4, 4.2, 4.2, STONEP), (57.4, 57.9, 4.2, 4.6, STONEP), (57.9, 58.3, 4.6, 3.3, STONEP), (58.3, 60.6, 3.2, 3.0, STONEP), (60.6, 61.0, 3.0, 3.4, STONEP), (61.0, 62.4, 3.2, 2.4, SCALES), (62.4, 63.6, 2.4, 1.1, SCALES), (63.6, 65.4, .9, .75, STONEP), (65.4, 65.8, .75, 1.1, STONEP)): prism(m, COLS, x, y, r0, r1, z0, z1, 12 if r0 > 3 else 8, uv_, a0)
    prism(m, COLS, x, y, 3.9, 3.9, 43, 52, 12, STONEP, a0, per=2); prism(m, BEN, x, y, .35, .8, 65.8, 66.6, 8, GOLDP); prism(m, BEN, x, y, .8, .05, 66.6, 68.6, 8, GOLDP)
    for i in range(12):
        t = a0 + 2 * PI * i / 12; column(m, x + math.cos(t) * 5.5, y + math.sin(t) * 5.5, 43, 52, .48, n=8); t2 = t + PI / 12
        if i % 3 == 1: a = t2; p_ = lambda u, r, z: (x + math.cos(a) * r - math.sin(a) * u, y + math.sin(a) * r + math.cos(a) * u, z); m.quad(COLS, p_(-.8, 3.95, 44), p_(.8, 3.95, 44), p_(.8, 3.95, 50.5), p_(-.8, 3.95, 50.5), SHADE); m.quad(COLS, p_(-.6, 4.25, 54.3), p_(.6, 4.25, 54.3), p_(.6, 4.25, 56.8), p_(-.6, 4.25, 56.8), SHADE)
        if i % 3 == 0: prism(m, COLS, x + math.cos(t2) * 5.7, y + math.sin(t2) * 5.7, .35, .55, 53.5, 54.4, 6, STONEP); prism(m, COLS, x + math.cos(t2) * 5.7, y + math.sin(t2) * 5.7, .55, .05, 54.4, 55.9, 6, STONEP)
# ---- Admiralty Arch
k = 'admiralty'; m = M[k]; R_ = 2.8; WAY = [((13.1, 6.9), (-12.1, -10.9)), ((8.5, 11.7), (-16.5, -5.1)), ((4.6, 17.2), (-22.0, .1))]
wd = lambda x, y: min(abs((x - a[0]) * (b[1] - a[1]) - (y - a[1]) * (b[0] - a[0])) / math.dist(a, b) for a, b in WAY)
over = lambda q: is_wall(q) and q[2][2] > 12 and math.hypot(q[0][0] + 1, q[0][1] - 2) < 17 and any(wd(q[0][0] + (q[1][0] - q[0][0]) * t, q[0][1] + (q[1][1] - q[0][1]) * t) < R_ for t in (0, .25, .5, .75, 1)); HANG = []
ASH = T('port_ashlar')          # plain stone blocks, 4 m to the picture, for the ceilings and the inner walls
def adm_skip(mt, q):
    if is_wall(q) and over(q): HANG.append(q); return True
    if not is_wall(q) and max(v[2] for v in q) < 12: m.poly(ASH, q, [(v[0] / 4, v[1] / 4) for v in q]); return True
    return is_wall(q) and q[2][2] < 12 and all(wd(*v[:2]) < R_ - .1 for v in q)
dress(k, [dict(z=None, m=PORT, uv=(0, .02, 1, .96), bay=4.4, per=4, only=lambda q, d: q[0][2] < 1 and q[2][2] > 12), dict(z=(9.9, None), m=PORT, uv=(0, .52, 1, .90), bay=4.4, per=4, only=lambda q, d: q[0][2] > 9)], {'*': (T('felt'), None)}, (COLS, STONEP, 5.), [(-1.3, 1.1, .5, CORN), (11.2, .7, .35, CORN), (5.6, .5, .25, CORN)], adm_skip); nh = 0
for q in HANG:                           # the arches hang from the wall above the ways through
    a, b = q[0], q[1]; d = math.dist(a[:2], b[:2]); s_ = ((a[0] * .37 + a[1] * .61) % 1); up = q[2][2]; m.quad(PORT, (*a[:2], 9.95), (*b[:2], 9.95), (*b[:2], up), (*a[:2], up), (s_, .52, s_ + d / 17.6, .90)); strip(m, COLS, (*a[:2], 0), (*b[:2], 0), 9.9, .9, .45, CORN); strip(m, COLS, (*a[:2], 0), (*b[:2], 0), up - 1.3, 1.1, .5, CORN); n = max(1, math.ceil(d / .45)); lo = lambda s: 0 if s >= R_ else 6.0 + math.sqrt(R_ * R_ - s * s); pt = lambda i, o=0: (a[0] + (b[0] - a[0]) * i / n + (b[1] - a[1]) / d * o, a[1] + (b[1] - a[1]) * i / n - (b[0] - a[0]) / d * o)
    for i in range(n):
        c0, c1 = pt(i), pt(i + 1); s0, s1 = wd(*c0), wd(*c1); z0, z1 = lo(s0), lo(s1)
        if min(s0, s1) < R_: z0, z1 = z0 or 6.0, z1 or 6.0; nh += 1; m.poly(ASH, [(*c0, z0), (*c1, z1), (*c1, 9.95), (*c0, 9.95)], [(d * i / n / 4, z0 / 4), (d * (i + 1) / n / 4, z1 / 4), (d * (i + 1) / n / 4, 9.95 / 4), (d * i / n / 4, 9.95 / 4)]); f0, f1 = pt(i, .22), pt(i + 1, .22); m.quad(COLS, (*f0, z0), (*f1, z1), (*f1, z1 + .75), (*f0, z0 + .75), pq(130, 262, 160, 300)); g0, g1 = pt(i, -1.2), pt(i + 1, -1.2); m.quad(COLS, (*g0, z0), (*g1, z1), (*f1, z1), (*f0, z0), pq(130, 262, 160, 300))
        else: m.poly(ASH, [(*c0, 0), (*c1, 0), (*c1, 9.95), (*c0, 9.95)], [(d * i / n / 4, 0), (d * (i + 1) / n / 4, 0), (d * (i + 1) / n / 4, 9.95 / 4), (d * i / n / 4, 9.95 / 4)])
print('admiralty arch pieces', nh)
for a, b in WAY:                                           # big fluted columns either side of each way, both fronts
    L = math.dist(a, b); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
# ---- Horse Guards
k = 'horse'; m = M[k]; hc = (-11.3, 0.0)
dress(k, [dict(z=(.3, None), m=PORT, uv=(0, .02, 1, .72), bay=4.3, per=4, only=lambda q, d: 9.5 < q[2][2] < 14), dict(z=(.3, None), m=PORT, uv=(0, .02, .25, .92), bay=6.5, only=lambda q, d: q[2][2] > 14)], {'dome_lead': (SL, None), '*': (T('felt'), None)}, (COLS, STONEP, 5.), [(-.9, .8, .4, CORN), (4.6, .4, .2, CORN)], lambda mt, q: all(math.hypot(p[0] - hc[0], p[1] - hc[1]) < 4.6 for p in q) and max(p[2] for p in q) > 13.2)
HA = math.radians(11.4); turret(m, *hc, HA, [(4, 3.2, 3.2, 13, 18.6, STONEP, None), (4, 3.6, 3.6, 18.6, 19.1, STONEP, None), (4, 2.7, 2.7, 19.1, 22.6, STONEP, None), (4, 3.1, 3.1, 22.6, 23.0, STONEP, None), (8, 1.75, 1.75, 23.0, 26.2, STONEP, None), (8, 2.1, 2.1, 26.2, 26.6, STONEP, None), (8, 1.8, 1.4, 26.6, 27.9, SCALES, None), (8, 1.4, .25, 27.9, 28.9, SCALES, None), (6, .25, .1, 28.9, 30.6, GOLDP, BEN)])
m.at(*hc, 0, 11.4)
for t in range(4): fq(m, STP, t, -1.5, 1.5, 2.76, 2.76, 19.4, 22.4, SPD); fq(m, COLS, t, -1.0, 1.0, 3.26, 3.26, 14.2, 17.6, SHADE); [column(m, *side4(t, s_ * 2.9, 3.45, 0)[:2], 13.2, 18.6, .28, n=6) for s_ in (-1, 1)]
def gateway(m, x, y, a, w, h, d=1.2, iron=True):           # a round-headed gateway standing out of a wall: stone surround, deep shade, iron gates. a = the way it faces, degrees
    m.at(x, y, 0, a + 90); r = w / 2; sp = h - r; N = 10; pts = [(-r, 0), (-r, sp)] + [(-math.cos(PI * i / N) * r, sp + math.sin(PI * i / N) * r) for i in range(1, N)] + [(r, sp), (r, 0)]
    for (u0, z0), (u1, z1) in zip(pts, pts[1:]):
        k_ = lambda u, z, e: (u * (1 + e / r), z if z <= sp + .01 and abs(u) > r - .01 else sp + (z - sp) * (1 + e / r)); a0, a1 = k_(u0, z0, .7), k_(u1, z1, .7)
        m.quad(COLS, (a0[0], -.35, a0[1]), (u0, -.35, z0), (u1, -.35, z1), (a1[0], -.35, a1[1]), pq(130, 262, 200, 330)); m.quad(COLS, (u0, -.35, z0), (u0, .0, z0), (u1, .0, z1), (u1, -.35, z1), STONEP); m.quad(COLS, (a0[0], 0, a0[1]), (a0[0], -.35, a0[1]), (a1[0], -.35, a1[1]), (a1[0], 0, a1[1]), STONEP)
    m.poly(COLS, [(u, -.06, z) for u, z in pts][::-1], [(SHADE[0], SHADE[1])] * len(pts))
    if iron:
        n = max(6, round(w / .32))
        for i in range(n + 1): u = -r + w * i / n; z = sp + math.sqrt(max(0, r * r - u * u)); m.quad(BEN, (u - .03, -.12, 0), (u + .03, -.12, 0), (u + .03, -.12, z), (u - .03, -.12, z), STONP if i % 4 else GOLDP)
        [m.quad(BEN, (-r, -.13, z), (r, -.13, z), (r, -.13, z + .08), (-r, -.13, z + .08), STONP) for z in (.3, 1.5, sp)]
    m.at(0, 0)
gateway(m, -22.95, -2.45, 191.4, 3.4, 5.4); gateway(m, .75, 2.15, 11.4, 3.4, 5.4)
m.at(*hc, 0, 11.4)
for i in range(8): t = i * PI / 4; m.quad(COLS, *[(math.cos(t + d_) * 1.92, math.sin(t + d_) * 1.92, z) for d_, z in ((-.2, 23.4), (.2, 23.4), (.2, 25.6), (-.2, 25.6))], SHADE)
m.at(0, 0)
# ---- the Monument: fluted Doric shaft, carved base, the caged gallery
k = 'monument'; m = M[k]
dress(k, (), {'*': (COLS, STONEP)}, (COLS, STONEP, 5.), [(9.0, 1.0, .35, CORN), (2.3, .7, .3, CORN)], lambda mt, q: 10.2 < min(p[2] for p in q) and max(p[2] for p in q) < 50.6 and is_wall(q)); prism(m, COLS, 0, 0, 3.0, 3.0, 9.9, 10.5, 16, STONEP); prism(m, COLS, 0, 0, 2.75, 2.35, 10.5, 49.2, 16, FLUTE, per=4); prism(m, COLS, 0, 0, 2.35, 3.1, 49.2, 50.5, 16, STONEP, per=4)
MA = math.radians(-23.5); m.at(0, 0, 0, -23.5)
for t in range(4):
    fq(m, COLS, t, -2.5, 2.5, 3.46, 3.46, 3.8, 8.2, STONEP); fq(m, COLS, t, -2.2, 2.2, 3.52, 3.52, 4.1, 7.9, pq(120, 40, 400, 124)) if t == 1 else fq(m, COLS, t, -2.0, 2.0, 3.5, 3.5, 4.2, 7.8, pq(134, 264, 250, 330))
    for i in range(9): u = -3.0 + i * .75; fq(m, BEN, t, u - .035, u + .035, 3.05, 3.05, 52, 54.6, DARKP)
    fq(m, BEN, t, -3.05, 3.05, 3.05, 3.05, 53.0, 53.08, DARKP); fq(m, BEN, t, -3.05, 3.05, 3.05, 3.05, 54.55, 54.65, DARKP)
m.at(0, 0)
