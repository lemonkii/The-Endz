"""Street props and landmark sheets for the whole London map. All signs, adverts and names are invented."""
from streetlib import *
def cell(q, em, x, y, w, h, im, glow=0): q[y:y + h, x:x + w] = cv2.resize(im.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA); em[y:y + h, x:x + w] = glow
def flatc(w, h, rgb, a=.8, b=.3, src='Paper001'): return ph(src, w, h, rgb, a, b)
PS = lambda w, h, rgb, a=.8, b=.35: tint(crop(photo('sandstone_blocks_05'), 0, 0, w / 420, h / 420, w, h), rgb, a, b)
# --- one 512 board for the street props; alpha marks what glows
q = np.zeros((512, 512, 3), np.float32) + .1; em = np.zeros((512, 512), np.float32)
s = Wall(.9, 2.4, 106, flatc(96, 256, (150, 26, 22)))                                                                   # phone box side: eight rows of panes, lit from inside
for r_ in range(8):
    for c_, (x, w) in enumerate(((.13, .1), (.26, .38), (.67, .1))): s.fill(x, .42 + r_ * .19, x + w, .57 + r_ * .19, np.ones((4, 4, 3), np.float32) * np.array((236, 206, 150)) / 255 * (1.05 - .05 * (7 - r_)), 1.)
s.fill(.1, 2.05, .8, 2.2, (236, 226, 200), 1.); s.text(.45, 2.125, 'TELEPHONE', 'arialbd.ttf', .115, (40, 30, 28)); s.dark(0, 0, .9, .3, .6); cell(q, em, 0, 0, 96, 256, s.im); em[0:256, 0:96] = cv2.resize(s.em, (96, 256), interpolation=cv2.INTER_NEAREST)
def ad(x, title, sub, bg, fg, art):
    p = Image.new('RGB', (128, 256), bg); d = ImageDraw.Draw(p); art(d); d.text((64, 178), title, font=F('impact.ttf', 30), fill=fg, anchor='mm', align='center'); d.text((64, 226), sub, font=F('arialbd.ttf', 11), fill=fg, anchor='mm', align='center'); d.rectangle((0, 0, 127, 255), outline=(30, 30, 34), width=5); cell(q, em, x, 0, 128, 256, arr(p), 1)
ad(96, 'MUSTN\'T\nGRUMBLE', 'Tea. It won\'t fix it.', (196, 92, 40), (255, 238, 206), lambda d: (d.rounded_rectangle((36, 50, 84, 104), 8, fill=(250, 240, 220)), d.arc((74, 58, 102, 92), 270, 90, fill=(250, 240, 220), width=7), d.ellipse((38, 46, 82, 58), fill=(120, 66, 30))))
ad(224, 'STILL\nRAINING', 'Coats from forty quid', (38, 62, 92), (232, 236, 240), lambda d: ([d.line((x, 20 + (x * 7) % 40, x - 8, 48 + (x * 7) % 40), fill=(120, 160, 200), width=3) for x in range(14, 126, 13)], d.pieslice((28, 60, 100, 130), 180, 360, fill=(220, 180, 60)), d.line((64, 92, 64, 134), fill=(230, 230, 230), width=4)))
p = Image.new('RGB', (96, 128), (54, 60, 72)); d = ImageDraw.Draw(p); d.rectangle((6, 6, 90, 122), fill=(206, 208, 206)); d.rectangle((6, 6, 90, 24), fill=(150, 30, 28)); d.text((48, 15), 'BUSES', font=F('arialbd.ttf', 13), fill=(240, 240, 240), anchor='mm'); [d.line((12, 34 + i * 8, 84 - (i * 13) % 30, 34 + i * 8), fill=(70, 70, 76), width=2) for i in range(11)]; cell(q, em, 352, 0, 96, 128, arr(p))
p = Image.new('RGB', (64, 64), (168, 28, 26)); d = ImageDraw.Draw(p); d.rectangle((8, 14, 56, 50), fill=(236, 232, 226)); d.text((32, 24), 'BUS', font=F('arialbd.ttf', 16), fill=(168, 28, 26), anchor='mm'); d.text((32, 40), 'eventually', font=F('arial.ttf', 9), fill=(40, 40, 44), anchor='mm'); cell(q, em, 448, 0, 64, 64, arr(p))
b = flatc(64, 64, (150, 24, 20), 1, .4); b[14:20, 14:50] = .04; b[26:46, 20:44] = (.86, .84, .78); b[30:42:3, 23:41] = .3; cell(q, em, 448, 64, 64, 64, b)     # post box
for k, x in enumerate((352, 400)):                                                                                       # signals: red showing, green showing
    p = Image.new('RGB', (48, 128), (16, 16, 18)); d = ImageDraw.Draw(p); C = ((44, 12, 11), (44, 31, 9), (9, 32, 22))      # all dark: js/signals.js lights them
    for i, c in enumerate(C): d.ellipse((9, 8 + i * 38, 39, 38 + i * 38), fill=c); 
    cell(q, em, x, 128, 48, 128, arr(p))
b = np.zeros((128, 32, 3), np.float32); b[:] = .07; b[(np.arange(128) // 21) % 2 == 0] = (.80, .80, .78); cell(q, em, 448, 128, 32, 128, b); cell(q, em, 480, 128, 32, 128, flatc(32, 128, (34, 34, 38), 1, .4))      # zebra-crossing pole, black iron
def binf(w, h, rgb, txt, src='painted_metal_shutter'):
    a = grime(flatc(w, h, rgb, .8, .4), 3, .5, 30); a[int(h * .16):int(h * .19)] *= .4; a[int(h * .93):] *= .4; p, d = D(a); d.rounded_rectangle((w * .25, h * .32, w * .75, h * .55), 3, fill=(206, 204, 196)); d.text((w / 2, h * .435), txt, font=F('arialbd.ttf', 14), fill=(50, 50, 54), anchor='mm', align='center'); return arr(p)
cell(q, em, 0, 256, 80, 128, binf(80, 128, (46, 74, 52), '14B')); cell(q, em, 80, 256, 80, 128, binf(80, 128, (92, 60, 36), 'NOT\nPIZZA')); cell(q, em, 160, 256, 160, 128, rust(binf(160, 128, (70, 84, 94), 'FLATS 1-40'), 5, .3)); cell(q, em, 320, 256, 64, 64, flatc(64, 64, (40, 44, 42), 1, .4)); cell(q, em, 384, 256, 64, 64, flatc(64, 64, (128, 130, 134), 1, .4, 'metal_plate')); cell(q, em, 448, 256, 64, 64, flatc(64, 64, (150, 26, 22), .8, .3))
cell(q, em, 320, 320, 128, 64, ph('weathered_planks', 128, 64, (110, 76, 46), 1.1, .5)); cell(q, em, 448, 320, 64, 64, ph('concrete_wall_007', 64, 64, (128, 122, 114), 1, .4))
a = cv2.resize(cv2.imread('tex/ac_unit.png')[:, :, 2::-1].astype(np.float32) / 255, (128, 128)); cell(q, em, 0, 384, 128, 128, a); b = ph('grey_plaster_03', 128, 128, (26, 27, 30), 2.2, .2); cell(q, em, 128, 384, 128, 128, folds(b) if 0 else b); cell(q, em, 256, 384, 128, 128, ph('bark_brown_02' if os.path.exists('src_textures/bark_brown_02.jpg') else 'weathered_planks', 128, 128, (62, 50, 40), 1.4, .4, .5) if 0 else ph('weathered_planks', 128, 128, (58, 48, 40), 1.4, .4))
b = np.ones((64, 64, 3), np.float32) * (1, .84, .55); cell(q, em, 384, 384, 64, 64, b, 1); b = np.ones((64, 64, 3), np.float32) * (1, .62, .10); cell(q, em, 448, 384, 64, 64, b, 1); b = np.zeros((64, 128, 3), np.float32); xx = (np.arange(128)[None, :] + np.arange(64)[:, None]) // 16 % 2 == 0; b[:] = (.80, .78, .74); b[xx] = (.66, .10, .07); cell(q, em, 384, 448, 128, 64, grime(b, 5, .4, 20))
finish(np.clip(q, 0, 1), 'lit_props_l', 512, alpha=1 - em)
# --- Tower Bridge: one face of a tower, 22 m wide and 29 m high, above the road arch
s = Wall(22, 29, 24, PS(528, 696, (176, 164, 142))); r = np.random.default_rng(1)
def gothic(x, z, w, h, lit):
    s.fill(x - .18, z - .2, x + w + .18, z + h * .8, (196, 184, 160)); s.draw(lambda d: (d.pieslice((s.X(x - .18), s.Z(z + h + .25), s.X(x + w + .18), s.Z(z + h * .55)), 180, 360, fill=(196, 184, 160)), d.pieslice((s.X(x), s.Z(z + h), s.X(x + w), s.Z(z + h * .6)), 180, 360, fill=(230, 180, 90) if lit else (36, 36, 46)))); s.fill(x, z, x + w, z + h * .8, (230, 180, 90) if lit else (36, 36, 46), 1. if lit else 0.); s.fill(x + w / 2 - .06, z, x + w / 2 + .06, z + h, (120, 112, 98)); s.fill(x, z + h * .45, x + w, z + h * .45 + .12, (120, 112, 98))
for f, (z, h, n) in enumerate(((1.6, 5.6, 3), (9.6, 5.2, 3), (17.6, 5.0, 5))):
    w = 1.7 if n == 3 else 1.3
    for i in range(n): x = 11 + (i - (n - 1) / 2) * (w + .75) - w / 2; gothic(x, z, w, h, r.random() < .55)
    for x in (4.4, 16.4): gothic(x, z + .8, 1.2, h * .7, r.random() < .3)
    s.fill(0, z + h + 1.0, 22, z + h + 1.5, (200, 188, 164)); s.im[s.Z(z + h + 1.0):s.Z(z + h + .8)] *= .6
for x in (3.3, 18.3): s.fill(x, 0, x + .4, 27, (196, 184, 160))
s.fill(0, 25.4, 22, 26.2, (204, 192, 168)); [s.fill(i * 1.1, 26.2, i * 1.1 + .62, 27.6, (186, 174, 150)) for i in range(20)]; [s.fill(i * 1.1 + .62, 26.4, i * 1.1 + 1.1, 27.4, (92, 86, 78)) for i in range(20)]; s.fill(0, 27.6, 22, 29, (190, 178, 154)); s.im = drips(s.im, 3, 40, .3, 0, (.2, .17, .14)); s.save('lit_tb_face', (512, 672))
# --- plain bridge stone
finish(tile(grime(PS(512, 512, (170, 158, 136)), 3, .3, 120)), 'tb_stone', 512)
# --- blue and white ironwork, cut out: walkway lattice on top, chain below, railing at the foot
q = np.zeros((512, 512, 3), np.float32) + (.30, .46, .60); a = np.zeros((512, 512), np.float32); p = Image.new('L', (512, 512), 0); d = ImageDraw.Draw(p)
d.rectangle((0, 0, 511, 20), fill=255); d.rectangle((0, 150, 511, 200), fill=255); d.rectangle((0, 84, 511, 92), fill=255)
for i in range(0, 512, 64): d.line((i, 16, i + 64, 154), fill=255, width=9); d.line((i + 64, 16, i, 154), fill=255, width=9); d.rectangle((i - 4, 0, i + 4, 200), fill=255)
d.rectangle((0, 212, 511, 236), fill=255); d.rectangle((0, 348, 511, 372), fill=255)
for i in range(0, 512, 128): d.line((i, 224, i + 128, 360), fill=255, width=16); d.line((i + 128, 224, i, 360), fill=255, width=16); d.rectangle((i - 7, 212, i + 7, 372), fill=255)
d.rectangle((0, 384, 511, 396), fill=255); d.rectangle((0, 494, 511, 511), fill=255); [d.rectangle((i, 384, i + 8, 511), fill=255) for i in range(0, 512, 32)]; [d.ellipse((i + 10, 420, i + 30, 440), outline=255, width=5) for i in range(0, 512, 32)]
a = np.asarray(p).astype(np.float32) / 255; q[150:200] = (.78, .80, .80); q[158:192] = (.32, .48, .62); q[212:236] = (.74, .78, .80); q[348:372] = (.74, .78, .80); q[384:396] = (.80, .82, .82); q *= (.85 + .3 * noise(512, 512, 30, 3))[..., None]; finish(np.clip(q, 0, 1), 'cut_tb_iron', 512, alpha=a)
# --- the Shard: 72 storeys of pale glass, some lit
q = np.zeros((1024, 256, 3), np.float32); y = np.linspace(0, 1, 1024)[:, None]; q[:] = np.array((.070, .090, .125)) * (1.5 - .5 * y)[..., None]; em = np.zeros((1024, 256), np.float32) + .35; r = np.random.default_rng(5)
for f in range(76):
    y1 = 1024 - int(f * 13.4); y0 = y1 - 13; k = .75 if 2 < f < 28 else .32 if f < 52 else .5 if f < 66 else .15; x = 0
    if y0 < 0: break
    while x < 256:
        w = int(r.integers(5, 26))
        if r.random() < k * .55: c = np.array([(236, 214, 164), (226, 226, 214), (214, 190, 140)][r.integers(0, 3)]) / 255 * r.uniform(.45, 1.); q[y0 + 3:y1 - 2, x:x + w] = c; em[y0 + 3:y1 - 2, x:x + w] = 1
        x += w
    q[y1 - 2:y1] *= .55
q[:, ::16] *= .7; q[:110] = q[:110] * .5 + np.array((.62, .66, .84)) * (1 - y[:110])[..., None] * .7; em[:110] = .9; finish(np.clip(q, 0, 1), 'lit_shard', (256, 1024), alpha=1 - em)
# --- the Cheesegrater: braced glass front with a zigzag of steel
r = np.random.default_rng(9); q = np.zeros((1024, 256, 3), np.float32) + (.06, .075, .10); em = np.zeros((1024, 256), np.float32) + .3
for f in range(48):
    y1 = 1024 - f * 21; x = 0
    while x < 256:
        w = int(r.integers(8, 40))
        if r.random() < .42: q[y1 - 15:y1 - 4, x:x + w] = np.array((230, 220, 186)) / 255 * r.uniform(.5, 1); em[y1 - 15:y1 - 4, x:x + w] = 1
        x += w
p, d = D(q); [(d.line((0, 1024 - i * 146, 256, 1024 - i * 146 - 146), fill=(150, 146, 120), width=7), d.line((256, 1024 - i * 146, 0, 1024 - i * 146 - 146), fill=(150, 146, 120), width=7), d.line((0, 1024 - i * 146, 256, 1024 - i * 146), fill=(120, 118, 110), width=5)) for i in range(8)]; finish(arr(p), 'lit_grater', (256, 1024), alpha=1 - em)
# --- Westminster: gothic wall, 20 m by 20 m
s = Wall(20, 20, 26, PS(520, 520, (176, 150, 104)))
for i in range(5):
    for f in range(3): z = 1.4 + f * 6.2; x = i * 4 + 1.1; s.fill(x - .15, z - .2, x + 1.95, z + 4.7, (196, 170, 118)); [s.fill(x + k * .62, z, x + k * .62 + .5, z + 4.2, (240, 190, 100) if (i * 3 + f + k) % 4 == 0 else (48, 42, 46), 1. if (i * 3 + f + k) % 4 == 0 else 0.) for k in range(3)]; s.fill(i * 4, z + 4.9, i * 4 + 4, z + 5.4, (200, 174, 122))
    s.fill(i * 4 - .25, 0, i * 4 + .35, 20, (206, 180, 128)); s.im[s.Z(20):s.Z(0), s.X(i * 4 + .35):s.X(i * 4 + .6)] *= .6
s.soot(3, .25); s.em = np.maximum(s.em, .10); s.save('lit_gothic', 512)
# --- Elizabeth Tower: clock storey, 12 m wide and 16 m high
s = Wall(12, 16, 32, PS(384, 512, (190, 160, 106))); s.em[:] = .12
def clock(d): c = (s.X(6), s.Z(8)); R_ = s.X(4.1); d.ellipse((c[0] - R_, c[1] - R_, c[0] + R_, c[1] + R_), fill=(40, 34, 30)); R2 = s.X(3.8); d.ellipse((c[0] - R2, c[1] - R2, c[0] + R2, c[1] + R2), fill=(250, 240, 206)); [d.line((c[0] + math.sin(t) * R2 * .74, c[1] - math.cos(t) * R2 * .74, c[0] + math.sin(t) * R2 * .95, c[1] - math.cos(t) * R2 * .95), fill=(30, 28, 34), width=5) for t in np.arange(12) * math.pi / 6]; d.ellipse((c[0] - R2 * .7, c[1] - R2 * .7, c[0] + R2 * .7, c[1] + R2 * .7), outline=(60, 56, 60), width=2); [d.line((c[0], c[1], c[0] + math.sin(t) * R2 * l, c[1] - math.cos(t) * R2 * l), fill=(24, 24, 34), width=w) for t, l, w in ((-1.68, .5, 9), (4.92, .86, 6))]
s.draw(clock); yy, xx = np.mgrid[:s.h, :s.w]; s.em[(xx - s.X(6)) ** 2 + (yy - s.Z(8)) ** 2 < s.X(3.8) ** 2] = .9
for x in (0, 11.2): s.fill(x, 0, x + .8, 16, (216, 186, 124), .15)
s.fill(0, 13.2, 12, 14, (222, 192, 128), .2); s.fill(0, 2.4, 12, 3.1, (222, 192, 128), .2); s.save('lit_clock', (384, 512))
# --- gilt roof of the clock tower
q = PS(128, 256, (92, 84, 74)); q[::32] = (.72, .56, .26); q[:, ::21] = (.66, .52, .26); q[200:230, 30:98] = (.95, .78, .42); finish(np.clip(q, 0, 1), 'gilt_roof', (128, 256))

import runpy; runpy.run_path(HERE + '/textures_tree.py') if os.path.exists(HERE + '/tex/lit_props_l.png') else None      # leaves and bark come from here
