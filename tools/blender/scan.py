"""Photo-scanned things from polyhaven.com (CC0) made small enough for this game: far fewer triangles, a small 256-colour picture.
blender -b --factory-startup --python scan.py -- <folder of downloads> name:key:triangles:size[:part] ...  -> scans/<key>.json (metres, standing on 0,0,0) and tex/ph_<key>.png
Use: scans.put(mesh, 'key') in any build file (see scans.py)."""
import bpy, sys, os, json, math, glob; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np; from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; src = a[0]
for job in a[1:]:
    name, key, tris, size, *part = job.split(':'); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{src}/{name}/{name}.gltf')
    ob = [o for o in bpy.data.objects if o.type == 'MESH' and (not part or part[0] in o.name)]; print(name, [(o.name, len(o.data.polygons), len(o.data.materials)) for o in bpy.data.objects if o.type == 'MESH'])
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ob]; bpy.context.view_layer.objects.active = ob[0]
    if len(ob) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True) if not o.parent else (bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'), bpy.ops.object.transform_apply(location=True, rotation=True, scale=True))
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(o.data); n0 = len(b.faces); b.free()
    md = o.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, int(tris) / max(1, n0)); md.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    me = o.data; P = np.array([v.co[:] for v in me.vertices]); lo, hi = P.min(0), P.max(0); c = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]); P -= c; uv = me.uv_layers.active.data
    T = [[[*[round(float(x), 4) for x in P[me.loops[l].vertex_index]], round(uv[l].uv[0], 4), round(uv[l].uv[1], 4)] for l in p.loop_indices] for p in me.polygons]
    json.dump(dict(size=[round(float(x), 3) for x in hi - lo], tris=T), open(f'{HERE}/scans/{key}.json', 'w'), separators=(',', ':'))
    m = me.materials[0]; im = None
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image and any(w in n.image.filepath.lower() + n.image.name.lower() for w in ('diff', 'col')): im = n.image
    print('SCAN', key, n0, '->', len(T), 'size', [round(float(x), 2) for x in hi - lo], 'picture', im and im.filepath, 'mats', len(me.materials)); json.dump(dict(img=bpy.path.abspath(im.filepath), size=int(size)), open(f'{HERE}/scans/{key}.src', 'w'))
