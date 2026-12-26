"""One sheet for all the river boats (lit_boats), one for HMS Belfast (lit_belfast) and the foam behind them (glass_wake). Photo bases, own invented names. Writes tex/boats_uv.json: name -> u0 v0 u1 v1."""
from streetlib import *
import json
ITEMS = {}
def put(n, im, em=None): h, w = im.shape[:2]; ITEMS[n] = (np.clip(im, 0, 1), np.zeros((h, w), np.float32) if em is None else em)
def planks(w, h, rgb, step=18, seed=1, vert=True):
    q = ph('weathered_planks', w, h, rgb, 1.2, .45); q = q * (.82 + .36 * noise(h, w, 40, seed))[..., None]; a = np.arange(w if vert else h) % step < 2
    if vert: q[:, a] *= .45
    else: q[a] *= .45
    return q
def steel(w, h, rgb, seed=1, k=.35, src='rusty_painted_metal'): return grime(ph(src, w, h, rgb, .9, .3) * (.86 + .28 * noise(h, w, 60, seed))[..., None], seed, k, 40)
def win(im, em, x0, y0, x1, y1, col=(250, 192, 84), seed=0, frame=(38, 26, 18), bars=0, head=False, dim=1.):
    r = np.random.default_rng(seed); h, w = y1 - y0, x1 - x0; f = max(2, w // 14); im[y0 - f:y1 + f, x0 - f:x1 + f] = np.array(frame) / 255; yy, xx = np.mgrid[:h, :w] / np.array([h, w])[:, None, None]; g = np.ones((h, w, 3)) * np.array(col) / 255 * dim * (1.12 - .5 * yy)[..., None]; side = np.clip((np.abs(xx - .5) - r.uniform(.28, .44)) / .06, 0, 1); g *= (1 - .55 * side * (.7 + .3 * np.sin(xx * 60)))[..., None]
    if head: p, d = D(g); cx = int(w * r.uniform(.3, .7)); s = h * .17; d.ellipse((cx - s, h * .34, cx + s, h * .34 + 2 * s), fill=(58, 34, 20)); d.rounded_rectangle((cx - s * 2, h * .34 + 1.9 * s, cx + s * 2, h + 20), int(s), fill=(66, 38, 24)); g = arr(p)
    im[y0:y1, x0:x1] = g; em[y0:y1, x0:x1] = 1
    for i in range(1, bars + 1): a = x0 + (x1 - x0) * i // (bars + 1); im[y0:y1, a - 1:a + 2] = np.array(frame) / 255; em[y0:y1, a - 1:a + 2] = 0
def disc(im, em, x, y, r, col=(250, 196, 96), rim=(170, 130, 60)):
    yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]; d = np.hypot(xx - x, yy - y); im[d < r + 3] = np.array(rim) / 255 * .8; m = d < r; im[m] = np.array(col) / 255 * (1.1 - .3 * ((yy - y) / r)[m])[:, None]; em[m] = 1
def lines(im, fn): p, d = D(im); fn(d); im[:] = arr(p)
# ---- the cabin boat of the video: timber cabin, big windows by the bow, little ones towards the stern (left edge = bow)
w, h = 704, 136; q = planks(w, h, (104, 62, 34), 22, 3); q[:12] = np.array((58, 34, 20)) / 255; q[12:15] *= .4; q[-10:] = np.array((48, 30, 20)) / 255; em = np.zeros((h, w)); q = drips(q, 4, 16, .3)
for i, (a, b, y0, y1, br) in enumerate(((34, 104, 34, 98, 1), (124, 212, 34, 98, 2), (250, 268, 50, 78, 0), (386, 454, 36, 100, 1), (560, 586, 42, 80, 0), (640, 664, 42, 76, 0))): win(q, em, a, y0, b, y1, (252, 194, 66), i, bars=br, head=i == 1)
lines(q, lambda d: [d.ellipse((300, 48, 346, 94), outline=(206, 90, 40), width=10), d.arc((300, 48, 346, 94), 20, 70, fill=(224, 218, 204), width=10), d.arc((300, 48, 346, 94), 200, 250, fill=(224, 218, 204), width=10), d.rectangle((478, 26, 536, 128), outline=(44, 26, 16), width=4), d.ellipse((522, 78, 530, 86), fill=(200, 160, 80))]); put('cabS', q, em)
q = planks(160, 136, (104, 62, 34), 20, 5); em = np.zeros((136, 160)); q[:12] = np.array((58, 34, 20)) / 255; win(q, em, 16, 34, 66, 92, (252, 194, 66), 8); win(q, em, 94, 34, 144, 92, (252, 194, 66), 9); put('cabE', q, em)
# ---- river bus: white saloon, one long run of windows full of people going home
w, h = 1000, 140; q = steel(w, h, (206, 208, 210), 7, .22); q = drips(q, 6, 22, .25); em = np.zeros((h, w)); q[26:96, 14:986] = np.array((18, 20, 28)) / 255
for i in range(16): x = 22 + i * 60; win(q, em, x + 3, 32, x + 52, 90, (236, 232, 206), i + 20, (18, 20, 28), 0, i % 3 != 1, .92)
q[108:118] = np.array((214, 96, 34)) / 255; q[118:122] = np.array((24, 44, 96)) / 255; q[:6] *= .7; put('busS', q, em)
q = steel(240, 140, (206, 208, 210), 9, .22); em = np.zeros((140, 240)); q[26:96, 10:230] = np.array((18, 20, 28)) / 255; [win(q, em, 16 + i * 72, 32, 80 + i * 72, 90, (236, 232, 206), i + 50, (18, 20, 28), 0, i == 1, .85) for i in range(3)]; q[108:118] = np.array((214, 96, 34)) / 255; q[118:122] = np.array((24, 44, 96)) / 255; put('busE', q, em)
q = steel(220, 90, (196, 198, 202), 3, .2); em = np.zeros((90, 220)); q[14:62, 6:214] = np.array((14, 18, 26)) / 255; lines(q, lambda d: [d.polygon((20 + i * 52, 60, 40 + i * 52, 16, 52 + i * 52, 16, 32 + i * 52, 60), fill=(40, 54, 72)) for i in range(4)]); [q.__setitem__((slice(14, 62), slice(x, x + 4)), .7) for x in (56, 108, 160)]; q[50:60, 80:100] = (.2, .7, .5); em[50:60, 80:100] = 1; put('wheel', q, em)
b = steel(200, 70, (20, 22, 34), 5, .1); em = np.zeros((70, 200)); p, d = D(b); d.text((100, 24), 'ROUTE 7', font=F('arialbd.ttf', 30), fill=(255, 180, 60), anchor='mm'); d.text((100, 53), 'NOT IN A HURRY', font=F('arialbd.ttf', 18), fill=(255, 180, 60), anchor='mm'); b = arr(p); em[b.sum(2) > .9] = 1; put('dest', b, em)
# ---- hulls, 512 long; the dark lower edge is weed and tide
def hull(n, top, band, bottom, seed, h=88, rst=.3, weed=(30, 34, 22)):
    q = steel(512, h, top, seed, .4); a = int(h * .62); q[a:a + 6] = np.array(band) / 255 * (.8 + .3 * noise(6, 512, 30, 2))[..., None]; q[a + 6:] = steel(512, h - a - 6, bottom, seed + 1, .5); q = rust(q, seed + 2, rst, 34) if rst > .2 else over(q, rust(q, seed + 2, .22, 26), smooth(noise(h, 512, 60, seed + 9), .62, .70)); q = drips(q, seed, 40, .4, 0, (.22, .11, .05) if rst > .2 else (.10, .09, .08)); q[-12:] = q[-12:] * .4 + np.array(weed) / 255 * .6; q[:5] = np.array(top) / 255 * 1.35; put(n, q)
hull('hullQ', (34, 26, 28), (74, 58, 46), (24, 20, 24), 11, rst=.12); hull('hullC', (28, 46, 92), (220, 220, 214), (22, 30, 58), 12, rst=.06); hull('hullT', (26, 26, 30), (188, 178, 160), (104, 34, 28), 13); hull('hullB', (92, 58, 42), (60, 40, 32), (58, 38, 30), 14, rst=.8); hull('hullN', (22, 24, 24), (30, 32, 32), (18, 18, 20), 15, rst=.15); hull('hullD', (30, 56, 60), (206, 196, 170), (90, 36, 30), 16, rst=.22)
# ---- tug: cream and brown deckhouse, wheelhouse with its lamps low
w, h = 320, 128; q = steel(w, h, (188, 172, 134), 21, .5); q[88:] = steel(w, 40, (92, 44, 30), 22, .4); em = np.zeros((h, w)); q = drips(q, 9, 24, .4, 0, (.30, .16, .07))
for x in (40, 104, 238, 290): disc(q, em, x, 48, 13)
lines(q, lambda d: [d.rounded_rectangle((144, 14, 196, 120), 8, fill=(86, 42, 28), outline=(50, 26, 18), width=4), d.ellipse((162, 28, 180, 46), fill=(210, 160, 80)), d.ellipse((184, 66, 191, 73), fill=(190, 160, 90))]); em[28:46, 162:180] = 1; put('tugH', q, em)
q = planks(256, 116, (112, 66, 36), 26, 8); em = np.zeros((116, 256)); q[:10] = np.array((196, 184, 150)) / 255; [win(q, em, 12 + i * 62, 22, 60 + i * 62, 66, (206, 150, 70), i + 70, (60, 34, 20), 0, i == 2, .55) for i in range(4)]; put('tugW', q, em)
q = steel(200, 128, (150, 42, 32), 31, .3); q[:26] = np.array((24, 24, 28)) / 255; q[50:76] = np.array((206, 196, 172)) / 255; q = drips(q, 3, 18, .4); put('funnel', q)
# ---- what the barges carry: bins of what London throws away
for n, c, t, s in (('boxY', (196, 148, 40), 'MOSTLY BISCUITS', 41), ('boxG', (58, 92, 70), 'NOT TREASURE', 42)):
    q = ph('painted_metal_shutter', 256, 120, c, .7, .4) * (.62 + .5 * np.abs(np.sin(np.arange(256) / 256 * np.pi * 16)))[None, :, None]; q = rust(q, s, .5, 40); p, d = D(q); d.rectangle((40, 40, 216, 76), fill=(222, 216, 200)); d.text((128, 58), t, font=F('arialbd.ttf', 19), fill=(40, 40, 46), anchor='mm'); q = drips(arr(p), s, 26, .45); q[:6] *= .5; q[-6:] *= .5; put(n, q)
# ---- narrowboat: painted panels, round lit ports, roses on the doors
for n, c1, c2, nm, s in (('nbA', (34, 70, 46), (146, 34, 28), "DUNROWIN'", 51), ('nbB', (30, 48, 92), (176, 128, 40), 'SOGGY BOTTOM', 52)):
    w, h = 960, 96; q = steel(w, h, c1, s, .3); em = np.zeros((h, w))
    def f(d):
        for a, b in ((16, 300), (320, 640), (660, 944)): d.rectangle((a, 12, b, 84), outline=(214, 178, 84), width=3); d.rectangle((a + 7, 19, b - 7, 77), fill=c2 if a == 320 else c1)
        d.text((480, 49), nm, font=F('georgiab.ttf', 38), fill=(232, 206, 128), anchor='mm', stroke_width=2, stroke_fill=(40, 20, 16))
    lines(q, f); q = grime(q, s, .4, 60); [disc(q, em, x, 48, 17, (250, 190, 90), (190, 150, 70)) for x in (70, 158, 246, 714, 802, 890)]; put(n, q, em)
q = steel(128, 110, (146, 34, 28), 55, .3); lines(q, lambda d: [d.rectangle((6, 6, 62, 104), fill=(34, 70, 46), outline=(214, 178, 84), width=3), d.rectangle((66, 6, 122, 104), fill=(34, 70, 46), outline=(214, 178, 84), width=3)] + [d.ellipse((x + dx - 6, y + dy - 6, x + dx + 6, y + dy + 6), fill=c) for x in (34, 94) for y in (34, 74) for dx, dy, c in ((-8, 0, (206, 60, 50)), (8, 0, (230, 190, 70)), (0, -8, (230, 220, 210)), (0, 8, (206, 60, 50)), (0, 0, (240, 210, 90)))]); put('nbE', q)
# ---- old Dutch barge somebody lives on
w, h = 640, 104; q = steel(w, h, (196, 186, 156), 61, .4); em = np.zeros((h, w)); q[:8] = np.array((120, 40, 32)) / 255; q[-14:] = np.array((120, 40, 32)) / 255
for i, x in enumerate((24, 112, 300, 392, 540)): win(q, em, x, 26, x + 62, 72, ((250, 186, 80), (250, 176, 70), (236, 200, 130), (250, 186, 80), (150, 170, 220))[i], i + 90, (110, 38, 30), 1, i in (1, 3))
q = drips(q, 12, 26, .35, 0, (.28, .15, .07)); put('dbS', q, em)
q = planks(160, 120, (128, 78, 42), 20, 9); em = np.zeros((120, 160)); [win(q, em, 10 + i * 50, 18, 50 + i * 50, 66, (240, 176, 80), i + 97, (84, 48, 26), 0, i == 0, .7) for i in range(3)]; put('dbW', q, em)
# ---- harbour launch
w, h = 400, 100; q = steel(w, h, (206, 206, 204), 71, .25); em = np.zeros((h, w)); q[60:84] = np.array((206, 116, 34)) / 255; [win(q, em, 18 + i * 92, 14, 94 + i * 92, 50, (214, 206, 170), i + 110, (22, 24, 30), 0, i == 3, .45) for i in range(4)]; p, d = D(q); d.text((200, 72), 'HARBOUR', font=F('arialbd.ttf', 24), fill=(30, 34, 50), anchor='mm'); put('lnS', arr(p), em)
# ---- names, readable from both sides
for n, t, c, bg in (('nmQ', 'SLOW TIDE', (214, 190, 130), (34, 26, 28)), ('nmC', 'TIDE & TIDE AGAIN', (230, 230, 226), (28, 46, 92)), ('nmT', 'BIG MAUREEN', (226, 214, 180), (26, 26, 30)), ('nmD', 'MUDLARK', (226, 206, 150), (30, 56, 60))): q = steel(256, 36, bg, 5, .2); p, d = D(q); d.text((128, 18), t, font=F('georgiab.ttf', 24), fill=c, anchor='mm'); put(n, arr(p))
# ---- plain stuff, 64 x 64
for n, src, c, k in (('deck', 'concrete_wall_007', (70, 78, 72), .8), ('white', 'Paper001', (204, 204, 200), .8), ('navy', 'Paper001', (28, 44, 84), .8), ('black', 'Paper001', (26, 25, 28), .8), ('iron', 'metal_plate', (74, 74, 80), 1), ('galv', 'metal_plate', (138, 140, 144), 1), ('rope', 'cotton_jersey', (150, 124, 82), 1.5), ('tarp', 'cotton_jersey', (40, 74, 104), 1.4), ('orange', 'Paper001', (206, 84, 30), .8), ('tyre', 'Paper001', (30, 29, 31), 1.2), ('red', 'Paper001', (146, 38, 30), .9), ('cream', 'Paper001', (194, 180, 144), .9), ('soil', 'worn_asphalt', (62, 48, 36), 1.4), ('brown', 'weathered_planks', (92, 56, 34), 1.2)): q = grime(ph(src, 64, 64, c, k, .4), 7, .4, 24); q[:3] *= 1.15; q[-4:] *= .7; put(n, q)
put('planks', planks(64, 64, (128, 98, 66), 11, 4)); q = np.zeros((64, 64, 3), np.float32) + .05; lines(q, lambda d: [d.ellipse((x, y, x + 19, y + 19), fill=(142, 98, 56), outline=(60, 38, 24), width=2) for x in range(0, 64, 21) for y in range(0, 64, 21)]); put('logs', q)
q = np.zeros((64, 64, 3), np.float32) + (.05, .07, .03); r = np.random.default_rng(6); lines(q, lambda d: [d.ellipse((x, y, x + 9, y + 7), fill=tuple(int(v) for v in ((46, 78, 32), (64, 96, 40), (34, 58, 26), (180, 60, 60))[k % 4 if k % 9 == 3 else k % 3])) for k in range(120) for x, y in [r.integers(-4, 60, 2)]]); put('herbs', q)
for n, c in (('Lred', (255, 50, 36)), ('Lgreen', (60, 255, 130)), ('Lwhite', (255, 240, 210)), ('Lwarm', (255, 190, 90)), ('Lblue', (70, 120, 255))): put(n, np.ones((32, 32, 3), np.float32) * np.array(c) / 255, np.ones((32, 32)))
# ---- pack in shelves
W, H = 1024, 1344; im = np.zeros((H, W, 3), np.float32) + .08; em = np.zeros((H, W), np.float32); SH_ = []; UV = {}; top_ = 0
for n, (a, e) in sorted(ITEMS.items(), key=lambda t: (-t[1][0].shape[0], -t[1][0].shape[1])):
    h, w = a.shape[:2]; f = min((s for s in SH_ if s[2] >= h and s[0] + w <= W), key=lambda s: s[2] - h, default=None)
    if f is None: f = [0, top_, h]; SH_.append(f); top_ += h; assert top_ <= H, (n, top_)
    x, y = f[0], f[1]; f[0] += w; im[y:y + h, x:x + w] = a; em[y:y + h, x:x + w] = e; UV[n] = ((x + 1.5) / W, 1 - (y + h - 1.5) / H, (x + w - 1.5) / W, 1 - (y + 1.5) / H)
print('sheet used to', top_); finish(im, 'lit_boats', (W, H), alpha=1 - em)
# ---- HMS Belfast: Admiralty disruptive paint, rows of ports, a few lit
W, H = 1024, 256; q = steel(W, 128, (120, 126, 134), 81, .2); r = np.random.default_rng(3); p, d = D(q)
for pts, c in ((((60, 0), (250, 0), (190, 128), (20, 128)), (66, 74, 88)), (((330, 0), (420, 0), (520, 128), (380, 128)), (164, 168, 170)), (((560, 0), (740, 0), (660, 128), (600, 128)), (66, 74, 88)), (((800, 0), (880, 0), (960, 128), (840, 128)), (92, 108, 126))): d.polygon(pts, fill=c)
a = arr(p); q = a * (.8 + .4 * noise(128, W, 50, 8))[..., None]; em = np.zeros((H, W), np.float32); q = drips(grime(q, 6, .4, 60), 5, 60, .4, 0, (.24, .14, .08)); q[108:] = q[108:] * .3 + np.array((26, 26, 30)) / 255 * .7; q[104:108] = .62
for i in range(60):
    x = 24 + i * 16.5; lit = r.random() < .28
    for yy in (44, 66): cv2.circle(q, (int(x), yy), 3, (.98, .80, .48) if lit else (.07, .07, .09), -1); cv2.circle(em, (int(x), yy), 3, 1. if lit else 0., -1)
big = np.zeros((H, W, 3), np.float32); big[:128] = q; b = steel(512, 128, (132, 138, 144), 83, .3); b[::32] *= .72; b[:, ::64] *= .8
for i in range(14): x = 20 + i * 36; lit = r.random() < .4; y = 30 if i % 2 else 92; cv2.rectangle(b, (x - 6, y - 7), (x + 6, y + 7), (.98, .80, .48) if lit else (.08, .09, .11), -1); lit and cv2.rectangle(em, (x - 6, 128 + y - 7), (x + 6, 128 + y + 7), 1., -1)
b = drips(b, 7, 40, .35, 0, (.24, .14, .08)); big[128:, :512] = b; c = steel(256, 128, (132, 138, 144), 84, .3); c[34:60, 8:248] = np.array((16, 20, 28)) / 255; c[34:60, 28:248:24] = .5; big[128:, 512:768] = c; big[128:192, 768:896] = planks(128, 64, (120, 104, 84), 9, 6, False); big[192:, 768:896] = steel(128, 64, (70, 74, 82), 85, .3); big[128:192, 896:] = steel(128, 64, (150, 154, 158), 86, .2); big[192:, 896:960] = (1, .82, .5); em[192:, 896:960] = 1; big[192:, 960:] = steel(64, 64, (36, 38, 42), 87, .2)
finish(big, 'lit_belfast', (W, H), alpha=1 - em); R = lambda x0, y0, x1, y1: ((x0 + 1) / W, 1 - (y1 - 1) / H, (x1 - 1) / W, 1 - (y0 + 1) / H)
UV.update(bfH=R(0, 0, 1024, 128), bfS=R(0, 128, 512, 256), bfB=R(512, 128, 768, 256), bfD=R(768, 128, 896, 192), bfG=R(768, 192, 896, 256), bfL=R(896, 128, 1024, 192), bfW=R(896, 192, 960, 256), bfK=R(960, 192, 1024, 256)); json.dump(UV, open(HERE + '/tex/boats_uv.json', 'w'))
# ---- foam: churned white behind the stern (right edge = stern), spreading and dying away to the left
W, H = 512, 128; n = noise(H, W, 26, 2, 5, (1, 1)); xx = np.linspace(0, 1, W)[None, :]; v = np.abs(np.linspace(-1, 1, H))[:, None]; edge = np.exp(-((v - (.92 - .55 * xx)) / .10) ** 2); mid = np.exp(-(v / (.34 - .10 * xx)) ** 2) * xx ** 1.6; a = (edge * .55 * xx ** .8 + mid * .95) * smooth(n, .34, .68) * smooth(xx, 0, .25) * smooth(1 - v, 0, .06) * smooth(1 - xx, 0, .015)
a = np.round(np.clip(a, 0, 1) * 7) / 7; c = np.ones((H, W, 3)) * (.70, .74, .80); cv2.imwrite(OUT + 'glass_wake.png', (np.dstack([c[..., ::-1], a]) * 255).astype(np.uint8))
