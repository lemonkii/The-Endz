"""The billboard: a boarded hoarding against a side wall, iron frame, walkway and three lamps. bill_frame plus bill_0..7, one pasted sheet each. blender -b --factory-startup --python build_ads.py -> assets/london/bill.glb. bill_sites.py says where they stand"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; reset(); B = mat('bill_bits', 'bill_bits'); G = mat('glow_bill', 'glow_bill', emit=True); e = .004
c = lambda i, u0=0, v0=0, u1=1, v1=1: ((i + u0) / 4 + (e if u0 == 0 else 0), v0 + e, (i + u1) / 4 - (e if u1 == 1 else 0), v1 - e); WD, GR, IR, OLD = 0, 1, 2, 3; m = Mesh('bill_frame'); W = 3.25
# boards from the ground to the frame, each one its own height and a little out of line
n = 22; w = 2 * W / n; R = __import__('random').Random(7)
for i in range(n): x = -W + i * w; y = -.20 - R.uniform(0, .035); u = (i * 5 % 8) / 8; m.box(B, x + .006, y, .02 + R.uniform(0, .04), x + w - .006, y + .035, 2.62, c(WD, u, 0, u + .125, .8), c(WD, 0, 0, .1, .8), c(WD, 0, 0, .1, .1), skip='bd', cut=1.3)
for z in (.55, 1.9): m.box(B, -W, -.27, z, W, -.235, z + .11, c(WD, 0, .1, .2, .9), c(WD, 0, 0, .1, .1), skip='b', cut=1.)
m.quad(B, (-W, -.18, 0), (W, -.18, 0), (W, -.18, 2.64), (-W, -.18, 2.64), c(IR, 0, 0, 1, 1), 1.6)
for s in (-1, 1): m.box(B, min(s * W, s * (W + .10)), -.30, 0, max(s * W, s * (W + .10)), .30, 6.02, c(IR, 0, 0, .3, 1), c(IR, 0, 0, .8, 1), skip='bd', cut=1.6)
m.box(B, -W, -.16, 2.62, W, .30, 6.0, c(GR, 0, 0, 1, 1), c(GR, 0, 0, .3, 1), c(GR, 0, 0, 1, .2), skip='bf', cut=1.6)
# the frame round the paper: green iron, mitred at the corners
x0, x1, z0, z1, y = -3.05, 3.05, 2.86, 5.86, -.17
for a in ((-W, 2.62, W, z0), (-W, z1, W, 6.02)): m.box(B, a[0], -.27, a[1], a[2], -.15, a[3], c(GR, 0, .1, 1, .25), c(GR, 0, 0, .2, .2), skip='b', cut=1.)
for a in ((-W, x0), (x1, W)): m.box(B, a[0], -.27, z0, a[1], -.15, z1, c(GR, 0, 0, .25, 1), c(GR, 0, 0, .2, 1), skip='btd', cut=1.)
# walkway, brackets and rail
m.box(B, -W, -.72, 2.55, W, -.27, 2.60, c(IR, 0, .4, 1, .5), c(IR, 0, 0, .2, .1), c(IR, 0, 0, 1, .4), skip='b', cut=1.)
for x in (-3.0, -1.0, 1.0, 3.0): m.poly(B, [(x, -.27, 2.20), (x, -.70, 2.55), (x, -.27, 2.55)], [(.55, .1), (.6, .3), (.55, .3)]); m.poly(B, [(x, -.27, 2.55), (x, -.70, 2.55), (x, -.27, 2.20)], [(.55, .3), (.6, .3), (.55, .1)])
# lamps on goose-necks, looking back at the sheet
for x in (-2.0, 0, 2.0): m.box(B, x - .02, -.95, 6.10, x + .02, -.15, 6.14, c(IR, 0, 0, .1, .8), c(IR, 0, 0, .1, .8)); m.box(B, x - .02, -.19, 5.95, x + .02, -.15, 6.12, c(IR, 0, 0, .1, .2)); m.box(B, x - .24, -1.02, 6.00, x + .24, -.86, 6.12, c(IR, 0, 0, .6, .2), c(IR, 0, 0, .2, .2), skip='')
# small plate: whose it is
fr = m.build(); S = [fr]
for i in range(8):
    q = Mesh(f'bill_{i}'); u, v = i % 2 / 2, 1 - (i // 2 + 1) / 4; q.quad(G, (x0, -.20, z0), (x1, -.20, z0), (x1, -.20, z1), (x0, -.20, z1), (u + .002, v + .002, u + .498, v + .248)); o = q.build(); [setattr(d, 'color', (.5, .5, .5, 1)) for d in o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data]; o.hide_render = True; S.append(o)
def lamp(x, y, z, p, c=(1, .84, .58)): l = bpy.data.lights.new('l', 'POINT'); l.energy = p; l.color = c; l.shadow_soft_size = .3; o = bpy.data.objects.new('l', l); o.location = (x, y, z); bpy.context.collection.objects.link(o)
[lamp(x, -1.1, 5.7, 60) for x in (-2, 0, 2)]; lamp(-1.5, -4.5, 3.5, 260, (.75, .8, 1)); lamp(2.5, -4.5, 1.8, 230, (1, .8, .55)); bake([fr], 48); export(S, os.path.normpath(HERE + '/../..') + '/assets/london/bill.glb')
