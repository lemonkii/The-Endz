"""The last flat signs: shop window stickers, the club's exit sign, the cash machine sign, OSTLER. Starts from the untouched copies in ads_raw/plain_*.png, so it can be run again after textures_shops / club / e. Then reskin.py"""
import sys, shutil; from textures_signs import *
PL = lambda n: HERE_ + f'/ads_raw/plain_{n}.png'
def fresh(n):
    if not os.path.exists(PL(n)): shutil.copy(OUT + n + '.png', PL(n))
    return arr(Image.open(PL(n)).convert('RGB'))
up = lambda a, k: cv2.resize(a.astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
def sticker(a, seed):
    """printed on cheap paper, in the sun since spring: faded, curled at the corners, held with tape"""
    h, w = a.shape[:2]; a = paper(up(a, 3), seed, .85, dict(x=[.5]), False); H, W_ = a.shape[:2]; Y, X = np.mgrid[:H, :W_].astype(np.float32); r = np.random.default_rng(seed)
    a = over(a, (.80, .74, .58), (.18 + .2 * noise(H, W_, 80, seed + 1, 3)) * .6); e = np.minimum(np.minimum(X, W_ - 1 - X), np.minimum(Y, H - 1 - Y)); a = a * (.66 + .34 * np.clip(e / 9., 0, 1))[..., None]
    for x, y, s in ((0, 0, 1), (W_, 0, -1)): d = np.abs((X - x) + s * (Y - y) * 1. - s * W_ * .14); a = over(a, (.78, .70, .46), smooth(-d, -W_ * .045, -W_ * .04) * .55)
    return cv2.resize(np.clip(a, 0, 1), (w, h), interpolation=cv2.INTER_AREA)
s = fresh('shop_bits'); cells = {(x, y, 128, 128): sticker(s[y:y + 128, x:x + 128], 500 + i * 7) for i, (x, y) in enumerate((x, y) for y in (256, 384) for x in (256, 384, 512, 640))}; into('shop_bits', cells)
s = fresh('glow_club'); h0 = 256; a = s[256:384, :256]; a = enamel(up(a, 2), 511, .9, ((14, 14), (497, 14), (14, 241), (497, 241))); into('glow_club', {(0, 256, 256, 128): a})
s = fresh('street_b'); a = s[256:384, 384:480]; into('street_b', {(384, 256, 96, 128): enamel(up(a, 4), 521, .9, ((14, 14), (369, 14), (14, 497), (369, 497)))})
s = fresh('glow_ostler'); into('glow_ostler', {(0, 0, 256, 64): enamel(up(s, 4), 531, .9, ((14, 14), (1009, 14), (14, 241), (1009, 241)), (512,))})
q = Image.new('RGB', (1024, 768)); q.paste(Image.open(OUT + 'shop_bits.png').convert('RGB').crop((256, 256, 768, 512)), (0, 0)); q.paste(Image.open(OUT + 'glow_club.png').convert('RGB').crop((0, 256, 256, 384)).resize((512, 256)), (512, 0)); q.paste(Image.open(OUT + 'street_b.png').convert('RGB').crop((384, 256, 480, 384)).resize((288, 384)), (0, 270)); q.paste(Image.open(OUT + 'glow_ostler.png').convert('RGB').resize((700, 175)), (310, 280)); q.save(HERE_ + '/cap/x_small.png')
