"""The streets: shots I (rooftop over terraces), J (terraces at night), K (high street) and M (club queue) as one walkable place.
Run: blender -b --factory-startup --python shot_s.py.  World axes = Blender X/Y; the high street runs along Y, the viaduct along X at Y 80.5-89.5.
Everything here also writes js/data/streets-map.js: collision boxes, pavement areas and lamps, so the game and the model cannot drift apart."""
import sys, os, math, random, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import treelib; from bl import *; reset(); random.seed(7); HERE_ = os.path.dirname(os.path.abspath(__file__)); objs = []; COL = []; PAVE = []; LAMP = []
T = lambda n, a=False: mat(n, n, alpha=a)
def add(m, **k): objs.append(m.build(**k)); return objs[-1]
def uv(x0, y0, x1, y1, S=512, SY=None): return (x0 / S, 1 - y1 / (SY or S), x1 / S, 1 - y0 / (SY or S))
slate, stock, bits, felt, slab, road, paint, rear, fence, via, gantry = T('slates'), T('stock'), T('roofbits'), T('felt'), T('slabs_hs'), T('road_hs'), T('paint_hs'), T('lit_rear'), T('fence'), T('lit_viaduct'), T('cut_gantry', True); leaf = T('cut_tree', True)
COP, POT, METAL, WOOD = uv(4, 6, 508, 120), uv(4, 132, 508, 380), uv(8, 392, 300, 440), uv(4, 452, 508, 508)
def solid(x, y, w, d, rot, h, z0=0): COL.append([round(v, 3) for v in (x, y, w, d, math.radians(rot), z0, h)])       # centre, size, rotation, bottom, top
def local(x, y, rot, u, v): c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); return x + u * c - v * s, y + u * s + v * c

# --- rows of buildings. Local x runs left to right as you face the front, local y goes into the building
def pots(m, x, y, z, n, s=1):
    for i in range(n):
        px = x + (i - (n - 1) / 2) * .34 * s; r0, r1, h = .13 * s, .10 * s, .55 * s
        for k in range(7): a, b = [2 * math.pi * q / 7 for q in (k, k + 1)]; m.quad(bits, (px + r0 * math.cos(a), y + r0 * math.sin(a), z), (px + r0 * math.cos(b), y + r0 * math.sin(b), z), (px + r1 * math.cos(b), y + r1 * math.sin(b), z + h), (px + r1 * math.cos(a), y + r1 * math.sin(a), z + h), (.06 + .1 * k, POT[1], .15 + .1 * k, POT[3]))
        m.poly(bits, [(px + r1 * .98 * math.cos(2 * math.pi * k / 7), y + r1 * .98 * math.sin(2 * math.pi * k / 7), z + h - .04) for k in range(7)], [(METAL[0] + .01, METAL[1] + .01)] * 7)
def stack(m, x, y, z0, z1, wx=.62, wy=1.5, n=3, along='y'):
    m.box(stock, x - wx / 2, y - wy / 2, z0, x + wx / 2, y + wy / 2, z1, (.1, .1, .1 + wx / 3, .1 + (z1 - z0) / 3), (.3, .1, .3 + wy / 3, .1 + (z1 - z0) / 3), skip='td'); m.box(bits, x - wx / 2 - .07, y - wy / 2 - .07, z1, x + wx / 2 + .07, y + wy / 2 + .07, z1 + .16, COP, COP, COP, skip='d')
    if along == 'x': pots(m, x, y, z1 + .16, n)
    else:
        M0 = m.M.copy(); m.M = M0 @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'); pots(m, 0, 0, z1 + .16, n); m.M = M0
def aerial(m, x, y, z, h=1.6, k=1.):
    t = .022 * k; m.box(bits, x - t, y - t, z, x + t, y + t, z + h, METAL, skip='d'); m.box(bits, x - .55, y - t, z + h - .12, x + .55, y + t, z + h - .12 + 2 * t, METAL)
    for i in range(5): m.box(bits, x - .5 + i * .24, y - .24 + i * .02, z + h - .12, x - .5 + i * .24 + 1.6 * t, y + .24 - i * .02, z + h - .12 + 1.6 * t, METAL)
def roof(m, x0, x1, d, e, r, o=.22, cut=2.5, mid=.5):
    yr = d * mid; L = (x1 - x0) / 4.; s = (r - e) / yr; sl = math.hypot(yr, r - e) / 4.
    m.quad(slate, (x0, -o, e - o * s), (x1, -o, e - o * s), (x1, yr, r), (x0, yr, r), (0, 0, L, sl), cut); m.quad(slate, (x1, d + o, e - o * s), (x0, d + o, e - o * s), (x0, yr, r), (x1, yr, r), (0, 0, L, sl), cut * 1.6); m.box(bits, x0, yr - .1, r - .05, x1, yr + .1, r + .06, METAL, skip='d', cut=6)
    m.quad(bits, (x0, -o - .02, e - o * s - .16), (x1, -o - .02, e - o * s - .16), (x1, -o - .02, e - o * s + .03), (x0, -o - .02, e - o * s + .03), METAL)
def gable(m, x, d, e, r, s, M_=None):                    # s = -1 left end, 1 right end
    P = [(x, 0, 0), (x, d, 0), (x, d, e), (x, d * .5, r), (x, 0, e)]; cut = 2
    for j in range(4):                                    # lower wall in strips for the light, then the triangle
        z0, z1 = e * j / 4, e * (j + 1) / 4
        for i in range(3): y0, y1 = d * i / 3, d * (i + 1) / 3; q = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]; t = [(p[1] / 4, p[2] / 4) for p in q]; m.poly(stock, q if s > 0 else q[::-1], t if s > 0 else t[::-1])
    q = [P[4], P[2], P[3]]; t = [(p[1] / 4, p[2] / 4) for p in q]; m.poly(stock, q if s > 0 else q[::-1], t if s > 0 else t[::-1])
    for a, b in ((P[4], P[3]), (P[3], P[2])):             # coping up the party wall
        (ya, za), (yb, zb) = a[1:], b[1:]; k = .16; X0, X1 = x - .13, x + .13; m.quad(bits, (X0, ya, za + k), (X1, ya, za + k), (X1, yb, zb + k), (X0, yb, zb + k), COP); m.quad(bits, (X0, yb, zb - .05), (X0, ya, za - .05), (X0, ya, za + k), (X0, yb, zb + k), COP); m.quad(bits, (X1, ya, za - .05), (X1, yb, zb - .05), (X1, yb, zb + k), (X1, ya, za + k), COP)
def baywin(m, x, lit):
    b = T('lit_bay'); u0 = 0 if lit else .5; z0, z1, k = .05, 2.62, 1 / 6; a, c, w, dp = x, x + .42, x + 1.95, .62; V = lambda z: z / 3; e = w - .42
    for (p, q, ua, ub) in (((a, 0), (c, -dp), 0, .80), ((c, -dp), (e, -dp), .80, 2.12), ((e, -dp), (w, 0), 2.12, 2.92)): m.quad(b, (*p, z0), (*q, z0), (*q, z1), (*p, z1), (u0 + ua * k, V(z0), u0 + ub * k, V(z1)), 1.4)
    for p, q in (((a - .08, -.025), (c - .05, -dp - .1)), ((c - .05, -dp - .1), (e + .05, -dp - .1)), ((e + .05, -dp - .1), (w + .08, -.025))): m.quad(slate, (*p, z1), (*q, z1), ((a + w) / 2 + (q[0] - (a + w) / 2) * .55, -.025, z1 + .62), ((a + w) / 2 + (p[0] - (a + w) / 2) * .55, -.025, z1 + .62), (0, 0, .4, .2)); m.quad(bits, (*p, z1 - .1), (*q, z1 - .1), (*q, z1 + .02), (*p, z1 + .02), COP)
def row(name, x, y, rot, n, kind, w=None, sheets='abc', d=7.6, cutf=2.0, ends=(1, 1), detail=2, chim=True, seed=1, bays=True, col=True, lits=None):
    """a terrace of n houses; kind 3 = three storeys with stone ground floor, 2 = two storeys with bay windows"""
    r = random.Random(seed); m = Mesh('row_' + name).at(x, y, 0, rot); w = w or (4.4 if kind == 3 else 4.6); e, rg = (7.3, 9.6) if kind == 3 else (5.6, 7.9); L = n * w; pre = 'lit_terr3_' if kind == 3 else 'lit_terr2_'
    for i in range(n):
        t = T(pre + sheets[(i // 2 * (1 if n < 8 else 1) + seed) % len(sheets)]); h = i % 2 * .5; X0 = i * w; m.quad(t, (X0, 0, 0), (X0 + w, 0, 0), (X0 + w, 0, e), (X0, 0, e), (h, 0, h + .5, 1), cutf)
        if kind == 2 and bays: baywin(m, X0 + .5 * w / 4.6, (lits[i % len(lits)] if lits else r.random() < .4))
        if chim: stack(m, X0 + (0 if i else .32), d * .5 - .1, rg - .9, rg + 1.25, n=3 if detail < 2 else r.choice((3, 4, 4)))
        if i and detail: gb = i * w; [m.box(bits, gb - .13, 0, 0, gb + .13, .01, .01, COP) if 0 else None]
        if i and detail > 1:
            for ya, za, yb, zb in ((-.1, e - .05, d * .5, rg), (d * .5, rg, d + .1, e - .05)): k = .17; m.quad(bits, (gb - .13, ya, za + k), (gb + .13, ya, za + k), (gb + .13, yb, zb + k), (gb - .13, yb, zb + k), COP); m.quad(bits, (gb - .13, yb, zb - .1), (gb - .13, ya, za - .1), (gb - .13, ya, za + k), (gb - .13, yb, zb + k), COP); m.quad(bits, (gb + .13, ya, za - .1), (gb + .13, yb, zb - .1), (gb + .13, yb, zb + k), (gb + .13, ya, za + k), COP)
        if detail > 1 and r.random() < .45: aerial(m, X0 + (.0 if i else .32), d * .5 - .6, rg + 1.4, 1.5, 1.2)
        if i % 2 == 0: m.quad(rear, (min(L, X0 + 2 * w), d, 0), (X0, d, 0), (X0, d, e), (min(L, X0 + 2 * w), d, e), (0, 0, 1 if X0 + 2 * w <= L + .01 else .5, 1), 3.5)
    if chim: stack(m, L - .32, d * .5 - .1, rg - .9, rg + 1.25)
    roof(m, 0, L, d, e, rg); gable(m, 0, d, e, rg, -1); gable(m, L, d, e, rg, 1); add(m)
    if col:
        cx, cy = local(x, y, rot, L / 2, d / 2); solid(cx, cy, L, d, rot, rg)
        if kind == 2 and bays:
            for i in range(n): cx, cy = local(x, y, rot, i * w + 1.47, -.3); solid(cx, cy, 1.5, .62, rot, 3)
def ang(x0, y0, x1, y1): return math.degrees(math.atan2(y1 - y0, x1 - x0))
# --- J: the terraces under the camera
row('j1', 96.6, 2.6, ang(96.6, 2.6, 85.1, 28.2), 6, 2, w=4.67, seed=0, d=8, lits=(0, 0, 1, 0, 0, 1)); row('j2', 79.5, 30.8, ang(79.5, 30.8, 68.8, 59.5), 6, 2, w=5.1, seed=1, d=8.5, lits=(0, 1, 0, 0, 1, 0)); row('j3', 40.4, 27.4, ang(40.4, 27.4, 46.9, 63), 8, 2, w=4.52, seed=2, lits=(1, 0, 1, 1, 0))
row('j4', 91.3, 28.4, ang(91.3, 28.4, 101.6, 5.5), 6, 2, w=4.2, seed=3, d=7); row('j5', 81.1, 53.8, ang(81.1, 53.8, 90.2, 34.2), 5, 2, w=4.32, seed=4, d=7)
a2, a1 = ang(79.5, 30.8, 68.8, 59.5), ang(96.6, 2.6, 85.1, 28.2); row('j6', *local(79.5, 30.8, a2, 30.6, 17), a2 + 180, 6, 2, w=5.1, seed=5, d=8.5, bays=False, lits=(1, 0, 0)); row('j7', *local(96.6, 2.6, a1, 28.02, 16), a1 + 180, 6, 2, w=4.67, seed=6, d=8, bays=False)
# --- I: three-storey terraces
aN = ang(157, 18.88, 164.86, 16.66); row('i1', 157, 18.88, aN, 7, 3, seed=0, d=8, sheets='abc', cutf=1.6); aF = ang(140.4, 24.8, 148.46, 40.2) if 0 else math.degrees(math.atan2(.884, .467)); row('i2', 140.3, 24.7, aF, 10, 3, seed=1, d=8, sheets='bcab'); row('i3', 172.5, 64, aF + 180, 6, 3, seed=2, d=8)
row('i4', 112, 31.5, aN, 5, 3, seed=1, d=7.5); row('i5', 152.4, 7.2, aN + 180, 10, 3, seed=2, d=8); row('arch1', 158, 66, 180, 16, 2, seed=2, d=7.6, detail=1); row('arch2', 178, 66, 180, 2, 2, seed=1, detail=1)
# --- far rows beyond the viaduct
for k, (yy, x0, n, kd) in enumerate(((101, 24, 36, 2), (124, 30, 34, 3), (150, 24, 34, 2), (182, 26, 30, 3))): row('far%d' % k, x0, yy, 0, n, kd, seed=k, detail=0, bays=False, cutf=0, col=False)

# --- the high street: shop bays
def shopbay(m, x, w, H, up, sf, d=9, e_=None, sh=3.4):
    if up: m.quad(T(up), (x, 0, sh), (x + w, 0, sh), (x + w, 0, H), (x, 0, H), (0, 0, 1, 1), 1.8)
    m.quad(T(sf), (x, 0, 0), (x + w, 0, 0), (x + w, 0, sh if up else H), (x, 0, sh if up else H), (0, 0, 1, 1), 1.3)
FRONTS = []
def street(name, x, y, rot, bays, d=9, pitch=1.6, lamps=()):
    m = Mesh('hs_' + name).at(x, y, 0, rot); X_ = 0
    for i, (w, H, up, sf) in enumerate(bays):
        if sf.startswith('lit_shop_') and 'shut' not in sf: FRONTS.append((*local(x, y, rot, X_, 0)[:2], sf[9:]))
        shopbay(m, X_, w, H, up, sf, d); roof(m, X_, X_ + w, d, H, H + pitch, o=.16, cut=3.5); m.quad(rear, (X_ + w, d, 0), (X_, d, 0), (X_, d, H), (X_ + w, d, H), (0, 0, .85, 1), 4)
        if up: m.box(bits, X_, -.16, sh_ - .02, X_ + w, 0, sh_ + .1, COP, skip='b', cut=2.5)
        nx = bays[i + 1][1] if i + 1 < len(bays) else 0; pv = bays[i - 1][1] if i else 0
        for xx, o, s in ((X_ + w, nx, 1), (X_, pv, -1)):
            if o < H: q = [(xx, 0, o), (xx, d, o), (xx, d, H), (xx, d / 2, H + pitch), (xx, 0, H)]; t = [(p[1] / 4, p[2] / 4) for p in q]; m.poly(stock, q if s > 0 else q[::-1], t if s > 0 else t[::-1])
        stack(m, X_ + w - .35, 1.0, H - .1, H + (1.55 if i % 3 else 1.9), .75, 1.35, 3); 
        if i % 2 == 0: aerial(m, X_ + w - .35, 1.7, H + 1.6, 1.7, 1.0)
        X_ += w
    add(m); cx, cy = local(x, y, rot, X_ / 2, d / 2); solid(cx, cy, X_, d, rot, 10); return X_
sh_ = 3.4; U = lambda k: 'lit_upper_' + k; TURN = {}
def F_(k):
    """every other cab office, tailor, bookshop... is the second one of its trade, with its own room"""
    k = {'cafe': 'dots'}.get(k, k)
    if k in ('cabs', 'tailor', 'saffron', 'books', 'cash', 'dots'): TURN[k] = TURN.get(k, 0) + 1; k += '2' if TURN[k] % 2 == 0 else ''
    return 'lit_shop_' + k
E = [(7.5, 7.9, U('b'), F_('cabs')), (7.5, 7.6, U('a'), F_('tailor')), (7.5, 7.9, U('d'), F_('shut0')), (7.5, 7.4, U('c'), F_('saffron')), (7.5, 7.8, U('b'), F_('books')), (3.9, 7.0, None, 'lit_passage'), (8.4, 7.4, None, 'lit_pub'), (6.7, 7.8, None, 'lit_records'), (8.87, 7.6, U('d'), F_('cash')), (7.5, 7.5, U('a'), F_('shut1')), (7.5, 7.8, U('c'), F_('cafe'))]
street('east_k', 10, 66.4, -90, E)
rnd = ['cash', 'tailor', 'shut0', 'saffron', 'cabs', 'shut1', 'books', 'cafe', 'shut0', 'cash', 'tailor', 'saffron', 'cabs']; N_ = [(13.4, 9.2, None, 'lit_club'), (7.0, 9.1, U('c'), 'lit_shop_kebab')] + [(7.5, (9.6, 9.9, 9.4, 9.8, 10.1, 9.5)[i % 6], U('dbacbd'[i % 6]), F_(k)) for i, k in enumerate(rnd)]
street('east_m0', 10, 228, -90, [(7.5, 9.0, U('a'), F_('shut1')), (7.5, 9.3, U('c'), F_('cafe'))]); street('east_m', 10, 213, -90, N_[:8]); street('east_m2', 10, 213 - sum(b[0] for b in N_[:8]), -90, N_[8:])
W1 = [(7.5, (7.8, 7.4, 8.0, 7.6)[i % 4], U('bacd'[i % 4]), F_(k)) for i, k in enumerate(['cafe', 'shut0', 'cash', 'saffron', 'tailor', 'shut1', 'books', 'cabs', 'shut0', 'cafe', 'cash', 'saffron'])]; street('west_k', -4.8, -14, 90, W1[:6]); street('west_k2', -4.8, 31, 90, W1[6:]); W2 = [(7.5, (9.4, 9.8, 9.2, 10)[i % 4], U('dcab'[i % 4]), F_(k)) for i, k in enumerate(['tailor', 'shut1', 'cabs', 'cash', 'shut0', 'saffron', 'books', 'cafe', 'shut1'] * 2)]; street('west_m', -4.8, 92, 90, W2[:9]); street('west_m2', -4.8, 159.5, 90, W2[9:])
# --- pub lanterns and hanging baskets, club awning and doorway
m = Mesh('prop_pub'); gl = T('glow_lantern')
for y in (24.7, 17.0):
    m.box(bits, 9.35, y - .03, 3.72, 10, y + .03, 3.78, METAL); m.box(gl, 9.22, y - .17, 3.1, 9.56, y + .17, 3.66, (0, 0, .5, 1)); X_, Y_ = 9.5, y + (-.75 if y > 20 else .75)
    for j, (z0, z1, r0, r1) in enumerate(((2.35, 2.6, .1, .30), (2.6, 2.95, .30, .36), (2.95, 3.12, .36, .16))):
        for i in range(8): a, b = [2 * math.pi * k / 8 for k in (i, i + 1)]; p = lambda t, r, z: (X_ + r * math.cos(t), Y_ + r * math.sin(t), z); m.quad(T('foliage_hs'), p(a, r0, z0), p(b, r0, z0), p(b, r1, z1), p(a, r1, z1), (.1 * i, .3 * j, .1 * i + .12, .3 * j + .3))
    m.box(bits, X_ - .012, Y_ - .012, 3.1, X_ + .012, Y_ + .012, 3.72, METAL)
add(m); m = Mesh('prop_club'); aw = T('lit_awning'); Yc = lambda s: 213 - s; blk = (.02, .02, .05, .05); x0 = 9.0; A0, A1, Az0, Az1 = 3.8, 5.85, 2.55, 3.17
e = lambda s_, x, z: (x, Yc(s_), z)
m.quad(aw, e(A0, x0, Az0), e(A1, x0, Az0), e(A1, x0, Az1), e(A0, x0, Az1)); m.quad(aw, e(A0, 10, Az0), e(A0, x0, Az0), e(A0, x0, Az1), e(A0, 10, Az1), blk); m.quad(aw, e(A1, x0, Az0), e(A1, 10, Az0), e(A1, 10, Az1), e(A1, x0, Az1), blk); m.quad(aw, e(A0, x0, Az1), e(A1, x0, Az1), e(A1, 10, Az1), e(A0, 10, Az1), blk); m.quad(aw, e(A0, 10, Az0), e(A1, 10, Az0), e(A1, x0, Az0), e(A0, x0, Az0), blk)
rw = T('clubred'); p_ = (.6, 0, .98, 1); [m.quad(rw, e(a, 9.95, zz0), e(b, 9.95, zz0), e(b, 9.95, zz1), e(a, 9.95, zz1), p_, .5) for a, b, zz0, zz1 in ((4.2, 5.4, .05, 2.6), (6.7, 7.7, .05, 2.6), (5.4, 6.7, 2.42, 2.6))]
m.quad(rw, e(5.62, 9.93, .05), e(6.7, 9.93, .05), e(6.7, 9.93, 2.42), e(5.62, 9.93, 2.42), (.02, 0, .5, 1), .5); m.quad(aw, e(5.4, 9.93, .05), e(5.62, 9.93, .05), e(5.62, 9.93, 2.42), e(5.4, 9.93, 2.42), blk)
m.box(T('glow_redstrip'), 9.0, Yc(5.05), 2.42, 9.07, Yc(3.95), 2.49); add(m)

# streets south and east of the walkable part, only ever seen over the roofs
for k, (yy, xe, n, kd) in enumerate(((-42, 226, 36, 2), (-42, 330, 21, 3), (-66, 232, 36, 3), (-66, 330, 20, 2), (-92, 226, 34, 2), (-92, 330, 21, 2), (-124, 232, 36, 3), (-124, 60, 30, 2), (-166, 300, 40, 2), (-166, 100, 36, 3))): row('far_s%d' % k, xe, yy, 180, n, kd, seed=k + 3, detail=0, bays=False, cutf=0, col=False)
# --- ground: everything below pavement level is one road sheet; pavements and yards sit 13 cm above it
RZ = -.08
def G(M_, x0, y0, x1, y1, z, s, c): m.quad(M_, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0 / s, y0 / s, x1 / s, y1 / s), c)
m = Mesh('ground_hs'); G(road, -1, -16, 8, 90, RZ, 5, 1.6); add(m); m = Mesh('ground_hs2'); G(road, -1, 90, 8, 230, RZ, 5, 1.6); add(m)
m = Mesh('ground_ter'); G(road, 8, 66, 192, 92, RZ, 5, 2.6); G(road, 38, -4, 66, 66, RZ, 5, 2.6); G(road, 66, -4, 106, 66, RZ, 5, 1.25); G(road, 106, -4, 192, 66, RZ, 5, 1.9); add(m); m = Mesh('ground_far'); G(felt, 19, 89.5, 330, 420, -.1, 6, 40); G(felt, -400, 230, 19, 420, -.1, 6, 40); G(felt, -400, -30, -13, 230, -.1, 6, 40); G(felt, 19, -40, 38, 66, -.1, 6, 12); G(felt, 38, -40, 330, -4, -.1, 6, 30); G(felt, 192, -4, 330, 90, -.1, 6, 30); G(felt, -700, -640, 760, -40, -.1, 6, 80); G(felt, -400, -40, 19, -30, -.1, 6, 40); G(felt, 330, -40, 760, 420, -.1, 6, 80); add(m)
def pave(name, kerb, back, tex=None, cut=.9, s=3.0, z=.05, face=True):
    """pavement between two polylines of equal length; kerb is on the road side, walking along it the pavement is on the left"""
    global m; m = Mesh('pave_' + name); tx = tex or slab; K = uv(4, 262, 508, 380); acc = 0
    flip = (kerb[1][0] - kerb[0][0]) * (back[0][1] - kerb[0][1]) - (kerb[1][1] - kerb[0][1]) * (back[0][0] - kerb[0][0]) < 0
    def fc(M__, p, t): m.poly(M__, p[::-1] if flip else p, t[::-1] if flip else t)
    for (a, b, c_, d_) in zip(kerb, kerb[1:], back[1:], back):
        L = math.dist(a, b); PAVE.append([round(v, 2) for v in (*a, *b, *c_, *d_)]); a, b, c_, d_ = map(Vector, (a, b, c_, d_)); D_ = max((d_ - a).length, (c_ - b).length); nu, nv = max(1, math.ceil(L / cut)), max(1, math.ceil(D_ / cut)); ax = (b - a) / L; ay = Vector((-ax.y, ax.x)) * (-1 if flip else 1); P = lambda i, j: (a.lerp(b, i / nu)).lerp(d_.lerp(c_, i / nu), j / nv)
        kw = .16 / D_; U = lambda p: (((p - a).dot(ax) + acc) / s, (p - a).dot(ay) / s)
        for i in range(nu):
            for j in range(nv): q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; fc(tx, [(*p, z) for p in q], [U(p) for p in q])
            if face:
                p, q = a.lerp(b, i / nu), a.lerp(b, (i + 1) / nu); t0, t1 = (acc + L * i / nu) / 2.4, (acc + L * (i + 1) / nu) / 2.4; k0, k1 = p + ay * .15, q + ay * .15
                fc(paint, [(*p, RZ), (*q, RZ), (*q, z + .002), (*p, z + .002)], [(t0, K[1]), (t1, K[1]), (t1, K[1] + .1), (t0, K[1] + .1)]); fc(paint, [(*p, z + .004), (*q, z + .004), (*k1, z + .004), (*k0, z + .004)], [(t0, K[1] + .1), (t1, K[1] + .1), (t1, K[3]), (t0, K[3])])
        acc += L
    add(m)
# high street: east kerb steps out under the bridge; west pavement; the gap for Arch Row
pave('e_k', [(6.2, 71.0), (6.2, 40), (6.2, 8), (6.2, -16)][::-1] if 0 else [(6.2, 71), (6.2, 8), (6.2, -16)], [(10, 71), (10, 8), (10, -16)][:3], s=2.75) if 0 else None
def rpave(name, x0, y0, x1, y1, side, **k):              # rectangle; side = which edge is the kerb: w, e, n, s
    e = {'w': ([(x0, y1), (x0, y0)], [(x1, y1), (x1, y0)]), 'e': ([(x1, y0), (x1, y1)], [(x0, y0), (x0, y1)]), 's': ([(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)]), 'n': ([(x1, y1), (x0, y1)], [(x1, y0), (x0, y0)])}[side]; pave(name, *e, **k)
rpave('e_k', 6.2, -16, 10, 71, 'w', cut=1.0, s=2.75); rpave('e_b', 6.9, 79.5, 10, 92, 'w', cut=1.2); rpave('e_m', 7.7, 92, 10, 230, 'w', cut=.8, s=2.75); rpave('w_k', -4.8, -16, -1, 230, 'e', cut=1.3)
rpave('arch_n', 10, 78, 190, 80.6, 's', cut=2.2); rpave('arch_s1', 10, 68, 47, 71, 'n', cut=2.2); rpave('arch_s2', 55, 66, 63, 71, 'n', cut=2.2); rpave('arch_s3', 82, 66, 160, 71, 'n', cut=2.2); rpave('arch_s4', 170.5, 66, 190, 71, 'n', cut=2.2); rpave('hsback', 10, 66.4, 38, 68, 'n', face=False, cut=4)
Lk = [(68.0, 71), (70.02, 66), (73.45, 57.5), (85.35, 32.5), (100.4, 1.0)]; Lb = [(63, 71), (63, 66), (68.8, 59.4), (79.5, 30.8), (97.4, 1.0)]; pave('jl', Lk, Lb, cut=.85); pave('jr1', [(100.0, 5.5), (90.1, 27.6)][:2], [(101.6, 5.5), (91.3, 28.3)], cut=.85) if 0 else pave('jr1', [(102.2, .8), (90.05, 28.0)], [(103.6, 1.4), (91.4, 28.4)], cut=.9); pave('jr2', [(89.0, 33.6), (77.75, 57.2), (72.8, 71)], [(90.2, 34.2), (81.1, 53.8), (82, 71)], cut=.9)
rpave('j3', 46.0, 26, 49.6, 71, 'e', cut=1.6); m_ = lambda x, y, r, u, v: local(x, y, r, u, v)
pI = lambda u, v: local(157, 18.88, aN, u, v); pave('i_n', [pI(-6.6, -3), pI(31.5, -3)], [pI(-6.6, 0), pI(31.5, 0)], cut=.8); pave('i_nw', [pI(-48, -2.4), pI(-16.6, -2.4)], [pI(-48, 0), pI(-16.6, 0)], cut=1.4); pave('i_s', [pI(28.5, -9.2), pI(-47, -9.2)], [pI(28.5, -18), pI(-47, -12.9)], cut=1.6)
pF = lambda u, v: local(140.3, 24.7, aF, u, v); pave('f_w', [pF(0, -2), pF(46, -2)], [pF(0, 0), pF(46, 0)], cut=1.2); pave('f_e', [pF(47, -7.2), pF(-1, -7.2)], [pF(47, -9.6), pF(-1, -9.6)], cut=1.3)
# --- a cross road at each end of the high street, so traffic can turn off out of sight; people stop at the barriers
m = Mesh('ground_far_under'); G(road, -52, -31, 330, 420, -.22, 5, 60); add(m); m = Mesh('ground_ends'); G(road, -52, -30, 56, -16, RZ, 5, 2.4); G(road, -52, 230, 56, 243, RZ, 5, 2.4); add(m)
rpave('xs_n1', 10, -17.6, 52, -16, 'n', cut=2.4) if 0 else None
rpave('xs_e', 10, -17.6, 52, -13.9, 's', cut=2.4); rpave('xs_w', -50, -17.6, -4.8, -13.9, 's', cut=2.4); rpave('xs_s', -50, -31, 52, -28.6, 'n', cut=2.4); rpave('xn_e', 10, 227.9, 52, 231.6, 'n', cut=2.4); rpave('xn_w', -50, 226.9, -4.8, 231.6, 'n', cut=2.4); rpave('xn_n', -50, 240.4, 52, 243, 's', cut=2.4)
row('xs1', 19, -15.8, 0, 7, 2, seed=3, detail=1); row('xs2', -46.2, -15.8, 0, 7, 2, seed=4, detail=1); row('xn1', 51.2, 229.8, 180, 7, 2, seed=5, detail=1); row('xn2', -13.8, 229.8, 180, 7, 2, seed=6, detail=1)
street('xs', 24, -31, 180, [(7.5, (7.8, 7.4, 8.0, 7.6)[i % 4], U('cadb'[i % 4]), F_(k)) for i, k in enumerate(['shut0', 'saffron', 'cafe', 'tailor', 'cash', 'cabs'])]); row('xs3', 51.6, -31, 180, 6, 2, seed=7, detail=1); row('xs4', -21, -31, 180, 6, 2, seed=8, detail=1)
street('xn', -21, 243, 0, [(7.5, (9.2, 8.6, 9.4, 8.8)[i % 4], U('bdac'[i % 4]), F_(k)) for i, k in enumerate(['books', 'cash', 'shut1', 'cafe', 'cabs', 'saffron'])]); row('xn3', 24, 243, 0, 6, 2, seed=9, detail=1); row('xn4', -48.6, 243, 0, 6, 2, seed=2, detail=1)
m = Mesh('prop_barriers')
for x0, x1, y in ((6.3, 9.95, -12.72), (-4.75, -1.1, -12.72), (7.8, 9.95, 220.2), (-4.75, -1.1, 220.2)):
    n = 8; w = (x1 - x0) / n; solid((x0 + x1) / 2, y, x1 - x0 + .3, .3, 0, 3)
    for z in (.42, .82):
        for i in range(n): m.box(T('clubred') if i % 2 else paint, x0 + i * w, y - .03, z, x0 + (i + 1) * w, y + .03, z + .2, (.6, .1, .8, .3) if i % 2 else uv(150, 150, 300, 230), (.6, .1, .7, .3), (.6, .1, .7, .3), cut=2)
    for x in (x0 + .15, (x0 + x1) / 2, x1 - .15): m.box(bits, x - .035, y - .05, .05, x + .035, y + .05, 1.05, METAL); m.box(bits, x - .05, y - .28, .05, x + .05, y + .28, .1, METAL)
add(m); solid(2.6, -12.72, 7.4, .3, 0, 3); solid(3.35, 220.2, 9.0, .3, 0, 3)   # invisible across the carriageway: only cars pass
# --- painted lines, drains
m = Mesh('decal_lines'); ye, wh = uv(8, 8, 500, 118), uv(8, 136, 500, 246); z = RZ + .012
def line(x0, y0, x1, y1, w, r=ye, c=1.8): d = Vector((x1 - x0, y1 - y0)); L = d.length; d /= L; n = Vector((-d.y, d.x)) * w / 2; q = lambda x, y, s: (x + n.x * s, y + n.y * s, z); m.quad(paint, q(x0, y0, -1), q(x1, y1, -1), q(x1, y1, 1), q(x0, y0, 1), (r[0], r[1] + .06, r[0] + min(.96, L / 60), r[1] + .16), c)
for y in range(-14, 70, 14): line(5.94, y, 5.94, min(70, y + 14), .085); line(5.70, y, 5.70, min(70, y + 14), .085); line(-.74, y, -.74, y + 14, .085); line(-.5, y, -.5, y + 14, .085)
for y in range(92, 228, 14): line(7.3, y, 7.3, y + 14, .12); line(-.74, y, -.74, y + 14, .085); line(-.5, y, -.5, y + 14, .085)
for i in range(-3, 19): line(2.6, 4.6 + i * 3.6 - .6, 2.6, 4.6 + i * 3.6 + .8, .13, wh, 1)
for i in range(38): line(3.3, 92 + i * 3.6, 3.3, 93.6 + i * 3.6, .12, wh, 1)
m.quad(paint, (5.55, 9.0, z), (6.1, 9.0, z), (6.1, 9.45, z), (5.55, 9.45, z), uv(4, 390, 124, 508)); m.quad(paint, (3.7, 7.2, z), (4.3, 7.2, z), (4.3, 7.8, z), (3.7, 7.8, z), uv(134, 390, 250, 508)); add(m)

# --- the viaduct, its bridge over the high street, tracks and gantries
YF, YB, ZT, ZD = 80.6, 89.4, 10.7, 9.85; m = Mesh('viaduct_w')
def span(x0, x1):
    global m; m = Mesh('viaduct_%d' % x0); n = round((x1 - x0) / 18)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; m.quad(via, (a, YF, 0), (b, YF, 0), (b, YF, ZT), (a, YF, ZT), (0, 0, 1, 1), 2.4); m.quad(via, (b, YB, 0), (a, YB, 0), (a, YB, ZT), (b, YB, ZT), (0, 0, 1, 1), 5)
        for c in (0, .5, 1) if i == n - 1 else (0, .5): px = a + (b - a) * c; m.box(stock, px - .45, YF - .35, 0, px + .45, YF, 9.0, (0, 0, .22, 2.2), skip='bd', cut=2.4)
    for y0, y1 in ((YF - .06, YF + .4), (YB - .4, YB + .06)): m.box(bits, x0, y0, ZT, x1, y1, ZT + .12, COP, skip='d', cut=9)
    m.quad(stock, (x1, YF + .4, ZD), (x0, YF + .4, ZD), (x0, YF + .4, ZT), (x1, YF + .4, ZT), (0, 0, (x1 - x0) / 4, .2), 9); m.quad(stock, (x0, YB - .4, ZD), (x1, YB - .4, ZD), (x1, YB - .4, ZT), (x0, YB - .4, ZT), (0, 0, (x1 - x0) / 4, .2), 9); G(felt, x0, YF, x1, YB, ZD, 4, 9)
    for x, s in ((x0, -1), (x1, 1)): q = [(x, YF, 0), (x, YB, 0), (x, YB, ZT), (x, YF, ZT)]; m.poly(stock, q if s > 0 else q[::-1], [(0, 0), (2.2, 0), (2.2, 2.7), (0, 2.7)] if s > 0 else [(0, 2.7), (2.2, 2.7), (2.2, 0), (0, 0)])
    for y in (82.3, 83.75, 86.25, 87.7): m.box(bits, x0, y - .05, ZD, x1, y + .05, ZD + .13, METAL, skip='d', cut=20)
    add(m); solid((x0 + x1) / 2, 85, x1 - x0, YB - YF, 0, ZT)
span(-94.8, -4.8); span(10, 190); span(190, 298)
m = Mesh('viaduct_bridge'); gd = uv(8, 392, 508, 444)
for y in (YF - .1, YB + .1): m.box(bits, -5, y - .15, 7.8, 10.2, y + .15, 10.75, gd, gd, gd, cut=2.5); [m.box(bits, x - .06, y - .24, 7.85, x + .06, y + .24, 10.6, METAL) for x in (-3, -1, 1, 3, 5, 7, 9)]
m.box(bits, -5, YF, 7.9, 10.2, YB, ZD, gd, gd, gd, cut=3); add(m); [solid(x, 85, .4, 8.8, 0, 7.8) for x in ()]
m = Mesh('viaduct_gantry')
for x in range(-80, 290, 23):
    if -7 < x < 13: continue
    for y in (YF + .15, YB - .15): m.box(bits, x - .11, y - .11, 9.0, x + .11, y + .11, 15.2, METAL, skip='d')
    m.quad(gantry, (x, YF, 14.3), (x, YB, 14.3), (x, YB, 15.2), (x, YF, 15.2), (0, 0, 2, 1)); [m.box(bits, x - .05, y - .05, 13.6, x + .05, y + .05, 14.4, METAL) for y in (83, 87)]
add(m)

# --- shot I: flat roof with parapet, chimney, neighbour wall, fire escape, fence
R0 = (158.75, 1.28); rR = -9.9; m = Mesh('roof_flat').at(*R0, 0, rR); RW, RD, z0, zp = 23, 16, 9.3, 9.82
def topq(M_, x0, y0, x1, y1, z, s, c): m.quad(M_, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0 / s, y0 / s, x1 / s, y1 / s), c)
topq(felt, 0, -RD, RW, 0, z0, 5, 1.1)
for a, b, n in (((0, 0), (RW, 0), 'b'), ((RW, -RD), (0, -RD), 'f')): m.quad(rear, (b[0], b[1], 0), (a[0], a[1], 0), (a[0], a[1], zp), (b[0], b[1], zp), (0, 0, 2.5, 1), 3)
m.quad(stock, (0, 0, 0), (0, -RD, 0), (0, -RD, zp), (0, 0, zp), (0, 0, 4, 2.5), 3); m.quad(stock, (RW, -RD, 0), (RW, 0, 0), (RW, 0, zp), (RW, -RD, zp), (0, 0, 4, 2.5), 3)
pt = .32
for q in ((0, -pt, RW - 1.6, 0), (0, -RD, RW, -RD + pt), (0, -RD, pt, 0), (RW - pt, -RD, RW, 0)): m.box(T('coping_dark'), q[0] - .025 * (q[0] == 0), q[1] - .025 * (q[1] == -RD), z0, q[2] + .025 * (q[2] == RW), q[3] + .025 * (q[3] == 0), zp + .02, (0, 0, 6, 1), (0, 0, 6, 1), (0, 0, 6, 1), skip='d', cut=1.4); c = m.M @ Vector(((q[0] + q[2]) / 2, (q[1] + q[3]) / 2, 0)); solid(c.x, c.y, q[2] - q[0], q[3] - q[1], rR, zp + 1.6, 0)
c = m.M @ Vector((RW / 2, -RD / 2, 0)); solid(c.x, c.y, RW, RD, rR, z0); add(m)
m = Mesh('roof_stack').at(161.32, 1.85, 0, -12); tg = T('lit_chimtag'); m.box(tg, -1.15, -1.35, z0, .85, -.25, 10.45, (0, .1, 1, .95), (0, .1, .5, .95), skip='tdlrb', cut=1); m.box(stock, -1.15, -1.35, z0, .85, -.25, 10.45, (0, 0, .5, .3), (0, 0, .28, .29), skip='tdf', cut=1); m.box(T('coping_dark'), -1.24, -1.44, 10.45, .94, -.16, 10.67, (0, 0, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1), skip='d'); M0 = m.M.copy(); m.M = M0 @ Matrix.Translation((-.15, -.8, 0)); pots(m, 0, 0, 10.67, 3, 1.1); m.M = M0; c = m.M @ Vector((-.15, -.8, 0)); solid(c.x, c.y, 2.1, 1.2, -12, 12); m.box(bits, -1.62, -1.55, z0, -1.55, -1.48, 14.2, METAL); add(m)
m = Mesh('roof_seats')
for x, y, r in ((163.45, -2.0, 10), (164.25, -1.75, -28)): m.at(x, y, 0, r); m.box(bits, -.26, -.18, z0, .26, .22, z0 + .40, WOOD, WOOD, WOOD, skip='d'); solid(x, y, .5, .4, r, z0 + .4, z0)
m.at(163.85, -2.55, 0, -8); m.box(T('boombox'), -.32, -.09, z0, .32, .09, z0 + .34, (0, 0, 1, 1), (0, 0, .1, .1), (0, 0, .1, .1), skip='d'); m.box(bits, -.22, -.02, z0 + .34, .22, .02, z0 + .42, METAL, skip='d'); add(m)
m = Mesh('roof_neighbour').at(158.6, 7.55, 0, 174); m.box(T('coping_dark'), 0, 0, 0, 14, 6.6, 9.45, (0, 0, 7, 9), (0, 0, 3, 9), skip='td', cut=2.5); m.box(felt, -.1, -.1, 9.45, 14.1, .3, 9.62, COP, skip='d', cut=3); m.box(felt, -.1, 0, 9.45, .3, 6.7, 9.62, COP, skip='d', cut=3); m.quad(felt, (.3, .3, 9.3), (14, .3, 9.3), (14, 6.6, 9.3), (.3, 6.6, 9.3), (0, 0, 2.6, 1.2), 3); c = m.M @ Vector((7, 3.3, 0)); solid(c.x, c.y, 14, 6.6, 174, 9.6); add(m)
m = Mesh('roof_escape').at(*R0, 0, rR); ns = 47; x1 = RW - 1.6; x0 = x1 - ns * .30
for i in range(ns):
    X_, Z_ = x0 + i * .30, (i + 1) * z0 / ns; m.box(bits, X_, .06, Z_ - .06, X_ + .32, 1.2, Z_, METAL, skip='d' if 0 else ''); c = m.M @ Vector((X_ + .15, .63, 0)); solid(c.x, c.y, .32, 1.2, rR, Z_, Z_ - .12)
for y in (1.2,): m.quad(bits, (x0, y, .75), (x1, y, z0 + .75), (x1, y, z0 + .82), (x0, y, .82), METAL); m.quad(bits, (x1, y, z0 + .75), (x0, y, .75), (x0, y, .82), (x1, y, z0 + .82), METAL); [m.box(bits, x0 + i * 1.5, y - .02, i * 1.5 * z0 / (ns * .3), x0 + i * 1.5 + .05, y + .02, i * 1.5 * z0 / (ns * .3) + .8, METAL) for i in range(10)]
m.box(bits, x1, .02, z0 - .08, RW, 1.2, z0, METAL); c = m.M @ Vector((x1 + .8, .6, 0)); solid(c.x, c.y, 1.62, 1.25, rR, z0, z0 - .12); c = m.M @ Vector((x1 + .8, 1.26, 0)); solid(c.x, c.y, 1.7, .1, rR, z0 + 1.9, z0 - .1); c = m.M @ Vector((RW + .05, .6, 0)); solid(c.x, c.y, .1, 1.3, rR, z0 + 1.9, z0 - .1); m.box(bits, x1, 1.2, z0, RW, 1.24, z0 + .85, METAL); m.box(bits, RW - .04, .02, z0, RW, 1.24, z0 + .85, METAL)
for i in range(0, 5): X_ = x0 + 1.4 + i * 2.7; c = m.M @ Vector((X_ + 1.35, 1.24, 0)); solid(c.x, c.y, 2.7, .08, rR, (X_ + 2.7 - x0) * z0 / (ns * .3) + 1.7, 0)
add(m)
def wall(name, pts, h=1.95, M_=None, s=(2.6, 1), both=True, t=.08):
    global m; m = Mesh('wall_' + name); M_ = M_ or fence
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); r = ang(*a, *b); m.at(*a, 0, r); m.box(M_, 0, 0, -.05, L, t, h, (0, 0, L / s[0], s[1]), (0, 0, .02, 1), (0, .9, L / s[0], .95), skip='d', cut=1.6); c = m.M @ Vector((L / 2, t / 2, 0)); solid(c.x, c.y, L + .1, max(.3, t), r, max(h, 3))
    add(m)
hd = fence; aL = lambda u, v: local(157, 18.88, aN, u, v)
wall('i_fence', [pF(-1.2, -9.7), (157.02, 18.95)]); wall('f_side', [pF(24, -9.75), pF(-1.2, -9.7)])
wall('j_corner', [(96.9, 31.0), (98.8, 31.8), (110.4, 19.9), (111.6, 18.2)], 2.3, stock, (4, .55), t=.22); wall('j_n', [(96.9, 37.0), (112, 31.6)], 2.3, stock, (4, .55), t=.22) if 0 else wall('j_n', [(112.1, 31.6), (96.6, 37.1)], 2.3, stock, (4, .55), t=.22)
wall('end_j', [(101.4, 6.4), (105, 2.2), (95.4, 1.5)], 2.6); wall('end_i', [local(157, 18.88, aN, 31, 0), (187.5, -5), (181, -3.2)], 2.6); wall('end_arch', [(188, 80.6), (188, 64)][::-1], 3)
wall('gap1', [(38.2, 68.0), (10, 68.0)][::-1], 2.4, stock, (4, .6), t=.22); wall('gap1b', [(40.4, 63.2), (38.2, 68.2)], 2.4, stock, (4, .6), t=.22); wall('gap2', [(49.8, 27), (39.5, 27)][::-1], 2.4); wall('gap3', [(55, 66), (55, 26.6), (49.6, 26.6)][::-1] if 0 else [(49.6, 26.6), (50.8, 26.6), (50.8, 66), (65.6, 66), (69.2, 59.2)], 2.2, stock, (4, .55), t=.22); wall('gap4', [(88.4, 57.6), (84.4, 66)], 2.2, stock, (4, .55), t=.22); wall('gap5', [(172.6, 64), (170.4, 66.2)], 2.2); wall('gap6', [(133.4, 25.4), (140.2, 24.8)], 2.2, stock, (4, .55), t=.22); wall('gap7', [(154.4, 66.2), (161.2, 64)], 2.2, stock, (4, .55), t=.22); wall('gap8', [(154.5, 6.4), (152.2, 7.4)], 2.4, stock, (4, .55), t=.22)

wall('gap14', [(10.1, 68.1), (10.1, 66.2)], 2.4, stock, (4, .6), t=.22); wall('gap15', [(79.4, 30.9), (85.5, 28.0)], 2.0); wall('gap16', [(81.0, 53.9), (84.6, 58.6)], 2.2, stock, (4, .55), t=.22); wall('gap13', [(177.6, 66.1), (188.2, 66.1)], 3, stock, (4, .75), t=.22); wall('gap9', [(159.4, 1.45), (157.0, .95)], 2.4, stock, (4, .6), t=.22); wall('gap10', [(-4.9, 75.9), (-4.9, 80.7)], 3, stock, (4, .75), t=.22); wall('gap11', [(-4.9, 89.3), (-4.9, 92.1)], 3, stock, (4, .75), t=.22); wall('gap12', [(10.1, 95.3), (10.1, 89.3)], 3, stock, (4, .75), t=.22)
# --- trees, towers, skyline
def tree(name, x, y, r, z0, z1, n=4):
    global m; far_ = name.startswith('g'); m = Mesh('tree_' + name).at(x, y, 0, random.uniform(0, 45)); treelib.grow(m, T('bark'), leaf, 0, 0, z1, r, z0 + (z1 - z0) * .12, sum(map(ord, name)) + int(x * 7), 5 if far_ else 10 if z1 > 9 else 7, 1 if far_ else 2, size=r * .74 if far_ else min(2.1, r * .56), sides=4 if far_ else 7, tr=.12 + z1 * .011, inner=2 if far_ else 6 if z1 > 9 else 4)
    return m
grp = {}
for i in range(46): x, y = random.uniform(-40, 230), random.choice((93.5, 116, 142, 170, 176, 200)) + random.uniform(-1, 1); grp.setdefault(i % 4, []).append((x, y, random.uniform(3.4, 6), random.uniform(1, 3), random.uniform(10, 17)))
for k, L in grp.items():
    M_ = None
    for (x, y, r, a, b) in L:
        if -14 < x < 22: x += 40
        q = tree('g%d' % k, x, y, r, a, b); M_ = q if M_ is None else M_; 
        if q is not M_: n = len(M_.v); M_.v += q.v; M_.f += [[i + n for i in f] for f in q.f]; M_.uv += q.uv; M_.mi += [M_.mats.index(q.mats[i]) for i in q.mi]
    add(M_)
for i, (x, y, r, b) in enumerate(((120, 47, 4, 11), (108, 52, 3.4, 10), (176, 40, 4, 12), (128, 40, 3.5, 11), (30, 60, 4, 12), (26, 40, 4, 12))): add(tree('y%d' % i, x, y, r, 1.4, b))
def tower(m, t, x, y, rot, w, d, h, rep=(1, 1), vo=(0, 1)):
    m.at(x, y, 0, rot); M_ = T(t); w /= 2; d /= 2; q = lambda a, b, r: m.quad(M_, (*a, 0), (*b, 0), (*b, h), (*a, h), (r[0] * rep[0], vo[0], r[1] * rep[0], vo[1] * rep[1])); q((-w, -d), (w, -d), (0, 1)); q((w, -d), (w, d), (0, d / w)); q((w, d), (-w, d), (0, 1)); q((-w, d), (-w, -d), (0, d / w)); m.quad(felt, (-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h), (0, 0, 3, 3)); m.at(0, 0)
m = Mesh('far_blocks'); tower(m, 'lit_slab', -64, 112, 48, 24, 15, 54, (1, 1)); m.at(-64, 112, 0, 48); m.box(stock, -4, -3, 54, 5, 3, 58, (0, 0, 1, 1)); m.at(0, 0)
for x, y, r, w, h in ((11, 252, 24, 24, 37), (54, 274, 20, 24, 38), (-52, 330, 30, 24, 40), (-150, 230, 15, 22, 44), (-90, 270, 40, 20, 34)): tower(m, 'lit_slab', x, y, r, w, w * .8, h); m.at(x, y, 0, r); m.box(bits, -4, -4, h, 4, 4, h + 3, COP); m.at(0, 0)
add(m); m = Mesh('far_city'); r = random.Random(9)
for i in range(150):
    a = math.radians(r.uniform(60, 175)); D_ = r.uniform(250, 780); x, y = 80 + D_ * math.cos(a), 20 + D_ * math.sin(a)
    if y < 215 or (-20 < x < 90 and y < 290): continue
    b = r.randrange(4); w, d, h = r.uniform(16, 44), r.uniform(12, 24), r.uniform(7, 15) * (1.2 if D_ > 500 else 1); u0 = r.uniform(0, .5); tower(m, 'lit_far', x, y, r.uniform(-25, 25), w, d, h, (w / 60, 1), (b * .25 + .01, b * .25 + .01 + min(.23, h / 80)))
for i in range(230):      # the same low city carries on round the other sides
    a = math.radians(r.uniform(172, 420)); D_ = r.uniform(230, 620); x, y = 80 + D_ * math.cos(a), 20 + D_ * math.sin(a)
    if (-60 < x < 345 and y > -190) or (x < -60 and y > 200): continue
    b = r.randrange(4); w, d, h = r.uniform(16, 44), r.uniform(12, 24), r.uniform(8, 15) * (1.3 if D_ > 420 else 1); u0 = r.uniform(0, .5); tower(m, 'lit_far', x, y, r.uniform(-25, 25), w, d, h, (w / 60, 1), (b * .25 + .01, b * .25 + .01 + min(.23, h / 80)))
for x, y, r_, w, h in ((150, -230, 20, 24, 46), (215, -262, 20, 24, 46), (20, -300, 35, 24, 40), (420, -60, 10, 24, 44), (440, 40, 10, 24, 44), (-210, -120, 25, 22, 40)): tower(m, 'lit_slab', x, y, r_, w, w * .8, h)
J_ = (105, 7.5); yaw = 135.485
for u, tp, w in ((490, 180, 26), (545, 172, 27), (602, 184, 25), (655, 232, 30), (432, 240, 30), (690, 254, 34), (398, 264, 36)):      # the far cluster, placed by its position in shot J
    a = math.radians(yaw) - math.atan((u - 360) / 1000.); D_ = 760; h = 26 + D_ * (280 - tp) / 1120.; x, y = J_[0] + D_ * math.cos(a), J_[1] + D_ * math.sin(a); tower(m, 'lit_far', x, y, 45, w * .72, w * .72, h, (.22, 1), (.26, .26 + .0016 * h)); LAMP.append([round(x), round(y), round(h + 2), 'red'])
    if u == 545: k = w * .36; m.at(x, y, h, 45); [m.poly(bits, [(*p, 0), (*q, 0), (0, 0, 16)], [(.1, .8), (.2, .8), (.15, .9)]) for p, q in (((-k, -k), (k, -k)), ((k, -k), (k, k)), ((k, k), (-k, k)), ((-k, k), (-k, -k)))]; m.at(0, 0)
add(m)

# --- street lamps: post, arm, head. (x, y, height, arm direction, colour)
SOD, PALE = (1, .52, .12), (1, .80, .48); m = Mesh('prop_lamps'); lh = T('glow_lamp'); LS = [(6.75, 17.4, 7.75, 180, 'pale'), (6.75, -8, 7.75, 180, 'pale'), (6.75, 44, 7.75, 180, 'pale'), (6.75, 68, 7.75, 180, 'pale'), (-1.4, 30, 7.75, 0, 'pale'), (-1.4, 5, 7.75, 0, 'pale'), (-1.4, 57, 7.75, 0, 'pale')]
LS += [(7.95, y, 7.5, 180, 'sod') for y in (191.4, 165, 139, 113, 218)] + [(-1.4, y, 7.5, 0, 'sod') for y in (204, 178, 152, 126, 100)]
LS += [(x, -17.3, 7, -90, 'sod') for x in (22, 44, -16, -38)] + [(x, 231.3, 7, 90, 'sod') for x in (22, 44, -16, -38)] + [(-3, -29.0, 7, 90, 'sod'), (9, 240.9, 7, -90, 'sod')]
LS += [(85.0, 32.1, 7.3, -25, 'sod'), (73.42, 56.52, 7.0, -25, 'sod'), (78.9, 57.0, 6.6, 160, 'sod'), (97.6, 5.8, 7, -25, 'sod'), (68.14, 69.45, 7, 60, 'sod'), (49.2, 45, 7, 0, 'sod'), (49.2, 64, 7, 0, 'sod')] + [(x, 78.4, 7, -90, 'sod') for x in (22, 40, 58, 92, 114, 136, 158, 180)]
LS += [(153.2, 18.0, 6.4, aN - 60, 'sod')] + [(*pI(u, -2.5), 6.6, aN - 90, 'sod') for u in (12, 27)] + [(*pI(u, -1.95), 6.6, aN - 90, 'sod') for u in (-24, -42)] + [(*pF(u, -1.55), 6.6, aF - 90, 'sod') for u in (4, 22, 40)]
for x, y, h, a, c in LS:
    m.at(x, y, 0, a); t = .075
    for i in range(6): p, q = [2 * math.pi * k / 6 for k in (i, i + 1)]; f = lambda t_, r, z: (math.cos(t_) * r, math.sin(t_) * r, z); m.quad(bits, f(p, .10, 0), f(q, .10, 0), f(q, .10, 1.1), f(p, .10, 1.1), METAL); m.quad(bits, f(p, .06, 1.1), f(q, .06, 1.1), f(q, .05, h - .25), f(p, .05, h - .25), METAL)
    m.quad(bits, (0, -.04, h - .3), (1.0, -.04, h), (1.0, -.04, h + .08), (0, -.04, h - .2), METAL); m.quad(bits, (1.0, .04, h), (0, .04, h - .3), (0, .04, h - .2), (1.0, .04, h + .08), METAL); m.quad(bits, (0, -.04, h - .2), (1, -.04, h + .08), (1, .04, h + .08), (0, .04, h - .2), METAL); m.box(bits, .95, -.13, h, 1.7, .13, h + .13, METAL, skip='d'); m.box(lh, 1.0, -.11, h - .07, 1.65, .11, h, skip='t')
    X_, Y_ = local(x, y, a, 1.35, 0); LAMP.append([round(X_, 2), round(Y_, 2), h - .05, c]); solid(x, y, .2, .2, 0, 6)
m.at(0, 0); add(m)

# --- light
def light(kind, name, loc, e, col, **k): l = bpy.data.lights.new(name, kind); l.energy = e; l.color = col; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new(name, l); o.location = loc; bpy.context.collection.objects.link(o); return o
def down(name, x, y, z, e, col, r=.3, a=150): light('SPOT', name, (x, y, z), e, col, spot_size=math.radians(a), spot_blend=.6, shadow_soft_size=r)
for x, y, z, c in [l for l in LAMP if l[3] != 'red']: hs = c == 'pale'; down('lamp', x, y, z - .15, 330 if hs else 800, PALE if hs else SOD, .25)
for y, e, c in ((33, 60, (1, .75, .42)), (20.8, 60, (1, .62, .28)), (13.2, 70, (1, .80, .5)), (5, 30, (1, .8, .5)), (40, 60, (1, .7, .4)), (196, 90, (1, .92, .62)), (188, 60, (1, .8, .5)), (180, 40, (1, .8, .5)), (173, 40, (1, .8, .5))): light('POINT', 'shopglow', (8.9, y, 2.1), e * .35, c, shadow_soft_size=.5); down('shopdown', 9.0, y, 3.2, e, c, .5, 160)
for x, y, z, e in ((154.4, 16.4, 3.0, 300), (159.8, 14.9, 3.2, 260), (165.5, 13.2, 3.2, 200), (146.8, 38.5, 3.4, 260), (143.8, 27.5, 3.4, 220), (150.5, 46.0, 3.4, 200)): light('POINT', 'terrace_fill', (x, y, z), e, (1, .56, .16), shadow_soft_size=.6)
light('AREA', 'clubstrip', (9.25, Yc(5.4), 2.42), 75, (1, .055, .035), shape='RECTANGLE', size=.35, size_y=2.4); light('POINT', 'clubdoor', (9.35, Yc(6.1), 1.5), 13, (1, .05, .03), shadow_soft_size=.3)
for x, y in ((9.2, 24.7), (9.2, 17)): light('POINT', 'lantern', (x - .25, y, 3.3), 14, (1, .66, .28), shadow_soft_size=.15)
bpy.data.objects['clubstrip'].data.shadow_soft_size = .1
for o in objs:
    if o.name.startswith(('decal', 'tree', 'far', 'prop_lamps')): o.visible_shadow = False; o.visible_diffuse = False
if 'nobake' not in sys.argv:
    s = bpy.context.scene; far = [o for o in objs if o.name.startswith(('far', 'tree', 'row_far', 'ground_far'))]; near = [o for o in objs if o not in far]; trees_ = [o for o in far if o.name.startswith('tree')]; far = [o for o in far if not o.name.startswith('tree')]; bake(near, 40); bake(far, 6); bake(trees_, 8); treelib.settle(trees_)
bpy.ops.file.make_paths_absolute(); os.makedirs(HERE + '/blend', exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=HERE + '/blend/shot_s.blend')
root = os.path.normpath(HERE + '/../..'); os.makedirs(root + '/js/data', exist_ok=True); open(root + '/js/data/streets-map.js', 'w').write('// written by tools/blender/shot_s.py: Blender X/Y metres. col = [x, y, width, depth, rotation, bottom, top]\nexport default ' + json.dumps(dict(col=COL, pave=PAVE, lamps=LAMP), separators=(',', ':')) + ';\n')
import json as js_, re as re_; p_ = root + '/js/data/street-shops.js'; q_ = open(p_, encoding='utf8').read(); h_, l_ = q_.split('export default', 1); L_ = js_.loads(l_.strip().rstrip(';')); used = set()
for r_ in L_:
    c_ = min(range(len(FRONTS)), key=lambda j: math.hypot(FRONTS[j][0] - r_[1], FRONTS[j][1] - r_[2])); assert math.hypot(FRONTS[c_][0] - r_[1], FRONTS[c_][1] - r_[2]) < .1 and FRONTS[c_][2].rstrip('23') == r_[5].rstrip('23') and c_ not in used, (r_, FRONTS[c_]); used.add(c_); r_[5] = FRONTS[c_][2]
print('FRONTS', len(FRONTS), 'LISTED', len(L_)); open(p_, 'w', encoding='utf8').write(h_ + 'export default ' + js_.dumps(L_, separators=(',', ':')) + ';\n')
export(objs, root + '/assets/streets/streets.glb'); print('LAMP', len(LAMP), 'COL', len(COL), 'OBJ', len(objs))
