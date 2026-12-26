"""Fronts for the big sights: lit_class (Portland stone, columns, two rows of tall windows), lit_perp (pale stone, pointed windows with tracery), lit_terra (red brick and stone bands, round-headed windows),
lit_picc (the curved screens at Piccadilly Circus, with made-up adverts), glow_dial. Same method as textures_town.py. python textures_sights.py"""
import re, os, math
_s = open(os.path.dirname(os.path.abspath(__file__)) + '/textures_town.py', encoding='utf8').read(); exec(_s[_s.index('from texlib'):_s.index('# ---- Georgian')])
rg = np.random.default_rng(4)
def stone(col, name='sandstone_blocks_08', w=3.2, con=.8): return tilep(name, w, col, con, .25)
def arch(f, cx, y0, w, h, frame, lit, pointed, bars=2):       # a tall window with a round or pointed head, stone frame, leaded glass
    x0, x1 = X(cx - w / 2), X(cx + w / 2); top = y0 + h; sp = top - (w * .85 if pointed else w / 2); N = 14
    def curve(k, g=0.):
        a = w / 2 + g; P = [(cx - a, y0 - g)]
        for i in range(N + 1):
            t = i / N
            if pointed: x = -a + a * t; y = sp + (top + g - sp) * math.sin(math.acos(max(-1, min(1, 1 - t))) ) ** .9
            else: x = -a * math.cos(t * math.pi / 2); y = sp + a * math.sin(t * math.pi / 2)
            P.append((cx + x, y))
        P += [(2 * cx - x, y) for x, y in P[::-1]]; return [(X(x), Y(y)) for x, y in P]
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(curve(0, .22), fill=255); f.a = np.where((np.asarray(m) > 0)[..., None], np.array(frame) / 255 * (.95 + .1 * noise(H, W, 30, 5, 3)[..., None]), f.a)
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(curve(0, .05), fill=255); f.a[np.asarray(m) > 0] *= .4
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(curve(0), fill=255); k = np.asarray(m) > 0; g = np.array((.05, .055, .075)) * (.8 + .5 * noise(H, W, 26, int(cx * 9), 3))[..., None]
    if lit: g = np.array((1, .72, .36)) * (.55 + .35 * noise(H, W, 60, int(cx * 9), 3))[..., None]; f.al[k] = 0
    f.a = np.where(k[..., None], g, f.a); fr = np.array(frame) / 255 * .9
    q = Image.new('L', (W, H)); d = ImageDraw.Draw(q); [d.line((X(cx - w / 2 + w * i / (bars + 1)), Y(y0), X(cx - w / 2 + w * i / (bars + 1)), Y(sp + (.3 if pointed else 0))), fill=255, width=8 if pointed else 5) for i in range(1, bars + 1)]; [d.line((x0, Y(y), x1, Y(y)), fill=255, width=4) for y in np.arange(y0 + 1.1, sp, 1.1)]
    if pointed: [d.arc((X(cx + s * w / 4) - X(w * .24), Y(sp + w * .55), X(cx + s * w / 4) + X(w * .24), Y(sp - w * .1)), 180, 360, fill=255, width=7) for s in (-1, 1)]; d.ellipse((X(cx) - X(w * .17), Y(sp + w * .72), X(cx) + X(w * .17), Y(sp + w * .38)), outline=255, width=7)
    b = (np.asarray(q) > 0) & k; f.a[b] = fr; f.al[b] = 1
# ---- classical: 10 m wide, 14 high
f = F_(stone((206, 202, 186), 'white_rough_plaster', 3, .5)); f.pil(lambda d: [d.line((0, Y(y), W, Y(y)), fill=(150, 146, 132), width=4) for y in np.arange(.55, 4.0, .55)])
for i in range(3): c = 10 / 6 * (2 * i + 1); f.rect(c - .85, .9, c + .85, 3.5, (214, 210, 194)); f.sash(c, 1.0, 1.25, 2.3, i == 1, (224, 220, 206), rg, (3, 4))
f.rect(0, 4.0, 10, 4.35, (222, 218, 202))
for i in range(3):
    c = 10 / 6 * (2 * i + 1); f.rect(c - .95, 5.0, c + .95, 8.6, (218, 214, 198)); f.sash(c, 5.15, 1.35, 3.1, rg.random() < .5, (226, 222, 208), rg, (3, 5)); f.pil(lambda d: d.polygon([(X(c - 1.15), Y(8.65)), (X(c + 1.15), Y(8.65)), (X(c), Y(9.35))], fill=(226, 222, 206), outline=(140, 136, 122)))
    f.rect(c - .8, 9.75, c + .8, 11.5, (216, 212, 196)); f.sash(c, 9.85, 1.2, 1.5, rg.random() < .3, (222, 218, 204), rg, (3, 2))
for i in range(4):
    c = 10 / 3 * i
    if i in (0, 3): a, b = (0, .42) if i == 0 else (9.58, 10)
    else: a, b = c - .42, c + .42
    f.rect(a, 4.35, b, 12.0, (226, 222, 206)); f.a[Y(12):Y(4.35), X(b) - 9:X(b)] *= .72; f.rect(max(0, a - .1), 11.6, min(10, b + .1), 12.0, (232, 228, 212)); f.rect(max(0, a - .1), 4.35, min(10, b + .1), 4.7, (220, 216, 200))
f.rect(0, 12.0, 10, 12.6, (220, 216, 200)); f.rect(0, 12.6, 10, 13.05, (232, 228, 212)); f.pil(lambda d: [d.rectangle((X(x), Y(12.62), X(x) + 15, Y(12.42)), fill=(196, 192, 176)) for x in np.arange(.08, 10, .4)]); f.rect(0, 13.05, 10, 14, (206, 202, 186)); f.pil(lambda d: [d.rectangle((X(x), Y(13.8), X(x) + 26, Y(13.15)), fill=(150, 146, 132)) for x in np.arange(.2, 10, .55)]); f.save('lit_class', 45)
# ---- perpendicular gothic
f = F_(stone((196, 184, 156)))
for i in range(2): c = 2.5 + 5 * i; arch(f, c, .9, 2.5, 5.4, (212, 200, 172), i == 0, True); arch(f, c, 7.4, 2.5, 4.9, (212, 200, 172), i == 1, True)
for c in (0, 5, 10): a, b = max(0, c - .42), min(10, c + .42); f.rect(a, 0, b, 13.2, (208, 196, 168)); f.a[Y(13.2):, X(b) - 10:X(b)] *= .66; [f.rect(max(0, a - .08), y, min(10, b + .08), y + .22, (220, 208, 180)) for y in (3.2, 6.7, 10.2)]
f.rect(0, 6.5, 10, 6.85, (214, 202, 174)); f.rect(0, 12.7, 10, 13.1, (216, 204, 176)); f.rect(0, 13.1, 10, 14, (200, 188, 160)); f.pil(lambda d: [d.rectangle((X(x), Y(14), X(x) + 34, Y(13.5)), fill=(30, 26, 34)) for x in np.arange(.3, 10, .83)]); f.save('lit_perp', 46)
# ---- red brick and stone, round heads
f = F_(tilep('red_brick_03', 2.2, (146, 66, 44), 1.05, .5)); st = (208, 180, 140)
for y in (0, 1.5, 3.0, 5.0, 6.6, 8.2, 9.9, 11.4, 12.7): f.rect(0, y, 10, y + (.34 if y in (5., 9.9, 12.7) else .14), st)
for i in range(3): c = 10 / 6 * (2 * i + 1); arch(f, c, .8, 1.7, 3.9, st, i == 2, False, 1); arch(f, c, 5.7, 1.5, 3.7, st, i == 0, False, 1); [arch(f, c + s * .55, 10.5, .8, 1.9, st, (i + s) % 3 == 0, False, 0) for s in (-1, 1)]
f.rect(0, 13.3, 10, 14, (198, 168, 128)); f.pil(lambda d: [d.rectangle((X(x), Y(13.75), X(x) + 20, Y(13.4)), fill=(110, 62, 44)) for x in np.arange(.15, 10, .5)]); f.save('lit_terra', 47)
# ---- the screens: 1024 x 512, all of it lit
im = Image.new('RGB', (1024, 512)); d = ImageDraw.Draw(im); F = lambda n, s: ImageFont.truetype(FONTS + n, s)
def grad(x0, y0, x1, y1, a, b): im.paste(Image.fromarray((np.linspace(0, 1, y1 - y0)[:, None, None] * (np.array(b) - a) + np.array(a)).repeat(x1 - x0, 1).astype(np.uint8)), (x0, y0))
def t(x, y, s, n, z, c): d.text((x, y), s, font=F(n, z), fill=c, anchor='mm')
grad(0, 0, 420, 256, (190, 20, 24), (110, 4, 12)); t(210, 96, 'FIZZ', 'ariblk.ttf', 118, (255, 250, 240)); t(210, 190, "It's mostly sugar", 'georgiai.ttf', 34, (255, 226, 190)); grad(424, 0, 760, 256, (12, 40, 130), (20, 120, 200)); t(592, 84, 'SOMEWHERE', 'ariblk.ttf', 40, (255, 255, 255)); t(592, 134, 'WARMER', 'ariblk.ttf', 52, (255, 222, 90)); t(592, 200, 'from £19*   *not really', 'arial.ttf', 24, (220, 236, 255)); d.ellipse((690, 14, 748, 72), fill=(255, 220, 80))
grad(764, 0, 1024, 170, (250, 190, 30), (240, 120, 10)); t(894, 60, 'BRB', 'ariblk.ttf', 66, (40, 16, 4)); t(894, 124, 'the phone network', 'arialbd.ttf', 23, (60, 26, 6)); grad(0, 260, 330, 512, (16, 16, 20), (44, 44, 60)); t(165, 340, 'TWO SUGARS', 'impact.ttf', 62, (240, 60, 130)); t(165, 420, 'THE MUSICAL', 'georgiab.ttf', 33, (255, 236, 214)); t(165, 468, 'now in its 31st year', 'georgiai.ttf', 22, (200, 190, 210))
grad(334, 260, 760, 512, (0, 116, 96), (0, 60, 66)); t(547, 340, 'mild', 'georgiab.ttf', 104, (244, 250, 236)); t(547, 440, 'peri peri. for the nervous.', 'arialbd.ttf', 26, (220, 244, 190)); grad(764, 174, 1024, 512, (90, 20, 140), (30, 8, 70)); t(894, 260, 'NIGHT', 'ariblk.ttf', 56, (255, 255, 255)); t(894, 320, 'TUBE', 'ariblk.ttf', 66, (120, 240, 255)); t(894, 410, 'Fri & Sat', 'arialbd.ttf', 34, (255, 230, 250)); t(894, 456, 'mind the everything', 'arial.ttf', 23, (214, 190, 240))
a = np.asarray(im).astype(np.float32) / 255; a[::4] *= .82; a[:, ::4] *= .90; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).quantize(256, dither=Image.Dither.NONE); im.save(OUT + 'glow_picc.png')
