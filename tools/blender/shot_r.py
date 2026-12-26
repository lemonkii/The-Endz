"""The river: shots L (docks), N (roof bar), O (rooftop), P (cathedral alley) and Q (riverside walk) as one place.
Run: blender -b --factory-startup --python shot_r.py.  World axes = Blender X/Y, water at z -1.6. West bank: X < -258, docks: X > -6, towers round (150, 225).
Also writes js/data/river-map.js (collision, lamps, solved positions), so the game and the model cannot drift apart."""
import sys, os, math, random, json, ast; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import treelib; from bl import *; reset(); random.seed(7); HERE_ = os.path.dirname(os.path.abspath(__file__)); objs = []; COL = []; PAVE = []; LAMP = []; POS = {}; RZ = -.08; WZ = -1.6
# borrow the building functions of the streets, so both places share one kit
_t = ast.parse(open(HERE_ + '/shot_s.py', encoding='utf8').read())
def borrow(want): exec(compile(ast.Module([n for n in _t.body if isinstance(n, ast.FunctionDef) and want(n.name)], []), 'shot_s', 'exec'), globals())
borrow(lambda n: n == 'uv')
T = lambda n, a=False: mat(n, n, alpha=a)
slate, stock, bits, felt, slab, road, paint, rear, fence = T('slates'), T('stock'), T('roofbits'), T('felt'), T('slabs_hs'), T('road_hs'), T('paint_hs'), T('lit_rear'), T('fence'); leaf = T('cut_tree', True)
COP, POT, METAL, WOOD = uv(4, 6, 508, 120), uv(4, 132, 508, 380), uv(8, 392, 300, 440), uv(4, 452, 508, 508)
borrow(lambda n: n not in ('uv', 'line', 'light', 'down', 'tower', 'G'))
rb, stone, flags, brick, dst, lead = T('river_bits'), T('river_stone'), T('flags_river'), T('brick_alley'), T('dome_stone'), T('dome_lead')
SW = lambda i: uv(i % 4 * 128 + 8, i // 4 * 128 + 8, i % 4 * 128 + 120, i // 4 * 128 + 120)
SOFA, TABLE, BENCH, IRON, DISH, PIGEON, TANK, HULL, DARK, WHITE, ROPE, CABIN, PLANT, SOIL, RED, BLACK = [SW(i) for i in range(16)]
class Cam:                                                 # same solver as for the other shots: horizon line, vanishing point, height
    def __init__(c, hy, vx, h, f=1065): c.f, c.h = f, h; c.p = -math.atan((640 - hy) / f); c.a = math.atan((vx - 360) * math.cos(c.p) / f)       # p < 0 looks down
    def ray(c, u, v):
        x, z = (u - 360) / c.f, (640 - v) / c.f; cp, sp = math.cos(c.p), math.sin(c.p); y, z = cp - z * sp, sp + z * cp; return x * math.sin(c.a) + y * math.cos(c.a), x * math.cos(c.a) - y * math.sin(c.a), z
    def g(c, u, v, z=0): s, t, w = c.ray(u, v); k = (z - c.h) / w; return s * k, t * k
def frame(ox, oy, a): ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); return lambda s, t: (ox + s * ca + t * sa, oy + s * sa - t * ca)      # s ahead, t to the right
def cyl(m, M_, p, r0, r1, h, n=8, r=(0, 0, 1, 1), cap=True, cut=0, z=None):
    x, y, z0 = p
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = lambda t, R, zz: (x + R * math.cos(t), y + R * math.sin(t), zz); m.quad(M_, q(a, r0, z0), q(b, r0, z0), q(b, r1, z0 + h), q(a, r1, z0 + h), (r[0] + (r[2] - r[0]) * i / n, r[1], r[0] + (r[2] - r[0]) * (i + 1) / n, r[3]), cut)
    if cap and r1 > .01: m.poly(M_, [(x + r1 * math.cos(2 * math.pi * i / n), y + r1 * math.sin(2 * math.pi * i / n), z0 + h) for i in range(n)], [(r[0] + (r[2] - r[0]) * (.5 + .45 * math.cos(2 * math.pi * i / n)), r[1] + (r[3] - r[1]) * (.5 + .45 * math.sin(2 * math.pi * i / n))) for i in range(n)])
def lathe(m, M_, x, y, prof, n, rep, a0=0., cut=0, span=2 * math.pi):
    """prof = [(radius, z)], one texture height per strip, rep repeats round"""
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for i in range(n): a, b = a0 + span * i / n, a0 + span * (i + 1) / n; q = lambda t, R, zz: (x + R * math.cos(t), y + R * math.sin(t), zz); m.quad(M_, q(a, r0, z0), q(b, r0, z0), q(b, r1, z1), q(a, r1, z1), (rep * i / n, 0, rep * (i + 1) / n, 1), cut)
CLEAN = dict(lit_shed=(0, 6., 11.55, 14.3, 19.6, 24.55, 30), lit_flats=(0, 3.4, 6.5, 9.7, 13., 16.2, 20)); SHEET_W = dict(lit_shed=30, lit_flats=20)      # where a wall may end without slicing a door or window in half
def snap_u(t, u):
    if t not in CLEAN or u > 2.2: return u
    x = u * SHEET_W[t]; k = int(x // SHEET_W[t]); return min((c + j * SHEET_W[t] for j in (k - 1, k, k + 1) for c in CLEAN[t] if c + j * SHEET_W[t] > 2), key=lambda c: abs(c - x)) / SHEET_W[t]
def tower(m, t, x, y, w, d, h, rot=0, roof_=True, rep=1., z=0., vo=(0, 1)):
    m.at(x, y, z, rot); M_ = T(t); w /= 2; d /= 2; q = lambda a, b, r: m.quad(M_, (*a, 0), (*b, 0), (*b, h), (*a, h), (snap_u(t, r[0] * rep) if r[0] else 0, vo[0], snap_u(t, r[1] * rep), vo[1])); q((-w, -d), (w, -d), (0, 1)); q((w, -d), (w, d), (0, d / w)); q((w, d), (-w, d), (0, 1)); q((-w, d), (-w, -d), (0, d / w))
    if roof_: m.quad(felt, (-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h), (0, 0, 3, 3))
    m.at(0, 0)
def G(m, M_, x0, y0, x1, y1, z, s, c): m.quad(M_, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0 / s, y0 / s, x1 / s, y1 / s), c)
def quad4(m, M_, P, z, s, c): a, b, c_, d = [Vector((*p, z)) for p in P]; nu, nv = max(1, math.ceil((b - a).length / c)), max(1, math.ceil((d - a).length / c)); q = lambda i, j: a.lerp(b, i / nu).lerp(d.lerp(c_, i / nu), j / nv); [m.poly(M_, [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], [(p.x / s, p.y / s) for p in (q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1))]) for i in range(nu) for j in range(nv)]
def quay(name, pts, top=.05, cut=2.5, M_=None, cap=True, gate=None):
    """stone river wall. Walk along pts with the water on your right"""
    m = Mesh('quay_' + name); M_ = M_ or stone; L0 = 0
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); r = ang(*a, *b); m.at(*a, 0, r); m.quad(M_, (0, 0, WZ - .6), (L, 0, WZ - .6), (L, 0, top), (0, 0, top), (L0 / 2, 0, (L0 + L) / 2, .55), cut)
        if cap: m.box(bits, 0, -.12, top, L, .45, top + .16, (0, COP[1], L / 3, COP[3]), COP, (0, COP[1], L / 3, COP[3]), skip='d', cut=cut); c = m.M @ Vector((L / 2, 0, 0)); x0_, x1_ = min(a[0], b[0]), max(a[0], b[0])
        if cap and gate and abs(a[1] - b[1]) < .1 and x0_ < gate[0] and x1_ > gate[1]: solid((x0_ + gate[0]) / 2, a[1], gate[0] - x0_, .5, 0, 3, -3); solid((x1_ + gate[1]) / 2, a[1], x1_ - gate[1], .5, 0, 3, -3)      # leave the footbridge open
        elif cap: solid(c.x, c.y, L, .5, r, 3, -3)
        L0 += L
    m.at(0, 0); add(m)
def railing(name, pts, z=.216, h=1.0, sheet=True):
    m = Mesh('rail_' + name); R_ = T('cut_railing', True)
    for a, b in zip(pts, pts[1:]): L = math.dist(a, b); m.at(*a, z, ang(*a, *b)); m.quad(R_, (0, .15, 0), (L, .15, 0), (L, .15, h), (0, .15, h), (0, 0, L / 1.2, 1)); m.box(bits, 0, .12, h, L, .18, h + .05, METAL, skip='d')
    m.at(0, 0); add(m)
SOD, PALE, GAS, GLOBE = (1, .50, .13), (1, .80, .50), (1, .74, .40), (1, .62, .26)
lamps = []
def lamp(x, y, h, a, c='sod', z=0): lamps.append((x, y, h, a, c, z))
def lampposts():
    m = Mesh('prop_lamps'); lh = T('glow_lamp')
    for x, y, h, a, c, z in lamps:
        m.at(x, y, z, a)
        for i in range(6): p, q = [2 * math.pi * k / 6 for k in (i, i + 1)]; f = lambda t_, r, zz: (math.cos(t_) * r, math.sin(t_) * r, zz); m.quad(bits, f(p, .10, 0), f(q, .10, 0), f(q, .10, 1.1), f(p, .10, 1.1), METAL); m.quad(bits, f(p, .07, 1.1), f(q, .07, 1.1), f(q, .05, h - .25), f(p, .05, h - .25), METAL)
        m.quad(bits, (0, -.04, h - .3), (1.0, -.04, h), (1.0, -.04, h + .08), (0, -.04, h - .2), METAL); m.quad(bits, (1.0, .04, h), (0, .04, h - .3), (0, .04, h - .2), (1.0, .04, h + .08), METAL); m.quad(bits, (0, -.04, h - .2), (1, -.04, h + .08), (1, .04, h + .08), (0, .04, h - .2), METAL); m.box(bits, .95, -.13, h, 1.7, .13, h + .13, METAL, skip='d'); m.box(lh, 1.0, -.11, h - .07, 1.65, .11, h, skip='t')
        X_, Y_ = local(x, y, a, 1.35, 0); LAMP.append([round(X_, 2), round(Y_, 2), h - .05 + z, c]); solid(x, y, .2, .2, 0, 6 + z, z)
    m.at(0, 0); add(m)
def globes(name, pts, z, r=.17, h=1.1, light_=True):       # little bollard lights along a quay
    m = Mesh('prop_' + name); gm = T('glow_gas')
    for x, y in pts: cyl(m, bits, (x, y, z), .06, .05, h, 5, METAL); lathe(m, gm, x, y, [(.05, z + h), (r, z + h + r), (.03, z + h + 2 * r)], 6, 1); LAMP.append([round(x, 2), round(y, 2), z + h + r, 'dot'])
    add(m)

# ======================================================================= the docks (L)
m = Mesh('ground_road'); G(m, road, 22.7, -62, 31.5, 262, RZ, 5, 1.6); G(m, road, -5, -62, 22.7, -52, RZ, 5, 3); G(m, road, -5, 252, 22.7, 262, RZ, 5, 3); add(m)
m = Mesh('paint_docks'); Y_, W_ = uv(8, 8, 500, 60), uv(150, 150, 300, 230)
for x in (22.98, 23.2, 31.0, 31.22): m.quad(paint, (x - .05, -50, RZ + .012), (x + .05, -50, RZ + .012), (x + .05, 252, RZ + .012), (x - .05, 252, RZ + .012), (0, .9, .2, .91), 0)
for i in range(50): y = -48 + i * 6; m.quad(paint, (27.04, y, RZ + .012), (27.16, y, RZ + .012), (27.16, y + 2, RZ + .012), (27.04, y + 2, RZ + .012), W_)
add(m)
rpave('dk_e1', 31.5, -52, 40.6, 57, 'w', cut=1.5, s=6, tex=T('flags_dock')); rpave('dk_e2', 31.5, 57, 46.5, 72, 'w', cut=1.5, s=6, tex=T('flags_dock')); rpave('dk_e3', 31.5, 72, 40.6, 105, 'w', cut=1.5, s=6, tex=T('flags_dock')); rpave('dk_e4', 31.5, 105, 50, 118, 'w', cut=1.5, s=6, tex=T('flags_dock')); rpave('dk_e5', 31.5, 118, 40.6, 170, 'w', cut=1.5, s=6, tex=T('flags_dock')); rpave('dk_e6', 31.5, 170, 40.6, 262, 'w', cut=2.5, s=6, tex=T('flags_dock'))
rpave('dk_w', 12.8, -52, 22.7, 252, 'e', cut=2, s=6, tex=T('flags_dock')); rpave('dk_w2', -6, 56.3, 12.8, 252, 'e', cut=5, s=6, tex=T('flags_dock'), face=False); rpave('far_q', 40.6, 170, 262, 180, 's', cut=3, s=6, tex=T('flags_dock'), face=False); rpave('pen_w', 76.5, 38, 85, 96, 'w', cut=2, s=6, tex=T('flags_dock'), face=False); rpave('pen_n', 85, 80, 262, 96, 'n', cut=3, s=6, tex=T('flags_dock'), face=False)
m = Mesh('ground_far_docks'); G(m, felt, 40.6, 180, 420, 620, .02, 6, 60); G(m, felt, 85, -260, 420, 80, .02, 6, 60); G(m, felt, -6, 262, 41, 620, .02, 6, 60); G(m, felt, -6, -260, 41, -62, .02, 6, 60); G(m, felt, 262, 80, 420, 180, .02, 6, 60); G(m, felt, -6, -52, 12.8, 56.3, .02, 6, 20); G(m, felt, 41, -260, 85, -60, .02, 6, 30); m.quad(felt, (-6, 262, -1.7), (41, 262, -1.7), (41, 262, .02), (-6, 262, .02)); m.quad(felt, (41, -62, -1.7), (-6, -62, -1.7), (-6, -62, .02), (41, -62, .02)); add(m)      # close the step where the road stops
quay('basin_w', [(40.6, -60), (40.6, 57), (46.5, 57), (46.5, 72), (40.6, 72), (40.6, 105), (50, 105), (50, 118), (40.6, 118), (40.6, 170), (262, 170)], gate=(129, 133)); quay('pen', [(262, 96), (76.5, 96), (76.5, 38), (85, 38), (85, -60)], gate=(129, 133)); quay('basin_s', [(85, -60), (40.6, -60)]); quay('basin_e', [(262, 170), (262, 96)])
quay('dock_river', [(-6, 620), (-6, -260)], cut=8)
for y in (-2.2, 32.8, 71.2, 100, 135, 170, 205, 240): lamp(32.45, y, 8.1, 180)
for y in (15, 52, 88, 120, 152, 188, 224): lamp(21.6, y, 8.1, 0)
for y in (60, 95, 130, 165, 200, 235, 275, 320, 370, 420, 470): lamp(-4.6, y, 6, 0)
globes('farq', [(x, 170.7) for x in range(46, 260, 13)], .2); globes('penq', [(77.2, y) for y in (42, 54, 66, 78, 90)] + [(x, 95.3) for x in (88, 102, 116, 145, 160, 175)], .2)
# trees in stone planters
for i, (x, y, r, h) in enumerate(((35.6, 50.6, 1.7, 5.6), (38.7, 101, 2.4, 8.2), (35.6, 16, 1.7, 5.6), (36, 84, 1.8, 6), (36, 128, 2, 7), (36, 152, 2, 7), (14.4, 60, 2, 7), (14.4, 104, 2, 7), (14.4, 146, 2, 7), (36, 215, 2, 7))):
    m = tree('d%d' % i, x, y, r, 1.7, h, 4); m.at(x, y); m.box(rb, -1.1, -1.1, .05, 1.1, 1.1, .75, PLANT, skip='td'); m.quad(rb, (-1.1, -1.1, .72), (1.1, -1.1, .72), (1.1, 1.1, .72), (-1.1, 1.1, .72), SOIL); add(m); solid(x, y, 2.2, 2.2, 0, 3)
# buildings along the road and the towers
m = Mesh('dk_flats'); tower(m, 'lit_flats', 2.6, 44.3, 20, 24, 10, 0); m.box(bits, -7.6, 32.1, 9.9, 12.8, 56.5, 10.25, COP, COP, METAL, cut=3, skip='td'); tower(m, 'lit_flats', 3.6, 0, 18, 28.4, 8.5, 0); add(m); solid(2.6, 44.3, 20, 24, 0, 14); solid(3.6, 0, 18, 29, 0, 14); wall('dk_gap', [(12.7, 13.8), (12.7, 32.5)], 2.2, stock, (4, .6), t=.25)
for x0, x1, y0, y1, h, t in ((-4, 12.8, -52, -14, 12, 'lit_flats'), (-2, 11, 62, 84, 8, 'lit_shed'), (-2, 11, 96, 122, 8, 'lit_shed'), (-2, 11, 212, 248, 9, 'lit_shed'), (0, 30, 300, 334, 20, 'lit_wharf'), (0, 28, 345, 380, 27, 'lit_pale'), (0, 30, 392, 440, 19, 'lit_wharf'), (0, 30, 455, 480, 26, 'lit_conc'), (0, 30, 490, 530, 14, 'lit_flats'), (-2, 30, -120, -70, 22, 'lit_wharf'), (0, 30, -180, -130, 30, 'lit_conc')):
    m = Mesh('far_dk%d' % y0) if y0 > 250 or y0 < -60 else Mesh('dk_b%d' % y0); tower(m, t, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, h, rep=(x1 - x0) / 30 if t != 'lit_flats' else (x1 - x0) / 20); add(m)
    if -60 < y0 < 250: solid((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, 0, 12)
m = Mesh('dk_near'); tower(m, 'lit_onear', 107, 62, 44, 36, 37, rep=2.75, vo=(0, 2.68)); add(m); solid(107, 62, 44, 36, 0, 40); m = Mesh('dk_pod'); tower(m, 'lit_pod', 92, 191, 40, 24, 37); tower(m, 'lit_wharf', 53.5, 187, 26, 14, 22, rep=.75); tower(m, 'lit_conc', 152, 188, 38, 16, 30); m.at(152, 180, 30); m.poly(bits, [(-6, 0, 0), (6, 0, 0), (3.6, 0, 2.2), (0, 0, 3.1), (-3.6, 0, 2.2)], [(COP[0] + .1 * i, COP[1]) for i in range(5)]); tower(m, 'lit_pale', 190, 191, 26, 26, 45); add(m); solid(150, 192, 220, 24, 0, 40)
OX_, OY_ = 27., 42.; m = Mesh('far_towers'); PY = T('glow_pyramid'); tower(m, 'lit_t0', 150 + OX_, 225 + OY_, 36, 36, 119, roof_=False); tower(m, 'lit_t0', 150 + OX_, 225 + OY_, 33, 33, 4, z=119, vo=(.96, 1)); m.at(150 + OX_, 225 + OY_, 121.5); [m.poly(PY, [(*a, 0), (*b, 0), (0, 0, 16)], [(0, 0), (1, 0), (.5, 1)]) for a, b in (((-18, -18), (18, -18)), ((18, -18), (18, 18)), ((18, 18), (-18, 18)), ((-18, 18), (-18, -18)))]; m.at(0, 0)
for t, x, y, w, h, rep in (('lit_t1', 116.3, 283, 35, 106, 1), ('lit_t2', 202, 224, 29, 91, 1), ('lit_t2', 290, 146, 44, 128, 1.3), ('lit_t3', 165, 325, 24, 81, 1), ('lit_t2', 219, 187, 21, 66, .7), ('lit_t3', 262, 104, 24, 98, 1), ('lit_t3', 76, 252, 24, 50, 1), ('lit_t1', 330, 260, 34, 84, 1), ('lit_t3', 262, 330, 26, 70, 1)):
    x += OX_; y += OY_
    tower(m, t, x, y, w, w, h, rep=rep); m.at(x, y, h); m.box(bits, -w * .3, -w * .3, 0, w * .3, w * .3, 3, METAL, skip='d'); m.at(0, 0); [LAMP.append([x + a * w / 2, y + b * w / 2, h + 1, 'red']) for a in (-1, 1) for b in (-1, 1)] if h > 75 else 0
LAMP.append([150 + OX_, 225 + OY_, 138.5, 'red']); add(m)
m = Mesh('far_sign'); sg = T('glow_ostler'); a, b, w = 116.3 + OX_, 283 + OY_, 17.7; m.quad(sg, (a - 15, b - w, 99), (a + 15, b - w, 99), (a + 15, b - w, 104.6), (a - 15, b - w, 104.6)); m.quad(sg, (a - w, b + 15, 99), (a - w, b - 15, 99), (a - w, b - 15, 104.6), (a - w, b + 15, 104.6)); add(m)
m = Mesh('far_podiums')
for t, x, y, w, d, h, rep in (('lit_pod', 72, 226, 26, 36, 33, .9), ('lit_conc', 66, 275, 30, 40, 26, .9), ('lit_pale', 62, 322, 26, 32, 24, 1), ('lit_conc', 214, 112, 30, 28, 30, .8), ('lit_pale', 112, 330, 40, 26, 40, 1.3), ('lit_wharf', 118, 262, 30, 10, 20, 1), ('lit_pod', 262, 215, 30, 40, 36, .8), ('lit_pale', 280, 150, 30, 40, 34, 1), ('lit_conc', 300, 80, 44, 40, 26, 1.1), ('lit_pod', 200, 60, 60, 40, 28, 1.5), ('lit_pale', 60, 380, 30, 40, 24, 1), ('lit_pod', 160, 390, 60, 40, 30, 1.5)): tower(m, t, x + (OX_ if y > 200 else 0), y + (OY_ if y > 200 else 0), w, d, h, rep=rep)
add(m)
# footbridge over the basin, two masts with stays
m = Mesh('dk_bridge'); m.box(slab, 129, 95.5, .02, 133, 171, .2, (0, 0, 1, .06), (0, 0, 25, .06), (0, 0, 1.3, 25), cut=3); PAVE.append([129, 95.5, 133, 95.5, 133, 171, 129, 171])
for y in (118, 148):
    for x in (128.7, 133.3): m.box(bits, x - .13, y - .13, -2, x + .13, y + .13, 13, METAL); [m.quad(bits, (x - .02, y, 12.7), (x + .02, y, 12.7), (x + .02, y + dy, 1.0), (x - .02, y + dy, 1.0), METAL) or m.quad(bits, (x + .02, y, 12.7), (x - .02, y, 12.7), (x - .02, y + dy, 1.0), (x + .02, y + dy, 1.0), METAL) for dy in (-18, -10, 10, 18)]
for x in (129, 132.85): m.box(bits, x, 95.5, 1.05, x + .1, 171, 1.13, METAL, cut=9); [m.box(bits, x + .02, 95.5 + i * 3.8, .2, x + .08, 95.58 + i * 3.8, 1.05, METAL) for i in range(20)]
add(m); solid(128.9, 133, .3, 76, 0, 1.6); solid(133.1, 133, .3, 76, 0, 1.6); globes('bridge', [(x, y) for x in (129.05, 132.95) for y in range(100, 170, 11)], 1.1, .13, .25)

# ======================================================================= west bank ground
WL = 205.
m = Mesh('ground_far_west'); G(m, felt, -900, -300, -520, 620, -.02, 6, 60); G(m, felt, -520, -300, -276, WL, -.02, 6, 60); G(m, felt, -520, 378, -452, 620, -.02, 6, 60); add(m)
# riverside walk: solve the footage first
Q = Cam(563, -318, 1.85); QP = (-486, 360); QH = 31.1; qw = frame(*QP, QH); ledge_in = Q.g(140, 985, .05)[1]; post = Q.g(335, 1032, .33); railT = post[1]; pier = Q.g(48, 822, .05); bench = Q.g(20, 1100, .05); man = Q.g(205, 1225, .05); print('Q ledge', ledge_in, 'rail', post, 'pier', pier, 'bench', bench, 'man', man)
E0, E1 = -36., 34.; LI = railT - .42; LO = railT + .36                                       # stone ledge from LI to LO, railing on it
m = Mesh('q_walk'); quad4(m, flags, [qw(E0, LI), qw(E1, LI), qw(E1, -9.5), qw(E0, -9.5)], .05, 3, .8); add(m)
m = Mesh('q_ledge'); a = qw(E0, LO); m.at(*a, 0, QH); L = E1 - E0; w_ = LO - LI; tp = T('river_stone')
m.quad(tp, (0, 0, WZ - .6), (L, 0, WZ - .6), (L, 0, .33), (0, 0, .33), (0, 0, L / 2, 1.1), 1.2); m.quad(tp, (0, 0, .33), (L, 0, .33), (L, w_, .33), (0, w_, .33), (0, .1, L / 2, .48), .5); m.quad(tp, (L, w_, .05), (0, w_, .05), (0, w_, .33), (L, w_, .33), (0, .5, L / 2, .64), .5); m.at(0, 0); add(m); c = qw((E0 + E1) / 2, railT); solid(*c, L, .7, QH, 3, -3)
m = Mesh('q_rail'); a = qw(E0, railT); m.at(*a, 0, QH); m.box(bits, 0, -.045, 1.10, L, .045, 1.17, METAL, cut=2); m.box(bits, 0, -.02, .46, L, .02, .50, METAL, cut=2); n = int(L / .155); k0 = (post[0] - E0) % (12 * .155)
for i in range(n + 1):
    x = i * .155 + k0 % .155; big = abs((x - (post[0] - E0)) / 1.86 - round((x - (post[0] - E0)) / 1.86)) < .03; r = .042 if big else .011; near = True
    if big or near: m.box(bits, x - r, -r, .33, x + r, r, 1.22 if big else 1.1, METAL, skip='d' if big else 'td')
pass
m.at(0, 0); add(m)
def darken(m, k, sw=None):
    sw = sw or BLACK
    for i in range(k, len(m.uv)):
        if m.mats[m.mi[i]] == rb: m.uv[i] = [(sw[0] + (sw[2] - sw[0]) * (a % 1), sw[1] + (sw[3] - sw[1]) * (b % 1.0001)) for a, b in m.uv[i]]
def globelamp(m, s, t=None):
    x, y = qw(s, railT - .02 if t is None else t); m.at(x, y, 0, QH); m.box(tp, -.42, -.42, .05, .42, .42, .98, (0, 0, .42, .5), skip='td', cut=.5); m.box(bits, -.5, -.5, .98, .5, .5, 1.1, COP, COP, COP, cut=.6); m.at(0, 0)
    lathe(m, rb, x, y, [(.27, 1.1), (.25, 1.2), (.16, 1.26), (.13, 1.5), (.085, 1.62), (.07, 2.35), (.12, 2.42), (.12, 2.47)], 8, .5); darken(m, len(m.uv) - 7 * 8); gm = T('glow_globe'); R_ = .24; zc = 2.70; lathe(m, gm, x, y, [(R_ * math.cos(a), zc + R_ * math.sin(a)) for a in [math.radians(v) for v in (-75, -40, -5, 5, 40, 88)]], 10, 1); lathe(m, bits, x, y, [(R_ + .012, zc - .022), (R_ + .02, zc), (R_ + .012, zc + .022)], 10, 1)
    for q in range(4): a = math.radians(45 + 90 * q); m.at(x, y, 0, math.degrees(a)); [m.box(bits, R_ * math.cos(v0) - .004, -.012, zc + R_ * math.sin(v0), R_ * math.cos(v1) + .016, .012, zc + R_ * math.sin(v1), METAL) for v0, v1 in ((-1.2, -.7), (-.7, -.05))]; m.at(0, 0)
    LAMP.append([round(x, 2), round(y, 2), zc, 'globe']); solid(x, y, .9, .9, QH, 4)
pierS = 1.85 * 1065 / (690 - 563) * .4 if 0 else (Q.g(48, 690, 1.1)); print('pier top', pierS); m = Mesh('q_lamps'); [globelamp(m, s) for s in (pierS[0], pierS[0] + 14, pierS[0] - 14, pierS[0] - 28)]; add(m); POS['pier'] = qw(*pierS)
m = Mesh('q_bench')
for s in (bench[0] + .42, bench[0] - 9, bench[0] + 9):
    m.at(*qw(s, bench[1] - .33), .05, QH); [m.box(rb, -.9, -.24 + j * .13, .42, .9, -.13 + j * .13, .47, BENCH) for j in range(4)]; [m.box(rb, -.9, .30, .58 + j * .14, .9, .34, .69 + j * .14, BENCH) for j in range(3)]; [m.box(bits, x - .03, -.22, 0, x + .03, .34, .42, METAL, skip='td') or m.box(bits, x - .03, .29, .42, x + .03, .35, 1.0, METAL, skip='d') for x in (-.75, .75)]; c = qw(s, bench[1] - .33); solid(*c, 1.8, .6, QH, .5); 
m.at(0, 0); add(m)
# plane trees: trunk behind the walk, leaves hanging into the top of the frame
def plane_tree(name, s, t, seed, spots=None):
    m = Mesh('tree_' + name); x, y = qw(s, t); CROWN[name] = (x, y); treelib.grow(m, T('bark'), T('cut_autumn', True), x, y, 7.6 + seed % 3 * .5, 3.2, 3.0, seed + 40, 8, z=.05, tr=.21); add(m); solid(x, y, .5, .5, 0, 3)
CROWN = {}
[plane_tree('p%d' % i, s, -4.6, i) for i, s in enumerate((-2.5, 7.5, 17, 27, -14, -25))]
YAWQ = math.radians(-1.42); d_, r_ = Vector((math.cos(YAWQ), math.sin(YAWQ), 0)), Vector((math.sin(YAWQ), -math.cos(YAWQ), 0)); up = Vector((0, 0, 1)); pq = -math.atan(77 / 1065); fw = d_ * math.cos(pq) + up * math.sin(pq); uu = up * math.cos(pq) - d_ * math.sin(pq); C0 = Vector((*QP, 1.9))
UP_ = Vector((0, 0, 1)); m = Mesh('tree_q'); AU = T('cut_autumn', True); RQ = random.Random(23)      # one real drooping limb from the nearest tree: right from every side, and it fills the top left of the video's frame
_c = min(CROWN.values(), key=lambda p: (Vector(p) - Vector((C0.x, C0.y))).length); _t0 = Vector((*_c, 4.1)); print('frame tree', _c, 'camera', tuple(C0))
px_ = lambda u, v, D: C0 + fw * D + r_ * ((u - 360) / 1065 * D) + uu * ((640 - v) / 1065 * D)
def bez(P, t):
    P = list(P)
    while len(P) > 1: P = [a.lerp(b, t) for a, b in zip(P, P[1:])]
    return P[0]
E_ = px_(45, 190, 3.3); far_ = E_ - _t0; LQ = [_t0, _t0 + far_ * .30 + UP_ * 1.0, _t0 + far_ * .72 + UP_ * 1.75, E_]; print('bough', [tuple(round(q, 2) for q in v) for v in LQ])
limb = [bez(LQ, t / 9) for t in range(10)]; treelib.tube(m, T('bark'), limb, [.125 - .0118 * k for k in range(9)] + [.012], 5)
def spray(p, d, z_, roll):                                 # two crossed cards of leaves; moved aside if they would cover the lamp or the towers in the video's view
    d = d.normalized(); a = d.cross(UP_); a = a.normalized() if a.length > .08 else r_.copy(); b = d.cross(a); Q = []
    for k in (0, 1):
        w = (a * math.cos(roll + k * math.pi / 2) + b * math.sin(roll + k * math.pi / 2)) * z_ * .5; Q.append([p - w, p + w, p + w + d * z_, p - w + d * z_])
    for _ in range(3):
        over = low = 0
        for q in Q:
            for v in q:
                D = (v - C0).dot(fw)
                if D < .9: continue
                U, V = 360 + 1065 * (v - C0).dot(r_) / D, 640 - 1065 * (v - C0).dot(uu) / D; low = max(low, (V - 420) / 1065 * D)
                if V > -40: over = max(over, (U - (345 - .55 * V)) / 1065 * D)
        if low <= 0 and over <= 0: break
        Q = [[v + uu * low - r_ * over for v in q] for q in Q]
    mid = sum((v for q in Q for v in q), Vector()) / 8
    for q in Q:
        m.quad(AU, *q, (0, 0, 1, 1) if RQ.random() < .5 else (1, 0, 0, 1))
        for v in q: treelib.NRM[treelib.key(v)] = ((v - mid).normalized() * .7 + (mid - bez(LQ, .8)).normalized() * .4 + UP_ * .6).normalized()
n_ = 17
for k in range(n_):                                        # side branches, left and right in turn, longer in the middle of the limb, hanging more towards its tip
    t = .20 + .78 * k / (n_ - 1); p = bez(LQ, t); ax = (bez(LQ, min(1, t + .04)) - bez(LQ, t - .04)).normalized(); sd = ax.cross(UP_).normalized() * (1 if k % 2 else -1); L_ = RQ.uniform(.55, .85) * (1.1 - .45 * t); d = (sd * RQ.uniform(.7, 1.) + ax * RQ.uniform(.35, .75) + UP_ * RQ.uniform(-.1, .3)).normalized(); q0 = p + d * L_ * .55; q1 = q0 + (d - UP_ * (.25 + .5 * t)).normalized() * L_ * .5
    if (q1 - C0).dot(fw) > .9 and 360 + 1065 * (q1 - C0).dot(r_) / (q1 - C0).dot(fw) > 300 and 640 - 1065 * (q1 - C0).dot(uu) / (q1 - C0).dot(fw) > 0: continue
    treelib.tube(m, T('bark'), [p, q0, q1], [.034 - .016 * t, .02, .008], 3); spray(q1 - d * .30, d - UP_ * (.25 + .6 * t), RQ.uniform(.95, 1.2), RQ.uniform(-.5, .5)); spray(p + d * .05, d + UP_ * .35, RQ.uniform(.85, 1.1), RQ.uniform(-.5, .5))
axe = (limb[-1] - limb[-2]).normalized(); [spray(limb[-1] - axe * .35, axe + r_ * a + UP_ * b, z_, RQ.uniform(-.5, .5)) for a, b, z_ in ((0, 0, 1.15), (.7, .25, 1.), (-.7, .1, 1.05), (.1, -.7, 1.))]
add(m); POS['man'] = qw(*man)
# buildings behind the walk, end walls
m = Mesh('q_back'); QB = lambda s0, s1, h, t, rep: (m.at(*qw(s0, -9.5), 0, QH), m.quad(T(t), (0, 0, 0), (s1 - s0, 0, 0), (s1 - s0, 0, h), (0, 0, h), (0, 0, rep, 1), 3), m.quad(brick, (s1 - s0, 0, 0), (s1 - s0, 9, 0), (s1 - s0, 9, h), (s1 - s0, 0, h), (0, 0, 3, h / 3), 4), m.quad(brick, (0, 9, 0), (0, 0, 0), (0, 0, h), (0, 9, h), (0, 0, 3, h / 3), 4), m.quad(felt, (0, 0, h), (s1 - s0, 0, h), (s1 - s0, 9, h), (0, 9, h), (0, 0, 6, 2)))
QB(-36, -10, 11, 'lit_flats', 1.325); QB(-10, 16, 18, 'lit_wharf', .8); QB(16, 36, 14, 'lit_flats', 1.); m.at(0, 0); add(m); solid(*qw(0, -10.5), 74, 2, QH, 12)
wall('q_end', [qw(E1, LO), qw(E1, -9.6)], 2.4, stock, (4, .6), t=.25)
# the walk turns south along the bay
cq = qw(E0, LO); BX = cq[0] + .1; print('bay corner', cq); m = Mesh('q_turn'); quad4(m, flags, [(BX - 13, 334), (BX, 334), cq, qw(E0, -9.5)], .05, 3, 1.4); add(m)
rpave('bay', BX - 12.2, WL - 15, BX, 334, 'e', cut=1.6, s=3, tex=flags, face=False); rpave('squay', BX, WL - 15, -276, WL, 'n', cut=2, s=3, tex=flags, face=False)
quay('bay', [cq, (BX, 334), (BX, WL), (-279, WL)], cap=True); railing('bay', [cq, (BX, 334), (BX, WL), (-279, WL)])
HX = BX - 12.2; print('house line X', HX)
for y in (322, 296, 270, 244, 218): lamp(BX - 1.2, y, 6.5, 180, z=.05)
for x in range(-500, -285, 26): lamp(x, WL - 1.2, 6.5, -90, z=.05)

# ======================================================================= cathedral alley (P)
P_ = Cam(986, 560, .85); PY_ = 250.; PX = HX - 13; pw = frame(PX, PY_, 180); tL, tR = -2.9, .58; print('P cam', PX, PY_)
def aw(m, M_, s0, s1, t, z0, z1, r, cut=.7, right=False): a, b = pw(s0, t), pw(s1, t); p = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]; m.quad(M_, *(p if not right else (p[1], p[0], p[3], p[2])), (r if not right else (r[2], r[1], r[0], r[3])), cut)
m = Mesh('p_cobbles'); a, b = pw(-13.2, tR + .1), pw(23, tL - .1); m.quad(T('cobbles'), (b[0], b[1], .05), (a[0], b[1], .05), (a[0], a[1], .05), (b[0], a[1], .05), (0, 0, 36.2 / 2.6, 3.7 / 2.6), .6); add(m)
A_, B_ = T('lit_alley_a'), T('lit_alley_b'); s0 = 4.12
m = Mesh('p_left'); aw(m, brick, -13, s0, tL, 0, 8.1, (0, 0, (s0 + 13) / 3, 2.7)); aw(m, A_, s0, 8.72, tL, 0, 8.1, (0, 0, (8.72 - s0) / 9, 1)); aw(m, B_, 8.72, 20.3, tL, 0, 8.1, (-.21, 0, -.21 + 11.58 / 9, 1)); m.box(bits, *pw(20.3, 0)[:1], PY_ - tL * 0 + tL - .1 if 0 else PY_ - 2.98, 8.0, pw(-13, 0)[0], PY_ - 2.72, 8.2, COP, skip='', cut=2)
x1, x0 = pw(-13, 0)[0], pw(20.3, 0)[0]; m.quad(brick, (x0, 247.1, 0), (x0, 239.4, 0), (x0, 239.4, 8.1), (x0, 247.1, 8.1), (0, 0, 2.6, 2.7), 1.2); m.quad(slate, (x0, 247.1, 8.1), (x1, 247.1, 8.1), (x1, 243.2, 10.2), (x0, 243.2, 10.2), (0, 0, 8, 1.2), 3); m.quad(slate, (x1, 239.4, 8.1), (x0, 239.4, 8.1), (x0, 243.2, 10.2), (x1, 243.2, 10.2), (0, 0, 8, 1.2), 3); m.poly(brick, [(x0, 247.1, 8.1), (x0, 239.4, 8.1), (x0, 243.2, 10.2)], [(0, 0), (2.5, 0), (1.2, .7)]); m.quad(rear, (x0, 239.4, 0), (x1, 239.4, 0), (x1, 239.4, 8.1), (x0, 239.4, 8.1), (0, 0, 4, 1), 3)
for a, b, z0, z1 in ((6.02, 6.36, 0, 2.62), (7.64, 7.98, 0, 2.62), (6.02, 7.98, 2.3, 2.72)): m.box(tp, pw(b, 0)[0], 247.1, z0, pw(a, 0)[0], 247.24, z1, (0, 0, .2, 1.2), (0, 0, .07, 1.2), skip='fd', cut=.5)
add(m); solid((x0 + x1) / 2, 243.2, x1 - x0, 7.8, 0, 12)
m = Mesh('p_right'); aw(m, brick, -13, 22, tR, 0, 9.4, (0, 0, 35 / 3, 3.13), right=True); xr = pw(22, 0)[0]; m.quad(slate, (xr, 250.6 - .02, 9.4), (x1, 250.58, 9.4), (x1, 254.5, 11.4), (xr, 254.5, 11.4), (0, 0, 8, 1.2), 3); m.quad(slate, (x1, 258.4, 9.4), (xr, 258.4, 9.4), (xr, 254.5, 11.4), (x1, 254.5, 11.4), (0, 0, 8, 1.2), 3); m.quad(rear, (x1, 258.4, 0), (xr, 258.4, 0), (xr, 258.4, 9.4), (x1, 258.4, 9.4), (0, 0, 4, 1), 4); add(m); solid((xr + x1) / 2, 254.5, x1 - xr, 7.8, 0, 12)
m = Mesh('p_end'); PS = T('pier_stone'); e0 = pw(20.0, 0)[0]; m.box(PS, e0 - 3, 250 + .62 - 1.78, 0, e0, 250.62, 6.85, (0, 0, 1.5, 3.4), (0, 0, .9, 3.4), skip='td', cut=.7); m.box(bits, e0 - 3.2, 248.75, 6.8, e0 + .18, 250.7, 7.02, COP, cut=1); bk = pw(22.6, 0)[0]; m.quad(brick, (bk, 247.1 - 8.0, 0), (bk, 249, 0), (bk, 249, 6.6), (bk, 239.1, 6.6), (0, 0, 3.3, 2.2), 1) if 0 else m.quad(brick, (bk, 239, 0), (bk, 249, 0), (bk, 249, 6.6), (bk, 239, 6.6), (0, 0, 3.3, 2.2), 1); m.box(bits, bk - .4, 239, 6.6, bk + .15, 249, 6.8, METAL, cut=2); add(m); solid(e0 - 1.5, 249.7, 3, 1.8, 0, 9); solid(bk - .3, 222, .6, 56, 0, 9)
PIPE = SW(5); m = Mesh('p_pipes')
def drain(s, t, h, r=.075):
    x, y = pw(s, t); cyl(m, rb, (x, y, .05), r, r, h, 8, PIPE, cap=False, cut=1.2); [cyl(m, rb, (x, y, z), r * 1.35, r * 1.35, .12, 8, PIPE) for z in (.1, 2.1, 4.0, 5.9, 7.6)]
drain(8.72, tL + .11, 8.0); drain(4.05, tR - .11, 9.2, .085); drain(-3, tR - .11, 9.2); drain(-6, tL + .11, 8); drain(17.5, tL + .1, 8); add(m)
# gas-style lamp
m = Mesh('p_lamp'); lx, ly = pw(19.14, .2 - .06); lathe(m, rb, lx, ly, [(.15, .05), (.14, .5), (.075, .62), (.045, .75), (.035, 2.85), (.09, 2.92)], 7, .4); darken(m, 0); gm = T('glow_gas'); lathe(m, gm, lx, ly, [(.10, 2.95), (.19, 3.33)], 4, 1, math.pi / 4); lathe(m, bits, lx, ly, [(.23, 3.33), (.10, 3.48), (.02, 3.62)], 4, .4, math.pi / 4); add(m); solid(lx, ly, .3, .3, 0, 4); LAMP.append([round(lx, 2), round(ly, 2), 3.15, 'gas'])
# --- the cathedral behind it
m = Mesh('dome_all'); dx, dy = pw(92, -5.35); AT, FR, BA = T('dome_attic'), T('dome_frieze'), T('dome_bay'); n = 32
lathe(m, dst, dx, dy, [(18.4, 14), (17.5, 29), (16.4, 33.5), (15.2, 37.6)], n, 12, cut=0); m.poly(dst, [(dx + 15.2 * math.cos(2 * math.pi * i / n), dy + 15.2 * math.sin(2 * math.pi * i / n), 37.6) for i in range(n)], [(i / 8, 0) for i in range(n)]); lathe(m, T('dome_bay'), dx, dy, [(11.3, 37.6), (11.3, 50)], n, 16); lathe(m, FR, dx, dy, [(14.4, 49.4), (14.8, 52.8)], n, 20); lathe(m, dst, dx, dy, [(14.4, 49.4), (11.3, 49.4)][::-1], n, 6); lathe(m, dst, dx, dy, [(14.8, 52.8), (12.9, 53.2)], n, 6); lathe(m, AT, dx, dy, [(12.9, 53.2), (12.7, 57.6)], n, 24)
for i in range(24): a = 2 * math.pi * i / 24; cyl(m, dst, (dx + 13.6 * math.cos(a), dy + 13.6 * math.sin(a), 37.6), .62, .50, 11.8, 7, (0, 0, .3, 1), cap=False, cut=6); m.at(dx + 13.6 * math.cos(a), dy + 13.6 * math.sin(a), 0, math.degrees(a)); m.box(dst, -.8, -.8, 37.6, .8, .8, 38.3, (0, 0, .2, .1), skip='d'); m.box(dst, -.75, -.75, 48.7, .75, .75, 49.4, (0, 0, .2, .1), skip='t'); m.at(0, 0)
lathe(m, lead, dx, dy, [(13.0 * math.cos(math.radians(a)) , 57.6 + 13.4 * math.sin(math.radians(a))) for a in (0, 14, 28, 42, 55, 67, 78)], n, 32); LZ = 57.6 + 13.1
lathe(m, dst, dx, dy, [(3.3, LZ - .6), (3.3, LZ + .8)], 8, 4); [m.at(dx, dy, 0, 45 * i) or m.box(dst, 1.9, -.5, LZ + .8, 2.9, .5, LZ + 4.2, (0, 0, .1, .5), cut=0) for i in range(8)]; m.at(0, 0); lathe(m, T('dome_attic'), dx, dy, [(2.0, LZ + .8), (2.0, LZ + 4.2)], 8, 8); lathe(m, dst, dx, dy, [(3.1, LZ + 4.2), (3.1, LZ + 4.8), (2.1, LZ + 5.1), (2.1, LZ + 7.4), (2.4, LZ + 7.7), (1.9, LZ + 8.7), (.7, LZ + 9.7), (.5, LZ + 10.2)], 8, 4)
GO = T('dome_stone'); lathe(m, GO, dx, dy, [(.2, LZ + 10.0), (.62, LZ + 10.6), (.2, LZ + 11.2)], 7, 1); m.at(dx, dy, LZ + 11.2, 90); m.box(GO, -.18, -.18, 0, .18, .18, 3.0, (0, 0, .1, .3)); m.box(GO, -1.05, -.17, 1.5, 1.05, .17, 1.9, (0, 0, .3, .1)); m.at(0, 0)
def church(s0, s1, t0, t1, h, up_=True):
    (xa, ya), (xb, yb) = pw(s1, t1), pw(s0, t0); X0, X1, Y0, Y1 = min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb)
    for a, b in (((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0)), ((X0, Y0), (X1, Y0))):
        L = math.dist(a, b); k = max(1, round(L / 6.5)); f = h / 2; m.at(*a, 0, ang(*a, *b)); [m.quad(BA, (0, 0, z), (L, 0, z), (L, 0, z + f - 1.6), (0, 0, z + f - 1.6), (0, 0, k, 1), 6) for z in (0, f)]; [m.box(FR, -.5, -.5, z + f - 1.6, L + .5, .5, z + f, (0, 0, k * 1.5, 1), skip='bd', cut=6) for z in (0, f)]
    m.at(0, 0); m.quad(lead, (X0, Y0, h), (X1, Y0, h), (X1, Y1, h), (X0, Y1, h), (0, 0, 6, 6), 8)
church(74, 112, -4.4, 24, 32); church(80, 108, -34, -4.4, 27.5); church(84, 150, -18, 8, 30); church(66, 74, -4.4, 8, 29.5) if 0 else None
add(m)

# ======================================================================= houses along the bay and the flat roof (O)
row('hw1', HX, WL - 14.8, 90, 11, 3, w=4.55, seed=0, d=8, sheets='bca'); row('hw2', HX, 250.62, 90, 18, 3, w=4.6, seed=1, d=8, sheets='abc'); wall('hw_end', [(HX, 333.4), qw(E0, -9.5)], 3, stock, (4, .7), t=.25)
OZ = 9.3; ox, oy = -545., WL + 3.7; print('O cam', ox, oy); RX0, RX1, RY0, RY1 = HX - 8 - 22.5, HX - 8, WL, 239.3; print('roof', RX0, RX1)
O = Cam(632, 1470, 1.7); oc = frame(ox, oy, 180)                                                 # s runs west along the parapet, t < 0 is south
m = Mesh('o_roof'); G(m, felt, RX0, RY0, RX1, RY1, OZ, 3.4, 1.0); m.quad(rear, (RX0, RY0, 0), (RX1, RY0, 0), (RX1, RY0, OZ), (RX0, RY0, OZ), (0, 0, 2.5, 1), 3); m.quad(brick, (RX0, RY1, 0), (RX0, RY0, 0), (RX0, RY0, OZ), (RX0, RY1, OZ), (0, 0, 11, 3.1), 2); m.quad(brick, (RX1, RY0, 7), (RX1, RY1, 7), (RX1, RY1, OZ), (RX1, RY0, OZ), (0, 0, 11, .8), 3); m.quad(brick, (RX1, RY1, 0), (RX0, RY1, 0), (RX0, RY1, OZ), (RX1, RY1, OZ), (0, 0, 7, 3.1), 3); add(m); solid((RX0 + RX1) / 2, (RY0 + RY1) / 2, RX1 - RX0, RY1 - RY0, 0, OZ)
ob = T('brick_roof'); SY0, SY1 = 222., 226.2                                                       # the gap where the stairs arrive
m = Mesh('o_parapet'); ph_ = .52
def para(a, b, w=.5):
    L = math.dist(a, b); m.at(*a, OZ, ang(*a, *b)); m.box(ob, 0, 0, 0, L, w, ph_ - .12, (0, 0, L / 3, .133), (0, 0, .17, .133), skip='td', cut=.45); m.box(bits, -.05, -.08, ph_ - .12, L + .05, w + .08, ph_ + .03, (0, COP[1], L / 2.6, COP[3]), COP, (0, COP[1], L / 2.6, COP[3]), cut=.45); c = m.M @ Vector((L / 2, w / 2, 0)); solid(c.x, c.y, L, w, ang(*a, *b), OZ + 2.6, OZ - .5); m.at(0, 0)
para((RX0, RY0), (RX1, RY0)); para((RX1, RY0), (RX1, RY1)); para((RX1, RY1), (RX0, RY1)); para((RX0, RY1), (RX0, SY1)); para((RX0, SY0), (RX0, RY0)); add(m)
# the big chimney stack against the parapet
m = Mesh('o_stack'); sx = ox - 2.67; m.at(sx - .50, WL - 1.75, OZ, 0); W1, D1 = .50, 1.72; m.box(ob, 0, 0, -3, W1, D1, 1.10, (0, 0, .17, 1.37), (0, 0, .57, 1.37), skip='td', cut=.4); m.box(bits, -.08, -.08, 1.10, W1 + .08, D1 + .08, 1.33, COP, COP, COP, cut=.5)
for i, (px, py) in enumerate(((.30, .27), (.34, .84), (.30, 1.42), (.02, .62), (.06, 1.14))): M0 = m.M.copy(); m.M = M0 @ Matrix.Translation((px, py, 1.31)); lathe(m, T('pot_clay'), 0, 0, [(.185, 0), (.150, .72)], 12, 1); lathe(m, bits, 0, 0, [(.150, .72), (.115, .72), (.10, .55)], 12, .3); m.M = M0
m.at(sx - .1, WL - .62, OZ + 1.1, 0); m.box(bits, -.017, -.017, 0, .017, .017, 2.35, METAL, skip='d'); m.at(sx - .1, WL - .62, OZ + 3.32, 112); m.box(bits, -.35, -.02, 0, 1.35, .02, .035, METAL); [m.box(bits, -.05 + i * .17, -.17 + i * .012, .035, -.035 + i * .17, .17 - i * .012, .05, METAL) for i in range(9)]; [m.box(bits, -.36, -.26, z, -.345, .26, z + .015, METAL) for z in (-.2, -.1, 0, .1, .2)]; m.box(bits, -.36, -.015, -.24, -.33, .015, .25, METAL); m.at(0, 0); add(m)
# dish, pigeons
m = Mesh('o_birds'); GR = PIGEON
def pigeon(s, a, k=1.):
    x, y = oc(s, -3.42); m.at(x, y, OZ + ph_ + .03, a); R = lambda f: f * k
    for (xa, za, ra), (xb, zb, rb_), c in (((-.17, .10, .018), (-.05, .115, .055), DARK), ((-.05, .115, .055), (.05, .135, .062), GR), ((.05, .135, .062), (.10, .19, .034), GR), ((.10, .19, .034), (.115, .235, .034), PIGEON), ((.115, .235, .034), (.155, .245, .012), DARK)):
        for i in range(6): p, q = 2 * math.pi * i / 6, 2 * math.pi * (i + 1) / 6; f = lambda xx, zz, rr, t_: (R(xx), R(rr * math.cos(t_)), R(zz + rr * math.sin(t_))); m.quad(rb, f(xa, za, ra, q), f(xa, za, ra, p), f(xb, zb, rb_, p), f(xb, zb, rb_, q), c)
    [m.box(rb, R(.0 - .005), R(j - .005), 0, R(.005), R(j + .005), R(.09), RED, skip='td') for j in (-.02, .02)]; m.at(0, 0)
for s, a in ((5.0, 150), (5.75, 200), (8.2, 160), (9.0, 215)): pigeon(s, a, .85)
x, y = oc(6.5, -5.1); m.at(x, y, OZ - 1.5, 135); m.box(bits, -.03, -.03, 0, .03, .03, 1.75, METAL); M0 = m.M.copy(); m.M = M0 @ Matrix.Translation((0, -.05, 1.95)) @ Matrix.Rotation(math.radians(72), 4, 'X'); lathe(m, rb, 0, 0, [(.02, 0), (.15, .02), (.26, .07)], 12, 1); lathe(m, rb, 0, 0, [(.26, .07), (.15, .015), (.02, -.005)], 12, 1)
for i in range(len(m.uv) - 48, len(m.uv)): m.uv[i] = [(WHITE[0] + (WHITE[2] - WHITE[0]) * (a % 1), WHITE[1] + (WHITE[3] - WHITE[1]) * b) for a, b in m.uv[i]]
m.at(0, 0); add(m)
# stairs up from the yard behind the alley: along the west wall of the roof building
stx0, stx1 = RX0 - 1.3, RX0; n = 34; m = Mesh('o_stairs'); y0 = 236.6; ru = .305; ri = (OZ - .05) / n
for i in range(n): z = .05 + ri * (i + 1); y = y0 - ru * i; m.box(bits, stx0, y - ru, z - ri - .04, stx1, y + .02, z, METAL, cut=0); [solid((stx0 + stx1) / 2, y - ru * (k + .5) / 3, 1.3, ru / 3 + .02, 0, z - ri + ri * (k + 1) / 3, z - .4) for k in range(3)]
yt = y0 - ru * n; m.box(bits, stx0, SY0 - .2, OZ - .06, stx1, yt, OZ, METAL); solid((stx0 + stx1) / 2, (SY0 + yt) / 2 - .1, 1.3, yt - SY0 + .2, 0, OZ, OZ - .3); print('stairs top y', yt, 'gap', SY0, SY1)
for i in range(0, n + 1, 4): z = .05 + ri * i; y = y0 - ru * i; m.box(bits, stx0, y - .02, z, stx0 + .04, y + .02, z + 1.0, METAL)
m.quad(bits, (stx0, y0, 1.05), (stx0, yt, OZ + 1.0), (stx0, yt, OZ + 1.06), (stx0, y0, 1.11), METAL); m.quad(bits, (stx0, yt, OZ + 1.0), (stx0, y0, 1.05), (stx0, y0, 1.11), (stx0, yt, OZ + 1.06), METAL); add(m); solid(stx0 - .1, (y0 + SY0) / 2 - .4, .2, y0 - SY0 - .2, 0, OZ + 3, 2.2); solid((stx0 + stx1) / 2, SY0 - .3, 1.5, .3, 0, OZ + 3, OZ - .5)
m = Mesh('o_yard'); G(m, T('cobbles'), bk, 200, RX0, 247.2, .05, 2.6, 1.0); add(m); wall('yard_s', [(bk, WL + 2), (RX0, WL + 2)], 3, stock, (4, .7), t=.25); lamp(bk + .5, 238.5, 4.6, 0, 'pale', .05)
# terraces the roof looks over, warehouses, tank, factory chimney
row('t1', -545.8, 175.6, 172, 10, 2, w=4.5, seed=3, d=8, sheets='bca', bays=False, col=False, lits=(1, 0)); K = 0
for k, (x, y, n_, kd) in enumerate(((-592, 188, 7, 3), (-538, 152, 13, 2), (-600, 160, 9, 2), (-520, 128, 14, 3), (-590, 134, 9, 2), (-505, 104, 14, 2), (-575, 108, 14, 3), (-500, 78, 16, 2), (-580, 80, 14, 2), (-500, 50, 18, 3), (-585, 52, 14, 2), (-600, 212, 9, 2), (-606, 28, 12, 3), (-500, 22, 22, 2))): row('far_t%d' % k, x, y, 172, n_, kd, seed=k + 2, detail=0, bays=False, cutf=0, col=False, d=8)
od, orr = frame(ox, oy, 226), None
def far_(u, d): return od(d, (u - 360) / 1065 * d)
m = Mesh('far_sheds'); x, y = far_(520, 100); tower(m, 'lit_shed', x, y, 46, 16, 12.5, 142, rep=1.5); x, y = far_(330, 135); tower(m, 'lit_shed', x, y, 60, 18, 13, 140, rep=2); x, y = far_(690, 92); tower(m, 'lit_shed', x, y, 22, 14, 10.5, 142, rep=.7); add(m)
m = Mesh('far_tank'); x, y = far_(641, 86); z0 = 11.4; m.at(x, y, 0, 20); [m.box(bits, a * 1.8 - .1, b * 1.8 - .1, z0 - 1, a * 1.8 + .1, b * 1.8 + .1, z0 + 3.0, METAL) for a in (-1, 0, 1) for b in (-1, 0, 1)]; [m.quad(bits, (-1.8, s * 1.8, z0 + a), (1.8, s * 1.8, z0 + b), (1.8, s * 1.8, z0 + b + .14), (-1.8, s * 1.8, z0 + a + .14), METAL) or m.quad(bits, (1.8, s * 1.8, z0 + b), (-1.8, s * 1.8, z0 + a), (-1.8, s * 1.8, z0 + a + .14), (1.8, s * 1.8, z0 + b + .14), METAL) for s in (-1, 1) for a, b in ((0, 2.8), (2.8, 0), (1.4, 1.4))]; m.at(x, y); cyl(m, rb, (0, 0, z0 + 3), 1.9, 1.9, 2.9, 10, TANK); cyl(m, bits, (0, 0, z0 + 5.9), 2.05, .05, .9, 10, METAL, cap=False); m.at(0, 0); x, y = far_(684, 100); lathe(m, stock, x, y, [(1.15, 0), (1.05, 8), (.95, 16), (.86, 22.6), (1.0, 22.9), (1.0, 23.6)], 9, 2); add(m)
m = Mesh('far_cityline')
for u, tp_, w_, t, D_ in ((258, 580, 30, 'lit_t1', 470), (301, 556, 20, 'lit_t2', 480), (323, 578, 28, 'lit_t1', 460), (398, 524, 30, 'lit_t2', 470), (432, 546, 20, 'lit_t1', 490), (456, 580, 32, 'lit_t2', 450), (543, 575, 32, 'lit_t1', 460), (565, 566, 20, 'lit_t2', 490), (592, 590, 40, 'lit_t3', 430), (240, 612, 40, 'lit_t1', 430), (372, 606, 40, 'lit_t2', 420), (150, 596, 34, 'lit_t2', 480), (90, 570, 26, 'lit_t1', 490), (660, 600, 40, 'lit_t2', 480), (720, 584, 26, 'lit_t1', 470), (-20, 590, 40, 'lit_t2', 480), (790, 600, 40, 'lit_t1', 480)): x, y = far_(u, D_); h = 11 + (632 - tp_) / 1065 * D_; w = w_ / 1065 * D_ * .92; tower(m, t, x, y, w, w, h, 226 + 90, rep=w / 34, vo=(0, h / 95))
x, y = far_(497, 455); GH = T('lit_gherkin'); lathe(m, GH, x, y, [(7.4, 0), (9.0, 14), (9.6, 26), (9.2, 38), (7.6, 49), (5.2, 57), (2.4, 62.4), (.1, 64.5)], 14, 3)
for i in range(len(m.uv) - 14 * 7, len(m.uv)): j = (i - (len(m.uv) - 14 * 7)) // 14; z_ = [0, 14, 26, 38, 49, 57, 62.4, 64.5]; m.uv[i] = [(a, (z_[j] + (z_[j + 1] - z_[j]) * b) / 64.5) for a, b in m.uv[i]]
add(m)

# ======================================================================= the roof bar (N)
NP = (-263., 167.); NY = 16.9; NF = 17.15; nd = frame(*NP, NY); C0_ = nd(4.58, -.95); e1 = lambda s, t=0: frame(*C0_, 9.95)(s, t); e2 = lambda s, t=0: frame(*C0_, -108.05)(s, t); print('bar corner', C0_, e1(15), e2(11.6))
A1, A2 = e1(15.5), e2(11.5); deck_ = [A2, C0_, A1, (A1[0], 185.), (-279., 185.), (-279., A2[1])]
m = Mesh('n_deck'); dt = T('deck_tile'); X0, X1, Y0, Y1 = -279., A1[0], A2[1], 185.
quad4(m, dt, [(-279, A2[1]), A2, C0_, (-279, C0_[1])], NF, 2, .7); quad4(m, dt, [(-279, C0_[1]), C0_, (C0_[0], 185), (-279, 185)], NF, 2, .7); quad4(m, dt, [C0_, A1, (A1[0], 185), (C0_[0], 185)], NF, 2, .8); add(m)
m = Mesh('n_walls'); BW = T('stock'); L0 = 0
for a, b in zip(deck_, deck_[1:] + deck_[:1]): L = math.dist(a, b); m.at(*a, 0, ang(*a, *b)); m.quad(BW, (0, 0, -2.2), (L, 0, -2.2), (L, 0, NF - .35), (0, 0, NF - .35), (L0 / 4, 0, (L0 + L) / 4, 4.5), 4); m.box(bits, -.05, -.1, NF - .35, L + .05, .28, NF + .02, (0, COP[1], L / 3, COP[3]), skip='d', cut=1.5); L0 += L
m.at(0, 0); add(m)
GL = mat('glass_panel', 'glass_panel', alpha=True); m = Mesh('n_glass'); mf = Mesh('n_frame')
def balus(a, b, n):
    L = math.dist(a, b); r = ang(*a, *b)
    for q in (m, mf): q.at(*a, NF, r)
    m.quad(GL, (0, .12, .10), (L, .12, .10), (L, .12, 1.02), (0, .12, 1.02), (0, 0, n, 1)); mf.box(rb, -.03, .04, 1.02, L + .03, .2, 1.1, DISH, cut=1.2); mf.box(rb, -.03, .05, 0, L + .03, .19, .10, DISH, cut=1.2); [mf.box(rb, L * i / n - .035, .06, 0, L * i / n + .035, .18, 1.05, DISH, skip='td', cut=.6) for i in range(n + 1)]; c = mf.M @ Vector((L / 2, .1, 0)); solid(c.x, c.y, L, .25, r, NF + 2.6, NF - .5)
balus(A2, C0_, 6); balus(C0_, A1, 11); balus(A1, (A1[0], 185), 8); balus((A1[0], 185), (-279, 185), 20); balus((-279, 185), (-279, A2[1]), 14); balus((-279, A2[1]), A2, 8)
m.at(0, 0); mf.at(0, 0); add(mf); add(m)
# canopy with blue spots, bar counter below it
c0, c1 = nd(16.3, -2.75), nd(10.4, -3.85); CX1, CY0 = c0[0], (c0[1] + c1[1]) / 2 + .1; CX0, CY1 = CX1 - 15, CY0 + 7.2; print('canopy', CX0, CX1, CY0, CY1); m = Mesh('n_canopy'); z0 = NF + 2.95
m.box(rb, CX0, CY0, z0, CX1, CY1, z0 + .28, WHITE, WHITE, DARK, cut=1.0, bottom=WHITE); [m.box(rb, x, y, NF, x + .2, y + .2, z0, WHITE, cut=.7, skip='td') for x in (CX0 + .3, (CX0 + CX1) / 2, CX1 - .9) for y in (CY0 + .25, CY1 - .5)]; gb = T('glow_blue'); BL = []
for i in range(6):
    for j in range(2): x, y = CX1 - 1.3 - i * 2.5, CY0 + 1.0 + j * 4; m.box(gb, x - .09, y - .09, z0 - .06, x + .09, y + .09, z0 - .001, skip='t'); BL.append((x, y)); LAMP.append([round(x, 2), round(y, 2), z0 - .1, 'blue'])
m.box(rb, CX0 + 1, CY1 - 1.7, NF, CX1 - 3, CY1 - 1.0, NF + 1.1, BLACK, cut=1); m.box(rb, CX0 + .9, CY1 - 1.8, NF + 1.1, CX1 - 2.9, CY1 - .95, NF + 1.16, BENCH, cut=1); [m.box(gb, x, CY1 - .5, NF + 1.3 + .4 * (i % 2), x + .08, CY1 - .42, NF + 1.6 + .4 * (i % 2)) for i, x in enumerate([CX0 + 1.4 + .35 * k for k in range(28)])]; m.box(rb, CX0 + 1, CY1 - .38, NF, CX1 - 3, CY1 - .3, NF + 2.4, DARK, cut=1.5); add(m); solid((CX0 + CX1) / 2 - 1, CY1 - 1, CX1 - CX0 - 4, 1.8, 0, NF + 2.5, NF - .2)
m = Mesh('n_props'); GC = T('glow_cube'); CUB = []
def table(x, y, r=.42):
    cyl(m, rb, (x, y, NF), .30, .26, .04, 10, TABLE); cyl(m, rb, (x, y, NF + .04), .07, .07, .66, 6, TABLE, cap=False); cyl(m, rb, (x, y, NF + .70), r, r, .05, 12, TABLE); [m.poly(rb, [(x + r * math.cos(2 * math.pi * i / 12), y + r * math.sin(2 * math.pi * i / 12), NF + .70) for i in range(12)][::-1], [(TABLE[0] + .05, TABLE[1] + .05)] * 12)]; m.at(x, y, NF + .75, 25); m.box(GC, -.065, -.065, 0, .065, .065, .14, skip='d'); m.at(0, 0); [cyl(m, rb, (x + a, y + b, NF + .75), .03, .036, .14, 6, WHITE) for a, b in ((.24, .06), (-.2, .16), (.05, -.26))]; CUB.append((x, y)); LAMP.append([round(x, 2), round(y, 2), NF + .83, 'cube']); solid(x, y, .5, .5, 0, NF + .8, NF - .2)
def sofa(x, y, w, d, a, back=False):
    m.at(x, y, NF, a); m.box(rb, -w / 2, -d / 2, .12, w / 2, d / 2, .44, SOFA, cut=.5, skip='d'); m.box(rb, -w / 2 + .05, -d / 2 + .05, 0, w / 2 - .05, d / 2 - .05, .12, DARK, skip='td'); 
    if back: m.box(rb, -w / 2, d / 2 - .18, .44, w / 2, d / 2, .82, SOFA, cut=.5, skip='d')
    m.at(0, 0); solid(x, y, w, d, a, NF + .5, NF - .2)
table(*nd(3.82, -1.22)); table(*nd(9.0, -2.15)); sofa(*nd(7.9, -3.05), 1.35, .9, NY); sofa(*nd(3.45, -1.85), .95, .95, NY + 4); [sofa(x, y, 1.9, .85, a, True) for x, y, a in ((-271, 163.5, 0), (-276.8, 168, 90), (-271, 169.5, 180))]; table(-271, 166.6); table(-274.6, 172.6); [table(CX1 + dx_, 180.4) for dx_ in (1.6,)]; sofa(-262, 181.8, 1.9, .85, 0, True); table(-262, 180); add(m)
# lift lobby on the roof and its door on the quay
m = Mesh('n_lobby'); m.box(rb, -279, 181.6, NF, -274.6, 185, NF + 2.7, WHITE, cut=1, skip='d'); m.quad(T('lit_lift'), (-278.6, 181.58, NF + .02), (-275, 181.58, NF + .02), (-275, 181.58, NF + 2.65), (-278.6, 181.58, NF + 2.65)); m.quad(T('glow_blue'), (-279.02, WL - 13.6, .1), (-279.02, WL - 15.4, .1), (-279.02, WL - 15.4, 2.4), (-279.02, WL - 13.6, 2.4)) if 0 else None; add(m); solid(-276.8, 183.3, 4.4, 3.4, 0, NF + 3, NF - .2)
m = Mesh('n_quay'); m.box(stone, -280.5, 156, -2.2, A1[0] + 1.5, WL - 20.0, -.9, (0, 0, 12, .7), cut=6) ; m.box(rb, -277.2, 185.0, .05, -272.8, 185.14, 3.3, DARK, skip='bd'); m.quad(T('lit_lift'), (-272.9, 185.16, .06), (-277.1, 185.16, .06), (-277.1, 185.16, 3.12), (-272.9, 185.16, 3.12)); m.box(rb, -277.4, 185.1, 3.2, -272.6, 186.4, 3.34, WHITE, WHITE, WHITE, cut=1); add(m)
quay('nq', [(-276, WL), (-262, WL)], cap=True); quay('nq2', [(-262, WL), (-262, 184)], cap=True); quay('nq3', [(-279, WL), (-276, WL)]); railing('nq', [(-279, WL), (-262, WL), (-262, 185)]); rpave('nqp', -279, 185, -262, WL, 'n', cut=1.6, s=3, tex=flags, face=False); m = Mesh('ground_nq'); G(m, felt, -520, 150, -276, 190, -.03, 6, 30); add(m); wall('nq_s', [(-282, 190), (-279, 185)], 3.0, stock, (4, .7), t=.25); solid(-262, 185, 34, .3, 0, 6)
# south side of the southern quay
row('sq1', BX - 1, WL - 15, 180, 0, 2) if 0 else None; xx = -282.
for k, (w, h, t) in enumerate(((26, 15, 'lit_wharf'), (30, 8.5, 'lit_shed'), (0, 0, 'row'), (34, 19, 'lit_wharf'), (30, 8.5, 'lit_shed'), (0, 1, 'row'), (26, 13, 'lit_flats'))):
    if t == 'row': nh = 10 if h == 0 else 8; row('sq%d' % k, xx, WL - 15, 180, nh, 2 if h == 0 else 3, w=4.6, seed=k, d=8, bays=False); xx -= nh * 4.6
    else: m = Mesh('sq_%d' % k); tower(m, t, xx - w / 2, WL - 15 - 9, w, 18, h, 0, rep=w / (34 if t == 'lit_wharf' else 30 if t == 'lit_shed' else 20)); add(m); solid(xx - w / 2, WL - 24, w, 18, 0, 14); xx -= w
print('south quay buildings end at', xx, 'needs', HX); wall('sq_end', [(HX, WL - 14.9), (xx + .3, WL - 14.9)], 3, stock, (4, .7), t=.25) if xx > HX + .5 else None
# tunnel entrances: a brick drum each side of the river
TUN = []
for i, (x, y, a) in enumerate(((-318., WL - 9.6, 90), (4.5, 180., 0))):
    m = Mesh('p_tunnel%d' % i); TM = T('lit_tunnel'); n = 14
    for k in range(n):
        a0, a1 = [math.radians(a - 180 + 360 * q / n) for q in (k, k + 1)]; q = lambda t_, z, R=3.3: (x + R * math.cos(t_), y + R * math.sin(t_), z); m.quad(TM if n // 2 - 2 <= k < n // 2 + 2 else stock, q(a0, .05), q(a1, .05), q(a1, 3.6), q(a0, 3.6), ((k - n // 2 + 2) / 4, 0, (k - n // 2 + 3) / 4, 1) if n // 2 - 2 <= k < n // 2 + 2 else (k * .37, 0, k * .37 + .37, .9), 1.2)
    lathe(m, bits, x, y, [(3.45, 3.6), (3.45, 3.85), (3.2, 3.95)], n, 3); lathe(m, lead, x, y, [(3.2, 3.95), (2.7, 5.0), (1.6, 5.8), (.5, 6.1)], n, 14); lathe(m, T('glow_gas'), x, y, [(.5, 6.1), (.5, 6.7)], 8, 1); lathe(m, lead, x, y, [(.65, 6.7), (.02, 7.2)], 8, 4); add(m); solid(x, y, 5.4, 5.4, 0, 6); solid(x, y, 5.4, 5.4, 45, 6); TUN.append([x + 3.9 * math.cos(math.radians(a)), y + 3.9 * math.sin(math.radians(a)), a]); down_ = (x + 4 * math.cos(math.radians(a)), y + 4 * math.sin(math.radians(a)))
# closing off the ends of the docks
for y0 in (-26, 246): wall('dk_end%d' % (y0 > 0), [(12.8, y0), (22.7, y0)], 1.2, stock, (4, .4), t=.25); wall('dk_endb%d' % (y0 > 0), [(31.5, y0), (40.6, y0)], 1.2, stock, (4, .4), t=.25); solid(27, y0, 9.4, .3, 0, 3)
wall('dk_q', [(-6, 246), (12.8, 246)], 1.2, stock, (4, .4), t=.25); railing('dockr', [(-5.7, 262), (-5.7, 56)], .216); solid(-5.7, 140, .4, 230, 0, 3); wall('dk_ne', [(40.6, 203.5), (40.6, 246.2)], 2.2, stock, (4, .6), t=.25); wall('farq_e', [(204, 170), (204, 180)], 2, stock, (4, .6), t=.25); wall('pen_e', [(180, 80), (180, 96)], 2, stock, (4, .6), t=.25); wall('pen_s', [(76.4, 40), (86.2, 40), (86.2, 45)], 2, stock, (4, .6), t=.25); solid(130, 79.8, 100, .4, 0, 3); solid(41, 176, .1, .1, 0, .1)
lampposts()
# the boats are modelled in boats.py
# the low city all round, where nothing else stands
m = Mesh('far_low'); r = random.Random(5)
for i in range(420):
    a = r.uniform(0, 6.283); D_ = r.uniform(330, 860); x, y = -200 + D_ * 1.15 * math.cos(a), 200 + D_ * math.sin(a)
    if -290 < x < 0 and -330 < y < 700 or -640 < x < -270 and 10 < y < 640 or -20 < x < 330 and -80 < y < 420 or (x < -500 and -150 < y < 60 and x > -640): continue
    b = r.randrange(4); w, d, h = r.uniform(18, 48), r.uniform(14, 28), r.uniform(9, 20) * (1.5 if D_ > 600 else 1); tower(m, 'lit_far', x, y, w, d, h, r.uniform(-25, 25), rep=w / 60, vo=(b * .25 + .01, b * .25 + .01 + min(.23, h / 80)))
for y0, s in ((700, 1), (-330, -1)):
    for i in range(16): x = -290 + i * 20; h = r.uniform(12, 34); b = r.randrange(4); tower(m, 'lit_far', x, y0 + s * r.uniform(4, 30), 19, 16, h, 0, rep=.32, vo=(b * .25 + .01, b * .25 + .01 + min(.23, h / 80)))
add(m); m = Mesh('ground_far_ring'); G(m, felt, -300, 690, 60, 1100, -.02, 6, 90); G(m, felt, -300, -800, 60, -320, -.02, 6, 90); G(m, felt, 420, -800, 1200, 1100, -.02, 6, 200); G(m, felt, -1300, 620, -300, 1100, -.02, 6, 200); G(m, felt, -1300, -800, -300, -300, -.02, 6, 200); G(m, felt, 41, 620, 420, 1100, -.02, 6, 200); G(m, felt, 41, -800, 420, -260, -.02, 6, 200); G(m, felt, -1300, -300, -900, 620, -.02, 6, 200); add(m)

# ======================================================================= light
def light(kind, name, loc, e, col, **k): l = bpy.data.lights.new(name, kind); l.energy = e; l.color = col; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new(name, l); o.location = loc; bpy.context.collection.objects.link(o); return o
def down(name, x, y, z, e, col, r=.3, a=150): light('SPOT', name, (x, y, z), e, col, spot_size=math.radians(a), spot_blend=.6, shadow_soft_size=r)
PW = dict(sod=(1150, SOD), pale=(500, PALE))
for x, y, z, c in LAMP:
    if c in PW: down('lamp', x, y, z - .15, PW[c][0], PW[c][1], .25)
    elif c == 'gas': light('POINT', 'gas', (x, y - 0, z + .0), 95, GAS, shadow_soft_size=.12)
    elif c == 'globe': light('POINT', 'globe', (x, y, z + .02), 60, GLOBE, shadow_soft_size=.25)
    elif c == 'dot': light('POINT', 'dot', (x, y, z + .5), 26, PALE, shadow_soft_size=.2)
    elif c == 'blue': light('POINT', 'blue', (x, y, z - .15), 30, (.26, .30, 1), shadow_soft_size=.15)
    elif c == 'cube': light('POINT', 'cube', (x, y, z + .25), 9, (.30, .60, 1), shadow_soft_size=.1)
light('AREA', 'barwash', (-262, 172, NF + 7), 520, (.40, .38, 1), shape='RECTANGLE', size=16, size_y=12)
light('POINT', 'alleyfill', (*pw(3.5, -.8), 5.5), 105, (1, .70, .42), shadow_soft_size=.8); light('POINT', 'alleyfill2', (*pw(-6, -1), 4.5), 70, (1, .66, .36), shadow_soft_size=.8); light('POINT', 'alleyfill3', (*pw(12, -1.2), 5), 60, (1, .70, .42), shadow_soft_size=.8)
for a in range(0, 360, 45): x, y = dx + 32 * math.cos(math.radians(a)), dy + 32 * math.sin(math.radians(a)); light('SPOT', 'flood', (x * .9 + dx * .1, y * .9 + dy * .1, 74), 26000, (1, .88, .66), spot_size=math.radians(100), spot_blend=.6, shadow_soft_size=1.5).rotation_euler = (Vector((dx, dy, 66)) - Vector((x, y, 74))).to_track_quat('-Z', 'Y').to_euler(); o = light('SPOT', 'flood', (x, y, 42), 42000, (1, .84, .56), spot_size=math.radians(95), spot_blend=.6, shadow_soft_size=1.5); o.rotation_euler = (Vector((dx, dy, 52)) - o.location).to_track_quat('-Z', 'Y').to_euler()
for s, t in ((60, -8), (62, 6), (66, -24), (66, 20)): x, y = pw(s, t); o = light('SPOT', 'churchflood', (x, y, 10), 9000, (1, .82, .54), spot_size=math.radians(120), spot_blend=.7, shadow_soft_size=1.5); o.rotation_euler = (Vector((dx, dy, 24)) - o.location).to_track_quat('-Z', 'Y').to_euler()
for t, y in ((TUN[0], 0), (TUN[1], 0)): down('tunnel', t[0], t[1], 3.4, 90, PALE, .3, 160)
light('POINT', 'rooflight', (ox - 5, oy + 5, OZ + 5.5), 130, (.62, .50, .95), shadow_soft_size=1.2); light('POINT', 'stackwarm', (ox + 1.5, WL - 1.5, OZ - .5), 12, (1, .58, .28), shadow_soft_size=.6); down('lift', -275, 186.2, 3.1, 160, (.75, .82, 1), .3, 160); [light('POINT', 'terr', (*far_(u, d), 3.4), 230, SOD, shadow_soft_size=.6) for u, d in ((330, 30), (470, 34), (600, 45), (420, 62), (250, 60), (640, 70))]; [light('POINT', 'tanklight', (*far_(u, d), z), 700, SOD, shadow_soft_size=.6) for u, d, z in ((650, 78, 13), (690, 90, 15), (600, 80, 12))]

if __name__ == '__main__':
    print('TRIS', sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons), sorted([(sum(len(p.vertices) - 2 for p in o.data.polygons), o.name) for o in objs])[-14:])
    if os.environ.get('QUICK'): sys.exit()
    far = [o for o in objs if o.name.startswith(('far', 'ground_far', 'row_far'))]; near = [o for o in objs if o not in far and not o.name.startswith('tree')]; trees = [o for o in objs if o.name.startswith('tree')]
    import time; t0 = time.time(); bake(near, 32); bake(far, 5); bake(trees, 8); treelib.settle(trees); print('GLB bake seconds', round(time.time() - t0))
    bpy.ops.file.make_paths_absolute(); os.makedirs(HERE + '/blend', exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=HERE + '/blend/shot_r.blend')
    root = os.path.normpath(HERE + '/../..'); POS.update(P=[PX, PY_], O=[ox, oy, OZ], N=[*NP, NF], Q=[*QP], tun=TUN, ang=dict(QH=QH, YQ=math.degrees(YAWQ), NY=NY), bar=[[-275, 186.6], [-276.8, 180.4]], alley=[e0, x1, PY_ - .55, PY_ + 2.9], gas=[lx, ly, 3.15], boat=[0, 0], roof=[RX0, RX1, RY0, RY1], bay=[HX, BX, WL], canopy=[CX0, CX1, CY0, CY1])
    open(root + '/js/data/river-map.js', 'w').write('// written by tools/blender/shot_r.py: Blender X/Y metres. col = [x, y, width, depth, rotation, bottom, top]\nexport default ' + json.dumps(dict(col=COL, lamps=LAMP, pos=POS), separators=(',', ':')) + ';\n')
    export(objs, root + '/assets/river/river.glb'); print('LAMP', len(LAMP), 'COL', len(COL), 'OBJ', len(objs))
