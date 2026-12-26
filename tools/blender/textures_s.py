from streetlib import *
BR = (132, 100, 62)
# --- shot I terraces: three storeys, pale stone ground floor. Two 4.4 m houses a sheet
def houses3(name, seed, doors, lits):
    s = Wall(8.8, 7.3, 110, stock(968, 803, 110, (134, 102, 66), seed)); r = np.random.default_rng(seed); st = ph('concrete_wall_007', 968, 259, (196, 172, 140), .5, .4); s.fill(0, 0, 8.8, 2.35, st); s.fill(0, 2.35, 8.8, 2.5, (176, 154, 126)); s.im[s.Z(2.35):s.Z(2.29)] *= .55
    for h in (0, 1):
        o = h * 4.4
        for i, (x, z0, z1) in enumerate(((.62, 5.15, 6.5), (2.5, 5.15, 6.5), (.62, 2.95, 4.4), (2.5, 2.95, 4.4))):
            k = h * 4 + i; s.fill(o + x - .12, z1 + .02, o + x + 1.12, z1 + .26, ph('brick_wall_09', 60, 14, (156, 86, 52), 1, .5)); s.sash(o + x, z0, z1, 1.0, seed * 10 + k, lit=YEL[k % 4] if k in lits else None)
        s.sash(o + .6, .85, 1.95, 1.15, seed * 10 + 20 + h, lit=YEL[h] if 8 + h in lits else None, panes=(4, 2)); s.door(o + 2.75, .92, 2.08, doors[h], h); s.pipe(o + 4.3, 0, 7.25)
    s.soot(seed, .4); s.save(name, (704, 584))
houses3('lit_terr3_a', 1, ((104, 30, 26), (28, 98, 104)), (1, 4, 5, 8))
# --- terr3 b
from streetlib import *
exec(open(HERE + '/textures_s.py', encoding='utf8').read().split('# --- ')[1].split('\n', 1)[1].rsplit('houses3(', 1)[0]); houses3('lit_terr3_b', 2, ((206, 146, 34), (40, 52, 84)), (0, 3, 6, 9))
# --- terr3 c
exec(open(HERE + '/textures_s.py', encoding='utf8').read().split('# --- ')[1].split('\n', 1)[1].rsplit('houses3(', 1)[0]); houses3('lit_terr3_c', 3, ((46, 74, 50), (90, 40, 60)), (2, 4, 7, 8))
# --- shot J terraces: two storeys, white lintels; the bay window is modelled. Two 4.6 m houses a sheet
def houses2(name, seed, doors, lits):
    s = Wall(9.2, 5.6, 110, stock(1012, 616, 110, (126, 92, 58), seed + 20)); W_ = (188, 178, 160)
    for h in (0, 1):
        o = h * 4.6
        for i, x in enumerate((.75, 2.95)): k = h * 2 + i; s.sash(o + x, 3.3, 4.8, .95, seed * 10 + k, lit=YEL[k % 4] if k in lits else None, panes=(2, 1), lintel=W_, sill=W_)
        s.sash(o + .75, .8, 2.3, 1.4, seed * 7 + h, lit=YEL[2] if 4 + h in lits else None, panes=(2, 1), lintel=W_, sill=W_); s.door(o + 3.0, .9, 2.35, doors[h], h, fan=(214, 160, 70) if 4 + h in lits else None); s.fill(o + 2.8, 2.45, o + 4.1, 2.68, W_); s.pipe(o + 4.5, 0, 5.6)
    s.fill(0, 2.78, 9.2, 2.88, (150, 120, 88)); s.soot(seed, .4); s.save(name, (736, 448))
houses2('lit_terr2_a', 1, ((34, 62, 104), (130, 30, 34)), (0, 3, 4))
# --- terr2 b
from streetlib import *
exec(open(HERE + '/textures_s.py', encoding='utf8').read().split('# --- shot J terraces')[1].split('\n', 1)[1].rsplit("houses2('lit_terr2_a", 1)[0]); houses2('lit_terr2_b', 4, ((44, 80, 58), (60, 58, 66)), (1, 2, 5))
# --- terr2 c
exec(open(HERE + '/textures_s.py', encoding='utf8').read().split('# --- shot J terraces')[1].split('\n', 1)[1].rsplit("houses2('lit_terr2_a", 1)[0]); houses2('lit_terr2_c', 6, ((150, 116, 60), (36, 36, 42)), (0, 2, 4))
# --- bay window sheet: three lights, lit and unlit; coping, stone
s = Wall(6, 3, 150, ph('concrete_wall_007', 900, 450, (186, 174, 152), .6, .3))
for i, l in enumerate((YEL[2], None)):
    for j, (x, w) in enumerate(((.12, .62), (.86, 1.2), (2.18, .62))): s.sash(i * 3 + x, .75, 2.35, w, i * 5 + j, lit=l, panes=(1, 1) if j != 1 else (2, 1), sill=None)
    s.im[s.Z(.62):s.Z(.55)] *= .6
s.soot(3, .3); s.save('lit_bay', (512, 256))
# --- plain stock brick (tiles 4 m), soot-dark party wall, viaduct brick
finish(tile(stock(1024, 1024, 256, (128, 96, 62), 31, blot=.3)), 'stock', 512)
# --- viaduct face: two 9 m arches with brick rings, blocked with dark timber or graffiti, stone string course. 18 x 10.7 m
s = Wall(18, 10.7, 72, stock(1296, 770, 72, (112, 70, 52), 41, src='brick_wall_09'))
yy, xx = np.mgrid[:s.h, :s.w]; X_, Z_ = xx / 72, 10.7 - yy / 72
for i, tag in enumerate(('SKEG', 'RUBLE')):
    cx = 4.5 + 9 * i; rad = 3.3; inside = lambda R_: ((np.hypot(X_ - cx, Z_ - 4.0) < R_) & (Z_ >= 4.0)) | ((np.abs(X_ - cx) < R_) & (Z_ < 4.0)); ring = inside(rad + .55) & ~inside(rad); q = ph('brick_wall_09', s.w, s.h, (134, 76, 54), 1.2, .5, .9); s.im[ring] = (q * (.8 + .35 * (np.floor(np.arctan2(Z_ - 4, X_ - cx) * 14) % 2))[..., None])[ring]
    v = Wall(18, 10.7, 72, ph('weathered_planks', s.w, s.h, (44, 34, 36), 1.2, .3, .9)); throwup(v, cx, 2.7, tag, 2.6, (128, 126, 140) if i else (150, 142, 150), (24, 22, 34), (70, 74, 120) if i else (120, 60, 70), seed=i); v.im *= np.clip(.55 + (4 - Z_) * .09, .35, .9)[..., None]; m = inside(rad); s.im[m] = v.im[m]; e = inside(rad) & ~inside(rad - .16); s.im[e] *= .45
s.fill(0, 9.0, 18, 9.3, ph('concrete_wall_007', 600, 12, (138, 108, 88), .8, .3)); s.im[s.Z(9.0):s.Z(8.9)] *= .5; s.fill(0, 10.45, 18, 10.7, ph('concrete_wall_007', 600, 12, (146, 116, 96), .8, .3))
s.soot(9, .5, .1); s.im = grime(s.im, 5, .45, 150); s.save('lit_viaduct', (1024, 608))
# --- slates, flat felt roof, stone coping, pots and lead (one small atlas)
q = tint(crop(photo('roof_slates_03'), 0, .1, .75, .75, 1024, 1024), (72, 58, 62), 1.5, .3); q = over(q, (.30, .27, .30), smooth(noise(1024, 1024, 160, 3, 5), .55, .8) * .35); finish(q.astype(np.float32), 'slates', 512)
# --- felt
q = ph('asphalt_04', 1024, 1024, (90, 80, 86), 1.1, .3); q = over(q, (.26, .20, .20), smooth(noise(1024, 1024, 260, 5, 5), .5, .75) * .55); q = over(q, (.50, .42, .38), smooth(noise(1024, 1024, 200, 8, 5), .62, .8) * .35); p, d = D(q); [d.line((0, y, 1024, y + 6), fill=(48, 40, 40), width=5) for y in (170, 512, 850)]; finish(arr(p), 'felt', 512)
# --- roof bits: coping 0-128, pot 128-384, lead/aerial metal 384-512
c = np.zeros((512, 512, 3), np.float32) + .1; c[:128] = ph('concrete_wall_007', 512, 128, (150, 134, 120), 1.4, .4); q = ph('clay_roof_tiles', 512, 256, (170, 84, 46), .5, .7, .12); q *= np.linspace(1.15, .7, 256)[:, None, None]; q[14:30] *= .7; q[200:230] *= .75; c[128:384] = grime(q, 5, .5, 60); c[384:448] = ph('metal_plate', 512, 64, (34, 32, 38), .4, .1); c[448:] = ph('weathered_planks', 512, 64, (140, 92, 54), 1.2, .5); finish(c, 'roofbits', 256)
# --- brick chimney with a tag of my own
s = Wall(2.2, 2.4, 200, stock(440, 480, 200, (140, 104, 62), 51, src='brick_wall_07')); scrawl(s, 1.1, 1.2, 'BOSH', .62, (206, 200, 196), 'segoepr.ttf', .75); scrawl(s, 1.15, .72, 'e.16 crew', .20, (206, 200, 196), 'segoepr.ttf', .6); s.soot(4, .35); s.save('lit_chimtag', 256)
# --- timber fence
q = ph('weathered_planks', 1024, 512, (150, 98, 58), 1.5, .5, .9); p, d = D(q); [d.line((x, 0, x, 512), fill=(50, 32, 22), width=5) for x in range(0, 1024, 41)]; q = arr(p); q[:14] *= 1.3; q[430:] *= .75; finish(q, 'fence', (512, 256))
# --- pavement slabs (tiles 2.7 m), road, painted lines, kerb
q = ph('concrete_pavement_02', 1024, 1024, (150, 128, 120), 1.25, .5, 1.0) if 0 else tint(crop(photo('concrete_pavement_02'), 0, 0, .667, .667, 1024, 1024), (150, 128, 120), 1.5, .5); p, d = D(q); r = np.random.default_rng(4)
for i in range(4):
    for j in range(4): k = r.uniform(.84, 1.14); q[i * 256:i * 256 + 256, j * 256:j * 256 + 256] *= k
p, d = D(np.clip(q, 0, 1)); [d.line((0, y, 1024, y), fill=(74, 60, 58), width=7) for y in range(0, 1025, 256)]; [[d.line((x + (128 if j % 2 else 0), j * 256, x + (128 if j % 2 else 0), j * 256 + 256), fill=(74, 60, 58), width=7) for x in range(0, 1025, 256)] for j in range(4)]
q = grime(arr(p), 7, .35, 200); [cv2.circle(q, tuple(int(v) for v in r.integers(0, 1024, 2)), int(r.integers(3, 8)), (.2, .17, .17), -1) for _ in range(40)]; finish(q, 'slabs_hs', 512)
# --- road hs
q = ph('asphalt_02', 1024, 1024, (88, 77, 77), .7, .3); q = over(q, (.26, .22, .23), smooth(noise(1024, 1024, 300, 5, 5), .5, .78) * .5); q = over(q, (.50, .45, .47), smooth(noise(1024, 1024, 260, 9, 5), .6, .8) * .4); m = (np.abs(np.arange(1024) - 512) / 512.); finish(np.roll(q, 0, 1).astype(np.float32), 'road_hs', 512)
# --- line paint: yellow, white, kerb, drain, manhole
c = np.zeros((512, 512, 3), np.float32); w_ = lambda seed: smooth(noise(128, 512, 26, seed, 4), .30, .46)[..., None]; a = ph('asphalt_02', 512, 128, (100, 92, 96), 1, .3); c[:128] = a * (1 - w_(1)) + ph('Paper001', 512, 128, (176, 140, 66), 1, .5) * w_(1); c[128:256] = a * (1 - w_(2)) + ph('Paper001', 512, 128, (206, 200, 196), 1, .2) * w_(2)
q = ph('concrete_wall_007', 512, 128, (140, 124, 118), 1.3, .3); q[:, ::170] *= .45; q[:, 1::170] *= .5; c[256:384] = q; q = ph('metal_plate', 128, 128, (54, 50, 54), 1.2, .1); q[::16] *= .3; q[1::16] *= .3; q[2::16] *= .4; c[384:, :128] = q; q = ph('metal_plate', 128, 128, (70, 62, 64), 1.3, .1); p, d = D(q); d.rectangle((0, 0, 127, 127), outline=(30, 28, 30), width=8); d.line((64, 0, 64, 128), fill=(30, 28, 30), width=5); c[384:, 128:256] = arr(p); finish(c, 'paint_hs', 512)
# --- shot K: record shop 6.7 m x 7.8 m, one sheet with its upper wall and the piece of graffiti
s = Wall(6.7, 7.8, 150, stock(1005, 1170, 150, (134, 98, 62), 61, 1.35, 'brick_wall_07')); s.sash(3.8, 3.98, 6.5, 1.02, 3, panes=(3, 2)); s.sash(5.4, 3.98, 6.5, 1.02, 5, panes=(3, 2))
for x in (3.8, 5.4): s.fill(x - .15, 6.52, x + 1.17, 6.86, ph('brick_wall_09', 90, 24, (160, 98, 60), 1.1, .5))
throwup(s, 1.98, 4.95, 'OFK', 1.62, (196, 192, 204), (28, 28, 38), (70, 110, 190), seed=3); scrawl(s, 1.2, 4.0, 'o8', .55, (190, 88, 44), 'segoesc.ttf', .5)
f = frontage(6.7, (34, 32, 36), (30, 29, 33), 7, posters, door=5.45, warm=(214, 172, 100), sign=(24, 23, 27), text='NEEDLE DROP', tcol=(226, 222, 214), font='GILSANUB.TTF' if os.path.exists(FONTS + 'GILSANUB.TTF') else 'impact.ttf', size=.36, sub='NEW  &  USED  RECORDS'); s.fill(0, 0, 6.7, 3.4, f.im); s.em[s.box(0, 0, 6.7, 3.4)] = f.em[:s.h - s.Z(3.4), :s.w] if f.em.shape == s.em[s.box(0, 0, 6.7, 3.4)].shape else cv2.resize(f.em, s.em[s.box(0, 0, 6.7, 3.4)].shape[::-1]); s.em = (s.em > .5) * 1.; s.fill(.28, .5, .72, 2.2, posters(66, 255, np.random.default_rng(9)) * .8)
s.pipe(.02, 0, 7.8, .12); s.soot(5, .3); s.save('lit_records', (768, 894))
# --- shot K: the pub, 8.4 m x 7.4 m
s = Wall(8.4, 7.4, 130, stock(1092, 962, 130, (128, 92, 58), 71, 1.3, 'brick_wall_07')); [s.sash(x, 4.0, 5.95, .95, i, panes=(2, 2)) for i, x in enumerate((1.5, 4.0, 6.2))]; [s.fill(x - .12, 5.97, x + 1.07, 6.2, ph('brick_wall_09', 80, 20, (160, 96, 60), 1, .5)) for x in (1.5, 4.0, 6.2)]
def bar(w, h, r):
    q = np.ones((h, w, 3), np.float32) * (.80, .52, .20); p, d = D(q); [d.ellipse((x, h * .1, x + 26, h * .1 + 26), fill=(255, 226, 150)) for x in range(20, w, 90)]; [d.rectangle((x, h * .55 - r.integers(10, 40), x + 14, h * .7), fill=(90, 50, 26)) for x in range(6, w, 24)]; [d.ellipse((x, h * .48, x + 34, h * .48 + 40), fill=(70, 38, 26)) for x in r.integers(0, w, 5)]; d.rectangle((0, h * .72, w, h), fill=(96, 42, 24)); return arr(p)
f = frontage(8.4, (64, 19, 22), (76, 22, 25), 11, bar, door=4.6, warm=(220, 150, 64), sign=(66, 18, 21), text='The Dray Horse', tcol=(220, 180, 96), font='georgiab.ttf', size=.40, bars=4, ppm=130); s.fill(0, 0, 8.4, 3.4, f.im); r_ = s.box(0, 0, 8.4, 3.4); s.em[r_] = (cv2.resize(f.em, s.em[r_].shape[::-1]) > .5); s.soot(6, .3); s.save('lit_pub', (768, 676))
# --- shot K: shuttered passage with graffiti, 3.9 m x 7.0
s = Wall(3.9, 7.0, 130, stock(507, 910, 130, (138, 98, 62), 81, 1.3, 'brick_wall_07')); s.sash(1.5, 3.9, 5.9, .95, 4, panes=(2, 2)); s.fill(.3, 0, 3.6, 2.9, ph('painted_metal_shutter' if 0 else 'worn_shutter', 400, 360, (108, 84, 84), 1.2, .3)); throwup(s, 2.0, 1.75, 'DOZR', 1.9, (178, 60, 52), (216, 206, 204), (90, 30, 40), seed=8); throwup(s, 2.0, .7, 'elk', .7, (200, 198, 204), (30, 28, 36), (120, 120, 140), seed=4); s.fill(0, 2.95, 3.9, 3.35, (70, 40, 40)); s.soot(7, .3); s.save('lit_passage', (400, 718))
# --- high street uppers: 7.5 x 4.6 m of brick with sashes, four kinds
for i, (rgb, src, n, lit_) in enumerate((((140, 104, 64), 'brick_wall_07', 3, (1,)), ((112, 72, 52), 'brick_wall_09', 2, ()), ((150, 118, 76), 'brick_wall_11', 3, (0, 2)), ((126, 88, 56), 'brick_wall_11', 4, (2,)))):
    s = Wall(7.5, 4.6, 110, stock(825, 506, 110, rgb, 90 + i, 1.3, src))
    for j in range(n): x = 7.5 / n * (j + .5) - .5; s.sash(x, .6, 2.75, 1.0, i * 10 + j, lit=(236, 206, 140) if j in lit_ else None, panes=((2, 2), (2, 1), (1, 1), (3, 2))[i]); s.fill(x - .12, 2.77, x + 1.12, 3.02, ph('concrete_wall_007', 64, 16, (150, 130, 104), .8, .3) if i % 2 else ph('brick_wall_09', 64, 16, (156, 90, 58), 1, .5))
    s.fill(0, 4.15, 7.5, 4.32, (120, 100, 80)); s.fill(0, 4.5, 7.5, 4.6, (140, 122, 102)); s.im[s.Z(4.15):s.Z(4.05)] *= .55; s.pipe(7.36, 0, 4.6); s.soot(20 + i, .4); s.save(f'lit_upper_{"abcd"[i]}', (640, 392))
# --- shopfronts for the rest of the street, 7.5 x 3.4 m
S_ = [('books', (32, 58, 104), (28, 48, 88), 'Dog-Ear Books', (224, 220, 206), 'georgiab.ttf', .46, 'second-hand & rare', posters, 6.2), ('saffron', (150, 58, 28), (126, 46, 24), 'SAFFRON CORNER', (240, 214, 120), 'arialbd.ttf', .42, 'spices · rice · pickles', sacks, 6.2), ('cafe', (52, 78, 60), (44, 64, 50), "Maureen's Cafe", (230, 220, 190), 'segoesc.ttf', .44, 'breakfast all day', None, .4)]
for i, (n, st, fr, t, tc, fo, sz, sub, fn, dr) in enumerate(S_): f = frontage(7.5, st, fr, 30 + i, fn, door=dr, text=t, tcol=tc, font=fo, size=sz, sub=sub, ppm=130); f.save('lit_sf_' + n, (640, 290))
# --- more shopfronts
S_ = [('cash', (30, 60, 130), (36, 72, 160), 'QUIDS IN', (240, 236, 220), 'impact.ttf', .5, 'cash & carry', boxes, 6.2), ('cabs', (120, 100, 30), (60, 56, 50), 'NIGHTJAR CARS', (240, 200, 60), 'arialbd.ttf', .42, 'minicabs · 24 hrs', None, .4), ('tailor', (70, 40, 70), (56, 32, 56), 'Stitch in Time', (224, 208, 214), 'georgiab.ttf', .42, 'alterations while you wait', rail, 6.2)]
for i, (n, st, fr, t, tc, fo, sz, sub, fn, dr) in enumerate(S_): f = frontage(7.5, st, fr, 40 + i, fn, door=dr, text=t, tcol=tc, font=fo, size=sz, sub=sub, ppm=130, dim=.85); f.save('lit_sf_' + n, (640, 290))
# --- shuttered shopfronts
for i, (rgb, tag, t) in enumerate((((96, 92, 96), 'WONKY', 'CARPET WORLD'), ((70, 80, 90), 'plumb', 'to let · call Barry'))):
    s = Wall(7.5, 3.4, 130, ph('Paper001', 975, 442, (74, 66, 66), 1, .3)); s.fill(.3, .05, 7.2, 2.6, ph('worn_shutter', 900, 330, rgb, 1.3, .3, .9)); throwup(s, 3.7, 1.3, tag, 1.2, (150, 150, 158) if i else (90, 110, 150), (22, 20, 26), (90, 40, 60), seed=20 + i); s.text(3.75, 2.95, t, 'arialbd.ttf', .36, (180, 172, 160)); s.im = grime(s.im, i + 3, .5); s.save(f'lit_sf_shut{i}', (640, 290))
# --- shot M: club frontage and shutter, 13.4 m x 9.2 m of dark brick. x runs left to right as you face it
s = Wall(13.4, 9.2, 100, stock(1340, 920, 100, (150, 104, 58), 111, 1.3, 'brick_wall_07'))
for i, x in enumerate((1.5, 4.2, 7.25, 9.9)): s.sash(x - (.35 if i == 1 else 0), 4.6, 6.2, 1.35 if i == 1 else 1.0, i, lit=(236, 206, 150), panes=(1, 1), frame=(70, 56, 52), sill=(80, 64, 56), sw=.07); s.sash(x, 7.2, 8.7, 1.0, i + 9, lit=(236, 206, 150) if i == 1 else None, panes=(1, 1), frame=(70, 56, 52), sill=(80, 64, 56), sw=.07)
s.fill(0, 0, 13.4, 3.42, ph('Paper001', 1340, 342, (92, 60, 58), 1.2, .4)); s.fill(0, 3.42, 13.4, 3.8, ph('concrete_wall_007', 1340, 38, (110, 78, 66), 1, .3)); s.im[s.Z(3.42):s.Z(3.34)] *= .5
q = Wall(5.2, 2.85, 110, ph('worn_shutter', 572, 313, (136, 122, 130), 1.4, .3, .9)); throwup(q, 2.6, 1.35, 'MOTH', 1.55, (150, 142, 148), (20, 18, 22), (84, 72, 84), seed=31); s.fill(7.75, .03, 12.95, 2.85, q.im); s.fill(7.75, 2.85, 12.95, 3.3, ph('metal_plate', 520, 45, (92, 84, 96), .5, .1)); s.im = grime(s.im, 8, .4, 140); s.soot(8, .3); s.save('lit_club', (1024, 703))
# --- shot M: club awning, red strip, kebab shop
s = Wall(3.3, 1.05, 200, ph('Paper001', 660, 210, (22, 19, 22), .8, .2)); s.text(1.65, .68, 'BASEMENT', 'bahnschrift.ttf', .40, (236, 74, 62), glow=True); s.text(1.65, .27, 'N I N E', 'bahnschrift.ttf', .30, (236, 74, 62), glow=True); s.save('lit_awning', (512, 160))
# --- red strip
q = np.ones((16, 64, 3), np.float32) * (1, .42, .38); q[3:13] = (1, .80, .76); finish(q, 'glow_redstrip', (32, 8), 8)
# --- kebab
def spit(w, h, r):
    q = np.ones((h, w, 3), np.float32) * (.86, .80, .55); p, d = D(q); d.rectangle((0, 0, w, h * .2), fill=(250, 244, 210)); d.rectangle((0, h * .62, w, h), fill=(150, 150, 140)); [d.polygon([(x, h * .22), (x + 60, h * .22), (x + 44, h * .6), (x + 16, h * .6)], fill=(150, 82, 40), outline=(90, 46, 24)) for x in (int(w * .25), int(w * .55))]; [d.rectangle((x, h * .26, x + 56, h * .5), fill=(210, 60, 40), outline=(250, 240, 200)) for x in range(int(w * .72), w - 40, 66)]; return arr(p)
f = frontage(5.4, (150, 144, 130), (92, 76, 70), 51, spit, door=.35, warm=(236, 220, 160), sign=(236, 220, 176), text="BIG SAL'S", tcol=(170, 36, 26), font='arialbd.ttf', size=.42, sub=None, H=3.4); f.fill(.05, 2.5, 5.35, 3.38, ph('Paper001', 400, 66, (232, 212, 160), .5, .3), 1.); f.text(2.3, 3.08, "BIG SAL'S", 'arialbd.ttf', .44, (176, 34, 24)); f.text(2.3, 2.70, 'KEBABS & BURGERS', 'arialbd.ttf', .25, (176, 34, 24)); f.draw(lambda d: (d.polygon([(4.45 * 150, .12 * 150), (4.95 * 150, .12 * 150), (4.82 * 150, .72 * 150), (4.58 * 150, .72 * 150)], fill=(170, 84, 40)), d.line((4.7 * 150, .05 * 150, 4.7 * 150, .8 * 150), fill=(90, 50, 30), width=5))); f.save('lit_kebab', (640, 403))
# --- far city: lit office and housing faces, four strips in one sheet
c = Wall(10.24, 10.24, 100, np.zeros((1024, 1024, 3), np.float32)); r = np.random.default_rng(77)
for k, (rgb, nx, nz, p_) in enumerate((((44, 32, 44), 60, 24, .13), ((62, 42, 40), 42, 18, .17), ((40, 34, 54), 80, 40, .62), ((56, 42, 46), 48, 20, .10))):
    y0 = k * 256; c.im[y0:y0 + 256] = ph('concrete_wall_007', 1024, 256, rgb, .8, .3); cw, ch = 1024 / nx, 256 / nz
    for i in range(nx):
        for j in range(nz):
            a, b = int(i * cw + cw * .2), int(y0 + j * ch + ch * .25); e = (slice(b, int(b + ch * .5)), slice(a, int(a + cw * .6))); l = r.random() < p_; col = np.array([(244, 196, 104), (226, 212, 176), (240, 170, 70)][r.integers(0, 3)]) / 255 * r.uniform(.35, .85); c.im[e] = col if l else np.array(rgb) / 255 * .55; c.em[e] = 1. if l else 0.
c.save('lit_far', 1024)
# --- rear walls of terraces with small windows, 8.8 x 7.3 (dark, a few lit)
s = Wall(8.8, 7.3, 80, stock(704, 584, 80, (112, 82, 56), 131)); [s.sash(x, z, z + 1.2, .85, i, lit=YEL[i % 4] if i in (2, 7) else None, panes=(2, 1)) for i, (x, z) in enumerate(((.8, 5.2), (3.0, 4.4), (5.2, 5.2), (7.3, 4.4), (.8, 2.7), (3.0, 1.7), (5.2, 2.7), (7.3, 1.7)))]; [s.pipe(x, 0, 7.3) for x in (2.3, 6.7)]; s.soot(14, .5); s.save('lit_rear', (512, 425))
# --- rails and gantry wire, balustrade
al = np.zeros((128, 512), np.float32); al[:10] = 1; al[56:62] = 1; al[:, ::128] = 1; [al.__setitem__((slice(None), slice(x, x + 10)), 1) for x in range(0, 512, 128)]; finish(np.zeros((128, 512, 3), np.float32) + (.10, .09, .11), 'cut_gantry', (512, 128), 8, alpha=al)
# --- hanging basket, pub lantern
c = np.zeros((256, 512, 3), np.float32); p, d = D(c); d.polygon([(60, 40), (196, 40), (176, 200), (80, 200)], fill=(255, 190, 70)); d.polygon([(90, 60), (166, 60), (156, 180), (100, 180)], fill=(255, 226, 130)); [d.line(l, fill=(24, 20, 20), width=9) for l in ((60, 40, 80, 200), (196, 40, 176, 200), (128, 40, 128, 200), (56, 40, 200, 40), (76, 200, 180, 200))]; d.polygon([(48, 40), (128, 4), (208, 40)], fill=(24, 20, 20)); c = arr(p); c[:, 256:] = ph('leafy_grass', 256, 256, (62, 72, 34), 1.8, .8); r = np.random.default_rng(3); [cv2.circle(c, (int(r.integers(262, 506)), int(r.integers(10, 250))), 7, [(.75, .18, .16), (.8, .6, .7), (.85, .75, .3)][r.integers(0, 3)], -1) for _ in range(34)]; finish(c, 'glow_lantern', (256, 128))
# --- slab tower block face, 24 x 48 m: concrete bands, windows, a scatter lit
s = Wall(24, 48, 20, ph('concrete_wall_007', 480, 960, (112, 92, 92), 1.2, .3)); r = np.random.default_rng(12)
for f in range(17):
    z = 1.2 + f * 2.72; s.fill(0, z - .35, 24, z - .15, (84, 68, 70))
    for i in range(10):
        x = .7 + i * 2.32; l = r.random() < .11; col = [(250, 204, 110), (240, 226, 190), (246, 178, 84)][r.integers(0, 3)]; s.fill(x, z + .25, x + 1.75, z + 1.55, col if l else (40, 34, 46), 1. if l else 0.); a = s.X(x + .85); q = slice(s.Z(z + 1.55), s.Z(z + .25)); s.im[q, a:a + 2] = (.32, .28, .30); s.em[q, a:a + 2] = 0
s.fill(0, 47.2, 24, 48, (90, 74, 78)); s.soot(3, .4); s.save('lit_slab', (384, 768))
# --- red-painted club wall, basket flowers
q = ph('worn_mossy_plasterwall', 512, 512, (190, 64, 58), .8, .3); q = grime(q, 4, .35, 140); q[:, 300:] = ph('Paper001', 212, 512, (150, 60, 56), 1, .3); finish(q, 'clubred', 256)
# --- foliage hs
q = ph('leafy_grass', 256, 256, (64, 76, 36), 1.8, .8); r = np.random.default_rng(3); [cv2.circle(q, tuple(int(v) for v in r.integers(4, 250, 2)), 7, [(.75, .18, .16), (.8, .6, .7), (.85, .75, .3)][r.integers(0, 3)], -1) for _ in range(40)]; finish(q, 'foliage_hs', 128)
# --- concrete coping for the flat roof
q = grime(ph('concrete_wall_007', 512, 128, (118, 104, 98), .8, .35), 4, .2, 90); finish(q, 'coping_dark', (256, 64))
# --- boombox: speakers, tape deck, dial
q = np.ones((128, 256, 3), np.float32) * .16; p, d = D(q); [(d.ellipse((x, 34, x + 80, 114), fill=(30, 30, 34), outline=(150, 146, 140), width=4), d.ellipse((x + 26, 60, x + 54, 88), fill=(80, 78, 80))) for x in (8, 168)]; d.rectangle((100, 58, 156, 104), fill=(60, 58, 62), outline=(150, 146, 140)); d.rectangle((14, 10, 242, 28), fill=(170, 164, 150)); [d.rectangle((x, 112, x + 8, 122), fill=(190, 184, 176)) for x in range(98, 158, 12)]; finish(arr(p), 'boombox', (128, 64))
