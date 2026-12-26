"""Sheets for the railway stations and other places, made only from sheets that are already in tex/ (and the train in assets/vehicles), so it runs anywhere: python textures_places.py [name ...]
Every bay is drawn in metres: M(px) helpers below. In a lit_ sheet, alpha 0 marks the parts that shine by themselves."""
import sys, os, glob, json, struct, io, math
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from texlib import noise, smooth, over, mul, drips, finish, OUT, HERE, pil, arr
FD = next((d for d in ('/usr/share/fonts/truetype/', 'C:/Windows/Fonts/') if os.path.isdir(d))); LINUX = FD[0] == '/'
FN = dict(serif=('liberation/LiberationSerif-Bold.ttf', 'timesbd.ttf'), sans=('liberation/LiberationSans-Bold.ttf', 'arialbd.ttf'), it=('liberation/LiberationSerif-BoldItalic.ttf', 'timesbi.ttf'), mono=('liberation/LiberationMono-Bold.ttf', 'courbd.ttf'), cond=('dejavu/DejaVuSansCondensed-Bold.ttf', 'arialnb.ttf'), light=('crosextra/Carlito-Bold.ttf', 'calibrib.ttf'))
F = lambda k, s: ImageFont.truetype(FD + FN[k][0 if LINUX else 1] if os.path.exists(FD + FN[k][0 if LINUX else 1]) else FD + FN['sans'][0 if LINUX else 1], int(s))
S = 1024                                                   # drawn at twice the size, shrunk at the end
def src(n, w, h, tw=1., gain=1., tint=None, seed=0):       # a patch of an old sheet, repeated tw times across w
    im = cv2.imread(f'{HERE}/tex/{n}.png')[:, :, ::-1].astype(np.float32) / 255; k = max(1, int(round(w / tw))); im = cv2.resize(im, (k, k), interpolation=cv2.INTER_CUBIC); im = np.tile(im, (math.ceil(h / k) + 1, math.ceil(w / k) + 1, 1))[(seed * 37) % k:][:h, :w]
    if tint is not None: g = im.mean(2, keepdims=True); d = g + (im - g) * .35; im = np.array(tint, np.float32) / 255 * d / d.mean()
    return np.clip(im * gain, 0, 1)
def steel(w, h, tint): return src('wall_grey', w * 2, h * 2, w * 2.6, 1., tint)[:h, :w]          # painted metal, without the moss at the foot of that sheet
def D(im): p = pil(im); return p, ImageDraw.Draw(p)
def grime(im, seed, k=.4, cell=170): h, w = im.shape[:2]; n = noise(h, w, cell, seed); return drips(mul(im, smooth(n, .5, .72), k), seed + 1, 40, k * .8)
def shade(im, x0, y0, x1, y1, k): im[int(max(0, y0)):int(y1), int(max(0, x0)):int(x1)] *= k
def arch_mask(cx, r, spring, foot, w=S, h=S, seg=False):   # an opening with a round head: True inside
    y, x = np.mgrid[:h, :w]; return ((np.abs(x - cx) <= r) & (y >= spring) & (y <= foot)) | (((x - cx) ** 2 + (y - spring) ** 2 <= r * r) & (y < spring))
def window(im, al, m, cx, r, spring, foot, glow=(1, .80, .48), bars=6, rows=9, frame=(.16, .15, .15), seed=1, dim=1.):      # a tall iron window with light behind it
    h, w = im.shape[:2]; y, x = np.mgrid[:h, :w]; g = noise(h, w, 90, seed) * .55 + .55; g *= .55 + .5 * np.clip((y - (spring - r)) / (foot - spring + r), 0, 1); c = np.array(glow, np.float32) * (g * dim)[..., None]; pane = 2 * r / bars; ph = (foot - spring + r) / rows
    n = np.random.default_rng(seed).random((rows + 3, bars + 3)); k = n[np.clip(((y - spring + r) / ph).astype(int), 0, rows + 2), np.clip(((x - cx + r) / pane).astype(int), 0, bars + 2)]; c = np.where((k > .86)[..., None], np.array((.10, .12, .15)), c * (.82 + .3 * k)[..., None])
    b = (((x - cx + r) % pane) < 7) | (((y - spring + r) % ph) < 7) | (np.abs(y - spring) < 9) | (np.abs(np.hypot(x - cx, y - spring) - r * .55) < 5) & (y < spring); im[m] = c[m]; im[m & b] = frame; al[m & ~b & (k <= .86)] = 0
def front():                                               # 12 x 12 m: a bay of a Portland stone station front, one great arched window, cornice at the top
    P = S / 12; im = src('tb_stone', S, S, 1.6, 1.05, (196, 186, 164)); al = np.ones((S, S), np.float32); cx = S / 2
    for x0, x1 in ((0, 1.15), (10.85, 12)): im[:, int(x0 * P):int(x1 * P)] *= 1.12; shade(im, (x1 if x0 == 0 else x0 - .12) * P, 0, (x1 + .12 if x0 == 0 else x0) * P, S, .62)       # pilasters
    r = 3.3 * P; sp = 5.6 * P; ft = 10.6 * P; ring = arch_mask(cx, r + .62 * P, sp, ft); im[ring] = np.clip(im[ring] * 1.13, 0, 1); y, x = np.mgrid[:S, :S]; an = (np.arctan2(y - sp, x - cx) % (math.pi / 13)) < .02; im[ring & an & (y < sp)] *= .6; edge = ring & ~arch_mask(cx, r + .52 * P, sp, ft); im[edge] *= .7
    m = arch_mask(cx, r, sp, ft); window(im, al, m, cx, r, sp, ft, bars=7, rows=10, seed=5); e = arch_mask(cx, r, sp, ft) & ~arch_mask(cx, r - .12 * P, sp, ft); im[e] = .2; al[e] = 1
    p, d = D(im); w = P * .55; k = [(cx - w * .6, sp - r + 6), (cx + w * .6, sp - r + 6), (cx + w, sp - r - .95 * P), (cx - w, sp - r - .95 * P)]; d.polygon(k, fill=(206, 196, 172), outline=(110, 102, 88)); im = arr(p)
    for y0, y1, g in ((0, .38, 1.22), (.38, .5, .5), (.5, .95, 1.06), (.95, 1.04, .55), (10.6, 10.95, 1.18), (10.95, 11.05, .55)): im[int(y0 * P):int(y1 * P)] *= g
    for x in np.arange(.2, 12, .5): shade(im, x * P, .52 * P, (x + .24) * P, .9 * P, .72)       # dentils
    finish(grime(np.clip(im, 0, 1), 3, .2, 330), 'lit_stn_front', 512, 256, alpha=al)
def side():                                                # 12 x 12 m: stock brick, a blind arch and a half-round window high up
    P = S / 12; im = src('stock', S, S, 3, 1.); al = np.ones((S, S), np.float32); cx = S / 2; y, x = np.mgrid[:S, :S]; r = 4.2 * P; sp = 5.6 * P; a = arch_mask(cx, r, sp, 12 * P); im[a] *= .74; ring = arch_mask(cx, r + .5 * P, sp, 12 * P) & ~a; red = src('brick_alley', S, S, 3.4, 1.15); im[ring] = red[ring]; im[arch_mask(cx, r, sp, 12 * P) & ~arch_mask(cx - .1 * P, r - .15 * P, sp + .15 * P, 13 * P)] *= .55
    m = arch_mask(cx, 3.3 * P, sp, sp + 2); window(im, al, m, cx, 3.3 * P, sp, sp + 2, bars=9, rows=5, seed=9, dim=.8); im[int(sp + 2):int(sp + .3 * P), int(cx - 3.5 * P):int(cx + 3.5 * P)] = src('pier_stone', int(cx + 3.5 * P) - int(cx - 3.5 * P), int(sp + .3 * P) - int(sp + 2), 3)
    for x0 in (0, 11.25): im[:, int(x0 * P):int((x0 + .75) * P)] *= 1.14
    shade(im, .75 * P, 0, .87 * P, S, .6); st = src('pier_stone', S, S, 4)
    for y0, y1, g in ((0, .35, 1.15), (.35, .45, .45)): q = slice(int(y0 * P), int(y1 * P)); im[q] = st[q] * g if g > .5 else im[q] * g
    p, d = D(im); d.rectangle((9.3 * P, 1.2 * P, 9.48 * P, S), fill=(52, 50, 50)); [d.rectangle((9.24 * P, k * P, 9.54 * P, (k + .12) * P), fill=(40, 38, 38)) for k in (2, 5, 8, 11)]; im = arr(p)
    finish(grime(im, 8, .2, 330), 'lit_stn_side', 512, 256, alpha=al)
def glass():                                               # 6 x 6 m of old roof glazing: wired panes, some patched, soot along the bars
    r = np.random.default_rng(4); im = np.zeros((S, S, 3), np.float32); n, q = 8, 4; w, h = S // n, S // q
    for i in range(n):
        for j in range(q):
            k = r.random(); c = np.array((.40, .47, .48) if k < .80 else (.27, .30, .30) if k < .93 else (.50, .47, .38)) * r.uniform(.82, 1.12); im[j * h:(j + 1) * h, i * w:(i + 1) * w] = c
    im *= (.72 + .5 * noise(S, S, 130, 6))[..., None]; y, x = np.mgrid[:S, :S]; im[((x % 16) == 0) | ((y % 16) == 0)] *= .93; b = (x % w) < 11; im[b] = (.17, .17, .17); im[((x % w) > 11) & ((x % w) < 26)] *= .72; c = (y % h) < 9; im[c] = (.20, .19, .18); im[((y % h) > 9) & ((y % h) < 34)] *= .74
    finish(grime(np.clip(im, 0, 1), 12, .16, 300), 'stn_glass', 512, 128)
def floor():                                               # 4 x 4 m of pale terrazzo tiles, a century of heels
    r = np.random.default_rng(2); im = np.zeros((S, S, 3), np.float32); n = 8; w = S // n
    for i in range(n):
        for j in range(n): im[j * w:(j + 1) * w, i * w:(i + 1) * w] = np.array((.66, .62, .54)) * r.uniform(.9, 1.05) if i % 4 and j % 4 else np.array((.40, .37, .33)) * r.uniform(.9, 1.1)
    s = r.random((S // 4, S // 4)); s = cv2.resize(s.astype(np.float32), (S, S), interpolation=cv2.INTER_NEAREST); im *= (1 - .28 * (s > .93) + .16 * (s < .06))[..., None]; y, x = np.mgrid[:S, :S]; im[((x % w) < 3) | ((y % w) < 3)] *= .7; finish(np.clip(im * (.78 + .36 * noise(S, S, 260, 3))[..., None], 0, 1), 'stn_floor', 512, 128)
BITS = {}
def bits():                                                # a 4 x 4 board of station things, 256 px each: lit_stn_bits
    al = np.ones((S, S), np.float32); C = np.zeros((S, S, 3), np.float32); w = 256
    def put(i, im, a=None): x, y = i % 4 * w, i // 4 * w; C[y:y + w, x:x + w] = im if im.shape[0] == w else cv2.resize(im, (w, w), interpolation=cv2.INTER_AREA); al[y:y + w, x:x + w] = 1 if a is None else a
    def lit(im, t=.42): return (im.max(2) < t).astype(np.float32)
    # 0 clock
    p, d = D(np.zeros((w, w, 3), np.float32) + .10); d.ellipse((6, 6, 250, 250), fill=(236, 228, 196), outline=(40, 38, 36), width=10); [d.line((128 + 92 * math.sin(a), 128 - 92 * math.cos(a), 128 + 110 * math.sin(a), 128 - 110 * math.cos(a)), fill=(30, 28, 28), width=9 if k % 3 == 0 else 5) for k, a in enumerate(np.arange(12) * math.pi / 6)]; d.line((128, 128, 188, 98), fill=(20, 20, 20), width=11); d.line((128, 128, 116, 32), fill=(20, 20, 20), width=7); im = arr(p); put(0, im, lit(im, .5))
    # 1 ticket gate, front
    p, d = D(steel(w, w, (150, 152, 150))); d.rectangle((0, 0, 255, 26), fill=(40, 42, 46)); d.rectangle((30, 50, 226, 120), fill=(20, 24, 28)); d.polygon([(70, 85), (110, 60), (110, 76), (176, 76), (176, 94), (110, 94), (110, 110)], fill=(90, 240, 130)); d.ellipse((92, 140, 164, 212), fill=(232, 200, 40), outline=(60, 50, 20), width=6); d.rectangle((0, 232, 255, 255), fill=(44, 44, 46)); im = arr(p); a = np.ones((w, w)); a[60:112, 66:180] = lit(im)[60:112, 66:180]; put(1, im, a)
    # 2 the paddles of the gate
    p, d = D(np.zeros((w, w, 3), np.float32) + (.16, .30, .46)); d.rectangle((0, 0, 255, 20), fill=(150, 154, 156)); d.rectangle((120, 0, 136, 255), fill=(20, 24, 30)); d.text((62, 130), '×', font=F('sans', 120), fill=(220, 220, 214), anchor='mm'); d.text((194, 130), '×', font=F('sans', 120), fill=(220, 220, 214), anchor='mm'); put(2, grime(arr(p), 3, .3, 90))
    # 3 buffer stop: red beam with white chevrons
    im = np.zeros((w, w, 3), np.float32) + (.62, .09, .07); y, x = np.mgrid[:w, :w]; im[((x + np.abs(y - 128)) % 86) < 34] = (.86, .84, .78); im[(y < 14) | (y > 242)] = (.15, .13, .12); put(3, grime(im, 5, .5, 80))
    # 4 slatted bench wood   5 steel   6 dark iron   7 cream paint
    q = src('street_a', w, w, 1)[0:1] * 0 + 0; im = np.zeros((w, w, 3), np.float32) + (.42, .25, .13); im *= (.7 + .6 * noise(w, w, 30, 5, 3, (4, .5)))[..., None]; im[(np.arange(w) % 43) < 7] *= .25; put(4, np.clip(im, 0, 1)); put(5, steel(w, w, (150, 154, 156))); put(6, steel(w, w, (46, 48, 52))); put(7, grime(steel(w, w, (206, 196, 168)), 6, .4, 80))
    # 8 posters: four of them
    def poster(bg, T, k=128): p, d = D(src('wall_grey', k, k, 2, 1, bg)); [d.multiline_text((x, y), t, font=F(f, s), fill=c, anchor='mm', align='center', spacing=1) for t, x, y, f, s, c in T]; return arr(p)
    put(8, np.vstack([np.hstack([poster((190, 62, 40), [('SEASIDE', 64, 34, 'sans', 24, (244, 230, 190)), ('it is still\nthere', 64, 78, 'it', 24, (244, 230, 190)), ('£14 return', 64, 114, 'sans', 13, (250, 240, 210))]), poster((40, 78, 120), [('LOST\nPROPERTY', 64, 40, 'sans', 21, (236, 232, 214)), ('One trombone.\nNo questions.', 64, 92, 'it', 17, (240, 214, 120))])]), np.hstack([poster((226, 214, 178), [('STAND ON\nTHE RIGHT', 64, 42, 'sans', 20, (40, 60, 50)), ('or explain\nyourself', 64, 94, 'it', 20, (150, 40, 34))]), poster((52, 90, 66), [('PIES', 64, 44, 'serif', 48, (240, 220, 150)), ('Filling to be\nconfirmed', 64, 96, 'it', 17, (236, 232, 214))])])]))
    # 9 timetable case   10 ticket machine
    p, d = D(np.zeros((w, w, 3), np.float32) + (.10, .11, .12)); d.rectangle((14, 14, 242, 242), fill=(232, 226, 204)); d.rectangle((14, 14, 242, 44), fill=(34, 54, 92)); d.text((128, 29), 'DEPARTURES  (IN THEORY)', font=F('sans', 14), fill=(240, 236, 220), anchor='mm'); r = np.random.default_rng(1); [d.line((24 + c * 44, 56 + k * 9, 24 + c * 44 + r.integers(18, 38), 56 + k * 9), fill=(70, 70, 76), width=3) for c in range(5) for k in range(20)]; im = arr(p); a = np.ones((w, w)); a[14:242, 14:242] = 0; put(9, im * .8, a)
    p, d = D(steel(w, w, (40, 74, 120))); d.rectangle((0, 0, 255, 34), fill=(24, 40, 66)); d.text((128, 18), 'TICKETS', font=F('sans', 26), fill=(240, 236, 220), anchor='mm'); d.rectangle((34, 50, 222, 150), fill=(150, 196, 210)); [d.rectangle((44 + (k % 3) * 60, 60 + k // 3 * 44, 94 + (k % 3) * 60, 94 + k // 3 * 44), fill=(30, 60, 96)) for k in range(6)]; d.rectangle((40, 170, 110, 182), fill=(14, 14, 16)); d.rectangle((140, 168, 216, 216), fill=(20, 22, 26)); d.rectangle((60, 224, 196, 246), fill=(16, 16, 18)); im = arr(p); a = np.ones((w, w)); a[50:150, 34:222] = 0; put(10, im, a)
    # 11 flower stall: buckets   12 suitcase leather   13 yellow line and tactile strip along a platform edge   14 lamp glow   15 information point
    im = np.zeros((w, w, 3), np.float32) + (.14, .24, .15); im *= (.6 + .8 * noise(w, w, 20, 8))[..., None]; r = np.random.default_rng(7); p, d = D(np.clip(im, 0, 1)); [d.ellipse((x, y, x + s, y + s), fill=c) for x, y, s, c in ((r.integers(0, 246), r.integers(0, 170), r.integers(8, 20), [(214, 60, 70), (236, 190, 60), (230, 226, 214), (190, 90, 170), (230, 130, 60)][r.integers(0, 5)]) for _ in range(230))]; [d.polygon([(8 + k * 62, 176), (58 + k * 62, 176), (50 + k * 62, 254), (16 + k * 62, 254)], fill=(110, 116, 120), outline=(50, 54, 58)) for k in range(4)]; put(11, arr(p)); put(12, grime(src('canopy_under', w, w, 1, 1, (92, 52, 32)), 4, .5, 60))
    im = src('slabs_hs', w, w, 1.5, .9, (128, 124, 118)); im[0:44] = (.84, .82, .76); im[44:50] *= .5; y, x = np.mgrid[:w, :w]; t = (y >= 60) & (y < 150); im[t] = np.array((.70, .60, .30)) * (.82 + .35 * noise(w, w, 40, 2)[t])[:, None]; im[t & (((x % 26) - 13) ** 2 + (((y - 60) % 30) - 15) ** 2 < 42)] *= 1.25; im[166:186] = (.80, .64, .10); put(13, grime(np.clip(im, 0, 1), 9, .45, 70)); put(14, np.zeros((w, w, 3), np.float32) + (1, .90, .70), np.zeros((w, w)))
    p, d = D(np.zeros((w, w, 3), np.float32) + (.08, .16, .30)); d.ellipse((60, 30, 196, 166), fill=(236, 232, 214)); d.text((128, 98), 'i', font=F('serif', 120), fill=(24, 44, 84), anchor='mm'); d.text((128, 208), 'NO IDEA EITHER', font=F('sans', 24), fill=(240, 220, 120), anchor='mm'); im = arr(p); put(15, im, lit(im, .6)); finish(C, 'lit_stn_bits', 512, 256, alpha=al)
def board():                                               # 8 rows of amber dots: two departure boards, one over the other
    im = np.zeros((S, S, 3), np.float32) + .035; p, d = D(im); A, W_ = (255, 176, 40), (240, 236, 214)
    T = [('PLAT', 'TIME', 'TO', ''), ('1', '19:02', 'Kew Bridge', 'On time'), ('4', '19:05', 'Surbiton', 'Delayed'), ('7', '19:09', 'Portsmouth', 'Leaves'), ('9', '19:12', 'Exeter', 'Sighted'), ('12', '19:15', 'Hounslow', 'On time'), ('16', '19:20', 'Windsor', 'Maybe'), ('19', '19:24', 'Reading', 'On time')], [('PLAT', 'TIME', 'TO', ''), ('2', '19:31', 'Basingstoke', 'Cancelled'), ('5', '19:33', 'Twickenham', 'On time'), ('8', '19:36', 'Guildford', 'Ask again'), ('11', '19:40', 'Weymouth', 'Leaves'), ('14', '19:42', 'Epsom', 'On time'), ('17', '19:45', 'Chessington', 'Sulking'), ('20', '19:50', 'Southampton', 'On time')]
    for b in (0, 1):
        for i, r in enumerate(T[b]):
            y = b * 512 + 34 + i * 63; f = F('mono', 50 if i else 36); d.line((0, y + 31, S, y + 31), fill=(26, 26, 28), width=4)
            for x, t in zip((14, 128, 316, 730), r): d.text((x, y), t, font=f, fill=W_ if not i else (236, 90, 60) if t in ('Cancelled', 'Delayed') else A, anchor='lm')
        d.rectangle((0, b * 512, S - 1, b * 512 + 511), outline=(70, 72, 76), width=8)
    im = arr(p); finish(im, 'lit_stn_board', 512, 64, alpha=(im.max(2) < .30).astype(np.float32))
def shops():                                               # 2 x 2 concourse shop fronts, each 6 x 3.6 m
    C = np.zeros((S, S, 3), np.float32); al = np.ones((S, S), np.float32); w = 512; L = [('PASTY MASTER', 'hotter than advertised', (186, 120, 34), (250, 240, 210), (1, .78, .44), 5), ('PLATFORM SOUL', 'coffee  ·  regrets', (34, 46, 42), (232, 216, 170), (1, .84, .58), 6), ('READ & RUN', 'papers  books  mints', (150, 30, 34), (246, 238, 220), (.96, .95, .90), 7), ('THE DELAYED PINT', 'ales & apologies', (30, 52, 40), (214, 178, 90), (1, .66, .32), 8)]
    for i, (n, t, c, f, g, sd) in enumerate(L):
        r = np.random.default_rng(sd); im = np.zeros((w, w, 3), np.float32) + np.array(c) / 255 * .8; im *= (.75 + .4 * noise(w, w, 60, sd))[..., None]; a = np.ones((w, w), np.float32); y, x = np.mgrid[:w, :w]; m = (y > 112) & (y < 430) & (x > 24) & (x < 488); q = np.array(g) * (.35 + .5 * np.clip(1 - np.abs(y - 180) / 330, 0, 1))[..., None]; im[m] = q[m]
        p, d = D(np.clip(im, 0, 1))
        for k in range(4):                                  # shelves and what is on them
            yy = 214 + k * 50; d.rectangle((40, yy, 330, yy + 5), fill=(60, 44, 32)); X = 44
            while X < 322: b = int(r.integers(6, 20)); h = int(r.integers(14, 34)); d.rectangle((X, yy - h, X + b, yy - 1), fill=tuple(int(v) for v in np.array([(170, 60, 40), (214, 180, 90), (60, 90, 120), (220, 214, 196), (70, 110, 70), (120, 70, 50)][r.integers(0, 6)]) * r.uniform(.6, 1))); X += b + 3
        d.rectangle((340, 300, 476, 430), fill=(70, 50, 36)); d.rectangle((336, 292, 480, 302), fill=(150, 110, 70)); d.ellipse((388, 214, 424, 250), fill=(46, 34, 30)); d.rounded_rectangle((374, 246, 438, 300), 14, fill=(40, 52, 70)); [d.rectangle((60 + k * 110, 124, 140 + k * 110, 132), fill=(255, 250, 230)) for k in range(4)]
        for X in (24, 178, 332, 482): d.rectangle((X - 5, 112, X + 5, 430), fill=tuple(int(v * .5) for v in c))
        d.rectangle((0, 0, 511, 96), fill=c); d.rectangle((0, 92, 511, 112), fill=tuple(int(v * .45) for v in c)); s = 58
        while F('serif', s).getlength(n) > 470: s -= 2
        d.text((256, 40), n, font=F('serif', s), fill=f, anchor='mm'); d.text((256, 78), t, font=F('it', 22), fill=f, anchor='mm'); d.rectangle((0, 430, 511, 511), fill=tuple(int(v * .7) for v in c)); [d.rectangle((14 + k * 125, 444, 122 + k * 125, 500), outline=tuple(int(v * .45) for v in c), width=5) for k in range(4)]; im = arr(p); a[112:430, 24:488] = 0; dk = im.max(2) < .22; a[dk] = 1; X, Y = i % 2 * w, i // 2 * w; C[Y:Y + w, X:X + w] = grime(im, sd, .25, 90); al[Y:Y + w, X:X + w] = a
    finish(C, 'lit_stn_shop', 512, 256, alpha=al)
NAMES = ['WATERLOO', 'CHARING CROSS', 'CANNON STREET', 'FENCHURCH STREET', 'EUSTON', 'PADDINGTON', 'LIVERPOOL STREET', 'VICTORIA', 'MARYLEBONE', "KING'S CROSS", 'BLACKFRIARS', 'WAY OUT', 'TRAINS', 'UNDERGROUND', 'PLATFORMS', 'COACHES']
def names():                                               # 16 strips, 16 : 1, cream letters on dark blue: every name board
    im = np.zeros((S, S, 3), np.float32) + (.07, .11, .22); im *= (.8 + .35 * noise(S, S, 120, 3))[..., None]; al = np.ones((S, S), np.float32); p, d = D(im)
    for i, n in enumerate(NAMES): f = F('sans', 50); n = '  '.join(' '.join(w) for w in n.split()) if len(n) < 11 else n; d.text((S / 2, i * 64 + 32), n, font=f, fill=(246, 238, 214), anchor='mm'); d.rectangle((0, i * 64, S, i * 64 + 3), fill=(120, 110, 80)); d.rectangle((0, i * 64 + 60, S, i * 64 + 63), fill=(120, 110, 80))
    im = arr(p); finish(im, 'lit_stn_names', 512, 64, alpha=(im.mean(2) < .55).astype(np.float32))
def nums():                                                # platform numbers 1 to 32, white on blue
    im = np.zeros((S, S, 3), np.float32) + (.07, .13, .30); p, d = D(im)
    for i in range(32): x, y = i % 8 * 128, i // 8 * 256; d.text((x + 64, y + 128), str(i + 1), font=F('sans', 108), fill=(246, 240, 220), anchor='mm'); d.rectangle((x + 3, y + 3, x + 124, y + 252), outline=(214, 206, 180), width=5)
    im = arr(p); finish(im, 'lit_stn_nums', 512, 32, alpha=(im.mean(2) < .55).astype(np.float32))
def trains():                                              # the two trains that already run in the game, so that others can stand at the platforms
    f = HERE + '/../../assets/vehicles/vehicles.glb'; b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; T = {}
    for im in J['images']:
        if im.get('name', '').startswith('glow_train'): v = J['bufferViews'][im['bufferView']]; T[im['name']] = Image.open(io.BytesIO(B[v.get('byteOffset', 0):][:v['byteLength']])).convert('RGB')
    o = Image.new('RGB', (512, 512)); o.paste(T['glow_train'].resize((512, 192), Image.LANCZOS), (0, 0)); o.paste(T['glow_train_r'].resize((512, 192), Image.LANCZOS), (0, 192)); o.paste(T['glow_train_face'].resize((128, 128), Image.LANCZOS), (0, 384)); o.paste(T['glow_train_r_face'].resize((128, 128), Image.LANCZOS), (128, 384)); q = src('wall_grey', 256, 128, 2, 1, (52, 52, 56)); o.paste(pil(q), (256, 384))
    im = arr(o); a = np.where((im.min(2) > .5) & (im[..., 0] > .85), 0., 1.); o = o.quantize(200, dither=Image.Dither.NONE).convert('RGBA'); o.putalpha(Image.fromarray((a * 255).astype(np.uint8))); o.save(OUT + 'lit_stn_train.png'); print('lit_stn_train')
ALL = dict(lit_stn_front=front, lit_stn_side=side, stn_glass=glass, stn_floor=floor, lit_stn_bits=bits, lit_stn_board=board, lit_stn_shop=shops, lit_stn_names=names, lit_stn_train=trains, lit_stn_nums=nums)
if __name__ == '__main__': [f() for k, f in ALL.items() if len(sys.argv) < 2 or k in sys.argv[1:]]
