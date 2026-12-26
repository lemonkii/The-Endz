"""Street props and landmarks for the whole London map. Writes assets/london/props.glb and landmarks.glb.
Run: blender -b --factory-startup --python shot_l.py.  Blender X = game x, Blender -Y = game z; every prop faces -Y."""
import sys, os, math, random, ast; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import treelib; from bl import *; reset(); random.seed(5); H_ = os.path.dirname(os.path.abspath(__file__)); objs = []
T = lambda n, a=False: mat(n, n, alpha=a)
def uv(x0, y0, x1, y1, W=512, H=512, i=2): return ((x0 + i) / W, 1 - (y1 - i) / H, (x1 - i) / W, 1 - (y0 + i) / H)
_t = ast.parse(open(H_ + '/shot_r.py', encoding='utf8').read()); exec(compile(ast.Module([n for n in _t.body if isinstance(n, ast.FunctionDef) and n.name in ('cyl', 'lathe')], []), 'shot_r', 'exec'), globals())
B = T('lit_props_l'); PH, AD1, AD2, TIME, FLAG, POST, SIGR, SIGG, STRIPE, IRON, WH1, WH2, EURO, BLACK, GALV, RED, WOOD, CONC, AC, BAG, BARK, WARM, AMB, HAZ = [uv(*a) for a in ((0, 0, 96, 256), (96, 0, 224, 256), (224, 0, 352, 256), (352, 0, 448, 128), (448, 0, 512, 64), (448, 64, 512, 128), (352, 128, 400, 256), (400, 128, 448, 256), (448, 128, 480, 256), (480, 128, 512, 256), (0, 256, 80, 384), (80, 256, 160, 384), (160, 256, 320, 384), (320, 256, 384, 320), (384, 256, 448, 320), (448, 256, 512, 320), (320, 320, 448, 384), (448, 320, 512, 384), (0, 384, 128, 512), (128, 384, 256, 512), (256, 384, 384, 512), (384, 384, 448, 448), (448, 384, 512, 448), (384, 448, 512, 512))]
def new(n): m = Mesh(n); objs.append(m); return m
def bx(m, x, y, z, w, d, h, r, front=None, top=None, skip='d', M_=None): m.box(M_ or B, x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h, front or r, r, top or r, skip=skip, back=r)
def rod(m, a, b, t, r, M_=None):
    """square bar between two points"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); s = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized() * t / 2; u = s.cross(d).normalized() * t / 2
    for p, q in ((s + u, s - u), (s - u, -s - u), (-s - u, -s + u), (-s + u, s + u)): m.quad(M_ or B, a + p, a + q, b + q, b + p, r)
# ---------------------------------------------------------------- lamps: pole at the origin, the arm reaches out over the road
def street_lamp(n, h, reach, r0, r1, head=WARM):
    m = new(n); cyl(m, B, (0, 0, 0), r0 * 1.5, r0 * 1.4, 1.1, 6, IRON); cyl(m, B, (0, 0, 1.1), r0, r1, h - 1.5, 6, IRON, cap=False); rod(m, (0, 0, h - .5), (0, -reach * .55, h - .08), r1 * 1.6, IRON); rod(m, (0, -reach * .5, h - .1), (0, -reach + .25, h), r1 * 1.6, IRON)
    bx(m, 0, -reach, h - .06, .26, .74, .15, GALV, skip=''); m.quad(B, (-.10, -reach + .3, h - .085), (.10, -reach + .3, h - .085), (.10, -reach - .33, h - .085), (-.10, -reach - .33, h - .085), head)
street_lamp('lamp_sod', 7.4, 1.5, .075, .045, AMB); street_lamp('lamp_pale', 8.2, 1.7, .08, .05); street_lamp('lamp_low', 5.0, .9, .06, .04, AMB)
m = new('lamp_globe'); lathe(m, B, 0, 0, [(.24, 0), (.22, .25), (.13, .42), (.09, .7), (.07, 2.7), (.12, 2.84), (.05, 2.95)], 7, .4); G_ = T('glow_globe'); lathe(m, G_, 0, 0, [(.08, 2.95), (.24, 3.15), (.27, 3.32), (.2, 3.52), (.04, 3.62)], 7, 1)
for f in m.uv[:42]: pass
def remap(m, i0, r):                                      # lathe writes 0..1 textures: squeeze them into one square of the board
    for k in range(i0, len(m.uv)): m.uv[k] = [(r[0] + (u % 1.0001) * (r[2] - r[0]), r[1] + v * (r[3] - r[1])) for u, v in m.uv[k]]
for k in range(42): m.uv[k] = [(IRON[0] + min(1, u) * (IRON[2] - IRON[0]), IRON[1] + v * (IRON[3] - IRON[1])) for u, v in m.uv[k]]
m = new('belisha'); cyl(m, B, (0, 0, 0), .05, .05, 2.6, 6, STRIPE, cap=False); k = len(m.uv); lathe(m, B, 0, 0, [(.05, 2.58), (.17, 2.68), (.17, 2.82), (.05, 2.92)], 7, .9); remap(m, k, AMB)
m = new('signal'); cyl(m, B, (0, 0, 0), .06, .06, 3.3, 6, IRON, cap=False); bx(m, 0, -.12, 2.15, .34, .2, 1.0, BLACK, SIGR, skip=''); m.box(B, -.17, .06, 2.15, .17, .2, 3.15, BLACK, BLACK, BLACK, back=BLACK); bx(m, 0, -.09, 1.0, .12, .1, .2, BLACK, AMB)
# ---------------------------------------------------------------- street furniture
m = new('shelter'); [bx(m, x, .5, 0, .07, .07, 2.45, IRON) for x in (-1.65, 0, 1.65)]; m.box(B, -1.8, -.75, 2.45, 1.8, .62, 2.55, GALV, GALV, IRON, bottom=GALV); m.box(B, -1.75, -.7, 2.40, 1.75, -.62, 2.45, WARM, skip='t'); [m.quad(B, (x0, .5, 1.05), (x1, .5, 1.05), (x1, .5, 1.95), (x0, .5, 1.95), TIME) for x0, x1 in ((.12, 1.0),)]; bx(m, -.6, .3, .48, 1.7, .28, .05, RED, skip=''); [bx(m, x, .4, 0, .05, .05, .5, IRON) for x in (-1.2, 0)]
m.box(B, -1.86, -.62, .25, -1.74, .5, 2.3, IRON, IRON, IRON, skip='lr'); m.quad(B, (-1.86, .5, .25), (-1.86, -.62, .25), (-1.86, -.62, 2.3), (-1.86, .5, 2.3), AD1); m.quad(B, (-1.74, -.62, .25), (-1.74, .5, .25), (-1.74, .5, 2.3), (-1.74, -.62, 2.3), AD2); cyl(m, B, (2.3, -.4, 0), .04, .04, 2.9, 5, IRON, cap=False); m.box(B, 2.32, -.42, 2.4, 2.78, -.38, 2.86, FLAG, IRON, IRON)
m = new('bench'); [bx(m, x, 0, 0, .08, .5, .45, IRON) for x in (-.75, .75)]; [bx(m, 0, y, .45, 1.8, .13, .04, WOOD, skip='') for y in (-.18, 0, .18)]; [m.box(B, -.9, .24, z, .9, .28, z + .13, WOOD) for z in (.62, .82)]; [bx(m, x, .28, .4, .06, .06, .55, IRON) for x in (-.75, .75)]
m = new('postbox'); k = 0; lathe(m, B, 0, 0, [(.27, 0), (.27, .12)], 9, 1); remap(m, k, BLACK); k = len(m.uv); lathe(m, B, 0, 0, [(.24, .12), (.24, 1.32), (.29, 1.36), (.29, 1.46), (.18, 1.56), (.01, 1.6)], 9, 1); remap(m, k, RED); m.quad(B, (-.15, -.25, .85), (.15, -.25, .85), (.15, -.25, 1.32), (-.15, -.25, 1.32), POST)
m = new('phonebox'); m.box(B, -.46, -.46, 0, .46, .46, 2.32, PH, PH, RED, skip='dt'); m.box(B, -.5, -.5, 2.30, .5, .5, 2.4, RED, skip=''); m.box(B, -.4, -.4, 2.4, .4, .4, 2.52, RED, skip='d'); m.box(B, -.5, -.5, 0, .5, .5, .1, BLACK, skip='d')
for n, w in (('wheelie', WH1), ('wheelie2', WH2)): m = new(n); m.box(B, -.28, -.34, .06, .28, .32, .98, w, w, BLACK, skip='t'); m.quad(B, (-.31, -.4, .98), (.31, -.4, .98), (.31, .36, 1.07), (-.31, .36, 1.07), BLACK); m.box(B, -.31, -.41, .93, .31, -.38, .99, BLACK); m.box(B, -.25, .3, .88, .25, .42, .93, BLACK); cyl(m, B, (0, .3, 0), .1, .1, .06, 6, BLACK)
m = new('eurobin'); m.box(B, -.62, -.5, .16, .62, .5, 1.12, EURO, EURO, BLACK, skip='t', back=EURO); m.quad(B, (-.66, -.54, 1.12), (.66, -.54, 1.12), (.66, .54, 1.3), (-.66, .54, 1.3), EURO); m.poly(B, [(-.66, .54, 1.3), (-.66, -.54, 1.12), (-.62, .5, 1.12)], [(.4, .3)] * 3); [bx(m, x, y, 0, .1, .16, .18, BLACK) for x in (-.5, .5) for y in (-.38, .38)]
m = new('bags'); r = random.Random(3)
for x, y, s_ in ((-.35, 0, .34), (.25, .1, .38), (-.02, -.3, .30), (.05, .05, .33)):
    z0 = .30 if (x, y) == (.05, .05) else 0; k = len(m.uv); lathe(m, B, x, y, [(s_ * .8, z0), (s_ * 1.08, z0 + s_ * .5), (s_ * .9, z0 + s_ * 1.1), (s_ * .22, z0 + s_ * 1.5), (s_ * .3, z0 + s_ * 1.72)], 6, 1, r.random()); remap(m, k, BAG)
m = new('ac'); m.box(B, -.45, 0, 0, .45, -.36, .62, AC) if 0 else m.box(B, -.45, -.38, 0, .45, 0, .62, AC, GALV, GALV, skip='b'); bx(m, -.3, -.2, -.08, .05, .4, .08, IRON); bx(m, .3, -.2, -.08, .05, .4, .08, IRON)
m = new('aerial'); rod(m, (0, 0, 0), (0, 0, 2.1), .04, GALV); rod(m, (0, -.6, 2.0), (0, .6, 2.0), .03, GALV); [rod(m, (-.24 + abs(y) * .1, y, 2.0), (.24 - abs(y) * .1, y, 2.0), .022, GALV) for y in (-.55, -.3, -.05, .2, .45)]
SA = T('street_a'); m = new('bin'); m.box(SA, -.24, -.24, 0, .24, .24, 1.02, uv(2, 2, 126, 252), uv(2, 2, 126, 252), uv(2, 260, 126, 380), skip='d', back=uv(2, 2, 126, 252)); m.box(SA, -.27, -.27, 1.02, .27, .27, 1.08, uv(2, 260, 126, 280))
m = new('cabinet'); m.box(SA, -.55, -.2, 0, .55, .2, 1.3, uv(130, 2, 316, 252), uv(320, 2, 412, 252), uv(2, 390, 250, 440), skip='d', back=uv(130, 2, 316, 252))
m = new('barrier'); [m.box(B, -1.0, -.03, z, 1.0, .03, z + .24, HAZ) for z in (.45, .85)]; [bx(m, x, 0, 0, .06, .5, .08, BLACK) for x in (-.85, .85)]; [bx(m, x, 0, 0, .05, .05, 1.12, GALV) for x in (-.85, .85)]; bx(m, .85, 0, 1.12, .16, .1, .2, AMB)
# ---------------------------------------------------------------- trees: trunk, two forks, clumps of crossed leaf cards
LEAF, AUT = T('cut_tree', True), T('cut_autumn', True)
def tree(n, h, r, clear, seed, limbs, lf): treelib.grow(new(n), B, lf, 0, 0, h, r, clear, seed, limbs, br=BARK, sides=6, tr=.12 + h * .009, size=min(2.1, r * .6))
tree('tree_a', 8.5, 3.1, 2.8, 2, 6, AUT); tree('tree_b', 6.6, 2.5, 2.3, 3, 5, LEAF); tree('tree_c', 10.5, 3.6, 3.3, 4, 7, LEAF)
props = [m.build() for m in objs]; treelib.settle(props, light=False, cap=.5); os.makedirs(H_ + '/../../assets/london', exist_ok=True); export(props, H_ + '/../../assets/london/props.glb'); objs = []
# ================================================================ landmarks: own flood lighting goes into the vertex colours
FL = {}
def land(n, light): m = Mesh(n); objs.append(m); FL[n] = light; return m
def flood(rgb, k0, k1, h, side=1., top=.25):
    """uplighters at the foot: strength k0 at the bottom, k1 at height h"""
    return lambda p, n: tuple(c * max(0, (k0 + (k1 - k0) * min(1, max(0, p[2]) / h))) * (side if abs(n[2]) < .5 else top if n[2] > 0 else side) for c in rgb)
dark = lambda p, n: (.02, .02, .025)
# ---- Tower Bridge: local x runs along the road, towers at +-41, abutments at +-ABX
face_, stn, iron, slate, lead = T('lit_tb_face'), T('tb_stone'), T('cut_tb_iron', True), T('slates'), T('dome_lead'); LAT, CHN, RLG = (.6133, 1), (.2734, .5859), (0, .25); TBX, ABX = 41., 128.
m = land('tb_towers', flood((1, .84, .58), 1.0, .55, 50)); W, L_, AR, AH = 11., 8., 7.2, 9.
def st(m, *a, s=6., cut=6): x0, y0, z0, x1, y1, z1 = a; m.box(stn, *a, (0, z0 / s, (x1 - x0) / s, z1 / s), (0, z0 / s, (y1 - y0) / s, z1 / s), (0, 0, (x1 - x0) / s, (y1 - y0) / s), skip='d', cut=cut)
TBR = T('lit_tbr'); FU = (.004, .004, .746, .996); TUV = (.755, .255, .995, .996); GUV = (.755, .004, .995, .246); STR = [0, .16, .185, .43, .455, .70, .725, .93, .955]
def octo(m, mt, x, y, r0, r1, z0, z1, uv_=None, per=4, n=8):
    for i in range(n):
        a, b = 2 * math.pi * (i + .5) / n, 2 * math.pi * (i + 1.5) / n; q = [(x + r0 * math.cos(a), y + r0 * math.sin(a), z0), (x + r0 * math.cos(b), y + r0 * math.sin(b), z0), (x + r1 * math.cos(b), y + r1 * math.sin(b), z1), (x + r1 * math.cos(a), y + r1 * math.sin(a), z1)]
        if uv_: j = i % per; w = (uv_[2] - uv_[0]) / per; m.quad(mt, *q, (uv_[0] + w * j, uv_[1], uv_[0] + w * (j + 1), uv_[3]))
        else: L = 2 * r0 * math.sin(math.pi / n) / 6; m.quad(mt, *q, (i * L, z0 / 6, (i + 1) * L, z1 / 6))
def turret(m, x, y, z0, z1, r, sp):                        # shaft from the photo, a ring at every storey, a wider top with a battlement, a stone spire
    big = z1 > 20
    if big:
        octo(m, stn, x, y, r, r, z0, 9); octo(m, TBR, x, y, r, r, 9, z1, TUV); [(octo(m, stn, x, y, r, r * 1.16, z - .25, z), octo(m, stn, x, y, r * 1.16, r * 1.16, z, z + .35), octo(m, stn, x, y, r * 1.16, r, z + .35, z + .6)) for z in (2.2, 9.0, 16.6, 24.2, 31.2, 37.6)]
    else: octo(m, stn, x, y, r, r, z0, z1)
    octo(m, stn, x, y, r, r * 1.24, z1, z1 + .6); octo(m, stn, x, y, r * 1.24, r * 1.24, z1 + .6, z1 + (2.4 if big else 1.2)); zt = z1 + (2.4 if big else 1.2); octo(m, stn, x, y, r * 1.24, r * .9, zt, zt + .3); octo(m, stn, x, y, r * .98, .10, zt + .1, z1 + sp)
    if big: [m.box(stn, x + math.cos(t) * r * 1.1 - .28, y + math.sin(t) * r * 1.1 - .28, zt, x + math.cos(t) * r * 1.1 + .28, y + math.sin(t) * r * 1.1 + .28, zt + .8, (0, 0, .1, .15), (0, 0, .1, .15), (0, 0, .1, .1), skip='d') for t in [2 * math.pi * i / 8 for i in range(8)]]
    rod(m, (x, y, z1 + sp - .2), (x, y, z1 + sp + 1.9), .16, (.02, .02, .2, .2), T('gilt_roof')); big and rod(m, (x - .5, y, z1 + sp + 1.2), (x + .5, y, z1 + sp + 1.2), .14, (.02, .02, .2, .2), T('gilt_roof'))
def side(m, a, b, out):                                    # one side of a tower: the photographed bays in the middle, narrower ones beside them, string courses, a crowning gable. a -> b anticlockwise
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (d[1], -d[0]); P = lambda u, z, e=0: (a[0] + d[0] * u + o[0] * e, a[1] + d[1] * u + o[1] * e, z); mid = 12.; w = (L - mid) / 2; q = lambda u0, u1, uv_: m.quad(TBR, P(u0, AH), P(u1, AH), P(u1, 38), P(u0, 38), uv_)
    if w > .5: q(0, w, (FU[0], FU[1], FU[0] + .30, FU[3])); q(L - w, L, (FU[2] - .28, FU[1], FU[2], FU[3])); q(w, L - w, FU)
    else: q(0, L, FU)
    for z, h, e in ((AH - .2, .7, .35), (16.5, .5, .3), (24.1, .5, .3), (31.0, .5, .3), (37.4, 1.1, .7)): m.quad(stn, P(0, z, e), P(L, z, e), P(L, z + h, e), P(0, z + h, e), (0, 0, L / 6, h / 6)); m.quad(stn, P(0, z + h, e), P(L, z + h, e), P(L, z + h + .15, 0), P(0, z + h + .15, 0), (0, 0, L / 6, .1)); m.quad(stn, P(0, z - .25, 0), P(L, z - .25, 0), P(L, z, e), P(0, z, e), (0, 0, L / 6, .1))
    for i in range(int(L / 1.6)): u = (i + .5) * L / int(L / 1.6); m.poly(stn, [P(u - .42, 38.5, .6), P(u + .42, 38.5, .6), P(u + .42, 39.7, .6), P(u - .42, 39.7, .6)], [(0, 0), (.14, 0), (.14, .2), (0, .2)]); m.poly(stn, [P(u + .42, 38.5, .1), P(u - .42, 38.5, .1), P(u - .42, 39.7, .1), P(u + .42, 39.7, .1)], [(0, 0), (.14, 0), (.14, .2), (0, .2)])
    g = 2.7; c = L / 2; H1, H2 = 44.2, 48.6; m.quad(TBR, P(c - g, 38, .25), P(c + g, 38, .25), P(c + g, H1, .25), P(c - g, H1, .25), (GUV[0], GUV[1], GUV[2], GUV[1] + .16)); m.poly(TBR, [P(c - g, H1, .25), P(c + g, H1, .25), P(c, H2, .25)], [(GUV[0], GUV[1] + .16), (GUV[2], GUV[1] + .16), ((GUV[0] + GUV[2]) / 2, GUV[3])])
    for s_ in (-1, 1):                                     # the gable's own little roof, running back into the big one, with a pinnacle either side
        e0, e1, r0, r1 = P(c + s_ * (g + .2), H1 - .2, .3), P(c + s_ * (g + .2), H1 - .2, -6.0), P(c, H2, .3), P(c, H2, -8.4); m.quad(slate, *((e0, e1, r1, r0) if s_ > 0 else (e1, e0, r0, r1)), (0, 0, 2, 1.5)); w0, w1 = P(c + s_ * g, 38, .25), P(c + s_ * g, 38, -4); v = lambda p, z: (p[0], p[1], z); m.quad(stn, *((w0, w1, v(w1, H1), v(w0, H1)) if s_ > 0 else (w1, w0, v(w0, H1), v(w1, H1))), (0, 0, .7, 1)); p_ = P(c + s_ * (g + .35), 0, .1); octo(m, stn, p_[0], p_[1], .42, .42, 38, H1 + .8, n=6); octo(m, stn, p_[0], p_[1], .5, .04, H1 + .8, H1 + 3.2, n=6)
for sx in (-1, 1):
    cx = sx * TBX; st(m, cx - 10.5, -28, -6, cx + 10.5, 28, -.11); [lathe(m, stn, cx, sy * 28, [(10.5, -6), (10.5, -.11)], 10, 4) for sy in (-1, 1)]; [m.poly(stn, [(cx + 10.5 * math.cos(t), sy * 28 + 10.5 * math.sin(t), -.11) for t in [i * math.pi / 5 for i in range(10)]], [(.5 + .5 * math.cos(i * .628), .5 + .5 * math.sin(i * .628)) for i in range(10)]) for sy in (-1, 1)]
    for sy in (-1, 1): st(m, cx - L_, min(sy * AR, sy * W), -.11, cx + L_, max(sy * AR, sy * W), AH)
    for sgn in (-1, 1):                                    # pointed arch in both faces, then the big face above it
        X = cx + sgn * L_; N = 10
        for i in range(N):
            a, b = -AR + 2 * AR * i / N, -AR + 2 * AR * (i + 1) / N; ar = lambda y: 5.2 + 3.4 * math.sqrt(max(0, 1 - (abs(y) / AR) ** 1.7)); p = [(X, a, ar(a)), (X, b, ar(b)), (X, b, AH), (X, a, AH)]; p = p if sgn > 0 else [p[1], p[0], p[3], p[2]]; m.poly(stn, p, [(q[1] / 6, q[2] / 6) for q in p])
            if sgn > 0: m.quad(stn, (cx - L_, a, ar(a)), (cx - L_, b, ar(b)), (X, b, ar(b)), (X, a, ar(a)), (0, 0, 2.6, .3)) if 0 else m.poly(stn, [(cx - L_, a, ar(a)), (cx - L_, b, ar(b)), (X, b, ar(b)), (X, a, ar(a))], [(0, .3), (0, 0), (2.6, 0), (2.6, .3)])
        side(m, (X, -W) if sgn > 0 else (X, W), (X, W) if sgn > 0 else (X, -W), sgn); side(m, (cx + L_, W) if sgn > 0 else (cx - L_, -W), (cx - L_, W) if sgn > 0 else (cx + L_, -W), sgn)
        for i in range(N):                                 # the raised ring round the road arch, and blue ribs inside it
            a, b = -AR + 2 * AR * i / N, -AR + 2 * AR * (i + 1) / N; E_ = X + sgn * .35; p = [(E_, a, ar(a)), (E_, b, ar(b)), (E_, b, ar(b) + .75), (E_, a, ar(a) + .75)]; m.quad(stn, *(p if sgn > 0 else [p[1], p[0], p[3], p[2]]), (0, 0, .25, .12)); q_ = [(X, a, ar(a)), (X, b, ar(b)), (E_, b, ar(b)), (E_, a, ar(a))]; m.quad(stn, *(q_ if sgn > 0 else q_[::-1]), (0, 0, .25, .06))
            if sgn > 0: [m.quad(iron, (x_, a, ar(a) - .02), (x_, b, ar(b) - .02), (x_ + .5, b, ar(b) - .02), (x_ + .5, a, ar(a) - .02), (.3, .30, .32, .31)) for x_ in (cx - 6, cx - 3, cx, cx + 3, cx + 6)]
    for sy in (-1, 1): [turret(m, cx + a * L_, sy * W, -.35, 41, 2.0, 9.5) for a in (-1, 1)]
    a = [(cx - L_ + .6, -W + .6, 38.4), (cx + L_ - .6, -W + .6, 38.4), (cx + L_ - .6, W - .6, 38.4), (cx - L_ + .6, W - .6, 38.4)]; b_ = [(cx - 2.6, -4.4, 51), (cx + 2.6, -4.4, 51), (cx + 2.6, 4.4, 51), (cx - 2.6, 4.4, 51)]; t = [(cx - 1.5, -3.2, 55), (cx + 1.5, -3.2, 55), (cx + 1.5, 3.2, 55), (cx - 1.5, 3.2, 55)]; GL_ = T('gilt_roof')
    for i in range(4): n_ = (i + 1) % 4; m.quad(slate, a[i], a[n_], b_[n_], b_[i], (0, 0, 4, 3)); m.quad(slate, b_[i], b_[n_], t[n_], t[i], (0, 0, 2, 1)); m.quad(stn, t[i], t[n_], (*t[n_][:2], 55.5), (*t[i][:2], 55.5), (0, 0, .8, .1))
    m.quad(lead, *[(*v[:2], 55.5) for v in t], (0, 0, 1, 1)); [m.quad(GL_, *([(x_, y_ - .35, 55.5), (x_, y_ + .35, 55.5), (x_, y_, 57.2 + .5 * (k_ % 2)), (x_, y_, 57.2 + .5 * (k_ % 2))][::e_]), (.1, .1, .4, .4)) for x_ in (cx - 1.4, cx + 1.4) for k_, y_ in enumerate((-2.8, -1.4, 0, 1.4, 2.8)) for e_ in (1, -1)]; [m.quad(GL_, *([(x_ - .35, y_, 55.5), (x_ + .35, y_, 55.5), (x_, y_, 57.2), (x_, y_, 57.2)][::e_]), (.1, .1, .4, .4)) for y_ in (-3.1, 3.1) for x_ in (cx - .8, cx + .8) for e_ in (1, -1)]; octo(m, GL_, cx, 0, 1.0, .12, 55.5, 58.6, (.1, .1, .5, .5), 8); rod(m, (cx, 0, 58.4), (cx, 0, 61.4), .2, (.02, .02, .2, .2), GL_); rod(m, (cx, -.7, 60.2), (cx, .7, 60.2), .18, (.02, .02, .2, .2), GL_)
    for sy in (-1, 1): m.box(stn, cx - 1.4, sy * (W - 4.4) - 1.0, 40, cx + 1.4, sy * (W - 4.4) + 1.0, 50, (0, 0, .5, 1.6), (0, 0, .4, 1.6), (0, 0, .5, .5), skip='d')
    X = sx * ABX                                           # small gate towers where the chains come down to the bank
    for sy in (-1, 1): st(m, X - 3, min(sy * AR, sy * 10.4), -.35, X + 3, max(sy * AR, sy * 10.4), 11); [turret(m, X + a * 3, sy * b, -.35, 12.5, .8, 4) for a in (-1, 1) for b in (AR + .3, 10.2)]
    st(m, X - 2.4, -AR, 7.6, X + 2.4, AR, 11.4); m.quad(slate, (X - 3, -10.4, 11.2), (X + 3, -10.4, 11.2), (X + 3, 10.4, 11.2), (X - 3, 10.4, 11.2), (0, 0, 2, 6)); m.quad(stn, (X - 2.4, AR, 7.6), (X + 2.4, AR, 7.6), (X + 2.4, -AR, 7.6), (X - 2.4, -AR, 7.6), (0, 0, 1, 3))
m = land('tb_iron', flood((.80, .90, 1.0), 1.5, 1.5, 50, top=1)); x0, x1 = -TBX + L_, TBX - L_
for sy in (-1, 1):                                         # high walkways between the towers
    for y in (sy * 7.6, sy * 4.2):
        for s_ in (1, -1): p = [(x0, y, 32.4), (x1, y, 32.4), (x1, y, 36.8), (x0, y, 36.8)]; m.quad(iron, *(p if s_ < 0 else [p[1], p[0], p[3], p[2]]), (0, LAT[0], (x1 - x0) / 11, LAT[1]), cut=11) if s_ < 0 else None
    m.quad(lead, (x0, sy * 5.9 - 1.7, 36.9), (x1, sy * 5.9 - 1.7, 36.9), (x1, sy * 5.9 + 1.7, 36.9), (x0, sy * 5.9 + 1.7, 36.9), (0, 0, 12, 1), cut=11); m.quad(lead, (x0, sy * 5.9 + 1.7, 32.3), (x1, sy * 5.9 + 1.7, 32.3), (x1, sy * 5.9 - 1.7, 32.3), (x0, sy * 5.9 - 1.7, 32.3), (0, 0, 12, 1), cut=11)
    for sx in (-1, 1):                                     # two-part chains with their hangers
        P0, P1, P2 = (sx * (TBX + L_), 31.), (sx * (TBX + L_ + 54), 3.4), (sx * (ABX - 3), 10.6); C = lambda A_, B_, sag, t: (A_[0] + (B_[0] - A_[0]) * t, A_[1] + (B_[1] - A_[1]) * t - sag * 4 * t * (1 - t)); y = sy * 7.5
        for A_, B_, sag, dep, n in ((P0, P1, 3.6, 3.2, 8), (P1, P2, 1.2, 1.6, 4)):
            for i in range(n):
                a, b = C(A_, B_, sag, i / n), C(A_, B_, sag, (i + 1) / n); da, db = dep * (.35 + .65 * math.sin(math.pi * i / n)), dep * (.35 + .65 * math.sin(math.pi * (i + 1) / n)); m.quad(iron, (a[0], y, a[1]), (b[0], y, b[1]), (b[0], y, b[1] + db), (a[0], y, a[1] + da), (i, CHN[0], i + 1, CHN[1]))
                if a[1] > 2 and i: rod(m, (a[0], y, .9), (a[0], y, a[1]), .12, (.3, .30, .32, .31), iron)
RAILS = [(-ABX - 30, -ABX - 3), (-ABX + 3, -TBX - L_), (-TBX + L_, TBX - L_), (TBX + L_, ABX - 3), (ABX + 3, ABX + 6)]
# ---- the Shard: eight leaning glass planes that never quite meet at the top
m = land('shard', lambda p, n: (.05, .055, .075)); G_ = T('lit_shard'); base = [(-27, -18), (-10, -24), (18, -22), (27, -8), (25, 16), (8, 23), (-18, 21), (-27, 6)]; tops = [306, 296, 309, 290, 304, 298, 307, 293]
for i in range(8):
    a, b = Vector(base[i]), Vector(base[(i + 1) % 8]); N = 14; h = tops[i]; f = lambda p, t: (p[0] * (1 - t * .955) + (b - a)[1] * .012, p[1] * (1 - t * .955) - (b - a)[0] * .012); ww = (b - a).length / 40
    for j in range(N): t0, t1 = j / N, (j + 1) / N; k0, k1 = ww * (1 - t0 * .9) / 2, ww * (1 - t1 * .9) / 2; o = i * .37; m.poly(G_, [(*f(a, t0), h * t0), (*f(b, t0), h * t0), (*f(b, t1), h * t1), (*f(a, t1), h * t1)], [(o - k0, t0 * h / 310), (o + k0, t0 * h / 310), (o + k1, t1 * h / 310), (o - k1, t1 * h / 310)])
# ---- the Gherkin
m = land('gherkin', lambda p, n: (.05, .06, .08)); GK = T('lit_gherkin'); pr = [(24.6, 0), (26.2, 18), (27.6, 40), (28.2, 62), (27.8, 84), (26.0, 106), (22.6, 128), (17.4, 148), (11, 163), (5, 174), (0.05, 180)]
for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
    for i in range(20): a, b = [2 * math.pi * k / 20 for k in (i, i + 1)]; m.poly(GK, [(r0 * math.cos(a), r0 * math.sin(a), z0), (r0 * math.cos(b), r0 * math.sin(b), z0), (r1 * math.cos(b), r1 * math.sin(b), z1), (r1 * math.cos(a), r1 * math.sin(a), z1)], [(i / 5, z0 / 72), ((i + 1) / 5, z0 / 72), ((i + 1) / 5, z1 / 72), (i / 5, z1 / 72)])
# ---- the Cheesegrater: a wedge that leans back from the south
m = land('cheesegrater', lambda p, n: (.05, .055, .075)); K_ = T('lit_grater'); w, d, h = 23, 28, 224; N = 12
for i in range(N):
    z0, z1 = h * i / N, h * (i + 1) / N; y = lambda z: -d + (2 * d - 9) * z / h; m.quad(K_, (-w, y(z0), z0), (w, y(z0), z0), (w, y(z1), z1), (-w, y(z1), z1), (0, z0 / h, 1, z1 / h)); m.quad(K_, (w, d, z0), (-w, d, z0), (-w, d, z1), (w, d, z1), (0, z0 / h, 1, z1 / h))
    m.poly(K_, [(w, y(z0), z0), (w, d, z0), (w, d, z1), (w, y(z1), z1)], [(y(z0) / 50, z0 / h), (d / 50, z0 / h), (d / 50, z1 / h), (y(z1) / 50, z1 / h)]); m.poly(K_, [(-w, d, z0), (-w, y(z0), z0), (-w, y(z1), z1), (-w, d, z1)], [(d / 50, z0 / h), (y(z0) / 50, z0 / h), (y(z1) / 50, z1 / h), (d / 50, z1 / h)])
m.quad(T('felt'), (-w, d - 9, h), (w, d - 9, h), (w, d, h), (-w, d, h))
# ---- Westminster, seen from down river: origin at the foot of the clock tower, palace running towards +x... the river front faces -Y
go = T('lit_gothic'); gold = T('gilt_roof'); m = land('westminster', flood((1, .70, .34), 1.5, .8, 90))
def gw(x0, y0, x1, y1, z0, z1): m.box(go, x0, y0, z0, x1, y1, z1, (0, 0, max(1, round((x1 - x0) / 20)), (z1 - z0) / 20), (0, 0, max(.5, round((y1 - y0) / 10) / 2), (z1 - z0) / 20), (0, 0, 1, 1), skip='d', cut=22)
gw(-6, -6, 6, 6, 0, 55); m.box(T('lit_clock'), -6.4, -6.4, 55, 6.4, 6.4, 72); [m.quad(gold, *q) for q in [((-6.4, -6.4, 72), (6.4, -6.4, 72), (3.6, -3.6, 80), (-3.6, -3.6, 80)), ((6.4, -6.4, 72), (6.4, 6.4, 72), (3.6, 3.6, 80), (3.6, -3.6, 80)), ((6.4, 6.4, 72), (-6.4, 6.4, 72), (-3.6, 3.6, 80), (3.6, 3.6, 80)), ((-6.4, 6.4, 72), (-6.4, -6.4, 72), (-3.6, -3.6, 80), (-3.6, 3.6, 80))]]
m.box(go, -3.4, -3.4, 80, 3.4, 3.4, 84.5, (0, .1, .34, .33)); [m.poly(gold, [(a[0] * 4, a[1] * 4, 84.5), (b[0] * 4, b[1] * 4, 84.5), (0, 0, 98)], [(0, 0), (1, 0), (.5, 1)]) for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))]
gw(14, 6, 250, 30, 0, 22); [gw(x, 3, x + 9, 12, 0, 31) for x in (14, 128, 241)]; [m.poly(slate, [(x + 4.5 + a * 4.5, 7.5 + b * 4.5, 31), (x + 4.5 + c * 4.5, 7.5 + e * 4.5, 31), (x + 4.5, 7.5, 40)], [(0, 0), (1, 0), (.5, 1)]) for x in (14, 128, 241) for a, b, c, e in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]; m.quad(slate, (14, 6, 22), (250, 6, 22), (250, 18, 29), (14, 18, 29), (0, 0, 40, 3)); m.quad(slate, (250, 30, 22), (14, 30, 22), (14, 18, 29), (250, 18, 29), (0, 0, 40, 3))
lathe(m, go, 118, 30, [(9, 22), (9, 50), (5, 62), (4, 78), (.1, 92)], 8, 2); gw(232, 34, 255, 57, 0, 84); [lathe(m, go, 232 + a * 23, 34 + b * 23, [(2.6, 0), (2.6, 88), (3, 90), (.1, 101)], 8, 1) for a in (0, 1) for b in (0, 1)]
# ---- the London Eye: rim, spokes, capsules, A-frame. Local x-z is the plane of the wheel
m = land('eye', lambda p, n: (.92, .84, .90) if n.z > -.3 else (.62, .50, .60)); wt = T('river_bits'); WB = uv(10, 10, 110, 110); POD = T('lit_pod'); R_ = 60; c = 68; n = 32
def pipe(a, b, w0, w1=None, k=6):                          # a round tube
    a, b = Vector(a), Vector(b); w1 = w1 or w0; d = (b - a).normalized(); e = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); f = d.cross(e); C_ = [(math.cos(2 * math.pi * i / k), math.sin(2 * math.pi * i / k)) for i in range(k)]
    for (u, v), (s_, t_) in zip(C_, C_[1:] + C_[:1]): m.quad(wt, tuple(a + e * u * w0 + f * v * w0), tuple(a + e * s_ * w0 + f * t_ * w0), tuple(b + e * s_ * w1 + f * t_ * w1), tuple(b + e * u * w1 + f * v * w1), WB)
P = lambda t, r, y: (r * math.cos(t), y, c + r * math.sin(t))
for i in range(n * 2):
    a, b = math.pi * i / n, math.pi * (i + 1) / n
    if i % 2 == 0:
        a2 = math.pi * (i + 2) / n; [pipe(P(a, r_, y), P(a2, r_, y), .42) for r_, y in ((R_, -2.6), (R_, 2.6))]; pipe(P(a, R_ - 4.6, 0), P(a2, R_ - 4.6, 0), .5)
        [pipe(P(a, R_, y), P(a, R_ - 4.6, 0), .2, k=4) for y in (-2.6, 2.6)]; pipe(P(a, R_, -2.6), P(a, R_, 2.6), .2, k=4); [pipe(P(b, R_ - 4.6 * 0, y), P(a, R_ - 4.6, 0), .13, k=3) for y in (-2.6, 2.6)]; [pipe(P(b, R_, y), P(a2, R_ - 4.6, 0), .13, k=3) for y in (-2.6, 2.6)]
        q = Vector(P(a, R_ + 3.3, 0)); RN = [(-3.9, .5), (-3.2, 1.35), (-1.6, 1.95), (1.6, 1.95), (3.2, 1.35), (3.9, .5)]; K = 10          # the pod: an egg of glass lying across the rim, floor always level
        for (y0, r0), (y1, r1) in zip(RN, RN[1:]):
            for j in range(K): t0, t1 = 2 * math.pi * j / K - math.pi / 2, 2 * math.pi * (j + 1) / K - math.pi / 2; h = lambda t: (math.sin(t) + 1) / 2 * .96 + .02; V_ = lambda y, r, t: (q.x + r * math.cos(t), q.y + y, q.z + r * math.sin(t)); m.poly(POD, [V_(y0, r0, t1), V_(y1, r1, t1), V_(y1, r1, t0), V_(y0, r0, t0)][::-1], [((y0 + 4) / 8, 1 - (1 - h(t1))), ((y1 + 4) / 8, h(t1)), ((y1 + 4) / 8, h(t0)), ((y0 + 4) / 8, h(t0))][::-1])
        [m.poly(wt, [V for V in [(q.x + .5 * math.cos(2 * math.pi * j / 6), q.y + e * 3.9, q.z + .5 * math.sin(2 * math.pi * j / 6)) for j in range(6)]][::e], [(.1, .1)] * 6) for e in (1, -1)]
    pipe(P(a, R_ - 4.8, 0), P(a + (.05 if i % 2 else -.05), 2, -3.4 if i % 2 else 3.4), .055, k=3)
pipe((0, -5.4, c), (0, 11, c), 1.9, k=12); pipe((0, -4.6, c), (0, -3.0, c), 2.7, k=12); pipe((0, 3.0, c), (0, 4.6, c), 2.7, k=12); [m.poly(wt, [(1.9 * math.cos(t), -5.4, c + 1.9 * math.sin(t)) for t in [2 * math.pi * i / 12 for i in range(12)]], [(.1, .1)] * 12)]
for x in (-20, 20): M_ = (x * .52, 20.0, 36); pipe((x, 30, -1), M_, .8, 1.75, 8); pipe(M_, (x * .04, 9.5, c), 1.75, .8, 8); pipe((x, 30, -1), (x, 30, 1.2), 2.4, 2.0, 8)
[pipe((x, 52, 0), (x * .1, 10.6, c), .16, k=4) for x in (-9, -3, 3, 9)]; pipe((-11, 24.6, 24), (11, 24.6, 24), .5, k=6)
lm = [m.build() for m in objs]
for o, src in zip(lm, objs):
    me = o.data; ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); f = FL[o.name]
    for p in me.polygons:
        for li in p.loop_indices: v = f(me.vertices[me.loops[li].vertex_index].co, p.normal); k = 1 / max(SCALE, *v); ca.data[li].color = (*[x * k for x in v], 1)
    me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
# ---- borrowed from the river: the cathedral dome and the Canary Wharf towers, re-centred
before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=H_ + '/../../assets/river/river.glb'); keep = {}
for o in [o for o in bpy.data.objects if o not in before]:
    if o.name in ('dome_all', 'far_towers', 'far_podiums', 'far_sign'): keep[o.name] = o
    else: bpy.data.objects.remove(o)
for n, o in keep.items():
    M = o.matrix_world.copy(); o.parent = None; o.data.transform(M); o.matrix_world = Matrix.Identity(4); off = (652.5, -245, 0) if n == 'dome_all' else (-230, -250, 0)
    if n == 'dome_all': vs = [v.co for v in o.data.vertices]; off = (-(min(v.x for v in vs) + max(v.x for v in vs)) / 2, -(min(v.y for v in vs) + max(v.y for v in vs)) / 2, 0)
    o.data.transform(Matrix.Translation(off)); print('MOVED', n, [round(v, 1) for v in off], [a.name for a in o.data.color_attributes]); o.data.color_attributes.active_color = o.data.color_attributes[0]; lm.append(o)
export(lm, H_ + '/../../assets/london/landmarks.glb')
