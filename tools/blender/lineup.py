"""quick look: blender -b blend/shot_p.blend --python lineup.py -- out.png [pose]"""
import bpy, sys, math
a = sys.argv[sys.argv.index('--') + 1:]; s = bpy.context.scene; rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; n = len(rigs)
for i, r in enumerate(rigs):
    r.location = ((i % 8) * .85, 0, -(i // 8) * 2.05); r.rotation_euler.z = math.radians(float(a[1])) if len(a) > 1 else 0
    for c in r.children: c.hide_render = False
    if len(a) > 2:
        for b, x in (('thighL', .5), ('thighR', -.35), ('shinR', -.7), ('armL', -.45), ('armR', .45), ('foreL', .5), ('foreR', .6)): p = r.pose.bones[b]; p.rotation_mode = 'XYZ'; p.rotation_euler = (x, 0, 0)
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 7.2; o = bpy.data.objects.new('c', c); o.location = (2.98, -10, -.08); o.rotation_euler = (math.pi / 2, 0, 0); s.collection.objects.link(o); s.camera = o
l = bpy.data.lights.new('l', 'SUN'); l.energy = 3; l.angle = .5; o = bpy.data.objects.new('l', l); o.rotation_euler = (.9, .3, -.4); s.collection.objects.link(o); s.world.node_tree.nodes['Background'].inputs[0].default_value = (.5, .52, .6, 1)
s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.render.resolution_x = 1440; s.render.resolution_y = 840; s.view_settings.view_transform = 'Standard'; s.render.filepath = a[0]; bpy.ops.render.render(write_still=True)
