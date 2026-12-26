"""Pictures for the club under the high street: club_bits (4 x 4 cells of drawn kit, posters and signs), glow_club (neon and lit signs). python textures_club.py"""
from texlib import *
rng = np.random.default_rng(9); C = 256; S = np.zeros((C * 4, C * 4, 3), np.float32)
F = lambda n, s: ImageFont.truetype(FONTS + n, s)
def new(col): p = Image.new('RGB', (C, C), col); return p, ImageDraw.Draw(p)
def put(i, p, wear=.25, seed=0):
    a = arr(p) if isinstance(p, Image.Image) else p; n = noise(C, C, 40, seed + i, 4); a = mul(a, smooth(n, .5, .8), wear); a = np.clip(a + (rng.random((C, C, 1)).astype(np.float32) - .5) * .035, 0, 1); y, x = i // 4 * C, i % 4 * C; S[y:y + C, x:x + C] = a
def cone(d, x, y, r):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(52, 52, 56)); d.ellipse((x - r * .92, y - r * .92, x + r * .92, y + r * .92), fill=(20, 20, 22))
    for k in range(int(r * .8), 0, -2): v = 24 + int(26 * (1 - k / r)); d.ellipse((x - k, y - k, x + k, y + k), fill=(v, v, v + 2))
    d.ellipse((x - r * .28, y - r * .28, x + r * .28, y + r * .28), fill=(66, 66, 70)); d.ellipse((x - r * .2, y - r * .24, x + r * .1, y), fill=(104, 104, 110))
# 0 a speaker stack's front, 1 amp rack, 2 turntable from above, 3 mixer from above
p, d = new((26, 26, 28)); [cone(d, 128, y, 60) for y in (66, 192)]; [d.rectangle((a, b, a + 16, b + 16), fill=(60, 60, 64)) for a in (4, 236) for b in (4, 120, 236)]; put(0, p)
p, d = new((22, 22, 24))
for k in range(6):
    y = 6 + k * 41; d.rectangle((8, y, 248, y + 36), fill=((46, 46, 50), (34, 36, 42), (58, 56, 52))[k % 3], outline=(12, 12, 12)); [d.ellipse((24 + j * 26, y + 9, 40 + j * 26, y + 25), fill=(90, 90, 94)) for j in range(4)]
    [d.rectangle((140 + j * 9, y + 12, 146 + j * 9, y + 22), fill=(60, 220, 90) if j < 7 else (230, 180, 40) if j < 9 else (230, 40, 30)) for j in range(11 - k % 3)]
put(1, p, .15)
p, d = new((38, 38, 42)); d.ellipse((14, 14, 214, 214), fill=(12, 12, 13)); [d.ellipse((114 - r, 114 - r, 114 + r, 114 + r), outline=(30, 30, 33)) for r in range(38, 98, 5)]; d.ellipse((82, 82, 146, 146), fill=(214, 96, 30)); d.ellipse((110, 110, 118, 118), fill=(220, 220, 220)); d.text((114, 98), 'SIDE B', font=F('arialbd.ttf', 11), fill=(20, 10, 0), anchor='mm'); d.line((232, 30, 226, 150, 176, 176), fill=(196, 196, 202), width=6); d.ellipse((216, 14, 248, 46), fill=(150, 150, 156)); d.rectangle((226, 170, 242, 244), fill=(16, 16, 18)); d.rectangle((224, 200, 244, 210), fill=(210, 210, 214)); d.ellipse((14, 220, 38, 244), fill=(120, 120, 126)); put(2, p, .1)
p, d = new((30, 30, 34))
for x in range(4): [d.ellipse((26 + x * 56, 14 + y * 34, 50 + x * 56, 38 + y * 34), fill=((200, 200, 204), (70, 130, 220), (220, 80, 60))[y % 3], outline=(8, 8, 8)) for y in range(4)]; d.rectangle((36 + x * 56, 156, 40 + x * 56, 222), fill=(8, 8, 8)); q = (170, 190, 164, 204)[x]; d.rectangle((26 + x * 56, q, 50 + x * 56, q + 10), fill=(224, 224, 228))
d.rectangle((60, 236, 196, 240), fill=(8, 8, 8)); d.rectangle((118, 230, 128, 248), fill=(224, 224, 228)); put(3, p, .1)
# 4-7 posters for nights that never happened
def bill(i, bg, lines, fr=None):
    p, d = new(bg); fr and d.rectangle((6, 6, 249, 249), outline=fr, width=5)
    for t, f, s, y, c in lines: d.text((128, y), t, font=F(f, s), fill=c, anchor='mm')
    put(i, arr(p), .35, 30)
bill(4, (232, 196, 40), [('SUB-LEVEL', 'impact.ttf', 54, 48, (20, 16, 20)), ('SUNDAYS', 'impact.ttf', 62, 104, (190, 30, 40)), ('garage till the', 'ariblk.ttf', 20, 152, (20, 16, 20)), ('last night bus', 'ariblk.ttf', 20, 178, (20, 16, 20)), ('£3 before you regret it', 'arialbd.ttf', 17, 222, (20, 16, 20))], (20, 16, 20))
bill(5, (40, 20, 70), [('DJ NIGEL', 'ariblk.ttf', 42, 52, (250, 120, 200)), ('BACK FROM', 'arialbd.ttf', 24, 102, (240, 240, 250)), ('KETTERING', 'impact.ttf', 52, 146, (90, 220, 240)), ('one night only,', 'arialbd.ttf', 18, 198, (240, 240, 250)), ('his mum needs the car', 'arialbd.ttf', 18, 220, (240, 240, 250))])
bill(6, (224, 224, 216), [('WOBBLE', 'impact.ttf', 66, 58, (24, 24, 28)), ('& SONS', 'impact.ttf', 50, 118, (24, 24, 28)), ('family sound system', 'georgiab.ttf', 19, 162, (170, 40, 30)), ('est. last Tuesday', 'georgiai.ttf', 20, 190, (24, 24, 28)), ('earplugs 50p', 'arialbd.ttf', 18, 226, (24, 24, 28))], (170, 40, 30))
bill(7, (180, 40, 36), [('FUNKY', 'ariblk.ttf', 48, 46, (250, 236, 200)), ('PLUMBING', 'ariblk.ttf', 38, 98, (250, 236, 200)), ('live drum & drains', 'arialbd.ttf', 21, 146, (30, 10, 10)), ('EVERY SECOND FRIDAY', 'arialbd.ttf', 17, 184, (250, 236, 200)), ('unless it rains', 'arialbd.ttf', 18, 212, (30, 10, 10))])
# 8 price board, 9 toilets, 10 cloakroom, 11 house rules
p, d = new((20, 22, 22)); d.text((128, 26), 'AT THE BAR', font=F('comicbd.ttf', 28), fill=(240, 236, 220), anchor='mm')
for k, (a, b) in enumerate((('Lager', '£2.90'), ('Warm lager', '£2.90'), ('Cider', '£3.10'), ('Blue one', '£3.50'), ('Water', '£4.00'), ('Crisps', 'no'))): d.text((18, 66 + k * 31), a, font=F('comic.ttf', 23), fill=((240, 236, 220), (250, 210, 90))[k % 2], anchor='lm'); d.text((238, 66 + k * 31), b, font=F('comic.ttf', 23), fill=(240, 236, 220), anchor='rm')
put(8, p, .1)
p, d = new((232, 230, 222)); d.text((128, 92), 'TOILETS', font=F('ariblk.ttf', 46), fill=(24, 24, 28), anchor='mm'); d.text((128, 150), 'hold the door shut', font=F('arialbd.ttf', 22), fill=(24, 24, 28), anchor='mm'); d.text((128, 178), 'yourself', font=F('arialbd.ttf', 22), fill=(24, 24, 28), anchor='mm'); put(9, p)
p, d = new((30, 60, 110)); d.text((128, 64), 'COATS £1', font=F('ariblk.ttf', 40), fill=(240, 240, 240), anchor='mm'); d.text((128, 122), 'UMBRELLAS £2', font=F('arialbd.ttf', 28), fill=(240, 240, 240), anchor='mm'); d.text((128, 176), 'we have lost both', font=F('arialbd.ttf', 21), fill=(250, 210, 90), anchor='mm'); d.text((128, 204), 'before', font=F('arialbd.ttf', 21), fill=(250, 210, 90), anchor='mm'); put(10, p)
p, d = new((240, 240, 236)); d.rectangle((0, 0, 256, 50), fill=(190, 30, 30)); d.text((128, 26), 'MIND YOUR HEAD', font=F('ariblk.ttf', 24), fill=(255, 255, 255), anchor='mm'); [d.text((128, y), t, font=F('arialbd.ttf', 25), fill=(24, 24, 28), anchor='mm') for y, t in ((92, 'and the step,'), (132, 'and the other step,'), (172, 'and Keith'))]; put(11, p)
# 12 lattice of a lighting truss (seen as a flat face), 13 buttoned red seat, 14 flight case, 15 black paint
p, d = new((16, 16, 18)); [d.line((x, 34, x + 64, 222), fill=(150, 152, 158), width=9) for x in range(-64, 256, 128)]; [d.line((x + 64, 222, x + 128, 34), fill=(150, 152, 158), width=9) for x in range(-64, 256, 128)]; [d.rectangle((0, y, 256, y + 22), fill=(176, 178, 184)) for y in (18, 214)]; put(12, p, .1)
yy, xx = np.mgrid[0:C, 0:C].astype(np.float32); u, v = xx / 64, yy / 64; m = np.minimum(np.abs(((u + v) % 1) - .5), np.abs(((u - v) % 1) - .5)); b = smooth(m, 0, .32); put(13, np.stack([.18 + .42 * b, .02 + .05 * b, .03 + .05 * b], -1), .3)
p, d = new((40, 40, 44)); d.rectangle((0, 0, 255, 255), outline=(150, 150, 156), width=12); [d.rectangle((x, y, x + 34, y + 34), fill=(170, 170, 176)) for x in (0, 222) for y in (0, 222)]; d.text((128, 104), "NOT NIGEL'S", font=F('impact.ttf', 36), fill=(220, 220, 214), anchor='mm'); d.text((128, 152), 'DO NOT LEND', font=F('impact.ttf', 30), fill=(220, 220, 214), anchor='mm'); put(14, p)
put(15, np.full((C, C, 3), .085, np.float32) * (.8 + .4 * noise(C, C, 24, 5)[..., None]), .3)
finish(S, 'club_bits', 1024)
# neon: a blurred glow under a bright core. Top half the name; below it the exit sign, a lamp lens, a red strip and a warm strip
W, H = 1024, 1024; g = Image.new('RGB', (W, H), (0, 0, 0))
def neon(draw, col, blur=14):
    global g; l = Image.new('L', (W, H), 0); draw(ImageDraw.Draw(l)); m = np.asarray(l, np.float32) / 255; o = arr(g); c = np.array(col, np.float32) / 255; h = cv2.GaussianBlur(m, (0, 0), blur) * 1.1 + cv2.GaussianBlur(m, (0, 0), blur / 3) * .5; core = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5))), (0, 0), 1.2); o = np.clip(o + c * h[..., None] * .75 + c * m[..., None] * .8, 0, 1); g = pil(np.clip(o * (1 - core[..., None]) + (c * .35 + .68) * core[..., None], 0, 1))
neon(lambda d: d.text((512, 150), 'BASEMENT', font=F('comicbd.ttf', 160), fill=255, anchor='mm'), (255, 40, 70)); neon(lambda d: d.text((512, 360), 'nine', font=F('segoescb.ttf', 170), fill=255, anchor='mm'), (60, 190, 255))
o = arr(g); q = Image.new('RGB', (512, 256), (14, 120, 60)); d = ImageDraw.Draw(q); d.text((256, 96), 'WAY OUT', font=F('ariblk.ttf', 84), fill=(235, 255, 240), anchor='mm'); d.text((256, 190), 'up the stairs, mind Keith', font=F('arialbd.ttf', 32), fill=(235, 255, 240), anchor='mm'); o[512:768, :512] = arr(q)
yy, xx = np.mgrid[0:256, 0:256].astype(np.float32); r = np.hypot(xx - 128, yy - 128) / 128; o[512:768, 512:768] = np.clip(1.25 - r[..., None] * np.array([.5, .7, .9], np.float32), .04, 1) * (r < .98)[..., None]
o[768:1024, :512] = np.array([.95, .06, .05]); o[768:1024, 512:] = np.array([1., .72, .38]); finish(o, 'glow_club', 512)
# the floor: worn concrete, dark, with the usual spills
fl = tint(crop(photo('concrete_floor_worn_001'), 0, 0, 1, 1, 1024, 1024), (92, 88, 90), 1.15, .3); fl = mul(fl, smooth(noise(1024, 1024, 420, 3), .35, .95), .22); finish(fl, 'club_floor', 512)
