"""Pictures for the adverts: small low-poly scenes, photo textures and the game's own people, rendered to ads_raw/*.png. textures_ads.py prints them on to posters.
blender -b --factory-startup --python render_ads.py -- [scene ...]"""
import bpy, math, os, sys, random
from mathutils import Vector, Euler
H = os.path.dirname(os.path.abspath(__file__)); _s = open(H + '/shop_goods.py', encoding='utf8').read(); exec(_s[:_s.index('LAB = mat(')].replace("OUT = H + '/goods_raw/'", "OUT = H + '/ads_raw/'")); src = lambda n: H + '/src_textures/' + n; LAB = FOIL = None; exec(_s[_s.index('OBJ = []'):_s.index('def tin(')])
WANT = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
sc.render.engine = 'CYCLES'; gpu(sc) if os.environ.get('GPU') else None; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = False
def M(k, rgb=None, tex=None, rough=.6, metal=0., rep=1., emit=0., trans=0.):
    """photo material, box-mapped so nothing needs unwrapping. rep = repeats a metre"""
    if k in MT: return MT[k]
    m = bpy.data.materials.new(k); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Transmission Weight'].default_value = trans
    if tex:
        t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(src(tex), check_existing=True); t.projection = 'BOX'; t.projection_blend = .2; c = n.nodes.new('ShaderNodeTexCoord'); p = n.nodes.new('ShaderNodeMapping'); p.inputs['Scale'].default_value = (rep,) * 3; n.links.new(c.outputs['Object'], p.inputs[0]); n.links.new(p.outputs[0], t.inputs[0])
        x = n.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; x.inputs['B'].default_value = (*(rgb or (1, 1, 1)), 1); n.links.new(t.outputs[0], x.inputs['A']); n.links.new(x.outputs['Result'], b.inputs['Base Color'])
        q = n.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = .35; q.inputs['Distance'].default_value = .02; n.links.new(t.outputs[0], q.inputs['Height']); n.links.new(q.outputs[0], b.inputs['Normal'])
    elif rgb: b.inputs['Base Color'].default_value = (*rgb, 1)
    if emit: b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    MT[k] = m; return m
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def put(o, m, sm=True):
    o.data.materials.clear(); o.data.materials.append(m); [setattr(p, 'use_smooth', sm) for p in o.data.polygons]; return o
def ball(x, y, z, r, m, s=(1, 1, 1), rot=(0, 0, 0), lump=0, seed=0, seg=18, cell=9.):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2 + 1, location=(x, y, z), radius=r); o = bpy.context.object; o.scale = s; o.rotation_euler = rot
    if lump:
        from mathutils import noise as N
        for v in o.data.vertices: v.co *= 1 + lump * N.noise(v.co / r * cell / 5 + Vector((seed * 7.1, seed, 3)))
    return put(o, m)
def cyl(x, y, z, r, h, m, r2=None, rot=(0, 0, 0), n=20, sm=True): bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=h, location=(x, y, z), rotation=rot); return put(bpy.context.object, m, sm)
def cube(x, y, z, w, d, h, m, rot=(0, 0, 0), bev=0., seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=rot); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev: q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = seg
    return put(o, m, bool(bev))
def turn(prof, m, x=0, y=0, z=0, n=28, rot=(0, 0, 0)):
    o = lathe(0, 0, 0, prof, [m], [0] * len(prof), n=n); o.location = (x, y, z); o.rotation_euler = rot; return o
def ring(x, y, z, R, r, m, rot=(0, 0, 0), s=(1, 1, 1)): bpy.ops.mesh.primitive_torus_add(location=(x, y, z), major_radius=R, minor_radius=r, major_segments=20, minor_segments=8, rotation=rot); o = bpy.context.object; o.scale = s; return put(o, m)
def light(x, y, z, p, c=(1, 1, 1), size=.5, to=(0, 0, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = p; l.color = c; l.size = size; o = bpy.data.objects.new('l', l); o.location = (x, y, z); o.rotation_euler = (Vector(to) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o)
def world(c, k=1.): sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.use_nodes = True; b = sc.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = k
def wall(y, m, w=12, h=9, x=0, z=None): return cube(x, y + .05, h / 2 if z is None else z, w, .1, h, m)
def floor(m, w=14, d=14, z=0): return cube(0, 0, z - .05, w, d, .1, m)
def who(name, x=0, y=0, z=0, turn_=0, pose=(), lean=(0, 0)):
    """one of the cast, facing -Y. pose = {bone: (x, y, z) degrees about the world axes of the standing figure}"""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=H + '/../../assets/people/people.glb'); new = [o for o in bpy.data.objects if o not in old]; rig = next(o for o in new if o.name.startswith(name + '_rig')); me = next(o for o in new if o.parent == rig)
    for o in new:
        if o not in (rig, me): bpy.data.objects.remove(o)
    m = me.data.materials[0]; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .8; t = next(q for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'); [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])        # the paint alone, without the game's baked light
    bpy.context.view_layer.update()
    for k, e in dict(pose).items():
        p = rig.pose.bones[k]; R = Euler([math.radians(v) for v in (-e[0], -e[1], e[2])], 'XYZ').to_matrix(); A = (rig.matrix_world @ p.bone.matrix_local).to_3x3().normalized(); p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (A.inverted() @ R @ A).to_quaternion()
    rig.rotation_mode = 'XYZ'; hold = bpy.data.objects.new('hold', None); bpy.context.collection.objects.link(hold); rig.parent = hold; hold.location = (x, y, z); hold.rotation_euler = (math.radians(lean[0]), math.radians(lean[1]), math.radians(turn_)); bpy.context.view_layer.update(); return rig
FACE_ = 0
def shot(name, w, h, cam, to, lens=50, fast=0.):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.sensor_fit = 'VERTICAL' if h > w else 'HORIZONTAL'; o = bpy.data.objects.new('c', c); o.location = cam; o.rotation_euler = (Vector(to) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); sc.camera = o
    if fast: c.dof.use_dof = True; c.dof.focus_distance = (Vector(to) - Vector(cam)).length; c.dof.aperture_fstop = fast
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = f'{OUT}{name}.png'; bpy.ops.render.render(write_still=True); print('AD', name)
WH = lambda: M('china', (.78, .74, .64), rough=.22); STEEL = lambda: M('steel', (.5, .5, .5), 'metal_plate.jpg', .3, 1, 2)
def rain():
    world((.10, .13, .20), .5); g = floor(M('wet', (.30, .32, .38), 'concrete_pavement.jpg', .12, rep=.4)); wall(6, M('br', (.5, .4, .42), 'brick_wall_003.jpg', .9, rep=.35))
    who('mac', 0, 0, 0, FACE_ + 24, dict(armR=(52, 0, -10), foreR=(74, 0, 0), handR=(0, 0, 0), head=(6, 0, 0), armL=(0, 0, 6)))
    U = M('umb', (.50, .05, .04), 'cotton_jersey.jpg', .5, rep=1.5); cx, cy, cz = .21, -.36, 1.98; n = 8; vs = [(cx, cy, cz + .30)]; fs = []
    for j, (r, z) in enumerate(((.28, .25), (.50, .13), (.66, -.06))): vs += [(cx + r * math.cos(math.pi * 2 * i / 32) * (1 if i % 4 == 0 or j < 2 else .955), cy + r * math.sin(math.pi * 2 * i / 32) * (1 if i % 4 == 0 or j < 2 else .955), cz + z - (0 if i % 4 == 0 else -.02 * j)) for i in range(32)]
    fs += [(0, 1 + i, 1 + (i + 1) % 32) for i in range(32)] + [(1 + j * 32 + i, 1 + j * 32 + (i + 1) % 32, 33 + j * 32 + (i + 1) % 32, 33 + j * 32 + i) for j in range(2) for i in range(32)]; me = bpy.data.meshes.new('u'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('u', me); bpy.context.collection.objects.link(o); put(o, U, False); cyl(cx, cy, cz - .22, .012, 1.05, STEEL())
    R = random.Random(3); W = M('drop', (.5, .62, .8), emit=.3)
    for _ in range(420): cyl(R.uniform(-1.8, 1.8), R.uniform(-1.6, 2.5), R.uniform(0, 3.4), .0028, R.uniform(.10, .26), W, rot=(0, .10, 0), n=4)
    light(-2.6, -2.8, 3.6, 330, (1, .72, .42), .8); light(2.8, 1.8, 3, 260, (.5, .66, 1), .8); light(.6, -3.4, 1.6, 60, (1, .92, .8), 1.2); shot('rain', 540, 1010, (.15, -5.2, 1.35), (-.05, 0, 1.34), 52)
def mug(x=0, y=0, z=0, rot=0, tea=True, m=None):
    turn([(.036, 0), (.041, .004), (.042, .05), (.042, .098), (.040, .100), (.038, .098), (.038, .08)], m or WH(), x, y, z); a = math.radians(rot); ring(x + .054 * math.cos(a), y + .054 * math.sin(a), z + .054, .026, .0062, m or WH(), (math.pi / 2, 0, a), (1, 1.15, 1)); cyl(x, y, z + .083, .0385, .002, M('tea', (.32, .13, .035), rough=.08))
def steam(x, y, z, k=1.): pass                              # painted on afterwards by textures_ads.py: solid shapes never look like steam
def cafe(): world((.5, .42, .34), .35); floor(M('lam', (.78, .62, .42), 'wood_table.jpg', .35, rep=2.6), 3, 3); wall(.62, M('til', (.86, .82, .70), 'long_white_tiles.jpg', .3, rep=3.2), 4, 2.4)
def tea():
    cafe(); mug(0, 0, 0, -30); steam(0, 0, .09); cyl(.012, -.105, .003, .034, .006, M('bis', (.80, .50, .20), 'sandstone_blocks_08.jpg', .9, rep=22)); cyl(.045, -.115, .010, .034, .006, MT['bis'], rot=(.16, -.10, 0)); cyl(-.10, .06, .055, .023, .11, M('sug', (.8, .8, .78), rough=.2)); cyl(-.10, .06, .118, .024, .018, STEEL())
    cyl(.115, .09, .07, .026, .14, M('red_s', (.62, .03, .02), rough=.3)); cyl(.115, .09, .165, .026, .05, MT['red_s'], .006); light(-.6, -.7, .9, 9, (1, .80, .55), .25, (0, 0, .05)); light(.7, .2, .6, 5, (.7, .8, 1), .2, (0, 0, .05)); shot('tea', 540, 1010, (.05, -.60, .30), (.0, 0, .085), 62, 3.5); shot('tea_t', 1024, 256, (.13, -.66, .20), (.13, 0, .072), 44, 3.5); shot('tea_w', 1024, 512, (-.16, -.50, .20), (-.075, 0, .072), 44, 3.5)
def suits():
    world((.12, .14, .18), .6); floor(M('con', (.5, .5, .52), 'concrete_pavement_02.jpg', .5, rep=.5)); wall(3.4, M('con2', (.42, .44, .50), 'concrete_wall_004.jpg', .9, rep=.3))
    who('suit_b', -.30, .1, 0, FACE_ - 14, dict(armL=(-6, 0, -6), armR=(6, 0, 6), head=(-4, 0, -6))); who('suit_d', .32, -.1, 0, FACE_ + 20, dict(armL=(10, 0, -8), foreL=(38, 0, 0), head=(-2, 0, 8)))
    light(-2.4, -2.2, 2.9, 260, (1, .86, .68), .7, (0, 0, 1.3)); light(2.6, 1.4, 2.6, 260, (.45, .62, 1), .7, (0, 0, 1.3)); light(.3, -3.5, 1.5, 34, (1, .95, .9), 1.2, (0, 0, 1.3)); shot('suits', 540, 1010, (0, -4.3, 1.05), (0, 0, 1.12), 56); shot('suits_w', 1024, 512, (-.42, -2.3, 1.52), (-.42, 0, 1.42), 46)
def queue():
    world((.6, .62, .66), .55); floor(M('pv', (.62, .60, .58), 'concrete_pavement.jpg', .7, rep=.45), 30, 30); wall(2.2, M('br2', (.95, .82, .72), 'brick_wall_09.jpg', .9, rep=.35), 30)
    for i, n in enumerate(('mac', 'suit_a', 'parka', 'skirt', 'river', 'check', 'boots', 'puffer', 'velour')): who(n, -2.6 + i * .66, (i % 2) * .10, 0, FACE_ - 74 + (i * 37) % 24, dict(head=(8 if i % 3 else -4, 0, (i * 23) % 30 - 6), armL=(8, 0, -4), armR=(-6, 0, 4), foreR=(70 if i % 4 == 2 else 8, 0, 0)))
    light(-3, -5, 5, 900, (1, .90, .76), 1.5); light(5, -3, 4, 300, (.7, .8, 1), 1.5); shot('queue', 1024, 512, (-.9, -4.6, 1.5), (.0, 0, 1.02), 38); shot('queue_s', 700, 700, (-2.6, -3.4, 1.62), (-.9, 0, 1.12), 40)
def sofa():
    world((.5, .42, .34), .4); floor(M('cpt', (.36, .16, .10), 'Fabric030_Color.jpg', .95, rep=1.2)); wall(1.0, M('wp', (.88, .70, .40), 'decrepit_wallpaper.jpg', .9, rep=.6), 10, 5); L = M('lth', (1.35, .52, .20), 'brown_leather.jpg', .34, rep=1.4)
    cube(0, 0, .30, 2.1, .86, .26, L, bev=.06); cube(0, .36, .66, 2.1, .24, .62, L, (-.14, 0, 0), .09); [cube(s * 1.08, -.02, .42, .24, .92, .52, L, bev=.10) for s in (-1, 1)]; [cube(s * .48, -.06, .49, .94, .74, .19, L, (0, 0, s * .01), .07) for s in (-1, 1)]; [cyl(sx * .95, sy * .34, .08, .03, .16, M('leg', (.09, .05, .03))) for sx in (-1, 1) for sy in (-1, 1)]
    cube(.66, .10, .74, .42, .15, .40, M('cus', (.10, .30, .30), 'denim_fabric.jpg', .95, rep=2.2), (-.32, .12, .1), .07); cyl(1.62, .3, .75, .014, 1.5, STEEL()); cyl(1.62, .3, 1.55, .23, .30, M('shd', (1, .70, .34), emit=1.6), .13); who('velour', -.42, -.02, -.235, FACE_ + 8, dict(thighL=(86, 0, 4), thighR=(84, 0, -8), shinL=(-84, 0, 0), shinR=(-80, 0, 0), spine=(-14, 0, 0), head=(-18, 0, 12), armL=(18, 0, -26), armR=(22, 0, 22), foreR=(30, 0, 0)))
    light(-2.2, -2.6, 2.6, 120, (1, .82, .60), .8, (0, 0, .5)); light(1.6, .0, 1.5, 16, (1, .66, .32), .2, (.4, 0, .4)); shot('sofa', 1024, 512, (-.2, -4.0, 1.25), (.10, 0, .66), 46); shot('sofa_t', 1024, 256, (1.35, -6.2, 1.15), (1.35, 0, .82), 36)
def fizz():
    world((.30, .02, .02), 1.); ICE = M('ice', (.85, .93, 1), rough=.06, trans=.85); R = random.Random(4); floor(M('rfl', (.34, .012, .01), rough=.16), 6, 6); wall(.9, M('rwl', (.70, .03, .02), rough=.8), 6, 4); red = M('can', (.60, .015, .012), rough=.24, metal=.35); W = M('canw', (.86, .84, .78), rough=.3)
    for x, y, r in ((0, 0, 0), (.115, .10, .3), (-.12, .09, -.2)):
        turn([(.026, 0), (.031, .006), (.033, .014), (.033, .112), (.027, .124), (.0275, .126), (.026, .125)], red, x, y, 0, 36); cyl(x, y, .1245, .026, .001, STEEL()); ring(x, y, .1255, .0265, .0012, STEEL())
        for k in range(90): a = -math.pi / 2 + (k / 89 - .5) * 3.1; z = .055 + .018 * math.sin(k / 89 * 7 + r * 3); ball(x + .0325 * math.cos(a), y + .0325 * math.sin(a), z, .0062, W, (.24, .5, 1.6), (0, 0, a), seg=8)
        for k in range(70): a = R.uniform(-math.pi, 0); s = R.uniform(.0006, .0019); ball(x + .0333 * math.cos(a), y + .0333 * math.sin(a), R.uniform(.012, .112), s, M('dew', (.95, .95, 1), rough=.04, trans=.6), (.6, .6, 1.2), seg=8)
    for _ in range(26): cube(R.uniform(-.24, .24), R.uniform(-.10, .06), .013, .026, .026, .026, ICE, (R.random() * 3, R.random() * 3, R.random() * 3), .004)
    light(-.4, -.5, .5, 5, (1, .95, .9), .2, (0, 0, .06)); light(.5, .1, .35, 4, (1, .8, .7), .15, (0, 0, .06)); light(0, .5, .5, 6, (1, .3, .2), .3, (0, .9, .2)); shot('fizz', 1024, 512, (.03, -.42, .10), (-.07, 0, .064), 46, 5); shot('fizz_p', 540, 1010, (.02, -.46, .11), (0, 0, .085), 62, 5)
def phone():
    world((.9, .45, .05), .7); floor(M('org', (.90, .36, .02), rough=.35), 4, 4); wall(.7, M('org2', (.95, .42, .03), rough=.9), 4, 3); B = M('ph', (.05, .07, .16), 'Plastic006_Color.jpg', .35, rep=9); K = M('key', (.70, .72, .74), rough=.35); o = bpy.data.objects.new('hub', None); bpy.context.collection.objects.link(o); had = set(bpy.data.objects)
    cube(0, 0, .058, .048, .020, .116, B, bev=.010, seg=4); cyl(.016, .002, .124, .0042, .020, B); cube(0, -.0098, .083, .036, .002, .034, M('bz', (.02, .02, .025), rough=.2), bev=.002); cube(0, -.0112, .083, .029, .001, .024, M('lcd', (.42, .85, .18), emit=.9)); cube(0, -.0105, .110, .012, .001, .002, M('ear', (.01, .01, .01)))
    for j in range(4): [cube((i - 1) * .0145, -.0102, .050 - j * .0098, .0112, .003, .0062, K, (0, (i - 1) * .10, 0), .0018) for i in range(3)]
    cube(0, -.0102, .0605, .016, .003, .005, K, bev=.0018); [cube((-.010 + i * .0062), -.0119, .0905 - j * .0052, .0042 if (i + j) % 4 else .0024, .0002, .0016, M('px', (.03, .09, .02))) for i in range(4) for j in range(3)]
    for q in set(bpy.data.objects) - had: q.parent = o
    o.rotation_euler = (-.16, .10, -.30); light(-.4, -.5, .5, 5, (1, .95, .85), .25, (0, 0, .06)); light(.5, -.1, .3, 3, (1, .8, .5), .15, (0, 0, .06)); shot('phone', 1024, 512, (.0, -.36, .085), (.052, 0, .058), 44); shot('phone_p', 540, 1010, (0, -.42, .09), (0, 0, .078), 62)
def chicken():
    world((.30, .05, .02), .7); cube(0, 0, -.01, 2, 1.2, .02, M('tray', (.44, .03, .02), 'Plastic006_Color.jpg', .3, rep=4)); wall(.55, M('tl2', (.80, .16, .10), 'long_white_tiles.jpg', .3, rep=3.4), 4, 2.4); C = M('bat', (1.25, .62, .20), 'concrete_debris.jpg', .55, rep=9); BN = M('bone', (.85, .76, .60), rough=.6); R = random.Random(5); P = M('box', (.88, .84, .74), 'Cardboard004_Color.jpg', .8, rep=5); RED = M('boxr', (.60, .03, .02), rough=.6)
    cyl(-.02, .06, .062, .052, .124, P, .070, n=30); [cube(-.02 + .064 * math.cos(a), .06 + .064 * math.sin(a), .064, .003, .010, .120, RED, (0, .145, a)) for a in [i * math.pi / 9 for i in range(18)]]
    for i, (x, y, z, a, b) in enumerate(((-.05, .02, .150, .4, .5), (.02, .03, .155, -.5, -.4), (-.02, .08, .172, .2, .1), (-.16, -.02, .030, 1.5, .4), (.10, -.06, .030, 1.4, -.5), (-.04, -.09, .030, 1.5, 1.1))): q = Euler((a, 0, b)).to_matrix(); ball(x, y, z, .036, C, (1, 1, 1.25), (a, 0, b), .20, i, 40, 13); e = q @ Vector((0, 0, -.052)); cyl(x + e.x, y + e.y, z + e.z, .0075, .05, BN, rot=(a, 0, b)); e = q @ Vector((0, 0, -.078)); ball(x + e.x, y + e.y, z + e.z, .0105, BN, (1.3, 1, .8), (a, 0, b), seg=10)
    F_ = M('fry', (1.3, .86, .30), 'sandstone_blocks_08.jpg', .6, rep=14); cube(.17, .05, .036, .075, .045, .072, RED, (0, 0, -.2), .004)
    for i in range(34): cube(.17 + R.uniform(-.032, .032), .05 + R.uniform(-.016, .016), .078 + R.uniform(-.01, .02), .0085, .0085, R.uniform(.05, .085), F_, (R.uniform(-.24, .24), R.uniform(-.26, .26), R.random()))
    for i in range(9): cube(.17 + R.uniform(-.07, .06), -.05 + R.uniform(-.05, .03), .005, .0085, .06, .0085, F_, (0, 0, R.uniform(-1.6, 1.6)))
    light(-.6, -.7, .8, 11, (1, .84, .60), .22, (0, 0, .08)); light(.7, .1, .5, 6, (1, .7, .4), .2, (0, 0, .08)); light(0, -.9, .2, 2, (1, .95, .9), .3, (0, 0, .08)); shot('chicken', 1024, 512, (.02, -.62, .25), (-.085, 0, .083), 45); shot('chicken_p', 540, 1010, (.02, -.72, .30), (.01, 0, .115), 58)
def pigeon():
    world((.02, .02, .04), 1.); floor(M('stg', (.5, .32, .18), 'brown_planks_03.jpg', .35, rep=.9), 6, 6); G = M('pg', (.30, .33, .40), 'cotton_jersey.jpg', .7, rep=8); D = M('pd', (.09, .10, .13), 'cotton_jersey.jpg', .6, rep=8); N_ = M('pn', (.05, .22, .15), rough=.22, metal=.6); V = M('pv2', (.28, .08, .26), rough=.24, metal=.6); FT = M('pf', (.60, .16, .12), rough=.6); CUR = M('cur', (.44, .02, .025), 'cotton_jersey.jpg', .8, rep=.8)
    for i in range(46): x = -1.5 + i * .067; cyl(x, .62 + .05 * math.sin(i * 1.7), 1.0, .05, 2.6, CUR, n=10) if abs(x) > .30 or 1 else None
    z = .20; ball(0, 0, z, .085, G, (.86, 1.42, .92), (.34, 0, 0), seg=26); ball(0, -.075, z + .055, .055, V, (1, .95, 1.15), (.5, 0, 0)); ball(0, -.098, z + .105, .036, N_, (1, 1, 1.35)); ball(0, -.110, z + .158, .032, G, (.92, 1.08, 1)); cyl(0, -.150, z + .152, .008, .030, D, .002, (math.pi / 2 + .2, 0, 0), 8); ball(0, -.140, z + .162, .008, WH(), (1.2, 1, .7), seg=10)
    for s in (-1, 1): ball(s * .0245, -.124, z + .164, .0058, M('eyr', (.85, .28, .03), rough=.2), seg=12); ball(s * .0278, -.126, z + .164, .0034, M('eyb', (.01, .01, .01), rough=.1), seg=10); ball(s * .070, .03, z + .012, .072, G, (.32, 1.55, .72), (.30, 0, s * .06), seg=20); [cube(s * .094, .045 + k * .035, z - .002 - k * .012, .004, .014, .062, D, (.5, 0, 0)) for k in (0, 1)]; cyl(s * .030, -.005, .07, .0055, .14, FT, n=8); [cyl(s * .030 + math.sin(a) * .020, -.005 - math.cos(a) * .020, .005, .0045, .046, FT, .002, (math.pi / 2, 0, a), 6) for a in (-.6, 0, .6, math.pi)]
    cube(0, .155, z - .052, .060, .12, .012, D, (-.30, 0, 0), .004); cyl(0, -.112, z + .196, .030, .004, M('hat', (.012, .012, .014), 'cotton_jersey.jpg', .5, rep=8)); cyl(0, -.112, z + .220, .020, .046, MT['hat']); cyl(0, -.112, z + .203, .0207, .008, M('hatb', (.55, .03, .03)))
    light(-.5, -1.0, 1.6, 26, (1, .90, .66), .10, (0, 0, .2)); light(.9, -.1, .9, 7, (.55, .6, 1), .2, (0, 0, .2)); light(0, -.9, .1, 1.6, (1, .8, .6), .3, (0, 0, .25)); shot('pigeon', 540, 1010, (.30, -1.35, .30), (0, 0, .27), 66); shot('pigeon_s', 700, 700, (.34, -1.1, .28), (0, 0, .22), 62); shot('pigeon_w', 1024, 512, (.36, -1.05, .26), (-.12, 0, .215), 50)
def beach():
    world((.36, .62, .92), 1.1); S = M('sand', (1.0, .80, .50), 'concrete_debris.jpg', .95, rep=.7); cube(0, -2, -.05, 30, 9, .1, S); cube(0, 30, -.09, 160, 60, .1, M('sea', (.03, .34, .42), 'corrugated_iron.jpg', .1, rep=.4)); ST = M('cv', (2.6, .50, .26), 'denim_fabric.jpg', .9, rep=2); WD = M('wd', (1.1, .8, .5), 'brown_planks_03.jpg', .6, rep=2)
    for s in (-1, 1): cube(s * .30, .10, .48, .035, .035, 1.24, WD, (-.78, 0, 0)); cube(s * .27, .10, .36, .035, .035, .98, WD, (.86, 0, 0))
    for i in range(6): cube((i - 2.5) * .09, .12, .50, .088, .012, 1.12, (ST, WH())[i % 2], (-.74, 0, 0))
    cyl(1.0, .5, 1.1, .018, 2.3, WH()); o = turn([(1.0, 0), (.62, .22), (.02, .36)], ST, 1.0, .5, 2.05, 10, (.12, .10, 0)); [setattr(p, 'use_smooth', False) for p in o.data.polygons]
    for i in range(10): ball(-9 + i * 4.1, 95, 13 + (i * 7) % 5, 2.6, M('cl', (1, 1, 1), emit=.5), (2.2, .5, .6), lump=.3, seed=i)
    cyl(.52, -.30, .13, .035, .26, M('jar', (.95, .42, .06), rough=.1, trans=.4), .045); cyl(.53, -.30, .29, .004, .14, M('straw', (.8, .05, .05)), rot=(0, .3, 0)); light(-5, -4, 7, 2600, (1, .90, .70), .5); shot('beach', 1024, 512, (-1.5, -3.6, 1.15), (.10, 0, .84), 36); shot('beach_p', 540, 1010, (-.7, -4.6, 1.2), (.25, 0, 1.05), 44)
def bed():
    world((.05, .07, .16), 1.); floor(M('cp2', (.16, .18, .26), 'Fabric030_Color.jpg', .95, rep=1.)); wall(1.35, M('nw', (.20, .24, .40), 'worn_mossy_plasterwall.jpg', .95, rep=.4), 9, 4); SH = M('sht', (.74, .76, .82), 'cotton_jersey.jpg', .9, rep=2); DV = M('duv', (.34, .10, .12), 'denim_fabric.jpg', .95, rep=1.2); cube(0, 0, .22, 2.3, 1.5, .22, M('dv', (.24, .20, .18), 'Fabric030_Color.jpg', .9, rep=1.4), bev=.03); cube(0, 0, .43, 2.26, 1.46, .22, SH, bev=.07); cube(-.92, 0, .60, .42, .86, .15, SH, (0, -.10, 0), .07)
    who('navy', -1.02, .0, .60, 0, dict(armL=(20, 0, -30), foreL=(110, 0, 0), head=(0, 0, 0)), (0, 0)); r = bpy.data.objects[[o.name for o in bpy.data.objects if o.name.startswith('hold')][-1]]; r.location = (.82, .0, .62); r.rotation_euler = (math.radians(-90), 0, math.radians(90)); bpy.context.view_layer.update()
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=44, size=1, location=(.46, 0, .72)); o = bpy.context.object; o.scale = (1.75, 1.75, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    from mathutils import noise as N
    for v in o.data.vertices: x, y = v.co.x, v.co.y; e = max(0, abs(y) - .66); v.co.z = .14 * math.exp(-(y / .27) ** 2) + .05 * N.noise(Vector((x * 3.4, y * 3.4, 1))) + .022 * N.noise(Vector((x * 9, y * 8, 2))) - e * 2.2 - max(0, x - .72) * 1.6
    put(o, DV); cyl(-1.45, .85, .30, .16, .60, M('bt', (.4, .26, .16), 'brown_planks_03.jpg', .6, rep=2)); cyl(-1.45, .85, .86, .15, .20, M('lsh', (1, .62, .28), emit=2.2), .10); cyl(-1.45, .85, .68, .03, .18, WH()); light(-1.3, .3, 1.5, 34, (1, .70, .40), .2, (-.7, 0, .6)); light(-1.6, -2.4, 2.4, 110, (1, .78, .56), .8, (-.6, 0, .6)); light(2.4, -2.4, 2.6, 230, (.46, .58, 1), .8, (0, 0, .5)); shot('bed', 1024, 512, (-.5, -3.1, 1.75), (-.28, 0, .62), 40); shot('bed_s', 700, 700, (-.9, -2.4, 1.6), (-.62, 0, .64), 44)
def bass():
    world((.05, .01, .10), 1.); floor(M('flr', (.14, .14, .18), 'concrete_floor_worn_001.jpg', .2, rep=.6)); wall(1.6, M('bw', (.26, .18, .30), 'brick_wall_07.jpg', .9, rep=.5), 9, 5); CB = M('cab', (.05, .05, .055), 'plywood.jpg', .6, rep=1.); CO = M('cone', (.10, .10, .11), 'Fabric030_Color.jpg', .7, rep=3); RM = M('rim', (.30, .30, .32), 'metal_plate.jpg', .3, 1, 3)
    for c in range(3):
        for r in range(3):
            x, z = (c - 1) * .80, .38 + r * .76; cube(x, .2, z, .78, .6, .74, CB, bev=.015)
            if r < 2: turn([(.31, 0), (.31, .02), (.28, .024), (.26, .01), (.12, -.10), (.10, -.10), (.06, -.07), (.001, -.06)], CO, x, -.10, z, 30, (math.pi / 2, 0, 0)); ring(x, -.115, z, .30, .014, RM, (math.pi / 2, 0, 0))
            else: [turn([(.14, 0), (.13, .012), (.05, -.05), (.001, -.04)], CO, x + s * .19, -.10, z, 24, (math.pi / 2, 0, 0)) and ring(x + s * .19, -.11, z, .14, .009, RM, (math.pi / 2, 0, 0)) for s in (-1, 1)]
    who('halter', -.62, -1.0, 0, FACE_ + 150, dict(armR=(150, 0, 20), foreR=(20, 0, 0), armL=(24, 0, -18), foreL=(60, 0, 0), head=(-12, 0, 0))); who('bomber', .10, -1.15, 0, FACE_ - 164, dict(armL=(160, 0, -14), foreL=(16, 0, 0), armR=(150, 0, 18), head=(-14, 0, 0))); who('silver', .74, -.9, 0, FACE_ + 172, dict(armL=(120, 0, -24), foreL=(40, 0, 0), head=(-8, 0, 8)))
    light(-2, -1.6, 3, 190, (1, .10, .32), .4, (0, 0, 1)); light(2, -1.6, 3, 210, (.12, .34, 1), .4, (0, 0, 1)); light(0, -.2, 3.2, 90, (1, .72, .3), .3, (0, 0, .8)); shot('bass', 700, 700, (0, -4.6, 1.5), (0, 0, 1.22), 48); shot('bass_p', 540, 1010, (0, -5.4, 1.4), (0, 0, 1.32), 50); shot('bass_w', 1024, 512, (.2, -4.2, 1.4), (-.45, 0, 1.18), 40)
def sugar():
    world((.02, .02, .03), 1.); floor(M('st2', (.34, .20, .12), 'brown_planks_03.jpg', .3, rep=3), 3, 3); wall(.5, M('cur2', (.20, .02, .10), 'cotton_jersey.jpg', .9, rep=1.6), 4, 2); mug(.0, .06, 0, 35, m=M('mugp', (.66, .08, .22), rough=.25)); steam(0, .06, .09); C = M('cube', (.86, .84, .80), 'concrete_debris.jpg', .8, rep=30); [cube(x, y, .0135, .026, .026, .026, C, (0, 0, a), .003) for x, y, a in ((-.052, -.03, .4), (.046, -.045, -.3))]
    for x, y in ((-.052, -.03), (.046, -.045)): [cyl(x + s * .008, y, .046, .0014, .040, STEEL(), rot=(0, s * -.5, 0), n=6) for s in (-1, 1)]; cyl(x, y, .034, .010, .003, M('hat2', (.02, .02, .02))); cyl(x, y, .042, .0065, .015, MT['hat2'])
    light(-.3, -.45, .7, 5, (1, .88, .62), .05, (0, 0, .03)); light(.4, .0, .4, 2.4, (1, .2, .6), .1, (0, 0, .05)); shot('sugar', 700, 700, (.02, -.42, .14), (0, 0, .058), 50)
ALL = dict(rain=rain, tea=tea, suits=suits, queue=queue, sofa=sofa, fizz=fizz, phone=phone, chicken=chicken, pigeon=pigeon, beach=beach, bed=bed, bass=bass, sugar=sugar)
for k in WANT or ALL:
    try: clear(); random.seed(1); ALL[k]()
    except Exception as e: import traceback; print('BAD', k, e); traceback.print_exc()
