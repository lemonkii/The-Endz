"""The double-decker (part 'bus', same size and wheels as before) and the bus stop (parts of props). Nose at -Y, nearside at +X. blender -b --factory-startup --python build_bus.py"""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from bl import *; reset(); random.seed(3)
B = mat('bus_bits', 'bus_bits'); G = mat('glow_busbits', 'glow_busbits', emit=True); e = .003
def cell(i, a=0, b=0, c=1, d=1, w=1): return ((i % 4 + a * w) / 4 + e, 1 - (i // 4 + 1 - b) / 4 + e, (i % 4 + c * w) / 4 - e, 1 - (i // 4 + 1 - d) / 4 - e)
pt = lambda k: cell(15, k % 4 / 4 + .03, 1 - (k // 4 + 1) / 4 + .03, k % 4 / 4 + .22, 1 - k // 4 / 4 - .03); YEL, CHR, SK1, SK2, NAVY, OLIVE, MAROON, BLK = [pt(k) for k in range(8)]; CLOTH = [pt(k) for k in (4, 5, 6, 8, 9, 10, 13, 14)]; SKIN = [SK1, SK2, pt(11)]; HAIR = [BLK, pt(12), pt(3), pt(8)]
gl = lambda x0, y0, x1, y1: (x0 / 512 + .001, 1 - y1 / 512 + .001, x1 / 512 - .001, 1 - y0 / 512 - .001); BLIND, NUM, HEAD, TAIL, AMB, STRIP, RAIN, TEA = gl(0, 0, 512, 96), gl(0, 96, 256, 160), gl(322, 98, 381, 157), gl(386, 98, 446, 158), gl(450, 98, 510, 158), gl(260, 164, 508, 220), gl(0, 224, 192, 512), gl(192, 224, 384, 512)
W, L, ZT = 1.25, 9.6, 4.02; YF, YR = -L / 2, L / 2; CF = .20; WY = (-2.9, 2.2); m = Mesh('bus')
def red(y, z): return ((y + 4.8) / 9.6 * .5 * .98 + .004, .75 + .004 + min(1, max(0, (z - .25) / 3.9)) * .24)
def side(s, y0, y1, z0, z1, uv=None):
    q = [(s * W, y0, z0), (s * W, y1, z0), (s * W, y1, z1), (s * W, y0, z1)]; u = uv or [red(y0, z0), red(y1, z0), red(y1, z1), red(y0, z1)]; q, u = (q, u) if s > 0 else (q[::-1], u[::-1]); m.poly(B, q, u)
LO, UP = (1.36, 2.04), (2.94, 3.60)
def bays(y0, y1, n, gap=.09): w = (y1 - y0) / n; return [(y0 + i * w + gap / 2, y0 + (i + 1) * w - gap / 2) for i in range(n)]
for s in (1, -1):
    y0, y1 = YF + CF, YR - CF; open_ = s > 0; end = 3.42 if open_ else y1                # nearside: the back platform is open to the street
    ys = sorted({y0, end, *[c + d * .56 for c in WY for d in (-1, -.92, -.78, -.55, -.28, 0, .28, .55, .78, .92, 1)]})
    f = lambda y: next((.48 + math.sqrt(max(0, .56 ** 2 - (y - c) ** 2)) for c in WY if abs(y - c) < .5601), .30)
    for a, b in zip(ys, ys[1:]):
        za, zb = f(a + 1e-5), f(b - 1e-5); inb = any(abs((a + b) / 2 - c) < .56 for c in WY); za, zb = (max(.30, za), max(.30, zb)) if inb else (.30, .30); q = [(s * W, a, za), (s * W, b, zb), (s * W, b, LO[0]), (s * W, a, LO[0])]; u = [red(a, za), red(b, zb), red(b, LO[0]), red(a, LO[0])]; m.poly(B, q if s > 0 else q[::-1], u if s > 0 else u[::-1])
        if inb: q = [(s * W, a, za), (s * (W - .42), a, za), (s * (W - .42), b, zb), (s * W, b, zb)]; m.poly(B, q if s > 0 else q[::-1], [(BLK[0], BLK[1])] * 4)
    for c in WY: q = [(s * (W - .42), c + .58 * math.cos(math.pi * i / 8), max(.30, .48 + .58 * math.sin(math.pi * i / 8)) if 0 < i < 8 else .30) for i in range(9)]; m.poly(B, q if s < 0 else q[::-1], [(BLK[0], BLK[1])] * 9); m.poly(B, q if s > 0 else q[::-1], [(BLK[0], BLK[1])] * 9)
    lw, uw = bays(-4.35, 3.36, 7) if open_ else bays(-4.35, 4.45, 8), bays(-4.5, 4.5, 8)
    for wins, z0, z1, a, b in ((lw, *LO, y0, end), (uw, *UP, y0, y1)):
        e_ = [a, *[v for w in wins for v in w], b]; [side(s, p, q, z0, z1) for p, q in zip(e_[::2], e_[1::2]) if q - p > .004]
        for p, q in wins:                                    # rubber round each pane, and the sliding top light
            for y, z, w_, h_ in ((p, z0, q - p, .025), (p, z1 - .025, q - p, .025), (p, z0 + (z1 - z0) * .70, q - p, .03)): m.box(B, min(s * W, s * (W + .012)) - (.012 if s > 0 else 0), y, z, max(s * W, s * (W + .012)), y + w_, z + h_, BLK if h_ < .03 else CHR, BLK, BLK)
            [m.box(B, min(s * W, s * (W + .012)), y, z0, max(s * W, s * (W + .012)), y + .022, z1, BLK, BLK, BLK, skip='td') for y in (p, q - .022)]
    side(s, y0, y1, LO[1], UP[0]); side(s, y0, y1, UP[1], ZT)
    for z, h in ((2.09, .055), (2.86, .045), (1.24, .05)): m.box(B, min(s * W, s * (W + .014)), y0, z, max(s * W, s * (W + .014)), y1 if z > 2 else end, z + h, cell(2, 0, .4, 1, .6), cell(2, 0, .4, 1, .6), cell(2, 0, .4, 1, .6))
    for a, b, i in ((-3.9, -.2, 4 if s > 0 else 6), (.3, 4.0, 6 if s > 0 else 4)): q = [(s * (W + .011), a, 2.19), (s * (W + .011), b, 2.19), (s * (W + .011), b, 2.82), (s * (W + .011), a, 2.82)]; r = ((i % 4) / 4 + e, 1 - (i // 4 + .5) / 4 + e, (i % 4 + 2) / 4 - e, 1 - (i // 4) / 4 - e); m.quad(B, *(q if s > 0 else [q[1], q[0], q[3], q[2]]), r)
    # roof shoulder
    q = [(s * W, y0, ZT), (s * W, y1, ZT), (s * .98, y1 - .1, 4.26), (s * .98, y0 + .1, 4.26)]; m.poly(B, q if s > 0 else q[::-1], [red(y0, 3.7), red(y1, 3.7), red(y1, 4.1), red(y0, 4.1)] if s > 0 else [red(y0, 3.7), red(y1, 3.7), red(y1, 4.1), red(y0, 4.1)][::-1])
m.quad(B, (-.98, YF + CF + .1, 4.26), (.98, YF + CF + .1, 4.26), (.98, YR - CF - .1, 4.26), (-.98, YR - CF - .1, 4.26), cell(2, 0, 0, 1, 1), 2.5)
# ---- the two ends, with chamfered corners
def end(y, d, holes, z0=.30):
    """d -1 = front. holes: x0 x1 z0 z1"""
    X = W - CF; xs = sorted({-X, X, *[v for h in holes for v in h[:2]]}); zs = sorted({z0, ZT, *[v for h in holes for v in h[2:]]})
    for a, b in zip(xs, xs[1:]):
        for c, t in zip(zs, zs[1:]):
            if any(h[0] <= (a + b) / 2 <= h[1] and h[2] <= (c + t) / 2 <= h[3] for h in holes): continue
            p = [(a, y, c), (b, y, c), (b, y, t), (a, y, t)]; u = [red(a * 2, c), red(b * 2, c), red(b * 2, t), red(a * 2, t)]; m.poly(B, p if d < 0 else p[::-1], u if d < 0 else u[::-1])
    for s in (1, -1):
        a, b = (s * X, y), (s * W, y - d * CF); fl = (s > 0) == (d < 0)
        for c, t in ((z0, LO[0]), (LO[1], UP[0]), (UP[1], ZT)) if d < 0 else ((z0, ZT),): p = [(*a, c), (*b, c), (*b, t), (*a, t)]; u = [red(0, c), red(.3, c), red(.3, t), red(0, t)]; m.poly(B, p if fl else p[::-1], u if fl else u[::-1])
        p = [(s * W, y - d * CF, ZT), (s * X, y, ZT), (s * .98, y - d * (CF + .1), 4.26)]; m.poly(B, p if fl is False else p[::-1], [red(0, 3.8)] * 3)
    p = [(-X, y, ZT), (X, y, ZT), (.98, y - d * (CF + .1), 4.26), (-.98, y - d * (CF + .1), 4.26)]; m.poly(B, p if d < 0 else p[::-1], [red(-1, 3.7), red(1, 3.7), red(1, 4.1), red(-1, 4.1)])
    for h in holes:
        for x0, x1, a, b in ((h[0], h[1], h[2], h[2] + .025), (h[0], h[1], h[3] - .025, h[3]), (h[0], h[0] + .025, h[2], h[3]), (h[1] - .025, h[1], h[2], h[3])): m.box(B, x0, min(y, y + d * .012), a, x1, max(y, y + d * .012), b, BLK, BLK, BLK, back=BLK)
end(YF, -1, [(-1.0, -.03, 1.30, 2.10), (.03, 1.0, 1.30, 2.10), (-1.0, -.03, *UP), (.03, 1.0, *UP)]); end(YR, 1, [(-.95, .95, *UP), (-.95, .2, *LO)])
y = YF - .012; m.quad(G, (-.86, y, 2.24), (.86, y, 2.24), (.86, y, 2.66), (-.86, y, 2.66), BLIND); [m.box(B, -.90, YF - .03, z, .90, YF, z + .04, BLK, BLK, BLK) for z in (2.20, 2.66)]; m.quad(B, (-.52, y, .40), (.52, y, .40), (.52, y, 1.20), (-.52, y, 1.20), cell(11))
for s in (1, -1): x = s * .80; m.box(B, x - .16, YF - .025, .60, x + .16, YF, .94, CHR, CHR, CHR, skip='b'); m.quad(G, (x - .13, YF - .03, .63), (x + .13, YF - .03, .63), (x + .13, YF - .03, .91), (x - .13, YF - .03, .91), HEAD); m.quad(G, (x - .06, y, 1.0), (x + .06, y, 1.0), (x + .06, y, 1.1), (x - .06, y, 1.1), AMB); m.box(B, s * 1.12 - .05, YF - .16, 1.70, s * 1.12 + .13 * s + .05, YF - .10, 2.02, BLK, BLK, BLK)
m.box(B, -W + .1, YF - .06, .30, W - .1, YF, .42, CHR, CHR, CHR, skip='b'); y = YR + .012; m.quad(G, (.62, y, 2.3), (-.02, y, 2.3), (-.02, y, 2.62), (.62, y, 2.62), NUM)
for x in (-.98, .86): m.quad(G, (x + .12, y, .72), (x, y, .72), (x, y, .92), (x + .12, y, .92), TAIL); m.quad(G, (x + .12, y, .94), (x, y, .94), (x, y, 1.04), (x + .12, y, 1.04), AMB)
m.quad(B, (.30, y, .46), (-.30, y, .46), (-.30, y, .72), (.30, y, .72), cell(11, .2, .1, .8, .3)); 
# ---- inside: two decks, seats, poles, the stairs, and whoever is on tonight
fl, UD, xi = .62, 2.36, W - .05
m.quad(B, (-xi, YF + .1, fl), (xi, YF + .1, fl), (xi, 3.42, fl), (-xi, 3.42, fl), cell(9), 1.6); m.quad(B, (-xi, 3.42, .42), (xi, 3.42, .42), (xi, YR - .06, .42), (-xi, YR - .06, .42), cell(9), 1.6); m.quad(B, (xi, 3.42, .42), (-xi, 3.42, .42), (-xi, 3.42, fl), (xi, 3.42, fl), BLK) if 0 else m.quad(B, (xi, 3.42, .42), (xi, 3.42, fl), (-xi, 3.42, fl), (-xi, 3.42, .42), BLK)
m.quad(B, (-xi, YF + .1, UD), (xi, YF + .1, UD), (xi, YR - .1, UD), (-xi, YR - .1, UD), cell(9), 1.6); m.quad(B, (-xi, YR - .1, UD - .10), (xi, YR - .1, UD - .10), (xi, YF + .1, UD - .10), (-xi, YF + .1, UD - .10), cell(10), 1.6); m.quad(B, (-1.1, YR - .3, 4.18), (1.1, YR - .3, 4.18), (1.1, YF + .3, 4.18), (-1.1, YF + .3, 4.18), cell(10), 1.6)
m.quad(B, (W, YR - CF, .30), (W - .02, YR - CF, .30), (W - .02, 3.42, .30), (W, 3.42, .30), BLK); m.quad(B, (-W, 4.6, .30), (W, 4.6, .30), (W, -4.6, .30), (-W, -4.6, .30), BLK); m.box(B, W - .03, 3.42, .30, W, YR - CF, .42, YEL, YEL, YEL)
for z in (UD - .115, 4.165):
    for x in (-.62, .62):
        for i in range(5): y0 = YF + .8 + i * 1.8; m.quad(G, (x - .06, y0 + 1.1, z), (x + .06, y0 + 1.1, z), (x + .06, y0, z), (x - .06, y0, z), STRIP)
for s in (1, -1):
    for z0, z1, y1 in ((fl, LO[0], 3.42 if s > 0 else YR - .1), (UD, UP[0], YR - .1)): q = [(s * xi, YF + .15, z0), (s * xi, y1, z0), (s * xi, y1, z1), (s * xi, YF + .15, z1)]; m.quad(B, *(q[::-1] if 0 else ([q[1], q[0], q[3], q[2]] if s > 0 else q)), cell(10), 1.6)
def person(x, y, z):
    c, k, h = random.choice(CLOTH), random.choice(SKIN), random.choice(HAIR); t = random.uniform(-.02, .03); m.box(B, x - .20, y - .11, z, x + .20, y + .11, z + .46, c, c, c, skip='d'); m.box(B, x - .15, y - .09, z + .46, x + .15, y + .09, z + .52, c, c, c, skip='d'); m.box(B, x - .05, y - .05, z + .52, x + .05, y + .05, z + .58, k, k, k, skip='dt')
    n = 7; P = lambda r, a, zz: (x + r * .095 * math.cos(a), y + t + r * .112 * math.sin(a), z + zz); R = [(.62, .56), (.95, .63), (1, .72), (.92, .79), (.5, .85)]
    for (r0, z0), (r1, z1) in zip(R, R[1:]):
        for i in range(n): a0, a1 = [2 * math.pi * j / n + .2 for j in (i, i + 1)]; back = math.sin((a0 + a1) / 2) > .1 or z0 > .75; m.quad(B, P(r0, a0, z0), P(r0, a1, z0), P(r1, a1, z1), P(r1, a0, z1), h if back else k)
    m.poly(B, [P(.5, 2 * math.pi * j / n + .2, .85) for j in range(n)], [(h[0], h[1])] * n)
def seat(x, y, z, w=.42):
    m.box(B, x - w, y - .20, z + .28, x + w, y + .20, z + .42, cell(8, 0, 0, 1, .2), cell(8, 0, 0, .5, .2), cell(8, 0, 0, 1, .5), skip='d'); m.box(B, x - w, y + .16, z + .42, x + w, y + .24, z + .92, cell(8, 0, 0, 1, .6), cell(8, 0, 0, .1, .6), CHR, skip='d'); m.box(B, x - w + .1, y - .1, z, x + w - .1, y + .1, z + .28, BLK, BLK, BLK, skip='td')
for i in range(7):
    for s in (1, -1):
        y = -3.1 + i * .86
        if y < 2.6: seat(s * .74, y, fl); random.random() < .42 and person(s * (.74 + random.choice((-.18, .2))), y, fl + .42)
for i in range(9):
    for s in (1, -1):
        y = -4.0 + i * .86
        if s < 0 and y > 2.2: continue                       # the stairwell
        seat(s * .74, y, UD); random.random() < .40 and person(s * (.74 + random.choice((-.18, .2))), y, UD + .42)
for i in range(8): z = .42 + i * (UD - .42) / 8; m.box(B, -xi, 4.42 - i * .24, z, -.52, 4.70 - i * .24, z + .245, CHR, BLK, cell(9, 0, 0, .5, .3))
person(-.70, -4.02, fl + .55); m.box(B, -1.15, -4.35, fl, -.25, -4.25, 1.35, BLK, BLK, BLK); m.box(B, -xi, -3.62, fl, -.2, -3.58, 2.2, cell(10), cell(10), cell(10), skip='td') if 0 else m.box(B, -xi, -3.62, fl, -.2, -3.58, 1.45, cell(10), cell(10), CHR)
for x, y, z0, z1 in ((W - .10, 3.50, .42, UD), (W - .10, 4.40, .42, UD), (.30, 3.42, fl, UD), (-.30, 1.0, fl, UD), (.30, -1.4, fl, UD), (.30, 1.0, UD, 4.18), (.30, -2.0, UD, 4.18), (-.45, 3.3, UD, 4.18)): m.box(B, x - .02, y - .02, z0, x + .02, y + .02, z1, YEL, YEL, YEL, skip='td')
def lamp(x, y, z, p, c=(1, .82, .52)): l = bpy.data.lights.new('l', 'POINT'); l.energy = p; l.color = c; l.shadow_soft_size = .3; o = bpy.data.objects.new('l', l); o.location = (x, y, z); bpy.context.collection.objects.link(o)
[lamp(0, y, z, 17) for y in (-3.6, -1.2, 1.2, 3.8) for z in (2.05, 3.95)]; bus = m.build(); bake([bus], 48); root = os.path.normpath(HERE + '/../..')
# ---- the stop: a proper shelter. Steel frame, ribbed roof with a gutter, scratched panes in rubber, a perch bench, a lit poster case, timetable, and the flag on its own post
for o in list(bpy.data.objects):
    if o.type == 'LIGHT': bpy.data.objects.remove(o)
s = Mesh('busstop'); FR = cell(3, 0, 0, .5, 1); g_ = Mesh('busstop_glass'); PAN = mat('glass_stop', 'glass_stop', alpha=True)
for x in (-1.74, -.58, .58, 1.74): s.box(B, x - .035, .50, 0, x + .035, .57, 2.42, FR, FR, FR, skip='d'); s.box(B, x - .035, .46, 0, x + .035, .61, .03, FR, FR, FR, skip='d')
for x in (-1.74, 1.74): s.box(B, x - .03, -.60, 2.34, x + .03, .57, 2.42, FR, FR, FR)
for z in (.24, 2.30): s.box(B, -1.74, .515, z, 1.74, .555, z + .045, FR, FR, FR)
s.box(B, -1.92, -.78, 2.42, 1.92, .68, 2.50, FR, FR, cell(14), skip='d', cut=.8)
for i in range(13): x = -1.85 + i * .30; s.box(B, x, -.77, 2.50, x + .05, .67, 2.53, cell(14, 0, 0, .1, 1), cell(14, 0, 0, .1, 1), cell(14, 0, 0, .1, 1), skip='d')
s.quad(B, (-1.9, .66, 2.418), (1.9, .66, 2.418), (1.9, -.76, 2.418), (-1.9, -.76, 2.418), cell(10), .8); s.box(B, -1.95, -.84, 2.38, 1.95, -.77, 2.54, cell(0, 0, .3, 1, .6, 2), cell(0, 0, .3, .5, .6), cell(0, 0, .3, 1, .5)); s.box(G, -1.2, -.20, 2.385, 1.2, -.08, 2.415, STRIP, STRIP, STRIP, skip='t')
for a, b in ((-1.70, -.62), (-.54, .54), (.62, 1.70)): g_.quad(PAN, (a, .535, .29), (b, .535, .29), (b, .535, 2.29), (a, .535, 2.29))
g_.quad(PAN, (1.74, .50, .29), (1.74, -.10, .29), (1.74, -.10, 2.29), (1.74, .50, 2.29)); s.box(B, 1.71, -.16, 0, 1.77, -.10, 2.42, FR, FR, FR, skip='d')
s.box(B, -1.80, -.62, .28, -1.68, .46, 2.20, FR, FR, FR, cut=.8); s.box(B, -1.80, -.5, 0, -1.68, -.42, .28, FR, FR, FR); s.box(B, -1.80, .30, 0, -1.68, .38, .28, FR, FR, FR)
s.box(B, -1.10, .14, .60, 1.15, .40, .645, cell(0, 0, .5, 1, .6, 2), cell(0, 0, .5, .2, .6), cell(0, 0, .4, 1, .7, 2), cut=.8); s.box(B, -1.10, .37, .72, 1.15, .41, .80, cell(0, 0, .5, 1, .6, 2), BLK, BLK); [s.box(B, x - .03, .20, 0, x + .03, .52, .60, FR, FR, FR, skip='t') or s.box(B, x - .02, .39, .6, x + .02, .52, .78, FR, FR, FR) for x in (-.9, .95)]
s.box(B, .66, .47, 1.02, 1.62, .52, 1.92, cell(13), BLK, BLK); s.box(B, 2.29, -.55, 0, 2.36, -.48, 3.05, FR, FR, FR, skip='d'); s.box(B, 2.36, -.53, 2.28, 2.90, -.50, 3.0, cell(12), CHR, CHR, back=cell(12)); s.box(B, 2.24, -.60, 0, 2.41, -.43, .10, FR, FR, FR, skip='d'); s.box(B, 2.27, -.60, 1.25, 2.55, -.55, 1.72, cell(13), BLK, BLK, back=cell(13)); s.box(B, .2, -.05 + .25, .0, .2, .2, 0, BLK) if 0 else None
lamp(0, -.1, 2.2, 26, (1, .9, .68)); lamp(-1.3, -.1, 1.3, 5, (.8, .86, 1)); AD = mat('glow_ads', 'glow_ads', emit=True); ads = []; ac = lambda i: (i % 4 / 4 + .003, 1 - (i // 4 * 480 + 477) / 1024, (i % 4 + 1) / 4 - .003, 1 - (i // 4 * 480 + 3) / 1024)        # eight posters: the game shows one of ad_0..7 at each stop, a different one on the back
for i in range(8): q = Mesh(f'ad_{i}'); q.quad(AD, (-1.675, -.54, .38), (-1.675, .38, .38), (-1.675, .38, 2.10), (-1.675, -.54, 2.10), ac(i)); q.quad(AD, (-1.805, .38, .38), (-1.805, -.54, .38), (-1.805, -.54, 2.10), (-1.805, .38, 2.10), ac((i + 3) % 8)); o_ = q.build(); ads.append(o_); [setattr(v, 'color', (.5, .5, .5, 1)) for v in o_.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data]; o_.hide_render = True
st = [s.build(), g_.build()]; bus.hide_render = True; bake([st[0]], 48); a = st[1].data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); [setattr(d, 'color', (.25, .24, .2, 1)) for d in a.data]; bus.hide_render = False
export([bus], root + '/assets/vehicles/bus.glb'); export(st + ads, root + '/assets/london/stop.glb')
