"""Models two railway-arch units (a car workshop and a small brewery) and takes their picture from the street, for the city's viaduct sheets (textures_arch.py).
Run: blender -b --factory-startup --python render_arch.py -- motors | brewery"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bl, math, random
from bl import *
kind = sys.argv[sys.argv.index('--') + 1]; T = lambda n: mat(n, n); R, Hs, D = 3.3, 4.0, 10.; HERE = os.path.dirname(os.path.abspath(__file__))
bl.reset(); sc = bpy.context.scene; brick, conc, wood, grey, steel, card = T('brick_alley'), T('wall_grey'), T('counter_wood') if os.path.exists(HERE + '/tex/counter_wood.png') else T('stock'), T('shutter_grey'), T('door_steel'), T('stock')
def plain(n, c, rough=.6, metal=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m
def tank(x, y, r, z0, z1, m, cone=.35, n=16):
    v, f = [], []; P = [(r * .25, z0 - cone), (r, z0), (r, z1), (r * .55, z1 + r * .3), (0.02, z1 + r * .36)]
    for a, z in P: v += [(x + a * math.cos(i * math.tau / n), y + a * math.sin(i * math.tau / n), z) for i in range(n)]
    for k in range(len(P) - 1): f += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    me = bpy.data.meshes.new('t'); me.from_pydata(v, [], f); me.materials.append(m); bpy.context.collection.objects.link(bpy.data.objects.new('t', me))
def rod(x0, y0, z0, x1, y1, z1, t, m):
    me = bpy.data.meshes.new('b'); v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; me.from_pydata(v, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(m); bpy.context.collection.objects.link(bpy.data.objects.new('b', me))
def torus(x, y, z, r, t, m): bpy.ops.mesh.primitive_torus_add(location=(x, y, z), major_radius=r, minor_radius=t, major_segments=18, minor_segments=8); bpy.context.object.data.materials.append(m)
def wash(n, src, c, k):
    """a photo texture under a coat of paint"""
    m = T(src).copy(); m.name = n; t = m.node_tree; b = t.nodes['Principled BSDF']; i = t.nodes['Image Texture']; x = t.nodes.new('ShaderNodeMixRGB'); x.inputs[0].default_value = k; x.inputs[2].default_value = (*c, 1); t.links.new(i.outputs[0], x.inputs[1]); t.links.new(x.outputs[0], b.inputs['Base Color']); return m
conc = wash('white_brick', 'brick_alley', (.62, .60, .54), .72)
m = Mesh('vault'); N = 14; A = [(R, 0.), *[(R * math.cos(math.pi * i / N), Hs + R * math.sin(math.pi * i / N)) for i in range(N + 1)], (-R, 0.)]; s = 0
for (x0, z0), (x1, z1) in zip(A, A[1:]):
    l = math.hypot(x1 - x0, z1 - z0); m.quad(conc if kind == 'brewery' else brick, (x0, 0, z0), (x0, D, z0), (x1, D, z1), (x1, 0, z1), (0, s / 4.2, D / 4.2, (s + l) / 4.2)); s += l
m.quad(brick, (-R, D, 0), (R, D, 0), (R, D, Hs + R), (-R, D, Hs + R), (0, 0, 2 * R / 4.2, (Hs + R) / 4.2)); m.quad(T('road_hs'), (-R, 0, 0), (R, 0, 0), (R, D, 0), (-R, D, 0), (0, 0, 1.3, 2)); m.build()
black, red, blu, inox, alu, yel, tyre, ply, white, cop = plain('blk', (.012, .012, .014), .8), plain('red', (.36, .03, .025), .4), plain('blu', (.03, .09, .22), .4), plain('inox', (.62, .63, .64), .26, 1.), plain('alu', (.40, .41, .42), .5, .6), plain('yel', (.62, .40, .04), .5), plain('tyre', (.018, .018, .02), .9), plain('ply', (.36, .23, .11), .7), plain('white', (.6, .58, .52), .7), plain('cop', (.55, .22, .09), .3, 1.)
r = random.Random(5); L = []
if kind == 'motors':
    bpy.ops.import_scene.gltf(filepath=HERE + '/../../assets/vehicles/vehicles.glb'); ob = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
    for n, o in list(ob.items()):
        if n.split('.')[0] in ('bus', 'cab', 'hatch', 'moped', 'saloon00', 'saloon80', 'saloon80b', 'train_cab', 'train_mid') or n.startswith('wheel'): o.hide_render = n not in ('saloon80', 'hatch')
    def park(o, x, y, z, a, col, wh):
        for i, q in enumerate(o.data.materials):
            t = q.node_tree; b = t.nodes['Principled BSDF']; im = next((n for n in t.nodes if n.type == 'TEX_IMAGE'), None); print('CAR', o.name, q.name, im and im.image.name, [n.type for n in t.nodes], [round(v, 1) for v in o.bound_box[0]], [round(v, 1) for v in o.bound_box[6]])
            if im: g = t.nodes.new('ShaderNodeMixRGB'); g.blend_type = 'ADD'; g.inputs[0].default_value = 1; g.inputs[2].default_value = (*col, 1); t.links.new(im.outputs[0], g.inputs[1]); t.links.new(g.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .45
        c_, s_ = math.cos(a), math.sin(a)
        for u in (-.72, .72):
            for v in wh: bpy.ops.mesh.primitive_cylinder_add(radius=.31, depth=.2, vertices=16, location=(x + u * c_ - v * s_, y + u * s_ + v * c_, z + .31), rotation=(0, math.pi / 2, a)); bpy.context.object.data.materials.append(tyre); bpy.ops.mesh.primitive_cylinder_add(radius=.19, depth=.22, vertices=12, location=(x + u * c_ - v * s_, y + u * s_ + v * c_, z + .31), rotation=(0, math.pi / 2, a)); bpy.context.object.data.materials.append(alu)
        o.parent = None; o.rotation_mode = 'XYZ'; o.location = (x, y, z); o.rotation_euler = (0, 0, a); o.scale = (1, 1, 1)
    park(ob['saloon80'], -1.15, 5.4, 1.62, math.radians(0), (.26, .02, .02), (-1.3, 1.3)); park(ob['hatch'], 1.75, 6.2, .02, math.radians(8), (.02, .10, .24), (-1.2, 1.2))
    for x in (-2.55, .25): rod(x - .13, 5.2, 0, x + .13, 5.55, 3.4, 0, blu); rod(x - .3, 4.9, 0, x + .3, 5.8, .06, 0, blu); rod(min(x, x + (.7 if x < 0 else -.7)), 5.3, 1.36, max(x, x + (.7 if x < 0 else -.7)), 5.42, 1.46, 0, yel)
    for i in range(5): torus(2.75, 2.2, .12 + i * .21, .24, .095, tyre)
    for i in range(3): torus(2.3, 2.9, .12 + i * .21, .24, .095, tyre)
    rod(-3.2, 1.6, 0, -2.6, 3.6, .9, 0, red); [rod(-2.6, 1.7, .1 + k * .2, -2.58, 3.5, .12 + k * .2, 0, alu) for k in range(4)]; rod(-3.2, 1.5, .9, -2.5, 3.7, .95, 0, ply)
    for i in range(9): z = .96; h = r.uniform(.1, .32); y = 1.7 + i * .2; rod(-3.05, y, z, -2.85, y + .13, z + h, 0, r.choice((red, blu, yel, alu, black)))
    rod(-3.24, D - 2.6, 1.0, -3.2, D - .6, 2.4, 0, ply)
    for k in range(3): rod(-1.6, D - .5, 1.2 + k * .6, 3.0, D - .1, 1.24 + k * .6, 0, alu); [rod(-1.5 + i * .3, D - .45, 1.24 + k * .6, -1.5 + i * .3 + r.uniform(.14, .26), D - .15, 1.24 + k * .6 + r.uniform(.15, .42), 0, r.choice((red, blu, yel, ply, white, black, black))) for i in range(15)]
    lit = (.93, .97, 1.)
else:
    for i, (x, y, q) in enumerate(((-2.2, 7.9, .72), (-.55, 8.1, .72), (1.1, 8.1, .72), (2.5, 7.6, .62), (2.45, 5.6, .62))): tank(x, y, q, 1.0, 3.3 - (i > 2) * .5, inox if i != 2 else cop); [rod(x + a * q * .75 - .04, y + b * q * .6 - .04, 0, x + a * q * .75 + .04, y + b * q * .6 + .04, 1.05, 0, alu) for a in (-1, 1) for b in (-1, 1)]; rod(x - .05, y - q - .03, 1.5, x + .05, y - q + .02, 1.62, 0, black)
    rod(-2.6, 7.2, 3.55, 2.9, 7.28, 3.63, 0, inox); rod(-2.6, 6.9, 3.8, 2.9, 6.96, 3.86, 0, cop)
    for i in range(3):
        for k in range(2 + (i < 2)): bpy.ops.mesh.primitive_cylinder_add(radius=.21, depth=.56, vertices=14, location=(-2.85 + i * .0, 3.2 + i * .5, .29 + k * .58)); bpy.context.object.data.materials.append(alu)
    rod(-1.6, 3.3, 0, 1.5, 3.9, 1.05, 0, ply); rod(-1.7, 3.2, 1.05, 1.6, 4., 1.12, 0, white)
    for i in range(6): rod(-1.1 + i * .38, 3.5, 1.12, -1.05 + i * .38, 3.55, 1.42, 0, black)
    for x, y in ((-1.9, 1.5), (.3, 1.3), (2.1, 1.9)):
        rod(x - .75, y - .32, .72, x + .75, y + .32, .78, 0, ply); [rod(x + a - .04, y - .3, 0, x + a + .04, y + .3, .72, 0, black) for a in (-.6, .6)]; rod(x - .75, y - .72, .42, x + .75, y - .5, .47, 0, ply); rod(x - .75, y + .5, .42, x + .75, y + .72, .47, 0, ply); [rod(x + a, y, .78, x + a + .08, y + .08, .93, 0, yel) for a in (-.4, .1, .45)]
    lit = (1., .80, .52)
for y in (2., 5., 8.): l = bpy.data.lights.new('in', 'AREA'); l.energy = 150; l.color = lit; l.shape = 'RECTANGLE'; l.size, l.size_y = 1.6, .4; o = bpy.data.objects.new('in', l); o.location = (0, y, 5.4); bpy.context.collection.objects.link(o); q = plain('tube%g' % y, lit); q.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*lit, 1); q.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 5; rod(-.9, y - .06, 5.45, .9, y + .06, 5.53, 0, q)
d = 10.; c = bpy.data.cameras.new('c'); c.sensor_width = 36; c.sensor_fit = 'HORIZONTAL'; c.lens = 36 * d / (2 * R); co = bpy.data.objects.new('c', c); co.location = (0, -d, 1.65); co.rotation_euler = (math.radians(90), 0, 0); c.shift_y = ((Hs + R) / 2 - 1.65) / (2 * R); bpy.context.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 660, 730; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = False; sc.render.filepath = HERE + '/shop_raw/arch_' + kind + '.png'
if sc.world is None: sc.world = bpy.data.worlds.new('w')
sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.03, .03, .035, 1); bpy.ops.render.render(write_still=True); print('ARCH', kind)
