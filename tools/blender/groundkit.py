"""Ground floors that aren't shops: office lobby, stone building with arched windows, flats entrance, and the wharf's whole front. Real rooms and reveals, pictured by render_shops.py."""
import math, random
from shopkit import *
SIZE = dict(offg=(8, 4.4), stoneg=(8, 4.6), lobby=(7.5, 2.7), wharf=(34, 22))
def arch(cx, r, z0, zs, n=9): return [(cx - r, z0), (cx - r, zs)] + [(cx - r * math.cos(math.pi * k / n), zs + r * math.sin(math.pi * k / n)) for k in range(1, n)] + [(cx + r, zs), (cx + r, z0)]
def wallhole(m, M, x0, x1, z0, z1, H, k, y=0, depth=.3, RM=None):
    """flat wall x0-x1, z0-z1 with openings H = lists of outline points (left foot, over the top, right foot); reveals run back by depth"""
    U = lambda x, z: (x / k, z / k); q = lambda a, b, c, d: m.poly(M, [(p[0], y, p[1]) for p in (a, b, c, d)], [U(*p) for p in (a, b, c, d)]); x = x0
    for P in H:
        a, b = P[0][0], P[-1][0]; f = P[0][1]
        if a > x: q((x, z0), (a, z0), (a, z1), (x, z1))
        if f > z0: q((a, z0), (b, z0), (b, f), (a, f))
        for p, r in zip(P, P[1:]):
            if r[0] - p[0] > 1e-4: q(p, r, (r[0], z1), (p[0], z1))
            e = math.dist(p, r) / k; m.poly(RM or M, [(p[0], y, p[1]), (p[0], y + depth, p[1]), (r[0], y + depth, r[1]), (r[0], y, r[1])], [(0, 0), (depth / k, 0), (depth / k, e), (0, e)])
        m.poly(RM or M, [(a, y, f), (b, y, f), (b, y + depth, f), (a, y + depth, f)], [(0, 0), ((b - a) / k, 0), ((b - a) / k, depth / k), (0, depth / k)]); x = b
    if x < x1: q((x, z0), (x1, z0), (x1, z1), (x, z1))
def ring(m, M, P, w, y0, k=1.2):
    """raised stones round an arch"""
    c = ((P[0][0] + P[-1][0]) / 2, P[1][1]); o = lambda p: (p[0] + (w if p[0] > c[0] + .01 else -w if p[0] < c[0] - .01 else 0), p[1]) if p[1] <= c[1] else tuple(c[i] + (p[i] - c[i]) * (1 + w / math.dist(p, c)) for i in (0, 1))
    for j, (p, q) in enumerate(zip(P, P[1:])):
        A, B = o(p), o(q); u = (j % 3) * .3; m.poly(M, [(p[0], y0, p[1]), (q[0], y0, q[1]), (B[0], y0, B[1]), (A[0], y0, A[1])][::-1], [(u, 0), (u, .3), (u + w, .3), (u + w, 0)][::-1]); m.poly(M, [(A[0], y0, A[1]), (B[0], y0, B[1]), (B[0], 0, B[1]), (A[0], 0, A[1])][::-1], [(u, 0), (u, .3), (u + .1, .3), (u + .1, 0)][::-1])
def ground(kind):
    W, H = SIZE[kind]; s = Shop('cabs', W, 5.2, H=H, seed=3); s.kind = kind; f, i = s.f.go(), s.i.go(); St = T_('shop_steel')
    if kind == 'offg':
        s.room('shop_tilef', 'shop_plaster', 'shop_lamin', ceil=3.5, tubes=4, e=95, col=(1, .90, .72), k=2.2)
        for u in range(5): s.pb(f, BLK, u * 2 - .07 if u else 0, -.12, 0, min(W, u * 2 + .07), .12, H, 'b')
        s.pb(f, UMBER, 0, .0, 3.42, W, .12, 3.95, 'b'); s.pb(f, BLK, 0, -.05, 3.95, W, .12, H, 'b'); s.pb(f, ALU, 0, -.07, 3.90, W, .02, 3.97); s.pb(f, BLK, 0, .0, 0, W, .12, .14)
        for u in range(4):
            a = u * 2 + .07; s.pb(f, BLK, a, .02, 2.55, a + 1.86, .1, 2.63); s.pb(f, BLK, a + .90, .02, .14, a + .96, .1, 3.42 if u != 2 else 3.42, 'td')
            if u == 2: [s.pb(f, ALU, a + x, -.05, .95, a + x + .04, .02, 1.65) for x in (.80, 1.02)]; s.pb(f, BLK, a, .0, .14, a + 1.86, .1, .34)
        for x in (4.4, 5.8): f_ = s.i.go(); s.pb(f_, BLK, x - .08, 5.08, 0, x + 1.18, 5.16, 2.4); i.box(St, x, 5.04, 0, x + .54, 5.1, 2.3, (0, 0, .6, 1.6)); i.box(St, x + .56, 5.04, 0, x + 1.1, 5.1, 2.3, (.4, 0, 1, 1.6)); i.quad(T_('glow_shoptube'), (x + .4, 5.05, 2.5), (x + .7, 5.05, 2.5), (x + .7, 5.05, 2.62), (x + .4, 5.05, 2.62))
        s.counter(2.0, 3.3, 2.0, 0, front='shop_darkwood', top=WHT, till=None, h=1.08); s.i.go(2.7, 3.45, 1.08); s.pb(s.i, BLK, 0, 0, .06, .5, .04, .42); s.pb(s.i, BLK, .2, 0, 0, .3, .1, .08); s.chair(2.9, 4.2, 180, 9); s.i.go().quad(T_('shop_carpet'), (.4, 5.1, 1.5), (1.7, 5.1, 1.5), (1.7, 5.1, 2.5), (.4, 5.1, 2.5), (0, 0, 1, .8))
        for x in (6.35,): i = s.i.go(x, 1.0); L = T_('shop_bits'); q = sq(9); i.box(L, 0, 0, .1, 1.4, .8, .42, q, q, q); i.box(L, 0, .6, .42, 1.4, .8, .85, q, q, q); i.box(L, -.14, 0, .1, 0, .8, .62, q, q, q); i.box(L, 1.4, 0, .1, 1.54, .8, .62, q, q, q)
        s.tb('shop_lamin', .5, 1.0, .36, 1.4, 1.6, .42); s.pb(s.i.go(), BLK, .9, 1.25, 0, 1.0, 1.35, .36)
        i = s.i.go(.95, 2.4); s.cyl(.95, 2.4, 0, .2, .26, .5, T_('shop_paints'), sq(BLK)); L = mat('cut_goods_b', 'cut_goods_b', alpha=True); F_ = mat('foliage', 'foliage', alpha=True)
        for r in (10, 70, 130): s.i.go(.95, 2.4, .45, r).quad(F_, (-.55, 0, 0), (.55, 0, 0), (.55, 0, 1.3), (-.55, 0, 1.3))
    elif kind == 'stoneg':
        s.room('shop_darkwood', 'shop_plaster', 'shop_plaster', ceil=4.3, tubes=0, k=2.4); M = T_('tb_stone'); C = T_('river_stone'); s.lights += [(x, 1.6, 3.2, 42, (1, .74, .42), .3) for x in (2, 6)] + [(x, 3.6, 2.6, 30, (1, .78, .48), .3) for x in (2, 6)]
        P = [arch(x, .98, .55, 2.75) for x in (2, 6)]; wallhole(f, M, 0, W, 0, 4.12, P, 4, depth=.42, RM=C)
        for p in P: ring(f, C, p, .26, -.06); f.box(C, p[0][0] - .3, -.14, .40, p[-1][0] + .3, .42, .55, (0, 0, 1, .08)); f.box(C, p[0][0] + .78, -.12, 3.62, p[0][0] + 1.18, 0, 4.1, (0, 0, .2, .22))
        f.box(C, 0, -.10, 0, W, 0, .34, (0, 0, 2.6, .12), skip='b'); f.box(C, 0, -.10, 4.12, W, 0, 4.24, (0, .2, 2.6, .24), skip='b'); f.box(C, 0, -.18, 4.24, W, .02, 4.44, (0, .3, 2.6, .37)); f.box(C, 0, -.10, 4.44, W, .02, H, (0, .4, 2.6, .45))
        for x in (2, 6):                                                                                             # iron window: bars and a fanlight
            for a in (-.95, -.33, .28, .90): s.pb(f, BLK, x + a, .34, .55, x + a + .055, .40, 2.75, 'td')
            for z in (.55, 1.62, 2.72): s.pb(f, BLK, x - .95, .33, z, x + .95, .41, z + .06)
            for t in (-50, -20, 20, 50): a = math.radians(t); d = (math.sin(a), math.cos(a)); n = (d[1] * .025, -d[0] * .025); f.poly(s.pt(BLK)[0], [(x + n[0], .36, 2.75 + n[1]), (x + d[0] * .97 + n[0], .36, 2.75 + d[1] * .97 + n[1]), (x + d[0] * .97 - n[0], .36, 2.75 + d[1] * .97 - n[1]), (x - n[0], .36, 2.75 - n[1])], [(.76, .3), (.78, .3), (.78, .32), (.76, .32)])
        for a in (.35, 1.55, 4.3, 5.5): s.shelf(a, 4.75, 0, ['spines'] * 7, wood='shop_darkwood', d=.36, h=2.9)
        for x in (1.3, 5.3): s.counter(x, 2.2, 1.6, 0, front='shop_darkwood', top=GREEN, till=None, h=.8); s.chair(x + .8, 3.1, 180, 8); s.cyl(x + .3, 2.5, .8, .09, .02, .3, T_('shop_steel'), (0, 0, 1, 1), 6); s.cyl(x + .3, 2.5, 1.08, .17, .08, .16, T_('glow_shoptube'), (.1, .1, .9, .9), 8); s.lights.append((x + .3, 2.5, 1.0, 4, (1, .8, .45), .08))
    elif kind == 'lobby':
        B = T_('brick_brown'); C = T_('kerb'); a, b = 2.55, 4.95; s.i.go()
        wallhole(f, B, 0, W, 0, H, [[(.42, .02), (.42, 2.12), (2.06, 2.12), (2.06, .02)], [(a, .02), (a, 2.42), (b, 2.42), (b, .02)], [(6.05, 1.0), (6.05, 2.12), (7.05, 2.12), (7.05, 1.0)]], 1.35, depth=.16)
        f.box(C, a - .35, -.55, 2.44, b + .35, .1, 2.68, (0, 0, .7, 1)); s.pb(f, ALU, 5.88, -.10, .86, 7.22, .1, .98); s.lights.append(((a + b) / 2, -.3, 2.36, 5, (1, .9, .66), .1))
        for j in (0, 1): x = .44 + j * .81; s.pb(f, GREEN, x, .06, .03, x + .79, .12, 2.1); [s.pb(f, BLK, x + .1, .02, 1.45 + k * .11, x + .69, .06, 1.49 + k * .11) for k in range(5)]; s.pb(f, ALU, x + (.66 if j == 0 else .06), .02, .95, x + (.72 if j == 0 else .12), .06, 1.15)
        i = s.i.go(); q = lambda t, *p, r: i.quad(T_(t), *p, r); D = 3.4
        q('shop_tilef', (a, .16, .02), (b, .16, .02), (b, D, .02), (a, D, .02), r=(0, 0, 1.6, 2)); q('shop_plaster', (a, D, 0), (b, D, 0), (b, D, 2.5), (a, D, 2.5), r=(0, 0, 1.4, 1.4)); q('shop_tilew', (a, .16, 0), (a, D, 0), (a, D, 1.3), (a, .16, 1.3), r=(0, 0, 2.6, 1)); q('shop_plaster', (a, .16, 1.3), (a, D, 1.3), (a, D, 2.5), (a, .16, 2.5), r=(0, 0, 2, .8)); q('shop_tilew', (b, D, 0), (b, .16, 0), (b, .16, 1.3), (b, D, 1.3), r=(0, 0, 2.6, 1)); q('shop_plaster', (b, D, 1.3), (b, .16, 1.3), (b, .16, 2.5), (b, D, 2.5), r=(0, 0, 2, .8)); q('shop_ceil', (a, D, 2.5), (b, D, 2.5), (b, .16, 2.5), (a, .16, 2.5), r=(0, 0, 4, 5))
        i.box(T_('glow_shoptube'), 3.2, 1.2, 2.42, 4.3, 1.34, 2.48, (.1, .1, .9, .9)); s.lights.append((3.75, 1.4, 2.36, 42, (1, .93, .74), .5))
        for k in range(8): i.box(T_('kerb'), a, D - .1 - (8 - k) * .26 + .3, k * .17, a + 1.05, D, (k + 1) * .17, (0, 0, .6, .4))                          # stairs up
        [s.pb(i, BLK, a + 1.07, D - .1 - (8 - k) * .26 + .36, k * .17, a + 1.10, D - .1 - (8 - k) * .26 + .39, k * .17 + 1.05) for k in range(0, 8, 2)]
        i.box(St, 3.85, D - .06, 0, 4.72, D, 2.1, (0, 0, 1, 1.6)); s.pb(i, BLK, 4.27, D - .08, 0, 4.30, D - .05, 2.1)
        for r in range(4):
            for c in range(6): s.pb(i, ALU if (r + c) % 5 else REDP, b - .10, .7 + c * .3, 1.0 + r * .16, b - .01, .98 + c * .3, 1.14 + r * .16)                      # letterboxes
        s.pb(f, ROYAL, a, .06, 0, a + .07, .14, 2.42, 'td'); s.pb(f, ROYAL, b - .07, .06, 0, b, .14, 2.42, 'td'); [s.pb(f, ROYAL, a, .06, z, b, .14, z + .07) for z in (.03, 2.02, 2.35)]; [s.pb(f, ROYAL, x, .06, .1, x + .08, .14, z1, 'td') for x, z1 in ((3.28, 2.35), (4.14, 2.35))]; s.pb(f, ROYAL, 3.28, .06, .1, 4.2, .13, .34); s.pb(f, ALU, 4.05, .0, .9, 4.09, .06, 1.3)
        s.pb(f, ALU, 5.35, -.05, 1.1, 5.62, 0, 1.58); s.pb(f, BLK, 5.40, -.06, 1.42, 5.57, -.04, 1.54); [s.pb(f, BLK, 5.40 + (k % 3) * .06, -.06, 1.16 + (k // 3) * .06, 5.44 + (k % 3) * .06, -.045, 1.20 + (k // 3) * .06) for k in range(12)]
        [s.pb(f, WHT, *r_, 'b') for r_ in ((6.05, .08, 1.0, 6.12, .16, 2.12), (6.98, .08, 1.0, 7.05, .16, 2.12), (6.05, .08, 1.0, 7.05, .16, 1.07), (6.05, .08, 2.05, 7.05, .16, 2.12), (6.05, .08, 1.68, 7.05, .16, 1.74))]; i.quad(T_('shop_carpet'), (6.0, .3, .9), (7.1, .3, .9), (7.1, .3, 2.2), (6.0, .3, 2.2), (0, 0, 1, 1.4)); s.lights.append((6.5, .22, 1.9, .25, (1, .7, .4), .05))
    else:
        M = T_('brick_roof' if 0 else 'brick_alley'); C = T_('river_stone'); R = random.Random(4); n = 8; A = [arch(k * 4.25 + 2.125, 1.25, .25, 2.75, 7) for k in range(n)]; wallhole(f, M, 0, W, 0, 4.62, A, 4.2, depth=.45); f.box(C, 0, -.14, 4.55, W, 0, 4.8, (0, 0, 11, .1), skip='b')
        for k, p in enumerate(A):
            ring(f, C, p, .24, -.05); x = p[0][0]; [s.pb(f, BLK, x + a, .36, .25, x + a + .07, .42, 2.75, 'td') for a in (0, .8, 1.62, 2.43)]; s.pb(f, BLK, x, .36, 2.7, x + 2.5, .42, 2.78); s.pb(f, BLK, x, .36, 1.5, x + 2.5, .42, 1.56)
            i.box(T_('shop_plaster'), x - .55, .47, 0, x + 3.05, 4.4, 4.3, (0, 0, 2, 2), skip='f') if 0 else None; q = lambda t, *v, r: i.quad(T_(t), *v, r); a, b = x - .85, x + 3.35; q('shop_plaster', (a, 3.6, 0), (b, 3.6, 0), (b, 3.6, 4.4), (a, 3.6, 4.4), r=(0, 0, 2, 2.4)); q('shop_tilef', (a, .45, .2), (b, .45, .2), (b, 3.6, .2), (a, 3.6, .2), r=(0, 0, 2, 2)); q('shop_plaster', (a, .45, 0), (a, 3.6, 0), (a, 3.6, 4.4), (a, .45, 4.4), r=(0, 0, 2, 2.4)); q('shop_plaster', (b, 3.6, 0), (b, .45, 0), (b, .45, 4.4), (b, 3.6, 4.4), r=(0, 0, 2, 2.4)); q('shop_ceil', (a, 3.6, 4.4), (b, 3.6, 4.4), (b, .45, 4.4), (a, .45, 4.4), r=(0, 0, 4, 4))
            s.lights.append((x + 1.2, 1.8, 3.4, 60, (1, .76, .44), .3)); s.table(x + .7, 1.4, .7); s.table(x + 1.9, 2.3, .7); i = s.i.go()
        for fl in range(5):
            z = 5 + fl * 3.35; H_ = [[(.667 + j * 34 / 12 + u, z + v) for u, v in ((0, 0), (0, 2.1), (.38, 2.26), (1.12, 2.26), (1.5, 2.1), (1.5, 0))] for j in range(12)]; wallhole(f, M, 0, W, z - .38 if fl else 4.62, z + 2.97 if fl < 4 else 22, H_, 4.2, depth=.24)
            for j, p in enumerate(H_):
                x = p[0][0]; f.box(C, x - .15, -.12, z - .16, x + 1.65, .24, z, (0, 0, .6, .06)); [f.poly(C, [(u[0], -.04, u[1]), (v[0], -.04, v[1]), (v[0] + (v[0] - x - .75) * .12, -.04, v[1] + .3), (u[0] + (u[0] - x - .75) * .12, -.04, u[1] + .3)][::1], [(0, 0), (.3, 0), (.3, .1), (0, .1)]) for u, v in zip(p[1:4], p[2:5])]
                [s.pb(f, WHT, x + a, .13, z, x + a + .08, .2, z + 2.24, 'td') for a in (0, .71, 1.42)]; [s.pb(f, WHT, x, .13, z + a, x + 1.5, .2, z + a + .07) for a in (0, 1.05, 2.05)]
                lit = R.random() < .36; q = lambda t, d, r=(0, 0, 1, 1.4): i.quad(T_(t), (x - .4, d, z - .3), (x + 1.9, d, z - .3), (x + 1.9, d, z + 2.5), (x - .4, d, z + 2.5), r); q('shop_plaster' if lit else 'shop_paints', 1.6, (0, 0, 1, 1.2) if lit else (.77, .52, .98, .73)); 
                for u, v in ((x - .4, 1), (x + 1.9, -1)): Q = [(u, .24, z - .3), (u, 1.6, z - .3), (u, 1.6, z + 2.5), (u, .24, z + 2.5)]; i.poly(T_('shop_plaster'), Q if v > 0 else Q[::-1], [(0, 0), (1, 0), (1, 1.4), (0, 1.4)])
                i.quad(T_('shop_ceil'), (x - .4, 1.6, z + 2.5), (x + 1.9, 1.6, z + 2.5), (x + 1.9, .24, z + 2.5), (x - .4, .24, z + 2.5), (0, 0, 3, 2))
                if lit: s.lights.append((x + .75, .9, z + 2.1, 11 * R.uniform(.6, 1.2), R.choice([(1, .74, .38), (1, .86, .62), (1, .66, .28)]), .15)); cw = R.uniform(.1, .5); [i.quad(T_('shop_carpet' if R.random() < .5 else 'shop_gingham'), (c, .28, z), (c + cw, .28, z), (c + cw, .28, z + 2.3), (c, .28, z + 2.3), (0, 0, .5, 1.6)) for c in (x, x + 1.5 - cw)]
        f.box(C, 0, -.2, 21.7, W, .1, 22, (0, 0, 11, .1))
    return s
