from texlib import *
import math
F = lambda n, s: ImageFont.truetype(FONTS + n, s)
X = lambda n: n + ('_Color' if n[0].isupper() else '')
def ph(n, w, h, rgb, con=1.2, sat=.5, s=.6): return tint(crop(photo(X(n)), .1, .1, s, s * h / w, w, h), rgb, con, sat)
def D(im): p = pil(im); return p, ImageDraw.Draw(p)
def folds(w, h, seed, k=.5, cell=(26, 90), knots=()):
    """cloth shading: long soft creases, plus tight zigzag wrinkles round each knot (elbow, knee, ankle) at height v"""
    a = noise(h, w, 60, seed, 3, (cell[0] / 60, cell[1] / 60)); m = 1 + (a - .5) * 2 * k; y, x = np.mgrid[:h, :w]
    for i, (v, s) in enumerate(knots): g = np.exp(-((y / h - v) / s) ** 2); wb = (noise(h, w, 34, seed + 20 + i, 2) - .5) * 46; m += g * k * .42 * np.sin((y + wb + 5 * np.sin(x / w * 11 + seed + i)) / h * 6.28 / s * .55)
    # real creases: a sharp dark line with a lit edge beside it, running down the cloth, and bunched up short and slanting round the joints
    rg = np.random.default_rng(seed + 77); c = np.zeros((h, w + 80), np.float32)
    def crease(x0, y0, L, sl, v):
        n = 7; t = np.linspace(0, 1, n); bow = rg.uniform(-.16, .16) * L; px = x0 + 40 + L * sl * t + bow * np.sin(np.pi * t); py = y0 + L * math.sqrt(max(.05, 1 - min(1, sl * sl))) * t
        for i in range(n - 1): a = v * math.sin(math.pi * (i + .5) / (n - 1)) ** .7; p, q = (int(px[i]), int(py[i])), (int(px[i + 1]), int(py[i + 1])); cv2.line(c, p, q, -a, 2, cv2.LINE_AA) if 0 else c.__setitem__(slice(None), np.minimum(c, cv2.line(np.zeros_like(c), p, q, -a, 2))) if v > .9 else cv2.line(c, p, q, -a, 1); cv2.line(c, (p[0] + 2, p[1]), (q[0] + 2, q[1]), a * .7, 1)
    for _ in range(int(w * h / 1500)): crease(rg.uniform(0, w), rg.uniform(-10, h * .85), rg.uniform(18, 60), rg.uniform(-.45, .45), rg.uniform(.3, .8))
    for v, s_ in knots:
        for _ in range(int(w / 9)): d_ = rg.choice((-1, 1)); crease(rg.uniform(0, w), h * (v + rg.normal() * s_ * .8), rg.uniform(9, 24), d_ * rg.uniform(.55, .95), rg.uniform(.5, 1.))
    c[:, 40:80] += c[:, w + 40:]; c[:, w:w + 40] += c[:, :40]; c = c[:, 40:w + 40]; c = .55 * cv2.GaussianBlur(c, (0, 0), .8) + .9 * cv2.GaussianBlur(c, (0, 0), 1.9); m = 1 + (m - 1) * .62 + c * k * .95
    t = np.clip((np.abs(np.arange(w) - w / 2 + .5) / (w / 2) - .8) / .2, 0, 1)[None]; m = m * (1 - t * .5) + m[:, ::-1] * t * .5; return np.clip(m, .35, 1.7)[..., None].astype(np.float32)
def cloth(kind, w, h, rgb, seed, k=.5, knots=(), con=1.0): return np.clip(ph(kind, w, h, rgb, con, .3) * folds(w, h, seed, k, knots=knots), 0, 1)
SK = dict(pale=(206, 158, 128), tan=(178, 122, 88), olive=(160, 112, 78), brown=(116, 74, 50), dark=(78, 50, 36))
HA = dict(black=(20, 17, 16), brown=(52, 34, 22), ginger=(142, 68, 30), blonde=(178, 138, 78), grey=(120, 116, 112))
def head(sk, hair, seed, fem=False, stub=0., hairline=.70, fade=True, lips=None, shades=False):
    """cylinder wrap, face in the middle. v runs from the neck (bottom) to the crown (top)"""
    n = 512; c = np.array(SK[sk], np.float32); q = ph('cotton_jersey', n, n, SK[sk], .5, .2); y, x = np.mgrid[:n, :n] / n; dx = np.abs(x - .5); up = 1 - y
    sh = lambda cx, cy, rx, ry: np.exp(-(((x - cx) / rx) ** 2 + ((up - cy) / ry) ** 2)); k = np.ones((n, n))
    for s in (-1, 1): k -= .34 * sh(.5 + s * .075, .535, .05, .035); k += .16 * sh(.5 + s * .10, .44, .045, .045); k -= .22 * sh(.5 + s * .135, .34, .045, .12); k -= .2 * sh(.5 + s * .026, .43, .012, .05); k += .10 * sh(.5 + s * .05, .64, .06, .04)
    k += .22 * sh(.5, .47, .014, .07); k -= .32 * sh(.5, .405, .04, .012); k -= .2 * sh(.5, .30, .05, .012); k += .10 * sh(.5, .255, .05, .03); k -= .35 * smooth(.20 - up, 0, .06); k -= .12 * smooth(dx, .16, .30); q = q * k[..., None]
    if stub: q = over(q, np.array(HA[hair]) / 255, (sh(.5, .28, .13, .09) * (1 - .75 * sh(.5, .345, .045, .02))) * stub * (.7 + .6 * np.random.default_rng(seed).random((n, n))))
    p, d = D(np.clip(q, 0, 1)); Y = lambda v: n * (1 - v); dk = tuple(int(v * .32) for v in c); hc = HA[hair]
    for s in (-1, 1):
        ex = n * (.5 + s * .074); ey = Y(.53); d.ellipse((ex - 19, ey - 9, ex + 19, ey + 9), fill=tuple(int(v * .5) for v in c)); d.ellipse((ex - 16, ey - 6, ex + 16, ey + 7), fill=(206, 200, 192)); d.ellipse((ex - 8, ey - 8, ex + 8, ey + 8), fill=(46, 34, 26)); d.ellipse((ex - 3, ey - 5, ex + 1, ey - 1), fill=(220, 220, 220))
        d.line((ex - 19, ey - 3, ex - 8, ey - 9, ex + 8, ey - 9, ex + 19, ey - 3), fill=(22, 16, 14), width=6 if fem else 4)
        a, b = (ex - s * 22, Y(.578)), (ex + s * 24, Y(.585)); d.line((*a, ex + s * 4, Y(.598), *b), fill=tuple(int(v * .8) for v in hc) if hair != 'blonde' else (110, 80, 46), width=6 if fem else 10, joint='curve'); d.ellipse((n * (.5 + s * .018) - 5, Y(.415) - 4, n * (.5 + s * .018) + 5, Y(.415) + 4), fill=dk)
    lc = lips or tuple(int(v * m) for v, m in zip(c, (.80, .56, .54))); d.polygon([(n * .455, Y(.348)), (n * .485, Y(.362)), (n * .5, Y(.357)), (n * .515, Y(.362)), (n * .545, Y(.348)), (n * .515, Y(.328)), (n * .485, Y(.328))], fill=lc); d.line((n * .455, Y(.348), n * .545, Y(.348)), fill=tuple(int(v * .45) for v in lc), width=4)
    for s in (-1, 1): ex = n * (.5 + s * .25); d.ellipse((ex - 17, Y(.56), ex + 17, Y(.41)), fill=tuple(int(v * .78) for v in c), outline=dk, width=4)
    if shades: [d.rounded_rectangle((n * (.5 + s * .074) - 30, Y(.565), n * (.5 + s * .074) + 30, Y(.49)), 12, fill=(12, 12, 14)) for s in (-1, 1)]; d.line((n * .25, Y(.545), n * .75, Y(.545)), fill=(12, 12, 14), width=7)
    q = cv2.GaussianBlur(arr(p), (0, 0), 1.6); hr = ph('Fabric030', n, n, HA[hair], 2.2, .3) * (1 + .5 * (np.random.default_rng(seed).random((1, n, 1)) - .5)); edge = hairline - .30 * smooth(dx, .13, .30) + .006 * np.sin(x * 90) + .02 * np.sin(x * 23); m = smooth(up, edge - .012, edge + .02) if fade else (up > edge) * 1.
    return over(q, hr, m)
BARE = ('wrap', 'silver', 'halter', 'boots', 'polo', 'check', 'doorman', 'skirt')
def person(name, sk, hair, seed, top, arms, legs, shoes=((214, 212, 206), (60, 60, 64)), extra=None, hands=None, neck=None, white=None, ears=None, locks=None, **hd):
    """512 sheet: torso wrap, arm wrap, hand, shoe, skin, leg wrap, head wrap, hair, extra (skirt, hood, hat)"""
    c = np.zeros((512, 512, 3), np.float32) + .1; put = lambda im, x, y: c.__setitem__((slice(y, y + im.shape[0]), slice(x, x + im.shape[1])), im)
    put(top, 0, 0); put(arms, 256, 0); skin = ph('cotton_jersey', 128, 96, SK[sk], .6, .2); put(skin if neck is None else cloth('Fabric030', 128, 96, neck, seed, .4), 384, 64); put(hands if hands is not None else ph('cotton_jersey', 64, 64, tuple(v * .92 for v in SK[sk]), 1, .2) * np.where((np.arange(64) % 16 < 2)[None, :, None] & (np.arange(64) > 34)[:, None, None], .6, 1.), 384, 0)
    s = ph('fabric_leather_01', 64, 64, shoes[0], .8, .2); p, d = D(s); d.rectangle((0, 46, 63, 63), fill=shoes[1]); d.line((0, 45, 63, 45), fill=(30, 30, 32), width=2); [d.line((22, y, 42, y), fill=tuple(int(v * .55) for v in shoes[0]), width=2) for y in (8, 14, 20, 26)]; put(arr(p), 448, 0)
    put(legs, 0, 160); put(cv2.resize(head(sk, hair, seed, **hd), (256, 256), interpolation=cv2.INTER_AREA), 256, 160); hr = ph('Fabric030', 256, 160, HA[hair], 2.4, .3) * (1 + .7 * (np.random.default_rng(seed).random((1, 256, 1)) - .5)); hr *= np.linspace(1.25, .8, 160)[:, None, None]; put(hr if locks is None else locks, 0, 352)
    if ears is not None: put(ears, 192, 160); [put(np.zeros((8, 16, 3), np.float32) + np.array(v, np.float32), 192 + 16 * i, 224) for i, v in enumerate(((.05, .045, .05), (.62, .46, .20), (.30, .31, .33), (.16, .10, .07)))]        # ear; frames of glasses, gold, steel, tortoiseshell
    put(extra if extra is not None else np.zeros((96, 256, 3), np.float32) + .1, 256, 416)
    if white: put(cloth('cotton_jersey', 256, 9, white, seed, .3), 256, 502)
    g = c.mean(2, keepdims=True); skin_ = np.zeros((512, 512, 1), np.float32); skin_[160:416, 256:] = 1; skin_[0:64, 384:448] = 1; skin_[64:160, 384:512] = neck is None; skin_[160:232, 192:256] = 1; who = hd.get('who')
    if who in BARE: z = c[:, :384]; ch = z / (z.sum(2, keepdims=True) + 1e-4); sk_ = np.array(SK[sk], np.float32); near = (np.abs(ch - sk_ / sk_.sum()).max(2) < .035) & (z.mean(2) > sk_.mean() / 255 * .45); near[160:, 192:] = 0; near[352:] = 0; skin_[:, :384][near] = 1        # bare arms, shoulders and legs are skin too, not worn cloth
    rg = np.random.default_rng(seed + 5)          # clothes are worn: less colour, a little dirt, a grain you can see. Skin is left alone
    wear = noise(512, 512, 70, seed + 9, 5)[..., None]; cl = (g * .44 + c * .56) * (.98 - .30 * smooth(wear, .5, .85)); cl = np.clip(cl, 0, 1) ** 1.07 * (1 + (rg.random((512, 512, 1)).astype(np.float32) - .5) * .16)
    c = (g * .12 + c * .88) * .93 * skin_ + cl * .94 * (1 - skin_); finish(c.astype(np.float32), 'person_' + name, 512, sharpen=0)
def jeans(rgb, seed, k=.55, con=1.1):
    q = cloth('denim_fabric_03', 192, 192, rgb, seed, k, ((.50, .09), (.93, .06)), con); x = np.arange(192) / 192; fade = np.exp(-((x - .5) / .13) ** 2)[None, :] * np.exp(-((np.arange(192) / 192 - .3) / .3) ** 2)[:, None]; q = np.clip(q * (1 + .45 * fade[..., None]), 0, 1); q[186:] *= .6; q[:, 94:97, :][60:] *= 1; q[:, :3] *= .55; q[:, -3:] *= .55; return q
def trousers(rgb, seed, kind='cotton_jersey', k=.45, stripe=None, band=None):
    q = cloth(kind, 192, 192, rgb, seed, k, ((.50, .08), (.92, .07)))
    if stripe: [q.__setitem__((slice(None), slice(int(192 * u) - 4, int(192 * u) + 4)), q[:, int(192 * u) - 4:int(192 * u) + 4] * 0 + np.array(stripe) / 255 * .9) for u in (.25, .75)]
    q[186:] *= .6; return q.astype(np.float32)
def sleeve(kind, rgb, seed, k=.5, cuff=None, skin=None, cut=None, stripe=None):
    q = cloth(kind, 128, 160, rgb, seed, k, ((.47, .10), (.88, .06)))
    if stripe: q[:, 58:70] = q[:, 58:70] * 0 + np.array(stripe) / 255 * .9
    if cuff: q[146:] = np.array(cuff) / 255 * folds(128, 14, seed, .5)
    if skin: s = ph('cotton_jersey', 128, 160, SK[skin], .5, .2) * np.linspace(1.04, .97, 160)[:, None, None]; q[int(160 * cut):] = s[int(160 * cut):]; q[int(160 * cut):int(160 * cut) + 4] *= .5
    return q
def body(kind, rgb, seed, k=.5, zip_=None, hem=None, collar=None, inner=None, buttons=None, pockets=True, belt=None):
    """front is the middle of the 256 x 160 wrap, hem at the bottom"""
    q = cloth(kind, 256, 160, rgb, seed, k, ((.72, .10),)); x = np.abs(np.arange(256) - 128)
    if inner: v = np.clip((62 - np.arange(160)) / 62, 0, 1)[:, None] * inner[1] + (inner[2] if len(inner) > 2 else 0); m = (x[None] < v); q[m] = (np.array(inner[0]) / 255 * folds(256, 160, seed + 3, .07))[m]; e = (x[None] >= v) & (x[None] < v + 3) & (v > 0); q[e] *= .45
    p, d = D(q); dk = tuple(int(v * .4) for v in rgb)
    if zip_: d.line((128, 0, 128, 160), fill=zip_, width=3); d.line((131, 0, 131, 160), fill=dk, width=2)
    if buttons: d.line((131, 30, 131, 160), fill=dk, width=2); [d.ellipse((125, y, 130, y + 5), fill=buttons) for y in range(48, 150, 20)]
    if pockets: [d.line((128 + s * 44, 104, 128 + s * 26, 132), fill=dk, width=3) for s in (-1, 1)]
    if hem: d.rectangle((0, 147, 256, 160), fill=hem); [d.line((i, 148, i, 160), fill=tuple(int(v * .6) for v in hem)) for i in range(0, 256, 5)]
    if belt: d.rectangle((0, 100, 256, 110), fill=belt); d.rectangle((120, 98, 138, 112), outline=(170, 160, 130), width=2)
    if collar: d.rectangle((0, 0, 256, 11), fill=collar)
    return arr(p)
def mark(im, fn): p, d = D(im); fn(d); return arr(p)
def shoulder_shade(im): return im
hood_ = lambda rgb, seed, kind='cotton_jersey': cloth(kind, 256, 96, rgb, seed, .5)
