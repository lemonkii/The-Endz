"""Picture sheets for the West End: theatre and cinema signs (all shows and names made up), doors, lanterns, the Chinatown gate. python textures_west.py -> glow_west, lit_west, west_bits"""
from texlib import *
import os
from PIL import ImageDraw, ImageFont
FT = 'C:/Windows/Fonts/'; F = lambda n, s: ImageFont.truetype(FT + n, s); HERE = os.path.dirname(os.path.abspath(__file__))
def fit(d, s, font, w, h):                                  # biggest size that fits
    z = h
    while z > 8 and (d.textlength(s, F(font, z)) > w or z > h): z -= 2
    return F(font, z)
def age(a, seed, k=.4): h, w = a.shape[:2]; a = mul(a, smooth(noise(h, w, 90, seed, 5), .5, 1.), k); return drips(a.astype(np.float32), seed + 1, 12, .25, 0, length=.6)
def bulbs(d, x0, y0, x1, y1, st, r=4, dead=.1, seed=1):
    g = np.random.default_rng(seed); P = [(x, y) for y in (y0, y1) for x in np.arange(x0, x1 + 1, (x1 - x0) / max(1, round((x1 - x0) / st)))] + [(x, y) for x in (x0, x1) for y in np.arange(y0, y1 + 1, (y1 - y0) / max(1, round((y1 - y0) / st)))]
    for x, y in P:
        if g.random() < dead: d.ellipse((x - r, y - r, x + r, y + r), fill=(84, 70, 48)); continue
        d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill=(196, 122, 40)); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 236, 178))
def board(big, small, bg, ink, font, seed, w=1024, h=200):
    m = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(m); f = fit(d, big, font, w * .80, 108); d.text((w / 2, 82), big, font=f, fill=ink, anchor='mm'); d.text((w / 2, 154), small, font=fit(d, small, 'georgiai.ttf', w * .74, 40), fill=ink, anchor='mm'); bulbs(d, 16, 16, w - 16, h - 16, 40, 7, .09, seed)
    a = arr(m); Y, X = np.mgrid[:h, :w] / np.array([h, w])[:, None, None]; a = a * (1.06 - .30 * np.abs(X - .5) - .12 * np.abs(Y - .5))[..., None]; return pil(age(a, seed, .32)).resize((512, 100), Image.LANCZOS)
G = Image.new('RGB', (1024, 1024), (12, 12, 14)); CR, BK, RD, NV, GD = (246, 232, 190), (22, 20, 22), (150, 22, 24), (22, 34, 84), (248, 196, 84)
B = [('STILL RAINING', 'the musical', RD, CR, 'ROCKEB.TTF'), ('PIGEON', 'the musical. Mind your chips', NV, GD, 'ariblk.ttf'), ('THE MOUSE GAVE UP', 'seventieth year. Nobody has told them', CR, BK, 'georgiab.ttf'), ('MIND THE GAP', 'a love story, with delays', (28, 74, 60), CR, 'ROCKEB.TTF'), ('QUEUE', 'now in its fourth hour', CR, RD, 'ariblk.ttf'), ("OH NO IT ISN'T", 'a serious play', (92, 24, 70), GD, 'BRLNSB.TTF'), ('MILD PERIL', 'a thriller, up to a point', BK, (236, 70, 50), 'georgiab.ttf'), ('THE UNDERSTUDY', 'the star is unwell. Again', RD, GD, 'georgiab.ttf'), ('SEQUEL 9', 'prequel 4 in screen two. Sticky floor throughout', (240, 238, 226), BK, 'arialbd.ttf'), ('THE FLEAPIT', 'all seats have been sat in', (20, 40, 110), (240, 240, 250), 'BRLNSB.TTF')]
for i, q in enumerate(B): G.paste(board(*q, 40 + i), (i % 2 * 512, i // 2 * 100))
for i, (s, bg, ink) in enumerate((('THEATRE', (136, 18, 22), CR), ('THEATRE', (20, 34, 78), GD), ('CINEMA', (14, 26, 88), (120, 210, 255)), ('CINEMA', (120, 14, 20), (255, 240, 226)))):
    m = Image.new('RGB', (192, 1024), bg); d = ImageDraw.Draw(m); st = 900 / len(s); [d.text((96, 62 + st * (k + .5)), c, font=F('ariblk.ttf', 104), fill=ink, anchor='mm') for k, c in enumerate(s)]; bulbs(d, 16, 16, 176, 1008, 46, 8, .1, 9 + i); G.paste(pil(age(arr(m), 70 + i, .3)).resize((96, 512), Image.LANCZOS), (i * 96, 508))
def disc(sz, f): Y, X = np.mgrid[:sz, :sz] / (sz - 1) * 2 - 1; return f(X, Y)
Y, X = np.mgrid[:128, :128] / 127.; rib = .82 + .18 * np.abs(np.sin(X * np.pi * 5)); gl = np.exp(-((Y - .55) / .34) ** 2); L = np.stack([rib * (.62 + .40 * gl), rib * (.05 + .26 * gl), rib * (.03 + .06 * gl)], -1); L[:12] = L[-12:] = (.86, .60, .18); G.paste(pil(L), (400, 512))           # a paper lantern, lit from inside
G.paste(Image.new('RGB', (64, 64), (255, 226, 160)), (536, 512))
m = Image.new('RGB', (256, 256), (26, 62, 140)); d = ImageDraw.Draw(m); d.rectangle((6, 6, 249, 249), outline=GD, width=8); d.ellipse((30, 30, 226, 226), outline=GD, width=7)                   # the blue and gold dials at Seven Dials
for k in range(12): t = k / 12 * 2 * np.pi; d.line([(128 + np.cos(t) * r, 128 + np.sin(t) * r) for r in (74, 92)], fill=GD, width=7)
d.polygon([(122, 128), (134, 128), (170, 60)], fill=GD); [d.line([(128, 128), (128 + np.cos(t) * 60, 128 + np.sin(t) * 60)], fill=GD, width=2) for t in np.linspace(.2, np.pi - .2, 9)]; G.paste(pil(age(arr(m), 90, .5) * .55).resize((128, 128), Image.LANCZOS), (616, 512))
m = Image.new('RGB', (768, 192), (132, 14, 16)); d = ImageDraw.Draw(m); d.rectangle((8, 8, 759, 183), outline=GD, width=8); cj = next(f for f in ('msjhbd.ttc', 'msyhbd.ttc', 'msyh.ttc', 'simsun.ttc') if os.path.exists(FT + f)); [d.text((114 + 180 * k, 94), c, font=F(cj, 132), fill=GD, anchor='mm') for k, c in enumerate('倫敦華埠')]; G.paste(pil(age(arr(m), 95, .35)).resize((384, 96), Image.LANCZOS), (400, 660))          # what the real gate says: London Chinatown
m = Image.new('RGB', (1024, 256), (34, 26, 22)); d = ImageDraw.Draw(m); g = np.random.default_rng(3)
for y in (32, 96, 160, 224):
    for x in range(32, 1024, 64): on = g.random() > .08; d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(112, 70, 30) if on else (40, 32, 28)); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 236, 184) if on else (80, 70, 54))
G.paste(m.resize((512, 128), Image.LANCZOS), (400, 780))                                    # the underside of a canopy, all bulbs
for i, c in enumerate(((40, 120, 255), (255, 60, 80), (255, 60, 200), (255, 180, 60))): G.paste(Image.new('RGB', (30, 30), c), (400 + 34 * i, 920))                       # plain neon
finish(arr(G), 'glow_west', (1024, 1024), sharpen=.05)
# ---- the doors under the canopy: glazed double doors, poster cases between them
def doors(seed, frame, glow):
    W, H = 2048, 512; wd = photo('brown_planks_03'); base = tint(crop(photo('granite_tile'), .1, .1, .8, .4, W, H), frame, .7, .2); m = pil(base * .8); d = ImageDraw.Draw(m); P = Image.open(HERE + '/tex/tube_ads.png').convert('RGB'); g = np.random.default_rng(seed); n = 8; st = W / n
    for k in range(n):
        x = int(k * st)
        if k % 2 == 0:                                      # a pair of doors
            for h in (0, 1):
                x0 = x + 16 + h * 112; d.rectangle((x0, 66, x0 + 104, H - 14), fill=(92, 62, 26)); z = np.zeros((372, 80, 3), np.float32); yy = np.linspace(0, 1, 372)[:, None]; z[:] = np.array(glow) * (1.0 - .62 * yy)[..., None]; z *= (.8 + .3 * noise(372, 80, 60, seed + k + h, 4))[..., None]; m.paste(pil(z), (x0 + 12, 78)); d.rectangle((x0 + 12, 300, x0 + 92, 308), fill=(214, 168, 74)); d.rectangle((x0 + (86 if h == 0 else 10), 250, x0 + (94 if h == 0 else 18), 350), fill=(226, 184, 92))
            d.rectangle((x + 14, 14, x + 236, 60), fill=tuple(int(v * 255) for v in glow)); d.line([(x + 125, 14), (x + 125, 60)], fill=(80, 54, 24), width=6)
        else:
            i = int(g.integers(0, 8)); q = P.crop((i % 4 * 256, i // 4 * 480, i % 4 * 256 + 256, i // 4 * 480 + 480)).resize((180, 338), Image.LANCZOS); d.rectangle((x + 26, 66, x + 230, 430), fill=(190, 144, 62)); m.paste(q, (x + 38, 78)); d.rectangle((x + 26, 34, x + 230, 60), fill=(250, 226, 170))
    d.rectangle((0, H - 14, W, H), fill=(30, 28, 28)); a = age(arr(m), seed, .4); return pil(a).resize((1024, 256), Image.LANCZOS)
D = Image.new('RGB', (1024, 512)); D.paste(doors(5, (120, 30, 28), (1.0, .80, .46)), (0, 0)); D.paste(doors(11, (40, 42, 52), (.72, .86, 1.0)), (0, 256)); finish(arr(D), 'lit_west', (1024, 512), sharpen=.08)
# ---- paints and stone, 128 each
Z = lambda n, c, seed, k=.8, s=.12, w=(.1, .1, .5, .5): age(tint(crop(photo(n), *w, 256, 256), c, k, s), seed, .45)
C = [Z('blue_metal_plate', (150, 22, 20), 1), Z('clay_roof_tiles', (34, 92, 66), 2, 1.1, .05, (.1, .1, .35, .35)), Z('blue_metal_plate', (206, 152, 52), 3), Z('blue_metal_plate', (26, 28, 32), 4), Z('sandstone_blocks_08', (206, 200, 184), 5, .7, .1, (.1, .1, .5, .5)), Z('concrete_wall_007', (212, 208, 196), 6, .6, .1), Z('blue_metal_plate', (24, 58, 46), 7), Z('grey_roof_01', (96, 108, 116), 8), Z('blue_metal_plate', (86, 24, 28), 9), Z('cotton_jersey', (44, 104, 70), 10, .7), Z('weathered_planks', (120, 86, 52), 11), Z('blue_metal_plate', (232, 228, 214), 12)]
# striped canvas, a tartan rug, food and drink, and white feathers
u_ = np.arange(256); cv = photo('denim_fabric') if os.path.exists(HERE + '/src_textures/denim_fabric.jpg') else photo('concrete_wall_007'); wv = crop(cv, .1, .1, .4, .4, 256, 256).mean(2, keepdims=True); wv = .75 + .25 * wv / max(.01, wv.mean())
st_ = np.where(((u_ // 32) % 2)[None, :, None] == 0, np.array([[[.16, .40, .24]]]), np.array([[[.80, .77, .66]]])).repeat(256, 0) * wv
bx = lambda per, w, o=0: ((u_ + o) % per < w).astype(np.float32); tx_ = lambda per, w, o, c, k: (bx(per, w, o)[None, :, None] * .5 + bx(per, w, o)[:, None, None] * .5) * k * np.array(c)
rug = np.ones((256, 256, 3)) * np.array([.10, .15, .27]) + tx_(64, 26, 0, (.05, .22, .14), 1.) + tx_(64, 4, 44, (.75, .16, .12), .9) + tx_(64, 3, 13, (.7, .62, .3), .7); rug = rug * wv
fd = Image.new('RGB', (256, 256), (206, 172, 122)); d = ImageDraw.Draw(fd)
for y in range(128): k = y / 128; d.line([(0, y), (63, y)], fill=(255, 248, 226) if y < 30 else (int(226 - 40 * k), int(150 - 40 * k), int(34 - 14 * k)))      # a pint: head, then beer
for x in (8, 22, 40, 54): d.line([(x, 34), (x, 126)], fill=(246, 190, 80), width=2)
d.rectangle((64, 0, 127, 127), fill=(30, 74, 150)); d.rectangle((64, 40, 127, 84), fill=(240, 226, 180)); d.text((96, 62), 'SALT', font=F('ariblk.ttf', 18), fill=(150, 26, 24), anchor='mm')                                  # a crisp packet
d.rectangle((128, 0, 255, 127), fill=(196, 154, 100)); d.rectangle((136, 50, 247, 76), fill=(226, 206, 166)); d.rectangle((0, 128, 127, 255), fill=(236, 214, 160)); d.rectangle((0, 180, 127, 200), fill=(120, 158, 60)); d.rectangle((0, 200, 127, 212), fill=(196, 60, 46)); d.rectangle((128, 128, 255, 255), fill=(222, 116, 36))
C += [age(st_.astype(np.float32), 21, .3), age(rug.astype(np.float32), 22, .25), age(arr(fd), 23, .3), Z('concrete_wall_007', (238, 236, 228), 24, .8, .05)]
S = np.zeros((1024, 1024, 3), np.float32) + .1
for i, c in enumerate(C): S[i // 4 * 256:i // 4 * 256 + 256, i % 4 * 256:i % 4 * 256 + 256] = c
finish(S, 'west_bits', (512, 512))
