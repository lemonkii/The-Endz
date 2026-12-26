"""Painted stucco terraces, as in Notting Hill and Primrose Hill: lit_stuc with its walls coloured and its trim, doors, windows and glow left alone. python textures_painted.py"""
import numpy as np, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); a = np.array(Image.open(H + '/tex/lit_stuc.png')).astype(float); c = a[..., :3]; hi, lo = c.max(2), c.min(2)
wall = ((a[..., 3] > 200) & (hi > 70) & (hi - lo < 60)).astype(float); trim = np.clip((hi - 222) / 10, 0, 1)      # the brightest plaster is cornice, sill and frame
W, Hh = 512, 512; y = np.arange(Hh)[:, None] * np.ones((1, W)); low = np.where(y < 40, .25, 1.)                # the cornice stays nearly white
for n, col in dict(p=(1.02, .70, .68), b=(.62, .84, 1.06), y=(1.06, .90, .52)).items():
    m = (wall * (1 - .8 * trim) * low)[..., None]; o = a.copy(); o[..., :3] = np.clip(c * (1 - m) + c * np.array(col) * m, 0, 255); Image.fromarray(o.round().astype('uint8')).save(f'{H}/tex/lit_stuc_{n}.png')
