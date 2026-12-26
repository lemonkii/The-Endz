"""Trees with a real shape: a flared, slightly bent trunk with bark, limbs that fork, and sprays of leaves growing from the ends of the branches.
grow() adds one to a Mesh; settle() runs on the finished objects and gives the leaves soft shading (they face away from the middle of the crown, and share the light around them)."""
import math, random, bpy
from mathutils import Vector, kdtree
UP = Vector((0, 0, 1)); NRM = {}; LEAF = ('cut_tree', 'cut_autumn'); key = lambda v: (round(v[0], 3), round(v[1], 3), round(v[2], 3))
def tube(m, M_, P, R, n, r=None, rep=1.):
    """a bent, tapering branch. r = the bark's square on a shared sheet; without one the bark repeats every rep metres"""
    P = [Vector(p) for p in P]; L = 0; ref = Vector((1, 0, 0)) if abs((P[-1] - P[0]).normalized().x) < .8 else Vector((0, 1, 0)); K = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = d.cross(ref).normalized(); b = d.cross(a); K.append([p + (a * math.cos(t) + b * math.sin(t)) * R[i] for t in [2 * math.pi * k / n for k in range(n)]])
    for i in range(len(P) - 1):
        l = (P[i + 1] - P[i]).length; v0, v1 = L / rep, (L + l) / rep; L += l
        for k in range(n):
            u0, u1 = k / n, (k + 1) / n; q = (u0, v0, u1, v1) if r is None else (r[0] + (r[2] - r[0]) * u0, r[1], r[0] + (r[2] - r[0]) * u1, r[3]); j = (k + 1) % n; m.quad(M_, K[i][k], K[i][j], K[i + 1][j], K[i + 1][k], q)
def grow(m, BK, LF, x, y, h, r, clear, seed, limbs=7, subs=2, fill=2, size=None, tr=.19, br=None, z=.0, sides=7, lean=.25, keep=None, inner=4):
    """h = height, r = crown radius, clear = height of the first limb. LF = one leaf material or a list to pick from"""
    R = random.Random(seed); LF = LF if isinstance(LF, list) else [LF]; O = Vector((x, y, z)); s_ = size or min(1.9, r * .52); la = R.random() * 6.28; H = h - s_ * .72; bend = Vector((math.cos(la), math.sin(la), 0)) * lean
    at = lambda t: O + UP * (H * t) + bend * (math.sin(t * 2.7) * .8 + t * .5); rad = lambda t: tr * (1 - t) ** .8 + .018; f = clear / H
    tube(m, BK, [O - UP * .06, at(.35 / H), at(f * .5), at(f), at(f + (1 - f) * .33), at(f + (1 - f) * .7), at(1)], [tr * 1.75, tr * 1.08, rad(f * .5) * .98, rad(f), rad(f + (1 - f) * .33), rad(f + (1 - f) * .7), .02], sides, br)
    C = O + bend * .6 + UP * (clear + (h - clear) * .42); tips = []
    def card(p, d, roll, s, lf):
        d = d.normalized(); a = d.cross(UP); a = a.normalized() if a.length > .05 else Vector((1, 0, 0)); a = a * math.cos(roll) + d.cross(a) * math.sin(roll); w = a * s * .5; q = [p - w, p + w, p + w + d * s, p - w + d * s]
        if keep and not keep(p + d * s * .5): return
        far_ = max(q, key=lambda v: math.hypot(v.x - x, v.y - y)); g = math.hypot(far_.x - x, far_.y - y) - r      # nothing grows past the crown radius (walls are kept that far off)
        if g > 0: k_ = Vector((x - far_.x, y - far_.y, 0)).normalized() * g; q = [v + k_ for v in q]
        m.quad(lf, *q, (0, 0, 1, 1) if R.random() < .5 else (1, 0, 0, 1))
        for v in q: NRM[key(m.M @ v)] = ((v - C).normalized() + UP * .35).normalized()
    a0 = R.random() * 6.28
    for i in range(limbs):
        t = i / max(1, limbs - 1); a = a0 + i * 2.4 + R.uniform(-.25, .25); p0 = at(f * .96 + (1 - f) * .66 * t); el = math.radians(22 + 40 * t + R.uniform(-7, 7)); L = max(.6, r - s_ * .62) * (1 - .52 * t ** 1.6) * R.uniform(.88, 1.04); out = Vector((math.cos(a), math.sin(a), 0)); d1 = out * math.cos(el) + UP * math.sin(el); e2 = el * .42; d2 = out * math.cos(e2) + UP * math.sin(e2)
        p1 = p0 + d1 * L * .5; p2 = p1 + d2 * L * .56; rr = min(rad(f + (1 - f) * .6 * t) * .62, .11); tube(m, BK, [p0, p1, p2], [rr, rr * .66, .016], 4, br); tips.append((p2 - d2 * s_ * .12, d2 - UP * .10)); tips.append((p1 + (p2 - p1) * .35, (d2 + UP * .55)))
        for j in range(subs):
            sd = 1 if j % 2 else -1; q0 = p1.lerp(p2, .05 + .4 * (j // 2)) if j > 0 else p0.lerp(p1, .72); side = Vector((-out.y, out.x, 0)) * sd; d3 = (out * .62 + side * R.uniform(.7, 1.) + UP * R.uniform(.05, .45)).normalized(); q1 = q0 + d3 * L * R.uniform(.34, .48); tube(m, BK, [q0, q1], [rr * .5, .014], 3, br); tips.append((q1 - d3 * s_ * .15, d3 - UP * .12))
    top = at(1); tips += [(top - UP * s_ * .35, UP + Vector((math.cos(a0), math.sin(a0), 0)) * .15)]; tips += [(top - UP * s_ * .5, Vector((math.cos(a0 + k * 2.1), math.sin(a0 + k * 2.1), .75))) for k in range(3)]
    for i in range(inner):                                 # a few sprays close to the trunk, so there is no hole in the middle
        a = a0 + 1. + i * 2.4; t = (i + .5) / inner; p = at(f + (1 - f) * (.18 + .62 * t)); tips.append((p, Vector((math.cos(a), math.sin(a), .55))))
    for p, d in tips:
        lf = R.choice(LF); b = R.uniform(-.5, .5)
        for k in range(fill): card(p, d + Vector([R.uniform(-.16, .16) for _ in range(3)]), b + k * math.pi / fill, s_ * R.uniform(.86, 1.14), lf)
    return C
def flat(n, cap):
    if n is None: return (0., 0., 0.)
    z = max(-cap, min(cap, n.z)); h = math.hypot(n.x, n.y) or 1e-6; q = math.sqrt(1 - z * z) / h; return (n.x * q, n.y * q, z)
def settle(objs, k=10, light=True, cap=1.):
    for o in objs:
        me = o.data; mi = {i for i, q in enumerate(me.materials) if q.name.split('.')[0] in LEAF}
        if not mi: continue
        N = [(0., 0., 0.)] * len(me.loops); L = [l for p in me.polygons if p.material_index in mi for l in p.loop_indices]; co = [me.vertices[me.loops[l].vertex_index].co for l in L]
        for l, v in zip(L, co): N[l] = flat(NRM.get(key(v)), cap)
        c = me.color_attributes.get('Col') if light else None
        if c:
            t = kdtree.KDTree(len(L)); [t.insert(v, i) for i, v in enumerate(co)]; t.balance(); C = [tuple(c.data[l].color) for l in L]; S = {}
            for l, v in zip(L, co):
                q = key(v)
                if q not in S: near = t.find_n(v, k); S[q] = [sum(C[i][j] for _, i, _ in near) / len(near) for j in range(4)]
                c.data[l].color = S[q]
        me.normals_split_custom_set(N)
    print('SETTLED', len(objs))
