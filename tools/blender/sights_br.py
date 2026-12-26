"""The Thames bridges, run from inside shot_x.py. Decks, kerbs and walls are the city's (tools/osm/bridges.py says where); here are the railings, arches, piers, towers, cables and lamps, after the real ones.
P(s, o, z): s metres along the bridge, o metres to the right of the middle, z up. Water is at -4.2, the deck at 0, railway decks at 7.4."""
BG = json.load(open(H_ + '/../osm/bridges_geo.json')); RAILS, FILL, PLATE, BRT, GLOB = T('cut_brg', True), T('cut_brs', True), T('sight_brg'), T('sight_brt'), T('glow_globe'); BRAT = {}
R_ = dict(blackfriars=0, lambeth=1, vauxhall=2, battersea=3, southwark=4, albert=5, hammersmith=6, steel=7); PL_ = dict(red=0, white=1, amber=2, green=3, pink=4, mint=5, blue=6, sage=7)
bt = lambda x0, y0, x1, y1: pq(x0 + 2, y0 + 2, x1 - 2, y1 - 2); PORTL, GRAN, GILT, BROWN, CAPIT, REDG, CONCR, SOLAR, BRONZ = bt(0, 0, 256, 256), bt(256, 0, 512, 256), bt(0, 256, 256, 384), bt(256, 300, 384, 384), bt(384, 256, 512, 384), bt(0, 384, 128, 512), bt(128, 384, 256, 512), bt(256, 384, 384, 512), bt(384, 384, 512, 512)
row = lambda r, s0, s1, per=9.6, v0=0., v1=1.: (s0 / per, 1 - (r + 1) / 8 + .003 + (1 / 8 - .006) * v0, s1 / per, 1 - (r + 1) / 8 + .003 + (1 / 8 - .006) * v1)
class Br:
    def __init__(b, k, lit, h=None):
        g = b.g = BG[k]; b.k = k; b.o = g['o']; l = g['l']; b.S = [0]; [b.S.append(b.S[-1] + math.dist(p, q)) for p, q in zip(l, l[1:])]; b.l = l; b.L = b.S[-1]; b.m = M['br_' + k] = land('br_' + k, lit); BRAT['br_' + k] = b.o; b.piers = g['piers']; b.wet = g.get('wet') or [[0, b.L]] * 2
        b.half = (lambda s, sd: g['h']) if 'h' in g else (lambda s, sd: abs(float(np.interp(s / b.L * 24, range(25), [e[(sd + 1) // 2] for e in g['e']]))))
    def P(b, s, o, z):
        i = max(0, min(len(b.l) - 2, next((j for j, v in enumerate(b.S[1:]) if s <= v), len(b.l) - 2))); (x0, z0), (x1, z1) = b.l[i], b.l[i + 1]; d = b.S[i + 1] - b.S[i]; tx, tz = (x1 - x0) / d, (z1 - z0) / d; t = s - b.S[i]; return (x0 + tx * t - tz * o - b.o[0], -(z0 + tz * t + tx * o - b.o[1]), z)
    def q(b, mt, pts, uv_, sd=1, both=False):              # pts (s, o, z) anticlockwise from outside for the right-hand side; sd = -1 turns it round
        V = [b.P(*p) for p in pts]; u = [(uv_[0], uv_[1]), (uv_[2], uv_[1]), (uv_[2], uv_[3]), (uv_[0], uv_[3])]
        if sd > 0 or both: b.m.poly(mt, V, u)
        if sd < 0 or both: b.m.poly(mt, V[::-1], u[::-1])
    def face(b, sd, s0, s1, e, za, zb, mt, uv_, both=False, inn=False):         # a wall along one side, e metres outside the deck's edge; za, zb = (bottom, top) at each end
        o0, o1 = sd * (b.half(s0, sd) + e), sd * (b.half(s1, sd) + e); b.q(mt, [(s0, o0, za[0]), (s1, o1, zb[0]), (s1, o1, zb[1]), (s0, o0, za[1])], uv_, -sd if inn else sd, both)
    def top(b, sd, s0, s1, e0, e1, z, mt, uv_, down=False): f = lambda s, e: sd * (b.half(s, sd) + e); b.q(mt, [(s0, f(s0, e1), z), (s1, f(s1, e1), z), (s1, f(s1, e0), z), (s0, f(s0, e0), z)], uv_, sd * (-1 if down else 1))
    def cuts(b, a, c, n): return [(a + (c - a) * i / n, a + (c - a) * (i + 1) / n) for i in range(n)]
    def bar(b, sd, s0, s1, e0, e1, z0, z1, mt, u, inn=True): b.face(sd, s0, s1, e1, (z0, z1), (z0, z1), mt, u); inn and b.face(sd, s0, s1, e0, (z0, z1), (z0, z1), mt, u, inn=True); b.top(sd, s0, s1, e0, e1, z1, mt, u)
    def rail(b, kind, plate, z=0., h=1.24, step=9.6, stone=None):               # a railing of the bridge's own pattern on a plate kerb, both sides from bank to bank; stone = a solid wall instead
        for sd in (-1, 1):
            a, c = b.wet[(sd + 1) // 2]; a, c = max(0, a - 1.5), min(b.L, c + 1.5)
            for s0, s1 in b.cuts(a, c, max(1, round((c - a) / step))):
                if stone: b.bar(sd, s0, s1, .0, .42, z - .15, z + 1.02, BRT, stone); b.bar(sd, s0, s1, -.06, .50, z + 1.02, z + 1.18, BRT, stone); continue
                u = row(R_[kind], s0, s1); b.face(sd, s0, s1, .20, (z + .1, z + h), (z + .1, z + h), RAILS, u, both=True); th = .05 if kind == 'steel' else .11; b.bar(sd, s0, s1, .20 - th - .03, .20 + th + .03, z - .1, z + .16, PLATE, row(PL_[plate], s0, s1, 9.6, .1, .3)); b.bar(sd, s0, s1, .20 - th, .20 + th, z + h - .06, z + h + .04, PLATE, row(PL_[plate], s0, s1, 9.6, .85, 1))
    def post(b, s, o, z0, z1, a, c, u, mt=None, cap=.0):   # a block a metres along, c metres across, square to the bridge
        mt = mt or BRT; Q = [(s - a / 2, o - c / 2), (s + a / 2, o - c / 2), (s + a / 2, o + c / 2), (s - a / 2, o + c / 2)]; V = [b.P(x, y, 0)[:2] for x, y in Q]
        def ring(V, z0, z1, u): [b.m.quad(mt, (*V[(i + 1) % 4], z0), (*V[i], z0), (*V[i], z1), (*V[(i + 1) % 4], z1), u) for i in range(4)]; b.m.poly(mt, [(*v, z1) for v in V[::-1]], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])])
        ring(V, z0, z1, u); cx, cy = b.P(s, o, 0)[:2]; cap and ring([(cx + (x - cx) * (1 + cap), cy + (y - cy) * (1 + cap)) for x, y in V], z1 - .22, z1 + .04, u)
    def col(b, s, o, z0, z1, r0, r1, u, mt=None, n=8): x, y, _ = b.P(s, o, 0); prism(b.m, mt or BRT, x, y, r0, r1, z0, z1, n, u)
    def rod(b, p, q, t, u, mt=PLATE): rod(b.m, b.P(*p), b.P(*q), t, u, mt)
    def pier(b, s, w=4.2, u=GRAN, nose=2.6, z=-1.2, body=True):                 # a stone pier in the river, rounded at both ends, right across under the deck
        for sd in (-1, 1):
            h = sd * b.half(s, sd); b.col(s, h + sd * .6, -6, z - 1., nose, nose, u, n=8); b.col(s, h + sd * .6, z - 1., z - .75, nose, nose * 1.1, u); b.col(s, h + sd * .6, z - .75, z, nose * 1.1, nose * .55, u)
        if body: hl, hr = -b.half(s, -1), b.half(s, 1); [b.q(BRT, [(s + e * w / 2, hl, -6), (s + e * w / 2, hr, -6), (s + e * w / 2, hr, z), (s + e * w / 2, hl, z)], u, e) for e in (-1, 1)]
    def spans(b): a, c = min(w[0] for w in b.wet), max(w[1] for w in b.wet); E = [a, *b.piers, c]; return list(zip(E, E[1:]))
    def arches(b, fill, rib, band, zs=-3.9, zc=-1.62, ztop=-1.15, hw=2., soff=None, per=12, N=12, deep=.42):          # shallow arches from pier to pier: a filled spandrel, the arch rib, its underside right across, a plated edge to the deck
        for a, c in b.spans():
            m_, r = (a + c) / 2, (c - a) / 2 - hw; arc = lambda s: zs + (zc - zs) * math.sqrt(max(0, 1 - ((s - m_) / r) ** 2)) ** 1.15
            for s0, s1 in b.cuts(m_ - r, m_ + r, N):
                z0, z1 = arc(s0), arc(s1)
                for sd in (-1, 1):
                    if fill is not None: k = lambda z: max(0, (z - zs) / (ztop - zs)); mt, rr = (FILL, fill) if fill >= 0 else (PLATE, -fill - 1); o0, o1 = sd * (b.half(s0, sd) + .08), sd * (b.half(s1, sd) + .08); v = lambda z: row(rr, 0, 1, 1, k(z), 1)[1]; t = row(rr, 0, 1)[3]; V = [b.P(s0, o0, z0), b.P(s1, o1, z1), b.P(s1, o1, ztop), b.P(s0, o0, ztop)]; U = [(s0 / per, v(z0)), (s1 / per, v(z1)), (s1 / per, t), (s0 / per, t)]; b.m.poly(mt, V if sd > 0 else V[::-1], U if sd > 0 else U[::-1])
                    u = row(PL_[rib], s0, s1) if rib in PL_ else rib; mt = PLATE if rib in PL_ else BRT; b.face(sd, s0, s1, .30, (z0 - deep, z0 + .04), (z1 - deep, z1 + .04), mt, u); f0, f1 = sd * b.half(s0, sd), sd * b.half(s1, sd); b.q(mt, [(s0, f0 + sd * .30, z0 + .04), (s1, f1 + sd * .30, z1 + .04), (s1, f1, z1 + .04), (s0, f0, z0 + .04)], u, sd)
                hl, hr = (lambda s: -b.half(s, -1) - .3), (lambda s: b.half(s, 1) + .3); mt = PLATE if (soff is None and rib in PL_) else BRT; w = hr(s0) - hl(s0); n = 1 if mt is PLATE else max(1, round(w / 7)); r_ = row(PL_[rib], 0, w) if mt is PLATE else (soff or rib)
                for i in range(n): o0, o1 = (lambda s: hl(s) + (hr(s) - hl(s)) * i / n), (lambda s: hl(s) + (hr(s) - hl(s)) * (i + 1) / n); b.m.poly(mt, [b.P(s0, o0(s0), z0 - deep), b.P(s1, o0(s1), z1 - deep), b.P(s1, o1(s1), z1 - deep), b.P(s0, o1(s0), z0 - deep)], [(r_[0], r_[1]), (r_[0], r_[3]), (r_[2], r_[3]), (r_[2], r_[1])])          # plates run across the bridge, so nothing is stretched
            for sd in (-1, 1):
                for s0, s1 in b.cuts(a, c, max(1, round((c - a) / 9.6))): u = row(PL_[band], s0, s1) if band in PL_ else band; mt = PLATE if band in PL_ else BRT; b.face(sd, s0, s1, .36, (ztop - .05, -.1 + ztop + 1.15), (ztop - .05, -.1 + ztop + 1.15), mt, u); b.top(sd, s0, s1, 0, .36, ztop - .05, mt, u, down=True)
    def girder(b, mt, uf, deepest, slim, zt=-.02, N=12, soff=CONCR, hw=1.6, e=.3):        # a beam that is deepest over the piers and slim in the middle
        E = b.spans()
        for n_, (a, c) in enumerate(E):
            for s0, s1 in b.cuts(a, c, N):
                d = lambda s: slim + (deepest - slim) * abs(2 * (s - a) / (c - a) - 1) ** 2.2 * (1 if (s > (a + c) / 2 or n_) and (s < (a + c) / 2 or n_ < len(E) - 1) else .45)
                for sd in (-1, 1): b.face(sd, s0, s1, e, (zt - d(s0), zt), (zt - d(s1), zt), mt, uf(s0, s1))
                hl, hr = -b.half(s0, -1) - e, b.half(s0, 1) + e; b.q(BRT, [(s0, hl, zt - d(s0)), (s1, hl, zt - d(s1)), (s1, hr, zt - d(s1)), (s0, hr, zt - d(s0))], soff, 1)
    def lamp(b, kind, plate, base=None):                   # lamps on the parapet, where the city puts the light
        for s, sd, y, *_ in b.g['lamps']:
            o = sd * (b.half(s, sd) + .15); u = row(PL_[plate], 0, 1.2, 9.6, .2, .8) if plate in PL_ else plate; mt = PLATE if plate in PL_ else BRT; base and b.post(s, o, -.2, 1.36, .9, .62, base, cap=.14); z0 = 1.3 if base else 1.1
            if kind == 'tall': b.col(s, o, 0, y, .11, .07, u, mt, 6); b.rod((s, o, y - .1), (s, o - sd * 1.1, y + .1), .10, u, mt); b.post(s, o - sd * 1.2, y - .02, y + .1, .24, .7, u, mt); b.col(s, o - sd * 1.2, y - .14, y - .02, .14, .2, (.2, .2, .8, .8), GLOB, 6); continue
            b.col(s, o, z0, z0 + .5, .2, .1, u, mt, 6); b.col(s, o, z0 + .5, y - .3, .075, .055, u, mt, 6); G_ = [(0, y)] if kind == 'one' else [(0, y + .55), (-.6, y - .1), (.6, y - .1)]
            for d, z in G_:
                d and b.rod((s, o, z - .55), (s + d, o, z - .25), .06, u, mt); b.col(s + d, o, z - .28, z + .08, .11, .24, (.2, .2, .8, .8), GLOB, 6); b.col(s + d, o, z + .08, z + .32, .24, .15, (.2, .2, .8, .8), GLOB, 6); b.col(s + d, o, z + .32, z + .56, .2, .02, u, mt, 6)
def night(rgb, k, under=(1, .8, .55), ku=1., h=14):        # evenly lit from the road above, coloured light washing up under the arches (the river's real night lighting)
    def f(p, n): w = max(0, min(1, (-.9 - p[2]) / 2)); q = k * (1 if p[2] < 3 else max(.62, 1 - (p[2] - 3) / (h * 4))); q *= .58 if n[2] < -.3 else 1; a = tuple(c * q for c in rgb); return tuple(x * (1 - w * .75) + u_ * ku * w * .75 for x, u_ in zip(a, under)) if n[2] < .6 else a
    return f
def chain(b, a, c, sag, n, t, u, hang=None, zd=1., o=None, mt=PLATE):           # a cable or chain from a to c (s, o, z) hanging down by sag, with rods to the deck
    f = lambda w: (a[0] + (c[0] - a[0]) * w, a[1] + (c[1] - a[1]) * w, a[2] + (c[2] - a[2]) * w - sag * 4 * w * (1 - w))
    for i in range(n): b.rod(f(i / n), f((i + 1) / n), t, u, mt)
    if hang: [b.rod(f(i / n), (f(i / n)[0], o if o is not None else a[1], zd), hang, u, mt) for i in range(1, n) if f(i / n)[2] > zd + .4]
WARMN, PALEN = (1, .88, .70), (.92, .94, 1.)
# ---- Waterloo: long pale stone beams, the arches almost flat, plain steel rail
b = Br('waterloo', night(PALEN, .86, (1, .72, .60), .95)); b.girder(BRT, lambda s0, s1: PORTL, 3.3, 1.45); b.rail('steel', 'white'); [b.pier(s, 5, PORTL, 2.4, -2.9) for s in b.piers]; b.lamp('tall', 'sage')
# ---- Blackfriars: red arches, white lattice, fat red granite columns with carved heads and a little stone balcony on each pier; at night the real one glows violet
b = Br('blackfriars', night(WARMN, .9, (.62, .30, 1.), 1.25)); b.arches(0, 'red', 'red', soff=None); b.rail('blackfriars', 'red'); b.lamp('three', 'red')
for s in b.piers:
    b.pier(s, 5, GRAN, 3.0, -2.6)
    for sd in (-1, 1):
        o = sd * (b.half(s, sd) + 1.3); b.col(s, o, -2.7, -1.35, 1.5, 1.5, REDG, n=10); b.col(s, o, -1.35, -.3, 1.5, 2.3, CAPIT, n=10); b.col(s, o, -.3, .1, 2.45, 2.45, PORTL, n=10); b.col(s, o, .1, 1.1, 2.3, 2.3, PORTL, n=10); b.col(s, o, 1.1, 1.3, 2.45, 2.4, PORTL, n=10); x, y, _ = b.P(s, o, 0); b.m.poly(BRT, [(x + 2.4 * math.cos(2 * PI * i / 10 + PI / 10), y + 2.4 * math.sin(2 * PI * i / 10 + PI / 10), 1.3) for i in range(10)], [(PORTL[0] + .1, PORTL[1] + .1)] * 10)
# ---- Southwark: green arches with yellow, stone piers with little pierced turrets
b = Br('southwark', night(WARMN, .9, (.55, .95, .62), .9)); b.arches(1, 'green', 'green'); b.rail('southwark', 'green'); b.lamp('three', 'green')
for s in b.piers:
    b.pier(s, 4.4, GRAN, 2.6)
    for sd in (-1, 1): o = sd * (b.half(s, sd) + .55); b.post(s, o, -1.6, 1.5, 3.2, 1.9, PORTL, cap=.06); [b.post(s + d, o, 1.5, 2.7, .5, 1.5, PORTL) for d in (-1.1, 0, 1.1)]; b.post(s, o, 2.7, 3.05, 3.2, 1.8, PORTL, cap=.08); b.post(s, o, 3.05, 3.4, 2.2, 1.2, PORTL)
# ---- London Bridge: three smooth concrete spans, polished granite walls
b = Br('london', night(PALEN, .84, (1, .34, .40), .95)); b.girder(BRT, lambda s0, s1: CONCR, 3.4, 1.5, N=14); b.rail(None, None, stone=GRAN); [b.pier(s, 6.4, GRAN, 3.2, -2.9) for s in b.piers]; b.lamp('tall', 'sage')
# ---- Lambeth: crimson, for the Lords' benches; obelisks with stone pine cones at the ends
b = Br('lambeth', night(WARMN, .9, (1, .62, .42), .9)); b.arches(2, 'red', 'red'); b.rail('lambeth', 'red'); b.lamp('one', 'red')
for s in b.piers: b.pier(s, 4, GRAN, 2.5); [b.post(s, sd * (b.half(s, sd) + .5), -1.6, 1.45, 2.4, 1.3, GRAN, cap=.08) for sd in (-1, 1)]
for sd in (-1, 1):
    for s in b.wet[(sd + 1) // 2]:
        o = sd * (b.half(s, sd) + .9); b.post(s, o, -.2, 2.6, 1.9, 1.9, GRAN, cap=.12); x, y, _ = b.P(s, o, 0); prism(b.m, BRT, x, y, .95, .5, 2.6, 8.4, 4, PORTL); [prism(b.m, BRT, x, y, r0, r1, z0, z1, 8, CAPIT) for r0, r1, z0, z1 in ((.3, .62, 8.4, 8.8), (.62, .5, 8.8, 9.4), (.5, 0, 9.4, 10.1))]
# ---- Vauxhall: amber arches, white struts you can see through, red deck, bronze women on the piers
b = Br('vauxhall', night(WARMN, .92, (1, .74, .40), 1.)); b.arches(3, 'amber', 'red'); b.rail('vauxhall', 'red'); b.lamp('tall', 'red')
for i, s in enumerate(b.piers):
    b.pier(s, 4.4, GRAN, 2.8, -2.4)
    for sd in (-1, 1): o = sd * (b.half(s, sd) + .6); u = row(0, 0, 1.6, 9.6, .15, .85); [b.post(s + d, o, -2.5, 1.7, .7, 1.1, u, PLATE) for d in (-1.35, 1.35)]; b.post(s, o - sd * .25, -2.5, 1.5, 2.1, .5, GRAN); b.post(s, o, 1.5, 1.8, 3.5, 1.3, u, PLATE); x, y, _ = b.P(s, o + sd * .62, 0); t = b.P(s, o + sd * 2, 0); statue(b.m, x, y, -2.3, 3.4, math.atan2(t[1] - y, t[0] - x) + PI / 2, mt=BRT, r=BRONZ)
# ---- Chelsea: a white and red suspension bridge, two pairs of slim towers
b = Br('chelsea', night(PALEN, .95, (1, .9, .75), .8)); W1, RD, GRY = row(1, 0, 2, 9.6, .2, .8), row(0, 0, 2, 9.6, .2, .8), row(5, 0, 2, 9.6, .2, .8); H = 17.5
for a, c in b.spans():
    for s0, s1 in b.cuts(a, c, max(2, round((c - a) / 9.6))):
        for sd in (-1, 1): b.face(sd, s0, s1, .3, (-1.7, -.05), (-1.7, -.05), PLATE, row(1, s0, s1)); b.face(sd, s0, s1, .36, (-1.72, -1.5), (-1.72, -1.5), PLATE, row(0, s0, s1, 9.6, .2, .5))
        b.q(PLATE, [(s0, -b.half(s0, -1), -1.7), (s1, -b.half(s1, -1), -1.7), (s1, b.half(s1, 1), -1.7), (s0, b.half(s0, 1), -1.7)], row(1, s0, s1), 1)
b.rail('steel', 'mint'); b.lamp('one', 'white')
for s in b.piers:
    b.pier(s, 5, GRAN, 3)
    for sd in (-1, 1): o = sd * (b.g['cw'] / 2 + .75); b.post(s, o, 0, H - 1, 1.0, .8, W1, PLATE); b.post(s, o, H - 1, H, 1.2, 1.0, RD, PLATE); b.post(s, o, 0, 1.1, 1.3, 1.05, RD, PLATE); [b.post(s, o, z, z + .25, 1.12, .92, RD, PLATE) for z in (5.6, 11.2)]
for sd in (-1, 1):
    o = sd * (b.g['cw'] / 2 + .75); s1, s2 = b.piers; a, c = min(w[0] for w in b.wet) + 2, max(w[1] for w in b.wet) - 2; chain(b, (s1, o, H), (s2, o, H), H - 2.4, 16, .30, W1, .09, .1); chain(b, (a, o, .6), (s1, o, H), 2.2, 7, .30, W1, .09, .1); chain(b, (s2, o, H), (c, o, .6), 2.2, 7, .30, W1, .09, .1)
# ---- Albert: pink, mint and white; clustered iron columns, straight stays fanning down, strings of bulbs, the old toll huts
b = Br('albert', night((1, .93, .84), 1.05, (1, .85, .7), .8)); PK, MT, WT = row(4, 0, 2, 9.6, .2, .8), row(5, 0, 2, 9.6, .2, .8), row(1, 0, 2, 9.6, .2, .8); H = 18.; TW = (b.piers[0], b.piers[-1]); a, c = min(w[0] for w in b.wet), max(w[1] for w in b.wet)
for s0, s1 in b.cuts(a, c, 23):
    for sd in (-1, 1): b.face(sd, s0, s1, .3, (-1.35, -.05), (-1.35, -.05), PLATE, row(5, s0, s1)); b.face(sd, s0, s1, .36, (-1.4, -1.15), (-1.4, -1.15), PLATE, row(4, s0, s1, 9.6, .2, .5))
b.rail('albert', 'mint'); b.lamp('one', 'mint')
for s in b.piers:
    for sd in (-1, 1):
        o = sd * (b.half(s, sd) + 1.); b.col(s, o, -6, -1.4, 2.1, 2.0, GRAN); b.col(s, o, -1.4, -.9, 2.3, 2.3, GRAN)
        if s not in TW: b.q(BRT, [(s - 1, -b.half(s, -1), -1.4), (s + 1, -b.half(s, -1), -1.4), (s + 1, b.half(s, 1), -1.4), (s - 1, b.half(s, 1), -1.4)], CONCR, 1); continue
        [b.col(s + math.cos(t) * .62, o + math.sin(t) * .62, 0, H - 3.4, .26, .22, WT if j % 2 else PK, PLATE, 6) for j, t in enumerate([2 * PI * i / 8 for i in range(8)])]; b.col(s, o, -.9, 1.2, 1.25, 1.1, MT, PLATE); [b.col(s, o, z, z + .5, 1.05, 1.05, MT if i % 2 else PK, PLATE) for i, z in enumerate((4.4, 8.6, 12.4))]; b.col(s, o, H - 3.4, H - 2.6, 1.0, 1.35, MT, PLATE); b.col(s, o, H - 2.6, H - .8, .95, .9, WT, PLATE); b.col(s, o, H - .8, H - .3, 1.3, 1.2, PK, PLATE); b.col(s, o, H - .3, H + 1.2, .8, .2, MT, PLATE); b.col(s, o, H + 1.2, H + 2.4, .16, .02, PK, PLATE)
    if s in TW:
        h = b.half(s, 1) + 1.; [b.post(s, 0, z, z + t, .5, 2 * h - 1.4, u, PLATE) for z, t, u in ((H - 3.9, .5, PK), (H - 6.4, .4, MT))]; [b.rod((s, -h + i * h / 4, H - 6.1), (s, -h + (i + 1) * h / 4, H - 3.7), .16, WT) for i in range(0, 8, 2)]; [b.rod((s, -h + (i + 1) * h / 4, H - 3.7), (s, -h + (i + 2) * h / 4, H - 6.1), .16, WT) for i in range(0, 7, 2)]
        for sd in (-1, 1):
            o = sd * (b.half(s, sd) + .55); far = [(a + 3 if s == TW[0] else c - 3), (a + c) / 2]
            for e in far:
                for w in (1., .75, .5, .27): z0 = H - 1.2 - (1 - w) * 5; p0, p1 = (s, o, z0), (s + (e - s) * w, o, .4); b.rod(p0, p1, .17, WT); L_ = math.dist(p0, p1); n = int(L_ / 2.6); [prism(b.m, GLOB, x, y, .13, .16, z - .5, z - .2, 4, (.45, .4, .55, .5)) for x, y, z in (b.P(*(p0[k_] + (p1[k_] - p0[k_]) * i / n for k_ in range(3))) for i in range(1, n))]
for s in (b.wet[0][0] - 2.5, b.wet[0][1] + 2.5):
    for sd in (-1, 1): o = sd * (b.half(s, sd) - .2); b.col(s, o, 0, 2.5, 1.0, 1.0, WT, PLATE); b.col(s, o, 2.5, 2.75, 1.3, 1.3, PK, PLATE); b.col(s, o, 2.75, 3.6, 1.2, .15, MT, PLATE); b.col(s, o, 3.6, 4.2, .1, .02, PK, PLATE)
# ---- Battersea: brown iron, gilded corners straight from the photo, triple lamps
b = Br('battersea', night(WARMN, .95, (1, .80, .5), .9)); b.arches(None, BROWN, BROWN, soff=BROWN); b.rail('battersea', 'amber'); b.lamp('three', BROWN)
for a, c in b.spans():
    m_, r = (a + c) / 2, (c - a) / 2 - 2.; arc = lambda s: -3.9 + 2.28 * math.sqrt(max(0, 1 - ((s - m_) / r) ** 2)) ** 1.15
    for s0, s1 in b.cuts(m_ - r, m_ + r, 12):
        for sd in (-1, 1): z0, z1 = arc(s0), arc(s1); b.face(sd, s0, s1, .08, (z0, -1.15), (z1, -1.15), BRT, BROWN)
    for e in (-1, 1):
        for sd in (-1, 1):
            S_ = [m_ + e * r * k for k in (.97, .9, .8, .68, .52)]; ln = abs(S_[-1] - S_[0])
            for p, q_ in zip(S_, S_[1:]):
                V = [(p, sd * (b.half(p, sd) + .14), arc(p) + .12), (q_, sd * (b.half(q_, sd) + .14), min(-1.24, arc(q_) + .12)), (q_, sd * (b.half(q_, sd) + .14), -1.2), (p, sd * (b.half(p, sd) + .14), -1.2)]; U = [(GILT[0] + (GILT[2] - GILT[0]) * abs(v[0] - S_[0]) / ln, GILT[3] - (GILT[3] - GILT[1]) * min(1, (-1.2 - v[2]) / 2.3) * .98) for v in V]; V = [b.P(*v) for v in V]; f = e * sd < 0; b.m.poly(BRT, V if f else V[::-1], U if f else U[::-1])
for s in b.piers: b.pier(s, 4.2, GRAN, 2.6); [b.post(s, sd * (b.half(s, sd) + .5), -1.6, 1.6, 2.7, 1.5, GRAN, cap=.07) for sd in (-1, 1)]
# ---- Wandsworth: three plain blue steel spans
b = Br('wandsworth', night(PALEN, .88, (.6, .75, 1.), .7)); b.girder(PLATE, lambda s0, s1: row(6, s0, s1), 3.2, 1.6); b.rail('steel', 'blue'); [b.pier(s, 5.5, GRAN, 2.9, -2.8) for s in b.piers]; b.lamp('tall', 'blue')
# ---- Putney: five granite arches, stone parapet, triple lamps on it
b = Br('putney', night(WARMN, .9, (1, .8, .55), .7)); b.arches(None, PORTL, GRAN, soff=GRAN, deep=.5); b.rail(None, None, stone=GRAN); b.lamp('three', 'sage', base=GRAN)
for a, c in b.spans():
    m_, r = (a + c) / 2, (c - a) / 2 - 2.; arc = lambda s: -3.9 + 2.28 * math.sqrt(max(0, 1 - ((s - m_) / r) ** 2)) ** 1.15
    for s0, s1 in b.cuts(m_ - r, m_ + r, 12): [b.face(sd, s0, s1, .08, (arc(s0), -1.15), (arc(s1), -1.15), BRT, (GRAN[0], GRAN[1], GRAN[2], GRAN[1] + .2)) for sd in (-1, 1)]
for s in b.piers: b.pier(s, 4.6, GRAN, 2.9); [b.post(s, sd * (b.half(s, sd) + .5), -1.6, 1.4, 3.0, 1.5, GRAN, cap=.05) for sd in (-1, 1)]
# ---- Hammersmith: green iron towers with pointed roofs, a flat chain, lattice railing. For walkers only, as in real life
b = Br('hammersmith', night(WARMN, 1.0, (1, .85, .6), .8)); GN, GO = row(3, 0, 2, 9.6, .2, .8), row(2, 0, 2, 9.6, .3, .7); H = 15.
a, c = min(w[0] for w in b.wet), max(w[1] for w in b.wet)
for s0, s1 in b.cuts(a, c, 20): [(b.face(sd, s0, s1, .3, (-1.5, -.02), (-1.5, -.02), PLATE, row(3, s0, s1)), b.top(sd, s0, s1, -6.5, .3, -1.5, PLATE, row(3, s0, s1), down=True)) for sd in (-1, 1)]
b.rail('hammersmith', 'green'); b.lamp('one', 'green'); INN = 3.7
for s in b.piers:
    b.pier(s, 6, GRAN, 3.4)
    for sd in (-1, 1):
        o = sd * (INN + .9); b.post(s, o, -.1, 1.6, 3.2, 2.0, GN, PLATE, cap=.06); b.post(s, o, 1.6, H, 2.5, 1.5, GN, PLATE); [b.post(s, o, z, z + .35, 2.8, 1.8, GO, PLATE) for z in (6.2, 10.6)]; b.post(s, o, H, H + .6, 3.3, 2.3, GN, PLATE, cap=.1); x, y, _ = b.P(s, o, 0); prism(b.m, PLATE, x, y, 1.7, 1.0, H + .6, H + 2.4, 4, GN); prism(b.m, PLATE, x, y, 1.0, 1.15, H + 2.4, H + 2.9, 4, GO); prism(b.m, PLATE, x, y, .95, .1, H + 2.9, H + 6, 4, GN); prism(b.m, PLATE, x, y, .1, .02, H + 6, H + 7.4, 4, GO)
    b.post(s, 0, H - 3.2, H - .3, 1.7, 2 * INN + .4, GN, PLATE); [b.post(s, d * (INN - .5), H - 4.3, H - 3.2, 1.5, .9, GN, PLATE) for d in (-1, 1)]; b.post(s, 0, H - .3, H, 2.1, 2 * INN + .4, GO, PLATE)
for sd in (-1, 1): o = sd * (INN + .9); s1, s2 = b.piers; chain(b, (s1, o, H - .5), (s2, o, H - .5), H - 2.6, 16, .42, GN, .10, .1); chain(b, (a, o, .5), (s1, o, H - .5), 1.8, 7, .42, GN, .10, .1); chain(b, (s2, o, H - .5), (c, o, .5), 1.8, 7, .42, GN, .10, .1)
# ---- Golden Jubilee footbridges: white masts leaning out over the water, fans of rods, steel rails
hx, hz = BG['hungerford']['o']
for k in ('jubilee_w', 'jubilee_e'):
    b = Br(k, night((.96, .97, 1.), 1.12, (.7, .8, 1.), .8, 30)); mid = b.P(b.L / 2, 10, 0); out = 1 if math.hypot(mid[0] + b.o[0] - hx, -mid[1] + b.o[1] - hz) > math.hypot(b.o[0] - hx, b.o[1] - hz) else -1; WT = row(1, 0, 2, 9.6, .2, .8)
    for s0, s1 in b.cuts(b.wet[0][0], b.wet[0][1], 28): [b.face(sd, s0, s1, .15, (-.6, -.0), (-.6, -.0), PLATE, row(1, s0, s1)) for sd in (-1, 1)]
    b.rail('steel', 'white', h=1.2)
    for s in b.piers:
        o = out * (b.half(s, out) + 1.6); T_ = (s, o + out * 3.2, 23.); b.col(s, o - out * .6, -6, -2.4, 1.6, 1.5, CONCR); b.col(s, o - out * .6, -2.4, -2., 1.9, 1.9, CONCR); b.rod((s, o - out * .6, -2.2), T_, .52, WT); b.col(s, T_[1], 22.6, 25., .42, .03, WT, PLATE, 6); [b.rod((s, o - out * .6, -2.), (s + d, out * b.half(s, out), -.4), .22, WT) for d in (-5, 5)]
        for i in range(-4, 5):
            if i: b.rod((s + i * 4.9, out * (b.half(s, out) + .2), .1), (s, T_[1], 22.4 - abs(i) * .25), .085, WT)
        [b.rod((s + d, -out * (b.half(s, 1) + .1), .1), (s, T_[1], 21.6), .085, WT) for d in (-9.8, 9.8)]
# ---- Millennium: a blade of steel, cables low at the sides, two Y-shaped piers
b = Br('millennium', night((.95, .97, 1.), 1.05, (.8, .9, 1.), .8)); a, c = b.wet[0]; ST_ = row(7, 0, 2, 9.6, .2, .8); WT = row(1, 0, 2, 9.6, .2, .8)
for s0, s1 in b.cuts(a, c, 26): [b.face(sd, s0, s1, .1, (-.45, -.0), (-.45, -.0), PLATE, row(1, s0, s1)) for sd in (-1, 1)]
b.rail('steel', 'white', h=1.15); S3 = [a, *b.piers, c]
sagf = lambda s: next((.95 - 1.75 * 4 * w * (1 - w) for p, q_ in zip(S3, S3[1:]) if p <= s <= q_ for w in [(s - p) / (q_ - p)]), .95)
for sd in (-1, 1):
    for i in range(4): N_ = 30; [b.rod((a + (c - a) * j / N_, sd * (2.5 + i * .42), sagf(a + (c - a) * j / N_)), (a + (c - a) * (j + 1) / N_, sd * (2.5 + i * .42), sagf(a + (c - a) * (j + 1) / N_)), .12, WT) for j in range(N_)]
for j in range(1, int((c - a) / 8)):
    s = a + j * 8; z = sagf(s); [b.q(PLATE, [(s, 0, -.75), (s, sd * 4.1, z - .16), (s, sd * 4.1, z + .1), (s, 0, -.42)], ST_, 1, both=True) for sd in (-1, 1)]
for s in b.piers:
    x, y, _ = b.P(s, 0, 0); b.col(s, 0, -6, -2.6, 2.6, 1.7, CONCR, n=12); b.col(s, 0, -2.6, -1.6, 1.7, 1.2, CONCR, n=12)
    for sd in (-1, 1): b.rod((s, sd * .7, -1.9), (s, sd * 4.3, 1.05), .62, WT); b.rod((s, sd * 4.0, .8), (s, sd * 4.6, 1.25), .34, ST_)
# ================ railways over the river. Deck 7.4 up, its own low walls behind these
HR = 7.4
def cols_(b, s, os_, r, u, z1, base=GRAN): [(b.col(s, o, -6, -1.6, r * 1.45, r * 1.4, base), b.col(s, o, -1.6, -1.2, r * 1.5, r * 1.1, base), b.col(s, o, -1.2, z1 - .7, r, r * .92, u, PLATE if u[2] - u[0] < .3 and u in PLU else BRT, 10), b.col(s, o, z1 - .7, z1, r, r * 1.4, u, PLATE if u in PLU else BRT, 10)) for o in os_]
SG, RDP, WTP = row(7, 0, 2, 9.6, .2, .8), row(0, 0, 2, 9.6, .2, .8), row(1, 0, 2, 9.6, .2, .8); PLU = (SG, RDP, WTP)
def beam(b, r, z0, z1, plate, per=12, mt=FILL, e=.35, step=9.6):
    for sd in (-1, 1):
        for s0, s1 in b.cuts(0, b.L, max(1, round(b.L / step))): b.face(sd, s0, s1, e, (z0, z1), (z0, z1), mt, row(r, s0, s1, per), both=mt is FILL); b.bar(sd, s0, s1, e - .2, e + .12, z1 - .1, z1 + .1, PLATE, row(PL_[plate], s0, s1, 9.6, .8, 1)); b.bar(sd, s0, s1, e - .2, e + .12, z0 - .5, z0 + .05, PLATE, row(PL_[plate], s0, s1, 9.6, .1, .6)); b.top(sd, s0, s1, e - .5, e + .12, z0 - .5, PLATE, row(PL_[plate], s0, s1), down=True)
b = Br('hungerford', night(PALEN, .8, (.8, .85, 1.), .6, 30)); beam(b, 6, HR - .7, HR + 3.2, 'sage', per=24)
for s in b.piers: hl, hr = -b.half(s, -1), b.half(s, 1); cols_(b, s, (hl + 1.5, hl + 6, hr - 6, hr - 1.5), 1.35, SG, HR - 1.2); b.post(s, (hl + hr) / 2, HR - 2.1, HR - 1.2, 2.2, hr - hl, SG, PLATE)
b = Br('cannon', night(PALEN, .8, (.35, 1., .75), .9, 30))
for sd in (-1, 1): [b.face(sd, s0, s1, .35, (HR - 1.7, HR + 1.1), (HR - 1.7, HR + 1.1), PLATE, row(7, s0, s1, 14)) or b.bar(sd, s0, s1, .1, .5, HR + 1.0, HR + 1.2, PLATE, row(7, s0, s1, 9.6, .8, 1)) for s0, s1 in b.cuts(0, b.L, 24)]
for s in b.piers: hl, hr = -b.half(s, -1), b.half(s, 1); n = 6; cols_(b, s, [hl + 1.6 + (hr - hl - 3.2) * i / (n - 1) for i in range(n)], 1.25, SG, HR - 1.9); b.post(s, (hl + hr) / 2, HR - 2.1, HR - 1.3, 2.6, hr - hl, SG, PLATE)
def rarch(b, fill, rib, zs, zc, hw, per=12, deep=.7):
    b.arches(fill, rib, rib, zs=zs, zc=zc, ztop=HR - .9, hw=hw, per=per, N=14, deep=deep)
b = Br('blackrail', night(PALEN, .74, (1, .42, .38), 1., 30)); rarch(b, 5, 'red', -1.2, HR - 1.9, 2.4)
for s in b.piers:
    b.pier(s, 5, GRAN, 2.9, -1.2)
    for sd in (-1, 1): b.post(s, sd * (b.half(s, sd) + .9), -1.6, HR + 1.4, 3.6, 2.4, PORTL, cap=.1); b.post(s, sd * (b.half(s, sd) + .9), HR - .6, HR - .2, 4.0, 2.8, PORTL)
for sd in (-1, 1): [(b.face(sd, s0, s1, .25, (HR + .1, HR + 1.3), (HR + .1, HR + 1.3), RAILS, row(7, s0, s1), both=True)) for s0, s1 in b.cuts(0, b.L, 26)]
for s0, s1 in b.cuts(6, b.L - 6, 24):                      # the station's roof over the river, covered in solar panels
    hl, hr = -b.half(s0, -1) - .2, b.half(s0, 1) + .2; w = (hr - hl) / 2; mo = (hl + hr) / 2
    for i in range(4): o0, o1 = hl + (hr - hl) * i / 4, hl + (hr - hl) * (i + 1) / 4; za, zb = (HR + 5.2, HR + 6.1) if i % 2 == 0 else (HR + 6.1, HR + 5.2); q_ = [(s0, o1, zb), (s1, o1, zb), (s1, o0, za), (s0, o0, za)]; b.q(BRT, q_, SOLAR, 1); b.q(PLATE, [(p[0], p[1], p[2] - .15) for p in q_], row(1, s0, s1), -1)
    [b.post(s0, o, HR, HR + 5.2, .22, .22, WTP, PLATE) for o in (hl + .4, hr - .4)]; [b.q(PLATE, [(s0, o, HR + 4.8), (s1, o, HR + 4.8), (s1, o, HR + 5.3), (s0, o, HR + 5.3)], row(1, s0, s1), 1, both=True) for o in (hl, hr)]
gx = Br('blackfriars', night(WARMN, .9)) if 0 else None    # the old bridge's red columns, standing between the two with nothing on top
for i, s in enumerate(b.piers):
    side_ = -1 if math.hypot(*(np.array(b.P(s, -20, 0)[:2]) * (1, -1) + b.o - np.array(BG['blackfriars']['o']))) < math.hypot(*(np.array(b.P(s, 20, 0)[:2]) * (1, -1) + b.o - np.array(BG['blackfriars']['o']))) else 1
    cols_(b, s, [side_ * (b.half(s, side_) + d) for d in (12, 17, 22)], 1.6, RDP, 3.4)
b = Br('grosvenor', night(PALEN, .7, (1, .92, .8), .3, 30)); rarch(b, 4, 'white', -1.6, HR - 1.7, 2.6, per=16, deep=.8)
for s in b.piers: b.pier(s, 5, GRAN, 3.4, -1.0)
for sd in (-1, 1): [b.face(sd, s0, s1, .3, (HR - .1, HR + 1.2), (HR - .1, HR + 1.2), RAILS, row(7, s0, s1), both=True) for s0, s1 in b.cuts(0, b.L, 24)]
for k, r in (('cremorne', 7), ('fulham', 7)):
    b = Br(k, night(PALEN, .8, (.9, .9, 1.), .6, 30)); b.piers = b.piers if len(b.piers) > 2 else [b.L * i / 5 for i in range(1, 5)]; beam(b, r, HR - .6, HR + (1.4 if k == 'cremorne' else 2.6), 'sage', per=18)
    if k == 'cremorne':
        for a, c in b.spans(): [[b.face(sd, s0, s1, .4, (z(s0) - .5, z(s0)), (z(s1) - .5, z(s1)), PLATE, row(7, s0, s1)) for sd in (-1, 1)] + [b.face(sd, s0, s1, .34, (z(s0), HR - 1.), (z(s1), HR - 1.), FILL, row(7, s0, s1, 18), both=True) for sd in (-1, 1)] for z in [lambda s, a=a, c=c: -1. + (HR - .6) * math.sqrt(max(0, 1 - ((2 * s - a - c) / (c - a - 3.6)) ** 2))] for s0, s1 in b.cuts(a + 1.8, c - 1.8, 12)]
    for s in b.piers:
        hl, hr = -b.half(s, -1), b.half(s, 1)
        if k == 'fulham': cols_(b, s, (hl + 1.4, hr - 1.4), 1.3, SG, HR - 1.1); b.post(s, (hl + hr) / 2, HR - 1.9, HR - 1.1, 2., hr - hl, SG, PLATE)
        else: b.pier(s, 3.6, GRAN, 2.2, -1.); b.post(s, (hl + hr) / 2, -1.2, HR - 1.1, 3.0, hr - hl + .4, GRAN)
print('SIGHTS bridges', {k: len(M[k].f) for k in BRAT})
