"""The big sights of London at their true places and sizes: walls and roofs from the map's own 3D pieces (tools/osm/sights_geo.py), with the clock faces, statues, columns and lights added here.
Writes assets/london/sights.glb. Every part is named after its sight and stands round its own middle (js/data/sights.js says where). Run: blender -b --factory-startup --python shot_x.py"""
import sys, os, math, json; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
_s = open(H_ + '/shot_l.py', encoding='utf8').read(); exec(_s[_s.index('import sys, os'):_s.index('# ------')]); exec(_s[_s.index('FL = {}'):_s.index('# ---- Tower Bridge')])
G = json.load(open(H_ + '/../osm/sights_geo.json')); PI = math.pi; import numpy as np
WARM_, WHITE_, GOLD_, COOL_ = (1, .84, .60), (1, .93, .80), (1, .72, .36), (.80, .90, 1)
LIGHT = dict(palace=(WHITE_, 1.25, .8, 24), gallery=(WARM_, 1.3, .8, 24), nelson=(WHITE_, 1.4, .9, 52), btt=(COOL_, .34, .30, 180), tate=(WARM_, .75, .45, 90), globe=(WARM_, 1.0, .7, 14), batt=(WHITE_, .9, 1.25, 100), albert=(WARM_, 1.35, .9, 44), nhm=((1, .80, .54), 1.35, .9, 50), panc=((1, .82, .60), 1.15, .8, 60), bm=(WHITE_, 1.2, .8, 26), abbey=(WHITE_, 1.2, .75, 60),
    stpauls=((.96, .95, .92), 1.15, .95, 100), parliament=((1, .84, .60), 1.05, .62, 90), admiralty=(WARM_, 1.2, .9, 22), canada=((.6, .66, .8), .40, .30, 230), horse=(WARM_, 1.1, .7, 26), harrods=(GOLD_, 1.2, 1.0, 30), cath=(WARM_, .9, .55, 80), marble=(WHITE_, 1.4, 1.1, 14), welling=(WHITE_, 1.35, 1.0, 26), monument=(WHITE_, 1.2, .8, 62), victoria=(WHITE_, 1.35, 1.2, 26), eros=(WARM_, 1.0, 1.0, 12), kings=(WARM_, 1.1, .8, 32), albertm=(GOLD_, 1.4, 1.1, 54), cutty=(WARM_, 1.1, .5, 40), o2=((.72, .78, 1), 1.1, .9, 70))
M = {}; REDO = {'parliament', 'abbey', 'stpauls', 'admiralty', 'horse', 'monument', 'palace', 'gallery', 'bm', 'albert', 'batt', 'kings', 'panc', 'nhm', 'tate', 'btt', 'harrods', 'cath'}
for k, g in G.items():
    c, k0, k1, h = LIGHT[k]; m = M[k] = land(k, flood(c, k0, k1, h, top=.30))
    if k in REDO: continue                                 # built in its own file, below
    for mt, p, uv_, y0 in g['f']: m.poly(T(mt), [tuple(q) for q in p], [tuple(q) for q in uv_])
def loc(k, x, z): return x - G[k]['c'][0], -(z - G[k]['c'][1])
def turn(k, r): x, z, w, d, a = r; X, Y = loc(k, x, z); return X, Y, w, d, math.degrees(a)
DS, TS, LD, SL, RB, GR_ = T('port_ashlar'), T('tb_stone'), T('dome_lead'), T('slates'), T('river_bits'), T('gilt_roof'); DARK = uv(4, 260, 60, 316) ; BR = (.02, .02, .10, .10)
def bx_(m, mt, x, y, z, w, d, h, s=4., skip='d'): m.box(mt, x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h, (0, 0, w / s, h / s), (0, 0, d / s, h / s), (0, 0, w / s, d / s), skip=skip)
def col(m, x, y, z0, z1, r, mt=None, n=10): bx_(m, mt or DS, x, y, z0, r * 2.6, r * 2.6, r * .5); lathe(m, mt or DS, x, y, [(r * 1.15, z0 + r * .5), (r, z0 + r), (r * .86, z1 - r * 1.1), (r * 1.25, z1 - r * .4)], n, 1); bx_(m, mt or DS, x, y, z1 - r * .4, r * 2.7, r * 2.7, r * .4, skip='')
def gable(m, mt, x0, x1, y0, y1, z, h): X = (x0 + x1) / 2; m.poly(mt, [(x0, y0, z), (x1, y0, z), (X, y0, z + h)], [(0, 0), ((x1 - x0) / 4, 0), ((x1 - x0) / 8, h / 4)]); m.poly(mt, [(x1, y1, z), (x0, y1, z), (X, y1, z + h)], [(0, 0), ((x1 - x0) / 4, 0), ((x1 - x0) / 8, h / 4)]); m.quad(LD, (x1, y0, z), (x1, y1, z), (X, y1, z + h), (X, y0, z + h), (0, 0, 2, 2)); m.quad(LD, (x0, y1, z), (x0, y0, z), (X, y0, z + h), (X, y1, z + h), (0, 0, 2, 2))
def man(m, mt, x, y, z, s, r=BR, wings=False, hat=False):  # a standing figure, s metres tall
    k = s / 1.8; b = lambda u, v, w, a, d, h: m.box(mt, x + (u - a / 2) * k, y + (v - d / 2) * k, z + w * k, x + (u + a / 2) * k, y + (v + d / 2) * k, z + (w + h) * k, r, r, r, skip='')
    b(-.12, 0, 0, .18, .24, .85); b(.12, -.05, 0, .18, .24, .85); b(0, 0, .8, .52, .32, .72); b(-.34, -.04, .8, .15, .2, .7); b(.34, -.1, .85, .15, .3, .62); b(0, -.01, 1.55, .24, .26, .28); b(0, .14, .2, .56, .1, 1.1)
    if hat: b(0, -.01, 1.8, .52, .2, .12)
    if wings: [m.poly(mt, [(x + sx * .12 * k, y + .15 * k, z + 1.0 * k), (x + sx * 1.1 * k, y + .5 * k, z + 2.3 * k), (x + sx * .9 * k, y + .5 * k, z + 1.1 * k), (x + sx * .3 * k, y + .2 * k, z + .6 * k)][::sd], [(.05, .05), (.09, .05), (.09, .09), (.05, .09)]) for sx in (-1, 1) for sd in (1, -1)]
def beast(m, mt, x, y, z, s, a, lying=False, r=BR):        # lion or horse: s = length in metres
    c, sn = math.cos(a), math.sin(a)
    def b(u, v, w, L, d, h):
        P = [(x + (u + i * L / 2) * s * c - (v + j * d / 2) * s * sn, y + (u + i * L / 2) * s * sn + (v + j * d / 2) * s * c) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; z0, z1 = z + w * s, z + (w + h) * s
        for i in range(4): p, q = P[i], P[(i + 1) % 4]; m.quad(mt, (*p, z0), (*q, z0), (*q, z1), (*p, z1), r)
        m.quad(mt, *[(*p, z1) for p in P], r)
    if lying: b(0, 0, 0, .78, .30, .30); b(.34, 0, .22, .26, .34, .36); b(.50, 0, .28, .12, .18, .18); [b(.48, v, 0, .30, .09, .10) for v in (-.11, .11)]; b(-.3, 0, .02, .26, .38, .26)
    else: b(0, 0, .42, .62, .22, .26); b(.34, 0, .58, .18, .14, .34); b(.46, 0, .80, .24, .11, .12); [b(u, v, 0, .07, .07, .46) for u in (-.26, .24) for v in (-.08, .08)]
# ---- Parliament: sights_parl.py
exec(open(H_ + '/sights_parl.py', encoding='utf8').read()); parliament(G['parliament'], M['parliament'])
CHAR = (.02, .27, .10, .35)                                # the near-black swatch: old bronze, deep shade
def loft(m, mt, P, rings, n=8, uv_=CHAR):                  # rings: (along, side, up, half width, half height); P turns (along, side, up) into a place
    R_ = [[P(a, b + math.cos(2 * PI * i / n) * w, c + math.sin(2 * PI * i / n) * h) for i in range(n)] for a, b, c, w, h in rings]
    for A_, B2 in zip(R_, R_[1:]):
        for i in range(n): j = (i + 1) % n; m.quad(mt, A_[i], A_[j], B2[j], B2[i], uv_)
    m.poly(mt, R_[0][::-1], [(uv_[0], uv_[1])] * n); m.poly(mt, R_[-1], [(uv_[2], uv_[3])] * n)
OLDB = (.27, .02, .35, .10)
def lion(m, x, y, z, L, t):                                # lying down, head up, paws out in front
    s_ = L / 6.2; c, d = math.cos(t), math.sin(t); P = lambda a, b, h: (x + (a * c - b * d) * s_, y + (a * d + b * c) * s_, z + h * s_); LF = lambda q, n=8: loft(m, RB, P, q, n, OLDB)
    LF([(-2.9, 0, .8, .25, .3), (-2.6, 0, .95, .85, .85), (-1.9, 0, 1.0, 1.05, 1.0), (-.8, 0, 1.0, .85, .92), (.3, 0, 1.15, .9, 1.0), (1.0, 0, 1.45, .95, 1.15), (1.5, 0, 1.7, .6, .8)])         # body
    LF([(.55, 0, 2.05, .5, .7), (.8, 0, 2.4, 1.0, 1.1), (1.25, 0, 2.65, 1.12, 1.22), (1.65, 0, 2.75, .95, 1.05), (1.8, 0, 2.75, .6, .7)], 10)      # mane
    LF([(1.6, 0, 2.8, .62, .68), (2.1, 0, 2.8, .52, .55), (2.35, 0, 2.62, .36, .34), (2.62, 0, 2.55, .3, .26)]); LF([(1.7, 0, 2.3, .4, .25), (2.3, 0, 2.28, .26, .16), (2.5, 0, 2.3, .18, .1)], 6)      # face, jaw
    for q in (-1, 1):
        LF([(1.35, q * .6, 3.55, .2, .2), (1.42, q * .62, 3.75, .1, .12)], 6)                                                                      # ears
        LF([(.6, q * .72, .7, .42, .55), (1.6, q * .72, .42, .34, .40), (2.9, q * .72, .3, .3, .3), (3.3, q * .72, .28, .36, .28), (3.6, q * .72, .2, .24, .18)])          # forelegs
        LF([(-2.7, q * .95, .7, .3, .5), (-2.0, q * 1.05, .85, .5, .85), (-1.3, q * 1.05, .65, .4, .6), (-.9, q * 1.1, .3, .3, .3), (-.3, q * 1.15, .22, .28, .22)])       # haunches
    LF([(-2.7, .2, .5, .14, .14), (-2.9, .9, .3, .12, .12), (-2.4, 1.6, .2, .12, .12), (-1.6, 1.75, .2, .2, .18)], 6)                             # tail
# ---- Nelson: the figure, bronze lions, square lamps
# ---- Globe: dark timbers on white walls
k = 'globe'; m = M[k]; B0 = [loc(k, *p) for p in G[k]['base']]; B0 = B0 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(B0, B0[1:])) > 0 else B0[::-1]
for i_, (a, b) in enumerate(zip(B0, B0[1:])):
    L = math.dist(a, b); nx, ny = (b[1] - a[1]) / L * .16, -(b[0] - a[0]) / L * .16; P_ = lambda t, z, o=1: (a[0] + (b[0] - a[0]) * t / L + nx * o, a[1] + (b[1] - a[1]) * t / L + ny * o, z); st = lambda t0, z0, t1, z1, w, v=False: m.quad(RB, P_(t0, z0), P_(t1, z1), P_(t1, z1 + w), P_(t0, z0 + w), BR) if not v else m.quad(RB, P_(t0, z0), P_(t0 + w, z0), P_(t0 + w, z1), P_(t0, z1), BR)
    [st(0, z, L, z, .28) for z in (3.0, 6.1, 9.3)]; n_ = max(1, round(L / 1.5)); [st(min(L - .24, max(0, t * L / n_ - .12)), .4, 0, 9.4, .24, True) for t in range(n_ + 1)]
    if L > 4: [st(L * u, z, L * (u + .22), z + 2.6, .26) for u, z in ((.03, 3.3), (.75, 6.4))]; [(m.quad(T('lit_cath'), P_(L * .5 - .5, z, 1.2), P_(L * .5 + .5, z, 1.2), P_(L * .5 + .5, z + 1.2, 1.2), P_(L * .5 - .5, z + 1.2, 1.2), (lambda *a: (a[0] / 512, 1 - a[3] / 512, a[2] / 512, 1 - a[1] / 512))(304 + 114 * (i_ % 2), 340, 348 + 114 * (i_ % 2), 440)), [m.quad(RB, P_(L * .5 + u0, z0, 1.4), P_(L * .5 + u1, z0, 1.4), P_(L * .5 + u1, z1, 1.4), P_(L * .5 + u0, z1, 1.4), BR) for u0, u1, z0, z1 in ((-.6, -.46, z - .1, z + 1.3), (.46, .6, z - .1, z + 1.3), (-.6, .6, z - .12, z), (-.6, .6, z + 1.2, z + 1.32), (-.04, .04, z, z + 1.2))]) for z in (4.1, 7.3)]
# ---- Marble Arch: three arches; Wellington Arch: one, with the chariot
def arches(m, w, d, h, spans, top, mt=DS):                 # spans: (from, to, height of the crown) along the front; solid everywhere else
    xs = [-w / 2]
    for x0, x1, ch in spans:
        m.box(mt, xs[-1], -d / 2, 0, x0, d / 2, h, (xs[-1] / 4, 0, x0 / 4, h / 4), (0, 0, d / 4, h / 4), skip='dt'); xs.append(x1); r = (x1 - x0) / 2; sp = ch - r; N = 10; X = (x0 + x1) / 2
        for i in range(N):
            a, b = PI * i / N, PI * (i + 1) / N; p, q = (X - math.cos(a) * r, sp + math.sin(a) * r), (X - math.cos(b) * r, sp + math.sin(b) * r); m.poly(mt, [(p[0], -d / 2, p[1]), (q[0], -d / 2, q[1]), (q[0], -d / 2, h), (p[0], -d / 2, h)], [(v[0] / 4, v[1] / 4) for v in (p, q, (q[0], h), (p[0], h))]); m.poly(mt, [(q[0], d / 2, q[1]), (p[0], d / 2, p[1]), (p[0], d / 2, h), (q[0], d / 2, h)], [(v[0] / 4, v[1] / 4) for v in (q, p, (p[0], h), (q[0], h))]); m.poly(mt, [(p[0], -d / 2, p[1]), (p[0], d / 2, p[1]), (q[0], d / 2, q[1]), (q[0], -d / 2, q[1])], [(0, i / 4), (d / 4, i / 4), (d / 4, (i + 1) / 4), (0, (i + 1) / 4)])
    m.box(mt, xs[-1], -d / 2, 0, w / 2, d / 2, h, (xs[-1] / 4, 0, w / 8, h / 4), (0, 0, d / 4, h / 4), skip='dt'); bx_(m, mt, 0, 0, h, w + 1.2, d + 1.2, .8, skip=''); bx_(m, mt, 0, 0, h + .8, w - .6, d - .6, top); 
# ---- the first group: Abbey, St Paul's, Admiralty Arch, Horse Guards, the Monument
exec(open(H_ + '/sights_dress.py', encoding='utf8').read()); exec(open(H_ + '/sights_a.py', encoding='utf8').read()); exec(open(H_ + '/sights_b.py', encoding='utf8').read()); exec(open(H_ + '/sights_c.py', encoding='utf8').read()); exec(open(H_ + '/sights_br.py', encoding='utf8').read())
# ---- the Monument's golden urn of flames
k = 'monument'; m = M[k]; lathe(m, GR_, 0, 0, [(.8, 58), (1.5, 59), (1.2, 60.4), (.7, 61.4), (.05, 62.6)], 8, 1, .3)
# ---- Piccadilly Lights: the curved screen on the corner
LN_ = [(-3911.2, -451.1), (-3901.7, -447.1), (-3890.5, -442.3), (-3887.2, -441.3), (-3883.7, -441.2), (-3880.6, -441.8), (-3878.0, -443.0), (-3875.6, -445.8), (-3873.9, -449.7)]; m = land('picc', lambda p, n: (1, 1, 1)); C_ = (-3890, -445); q = [(x - C_[0], -(z - C_[1])) for x, z in LN_]; S_ = [0]; [S_.append(S_[-1] + math.dist(a, b)) for a, b in zip(q, q[1:])]
off = lambda p, i: (p[0] + 0, p[1] - .55)
for i, (a, b) in enumerate(zip(q, q[1:])): m.quad(T('glow_picc'), (a[0], a[1] - .5, 6), (b[0], b[1] - .5, 6), (b[0], b[1] - .5, 23), (a[0], a[1] - .5, 23), (S_[i] / S_[-1], 0, S_[i + 1] / S_[-1], 1)); [m.box(RB, min(a[0], b[0]), min(a[1], b[1]) - .6, z, max(a[0], b[0]) + .02, max(a[1], b[1]) - .3, z + .5, BR, skip='') for z in (5.5, 23)]
# ---- Harrods: thousands of bulbs along the edges
k = 'harrods'; m = land('harrods_glow', lambda p, n: (1, .80, .45)); GL = T('glow_winlit'); B0 = G[k]['base']; r = [loc(k, *p) for p in B0]; r = r if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:])) > 0 else r[::-1]
for a, b in zip(r, r[1:]):
    L = math.dist(a, b); n = max(1, round(L / 1.0)); nx, ny = (b[1] - a[1]) / max(L, .01), -(b[0] - a[0]) / max(L, .01)
    for z in (6.2, 14.0, 20.6, 26.1):
        for i in range(n): x, y = a[0] + (b[0] - a[0]) * (i + .5) / n + nx * .25, a[1] + (b[1] - a[1]) * (i + .5) / n + ny * .25; tx, ty = (b[0] - a[0]) / L * .13, (b[1] - a[1]) / L * .13; m.quad(GL, (x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + .26), (x - tx, y - ty, z + .26), (.4, .4, .6, .6))
# ---- Cutty Sark: the clipper in her dry dock, on a wave of glass, three masts with yards and rigging
PALE, WOOD = (.27, .27, .35, .35), (.52, .52, .60, .60)
if 'cutty' in G:
    k = 'cutty'; m = M[k]; X, Y, w, d, a = turn(k, G[k]['mk']['rect']); t = math.radians(a); c_, s_ = math.cos(t), math.sin(t); Lh = w / 2; P = lambda u, v, z: (X + u * c_ - v * s_, Y + u * s_ + v * c_, z)
    lens = lambda f: max(.02, (1 - abs(f) ** 2.6)) ** .62
    N = 18; FS = [-1 + 2 * i / N for i in range(N + 1)]; sheer = lambda f: 8.6 + 1.5 * f * f + (.7 * f if f > 0 else 0)
    for sd in (-1, 1):
        for f0, f1 in zip(FS, FS[1:]):
            for (z0, k0), (z1, k1), uv_ in (((1.2, .30), (3.6, .80), (.77, .27, .85, .35)), ((3.6, .80), (6.6, 1.0), CHAR), ((6.6, 1.0), (1.0, .98), CHAR)):
                a0, a1 = (sheer(f0), sheer(f1)) if z1 == 1.0 else (z1, z1); q = [P(f0 * Lh, sd * lens(f0) * 5.4 * k0, z0), P(f1 * Lh, sd * lens(f1) * 5.4 * k0, z0), P(f1 * Lh, sd * lens(f1) * 5.4 * k1, a1), P(f0 * Lh, sd * lens(f0) * 5.4 * k1, a0)]; m.quad(RB, *(q if sd < 0 else q[::-1]), uv_)
            q = [P(f0 * Lh, sd * lens(f0) * 5.46, 7.3), P(f1 * Lh, sd * lens(f1) * 5.46, 7.3), P(f1 * Lh, sd * lens(f1) * 5.46, 7.45), P(f0 * Lh, sd * lens(f0) * 5.46, 7.45)]; m.quad(T('glow_gold') if os.path.exists(H_ + '/tex/glow_gold.png') else RB, *(q if sd < 0 else q[::-1]), (.4, .4, .6, .6))
            q = [P(f0 * Lh * 1.02, sd * (lens(f0) * 5.2 + 2.6), 0), P(f1 * Lh * 1.02, sd * (lens(f1) * 5.2 + 2.6), 0), P(f1 * Lh, sd * lens(f1) * 5.0, 3.5), P(f0 * Lh, sd * lens(f0) * 5.0, 3.5)]; m.quad(T('lit_opale'), *(q if sd < 0 else q[::-1]), (0, .5, .25, .75))
    for f0, f1 in zip(FS, FS[1:]): m.quad(RB, P(f0 * Lh, -lens(f0) * 5.3, sheer(f0) - .9), P(f1 * Lh, -lens(f1) * 5.3, sheer(f1) - .9), P(f1 * Lh, lens(f1) * 5.3, sheer(f1) - .9), P(f0 * Lh, lens(f0) * 5.3, sheer(f0) - .9), WOOD)
    for u, w_, h_ in ((-.62, 3.0, 2.0), (-.1, 3.4, 2.1), (.45, 3.2, 2.0)): m.at(*P(u * Lh, 0, 0)[:2], 0, a); m.box(RB, -3.2, -w_ / 2, 7.6, 3.2, w_ / 2, 7.6 + h_, PALE, PALE, WOOD, skip='d')
    m.at(0, 0); rod(m, P(Lh * .92, 0, 9.4), P(Lh * 1.36, 0, 13.6), .3, WOOD, RB); TOP = []
    for u, H_m in ((.50, 44), (.02, 47), (-.52, 40)):
        rod(m, P(u * Lh, 0, 7), P(u * Lh - 1.0, 0, H_m * .55), .42, WOOD, RB); rod(m, P(u * Lh - 1.0, 0, H_m * .55), P(u * Lh - 1.6, 0, H_m), .22, WOOD, RB); TOP.append((u, H_m))
        for z_, hw in ((.36, 11.5), (.50, 10.0), (.62, 8.6), (.74, 6.8), (.86, 5.0)): rod(m, P(u * Lh - .8, -hw, H_m * z_), P(u * Lh - .8, hw, H_m * z_), .16, CHAR, RB); rod(m, P(u * Lh - .8, -hw * .92, H_m * z_ + .3), P(u * Lh - .8, hw * .92, H_m * z_ + .3), .2, PALE, RB)
        for sd in (-1, 1): [rod(m, P(u * Lh + o, sd * lens(u) * 5.3, 9), P(u * Lh - .9, sd * .3, H_m * z_), .05, CHAR, RB) for o in (-2.4, -.8, .8) for z_ in (.52, .8)]
    for (u0, h0), (u1, h1) in zip([(1.33, 13.4), *TOP], [*TOP, (-.98, 10)]): rod(m, P(u0 * Lh, 0, h0 * (1 if u0 > 1 else .97)), P(u1 * Lh, 0, h1 * (.5 if h1 > 20 else 1)), .05, CHAR, RB); rod(m, P(u0 * Lh, 0, h0), P(u1 * Lh, 0, h1 * (.97 if h1 > 20 else 1)), .05, CHAR, RB)
# ---- The O2: a shallow white dome on twelve yellow masts
if 'o2' in G:
    k = 'o2'; m = M[k]; X, Y, w, d, a = turn(k, G[k]['mk']['rect']); R0 = min(w, d) / 2 * .97; N = 48; Zr = lambda r: 5 + 46 * (1 - (r / R0) ** 2) ** .9 if r < R0 else 5.0; RR = [R0, R0 * .9, R0 * .76, R0 * .58, R0 * .38, R0 * .18, .5]
    for (r0, r1) in zip(RR, RR[1:]):
        for i in range(N):
            t0, t1 = 2 * PI * i / N, 2 * PI * (i + 1) / N; q = [(X + math.cos(t) * r_, Y + math.sin(t) * r_, Zr(r_) - (1.1 if (i + e) % 2 else 0) * (r_ / R0)) for t, r_, e in ((t0, r0, 0), (t1, r0, 1), (t1, r1, 1), (t0, r1, 0))]; m.quad(RB, *q, PALE) if 0 else m.poly(T('sight_tent'), q, [(j_ / 1, v_ / R0 * 3) for j_, v_ in ((0, r0), (1, r0), (1, r1), (0, r1))])
    [m.quad(T('lit_btt'), (X + math.cos(t0) * R0, Y + math.sin(t0) * R0, 0), (X + math.cos(t1) * R0, Y + math.sin(t1) * R0, 0), (X + math.cos(t1) * R0, Y + math.sin(t1) * R0, 5), (X + math.cos(t0) * R0, Y + math.sin(t0) * R0, 5), (0, .25 * (i % 3) + .01, 1, .25 * (i % 3) + .26)) for i in range(N) for t0, t1 in [(2 * PI * i / N, 2 * PI * (i + 1) / N)]]
    for i in range(12):
        t = 2 * PI * (i + .5) / 12; dx, dy = math.cos(t), math.sin(t); B_o = (X + dx * R0 * .54, Y + dy * R0 * .54); T_o = (X + dx * R0 * .74, Y + dy * R0 * .74, 100); GD_ = (.77, .52, .85, .60); rod(m, (*B_o, Zr(R0 * .54) - 2), T_o, .9, GD_, RB); bx_(m, T('glow_red'), T_o[0], T_o[1], 100, .8, .8, .8)
        for j in range(5): tt = t + (j - 2) * .11; [rod(m, T_o, (X + math.cos(tt) * r_, Y + math.sin(tt) * r_, Zr(r_)), .12, PALE, RB) for r_ in (R0 * .93, R0 * .3)]
lm = [m.build() for m in objs]
for o in lm:
    me = o.data; ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); f = FL[o.name]
    for p in me.polygons:
        for li in p.loop_indices: v = f(me.vertices[me.loops[li].vertex_index].co, p.normal); k = 1 / max(SCALE, *v); ca.data[li].color = (*[x * k for x in v], 1)
    me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
export(lm, H_ + '/../../assets/london/sights.glb')
json.dump({**{k: g['c'] + [g['top']] for k, g in G.items()}, 'picc': [C_[0], C_[1], 0], 'harrods_glow': G['harrods']['c'] + [0], 'wbridge': [-3000, 597, 40], **{k: [*v, 40] for k, v in BRAT.items()}}, open(H_ + '/../osm/sights_at.json', 'w')); print('SIGHTS', len(lm), sum(len(o.data.polygons) for o in lm))
