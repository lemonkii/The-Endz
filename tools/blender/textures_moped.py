"""The moped's sheet, 512: navy paint, front apron with a slot, square lamp, five-spoke wheels. No badge of any real make. Run: python textures_moped.py, then shot_v.py"""
from texlib import *
from peoplelib import ph, D, arr, cloth, F
im = np.zeros((512, 512, 3), np.float32) + .06; put = lambda a, x, y: im.__setitem__((slice(y, y + a.shape[0]), slice(x, x + a.shape[1])), a[:, :, :3])
NAVY = (40, 52, 100); rg = np.random.default_rng(5)
def paint(w, h, seed, rgb=NAVY):
    y, x = np.mgrid[:h, :w]; q = np.array(rgb, np.float32) / 255 * np.ones((h, w, 1), np.float32); g = ph('metal_plate' if 0 else 'fabric_leather_01', w, h, (128, 128, 128), .5, .2).mean(2); q = q * (.80 + .42 * (g / g.mean() - .5))[..., None]; q = q * (1.16 - .42 * (y / h) ** 1.4)[..., None]; q = q * (1 - .30 * np.clip((y - h * .80) / (h * .2), 0, 1))[..., None]; return q.astype(np.float32)
# body panel: soft shine, a seam, scuffs
p, d = D(paint(250, 250, 1)); d.line((0, 176, 250, 150), fill=(20, 28, 62), width=3); d.line((0, 173, 250, 147), fill=(82, 102, 170), width=1); [d.line((x, y, x + a, y + b), fill=(98, 112, 160), width=1) for x, y, a, b in zip(rg.integers(5, 220, 9), rg.integers(180, 240, 9), rg.integers(6, 26, 9), rg.integers(-4, 5, 9))]; put(arr(p), 0, 0)
# apron: a raised middle, a slot with a light rim, amber corner lamps
q = paint(128, 250, 2); x = np.abs(np.arange(128) - 64); q[:, (x > 36) & (x < 40)] *= .55; q[:, x < 36] *= 1.10; p, d = D(np.clip(q, 0, 1)); d.rounded_rectangle((38, 116, 90, 142), 5, fill=(150, 150, 152), outline=(24, 30, 60), width=2); d.rounded_rectangle((44, 122, 84, 136), 3, fill=(16, 16, 18)); [d.line((44, y, 84, y), fill=(60, 60, 62), width=1) for y in (126, 131)]; [d.rounded_rectangle((a, 40, a + 14, 62), 3, fill=(206, 120, 30), outline=(20, 24, 48), width=2) for a in (6, 108)]; put(arr(p), 256, 0)
put(cloth('fabric_leather_01', 122, 120, (34, 33, 36), 3, .4), 390, 0)                                                                                          # seat
q = ph('fabric_leather_01', 122, 120, (150, 152, 156), .4, .2); q *= (1 + .35 * np.sin(np.arange(120) / 120 * 6.28 * 2))[:, None, None]; put(np.clip(q, 0, 1).astype(np.float32), 390, 126)      # steel
p, d = D(ph('fabric_leather_01', 240, 240, (30, 30, 32), .7, .2)); c = 120                                                                                       # wheel: tyre, rim, five spokes, hub
for i in range(40): a = i / 40 * 6.283; d.line((c + 106 * np.cos(a), c + 106 * np.sin(a), c + 118 * np.cos(a + .08), c + 118 * np.sin(a + .08)), fill=(14, 14, 15), width=3)
d.ellipse((c - 78, c - 78, c + 78, c + 78), fill=(156, 158, 162)); d.ellipse((c - 68, c - 68, c + 68, c + 68), fill=(26, 26, 28))
for i in range(5): a = i / 5 * 6.283; e, f = np.cos(a), np.sin(a); d.polygon([(c + 70 * e - 9 * f, c + 70 * f + 9 * e), (c + 70 * e + 9 * f, c + 70 * f - 9 * e), (c + 18 * e + 15 * f, c + 18 * f - 15 * e), (c + 18 * e - 15 * f, c + 18 * f + 15 * e)], fill=(148, 150, 155), outline=(92, 94, 98))
d.ellipse((c - 26, c - 26, c + 26, c + 26), fill=(120, 122, 126), outline=(70, 70, 74), width=3); d.ellipse((c - 8, c - 8, c + 8, c + 8), fill=(52, 52, 55)); put(arr(p), 0, 256)
q = np.zeros((94, 120, 3), np.float32) + .10; y, x = np.mgrid[:94, :120]; g = np.exp(-((x - 60) / 40.) ** 2 - ((y - 47) / 30.) ** 2); s = (x > 8) & (x < 112) & (y > 8) & (y < 86); q[s] = (np.array((.86, .80, .62)) * (.55 + .45 * g[..., None]) + g[..., None] * .22)[s]; q[s & (x % 13 == 0)] *= .86; put(np.clip(q, 0, 1), 250, 256)      # square lamp
q = np.zeros((50, 130, 3), np.float32) + np.array((.62, .06, .05)); q[:, 62:68] *= .4; q[::6] *= .75; put(q.astype(np.float32), 376, 256)                                                             # tail lamp
p, d = D(np.zeros((60, 130, 3), np.float32) + np.array((.78, .66, .20))); d.rectangle((1, 1, 128, 58), outline=(20, 20, 18), width=2); [d.text((65, y), t, font=F('arialbd.ttf', 25), fill=(18, 18, 18), anchor='mm') for y, t in ((17, 'K 73'), (43, 'BVA'))]; put(arr(p).astype(np.float32), 376, 312)
q = ph('fabric_leather_01', 120, 120, (40, 40, 42), .6, .2); q[:, np.arange(120) % 10 < 3] *= .55; put(q.astype(np.float32), 250, 380); put(ph('fabric_leather_01', 130, 120, (30, 30, 33), .8, .2).astype(np.float32), 376, 380)     # ribbed floor, black plastic
finish(im.astype(np.float32), 'moped', 512)
