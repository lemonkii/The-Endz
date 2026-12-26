from texlib import *
import sys
F = lambda n, s: ImageFont.truetype(FONTS + n, s)
X = lambda n: n + ('_Color' if n[0].isupper() else '')
def ph(n, w, h, rgb, con=1.2, sat=.5, x=0, y=0, s=1.0, t=None): return tint(crop(photo(X(n)), x, y, s, (t or s * h / w), w, h), rgb, con, sat)
def tile(im, k=.16):          # make a sheet repeat without a visible join: fade its edges into a half-shifted copy
    for ax in (0, 1):
        n = im.shape[ax]; t = np.abs(np.arange(n) - n / 2 + .5) / (n / 2); m = np.clip((1 - t) / k, 0, 1); m = (m * m * (3 - 2 * m)).reshape((-1, 1, 1) if ax == 0 else (1, -1, 1)); im = im * m + np.roll(im, n // 2, ax) * (1 - m)
    return im.astype(np.float32)
def D(im): p = pil(im); return p, ImageDraw.Draw(p)
def refl(k, w, h, x0, y0, x1, y1, rgb, con, blk=6, sat=.25):
    im = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), 'own', f'refl_{k}.png'))[y0:y1, x0:x1, ::-1].astype(np.float32) / 255; im = cv2.resize(cv2.resize(im, (w // blk, h // blk), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_NEAREST); return tint(im, rgb, con, sat)
W, H, PX = 1440, 672, 192   # default sheet: one 7.5 x 3.5 m shopfront
def grime(im, seed, k=.3, cell=120, col=(.10, .08, .06)): h, w = im.shape[:2]; return over(im, col, smooth(noise(h, w, cell, seed, 5), .45, .85) * k)
def lit(im, top=1.0, bot=.7): h = im.shape[0]; return np.clip(im * np.linspace(top, bot, h)[:, None, None], 0, 1)
def goods(w, h, rows, seed, pal, bg=(20, 18, 14), shelf=(120, 118, 110), fill=.93, lo=.45, hi=.95):
    """shelves of small boxed products, cut from photos and tinted: reads as stock at PS2 size"""
    r = np.random.default_rng(seed); base = ph('Cardboard004', w, h, bg, .5, .2); src = [ph('Paper001', w, h, c, 2.5, .3) for c in pal]; rh = h / rows
    for i in range(rows):
        y1 = int((i + 1) * rh - rh * .09); x = r.uniform(0, 6)
        while x < w - 4:
            bw = r.uniform(.18, .62) * rh; bh = r.uniform(lo, hi) * rh * .86
            if r.random() < fill:
                k = r.integers(0, len(pal)); a, b, c, d = int(x), int(min(w, x + bw)), int(y1 - bh), y1; m = r.uniform(.45, 1.1); base[c:d, a:b] = src[k][c:d, a:b] * m
                e = c + int((d - c) * r.uniform(.2, .6)); f = min(d, e + max(2, int((d - c) * r.uniform(.12, .35)))); base[e:f, a + 1:b - 1] = src[r.integers(0, len(pal))][e:f, a + 1:b - 1] * m
                base[c:d, max(a, b - 2):b] *= .45; base[c:c + 2, a:b] = np.clip(base[c:c + 2, a:b] * 1.4, 0, 1)
            x += bw + r.uniform(1, 4)
        base[y1:y1 + max(3, int(rh * .08))] = np.array(shelf) / 255 * .8
    return base
def label(w, h, bg, lines, src='Paper001', con=1):
    p, d = D(ph(src, w, h, bg, con, .2)); [d.text((x * w, y * h), t, font=F(f, int(s * h)), fill=c, anchor=a) for t, x, y, f, s, c, a in lines]; return arr(p)
def put(c, im, x, y): h, w = im.shape[:2]; c[y:y + h, x:x + w] = im; return c
def fit(im, w, h): return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)

# --- flats above the shops: 7.5 x 7.1 m bays (z 3.5 to 10.6)
S_ = 192; W, H = 1440, 1363; ypx = lambda z: int((10.6 - z) * S_)
def window(w, h, seed, cols, curt=.6):
    r = np.random.default_rng(seed); g = ph('Fabric030', w, h, (26, 31, 34), .6, .3); refl = cv2.resize(crop(photo('leafy_grass'), 0, 0, .5, .4, w // 6, h // 6), (w, h), interpolation=cv2.INTER_NEAREST).mean(2)
    g = np.clip(g + ((refl - refl.mean()) * .35 * (np.linspace(1.3, .3, h)[:, None]))[..., None], .02, 1)
    x = 0; xs = [0]
    for c in cols: x += c[0] * w; xs.append(int(x))
    for i, (cw, tr) in enumerate(cols):
        if r.random() < curt: q = ph('Fabric030', xs[i + 1] - xs[i], h, [(74, 90, 98), (92, 96, 96), (70, 78, 92)][r.integers(0, 3)], .5, .3); q *= (.78 + .22 * np.sin(np.arange(q.shape[1]) / r.uniform(5, 9)))[None, :, None]; g[:, xs[i]:xs[i + 1]] = q * .9 + g[:, xs[i]:xs[i + 1]] * .25
    p, d = D(g); fr, dk = (196, 200, 204), (84, 88, 94)
    for _ in range(r.integers(1, 4)): a = r.integers(20, w - 40); b = r.integers(14, 34); d.rectangle((a, h - 16 - b, a + b * .7, h - 14), fill=tuple(int(v) for v in r.integers(40, 150, 3)))
    f = 15
    for i, (cw, tr) in enumerate(cols):
        if tr: d.rectangle((xs[i], h * tr - f // 2, xs[i + 1], h * tr + f // 2), fill=fr); d.line((xs[i], h * tr + f // 2 + 2, xs[i + 1], h * tr + f // 2 + 2), fill=dk, width=4)
        d.rectangle((xs[i] - f // 2, 0, xs[i] + f // 2, h), fill=fr); d.line((xs[i] + f // 2 + 2, 0, xs[i] + f // 2 + 2, h), fill=dk, width=4)
    d.rectangle((0, 0, w - 1, h - 1), outline=fr, width=f); d.rectangle((f, f, w - f, f + 6), fill=(20, 22, 24)); return arr(p)
def setwin(c, x, z0, z1, w, seed, cols, sill=True, curt=.6):
    a, b = ypx(z1), ypx(z0); x = int(x * S_); w = int(w * S_); c = mul(c, cv2.GaussianBlur(cv2.rectangle(np.zeros(c.shape[:2], np.float32), (x - 8, a - 8), (x + w + 8, b + 30), 1., -1), (0, 0), 10), .35); put(c, window(w, b - a, seed, cols, curt), x, a)
    if sill: c[b:b + 18, max(0, x - 14):x + w + 14] = np.array([.58, .58, .57]); c[b + 18:b + 26, max(0, x - 14):x + w + 14] *= .4
    return c
wide = [(.19, 0), (.30, .33), (.28, .33), (.23, 0)]; narrow = [(.27, 0), (.42, .33), (.31, 0)]
bk = photo('red_brick_03'); bk1 = crop(bk, 0, 0, W / S_ / 1.75, H / S_ / 1.75, W, H)
def brickface(seed): b = tint(bk1, (122, 68, 46), 1.3, .75); b = mul(b, smooth(cv2.GaussianBlur(bk1, (0, 0), 1)[..., 1], .42, .58), .35); b *= (1 + (noise(H, W, 420, seed) - .5) * .5)[..., None]; return drips(b, seed, 26, .3, .1, (.1, .07, .05))
def whiteface(seed):
    q = ph('grey_plaster_03', W, H, (176, 174, 168), .5, .4); q *= (1 + (noise(H, W, 500, seed) - .5) * .25)[..., None]; q = over(q, (.40, .42, .47), smooth(noise(H, W, 260, seed + 1, 5), .56, .78) * .42); return drips(q, seed, 46, .32, .05, (.28, .26, .24))
for nme, sd in (('bay_brick_a', 3), ('bay_brick_b', 8)):
    c = brickface(sd); c = setwin(c, 1.72, 9.05, 10.55, 3.86, sd, wide); c = setwin(c, 1.72, 4.52, 6.6, 3.86, sd + 1, wide); c[ypx(6.78):ypx(6.64), int(1.6 * S_):int(5.7 * S_)] = ph('concrete_wall_007', int(5.7 * S_) - int(1.6 * S_), ypx(6.64) - ypx(6.78), (138, 116, 92)); finish(c, nme, (720, 682))
for nme, sd in (('bay_white_a', 21), ('bay_white_b', 37)):
    c = whiteface(sd)
    for i, x in enumerate((.52, 4.05)):
        c = setwin(c, x, 9.05, 10.5, 2.95, sd + i, narrow, curt=.75); c = setwin(c, x, 4.52, 6.6, 2.95, sd + 5 + i, narrow, curt=.55)
    c[ypx(6.8):ypx(6.66)] = ph('concrete_wall_007', W, ypx(6.66) - ypx(6.8), (128, 112, 92)); c[ypx(4.4):] *= .85; finish(c, nme, (720, 682))
# lit window: curtains glowing orange, frame in silhouette
w, h = 566, 278; q = ph('Fabric030', w, h, (236, 138, 12), .5, .3); q *= (.86 + .14 * np.sin(np.arange(w) / 11.))[None, :, None]; p, d = D(q)
for a in (.27, .69): d.rectangle((w * a - 9, 0, w * a + 9, h), fill=(66, 58, 50))
d.rectangle((w * .27, h * .33 - 7, w * .69, h * .33 + 7), fill=(66, 58, 50)); d.rectangle((0, 0, w - 1, h - 1), outline=(74, 66, 56), width=9); finish(arr(p), 'glow_winlit', (128, 64), 32)

# --- roofs, canopy concrete, road, kerb, grass, piers
r_ = tint(crop(photo('clay_roof_tiles'), 0, 0, .55, .55, 512, 512), (142, 70, 34), 1.3, .8); finish(over(r_, (.12, .1, .08), smooth(noise(512, 512, 140, 3), .5, .85) * .5), 'roof_tiles', 256)
n = 1024; c = ph('concrete_floor_damaged_01', n, n, (118, 102, 88), 1.0, .5) * .6 + ph('concrete_wall_007', n, n, (124, 108, 94), 1.6, .5) * .4; c = over(c, (.14, .09, .07), smooth(noise(n, n, 200, 41, 6, (2.2, .7)), .56, .74) * .42); c = over(c, (.62, .57, .52), smooth(noise(n, n, 150, 45, 6, (2, .6)), .64, .8) * .35); finish(tile(c), 'canopy_under', 512)
c = ph('concrete_wall_007', 1024, 64, (196, 184, 172), 1.6, .5); c = drips(c, 8, 60, .6, .2, (.2, .14, .11)); u = 14 + 22 * noise(1, 1024, 26, 9, 4)[0]; c = over(c, (.08, .055, .05), (np.arange(64)[:, None] < u[None]).astype(np.float32)); finish(c, 'canopy_edge', (512, 32))
c = ph('asphalt_04', n, n, (124, 122, 114), .75, .3); q = cv2.resize(np.random.default_rng(4).random((64, 64)).astype(np.float32), (n, n), interpolation=cv2.INTER_NEAREST); c *= (1 + (q - .5) * .22 * (noise(n, n, 160, 5) > .42))[..., None]; c = grime(c, 6, .4, 260, (.12, .11, .09)); finish(tile(c), 'road', 512)
c = ph('granite_tile', 512, 64, (132, 122, 100), 1.6, .4); p, d = D(c); [d.line((x, 0, x, 64), fill=(50, 44, 34), width=4) for x in (0, 256)]; finish(arr(p), 'kerb', (256, 32))
c = ph('leafy_grass', 512, 512, (62, 100, 20), 2.2, 1, s=.6); finish(tile(c), 'grass', 256)
c = ph('long_white_tiles', 512, 512, (156, 30, 14), 1.4, .15, s=.28); c = tint(c, (150, 34, 18), 1.3, 1); finish(grime(c, 5, .5, 90), 'tiles_red', 128)
c = ph('concrete_wall_007', 512, 512, (150, 152, 156), .9, .4); c = over(c, tint(crop(photo('worn_mossy_plasterwall'), 0, 0, 1, 1, 512, 512), (74, 76, 44), 1.5, 1), smooth(np.arange(512)[:, None] / 512 + (noise(512, 512, 60, 9) - .5) * .25, .84, 1)); finish(drips(c, 5, 40, .3), 'wall_grey', 256)

# --- shutters: photo slats, grime, spray
def shutter(src, rgb, seed, tagt, fnt, col, name):
    w, h = 720, 672; c = ph(src, w, h, rgb, 1.7, .7, s=.7); c = rust(c, seed, .25, 90); c = grime(c, seed, .55, 200); p, d = D(c); L = Image.new('L', (w, h), 0); ImageDraw.Draw(L).text((w * .55, h * .62), tagt, font=F(fnt, 170), fill=210, anchor='mm'); c = over(arr(p), np.array(col) / 255., np.asarray(L.rotate(9)).astype(np.float32) / 255 * .75 * (noise(h, w, 20, seed) > .35)); finish(c, name, (256, 240))
shutter('worn_shutter', (92, 60, 44), 5, 'wasp', 'Inkfree.ttf', (150, 60, 40), 'shutter_shop'); shutter('painted_metal_shutter', (116, 122, 120), 9, 'Moz', 'mistral.ttf', (176, 176, 176), 'shutter_grey'); shutter('rusty_metal_shutter', (74, 72, 56), 14, 'NIB', 'Inkfree.ttf', (130, 130, 120), 'shutter_dark')

# --- shop: phone and electronics (7.5 x 3.5 m)
W, H = 1440, 672; PX = 192
def pier(c, x0, x1, rgb=(112, 66, 36)): w = x1 - x0; b = ph('red_brick_03', w, H, rgb, 1.3, .8, s=w / PX / 2.4); c[:, x0:x1] = b * np.linspace(.55, .95, H)[:, None, None]; return c
c = np.zeros((H, W, 3), np.float32) + .05; c = pier(c, 0, 190); c = pier(c, 1290, 1440)
g = goods(700, 400, 7, 5, [(196, 196, 170), (120, 128, 100), (60, 64, 50), (210, 206, 190), (60, 110, 120), (170, 80, 40), (30, 32, 28)], (40, 40, 22), (150, 150, 110)); g = tint(g, (112, 114, 74), 1.0, .8); g = lit(g, 1.25, .8); p, d = D(g); [d.line((x, 40, x, 400), fill=(156, 158, 116), width=5) for x in (6, 140, 280, 420, 560, 694)]; d.line((0, 40, 700, 40), fill=(150, 152, 112), width=6); put(c, arr(p), 385, 172)
c[572:640, 385:1085] = ph('red_brick_03', 700, 68, (66, 44, 28), 1.2, .7, s=1.2, t=.12)
for x, sd in ((205, 1), (1108, 2)):                       # poster-covered doors
    q = np.zeros((470, 168, 3), np.float32) + (.03, .04, .05); p, d = D(q); d.rectangle((0, 0, 167, 469), outline=(24, 78, 150), width=17); d.rectangle((14, 6, 154, 44), fill=(206, 146, 40)); d.text((84, 25), 'BUZZLINE', font=F('impact.ttf', 30), fill=(40, 34, 30), anchor='mm'); d.rectangle((14, 420, 154, 458), fill=(206, 146, 40)); d.text((84, 439), 'BUZZLINE', font=F('impact.ttf', 30), fill=(40, 34, 30), anchor='mm')
    d.rectangle((38, 280, 128, 400), fill=(214, 210, 196)); d.rectangle((38, 346, 84, 400), fill=(226, 112, 30)); d.ellipse((88, 306, 116, 336), fill=(96, 60, 44)); d.rectangle((84, 336, 122, 398), fill=(40, 66, 130)); [d.rectangle((46, y, 80, y + 6), fill=(50, 90, 160)) for y in (292, 304, 316, 328)]
    for k in range(5): d.rectangle((40 + 14 * k % 60, 80 + 38 * k, 84 + 14 * k % 60, 98 + 38 * k), fill=(50, 90, 110))
    put(c, arr(p), x, 176)
f = np.zeros((150, 1330, 3), np.float32) + np.array([.10, .16, .30]); f[:, :470] = np.array([.80, .56, .12]); p, d = D(f * ph('Paper001', 1330, 150, (255, 255, 255), 2)); d.rectangle((470, 0, 482, 150), fill=(226, 226, 214)); d.text((235, 62), 'BUZZLINE', font=F('impact.ttf', 92), fill=(30, 28, 34), anchor='mm'); d.text((235, 126), 'ring your nan for less', font=F('ariali.ttf', 28), fill=(50, 34, 20), anchor='mm')
d.text((965, 34), 'GADGET SURGERY', font=F('ariblk.ttf', 54), fill=(214, 220, 226), anchor='mm'); [d.text((x, y), t, font=F('arialbd.ttf', 23), fill=(196, 214, 226), anchor='lm') for x, y, t in ((640, 74, '• USED PHONES & LAPTOPS'), (640, 102, '• TV & AERIAL LEADS'), (1020, 74, '• CHARGERS'), (1020, 102, '• UNLOCKING'), (640, 132, 'SCREENS FIXED WHILE U WAIT  •  NO RECEIPT NO CHAT'))]
put(c, lit(arr(p), 1.0, .8), 70, 14); finish(c * .92, 'glow_shop_fone', (720, 336))

# --- shop: green corner grocer
c = np.zeros((H, W, 3), np.float32) + (.70, .78, .78); c = lit(c, .95, 1.1)
g = goods(560, 280, 4, 11, [(220, 70, 40), (230, 200, 60), (70, 140, 60), (200, 210, 220), (60, 90, 170), (240, 240, 230)], (150, 160, 160), (220, 224, 224)); put(c, lit(g, 1.3, 1.1), 60, 200)
p, d = D(c); d.rectangle((40, 480, 640, 640), fill=(196, 222, 220)); d.rectangle((40, 640, 640, 660), fill=(18, 122, 92))
for x in (40, 240, 440, 640): d.rectangle((x - 7, 180, x + 7, 660), fill=(212, 222, 222))
for x, y in ((90, 530), (300, 550), (500, 520)): d.rectangle((x, y, x + 110, y + 60), fill=(20, 140, 110)); d.text((x + 55, y + 30), '99p', font=F('ariblk.ttf', 40), fill=(240, 240, 220), anchor='mm')
for x in (700, 850): d.rectangle((x, 220, x + 142, 660), fill=(112, 66, 28)); d.rectangle((x + 14, 236, x + 128, 640), fill=(140, 86, 38))
d.rectangle((846, 220, 852, 660), fill=(50, 28, 12)); d.rectangle((822, 420, 836, 500), fill=(190, 180, 150)); d.rectangle((860, 420, 872, 500), fill=(190, 180, 150)); d.rectangle((690, 176, 1000, 216), fill=(206, 214, 214)); d.rectangle((790, 182, 850, 210), fill=(20, 120, 84)); d.rectangle((1010, 180, 1420, 650), fill=(60, 60, 62))
for x, t, col in ((1040, 'MILK\nBREAD\nBITS', (184, 40, 34)), (1240, 'TOP UP\nELEC & GAS', (210, 206, 196))): d.rectangle((x, 230, x + 160, 560), fill=col); d.multiline_text((x + 80, 395), t, font=F('ariblk.ttf', 36 if x < 1100 else 26), fill=(240, 236, 220) if x < 1100 else (150, 30, 30), anchor='mm', align='center')
c = arr(p); f = np.zeros((168, W, 3), np.float32) + (.03, .25, .15); p, d = D(f * ph('Paper001', W, 168, (255, 255, 255), 2)); d.rectangle((0, 0, W, 14), fill=(222, 190, 60)); d.rectangle((0, 154, W, 168), fill=(222, 190, 60)); d.text((560, 86), 'BITZ & BOBZ', font=F('impact.ttf', 122), fill=(232, 224, 190), anchor='mm'); d.text((1130, 62), 'MINI MARKET', font=F('arialbd.ttf', 50), fill=(222, 190, 60), anchor='mm'); d.text((1130, 116), 'milk, bread, regret', font=F('segoepr.ttf', 38), fill=(214, 220, 200), anchor='mm')
put(c, arr(p), 0, 0); finish(c, 'glow_shop_grocer', (720, 336))

# --- shop: vape (fascia, glazing, door, brand panel, neon)
f = np.zeros((230, 1430, 3), np.float32) + .055; f = f * ph('Plastic006', 1430, 230, (255, 255, 255), .6, .1); p, d = D(f); d.text((50, 124), 'HUFF & PUFF', font=F('impact.ttf', 128), fill=(240, 206, 24), anchor='lm'); d.text((690, 128), 'e-liquids', font=F('segoescb.ttf' if os.path.exists(FONTS + 'segoescb.ttf') else 'segoesc.ttf', 88), fill=(214, 216, 220), anchor='lm'); d.rectangle((0, 0, 1430, 8), fill=(40, 40, 42)); finish(arr(p), 'glow_vape_sign', (512, 84), 64)
g = goods(1000, 380, 6, 31, [(216, 196, 150), (206, 206, 196), (190, 60, 50), (60, 60, 60), (150, 150, 140), (200, 170, 40), (70, 110, 60)], (34, 28, 20), (206, 196, 168), .9, .3, .7); g = lit(g, .85, 1.0); c = np.zeros((560, 1000, 3), np.float32) + (.045, .04, .035); put(c, g, 0, 90); p, d = D(c); [d.rectangle((x, 90, x + 10, 470), fill=(26, 24, 22)) for x in (200, 420, 640, 860)]
d.line((0, 92, 1000, 60), fill=(232, 222, 190), width=9); d.line((0, 476, 1000, 470), fill=(210, 204, 186), width=8); d.rectangle((0, 484, 1000, 560), fill=(30, 28, 28)); [d.rectangle((x, 496, x + 60, 540), fill=(90, 86, 76)) for x in range(20, 980, 90)]
d.ellipse((600, 150, 740, 290), fill=(14, 92, 190)); d.text((670, 222), 'OPEN', font=F('ariblk.ttf', 40), fill=(230, 236, 240), anchor='mm'); d.rectangle((0, 0, 999, 559), outline=(30, 32, 38), width=18); d.rectangle((560, 0, 580, 560), fill=(30, 32, 38)); d.rectangle((20, 40, 120, 70), fill=(200, 200, 200)); d.text((60, 150), 'NO\nID', font=F('ariblk.ttf', 44), fill=(214, 214, 214), anchor='mm', align='center'); finish(arr(p), 'glow_vape_glass', (512, 288))
c = ph('Paper001', 1000, 230, (214, 212, 206), 2, .3); p, d = D(c); r = np.random.default_rng(6)
for i, t in enumerate(['cloudz', 'FUME', 'Mango Ice', 'IVY', 'Puffa', 'VOOP', 'Blue Razz', 'dripz', 'NANO', 'ooze co', 'Peng Mist', 'big juice', 'Zesty', 'HAZE', 'Lung Fun']): d.text((90 + (i % 4) * 160 + r.integers(-10, 14), 34 + (i // 4) * 52 + r.integers(-6, 8)), t, font=F(['arialbd.ttf', 'impact.ttf', 'segoesc.ttf', 'ariblk.ttf'][i % 4], int(r.integers(24, 40))), fill=[(40, 38, 40), (40, 38, 40), (170, 34, 36), (30, 110, 60)][i % 4 if i % 5 == 0 else 0], anchor='mm')
d.rectangle((716, 0, 736, 230), fill=(34, 34, 40)); [d.rectangle((x, 24, x + 26, 128), fill=k) for x, k in ((770, (196, 70, 50)), (812, (220, 190, 160)), (854, (190, 60, 90)))]; d.text((850, 176), 'ZERO', font=F('ariblk.ttf', 62), fill=(26, 26, 28), anchor='mm'); finish(arr(p), 'vape_panel', (512, 118))
c = ph('metal_plate', 512, 1024, (112, 122, 132), .8, .4); c = drips(rust(c, 5, -.1), 8, 40, .4); p, d = D(c); [d.line((x, 60, x, 200), fill=(74, 82, 92), width=8) for x in range(30, 500, 34)]; d.rectangle((0, 0, 511, 1023), outline=(58, 64, 72), width=14); d.rectangle((210, 460, 290, 520), fill=(206, 160, 70)); d.text((260, 330), 'TEMPA', font=F('Inkfree.ttf', 130), fill=(38, 34, 56), anchor='mm', stroke_width=4, stroke_fill=(38, 34, 56)); finish(arr(p), 'door_steel', (128, 256))
n = 512; L = np.zeros((n, n, 3), np.float32); p, d = D(L)
d.rectangle((30, 30, 482, 482), outline=(120, 120, 255), width=13); cl = (255, 150, 30)
wh = (170, 210, 255); [d.arc(q, u, v, fill=wh, width=11) for q, u, v in (((96, 180, 206, 290), 90, 285), ((150, 96, 290, 236), 175, 330), ((250, 120, 370, 240), 235, 25), ((316, 184, 420, 290), 270, 90))]; d.line((150, 289, 368, 289), fill=wh, width=11); [d.line((x, 306, x - 14, 330), fill=cl, width=9) for x in (190, 260, 330)]
d.text((256, 392), 'VAPE', font=F('ariblk.ttf', 104), fill=(255, 214, 50), anchor='mm'); d.text((262, 470), 'SHOP', font=F('ariblk.ttf', 66), fill=(255, 60, 66), anchor='mm')
q = arr(p); q = np.clip(q + cv2.GaussianBlur(q, (0, 0), 14) * 1.1 + np.array([.05, .02, .16]), 0, 1); finish(q, 'glow_neon', 256, 128)

# --- shop: barber
c = np.zeros((H, W, 3), np.float32) + (.028, .026, .032)
def pane(w, h, x, seed):       # dark room behind glass: photo crops, a street reflection and a few long highlights
    q = np.clip(refl('a', w, h, x, 330, x + 260, 960, (26, 27, 32), 1.5, 5) * .9 + ph('interior_tiles', w, h, (9, 10, 14), 2.2, .3, x=seed * .13, s=.6), 0, 1); r = np.random.default_rng(seed); k = np.zeros((h // 6, w // 6), np.float32)
    for _ in range(7): y = r.integers(4, k.shape[0] - 6); x_ = r.integers(0, k.shape[1] - 12); cv2.line(k, (int(x_), int(y)), (int(x_ + r.integers(8, 30)), int(y + r.integers(-4, 3))), float(r.uniform(.06, .22)), 1)
    for _ in range(2): x_ = r.integers(4, k.shape[1] - 8); cv2.rectangle(k, (int(x_), 3), (int(x_ + r.integers(3, 8)), int(k.shape[0] * r.uniform(.5, .8))), float(r.uniform(.03, .06)), -1)
    return np.clip(q + cv2.resize(k, (w, h), interpolation=cv2.INTER_NEAREST)[..., None] * np.array([.85, .92, 1.]), 0, 1)
def strip(w, h, seed):
    r = np.random.default_rng(seed); q = np.zeros((h, w, 3), np.float32) + (.12, .13, .42); q[h // 5:4 * h // 5] = (.66, .64, .70); p, d = D(q); 
    for x in range(30, w - 40, 78): t = tuple(int(v) for v in np.array([(70, 52, 48), (120, 88, 74), (150, 120, 104)][r.integers(0, 3)])); y = h // 2; d.ellipse((x, y - h * .2, x + 40, y + h * .28), fill=t); d.pieslice((x - 4, y - h * .3, x + 44, y + h * .2), 180, 360, fill=(26, 22, 24)); d.rectangle((x + 46, y - 8, x + 62, y + 14), fill=(90, 90, 130))
    q = arr(p); return cv2.resize(cv2.resize(q, (w // 5, h // 5), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_NEAREST)
for x, w in ((50, 400), (470, 330), (1070, 230)):
    put(c, pane(w, 420, x // 4, x), x, 180); put(c, strip(w, 84, x), x, 500)
p, d = D(c)
for x, w in ((50, 400), (470, 330), (1070, 230)): d.rectangle((x - 6, 176, x + w + 6, 590), outline=(18, 18, 22), width=12)
d.rectangle((830, 176, 1040, 672), fill=(12, 11, 14)); [p.paste(pil(pane(170, 444, 300, 77) * .7), (850, 196))]; d.rectangle((860, 380, 868, 470), fill=(120, 116, 110)); d.rectangle((1210, 200, 1222, 500), fill=(170, 176, 184)); [d.line((90, 300 + k * 8, 180, 296 + k * 8), fill=(40, 60, 150), width=3) for k in range(2)]
c = arr(p); t = np.zeros((82, W, 3), np.float32); p, d = D(t)
for i in range(3):
    for x in range(-1, 19): d.rectangle((x * 80 + (i % 2) * 40, i * 27, x * 80 + (i % 2) * 40 + 77, i * 27 + 25), fill=[(150, 40, 24), (128, 124, 124), (152, 42, 26)][i])
t = arr(p) * ph('grey_plaster_03', W, 82, (255, 255, 255), 1.5, .2); c[590:672, :820] = t[:, :820]; c[590:672, 1050:] = t[:, 1050:]
p, d = D(c); d.rectangle((0, 0, W, 168), fill=(10, 9, 10)); d.rectangle((0, 160, W, 172), fill=(26, 25, 28)); G_ = (188, 152, 76); d.text((700, 66), 'SHARP PRACTICE', font=F('GOUDYSTO.TTF', 66) if os.path.exists(FONTS + 'GOUDYSTO.TTF') else F('georgiab.ttf', 84), fill=G_, anchor='mm'); d.text((700, 130), 'Haircuts & Questionable Advice', font=F('georgiab.ttf', 40), fill=G_, anchor='mm'); finish(arr(p), 'glow_shop_barber', (720, 336))

# --- shop: chip shop
c = np.zeros((H, W, 3), np.float32) + (.40, .44, .48); g = goods(620, 200, 3, 8, [(120, 150, 170), (180, 184, 180), (80, 100, 110), (170, 120, 60)], (60, 74, 84), (150, 160, 166)); g = np.clip(tint(g, (104, 118, 126), .8, .5), 0, 1)
for i, (x, w) in enumerate(((60, 270), (345, 270), (650, 360), (1030, 360))):
    q = refl('b', w, 400, 10 + i * 170, 420, 200 + i * 170, 850, (84, 96, 106), 1.1, 6, .08); q = np.clip(q * np.linspace(1.15, .8, 400)[:, None, None], 0, 1)
    q[236:] = q[236:] * .3 + np.array([.24, .28, .32]) * .7 * ph('Plastic006', w, 164, (255, 255, 255), .3, 0); put(c, q, x, 200)
p, d = D(c); fr = (150, 158, 166)
for x, w in ((60, 270), (345, 270), (650, 360), (1030, 360)): d.rectangle((x - 5, 196, x + w + 5, 656 if x < 600 else 604), outline=fr, width=12)
for x in (290, 362): d.rectangle((x, 370, x + 10, 470), fill=(210, 214, 216))

c = arr(p); st = lambda w, h, col, t, f, sd: over(label(w, h, col, [(t, .5, .5, 'ariblk.ttf', f, (236, 236, 226), 'mm')]), (.2, .2, .2), smooth(noise(h, w, 14, sd), .5, .9) * .5)
put(c, st(56, 80, (176, 42, 38), 'OPEN', .2, 3), 720, 290); put(c, st(66, 66, (56, 112, 170), 'CASH', .3, 5), 1300, 400); put(c, st(70, 40, (170, 160, 40), 'PULL', .5, 7), 120, 350)
def fishmark(x, y, s_): L = Image.new('L', (W, H), 0); q = ImageDraw.Draw(L); q.ellipse((x - s_, y - s_ * .8, x + s_, y + s_ * .8), fill=255); return np.asarray(L).astype(np.float32) / 255
for x, y, s_ in ((800, 500, 52), (1210, 496, 46)): m_ = fishmark(x, y, s_); c = over(c, np.array([.40, .56, .70]) , m_ * .9 * (noise(H, W, 22, int(x)) > .36)); c = over(c, np.array([.07, .09, .11]), np.clip(m_ - fishmark(x - 8, y - 8, s_), 0, 1))
p, d = D(c); d.rectangle((640, 604, 1400, 660), fill=(20, 104, 184))
c = arr(p); f = np.zeros((176, W, 3), np.float32) + (.06, .36, .72); f = f * ph('Paper001', W, 176, (255, 255, 255), 2); p, d = D(f); d.rectangle((0, 0, W, 9), fill=(170, 196, 214)); d.text((780, 80), 'FISH & CHIPS', font=F('ariblk.ttf', 104), fill=(222, 230, 236), anchor='mm'); d.text((70, 156), 'Telephone 020 7946 0143', font=F('arial.ttf', 34), fill=(190, 212, 230), anchor='lm')
for x in (120, 1310): d.pieslice((x - 76, 24, x + 76, 140), 20, 340, fill=(190, 204, 210)); d.ellipse((x + 14, 60, x + 28, 74), fill=(20, 40, 60)); d.polygon([(x - 60, 82), (x - 112, 40), (x - 112, 124)], fill=(190, 204, 210))
put(c, arr(p), 0, 0); finish(c, 'glow_shop_chips', (720, 336))

# --- launderette: sign, back wall, machines, window sill panel, plus N-side shops
f = np.zeros((130, W, 3), np.float32) + (.06, .10, .62); f = f * ph('Paper001', W, 130, (255, 255, 255), 2); p, d = D(f); d.rectangle((0, 0, W - 1, 129), outline=(150, 160, 200), width=6); d.text((720, 52), 'LAUNDERETTE', font=F('trebucbd.ttf', 84), fill=(196, 202, 226), anchor='mm'); d.text((720, 106), 'WASHING    ~    DRYING    ~    SERVICE', font=F('trebucbd.ttf', 30), fill=(170, 178, 212), anchor='mm'); finish(arr(p), 'glow_laund_sign', (512, 48), 64)
c = ph('decrepit_wallpaper', 1024, 512, (72, 58, 24), 1.0, .6); c = over(c, (.42, .50, .50), np.pad(np.zeros((512, 700), np.float32), ((0, 0), (0, 324)), constant_values=1.) * .9); c *= (1 + (noise(512, 1024, 200, 5) - .5) * .4)[..., None]; finish(c, 'glow_laund_wall', (256, 128))
c = ph('concrete_wall_007', 512, 512, (116, 118, 74), .7, .5); p, d = D(c); d.rectangle((20, 24, 492, 110), fill=(134, 138, 96)); [d.ellipse((x, 48, x + 36, 84), fill=(50, 52, 34)) for x in (60, 130, 400)]; d.rectangle((210, 46, 350, 88), fill=(80, 88, 60)); d.ellipse((96, 146, 416, 466), fill=(150, 152, 116)); d.ellipse((126, 176, 386, 436), fill=(26, 28, 20)); d.pieslice((140, 190, 372, 422), 200, 300, fill=(120, 126, 100)); d.ellipse((180, 250, 300, 380), fill=(76, 82, 62)); d.rectangle((0, 0, 511, 511), outline=(40, 40, 24), width=8); finish(arr(p), 'glow_washer', 128)
c = ph('Paper001', 512, 128, (108, 118, 134), 3, .3); c *= (1 + (np.random.default_rng(3).random((128, 512, 1)) - .5) * .3); finish(c, 'glow_laund_sill', (256, 64))
def simple_shop(name, sign, sub, bg, fg, font, seed, pal, inner):
    c = np.zeros((H, W, 3), np.float32) + .06; g = goods(1260, 400, 5, seed, pal, (30, 26, 20), (120, 112, 96)); g = tint(g, inner, 1.0, .8); put(c, lit(g, 1.2, .8), 90, 190); p, d = D(c)
    for x in (90, 410, 620, 830, 1350): d.rectangle((x - 9, 180, x + 9, 640), fill=(70, 70, 72))
    d.rectangle((620, 190, 830, 660), outline=(80, 80, 82), width=16); d.rectangle((90, 590, 620, 650), fill=(54, 40, 30)); d.rectangle((830, 590, 1350, 650), fill=(54, 40, 30)); d.rectangle((0, 0, W, 168), fill=bg); d.text((720, 74), sign, font=F(font, 110), fill=fg, anchor='mm'); d.text((720, 144), sub, font=F('arialbd.ttf', 32), fill=fg, anchor='mm'); finish(arr(p) * .95, name, (720, 336))
simple_shop('glow_shop_offy', 'NIGHT OWL WINES', 'BEERS • WINES • SPIRITS • FAGS • OPEN TIL LATE', (110, 20, 24), (226, 206, 150), 'impact.ttf', 3, [(60, 90, 50), (150, 110, 40), (190, 180, 150), (120, 40, 40), (40, 60, 40)], (116, 92, 48)); simple_shop('glow_shop_pound', 'POUND(ISH)', 'EVERYTHING £1  •  SOME THINGS £2', (196, 180, 140), (110, 34, 28), 'georgiab.ttf', 13, [(190, 180, 160), (130, 90, 60), (90, 110, 120)], (122, 104, 70))

# --- slab tower elevation, brightness as seen (far away, so painted already lit)
def tower(name, seed, floors=11, cols=7, W=896, FH=128):
    H = FH * floors + 110; r = np.random.default_rng(seed); c = ph('concrete_wall_007', W, H, (70, 64, 68), 1.4, .4, s=2); p, d = D(c); cw = W / cols
    for i in range(floors):
        y = 110 + i * FH; d.rectangle((0, y, W, y + 66), fill=(38, 34, 38))
        for k in range(cols):
            x = k * cw; wd = r.random()
            if wd < .6: a, b = x + 14, x + cw * .62; o = r.random() < .15; d.rectangle((a, y + 4, b, y + 64), fill=(226, 142, 14) if o else (30, 31, 38)); [d.rectangle((u, y + 4, u + 5, y + 64), fill=(150, 96, 20) if o else (104, 100, 104)) for u in (a, (a + b) / 2, b)]; d.rectangle((a, y + 4, b, y + 8), fill=(104, 100, 104))
            d.rectangle((x + cw - 12, y, x + cw, y + FH), fill=(58, 53, 57))
        d.rectangle((0, y + 66, W, y + FH), fill=(86, 80, 84)); d.rectangle((0, y + FH - 6, W, y + FH), fill=(44, 40, 44))
    d.rectangle((0, 0, W, 110), fill=(48, 42, 47)); [d.rectangle((k * cw + 40, 34, k * cw + 86, 60), fill=(110, 106, 110)) for k in range(cols)]
    q = arr(p); q = drips(q, seed, 90, .5, 0, (.1, .08, .09), .4); q *= (1 + (noise(H, W, 160, seed) - .5) * .5)[..., None]; finish(q, name, (224, H // 4))
tower('glow_tower_a', 5); tower('glow_tower_b', 9)

# --- street furniture sheet 1: litter bin, cabinet, bench, hut (1024 -> 512)
c = np.zeros((1024, 1024, 3), np.float32); b = ph('Plastic006', 256, 512, (44, 40, 42), .8, .3); p, d = D(b); [d.line((x, 210, x, 480), fill=(20, 18, 20), width=5) for x in range(8, 256, 15)]; d.rectangle((0, 190, 256, 198), fill=(132, 112, 96)); d.rectangle((0, 486, 256, 494), fill=(132, 112, 96)); d.rectangle((28, 70, 228, 176), fill=(16, 15, 16)); d.rectangle((108, 290, 148, 350), fill=(196, 176, 136)); d.rectangle((118, 304, 134, 338), fill=(50, 40, 36)); d.text((128, 240), 'LITTER', font=F('arialbd.ttf', 30), fill=(150, 130, 100), anchor='mm')
b = arr(p); q = ph('Paper001', 190, 76, (150, 146, 136), 5, .4); q *= (.55 + .75 * noise(76, 190, 24, 5))[..., None]; put(b, q, 33, 96); put(c, b, 0, 0); put(c, ph('Plastic006', 256, 128, (40, 36, 38), 1.2, .3), 0, 512)
b = ph('concrete_wall_007', 384, 512, (140, 142, 146), .6, .3); b = drips(rust(b, 8, -.35, 50), 4, 40, .4, 0, (.3, .28, .27)); p, d = D(b); d.rectangle((0, 0, 383, 511), outline=(86, 88, 92), width=8); d.polygon([(200, 60), (240, 136), (160, 136)], fill=(224, 172, 16), outline=(30, 26, 10)); d.text((200, 114), '!', font=F('ariblk.ttf', 44), fill=(24, 20, 10), anchor='mm'); d.rectangle((156, 142, 244, 226), fill=(224, 172, 16)); d.text((200, 162), 'Danger', font=F('arialbd.ttf', 23), fill=(24, 20, 10), anchor='mm'); d.text((200, 190), 'of death', font=F('arialbd.ttf', 17), fill=(24, 20, 10), anchor='mm'); d.ellipse((24, 250, 44, 270), fill=(50, 50, 54)); put(c, arr(p), 256, 0)
b = ph('concrete_wall_007', 192, 512, (128, 130, 134), .6, .3); p, d = D(drips(b, 5, 20, .4)); [d.rectangle((24, y, 90, y + 7), fill=(40, 40, 44)) for y in range(420, 490, 14)]; [d.rectangle((104, y, 170, y + 7), fill=(40, 40, 44)) for y in range(420, 490, 14)]; put(c, arr(p), 640, 0)
b = np.zeros((512, 192, 3), np.float32) + (.10, .10, .11); p, d = D(b); r = np.random.default_rng(4); [d.rectangle((14, y, 178, y + 60), fill=(70, 70, 74), outline=(30, 30, 34)) for y in (20, 100, 180)]; [d.rectangle((24 + 40 * (i % 4), 34 + 80 * (i // 4), 50 + 40 * (i % 4), 64 + 80 * (i // 4)), fill=(150, 150, 146)) for i in range(12)]
for i in range(16): x = 20 + i * 9; d.line([(x, 240), (x + r.integers(-20, 20), 300), (x + r.integers(-26, 26), 380), (x, 500)], fill=[(170, 40, 30), (40, 90, 40), (160, 130, 30), (40, 40, 44), (120, 120, 120)][i % 5], width=6)
[d.rounded_rectangle((20 + 54 * k, 400, 66 + 54 * k, 500), 8, fill=(176, 40, 24)) for k in range(3)]; put(c, arr(p), 832, 0)
put(c, ph('wood_table', 512, 256, (118, 88, 60), 1.0, .5), 256, 512); put(c, ph('Plastic006', 256, 128, (34, 30, 28), .8, .3), 0, 640); put(c, ph('grey_plaster_03', 256, 256, (190, 190, 192), 1, .3), 768, 512)
b = ph('weathered_brown_planks' if os.path.exists(SRC + 'weathered_brown_planks.jpg') else 'brown_planks_03', 512, 128, (130, 104, 92), 1.6, .6); put(c, b, 0, 896); b = ph('worn_mossy_plasterwall', 512, 256, (44, 52, 34), 1.8, .7); b = over(b, (.08, .10, .06), smooth(noise(256, 512, 80, 5), .4, .8) * .7); put(c, b, 512, 768); b = ph('concrete_wall_007', 512, 128, (110, 114, 122), .8, .3); put(c, drips(b, 3, 40, .4), 0, 768)
finish(c, 'street_a', 512)

# --- street furniture sheet 2: clothes bank, cloths, sofa, cone, A-boards, can, bottle, poster
c = np.zeros((1024, 1024, 3), np.float32); b = ph('blue_metal_plate', 384, 512, (30, 62, 122), 1.0, .7); b = drips(rust(b, 3, -.3, 60), 4, 40, .5, 0, (.03, .05, .12)); p, d = D(b); d.rectangle((90, 40, 300, 190), fill=(12, 18, 34)); d.rectangle((110, 130, 290, 188), fill=(110, 110, 100)); d.polygon([(30, 226), (356, 226), (356, 378), (30, 378)], fill=(168, 178, 178)); d.text((193, 268), 'CLOTHES', font=F('ariblk.ttf', 60), fill=(28, 74, 110), anchor='mm'); d.text((193, 336), '& SHOES', font=F('ariblk.ttf', 60), fill=(28, 74, 110), anchor='mm'); d.rectangle((100, 392, 290, 490), fill=(176, 180, 176)); d.text((195, 424), 'no duvets', font=F('segoepr.ttf', 34), fill=(40, 60, 70), anchor='mm'); d.text((195, 464), 'no dogs', font=F('segoepr.ttf', 34), fill=(40, 60, 70), anchor='mm'); put(c, arr(p), 0, 0)
b = ph('blue_metal_plate', 384, 512, (28, 58, 116), 1.0, .7); put(c, over(rust(b, 13, -.35, 60), (.02, .04, .1), smooth(noise(512, 384, 90, 7), .55, .7) * .6), 384, 0)
def cloth(w, h, src, rgb, seed): q = ph(src, w, h, rgb, .8, .7, s=.5); f = noise(h, w, 60, seed, 4, (1.6, .8)); gx = cv2.Sobel(cv2.GaussianBlur(f, (0, 0), 3), cv2.CV_32F, 1, 1, ksize=5); return np.clip(q * (1 + np.clip(gx * 7, -.32, .32))[..., None] * (.6 + .8 * f)[..., None], 0, 1)
put(c, cloth(256, 256, 'denim_fabric', (92, 124, 150), 4), 768, 0); put(c, cloth(256, 256, 'Fabric030', (178, 160, 122), 8), 768, 256)
b = ph('brown_leather', 512, 256, (128, 94, 48), 1.4, .9); b *= (1 + (noise(256, 512, 90, 9) - .5) * .8)[..., None]; p, d = D(b); d.line((0, 128, 512, 128), fill=(40, 26, 12), width=7); d.line((250, 0, 256, 256), fill=(48, 32, 14), width=7); put(c, grime(arr(p), 3, .5), 0, 512)
b = np.zeros((256, 256, 3), np.float32); b[:] = (.78, .30, .10); b[96:180] = (.74, .72, .68); b = b * ph('Plastic006', 256, 256, (255, 255, 255), .8, .1); put(c, grime(b, 6, .5, 60), 512, 512)
put(c, label(192, 256, (44, 88, 140), [('CASH', .5, .18, 'ariblk.ttf', .2, (206, 214, 220), 'mm'), ('MACHINE', .5, .42, 'ariblk.ttf', .13, (206, 214, 220), 'mm'), ('INSIDE', .5, .64, 'ariblk.ttf', .17, (206, 214, 220), 'mm'), ('(sometimes)', .5, .86, 'arialbd.ttf', .1, (180, 190, 200), 'mm')]), 768, 512)
b = label(192, 256, (190, 66, 22), [('CHIPS', .5, .16, 'ariblk.ttf', .2, (236, 206, 120), 'mm'), ('£2', .5, .5, 'ariblk.ttf', .42, (240, 220, 140), 'mm'), ('BIG ONES', .5, .84, 'ariblk.ttf', .14, (236, 206, 120), 'mm')]); put(c, b, 768, 768)
b = np.zeros((128, 128, 3), np.float32) + (.68, .10, .07); p, d = D(b); d.ellipse((20, 30, 108, 100), fill=(66, 130, 50)); d.text((64, 66), 'FIZZ', font=F('ariblk.ttf', 38), fill=(236, 180, 40), anchor='mm'); put(c, arr(p), 512, 768); put(c, ph('Plastic006', 128, 128, (18, 76, 38), 1.2, .5), 640, 768); put(c, ph('concrete_debris', 256, 128, (176, 168, 130), 2.5, .5), 512, 896)
def poster(seed, a, b_, t1, t2):
    q = np.zeros((256, 256, 3), np.float32) + np.array(a) / 255; q = over(q, np.array(b_) / 255, smooth(noise(256, 256, 60, seed, 5), .45, .55)); q = over(q, (.75, .75, .75), smooth(noise(256, 256, 90, seed + 3, 5), .6, .66) * .7); p, d = D(q); d.text((128, 196), t1, font=F('impact.ttf', 64), fill=(196, 196, 190), anchor='mm'); d.text((128, 238), t2, font=F('arialbd.ttf', 22), fill=(190, 190, 186), anchor='mm'); return grime(arr(p), seed, .35, 60)
put(c, poster(4, (34, 64, 140), (160, 40, 36), 'BASS BIN', 'FRI 10 TIL 6'), 0, 768); put(c, poster(11, (30, 58, 130), (170, 60, 44), 'RIDDIM', 'EVERY SATURDAY'), 256, 768); finish(c, 'street_b', 512)

# --- van sheet: side, front, rear
c = np.zeros((1024, 1024, 3), np.float32); wp = ph('Paper001', 1024, 512, (190, 190, 182), 1.5, .3); p, d = D(wp)
d.polygon([(792, 120), (900, 120), (960, 250), (792, 250)], fill=(30, 34, 36)); d.line((770, 60, 770, 420), fill=(110, 110, 106), width=5); d.line((420, 90, 420, 420), fill=(130, 130, 124), width=4); d.line((40, 90, 40, 420), fill=(130, 130, 124), width=4); d.rectangle((60, 262, 770, 272), fill=(150, 150, 144)); d.rectangle((0, 400, 1024, 470), fill=(52, 52, 52)); d.rectangle((690, 280, 740, 296), fill=(50, 50, 50)); d.rectangle((780, 280, 830, 296), fill=(50, 50, 50)); d.rectangle((984, 270, 1024, 330), fill=(150, 146, 120)); d.rectangle((0, 180, 16, 330), fill=(150, 30, 24)); d.text((380, 190), 'R. SOLE & SON', font=F('arialbd.ttf', 60), fill=(150, 152, 152), anchor='mm')
q = arr(p); mud = smooth(np.arange(512)[:, None] / 512 + (noise(512, 1024, 120, 5) - .5) * .5, .5, .95); q = over(q, (.36, .29, .17), mud * .75); q = drips(q, 6, 90, .35, .1, (.3, .25, .16)); q = text(q, (300, 350), 'clean me', 'Inkfree.ttf', 60, (190, 188, 176)); put(c, q, 0, 0)
f = ph('Paper001', 512, 512, (186, 184, 170), 1.5, .3); p, d = D(f); d.polygon([(60, 110), (452, 110), (490, 262), (22, 262)], fill=(26, 30, 32)); d.polygon([(90, 130), (250, 130), (200, 250), (50, 250)], fill=(52, 58, 60)); d.rounded_rectangle((150, 330, 362, 404), 14, fill=(20, 20, 20)); [d.line((158, y, 354, y), fill=(70, 70, 68), width=5) for y in (348, 366, 384)]; d.polygon([(14, 300), (118, 326), (120, 374), (18, 352)], fill=(204, 200, 170)); d.polygon([(498, 300), (394, 326), (392, 374), (494, 352)], fill=(204, 200, 170)); d.rectangle((0, 412, 512, 486), fill=(50, 50, 48)); d.rectangle((186, 424, 326, 458), fill=(206, 200, 170)); d.text((256, 441), 'YB05 LAF', font=F('arialbd.ttf', 28), fill=(30, 30, 26), anchor='mm')
q = arr(p); q = over(q, (.40, .32, .15), smooth(noise(512, 512, 90, 8, 5), .42, .8) * smooth(np.arange(512)[:, None] / 512, .3, .9) * .85); put(c, q, 0, 512)
b = ph('Paper001', 256, 256, (184, 184, 176), 1.5, .3); put(c, over(b, (.34, .28, .17), smooth(noise(256, 256, 60, 3), .5, .8) * .5), 512, 512); w_ = np.zeros((256, 256, 3), np.float32) + .05; p, d = D(w_); d.ellipse((4, 4, 252, 252), fill=(26, 25, 24)); d.ellipse((58, 58, 198, 198), fill=(120, 116, 104)); [d.pieslice((70, 70, 186, 186), a, a + 26, fill=(40, 38, 34)) for a in range(0, 360, 60)]; d.ellipse((108, 108, 148, 148), fill=(80, 76, 68)); put(c, arr(p), 768, 512); finish(c, 'van', 512)

finish(np.zeros((64, 64, 3), np.float32) + (.62, .13, .07), 'glow_red', 8); finish(np.zeros((64, 64, 3), np.float32) + (.26, .50, .27), 'glow_green', 8); finish(np.zeros((64, 64, 3), np.float32) + (1, .72, .25), 'glow_lamp', 8)

# --- cut-outs: railings, badge, rear graffiti, tag, tree, litter, wire
n = 512; a = np.zeros((n, n), np.float32); [cv2.rectangle(a, (x, 14), (x + 11, n), 1., -1) for x in range(8, n, 42)]; cv2.rectangle(a, (0, 44), (n, 62), 1., -1); cv2.rectangle(a, (0, 420), (n, 440), 1., -1); finish(ph('rusty_metal_sheet', n, n, (112, 118, 120), 1, .4), 'cut_railing', 64, 16, 0, a)
L = Image.new('L', (512, 512), 0); ImageDraw.Draw(L).text((256, 262), 'E', font=F('ariblk.ttf', 440), fill=255, anchor='mm'); e = np.asarray(L).astype(np.float32) / 255; o1 = cv2.dilate(e, np.ones((41, 41))); o2 = cv2.dilate(e, np.ones((65, 65))); q = np.zeros((512, 512, 3), np.float32) + .06; q = over(q, (.80, .82, .84), o1 - cv2.dilate(e, np.ones((25, 25)))); bl = ph('blue_metal_plate', 512, 512, (52, 112, 176), 3, .8) * (.5 + noise(512, 512, 16, 4, 2))[..., None]; q = over(q, np.clip(bl, 0, 1), e); finish(q, 'cut_badge', 128, 48, .1, np.maximum(o2, cv2.dilate(e, np.ones((81, 81)))))
W, H = 768, 384; a = np.zeros((H, W), np.float32); L = Image.new('L', (W, H), 0); d = ImageDraw.Draw(L); d.text((384, 200), 'MUGZ', font=F('SHOWG.TTF', 300), fill=255, anchor='mm'); e = np.asarray(L).astype(np.float32) / 255; o = np.clip(cv2.dilate(e, np.ones((25, 25))) - cv2.erode(e, np.ones((9, 9))), 0, 1); a = np.maximum(o * (noise(H, W, 9, 5, 2) > .3), (noise(H, W, 26, 9, 2) > .72) * cv2.dilate(e, np.ones((25, 25)))); finish(np.zeros((H, W, 3), np.float32) + .07, 'cut_mugz', (192, 96), 8, 0, a.astype(np.float32))
L = Image.new('L', (512, 384), 0); d = ImageDraw.Draw(L); d.line([(20, 300), (120, 120), (170, 290), (230, 110), (250, 300), (330, 90), (300, 250), (400, 130), (380, 300), (490, 60), (440, 230), (200, 340), (500, 330)], fill=255, width=15, joint='curve'); d.arc((90, 60, 280, 330), 30, 260, fill=255, width=13); finish(np.zeros((384, 512, 3), np.float32) + .09, 'cut_tag', (128, 96), 8, 0, np.asarray(L).astype(np.float32) / 255)
L = Image.new('L', (512, 100), 0); ImageDraw.Draw(L).text((256, 50), 'gaz woz ere 03', font=F('segoepr.ttf', 62), fill=255, anchor='mm'); finish(np.zeros((100, 512, 3), np.float32) + .72, 'cut_scratch', (256, 50), 8, 0, np.asarray(L).astype(np.float32) / 255)
n = 256; r = np.random.default_rng(8); a = np.zeros((n, n), np.float32); c = np.zeros((n, n, 3), np.float32)
for _ in range(620): q, t = r.uniform(0, 6.283), np.sqrt(r.random()) * 112; x, y, s = int(128 + t * np.cos(q)), int(128 + t * np.sin(q)), int(r.integers(4, 12)); v = r.uniform(.3, 1); cv2.rectangle(a, (x - s, y - s), (x + s, y + s), 1., -1); cv2.rectangle(c, (x - s, y - s), (x + s, y + s), (.17 * v, .20 * v, .06 * v), -1)
for _ in range(60): q, t = r.uniform(0, 6.283), np.sqrt(r.random()) * 118; x, y, s = int(128 + t * np.cos(q)), int(128 + t * np.sin(q)), int(r.integers(2, 6)); cv2.rectangle(a, (x - s, y - s), (x + s, y + s), 0., -1)
finish(c, 'cut_tree', 64, 32, 0, a)
n = 512; a = np.zeros((n, n), np.float32); c = np.zeros((n, n, 3), np.float32); r = np.random.default_rng(12)
for _ in range(26): x, y, q = r.uniform(30, 480), r.uniform(30, 226), r.uniform(0, 6.28); e = (int(x + 26 * np.cos(q)), int(y + 26 * np.sin(q))); m = (int(x + 17 * np.cos(q)), int(y + 17 * np.sin(q))); cv2.line(a, (int(x), int(y)), e, 1., 6); cv2.line(c, (int(x), int(y)), e, (.78, .72, .60), 7); cv2.line(c, m, e, (.80, .42, .12), 7)
for _ in range(110): x, y, s = r.normal(256, 100), r.normal(384, 40), r.uniform(7, 24); k = r.random((7, 2)) * s * 2 + (x - s, y - s); k = cv2.convexHull(k.astype(np.int32)); v = r.uniform(.4, 1); cv2.fillPoly(a, [k], 1.); cv2.fillPoly(c, [k], tuple(float(z * v) for z in ((.78, .75, .62) if r.random() < .75 else (.45, .30, .18))))
finish(c, 'cut_litter', 128, 48, 0, a)

# --- shot H, the launderette's walk-in room: floor, ceiling, walls
n = 1024; q = cv2.GaussianBlur(crop(photo('concrete_wall_007'), 0, 0, .5, .5, n, n), (0, 0), 9); q = tint(q, (92, 146, 138), 2.6, .3)     # wet lino: soft smeared reflections of the lights
s1 = noise(n, n, 300, 61, 5, (1.8, .7)); s2 = noise(n, n, 240, 64, 5, (1.9, .7)); xx = np.tile(np.arange(n, dtype=np.float32), (n, 1)); yy = xx.T.copy(); wv = (noise(n, n, 200, 70, 4) - .5) * 260; s1, s2 = [cv2.remap(k, xx, yy + wv + xx * .25 - 128, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) for k in (s1, s2)]; q = over(q, (.74, .93, .88), smooth(s1, .50, .74) * .6); q = over(q, (.40, .42, .50), smooth(s2, .55, .72) * .7); q = over(q, (.80, .84, .50), smooth(noise(n, n, 200, 66, 3, (1.4, .5)), .78, .9) * .5)
finish(tile(q), 'laund_floor', 512)
# --- laund ceiling
n = 512; q = ph('Paper001', n, n, (84, 78, 84), 1.5, .2); r = np.random.default_rng(6); p, d = D(q)
for _ in range(420): a, b = r.integers(0, n, 2); k = int(r.integers(90, 112)); d.rectangle((a, b, a + r.integers(4, 12), b + r.integers(2, 5)), fill=(k, k - 3, k))
finish(tile(arr(p), .06), 'laund_ceil', 256)
# --- laund two-tone wall
w, h = 1024, 512; a = ph('decrepit_wallpaper', w, h, (176, 160, 146), .7, .3); b = ph('Paper001', w, h, (88, 150, 162), 2.5, .4); r = np.random.default_rng(9); m = cv2.resize((r.random((128, 256)) > .955).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST); b = over(b, (.62, .80, .82), m * .7); y = int(h * (3.5 - 2.3) / 3.5); a[y:] = b[y:]
a = a * (1 + (np.random.default_rng(2).random((1, w, 1)) - .5) * .12); a[int(h * .97):] *= .5; finish(a.astype(np.float32), 'laund_twotone', (512, 256))
# --- laund brown board wall
q = ph('wood_table', 512, 512, (104, 50, 32), .5, .6); q = grime(q, 4, .35, 160); q[:, ::128] *= .5; finish(q, 'laund_brown', 256)
# --- laund washer sheet: front 332 x 448 px = 0.83 x 1.12 m, side panel, top, drum with clothes, soap machine, notice, bench wood and steel, pot
c = np.zeros((1024, 1024, 3), np.float32) + .2; w, h = 332, 448; f = ph('Paper001', w, h, (178, 156, 92), 1.2, .3); f = edge_dark(f, .35, .05); f = grime(f, 3, .22, 160); f[int(h * .86):] = ph('concrete_wall_007', w, h - int(h * .86), (62, 48, 34), 1.2, .4)
f[:74] = ph('metal_plate', w, 74, (138, 142, 142), .8, .2); p, d = D(f); d.rectangle((0, 0, w - 1, 74), outline=(70, 72, 72), width=3); d.rectangle((6, 6, w - 7, 68), outline=(104, 108, 108), width=2)
d.ellipse((34, 14, 82, 62), fill=(92, 98, 100), outline=(50, 52, 54), width=4); d.line((58, 38, 72, 24), fill=(196, 198, 190), width=5)
for yy in (22, 36, 50): d.ellipse((96, yy, 106, yy + 9), fill=(204, 74, 46))
for i, yy in enumerate((18, 27, 36, 45, 54)): d.line((122, yy, 122 + (92, 104, 80, 98, 66)[i], yy), fill=(84, 88, 92), width=3)
d.rectangle((236, 14, 262, 60), fill=(120, 116, 96)); [d.ellipse((241, yy, 251, yy + 9), fill=(214, 176, 78)) for yy in (18, 32, 46)]; d.rounded_rectangle((276, 8, 314, 64), 6, fill=(44, 46, 50), outline=(196, 198, 200), width=3); d.rectangle((290, 20, 300, 50), fill=(150, 152, 156)); d.ellipse((290, 82, 326, 118), fill=(30, 32, 34), outline=(120, 124, 124), width=4); d.ellipse((301, 93, 315, 107), fill=(98, 102, 104))
d.ellipse((38, 118, 294, 374), fill=(58, 62, 62), outline=(20, 22, 22), width=6); d.ellipse((74, 154, 258, 338), fill=(10, 13, 14)); f = arr(p); put(c, f, 0, 0)
q = ph('wood_table', 300, 448, (92, 58, 38), .5, .5); q = grime(q, 6, .3, 80); q[int(448 * .86):] *= .45; q[:14] *= .6; put(c, q, 340, 0)
q = ph('metal_plate', 330, 200, (124, 126, 122), .9, .2); q = grime(q, 9, .5, 60); put(c, q, 644, 0)                                             # top
q = refl('a', 256, 256, 100, 300, 500, 700, (66, 90, 88), 1.6, 8, .3); r = np.random.default_rng(12); p, d = D(q)                                    # drum: tumbling clothes seen through glass
for i in range(26): a = r.uniform(0, 6.28); R_ = r.uniform(0, 74); x, y = 128 + R_ * math.cos(a) if 0 else 128 + R_ * np.cos(a), 150 + R_ * np.sin(a) * .8; k = [(122, 150, 140), (74, 96, 92), (168, 182, 172), (46, 62, 62), (92, 110, 126)][r.integers(0, 5)]; d.polygon([(x + r.uniform(14, 40) * np.cos(t + a), y + r.uniform(10, 30) * np.sin(t + a)) for t in (0, 1.2, 2.4, 3.7, 5)], fill=k)
for i in range(7): d.line((96, 170 + i * 8, 170, 160 + i * 9), fill=(214, 220, 210) if i % 2 else (40, 46, 46), width=4)
q = arr(p); q = cv2.GaussianBlur(q, (0, 0), 1.6); yy, xx = np.mgrid[:256, :256]; q *= np.clip(1.25 - np.hypot(xx - 128, yy - 128) / 150, 0, 1)[..., None]; put(c, q, 644, 204)
q = ph('Paper001', 330, 320, (178, 186, 180), .7, .2); q = grime(q, 14, .25, 90); p, d = D(q); d.rectangle((0, 0, 329, 319), outline=(120, 126, 122), width=6); d.text((165, 44), 'SUDS & CO', font=F('georgiab.ttf', 50), fill=(34, 62, 128), anchor='mm'); d.text((165, 86), 'powder 50p  ·  softener 40p', font=F('trebuc.ttf', 22), fill=(60, 74, 104), anchor='mm')
for i, k in enumerate(((60, 116, 196), (230, 150, 40), (70, 160, 96), (206, 66, 60))): d.rectangle((44 + i * 62, 112, 96 + i * 62, 188), fill=k, outline=(230, 232, 226), width=3); d.ellipse((56 + i * 62, 124, 84 + i * 62, 152), fill=(240, 236, 210)); d.rectangle((54 + i * 62, 162, 86 + i * 62, 172), fill=(240, 240, 236))
d.rectangle((44, 240, 286, 284), fill=(40, 44, 46), outline=(130, 136, 134), width=5); d.rectangle((44, 200, 70, 230), fill=(40, 70, 150)); put(c, arr(p), 0, 456)
q = ph('Paper001', 330, 190, (214, 210, 196), 1.2, .2); p, d = D(q); [d.text((165 + a, y), t, font=F('segoepr.ttf', 46), fill=(24, 22, 24), anchor='mm') for t, a, y in (('BROKEN', -6, 36), ('use the one', 6, 92), ('next door ta', -2, 148))]; put(c, arr(p), 340, 456)
put(c, grime(ph('weathered_planks', 330, 120, (150, 138, 104), 1.4, .4, s=.4), 3, .4), 340, 656); put(c, ph('metal_plate', 200, 180, (52, 56, 54), 1.1, .2), 680, 656); put(c, ph('clay_roof_tiles', 120, 120, (118, 66, 42), .6, .6, s=.1), 890, 656)
finish(c, 'laund_props', 512)
# --- laund basket: blue plastic mesh with holes
w = 512; q = ph('Plastic006', w, w, (26, 92, 214), .8, .5); al = np.ones((w, w), np.float32); r_, c_ = 13, 26
for i in range(c_):
    for j in range(r_): x = int((i + .5) * w / c_); y = int(60 + (j + .5) * (w - 110) / r_); al[y - 11:y + 11, x - 5:x + 6] = 0
q[:60] *= 1.15; q[56:60] *= .5; finish(q, 'cut_basket', 256, 64, alpha=al)
# --- laund door: red frame, wired glass, push plate
w, h = 400, 968; q = ph('Paper001', w, h, (96, 120, 122), 1.5, .3); p, d = D(q); [d.line((x, 0, x, h), fill=(70, 92, 94), width=2) for x in range(0, w, 26)]; [d.line((0, y, w, y), fill=(70, 92, 94), width=2) for y in range(0, h, 26)]
d.rectangle((0, 0, w - 1, h - 1), outline=(170, 34, 24), width=34); d.rectangle((0, 560, w, 604), fill=(170, 34, 24)); d.rectangle((0, h - 150, w, h), fill=(150, 30, 22)); d.rectangle((330, 470, 384, 600), fill=(170, 172, 160)); d.rectangle((90, 120, 310, 260), fill=(222, 218, 200)); d.text((200, 160), 'OPEN', font=F('arialbd.ttf', 58), fill=(30, 60, 130), anchor='mm'); d.text((200, 222), '7 til late', font=F('arial.ttf', 40), fill=(40, 40, 44), anchor='mm'); finish(arr(p), 'laund_door', (128, 256))
q = np.ones((32, 64, 3), np.float32) * (.93, 1, .96); finish(q, 'glow_tube', (16, 8), 8)

import runpy; runpy.run_path(HERE + '/textures_tree.py') if os.path.exists(HERE + '/tex/lit_props_l.png') else None      # leaves and bark come from here

runpy.run_path(HERE + '/textures_laund.py')      # the launderette's own pictures, on top of the ones above
