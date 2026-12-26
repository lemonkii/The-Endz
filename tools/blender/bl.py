"""Small Blender helpers for PS2-style assets: textured quads and boxes, light baked into vertex colours, GLB export."""
import bpy, math, os, addon_utils
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 0.5                       # baked light of 0.5 is stored as 1.0; the game multiplies it back

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); addon_utils.enable('io_scene_gltf2')
    s = bpy.context.scene; s.world = bpy.data.worlds.new('black'); s.world.use_nodes = True
    s.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); s.world.light_settings.distance = 0.7
_m = {}
def mat(name, tex, alpha=False, emit=False):
    """tutorial settings: image texture on Closest, roughness 1, IOR 1"""
    if name in _m and name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 1; b.inputs['IOR'].default_value = 1
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{HERE}/tex/{tex}.png', check_existing=True); t.interpolation = 'Closest'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if alpha: nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if emit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    m['alpha'] = alpha; _m[name] = m; return m

class Mesh:
    """collects quads and tris, then becomes one object"""
    def __init__(s, name): s.name = name; s.v = []; s.f = []; s.uv = []; s.mi = []; s.mats = []; s.M = Matrix.Identity(4)
    def at(s, x, y, z=0, rot=0): s.M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z'); return s
    def poly(s, m, pts, uvs):
        if m not in s.mats: s.mats.append(m)
        i = len(s.v); s.v += [s.M @ Vector(p) for p in pts]; s.f.append(list(range(i, i + len(pts)))); s.uv.append(uvs); s.mi.append(s.mats.index(m))
    def quad(s, m, a, b, c, d, r=(0, 0, 1, 1), cut=0):
        """a b c d anticlockwise seen from outside, r = u0 v0 u1 v1 (v up). cut = longest edge in metres for smooth light"""
        a, b, c, d = map(Vector, (a, b, c, d)); nu = max(1, math.ceil((b - a).length / cut)) if cut else 1; nv = max(1, math.ceil((d - a).length / cut)) if cut else 1
        P = lambda i, j: (a.lerp(b, i / nu)).lerp(d.lerp(c, i / nu), j / nv); U = lambda i, j: (r[0] + (r[2] - r[0]) * i / nu, r[1] + (r[3] - r[1]) * j / nv)
        for i in range(nu):
            for j in range(nv): k = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); s.poly(m, [P(*q) for q in k], [U(*q) for q in k])
    def box(s, m, x0, y0, z0, x1, y1, z1, front=(0, 0, 1, 1), side=None, top=None, skip='', cut=0, back=None, bottom=None):
        """front faces -Y"""
        side = side or front; top = top or side; q = lambda *a: s.quad(m, *a, cut=cut)
        if 'f' not in skip: q((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), front)
        if 'b' not in skip: q((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1), back or front)
        if 'l' not in skip: q((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), side)
        if 'r' not in skip: q((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), side)
        if 't' not in skip: q((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), top)
        if 'd' not in skip: q((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0), bottom or top)
    def build(s, smooth=False, weld=False):
        me = bpy.data.meshes.new(s.name); me.from_pydata([tuple(v) for v in s.v], [], s.f); L = me.uv_layers.new(name='UVMap')
        for p, uv, mi in zip(me.polygons, s.uv, s.mi):
            p.material_index = mi; p.use_smooth = smooth
            for li, t in zip(p.loop_indices, uv): L.data[li].uv = t
        for m in s.mats: me.materials.append(m)
        o = bpy.data.objects.new(s.name, me); bpy.context.collection.objects.link(o)
        if weld:
            import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); b.to_mesh(me); b.free()
        return o

def bake(objs, samples=128):
    """light (no texture colour) in RGB, ambient occlusion in alpha"""
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; vl = bpy.context.view_layer
    for o in objs:
        me = o.data; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); vl.objects.active = o; got = {}
        for n, kw in (('light', dict(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'})), ('ao', dict(type='AO'))):
            me.color_attributes.new(n, 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = me.color_attributes[n]
            bpy.ops.object.bake(target='VERTEX_COLORS', **kw); got[n] = [tuple(d.color) for d in me.color_attributes[n].data]
        c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        for d, l, a in zip(c.data, got['light'], got['ao']): k = 1 / max(SCALE, *l[:3]); d.color = (*[x * k for x in l[:3]], a[0])     # too bright: scale down but keep the hue
        for n in ('light', 'ao'): me.color_attributes.remove(me.color_attributes[n])
        me.color_attributes.active_color = me.color_attributes['Col']; me.color_attributes.render_color_index = 0
    print('BAKED', len(objs))
def export(objs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_vertex_color='ACTIVE', export_animations=False, export_lights=False, export_cameras=False)
    print('GLB', path, os.path.getsize(path) // 1024, 'KB', 'tris', sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons))
