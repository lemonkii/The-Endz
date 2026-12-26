"""Pictures for the petrol station on Abbey Street, and the fox. python textures_fuel.py
fuel_bits 4 x 4 cells of drawn kit and signs, glow_fuel lit signs, lit_fueloff the glass offices over the shop, ground_fore / fore_dry the forecourt (wet and under cover), fuel_pave, fuel_soffit, fuel_rust, fox"""
from texlib import *
import textures_fuelphoto as FP                             # cut from real photographs
rng = np.random.default_rng(21); C = 256; S = np.zeros((C * 4, C * 4, 3), np.float32)
F = lambda n, s: ImageFont.truetype(FONTS + n, s)
CREAM, TEAL, ORNG, DARK, STEEL = (232, 226, 206), (18, 96, 104), (232, 112, 36), (26, 28, 32), (150, 154, 158)
def new(col, w=C, h=C): p = Image.new('RGB', (w, h), col); return p, ImageDraw.Draw(p)
def put(i, p, wear=.25, seed=0):
    # the tutorial's way: the drawing is only paint on a real thing. A photo of worn enamel or steel gives it its surface, then scratches, rust at the edges and rain streaks
    a = arr(p) if isinstance(p, Image.Image) else p; q = np.random.default_rng(seed + i * 7 + 1); ph_ = crop(photo(('rusty_painted_metal', 'blue_metal_plate', 'painted_metal_shutter')[i % 2 if i < 14 else 1]), q.uniform(0, .5), q.uniform(0, .5), .34, .34, C, C).mean(2, keepdims=True); ph_ = ph_ / cv2.GaussianBlur(ph_[..., 0], (0, 0), 40)[..., None]
    a = np.clip(a * (.30 + .70 * np.clip(ph_, .5, 1.5) ** 1.3), 0, 1)
    if i not in (14, 15):
        sc = np.zeros((C, C), np.float32)
        for _ in range(26): x, y = q.integers(0, C, 2); cv2.line(sc, (int(x), int(y)), (int(x + q.integers(-34, 34)), int(y + q.integers(-10, 11))), float(q.uniform(.15, .6)), 1)
        a = over(a, (.62, .60, .56), sc * .6); a = drips(a, seed + i, 16, .28)
    n = noise(C, C, 60, seed + i, 5); a = mul(a, smooth(n, .35, .95), wear * .7); a = np.clip(a + (rng.random((C, C, 1)).astype(np.float32) - .5) * .03, 0, 1); y, x = i // 4 * C, i % 4 * C; S[y:y + C, x:x + C] = a
def T(d, xy, s, f, z, c, a='mm'): d.text(xy, s, font=F(f, z), fill=c, anchor=a)
# 0 pump front: screen, prices, four nozzles in their boots
p, d = new(CREAM); d.rectangle((0, 0, 255, 26), fill=TEAL); T(d, (128, 13), 'BRIMFUL', 'ariblk.ttf', 19, CREAM); d.rectangle((14, 34, 242, 92), fill=DARK)
for y, k, v in ((41, 'POUNDS', '20.01'), (59, 'LITRES', '25.36'), (76, 'PENCE/L', '78.9')): d.rectangle((92, y - 3, 170, y + 11), fill=(122, 142, 104)); T(d, (130, y + 4), v, 'consolab.ttf', 16, (18, 26, 16)); T(d, (206, y + 4), k, 'arialbd.ttf', 11, (220, 220, 210)); T(d, (52, y + 4), ('SALE', 'VOLUME', 'PRICE')[(41, 59, 76).index(y)], 'arialbd.ttf', 11, (220, 220, 210))
for k, (c, n) in enumerate((((40, 130, 60), '95'), ((40, 130, 60), '95'), ((210, 170, 30), '98'), ((24, 24, 26), 'DERV'))):
    x = 14 + k * 58; d.rectangle((x, 98, x + 52, 116), fill=c); T(d, (x + 26, 107), n, 'ariblk.ttf', 14, (250, 250, 244)); d.rectangle((x + 6, 122, x + 46, 214), fill=(46, 46, 50)); d.rectangle((x + 14, 128, x + 38, 146), fill=c); d.polygon([(x + 18, 146), (x + 34, 146), (x + 30, 186), (x + 22, 186)], fill=(20, 20, 22)); d.line([(x + 26, 184), (x + 26, 255)], fill=(14, 14, 15), width=7); d.line([(x + 14, 150), (x + 14, 172), (x + 21, 172)], fill=(150, 150, 154), width=3)
d.rectangle((0, 222, 255, 255), fill=ORNG); [d.line([(40 + k * 58, 184), (40 + k * 58, 255)], fill=(14, 14, 15), width=7) for k in range(4)]; put(0, p, .3)
# 1 pump side, 2 the diesel tank's side, 3 its end
p, d = new(CREAM); d.rectangle((0, 0, 255, 26), fill=TEAL); d.rectangle((0, 222, 255, 255), fill=ORNG); d.rectangle((60, 60, 196, 130), outline=(150, 146, 130), width=3); T(d, (128, 82), 'NO SMOKING', 'arialbd.ttf', 19, (190, 30, 30)); T(d, (128, 108), 'not even that', 'ariali.ttf', 17, (60, 60, 60)); put(1, drips(arr(p), 3, 24, .4), .35)
p, d = new(CREAM); d.rectangle((0, 196, 255, 255), fill=ORNG); d.rectangle((0, 186, 255, 194), fill=TEAL); T(d, (128, 92), 'DERV', 'ariblk.ttf', 66, TEAL); T(d, (128, 146), 'for people who tow things', 'arialbd.ttf', 17, (70, 70, 70)); put(2, rust(drips(arr(p), 5, 40, .5), 8, .4), .4)
p, d = new((206, 200, 182)); [d.line([(30, y), (226, y)], fill=(120, 118, 108), width=6) for y in range(60, 200, 22)]; put(3, drips(arr(p), 9, 30, .5), .4)
# 4 cash machine, 5 night pay hatch notice, 6 no foxes, 7 opening hours
p, d = new((24, 74, 96)); d.rectangle((14, 10, 242, 52), fill=(240, 240, 234)); T(d, (128, 31), 'CASH (£1.85 a go)', 'arialbd.ttf', 22, (24, 74, 96)); d.rectangle((44, 66, 176, 158), fill=(12, 14, 20)); d.rectangle((52, 74, 168, 150), fill=(40, 90, 190)); T(d, (110, 96), 'HAVE YOU', 'arialbd.ttf', 17, (240, 240, 240)); T(d, (110, 118), 'TRIED SAVING?', 'arialbd.ttf', 14, (240, 240, 240)); d.rectangle((188, 74, 232, 84), fill=(20, 220, 120)); d.rectangle((188, 100, 232, 130), fill=(60, 62, 66)); [d.rectangle((60 + x * 28, 174 + y * 17, 82 + x * 28, 187 + y * 17), fill=(196, 198, 200) if x < 3 else ((200, 50, 40), (220, 190, 50), (60, 170, 80), (120, 120, 120))[y]) for x in range(4) for y in range(4)]; d.rectangle((186, 180, 236, 196), fill=(10, 10, 12)); put(4, p, .15)
p, d = new((28, 30, 34)); T(d, (128, 74), 'NIGHT PAY', 'ariblk.ttf', 37, CREAM); T(d, (128, 124), 'Knock. Then knock again.', 'arialbd.ttf', 18, (232, 160, 70)); T(d, (128, 156), "He can hear you.", 'ariali.ttf', 20, (210, 210, 204)); T(d, (128, 204), 'Midnight - 6am', 'arialbd.ttf', 22, CREAM); put(5, p, .15)
p, d = new((240, 240, 234)); d.ellipse((48, 14, 208, 174), outline=(40, 120, 70), width=13); d.polygon([(84, 118), (94, 92), (132, 88), (148, 66), (156, 78), (174, 88), (156, 102), (148, 116), (146, 136), (138, 136), (136, 116), (104, 114), (100, 136), (92, 136), (90, 118), (62, 124)], fill=(20, 20, 22)); T(d, (128, 204), 'DOGS WELCOME', 'ariblk.ttf', 25, (24, 24, 26)); T(d, (128, 234), '(that is not a dog)', 'ariali.ttf', 19, (60, 60, 60)); put(6, p, .1)
p, d = new((240, 240, 234)); d.rectangle((6, 6, 249, 249), outline=TEAL, width=6); T(d, (128, 42), 'OPEN 24 HOURS', 'ariblk.ttf', 25, TEAL); T(d, (128, 84), 'except the ones when', 'arial.ttf', 19, (50, 50, 50)); T(d, (128, 108), "Colin's on his break", 'arial.ttf', 19, (50, 50, 50)); T(d, (128, 160), 'TOILETS', 'ariblk.ttf', 28, (170, 40, 30)); T(d, (128, 196), 'No.', 'ariblk.ttf', 34, (170, 40, 30)); put(7, p, .1)
# 8 wet floor sign, 9 hot drinks machine, 10 poster, 11 poster
p, d = new((226, 178, 30)); d.rectangle((5, 5, 250, 250), outline=(30, 26, 18), width=4); T(d, (128, 38), 'MIND OUT', 'ariblk.ttf', 34, (30, 26, 18)); d.polygon([(128, 64), (206, 186), (50, 186)], outline=(30, 26, 18), width=8); d.line([(108, 118), (140, 134), (122, 160), (168, 172)], fill=(30, 26, 18), width=11); d.ellipse((90, 96, 112, 118), fill=(30, 26, 18)); T(d, (128, 218), 'wet, mostly', 'arialbd.ttf', 27, (30, 26, 18)); put(8, p, .2)
p, d = new((70, 32, 30)); d.rectangle((14, 8, 242, 50), fill=(36, 16, 16)); T(d, (128, 29), 'BREW-ISH', 'georgiab.ttf', 33, (238, 214, 170)); d.rectangle((26, 62, 150, 168), fill=(20, 18, 20)); [d.rectangle((166, 64 + k * 26, 232, 84 + k * 26), fill=(214, 200, 176)) or T(d, (199, 74 + k * 26), n, 'arialbd.ttf', 12, (40, 24, 20)) for k, n in enumerate(('TEA', 'COFFEE', 'SOUP?', 'BOTH'))]; d.rectangle((72, 62, 104, 90), fill=(120, 120, 124)); d.polygon([(70, 122), (106, 122), (101, 162), (75, 162)], fill=(240, 238, 230)); d.rectangle((26, 180, 230, 244), fill=(104, 44, 38)); T(d, (128, 212), 'all 40p, all the same', 'georgiai.ttf', 19, (238, 214, 170)); put(9, p, .12)
def bill(i, bg, lines, fr=None):
    p, d = new(bg); fr and d.rectangle((6, 6, 249, 249), outline=fr, width=5); [T(d, (128, y), t, f, s, c) for t, f, s, y, c in lines]; put(i, arr(p), .2, 30)
bill(10, (200, 46, 38), [('2 PASTIES', 'impact.ttf', 58, 60, (250, 226, 90)), ('1 REGRET', 'impact.ttf', 58, 124, (250, 250, 244)), ('£1.99', 'ariblk.ttf', 48, 196, (250, 226, 90))], (250, 226, 90))
bill(11, (24, 60, 120), [('FREE AIR', 'impact.ttf', 58, 56, (250, 250, 244)), ('50p', 'ariblk.ttf', 60, 124, (240, 180, 50)), ('(for the machine)', 'arialbd.ttf', 22, 176, (230, 230, 236)), ('Water: outside, falling', 'arialbd.ttf', 17, 216, (180, 200, 230))], (240, 180, 50))
# 12 plain plates: cream, teal, orange, dark; 13 plain plates: steel, yellow, cone orange, red; 14 pallet board, 15 rubble and litter
p, d = new(CREAM); d.rectangle((128, 0, 255, 127), fill=TEAL); d.rectangle((0, 128, 127, 255), fill=ORNG); d.rectangle((128, 128, 255, 255), fill=DARK); put(12, p, .3)
p, d = new(STEEL); d.rectangle((128, 0, 255, 127), fill=(226, 178, 30)); d.rectangle((0, 128, 127, 255), fill=(222, 74, 26)); d.rectangle((128, 128, 255, 255), fill=(150, 26, 22)); put(13, p, .3)
put(14, crop(photo('weathered_planks'), .1, .1, .4, .4, C, C), .2); put(15, tint(crop(photo('cotton_jersey'), 0, 0, .5, .5, C, C), (150, 146, 134), .8), .3)
# real things over the drawn ones: the cash machine, the tank's painted steel, and every plain plate
def lay(i, a): y, x = i // 4 * C, i % 4 * C; S[y:y + C, x:x + C] = a
def quarters(L, sd): return np.vstack([np.hstack([FP.plate(L[0], 128, 128, sd), FP.plate(L[1], 128, 128, sd + 1)]), np.hstack([FP.plate(L[2], 128, 128, sd + 2), FP.plate(L[3], 128, 128, sd + 3)])])
lay(4, cv2.resize(FP.cash().astype(np.float32), (C, C), interpolation=cv2.INTER_AREA)); lay(12, quarters((CREAM, TEAL, ORNG, DARK), 40)); lay(13, quarters((STEEL, (226, 178, 30), (222, 74, 26), (150, 26, 22)), 50))
def tank(txt):
    k = 2; a = FP.paint((230, 226, 214), C * k, C * k, .45, .53, .2, .26); a[-60 * k:] = FP.paint(ORNG, C * k, 60 * k); a[-70 * k:-62 * k] = np.array(TEAL) / 255.
    a = FP.write(a, txt); return cv2.resize(FP.grime(a, 23 + len(txt), .5, .1).astype(np.float32), (C, C), interpolation=cv2.INTER_AREA)
lay(2, tank([((256, 176), 'DERV', 'ariblk.ttf', 150, TEAL, 'mm'), ((256, 300), 'for people who tow things', 'arialbd.ttf', 36, (70, 70, 70), 'mm')])); e3 = tank([])
for y in range(54, 176, 20): e3[y:y + 7, 30:226] *= .42; e3[y + 7:y + 9, 30:226] *= 1.15
lay(3, np.clip(e3, 0, 1)); finish(S, 'fuel_bits', 1024)
# ---- lit: 0 fascia strip, 1 shop name, 2 the brand, 3 price board, 4 ceiling light, 5 fridge header
G = Image.new('RGB', (512, 512), (0, 0, 0)); d = ImageDraw.Draw(G)
d.rectangle((0, 0, 511, 71), fill=(150, 146, 128)); d.rectangle((0, 22, 511, 56), fill=(14, 108, 118)); d.rectangle((0, 57, 511, 63), fill=(214, 98, 26))
d.rectangle((0, 72, 511, 159), fill=(12, 92, 102)); d.rectangle((0, 150, 511, 159), fill=(214, 98, 26)); T(d, (256, 111), 'TANKS A LOT', 'ariblk.ttf', 56, (240, 234, 210))
d.rectangle((0, 160, 255, 247), fill=(150, 146, 128)); d.rectangle((0, 182, 255, 228), fill=(14, 108, 118)); T(d, (128, 205), 'BRIMFUL', 'ariblk.ttf', 38, (240, 234, 210)); d.rectangle((0, 229, 255, 236), fill=(214, 98, 26))
d.rectangle((0, 248, 255, 511), fill=(14, 100, 110)); T(d, (128, 282), 'BRIMFUL', 'ariblk.ttf', 40, (240, 234, 210)); d.rectangle((0, 308, 255, 314), fill=(214, 98, 26))
for k, (n, v) in enumerate((('Unleaded', '78.9'), ('Posh one', '84.9'), ('Diesel', '80.9'), ('Pasties', '99.0'))): y = 336 + k * 46; d.rectangle((8, y - 18, 247, y + 20), fill=(20, 22, 26)); T(d, (16, y + 1), n, 'arialbd.ttf', 23, (226, 222, 206), 'lm'); T(d, (240, y + 1), v, 'consolab.ttf', 33, (250, 190, 70), 'rm')
d.rectangle((256, 160, 383, 287), fill=(255, 238, 196)); [d.line([(256 + k, 160), (256 + k, 287)], fill=(236, 214, 164), width=1) for k in range(0, 128, 8)]; [d.line([(256, 160 + k), (383, 160 + k)], fill=(236, 214, 164), width=1) for k in range(0, 128, 8)]
d.rectangle((256, 288, 511, 351), fill=(236, 232, 214)); T(d, (384, 320), 'COLD, PROBABLY', 'ariblk.ttf', 24, (14, 100, 110)); d.rectangle((384, 160, 511, 287), fill=(255, 176, 60)); d.rectangle((256, 352, 511, 511), fill=(252, 236, 196))
# years of weather on it: the tint and dents of a real painted panel, joints with screws, drips under every edge, rust at the seams, bulbs brighter in the middle
def worn(im, seed, k=1., joints=()):
    h, w = im.shape[:2]; ph_ = crop(photo('rusty_painted_metal'), .1, .1, .55 * w / 512, .55 * h / 512, w, h).mean(2); ph_ = ph_ / ph_.mean(); im = im * (1 + (ph_ - 1) * .5 * k)[..., None] * (.80 + .34 * noise(h, w, 90, seed, 4, (2, .7)))[..., None]
    im = drips(im, seed + 1, max(4, w // 14), .5 * k); im = mul(im, smooth(noise(h, w, 46, seed + 2, 5), .5, .92), .45 * k); r_ = tint(crop(photo('rusty_metal_sheet'), .1, .1, .6, .3, w, h), (104, 60, 34), 1.2, 1); lo = smooth(np.linspace(0, 1, h)[:, None] + (noise(h, w, 22, seed + 3, 3) - .5) * .22, .94, 1.04); im = over(im, r_, lo * .6 * k)       # rust only along the bottom edge, where water sits
    for x in joints: im[:, x:x + 2] *= .35; im[:, x + 2:x + 3] *= 1.25
    e = np.minimum(np.arange(h), np.arange(h)[::-1]); im = im * (.62 + .38 * np.clip(e / 7., 0, 1))[:, None, None]; return np.clip(im, 0, 1).astype(np.float32)
G = arr(G).astype(np.float32)
for i_, (x0, y0, x1, y1, k_, j_) in enumerate(((0, 0, 512, 72, 1, (170, 341)), (0, 72, 512, 160, 1, (170, 341)), (0, 160, 256, 248, 1, ()), (0, 248, 256, 328, 1, ()), (0, 328, 256, 512, .55, ()), (256, 160, 384, 288, .5, ()), (256, 288, 512, 352, .7, (384,)), (384, 160, 512, 288, .3, ()))): G[y0:y1, x0:x1] = worn(G[y0:y1, x0:x1], 70 + i_ * 7, k_, j_)
finish(G, 'glow_fuel', 512)
# ---- offices: a concrete frame, dark upper panes, grey panels below; a few people never went home. alpha 1 = takes the light, 0 = shines
W = 512; im = np.zeros((W, W, 3), np.float32); al = np.ones((W, W), np.float32); con = tint(crop(photo('concrete_wall_007'), .1, .1, .6, .6, W, W), (132, 128, 118), 1.1); pan = tint(crop(photo('grey_plaster_03'), .1, .1, .5, .5, W, W), (86, 90, 92), .8); im[:] = con; r2 = np.random.default_rng(11)
for fy in range(2):
    y0 = fy * 256
    for b in range(4):
        x0 = b * 128 + 10; x1 = x0 + 108; im[y0 + 26:y0 + 236, x0:x1] = (.30, .30, .29)
        for h in range(2):
            a, z = x0 + 4 + h * 52, x0 + 50 + h * 52; g = np.linspace(.20, .10, 116)[:, None, None] * np.array([.62, .78, .95]); lit = r2.random() < .15; im[y0 + 32:y0 + 148, a:z] = np.linspace(1, .7, 116)[:, None, None] * np.array([.62, .50, .28]) if lit else g + noise(116, 46, 30, b * 8 + h + fy * 40, 2)[..., None] * .05
            if lit: al[y0 + 32:y0 + 148, a:z] = 0; im[y0 + 40:y0 + 46, a + 6:z - 6] = (.95, .9, .75)
            elif r2.random() < .5: k = int(20 + r2.random() * 60); im[y0 + 32:y0 + 32 + k, a:z] = np.where((np.arange(k) % 5 < 4)[:, None, None], .24, .15) * np.array([1, 1, .95])
            im[y0 + 154:y0 + 230, a:z] = pan[y0 + 154:y0 + 230, a:z]
    im[y0:y0 + 14] = con[y0:y0 + 14] * 1.15; im[y0 + 14:y0 + 18] *= .5
im = drips(im, 6, 50, .4); q = pil(im).quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGBA'); q.putalpha(Image.fromarray((al * 255).astype(np.uint8))); q.save(OUT + 'lit_fueloff.png')
# ---- forecourt: big concrete bays with joints and oil; the same picture twice, because the rain only gets to one of them
B = 1024; g = tint(crop(photo('concrete_floor_worn_001'), 0, 0, 1, 1, B, B), (124, 118, 108), 1.25, .3); m = np.zeros((B, B), np.float32); m[:5] = m[-4:] = 1; m[:, :5] = m[:, -4:] = 1; m[510:516] = 1; m[:, 510:516] = 1; g = mul(g, m, .55); g = mul(g, smooth(noise(B, B, 260, 5, 4), .48, .84), .34); g = mul(g, smooth(noise(B, B, 110, 12, 4), .58, .84), .34); finish(g, 'ground_fore', 512); finish(g * .92, 'fore_dry', 512)
finish(tint(crop(photo('concrete_wall_007'), .2, .2, .5, .5, 512, 512), (150, 150, 144), 1.2), 'fuel_wall', 256)
u = tint(crop(photo('painted_metal_shutter'), .2, .2, .2, .2, 512, 512), (182, 180, 170), .35); u = mul(u, (np.arange(512) % 64 < 5).astype(np.float32)[None].repeat(512, 0), .5); finish(drips(u, 7, 14, .25), 'fuel_soffit', 256)
R_ = tint(crop(photo('rusty_metal_sheet'), 0, 0, 1, 1, 512, 512), (122, 62, 32), 1.5, 1); finish(mul(R_, smooth(noise(512, 512, 70, 3), .5, .75), .75), 'fuel_rust', 256)
# ---- fox: 4 x 4 plates of fur
fx = np.zeros((256, 256, 3), np.float32); cols = [(196, 98, 38), (222, 214, 200), (30, 24, 22), (150, 70, 30), (120, 116, 112), (226, 170, 60), (12, 10, 10), (176, 86, 34)]
for i, c in enumerate(cols + cols): y, x = i // 4 * 64, i % 4 * 64; n = noise(64, 64, 9, 60 + i, 3, (.5, 2))[..., None]; fx[y:y + 64, x:x + 64] = np.array(c) / 255 * (.72 + .55 * n)
finish(fx, 'fox', 128)
