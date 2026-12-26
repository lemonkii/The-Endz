"""Extra street furniture of Westminster, Soho and Mayfair, from west_plan.json: theatre and cinema fronts, lanterns and bulbs across the narrow streets, the Chinatown gate, the pillar at Seven Dials, the Cenotaph, Downing Street's gates, the roof and columns of the market hall.
Writes west.glb here to look at, or assets/london/west.glb with SHIP=1, west_at.json (where each part stands, like sights_at.json) and west_solid.json (x, z, width, depth, turn, bottom, top). Run: blender -b --factory-startup --python shot_w.py"""
import sys, os, math, json; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
_s = open(H_ + '/shot_l.py', encoding='utf8').read(); exec(_s[_s.index('import sys, os'):_s.index('# ------')]); exec(_s[_s.index('FL = {}'):_s.index('# ---- Tower Bridge')])
W = json.load(open(H_ + '/west_plan.json')); PI = math.pi; GW, LW, WB = T('glow_west'), T('lit_west'), T('west_bits'); SOLID, AT = [], {}
g = lambda x0, y0, x1, y1: uv(x0, y0, x1, y1, 1024, 1024, 1); cell = lambda i, a=0, b=0, c=1, d=1: uv(i % 4 * 128 + a * 128, i // 4 * 128 + b * 128, i % 4 * 128 + c * 128, i // 4 * 128 + d * 128, 512, 512, 3)
RED, JADE, GOLD, IRON_, STONE, PALE, GREEN, SLATE, CLARET, CLOTH, WOOD_, CREAM = [cell(i) for i in range(12)]; BULB, SOFF, LANT, DIAL, PLAQ = g(540, 516, 596, 572), g(400, 780, 912, 908), g(400, 512, 528, 640), g(616, 512, 744, 640), g(400, 660, 784, 756); NEON = [g(404 + 34 * i, 924, 426 + 34 * i, 946) for i in range(4)]
WARM_ = flood((1, .84, .60), 1.15, .70, 12); PART = {}
_l = lathe
def lathe(m, M_, x, y, prof, n, rep, a0=0., r=None):        # on the paint sheet every side stays inside one colour
    if M_ is not WB: return _l(m, M_, x, y, prof, n, rep, a0)
    r = r or STONE
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for i in range(n): a, b_ = a0 + 2 * PI * i / n, a0 + 2 * PI * (i + 1) / n; q = lambda t, R, zz: (x + R * math.cos(t), y + R * math.sin(t), zz); m.quad(M_, q(a, r0, z0), q(b_, r0, z0), q(b_, r1, z1), q(a, r1, z1), r)
def part(x, z):                                             # everything within one 360 m square is one part, so it can be hidden together
    k = (round(x / 360), round(z / 360))
    if k not in PART: n = 'w_%d_%d' % k; PART[k] = (land(n, WARM_), k[0] * 360., k[1] * 360.); AT[n] = [k[0] * 360., k[1] * 360., 30]
    m, cx, cz = PART[k]; return m, x - cx, -(z - cz)
def b(m, mt, x, y, z, w, d, h, r, skip='', front=None, top=None): m.box(mt, x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h, front or r, r, top or r, skip=skip, back=r)
# ---- theatres and cinemas
import random; R = random.Random(12); nT = nC = 0; order = list(range(8)); R.shuffle(order)
for x, z, a, L, h, pv, kind, name in sorted(W['fronts'], key=lambda f: (f[0] // 200, f[1])):
    m, X, Y = part(x, z); m.at(X, Y, 0, math.degrees(a)); w = min(L - .8, 14.); d = max(.9, min(3.2, pv - .7)); film = kind == 'cinema'
    if film: i = 8 + nC % 2; nC += 1
    else: i = order[nT % 8]; nT += 1
    S_ = g(i % 2 * 512, i // 2 * 100, i % 2 * 512 + 512, i // 2 * 100 + 100); gh = 3.55; f = w / 14; o = R.choice((0, .25, .5))
    m.quad(LW, (-w / 2, -.07, .06), (w / 2, -.07, .06), (w / 2, -.07, gh), (-w / 2, -.07, gh), (0, .0 if film else .5, min(1, f), .5 if film else 1.), 2.); [b(m, WB, s * (w / 2 + .12), -.09, .06, .26, .18, gh, CLARET if not film else IRON_, 'd') for s in (-1, 1)]
    fr = CLARET if i in (0, 5, 7) else IRON_ if film or i == 6 else GREEN if i == 3 else GOLD if i == 1 else CREAM                                 # the canopy
    H1 = 1.15; b(m, WB, 0, -d / 2, gh + .05, w, d, H1, fr, 'db', top=SLATE); m.quad(GW, (-w / 2, -d, gh + .05), (-w / 2, 0, gh + .05), (w / 2, 0, gh + .05), (w / 2, -d, gh + .05), SOFF)
    sw = min(w - .2, 7.4); n = 2 if w - .2 > 11.2 else 1; sw = min((w - .3) / n, H1 * 6.2)
    for j in range(n): c = (j - (n - 1) / 2) * sw * 1.02; m.quad(GW, (c - sw / 2, -d - .05, gh + .08), (c + sw / 2, -d - .05, gh + .08), (c + sw / 2, -d - .05, gh + H1), (c - sw / 2, -d - .05, gh + H1), S_)
    if d > 2:
        sd = min(d - .2, 2.6); kv = (S_[2] - S_[0]) * .5
        for s in (-1, 1): q = [(s * (w / 2 + .04), -.12, gh + .1), (s * (w / 2 + .04), -.12 - sd, gh + .1), (s * (w / 2 + .04), -.12 - sd, gh + H1), (s * (w / 2 + .04), -.12, gh + H1)]; m.quad(GW, *(q if s < 0 else [q[1], q[0], q[3], q[2]]), BULB if 0 else (S_[0] + kv * .55, S_[1], S_[0] + kv * 1.45, S_[3]))
    [b(m, GW, -w / 2 + .3 + t * (w - .6), -d - .02, gh - .02, .12, .12, .1, BULB, 't') for t in [q / 11 for q in range(12)]]
    if h > gh + 7.5 and d > 1.2:                            # the upright sign
        e = R.choice((-1, 1)) * (w / 2 - .7); bh = min(5.6, h - gh - 2.4); bw = bh / 5.33; k = (2 if nC % 2 else 3) if film else i % 2; V = g(k * 96, 508, k * 96 + 96, 1020); z0 = gh + 1.75; b(m, WB, e, -.3 - bw / 2, z0 - .06, .22, bw + .1, bh + .12, IRON_); [m.quad(GW, *q, V) for q in ([(e - .13, -.3, z0), (e - .13, -.3 - bw, z0), (e - .13, -.3 - bw, z0 + bh), (e - .13, -.3, z0 + bh)], [(e + .13, -.3 - bw, z0), (e + .13, -.3, z0), (e + .13, -.3, z0 + bh), (e + .13, -.3 - bw, z0 + bh)])]; [rod(m, (e, 0, z0 + bh * t), (e, -.35, z0 + bh * t), .08, IRON_, WB) for t in (.12, .88)]
    if film: [m.quad(GW, (-w / 2, -.12, zz), (w / 2, -.12, zz), (w / 2, -.12, zz + .13), (-w / 2, -.12, zz + .13), NEON[(nC + q) % 3]) for q, zz in enumerate((gh + 1.6, gh + 1.95, gh + 2.3)) if zz < h - .4]
    m.at(0, 0)
# ---- lanterns and bulbs across the streets
def dia(m, x, y, z, r, uv_): P = [(x + r, y, z), (x, y + r, z), (x - r, y, z), (x, y - r, z)]; [m.poly(GW, [P[i], P[(i + 1) % 4], (x, y, z + q * r)][::q], [(uv_[0], uv_[1]), (uv_[2], uv_[1]), (uv_[0], uv_[3])][::q]) for i in range(4) for q in (1, -1)]
def lantern(m, x, y, z, r):
    n = 6; RG = [(r * .5, z), (r, z + r * .55), (r, z + r * 1.15), (r * .5, z + r * 1.7)]; c = lambda i, q: (x + math.cos(2 * PI * i / n) * RG[q][0], y + math.sin(2 * PI * i / n) * RG[q][0], RG[q][1])
    for i in range(n):
        u0, u1 = LANT[0] + (LANT[2] - LANT[0]) * i / n, LANT[0] + (LANT[2] - LANT[0]) * (i + 1) / n
        for q in range(3): m.quad(GW, c(i, q), c(i + 1, q), c(i + 1, q + 1), c(i, q + 1), (u0, LANT[1] + (LANT[3] - LANT[1]) * q / 3, u1, LANT[1] + (LANT[3] - LANT[1]) * (q + 1) / 3))
    rod(m, (x, y, z - r * .8), (x, y, z), .05, GOLD, WB); rod(m, (x, y, z + r * 1.7), (x, y, z + r * 2.4), .02, IRON_, WB)
for kind, ax, az, bx2, bz in W['strings']:
    m, X, Y = part((ax + bx2) / 2, (az + bz) / 2); cx, cz = [(v / 360) for v in ((ax + bx2) / 2, (az + bz) / 2)]; ox, oz = round(cx) * 360, round(cz) * 360; A, B_ = (ax - ox, -(az - oz)), (bx2 - ox, -(bz - oz)); L = math.dist(A, B_); top = 5.9 if kind == 'lantern' else 5.5; sag = .055 * L; n = max(3, round(L / (2.1 if kind == 'lantern' else 1.0))); P = lambda t: (A[0] + (B_[0] - A[0]) * t, A[1] + (B_[1] - A[1]) * t, top - sag * 4 * t * (1 - t)); sg = max(4, n // 2)
    for i in range(sg): p, q = P(i / sg), P((i + 1) / sg); [m.quad(WB, p, q, (q[0], q[1], q[2] + .035), (p[0], p[1], p[2] + .035), IRON_), m.quad(WB, q, p, (p[0], p[1], p[2] + .035), (q[0], q[1], q[2] + .035), IRON_)]
    for i in range(n):
        x, y, z = P((i + .5) / n)
        if kind == 'lantern': lantern(m, x, y, z - 1.06, .40)
        else: dia(m, x, y, z - .09, .09, BULB)
# ---- the Chinatown gate, across Wardour Street: four red posts, three tiled roofs
x, z, a, r_, q_ = W['gate']; m, X, Y = part(x, z); m.at(X, Y, 0, math.degrees(a)); HW_ = min(r_, q_) - .5; IN_ = HW_ * .56; PS = [-HW_ + .5, -IN_, IN_, HW_ - .5]
for u in PS:
    b(m, WB, u, 0, 0, 1.05, 1.05, .9, STONE, 'd'); lathe(m, WB, u, 0, [(.34, .9), (.34, 8.6 if abs(u) < HW_ - 1 else 6.0)], 10, 1, r=RED); SOLID.append([x + math.cos(a) * u, z - math.sin(a) * u, 1.05, 1.05, a, 0, 8])
def roof(x0, x1, z0, dp, hh):                               # tiled, with the corners turned up
    N = 8; X_ = [x0 + (x1 - x0) * i / N for i in range(N + 1)]; up = lambda t: .55 * abs(2 * t - 1) ** 4
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N; U = (JADE[0] + (JADE[2] - JADE[0]) * (i % 4) / 4, JADE[1], JADE[0] + (JADE[2] - JADE[0]) * (i % 4 + 1) / 4, JADE[3])
        for s in (-1, 1): e = [(X_[i], s * dp, z0 + up(t0)), (X_[i + 1], s * dp, z0 + up(t1)), (X_[i + 1], 0, z0 + hh + up(t1) * .8), (X_[i], 0, z0 + hh + up(t0) * .8)]; m.quad(WB, *(e if s < 0 else [e[1], e[0], e[3], e[2]]), U); m.quad(WB, *(e[::-1] if s < 0 else [e[2], e[3], e[0], e[1]]), CLARET); lo = [(X_[i], s * dp * 1.01, z0 + up(t0) - .16), (X_[i + 1], s * dp * 1.01, z0 + up(t1) - .16), (X_[i + 1], s * dp * 1.01, z0 + up(t1) + .02), (X_[i], s * dp * 1.01, z0 + up(t0) + .02)]; m.quad(WB, *(lo if s < 0 else [lo[1], lo[0], lo[3], lo[2]]), GOLD)
    b(m, WB, (x0 + x1) / 2, 0, z0 + hh - .05, (x1 - x0) * .8, .22, .3, GOLD)
for (x0, x1, zb) in ((-HW_ + .1, -IN_ + .3, 5.2), (IN_ - .3, HW_ - .1, 5.2), (-IN_ - .3, IN_ + .3, 6.9)):
    w = x1 - x0; c = (x0 + x1) / 2; b(m, WB, c, 0, zb, w, .5, .42, JADE if zb > 6 else RED, front=GOLD if zb > 6 else GREEN); b(m, WB, c, 0, zb + .42, w, .42, .95, RED); b(m, WB, c, 0, zb + 1.37, w, .62, .25, GOLD); [b(m, WB, x0 + .4 + i * .8, 0, zb + 1.62, .34, 1.1, .32, (GREEN, CLOTH, GOLD)[i % 3]) for i in range(int((w - .4) / .8) + 1)]; roof(x0 - .7, x1 + .7, zb + 1.95, 1.35, 1.0)
for s in (-1, 1): e = [(-2.4, s * .27, 7.36), (2.4, s * .27, 7.36), (2.4, s * .27, 8.22), (-2.4, s * .27, 8.22)]; m.quad(GW, *(e if s < 0 else [e[1], e[0], e[3], e[2]]), PLAQ)
[lantern(m, u, s * .75, 4.0, .42) for u in PS for s in (-1, 1)]; [lantern(m, u, 0, 5.2, .5) for u in (-1.7, 1.7)]; m.at(0, 0)
# ---- Seven Dials: steps, a plinth, the column, six blue dials (there never was a seventh)
x, z = W['dials'][:2]; m, X, Y = part(x, z)
for i, (r, h0) in enumerate(((2.5, 0), (2.0, .28), (1.55, .56))): lathe(m, WB, X, Y, [(r, h0), (r, h0 + .3), (.4, h0 + .3)], 12, 1.4)
b(m, T('port_ashlar'), X, Y, .86, 1.7, 1.7, 1.6, (0, 0, .4, .4)); b(m, WB, X, Y, 2.46, 2.0, 2.0, .2, STONE); lathe(m, T('port_ashlar'), X, Y, [(.62, 2.66), (.55, 3.0), (.46, 8.8), (.72, 9.2), (.72, 9.4)], 12, 3); lathe(m, WB, X, Y, [(.86, 9.4), (.86, 9.55), (.60, 9.6), (.60, 10.9), (.86, 10.95), (.86, 11.1), (.12, 12.2), (.05, 12.9)], 6, 2, r=PALE)
for i in range(6): t = PI / 6 + i * PI / 3; c, s = math.cos(t), math.sin(t); R_ = lambda u, w: (X + c * .60 - s * u, Y + s * .60 + c * u, w); m.quad(GW, R_(-.42, 9.78), R_(.42, 9.78), R_(.42, 10.74), R_(-.42, 10.74), DIAL)
SOLID.append([x, z, 4.4, 4.4, 0, 0, 12])
# ---- the Cenotaph: stepped Portland stone, wreaths at its feet, flags on its sides
x, z = W['cenotaph'][:2]; m, X, Y = part(x, z); a = math.atan2(-3297.5 + 3298.1, 392.4 - 447.7); A_ = .06; m.at(X, Y, 0, math.degrees(A_)); PA = T('port_ashlar'); y0 = 0
for w, d, h in ((4.6, 7.0, .26), (4.1, 6.5, .26), (3.6, 6.0, .26), (3.0, 5.2, .9), (2.66, 4.7, 3.2), (2.46, 4.3, 2.6), (2.9, 4.7, .28), (2.3, 3.9, .7), (1.9, 3.3, .45), (1.35, 2.7, .85)): m.box(PA, -w / 2, -d / 2, y0, w / 2, d / 2, y0 + h, (0, 0, w / 4, h / 4), (0, 0, d / 4, h / 4), (0, 0, w / 4, d / 4), skip='d'); y0 += h
def wreath(yy, zz, s, r, flat=False):
    N = 12
    for i in range(N): t0, t1 = 2 * PI * i / N, 2 * PI * (i + 1) / N; P = [(math.cos(t) * q * r, yy + s * .05, zz + math.sin(t) * q * r) for t, q in ((t0, 1), (t1, 1), (t1, .62), (t0, .62))]; m.quad(WB, *(P if s < 0 else P[::-1]), RED if i % 3 else GREEN)
for s in (-1, 1):
    wreath(s * 2.36, 3.4, s, .62); wreath(s * 1.7, 9.2, s, .5)
    for j in range(5): px, py = (j - 2) * .72, s * (2.9 + .28 * (j % 2)); lathe(m, WB, px, py, [(.33, .55), (.33, .66), (.16, .7)], 8, .1, 0) if 0 else b(m, WB, px, py, .54, .5, .5, .1, RED, 'd', top=RED)
    for j, c in enumerate((CLARET, CREAM, RED)): yy = (j - 1) * 1.15; rod(m, (s * 1.36, yy, 2.0), (s * 1.95, yy, 4.7), .05, GOLD, WB); q = [(s * 1.40, yy - .1, 2.5), (s * 1.48, yy + .34, 2.5), (s * 1.90, yy + .30, 4.4), (s * 1.90, yy - .1, 4.4)]; m.quad(WB, *q, c); m.quad(WB, *q[::-1], c)
m.at(0, 0); SOLID.append([x, z, 4.0, 6.4, A_, 0, 11])
# ---- Downing Street's gates, and the hut beside them
x, z = -3324.5, 340.2; m, X, Y = part(x, z); Z0_, Z1_ = -8.6, 8.6
for yy in [Z0_ + i * .16 for i in range(int((Z1_ - Z0_) / .16) + 1)]: m.box(WB, X - .02, Y + yy - .02, .1, X + .02, Y + yy + .02, 2.75 + .35 * math.cos(yy * PI / 3.4) ** 2, IRON_, IRON_, IRON_, skip='d')
for zz in (.28, 1.3, 2.5): m.box(WB, X - .04, Y + Z0_, zz, X + .04, Y + Z1_, zz + .07, IRON_, IRON_, IRON_, skip='')
for yy in (-8.6, -5.1, -1.7, 1.7, 5.1, 8.6): b(m, WB, X, Y + yy, 0, .38, .38, 3.25, IRON_, 'd'); b(m, WB, X, Y + yy, 3.25, .5, .5, .12, GOLD); b(m, GW, X, Y + yy, 3.37, .3, .3, .42, BULB); b(m, WB, X, Y + yy, 3.79, .38, .38, .1, IRON_)
b(m, WB, X + 1.9, Y - 6.6, 0, 1.5, 2.0, 2.5, IRON_, 'd'); b(m, WB, X + 1.9, Y - 6.6, 2.5, 1.8, 2.3, .14, SLATE); m.quad(GW, (X + 2.67, Y - 7.3, 1.2), (X + 2.67, Y - 5.9, 1.2), (X + 2.67, Y - 5.9, 2.1), (X + 2.67, Y - 7.3, 2.1), BULB)
SOLID += [[x, z, .4, 17.6, 0, 0, 3.4], [x + 1.9, z + 6.6, 1.6, 2.1, 0, 0, 2.6]]
# ---- Covent Garden's market: granite columns round the outside, two long halls under iron and glass
GL = T('glass_panel', True)
CO = W['cols']
for (x, z), (x1_, z1_) in zip(CO, CO[1:] + CO[:1]):       # the stone beam on top
    if math.dist((x, z), (x1_, z1_)) < 4.6: m, X, Y = part(x, z); rod(m, (X, Y, 4.62), (X + x1_ - x, Y - (z1_ - z), 4.62), .62, STONE, WB)
for x, z in CO:
    m, X, Y = part(x, z); b(m, WB, X, Y, 0, .82, .82, .3, STONE, 'd'); _l(m, T('port_ashlar'), X, Y, [(.31, .3), (.27, 3.95)], 8, .9); b(m, WB, X, Y, 3.95, .74, .74, .5, STONE); SOLID.append([x, z, .7, .7, 0, 0, 4.4])
for x, z, a in W['halls']:
    m, X, Y = part(x, z); m.at(X, Y, 0, math.degrees(a)); HL, HWD = 31., 9.4; PR = [(HWD, 8.5), (HWD * .82, 11.2), (HWD * .5, 13.7), (HWD * .22, 15.1), (0, 15.5)]; N = 13
    for sd in (-1, 1):
        for (y0, z0), (y1, z1) in zip(PR, PR[1:]):
            for i in range(N):
                x0, x1 = -HL + 2 * HL * i / N, -HL + 2 * HL * (i + 1) / N; q = [(x0, sd * y0, z0), (x1, sd * y0, z0), (x1, sd * y1, z1), (x0, sd * y1, z1)]; q = q if sd < 0 else [q[1], q[0], q[3], q[2]]; n_ = 3; r_ = (0, 0, n_, max(1, round(math.hypot(y1 - y0, z1 - z0) / 1.6))); m.quad(GL, *q, r_); m.quad(GL, *q[::-1], r_)
            for i in range(N + 1): xx = -HL + 2 * HL * i / N; rod(m, (xx, sd * y0, z0), (xx, sd * y1, z1), .16, GREEN, WB)
            rod(m, (-HL, sd * y1, z1), (HL, sd * y1, z1), .12, GREEN, WB)
        b(m, WB, 0, sd * HWD, 8.1, 2 * HL, .3, .5, GREEN, '')
    for e in (-1, 1):                                       # fan-shaped glass at the ends
        for sd in (-1, 1):
            for k in range(4): (y0, z0), (y1, z1) = PR[k], PR[k + 1]; q = [(e * HL, sd * y0, 8.5), (e * HL, sd * y1, 8.5), (e * HL, sd * y1, z1), (e * HL, sd * y0, z0)]; m.quad(GL, *q, (0, 0, 1, 3)); m.quad(GL, *q[::-1], (0, 0, 1, 3)); rod(m, (e * HL, 0, 8.5), (e * HL, sd * y0, z0), .14, GREEN, WB)
        rod(m, (e * HL, -HWD, 8.5), (e * HL, HWD, 8.5), .3, GREEN, WB)
    for i in range(1, N, 2): xx = -HL + 2 * HL * i / N; rod(m, (xx, -HWD, 8.4), (xx, HWD, 8.4), .1, GREEN, WB); rod(m, (xx, 0, 7.0), (xx, 0, 8.4), .03, IRON_, WB); lathe(m, GW, xx, 0, [(.02, 7.0), (.24, 6.8), (.24, 6.5), (.05, 6.4)], 8, 1) if 0 else b(m, GW, xx, 0, 6.5, .42, .42, .5, BULB)
    m.at(0, 0)
# ---- the scenes from the London video: deckchairs and a picnic by the lake in St James's Park (people: js/scenes.js), and things to carry
SC = json.load(open(H_ + '/west_scenes.json')); CANV, RUG, FOOD, FEATH = [cell(i) for i in range(12, 16)]; fd = lambda a, b_, c, d: cell(14, a, b_, c, d); PINT, CRISP, BAG, SARNIE, JUICE = fd(.02, .03, .23, .48), fd(.27, .02, .48, .48), fd(.52, .02, .98, .48), fd(.02, .54, .48, .98), fd(.54, .54, .98, .98); LIGHTW = uv(1.6 * 128, 2.72 * 128, 1.7 * 128, 2.8 * 128, 512, 512, 0) if 0 else WOOD_
def deckchair(x, z, a):
    m, X, Y = part(x, z); m.at(X, Y, 0, math.degrees(a)); w = .29; SL = [(-.30, .40), (-.12, .27), (.10, .235), (.30, .42), (.44, .66), (.56, .93)]
    for s in (-1, 1): rod(m, (s * (w + .03), -.42, .42), (s * (w + .03), .52, .03), .045, WOOD_, WB); rod(m, (s * w, -.40, .03), (s * w, .58, .97), .045, WOOD_, WB); rod(m, (s * (w + .05), .46, .70), (s * (w + .05), .72, .03), .035, WOOD_, WB)
    rod(m, (-w - .03, -.42, .42), (w + .03, -.42, .42), .045, WOOD_, WB); rod(m, (-w, .58, .97), (w, .58, .97), .045, WOOD_, WB); rod(m, (-w - .03, .52, .04), (w + .03, .52, .04), .04, WOOD_, WB); L = [0]
    for p, q in zip(SL, SL[1:]): L.append(L[-1] + math.dist(p, q))
    for i, (p, q) in enumerate(zip(SL, SL[1:])): c = [(-w + .02, p[0], p[1]), (w - .02, p[0], p[1]), (w - .02, q[0], q[1]), (-w + .02, q[0], q[1])]; r = (CANV[0], CANV[1] + (CANV[3] - CANV[1]) * L[i] / L[-1], CANV[2], CANV[1] + (CANV[3] - CANV[1]) * L[i + 1] / L[-1]); m.quad(WB, *c, r); m.quad(WB, *c[::-1], r)
    m.at(0, 0); SOLID.append([x, z, .7, 1.0, a, 0, .5])
for c in SC['chairs']: deckchair(*c)
x, z, a = SC['rug']; m, X, Y = part(x, z); m.at(X, Y, 0, math.degrees(a)); N = 6; g3 = lambda i, j: (-1.25 + 2.5 * i / N, -.95 + 1.9 * j / N, .082 + .012 * math.sin(i * 2.1 + j * 1.3)); q3 = lambda i, j: (RUG[0] + (RUG[2] - RUG[0]) * i / N, RUG[1] + (RUG[3] - RUG[1]) * j / N)
for i in range(N):
    for j in range(N): m.quad(WB, g3(i, j), g3(i + 1, j), g3(i + 1, j + 1), g3(i, j + 1), (*q3(i, j), *q3(i + 1, j + 1)))
def loose(m, x, y, a, w, d, h, r, z=.095): c, s = math.cos(a), math.sin(a); f = lambda u, v, zz: (x + u * c - v * s, y + u * s + v * c, zz); [m.quad(WB, f(*p, z), f(*q, z), f(*q, z + h), f(*p, z + h), r) for p, q in (((-w / 2, -d / 2), (w / 2, -d / 2)), ((w / 2, -d / 2), (w / 2, d / 2)), ((w / 2, d / 2), (-w / 2, d / 2)), ((-w / 2, d / 2), (-w / 2, -d / 2)))]; m.quad(WB, f(-w / 2, -d / 2, z + h), f(w / 2, -d / 2, z + h), f(w / 2, d / 2, z + h), f(-w / 2, d / 2, z + h), r)
loose(m, .10, -.15, .4, .30, .17, .24, BAG); loose(m, -.42, .10, 1.1, .19, .27, .05, CRISP); loose(m, .52, .22, .2, .16, .13, .07, SARNIE); loose(m, .33, .30, .9, .16, .13, .07, SARNIE); lathe(m, WB, .02, .28, [(.035, .09), (.035, .28), (.014, .34), (0, .35)], 7, 1, r=JUICE); m.at(0, 0)
def prop(n): m = land(n, flood((1, 1, 1), 1.0, .85, 12)); return m
m = prop('w_pint'); lathe(m, WB, 0, 0, [(.031, 0), (.043, .150), (0, .150)], 8, 1, r=PINT)
m = prop('w_camera'); b(m, WB, 0, 0, 0, .12, .05, .075, IRON_); lathe(m, WB, .0, -.0, [(.0, .0)], 6, 1) if 0 else b(m, WB, 0, -.045, .012, .05, .05, .05, IRON_)
m = prop('w_swan'); BD = [(0, -.30, .06), (.13, -.18, .10), (.19, .02, .12), (.15, .22, .14), (.03, .40, .22)]     # an ovoid body with the tail up, a long curved neck
for (r0, y0, z0), (r1, y1, z1) in zip(BD, BD[1:]):
    for i in range(8): t0, t1 = 2 * PI * i / 8, 2 * PI * (i + 1) / 8; f = lambda t, r, y, zz: (r * math.cos(t), y, zz + r * .85 * math.sin(t)); m.quad(WB, f(t0, r0, y0, z0), f(t1, r0, y0, z0), f(t1, r1, y1, z1), f(t0, r1, y1, z1), FEATH)
NK = [(0, -.22, .12), (0, -.33, .26), (0, -.31, .42), (0, -.33, .54), (0, -.40, .57)]; [rod(m, p, q, .075 - .008 * i, FEATH, WB) for i, (p, q) in enumerate(zip(NK, NK[1:]))]; rod(m, (0, -.40, .57), (0, -.52, .53), .035, JUICE, WB); rod(m, (0, -.395, .575), (0, -.425, .572), .058, IRON_, WB)
lm = [m.build() for m in objs]
for o in lm:
    me = o.data; ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); f = FL[o.name]
    for p in me.polygons:
        for li in p.loop_indices: v = f(me.vertices[me.loops[li].vertex_index].co, p.normal); k = 1 / max(SCALE, *v); ca.data[li].color = (*[x * k for x in v], 1)
    me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
export(lm, (H_ + '/../../assets/london/west.glb' if 'SHIP' in os.environ else H_ + '/west.glb')); json.dump(AT, open(H_ + '/west_at.json', 'w')); json.dump([[round(float(v), 3) for v in s] for s in SOLID], open(H_ + '/west_solid.json', 'w')); print('WEST', len(lm), sum(len(o.data.polygons) for o in lm), 'fronts', nT, nC, 'solids', len(SOLID))
