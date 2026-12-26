"""Eight living rooms and kitchens behind the windows of the flats, lamps on or off, seen from the pavement (textures_flats.py). blender -b --factory-startup --python render_flats.py -- lit | dark"""
import sys, os, ast; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
src = open(H_ + '/render_office.py', encoding='utf8').read(); exec(compile(src.split("screen = plain(")[0], 'office_kit', 'exec'))
lit = kind == 'lit'; W, H, D = 4., 3., 4.6; PAPER = [plain('p%d' % i, c, .95) for i, c in enumerate(((.55, .42, .24), (.40, .16, .11), (.24, .34, .28), (.58, .50, .38), (.30, .26, .38), (.60, .36, .20), (.22, .32, .42), (.52, .48, .40)))]; FAB = [plain('f%d' % i, c, .95) for i, c in enumerate(((.34, .07, .05), (.09, .14, .24), (.40, .27, .10), (.13, .20, .12)))]; net = plain('net', (.62, .58, .50), .95)
for n in range(8):
    r = random.Random(n * 7 + 5); x0 = n * W; w = PAPER[n]; rod(x0, D, 0, x0 + W, D + .1, H, w); rod(x0 - .05, 0, 0, x0 + .05, D, H, w); rod(x0 + W - .05, 0, 0, x0 + W + .05, D, H, w); rod(x0, .02, -.2, x0 + W, D, .02, wood); rod(x0, .02, 2.45, x0 + W, D, H, white)
    if n % 4 != 3:                                                                                      # sitting room: sofa, telly, shelves, pictures, a shade hanging from the ceiling
        c = FAB[n % 4]; sx = x0 + r.uniform(.4, 1.2); rod(sx, D - 1.1, 0, sx + 1.9, D - .2, .42, c); rod(sx, D - .4, .42, sx + 1.9, D - .15, .95, c); [rod(a, D - 1.1, 0, a + .2, D - .2, .65, c) for a in (sx - .2, sx + 1.9)]
        [rod(x0 + a, D - .05, 1.35 + q, x0 + a + r.uniform(.35, .6), D - .01, 1.8 + q, r.choice(cols + [wood])) for a, q in ((.5, 0), (1.5, .12), (2.6, .05))]; rod(x0 + 3.2, D - .4, 0, x0 + 3.8, D - .05, 1.9, wood); [rod(x0 + 3.24 + i * .11, D - .44, .3 + j * .5, x0 + 3.3 + i * .11, D - .38, .3 + j * .5 + r.uniform(.2, .34), r.choice(cols)) for i in range(5) for j in range(3)]
        rod(x0 + .25, 1.1, 0, x0 + 1.15, 1.5, .5, wood); rod(x0 + .3, 1.25, .52, x0 + 1.1, 1.32, 1.05, plain('tv%d' % n, (.25, .42, .75), .4, 0, 2.2) if lit and n % 2 else black)
        if lit and n % 3 != 2: person(sx + .9, D - .75, 0, r, True)
    else:                                                                                               # kitchen: units, fridge, tiles
        rod(x0 + .2, D - .6, 0, x0 + 3.0, D - .05, .9, white); rod(x0 + .15, D - .64, .9, x0 + 3.05, D - .02, .95, char); rod(x0 + .2, D - .38, 1.5, x0 + 2.4, D - .05, 2.2, white); [rod(x0 + .2 + i * .7, D - .61, .05, x0 + .22 + i * .7, D - .59, 2.2, grey) for i in range(5)]; rod(x0 + 3.15, D - .7, 0, x0 + 3.8, D - .05, 1.75, white); [rod(x0 + .5 + i * .4, D - .4, .95, x0 + .62 + i * .4, D - .28, 1.1 + r.uniform(0, .15), r.choice(cols)) for i in range(6)]
        if lit: person(x0 + 1.6, D - 1.1, 0, r, False)
    lx = x0 + 2.; rod(lx - .01, 1.9, 2.1, lx + .01, 1.92, 2.45, black); c = ((1, .74, .40), (1, .80, .50), (1, .70, .34), (1, .88, .66))[n % 4]; lathe(lx, 1.91, [(.10, 2.16), (.24, 1.9)], plain('sh%d' % n, c, .9, 0, 3.5) if lit else white, 12)
    if lit: l = bpy.data.lights.new('in', 'POINT'); l.energy = 95; l.color = c; l.shadow_soft_size = .3; o = bpy.data.objects.new('in', l); o.location = (lx, 1.6, 1.75 - 1.6 * UP); bpy.context.collection.objects.link(o)
    q = r.uniform(.35, .8); f = r.choice(FAB + [net, beige]); half = n % 3 == 1                         # curtains in folds; the odd net
    for side in (0, 1):
        for i in range(int(q / .09)): a = x0 + .06 + i * .09 if not side else x0 + W - .15 - i * .09; rod(a, .10 + .05 * (i % 2), .1, a + .085, .16 + .05 * (i % 2), 2.42, f)
    if half: [rod(x0 + .1 + i * .06, .22 + .025 * (i % 2), .1, x0 + .162 + i * .06, .27 + .025 * (i % 2), 1.35, net) for i in range(63)]
    [plant(x0 + a, .35, .75, r, .55, 26) for a in ((1.3,) if n % 2 else ())]
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(co); sc.camera = co; co.rotation_euler = (math.radians(90), 0, 0); c.type = 'ORTHO'; c.ortho_scale = 8 * W; co.location = (4 * W, -20, H / 2)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 2560, 240; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = f'{H_}/shop_raw/flats_{kind}.png'
if sc.world is None: sc.world = bpy.data.worlds.new('w')
sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.05, .05, .06, 1) if lit else (.30, .34, .42, 1); bpy.ops.render.render(write_still=True); print('FLATS', kind)
