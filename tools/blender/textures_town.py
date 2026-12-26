"""Fronts for inner London: lit_geo (Georgian brown brick over a white ground floor), lit_stuc (white stucco, porches on columns), lit_mans (red brick mansion block with stone bands).
import math
Each is 10 m wide (two houses) and 14 m high: ground 0-3.9, first 3.9-7.6, second 7.6-10.9, top 10.9-14. Real brick, plaster and stone photos underneath. Alpha 0 = a lit window. python textures_town.py"""
from texlib import *
import math
W, H = 1024, 1434; M = W / 10; X = lambda m: int(round(m * M)); Y = lambda m: int(round(H - m * M))
def tilep(n, w_m, col, con=1.1, sat=.5): p = photo(n); k = int(w_m * M); q = cv2.resize(p, (k, k), interpolation=cv2.INTER_AREA); return tint(np.tile(q, (H // k + 1, W // k + 1, 1))[:H, :W], col, con, sat)
def rows(a, m, s): return a
class F_:
    def __init__(s, base): s.a = base.astype(np.float32).copy(); s.al = np.ones((H, W), np.float32)
    def rect(s, x0, y0, x1, y1, src, shade=True):
        z = (slice(Y(y1), Y(y0)), slice(X(x0), X(x1))); s.a[z] = src[z] if isinstance(src, np.ndarray) and src.shape == s.a.shape else np.array(src, np.float32) / 255 * (.94 + .12 * noise(H, W, 30, 77, 3)[z][..., None])
        if shade: s.a[Y(y1):Y(y1) + 2, X(x0):X(x1)] *= 1.18; s.a[Y(y0) - 2:Y(y0), X(x0):X(x1)] *= .6; s.a[Y(y0):Y(y0) + 5, X(x0):X(x1)] *= .72
    def sash(s, cx, y0, w, h, lit, frame, rg, panes=(3, 4), arch=False, reveal=.10):
        x0, x1, y1 = cx - w / 2, cx + w / 2, y0 + h; r = reveal; z = (slice(Y(y1 + r * .4), Y(y0)), slice(X(x0 - r), X(x1 + r))); s.a[z] *= .55                         # shadow of the reveal
        g = np.linspace(1.15, .75, Y(y0) - Y(y1))[:, None, None]; n = X(x1) - X(x0); inside = np.array((.030, .036, .046)) * g + noise(Y(y0) - Y(y1), n, 60, int(cx * 100) + int(y0 * 10), 3)[..., None] * .03
        if lit: warm = np.array(((1, .72, .36), (1, .80, .50), (.98, .66, .30))[rg.integers(0, 3)]); inside = warm * (.62 + .30 * np.linspace(1, .55, Y(y0) - Y(y1)))[:, None, None] * (.85 + .25 * noise(Y(y0) - Y(y1), n, 40, int(cx * 70), 3))[..., None]; s.al[Y(y1):Y(y0), X(x0):X(x1)] = 0
        k = rg.random(); cw = int(n * rg.uniform(.16, .30))
        if k < .7: cur = np.array((.62, .56, .46) if lit else (.17, .16, .15)) * (.75 + .35 * (np.sin(np.arange(cw) * .9) > 0))[None, :, None]; inside = np.broadcast_to(inside, (Y(y0) - Y(y1), n, 3)).copy(); inside[:, :cw] = cur * (.9 if lit else 1); inside[:, -cw:] = cur[:, ::-1] * (.9 if lit else 1)
        elif k < .85: inside = np.broadcast_to(inside, (Y(y0) - Y(y1), n, 3)).copy(); b = int(inside.shape[0] * rg.uniform(.25, .6)); inside[:b] = np.array((.78, .68, .48) if lit else (.24, .23, .21))
        s.a[Y(y1):Y(y0), X(x0):X(x1)] = inside; fr = np.array(frame) / 255
        def bar(a, b, c, d): z = (slice(a, b), slice(c, d)); s.a[z] = fr; s.al[z] = 1
        t = 4; bar(Y(y1), Y(y1) + t, X(x0), X(x1)); bar(Y(y0) - t - 2, Y(y0), X(x0), X(x1)); bar(Y(y1), Y(y0), X(x0), X(x0) + t); bar(Y(y1), Y(y0), X(x1) - t, X(x1)); m = Y(y0 + h * .5); bar(m - 3, m + 3, X(x0), X(x1))
        for i in range(1, panes[0]): c = X(x0 + w * i / panes[0]); bar(Y(y1), Y(y0), c - 1, c + 1)
        for i in range(1, panes[1]): r_ = Y(y0 + h * i / panes[1]); bar(r_ - 1, r_ + 1, X(x0), X(x1))
    def pil(s, f): p = pil(s.a); f(ImageDraw.Draw(p)); s.a = arr(p)
    def save(s, name, seed):
        a = drips(s.a, seed, 90, .28); a = mul(a, smooth(noise(H, W, 130, seed + 1, 5), .42, .9), .28); a = over(a, (.09, .08, .07), smooth(np.linspace(0, 1, H), .955, 1.01)[:, None] * .6 * smooth(noise(H, W, 40, seed + 2, 4), .2, .7)); a = np.where(s.al[..., None] > .5, a, s.a)
        a = cv2.resize(a, (512, 512), interpolation=cv2.INTER_AREA); al = cv2.resize(s.al, (512, 512), interpolation=cv2.INTER_AREA) > .5; a = np.clip(a + (a - cv2.GaussianBlur(a, (0, 0), 1)) * .5, 0, 1); q = pil(a).quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGBA'); q.putalpha(Image.fromarray((al * 255).astype(np.uint8))); q.save(OUT + name + '.png'); print(name, os.path.getsize(OUT + name + '.png') // 1024, 'KB')
WHT = (214, 208, 190)
def door(f, x, w, h, col, light):                          # panelled door, letterbox, fanlight over
    f.rect(x - w / 2 - .12, .15, x + w / 2 + .12, h + .75, (228, 222, 204)); f.rect(x - w / 2, .15, x + w / 2, h, col); L = np.array((1, .78, .42) if light else (.07, .08, .10)); z = (slice(Y(h + .62), Y(h + .06)), slice(X(x - w / 2), X(x + w / 2))); f.a[z] = L * .85; f.al[z] = 0 if light else 1
    def g(d):
        for i in (-1, 1):
            for a, b in ((.35, .95), (1.1, h - .2)): d.rectangle((X(x + i * w * .24) - X(w * .17), Y(b), X(x + i * w * .24) + X(w * .17), Y(a)), outline=tuple(int(v * .55) for v in col), width=3)
        d.rectangle((X(x) - 9, Y(1.05), X(x) + 9, Y(.98)), fill=(196, 160, 70)); d.ellipse((X(x + w * .38) - 4, Y(1.12), X(x + w * .38) + 4, Y(1.12) + 8), fill=(206, 170, 80)); [d.line((X(x), Y(h + .06), X(x) + int(math.cos(t) * X(w / 2)), Y(h + .06) - int(math.sin(t) * X(.56))), fill=(228, 222, 204), width=3) for t in (.5, 1.05, 1.57, 2.1, 2.65)]
    f.pil(g)
def rails(f, y, x0, x1, h=.85, step=.13): f.pil(lambda d: ([d.line((X(x), Y(y), X(x), Y(y + h)), fill=(16, 16, 18), width=3) for x in np.arange(x0, x1, step)], d.line((X(x0), Y(y + h), X(x1), Y(y + h)), fill=(16, 16, 18), width=5), d.line((X(x0), Y(y + .08), X(x1), Y(y + .08)), fill=(16, 16, 18), width=4)))
# ---- Georgian
rg = np.random.default_rng(3); f = F_(tilep('brick_wall_003', 2.2, (118, 92, 66), 1.15, .45)); st = tint(crop(photo('white_rough_plaster'), 0, 0, 1, 1, W, H), WHT, .5, .15)
f.rect(0, 0, 10, 3.75, st, False); f.pil(lambda d: [d.line((0, Y(y), W, Y(y)), fill=(150, 144, 128), width=3) for y in np.arange(.55, 3.7, .48)]); f.rect(0, 3.70, 10, 3.95, (222, 216, 198))
for h, (dc, lit) in enumerate((((26, 34, 58), 1), ((120, 26, 24), 0))):
    x = h * 5; door(f, x + .95, .98, 2.25, dc, lit); [f.sash(x + c, .95, 1.02, 2.1, rg.random() < .35, (232, 228, 214), rg) for c in (2.45, 3.95)]
    for y, hh, p in ((4.35, 2.55, (3, 5)), (8.05, 1.95, (3, 4)), (11.3, 1.35, (3, 2))):
        for c in (.95, 2.45, 3.95): f.pil(lambda d: d.polygon([(X(x + c - .62), Y(y + hh)), (X(x + c + .62), Y(y + hh)), (X(x + c + .74), Y(y + hh + .27)), (X(x + c - .74), Y(y + hh + .27))], fill=(136, 82, 54))); f.sash(x + c, y, .98, hh, rg.random() < .30, (228, 224, 210), rg, p); f.rect(x + c - .6, y - .13, x + c + .6, y, (206, 200, 182))
    f.rect(x + 4.93, 3.95, x + 5.0, 13.4, (70, 56, 44), False)
rails(f, 4.0, .3, 4.7, .8); rails(f, 4.0, 5.3, 9.7, .8); rails(f, .0, 1.75, 4.9, 1.0); rails(f, .0, 6.75, 9.9, 1.0); f.rect(0, 13.35, 10, 13.7, (212, 206, 188)); f.rect(0, 13.7, 10, 14, (196, 190, 172)); f.save('lit_geo', 5)
# ---- stucco
rg = np.random.default_rng(8); st = tint(crop(photo('white_rough_plaster'), .1, .1, .9, .9, W, H), (218, 212, 194), .45, .15); f = F_(st); f.pil(lambda d: [d.line((0, Y(y), W, Y(y)), fill=(172, 166, 148), width=3) for y in np.arange(.5, 3.7, .45)])
for h, (dc, lit) in enumerate((((18, 20, 22), 1), ((30, 62, 48), 1))):
    x = h * 5
    for c in (3.0, 4.3): f.rect(x + c - .62, .85, x + c + .62, 3.3, (226, 220, 202)); f.sash(x + c, 1.0, .92, 2.15, rg.random() < .4, (236, 232, 220), rg, (2, 2))
    f.a[Y(3.3):Y(.05), X(x + .35):X(x + 2.05)] *= .45; door(f, x + 1.2, 1.0, 2.3, dc, lit)
    for c in (.42, 1.98): f.rect(x + c - .17, .0, x + c + .17, 3.35, (232, 226, 208)); f.a[Y(3.3):Y(.3), X(x + c + .04):X(x + c + .17)] *= .72; f.rect(x + c - .24, 0, x + c + .24, .28, (222, 216, 198)); f.rect(x + c - .24, 3.1, x + c + .24, 3.35, (236, 230, 212))
    f.rect(x + .1, 3.35, x + 2.3, 3.85, (236, 230, 212)); f.rect(x + .0, 3.78, x + 2.4, 3.92, (226, 220, 202))
    for y, hh, p in ((4.35, 2.5, (2, 3)), (8.0, 1.95, (2, 2)), (11.25, 1.45, (2, 2))):
        for c in (1.2, 3.0, 4.3):
            f.rect(x + c - .62, y - .05, x + c + .62, y + hh + .16, (230, 224, 206)); f.sash(x + c, y, .94, hh, rg.random() < .32, (236, 232, 220), rg, p); f.rect(x + c - .70, y - .15, x + c + .70, y - .03, (224, 218, 200))
            if y < 5: f.rect(x + c - .78, y + hh + .18, x + c + .78, y + hh + .34, (238, 232, 214))
f.rect(0, 3.72, 2.5, 3.95, (232, 226, 208)); f.rect(0, 7.35, 10, 7.6, (228, 222, 204)); f.rect(0, 10.55, 10, 10.85, (230, 224, 206)); f.rect(0, 13.1, 10, 13.45, (234, 228, 210)); f.rect(0, 13.45, 10, 14, (214, 208, 190)); f.pil(lambda d: [d.rectangle((X(x), Y(13.15), X(x) + 14, Y(12.95)), fill=(204, 198, 180)) for x in np.arange(.1, 10, .36)]); rails(f, 3.95, .1, 4.9, .82, .16); rails(f, 3.95, 5.1, 9.9, .82, .16); f.save('lit_stuc', 15)
# ---- mansion block
rg = np.random.default_rng(14); f = F_(tilep('red_brick_03', 2.2, (134, 58, 42), 1.1, .5)); st = tint(crop(photo('sandstone_blocks_08'), 0, 0, 1, 1, W, H), (196, 182, 152), .7, .3)
f.rect(0, 0, 10, 3.6, st, False); f.pil(lambda d: [d.line((0, Y(y), W, Y(y)), fill=(120, 108, 86), width=3) for y in np.arange(.6, 3.5, .6)])
for y in (3.6, 5.2, 7.35, 9.0, 10.65, 12.2, 13.3): f.rect(0, y, 10, y + (.28 if y in (3.6, 7.35, 10.65, 13.3) else .14), (206, 194, 166))
door(f, 5.0, 1.5, 2.5, (34, 24, 20), 1); f.rect(3.9, 3.25, 6.1, 3.65, (212, 200, 172)); f.pil(lambda d: d.text((X(5), Y(3.45)), 'MANSIONS', font=ImageFont.truetype(FONTS + 'georgiab.ttf', 28), fill=(60, 44, 34), anchor='mm'))
for c in (.95, 2.6, 7.4, 9.05): f.sash(c, .8, 1.15, 2.3, rg.random() < .4, (226, 220, 204), rg, (2, 3))
for y, hh in ((4.25, 2.4), (7.85, 2.2), (11.1, 1.85)):
    for c, w in ((.95, 1.0), (2.6, 1.5), (5.0, 1.0), (7.4, 1.5), (9.05, 1.0)): f.rect(c - w / 2 - .16, y - .12, c + w / 2 + .16, y + hh + .16, (208, 196, 168)); f.sash(c, y, w, hh, rg.random() < .34, (228, 222, 206), rg, (3 if w > 1.2 else 2, 3))
for c in (2.6, 7.4): rails(f, 3.9, c - 1.0, c + 1.0, .85); rails(f, 7.6, c - 1.0, c + 1.0, .85)
f.save('lit_mans', 25)
