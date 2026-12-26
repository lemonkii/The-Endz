"""People, second version: 16 original adults. A modelled head (nose, brow, lips, chin, ears), hair with its own shape, shoulders, hands, shoes, trousers that pool over the shoe, coats in one piece.
One 512 sheet and one skinned mesh each. Run: blender -b --factory-startup --python cast.py
Everyone faces -Y, stands on z = 0 with arms down. All bones point straight up, so the game can turn them in plain x/y/z."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; import numpy as np; reset(); HERE_ = os.path.dirname(os.path.abspath(__file__)); objs = []
BONES = {'root': (None, (0, 0, .95)), 'spine': ('root', (0, 0, 1.08)), 'chest': ('spine', (0, 0, 1.25)), 'head': ('chest', (0, .01, 1.52))}
for s, n in ((-1, 'L'), (1, 'R')):                       # L is the person's own left? viewed from the front -X is on the left; they face -Y, so +X is their left
    BONES |= {'arm' + n: ('chest', (s * .185, 0, 1.415)), 'fore' + n: ('arm' + n, (s * .225, .01, 1.135)), 'hand' + n: ('fore' + n, (s * .245, -.01, .885)), 'thigh' + n: ('root', (s * .092, 0, .92)), 'shin' + n: ('thigh' + n, (s * .10, .005, .50)), 'foot' + n: ('shin' + n, (s * .105, .02, .09))}
R_ = dict(torso=(0, 0, 256, 160), arm=(256, 0, 384, 160), hand=(384, 0, 448, 64), shoe=(448, 0, 512, 64), skin=(386, 68, 510, 156), leg=(0, 160, 192, 352), head=(256, 160, 512, 416), hair=(4, 356, 252, 508), extra=(258, 418, 510, 510))
BONES |= {'skirtF': ('root', (0, 0, .92)), 'skirtB': ('root', (0, 0, .92))}
class Body:
    def __init__(s, name, tex): s.name, s.tex = name, tex; s.v = []; s.w = []; s.f = []; s.uv = []
    def loft(s, reg, rings, n=8, cap='', skip=(), both=False, v01=None, warp=None, mir=False):
        """rings bottom to top: (x, y, z, rx, ry, weights[, squareness]). u = .5 is the front. skip = ring segments left open"""
        x0, y0, x1, y1 = R_[reg]; base = len(s.v); zs = [r[2] for r in rings]; L = [0]
        for a, b in zip(rings, rings[1:]): L.append(L[-1] + math.dist(a[:3], b[:3]) + 1e-5)
        V = [l / L[-1] for l in L] if v01 is None else v01
        for r in rings:
            sq = r[6] if len(r) > 6 and not isinstance(r[6], tuple) else 0
            for i in range(n):
                t = 2 * math.pi * i / n; sx, cy = math.sin(t), math.cos(t); k = 1 + sq * (abs(sx * cy) * 2) * .35; p = [r[0] + sx * r[3] * k, r[1] + cy * r[4] * k, r[2]]
                if warp: p = warp(p, t, r)
                w = r[5]
                if 'legs' in w: q_ = w['legs']; f_ = min(1, max(0, .5 + p[0] / .16)); w = {'root': 1 - q_, 'thighL': q_ * (1 - f_), 'thighR': q_ * f_}
                s.v.append(p); s.w.append(skirted(w, p))
        U = lambda i: x1 - .6 - (x1 - x0 - 1.2) * i / n; W = lambda q: y1 - .6 - (y1 - y0 - 1.2) * q        # stay inside the sheet's own patch, or the neighbour shows as a dotted line
        if mir: U = lambda i: x0 + .6 + (x1 - x0 - 1.2) * i / n
        P = lambda u, v: (u / 512, 1 - v / 512)
        for j in range(len(rings) - 1):
            for i in range(n):
                if (i, j) in skip or i in skip: continue
                q = [base + j * n + i, base + j * n + (i + 1) % n, base + (j + 1) * n + (i + 1) % n, base + (j + 1) * n + i]; t = [P(U(i), W(V[j])), P(U(i + 1), W(V[j])), P(U(i + 1), W(V[j + 1])), P(U(i), W(V[j + 1]))]
                s.f.append(q[::-1]); s.uv.append(t[::-1])
                if both: i0 = len(s.v); s.v += [list(s.v[z]) for z in q]; s.w += [s.w[z] for z in q]; s.f.append([i0, i0 + 1, i0 + 2, i0 + 3]); s.uv.append(t)
        for c, j in (('b', 0), ('t', len(rings) - 1)):
            if c in cap:
                q = [base + j * n + i for i in range(n)]; um, vm = (x0 + x1) / 2, W(V[j]); t = [P(um + 6 * math.sin(i), min(y1 - 1, max(y0 + 1, vm + 3 * math.cos(i)))) for i in range(n)]
                s.f.append(q[::-1] if c == 't' else q); s.uv.append(t[::-1] if c == 't' else t)
    def grid(s, reg, pos, uv, w, close=True, flip=False):
        """rows of points, bottom to top; each row runs once round. uv in 0-1 of the region, w(point, row) = weights"""
        x0, y0, x1, y1 = R_[reg]; R, C = len(pos), len(pos[0]); base = len(s.v)
        for j in range(R):
            for i in range(C): s.v.append(list(pos[j][i])); s.w.append(w(pos[j][i], j))
        P = lambda u, v: ((x0 + .6 + (x1 - x0 - 1.2) * u) / 512, 1 - (y1 - .6 - (y1 - y0 - 1.2) * v) / 512)
        for j in range(R - 1):
            for i in range(C if close else C - 1):
                k = (i + 1) % C; q = [base + j * C + i, base + j * C + k, base + (j + 1) * C + k, base + (j + 1) * C + i]; a, b = uv[j][i][0], uv[j][k][0] if k else uv[j][i][0] * 0 + (1 if uv[j][i][0] > uv[j][0][0] else 0) if close else 0
                if close and k == 0: b = uv[j][i][0] + (uv[j][i][0] - uv[j][i - 1][0]) if not hasattr(s, 'seam') else s.seam
                t = [P(a, uv[j][i][1]), P(b, uv[j][k][1]), P(b, uv[j + 1][k][1]), P(a, uv[j + 1][i][1])]; s.f.append(q[::-1] if flip else q); s.uv.append(t[::-1] if flip else t)
    def finger(s, pts, bend, rad, side, w, n=6):
        """a round piece along pts (root to tip), bent by the given angles in the plane of the curl, closed with a blunt tip"""
        x0, y0, x1, y1 = R_['hand']; rows = []; base = len(s.v)
        tipd = (pts[-1] - pts[-2]).normalized(); P_ = pts + [pts[-1] + tipd * rad[-1] * .75]; R2 = rad + [rad[-1] * .45]; b2 = list(bend) + [bend[-1]]; L = [0]
        for a, b in zip(P_, P_[1:]): L.append(L[-1] + (b - a).length)
        for c, r, a in zip(P_, R2, b2):
            out = Vector((side * math.cos(a), 0, -math.sin(a)))              # towards the back of the hand
            for i in range(n): t = 2 * math.pi * (i + .5) / n; q = c + out * math.sin(t) * r * .92 + Vector((0, math.cos(t) * r, 0)); s.v.append(list(q)); s.w.append(w)
        uv = lambda i, j: ((x0 + 1 + (x1 - x0 - 2) * (i + .5) / n) / 512, 1 - (y0 + 33.5 + 29.5 * L[j] / L[-1]) / 512)
        for j in range(len(P_) - 1):
            for i in range(n):
                k = (i + 1) % n; q = [base + j * n + i, base + j * n + k, base + (j + 1) * n + k, base + (j + 1) * n + i]; t = [uv(i, j), uv(i + 1 if k else n - .5, j), uv(i + 1 if k else n - .5, j + 1), uv(i, j + 1)]
                s.f.append(q if side > 0 else q[::-1]); s.uv.append(t if side > 0 else t[::-1])
        j = len(P_) - 1; q = [base + j * n + i for i in range(n)]; t = [uv(i, j) for i in range(n)]; s.f.append(q if side > 0 else q[::-1]); s.uv.append(t if side > 0 else t[::-1])
    def quads(s, reg, pts, w):                             # loose double-sided quads, e.g. a cap's peak
        x0, y0, x1, y1 = R_[reg]
        for p in pts: b = len(s.v); s.v += [list(q) for q in p]; s.w += [w] * 4; t = [((x0 + 8 + 60 * a) / 512, 1 - (y0 + 10 + 20 * c) / 512) for a, c in ((0, 0), (1, 0), (1, 1), (0, 1))]; s.f += [[b, b + 1, b + 2, b + 3], [b + 3, b + 2, b + 1, b]]; s.uv += [t, t[::-1]]
    def build(s, k=1.0, kx=1.0):
        me = bpy.data.meshes.new(s.name); weld(s); me.from_pydata([(x * k * kx, y * k * kx, z * k) for x, y, z in s.v], [], s.f); L = me.uv_layers.new(name='UVMap')
        for p, uv in zip(me.polygons, s.uv):
            p.use_smooth = True
            for li, t in zip(p.loop_indices, uv): L.data[li].uv = t
        me.materials.append(mat(s.tex, s.tex)); o = bpy.data.objects.new(s.name, me); bpy.context.collection.objects.link(o)
        for b in BONES: o.vertex_groups.new(name=b)
        for i, w in enumerate(s.w):
            for b, q in w.items(): o.vertex_groups[b].add([i], q, 'REPLACE')
        ar = bpy.data.armatures.new(s.name + '_rig'); a = bpy.data.objects.new(s.name + '_rig', ar); bpy.context.collection.objects.link(a); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT')
        for b, (par, p) in BONES.items(): e = ar.edit_bones.new(b); e.head = [p[0] * k * kx, p[1] * k * kx, p[2] * k]; e.tail = [e.head[0], e.head[1], e.head[2] + .06]; e.parent = ar.edit_bones[par] if par else None
        bpy.ops.object.mode_set(mode='OBJECT'); return o, a
def skirted(w, p):
    """'skirt' = shared between the front and back panel bones by where the point is"""
    if 'skirt' not in w: return w
    k = w['skirt']; f = min(1, max(0, .5 - p[1] / .20)); f = f * f * (3 - 2 * f); return {'root': 1 - k, 'skirtF': k * f, 'skirtB': k * (1 - f)}
def weld(s):
    """join points that share a place and the same weights, so the light runs smoothly over joins"""
    seen, to = {}, []
    V, Wt = [], []
    for v, w in zip(s.v, s.w):
        key = (*[round(c, 5) for c in v], tuple(sorted((b, round(q, 3)) for b, q in w.items())), getattr(s, 'side', 0))
        if key not in seen: seen[key] = len(V); V.append(v); Wt.append(w)
        to.append(seen[key])
    F, U, used = [], [], set()
    for f, u in zip(s.f, s.uv):
        q = [to[i] for i in f]; keep = [i for i in range(len(q)) if q[i] != q[i - 1]]
        if len(set(q)) < 3: continue
        q2 = [q[i] for i in keep]; kk = frozenset(q2)
        if kk in used: base = len(V); V.extend(list(V[i]) for i in q2); Wt.extend(Wt[i] for i in q2); q2 = list(range(base, base + len(q2)))        # the inside of a double sheet
        used.add(kk); F.append(q2); U.append([u[i] for i in keep])
    s.v, s.w, s.f, s.uv = V, Wt, F, U
def m2(a, b, t): return {a: 1 - t, b: t}
# ---------------------------------------------------------------- the head: a surface you can ask for any angle (0 = front, + = +X) and height
import faces as FA; from faces import FRONT, WIDE, FACE; HZ0, HZH = 1.53, .26            # shape of the face: faces.py, shared with the paint
gu = lambda t: math.copysign(WIDE * abs(t) / FRONT if abs(t) < FRONT else WIDE + (1 - WIDE) * (abs(t) - FRONT) / (180 - FRONT), t)
HS = 1.05
def HX(p): return [p[0] * HS, (p[1] - .012) * HS + .006, 1.525 + (p[2] - 1.525) * HS]
def skull(t, z, F, out=0., face=True): return [float(v) for v in FA.surface(t, z, F, out, face)]
TT = [0, 5, 10, 16, 23, 31, 40, 50, 62, 76, 90, 106, 124, 142, 160]; TT = [-180] + [-t for t in TT[:0:-1]] + TT                  # -180 .. 160: once round, from the back, front columns closer together
ZZ = [1.530, 1.538, 1.548, 1.557, 1.565, 1.573, 1.5805, 1.587, 1.594, 1.602, 1.608, 1.616, 1.626, 1.638, 1.647, 1.655, 1.664, 1.673, 1.684, 1.700, 1.722, 1.746, 1.763, 1.774, 1.781]
def hairz(t, line, F): return float(FA.hairz(t, line))
hd_ = {'head': 1}
def tube(B, pts, r, sw, w=hd_, closed=False, n=4):
    """a thin wire along pts, in one flat colour: glasses, earrings"""
    u = [((196 + 16 * sw + a) / 512, 1 - (226 + b) / 512) for a, b in ((0, 0), (6, 0), (6, 3), (0, 3))]; P_ = [Vector(p) for p in pts]; N_ = len(P_); base = len(B.v)
    for i, p in enumerate(P_):
        d = (P_[(i + 1) % N_] - P_[i - 1]) if closed else (P_[min(N_ - 1, i + 1)] - P_[max(0, i - 1)]); d.normalize(); a = d.cross(Vector((0, 0, 1))); a = a.normalized() if a.length > .1 else Vector((1, 0, 0)); b = d.cross(a)
        for k in range(n): t = 2 * math.pi * (k + .5) / n; B.v.append(list(p + a * math.cos(t) * r + b * math.sin(t) * r)); B.w.append(w)
    for i in range(N_ if closed else N_ - 1):
        for k in range(n): q = [base + i * n + k, base + i * n + (k + 1) % n, base + (i + 1) % N_ * n + (k + 1) % n, base + (i + 1) % N_ * n + k]; B.f.append(q); B.uv.append(list(u)); 
def glasses(B, F, sw):
    y0 = skull(3, 1.652, F)[1] - .0025
    for s in (-1, 1):
        xe = .031 * F['eyes'] + .001; R = [(-.019, .010), (.017, .012), (.021, .004), (.018, -.012), (.006, -.017), (-.012, -.015), (-.019, -.006)]; at = lambda x, z: HX([s * (xe + x), y0 + 3.2 * (xe + x) ** 2, 1.6485 + z]); tube(B, [at(*p) for p in R], .0017, sw, closed=True)
        tube(B, [at(.020, .006), HX([s * .0735 * F['wide'], y0 + .035, 1.655]), HX([s * .0745 * F['wide'], .020, 1.655]), HX([s * .073 * F['wide'], .030, 1.645])], .0013, sw)
    tube(B, [HX([-.0125, y0, 1.654]), HX([0, y0 - .001, 1.656]), HX([.0125, y0, 1.654])], .0017, sw)
def hoops(B, F, r=.0125):
    for s in (-1, 1): tube(B, [HX([s * (.0735 + .004 * math.sin(a)), .012 + r * math.sin(a), 1.615 - r + r * math.cos(a)]) for a in [2 * math.pi * i / 9 for i in range(9)]], .0017, 1, closed=True, n=3)
def add_head(B, F, o=0., ears=True):
    B.seam = 1.0; uv = [[(.5 + .5 * gu(t), min(1, max(0, (z - HZ0) / HZH))) for t in TT] for z in ZZ]; B.grid('head', [[HX(skull(t, z, F, o)) for t in TT] for z in ZZ], uv, lambda p, j: hd_)
    for j, s in ((0, 1), (-1, 0)):                                      # close the chin and the crown
        i0 = len(B.v); B.v += [HX(skull(t, ZZ[j], F, o)) for t in TT]; B.w += [hd_] * len(TT); q = list(range(i0, i0 + len(TT))); u = [(384 / 512, 1 - (160 + 256 * (1 - (ZZ[j] - HZ0) / HZH) * .995) / 512)] * len(TT); B.f.append(q[::-1] if s else q); B.uv.append(u)
    for s in (-1, 1) if ears and not o else ():                                  # ears: a thin leaf standing off the head
        O = [(-.007, 1.612), (.004, 1.610), (.014, 1.622), (.022, 1.642), (.021, 1.660), (.010, 1.670), (-.004, 1.664), (-.008, 1.640)]; ax = lambda y, z, o: HX([s * (.0700 * F['wide'] * (1 - max(0, min(1, (1.625 - z) / .07)) * (1 - F['jaw'])) + o * .75 + max(0, y) * .34), y + .012, z]); n = len(O); i0 = len(B.v)
        B.v += [ax(y, z, -.006) for y, z in O] + [ax(y * .92, 1.64 + (z - 1.64) * .95, .009) for y, z in O] + [ax(.006, 1.641, .004)]; B.w += [hd_] * (2 * n + 1); c = lambda y, z: ((194 + 60 * (y + .009) / .032) / 512, 1 - (162 + 60 * (1.671 - z) / .062) / 512); F_, U_ = [], []
        for i in range(n): k = (i + 1) % n; F_ += [[i0 + i, i0 + k, i0 + n + k, i0 + n + i], [i0 + n + i, i0 + n + k, i0 + 2 * n]]; U_ += [[c(*O[i]), c(*O[k]), c(*O[k]), c(*O[i])], [c(*O[i]), c(*O[k]), c(.006, 1.641)]]        # a rim, dished towards the middle
        for f, u in zip(F_, U_): B.f.append(f if s > 0 else f[::-1]); B.uv.append(u if s > 0 else u[::-1])
VV = [0, .05, .16, .32, .50, .68, .83, .94, 1]
def shell(B, F, low, thick, reg='hair', w=hd_, edge=-.0015, vv=VV):
    """a cap of hair or cloth that follows the skull: low(t) = its lower edge, thick(t, z) = how far it stands off"""
    B.seam = 1.0; P, U = [], []
    for v in vv:
        row, ur = [], []
        for t in TT:
            a = low(t); z = a + (1.781 - a) * v; k = min(1, v / .14); k = k * (2 - k); h = edge + (thick(t, z) - edge) * k; p = skull(t, z, F, h * (1 if z < 1.75 else max(.35, 1 - (z - 1.75) / .045)), face=False); p[2] += h * max(0, (z - 1.69) / .09) ** 1.3; row.append(HX(p)); ur.append((.5 + .5 * t / 180 if t > -180 else 0, (.13 + .83 * v) if reg == 'extra' else .06 + .9 * v))
        P.append(row); U.append(ur)
    B.grid(reg, P, U, lambda p, j: w); i0 = len(B.v); B.v += [list(p) for p in P[-1]]; B.w += [w] * len(TT); B.f.append(list(range(i0, i0 + len(TT)))); x0, y0, x1, y1 = R_[reg]; B.uv.append([((x0 + x1) / 1024, 1 - (y0 + 4) / 512)] * len(TT))
def curtain(B, F, lo, start=62, out=.016, flare=0., back=.0):
    """hair that hangs: from the temples round the back, two skins with a closed lower edge. Below the chin it lies on the shoulders and moves with them"""
    T = [start, start + 12, start + 28, 112, 135, 158, 180]; T = [-t for t in T[:-1]] ; T = [abs(t) for t in T]; right = T + [180]; cols = [(t, 1) for t in right] + [(t, -1) for t in right[-2::-1]]; zs = [1.715, 1.685, 1.64, 1.59, 1.55] + [z for z in (1.50, 1.44, 1.37, 1.30) if z > lo + .02] + [lo]; zs = [z for z in zs if z >= lo]
    def at(t, s, z, o):
        zq = max(z, 1.60); p = skull(s * t, zq, F, o, face=False); d = max(0, 1.60 - z)
        if d: k = min(1, d / .16); p[0] *= 1 + flare * k - .10 * k * (back > 0); p[1] += back * k + (0 if t > 90 else .03 * k * (back > 0)); p[2] = z
        return HX(p) if z > 1.5 else [HX(p)[0], HX(p)[1], z - .0013]
    wt = lambda p, j: hd_ if zs[::-1][j] > 1.56 else m2('head', 'chest', min(.85, (1.56 - zs[::-1][j]) / .12))
    for inner in (0, 1):
        rows, U = [], []
        for r_, z in enumerate(zs[::-1]): o = lambda t: (out if not inner else out - .011) * (min(1, .45 + (t - start) / 26)) * (1 if z < 1.70 else .62); rows.append([at(t, s, z, o(t)) for t, s in cols]); U.append([(i / (len(cols) - 1), .02 + .8 * (z - lo) / (1.715 - lo)) for i in range(len(cols))])
        B.grid('hair', rows, U, wt, close=False, flip=not not inner) if True else 0
        if inner:                                                     # join the two skins along the bottom and the front edges
            for A_, B_ in ((prev[0], rows[0]), ([q[0] for q in prev], [q[0] for q in rows]), ([q[-1] for q in prev], [q[-1] for q in rows])):
                for i in range(len(A_) - 1): b = len(B.v); B.v += [list(A_[i]), list(A_[i + 1]), list(B_[i + 1]), list(B_[i])]; zz = [A_[i][2]] * 4; B.w += [hd_ if q[2] > 1.56 else m2('head', 'chest', min(.85, (1.56 - q[2]) / .12)) for q in B.v[-4:]]; B.f += [[b, b + 1, b + 2, b + 3], [b + 3, b + 2, b + 1, b]]; t = [((20 + 6 * a) / 512, 1 - 500 / 512) for a in range(4)]; B.uv += [t, t[::-1]]
        prev = rows
def tail(B, F, bun=False):
    if bun: B.loft('hair', [(0, .104, 1.742, .014, .012, hd_), (0, .112, 1.752, .034, .030, hd_), (0, .116, 1.775, .043, .038, hd_), (0, .114, 1.800, .036, .032, hd_), (0, .110, 1.815, .014, .012, hd_)], 9, cap='bt'); return
    c = {'head': .75, 'chest': .25}; B.loft('hair', [(0, .150, 1.415, .008, .008, c), (0, .160, 1.46, .024, .020, c), (0, .166, 1.53, .032, .026, {'head': .9, 'chest': .1}), (0, .164, 1.60, .034, .027, hd_), (0, .150, 1.665, .029, .024, hd_), (0, .130, 1.700, .020, .020, hd_), (0, .108, 1.712, .016, .018, hd_)], 8, cap='bt')
# ---------------------------------------------------------------- the whole person
def person(name, k=1.0, fem=False, bulk=1.0, hem=.86, hemr=1.0, leg='baggy', arm=1.0, coat=0, skirt=0, hair='crop', hood=None, cap=False, helmet=False, shoe='trainer', kx=1.0, bare=0, collar=1, face={}, line=.70, top_=0, belt=0, grip=0, tee=0, mask=0):
    B = Body(name, 'person_' + name); g = bulk; ch = {'chest': 1}; F = FACE[name]; line = F['line']; cl = 0 if top_ else 1       # top_ = a thin top: skin-tight, no lifted hem
    # torso, hem to collar: (z, half width, half depth, middle)
    if fem: T = [(hem, .160 * hemr, .116, .006), (.945 if hem < .94 else hem + .012, .163 if hem > .94 else .172, .118, .006), (1.00, .150, .108, .004), (1.07, .130, .094, .000), (1.13, .130, .095, -.002), (1.20, .141, .108, -.008), (1.265, .150, .122, -.014), (1.33, .154, .112, -.004), (1.39, .156, .096, .008), (1.432, .138, .078, .014), (1.462, .098, .062, .014), (1.484, .064, .056, .012)]
    else: T = [(hem, (.170 if top_ else .187) * hemr, .124 if top_ else .134, .006), (.945 if not top_ else hem + .03, .170 if top_ else .187, .124 if top_ else .134, .004), (1.02, .168 if top_ else .183, .124 if top_ else .130, .002), (1.10, .168 if top_ else .181, .124 if top_ else .128, .000), (1.18, .174 if top_ else .182, .128, .000), (1.27, .186, .131, -.004), (1.34, .188, .126, .002), (1.395, .186, .110, .009), (1.436, .164, .090, .014), (1.468, .112, .070, .014), (1.492, .070, .062, .012)]
    if coat: T = [t for t in T if t[0] >= .985]; T[0] = (.985, *T[0][1:]); T[0] = (T[0][0], T[0][1], T[0][2], T[0][3])
    G = lambda z: g if z < 1.40 else 1 + (g - 1) * max(0, (1.50 - z) / .10); LEG = lambda z: max(0, min(1, (.975 - z) / .30))
    W = lambda z: {'skirt': LEG(z)} if z < .975 else {'root': 1} if z < 1.0 else m2('root', 'spine', (z - 1.0) / .12) if z < 1.12 else m2('spine', 'chest', min(1, (z - 1.12) / .14))
    def cloth(p, t, r):                                                  # soft folds: the hem bunches, the back is flatter than the chest
        z = r[2]; c = math.cos(t); s_ = math.sin(t)
        if c > .3: p[1] -= .010 * c * (1.02 < z < 1.35)
        if fem and 1.19 < z < 1.30 and c < 0: p[1] -= .012 * math.exp(-((abs(p[0]) - .062) / .036) ** 2) - .008 * math.exp(-(p[0] / .02) ** 2)
        if z > 1.40: p[2] -= .020 * abs(s_) ** 1.5 * (z < 1.46)            # the shoulder line falls away from the neck
        return p
    rings = [(0, y, z, rx * G(z), ry * G(z), W(z), .35) for z, rx, ry, y in T]
    if not coat: a = rings[0]; rings = [(0, a[1], a[2] + .012, a[3] * .80, a[4] * .80, a[5], .35)] + ([(0, a[1], a[2], a[3] * .96, a[4] * .96, a[5], .35)] if cl else [a]) + ([(0, a[1], a[2] + .022, a[3] * 1.035, a[4] * 1.04, a[5], .35)] if cl else []) + rings[1:]
    n_ = 16; L = [math.dist(a[:3], b[:3]) for a, b in zip(rings, rings[1:])]; v0 = [0.] if coat else [0., .004]; zs = [r[2] for r in rings]; vv = [max(0.0, (z - rings[0 if coat else 1][2]) / (rings[-1][2] - rings[0 if coat else 1][2])) for z in zs]
    if not coat: vv[0] = 0.0
    B.loft('torso', rings, n_, cap='' if coat else 'b', v01=vv, warp=cloth)
    if coat:                                                             # the rest of the coat hangs from the very same ring
        a = rings[0]; zc = [coat, coat + .015] + [z for z in (.62, .72, .82, .91) if z > coat + .05] + [.985]; f_ = lambda z: (.985 - z) / (.985 - coat); R2 = [(0, a[1] + .004 * f_(z), z, a[3] * (1 + (.30 if fem else .22) * f_(z) ** .8), a[4] * (1 + (.50 if fem else .36) * f_(z) ** .8), {'skirt': min(1, f_(z) * 1.25)} if z < .98 else a[5], .35) for z in zc]; R2 = [(0, R2[0][1], coat + .03, R2[0][3] * .90, R2[0][4] * .90, R2[0][5], .35)] + R2
        pl = lambda p, t, r: [p[0], p[1] + (.010 * math.cos(6 * t) * (1 - (r[2] - coat) / (.985 - coat)) if r[2] < .98 else 0), p[2]]; B.loft('extra', R2, n_, cap='b', warp=pl)
        if belt: b_ = rings[0]; B.loft('extra', [(0, b_[1], .968, b_[3] * 1.02, b_[4] * 1.03, a[5], .35), (0, b_[1], .972, b_[3] * 1.065, b_[4] * 1.08, a[5], .35), (0, b_[1], 1.012, b_[3] * 1.05, b_[4] * 1.07, W(1.01), .35), (0, b_[1], 1.018, b_[3] * .99, b_[4] * 1.0, W(1.01), .35)], n_, v01=[.93, .94, .99, 1])
    if skirt: R2 = [(0, .004, skirt + .03, .172, .128, {'skirt': 1}), (0, .004, skirt, .190, .144, {'skirt': 1}), (0, .004, (skirt + .9) / 2, .186, .140, {'skirt': .8}), (0, .004, .88, .176, .130, {'skirt': .35}), (0, .004, .96, .160, .116, {'root': 1}), (0, .003, 1.03, .138, .100, {'root': .8, 'spine': .2})]; B.loft('extra', R2, n_, cap='b')
    if tee: B.loft('extra', [(0, .006, hem - tee + .012, .182, .130, W(hem - tee), .35), (0, .006, hem - tee, .196, .143, W(hem - tee), .35), (0, .006, hem + .03, .190, .138, W(hem + .03), .35)], n_, cap='b', v01=[.010, .014, .055])
    # hips under the jacket
    if not skirt: H = [(.795, .110, .085), (.83, .150, .108), (.89, .168, .120), (.95, .158, .109), (1.03, .116, .080)] if fem else [(.785, .120, .092), (.82, .158, .114), (.88, .170, .122), (.96, .166, .118), (1.03, .158, .110)]; B.loft('leg', [(0, .006, z, rx, ry, {'root': .55, 'thighL': .225, 'thighR': .225} if z < .80 else {'legs': .30} if z < .86 else {'root': 1}, .3) for z, rx, ry in H], 12, cap='b', v01=[.90, .92, .95, .98, 1])
    for s, n in ((-1, 'L'), (1, 'R')):
        th, sh, ft, ar, fo, ha = ({b + n: 1} for b in ('thigh', 'shin', 'foot', 'arm', 'fore', 'hand')); q = .93 if fem else 1; kn, sk_ = (lambda t: m2('thigh' + n, 'shin' + n, t)), (lambda t: m2('shin' + n, 'foot' + n, t))
        # leg: (z, half width, half depth, forward, weights)
        LT = {'baggy': [(.050, .070, .078, -.012, sk_(.5)), (.020, .094, .108, -.016, sk_(.55)), (.050, .103, .114, -.012, sk_(.4)), (.085, .088, .096, -.004, sk_(.15)), (.125, .101, .106, .000, sh), (.175, .089, .095, .006, sh), (.235, .099, .104, .012, sh), (.33, .093, .101, .016, sh), (.45, .088, .095, .006, kn(.75)), (.51, .090, .099, -.004, kn(.42)), (.58, .091, .099, -.002, kn(.12)), (.72, .095, .106, .002, th), (.84, .098, .114, .006, m2('thigh' + n, 'root', .12)), (.93, .090, .112, .006, m2('thigh' + n, 'root', .55))],
              'wide': [(.050, .074, .086, -.016, sk_(.5)), (.014, .106, .124, -.022, sk_(.55)), (.046, .114, .127, -.016, sk_(.4)), (.085, .101, .110, -.006, sk_(.15)), (.130, .113, .118, .000, sh), (.190, .102, .108, .006, sh), (.260, .110, .116, .012, sh), (.36, .104, .110, .014, sh), (.45, .100, .106, .006, kn(.75)), (.51, .101, .108, -.002, kn(.42)), (.58, .099, .106, .000, kn(.12)), (.72, .099, .110, .002, th), (.84, .098, .114, .006, m2('thigh' + n, 'root', .12)), (.93, .090, .112, .006, m2('thigh' + n, 'root', .55))],
              'straight': [(.060, .056, .062, -.004, sk_(.4)), (.034, .073, .084, -.010, sk_(.45)), (.062, .079, .088, -.006, sk_(.3)), (.095, .070, .076, .002, sk_(.1)), (.150, .078, .083, .006, sh), (.26, .077, .086, .014, sh), (.36, .078, .088, .016, sh), (.45, .073, .080, .006, kn(.75)), (.51, .075, .084, -.004, kn(.42)), (.58, .077, .086, -.002, kn(.12)), (.72, .085, .097, .002, th), (.84, .092, .110, .006, m2('thigh' + n, 'root', .12)), (.93, .088, .110, .006, m2('thigh' + n, 'root', .55))],
              'flare': [(.050, .066, .080, -.014, sk_(.5)), (.016, .088, .108, -.020, sk_(.55)), (.045, .090, .108, -.016, sk_(.4)), (.10, .080, .092, -.004, sk_(.1)), (.17, .073, .081, .004, sh), (.26, .063, .072, .012, sh), (.35, .061, .072, .014, sh), (.45, .058, .066, .006, kn(.75)), (.51, .061, .070, -.004, kn(.42)), (.58, .066, .076, -.002, kn(.12)), (.72, .078, .092, .002, th), (.83, .086, .106, .008, m2('thigh' + n, 'root', .12)), (.92, .084, .108, .008, m2('thigh' + n, 'root', .55))],
              'boot': [(.050, .034, .042, .010, sk_(.6)), (.085, .040, .050, .012, sk_(.35)), (.14, .042, .050, .016, sh), (.24, .052, .060, .020, sh), (.34, .057, .066, .020, sh), (.405, .059, .066, .012, sh), (.420, .050, .058, .010, sh), (.46, .049, .057, .006, kn(.7)), (.51, .051, .060, .000, kn(.42)), (.58, .056, .066, .000, kn(.12)), (.72, .068, .080, .002, th), (.83, .076, .092, .006, m2('thigh' + n, 'root', .12))]}[leg]
        if coat or skirt: lo_ = (coat or skirt) - .02; LT = [(z, rx * (1 - .26 * max(0, min(1, (z - lo_) / .14))), ry * (1 - .26 * max(0, min(1, (z - lo_) / .14))), y, w) for z, rx, ry, y, w in LT]
        cx = lambda z: s * float(np.interp(z, (0, .10, .50, .92), (.106 + .010 * (leg == 'wide'), .105 + .009 * (leg == 'wide'), .100 + .004 * (leg == 'wide'), .076 if coat or skirt else .088))); fold = lambda p, t, r: [p[0] + (.004 * math.sin(3 * t + r[2] * 60 + s) if r[2] < .40 and leg in ('baggy', 'wide') else 0), p[1] + (.004 * math.cos(2 * t + r[2] * 80) if r[2] < .40 and leg in ('baggy', 'wide') else 0), p[2] - (.010 * max(0, -math.cos(t)) if r[2] == LT[1][0] and leg != 'boot' else 0)]
        B.loft('leg', [(cx(z), y, z, rx * (.96 if fem and leg == 'straight' else 1), ry, w) for z, rx, ry, y, w in LT], 12, cap='b', warp=fold)
        # shoe: heel at y .078, toe at -.20, turned out a little. rings: (z, width, toe, heel)
        kinds = {'trainer': [(0, .96, -.196, .076), (.010, 1.05, -.204, .083), (.030, 1.06, -.205, .084), (.034, .97, -.196, .076), (.052, .97, -.186, .076), (.072, .90, -.158, .074), (.092, .80, -.108, .070), (.120, .74, -.062, .068)], 'boot': [(0, .92, -.186, .074), (.008, .98, -.190, .078), (.026, .98, -.190, .078), (.029, .93, -.184, .074), (.050, .92, -.172, .074), (.072, .85, -.138, .072), (.095, .78, -.080, .068), (.130, .76, -.050, .066)],
                 'flat': [(0, .80, -.178, .066), (.008, .86, -.184, .070), (.020, .86, -.182, .070), (.040, .82, -.160, .068), (.060, .74, -.122, .064), (.085, .68, -.060, .060)]}[shoe]
        def last(p, t, r, K={}):
            _, w, y0, y1 = r[6]; sn, cs = math.sin(t), math.cos(t); u = .5 - .5 * math.copysign(abs(cs) ** .80, cs); y = y1 + (y0 - y1) * u; half = float(np.interp(u, (0, .12, .30, .55, .74, .90, 1), (.018, .032, .034, .040, .0475, .036, .012))) * w; x = math.copysign(half, sn) * (1 if abs(sn) > .02 else 0) + (.006 * -s * max(0, u - .4)); a = s * math.radians(7); return [s * .106 + x * math.cos(a) - y * math.sin(a) * -1 * -1 if 0 else s * .106 + x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), r[2]]
        i0 = len(B.v); B.loft('shoe', [(0, 0, z, 1, 1, ft if z < .09 else sk_(.7), (z, w, a, b)) for z, w, a, b in kinds], 16, cap='bt', warp=last, v01=[0, .04, .27, .30, .45, .62, .82, 1][:len(kinds)] if shoe != 'flat' else [0, .06, .28, .5, .75, 1])
        # arm: down the bones, with a real shoulder. bare = where the sleeve stops (0-1 from the top), skin below
        full = 0 < bare < .05; a = arm * (1 + (g - 1) * .85); ox = -.030 if fem else 0; bz = 1.47 - .60 * bare if bare else 0; sl = lambda z, rx, ry: (rx * a, ry * a) if not bare or z > bz else (rx * (.80 if fem else .86), ry * (.80 if fem else .86)); up = lambda t: m2('arm' + n, 'chest', t)
        A = [(.905, .236, -.008, .026, .030, fo), (.874, .243, -.012, .045, .049, m2('fore' + n, 'hand' + n, .25)), (.890, .243, -.012, .049, .053, fo), (.925, .241, -.010, .045, .049, fo), (.985, .238, -.004, .051, .055, fo), (1.055, .232, .004, .052, .057, fo), (1.105, .229, .008, .053, .059, m2('arm' + n, 'fore' + n, .75)), (1.145, .226, .011, .053, .058, m2('arm' + n, 'fore' + n, .45)), (1.19, .223, .010, .054, .059, m2('arm' + n, 'fore' + n, .15)), (1.27, .215, .007, .058, .064, ar), (1.34, .206, .007, .062, .069, ar), (1.392, .196, .008, .062, .071, up(.15)), (1.430, .180, .010, .056, .064, up(.35)), (1.456, .158, .012, .044, .050, up(.60)), (1.470, .130, .013, .026, .032, up(.85))]
        hx = .245 + ox * .35; h = .92 if fem else 1.04; HD = lambda z: .885 + (z - .885) * h; wr = m2('fore' + n, 'hand' + n, .5); wa = .80 if fem else .86
        if bare: A = [(.880, .2425, -.010, .0215, .0285, wr), (.90, .241, -.009, .026, .031, fo), (.95, .239, -.006, .032, .037, fo), (1.02, .234, .001, .040, .044, fo)] + A[5:]
        if bare and bz > 1.0 and not full: A = sorted(A + [(bz - .002, float(np.interp(bz, [q_[0] for q_ in A[1:]], [q_[1] for q_ in A[1:]])), .008, .052, .057, ar if bz > 1.2 else fo), (bz + .006, float(np.interp(bz, [q_[0] for q_ in A[1:]], [q_[1] for q_ in A[1:]])), .008, .060, .066, ar if bz > 1.2 else fo)], key=lambda q_: q_[0])
        if fem: A = [(z, x + ox * min(1, max(.35, (z - .85) / .4)), y, rx * .90, ry * .90, w) for z, x, y, rx, ry, w in A]
        if bare: A[0] = (.880, hx, -.0115, .0195 / wa, .0285 / wa, wr)
        za = [q_[0] for q_ in A]; ta, tb = max(za), min(za); B.loft('arm', [(s * x, y, z, *sl(z, rx, ry), w) for z, x, y, rx, ry, w in A], 10, cap='bt', v01=None if 0 else ([0.0] + [(z - za[1]) / (ta - za[1]) for z in za[1:]] if not bare else [(z - tb) / (ta - tb) for z in za]))
        # hand: palm, curled fingers and a thumb
        # a palm that ends at the knuckles
        B.loft('hand', [(s * (hx + .004), -.021, HD(.786), .0085, .036, ha, .5), (s * (hx + .005), -.021, HD(.793), .0135, .041, ha, .5), (s * (hx + .004), -.020, HD(.812), .0155, .0425, ha, .5), (s * (hx + .002), -.017, HD(.838), .0170, .040, ha, .4), (s * hx, -.012, HD(.862), .0180, .031, ha), (s * hx, -.0115, .880, .0195, .0285, wr)] + ([] if bare else [(s * (hx - .003), -.010, .912, .021, .027, fo)]), 10, cap='b', v01=[.50, .52, .62, .76, .90, .97, 1][:6 if bare else 7], mir=s > 0)
        # four fingers, each its own piece, bent towards the palm (grip = closed round a handlebar); then the thumb
        for y_, ln, r_ in ((-.0510, .071, .0098), (-.0310, .080, .0102), (-.0112, .075, .0100), (.0078, .060, .0088)):
            c0 = Vector((s * (hx + .004), y_, HD(.796))); an = (.55, 1.75, 2.75) if grip else (.10, .34, .62); pts = [c0]
            for l_, a_ in zip((.44, .31, .25), an): pts.append(pts[-1] + Vector((-s * math.sin(a_), -.02 * (y_ + .021) / .03, -math.cos(a_))) * ln * h * l_)
            B.finger(pts, [an[0], (an[0] + an[1]) / 2, (an[1] + an[2]) / 2, an[2]], [r_ * h * q_ for q_ in (1.0, 1.02, .93, .74)], s, ha)
        tp = [(-.001, -.034, .845), (-.004, -.057, .822), (-.010, -.071, .796), (-.017, -.077, .771)] if not grip else [(-.001, -.034, .845), (-.010, -.055, .826), (-.027, -.062, .809), (-.043, -.060, .800)]
        B.finger([Vector((s * (hx + x_), y_, HD(z_))) for x_, y_, z_ in tp], [.12, .2, .3, .35] if not grip else [.3, .7, 1.0, 1.1], [.0150 * h, .0135 * h, .0118 * h, .0088 * h], s, ha)
    # neck and collar
    q = .86 if fem else 1; B.loft('skin', [(0, .016, 1.44, .070 * q, .066 * q, ch), (0, .014, 1.485, .058 * q, .060 * q, ch), (0, .010, 1.525, .0535 * q, .058 * q, m2('chest', 'head', .45)), (0, .010, 1.560, .0535 * q, .061 * q, m2('chest', 'head', .85)), (0, .014, 1.600, .056 * q, .062 * q, hd_)], 12)
    if collar and not hood == 'up': co = (.066 if fem else .073) + (g - 1) * .05; hc = .022 + .012 * collar; tl = lambda p, t, r: [p[0], p[1], p[2] - .020 * max(0, -math.cos(t)) + .006 * max(0, math.cos(t))]; B.loft('torso', [(0, .010, 1.462, co * 1.28, co * 1.12, ch), (0, .010, 1.484, co * 1.10, co * 1.02, ch), (0, .010, 1.492 + hc, co * 1.02, co * .98, ch), (0, .010, 1.496 + hc, co * .95, co * .92, ch), (0, .012, 1.480, co * .86, co * .84, ch)], 14, v01=[.90, .95, .985, .99, .97], warp=tl)
    if not helmet: add_head(B, F, .0045 if mask else 0, hair not in ('long', 'lob', 'bob'))
    sd_ = sum(map(ord, name)); fringe = lambda t: hairz(t, line, F) + float(FA.jag(t, sd_)) * (.0030 if abs(t) < 60 else .0012); lump = lambda t, z: .0011 * max(-1.1, min(1.8, float(FA.jag(t, sd_ + 3)))) * min(1, max(0, (z - 1.69) / .02))          # uneven, in clumps
    low = lambda t: hairz(t, line, F); mix = lambda a, b, x: a + (b - a) * max(0, min(1, x)); side = lambda t: max(0, min(1, (abs(t) - 34) / 30)); topz = lambda z: max(0, min(1, (z - 1.70) / .05))
    if helmet or mask or hood == 'up' or hair == 'none': pass
    elif hair == 'crop': shell(B, F, fringe, lambda t, z: .0050 + .0085 * topz(z) + lump(t, z))
    elif hair == 'fade': shell(B, F, lambda t: float(FA.topline(t, line)) - .001 + .0012 * float(FA.jag(t, sd_)), lambda t, z: .0025 + .0100 * topz(z - .004) + .5 * lump(t, z))
    elif hair == 'quiff': shell(B, F, fringe, lambda t, z: .0045 + topz(z) * (.012 + .020 * max(0, math.cos(math.radians(t))) * max(0, 1 - abs(z - 1.745) / .05)) + lump(t, z))
    elif hair == 'curls': shell(B, F, fringe, lambda t, z: .012 + .016 * topz(z) + .005 * math.sin(t * .13 + z * 160) * math.cos(z * 210 + t * .07))
    elif hair == 'swept': shell(B, F, lambda t: fringe(t) - (.012 * math.exp(-((t + 26) / 16) ** 2) if t < 0 else 0), lambda t, z: .007 + topz(z) * (.012 + .008 * math.sin(math.radians(t + 40))) + 1.3 * lump(t, z))
    elif hair in ('bob', 'long', 'lob'):
        fr = {'bob': lambda t: 1.688 + .006 * abs(t) / 40 if abs(t) < 46 else 1.655, 'lob': lambda t: 1.712 - .034 * (abs(t + 12) / 52) ** 2 if abs(t) < 54 else 1.650, 'long': lambda t: 1.732 - .05 * (abs(t) / 56) ** 2 if abs(t) < 56 else 1.665}[hair]; shell(B, F, lambda t: fr(t) if abs(t) < 90 else 1.64, lambda t, z: .011 + .007 * topz(z) - (.004 * math.exp(-(t / 7) ** 2) if hair != 'bob' else 0))
        curtain(B, F, {'bob': 1.535, 'lob': 1.445, 'long': 1.235}[hair], start={'bob': 50, 'lob': 58, 'long': 66}[hair], out=.0195, flare={'bob': .10, 'lob': .16, 'long': .02}[hair], back={'bob': 0, 'lob': .022, 'long': .040}[hair])
    elif hair in ('tail', 'bun'): shell(B, F, low, lambda t, z: .0055 + .003 * topz(z)); tail(B, F, hair == 'bun')
    S = lambda p: HX(p)
    if F['glasses']: glasses(B, F, 0 if F['glasses'] == 1 else 3)
    if F['hoops']: hoops(B, F)
    if hood == 'down': hw = lambda p, t, r: [p[0], p[1], p[2] - .055 * max(0, -math.cos(t)) - .010 * abs(math.sin(t))]; B.loft('extra', [(0, .030, 1.455, .100 * g, .080 * g, ch), (0, .052, 1.435, .138 * g, .112 * g, ch), (0, .066, 1.470, .146 * g, .118 * g, ch), (0, .064, 1.512, .126 * g, .104 * g, ch), (0, .050, 1.532, .100 * g, .086 * g, ch), (0, .036, 1.500, .080, .074, ch)], 14, cap='', warp=hw)
    if hood == 'up':
        # one cloth: rings from inside the opening, round the rim, over the head to the back. (y, half width, half height, middle height)
        Q = [(.020, .070, .100, 1.655), (-.055, .073, .104, 1.654), (-.082, .078, .110, 1.653), (-.088, .087, .119, 1.652), (-.070, .096, .127, 1.651), (-.020, .104, .134, 1.650), (.040, .106, .134, 1.648), (.090, .094, .120, 1.642), (.126, .066, .090, 1.632), (.142, .022, .036, 1.622)]; N_ = 18; B.seam = 1.0; R3, U3 = [], []
        for j_, (y, a, b, c) in enumerate(Q):
            row = []
            for i in range(N_):
                f = 2 * math.pi * i / N_; sn, cs = math.sin(f), math.cos(f); x, z = a * sn * (1 + .06 * (2 * sn * cs) ** 2), c + b * cs; yy = y - .010 * cs * (y < 0) + (.022 * max(0, -cs) if y < -.03 else 0); z = max(z, 1.505) if cs < 0 else z; row.append(HX([x, yy, z]))
            R3.append(row); U3.append([(i / N_, .05 + .9 * j_ / (len(Q) - 1)) for i in range(N_)])
        wh = lambda p, j: hd_ if p[2] > 1.60 else m2('chest', 'head', max(.35, (p[2] - 1.48) / .12)); B.grid('extra', R3, U3, wh); i0 = len(B.v); B.v += [list(p) for p in R3[-1]]; B.w += [hd_] * N_; B.f.append(list(range(i0, i0 + N_))); B.uv.append([(384 / 512, 1 - 425 / 512)] * N_)
        B.loft('extra', [(0, .010, 1.440, .140 * g, .098 * g, ch), (0, .016, 1.475, .118 * g, .092 * g, ch), (0, .020, 1.515, .100, .094, m2('chest', 'head', .2)), (0, .020, 1.550, .094, .092, m2('chest', 'head', .5))], 16)
    if cap or hair == 'beanie':
        shell(B, F, (lambda t: 1.700 - .012 * min(1, abs(t) / 90)) if cap else (lambda t: 1.692 - .020 * min(1, abs(t) / 100)), lambda t, z: (.0075 if cap else .013) + (.0045 if cap else .005) * topz(z), reg='extra', edge=.003)
        if cap:                                                          # a curved peak with some thickness
            cp = [(-.068, -.036), (-.046, -.068), (0, -.084), (.046, -.068), (.068, -.036)]; ti = [(-.066, -.104), (-.042, -.146), (0, -.160), (.042, -.146), (.066, -.104)]
            for dz, fl in ((0, 0), (-.006, 1)):
                for i in range(4): a, b, c_, d_ = cp[i], cp[i + 1], ti[i + 1], ti[i]; z_ = lambda p, o: HX([p[0], p[1], 1.712 - .016 * (p[0] / .068) ** 2 - o + dz]); b0 = len(B.v); B.v += [z_(a, 0), z_(b, 0), z_(c_, .010), z_(d_, .010)]; B.w += [hd_] * 4; u = [((270 + 50 * i + 40 * m_) / 512, 1 - (430 + 30 * n_2) / 512) for m_, n_2 in ((0, 0), (1, 0), (1, 1), (0, 1))]; q4 = [b0, b0 + 3, b0 + 2, b0 + 1]; B.f.append(q4[::-1] if fl else q4); B.uv.append(([u[0], u[3], u[2], u[1]])[::-1] if fl else [u[0], u[3], u[2], u[1]])
    if helmet:
        B.loft('extra', [(0, -.005, 1.53, .098, .125, hd_), (0, -.004, 1.57, .118, .146, hd_), (0, .004, 1.625, .126, .150, hd_), (0, .010, 1.70, .126, .148, hd_), (0, .014, 1.77, .108, .128, hd_), (0, .016, 1.82, .070, .084, hd_), (0, .016, 1.84, .024, .028, hd_)], 16, cap='tb')
        a, b = 1.618, 1.706; P = [(math.sin(t) * .131, -math.cos(t) * .156 + .006) for t in (-1.62, -1.30, -.9, -.45, 0, .45, .9, 1.30, 1.62)]
        hz_ = [0, .8, 1, 1, 1, 1, 1, .8, 0]; m_ = (a + b) / 2; h_ = (b - a) / 2
        for p, r, k0, k1 in zip(P, P[1:], hz_, hz_[1:]): i = len(B.v); B.v += [[*p, m_ - h_ * k0 - 1e-4], [*r, m_ - h_ * k1 - 1e-4], [*r, m_ + h_ * k1], [*p, m_ + h_ * k0]]; B.w += [hd_] * 4; B.f.append([i, i + 1, i + 2, i + 3]); B.uv.append([(260 / 512, 1 - 506 / 512)] * 2 + [(264 / 512, 1 - 507 / 512)] * 2)
    return B.build(k, kx)
P = [('bomber', dict(leg='wide', bulk=1.14, hem=.90, arm=1.06, hair='fade', collar=1.2)), ('puffer', dict(bulk=1.28, hem=.86, arm=1.18, hair='beanie', k=1.02, collar=2.0, face=dict(nose=1.1, lips=1.3))), ('parka', dict(bulk=1.18, hem=.72, hemr=1.10, hood='down', leg='straight', k=1.01, hair='swept', shoe='boot', face=dict(nose=1.15, chin=1.2))), ('tracky', dict(leg='wide', bulk=1.12, hem=.88, cap=True, k=.99, collar=1.6, hair='none', face=dict(lips=1.25, nose=1.05))),
     ('denim', dict(bulk=1.08, hem=.90, leg='straight', k=1.03, hair='curls', shoe='boot', collar=1, line=.68)), ('check', dict(bulk=1.10, hem=.80, k=1.02, arm=1.06, bare=.46, hair='crop', collar=.6, face=dict(jaw=1.04))), ('leather', dict(bulk=1.12, hem=.88, k=.98, hair='quiff', shoe='boot', collar=1.4, face=dict(brow=1.3, nose=1.2))), ('doorman', dict(bulk=1.20, hem=.955, top_=1, leg='wide', k=1.07, arm=1.14, bare=.36, hair='fade', shoe='boot', collar=0, face=dict(jaw=1.08, chin=1.3, nose=1.1))),
     ('hoodie', dict(leg='wide', hair='none', bulk=1.16, hem=.86, hood='up', arm=1.05, face=dict(nose=1.05, lips=1.25))), ('polo', dict(bulk=1.04, hem=.84, bare=.36, hair='swept', collar=.7)), ('wrap', dict(fem=True, hem=.98, top_=1, leg='flare', hair='long', k=.955, arm=.84, bare=.001, collar=0, shoe='flat')), ('skirt', dict(fem=True, hem=1.0, leg='boot', skirt=.56, hair='bob', k=.965, arm=1.02, shoe='flat', collar=1.2, bulk=1.06)),
     ('velour', dict(fem=True, hem=.92, leg='flare', hair='tail', k=.94, arm=1.0, bulk=1.05, collar=1, face=dict(lips=1.45))), ('mac', dict(fem=True, coat=.50, leg='straight', hair='lob', k=.96, arm=1.08, bulk=1.10, belt=1, shoe='flat', collar=1.6)), ('rider_a', dict(bulk=1.20, hem=.88, leg='wide', mask=1, grip=1, collar=1.4)), ('rider_b', dict(bulk=1.18, hem=.86, leg='wide', mask=1, k=.98, collar=1.2)),
     ('navy', dict(bulk=1.22, hem=.82, tee=.05, leg='wide', arm=1.12, hair='fade', collar=1.4, k=1.01)), ('silver', dict(fem=True, hem=.98, top_=1, leg='flare', hair='long', k=.955, arm=.82, bare=.001, collar=0, shoe='flat')), ('river', dict(bulk=1.22, hem=.88, leg='wide', arm=1.16, hair='beanie', collar=1.8, k=1.01, face=dict(nose=1.1))),
     ('halter', dict(fem=True, hem=.98, top_=1, leg='flare', hair='bob', k=.96, arm=.82, bare=.001, collar=0, shoe='flat')), ('jacket', dict(bulk=1.18, hem=.84, tee=.045, leg='wide', arm=1.10, hair='crop', collar=1.3, k=1.0)), ('trackie', dict(bulk=1.18, hem=.86, tee=.04, leg='wide', arm=1.10, cap=True, hair='none', collar=1.6, k=1.02)),
     ('washed', dict(bulk=1.20, hem=.80, leg='wide', arm=1.12, hair='fade', collar=1.2, k=1.03, face=dict(lips=1.3, nose=1.1))), ('boots', dict(fem=True, hem=.96, top_=1, leg='boot', hair='lob', k=.965, arm=.80, bare=.001, collar=0, shoe='boot')),
     ('suit_a', dict(bulk=1.10, hem=.80, leg='straight', arm=1.0, hair='fade', shoe='boot', collar=1.1, k=1.02)), ('suit_b', dict(bulk=1.06, hem=.80, leg='straight', arm=1.0, hair='swept', shoe='boot', collar=1.1, k=1.0)), ('suit_c', dict(bulk=1.18, hem=.80, leg='straight', arm=1.02, hair='crop', shoe='boot', collar=1.1, k=.98, face=dict(jaw=1.06, nose=1.15))), ('suit_d', dict(fem=True, hem=.90, leg='boot', skirt=.56, hair='bob', k=.96, arm=.98, shoe='flat', collar=1.0, bulk=1.02))]
for _n, _k in P:                                          # clothes hang on the body instead of standing off it like padding
    _k['bulk'] = 1 + (_k.get('bulk', 1.) - 1) * (.85 if _n == 'puffer' else .50); _k['arm'] = _k.get('arm', 1.) * (1. if _k.get('bare') == .001 else .95 if _n == 'puffer' else .86)
rigs = []
for n, kw in [p for p in P if not os.environ.get('ONLY') or p[0] in os.environ['ONLY'].split(',')]: o, a = person(n, **kw); objs.append(o); rigs.append(a)
# ambient occlusion only, baked with everyone on their own, then attach the skeletons
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 24; vl = bpy.context.view_layer; s.world.light_settings.distance = .25
for o in objs: o.hide_render = True
for o in objs:
    o.hide_render = False; me = o.data; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); vl.objects.active = o; me.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = me.color_attributes['ao']
    bpy.ops.object.bake(target='VERTEX_COLORS', type='AO'); got = [d.color[0] for d in me.color_attributes['ao'].data]; c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for d, a in zip(c.data, got): d.color = (0, 0, 0, a)
    me.color_attributes.remove(me.color_attributes['ao']); me.color_attributes.active_color = me.color_attributes['Col']; me.color_attributes.render_color_index = 0; o.hide_render = True
for o, a in zip(objs, rigs): o.hide_render = False; o.parent = a; m = o.modifiers.new('rig', 'ARMATURE'); m.object = a
bpy.ops.file.make_paths_absolute(); os.makedirs(HERE + '/blend', exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=HERE + '/blend/cast.blend')
path = os.path.normpath(HERE + os.environ.get('OUTP', '/../../assets/people/people.glb')); os.makedirs(os.path.dirname(path), exist_ok=True); bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in objs + rigs]
bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_vertex_color='ACTIVE', export_animations=False, export_lights=False, export_cameras=False, export_rest_position_armature=True)
print('GLB', path, os.path.getsize(path) // 1024, 'KB', 'tris', [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in objs])
