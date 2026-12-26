"""Cloth by the yard (sixteen real fabrics on one sheet) and a coal fire, both from photos. For Sew What and The Idle Ferryman."""
from textures_e_head import *
C = [(150, 40, 44), (52, 74, 120), (196, 170, 110), (58, 96, 70), (120, 66, 112), (208, 200, 180), (176, 96, 44), (62, 62, 70), (90, 130, 140), (190, 120, 130), (112, 84, 58), (200, 168, 52), (44, 50, 84), (138, 148, 104), (170, 70, 60), (120, 124, 130)]
P_ = ['cotton_jersey', 'denim_fabric', 'Fabric030_Color', 'denim_fabric_03']; c = np.zeros((512, 512, 3), np.float32); y, x = np.mgrid[:128, :128]
for i, rgb in enumerate(C):
    q = tint(crop(photo(P_[i % 4]), .1, .1, .45, .45, 128, 128), rgb, .9, .3)
    if i % 5 == 1: q = q * np.where((x // 10) % 3 == 0, 1.45, 1.)[..., None]                                                         # stripe
    if i % 5 == 3: q = q * (1 - .28 * ((x // 16) % 2))[..., None] * (1 - .28 * ((y // 16) % 2))[..., None] * 1.25                      # check
    if i % 5 == 4: q = np.where((np.hypot((x % 24) - 12, (y % 24) - 12) < 4)[..., None], np.clip(q * 2.1, 0, 1), q)                   # spot
    fold = .84 + .16 * np.cos(x / 128 * 2 * np.pi * 1.0 + 3.14)[..., None]; put(c, np.clip(q * fold, 0, 1).astype(np.float32), (i % 4) * 128, (i // 4) * 128)
finish(c, 'shop_cloth', 256)
# coals: the photo's own light and dark says where it burns
g = crop(photo('concrete_debris'), .1, .1, .6, .4, 256, 128).mean(2); g = cv2.GaussianBlur(g, (0, 0), 1.2); d = 1 - (g - g.min()) / (g.max() - g.min()); yy = np.mgrid[:128, :256][0] / 128; heat = np.clip(np.clip(d * 1.5 - .42, 0, 1) * (.55 + .6 * yy) + .35 * (noise(128, 256, 40, 5) - .5), 0, 1)
e = np.stack([np.interp(heat, [0, .25, .55, 1], v) for v in ((.05, .42, .95, 1.), (.035, .07, .34, .82), (.03, .03, .05, .34))], 2).astype(np.float32); finish(e, 'glow_embers', (128, 64))
