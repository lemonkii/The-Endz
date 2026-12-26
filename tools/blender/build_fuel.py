"""BRIMFUL, the petrol station on the corner of Abbey Street and Neckinger Street, with its shop, TANKS A LOT, and the fox.
Axes: x along Abbey Street as you look at the place from the road, y away from the road, z up; 0,0 is shots_fit.py PL['F'], on the middle line of the street.
blender -b --factory-startup --python build_fuel.py [-- nobake] -> assets/london/fuel.glb, js/data/fuel.js (walls, lights, people) and fuel_plan.json for the city's own plan"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; import shopkit as SK, scans as SC; reset(); T = SK.T_; QUICK = 'nobake' in sys.argv; SOL = []; LIT = []; CARS = []
X0, X1, Y0, Y1 = -15., 19., 7.5, 36.                       # the plot; the two dropped kerbs run from it to the road
IN_, OUT_, YR = (-6.8, -.8), (10.4, 16.4), 3.36; PLACE = [475.8, 881.7, -14.4]      # where 0,0 is on the map (x, z) and which way the street runs there, degrees
SX0, SX1, SY, SD, HC = -5., 7., 27., 6.8, 2.78             # the shop room: left, right, front, depth, ceiling
BY1, H0, HT = 36., 3.3, 12.9                               # the building: back, top of the ground floor, roof
G = .05
def solid(x0, y0, x1, y1, z0, z1, r=0): SOL.append([round(v, 3) for v in ((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, math.radians(r), z0, z1)])
def lamp(x, y, z, e, c, r=.15, game=0, kind='POINT', rot=None, **k):
    l = bpy.data.lights.new('l', kind); l.energy = e; l.color = c; l.shadow_soft_size = r if kind != 'AREA' else 0; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new('l', l); o.location = (x, y, z); bpy.context.collection.objects.link(o)
    if rot: o.rotation_euler = rot
    if game: LIT.append([round(v, 2) for v in (x, y, z, e * game, *c)] + [1 if kind != 'POINT' or z > 3.4 else 0])
def pq(m, t, pts, k=2.6, cut=1.2):
    """a flat piece whose picture is laid by where it stands, k metres to a repeat"""
    a, b, c, d = map(Vector, pts); n = (b - a).cross(d - a); ax = max(range(3), key=lambda i: abs(n[i])); uv = (lambda p: (p.y / k, p.z / k)) if ax == 0 else (lambda p: (p.x / k, p.z / k)) if ax == 1 else (lambda p: (p.x / k, p.y / k))
    nu = max(1, math.ceil(max((b - a).length, (c - d).length) / cut)); nv = max(1, math.ceil(max((d - a).length, (c - b).length) / cut)); P = lambda i, j: a.lerp(b, i / nu).lerp(d.lerp(c, i / nu), j / nv)
    for i in range(nu):
        for j in range(nv): q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; m.poly(T(t), q, [uv(p) for p in q])
def wall(m, a, b, z0, z1, t='fuel_wall', k=2.6, cut=1.2): pq(m, t, ((*a, z0), (*b, z0), (*b, z1), (*a, z1)), k, cut)      # seen from the right as you go from a to b
cell = lambda i, a=0, b=0, c=1, d=1: SK.sub(SK.sq(i, 4, .003), a, b, c, d)
CREAM, TEAL, ORNG, DARK, STEEL, YELL, CONE, RED = [cell(i, a, b, a + .5, b + .5) for i in (12, 13) for b, a in ((.5, 0), (.5, .5), (0, 0), (0, .5))]; CREAM, TEAL, ORNG, DARK, STEEL, YELL, CONE, RED = [SK.sub(r, .12, .12, .88, .88) for r in (CREAM, TEAL, ORNG, DARK, STEEL, YELL, CONE, RED)]
WOOD, CLOTH = cell(14), cell(15); B = T('fuel_bits'); GL = T('glow_fuel'); g_ = lambda x0, y0, x1, y1: (x0 / 512 + .002, 1 - y1 / 512 + .002, x1 / 512 - .002, 1 - y0 / 512 - .002)
FASC, NAME, BRAND, PRICE, PANEL, HEAD, AMB = g_(0, 0, 512, 72), g_(0, 72, 512, 160), g_(0, 160, 256, 248), g_(0, 248, 256, 512), g_(256, 160, 384, 288), g_(256, 288, 512, 352), g_(400, 176, 496, 272)
def bx(m, r, x0, y0, z0, x1, y1, z1, skip='', cut=0): m.box(B, x0, y0, z0, x1, y1, z1, r, skip=skip, cut=cut)
def sign(m, mt, r, x0, x1, y, z0, z1): m.quad(mt, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), r)          # faces the road

# ------------------------------------------------------------------ ground. The part under the canopy stays dry
gr = Mesh('fuel_ground'); CX0, CX1, CY0, CY1, CZ = -8., 12., 12., 24.6, 4.62
def floor(x0, y0, x1, y1, t): pq(gr, t, ((x0, y0, G), (x1, y0, G), (x1, y1, G), (x0, y1, G)), 6., 1.5)
floor(X0, Y0, X1, CY0, 'ground_fore'); floor(X0, CY0, CX0, CY1, 'ground_fore'); floor(CX1, CY0, X1, CY1, 'ground_fore'); floor(CX0, CY0, CX1, CY1, 'fore_dry'); floor(X0, CY1, X1, SY, 'ground_fore')
for a, b in (IN_, OUT_):                                   # the dropped kerb, sloping from the road up to the forecourt
    pq(gr, 'ground_fore', ((a, YR, -.08), (b, YR, -.08), (b, YR + 1.1, G), (a, YR + 1.1, G)), 6., 1.5); floor(a, YR + 1.1, b, Y0, 'ground_fore')
dm = Mesh('fuel_ground_paint')                             # arrows and a hatched box, painted on
def dq(pts, c=CREAM): dm.poly(B, [(x, y, G + .008) for x, y in pts], [(c[0], c[1]), (c[2], c[1]), (c[2], c[3]), (c[0], c[3])][:len(pts)])
for x, s in ((-3.8, 1), (13.4, -1)): y = 8.9 if s > 0 else 11.2; dq([(x - .07, min(y, y + s * 1.4)), (x + .07, min(y, y + s * 1.4)), (x + .07, max(y, y + s * 1.4)), (x - .07, max(y, y + s * 1.4))]); dq([(x - .32 * s, y + s * 1.4), (x + .32 * s, y + s * 1.4), (x, y + s * 2.3)])
for k in range(9): x = -4.4 + k * 1.2; dq([(x, 25.6), (x + .12, 25.6), (x + .82, 26.7), (x + .70, 26.7)], YELL)
for y in (25.5, 26.7): dq([(-5, y), (7, y), (7, y + .1), (-5, y + .1)], YELL)

# ------------------------------------------------------------------ the building: shop below, two and a half floors of tired offices above
m = Mesh('fuel_main')
wall(m, (X0, SY), (SX0, SY), G - .1, H0); wall(m, (SX1, SY), (X1, SY), G - .1, H0); wall(m, (X1, SY), (X1, BY1), G - .1, H0); wall(m, (X1, BY1), (X0, BY1), G - .1, H0); wall(m, (X0, BY1), (X0, SY), G - .1, H0)
O0, O1 = SY + .35, BY1                                     # the offices stand back a little, on a ledge
def off(a, b): L = math.dist(a, b); n = max(1, round(L / 6.8)); [m.quad(T('lit_fueloff'), (*[a[k] + (b[k] - a[k]) * i / n for k in (0, 1)], H0 + .22 + z), (*[a[k] + (b[k] - a[k]) * (i + 1) / n for k in (0, 1)], H0 + .22 + z), (*[a[k] + (b[k] - a[k]) * (i + 1) / n for k in (0, 1)], H0 + .22 + z + h), (*[a[k] + (b[k] - a[k]) * i / n for k in (0, 1)], H0 + .22 + z + h), (0, 1 - v, 1, 1), 1.7) for i in range(n) for z, h, v in ((0, 3.1, .5), (3.1, 6.2, 1))]
off((X0, O0), (X1, O0)); off((X1, O0), (X1, O1)); off((X1, O1), (X0, O1)); off((X0, O1), (X0, O0)); m.box(T('fuel_wall'), X0 - .12, SY - .12, H0, X1 + .12, BY1 + .12, H0 + .22, (0, 0, 13, .09), (0, 0, 3.5, .09), (0, 0, 13, 3.5), skip='')
ZR = H0 + .22 + 9.3
m.box(T('fuel_wall'), X0 - .1, O0 - .1, ZR, X1 + .1, O1 + .1, ZR + .5, (0, 0, 13, .2), (0, 0, 3.4, .2), skip='td'); wall(m, (X1, O0 + .2), (X0, O0 + .2), ZR, ZR + .5); wall(m, (X0, O1 - .2), (X1, O1 - .2), ZR, ZR + .5); wall(m, (X0 + .2, O0), (X0 + .2, O1), ZR, ZR + .5); wall(m, (X1 - .2, O1), (X1 - .2, O0), ZR, ZR + .5)
[pq(m, 'fuel_wall', ((a, c, ZR + .5), (b, c, ZR + .5), (b, d, ZR + .5), (a, d, ZR + .5))) for a, b, c, d in ((X0 - .1, X1 + .1, O0 - .1, O0 + .2), (X0 - .1, X1 + .1, O1 - .2, O1 + .1), (X0 - .1, X0 + .2, O0 + .2, O1 - .2), (X1 - .2, X1 + .1, O0 + .2, O1 - .2))]; pq(m, 'felt', ((X0, O0, ZR + .02), (X1, O0, ZR + .02), (X1, O1, ZR + .02), (X0, O1, ZR + .02)), 5, 4)
for x, y, w, d, h in ((-9, 32, 3.2, 2.4, 2.3), (4, 31, 1.6, 1.2, 1.1), (6.4, 31, 1.6, 1.2, 1.1)): m.box(T('fuel_wall'), x, y, ZR, x + w, y + d, ZR + h, (0, 0, w / 2.6, h / 2.6), skip='d'); solid(x, y, x + w, y + d, ZR - .1, ZR + h)
solid(X0, SY, SX0 - .02, BY1, 0, ZR + .02); solid(SX1 + .02, SY, X1, BY1, 0, ZR + .02); solid(SX0 - .02, SY + SD + .03, SX1 + .02, BY1, 0, ZR + .02); solid(SX0 - .02, SY - .05, SX1 + .02, SY + SD + .03, HC + .06, ZR + .02)
for a, b, c, d in ((X0 - .1, O0 - .1, X1 + .1, O0 + .2), (X0 - .1, O1 - .2, X1 + .1, O1 + .1), (X0 - .1, O0, X0 + .2, O1), (X1 - .2, O0, X1 + .1, O1)): solid(a, b, c, d, ZR, ZR + .5)
# posters, the cash machine, hours, a cupboard door, a drain pipe
def poster(i, x, z, w, h, fr=TEAL): bx(m, fr, x - .05, SY - .05, z - .05, x + w + .05, SY, z + h + .05, skip='b'); sign(m, B, cell(i), x, x + w, SY - .056, z, z + h)
poster(10, -13.6, 1.15, .95, 1.25); poster(7, -11.6, 1.2, .9, .9, DARK); bx(m, STEEL, -9.6, SY - .07, G, -8.6, SY, 2.2, skip='b'); bx(m, DARK, -8.82, SY - .12, 1.0, -8.72, SY - .07, 1.16); poster(4, 9.2, .72, 1.25, 1.5, YELL); lamp(9.8, SY - .7, 2.5, 26, (.5, .8, 1), .1); poster(11, 12.6, 1.1, .9, 1.15); bx(m, STEEL, 16.2, SY - .12, G, 16.34, SY, H0, 'b'); poster(5, 7.35, 1.25, .85, .85, DARK)
for x in (-14.2, 14.9): SC.put(m, T('ph_cam'), 'cam', x, SY - .28, 2.72, 0)        # cameras that are not plugged in
# ---- the shop front: a teal board with the name, glass from knee height, sliding doors
bx(m, TEAL, SX0 - .1, SY - .34, 2.62, SX1 + .1, SY + .02, H0 - .02, skip='b'); sign(m, GL, NAME, SX0 + .3, SX1 - 7.1 + 1.6, SY - .347, 2.65, H0 - .05); m.quad(GL, (SX1 - 5.3, SY - .347, 2.65), (SX1 + .1, SY - .347, 2.65), (SX1 + .1, SY - .347, H0 - .05), (SX1 - 5.3, SY - .347, H0 - .05), g_(0, 72, 40, 160))
DX0, DX1 = -2.9, -1.1; FR = STEEL
for x in (SX0, -3.96, DX0 - .06, DX1, .54, 2.12, 3.7, 5.2, SX1 - .06): bx(m, FR, x, SY - .04, G, x + .06, SY + .06, 2.64, 'td'); solid(x, SY - .04, x + .06, SY + .06, 0, 2.7)
for a, b in ((SX0 + .06, -3.96), (-3.9, DX0 - .06), (DX1 + .06, .54), (.60, 2.12), (2.18, 3.7), (3.76, 5.2)):
    bx(m, FR, a, SY - .03, G, b, SY + .05, .16, 'd'); m.quad(T('glass_panel'), (a, SY, .16), (b, SY, .16), (b, SY, 2.62), (a, SY, 2.62)); solid(a, SY - .03, b, SY + .05, 0, 2.7)
bx(m, TEAL, 5.26, SY - .06, G, SX1 - .06, SY + .06, 1.02); m.quad(T('glass_panel'), (5.26, SY, 1.02), (SX1 - .06, SY, 1.02), (SX1 - .06, SY, 2.62), (5.26, SY, 2.62)); bx(m, STEEL, 5.7, SY - .26, 1.0, 6.5, SY + .10, 1.05); solid(5.26, SY - .06, SX1 - .06, SY + .06, 0, 2.7); solid(5.7, SY - .26, 6.5, SY, .95, 1.05)
sign(m, B, cell(6), -.92, -.44, SY - .012, 1.35, 1.83); lamp(-1, SY - .8, 2.55, 60, (1, .93, .78), .3, .6); lamp(4, SY - .8, 2.55, 44, (1, .93, .78), .3, .6)
# a rack of things nobody buys at a petrol station, except everybody
for x, st in ((1.0, 'fruit'), (2.3, 'veg')): bx(m, DARK, x, SY - .62, G, x + 1.2, SY - .12, .52); Mg, r = SK.stock(st); m.quad(Mg, (x + .02, SY - .60, .52), (x + 1.18, SY - .60, .52), (x + 1.18, SY - .40, .80), (x + .02, SY - .40, .80), SK.sub(r, 0, 0, 1, .74))
solid(1.0, SY - .62, 3.5, SY - .12, 0, .8)
drs = []
for k, (a, b) in enumerate(((DX0, (DX0 + DX1) / 2), ((DX0 + DX1) / 2, DX1))):
    d = Mesh('fuel_door_%d' % k); d.M = Matrix.Identity(4); w = b - a
    for q in ((0, 0, .05, 2.54), (w - .05, 0, w, 2.54)): d.box(B, q[0], -.02, .07, q[2], .02, 2.6, FR, skip='td')
    for z in (.07, 2.54): d.box(B, .05, -.02, z, w - .05, .02, z + .06, FR, skip='lr')
    d.quad(T('glass_panel'), (.05, 0, .13), (w - .05, 0, .13), (w - .05, 0, 2.54), (.05, 0, 2.54)); o = d.build(); o.location = (a, SY + .09, 0); drs.append(o)

# ------------------------------------------------------------------ canopy, islands, pumps
bx(m, CREAM, CX0, CY0, CZ, CX1, CY1, CZ + .92, skip='fblrd'); pq(m, 'fuel_soffit', ((CX0, CY1, CZ), (CX1, CY1, CZ), (CX1, CY0, CZ), (CX0, CY0, CZ)), 2.4, 1.0); solid(CX0, CY0, CX1, CY1, CZ, CZ + .92)
for a, b, w in (((CX0, CY0), (CX1, CY0), 20), ((CX1, CY0), (CX1, CY1), 12.6), ((CX1, CY1), (CX0, CY1), 20), ((CX0, CY1), (CX0, CY0), 12.6)):
    n = round(w / 5); P = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for i in range(n): m.quad(GL, (*P(i / n), CZ), (*P((i + 1) / n), CZ), (*P((i + 1) / n), CZ + .92), (*P(i / n), CZ + .92), FASC)
    q, r = P(.5 - 1.6 / w), P(.5 + 1.6 / w); dx, dy = (b[1] - a[1]) / w * .012, -(b[0] - a[0]) / w * .012; m.quad(GL, (q[0] + dx, q[1] + dy, CZ), (r[0] + dx, r[1] + dy, CZ), (r[0] + dx, r[1] + dy, CZ + .92), (q[0] + dx, q[1] + dy, CZ + .92), BRAND)
PL_ = [(x, y) for x in (-4.6, 2, 8.6) for y in (15.4, 21.2)]
for x, y in PL_: bx(m, CREAM, x - .52, y - .52, CZ - .07, x + .52, y + .52, CZ, 't'); m.quad(GL, (x - .45, y + .45, CZ - .074), (x + .45, y + .45, CZ - .074), (x + .45, y - .45, CZ - .074), (x - .45, y - .45, CZ - .074), PANEL); lamp(x, y, CZ - .14, 560, (1, .80, .46), .3, .36, 'SPOT', spot_size=2.75, spot_blend=.8); lamp(x, y, CZ - .9, 40, (1, .82, .52), .5)
PU = T('fuel_pump'); PFACE, PSIDE = (.003, .002, 309.4 / 512, .998), (310.6 / 512, .002, 461.4 / 512, .998); HOSES = (.1175, .3825, .613, .8961)      # the pump's face is one real photograph; the hoses hang from where its nozzles end
def island(y, n0):
    x0, x1 = -4.6, 8.6; P = [(x0, y - .55), (x1, y - .55), (x1 + .42, y - .25), (x1 + .42, y + .25), (x1, y + .55), (x0, y + .55), (x0 - .42, y + .25), (x0 - .42, y - .25)]
    for a, b in zip(P, P[1:] + P[:1]): wall(m, a, b, G - .02, G + .16, 'kerb' if os.path.exists(HERE + '/tex/kerb.png') else 'fuel_wall', 1.5)
    pq(m, 'fuel_wall', [(x0, y - .55, G + .16), (x1, y - .55, G + .16), (x1, y + .55, G + .16), (x0, y + .55, G + .16)], 2.6); [m.poly(T('fuel_wall'), [(q[0], q[1], G + .16) for q in L], [(q[0] / 2.6, q[1] / 2.6) for q in L]) for L in ([P[1], P[2], P[3], P[4]], [P[5], P[6], P[7], P[0]])]; solid(x0 - .42, y - .55, x1 + .42, y + .55, 0, G + .16)
    for i, x in enumerate((-2.6, 5.2)):                    # a pump: a face each side
        z = G + .16; m.box(PU, x, y - .24, z, x + .98, y + .24, z + 1.62, PSIDE, skip='fbtd', cut=.8); [m.quad(PU, *p, PFACE, .8) for p in (((x, y - .24, z), (x + .98, y - .24, z), (x + .98, y - .24, z + 1.62), (x, y - .24, z + 1.62)), ((x + .98, y + .24, z), (x, y + .24, z), (x, y + .24, z + 1.62), (x + .98, y + .24, z + 1.62)))]; bx(m, TEAL, x - .03, y - .27, z + 1.62, x + 1.01, y + .27, z + 1.80); solid(x - .03, y - .27, x + 1.01, y + .27, 0, z + 1.8)
        n = n0 + i * 2
        for sd in (-1, 1):                                 # nozzles in their boots, a hose hanging from each: modelled, not drawn
            for k in range(4):
                nx = x + .98 * (HOSES[k] if sd < 0 else 1 - HOSES[k]); fy = y + sd * .24; O = lambda dx, dy, dz: Vector((nx + dx, fy + sd * dy, z + dz)); w_ = 1
                H_ = [O(0, -.01, .40), O(0, .06, .32), O(.0, .12, .20), O(.02, .15, .09), O(.06, .13, .035), O(.10, .07, .06), O(.11, -.01, .16)]; fine = [H_[j].lerp(H_[j + 1], t) for j in range(6) for t in (0, .5)] + [H_[-1]]
                for p, q in zip(fine, fine[1:]):
                    d_ = (q - p).normalized(); s1 = d_.cross(Vector((1, 0, 0))).normalized() * .014; s2 = Vector((1, 0, 0)) * .014
                    for j in range(4): c_ = [s1, s2, -s1, -s2]; m.quad(B, tuple(p + c_[j]), tuple(q + c_[j]), tuple(q + c_[(j + 1) % 4]), tuple(p + c_[(j + 1) % 4]), DARK)
        bx(m, STEEL, x + 1.10, y - .14, z, x + 1.14, y - .10, z + 1.0, 'd'); bx(m, CREAM, x + 1.03, y - .19, z + .98, x + 1.21, y - .03, z + 1.24); bx(m, DARK, x + 1.05, y - .195, z + 1.0, x + 1.19, y - .025, z + 1.04)          # paper towels
    x = 2 + (-.25); bx(m, cell(2), x - 2.3, y - .30, G + .16, x - .55, y + .30, G + .92, skip='lrd'); [m.quad(B, *p, cell(3)) for p in (((x - 2.3, y + .3, G + .16), (x - 2.3, y - .3, G + .16), (x - 2.3, y - .3, G + .92), (x - 2.3, y + .3, G + .92)), ((x - .55, y - .3, G + .16), (x - .55, y + .3, G + .16), (x - .55, y + .3, G + .92), (x - .55, y - .3, G + .92)))]; solid(x - 2.3, y - .3, x - .55, y + .3, 0, G + .92)
    for x in (-4.3, 8.0): bx(m, STEEL, x, y - .15, G + .16, x + .30, y + .15, CZ, 'td', 1.5); solid(x, y - .15, x + .3, y + .15, 0, CZ); bx(m, DARK, x - .02, y - .34, 2.5, x + .32, y - .15, 2.54); sign(m, GL, BRAND, x - .34, x + .64, y - .36, 2.55, 2.9); m.quad(GL, (x + .64, y - .35, 2.55), (x - .34, y - .35, 2.55), (x - .34, y - .35, 2.9), (x + .64, y - .35, 2.9), BRAND)
    for x in (x0 - .30, x1 + .26):                          # steel hoops guard both ends
        for yy in (y - .30, y + .24): bx(m, YELL, x, yy, G + .16, x + .06, yy + .06, G + .95, 'td')
        bx(m, YELL, x, y - .30, G + .92, x + .06, y + .30, G + .98, ''); bx(m, DARK, x - .003, y - .10, G + .915, x + .063, y + .10, G + .985, '')
    bx(m, RED, 6.9, y - .14, G + .16, 7.2, y + .14, G + .86); solid(6.9, y - .14, 7.2, y + .14, 0, 1)                       # sand bucket
island(15.4, 1); island(21.2, 5)
# ---- price board by the way out, air and water by the fence, low walls round the edge
bx(m, STEEL, 17.35, 8.5, G, 17.47, 8.62, 1.2); bx(m, STEEL, 18.35, 8.5, G, 18.47, 8.62, 1.2); bx(m, TEAL, 17.0, 8.42, 1.1, 18.8, 8.70, 4.1, skip='fb'); sign(m, GL, PRICE, 17.0, 18.8, 8.42, 1.1, 4.1); m.quad(GL, (18.8, 8.70, 1.1), (17.0, 8.70, 1.1), (17.0, 8.70, 4.1), (18.8, 8.70, 4.1), PRICE); solid(17.0, 8.42, 18.8, 8.7, 0, 4.1); lamp(17.9, 7.4, 2.4, 44, (.6, .95, .85), .4, .45)
def low(a, b, h=.62, t=.24):
    x0, x1, y0, y1 = min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]); (x0, x1) = (x0 - t / 2, x1 + t / 2) if x0 == x1 else (x0, x1); (y0, y1) = (y0 - t / 2, y1 + t / 2) if y0 == y1 else (y0, y1)
    for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): wall(m, p, q, G - .1, G + h, 'shop_brick', 1.1)
    pq(m, 'fuel_wall', ((x0, y0, G + h), (x1, y0, G + h), (x1, y1, G + h), (x0, y1, G + h))); solid(x0, y0, x1, y1, 0, G + h)
low((X0 + .13, 7.5), (X0 + .13, SY)); low((X1 - .13, 7.5), (X1 - .13, SY)); low((X0 + .26, 7.63), (IN_[0] - .3, 7.63)); low((OUT_[0] - .3, 7.63), (IN_[1] + .3, 7.63)); low((OUT_[1] + .3, 7.63), (X1 - .26, 7.63))
bx(m, TEAL, 18.0, 23.2, G, 18.55, 23.85, 1.5, skip='l'); m.quad(B, (18.0, 23.85, G), (18.0, 23.2, G), (18.0, 23.2, 1.5), (18.0, 23.85, 1.5), cell(11)); solid(18, 23.2, 18.55, 23.85, 0, 1.5)

# ------------------------------------------------------------------ the corner nobody clears: a street lamp, a burnt-out car, a pallet, cones
j = Mesh('fuel_junk'); LX, LY = -14.3, 8.5
for k in range(6): a, b = math.radians(60 * k), math.radians(60 * k + 60); j.quad(B, (LX + .11 * math.cos(a), LY + .11 * math.sin(a), G), (LX + .11 * math.cos(b), LY + .11 * math.sin(b), G), (LX + .07 * math.cos(b), LY + .07 * math.sin(b), 6.9), (LX + .07 * math.cos(a), LY + .07 * math.sin(a), 6.9), DARK, 2)
bx(j, DARK, LX - .06, LY - .06, 6.9, LX + 1.5, LY + .06, 7.02); bx(j, DARK, LX + 1.0, LY - .16, 6.86, LX + 1.9, LY + .16, 7.04); j.quad(T('glow_lamp'), (LX + 1.06, LY + .13, 6.85), (LX + 1.84, LY + .13, 6.85), (LX + 1.84, LY - .13, 6.85), (LX + 1.06, LY - .13, 6.85)); solid(LX - .11, LY - .11, LX + .11, LY + .11, 0, 6.9); HEADS = [[LX + 1.45, LY, 6.85, 'sod']]
lamp(LX + 1.45, LY, 6.7, 3400, (1, .52, .12), .2, 0, 'SPOT', spot_size=2.5, spot_blend=.7)
# the car: a rusted shell, no glass, no wheels, sat on its sills
R = T('fuel_rust'); base = Matrix.Translation((-12.0, 13.2, G - .02)) @ Matrix.Rotation(math.radians(68), 4, 'Z'); j.M = base
def rq(*p, k=1.6): a, b, c, d = map(Vector, p); u = (b - a).length / k; v = (d - a).length / k; j.quad(R, a, b, c, d, (.1, .1, .1 + u, .1 + v), .5)
def two(*p): rq(*p); rq(*[(x, y, z) for x, y, z in p][::-1])
W = .82; prof = [(-2.15, .20, .74), (-1.72, .20, .80), (-1.02, .20, .84), (-.95, .20, .85), (.95, .20, .86), (1.10, .20, .86), (1.75, .20, .84), (2.15, .24, .78)]
for y, s in ((-W, 1), (W, -1)):
    for (xa, za, ta), (xb, zb, tb) in zip(prof, prof[1:]):
        arch = (-1.72, -1.02) == (xa, xb) or (1.10, 1.75) == (xa, xb); z0 = .58 if arch else za; z1 = .58 if arch else zb; q = [(xa, y, z0), (xb, y, z1), (xb, y, tb), (xa, y, ta)]; two(*q)
    for a, b in (((-.98, .85), (-.52, 1.34)), ((.12, .86), (.10, 1.36)), ((1.12, .86), (.72, 1.33))): two((a[0] - .05, y, a[1]), (a[0] + .05, y, a[1]), (b[0] + .05, y * .84, b[1]), (b[0] - .05, y * .84, b[1]))
two((-.55, -W * .84, 1.34), (.76, -W * .84, 1.33), (.76, W * .84, 1.33), (-.55, W * .84, 1.34)); two((-2.15, -W, .74), (-1.0, -W, .85), (-1.0, W, .85), (-2.15, W, .74)); two((1.12, -W, .86), (2.15, -W, .78), (2.15, W, .78), (1.12, W, .86)); two((-2.15, W, .20), (-2.15, -W, .20), (-2.15, -W, .74), (-2.15, W, .74)); two((2.15, -W, .24), (2.15, W, .24), (2.15, W, .78), (2.15, -W, .78)); two((-1.0, -W, .32), (1.12, -W, .32), (1.12, W, .32), (-1.0, W, .32))
for x in (-.35, .55): j.box(R, x, -.62, .32, x + .12, .62, .92, (.5, .5, .9, .9)); j.box(R, x - .42, -.62, .32, x, .62, .5, (.5, .5, .9, .9))
for x in (-.72,): j.box(R, x - .2, -.75, .62, x, .75, .86, (.6, .6, .95, .8))
j.M = Matrix.Identity(4); SOL.append([-12.0, 13.2, 4.3, 1.64, math.radians(68), 0, .84]); SOL.append([*[round(v, 3) for v in (base @ Vector((.1, 0, 0)))[:2]], 1.35, 1.4, math.radians(68), 0, 1.36])
# a pallet, a fuel can stood by the car, three cones, litter
def at(x, y, r=0, z=G): j.M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z')
at(-9.6, 10.3, 14); [bx(j, WOOD, -.6 + k * .245, -.5, .105, -.6 + k * .245 + .16, .5, .13) for k in range(5)]; [bx(j, WOOD, -.6, y, 0, .54, y + .1, .105) for y in (-.5, -.05, .4)]; SOL.append([-9.6, 10.3, 1.2, 1., math.radians(14), 0, .18])
def cone(x, y, r=0, lay=False):
    at(x, y, r); 
    if lay: j.M = j.M @ Matrix.Translation((0, 0, .17)) @ Matrix.Rotation(math.radians(102), 4, 'Y')
    bx(j, DARK, -.19, -.19, 0, .19, .19, .04); n = 8
    for a_, z0, r0, z1, r1 in ((CONE, .04, .135, .22, .103), (CREAM, .22, .103, .34, .081), (CONE, .34, .081, .62, .03)):
        for k in range(n): a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; j.quad(B, (r0 * math.cos(a), r0 * math.sin(a), z0), (r0 * math.cos(b), r0 * math.sin(b), z0), (r1 * math.cos(b), r1 * math.sin(b), z1), (r1 * math.cos(a), r1 * math.sin(a), z1), a_)
cone(-10.6, 11.9, 30, True); cone(-8.6, 9.0); cone(-5.6, 15.1); SOL.append([-8.6, 9.0, .36, .36, 0, 0, .6]); SOL.append([-5.6, 15.1, .36, .36, 0, 0, .6])
j.M = Matrix.Identity(4); SC.put(j, T('ph_jerry'), 'jerry', -10.9, 10.7, G, 25); SC.put(j, T('ph_jerry'), 'jerry', -8.9, 11.3, G + .09, 100, tilt=Matrix.Rotation(math.radians(90), 4, 'X')); [SC.put(j, T('ph_bag'), 'bag', *q) for q in ((-14.2, 25.9, G, 20), (-13.7, 26.3, G, 140, .86), (-14.35, 26.45, G, 260, .95))]
import random; rr = random.Random(5)
for k in range(16): at(rr.uniform(-14.4, -8), rr.uniform(9, 17), rr.random() * 360); w = rr.uniform(.05, .12); j.quad(B, (-w, -w * .7, .006), (w, -w * .7, .006), (w, w * .7, .012), (-w, w * .7, .012), cell(15, .2, .2, .5, .5))
j.M = Matrix.Identity(4)
def wetsign(k, x, y, z, r): SC.put(k, T('ph_wetsign'), 'wetsign', x, y, z, r)

# ------------------------------------------------------------------ inside: fridges round two walls, shelves, hot drinks, the till beside the night hatch
s = SK.Shop('grocer', SX1 - SX0, SD, Matrix.Translation((SX0, SY, 0)), cut=1.2); s.i.name = 'fuel_in'; WD = SX1 - SX0; s.room('shop_tilef', 'shop_plaster', tubes=0, k=1.8); I = s.i
for x in (2.2, 6, 9.8):
    for y in (1.7, 4.7): I.go(); I.box(GL, x - .6, y - .3, HC - .02, x + .6, y + .3, HC - .004, PANEL, skip='t'); lamp(SX0 + x, SY + y, HC - .12, 74, (1, .95, .80), 0, .7, 'AREA', shape='RECTANGLE', size=1.2, size_y=.6)
for k in range(6): s.fridge(1.0 + k * 1.22, SD - .62, 0, (('pop', 'beer', 'milk', 'pop', 'beer'), ('beer', 'beer', 'pop', 'pop', 'pop'), ('milk', 'pop', 'milk', 'milk', 'pop'))[k % 3]); I.go(); I.quad(GL, (1.0 + k * 1.22, SD - .655, 2.12), (2.2 + k * 1.22, SD - .655, 2.12), (2.2 + k * 1.22, SD - .655, 2.42), (1.0 + k * 1.22, SD - .655, 2.42), HEAD)
for k in range(3): s.fridge(.62, 1.9 + k * 1.22, 90, ('pop', 'pop', 'beer', 'milk', 'pop')); I.go(); I.quad(GL, (.655, 1.9 + k * 1.22, 2.12), (.655, 3.1 + k * 1.22, 2.12), (.655, 3.1 + k * 1.22, 2.42), (.655, 1.9 + k * 1.22, 2.42), HEAD)
I.go(); I.quad(T('shop_plaster'), (.655, .13, 2.42), (.655, SD - .62, 2.42), (.655, SD - .62, 2.42), (.655, .13, 2.42))
lamp(SX0 + 1.6, SY + 3.8, 1.5, 14, (.9, .97, 1), .4); lamp(SX0 + 4.6, SY + SD - 1.5, 1.5, 16, (.9, .97, 1), .4)
def drinks(x, y): I.go(x, y); r = cell(9); I.box(B, 0, 0, .92, .86, .56, 2.05, r, SK.sub(cell(9), .9, .05, .98, .95), skip='d'); s.pb(I, SK.WINE, -.05, -.05, 0, .91, .6, .92); s.hit(-.05, -.05, .91, .6, 2.05, at=(x, y, 0)); lamp(SX0 + x + .4, SY + y - .5, 1.8, 5, (1, .85, .6), .1)
drinks(8.6, SD - .62); drinks(9.55, SD - .62)
for x in (3.0, 4.25): s.shelf(x, 2.55, 0, ['crisps', 'sweets', 'cakes'], h=1.3); s.shelf(x + 1.2, 3.44, 180, ['jars', 'tins', 'crisps'], h=1.3)
s.shelf(6.5, 2.55, 0, ['covers', 'covers', 'spines'], h=1.3); s.shelf(7.7, 3.44, 180, ['clean', 'phones', 'sweets'], h=1.3)
s.counter(9.55, .95, 3.0, 90, till=.35, stockf='sweets') if 0 else s.counter(8.95, 3.75, 2.9, -90, till=.4, stockf='sweets'); s.shelf(WD - .02, 1.4, -90, ['fags', 'fags', 'spirits', 'spirits'], w=1.2, h=2.2) if 0 else s.shelf(WD - .44, 3.0, -90, ['fags', 'spirits', 'fags', 'spirits'], w=1.2, h=2.2); s.shelf(WD - .44, 1.75, -90, ['spirits', 'fags', 'spirits', 'vapes'], w=1.2, h=2.2)
# a mop bucket, a sign and the puddle they are there for
MX, MY = SX0 + 5.6, SY + 5.0; I.M = Matrix.Translation((MX, MY, .02)) @ Matrix.Rotation(math.radians(-24), 4, 'Z'); I.box(B, -.24, -.19, .07, .24, .19, .44, cell(8, .1, .1, .9, .9), YELL, skip='t'); I.box(B, -.24, -.19, .30, .24, .19, .32, DARK, skip='d'); [I.box(B, a, b, 0, a + .05, b + .05, .07, DARK, skip='td') for a in (-.22, .17) for b in (-.17, .12)]; I.quad(B, (.05, 0, .3), (.09, 0, .3), (.42, .12, 1.36), (.38, .12, 1.36), STEEL); I.quad(B, (.09, .01, .3), (.05, .01, .3), (.38, .13, 1.36), (.42, .13, 1.36), STEEL); I.quad(B, (.07, -.02, .3), (.07, .02, .3), (.40, .14, 1.36), (.40, .10, 1.36), STEEL); I.quad(B, (.07, .02, .3), (.07, -.02, .3), (.40, .10, 1.36), (.40, .14, 1.36), STEEL); SOL.append([round(MX, 2), round(MY, 2), .5, .42, math.radians(-24), 0, .5])
wetsign(I, SX0 + 3.3, SY + 1.35, .022, 12); SOL.append([SX0 + 3.3, SY + 1.35, .34, .36, 0, 0, .6])
pud = Mesh('fuel_ground_puddle'); 
for x, y, a in ((MX - .5, MY - .35, .75), (SX0 + 3.6, SY + 1.0, .62)):
    P = [(x + a * (1 + .28 * math.sin(3 * t + a * 9)) * math.cos(t), y + a * .62 * (1 + .22 * math.cos(2 * t)) * math.sin(t), .027) for t in [2 * math.pi * k / 18 for k in range(18)]]; pud.poly(T('glass_panel'), P, [(p[0] * .4, p[1] * .4) for p in P])
room = [m_.build() for m_ in (s.i, s.f) if m_.f]
for q in s.solids: SOL.append([round(v, 3) for v in (SX0 + (q[0] + q[2]) / 2, SY + (q[1] + q[3]) / 2, q[2] - q[0], q[3] - q[1], 0, q[4], q[5])])

# ------------------------------------------------------------------ the fox, in pieces, facing the road (-y). Each piece turns about its own origin
def ring(cx, cz, w, h, n=6, turn=30): return [(cx + w * math.cos(math.radians(turn + 360 / n * k)), cz + h * math.sin(math.radians(turn + 360 / n * k))) for k in range(n)]
FM = T('fox'); fc = lambda i: SK.sub(SK.sq(i, 4, .01), .1, .1, .9, .9); FOX, WHI, BLK, RUS, GRY, EYE, INK, TAN = range(8)
def tube(name, rings, org, cols, cap=True):
    """rings: (y, centre z, half width, half height[, x]); cols(k, z side) picks the fur"""
    f = Mesh(name); L = [[(r[4] if len(r) > 4 else 0) + 0 + x for x, _ in ring(0, 0, r[2], r[3])] for r in rings]; Q = [[((r[4] if len(r) > 4 else 0) + x, r[0], r[1] + z) for x, z in ring(0, 0, r[2], r[3])] for r in rings]
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        for k in range(6): p = (a[k], a[(k + 1) % 6], b[(k + 1) % 6], b[k]); f.quad(FM, *p, fc(cols(i, k)))
    f.poly(FM, Q[0][::-1], [((x * 2) % 1 * .2 + fc(cols(0, 9))[0], fc(cols(0, 9))[1] + .05) for x, _, _ in Q[0]]); f.poly(FM, Q[-1], [((x * 2) % 1 * .2 + fc(cols(len(rings) - 2, 9))[0], fc(cols(len(rings) - 2, 9))[1] + .05) for x, _, _ in Q[-1]])
    return f, org
def done(f, org): o = f.build(smooth=False); o.data.transform(Matrix.Translation(-Vector(org))); o.location = org; return o
# ring corners: 0 right-up, 1 top, 2 left-up, 3 left-down, 4 bottom, 5 right-down
body, _ = tube('fox_body', [(.25, .36, .055, .06), (.19, .37, .078, .085), (.04, .365, .070, .080), (-.12, .365, .080, .098), (-.22, .385, .072, .085), (-.29, .425, .052, .058)], 0, lambda i, k: WHI if k in (3, 4) and i > 1 else RUS if k in (0, 1) and i < 4 else FOX)
head, _ = tube('fox_head', [(-.25, .455, .050, .052), (-.31, .475, .070, .062), (-.38, .468, .060, .050), (-.43, .452, .030, .027), (-.50, .444, .017, .016)], 0, lambda i, k: INK if (i == 3 and k == 9) else WHI if k in (3, 4) and i > 0 else FOX)
for s_ in (-1, 1):
    a, b, c = (s_ * .014, -.300, .523), (s_ * .070, -.300, .510), (s_ * .056, -.292, .592); mid = (s_ * .045, -.272, .52)
    for t, col in (((a, b, c), TAN), ((b, mid, c), BLK), ((mid, a, c), BLK)): t = t if s_ > 0 else t[::-1]; r = fc(col); head.poly(FM, t, [(r[0], r[1]), (r[2], r[1]), (r[0], r[3])])
    e = [(s_ * .034, -.4035, .478), (s_ * .052, -.392, .478), (s_ * .050, -.388, .492), (s_ * .034, -.3985, .492)]; e = [(x + s_ * .004, y - .006, z + .004) for x, y, z in e]; e = e if s_ > 0 else e[::-1]; head.quad(FM, *e, fc(EYE))
n_ = [(-.012, -.508, .440), (.012, -.508, .440), (.010, -.506, .456), (-.010, -.506, .456)]; head.quad(FM, *n_, fc(INK))
tail, _ = tube('fox_tail', [(.23, .375, .026, .026), (.32, .345, .046, .044), (.44, .29, .062, .058), (.54, .245, .054, .050), (.60, .22, .036, .034), (.66, .195, .010, .010)], 0, lambda i, k: WHI if i > 2 else RUS if k in (0, 1, 2) else FOX)
FOXO = [done(body, (0, 0, .36)), done(head, (0, -.27, .44)), done(tail, (0, .235, .375))]
for nm, x, y, zt, r0 in (('fl', .045, -.175, .33, .034), ('fr', -.045, -.175, .33, .034), ('bl', .045, .165, .34, .046), ('br', -.045, .165, .34, .046)):
    for part, za, zb, ra, rb, c in (('a', zt, .175, r0, .021, FOX), ('b', .175, .0, .020, .015, BLK)):
        f = Mesh(f'fox_{nm}_{part}'); P = [(x + r * math.cos(t), y + r * 1.15 * math.sin(t), z) for z, r in ((zb, rb), (za, ra)) for t in [math.pi / 2 * k + math.pi / 4 for k in range(4)]]
        for k in range(4): f.quad(FM, P[k], P[(k + 1) % 4], P[4 + (k + 1) % 4], P[4 + k], fc(c))
        f.quad(FM, P[4], P[5], P[6], P[7], fc(c)); f.quad(FM, P[3], P[2], P[1], P[0], fc(c))
        if part == 'b': f.box(FM, x - .017, y - .042, 0, x + .017, y + .012, .022, fc(BLK), skip='d')
        FOXO.append(done(f, (x, y, za - .01)))

objs = [gr.build(), dm.build(), m.build(), j.build(), pud.build(), *room]
if not QUICK: bake(objs + drs, 64)
if QUICK:
    for o in objs + drs:
        c = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); [setattr(d, 'color', (.8, .7, .5, 1)) for d in c.data]
for o in FOXO:                                             # it takes the light of whatever lamp is nearest, so nothing is baked but a darker belly
    c = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); [setattr(d, 'color', (0, 0, 0, 1)) for d in c.data]
root = os.path.normpath(HERE + '/../..'); export(objs + drs + FOXO, root + '/assets/london/fuel.glb'); print('OBJS', [o.name for o in objs + drs])
CARS = [['car_hatch', 4.4, 18.3, 90, G], ['car_saloon80b', -14 + 28.9, 20.0, 4, G]]
json.dump(dict(place=PLACE, plot=[X0, Y0, X1, Y1], drops=[[a, YR, b, Y0] for a, b in (IN_, OUT_)], block=[[X0, SY, SX0, BY1], [SX1, SY, X1, BY1], [SX0, SY + SD, SX1, BY1]], col=SOL, heads=HEADS, lights=LIT, cars=CARS), open(HERE + '/fuel_plan.json', 'w'))
json_ = dict(place=PLACE, drops=[[a, YR, b, YR + 1.1] for a, b in (IN_, OUT_)], block=[X0, SY, X1, BY1], room=[SX0, SY, SX1, SY + SD], canopy=[CX0, CY0, CX1, CY1, CZ], door=[DX0, DX1, SY + .09], lights=LIT, keeper=[10.4 + SX0, SY + 2.2, -90 - 0], shopper=[SX0 + 3.6, SY + 4.6, 90], waiter=[6.2, SY - .75, 90], fox=[-1.9, SY - 1.7, 0])
open(root + '/js/data/fuel.js', 'w').write('// written by tools/blender/build_fuel.py: metres from the middle of Abbey Street, x along it, y away from the road\nexport default ' + json.dumps(json_, separators=(',', ':')) + ';\n'); print('FUEL', len(SOL), 'solids', len(LIT), 'lights')
