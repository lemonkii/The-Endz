"""Printed labels for invented products: 8 x 8 cells of 128 px on photographed paper, used on the 3D products in shop_goods.py"""
from texlib import *
import random
F = lambda f, s: ImageFont.truetype(FONTS + f, s); S = 128
N = [['BEANZ-ISH', 'PEAS', 'Toms', 'SOUP', 'Tuna?', 'Sweetcorn', 'SPAG', 'PEACHES'], ['Oaty Os', 'WHEAT IT', 'Choc Rox', 'BRAN', 'Morn', 'TEA 80', 'Biscuits', 'RICE'], ['CRUNCHA', 'Salty', 'PRAWNY', 'ONION', 'CHEEZ', 'Hot!', 'READY', 'PUFFS'], ['Brown', 'KETCH', 'MAYO', 'Pickle', 'JAM', 'MILK', 'Curry', 'Honey'],
     ['Chateau Bus', 'ROUGE', 'Blanc', 'OLD GRIM', 'VODKER', 'Gin', 'RUM DO', 'Port'], ['COLA', 'FIZZ', 'LAGER', 'ORANJ', 'Lemo', 'STOUT', 'WATER', 'BUZZ'], ['PHONE', 'Case', 'CABLE', 'MIST', 'CLOUD', 'JUICE', 'SOAP', 'BLEECH'], ['Fog', 'DUSK', 'Vol. 2', 'THE BUS', 'Rain', 'LOW', 'NITE', 'Moth']]
COL = [[(38, 118, 128), (60, 120, 50), (180, 40, 34), (200, 60, 40), (40, 70, 140), (220, 170, 50), (200, 90, 40), (230, 150, 60)], [(214, 160, 50), (190, 60, 44), (90, 50, 36), (170, 130, 80), (60, 120, 170), (170, 40, 40), (210, 180, 130), (220, 214, 196)], [(190, 40, 40), (50, 90, 170), (220, 120, 150), (70, 140, 70), (230, 150, 40), (40, 36, 40), (214, 60, 40), (120, 70, 150)], [(80, 44, 30), (180, 34, 28), (220, 214, 190), (120, 90, 40), (150, 30, 60), (60, 110, 180), (200, 120, 30), (220, 160, 50)],
       [(226, 218, 196), (210, 196, 170), (224, 224, 206), (50, 44, 40), (190, 200, 214), (90, 150, 130), (120, 60, 36), (110, 30, 50)], [(170, 30, 30), (60, 150, 80), (200, 170, 70), (230, 120, 30), (190, 210, 70), (36, 34, 36), (90, 160, 210), (40, 60, 150)], [(224, 224, 226), (60, 60, 70), (80, 130, 180), (150, 90, 170), (190, 210, 220), (220, 90, 110), (90, 170, 190), (60, 110, 180)], [(96, 110, 120), (170, 90, 70), (50, 60, 90), (190, 40, 36), (80, 110, 120), (30, 30, 34), (60, 40, 90), (180, 160, 120)]]
r = random.Random(4); im = Image.new('RGB', (1024, 1024))
for j in range(8):
    for i in range(8):
        c = COL[j][i]; q = Image.new('RGB', (S, S), c); d = ImageDraw.Draw(q); lt = sum(c) > 420; ink = (40, 34, 34) if lt else (238, 232, 214); ac = COL[(j + 3) % 8][(i * 3 + 1) % 8]
        if j in (0, 3, 5): d.rectangle((0, 0, S, 14), fill=ac); d.rectangle((0, S - 12, S, S), fill=ac); d.ellipse((26, 62, 102, 116), fill=tuple(int(v * .7) for v in ac)); d.ellipse((38, 70, 74, 94), fill=tuple(min(255, int(v * 1.3) + 20) for v in ac))
        elif j == 1: d.pieslice((18, 56, 110, 150), 180, 360, fill=ac); [d.ellipse((x, y, x + 13, y + 9), fill=(214, 170, 100)) for x, y in [(r.randrange(26, 92), r.randrange(70, 100)) for _ in range(12)]]; d.rectangle((0, 0, S, 9), fill=ink)
        elif j == 2: d.polygon([(0, 84), (S, 46), (S, 92), (0, 128)], fill=ac); [d.ellipse((x, y, x + 24, y + 14), fill=(224, 176, 84)) for x, y in [(r.randrange(10, 92), r.randrange(78, 108)) for _ in range(5)]]
        elif j == 4: d.rectangle((6, 6, S - 7, S - 7), outline=ink, width=3); d.line((20, 74, 108, 74), fill=ink, width=2); d.polygon([(44, 112), (64, 82), (84, 112)], fill=ac)
        elif j == 6: d.rectangle((0, 86, S, S), fill=ac); d.rounded_rectangle((40, 58, 88, 118), 8, fill=(30, 32, 38)); d.rectangle((46, 66, 82, 106), fill=(90, 140, 170))
        else:
            k = i % 4
            if k == 0: [d.line((0, y, S, y - 40), fill=ac, width=7) for y in range(20, 190, 22)]
            elif k == 1: d.ellipse((20, 34, 108, 122), fill=ac); d.rectangle((0, 90, S, S), fill=tuple(int(v * .5) for v in c))
            elif k == 2: d.rectangle((14, 48, 60, 114), fill=ac); d.rectangle((68, 30, 114, 114), fill=ink)
            else: [d.ellipse((64 - q_, 76 - q_, 64 + q_, 76 + q_), outline=ac if q_ % 16 else ink, width=5) for q_ in range(8, 56, 8)]
        s = 30
        while F('ariblk.ttf', s).getlength(N[j][i]) > S - 16: s -= 1
        d.text((S / 2, 36 if j != 7 else 18), N[j][i], font=F(['ariblk.ttf', 'impact.ttf', 'georgiab.ttf', 'trebucbd.ttf'][(i + j) % 4], s), fill=ink, anchor='mm'); im.paste(q, (i * S, j * S))
a = arr(im) * tint(crop(photo('Paper001_Color'), 0, 0, 1, 1, 1024, 1024), (240, 238, 232), 1.4, .3); finish(a, 'src_labels', 1024, sharpen=0)
