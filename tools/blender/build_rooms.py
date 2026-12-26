"""The inside of every street shop, lit and ready to stand behind its front in London and The Streets. blender -b --factory-startup --python build_rooms.py -> assets/london/rooms.glb, js/data/rooms.js
Rooms stand 20 m apart along x. The front is only ever seen from inside; the door hangs open."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; import shopkit; reset(); objs = []; P = {}; wl = bpy.data.worlds
K = shopkit.ALLK
for n, k in enumerate(K):
    s = shopkit.shop(k, 6.2, base=Matrix.Translation((n * 20, 0, 0)), cut=1); f, i = s.f.build(), s.i.build(); f.name, i.name = 'front_' + k, 'room_' + k; objs += [f, i, *s.leaves(80)]; P[k] = dict(s.plan(), n=n)
    for x, y, z, e, c, r in s.lights:
        l = bpy.data.lights.new('in', 'AREA' if r > 1 else 'POINT'); l.energy = e; l.color = c; (setattr(l, 'shape', 'RECTANGLE'), setattr(l, 'size', 1.3), setattr(l, 'size_y', 2.6)) if r > 1 else setattr(l, 'shadow_soft_size', .12); o = bpy.data.objects.new('in', l); o.location = (n * 20 + x, y, z); bpy.context.collection.objects.link(o)
for o in objs:
    for sl in o.data.materials:
        if sl.name.startswith('glow'): pass
bake(objs, 64); R = os.path.normpath(HERE + '/../..'); export(objs, R + '/assets/london/rooms.glb'); print('OBJS', len(objs))
open(R + '/js/data/rooms.js', 'w').write('// written by tools/blender/build_rooms.py: floor plans of the street shops, metres from the left end of the front\nexport default ' + json.dumps(P, separators=(',', ':')) + ';\n')
