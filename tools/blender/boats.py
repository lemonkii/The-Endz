"""The Thames fleet, each boat at its own origin: bow towards +X, water at z 0. Writes assets/river/boats.glb (used by The River and by London).
Run: blender -b --factory-startup --python boats.py [-- look out.png]"""
import sys, os, math, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; reset(); H_ = os.path.dirname(os.path.abspath(__file__)); U = json.load(open(H_ + '/tex/boats_uv.json')); B = mat('lit_boats', 'lit_boats'); F = mat('lit_belfast', 'lit_belfast'); objs = []; LAMPS = {}
sub = lambda r, a, b, c=0., d=1.: (r[0] + (r[2] - r[0]) * a, r[1] + (r[3] - r[1]) * c, r[0] + (r[2] - r[0]) * b, r[1] + (r[3] - r[1]) * d); flip = lambda r: (r[2], r[1], r[0], r[3])
def new(n): m = Mesh(n); objs.append(m); LAMPS[n] = []; return m
def side(m, x0, x1, hw, z0, z1, r, M=None, mirror=True, hw2=None, rake=0.):
    """both long sides of a cabin; hw2 = half width at the top. mirror: the picture's left edge is the bow on both sides"""
    M = M or B; h2 = hw if hw2 is None else hw2; R = flip(r) if mirror else r; k = rake / (x1 - x0); xt = x1 - rake
    if not rake: m.quad(M, (x0, -hw, z0), (x1, -hw, z0), (x1, -h2, z1), (x0, -h2, z1), R); m.quad(M, (x1, hw, z0), (x0, hw, z0), (x0, h2, z1), (x1, h2, z1), r); return
    m.quad(M, (x0, -hw, z0), (xt, -hw, z0), (xt, -h2, z1), (x0, -h2, z1), sub(R, 0, 1 - k)); m.poly(M, [(xt, -hw, z0), (x1, -hw, z0), (xt, -h2, z1)], [(R[0] + (R[2] - R[0]) * (1 - k), R[1]), (R[2], R[1]), (R[0] + (R[2] - R[0]) * (1 - k), R[3])])
    m.quad(M, (xt, hw, z0), (x0, hw, z0), (x0, h2, z1), (xt, h2, z1), sub(r, k, 1)); m.poly(M, [(x1, hw, z0), (xt, hw, z0), (xt, h2, z1)], [(r[0], r[1]), (r[0] + (r[2] - r[0]) * k, r[1]), (r[0] + (r[2] - r[0]) * k, r[3])])
def ends(m, x0, x1, hw, z0, z1, r, r2=None, M=None, rake=0., rake2=0., hw2=None):
    M = M or B; h2 = hw if hw2 is None else hw2; m.quad(M, (x1, -hw, z0), (x1, hw, z0), (x1 - rake, h2, z1), (x1 - rake, -h2, z1), r); m.quad(M, (x0, hw, z0), (x0, -hw, z0), (x0 + rake2, -h2, z1), (x0 + rake2, h2, z1), r2 or r)
def slab(m, x0, x1, hw, z, t, top, edge, M=None): m.box(M or B, x0, -hw, z, x1, hw, z + t, edge, edge, top, bottom=edge)
def bx(m, x, y, z, l, w, h, r, top=None, M=None, sd=None, skip='d'): m.box(M or B, x - l / 2, y - w / 2, z, x + l / 2, y + w / 2, z + h, r, sd or r, top or r, skip=skip, back=r)
def rod(m, a, b, t, r, M=None):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); s = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized() * t / 2; u = s.cross(d).normalized() * t / 2
    for p, q in ((s + u, s - u), (s - u, -s - u), (-s - u, -s + u), (-s + u, s + u)): m.quad(M or B, a + p, a + q, b + q, b + p, r)
def drum(m, x, y, z, r0, r1, h, r, cap=None, n=8, M=None, sx=1.):
    P = [(math.cos(2 * math.pi * i / n) * sx, math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    for i in range(n): (a, b), (c, d) = P[i], P[i + 1]; m.quad(M or B, (x + a * r0, y + b * r0, z), (x + c * r0, y + d * r0, z), (x + c * r1, y + d * r1, z + h), (x + a * r1, y + b * r1, z + h), sub(r, i / n, (i + 1) / n))
    if cap: c_ = cap; m.poly(M or B, [(x + a * r1, y + b * r1, z + h) for a, b in P[:-1]], [((c_[0] + c_[2]) / 2 + a / sx * (c_[2] - c_[0]) * .45, (c_[1] + c_[3]) / 2 + b * (c_[3] - c_[1]) * .45) for a, b in P[:-1]])
def tyre(m, x, y, z, s, r=.30):
    """tyre hung over the side as a fender: an eight-sided ring, s = which side"""
    for i in range(8):
        a, b = [math.pi * 2 * k / 8 for k in (i, i + 1)]; q = lambda t, R, o: (x + math.cos(t) * R, y + s * o, z + math.sin(t) * R); f = [q(a, r * .5, .17), q(a, r, .13), q(b, r, .13), q(b, r * .5, .17)]; e = [q(a, r, 0), q(b, r, 0), q(b, r, .13), q(a, r, .13)]
        for k in (f, e): m.quad(B, *(k if s < 0 else k[::-1]), U['tyre'])
def rail(m, pts, h, r, n=2, t=.035, step=1.6, M=None):
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); L = (b - a).length; k = max(1, round(L / step))
        for i in range(k + (b == Vector(pts[-1]))): p = a.lerp(b, i / k); rod(m, p, p + Vector((0, 0, h)), t, r, M)
        for j in range(n): o = Vector((0, 0, h * (j + 1) / n)); rod(m, a + o, b + o, t, r, M)
class Hull:
    """lofted from a deck outline: full amidships, pointed at the bow, rounded at the stern, the sheer rising to both ends"""
    def __init__(s, m, r, L, W, D, bow=.5, stern=.12, sw=.72, full=.62, rake=.9, tuck=.80, bul=.35, deck=None, n=14, z0=-.45, M=None, pw=1.7, rim=None, aft=.35):
        s.L, s.W, s.D, s.tk, s.z0 = L, W, D, tuck, z0; s.f = lambda t: (sw + (1 - sw) * math.sin(min(1, t / .22) * math.pi / 2)) if t < .22 else 1. if t < full else max(0., 1 - ((t - full) / (1 - full)) ** pw)
        s.sh = lambda t: D + bow * max(0, (t - .45) / .55) ** 2 + stern * max(0, (.4 - t) / .4) ** 2; T = [i / n * full for i in range(n // 2)] + [full + (1 - full) * (i / (n - n // 2)) ** .85 for i in range(n - n // 2 + 1)]; s.T = T; M = M or B
        xt = lambda t: -L / 2 + L * t; xb = lambda t: -L / 2 + aft + (L - rake - aft) * t; s.xt = xt
        for t0, t1 in zip(T, T[1:]):
            a, b = [(xb(t), s.f(t) * W / 2 * tuck, z0) for t in (t0, t1)]; c, d = [(xt(t), s.f(t) * W / 2, s.sh(t)) for t in (t0, t1)]; u0, u1 = t0, t1
            m.quad(M, (a[0], -a[1], a[2]), (b[0], -b[1], b[2]), (d[0], -d[1], d[2]), (c[0], -c[1], c[2]), sub(r, u0, u1)); m.quad(M, b, a, c, d, sub(r, 1 - u1, 1 - u0))
            z = lambda t: s.sh(t) - bul; e, g = (c[0], c[1] * .985, z(t0)), (d[0] if t1 < 1 else d[0] - .12, d[1] * .985, z(t1)); m.quad(M, (e[0], -e[1], e[2]), (g[0], -g[1], g[2]), g, e, deck or U['deck'])
            if rim: w = .10; m.quad(M, (c[0], -c[1] - .02, c[2]), (d[0], -d[1] - .02, d[2]), (d[0], -max(0, d[1] - w), d[2] + .02), (c[0], -max(0, c[1] - w), c[2] + .02), rim); m.quad(M, (d[0], d[1] + .02, d[2]), (c[0], c[1] + .02, c[2]), (c[0], max(0, c[1] - w), c[2] + .02), (d[0], max(0, d[1] - w), d[2] + .02), rim)
        a, c = (xb(0), s.f(0) * W / 2 * tuck), (xt(0), s.f(0) * W / 2); m.quad(M, (a[0], a[1], z0), (a[0], -a[1], z0), (c[0], -c[1], s.sh(0)), (c[0], c[1], s.sh(0)), sub(r, .3, .6))
    def at(s, x): t = (x + s.L / 2) / s.L; return s.f(t) * s.W / 2, s.sh(t)
def names(m, h, x, l, r, z, d=.05, n=9):
    for k in range(n):                                       # follows the curve and the flare of the hull
        a, b = x - l / 2 + l * k / n, x - l / 2 + l * (k + 1) / n; q = lambda x_, z_: h.at(x_)[0] * (1 - (1 - h.tk) * (h.at(x_)[1] - z_) / (h.at(x_)[1] - h.z0)) + d; H = l * .14
        m.quad(B, (a, -q(a, z), z), (b, -q(b, z), z), (b, -q(b, z + H), z + H), (a, -q(a, z + H), z + H), sub(r, k / n, (k + 1) / n)); m.quad(B, (b, q(b, z), z), (a, q(a, z), z), (a, q(a, z + H), z + H), (b, q(b, z + H), z + H), sub(r, 1 - (k + 1) / n, 1 - k / n))
def navs(m, n, x, y, z, mast): bx(m, x, -y, z, .18, .12, .16, U['Lgreen']); bx(m, x, y, z, .18, .12, .16, U['Lred']); bx(m, *mast, .14, .14, .18, U['Lwhite']); LAMPS[n] += [[x, z + .08, y + .05, 'g'], [x, z + .08, -y - .05, 'r'], [mast[0], mast[2] + .1, -mast[1], 'w']]     # game axes: x, up, -y
# ================================================================ the cabin boat of the video
m = new('boat'); h = Hull(m, U['hullQ'], 9.4, 2.8, .82, .42, .16, bul=.22, deck=U['planks'], rim=U['brown'], rake=.8, full=.70, pw=2.2); names(m, h, 3.0, 1.3, U['nmQ'], .62)
C0, C1 = -2.9, 2.35; side(m, C0, C1, 1.12, .60, 1.98, U['cabS'], hw2=1.04, rake=.14); ends(m, C0, C1, 1.12, .60, 1.98, U['cabE'], sub(U['cabS'], .67, .77), rake=.14, hw2=1.04); slab(m, C0 - .7, C1 + .06, 1.2, 1.98, .08, U['black'], U['brown'])
drum(m, 1.2, .5, 2.06, .10, .09, .42, U['black'], U['black'], 6); bx(m, -.6, 0, 2.06, 1.3, .7, .16, U['tarp']); bx(m, -1.9, -.4, 2.06, .5, .5, .22, U['brown'], U['herbs']); [rod(m, (C0 - .60, s * 1.1, .7), (C0 - .62, s * 1.1, 1.98), .06, U['brown']) for s in (-1, 1)]
rail(m, [(-4.5, -.9, .66), (-3.35, -1.28, .62)], .62, U['galv']); rail(m, [(-4.5, .9, .66), (-3.35, 1.28, .62)], .62, U['galv']); rail(m, [(-4.5, -.9, .66), (-4.5, .9, .66)], .62, U['galv']); bx(m, -4.0, 0, .62, .5, 1.3, .38, U['brown'], U['orange']); rod(m, (4.35, 0, .9), (4.35, 0, 1.75), .05, U['galv']); drum(m, 3.7, 0, .84, .16, .14, .18, U['rope'], U['rope'], 6)
for x in (-1.9, .3, 2.2): [tyre(m, x, s * h.at(x)[0], .55, s, .24) for s in (-1, 1)]
rod(m, (.2, 0, 2.05), (.2, 0, 3.2), .05, U['galv']); navs(m, 'boat', 2.0, 1.12, 1.72, (.2, 0, 3.2)); LAMPS['boat'] += [[-3.0, 1.75, 0, 'a']]; bx(m, C0 - .2, 0, 1.84, .3, .12, .10, U['Lwarm'])
# ================================================================ river bus: two hulls, long lit saloon
m = new('riverbus')
for s in (-1, 1):
    k = Mesh('t'); k.at(0, s * 2.35); h = Hull(k, U['hullC'], 25, 2.5, 1.25, .5, .05, sw=.9, full=.55, rake=1.6, bul=.02, z0=-.5, aft=.2, pw=1.35); i0 = len(m.v); m.v += k.v; m.f += [[i + i0 for i in f] for f in k.f]; m.uv += k.uv; m.mats = m.mats or k.mats; m.mi += [m.mats.index(k.mats[i]) for i in k.mi]
h.at_ = 1; bx(m, -.8, 0, .55, 22, 3.4, .68, U['navy'], skip=''); slab(m, -12.2, 10.6, 3.42, 1.23, .14, U['deck'], U['white'])
for s in (-1, 1): y = s * 3.62; q = [(6.0, y, .56), (9.8, y - s * .28, .60), (9.8, y - s * .28, 1.12), (6.0, y, 1.09)]; m.quad(B, *(q if s < 0 else (q[1], q[0], q[3], q[2])), U['nmC'])
side(m, -8.2, 8.0, 3.12, 1.37, 3.5, U['busS'], hw2=2.98); m.quad(B, (8.0, -3.12, 1.37), (10.0, -1.7, 1.37), (8.9, -1.6, 3.5), (8.0, -2.98, 3.5), sub(U['busE'], 0, .3)); m.quad(B, (10.0, -1.7, 1.37), (10.0, 1.7, 1.37), (8.9, 1.6, 3.5), (8.9, -1.6, 3.5), U['busE']); m.quad(B, (10.0, 1.7, 1.37), (8.0, 3.12, 1.37), (8.0, 2.98, 3.5), (8.9, 1.6, 3.5), sub(U['busE'], .7, 1)); m.quad(B, (-8.2, 3.12, 1.37), (-8.2, -3.12, 1.37), (-8.2, -2.98, 3.5), (-8.2, 2.98, 3.5), U['busE'])
m.poly(B, [(-11.6, -3.0, 3.52), (8.0, -3.06, 3.52), (9.05, -1.66, 3.52), (9.05, 1.66, 3.52), (8.0, 3.06, 3.52), (-11.6, 3.0, 3.52)], [((U['white'][0] + U['white'][2]) / 2 + a * .02, (U['white'][1] + U['white'][3]) / 2 + b * .02) for a, b in ((-1, -1), (.8, -1), (1, -.5), (1, .5), (.8, 1), (-1, 1))]); [m.quad(B, *q, U['white']) for q in (((-11.6, -3.0, 3.36), (-8.2, -3.0, 3.36), (-8.2, -3.0, 3.52), (-11.6, -3.0, 3.52)), ((-8.2, 3.0, 3.36), (-11.6, 3.0, 3.36), (-11.6, 3.0, 3.52), (-8.2, 3.0, 3.52)), ((-11.6, 3.0, 3.36), (-11.6, -3.0, 3.36), (-11.6, -3.0, 3.52), (-11.6, 3.0, 3.52)), ((-11.6, 3.0, 3.36), (-8.2, 3.0, 3.36), (-8.2, -3.0, 3.36), (-11.6, -3.0, 3.36)))]
[rod(m, (-11.3, s * 2.8, 1.37), (-11.3, s * 2.8, 3.4), .09, U['white']) for s in (-1, 1)]; W0, W1 = 2.6, 6.2; side(m, W0, W1, 1.7, 3.52, 5.3, U['wheel'], hw2=1.5, rake=.55); ends(m, W0, W1, 1.7, 3.52, 5.3, U['wheel'], U['white'], rake=.55, hw2=1.5); slab(m, W0 - .25, W1 - .25, 1.66, 5.3, .1, U['white'], U['navy']); bx(m, W0 - .5, 0, 3.6, .1, 3.0, .85, U['navy'], sd=U['dest'])
rod(m, (3.2, 0, 5.4), (3.0, 0, 7.4), .10, U['white']); rod(m, (3.1, -.8, 6.4), (3.1, .8, 6.4), .07, U['white']); bx(m, 3.4, 0, 5.9, .16, 1.3, .16, U['white']); [bx(m, -5 + i * 2.6, 1.6, 3.52, 1.5, .8, .28, U['orange']) for i in range(2)]; [drum(m, x, -1.6, 3.52, .34, .34, .5, U['galv'], U['iron'], 7) for x in (-6, -4.6)]
rail(m, [(-8.4, -3.3, 1.37), (-12.1, -3.3, 1.37), (-12.1, 3.3, 1.37), (-8.4, 3.3, 1.37)], 1.05, U['white'], 3, .045, 1.5); rail(m, [(8.2, -3.3, 1.37), (10.4, -2.6, 1.37), (10.4, 2.6, 1.37), (8.2, 3.3, 1.37)], .95, U['white'], 2, .045, 1.5); [bx(m, -10.6 + i * 1.2, s * 1.7, 1.37, .5, 2.0, .45, U['navy']) for i in range(2) for s in (-1, 1)]
navs(m, 'riverbus', 5.0, 1.72, 4.9, (3.0, 0, 7.4)); bx(m, -9.8, 0, 3.28, .8, .18, .07, U['Lwarm'], skip=''); LAMPS['riverbus'] += [[-9.8, 3.1, 0, 'a'], [9.6, 2.4, 0, 'p']]
# ================================================================ tug
m = new('tug'); h = Hull(m, U['hullT'], 16, 5.0, 1.55, 1.15, .12, sw=.70, full=.52, rake=1.3, bul=.55, rim=U['cream'], tuck=.84, n=16); names(m, h, 4.3, 2.4, U['nmT'], 1.28)
side(m, -2.6, 3.4, 1.55, 1.0, 3.15, U['tugH'], mirror=False); ends(m, -2.6, 3.4, 1.55, 1.0, 3.15, sub(U['tugH'], .02, .42), sub(U['tugH'], .44, .62)); slab(m, -2.9, 3.7, 1.75, 3.15, .1, U['deck'], U['brown']); side(m, .9, 3.2, 1.25, 3.25, 5.3, U['tugW'], hw2=1.2); ends(m, .9, 3.2, 1.25, 3.25, 5.3, U['tugW'], U['brown'], hw2=1.2, rake=-.12); slab(m, .55, 3.65, 1.42, 5.3, .1, U['cream'], U['brown'])
drum(m, -1.0, 0, 3.25, .62, .54, 2.3, U['funnel'], U['black'], 10, sx=1.2); rod(m, (.5, 0, 3.2), (.3, 0, 8.2), .12, U['cream']); rod(m, (.38, -.9, 6.6), (.38, .9, 6.6), .06, U['cream']); rail(m, [(.8, -1.65, 3.25), (-2.75, -1.65, 3.25), (-2.75, 1.65, 3.25), (.8, 1.65, 3.25)], .85, U['cream'], 2, .04, 1.3); bx(m, -2.0, .9, 3.25, 1.1, .55, .4, U['orange'], U['tarp'])
rod(m, (-4.2, -1.9, 1.95), (-4.2, 1.9, 1.95), .14, U['iron']); [rod(m, (-4.2, s * 1.9, 1.0), (-4.2, s * 1.9, 1.95), .14, U['iron']) for s in (-1, 1)]; drum(m, -3.6, 0, 1.0, .22, .26, .75, U['iron'], U['iron'], 7); drum(m, -6.2, 0, 1.1, .5, .45, .3, U['rope'], U['rope'], 8); drum(m, 5.4, 0, 1.5, .24, .24, .55, U['iron'], U['iron'], 7)
for x in (-6.4, -4.8, -3.2, -1.6, 0, 1.6, 3.2, 4.8): [tyre(m, x, s * h.at(x)[0], h.at(x)[1] - .55, s, .36) for s in (-1, 1)]
for a in (-50, -20, 20, 50): x = 7.6 - abs(a) * .012; y = math.sin(math.radians(a)) * 1.2; bx(m, x + .05, y, 1.5, .34, .5, .75, U['tyre'], skip='')
navs(m, 'tug', 2.6, 1.32, 4.95, (.3, 0, 8.2)); bx(m, .28, 0, 7.3, .14, .14, .18, U['Lwhite']); bx(m, .8, 0, 5.05, .12, .3, .12, U['Lwarm']); LAMPS['tug'] += [[.28, 7.4, 0, 'w'], [-3.2, 2.9, 0, 'a']]; bx(m, -2.75, 0, 2.85, .14, .3, .14, U['Lwarm'])
# ================================================================ lighters full of bins, towed astern
for n, X in (('bargeA', 'YGYGY'), ('bargeB', 'GYG')):
    m = new(n); L, W, D = 24, 6.4, 1.5; r = U['hullB']; S = 3.0
    for s in (-1, 1):
        y = s * W / 2; q = lambda *p: m.quad(B, *(p if s < 0 else (p[1], p[0], p[3], p[2])), sub(r, 0, .8)); q((-L / 2 + S, y, -.4), (L / 2 - S, y, -.4), (L / 2 - S, y, D), (-L / 2 + S, y, D))
        for e in (-1, 1): a, b, c, d = (e * (L / 2 - S), y, -.4), (e * (L / 2 - .5), y, .5), (e * L / 2, y, D), (e * (L / 2 - S), y, D); p = (a, b, c, d); m.quad(B, *(p if (s < 0) == (e > 0) else p[::-1]), sub(r, .8, 1) if (s < 0) == (e > 0) else (r[0], r[3], r[0] + (r[2] - r[0]) * .2, r[1]))
        [tyre(m, x, y, 1.0, s, .36) for x in (-7, 0, 7)]
    for e in (-1, 1): p = ((e * (L / 2 - S), -W / 2, -.4), (e * (L / 2 - S), W / 2, -.4), (e * (L / 2 - .5), W / 2, .5), (e * (L / 2 - .5), -W / 2, .5)); m.quad(B, *(p if e > 0 else p[::-1]), sub(r, 0, .5)); p = ((e * (L / 2 - .5), -W / 2, .5), (e * (L / 2 - .5), W / 2, .5), (e * L / 2, W / 2, D), (e * L / 2, -W / 2, D)); m.quad(B, *(p if e > 0 else (p[1], p[0], p[3], p[2])), sub(r, .2, .7))
    m.quad(B, (-L / 2, -W / 2, D), (L / 2, -W / 2, D), (L / 2, W / 2, D), (-L / 2, W / 2, D), U['deck'], cut=8); [bx(m, 0, s * (W / 2 - .35), D, L - 3, .16, .42, U['iron']) for s in (-1, 1)]; [bx(m, e * (L / 2 - 1.5), 0, D, .16, W - .7, .42, U['iron']) for e in (-1, 1)]; [drum(m, e * (L / 2 - .8), s * 2.2, D, .16, .2, .5, U['iron'], U['iron'], 6) for e in (-1, 1) for s in (-1, 1)]
    w = 20 / len(X)
    for i, c in enumerate(X):
        x = -10 + w * (i + .5); R = U['box' + c]
        for s in (-1, 1): bx(m, x, s * 1.28, D, w - .25, 2.44, 2.5, R, U['tarp'] if (i + s) % 3 == 0 else U['iron'], sd=sub(R, 0, .15))
        if len(X) == 3 and i == 1: bx(m, x, 0, D + 2.5, w - .3, 2.44, 2.5, U['boxG'], U['iron'], sd=sub(U['boxG'], 0, .15))
    rod(m, (11.2, 0, D), (11.2, 0, D + 1.6), .06, U['galv']); bx(m, 11.2, 0, D + 1.6, .14, .14, .18, U['Lwhite']); LAMPS[n] += [[11.2, D + 1.7, 0, 'w']]
# ================================================================ narrowboats
for n, r, tp in (('narrowA', 'nbA', 0), ('narrowB', 'nbB', 1)):
    m = new(n); h = Hull(m, U['hullN'], 17, 2.1, .72, .34, .1, sw=.8, full=.86, rake=.5, bul=.16, deck=U['deck'], rim=U['red'] if tp else U['cream'], pw=1.5, aft=.2, tuck=.92)
    side(m, -5.9, 5.9, .92, .58, 1.92, U[r], mirror=False, hw2=.80); ends(m, -5.9, 5.9, .92, .58, 1.92, U['nbE'], hw2=.80); slab(m, -6.2, 6.0, .84, 1.92, .06, U['navy'] if tp else U['red'], U['cream'])
    drum(m, 3.2, .35, 1.98, .11, .11, .5, U['black'], U['black'], 7); drum(m, 3.2, .35, 2.4, .15, .15, .07, U['cream'], U['cream'], 7); [bx(m, x, 0, 1.98, .9, .42, .24, U['brown'], U['herbs']) for x in (-4.8, .4, 1.6)]; bx(m, -2.3, .1, 1.98, 1.7, 1.0, .34, U['logs'], U['logs']); bx(m, -.6, -.2, 1.98, .9, .7, .12, U['tarp']) if tp else rod(m, (-3.6, -.55, 2.08), (2.6, -.55, 2.12), .06, U['orange'])
    rod(m, (-7.4, 0, .7), (-6.6, 0, 1.6), .06, U['brown']); drum(m, -7.7, 0, .68, .12, .1, .5, U['red'], U['cream'], 6); drum(m, 6.7, 0, .74, .3, .26, .22, U['rope'], U['rope'], 7); bx(m, 6.4, .5, .7, .4, .4, .5, U['orange'])
    [tyre(m, x, s * h.at(x)[0], .45, s, .2) for x in (-4, 0, 4) for s in (-1, 1)]; bx(m, 5.98, 0, 1.75, .10, .16, .12, U['Lwarm']); LAMPS[n] += [[6.1, 1.8, 0, 'a']]
# ================================================================ a Dutch barge somebody lives on
m = new('houseboat'); h = Hull(m, U['hullD'], 22, 4.9, 1.35, .75, .5, sw=.62, full=.78, rake=.7, bul=.4, rim=U['cream'], pw=2.2, n=16); names(m, h, 7.2, 2.2, U['nmD'], 1.12)
side(m, -2.6, 6.2, 1.8, .95, 2.5, U['dbS'], mirror=False, hw2=1.72); ends(m, -2.6, 6.2, 1.8, .95, 2.5, sub(U['dbS'], .0, .3), hw2=1.72); slab(m, -2.9, 6.5, 1.9, 2.5, .1, U['deck'], U['red']); side(m, -6.4, -2.9, 1.5, .95, 3.3, U['dbW'], hw2=1.45); ends(m, -6.4, -2.9, 1.5, .95, 3.3, U['dbW'], hw2=1.45); slab(m, -6.7, -2.6, 1.68, 3.3, .1, U['cream'], U['brown'])
[bx(m, x, s * 1.35, 2.6, 1.1, .4, .3, U['brown'], U['herbs']) for x in (-1.6, .6, 4.8) for s in (-1, 1)]; drum(m, 2.4, -.6, 2.6, .12, .12, .8, U['black'], U['black'], 7); bx(m, 3.2, .3, 2.6, .5, .5, .45, U['tarp']); [bx(m, 2.0 + i * .8, .3, 2.6, .45, .45, .42, U['orange']) for i in range(1)]; rod(m, (8.0, 0, 1.2), (8.0, 0, 7.6), .16, U['brown']); rod(m, (8.0, 0, 2.2), (.2, 0, 2.95), .11, U['brown']); rod(m, (8, 0, 7.4), (10.6, 0, 2.0), .03, U['rope']); rod(m, (8, 0, 7.4), (-4.6, 0, 3.4), .03, U['rope'])
for i in range(1, 14): t = i / 14; p = (8 - 12.6 * t, 0, 7.4 - 4.0 * t - .7 * math.sin(math.pi * t) - .1); bx(m, *p, .10, .10, .13, U['Lwarm'], skip='')
LAMPS['houseboat'] += [[3.4, 5.4, 0, 'a'], [-1.2, 4.0, 0, 'a']]; [tyre(m, x, s * h.at(x)[0], .8, s, .32) for x in (-7, -2, 3) for s in (-1, 1)]; rail(m, [(-10.4, -1.5, 1.4), (-10.8, 0, 1.45), (-10.4, 1.5, 1.4)], .8, U['cream']); bx(m, -8.6, .2, 1.05, 1.0, 1.0, .7, U['planks']); [bx(m, -8.6 + o, .2 + q, 1.05, .4, .4, .45, U['brown']) for o, q in ((0, .9), (0, -.9))]
# ================================================================ harbour launch
m = new('launch'); h = Hull(m, U['hullC'], 9.0, 2.9, .95, .55, .02, sw=.86, full=.60, rake=1.2, bul=.12, rim=U['tyre'], pw=2.); side(m, -1.8, 1.7, 1.08, .80, 2.35, U['lnS'], mirror=False, hw2=.96, rake=.7); ends(m, -1.8, 1.7, 1.08, .80, 2.35, U['wheel'], U['white'], rake=.7, hw2=.96); slab(m, -2.3, 1.15, 1.06, 2.35, .08, U['white'], U['navy'])
rod(m, (-1.2, 0, 2.4), (-1.4, 0, 3.7), .07, U['white']); bx(m, -1.0, 0, 3.0, .12, .8, .12, U['white']); bx(m, -.3, 0, 2.43, .22, .7, .14, U['Lblue']); bx(m, -4.0, 0, .75, .7, 1.2, .85, U['black']); rail(m, [(1.8, -1.15, .95), (3.5, -.6, 1.2), (3.5, .6, 1.2), (1.8, 1.15, .95)], .55, U['galv'], 1); bx(m, -2.9, .7, .85, .6, .6, .35, U['orange']); navs(m, 'launch', .6, 1.05, 2.05, (-1.4, 0, 3.7)); LAMPS['launch'] += [[-.3, 2.55, 0, 'b']]
# ================================================================ mooring: a pontoon on two piles, 14 m long, and a buoy
m = new('pontoon'); m.box(B, -7, -1.2, -.4, 7, 1.2, .5, U['hullN'], sub(U['hullN'], 0, .2), U['planks'], cut=0, bottom=U['black']); [m.quad(B, (-7 + i * 2, -1.2, .51), (-5 + i * 2, -1.2, .51), (-5 + i * 2, 1.2, .51), (-7 + i * 2, 1.2, .51), U['planks']) for i in range(7)]
for x in (-6, 6): drum(m, x, -1.5, -2, .22, .22, 5.6, U['iron'], U['white'], 8); bx(m, x, -1.3, .5, .7, .5, .12, U['galv'])
[bx(m, x, -.9, .5, .16, .16, .9, U['white']) for x in (-3, 3)]; [bx(m, x, -.9, 1.4, .18, .18, .16, U['Lwarm']) for x in (-3, 3)]; LAMPS['pontoon'] += [[-3, 1.5, .9, 'a'], [3, 1.5, .9, 'a']]; [drum(m, x, .95, .5, .1, .14, .3, U['iron'], U['iron'], 6) for x in (-5, 0, 5)]
m = new('buoy'); drum(m, 0, 0, -.3, .9, 1.0, .9, U['orange'], U['orange'], 10); drum(m, 0, 0, .6, .14, .1, .5, U['iron'], U['iron'], 6)
# ================================================================ HMS Belfast, 187 m
m = new('belfast'); bf = lambda k: U['bf' + k]; h = Hull(m, bf('H'), 187, 19.3, 6.2, 3.0, .1, sw=.42, full=.60, rake=7, bul=0, deck=bf('D'), n=26, z0=-1, M=F, tuck=.86, pw=1.9, aft=3); Z = lambda x: h.at(x)[1]
def tier(x0, x1, hw, z0, z1, r=None, e=None, top='D', taper=0): r = r or bf('S'); L = (x1 - x0) / 44; side(m, x0, x1, hw, z0, z1, sub(r, 0, min(1, L)), F, hw2=hw - taper); ends(m, x0, x1, hw, z0, z1, e or sub(r, 0, min(1, hw / 22)), M=F, hw2=hw - taper); m.quad(F, (x0, -hw + taper, z1), (x1, -hw + taper, z1), (x1, hw - taper, z1), (x0, hw - taper, z1), bf(top), cut=16)
tier(-30, 43, 8.2, 5.9, 8.9); tier(18, 40, 6.0, 8.9, 12.0); tier(20, 36, 5.0, 12.0, 15.0, bf('S')); tier(22, 34, 5.6, 15.0, 17.8, bf('B'), bf('B')); tier(24, 31, 2.6, 17.8, 20.2, bf('S')); tier(-28, -12, 5.4, 8.9, 11.8); tier(-26, -17, 3.4, 11.8, 14.4); tier(-2, 14, 5.0, 8.9, 11.4)
for x in (11, -15.5): drum(m, x, 0, 11.4, 3.3, 3.0, 10.2, bf('L'), bf('K'), 12, F, 1.35); drum(m, x, 0, 21.6, 3.15, 3.15, .7, bf('K'), bf('K'), 12, F, 1.35); drum(m, x, 0, 16.0, 3.3, 3.25, .4, bf('G'), None, 12, F, 1.35)
def turret(x, z, d, el=5, rr=5.0):
    drum(m, x, 0, z - 3.2, 3.6, 3.6, 3.4, bf('L'), None, 12, F); P = [(-4.4, 3.4), (-3.2, 4.1), (2.6, 3.9), (4.6, 2.4)]; X = lambda a: x + a * d; q = lambda *p: m.quad(F, *(p if d > 0 else p[::-1]), sub(bf('S'), .02, .10, .6, .95) if d > 0 else sub(bf('S'), .02, .10, .6, .95)); zt = z + 2.7
    for (a, b), (c, e) in zip(P, P[1:]): q((X(a), -b, z), (X(c), -e, z), (X(c), -e * .94, zt - (.7 if c > 4 else 0)), (X(a), -b * .94, zt)); q((X(c), e, z), (X(a), b, z), (X(a), b * .94, zt), (X(c), e * .94, zt - (.7 if c > 4 else 0)))
    q((X(4.6), -2.4, z), (X(4.6), 2.4, z), (X(4.6), 2.26, zt - .7), (X(4.6), -2.26, zt - .7)); q((X(-4.4), 3.4, z), (X(-4.4), -3.4, z), (X(-4.4), -3.2, zt), (X(-4.4), 3.2, zt)); pts = [(X(a), -b * .94, zt - (.7 if a > 4 else 0)) for a, b in P] + [(X(a), b * .94, zt - (.7 if a > 4 else 0)) for a, b in P[::-1]]; g = bf('L'); m.poly(F, pts if d > 0 else pts[::-1], [((g[0] + g[2]) / 2 + (p[0] - x) * .004, (g[1] + g[3]) / 2 + p[1] * .02) for p in (pts if d > 0 else pts[::-1])])
    e = math.radians(el); [rod(m, (X(4.3), y, z + 1.25), (X(4.3 + 7.4 * math.cos(e)), y, z + 1.25 + 7.4 * math.sin(e)), .42, bf('G'), F) for y in (-1.5, 0, 1.5)]
turret(62, Z(62) + .15, 1, 8); turret(50.5, Z(50) + 3.3, 1, 8); turret(-41, Z(-41) + 3.3, -1); turret(-54, Z(-54) + .15, -1); drum(m, 50.5, 0, Z(50) - .2, 4.4, 4.4, 3.4, bf('L'), None, 12, F); drum(m, -41, 0, Z(-41) - .2, 4.4, 4.4, 3.4, bf('L'), None, 12, F)
for x, zt, zb in ((18.5, 41, 12), (-10.5, 38, 11.8)):                                                   # tripod masts with yards and radar
    top = Vector((x, 0, zt)); rod(m, (x, 0, zb), top, .62, bf('L'), F); mid_ = Vector((x, 0, zb + (zt - zb) * .66)); [rod(m, (x - 5.5, s * 3.0, zb - 1), mid_, .42, bf('L'), F) for s in (-1, 1)]; [rod(m, (x, -w, z), (x, w, z), .22, bf('L'), F) for w, z in ((6.5, zt - 9), (4, zt - 4))]; m.box(F, x - 1.1, -1.1, zt - 13.4, x + 1.1, 1.1, zt - 12, bf('L')); m.box(F, x - .3, -2.0, zt - 2.6, x + .3, 2.0, zt - 1.4, bf('K')); LAMPS['belfast'].append([x, zt + .3, 0, 'r'])
for x in (37, 5, -5): [(drum(m, x, s * 6.6, 8.9, 1.5, 1.5, .5, bf('L'), bf('L'), 8, F), m.box(F, x - 1.5, s * 6.6 - 1.3, 9.4, x + 1.1, s * 6.6 + 1.3, 11.2, bf('L')), [rod(m, (x + 1, s * 6.6 + o, 10.4), (x + 4.6, s * 6.6 + o, 11.6), .22, bf('G'), F) for o in (-.45, .45)]) for s in (-1, 1)]
for x in (-21, -24.6): [(m.box(F, x - 1.4, s * 7.4 - .8, 9.3, x + 1.4, s * 7.4 + .8, 10.4, bf('D'), bf('D'), bf('L')), rod(m, (x, s * 7.9, 8.9), (x, s * 8.4, 12), .18, bf('L'), F)) for s in (-1, 1)]
R0 = lambda x, k=.96: (x, h.at(x)[0] * k, Z(x))
for a, b in ((44, 90), (-90, -31)):
    X = [a + (b - a) * i / 6 for i in range(7)]; [rail(m, [(R0(x)[0], s * R0(x)[1], R0(x)[2]) for x in X], 1.1, bf('L'), 2, .07, 4.2, F) for s in (-1, 1)]
rod(m, (90, 0, Z(90)), (90, 0, Z(90) + 6), .16, bf('L'), F); rod(m, (-91, 0, Z(-91)), (-91, 0, Z(-91) + 6), .16, bf('L'), F)
def bulbs(a, b, n, sag):                                                                                 # dressed overall: strings of bulbs bow to mast to mast to stern
    a, b = Vector(a), Vector(b)
    for i in range(1, n): p = a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))); m.box(F, p.x - .14, -.14, p.z - .14, p.x + .14, .14, p.z + .14, bf('W'))
    P = [a.lerp(b, i / 6) - Vector((0, 0, sag * 4 * (i / 6) * (1 - i / 6) - .14)) for i in range(7)]; [rod(m, p, q, .06, bf('K'), F) for p, q in zip(P, P[1:])]
bulbs((90, 0, Z(90) + 6), (18.5, 0, 40), 30, 3); bulbs((18.5, 0, 40), (-10.5, 0, 37), 12, 1.5); bulbs((-10.5, 0, 37), (-91, 0, Z(-91) + 6), 32, 3); LAMPS['belfast'] += [[28, 13, 0, 'f'], [-20, 12, 0, 'f']]
# ================================================================ foam behind and beside a moving boat: 1 m long and wide, the game stretches it
m = Mesh('wake'); W_ = mat('glass_wake', 'glass_wake', alpha=True); m.quad(W_, (-1, -.5, 0), (0, -.5, 0), (0, .5, 0), (-1, .5, 0), (0, 0, 1, 1)); objs.append(m)
# ---------------------------------------------------------------- one light rig for all: cool sky, a warm city low down on one side, warm spill round the lamps
objs = [q.build() for q in objs]; s = bpy.context.scene; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.22, .21, .30, 1); s.world.node_tree.nodes['Background'].inputs[1].default_value = 1.
def lamp(kind, loc, e, c, rot=None, **k):
    l = bpy.data.lights.new('l', kind); l.energy = e; l.color = c; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new('l', l); o.location = loc
    if rot: o.rotation_euler = rot
    s.collection.objects.link(o); return o
lamp('SUN', (0, 0, 9), .55, (1, .74, .48), (math.radians(62), 0, math.radians(24)), angle=.4); lamp('SUN', (0, 0, 9), .32, (.66, .74, 1), (math.radians(-58), 0, math.radians(-30)), angle=.4)
Y = {}
for i, o in enumerate(objs): o.location = (0, i * 60 + (60 if o.name == 'belfast' else 0) + (120 if o.name == 'wake' else 0), 0); Y[o.name] = o.location.y
for n, L in LAMPS.items():
    for x, z, y, k in L:
        if k in 'apf': lamp('POINT', (x, Y[n] - y, z), {'a': 16, 'p': 40, 'f': 0}[k], (1, .70, .36), shadow_soft_size=.3)
for x in (-60, -25, 8, 40, 66): [lamp('SPOT', (x, Y['belfast'] + sd * 26, 1.5), 9000, (1, .86, .66), (math.radians(-sd * -68), 0, 0), spot_size=1.5, spot_blend=.8, shadow_soft_size=1.) for sd in (-1, 1)]
bpy.context.view_layer.update(); bake(objs, 24)
if 'look' in sys.argv:
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = 2.2; out = sys.argv[-1]; s.render.engine = 'CYCLES'; s.cycles.samples = 14; s.view_settings.view_transform = 'Standard'; s.view_settings.exposure = 1.1; s.render.resolution_x, s.render.resolution_y = 860, 460
    for q in (B, F): t = [n for n in q.node_tree.nodes if n.type == 'TEX_IMAGE'][0]; b = q.node_tree.nodes['Principled BSDF']; iv = q.node_tree.nodes.new('ShaderNodeInvert'); q.node_tree.links.new(t.outputs['Alpha'], iv.inputs['Color']); q.node_tree.links.new(iv.outputs['Color'], b.inputs['Emission Strength']); q.node_tree.links.new(t.outputs['Color'], b.inputs['Emission Color'])
    for n, D, zz, az in (('boat', 12, 3, 60), ('riverbus', 30, 6, 50), ('tug', 21, 6, 55), ('bargeB', 32, 9, 40), ('narrowA', 19, 4, 55), ('houseboat', 25, 7, 130), ('launch', 12, 4, 50), ('pontoon', 16, 5, 50), ('belfast', 185, 30, 62)):
        c = bpy.data.cameras.new('c'); c.lens = 36; o = bpy.data.objects.new('c', c); a = math.radians(az); p = Vector((math.cos(a) * D, Y[n] - math.sin(a) * D, zz)); o.location = p; o.rotation_euler = (Vector((0, Y[n], 9 if n == 'belfast' else 1.7)) - p).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o); s.camera = o; s.render.filepath = out + '_' + n + '.png'; bpy.ops.render.render(write_still=True)
for o in objs: o.location = (0, 0, 0); print('BOAT', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(v, 1) for v in o.dimensions])
bpy.context.view_layer.update(); export(objs, os.path.normpath(H_ + '/../../assets/river/boats.glb')); open(os.path.normpath(H_ + '/../../js/data/boats.js'), 'w').write('// written by tools/blender/boats.py: where each boat carries its lamps, [x, up, z, kind]\nexport default ' + json.dumps({n: [[round(v, 2) for v in l[:3]] + [l[3]] for l in L] for n, L in LAMPS.items()}, separators=(',', ':')) + ';\n')
