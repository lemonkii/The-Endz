"""Models 16 office rooms behind glass (8 lit, 8 dark) and a second lobby, and takes their picture as you'd see them from the pavement, for the city's office sheets (textures_office.py).
Run: blender -b --factory-startup --python render_office.py -- lit | dark | lobby"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bl, math, random
from bl import *
kind = sys.argv[sys.argv.index('--') + 1]; HERE = os.path.dirname(os.path.abspath(__file__)); T = lambda n: mat(n, n); bl.reset(); sc = bpy.context.scene
def plain(n, c, rough=.6, metal=0., glow=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if glow: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = glow
    return m
UP = math.tan(math.radians(17)) if kind != 'lobby' else 0.          # seen from the street: whatever is deeper in the room sits lower behind the glass
def rod(x0, y0, z0, x1, y1, z1, m):
    v = [(x, y, z - y * UP) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; me = bpy.data.meshes.new('b'); me.from_pydata(v, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(m); bpy.context.collection.objects.link(bpy.data.objects.new('b', me))
def lathe(x, y, P, m, n=10):
    v, f = [], []
    for a, z in P: v += [(x + a * math.cos(i * math.tau / n), y + a * math.sin(i * math.tau / n), z - (y + a * math.sin(i * math.tau / n)) * UP) for i in range(n)]
    for k in range(len(P) - 1): f += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    me = bpy.data.meshes.new('l'); me.from_pydata(v, [], f); me.materials.append(m); bpy.context.collection.objects.link(bpy.data.objects.new('l', me))
black, char, grey, white, wood, beige = plain('black', (.012, .012, .015), .5), plain('char', (.05, .052, .06), .8), plain('grey', (.28, .29, .30), .6), plain('white', (.62, .61, .57), .8), plain('wood', (.27, .15, .07), .5), plain('beige', (.44, .37, .27), .9)
green, green2, skin, card = plain('green', (.03, .10, .025), .7), plain('green2', (.06, .16, .03), .7), plain('skin', (.42, .25, .17), .7), plain('card', (.40, .26, .13), .9)
cols = [plain('c%d' % i, c, .7) for i, c in enumerate(((.05, .09, .20), (.30, .04, .035), (.05, .16, .13), (.42, .30, .05), (.16, .10, .22), (.36, .36, .34)))]
def person(x, y, z, r, sit):
    c, k = r.choice(cols), z + (.45 if sit else .88); lathe(x, y, [(.02, k - .02), (.17, k), (.16, k + .3), (.21, k + .52), (.07, k + .6), (.06, k + .66)], c); lathe(x, y, [(.05, k + .62), (.10, k + .70), (.105, k + .80), (.06, k + .90), (.01, k + .92)], skin); lathe(x, y + .02, [(.11, k + .78), (.115, k + .84), (.07, k + .92), (.01, k + .945)], black)
    if not sit: rod(x - .16, y - .08, z, x - .02, y + .08, k, char); rod(x + .02, y - .08, z, x + .16, y + .08, k, char)
def plant(x, y, z, r, h=1.2, n=9):
    lathe(x, y, [(.13, z), (.17, z + .3), (.15, z + .3)], white)
    for i in range(n): a = r.uniform(0, 6.28); q = r.uniform(.15, .34); w = r.uniform(.05, .09) if n < 20 else r.uniform(.03, .06); zz = z + .3 + (h - .3) * r.uniform(.45, 1); xx, yy = x + math.cos(a) * q, y + math.sin(a) * q; rod(xx - w, yy - w, zz - .12, xx + w, yy + w, zz + .12, r.choice((green, green2))); rod(x - .012, y - .012, z + .3, x + .012, y + .012, zz, green)
def desk(x, y, z, r, on, who):
    rod(x - .7, y - .35, z + .70, x + .7, y + .35, z + .74, r.choice((wood, white, beige))); [rod(x + a - .02, y - .3, z, x + a + .02, y + .3, z + .7, grey) for a in (-.66, .66)]
    for a in ((-.3, .3) if r.random() < .5 else (0,)): rod(x + a - .25, y - .02, z + .90, x + a + .25, y + .02, z + 1.22, screen if on and r.random() < .7 else black); rod(x + a - .03, y - .02, z + .74, x + a + .03, y + .02, z + .92, black)
    [rod(x + a, y - .28, z + .74, x + a + .2, y - .08, z + .74 + r.uniform(.03, .16), r.choice((white, card, cols[0]))) for a in (-.62, .4) if r.random() < .6]; c = r.choice((black, char, cols[0], cols[2])); q = y + .62; rod(x - .23, q - .2, z + .42, x + .23, q + .2, z + .5, c); rod(x - .21, q + .18, z + .55, x + .21, q + .24, z + 1.05, c); rod(x - .03, q - .03, z, x + .03, q + .03, z + .42, grey)
    if who: person(x, q - .05, z + .04, r, True)
screen = plain('screen', (.35, .55, .9), .5, 0, 1.4)
if kind != 'lobby':
    lit = kind == 'lit'; W, H = 4., 3.1; D = 5.2; warm = [(1, .84, .60), (1, .90, .72), (.90, .96, 1)]
    for n in range(8):
        r = random.Random(n * 13 + (3 if lit else 71)); x0 = n * W; c = warm[(n * 2 + n // 3) % 3]; back = r.choice((white, beige, white, grey, T('wall_grey'))); on = plain('tube%d' % n, c, .5, 0, 7.) if lit else grey
        rod(x0, D, 0, x0 + W, D + .1, H, back); rod(x0 - .05, 0, 0, x0 + .05, D, H, back); rod(x0 + W - .05, 0, 0, x0 + W + .05, D, H, back); rod(x0, .02, -.2, x0 + W, D, .02, char); rod(x0, .02, H - .32, x0 + W, D, H, white)
        for y in (.9, 2.4, 3.9):
            for q in (1.0, 3.0): rod(x0 + q - .55, y - .16, H - .35, x0 + q + .55, y + .16, H - .315, on)
        if lit: l = bpy.data.lights.new('in', 'AREA'); l.energy = 95; l.color = c; l.shape = 'RECTANGLE'; l.size, l.size_y = 3., 3.; o = bpy.data.objects.new('in', l); o.location = (x0 + 2, 2.4, H - .45 - 2.4 * UP); bpy.context.collection.objects.link(o)
        k = n % 8
        if k in (0, 3, 5): desk(x0 + 1.05, 1.0, 0, r, lit, lit and k != 5); desk(x0 + 2.95, 1.3, 0, r, lit, lit and k == 3); rod(x0 + .3, D - .5, 0, x0 + 1.6, D - .05, 1.9, grey); plant(x0 + 3.6, .5, 0, r, 1.5)
        if k in (1, 6):                                                                             # meeting room: long table, whiteboard
            rod(x0 + .7, 1.4, .70, x0 + 3.3, 2.7, .76, wood); rod(x0 + 1.8, 1.9, 0, x0 + 2.2, 2.2, .7, char); [rod(x0 + a - .22, y - .04, .45, x0 + a + .22, y + .04, 1.05, black) for a in (1.1, 2., 2.9) for y in (1.0, 3.1)]; rod(x0 + 1., D - .06, 1.0, x0 + 3., D - .02, 2.1, white); [rod(x0 + 1.2 + i * .3, D - .08, 1.2, x0 + 1.4 + i * .3, D - .06, 1.3 + r.uniform(.1, .6), cols[i % 4]) for i in range(5)]
            if lit: person(x0 + 1.1, 3.0, 0, r, True); person(x0 + 2.9, 1.1, 0, r, True); person(x0 + 3.3, 3.8, 0, r, False)
        if k in (2, 7):                                                                             # files and boxes
            for q in range(3): rod(x0 + .3 + q * 1.15, 1.6, 0, x0 + 1.35 + q * 1.15, 2.0, 2.1, grey); [rod(x0 + .34 + q * 1.15 + i * .14, 1.55, .2 + j * .62, x0 + .34 + q * 1.15 + i * .14 + r.uniform(.07, .13), 1.62, .2 + j * .62 + r.uniform(.3, .5), r.choice(cols)) for i in range(7) for j in range(3)]
            for i in range(3): rod(x0 + .5 + i * .8, .35, 0, x0 + 1.05 + i * .8, .8, .4 + .35 * (i % 2), card)
        if k == 4: desk(x0 + 1.9, 1.2, 0, r, lit, lit); plant(x0 + .45, .5, 0, r, 1.7); plant(x0 + 3.55, .6, 0, r, 1.3); rod(x0 + 2.6, D - .5, 0, x0 + 3.8, D - .05, 1.1, wood)
        bl_ = (None, .5, .0, None, .75, .35, None, 1.6)[(n + (0 if lit else 3)) % 8]                                 # venetian blind, part drawn
        if bl_ is not None:
            z = H - .3
            while z > H - .3 - bl_ * 1.5 - .25: rod(x0 + .08, .10, z - .045, x0 + W - .08, .15, z - .012, beige); z -= .062
    w_, h_ = 8 * W, H; res = (2048, int(2048 * H / (8 * W)))
else:
    w_, h_ = 8., 4.4; res = (1024, 563); D = 6.; r = random.Random(4); marble, slab = T('river_stone'), T('slabs_hs'); gold = plain('gold', (.55, .36, .12), .3, 1.); dark = plain('dark', (.05, .045, .05), .25); tube = plain('tube', (1, .90, .74), .5, 0, 6.)
    m = Mesh('lob'); m.quad(slab, (0, 0, 0), (8, 0, 0), (8, D, 0), (0, D, 0), (0, 0, 2.7, 2)); m.quad(marble, (0, D, 0), (8, D, 0), (8, D, 4.4), (0, D, 4.4), (0, 0, 2.7, 1.5)); m.build(); rod(0, 0, 4.1, 8, D, 4.4, white); [rod(.5 + i * 2, .6, 4.05, 1.5 + i * 2, D - .4, 4.11, tube) for i in range(4)]
    for x in (1.2, 3.0): rod(x - .1, D - .12, 0, x + 1.3, D - .02, 2.6, gold); rod(x, D - .15, 0, x + .58, D - .1, 2.45, grey); rod(x + .62, D - .15, 0, x + 1.2, D - .1, 2.45, grey); rod(x + 1.42, D - .14, 1.1, x + 1.54, D - .1, 1.4, tube)
    rod(4.9, 2.6, 0, 7.5, 3.3, 1.05, dark); rod(4.8, 2.5, 1.05, 7.6, 3.4, 1.12, gold); rod(5.4, 2.7, 1.12, 5.9, 2.75, 1.45, black)
    for i in range(3): rod(.9 + i * 1.1, 3.2, 0, 1.1 + i * 1.1, 4.3, 1.0, grey); rod(1.1 + i * 1.1, 3.7, .5, 1.6 + i * 1.1, 3.74, .95, plain('gl%d' % i, (.2, .45, .42), .2))
    for x in (.5, 7.5): plant(x, 1.3, 0, r, 2.1, 90)
    for x in (0, 7.9): rod(x, 0, 0, x + .1, D, 4.2, beige)
    rod(5.1, D - .1, 1.5, 7.3, D - .04, 3.3, cols[1]); rod(5.5, D - .13, 1.8, 6.3, D - .09, 2.9, cols[3]); rod(6.0, D - .15, 2.1, 7.0, D - .11, 3.1, cols[0])
    for x in (2., 6.): l = bpy.data.lights.new('in', 'AREA'); l.energy = 130; l.color = (1, .88, .7); l.size = 3.; o = bpy.data.objects.new('in', l); o.location = (x, 2.6, 3.95); bpy.context.collection.objects.link(o)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(co); sc.camera = co; co.rotation_euler = (math.radians(90), 0, 0)
if kind == 'lobby': d = 9.; c.sensor_width = 36; c.sensor_fit = 'HORIZONTAL'; c.lens = 36 * d / w_; co.location = (w_ / 2, -d, 1.65); c.shift_y = (h_ / 2 - 1.65) / w_
else: c.type = 'ORTHO'; c.ortho_scale = w_; co.location = (w_ / 2, -20, h_ / 2)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = f'{HERE}/shop_raw/office_{kind}.png'
if sc.world is None: sc.world = bpy.data.worlds.new('w')
sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.05, .055, .07, 1) if kind != 'dark' else (.34, .38, .46, 1); bpy.ops.render.render(write_still=True); print('OFFICE', kind)
