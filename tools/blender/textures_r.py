"""Sheets for the river shots L (docks), N (roof bar), O (rooftop), P (cathedral alley) and Q (riverside walk)."""
from streetlib import *
WARM = np.array([(236, 206, 140), (246, 222, 166), (228, 184, 108), (240, 214, 150)], np.float32) / 255; COOL = np.array([(214, 228, 206), (232, 236, 214), (190, 214, 200), (238, 226, 178)], np.float32) / 255
def office(name, w, h, size, floors, bays, wall, glass, pal, seed, ww=.62, wh=.52, run=.5, p_on=.3, dim=.5, base=0, top=0, fins=0, k=1.):
    """tower face: floors of windows, lit in runs because whole office floors stay on. base/top = blank metres at the ends"""
    s = Wall(w, h, 1024 / h if h > w else 1024 / w, np.ones((8, 8, 3), np.float32) * np.array(wall) / 255); r = np.random.default_rng(seed); s.im = s.im * (.8 + .4 * noise(s.h, s.w, 60, seed, 4))[..., None]; fh = (h - base - top) / floors; bw = w / bays
    for f in range(floors):
        z = base + f * fh; on = r.random() < p_on * 1.5; busy = r.random() < p_on * .75; c0 = pal[r.integers(0, 4)]
        for b in range(bays):
            if r.random() < 1 - run: on = r.random() < (p_on * (1.9 if busy else .7))
            lit = on; col = (pal[r.integers(0, 4)] * .4 + c0 * .6) * r.uniform(.5, .88) * k if lit else np.array(glass) / 255 * r.uniform(.6, 1.35); x = b * bw + bw * (1 - ww) / 2; s.fill(x, z + fh * (1 - wh) * .55, x + bw * ww, z + fh * (1 - wh) * .55 + fh * wh, tuple(np.clip(col, 0, 1) * 255), 1. if lit else 0.)
        s.fill(0, z, w, z + fh * .09, tuple(v * .7 for v in wall))
    if fins:
        for i in range(fins + 1): x = i * w / fins; s.fill(x - .25, 0, x + .25, h, tuple(v * 1.25 for v in wall))
    s.im = np.clip(s.im, 0, 1); s.em = np.maximum(s.em, .5); s.save(name, size); return s
def alley(name, wins, door, seed, wm=9., hm=8.1):
    q = tile(crop(photo('castle_brick_07'), .02, .05, .9, .9, 840, 840)); q = np.tile(q, (3, 4, 1))[:int(hm * 200), :int(wm * 200)]; q = cv2.resize(q, (int(wm * 110), int(hm * 110)), interpolation=cv2.INTER_AREA); q = tint(q, (124, 88, 62), 1.05, .55); q = q * (1 + (noise(*q.shape[:2], 170, seed) - .5) * .7)[..., None]; s = Wall(wm, hm, 110, q)
    for i, (x, z0, z1, w) in enumerate(wins): s.sash(x, z0, z1, w, seed + i, panes=(3, 3), frame=(196, 184, 160), sill=(170, 156, 130), lintel=(150, 132, 104), curtain=False, sw=.075)
    if door:
        x, w, h_ = door; s.fill(x - .32, 0, x + w + .32, h_ + .46, tint(crop(photo('sandstone_blocks_05'), 0, 0, .6, .9, 180, 300), (160, 138, 104), .8, .3)); s.dark(x - .04, 0, x + w + .04, h_ + .05, .6, .06); d_ = tint(crop(photo('brown_planks_03'), 0, 0, .5, .9, 180, 360), (96, 46, 24), 1.1, .6); p, d = D(d_)
        for c in ((16, 20, 80, 110), (100, 20, 164, 110), (16, 130, 80, 230), (100, 130, 164, 230), (16, 250, 80, 340), (100, 250, 164, 340)): d.rectangle(c, outline=(44, 20, 12), width=5); d.line((c[0] + 5, c[3] - 3, c[2] - 3, c[3] - 3), fill=(150, 80, 44), width=3)
        d.rectangle((160, 176, 168, 214), fill=(180, 150, 100)); s.fill(x, 0, x + w, h_, arr(p))
    s.fill(0, hm - .22, wm, hm, ph('concrete_wall_007', 256, 16, (142, 124, 98), .8, .3)); s.im[s.Z(hm - .22):s.Z(hm - .32)] *= .5; s.soot(seed, .45); s.save(name, (576, 520))
def carve(n, fn, rgb=(200, 196, 180)): q = tint(crop(photo('concrete_wall_007'), 0, 0, .7, .7, 256, 256), rgb, .7, .3); p, d = D(q); fn(d); q = cv2.GaussianBlur(arr(p), (0, 0), .8); finish(drips(q, 2, 10, .25, 0, (.4, .34, .25)), n, 128)
DK, MD, LT = (106, 101, 90), (152, 147, 132), (226, 224, 212)
# --- pyramid tower: stone-steel grid of small windows, many lit
office('lit_t0', 38, 122, (256, 832), 44, 26, (142, 130, 110), (52, 50, 50), WARM, 3, ww=.6, wh=.52, run=.6, p_on=.46, base=2, top=3, fins=2)
# --- dark glass tower with white floors
office('lit_t1', 40, 100, (256, 640), 36, 24, (92, 112, 114), (56, 74, 80), COOL, 5, ww=.84, wh=.48, run=.62, p_on=.44, base=2, top=8)
# --- second glass tower, greener
office('lit_t2', 32, 90, (208, 576), 34, 20, (88, 116, 112), (54, 78, 80), COOL, 8, ww=.82, wh=.5, run=.62, p_on=.48, base=1, top=5)
# --- brown block behind
office('lit_t3', 24, 75, (160, 512), 24, 12, (98, 76, 68), (46, 40, 42), WARM, 9, ww=.5, wh=.5, run=.5, p_on=.34, base=1, top=2)
# --- podium glass block, blue-grey with bright ribbons, arcade at the foot
s = office('lit_pod', 40, 37, (512, 472), 9, 26, (66, 76, 86), (44, 54, 68), WARM, 11, ww=.9, wh=.5, run=.86, p_on=.42, base=5, top=4, k=.95); s.fill(0, 0, 40, 5, (40, 42, 46)); [s.fill(i * 4 + .5, .3, i * 4 + 3.6, 4.4, tuple(int(v * (1 if i in (0, 1, 2, 3, 8, 9) else .35)) for v in (150, 150, 124)), 1. if i in (0, 1, 2, 3, 8, 9) else 0.) for i in range(10)]; s.fill(0, 33.2, 40, 37, (52, 46, 52)); s.save('lit_pod', (512, 472))
# --- concrete-framed block, few lights, lit ground floor
s = office('lit_conc', 38, 30, (512, 404), 8, 19, (100, 86, 78), (50, 46, 50), WARM, 13, ww=.7, wh=.6, run=.5, p_on=.12, base=4, top=1.5, fins=6); [s.fill(i * 3.8 + .4, .3, i * 3.8 + 3.4, 3.4, (206, 160, 96), 1.) for i in range(10)]; s.save('lit_conc', (512, 404))
# --- pale block with bands of small lit windows
office('lit_pale', 30, 45, (320, 480), 13, 20, (92, 80, 66), (46, 42, 42), WARM, 17, ww=.62, wh=.5, run=.72, p_on=.5, base=4, top=1, k=.8)
# --- orange-brick wharf building with lit arches at the foot
s = Wall(34, 22, 24, stock(816, 528, 40, (110, 78, 58), 7)); r = np.random.default_rng(4)
for f in range(5):
    for i in range(12): x = 1 + i * 2.75; l = r.random() < .34 or f < 1; s.fill(x, 5 + f * 3.35, x + 1.5, 7.2 + f * 3.35, (196, 150, 84) if l else (34, 30, 36), 1. if l else 0.); s.fill(x - .2, 4.8 + f * 3.35, x + 1.7, 5 + f * 3.35, (134, 108, 84))
for i in range(9): x = .8 + i * 3.7; s.draw(lambda d, x=x: (d.pieslice((s.X(x), s.Z(4.0), s.X(x + 2.6), s.Z(1.4)), 180, 360, fill=(190, 142, 78)), d.rectangle((s.X(x), s.Z(2.7), s.X(x + 2.6), s.Z(.2)), fill=(176, 128, 66)))); s.em[s.box(x, .2, x + 2.6, 3.9)] = 1
pass
# --- near block across the basin: dark panels, pale fins, big windows with blinds
s = Wall(24, 36, 28, ph('Paper001', 672, 1008, (84, 76, 76), .5, .2)); r = np.random.default_rng(6)
for f in range(9):
    for i in range(6):
        x = .5 + i * 4.0; z = 4.6 + f * 3.45; l = r.random() < .42
        for j in range(3): q = (np.ones((20, 12, 3), np.float32) * np.array((214, 190, 130)) / 255 * np.linspace(1.05, .6, 20)[:, None, None]) if l else np.ones((4, 4, 3), np.float32) * np.array((34, 34, 42)) / 255; s.fill(x + .1 + j * 1.0, z, x + 1.0 + j * 1.0, z + 1.7, q, 1. if l else 0.)
for i in range(7): x = i * 4.0; s.fill(x - .3, 0, x + .3, 36, (92, 80, 76))
s.em = np.maximum(s.em, .4); s.fill(0, 0, 24, 3.6, (30, 28, 32)); [s.fill(i * 4 - .35, 0, i * 4 + .35, 4.2, (128, 112, 104)) for i in range(7)]; s.save('lit_near', (512, 768))
# --- low concrete flats at the roadside
s = Wall(20, 11, 48, ph('concrete_wall_007', 960, 528, (120, 98, 78), 1.1, .3)); r = np.random.default_rng(3)
for f in range(3):
    for i in range(6): x = 1 + i * 3.2; z = 1.2 + f * 3.4; l = (i + f * 2) % 5 == 0; s.fill(x, z, x + 1.8, z + 1.6, (240, 214, 150) if l else (34, 30, 34), 1. if l else 0.); s.fill(x + .86, z, x + .94, z + 1.6, (50, 44, 42)); s.dark(x - .1, z + 1.55, x + 1.9, z + 1.75, .5, .05)
    s.fill(0, 3.9 + f * 3.4, 20, 4.15 + f * 3.4, (104, 90, 74))
s.soot(5, .4); s.em = np.maximum(s.em, .22); s.save('lit_flats', (640, 352))
# --- glowing pyramid, louvred steel lit from below
q = np.ones((256, 256, 3), np.float32) * np.array((214, 200, 168)) / 255; y, x = np.mgrid[:256, :256] / 256; q *= (.50 + .62 * y)[..., None]; q[(np.arange(256) % 16) < 2] *= .72; q[:, (np.arange(256) % 32) < 2] *= .78; q[240:] = (1, .95, .80); q *= (.85 + .3 * noise(256, 256, 40, 4))[..., None]; finish(q, 'glow_pyramid', 128)
# --- glowing company sign without a company: abstract mark
q = np.zeros((64, 256, 3), np.float32) + (.12, .11, .13); p, d = D(q); d.text((104, 32), 'OSTLER', font=F('georgiab.ttf', 40), fill=(236, 236, 240), anchor='mm'); d.ellipse((210, 14, 246, 50), fill=(70, 160, 220)); d.pieslice((210, 14, 246, 50), 20, 200, fill=(236, 236, 240)); finish(arr(p), 'glow_ostler', (256, 64))
# --- the City: spiral-diamond tower
q = np.zeros((512, 256, 3), np.float32) + (.06, .08, .12); em = np.zeros((512, 256), np.float32); r = np.random.default_rng(2); y, x = np.mgrid[:512, :256]; a, b = (x + y * .5) % 64, (x - y * .5) % 64
for f in range(40):
    for i in range(16):
        if r.random() < .42: e = (slice(f * 12 + 14, f * 12 + 20), slice(i * 16 + 2, i * 16 + 14)); q[e] = COOL[r.integers(0, 4)] * r.uniform(.5, 1) * (1, 1, .8); em[e] = 1
m = (a < 7) | (b < 7); q[m] = (.05, .07, .10); em[m] = 0; finish(q, 'lit_gherkin', (128, 256), 256, .05, 1 - em)
# --- old alley brick, tile, 3 x 3 m: uneven red-brown courses
q = tile(crop(photo('castle_brick_07'), .02, .05, .9, .9, 900, 900)); q = tint(q, (126, 98, 76), 1.05, .5); q = q * (1 + (noise(900, 900, 150, 4) - .5) * .7)[..., None]; q = over(q, (.10, .07, .06), smooth(noise(900, 900, 200, 9, 5), .52, .85) * .5); finish(tile(q), 'brick_alley', 512, sharpen=.04)
# --- the same brick, paler and bigger-looking for the rooftop
q = tile(crop(photo('castle_brick_07'), .02, .05, .9, .9, 900, 900)); q = tint(q, (128, 98, 74), 1.1, .5); q = q * (1 + (noise(900, 900, 200, 14) - .5) * .5)[..., None]; finish(tile(q), 'brick_roof', 512, sharpen=.04)
# --- clay pot: rim band at the top
q = ph('rusty_painted_metal', 256, 256, (176, 92, 54), .35, .2); q[18:26] *= .55; q[:18] *= 1.08; q[210:216] *= .6; q[216:] *= .85; finish(q * (1 + (noise(256, 256, 50, 3) - .5) * .4)[..., None], 'pot_clay', 128)
# --- dock paving: big pale slabs, 6 m
q = tint(crop(photo('concrete_pavement'), 0, 0, 1, 1, 1024, 1024), (150, 122, 98), .5, .3); p, d = D(q); r = np.random.default_rng(16)
for j in range(8):
    x = int(r.integers(-200, 0))
    while x < 1024: w = int(r.integers(180, 330)); d.rectangle((x, j * 128, x + w, j * 128 + 128), outline=(98, 74, 58), width=4); x += w
q = arr(p); finish(q * (1 + (noise(1024, 1024, 160, 3) - .5) * .4)[..., None], 'flags_dock', 512)
# --- alley house wall, 9 x 8.1 m: two sash windows, plank door in a stone surround, then plain
alley('lit_alley_a', ((1.72, 3.4, 5.0, 1.15), (1.72, 5.7, 7.2, 1.15)), (2.05, 1.45, 2.3), 5)
# --- alley house wall b: small paired windows further along
alley('lit_alley_b', ((2.3, 3.4, 4.7, .95), (2.3, 5.4, 6.7, .95), (6.6, 3.2, 4.4, .9), (6.6, 5.3, 6.5, .9)), None, 9)
# --- lit sandstone pier behind the lamp
q = tile(tint(crop(photo('factory_brick'), 0, 0, 1, 1, 512, 512), (134, 104, 66), 1.1, .4)); finish(grime(q, 5, .3), 'pier_stone', 256)
# --- wet cobbles and their bumps
q = tile(crop(photo('cobblestone_floor_04'), 0, 0, 1, 1, 1024, 1024)); g = q.mean(2); t = tint(q, (66, 57, 51), 1.3, .15); t = t * (1 + (noise(1024, 1024, 300, 5) - .5) * .5)[..., None]; finish(t, 'cobbles', 512); g = cv2.GaussianBlur(g, (0, 0), 5); g = (g - g.min()) / (g.max() - g.min()); finish(np.repeat(g[..., None], 3, 2), 'height_cobbles', 256, sharpen=0)
# --- cathedral: ashlar with panels, 512 = 8 m
q = tint(crop(photo('sandstone_blocks_08'), 0, 0, 1, 1, 512, 512), (198, 194, 178), .9, .3); q = q * (1 + (noise(512, 512, 120, 2) - .5) * .3)[..., None]; q = drips(q, 3, 24, .3, 0, (.4, .34, .25)); finish(tile(q), 'dome_stone', 256)
# --- cathedral: drum attic with square windows, one bay = one repeat; entablature; pilaster pair with panel
carve('dome_attic', lambda d: (d.rectangle((0, 0, 255, 26), fill=LT), d.rectangle((0, 26, 255, 38), fill=DK), d.rectangle((0, 220, 255, 255), fill=LT), d.rectangle((0, 212, 255, 220), fill=DK), d.rectangle((66, 74, 190, 186), fill=LT), d.rectangle((80, 88, 176, 176), fill=(70, 64, 54)), d.rectangle((0, 44, 22, 206), fill=MD), d.rectangle((234, 44, 255, 206), fill=MD)))
# --- cathedral: entablature strip with brackets
carve('dome_frieze', lambda d: (d.rectangle((0, 0, 255, 50), fill=LT), d.rectangle((0, 50, 255, 66), fill=DK), [d.rectangle((x, 66, x + 18, 104), fill=LT) for x in range(6, 256, 32)], [d.rectangle((x + 18, 66, x + 32, 104), fill=DK) for x in range(6, 256, 32)], d.rectangle((0, 104, 255, 118), fill=MD), d.rectangle((0, 196, 255, 206), fill=DK), d.rectangle((0, 206, 255, 255), fill=LT)))
# --- cathedral: church wall bay with pilasters, niche and panel
carve('dome_bay', lambda d: (d.rectangle((0, 0, 255, 14), fill=LT), d.rectangle((0, 14, 255, 24), fill=DK), [(d.rectangle((x, 28, x + 34, 240), fill=(210, 206, 192)), d.line((x + 34, 28, x + 34, 240), fill=DK, width=6), d.rectangle((x - 5, 26, x + 40, 44), fill=LT)) for x in (12, 206)], d.rectangle((84, 70, 172, 214), fill=LT), d.rectangle((96, 84, 160, 204), fill=(120, 116, 106)), d.polygon([(74, 70), (128, 42), (182, 70)], fill=LT, outline=DK), d.rectangle((0, 240, 255, 255), fill=LT)))
# --- lead roof with ribs: one rib per repeat
x = np.arange(256) / 256; q = ph('Paper001', 256, 256, (136, 140, 146), .6, .2) * (.82 + .34 * np.exp(-((x - .5) / .10) ** 2) - .24 * np.exp(-((x - .66) / .06) ** 2))[None, :, None]; finish(drips(q, 5, 30, .3, 0, (.3, .3, .3)), 'dome_lead', 128)
# --- river wall stone, tile 2 m
q = tile(tint(crop(photo('sandstone_blocks_05'), 0, 0, 1, 1, 512, 512), (146, 112, 74), .9, .4)); finish(grime(q, 8, .3), 'river_stone', 256)
# --- river paving: big worn sandstone flags, 3 m
q = tint(crop(photo('concrete_pavement'), 0, 0, 1, 1, 768, 768), (112, 88, 72), .5, .3); p, d = D(q); r = np.random.default_rng(6); y = 0; ys = (0, 150, 270, 420, 540, 768)
for a, b in zip(ys, ys[1:]):
    x = int(r.integers(-160, 0))
    while x < 768: w = int(r.integers(170, 290)); k = r.uniform(.86, 1.12); d.rectangle((x, a, x + w, b), outline=(52, 38, 32), width=5); x += w
q = arr(p); q = q * (1 + (noise(768, 768, 130, 3) - .5) * .5)[..., None]; finish(q, 'flags_river', 512)
# --- bar deck: metre-square pale tiles
q = ph('concrete_wall_007', 512, 512, (150, 148, 156), .7, .2); p, d = D(q); [(d.line((i, 0, i, 511), fill=(92, 90, 100), width=4), d.line((0, i, 511, i), fill=(92, 90, 100), width=4)) for i in (0, 256, 510)]; q = arr(p); finish(q * (1 + (noise(512, 512, 90, 7) - .5) * .35)[..., None], 'deck_tile', 256)
# --- glass panel, half clear: alpha is kept as painted
q = np.ones((128, 128, 3), np.float32) * (.16, .34, .38); y, x = np.mgrid[:128, :128]; q = q * (1 + .5 * np.exp(-(((x - y * .6 - 20) % 90 - 20) / 9.) ** 2))[..., None]; q[-10:] = (.36, .62, .66); Image.fromarray(np.dstack([np.clip(q, 0, 1) * 255, np.full((128, 128), 158.)]).astype(np.uint8)).save(OUT + 'glass_panel.png')
# --- cocktail light cube, blue spot, globe lamp, alley lantern
for n, c in (('glow_cube', (.36, .72, 1.)), ('glow_blue', (.30, .46, 1.)), ('glow_globe', (1., .80, .46)), ('glow_gas', (1., .92, .70))): y, x = np.mgrid[:32, :32] / 31 - .5; q = np.ones((32, 32, 3), np.float32) * c; q = np.clip(q * (1.15 - .5 * (x * x + y * y) * 2)[..., None] + np.clip(.35 - np.hypot(x, y), 0, 1)[..., None] * .7, 0, 1); finish(q, n, 32, sharpen=0)
# --- swatch sheet, 4 x 4 of 128: sofa, table top, bench wood, hull / copper dish, pigeon, tank wood, tarpaulin / iron, white, rope, cabin / planter, soil, buoy red, mirror black
S_ = [('Fabric030', (206, 202, 206), .3), ('Paper001', (40, 34, 38), .8), ('wood_table', (104, 56, 32), 1.), ('rusty_painted_metal', (40, 34, 36), .9), ('painted_metal_shutter', (176, 172, 168), .5), ('Fabric030', (92, 90, 104), .8), ('weathered_planks', (104, 78, 52), 1.1), ('Plastic006', (56, 70, 82), .8), ('Paper001', (30, 28, 32), .8), ('white_rough_plaster', (214, 208, 196), .5), ('Fabric030', (120, 100, 70), 1.), ('painted_metal_shutter', (150, 96, 40), .6), ('concrete_wall_007', (112, 98, 86), .9), ('leafy_grass', (54, 44, 30), 1.2), ('Paper001', (176, 40, 30), .7), ('Plastic006', (18, 18, 22), .5)]
c = np.zeros((512, 512, 3), np.float32)
for i, (n, col, con) in enumerate(S_): c[i // 4 * 128:i // 4 * 128 + 128, i % 4 * 128:i % 4 * 128 + 128] = edge_dark(ph(n, 128, 128, col, con, .4), .25, .05)
finish(c, 'river_bits', 512)
# --- autumn plane leaves, cut out
im = np.zeros((512, 512, 3), np.float32) + (.30, .24, .06); al = Image.new('L', (512, 512), 0); da = ImageDraw.Draw(al); p, d = D(im); r = np.random.default_rng(11)
for i in range(64):
    cx, cy = r.normal(250, 90), r.normal(236, 84); R_ = r.uniform(58, 100); a0 = r.uniform(0, 6.28); pts = []
    for k, (a, m) in enumerate(((0, 1.), (.32, .52), (.62, .92), (1.0, .46), (1.45, .80), (1.95, .42), (2.6, .50), (3.14, .30), (3.68, .50), (4.33, .42), (4.83, .80), (5.28, .46), (5.66, .92), (5.96, .52))): pts.append((cx + math.cos(a0 + a) * R_ * m, cy + math.sin(a0 + a) * R_ * m))
    v = r.uniform(.55, 1.25); C = [(196, 142, 30), (158, 122, 30), (204, 128, 26), (120, 100, 28)][r.integers(0, 4)]; d.polygon(pts, fill=tuple(int(min(255, u * v)) for u in C), outline=tuple(int(u * v * .55) for u in C)); da.polygon(pts, fill=255); d.line((cx, cy, *pts[0]), fill=tuple(int(u * v * .6) for u in C), width=2)
finish(arr(p), 'cut_autumn', 512, alpha=np.asarray(al).astype(np.float32) / 255)
# --- river boat side: hull below, lit cabin above, 12 x 2.6 m
s = Wall(12, 2.6, 42, ph('rusty_painted_metal', 504, 109, (34, 26, 26), .8, .4)); s.fill(1.2, 1.1, 10.2, 2.5, (96, 62, 26)); [s.fill(1.5 + i * 1.08, 1.35, 2.3 + i * 1.08, 2.2, (252, 190, 80), 1.) for i in range(8)]; s.fill(0, 1.0, 12, 1.12, (150, 110, 60)); s.im[:s.Z(2.5), :] = (.2, .13, .08); s.save('lit_boat', (256, 56))
# --- warehouse with two lit strips, for the middle distance
s = Wall(30, 9, 32, stock(960, 288, 60, (96, 58, 44), 77)); [s.fill(2 + i * 4.6, 5.2, 4.2 + i * 4.6, 6.6, (246, 188, 84) if i in (1, 4) else (34, 28, 32), 1. if i in (1, 4) else 0.) for i in range(6)]; [s.fill(1 + i * 7.2, 1.0, 7 + i * 7.2, 2.0, (240, 190, 90) if i in (0, 2) else (40, 34, 36), 1. if i in (0, 2) else 0.) for i in range(4)]; s.fill(0, 8.6, 30, 9, (92, 80, 76)); s.soot(4, .5); s.save('lit_shed', (512, 154))
# --- round tunnel entrance: brick and arched door, name over it
s = Wall(8, 4.2, 64, stock(512, 268, 64, (118, 88, 60), 31)); s.fill(2.9, 0, 5.1, 2.9, (222, 196, 140), 1.); s.fill(3.95, 0, 4.05, 2.9, (60, 46, 36)); s.fill(2.7, 2.9, 5.3, 3.1, (170, 150, 120)); s.fill(1.2, 3.25, 6.8, 3.85, (36, 60, 52)); s.text(4, 3.55, 'RIVER FOOT TUNNEL', 'georgiab.ttf', .36, (236, 226, 196), glow=True); s.save('lit_tunnel', (512, 268))
# --- lift doors up to the roof bar, 4.2 x 3.06 m: brushed doors, call button, lit name
s = Wall(4.2, 3.06, 100, ph('Plastic006', 420, 306, (34, 34, 42), .6, .3)); st = ph('Paper001', 90, 220, (128, 130, 138), .7, .3); s.fill(1.1, 0, 2.08, 2.2, st); s.fill(2.12, 0, 3.1, 2.2, st[:, ::-1]); s.fill(1.0, 2.2, 3.2, 2.3, (150, 152, 160)); s.fill(1.0, 0, 1.1, 2.3, (150, 152, 160)); s.fill(3.1, 0, 3.2, 2.3, (150, 152, 160)); s.dark(2.06, 0, 2.14, 2.2, .3, .02)
s.fill(3.42, 1.0, 3.6, 1.35, (150, 152, 160)); s.fill(3.48, 1.13, 3.54, 1.2, (120, 200, 255), 1.); s.fill(.5, 2.42, 3.7, 2.94, (18, 20, 34)); s.text(2.1, 2.68, 'THE SKYLIGHT', 'georgiab.ttf', .34, (150, 200, 255), glow=True); s.save('lit_lift', (420, 306))

import subprocess, sys; subprocess.run([sys.executable, HERE + '/textures_dock.py'], check=True)      # the sheds and flats are remade there

import runpy; runpy.run_path(HERE + '/textures_tree.py') if os.path.exists(HERE + '/tex/lit_props_l.png') else None      # leaves and bark come from here
