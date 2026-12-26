"""Shot F: the yard beside the parade. Run: blender -b --factory-startup --python shot_f.py
Blender axes: X along the wall (away from the camera), Y towards the wall, Z up. The camera of the reference frame is at (0, 0, 1.6)."""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *; reset(); random.seed(4)
F_, S43, C43 = 1108.0, .682, .731                         # focal length in px and yaw, solved from the paving joints
def ground(u, v, z=0): d = (1.6 - z) * F_ / (v - 640); x = (u - 360) / F_ * d; return x * C43 + d * S43, -x * S43 + d * C43
def wall(u, v, y=7.5): k = (u - 360) / F_; d = y / (C43 - S43 * k); return d * (S43 + C43 * k), 1.6 + (640 - v) / F_ * d
W = 7.5; objs = []
rend, yard, strip, slab, brick = (mat(n, n) for n in ('wall_render', 'ground_yard', 'ground_strip', 'slabs', 'brick_brown'))
ac, duct, skip, prop = (mat(n, n) for n in ('ac_unit', 'duct', 'skip', 'yard_props'))
link, leaf, graf, tag = (mat(n, n, alpha=True) for n in ('chainlink', 'foliage', 'graffiti_gulls', 'spray_who')); tower = mat('tower', 'tower')

# --- shell: rendered gable, garden wall, ground. Cut fine where the light falls
XE = wall(577, 300)[0]; m = Mesh('kit_gable')
m.quad(rend, (XE - 13.4, W, 0), (XE, W, 0), (XE, W, 9), (XE - 13.4, W, 9), cut=.45); m.quad(rend, (XE, W, 0), (XE, W + 7, 0), (XE, W + 7, 9), (XE, W, 9), (0, 0, .52, 1), 1.5); objs.append(m.build())
m = Mesh('kit_brickwall'); t = 1 / 2.9
def bw(a, b, h, inside=1):
    L = (Vector(b) - Vector(a)).length; A, B = Vector((*a, 0)), Vector((*b, 0)); up = Vector((0, 0, h)); m.quad(brick, A, B, B + up, A + up, (0, 0, L * t, h * t), 1.2)
    n = Vector((-(B - A).y, (B - A).x, 0)).normalized() * .22; m.quad(brick, A + up, B + up, B + up + n, A + up + n, (0, 0, L * t, .1))
bw((XE, W + .06), (19, W + .06), 3.22); bw((19, W + .06), (19, -5), 3.22); bw((19, -5), (-6, -5), 3.22); bw((-6, -5), (-6, W), 4.2); bw((-6, W), (XE - 13.35, W), 4.2); objs.append(m.build())
E = 3.36; m = Mesh('kit_ground'); g = lambda M_, x0, y0, x1, y1, z, s, c: m.quad(M_, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0 / s, y0 / s, x1 / s, y1 / s), c)
g(yard, E + .5, -5, 19, W, 0, 4, .6); g(strip, E, -5, E + .5, W, 0, 2.2, .7)
sx, sy = .99, 1.13; m.quad(slab, (-6, -5, .05), (E, -5, .05), (E, W, .05), (-6, W, .05), ((-6 - E) / (4 * sx), (-5 - 3.14) / (4 * sy), 0, (W - 3.14) / (4 * sy)), .7)
m.quad(strip, (E, -5, 0), (E, W, 0), (E, W, .05), (E, -5, .05), (0, 0, 6, .03)); objs.append(m.build())

# --- chain-link fence
y0 = ground(183, 940)[1]; m = Mesh('prop_fence'); r = (.02, .3, .24, .6)
post = lambda x, y, h, w=.022: m.box(duct, x - w, y - w, 0, x + w, y + w, h, r)
post(E - .05, y0, 1.7, .028); post(E - .05, W - .06, 1.66)
for z in (.09, .9, 1.62): m.box(duct, E - .065, y0, z, E - .035, W, z + .035, r)
m2 = Mesh('prop_fence_mesh'); L = W - y0; fm = m2; m2.quad(link, (E - .05, W, .08), (E - .05, y0, .08), (E - .05, y0, 1.64), (E - .05, W, 1.64), (0, 0, L / .22, 1.56 / .22), 1); objs += [m.build(), m2.build()]

# --- air-conditioning units on rusty brackets
m = Mesh('prop_ac')
for v in (296, 424):
    x, z = wall(114, v, W - .2); w, h, d = .66, .60, .26; m.at(x - w / 2, W - .06 - d, z - h / 2)
    m.box(ac, 0, 0, 0, w, d, h, (0, .345, .75, 1), (.75, .345, 1, 1), (.02, .02, .7, .3), skip='b')
    for bx in (.1, w - .14): m.box(ac, bx, .02, -.05, bx + .04, d + .06, 0, (0, .02, .1, .1)); m.box(ac, bx, d, -.28, bx + .04, d + .06, 0, (0, .02, .1, .3)); m.quad(ac, (bx + .02, .04, -.05), (bx + .02, d + .04, -.28), (bx + .02, d + .04, -.22), (bx + .02, .1, -.05), (0, 0, .3, .05)); m.quad(ac, (bx + .02, .1, -.05), (bx + .02, d + .04, -.22), (bx + .02, d + .04, -.28), (bx + .02, .04, -.05), (0, 0, .3, .05))
objs.append(m.build())

# --- ventilation duct: eight-sided body with a tapered mouth, two cowls on top
m = Mesh('prop_duct'); YF = W - .62; x0, zb = wall(446, 420, YF); x1 = wall(590, 420, YF)[0]; h = .60; zt = zb + h; c = .22
m.quad(duct, (x0, YF, zb + .1), (x1 - .25, YF, zb + .1), (x1 - .25, YF, zt - .1), (x0, YF, zt - .1), (0, .27, 1, 1), .8)
m.quad(duct, (x0, YF, zt - .1), (x1 - .25, YF, zt - .1), (x1 - .25, YF + c, zt), (x0, YF + c, zt), (0, .85, 1, 1)); m.quad(duct, (x0, YF + c, zt), (x1, YF + c, zt), (x1, W, zt), (x0, W, zt), (0, .5, 1, .9))
m.quad(duct, (x1 - .25, YF, zb + .1), (x1, YF + .3, zb + .1), (x1, YF + .3, zt - .1), (x1 - .25, YF, zt - .1), (.75, .3, 1, .95)); m.quad(duct, (x1, YF + .3, zb), (x1, W, zb), (x1, W, zt), (x1, YF + .3, zt), (.5, .3, .8, 1))
m.quad(duct, (x0, W, zb), (x1, W, zb), (x1, YF + .3, zb), (x0, YF + .12, zb), (.3, .02, 1, .24)); m.quad(duct, (x0, YF + .12, zb), (x1, YF + .3, zb), (x1 - .25, YF, zb + .1), (x0, YF, zb + .1), (.3, .1, 1, .24))
xm = x0 - .5; m.quad(duct, (xm, W - .25, zb + .28), (x0, YF, zb + .1), (x0, YF, zt - .1), (xm, W - .25, zt - .02), (0, .02, .24, .24))   # louvred mouth
m.poly(duct, [(xm, W - .25, zt - .02), (x0, YF, zt - .1), (x0, YF + c, zt), (xm - .25, W - .02, zt - .12)], [(0, .6), (.25, .4), (.3, .8), (.05, .8)])
m.poly(duct, [(xm - .25, W - .02, zt - .12), (xm - .1, W - .02, zb + .3), (xm, W - .25, zb + .28), (xm, W - .25, zt - .02)], [(.5, .9), (.5, .4), (.7, .4), (.7, .9)])
m.poly(duct, [(xm - .1, W, zb + .3), (x0, W, zb), (x0, YF + .12, zb), (x0, YF, zb + .1), (xm, W - .25, zb + .28)], [(.3, .1), (.6, .1), (.6, .2), (.5, .24), (.3, .22)])
a = x0 + .42; m.box(duct, a, YF + .15, zt, a + .5, YF + .6, zt + .42, (.3, .3, .6, .7), (0, .02, .24, .24), (.3, .1, .8, .2)); m.quad(duct, (a, YF + .148, zt + .03), (a + .5, YF + .148, zt + .03), (a + .5, YF + .148, zt + .4), (a, YF + .148, zt + .4), (0, .02, .24, .24))
a = x0 + 1.3; m.poly(duct, [(a, YF + .15, zt), (a + .8, YF + .15, zt), (a + .8, YF + .15, zt + .28), (a + .6, YF + .15, zt + .46), (a + .18, YF + .15, zt + .46), (a, YF + .15, zt + .3)], [(0, .3), (.5, .3), (.5, .6), (.4, .75), (.1, .75), (0, .6)])
m.quad(duct, (a, YF + .7, zt), (a, YF + .15, zt), (a, YF + .15, zt + .3), (a, YF + .7, zt + .3), (.35, .02, .7, .24)); m.quad(duct, (a + .18, YF + .15, zt + .46), (a + .6, YF + .15, zt + .46), (a + .6, YF + .7, zt + .46), (a + .18, YF + .7, zt + .46), (.5, .5, .8, .8)); m.quad(duct, (a, YF + .15, zt + .3), (a + .18, YF + .15, zt + .46), (a + .18, YF + .7, zt + .46), (a, YF + .7, zt + .3), (.5, .5, .7, .8))
objs.append(m.build())

# --- wall light
m = Mesh('prop_walllight'); lx, lz = wall(364, 455, W - .12); G = (.945, .01, .995, .055)
m.poly(prop, [(lx - .13, W, lz - .1), (lx - .13, W - .22, lz - .08), (lx - .13, W - .12, lz + .1), (lx - .13, W, lz + .1)], [(.6, .1), (.7, .1), (.7, .2), (.6, .2)])
m.quad(prop, (lx - .13, W - .22, lz - .08), (lx + .13, W - .22, lz - .08), (lx + .13, W - .12, lz + .1), (lx - .13, W - .12, lz + .1), G); m.quad(prop, (lx - .13, W - .12, lz + .1), (lx + .13, W - .12, lz + .1), (lx + .13, W, lz + .1), (lx - .13, W, lz + .1), (.6, .1, .7, .2))
m.quad(prop, (lx - .13, W, lz - .1), (lx + .13, W, lz - .1), (lx + .13, W - .22, lz - .08), (lx - .13, W - .22, lz - .08), G); wl = m.build(); objs.append(wl)

# --- skips
def bin_(name, x, y, rot, open_):
    m = Mesh(name).at(x, y, 0, rot); w, d, h = 1.74, .98, 1.12; k = 1.0; q = lambda *a, **b: m.quad(skip, *a, **b)
    q((0, 0, .04), (w, 0, .04), (w, 0, h), (0, 0, h), (0, .5, 1, 1), .5); q((0, d, .04), (0, 0, .04), (0, 0, h), (0, d, h + .1), (.63, .5, .66, .84), .5); q((w, 0, .04), (w, d, .04), (w, d, h + .1), (w, 0, h), (.63, .5, .66, .84), .5); q((w, d, .04), (0, d, .04), (0, d, h + .1), (w, d, h + .1), (0, .5, 1, .84))
    m.box(skip, -.05, -.05, h - .08, w + .05, 0, h + .01, (0, .945, 1, 1), bottom=(0, .97, .2, .99)); m.box(skip, -.05, 0, h - .06, 0, d, h + .03, (0, .945, .2, 1)); m.box(skip, w, 0, h - .06, w + .05, d, h + .03, (0, .945, .2, 1))
    if open_:                                   # heaped rubbish under a propped lid
        P = [[(w * i / 6, d * j / 3, h - .06 + (.16 * random.random() + .1) * (0 < i < 6) * (0 < j) + .03 * j) for j in range(4)] for i in range(7)]
        for i in range(6):
            for j in range(3): m.poly(skip, [P[i][j], P[i+1][j], P[i+1][j+1], P[i][j+1]], [(.5 + .5 * a / 6, .5 * b / 3) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))])
        hz, tz = h + .1, h + .43; L = [(-.04, d, hz + .06), (w + .04, d, hz + .08), (w + .04, .1, tz), (-.04, .1, tz)]
    else: hz = h + .12; L = [(-.04, d, hz), (w + .04, d, hz), (w + .04, -.06, h + .03), (-.04, -.06, h + .03)]
    T = [(p[0], p[1], p[2] + .035) for p in L]; q(T[3], T[2], T[1], T[0], (0, 0, .49, .5)); q(*L, (.05, .05, .45, .4)); q(L[3], L[2], T[2], T[3], (0, 0, .49, .02)); q(L[0], L[3], T[3], T[0], (0, 0, .3, .02))
    return m.build()
bx, by = ground(503, 828); objs += [bin_('prop_skip_open', bx, by, -9, True), bin_('prop_skip_shut', bx + 1.95, by - .12, -5, False)]

# --- bin bags: squashed low-poly blobs with a tied neck
m = Mesh('prop_binbags')
for (u, v), s in (((522, 834), .20), ((569, 829), .215)):
    x, y = ground(u, v); m.at(x, y, 0, random.uniform(0, 360)); R_ = [(.0, .8), (.35, 1.06), (.8, .9), (1.2, .55), (1.45, .16), (1.62, .3)]; N = 8; J = [[random.uniform(.88, 1.12) for _ in range(N)] for _ in R_]
    P = lambda i, j: (R_[i][1] * s * J[i][j % N] * math.cos(j * 2 * math.pi / N), R_[i][1] * s * J[i][j % N] * math.sin(j * 2 * math.pi / N), R_[i][0] * s)
    for i in range(5):
        for j in range(N): m.poly(prop, [P(i, j), P(i, j+1), P(i+1, j+1), P(i+1, j)], [(.52 + .4 * a / N, .03 + .42 * b / 5) for a, b in ((j, i), (j+1, i), (j+1, i+1), (j, i+1))])
objs.append(m.build(smooth=True, weld=True))

# --- pallet, box, pizza
x, y = ground(203, 868); m = Mesh('prop_pallet').at(x, y, 0, -4); wo = lambda a, b: (.02, a, .47, b)
for i in range(3):
    for j in range(3): m.box(prop, .44 * i, .4 * j, 0, .44 * i + .12, .4 * j + .1, .1, (.05, .55, .14, .62))
    m.box(prop, .44 * i, 0, .1, .44 * i + .12, .9, .12, (.02, .6, .1, .95))
for j in range(6): m.box(prop, 0, .165 * j, .12, 1.0, .165 * j + .09, .145, (.02, .52, .03, .98), top=(.03 + .065 * j, .52, .09 + .065 * j, .98))
objs.append(m.build())
x, y = ground(246, 841, .145); m = Mesh('prop_box').at(x, y, .147, -4); m.box(prop, 0, 0, 0, .46, .42, .41, (.5, .5, 1, 1), (.52, .5, .9, 1), (.55, .5, .95, .8)); objs.append(m.build())
x, y = ground(288, 879); m = Mesh('prop_pizza').at(x, y, 0, 24); m.box(prop, -.2, -.2, 0, .2, .2, .045, (.52, .6, .9, .64), top=(.005, .005, .495, .495)); objs.append(m.build())

# --- graffiti, tag, weeds, hanging moss (all cards, 1-2 cm off the surface)
def decal(name, M_, u0, v0, u1, v1, cut=.5): m = Mesh(name); a, zt = wall(u0, v0); b, _ = wall(u1, v0); zb = wall(u0, v1)[1]; m.quad(M_, (a, W - .015, zb), (b, W - .015, zb), (b, W - .015, zt), (a, W - .015, zt), cut=cut); return m.build()
objs += [decal('decal_gulls', graf, 22, 604, 314, 790), decal('decal_tag', tag, 460, 548, 548, 640)]
m = Mesh('prop_weeds')
for i, (u, s) in enumerate([(12, .62), (52, .55), (88, .8), (112, .62), (140, .85), (168, .7), (200, .5), (222, .3), (296, .38), (312, .32), (338, .62), (368, .72), (392, .55), (407, .3)]):
    x = wall(u, 800)[0]; k = i % 4; y = W - .03 - .02 * (i % 3); w = s * random.uniform(.5, .75); m.quad(leaf, (x - w / 2, y, 0), (x + w / 2, y, 0), (x + w / 2, y, s), (x - w / 2, y, s), (k * .25 + .005, .505, k * .25 + .245, .995))
def moss(x, y, z, w, h, k): m.quad(leaf, (x, y, z - h), (x + w, y, z - h), (x + w, y, z), (x, y, z), (k * .25 + .005, .01, k * .25 + .245, .495))
moss(x0 - .25, YF + .3, zb + .06, .7, .62, 0); moss(x0 + .5, YF + .25, zb + .03, .8, .7, 1); moss(x0 + 1.5, YF + .35, zb + .03, .5, .45, 0); a, z = wall(100, 462, W - .1); moss(a, W - .12, z, .4, .42, 1); objs.append(m.build())

# --- far tower and tree
def far(u, v, d): x = (u - 360) / F_ * d; return x * C43 + d * S43, -x * S43 + d * C43, 1.6 + (640 - v) / F_ * d
x, y, z = far(655, 432, 230); m = Mesh('far_tower').at(x, y, 0, -20); m.box(tower, -8, -8, 0, 8, 8, z - 1.6, (0, 0, .83, 2.75), skip='bd', cut=12); m.box(tower, -5, -5, z - 1.6, 5, 5, z + 1, (0, .3, 1, .42), skip='bd'); objs.append(m.build())
x, y, z = far(738, 300, 27); m = Mesh('tree_plane').at(x, y, 0)
m.box(prop, -.16, -.16, 0, .16, .16, 4.2, (.02, .52, .12, .98), skip='td')
for i in range(5): r, q = 2.2, math.radians(36 * i + 40); dx, dy = math.cos(q) * r, math.sin(q) * r; o = random.uniform(-.8, .8); m.quad(leaf, (-dx + o, -dy, 2.6 + i * .5), (dx + o, dy, 2.6 + i * .5), (dx + o, dy, 6.6 + i * .75), (-dx + o, -dy, 6.6 + i * .75), (.505, .005, .995, .495))
objs.append(m.build())

# --- lights that belong to this yard: the wall light, and the street lamp behind the camera
def light(kind, name, loc, e, col, **k):
    l = bpy.data.lights.new(name, kind); l.energy = e; l.color = col; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new(name, l); o.location = loc; bpy.context.collection.objects.link(o); return o
o = light('SPOT', 'wall_light', (lx, W - .55, lz - .1), 9, (1, .95, .50), spot_size=math.radians(120), spot_blend=1, shadow_soft_size=.08); o.rotation_euler = (math.radians(12), 0, 0)
light('POINT', 'wall_fill', (lx, W - 2.3, 1.6), 24, (1, .96, .52), shadow_soft_size=.5); light('POINT', 'street_lamp', (0.4, -2.6, 5.6), 62, (1, .74, .24), shadow_soft_size=.4); light('POINT', 'street_lamp_2', (14, -2, 5.6), 70, (1, .8, .42), shadow_soft_size=.4)
wl.visible_shadow = False
for o in objs:
    if o.name.startswith(('prop_fence', 'prop_weeds', 'decal')): o.visible_shadow = False; o.visible_diffuse = False
bake(objs)
cam = bpy.data.cameras.new('ref'); cam.sensor_fit = 'VERTICAL'; cam.angle = 2 * math.atan(640 / F_); co = bpy.data.objects.new('ref_camera', cam); co.location = (0, 0, 1.6); co.rotation_euler = (math.radians(90), 0, -math.asin(S43)); bpy.context.collection.objects.link(co); bpy.context.scene.camera = co
os.makedirs(HERE + '/blend', exist_ok=True); bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=HERE + '/blend/shot_f.blend')
export(objs, os.path.normpath(HERE + '/../../assets/yard/yard.glb')); print('LAMP', lx, W, lz, 'XE', XE)
