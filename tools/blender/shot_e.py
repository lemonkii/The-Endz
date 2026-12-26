"""The estate: shots A-G of the first clip as one walkable place. Run: blender -b --factory-startup --python shot_e.py
Same axes as shot_f.py. The street runs along Y, shopfronts are the plane X = 3.36 facing -X, the garage court is behind (X > 10.4).
Bay width 7.5 m, alley 0 < Y < 7.5, eaves 10.6, ridge 12.6, all solved from the reference frames."""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import treelib; from bl import *; reset(); random.seed(4); HERE_ = os.path.dirname(os.path.abspath(__file__))
src = open(HERE_ + '/shot_f.py', encoding='utf8').read(); part = lambda a, b: src[src.index(a):src.index(b)]
FX, BX, RX, HE, HR = 3.36, 10.36, 6.86, 10.6, 12.6; objs = []
exec(part('F_, S43', '# --- shell')); XE = BX; E = FX; objs = []
T = lambda n, a=False: mat(n, n, alpha=a)
wallg, tiles, cun, ced, road, kerb, grass, red = map(T, ('wall_grey', 'roof_tiles', 'canopy_under', 'canopy_edge', 'road', 'kerb', 'grass', 'tiles_red'))
sa, sb, van = map(T, ('street_a', 'street_b', 'van')); sh = {k: T('shutter_' + k) for k in ('shop', 'grey', 'dark')}
rail, badge, mugz, tagc, treec, litter = (T(n, True) for n in ('cut_railing', 'cut_badge', 'spray_mugz', 'spray_tag', 'cut_tree', 'cut_litter')); winlit = T('glow_winlit'); redg = T('glow_red'); lampg = T('glow_lamp')
def uv(x0, y0, x1, y1, S=1024): return (x0 / S, 1 - y1 / S, x1 / S, 1 - y0 / S)          # sheet pixels (top-left origin) to a uv rect
def add(m, **k): objs.append(m.build(**k)); return objs[-1]

# --- ground: road, kerbs, pavements, yard, court, grass
m = Mesh('kit_ground_street'); Y0, Y1 = -56, 62; RZ = -.08
def g(M_, x0, y0, x1, y1, z, s, c, o=(0, 0)): m.quad(M_, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), ((x0 - o[0]) / s, (y0 - o[1]) / s, (x1 - o[0]) / s, (y1 - o[1]) / s), c)
SETT = T('cobbles'); ENDS = ((Y0, -44), (-44, 43.6), (43.6, Y1))      # cut dead straight where London's own streets take over, with a band of setts across the road at each join
for a, b in ((Y0, -44), (-43.1, 42.7), (43.6, Y1)): g(road, -7.6, a, -.15, b, RZ, 4, 1.3)
for a, b in ((-44, -43.1), (42.7, 43.6)): m.quad(SETT, (-7.6, a, RZ), (-.15, a, RZ), (-.15, b, RZ), (-7.6, b, RZ), (0, 0, 3.6, .44), .9)
g(road, -48, -63.5, 48, Y0, RZ, 4, 2.5)
sx, sy = 3.96, 4.52
for a, b in ENDS: m.quad(slab, (.1, a, .05), (E, a, .05), (E, b, .05), (.1, b, .05), ((.1 - E) / sx, (a - 3.14) / sy, 0, (b - 3.14) / sy), .9)
S2 = 6.4
for a, b in ENDS: m.quad(slab, (-13, a, .05), (-7.85, a, .05), (-7.85, b, .05), (-13, b, .05), ((-13 + 7.85) / S2, a / S2, 0, b / S2), 1.0)
for x0, x1, xf in ((-.15, .1, -.15), (-7.85, -7.6, -7.6)):
    for y0, y1 in ENDS:
        k0, k1 = (y0 - Y0) / 1.8, (y1 - Y0) / 1.8; m.quad(kerb, (x1, y0, .05), (x1, y1, .05), (x0, y1, .05), (x0, y0, .05), (k0, 0, k1, 1), 2)
        a, b, ka, kb = (y1, y0, k0, k1) if xf > -1 else (y0, y1, k0, k1); m.quad(kerb, (xf, a, RZ), (xf, b, RZ), (xf, b, .05), (xf, a, .05), (ka, .1, kb, .55), 2)
g(grass, -48, Y0, -13, Y1, .06, 2.2, 2.4); m.quad(grass, (-48, -120, .02), (48, -120, .02), (48, -63.5, .02), (-48, -63.5, .02), (0, 0, 44, 26), 12)
add(m); m = Mesh('kit_ground_yard')
g(yard, E + .5, 0, BX, W, 0, 4, .6); g(strip, E, 0, E + .5, W, 0, 2.2, .7); g(yard, BX, -46, 47, 34, 0, 4, 1.5); g(yard, E, -46, BX, -37.5, 0, 4, 1.5); g(yard, E, -56, 47, -46, 0, 4, 4)
m.quad(strip, (E, W, 0), (E, 0, 0), (E, 0, .05), (E, W, .05), (0, 0, 4, .03)); add(m)
m = Mesh('far_under')                                       # solid ground under and beyond everything, just below the real surfaces, so no gap shows the sky (London has its own)
g(yard, BX - .4, -150, 170, 150, -.03, 4, 14); g(grass, -190, -150, -12.9, 150, -.02, 2.2, 14); m.quad(grass, (-13, -150, -.1), (-13, 150, -.1), (-13, 150, .06), (-13, -150, .06), (0, 0, 130, .07), 14); g(road, -13.2, -150, BX - .4, 150, -.13, 4, 14); m.quad(yard, (BX - .4, 150, -.14), (BX - .4, -150, -.14), (BX - .4, -150, -.02), (BX - .4, 150, -.02), (0, 0, 75, .03), 14); add(m)

# --- the two parade blocks
def gable(name, y, nrm):
    """rendered end wall with a pitched top, cut into half-metre cells for the light"""
    m = Mesh(name); n = 14; H = lambda x: HR - (HR - HE) * abs(x - RX) / (RX - FX)
    for i in range(n):
        x0, x1 = FX + 7 * i / n, FX + 7 * (i + 1) / n; k = 21
        for j in range(k):
            P = [(x0, y, H(x0) * j / k), (x1, y, H(x1) * j / k), (x1, y, H(x1) * (j + 1) / k), (x0, y, H(x0) * (j + 1) / k)]; U = [((p[0] + 3.04) / 13.4 * (1 if nrm < 0 else -1), min(.999, p[2] / 12.62)) for p in P]
            m.poly(rend, P if nrm < 0 else P[::-1], U if nrm < 0 else U[::-1])
    add(m)
def fquad(m, M_, y0, y1, z0, z1, r=(0, 0, 1, 1), x=FX, cut=0): m.quad(M_, (x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), r, cut)     # faces the street; y0 > y1
def rquad(m, M_, y0, y1, z0, z1, r=(0, 0, 1, 1), x=BX, cut=0): m.quad(M_, (x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), r, cut)     # faces the court; y0 < y1
def block(name, y, widths, front, rear):
    m = Mesh(name + '_walls'); y0 = y; yy = [y]
    for w in widths: yy.append(yy[-1] - w)
    for i, w in enumerate(widths): fquad(m, T(front[i]), yy[i], yy[i + 1], 3.5, HE, cut=1.9)
    for i, w in enumerate(widths): rquad(m, T(rear[i]), yy[i + 1], yy[i], 3.5, HE, cut=1.9); rquad(m, wallg, yy[i + 1], yy[i], 0, 3.5, (0, 0, 1.5, 1), cut=1.9)
    add(m); ye = yy[-1]; m = Mesh(name + '_roof'); L = y - ye; o = .28; dz = o * (HR - HE) / 3.5
    m.quad(tiles, (FX - o, y + .1, HE - dz), (FX - o, ye - .1, HE - dz), (RX, ye - .1, HR), (RX, y + .1, HR), (0, 0, L / 3.2, 1.35), 6); m.quad(tiles, (BX + o, ye - .1, HE - dz), (BX + o, y + .1, HE - dz), (RX, y + .1, HR), (RX, ye - .1, HR), (0, 0, L / 3.2, 1.35), 6)
    for x0, x1, s in ((FX - o - .02, FX, 1), (BX, BX + o + .02, -1)): m.box(ced, x0, ye - .1, HE - .3, x1, y + .1, HE - dz + .02, (0, .1, 1, .35), (0, .1, L / 5, .35), (0, .1, .2, .3), cut=7)
    for yv, s in ((y + .1, 1), (ye - .1, -1)):                          # verge strip along each gable
        for xa, xb, za, zb in ((FX - o, RX, HE - dz, HR), (RX, BX + o, HR, HE - dz)): P = [(xa, yv, za - .16), (xb, yv, zb - .16), (xb, yv, zb), (xa, yv, za)]; m.poly(ced, P if s < 0 else P[::-1], [(0, .05), (.6, .05), (.6, .3), (0, .3)])
    add(m); return yy
S = block('kit_block_s', 0, [7.5] * 5, ['bay_brick_a', 'bay_white_a', 'bay_brick_b', 'bay_white_b', 'bay_white_a'], ['bay_white_b', 'bay_brick_b', 'bay_white_a', 'bay_brick_a', 'bay_white_b'])
Nw = [7.5, 7.5, 7.5, 6.0, 7.5]; N = block('kit_block_n', 7.5 + sum(Nw), Nw, ['bay_brick_a', 'bay_white_a', 'bay_brick_b', 'bay_white_b', 'bay_brick_a'], ['bay_brick_b', 'bay_white_b', 'bay_brick_a', 'bay_white_a', 'bay_brick_b'])
gable('kit_gable_n', 7.5, -1); gable('kit_gable_s', 0, 1); gable('kit_gable_n2', N[0], 1); gable('kit_gable_s2', S[-1], -1)
m = Mesh('kit_strips')
for y in (S[4], S[5] + .25): m.box(brick, FX - .05, y - .25, 3.5, FX, y + .25, HE - .1, (0, 0, .17, 2.4), cut=2)
add(m); m = Mesh('glow_windows'); fquad(m, winlit, 17.62, 15.38, 9.03, 10.18, x=FX - .02); add(m)

# --- canopies on tapered brackets
def canopy(name, y0, y1, br):
    m = Mesh(name); xf = -.3; m.quad(cun, (xf, y0, 3.5), (FX, y0, 3.5), (FX, y1, 3.5), (xf, y1, 3.5), (0, y0 / 4.2, .87, y1 / 4.2), .9); m.quad(cun, (FX, y0, 3.74), (xf, y0, 3.74), (xf, y1, 3.74), (FX, y1, 3.74), (0, y0 / 4, .9, y1 / 4), 3) if 0 else m.quad(cun, (xf, y1, 3.74), (FX, y1, 3.74), (FX, y0, 3.74), (xf, y0, 3.74), (0, y1 / 4, .9, y0 / 4), 3)
    fquad(m, ced, y0, y1, 3.5, 3.76, (0, 0, (y0 - y1) / 4, 1), x=xf, cut=1.2)
    for y, s in ((y0, 1), (y1, -1)): P = [(xf, y, 3.5), (FX, y, 3.5), (FX, y, 3.76), (xf, y, 3.76)]; m.poly(ced, P if s < 0 else P[::-1], [(0, 0), (.9, 0), (.9, 1), (0, 1)] if s < 0 else [(0, 1), (.9, 1), (.9, 0), (0, 0)])
    for y in br:
        a, b = y + .13, y - .13; X = .7; P = [(FX, 2.98), (FX, 3.5), (X, 3.5), (X, 3.42)]
        m.quad(ced, (X, a, 3.42), (X, b, 3.42), (X, b, 3.5), (X, a, 3.5), (0, 0, .1, .3)); m.quad(ced, (FX, a, 2.98), (FX, b, 2.98), (X, b, 3.42), (X, a, 3.42), (0, .05, .1, .45), .7)
        for q, s in ((a, 1), (b, -1)): R_ = [(FX, q, 2.98), (X, q, 3.42), (X, q, 3.5), (FX, q, 3.5)]; m.poly(ced, R_ if s > 0 else R_[::-1], [(0, .05), (.6, .05), (.6, .3), (0, .4)] if s > 0 else [(0, .4), (.6, .3), (.6, .05), (0, .05)])
    add(m)
canopy('kit_canopy_s', .3, S[-1] - .1, [S[1], S[2], S[4], S[5] + .3]); canopy('kit_canopy_n', N[0] + .1, 7.35, N[1:-1])

# --- shopfronts. Glow sheets are painted at the brightness you see, so they need no light
m = Mesh('shop_glass'); Q = lambda t, y0, y1, z0=.05, z1=3.5, r=(0, 0, 1, 1), x=FX, M_=None: fquad(M_ or m, T(t), y0, y1, z0, z1, r, x)

import shopkit, json; PLANS = {}; SHOPL = []                                               # real rooms behind the glass, from shopkit.py; the street is on the left of each front's -90 turn
inset = lambda M_, w: M_ @ Matrix.Translation((.025, 0, 0)) @ Matrix.Diagonal(((w - .05) / w, 1, 1, 1))   # each shop stands 2.5 cm clear of the walls beside it, so no two faces share a place
def realshop(s):
    objs.extend(s.build()); PLANS[s.kind] = s; SHOPL.extend(((s.B @ Vector(p[:3])), *p[3:]) for p in s.lights)
for k_, ya_, w_ in (('fone', 0, 7.5), ('grocer', -7.5, 7.5), ('barber', -23.1, 6.25), ('chips', -30.4, 7.1), ('pound', N[1], N[1] - N[2]), ('offy', N[0], N[0] - N[1])):
    realshop(shopkit.shop(k_, w_, 4.2, inset(Matrix.Translation((FX, ya_, .05)) @ Matrix.Rotation(math.radians(-90), 4, 'Z'), w_), cut=1))
m = Mesh('shop_shutter'); m.box(brick, FX - .02, 7.53, 0.05, FX + .4, 8.3, 3.5, (0, 0, .3, 1.2)); m.box(brick, FX, 14.1, 0.05, FX + .4, 15, 3.5, (0, 0, .3, 1.2)); fquad(m, sh['shop'], 14.1, 8.3, .05, 2.75, (0, 0, 1.6, .85), x=FX + .25, cut=1.5); fquad(m, sh['shop'], 14.1, 8.3, 2.75, 3.5, (0, .9, 1.6, .99), x=FX + .1, cut=1.5); add(m)
m = Mesh('shop_piers')                                                  # red-tiled piers with posters
for y0, y1 in ((-22.15, -23.1), (-29.35, -30.4)):
    m.box(red, FX - .06, y1, .05, FX + .05, y0, 3.5, (0, 0, .1, 2.6), (0, 0, .75, 2.6), cut=.9)
    for z, u in ((1.55, 0), (.72, 256)): fquad(m, sb, y0 - .13, y0 - .83, z, z + .78, uv(u + 6, 772, u + 250, 1020), x=FX - .075)
add(m); m = Mesh('shop_vape'); RXv = 5.375                              # recessed vape shop
m.quad(road, (FX, -22.5, .05), (RXv, -22.5, .05), (RXv, -15, .05), (FX, -15, .05), (0, 0, .5, 1.9), .7); m.quad(wallg, (FX, -15, .05), (RXv, -15, .05), (RXv, -15, 3.5), (FX, -15, 3.5), (0, 0, .75, 1), .5); m.quad(red, (RXv, -22.15, .05), (FX, -22.15, .05), (FX, -22.15, 3.5), (RXv, -22.15, 3.5), (0, 0, 1.6, 2.6), .9)
m.quad(cun, (FX, -22.5, 3.5), (FX, -15, 3.5), (RXv, -15, 3.5), (RXv, -22.5, 3.5), (0, 0, .5, 1.8), .9) if 0 else m.quad(cun, (FX, -15, 3.5), (RXv, -15, 3.5), (RXv, -22.5, 3.5), (FX, -22.5, 3.5), (0, 0, .5, 1.8), .9)
fquad(m, T('glow_laund_sill'), -15.02, -16.5, 2.65, 3.5, (0, .9, .02, .95), x=RXv) if 0 else fquad(m, sa, -15.0, -16.5, 2.65, 3.5, uv(10, 520, 240, 630), x=RXv); fquad(m, sa, -16.4, -16.9, .05, 3.5, uv(10, 520, 100, 630), x=RXv - .04)
q_ = shopkit.Shop('vape', 5.25, 3.4, inset(Matrix.Translation((RXv, -16.9, .05)) @ Matrix.Rotation(math.radians(-90), 4, 'Z'), 5.25), cut=1); VO = 1.85          # q_ = the glazed front, v_ = the room, which also takes in the steel door beside the glass
v_ = shopkit.Shop('vape', 7.1, 3.4, inset(Matrix.Translation((RXv, -15.05, .05)) @ Matrix.Rotation(math.radians(-90), 4, 'Z'), 7.1), cut=1); v_.room('shop_lino', 'shop_plaster', 'shop_peg', ceil=2.9, tubes=3, e=78, col=(.95, .97, 1), lint=2.8)
v_.dx, v_.dw = .05, 1.3; v_.hit(0, -.05, .06, .1, 3); v_.hit(1.34, -.05, 7.1, .1, 3); g_ = shopkit.K('door_vape_0', Matrix.Identity(4)); g_.hinge, g_.side = (.06, .06), 1; DS = T('door_steel'); g_.quad(DS, (0, -.02, 0), (1.28, -.02, 0), (1.28, -.02, 2.6), (0, -.02, 2.6), cut=.8); g_.quad(DS, (1.28, .02, 0), (0, .02, 0), (0, .02, 2.6), (1.28, .02, 2.6), cut=.8); [g_.quad(DS, *q, (.02, .02, .06, .98)) for q in (((1.28, -.02, 0), (1.28, .02, 0), (1.28, .02, 2.6), (1.28, -.02, 2.6)),)]; v_.doors.append(g_); v_.keeper = (VO + 2.4, 2.66, -90, 'folded'); v_.guest = (VO + 2.9, 1.25, 90, 'pocket')
for j in range(4): v_.shelf(VO + .22 + j * 1.2, 2.97, 0, [['vapes', 'vapes', 'phones', 'vapes', 'vapes'], ['vapes', 'phones', 'vapes', 'vapes', 'sweets']][j % 2])
v_.shelf(.43, 1.2, 90, ['vapes'] * 5); v_.shelf(7.1 - .43, 2.4, -90, ['vapes', 'phones', 'vapes', 'vapes', 'vapes']); v_.counter(VO + 1.5, 1.65, 2.3, 0, front='shop_darkwood', top=shopkit.BLK, till=.7, stockf='sweets'); v_.goodsq('vapes', VO + 1.6, 1.85, .97, 1.2); v_.goodsq('vapes', VO + .3, .3, .92, 1.2, tilt=.1); v_.goodsq('vapes', VO + 1.5, .3, .92, 1.2, tilt=.1, u=(0, .9)); v_.goodsq('vapes', VO + 3.7, .3, .92, 1.2, tilt=.1); f_ = q_.f.go()
for x_ in (0, 1.73, 3.46, 5.19): q_.pb(f_, shopkit.BLK, x_, -.02, .88, x_ + .06, .06, 2.86, 'td')
q_.pb(f_, shopkit.BLK, 0, -.03, .86, 5.25, .1, .93); q_.pb(f_, shopkit.BLK, 0, -.03, 2.80, 5.25, .1, 2.87)
for i_, pt_, x_, z_ in ((5, (.5, .5, 1, 1), .16, 2.15), (6, (0, .5, .5, 1), 4.62, 2.2)): q_.bit(i_, x_, .03, z_, x_ + .46, z_ + .46, pt_, f_)
objs.extend(q_.build()); realshop(v_); fquad(m, T('vape_board'), -16.9, -22.15, .05, .95, x=RXv, cut=1); Q('vape_sign', -15.0, -22.15, 2.88, 3.5, (0, 0, 1, 1), x=4.55, M_=m); m.quad(sa, (4.55, -15, 2.88), (RXv, -15, 2.88), (RXv, -22.15, 2.88), (4.55, -22.15, 2.88), uv(10, 520, 240, 630), 1)
m.quad(T('glow_neon'), (3.8, -15.04, 1.88), (4.82, -15.04, 1.88), (4.82, -15.04, 2.9), (3.8, -15.04, 2.9)); add(m)
m = Mesh('decal_vape'); m.quad(tagc, (3.75, -15.03, .8), (5.1, -15.03, .8), (5.1, -15.03, 1.65), (3.75, -15.03, 1.65)); m.quad(leaf, (3.75, -15.05, 2.85), (4.5, -15.05, 2.85), (4.5, -15.05, 3.48), (3.75, -15.05, 3.48), (.255, .1, .495, .495)); [m.quad(leaf, (x, -15.06, .05), (x + .55, -15.06, .05), (x + .55, -15.06, .45), (x, -15.06, .45), (k * .25 + .005, .505, k * .25 + .245, .85)) for x, k in ((3.4, 0), (3.95, 2), (4.8, 1))]; add(m)
m = Mesh('prop_camera'); m.box(sa, 3.5, -15.3, 3.18, 3.72, -15.05, 3.36, uv(780, 520, 1000, 760)); m.box(sa, 3.56, -15.22, 3.36, 3.66, -15.05, 3.5, uv(780, 520, 1000, 760)); add(m)

# --- launderette across two bays: shallow lit interior behind thin red frames
def cyl(m, M_, r, h, R, n=7, cap=True):
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; p = lambda a, z: (math.cos(a) * r, math.sin(a) * r, z); u = lambda k: R[0] + (R[2] - R[0]) * k / n; m.poly(M_, [p(a0, 0), p(a1, 0), p(a1, h), p(a0, h)], [(u(i), R[1]), (u(i + 1), R[1]), (u(i + 1), R[3]), (u(i), R[3])])
    if cap: m.poly(M_, [(math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, h) for i in range(n)], [(R[0] + (R[2] - R[0]) * (.5 + .4 * math.cos(6.283 * i / n)), R[1] + (R[3] - R[1]) * (.5 + .4 * math.sin(6.283 * i / n))) for i in range(n)])
def wdisc(m, pr, cx, cz, y, n=12): R_ = uv(644, 204, 900, 460); q = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]; m.poly(pr, [(cx + .225 * c, y, cz + .225 * s) for c, s in q], [((R_[0] + R_[2]) / 2 + (R_[2] - R_[0]) / 2 * c, (R_[1] + R_[3]) / 2 + (R_[3] - R_[1]) / 2 * s) for c, s in q])
def washer_(m, pr, x, y, rot, z0, l='', drum=False, W_=.83, H_=1.12):      # x, y = front left corner on the floor
    m.at(x, y, z0, rot); m.box(pr, 0, 0, 0, W_, .84, H_, uv(0, 0, 332, 448), uv(340, 0, 640, 448), uv(644, 0, 974, 200), skip='d' + l); cx, cz = 166 / 400, 1.12 - 246 / 400; n = 10
    for r0, y_0, r1, y_1 in ((.33, -.005, .30, -.06), (.30, -.06, .215, -.02)):      # raised door ring
        for i in range(n):
            t0, t1 = [2 * math.pi * k / n for k in (i, i + 1)]; q = lambda r, t, yy: (cx + r * math.cos(t), yy, cz + r * math.sin(t)); m.quad(pr, q(r0, t0, y_0), q(r0, t1, y_0), q(r1, t1, y_1), q(r1, t0, y_1), uv(680 + (i % 3) * 40, 660 + (i % 2) * 60, 720 + (i % 3) * 40, 720 + (i % 2) * 60))
    if not drum: wdisc(m, pr, cx, cz, -.012)
    m.at(0, 0)
def laundfront(a, b, door):
    """the launderette's street side, from the same worn painted wood, tiles and boards as the other shops (shopkit.py). door = the way in, at the right hand end, with its leaf standing open"""
    w = a - b; q = shopkit.Shop('laund%d' % round(a), w, 4.2, inset(Matrix.Translation((FX, a, .05)) @ Matrix.Rotation(math.radians(-90), 4, 'Z'), w)); f = q.f.go(); R_, AL, BK = shopkit.REDP, shopkit.ALU, shopkit.BLK; pil, sr, top, tr, fr = .2, .56, 2.62, 2.14, .06; e = w - 1.09 if door else w - pil
    for x in (0,) if door else (0, w - pil): q.pb(f, R_, x, -.07, 0, x + pil, .12, 2.72, 'b'); q.pb(f, R_, x - .02 * (x > 0), -.10, 0, x + pil + .02 * (x == 0), .12, .28, 'b'); q.pb(f, R_, x - .02 * (x > 0), -.11, 2.5, x + pil + .02 * (x == 0), .1, 2.72, 'b')
    q.pb(f, R_, pil, -.03, top, w if door else w - pil, .14, 2.74); TW = T('shop_tilew'); f.box(TW, pil, 0, 0, e, .12, sr, (0, 0, (e - pil) / 1.2, sr / 1.2), (0, 0, .1, sr / 1.2), (0, 0, (e - pil) / 1.2, .1), skip='b', cut=.9); q.pb(f, BK, pil, -.012, 0, e, .0, .09, 'b')
    q.pb(f, R_, pil, -.06, sr, e, .16, sr + .06); n = max(2, round((e - pil) / 1.5)); q.pb(f, R_, pil, -.005, tr, w if door else w - pil, .075, tr + .06)
    for j in range(n + 1): x = pil + (e - pil - fr) * j / n; q.pb(f, R_, x, .0, sr + .06, x + fr, .08, tr, 'td'); q.pb(f, R_, x, .0, tr + .06, x + fr, .08, top, 'td')
    for j in range(n): x = pil + (e - pil - fr) * (j + .5) / n; q.pb(f, R_, x + .01, .015, tr + .06, x + .045, .065, top, 'td')
    q.bit(6, pil + .16, .03, .82, pil + .50, 1.10, (0, .5, .5, 1), f)
    if door:
        for x in (e, w - fr - .01): q.pb(f, R_, x, -.03, 0, x + fr, .11, top, 'td')
        q.pb(f, AL, e + fr, -.02, -.01, w - fr, .14, .02); g = shopkit.K('shop_laund_leaf', Matrix.Translation((FX + .10, b + .10, .06)) @ Matrix.Rotation(math.radians(6), 4, 'Z')); L, H_ = .90, 2.12; DR = T('laund_door')
        for r in ((0, -.022, 0, L, .022, .30), (0, -.022, .98, L, .022, 1.08), (0, -.022, H_ - .1, L, .022, H_), (0, -.022, .30, .1, .022, .98, 'td'), (L - .1, -.022, .30, L, .022, .98, 'td'), (0, -.022, 1.08, .1, .022, H_ - .1, 'td'), (L - .1, -.022, 1.08, L, .022, H_ - .1, 'td')): q.pb(g, R_, *r)
        for y, k in ((-.026, 1), (.022, -1)): q.pb(g, AL, .04, y, .04, L - .04, y + .004, .25); q.pb(g, AL, L - .085, y - .012 * (k > 0), .92, L - .025, y + .004 + .012 * (k < 0), 1.22)
        for z0_, z1_, v in ((1.08, H_ - .1, (.10, .425, .90, .962)), (.30, .98, (.10, .17, .90, .36))): g.quad(DR, (.1, -.006, z0_), (L - .1, -.006, z0_), (L - .1, -.006, z1_), (.1, -.006, z1_), v); g.quad(DR, (L - .1, .006, z0_), (.1, .006, z0_), (.1, .006, z1_), (L - .1, .006, z1_), (.10, .17, .90, .36) if z0_ < 1 else (.10, .42, .90, .72))
        add(g)
    s_ = q.s.go(); LS = T('laund_sign'); s_.quad(LS, (0, -.16, 2.74), (w, -.16, 2.74), (w, -.12, 3.42), (0, -.12, 3.42), (.5 - w / 13.6, .004, .5 + w / 13.6, .996)); q.pb(s_, BK, 0, -.16, 2.70, w, .12, 2.74); q.pb(s_, BK, 0, -.12, 3.39, w, .12, 3.42, 'b'); M_, r = q.pt(shopkit.ROYAL)
    for x, P_ in ((0, [(0, .12, 2.74), (0, -.16, 2.74), (0, -.12, 3.42), (0, .12, 3.42)]), (w, [(w, -.16, 2.74), (w, .12, 2.74), (w, .12, 3.42), (w, -.12, 3.42)])): s_.poly(M_, P_, [(r[0], r[1]), (r[0] + .06, r[1]), (r[0] + .05, r[3]), (r[0], r[3])])
    f.quad(T('laund_twotone'), (w, .145, 2.58), (0, .145, 2.58), (0, .145, 2.92), (w, .145, 2.92), (0, .84, 1.4, 1))      # above the glass, seen from inside
    objs.extend(q.build())
def laund(y0, y1, mirror):
    m = Mesh('shop_launderette_%d' % y0); a, b = y0 - .4, y1 + .4; D_ = 3.9; lw, wa, si = T('glow_laund_wall'), T('glow_washer'), T('glow_laund_sill'); xb = FX + D_
    m.box(brick, FX - .04, y1, .05, FX + .3, b, 3.5, (0, 0, .2, 1.3)); m.box(brick, FX - .04, a, .05, FX + .3, y0, 3.5, (0, 0, .2, 1.3))
    pr, br, tw, ce, dk = map(T, ('laund_props', 'laund_brown', 'laund_twotone', 'laund_ceil', 'laund_desk')); P = uv; z0 = .055; T_ = lambda *r: tuple(v / 512 for v in r)          # T_: u0 v0 u1 v1 on the desk sheet
    fquad(m, br, a, b, .05, 2.95, (0, 0, 2.1, 1.18), x=xb, cut=.7); m.quad(tw, (xb, b, .05), (FX + .295, b, .05), (FX + .295, b, 2.95), (xb, b, 2.95), (0, 0, .72, .84), .7); m.quad(ce, (FX, a, 2.95), (xb, a, 2.95), (xb, b, 2.95), (FX, b, 2.95), (0, 0, 2, 2.6), .7)
    wd, sd, ch = P(344, 12, 560, 440), P(344, 12, 420, 440), P(690, 666, 870, 826); cx, cy = xb - 1.5, a - 1.7                       # service counter, open behind for whoever is on shift
    m.box(pr, cx + .05, cy + .05, z0, cx + .62, a - .05, .14, ch, skip='td')
    m.box(pr, cx, cy, .14, cx + .66, a - .02, .95, wd, (wd[0], wd[1], wd[2], wd[3]), skip='t', cut=.6); m.box(dk, cx - .05, cy - .05, .95, cx + .72, a - .02, 1.0, T_(0, 492, 256, 510), T_(0, 492, 256, 510), T_(2, 262, 254, 508))
    m.at(cx + .36, cy + 1.02, 1.0, 90); m.box(dk, -.17, -.17, 0, .17, .17, .09, T_(262, 4, 500, 40), T_(262, 4, 272, 12), T_(262, 4, 508, 170), back=T_(498, 6, 508, 14)); m.quad(dk, (-.17, .0, .09), (.17, .0, .09), (.17, .14, .27), (-.17, .14, .27), T_(262, 176, 508, 250)); m.box(dk, -.17, .14, .09, .17, .17, .27, T_(498, 6, 508, 14)); m.at(0, 0)   # till faces the shop side
    row = lambda i: T_(3, 256 - (i + 1) * 32 + 2, 253, 256 - i * 32 - 2)
    def pile(x, y, z, n, k):                                         # folded washing
        for i in range(n): h = .055; e = .012 * ((i * 7 + k) % 3); m.box(dk, x - .15 - e, y - .19 + e, z + i * h, x + .15 - e, y + .19 + e, z + (i + 1) * h - .003, row((i * 3 + k) % 8), row((i * 3 + k) % 8), row((i * 3 + k) % 8), skip='d')
    pile(cx + .34, cy + .38, 1.0, 4, 1)
    for z, ks in ((1.32, (0, 2, 5)), (1.78, (3, 6, 1))):
        m.box(pr, xb - .36, cy + .1, z - .03, xb, a - .1, z, P(344, 420, 640, 440), P(344, 420, 640, 440), P(344, 12, 600, 440))
        for i, k in enumerate(ks): pile(xb - .18, cy + .38 + i * .5, z, 3 + (k % 3), k)
    m.quad(dk, (xb - .015, cy - .25, 1.45), (xb - .015, cy - 1.15, 1.45), (xb - .015, cy - 1.15, 2.35), (xb - .015, cy - .25, 2.35), T_(258, 258, 510, 510))
    m.box(pr, xb - .05, a - .035, z0, xb + .02, a + .012, 2.95, wd, skip='td'); m.box(pr, FX + .3, a - .035, 2.9, xb, a + .012, 2.97, P(344, 420, 640, 440), skip='t')     # trim where the two rooms meet
    for i in range(3): washer_(m, pr, xb - .86, cy - .48 - i * .834, -90, z0)
    for x, y, z in ((cx + .2, a - .3, 1.0), (xb - .3, cy - 2.7, z0 + 1.12)):
        m.at(x, y, z); cyl(m, pr, .095, .16, P(892, 658, 1008, 774))
        for r in (0, 60, 120): m.at(x, y, z, r); m.quad(leaf, (-.13, 0, .12), (.13, 0, .12), (.13, 0, .44), (-.13, 0, .44), (.505, .005, .995, .495))
    m.at(0, 0); add(m); m = Mesh('glow_striplight_front')
    for q0, q1 in ((20.1, 18.45), (17.75, 16.1)): m.box(brick, cx - .71, q1 - .05, 2.9, cx - .45, q0 + .05, 2.95, (.1, .1, .12, .12), skip='t'); m.quad(T('glow_tube'), (cx - .66, q0, 2.89), (cx - .5, q0, 2.89), (cx - .5, q1, 2.89), (cx - .66, q1, 2.89), (0, 0, 1, 1))
    add(m); laundfront(a, b, True)
laund(N[3], N[4], 0)
def washer_ring(m, pr, cx, y, cz, R0=.36, R1=.25, n=12):
    c_, s_ = lambda t: math.cos(t), lambda t: math.sin(t); wdisc(m, pr, cx, cz, y - .012)
    for r0, y0, r1, y1 in ((R0, y, R0 - .03, y - .05), (R0 - .03, y - .05, R1 - .03, y - .015)):
        for i in range(n): t0, t1 = [2 * math.pi * k / n for k in (i, i + 1)]; m.quad(pr, (cx + r0 * c_(t0), y0, cz + r0 * s_(t0)), (cx + r0 * c_(t1), y0, cz + r0 * s_(t1)), (cx + r1 * c_(t1), y1, cz + r1 * s_(t1)), (cx + r1 * c_(t0), y1, cz + r1 * s_(t0)), uv(680 + (i % 3) * 40, 660 + (i % 2) * 60, 720 + (i % 3) * 40, 720 + (i % 2) * 60))
# --- shot H: the walk-in room, full depth of the block. Washers in an L, bench by the window, strip lights that really light it
def laundroom(y0, y1):
    m = Mesh('kit_laund_room'); a, b = y0 - .03, y1; top = 3.5; xb = BX - .03; pr, fl, ce, tw, br = map(T, ('laund_props', 'laund_floor', 'laund_ceil', 'laund_twotone', 'laund_brown')); P = lambda *r: uv(*r); z0 = .055
    m.box(brick, FX - .04, y1, .05, FX + .3, y1 + .4, 3.5, (0, 0, .2, 1.3)); m.box(brick, FX - .04, y0 - .4, .05, FX + .3, y0, 3.5, (0, 0, .2, 1.3))
    m.quad(fl, (FX, a, z0), (FX, b, z0), (xb, b, z0), (xb, a, z0), (0, 0, 2, 2), .4)if 0 else m.quad(fl, (FX, b, z0), (xb, b, z0), (xb, a, z0), (FX, a, z0), (0, 0, 1.9, 2.1), .4); m.quad(ce, (FX, b, top), (xb, b, top), (xb, a, top), (FX, a, top), (0, 0, 3.4, 3.6), .5) if 0 else m.quad(ce, (FX, b, top), (FX, a, top), (xb, a, top), (xb, b, top), (0, 0, 3.6, 3.4), .5)
    m.quad(fl, (FX, 15.4, z0), (FX + 3.9, 15.4, z0), (FX + 3.9, b, z0), (FX, b, z0), (0, .3, 1.05, 1.8), .5)
    m.quad(tw, (FX, a, z0), (xb, a, z0), (xb, a, top), (FX, a, top), (0, 0, 1.4, 1), .5); m.quad(tw, (xb, b, z0), (FX + 3.9, b, z0), (FX + 3.9, b, top), (xb, b, top), (0, 0, .6, 1), .6)
    fquad(m, br, a, b, z0, top, (0, 0, 3, 1.4), x=xb, cut=.6); m.quad(tw, (FX + 3.9, b, 2.95), (FX, b, 2.95), (FX, b, top), (FX + 3.9, b, top), (0, .84, .8, 1), .6); fquad(m, br, b, b - .4, z0, 2.95, (0, 0, .2, 1), x=FX + 3.88); m.quad(ce, (FX, b, 2.93), (FX, b - .4, 2.93), (FX + 3.9, b - .4, 2.93), (FX + 3.9, b, 2.93), (0, 0, .4, 3.4))
    rquad(m, tw, y1 + .4, a, 2.9, top, (0, .84, 1.4, 1), x=FX + .02, cut=.8); rquad(m, tw, y1 + .4, a, z0, .62, (0, .02, 1.4, .18), x=FX + .02, cut=.8); rquad(m, tw, 16.45, y1, z0, .62, (0, .02, 1, .18), x=FX + .02, cut=.8)
    add(m); m = Mesh('prop_washers'); W_, H_ = .83, 1.12; front, side, tp = P(0, 0, 332, 448), P(340, 0, 640, 448), P(644, 0, 974, 200)
    washer = lambda x, y, rot, l='', drum=False: washer_(m, pr, x, y, rot, z0, l, drum); disc = lambda m, cx, cz, y: wdisc(m, pr, cx, cz, y)
    X0, Y0_ = 4.84, 24.46
    for i in range(4): washer(X0 + i * W_, Y0_ - .006 * (i % 2 and i != 1), 0, drum=i == 1)
    for i in range(4): washer(X0 + 4 * W_ + .06, Y0_ + .26 - i * (W_ + .004), -90)
    for i in range(6): washer(X0 + i * W_, 27.66, 0)
    m.box(pr, X0, Y0_ + .84, z0, X0 + 4 * W_, Y0_ + 1.66, z0 + H_, side, side, tp, skip='fd'); add(m)
    m = Mesh('spin_drum'); disc(m, 0, 0, 0); o = add(m); o.location = (X0 + W_ + 166 / 400, Y0_ - .012, z0 + 1.12 - 246 / 400)
    m = Mesh('prop_laund'); by = 28.47
    S_ = P(644, 30, 700, 60); cab = P(344, 12, 420, 200)          # the soap machine hangs clear of the washers' lids, with a tray, a coin box and a hood of its own
    m.box(pr, 8.86, by - .34, 1.36, 10.0, by - .02, 2.50, P(0, 456, 330, 776), cab, P(644, 0, 974, 200), back=cab, cut=.6); m.box(pr, 8.98, by - .44, 1.40, 9.66, by - .34, 1.45, S_, S_, S_); m.box(pr, 9.70, by - .39, 1.58, 9.92, by - .34, 2.08, P(680, 660, 760, 800), S_, S_); m.box(pr, 8.82, by - .38, 2.50, 10.04, by - .02, 2.55, S_, S_, S_)
    for i in range(3): x0 = 4.95 + i * 1.12; m.box(pr, x0, by - .62, 1.62, x0 + 1.04, by - .02, 2.62, P(4, 80, 328, 400), P(340, 0, 640, 448), P(644, 0, 974, 200), cut=.6); washer_ring(m, pr, x0 + .52, by - .62, 2.10)            # three tumble dryers on the wall above
    m.quad(pr, (5.23, Y0_ + .30, z0 + H_), (5.63, Y0_ + .30, z0 + H_), (5.61, Y0_ + .42, z0 + H_ + .24), (5.25, Y0_ + .42, z0 + H_ + .24), P(340, 456, 670, 646))
    for x, y in ((4.99, Y0_ + .5), (6.1, Y0_ + .55), (7.72, Y0_ + .5)):
        m.at(x, y, z0 + H_); cyl(m, pr, .095, .16, P(892, 658, 1008, 774)); m.at(0, 0)
        for r in (0, 60, 120): m.at(x, y, 0, r); m.quad(leaf, (-.13, 0, z0 + H_ + .12), (.13, 0, z0 + H_ + .12), (.13, 0, z0 + H_ + .44), (-.13, 0, z0 + H_ + .44), (.505, .005, .995, .495)); m.at(0, 0)
    wd, st = P(344, 660, 666, 772), P(690, 666, 870, 826)
    for i in range(3): m.box(pr, 3.44, 22.3 + i * .3, .46, 4.36, 22.55 + i * .3, .5, (wd[0], wd[1], wd[2], wd[1] + .02), wd, wd)
    for x in (4.2,):
        m.box(pr, x - .045, 22.48, .1, x + .045, 22.57, .46, st); m.at(x, 22.52, .055, 0)
        for r in range(6): t0, t1 = [2 * math.pi * (k + .5) / 6 for k in (r, r + 1)]; m.poly(pr, [(0, 0, .06), (.17 * math.cos(t0), .17 * math.sin(t0), .035), (.17 * math.cos(t1), .17 * math.sin(t1), .035)], [(st[0], st[1]), (st[2], st[1]), (st[2], st[3])]); m.quad(pr, (.18 * math.cos(t0), .18 * math.sin(t0), 0), (.18 * math.cos(t1), .18 * math.sin(t1), 0), (.17 * math.cos(t1), .17 * math.sin(t1), .035), (.17 * math.cos(t0), .17 * math.sin(t0), .035), st)
        m.at(0, 0)
        for y in (22.36, 23.08):                                      # hoop armrests
            m.box(pr, x - .16, y - .018, .3, x - .125, y + .018, .68, st); m.box(pr, x + .125, y - .018, .46, x + .16, y + .018, .68, st); m.box(pr, x - .16, y - .018, .65, x + .16, y + .018, .69, st)
    add(m); m = Mesh('prop_basket'); n = 12; bx, by = 5.40, 23.84; bk_ = T('cut_basket', True)
    for i in range(n): t0, t1 = [2 * math.pi * k / n for k in (i, i + 1)]; m.quad(bk_, (bx + .155 * math.cos(t0), by + .155 * math.sin(t0), .06), (bx + .155 * math.cos(t1), by + .155 * math.sin(t1), .06), (bx + .21 * math.cos(t1), by + .21 * math.sin(t1), .47), (bx + .21 * math.cos(t0), by + .21 * math.sin(t0), .47), (i / n, 0, (i + 1) / n, 1))
    add(m); m = Mesh('prop_clothes_in'); heap(m, bx, by, .43, .24, .24, .13, uv(772, 260, 1020, 508), 20, seed=5); heap(m, 7.75, 24.1, .055, .5, .24, .09, uv(772, 260, 1020, 508), 10, seed=3); add(m)
    m = Mesh('glow_striplights')
    for x0, x1, y in ((4.5, 6.15, 27.25), (7.9, 9.55, 27.25), (4.5, 6.15, 23.6), (7.9, 9.55, 23.6)): m.quad(brick, (x0 - .05, y + .13, top - .012), (x1 + .05, y + .13, top - .012), (x1 + .05, y - .13, top - .012), (x0 - .05, y - .13, top - .012), (.1, .1, .12, .12)); m.quad(T('glow_tube'), (x0, y + .08, top - .025), (x1, y + .08, top - .025), (x1, y - .08, top - .025), (x0, y - .08, top - .025))
    add(m)
    laundfront(y0 - .4, y1 + .4, False)

# --- the alley from shot F: fence, air-con, duct, wall light, skips, pallet, graffiti, weeds
exec(part('# --- chain-link fence', '# --- far tower'))
m = Mesh('prop_railing'); m.quad(rail, (8.6, .35, 0), (3.36, .35, 0), (3.36, .35, 1.68), (8.6, .35, 1.68), (0, 0, 4.4, 1), 1.2); add(m); m = Mesh('decal_badge'); m.quad(badge, (6.95, .02, 6.65), (4.0, .02, 6.65), (4.0, .02, 9.1), (6.95, .02, 9.1), cut=1); m.quad(sb, (5.0, .015, 3.6), (4.25, .015, 3.6), (4.25, .015, 4.45), (5.0, .015, 4.45), uv(10, 530, 240, 630)); add(m)

# --- court behind: store with stair, garages, second skip
wood = lambda a=0: uv(262, 516 + a, 760, 560 + a)
m = Mesh('kit_store'); X1 = 14.42; ys, ye, h = -4.2, -36, 3.49; tb = 1 / 2.9
def bquad(a, b, z0, z1, c=1.4): L = math.dist(a, b); m.quad(brick, (*a, z0), (*b, z0), (*b, z1), (*a, z1), (0, z0 * tb, L * tb, z1 * tb), c)
bquad((X1, ys), (BX, ys), 0, h); bquad((BX, ye), (X1, ye), 0, h); y = ye; k = 0
while y < ys - .1:                                                       # doors and shutters along the front
    p = .75; w = 2.6 if k < 7 else 1.25; w = min(w, ys - .8 - y - p); bquad((X1, y), (X1, y + p), 0, h); y += p
    if w > .9: rquad(m, sh[('grey', 'dark')[k % 2]], y, y + w, 0, 2.7, (0, 0, w / 3, 1), x=X1 - .22, cut=1.4); bquad((X1, y), (X1, y + w), 2.7, h); m.quad(brick, (X1 - .22, y + w, 0), (X1, y + w, 0), (X1, y + w, 2.7), (X1 - .22, y + w, 2.7), (0, 0, .08, .9)); m.quad(brick, (X1, y, 0), (X1 - .22, y, 0), (X1 - .22, y, 2.7), (X1, y, 2.7), (0, 0, .08, .9)); m.quad(brick, (X1, y, 2.7), (X1 - .22, y, 2.7), (X1 - .22, y + w, 2.7), (X1, y + w, 2.7), (0, 0, .08, .9)); y += w
    k += 1
m.quad(sa, (BX, ye, h), (X1, ye, h), (X1, ys, h), (BX, ys, h), uv(520, 776, 1016, 1016), 5); m.box(sa, X1 - .05, ye, h - .02, X1 + .12, ys, h + .1, uv(520, 776, 1016, 900)); add(m)
m = Mesh('prop_stair'); wd = (120, 88, 60); ya, yb = ys + .12, ys + .95; n = 13; x0, x1_ = 14.1, 11.3
m.box(sa, 10.4, ys - .1, h, 12.3, ys + 1.1, h + .09, wood(), wood(40), wood(80)); 
for i in range(n): t = (i + .6) / n; x = x0 + (x1_ - x0) * t; m.box(sa, x - .14, ya, h * t, x + .14, yb, h * t + .05, wood(120), wood(100), wood(60))
for yy in (ya, yb):
    P = [(x0 + .15, 0), (x0 - .1, 0), (x1_ - .1, h), (x1_ + .15, h)]; m.quad(sa, (P[0][0], yy + .03, 0), (P[1][0], yy + .03, 0), (P[2][0], yy + .03, h), (P[3][0], yy + .03, h), wood(20)); m.quad(sa, (P[1][0], yy - .03, 0), (P[0][0], yy - .03, 0), (P[3][0], yy - .03, h), (P[2][0], yy - .03, h), wood(20))
    for z in (.9,): m.quad(sa, (x0 + .05, yy + .03, z), (x0 + .05, yy + .03, z - .08), (x1_, yy + .03, h + z - .08), (x1_, yy + .03, h + z), wood(50)); m.quad(sa, (x0 + .05, yy - .03, z - .08), (x0 + .05, yy - .03, z), (x1_, yy - .03, h + z), (x1_, yy - .03, h + z - .08), wood(50))
    for t in (0, .5, 1): x = x0 + (x1_ - x0) * t; m.box(sa, x - .03, yy - .03, h * t, x + .03, yy + .03, h * t + .9, wood(70))
m.box(sa, 10.4, yb - .03, h + .82, x1_, yb + .03, h + .9, wood(50)); add(m)
def garages(name, x, y, rot, spec, h=3.16, depth=6):
    """row of lock-ups facing local -Y; spec = widths, negative for a pier"""
    m = Mesh(name).at(x, y, 0, rot); X = 0; k = len(name) % 3; q = lambda M_, a, b, z0, z1, d, r, c=1.2: m.quad(M_, (a, d, z0), (b, d, z0), (b, d, z1), (a, d, z1), r, c)
    for w in spec:
        if w < 0: w = -w; q(brick, X, X + w, 0, h, 0, (X * tb, 0, (X + w) * tb, h * tb)); X += w; continue
        q(sh[('dark', 'grey', 'grey')[k % 3]], X, X + w, 0, 2.62, .28, (0, 0, w / 3, .98)); q(brick, X, X + w, 2.62, h, 0, (X * tb, 2.62 * tb, (X + w) * tb, h * tb)); m.quad(brick, (X, 0, 0), (X, .28, 0), (X, .28, 2.62), (X, 0, 2.62), (0, 0, .1, .9)); m.quad(brick, (X + w, .28, 0), (X + w, 0, 0), (X + w, 0, 2.62), (X + w, .28, 2.62), (0, 0, .1, .9)); m.quad(brick, (X, .28, 2.62), (X, 0, 2.62), (X + w, 0, 2.62), (X + w, .28, 2.62), (0, 0, .9, .1)) if 0 else m.quad(brick, (X, 0, 2.62), (X + w, 0, 2.62), (X + w, .28, 2.62), (X, .28, 2.62), (0, 0, .9, .1)); X += w; k += 1
    m.quad(brick, (0, depth, 0), (0, 0, 0), (0, 0, h), (0, depth, h), (0, 0, depth * tb, h * tb), 1.2); m.quad(brick, (X, 0, 0), (X, depth, 0), (X, depth, h), (X, 0, h), (0, 0, depth * tb, h * tb), 1.2); m.quad(brick, (X, depth, 0), (0, depth, 0), (0, depth, h), (X, depth, h), (0, 0, X * tb, h * tb), 2)
    m.quad(sa, (0, 0, h), (X, 0, h), (X, depth, h), (0, depth, h), uv(520, 776, 1016, 1016), 5); add(m)
garages('kit_garages_n', 15.2, 8.0, 74, [-.75, 1.95, -.8, 3.4, -.7, 2.7, -.7, 2.7, -.7, 2.7, -.7], depth=4.7)
garages('kit_garages_far', 47, -46, 180, [-.6, 2.8] * 12 + [-.6], h=2.95); garages('kit_garages_east', 47, 34, -90, [-.6, 2.8] * 23 + [-.6], h=2.95)
m = Mesh('kit_court_walls'); m.quad(brick, (47, 34, 0), (10.36, 34, 0), (10.36, 34, 3.2), (47, 34, 3.2), (0, 0, 36.6 * tb, 1.1), 2.5)
m.quad(sa, (FX, -37.6, 0), (FX, -46, 0), (FX, -46, 2.3), (FX, -37.6, 2.3), uv(6, 900, 506, 1020), 2); m.quad(sa, (FX, -46, 0), (FX, -37.6, 0), (FX, -37.6, 2.3), (FX, -46, 2.3), uv(6, 900, 506, 1020), 2); m.quad(brick, (47, -52, 0), (47, -46, 0), (47, -46, 2.9), (47, -52, 2.9), (0, 0, 2, 1)); m.quad(brick, (FX, -46, 0), (FX, -52, 0), (FX, -52, 2.95), (FX, -46, 2.95), (0, 0, 2, 1), 1.5); m.quad(brick, (FX, -52, 0), (13, -52, 0), (13, -52, 2.95), (FX, -52, 2.95), (0, 0, 3, 1), 2); m.quad(brick, (13, -46, 0), (FX, -46, 0), (FX, -46, 2.95), (13, -46, 2.95), (0, 0, 3, 1), 2); add(m)
objs += [bin_('prop_skip_court', 11.0, -3.0, 6, True)]

# --- props
def cone(m, x, y, z, s=1, lie=None):
    M0 = m.M.copy(); m.at(x, y, z); m.M = m.M @ (Matrix.Rotation(lie[0], 4, 'Z') @ Matrix.Rotation(math.radians(82), 4, 'Y') if lie else Matrix.Identity(4)); r = .19 * s; H = .72 * s; b = uv(520, 520, 760, 760); N_ = 8
    m.box(sa, -r * 1.35, -r * 1.35, 0, r * 1.35, r * 1.35, .04 * s, uv(262, 516, 330, 560))
    for i in range(N_):
        a0, a1 = 2 * math.pi * i / N_, 2 * math.pi * (i + 1) / N_; c0 = lambda a, q, h_: (math.cos(a) * q, math.sin(a) * q, h_); u0, u1 = (b[0] + (b[2] - b[0]) * k / N_ for k in (i, i + 1)); m.poly(sb, [c0(a0, r, .04 * s), c0(a1, r, .04 * s), c0(a1, r * .18, H), c0(a0, r * .18, H)], [(u0, b[1]), (u1, b[1]), (u1, b[3]), (u0, b[3])])
    m.M = M0
def litterbin(m, x, y, rot):
    m.at(x, y, .05, rot); f = uv(0, 0, 256, 512); t = uv(6, 516, 250, 634); w = .3; m.box(sa, -w, -w, 0, w, w, .98, f, f, t, skip='td'); q = .2
    for a, b, c, d in (((-w, -w), (w, -w), (q, -q), (-q, -q)), ((w, -w), (w, w), (q, q), (q, -q)), ((w, w), (-w, w), (-q, q), (q, q)), ((-w, w), (-w, -w), (-q, -q), (-q, q))): m.quad(sa, (*a, .98), (*b, .98), (*c, 1.09), (*d, 1.09), t)
    m.quad(sa, (-q, -q, 1.09), (q, -q, 1.09), (q, q, 1.09), (-q, q, 1.09), t)
m = Mesh('prop_litterbins'); litterbin(m, -8.22, 15.05, 8); litterbin(m, .75, -13.4, 4); litterbin(m, -8.3, -29, -3); add(m)
def bench(m, x, y, rot):
    m.at(x, y, .05, rot); bk = uv(10, 650, 240, 760)
    for a in (-.85, .85): m.box(sa, a - .04, -.28, 0, a + .04, -.2, .62, bk); m.box(sa, a - .04, .2, 0, a + .04, .28, .5, bk); m.box(sa, a - .04, -.28, .58, a + .04, .3, .64, bk)
    m.box(sa, -.92, -.3, .4, .92, .26, .46, wood(), wood(), wood(120)); m.quad(sa, (-.92, .22, .5), (.92, .22, .5), (.92, .36, 1.0), (-.92, .36, 1.0), wood(160)); m.quad(sa, (.92, .27, .5), (-.92, .27, .5), (-.92, .41, 1.0), (.92, .41, 1.0), wood(160)); m.quad(sa, (-.92, .36, 1.0), (.92, .36, 1.0), (.92, .41, 1.0), (-.92, .41, 1.0), wood(10))
m = Mesh('prop_benches'); bench(m, -8.95, 10.95, -90); bench(m, -8.75, -1.3, -90); bench(m, -8.95, -22, -90); bench(m, -8.95, 36, -90); add(m)
m = Mesh('prop_poles'); wdp = uv(262, 516, 330, 760)
for x, y, h in ((-8.27, 5.57, 8.35), (-8.27, -26, 8.6), (-8.27, 38, 8.4)): m.at(x, y, 0, 20); m.box(sa, -.11, -.11, 0, .11, .11, h, wdp, cut=2)
LAMPS = [(-8.43, y) for y in (30, -2.05, -34)] + [(20, -40), (30, 4)]
for x, y in LAMPS: s = 1 if x < 0 else 0; m.at(x, y, 0, 0); m.box(sa, -.05, -.05, 0, .05, .05, 5.3, uv(20, 780, 100, 890), cut=2); m.box(sa, 0, -.04, 5.26, .55, .04, 5.33, uv(20, 780, 300, 890)); m.box(sa, .3, -.12, 5.26, .72, .12, 5.38, uv(10, 520, 240, 630), bottom=(0, 0, .01, .01)); m.quad(lampg, (.33, .1, 5.25), (.69, .1, 5.25), (.69, -.1, 5.25), (.33, -.1, 5.25))
add(m)
HA = math.radians(8); HS = Matrix.Diagonal((.9, 1.2, 1, 1)); Hu, Hv = (math.cos(HA), math.sin(HA)), (-math.sin(HA), math.cos(HA)); HN = (-10.21, -14.21)                     # hut: near roof corner and axes from shot C
hut = lambda a, b: (HN[0] + Hu[0] * a + Hv[0] * b, HN[1] + Hu[1] * a + Hv[1] * b); m = Mesh('prop_kiosk').at(*hut(1.08, 1.44), .05, 8); m.M = m.M @ HS; side = uv(6, 776, 506, 890); pl = uv(6, 900, 506, 1020); w = 1.0; h = 1.98
m.box(sa, -w, -w, 0, w, -w + .06, h, side, cut=.9); m.box(sa, -.95, w - .06, 0, w, w, h, side, cut=.9)
for a, b in ((-w, -w), (-w, w - .12), (w - .12, -w), (w - .12, w - .12)): m.box(sa, a - .01, b - .01, 0, a + .13, b + .13, h, side)
m.quad(sb, (.75, w + .03, .45), (-.1, w + .03, .45), (-.1, w + .03, 1.55), (.75, w + .03, 1.55), uv(262, 772, 506, 1020)); m.quad(sb, (.3, -w - .03, .2), (.95, -w - .03, .2), (.95, -w - .03, 1.0), (.3, -w - .03, 1.0), uv(6, 772, 250, 1020))
m.box(sa, -w - .12, -w - .12, h, w + .12, w + .12, h + .17, pl, pl, skip='t'); m.box(sa, -1.2, -1.2, h + .17, 1.2, 1.2, h + .37, uv(520, 990, 1016, 1020), uv(520, 990, 1016, 1020), uv(520, 776, 1016, 1016), cut=.8); add(m)
m = Mesh('decal_scratch').at(*hut(1.08, 1.44), .05, 8); m.M = m.M @ HS; m.quad(T('cut_scratch', True), (-.6, -1.205, h + .18), (.45, -1.205, h + .18), (.45, -1.205, h + .36), (-.6, -1.205, h + .36)); add(m)
m = Mesh('prop_cones'); cone(m, -9.5, -11.95, 2.63, 1.08, lie=(math.radians(-2),)); cone(m, 11.9, ys - .4, 3.5, 1); cone(m, 32, -38, 0, 1); cone(m, 33.5, -36, 0, 1); cone(m, 1.4, 9.6, .05, 1); add(m)
m = Mesh('prop_bits'); can = uv(514, 770, 638, 894); gr_ = uv(644, 772, 764, 892)
def lay(x, y, z, rot): m.at(x, y, z, rot); m.M = m.M @ Matrix.Rotation(math.radians(90), 4, 'Y')
lay(-8.72, -12.95, 2.45, -8); cyl(m, sb, .05, .22, can); lay(-8.34, 12.0, .09, 70); cyl(m, sb, .04, .13, can); lay(19.67, 14.09, .04, 40); cyl(m, sb, .05, .17, can); m.at(-8.2, 11.4, .05); cyl(m, sb, .04, .13, can)
lay(1.2, -10.5, .09, 10); cyl(m, sb, .04, .13, can); m.at(.42, -21.92, 1.24); cyl(m, sb, .038, .17, gr_); m.at(.42, -21.92, 1.41); cyl(m, sb, .015, .09, gr_); m.at(15.9, 8.9, 0, 0); cyl(m, sa, .16, .3, uv(10, 650, 240, 760), 8, False); add(m)
m = Mesh('prop_cabinet').at(.12, -21.78, .05); kd, kw, kh = .4, .74, 1.13; fr = uv(262, 6, 634, 506); sd = uv(646, 6, 826, 506)              # grey cabinet, doors shut
m.box(sa, 0, -kw, 0, kd, 0, kh, sd, fr, uv(780, 520, 1010, 760), skip='l'); L = lambda a, b, z0, z1, r, x=0: m.quad(sa, (x, a, z0), (x, b, z0), (x, b, z1), (x, a, z1), r)
L(0, -kw, 0, kh, fr)
m.box(sa, -.04, -kw - .04, kh, kd + .04, .04, kh + .06, uv(780, 520, 1010, 560), uv(780, 520, 1010, 560), uv(780, 520, 1010, 760)); add(m)
m = Mesh('prop_clothesbank').at(-8.45, 23.85, .05, 180); bf, bs = uv(0, 0, 384, 512), uv(390, 4, 762, 508); w, d, h = 1.99, 1.75, 2.13; c = .3
P0 = [(0, .06), (0, 1.5), (c * 1.4, h), (d, h * .93), (d, .06)]                                                                              # side profile (y, z): sloped shoulder
m.quad(sb, (0, 0, .06), (w, 0, .06), (w, 0, 1.5), (0, 0, 1.5), (bf[0], bf[1], bf[2], bf[1] + (bf[3] - bf[1]) * .7), .6); m.quad(sb, (0, 0, 1.5), (w, 0, 1.5), (w, c * 1.4, h), (0, c * 1.4, h), (bf[0], bf[1] + (bf[3] - bf[1]) * .7, bf[2], bf[3]), .6)
m.quad(sb, (0, c * 1.4, h), (w, c * 1.4, h), (w, d, h * .93), (0, d, h * .93), bs, .8); m.quad(sb, (w, d, .06), (0, d, .06), (0, d, h * .93), (w, d, h * .93), bs, .8)
U = lambda y, z: (bs[0] + (bs[2] - bs[0]) * y / d, bs[1] + (bs[3] - bs[1]) * z / h); m.poly(sb, [(w, *p) for p in (P0[0], P0[4], P0[3], P0[2], P0[1])], [U(*p) for p in (P0[0], P0[4], P0[3], P0[2], P0[1])]); m.poly(sb, [(0, *p) for p in P0[::-1][:0] + [P0[4], P0[0], P0[1], P0[2], P0[3]]], [U(*p) for p in [P0[4], P0[0], P0[1], P0[2], P0[3]]]); add(m)
def heap(m, x, y, z, rx, ry, h, R, rot=0, n=9, seed=1, M_=None):
    r = random.Random(seed); m.at(x, y, z, rot); N_ = 14; ring = [[(math.cos(a) * rx * q * r.uniform(.72, 1.2), math.sin(a) * ry * q * r.uniform(.72, 1.2), max(.005, h * (1 - q ** 1.6) * r.uniform(.55, 1.25)) if q < 1 else .005) for a in [2 * math.pi * k / N_ for k in range(N_)]] for q in (1, .72, .4)]; top = (0, 0, h); UV = lambda p: (R[0] + (R[2] - R[0]) * min(1, max(0, .5 + p[0] / rx / 2.5)), R[1] + (R[3] - R[1]) * min(1, max(0, .5 + p[1] / ry / 2.5)))
    for a, b in ((0, 1), (1, 2)):
        for k in range(N_): P = [ring[a][k], ring[a][(k + 1) % N_], ring[b][(k + 1) % N_], ring[b][k]]; m.poly(M_ or sb, P, [UV(p) for p in P])
    for k in range(N_): P = [ring[2][k], ring[2][(k + 1) % N_], top]; m.poly(M_ or sb, P, [UV(p) for p in P])
m = Mesh('prop_clothes'); de, cl_ = uv(772, 4, 1020, 252), uv(772, 260, 1020, 508); heap(m, -9.05, 25.6, .05, .42, .26, .1, de, 20, seed=3); heap(m, -9.55, 24.55, .05, .62, .4, .3, cl_, 5, seed=5); heap(m, -10.35, 24.25, .05, .4, .24, .16, cl_, 40, seed=7); heap(m, -10.45, 25.15, .05, .5, .3, .07, cl_, -30, seed=9); heap(m, -8.8, 24.4, .05, .35, .25, .12, de, 10, seed=12); add(m)
m = Mesh('prop_boards'); 
def aboard(x, y, rot, r):
    m.at(x, y, .05, rot); w, h = .33, 1.02; fr_ = wood(30)
    for s in (1, -1): a = -.26 * s; P = [(-w, a, 0), (w, a, 0), (w, a * .1, h), (-w, a * .1, h)]; P = P if s > 0 else [P[1], P[0], P[3], P[2]]; m.quad(sb, *P, r); Z = lambda t: a * (1 - .9 * t) - .012 * s; 
    for x0_ in (-w - .03, w): [m.quad(sa, *(q if s > 0 else [q[1], q[0], q[3], q[2]]), fr_) for s in (1, -1) for q in [[(x0_, -.275 * s, 0), (x0_ + .03, -.275 * s, 0), (x0_ + .03, -.035 * s, h + .03), (x0_, -.035 * s, h + .03)]]]
aboard(3.0, -14.7, -13, uv(770, 514, 958, 766)); aboard(2.75, -29.95, 208, uv(770, 772, 958, 1022)); add(m)
m = Mesh('prop_sofa').at(17.95, 15.6, 0, 76); lf = uv(6, 516, 506, 766)
def pad(x0, y0, z0, x1, y1, z1, r=lf): m.box(sb, x0, y0, z0, x1, y1, z1, r, r, r)
pad(-1.05, -.45, .06, 1.05, .45, .4); pad(-1.05, .2, .4, 1.05, .5, .9); pad(-1.1, -.45, .1, -.82, .4, .62); pad(.82, -.45, .1, 1.1, .4, .62); pad(-.8, -.48, .4, .0, .2, .54); pad(.02, -.44, .38, .8, .2, .5); add(m)
m = Mesh('prop_extra_bags')
for (x, y), s in (((-8.5, 14.5), .24), ((12.9, -1.9), .24), ((13.4, -2.3), .2), ((1.9, 8.2), .24), ((2.4, 8.7), .2)):
    m.at(x, y, .05 if x < 5 else 0, random.uniform(0, 360)); R_ = [(.0, .8), (.35, 1.06), (.8, .9), (1.2, .55), (1.45, .16), (1.62, .3)]; N_ = 8; J = [[random.uniform(.88, 1.12) for _ in range(N_)] for _ in R_]; P = lambda i, j: (R_[i][1] * s * J[i][j % N_] * math.cos(j * 2 * math.pi / N_), R_[i][1] * s * J[i][j % N_] * math.sin(j * 2 * math.pi / N_), R_[i][0] * s)
    for i in range(5):
        for j in range(N_): m.poly(prop, [P(i, j), P(i, j+1), P(i+1, j+1), P(i+1, j)], [(.52 + .4 * a / N_, .03 + .42 * b / 5) for a, b in ((j, i), (j+1, i), (j+1, i+1), (j, i+1))])
add(m, smooth=True, weld=True); m = Mesh('prop_pizza2').at(-8.3, 13.85, .05, 24); m.box(prop, -.2, -.2, 0, .2, .2, .045, (.52, .6, .9, .64), top=(.005, .005, .495, .495)); add(m)
m = Mesh('decal_litter')                                                 # cigarette ends and rubble, flat cards
def flat(x, y, z, w, h, rot, r): m.at(x, y, z, rot); m.quad(litter, (-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0), r)
BU, RB = (0, .5, 1, 1), (0, 0, 1, .5)
for a in ((1.2, -20.9, .062, .55, .3, 20, BU), (4.3, -20.4, .062, .9, .45, 80, BU), (-10.9, 22.6, .062, .6, .35, 10, BU), (16.6, 10.6, .012, 1.4, .6, 74, RB), (12.6, -3.3, .012, 1.3, .55, 5, RB), (15.6, 12.2, .014, 1.2, .5, 100, RB) if 0 else (16.9, 11.9, .014, 1.1, .5, 70, RB), (11.8, -2.4, .014, 1.2, .5, 15, RB), (2.2, 9.4, .062, .9, .4, 50, RB), (2.0, -9.2, .062, .6, .3, 120, BU), (2.2, -31, .062, .6, .3, 30, BU)): flat(*a)
add(m); m = Mesh('decal_mugz'); rquad(m, mugz, -4.1, -.5, .75, 2.9, x=BX + .02, cut=1); add(m)

# --- panel van
m = Mesh('car_van').at(17.8, -7.8, 0, 90 + 14); L_, wd2, hh = 5.4, 1.0, 2.45; sX = lambda x, z: (x / L_, .5 + .5 * z / hh)               # local +X is the front
prof = [(0, .32), (5.38, .32), (5.42, .72), (5.3, 1.12), (4.72, 1.42), (3.95, 2.38), (3.7, 2.45), (.05, 2.45), (0, 2.3)]; bz = .87
for s in (1, -1): P = [(x, -s * wd2 * (1 if z < 1.5 else bz + (.13 * (2.45 - z) / .95)), z) for x, z in prof]; m.poly(van, P if s > 0 else P[::-1], [sX(*p) for p in prof] if s > 0 else [sX(*p) for p in prof][::-1])
def fr2(i, j, v0, v1):
    (xa, za), (xb, zb) = prof[i], prof[j]; wa, wb = (wd2 * (1 if z < 1.5 else bz + .13 * (2.45 - z) / .95) for z in (za, zb)); m.quad(van, (xa, -wa, za), (xa, wa, za), (xb, wb, zb), (xb, -wb, zb), (0, .5 - v0 / 1024, .5, .5 - v1 / 1024))
fr2(1, 2, 512, 400); fr2(2, 3, 400, 296); fr2(3, 4, 296, 262); fr2(4, 5, 262, 108)
rr = (.505, .255, .745, .495); m.quad(van, (3.95, -.9, 2.38), (3.95, .9, 2.38), (3.7, .87, 2.45), (3.7, -.87, 2.45), rr); m.quad(van, (.05, -.87, 2.45), (3.7, -.87, 2.45), (3.7, .87, 2.45), (.05, .87, 2.45), rr); m.quad(van, (0, 1, .32), (0, -1, .32), (0, -.89, 2.3), (0, .89, 2.3), rr)
for x in (.95, 4.45):
    for s in (1, -1):
        yo = -s * (wd2 + .01); n = 10; P = [(x + math.cos(2 * math.pi * k / n) * .36, yo, .36 + math.sin(2 * math.pi * k / n) * .36) for k in range(n)]; UVw = [(.875 + .12 * math.cos(2 * math.pi * k / n), .375 + .12 * math.sin(2 * math.pi * k / n)) for k in range(n)]; m.poly(van, P if s > 0 else P[::-1], UVw if s > 0 else UVw[::-1])
        for k in range(n): a, b = P[k], P[(k + 1) % n]; Qd = [a, (a[0], yo + s * .22, a[2]), (b[0], yo + s * .22, b[2]), b]; m.poly(van, Qd if s > 0 else Qd[::-1], [(.76, .26), (.77, .26), (.77, .27), (.76, .27)])
m.box(van, 4.55, -1.2, 1.35, 4.7, -1.0, 1.62, (.86, .36, .88, .38)); m.box(van, 4.55, 1.0, 1.35, 4.7, 1.2, 1.62, (.86, .36, .88, .38)); add(m)

# --- telegraph wires fanned from the poles
m = Mesh('prop_wires'); wr = uv(10, 650, 60, 700); P1, P2, P3 = (-8.27, 5.57, 8.2), (-8.27, -26, 8.45), (-8.27, 38, 8.25)
def wire(a, b, sag=.35, n=5, t=.013):
    p = [Vector(a).lerp(Vector(b), k / n) - Vector((0, 0, sag * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]
    for q, r_ in zip(p, p[1:]):
        for o in (Vector((0, 0, t)), Vector((r_ - q).cross(Vector((0, 0, 1))).normalized() * t)): c = [q - o, r_ - o, r_ + o, q + o]; m.quad(sa, *c, wr); m.quad(sa, *c[::-1], wr)
for y in (-.4, -5.5, -12, -19, 8.0, 13.5, 20): wire(P1, (3.33, y, 10.45))
for y in (-14, -24, -33): wire(P2, (3.33, y, 10.45))
for y in (28, 40): wire(P3, (3.33, y, 10.45))
wire(P1, P2, 1.1, 8); wire(P1, P3, 1.1, 8); add(m)

# --- trees and towers
m = Mesh('kit_edges'); hb = uv(6, 900, 506, 1020); tbk = 1 / 2.9
def hoard(a, b, h=2.4, n=4):
    for i in range(n): p, q = [tuple(a[k] + (b[k] - a[k]) * t / n for k in (0, 1)) for t in (i, i + 1)]; m.quad(sa, (*p, 0), (*q, 0), (*q, h), (*p, h), hb, 1.6)
hoard((-19.8, 60.2), (3.4, 60.2), n=5); hoard((47.9, -52), (47.9, -63.5), n=3)
m.quad(brick, (FX, 62, 0), (FX, 43.5, 0), (FX, 43.5, 2.6), (FX, 62, 2.6), (0, 0, 18.5 * tbk, 2.6 * tbk), 2); m.box(sa, FX - .04, 43.5, 2.6, FX + .3, 62, 2.68, uv(520, 776, 1016, 900)); add(m)
m = Mesh('prop_parkrail')
for a, b in (((-19.8, 60), (-19.8, -63.4)), ((-19.8, -63.4), (47.9, -63.4))): L_ = math.dist(a, b); m.quad(rail, (*a, 0), (*b, 0), (*b, 1.35), (*a, 1.35), (0, 0, L_ / 1.4, 1), 4)
add(m); m = Mesh('kit_ground_north'); g(grass, -48, Y1, 48, 130, .02, 2.2, 12); g(grass, FX, 43.5, 48, Y1, .02, 2.2, 8); add(m)
def tree(name, x, y, r, z0, z1, M_, tr=.2, R=(0, 0, 1, 1), n=4):
    far_ = n == 3; m = Mesh(name).at(x, y, 0, random.uniform(0, 45)); treelib.grow(m, T('bark'), treec, 0, 0, z1, r, z0 + (z1 - z0) * (.2 if far_ else .08), int(x * 13 + y * 7) % 9973, 5 if far_ else 13, 1 if far_ else 2, size=r * .74 if far_ else 2.3, sides=4 if far_ else 8, tr=.17 if far_ else .30, inner=2 if far_ else 8); add(m)
for i, (x, y, r, a, b) in enumerate([(-15.0, 9.5, 4.3, 3.0, 17), (-15.0, -4.3, 4.6, 2.8, 15), (-15.4, -20, 4.2, 2.8, 13), (-18, -34, 4.6, 2.6, 14), (-15.5, 30, 4.2, 3, 13), (-22, 18, 5, 3, 14), (-24, -10, 5, 3, 14), (-16, 48, 4.5, 3, 13)]): tree('tree_big_%d' % i, x, y, r, a, b, treec)
LR = (.505, .005, .995, .495); [tree('tree_far_%d' % i, x, y, r, .6, h, leaf, .15, LR, 3) for i, (x, y, r, h) in enumerate([(-10, -68, 3.4, 10), (12, -67, 3.2, 9.5), (16, -67, 3, 11), (6.5, -67, 3, 9), (22, -67, 3.2, 10), (29, -67, 3.4, 9.5), (-3, -72, 3.4, 9), (20, -72, 3.6, 10.5), (36, -67, 3, 10), (-16, -72, 3.6, 10), (27, 38, 2.6, 8.5), (40, 40, 3, 9), (-10, 70, 3.4, 10), (-3, 76, 3.2, 9.5), (4, 70, 3.2, 10.5), (9, 53, 3, 9), (15, 60, 3.2, 10), (-18, 74, 3.4, 9.5)])]
def slabtower(name, t, x, y, rot, w, d, h, rep=1):
    m = Mesh(name).at(x, y, 0, rot); M_ = T(t); w /= 2; d /= 2; q = lambda a, b, r: m.quad(M_, (*a, 0), (*b, 0), (*b, h), (*a, h), r)
    q((-w, -d), (w, -d), (0, 0, 1, rep)); q((w, -d), (w, d), (.0, 0, .6, rep)); q((w, d), (-w, d), (1, 0, 0, rep)); q((-w, d), (-w, -d), (.4, 0, 1, rep)); add(m)
slabtower('far_tower_1', 'glow_tower_a', 1.2, -101, 8, 15.5, 12, 45); slabtower('far_tower_2', 'glow_tower_b', 27, -150, 12, 19, 16, 45); slabtower('far_tower_3', 'glow_tower_b', -70, 95, 25, 17, 14, 48); slabtower('far_tower_4', 'glow_tower_a', -20, 125, -8, 16, 14, 45)

laundroom(28.5, 21)

# --- light that belongs to this place
def light(kind, name, loc, e, col, **k):
    l = bpy.data.lights.new(name, kind); l.energy = e; l.color = col; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new(name, l); o.location = loc; bpy.context.collection.objects.link(o); return o
o = light('SPOT', 'wall_light', (lx, W - .55, lz - .1), 9, (1, .95, .50), spot_size=math.radians(120), spot_blend=1, shadow_soft_size=.08); o.rotation_euler = (math.radians(12), 0, 0); light('POINT', 'wall_fill', (lx, W - 2.3, 1.6), 15, (1, .96, .52), shadow_soft_size=.5)
SOD = (1, .77, .17)
def down(name, x, y, z, e, col, r=.3, a=158): light('SPOT', name, (x, y, z), e, col, spot_size=math.radians(a), spot_blend=.5, shadow_soft_size=r)
for x, y in LAMPS: down('lamp', x + .5, y, 5.1, 150 if x < 0 else 1100, SOD if x < 0 else (1, .84, .42))
for x, y, e, c in ((-5.2, 4.5, 190, SOD), (-4.2, -10.5, 210, (1, .8, .32)), (-3.6, -21, 230, (1, .9, .62)), (-9.6, 17, 70, SOD), (-4, -44, 200, SOD), (-5, 46, 150, SOD)): down('street_fill', x, y, 5.6, e, c, .5)
for y, z, e, c in ((-3.75, 2.3, 26, (1, .93, .55)), (-10.5, 2.1, 90, (.86, 1, .97)), (-19, 2.2, 110, (1, .93, .84)), (-26.2, 2.2, 95, (1, .88, .74)), (-34, 2.2, 90, (.9, .97, 1)), (18, 2.1, 95, (1, .95, .88)), (25, 2.1, 95, (1, .95, .88)), (33.7, 2.1, 40, (1, .9, .6)), (41, 2.1, 40, (1, .84, .5))): light('POINT', 'shop', (1.3, y, z), e * .24, c, shadow_soft_size=.6); down('shop_down', 1.0, y, 3.3, e * .85, c, .5, 165)
down('court_pool', 19.5, 5, 6.2, 850, (1, .84, .36), .8, 125)
for p_, e_, c_, r_ in SHOPL:
    if r_ > 1: light('AREA', 'shoptube', p_, e_, c_, shape='RECTANGLE', size=2.6, size_y=1.3)
    else: light('POINT', 'shopspot', p_, e_, c_, shadow_soft_size=.12)
light('POINT', 'vape_in', (4.2, -18.8, 2.5), 26, (.92, .95, 1), shadow_soft_size=.4)
light('POINT', 'neon', (4.3, -16, 2.4), 5, (.6, .5, 1), shadow_soft_size=.3)
for x0, x1, y in ((4.5, 6.15, 27.25), (7.9, 9.55, 27.25), (4.5, 6.15, 23.6), (7.9, 9.55, 23.6)): light('AREA', 'tube', ((x0 + x1) / 2, y, 3.4), 26, (.86, 1, .93), shape='RECTANGLE', size=1.65, size_y=.3)
[light('AREA', 'tube', (5.18, y, 2.84), 20, (.86, 1, .93), shape='RECTANGLE', size=.3, size_y=1.65) for y in (19.28, 16.92)]
light('AREA', 'court_sky', (33, -8, 16), 2100, (.78, .95, 1), shape='RECTANGLE', size=34, size_y=74)
wl.visible_shadow = False
for o in objs:
    if o.name.startswith(('prop_fence', 'prop_wires', 'prop_weeds', 'decal', 'glow', 'prop_railing', 'prop_parkrail')): o.visible_shadow = False; o.visible_diffuse = False
if 'nobake' not in sys.argv: bake(objs, 64); treelib.settle(objs)
os.makedirs(HERE + '/blend', exist_ok=True); bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=HERE + '/blend/shot_e.blend')
PJ = {}                                                                  # floor plans for the game, in the estate's own axes: x = Blender X, z = -Blender Y
for k_, s in PLANS.items():
    M_ = s.B; W2 = lambda x, y: (lambda v: (round(v[0], 3), round(-v[1], 3)))(M_ @ Vector((x, y, 0))); sol_ = []
    for x0, y0, x1, y1, z0, z1 in s.solids: (a, b), (c, d) = W2(x0, y0), W2(x1, y1); sol_.append([min(a, c), min(b, d), max(a, c), max(b, d), round(z0 + .05, 2), round(z1 + .05, 2)])
    man = lambda q: [*W2(q[0], q[1]), q[2] - 90, q[3]]; (a, b), (c, d) = W2(0, 0), W2(s.W, s.D); PJ[k_] = dict(box=[min(a, c), min(b, d), max(a, c), max(b, d)], door=[*W2(s.dx + s.dw / 2, 0), s.dw], solids=sol_, keeper=man(s.keeper), guest=man(s.guest), leaves=[g.side for g in s.doors], lights=[[round(v, 2) for v in (*(lambda q: (q[0], q[2], -q[1]))(M_ @ Vector(l[:3])), l[3], *l[4])] for l in s.lights if l[5] > .13])
open(os.path.normpath(HERE + '/../../js/data/estate-shops.js'), 'w').write('// written by tools/blender/shot_e.py\nexport default ' + json.dumps(PJ, separators=(',', ':')) + ';\n')
export(objs, os.path.normpath(HERE + '/../../assets/estate/estate.glb')); print('OBJS', len(objs))
