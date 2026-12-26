"""Basement Nine: the club under the high street. The door in the club's front (shot M), a real staircase down, and one brick room.
Axes: u into the building from the front, v along the street (+v is towards the doorman), z up; 0,0 is the middle of the door. In the game the whole thing is set down at shots.js T.M.to(10, 206.84).
blender -b --factory-startup --python build_club.py [-- nobake] -> assets/london/club.glb, js/data/club.js"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; import shopkit as SK; reset(); T = SK.T_; SOL = []; LIT = []; QUICK = 'nobake' in sys.argv
F, C, N, RUN, U0, HW = -3.35, -.35, 19, .28, 1.5, .75; RISE = (.05 - F) / N; U1 = U0 + N * RUN; UE = 8.6; O0, O1, OH = 6.98, 8.44, -1.1        # floor, ceiling, steps, half width of the shaft, end of the landing, opening into the room
R0, R1, V0, V1 = .6, 13.4, -13.05, -1.05                          # the room
BR, FL, BD, BK = 'brick_alley', 'club_floor', 'shop_darkwood', 'club_bits'
fz = lambda u: .05 if u <= U0 else F if u >= U1 else .05 + (F - .05) * (u - U0) / (U1 - U0)
cz = lambda u: 2.5 if u <= U0 else -.85 if u >= U1 else 2.5 + (-.85 - 2.5) * (u - U0) / (U1 - U0)
def solid(u0, v0, u1, v1, z0, z1): SOL.append([round(q, 3) for q in (u0, v0, u1, v1, z0, z1)])
def pq(m, t, pts, k=2.6, cut=.55):
    """a flat piece whose picture is laid by where it stands, k metres to a repeat"""
    a, b, c, d = map(Vector, pts); n = (b - a).cross(d - a); ax = max(range(3), key=lambda i: abs(n[i])); uv = (lambda p: (p.y / k, p.z / k)) if ax == 0 else (lambda p: (p.x / k, p.z / k)) if ax == 1 else (lambda p: (p.x / k, p.y / k))
    nu = max(1, math.ceil(max((b - a).length, (c - d).length) / cut)); nv = max(1, math.ceil(max((d - a).length, (c - b).length) / cut)); P = lambda i, j: a.lerp(b, i / nu).lerp(d.lerp(c, i / nu), j / nv)
    for i in range(nu):
        for j in range(nv): q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; m.poly(T(t), q, [uv(p) for p in q])
def wall(m, a, b, z0, z1, t=BR, k=2.6): pq(m, t, ((*a, z0), (*b, z0), (*b, z1), (*a, z1)), k)          # seen from the right as you go from a to b
cell = lambda i, e=.004: SK.sq(i, 4, e)
def paint(m, c, x0, y0, z0, x1, y1, z1, skip='', cut=0): r = SK.sq(c, 4, .012); m.box(T('shop_paints'), x0, y0, z0, x1, y1, z1, SK.sub(r, 0, 0, .5, .5), skip=skip, cut=cut)
GLOW = dict(neon=(0, .5, 1, 1), exit=(0, .25, .5, .5), lens=(.5, .25, .75, .5), red=(.02, .02, .48, .23), warm=(.52, .02, .98, .23))
BLK, WHT, ALU, WINE = SK.BLK, SK.WHT, SK.ALU, SK.WINE
def lamp(x, y, z, e, c, r=.15, game=True, kind='POINT', **k):
    l = bpy.data.lights.new('l', kind); l.energy = e; l.color = c; l.shadow_soft_size = r if kind != 'AREA' else 0; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new('l', l); o.location = (x, y, z); bpy.context.collection.objects.link(o)
    if game: LIT.append([round(v, 2) for v in (x, y, z, e, *c)])
RED, BLU, MAG, WRM = (1, .06, .05), (.10, .22, 1), (1, .08, .62), (1, .66, .34)

# ------------------------------------------------------------------ the way in: door, stairs, landing
s = Mesh('club_shaft'); dw, dh = .54, 2.42
strips = [(.12, U0)] + [(U0 + i * RUN * 2, min(U1, U0 + (i + 1) * RUN * 2)) for i in range(math.ceil(N / 2))]
for a, b in strips:                                           # side walls follow the stairs down
    pq(s, BR, ((a, HW, fz(a) - .22), (b, HW, fz(b) - .22), (b, HW, cz(b)), (a, HW, cz(a)))); pq(s, BR, ((b, -HW, fz(b) - .22), (a, -HW, fz(a) - .22), (a, -HW, cz(a)), (b, -HW, cz(b)))); pq(s, 'club_floor', ((a, HW, cz(a)), (b, HW, cz(b)), (b, -HW, cz(b)), (a, -HW, cz(a))), 3)
wall(s, (U1, HW), (UE, HW), F, cz(9)); wall(s, (UE, HW), (UE, -HW), F, cz(9)); wall(s, (O0, -HW), (U1, -HW), F, OH); wall(s, (UE, -HW), (O1, -HW), F, OH); wall(s, (UE, -HW), (U1, -HW), OH, cz(9)); pq(s, 'club_floor', ((U1, HW, cz(9)), (UE, HW, cz(9)), (UE, -HW, cz(9)), (U1, -HW, cz(9))), 3)
pq(s, FL, ((.0, -HW, .055), (U0, -HW, .055), (U0, HW, .055), (.0, HW, .055)), 3); pq(s, FL, ((U1 - RUN, -HW, F), (UE, -HW, F), (UE, HW, F), (U1 - RUN, HW, F)), 3)
for i in range(N):                                            # riser, tread, and a white edge you can see in the dark
    x = U0 + i * RUN; z = .05 - (i + 1) * RISE; pq(s, FL, ((x, -HW, z), (x, HW, z), (x, HW, z + RISE), (x, -HW, z + RISE)), 3, 1); i < N - 1 and pq(s, FL, ((x, -HW, z), (x + RUN, -HW, z), (x + RUN, HW, z), (x, HW, z)), 3, 1)
    q = SK.sub(SK.sq(WHT, 4, .012), 0, 0, .8, .2); zt = z + RISE + (.007 if i == 0 else .003); s.quad(T('shop_paints'), (x - .05, -HW, zt), (x, -HW, zt), (x, HW, zt), (x - .05, HW, zt), q, .8); s.quad(T('shop_paints'), (x + .003, -HW, zt - .045), (x + .003, HW, zt - .045), (x + .003, HW, zt), (x + .003, -HW, zt), q, .8); s.quad(T('shop_paints'), (x, -HW, zt), (x + .003, -HW, zt), (x + .003, HW, zt), (x, HW, zt), q, .8)
for a, b, z0, z1 in ((-HW, -dw, .05, 2.5), (dw, HW, .05, 2.5), (-dw, dw, dh, 2.5)): wall(s, (.12, a), (.12, b), z0, z1, 'club_floor', 3)        # the back of the shop front
for v, e in ((-dw, 1), (dw, -1)): a, b = ((-.08, v), (.12, v))[::-e]; s.quad(T('clubred'), (*a, .05), (*b, .05), (*b, dh), (*a, dh), (.6, 0, .98, 1), .6)
s.quad(T('clubred'), (-.08, dw, dh), (.12, dw, dh), (.12, -dw, dh), (-.08, -dw, dh), (.6, 0, .98, .2))
g = s.at(.13, dw + .02, 0, 4); g.box(T('door_steel'), 0, .02, .06, 1.06, .065, dh - .02, (.02, .6, .3, .99), skip='d'); paint(g, ALU, .86, -.05, .95, .9, .02, 1.25); s.at(0, 0)        # the door, folded back against the wall
for v, sg in ((HW - .07, 1),):                                # a handrail all the way down
    H = .92; pts = [(U0 - .3, H + .05), (U0, H + .05), (U1, F + H), (U1 + .5, F + H)]
    for (a, za), (b, zb) in zip(pts, pts[1:]):
        q = SK.sub(SK.sq(BLK, 4, .012), 0, 0, .8, .2)
        for (p0, p1) in (((-.022, .022), (.022, .022)), ((-.022, -.022), (-.022, .022)), ((.022, -.022), (-.022, -.022))): s.quad(T('shop_paints'), (a, v + p0[0], za + p0[1]), (b, v + p0[0], zb + p0[1]), (b, v + p1[0], zb + p1[1]), (a, v + p1[0], za + p1[1]), q, .8)
    [paint(s, BLK, x - .015, v, fz(x) + H - .05, x + .015, HW, fz(x) + H - .01) for x in (U0, 3.2, 5, U1)]
G = T('glow_club'); gq = lambda m, n, *p: m.quad(G, *p, GLOW[n])
for u in (2.3, 4.1, 5.9): z = cz(u) - .02; k = (cz(3) - cz(2)); s.quad(G, (u - .06, HW - .02, z - 0 * k), (u + .06, HW - .02, z + .12 * k), (u + .06, HW - .02 - .5, z + .12 * k), (u - .06, HW - .52, z), GLOW['red']); lamp(u, .2, z - .25, 26, RED, .2)
gq(s, 'exit', (UE - .02, .42, -1.65), (UE - .02, -.42, -1.65), (UE - .02, -.42, -1.25), (UE - .02, .42, -1.25)); lamp(UE - .3, 0, -1.4, 5, (.2, 1, .5), .1, False); lamp(7.8, .1, -1.05, 16, RED, .2); lamp(.8, 0, 2.3, 20, RED, .2)
def bill(m, i, pts): m.quad(T(BK), *pts, cell(i))
for i, u, z in ((4, 1.75, .95), (7, 2.7, .35), (5, 3.65, -.3), (6, 4.6, -.9), (4, 5.55, -1.5)): bill(s, i, ((u + .62, -HW + .012, z), (u, -HW + .012, z), (u, -HW + .012, z + .62), (u + .62, -HW + .012, z + .62)))
bill(s, 11, ((.45, HW - .30 + .29, 1.35), (1.0, HW - .01, 1.35), (1.0, HW - .01, 1.9), (.45, HW - .01, 1.9))) if 0 else bill(s, 11, ((1.35, -HW + .012, 1.45), (.75, -HW + .012, 1.45), (.75, -HW + .012, 2.0), (1.35, -HW + .012, 2.0)))
bill(s, 10, ((UE - .012, -.05, -2.45), (UE - .012, -.65, -2.45), (UE - .012, -.65, -1.9), (UE - .012, -.05, -1.9)))
solid(-.04, dw, .13, 2, -1, 3.4); solid(-.04, -2, .13, -dw, -1, 3.4); solid(.13, HW, 9.8, 1.9, -5, 3.4); solid(.13, -1.05, O0, -HW, -5, 3.4); solid(O1, -1.05, 9.8, -HW, -5, 3.4); solid(O0, -1.05, O1, -HW, OH, 3.4); solid(UE, -HW, 9.8, HW, -5, 3.4); solid(.13, dw + .02, 1.2, HW, -1, 2.4)
solid(-.04, -dw, .13, dw, dh, 3.4); solid(.13, -HW, U0, HW, 2.5, 3.4); [solid(a, -HW, b, HW, round(cz((a + b) / 2), 2), 3.4) for a, b in strips[1:]]; solid(U1, -HW, UE, HW, cz(9), 3.4)

# ------------------------------------------------------------------ the room
m = Mesh('club_room')
wall(m, (R0, V1), (O0, V1), F, C); wall(m, (O1, V1), (R1, V1), F, C); wall(m, (O0, V1), (O1, V1), OH, C); wall(m, (R0, V0), (R0, V1), F, C); wall(m, (R1, V1), (R1, V0), F, C); wall(m, (R1, V0), (R0, V0), F, C, 'brick_brown', 2.2)
wall(m, (O0, V1), (O0, -HW), F, OH); wall(m, (O1, -HW), (O1, V1), F, OH); pq(m, BR, ((O0, -HW, OH), (O1, -HW, OH), (O1, V1, OH), (O0, V1, OH)))
DF = (3.7, -11.1, 10.3, -4.5)                                 # the dance floor's boards; concrete all round it
for a, b, c, d in ((R0, V0, DF[0], V1), (DF[2], V0, R1, V1), (DF[0], V0, DF[2], DF[1]), (DF[0], DF[3], DF[2], V1)): pq(m, FL, ((a, b, F), (c, b, F), (c, d, F), (a, d, F)), 3)
pq(m, FL, ((O0, V1, F), (O1, V1, F), (O1, -HW, F), (O0, -HW, F)), 3); pq(m, BD, ((DF[0], DF[1], F), (DF[2], DF[1], F), (DF[2], DF[3], F), (DF[0], DF[3], F)), 2.2); pq(m, 'club_floor', ((R0, V1, C), (R1, V1, C), (R1, V0, C), (R0, V0, C)), 3)
for a, b, c, d in ((DF[0] - .06, DF[1] - .06, DF[2] + .06, DF[1]), (DF[0] - .06, DF[3], DF[2] + .06, DF[3] + .06), (DF[0] - .06, DF[1], DF[0], DF[3]), (DF[2], DF[1], DF[2] + .06, DF[3])): q = SK.sub(SK.sq(ALU, 4, .012), 0, 0, .9, .3); m.quad(T('shop_paints'), (a, b, F + .006), (c, b, F + .006), (c, d, F + .006), (a, d, F + .006), q, .8)
solid(-.4, V0 - 1.2, R0, V1, -5, -.2); solid(R1, V0 - 1.2, R1 + 1.2, -HW, -5, -.2); solid(-.4, V0 - 1.2, R1 + 1.2, V0, -5, -.2); solid(-.4, V0 - 1.2, R1 + 1.2, V1, C, -.2)
for x in (3.1, 10.9):                                          # brick piers, steel beams across, a duct and cable tray along
    for y in (-4.0, -11.3):
        for a, b in (((x - .24, y - .24), (x - .24, y + .24)), ((x - .24, y + .24), (x + .24, y + .24)), ((x + .24, y + .24), (x + .24, y - .24)), ((x + .24, y - .24), (x - .24, y - .24))): wall(m, b, a, F, C - .28)
        solid(x - .24, y - .24, x + .24, y + .24, F, C)
        paint(m, BLK, x - .27, y - .27, F, x + .27, y + .27, F + .22, 'd')
for y in (-4.0, -7.65, -11.3): paint(m, WINE, R0, y - .10, C - .28, R1, y + .10, C - .24, 'lr', 1.); paint(m, WINE, R0, y - .02, C - .24, R1, y + .02, C - .03, 'lrt', 1.); paint(m, WINE, R0, y - .10, C - .03, R1, y + .10, C, 'lrt', 1.)
for k in range(8): y = V1 - .02 - k * 1.5; dr = (0, .02, .98, .24); m.box(T('duct'), R0 + .35, y - 1.5, C - .72, R0 + .85, y, C - .3, (.0, .30, .5, .62), (.0, .30, 1, .62), (.0, .30, .5, .62), skip='t', cut=.8)
# --- the bar down the right-hand side, as you come in
BX, B0, B1 = 11.55, -10.6, -4.6; q = SK.sub(cell(13), 0, 0, 1, 1)
for k in range(6): y = B0 + k; m.quad(T(BK), (BX, y + 1, F + .12), (BX, y, F + .12), (BX, y, F + 1.02), (BX, y + 1, F + 1.02), q, .5)
paint(m, BLK, BX + .04, B0 + .01, F, BX + .5, B1 - .01, F + .125, 'd'); paint(m, BLK, BX - .004, B0 + .01, F + 1.015, BX + .54, B1 - .01, F + 1.06, 't', 1.); m.box(T(BD), BX - .10, B0 - .06, F + 1.06, BX + .62, B1 + .06, F + 1.12, (0, 0, .3, .03), (0, 0, 2.8, .03), (0, 0, .33, 2.9), skip='d', cut=.6); m.quad(T(BK), (BX, B0, F), (BX + .55, B0, F), (BX + .55, B0, F + 1.06), (BX, B0, F + 1.06), SK.sub(q, 0, 0, .5, 1), .5); m.quad(T(BK), (BX + .55, B1, F), (BX, B1, F), (BX, B1, F + 1.06), (BX + .55, B1, F + 1.06), SK.sub(q, 0, 0, .5, 1), .5); paint(m, BLK, BX + .5, B0 + .01, F, BX + .545, B1 - .01, F + 1.06, 'ld', 1.)
m.box(T('shop_steel'), BX - .19, B0, F + .16, BX - .15, B1, F + .20, (0, 0, .05, .05), (0, 0, 3, .05), (0, 0, .05, 3)); [m.box(T('shop_steel'), BX - .19, y, F + .16, BX, y + .03, F + .19, (0, 0, .1, .05)) for y in (B0 + .1, -7.6, B1 - .13)]
solid(BX - .08, B0 - .05, BX + .6, B1 + .05, F, F + 1.12); solid(BX + .55, B1 - .02, R1, B1 + .06, F, F + 1.1); paint(m, BLK, BX + .551, B1 - .02, F, R1, B1 + .04, F + 1.08, 'd', .8); solid(BX + .55, B0 - .06, R1, B0 + .02, F, F + 1.1); paint(m, BLK, BX + .551, B0 - .04, F, R1, B0 + .02, F + 1.08, 'd', .8)
for z, t in ((F + .95, 'beer'), (F + 1.34, 'spirits'), (F + 1.73, 'wine'), (F + 2.12, 'spirits')):        # bottles against a warm light
    paint(m, BLK, R1 - .30, B0 + .2, z - .03, R1, B1 - .2, z, '', 1.); M, r = SK.stock(t)
    for k in range(4): y = B0 + .3 + k * 1.36; m.quad(M, (R1 - .16, y + 1.3, z), (R1 - .16, y, z), (R1 - .16, y, z + .34), (R1 - .16, y + 1.3, z + .34), r, .7)
    m.quad(G, (R1 - .012, B1 - .2, z + .02), (R1 - .012, B0 + .2, z + .02), (R1 - .012, B0 + .2, z + .09), (R1 - .012, B1 - .2, z + .09), GLOW['warm'])
for k in range(4): y = B0 + .35 + k * 1.4; paint(m, WHT, R1 - .55, y, F, R1, y + 1.3, F + .86, 'rd'); M, r = SK.stock('beer'); m.quad(M, (R1 - .556, y + 1.24, F + .12), (R1 - .556, y + .06, F + .12), (R1 - .556, y + .06, F + .46), (R1 - .556, y + 1.24, F + .46), r); m.quad(M, (R1 - .556, y + 1.24, F + .47), (R1 - .556, y + .06, F + .47), (R1 - .556, y + .06, F + .81), (R1 - .556, y + 1.24, F + .81), r)
solid(R1 - .56, B0 + .2, R1, B1 - .2, F, F + 2.3)
for y in (-9.6, -7.6, -5.6): lamp(R1 - .75, y, F + 1.7, 12, WRM, .25); lamp(BX - .1, y, C - .62, 9, WRM, .1); paint(m, BLK, BX - .005, y - .005, C - .40, BX + .005, y + .005, C); paint(m, BLK, BX - .10, y - .10, C - .498, BX + .10, y + .10, C - .40); m.quad(G, (BX - .08, y + .08, C - .5), (BX + .08, y + .08, C - .5), (BX + .08, y - .08, C - .5), (BX - .08, y - .08, C - .5), GLOW['warm'])
[paint(m, (ALU, BLK)[k % 2], BX + .12 + (k % 3) * .06, y, F + 1.12, BX + .19 + (k % 3) * .06, y + .07, F + 1.12 + (.13, .16)[k % 2], 'd') for k, y in enumerate((-10.1, -9.2, -8.3, -8.1, -6.9, -6.0, -5.2))]; m.quad(T(BK), (R1 - .01, -4.35, F + 1.35), (R1 - .01, -3.35, F + 1.35) , (R1 - .01, -3.35, F + 2.35), (R1 - .01, -4.35, F + 2.35), cell(8)) if 0 else m.quad(T(BK), (R1 - .012, -3.2, F + 1.3), (R1 - .012, -4.2, F + 1.3), (R1 - .012, -4.2, F + 2.3), (R1 - .012, -3.2, F + 2.3), cell(8)); lamp(R1 - .7, -3.7, F + 2.2, 5, WRM, .1, False)
for y in (-9.9, -8.7, -7.5, -6.3, -5.1): paint(m, BLK, BX - .62, y - .02, F, BX - .58, y + .02, F + .72, 'dt'); paint(m, BLK, BX - .78, y - .18, F, BX - .42, y + .18, F + .03, 'd'); m.box(T(BK), BX - .77, y - .17, F + .72, BX - .43, y + .17, F + .79, SK.sub(q, 0, 0, .4, .1), None, SK.sub(q, 0, 0, .4, .4), skip='d'); solid(BX - .76, y - .16, BX - .44, y + .16, F, F + .79)
# --- the DJ on a low stage at the far end, speakers either side, the name in neon behind
S0, S1, SV = 4.6, 9.4, V0 + 2.0; st = F + .32; m.box(T(BD), S0, V0, F, S1, SV, st, (0, 0, 2.2, .15), (0, 0, .9, .15), (0, 0, 2.2, .9), skip='bd', cut=.6); wall(m, (S0, SV), (S0, V0), F, st, BD, 2.2) if 0 else None; solid(S0, V0, S1, SV, F, st)
m.quad(T(BD), (S1, SV, F), (S0, SV, F), (S0, SV, st), (S1, SV, st), (0, 0, 2.2, .15), .6)
D0, D1 = 6.0, 8.0; paint(m, BLK, D0, SV - .75, st, D1, SV - .1, st + .98, 'd', .6); [m.quad(T(BK), (a + .66, SV - .092, st + .04), (a, SV - .092, st + .04), (a, SV - .092, st + .94), (a + .66, SV - .092, st + .94), cell(i)) for a, i in ((D0 + .01, 14), (D0 + .67, 15), (D0 + 1.33, 14))]; m.quad(G, (D1, SV - .085, st + .93), (D0, SV - .085, st + .93), (D0, SV - .085, st + .97), (D1, SV - .085, st + .97), GLOW['red']); solid(D0, SV - .78, D1, SV - .06, F, st + 1.1)
for a, w, i in ((D0 + .08, .62, 2), (D0 + .75, .5, 3), (D1 - .70, .62, 2)): paint(m, BLK, a, SV - .70, st + .98, a + w, SV - .16, st + 1.06, 'dt'); m.quad(T(BK), (a + w, SV - .16, st + 1.062), (a, SV - .16, st + 1.062), (a, SV - .70, st + 1.062), (a + w, SV - .70, st + 1.062), cell(i))
solid(S0, V0, S0 + .02, SV, F, st + 2) if 0 else None
for x in (S0 - 1.15, S1 + .05):                               # two stacks: a pair of bass bins, a pair of tops
    for z, h, d in ((F, .95, .9), (F + .95, .95, .9), (F + 1.9, .62, .6)):
        paint(m, BLK, x, V0 + .05, z, x + 1.1, V0 + .05 + d, z + h, 'fbd'); r = cell(0); y = V0 + .05 + d
        for a in (0, .55): m.quad(T(BK), (x + a + .55, y, z), (x + a, y, z), (x + a, y, z + h), (x + a + .55, y, z + h), r)
    solid(x, V0, x + 1.1, V0 + .97, F, F + 2.5)
m.box(T(BK), S0 + .25, V0 + .05, st, S0 + .95, V0 + .6, st + 1.2, cell(1), SK.sub(cell(15), 0, 0, 1, 1), cell(14), skip='bfd'); r = cell(1); m.quad(T(BK), (S0 + .95, V0 + .6, st), (S0 + .25, V0 + .6, st), (S0 + .25, V0 + .6, st + 1.2), (S0 + .95, V0 + .6, st + 1.2), r); solid(S0 + .25, V0, S0 + .95, V0 + .62, F, st + 1.2)
m.quad(G, (8.75, V0 + .03, F + 1.45), (5.25, V0 + .03, F + 1.45), (5.25, V0 + .03, F + 2.75), (8.75, V0 + .03, F + 2.75), GLOW['neon'], .9); lamp(7, V0 + .55, F + 2.35, 16, (1, .12, .22), .5); lamp(7, V0 + .5, F + 1.6, 9, (.2, .6, 1), .4)
# --- lighting truss over the floor, cans on it (the game swings the beams)
HEADS = []
for y in (-6.0, -9.6):
    z = C - .62
    for a, b in (((DF[0] - .3, y - .12), (DF[2] + .3, y - .12)), ((DF[2] + .3, y + .12), (DF[0] - .3, y + .12))):
        L = abs(b[0] - a[0]); m.quad(T(BK), (*a, z), (*b, z), (*b, z + .26), (*a, z + .26), SK.sub(cell(12), 0, 0, 1, 1)) if 0 else [m.quad(T(BK), (a[0] + (b[0] - a[0]) * j / 12, a[1], z), (a[0] + (b[0] - a[0]) * (j + 1) / 12, a[1], z), (a[0] + (b[0] - a[0]) * (j + 1) / 12, a[1], z + .26), (a[0] + (b[0] - a[0]) * j / 12, a[1], z + .26), cell(12)) for j in range(12)]
    [m.quad(T(BK), (DF[0] - .3 + j * .6, y + .12, z), (DF[0] + .3 + j * .6, y + .12, z), (DF[0] + .3 + j * .6, y - .12, z), (DF[0] - .3 + j * .6, y - .12, z), cell(12)) for j in range(12)]; [paint(m, BLK, x - .01, y - .01, z + .26, x + .01, y + .01, C, 'td') for x in (DF[0], 7, DF[2])]
    for x, e in ((DF[0] - .3, 1), (DF[2] + .3, -1)): m.quad(T(BK), (x, y + .12 * e, z), (x, y - .12 * e, z), (x, y - .12 * e, z + .26), (x, y + .12 * e, z + .26), cell(12))
    for x in (4.6, 7.0, 9.4): paint(m, BLK, x - .11, y - .11, z - .26, x + .11, y + .11, z - .02); m.quad(G, (x - .09, y + .09, z - .262), (x + .09, y + .09, z - .262), (x + .09, y - .09, z - .262), (x - .09, y - .09, z - .262), GLOW['lens']); HEADS.append([x, y, round(z - .28, 3)])
# --- booths down the left, tables, the toilets and the cloakroom hatch
for k in range(3):
    y = -4.9 - k * 2.35; qq = lambda a, b: SK.sub(q, 0, 0, min(1, a), min(1, b))
    for sy in (y, y - 1.9): m.box(T(BK), R0, sy - .24, F, R0 + 1.5, sy + .24, F + .46, qq(1, .5), qq(.5, .5), qq(1, .5), skip='dl', cut=.5)
    for sy, o in ((y + .24, 1), (y - 1.9 - .24, -1)): a, b = sorted((sy, sy + o * .12)); m.box(T(BK), R0, a, F, R0 + 1.5, b, F + 1.12, qq(1, 1), qq(.12, 1), qq(1, .12), skip='dl', cut=.5)
    solid(R0, y - .24, R0 + 1.5, y + .36, F, F + 1.12); solid(R0, y - 2.26, R0 + 1.5, y - 1.66, F, F + 1.12)
    m.box(T(BD), R0 + .1, y - 1.3, F + .70, R0 + 1.3, y - .6, F + .75, (0, 0, .5, .03), (0, 0, .3, .03), (0, 0, .55, .32), skip='l'); paint(m, BLK, R0 + .66, y - .99, F, R0 + .74, y - .91, F + .70, 'td'); solid(R0, y - 1.3, R0 + 1.3, y - .6, F, F + .75); [paint(m, c, R0 + a, y - b, F + .75, R0 + a + .06, y - b + .06, F + .75 + h, 'd') for c, a, b, h in ((ALU, .4, .8, .14), (SK.YELL, .95, 1.1, .13), (BLK, .7, 1.0, .19))]
    lamp(R0 + .5, y - .95, C - 1.25, 7, (RED, MAG, RED)[k], .1); paint(m, BLK, R0, y - .97, C - 1.12, R0 + .5, y - .93, C - 1.09); m.quad(G, (R0 + .40, y - .85, C - 1.14), (R0 + .60, y - .85, C - 1.14), (R0 + .60, y - 1.05, C - 1.14), (R0 + .40, y - 1.05, C - 1.14), GLOW['red']); bill(m, (6, 5, 7)[k], ((R0 + .012, y - 1.35, F + 1.35), (R0 + .012, y - .55, F + 1.35), (R0 + .012, y - .55, F + 2.15), (R0 + .012, y - 1.35, F + 2.15)))
for x in (1.4, 2.6): paint(m, WHT, x - .06, V1 - .05, F, x + .96, V1, F + 2.16, 'bd'); m.quad(T('shop_paints'), (x, V1 - .06, F), (x + .9, V1 - .06, F), (x + .9, V1 - .06, F + 2.1), (x, V1 - .06, F + 2.1), SK.sub(SK.sq(BLK, 4, .012), 0, 0, .9, .9), .6); paint(m, ALU, x + .78, V1 - .10, F + .95, x + .82, V1 - .06, F + 1.15)
bill(m, 9, ((2.2, V1 - .012, F + 2.22), (2.75, V1 - .012, F + 2.22), (2.75, V1 - .012, F + 2.75), (2.2, V1 - .012, F + 2.75))); lamp(2.4, V1 - .6, C - .35, 6, WRM, .1); gq(m, 'exit', (O0 + .3, V1 - .015, OH + .1), (O1 - .3, V1 - .015, OH + .1), (O1 - .3, V1 - .015, OH + .52), (O0 + .3, V1 - .015, OH + .52)); lamp(7.7, V1 - .5, OH + .2, 5, (.2, 1, .5), .1, False)
for i, x in ((4, 4.0), (5, 5.0), (6, 9.2), (7, 10.2)): bill(m, i, ((x, V1 - .012, F + 1.1), (x + .85, V1 - .012, F + 1.1), (x + .85, V1 - .012, F + 1.95), (x, V1 - .012, F + 1.95)))
for x, y, e, c in ((4.4, -5.2, 60, MAG), (9.6, -5.2, 60, BLU), (4.4, -10.2, 60, BLU), (9.6, -10.2, 60, MAG), (7, -7.7, 46, RED)): lamp(x, y, C - .95, e * .62, c, .35)
lamp(7, -7.5, C - .5, 26, (.8, .45, .5), 0, False, 'AREA', shape='RECTANGLE', size=9, size_y=8)

objs = [s.build(), m.build()]
if not QUICK: bake(objs, 72)
root = os.path.normpath(HERE + '/../..'); export(objs, root + '/assets/london/club.glb')
PEOPLE = dict(bar=[[12.45, -6.2, 180], [12.45, -9.0, 180]], dj=[7.0, V0 + .80, 90, round(st, 3)], guests=[[10.35, -5.7, 0, 'stand'], [10.4, -7.0, 0, 'talk'], [10.3, -9.35, 20, 'phone'], [11.0, -3.6, 200, 'talk'], [10.3, -3.2, -20, 'pocket'], [3.0, -5.85, 200, 'talk'], [6.2, -2.4, -60, 'stand'], [5.4, -2.9, -40, 'hip']], floor=DF, heads=HEADS)
json_ = dict(F=F, U0=U0, U1=round(U1, 3), room=[R0, V0, R1, V1], solids=SOL, lights=LIT, **PEOPLE); open(root + '/js/data/club.js', 'w').write('// written by tools/blender/build_club.py: metres from the middle of the club door, u into the building, v along the street\nexport default ' + json.dumps(json_, separators=(',', ':')) + ';\n'); print('CLUB', len(SOL), 'solids', len(LIT), 'lights')
