"""Shelf stock modelled in 3D and rendered straight on into strips 1.2 m wide and .342 m high: two sheets of 14 (goods_a, goods_b).
Run: blender -b --factory-startup --python shop_goods.py"""
import bpy, math, random, os, sys
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; OUT = H + '/goods_raw/'; os.makedirs(OUT, exist_ok=True)
def gpu(sc):
    """use the graphics card when Blender can, else the processor"""
    try:
        p = bpy.context.preferences.addons['cycles'].preferences
        for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
            try: p.compute_device_type = t
            except TypeError: continue
            p.get_devices(); d = [q for q in p.devices if q.type == t]
            if d: [setattr(q, 'use', q.type == t) for q in p.devices]; sc.cycles.device = 'GPU'; print('GPU', t, d[0].name); return
    except Exception as e: print('no gpu', e)
MT = {}
def mat(k, rgb=None, img=None, rough=.5, metal=0., trans=0., uvs=1):
    if k in MT: return MT[k]
    m = bpy.data.materials.new(k); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Transmission Weight'].default_value = trans
    if img:
        t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True)
        if rgb: x = n.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; x.inputs['B'].default_value = (*rgb, 1); n.links.new(t.outputs[0], x.inputs['A']); n.links.new(x.outputs['Result'], b.inputs['Base Color'])
        else: n.links.new(t.outputs[0], b.inputs['Base Color'])
    elif rgb: b.inputs['Base Color'].default_value = (*rgb, 1)
    MT[k] = m; return m
LAB = mat('label', img=H + '/tex/src_labels.png', rough=.45); FOIL = mat('foil', img=H + '/tex/src_labels.png', rough=.22, metal=.25); src = lambda n: H + '/src_textures/' + n
TIN, WHITE, BLACK = mat('tin', (.6, .6, .58), rough=.3, metal=1), mat('white', (.8, .8, .76), rough=.4), mat('black', (.02, .02, .022), rough=.35); CARD = mat('card', (1.2, 1.1, 1), src('Cardboard004_Color.jpg'), .9); WOOD = mat('wood', (1.1, .9, .7), src('weathered_planks.jpg'), .9)
def glass(k, c): return mat('g_' + k, c, rough=.08)
GR, BR, CL, AMB = glass('green', (.02, .09, .03)), glass('brown', (.10, .04, .012)), glass('clear', (.50, .56, .56)), glass('amber', (.34, .13, .02))
OBJ = []
def obj(vs, fs, uvs, ms, mi=None, smooth=False):
    me = bpy.data.meshes.new('o'); me.from_pydata(vs, [], fs); L = me.uv_layers.new(name='UVMap'); [me.materials.append(m) for m in ms]
    for i, (p, u) in enumerate(zip(me.polygons, uvs)):
        p.material_index = mi[i] if mi else 0; p.use_smooth = smooth
        for l, q in zip(p.loop_indices, u): L.data[l].uv = q
    o = bpy.data.objects.new('o', me); bpy.context.collection.objects.link(o); OBJ.append(o); return o
def cell(j, i, e=.004): return i / 8 + e, 1 - (j + 1) / 8 + e, (i + 1) / 8 - e, 1 - j / 8 - e
def box(x, y, z, w, d, h, m=LAB, c=None, rot=0, side=None):
    r = c or (0, 0, 1, 1); a = math.radians(rot); P = lambda u, v, t: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z + t); v = [P(u, q, t) for t in (0, h) for u, q in ((-w / 2, 0), (w / 2, 0), (w / 2, d), (-w / 2, d))]
    R = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]; e = [(r[0], r[3] - (r[3] - r[1]) * .06), (r[2], r[3] - (r[3] - r[1]) * .06), (r[2], r[3]), (r[0], r[3])]
    return obj(v, [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (2, 3, 7, 6)], [R, e, e, e, R], [m])
def lathe(x, y, z, prof, ms, mi, c=None, n=20, turn=0, sx=1):
    """prof = [(r, z)], mi = material per strip; label strips show the cell on the front half"""
    vs, fs, uv, k = [], [], [], []; r = c or (0, 0, 1, 1); Z = [p[1] for p in prof]; lab = [i for i, q in enumerate(mi) if ms[q] in (LAB, FOIL)]; z0, z1 = (Z[lab[0]], Z[lab[-1] + 1]) if lab else (Z[0], Z[-1])
    for q, zz in prof: vs += [(x + q * sx * math.cos(2 * math.pi * i / n), y + q * math.sin(2 * math.pi * i / n), z + zz) for i in range(n)]
    for s in range(len(prof) - 1):
        for i in range(n):
            j = (i + 1) % n; a, b = s * n, s * n + n; fs.append((a + i, a + j, b + j, b + i)); U = lambda t: r[0] + (r[2] - r[0]) * (((t / n + turn - .5) % 1) * 1.0 if False else min(1, max(0, ((t / n * 360 + turn) % 360 - 190) / 160))); V = lambda zz: r[1] + (r[3] - r[1]) * min(1, max(0, (zz - z0) / max(1e-6, z1 - z0))); uv.append([(U(i), V(Z[s])), (U(i + 1), V(Z[s])), (U(i + 1), V(Z[s + 1])), (U(i), V(Z[s + 1]))]); k.append(mi[s])
    fs.append(tuple(range((len(prof) - 1) * n, len(prof) * n))); uv.append([(0, 0)] * n); k.append(mi[-1]); return obj(vs, fs, uv, ms, k, True)
def tin(x, y, z, r, h, c, m=LAB): lathe(x, y, z, [(r, 0), (r * 1.03, .004), (r, .008), (r, h - .008), (r * 1.03, h - .004), (r * .96, h), (r * .92, h - .004)], [TIN, m], [0, 0, 1, 0, 0, 0], c, turn=random.uniform(-14, 14))
def bottle(x, y, z, r, h, c, g, cap=BLACK, neck=.32, neckr=.33, lo=.12, hi=.55): lathe(x, y, z, [(r * .9, 0), (r, .01), (r, h * lo), (r * 1.015, h * lo + .001), (r * 1.015, h * hi), (r, h * hi + .001), (r, h * (1 - neck) - .02), (r * neckr, h * (1 - neck * .55)), (r * neckr, h * .92), (r * neckr * 1.2, h * .921), (r * neckr * 1.2, h)], [g, LAB, cap], [0, 0, 0, 1, 0, 0, 0, 0, 2, 2], c, turn=random.uniform(-16, 16))
def bag(x, y, z, w, h, c, m=FOIL, d=.05, rot=0):
    n = 10; vs, fs, uv = [], [], []; R = random.Random(int(x * 1e4) + int(z * 1e3)); a = math.radians(rot)
    for sd in (0, 1):
        for j in range(n + 1):
            for i in range(n + 1): u, v = i / n, j / n; b = (max(0, math.sin(math.pi * u)) * max(0, math.sin(math.pi * v))) ** .45 * d / 2 * R.uniform(.82, 1.12); X = (u - .5) * w * (1 - .05 * math.sin(math.pi * v)); Z = v * h; vs.append((x + X * math.cos(a) - (Z - h / 2) * math.sin(a), y + (d / 2 - b if sd == 0 else d / 2 + b), z + h / 2 + X * math.sin(a) + (Z - h / 2) * math.cos(a)))
    N_ = (n + 1) ** 2; r = c or (0, 0, 1, 1)
    for sd in (0, 1):
        for j in range(n):
            for i in range(n): k = [j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i]; k = k if sd == 0 else k[::-1]; fs.append([q + sd * N_ for q in k]); uv.append([(r[0] + (r[2] - r[0]) * (q % (n + 1)) / n, r[1] + (r[3] - r[1]) * (q // (n + 1)) / n) for q in k])
    return obj(vs, fs, uv, [m], smooth=True)
def ball(x, y, z, r, m, sz=1.): lathe(x, y, z, [(r * math.sin(math.pi * i / 8) + 1e-4, r * sz * (1 - math.cos(math.pi * i / 8))) for i in range(9)], [m], [0] * 8, n=14)
def row(w, f, gap=.004, miss=.05, depth=2, dy=.09, x0=-.6, x1=.6, face=(2, 4)):
    """fill the shelf from left to right in facings of the same product; f(x, y, kind)"""
    x = x0 + w / 2 + .003; R = random; k = R.randrange(8)
    while x + w / 2 < x1:
        for _ in range(R.randint(*face)):
            if x + w / 2 >= x1: break
            n0 = 1 if R.random() < miss * 2 else 0
            if R.random() > miss: [f(x + R.uniform(-.003, .003), .04 + y * dy + R.uniform(0, .012), k) for y in range(n0, depth)]
            x += w + gap
        k = (k + R.randint(1, 3)) % 8
C = cell; r_ = random
def fruit(k):
    cols = [((.55, .08, .04), .036), ((.62, .30, .03), .038), ((.30, .42, .06), .035), ((.62, .50, .05), .03), ((.10, .20, .04), .045), ((.45, .05, .06), .032), ((.35, .22, .10), .033), ((.60, .18, .03), .02)]
    for i in range(4):
        x = -.45 + i * .3; c, r = cols[(i + k) % 8]; box(x, .0, 0, .285, .3, .10, WOOD if (i + k) % 2 else CARD); m = mat('fruit%d' % ((i + k) % 8), c, rough=.35)
        for a in range(4):
            for b in range(int(.27 / (2 * r))): ball(x - .135 + r + b * 2 * r + r_.uniform(-.004, .004), .02 + a * .06, .075 + a * .035 + r_.uniform(0, .012), r, m, r_.uniform(.85, 1.1))
        box(x, -.012, .115 + .06, .09, .004, .06, WHITE)
def clothes():
    m = mat('steel', (.55, .55, .56), rough=.25, metal=1); fab = ['denim_fabric.jpg', 'cotton_jersey.jpg', 'Fabric030_Color.jpg']; cols = [(.35, .4, .7), (1.1, 1, .9), (.7, .2, .2), (.25, .25, .28), (.5, .6, .4), (.9, .7, .4), (.6, .5, .7)]; x = -.59
    lathe(0, 0, 0, [(.001, 0), (.001, .001)], [m], [0]); box(0, .1, .325, 1.2, .012, .012, m)
    while x < .58:
        k = r_.randrange(21); w = r_.uniform(.028, .055); f = mat('fab%d' % k, cols[k % 7], src(fab[k % 3]), .95); h = r_.uniform(.29, .36); n = 6; vs = []; fs = []; uv = []
        for j in range(n + 1): t = j / n; s = .5 + .5 * min(1, (1 - t) * 6); q = r_.uniform(-.004, .004); vs += [(x + q - w / 2 * s, .0, -.05 + t * h), (x + q, -.012 * s, -.05 + t * h), (x + q + w / 2 * s, .0, -.05 + t * h)]
        for j in range(n):
            for i in (0, 1): a = j * 3 + i; fs.append((a, a + 1, a + 4, a + 3)); uv.append([(i * .1 + k * .05, j * .1), (i * .1 + .1 + k * .05, j * .1), (i * .1 + .1 + k * .05, j * .1 + .1), (i * .1 + k * .05, j * .1 + .1)])
        obj(vs, fs, uv, [f], smooth=True); box(x, -.004, -.05 + h, .004, .02, .06, m); x += w * .86
def spines(j=7):
    x = -.59
    while x < .58:
        w = r_.uniform(.016, .042); h = r_.uniform(.19, .27); k = r_.randrange(8); q = C(r_.choice((j, 1, 4, 6)), k); u = r_.uniform(.1, .7); box(x + w / 2, r_.uniform(0, .02), 0, w * .95, .15, h, LAB, (q[0] + (q[2] - q[0]) * u, q[1], q[0] + (q[2] - q[0]) * (u + .22), q[3]), 0); x += w
        if r_.random() < .04: x += .05
def tat():
    x = -.56; cols = [(.6, .1, .1), (.1, .3, .5), (.7, .5, .1), (.15, .4, .2), (.7, .7, .66), (.5, .2, .4)]
    while x < .56:
        k = r_.randrange(6); pl = mat('pl%d' % r_.randrange(6), cols[r_.randrange(6)], rough=.35); w = .1
        if k == 0: [lathe(x, .06, z, [(.045, 0), (.052, .06), (.056, .062), (.056, .068), (.05, .07)], [pl], [0] * 4) for z in (0, .062, .124)]
        elif k == 1: [box(x, .02, z, .1, .1, .055, mat('pl%d' % r_.randrange(6), cols[r_.randrange(6)], rough=.35)) for z in (0, .058, .116, .174)]
        elif k == 2: tin(x, .06, 0, .036, .16, C(6, r_.randrange(6, 8)))
        elif k == 3: box(x, .03, 0, .1, .06, .2, LAB, C(1, r_.randrange(8)))
        elif k == 4: [lathe(x, .06, z, [(.036, 0), (.04, .085), (.036, .086)], [pl], [0] * 2) for z in (0, .09)]
        else: bag(x, .02, 0, .1, .2, C(2, r_.randrange(8)))
        x += w + .012
def bread(k): [bag(-.5 + i * .165, .02, 0, .155, .15, C(1, (i * 2 + k) % 8), LAB, .11) for i in range(7)]; [bag(-.5 + i * .165, .05, .13, .155, .14, C(1, (i * 3 + 1) % 8), LAB, .11) for i in range(7) if r_.random() < .7]
def phones():
    [(box(-.54 + i * .12, .02, .035, .068, .009, .14, BLACK), box(-.54 + i * .12, .0185, .045, .06, .002, .12, mat('scr%d' % (i % 4), [(.1, .3, .5), (.3, .15, .4), (.05, .25, .2), (.5, .3, .1)][i % 4], rough=.1)), box(-.54 + i * .12, .0, 0, .09, .09, .035, WHITE)) for i in range(10)]; [box(-.56 + i * .1, .1, .21, .08, .02, .11, LAB, C(6, i % 3)) for i in range(12) if r_.random() < .9]
def crate():
    x = -.59
    [box(-.4 + i * .4, -.01, 0, .39, .34, .2, WOOD) for i in range(3)]
    for i in range(3):
        for j in range(16): k = r_.randrange(8); box(-.4 + i * .4 + r_.uniform(-.006, .006), .02 + j * .018, .02, .31, .004, .31 - j * .002 + r_.uniform(-.012, .012), LAB, C(7, k))
def pots():
    cols = [(.30, .42, .08), (.6, .06, .03), (.7, .66, .5), (.45, .2, .5), (.62, .3, .05), (.65, .6, .3)]
    for i in range(6):
        x = -.5 + i * .2; box(x, 0, 0, .19, .3, .09, TIN); m = mat('sal%d' % i, cols[i], rough=.6)
        for _ in range(60): ball(x + r_.uniform(-.08, .08), r_.uniform(.02, .28), .07 + r_.uniform(0, .05), r_.uniform(.008, .018), m, r_.uniform(.4, .9))
def cakes():
    for i in range(8):
        x = -.525 + i * .15; k = r_.randrange(3); m = mat('cake%d' % k, [(.42, .22, .08), (.62, .42, .2), (.16, .07, .03)][k], rough=.7); ic = mat('ice%d' % (i % 3), [(.8, .5, .55), (.75, .72, .62), (.3, .15, .08)][i % 3], rough=.4); box(x, 0, 0, .13, .2, .012, WHITE)
        for a, b in ((-.03, .03), (.03, .03), (0, .1)): lathe(x + a, .04 + b, .012, [(.022, 0), (.03, .035), (.034, .04), (.026, .058), (.004, .066)], [m, ic], [0, 0, 1, 1])
def hair(): row(.056, lambda x, y, k: bottle(x, y, 0, .026, .2 - (k % 3) * .02, C(6, 5 + k % 2), WHITE if k % 2 else BLACK, neck=.22, neckr=.4, lo=.08, hi=.7))
def fags(): [box(-.565 + i * .06, .02, z, .056, .03, .088, LAB, C([4, 6, 5][(i // 3) % 3], (i // 3 + j) % 8)) for j, z in enumerate((0, .115, .23)) for i in range(20)]; [box(0, 0, z - .012, 1.2, .1, .008, WHITE) for z in (.115, .23, .33)]
def beer(): [tin(-.565 + i * .066, .04 + d * .07, z, .032, .165, C(5, [2, 5, 7, 2][(i // 5) % 4]), FOIL) for z in (0, .168) for i in range(18) for d in (0, 1)]
S = dict(tins=lambda: [row(.078, lambda x, y, k: [tin(x, y, z, .037, .11, C(0, k)) for z in ((0, .112) if (int(x * 50) + k) % 3 else (0,))])], cereal=lambda: row(.15, lambda x, y, k: box(x, y, 0, .147, .055, .285 - (k % 3) * .03, LAB, C(1, k)), dy=.07), crisps=lambda: row(.145, lambda x, y, k: bag(x, y, 0, .15, .24, C(2, k), rot=r_.uniform(-5, 5)), dy=.06, miss=.03), jars=lambda: row(.072, lambda x, y, k: lathe(x, y, 0, [(.03, 0), (.033, .008), (.033, .03), (.0335, .031), (.0335, .095), (.033, .096), (.03, .12), (.03, .121), (.031, .14)], [[AMB, GR, mat('red', (.35, .03, .02), rough=.15)][k % 3], LAB, WHITE if k % 2 else TIN], [0, 0, 0, 1, 0, 0, 2, 2], C(3, k))), bread=lambda: bread(1), clean=lambda: row(.088, lambda x, y, k: bottle(x, y, 0, .04, .27 - (k % 3) * .03, C(6, 6 + k % 2), mat('pl_c%d' % (k % 4), [(.7, .7, .66), (.1, .3, .6), (.7, .5, .1), (.5, .1, .4)][k % 4], rough=.35), [WHITE, mat('capr', (.6, .05, .04), rough=.3)][k % 2], neck=.25, neckr=.4, lo=.1, hi=.65)),
         wine=lambda: row(.082, lambda x, y, k: bottle(x, y, 0, .038, .31, C(4, [0, 1, 2, 7][k % 4]), [GR, GR, CL, BR][k % 4], [mat('capr', (.4, .03, .04), rough=.3), BLACK][k % 2], neck=.42), miss=.03), spirits=lambda: row(.095, lambda x, y, k: bottle(x, y, 0, .043, .30 - (k % 4) * .02, C(4, 3 + k % 4), [CL, AMB, CL, BR][k % 4], [TIN, BLACK][k % 2], neck=.3, lo=.15, hi=.6), face=(1, 3)), beer=beer, pop=lambda: row(.075, lambda x, y, k: bottle(x, y, 0, .035, .235, C(5, k), [mat('cola', (.03, .012, .008), rough=.08), glass('or', (.6, .2, .02)), CL, glass('gn', (.1, .35, .1))][k % 4], [mat('capr', (.6, .05, .04), rough=.3), WHITE][k % 2], neck=.3, lo=.45, hi=.72)), milk=lambda: row(.1, lambda x, y, k: bottle(x, y, 0, .046, .25 if k % 2 else .2, C(3, 5), WHITE, [mat('capb', (.03, .1, .5)), mat('capg', (.03, .35, .1)), mat('capr', (.5, .03, .03))][k % 3], neck=.24, neckr=.45, lo=.15, hi=.55)), sweets=lambda: [row(.05, lambda x, y, k: box(x, y, z, .047, .08, .022 + .02 * (k % 2), LAB, C([2, 5, 1][k % 3], k)), x0=-.6, face=(3, 5), depth=1) for z in (0,)] + [row(.07, lambda x, y, k: bag(x, .09, .05, .072, .11, C(2, k)), depth=1), row(.09, lambda x, y, k: bag(x, .14, .17, .09, .14, C(2, (k + 3) % 8)), depth=1)], phones=phones, vapes=lambda: [row(.05, lambda x, y, k: box(x, y, z, .046, .04, .095, LAB, C(6, 3 + k % 3)), depth=1, face=(3, 6)) for z in (0, .1, .2)])
S2 = dict(spines=spines, covers=lambda: row(.17, lambda x, y, k: box(x, y, 0, .165, .03, .25, LAB, C([7, 1, 4][k % 3], k)), depth=1, gap=.02, face=(1, 2)), tat=tat, toys=lambda: row(.14, lambda x, y, k: [box(x, y, 0, .13, .08, .16, LAB, C(7 if k % 2 else 1, k)), ball(x, y + .04, .16, .045, mat('fr%d' % (k % 8), [(.6, .1, .1), (.1, .3, .6), (.7, .5, .1), (.2, .5, .2)][k % 4], rough=.3))], depth=1, face=(1, 3)), fruit=lambda: fruit(0), veg=lambda: fruit(3), spice=lambda: [row(.052, lambda x, y, k: tin(x, y, z, .024, .1, C(3, [0, 3, 6, 7][k % 4])), depth=1, face=(2, 5)) for z in (0, .115)], sacks=lambda: [bag(-.45 + i * .3, .02, 0, .29, .33, C(1, [7, 3, 7, 5][i]), LAB, .14) for i in range(4)], cakes=cakes, hair=hair, records=crate, clothes=clothes, pots=pots, fags=fags)
def light(loc, e, sx, sy, rot, c=(1, .97, .9)): l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.shape = 'RECTANGLE'; l.size, l.size_y = sx, sy; l.color = c; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = rot; bpy.context.collection.objects.link(o)
light((0, -.75, .95), 11, 1.6, .5, (math.radians(38), 0, 0)); light((0, -1.6, .1), 5, 2, .8, (math.radians(88), 0, 0))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .10, .11, 1)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 1.2; co = bpy.data.objects.new('c', cam); co.location = (0, -3, .171 + .10); co.rotation_euler = (math.radians(90 - 1.9), 0, 0); bpy.context.collection.objects.link(co); sc.camera = co
bk = bpy.data.objects.new('back', None); PM = bpy.data.meshes.new('p'); PM.from_pydata([(-1, .36, -.2), (1, .36, -.2), (1, .36, .6), (-1, .36, .6), (-1, .36, 0), (1, .36, 0), (1, -.02, 0), (-1, -.02, 0)], [], [(0, 1, 2, 3), (7, 6, 5, 4)]); PM.materials.append(mat('shelfb', (.16, .15, .13), rough=.7)); bpy.context.collection.objects.link(bpy.data.objects.new('p', PM))
sc.render.engine = 'CYCLES'; gpu(sc); sc.render.film_transparent = True; [setattr(o, 'visible_camera', False) for o in bpy.data.objects if o.name == 'p']; sc.render.image_settings.color_mode = 'RGBA'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1024, 292; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; half = want and want[0] in ('a', 'b'); ALL = {**S, **S2}
for n, f in ALL.items():
    if want and (half and (n in S) != (want[0] == 'a') or not half and n not in want): continue
    random.seed(sum(map(ord, n)) * 7); f(); sc.render.filepath = OUT + n + '.png'; bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in OBJ]; OBJ.clear(); print('STRIP', n)
