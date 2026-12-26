"""Office ground floors after hours: the frames of the old lit receptions, but with blinds down and dark glass, so nothing that looks open is only a picture. Also dulls the station's street windows. python textures_closed.py"""
from texlib import *
import os, shutil
def keep(n):
    b = HERE + f'/own/{n}_lit.png'
    if not os.path.exists(b): shutil.copyfile(OUT + n + '.png', b)
    im = Image.open(b).convert('RGBA'); return np.asarray(im.convert('RGB')).astype(np.float32) / 255
def save(im, al, n, size=512): q = pil(im).quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGBA'); q.putalpha(Image.fromarray((np.clip(al, 0, 1) * 255).astype(np.uint8))); q.save(OUT + n + '.png'); print(n, os.path.getsize(OUT + n + '.png') // 1024, 'KB')
for n, seed, cols in (('lit_offg', 3, [(8, 124), (134, 252), (262, 380), (392, 506)]), ('lit_offg2', 8, [(18, 124), (132, 252), (260, 380), (388, 494)])):
    a = keep(n); H, W = a.shape[:2]; rg = np.random.default_rng(seed); al = np.ones((H, W), np.float32); y0, y1 = int(H * .235 if n == 'lit_offg' else H * .16), int(H * .965); bar = int(H * .415); cloth = tint(crop(photo('cotton_jersey'), 0, 0, .6, .6, W, H), (128, 124, 112), .5, .1); Y, X = np.mgrid[:H, :W]
    for k, (x0, x1) in enumerate(cols):
        mid = (x0 + x1) // 2
        for u0, u1 in ((x0, mid - 2), (mid + 2, x1)):
            z = (slice(y0, y1), slice(u0, u1)); inside = a[z] * .16 * np.array((.8, .9, 1.05)); sky = np.linspace(.10, .02, y1 - y0)[:, None, None] * np.array((.7, .8, 1.)); a[z] = inside + sky                      # dark glass, a little of the street in it
            drop = [1., .86, .97, .55, 1.][rg.integers(0, 5)] if n == 'lit_offg' else [1., 1., .74, .92][rg.integers(0, 4)]; b1 = int(y0 + (y1 - y0) * drop); bl = cloth[y0:b1, u0:u1] * (.72 + .28 * ((np.arange(b1 - y0) % 7) < 5))[:, None, None] * rg.uniform(.80, 1.05); a[y0:b1, u0:u1] = bl; a[b1 - 4:b1, u0:u1] = .16
            a[y0:y1, u0:u0 + 1] *= .5
    a[bar - 3:bar + 4, 8:W - 8] = (.10, .10, .11); a = mul(a, smooth(noise(H, W, 70, seed + 1, 5), .45, .9), .3); a = over(a, (.10, .08, .06), smooth(Y / H, .90, 1.02) * .5)
    save(np.clip(a, 0, 1), al, n)
