"""Pictures for the hire bike: bike_bits (paint, rubber, chrome, saddle, basket board), cut_wheel (spokes) and cut_crate. python textures_bike.py"""
from texlib import *
C = 128; S = np.zeros((C * 4, C * 4, 3), np.float32); F = lambda n, s: ImageFont.truetype(FONTS + n, s)
def put(i, a): a = arr(a) if isinstance(a, Image.Image) else a; y, x = i // 4 * C, i % 4 * C; S[y:y + C, x:x + C] = np.clip(mul(a, smooth(noise(C, C, 30, i + 3, 4), .4, .95), .3), 0, 1)
pt = lambda c, k=.5: tint(crop(photo('rusty_painted_metal'), .2, .2, .2, .2, C, C), c, k, .15)
put(0, pt((172, 34, 28))); put(1, tint(crop(photo('asphalt_02'), .2, .2, .2, .2, C, C), (26, 26, 28), .8)); put(2, tint(crop(photo('metal_plate'), .2, .2, .2, .2, C, C), (158, 160, 164), .5)); put(3, tint(crop(photo('fabric_leather_01'), .2, .2, .3, .3, C, C), (44, 32, 26), .9)); put(4, pt((40, 42, 46))); put(5, pt((206, 200, 182), .4))
p = pil(pt((172, 34, 28))); d = ImageDraw.Draw(p); d.text((64, 46), 'PEDALLO', font=F('ariblk.ttf', 23), fill=(244, 238, 220), anchor='mm'); d.text((64, 76), 'hire bike', font=F('arialbd.ttf', 17), fill=(244, 238, 220), anchor='mm'); d.text((64, 100), 'no refunds', font=F('ariali.ttf', 14), fill=(240, 180, 60), anchor='mm'); put(6, p); p = Image.new('RGB', (C, C), (190, 20, 18)); ImageDraw.Draw(p).ellipse((24, 24, 104, 104), fill=(250, 70, 50)); put(7, p); put(8, np.ones((C, C, 3), np.float32) * (1, .95, .8))
finish(S, 'bike_bits', 512)
n = 512; Y, X = np.mgrid[:n, :n]; r = np.hypot(X - 255.5, Y - 255.5) / 256; a = np.arctan2(Y - 255.5, X - 255.5); al = np.zeros((n, n), np.float32); im = np.ones((n, n, 3), np.float32) * .55
for k in range(18): t = k * np.pi / 9; dx = np.abs((X - 255.5) * np.sin(t) - (Y - 255.5) * np.cos(t) + (9 if k % 2 else -9)); al[(dx < 1.9) & (r < .87) & ((X - 255.5) * np.cos(t) + (Y - 255.5) * np.sin(t) > 0)] = 1
rim = (r > .83) & (r < .90); al[rim] = 1; im[rim] = .66; ty = (r >= .90) & (r <= .995); al[ty] = 1; im[ty] = np.where(((a * 40 / np.pi) % 1 < .5)[..., None], .09, .12)[ty]; hub = r < .085; al[hub] = 1; im[hub] = .42; finish(im, 'cut_wheel', 256, alpha=al)
al = np.zeros((128, 128), np.float32); im = np.ones((128, 128, 3), np.float32) * (.20, .21, .23); al[(X[:128, :128] % 16 < 4) | (Y[:128, :128] % 16 < 4)] = 1; finish(im, 'cut_crate', 64, alpha=al)
