from peoplelib import *
# --- bomber jacket, combat trousers
person('bomber', 'tan', 'black', 1, body('Fabric030', (34, 38, 34), 1, .5, zip_=(120, 118, 108), hem=(26, 28, 26), collar=(24, 26, 24)), sleeve('Fabric030', (34, 38, 34), 2, .6, (24, 26, 24)), trousers((92, 92, 86), 3), stub=.45, hairline=.70)
# --- puffer
q = body('Fabric030', (30, 44, 82), 11, .3, zip_=(170, 170, 176), pockets=False); y = np.arange(160); q *= (.72 + .42 * np.abs(np.sin(y / 160 * 3.1416 * 7)))[:, None, None]; s = sleeve('Fabric030', (30, 44, 82), 12, .3); s *= (.72 + .42 * np.abs(np.sin(y / 160 * 3.1416 * 8)))[:, None, None]
person('puffer', 'dark', 'black', 2, q, s, jeans((104, 122, 150), 13), extra=hood_((46, 46, 50), 4), hairline=.74, stub=.3)
# --- parka
person('parka', 'pale', 'brown', 3, body('cotton_jersey', (74, 74, 48), 21, .45, zip_=(120, 104, 60), belt=None), sleeve('cotton_jersey', (74, 74, 48), 22), jeans((44, 50, 66), 23), shoes=((92, 70, 48), (40, 32, 26)), extra=hood_((66, 66, 42), 24), stub=.25)
# --- tracksuit
person('tracky', 'brown', 'black', 4, mark(body('cotton_jersey', (96, 24, 34), 31, .4, zip_=(214, 210, 204), hem=(80, 20, 28), pockets=False), lambda d: (d.rectangle((0, 34, 256, 48), fill=(206, 202, 194)), d.rectangle((0, 50, 256, 53), fill=(206, 202, 194)), d.line((128, 0, 128, 160), fill=(60, 14, 20), width=3))), sleeve('cotton_jersey', (96, 24, 34), 32, .4), trousers((88, 22, 32), 33), extra=hood_((206, 202, 194), 34), hairline=.80)
# --- denim jacket
person('denim', 'olive', 'brown', 5, body('denim_fabric_03', (70, 92, 126), 41, .45, buttons=(186, 170, 120), hem=(58, 76, 104), collar=(58, 78, 108), inner=((196, 192, 184), 26)), sleeve('denim_fabric_03', (70, 92, 126), 42, .5, (56, 74, 102)), trousers((34, 34, 38), 43), shoes=((40, 38, 38), (24, 24, 24)), stub=.5, hairline=.68)
# --- check shirt over a tee
q = body('cotton_jersey', (150, 66, 48), 51, .4, inner=((210, 208, 200), 16, 13), pockets=False); m = np.ones((160, 256)); m[:, np.arange(256) % 16 < 5] *= .55; m[np.arange(160) % 16 < 5] *= .55; keep = (np.abs(np.arange(256) - 128) > 30)[None, :]; q = q * np.where(keep, m, 1)[..., None]
s = sleeve('cotton_jersey', (150, 66, 48), 52, .4, skin='pale', cut=.46); m = np.ones((160, 128)); m[:, np.arange(128) % 16 < 5] *= .55; m[np.arange(160) % 16 < 5] *= .55; m[73:] = 1; person('check', 'pale', 'ginger', 6, q.astype(np.float32), (s * m[..., None]).astype(np.float32), jeans((86, 104, 134), 53), hairline=.70)
# --- leather jacket
person('leather', 'olive', 'black', 7, body('fabric_leather_01', (70, 42, 28), 61, .5, zip_=(170, 160, 140), collar=(56, 34, 22), inner=((40, 40, 44), 22)), sleeve('fabric_leather_01', (70, 42, 28), 62, .6), jeans((60, 74, 100), 63), shoes=((58, 38, 26), (24, 20, 18)), stub=.7, hairline=.69)
# --- doorman: long black overcoat, white shirt, earpiece
person('doorman', 'brown', 'black', 8, body('poly' if 0 else 'cotton_jersey', (27, 27, 31), 71, .3, inner=((206, 206, 204), 22), buttons=(70, 70, 74)), sleeve('cotton_jersey', (27, 27, 31), 72, .4), trousers((24, 24, 27), 73), shoes=((22, 21, 22), (14, 14, 14)), extra=hood_((27, 27, 31), 74) * .95, hairline=.80, stub=.55)
# --- hoodie
person('hoodie', 'dark', 'black', 9, mark(body('cotton_jersey', (112, 112, 116), 81, .45, hem=(96, 96, 100), pockets=False), lambda d: (d.line((92, 96, 78, 146), fill=(66, 66, 70), width=3), d.line((164, 96, 178, 146), fill=(66, 66, 70), width=3), d.line((92, 96, 164, 96), fill=(66, 66, 70), width=3), d.text((128, 58), 'ENDZ', font=F('impact.ttf', 40), fill=(40, 70, 120), anchor='mm'))), sleeve('cotton_jersey', (112, 112, 116), 82, .5, (94, 94, 98)), trousers((38, 38, 44), 83, stripe=(150, 150, 150)), extra=hood_((104, 104, 108), 84), stub=.2)
# --- striped polo
q = body('cotton_jersey', (30, 74, 62), 91, .35, pockets=False, collar=(214, 208, 190)); b = (np.arange(160) // 14) % 3 == 1; q[b] = (np.array((210, 200, 172)) / 255 * folds(256, 160, 91, .35))[b]; person('polo', 'pale', 'blonde', 10, q, sleeve('cotton_jersey', (30, 74, 62), 92, .3, skin='pale', cut=.36), jeans((98, 112, 136), 93), hairline=.72, stub=.1)
# --- women: lilac wrap top with boot-cut jeans
q = body('cotton_jersey', (150, 122, 176), 101, .3, pockets=False); sk = ph('cotton_jersey', 256, 160, SK['tan'], .5, .2); x = np.abs(np.arange(256) - 128)[None]; yy = np.arange(160)[:, None]; m = (yy < 26 + .0 * x) | (yy < 54 - x * .55); m &= ~((x > 34) & (x < 42)); q[np.broadcast_to(m, q.shape[:2])] = sk[np.broadcast_to(m, q.shape[:2])]
person('wrap', 'tan', 'black', 11, q, ph('cotton_jersey', 128, 160, SK['tan'], .5, .2) * np.linspace(1.06, .88, 160)[:, None, None].astype(np.float32), jeans((70, 88, 122), 102, .45), shoes=((30, 26, 28), (18, 16, 16)), fem=True, lips=(150, 60, 66))
# --- denim skirt, white cropped jacket, knee boots
leg = ph('cotton_jersey', 192, 192, tuple(int(v * .62) for v in SK['pale']), .6, .2); leg[96:] = cloth('fabric_leather_01', 192, 96, (46, 30, 24), 112, .5, ((.8, .2),)); leg[94:98] *= .5
person('skirt', 'pale', 'ginger', 12, body('cotton_jersey', (206, 202, 192), 111, .4, zip_=(130, 128, 122), collar=(190, 186, 176)), sleeve('cotton_jersey', (206, 202, 192), 113, .45), leg, shoes=((44, 28, 22), (22, 16, 14)), extra=cloth('denim_fabric_03', 256, 96, (76, 96, 130), 114, .35), fem=True, lips=(160, 62, 58))
# --- velour tracksuit
person('velour', 'brown', 'brown', 13, body('Fabric030', (36, 116, 118), 121, .4, zip_=(196, 190, 170), hem=(30, 100, 102)), sleeve('Fabric030', (36, 116, 118), 122, .45, (30, 100, 102)), trousers((34, 110, 112), 123, 'Fabric030'), extra=hood_((36, 116, 118), 124), fem=True, lips=(136, 52, 60))
# --- beige mac
person('mac', 'olive', 'black', 14, body('cotton_jersey', (168, 146, 108), 131, .35, buttons=(86, 66, 44), belt=(140, 118, 84), inner=((44, 38, 48), 24)), sleeve('cotton_jersey', (168, 146, 108), 132, .4), trousers((40, 38, 46), 133), shoes=((26, 24, 26), (16, 16, 16)), extra=cloth('cotton_jersey', 256, 96, (160, 138, 102), 134, .4), fem=True, lips=(140, 50, 54))
# --- moped riders: helmets instead of bare heads
def helmet(rgb, band):
    p, d = D(ph('Plastic006', 256, 96, rgb, .35, .2)); d.rectangle((0, 40, 256, 52), fill=band); d.rectangle((0, 84, 256, 96), fill=(20, 20, 22)); return arr(p)
person('rider_a', 'tan', 'black', 15, mark(body('fabric_leather_01', (40, 58, 42), 141, .5, zip_=(150, 150, 140), hem=(28, 40, 30)), lambda d: d.rectangle((0, 52, 256, 58), fill=(176, 172, 160))), sleeve('fabric_leather_01', (40, 58, 42), 142, .6, (28, 40, 30)), jeans((58, 66, 84), 143), extra=helmet((214, 212, 204), (176, 44, 34)))
person('rider_b', 'brown', 'black', 16, body('cotton_jersey', (44, 40, 52), 151, .5, zip_=(140, 140, 146), hem=(34, 32, 40)), sleeve('cotton_jersey', (44, 40, 52), 152, .5), trousers((70, 66, 58), 153), extra=helmet((206, 104, 28), (28, 28, 30)))
