"""Shops as real rooms. shop(kind, W) models a front, its sign and an interior that suits the trade.
Local axes: x runs left to right along the front as you look in, y goes into the shop, z up. Used by render_shops.py (city fronts) and shot_e.py (walk-up shops)."""
import math, random
from bl import *
T_ = lambda n: mat(n, n)
def sq(i, n=4, e=.006): return ((i % n) / n + e, 1 - (i // n + 1) / n + e, (i % n + 1) / n - e, 1 - (i // n) / n - e)
def sub(r, a, b, c, d): return (r[0] + (r[2] - r[0]) * a, r[1] + (r[3] - r[1]) * b, r[0] + (r[2] - r[0]) * c, r[1] + (r[3] - r[1]) * d)
GA = 'tins cereal crisps jars bread clean wine spirits beer pop milk sweets phones vapes'.split(); GB = 'spines covers tat toys fruit veg spice sacks cakes hair records clothes pots fags'.split()
SIGN = ['grocer', 'offy', 'pound', 'dots', 'maureen', 'chips', 'kebab', 'barber', 'fone', 'pub', 'books', 'cabs', 'cash', 'saffron', 'tailor', 'records']
GREEN, WINE, YELL, REDP, SAGE, ALU, BRICKR, BLK, NAVY, PLUM, BLUE, UMBER, ROYAL, RUST, PURP, WHT = range(16)
def stock(n): S = GA if n in GA else GB; i = S.index(n); k = 'cut_goods_a' if n in GA else 'cut_goods_b'; return mat(k, k, alpha=True), ((i % 2) / 2 + .002, 1 - (i // 2 + 1) / 7 + .002, (i % 2 + 1) / 2 - .002, 1 - (i // 2) / 7 - .002)
class K(Mesh):
    """a mesh drawn relative to a base matrix"""
    def __init__(s, name, base): super().__init__(name); s.B = base; s.M = base.copy()
    def go(s, x=0, y=0, z=0, rot=0): s.M = s.B @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z'); return s
class Shop:
    def __init__(s, kind, W, D=4.2, base=None, H=3.42, seed=1, cut=0):
        base = base or Matrix.Identity(4); s.W, s.D, s.H, s.kind, s.cut = W, D, H, kind, cut; s.trade = kind.rstrip('234'); s.f = K('shop_%s_front' % kind, base); s.i = K('shop_%s_room' % kind, base); s.s = K('shop_%s_sign' % kind, base); s.lights = []; s.R = random.Random(seed); s.B = base; s.solids = []; s.doors = []; s.keeper = s.guest = None
    def hit(s, x0, y0, x1, y1, z1, z0=0, at=(0, 0, 0)):
        """something you cannot walk through; at = x, y, turn of the piece it belongs to"""
        c, n = round(math.cos(math.radians(at[2]))), round(math.sin(math.radians(at[2]))); q = [(at[0] + a * c - b * n, at[1] + a * n + b * c) for a in (x0, x1) for b in (y0, y1)]; s.solids.append([round(v, 3) for v in (min(a for a, _ in q), min(b for _, b in q), max(a for a, _ in q), max(b for _, b in q), z0, z1)])
    pt = staticmethod(lambda c: (T_('shop_paints'), sq(c, 4, .012)))
    def pb(s, m, c, x0, y0, z0, x1, y1, z1, skip=''): M, r = s.pt(c); w, h = x1 - x0, z1 - z0; q = sub(r, 0, 0, min(1, max(.06, w)), min(1, max(.06, h))); m.box(M, x0, y0, z0, x1, y1, z1, q, sub(r, 0, 0, min(1, max(.06, y1 - y0)), min(1, max(.06, h))), sub(r, 0, 0, min(1, max(.06, w)), .2), skip=skip)
    def tb(s, t, x0, y0, z0, x1, y1, z1, skip='', k=1.): w, h, d = (x1 - x0) / k, (z1 - z0) / k, (y1 - y0) / k; M0 = s.i.M; s.i.go().box(T_(t), x0, y0, z0, x1, y1, z1, (0, 0, w, h), (0, 0, d, h), (0, 0, w, d), skip=skip, cut=s.cut and .9); s.i.M = M0; s.hit(x0, y0, x1, y1, z1, z0) if z0 < 1.7 else None
    def bit(s, i, x0, y, z0, x1, z1, part=(0, 0, 1, 1), m=None): (m or s.i).quad(T_('shop_bits'), (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), sub(sq(i, 4, .003), *part))
    # ---- room and front
    def room(s, floor, wall, back=None, k=1.6, ceil=2.78, tubes=3, e=60, col=(1, .96, .86), lint=None):
        i, W, D, c = s.i.go(), s.W, s.D, s.cut; back = back or wall; a = .12
        i.quad(T_(floor), (0, .012, .02), (W, .012, .02), (W, D, .02), (0, D, .02), (0, 0, W / k, D / k), c); i.quad(T_(floor), (0, .012, -.06), (W, .012, -.06), (W, .012, .02), (0, .012, .02), (0, 0, W / k, .05), c); i.quad(T_('shop_ceil'), (0, D, ceil), (W, D, ceil), (W, a, ceil), (0, a, ceil), (0, 0, W / .6, D / .6), c)
        i.quad(T_(wall), (0, a, 0), (0, D, 0), (0, D, ceil), (0, a, ceil), (0, 0, D / k, ceil / k), c); i.quad(T_(wall), (W, D, 0), (W, a, 0), (W, a, ceil), (W, D, ceil), (0, 0, D / k, ceil / k), c); i.quad(T_(back), (0, D, 0), (W, D, 0), (W, D, ceil), (0, D, ceil), (0, 0, W / k, ceil / k), c)
        lz = lint or ceil - .17; i.quad(T_(wall), (W, .17, lz), (0, .17, lz), (0, .17, ceil), (W, .17, ceil), (0, 0, W / k, .1), c); i.quad(T_(wall), (0, .17, lz), (W, .17, lz), (W, .10, lz), (0, .10, lz), (0, 0, W / k, .05), c)      # above the window, seen from inside
        for n in range(tubes):
            x = W * (n + .5) / tubes
            for y in (1.2, 3.0): i.box(T_('glow_shoptube'), x - .6, y - .07, ceil - .07, x + .6, y + .07, ceil - .01, (.1, .1, .9, .9), skip='t')
            s.lights.append((x, 2.1, ceil - .12, e * 1.5 / tubes, col, 1.3))
        [s.lights.append((W * a, .16, 2.42, e * .42, col, .12)) for a in (.2, .8)]             # window display lights
    def front(s, p, door=.72, dw=.95, sr=.5, pil=.24, mull=1.25, transom=0, riser=None, posters=(), dbl=False, dp=None):
        """p = paint, door = where the doorway sits along the front (0-1), sr = height of the panel under the glass"""
        f, W = s.f.go(), s.W; dp = p if dp is None else dp; dw = 1.5 if dbl else dw; dx = pil + (W - 2 * pil - dw) * door; top = 2.62; fr = .055; panes = []
        for x in (0, W - pil): s.pb(f, p, x, -.07, 0, x + pil, .12, 2.72, 'b'); s.pb(f, p, x - .02 * (x > 0), -.10, 0, x + pil + .02 * (x == 0), .12, .28, 'b'); s.pb(f, p, x - .02 * (x > 0), -.11, 2.5, x + pil + .02 * (x == 0), .1, 2.72, 'b')
        s.pb(f, ALU if p in (GREEN, YELL, ROYAL, UMBER, WHT, ALU) else p, pil, -.02, top, W - pil, .14, 2.74)
        for a, b in ((pil, dx), (dx + dw, W - pil)):
            if b - a < .15: continue
            if riser: f.box(T_(riser), a, 0, 0, b, .12, sr, (0, 0, (b - a) / 1.2, sr / 1.2), (0, 0, .1, sr / 1.2), (0, 0, (b - a) / 1.2, .1), skip='b')
            else:
                s.pb(f, p, a, .01, 0, b, .12, sr, 'b'); n = max(1, round((b - a) / 1.1)); g = (b - a) / n
                for j in range(n): x = a + j * g; [s.pb(f, p, *q) for q in ((x + .05, -.015, .07, x + g - .05, .012, .12, 'b'), (x + .05, -.015, sr - .1, x + g - .05, .012, sr - .05, 'b'), (x + .05, -.015, .12, x + .1, .012, sr - .1, 'btd'), (x + g - .1, -.015, .12, x + g - .05, .012, sr - .1, 'btd'))]
            s.pb(f, dp, a, -.05, sr, b, .16, sr + .05); n = max(1, round((b - a) / mull))
            panes += [(a + (b - a - fr) * j / n + fr, a + (b - a - fr) * (j + 1) / n, 1) for j in range(n)]
            for j in range(n + 1): x = a + (b - a - fr) * j / n; s.pb(f, dp, x, .0, sr + .05, x + fr, .08, top, 'td')
            if transom: s.pb(f, dp, a, .01, transom, b, .07, transom + .05)
        for x in (dx, dx + dw - fr): s.pb(f, dp, x, -.01, 0, x + fr, .10, top, 'td')
        s.pb(f, dp, dx, .0, 2.12, dx + dw, .09, 2.18); leafs = [(dx + fr, dx + dw / 2), (dx + dw / 2, dx + dw - fr)] if dbl else [(dx + fr, dx + dw - fr)]
        for j, (a, b) in enumerate(leafs):
            panes.append((a + .09, b - .09, 0))
            left = not dbl or j == 0; hg = a if left else b; g = K('door_%s_%d' % (s.kind, j), Matrix.Identity(4)); g.hinge = (hg, .125); y0, y1 = -.025, .025; a, b = a - hg, b - hg
            [s.pb(g, dp, *q) for q in ((a, y0, .03, b, y1, .30), (a, y0, 2.02, b, y1, 2.12), (a, y0, .30, a + .09, y1, 2.02, 'td'), (b - .09, y0, .30, b, y1, 2.02, 'td'))]; hx = b - .07 if left else a + .05; [s.pb(g, ALU if dp != ALU else BLK, hx, u, .9, hx + .03, u + .05, 1.45) for u in (y0 - .05, y1)]; g.side = 1 if left else -1; s.doors.append(g)
        for i_, part, x, z, w, h in posters:                       # on the glass, inside one pane, or on the door
            pn = min([q for q in panes if q[1] - q[0] > w + .04] or panes, key=lambda q: abs((q[0] + q[1]) / 2 - x - w / 2)); x = min(max(x, pn[0] + .03), pn[1] - w - .03)
            back_ = lambda m, a, y: m.quad(*[s.pt(WHT)[0], (a + w, y, z), (a, y, z), (a, y, z + h), (a + w, y, z + h)], sub(s.pt(WHT)[1], 0, 0, .5, .5))      # from inside you see the paper, not the writing back to front
            if pn[2]: s.bit(i_, x, .03, z, x + w, z + h, part, f); back_(f, x, .034)
            else: g = min(s.doors, key=lambda q: abs(q.hinge[0] - (pn[0] + pn[1]) / 2 + .4 * q.side)); s.bit(i_, x - g.hinge[0], -.03, z, x + w - g.hinge[0], z + h, part, g); back_(g, x - g.hinge[0], -.026)
        s.dx, s.dw, s.sr = dx, dw, sr; s.hit(0, -.05, dx + .03, .16, 3.4); s.hit(dx + dw - .03, -.05, W, .16, 3.4); s.sign(p)
    def sign(s, p):
        W = s.W; g = s.s.go(); k = SIGN.index(s.trade) if s.trade in SIGN else 11; r = (0.001, 1 - (k + 1) / 16 + .001, .999, 1 - k / 16 - .001); g.quad(T_('shop_signs'), (0, -.16, 2.74), (W, -.16, 2.74), (W, -.12, s.H), (0, -.12, s.H), r); s.pb(g, BLK, 0, -.16, 2.70, W, .12, 2.74); s.pb(g, BLK, 0, -.12, s.H - .03, W, .12, s.H, 'b'); M, q = s.pt(p); g.poly(M, [(0, .12, 2.74), (0, -.16, 2.74), (0, -.12, s.H), (0, .12, s.H)], [(q[0], q[1]), (q[0] + .06, q[1]), (q[0] + .05, q[3]), (q[0], q[3])]); g.poly(M, [(W, -.16, 2.74), (W, .12, 2.74), (W, .12, s.H), (W, -.12, s.H)], [(q[0], q[1]), (q[0] + .06, q[1]), (q[0] + .05, q[3]), (q[0], q[3])])
    def shutter(s, p, t='shutter_grey'):
        """closed up: roller shutter in its guides, housing above, bottom rail and padlocks"""
        f, W = s.f.go(), s.W; pil = .26; a, b = pil + .05, W - pil - .05; n = 26; z1 = 2.46; h = (z1 - .10) / n; M = T_(t)
        for x in (0, W - pil): s.pb(f, p, x, -.07, 0, x + pil, .12, 2.74, 'b'); s.pb(f, p, x - .02 * (x > 0), -.10, 0, x + pil + .02 * (x == 0), .12, .28, 'b')
        for j in range(n):                                                                                                 # each slat bows out, so the light catches it
            z = .10 + j * h; [f.quad(M, (a, y0, z + h * u0), (b, y0, z + h * u0), (b, y1, z + h * u1), (a, y1, z + h * u1), (0, (j + u0) / n, W / 3.2, (j + u1) / n)) for u0, u1, y0, y1 in ((0, .3, .085, .05), (.3, .7, .05, .05), (.7, 1, .05, .085))]
        [s.pb(f, BLK, x, -.01, 0, x + .06, .10, z1, 'td') for x in (pil, W - pil - .06)]; s.pb(f, ALU, pil, -.09, z1, W - pil, .12, 2.74); s.pb(f, ALU, a, .02, .02, b, .10, .11); [s.pb(f, BLK, W * u, -.02, .08, W * u + .10, .03, .2) for u in (.28, .70)]; s.i.go().quad(T_('shop_ceil'), (0, .5, 0), (W, .5, 0), (W, .5, .02), (0, .5, .02)); s.sign(p)
    # ---- fittings: x y = front left corner of the piece, rot turns it on the spot (0 = facing the street)
    def shelf(s, x, y, rot, strips, w=1.2, h=2.05, d=.42, z0=.1, body=WHT, wood=None):
        s.hit(0, 0, w, d, h, at=(x, y, rot)); i = s.i.go(x, y, 0, rot); n = len(strips); g = (h - z0) / n; sd = (lambda *a: i.box(T_(wood), *a, (0, 0, .1, 1), (0, 0, .3, 1), (0, 0, 1, .3))) if wood else (lambda *a: s.pb(i, body, *a))
        sd(0, 0, 0, .03, d, h + .04); sd(w - .03, 0, 0, w, d, h + .04); sd(.03, .02, 0, w - .03, d, z0); sd(.03, 0, h, w - .03, d, h + .04); i.quad(T_(wood or 'shop_peg'), (.03, d - .02, z0), (w - .03, d - .02, z0), (w - .03, d - .02, h), (.03, d - .02, h), (0, 0, 1, 1.4))
        for k, t in enumerate(strips):
            z = z0 + k * g; sd(.03, 0, z - .012, w - .03, d - .03, z + .018)
            if t: M, r = stock(t); c = s.R.random() * max(0, 1 - (w - .06) / 1.2); q = min(1, (g - .03) / .342); i.quad(M, (.03, .07, z + .018), (w - .03, .07, z + .018), (w - .03, .07, z + .018 + .342 * q), (.03, .07, z + .018 + .342 * q), sub(r, c, 0, min(1, c + (w - .06) / 1.2), q))
    def fridge(s, x, y, rot, strips=('beer', 'pop', 'milk', 'pop', 'beer'), w=1.2, h=2.1, d=.6):
        s.hit(0, -.02, w, d, h, at=(x, y, rot)); i = s.i.go(x, y, 0, rot); s.pb(i, BLK, 0, 0, 0, w, d, .16); s.pb(i, WHT, 0, 0, .16, .05, d, h - .22); s.pb(i, WHT, w - .05, 0, .16, w, d, h - .22); s.pb(i, ROYAL, 0, -.02, h - .22, w, d, h); i.quad(T_('glow_shoptube'), (.1, -.025, h - .17), (w - .1, -.025, h - .17), (w - .1, -.025, h - .06), (.1, -.025, h - .06)); n = len(strips); g = (h - .4) / n
        i.quad(T_('shop_steel'), (.05, d - .05, .16), (w - .05, d - .05, .16), (w - .05, d - .05, h - .2), (.05, d - .05, h - .2), (0, 0, 2, 3)); s.pb(i, BLK, w / 2 - .025, -.01, .16, w / 2 + .025, .03, h - .22, 'td')
        for k, t in enumerate(strips): z = .18 + k * g; M, r = stock(t); q = min(1, (g - .02) / .342); i.quad(M, (.05, .14, z), (w - .05, .14, z), (w - .05, .14, z + .342 * q), (.05, .14, z + .342 * q), sub(r, 0, 0, (w - .1) / 1.2, q)); s.pb(i, WHT, .05, .06, z - .015, w - .05, d - .05, z)
        p = s.i.M @ Vector((w / 2, .06, h - .35)); s.lights.append((*(s.B.inverted() @ p), 5, (.86, .95, 1), .3))
    def counter(s, x, y, w, rot=0, d=.6, h=.96, front='shop_lamin', top=WHT, till=.3, stockf=None):
        s.hit(0, -.14 if stockf else -.04, w, d, h + .1, at=(x, y, rot)); i = s.i.go(x, y, 0, rot); i.box(T_(front), 0, 0, 0, w, d, h - .05, (0, 0, w / 1.1, h / 1.1), (0, 0, d / 1.1, h / 1.1), skip='td' if h > 1 else 'd'); s.pb(i, top, -.03, -.04, h - .05, w + .03, d + .02, h)
        if stockf: M, r = stock(stockf); [i.quad(M, (.05 + a * 1.2, -.05, .28), (min(w, .05 + a * 1.2 + 1.15), -.05, .28), (min(w, .05 + a * 1.2 + 1.15), -.02, .62), (.05 + a * 1.2, -.02, .62), sub(r, 0, 0, min(1, (min(w, 1.2 + a * 1.2) - a * 1.2) / 1.2), 1)) for a in range(int(w / 1.2 + .3))]; s.pb(i, WHT, .03, -.14, .25, w, 0, .28)
        if till is not None: a = w * till; s.pb(i, BLK, a, .18, h, a + .36, .5, h + .12); i.quad(T_('shop_bits'), (a, .16, h + .10), (a + .36, .16, h + .10), (a + .34, .36, h + .34), (a + .02, .36, h + .34), sq(4)); s.pb(i, BLK, a + .02, .36, h + .1, a + .34, .4, h + .33)
    def table(s, x, y, w=.7, chairs=(1, -1), top='shop_lamin', seat=8, c=WHT):
        s.hit(-w / 2, -w / 2, w / 2, w / 2, .95, at=(x, y, 0)); i = s.i.go(x, y); i.box(T_(top), -w / 2, -w / 2, .72, w / 2, w / 2, .75, (0, 0, .6, .04), (0, 0, .6, .04), (0, 0, .6, .6)); s.pb(i, BLK, -.03, -.03, 0, .03, .03, .72, 'td'); s.pb(i, BLK, -.22, -.22, 0, .22, .22, .03); s.pb(i, REDP, -.09, -.02, .75, -.045, .025, .91); s.pb(i, YELL, -.03, -.02, .75, .015, .025, .90); s.pb(i, WHT, .06, -.05, .75, .13, .02, .82)
        for k in chairs: s.chair(x + k * (w / 2 + .16), y, 90 if k > 0 else -90, seat)
    def chair(s, x, y, rot, seat=8):
        s.hit(-.2, -.2, .2, .21, .92, at=(x, y, rot)); i = s.i.go(x, y, 0, rot); L = T_('shop_bits'); r = sq(seat); i.box(L, -.2, -.2, .43, .2, .2, .48, sub(r, 0, 0, 1, .1), None, r); i.box(L, -.2, .17, .58, .2, .21, .92, r, sub(r, 0, 0, .1, 1)); [s.pb(i, BLK, a, b, 0, a + .03, b + .025, .44 if b < 0 else .9, 'td') for a in (-.185, .155) for b in (-.185, .178)]
    def menus(s, ids, x, y, z=2.0, w=.8, h=.62):
        i = s.i.go(); s.pb(i, BLK, x - .04, y, z - .04, x + len(ids) * (w + .04), y + .08, z + h + .04)
        for k, a in enumerate(ids): s.bit(a, x + k * (w + .04), y - .006, z, x + k * (w + .04) + w, z + h)
        s.lights.append((x + len(ids) * w / 2, y - .5, z + .25, 7, (1, .95, .82), .5))
    def cyl(s, x, y, z, r0, r1, h, M, uv_, n=10):
        i = s.i.go(x, y, z)
        for k in range(n): a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; q = lambda t, r, zz: (r * math.cos(t), r * math.sin(t), zz); i.quad(M, q(a, r0, 0), q(b, r0, 0), q(b, r1, h), q(a, r1, h), sub(uv_, k / n, 0, (k + 1) / n, 1))
        i.poly(M, [(r1 * math.cos(2 * math.pi * k / n), r1 * math.sin(2 * math.pi * k / n), h) for k in range(n)], [(uv_[0] + .02, uv_[3] - .02)] * n)
    def goodsq(s, t, x, y, z, w=1.2, rot=0, h=.342, tilt=0, u=(0, 1)):
        if y < 1. and z > .3: s.pb(s.i.go(), WHT, x, y - .03, 0, x + w, y + .36, z - .002); s.hit(x, y - .03, x + w, y + .36, max(.6, z + .1))                                    # window displays stand on a plinth
        i = s.i.go(x, y, z, rot); M, r = stock(t); r, h = (sub(r, 0, 0, 1, .74), h * .74) if t in ('fruit', 'veg') else (r, h); i.quad(M, (0, 0, 0), (w, 0, 0), (w, tilt, h), (0, tilt, h), sub(r, u[0], 0, u[1], 1))
        if t in ('covers', 'records'): i.quad(M, (w, .012, 0), (0, .012, 0), (0, tilt + .012, h), (w, tilt + .012, h), sub(r, u[0], 0, u[1], 1))      # sleeves read the right way from behind too
    def leaves(s, turn=0):
        o = []
        for g in s.doors: q = g.build(); q.matrix_world = s.B @ Matrix.Translation((g.hinge[0], g.hinge[1], 0)) @ Matrix.Rotation(math.radians(turn * g.side), 4, 'Z'); o.append(q)
        return o
    def build(s): return [m.build() for m in (s.f, s.i, s.s) if m.f] + s.leaves()
    def plan(s): return dict(W=round(s.W, 3), D=s.D, dx=round(s.dx, 3), dw=s.dw, solids=s.solids, keeper=s.keeper, guest=s.guest, lights=[[round(v, 2) for v in (*l[:4], *l[4])] for l in s.lights if l[5] > .13])
def shelves(s, L, x0, y, rot, dx=1.2, dy=0, **k): [s.shelf(x0 + j * dx, y + j * dy, rot, t, **k) for j, t in enumerate(L)]
ALLK = SIGN + 'grocer2 grocer3 offy2 offy3 pound2 dots2 maureen2 chips2 kebab2 kebab3 barber2 barber3 fone2 pub2 pub3 books2 cabs2 cash2 saffron2 tailor2 tailor3 records2 kebab4 dots4 pound4 pub4 tailor4'.split()
def shop(kind, W, D=4.2, base=None, cut=0, seed=1):
    if kind in ALLK[16:]: import shopvar; return shopvar.shop(kind, W, D, base, cut, seed)
    s = Shop(kind, W, D, base, seed=seed, cut=cut); nb = max(2, int((W - .3) / 1.2)); bx = (W - nb * 1.2) / 2; P1, P2, P3, P4 = (0, .5, .5, 1), (.5, .5, 1, 1), (0, 0, .5, .5), (.5, 0, 1, .5); L = lambda *a: [list(a[j % len(a)]) for j in range(nb)]
    if kind[:4] == 'shut': s.shutter(ALU if kind == 'shut0' else BLK, 'shutter_shop' if kind == 'shut0' else 'shutter_grey')
    elif kind == 'grocer':
        s.room('shop_lino', 'shop_plaster', tubes=3); s.front(ALU, .62, dbl=True, posters=[(5, P1, .5, 1.7, .5, .5), (5, P2, 1.1, 1.62, .46, .46), (5, P3, W - 1.0, 1.55, .5, .5), (6, P1, W * .62 + .35, 1.4, .3, .22)], dp=GREEN)
        shelves(s, L(['bread', 'tins', 'cereal', 'jars', 'tins'], ['milk', 'jars', 'tins', 'cereal', 'cereal'], ['clean', 'clean', 'tins', 'crisps', 'crisps']), bx, D - .43, 0); s.fridge(W - .62, D - .6, -90); s.fridge(W - .62, D - 1.85, -90, ('pop', 'beer', 'milk', 'milk', 'pop'))
        s.counter(1.72, .85, 1.85, 90, till=.35, stockf='sweets'); s.keeper = (.75, 1.6, 0, 'stand'); s.guest = (W - 1.25, 1.75, 0, 'pocket'); s.shelf(.43, 1.0, 90, ['spirits', 'vapes', 'spirits', 'phones'], w=1.6, h=2.1); [s.shelf(a, 1.55, 0, ['crisps', 'tins', 'cereal'], h=1.25) for a in (2.6,)]; s.shelf(2.6, 1.98, 0, ['sacks', 'jars', 'crisps'], h=1.25)
        s.goodsq('fruit', .3, .3, .52, 1.2, tilt=.12); s.goodsq('veg', 1.52, .3, .52, 1.2, tilt=.12)
    elif kind == 'offy':
        s.room('shop_tilef', 'shop_plaster', tubes=3, e=55); s.front(WINE, .5, posters=[(6, P3, 1.0, 1.7, .42, .42), (6, P1, W - 1.3, 1.75, .5, .4)], transom=2.1)
        shelves(s, L(['wine', 'wine', 'wine', 'wine', 'wine'], ['beer', 'beer', 'spirits', 'spirits', 'wine'], ['wine', 'wine', 'spirits', 'wine', 'spirits']), bx, D - .43, 0, wood='shop_darkwood'); [s.fridge(W - .62, D - .6 - k * 1.25, -90, ('beer', 'beer', 'pop', 'beer', 'beer')) for k in (0, 1)]; s.counter(1.72, 1.1, 2.0, 90, front='shop_darkwood', top=BLK, stockf='crisps'); s.keeper = (.76, 2.0, 0, 'folded'); s.guest = (W - 2.0, 3.25, 90, 'hip'); s.shelf(.43, 1.2, 90, ['spirits'] * 5, w=1.8, h=2.15, wood='shop_darkwood')
        s.shelf(.45, .35, 0, ['wine', 'beer'], h=1.0, z0=.35, wood='shop_darkwood'); s.shelf(W - 1.75, .35, 0, ['beer', 'wine'], h=1.0, z0=.35, wood='shop_darkwood')
    elif kind == 'pound':
        s.room('shop_lino', 'shop_plaster', tubes=3, e=75, col=(.94, .98, 1)); s.front(ALU, .5, dbl=True, posters=[(6, P2, .5, 1.75, .5, .5), (6, P2, W - 1.0, 1.75, .5, .5), (6, P2, 1.6, 1.85, .36, .36)], dp=REDP)
        shelves(s, L(['tat', 'tat', 'clean', 'toys', 'tat'], ['hair', 'clean', 'hair', 'tat', 'toys'], ['toys', 'tat', 'tat', 'cereal', 'tat']), bx, D - .43, 0); [s.shelf(a, b, 0, t, h=1.3) for a, b, t in ((.4, 1.5, ['tat', 'toys', 'tat']), (.4, 2.62, ['hair', 'clean', 'tat']), (W / 2 - .75, 2.45, ['tat', 'tat', 'toys']))]; s.counter(W - 1.35, 2.75, 1.5, -90, till=.5, stockf='sweets'); s.keeper = (W - .4, 2.0, 180, 'stand'); s.guest = (W / 2 - .1, 3.4, 90, 'talk'); s.goodsq('tat', .42, .32, .55, 1.2); s.goodsq('toys', W - 1.7, .32, .55, 1.2)
    elif kind in ('dots', 'maureen'):
        g = kind == 'dots'; s.room('shop_lino' if g else 'shop_tilef', 'shop_plaster' if g else 'shop_tilew', tubes=3, e=52, col=(1, .90, .70)); s.front(UMBER if g else SAGE, .16 if g else .84, transom=0 if g else 2.1, posters=[(2, (0, 0, 1, 1), W * .72 if g else .5, 1.45, .55, .62)], riser='shop_tilew' if g else None)
        s.counter(W * .34, D - 1.25, W * .655, 0, front='shop_steel' if g else 'shop_darkwood', top=ALU if g else WHT, till=.86); s.menus((2, 2) if g else (2, 2, 2), W * .42, D - .1, 1.9, .72); i = s.i.go(W * .40, D - 1.2, .96); M = T_('shop_steel'); i.box(M, 0, .05, 0, 1.2, .5, .06); i.box(M, 0, .05, .40, 1.2, .5, .44); [i.box(M, a, .05, .06, a + .03, .5, .40) for a in (0, 1.17)]; s.goodsq('cakes', W * .40 + .03, D - 1.0, 1.02, 1.14)
        s.i.go(W * .40 + 1.5, D - .55, .96).box(T_('shop_bits'), 0, 0, 0, .7, .4, .5, sq(12), sub(sq(12), 0, .1, .1, .4), sub(sq(12), 0, .1, .1, .4)); s.goodsq('jars', W * .72, D - .3, 1.0, 1.0, u=(0, .83)); [s.table(x, y, seat=8 if g else 9) for x, y in ([(3.1, 1.15), (W - 1.3, 1.15), (.95, 3.0)] if g else [(1.0, 1.25), (2.75, 1.25), (1.0, 3.0)])]; s.keeper = (W * .62, D - .36, -90, 'hip' if g else 'stand'); s.guest = (W * .62 + .3, D - 1.75, 90, 'pocket')
        s.goodsq('cakes', W * .4, .28, s.sr + .06, .9, u=(0, .75)) if g else [s.i.go().quad(T_('shop_gingham'), (a, .17, s.sr + .05), (a + 1.18, .17, s.sr + .05), (a + 1.18, .17, .98), (a, .17, .98), (0, 0, 3, 1.1)) for a in (.3, 1.5, 2.7, 3.7)]
    elif kind == 'chips':
        s.room('shop_tilef', 'shop_tilew', tubes=3, e=85, col=(.96, 1, 1)); s.front(ALU, .16, riser='shop_tilew', mull=1.6, posters=[(0, (0, 0, 1, 1), W * .62, 1.2, .6, .72), (6, P1, W * .16 + .35, 1.4, .3, .2)], dp=BLUE)
        i = s.i.go(W * .24, 2.35); w = W * .70; n = round(w / 1.2); [i.box(T_('shop_bits'), j * w / n, 0, 0, (j + 1) * w / n, .75, 1.0, sub(sq(7), 0, 0, 1, .42), sub(sq(7), 0, 0, .2, .4), sub(sq(7), 0, 0, 1, .2)) for j in range(n)]; [i.quad(T_('shop_bits'), (j * w / n + .04, .1, 1.03), ((j + 1) * w / n - .04, .1, 1.03), ((j + 1) * w / n - .04, .2, 1.42), (j * w / n + .04, .2, 1.42), sub(sq(7), 0, .62, 1, 1)) for j in range(n)]; s.tb('shop_steel', W * .24, 2.35, 1.42, W * .24 + w, 2.95, 1.52); s.lights.append((W * .6, 2.2, 1.35, 8, (1, .78, .42), .4))
        s.menus((0, 0, 0) if W < 6.6 else (0, 0, 0, 0), W * .30, D - .1, 1.92, .92); s.fridge(.64, 3.1, 90, w=.9); s.hit(W * .24, 2.33, W * .24 + w, 3.1, 1.5); s.hit(W * .5, D - .6, W * .5 + 2.2, D - .1, 1.75); s.keeper = (W * .42, 3.36, -90, 'stand'); s.guest = (W * .66, 1.85, 90, 'pocket'); s.goodsq('jars', W * .72, 2.4, 1.52, 1.1, u=(0, .9)); s.i.go(W * .5, D - .6).box(T_('shop_steel'), 0, 0, 0, 2.2, .5, 1.75, (0, 0, 3, 2.4))
    elif kind == 'kebab':
        s.room('shop_tilef', 'shop_tilew', tubes=3, e=75, col=(1, .94, .80)); s.front(BRICKR, .16, dp=ALU, mull=1.7, posters=[(1, (0, 0, 1, 1), W * .7, 1.35, .6, .66), (6, P1, W * .14 + .35, 1.4, .3, .2)], riser='shop_tilew'); s.counter(W * .27, 2.2, W * .68, 0, front='shop_steel', top=ALU, till=.82); s.goodsq('pots', W * .30, 2.24, .97, 1.2, h=.342); s.goodsq('pots', W * .30 + 1.2, 2.24, .97, 1.0, u=(.2, 1))
        for k in (0, 1): x = W * .36 + k * .8; s.tb('shop_steel', x - .3, 3.45, .95, x + .3, 3.6, 2.0); s.tb('shop_steel', x - .3, 3.0, .9, x + .3, 3.6, .95); s.cyl(x, 3.2, 1.02, .10, .21, .78, T_('shop_bits'), sq(11)); s.cyl(x, 3.2, .95, .015, .015, 1.1, T_('shop_steel'), (0, 0, 1, 1), 5); s.lights.append((x, 2.85, 1.5, 4, (1, .42, .12), .15))
        s.menus((1, 1, 1), W * .42, D - .1, 1.92, .9); s.fridge(.64, 3.1, 90, ('pop',) * 5, w=1.0); s.hit(W * .36 - .3, 3.0, W * .36 + 1.1, 3.6, 2.0); s.hit(W * .66, D - .6, W * .66 + 1.6, D - .1, 1.0); s.keeper = (W * .36 + 1.6, 3.2, -90, 'folded'); s.guest = (W * .62, 1.75, 90, 'phone'); s.i.go(W * .66, D - .6).box(T_('shop_steel'), 0, 0, 0, 1.6, .5, 1.0, (0, 0, 2, 1.4))
    elif kind == 'barber':
        s.room('shop_lino', 'shop_plaster', 'shop_plaster', tubes=3, e=70, col=(1, .95, .86)); s.front(BLK, .84, transom=2.1, posters=[(3, (0, 0, 1, 1), .5, 1.35, .5, .62), (6, P1, W * .80, 1.4, .3, .2)]); n = int((W - 1.2) / 1.35); 
        for k in range(n):
            x = .75 + k * 1.35; s.pb(s.i.go(), BLK, x - .04, D - .06, 1.0, x + .94, D - .01, 2.24); s.bit(13, x, D - .065, 1.04, x + .9, 2.2); s.tb('shop_darkwood', x - .1, D - .4, .82, x + 1.0, D - .02, .88); s.goodsq('hair', x, D - .25, .88, .9, u=(k * .08, k * .08 + .75)); s.hit(x + .1, D - 1.8, x + .8, D - 1.15, 1.2); i = s.i.go(x + .45, D - 1.45, 0, 0); q = sq(8); B_ = T_('shop_bits'); s.pb(i, ALU, -.28, -.28, 0, .28, .28, .05); s.pb(i, ALU, -.07, -.07, .05, .07, .07, .45, 'td'); i.box(B_, -.28, -.28, .45, .28, .28, .60, sub(q, 0, 0, 1, .2), None, q); i.box(B_, -.27, -.30, .62, .27, -.20, 1.18, q, sub(q, 0, 0, .2, 1), None, back=q); i.box(B_, -.14, -.30, 1.2, .14, -.21, 1.40, sub(q, 0, 0, .5, .3)); [s.pb(i, ALU, a, -.24, .60, a + .06, .24, .82) for a in (-.35, .29)]
        s.menus((3,), W - 1.05, D - .1, 1.45, .7, .8); [s.chair(.38, 1.0 + k * .55, 90, 9) for k in range(3)]; s.counter(W - .75, 2.4, 1.0, -90, front='shop_darkwood', top=BLK, till=.5); s.keeper = (.75 + 1.35 * (n - 1) - .22, D - 1.0, 180, 'hip'); s.guest = (.95, 1.0, 0, 'phone'); s.cyl(W - .13, -.19, 1.55, .06, .06, .62, T_('shop_paints'), sq(WHT), 8)
        for k in range(4): s.cyl(W - .13, -.19, 1.58 + k * .15, .063, .063, .07, T_('shop_paints'), sq(REDP if k % 2 else ROYAL), 8)
    elif kind == 'fone':
        s.room('shop_tilef', 'shop_peg', tubes=3, e=72, col=(.92, .97, 1)); s.front(NAVY, .5, posters=[(5, P2, .6, 1.75, .46, .46), (6, P3, W - 1.0, 1.7, .42, .42)], dp=ALU); shelves(s, L(['phones', 'phones', 'phones', 'phones', 'phones'], ['vapes', 'phones', 'phones', 'phones', 'phones']), bx, D - .43, 0); s.counter(W * .28, 2.45, W * .44, 0, front='shop_steel', top=BLK, till=.7); s.keeper = (W * .5, 3.42, -90, 'phone'); s.guest = (W * .36, 2.0, 90, 'talk'); s.goodsq('phones', W * .30, 2.55, .97, 1.0, h=.3)
        [s.shelf(a, .3, 0, ['phones', 'phones', 'phones'], h=1.75, z0=.5, w=w) for a, w in ((.35, 1.2), (1.6, 1.0 if W > 7 else .8), (W - 1.6, 1.2))]; s.shelf(.43, 1.2, 90, ['phones'] * 5); s.shelf(W - .43, 2.4, -90, ['phones'] * 5)
    elif kind == 'books':
        s.room('shop_darkwood', 'shop_plaster', tubes=2, e=48, col=(1, .84, .58)); s.front(BLUE, .84, transom=2.1); shelves(s, L(['spines'] * 6), bx, D - .4, 0, wood='shop_darkwood', d=.34, h=2.35); [s.shelf(.36, 1.1 + k * 1.2, 90, ['spines'] * 6, wood='shop_darkwood', d=.34, h=2.35) for k in (0, 1)]; [s.shelf(W - .36, 2.3 + k * 1.2, -90, ['spines'] * 6, wood='shop_darkwood', d=.34, h=2.35) for k in (0, 1)]
        s.tb('shop_lamin', 1.1, 1.7, 0, 3.0, 2.5, .72); s.goodsq('covers', 1.15, 1.85, .72, .9, tilt=.1, u=(0, .75)); s.goodsq('covers', 2.05, 1.95, .72, .9, tilt=.1, u=(.25, 1)); s.keeper = (W - 1.9, 3.42, -90, 'stand'); s.guest = (.75, 2.9, 180, 'pocket'); [s.goodsq('covers', .35 + k * 1.22, .35, s.sr + .06, 1.18, tilt=.12) for k in range(int((s.dx - .4) / 1.22))]; s.counter(W - 2.45, 2.45, 1.3, 0, front='shop_darkwood', top=UMBER, till=.55); s.goodsq('covers', W - 2.4, 2.6, .97, .6, tilt=.1, u=(.3, .8))
    elif kind == 'cabs':
        s.room('shop_lino', 'shop_plaster', tubes=2, e=55, col=(1, .93, .72)); s.front(UMBER, .16, dp=ALU, mull=1.8, posters=[(5, P4, W - 1.1, 1.6, .5, .5), (6, P1, W * .14 + .35, 1.4, .3, .2)]); s.tb('shop_lamin', W * .5, 2.6, 0, W, 2.75, 1.05); s.pb(s.i.go(), WHT, W * .5, 2.5, 1.05, W, 2.8, 1.09); s.tb('shop_lamin', W * .5, 2.6, 2.1, W, 2.75, 2.78); [s.pb(s.i.go(), ALU, a, 2.62, 1.09, a + .05, 2.72, 2.1) for a in (W * .5, W * .75, W - .05)]
        s.bit(10, W * .58, D - .02, 1.15, W * .58 + 1.5, 2.25); s.bit(15, W * .28, D - .02, 1.85, W * .28 + .42, 2.27); s.i.go(W * .6, 3.4, .74).box(T_('shop_bits'), 0, 0, 0, .42, .35, .36, sq(12), sub(sq(12), 0, 0, .1, .1)); s.tb('shop_lamin', W * .54, 3.2, .70, W - .1, 3.9, .74); [s.chair(.40 + k * .55, D - .35, 0, 9) for k in range(4)]; [s.chair(W * .5 + .4 + k * .55, 2.25, 0, 8) for k in range(3)]; s.i.go(); s.bit(5, .4, D - .02, 1.3, 1.2, 2.1); s.tb('shop_lamin', W * .5, 2.75, 0, W * .5 + .1, D, 2.78); s.keeper = (W * .64, 3.0, -90, 'phone'); s.guest = (.5, 2.6, 0, 'pocket'); s.chair(W * .86, 3.0, 180, 9)
    elif kind == 'cash':
        s.room('shop_tilef', 'shop_plaster', tubes=3, e=78, col=(.94, .98, 1)); s.front(ROYAL, .5, dbl=True, dp=ALU, posters=[(6, P2, .45, 1.8, .45, .45), (5, P1, W - 1.0, 1.7, .5, .5)]); shelves(s, L(['sacks', 'tins', 'tins', 'cereal', 'clean'], ['sacks', 'pop', 'pop', 'jars', 'tins'], ['sacks', 'clean', 'clean', 'tins', 'cereal']), bx, D - .43, 0, body=ALU); [(s.tb('shop_lamin', a, b, 0, a + 1.2, b + .8, .14), s.goodsq(t, a, b, .14, 1.2), s.goodsq(t, a, b + .02, .48, 1.2), s.goodsq(t, a, b + .04, .82, 1.2), s.pb(s.i.go(), UMBER, a + .02, b + .08, .14, a + 1.18, b + .78, 1.12), s.hit(a, b, a + 1.2, b + .8, 1.2)) for a, b, t in ((.4, 1.3, 'tins'), (.4, 2.75, 'pop'), (W / 2 - .75, 2.2, 'sacks'))]; s.counter(W - 1.35, 3.0, 1.5, -90, till=.5); s.keeper = (W - .4, 2.2, 180, 'folded'); s.guest = (W / 2 - .1, 3.4, 90, 'stand'); s.goodsq('beer', .42, .32, .55, 1.2); s.goodsq('sacks', W - 1.7, .32, .55, 1.2)
    elif kind == 'saffron':
        s.room('shop_lino', 'shop_plaster', tubes=3, e=66, col=(1, .93, .76)); s.front(RUST, .84, transom=2.1, posters=[(5, P2, .5, 1.62, .42, .42)]); shelves(s, L(['sacks', 'spice', 'spice', 'jars', 'spice'], ['sacks', 'jars', 'spice', 'tins', 'jars']), bx, D - .43, 0, wood='shop_lamin'); s.shelf(.43, 1.2, 90, ['spice'] * 5, wood='shop_lamin'); s.counter(W - 1.35, 3.3, 1.5, -90, front='shop_lamin', till=.4, stockf='sweets'); s.keeper = (W - .4, 2.6, 180, 'talk'); s.guest = (W - 2.0, 3.2, 90, 'stand'); s.fridge(.64, 2.5, 90, ('milk', 'pop', 'milk', 'pop', 'pop'))
        [(s.goodsq(t, .3 + k * 1.22, .22, s.sr + .06, 1.2, tilt=.14), s.goodsq(t2, .3 + k * 1.22, .62, s.sr + .36, 1.2, tilt=.14)) for k, (t, t2) in enumerate((('fruit', 'veg'), ('veg', 'fruit'), ('fruit', 'veg'), ('veg', 'fruit'))) if .3 + (k + 1) * 1.22 < s.dx + .1]; s.shelf(2.0, 2.2, 0, ['sacks', 'spice', 'jars'], h=1.3, wood='shop_lamin')
    elif kind == 'tailor':
        s.room('shop_darkwood', 'shop_plaster', tubes=2, e=60, col=(1, .90, .70)); s.front(PURP, .84, transom=2.1); steel = T_('shop_steel')
        for x, y in ((.45, 1.0), (.5, D - .35), (2.0, D - .35)):
            i = s.i.go(x, y); w = 1.5; [i.box(steel, a, -.02, 0, a + .035, .02, 1.65) for a in (0, w - .035)]; i.box(steel, 0, -.02, 1.6, w, .02, 1.64); M, r = stock('clothes'); i.quad(M, (.04, 0, .62), (w - .04, 0, .62), (w - .04, 0, 1.64), (.04, 0, 1.64), sub(r, .0, .02, .52, 1)); i.quad(M, (w - .04, .01, .62), (.04, .01, .62), (.04, .01, 1.64), (w - .04, .01, 1.64), sub(r, .48, .02, 1, 1))
        for x in (2.5, 3.5): s.cyl(x, .75, .0, .14, .03, .06, steel, (0, 0, 1, 1), 8); s.cyl(x, .75, .06, .02, .02, .75, steel, (0, 0, 1, 1), 5); s.cyl(x, .75, .8, .12, .19, .42, T_('denim' if 0 else 'shop_carpet'), (0, 0, 1, .5), 10); s.cyl(x, .75, 1.22, .19, .07, .14, T_('shop_carpet'), (0, 0, 1, .2), 10); s.cyl(x, .75, 1.36, .05, .05, .10, T_('shop_lamin'), (0, 0, .5, .2), 8)
        s.hit(x_, y_ - .15, x_ + 1.5, y_ + .15, 1.65) if 0 else None; [s.hit(x_, y_ - .15, x_ + 1.5, y_ + .15, 1.65) for x_, y_ in ((.45, 1.0), (.5, D - .35), (2.0, D - .35))]; [s.hit(x_ - .2, .55, x_ + .2, .95, 1.4) for x_ in (2.5, 3.5)]; s.keeper = (W * .62 + .8, 3.34, -90, 'stand'); s.guest = (1.2, 2.0, -90, 'hip'); s.counter(W * .62, 2.35, 1.7, 0, front='shop_darkwood', top=BLK, till=.65); s.pb(s.i.go(W * .62 + .3, 2.5, .96), BLK, 0, 0, 0, .42, .16, .08); s.pb(s.i.go(W * .62 + .3, 2.5, .96), BLK, .30, .02, .08, .42, .14, .30); s.pb(s.i.go(W * .62 + .3, 2.5, .96), BLK, 0, .03, .24, .42, .13, .32); s.shelf(W - 1.6, D - .43, 0, ['clothes'] * 4, wood='shop_darkwood')
    elif kind == 'records':
        s.room('shop_darkwood', 'shop_plaster', tubes=2, e=58, col=(1, .86, .62)); s.front(BLK, .84, transom=2.1, posters=[(6, P4, .5, 1.5, .55, .55)]); n = int((W - 1) / 1.2)
        for k in range(n): x = .4 + k * 1.2; [s.goodsq('covers', x, D - .02, 1.3 + j * .42, 1.2, h=.36) for j in (0, 1, 2)]
        for y in (1.2, 2.5): [(s.tb('shop_darkwood', .3 + k * 1.2, y, 0, 1.5 + k * 1.2, y + .7, .62), s.goodsq('records', .3 + k * 1.2, y - .005, .55, 1.2, h=.40), s.goodsq('records', .3 + k * 1.2, y + .35, .62, 1.2, h=.36)) for k in range(int((W - 2.4) / 1.2))]
        s.counter(W - 1.35, 3.3, 1.5, -90, front='shop_darkwood', top=BLK, till=.3); s.keeper = (W - .4, 2.6, 180, 'folded'); s.guest = (1.6, 3.6, -90, 'stand'); [s.goodsq('covers', .35 + k * 1.22, .3, s.sr + .06, 1.18, tilt=.1) for k in range(int((s.dx - .4) / 1.22))]
    elif kind == 'pub':
        s.room('shop_carpet', 'shop_darkwood', 'shop_plaster', tubes=0); s.lights += [(x, 2.0, 2.2, 13, (1, .66, .32), .3) for x in (W * .2, W * .5, W * .8)]; s.front(PLUM, .78, transom=2.0, sr=.72, mull=.9); s.counter(W * .12, 2.6, W * .6, 0, front='shop_darkwood', top=UMBER, till=.8, h=1.1); s.keeper = (W * .5, 3.56, -90, 'stand'); s.guest = (W * .2 + 2.8, 2.1, 90, 'pocket'); shelves(s, [['spirits', 'spirits', 'spirits', 'wine']] * int(W * .6 / 1.2), W * .12, D - .3, 0, wood='shop_darkwood', d=.28, z0=1.0, h=2.45)
        for k in range(3): x = W * .2 + k * .8; s.hit(x - .17, 2.05, x + .17, 2.39, .8); s.cyl(x, 2.22, 0, .16, .02, .05, T_('shop_steel'), (0, 0, 1, 1), 8); s.cyl(x, 2.22, .05, .025, .025, .65, T_('shop_steel'), (0, 0, 1, 1), 5); s.cyl(x, 2.22, .70, .17, .17, .07, T_('shop_bits'), sq(8), 9)
        [s.cyl(W * .3 + k * .12, 2.8, 1.1, .025, .035, .32, T_('shop_paints'), sq([WHT, REDP, YELL, BLK][k], 4, .02), 6) for k in range(4)]; [s.table(x, y, .6, top='shop_darkwood') for x, y in ((1.0, 1.0), (2.7, 1.0), (W - .78, 2.2))]
    return s
