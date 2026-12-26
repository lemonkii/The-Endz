"""The Underground: a stair kiosk for the street, one station (ticket hall, platform, tunnel) shared by all eight stops, and the train.
Axes: x down the stairs into the station, y along the platform, z up; 0 = the top step, at street level. blender -b --factory-startup --python build_tube.py"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; reset(); QUICK = 'quick' in sys.argv
F = -6.0; TR = -6.95; X0, X1 = .4, 11.0; HY = 6.0; HX = 22.0; PX0, PX1 = 23.0, 28.0; PL = 36.0; TX = 29.52; FAR = 31.6; TOP = F + 3.0
M_ = {}; T = lambda n: M_.setdefault(n, mat(n, n)); TI, FL, ED, RG, BL_, BT, GL, TM = (lambda: T('tube_tile'), lambda: T('tube_floor'), lambda: T('tube_edge'), lambda: T('tube_ring'), lambda: T('tube_ballast'), lambda: T('tube_bits'), lambda: M_.setdefault('g', mat('glow_loop', 'glow_loop', emit=True)), lambda: T('tube_timber'))
cell = lambda i, a=0, b=0, c=1, d=1: ((i % 4 + a) / 4 + .002, 1 - (i // 4 + 1 - b) / 4 + .002, (i % 4 + c) / 4 - .002, 1 - (i // 4 + 1 - d) / 4 - .002)
CREAM, BLUE, RED, DARK = cell(7, .05, .55, .45, .95), cell(7, .55, .55, .95, .95), cell(7, .05, .05, .45, .45), cell(7, .55, .05, .95, .45); STEEL, YEL, GREY, BLK = cell(8, .05, .55, .45, .95), cell(8, .55, .55, .95, .95), cell(8, .05, .05, .45, .45), cell(8, .55, .05, .95, .45)
gl = lambda x0, y0, x1, y1: (x0 / 1024 + .0005, 1 - y1 / 1024 + .0005, x1 / 1024 - .0005, 1 - y0 / 1024 - .0005); NAME = lambda k: gl(0, k * 72, 1023, k * 72 + 71); UND, OUT, TRN, BOARD, LITE, WARM, LBS, DEP = gl(0, 576, 1023, 675), gl(0, 676, 511, 747), gl(512, 676, 1023, 747), gl(0, 748, 511, 875), gl(520, 752, 1010, 806), gl(520, 818, 1010, 870), gl(0, 876, 1023, 949), gl(0, 950, 1023, 1023)
from signlib import *; BARS.update(bt=BT, gl=GL, bar=STEEL, back=DARK); AD, CD, MP = (lambda: T('tube_ads')), (lambda: T('tube_cards')), (lambda: T('tube_map')); up_ = lambda i: AD() if i < 8 else MP()
SOL, LIT = [], []
def solid(x0, y0, x1, y1, z0, z1): SOL.append([round(v, 3) for v in (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), z0, z1)])
def lamp(x, y, z, e, c=(1, .93, .76), game=True, size=.3):
    l = bpy.data.lights.new('l', 'POINT'); l.energy = e; l.color = c; l.shadow_soft_size = size; o = bpy.data.objects.new('l', l); o.location = (x, y, z); bpy.context.collection.objects.link(o)
    if game: LIT.append([round(v, 2) for v in (x, y, z, e, *c)])
def wall(m, a, b, z0, z1, tex, w=3., h=3., cut=1.6, z=None):
    """faces left of a -> b when you walk along it: a, b = (x, y), seen from the room a is on the right"""
    L = math.dist(a, b); m.quad(tex, (*b, z0), (*a, z0), (*a, z1), (*b, z1), (0, (z0 - (z if z is not None else z0)) / h, L / w, (z1 - (z if z is not None else z0)) / h), cut)
def plate(m, r, *q, skip='', cut=0): m.box(BT(), *q, r, r, r, skip=skip, cut=cut)
def sign(m, r, a, b, z0, z1): m.quad(GL(), (*a, z0), (*b, z0), (*b, z1), (*a, z1), r)
fall = lambda x: .05 if x <= X0 else F if x >= X1 else .05 + (F - .05) * (x - X0) / (X1 - X0)
W_ = 1.45

# ------------------------------------------------------------------ the kiosk on the street
k = Mesh('kiosk'); x0, x1, y1, h = -.3, 8.6, 1.95, 2.75
for s_ in (1, -1):
    a, b = ((x1, s_ * y1), (x0, s_ * y1)); a, b = (a, b) if s_ > 0 else (b, a); q = lambda z0, z1, t, r: k.quad(t, (*a, z0), (*b, z0), (*b, z1), (*a, z1), r)          # outside
    q(0, .95, TI(), (0, 0, 8.9 / 3, .95 / 3)); q(.95, 1.03, BT(), STEEL); q(1.03, 2.32, BT(), CREAM) if 0 else None
    for i in range(5):                                       # upper half: glazing bars and adverts, open over the stairs
        u0 = x0 + i * 1.78; k.box(BT(), u0, s_ * y1 - .05, .95, u0 + .09, s_ * y1 + .05, h, DARK, DARK, DARK, skip='td')
        if i in (1, 3, 4): framed(k, MP() if i == 3 else BT(), WHOLE if i == 3 else cell((3, 6)[s_ > 0] if i == 1 else (4, 5)[s_ > 0]), u0 + .95, s_ * (y1 - .02), (0, s_), 1.24, 1.20, 1.09, d=.06)
    pa, pb = (x1 + .1, s_ * (y1 + .13)), (x0 - .1, s_ * (y1 + .13)); psign(k, UND, (x0 + x1) / 2, s_ * (y1 + .05), (0, s_), 4.6, 2.41, 2.86, d=.08)
    for xx in (1.6, 4.15, 6.7): k.box(BT(), xx - .012, *sorted((s_ * (y1 + .10), s_ * (y1 + .42)))[:1], 3.02, xx + .012, sorted((s_ * (y1 + .10), s_ * (y1 + .42)))[1], 3.045, DARK, DARK, DARK); ya, yb = sorted((s_ * (y1 + .30), s_ * (y1 + .46))); k.box(BT(), xx - .2, ya, 2.96, xx + .2, yb, 3.03, DARK, DARK, DARK, skip='d'); k.quad(GL(), (xx - .19, yb, 2.962), (xx + .19, yb, 2.962), (xx + .19, ya, 2.962), (xx - .19, ya, 2.962), WARM)      # lamps on arms over the name
    ia, ib = ((-.0, s_ * W_), (8.2, s_ * W_)); ia, ib = (ia, ib) if s_ > 0 else (ib, ia); k.quad(TI(), (*ia, 0), (*ib, 0), (*ib, .98), (*ia, .98), (0, 0, 8.2 / 3, .98 / 3), .9)      # inside, above the steps
    k.quad(BT(), *((( -.0, W_, .98), (x1, W_, .98), (x1, y1, .98), (-.0, y1, .98)) if s_ > 0 else ((-.0, -y1, .98), (x1, -y1, .98), (x1, -W_, .98), (-.0, -W_, .98))), STEEL)
    k.quad(TI(), *(((x0, y1, 0), (x0, W_, 0), (x0, W_, 1.0), (x0, y1, 1.0)) if s_ > 0 else ((x0, -W_, 0), (x0, -y1, 0), (x0, -y1, 1.0), (x0, -W_, 1.0))), (0, 0, .17, .33)); k.box(BT(), x0, s_ * W_ - .001 if s_ > 0 else -y1, .98, 0, y1 if s_ > 0 else -W_, 1.03, STEEL, STEEL, STEEL, skip='d'); k.quad(TI(), *(((x0, W_, 0), (0, W_, 0), (0, W_, 1), (x0, W_, 1)) if s_ > 0 else ((0, -W_, 0), (x0, -W_, 0), (x0, -W_, 1), (0, -W_, 1))), (0, 0, .1, .33))
wall(k, (x1, y1), (x1, -y1), 0, 2.4, TI()) if 0 else k.quad(TI(), (x1, -y1, 0), (x1, y1, 0), (x1, y1, 2.45), (x1, -y1, 2.45), (0, 0, 1.3, .816), .9); k.quad(TI(), (8.1, W_, -.3), (8.1, -W_, -.3), (8.1, -W_, h), (8.1, W_, h), (0, 0, .97, 1), .9)
k.quad(FL(), (7.4, -W_, .05), (8.1, -W_, .05), (8.1, W_, .05), (7.4, W_, .05), (0, 0, .35, 1.4)); k.box(BT(), 7.36, -W_, .05, 7.42, W_, 1.05, DARK, DARK, DARK, skip='d')
k.box(BT(), x0 - .25, -y1 - .12, h, x1 + .12, y1 + .12, h + .2, BLUE, BLUE, GREY, cut=1.5); sign(k, gl(150, 576, 873, 675), (x0 - .262, y1), (x0 - .262, -y1), h - .34, h + .2); [k.box(BT(), x0 - .285, -y1 - .13, z_, x0 - .19, y1 + .13, z_ + .035, STEEL, STEEL, STEEL) for z_ in (h - .375, h + .2)]; [(k.box(BT(), x0 - .60, yy - .012, h + .27, x0 - .2, yy + .012, h + .295, DARK, DARK, DARK), k.box(BT(), x0 - .66, yy - .2, h + .21, x0 - .50, yy + .2, h + .285, DARK, DARK, DARK, skip='d'), k.quad(GL(), (x0 - .65, yy + .19, h + .212), (x0 - .51, yy + .19, h + .212), (x0 - .51, yy - .19, h + .212), (x0 - .65, yy - .19, h + .212), WARM)) for yy in (-1.2, 0, 1.2)]; k.box(BT(), x0 - .25, -y1, h - .34, x0 - .19, y1, h, BLUE, BLUE, BLUE, skip='t')
for x in (1.2, 4.2, 7.0): k.box(BT(), x - .5, -.09, h - .07, x + .5, .09, h, GREY, GREY, GREY, skip='td'); k.quad(GL(), (x - .5, .09, h - .072), (x + .5, .09, h - .072), (x + .5, -.09, h - .072), (x - .5, -.09, h - .072), LITE); lamp(x, 0, h - .3, 26, game=False)
# ------------------------------------------------------------------ stairs and shaft
s = Mesh('shaft'); N = 30
for i in range(N):
    a, b = X0 + (X1 - X0) * i / N, X0 + (X1 - X0) * (i + 1) / N; zt = .05 + (F - .05) * i / N; zb = .05 + (F - .05) * (i + 1) / N
    s.quad(BT(), (b, W_, zb), (b, -W_, zb), (b, -W_, zt - .0), (b, W_, zt - .0), GREY, .9) if 0 else None
    s.quad(BT(), (a, W_, zb), (a, -W_, zb), (a, -W_, zt), (a, W_, zt), DARK, 1.) if 0 else s.quad(FL(), (a, -W_, zb), (b, -W_, zb), (b, W_, zb), (a, W_, zb), (0, 0, .2, 1.4), 1.); s.quad(BT(), (a, W_, zb), (a, -W_, zb), (a, -W_, zt), (a, W_, zt), GREY, 1.); s.quad(BT(), (a, -W_, zb + .004), (a + .05, -W_, zb + .004), (a + .05, W_, zb + .004), (a, W_, zb + .004), YEL)
s.quad(FL(), (0, -W_, .05), (X0, -W_, .05), (X0, W_, .05), (0, W_, .05), (0, 0, .2, 1.4), 1.); CE = lambda x: -.35 if x <= 7.4 else -.35 + (TOP + .35) * (x - 7.4) / (X1 - 7.4)
xs = [0, .4] + [X0 + (X1 - X0) * i / 10 for i in range(1, 11)] + [7.4]; xs = sorted(set(xs))
for a, b in zip(xs, xs[1:]):
    za, zb = fall(a) - .26, fall(b) - .26; ta, tb = (0, 0) if b <= 7.41 else (CE(a), CE(b)); v = lambda x, z: ((z - fall(x)) / 3)
    s.quad(TI(), (a, W_, za), (b, W_, zb), (b, W_, tb), (a, W_, ta), (0, 0, 1, 1)) if 0 else [s.poly(TI(), [(a, W_, za), (b, W_, zb), (b, W_, tb), (a, W_, ta)][::-1] if o < 0 else [(a, W_, za), (b, W_, zb), (b, W_, tb), (a, W_, ta)], [(a / 3, 0), (b / 3, 0), (b / 3, v(b, tb)), (a / 3, v(a, ta))][::-1] if o < 0 else [(a / 3, 0), (b / 3, 0), (b / 3, v(b, tb)), (a / 3, v(a, ta))]) for o in (-1,)] if 0 else None
    A = [(a, W_, za), (a, W_, ta), (b, W_, tb), (b, W_, zb)]; U = [(a / 3, -.087), (a / 3, v(a, ta)), (b / 3, v(b, tb)), (b / 3, -.087)]; s.poly(TI(), A[::-1], U[::-1]); s.poly(TI(), [(p[0], -W_, p[2]) for p in A], U)
    if b > 7.41: s.quad(BT(), (a, W_, ta), (b, W_, tb), (b, -W_, tb), (a, -W_, ta), CREAM, 1.2)
s.quad(BT(), (7.4, W_, -.35), (7.4, -W_, -.35), (7.4, -W_, .05), (7.4, W_, .05), CREAM)
for s_ in (1, -1):                                            # handrails
    y = s_ * (W_ - .07)
    for a, b in ((X0, X1),): p = [(a, y - .03, .95), (b, y - .03, F + .95), (b, y + .03, F + .95), (a, y + .03, .95)]; s.poly(BT(), p, [(STEEL[0], STEEL[1]), (STEEL[2], STEEL[1]), (STEEL[2], STEEL[3]), (STEEL[0], STEEL[3])]); yy = y - .03 * s_; q = [(a, yy, .88), (b, yy, F + .88), (b, yy, F + .95), (a, yy, .95)]; s.poly(BT(), q if s_ > 0 else q[::-1], [(STEEL[0], STEEL[1]), (STEEL[2], STEEL[1]), (STEEL[2], STEEL[3]), (STEEL[0], STEEL[3])])
s.box(GL(), 8.2, -.6, CE(8.2) - .16, 8.25, .6, CE(8.2) - .02, TRN, DARK, DARK) if 0 else sign(s, TRN, (8.0, .75), (8.0, -.75), CE(8.0) - .30, CE(8.0) - .04)
for x in (8.6, 10.2): s.quad(GL(), (x - .35, .1, CE(x) - .05), (x + .35, .1, CE(x) - .27), (x + .35, -.1, CE(x) - .27), (x - .35, -.1, CE(x) - .05), LITE); lamp(x, 0, CE(x) - .5, 30)
lamp(3.4, 0, -.6, 34); lamp(6.2, 0, -1.6, 34)
solid(-.3, -W_ - .5, 8.1, -W_, -8, 1.0); solid(-.3, W_, 8.1, W_ + .5, -8, 1.0); solid(8.1, -W_ - .5, X1, -W_, -8, -.3); solid(8.1, W_, X1, W_ + .5, -8, -.3); solid(8.1, -2, 8.6, 2, -.3, 3); solid(7.36, -W_, 8.6, W_, -.34, 1.1); [solid(a, -W_, a + .6, W_, CE(a + .6), CE(a) + .5) for a in (8.6, 9.2, 9.8, 10.4)]
# ------------------------------------------------------------------ ticket hall
m = Mesh('hall'); O = W_
def floor(m, x0, y0, x1, y1, z=F): m.quad(FL(), (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (0, 0, (x1 - x0) / 2, (y1 - y0) / 2), 1.6)
def ceil(m, x0, y0, x1, y1, z=TOP, t=None, r=None): m.quad(t or BT(), (x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z), r or CREAM, 1.8)
floor(m, X1, -HY, HX, HY); ceil(m, X1, -HY, HX, HY)
IN = [(-4.5, -2.1), (2.1, 4.5)]
wall(m, (X1, -HY), (X1, -O), F, TOP, TI()); wall(m, (X1, O), (X1, HY), F, TOP, TI()); wall(m, (X1, HY), (HX, HY), F, TOP, TI()); wall(m, (HX, -HY), (X1, -HY), F, TOP, TI())
ys = [-HY, *[v for p in IN for v in p], HY]
for a, b in zip(ys[::2], ys[1::2]): wall(m, (HX, b), (HX, a), F, TOP, TI()); wall(m, (PX0, a), (PX0, b), F, F + 3.0, TI())
for a, b in IN:
    floor(m, HX, a, PX0, b); ceil(m, HX, a, PX0, b, F + 2.5); wall(m, (HX, b), (PX0, b), F, F + 2.5, TI(), z=F); wall(m, (PX0, a), (HX, a), F, F + 2.5, TI(), z=F); wall(m, (HX, b), (HX, a), F + 2.5, TOP, TI(), z=F); wall(m, (PX0, a), (PX0, b), F + 2.5, F + 3, TI(), z=F); psign(m, TRN, HX, (a + b) / 2, (-1, 0), 1.9, F + 2.58, F + 2.85)
    c = (a + b) / 2; psign(m, OUT, PX0 + .42, c, (1, 0), 1.7, F + 2.36, F + 2.60, d=.02, two=True); [m.box(BT(), PX0 + .41, c + o_ - .012, F + 2.63, PX0 + .43, c + o_ + .012, F + 3.15, DARK, DARK, DARK, skip='td') for o_ in (-.6, .6)]
for a, b in ((X1 - .02, X1), ): sign(m, OUT, (X1 + .042, -1.1), (X1 + .042, 1.1), F + 2.45, F + 2.8); m.box(BT(), X1 - .02, -1.14, F + 2.42, X1 + .02, 1.14, F + 2.83, BLUE, BLUE, BLUE); sign(m, gl(0, 472, 511, 575), (X1 - .042, 1.02), (X1 - .042, -1.02), F + 2.43, F + 2.82)
wall(m, (X1, -O), (X1, O), F + 2.9, TOP, TI(), z=F)
solid(X1 - .4, -HY - .4, X1, -O, -9, -2); solid(X1 - .4, O, X1, HY + .4, -9, -2); solid(X1, HY, PX0, HY + .4, -9, -2); solid(X1, -HY - .4, PX0, -HY, -9, -2); [solid(HX, a, PX0, b, -9, -2) for a, b in zip([-HY - .4, *ys[1:-1], ][::2], [*ys[1:-1], HY + .4][::2])]; solid(X1, -HY, HX, HY, TOP, -.5); [solid(HX, a, PX0, b, F + 2.5, -.5) for a, b in IN]
GX = 15.2                                                    # the gates
for y in (-3.0, -1.8, -.6, .6, 1.8, 3.0): m.box(BT(), GX - .8, y - .125, F, GX + .8, y + .125, F + 1.0, cell(1), cell(1, .1, 0, .3, 1), STEEL, skip='d', cut=.9); solid(GX - .8, y - .125, GX + .8, y + .125, F, F + 1.02)
for y0, y1_ in ((-HY, -3.1), (3.1, HY)): m.box(BT(), GX - .04, y0, F, GX + .04, y1_, F + 1.1, STEEL, BLUE, STEEL, skip='d', cut=1.); solid(GX - .06, y0, GX + .06, y1_, F, F + 1.12)
for i in range(3): y = 2.35 + i * 1.12; m.quad(T('tube_tickets'), (X1 + .5, y, F + .1), (X1 + .5, y + 1.0, F + .1), (X1 + .5, y + 1.0, F + 2.0), (X1 + .5, y, F + 2.0), (0, 0, 1, 1), .7); m.box(BT(), X1, y - .06, F, X1 + .49, y + 1.06, F + 2.15, DARK, DARK, DARK, skip='ld', cut=.8)
solid(X1, 2.28, X1 + .52, 5.7, F, F + 2.15)
def bill(m, i, x, y, ax, n, h=1.5, z=F + .78):
    """a framed picture on a wall. ax 'x': the wall runs along x; n = +1 / -1, the way it faces; i 0-7 a poster, 'map', 'help', or 'b0'-'b3' a big one"""
    nn = (0, n) if ax == 'x' else (n, 0)
    if i == 'map': framed(m, MP(), WHOLE, x, y, nn, h, h, z)
    elif i == 'help': framed(m, BT(), cell(14), x, y, nn, 1.0, 1.0, z + .3, bar=BLUE)
    elif isinstance(i, str): framed(m, CD(), BIG(int(i[1])), x, y, nn, h * 2, h, z, b=.07)
    else: framed(m, AD(), POST(i), x, y, nn, h * 8 / 15, h, z)
bill(m, 'map', X1, -3.6, 'y', 1, 1.45, F + .85); bill(m, 'map', HX, 0, 'y', -1, 1.7, F + .72); [bill(m, i, x, HY, 'x', -1) for i, x in ((3, 13.0), (1, 14.1), (0, 16.8), (4, 18.0), (2, 19.2), (7, 20.4))]; [bill(m, i, x, -HY, 'x', 1) for i, x in ((6, 13.0), (5, 14.1), ('help', 16.8), (7, 18.2), (1, 19.4), (3, 20.6))]
for x in (12.6, 15.6, 18.6, 21.2):
    for y in (-3.6, 0, 3.6): m.quad(GL(), (x - .6, y + .14, TOP - .05), (x + .6, y + .14, TOP - .05), (x + .6, y - .14, TOP - .05), (x - .6, y - .14, TOP - .05), LITE); m.box(BT(), x - .62, y - .16, TOP - .049, x + .62, y + .16, TOP, GREY, GREY, GREY, skip='td')
    lamp(x, 0, TOP - .55, 62)
# ------------------------------------------------------------------ platform and track
p = Mesh('platform'); floor(p, PX0, -PL, PX1 - 1.0, PL)
for i in range(24): y = -PL + i * 3; p.quad(ED(), (PX1 - 1, y + 3, F), (PX1 - 1, y, F), (PX1, y, F), (PX1, y + 3, F), (0, 1, 1, 0), 1.5)
ARC = [(PX0, F + 2.3)] + [(27.3 - 4.3 * math.cos(math.pi * i / 12), F + 2.3 + 1.75 * math.sin(math.pi * i / 12)) for i in range(1, 12)] + [(FAR, F + 2.3)]
for y in range(-36, 36, 4):
    for i, ((a, za), (b, zb)) in enumerate(zip(ARC, ARC[1:])): p.quad(BT(), (a, y, za), (b, y, zb), (b, y + 4, zb), (a, y + 4, za), cell(10, .03, .03, .97, .97)) if 0 else p.quad(BT(), (a, y + 4, za), (b, y + 4, zb), (b, y, zb), (a, y, za), CREAM if i % 4 != 1 else cell(12), 2.2)
gaps = [-PL, *[v for q in IN for v in q], PL]
for a, b in zip(gaps[::2], gaps[1::2]):
    n = max(1, round((b - a) / 3)); [wall(p, (PX0, a + (b - a) * i / n), (PX0, a + (b - a) * (i + 1) / n), F, F + 2.3, TI(), z=F) for i in range(n) if not (abs(a) < HY and abs(b) <= HY and 0)]
for i in range(24): y = -PL + i * 3; wall(p, (FAR, y + 3), (FAR, y), F - .4, F + 2.6, TI()); p.quad(BL_(), (PX1 - .5, y, TR), (FAR, y, TR), (FAR, y + 3, TR), (PX1 - .5, y + 3, TR), (0, 0, 1.6, 1.2), 1.6); wall(p, (FAR, y + 3), (FAR, y), TR, F - .4, RG(), 10, 6); p.quad(BT(), (PX1, y, F - .22), (PX1, y, F), (PX1, y + 3, F), (PX1, y + 3, F - .22), GREY) if 0 else p.quad(BT(), (PX1, y, F - .5), (PX1, y + 3, F - .5), (PX1, y + 3, F), (PX1, y, F), GREY, 1.5); p.quad(BT(), (PX1 - .45, y, TR), (PX1 - .45, y + 3, TR), (PX1 - .45, y + 3, F - .5), (PX1 - .45, y, F - .5), BLK)
for x in (TX - .72, TX + .72): p.box(BT(), x - .04, -PL, TR, x + .04, PL, TR + .16, STEEL, STEEL, STEEL, skip='dfb')
for x in (TX, FAR - .35): p.box(BT(), x - .04, -PL, TR + .06, x + .04, PL, TR + .22, GREY, GREY, GREY, skip='dfb')
for y in (-PL, PL):                                           # the ends, with the tunnel mouth cut out
    d = 1 if y < 0 else -1; R_ = 1.95; zc = TR + 1.62
    A = [(TX + R_ * math.cos(math.pi * (1.2 - 1.4 * i / 14)), zc + R_ * math.sin(math.pi * (1.2 - 1.4 * i / 14))) for i in range(15)]; A = [(x, max(z, TR)) for x, z in A]
    top = lambda x: next((za + (zb - za) * (x - a) / (b - a) for (a, za), (b, zb) in zip(ARC, ARC[1:]) if a <= x <= b), F + 2.3)
    for (a, za), (b, zb) in zip(A, A[1:]):
        if b - a > .01: q = [(a, y, za), (b, y, zb), (b, y, top(b)), (a, y, top(a))]; q = q if d < 0 else q[::-1]; p.poly(BT(), q, [(DARK[0], DARK[1]), (DARK[2], DARK[1]), (DARK[2], DARK[3]), (DARK[0], DARK[3])])
    lo = min(x for x, z in A); q = [(PX0, y, F), (lo, y, F), (lo, y, top(lo)), (PX0, y, top(PX0))]; wall(p, *(((PX0, y), (lo, y)) if d < 0 else ((lo, y), (PX0, y))), F, F + 2.3, TI(), z=F); q = [(x, y, z) for x, z in [(PX0, F + 2.3)] + [(x, F + 2.3) for x in (lo,)] + [(lo, top(lo))] + [v for v in ARC[::-1] if PX0 < v[0] < lo]]; p.poly(BT(), q if d < 0 else q[::-1], [(CREAM[0], CREAM[1])] * len(q))
    hi = max(x for x, z in A); q = [(hi, y, TR), (FAR, y, TR), (FAR, y, F + 2.3), (hi, y, top(hi))]; p.poly(BT(), q if d < 0 else q[::-1], [(DARK[0], DARK[1]), (DARK[2], DARK[1]), (DARK[2], DARK[3]), (DARK[0], DARK[3])]); q = [(PX1 - .5, y, TR), (lo if lo > PX1 else PX1, y, TR), (lo if lo > PX1 else PX1, y, F), (PX1 - .5, y, F)]; p.poly(BT(), q if d < 0 else q[::-1], [(DARK[0], DARK[1])] * 4)
for i in range(9):
    y = -32 + i * 8; bill(p, f'b{i % 4}', FAR, y, 'y', -1, 1.55, F + .12)                      # across the track: big ones, with pairs between
    if i < 8: [bill(p, (i * 3 + j_ * 5) % 8, FAR, y + 4 + o_, 'y', -1, 1.45, F + .16) for j_, o_ in enumerate((-.6, .6))]
for i, y in enumerate((-34, -25.6, -24.4, -23.2, -16.6, -15.4, -14.2, 7.2, 14.2, 15.4, 16.6, 23.2, 24.4, 25.6, 34)): bill(p, (3, 0, 5, 7, 6, 2, 4, 1, 7, 0, 3, 4, 6, 1, 5)[i], PX0, y, 'y', 1, 1.42, F + .74)
bill(p, 'help', PX0, -7.2, 'y', 1)
for y in (-26.5, -12.5, 12.5, 26.5):                          # benches
    p.box(BT(), PX0 + .12, y - .9, F + .42, PX0 + .58, y + .9, F + .47, cell(15, 0, 0, 1, .2), cell(15, 0, 0, .3, .2), cell(15), cut=.9); [p.box(BT(), PX0 + .2, y + o - .03, F, PX0 + .5, y + o + .03, F + .42, DARK, DARK, DARK, skip='td') for o in (-.7, .7)]; solid(PX0, y - .9, PX0 + .6, y + .9, F, F + .48)
for y in (-18, 18): x = 25.4; p.quad(GL(), (x, y - .0, F + 2.45), (x, y, F + 2.45), (x, y, F + 2.9), (x, y, F + 2.9), BOARD) if 0 else [p.quad(GL(), (x - e * .85, y + e * .06, F + 2.42), (x + e * .85, y + e * .06, F + 2.42), (x + e * .85, y + e * .06, F + 2.86), (x - e * .85, y + e * .06, F + 2.86), BOARD) for e in (-1,)] + [p.quad(GL(), (x + .85, y + .06, F + 2.42), (x - .85, y + .06, F + 2.42), (x - .85, y + .06, F + 2.86), (x + .85, y + .06, F + 2.86), BOARD), p.quad(GL(), (x - .85, y - .06, F + 2.42), (x + .85, y - .06, F + 2.42), (x + .85, y - .06, F + 2.86), (x - .85, y - .06, F + 2.86), BOARD)]; p.box(BT(), x - .88, y - .055, F + 2.39, x + .88, y + .055, F + 2.89, BLK, BLK, BLK); [p.box(BT(), x + o - .015, y - .015, F + 2.89, x + o + .015, y + .015, F + 3.9, DARK, DARK, DARK, skip='td') for o in (-.6, .6)]
for y in range(-33, 34, 6):
    for x in (25.0,): p.box(BT(), x - .11, y - 1.5, F + 3.28, x + .11, y + 1.5, F + 3.36, GREY, GREY, GREY, skip='d'); p.quad(GL(), (x - .1, y + 1.5, F + 3.279), (x + .1, y + 1.5, F + 3.279), (x + .1, y - 1.5, F + 3.279), (x - .1, y - 1.5, F + 3.279), LITE); [p.box(BT(), x - .012, y + o, F + 3.36, x + .012, y + o + .024, F + 3.95, DARK, DARK, DARK, skip='td') for o in (-1.2, 1.2)]
    lamp(25.3, y, F + 2.95, 70)
solid(PX0 - .5, -PL, PX0, -HY - .4, -9, -1); solid(PX0 - .5, HY + .4, PX0, PL, -9, -1); solid(FAR, -PL, FAR + .5, PL, -9, -1); solid(PX0, -PL - .5, PX1 - .1, -PL, -9, -1); solid(PX0, PL, PX1 - .1, PL + .5, -9, -1); solid(PX1 - .1, -PL - .4, FAR, -PL - .1, -9, -1); solid(PX1 - .1, PL + .1, FAR, PL + .4, -9, -1)
# ------------------------------------------------------------------ tunnel, 10 m of it (the game lays them end to end)
t = Mesh('tunnel'); R_ = 1.95; zc = TR + 1.62; n = 12; P = [(TX + R_ * math.cos(2 * math.pi * i / n + math.pi / 12), zc + R_ * math.sin(2 * math.pi * i / n + math.pi / 12)) for i in range(n)]
for i in range(n):
    a, b = P[i], P[(i + 1) % n]
    if max(a[1], b[1]) < TR: continue
    t.quad(RG(), (a[0], 0, a[1]), (a[0], 10, a[1]), (b[0], 10, b[1]), (b[0], 0, b[1]), (0, i / n, 1, (i + 1) / n), 2.5)
t.quad(BL_(), (TX - 1.6, 0, TR), (TX + 1.6, 0, TR), (TX + 1.6, 10, TR), (TX - 1.6, 10, TR), (0, 0, 1.2, 4), 2.5)
for x in (TX - .72, TX + .72): t.box(BT(), x - .04, 0, TR, x + .04, 10, TR + .16, STEEL, STEEL, STEEL, skip='dfb')
xw = TX + 1.72; t.box(GL(), xw - .1, 4.8, zc + .75, xw, 5.2, zc + .9, WARM, WARM, WARM); lamp(xw - .4, 5, zc + .8, 9, (1, .72, .36), False)
# ------------------------------------------------------------------ one carriage, 0 = its middle at floor level; doors on both sides, the platform side opens
c = Mesh('car'); g = Mesh('car_glass'); HW, HL = 1.36, 7.6; CT = 2.2; DO = (-4.9, 0, 4.9); GLS = mat('glass_tube', 'glow_loop'); carT = lambda: T('tube_car'); V = lambda z: (z + .35) / 2.75; U_ = lambda y: (y + HL) / (2 * HL)
segs = [(-HL, -5.65), (-4.15, -.75), (.75, 4.15), (5.65, HL)]
for sd in (-1, 1):
    X, XI = sd * HW, sd * (HW - .09)
    def side(y0, y1, z0, z1, x, tex, r, inner=False, cut=0):
        q = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]; u = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
        if (sd > 0) == inner: q = [q[1], q[0], q[3], q[2]]; u = u if inner else [u[1], u[0], u[3], u[2]]
        c.quad(tex, *q, (u[0][0], u[0][1], u[1][0], u[2][1]), cut)
    for a, b in segs:
        w0, w1 = a + (.35 if a > -HL else .7), b - (.35 if b < HL else .7)
        for y0, y1, z0, z1 in ((a, b, -.35, .92), (a, b, 1.88, 2.12), (a, w0, .92, 1.88), (w1, b, .92, 1.88)):
            side(y0, y1, z0, z1, X, carT(), (U_(y0) if sd > 0 else 1 - U_(y0), V(z0), U_(y1) if sd > 0 else 1 - U_(y1), V(z1)))
            if z0 >= .9: side(y0, y1, z0, z1, XI, BT(), cell(10, .05, .05, .95, .95) if y1 - y0 < 1 else CREAM, True, 1.)
        side(a, b, 0, .92, XI, BT(), CREAM, True, 1.); side(a, b, 1.88, CT, XI, BT(), CREAM, True, 1.)
        c.box(BT(), min(X, XI), w0, .90, max(X, XI), w1, .92, DARK, DARK, DARK); c.box(BT(), min(X, XI), w0, 1.88, max(X, XI), w1, 1.90, DARK, DARK, DARK); [c.box(BT(), min(X, XI), y, .92, max(X, XI), y + .02, 1.88, DARK, DARK, DARK) for y in (w0, w1 - .02)]
        gx = sd * (HW - .045); q = [(gx, w0, .92), (gx, w1, .92), (gx, w1, 1.88), (gx, w0, 1.88)]; g.quad(GLS, *q, gl(20, 760, 200, 860) if 0 else BLK, 0) if 0 else None
        nc = int((b - a - .06) / 1.08); gp = (b - a - nc * 1.04) / (nc + 1); side(a + .02, b - .02, 1.895, 2.185, sd * (HW - .095), BT(), DARK, True, 1.); [side(a + gp + i * (1.04 + gp), a + gp + i * (1.04 + gp) + 1.04, 1.91, 2.17, sd * (HW - .10), CD(), CARD(i + int(a * 2) + (sd > 0) * 3), True) for i in range(nc)]          # advert cards, 4 : 1, in a dark rail
        # seats along the wall
        s0, s1 = a + (.12 if a > -HL else .06), b - (.12 if b < HL else .06); xa, xb = sorted((XI, sd * (HW - .60))); rep = (s1 - s0) / 1.2
        n_ = max(1, round((s1 - s0) / .62))
        for i in range(n_): y0, y1 = s0 + (s1 - s0) * i / n_ + .02, s0 + (s1 - s0) * (i + 1) / n_ - .02; c.box(BT(), xa, y0, .30, xb, y1, .46, cell(9, 0, 0, 1, .3), cell(9, 0, 0, .9, .3), cell(9), skip='d', cut=.7); xc, xd = sorted((XI, sd * (HW - .20))); c.box(BT(), xc, y0, .46, xd, y1, .90, cell(9, 0, 0, .2, 1), cell(9), cell(9, 0, 0, .2, 1), skip='d', cut=.7)
        c.box(BT(), xa, s0, 0, xb, s1, .30, GREY, GREY, GREY, skip='td')
        for y in (s0 - .05 if a > -HL else None, s1 + .02 if b < HL else None):                     # draught screens with a yellow pole
            if y is None: continue
            c.box(BT(), xa, y, 0, xb, y + .03, 1.25, CREAM, CREAM, STEEL, skip='d', cut=.7); xp = sd * (HW - .62); c.box(BT(), xp - .017, y - .002, 0, xp + .017, y + .032, CT, YEL, YEL, YEL, skip='td')
    for d_ in DO:                                             # over the doors
        side(d_ - .75, d_ + .75, 2.0, 2.12, X, carT(), (U_(d_ - .75), V(2.0), U_(d_ + .75), V(2.12))); side(d_ - .75, d_ + .75, 2.0, CT, XI, BT(), CREAM, True); side(d_ - .75, d_ + .75, -.35, 0, X, carT(), (U_(d_ - .75), V(-.35), U_(d_ + .75), V(0))); [c.box(BT(), min(X, XI), d_ + o - .01, 0, max(X, XI), d_ + o + .01, 2.0, DARK, DARK, DARK, skip='td') for o in (-.75, .75)]; c.box(BT(), min(X, XI), d_ - .75, 1.99, max(X, XI), d_ + .75, 2.0, DARK, DARK, DARK)
        c.box(BT(), min(X, XI), d_ - .75, -.02, max(X, XI), d_ + .75, .003, YEL, YEL, YEL, skip='lr')
    # roof shoulder
    c.quad(BT(), *([(X, -HL, 2.12), (X, HL, 2.12), (sd * .85, HL, 2.42), (sd * .85, -HL, 2.42)] if sd > 0 else [(X, HL, 2.12), (X, -HL, 2.12), (sd * .85, -HL, 2.42), (sd * .85, HL, 2.42)]), GREY, 3)
    c.quad(GL(), *([(sd * .62, HL - .2, CT - .012), (sd * .78, HL - .2, CT - .012), (sd * .78, -HL + .2, CT - .012), (sd * .62, -HL + .2, CT - .012)] if sd > 0 else [(sd * .78, HL - .2, CT - .012), (sd * .62, HL - .2, CT - .012), (sd * .62, -HL + .2, CT - .012), (sd * .78, -HL + .2, CT - .012)]), LITE, 2.); xp = sd * .52; c.box(BT(), xp - .015, -HL + .3, 1.96, xp + .015, HL - .3, 1.99, YEL, YEL, YEL)
c.quad(BT(), (-.85, -HL, 2.42), (.85, -HL, 2.42), (.85, HL, 2.42), (-.85, HL, 2.42), GREY, 3); c.quad(BT(), (-HW, HL, -.35), (HW, HL, -.35), (HW, -HL, -.35), (-HW, -HL, -.35), BLK)
for i in range(8): y = -HL + i * 1.9; c.quad(BT(), (-HW + .06, y, 0), (HW - .06, y, 0), (HW - .06, y + 1.9, 0), (-HW + .06, y + 1.9, 0), cell(11), 1.); c.quad(BT(), (-HW + .09, y + 1.9, CT), (HW - .09, y + 1.9, CT), (HW - .09, y, CT), (-HW + .09, y, CT), cell(12) if i % 3 == 1 else CREAM, 1.2)
for y in (-4.9, 0, 4.9, -2.45, 2.45): c.box(BT(), -.018, y - .018, 0, .018, y + .018, CT, YEL, YEL, YEL, skip='td')
for e in (-1, 1):                                             # ends: a closed door with a window, dark outside
    y = e * (HL - .06); q = [(HW - .06, y, 0), (-HW + .06, y, 0), (-HW + .06, y, CT), (HW - .06, y, CT)]; c.quad(BT(), *(q if e > 0 else [q[1], q[0], q[3], q[2]]), CREAM, 1.); q = [(.4, y - e * .012, 0), (-.4, y - e * .012, 0), (-.4, y - e * .012, 1.98), (.4, y - e * .012, 1.98)]; c.quad(BT(), *(q if e > 0 else [q[1], q[0], q[3], q[2]]), cell(13)); q = [(.26, y - e * .02, .95), (-.26, y - e * .02, .95), (-.26, y - e * .02, 1.75), (.26, y - e * .02, 1.75)]; c.quad(BT(), *(q if e > 0 else [q[1], q[0], q[3], q[2]]), BLK)
    y = e * HL; q = [(-HW, y, -.35), (HW, y, -.35), (HW, y, 2.12), (-HW, y, 2.12)]; c.quad(BT(), *(q if e < 0 else [q[1], q[0], q[3], q[2]]), DARK); q = [(-HW, y, 2.12), (HW, y, 2.12), (.85, y, 2.42), (-.85, y, 2.42)]; q = q if e < 0 else q[::-1]; c.poly(BT(), q, [(DARK[0], DARK[1])] * 4)
for y in (-6, -3, 0, 3, 6): lamp(0, y, 1.7, 11, game=False)
c.box(BT(), -1.1, -6.8, -.85, 1.1, -4.6, -.36, BLK, BLK, BLK); c.box(BT(), -1.1, 4.6, -.85, 1.1, 6.8, -.36, BLK, BLK, BLK)
cab = Mesh('cab'); cab.box(T('tube_cab'), -HW, -.55, -.35, HW, 0, 2.12, (0, 0, 1, .9), (0, 0, .02, .9), (0, .9, .1, 1), skip='bt'); cab.quad(BT(), (-HW, -.55, 2.12), (HW, -.55, 2.12), (.85, 0, 2.42), (-.85, 0, 2.42), RED); [cab.quad(GL(), (x - .14, -.556, .03), (x + .14, -.556, .03), (x + .14, -.556, .30), (x - .14, -.556, .30), LITE) for x in (-.93, .93)]
def leaf(nm, u0, u1, y0, y1):
    d = Mesh(nm); x = -HW + .03; W0, W1 = y0 + .14, y1 - .14
    for a, b, z0, z1 in ((y0, y1, 0, .95), (y0, y1, 1.75, 2.0), (y0, W0, .95, 1.75), (W1, y1, .95, 1.75)):
        rr = lambda y, z: (U_(y - 4.9 + 4.9) if 0 else U_(y), V(z)); d.quad(carT(), (x - .02, b, z0), (x - .02, a, z0), (x - .02, a, z1), (x - .02, b, z1), (*rr(b, z0), *rr(a, z1))); d.quad(BT(), (x + .02, a, z0), (x + .02, b, z0), (x + .02, b, z1), (x + .02, a, z1), cell(13, (a - y0) / .75, z0 / 2, (b - y0) / .75, z1 / 2))
    d.box(BT(), x - .02, y0 if y0 >= 0 else y1 - .01, 0, x + .02, y0 + .01 if y0 >= 0 else y1, 2.0, BLK, BLK, BLK, skip='td'); return d
dl, dr = leaf('door_l', 0, .5, -.75, 0), leaf('door_r', .5, 1, 0, .75)
# ------------------------------------------------------------------ station names: one set of signs for each stop
KEYS = ['BNK', 'CST', 'MON', 'LBG', 'BMY', 'TWH', 'ALE', 'ALD']; names = []
for i, key in enumerate(KEYS[:1]):                            # the game letters it for whichever stop it is
    q = Mesh('name_' + key); [psign(q, NAME(0), FAR, y, (-1, 0), 4.2, F + 1.88, F + 2.17) for y in range(-28, 29, 8)]
    [psign(q, NAME(0), PX0, y, (1, 0), 3.7, F + 1.87, F + 2.13) for y in (-30, -20, -11, 11, 20, 30)]; psign(q, NAME(0), X1, -3.6, (1, 0), 3.4, F + 2.50, F + 2.74); names.append(q)
    k2 = Mesh('kname_' + key); psign(k2, NAME(0), x1, 0, (1, 0), 3.4, 1.58, 1.82); psign(k2, NAME(0), -.26, 0, (-1, 0), 3.7, 2.08, 2.34, d=.04); names.append(k2)
# ------------------------------------------------------------------ light it, one part at a time so none shades another
STILL = [k.build(), s.build(), m.build(), p.build()]; tun = t.build(); car = [c.build(), dl.build(), dr.build()]; cb = cab.build(); nm = [q.build() for q in names]
def tone(o, v=(.8, .75, .62, 1)): a = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); [setattr(d, 'color', v) for d in a.data]
LS = [o for o in bpy.data.objects if o.type == 'LIGHT']; carL = [o for o in LS if abs(o.location.x) < .01 and abs(o.location.z - 1.7) < .01]; tunL = [o for o in LS if abs(o.data.energy - 9) < .01]
def only(show, lights):
    for o in bpy.data.objects: o.hide_render = not (o in show or o in lights)
if QUICK: [tone(o) for o in STILL + [tun] + car]
else:
    only([tun], tunL); bake([tun], 48); only(car, carL); bake(car, 48); only(STILL, [o for o in LS if o not in carL and o not in tunL]); bake(STILL, 48)
tone(cb, (.5, .47, .4, 1)); [tone(o) for o in nm]
for o in bpy.data.objects: o.hide_render = False
root = os.path.normpath(HERE + '/../..'); export(STILL + [tun] + car + [cb] + nm, root + '/assets/london/tube.glb')
J = dict(F=F, TR=TR, X0=X0, X1=X1, HX=HX, HY=HY, PX0=PX0, PX1=PX1, PL=PL, TX=TX, FAR=FAR, W=W_, IN=IN, HW=HW, HL=HL, doors=DO, segs=segs, solids=SOL, lights=LIT, keys=KEYS)
open(root + '/js/data/tube.js', 'w').write('// written by tools/blender/build_tube.py: metres from the top step, x down the stairs, y along the platform\nexport default ' + json.dumps(J, separators=(',', ':')) + ';\n'); print('TUBE', len(SOL), 'solids', len(LIT), 'lights')
