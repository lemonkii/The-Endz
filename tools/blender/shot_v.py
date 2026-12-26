"""Vehicles: cars, cab, bus, moped, commuter train. No badges, own grilles. Noses point to -Y, wheels on z = 0. Run: blender -b --factory-startup --python shot_v.py"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; reset(); objs = []; S = 170
def outside(poly, cx, cz, r):
    """cuts a wheel arch out of a flat-ish side panel. poly = [(x, z, width)...], convex; returns the pieces left over and the edges along the arch"""
    A = [(cx + r, -1.)] + [(cx + r * math.cos(math.pi * i / 8), cz + r * math.sin(math.pi * i / 8)) for i in range(9)] + [(cx - r, -1.)]; out = []; rest = poly; rim = []
    for (ax, az), (bx, bz) in zip(A, A[1:]):
        d = lambda p: (bx - ax) * (p[1] - az) - (bz - az) * (p[0] - ax); keep, go = [], []     # d < 0 is outside the arch
        for p, q in zip(rest, rest[1:] + rest[:1]):
            u, v = d(p), d(q)
            if u <= 1e-9: keep.append(p)
            if u >= -1e-9: go.append(p)
            if u * v < 0 and min(abs(u), abs(v)) > 1e-9: t = u / (u - v); m_ = tuple(p[i] + (q[i] - p[i]) * t for i in range(3)); keep.append(m_); go.append(m_)
        if len(keep) > 2 and max(map(lambda p: -d(p), keep)) > 1e-7: out.append(keep); on = [p for p in keep if abs(d(p)) < 1e-7]; rim.append(on[:2]) if len(on) >= 2 else 0
        rest = go
        if len(rest) < 3 or max(map(d, rest)) < 1e-7: return ([poly], []) if not out or len(rest) < 3 and sum(map(len, out)) == len(poly) and len(out) == 1 else (out, [])
    return out, rim
def wheel(name, M_, R, w, hub, tyre, n=14, both=False):
    """stands at the origin with its axle along X, outer face at +X. hub(cos, sin) and tyre are places on the picture"""
    m = Mesh('wheel_' + name); e = lambda t, X, r: (X, math.cos(t) * r, math.sin(t) * r); h = w / 2
    for i in range(n):
        t0, t1 = [2 * math.pi * j / n for j in (i, i + 1)]; uv = lambda t, k: hub(math.cos(t) * k, math.sin(t) * k)
        m.poly(M_, [e(t0, -h, R), e(t1, -h, R), e(t1, h - .012, R), e(t0, h - .012, R)], [tyre] * 4)
        m.poly(M_, [e(t0, h - .012, R), e(t1, h - .012, R), e(t1, h, R * .9), e(t0, h, R * .9)], [uv(t0, 1), uv(t1, 1), uv(t1, .9), uv(t0, .9)])
        m.poly(M_, [e(t0, h, R * .9), e(t1, h, R * .9), (h - .025, 0, 0)][::1], [uv(t0, .9), uv(t1, .9), hub(0, 0)])
        m.poly(M_, [e(t1, -h, R), e(t0, -h, R), (-h + (.02 if both else 0), 0, 0)], [uv(t1, 1), uv(t0, 1), hub(0, 0)] if both else [tyre] * 3)
    objs.append(m.build(smooth=False))
def car(name, L, W, body, cab, wheels, Hs, R=.31, sill=.24, taper=.92, extra=None):
    """body = [(x, top z)] nose to tail; cab = windscreen base x, roof front x, roof rear x, rear glass base x, roof z"""
    m = Mesh(name); M_ = mat('car_' + name, 'car_' + name); hw = W / 2; k = 1 / 1024
    P = lambda x, X_, z: (X_, x - L / 2, z); sd = lambda x, z: (x * S * k, 1 - (299 - z * S * 1.02) * k); pl = lambda x, X_: (x * S * k, 1 - (304 + (X_ / W + .5) * W * S) * k)
    fr = lambda X_, z: ((X_ + hw) * S * k, 1 - (664 + Hs * S - z * S) * k); bk = lambda X_, z: ((340 + (hw - X_) * S) * k, 1 - (664 + Hs * S - z * S) * k)
    wd = lambda x: hw * (taper + (1 - taper) * min(1, x / .55) if x < .55 else taper + (1 - taper) * min(1, (L - x) / .45) if x > L - .45 else 1)
    def tri_quad(pts, uvs, flip): m.poly(M_, pts[::-1] if flip else pts, uvs[::-1] if flip else uvs)
    RA = R + .055; arch = []; dark = (824 * k, 1 - 668 * k); IN = hw - .29
    for (a, za), (b, zb) in zip(body, body[1:]):
        for s in (-1, 1):
            lv = lambda x, zt: [(wd(x) * .95, sill), (wd(x), .52), (wd(x) * .985, max(.6, zt - .07)), (wd(x) * .93, zt)]
            A, B_ = lv(a, za), lv(b, zb)
            for j in range(3):
                q = [(a, A[j][1], A[j][0]), (b, B_[j][1], B_[j][0]), (b, B_[j + 1][1], B_[j + 1][0]), (a, A[j + 1][1], A[j + 1][0])]; bits = [q]
                for wx in wheels:
                    if b < wx - RA or a > wx + RA: continue
                    new = []
                    for g in bits:
                        o_, rim = outside(g, wx, R, RA); new += o_
                        for (p0, p1) in rim: arch.append((s, wx, p0, p1))
                    bits = new
                for g in bits: tri_quad([P(x, s * X_, z) for x, z, X_ in g], [sd(x, z) for x, z, X_ in g], s < 0)
            q = [P(a, s * A[3][0], za), P(b, s * B_[3][0], zb), P(b, 0, zb + .015), P(a, 0, za + .015)]; tri_quad(q, [pl(a, s * A[3][0]), pl(b, s * B_[3][0]), pl(b, 0), pl(a, 0)], s < 0)
    for x, uvf, fl in ((0, fr, 0), (L, bk, 1)):
        zt = body[0][1] if x == 0 else body[-1][1]; w = hw * taper; bul = -.05 if x == 0 else .04; lv = [(w * .95, sill, 0), (w, .52, bul), (w * .985, zt - .07, bul * .8), (w * .93, zt, 0)]
        for (wa, za, ba), (wb, zb, bb) in zip(lv, lv[1:]):
            for u0, u1 in ((-1, 0), (0, 1)):
                e = lambda u, w_, z, b_: P(x + (b_ if u == 0 else 0), u * w_, z + (.015 if u == 0 and z == zt else 0)); q = [e(u0, wa, za, ba), e(u1, wa, za, ba), e(u1, wb, zb, bb), e(u0, wb, zb, bb)]; tri_quad(q, [uvf(p[0], p[2]) for p in q], fl)
    x0, x1, x2, x3, zr = cab; zz = lambda x: next(za + (zb - za) * (x - a) / (b - a) for (a, za), (b, zb) in zip(body, body[1:]) if a <= x <= b); wb_, wr = hw * .93, hw * .74
    for s in (-1, 1): q = [P(x0, s * wb_, zz(x0)), P(x3, s * wb_, zz(x3)), P(x2, s * wr, zr), P((x1 + x2) / 2, s * wr, zr + .035), P(x1, s * wr, zr)]; tri_quad(q, [sd(p[1] + L / 2, p[2]) for p in q], s < 0)
    for a, b, za, zb, wa, wb in ((x0, x1, zz(x0), zr, wb_, wr), (x1, (x1 + x2) / 2, zr, zr + .035, wr, wr), ((x1 + x2) / 2, x2, zr + .035, zr, wr, wr), (x2, x3, zr, zz(x3), wr, wb_)):
        q = [P(a, -wa, za), P(a, wa, za), P(b, wb, zb), P(b, -wb, zb)]; tri_quad(q, [pl(p[1] + L / 2, p[0]) for p in q], 0)
    c = (920 * k, 1 - 764 * k)
    for s, wx, (x0_, z0_, X0_), (x1_, z1_, X1_) in arch:                 # the inside of each arch: from the edge of the panel to a dark back wall
        q = [P(x0_, s * X0_, z0_), P(x1_, s * X1_, z1_), P(x1_, s * IN, z1_), P(x0_, s * IN, z0_)]; e1, e2 = Vector(q[1]) - Vector(q[0]), Vector(q[2]) - Vector(q[0]); nrm = e1.cross(e2); to = Vector(P(wx, s * hw, R)) - Vector(q[0]); m.poly(M_, q if nrm.dot(to) > 0 else q[::-1], [dark] * 4)
    for wx in wheels:
        for s in (-1, 1): q = [P(wx + RA * math.cos(math.pi * i / 8), s * IN, R + RA * math.sin(math.pi * i / 8)) for i in range(9)]; q = [P(wx + RA, s * IN, sill)] + q + [P(wx - RA, s * IN, sill)]; nrm = (Vector(q[1]) - Vector(q[0])).cross(Vector(q[5]) - Vector(q[0])); m.poly(M_, q if nrm.x * s > 0 else q[::-1], [dark] * len(q))
    wheel(name, M_, R, .19, lambda u, v: (c[0] + u * 96 * k, c[1] + v * 96 * k), dark)
    q = [P(.05, -hw * .9, sill), P(L - .05, -hw * .9, sill), P(L - .05, hw * .9, sill), P(.05, hw * .9, sill)]; m.poly(M_, q, [(824 * k, 1 - 668 * k)] * 4)
    for s in (-1, 1):                                                 # door mirrors
        X0, X1 = sorted((s * wb_, s * (wb_ + .17))); m.box(M_, X0, x0 + .32 - L / 2, zz(x0 + .32) + .02, X1, x0 + .42 - L / 2, zz(x0 + .32) + .15, (700 * k, .3, 710 * k, .31))
    if extra: extra(m, M_, P, k)
    objs.append(m.build(smooth=False))
sal = [(0, .80), (.10, .84), (1.35, .93), (3.42, .95), (3.60, .94), (4.34, .90), (4.4, .86)]
car('saloon80', 4.4, 1.68, sal, (1.38, 1.96, 2.98, 3.46, 1.37), [.82, 3.45], 1.4, taper=.95)
car('saloon80b', 4.4, 1.68, sal, (1.38, 1.96, 2.98, 3.46, 1.37), [.82, 3.45], 1.4, taper=.95)
car('saloon00', 4.5, 1.76, [(0, .74), (.14, .82), (1.25, .94), (3.55, .98), (3.75, .99), (4.40, .96), (4.5, .90)], (1.20, 2.0, 3.08, 3.70, 1.41), [.80, 3.52], 1.4, R=.32, taper=.86)
car('hatch', 3.7, 1.6, [(0, .74), (.10, .80), (.98, .93), (3.3, .97), (3.62, .96), (3.7, .92)], (.96, 1.54, 3.08, 3.52, 1.39), [.66, 3.08], 1.4, taper=.88)
def taxi(m, M_, P, k): m.box(mat('glow_taxi', 'glow_red') if 0 else M_, -.22, 1.92 - 2.3, 1.62, .22, 2.02 - 2.3, 1.74, (200 * k, 1 - 800 * k, 210 * k, 1 - 790 * k))
car('cab', 4.6, 1.76, [(0, .86), (.10, .92), (1.35, 1.0), (3.75, 1.02), (4.45, .98), (4.6, .90)], (1.34, 1.84, 3.66, 4.04, 1.62), [.80, 3.62], 1.72, taper=.90, extra=taxi)
# --- double-decker 9.6 x 2.5 x 4.3
m = Mesh('bus'); sd, en = mat('glow_bus_side', 'glow_bus_side'), mat('glow_bus_ends', 'glow_bus_ends'); W, L, H = 1.25, 9.6, 4.3; c = .16; q = lambda x0, y0, x1, y1: (x0 / 1024, 1 - y1 / 1024, x1 / 1024, 1 - y0 / 1024); e = lambda x0, y0, x1, y1: (x0 / 1024, 1 - y1 / 512, x1 / 1024, 1 - y0 / 512); z0, zt = .28, H - .14; Y = lambda z: 430 - z * 98
# nearside (left when facing forward) has the doors: nose is -Y, so the left side is +X
BW = (-L / 2 + 1.9, -L / 2 + 7.0); IN = W - .42; dk = (516 / 1024, 1 - 4 / 512)
for s_ in (1, -1):
    uvb = lambda y, z: ((c * 100 + ((y if s_ > 0 else -y) + L / 2 - c) / (L - 2 * c) * (960 - 2 * c * 100)) / 1024, 1 - ((0 if s_ > 0 else 434) + Y(z)) / 1024); bits = [[(-L / 2 + c, z0, W), (L / 2 - c, z0, W), (L / 2 - c, zt, W), (-L / 2 + c, zt, W)]]; rims = []
    for wy in BW:
        new = []
        for g in bits: o_, rim = outside(g, wy, .48, .55); new += o_; rims += [(wy, *r_) for r_ in rim]
        bits = new
    for g in bits: g = g if s_ > 0 else g[::-1]; m.poly(sd, [(s_ * W, y, z) for y, z, _ in g], [uvb(y, z) for y, z, _ in g])
    for wy, p0, p1 in rims:
        q_ = [(s_ * W, p0[0], p0[1]), (s_ * W, p1[0], p1[1]), (s_ * IN, p1[0], p1[1]), (s_ * IN, p0[0], p0[1])]; nrm = (Vector(q_[1]) - Vector(q_[0])).cross(Vector(q_[2]) - Vector(q_[0])); m.poly(en, q_ if nrm.dot(Vector((0, wy, .48)) - Vector((0, p0[0], p0[1]))) > 0 else q_[::-1], [dk] * 4)
    for wy in BW: g = [(s_ * IN, wy + .55, z0)] + [(s_ * IN, wy + .55 * math.cos(math.pi * i / 8), .48 + .55 * math.sin(math.pi * i / 8)) for i in range(9)] + [(s_ * IN, wy - .55, z0)]; m.poly(en, g if s_ > 0 else g[::-1], [dk] * len(g))
m.quad(en, (-W + c, -L / 2, z0), (W - c, -L / 2, z0), (W - c, -L / 2, zt), (-W + c, -L / 2, zt), e(12, Y(zt), 238, Y(z0))); m.quad(en, (W - c, L / 2, z0), (-W + c, L / 2, z0), (-W + c, L / 2, zt), (W - c, L / 2, zt), e(268, Y(zt), 494, Y(z0)))
red = e(740, 20, 760, 60)
for a, b in (((-W, -L / 2 + c), (-W + c, -L / 2)), ((W - c, -L / 2), (W, -L / 2 + c)), ((W, L / 2 - c), (W - c, L / 2)), ((-W + c, L / 2), (-W, L / 2 - c))): m.quad(en, (*a, z0), (*b, z0), (*b, zt), (*a, zt), red)
O = [(-W, -L / 2 + c), (-W + c, -L / 2), (W - c, -L / 2), (W, -L / 2 + c), (W, L / 2 - c), (W - c, L / 2), (-W + c, L / 2), (-W, L / 2 - c)]; I_ = [(x * .9, y * .975) for x, y in O]
for i in range(8): a, b = i, (i + 1) % 8; m.quad(en, (*O[a], zt), (*O[b], zt), (*I_[b], H), (*I_[a], H), red)
m.poly(en, [(*p, H) for p in I_], [(750 / 1024, .8)] * 8)
wheel('bus', en, .48, .3, lambda u, v: ((612 + 96 * u) / 1024, 1 - (100 + 96 * v) / 512), dk)
objs.append(m.build())
# --- moped, 1.76 m: an angular nineties scooter. Apron, square lamp in the handlebar cowl, body-coloured front mudguard round the wheel, long seat for two
m = Mesh('moped'); M_ = mat('moped', 'moped'); GL = mat('glow_moped', 'moped'); u = lambda x0, y0, x1, y1: (x0 / 512, 1 - y1 / 512, x1 / 512, 1 - y0 / 512); pn, ap, st, ch, lp, tl, pt, bd, bk_ = u(3, 3, 247, 247), u(258, 3, 382, 247), u(393, 3, 509, 117), u(393, 129, 509, 243), u(252, 258, 368, 348), u(378, 258, 504, 304), u(377, 313, 505, 371), u(253, 383, 367, 497), u(379, 383, 503, 497)
def tube(a, b, r, uvr, n=6):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); s_ = d.orthogonal().normalized(); t_ = d.cross(s_); p = lambda c, t: c + s_ * math.cos(t) * r + t_ * math.sin(t) * r
    for i in range(n): t0, t1 = [2 * math.pi * j / n for j in (i, i + 1)]; m.quad(M_, p(a, t0), p(a, t1), p(b, t1), p(b, t0), uvr)
def out(M, pts, r, mid, uvs=None):
    """a face turned so that it looks away from mid"""
    p = [Vector(q) for q in pts]; n = (p[2] - p[0]).cross(p[-1] - p[1] if len(p) > 3 else p[1] - p[0]); c = sum(p, Vector()) / len(p); f = n.dot(c - Vector(mid)) < 0
    w = uvs or [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])][:len(p)]; m.poly(M, [tuple(q) for q in (p[::-1] if f else p)], w[::-1] if f else w)
def shape(rings, uvr, ends=True, pick=None, plan=None):
    """skin over rings of points; plan(point) = place on the panel (0-1), or whole patch per face"""
    mids = [sum((Vector(p) for p in r), Vector()) / len(r) for r in rings]
    for (a, ma), (b, mb) in zip(zip(rings, mids), zip(rings[1:], mids[1:])):
        for i in range(len(a)):
            j = (i + 1) % len(a); q = [a[i], a[j], b[j], b[i]]; r = pick(i) if pick else uvr; out(M_, q, r, (ma + mb) / 2, [(r[0] + (r[2] - r[0]) * x, r[1] + (r[3] - r[1]) * y) for x, y in map(plan(i) if plan else (lambda p: (min(1, max(0, (p[1] + .9) / 1.8)), min(1, max(0, (p[2] - .2) / .9)))), q)])
    if ends:
        for r_, o in ((rings[0], mids[1]), (rings[-1], mids[-2])): c = uvr; out(M_, r_, c, o, [(c[0] + (c[2] - c[0]) * (.5 + p[0]), c[1] + (c[3] - c[1]) * min(1, max(0, p[2] - .1))) for p in r_])
wheel('moped', M_, .235, .1, lambda u_, v_: ((120 + 117 * u_) / 512, 1 - (376 + 117 * v_) / 512), (12 / 512, 1 - 264 / 512), 16, True)
AF, AR, RW = -.66, .58, .235
# apron, bottom to top: (z, half width, front, edge)
AP = [(.27, .10, -.355, -.33), (.36, .165, -.395, -.33), (.49, .205, -.455, -.345), (.64, .215, -.470, -.350), (.82, .190, -.445, -.345), (.95, .125, -.405, -.335), (.985, .085, -.385, -.33)]
sec = lambda z, w, f, e: [(-w, e, z), (-w * .52, f, z), (w * .52, f, z), (w, e, z), (w * .90, e + .035, z), (-w * .90, e + .035, z)]
front = lambda i: (lambda p: (.5 + p[0] / .44, (p[2] - .27) / .715)) if i < 3 else (lambda p: (.5 + p[0] / .5, (p[2] - .2) / .9)); shape([sec(*r) for r in AP], pn, pick=lambda i: ap if i < 3 else bk_, plan=front)
# mudguard: a ribbon round the front wheel with a nose, side cheeks down over the tyre
rib = []
for k_, dg in enumerate((-4, 14, 36, 60, 86, 112, 136, 156)): t = math.radians(dg); o = RW + (.030 if 0 < k_ < 7 else .022); n_ = RW - (.035 if 0 < k_ < 7 else .0); c_, s_ = -math.cos(t), math.sin(t); w = (.045, .064, .074, .078, .078, .076, .070, .060)[k_]; q = lambda x, r: (x, AF + c_ * r, RW + s_ * r); rib.append([q(-w - .006, n_), q(-w, o - .018), q(-w * .62, o), q(w * .62, o), q(w, o - .018), q(w + .006, n_)])
for a, b in zip(rib, rib[1:]):
    for i in range(5): f = [a[i], a[i + 1], b[i + 1], b[i]]; r = [(pn[0] + (pn[2] - pn[0]) * (.5 + p[0] * 2), pn[1] + (pn[3] - pn[1]) * min(1, max(0, .25 + p[2]))) for p in f]; out(M_, f, pn, (0, AF, RW), r); g = [Vector(p) - (Vector(p) - Vector((0 if 0 < i < 4 else p[0] * .5, AF, RW))).normalized() * .004 for p in f]; v = [Vector(p) for p in f]; nn = (v[2] - v[0]).cross(v[3] - v[1]); ff = nn.dot(sum(v, Vector()) / 4 - Vector((0, AF, RW))) > 0; w8 = [(bk_[0], bk_[1]), (bk_[2], bk_[1]), (bk_[2], bk_[3]), (bk_[0], bk_[3])]; m.poly(M_, [tuple(p) for p in (g[::-1] if ff else g)], w8)
[tube((s * .068, AF, RW), (s * .058, -.455, .515), .017, ch) for s in (-1, 1)]; [tube((s * .040, AF, RW), (s * .090, AF, RW), .024, bk_) for s in (-1, 1)]
# floor, engine, rear body, seat
box8 = lambda y, w, z0, z1, t=.80: [(w * t, y, z0), (-w * t, y, z0), (-w, y, (z0 + z1) / 2), (-w * t, y, z1), (w * t, y, z1), (w, y, (z0 + z1) / 2)]
shape([box8(-.345, .15, .245, .33), box8(-.10, .175, .235, .315), box8(.14, .175, .235, .315)], pn); m.quad(M_, (-.135, -.31, .3305), (.135, -.31, .3305), (.135, .06, .3175), (-.135, .06, .3175), bd); shape([box8(.16, .10, .16, .30), box8(.50, .115, .15, .36), box8(.66, .08, .18, .34)], bk_)
shape([box8(.03, .115, .27, .66), box8(.13, .180, .28, .725), box8(.34, .205, .345, .745), box8(.62, .185, .43, .765), box8(.86, .085, .57, .765)], pn)
shape([box8(-.01, .085, .69, .775, .75), box8(.08, .145, .705, .825), box8(.34, .155, .72, .835), box8(.40, .155, .73, .875), box8(.74, .140, .75, .890), box8(.88, .100, .765, .860)], st)
# handlebar cowl with the lamp, bars, grips, levers, clocks
shape([box8(-.505, .092, .925, 1.075, .92), box8(-.42, .135, .905, 1.105, .86), box8(-.33, .100, .935, 1.095, .84)], pn); shape([box8(-.512, .080, .938, 1.062, .97), box8(-.500, .080, .938, 1.062, .97)], bk_)
out(GL, [(-.070, -.5145, .948), (.070, -.5145, .948), (.070, -.5145, 1.052), (-.070, -.5145, 1.052)], lp, (0, 0, 1)); out(M_, [(-.06, -.352, 1.104), (.06, -.352, 1.104), (.055, -.40, 1.108), (-.055, -.40, 1.108)], bk_, (0, -.37, 0))
tube((-.31, -.345, 1.045), (.31, -.345, 1.045), .016, ch); [tube((s * .205, -.345, 1.045), (s * .335, -.335, 1.043), .021, st) for s in (-1, 1)]; [tube((s * .185, -.385, 1.045), (s * .325, -.395, 1.040), .008, ch, 4) for s in (-1, 1)]; [tube((s * .16, -.40, 1.0), (s * .205, -.40, 1.0), .022, u(262, 44, 274, 58)) for s in (-1, 1)]
# exhaust, tail lamp, plate on a flap, grab rail
tube((.135, .22, .235), (.150, .40, .255), .022, ch); tube((.150, .38, .255), (.160, .84, .330), .042, ch); out(GL, [(-.065, .872, .635), (.065, .872, .635), (.065, .868, .705), (-.065, .868, .705)], tl, (0, 0, .6)); shape([box8(.80, .045, .40, .60), box8(.875, .040, .39, .58)], bk_); out(M_, [(-.085, .885, .415), (.085, .885, .415), (.085, .880, .555), (-.085, .880, .555)], (pt[2], pt[1], pt[0], pt[3]), (0, 0, .5)); out(M_, [(-.085, .879, .415), (.085, .879, .415), (.085, .874, .555), (-.085, .874, .555)], bk_, (0, 1.5, .5))
[tube((s * .10, .70, .80), (s * .07, .93, .84), .010, ch, 4) for s in (-1, 1)]; tube((-.07, .93, .84), (.07, .93, .84), .010, ch, 4); tube((.0, .30, .20), (-.13, .36, .06), .012, bk_, 4)
objs.append(m.build())
# --- commuter train: driving end and a trailer, 20 m each, 2.8 wide, 3.6 high; runs along Y
for nm, end, tx_ in (('train_cab', 1, ''), ('train_mid', 0, ''), ('trainr_cab', 1, '_r'), ('trainr_mid', 0, '_r')):          # one livery for each way the train runs
    m = Mesh(nm); T_, fc = mat('glow_train' + tx_, 'glow_train' + tx_), mat('glow_train' + tx_ + '_face', 'glow_train' + tx_ + '_face'); W, L = 1.4, 19.8; h0, h1 = .5, 3.25; v = lambda z: z / 3.6
    m.quad(T_, (W, -L / 2, h0), (W, L / 2, h0), (W, L / 2, h1), (W, -L / 2, h1), (0, v(h0), 1, v(h1))); m.quad(T_, (-W, L / 2, h0), (-W, -L / 2, h0), (-W, -L / 2, h1), (-W, L / 2, h1), (0, v(h0), 1, v(h1))); rf = (.1, .93, .9, .98)
    for x0, z0_, x1, z1_ in ((W, h1, .9, 3.58), (.9, 3.58, -.9, 3.58), (-.9, 3.58, -W, h1)): m.quad(T_, (x0, -L / 2, z0_), (x0, L / 2, z0_), (x1, L / 2, z1_), (x1, -L / 2, z1_), rf)
    for y, s in ((-L / 2, 1), (L / 2, -1)): p = [(-W * s, y, h0), (W * s, y, h0), (W * s, y, h1), (.9 * s, y, 3.58), (-.9 * s, y, 3.58), (-W * s, y, h1)]; uvs = [(.5 + q_[0] * s / W / 2, v(q_[2])) if end and s > 0 else (.01, .02) for q_ in p]; m.poly(fc if end and s > 0 else T_, p, uvs)
    m.box(T_, -1.1, -L / 2 + .5, 0, 1.1, L / 2 - .5, h0, (.1, .01, .2, .03), skip='td'); objs.append(m.build())
for o in objs: o.hide_render = True
for o in objs: o.hide_render = False; bake([o], 24); o.hide_render = True
for i, o in enumerate(objs): o.hide_render = False
bpy.ops.file.make_paths_absolute(); os.makedirs(HERE + '/blend', exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=HERE + '/blend/shot_v.blend')
export(objs, os.path.normpath(HERE + '/../../assets/vehicles/vehicles.glb')); print('LAMP', [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in objs])
