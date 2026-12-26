"""Signs and adverts for the Underground and London Bridge station, each drawn to the shape of the frame it goes in. Runs textures_ads.py first.
New sheets: tube_ads (8 posters, 4 x 2 cells of 256 x 480), tube_cards (8 carriage cards 512 x 128 on top, 4 big posters 512 x 256 under them), tube_map (the real lines), glow_loop (every lit sign).
python textures_signs.py   then build_tube.py and build_station.py"""
from textures_ads import *
import json, re
SEEN = (26, 28, 34); AMB = (250, 168, 48)
# ---- posters behind perspex, but not lit from behind: the platform's own light does it
def pane(a, seed):
    h, w = a.shape[:2]; r = np.random.default_rng(seed + 300); Y, X = np.mgrid[:h, :w].astype(np.float32); u, v = X / w, Y / h; a = a * (.90 + .16 * np.exp(-((v - .06) / .20) ** 2))[..., None]; gl = np.exp(-(((u + v * .55 - r.uniform(.4, 1.1)) / .05) ** 2)) * .09; a = a + gl[..., None]; m = np.zeros((h, w), np.float32)
    for _ in range(16): x, y = r.integers(0, w), r.integers(0, h); cv2.line(m, (int(x), int(y)), (int(x + r.integers(-30, 30)), int(y + r.integers(-18, 18))), float(r.uniform(.08, .28)), 1)
    a = over(a, (.80, .82, .82), m); a = over(a, (.06, .05, .04), smooth(noise(h, w, 60, seed + 7, 5), .62, .97) * .38); return np.clip(a, 0, 1).astype(np.float32)
sheet = Image.new('RGB', (1024, 1024), (30, 30, 32)); KP = ('rain', 'tea', 'suits', 'pigeon', 'fizz', 'phone', 'chicken', 'beach')
for i, k in enumerate(KP): a = pane(paper(D_[k], 220 + i * 3, .8, None, False), i); sheet.paste(pal(cv2.resize(a, (256, 480), interpolation=cv2.INTER_AREA)), (i % 4 * 256, i // 4 * 480))
sheet.save(OUT + 'tube_ads.png')
# ---- cards over the seats, 4:1, each composed for that shape
C_ = lambda n, **k: pic(n, 1024, 256, **k); L_ = lambda a, c=(0, 0, 0), k=.85, w=.62: shade(a, 'l', k, w, c); R_ = lambda a, c=(0, 0, 0), k=.85, w=.62: shade(a, 'r', k, w, c)
half = lambda n, side, **k: np.concatenate([C_(n, **k)[:, 0:0], C_(n, **k)], 1)
K_ = [
    type_(R_(C_('tea_t'), (.05, .13, .10)), [("MUSTN'T GRUMBLE", .70, .36, 'ROCKEB.TTF', .30, W_), ('Nightingale Teas. It won\'t fix it.', .70, .72, 'georgiai.ttf', .19, CR)]),
    type_(L_(C_('fizz', cx=.75, zoom=1.), (.30, 0, 0)), [('FIZZ', .19, .47, 'BAUHS93.TTF', .72, W_), ("it's mostly sugar", .19, .85, 'BRLNSB.TTF', .15, (255, 214, 120))]),
    type_(R_(C_('sofa_t'), (.10, .03, .01)), [('SOUTHBANK SOFAS', .73, .36, 'ROCKEB.TTF', .27, (250, 206, 110)), ('Standing? You need one.', .73, .72, 'arialbd.ttf', .19, W_)]),
    type_(L_(C_('chicken', cx=.7, cy=.5), (.16, .01, 0)), [('mild.', .16, .40, 'BRLNSB.TTF', .60, (255, 226, 120)), ('peri peri for the nervous', .18, .80, 'BRLNSB.TTF', .16, W_)]),
    type_(L_(C_('suits_w', cy=.28), (.02, .02, .03)), [('DREARY & SON', .22, .30, 'georgiab.ttf', .25, W_), ('Suits for meetings', .22, .60, 'bahnschrift.ttf', .19, CR), ('you could have skipped', .22, .80, 'bahnschrift.ttf', .19, CR)]),
    type_(R_(C_('beach', cx=.66, cy=.60, zoom=1.3), (.05, .22, .42), .6), [('SOMEWHERE WARMER', .69, .34, 'ariblk.ttf', .23, W_), ('from £19*   *to Luton', .69, .70, 'BRLNSB.TTF', .22, (255, 222, 90))]),
    type_(R_(C_('bed', cy=.55, con=1.25, lift=.05), (.02, .03, .10)), [('Missed your stop?', .70, .32, 'georgiab.ttf', .24, W_), ('NOD mattresses', .70, .70, 'ariblk.ttf', .25, (250, 196, 96))]),
    type_(shade(np.clip(C_('phone', cx=.4) * 1.02, 0, 1), 'r', .15, .5, (.4, .2, 0)), [('BRB', .73, .36, 'ariblk.ttf', .52, (44, 18, 6)), ('no signal down here. Sorry.', .73, .80, 'arialbd.ttf', .15, (44, 18, 6))])]
sheet = Image.new('RGB', (1024, 1024))
for i, a in enumerate(K_): a = paper(a, 140 + i * 5, .62, None, False); a[:5] *= .5; a[-5:] *= .45; a[:, :5] *= .5; a[:, -5:] *= .5; sheet.paste(pal(cv2.resize(a, (512, 128), interpolation=cv2.INTER_AREA)), (i % 2 * 512, i // 2 * 128))
for i, k in enumerate(('sofa', 'beach', 'queue', 'chicken')): a = torn(paper(E_[k], 160 + i * 5, .95, J6, False), 190 + i * 7, 2); sheet.paste(pal(cv2.resize(a, (512, 256), interpolation=cv2.INTER_AREA)), (i % 2 * 512, 512 + i // 2 * 256))
sheet.save(OUT + 'tube_cards.png'); print('tube_ads, tube_cards', [os.path.getsize(OUT + n + '.png') // 1024 for n in ('tube_ads', 'tube_cards')], 'KB')
# ---- the yellow reader on the gates, clean of rust
g_ = Image.new('RGB', (174, 180), (20, 22, 26)); d = ImageDraw.Draw(g_); d.ellipse((14, 14, 160, 160), fill=(228, 184, 44)); d.ellipse((26, 26, 148, 148), outline=(30, 28, 24), width=5); d.text((87, 87), 'TAP', font=F('ariblk.ttf', 44), fill=(24, 24, 26), anchor='mm'); g_ = drips(mul(arr(g_), smooth(noise(180, 174, 40, 4, 4), .4, .9), .4), 6, 8, .3)
into('tube_bits', {(256 + 14, 60, 87, 90): g_})
# a real ticket machine, photographed at Stroud (public domain), pulled square; the operator's panel and the maker's name are ours
import textures_fuelphoto as FP
def tickets():
    a = FP.warp('stroud', [(112 / 768, 20 / 1024), (688 / 768, 28 / 1024), (648 / 768, 1000 / 1024), (132 / 768, 1006 / 1024)], 512, 1024); m = pil(a); d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = 38, 208, 490, 348; d.rectangle((x0, y0, x1, y1), fill=(22, 74, 132)); d.text((x0 + 16, y0 + 48), 'Tickets', font=F('GILB____.TTF', 64), fill=(244, 242, 232), anchor='lm'); d.text((x0 + 18, y0 + 104), 'and regrets', font=F('GILI____.TTF', 38), fill=(244, 242, 232), anchor='lm')
    for k, t in enumerate(('cash, if it fancies', 'card, second go', 'no change given')): d.ellipse((x0 + 244, y0 + 20 + k * 40, x0 + 262, y0 + 38 + k * 40), fill=(236, 178, 30)); d.text((x0 + 270, y0 + 29 + k * 40), t, font=F('GIL_____.TTF', 23), fill=(244, 242, 232), anchor='lm')
    p0, p1 = (430, 794), (498, 814); col = tuple(int(v * 255) for v in np.median(arr(m)[p0[1] - 30:p0[1] - 10, p0[0]:p1[0]].reshape(-1, 3), 0)); d.rectangle((*p0, *p1), fill=col); return drips(mul(arr(m), smooth(noise(1024, 512, 130, 77, 5), .5, 1.), .35).astype(np.float32), 78, 14, .22)
finish(tickets(), 'tube_tickets', (256, 512))
# the gates' brushed steel, scuffed but not rusty
g1 = tint(crop(photo('blue_metal_plate'), .2, .2, .5, .3, 512, 512), (150, 153, 156), .7, .05); g1 = mul(g1, smooth(noise(512, 512, 110, 31, 5), .5, 1.), .4); g1[:60] = np.array((224, 170, 34)) / 255 * (.8 + .3 * noise(60, 512, 40, 32, 3))[..., None]; g1[60:66] *= .3
m = pil(g1); d = ImageDraw.Draw(m); d.rectangle((26, 118, 202, 302), fill=(24, 26, 30)); d.ellipse((38, 134, 190, 286), fill=(228, 184, 44)); d.ellipse((50, 146, 178, 274), outline=(30, 28, 24), width=5); d.text((114, 210), 'TAP', font=F('GILB____.TTF', 54), fill=(24, 24, 26), anchor='mm'); d.rounded_rectangle((276, 140, 470, 280), 14, fill=(20, 22, 26)); d.polygon([(330, 164), (424, 210), (330, 256)], fill=(70, 214, 110)); into('tube_bits', {(256, 0, 256, 256): drips(arr(m), 33, 14, .25)})
# ---- the map: every line the trains here really run on, at its true place, squeezed towards the middle
W = json.load(open(HERE_ + '/../../assets/london/world.json')); src = open(HERE_ + '/../../js/data/lines.js', encoding='utf8').read(); LN = eval(src[src.index('['):src.rindex(']') + 1].replace('true', 'True')); plain = lambda n: re.sub('[^a-z]', '', n.lower().replace('&', 'and')); clean = lambda n: re.sub(r'\s*\(.*\)', '', n).replace('London Liv', 'Liv').replace('St. ', 'St ')
AT = {}; [AT.setdefault(plain(clean(t[1])), (clean(t[1]), t[2], t[3])) for t in W['tube']]; N = 2048; sq = lambda v, c, s: math.copysign(abs((v - c) / s) ** .78, v - c)
pt = lambda x, z: (N * .5 + sq(x, -2150, 9000) * N * .455, N * .47 + sq(z, -300, 6000) * N * .36)
im = Image.new('RGB', (N, N), (232, 228, 214)); d = ImageDraw.Draw(im); use = {}
for i, (n, col, L, *ring) in enumerate(LN):
    P = [(plain(q), pt(*AT[plain(q)][1:])) for q in L if plain(q) in AT]; [use.setdefault(k, set()).add(n) for k, _ in P]; o = (i % 5 - 2) * 11; p = [(x + o * .7, y + o * .7) for _, (x, y) in P]; p += [p[0]] if ring and len(p) > 20 else []
    q = [p[0]]
    for a, b in zip(p, p[1:]): dx, dy = b[0] - a[0], b[1] - a[1]; k = min(abs(dx), abs(dy)); q += [(b[0] - math.copysign(k, dx), b[1] - math.copysign(k, dy)), b] if k > 6 else [b]        # straight, then at forty-five degrees
    d.line(q, fill=(232, 228, 214), width=30, joint='curve'); d.line(q, fill=col, width=20, joint='curve')
for k, s in use.items(): x, y = pt(*AT[k][1:]); r = 17 if len(s) > 1 else 9; d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 248, 240), outline=(22, 24, 34), width=6 if r > 9 else 4)
box_ = [(x - 16, y - 16, x + 16, y + 16) for x, y in (pt(*AT[k][1:]) for k in use)]; ft = F('arialbd.ttf', 34); hit = lambda b: any(b[0] < c[2] and c[0] < b[2] and b[1] < c[3] and c[1] < b[3] for c in box_); nl = 0
for k, s in sorted(use.items(), key=lambda t: -len(t[1])):
    x, y = pt(*AT[k][1:]); n = AT[k][0].replace(' St Pancras', ''); w = ft.getlength(n)
    for ox, oy, an in ((24, 0, 'lm'), (-24, 0, 'rm'), (0, -40, 'mm'), (0, 42, 'mm'), (22, -30, 'lm'), (22, 32, 'lm'), (-22, -30, 'rm'), (-22, 32, 'rm')):
        X = x + ox; b = (X if an == 'lm' else X - w if an == 'rm' else X - w / 2, y + oy - 18); b = (*b, b[0] + w, b[1] + 36)
        if b[0] < 40 or b[2] > N - 40 or hit(b): continue
        d.text((X, y + oy), n, font=ft, fill=(26, 32, 62), anchor=an, stroke_width=5, stroke_fill=(232, 228, 214)); box_.append(b); nl += 1; break
d.rectangle((0, 0, N, 128), fill=(24, 48, 104)); d.text((60, 66), 'THE UNDERGROUND, ROUGHLY', font=F('ariblk.ttf', 78), fill=(246, 240, 222), anchor='lm'); y0 = N - 290; d.rectangle((0, y0, N, N), fill=(222, 216, 198)); nm = {n: c for n, c, *_ in LN}
for i, (n, c) in enumerate(nm.items()): x, y = 60 + i % 4 * 490, y0 + 50 + i // 4 * 68; d.rectangle((x, y - 11, x + 90, y + 11), fill=c); d.text((x + 108, y), n, font=F('arialbd.ttf', 36), fill=(26, 32, 62), anchor='lm')
d.text((N / 2, N - 34), 'Not to scale. Nor on time.', font=F('ariali.ttf', 40), fill=(80, 80, 92), anchor='mm'); a = pane(paper(arr(im.resize((1024, 1024), LANC)), 260, .35, dict(x=[.5], y=[.5]), False), 9); pal(a).save(OUT + 'tube_map.png'); print('tube_map', nl, 'names of', len(use), os.path.getsize(OUT + 'tube_map.png') // 1024, 'KB')
# ---- enamel plates: painted steel, bolted up in the fifties, chipped to the rust ever since
def chips(h, w, seed, k=1.):
    """where the enamel has gone (0..1) and the pale lip round it: thick near edges and bolts, rare elsewhere"""
    Y, X = np.mgrid[:h, :w].astype(np.float32); e = np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y, h - 1 - Y)); n = noise(h, w, 15, seed, 5) * .72 + noise(h, w, 70, seed + 1, 4) * .38; lim = .80 - .16 * k * np.exp(-e / 7.); c = smooth(n, lim, lim + .035); lip = smooth(n, lim - .035, lim) * (1 - c); return c, lip
def enamel(a, seed, k=1., bolts=(), seams=()):
    h, w = a.shape[:2]; Y, X = np.mgrid[:h, :w].astype(np.float32); ph = crop(photo('rusty_painted_metal'), .1, .1, .55 * w / 1024, .55 * h / 1024 + .05, w, h).mean(2); a = a * (1 + (ph / ph.mean() - 1) * .42 * k)[..., None] * (.80 + .30 * noise(h, w, 120, seed + 5, 4, (2, .7)))[..., None]; a = a * (1.10 - .26 * Y / h)[..., None]
    c, lip = chips(h, w, seed, k)
    for x, y in bolts: r_ = np.hypot(X - x, Y - y); c = np.maximum(c, smooth(-r_ - 3 * noise(h, w, 9, seed + 8, 3), -8.5, -6) * .9); run = np.exp(-((X - x) / 3.) ** 2) * np.clip((Y - y) / 6, 0, 1) * np.exp(-np.clip(Y - y, 0, None) / (h * .45)); a = over(a, (.34, .17, .07), run * .55 * k)
    a = over(a, (.93, .90, .82), lip * .45 * k); r = noise(h, w, 10, seed + 3, 4); a = over(a, np.stack([.20 + .22 * r, .10 + .10 * r, .05 + .05 * r], -1), c * min(1, .92 * k)); down = cv2.GaussianBlur(np.roll(c, h // 12, 0), (0, 0), sigmaX=1.6, sigmaY=h / 10); a = over(a, (.30, .16, .08), np.clip(down * 1.1, 0, .5) * k)
    a = drips(np.clip(a, 0, 1).astype(np.float32), seed + 2, max(4, w // 22), .38 * k)
    for x in seams: a[:, x:x + 2] *= .30; a[:, x + 2:x + 3] *= 1.3
    for x, y in bolts: r_ = np.hypot(X - x, Y - y); a = over(a, (.52, .50, .46), smooth(-r_, -4.2, -3.2)); a = over(a, (.12, .10, .09), smooth(-np.abs(r_ - 4.4), -1.1, -.2) * .8); a[int(y) - 2:int(y) - 1, int(x) - 2:int(x) + 1] = .85
    e = np.minimum(np.minimum(Y, h - 1 - Y), np.minimum(X, w - 1 - X)); return np.clip(a * (.55 + .45 * np.clip(e / 5., 0, 1))[..., None], 0, 1).astype(np.float32)
def plate(w, h, bg, L=(), rects=(), poly_=()):
    p = Image.new('RGB', (w * 2, h * 2), bg); d = ImageDraw.Draw(p); [d.rectangle([v * 2 for v in r], fill=c) for r, c in rects]; [d.polygon([(x * 2, y * 2) for x, y in q], fill=c) for q, c in poly_]; [d.text((x * 2, y * 2), s, font=F(f, z * 2), fill=c, anchor=an) for s, x, y, f, z, c, an in L]; return arr(p.resize((w, h), LANC))
G = np.zeros((1024, 1024, 3), np.float32); CRM, NAVY, IV = (226, 216, 188), (20, 52, 104), (246, 240, 222); arrow = lambda x, y, s, up: [(x, y - s), (x + s, y + s * .1), (x + s * .38, y + s * .1), (x + s * .38, y + s), (x - s * .38, y + s), (x - s * .38, y + s * .1), (x - s, y + s * .1)] if up else [(x + s, y), (x - s * .1, y - s), (x - s * .1, y - s * .38), (x - s, y - s * .38), (x - s, y + s * .38), (x - s * .1, y + s * .38), (x - s * .1, y + s)]
bar = [((0, 9, 1024, 63), NAVY)]; B4 = ((12, 6), (1011, 6), (12, 66), (1011, 66)); G[0:72] = enamel(plate(1024, 72, CRM, [('BANK', 512, 36, 'ariblk.ttf', 42, IV, 'mm')], bar), 401, .9, B4); G[72:144] = enamel(plate(1024, 72, CRM, (), bar), 402, .9, B4)
m_ = np.ones((72, 1024, 3), np.float32) * (.86 + .2 * noise(72, 1024, 60, 403, 4))[..., None]; c, _ = chips(72, 1024, 404, .75); m_ = over(m_, (.30, .17, .09), c * .95); m_ = drips(np.clip(m_, 0, 1).astype(np.float32), 405, 46, .35); G[144:216] = m_                       # laid over the lettering the game writes
# the departures: a flap board, one leaf to a letter
p = Image.new('RGB', (2048, 512), (12, 12, 13)); d = ImageDraw.Draw(p); d.rectangle((0, 0, 2048, 70), fill=(26, 27, 31)); [d.text((x, 36), s, font=F('arialbd.ttf', 40), fill=(236, 230, 210), anchor='lm') for s, x in (('Time', 40), ('Destination', 296), ('Plat', 1128), ('Expected', 1320))]; cw, rh, r_ = 40, 86, random.Random(4) if 'random' in globals() else None
for j, row in enumerate((('21:04', 'BRIGHTON', '14', 'ON TIME, SORT OF'), ('21:09', 'KENT, ALL OF IT', ' 6', 'ASK AGAIN'), ('21:12', 'CROYDON', ' 8', 'WHY'), ('21:15', 'SOMEWHERE WET', '11', 'DELAYED BY RAIN'), ('21:21', 'BROMLEY SOUTH', ' 3', 'CANCELLED, SOZ'))):
    y = 80 + j * rh
    for s, x0, n in ((row[0], 40, 5), (row[1], 296, 20), (row[2], 1128, 2), (row[3], 1320, 17)):
        for i in range(n): x = x0 + i * cw; ch = s[i] if i < len(s) else ' '; v = 34 + (i * 7 + j * 13 + x0) % 9; d.rectangle((x, y, x + cw - 5, y + rh - 14), fill=(v, v, v + 2)); d.text((x + cw / 2 - 2, y + (rh - 14) / 2 + 1), ch, font=F('arialbd.ttf', 52), fill=(255, 196, 60) if x0 == 1320 else (240, 236, 220), anchor='mm'); d.line((x, y + (rh - 14) / 2, x + cw - 5, y + (rh - 14) / 2), fill=(8, 8, 9), width=3)
a = arr(p.resize((1024, 256), LANC)); a = mul(a, smooth(noise(256, 1024, 80, 411, 5), .5, .95), .45); G[216:472] = a * (.93 + .14 * noise(256, 1024, 200, 412, 3))[..., None]
YE, BK_ = (226, 172, 38), (22, 22, 24); sB = lambda w, h: ((10, 10), (w - 11, 10), (10, h - 11), (w - 11, h - 11))
G[472:576, :512] = enamel(plate(512, 104, YE, [('TO THE TRAINS', 296, 40, 'ariblk.ttf', 40, BK_, 'mm'), ('Platforms 1 to 15. Good luck.', 296, 77, 'arialbd.ttf', 22, BK_, 'mm')], (), [(arrow(56, 52, 32, True), BK_)]), 421, .9, sB(512, 104)); G[472:576, 512:] = enamel(plate(512, 104, NAVY, [('TICKETS', 240, 42, 'ariblk.ttf', 46, IV, 'mm'), ('and regrets', 240, 80, 'georgiai.ttf', 25, IV, 'mm')], [((0, 98, 512, 104), (230, 150, 40))], [(arrow(452, 52, 30, False), IV)]), 423, .9, sB(512, 104))
G[576:676] = enamel(plate(1024, 100, NAVY, [('UNDERGROUND', 512, 46, 'ariblk.ttf', 74, IV, 'mm')], [((0, 90, 1024, 100), (224, 146, 40)), ((8, 7, 1016, 9), (120, 140, 176)), ((8, 82, 1016, 84), (120, 140, 176))]), 431, 1., [(x, y) for x in (16, 180, 342, 682, 846, 1007) for y in (15, 76)], (341, 682))
G[676:748, :512] = enamel(plate(512, 72, YE, [('WAY OUT', 286, 36, 'ariblk.ttf', 46, BK_, 'mm')], (), [(arrow(72, 36, 24, True), BK_)]), 441, .85, sB(512, 72)); G[676:748, 512:] = enamel(plate(512, 72, SEEN, [('TRAINS', 226, 36, 'ariblk.ttf', 46, IV, 'mm')], (), [(arrow(430, 36, 24, False), IV)]), 443, .85, sB(512, 72))
old = Image.new('RGB', (1024, 1024)); d = ImageDraw.Draw(old); d.rectangle((0, 748, 511, 875), fill=(8, 8, 9)); d.rectangle((512, 748, 1023, 811), fill=(255, 246, 214)); d.rectangle((512, 812, 1023, 875), fill=(255, 238, 190)); o = arr(old)[748:876]; o = o * (1 - .22 * smooth(noise(128, 1024, 40, 451, 5), .55, .95))[..., None]; G[748:876] = o          # tubes: a little dirt in the covers and no more
G[876:950] = enamel(plate(1024, 74, (24, 28, 36), [('LONDON BRIDGE STATION', 512, 37, 'ariblk.ttf', 58, IV, 'mm')], [((0, 0, 1024, 3), (150, 146, 132)), ((0, 71, 1024, 74), (150, 146, 132))]), 461, .8, (), (256, 512, 768)); G[950:] = enamel(plate(1024, 74, (24, 28, 36)), 463, .8, (), (256, 512, 768))
# the real thing over the drawn plates: a photographed enamel sign, its frame and its chips (realplate.py)
import realplate as RP
GB, WH, KK, YL = 'GILB____.TTF', (240, 238, 228), (24, 24, 26), (236, 178, 30)
G[0:72] = RP.sign(1024, 72, [('BANK', 512, 37, GB, 46, WH, 'mm')], None, 1); G[72:144] = RP.sign(1024, 72, (), None, 1)
m_ = np.ones((72, 1024, 3), np.float32) * (.90 + .12 * noise(72, 1024, 60, 403, 4))[..., None]; m_ = drips(np.clip(m_, 0, 1).astype(np.float32), 405, 20, .16); m_ = over(m_, (.62, .60, .56), smooth(noise(72, 1024, 11, 406, 4), .80, .84)); G[144:216] = m_
G[472:576, :512] = RP.sign(512, 104, [('To the trains', 292, 42, GB, 46, KK, 'mm'), ('Platforms 1 to 15. Good luck.', 292, 76, 'GIL_____.TTF', 22, KK, 'mm')], YL, 3, (), [(arrow(58, 52, 28, True), KK)]); G[472:576, 512:] = RP.sign(512, 104, [('Tickets', 232, 42, GB, 50, WH, 'mm'), ('and regrets', 232, 78, 'GILI____.TTF', 26, WH, 'mm')], None, 6, (), [(arrow(446, 52, 26, False), WH)])
G[576:676] = RP.sign(1024, 100, [('UNDERGROUND', 512, 51, GB, 72, WH, 'mm')], None, 4)
G[676:748, :512] = RP.sign(512, 72, [('Way out', 280, 37, GB, 46, KK, 'mm')], YL, 7, (), [(arrow(84, 36, 21, True), KK)]); G[676:748, 512:] = RP.sign(512, 72, [('Trains', 270, 37, GB, 46, WH, 'mm')], None, 8, (), [(arrow(130, 36, 21, True), WH)])
G[876:950] = RP.sign(1024, 74, [('London Bridge', 512, 38, 'arialbd.ttf', 50, WH, 'mm')], (26, 34, 58), 5); G[950:] = RP.sign(1024, 74, (), (26, 34, 58), 9)
# the same letters for the game, which paints 130 station names itself: one strip of white glyphs and how wide each is (phones do not have this typeface)
CH = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789&'().,-/ "; ft_ = F(GB, 96); wd = [round(ft_.getlength(c)) for c in CH]; st_ = Image.new('L', (sum(wd) + 8 * len(CH), 112)); d = ImageDraw.Draw(st_); x = 0; at_ = []
for c, w_ in zip(CH, wd): d.text((x + 4, 56), c, font=ft_, fill=255, anchor='lm'); at_.append([x, w_]); x += w_ + 8
import io, base64; b_ = io.BytesIO(); st_ = st_.resize((st_.width // 2, 56), LANC); q_ = Image.new('LA', st_.size, 255); q_.putalpha(st_); q_.save(b_, 'PNG', optimize=True); open(HERE_ + '/../../js/data/letters.js', 'w', encoding='utf8').write('// written by tools/blender/textures_signs.py: the lettering on the station signs, white on clear, 56 high. at: where each letter starts and how wide it is, in half pixels\nexport default ' + json.dumps(dict(ch=CH, at=at_, h=56, png='data:image/png;base64,' + base64.b64encode(b_.getvalue()).decode()), separators=(',', ':')) + ';\n'); print('letters', len(b_.getvalue()) // 1024, 'KB', st_.size)
finish(np.clip(G, 0, 1), 'glow_loop', 1024)
if __name__ == '__main__':
    s = Image.new('RGB', (2056, 2056), (90, 90, 90)); [s.paste(Image.open(OUT + n + '.png').convert('RGB'), xy) for n, xy in (('tube_ads', (0, 0)), ('tube_cards', (1032, 0)), ('tube_map', (0, 1032)), ('glow_loop', (1032, 1032)))]; s.save(HERE_ + '/cap/x_signs.png')
