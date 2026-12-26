"""Pictures for the double-decker and the bus stop, built the way the tutorial does it: a photo of real metal or cloth, tinted, dirtied, lettered, shrunk to 256 colours. python textures_bus.py"""
from texlib import *
C = 256; S = np.zeros((C * 4, C * 4, 3), np.float32); F = lambda n, s: ImageFont.truetype(FONTS + n, s); rng = np.random.default_rng(12)
def T(d, xy, s, f, z, c, a='mm'): d.text(xy, s, font=F(f, z), fill=c, anchor=a)
def put(i, a, w=1, wear=.25): a = arr(a) if isinstance(a, Image.Image) else a; h, W = a.shape[:2]; a = mul(a, smooth(noise(h, W, 50, i + 3, 5), .35, .95), wear); a = np.clip(a + (rng.random((h, W, 1)).astype(np.float32) - .5) * .03, 0, 1); y, x = i // 4 * C, i % 4 * C; S[y:y + h, x:x + W] = a
met = lambda W, H, c, k=.35, s=.35: tint(crop(photo('rusty_painted_metal'), .12, .12, s * W / 256, s * H / 256, W, H), c, k, .2)
def scratch(a, n, c=(.75, .62, .58)):
    h, w = a.shape[:2]; m = np.zeros((h, w), np.float32)
    for _ in range(n): x, y = rng.integers(0, w), rng.integers(0, h); cv2.line(m, (int(x), int(y)), (int(x + rng.integers(-26, 26)), int(y + rng.integers(-3, 4))), float(rng.uniform(.15, .55)), 1)
    return over(a, c, m)
# 0-1 body red, two squares wide: worn enamel, streaks from the window rubbers, road dirt at the foot
r = scratch(drips(met(512, 256, (158, 24, 22)), 3, 60, .35), 40); r = over(r, (.10, .08, .07), smooth(np.linspace(0, 1, 256), .80, 1.05)[:, None] * .75 * smooth(noise(256, 512, 40, 5, 4), .2, .7)); put(0, r, wear=.3)
# 2 cream band, 3 dark chassis rubber
put(2, scratch(drips(met(C, C, (212, 200, 168)), 6, 40, .3), 14, (.4, .32, .26))); put(3, tint(crop(photo('asphalt_02'), .1, .1, .4, .4, C, C), (30, 30, 32), .8))
# 4-5 and 6-7 the adverts between the decks, 2:1... printed paper on the panel, corners lifting
def ad(i, bg, L, pic=None):
    p = Image.new('RGB', (512, 128), bg); d = ImageDraw.Draw(p); pic and pic(d); [T(d, (x, y), s, f, z, c) for x, y, s, f, z, c in L]; a = arr(p); pap = crop(photo('Paper001_Color'), 0, 0, 1, .25, 512, 128).mean(2, keepdims=True); a = a * (pap / pap.mean()) ** .8; a = over(a, (.45, .12, .10), smooth(noise(128, 512, 22, i, 4), .74, .80) * .8); a = drips(a, i, 30, .35); put(i, a, wear=.3); return a
def cup(d): d.rectangle((30, 40, 82, 98), fill=(238, 232, 214)); d.ellipse((30, 90, 82, 108), fill=(238, 232, 214)); d.arc((72, 50, 104, 86), -90, 90, fill=(238, 232, 214), width=8); d.ellipse((32, 34, 80, 48), fill=(110, 62, 30)); [d.arc((40 + k * 14, 8, 52 + k * 14, 34), 90, 270, fill=(220, 220, 210), width=3) for k in range(3)]
def sofa(d): d.rounded_rectangle((24, 44, 128, 84), 10, fill=(150, 60, 40)); d.rounded_rectangle((16, 66, 136, 102), 10, fill=(178, 78, 50)); [d.rectangle((x, 100, x + 8, 114), fill=(40, 26, 18)) for x in (28, 116)]
ad(4, (26, 74, 62), [(310, 46, 'NIGHTINGALE TEAS', 'georgiab.ttf', 37, (240, 226, 180)), (310, 90, 'a proper brew, eventually', 'georgiai.ttf', 25, (222, 214, 190))], cup)
ad(6, (222, 190, 96), [(320, 46, 'SOUTHBANK SOFAS', 'ariblk.ttf', 33, (70, 30, 24)), (320, 90, 'sit down, you look terrible', 'arialbd.ttf', 24, (70, 30, 24))], sofa)
# 8 seat cloth, 9 ribbed deck, 10 ceiling, 11 radiator grille and number plate
f = crop(photo('cotton_jersey'), .1, .1, .5, .5, C, C).mean(2, keepdims=True); f /= f.mean(); q = np.ones((C, C, 3), np.float32) * np.array((96, 24, 30)) / 255
for j in range(16):
    for i in range(16):
        c = {0: (40, 44, 86), 3: (150, 120, 60)}.get((i * 3 + j * 5) % 7)
        if c: q[j * 16 + 3:j * 16 + 13, i * 16 + 3:i * 16 + 13] = np.array(c) / 255
put(8, q * (.5 + .5 * f)); w = tint(crop(photo('weathered_planks'), 0, 0, .6, .6, C, C), (74, 62, 50), .9); w[:, ::16] *= .5; w[:, 1::16] *= 1.3; put(9, w); put(10, drips(met(C, C, (206, 190, 150), .25), 8, 12, .2), wear=.35)
p = pil(met(C, C, (150, 24, 22))); d = ImageDraw.Draw(p); d.rounded_rectangle((34, 16, 222, 160), 12, fill=(16, 16, 18), outline=(150, 146, 136), width=7); [d.line([(46, y), (210, y)], fill=(74, 74, 76), width=4) for y in range(30, 152, 11)]; d.rectangle((60, 186, 196, 222), fill=(226, 180, 40)); T(d, (128, 204), 'WGH 663W', 'arialbd.ttf', 25, (20, 20, 20)); put(11, arr(p))
# 12 stop flag, 13 timetable, 14 shelter roof felt, 15 plain patches: yellow pole, chrome, skin, coats
p, = (Image.new('RGB', (C, C), (168, 28, 26)),); d = ImageDraw.Draw(p); d.rectangle((14, 14, 242, 112), fill=(238, 234, 222)); T(d, (128, 62), 'BUS STOP', 'ariblk.ttf', 37, (168, 28, 26)); [d.rectangle((14 + k * 78, 126, 86 + k * 78, 176), fill=(238, 234, 222)) or T(d, (50 + k * 78, 151), s, 'ariblk.ttf', 25, (24, 24, 26)) for k, s in enumerate(('63', 'N63', '1'))]; T(d, (128, 204), 'towards somewhere else', 'arialbd.ttf', 17, (240, 226, 200)); T(d, (128, 230), 'every 8-80 mins', 'arialbd.ttf', 17, (240, 200, 120)); put(12, scratch(drips(arr(p), 4, 30, .4), 20), wear=.3)
p = pil(crop(photo('Paper001_Color'), 0, 0, 1, 1, C, C) * (.86, .85, .78)); d = ImageDraw.Draw(p); d.rectangle((0, 0, 255, 34), fill=(168, 28, 26)); T(d, (128, 17), '63  Peckham - Kings Cross', 'arialbd.ttf', 17, (244, 240, 230))
for y in range(9):
    for x in range(7): d.text((10 + x * 35, 44 + y * 17), '%02d%02d' % (5 + y * 2, rng.integers(0, 60)), font=F('consola.ttf', 12), fill=(30, 30, 40))
T(d, (128, 212), 'Then three at once', 'arialbd.ttf', 17, (168, 28, 26)); d.line([(12, 232), (244, 232)], fill=(30, 30, 40), width=2); [d.ellipse((16 + k * 37, 226, 28 + k * 37, 238), fill=(168, 28, 26)) for k in range(7)]; put(13, arr(p), wear=.35)
put(14, tint(crop(photo('grey_roof_01'), 0, 0, .6, .6, C, C), (70, 68, 64), 1)); a = np.zeros((C, C, 3), np.float32); cols = [(214, 164, 34), (150, 152, 154), (176, 122, 92), (96, 62, 44), (34, 38, 54), (66, 70, 60), (120, 46, 44), (28, 28, 30), (90, 82, 70), (44, 62, 84), (150, 140, 120), (206, 160, 128), (40, 30, 26), (110, 96, 40), (58, 40, 62), (168, 28, 26)]
for k, c in enumerate(cols): a[k // 4 * 64:k // 4 * 64 + 64, k % 4 * 64:k % 4 * 64 + 64] = tint(crop(photo('cotton_jersey'), .1, .1, .2, .2, 64, 64), c, .5, .1)
put(15, a, wear=.1); finish(S, 'bus_bits', 1024)
# what shines: blinds, lamps, the strip lights, the poster in the shelter
G = Image.new('RGB', (512, 512), (0, 0, 0)); d = ImageDraw.Draw(G); d.rectangle((0, 0, 511, 95), fill=(12, 12, 13)); T(d, (84, 48), '63', 'ariblk.ttf', 74, (250, 232, 170)); T(d, (330, 30), 'PECKHAM', 'arialbd.ttf', 44, (250, 232, 170)); T(d, (330, 72), 'via the long way round', 'arialbd.ttf', 24, (250, 232, 170))
d.rectangle((0, 96, 255, 159), fill=(12, 12, 13)); T(d, (128, 128), '63', 'ariblk.ttf', 54, (250, 232, 170)); d.rectangle((256, 96, 319, 159), fill=(255, 244, 206)); d.ellipse((322, 98, 381, 157), fill=(255, 246, 214)); d.rectangle((384, 96, 447, 159), fill=(255, 40, 24)); d.rectangle((448, 96, 511, 159), fill=(255, 150, 30)); d.rectangle((256, 160, 511, 223), fill=(255, 236, 188))
d.rectangle((0, 224, 191, 511), fill=(36, 62, 92)); [d.line([(20 + k * 24, 250 + (k * 37) % 50), (12 + k * 24, 276 + (k * 37) % 50)], fill=(150, 180, 206), width=3) for k in range(8)]; d.pieslice((40, 296, 150, 400), 180, 360, fill=(226, 180, 50)); d.line([(95, 340), (95, 406)], fill=(240, 236, 226), width=5); T(d, (95, 440), 'STILL', 'impact.ttf', 42, (244, 240, 230)); T(d, (95, 480), 'RAINING', 'impact.ttf', 42, (244, 240, 230))
d.rectangle((192, 224, 383, 511), fill=(150, 70, 34)); d.rounded_rectangle((232, 280, 322, 370), 10, fill=(240, 232, 214)); d.ellipse((234, 270, 320, 294), fill=(96, 54, 30)); d.arc((306, 296, 350, 346), -90, 90, fill=(240, 232, 214), width=9); T(d, (287, 420), "MUSTN'T", 'impact.ttf', 44, (250, 236, 206)); T(d, (287, 464), 'GRUMBLE', 'impact.ttf', 44, (250, 236, 206)); a = arr(G); pap = crop(photo('Paper001_Color'), 0, 0, 1, 1, 512, 512).mean(2, keepdims=True); a[224:] *= ((pap / pap.mean()) ** 1.2)[224:]; finish(a, 'glow_busbits', 512)
