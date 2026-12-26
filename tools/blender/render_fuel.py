"""Quick looks at the petrol station in Blender. blender -b --factory-startup --python render_fuel.py -> cap/t_fuel_*.png"""
import bpy, math, sys, os; from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=H + '/../../assets/london/fuel.glb'); s = bpy.context.scene
s.render.engine = 'BLENDER_WORKBENCH'; s.display.shading.light = 'FLAT'; s.display.shading.color_type = 'TEXTURE'; s.render.resolution_x, s.render.resolution_y = 800, 450; s.display.shading.show_backface_culling = True
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.sensor_width = 36
for n, p, t, f in (('front', (-17, 2, 1.7), (0, 22, 3), 20), ('pump', (3, 11.5, 1.65), (-1, 27, 1.6), 24), ('shop', (4.5, 28.2, 1.65), (-1, 33, 1.3), 20), ('till', (-3, 32.4, 1.65), (5, 27.5, 1.2), 20), ('fox', (.75, -.85, .5), (0, -.05, .33), 32), ('fox2', (.95, .55, .75), (0, 0, .33), 32), ('junk', (-8.2, 9, 1.65), (-12.5, 12.5, .4), 24), ('above', (-30, -12, 26), (0, 20, 2), 26)):
    c.location = p; c.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = f; s.render.filepath = f'{H}/cap/t_fuel_{n}.png'; bpy.ops.render.render(write_still=True)
