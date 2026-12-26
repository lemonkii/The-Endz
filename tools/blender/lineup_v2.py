"""picture of the vehicles with their wheels on: blender -b blend/shot_v.blend --python lineup_v2.py -- out.png"""
import bpy, sys, math
from mathutils import Matrix
AX = dict(saloon80=(1.38, -1.25, .31, .84), saloon80b=(1.38, -1.25, .31, .84), saloon00=(1.45, -1.27, .32, .88), hatch=(1.19, -1.23, .31, .80), cab=(1.5, -1.32, .31, .88), bus=(2.9, -2.2, .48, 1.25), moped=(.62, -.58, .235, .05)); wid = dict(bus=.3, moped=.1)
pos = dict(saloon80=(0, 0, .6), saloon80b=(5, 0, -.5), saloon00=(10, 0, .9), hatch=(15, 0, 2.6), cab=(0, -6, .5), moped=(4.4, -6, .9), bus=(9.5, -8.2, .7)); s = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name in AX:
        x, y, r = pos[o.name]; f, b, R, h = AX[o.name]; w = wid.get(o.name, .19); T = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(r, 4, 'Z'); o.matrix_world = T; W = bpy.data.objects['wheel_' + o.name]
        for i, (d, sd) in enumerate(((f, 1), (f, -1), (b, 1), (b, -1)) if o.name != 'moped' else ((f, 1), (b, 1))): c = W.copy(); s.collection.objects.link(c); c.matrix_world = T @ Matrix.Translation(((h - .015 - w / 2) * sd if o.name != 'moped' else 0, -d, R)) @ Matrix.Rotation(-.42 if d == f else 0, 4, 'Z') @ Matrix.Rotation(0 if sd > 0 else math.pi, 4, 'Z'); c.hide_render = False
    elif o.name.startswith(('train', 'wheel_')): o.hide_render = True
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 20; o = bpy.data.objects.new('c', c); o.location = (7.5, -40, 11); o.rotation_euler = (math.pi / 2 - .22, 0, 0); s.collection.objects.link(o); s.camera = o
l = bpy.data.lights.new('l', 'SUN'); l.energy = 4; l.angle = .5; o = bpy.data.objects.new('l', l); o.rotation_euler = (.7, .3, -.4); s.collection.objects.link(o); s.world.node_tree.nodes['Background'].inputs[0].default_value = (1.2, 1.2, 1.3, 1)
s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.render.resolution_x = 1600; s.render.resolution_y = 1000; s.view_settings.view_transform = 'Standard'; s.render.filepath = a = sys.argv[-1]; bpy.ops.render.render(write_still=True)
