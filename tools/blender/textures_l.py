"""Service desk of the launderette: green laminate, till, folded washing and a price board on one sheet (photo bases, as the rest)."""
from texlib import *
S = 1024; im = np.zeros((S, S, 3), np.float32) + .12; H = S // 2
g = tint(crop(photo('Plastic006_Color'), 0, 0, 1, 1, H, H), (70, 122, 84), .4, .3); w = tint(crop(photo('concrete_floor_worn_001'), .1, .2, .5, .5, H, H), (140, 160, 140), 1, .1)      # laminate worn pale where the bags slide over it
g = over(g, w, smooth(noise(H, H, 150, 3), .5, .75) * .38); r = np.random.default_rng(5); p = pil(g); d = ImageDraw.Draw(p)
for _ in range(34): x, y, a = r.integers(0, H), r.integers(0, H), r.uniform(-.5, .5); L = r.integers(20, 130); d.line((x, y, x + L * np.cos(a), y + L * np.sin(a)), fill=tuple(int(v) for v in r.choice([[52, 92, 64], [128, 160, 134]])), width=2)
for x, y in ((120, 340), (330, 130), (390, 390)): d.ellipse((x, y, x + 62, y + 62), outline=(58, 84, 60), width=4)
g = arr(p); g[:22] = tint(crop(photo('metal_plate'), 0, 0, 1, .1, H, 22), (128, 130, 126)); g[-22:] = g[:22][::-1]; im[:H, :H] = edge_dark(g, .3, .05)
b = tint(crop(photo('painted_metal_shutter'), .1, .1, .2, .2, H, H), (222, 214, 190), .35, .2); b = drips(mul(b, noise(H, H, 60, 9), .25), 4, 14, .25)                                                 # price board
for y, t, f, z, c in ((62, 'SERVICE WASH', 'impact.ttf', 74, (24, 44, 104)), (156, 'small bag   £8', 'arialbd.ttf', 46, (40, 40, 44)), (222, 'big bag   £12', 'arialbd.ttf', 46, (40, 40, 44)), (288, 'duvet   £15', 'arialbd.ttf', 46, (40, 40, 44)), (372, 'odd socks', 'segoeprb.ttf', 44, (150, 30, 26)), (428, 'not our problem', 'segoeprb.ttf', 44, (150, 30, 26))): b = text(b, (H // 2, y), t, f, z, c)
im[:H, H:] = edge_dark(b, .45, .035)
k = np.zeros((H, H, 3), np.float32); n = 8; cols = ((196, 190, 176), (74, 98, 140), (150, 62, 58), (186, 176, 140), (92, 122, 112), (206, 204, 200), (126, 96, 130), (170, 150, 110))                   # folded towels, one per row
for i, c in enumerate(cols): h = H // n; t = tint(crop(photo('cotton_jersey'), (i * .13) % 1, .1, .25, 1, H, h), c, 1.5, .2); y = np.linspace(-1, 1, h)[:, None, None]; k[i * h:(i + 1) * h] = t * (1.05 - .62 * y ** 4 - .1 * y)
im[H:, :H] = k
t = tint(crop(photo('Plastic006_Color'), .2, .2, .5, .5, H, H), (104, 100, 92), .8, .2); t = mul(t, noise(H, H, 70, 12), .35); p = pil(t); d = ImageDraw.Draw(p); d.rectangle((40, 40, 472, 150), fill=(16, 24, 20)); d.text((452, 96), '8.00', font=ImageFont.truetype(FONTS + 'consolab.ttf', 92), fill=(96, 220, 140), anchor='rm')
for j in range(4):
    for i in range(5): c = (176, 170, 152) if i < 3 else ((150, 48, 40), (62, 112, 78))[i - 3]; x, y = 46 + i * 86, 186 + j * 78; d.rounded_rectangle((x, y, x + 68, y + 58), 8, fill=c, outline=(40, 38, 36), width=4)
im[H:, H:] = edge_dark(arr(p), .4, .05); finish(im, 'laund_desk', 512)
