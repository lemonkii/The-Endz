"""People: ~16 original adults built from lofted rings, one 512 sheet and one skinned mesh each. Run: blender -b --factory-startup --python shot_p.py
Everyone faces -Y, stands on z = 0 with arms down. All bones point straight up, so the game can turn them in plain x/y/z."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; reset(); HERE_ = os.path.dirname(os.path.abspath(__file__)); objs = []
BONES = {'root': (None, (0, 0, .95)), 'spine': ('root', (0, 0, 1.08)), 'chest': ('spine', (0, 0, 1.25)), 'head': ('chest', (0, .01, 1.52))}
for s, n in ((-1, 'L'), (1, 'R')):                       # L is the person's own left? viewed from the front -X is on the left; they face -Y, so +X is their left
    BONES |= {'arm' + n: ('chest', (s * .185, 0, 1.415)), 'fore' + n: ('arm' + n, (s * .225, .01, 1.135)), 'hand' + n: ('fore' + n, (s * .245, -.01, .885)), 'thigh' + n: ('root', (s * .092, 0, .92)), 'shin' + n: ('thigh' + n, (s * .10, .005, .50)), 'foot' + n: ('shin' + n, (s * .105, .02, .09))}
R_ = dict(torso=(0, 0, 256, 160), arm=(256, 0, 384, 160), hand=(384, 0, 448, 64), shoe=(448, 0, 512, 64), skin=(386, 68, 510, 156), leg=(0, 160, 192, 352), head=(256, 160, 512, 416), hair=(4, 356, 252, 508), extra=(258, 418, 510, 510))
class Body:
    def __init__(s, name, tex): s.name, s.tex = name, tex; s.v = []; s.w = []; s.f = []; s.uv = []
    def loft(s, reg, rings, n=8, cap='', skip=(), both=False, v01=None, warp=None):
        """rings bottom to top: (x, y, z, rx, ry, weights[, squareness]). u = .5 is the front. skip = ring segments left open"""
        x0, y0, x1, y1 = R_[reg]; base = len(s.v); zs = [r[2] for r in rings]; L = [0]
        for a, b in zip(rings, rings[1:]): L.append(L[-1] + math.dist(a[:3], b[:3]) + 1e-5)
        V = [l / L[-1] for l in L] if v01 is None else v01
        for r in rings:
            sq = r[6] if len(r) > 6 else 0
            for i in range(n):
                t = 2 * math.pi * i / n; sx, cy = math.sin(t), math.cos(t); k = 1 + sq * (abs(sx * cy) * 2) * .35; p = [r[0] + sx * r[3] * k, r[1] + cy * r[4] * k, r[2]]
                if warp: p = warp(p, t, r)
                w = r[5]
                if 'legs' in w: q_ = w['legs']; f_ = min(1, max(0, .5 + p[0] / .16)); w = {'root': 1 - q_, 'thighL': q_ * (1 - f_), 'thighR': q_ * f_}
                s.v.append(p); s.w.append(w)
        U = lambda i: x1 - (x1 - x0) * i / n; W = lambda q: y1 - (y1 - y0) * q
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
    def quads(s, reg, pts, w):                             # loose double-sided quads, e.g. a cap's peak
        x0, y0, x1, y1 = R_[reg]
        for p in pts: b = len(s.v); s.v += [list(q) for q in p]; s.w += [w] * 4; t = [((x0 + 8 + 60 * a) / 512, 1 - (y0 + 10 + 20 * c) / 512) for a, c in ((0, 0), (1, 0), (1, 1), (0, 1))]; s.f += [[b, b + 1, b + 2, b + 3], [b + 3, b + 2, b + 1, b]]; s.uv += [t, t[::-1]]
    def build(s, k=1.0, kx=1.0):
        me = bpy.data.meshes.new(s.name); me.from_pydata([(x * k * kx, y * k * kx, z * k) for x, y, z in s.v], [], s.f); L = me.uv_layers.new(name='UVMap')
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
def m2(a, b, t): return {a: 1 - t, b: t}
def person(name, k=1.0, fem=False, bulk=1.0, hem=.86, hemr=1.0, leg='baggy', arm=1.0, coat=0, skirt=0, hair='short', hood=None, cap=False, helmet=False, shoe=1.0, kx=1.0):
    B = Body(name, 'person_' + name); g = bulk; rt, sp, ch = {'root': 1}, {'spine': 1}, {'chest': 1}
    # torso: hem to collar
    if fem: T = [(hem, .165 * hemr, .112), (.96, .160, .112), (1.08, .128, .092), (1.20, .142, .108), (1.30, .152, .122), (1.40, .158, .092), (1.46, .115, .075), (1.50, .062, .060)]
    else: T = [(hem, .172 * hemr, .122), (.96, .172, .122), (1.08, .170, .120), (1.20, .180, .126), (1.32, .195, .130), (1.41, .190, .112), (1.465, .125, .086), (1.51, .070, .066)]
    W = lambda z: {'legs': min(.75, max(.35, (1.0 - z) * 3.2))} if z < .95 else {'legs': .12} if z < 1.0 else m2('root', 'spine', (z - 1.0) / .12) if z < 1.12 else m2('spine', 'chest', min(1, (z - 1.12) / .12))
    B.loft('torso', [(0, .005 if z < 1.4 else .012, z, rx * (g if z < 1.45 else 1), ry * (g if z < 1.45 else 1), W(z), .35) for z, rx, ry in T], 12, cap='b')
    for s, n in ((-1, 'L'), (1, 'R')):
        th, sh, ft, ar, fo, ha = ({b + n: 1} for b in ('thigh', 'shin', 'foot', 'arm', 'fore', 'hand')); q = .9 if fem else 1; tk = .62 if skirt else .8 if coat else 1
        # leg
        knee, calf, ank = {'baggy': (.088, .092, .094), 'straight': (.076, .072, .070), 'flare': (.064, .070, .100), 'boot': (.055, .056, .046)}[leg]; xl = .092 * (1 if not fem else .95)
        B.loft('leg', [(s * .105, .018, .055, ank * 1.02, ank * 1.18, {**ft} if 0 else m2('shin' + n, 'foot' + n, .3)), (s * .105, .015, .10, ank, ank * 1.1, sh), (s * .104, .018, .28, calf * q, calf * 1.08 * q, sh), (s * .10, .004, .47, knee * q, knee * q, m2('thigh' + n, 'shin' + n, .7)), (s * .10, 0, .53, knee * q * 1.03, knee * q * 1.05, m2('thigh' + n, 'shin' + n, .3)), (s * xl, .004, .74, (.090 if not fem else .082) * tk, (.100 if not fem else .092) * tk, th), (s * (xl - .006), .008, .93, .092 * tk, .112 * tk, m2('thigh' + n, 'root', .5))], 9)
        # shoe
        f = shoe; B.loft('shoe', [(s * .108, -.045, 0, .046 * f, .142 * f, ft, .6), (s * .108, -.045, .035, .049 * f, .146 * f, ft, .6), (s * .108, -.035, .062, .044 * f, .128 * f, ft, .4), (s * .107, .0, .10, .038 * f, .072 * f, ft)], 8, cap='bt')
        # arm and hand
        a = arm * g; sx = .175 if not fem else .150; dx = sx - .185
        B.loft('arm', [(s * (.246 + dx), -.012, .875, .042 * a, .045 * a, m2('fore' + n, 'hand' + n, .3)), (s * (.243 + dx), -.008, .93, .048 * a, .050 * a, fo), (s * (.232 + dx), .004, 1.09, .050 * a, .054 * a, m2('arm' + n, 'fore' + n, .8)), (s * (.226 + dx), .008, 1.16, .050 * a, .055 * a, m2('arm' + n, 'fore' + n, .25)), (s * (.212 + dx), .004, 1.30, .056 * a, .063 * a, ar), (s * (.192 + dx), .003, 1.40, .058 * a, .070 * a, m2('arm' + n, 'chest', .25)), (s * (.150 + dx), .005, 1.455, .044 * a, .056 * a, m2('arm' + n, 'chest', .55))], 8, cap='t')
        B.loft('hand', [(s * (.247 + dx), -.026, .72, .012, .026, ha), (s * (.250 + dx), -.024, .78, .016, .042, ha), (s * (.249 + dx), -.018, .83, .018, .043, ha), (s * (.246 + dx), -.012, .885, .024, .028, ha)], 6, cap='b')
        B.loft('hand', [(s * (.236 + dx), -.062, .775, .008, .010, ha), (s * (.240 + dx), -.052, .815, .012, .014, ha), (s * (.244 + dx), -.03, .85, .012, .014, ha)], 5, cap='b')
    # neck, head with chin, nose and ears
    hd = {'head': 1}; q = .93 if fem else 1; B.loft('skin', [(0, .016, 1.45, .062 * q, .062 * q, ch), (0, .012, 1.52, .052 * q, .055 * q, m2('chest', 'head', .5)), (0, .008, 1.57, .052 * q, .058 * q, hd)], 8)
    def face(p, t, r):
        z = r[2]; fr = max(0, -math.cos(t)); sd = abs(math.sin(t))
        if fr > .99 and 1.60 < z < 1.665: p[1] -= .021 if z < 1.64 else .009          # nose
        if z < 1.57 and fr > .4: p[0] *= .82                                            # chin narrower than the jaw
        return p
    H = [(1.532, .036, .050, -.022), (1.548, .052, .074, -.008), (1.585, .064, .088, .000), (1.622, .071, .094, .004), (1.655, .074, .097, .008), (1.695, .077, .099, .012), (1.735, .072, .092, .016), (1.765, .052, .068, .018), (1.780, .022, .030, .018)]
    B.loft('head', [(0, y, z, rx * q, ry * q, hd) for z, rx, ry, y in H], 14, cap='bt', warp=face, v01=[.10, .17, .30, .43, .55, .70, .85, .95, 1])
    if hair == 'short' and not helmet: B.loft('hair', [(0, .020, 1.70, .081, .101, hd), (0, .020, 1.742, .078, .098, hd), (0, .020, 1.776, .058, .074, hd), (0, .020, 1.794, .024, .032, hd)], 12, cap='t')
    front = tuple(range(5, 9)) if 0 else (5, 6)
    if hair in ('bob', 'long', 'tail'):
        lo = {'bob': 1.50, 'long': 1.33, 'tail': 1.60}[hair]; k_ = (4, 5, 6, 7); sk = {(i, j) for i in k_ for j in range(0, 3)}
        B.loft('hair', [(0, .040, lo, .070 if hair != 'tail' else .064, .058 if hair != 'tail' else .080, m2('head', 'chest', .5 if hair == 'long' else 0)), (0, .030, (lo + 1.62) / 2 if hair != 'tail' else 1.625, .083 if hair != 'tail' else .074, .080 if hair != 'tail' else .092, hd), (0, .022, 1.64, .084, .100, hd), (0, .018, 1.70, .084, .104, hd), (0, .018, 1.748, .079, .099, hd), (0, .018, 1.784, .056, .072, hd), (0, .018, 1.800, .022, .030, hd)], 12, cap='t', skip=sk, both=True)
        if hair == 'tail': B.loft('hair', [(0, .175, 1.45, .012, .012, hd), (0, .165, 1.55, .030, .026, hd), (0, .135, 1.66, .034, .030, hd), (0, .100, 1.70, .020, .020, hd)], 6, cap='bt')
    if hood == 'down': B.loft('extra', [(0, .055, 1.44, .135, .110, ch), (0, .075, 1.49, .128, .118, ch), (0, .080, 1.53, .105, .095, ch), (0, .070, 1.525, .080, .070, ch)], 10)
    if hood == 'up':
        sk = {(i, j) for i in (5, 6) for j in (1, 2, 3)}
        B.loft('extra', [(0, .02, 1.45, .110, .100, ch), (0, .018, 1.55, .096, .112, m2('chest', 'head', .6)), (0, .022, 1.63, .100, .122, hd), (0, .026, 1.70, .100, .122, hd), (0, .030, 1.76, .088, .110, hd), (0, .035, 1.80, .055, .072, hd), (0, .038, 1.815, .016, .022, hd)], 12, cap='t', skip=sk, both=True)
    if cap or hair == 'beanie':
        B.loft('extra', [(0, .016, 1.695, .084, .106, hd), (0, .018, 1.745, .083, .104, hd), (0, .020, 1.79, .062, .080, hd), (0, .020, 1.812, .022, .030, hd)], 12, cap='t')
        if cap: B.quads('extra', [[(-.062, -.075, 1.712), (0, -.092, 1.724), (0, -.176, 1.706), (-.05, -.150, 1.692)], [(0, -.092, 1.724), (.062, -.075, 1.712), (.05, -.150, 1.692), (0, -.176, 1.706)]], hd)
    if helmet:
        sk = {(i, j) for i in (5, 6) for j in (2,)}
        B.loft('extra', [(0, -.005, 1.53, .098, .125, hd), (0, -.004, 1.57, .118, .146, hd), (0, .004, 1.625, .126, .150, hd), (0, .010, 1.70, .126, .148, hd), (0, .014, 1.77, .108, .128, hd), (0, .016, 1.82, .070, .084, hd), (0, .016, 1.84, .024, .028, hd)], 12, cap='tb')
        a, b, c_ = 1.622, 1.703, -.160                                      # dark visor wrapped over the front
        P = [(math.sin(t) * .131, -math.cos(t) * .156 + .006) for t in (-1.05, -.5, 0, .5, 1.05)]
        for p, r in zip(P, P[1:]): i = len(B.v); B.v += [[*p, a], [*r, a], [*r, b], [*p, b]]; B.w += [hd] * 4; B.f.append([i, i + 1, i + 2, i + 3]); B.uv.append([(260 / 512, 1 - 506 / 512)] * 2 + [(264 / 512, 1 - 507 / 512)] * 2)
    if coat: B.loft('extra', [(0, .008, coat, .215 * g, .180 * g, {'legs': .8}), (0, .008, (coat + .95) / 2, .195 * g, .150 * g, {'legs': .55}), (0, .005, .98, .178 * g, .130 * g, rt)], 12, both=True)
    if skirt: B.loft('extra', [(0, .004, skirt, .186, .142, {'legs': .85}), (0, .004, .80, .182, .140, {'legs': .45}), (0, .004, .98, .150, .108, rt)], 12, both=True)
    o, a = B.build(k, kx); return o, a
P = [('bomber', dict(bulk=1.12, hem=.90, arm=1.05)), ('puffer', dict(bulk=1.26, hem=.88, arm=1.12, hair='beanie', k=1.02)), ('parka', dict(bulk=1.16, hem=.70, hemr=1.08, hood='down', leg='straight', k=1.01)), ('tracky', dict(bulk=1.10, hem=.88, cap=True, k=.99)),
     ('denim', dict(bulk=1.06, hem=.90, leg='straight', k=1.03)), ('check', dict(bulk=1.08, hem=.80, k=1.02, arm=1.05)), ('leather', dict(bulk=1.10, hem=.86, k=.98)), ('doorman', dict(bulk=1.24, hem=.90, coat=.52, leg='straight', k=1.07, arm=1.12)),
     ('hoodie', dict(hair='none', bulk=1.14, hem=.86, hood='up', k=1.0)), ('polo', dict(bulk=1.0, hem=.84, k=1.0)), ('wrap', dict(fem=True, hem=.92, leg='flare', hair='long', k=.955, arm=.72)), ('skirt', dict(fem=True, hem=1.0, leg='boot', skirt=.56, hair='bob', k=.965, arm=.9)),
     ('velour', dict(fem=True, hem=.90, leg='flare', hair='tail', k=.94, arm=.92, bulk=1.04)), ('mac', dict(fem=True, hem=.94, coat=.50, leg='straight', hair='bob', k=.96, arm=.98, bulk=1.06)), ('rider_a', dict(bulk=1.12, hem=.88, helmet=True)), ('rider_b', dict(bulk=1.14, hem=.86, helmet=True, k=.98))]
rigs = []
for n, kw in P: o, a = person(n, **kw); objs.append(o); rigs.append(a)
# ambient occlusion only, baked with everyone on their own, then attach the skeletons
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 24; vl = bpy.context.view_layer; s.world.light_settings.distance = .25
for o in objs: o.hide_render = True
for o in objs:
    o.hide_render = False; me = o.data; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); vl.objects.active = o; me.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = me.color_attributes['ao']
    bpy.ops.object.bake(target='VERTEX_COLORS', type='AO'); got = [d.color[0] for d in me.color_attributes['ao'].data]; c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for d, a in zip(c.data, got): d.color = (0, 0, 0, a)
    me.color_attributes.remove(me.color_attributes['ao']); me.color_attributes.active_color = me.color_attributes['Col']; me.color_attributes.render_color_index = 0; o.hide_render = True
for o, a in zip(objs, rigs): o.hide_render = False; o.parent = a; m = o.modifiers.new('rig', 'ARMATURE'); m.object = a
bpy.ops.file.make_paths_absolute(); os.makedirs(HERE + '/blend', exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=HERE + '/blend/shot_p.blend')
path = os.path.normpath(HERE + '/../../assets/people/people.glb'); os.makedirs(os.path.dirname(path), exist_ok=True); bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in objs + rigs]
bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_vertex_color='ACTIVE', export_animations=False, export_lights=False, export_cameras=False, export_rest_position_armature=True)
print('GLB', path, os.path.getsize(path) // 1024, 'KB', 'tris', [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in objs])
