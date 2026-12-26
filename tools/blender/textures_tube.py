"""Pictures for the Underground and London Bridge station: photo bases (CC0), tinted, worn, lettered, shrunk to 256 colours. python textures_tube.py"""
from texlib import *
rng = np.random.default_rng(4); C = 256; S = np.zeros((C * 4, C * 4, 3), np.float32); F = lambda n, s: ImageFont.truetype(FONTS + n, s)
def new(col, w=C, h=C): p = Image.new('RGB', (w, h), col); return p, ImageDraw.Draw(p)
def T(d, xy, s, f, z, c, a='mm'): d.text(xy, s, font=F(f, z), fill=c, anchor=a)
def put(i, p, wear=.3, seed=0):
    a = arr(p) if isinstance(p, Image.Image) else p; n = noise(C, C, 40, seed + i, 4); a = mul(a, smooth(n, .3, .95), wear * .7); a = np.clip(a + (rng.random((C, C, 1)).astype(np.float32) - .5) * .035, 0, 1); y, x = i // 4 * C, i % 4 * C; S[y:y + C, x:x + C] = a
steel = tint(crop(photo('metal_plate'), .1, .1, .5, .5, C, C), (150, 152, 154), .9)
# 0 ticket machine
a = tint(crop(photo('blue_metal_plate'), .1, .1, .5, .5, C, C), (52, 66, 92), .9); p = pil(a); d = ImageDraw.Draw(p); d.rectangle((14, 10, 242, 44), fill=(214, 162, 40)); T(d, (128, 27), 'TICKETS & REGRETS', 'arialbd.ttf', 20, (20, 20, 24)); d.rectangle((26, 56, 160, 150), fill=(10, 14, 22)); d.rectangle((32, 62, 154, 144), fill=(30, 74, 130))
for k, s in enumerate(('Single', 'Return', 'Somewhere else')): d.rectangle((38, 68 + k * 25, 148, 88 + k * 25), fill=(222, 226, 230)); T(d, (93, 78 + k * 25), s, 'arialbd.ttf', 13, (20, 40, 80))
d.rectangle((176, 60, 232, 84), fill=(16, 16, 18)); T(d, (204, 72), 'CARDS', 'arialbd.ttf', 13, (230, 200, 70)); d.rectangle((176, 96, 232, 110), fill=(20, 20, 22)); d.rectangle((176, 122, 232, 150), fill=(190, 192, 194)); [d.rectangle((182 + i * 16, 126 + j * 8, 192 + i * 16, 131 + j * 8), fill=(40, 42, 46)) for i in range(3) for j in range(3)]
d.rectangle((40, 178, 216, 222), fill=(14, 14, 16)); d.rectangle((48, 184, 208, 206), fill=(40, 40, 44)); put(0, drips(arr(p), 3, 18, .35), .4)
# 1 barrier side, 2 map, 3-6 adverts
p = pil(steel); d = ImageDraw.Draw(p); d.rectangle((0, 0, 255, 30), fill=(196, 150, 34)); d.rectangle((14, 60, 100, 150), fill=(24, 26, 30)); d.ellipse((34, 80, 80, 126), fill=(240, 206, 60)); T(d, (57, 103), 'TAP', 'ariblk.ttf', 15, (20, 20, 20)); d.polygon([(150, 80), (210, 105), (150, 130)], fill=(60, 220, 100)); put(1, rust(arr(p), 5, .25), .4)
p, d = new((236, 234, 224)); T(d, (128, 22), 'THE LOOP', 'ariblk.ttf', 24, (24, 40, 80)); P = [(40, 96), (40, 150), (88, 192), (140, 206), (212, 192), (220, 128), (190, 74), (112, 62)]; N = ['Bank', 'Cannon St', 'Monument', 'London Bridge', 'Bermondsey', 'Tower Hill', 'Aldgate East', 'Aldgate']
d.line(P + [P[0]], fill=(214, 120, 30), width=9, joint='curve'); [d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(250, 250, 246), outline=(20, 20, 24), width=3) for x, y in P]
for (x, y), n, o in zip(P, N, ((12, -14), (12, 0), (0, 18), (0, 18), (-34, 18), (-46, 0), (0, -16), (0, -16))): T(d, (x + o[0], y + o[1]), n, 'arialbd.ttf', 11, (24, 30, 50), 'lm' if o[0] > 0 else 'mm')
T(d, (128, 244), 'Not to scale. Nor on time.', 'ariali.ttf', 13, (80, 80, 90)); put(2, p, .2)
def bill(i, bg, lines, fr=None):
    p, d = new(bg); fr and d.rectangle((6, 6, 249, 249), outline=fr, width=5); [T(d, (128, y), t, f, s, c) for t, f, s, y, c in lines]; n = noise(C, C, 14, i * 7, 3); put(i, over(arr(p), (.8, .78, .72), smooth(n, .74, .78) * .5), .35, 30)
bill(3, (30, 74, 62), [('PIGEON', 'impact.ttf', 66, 52, (240, 226, 180)), ('THE MUSICAL', 'ariblk.ttf', 26, 104, (240, 180, 60)), ('"There were pigeons"', 'georgiai.ttf', 21, 156, (240, 240, 230)), ('two hours forty', 'arialbd.ttf', 17, 206, (240, 226, 180))], (240, 226, 180))
bill(4, (222, 214, 190), [('Tired?', 'georgiab.ttf', 54, 60, (40, 40, 60)), ('So is everyone.', 'georgiai.ttf', 26, 116, (40, 40, 60)), ('NOD', 'ariblk.ttf', 56, 172, (150, 40, 40)), ('mattresses', 'arialbd.ttf', 22, 218, (150, 40, 40))])
bill(5, (160, 34, 44), [('LEARN', 'impact.ttf', 58, 50, (250, 240, 220)), ('QUEUEING', 'impact.ttf', 58, 112, (250, 240, 220)), ('evening classes', 'arialbd.ttf', 21, 164, (250, 210, 120)), ('please form an orderly line', 'arial.ttf', 17, 212, (250, 240, 220))], (250, 210, 120))
bill(6, (34, 40, 84), [('SEEN IT?', 'ariblk.ttf', 42, 56, (250, 250, 250)), ('SAID IT?', 'ariblk.ttf', 42, 108, (240, 180, 50)), ('Regretted it?', 'arialbd.ttf', 28, 160, (250, 250, 250)), ('Text a friend instead', 'arial.ttf', 19, 212, (200, 210, 240))])
# 7 plain plates: cream, blue, red, dark; 8 plates: steel, yellow, grey, black
wearm = lambda col: tint(crop(photo('rusty_painted_metal'), .15, .15, .25, .25, 128, 128), col, .35, .1); q = np.zeros((C, C, 3), np.float32); q[:128, :128] = wearm((214, 206, 186)); q[:128, 128:] = wearm((30, 52, 104)); q[128:, :128] = wearm((158, 34, 30)); q[128:, 128:] = wearm((36, 38, 42)); put(7, q, .3)
q = np.zeros((C, C, 3), np.float32); q[:128, :128] = wearm((160, 162, 162)); q[:128, 128:] = wearm((226, 176, 34)); q[128:, :128] = wearm((104, 104, 102)); q[128:, 128:] = wearm((15, 15, 17)); put(8, q, .25)
# 9 seat cloth, as in the video: navy with red and violet blocks
f = crop(photo('cotton_jersey'), .1, .1, .5, .5, C, C).mean(2, keepdims=True); f = f / f.mean(); q = np.ones((C, C, 3), np.float32) * np.array((32, 34, 74)) / 255; g_ = np.random.default_rng(8)
for j in range(16):
    for i in range(16):
        v = (i * 3 + j * 5) % 8; col = {0: (150, 34, 44), 3: (92, 46, 110), 5: (44, 64, 128)}.get(v)
        if col: q[j * 16 + 2:j * 16 + 14, i * 16 + 2 + (j % 2) * 4:i * 16 + 13] = np.array(col) / 255
put(9, q * (.55 + .5 * f), .35)
# 10 car wall panel, 11 car floor, 12 ceiling panel with grille, 13 door inside
put(10, edge_dark(tint(crop(photo('white_rough_plaster'), 0, 0, .5, .5, C, C), (198, 192, 172), .4), .3, .03), .35); fl = tint(crop(photo('asphalt_02'), .1, .1, .5, .5, C, C), (84, 88, 84), .9); put(11, fl, .35)
p = pil(tint(crop(photo('white_rough_plaster'), .3, .3, .4, .4, C, C), (206, 202, 186), .4)); d = ImageDraw.Draw(p); [d.line([(20, y), (236, y)], fill=(70, 70, 66), width=4) for y in range(100, 160, 10)]; put(12, p, .3)
p = pil(tint(crop(photo('white_rough_plaster'), .2, .2, .4, .4, C, C), (190, 186, 168), .4)); d = ImageDraw.Draw(p); d.rectangle((0, 0, 6, 255), fill=(40, 40, 42)); d.rectangle((249, 0, 255, 255), fill=(40, 40, 42)); T(d, (128, 196), 'Do not lean', 'arialbd.ttf', 21, (170, 30, 30)); T(d, (128, 220), 'or do. See if we care', 'arial.ttf', 14, (60, 60, 60)); put(13, p, .4)
# 14 help point and fire bucket board, 15 bench slats
p, d = new((214, 214, 206)); d.ellipse((60, 30, 196, 166), fill=(30, 60, 130)); T(d, (128, 98), 'i', 'georgiab.ttf', 104, (250, 250, 250)); T(d, (128, 196), 'HELP POINT', 'ariblk.ttf', 25, (30, 60, 130)); T(d, (128, 226), '(somebody might)', 'ariali.ttf', 18, (60, 60, 60)); put(14, p, .4)
put(15, tint(crop(photo('brown_planks_03'), 0, 0, .5, .5, C, C), (112, 78, 48), 1), .3); finish(S, 'tube_bits', 1024)
# ---- wall tiles, 3 m x 3 m: cream, a dark dado, a green band at hand height
W = 512; t = tint(crop(photo('long_white_tiles'), 0, 0, 1, 1, W, W), (206, 196, 164), 1.1, .3); g = t.mean(2, keepdims=True) / t.mean(); col = lambda c: np.array(c, np.float32) / 255 * g
z = lambda m: int(W * (1 - m / 3)); t[z(.34):] = col((44, 60, 52))[z(.34):]; t[z(1.42):z(1.12)] = col((30, 92, 70))[z(1.42):z(1.12)]; t[z(1.47):z(1.42)] = col((40, 34, 28))[z(1.47):z(1.42)]; t[z(1.12):z(1.07)] = col((40, 34, 28))[z(1.12):z(1.07)]; t[z(2.92):z(2.72)] = col((30, 92, 70))[z(2.92):z(2.72)]
t = mul(t, smooth(noise(W, W, 90, 3, 5), .35, .95), .2); t = drips(t, 9, 40, .3); finish(t, 'tube_tile', 512)
f = tint(crop(photo('granite_tile'), 0, 0, 1, 1, W, W), (112, 106, 98), .9, .3); f = mul(f, smooth(noise(W, W, 70, 5, 5), .5, .85), .4); finish(f, 'tube_floor', 256)
# platform edge, 3 m along x 1 m deep: rough paving, yellow line, white nosing
e = tint(crop(photo('concrete_floor_worn_001'), 0, 0, .8, .4, 768, 256), (128, 122, 112), 1); yy = np.arange(256); wear = noise(256, 768, 24, 2, 4)
e = over(e, (.80, .60, .12), ((yy > 104) & (yy < 128))[:, None] * smooth(wear, .30, .42)); e = over(e, (.82, .80, .74), ((yy > 222))[:, None] * smooth(wear, .28, .40)); m = Image.new('L', (768, 256)); ImageDraw.Draw(m).text((384, 176), 'MIND THE GAP', font=F('ariblk.ttf', 62), fill=255, anchor='mm'); e = over(e, (.84, .82, .74), np.asarray(m).astype(np.float32) / 255 * smooth(wear, .34, .5)); finish(e, 'tube_edge', (384, 128))
# tunnel lining, 10 m along x once round: iron rings, soot, cables, one lamp
r_ = tint(crop(photo('metal_plate'), 0, 0, 1, 1, 1024, 512), (58, 52, 46), 1.2, .5); r_ = mul(r_, smooth(noise(512, 1024, 80, 7, 5), .4, .8), .6); r_ = rust(r_, 11, .25, 90)
for k in range(17): x = int(k * 64); r_[:, max(0, x - 3):x + 4] *= .42; r_[:, x + 4:x + 7] *= 1.4
for k in range(9): y = int(k * 64); r_[max(0, y - 2):y + 3] *= .5
for y, c in ((96, .10), (106, .14), (118, .08), (404, .12), (416, .09)): r_[y:y + 6] = np.array((c, c, c * .95)); r_[y:y + 1] *= 1.8
finish(r_, 'tube_ring', (512, 256)); G = np.ones((512, 512, 3), np.float32); finish(tint(crop(photo('concrete_debris'), 0, 0, 1, 1, 512, 512), (50, 44, 38), 1.2, .5), 'tube_ballast', 256)
# ---- the outside of a car, 15.2 m x 2.75 m, cut up in the model
W, H = 1024, 256; b = tint(crop(photo('rusty_painted_metal'), .1, .1, .3, .1, W, H), (196, 194, 186), .22, .1); n = noise(H, W, 60, 21, 5); px = lambda m: int((m + 7.6) / 15.2 * W); hz = lambda m: int(H * (1 - m / 2.75)); b[hz(.62):] = np.array((26, 42, 92)) / 255 * (b[hz(.62):].mean(2, keepdims=True) / .75); b[hz(.68):hz(.62)] = (.12, .12, .13)
for d_ in (-4.9, 0, 4.9): b[hz(2.12):, px(d_ - .75):px(d_ + .75)] = np.array((166, 30, 26)) / 255 * (b[hz(2.12):, px(d_ - .75):px(d_ + .75)].mean(2, keepdims=True) * .3 + .75); b[hz(2.12):, px(d_) - 1:px(d_) + 2] = .06; [b.__setitem__((slice(hz(2.12), None), slice(px(d_ + o) - 2, px(d_ + o) + 2)), .10) for o in (-.75, .75)]
b = mul(b, smooth(n, .3, .95), .24); b = drips(b, 5, 90, .3); p = pil(b); d = ImageDraw.Draw(p); T(d, (px(2.4), hz(.34)), 'UNDERGROUND', 'ariblk.ttf', 18, (220, 220, 214)); T(d, (px(-6.6), hz(.34)), '4 0 1 7', 'arialbd.ttf', 15, (220, 220, 214)); finish(arr(p), 'tube_car', (1024, 256))
# the driver's end, 2.8 x 2.75
p = pil(tint(crop(photo('rusty_painted_metal'), .1, .1, .2, .2, 512, 512), (166, 30, 26), .25)); d = ImageDraw.Draw(p); d.rectangle((0, 400, 511, 511), fill=(24, 38, 84)); d.rectangle((36, 96, 196, 270), fill=(14, 16, 20)); d.rectangle((316, 96, 476, 270), fill=(14, 16, 20)); d.rectangle((206, 84, 306, 400), outline=(90, 16, 14), width=6); d.rectangle((218, 100, 294, 270), fill=(16, 18, 22)); d.rectangle((36, 26, 476, 74), fill=(10, 10, 12)); T(d, (256, 51), 'ALL STATIONS  eventually', 'consolab.ttf', 27, (250, 170, 40)); [d.ellipse((x, 330, x + 56, 386), fill=(255, 246, 214)) for x in (50, 406)]; [d.ellipse((x, 334, x + 40, 374), fill=(180, 20, 20)) for x in (120, 350)]
finish(mul(arr(p), smooth(noise(512, 512, 60, 5), .3, .95), .25), 'tube_cab', 256)
# ---- lit: station names, signs, light panels, the next-train board
G = Image.new('RGB', (1024, 1024), (0, 0, 0)); d = ImageDraw.Draw(G)
for k, n in enumerate(('BANK', 'CANNON STREET', 'MONUMENT', 'LONDON BRIDGE', 'BERMONDSEY', 'TOWER HILL', 'ALDGATE EAST', 'ALDGATE')): y = k * 72; d.rectangle((0, y, 1023, y + 71), fill=(222, 214, 190)); d.rectangle((0, y + 8, 1023, y + 62), fill=(22, 60, 110)); T(d, (512, y + 36), n, 'ariblk.ttf', 42, (244, 240, 226))
d.rectangle((0, 576, 1023, 675), fill=(20, 54, 104)); d.rectangle((0, 666, 1023, 675), fill=(230, 150, 40)); T(d, (512, 621), 'UNDERGROUND', 'ariblk.ttf', 74, (246, 240, 222))
d.rectangle((0, 676, 511, 747), fill=(224, 170, 34)); T(d, (256, 711), 'WAY OUT', 'ariblk.ttf', 46, (22, 22, 24)); d.rectangle((512, 676, 1023, 747), fill=(24, 24, 28)); T(d, (768, 711), 'TRAINS', 'ariblk.ttf', 46, (246, 240, 222))
d.rectangle((0, 748, 511, 875), fill=(8, 8, 9)); [T(d, (18, 780 + j * 46), s, 'consolab.ttf', 32, (250, 160, 30), 'lm') for j, s in enumerate(('1 The Loop      1 min', '2 The Loop  4 min-ish'))]
d.rectangle((512, 748, 1023, 811), fill=(255, 246, 214)); d.rectangle((512, 812, 1023, 875), fill=(255, 238, 190)); d.rectangle((0, 876, 1023, 1023), fill=(20, 22, 26)); T(d, (512, 912), 'LONDON BRIDGE STATION', 'ariblk.ttf', 60, (246, 242, 230)); d.rectangle((0, 950, 1023, 1023), fill=(8, 8, 9)); [T(d, (20, 968 + j * 27), s, 'consolab.ttf', 25, (250, 170, 50), 'lm') for j, s in enumerate(('21:04 Brighton      14  On time, allegedly      21:09 Kent, all of it   3', '21:12 Croydon        8  Why?                   21:15 Somewhere wet    11'))]
# enamel that has been outdoors for thirty years
def worn(im, seed, k=1., joints=()):
    h, w = im.shape[:2]; ph_ = crop(photo('rusty_painted_metal'), .1, .1, .55 * w / 512, .55 * h / 512, w, h).mean(2); ph_ = ph_ / ph_.mean(); im = im * (1 + (ph_ - 1) * .5 * k)[..., None] * (.80 + .34 * noise(h, w, 90, seed, 4, (2, .7)))[..., None]
    im = drips(im, seed + 1, max(4, w // 14), .5 * k); im = mul(im, smooth(noise(h, w, 46, seed + 2, 5), .5, .92), .45 * k); im = rust(im, seed + 3, -.12 * k, 34) if k > .6 else im
    for x in joints: im[:, x:x + 2] *= .35; im[:, x + 2:x + 3] *= 1.25
    e = np.minimum(np.arange(h), np.arange(h)[::-1]); im = im * (.62 + .38 * np.clip(e / 7., 0, 1))[:, None, None]; return np.clip(im, 0, 1).astype(np.float32)
G = worn(arr(G).astype(np.float32), 91, .6)
finish(G, 'glow_loop', 1024)
# ---- London Bridge's fronts: brick piers and tall arched glazing onto a bright hall, 9 m x 7.4 m. alpha 0 = shines
W, H = 1024, 842; br = tint(np.tile(crop(photo('brick_wall_003'), 0, 0, 1, 1, 256, 256), (4, 4, 1))[:H, :W], (150, 112, 78), 1.1, .5); a_ = np.ones((H, W), np.float32); Y, X = np.mgrid[:H, :W]; mx = X / W * 9 - 4.5; my = (1 - Y / H) * 7.4; ins = (np.abs(mx) < 3.3) & (my < 3.4) | ((mx / 3.3) ** 2 + ((my - 3.4) / 3.0) ** 2 < 1) & (my >= 3.4); ring_ = ((mx / 3.75) ** 2 + ((my - 3.4) / 3.45) ** 2 < 1) & (my >= 3.4) | (np.abs(mx) < 3.75) & (my < 3.4)
st = tint(crop(photo('sandstone_blocks_08'), 0, 0, .6, .5, W, H), (172, 160, 136), .9); im = over(br, st, (ring_ & ~ins).astype(np.float32))
hall = np.zeros((H, W, 3), np.float32); hall[:] = np.array((1, .86, .60)) * (.30 + .42 * np.clip(my / 6.4, 0, 1))[..., None]; hall *= (.8 + .35 * noise(H, W, 130, 6, 4))[..., None]
for k in range(-3, 4): hall[(np.abs(mx - k * 1.15 - .3) < .10) & (my < 4.6)] *= .62                                       # columns inside
hall[(np.abs(my - 5.2) < .05) & ((mx * 2.2) % 1 < .7)] = (1, .97, .85); hall[my < .5] *= .55
im[ins] = hall[ins]; a_[ins] = 0
fr = ins & (my < 2.6); im[fr] = np.array((.17, .18, .18)) * (.8 + .4 * noise(H, W, 40, 44, 4))[..., None][fr]; a_[fr] = 1            # obscured glass at street level: a window, not a way in
bar_ = ins & ((np.abs((mx + 3.3) % 1.1) < .06) | (np.abs(my - 2.6) < .07) | (np.abs(my - 3.4) < .05) | (np.abs(my - 4.7) < .04)); im[bar_] = (.10, .11, .12); a_[bar_] = 1
im = mul(im, a_ * smooth(noise(H, W, 90, 12, 5), .45, .85), .4); q = pil(cv2.resize(im, (512, 421), interpolation=cv2.INTER_AREA)).quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGBA'); q.putalpha(Image.fromarray(((cv2.resize(a_, (512, 421), interpolation=cv2.INTER_AREA) > .5) * 255).astype(np.uint8))); q.save(OUT + 'lit_lbfront.png')
finish(tint(crop(photo('weathered_planks'), 0, 0, 1, 1, 512, 512), (150, 108, 66), .8, .6), 'tube_timber', 256)
