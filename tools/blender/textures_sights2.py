"""Surfaces for the big sights taken from real photos (all CC0, listed in SOURCES.md): straightened, evened out, shrunk to the size a PS2 game would use. Alpha 0 = lit from inside, like every lit_ sheet.
python textures_sights2.py [name ...]"""
import sys, os
from texlib import *
from PIL import ImageFilter
PH = SRC + 'sights/'
_c = {}
def im_(n):
    if n not in _c: _c[n] = cv2.imread(PH + n + '.jpg')[:, :, ::-1].astype(np.float32) / 255
    return _c[n]
def flat(n, c, w, h, k=2):                                 # the four corners in the photo (top left, top right, bottom right, bottom left) -> a flat w x h picture
    H = cv2.getPerspectiveTransform(np.float32(c), np.float32([(0, 0), (w * k, 0), (w * k, h * k), (0, h * k)])); return np.clip(cv2.resize(cv2.warpPerspective(im_(n), H, (w * k, h * k), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), (w, h), interpolation=cv2.INTER_AREA), 0, 1)
def tone(a, rgb, con=1., sat=1.):                          # moves the average colour, keeps the detail
    m = np.median(a.reshape(-1, 3), 0); g = a.mean(2, keepdims=True); b = (g + (a - g) * sat); mb = np.median(b.reshape(-1, 3), 0); return np.clip(np.array(rgb, np.float32) / 255 * np.maximum(0, 1 + (b / np.maximum(mb, .02) - 1) * con), 0, 1)
def gain(a, rgb): return np.clip(a * (np.array(rgb, np.float32) / 255 / np.maximum(np.median(a.reshape(-1, 3), 0), .02)), 0, 1)
def even(a, k=.7):                                         # takes out slow changes of light from top to bottom and side to side
    g = a.mean(2); L = cv2.GaussianBlur(g, (0, 0), a.shape[1] * .35, borderType=cv2.BORDER_REFLECT); return np.clip(a * ((g.mean() / np.maximum(L, .05)) ** k)[..., None], 0, 1)
def fix(a, boxes, r=3):                                    # paints out things that do not belong
    m = np.zeros(a.shape[:2], np.uint8); [m.__setitem__((slice(y0, y1), slice(x0, x1)), 255) for x0, y0, x1, y1 in boxes]; return cv2.inpaint((a[:, :, ::-1] * 255).astype(np.uint8), m, r, cv2.INPAINT_TELEA)[:, :, ::-1].astype(np.float32) / 255
def soot(a, seed, k=.30, cell=70):                         # rain streaks and a century of London on the stone
    h, w = a.shape[:2]; m = noise(h, w, cell, seed, 4, (.8, 1.5)); return a * (1 - k * smooth(m, .40, .75))[..., None]
def deep(a, t=.40, k=.45): g = a.mean(2); return a * (1 - k * smooth(t - g, 0, .16))[..., None]          # slits and hollows go properly dark
def save(n, a, al=None, cols=256):
    q = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1, 60, 1)).quantize(cols, dither=Image.Dither.NONE).convert('RGB')
    if al is not None: q = q.convert('RGBA'); q.putalpha(Image.fromarray((np.clip(al, 0, 1) * 255).astype(np.uint8)))
    q.save(f'{OUT}{n}.png', optimize=True); print(n, q.size, q.mode, os.path.getsize(f'{OUT}{n}.png') // 1024, 'KB')
STONE = (190, 170, 138)                                    # cleaned Anston stone
def parl():                                                # Parliament's river front, four bays of about 5 m, terrace to parapet; and the panelled stone of its turrets
    N = lambda x, y: (3150 + (x - 830) * 700 / 1150, 1700 + y * 630 / 1035); a = flat('riverfront', [N(905, 128), N(1276, 128), N(1276, 928), N(905, 928)], 256, 512)
    s = 256 / 371; X = lambda x: int((x - 905) * s); Y = lambda y: int((y - 128) * 512 / 800); a = fix(a, [(X(960), Y(826), X(985), 512), (X(1056), Y(908), X(1146), 512), (X(1160), Y(900), X(1212), 512)], 4)
    a[Y(870):, X(1112):X(1262)] = a[Y(870):, X(1112):X(1262)][:, ::-1]; b = np.concatenate([a, a], 1); b = soot(tone(b, STONE, 1.2, .95), 3, .24); al = np.ones(b.shape[:2], np.float32); g = b.mean(2)
    lit = {(0, 1), (1, 0), (2, 1), (3, 2), (2, 0)}          # (bay, floor)
    B0 = b.copy()
    for bay in range(4):
        cx = X([1002, 1188][bay % 2]) + 256 * (bay // 2)
        for f, (y0, y1) in enumerate(((225, 292), (360, 540), (625, 786))):
            x0, x1, p, q = cx - 24, cx + 24, Y(y0), Y(y1); d0 = X(1002) - 24; w = b[p:q, x0:x1]; w[:] = B0[p:q, d0:d0 + 48]; gw = w.mean(2); k = (gw < .46) & (w[..., 2] > w[..., 0] * .74) | (gw < .34)
            if (bay, f) in lit: w[k] = np.array((1, .74, .40)) * (.52 + .34 * noise(q - p, 48, 20, bay * 7 + f, 3))[k][:, None]; al[p:q, x0:x1][k] = 0
            else: w[k] = w[k] * .55
    save('lit_parl', b, al)
def pan():
    q = 840 / 640; e = lambda x, y: (560 + x * q, y * 2560 / 1950); a = flat('shaft', [e(66, 832), e(338, 742), e(366, 1462), e(58, 1500)], 384, 896)[353:588, 4:58]; a = cv2.resize(a, (96, 256), interpolation=cv2.INTER_CUBIC); a = np.concatenate([a, a[:, ::-1]], 1)[:, :128 + 64]; a = cv2.resize(a, (128, 256), interpolation=cv2.INTER_AREA); save('parl_pan', soot(deep(tone(even(a, .5), STONE, 1.05, .9)), 4, .12, 60))
def vic():                                                 # one face of the Victoria Tower above the roofs, and one stage of its corner turrets
    V = lambda x, y: (1400 + x, 850 + y); a = flat('riverfront', [V(90, 262), V(270, 248), V(275, 990), V(92, 990)], 256, 768); a = soot(tone(even(a, .35), STONE, 1.12, .95), 8, .2); al = np.ones(a.shape[:2], np.float32); g = a.mean(2)
    k = np.zeros_like(g, bool); [k.__setitem__((slice(int((y0 - 255) * 768 / 735), int((y1 - 255) * 768 / 735)), slice(None)), True) for y0, y1 in ((500, 660), (850, 985))]; k &= (g < .34); a[k] = np.array((1, .72, .38)) * (.40 + .3 * noise(768, 256, 40, 5, 3))[k][:, None]; al[k] = 0; save('lit_vic', a, al)
    t = flat('riverfront', [V(279, 22), V(330, 22), V(331, 262), V(275, 262)], 128, 384); save('vic_top', tone(t, STONE, 1.05, .9))
def ben():                                                 # one sheet for the clock tower, 1024 x 1024
    k = 1.25; b = lambda x, y: (480 + x * k, 900 + y * k); q = 840 / 640; e = lambda x, y: (560 + x * q, y * 2560 / 1950); W = np.zeros((1024, 1024, 3), np.float32); A = np.ones((1024, 1024), np.float32); at = lambda a, x, y: W.__setitem__((slice(y, y + a.shape[0]), slice(x, x + a.shape[1])), a)
    warm = lambda a: np.clip(gain(np.clip(a, 0, 1) ** .80, STONE) if 0 else np.clip(a ** .74 * np.array((1.10, 1.12, 1.16)), 0, 1), 0, 1)
    sh = flat('shaft', [e(69, 832), e(336, 743), e(364, 1462), e(61, 1500)], 320, 768); at(soot(deep(tone(even(sh, .3), STONE, 1.12, .9)), 6, .14, 120), 0, 0)
    lo = flat('shaft', [e(61, 1500), e(364, 1462), e(382, 1722), e(55, 1746)], 320, 256); at(soot(deep(tone(even(lo, .3), STONE, 1.12, .9)), 7, .18, 120), 0, 768)
    st = flat('clocktower', [b(45, 708), b(640, 624), b(649, 1262), b(38, 1338)], 512, 512, 3); st = warm(st)
    # the hands come off: under them goes the same dial turned by 60 or 90 degrees, which matches because the pattern repeats
    cx, cy, R = 253, 219, 144; yy, xx = np.mgrid[:512, :512]; r = np.hypot(xx - cx, yy - cy); th = np.arctan2(yy - cy, xx - cx)
    m = np.zeros((512, 512), np.uint8); cv2.line(m, (cx - 58, cy - 54), (cx, cy), 255, 32); cv2.line(m, (cx - 28, cy - 20), (cx + 128, cy + 89), 255, 24); cv2.circle(m, (cx, cy), 24, 255, -1); m[r > R - 3] = 0
    tu = lambda d: cv2.warpAffine(st, cv2.getRotationMatrix2D((cx, cy), d, 1), (512, 512), flags=cv2.INTER_CUBIC); mk = lambda d: cv2.warpAffine(m, cv2.getRotationMatrix2D((cx, cy), d, 1), (512, 512)); o = st.copy(); left = m > 0
    for d in (30, -30, 60, -60, 90, 180): ok = left & (mk(d) == 0) & (r < R); o[ok] = tu(d)[ok]; left &= ~ok
    o[left] = np.median(st[(r < 60) & (m == 0)], 0); st = o
    face = (r < R - 4); g = st.mean(2); op = face & (g > .45); st[op] = np.clip(st[op] * np.array((1.06, 1.03, .92)) * 1.05, 0, 1); al = np.ones((512, 512), np.float32); al[op] = 0; at(st, 320, 0); A[0:512, 320:832] = al
    ar = warm(flat('clocktower', [b(98, 562), b(628, 480), b(636, 632), b(99, 708)], 512, 144, 3)); g = ar.mean(2); k_ = (g < .22) & (np.arange(144)[:, None] < 100) & (np.abs(np.arange(512) - 250)[None] < 185); ar[k_] = np.array((.80, .86, .62)) * (.35 + .35 * np.linspace(.4, 1, 144)[:, None].repeat(512, 1))[k_][:, None]; at(ar, 320, 512); A[512:656, 320:832][k_] = 0
    at(warm(flat('clocktower', [b(90, 490), b(616, 397), b(624, 480), b(92, 558)], 512, 64, 3)), 320, 656)
    ro = flat('clocktower', [b(270, 248), b(530, 210), b(600, 394), b(168, 470)], 512, 240, 3); at(np.clip(ro * 1.15, 0, 1), 320, 720)
    la = warm(flat('clocktower', [b(288, 58), b(526, 14), b(532, 182), b(276, 220)], 192, 176, 3)); g = la.mean(2); k_ = (g < .26) & (np.arange(176)[:, None] > 70) & (np.arange(176)[:, None] < 132); la[k_] = (np.array((1, .84, .50)) * np.linspace(.15, 1.25, 176)[:, None, None].repeat(192, 1))[k_]; at(la, 832, 0); A[0:176, 832:1024][k_] = 0
    s = lambda x, y: (700 + (x - 900), (y - 270)); sp = flat('clocktower', [s(1087, 585), s(1377, 585), s(1340, 1145), s(1050, 1145)], 192, 560, 3); at(np.clip(sp * 1.1, 0, 1), 832, 176)
    go = np.array((214, 164, 62), np.float32) / 255; W[736:800, 832:896] = go * (.75 + .5 * noise(64, 64, 14, 3, 3))[..., None]; W[736:800, 896:960] = np.array((26, 26, 34)) / 255; W[736:800, 960:1024] = tint(crop(photo('sandstone_blocks_08'), .1, .1, .3, .3, 64, 64), STONE, .7, .3) if os.path.exists(SRC + 'sandstone_blocks_08.jpg') else np.array(STONE) / 255
    W[800:1024, 832:1024] = cv2.resize(tone(ro[2:70, 150:360], (112, 114, 122), 1, .5), (192, 224)); W[960:1024, 320:832] = tone(even(lo[150:214, 70:230].repeat(1, 1), .5), STONE, 1, .9)[:, np.arange(512) % 160]; save('lit_ben', W, A)
def iron(): a = np.asarray(Image.open(OUT + 'slates.png').convert('RGB')).astype(np.float32) / 255; save('iron_roof', tint(a, (108, 112, 120), .8, .15))
def flag():
    im = Image.new('RGB', (384, 192), (12, 30, 98)); d = ImageDraw.Draw(im); w, r = (232, 230, 222), (176, 18, 32)
    for a, b in (((0, 0), (384, 192)), ((0, 192), (384, 0))): d.line((*a, *b), fill=w, width=40)
    for a, b in (((0, 0), (192, 96)), ((384, 192), (192, 96))): d.line((a[0], a[1] + (8 if a[0] == 0 else -8), b[0], b[1] + (8 if a[0] == 0 else -8)), fill=r, width=13)
    for a, b in (((0, 192), (192, 96)), ((384, 0), (192, 96))): d.line((a[0] + (8 if a[0] == 0 else -8), a[1], b[0] + (8 if a[0] == 0 else -8), b[1]), fill=r, width=13)
    d.rectangle((160, 0, 224, 192), fill=w); d.rectangle((0, 64, 384, 128), fill=w); d.rectangle((173, 0, 211, 192), fill=r); d.rectangle((0, 77, 384, 115), fill=r)
    a = np.asarray(im.resize((128, 64), Image.LANCZOS)).astype(np.float32) / 255; save('flag_union', a * (.80 + .3 * noise(64, 128, 26, 9, 2))[..., None], cols=32)
ALL = dict(flag=flag, parl=parl, pan=pan, vic=vic, ben=ben, iron=iron)
if __name__ == '__main__': [ALL[n]() for n in (sys.argv[1:] or ALL)]
