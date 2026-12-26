"""Lights each shop and takes its picture square on, for the city's shopfront sheets. Glow (alpha 0) = the lit room behind the glass; the sign is half lit; the front takes the street's own light.
Run: blender -b --factory-startup --python render_shops.py -- grocer dots ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bl, shopkit, groundkit, math
A = sys.argv[sys.argv.index('--') + 1:]; W = 6.2; Hh = 3.42; OUT = shopkit.HERE + '/shop_raw/'; os.makedirs(OUT, exist_ok=True)
def gpu(sc):
    if not os.environ.get("GPU"): return                                  # the graphics card sometimes drops textures without saying so, so the processor is the default
    """use the graphics card when Blender can, else the processor"""
    try:
        p = bpy.context.preferences.addons['cycles'].preferences
        for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
            try: p.compute_device_type = t
            except TypeError: continue
            p.get_devices(); d = [q for q in p.devices if q.type == t]
            if d: [setattr(q, 'use', q.type == t) for q in p.devices]; sc.cycles.device = 'GPU'; print('GPU', t, d[0].name); return
    except Exception as e: print('no gpu', e)
def go(kind):
    bl.reset(); bl._m.clear(); sc = bpy.context.scene; W, Hh = groundkit.SIZE.get(kind, (6.2, 3.42)); s = groundkit.ground(kind) if kind in groundkit.SIZE else shopkit.shop(kind, W); f, i, g = [m.build() for m in (s.f, s.i, s.s)]; L1, L2 = [], []
    for x, y, z, e, c, r in s.lights: l = bpy.data.lights.new('in', 'AREA' if z > 2.4 else 'POINT'); l.energy = e; l.color = c; (setattr(l, 'shape', 'RECTANGLE'), setattr(l, 'size', 1.3), setattr(l, 'size_y', 2.6)) if z > 2.4 else setattr(l, 'shadow_soft_size', .12); o = bpy.data.objects.new('in', l); o.location = (x, y, z); bpy.context.collection.objects.link(o); L1.append(o)
    l = bpy.data.lights.new('sky', 'AREA'); l.energy = 900; l.shape = 'RECTANGLE'; l.size, l.size_y = 14, 5; o = bpy.data.objects.new('sky', l); o.location = (W / 2, -6, 5); o.rotation_euler = (math.radians(66), 0, 0); bpy.context.collection.objects.link(o); L2.append(o)
    if kind == 'wharf': l.energy = 14000; l.size, l.size_y = 60, 20; o.location = (17, -26, 22)
    gm = bpy.data.meshes.new('ground'); gm.from_pydata([(-5, -8, 0), (12, -8, 0), (12, 0, 0), (-5, 0, 0)], [], [(0, 1, 2, 3)]); bpy.context.collection.objects.link(bpy.data.objects.new('ground', gm))
    for m in bpy.data.materials:
        if m.name.startswith('glow_'): b = m.node_tree.nodes['Principled BSDF']; m.node_tree.links.new(m.node_tree.nodes['Image Texture'].outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.6
    c = bpy.data.cameras.new('c'); d = 40 if kind == 'wharf' else 7.5; c.sensor_width = 36; c.lens = 36 * d / W; co = bpy.data.objects.new('c', c); co.location = (W / 2, -d - .06, 1.55); co.rotation_euler = (math.radians(90), 0, 0); c.shift_y = (Hh / 2 - 1.55) / W; bpy.context.collection.objects.link(co); sc.camera = co
    sc.render.engine = 'CYCLES'; gpu(sc); sc.render.resolution_x, sc.render.resolution_y = 1024, round(1024 * Hh / W); sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.cycles.use_denoising = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.03, .03, .035, 1)
    def shot(n, sm): sc.cycles.samples = sm; sc.render.filepath = OUT + kind + '_' + n + '.png'; bpy.ops.render.render(write_still=True)
    [setattr(o, 'hide_render', True) for o in L2]; shot('in', 56); [setattr(o, 'hide_render', True) for o in L1]; [setattr(o, 'hide_render', False) for o in L2]; shot('out', 24)
    for o, v in ((f, 1.), (i, 0.), (g, .45)):
        m = bpy.data.materials.new('mk'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (v, v, v, 1); b.inputs['Emission Strength'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; o.data.materials.clear(); o.data.materials.append(m); [setattr(p, 'material_index', 0) for p in o.data.polygons]
    [setattr(o, 'hide_render', True) for o in L2]; sc.view_settings.view_transform = 'Raw'; sc.cycles.use_denoising = False; shot('mask', 8); print('SHOP', kind, 'tris', sum(len(p.vertices) - 2 for o in (f, i, g) for p in o.data.polygons))
[go(k) for k in A]
