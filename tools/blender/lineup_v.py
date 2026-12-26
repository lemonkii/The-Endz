import bpy, sys, math
a = sys.argv[sys.argv.index('--') + 1:]; s = bpy.context.scene; r_ = math.radians(float(a[1])); pos = dict(saloon80=(0, 0), saloon80b=(5, 0), saloon00=(10, 0), hatch=(15, 0), cab=(0, -4), moped=(4.4, -4), bus=(9.5, -5.2), train_cab=(8, -9.7), train_mid=(8, -30))
for o in bpy.data.objects:
    if o.name in pos: x, z = pos[o.name]; o.location = (x, 0, z); o.rotation_euler.z = r_ if not o.name.startswith('train') else math.pi / 2 - .35; o.scale = (1.6,) * 3 if o.name == 'moped' else (.62,) * 3 if o.name.startswith('train') else (1,) * 3
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 21; o = bpy.data.objects.new('c', c); o.location = (7.5, -40, 5); o.rotation_euler = (math.pi / 2 - .22, 0, 0); s.collection.objects.link(o); s.camera = o
l = bpy.data.lights.new('l', 'SUN'); l.energy = 3; l.angle = .5; o = bpy.data.objects.new('l', l); o.rotation_euler = (.7, .3, -.4); s.collection.objects.link(o); s.world.node_tree.nodes['Background'].inputs[0].default_value = (.5, .52, .6, 1)
s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.render.resolution_x = 1440; s.render.resolution_y = 1000; s.view_settings.view_transform = 'Standard'; s.render.filepath = a[0]; bpy.ops.render.render(write_still=True)
