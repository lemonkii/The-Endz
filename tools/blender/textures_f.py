from texlib import *
R = np.random.default_rng(5)
moss = photo('worn_mossy_plasterwall'); steel = photo('rusty_metal_sheet')
F = lambda n, s: ImageFont.truetype(FONTS + n, s)

# --- rendered gable wall, 13.4 x 9.0 m
W, H = 1072, 720
w = tint(crop(photo('concrete_wall_007'), 0, 0, 3, 2, W, H), (204, 213, 210), .30, .5)
st = cv2.resize(crop(moss, 0, 0, 1, 1, 256, 60), (W, H), interpolation=cv2.INTER_CUBIC)          # stretched down: rain streaks
st = st.mean(2); st = st / st.mean(); w *= (1 + (np.clip(st, .6, 1.3) - 1) * .10)[..., None]
bl = cv2.resize(R.random((22, 40)).astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)     # patched repaints, soft square blotches
bl2 = cv2.resize(R.random((60, 100)).astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST); w *= (1 - .10 * (bl > .66) * (noise(H, W, 260, 3) > .45) - .09 * (bl2 > .8) * (noise(H, W, 200, 6) > .5))[..., None]
w = over(w, (.60, .70, .74), smooth(noise(H, W, 330, 8, 3, (.5, 1.6)), .45, .7) * .85); w = over(w, (.74, .80, .60), smooth(noise(H, W, 300, 18, 3, (.4, 2)), .5, .72) * .7)
w = drips(w, 4, 60, .14, 0, (.40, .45, .38), .8)
g = np.arange(H)[:, None] / H; low = smooth(g + (noise(H, W, 40, 9) - .5) * .12, .90, 1.0)
w = over(w, tint(crop(moss, 0, 0, 4, 2.6, W, H), (92, 96, 66), 1.5, 1), low * .85)
finish(w, 'wall_render', (1072, 720))

# --- yard tarmac 4 m tile, slabs 4x4, dark strip
def rough_ground(rgb, seed, n=512):
    t = tint(crop(photo('asphalt_04'), 0, 0, 1, 1, n, n), rgb, 1.5, .4)
    t *= (1 + (noise(n, n, 90, seed) - .5) * .20)[..., None]
    p = pil(t); d = ImageDraw.Draw(p); r = np.random.default_rng(seed)
    for _ in range(46):
        x, y, a = r.integers(0, n), r.integers(0, n), r.uniform(2, 7); c = tuple(int(v * r.uniform(.45, .7)) for v in rgb)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n): d.ellipse((x+ox-a*1.5, y+oy-a*.6, x+ox+a*1.5, y+oy+a*.6), fill=c)
    return t * .35 + cv2.GaussianBlur(arr(p), (0, 0), .8) * .65
finish(rough_ground((158, 154, 138), 11), 'ground_yard', 512)
finish(rough_ground((104, 98, 84), 12), 'ground_strip', 256)
n = 1024; s = tint(crop(photo('grey_plaster_03'), 0, 0, 1, 1, n, n), (148, 124, 84), .9, .8) * .5 + tint(crop(photo('concrete_wall_007'), 0, 0, 1.4, 1.4, n, n), (142, 118, 78), 2.0, .6) * .5
sp = tint(crop(photo('concrete_pavement'), 0, .02, .33, .13, 256, 256), (148, 124, 84), 1.6, .5); s = s * .6 + np.tile(sp, (4, 4, 1)) * .4
for i in range(4):
    for j in range(4): s[i*256:i*256+256, j*256:j*256+256] *= R.uniform(.88, 1.08)
s *= (1 + (noise(n, n, 120, 21) - .5) * .75)[..., None]
j = np.zeros((n, n), np.float32)
for k in range(4): j[k*256:k*256+3] = 1; j[:, k*256:k*256+3] = 1
j = np.maximum(j, 0) ; mo = noise(n, n, 26, 23, 6); s = over(s, tint(crop(photo('rusty_metal_sheet'), 0, 0, 1.5, 1.5, n, n), (150, 112, 62), 1.6, 1), smooth(mo, .4, .8) * .45); s = mul(s, smooth(noise(n, n, 16, 24, 6), .42, .85), .22); s = mul(s, cv2.GaussianBlur(j * (.35 + .65 * noise(n, n, 60, 25)), (0, 0), 1.0), .8); s = mul(s, cv2.GaussianBlur(j, (0, 0), 14), .8)
wd = np.zeros((n, n), np.float32)
for _ in range(20):
    a, b = R.integers(0, 4) * 256, R.integers(0, n)
    if R.random() < .6: b = R.integers(0, 4) * 256
    x, y = (a, b) if R.random() < .5 else (b, a)
    for _ in range(26): cv2.circle(wd, (int(x + R.normal(0, 15)) % n, int(y + R.normal(0, 7)) % n), int(R.integers(2, 6)), 1., -1)
s = over(s, tint(crop(moss, 0, 0, 4, 4, n, n), (66, 74, 30), 1.4, 1), wd * .85)
finish(s, 'slabs', 512)

# --- brick garden wall
b = tint(crop(photo('red_brick_03'), 0, 0, 1, 1, 512, 512), (134, 88, 50), 1.15, .75); b *= (1 + (noise(512, 512, 130, 31) - .5) * .5)[..., None]
lum = b.mean(2); b = mul(b, smooth(cv2.GaussianBlur(crop(photo('red_brick_03'), 0, 0, 1, 1, 512, 512), (0, 0), 1)[..., 1], .42, .56), .62)
finish(b, 'brick_brown', 256)

# --- air-conditioning unit: front (0-192), side strip (192-256), bracket rust below
def ac():
    c = np.zeros((512, 512, 3), np.float32)
    f = tint(crop(photo('concrete_wall_007'), .1, .1, .5, .5, 384, 336), (150, 142, 126), .8, .6); f = edge_dark(rust(drips(f, 2, 40, .5, .1, (.16, .1, .06)), 3, -.1), .6, .05)
    p = pil(f); d = ImageDraw.Draw(p); cx, cy, r = 130, 170, 116
    d.ellipse((cx-r-6, cy-r-6, cx+r+6, cy+r+6), fill=(72, 66, 58)); d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(18, 18, 17))
    for k in range(5):
        a = k * 72; d.pieslice((cx-r+10, cy-r+10, cx+r-10, cy+r-10), a, a + 40, fill=(50, 50, 46)); d.pieslice((cx-r+10, cy-r+10, cx+r-10, cy+r-10), a + 34, a + 40, fill=(78, 76, 70))
    for k in range(0, 360, 15):
        q = np.radians(k); d.line((cx + 24*np.cos(q), cy + 24*np.sin(q), cx + r*np.cos(q+.18), cy + r*np.sin(q+.18)), fill=(96, 92, 84), width=1)
    for rr in range(36, r, 11): d.ellipse((cx-rr, cy-rr, cx+rr, cy+rr), outline=(92, 88, 80))
    d.ellipse((cx-27, cy-27, cx+27, cy+27), fill=(164, 158, 142)); d.ellipse((cx-22, cy-22, cx+20, cy+20), fill=(186, 180, 162))
    d.line((262, 0, 262, 336), fill=(50, 46, 40), width=5); d.line((262, 176, 384, 176), fill=(60, 56, 48), width=5)
    d.rectangle((290, 40, 346, 92), fill=(176, 170, 152), outline=(84, 80, 70)); d.rectangle((18, 22, 58, 34), fill=(40, 40, 40))
    f = arr(p); f = over(f, (.13, .09, .06), smooth(noise(336, 384, 70, 5), .5, .8) * .45); f = drips(f, 7, 26, .5, .4, (.2, .11, .05)); c[:336, :384] = f
    s = rust(tint(crop(steel, .3, .3, .3, .6, 128, 336), (74, 58, 52), 1, .8), 9, .1); q = pil(s); d = ImageDraw.Draw(q)
    for y in range(40, 300, 12): d.line((20, y, 108, y), fill=(34, 24, 20), width=4)
    c[:336, 384:] = edge_dark(arr(q), .5); c[336:] = tint(crop(steel, 0, .3, 1, .34, 512, 176), (98, 60, 38), 1.4, 1); return c
finish(ac(), 'ac_unit', 256)

# --- duct: sheet steel panels with seams, louvre bottom right
d0 = tint(crop(steel, 0, 0, 1, 1, 512, 512), (150, 158, 172), .8, .35); d0 = rust(d0, 14, -.35, 90); d0 = drips(d0, 15, 70, .5, 0, (.2, .17, .15), .6)
p = pil(d0); d = ImageDraw.Draw(p)
for x in range(0, 512, 128): d.line((x, 0, x, 384), fill=(78, 80, 86), width=4); d.line((x + 4, 0, x + 4, 384), fill=(158, 164, 170), width=2)
for x in range(0, 512, 128):      # cross-broken panels: light and dark triangles
    ov = Image.new('RGBA', p.size, (0, 0, 0, 0)); o_ = ImageDraw.Draw(ov); c_ = (x + 64, 96); [o_.polygon(q, fill=f) for q, f in (([(x, 0), (x + 128, 0), c_], (255, 255, 255, 40)), ([(x, 0), (x, 192), c_], (0, 0, 10, 70)), ([(x, 192), (x + 128, 192), c_], (10, 0, 30, 95)), ([(x + 128, 0), (x + 128, 192), c_], (255, 255, 255, 14)))]; p.paste(Image.alpha_composite(p.convert('RGBA'), ov).convert('RGB')); d = ImageDraw.Draw(p)
    d.line((x, 0, x + 128, 192), fill=(100, 104, 112), width=2); d.line((x + 128, 0, x, 192), fill=(150, 156, 164), width=2)
d.rectangle((0, 384, 128, 512), fill=(120, 122, 124))
for y in range(392, 508, 13): d.rectangle((8, y, 58, y + 7), fill=(16, 16, 18)); d.rectangle((68, y, 120, y + 7), fill=(16, 16, 18)); d.line((8, y + 8, 120, y + 8), fill=(170, 172, 172))
d0 = arr(p); d0[384:, 128:] = tint(crop(steel, .2, .2, .6, .25, 384, 128), (82, 78, 84), 1.2, .5); finish(d0, 'duct', 256)

# --- wheelie skip: side panel 0-384 x, lid and inside below
b = tint(crop(photo('blue_metal_plate'), .02, .05, .9, .9, 1024, 512), (58, 68, 116), 1.0, .5); b = rust(b, 41, -.4, 40); b = drips(b, 42, 60, .35, .1, (.1, .1, .16)); 
p = pil(b); d = ImageDraw.Draw(p)
for y in (170, 344): d.rectangle((0, y, 1024, y + 7), fill=(126, 136, 178)); d.rectangle((0, y + 8, 1024, y + 15), fill=(28, 36, 76))
d.rectangle((0, 0, 1024, 30), fill=(64, 74, 126)); d.rectangle((0, 30, 1024, 36), fill=(26, 34, 70))
d.rectangle((40, 62, 140, 128), fill=(222, 168, 22)); [d.rectangle((50, y, 130, y + 8), fill=(60, 44, 10)) for y in (74, 92, 110)]
d.rectangle((156, 52, 390, 168), fill=(214, 214, 204)); [d.text((273, y), t, font=F('arialbd.ttf', 27), fill=(40, 40, 44), anchor='mm') for y, t in ((74, 'TRADE WASTE'), (104, 'NO SOFAS'), (134, 'NO QUESTIONS'))]
d.rectangle((452, 56, 604, 112), fill=(226, 226, 220)); d.text((528, 85), 'B1N-4', font=F('impact.ttf', 48), fill=(34, 40, 60), anchor='mm')
d.rectangle((690, 44, 850, 168), fill=(226, 172, 20)); [d.text((770, y), t, font=F('ariblk.ttf', 25), fill=(50, 36, 8), anchor='mm') for y, t in ((70, 'DANGER'), (104, 'DO NOT'), (138, 'KIP HERE'))]
d.rectangle((884, 48, 980, 116), fill=(222, 168, 22)); [d.rectangle((896, y, 968, y + 8), fill=(60, 44, 10)) for y in (62, 80, 98)]
b = arr(p); b = over(b, (.1, .11, .16), smooth(noise(512, 1024, 120, 44), .5, .85) * .4)
c = np.zeros((1024, 1024, 3), np.float32); c[:512] = b
lid = tint(crop(photo('Plastic006_Color'), 0, 0, 1, .5, 512, 512) + .05, (46, 48, 46), .7, .3); lid *= (1 + (noise(512, 512, 90, 47) - .5) * .7)[..., None]
p = pil(lid); d = ImageDraw.Draw(p); [d.line((x, 0, x, 512), fill=(66, 68, 66), width=6) for x in range(40, 512, 86)]; c[512:, :512] = edge_dark(arr(p), .4)
# rubbish: overlapping scraps cut from the photo library
rb = tint(crop(photo('Plastic006_Color'), 0, 0, 1, 1, 512, 512) + .04, (40, 44, 46), 1, .3); srcs = [('Cardboard004_Color', (112, 84, 52)), ('white_rough_plaster', (138, 146, 150)), ('blue_metal_plate', (66, 92, 112)), ('Plastic006_Color', (30, 32, 34)), ('worn_mossy_plasterwall', (100, 118, 122)), ('rusty_painted_metal', (104, 48, 38))]
srcs = [tint(crop(photo(a), 0, 0, 1, 1, 512, 512) + .03, b_, 1.2, .6) for a, b_ in srcs]
for _ in range(420):
    x, y, a = R.integers(0, 512), R.integers(0, 512), R.uniform(10, 34); k = R.choice(6, p=[.12, .22, .2, .26, .16, .04]); q = np.sort(R.uniform(0, 6.283, R.integers(4, 7)))
    pts = np.stack([x + a * np.cos(q) * R.uniform(.5, 1.2), y + a * .7 * np.sin(q)], 1).astype(np.int32); m = np.zeros((512, 512), np.float32); cv2.fillPoly(m, [pts], 1.)
    sh = cv2.GaussianBlur(np.roll(m, (4, 3), (0, 1)), (0, 0), 3); rb = mul(rb, sh, .55); rb = over(rb, srcs[k] * R.uniform(.6, 1.15), m)
c[512:, 512:] = np.clip(rb * 1.5, 0, 1); finish(c, 'skip', 512)

# --- pallet wood / box card / pizza / bag / lamp, one 512 sheet
c = np.zeros((1024, 1024, 3), np.float32)
wd = tint(crop(photo('weathered_planks'), 0, 0, 1, .5, 512, 512), (128, 92, 58), 1.2, .7); c[:512, :512] = wd
bx = tint(crop(photo('Cardboard004_Color'), 0, 0, .8, .8, 512, 512), (224, 150, 62), 1.2, 1); bx = edge_dark(bx, .3, .04); p = pil(bx); d = ImageDraw.Draw(p)
d.rectangle((226, 0, 286, 150), fill=(178, 124, 58)); d.line((0, 6, 512, 6), fill=(140, 92, 38), width=8)
for x in (360, 420): d.line((x, 470, x, 400), fill=(60, 36, 14), width=9); d.polygon([(x-20, 412), (x+20, 412), (x, 380)], fill=(60, 36, 14))
d.line((340, 482, 442, 482), fill=(60, 36, 14), width=8); c[:512, 512:] = arr(p)
pz = tint(crop(photo('Cardboard004_Color'), 0, 0, 1, 1, 512, 512), (214, 196, 150), .8, .5); p = pil(pz); d = ImageDraw.Draw(p); d.ellipse((40, 40, 472, 472), fill=(178, 112, 40)); d.ellipse((66, 66, 446, 446), fill=(226, 128, 34))
for _ in range(90): a, r = R.uniform(0, 6.28), R.uniform(0, 175); x, y, q = 256 + r*np.cos(a), 256 + r*np.sin(a), R.uniform(8, 24); d.ellipse((x-q, y-q, x+q, y+q), fill=[(236, 190, 84), (196, 104, 32), (228, 166, 58), (170, 52, 26)][R.choice(4, p=[.4, .25, .23, .12])])
d.pieslice((36, 36, 476, 476), -20, 70, fill=(196, 178, 134)); pz = arr(p); pz = over(pz, (.35, .22, .08), smooth(noise(512, 512, 70, 61), .55, .8) * .5); c[512:, :512] = pz
bg = tint(crop(photo('Plastic006_Color'), 0, 0, .5, .5, 512, 512) + .03, (30, 31, 33), .7, .2); p = pil(bg); d = ImageDraw.Draw(p)
for _ in range(150):
    x, y, a, L = R.integers(0, 512), R.integers(0, 512), R.normal(1.57, .7), R.uniform(16, 80); v = int(R.choice([70, 105, 150, 205], p=[.4, .3, .2, .1])); d.line((x, y, x + L*np.cos(a), y + L*np.sin(a)), fill=(v, v + 2, v + 5), width=int(R.integers(2, 6)))
    d.line((x + 6, y, x + 6 + L*np.cos(a), y + L*np.sin(a)), fill=(8, 8, 9), width=6)
bg = arr(p); c[512:, 512:] = bg; c[960:, 960:] = (.95, .72, .12); finish(c, 'yard_props', 512)

# --- alpha sheets: chain-link, foliage, graffiti, tag
n = 256; a = np.zeros((n, n), np.float32)
for k in range(-n, 2 * n, 64): cv2.line(a, (k, 0), (k + n, n), 1., 11); cv2.line(a, (k, 0), (k - n, n), 1., 11)
finish(tint(crop(steel, 0, 0, 1, 1, n, n), (88, 92, 92), 1, .4), 'chainlink', 64, 32, 0, a)

n = 512; c = np.zeros((n, n, 3), np.float32) + (.16, .15, .07); a = np.zeros((n, n), np.float32)
leaf = [(photo('LeafSet010_Color'), photo('LeafSet010_Opacity')), (photo('LeafSet026_Color'), photo('LeafSet026_Opacity'))]
def stamp(x, y, sz, ang, k, bright, box):
    lc, lo = leaf[k]; i, jj = R.integers(0, 2), R.integers(0, 2 if k == 0 else 3); wx = .5 if k == 0 else .333
    L = crop(lc, jj * wx, i * .5, wx, .5, sz, sz); O = crop(lo, jj * wx, i * .5, wx, .5, sz, sz)[..., 0]; M = cv2.getRotationMatrix2D((sz/2, sz/2), ang, 1); L = cv2.warpAffine(L, M, (sz, sz)); O = cv2.warpAffine(O, M, (sz, sz))
    X0, Y0, X1, Y1 = box
    for yy in range(sz):
        for xx in range(sz):
            Y, X = int(y + yy - sz/2), int(x + xx - sz/2)
            if X0 <= X < X1 and Y0 <= Y < Y1 and O[yy, xx] > .5: c[Y, X] = L[yy, xx] * bright; a[Y, X] = 1
for q in range(4):                                  # top row: 4 climbing weed clumps, rooted at the bottom
    x0 = q * 128
    for _ in range(150):
        t = R.random() ** 1.5; stamp(x0 + 64 + R.normal(0, 1) * (30 * (1 - t) + 6), 250 - t * [150, 215, 120, 180][q], int(R.integers(14, 26)), R.uniform(0, 360), R.integers(0, 2), np.array([1.0, .78, .55]) * R.uniform(.4, 1.1), (x0, 0, x0 + 128, 256))
for q in range(2):                                  # bottom left: hanging moss
    x0 = q * 128
    for _ in range(11):
        x = x0 + R.uniform(10, 118); L = R.uniform(60, 230)
        for t in np.arange(0, L, 5): stamp(x + R.normal(0, 3), 256 + t + 6, int(R.integers(9, 17)), R.uniform(0, 360), 1, np.array([1.0, .8, .45]) * R.uniform(.35, 1.1), (x0, 256, x0 + 128, 512))
for _ in range(700):                                # bottom right: tree crown card
    q, r = R.uniform(0, 6.283), np.sqrt(R.random()) * 112; stamp(384 + r * np.cos(q), 384 + r * np.sin(q) * 1.05, int(R.integers(14, 28)), R.uniform(0, 360), 0, np.array([1.0, .82, .4]) * R.uniform(.25, 1.0), (256, 256, 512, 512))
finish(c, 'foliage', 256, 64, 0, a)

# graffiti: own piece ("GULLS"), chunky warped letters, brick showing through the fill
W, H = 1560, 760; fill = np.zeros((H, W), np.float32); line = np.zeros((H, W), np.float32); x = 60
for ch, sz, ang, dy in zip('GULLS', (500, 470, 520, 490, 520), (8, -7, 5, -9, 6), (0, 26, -22, 14, -6)):
    L = Image.new('L', (560, 740), 0); ImageDraw.Draw(L).text((280, 370), ch, font=F('SHOWG.TTF', sz), fill=255, anchor='mm'); L = np.asarray(L.rotate(ang, Image.Resampling.BICUBIC)).astype(np.float32) / 255
    yy, xx = np.mgrid[0:740, 0:560].astype(np.float32); L = cv2.remap(L, 280 + (xx - 280) / (1.0 + .30 * np.sin(yy / 95 + dy)), yy + 16 * np.sin(xx / 70 + ang), cv2.INTER_LINEAR)
    cols = np.where(L.max(0) > .5)[0]; L = L[:, cols[0]:cols[-1] + 1]; wL = L.shape[1]; y = 26 + dy; x0 = x; x += int(wL * .74)
    h = min(740, H - max(0, y)); sl = np.zeros((H, W), np.float32); w2 = min(wL, W - x0); sl[max(0, y):max(0, y) + h, x0:x0 + w2] = L[:h, :w2]
    o = cv2.dilate(sl, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27))); line = np.maximum(line * (1 - (sl > .5)), np.maximum(o - sl, 0)); fill = np.where(o > .5, sl, fill)
drop = np.roll(np.maximum(fill, line), (16, -12), (0, 1)); al = np.maximum(np.maximum(fill, line), drop)
br = crop(photo('factory_brick'), 0, 0, 1.6, 1.0, W, H); br = br.mean(2, keepdims=True) / br.mean(); g = np.arange(H)[:, None, None] / H
col = np.clip((np.array([.40, .70, .76]) * (1 - g) + np.array([.18, .48, .54]) * g) * (.55 + .45 * br), 0, 1)
shine = np.clip(fill - np.roll(cv2.erode(fill, np.ones((9, 9))), (9, 9), (0, 1)), 0, 1); col = over(col, (.7, .92, .92), shine * .35)
g_ = np.zeros((H, W, 3), np.float32) + (.05, .12, .2); g_ = over(g_, col.astype(np.float32), fill)
g_ = text(g_, (1290, 610), "'26", 'segoeprb.ttf', 84, (12, 30, 48)); al *= (noise(H, W, 5, 77, 2) > .22); al = cv2.GaussianBlur(al, (0, 0), 1)
xs = np.where(al.max(0) > .5)[0]; ys = np.where(al.max(1) > .5)[0]; g_ = g_[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; al = al[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
finish(g_, 'graffiti_gulls', (256, 160), 48, .1, al)
L = Image.new('L', (512, 512), 0); d = ImageDraw.Draw(L)
for y, t, s_ in ((90, "WHO'S", 128), (220, 'ASKIN', 132), (350, '? ..', 140)): d.text((256, y), t, font=F('Inkfree.ttf', s_), fill=255, anchor='mm', stroke_width=7, stroke_fill=255)
a = np.asarray(L).astype(np.float32) / 255
for x in (110, 200, 300, 390): y = R.integers(120, 380); a[y:y + R.integers(40, 110), x:x + 6] = np.maximum(a[y:y + 1, x:x + 6].max(), 0)
finish(np.zeros((512, 512, 3), np.float32) + .06, 'tag_who', 128, 8, 0, a)

# --- distant slab tower, one 4-storey x 6-window tile
t = tint(crop(photo('concrete_wall_007'), 0, 0, 1, 1, 512, 512), (120, 114, 116), .8, .4); p = pil(t); d = ImageDraw.Draw(p)
for i in range(4):
    y = i * 128; d.rectangle((0, y + 78, 512, y + 128), fill=(148, 142, 142)); d.rectangle((0, y + 74, 512, y + 79), fill=(60, 58, 60))
    for j_ in range(6): x_ = j_ * 85 + 8; d.rectangle((x_, y + 14, x_ + 66, y + 72), fill=(34, 34, 42)); d.rectangle((x_ + 28, y + 14, x_ + 33, y + 72), fill=(150, 146, 146)); d.rectangle((x_, y + 34, x_ + 28, y + 38), fill=(130, 126, 126))
t = drips(arr(p) * .6 + t * .4 * .9, 91, 60, .4); finish(t, 'tower', 128)
