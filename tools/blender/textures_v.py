"""Walls, floors and signs for the second and third shop of each trade (shopvar.py). Helpers copied from textures_k.py."""
from textures_e_head import *
def brushed(w, h, rgb, seed): b = tint(crop(photo('blue_metal_plate'), 0, 0, .5, .5, w, h), rgb, .3, .1); r = np.random.default_rng(seed); g = cv2.GaussianBlur(r.random((h, w)).astype(np.float32), (0, 0), 14, sigmaY=.7); g = (g - g.mean()) / g.std(); return np.clip(b * (1 + g[..., None] * .06) * (.8 + .4 * noise(h, w, 200, seed + 1))[..., None], 0, 1)
# --- fascia signs: painted or plastic boards with raised letters, joints, screws, dirt and sun fade
def sign(seed, bg, t, f, sz, col, sub='', sf='arialbd.ttf', sz2=34, src='rusty_painted_metal', edge=None, tx=.5, sx=.5, light=False):
    w, h = 2048, 256; c = ph('Plastic006' if light else src, w, h, bg, .5 if light else .55, .25, s=.9); p, d = D(c); y = 104 if sub else 128; s = sz
    while F(f, s).getlength(t) > w * .86: s -= 4
    for k in range(9, 0, -1): d.text((w * tx + k, y + k), t, font=F(f, s), fill=tuple(int(v * .32) for v in bg), anchor='mm')
    d.text((w * tx, y), t, font=F(f, s), fill=col, anchor='mm')
    if sub: d.text((w * sx, 214), sub, font=F(sf, sz2), fill=col, anchor='mm')
    if edge: d.rectangle((0, 0, w, 11), fill=edge); d.rectangle((0, h - 13, w, h), fill=edge)
    [d.line((x, 0, x, h), fill=tuple(int(v * .45) for v in bg), width=4) for x in (w // 3, 2 * w // 3)]; [d.ellipse((x - 5, q - 5, x + 5, q + 5), fill=tuple(int(v * .55) for v in bg)) for x in (24, w // 3 - 22, w // 3 + 22, 2 * w // 3 - 22, 2 * w // 3 + 22, w - 24) for q in (26, h - 26)]
    c = arr(p); n = noise(h, w, 300, seed, 5, (2, .7)); c = c * (.82 + .30 * n)[..., None]; c = grime(c, seed + 1, .42, 170); c = drips(c, seed + 2, 34, .42, 0, (.10, .08, .07), .8); c = rust(c, seed + 3, -.35, 60) if not light else c; c[:26] *= np.linspace(.45, 1, 26)[:, None, None]; c[-22:] = c[-22:] * .72 + np.array([.10, .085, .07]) * .28; return c

CR = (232, 222, 188); n = 512
wall = lambda nm, rgb, sd, src='grey_plaster_03', k=.5: finish(tile(grime(ph(src, n, n, rgb, k, .3), sd, .28, 220)), nm, 256)
wall('shop_wallg', (132, 146, 116), 21); wall('shop_wallb', (118, 138, 150), 22); wall('shop_wallr', (150, 84, 66), 23); wall('shop_wallo', (204, 172, 104), 24)
finish(tile(grime(ph('brick_wall_001', n, n, (184, 172, 152), 1.0, .35), 25, .3, 200)), 'shop_brick', 256)
finish(tile(grime(np.rot90(ph('long_white_tiles', n, n, (92, 130, 104), 1.1, .15, s=.4)).copy(), 26, .25, 200)), 'shop_tileg', 256)
q = ph('decrepit_wallpaper', n, n, (150, 120, 82), .7, .5); y, x = np.mgrid[:n, :n]; m = ((x // 32) % 2).astype(np.float32); f = np.clip(1.4 - np.hypot((x % 64) - 48, (y % 64) - 32) / 9, 0, 1) + np.clip(1.4 - np.hypot((x % 64) - 48, (y % 64) - 14) / 6, 0, 1); q = over(q * (1 - .16 * m)[..., None], np.array((112, 50, 42), np.float32) / 255, np.clip(f, 0, 1) * .55); finish(tile(grime(q, 27, .3, 200)), 'shop_paper', 256)
finish(tile(grime(ph('brown_planks_03', n, n, (142, 108, 72), 1.1, .5), 28, .3, 180)), 'shop_boards', 256)
def lino(nm, a, b, sd): q = ph('concrete_floor_worn_001', n, n, (200, 200, 200), .7, .2); k = np.zeros((n, n, 3), np.float32); y, x = np.mgrid[:n, :n]; c = (((x // 128) + (y // 128)) % 2)[..., None]; q = q * np.where(c == 0, np.array(a), np.array(b)) / 200; finish(tile(grime(q.astype(np.float32), sd, .35, 200), .06), nm, 256)
lino('shop_linob', (82, 100, 118), (178, 174, 158), 29); lino('shop_linor', (118, 48, 40), (186, 174, 150), 30)
q = grime(ph('granite_tile', n, n, (150, 94, 66), .8, .3), 31, .4, 180); [(q.__setitem__((slice(None), slice(x, x + 5)), .36), q.__setitem__((slice(x, x + 5), slice(None)), .36)) for x in range(0, n, 128)]; finish(q, 'shop_tilec', 256)
finish(tile(tint(crop(photo('Fabric030_Color'), 0, 0, .5, .5, n, n), (40, 66, 50), 1.2, .4)), 'shop_carpetg', 256)
W_ = 'weathered_planks'
V = [sign(41, (198, 162, 46), 'CORNER CASE', 'ariblk.ttf', 156, (28, 52, 120), 'OPEN ALL HOURS   ·   WELL, MOST OF THEM', light=True), sign(42, (30, 32, 36), 'BOTTLE NECK', 'impact.ttf', 172, (222, 214, 190), 'OFF LICENCE   ·   COLD BEER   ·   NO TICK', edge=(150, 154, 158)), sign(43, (92, 30, 34), 'Hair Today', 'georgiab.ttf', 168, (222, 196, 130), 'gentlemen   ·   boys   ·   gone in ten minutes', 'georgiai.ttf', 40, W_), sign(44, (150, 72, 38), 'SEW WHAT', 'georgiab.ttf', 168, CR, 'ZIPS   ·   HEMS   ·   CLOTH BY THE YARD', src=W_),
     sign(45, (206, 184, 52), 'NEARLY A QUID', 'impact.ttf', 172, (168, 28, 30), 'TOYS   ·   POTS   ·   THINGS YOU FORGOT', light=True), sign(46, (44, 78, 128), "Bev's Kitchen", 'segoesc.ttf', 172, CR, 'MUGS OF TEA   ·   BREAKFAST TIL IT RUNS OUT'), sign(47, (36, 70, 156), 'CALL ME BACK', 'ariblk.ttf', 150, (232, 232, 224), 'MOBILES   ·   CASES   ·   REPAIRS', light=True), sign(48, (62, 92, 74), 'Spine & Dandy', 'georgiab.ttf', 160, CR, 'used books bought, sold & hoarded', 'georgiai.ttf', 42, W_),
     sign(49, (34, 44, 74), 'FIVE MINUTES AWAY', 'arialbd.ttf', 142, (230, 196, 70), 'MINICABS   ·   ANY TIME   ·   ANYWHERE', light=True), sign(50, (30, 84, 52), 'BULK STANDARD', 'impact.ttf', 168, (232, 226, 204), 'CASH & CARRY   ·   TRADE & PUBLIC', edge=(206, 190, 90)), sign(51, (196, 142, 40), 'SPICE RACKET', 'ariblk.ttf', 152, (112, 36, 22), 'SPICES   ·   PULSES   ·   FRESH HERBS'), sign(52, (156, 70, 32), 'B-SIDES', 'ariblk.ttf', 164, (238, 226, 196), 'VINYL   ·   TAPES   ·   CDs', src=W_)]
c = np.zeros((12 * 256, 2048, 3), np.float32); [put(c, q, 0, i * 256) for i, q in enumerate(V)]; finish(c, 'shop_signs3', (1024, 1536), sharpen=.14)
