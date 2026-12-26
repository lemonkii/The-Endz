"""London Bridge station, at street level: real fronts for the walls the map gives it, and the hall that runs through under the tracks from Tooley Street to St Thomas Street.
Reads station_plan.json (written by city.py). Blender axes: x east, y north (minus the game's z). blender -b --factory-startup --python build_station.py"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; reset(); QUICK = 'quick' in sys.argv; PLAN = json.load(open(HERE + '/station_plan.json')); HV = PLAN['HV']; M_ = {}; T = lambda n: M_.setdefault(n, mat(n, n)); GL = lambda: M_.setdefault('g', mat('glow_loop', 'glow_loop', emit=True)); BT = lambda: T('tube_bits')
cell = lambda i, a=0, b=0, c=1, d=1: ((i % 4 + a) / 4 + .002, 1 - (i // 4 + 1 - b) / 4 + .002, (i % 4 + c) / 4 - .002, 1 - (i // 4 + 1 - d) / 4 - .002); gl = lambda x0, y0, x1, y1: (x0 / 1024 + .0005, 1 - y1 / 1024 + .0005, x1 / 1024 - .0005, 1 - y0 / 1024 - .0005)
CREAM, BLUE, RED, DARK = cell(7, .05, .55, .45, .95), cell(7, .55, .55, .95, .95), cell(7, .05, .05, .45, .45), cell(7, .55, .05, .95, .45); STEEL, YEL, GREY, BLK = cell(8, .05, .55, .45, .95), cell(8, .55, .55, .95, .95), cell(8, .05, .05, .45, .45), cell(8, .55, .05, .95, .45); LITE, WARM, LBS, DEP, UND = gl(520, 752, 1010, 806), gl(520, 818, 1010, 870), gl(0, 876, 1023, 949), gl(0, 950, 1023, 1023), gl(0, 576, 1023, 675)
from signlib import *; BARS.update(bt=BT, gl=GL, bar=STEEL, back=DARK); FLAP, UPT, TIK, OUT, TRN = gl(0, 216, 1023, 471), gl(0, 472, 511, 575), gl(512, 472, 1023, 575), gl(0, 676, 511, 747), gl(512, 676, 1023, 747)
A, B = PLAN['hall']; HL = math.dist(A, B); ux, uz = (B[0] - A[0]) / HL, (B[1] - A[1]) / HL; HW = PLAN['hw']; CX, CZ = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2; SOL = []
def lamp(x, y, z, e, c=(1, .88, .66), r=.4): l = bpy.data.lights.new('l', 'POINT'); l.energy = e; l.color = c; l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); o.location = m.M @ Vector((x, y, z)); bpy.context.collection.objects.link(o)
# ---- outside: one tall glazed arch after another, a hand's width in front of the plain brick
f = Mesh('lb_fronts'); n = 0
for x0, z0, x1, z1, inner in PLAN['edges']:
    if inner: continue
    L = math.dist((x0, z0), (x1, z1)); dx, dz = (x1 - x0) / L, (z1 - z0) / L; nx, nz = dz, -dx; k = max(1, round(L / 9)) if L > 6.8 else 0; o = .07
    if not k: continue
    for i in range(k):
        a, b = L * i / k, L * (i + 1) / k; w = b - a; P = lambda s, z, oo=o: (x0 + dx * s + nx * oo, -(z0 + dz * s + nz * oo), z); u0, u1 = (.5 - min(1, w / 9) / 2, .5 + min(1, w / 9) / 2)
        f.quad(T('lit_lbfront'), P(b, -.08), P(a, -.08), P(a, HV + .05), P(b, HV + .05), (u0, 0, u1, 1), 3); n += 1
    for s0, s1, z, h, d in ((0, L, HV + .05, .22, .28), (0, L, 3.55, .14, .16)): f.quad(BT(), P(s1, z, d), P(s0, z, d), P(s0, z + h, d), P(s1, z + h, d), CREAM if h > .2 else DARK, 4); f.quad(BT(), P(s0, z + h, 0), P(s1, z + h, 0), P(s1, z + h, d), P(s0, z + h, d), CREAM, 4); f.quad(BT(), P(s1, z, 0), P(s0, z, 0), P(s0, z, d), P(s1, z, d), DARK, 4)
print('FRONTS', n)
# ---- the hall, in its own axes: s along it from Tooley Street, t across. at() turns them into the map
rot = math.degrees(math.atan2(-uz, ux)); m = Mesh('lb_hall').at(A[0], -A[1], 0, rot); s0, s1 = 6.5, HL - 6.5; H = HV - 1.25; W = HW - .35; Z = .058
def q(t, *a): m.quad(t, *a)
N = round((s1 - s0) / 4); st = (s1 - s0) / N; TU = PLAN['tubes']; lb = next(t for t in TU if t[0] == 'LBG'); w2l = lambda x, z: ((x - A[0]) * ux + (z - A[1]) * uz, (x - A[0]) * uz - (z - A[1]) * ux); ks, kt = w2l(lb[2], lb[3]); ka = lb[4]; e_ = w2l(lb[2] + math.cos(ka) * 7.4, lb[3] - math.sin(ka) * 7.4); hole = (min(ks, e_[0]), max(ks, e_[0]), min(kt, e_[1]) - 1.45, max(kt, e_[1]) + 1.45); _k = [w2l(lb[2] + u * math.cos(ka) + v * math.sin(ka), lb[3] - u * math.sin(ka) + v * math.cos(ka)) for u in (-.8, 8.9) for v in (-2.3, 2.3)]; kio = (min(p[0] for p in _k), max(p[0] for p in _k), min(p[1] for p in _k), max(p[1] for p in _k)); print('stairs in the hall', hole, 'their kiosk', [round(v, 1) for v in kio], 'hall', s0, s1)
def slab(a0, b0, a1, b1): m.quad(T('tube_floor'), (a0, b0, Z), (a1, b0, Z), (a1, b1, Z), (a0, b1, Z), (0, 0, (a1 - a0) / 2, (b1 - b0) / 2), 2.4)
for i in range(N):
    a, b = s0 + i * st, s0 + (i + 1) * st; m.quad(T('tube_timber'), (a, W, H), (b, W, H), (b, -W, H), (a, -W, H), (0, 0, st / 3, W * 2 / 3), 3.)
    for c in sorted({a, *[v for v in hole[:2] if a + .01 < v < b - .01]}):
        d = min([v for v in (*hole[:2], b) if v > c + .001]); mid = (c + d) / 2
        if hole[0] < mid < hole[1]: slab(c, -W, d, hole[2]); slab(c, hole[3], d, W)
        else: slab(c, -W, d, W)
    for sd in (1, -1):                                       # the side walls: brick arches with a lit shutter or a timetable in each
        y = sd * W; pa, pb = ((a, y), (b, y)) if sd > 0 else ((b, y), (a, y)); m.quad(T('stock'), (*pa, 0), (*pb, 0), (*pb, H), (*pa, H), (0, 0, st / 4, H / 4), 1.6)

SOL += [((s0 + s1) / 2, sd * (W + .25), s1 - s0 + 1, .5, 0, H) for sd in (1, -1)]; COLS = []
for i in range(1, round((s1 - s0) / 12)):                     # two rows of concrete columns, wider at the head
    s = s0 + i * 12
    for t in (-7.2, 7.2):
        if kio[0] - 1.3 < s < kio[1] + 1.3 and kio[2] - 1.3 < t < kio[3] + 1.3: continue      # its wide head would come down on the kiosk's roof
        r0, r1 = .42, .62; pts = lambda r, z: [(s + r * math.cos(math.pi * 2 * k / 8 + .39), t + r * math.sin(math.pi * 2 * k / 8 + .39), z) for k in range(8)]; lo, hi, top = pts(r0, 0), pts(r0, H - 1.5), pts(r1 * 1.7, H)
        for k in range(8): j = (k + 1) % 8; m.quad(T('wall_grey'), lo[k], lo[j], hi[j], hi[k], (k / 16, .25, k / 16 + .06, .95), 1.6); m.quad(T('wall_grey'), hi[k], hi[j], top[j], top[k], (k / 16, .6, k / 16 + .06, .9), 1.6)
        COLS.append((s, t)); SOL.append((s, t, .78, .78, 0, H))
for i in range(int((s1 - s0) / 6)):                          # light strips
    s = s0 + 3 + i * 6
    for t in (-10.6, -3.6, 3.6, 10.6): m.box(BT(), s - 1.3, t - .1, H - .1, s + 1.3, t + .1, H, GREY, GREY, GREY, skip='td'); m.quad(GL(), (s - 1.3, t + .1, H - .102), (s + 1.3, t + .1, H - .102), (s + 1.3, t - .1, H - .102), (s - 1.3, t - .1, H - .102), WARM)
    lamp(s, -7, H - 1.2, 170); lamp(s, 7, H - 1.2, 170)
for s, d in ((s0 + 26, 1), (s1 - 26, -1)):                    # departure boards, hung across, facing whoever comes in
    for t in (-3.4, 3.4):
        m.box(BT(), s - .10, t - 2.66, 3.22, s + .10, t + 2.66, 5.04, BLK, BLK, BLK, cut=1.5); [m.box(BT(), s - .13, t - 2.70, z_, s + .13, t + 2.70, z_ + .05, STEEL, STEEL, STEEL) for z_ in (3.19, 5.02)]; [m.box(BT(), s - .025, t + o - .025, 5.07, s + .025, t + o + .025, H, DARK, DARK, DARK, skip='td') for o in (-2, 2)]
        for e in (1, -1): x = s + e * .106; pa, pb = ((x, t - 2.55), (x, t + 2.55)) if e > 0 else ((x, t + 2.55), (x, t - 2.55)); m.quad(GL(), (*pa, 4.61), (*pb, 4.61), (*pb, 4.98), (*pa, 4.98), LBS); m.quad(GL(), (*pa, 3.28), (*pb, 3.28), (*pb, 4.555), (*pa, 4.555), FLAP)
G = s0 + 46                                                   # a gate line along one side: the way up to the trains
for i in range(9): s = G + i * 1.25; m.box(BT(), s - .12, -W + 3.0, 0, s + .12, -W + 4.6, 1.02, STEEL, cell(1), STEEL, skip='d', cut=.9); SOL.append((s, -W + 3.8, .24, 1.6, 0, 1.02))
m.box(BT(), G - 2.6, -W + 3.78, 0, G - .12, -W + 3.82, 1.1, BLUE, BLUE, STEEL, skip='d', cut=1); m.box(BT(), G + 10.12, -W + 3.78, 0, G + 12.6, -W + 3.82, 1.1, BLUE, BLUE, STEEL, skip='d', cut=1); SOL += [(G - 1.36, -W + 3.8, 2.5, .1, 0, 1.12), (G + 11.36, -W + 3.8, 2.5, .1, 0, 1.12)]
for k, s in enumerate((G + 1.2, G + 6.4)):                     # stairs up behind the gates, shut off by a grille: the platforms are not open to walk on
    y = -W + .06; m.box(BT(), s - .1, y, 0, s + 3.1, y + .06, 3.3, DARK, DARK, DARK, skip='b'); [m.quad(BT(), (s + 3, y + .07, .1 + j * .3), (s, y + .07, .1 + j * .3), (s, y + .07, .1 + j * .3 + .2), (s + 3, y + .07, .1 + j * .3 + .2), STEEL) for j in range(10)]; psign(m, TRN, s + 1.5, -W, (0, 1), 2.9, 3.38, 3.79, d=.16)
for s, t in ((s0 + 14, 11.5), (s0 + 60, 11.5), (s1 - 22, 11.5), (s1 - 40, -11.5), (s0 + 24, -11.5)):      # benches
    m.box(BT(), s - 1.1, t - .25, .42, s + 1.1, t + .25, .48, cell(15, 0, 0, 1, .2), cell(15, 0, 0, .3, .2), cell(15), cut=1.1); [m.box(BT(), s + o - .04, t - .2, 0, s + o + .04, t + .2, .42, DARK, DARK, DARK, skip='td') for o in (-.8, .8)]; SOL.append((s, t, 2.2, .5, 0, .5))
for i, (s, t) in enumerate(((s0 + 18, -11.8), (s1 - 30, 11.8))):                                          # ticket machines back to back
    for j in range(3):
        a = s + j * 1.1; m.box(BT(), a, t - .4, 0, a + 1.05, t + .4, 2.1, DARK, DARK, DARK, skip='dfb', cut=.8); m.quad(T('tube_tickets'), (a, t - .4, 0), (a + 1.05, t - .4, 0), (a + 1.05, t - .4, 2.1), (a, t - .4, 2.1), (0, 0, 1, 1), .7); m.quad(T('tube_tickets'), (a + 1.05, t + .4, 0), (a, t + .4, 0), (a, t + .4, 2.1), (a + 1.05, t + .4, 2.1), (0, 0, 1, 1), .7)
    SOL.append((s + 1.6, t, 3.3, .8, 0, 2.1)); psign(m, TIK, s + 1.62, t, (0, 1), 3.0, 2.42, 3.03, d=.07, two=True); [m.box(BT(), s + o - .03, t - .03, 2.1, s + o + .03, t + .03, 2.42, DARK, DARK, DARK, skip='td') for o in (.4, 2.85)]
psign(m, UPT, G + 5, -W + 4.9, (0, 1), 4.1, 4.25, 5.08, d=.06, two=True); [m.box(BT(), G + 5 + o - .02, -W + 4.88, 5.11, G + 5 + o + .02, -W + 4.92, H, DARK, DARK, DARK, skip='td') for o in (-1.7, 1.7)]
# pictures on the side walls, eye height, between the lights: never behind the gates, the machines or their shutters
AD, CD, MP = (lambda: T('tube_ads')), (lambda: T('tube_cards')), (lambda: T('tube_map')); shut_ = {-1: [(G - 3.2, G + 13.2), (s0 + 16.5, s0 + 23)], 1: [(s1 - 31.5, s1 - 25)]}; npic = 0
for sd in (1, -1):
    for i in range(int((s1 - s0 - 6) / 7.5)):
        s = s0 + 5 + i * 7.5; n = (0, -sd)
        if any(a < s + 1.9 and s - 1.9 < b for a, b in shut_[sd]): continue
        k = (i + (sd > 0) * 2) % 5; npic += 1
        if k in (0, 3): framed(m, CD(), BIG((i + (sd > 0)) % 4), s, sd * W, n, 3.4, 1.7, 1.0, b=.07)
        elif k == 1: [framed(m, AD(), POST((i * 3 + (sd > 0) * 4 + j * 3) % 8), s + o, sd * W, n, .88, 1.65, 1.02) for j, o in enumerate((-.62, .62))]
        elif k == 2: framed(m, MP(), WHOLE, s - .75, sd * W, n, 1.6, 1.6, 1.0); framed(m, BT(), cell(14), s + .85, sd * W, n, 1.0, 1.0, 1.35, bar=BLUE)
        else: [framed(m, AD(), POST((i * 5 + (sd > 0) * 3 + j * 3) % 8), s + o, sd * W, n, .88, 1.65, 1.02) for j, o in enumerate((-1.24, 0, 1.24))]
print('PICTURES', npic)
# ---- both ends: a tall glazed screen over an open mouth, and the name in lights
for s, e in ((s0 - 5.2, -1), (s1 + 5.2, 1)):
    y0, y1 = (HW + 1, -HW - 1); pa, pb = ((s, y0), (s, y1)) if e < 0 else ((s, y1), (s, y0)); P = lambda k, z, o=0: (s + e * o, pa[1] + (pb[1] - pa[1]) * k, z)
    m.quad(BT(), P(.12, H - .55, .03), P(.88, H - .55, .03), P(.88, H + .95, .03), P(.12, H + .95, .03), DARK, 3); m.quad(BT(), P(.88, H - .55, -.05), P(.12, H - .55, -.05), P(.12, H + .95, -.05), P(.88, H + .95, -.05), DARK, 3); m.quad(BT(), P(.88, H - .55, .03), P(.12, H - .55, .03), P(.12, H - .55, -.05), P(.88, H - .55, -.05), DARK, 3) if e < 0 else m.quad(BT(), P(.88, H - .55, .03), P(.12, H - .55, .03), P(.12, H - .55, -.05), P(.88, H - .55, -.05), DARK, 3)
    m.quad(GL(), P(.245, H - .38, .05), P(.755, H - .38, .05), P(.755, H + .80, .05), P(.245, H + .80, .05), LBS); [m.quad(BT(), P(.12, z_, .10), P(.88, z_, .10), P(.88, z_ + .07, .10), P(.12, z_ + .07, .10), STEEL, 3) for z_ in (H - .50, H + .87)]; m.quad(GL(), P(.58, H - .50, -.06), P(.42, H - .50, -.06), P(.42, H + .20, -.06), P(.58, H + .20, -.06), OUT)
    for k in (0, .12, .88, 1): x, y, _ = P(k, 0); m.box(T('wall_grey'), x - .28, y - .28, 0, x + .28, y + .28, H + .95, (0, .25, .14, .95), (0, .25, .14, .95), (0, .25, .14, .4), skip='d', cut=2); SOL.append((x, y, .56, .56, 0, H + 1))
    lamp(s + e * 1.4, 0, H - .7, 170)
O = [f.build(), m.build()]; dl = [o for o in bpy.data.objects if o.type == 'LIGHT']
if QUICK:
    for o in O: a = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); [setattr(d, 'color', (.6, .5, .36, 1)) for d in a.data]
else: bake(O, 40)
root = os.path.normpath(HERE + '/../..'); export(O, root + '/assets/london/station.glb')
def out(s, t, w, d, z0, z1): x = A[0] + ux * s + uz * t; z = A[1] + uz * s - ux * t; return [round(v, 3) for v in (x, z, w, d, math.atan2(-uz, ux), z0, z1)]
LI = [[round(v, 2) for v in (A[0] + ux * s + uz * t, H - .3, A[1] + uz * s - ux * t, 60, 1, .88, .66)] for s in [s0 + 6 + 12 * i for i in range(int((s1 - s0) / 12))] for t in (-7, 7)]
open(root + '/js/data/station.js', 'w').write('// written by tools/blender/build_station.py: things to bump into in the hall of London Bridge station (x, z, width, depth, turn, bottom, top), and its lights\nexport default ' + json.dumps(dict(solids=[out(*c) for c in SOL], lights=LI, hall=[A, B, HW], H=H, mid=[round(CX, 1), round(CZ, 1)], face=round(math.atan2(-ux, -uz), 4)), separators=(',', ':')) + ';\n'); print('STATION', len(SOL), 'solids', len(LI), 'lights')
