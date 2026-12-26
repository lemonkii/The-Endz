from castlib import *
# --- bomber jacket, combat trousers
person('bomber', 'tan', 'black', 1, body('Fabric030', (34, 38, 34), 1, .5, zip_=(120, 118, 108), hem=(26, 28, 26), collar=(24, 26, 24)), sleeve('Fabric030', (34, 38, 34), 2, .6, (24, 26, 24)), trousers((92, 92, 86), 3), stub=.45, hairline=.70)
# --- puffer
q = body('Fabric030', (30, 44, 82), 11, .3, zip_=(170, 170, 176), pockets=False); y = np.arange(160); q *= (.72 + .42 * np.abs(np.sin(y / 160 * 3.1416 * 7)))[:, None, None]; s = sleeve('Fabric030', (30, 44, 82), 12, .3); s *= (.72 + .42 * np.abs(np.sin(y / 160 * 3.1416 * 8)))[:, None, None]
person('puffer', 'dark', 'black', 2, q, s, jeans((104, 122, 150), 13), extra=hood_((46, 46, 50), 4), hairline=.74, stub=.3)
# --- parka
person('parka', 'pale', 'brown', 3, body('cotton_jersey', (74, 74, 48), 21, .45, zip_=(120, 104, 60), belt=None), sleeve('cotton_jersey', (74, 74, 48), 22), jeans((44, 50, 66), 23), shoes=((92, 70, 48), (40, 32, 26)), extra=hood_((66, 66, 42), 24), stub=.25)
# --- tracksuit
person('tracky', 'brown', 'black', 4, mark(body('cotton_jersey', (96, 24, 34), 31, .4, zip_=(214, 210, 204), hem=(80, 20, 28), pockets=False), lambda d: (d.rectangle((0, 34, 256, 48), fill=(206, 202, 194)), d.rectangle((0, 50, 256, 53), fill=(206, 202, 194)), d.line((128, 0, 128, 160), fill=(60, 14, 20), width=3))), sleeve('cotton_jersey', (96, 24, 34), 32, .4), trousers((88, 22, 32), 33), extra=cloth('cotton_jersey', 256, 96, (206, 202, 194), 34, .10), hairline=.80)
# --- denim jacket
person('denim', 'olive', 'brown', 5, body('denim_fabric_03', (70, 92, 126), 41, .45, buttons=(186, 170, 120), hem=(58, 76, 104), collar=(58, 78, 108), inner=((196, 192, 184), 26)), sleeve('denim_fabric_03', (70, 92, 126), 42, .5, (56, 74, 102)), trousers((34, 34, 38), 43), shoes=((40, 38, 38), (24, 24, 24)), stub=.5, hairline=.68)
# --- check shirt over a tee
q = body('cotton_jersey', (150, 66, 48), 51, .4, inner=((210, 208, 200), 16, 13), pockets=False); m = np.ones((160, 256)); m[:, np.arange(256) % 16 < 5] *= .55; m[np.arange(160) % 16 < 5] *= .55; keep = (np.abs(np.arange(256) - 128) > 30)[None, :]; q = q * np.where(keep, m, 1)[..., None]
s = sleeve('cotton_jersey', (150, 66, 48), 52, .4, skin='pale', cut=.46); m = np.ones((160, 128)); m[:, np.arange(128) % 16 < 5] *= .55; m[np.arange(160) % 16 < 5] *= .55; m[73:] = 1; person('check', 'pale', 'ginger', 6, q.astype(np.float32), (s * m[..., None]).astype(np.float32), jeans((86, 104, 134), 53), hairline=.70)
# --- leather jacket
person('leather', 'olive', 'black', 7, body('fabric_leather_01', (70, 42, 28), 61, .5, zip_=(170, 160, 140), collar=(56, 34, 22), inner=((40, 40, 44), 22)), sleeve('fabric_leather_01', (70, 42, 28), 62, .6), jeans((60, 74, 100), 63), shoes=((58, 38, 26), (24, 20, 18)), stub=.7, hairline=.69)
# --- doorman: black T-shirt tucked into black trousers, belt
person('doorman', 'brown', 'black', 8, mark(body('cotton_jersey', (30, 30, 34), 71, .4, pockets=False, collar=(22, 22, 25)), lambda d: (d.rectangle((0, 148, 256, 160), fill=(20, 18, 18)), d.line((0, 147, 256, 147), fill=(60, 58, 60), width=1), d.rectangle((121, 149, 136, 159), outline=(150, 148, 142), width=2))), sleeve('cotton_jersey', (30, 30, 34), 72, .4, skin='brown', cut=.36), trousers((34, 33, 37), 73), shoes=((26, 25, 26), (14, 14, 14)), hairline=.80, stub=.55)
# --- hoodie
person('hoodie', 'dark', 'black', 9, mark(body('cotton_jersey', (112, 112, 116), 81, .45, hem=(96, 96, 100), pockets=False), lambda d: (d.line((92, 96, 78, 146), fill=(66, 66, 70), width=3), d.line((164, 96, 178, 146), fill=(66, 66, 70), width=3), d.line((92, 96, 164, 96), fill=(66, 66, 70), width=3), d.text((128, 58), 'ENDZ', font=F('impact.ttf', 40), fill=(40, 70, 120), anchor='mm'))), sleeve('cotton_jersey', (112, 112, 116), 82, .5, (94, 94, 98)), trousers((38, 38, 44), 83, stripe=(150, 150, 150)), extra=hood_((104, 104, 108), 84), stub=.2)
# --- striped polo
q = body('cotton_jersey', (30, 74, 62), 91, .35, pockets=False, collar=(214, 208, 190)); b = (np.arange(160) // 14) % 3 == 1; q[b] = (np.array((210, 200, 172)) / 255 * folds(256, 160, 91, .35))[b]; person('polo', 'pale', 'blonde', 10, q, sleeve('cotton_jersey', (30, 74, 62), 92, .3, skin='pale', cut=.36), jeans((98, 112, 136), 93), hairline=.72, stub=.1)
# --- women: lilac wrap top with boot-cut jeans
q = body('cotton_jersey', (150, 122, 176), 101, .3, pockets=False); sk = ph('cotton_jersey', 256, 160, SK['tan'], .5, .2); x = np.abs(np.arange(256) - 128)[None]; yy = np.arange(160)[:, None]; m = (yy < 26 + .0 * x) | (yy < 54 - x * .55); m &= ~((x > 34) & (x < 42)); q[np.broadcast_to(m, q.shape[:2])] = sk[np.broadcast_to(m, q.shape[:2])]
person('wrap', 'tan', 'black', 11, q, ph('cotton_jersey', 128, 160, SK['tan'], .5, .2) * np.linspace(1.04, .97, 160)[:, None, None].astype(np.float32), jeans((70, 88, 122), 102, .45), shoes=((30, 26, 28), (18, 16, 16)), fem=True, lips=(150, 60, 66))
# --- denim skirt, white cropped jacket, knee boots
leg = ph('cotton_jersey', 192, 192, tuple(int(v * .62) for v in SK['pale']), .6, .2); leg[96:] = cloth('fabric_leather_01', 192, 96, (46, 30, 24), 112, .5, ((.8, .2),)); leg[94:98] *= .5
person('skirt', 'pale', 'ginger', 12, body('cotton_jersey', (206, 202, 192), 111, .4, zip_=(130, 128, 122), collar=(190, 186, 176)), sleeve('cotton_jersey', (206, 202, 192), 113, .45), leg, shoes=((44, 28, 22), (22, 16, 14)), extra=cloth('denim_fabric_03', 256, 96, (76, 96, 130), 114, .35), fem=True, lips=(160, 62, 58))
# --- velour tracksuit
person('velour', 'brown', 'brown', 13, body('Fabric030', (52, 78, 80), 121, .4, zip_=(196, 190, 170), hem=(40, 62, 64)), sleeve('Fabric030', (52, 78, 80), 122, .45, (40, 62, 64)), trousers((48, 72, 74), 123, 'Fabric030'), extra=hood_((52, 78, 80), 124), fem=True, lips=(136, 52, 60))
# --- beige mac
person('mac', 'olive', 'black', 14, body('cotton_jersey', (168, 146, 108), 131, .35, buttons=(86, 66, 44), inner=((44, 38, 48), 24)), sleeve('cotton_jersey', (168, 146, 108), 132, .4), trousers((40, 38, 46), 133), shoes=((26, 24, 26), (16, 16, 16)), extra=cloth('cotton_jersey', 256, 96, (168, 146, 108), 134, .35), fem=True, lips=(140, 50, 54))
# ================ people of the video's own shots
def skinned(q, sk, m): t = ph('cotton_jersey', q.shape[1], q.shape[0], SK[sk], .5, .2); return np.where(m[..., None], t, q).astype(np.float32)
YY, XX = np.mgrid[:160, :256]; fx = np.abs(XX - 128)                       # rows from collar to hem, distance from the middle of the front
bare_arm = lambda sk: ph('cotton_jersey', 128, 160, SK[sk], .5, .2) * np.linspace(1.04, .97, 160)[:, None, None].astype(np.float32)
def zig(a, b, c):
    """knitted pattern of its own: wavy bands and dots"""
    def f(k, T, Z, n):
        w = Z + 9 * np.sin(T / 11.) ; m1 = (np.abs(w - 212) < 5) | (np.abs(w - 178) < 4); m2_ = np.abs(w - 195) < 5; dots = (np.sin(T / 3.2) * np.sin(Z / 5.5) > .62) & (Z < 92)
        for m, col in ((m1, a), (m2_, b), (dots, c)): k = np.where(m[..., None], k * 0 + np.array(col) / 255 * (.75 + .5 * k.mean(2, keepdims=True)), k)
        return k.astype(np.float32)
    return f
chain = lambda d: (d.line((104, 0, 112, 34, 128, 48, 144, 34, 152, 0), fill=(178, 178, 184), width=3, joint='curve'), d.ellipse((121, 46, 135, 60), fill=(196, 196, 200), outline=(110, 110, 118)))
# --- moped riders: black jackets, wide black trousers, white trainers, knitted masks
WT = ((222, 220, 214), (150, 150, 152))
person('rider_a', 'brown', 'black', 15, mark(body('fabric_leather_01', (36, 36, 40), 141, .55, zip_=(90, 90, 96), hem=(26, 26, 29)), chain), sleeve('fabric_leather_01', (36, 36, 40), 142, .6, (26, 26, 29)), trousers((34, 34, 38), 143), shoes=WT, neck=(30, 34, 58), mask=((34, 40, 74), zig((150, 40, 58), (70, 96, 160), (92, 116, 176))))
person('rider_b', 'tan', 'black', 16, body('cotton_jersey', (32, 32, 36), 151, .5, zip_=(80, 80, 86), hem=(24, 24, 27)), sleeve('cotton_jersey', (32, 32, 36), 152, .5), trousers((36, 36, 40), 153, stripe=(120, 120, 124)), shoes=WT, neck=(26, 26, 29), mask=((28, 28, 31), None))
# --- roof bar: boxy black jacket, white tee, wide indigo jeans; long hair, silver top, dark flares
person('navy', 'brown', 'black', 17, body('Fabric030', (30, 31, 38), 161, .5, zip_=(70, 70, 78), hem=(24, 25, 30), collar=(26, 27, 33)), sleeve('Fabric030', (30, 31, 38), 162, .55, (24, 25, 30)), jeans((44, 54, 84), 163, .6), shoes=WT, white=(214, 212, 206), hairline=.76, fade=.6, stub=.3)
q = body('Fabric030', (158, 164, 186), 171, .5, pockets=False); m = (YY < 34) & ~((fx > 30) & (fx < 37)) | (fx > 66) & (YY < 58) & ~((fx > 88) & (fx < 95)) | (YY > 122) & (YY < 146); q = skinned(q, 'tan', m); q[146:] = cloth('denim_fabric_03', 256, 14, (40, 48, 76), 172, .3)
person('silver', 'tan', 'black', 18, q, bare_arm('tan'), jeans((40, 48, 76), 173, .55), shoes=((34, 32, 36), (18, 18, 20)), fem=True, lips=(150, 56, 66))
# --- river walk: brown leather jacket, wide dark cargo trousers, patterned beanie, white trainers
cg = mark(trousers((52, 45, 38), 181, k=.6), lambda d: [(d.rectangle((192 * u - 15, 62, 192 * u + 15, 96), outline=(24, 21, 18), width=2), d.rectangle((192 * u - 16, 60, 192 * u + 16, 70), fill=(46, 40, 34), outline=(22, 19, 16))) for u in (.25, .75)])
y, x = np.mgrid[:96, :256]; q = cloth('Fabric030', 256, 96, (40, 42, 62), 182, .3); w = y + 5 * np.sin(x / 8.); [q.__setitem__(np.abs(w - a) < b, np.array(c) / 255) for a, b, c in ((30, 3, (156, 46, 60)), (44, 2.4, (92, 112, 160)), (58, 3, (156, 46, 60)))]; q = q * (1 - .12 * (x % 5 < 1))[..., None]; q[78:] *= .75
person('river', 'dark', 'black', 19, body('fabric_leather_01', (66, 48, 38), 183, .6, zip_=(120, 112, 100), hem=(42, 33, 28), collar=(50, 38, 31)), sleeve('fabric_leather_01', (66, 48, 38), 184, .65, (42, 33, 28)), cg, shoes=WT, extra=q.astype(np.float32), stub=.4)
# --- the club queue
q = body('fabric_leather_01', (150, 30, 38), 191, .4, pockets=False); m = (fx < 64) & (YY < 40) & ~((np.abs(fx - (10 + YY * .75)) < 6)) | (fx >= 64) & (YY < 56) | (YY > 108) & (YY < 148) | (fx >= 64) & (YY > 90) & (YY < 148); q = skinned(q, 'tan', m); q[148:] = cloth('denim_fabric_03', 256, 12, (74, 92, 126), 192, .3); q[56:90, :3] *= .5; q[56:90, -3:] *= .5
person('halter', 'tan', 'black', 20, q, bare_arm('tan'), jeans((84, 104, 140), 193, .5), shoes=((206, 204, 200), (120, 118, 116)), fem=True, lips=(166, 40, 50))
person('jacket', 'dark', 'black', 21, body('fabric_leather_01', (48, 34, 34), 201, .55, zip_=(130, 122, 112), collar=(38, 27, 27), hem=(36, 26, 26)), sleeve('fabric_leather_01', (48, 34, 34), 202, .6), jeans((98, 100, 108), 203, .5), shoes=WT, white=(210, 208, 202), stub=.35, hairline=.77)
def blue(q): q = q.copy(); q[:, 50:78] = cloth('cotton_jersey', 28, 160, (210, 210, 212), 212, .4); return q
person('trackie', 'dark', 'black', 22, mark(body('Fabric030', (36, 44, 78), 211, .45, zip_=(206, 206, 210), hem=(26, 32, 58), collar=(200, 200, 204), pockets=False), lambda d: [d.line((128 + s_ * 40, 0, 128 + s_ * 62, 60), fill=(210, 210, 214), width=5) for s_ in (-1, 1)]), blue(sleeve('Fabric030', (36, 44, 78), 213, .5, (26, 32, 58))), mark(trousers((36, 44, 78), 214, 'Fabric030'), lambda d: [d.line((192 * u + o, 0, 192 * u + o, 186), fill=(208, 208, 212), width=3) for u in (.25, .75) for o in (-6, 0, 6)]), shoes=WT, extra=cloth('cotton_jersey', 256, 96, (34, 48, 112), 215, .12), white=(212, 210, 206), hairline=.80)
person('washed', 'dark', 'black', 23, body('cotton_jersey', (40, 34, 36), 221, .5, zip_=(96, 90, 88), hem=(30, 26, 28), collar=(34, 29, 31)), sleeve('cotton_jersey', (40, 34, 36), 222, .55), jeans((126, 142, 170), 223, .5), shoes=((40, 38, 40), (190, 188, 184)), hairline=.78, fade=.5, stub=.25)
q = body('cotton_jersey', (32, 30, 34), 231, .4, pockets=False); m = (YY < 34) & ~((fx > 28) & (fx < 38)) | (fx > 66) & (YY < 50) & ~((fx > 86) & (fx < 96)); q = skinned(q, 'pale', m); q[146:] *= .6
leg = ph('cotton_jersey', 192, 192, tuple(int(v * .92) for v in SK['pale']), .5, .2); leg[:56] = cloth('denim_fabric_03', 192, 56, (40, 40, 48), 232, .4); leg[54:57] *= .5; leg[100:] = cloth('fabric_leather_01', 192, 92, (32, 28, 30), 233, .5, ((.8, .2),)); leg[98:102] *= .5
person('boots', 'pale', 'blonde', 24, q, bare_arm('pale'), leg, shoes=((34, 30, 32), (16, 14, 16)), fem=True, lips=(156, 60, 62))

# --- people in the clothes the London video is full of: office suits, and a skirt suit
def tie(q, c, knot=(24, 34)): return mark(q, lambda d: (d.polygon([(121, 4), (135, 4), (133, 14), (123, 14)], fill=tuple(int(v * .8) for v in c)), d.polygon([(124, 14), (132, 14), (136, 58), (128, 68), (120, 58)], fill=c), d.line((128, 14, 129, 60), fill=tuple(int(v * .7) for v in c))))
lap = lambda c: (lambda d: [d.polygon([(128 + s_ * 34, 0), (128 + s_ * 16, 24), (128 + s_ * 30, 34), (128 + s_ * 4, 74), (128 + s_ * 2, 78), (128 + s_ * 46, 20)], fill=tuple(int(v * 1.16) for v in c), outline=tuple(int(v * .45) for v in c)) for s_ in (-1, 1)])
for nm, sk, hr, sd, col, tc, kw in (('suit_a', 'dark', 'black', 25, (40, 43, 58), (92, 30, 36), dict(hairline=.77, fade=.5, stub=.2)), ('suit_b', 'pale', 'brown', 26, (64, 62, 62), (40, 52, 84), dict(hairline=.69, stub=.3)), ('suit_c', 'olive', 'grey', 27, (50, 44, 40), (70, 66, 40), dict(hairline=.74, age=.8, stub=.2))):
    q = tie(body('cotton_jersey', col, sd * 10 + 1, .42, buttons=(20, 18, 18), inner=((196, 194, 186), 30), pockets=True), tc); q = mark(q, lap(col)); s_ = sleeve('cotton_jersey', col, sd * 10 + 2, .5); s_[153:] = (.74, .73, .70); person(nm, sk, hr, sd, q, s_, trousers(col, sd * 10 + 3), shoes=((26, 22, 20), (14, 13, 13)), **kw)
col = (42, 40, 50); leg = ph('cotton_jersey', 192, 192, tuple(int(v * .5) for v in SK['brown']), .5, .2); q = mark(body('cotton_jersey', col, 281, .4, buttons=(20, 18, 18), inner=((198, 194, 186), 28), pockets=False), lap(col)); person('suit_d', 'brown', 'black', 28, q, sleeve('cotton_jersey', col, 282, .5), leg, shoes=((20, 18, 20), (12, 12, 12)), extra=cloth('cotton_jersey', 256, 96, col, 283, .35), fem=True, lips=(140, 50, 54))
