"""The launderette's and the vape shop's boards, on the same worn painted board as every other shop's (textures_k.py sign). python textures_laundsign.py"""
from textures_e_head import *
s_ = open(HERE + '/textures_k.py', encoding='utf8').read(); exec(s_[s_.index('def sign('):s_.index('c = np.zeros((16 * 256')])
finish(sign(61, (28, 50, 128), 'LAUNDERETTE', 'trebucbd.ttf', 172, (226, 222, 204), 'WASHING   ·   DRYING   ·   SERVICE', 'trebucbd.ttf', 40), 'laund_sign', (1024, 128), sharpen=.14)
finish(sign(62, (30, 29, 33), 'HUFF & PUFF', 'impact.ttf', 176, (226, 188, 40), 'E-LIQUIDS   ·   COILS   ·   CLOUDS', 'arialbd.ttf', 36, 'weathered_planks', tx=.46, sx=.46), 'vape_sign', (1024, 128), sharpen=.14)
# the brand panel under the vape shop's glass: the same stickers, on a scuffed white board that has met a lot of trainers
c = cv2.resize(cv2.imread(HERE + '/tex/vape_panel.png')[:, :, 2::-1].astype(np.float32) / 255, (1024, 236), interpolation=cv2.INTER_CUBIC); m = crop(photo('rusty_painted_metal'), .1, .2, .7, .2, 1024, 236).mean(2); c = np.clip(c, 0, 1) * (.72 + .28 * m / m.mean())[..., None] * (.70 + .36 * noise(236, 1024, 180, 64, 5, (2, .7)))[..., None] * (.90, .87, .80)
c = grime(c.astype(np.float32), 65, .5, 120); c = drips(c, 66, 40, .5); c = rust(c, 67, -.2, 46); c[-30:] *= np.linspace(1, .45, 30)[:, None, None]; c[:8] *= .5; finish(np.clip(c, 0, 1).astype(np.float32), 'vape_board', (512, 118), sharpen=.1)
